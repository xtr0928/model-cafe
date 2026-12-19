#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""执行器：把一条命令真的做掉（M5 契约第 7 节、13.10 与 13.13 节）。

规矩：

- EXECUTORS 是 type -> callable(command, context) -> dict 的注册表；
  register(type, fn) 往里放。自验用计数桩替换某个 type 来断言
  「恰好执行一次」。
- **执行器不落事件**（command.executed 由服务层统一落）；执行器只管做事
  与返回值。唯一的例外是 run.cancel：它要落 run.cancel_requested，
  那是取消请求本身的登记，不是命令的状态变化。
- run.validate **不建 run 记录、不落 run 相关事件**：只跑校验、体检，
  返回结论。
- run.start 的「命令 executed」只表示**运行已启动**，不表示运行跑完了。
- run.cancel 的「命令 executed」只表示**取消请求已登记**，不表示已经取消
  （契约第 7 节）。
- run_control 表建在 EventStore 的同一个 platform.db 里：run_id 主键、
  cancel_requested（0/1）、reason、updated_at。工头在每个阶段开始前与
  每轮结束后读它（契约 13.10）。

只用标准库，零依赖。
"""

from __future__ import annotations

import difflib
import hashlib
import os
import shutil
import sys
import tempfile
import threading
from datetime import datetime
from pathlib import Path

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

import flowpkg  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.ids import new_id  # noqa: E402
from runner import binding as binding_mod  # noqa: E402
from runner import flow as flow_mod  # noqa: E402
from runner import preflight as preflight_mod  # noqa: E402

__all__ = [
    "EXECUTORS",
    "PREVIEWS",
    "ensure_run_control_table",
    "get_executor",
    "register",
    "register_preview",
    "request_cancel",
]

#: type -> callable(command, context) -> dict
EXECUTORS = {}

#: type -> callable(command, context) -> dict（dry_run 的预览，不做事）
PREVIEWS = {}

DEFAULT_ACTOR = {"type": "platform", "id": "cafe"}

#: 每个命令类型「会做什么」的一句话（dry_run 预览用）。
ACTION_BY_TYPE = {
    "run.validate": "跑工作流包十项校验、解析工作流、读本机绑定并做体检；不建 run 记录，不改任何文件。",
    "run.start": "按阶段表在后台线程里起一次工作流运行。",
    "run.cancel": "把取消请求登记到 run_control 表（cancel_requested=1）并落 run.cancel_requested。",
    "binding.propose_update": "算本机绑定的 unified diff 预览；不落盘。",
    "binding.apply_update": "先备份 platform.toml 为 platform.toml.bak，再写入新的绑定内容。",
    "agent.send_guidance": "把一条人类指导排进队列（queue 档），由工头在下一个阶段注入；不打断当前轮。",
}


# --------------------------------------------------------------------------
# 小工具
# --------------------------------------------------------------------------
def _now_iso() -> str:
    """ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。"""
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _fail(message, **details):
    """统一抛 PlatformError（PRECONDITION_FAILED）。"""
    return PlatformError(
        ErrorCategory.PRECONDITION_FAILED, message, details=details
    )


def _sha256_text(text: str) -> str:
    """文本的 sha256，格式 "sha256:" 加 64 位小写十六进制。"""
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def _read_text(path) -> str:
    """读文本文件；读不出来抛 PlatformError（IO 错误归 PRECONDITION_FAILED）。"""
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise _fail(
            "文件读不出来：%s（%s）" % (path, exc),
            path=str(path),
            error=str(exc),
        ) from exc


def _params(command) -> dict:
    """命令的 params（没有就是空表）。"""
    values = command.get("params") if isinstance(command, dict) else None
    return values if isinstance(values, dict) else {}


def _context_value(context, key, default=None):
    """从 context 里取一个值（context 是字典）。"""
    if isinstance(context, dict):
        value = context.get(key, default)
    else:
        value = getattr(context, key, default)
    return default if value is None else value


# --------------------------------------------------------------------------
# 注册表
# --------------------------------------------------------------------------
def register(type_name, fn) -> None:
    """注册（或替换）一个执行器。"""
    if not isinstance(type_name, str) or not type_name:
        raise _fail("执行器类型必须是非空字符串", type=type_name)
    if not callable(fn):
        raise _fail("执行器必须是可调用对象", type=type_name)
    EXECUTORS[type_name] = fn


def register_preview(type_name, fn) -> None:
    """注册一个 dry_run 预览函数（不做事，只返回会做什么）。"""
    if not isinstance(type_name, str) or not type_name:
        raise _fail("预览类型必须是非空字符串", type=type_name)
    if not callable(fn):
        raise _fail("预览函数必须是可调用对象", type=type_name)
    PREVIEWS[type_name] = fn


def get_executor(type_name):
    """取执行器；没有就是 None。"""
    return EXECUTORS.get(type_name)


# --------------------------------------------------------------------------
# run_control：取消标志
# --------------------------------------------------------------------------
def ensure_run_control_table(events) -> None:
    """建 run_control 表（幂等）。建在 events 的同一个 platform.db 里。"""
    with events.transaction() as tx:
        tx.execute(
            """
            CREATE TABLE IF NOT EXISTS run_control (
                run_id          TEXT PRIMARY KEY,
                cancel_requested INTEGER NOT NULL DEFAULT 0,
                reason          TEXT,
                updated_at      TEXT NOT NULL
            )
            """
        )


def read_run_control(events, run_id) -> dict:
    """读一条 run_control；表不存在或没有这行都返回默认值（没有取消请求）。"""
    default = {
        "run_id": run_id,
        "cancel_requested": 0,
        "reason": None,
        "updated_at": None,
    }
    try:
        with events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM run_control WHERE run_id = ?", (run_id,)
            ).fetchone()
    except Exception:  # noqa: BLE001 - 表不存在（老数据目录）按没有取消请求处理
        return default
    if row is None:
        return default
    return {
        "run_id": row["run_id"],
        "cancel_requested": int(row["cancel_requested"] or 0),
        "reason": row["reason"],
        "updated_at": row["updated_at"],
    }


def request_cancel(events, run_id, *, reason=None) -> dict:
    """登记取消请求：cancel_requested 置 1（幂等），落 run.cancel_requested。

    幂等口径：**只有第一次登记（0 -> 1）才落事件**；重复调用不报错、
    不重复留痕，行的 reason 与 updated_at 仍会更新。
    """
    if not isinstance(run_id, str) or not run_id:
        raise _fail("取消请求必须带 run_id", run_id=run_id)
    ensure_run_control_table(events)

    now = _now_iso()
    with events.transaction() as tx:
        row = tx.execute(
            "SELECT * FROM run_control WHERE run_id = ?", (run_id,)
        ).fetchone()
        first = row is None or not int(row["cancel_requested"] or 0)
        tx.execute(
            """
            INSERT INTO run_control
                (run_id, cancel_requested, reason, updated_at)
            VALUES (?, 1, ?, ?)
            ON CONFLICT(run_id) DO UPDATE SET
                cancel_requested = 1,
                reason = excluded.reason,
                updated_at = excluded.updated_at
            """,
            (run_id, reason, now),
        )
        row = tx.execute(
            "SELECT * FROM run_control WHERE run_id = ?", (run_id,)
        ).fetchone()
        if first:
            tx.append(
                "run.cancel_requested",
                run_id=run_id,
                actor=dict(DEFAULT_ACTOR),
                payload={"run_id": run_id, "reason": reason},
            )
    return {
        "run_id": row["run_id"],
        "cancel_requested": int(row["cancel_requested"] or 0),
        "reason": row["reason"],
        "updated_at": row["updated_at"],
    }


# --------------------------------------------------------------------------
# 执行器一：run.validate（L1）
# --------------------------------------------------------------------------
def exec_run_validate(command, context) -> dict:
    """跑十项校验、解析工作流、读绑定、跑体检；**不建 run 记录、不落事件**。

    findings 非空或体检被拦 → 抛 PlatformError（PRECONDITION_FAILED），
    由调用方把命令置 failed。
    """
    params = _params(command)
    pkg = params.get("flow_pkg")
    binding_path = params.get("binding_path")
    profiles_dir = params.get("profiles_dir") or _context_value(
        context, "profiles_dir"
    )
    if not pkg:
        raise _fail("run.validate 需要 params 里的 flow_pkg")
    if not binding_path:
        raise _fail("run.validate 需要 params 里的 binding_path")
    if not profiles_dir:
        raise _fail("run.validate 需要 params 里的 profiles_dir")

    # 十项校验：flowpkg.validate 返回 Finding 列表（没有 WARN 档）。
    findings = [str(item) for item in flowpkg.validate(str(pkg))]

    # 解析工作流：load_flow 遇到 ERROR 级结论会抛 PlatformError，
    # details 里带每条结论——正好当 findings 用。
    try:
        flow = flow_mod.load_flow(str(pkg))
    except PlatformError as exc:
        details = dict(exc.details or {})
        if findings:
            details.setdefault("findings", findings)
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED, exc.message, details=details
        ) from exc

    if findings:
        raise _fail(
            "工作流包校验不通过：%s" % pkg,
            pkg=str(pkg),
            findings=findings,
        )

    # 本机绑定。
    bind = binding_mod.load_binding(str(binding_path))

    # 体检。
    try:
        report = preflight_mod.preflight(
            flow,
            bind,
            profiles_dir=str(profiles_dir),
            allow_unverified=bool(params.get("allow_unverified", False)),
        )
    except PlatformError as exc:
        details = dict(exc.details or {})
        details.setdefault("pkg", str(pkg))
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED, exc.message, details=details
        ) from exc

    payload = preflight_mod.report_payload(report)
    if not payload.get("ok") or payload.get("blocked"):
        raise _fail(
            "体检未通过：%s" % pkg,
            pkg=str(pkg),
            blocked=list(payload.get("blocked") or []),
            checks=payload.get("checks"),
        )

    return {
        "findings": findings,
        "flow_id": flow.id,
        "workflow_hash": flow.workflow_hash,
        "preflight": payload,
    }


# --------------------------------------------------------------------------
# 执行器二：run.start（L2）
# --------------------------------------------------------------------------
def exec_run_start(command, context) -> dict:
    """生成 run_id，在后台线程里起 run_workflow。

    **命令 executed 只表示「运行已启动」**（契约第 7 节）。
    """
    params = _params(command)
    pkg = params.get("flow_pkg")
    project = params.get("project")
    binding_path = params.get("binding_path")
    profiles_dir = params.get("profiles_dir") or _context_value(
        context, "profiles_dir"
    )
    data_dir = params.get("data_dir") or _context_value(context, "data_dir")
    if not pkg or not project or not binding_path or not data_dir:
        raise _fail(
            "run.start 需要 params 里的 flow_pkg、project、binding_path 与 data_dir"
        )

    run_id = new_id("run")
    max_stages = params.get("max_stages")
    allow_dirty = bool(params.get("allow_dirty", False))
    allow_unverified = bool(params.get("allow_unverified", False))
    inputs = params.get("inputs") if isinstance(params.get("inputs"), dict) else {}
    harness_env = (
        params.get("harness_env")
        if isinstance(params.get("harness_env"), dict)
        else {}
    )
    sync_url = params.get("sync_url")
    sync_token_env = params.get("sync_token_env")

    def _worker():
        # 放在函数里导入：runner 模块顶层会拉起 harness 相关依赖。
        try:
            from runner.runner import run_workflow
        except Exception:  # noqa: BLE001 - 导入失败也不许拖垮控制面
            return
        try:
            run_workflow(
                flow_pkg=pkg,
                project=project,
                data_dir=data_dir,
                binding_path=binding_path,
                profiles_dir=profiles_dir,
                allow_dirty=allow_dirty,
                allow_unverified=allow_unverified,
                max_stages=max_stages,
                inputs=inputs,
                harness_env=harness_env,
                sync_url=sync_url,
                sync_token_env=sync_token_env,
                run_id=run_id,
            )
        except Exception:  # noqa: BLE001 - 工头自己落终态与失败事件
            pass

    thread = threading.Thread(
        target=_worker, name="cafe-run-%s" % run_id, daemon=True
    )
    thread.start()
    return {"run_id": run_id, "started": True}


# --------------------------------------------------------------------------
# 执行器三：run.cancel（L2）
# --------------------------------------------------------------------------
def exec_run_cancel(command, context) -> dict:
    """登记取消请求。**命令 executed 只表示「取消请求已登记」**。"""
    target = command.get("target") if isinstance(command, dict) else None
    target = target if isinstance(target, dict) else {}
    run_id = target.get("id") or command.get("run_id")
    if not run_id:
        raise _fail("run.cancel 需要 target.id 里的 run_id")
    params = _params(command)
    reason = params.get("reason")
    events = _context_value(context, "events")
    if events is None:
        raise _fail("run.cancel 需要事件中心")
    row = request_cancel(events, run_id, reason=reason)
    return {
        "run_id": run_id,
        "cancel_requested": True,
        "reason": row.get("reason"),
        "control": row,
    }


# --------------------------------------------------------------------------
# 执行器四、五：绑定改绑
# --------------------------------------------------------------------------
def _binding_diff(path, new_text) -> str:
    """当前绑定内容与新内容的 unified diff（纯内存，不落盘）。"""
    current = _read_text(path)
    diff = difflib.unified_diff(
        current.splitlines(keepends=True),
        str(new_text).splitlines(keepends=True),
        fromfile="%s.current" % path,
        tofile="%s.proposed" % path,
    )
    return "".join(diff)


def exec_binding_propose_update(command, context) -> dict:
    """算改绑 diff，**不落盘**。"""
    params = _params(command)
    path = params.get("binding_path")
    new_text = params.get("new_text")
    if not path:
        raise _fail("binding.propose_update 需要 params 里的 binding_path")
    if not isinstance(new_text, str):
        raise _fail("binding.propose_update 需要 params 里的 new_text（字符串）")
    current = _read_text(path)
    return {
        "diff": _binding_diff(path, new_text),
        "current_sha256": _sha256_text(current),
    }


def exec_binding_apply_update(command, context) -> dict:
    """写新绑定：先备份，再写；写之前必须先验一遍新内容能解析。

    解析不了就抛 PlatformError（PRECONDITION_FAILED），**原文件一个字节
    都不许动**（连 .bak 都不写）。
    """
    params = _params(command)
    path = params.get("binding_path")
    new_text = params.get("new_text")
    if not path:
        raise _fail("binding.apply_update 需要 params 里的 binding_path")
    if not isinstance(new_text, str):
        raise _fail("binding.apply_update 需要 params 里的 new_text（字符串）")

    target = Path(path)
    if not target.exists():
        raise _fail("绑定文件不存在：%s" % path, binding_path=str(path))

    # 1. 先把新内容落到临时文件，用 load_binding 验一遍能解析。
    temp_dir = tempfile.mkdtemp(prefix="cafe-binding-")
    temp_path = os.path.join(temp_dir, "platform.toml")
    try:
        with open(temp_path, "w", encoding="utf-8") as handle:
            handle.write(new_text)
        try:
            binding_mod.load_binding(temp_path)
        except PlatformError as exc:
            raise _fail(
                "新绑定内容解析不了，原文件一个字节都没改：%s" % exc.message,
                binding_path=str(path),
                error=exc.to_dict(),
            ) from exc
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

    # 2. 备份，再写新内容。
    backup = "%s.bak" % path
    try:
        shutil.copyfile(str(path), backup)
    except OSError as exc:
        raise _fail(
            "备份写不出来：%s（%s）" % (backup, exc),
            binding_path=str(path),
            backup=backup,
            error=str(exc),
        ) from exc
    try:
        with open(str(path), "w", encoding="utf-8") as handle:
            handle.write(new_text)
    except OSError as exc:
        raise _fail(
            "绑定写不进去：%s（%s）" % (path, exc),
            binding_path=str(path),
            error=str(exc),
        ) from exc

    return {
        "written": str(path),
        "backup": backup,
        "new_sha256": _sha256_text(new_text),
    }


# --------------------------------------------------------------------------
# 执行器六：人类指导（queue 档，M6-T3）
# --------------------------------------------------------------------------
def _exec_agent_send_guidance(command, context) -> dict:
    """把一条人类指导排进队列（queue 档）。

    只排不注入：工头在**下一个阶段**渲染提示词时取走它（不打断当前轮）。
    **执行器不落 command.executed**（由服务层统一落）。
    """
    params = _params(command)
    target = command.get("target") if isinstance(command, dict) else None
    target = target if isinstance(target, dict) else {}
    run_id = params.get("run_id") or target.get("id")
    if not isinstance(run_id, str) or not run_id.strip():
        raise _fail("agent.send_guidance 需要 run_id（params.run_id 或 target.id）")
    events = _context_value(context, "events")
    if events is None:
        raise _fail("agent.send_guidance 需要事件中心")
    text = params.get("text")
    if not isinstance(text, str) or not text.strip():
        raise _fail("agent.send_guidance 需要 params 里的 text（非空字符串）")
    requester = command.get("requester") if isinstance(command, dict) else None
    created_by = None
    if isinstance(requester, dict):
        created_by = "%s:%s" % (requester.get("type") or "unknown",
                                requester.get("id") or "unknown")
    from assistant import guidance as guidance_mod  # noqa: E402 - 避免顶层循环导入

    stage_id = params.get("stage_id")
    row = guidance_mod.queue(
        events, run_id=run_id, stage_id=stage_id, text=text, created_by=created_by
    )
    return {
        "guidance_id": row["guidance_id"],
        "run_id": run_id,
        "stage_id": stage_id,
        "queued": True,
    }


# --------------------------------------------------------------------------
# dry_run 预览
# --------------------------------------------------------------------------
def preview_binding_propose_update(command, context) -> dict:
    """binding.propose_update 的预览就是它的 diff。"""
    params = _params(command)
    path = params.get("binding_path")
    new_text = params.get("new_text")
    if not path:
        raise _fail("binding.propose_update 需要 params 里的 binding_path")
    if not isinstance(new_text, str):
        raise _fail("binding.propose_update 需要 params 里的 new_text（字符串）")
    current = _read_text(path)
    return {
        "diff": _binding_diff(path, new_text),
        "current_sha256": _sha256_text(current),
    }


# --------------------------------------------------------------------------
# 登记默认执行器
# --------------------------------------------------------------------------
register("run.validate", exec_run_validate)
register("run.start", exec_run_start)
register("run.cancel", exec_run_cancel)
register("binding.propose_update", exec_binding_propose_update)
register("binding.apply_update", exec_binding_apply_update)
register("agent.send_guidance", _exec_agent_send_guidance)

register_preview("binding.propose_update", preview_binding_propose_update)
