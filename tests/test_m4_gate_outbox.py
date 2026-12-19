#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 接线单测（T5c：mustFix 门禁与 outbox）。

纯单元测试：不起真实 harness、不联网。git 基线、工作流解析、绑定、体检、
ACP 会话、产物收集、快照全部用桩替换，只验证接线本身：

- 评审缺 id 被补号，补号后的内容写回产物并进了修复阶段；
- 修复漏回应被门禁拦下并落 mustfix.gate.blocked，阶段 failed，run 置 blocked；
- 全部回应且验证 closed 时落 mustfix.gate.passed 并放行；
- 包里没有 gate 节点时只做解析与补号，不报错；
- 每个成功阶段 enqueue 两条 outbox 记录且带幂等线索；收尾 flush 一次；
- 没配置 sync_url 时 run.json 写明未启用。

运行：python3 tests/test_m4_gate_outbox.py
"""

from __future__ import annotations

import json
import os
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
from sync import outbox as outbox_mod  # noqa: E402

#: 假的 token 值（不是真密钥，只用来验证「令牌值不落盘」）。
FAKE_TOKEN = "test-token-not-a-secret"
TOKEN_ENV = "TEST_M4_SYNC_TOKEN"

#: 产物内容登记表：artifact_id -> 字节。
CONTENT = {}

#: flush 调用次数（验证「收尾 flush 一次」）。
FLUSH_CALLS = []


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

    def __init__(self, node_id, *, mode="readonly", role="writer",
                 must_fix=False, gate=None, inputs=(), outputs=(),
                 prompt=""):
        self.id = node_id
        self.title = node_id
        self.role = role
        self.mode = mode
        self.worktree = False
        self.prompt_template = prompt
        self.prompt_variables = ()
        self.inputs = list(inputs)
        self.outputs = list(outputs)
        self.timeout_s = 30
        self.must_fix = must_fix
        self.gate = gate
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
        self.roles = {
            "writer": _RoleBinding(),
            "reviewer": _RoleBinding(),
            "fixer": _RoleBinding(),
            "verifier": _RoleBinding(),
        }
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


class _Turn:
    def __init__(self, status="completed", text="干完了"):
        self.status = status
        self.text = text
        self.usage = None
        self.error = None


class FakeSession:
    """假 ACP 会话。"""

    instances = []

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.started = False
        self.closed = False
        self.session_result = {
            "modes": {
                "currentModeId": "default",
                "availableModes": [
                    {"id": "default", "name": "Default",
                     "description": "Manual approvals; tools execute normally."},
                    {"id": "plan", "name": "Plan",
                     "description": "Read-only planning; no tool execution."},
                ],
            }
        }
        FakeSession.instances.append(self)

    def start(self):
        self.started = True

    def set_mode(self, mode):
        return None

    def prompt(self, text):
        return _Turn()

    def close(self):
        self.closed = True

    def frames_path(self):
        return Path("/tmp/fake-frames.jsonl")


class _StubTransport:
    """假的传输层：记录请求，返回带回执的响应。"""

    def __init__(self):
        self.posts = []

    def post(self, path, body):
        self.posts.append({"path": path, "body": body})
        if path == "/api/tasks/contribute":
            return {"contribution_id": "c-%d" % len(self.posts)}
        if path == "/api/tasks/artifact":
            return {"artifact": {"id": "a-%d" % len(self.posts)}}
        return {"contributions": []}


# --------------------------------------------------------------------------
# 用例基类
# --------------------------------------------------------------------------
class GateOutboxTestBase(unittest.TestCase):
    """四个阶段的假流程：出方案 → 评审 → 修复 → 验证。"""

    #: 评审产物：两条 mustFix 都缺 id（平台补号）。
    REVIEW = {
        "verdict": "needs_revision",
        "summary": "要改",
        "mustFix": [
            {"location": "a.py", "problem": "缺测试", "requirement": "补测试"},
            {"location": "b.py", "problem": "缺注释", "requirement": "补注释"},
        ],
    }

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="m4-gate-outbox-"))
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
        CONTENT.clear()
        FLUSH_CALLS.clear()
        # 产物内容策略：fix_mode / verdict_mode 决定修复与验证产物。
        self.fix_mode = "all"
        self.verdict_mode = "closed"
        self.review_stage_id = None
        self.transport = None
        self._saved = {}
        self._install_stubs()
        os.environ[TOKEN_ENV] = FAKE_TOKEN

    def tearDown(self):
        for holder, attrs in self._saved.items():
            for name, old in attrs.items():
                setattr(holder, name, old)
        os.environ.pop(TOKEN_ENV, None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---- 桩 ----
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
        self._patch(runner_mod.snapshot_mod, "take_snapshot",
                    lambda root, **k: _snap(self.project))

        case = self

        def fake_collect(self, *, attempt_id, stage_id, declared_outputs,
                         upstream, schema_root):
            out = []
            for decl in declared_outputs:
                name = decl["name"]
                content = case._content_for(name, stage_id)
                out.append(_Artifact(name, content))
            return out

        def fake_read(self, artifact_id):
            return CONTENT.get(artifact_id, b"")

        self._patch(runner_mod.ArtifactStore, "collect", fake_collect)
        self._patch(runner_mod.ArtifactStore, "read", fake_read)

        def make_outbox(events, *, base_url, token, transport=None, **kwargs):
            box = outbox_mod.Outbox(events, base_url=base_url, token=token,
                                    transport=self.transport)
            original = box.flush

            def counting_flush(*args, **kw):
                FLUSH_CALLS.append(1)
                return original(*args, **kw)

            box.flush = counting_flush
            return box

        self._patch(runner_mod, "Outbox", make_outbox)

    # ---- 产物内容 ----
    def _review_ids(self):
        """评审产物的 mustFix id 列表（评审自己给的 + 平台补的），按出现顺序。

        补号规则与平台 mustfix 一致：MF-<stage 末 6 位>-<n>，避开评审已有的号。
        """
        suffix = self.review_stage_id[-6:]
        explicit = []
        missing = 0
        for entry in self.REVIEW.get("mustFix") or []:
            rid = entry.get("id")
            if isinstance(rid, str) and rid.strip():
                explicit.append(rid.strip())
            else:
                missing += 1
        used = set(explicit)
        generated = []
        counter = 0
        while len(generated) < missing:
            counter += 1
            candidate = "MF-%s-%d" % (suffix, counter)
            if candidate in used:
                continue
            used.add(candidate)
            generated.append(candidate)
        out = []
        index = 0
        for entry in self.REVIEW.get("mustFix") or []:
            rid = entry.get("id")
            if isinstance(rid, str) and rid.strip():
                out.append(rid.strip())
            else:
                out.append(generated[index])
                index += 1
        return out

    def _content_for(self, name, stage_id):
        if name == "plan":
            return "# 方案\n".encode("utf-8")
        if name == "review":
            self.review_stage_id = stage_id
            return json.dumps(self.REVIEW, ensure_ascii=False).encode("utf-8")
        if name == "report":
            ids = self._review_ids()
            if self.fix_mode == "none":
                responses = []
            elif self.fix_mode == "partial":
                responses = [{"id": ids[0], "status": "fixed",
                              "reason": "补了", "evidence": "tests/a.py"}]
            else:
                responses = []
                for position, rid in enumerate(ids):
                    if position % 2 == 0:
                        responses.append({
                            "id": rid, "status": "fixed",
                            "reason": "补了测试", "evidence": "tests/a.py",
                        })
                    else:
                        responses.append({
                            "id": rid, "status": "rejected",
                            "reason": "这条不该改", "evidence": "design.md",
                        })
            return json.dumps(
                {"responses": responses, "summary": "改完了"},
                ensure_ascii=False,
            ).encode("utf-8")
        if name == "verdicts":
            ids = self._review_ids()
            if self.verdict_mode == "open":
                verdicts = [{"id": rid, "verdict": "closed"} for rid in ids]
                verdicts[-1]["verdict"] = "open"
            else:
                verdicts = [{"id": rid, "verdict": "closed"} for rid in ids]
            return json.dumps(
                {"verdicts": verdicts, "summary": "都闭环了"},
                ensure_ascii=False,
            ).encode("utf-8")
        return b""

    # ---- 流程 ----
    def _nodes(self, *, with_gate=True):
        nodes = [
            _Node("n_plan", mode="plan", role="writer",
                  inputs=[_Port("brief", kind="text", path="brief.txt")],
                  outputs=[_Port("plan", kind="file", path="plan.md")],
                  prompt="任务：{{ input.brief }}"),
            _Node("n_review", mode="readonly", role="reviewer", must_fix=True,
                  inputs=[_Port("plan", kind="file", path="plan.md",
                                from_ref="n_plan.plan")],
                  outputs=[_Port("review", kind="json", path="review.json")],
                  prompt="评审：{{ input.plan }}"),
            _Node("n_fix", mode="edit", role="fixer",
                  inputs=[_Port("review", kind="file", path="review.json",
                                from_ref="n_review.review")],
                  outputs=[_Port("report", kind="json", path="fix-report.json")],
                  prompt="修复：{{ input.review }}"),
        ]
        gate = {"kind": "mustfix", "inputs": ["n_review.review", "n_fix.report"]}
        nodes.append(
            _Node("n_verify", mode="readonly", role="verifier",
                  gate=gate if with_gate else None,
                  inputs=[_Port("review", kind="file", path="review.json",
                                from_ref="n_review.review"),
                          _Port("report", kind="file", path="fix-report.json",
                                from_ref="n_fix.report")],
                  outputs=[_Port("verdicts", kind="json",
                                 path="verify-report.json")],
                  prompt="验证：{{ input.review }} {{ input.report }}")
        )
        return nodes

    def _install_flow(self, *, with_gate=True):
        nodes = self._nodes(with_gate=with_gate)
        self._patch(runner_mod.flow_mod, "load_flow",
                    lambda pkg: _Flow(nodes))

    # ---- 工具 ----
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

    def all_of(self, events, event_type):
        return [item for item in events if item["type"] == event_type]

    def run_row(self, run_id):
        store = EventStore(self.data)
        try:
            return StateStore(store).get_run(run_id)
        finally:
            store.close()

    def stages(self, run_id):
        store = EventStore(self.data)
        try:
            return StateStore(store).list_stages(run_id)
        finally:
            store.close()

    def run_json(self, run_id):
        path = self.data / "runs" / run_id / "run.json"
        return json.loads(path.read_text(encoding="utf-8"))


class _Artifact:
    def __init__(self, name, content):
        self.artifact_id = "art_%s" % name
        self.name = name
        self.kind = "json" if name in ("review", "report", "verdicts") else "file"
        self.path = "%s.out" % name
        self.bytes = len(content)
        self.sha256 = "0" * 64
        CONTENT[self.artifact_id] = content

    def to_dict(self):
        return {
            "artifact_id": self.artifact_id,
            "name": self.name,
            "kind": self.kind,
            "path": self.path,
            "bytes": self.bytes,
            "sha256": self.sha256,
        }


def _snap(root):
    return snapshot_mod.Snapshot(
        taken_at="2026-12-11T00:00:00+08:00",
        root=str(root),
        status_porcelain=(),
        files={},
        digest_skipped=(),
        ignored_prefixes=(".git",),
    )


# --------------------------------------------------------------------------
# 1. 评审补号
# --------------------------------------------------------------------------
class TestReviewIds(GateOutboxTestBase):
    def test_missing_ids_are_generated_and_written_back(self):
        """评审缺 id 被补号，补号后的内容要进到修复阶段。"""
        self._install_flow()
        result = self.run_workflow()
        run_id = result["run_id"]
        events = self.events(run_id)
        types = self.types(events)

        self.assertIn("mustfix.parsed", types)
        self.assertIn("mustfix.ids_generated", types)

        parsed = self.first(events, "mustfix.parsed")
        self.assertTrue(parsed["payload"]["ok"])
        self.assertEqual(parsed["payload"]["count"], 2)

        generated = self.first(events, "mustfix.ids_generated")
        ids = generated["payload"]["generated"]
        self.assertEqual(len(ids), 2)
        suffix = self.review_stage_id[-6:]
        self.assertEqual(ids, ["MF-%s-1" % suffix, "MF-%s-2" % suffix])

        # 补号后的评审内容进了修复阶段的提示词。
        prompts = [
            item for item in self.all_of(events, "prompt.rendered")
            if "修复：" in item["payload"]["rendered"]
        ]
        self.assertEqual(len(prompts), 1)
        for rid in ids:
            self.assertIn(rid, prompts[0]["payload"]["rendered"])

    def test_generated_ids_avoid_existing_numbers(self):
        """评审自己给了 id 时，平台补的号避开它。"""
        self.REVIEW = {
            "verdict": "needs_revision",
            "summary": "要改",
            "mustFix": [
                {"id": "MF-%s-1" % ("x" * 6), "location": "a.py",
                 "problem": "缺测试", "requirement": "补测试"},
                {"location": "b.py", "problem": "缺注释", "requirement": "补注释"},
            ],
        }
        self._install_flow()
        result = self.run_workflow()
        events = self.events(result["run_id"])
        generated = self.first(events, "mustfix.ids_generated")
        self.assertIsNotNone(generated)
        self.assertNotIn("MF-%s-1" % ("x" * 6), generated["payload"]["generated"])
        self.assertEqual(len(generated["payload"]["generated"]), 1)

        parsed = self.first(events, "mustfix.parsed")
        self.assertIn("MF-%s-1" % ("x" * 6), parsed["payload"]["ids"])
        self.assertEqual(parsed["payload"]["count"], 2)

        # 门禁照常放行：回应按真实 id 给。
        self.assertEqual(self.run_row(result["run_id"])["state"], "succeeded")


# --------------------------------------------------------------------------
# 2. 门禁拦下
# --------------------------------------------------------------------------
class TestGateBlocks(GateOutboxTestBase):
    def test_missing_response_is_blocked(self):
        """修复漏回应被门禁拦下：落 mustfix.gate.blocked，阶段 failed，run blocked。"""
        self.fix_mode = "none"
        self._install_flow()

        with self.assertRaises(PlatformError):
            self.run_workflow()

        run_id = self.only_run_id()
        events = self.events(run_id)
        types = self.types(events)

        self.assertIn("mustfix.responded", types)
        self.assertIn("mustfix.verified", types)
        self.assertIn("mustfix.gate.blocked", types)
        self.assertNotIn("mustfix.gate.passed", types)

        blocked = self.first(events, "mustfix.gate.blocked")
        payload = blocked["payload"]
        self.assertEqual(payload["category"], "mustfix_open")
        self.assertEqual(payload["terminal"], "blocked")
        self.assertTrue(payload["blocked_ids"])
        self.assertIn("未回应", payload["reason"])
        for rid in payload["blocked_ids"]:
            self.assertIn(rid, payload["reason"])

        # 阶段 failed、run blocked。
        self.assertEqual(self.run_row(run_id)["state"], "blocked")
        stages = self.stages(run_id)
        self.assertEqual(stages[-1]["state"], "failed")
        self.assertEqual(stages[-1]["node_id"], "n_verify")

    def test_open_verdict_is_blocked(self):
        """验证判 open 也拦下。"""
        self.verdict_mode = "open"
        self._install_flow()

        with self.assertRaises(PlatformError):
            self.run_workflow()

        run_id = self.only_run_id()
        events = self.events(run_id)
        blocked = self.first(events, "mustfix.gate.blocked")
        self.assertIsNotNone(blocked)
        self.assertTrue(blocked["payload"]["blocked_ids"])
        self.assertEqual(self.run_row(run_id)["state"], "blocked")


# --------------------------------------------------------------------------
# 3. 门禁放行
# --------------------------------------------------------------------------
class TestGatePasses(GateOutboxTestBase):
    def test_all_answered_and_closed_passes(self):
        """全部回应且验证 closed：落 mustfix.gate.passed 并放行。"""
        self._install_flow()
        result = self.run_workflow()
        run_id = result["run_id"]
        events = self.events(run_id)
        types = self.types(events)

        self.assertIn("mustfix.gate.passed", types)
        self.assertNotIn("mustfix.gate.blocked", types)

        passed = self.first(events, "mustfix.gate.passed")
        self.assertTrue(passed["payload"]["ok"])
        self.assertEqual(passed["payload"]["count"], 2)

        responded = self.first(events, "mustfix.responded")
        self.assertTrue(responded["payload"]["ok"])
        self.assertEqual(responded["payload"]["unanswered"], [])

        verified = self.first(events, "mustfix.verified")
        self.assertTrue(verified["payload"]["ok"])
        self.assertEqual(verified["payload"]["open"], [])

        self.assertEqual(self.run_row(run_id)["state"], "succeeded")
        self.assertEqual(result["status"], "succeeded")


# --------------------------------------------------------------------------
# 4. 没有 gate 节点
# --------------------------------------------------------------------------
class TestNoGate(GateOutboxTestBase):
    def test_no_gate_node_only_parses(self):
        """包里没有 gate 节点：只做解析与补号，不做门禁，也不报错。"""
        self._install_flow(with_gate=False)
        result = self.run_workflow()
        run_id = result["run_id"]
        events = self.events(run_id)
        types = self.types(events)

        self.assertIn("mustfix.parsed", types)
        self.assertIn("mustfix.ids_generated", types)
        self.assertNotIn("mustfix.gate.passed", types)
        self.assertNotIn("mustfix.gate.blocked", types)
        self.assertEqual(self.run_row(run_id)["state"], "succeeded")
        self.assertEqual(result["status"], "succeeded")


# --------------------------------------------------------------------------
# 5. outbox
# --------------------------------------------------------------------------
class TestOutboxWiring(GateOutboxTestBase):
    def test_each_stage_enqueues_two_records_with_idempotency(self):
        """每个成功阶段 enqueue 两条 outbox 记录，且带幂等线索。"""
        self.transport = _StubTransport()
        self._install_flow()
        result = self.run_workflow(
            sync_url="http://127.0.0.1:61900",
            sync_token_env=TOKEN_ENV,
        )
        run_id = result["run_id"]

        store = EventStore(self.data)
        try:
            with store.transaction() as tx:
                cursor = tx.execute(
                    "SELECT * FROM outbox ORDER BY created_at ASC, rowid ASC"
                )
                rows = [dict(row) for row in cursor.fetchall()]
        finally:
            store.close()

        # 四个阶段，每个阶段两条：contribute 与 artifact。
        self.assertEqual(len(rows), 8)
        kinds = sorted(row["kind"] for row in rows)
        self.assertEqual(kinds, ["artifact"] * 4 + ["contribute"] * 4)

        for row in rows:
            self.assertEqual(row["run_id"], run_id)
            self.assertTrue(row["stage_id"])
            self.assertTrue(row["attempt_id"])
            body = json.loads(row["payload"])
            content = body.get("content")
            clue = None
            if isinstance(content, dict):
                clue = content.get("platform_op")
            if clue is None:
                clue = body.get("platform_op")
            self.assertIsNotNone(clue, "记录里没有幂等线索：%r" % body)
            self.assertEqual(clue["op_id"], row["op_id"])
            self.assertEqual(clue["run_id"], run_id)
            self.assertEqual(clue["stage_id"], row["stage_id"])
            self.assertEqual(clue["attempt_id"], row["attempt_id"])

        # contribute 的线索在 content.platform_op 下。
        for row in rows:
            if row["kind"] == "contribute":
                body = json.loads(row["payload"])
                self.assertIn("platform_op", body["content"])

        # 令牌值不落盘。
        run_json_text = (self.data / "runs" / run_id / "run.json").read_text(
            encoding="utf-8"
        )
        self.assertNotIn(FAKE_TOKEN, run_json_text)

    def test_flush_happens_once_at_the_end(self):
        """run 收尾 flush 一次。"""
        self.transport = _StubTransport()
        self._install_flow()
        result = self.run_workflow(
            sync_url="http://127.0.0.1:61900",
            sync_token_env=TOKEN_ENV,
        )

        self.assertEqual(len(FLUSH_CALLS), 1, "收尾只 flush 一次")
        # 8 条记录各发一次。
        self.assertEqual(len(self.transport.posts), 8)

        run_json = self.run_json(result["run_id"])
        self.assertTrue(run_json["sync"]["enabled"])
        self.assertEqual(run_json["sync"]["enqueued"], 8)
        self.assertEqual(run_json["sync"]["flush"]["ack"], 8)
        self.assertEqual(run_json["sync"]["flush"]["sync_unknown"], 0)

    def test_not_configured_writes_reason_to_run_json(self):
        """没配置 sync_url 时 run.json 要写明未启用与原因。"""
        self.transport = _StubTransport()
        self._install_flow()
        result = self.run_workflow()

        run_json = self.run_json(result["run_id"])
        self.assertFalse(run_json["sync"]["enabled"])
        self.assertTrue(run_json["sync"]["reason"])
        self.assertIn("sync_url", run_json["sync"]["reason"])
        self.assertIsNone(run_json["sync"]["url"])
        self.assertIsNone(run_json["sync"]["token_env"])
        self.assertEqual(run_json["sync"]["enqueued"], 0)
        self.assertIsNone(run_json["sync"]["flush"])

        # 没有 enqueue，也没有 flush。
        self.assertEqual(len(self.transport.posts), 0)
        self.assertEqual(len(FLUSH_CALLS), 0)

        # 结果里也带同一份结论。
        self.assertFalse(result["sync"]["enabled"])

    def test_failure_path_also_flushes_once(self):
        """run 失败（门禁拦下）时收尾也要 flush 一次。"""
        self.transport = _StubTransport()
        self.fix_mode = "none"
        self._install_flow()

        with self.assertRaises(PlatformError):
            self.run_workflow(
                sync_url="http://127.0.0.1:61900",
                sync_token_env=TOKEN_ENV,
            )

        run_id = self.only_run_id()
        self.assertEqual(len(FLUSH_CALLS), 1, "失败路径也要 flush 一次")

        run_json = self.run_json(run_id)
        self.assertTrue(run_json["sync"]["enabled"])
        # 三个成功的阶段各两条：n_verify 被门禁拦下，不记。
        self.assertEqual(run_json["sync"]["enqueued"], 6)
        self.assertEqual(run_json["sync"]["flush"]["ack"], 6)
        self.assertEqual(len(self.transport.posts), 6)

    def test_half_configured_is_not_enabled(self):
        """只给一半参数不启用 outbox，且写明原因。"""
        self.transport = _StubTransport()
        self._install_flow()
        result = self.run_workflow(sync_url="http://127.0.0.1:61900")

        run_json = self.run_json(result["run_id"])
        self.assertFalse(run_json["sync"]["enabled"])
        self.assertIn("sync_token_env", run_json["sync"]["reason"])

    def test_token_env_without_value_is_not_enabled(self):
        """令牌环境变量没取值时不启用 outbox，且写明原因（不静默）。"""
        self.transport = _StubTransport()
        os.environ.pop(TOKEN_ENV, None)
        self._install_flow()
        result = self.run_workflow(
            sync_url="http://127.0.0.1:61900",
            sync_token_env=TOKEN_ENV,
        )

        run_json = self.run_json(result["run_id"])
        self.assertFalse(run_json["sync"]["enabled"])
        self.assertIn(TOKEN_ENV, run_json["sync"]["reason"])
        self.assertNotIn(FAKE_TOKEN, json.dumps(run_json, ensure_ascii=False))


# --------------------------------------------------------------------------
# 6. outbox 的连续超时上限（构造函数默认值）
# --------------------------------------------------------------------------
class TestTimeoutLimit(GateOutboxTestBase):
    def test_outbox_has_timeout_limit(self):
        store = EventStore(self.data)
        try:
            box = outbox_mod.Outbox(store, base_url="http://127.0.0.1:1",
                                    token=FAKE_TOKEN)
            self.assertEqual(box.max_timeout_attempts, 3)
        finally:
            store.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
