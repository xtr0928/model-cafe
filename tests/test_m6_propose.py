#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""助手的提议通道与助手身份的验收测试（M6 契约第 4 节 / T2 任务书）。

运行：python3 tests/test_m6_propose.py

覆盖任务书验收栏要求的全部条目：
- L1（run.validate）→ next_step="auto_executed"，命令 executed，requester 是助手；
- L2（run.start）→ next_step="awaiting_human_approval"，命令停在 proposed，
  没有审批行被置 granted，没有执行；
- 白名单外的类型 → refused，**有** rejected 记录与 command.proposed／
  command.denied 两条事件；
- [assistant] 缺失或 enabled=false → assistant_disabled，不建命令；
- 助手身份 approve／reject → 被拒（actor_not_human）并落 command.denied；
- 助手提议后人类批准 → 命令可以执行（"助手提议、人类批准"这条链是通的）；
- expected_revision 由调用方给；给错时照 M5 既有口径（conflict）；
- 返回结构与 trust、requester 身份；
- 没有新增命令类型与事件类型；
- 人类／CLI 的 propose 行为没有被助手路径改掉（回归）。

所有产物都落在临时目录，不往工作区里写运行产物。
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from assistant.propose import (  # noqa: E402
    DEFAULT_ASSISTANT_NAME,
    load_assistant_config,
    propose_platform_command,
)
from control.commands import (  # noqa: E402
    FORBIDDEN,
    REGISTERED_REFUSED,
    RISK,
    CommandStore,
)
from control.revision import RevisionReader  # noqa: E402
from control.service import ASSISTANT_DEFAULT_ALLOW_COMMANDS, ControlPlane  # noqa: E402
from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner.state import StateStore  # noqa: E402

#: 能力档案目录（体检用）。
PROFILES_DIR = os.path.join(ROOT, "platform", "profiles")

#: 一个合法的示例工作流包（十项校验能过，体检也能过）。
EXAMPLE_PKG = os.path.join(ROOT, "examples", "flow-packages", "plan-then-review")

HUMAN = {"type": "human", "id": "alice"}
CLI = {"type": "cli", "id": "xu"}

#: 助手身份：type 固定 assistant，id 固定 "assistant:" + 名字。
ASSISTANT_NAME = "platform-helper"
ASSISTANT_ACTOR = {"type": "assistant", "id": "assistant:" + ASSISTANT_NAME}

#: 一个合法的 revision 形状（给错值时用它）。
REVISION = "sha256:" + "b" * 64
WRONG_REVISION = "sha256:" + "c" * 64

BINDING_TEXT = (
    "schema = 1\n"
    "\n"
    "[bind.writer]\n"
    'harness = "kimi"\n'
    "\n"
    "[bind.reviewer]\n"
    'harness = "kimi"\n'
)

#: M5 的 13 个事件类型（封闭清单，M5 第 9 节与 13.4）。
M5_EVENT_TYPES = frozenset(
    {
        "command.proposed",
        "command.approved",
        "command.denied",
        "command.executing",
        "command.executed",
        "command.failed",
        "command.expired",
        "command.conflict",
        "command.cancelled",
        "approval.granted",
        "approval.denied",
        "run.cancel_requested",
        "run.cancel_not_effective",
    }
)

#: M6 新增的 8 个事件类型（封闭清单，M6 契约第 7 节）。
M6_EVENT_TYPES = frozenset(
    {
        "assistant.session.started",
        "assistant.session.ended",
        "assistant.tool.called",
        "assistant.tool.denied",
        "assistant.command.proposed",
        "agent.guidance.queued",
        "agent.guidance.injected",
        "agent.guidance.rejected",
    }
)

#: M6 之后的事件类型总清单（21 个，封闭）。
CLOSED_EVENT_TYPES = M5_EVENT_TYPES | M6_EVENT_TYPES

#: next_step 的封闭取值。
NEXT_STEPS = frozenset({"auto_executed", "awaiting_human_approval", "refused"})

