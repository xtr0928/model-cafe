#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8-T3 试跑的测试（桩会话；真实 Kimi 一轮按额度跳过）。

运行：python3 tests/test_m8_trial.py
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
for p in (str(PLATFORM_DIR), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import flowpkg  # noqa: E402
import test_m4_wiring as wiring  # noqa: E402
from runner import flow as flow_mod  # noqa: E402
from runner import binding as binding_mod  # noqa: E402

#: 在用例装桩前抓住真实的 load_flow／load_binding（WiringTestBase 会换成桩）。
REAL_LOAD_FLOW = flow_mod.load_flow
REAL_LOAD_BINDING = binding_mod.load_binding
from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner import runner as runner_mod  # noqa: E402
from share.trial import trial  # noqa: E402

SRC_PKG = ROOT / "examples" / "flow-packages" / "plan-review-fix"
BINDING = ROOT / "examples" / "platform.toml"
PROFILES = PLATFORM_DIR / "profiles"


class TrialCase(wiring.WiringTestBase):
    def setUp(self):
        super().setUp()
        # 只读阶段的快照：固定空差异
        self._patch(runner_mod.snapshot_mod, "take_snapshot",
                    lambda root, **kw: wiring._snap(root))
        self._patch(runner_mod.snapshot_mod, "diff_snapshots",
                    lambda a, b, **kw: {"changed": [], "added": [], "removed": [],
                                        "status_changed": []})
        self._patch(runner_mod.preflight_mod, "report_payload", lambda report: {"ok": True})
        # 试跑要真的读裁剪后的包与真实绑定（四个角色都在）：换回真实现。
        self._patch(runner_mod.flow_mod, "load_flow", REAL_LOAD_FLOW)
        self._patch(runner_mod.binding_mod, "load_binding", REAL_LOAD_BINDING)
        self.store = EventStore(str(self.tmp / "caller-data"))

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        super().tearDown()

    def make_pkg(self, *, drop_mustfix=True, drop_readonly=False):
        pkg = self.tmp / "pkg" / "plan-review-fix"
        shutil.copytree(SRC_PKG, pkg)
        flow = json.loads((pkg / "flow.json").read_text(encoding="utf-8"))
        for node in flow.get("nodes") or []:
            if drop_mustfix:
                node.pop("must_fix", None)
            if node.get("gate"):
                node.pop("gate", None)
            if drop_readonly and str(node.get("mode")) == "readonly":
                node["mode"] = "edit"
        (pkg / "flow.json").write_text(json.dumps(flow, ensure_ascii=False, indent=2),
                                       encoding="utf-8")
        flowpkg.write_manifest(str(pkg))
        return pkg

    def run_trial(self, pkg, work_root=None):
        return trial(pkg, binding_path=str(BINDING), profiles_dir=str(PROFILES),
                     work_root=str(work_root or (self.tmp / "work-root")),
                     events=self.store)

    def test_stub_run_only_readonly_stage_and_event(self):
        pkg = self.make_pkg()
        work_root = self.tmp / "work-root"
        before = {p.name for p in self.tmp.iterdir()}
        res = self.run_trial(pkg, work_root)
        self.assertTrue(res["ok"], res)
        self.assertIsNotNone(res["stage_id"])
        self.assertTrue(Path(res["work_root"]).is_dir())
        self.assertTrue(os.path.realpath(res["work_root"]).startswith(
            os.path.realpath(str(work_root))))
        self.assertTrue(res["artifact_ids"])
        events = self.store.read(after_seq=0, limit=1000)
        finished = [e for e in events if e.type == "share.trial_finished"]
        self.assertEqual(len(finished), 1)
        payload = finished[0].payload
        for key in ("pkg", "workflow_id", "ok", "stage_id", "artifact_ids",
                    "failure", "next_step"):
            self.assertIn(key, payload)
        self.assertTrue(payload["ok"])
        # 只跑了只读阶段
        self.assertEqual(len(wiring.FakeSession.instances), 1)
        # work_root 之外没有新文件被写（只多出 work_root 这一个目录）
        after = {p.name for p in self.tmp.iterdir()}
        self.assertEqual(after - before, {"work-root"}, after - before)

    def test_no_readonly_node_raises_without_products(self):
        pkg = self.make_pkg(drop_readonly=True)
        work_root = self.tmp / "wr2"
        with self.assertRaises(PlatformError) as caught:
            self.run_trial(pkg, work_root)
        self.assertEqual(caught.exception.category.value, "precondition_failed")
        self.assertEqual(len(wiring.FakeSession.instances), 0)
        self.assertFalse(work_root.exists())

    def test_rejected_role_blocks_before_any_harness(self):
        pkg = self.make_pkg()
        # 造一个拒绝：把体检目录改成空 → 角色全被拒
        empty = self.tmp / "empty-profiles"
        empty.mkdir()
        with self.assertRaises(PlatformError) as caught:
            trial(pkg, binding_path=str(BINDING), profiles_dir=str(empty),
                  work_root=str(self.tmp / "wr3"), events=self.store)
        self.assertEqual(caught.exception.category.value, "precondition_failed")
        self.assertEqual(len(wiring.FakeSession.instances), 0)

    def test_failure_is_classified_with_next_step(self):
        pkg = self.make_pkg()
        self._patch(runner_mod, "AcpSession", _FailingSession)
        res = self.run_trial(pkg, self.tmp / "wr4")
        self.assertFalse(res["ok"])
        self.assertTrue(res["failure"])
        self.assertTrue(res["next_step"])

    def test_other_project_untouched(self):
        pkg = self.make_pkg()
        other = self.tmp / "other-project"
        other.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=str(other), check=True)
        subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=str(other), check=True)
        subprocess.run(["git", "config", "user.name", "t"], cwd=str(other), check=True)
        (other / "a.txt").write_text("x\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=str(other), check=True)
        subprocess.run(["git", "commit", "-qm", "init"], cwd=str(other), check=True)
        before = subprocess.run(["git", "status", "--porcelain"], cwd=str(other),
                                capture_output=True, text=True, check=True).stdout
        self.run_trial(pkg, self.tmp / "wr5")
        after = subprocess.run(["git", "status", "--porcelain"], cwd=str(other),
                               capture_output=True, text=True, check=True).stdout
        self.assertEqual(before, after)
        self.assertEqual(before, "")


class _FailingSession(wiring.FakeSession):
    def prompt(self, text):
        raise PlatformError(wiring.ErrorCategory.INTERNAL, "桩失败", details={})


@unittest.skipUnless(os.environ.get("CAFE_RUN_REAL_TRIAL") == "1",
                     "真实 Kimi 试跑需要额度；默认跳过")
class RealTrialCase(unittest.TestCase):
    def test_real_trial(self):
        pass


if __name__ == "__main__":
    unittest.main(verbosity=1)
