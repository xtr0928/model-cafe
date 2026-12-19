#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平台助手的只读工具验收测试（M6 契约第 3 节）。

运行：python3 tests/test_m6_queries.py

覆盖任务书验收栏要求的全部条目：12 个方法的返回形状与 trust／source、
上限超了抛错、不存在的 id 抛错、事件游标翻页与 types 过滤、门禁结论三种取值、
产物摘录的截断与"不是文本"、待批列表不含 params 的值、explain_error 对事件与
attempt 两种输入的矩阵分类、只读（调用前后事件数与表不变）、脱敏。

外加：MCP stdio 服务器起一次进程走 initialize → tools/list → tools/call。

所有产物都落在临时目录，不往工作区里写运行产物。
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from assistant.queries import QueryTools  # noqa: E402
from control.approvals import ApprovalStore  # noqa: E402
from control.commands import CommandStore  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner.artifacts import ArtifactStore  # noqa: E402
from runner.state import StateStore  # noqa: E402

PLATFORM_ACTOR = {"type": "platform", "id": "cafe"}
HUMAN = {"type": "human", "id": "xu"}
REVISION = "sha256:" + "b" * 64

#: 12 个工具名（MCP 服务器暴露的就是这些）。
TOOL_NAMES = (
    "list_agents",
    "get_agent",
    "get_agent_events",
    "list_runs",
    "get_run",
    "get_stage",
    "get_artifact_metadata",
    "read_artifact_excerpt",
    "list_pending_approvals",
    "get_command",
    "doctor_flow",
    "explain_error",
)

#: source 的合法取值。
SOURCES = ("events", "state", "artifacts", "commands", "approvals", "flow")

# 文本产物：比默认摘录长度（4096 字节）大，好测截断。
TEXT_BODY = "第一行\n第二行\n第三行\n" * 200
BINARY_BODY = bytes(range(256)) * 4