#: 返回给助手的结构（任务书第 1 节照抄的八个键）。
ASSISTANT_VIEW_KEYS = frozenset(
    {
        "command_id",
        "action_hash",
        "risk",
        "state",
        "next_step",
        "reason",
        "explanation",
        "trust",
    }
)


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


class Fixture(object):
    """一套控制面夹具：事件中心、控制面、工作流包、绑定、项目目录。"""

    def __init__(self, tmp, *, assistant=True, enabled=True, allow=None,
                 name=ASSISTANT_NAME):
        self.tmp = tmp
        self.data = os.path.join(tmp, "data")
        self.store = EventStore(self.data)
        self.commands = CommandStore(self.store)
        self.revision = RevisionReader(self.store, self.data)

        config = None
        if assistant:
            config = {
                "enabled": enabled,
                "name": name,
                "allow_commands": (
                    list(allow)
                    if allow is not None
                    else list(ASSISTANT_DEFAULT_ALLOW_COMMANDS)
                ),
                "source": "test",
            }
        self.assistant_config = config
        self.control = ControlPlane(self.store, self.data, assistant_config=config)

        self.pkg = os.path.join(tmp, "plan-then-review")
        shutil.copytree(EXAMPLE_PKG, self.pkg)
        self.binding = write_text(os.path.join(tmp, "platform.toml"), BINDING_TEXT)
        self.project = os.path.join(tmp, "project")
        os.makedirs(self.project, exist_ok=True)

    # ---------- 参数 ----------

    def workflow_revision(self):
        return self.revision.workflow_revision(self.pkg, self.binding)

    def validate_params(self):
        return {
            "flow_pkg": self.pkg,
            "project": self.project,
            "binding_path": self.binding,
            "profiles_dir": PROFILES_DIR,
        }

    def start_params(self):
        return {
            "flow_pkg": self.pkg,
            "project": self.project,
            "data_dir": self.data,
            "binding_path": self.binding,
            "profiles_dir": PROFILES_DIR,
            "max_stages": 0,
        }

    # ---------- 读取 ----------

    def events_of(self, type_name):
        return [item for item in self.store.read() if item.type == type_name]

    def event_types(self):
        return [item.type for item in self.store.read()]

    def command_rows(self):
        rows = self.store._conn.execute(
            "SELECT * FROM commands ORDER BY created_at ASC, command_id ASC"
        ).fetchall()
        return [dict(row) for row in rows]

    def approval_rows(self):
        rows = self.store._conn.execute(
            "SELECT * FROM approvals ORDER BY created_at ASC"
        ).fetchall()
        return [dict(row) for row in rows]

    def run_rows(self):
        # runs 表是 StateStore 懒建的：还没有 run 时表根本不存在。
        try:
            rows = self.store._conn.execute("SELECT * FROM runs").fetchall()
        except Exception:  # noqa: BLE001
            return []
        return [dict(row) for row in rows]

    def close(self):
        try:
            self.store.close()
        except Exception:  # noqa: BLE001
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)


