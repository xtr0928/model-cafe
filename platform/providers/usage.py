#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 (harness, provider, model) 三元组统计 Attempt 用量（M7-T4）。

规矩：
- **只读**：不写任何表、不落事件。
- 身份取值顺序：model 优先取 model_applied（会话实际生效的模型），
  取不到才退回声明的 model，再取不到写 "unknown"。
- 声明值与实际值不一致要计数留痕（model_declared_mismatch），不许悄悄按声明值统计。
- 用量：厂商返回了就累加；**拿不到就写字符串 "unknown"，不许写 0、不许估算**；
  同一组里部分有用量、部分没有 → 组级 usage 写 "unknown" 且 usage_partial 为真。
- 分组键用三元组比较，绝不用「同一家」这种粗口径。
- 结果按 (harness, provider, model) 升序，顺序稳定。

只用标准库，零依赖。
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from core.errors import ErrorCategory, PlatformError

__all__ = ["aggregate", "aggregate_db", "UNKNOWN"]

UNKNOWN = "unknown"


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _norm_event(event):
    """把事件对象或 dict 统一成 (type, attempt_id, payload)。"""
    etype = _get(event, "type") or ""
    attempt_id = _get(event, "attempt_id")
    payload = _get(event, "payload") or {}
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except ValueError:
            payload = {}
    if not isinstance(payload, dict):
        payload = {}
    return str(etype), attempt_id, payload


def _str_or_none(value):
    if isinstance(value, str) and value.strip() and value.strip() != UNKNOWN:
        return value.strip()
    return None


def _usage_dict(value):
    """取出 dict 形式的用量（input/output/total_tokens）；不是就返回 None。"""
    if not isinstance(value, dict) or not value:
        return None
    picked = {}
    for key in ("input_tokens", "output_tokens", "total_tokens"):
        item = value.get(key)
        if isinstance(item, int) and not isinstance(item, bool):
            picked[key] = item
    return picked or None


def aggregate(events) -> list:
    """按三元组统计 Attempt。events 是事件列表（对象或 dict 都行）。只读。"""
    attempts = {}
    order = []

    def slot(attempt_id):
        if attempt_id not in attempts:
            attempts[attempt_id] = {
                "harness": None, "provider": None, "declared": None, "applied": None,
                "usage": None, "outcome": None, "has_terminal": False,
            }
            order.append(attempt_id)
        return attempts[attempt_id]

    for event in events or []:
        etype, attempt_id, payload = _norm_event(event)
        if not attempt_id:
            continue
        info = slot(attempt_id)

        # 身份来源：stage.dispatched / 任意带 harness/provider/model 的事件
        harness = _str_or_none(payload.get("harness"))
        provider = _str_or_none(payload.get("provider"))
        if harness and not info["harness"]:
            info["harness"] = harness
        if provider and not info["provider"]:
            info["provider"] = provider
        declared = _str_or_none(payload.get("model"))
        if declared and not info["declared"]:
            info["declared"] = declared
        requested = _str_or_none(payload.get("model_requested"))
        if requested and not info["declared"]:
            info["declared"] = requested
        applied = _str_or_none(payload.get("model_applied"))
        if applied:
            info["applied"] = applied

        # 用量：任意事件载荷里带 usage 的
        u = _usage_dict(payload.get("usage"))
        if u is None and isinstance(payload.get("error"), dict):
            u = _usage_dict(payload["error"].get("usage"))
        if u is not None and info["usage"] is None:
            info["usage"] = u

        # 结局：stage.result.written / attempt.state.changed / 失败事件
        if etype == "stage.result.written":
            status = payload.get("status")
            if status == "succeeded":
                info["outcome"] = "succeeded"
                info["has_terminal"] = True
            elif status:
                info["outcome"] = "failed"
                info["has_terminal"] = True
        elif etype == "attempt.state.changed":
            to_state = payload.get("to")
            if to_state == "ended":
                end_reason = payload.get("end_reason")
                info["outcome"] = "succeeded" if end_reason == "completed" else "failed"
                info["has_terminal"] = True
        elif etype in ("failure.classified", "provider.exhausted", "turn.failed"):
            if not info["has_terminal"]:
                info["outcome"] = "failed"
                info["has_terminal"] = True

    groups = {}
    for attempt_id in order:
        info = attempts[attempt_id]
        model = info["applied"] or info["declared"] or UNKNOWN
        identity = (info["harness"] or UNKNOWN, info["provider"] or UNKNOWN, model)
        group = groups.get(identity)
        if group is None:
            group = {
                "identity": {"harness": identity[0], "provider": identity[1],
                             "model": identity[2]},
                "attempts": 0, "succeeded": 0, "failed": 0,
                "usage": None, "usage_partial": False,
                "model_declared_mismatch": 0,
                "_usages": [],
            }
            groups[identity] = group
        group["attempts"] += 1
        if info["outcome"] == "succeeded":
            group["succeeded"] += 1
        else:
            group["failed"] += 1
        if info["declared"] and info["applied"] and info["declared"] != info["applied"]:
            group["model_declared_mismatch"] += 1
        group["_usages"].append(info["usage"])

    result = []
    for identity in sorted(groups):
        group = groups[identity]
        usages = group.pop("_usages")
        present = [u for u in usages if u is not None]
        if not present:
            group["usage"] = UNKNOWN
        elif len(present) < len(usages):
            group["usage"] = UNKNOWN
            group["usage_partial"] = True
        else:
            totals = {}
            for key in ("input_tokens", "output_tokens", "total_tokens"):
                values = [u[key] for u in present if key in u]
                if values:
                    totals[key] = sum(values)
            group["usage"] = totals if totals else UNKNOWN
        result.append(group)
    return result


def aggregate_db(db_path) -> list:
    """只读打开 platform.db 读 events 表后调 aggregate。

    库不存在或 events 表不存在 → PlatformError(PRECONDITION_FAILED)，不当成空统计。
    """
    path = Path(str(db_path))
    if not path.is_file():
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "事件库不存在：%s" % path,
            details={"db": str(path)},
        )
    try:
        conn = sqlite3.connect("file:%s?mode=ro" % path, uri=True, timeout=10.0)
        conn.row_factory = sqlite3.Row
    except sqlite3.Error as exc:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "事件库打不开（只读）：%s（%s）" % (path, exc),
            details={"db": str(path)},
        ) from exc
    try:
        try:
            rows = conn.execute(
                "SELECT type, attempt_id, payload FROM events ORDER BY seq ASC"
            ).fetchall()
        except sqlite3.Error as exc:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "事件库里没有 events 表：%s（%s）" % (path, exc),
                details={"db": str(path)},
            ) from exc
    finally:
        conn.close()
    events = []
    for row in rows:
        payload = row["payload"]
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except ValueError:
                payload = {}
        events.append({"type": row["type"], "attempt_id": row["attempt_id"],
                       "payload": payload or {}})
    return aggregate(events)