class Fixture(object):
    """一个不跑 harness 的平台数据目录。

    三条命令用来说明门禁结论的三种取值：
    stg_1 门禁通过、stg_2 门禁拦下、stg_3 没有门禁事件、stg_4 先过后拦。
    """

    def __init__(self, tmp):
        self.tmp = tmp
        self.data = os.path.join(tmp, "data")
        self.store = EventStore(self.data)
        self.state = StateStore(self.store)
        self.artifacts = ArtifactStore(self.data)
        self.commands = CommandStore(self.store)
        self.approvals = ApprovalStore(self.store)

        self._build_runs()
        self._build_events()
        self._build_artifacts()
        self._build_command()

    # ---------- 搭数据 ----------

    def _build_runs(self):
        self.state.create_run(
            run_id="run_1",
            workflow_id="wf",
            workflow_hash="sha256:" + "a" * 64,
            project=self.tmp,
            data_dir=self.data,
        )
        self.state.transition_run("run_1", "initialized")
        self.state.transition_run("run_1", "checked")
        self.state.transition_run("run_1", "bound")
        self.state.transition_run("run_1", "running")
        for stage_id, node_id in (
            ("stg_1", "n_plan"),
            ("stg_2", "n_review"),
            ("stg_3", "n_fix"),
            ("stg_4", "n_verify"),
        ):
            self.state.create_stage(
                stage_id=stage_id,
                run_id="run_1",
                node_id=node_id,
                role="reviewer",
                mode="readonly",
                worktree=0,
            )
        self.state.create_attempt(
            attempt_id="att_1", stage_id="stg_1", agent_id="agent_1"
        )
        self.state.create_attempt(
            attempt_id="att_2", stage_id="stg_2", agent_id="agent_2"
        )

    def _build_events(self):
        self.store.append(
            "stage.dispatched",
            run_id="run_1",
            stage_id="stg_1",
            attempt_id="att_1",
            agent_id="agent_1",
            actor=PLATFORM_ACTOR,
            payload={
                "node_id": "n_plan",
                "role": "reviewer",
                "mode": "readonly",
                "harness": "kimi",
                "provider": "moonshot",
                "model": "kimi-k2",
            },
        )
        self.store.append(
            "stage.dispatched",
            run_id="run_1",
            stage_id="stg_2",
            attempt_id="att_2",
            agent_id="agent_2",
            actor=PLATFORM_ACTOR,
            payload={
                "node_id": "n_review",
                "role": "reviewer",
                "mode": "readonly",
                "harness": "claude",
                "provider": "anthropic",
                "model": "claude-opus",
            },
        )
        self.state.transition_attempt("att_1", "starting")
        self.state.transition_attempt("att_1", "active")
        self.state.transition_attempt("att_2", "starting")

        # 门禁结论：三种取值各来一份。
        self.store.append(
            "mustfix.gate.passed",
            run_id="run_1",
            stage_id="stg_1",
            attempt_id="att_1",
            actor=PLATFORM_ACTOR,
            payload={"ok": True, "reason": "都闭环了"},
        )
        self.store.append(
            "mustfix.gate.blocked",
            run_id="run_1",
            stage_id="stg_2",
            attempt_id="att_2",
            actor=PLATFORM_ACTOR,
            payload={"ok": False, "reason": "有一条没闭环"},
        )
        # stg_3 故意没有门禁事件。
        self.store.append(
            "mustfix.gate.passed",
            run_id="run_1",
            stage_id="stg_4",
            actor=PLATFORM_ACTOR,
            payload={"ok": True},
        )
        self.store.append(
            "mustfix.gate.blocked",
            run_id="run_1",
            stage_id="stg_4",
            actor=PLATFORM_ACTOR,
            payload={"ok": False, "reason": "后一条拦下"},
        )

        # 只读三层：快照、比对、模式锁、违规。
        for _ in range(2):
            self.store.append(
                "readonly.snapshot.taken",
                run_id="run_1",
                stage_id="stg_1",
                attempt_id="att_1",
                actor=PLATFORM_ACTOR,
                payload={"level": "audit-readonly", "mode": "readonly"},
            )
        self.store.append(
            "readonly.snapshot.compared",
            run_id="run_1",
            stage_id="stg_1",
            attempt_id="att_1",
            actor=PLATFORM_ACTOR,
            payload={"level": "audit-readonly", "changed": []},
        )
        self.store.append(
            "readonly.mode_lock",
            run_id="run_1",
            stage_id="stg_1",
            attempt_id="att_1",
            actor=PLATFORM_ACTOR,
            payload={
                "mode": "readonly",
                "enabled": False,
                "supported": True,
                "reason": "模式锁没锁上",
            },
        )
        self.store.append(
            "readonly.violation",
            run_id="run_1",
            stage_id="stg_1",
            attempt_id="att_1",
            actor=PLATFORM_ACTOR,
            payload={"changed": ["a.txt"], "added": [], "removed": []},
        )

        # 失败：一条矩阵里的类别，一条映射不到的类别。
        self.failure_event = self.store.append(
            "failure.classified",
            run_id="run_1",
            stage_id="stg_1",
            attempt_id="att_1",
            actor=PLATFORM_ACTOR,
            payload={
                "category": "turn_timeout",
                "action": "cancel_retry",
                "retryable": True,
                "terminal": None,
                "max_retries": 1,
                "unknown": False,
                "reason": "一轮超时了",
            },
        )
        self.unknown_event = self.store.append(
            "failure.classified",
            run_id="run_1",
            stage_id="stg_2",
            attempt_id="att_2",
            actor=PLATFORM_ACTOR,
            payload={
                "category": "not_a_real_category",
                "action": "stop",
                "retryable": False,
                "terminal": "failed",
                "unknown": True,
                "reason": "归不了类",
            },
        )

        # 脱敏样本：敏感键与密钥样式的串。
        self.store.append(
            "stage.result.written",
            run_id="run_1",
            stage_id="stg_1",
            attempt_id="att_1",
            actor=PLATFORM_ACTOR,
            payload={
                "api_key": "sk-abcdefgh12345678",
                "note": "Bearer abcdefghijklmnop",
                "plain": "没事的字段",
            },
        )

    def _build_artifacts(self):
        area = self.artifacts.stage_area("att_1")
        with open(os.path.join(area, "review.txt"), "w", encoding="utf-8") as handle:
            handle.write(TEXT_BODY)
        with open(os.path.join(area, "blob.bin"), "wb") as handle:
            handle.write(BINARY_BODY)
        collected = self.artifacts.collect(
            attempt_id="att_1",
            stage_id="stg_1",
            declared_outputs=[
                {
                    "name": "review",
                    "kind": "text",
                    "path": "review.txt",
                    "schema": None,
                    "required": True,
                },
                {
                    "name": "blob",
                    "kind": "file",
                    "path": "blob.bin",
                    "schema": None,
                    "required": True,
                },
            ],
            upstream=(),
            schema_root=self.tmp,
        )
        self.text_artifact = collected[0]
        self.binary_artifact = collected[1]

    def _build_command(self):
        request = {
            "command_id": "cmd_0123456789ABCDEFGHJKMNPQ",
            "type": "run.start",
            "target": {"kind": "workflow", "id": "review-then-fix"},
            "params": {"flow_pkg": "/tmp/secret-flow-pkg", "project": "/tmp/proj"},
            "expected_revision": REVISION,
            "requester": HUMAN,
            "dry_run": False,
            "reason": "跑一次评审",
        }
        outcome = self.commands.propose(request)
        assert outcome.get("ok"), outcome
        self.command = outcome["command"]
        self.approval = self.approvals.request(self.command)["approval"]

    # ---------- 小工具 ----------

    def close(self):
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def event_count(self):
        return len(self.store.read())

    def table_counts(self):
        counts = {}
        for table in (
            "events",
            "runs",
            "stages",
            "attempts",
            "commands",
            "approvals",
        ):
            with self.store.transaction() as tx:
                row = tx.execute("SELECT COUNT(*) AS n FROM %s" % table).fetchone()
            counts[table] = int(row["n"])
        return counts