class BaseCase(unittest.TestCase):
    """共用的夹具与参数。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m6-propose-")
        self.fx = Fixture(self.tmp)

    def tearDown(self):
        self.fx.close()

    # ---------- 参数 ----------

    def workflow_revision(self):
        return self.fx.workflow_revision()

    def validate_params(self):
        return self.fx.validate_params()

    def start_params(self):
        return self.fx.start_params()

    # ---------- 调用助手通道 ----------

    def assistant_propose(self, **kwargs):
        params = {
            "type": "run.validate",
            "target": {"kind": "workflow", "id": "plan-then-review"},
            "parameters": self.validate_params(),
            "expected_revision": self.workflow_revision(),
            "reason": "助手提议：验收测试",
            "assistant_name": ASSISTANT_NAME,
        }
        params.update(kwargs)
        return propose_platform_command(self.fx.control, **params)


# --------------------------------------------------------------------------
# L1：自动放行
# --------------------------------------------------------------------------
class L1AutoExecuteCase(BaseCase):
    """助手提议 L1 → auto_executed，命令真的执行了。"""

    def test_l1_run_validate_is_auto_executed(self):
        out = self.assistant_propose()

        self.assertEqual(out["next_step"], "auto_executed")
        self.assertEqual(out["state"], "executed")
        self.assertEqual(out["risk"], "L1")
        self.assertEqual(out["trust"], "data")
        self.assertIsNone(out["reason"])
        self.assertTrue(out["explanation"])
        self.assertTrue(out["command_id"])
        self.assertTrue(out["action_hash"].startswith("sha256:"))

        # 命令记录：状态是 executed，身份是助手。
        command = self.fx.commands.get(out["command_id"])
        self.assertIsNotNone(command)
        self.assertEqual(command["state"], "executed")
        self.assertEqual(command["requester"], ASSISTANT_ACTOR)
        self.assertEqual(command["type"], "run.validate")
        self.assertEqual(command["risk"], "L1")

        # 事件：proposed → approved(auto) → executing → executed。
        types = self.fx.event_types()
        for expected in (
            "command.proposed",
            "command.approved",
            "command.executing",
            "command.executed",
        ):
            self.assertIn(expected, types)
        approved = self.fx.events_of("command.approved")[0]
        self.assertTrue(approved.payload["auto"])
        self.assertEqual(approved.payload["risk"], "L1")

        # L1 自动放行不写 approvals 表。
        self.assertEqual(self.fx.approval_rows(), [])

        # 返回里不许出现"已批准"这类说法。
        self.assertNotIn("已批准", json.dumps(out, ensure_ascii=False))


# --------------------------------------------------------------------------
# L2：停在 proposed，等人类批准
# --------------------------------------------------------------------------
class L2AwaitingApprovalCase(BaseCase):
    """助手提议 L2 → awaiting_human_approval，助手不批准也不执行。"""

    def test_l2_run_start_stops_at_proposed(self):
        out = self.assistant_propose(
            type="run.start", parameters=self.start_params()
        )

        self.assertEqual(out["next_step"], "awaiting_human_approval")
        self.assertEqual(out["state"], "proposed")
        self.assertEqual(out["risk"], "L2")
        self.assertEqual(out["trust"], "data")
        self.assertIsNone(out["reason"])

        command = self.fx.commands.get(out["command_id"])
        self.assertEqual(command["state"], "proposed")
        self.assertEqual(command["requester"], ASSISTANT_ACTOR)

        # 审批行是 pending，不是 granted。
        approvals = self.fx.approval_rows()
        self.assertEqual(len(approvals), 1)
        self.assertEqual(approvals[0]["state"], "pending")

        # 没有批准、没有执行：一条 executed／approved 事件都不许有。
        types = self.fx.event_types()
        self.assertNotIn("command.approved", types)
        self.assertNotIn("command.executing", types)
        self.assertNotIn("command.executed", types)
        self.assertNotIn("approval.granted", types)
        # run.start 没有被执行：一条 run 记录都没有。
        self.assertEqual(self.fx.run_rows(), [])

        # 返回里不许出现"已批准"这类说法。
        self.assertNotIn("已批准", json.dumps(out, ensure_ascii=False))


# --------------------------------------------------------------------------
# 白名单外：拒绝但要留痕
# --------------------------------------------------------------------------
class NotAllowedCase(BaseCase):
    """白名单外的类型：建 rejected 记录并落两条事件。"""

    def test_stage_retry_is_refused_with_records(self):
        out = self.assistant_propose(
            type="stage.retry",
            target={"kind": "stage", "id": "stg_1"},
            parameters={},
            expected_revision=REVISION,
        )

        self.assertEqual(out["next_step"], "refused")
        self.assertEqual(out["reason"], "assistant_not_allowed")
        self.assertEqual(out["state"], "rejected")
        self.assertEqual(out["trust"], "data")
        self.assertTrue(out["explanation"])

        # rejected 的命令记录留痕了。
        command = self.fx.commands.get(out["command_id"])
        self.assertIsNotNone(command)
        self.assertEqual(command["state"], "rejected")
        self.assertEqual(command["requester"], ASSISTANT_ACTOR)

        # 两条事件：command.proposed 与 command.denied。
        proposed = self.fx.events_of("command.proposed")
        denied = self.fx.events_of("command.denied")
        self.assertEqual(len(proposed), 1)
        self.assertEqual(len(denied), 1)
        self.assertEqual(denied[0].payload["reason"], "assistant_not_allowed")
        self.assertEqual(denied[0].payload["to_state"], "rejected")
        self.assertTrue(denied[0].payload.get("next_step"))

        # 没有审批行，也没有执行。
        self.assertEqual(self.fx.approval_rows(), [])
        self.assertNotIn("command.executed", self.fx.event_types())

    def test_l3_type_outside_allow_list_is_refused_with_records(self):
        out = self.assistant_propose(
            type="policy.update",
            target={"kind": "stage", "id": "stg_1"},
            parameters={},
            expected_revision=REVISION,
        )
        self.assertEqual(out["next_step"], "refused")
        self.assertTrue(out["reason"])
        self.assertEqual(out["state"], "rejected")
        command = self.fx.commands.get(out["command_id"])
        self.assertEqual(command["state"], "rejected")
        self.assertEqual(len(self.fx.events_of("command.proposed")), 1)
        self.assertEqual(len(self.fx.events_of("command.denied")), 1)

    def test_allow_list_is_read_from_config(self):
        """白名单由 [assistant].allow_commands 决定。"""
        fx = Fixture(self.tmp + "-2", allow=["run.start"])
        try:
            out = propose_platform_command(
                fx.control,
                type="run.validate",
                target={"kind": "workflow", "id": "plan-then-review"},
                parameters=fx.validate_params(),
                expected_revision=fx.workflow_revision(),
                reason="只准提议 run.start",
                assistant_name=ASSISTANT_NAME,
            )
            self.assertEqual(out["next_step"], "refused")
            self.assertEqual(out["reason"], "assistant_not_allowed")
            self.assertEqual(
                fx.commands.get(out["command_id"])["state"], "rejected"
            )
        finally:
            fx.close()


# --------------------------------------------------------------------------
# 助手不可用
# --------------------------------------------------------------------------
class AssistantDisabledCase(unittest.TestCase):
    """[assistant] 缺失或 enabled=false：不建命令。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m6-propose-off-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _assert_disabled(self, fx):
        out = propose_platform_command(
            fx.control,
            type="run.validate",
            target={"kind": "workflow", "id": "plan-then-review"},
            parameters=fx.validate_params(),
            expected_revision=fx.workflow_revision(),
            reason="助手不可用时提议",
            assistant_name=ASSISTANT_NAME,
        )
        self.assertEqual(
            out,
            {"ok": False, "code": "assistant_disabled", "next_step": "refused"},
        )
        # 不建命令，也不落事件。
        self.assertEqual(fx.command_rows(), [])
        self.assertEqual(fx.event_types(), [])

    def test_missing_assistant_section_creates_no_command(self):
        fx = Fixture(self.tmp, assistant=False)
        try:
            self._assert_disabled(fx)
        finally:
            fx.close()

    def test_disabled_assistant_creates_no_command(self):
        fx = Fixture(self.tmp, enabled=False)
        try:
            self._assert_disabled(fx)
        finally:
            fx.close()

    def test_platform_toml_without_assistant_section_is_disabled(self):
        """platform.toml 里没有 [assistant] 段 → 助手不可用。"""
        path = os.path.join(self.tmp, "platform.toml")
        write_text(path, "schema = 1\n")
        self.assertIsNone(load_assistant_config(path))

    def test_platform_toml_with_assistant_section_is_enabled(self):
        path = os.path.join(self.tmp, "platform.toml")
        write_text(
            path,
            "schema = 1\n\n[assistant]\nenabled = true\nname = \"helper\"\n",
        )
        config = load_assistant_config(path)
        self.assertTrue(config["enabled"])
        self.assertEqual(config["name"], "helper")
        self.assertEqual(
            list(config["allow_commands"]), list(ASSISTANT_DEFAULT_ALLOW_COMMANDS)
        )
        self.assertEqual(DEFAULT_ASSISTANT_NAME, "platform-helper")


# --------------------------------------------------------------------------
# 助手不能批准
# --------------------------------------------------------------------------
class AssistantCannotApproveCase(BaseCase):
    """助手身份 approve／reject 一律被拒，并落 command.denied。"""

    def _pending_approval(self):
        out = self.assistant_propose(
            type="run.start", parameters=self.start_params()
        )
        approvals = self.fx.approval_rows()
        self.assertEqual(len(approvals), 1)
        self.assertEqual(approvals[0]["state"], "pending")
        return out, approvals[0]["approval_id"]

    def test_assistant_approve_is_refused(self):
        out, approval_id = self._pending_approval()
        result = self.fx.control.approve(approval_id, actor=dict(ASSISTANT_ACTOR))
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "actor_not_human")

        # 命令没被批准，也没被执行。
        self.assertEqual(
            self.fx.commands.get(out["command_id"])["state"], "proposed"
        )
        self.assertEqual(self.fx.approval_rows()[0]["state"], "pending")
        self.assertNotIn("command.executed", self.fx.event_types())

        denied = self.fx.events_of("command.denied")
        self.assertEqual(len(denied), 1)
        self.assertEqual(denied[0].payload["reason"], "actor_not_human")

    def test_assistant_reject_is_refused(self):
        out, approval_id = self._pending_approval()
        result = self.fx.control.reject(approval_id, actor=dict(ASSISTANT_ACTOR))
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "actor_not_human")

        self.assertEqual(
            self.fx.commands.get(out["command_id"])["state"], "proposed"
        )
        self.assertEqual(self.fx.approval_rows()[0]["state"], "pending")
        denied = self.fx.events_of("command.denied")
        self.assertEqual(len(denied), 1)
        self.assertEqual(denied[0].payload["reason"], "actor_not_human")


# --------------------------------------------------------------------------
# 人类批准助手提议的命令
# --------------------------------------------------------------------------
class HumanApprovesAssistantCommandCase(BaseCase):
    """助手提议、人类批准 → 命令可以执行。"""

    def test_human_can_approve_assistant_proposal(self):
        out = self.assistant_propose(
            type="run.start", parameters=self.start_params()
        )
        self.assertEqual(out["next_step"], "awaiting_human_approval")
        command_id = out["command_id"]
        approval_id = self.fx.approval_rows()[0]["approval_id"]

        granted = self.fx.control.approve(approval_id, actor=dict(HUMAN))
        self.assertTrue(granted["ok"])
        self.assertEqual(granted["code"], "granted")

        result = self.fx.control.execute(command_id)
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "executed")
        run_id = result["result"]["run_id"]
        self.assertTrue(run_id.startswith("run_"))
        self.assertEqual(
            self.fx.commands.get(command_id)["state"], "executed"
        )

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


# --------------------------------------------------------------------------
# expected_revision 由调用方给
# --------------------------------------------------------------------------
class ExpectedRevisionCase(BaseCase):
    """助手不许自己算 revision；给错时照 M5 既有口径。"""

    def test_stored_revision_is_exactly_what_caller_gave(self):
        revision = self.workflow_revision()
        out = self.assistant_propose(expected_revision=revision)
        command = self.fx.commands.get(out["command_id"])
        self.assertEqual(command["expected_revision"], revision)

    def test_wrong_revision_conflicts_for_l1(self):
        out = self.assistant_propose(expected_revision=WRONG_REVISION)
        self.assertEqual(out["next_step"], "refused")
        self.assertEqual(out["state"], "conflict")
        self.assertEqual(out["reason"], "revision_conflict")
        command = self.fx.commands.get(out["command_id"])
        self.assertEqual(command["state"], "conflict")
        self.assertNotIn("command.executed", self.fx.event_types())

    def test_wrong_revision_conflicts_when_executed_for_l2(self):
        out = self.assistant_propose(
            type="run.start",
            parameters=self.start_params(),
            expected_revision=WRONG_REVISION,
        )
        # L2 停在 proposed：revision 是执行前才查的。
        self.assertEqual(out["next_step"], "awaiting_human_approval")
        command_id = out["command_id"]
        approval_id = self.fx.approval_rows()[0]["approval_id"]
        self.fx.control.approve(approval_id, actor=dict(HUMAN))
        result = self.fx.control.execute(command_id)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "conflict")
        self.assertEqual(result["reason"], "revision_conflict")
        self.assertEqual(
            self.fx.commands.get(command_id)["state"], "conflict"
        )
        self.assertNotIn("command.executed", self.fx.event_types())

    def test_missing_revision_is_refused_without_command(self):
        """助手不许自己补一个 revision：给不出就是给不出。"""
        out = self.assistant_propose(expected_revision=None)
        self.assertEqual(out["next_step"], "refused")
        self.assertEqual(out["reason"], "invalid_request")
        self.assertIsNone(out["command_id"])
        self.assertEqual(self.fx.command_rows(), [])
        self.assertEqual(self.fx.event_types(), [])


# --------------------------------------------------------------------------
# 返回结构与身份
# --------------------------------------------------------------------------
class AssistantViewCase(BaseCase):
    """返回给助手的结构与助手身份。"""

    def test_view_has_all_keys_for_every_next_step(self):
        views = [
            self.assistant_propose(),
            self.assistant_propose(
                type="run.start", parameters=self.start_params()
            ),
            self.assistant_propose(
                type="stage.retry",
                target={"kind": "stage", "id": "stg_1"},
                parameters={},
                expected_revision=REVISION,
            ),
        ]
        for view in views:
            self.assertEqual(set(view.keys()), set(ASSISTANT_VIEW_KEYS))
            self.assertEqual(view["trust"], "data")
            self.assertIn(view["next_step"], NEXT_STEPS)
            self.assertTrue(view["explanation"])
            self.assertNotIn("已批准", json.dumps(view, ensure_ascii=False))

    def test_requester_is_assistant(self):
        out = self.assistant_propose()
        command = self.fx.commands.get(out["command_id"])
        self.assertEqual(command["requester"]["type"], "assistant")
        self.assertEqual(
            command["requester"]["id"], "assistant:" + ASSISTANT_NAME
        )
        proposed = self.fx.events_of("command.proposed")[0]
        self.assertEqual(proposed.payload["requester"], ASSISTANT_ACTOR)
        self.assertEqual(proposed.actor["type"], "assistant")

    def test_assistant_name_follows_config(self):
        fx = Fixture(self.tmp + "-2", name="kimi-helper")
        try:
            out = propose_platform_command(
                fx.control,
                type="run.validate",
                target={"kind": "workflow", "id": "plan-then-review"},
                parameters=fx.validate_params(),
                expected_revision=fx.workflow_revision(),
                reason="换个名字",
                assistant_name=None,
            )
            command = fx.commands.get(out["command_id"])
            self.assertEqual(
                command["requester"], {"type": "assistant", "id": "assistant:kimi-helper"}
            )
        finally:
            fx.close()


# --------------------------------------------------------------------------
# 没有新增命令类型与事件类型
# --------------------------------------------------------------------------
class NoNewTypesCase(BaseCase):
    """事件类型与命令类型都不许越出封闭清单。"""

    def test_event_types_are_in_the_closed_list(self):
        # 一条 L1、一条 L2、一条白名单外、再让助手试着批准一次。
        self.assistant_propose()
        out = self.assistant_propose(
            type="run.start", parameters=self.start_params()
        )
        self.assistant_propose(
            type="stage.retry",
            target={"kind": "stage", "id": "stg_1"},
            parameters={},
            expected_revision=REVISION,
        )
        self.fx.control.approve(
            self.fx.approval_rows()[0]["approval_id"], actor=dict(ASSISTANT_ACTOR)
        )

        seen = set(self.fx.event_types())
        self.assertTrue(seen)
        self.assertEqual(seen - CLOSED_EVENT_TYPES, set())

    def test_command_types_are_registered(self):
        self.assistant_propose()
        self.assistant_propose(
            type="stage.retry",
            target={"kind": "stage", "id": "stg_1"},
            parameters={},
            expected_revision=REVISION,
        )
        known = set(RISK) | set(REGISTERED_REFUSED) | set(FORBIDDEN)
        for row in self.fx.command_rows():
            self.assertIn(row["type"], known)


# --------------------------------------------------------------------------
# 回归：人类／CLI 的 propose 行为没被改
# --------------------------------------------------------------------------
class HumanCliRegressionCase(BaseCase):
    """助手路径不许改掉人类与 CLI 的行为。"""

    def test_cli_l2_still_proposes_with_pending_approval(self):
        request = {
            "command_id": "cmd_cli_01",
            "type": "run.start",
            "target": {"kind": "workflow", "id": "plan-then-review"},
            "params": self.start_params(),
            "expected_revision": self.workflow_revision(),
            "requester": dict(CLI),
            "dry_run": False,
            "reason": "CLI 提议",
        }
        out = self.fx.control.propose(request)
        self.assertEqual(out["code"], "proposed")
        self.assertEqual(out["command"]["state"], "proposed")
        self.assertEqual(out["command"]["requester"], CLI)
        self.assertEqual(self.fx.approval_rows()[0]["state"], "pending")

    def test_cli_l1_still_auto_executes(self):
        request = {
            "command_id": "cmd_cli_02",
            "type": "run.validate",
            "target": {"kind": "workflow", "id": "plan-then-review"},
            "params": self.validate_params(),
            "expected_revision": self.workflow_revision(),
            "requester": dict(CLI),
            "dry_run": False,
            "reason": "CLI 提议",
        }
        out = self.fx.control.propose(request)
        self.assertEqual(out["code"], "executed")
        self.assertEqual(out["command"]["state"], "executed")

    def test_cli_refused_type_keeps_its_own_reason(self):
        """CLI 提议登记但拒绝执行的类型：理由仍是 not_implemented，
        不是助手路径的 assistant_not_allowed。"""
        request = {
            "command_id": "cmd_cli_03",
            "type": "stage.retry",
            "target": {"kind": "stage", "id": "stg_1"},
            "params": {},
            "expected_revision": REVISION,
            "requester": dict(CLI),
            "dry_run": False,
            "reason": "CLI 提议",
        }
        out = self.fx.control.propose(request)
        self.assertEqual(out["code"], "rejected")
        self.assertEqual(out["reason"], "not_implemented")
        self.assertEqual(out["command"]["state"], "rejected")
        denied = self.fx.events_of("command.denied")
        self.assertEqual(len(denied), 1)
        self.assertEqual(denied[0].payload["reason"], "not_implemented")


