#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""助手转达的人类指导（M6 契约第 5 节、T3）。

queue 档：助手只能**排队**一条指导，由工头在**下一个阶段的提示词**里注入；
**不打断当前轮**（native 档未实现：Kimi 能力档案 steer = none）。

规矩：
- guidance 表建在 events 的同一个 platform.db 里。
- text 落库前必须过 core.events.redact。
- agent.guidance.queued 的 payload **只放长度与 guidance_id**，不许放 text 原文。
- 状态：pending → injected（下个阶段注入了）／expired（run 结束了还没注入）。
- 只用标准库，零依赖。
"""

from __future__ import annotations

import os
import sys
from datetime import datetime

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import redact  # noqa: E402
from core.ids import new_id  # noqa: E402

__all__ = [
    "ensure_table",
    "queue",
    "pending_for_run",
    "mark_injected",
    "reject_pending",
    "TABLE_NAME",
    "EVENT_QUEUED",
    "EVENT_INJECTED",
    "EVENT_REJECTED",
]

TABLE_NAME = "guidance"
EVENT_QUEUED = "agent.guidance.queued"
EVENT_INJECTED = "agent.guidance.injected"
EVENT_REJECTED = "agent.guidance.rejected"

_DEFAULT_ACTOR = {"type": "platform", "id": "cafe"}


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _fail(message, **details):
    return PlatformError(ErrorCategory.PRECONDITION_FAILED, message, details=details)


def _row_to_dict(row) -> dict:
    return {
        "guidance_id": row["guidance_id"],
        "run_id": row["run_id"],
        "stage_id": row["stage_id"],
        "text": row["text"],
        "created_by": row["created_by"],
        "state": row["state"],
        "created_at": row["created_at"],
        "injected_at": row["injected_at"],
        "injected_stage_id": row["injected_stage_id"],
    }


def ensure_table(events) -> None:
    """建 guidance 表（幂等）。"""
    if events is None:
        raise _fail("guidance 需要事件中心")
    with events.transaction() as tx:
        tx.execute(
            """
            CREATE TABLE IF NOT EXISTS guidance (
                guidance_id       TEXT PRIMARY KEY,
                run_id            TEXT NOT NULL,
                stage_id          TEXT,
                text              TEXT NOT NULL,
                created_by        TEXT,
                state             TEXT NOT NULL,
                created_at        TEXT NOT NULL,
                injected_at       TEXT,
                injected_stage_id TEXT
            )
            """
        )
        tx.execute(
            "CREATE INDEX IF NOT EXISTS idx_guidance_run ON guidance(run_id, state)"
        )


def queue(events, *, run_id, stage_id, text, created_by) -> dict:
    """排一条指导。同事务：插行 + 落 agent.guidance.queued（**不含 text 原文**）。"""
    if not isinstance(run_id, str) or not run_id.strip():
        raise _fail("guidance 需要非空的 run_id")
    if not isinstance(text, str) or not text.strip():
        raise _fail("guidance 的 text 必须是非空字符串")
    if stage_id is not None and not isinstance(stage_id, str):
        raise _fail("guidance 的 stage_id 必须是字符串或空")

    safe_text = redact(text)
    if not isinstance(safe_text, str):
        safe_text = str(safe_text)
    # core/ids.py 的 ID 类型表是封闭的（不能为 guidance 加新前缀），
    # 这里用已登记的 agent 后缀派生 guidance id：gdn_<同样的 26 位>。
    guidance_id = "gdn_" + new_id("agent").split("_", 1)[1]
    created_at = _now_iso()
    creator = created_by if isinstance(created_by, str) and created_by.strip() else "unknown"

    ensure_table(events)
    with events.transaction() as tx:
        tx.execute(
            """
            INSERT INTO guidance
                (guidance_id, run_id, stage_id, text, created_by, state,
                 created_at, injected_at, injected_stage_id)
            VALUES (?, ?, ?, ?, ?, 'pending', ?, NULL, NULL)
            """,
            (guidance_id, run_id, stage_id, safe_text, creator, created_at),
        )
        # 事件里只放长度与 guidance_id，不许放原文。
        tx.append(
            EVENT_QUEUED,
            run_id=run_id,
            actor=dict(_DEFAULT_ACTOR),
            payload={
                "guidance_id": guidance_id,
                "run_id": run_id,
                "stage_id": stage_id,
                "created_by": creator,
                "text_chars": len(safe_text),
            },
        )
    return {
        "guidance_id": guidance_id,
        "run_id": run_id,
        "stage_id": stage_id,
        "text": safe_text,
        "created_by": creator,
        "state": "pending",
        "created_at": created_at,
        "injected_at": None,
        "injected_stage_id": None,
    }


def pending_for_run(events, run_id) -> list:
    """该 run 还没注入的指导，按 created_at 升序。"""
    if events is None:
        raise _fail("guidance 需要事件中心")
    ensure_table(events)
    with events.transaction() as tx:
        rows = tx.execute(
            "SELECT * FROM guidance WHERE run_id = ? AND state = 'pending'"
            " ORDER BY created_at ASC, rowid ASC",
            (run_id,),
        ).fetchall()
    return [_row_to_dict(row) for row in rows]


def mark_injected(events, guidance_id, *, stage_id) -> dict:
    """把一条 pending 指导置 injected，并落 agent.guidance.injected。"""
    if events is None:
        raise _fail("guidance 需要事件中心")
    ensure_table(events)
    now = _now_iso()
    with events.transaction() as tx:
        row = tx.execute(
            "SELECT * FROM guidance WHERE guidance_id = ?", (guidance_id,)
        ).fetchone()
        if row is None:
            raise _fail("指导不存在：%s" % guidance_id, guidance_id=guidance_id)
        if row["state"] != "pending":
            raise _fail(
                "只有 pending 的指导能注入（当前是 %s）" % row["state"],
                guidance_id=guidance_id,
                state=row["state"],
            )
        tx.execute(
            "UPDATE guidance SET state = 'injected', injected_at = ?,"
            " injected_stage_id = ? WHERE guidance_id = ? AND state = 'pending'",
            (now, stage_id, guidance_id),
        )
        tx.append(
            EVENT_INJECTED,
            run_id=row["run_id"],
            stage_id=stage_id,
            actor=dict(_DEFAULT_ACTOR),
            payload={"guidance_id": guidance_id, "stage_id": stage_id},
        )
        updated = tx.execute(
            "SELECT * FROM guidance WHERE guidance_id = ?", (guidance_id,)
        ).fetchone()
    return _row_to_dict(updated)


def reject_pending(events, run_id, *, reason) -> list:
    """run 结束时把还没注入的 pending 指导置 expired，落 agent.guidance.rejected。

    返回被拒（expired）的列表。没有 pending 时不落事件，返回空列表。
    """
    if events is None:
        raise _fail("guidance 需要事件中心")
    ensure_table(events)
    now = _now_iso()
    with events.transaction() as tx:
        rows = tx.execute(
            "SELECT * FROM guidance WHERE run_id = ? AND state = 'pending'"
            " ORDER BY created_at ASC, rowid ASC",
            (run_id,),
        ).fetchall()
        if not rows:
            return []
        ids = [row["guidance_id"] for row in rows]
        placeholders = ",".join("?" for _ in ids)
        tx.execute(
            "UPDATE guidance SET state = 'expired', injected_at = NULL"
            " WHERE run_id = ? AND state = 'pending' AND guidance_id IN (%s)"
            % placeholders,
            [run_id] + ids,
        )
        tx.append(
            EVENT_REJECTED,
            run_id=run_id,
            actor=dict(_DEFAULT_ACTOR),
            payload={
                "run_id": run_id,
                "guidance_ids": ids,
                "reason": "" if reason is None else str(reason),
            },
        )
        updated = tx.execute(
            "SELECT * FROM guidance WHERE run_id = ? AND state = 'expired'"
            " AND guidance_id IN (%s) ORDER BY created_at ASC, rowid ASC" % placeholders,
            [run_id] + ids,
        ).fetchall()
    return [_row_to_dict(row) for row in updated]
