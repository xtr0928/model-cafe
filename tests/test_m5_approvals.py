#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""审批与 revision 验收测试（M5 契约第 5、6、9、13.3、13.8 节）。

运行：python3 tests/test_m5_approvals.py

所有产物都落在临时目录，不往工作区里写运行产物。
"""

import json
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

import flowpkg  # noqa: E402
from control.approvals import ApprovalStore  # noqa: E402
from control.commands import CommandStore  # noqa: E402
from control.revision import RevisionReader, _fingerprint  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner.artifacts import ArtifactStore  # noqa: E402
from runner.state import StateStore  # noqa: E402

REVISION = "sha256:" + "b" * 64
PLATFORM_ACTOR = {"type": "platform", "id": "cafe"}
HUMAN = {"type": "human", "id": "alice"}
ASSISTANT = {"type": "assistant", "id": "assistant:helper"}


def make_request(**overrides):
    """一份合法的 L2（run.start）请求。"""
    request = {
        "command_id": "cmd_0123456789ABCDEFGHJKMNPQ",
        "type": "run.start",
        "target": {"kind": "workflow", "id": "review-then-fix"},
        "params": {"flow_pkg": "/tmp/pkg", "project": "/tmp/proj"},
        "expected_revision": REVISION,
        "requester": {"type": "cli", "id": "xu"},
        "dry_run": False,
        "reason": "跑一次评审",
    }
    request.update(overrides)
    return request


class Fixture(object):
    """一个不跑 harness 的 run：一个 stage、一个 attempt、一个产物、一条门禁事件。"""

    def __init__(self, tmp):
        self.tmp = tmp
        self.data = os.path.join(tmp, "data")
        self.store = EventStore(self.data)
        self.state = StateStore(self.store)
        self.artifacts = ArtifactStore(self.data)
        self.binding = os.path.join(tmp, "platform.toml")
        with open(self.binding, "w", encoding="utf-8") as handle:
            handle.write('[roles.reviewer]\nharness = "kimi"\n')

        self.state.create_run(
            run_id="run_1",
            workflow_id="wf",
            workflow_hash="sha256:" + "a" * 64,
            project=tmp,
            data_dir=self.data,
        )
        self.state.transition_run("run_1", "initialized")
        self.state.create_stage(
            stage_id="stg_1",
            run_id="run_1",
            node_id="n_review",
            role="reviewer",
            mode="readonly",
            worktree=0,
        )
        self.state.create_attempt(
            attempt_id="att_1", stage_id="stg_1", agent_id="agent_1"
        )

        self.store.append(
            "binding.loaded",
            run_id="run_1",
            actor=PLATFORM_ACTOR,
            payload={"binding": self.binding, "binding_roles": {}},
        )
        self.store.append(
            "mustfix.gate.passed",
            run_id="run_1",
            stage_id="stg_1",
            actor=PLATFORM_ACTOR,
            payload={"ok": True},
        )

        area = self.artifacts.stage_area("att_1")
        with open(os.path.join(area, "review.json"), "w", encoding="utf-8") as handle:
            handle.write('{"items": []}')
        self.collected = self.artifacts.collect(
            attempt_id="att_1",
            stage_id="stg_1",
            declared_outputs=[
                {
                    "name": "review",
                    "kind": "json",
                    "path": "review.json",
                    "schema": None,
                    "required": True,
                }
            ],
            upstream=(),
            schema_root=tmp,
        )

        self.revision = RevisionReader(self.store, self.data)
        self.commands = CommandStore(self.store)
        self.approvals = ApprovalStore(self.store)

    def close(self):
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---------- 小工具 ----------

    def event_types(self):
        return [event.type for event in self.store.read()]

    def events_of(self, event_type):
        return [event for event in self.store.read() if event.type == event_type]

    def artifact_meta_path(self, artifact):
        return os.path.join(self.data, "artifacts", artifact.artifact_id, "artifact.json")


class RevisionCase(unittest.TestCase):
    """revision 是对目标当前状态取的指纹（契约第 6 节与 13.3 节）。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-revision-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    # ---------- 稳定性 ----------

    def test_same_state_gives_same_revision(self):
        first = self.fx.revision.run_revision("run_1")
        second = self.fx.revision.run_revision("run_1")
        self.assertEqual(first, second)
        self.assertTrue(first.startswith("sha256:"))
        self.assertEqual(len(first), len("sha256:") + 64)

    def test_fingerprint_ignores_key_order(self):
        self.assertEqual(
            _fingerprint({"a": 1, "b": {"x": 1, "y": 2}}),
            _fingerprint({"b": {"y": 2, "x": 1}, "a": 1}),
        )

    def test_revision_is_read_only(self):
        before = len(self.fx.event_types())
        self.fx.revision.run_revision("run_1")
        self.fx.revision.stage_revision("stg_1")
        self.fx.revision.binding_revision(self.fx.binding)
        self.assertEqual(len(self.fx.event_types()), before)

    def test_stage_revision_differs_from_run_revision(self):
        self.assertNotEqual(
            self.fx.revision.stage_revision("stg_1"),
            self.fx.revision.run_revision("run_1"),
        )

    # ---------- 每一种变化都要让指纹变 ----------

    def test_artifact_sha256_change_changes_revision(self):
        before = self.fx.revision.run_revision("run_1")
        artifact = self.fx.collected[0]
        meta_path = self.fx.artifact_meta_path(artifact)
        with open(meta_path, "r", encoding="utf-8") as handle:
            meta = json.load(handle)
        meta["sha256"] = "f" * 64
        with open(meta_path, "w", encoding="utf-8") as handle:
            json.dump(meta, handle, ensure_ascii=False, sort_keys=True)
        self.assertNotEqual(self.fx.revision.run_revision("run_1"), before)

    def test_new_artifact_changes_revision(self):
        before = self.fx.revision.run_revision("run_1")
        new_dir = os.path.join(self.fx.data, "artifacts", "art_NEW")
        os.makedirs(new_dir, exist_ok=True)
        meta = {
            "artifact_id": "art_NEW",
            "stage_id": "stg_1",
            "attempt_id": "att_1",
            "name": "extra.json",
            "kind": "json",
            "path": "artifacts/art_NEW/extra.json",
            "sha256": "0" * 64,
            "bytes": 2,
            "upstream": [],
        }
        with open(os.path.join(new_dir, "artifact.json"), "w", encoding="utf-8") as handle:
            json.dump(meta, handle, ensure_ascii=False, sort_keys=True)
        self.assertNotEqual(self.fx.revision.run_revision("run_1"), before)

    def test_deleted_artifact_changes_revision(self):
        before = self.fx.revision.run_revision("run_1")
        artifact = self.fx.collected[0]
        shutil.rmtree(os.path.join(self.fx.data, "artifacts", artifact.artifact_id))
        self.assertNotEqual(self.fx.revision.run_revision("run_1"), before)

    def test_new_attempt_changes_revision(self):
        before = self.fx.revision.run_revision("run_1")
        # 同一个 stage 不许并存两个活动 Attempt：先把上一个收尾。
        self.fx.state.transition_attempt("att_1", "starting")
        self.fx.state.transition_attempt("att_1", "ended", end_reason="completed")
        self.fx.state.create_attempt(
            attempt_id="att_2", stage_id="stg_1", agent_id="agent_2"
        )
        self.assertNotEqual(self.fx.revision.run_revision("run_1"), before)

    def test_gate_verdict_change_changes_revision(self):
        before = self.fx.revision.run_revision("run_1")
        self.fx.store.append(
            "mustfix.gate.blocked",
            run_id="run_1",
            stage_id="stg_1",
            actor=PLATFORM_ACTOR,
            payload={"open": ["MF-1"], "unanswered": []},
        )
        self.assertNotEqual(self.fx.revision.run_revision("run_1"), before)

    def test_run_state_change_changes_revision(self):
        before = self.fx.revision.run_revision("run_1")
        self.fx.state.transition_run("run_1", "checked")
        self.assertNotEqual(self.fx.revision.run_revision("run_1"), before)

    def test_binding_file_change_changes_revision(self):
        before = self.fx.revision.run_revision("run_1")
        with open(self.fx.binding, "a", encoding="utf-8") as handle:
            handle.write("\n# 改了一行\n")
        self.assertNotEqual(self.fx.revision.run_revision("run_1"), before)

    def test_workflow_package_change_changes_workflow_revision(self):
        pkg = os.path.join(self.tmp, "pkg")
        shutil.copytree(
            os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix"), pkg
        )
        before = self.fx.revision.workflow_revision(pkg, self.fx.binding)
        # workflow_hash 是规范化后的 flow.json 的哈希：得改内容，不能只加空白。
        flow_path = os.path.join(pkg, "flow.json")
        with open(flow_path, "r", encoding="utf-8") as handle:
            flow = json.load(handle)
        flow["identity"]["name"] = str(flow["identity"].get("name", "")) + "（改了）"
        with open(flow_path, "w", encoding="utf-8") as handle:
            json.dump(flow, handle, ensure_ascii=False, sort_keys=True, indent=2)
        flowpkg.write_manifest(pkg)
        self.assertNotEqual(
            self.fx.revision.workflow_revision(pkg, self.fx.binding), before
        )

    # ---------- 边界 ----------

    def test_missing_run_raises(self):
        with self.assertRaises(PlatformError) as ctx:
            self.fx.revision.run_revision("run_nope")
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    def test_missing_stage_raises(self):
        with self.assertRaises(PlatformError) as ctx:
            self.fx.revision.stage_revision("stg_nope")
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    def test_missing_binding_file_raises(self):
        with self.assertRaises(PlatformError) as ctx:
            self.fx.revision.binding_revision(os.path.join(self.tmp, "nope.toml"))
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    def test_binding_sha256_unknown_and_missing_are_different(self):
        self.fx.state.create_run(
            run_id="run_2",
            workflow_id="wf2",
            workflow_hash="sha256:" + "c" * 64,
            project=self.tmp,
            data_dir=self.fx.data,
        )
        unknown = self.fx.revision.run_revision("run_2")
        self.fx.store.append(
            "binding.loaded",
            run_id="run_2",
            actor=PLATFORM_ACTOR,
            payload={"binding": os.path.join(self.tmp, "gone.toml")},
        )
        missing = self.fx.revision.run_revision("run_2")
        self.assertNotEqual(unknown, missing)
        self.assertNotEqual(missing, self.fx.revision.run_revision("run_1"))

    def test_binding_loaded_source_path_key_is_understood(self):
        # M3 工头落的那条 binding.loaded 事件用的是 source_path（已验收模块，
        # 不许改）；契约 13.3 与抽查脚本用的是 binding。两个都要认。
        self.fx.state.create_run(
            run_id="run_3",
            workflow_id="wf3",
            workflow_hash="sha256:" + "d" * 64,
            project=self.tmp,
            data_dir=self.fx.data,
        )
        before = self.fx.revision.run_revision("run_3")
        self.fx.store.append(
            "binding.loaded",
            run_id="run_3",
            actor=PLATFORM_ACTOR,
            payload={"source_path": self.fx.binding, "roles": {}},
        )
        after = self.fx.revision.run_revision("run_3")
        self.assertNotEqual(after, before)
        with open(self.fx.binding, "a", encoding="utf-8") as handle:
            handle.write("\n# 改了一行\n")
        self.assertNotEqual(self.fx.revision.run_revision("run_3"), after)

    def test_current_dispatches_by_kind(self):
        pkg = os.path.join(self.tmp, "pkg")
        shutil.copytree(
            os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix"), pkg
        )
        self.assertEqual(
            self.fx.revision.current({"kind": "run", "id": "run_1"}),
            self.fx.revision.run_revision("run_1"),
        )
        self.assertEqual(
            self.fx.revision.current({"kind": "stage", "id": "stg_1"}),
            self.fx.revision.stage_revision("stg_1"),
        )
        self.assertEqual(
            self.fx.revision.current({"kind": "binding", "id": self.fx.binding}),
            self.fx.revision.binding_revision(self.fx.binding),
        )
        self.assertEqual(
            self.fx.revision.current(
                {"kind": "workflow", "id": "wf"},
                params={"flow_pkg": pkg, "binding_path": self.fx.binding},
            ),
            self.fx.revision.workflow_revision(pkg, self.fx.binding),
        )

    def test_current_rejects_unknown_kind(self):
        with self.assertRaises(PlatformError):
            self.fx.revision.current({"kind": "nope", "id": "x"})


class ApprovalCase(unittest.TestCase):
    """审批的绑定、一次性、过期、身份与自批（契约第 5 节与 13.8 节）。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-approvals-")
        self.fx = Fixture(self.tmp)
        self.commands = self.fx.commands
        self.approvals = self.fx.approvals

    def tearDown(self):
        self.fx.close()

    # ---------- 工具 ----------

    def propose(self, **overrides):
        request = make_request(**overrides)
        result = self.commands.propose(request)
        self.assertTrue(result["ok"], result)
        return self.commands.get(request["command_id"])

    def pending_for(self, command):
        result = self.approvals.request(command)
        self.assertTrue(result["ok"], result)
        return result["approval"]

    # ---------- 申请 ----------

    def test_request_creates_pending_row_without_events(self):
        command = self.propose()
        before = len(self.fx.event_types())
        result = self.approvals.request(command)
        self.assertTrue(result["ok"])
        self.assertEqual(result["approval"]["state"], "pending")
        self.assertEqual(result["approval"]["command_id"], command["command_id"])
        self.assertEqual(result["approval"]["action_hash"], command["action_hash"])
        self.assertEqual(
            result["approval"]["expected_revision"], command["expected_revision"]
        )
        self.assertEqual(len(self.fx.event_types()), before)

    def test_request_is_idempotent(self):
        command = self.propose()
        first = self.pending_for(command)
        second = self.approvals.request(command)["approval"]
        self.assertEqual(first["approval_id"], second["approval_id"])

    def test_request_rejects_bad_ttl(self):
        command = self.propose()
        for ttl in (0, 86401, "1800", 1800.5, True):
            with self.assertRaises(PlatformError) as ctx:
                self.approvals.request(command, ttl_seconds=ttl)
            self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    def test_request_rejects_non_l2(self):
        result = self.commands.propose(
            make_request(
                command_id="cmd_L1",
                type="run.validate",
                target={"kind": "workflow", "id": "wf"},
            )
        )
        self.assertTrue(result["ok"], result)
        with self.assertRaises(PlatformError):
            self.approvals.request(self.commands.get("cmd_L1"))

    def test_request_rejects_non_proposed_command(self):
        command = self.propose()
        self.commands.transition(command["command_id"], "approved")
        with self.assertRaises(PlatformError):
            self.approvals.request(self.commands.get(command["command_id"]))

    # ---------- 批准 ----------

    def test_human_approve_grants_and_logs_two_events(self):
        command = self.propose()
        approval = self.pending_for(command)
        before = len(self.fx.event_types())
        result = self.approvals.approve(approval["approval_id"], actor=HUMAN)
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "granted")
        self.assertEqual(self.fx.event_types()[before:], ["approval.granted", "command.approved"])
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "granted")
        self.assertEqual(self.commands.get(command["command_id"])["state"], "approved")

    def test_approval_event_payload_shape(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.approvals.approve(approval["approval_id"], actor=HUMAN)
        payload = self.fx.events_of("approval.granted")[-1].payload
        for key in (
            "command_id",
            "approval_id",
            "action_hash",
            "expected_revision",
            "approver",
            "reason",
        ):
            self.assertIn(key, payload)
        self.assertEqual(payload["command_id"], command["command_id"])
        self.assertEqual(payload["approval_id"], approval["approval_id"])
        self.assertEqual(payload["action_hash"], command["action_hash"])
        self.assertEqual(payload["expected_revision"], command["expected_revision"])
        self.assertEqual(payload["approver"]["type"], "human")
        self.assertEqual(payload["approver"]["id"], "alice")

    def test_command_event_payload_carries_to_state(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.approvals.approve(approval["approval_id"], actor=HUMAN)
        payload = self.fx.events_of("command.approved")[-1].payload
        self.assertEqual(payload["command_id"], command["command_id"])
        self.assertEqual(payload["to_state"], "approved")

    def test_assistant_approve_is_denied_and_keeps_state(self):
        command = self.propose()
        approval = self.pending_for(command)
        before = len(self.fx.event_types())
        result = self.approvals.approve(approval["approval_id"], actor=ASSISTANT)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "actor_not_human")
        self.assertEqual(self.fx.event_types()[before:], ["command.denied"])
        payload = self.fx.events_of("command.denied")[-1].payload
        self.assertEqual(payload["command_id"], command["command_id"])
        self.assertEqual(payload["reason"], "actor_not_human")
        self.assertEqual(payload["actor_type"], "assistant")
        # 命令没动，仍停在 proposed（查看器靠 to_state 判断）。
        self.assertEqual(payload["to_state"], "proposed")
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "pending")
        self.assertEqual(self.commands.get(command["command_id"])["state"], "proposed")

    def test_self_approval_is_refused(self):
        command = self.propose(requester={"type": "human", "id": "alice"})
        approval = self.pending_for(command)
        before = len(self.fx.event_types())
        result = self.approvals.approve(approval["approval_id"], actor=HUMAN)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "self_approval")
        self.assertEqual(self.fx.event_types()[before:], ["command.denied"])
        self.assertEqual(
            self.fx.events_of("command.denied")[-1].payload["to_state"], "proposed"
        )
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "pending")
        self.assertEqual(self.commands.get(command["command_id"])["state"], "proposed")

    def test_repeat_approve_is_already_decided(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.approvals.approve(approval["approval_id"], actor=HUMAN)
        result = self.approvals.approve(approval["approval_id"], actor=HUMAN)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "already_decided")

    def test_approve_unknown_approval_is_not_found(self):
        result = self.approvals.approve("apv_nope", actor=HUMAN)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "not_found")

    def test_action_hash_mismatch_keeps_approval_pending(self):
        command = self.propose()
        approval = self.pending_for(command)
        # 命令体变了：批准不再绑定原动作（直接改库里的 action_hash）。
        conn = sqlite3.connect(os.path.join(self.fx.data, "platform.db"))
        conn.execute(
            "UPDATE commands SET action_hash = ? WHERE command_id = ?",
            ("sha256:" + "0" * 64, command["command_id"]),
        )
        conn.commit()
        conn.close()
        before = len(self.fx.event_types())
        result = self.approvals.approve(approval["approval_id"], actor=HUMAN)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "action_hash_mismatch")
        self.assertEqual(self.fx.event_types()[before:], ["command.denied"])
        self.assertEqual(
            self.fx.events_of("command.denied")[-1].payload["to_state"], "proposed"
        )
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "pending")
        self.assertEqual(self.commands.get(command["command_id"])["state"], "proposed")

    def test_approve_on_decided_command_is_already_decided(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.commands.transition(command["command_id"], "cancelled")
        result = self.approvals.approve(approval["approval_id"], actor=HUMAN)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "already_decided")
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "pending")
        self.assertEqual(self.commands.get(command["command_id"])["state"], "cancelled")

    # ---------- 拒绝 ----------

    def test_reject_path(self):
        command = self.propose()
        approval = self.pending_for(command)
        before = len(self.fx.event_types())
        result = self.approvals.reject(approval["approval_id"], actor=HUMAN)
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "rejected")
        self.assertEqual(
            self.fx.event_types()[before:], ["approval.denied", "command.denied"]
        )
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "denied")
        self.assertEqual(self.commands.get(command["command_id"])["state"], "rejected")
        payload = self.fx.events_of("command.denied")[-1].payload
        self.assertEqual(payload["to_state"], "rejected")
        approval_payload = self.fx.events_of("approval.denied")[-1].payload
        for key in (
            "command_id",
            "approval_id",
            "action_hash",
            "expected_revision",
            "approver",
            "reason",
        ):
            self.assertIn(key, approval_payload)

    def test_assistant_reject_is_denied(self):
        command = self.propose()
        approval = self.pending_for(command)
        before = len(self.fx.event_types())
        result = self.approvals.reject(approval["approval_id"], actor=ASSISTANT)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "actor_not_human")
        self.assertEqual(self.fx.event_types()[before:], ["command.denied"])
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "pending")

    # ---------- 一次性 ----------

    def test_mark_used_is_one_shot(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.approvals.approve(approval["approval_id"], actor=HUMAN)
        before = len(self.fx.event_types())
        used = self.approvals.mark_used(approval["approval_id"])
        self.assertEqual(used["state"], "used")
        self.assertTrue(used["used_at"])
        # mark_used 不落事件（封闭清单里没有对应类型）。
        self.assertEqual(len(self.fx.event_types()), before)
        result = self.approvals.check(self.commands.get(command["command_id"]))
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "approval_already_used")
        with self.assertRaises(PlatformError):
            self.approvals.mark_used(approval["approval_id"])

    def test_mark_used_requires_granted(self):
        command = self.propose()
        approval = self.pending_for(command)
        with self.assertRaises(PlatformError):
            self.approvals.mark_used(approval["approval_id"])

    # ---------- 过期 ----------

    def test_expired_approval_expires_command(self):
        command = self.propose()
        approval = self.pending_for(command)
        later = (
            datetime.now().astimezone() + timedelta(seconds=3600)
        ).isoformat(timespec="milliseconds")
        before = len(self.fx.event_types())
        result = self.approvals.approve(approval["approval_id"], actor=HUMAN, now=later)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "expired")
        self.assertEqual(self.fx.event_types()[before:], ["command.expired"])
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "expired")
        self.assertEqual(self.commands.get(command["command_id"])["state"], "expired")
        payload = self.fx.events_of("command.expired")[-1].payload
        self.assertEqual(payload["to_state"], "expired")

    def test_expire_due_batch(self):
        first = self.propose()
        first_approval = self.pending_for(first)
        second = self.propose(command_id="cmd_SECOND")
        second_approval = self.pending_for(second)
        later = (
            datetime.now().astimezone() + timedelta(seconds=3600)
        ).isoformat(timespec="milliseconds")
        before = len(self.fx.event_types())
        expired = self.approvals.expire_due(now=later)
        self.assertIn(first_approval["approval_id"], expired)
        self.assertIn(second_approval["approval_id"], expired)
        self.assertEqual(self.fx.event_types()[before:], ["command.expired", "command.expired"])
        self.assertEqual(self.approvals.get(first_approval["approval_id"])["state"], "expired")
        self.assertEqual(self.commands.get(first["command_id"])["state"], "expired")
        self.assertEqual(self.commands.get(second["command_id"])["state"], "expired")

    def test_expire_due_skips_fresh_approvals(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.assertEqual(self.approvals.expire_due(), [])
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "pending")

    # ---------- check ----------

    def test_check_on_granted_approval(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.approvals.approve(approval["approval_id"], actor=HUMAN)
        result = self.approvals.check(self.commands.get(command["command_id"]))
        self.assertTrue(result["ok"])
        self.assertEqual(result["approval"]["approval_id"], approval["approval_id"])

    def test_check_without_approval(self):
        command = self.propose()
        result = self.approvals.check(self.commands.get(command["command_id"]))
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "no_approval")

    def test_check_with_other_command_approval_is_command_mismatch(self):
        first = self.propose()
        first_approval = self.pending_for(first)
        self.approvals.approve(first_approval["approval_id"], actor=HUMAN)
        second = self.propose(command_id="cmd_SECOND")
        # 拿 A 命令的审批去 check B 命令。
        result = self.approvals.check(
            {
                "command_id": second["command_id"],
                "action_hash": first_approval["action_hash"],
                "expected_revision": first_approval["expected_revision"],
            }
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "command_mismatch")

    def test_check_on_pending_only_approval_is_no_approval(self):
        command = self.propose()
        self.pending_for(command)
        result = self.approvals.check(self.commands.get(command["command_id"]))
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "no_approval")

    def test_check_reports_expired(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.approvals.approve(approval["approval_id"], actor=HUMAN)
        later = (
            datetime.now().astimezone() + timedelta(seconds=3600)
        ).isoformat(timespec="milliseconds")
        result = self.approvals.check(
            self.commands.get(command["command_id"]), now=later
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "approval_expired")

    def test_check_does_not_change_state_or_log_events(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.approvals.approve(approval["approval_id"], actor=HUMAN)
        before = len(self.fx.event_types())
        self.approvals.check(self.commands.get(command["command_id"]))
        self.assertEqual(len(self.fx.event_types()), before)
        self.assertEqual(self.approvals.get(approval["approval_id"])["state"], "granted")
        self.assertEqual(self.commands.get(command["command_id"])["state"], "approved")

    # ---------- 脱敏 ----------

    def test_approver_is_redacted_on_disk(self):
        command = self.propose()
        approval = self.pending_for(command)
        self.approvals.approve(
            approval["approval_id"], actor={"type": "human", "id": "sk-ABCDEFGH12345678"}
        )
        stored = self.approvals.get(approval["approval_id"])["approver"]
        self.assertIsInstance(stored, dict)
        self.assertEqual(stored["id"], "***")
        payload = self.fx.events_of("approval.granted")[-1].payload
        self.assertEqual(payload["approver"]["id"], "***")


if __name__ == "__main__":
    unittest.main(verbosity=2)
