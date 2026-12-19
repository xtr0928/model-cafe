#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""控制面、执行器与工头取消的验收测试（M5 契约第 7、8、9、13 节）。

运行：python3 tests/test_m5_service.py

覆盖任务书点名的全部条目：
- 完成标志一：L2 未经批准不执行；人类批准后恰好执行一次；
- 完成标志二：批准后目标变了（产物／绑定／工作流包）→ conflict，不执行；
- 完成标志三：重复命令不产生第二次执行；
- 审批一次性、过期、助手身份；
- 检查顺序（审批不过时先返回 approval_required）；
- target_busy；
- dry_run；
- L1 自动放行（不写 approvals 表）；
- cancel_command；
- 执行器抛异常 → failed（不停在中间态）；
- run.cancel 只登记取消请求；
- 工头取消（阶段开始前不派发／取消未生效／老数据目录没有 run_control 表）；
- run_workflow 的 run_id 参数；
- 控制面只监听 127.0.0.1。

所有产物都落在临时目录，不往工作区里写运行产物。
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from control import executors  # noqa: E402
from control.approvals import ApprovalStore  # noqa: E402
from control.commands import CommandStore  # noqa: E402
from control.revision import RevisionReader  # noqa: E402
from control.service import (  # noqa: E402
    MAX_BODY_BYTES,
    ControlPlane,
    ControlPlaneServer,
)
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from core.ids import new_id  # noqa: E402
from runner import runner as runner_mod  # noqa: E402
from runner.artifacts import ArtifactStore  # noqa: E402
from runner.state import StateStore  # noqa: E402

#: 能力档案目录（体检用）。
PROFILES_DIR = os.path.join(ROOT, "platform", "profiles")

#: 一个合法的示例工作流包（十项校验能过，体检也能过）。
EXAMPLE_PKG = os.path.join(ROOT, "examples", "flow-packages", "plan-then-review")

PLATFORM_ACTOR = {"type": "platform", "id": "cafe"}
HUMAN = {"type": "human", "id": "alice"}
OTHER_HUMAN = {"type": "human", "id": "bob"}
ASSISTANT = {"type": "assistant", "id": "assistant:helper"}