class QueryToolsCase(unittest.TestCase):
    """12 个只读工具的行为。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m6-queries-")
        self.fx = Fixture(self.tmp)
        self.q = QueryTools(self.fx.store, self.fx.data)

    def tearDown(self):
        self.fx.close()

    def assert_precondition(self, func, *args, **kwargs):
        with self.assertRaises(PlatformError) as caught:
            func(*args, **kwargs)
        self.assertEqual(caught.exception.category, ErrorCategory.PRECONDITION_FAILED)
        return caught.exception

    # ---------- 形状与 trust／source ----------

    def test_every_return_has_trust_and_source(self):
        calls = (
            ("list_agents", (), {}),
            ("get_agent", ("agent_1",), {}),
            ("get_agent_events", ("agent_1",), {}),
            ("list_runs", (), {}),
            ("get_run", ("run_1",), {}),
            ("get_stage", ("stg_1",), {}),
            ("get_artifact_metadata", (self.fx.text_artifact.artifact_id,), {}),
            (
                "read_artifact_excerpt",
                (self.fx.text_artifact.artifact_id,),
                {},
            ),
            ("list_pending_approvals", (), {}),
            ("get_command", (self.fx.command["command_id"],), {}),
            (
                "doctor_flow",
                (os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix"),),
                {},
            ),
            ("explain_error", (self.fx.failure_event.event_id,), {}),
        )
        for name, args, kwargs in calls:
            out = getattr(self.q, name)(*args, **kwargs)
            self.assertEqual(out.get("trust"), "data", name)
            self.assertIn(out.get("source"), SOURCES, name)

    # ---------- list_agents ----------

    def test_list_agents_shape(self):
        out = self.q.list_agents()
        self.assertEqual(out["count"], len(out["agents"]))
        self.assertEqual(out["count"], 2)
        agent = out["agents"][0]
        self.assertEqual(
            sorted(agent.keys()),
            sorted(
                [
                    "agent_id",
                    "attempt_id",
                    "stage_id",
                    "run_id",
                    "harness",
                    "provider",
                    "model",
                    "state",
                ]
            ),
        )
        self.assertEqual(agent["agent_id"], "agent_1")
        self.assertEqual(agent["attempt_id"], "att_1")
        self.assertEqual(agent["stage_id"], "stg_1")
        self.assertEqual(agent["run_id"], "run_1")
        self.assertEqual(agent["harness"], "kimi")
        self.assertEqual(agent["provider"], "moonshot")
        self.assertEqual(agent["model"], "kimi-k2")
        self.assertEqual(agent["state"], "active")

    def test_list_agents_filters(self):
        self.assertEqual(self.q.list_agents(filter={"run_id": "run_1"})["count"], 2)
        self.assertEqual(self.q.list_agents(filter={"run_id": "nope"})["count"], 0)
        self.assertEqual(self.q.list_agents(filter={"stage_id": "stg_2"})["count"], 1)
        self.assertEqual(self.q.list_agents(filter={"harness": "kimi"})["count"], 1)
        self.assertEqual(self.q.list_agents(filter={"harness": "claude"})["count"], 1)

    def test_list_agents_unknown_filter_key_raises(self):
        self.assert_precondition(self.q.list_agents, filter={"nope": "x"})

    def test_list_agents_limit_over_max_raises(self):
        self.assert_precondition(self.q.list_agents, filter={"limit": 501})
        self.assert_precondition(self.q.list_agents, filter={"limit": -1})
        self.assertEqual(self.q.list_agents(filter={"limit": 1})["count"], 1)

    # ---------- get_agent ----------

    def test_get_agent_shape(self):
        out = self.q.get_agent("agent_1")
        self.assertEqual(out["agent"]["agent_id"], "agent_1")
        self.assertEqual(out["agent"]["harness"], "kimi")
        self.assertTrue(out["recent_events"])
        for event in out["recent_events"]:
            self.assertEqual(
                sorted(event.keys()),
                sorted(
                    [
                        "seq",
                        "event_id",
                        "ts",
                        "type",
                        "run_id",
                        "stage_id",
                        "attempt_id",
                        "payload",
                    ]
                ),
            )

    def test_get_agent_missing_raises(self):
        self.assert_precondition(self.q.get_agent, "agent_nope")

    # ---------- get_agent_events ----------

    def test_get_agent_events_cursor_paging(self):
        first = self.q.get_agent_events("agent_1", limit=2)
        self.assertEqual(first["count"], 2)
        self.assertEqual(first["next_after"], first["events"][-1]["seq"])
        second = self.q.get_agent_events(
            "agent_1", after=first["next_after"], limit=2
        )
        self.assertEqual(second["count"], 2)
        first_seqs = [item["seq"] for item in first["events"]]
        second_seqs = [item["seq"] for item in second["events"]]
        self.assertTrue(all(seq > first["next_after"] for seq in second_seqs))
        self.assertEqual(len(set(first_seqs) & set(second_seqs)), 0)

    def test_get_agent_events_types_filter(self):
        out = self.q.get_agent_events("agent_1", types=["stage.dispatched"])
        self.assertTrue(out["events"])
        for event in out["events"]:
            self.assertEqual(event["type"], "stage.dispatched")
        empty = self.q.get_agent_events("agent_1", types=["no.such.type"])
        self.assertEqual(empty["count"], 0)
        self.assertEqual(empty["next_after"], 0)

    def test_get_agent_events_limit_over_max_raises(self):
        self.assert_precondition(self.q.get_agent_events, "agent_1", 0, 201)

    def test_get_agent_events_missing_agent_raises(self):
        self.assert_precondition(self.q.get_agent_events, "agent_nope")

    # ---------- list_runs / get_run ----------

    def test_list_runs_shape(self):
        out = self.q.list_runs()
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["runs"][0]["run_id"], "run_1")
        self.assertEqual(out["runs"][0]["state"], "running")
        self.assertEqual(self.q.list_runs(filter={"state": "running"})["count"], 1)
        self.assertEqual(self.q.list_runs(filter={"state": "failed"})["count"], 0)

    def test_list_runs_unknown_filter_key_raises(self):
        self.assert_precondition(self.q.list_runs, filter={"nope": "x"})

    def test_list_runs_limit_over_max_raises(self):
        self.assert_precondition(self.q.list_runs, filter={"limit": 501})

    def test_get_run_shape(self):
        out = self.q.get_run("run_1")
        self.assertEqual(out["run"]["run_id"], "run_1")
        self.assertEqual(len(out["stages"]), 4)
        self.assertEqual(len(out["artifacts"]), 2)

    def test_get_run_missing_raises(self):
        self.assert_precondition(self.q.get_run, "run_nope")

    # ---------- get_stage ----------

    def test_get_stage_gate_verdict_three_values(self):
        self.assertEqual(self.q.get_stage("stg_1")["gate_verdict"], "passed")
        self.assertEqual(self.q.get_stage("stg_2")["gate_verdict"], "blocked")
        self.assertEqual(self.q.get_stage("stg_3")["gate_verdict"], "none")
        # 先过后拦：取 seq 更大的那条。
        self.assertEqual(self.q.get_stage("stg_4")["gate_verdict"], "blocked")

    def test_get_stage_shape_and_readonly(self):
        out = self.q.get_stage("stg_1")
        self.assertEqual(out["stage"]["stage_id"], "stg_1")
        self.assertEqual(len(out["attempts"]), 1)
        self.assertEqual(out["attempts"][0]["attempt_id"], "att_1")
        self.assertEqual(len(out["artifacts"]), 2)
        readonly = out["readonly"]
        self.assertEqual(readonly["snapshots"], 2)
        self.assertEqual(readonly["comparisons"], 1)
        self.assertEqual(readonly["violations"], 1)
        self.assertEqual(readonly["mode_lock"]["enabled"], False)
        self.assertEqual(readonly["mode_lock"]["mode"], "readonly")

    def test_get_stage_missing_raises(self):
        self.assert_precondition(self.q.get_stage, "stg_nope")

    # ---------- 产物 ----------

    def test_get_artifact_metadata_shape(self):
        out = self.q.get_artifact_metadata(self.fx.text_artifact.artifact_id)
        artifact = out["artifact"]
        self.assertEqual(artifact["artifact_id"], self.fx.text_artifact.artifact_id)
        self.assertEqual(artifact["name"], "review")
        self.assertTrue(artifact["path"].startswith("artifacts/"))

    def test_get_artifact_metadata_missing_raises(self):
        self.assert_precondition(self.q.get_artifact_metadata, "art_nope")

    def test_read_artifact_excerpt_truncated(self):
        total = len(TEXT_BODY.encode("utf-8"))
        out = self.q.read_artifact_excerpt(self.fx.text_artifact.artifact_id)
        self.assertEqual(
            sorted(out.keys()),
            sorted(
                [
                    "artifact_id",
                    "name",
                    "kind",
                    "total_bytes",
                    "start",
                    "excerpt",
                    "truncated",
                    "trust",
                    "source",
                ]
            ),
        )
        self.assertEqual(out["total_bytes"], total)
        self.assertEqual(out["start"], 0)
        self.assertTrue(out["truncated"])
        self.assertEqual(out["excerpt"], TEXT_BODY.encode("utf-8")[:4096].decode("utf-8"))

        tail = self.q.read_artifact_excerpt(
            self.fx.text_artifact.artifact_id, start=total - 10, length=100
        )
        self.assertFalse(tail["truncated"])
        self.assertEqual(len(tail["excerpt"].encode("utf-8")), 10)
        self.assertTrue(TEXT_BODY.endswith(tail["excerpt"]))

    def test_read_artifact_excerpt_not_text(self):
        out = self.q.read_artifact_excerpt(self.fx.binary_artifact.artifact_id)
        self.assertIn("不是文本", out["excerpt"])
        self.assertEqual(out["kind"], "file")
        self.assertEqual(out["total_bytes"], len(BINARY_BODY))

    def test_read_artifact_excerpt_never_reads_workspace(self):
        workspace = os.path.join(self.tmp, "workspace")
        os.makedirs(workspace, exist_ok=True)
        with open(os.path.join(workspace, "review.txt"), "w", encoding="utf-8") as handle:
            handle.write("工作区里的内容，不许被读到")
        out = self.q.read_artifact_excerpt(self.fx.text_artifact.artifact_id)
        self.assertNotIn("工作区里的内容", out["excerpt"])
        self.assertIn("第一行", out["excerpt"])

    def test_read_artifact_excerpt_limits_raise(self):
        self.assert_precondition(
            self.q.read_artifact_excerpt,
            self.fx.text_artifact.artifact_id,
            0,
            16385,
        )
        self.assert_precondition(
            self.q.read_artifact_excerpt,
            self.fx.text_artifact.artifact_id,
            10 ** 9,
            10,
        )

    def test_read_artifact_excerpt_missing_raises(self):
        self.assert_precondition(self.q.read_artifact_excerpt, "art_nope")

    # ---------- 审批与命令 ----------

    def test_list_pending_approvals_shape_without_params(self):
        out = self.q.list_pending_approvals()
        self.assertEqual(out["count"], 1)
        item = out["approvals"][0]
        self.assertEqual(
            sorted(item.keys()),
            sorted(
                [
                    "approval_id",
                    "command_id",
                    "type",
                    "risk",
                    "target",
                    "expires_at",
                ]
            ),
        )
        self.assertEqual(item["approval_id"], self.fx.approval["approval_id"])
        self.assertEqual(item["command_id"], self.fx.command["command_id"])
        self.assertEqual(item["type"], "run.start")
        self.assertEqual(item["risk"], "L2")
        self.assertEqual(item["target"], {"kind": "workflow", "id": "review-then-fix"})
        self.assertTrue(item["expires_at"])
        # params 的值不许出现。
        blob = json.dumps(out, ensure_ascii=False)
        self.assertNotIn("/tmp/secret-flow-pkg", blob)
        self.assertNotIn("/tmp/proj", blob)
        self.assertNotIn("params", blob)

    def test_get_command_shape_and_history(self):
        out = self.q.get_command(self.fx.command["command_id"])
        command = out["command"]
        self.assertEqual(command["command_id"], self.fx.command["command_id"])
        self.assertEqual(command["state"], "proposed")
        self.assertTrue(out["history"])
        first = out["history"][0]
        self.assertEqual(
            sorted(first.keys()), sorted(["seq", "type", "to_state", "reason"])
        )
        seqs = [item["seq"] for item in out["history"]]
        self.assertEqual(seqs, sorted(seqs))

    def test_get_command_missing_raises(self):
        self.assert_precondition(self.q.get_command, "cmd_nope")

    # ---------- doctor_flow ----------

    def test_doctor_flow_shape(self):
        pkg = os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix")
        out = self.q.doctor_flow(pkg)
        self.assertEqual(out["flow_ref"], pkg)
        self.assertIsInstance(out["findings"], list)
        self.assertIsInstance(out["preflight"], dict)
        self.assertIn("ok", out["preflight"])
        self.assertIn("checks", out["preflight"])
        self.assertIsInstance(out["ok"], bool)
        errors = [item for item in out["findings"] if item["level"] == "ERROR"]
        self.assertEqual(errors, [])

    def test_doctor_flow_missing_pkg_raises(self):
        self.assert_precondition(self.q.doctor_flow, os.path.join(self.tmp, "nope"))

    # ---------- explain_error ----------

    def test_explain_error_by_event(self):
        out = self.q.explain_error(self.fx.failure_event.event_id)
        self.assertEqual(out["kind"], "event")
        self.assertEqual(out["category"], "turn_timeout")
        self.assertEqual(out["action"], "cancel_retry")
        self.assertTrue(out["retryable"])
        self.assertIsNone(out["terminal"])
        self.assertFalse(out["unknown"])
        self.assertEqual(out["reason"], "一轮超时了")
        self.assertEqual(out["event_id"], self.fx.failure_event.event_id)
        self.assertEqual(out["attempt_id"], "att_1")
        self.assertEqual(out["stage_id"], "stg_1")
        self.assertEqual(out["run_id"], "run_1")
        self.assertTrue(out["suggestion"])

    def test_explain_error_by_attempt(self):
        out = self.q.explain_error("att_1")
        self.assertEqual(out["kind"], "attempt")
        self.assertEqual(out["category"], "turn_timeout")
        self.assertEqual(out["action"], "cancel_retry")
        self.assertTrue(out["retryable"])
        self.assertEqual(out["event_id"], self.fx.failure_event.event_id)

    def test_explain_error_unknown_category_is_unknown(self):
        out = self.q.explain_error(self.fx.unknown_event.event_id)
        self.assertEqual(out["category"], "unknown")
        self.assertTrue(out["unknown"])
        self.assertEqual(out["action"], "stop")
        self.assertEqual(out["terminal"], "failed")
        self.assertFalse(out["retryable"])

    def test_explain_error_missing_raises(self):
        self.assert_precondition(self.q.explain_error, "evt_nope")

    # ---------- 只读 ----------

    def test_all_tools_are_read_only(self):
        before_events = self.fx.event_count()
        before_tables = self.fx.table_counts()
        self.q.list_agents()
        self.q.get_agent("agent_1")
        self.q.get_agent_events("agent_1")
        self.q.list_runs()
        self.q.get_run("run_1")
        self.q.get_stage("stg_1")
        self.q.get_artifact_metadata(self.fx.text_artifact.artifact_id)
        self.q.read_artifact_excerpt(self.fx.text_artifact.artifact_id)
        self.q.list_pending_approvals()
        self.q.get_command(self.fx.command["command_id"])
        self.q.doctor_flow(
            os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix")
        )
        self.q.explain_error(self.fx.failure_event.event_id)
        self.assertEqual(self.fx.event_count(), before_events)
        self.assertEqual(self.fx.table_counts(), before_tables)

    def test_read_only_when_a_tool_raises(self):
        before_events = self.fx.event_count()
        before_tables = self.fx.table_counts()
        self.assert_precondition(self.q.get_run, "run_nope")
        self.assert_precondition(self.q.get_agent_events, "agent_nope", 0, 999)
        self.assertEqual(self.fx.event_count(), before_events)
        self.assertEqual(self.fx.table_counts(), before_tables)

    # ---------- 脱敏 ----------

    def test_results_are_redacted(self):
        out = self.q.get_agent_events("agent_1", types=["stage.result.written"])
        self.assertEqual(out["count"], 1)
        payload = out["events"][0]["payload"]
        self.assertEqual(payload["api_key"], "***")
        self.assertIn("***", payload["note"])
        self.assertNotIn("sk-abcdefgh12345678", json.dumps(payload, ensure_ascii=False))
        self.assertEqual(payload["plain"], "没事的字段")


class EmptyPlatformCase(unittest.TestCase):
    """只有事件、还没有任何投影表的数据目录：查询不许建表，也不许落事件。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m6-empty-")
        self.data = os.path.join(self.tmp, "data")
        self.store = EventStore(self.data)
        self.store.append(
            "stage.dispatched",
            run_id="run_x",
            stage_id="stg_x",
            attempt_id="att_x",
            agent_id="agent_x",
            actor=PLATFORM_ACTOR,
            payload={
                "node_id": "n_x",
                "role": "reviewer",
                "mode": "readonly",
                "harness": "kimi",
                "provider": "moonshot",
                "model": "kimi-k2",
            },
        )
        self.q = QueryTools(self.store, self.data)

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def tables(self):
        with self.store.transaction() as tx:
            rows = tx.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
            ).fetchall()
        return sorted(row["name"] for row in rows)

    def test_queries_do_not_create_tables_or_events(self):
        before_tables = self.tables()
        before_events = len(self.store.read())

        self.assertEqual(self.q.list_agents()["count"], 1)
        self.assertEqual(self.q.list_runs()["count"], 0)
        self.assertEqual(self.q.list_pending_approvals()["count"], 0)
        for call, args in (
            (self.q.get_run, ("run_x",)),
            (self.q.get_stage, ("stg_x",)),
            (self.q.get_command, ("cmd_x",)),
        ):
            with self.assertRaises(PlatformError) as caught:
                call(*args)
            self.assertEqual(caught.exception.category, ErrorCategory.PRECONDITION_FAILED)

        self.assertEqual(self.tables(), before_tables)
        self.assertEqual(len(self.store.read()), before_events)


class McpServerCase(unittest.TestCase):
    """MCP stdio 服务器：initialize → tools/list → tools/call。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m6-server-")
        self.fx = Fixture(self.tmp)
        self.proc = None

    def tearDown(self):
        if self.proc is not None:
            try:
                self.proc.stdin.close()
            except Exception:
                pass
            try:
                self.proc.stdout.close()
            except Exception:
                pass
            try:
                self.proc.terminate()
                self.proc.wait(timeout=10)
            except Exception:
                pass
        self.fx.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def start(self):
        self.proc = subprocess.Popen(
            [
                sys.executable,
                os.path.join(ROOT, "platform", "mcp", "assistant_server.py"),
                "--data-dir",
                self.fx.data,
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )

    def call(self, msg):
        self.proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        self.assertTrue(line, "服务器没有回应")
        return json.loads(line)

    def test_server_protocol_roundtrip(self):
        self.start()

        init = self.call(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2025-06-18", "capabilities": {}},
            }
        )
        self.assertIn("result", init)
        self.assertEqual(init["result"]["serverInfo"]["name"], "cafe-assistant")

        listed = self.call({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        tools = listed["result"]["tools"]
        self.assertEqual(len(tools), 12)
        self.assertEqual(
            sorted(tool["name"] for tool in tools), sorted(TOOL_NAMES)
        )
        for tool in tools:
            self.assertIn("description", tool)
            self.assertEqual(tool["inputSchema"]["type"], "object")

        called = self.call(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "list_agents", "arguments": {}},
            }
        )
        payload = called["result"]["structuredContent"]
        self.assertEqual(payload["trust"], "data")
        self.assertEqual(payload["count"], 2)

        missing = self.call(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "get_run", "arguments": {"run_id": "run_nope"}},
            }
        )
        self.assertTrue(missing["result"].get("isError"))
        structured = missing["result"]["structuredContent"]
        self.assertEqual(structured["trust"], "data")
        self.assertEqual(structured["error"]["category"], "precondition_failed")
        self.assertTrue(structured["error"]["message"])

        # 服务器还活着：再问一次。
        alive = self.call(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "list_runs", "arguments": {}},
            }
        )
        self.assertEqual(alive["result"]["structuredContent"]["count"], 1)

    def test_server_rejects_unknown_tool_and_bad_args(self):
        self.start()
        self.call(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2025-06-18"},
            }
        )
        unknown = self.call(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "no_such_tool", "arguments": {}},
            }
        )
        self.assertIn("error", unknown)
        bad_args = self.call(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "get_run", "arguments": {"nope": "x"}},
            }
        )
        self.assertIn("error", bad_args)

    def test_server_requires_data_dir(self):
        env = dict(os.environ)
        env.pop("CAFE_DATA_DIR", None)
        proc = subprocess.Popen(
            [sys.executable, os.path.join(ROOT, "platform", "mcp", "assistant_server.py")],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            text=True,
        )
        _, stderr = proc.communicate(timeout=30)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("CAFE_DATA_DIR", stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
