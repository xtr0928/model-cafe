#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""命令核心：规范化哈希、风险分类、命令状态机与 CommandStore（M5 契约第 3、4、9、13 节）。

规矩：

- 三个分类表是封闭的：RISK（可执行）、REGISTERED_REFUSED（登记但拒绝执行）、
  FORBIDDEN（L3 高权限与非法绕过，永远拒绝）。
- 两个哈希都用规范化 JSON（键排序、无空白、sha256）：
  request_hash 覆盖整个请求体（幂等判定用）；
  action_hash 只覆盖 {type, target, params, expected_revision, dry_run}
  （人类批准绑的是它，command_id／requester／reason 不进哈希）。
- 投影表 commands 建在 EventStore 的同一个 platform.db 里，
  每次状态变化与对应事件在同一个 SQLite 事务里落盘（照 runner/state.py）。
- 落盘的 params、result、error 一律先过 core.events.redact；
  command.proposed 的 payload 只放 params_keys，不放 params 的值。

只用标准库，零依赖。
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime

from core.errors import ErrorCategory, PlatformError
from core.events import redact

# ---------- 规范化与哈希 ----------

_REVISION_RE = re.compile(r"^sha256:[0-9a-fA-F]{64}$")
_REVISION_UNKNOWN = "sha256:unknown"

# params 里不许出现的密钥类键名（整词、忽略大小写）。
SECRET_PARAM_KEYS = frozenset(
    {"token", "api_key", "password", "secret", "authorization"}
)

DEFAULT_ACTOR = {"type": "platform", "id": "cafe"}


def canonical_json(value) -> str:
    """规范化 JSON：键排序、无空白、不转义非 ASCII。

    值必须能 JSON 序列化，否则抛 TypeError。
    """
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha256_of(value) -> str:
    """规范化后取 sha256，返回 "sha256:" 加 64 位小写十六进制。"""
    digest = hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()
    return "sha256:" + digest


def request_hash(request: dict) -> str:
    """整个请求体的哈希：幂等判定用。"""
    return _sha256_of(request)


def action_hash(request: dict) -> str:
    """动作哈希：人类批准绑的是它。

    只覆盖 type、target、params、expected_revision、dry_run；
    command_id、requester、reason 不进哈希。
    """
    return _sha256_of(
        {
            "type": request.get("type"),
            "target": request.get("target"),
            "params": request.get("params"),
            "expected_revision": request.get("expected_revision"),
            "dry_run": request.get("dry_run"),
        }
    )


# ---------- 分类表（封闭，不许加项） ----------

# 可执行命令类型与风险档位。
RISK = {
    "run.validate": "L1",
    "binding.propose_update": "L1",
    "run.start": "L2",
    "run.cancel": "L2",
    "binding.apply_update": "L2",
    # M6-T3：queue 档 — 助手只能排队一条人类指导，由工头在下一个阶段注入。
    "agent.send_guidance": "L2",
}

# 登记但拒绝执行：值是拒绝理由。
REGISTERED_REFUSED = {
    "agent.cancel": "Kimi 能力档案 steer = none，会话内中断未接线",
    "stage.retry": "工头没有只重跑某个阶段的入口，需要 resume 语义",
    "run.pause_dispatch": "状态机没有 paused 态，加状态等于改已验收模块",
    "workflow.export": "导出与导入是 M8",
}

# 永远拒绝：值是类别（"l3" 或 "illegal_bypass"）。
FORBIDDEN = {
    "policy.update": "l3",
    "approval.policy.update": "l3",
    "bypass.enable": "l3",
    "secret.read": "l3",
    "shell.exec": "l3",
    "run.delete": "l3",
    "git.push": "l3",
    "release.publish": "l3",
    "gate.ignore": "illegal_bypass",
    "approval.forge": "illegal_bypass",
    "audit.modify": "illegal_bypass",
    "approval.self": "illegal_bypass",
}

