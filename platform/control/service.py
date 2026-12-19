#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""控制面服务：Command API 的核心与零依赖 HTTP 薄壳（M5 契约第 8 节）。

规矩：

- **核心不依赖 HTTP**：ControlPlane 的方法就是全部逻辑，HTTP 只是薄壳，
  测试直接调核心。
- **只绑定 127.0.0.1**（契约第 1 节硬约束第 17 条）：默认端口 61901，
  61900 是 Model Cafe，不许占用。别的地址一律拒绝启动。
- **执行前的检查顺序固定**（契约 13.7）：
  ① 审批 → ② 重算 revision → ③ 目标占用 → ④ 执行。
- **不许停在中间态**（契约第 20 条）：执行成功置 executed，抛错置 failed。
- **迁移必须显式传 payload**（T1 的 transition 会把 payload 合并进事件
  载荷）：command.executed 带 run_id 与 result，command.failed 带 error，
  command.conflict／expired／denied 带 reason。不传 payload 的话事件里
  只有 command_id／to_state／from，前端查看器读不到结果。
- **响应里不回显密钥**：落盘前已 redact，响应里也再过一遍 redact。
- 请求体大小上限 1 MiB，超了 413。

只用标准库，零依赖。
"""

from __future__ import annotations

import json
import os
import sys
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from control import executors as executors_mod  # noqa: E402
from control.approvals import (  # noqa: E402
    DEFAULT_TTL_SECONDS,
    MAX_TTL_SECONDS,
    MIN_TTL_SECONDS,
    ApprovalStore,
)
from control.commands import (  # noqa: E402
    TERMINAL_STATES,
    CommandStore,
    action_hash,
    request_hash,
)
from control.revision import RevisionReader  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore, redact  # noqa: E402

__all__ = [
    "ASSISTANT_DEFAULT_ALLOW_COMMANDS",
    "ControlPlane",
    "ControlPlaneServer",
    "DEFAULT_HOST",
    "DEFAULT_PORT",
    "MAX_BODY_BYTES",
    "build_server",
]

#: 控制面只绑本机回环地址。
DEFAULT_HOST = "127.0.0.1"

#: 控制面端口（61900 是 Model Cafe，不许占用）。
DEFAULT_PORT = 61901

#: 请求体上限 1 MiB。
MAX_BODY_BYTES = 1024 * 1024

DEFAULT_ACTOR = {"type": "platform", "id": "cafe"}

#: 可以撤销（cancelled）的命令状态。
CANCELLABLE_STATES = ("proposed", "approved")

#: 助手默认可提议的命令类型（M6 契约第 4 节）。
#: platform.toml 的 [assistant].allow_commands 缺省时用它。
ASSISTANT_DEFAULT_ALLOW_COMMANDS = (
    "run.validate",
    "binding.propose_update",
    "run.start",
    "run.cancel",
    "binding.apply_update",
    "agent.send_guidance",
)

#: 助手提议白名单外的命令时，拒绝理由固定用它。
ASSISTANT_NOT_ALLOWED_REASON = "assistant_not_allowed"

#: 助手提议白名单外的命令时，写进 command.denied 的说明。
ASSISTANT_NOT_ALLOWED_EXPLANATION = (
    "命令类型不在助手的可提议白名单（[assistant].allow_commands）里，"
    "助手不能提议它；需要这条命令时请让人类在独立会话里提议。"
)

#: 助手提议白名单外的命令时，写进 command.denied 的下一步。
ASSISTANT_NOT_ALLOWED_NEXT_STEP = (
    "让人类在独立会话里提议这条命令，或换一个白名单内的命令类型。"
)


def _fail(message, **details):
    """统一抛 PlatformError（PRECONDITION_FAILED）。"""
    return PlatformError(
        ErrorCategory.PRECONDITION_FAILED, message, details=details
    )


def _dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, default=str)


def _now_iso() -> str:
    """ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。"""
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


class ControlPlane:
    """Command API 的核心。**不依赖 HTTP**。

    events 是 core.events.EventStore；data_dir 是平台数据目录
    （命令表、审批表、run_control 表都建在 events 的同一个 platform.db 里）。
    """

    def __init__(self, events, data_dir, *, assistant_config=None):
        self._events = events
        self.data_dir = Path(data_dir)
        # 助手配置（M6 契约第 4 节）：platform.toml 的 [assistant] 段。
        # 缺省 None = 助手不可用（[assistant] 缺失或 enabled=false）。
        self._assistant_config = assistant_config
        # SQLite 连接不跨线程：HTTP 处理器在各自的线程里跑，所以命令表、
        # 审批表与 revision 读取器都按线程各备一份（同一个 platform.db）。
        self._local = threading.local()
        # 取消标志表由控制面建（契约 13.10）。
        executors_mod.ensure_run_control_table(events)

    # ---------- 助手配置 ----------

    @property
    def assistant_config(self):
        """助手配置（platform.toml 的 [assistant] 段解析结果），没有就是 None。"""
        return self._assistant_config

    def set_assistant_config(self, config) -> None:
        """设助手配置。None 或缺 enabled 一律按「助手不可用」处置。"""
        self._assistant_config = config

    def _assistant_allow_commands(self) -> list:
        """助手可提议的命令类型白名单。"""
        config = self._assistant_config
        if not isinstance(config, dict):
            return []
        allow = config.get("allow_commands")
        if not isinstance(allow, (list, tuple)):
            return list(ASSISTANT_DEFAULT_ALLOW_COMMANDS)
        return [item for item in allow if isinstance(item, str)]

    # ---------- 线程内的依赖 ----------

    def _bundle(self) -> dict:
        """当前线程的一套依赖（事件中心、命令表、审批表、revision）。"""
        bundle = getattr(self._local, "bundle", None)
        if bundle is None:
            if threading.current_thread() is threading.main_thread():
                store = self._events
                owned = False
            else:
                store = EventStore(self.data_dir)
                try:
                    store._conn.execute("PRAGMA busy_timeout = 5000")
                except Exception:  # noqa: BLE001 - 忙等待是锦上添花
                    pass
                owned = True
            bundle = {
                "store": store,
                "owned": owned,
                "commands": CommandStore(store),
                "approvals": ApprovalStore(store),
                "revision": RevisionReader(store, self.data_dir),
            }
            self._local.bundle = bundle
        return bundle

    def close_thread_resources(self) -> None:
        """关掉当前线程自己开的那条连接（HTTP 处理器每个请求结束调一次）。"""
        bundle = getattr(self._local, "bundle", None)
        if bundle is None:
            return
        if bundle.get("owned"):
            try:
                bundle["store"].close()
            except Exception:  # noqa: BLE001 - 关连接失败不影响响应
                pass
        self._local.bundle = None

    @property
    def events(self):
        """当前线程的事件中心。"""
        return self._bundle()["store"]

    @property
    def commands(self):
        """当前线程的命令表。"""
        return self._bundle()["commands"]

    @property
    def approvals(self):
        """当前线程的审批表。"""
        return self._bundle()["approvals"]

    @property
    def revision(self):
        """当前线程的 revision 读取器。"""
        return self._bundle()["revision"]

    # ---------- 上下文 ----------

    def _context(self, command=None) -> dict:
        """给执行器的上下文。"""
        return {
            "events": self.events,
            "data_dir": str(self.data_dir),
            "control": self,
            "revision": self.revision,
            "command": command,
        }

    # ---------- 提议 ----------

    def propose(self, request: dict, *, requester_type=None) -> dict:
        """提议一条命令，并按风险与 dry_run 决定下一步。

        - L1 且非 dry_run：**自动放行**（proposed → approved，落
          command.approved 带 auto: true 与 risk），**不写 approvals 表**，
          然后立刻走 execute。
        - L2：建 pending 审批行，命令停在 proposed。
        - dry_run：不需要批准，也不执行；走预览路径（proposed → executed）。
        - requester_type="assistant"：走助手路径（M6 契约第 4 节），
          先查 [assistant].allow_commands 白名单。**人类与 CLI 的路径
          一个字节都不变。**
        """
        if not isinstance(request, dict):
            return {
                "ok": False,
                "code": "invalid_request",
                "command": None,
                "reason": "请求体必须是对象",
            }

        if requester_type == "assistant":
            return self._propose_as_assistant(request)

        outcome = self.commands.propose(request)
        if outcome.get("code") != "created":
            # duplicate／conflict／rejected／invalid_request：原样返回，
            # **不重复执行**（幂等，契约第 3 节）。
            return outcome

        command = outcome["command"]
        command_id = command["command_id"]
        risk = command.get("risk")

        if command.get("dry_run"):
            return self.execute(command_id)

        if risk == "L1":
            # 自动放行：不写 approvals 表（契约 13.5）。
            self.commands.transition(
                command_id,
                "approved",
                reason="auto_approved",
                actor=dict(DEFAULT_ACTOR),
                payload={"auto": True, "risk": risk},
            )
            return self.execute(command_id)

        if risk == "L2":
            ttl = self._ttl_of(request)
            approval = self.approvals.request(command, ttl_seconds=ttl)
            return {
                "ok": True,
                "code": "proposed",
                "command": self.commands.get(command_id),
                "approval": approval.get("approval"),
                "reason": None,
            }

        return outcome

    # ---------- 助手路径（M6 契约第 4 节） ----------

    def _propose_as_assistant(self, request: dict) -> dict:
        """助手身份提议命令。

        - 助手不可用（[assistant] 段缺失或 enabled=false）→ **不建命令**。
        - 白名单外的类型 → 建一条 rejected 的命令记录（审计要求留痕），
          落 command.proposed 与 command.denied（reason=assistant_not_allowed）。
        - 白名单内的类型 → 与人类同一条流程：L1 自动放行并执行，
          L2 停在 proposed，等人类在独立会话里批准。
        """
        config = self._assistant_config
        if not isinstance(config, dict) or not config.get("enabled"):
            return {
                "ok": False,
                "code": "assistant_disabled",
                "command": None,
                "reason": "assistant_disabled",
            }
        ctype = request.get("type")
        if isinstance(ctype, str) and ctype in self._assistant_allow_commands():
            # 白名单内：请求体里的 requester 已经是助手身份，
            # 后面与人类走完全一样的流程（这里不批准，也不代替人类执行 L2）。
            return self.propose(request)
        return self._record_assistant_denied(request)

    def _record_assistant_denied(self, request: dict) -> dict:
        """白名单外的助手提议：建一条 rejected 的命令记录并留痕。

        这里不走 CommandStore.propose 的分类：分类表给出的拒绝理由是
        not_implemented／l3_forbidden／unknown_type，而契约要求助手
        白名单外的拒绝理由固定是 assistant_not_allowed，审计看的是这个。
        """
        ok, problem = self.commands._validate(request)
        if not ok:
            return {
                "ok": False,
                "code": "invalid_request",
                "command": None,
                "reason": problem,
            }

        command_id = request["command_id"]
        existing = self.commands.get(command_id)
        if existing is not None:
            # 幂等：同一个 command_id 已经有记录了，不重复落事件、不改原记录。
            rejected = existing.get("state") == "rejected"
            return {
                "ok": False,
                "code": "rejected" if rejected else "conflict",
                "command": existing,
                "reason": ASSISTANT_NOT_ALLOWED_REASON
                if rejected
                else "request_hash_mismatch",
                "explanation": ASSISTANT_NOT_ALLOWED_EXPLANATION,
            }

        target = request["target"]
        requester = redact(dict(request["requester"]))
        safe_params = redact(request["params"])
        now = _now_iso()
        act_hash = action_hash(request)

        proposed_payload = {
            "command_id": command_id,
            "type": request["type"],
            "risk": None,
            "target": {"kind": target["kind"], "id": target["id"]},
            "action_hash": act_hash,
            "expected_revision": request["expected_revision"],
            "dry_run": bool(request["dry_run"]),
            "requester": requester,
            "reason": request["reason"],
            "params_keys": sorted(request["params"].keys()),
        }
        denied_payload = {
            "command_id": command_id,
            "to_state": "rejected",
            "reason": ASSISTANT_NOT_ALLOWED_REASON,
            "explanation": ASSISTANT_NOT_ALLOWED_EXPLANATION,
            "next_step": ASSISTANT_NOT_ALLOWED_NEXT_STEP,
        }
        with self.events.transaction() as tx:
            tx.execute(
                """
                INSERT INTO commands
                    (command_id, type, risk, target_kind, target_id, params,
                     expected_revision, request_hash, action_hash, requester,
                     dry_run, reason, request_reason, state, result, error,
                     run_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL, NULL, ?, ?)
                """,
                (
                    command_id,
                    request["type"],
                    None,
                    target["kind"],
                    target["id"],
                    _dumps(safe_params),
                    request["expected_revision"],
                    request_hash(request),
                    act_hash,
                    _dumps(requester),
                    1 if request["dry_run"] else 0,
                    ASSISTANT_NOT_ALLOWED_REASON,
                    request["reason"],
                    "rejected",
                    now,
                    now,
                ),
            )
            tx.append("command.proposed", actor=requester, payload=proposed_payload)
            tx.append("command.denied", actor=dict(DEFAULT_ACTOR), payload=denied_payload)

        return {
            "ok": False,
            "code": "rejected",
            "command": self.commands.get(command_id),
            "reason": ASSISTANT_NOT_ALLOWED_REASON,
            "explanation": ASSISTANT_NOT_ALLOWED_EXPLANATION,
        }

    # ---------- 审批 ----------

    def approve(self, approval_id, *, actor) -> dict:
        """人类批准。**批准本身不执行**：批准后命令停在 approved，
        执行由 execute 决定（契约 13.7 的顺序）。"""
        result = self.approvals.approve(approval_id, actor=actor)
        return self._with_command(result)

    def reject(self, approval_id, *, actor) -> dict:
        """人类拒绝。"""
        result = self.approvals.reject(approval_id, actor=actor)
        return self._with_command(result)

    # ---------- 查询与撤销 ----------

    def status(self, command_id) -> dict:
        """查一条命令。"""
        command = self.commands.get(command_id)
        if command is None:
            return {
                "ok": False,
                "code": "not_found",
                "command": None,
                "reason": "命令不存在：%s" % command_id,
            }
        return {"ok": True, "code": "found", "command": command, "reason": None}

    def cancel_command(self, command_id, *, actor=None) -> dict:
        """撤销一条命令：只有 proposed 或 approved 能撤销。

        executing 的命令不能撤销（code="not_cancellable"）；终态命令
        原样返回。
        """
        command = self.commands.get(command_id)
        if command is None:
            return {
                "ok": False,
                "code": "not_found",
                "command": None,
                "reason": "命令不存在：%s" % command_id,
            }
        state = command.get("state")
        if state in CANCELLABLE_STATES:
            self.commands.transition(
                command_id,
                "cancelled",
                reason="cancelled_by_request",
                actor=actor if isinstance(actor, dict) else dict(DEFAULT_ACTOR),
                payload={"reason": "cancelled_by_request"},
            )
            return {
                "ok": True,
                "code": "cancelled",
                "command": self.commands.get(command_id),
                "reason": None,
            }
        if state == "executing":
            return {
                "ok": False,
                "code": "not_cancellable",
                "command": command,
                "reason": "命令正在执行中，不能撤销",
            }
        return {
            "ok": True,
            "code": "terminal",
            "command": command,
            "reason": None,
        }

    # ---------- 执行 ----------

    def execute(self, command_id) -> dict:
        """执行一条命令。检查顺序固定（契约 13.7）。

        ① 审批 → ② 重算 revision → ③ 目标占用 → ④ 执行。
        """
        command = self.commands.get(command_id)
        if command is None:
            return {
                "ok": False,
                "code": "not_found",
                "command": None,
                "reason": "命令不存在：%s" % command_id,
            }
        if command.get("state") in TERMINAL_STATES:
            # 终态：原样返回（幂等，不重复执行）。
            return {
                "ok": True,
                "code": "terminal",
                "command": command,
                "reason": None,
            }

        risk = command.get("risk")
        dry_run = bool(command.get("dry_run"))

        # 到期的审批先结算（审批与命令一起置 expired，落 command.expired）。
        # 不结算的话，挂着的 pending 过期后 check() 只会说 no_approval，
        # 命令就永远停在 proposed（契约 13.7：过期 → expired）。
        self.approvals.expire_due()
        command = self.commands.get(command_id)
        if command is None:
            return {
                "ok": False,
                "code": "not_found",
                "command": None,
                "reason": "命令不存在：%s" % command_id,
            }
        if command.get("state") == "expired":
            return {
                "ok": False,
                "code": "expired",
                "command": command,
                "reason": "approval_expired",
            }
        if command.get("state") in TERMINAL_STATES:
            return {
                "ok": True,
                "code": "terminal",
                "command": command,
                "reason": None,
            }

        # ---- ① 审批 ------------------------------------------------
        approval = None
        if not dry_run and risk == "L2":
            check = self.approvals.check(command)
            if not check.get("ok"):
                reason = check.get("reason")
                if reason == "approval_expired":
                    try:
                        self.commands.transition(
                            command_id,
                            "expired",
                            reason="approval_expired",
                            actor=dict(DEFAULT_ACTOR),
                            payload={"reason": "approval_expired"},
                        )
                    except PlatformError:
                        # 已经是终态就别再改：原样返回。
                        pass
                    return {
                        "ok": False,
                        "code": "expired",
                        "command": self.commands.get(command_id),
                        "reason": reason,
                    }
                # 不执行，命令留在 proposed，落 command.denied。
                self._deny(command, reason="approval_required", extra={
                    "approval_reason": reason,
                })
                return {
                    "ok": False,
                    "code": "approval_required",
                    "command": self.commands.get(command_id),
                    "reason": reason,
                }
            approval = check.get("approval")

        # ---- ② 重算 revision ---------------------------------------
        try:
            current = self.revision.current(
                command.get("target"), params=command.get("params") or {}
            )
        except PlatformError as exc:
            # 重算 revision 失败（目标不存在／读不出来）：按 revision 冲突处置。
            # 命令还在 proposed／approved 时不能直接置 failed（状态机没有
            # approved → failed 这条边），走 conflict 才合法，也才不留中间态。
            return self._conflict_command(command_id, exc)
        except Exception as exc:  # noqa: BLE001 - 兜底：不许停在中间态
            return self._conflict_command(
                command_id,
                PlatformError(
                    ErrorCategory.INTERNAL,
                    "重算 revision 失败：%s" % exc,
                    details={"command_id": command_id},
                ),
            )
        if current != command.get("expected_revision"):
            self.commands.transition(
                command_id,
                "conflict",
                reason="revision_conflict",
                actor=dict(DEFAULT_ACTOR),
                payload={
                    "reason": "revision_conflict",
                    "expected_revision": command.get("expected_revision"),
                    "current_revision": current,
                },
            )
            return {
                "ok": False,
                "code": "conflict",
                "command": self.commands.get(command_id),
                "reason": "revision_conflict",
            }

        # ---- ③ 目标占用 --------------------------------------------
        key = self.commands.uniqueness_key(command)
        busy = [
            item
            for item in self.commands.active_for(key)
            if item.get("command_id") != command_id
        ]
        if busy:
            self.commands.transition(
                command_id,
                "conflict",
                reason="target_busy",
                actor=dict(DEFAULT_ACTOR),
                payload={
                    "reason": "target_busy",
                    "busy_commands": sorted(
                        item.get("command_id") for item in busy
                    ),
                },
            )
            return {
                "ok": False,
                "code": "conflict",
                "command": self.commands.get(command_id),
                "reason": "target_busy",
            }

        # ---- ④ 执行 ------------------------------------------------
        if dry_run:
            return self._execute_dry_run(command, current)

        executor = executors_mod.get_executor(command.get("type"))
        if executor is None:
            return self._fail_command(
                command_id,
                _fail(
                    "没有执行器：%s" % command.get("type"),
                    type=command.get("type"),
                ),
            )

        self.commands.transition(
            command_id,
            "executing",
            actor=dict(DEFAULT_ACTOR),
            payload={"type": command.get("type"), "risk": risk},
        )
        try:
            result = executor(command, self._context(command))
        except PlatformError as exc:
            return self._fail_command(command_id, exc)
        except Exception as exc:  # noqa: BLE001 - 兜底：不许停在中间态
            return self._fail_command(
                command_id,
                PlatformError(
                    ErrorCategory.INTERNAL,
                    str(exc),
                    details={"command_id": command_id},
                ),
            )

        payload = {"result": result}
        run_id = result.get("run_id") if isinstance(result, dict) else None
        if isinstance(run_id, str):
            payload["run_id"] = run_id
        self.commands.transition(
            command_id,
            "executed",
            result=result,
            actor=dict(DEFAULT_ACTOR),
            payload=payload,
        )
        # L2 执行成功后把审批用掉（一次性）。
        if approval is not None and isinstance(approval, dict):
            approval_id = approval.get("approval_id")
            if isinstance(approval_id, str):
                try:
                    self.approvals.mark_used(approval_id)
                except PlatformError:
                    pass
        return {
            "ok": True,
            "code": "executed",
            "command": self.commands.get(command_id),
            "result": result,
            "reason": None,
        }

    # ---------- 内部工具 ----------

    def _execute_dry_run(self, command, current_revision) -> dict:
        """dry_run：永不执行、永不需要批准；结果里带 dry_run 与预览。

        状态走 proposed → approved → executing → executed：T1 的命令状态机
        没有 proposed → executed 这条边（COMMAND_TRANSITIONS 是封闭的），
        所以经 approved／executing 走到 executed，终态与要求一致。
        """
        command_id = command["command_id"]
        preview = self._preview(command, current_revision)
        result = {
            "dry_run": True,
            "preview": preview,
            "revision": current_revision,
            "risk": command.get("risk"),
            "type": command.get("type"),
        }
        self.commands.transition(
            command_id,
            "approved",
            reason="dry_run",
            actor=dict(DEFAULT_ACTOR),
            payload={
                "auto": True,
                "dry_run": True,
                "risk": command.get("risk"),
            },
        )
        self.commands.transition(
            command_id,
            "executing",
            actor=dict(DEFAULT_ACTOR),
            payload={"dry_run": True},
        )
        self.commands.transition(
            command_id,
            "executed",
            result=result,
            actor=dict(DEFAULT_ACTOR),
            payload={"result": result, "dry_run": True},
        )
        return {
            "ok": True,
            "code": "executed",
            "command": self.commands.get(command_id),
            "result": result,
            "reason": None,
        }

    def _preview(self, command, current_revision) -> dict:
        """dry_run 的预览：revision + risk + 会做什么。"""
        preview = {
            "revision": current_revision,
            "risk": command.get("risk"),
            "type": command.get("type"),
            "action": executors_mod.ACTION_BY_TYPE.get(
                command.get("type"), "该命令类型没有登记动作说明。"
            ),
        }
        fn = executors_mod.PREVIEWS.get(command.get("type"))
        if fn is not None:
            try:
                extra = fn(command, self._context(command))
            except PlatformError as exc:
                raise _fail(
                    "预览失败：%s" % exc.message,
                    command_id=command.get("command_id"),
                    error=exc.to_dict(),
                ) from exc
            if isinstance(extra, dict):
                preview.update(extra)
        return preview

    def _fail_command(self, command_id, exc) -> dict:
        """执行失败：置 failed（落 command.failed，带 error）。

        只在命令已经进入 executing 时用——状态机里 failed 只在 executing 之后
        才合法（proposed／approved 没有到 failed 的边）。
        """
        error = self._error_of(exc)
        try:
            self.commands.transition(
                command_id,
                "failed",
                reason=error.get("message"),
                error=error,
                actor=dict(DEFAULT_ACTOR),
                payload={"error": error},
            )
        except PlatformError:
            # 已经是终态就别再改：原样返回。
            pass
        return {
            "ok": False,
            "code": "failed",
            "command": self.commands.get(command_id),
            "error": error,
            "reason": error.get("message"),
        }

    def _conflict_command(self, command_id, exc) -> dict:
        """执行之前就失败（重算 revision 失败等）：置 conflict。

        proposed／approved → conflict 是状态机允许的边；这样命令一定落到
        终态，不会停在中间态（契约第 20 条）。
        """
        error = self._error_of(exc)
        try:
            self.commands.transition(
                command_id,
                "conflict",
                reason="revision_conflict",
                error=error,
                actor=dict(DEFAULT_ACTOR),
                payload={"reason": "revision_conflict", "error": error},
            )
        except PlatformError:
            pass
        return {
            "ok": False,
            "code": "conflict",
            "command": self.commands.get(command_id),
            "error": error,
            "reason": "revision_conflict",
        }

    @staticmethod
    def _error_of(exc) -> dict:
        """异常统一成可落盘的 error 字典。"""
        if isinstance(exc, PlatformError):
            return exc.to_dict()
        return {
            "category": ErrorCategory.INTERNAL.value,
            "message": str(exc),
            "retryable": False,
            "details": {},
        }

    def _deny(self, command, *, reason, extra=None, actor=None) -> None:
        """落一条 command.denied，**不改命令状态**。

        to_state 是命令当前的状态（查看器靠它判断命令停在哪儿）。
        """
        payload = {
            "command_id": command["command_id"],
            "to_state": command.get("state"),
            "from": command.get("state"),
            "reason": reason,
        }
        if extra:
            payload.update(extra)
        with self.events.transaction() as tx:
            tx.append(
                "command.denied",
                run_id=command.get("run_id"),
                actor=actor if isinstance(actor, dict) else dict(DEFAULT_ACTOR),
                payload=payload,
            )

    def _with_command(self, result) -> dict:
        """给审批结果补上命令记录。"""
        out = dict(result)
        approval = result.get("approval")
        if isinstance(approval, dict):
            command_id = approval.get("command_id")
            if isinstance(command_id, str):
                out["command"] = self.commands.get(command_id)
        return out

    @staticmethod
    def _ttl_of(request) -> int:
        """approval_ttl_seconds：缺省 1800，上限 86400。"""
        value = request.get("approval_ttl_seconds")
        if value is None:
            return DEFAULT_TTL_SECONDS
        if isinstance(value, bool) or not isinstance(value, int):
            raise _fail(
                "approval_ttl_seconds 必须是 %d..%d 的整数"
                % (MIN_TTL_SECONDS, MAX_TTL_SECONDS),
                approval_ttl_seconds=value,
            )
        if value < MIN_TTL_SECONDS or value > MAX_TTL_SECONDS:
            raise _fail(
                "approval_ttl_seconds 必须是 %d..%d 的整数"
                % (MIN_TTL_SECONDS, MAX_TTL_SECONDS),
                approval_ttl_seconds=value,
            )
        return value


# --------------------------------------------------------------------------
# HTTP 薄壳
# --------------------------------------------------------------------------
def _actor_of(body) -> dict | None:
    """请求体里的 actor{type,id}；没有或不成形就是 None。"""
    if not isinstance(body, dict):
        return None
    actor = body.get("actor")
    if not isinstance(actor, dict):
        return None
    if not isinstance(actor.get("type"), str) or not actor["type"]:
        return None
    if not isinstance(actor.get("id"), str) or not actor["id"]:
        return None
    return {"type": actor["type"], "id": actor["id"]}


def _make_handler(control: ControlPlane):
    """按控制面造一个 HTTP 处理器类。"""

    class ControlHandler(BaseHTTPRequestHandler):
        server_version = "CafeControlPlane/1.0"
        protocol_version = "HTTP/1.1"

        # 不往 stderr 刷访问日志（安静，且不泄露路径里的参数）。
        def log_message(self, fmt, *args):  # noqa: A003 - BaseHTTPRequestHandler 的接口
            return

        # ---------- 工具 ----------

        def _send(self, code: int, payload) -> None:
            body = _dumps(redact(payload)).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            try:
                self.wfile.write(body)
            except OSError:
                pass

        def _drain(self, length: int) -> None:
            """把请求体读掉扔了（超限时用），免得连接状态坏掉。"""
            remaining = int(length)
            cap = 16 * 1024 * 1024
            while remaining > 0:
                chunk = self.rfile.read(min(65536, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
                if length > cap:
                    self.close_connection = True
                    break

        def _read_body(self):
            """读请求体。返回 (body_dict, error_response)。"""
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except (TypeError, ValueError):
                return None, (400, {"ok": False, "code": "invalid_request",
                                    "reason": "Content-Length 不合法"})
            if length < 0:
                return None, (400, {"ok": False, "code": "invalid_request",
                                    "reason": "Content-Length 不合法"})
            if length > MAX_BODY_BYTES:
                # 超限：把请求体抽干（保持连接状态干净），再回 413。
                self._drain(length)
                return None, (413, {"ok": False, "code": "payload_too_large",
                                    "reason": "请求体超过 %d 字节" % MAX_BODY_BYTES})
            raw = self.rfile.read(length) if length else b""
            if not raw:
                return {}, None
            try:
                body = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                return None, (400, {"ok": False, "code": "invalid_request",
                                    "reason": "请求体不是合法 JSON"})
            if not isinstance(body, dict):
                return None, (400, {"ok": False, "code": "invalid_request",
                                    "reason": "请求体必须是对象"})
            return body, None

        # ---------- GET ----------

        def do_GET(self):  # noqa: N802 - BaseHTTPRequestHandler 的接口
            try:
                self._do_GET()
            finally:
                self.control.close_thread_resources()

        def _do_GET(self):
            path = urlparse(self.path).path.rstrip("/") or "/"
            if path == "/api/health":
                self._send(200, {
                    "ok": True,
                    "service": "control-plane",
                    "host": DEFAULT_HOST,
                    "commands": len(self.control.commands.list_commands(limit=1000)),
                })
                return
            if path.startswith("/api/commands/"):
                command_id = path[len("/api/commands/"):]
                result = self.control.status(command_id)
                self._send(200 if result.get("ok") else 404, result)
                return
            self._send(404, {"ok": False, "code": "not_found",
                             "reason": "没有这个端点：%s" % path})

        # ---------- POST ----------

        def do_POST(self):  # noqa: N802 - BaseHTTPRequestHandler 的接口
            try:
                self._do_POST()
            finally:
                self.control.close_thread_resources()

        def _do_POST(self):
            path = urlparse(self.path).path.rstrip("/") or "/"
            body, failure = self._read_body()
            if failure is not None:
                self._send(failure[0], failure[1])
                return

            actor = _actor_of(body)
            if actor is None:
                # 所有写端点都要 actor{type,id}。
                self._send(400, {
                    "ok": False,
                    "code": "invalid_request",
                    "reason": "写端点的请求体必须带 actor{type,id}",
                })
                return

            if path == "/api/commands":
                self._handle_propose(body, actor)
                return
            if path.startswith("/api/commands/") and path.endswith("/cancel"):
                command_id = path[len("/api/commands/"):-len("/cancel")]
                result = self.control.cancel_command(command_id, actor=actor)
                self._send(200 if result.get("ok") else 409, result)
                return
            if path.startswith("/api/commands/") and path.endswith("/execute"):
                # 附加端点：L2 命令批准后需要有人调它，否则命令永远停在
                # approved（契约要求的六个端点里没有执行入口）。
                command_id = path[len("/api/commands/"):-len("/execute")]
                result = self.control.execute(command_id)
                self._send(200 if result.get("ok") else 409, result)
                return
            if path.startswith("/api/approvals/") and path.endswith("/approve"):
                approval_id = path[len("/api/approvals/"):-len("/approve")]
                result = self.control.approve(approval_id, actor=actor)
                self._send(self._approval_status(result), result)
                return
            if path.startswith("/api/approvals/") and path.endswith("/reject"):
                approval_id = path[len("/api/approvals/"):-len("/reject")]
                result = self.control.reject(approval_id, actor=actor)
                self._send(self._approval_status(result), result)
                return
            self._send(404, {"ok": False, "code": "not_found",
                             "reason": "没有这个端点：%s" % path})

        # ---------- 分派 ----------

        def _handle_propose(self, body, actor) -> None:
            request = body.get("request")
            if not isinstance(request, dict):
                # 兼容扁平写法：整个请求体就是命令请求。
                request = {
                    key: value
                    for key, value in body.items()
                    if key != "actor"
                }
            else:
                request = dict(request)
            if not isinstance(request.get("requester"), dict):
                request["requester"] = dict(actor)
            result = self.control.propose(request)
            code = result.get("code")
            if code == "conflict":
                status = 409
            elif code in ("invalid_request", "rejected"):
                status = 400
            elif code in ("approval_required", "expired", "failed"):
                status = 409
            else:
                status = 200
            self._send(status, result)

        @staticmethod
        def _approval_status(result) -> int:
            code = result.get("code")
            if code == "granted" or code == "rejected":
                return 200
            if code in ("actor_not_human", "self_approval"):
                # 助手身份不是人 → 403（command.denied 由审批模块落）。
                return 403
            if code == "not_found":
                return 404
            return 400

    ControlHandler.control = control
    return ControlHandler


class ControlPlaneServer:
    """只绑 127.0.0.1 的控制面 HTTP 服务。"""

    def __init__(self, control: ControlPlane, host: str = DEFAULT_HOST,
                 port: int = DEFAULT_PORT):
        if host != DEFAULT_HOST:
            raise _fail(
                "控制面只绑 %s，不许绑别的地址（收到 %r）"
                % (DEFAULT_HOST, host),
                host=host,
                allowed=DEFAULT_HOST,
            )
        self.control = control
        self.host = host
        self.port = int(port)
        handler = _make_handler(control)
        self._httpd = ThreadingHTTPServer((host, self.port), handler)
        # 端口写 0 时系统会挑一个空闲端口：回读真实端口。
        self.port = int(self._httpd.server_address[1])

    @property
    def server_address(self):
        return self._httpd.server_address

    def serve_forever(self) -> None:
        self._httpd.serve_forever()

    def shutdown(self) -> None:
        self._httpd.shutdown()

    def server_close(self) -> None:
        self._httpd.server_close()


def build_server(events, data_dir, host: str = DEFAULT_HOST,
                 port: int = DEFAULT_PORT) -> ControlPlaneServer:
    """造一个控制面服务（先造核心，再包 HTTP）。"""
    control = ControlPlane(events, data_dir)
    return ControlPlaneServer(control, host=host, port=port)
