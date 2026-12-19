#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三层状态机：Run、Stage、Attempt（M3 契约第 5 节）。

规矩：

- 投影表 runs、stages、attempts 建在同一个 platform.db 里（EventStore 的库）。
- 每次迁移在一个 SQLite 事务里做两件事：更新投影表、追加一条事件。
  事件类型分别是 run.state.changed、stage.state.changed、attempt.state.changed，
  payload 带 from、to，以及 reason（Run、Stage）或 end_reason（Attempt）。
- 状态以投影表为准，事件是留痕；两者不一致就是 bug。
- 非法迁移抛 PlatformError（PRECONDITION_FAILED）。

只用标准库，零依赖。
"""

from __future__ import annotations

from datetime import datetime

from core.errors import ErrorCategory, PlatformError

# ---------- 状态集合 ----------

RUN_STATES = (
    "created",
    "initialized",
    "checked",
    "bound",
    "running",
    "waiting_human",
    "succeeded",
    "blocked",
    "failed",
    "cancelling",
    "cancelled",
)

STAGE_STATES = (
    "pending",
    "dispatching",
    "running",
    "gating",
    "succeeded",
    "waiting_permission",
    "waiting_question",
    "waiting_human",
    "retry_wait",
    "blocked",
    "failed",
    "cancelled",
)

ATTEMPT_STATES = (
    "created",
    "starting",
    "active",
    "cancelling",
    "ended",
)

END_REASONS = (
    "completed",
    "error",
    "timeout",
    "cancelled",
    "usage_limit",
    "protocol_error",
    "process_lost",
)

# ---------- 迁移表 ----------

# Run：主干 created → initialized → checked → bound → running → succeeded；
# 异常分支 blocked、failed；取消走 cancelling → cancelled。
RUN_TRANSITIONS = {
    "created": {"initialized", "blocked", "failed", "cancelling", "cancelled"},
    "initialized": {"checked", "blocked", "failed", "cancelling", "cancelled"},
    "checked": {"bound", "blocked", "failed", "cancelling", "cancelled"},
    "bound": {"running", "blocked", "failed", "cancelling", "cancelled"},
    "running": {
        "waiting_human",
        "succeeded",
        "blocked",
        "failed",
        "cancelling",
        "cancelled",
    },
    "waiting_human": {"running", "blocked", "failed", "cancelling", "cancelled"},
    "cancelling": {"cancelled", "failed"},
    "succeeded": set(),
    "blocked": set(),
    "failed": set(),
    "cancelled": set(),
}

# Stage：主干 pending → dispatching → running → succeeded（先过 gating）；
# 异常分支 blocked、failed；等待类 waiting_permission、waiting_question、
# waiting_human；重试 retry_wait → dispatching。
STAGE_TRANSITIONS = {
    "pending": {"dispatching", "blocked", "failed", "cancelled"},
    "dispatching": {"running", "blocked", "failed", "cancelled"},
    "running": {
        "gating",
        "waiting_permission",
        "waiting_question",
        "waiting_human",
        "retry_wait",
        "blocked",
        "failed",
        "cancelled",
    },
    "gating": {"succeeded", "retry_wait", "blocked", "failed", "cancelled"},
    "waiting_permission": {"running", "blocked", "failed", "cancelled"},
    "waiting_question": {"running", "blocked", "failed", "cancelled"},
    "waiting_human": {"running", "blocked", "failed", "cancelled"},
    "retry_wait": {"dispatching", "blocked", "failed", "cancelled"},
    "succeeded": set(),
    "blocked": set(),
    "failed": set(),
    "cancelled": set(),
}

# Attempt：主干 created → starting → active → ended；
# 取消走 cancelling → ended。
ATTEMPT_TRANSITIONS = {
    "created": {"starting", "cancelling"},
    "starting": {"active", "cancelling", "ended"},
    "active": {"cancelling", "ended"},
    "cancelling": {"ended"},
    "ended": set(),
}

# 非终态的 Attempt 算“活动”。
ACTIVE_ATTEMPT_STATES = ("created", "starting", "active", "cancelling")

EVENT_RUN_CHANGED = "run.state.changed"
EVENT_STAGE_CHANGED = "stage.state.changed"
EVENT_ATTEMPT_CHANGED = "attempt.state.changed"


def _now_iso() -> str:
    """ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。"""
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _fail(message, **details):
    """统一抛 PlatformError（PRECONDITION_FAILED）。"""
    return PlatformError(
        ErrorCategory.PRECONDITION_FAILED, message, details=details
    )


class StateStore:
    """三层状态机。投影与事件在同一个 SQLite 事务里落盘。

    events 是 core.events.EventStore；投影表建在它的 platform.db 里。
    """

    def __init__(self, events):
        self._events = events
        self._ensure_tables()

    # ---------- 建表 ----------

    def _ensure_tables(self) -> None:
        with self._events.transaction() as tx:
            tx.execute(
                """
                CREATE TABLE IF NOT EXISTS runs (
                    run_id       TEXT PRIMARY KEY,
                    workflow_id  TEXT NOT NULL,
                    workflow_hash TEXT NOT NULL,
                    project      TEXT NOT NULL,
                    data_dir     TEXT NOT NULL,
                    state        TEXT NOT NULL,
                    reason       TEXT,
                    created_at   TEXT NOT NULL,
                    updated_at   TEXT NOT NULL
                )
                """
            )
            tx.execute(
                """
                CREATE TABLE IF NOT EXISTS stages (
                    stage_id    TEXT PRIMARY KEY,
                    run_id      TEXT NOT NULL,
                    node_id     TEXT NOT NULL,
                    role        TEXT,
                    mode        TEXT,
                    worktree    INTEGER NOT NULL DEFAULT 0,
                    state       TEXT NOT NULL,
                    reason      TEXT,
                    created_at  TEXT NOT NULL,
                    updated_at  TEXT NOT NULL
                )
                """
            )
            tx.execute(
                """
                CREATE TABLE IF NOT EXISTS attempts (
                    attempt_id  TEXT PRIMARY KEY,
                    stage_id    TEXT NOT NULL,
                    agent_id    TEXT,
                    state       TEXT NOT NULL,
                    end_reason  TEXT,
                    created_at  TEXT NOT NULL,
                    updated_at  TEXT NOT NULL
                )
                """
            )
            tx.execute(
                "CREATE INDEX IF NOT EXISTS idx_stages_run ON stages(run_id)"
            )
            tx.execute(
                "CREATE INDEX IF NOT EXISTS idx_attempts_stage ON attempts(stage_id)"
            )

    # ---------- 创建 ----------

    def create_run(self, *, run_id, workflow_id, workflow_hash, project, data_dir) -> None:
        """建一个 Run，初始状态 created。重复 id 抛错，不静默覆盖。"""
        now = _now_iso()
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT run_id FROM runs WHERE run_id = ?", (run_id,)
            ).fetchone()
            if row is not None:
                raise _fail("run_id 已存在：%s" % run_id, run_id=run_id)
            tx.execute(
                """
                INSERT INTO runs
                    (run_id, workflow_id, workflow_hash, project, data_dir,
                     state, reason, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    workflow_id,
                    workflow_hash,
                    project,
                    data_dir,
                    "created",
                    None,
                    now,
                    now,
                ),
            )

    def backfill_run_workflow(self, *, run_id, workflow_id, workflow_hash) -> bool:
        """完整解析成功后，把 run 行里的 unknown 占位回填成真实身份。

        只允许替换 sha256:unknown；已有真实哈希时绝不覆盖。留痕由调用方
        紧接着写 flow.loaded（带 hash_backfilled），这里只改投影元数据，
        不伪造一次状态迁移。返回 True 表示确实进行了回填。
        """
        if not isinstance(workflow_id, str) or not workflow_id.strip():
            raise _fail("回填的 workflow_id 不能为空", run_id=run_id)
        if (not isinstance(workflow_hash, str) or not workflow_hash.strip()
                or workflow_hash == "sha256:unknown"):
            raise _fail("回填的 workflow_hash 不是真实哈希", run_id=run_id,
                        workflow_hash=workflow_hash)
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT workflow_id, workflow_hash FROM runs WHERE run_id = ?",
                (run_id,),
            ).fetchone()
            if row is None:
                raise _fail("run 不存在：%s" % run_id, run_id=run_id)
            if row["workflow_hash"] != "sha256:unknown":
                if (row["workflow_hash"] == workflow_hash
                        and row["workflow_id"] == workflow_id):
                    return False
                raise _fail(
                    "run 已有真实 workflow_hash，不许覆盖",
                    run_id=run_id,
                    current_hash=row["workflow_hash"],
                    requested_hash=workflow_hash,
                )
            tx.execute(
                "UPDATE runs SET workflow_id = ?, workflow_hash = ?, updated_at = ?"
                " WHERE run_id = ?",
                (workflow_id.strip(), workflow_hash.strip(), _now_iso(), run_id),
            )
        return True

    def create_stage(self, *, stage_id, run_id, node_id, role, mode, worktree) -> None:
        """建一个 Stage，初始状态 pending。重复 id 抛错。"""
        now = _now_iso()
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT stage_id FROM stages WHERE stage_id = ?", (stage_id,)
            ).fetchone()
            if row is not None:
                raise _fail("stage_id 已存在：%s" % stage_id, stage_id=stage_id)
            parent = tx.execute(
                "SELECT run_id FROM runs WHERE run_id = ?", (run_id,)
            ).fetchone()
            if parent is None:
                raise _fail("run 不存在：%s" % run_id, run_id=run_id)
            tx.execute(
                """
                INSERT INTO stages
                    (stage_id, run_id, node_id, role, mode, worktree,
                     state, reason, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    stage_id,
                    run_id,
                    node_id,
                    role,
                    mode,
                    1 if worktree else 0,
                    "pending",
                    None,
                    now,
                    now,
                ),
            )

    def create_attempt(self, *, attempt_id, stage_id, agent_id) -> None:
        """建一个 Attempt，初始状态 created。

        同一时刻一个 Agent 最多一个活动 Attempt：同一 stage 上已有活动
        Attempt 时建新的要抛错。重试要等旧 Attempt 结束后再建。
        """
        now = _now_iso()
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT attempt_id FROM attempts WHERE attempt_id = ?", (attempt_id,)
            ).fetchone()
            if row is not None:
                raise _fail("attempt_id 已存在：%s" % attempt_id, attempt_id=attempt_id)
            stage = tx.execute(
                "SELECT stage_id FROM stages WHERE stage_id = ?", (stage_id,)
            ).fetchone()
            if stage is None:
                raise _fail("stage 不存在：%s" % stage_id, stage_id=stage_id)

            placeholders = ",".join("?" for _ in ACTIVE_ATTEMPT_STATES)
            active_stage = tx.execute(
                "SELECT attempt_id FROM attempts WHERE stage_id = ? AND state IN (%s)"
                % placeholders,
                (stage_id,) + tuple(ACTIVE_ATTEMPT_STATES),
            ).fetchone()
            if active_stage is not None:
                raise _fail(
                    "stage 上已有活动 Attempt：%s" % active_stage["attempt_id"],
                    stage_id=stage_id,
                    attempt_id=active_stage["attempt_id"],
                )
            if agent_id:
                active_agent = tx.execute(
                    "SELECT attempt_id FROM attempts WHERE agent_id = ? AND state IN (%s)"
                    % placeholders,
                    (agent_id,) + tuple(ACTIVE_ATTEMPT_STATES),
                ).fetchone()
                if active_agent is not None:
                    raise _fail(
                        "Agent 已有活动 Attempt：%s" % active_agent["attempt_id"],
                        agent_id=agent_id,
                        attempt_id=active_agent["attempt_id"],
                    )

            tx.execute(
                """
                INSERT INTO attempts
                    (attempt_id, stage_id, agent_id, state, end_reason,
                     created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (attempt_id, stage_id, agent_id, "created", None, now, now),
            )

    # ---------- 迁移 ----------

    def transition_run(self, run_id, to_state, *, reason=None) -> None:
        """Run 换状态：同事务里更新投影并追加 run.state.changed。"""
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT state FROM runs WHERE run_id = ?", (run_id,)
            ).fetchone()
            if row is None:
                raise _fail("run 不存在：%s" % run_id, run_id=run_id)
            from_state = row["state"]
            self._check_transition(
                "Run", run_id, from_state, to_state, RUN_STATES, RUN_TRANSITIONS
            )
            now = _now_iso()
            tx.execute(
                "UPDATE runs SET state = ?, reason = ?, updated_at = ? WHERE run_id = ?",
                (to_state, reason, now, run_id),
            )
            tx.append(
                EVENT_RUN_CHANGED,
                run_id=run_id,
                payload={"from": from_state, "to": to_state, "reason": reason},
            )

    def transition_stage(self, stage_id, to_state, *, reason=None) -> None:
        """Stage 换状态：同事务里更新投影并追加 stage.state.changed。"""
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT run_id, state FROM stages WHERE stage_id = ?", (stage_id,)
            ).fetchone()
            if row is None:
                raise _fail("stage 不存在：%s" % stage_id, stage_id=stage_id)
            from_state = row["state"]
            self._check_transition(
                "Stage", stage_id, from_state, to_state, STAGE_STATES, STAGE_TRANSITIONS
            )
            now = _now_iso()
            tx.execute(
                "UPDATE stages SET state = ?, reason = ?, updated_at = ? WHERE stage_id = ?",
                (to_state, reason, now, stage_id),
            )
            tx.append(
                EVENT_STAGE_CHANGED,
                run_id=row["run_id"],
                stage_id=stage_id,
                payload={"from": from_state, "to": to_state, "reason": reason},
            )

    def transition_attempt(self, attempt_id, to_state, *, end_reason=None) -> None:
        """Attempt 换状态：同事务里更新投影并追加 attempt.state.changed。

        走到 ended 必须给 end_reason；不到 ended 不许给。
        """
        with self._events.transaction() as tx:
            row = tx.execute(
                """
                SELECT stage_id, agent_id, state FROM attempts
                WHERE attempt_id = ?
                """,
                (attempt_id,),
            ).fetchone()
            if row is None:
                raise _fail("attempt 不存在：%s" % attempt_id, attempt_id=attempt_id)
            from_state = row["state"]
            self._check_transition(
                "Attempt",
                attempt_id,
                from_state,
                to_state,
                ATTEMPT_STATES,
                ATTEMPT_TRANSITIONS,
            )
            if to_state == "ended":
                if end_reason is None:
                    raise _fail(
                        "Attempt 结束必须给 end_reason",
                        attempt_id=attempt_id,
                        to=to_state,
                        allowed=list(END_REASONS),
                    )
                if end_reason not in END_REASONS:
                    raise _fail(
                        "未知的 end_reason：%r" % (end_reason,),
                        attempt_id=attempt_id,
                        allowed=list(END_REASONS),
                    )
            elif end_reason is not None:
                raise _fail(
                    "只有进入 ended 才能给 end_reason",
                    attempt_id=attempt_id,
                    to=to_state,
                    end_reason=end_reason,
                )

            run_id = tx.execute(
                "SELECT run_id FROM stages WHERE stage_id = ?", (row["stage_id"],)
            ).fetchone()
            now = _now_iso()
            tx.execute(
                """
                UPDATE attempts
                SET state = ?, end_reason = ?, updated_at = ?
                WHERE attempt_id = ?
                """,
                (to_state, end_reason, now, attempt_id),
            )
            tx.append(
                EVENT_ATTEMPT_CHANGED,
                run_id=run_id["run_id"] if run_id is not None else None,
                stage_id=row["stage_id"],
                attempt_id=attempt_id,
                agent_id=row["agent_id"],
                payload={
                    "from": from_state,
                    "to": to_state,
                    "end_reason": end_reason,
                },
            )

    @staticmethod
    def _check_transition(kind, ident, from_state, to_state, states, transitions):
        """迁移合法性检查：状态必须在集合里，且在迁移表里。"""
        if to_state not in states:
            raise _fail(
                "%s 的未知状态：%r" % (kind, to_state),
                kind=kind,
                id=ident,
                to=to_state,
                allowed=list(states),
            )
        allowed = transitions.get(from_state, set())
        if to_state not in allowed:
            raise _fail(
                "非法状态迁移：%s -> %s" % (from_state, to_state),
                kind=kind,
                id=ident,
                **{"from": from_state, "to": to_state},
            )

    # ---------- 读取 ----------

    def get_run(self, run_id) -> dict:
        """读一个 Run 的投影。不存在抛错。"""
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM runs WHERE run_id = ?", (run_id,)
            ).fetchone()
        if row is None:
            raise _fail("run 不存在：%s" % run_id, run_id=run_id)
        return _row_to_dict(row)

    def get_stage(self, stage_id) -> dict:
        """读一个 Stage 的投影。不存在抛错。"""
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM stages WHERE stage_id = ?", (stage_id,)
            ).fetchone()
        if row is None:
            raise _fail("stage 不存在：%s" % stage_id, stage_id=stage_id)
        return _row_to_dict(row)

    def get_attempt(self, attempt_id) -> dict:
        """读一个 Attempt 的投影。不存在抛错。"""
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM attempts WHERE attempt_id = ?", (attempt_id,)
            ).fetchone()
        if row is None:
            raise _fail("attempt 不存在：%s" % attempt_id, attempt_id=attempt_id)
        return _row_to_dict(row)

    def list_stages(self, run_id) -> list:
        """列出一个 Run 的全部 Stage（按创建时间、再按 stage_id 排）。"""
        with self._events.transaction() as tx:
            rows = tx.execute(
                """
                SELECT * FROM stages WHERE run_id = ?
                ORDER BY created_at ASC, stage_id ASC
                """,
                (run_id,),
            ).fetchall()
        return [_row_to_dict(row) for row in rows]

    def list_attempts(self, stage_id) -> list:
        """列出一个 Stage 的全部 Attempt（按创建时间、再按 attempt_id 排）。"""
        with self._events.transaction() as tx:
            rows = tx.execute(
                """
                SELECT * FROM attempts WHERE stage_id = ?
                ORDER BY created_at ASC, attempt_id ASC
                """,
                (stage_id,),
            ).fetchall()
        return [_row_to_dict(row) for row in rows]


def _row_to_dict(row) -> dict:
    """sqlite3.Row 转普通字典。"""
    return {key: row[key] for key in row.keys()}