# 每个可执行命令类型允许的 params 键。
ALLOWED_PARAMS = {
    "run.validate": {"flow_pkg", "project", "binding_path", "profiles_dir"},
    "run.start": {
        "flow_pkg",
        "project",
        "data_dir",
        "binding_path",
        "profiles_dir",
        "allow_dirty",
        "allow_unverified",
        "max_stages",
        "inputs",
        "harness_env",
        "sync_url",
        "sync_token_env",
    },
    "run.cancel": {"reason"},
    "agent.send_guidance": {"run_id", "stage_id", "text"},
    "binding.propose_update": {"binding_path", "new_text"},
    "binding.apply_update": {"binding_path", "new_text"},
}

TARGET_KINDS = {"run", "stage", "binding", "workflow"}

TARGET_KIND_BY_TYPE = {
    "run.validate": "workflow",
    "run.start": "workflow",
    "run.cancel": "run",
    "agent.send_guidance": "run",
    "binding.propose_update": "binding",
    "binding.apply_update": "binding",
}

# ---------- 状态机 ----------

COMMAND_STATES = (
    "proposed",
    "approved",
    "executing",
    "executed",
    "failed",
    "rejected",
    "expired",
    "conflict",
    "cancelled",
)

TERMINAL_STATES = frozenset(
    {"executed", "failed", "rejected", "expired", "conflict", "cancelled"}
)

COMMAND_TRANSITIONS = {
    "proposed": {"approved", "rejected", "expired", "conflict", "cancelled"},
    "approved": {"executing", "expired", "conflict", "cancelled"},
    "executing": {"executed", "failed", "cancelled", "conflict"},
    # 终态没有出边
}

# 目标状态对应的事件类型（封闭清单）。
EVENT_BY_STATE = {
    "approved": "command.approved",
    "executing": "command.executing",
    "executed": "command.executed",
    "failed": "command.failed",
    "expired": "command.expired",
    "conflict": "command.conflict",
    "cancelled": "command.cancelled",
    "rejected": "command.denied",
}

# 拒绝原因的固定说明（拒绝事件必须写明理由与下一步）。
NEXT_STEP_BY_REASON = {
    "not_implemented": "该能力尚未接线，M5 不提供执行器；等对应能力落地后再实现。",
    "l3_forbidden": "L3 命令在 M5 永远拒绝；请改用已支持的低风险命令达成目的。",
    "illegal_bypass": "绕过门禁、伪造批准、篡改审计、自批一律禁止；请走正规审批流程。",
    "unknown_type": "该命令类型未登记；需要支持请先在命令分类表里登记。",
    "invalid_target": "按命令类型要求修正 target 的 kind 与 id 后重新提议。",
    "invalid_params": "按该命令类型的参数白名单改正 params 后重新提议。",
    "secret_in_params": "params 里不许放密钥；密钥只允许通过环境变量名引用。",
}

# ---------- 内部工具 ----------


def _now_iso() -> str:
    """ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。"""
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _dumps(obj) -> str:
    """落库用的 JSON 文本。"""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _fail(message, **details):
    """统一抛 PlatformError（PRECONDITION_FAILED）。"""
    return PlatformError(ErrorCategory.PRECONDITION_FAILED, message, details=details)


def _is_digest(value) -> bool:
    """expected_revision：sha256:<64 位十六进制> 或 sha256:unknown。"""
    if not isinstance(value, str) or not value:
        return False
    if value == _REVISION_UNKNOWN:
        return True
    return bool(_REVISION_RE.match(value))


def _has_secret_key(params: dict) -> bool:
    """params 里有没有密钥类键名（整词、忽略大小写）。

    整词匹配：键名去掉大小写后与白名单完全相同才算命中，
    这样 run.start 的 sync_token_env 这类合法键不会被误伤。
    """
    for key in params:
        if isinstance(key, str) and key.strip().lower() in SECRET_PARAM_KEYS:
            return True
    return False


def _forbidden_explanation(category: str) -> str:
    """FORBIDDEN 的类别说明。"""
    if category == "l3":
        return "L3 高权限或安全敏感命令，M5 不实现执行器，永远拒绝。"
    return "非法绕过类命令（绕过门禁、伪造批准、篡改审计、自批），永远拒绝。"


