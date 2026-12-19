#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三层状态机验收测试（M3 契约第 5 节）。

运行：python3 tests/test_m3_state.py

所有产物都落在临时目录，不往工作区里写运行产物。
"""

import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

import core.events as events_mod  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner.state import (  # noqa: E402
    ATTEMPT_STATES,
    END_REASONS,
    RUN_STATES,
    STAGE_STATES,
    StateStore,
)

RUN_ID = "run_0123456789ABCDEFGHJKMNPQ"
STAGE_ID = "stg_0123456789ABCDEFGHJKMNPQ"
ATTEMPT_ID = "att_0123456789ABCDEFGHJKMNPQ"


class StateCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m3-state-")
        self.data_dir = os.path.join(self.tmp, "data")
        self.store = EventStore(self.data_dir)
        self.state = StateStore(self.store)

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_run(self, run_id=RUN_ID):
        self.state.create_run(
            run_id=run_id,
            workflow_id="review-then-fix",
            workflow_hash="sha256:" + "0" * 64,
            project=self.tmp,
            data_dir=self.data_dir,
        )
        return run_id

    def make_stage(self, stage_id=STAGE_ID, run_id=RUN_ID):
        self.state.create_stage(
            stage_id=stage_id,
            run_id=run_id,
            node_id="n_plan",
            role="planner",
            mode="plan",
            worktree=False,
        )
        return stage_id

    def make_attempt(self, attempt_id=ATTEMPT_ID, stage_id=STAGE_ID, agent_id="agent-a"):
        self.state.create_attempt(
            attempt_id=attempt_id, stage_id=stage_id, agent_id=agent_id
        )
        return attempt_id

    # ---------- 创建 ----------

    def test_create_run_stage_attempt(self):
        self.make_run()
        self.make_stage()
        self.make_attempt()

        run = self.state.get_run(RUN_ID)
        self.assertEqual(run["state"], "created")
        self.assertEqual(run["workflow_id"], "review-then-fix")
        self.assertEqual(run["run_id"], RUN_ID)

        stage = self.state.get_stage(STAGE_ID)
        self.assertEqual(stage["state"], "pending")
        self.assertEqual(stage["node_id"], "n_plan")
        self.assertEqual(stage["role"], "planner")
        self.assertEqual(stage["mode"], "plan")
        self.assertEqual(stage["worktree"], 0)
        self.assertEqual(stage["run_id"], RUN_ID)

        attempt = self.state.get_attempt(ATTEMPT_ID)
        self.assertEqual(attempt["state"], "created")
        self.assertEqual(attempt["agent_id"], "agent-a")
        self.assertEqual(attempt["stage_id"], STAGE_ID)
        self.assertIsNone(attempt["end_reason"])

    def test_duplicate_create_raises(self):
        self.make_run()
        with self.assertRaises(PlatformError) as ctx:
            self.make_run()
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        # 原记录没有被覆盖。
        self.assertEqual(self.state.get_run(RUN_ID)["state"], "created")

        self.make_stage()
        with self.assertRaises(PlatformError):
            self.make_stage()

        self.make_attempt()
        with self.assertRaises(PlatformError):
            self.make_attempt()

    def test_unknown_parent_raises(self):
        with self.assertRaises(PlatformError) as ctx:
            self.state.create_stage(
                stage_id=STAGE_ID,
                run_id="run_missing",
                node_id="n_plan",
                role="planner",
                mode="plan",
                worktree=False,
            )
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

        with self.assertRaises(PlatformError):
            self.state.create_attempt(
                attempt_id=ATTEMPT_ID, stage_id="stg_missing", agent_id="agent-a"
            )

    def test_one_active_attempt_per_agent(self):
        self.make_run()
        self.make_stage()
        self.make_attempt()
        with self.assertRaises(PlatformError) as ctx:
            self.state.create_attempt(
                attempt_id="att_another", stage_id=STAGE_ID, agent_id="agent-a"
            )
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    # ---------- 合法迁移 ----------

    def test_run_main_path(self):
        self.make_run()
        for state in ("initialized", "checked", "bound", "running", "succeeded"):
            self.state.transition_run(RUN_ID, state)
            self.assertEqual(self.state.get_run(RUN_ID)["state"], state)

    def test_run_failed_and_blocked_paths(self):
        self.make_run()
        self.state.transition_run(RUN_ID, "initialized")
        self.state.transition_run(RUN_ID, "failed", reason="体检没通过")
        self.assertEqual(self.state.get_run(RUN_ID)["state"], "failed")
        self.assertEqual(self.state.get_run(RUN_ID)["reason"], "体检没通过")

        self.make_run("run_second")
        self.state.transition_run("run_second", "blocked", reason="预检拦住")
        self.assertEqual(self.state.get_run("run_second")["state"], "blocked")

    def test_stage_main_path(self):
        self.make_run()
        self.make_stage()
        for state in ("dispatching", "running", "gating", "succeeded"):
            self.state.transition_stage(STAGE_ID, state)
            self.assertEqual(self.state.get_stage(STAGE_ID)["state"], state)

    def test_attempt_main_path(self):
        self.make_run()
        self.make_stage()
        self.make_attempt()
        self.state.transition_attempt(ATTEMPT_ID, "starting")
        self.state.transition_attempt(ATTEMPT_ID, "active")
        self.state.transition_attempt(ATTEMPT_ID, "ended", end_reason="completed")
        attempt = self.state.get_attempt(ATTEMPT_ID)
        self.assertEqual(attempt["state"], "ended")
        self.assertEqual(attempt["end_reason"], "completed")

    # ---------- 非法迁移 ----------

    def test_illegal_run_transition_raises(self):
        self.make_run()
        with self.assertRaises(PlatformError) as ctx:
            self.state.transition_run(RUN_ID, "running")
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        # 非法迁移不能改状态。
        self.assertEqual(self.state.get_run(RUN_ID)["state"], "created")

    def test_terminal_state_is_final(self):
        self.make_run()
        self.state.transition_run(RUN_ID, "failed")
        with self.assertRaises(PlatformError):
            self.state.transition_run(RUN_ID, "running")
        self.assertEqual(self.state.get_run(RUN_ID)["state"], "failed")

    def test_illegal_stage_transition_raises(self):
        self.make_run()
        self.make_stage()
        with self.assertRaises(PlatformError) as ctx:
            self.state.transition_stage(STAGE_ID, "succeeded")
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertEqual(self.state.get_stage(STAGE_ID)["state"], "pending")

    def test_illegal_attempt_transition_raises(self):
        self.make_run()
        self.make_stage()
        self.make_attempt()
        with self.assertRaises(PlatformError) as ctx:
            self.state.transition_attempt(ATTEMPT_ID, "active")
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertEqual(self.state.get_attempt(ATTEMPT_ID)["state"], "created")

    def test_unknown_state_raises(self):
        self.make_run()
        with self.assertRaises(PlatformError):
            self.state.transition_run(RUN_ID, "not-a-state")

    def test_attempt_end_reason_rules(self):
        self.make_run()
        self.make_stage()
        self.make_attempt()
        self.state.transition_attempt(ATTEMPT_ID, "starting")
        self.state.transition_attempt(ATTEMPT_ID, "active")
        # 结束必须给 end_reason。
        with self.assertRaises(PlatformError):
            self.state.transition_attempt(ATTEMPT_ID, "ended")
        # end_reason 必须是已知值。
        with self.assertRaises(PlatformError):
            self.state.transition_attempt(ATTEMPT_ID, "ended", end_reason="whatever")
        # 不结束不许给 end_reason。
        with self.assertRaises(PlatformError):
            self.state.transition_attempt(ATTEMPT_ID, "cancelling", end_reason="completed")
        self.assertEqual(self.state.get_attempt(ATTEMPT_ID)["state"], "active")

    def test_state_sets_are_complete(self):
        self.assertEqual(
            set(RUN_STATES),
            {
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
            },
        )
        self.assertEqual(
            set(STAGE_STATES),
            {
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
            },
        )
        self.assertEqual(
            set(ATTEMPT_STATES),
            {"created", "starting", "active", "cancelling", "ended"},
        )
        self.assertEqual(
            set(END_REASONS),
            {
                "completed",
                "error",
                "timeout",
                "cancelled",
                "usage_limit",
                "protocol_error",
                "process_lost",
            },
        )

    # ---------- 同事务 ----------

    def test_transaction_rolls_back_projection_when_append_fails(self):
        self.make_run()
        before = self.state.get_run(RUN_ID)
        events_before = len(self.store.read_run(RUN_ID))

        original = events_mod.redact

        def boom(value):
            raise RuntimeError("模拟事件写入失败")

        events_mod.redact = boom
        try:
            with self.assertRaises(RuntimeError):
                self.state.transition_run(RUN_ID, "initialized")
        finally:
            events_mod.redact = original

        after = self.state.get_run(RUN_ID)
        self.assertEqual(after["state"], before["state"], "投影表被改了，没有回滚")
        self.assertEqual(after["updated_at"], before["updated_at"])
        self.assertEqual(len(self.store.read_run(RUN_ID)), events_before)

    def test_transaction_rolls_back_event_append(self):
        """事务里 append 抛错时，同事务里已写入的事件也要回滚掉。"""
        self.make_run()
        original = events_mod.redact
        state = {"boom": False}

        def maybe_boom(value):
            if state["boom"]:
                raise RuntimeError("模拟事件写入失败")
            return original(value)

        events_mod.redact = maybe_boom
        try:
            with self.assertRaises(RuntimeError):
                with self.store.transaction() as tx:
                    tx.execute(
                        "UPDATE runs SET state = ?, updated_at = ? WHERE run_id = ?",
                        ("initialized", "2026-01-01T00:00:00.000+08:00", RUN_ID),
                    )
                    tx.append("test.event", run_id=RUN_ID, payload={"a": 1})
                    state["boom"] = True
                    tx.append("test.event", run_id=RUN_ID, payload={"b": 2})
        finally:
            events_mod.redact = original

        self.assertEqual(self.state.get_run(RUN_ID)["state"], "created")
        self.assertEqual(len(self.store.read_run(RUN_ID)), 0)

    def test_successful_transition_writes_event_and_projection(self):
        self.make_run()
        self.state.transition_run(RUN_ID, "initialized")
        events = self.store.read_run(RUN_ID)
        self.assertEqual(len(events), 1)
        event = events[0]
        self.assertEqual(event.type, "run.state.changed")
        self.assertEqual(event.run_id, RUN_ID)
        self.assertEqual(event.payload["from"], "created")
        self.assertEqual(event.payload["to"], "initialized")
        self.assertEqual(self.state.get_run(RUN_ID)["state"], "initialized")

    # ---------- 状态与事件一致 ----------

    def test_event_sequence_matches_projection(self):
        self.make_run()
        self.make_stage()
        self.make_attempt()

        run_states = ["initialized", "checked", "bound", "running", "succeeded"]
        for state in run_states:
            self.state.transition_run(RUN_ID, state)
        for state in ("dispatching", "running", "gating", "succeeded"):
            self.state.transition_stage(STAGE_ID, state)
        self.state.transition_attempt(ATTEMPT_ID, "starting")
        self.state.transition_attempt(ATTEMPT_ID, "active")
        self.state.transition_attempt(ATTEMPT_ID, "ended", end_reason="completed")

        events = self.store.read_run(RUN_ID)
        by_type = {}
        for event in events:
            by_type.setdefault(event.type, []).append(event)

        run_to = [e.payload["to"] for e in by_type.get("run.state.changed", [])]
        self.assertEqual(run_to, run_states)
        self.assertEqual(run_to[-1], self.state.get_run(RUN_ID)["state"])

        stage_to = [e.payload["to"] for e in by_type.get("stage.state.changed", [])]
        self.assertEqual(
            stage_to, ["dispatching", "running", "gating", "succeeded"]
        )
        self.assertEqual(stage_to[-1], self.state.get_stage(STAGE_ID)["state"])

        attempt_to = [e.payload["to"] for e in by_type.get("attempt.state.changed", [])]
        self.assertEqual(attempt_to, ["starting", "active", "ended"])
        self.assertEqual(attempt_to[-1], self.state.get_attempt(ATTEMPT_ID)["state"])

        # 事件 seq 严格递增。
        seqs = [e.seq for e in events]
        self.assertEqual(seqs, sorted(seqs))
        self.assertTrue(all(b > a for a, b in zip(seqs, seqs[1:])))

        # 事实库与镜像一致：事务里写的事件也要进镜像。
        report = self.store.verify()
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["mirror_mismatch"], [])

    def test_list_stages(self):
        self.make_run()
        self.make_stage()
        self.state.create_stage(
            stage_id="stg_second",
            run_id=RUN_ID,
            node_id="n_fix",
            role="fixer",
            mode="edit",
            worktree=True,
        )
        stages = self.state.list_stages(RUN_ID)
        self.assertEqual(len(stages), 2)
        self.assertEqual([s["node_id"] for s in stages], ["n_plan", "n_fix"])
        self.assertEqual(stages[1]["worktree"], 1)

    def test_retry_creates_new_attempt(self):
        self.make_run()
        self.make_stage()
        self.make_attempt()
        self.state.transition_attempt(ATTEMPT_ID, "starting")
        self.state.transition_attempt(ATTEMPT_ID, "ended", end_reason="error")
        self.state.create_attempt(
            attempt_id="att_retry", stage_id=STAGE_ID, agent_id="agent-a"
        )
        attempts = self.state.list_attempts(STAGE_ID)
        self.assertEqual(len(attempts), 2)
        self.assertEqual(attempts[0]["state"], "ended")
        self.assertEqual(attempts[0]["end_reason"], "error")
        self.assertEqual(attempts[1]["state"], "created")


if __name__ == "__main__":
    unittest.main()
