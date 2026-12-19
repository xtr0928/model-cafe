#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 四项遗留的专项回归测试。

覆盖：权限拒绝实时落盘、真实 workflow 哈希回填、只读档位独立上报、
edit + worktree 的隔离与清理。ACP 用本仓库的假 harness，worktree 用真实 git；
不联网、不调用真实模型、不写平台默认 worktree 目录。

运行：python3 tests/test_m4_leftovers.py
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
TESTS_DIR = ROOT / "tests"
for path in (str(PLATFORM_DIR), str(TESTS_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

import test_acp as acp_fixture  # noqa: E402
import test_m4_wiring as wiring  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner import preflight as preflight_mod  # noqa: E402
from runner import runner as runner_mod  # noqa: E402
from runner.state import StateStore  # noqa: E402

#: 在用例装桩之前抓住真实的 git 基线函数：桩的还原表在用例之间会被覆盖，
#: 不能依赖 wiring.WiringTestBase._saved 取回它。
REAL_ENSURE_BASELINE = runner_mod.gitops.ensure_baseline


class RealtimeDeniedTest(acp_fixture.AcpTestBase):
    def test_denied_lands_before_turn_completed_and_only_once(self):
        collector = runner_mod._DeniedCollector()
        policy = runner_mod._permission_guard(
            lambda params: None,
            collector=collector,
            node_id="n_readonly",
            mode="readonly",
            root=self.workdir,
        )
        session = self.make_session(permission_policy=policy)
        session.on_drain = lambda: runner_mod._flush_denied(
            self.store,
            collector,
            run_id="run_test_0001",
            stage_id="stg_test_0001",
            attempt_id="att_test_0001",
        )
        session.start()
        turn = session.prompt("请尝试写文件")
        self.assertEqual(turn.status, "completed")

        events = self.events()
        denied = [event for event in events if event.type == "permission.denied"]
        completed = [event for event in events if event.type == "turn.completed"]
        self.assertEqual(len(denied), 1)
        self.assertEqual(len(completed), 1)
        self.assertLess(
            denied[0].seq,
            completed[0].seq,
            "permission.denied 必须在轮次进行中落盘，不能等阶段关闭",
        )
        self.assertEqual(denied[0].payload["node_id"], "n_readonly")

        session.close()
        session.close()
        denied_after = [
            event for event in self.events() if event.type == "permission.denied"
        ]
        self.assertEqual(len(denied_after), 1, "兜底补扫不得重复写同一次拒绝")


class HashBackfillTest(wiring.WiringTestBase):
    def test_successful_full_parse_backfills_run_and_flow_event(self):
        self._patch(
            runner_mod,
            "_minimal_flow_meta",
            lambda pkg: (None, None, OSError("第一次读取失败")),
        )
        result = self.run_workflow()
        self.assertEqual(result["status"], "succeeded")
        run_id = self.only_run_id()
        row = self.run_row(run_id)
        self.assertEqual(row["workflow_id"], "fake-flow")
        self.assertEqual(row["workflow_hash"], "sha256:fake")

        loaded = self.first(self.events(run_id), "flow.loaded")
        self.assertIsNotNone(loaded)
        payload = loaded["payload"]
        self.assertTrue(payload["hash_placeholder_initial"])
        self.assertTrue(payload["hash_backfilled"])
        self.assertFalse(payload["hash_placeholder"])
        self.assertEqual(payload["run_workflow_hash"], "sha256:fake")

    def test_runner_installs_realtime_denial_hook(self):
        self.run_workflow()
        self.assertEqual(len(wiring.FakeSession.instances), 1)
        self.assertTrue(callable(wiring.FakeSession.instances[0].on_drain))


class StateBackfillGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m4-backfill-")
        self.store = EventStore(self.tmp)
        self.state = StateStore(self.store)

    def tearDown(self):
        self.store.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_only_unknown_placeholder_can_be_replaced(self):
        self.state.create_run(
            run_id="run_guard",
            workflow_id="unknown",
            workflow_hash="sha256:unknown",
            project=self.tmp,
            data_dir=self.tmp,
        )
        changed = self.state.backfill_run_workflow(
            run_id="run_guard",
            workflow_id="flow-real",
            workflow_hash="sha256:" + "a" * 64,
        )
        self.assertTrue(changed)
        changed_again = self.state.backfill_run_workflow(
            run_id="run_guard",
            workflow_id="flow-real",
            workflow_hash="sha256:" + "a" * 64,
        )
        self.assertFalse(changed_again)
        with self.assertRaises(PlatformError):
            self.state.backfill_run_workflow(
                run_id="run_guard",
                workflow_id="flow-evil",
                workflow_hash="sha256:" + "b" * 64,
            )
        row = self.state.get_run("run_guard")
        self.assertEqual(row["workflow_id"], "flow-real")
        self.assertEqual(row["workflow_hash"], "sha256:" + "a" * 64)


class ReadonlyTierReportTest(unittest.TestCase):
    def test_tier_is_reported_from_stage_mode_even_without_readonly_need(self):
        flow = SimpleNamespace(
            roles={"reader": {"needs": []}},
            nodes=[SimpleNamespace(role="reader", mode="readonly")],
            requires={},
        )
        role_binding = SimpleNamespace(harness="fake", provider=None, model=None)
        binding = SimpleNamespace(roles={"reader": role_binding})
        profile = {
            "native_readonly": False,
            "capability_status": {"readonly": "unverified"},
            "readonly_compensation": {
                "supported": True,
                "status": "contract_tested",
            },
        }
        with mock.patch.object(preflight_mod, "load_profile", return_value=profile), \
                mock.patch.object(preflight_mod, "_check_profile", lambda *args: None):
            report = preflight_mod.evaluate(flow, binding, profiles_dir="/unused")
        payload = preflight_mod.report_payload(report)
        tiers = payload["readonly_tiers"]
        self.assertEqual(len(tiers), 1)
        self.assertEqual(tiers[0]["role"], "reader")
        self.assertEqual(tiers[0]["modes"], ["readonly"])
        self.assertEqual(tiers[0]["tier"], "compensation")
        self.assertEqual(tiers[0]["level"], "audit-readonly")
        self.assertIn("不是安全边界", tiers[0]["limitation"])
        self.assertEqual(tiers[0]["source"], "capability_profile")


class QuotaTurn:
    """轮次以 failed 结束，但带着驱动给的原始类别（额度耗尽）。"""

    def __init__(self):
        self.status = "failed"
        self.text = ""
        self.usage = None
        self.error = {
            "category": "usage_limit",
            "message": "You've reached your monthly usage limit",
            "details": {},
        }


class QuotaSession(wiring.FakeSession):
    def prompt(self, text):
        return QuotaTurn()


class TestTurnErrorCategory(WiringLikeBase := wiring.WiringTestBase):
    def test_usage_limit_turn_keeps_category_and_lands_exhausted(self):
        self._patch(runner_mod, "AcpSession", QuotaSession)
        with self.assertRaises(PlatformError) as caught:
            self.run_workflow()
        self.assertEqual(
            caught.exception.category, ErrorCategory.USAGE_LIMIT,
            caught.exception.details,
        )
        run_id = self.only_run_id()
        events = self.events(run_id)
        classified = self.first(events, "failure.classified")
        self.assertEqual(classified["payload"]["category"], "usage_limit")
        exhausted = self.first(events, "provider.exhausted")
        self.assertIsNotNone(exhausted)
        self.assertEqual(exhausted["payload"]["reason"], "usage_limit")
        self.assertEqual(
            classified["payload"]["error"]["details"]["turn_error_category"],
            "usage_limit",
        )


class WorktreeSuccessSession(wiring.FakeSession):
    def prompt(self, text):
        target = Path(self.kwargs["cwd"]) / "agent-change.txt"
        target.write_text("only inside this worktree\n", encoding="utf-8")
        return wiring._Turn()


class WorktreeFailureSession(wiring.FakeSession):
    def prompt(self, text):
        target = Path(self.kwargs["cwd"]) / "agent-change.txt"
        target.write_text("must be cleaned\n", encoding="utf-8")
        raise PlatformError(ErrorCategory.INTERNAL, "假 harness 主动失败", details={})


class WorktreeWiringTest(wiring.WiringTestBase):
    def configure(self, session_cls, *, mode="edit"):
        self._patch(runner_mod.gitops, "ensure_baseline", REAL_ENSURE_BASELINE)
        bind = wiring._Bind()
        bind.defaults["worktree_root"] = str(self.tmp / "worktrees")
        self._patch(runner_mod.binding_mod, "load_binding", lambda path: bind)
        node = wiring._Node(mode=mode)
        node.worktree = True
        self._patch(
            runner_mod.flow_mod,
            "load_flow",
            lambda pkg: wiring._Flow([node]),
        )
        self._patch(runner_mod, "AcpSession", session_cls)
        return node

    def test_edit_worktree_is_actual_cwd_snapshot_root_and_preserved(self):
        self.configure(WorktreeSuccessSession)
        result = self.run_workflow()
        self.assertEqual(result["status"], "succeeded")
        stage = result["stages"][0]
        info = stage["worktree_info"]
        worktree = Path(info["path"])
        self.assertEqual(info["status"], "preserved")
        self.assertTrue(info["preserved"])
        self.assertTrue(worktree.is_dir())
        self.assertEqual(
            (worktree / "agent-change.txt").read_text(encoding="utf-8"),
            "only inside this worktree\n",
        )
        self.assertFalse((self.project / "agent-change.txt").exists())
        self.assertEqual(
            wiring.FakeSession.instances[0].kwargs["cwd"], str(worktree)
        )

        run_id = self.only_run_id()
        events = self.events(run_id)
        dispatched = self.first(events, "stage.dispatched")
        self.assertEqual(dispatched["payload"]["worktree_info"]["path"], str(worktree))
        taken = self.first(events, "readonly.snapshot.taken")
        self.assertEqual(taken["payload"]["root"], str(worktree))
        result_doc = json.loads(Path(stage["result_json"]).read_text(encoding="utf-8"))
        self.assertEqual(result_doc["worktree_info"]["status"], "preserved")

    def test_failed_attempt_cleans_worktree_and_leaves_failure_evidence(self):
        self.configure(WorktreeFailureSession)
        with self.assertRaises(PlatformError):
            self.run_workflow()
        self.assertFalse((self.project / "agent-change.txt").exists())
        run_id = self.only_run_id()
        events = self.events(run_id)
        dispatched = self.first(events, "stage.dispatched")
        diagnostics = [
            {
                "type": event["type"],
                "reason": event["payload"].get("reason"),
                "error": event["payload"].get("error"),
            }
            for event in events
            if event["type"] in ("failure.classified", "run.rejected")
        ]
        self.assertIsNotNone(dispatched, diagnostics)
        dispatch_info = dispatched["payload"].get("worktree_info")
        self.assertIsNotNone(dispatch_info, dispatched)
        worktree = Path(dispatch_info["path"])
        self.assertFalse(worktree.exists(), "失败 Attempt 的 worktree 必须清理")

        infos = []
        for event in events:
            if event["type"] != "failure.classified":
                continue
            details = event["payload"].get("error", {}).get("details", {})
            info = details.get("worktree_info")
            if info:
                infos.append(info)
        self.assertTrue(infos, "失败事件里必须有 worktree 清理结局")
        self.assertEqual(infos[-1]["status"], "cleaned")
        self.assertFalse(infos[-1]["preserved"])

    def test_non_edit_worktree_is_rejected_not_silently_ignored(self):
        self.configure(wiring.FakeSession, mode="readonly")
        with self.assertRaises(PlatformError) as caught:
            self.run_workflow()
        self.assertEqual(caught.exception.details.get("failure"), "flow_invalid")
        self.assertEqual(len(wiring.FakeSession.instances), 0)


if __name__ == "__main__":
    unittest.main()