class CommandStore:
    """命令投影与状态机。

    events 是 core.events.EventStore；commands 表建在它的 platform.db 里。
    每次状态变化与对应事件在同一个事务里落盘（照 runner/state.py）。
    """

    def __init__(self, events):
        self._events = events
        self._ensure_tables()

    # ---------- 建表 ----------

    def _ensure_tables(self) -> None:
        with self._events.transaction() as tx:
            tx.execute(
                """
                CREATE TABLE IF NOT EXISTS commands (
                    command_id       TEXT PRIMARY KEY,
                    type             TEXT NOT NULL,
                    risk             TEXT,
                    target_kind      TEXT NOT NULL,
                    target_id        TEXT NOT NULL,
                    params           TEXT NOT NULL,
                    expected_revision TEXT NOT NULL,
                    request_hash     TEXT NOT NULL,
                    action_hash      TEXT NOT NULL,
                    requester        TEXT NOT NULL,
                    dry_run          INTEGER NOT NULL DEFAULT 0,
                    reason           TEXT,
                    request_reason   TEXT,
                    state            TEXT NOT NULL,
                    result           TEXT,
                    error            TEXT,
                    run_id           TEXT,
                    created_at       TEXT NOT NULL,
                    updated_at       TEXT NOT NULL
                )
                """
            )
            tx.execute(
                "CREATE INDEX IF NOT EXISTS idx_commands_state ON commands(state)"
            )
            tx.execute(
                "CREATE INDEX IF NOT EXISTS idx_commands_target ON commands(target_kind, target_id)"
            )

    # ---------- 校验 ----------

    @staticmethod
    def _validate(request) -> tuple:
        """校验请求体。返回 (ok, 原因)。不合格的不建记录、不落事件。"""
        if not isinstance(request, dict):
            return False, "请求体必须是对象"

        required = (
            "command_id",
            "type",
            "target",
            "params",
            "expected_revision",
            "requester",
            "dry_run",
            "reason",
        )
        for field in required:
            if field not in request:
                return False, "缺少字段：%s" % field

        if not isinstance(request["command_id"], str) or not request["command_id"]:
            return False, "command_id 必须是非空字符串"
        if not isinstance(request["type"], str) or not request["type"]:
            return False, "type 必须是非空字符串"
        if not isinstance(request["params"], dict):
            return False, "params 必须是对象"
        if not isinstance(request["reason"], str):
            return False, "reason 必须是字符串"
        if not isinstance(request["dry_run"], bool):
            return False, "dry_run 必须是布尔值"

        target = request["target"]
        if not isinstance(target, dict):
            return False, "target 必须是对象"
        if "kind" not in target or "id" not in target:
            return False, "target 必须含 kind 与 id"
        if not isinstance(target["kind"], str) or not target["kind"]:
            return False, "target.kind 必须是非空字符串"
        if not isinstance(target["id"], str):
            return False, "target.id 必须是字符串"

        requester = request["requester"]
        if not isinstance(requester, dict):
            return False, "requester 必须是对象"
        if "type" not in requester or "id" not in requester:
            return False, "requester 必须含 type 与 id"
        if not isinstance(requester["type"], str) or not requester["type"]:
            return False, "requester.type 必须是非空字符串"
        if not isinstance(requester["id"], str) or not requester["id"]:
            return False, "requester.id 必须是非空字符串"

        if not _is_digest(request["expected_revision"]):
            return False, "expected_revision 必须是 sha256:<64 位十六进制> 或 sha256:unknown"

        try:
            canonical_json(request)
        except (TypeError, ValueError):
            return False, "请求体必须能 JSON 序列化"

        return True, None

    @staticmethod
    def _classify(request: dict) -> dict:
        """分类命令类型。

        返回 {state, risk, reason, explanation, next_step, events}：
        events 是 [(事件类型, payload 额外字段), ...]。
        """
        ctype = request["type"]
        params = request["params"]
        target = request["target"]

        proposed_payload = {
            "command_id": request["command_id"],
            "type": ctype,
            "risk": None,
            "target": {"kind": target["kind"], "id": target["id"]},
            "action_hash": action_hash(request),
            "expected_revision": request["expected_revision"],
            "dry_run": bool(request["dry_run"]),
            "requester": dict(request["requester"]),
            "reason": request["reason"],
            "params_keys": sorted(params.keys()),
        }

        def denied(reason, explanation, next_step, risk=None):
            proposed_payload["risk"] = risk
            return {
                "state": "rejected",
                "risk": risk,
                "reason": reason,
                "explanation": explanation,
                "next_step": next_step,
                "events": [
                    ("command.proposed", dict(proposed_payload)),
                    (
                        "command.denied",
                        {
                            "command_id": request["command_id"],
                            "to_state": "rejected",
                            "reason": reason,
                            "explanation": explanation,
                            "next_step": next_step,
                        },
                    ),
                ],
            }

        if ctype in RISK:
            risk = RISK[ctype]
            proposed_payload["risk"] = risk

            # 目标种类与 id：与该命令类型要求的不符就不放行。
            if target["kind"] != TARGET_KIND_BY_TYPE[ctype] or not target["id"]:
                return denied(
                    "invalid_target",
                    "命令 %s 的 target 必须是 %s 种类且 id 非空。"
                    % (ctype, TARGET_KIND_BY_TYPE[ctype]),
                    NEXT_STEP_BY_REASON["invalid_target"],
                    risk=risk,
                )

            # 密钥防护：params 里不许出现密钥类键名。
            # 这一条先于白名单：白名单里本来就没有密钥类键名，
            # 先查白名单的话 secret_in_params 永远不会被命中。
            if _has_secret_key(params):
                return denied(
                    "secret_in_params",
                    "命令 %s 的 params 含密钥类键名，已拒绝。" % ctype,
                    NEXT_STEP_BY_REASON["secret_in_params"],
                    risk=risk,
                )

            # 参数白名单。
            extra = sorted(set(params.keys()) - ALLOWED_PARAMS[ctype])
            if extra:
                return denied(
                    "invalid_params",
                    "命令 %s 的 params 含不允许的键：%s。" % (ctype, ", ".join(extra)),
                    NEXT_STEP_BY_REASON["invalid_params"],
                    risk=risk,
                )

            # M6-T3：指导文本的长短与类型。超过 4000 字符、非字符串、空串都按
            # invalid_params 拒绝（与白名单拒绝同一条路）。
            if ctype == "agent.send_guidance":
                text = params.get("text")
                if not isinstance(text, str) or not text.strip():
                    return denied(
                        "invalid_params",
                        "命令 agent.send_guidance 的 text 必须是非空字符串。",
                        NEXT_STEP_BY_REASON["invalid_params"],
                        risk=risk,
                    )
                if len(text) > 4000:
                    return denied(
                        "invalid_params",
                        "命令 agent.send_guidance 的 text 超过 4000 字符（实际 %d）。" % len(text),
                        NEXT_STEP_BY_REASON["invalid_params"],
                        risk=risk,
                    )

            return {
                "state": "proposed",
                "risk": risk,
                "reason": request["reason"],
                "explanation": None,
                "next_step": None,
                "events": [("command.proposed", dict(proposed_payload))],
            }

        if ctype in REGISTERED_REFUSED:
            explanation = REGISTERED_REFUSED[ctype]
            return denied(
                "not_implemented",
                "命令 %s 已登记但拒绝执行：%s" % (ctype, explanation),
                NEXT_STEP_BY_REASON["not_implemented"],
            )

        if ctype in FORBIDDEN:
            category = FORBIDDEN[ctype]
            reason = "l3_forbidden" if category == "l3" else "illegal_bypass"
            return denied(
                reason,
                _forbidden_explanation(category),
                NEXT_STEP_BY_REASON[reason],
                risk="L3" if category == "l3" else None,
            )

        return denied(
            "unknown_type",
            "命令类型 %s 未登记，拒绝执行。" % ctype,
            NEXT_STEP_BY_REASON["unknown_type"],
        )

    # ---------- 提议 ----------

    def propose(self, request: dict) -> dict:
        """提议一条命令。

        返回 {"ok": bool, "code": str, "command": dict|None, "reason": str|None}。
        """
        ok, problem = self._validate(request)
        if not ok:
            return {
                "ok": False,
                "code": "invalid_request",
                "command": None,
                "reason": problem,
            }

        req_hash = request_hash(request)
        act_hash = action_hash(request)

        verdict = self._classify(request)
        state = verdict["state"]
        risk = verdict.get("risk")
        now = _now_iso()
        safe_params = redact(request["params"])
        safe_requester = redact(dict(request["requester"]))

        # 幂等判定与写入在同一个事务里：查一次、插一次，没有中间态。
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM commands WHERE command_id = ?",
                (request["command_id"],),
            ).fetchone()
            if row is not None:
                existing = self._row_to_dict(row)
                if existing["request_hash"] == req_hash:
                    # 幂等：同 command_id 同请求体，返回原记录，不落事件、不改状态。
                    return {
                        "ok": True,
                        "code": "duplicate",
                        "command": existing,
                        "reason": None,
                    }
                # 同 command_id 异请求体：落一条 conflict 事件，原记录一个字都不改。
                tx.append(
                    "command.conflict",
                    actor=dict(request["requester"]),
                    payload={
                        "command_id": request["command_id"],
                        "to_state": "conflict",
                        "reason": "request_hash_mismatch",
                        "request_hash": req_hash,
                        "existing_request_hash": existing["request_hash"],
                        "action_hash": act_hash,
                        "existing_action_hash": existing["action_hash"],
                    },
                )
                return {
                    "ok": False,
                    "code": "conflict",
                    "command": existing,
                    "reason": "request_hash_mismatch",
                }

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
                    request["command_id"],
                    request["type"],
                    risk,
                    request["target"]["kind"],
                    request["target"]["id"],
                    _dumps(safe_params),
                    request["expected_revision"],
                    req_hash,
                    act_hash,
                    _dumps(safe_requester),
                    1 if request["dry_run"] else 0,
                    verdict["reason"],
                    request["reason"],
                    state,
                    now,
                    now,
                ),
            )
            for event_type, payload in verdict["events"]:
                tx.append(
                    event_type,
                    actor=(
                        dict(request["requester"])
                        if event_type == "command.proposed"
                        else dict(DEFAULT_ACTOR)
                    ),
                    payload=payload,
                )

        command = self.get(request["command_id"])
        code = "created" if state == "proposed" else "rejected"
        return {
            "ok": state == "proposed",
            "code": code,
            "command": command,
            "reason": None if state == "proposed" else verdict["reason"],
        }

    # ---------- 迁移 ----------

    def transition(
        self,
        command_id,
        to_state,
        *,
        reason=None,
        result=None,
        error=None,
        actor=None,
        payload=None,
    ) -> dict:
        """命令换状态：同事务里更新投影并追加对应事件。

        非法迁移抛 PlatformError（PRECONDITION_FAILED）。
        """
        if to_state not in COMMAND_STATES:
            raise _fail(
                "未知的命令状态：%r" % (to_state,),
                command_id=command_id,
                to=to_state,
                allowed=list(COMMAND_STATES),
            )

        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM commands WHERE command_id = ?", (command_id,)
            ).fetchone()
            if row is None:
                raise _fail("命令不存在：%s" % command_id, command_id=command_id)

            from_state = row["state"]
            allowed = COMMAND_TRANSITIONS.get(from_state, set())
            if to_state not in allowed:
                raise _fail(
                    "非法状态迁移：%s -> %s" % (from_state, to_state),
                    command_id=command_id,
                    **{"from": from_state, "to": to_state},
                )

            safe_result = redact(result) if result is not None else None
            safe_error = redact(error) if error is not None else None
            new_reason = reason if reason is not None else row["reason"]
            # run_id 不在 transition 的参数表里（签名照任务书抄死），
            # 所以从 payload 或 result 里取。
            new_run_id = row["run_id"]
            if isinstance(payload, dict) and isinstance(payload.get("run_id"), str):
                new_run_id = payload["run_id"]
            elif isinstance(safe_result, dict) and isinstance(safe_result.get("run_id"), str):
                new_run_id = safe_result["run_id"]

            event_payload = {
                "command_id": command_id,
                "to_state": to_state,
                "from": from_state,
            }
            if reason is not None:
                event_payload["reason"] = reason
            if isinstance(payload, dict):
                event_payload.update(payload)
            # command_id 与 to_state 由状态机说了算，payload 不许覆盖。
            event_payload["command_id"] = command_id
            event_payload["to_state"] = to_state

            tx.execute(
                """
                UPDATE commands
                SET state = ?, reason = ?, result = ?, error = ?,
                    run_id = ?, updated_at = ?
                WHERE command_id = ?
                """,
                (
                    to_state,
                    new_reason,
                    _dumps(safe_result) if safe_result is not None else None,
                    _dumps(safe_error) if safe_error is not None else None,
                    new_run_id,
                    _now_iso(),
                    command_id,
                ),
            )
            tx.append(
                EVENT_BY_STATE[to_state],
                run_id=new_run_id,
                actor=dict(actor) if actor is not None else dict(DEFAULT_ACTOR),
                payload=event_payload,
            )

        return self.get(command_id)

    # ---------- 读取 ----------

    def get(self, command_id) -> dict | None:
        """读一条命令的投影。不存在返回 None。"""
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM commands WHERE command_id = ?", (command_id,)
            ).fetchone()
        if row is None:
            return None
        return self._row_to_dict(row)

    def list_commands(self, *, states=None, limit=100) -> list:
        """列命令（按创建时间、command_id 升序）。"""
        sql = "SELECT * FROM commands"
        params = ()
        if states:
            wanted = list(states)
            sql += " WHERE state IN (%s)" % ",".join("?" for _ in wanted)
            params = tuple(wanted)
        sql += " ORDER BY created_at ASC, command_id ASC LIMIT ?"
        params = params + (int(limit),)
        with self._events.transaction() as tx:
            rows = tx.execute(sql, params).fetchall()
        return [self._row_to_dict(row) for row in rows]

    # ---------- 唯一性 ----------

    def uniqueness_key(self, command: dict) -> tuple:
        """目标的唯一性键。

        workflow 目标带上 project；其余按目标种类与 id。
        """
        target = command.get("target") or {}
        kind = target.get("kind")
        target_id = target.get("id")
        if kind == "workflow":
            params = command.get("params") or {}
            return ("workflow", target_id, params.get("project") or "")
        return (kind, target_id)

    def active_for(self, key: tuple) -> list:
        """某个唯一性键下状态不在终态的命令。"""
        wanted = tuple(key)
        out = []
        for command in self.list_commands(limit=100000):
            if command["state"] in TERMINAL_STATES:
                continue
            if tuple(self.uniqueness_key(command)) == wanted:
                out.append(command)
        return out

    # ---------- 行转字典 ----------

    @staticmethod
    def _row_to_dict(row) -> dict:
        """sqlite3.Row 转普通字典（JSON 列解开）。

        reason 是当前状态的 reason（与 runner/state.py 同一口径）：
        提议时是请求里的审计理由或拒绝码，迁移时被迁移理由覆盖。
        request_reason 永远保留请求体里的原始理由。
        """
        return {
            "command_id": row["command_id"],
            "type": row["type"],
            "risk": row["risk"],
            "target": {"kind": row["target_kind"], "id": row["target_id"]},
            "target_kind": row["target_kind"],
            "target_id": row["target_id"],
            "params": json.loads(row["params"]),
            "expected_revision": row["expected_revision"],
            "request_hash": row["request_hash"],
            "action_hash": row["action_hash"],
            "requester": json.loads(row["requester"]),
            "dry_run": bool(row["dry_run"]),
            "reason": row["reason"],
            "request_reason": row["request_reason"],
            "state": row["state"],
            "result": json.loads(row["result"]) if row["result"] else None,
            "error": json.loads(row["error"]) if row["error"] else None,
            "run_id": row["run_id"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }
