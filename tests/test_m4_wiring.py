#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 接线单测（T5a：run 记录先建 / 只读三层 / 失败矩阵）。

纯单元测试：不起真实 harness、不联网。git 基线、工作流解析、绑定、体检、
ACP 会话、产物收集、快照全部用桩替换，只验证接线本身：
该落的落事件、该置的置终态、该拒的拒。

运行：python3 tests/test_m4_wiring.py
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner import runner as runner_mod  # noqa: E402
from runner import snapshot as snapshot_mod  # noqa: E402
from runner.state import StateStore  # noqa: E402


# --------------------------------------------------------------------------
# 桩
# --------------------------------------------------------------------------
class _Port:
    def __init__(self, port_id, *, kind="file", path=None, schema=None,
                 required=True, from_ref=None):
        self.id = port_id
        self.type = kind
        self.path = path if path is not None else ("%s.out" % port_id)
        self.schema = schema
        self.required = required
        self.from_ref = from_ref


class _Node:
    type = "agent_stage"

    def __init__(self, node_id="n1", *, mode="readonly", role="writer"):
        self.id = node_id
        self.title = node_id
        self.role = role
        self.mode = mode
        self.worktree = False
        self.prompt_template = "任务：{{ input.brief }}"
        self.prompt_variables = ("input.brief",)
        self.inputs = [_Port("brief", kind="text", path="brief.txt")]
        self.outputs = [_Port("out", kind="file", path="out.md")]
        self.timeout_s = 30
        self.must_fix = False
        self.system_file = None


class _Flow:
    def __init__(self, nodes):
        self.id = "fake-flow"
        self.name = "假流程"
        self.version = "1.0.0"
        self.workflow_hash = "sha256:fake"
        self.nodes = nodes
        self.globals_prompts = []


class _RoleBinding:
    def __init__(self):
        self.harness = "kimi"
        self.provider = "moonshot"
        self.model = "kimi-k2"


class _Bind:
    def __init__(self):
        self.source_path = "/tmp/platform.toml"
        self.roles = {"writer": _RoleBinding()}
        self.defaults = {"timeout_s": 30}
        self.env = {}


class _Report:
    ok = True
    blocked = []
    downgrades = []


class _Baseline:
    created_repo = False
    baseline_commit = "abc123"
    branch = "main"
    dirty_paths = []
    identity = {}
    gitignore_written = False
    gitignore_appended = []
    gitignore_missing = []


class _Artifact:
    def __init__(self, name):
        self.artifact_id = "art_%s" % name
        self.name = name
        self.kind = "file"
        self.path = name
        self.bytes = 5
        self.sha256 = "0" * 64

    def to_dict(self):
        return {
            "artifact_id": self.artifact_id,
            "name": self.name,
            "kind": self.kind,
            "path": self.path,
            "bytes": self.bytes,
            "sha256": self.sha256,
        }


class _Turn:
    def __init__(self, status="completed", text="干完了"):
        self.status = status
        self.text = text
        self.usage = None
        self.error = None


class FakeSession:
    """假 ACP 会话：记录模式锁调用，模拟一次放行与一次被拒的权限请求。"""

    instances = []
    prompt_error = None

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.policy = kwargs.get("permission_policy")
        self.modes = []
        self.started = False
        self.closed = False
        self.permission_requests = []
        self.session_result = {
            "modes": {
                "currentModeId": "default",
                "availableModes": [
                    {
                        "id": "default",
                        "name": "Default",
                        "description": "Manual approvals; tools execute normally.",
                    },
                    {
                        "id": "plan",
                        "name": "Plan",
                        "description": "Read-only planning; no tool execution.",
                    },
                ],
            }
        }
        FakeSession.instances.append(self)

    def start(self):
        self.started = True

    def set_mode(self, mode):
        self.modes.append(mode)
        return None

    def prompt(self, text):
        if FakeSession.prompt_error is not None:
            raise FakeSession.prompt_error
        for title, kind in (
            ("mcp__cafe-submit__submit_artifact", "allow_once"),
            ("mcp__fs__write_file", "reject_once"),
        ):
            params = {
                "sessionId": "s1",
                "toolCall": {"title": title},
                "options": [
                    {
                        "optionId": "approve_once" if kind == "allow_once" else "reject",
                        "kind": kind,
                    }
                ],
            }
            self.permission_requests.append(params)
            if self.policy is not None:
                self.policy(params)
        return _Turn()

    def close(self):
        self.closed = True

    def frames_path(self):
        return Path("/tmp/fake-frames.jsonl")


def _snap(root, files=None, status=(), digest_skipped=()):
    return snapshot_mod.Snapshot(
        taken_at="2026-12-11T00:00:00+08:00",
        root=str(root),
        status_porcelain=tuple(status),
        files=dict(files or {}),
        digest_skipped=tuple(digest_skipped),
        ignored_prefixes=(".git",),
    )


# --------------------------------------------------------------------------
# 用例基类
# --------------------------------------------------------------------------
class WiringTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="m4-wiring-"))
        self.project = self.tmp / "project"
        self.project.mkdir()
        self.data = self.tmp / "data"
        self.pkg = self.tmp / "pkg"
        self.pkg.mkdir()
        (self.pkg / "flow.json").write_text(
            json.dumps({"identity": {"id": "fake-flow"}, "nodes": []}),
            encoding="utf-8",
        )
        FakeSession.instances = []
        FakeSession.prompt_error = None
        self._saved = {}
        self._install_stubs()

    def tearDown(self):
        for holder, attrs in self._saved.items():
            for name, old in attrs.items():
                setattr(holder, name, old)
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---- 桩的安装与还原 ----------------------------------------------
    def _patch(self, holder, name, value):
        # 同一用例里可能对同一属性二次打桩（例如子类覆盖基类桩）。
        # 只记录第一次的原始值，否则 tearDown 会把第一次的桩当成“原值”永久泄漏。
        bucket = self._saved.setdefault(holder, {})
        if name not in bucket:
            bucket[name] = getattr(holder, name)
        setattr(holder, name, value)

    def _install_stubs(self):
        self._patch(runner_mod.gitops, "ensure_baseline",
                    lambda *a, **k: _Baseline())
        self._patch(runner_mod.flow_mod, "load_flow",
                    lambda pkg: _Flow([_Node()]))
        self._patch(runner_mod, "flowpkg_findings", lambda pkg: [])
        self._patch(runner_mod.binding_mod, "load_binding",
                    lambda path: _Bind())
        self._patch(runner_mod.binding_mod, "resolve_role",
                    lambda bind, role: bind.roles.get(role))
        self._patch(runner_mod.preflight_mod, "preflight",
                    lambda *a, **k: _Report())
        self._patch(runner_mod.preflight_mod, "report_payload",
                    lambda report: {"ok": True})
        self._patch(runner_mod, "AcpSession", FakeSession)
        self._patch(runner_mod, "_resolve_binary", lambda name: "/bin/true")

        def fake_collect(self, *, attempt_id, stage_id, declared_outputs,
                         upstream, schema_root):
            return [_Artifact(item["name"]) for item in declared_outputs]

        def fake_read(self, artifact_id):
            return b"hello"

        self._patch(runner_mod.ArtifactStore, "collect", fake_collect)
        self._patch(runner_mod.ArtifactStore, "read", fake_read)

    # ---- 工具 -------------------------------------------------------
    def _snapshot_stub(self, snaps):
        """按调用顺序返回快照。"""
        seq = list(snaps)

        def take_snapshot(root, *, ignore_prefixes=(), max_bytes=None):
            if len(seq) > 1:
                return seq.pop(0)
            return seq[0]

        self._patch(runner_mod.snapshot_mod, "take_snapshot", take_snapshot)

    def run_workflow(self, **kwargs):
        params = dict(
            flow_pkg=self.pkg,
            project=self.project,
            data_dir=self.data,
            binding_path="/tmp/platform.toml",
            profiles_dir=str(self.tmp / "profiles"),
            inputs={"brief": "写个方案"},
        )
        params.update(kwargs)
        return runner_mod.run_workflow(**params)

    def only_run_id(self):
        runs = sorted((self.data / "runs").iterdir())
        self.assertEqual(len(runs), 1, "应当只有一个 run")
        return runs[0].name

    def events(self, run_id):
        store = EventStore(self.data)
        try:
            path = store.mirror_path(run_id)
        finally:
            store.close()
        out = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
        return out

    def types(self, events):
        return [item["type"] for item in events]

    def first(self, events, event_type):
        for item in events:
            if item["type"] == event_type:
                return item
        return None

    def run_row(self, run_id):
        store = EventStore(self.data)
        try:
            state = StateStore(store)
            return state.get_run(run_id)
        finally:
            store.close()


# --------------------------------------------------------------------------
# 1. run 记录先建
# --------------------------------------------------------------------------
class TestRunFirst(WiringTestBase):
    def test_minimal_flow_meta_reads_id_and_hash(self):
        workflow_id, digest, error = runner_mod._minimal_flow_meta(self.pkg)
        self.assertIsNone(error)
        self.assertEqual(workflow_id, "fake-flow")
        self.assertTrue(digest.startswith("sha256:"))
        self.assertEqual(digest, runner_mod._minimal_flow_meta(self.pkg)[1])

    def test_minimal_flow_meta_fails_gracefully(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        workflow_id, digest, error = runner_mod._minimal_flow_meta(empty)
        self.assertIsNone(workflow_id)
        self.assertIsNone(digest)
        self.assertIsNotNone(error)

    def test_run_row_exists_before_baseline_and_keeps_placeholder(self):
        # 最小解析拿不到 → 占位 sha256:unknown。
        self._patch(
            runner_mod,
            "_minimal_flow_meta",
            lambda pkg: (None, None, OSError("flow.json 读不出来")),
        )

        def boom(*args, **kwargs):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "工作区存在未提交改动",
                details={"dirty_paths": ["a.md"], "head": "abc"},
            )

        self._patch(runner_mod.gitops, "ensure_baseline", boom)

        with self.assertRaises(PlatformError):
            self.run_workflow()

        run_id = self.only_run_id()
        events = self.events(run_id)
        types = self.types(events)

        # run 先建：run.state.changed 在失败事件之前。
        self.assertIn("run.state.changed", types)
        self.assertIn("failure.classified", types)
        self.assertIn("run.rejected", types)
        self.assertLess(types.index("run.state.changed"), types.index("failure.classified"))

        row = self.run_row(run_id)
        self.assertEqual(row["workflow_hash"], "sha256:unknown")
        self.assertEqual(row["state"], "failed")

        classified = self.first(events, "failure.classified")
        self.assertEqual(classified["payload"]["category"], "workspace_dirty")
        self.assertEqual(classified["payload"]["terminal"], "failed")
        self.assertFalse(classified["payload"]["unknown"])

    def test_placeholder_is_written_in_events(self):
        self._patch(
            runner_mod,
            "_minimal_flow_meta",
            lambda pkg: (None, None, OSError("flow.json 读不出来")),
        )

        def boom(*args, **kwargs):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "工作区存在未提交改动",
                details={"dirty_paths": ["a.md"], "head": "abc"},
            )

        self._patch(runner_mod.gitops, "ensure_baseline", boom)
        with self.assertRaises(PlatformError):
            self.run_workflow()

        run_id = self.only_run_id()
        events = self.events(run_id)
        rejected = self.first(events, "run.rejected")
        self.assertIsNotNone(rejected)
        details = rejected["payload"]["error"]["details"]
        self.assertEqual(details["workflow_hash"], "sha256:unknown")
        self.assertTrue(details["hash_placeholder"])


# --------------------------------------------------------------------------
# 2. 只读三层接线
# --------------------------------------------------------------------------
class TestReadonlyLayers(WiringTestBase):
    def test_mode_id_mapping_is_explicit(self):
        self.assertEqual(runner_mod.MODE_ID_BY_NODE_MODE["plan"], "plan")
        self.assertEqual(runner_mod.MODE_ID_BY_NODE_MODE["readonly"], "plan")
        self.assertEqual(runner_mod.MODE_ID_BY_NODE_MODE["edit"], "default")
        self.assertNotIn("auto", runner_mod.MODE_ID_BY_NODE_MODE)
        self.assertNotIn("yolo", runner_mod.MODE_ID_BY_NODE_MODE)
        self.assertIsNone(runner_mod._mode_id_for("auto"))
        self.assertIsNone(runner_mod._mode_id_for("yolo"))
        self.assertIsNone(runner_mod._mode_id_for(None))
        self.assertEqual(runner_mod.FORBIDDEN_NODE_MODES, ("auto", "yolo"))

    def test_permission_policy_is_exact_not_substring(self):
        policy = runner_mod._permission_policy()
        allowed = policy(
            {
                "toolCall": {"title": "mcp__cafe-submit__submit_artifact"},
                "options": [{"optionId": "approve_once", "kind": "allow_once"}],
            }
        )
        self.assertEqual(allowed["outcome"]["outcome"], "selected")
        # M3 的子串写法不再放行。
        self.assertIsNone(
            policy(
                {
                    "toolCall": {"title": "cafe-submit: submit_artifact"},
                    "options": [{"optionId": "approve_once", "kind": "allow_once"}],
                }
            )
        )
        self.assertIsNone(
            policy(
                {
                    "toolCall": {"title": "mcp__evil__submit_artifact"},
                    "options": [{"optionId": "approve_once", "kind": "allow_once"}],
                }
            )
        )

    def test_readonly_stage_snapshots_denials_and_mode_lock(self):
        self._snapshot_stub(
            [
                _snap(self.project, files={"a.md": {"sha256": "1", "bytes": 1, "mtime_ns": 1}},
                      digest_skipped=("big.bin",)),
            ]
        )
        result = self.run_workflow()
        run_id = result["run_id"]
        events = self.events(run_id)
        types = self.types(events)

        self.assertIn("readonly.snapshot.taken", types)
        self.assertIn("readonly.snapshot.compared", types)
        self.assertIn("permission.denied", types)
        self.assertIn("readonly.mode_lock", types)

        taken = self.first(events, "readonly.snapshot.taken")
        self.assertEqual(taken["payload"]["level"], "audit-readonly")
        self.assertIn("limitation", taken["payload"])
        self.assertEqual(taken["payload"]["digest_skipped"], ["big.bin"])

        compared = self.first(events, "readonly.snapshot.compared")
        self.assertFalse(compared["payload"]["has_changes"])

        denied = self.first(events, "permission.denied")
        self.assertEqual(denied["payload"]["title"], "mcp__fs__write_file")
        self.assertEqual(denied["payload"]["node_id"], "n1")

        lock = self.first(events, "readonly.mode_lock")
        # 模式锁可用，但与产物交付冲突 → 退回补偿档。
        self.assertFalse(lock["payload"]["enabled"])
        self.assertTrue(lock["payload"]["supported"])
        self.assertEqual(lock["payload"]["mode_id"], "plan")
        self.assertIn("模式锁可用但与产物交付冲突，未启用", lock["payload"]["reason"])

        session = FakeSession.instances[0]
        self.assertEqual(session.modes, ["plan", "default"])

        # 只读等级写进 run.json。
        run_json = json.loads(Path(result["run_json"]).read_text(encoding="utf-8"))
        self.assertEqual(run_json["readonly_level"], "audit-readonly")
        self.assertEqual(run_json["readonly_limitation"], runner_mod.READONLY_LIMITATION)
        self.assertIn("不是安全边界", run_json["readonly_limitation"])

    def test_readonly_violation_fails_stage_and_run(self):
        before = _snap(self.project, files={"a.md": {"sha256": "1", "bytes": 1, "mtime_ns": 1}})
        after = _snap(self.project, files={"a.md": {"sha256": "2", "bytes": 1, "mtime_ns": 2}})
        self._snapshot_stub([before, after])

        with self.assertRaises(PlatformError):
            self.run_workflow()

        run_id = self.only_run_id()
        events = self.events(run_id)
        types = self.types(events)

        self.assertIn("readonly.violation", types)
        self.assertIn("failure.classified", types)
        classified = self.first(events, "failure.classified")
        self.assertEqual(classified["payload"]["category"], "readonly_violation")
        self.assertEqual(classified["payload"]["terminal"], "failed")

        row = self.run_row(run_id)
        self.assertEqual(row["state"], "failed")

        # 不自动还原：差异清单里能看到改动，工作区文件还在。
        violation = self.first(events, "readonly.violation")
        self.assertTrue(violation["payload"]["error"]["details"]["diff"]["changed"])

    def test_auto_mode_is_never_enabled(self):
        self._patch(runner_mod.flow_mod, "load_flow",
                    lambda pkg: _Flow([_Node(mode="auto")]))
        self._snapshot_stub([_snap(self.project)])

        result = self.run_workflow()
        run_id = result["run_id"]
        events = self.events(run_id)
        lock = self.first(events, "readonly.mode_lock")
        self.assertIsNotNone(lock)
        self.assertIsNone(lock["payload"]["mode_id"])
        self.assertFalse(lock["payload"]["enabled"])
        self.assertIn("永不启用", lock["payload"]["reason"])

        # auto 列一律拒绝：提交工具也被拒。
        denied = self.first(events, "permission.denied")
        self.assertIsNotNone(denied)
        self.assertEqual(denied["payload"]["title"], "mcp__cafe-submit__submit_artifact")
        self.assertEqual(FakeSession.instances[0].modes, [])


# --------------------------------------------------------------------------
# 3. 失败矩阵接线
# --------------------------------------------------------------------------
class TestFailureMatrix(WiringTestBase):
    def test_preflight_blocked_sets_blocked_terminal(self):
        def boom(*args, **kwargs):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "体检未通过",
                details={"blocked": ["readonly"], "downgrades": []},
            )

        self._patch(runner_mod.preflight_mod, "preflight", boom)

        with self.assertRaises(PlatformError):
            self.run_workflow()

        run_id = self.only_run_id()
        events = self.events(run_id)
        types = self.types(events)
        self.assertIn("preflight.blocked", types)
        self.assertIn("failure.classified", types)

        classified = self.first(events, "failure.classified")
        self.assertEqual(classified["payload"]["category"], "preflight_blocked")
        self.assertEqual(classified["payload"]["terminal"], "blocked")

        row = self.run_row(run_id)
        self.assertEqual(row["state"], "blocked")

    def test_unclassified_failure_carries_unknown_true(self):
        FakeSession.prompt_error = RuntimeError("桩里炸了")
        self._snapshot_stub([_snap(self.project)])

        with self.assertRaises(RuntimeError):
            self.run_workflow()

        run_id = self.only_run_id()
        events = self.events(run_id)
        classified = self.first(events, "failure.classified")
        self.assertIsNotNone(classified)
        self.assertTrue(classified["payload"]["unknown"])
        self.assertEqual(classified["payload"]["category"], "unknown")
        self.assertEqual(classified["payload"]["terminal"], "failed")

        # 不允许留下中间态。
        row = self.run_row(run_id)
        self.assertEqual(row["state"], "failed")

    def test_turn_timeout_is_retryable_then_fails(self):
        class _TimeoutSession(FakeSession):
            def prompt(self, text):
                return _Turn(status="timeout", text="")

        self._patch(runner_mod, "AcpSession", _TimeoutSession)
        self._snapshot_stub([_snap(self.project)])

        with self.assertRaises(PlatformError):
            self.run_workflow()

        run_id = self.only_run_id()
        events = self.events(run_id)
        classified = self.first(events, "failure.classified")
        self.assertEqual(classified["payload"]["category"], "turn_timeout")
        self.assertIsNone(classified["payload"]["terminal"])
        self.assertTrue(classified["payload"]["retryable"])
        self.assertEqual(classified["payload"]["max_retries"], 1)

        row = self.run_row(run_id)
        self.assertEqual(row["state"], "failed")

    def test_artifact_rejection_uses_matrix_event(self):
        def boom(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物没交上来",
                details={"missing": ["out"]},
            )

        self._patch(runner_mod.ArtifactStore, "collect", boom)
        self._snapshot_stub([_snap(self.project)])

        with self.assertRaises(PlatformError):
            self.run_workflow()

        run_id = self.only_run_id()
        events = self.events(run_id)
        types = self.types(events)
        self.assertIn("artifact.rejected", types)
        classified = self.first(events, "failure.classified")
        self.assertEqual(classified["payload"]["category"], "artifact_schema")
        # artifact_schema 可重试一次：终态是 None，用完重试次数才落 failed。
        self.assertIsNone(classified["payload"]["terminal"])
        self.assertTrue(classified["payload"]["retryable"])
        self.assertEqual(classified["payload"]["max_retries"], 1)
        self.assertEqual(self.run_row(run_id)["state"], "failed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