# --------------------------------------------------------------------------
# MCP 服务器里的注册
# --------------------------------------------------------------------------
class McpRegistrationCase(BaseCase):
    """propose_platform_command 在 MCP 服务器里的注册与派发。"""

    def setUp(self):
        super().setUp()
        import importlib.util

        path = os.path.join(ROOT, "platform", "mcp", "assistant_server.py")
        spec = importlib.util.spec_from_file_location(
            "cafe_assistant_server", path
        )
        self.server = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.server)
        self._saved_channel = self.server.WRITE_CHANNEL

    def tearDown(self):
        self.server.WRITE_CHANNEL = self._saved_channel
        super().tearDown()

    def _args(self):
        return {
            "type": "run.validate",
            "target": {"kind": "workflow", "id": "plan-then-review"},
            "parameters": self.validate_params(),
            "expected_revision": self.workflow_revision(),
            "reason": "MCP 提议",
        }

    def test_write_tool_is_listed_when_assistant_enabled(self):
        self.server.WRITE_CHANNEL = self.server.WriteChannel(
            self.fx.control, ASSISTANT_NAME
        )
        names = [tool["name"] for tool in self.server.all_tools()]
        self.assertIn("propose_platform_command", names)
        self.assertEqual(len(names), 13)

        tool = self.server.find_tool("propose_platform_command")
        self.assertIsNotNone(tool)
        description = tool["description"]
        self.assertIn("只生成计划，不直接执行", description)
        self.assertIn("人类在独立会话里批准", description)
        self.assertIn("助手不能批准任何命令", description)
        self.assertEqual(
            sorted(tool["inputSchema"]["required"]),
            ["expected_revision", "parameters", "reason", "target", "type"],
        )

    def test_write_tool_call_goes_through_the_assistant_path(self):
        self.server.WRITE_CHANNEL = self.server.WriteChannel(
            self.fx.control, ASSISTANT_NAME
        )
        ok, payload = self.server.call_tool(
            None, "propose_platform_command", self._args()
        )
        self.assertTrue(ok)
        self.assertEqual(payload["next_step"], "auto_executed")
        self.assertEqual(payload["trust"], "data")
        self.assertEqual(payload["state"], "executed")
        command = self.fx.commands.get(payload["command_id"])
        self.assertEqual(command["requester"], ASSISTANT_ACTOR)

    def test_server_registers_the_write_tool_over_stdio(self):
        """真起一次 MCP 进程：tools/list 有 13 个工具，tools/call 能提议。"""
        # 注意：别覆盖夹具的绑定文件（<tmp>/platform.toml），改了它 revision 就对不上。
        toml_path = os.path.join(self.fx.tmp, "assistant-platform.toml")
        write_text(
            toml_path,
            "schema = 1\n\n[assistant]\nenabled = true\n"
            'name = "platform-helper"\n',
        )
        proc = subprocess.Popen(
            [
                sys.executable,
                os.path.join(ROOT, "platform", "mcp", "assistant_server.py"),
                "--data-dir",
                self.fx.data,
                "--platform-toml",
                toml_path,
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )

        def call(msg):
            proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
            proc.stdin.flush()
            line = proc.stdout.readline()
            self.assertTrue(line, "服务器没有回应")
            return json.loads(line)

        try:
            call(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {"protocolVersion": "2025-06-18"},
                }
            )
            listed = call({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            names = [tool["name"] for tool in listed["result"]["tools"]]
            self.assertEqual(len(names), 13)
            self.assertIn("propose_platform_command", names)

            called = call(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {
                        "name": "propose_platform_command",
                        "arguments": self._args(),
                    },
                }
            )
            payload = called["result"]["structuredContent"]
            self.assertEqual(payload["next_step"], "auto_executed")
            self.assertEqual(payload["trust"], "data")
            command = self.fx.commands.get(payload["command_id"])
            self.assertEqual(command["requester"], ASSISTANT_ACTOR)
        finally:
            try:
                proc.stdin.close()
                proc.stdout.close()
                proc.terminate()
                proc.wait(timeout=10)
            except Exception:  # noqa: BLE001
                pass

    def test_without_assistant_the_write_tool_is_not_listed(self):
        self.server.WRITE_CHANNEL = None
        names = [tool["name"] for tool in self.server.all_tools()]
        self.assertNotIn("propose_platform_command", names)
        self.assertEqual(len(names), 12)

        ok, payload = self.server.call_tool(
            None, "propose_platform_command", self._args()
        )
        self.assertFalse(ok)
        # M6 契约第 4 节规定助手不可用的返回结构就是这四个键；
        # 助手据此判断「这条路没开」，不用去猜错误类别。
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["code"], "assistant_disabled")
        self.assertEqual(payload["next_step"], "refused")
        self.assertIn("助手不可用", payload["explanation"])
        self.assertEqual(payload["trust"], "data")
        # 没建命令。
        self.assertEqual(self.fx.command_rows(), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