BINDING_TEXT = (
    "schema = 1\n"
    "\n"
    "[bind.writer]\n"
    'harness = "kimi"\n'
    "\n"
    "[bind.reviewer]\n"
    'harness = "kimi"\n'
)


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def read_text(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


#: 假 harness：session/prompt 直接回 stopReason=cancelled（模拟取消生效）。
FAKE_CANCELLED_HARNESS = r'''
#!/usr/bin/env python3
import json
import sys


def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + chr(10))
    sys.stdout.flush()


def main():
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except ValueError:
            continue
        method = msg.get("method")
        rid = msg.get("id")
        if method == "initialize":
            send({"jsonrpc": "2.0", "id": rid, "result": {
                "protocolVersion": 1,
                "agentCapabilities": {"loadSession": True},
                "agentInfo": {"name": "fake-acp", "version": "0.0.1"},
                "authMethods": [],
            }})
        elif method == "session/new":
            send({"jsonrpc": "2.0", "id": rid, "result": {
                "sessionId": "sess_fake_0001",
                "modes": {"currentModeId": "default",
                          "availableModes": [{"id": "default", "name": "Default"}]},
                "configOptions": [],
            }})
        elif method == "session/prompt":
            send({"jsonrpc": "2.0", "id": rid, "result": {"stopReason": "cancelled"}})
        elif method == "session/set_mode":
            send({"jsonrpc": "2.0", "id": rid, "result": {"currentModeId": "plan"}})
        elif method == "session/cancel":
            pass
        elif rid is not None:
            send({"jsonrpc": "2.0", "id": rid, "result": {}})


main()
'''


class Fixture(object):
    """一套控制面夹具：事件中心、控制面、工作流包、绑定、项目目录。"""

    def __init__(self, tmp):
        self.tmp = tmp
        self.data = os.path.join(tmp, "data")
        self.store = EventStore(self.data)
        self.commands = CommandStore(self.store)
        self.approvals = ApprovalStore(self.store)
        self.revision = RevisionReader(self.store, self.data)
        self.control = ControlPlane(self.store, self.data)

        self.pkg = os.path.join(tmp, "plan-then-review")
        shutil.copytree(EXAMPLE_PKG, self.pkg)
        self.binding = write_text(os.path.join(tmp, "platform.toml"), BINDING_TEXT)
        self.project = os.path.join(tmp, "project")
        os.makedirs(self.project, exist_ok=True)

        self._counter = 0
        self._stubs = []
        self.artifacts = []

    # ---------- 桩 ----------

    def stub(self, type_name, result=None):
        """注册一个计数桩，返回记录调用次数的列表。"""
        calls = []

        def wrapper(command, context):
            calls.append(command)
            if callable(result):
                return result(command, context)
            if isinstance(result, dict):
                return dict(result)
            return {"stub": True, "type": type_name}

        self._stubs.append((type_name, executors.EXECUTORS.get(type_name)))
        executors.register(type_name, wrapper)
        return calls

    def restore(self):
        for type_name, original in self._stubs:
            if original is None:
                executors.EXECUTORS.pop(type_name, None)
            else:
                executors.register(type_name, original)
        self._stubs = []

    def close(self):
        self.restore()
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---------- 请求 ----------

    def next_command_id(self):
        self._counter += 1
        return "cmd_test_%02d" % self._counter

    def revision_for(self, request):
        """按目标种类算当前的 revision。"""
        target = request["target"]
        params = request.get("params") or {}
        if target["kind"] == "workflow":
            return self.revision.workflow_revision(
                params["flow_pkg"], params["binding_path"]
            )
        if target["kind"] == "binding":
            return self.revision.binding_revision(target["id"])
        if target["kind"] == "run":
            return self.revision.run_revision(target["id"])
        raise AssertionError("目标种类不认识：%r" % (target["kind"],))

    def request(self, **overrides):
        """一份默认的 run.start 请求（L2）。"""
        request = {
            "command_id": self.next_command_id(),
            "type": "run.start",
            "target": {"kind": "workflow", "id": "plan-then-review"},
            "params": {
                "flow_pkg": self.pkg,
                "project": self.project,
                "binding_path": self.binding,
                "profiles_dir": PROFILES_DIR,
            },
            "expected_revision": None,
            "requester": {"type": "cli", "id": "xu"},
            "dry_run": False,
            "reason": "验收测试",
        }
        request.update(overrides)
        if request.get("expected_revision") is None:
            request["expected_revision"] = self.revision_for(request)
        return request

    def make_run(self, run_id="run_1"):
        """造一条带 stage／attempt／产物的 run（run 目标的 revision 用它）。"""
        state = StateStore(self.store)
        state.create_run(
            run_id=run_id,
            workflow_id="plan-then-review",
            workflow_hash="sha256:" + "a" * 64,
            project=self.project,
            data_dir=self.data,
        )
        state.transition_run(run_id, "initialized")
        state.create_stage(
            stage_id="stg_1",
            run_id=run_id,
            node_id="n_review",
            role="reviewer",
            mode="readonly",
            worktree=0,
        )
        state.create_attempt(
            attempt_id="att_1", stage_id="stg_1", agent_id="agent_1"
        )
        self.store.append(
            "binding.loaded",
            run_id=run_id,
            actor=dict(PLATFORM_ACTOR),
            payload={"source_path": self.binding, "roles": {}},
        )
        artifacts = ArtifactStore(self.data)
        area = artifacts.stage_area("att_1")
        with open(os.path.join(area, "review.json"), "w", encoding="utf-8") as handle:
            handle.write('{"items": []}')
        self.artifacts = list(
            artifacts.collect(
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
                schema_root=self.tmp,
            )
        )
        return run_id

    # ---------- 读取 ----------

    def events_of(self, type_name):
        return [item for item in self.store.read() if item.type == type_name]

    def event_types(self):
        return [item.type for item in self.store.read()]

    def approval_rows(self):
        rows = self.store._conn.execute(
            "SELECT * FROM approvals ORDER BY created_at ASC"
        ).fetchall()
        return [dict(row) for row in rows]

    def run_control_row(self, run_id):
        row = self.store._conn.execute(
            "SELECT * FROM run_control WHERE run_id = ?", (run_id,)
        ).fetchone()
        return dict(row) if row is not None else None


# --------------------------------------------------------------------------
# 完成标志一：未经批准不能执行 L2
# --------------------------------------------------------------------------
class L2ApprovalCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-service-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    def test_unapproved_l2_does_not_execute(self):
        calls = self.fx.stub("run.start")
        request = self.fx.request()
        out = self.fx.control.propose(request)
        self.assertEqual(out["code"], "proposed")
        self.assertEqual(out["command"]["state"], "proposed")
        self.assertIsNotNone(out.get("approval"))

        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "approval_required")
        # 命令留在 proposed，没有执行。
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "proposed")
        self.assertEqual(len(calls), 0)
        # 落了一条 command.denied。
        denied = self.fx.events_of("command.denied")
        self.assertEqual(len(denied), 1)
        self.assertEqual(denied[0].payload["reason"], "approval_required")
        self.assertEqual(denied[0].payload["to_state"], "proposed")

    def test_human_approval_executes_exactly_once(self):
        calls = self.fx.stub("run.start", {"run_id": "run_exec", "started": True})
        request = self.fx.request()
        out = self.fx.control.propose(request)
        approval_id = out["approval"]["approval_id"]

        approved = self.fx.control.approve(approval_id, actor=dict(HUMAN))
        self.assertTrue(approved["ok"])
        self.assertEqual(approved["code"], "granted")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "approved")

        result = self.fx.control.execute(request["command_id"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "executed")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "executed")
        self.assertEqual(len(calls), 1)

        # command.executed 事件的载荷里必须有 run_id 与 result（不只在表里）。
        executed = self.fx.events_of("command.executed")
        self.assertEqual(len(executed), 1)
        payload = executed[0].payload
        self.assertEqual(payload["run_id"], "run_exec")
        self.assertEqual(payload["result"]["run_id"], "run_exec")
        self.assertEqual(payload["result"]["started"], True)
        # 命令记录里也记了 run_id。
        self.assertEqual(self.fx.commands.get(request["command_id"])["run_id"], "run_exec")

    def test_execute_twice_does_not_execute_twice(self):
        calls = self.fx.stub("run.start")
        request = self.fx.request()
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        self.fx.control.execute(request["command_id"])
        again = self.fx.control.execute(request["command_id"])
        self.assertTrue(again["ok"])
        self.assertEqual(again["code"], "terminal")
        self.assertEqual(len(calls), 1)

    def test_approval_is_one_time(self):
        self.fx.stub("run.start")
        request = self.fx.request()
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        self.fx.control.execute(request["command_id"])
        # 审批被用过：check 必须说 approval_already_used。
        command = self.fx.commands.get(request["command_id"])
        check = self.fx.approvals.check(command)
        self.assertFalse(check["ok"])
        self.assertEqual(check["reason"], "approval_already_used")
        self.assertEqual(self.fx.approvals.get(out["approval"]["approval_id"])["state"], "used")

    def test_expired_approval_expires_command(self):
        calls = self.fx.stub("run.start")
        request = self.fx.request()
        out = self.fx.control.propose(request)
        approval_id = out["approval"]["approval_id"]
        self.fx.control.approve(approval_id, actor=dict(HUMAN))
        # 把审批的过期时间改到过去（模拟过期）。
        with self.fx.store.transaction() as tx:
            tx.execute(
                "UPDATE approvals SET expires_at = ? WHERE approval_id = ?",
                ("2000-01-01T00:00:00.000+08:00", approval_id),
            )
        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "expired")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "expired")
        self.assertEqual(len(calls), 0)
        expired = self.fx.events_of("command.expired")
        self.assertEqual(len(expired), 1)
        self.assertEqual(expired[0].payload["reason"], "approval_expired")

    def test_human_reject_moves_command_to_rejected(self):
        calls = self.fx.stub("run.start")
        request = self.fx.request()
        out = self.fx.control.propose(request)
        result = self.fx.control.reject(
            out["approval"]["approval_id"], actor=dict(HUMAN)
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "rejected")
        command = self.fx.commands.get(request["command_id"])
        self.assertEqual(command["state"], "rejected")
        self.assertEqual(len(calls), 0)
        self.assertTrue(self.fx.events_of("approval.denied"))
        self.assertTrue(self.fx.events_of("command.denied"))

    def test_assistant_cannot_approve(self):
        calls = self.fx.stub("run.start")
        request = self.fx.request()
        out = self.fx.control.propose(request)
        result = self.fx.control.approve(
            out["approval"]["approval_id"], actor=dict(ASSISTANT)
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "actor_not_human")
        # 命令没被批准，也没被执行。
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "proposed")
        self.assertEqual(len(calls), 0)
        denied = self.fx.events_of("command.denied")
        self.assertEqual(len(denied), 1)
        self.assertEqual(denied[0].payload["reason"], "actor_not_human")


# --------------------------------------------------------------------------
# 完成标志二：目标变了旧批准失效
# --------------------------------------------------------------------------
class TargetChangedCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-service-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    def _approve_and_execute(self, request):
        out = self.fx.control.propose(request)
        self.assertEqual(out["code"], "proposed")
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        return self.fx.control.execute(request["command_id"])

    def test_binding_file_change_conflicts(self):
        calls = self.fx.stub("binding.apply_update")
        request = self.fx.request(
            type="binding.apply_update",
            target={"kind": "binding", "id": self.fx.binding},
            params={"binding_path": self.fx.binding, "new_text": BINDING_TEXT},
        )
        # 批准之后、执行之前改绑定文件。
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        write_text(self.fx.binding, BINDING_TEXT + "\n# 改了一行\n")
        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "conflict")
        self.assertEqual(result["reason"], "revision_conflict")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "conflict")
        self.assertEqual(len(calls), 0)
        conflict = self.fx.events_of("command.conflict")
        self.assertEqual(len(conflict), 1)
        self.assertEqual(conflict[0].payload["reason"], "revision_conflict")

    def test_workflow_package_change_conflicts(self):
        calls = self.fx.stub("run.start")
        request = self.fx.request()
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        # 改工作流包内容（flow.json 里的 identity.name）。
        flow_path = os.path.join(self.fx.pkg, "flow.json")
        with open(flow_path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
        raw["identity"]["name"] = "改了名字"
        with open(flow_path, "w", encoding="utf-8") as handle:
            json.dump(raw, handle, ensure_ascii=False, indent=2)
        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "conflict")
        self.assertEqual(result["reason"], "revision_conflict")
        self.assertEqual(len(calls), 0)

    def test_artifact_change_conflicts(self):
        calls = self.fx.stub("run.cancel")
        run_id = self.fx.make_run("run_art")
        request = self.fx.request(
            type="run.cancel",
            target={"kind": "run", "id": run_id},
            params={"reason": "验收"},
        )
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        # 改阶段产物的 sha256（模拟产物变了）。
        artifact = self.fx.artifacts[0]
        meta_path = os.path.join(
            self.fx.data, "artifacts", artifact.artifact_id, "artifact.json"
        )
        with open(meta_path, "r", encoding="utf-8") as handle:
            meta = json.load(handle)
        meta["sha256"] = "f" * 64
        with open(meta_path, "w", encoding="utf-8") as handle:
            json.dump(meta, handle, ensure_ascii=False, sort_keys=True)

        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "conflict")
        self.assertEqual(result["reason"], "revision_conflict")
        self.assertEqual(len(calls), 0)

    def test_approval_is_checked_before_revision(self):
        """顺序：审批不过时先返回 approval_required，不许走到 revision 检查。"""
        calls = self.fx.stub("run.start")
        request = self.fx.request()
        out = self.fx.control.propose(request)
        # 目标也变了（绑定文件），但审批还没批。
        write_text(self.fx.binding, BINDING_TEXT + "\n# 改了一行\n")
        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "approval_required")
        self.assertNotEqual(result["reason"], "revision_conflict")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "proposed")
        self.assertEqual(len(calls), 0)


# --------------------------------------------------------------------------
# 完成标志三：重复命令不产生第二次执行
# --------------------------------------------------------------------------
class DuplicateCommandCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-service-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    def test_same_command_id_same_body_is_duplicate(self):
        calls = self.fx.stub("run.start")
        request = self.fx.request()
        first = self.fx.control.propose(request)
        self.assertEqual(first["code"], "proposed")
        self.fx.control.approve(
            first["approval"]["approval_id"], actor=dict(HUMAN)
        )
        self.fx.control.execute(request["command_id"])
        self.assertEqual(len(calls), 1)

        second = self.fx.control.propose(request)
        self.assertEqual(second["code"], "duplicate")
        # 重复提议不许再执行一次。
        self.assertEqual(len(calls), 1)
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "executed")

    def test_same_command_id_different_body_conflicts(self):
        calls = self.fx.stub("run.start")
        request = self.fx.request()
        first = self.fx.control.propose(request)
        self.assertEqual(first["code"], "proposed")
        changed = dict(request)
        changed["reason"] = "换了个理由"
        second = self.fx.control.propose(changed)
        self.assertFalse(second["ok"])
        self.assertEqual(second["code"], "conflict")
        self.assertEqual(len(calls), 0)
        # 原记录一个字都不改。
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "proposed")
        conflict = self.fx.events_of("command.conflict")
        self.assertTrue(conflict)


# --------------------------------------------------------------------------
# 目标占用、dry_run、L1 自动放行
# --------------------------------------------------------------------------
class ControlPolicyCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-service-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    def test_target_busy_conflicts(self):
        calls = self.fx.stub("run.start")
        first = self.fx.request()
        second = self.fx.request()
        self.fx.control.propose(first)
        out = self.fx.control.propose(second)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        result = self.fx.control.execute(second["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "conflict")
        self.assertEqual(result["reason"], "target_busy")
        self.assertEqual(len(calls), 0)
        self.assertEqual(self.fx.commands.get(second["command_id"])["state"], "conflict")

    def test_dry_run_needs_no_approval_and_does_not_execute(self):
        calls = self.fx.stub("run.start")
        request = self.fx.request(dry_run=True)
        out = self.fx.control.propose(request)
        self.assertTrue(out["ok"])
        self.assertEqual(out["command"]["state"], "executed")
        result = out["command"]["result"]
        self.assertTrue(result["dry_run"])
        self.assertIn("preview", result)
        self.assertEqual(result["preview"]["revision"], request["expected_revision"])
        self.assertEqual(result["preview"]["risk"], "L2")
        self.assertEqual(len(calls), 0)
        # dry_run 不需要批准：不许有审批行。
        self.assertEqual(self.fx.approval_rows(), [])

    def test_dry_run_still_checks_revision(self):
        request = self.fx.request(dry_run=True)
        # 目标变了：dry_run 也必须过 revision 检查（提议时就会查）。
        write_text(self.fx.binding, BINDING_TEXT + "\n# 改了一行\n")
        out = self.fx.control.propose(request)
        self.assertFalse(out["ok"])
        self.assertEqual(out["code"], "conflict")
        self.assertEqual(out["reason"], "revision_conflict")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "conflict")

    def test_dry_run_preview_is_the_diff(self):
        request = self.fx.request(
            type="binding.propose_update",
            dry_run=True,
            target={"kind": "binding", "id": self.fx.binding},
            params={
                "binding_path": self.fx.binding,
                "new_text": BINDING_TEXT + "# 提议改一行\n",
            },
        )
        out = self.fx.control.propose(request)
        self.assertEqual(out["command"]["state"], "executed")
        preview = out["command"]["result"]["preview"]
        self.assertIn("diff", preview)
        self.assertIn("+", preview["diff"])
        # 不许落盘。
        self.assertEqual(read_text(self.fx.binding), BINDING_TEXT)

    def test_run_validate_on_broken_package_fails_command(self):
        """findings 非空 → 抛 PlatformError → 命令置 failed。"""
        broken = os.path.join(self.fx.tmp, "broken-sample")
        shutil.copytree(
            os.path.join(ROOT, "examples", "flow-packages", "broken-sample"),
            broken,
        )
        request = self.fx.request(
            type="run.validate",
            params={
                "flow_pkg": broken,
                "project": self.fx.project,
                "binding_path": self.fx.binding,
                "profiles_dir": PROFILES_DIR,
            },
        )
        out = self.fx.control.propose(request)
        self.assertFalse(out["ok"])
        self.assertEqual(out["code"], "failed")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "failed")
        failed = self.fx.events_of("command.failed")
        self.assertEqual(len(failed), 1)
        self.assertTrue(failed[0].payload["error"]["message"])

    def test_real_run_start_executor_creates_a_run(self):
        """真的 run.start 执行器：起后台线程建出 run（max_stages=0，不起 harness）。"""
        request = self.fx.request(
            params={
                "flow_pkg": self.fx.pkg,
                "project": self.fx.project,
                "data_dir": self.fx.data,
                "binding_path": self.fx.binding,
                "profiles_dir": PROFILES_DIR,
                "max_stages": 0,
            },
        )
        out = self.fx.control.propose(request)
        self.assertEqual(out["code"], "proposed")
        approval_id = out["approval"]["approval_id"]
        self.fx.control.approve(approval_id, actor=dict(HUMAN))
        result = self.fx.control.execute(request["command_id"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "executed")
        run_id = result["result"]["run_id"]
        self.assertTrue(run_id.startswith("run_"))

        # 后台线程把 run 建出来了。
        state = StateStore(self.fx.store)
        deadline = time.time() + 30.0
        run = None
        while time.time() < deadline:
            try:
                run = state.get_run(run_id)
            except PlatformError:
                time.sleep(0.2)
                continue
            break
        self.assertIsNotNone(run, "后台线程没有建出 run")
        self.assertEqual(run["run_id"], run_id)

    def test_l1_auto_approved_without_approvals_row(self):
        calls = self.fx.stub("run.validate")
        request = self.fx.request(
            type="run.validate",
            params={
                "flow_pkg": self.fx.pkg,
                "project": self.fx.project,
                "binding_path": self.fx.binding,
                "profiles_dir": PROFILES_DIR,
            },
        )
        out = self.fx.control.propose(request)
        self.assertTrue(out["ok"])
        self.assertEqual(out["command"]["state"], "executed")
        self.assertEqual(len(calls), 1)
        # L1 自动放行不写 approvals 表。
        self.assertEqual(self.fx.approval_rows(), [])
        approved = self.fx.events_of("command.approved")
        self.assertEqual(len(approved), 1)
        self.assertTrue(approved[0].payload["auto"])
        self.assertEqual(approved[0].payload["risk"], "L1")


# --------------------------------------------------------------------------
# 撤销命令
# --------------------------------------------------------------------------
class CancelCommandCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-service-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    def test_proposed_command_can_be_cancelled(self):
        request = self.fx.request()
        self.fx.control.propose(request)
        result = self.fx.control.cancel_command(request["command_id"], actor=dict(HUMAN))
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "cancelled")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "cancelled")
        cancelled = self.fx.events_of("command.cancelled")
        self.assertEqual(len(cancelled), 1)

    def test_approved_command_can_be_cancelled(self):
        request = self.fx.request()
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        result = self.fx.control.cancel_command(request["command_id"], actor=dict(HUMAN))
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "cancelled")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "cancelled")

    def test_executing_command_cannot_be_cancelled(self):
        request = self.fx.request()
        self.fx.control.propose(request)
        # 手工把命令摆到 executing（执行中撤销是不许的）。
        with self.fx.store.transaction() as tx:
            tx.execute(
                "UPDATE commands SET state = 'executing' WHERE command_id = ?",
                (request["command_id"],),
            )
        result = self.fx.control.cancel_command(request["command_id"], actor=dict(HUMAN))
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "not_cancellable")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "executing")

    def test_terminal_command_is_returned_as_is(self):
        request = self.fx.request(dry_run=True)
        self.fx.control.propose(request)
        result = self.fx.control.cancel_command(request["command_id"], actor=dict(HUMAN))
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "terminal")
        self.assertEqual(result["command"]["state"], "executed")

    def test_unknown_command(self):
        result = self.fx.control.cancel_command("cmd_nope", actor=dict(HUMAN))
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "not_found")


# --------------------------------------------------------------------------
# 执行器抛异常：不许停在中间态
# --------------------------------------------------------------------------
class ExecutorFailureCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-service-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    def test_executor_error_fails_command(self):
        def boom(command, context):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED, "执行器自己炸了"
            )

        self.fx.stub("run.start", boom)
        request = self.fx.request()
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "failed")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "failed")
        failed = self.fx.events_of("command.failed")
        self.assertEqual(len(failed), 1)
        self.assertEqual(failed[0].payload["error"]["category"], "precondition_failed")
        # 命令记录里也有 error。
        self.assertEqual(
            self.fx.commands.get(request["command_id"])["error"]["message"], "执行器自己炸了"
        )

    def test_unexpected_error_fails_command(self):
        def boom(command, context):
            raise RuntimeError("意外错误")

        self.fx.stub("run.start", boom)
        request = self.fx.request()
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "failed")
        self.assertEqual(self.fx.commands.get(request["command_id"])["state"], "failed")
        failed = self.fx.events_of("command.failed")
        self.assertEqual(failed[0].payload["error"]["category"], "internal")


# --------------------------------------------------------------------------
# run.cancel 执行器：只登记取消请求
# --------------------------------------------------------------------------
class RunCancelCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-service-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    def test_uncomputable_revision_leaves_command_in_terminal_state(self):
        """重算 revision 失败（目标不存在）：命令必须落到终态，不许停在 approved。"""
        calls = self.fx.stub("run.cancel")
        request = self.fx.request(
            type="run.cancel",
            target={"kind": "run", "id": "run_does_not_exist"},
            params={"reason": "取消一个不存在的 run"},
            expected_revision="sha256:" + "c" * 64,
        )
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "conflict")
        command = self.fx.commands.get(request["command_id"])
        self.assertEqual(command["state"], "conflict")
        self.assertEqual(len(calls), 0)
        # 不许停在中间态。
        self.assertIn(command["state"], ("executed", "failed", "rejected",
                                      "expired", "conflict", "cancelled"))

    def test_run_cancel_only_registers_request(self):
        run_id = self.fx.make_run("run_cancel_1")
        request = self.fx.request(
            type="run.cancel",
            target={"kind": "run", "id": run_id},
            params={"reason": "验收：只登记"},
        )
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        result = self.fx.control.execute(request["command_id"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "executed")

        # run_control 里 cancel_requested = 1。
        row = self.fx.run_control_row(run_id)
        self.assertIsNotNone(row)
        self.assertEqual(row["cancel_requested"], 1)
        self.assertEqual(row["reason"], "验收：只登记")
        # 落了 run.cancel_requested。
        events = self.fx.events_of("run.cancel_requested")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].payload["run_id"], run_id)
        self.assertEqual(events[0].payload["reason"], "验收：只登记")
        # 命令 executed 只表示"取消请求已登记"：run 的状态没变。
        state = StateStore(self.fx.store)
        self.assertNotEqual(state.get_run(run_id)["state"], "cancelled")

    def test_request_cancel_is_idempotent(self):
        run_id = self.fx.make_run("run_cancel_2")
        first = executors.request_cancel(self.fx.store, run_id, reason="第一次")
        second = executors.request_cancel(self.fx.store, run_id, reason="第二次")
        self.assertEqual(first["cancel_requested"], 1)
        self.assertEqual(second["cancel_requested"], 1)
        # 幂等：只落一条 run.cancel_requested。
        self.assertEqual(len(self.fx.events_of("run.cancel_requested")), 1)


# --------------------------------------------------------------------------
# 绑定改绑执行器
# --------------------------------------------------------------------------
class BindingExecutorCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-service-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    def test_propose_update_does_not_write(self):
        request = self.fx.request(
            type="binding.propose_update",
            target={"kind": "binding", "id": self.fx.binding},
            params={
                "binding_path": self.fx.binding,
                "new_text": BINDING_TEXT + "# 提议\n",
            },
        )
        out = self.fx.control.propose(request)
        self.assertEqual(out["command"]["state"], "executed")
        result = out["command"]["result"]
        self.assertIn("diff", result)
        self.assertTrue(result["current_sha256"].startswith("sha256:"))
        # 原文件一个字都没动。
        self.assertEqual(read_text(self.fx.binding), BINDING_TEXT)

    def test_apply_update_writes_backup_and_new_text(self):
        new_text = BINDING_TEXT + "\n[bind.fixer]\nharness = 'kimi'\n"
        request = self.fx.request(
            type="binding.apply_update",
            target={"kind": "binding", "id": self.fx.binding},
            params={"binding_path": self.fx.binding, "new_text": new_text},
        )
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        result = self.fx.control.execute(request["command_id"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"]["written"], self.fx.binding)
        self.assertEqual(result["result"]["backup"], self.fx.binding + ".bak")
        self.assertEqual(read_text(self.fx.binding), new_text)
        self.assertEqual(read_text(self.fx.binding + ".bak"), BINDING_TEXT)

    def test_apply_update_rejects_unparsable_text_without_writing(self):
        request = self.fx.request(
            type="binding.apply_update",
            target={"kind": "binding", "id": self.fx.binding},
            params={"binding_path": self.fx.binding, "new_text": "这不是 TOML {{{"},
        )
        out = self.fx.control.propose(request)
        self.fx.control.approve(out["approval"]["approval_id"], actor=dict(HUMAN))
        result = self.fx.control.execute(request["command_id"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "failed")
        # 原文件一个字节都没动，备份也没写。
        self.assertEqual(read_text(self.fx.binding), BINDING_TEXT)
        self.assertFalse(os.path.exists(self.fx.binding + ".bak"))


# --------------------------------------------------------------------------
# 工头取消（契约 13.10）
# --------------------------------------------------------------------------
class RunnerCancelCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-runner-")
        self.data = os.path.join(self.tmp, "data")
        self.pkg = os.path.join(self.tmp, "plan-then-review")
        shutil.copytree(EXAMPLE_PKG, self.pkg)
        self.binding = write_text(
            os.path.join(self.tmp, "platform.toml"), BINDING_TEXT
        )
        self.project = os.path.join(self.tmp, "project")
        os.makedirs(self.project, exist_ok=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---------- 工具 ----------

    def open_store(self):
        return EventStore(self.data)

    def request_cancel(self, run_id, reason="验收"):
        store = self.open_store()
        try:
            return executors.request_cancel(store, run_id, reason=reason)
        finally:
            store.close()

    def run_workflow(self, **overrides):
        kwargs = {
            "flow_pkg": self.pkg,
            "project": self.project,
            "data_dir": self.data,
            "binding_path": self.binding,
            "profiles_dir": PROFILES_DIR,
        }
        kwargs.update(overrides)
        return runner_mod.run_workflow(**kwargs)

    def events_of(self, type_name):
        store = self.open_store()
        try:
            return [item for item in store.read() if item.type == type_name]
        finally:
            store.close()

    # ---------- 用例 ----------

    def test_old_data_dir_without_run_control_table(self):
        """老数据目录没有 run_control 表：不许抛异常。"""
        store = self.open_store()
        try:
            requested, reason = runner_mod._cancel_requested(store, "run_none")
        finally:
            store.close()
        self.assertFalse(requested)
        self.assertIsNone(reason)

    def test_cancel_requested_is_read_from_run_control(self):
        self.request_cancel("run_x", reason="验收理由")
        store = self.open_store()
        try:
            requested, reason = runner_mod._cancel_requested(store, "run_x")
        finally:
            store.close()
        self.assertTrue(requested)
        self.assertEqual(reason, "验收理由")

    def test_poller_calls_session_cancel_once(self):
        self.request_cancel("run_p", reason="轮询")
        calls = []

        class FakeSession(object):
            def cancel(self):
                calls.append(1)

        store = self.open_store()
        try:
            poller = runner_mod._CancelPoller(
                store, "run_p", FakeSession(), interval=0.05
            )
            poller.start()
            deadline = time.time() + 5.0
            while time.time() < deadline and not calls:
                time.sleep(0.05)
            poller.stop()
        finally:
            store.close()
        self.assertEqual(len(calls), 1)
        self.assertTrue(poller.requested)
        self.assertEqual(poller.reason, "轮询")

    def test_poller_does_nothing_without_request(self):
        calls = []

        class FakeSession(object):
            def cancel(self):
                calls.append(1)

        store = self.open_store()
        try:
            poller = runner_mod._CancelPoller(
                store, "run_q", FakeSession(), interval=0.05
            )
            poller.start()
            time.sleep(0.4)
            poller.stop()
        finally:
            store.close()
        self.assertEqual(calls, [])
        self.assertFalse(poller.requested)

    def test_stage_is_not_dispatched_when_cancel_requested(self):
        """阶段开始前读到取消：这个阶段不派发，run 走 cancelling → cancelled。"""
        self.request_cancel("run_fixed", reason="开工前就取消")
        result = self.run_workflow(run_id="run_fixed", max_stages=1)
        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(result["executed_stages"], 0)
        self.assertEqual(len(result["stages"]), 0)
        self.assertEqual(self.events_of("stage.dispatched"), [])
        changes = [
            item.payload
            for item in self.events_of("run.state.changed")
            if item.payload.get("to") in ("cancelling", "cancelled")
        ]
        self.assertTrue(changes)
        self.assertEqual(changes[-1]["to"], "cancelled")

    def test_cancel_not_effective_cancels_run_and_leaves_event(self):
        """这一轮仍以 completed 结束 → 落 run.cancel_not_effective，
        run 走 cancelling → cancelled，不再派发后续阶段。"""

        def fake_stage(**kwargs):
            # 模拟"一轮跑完了，期间来了取消请求"。
            self.request_cancel(kwargs["run_id"], reason="中途取消")
            return {
                "stage_id": new_id("stage"),
                "node_id": kwargs["node"].id,
                "attempt_id": new_id("attempt"),
                "status": "succeeded",
                "artifacts": [],
                "result_json": None,
                "readonly_level": None,
                "readonly_limitation": None,
                "mode_lock": None,
                "sync_ops": [],
                "cancel_effective": False,
                "cancel_not_effective": False,
            }

        original = runner_mod._run_stage
        runner_mod._run_stage = fake_stage
        try:
            result = self.run_workflow(max_stages=2)
        finally:
            runner_mod._run_stage = original

        self.assertEqual(result["status"], "cancelled")
        # 只跑了第一个阶段：不再派发后续阶段。
        self.assertEqual(len(result["stages"]), 1)
        events = self.events_of("run.cancel_not_effective")
        self.assertEqual(len(events), 1)
        payload = events[0].payload
        self.assertEqual(payload["run_id"], result["run_id"])
        self.assertEqual(payload["turn_status"], "completed")
        self.assertTrue(payload["stage_id"])
        self.assertTrue(payload["attempt_id"])
        reasons = [
            item.payload.get("reason") or ""
            for item in self.events_of("run.state.changed")
            if item.payload.get("to") == "cancelled"
        ]
        self.assertTrue(reasons)
        self.assertIn("取消未生效", reasons[-1])

    def test_attempt_reports_cancel_not_effective_flag(self):
        """工头把"取消未生效"这个结论传给上层（不再派发后续阶段）。"""

        def fake_stage(**kwargs):
            return {
                "stage_id": new_id("stage"),
                "node_id": kwargs["node"].id,
                "attempt_id": new_id("attempt"),
                "status": "succeeded",
                "artifacts": [],
                "result_json": None,
                "readonly_level": None,
                "readonly_limitation": None,
                "mode_lock": None,
                "sync_ops": [],
                "cancel_effective": False,
                "cancel_not_effective": True,
            }

        original = runner_mod._run_stage
        runner_mod._run_stage = fake_stage
        try:
            result = self.run_workflow(max_stages=2)
        finally:
            runner_mod._run_stage = original

        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(len(result["stages"]), 1)
        reasons = [
            item.payload.get("reason") or ""
            for item in self.events_of("run.state.changed")
            if item.payload.get("to") == "cancelled"
        ]
        self.assertIn("取消未生效", reasons[-1])

    def test_turn_cancelled_cancels_attempt_stage_and_run(self):
        """取消生效：这一轮以 cancelled 结束 → Attempt 走 cancelling → ended，
        Stage 置 cancelled，Run 走 cancelling → cancelled。

        用一个假 harness（不跑真实 Kimi）：session/prompt 直接回
        stopReason=cancelled。
        """
        fake_dir = os.path.join(self.tmp, "bin")
        os.makedirs(fake_dir, exist_ok=True)
        fake_path = os.path.join(fake_dir, "kimi")
        with open(fake_path, "w", encoding="utf-8") as handle:
            handle.write(FAKE_CANCELLED_HARNESS.lstrip("\n"))
        os.chmod(fake_path, 0o755)

        old_path = os.environ.get("PATH", "")
        os.environ["PATH"] = fake_dir + os.pathsep + old_path
        try:
            result = self.run_workflow(max_stages=1, inputs={"brief": "写个方案"})
        finally:
            os.environ["PATH"] = old_path

        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(len(result["stages"]), 1)
        stage_info = result["stages"][0]
        self.assertEqual(stage_info["status"], "cancelled")
        self.assertEqual(stage_info["end_reason"], "cancelled")

        store = self.open_store()
        try:
            state = StateStore(store)
            stage = state.get_stage(stage_info["stage_id"])
            attempt = state.get_attempt(stage_info["attempt_id"])
            run = state.get_run(result["run_id"])
        finally:
            store.close()
        self.assertEqual(stage["state"], "cancelled")
        self.assertEqual(attempt["state"], "ended")
        self.assertEqual(attempt["end_reason"], "cancelled")
        self.assertEqual(run["state"], "cancelled")

    def test_run_id_parameter_is_used(self):
        result = self.run_workflow(run_id="run_given", max_stages=0)
        self.assertEqual(result["run_id"], "run_given")
        store = self.open_store()
        try:
            run = StateStore(store).get_run("run_given")
        finally:
            store.close()
        self.assertEqual(run["run_id"], "run_given")

    def test_run_id_none_generates_one(self):
        result = self.run_workflow(max_stages=0)
        self.assertTrue(result["run_id"].startswith("run_"))
        self.assertNotEqual(result["run_id"], "run_given")


# --------------------------------------------------------------------------
# HTTP 薄壳
# --------------------------------------------------------------------------
class HttpServiceCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-http-")
        self.fx = Fixture(self.tmp)
        self.server = ControlPlaneServer(self.fx.control, host="127.0.0.1", port=0)
        self.port = self.server.port
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        try:
            self.server.shutdown()
            self.server.server_close()
        except Exception:
            pass
        self.fx.close()

    def url(self, path):
        return "http://127.0.0.1:%d%s" % (self.port, path)

    def post(self, path, payload):
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.url(path), data=body, headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8")
            try:
                return exc.code, json.loads(raw)
            except ValueError:
                return exc.code, {"raw": raw}

    def get(self, path):
        try:
            with urllib.request.urlopen(self.url(path), timeout=10) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8")
            try:
                return exc.code, json.loads(raw)
            except ValueError:
                return exc.code, {"raw": raw}

    def test_binds_loopback_only(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        # 127.0.0.1 上连得上。
        sock = socket.socket()
        sock.settimeout(5)
        try:
            sock.connect(("127.0.0.1", self.port))
        finally:
            sock.close()

    def test_health(self):
        status, payload = self.get("/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["host"], "127.0.0.1")

    def test_propose_over_http(self):
        request = self.fx.request()
        status, payload = self.post(
            "/api/commands",
            {"actor": {"type": "cli", "id": "xu"}, "request": request},
        )
        self.assertEqual(status, 200)
        self.assertEqual(payload["code"], "proposed")
        command_id = request["command_id"]
        status, payload = self.get("/api/commands/" + command_id)
        self.assertEqual(status, 200)
        self.assertEqual(payload["command"]["command_id"], command_id)

    def test_write_endpoint_requires_actor(self):
        status, payload = self.post("/api/commands", {"request": self.fx.request()})
        self.assertEqual(status, 400)
        self.assertEqual(payload["code"], "invalid_request")

    def test_body_too_large_is_413(self):
        big = "x" * (MAX_BODY_BYTES + 1024)
        status, payload = self.post(
            "/api/commands",
            {
                "actor": {"type": "cli", "id": "xu"},
                "request": {"reason": big},
            },
        )
        self.assertEqual(status, 413)
        self.assertEqual(payload["code"], "payload_too_large")

    def test_assistant_approve_is_403(self):
        request = self.fx.request()
        out = self.fx.control.propose(request)
        approval_id = out["approval"]["approval_id"]
        status, payload = self.post(
            "/api/approvals/%s/approve" % approval_id,
            {"actor": {"type": "assistant", "id": "assistant:helper"}},
        )
        self.assertEqual(status, 403)
        self.assertEqual(payload["code"], "actor_not_human")
        denied = self.fx.events_of("command.denied")
        self.assertEqual(len(denied), 1)
        self.assertEqual(denied[0].payload["reason"], "actor_not_human")

    def test_reject_over_http(self):
        request = self.fx.request()
        out = self.fx.control.propose(request)
        approval_id = out["approval"]["approval_id"]
        status, payload = self.post(
            "/api/approvals/%s/reject" % approval_id,
            {"actor": {"type": "human", "id": "alice"}},
        )
        self.assertEqual(status, 200)
        self.assertEqual(payload["code"], "rejected")

    def test_cancel_over_http(self):
        request = self.fx.request()
        self.fx.control.propose(request)
        status, payload = self.post(
            "/api/commands/%s/cancel" % request["command_id"],
            {"actor": {"type": "human", "id": "alice"}},
        )
        self.assertEqual(status, 200)
        self.assertEqual(payload["code"], "cancelled")


# --------------------------------------------------------------------------
# CLI：command 子命令
# --------------------------------------------------------------------------
class CliCommandCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-cli-")
        self.data = os.path.join(self.tmp, "data")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(ROOT, "platform", "cli.py")] + list(args),
            capture_output=True,
            text=True,
            timeout=60,
        )

    def test_serve_refuses_non_loopback_host(self):
        proc = self.cli(
            "command", "serve", "--data-dir", self.data, "--host", "0.0.0.0"
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("127.0.0.1", proc.stdout + proc.stderr)

    def test_serve_binds_loopback(self):
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        proc = subprocess.Popen(
            [
                sys.executable,
                os.path.join(ROOT, "platform", "cli.py"),
                "command",
                "serve",
                "--data-dir",
                self.data,
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            payload = None
            buffer = ""
            while payload is None:
                line = proc.stdout.readline()
                self.assertTrue(line, "serve 没有打印监听信息")
                buffer += line
                try:
                    payload = json.loads(buffer)
                except ValueError:
                    continue
            self.assertEqual(payload["host"], "127.0.0.1")
            self.assertEqual(payload["port"], port)
            # 端口确实在监听。
            client = socket.socket()
            client.settimeout(5)
            try:
                client.connect(("127.0.0.1", port))
            finally:
                client.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
            for stream in (proc.stdout, proc.stderr):
                try:
                    stream.close()
                except Exception:
                    pass

    def test_approve_over_cli(self):
        request = self.fx.request()
        out = self.fx.control.propose(request)
        approval_id = out["approval"]["approval_id"]
        proc = self.cli(
            "command",
            "approve",
            "--data-dir",
            self.data,
            "--approval",
            approval_id,
            "--actor-id",
            "alice",
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["code"], "granted")
        self.assertEqual(
            self.fx.commands.get(request["command_id"])["state"], "approved"
        )

    def test_propose_and_status_over_cli(self):
        request = self.fx.request()
        request_path = os.path.join(self.tmp, "request.json")
        with open(request_path, "w", encoding="utf-8") as handle:
            json.dump(request, handle, ensure_ascii=False)
        proc = self.cli(
            "command", "propose", "--data-dir", self.data, "--request", request_path
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["code"], "proposed")

        proc = self.cli(
            "command",
            "status",
            "--data-dir",
            self.data,
            "--command",
            request["command_id"],
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["command"]["state"], "proposed")


if __name__ == "__main__":
    unittest.main()
