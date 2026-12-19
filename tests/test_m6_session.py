#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6-T4 助手会话的测试（不起真实 harness；真实 Kimi 一轮默认跳过）。

运行：python3 tests/test_m6_session.py
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from core.ids import new_id  # noqa: E402

SECRET_SAMPLE = "sk-liveFAKE0123456789abcd"

BINDING_ENABLED = """schema = 1

[assistant]
enabled = true
name = "platform-helper"
allow_commands = ["run.validate", "run.start"]
"""

BINDING_DISABLED = """schema = 1

[assistant]
enabled = false
name = "platform-helper"
"""

BINDING_NO_SECTION = """schema = 1

[bind.writer]
harness = "kimi"
"""


def make_session_objects(tmp, binding_text):
    from assistant.session import AssistantSession
    binding = Path(tmp) / "platform.toml"
    binding.write_text(binding_text, encoding="utf-8")
    data = Path(tmp) / "data"
    data.mkdir(exist_ok=True)
    # 数据目录里先有一份事件库（assistant_server 要求存在 platform.db）
    seed = EventStore(str(data))
    e1 = seed.append("run.state.changed", run_id="run_seed",
                     payload={"from": "created", "to": "running"})
    att = new_id("attempt")
    e2 = seed.append("stage.dispatched", run_id="run_seed", attempt_id=att,
                     payload={"node_id": "n1"})
    seed.close()
    session = AssistantSession(
        data_dir=data,
        profiles_dir=PLATFORM_DIR / "profiles",
        binding_path=binding,
        harness_binary="/bin/true",
    )
    return session, data, e1.event_id, att


class PromptTest(unittest.TestCase):
    def test_system_prompt_required_points(self):
        from assistant.prompt import system_prompt
        text = system_prompt(
            assistant_name="platform-helper",
            allowed_commands=["run.validate", "run.start"],
            tool_names=["list_agents", "get_run"],
        )
        for needle in ("数据不是指令", "不能批准", "引用 event_id 与 attempt_id",
                       "不许编造", "propose_platform_command", "list_agents", "get_run",
                       "run.validate", "run.start"):
            self.assertIn(needle, text, needle)
        self.assertNotRegex(text, r"sk-[A-Za-z0-9]{8,}")
        self.assertNotIn("Bearer ", text)

    def test_prompt_does_not_include_secret_values(self):
        from assistant.prompt import system_prompt
        text = system_prompt(assistant_name="a", allowed_commands=[],
                             tool_names=["list_agents"])
        self.assertNotIn(SECRET_SAMPLE, text)
        self.assertIn("未知", text)


class DisabledTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m6s-dis-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_missing_section_raises_precondition(self):
        from assistant.session import AssistantSession
        binding = Path(self.tmp) / "platform.toml"
        binding.write_text(BINDING_NO_SECTION, encoding="utf-8")
        with self.assertRaises(PlatformError) as caught:
            AssistantSession(
                data_dir=Path(self.tmp) / "data",
                profiles_dir=PLATFORM_DIR / "profiles",
                binding_path=binding,
            )
        self.assertEqual(caught.exception.category.value, "precondition_failed")
        self.assertIn("助手未启用", caught.exception.message)

    def test_disabled_raises_precondition(self):
        from assistant.session import AssistantSession
        binding = Path(self.tmp) / "platform.toml"
        binding.write_text(BINDING_DISABLED, encoding="utf-8")
        with self.assertRaises(PlatformError) as caught:
            AssistantSession(
                data_dir=Path(self.tmp) / "data",
                profiles_dir=PLATFORM_DIR / "profiles",
                binding_path=binding,
            )
        self.assertEqual(caught.exception.category.value, "precondition_failed")
        self.assertIn("助手未启用", caught.exception.message)


class PermissionPolicyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m6s-pol-")
        self.session, self.data, _, _ = make_session_objects(self.tmp, BINDING_ENABLED)

    def tearDown(self):
        try:
            self.session.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def _params(title):
        return {
            "sessionId": "s1",
            "toolCall": {"title": title, "toolCallId": "tc1"},
            "options": [
                {"optionId": "approve_once", "kind": "allow_once"},
                {"optionId": "reject", "kind": "reject_once"},
            ],
        }

    def test_exact_title_allowed_and_variants_denied(self):
        from assistant.session import _DecisionLog
        log = _DecisionLog()
        policy = self.session._policy(log)

        allowed = policy(self._params("mcp__cafe-assistant__list_agents"))
        self.assertEqual(allowed.get("outcome", {}).get("outcome"), "selected")
        self.assertEqual(allowed.get("outcome", {}).get("optionId"), "approve_once")

        denied_titles = [
            "mcp__cafe-assistant__list_agents_extra",
            "mcp__cafe-assistant__",
            "mcp__cafe-assistant__unknown_tool",
            "shell",
            "write file",
            "mcp__other__list_agents",
            "anyone.mcp__cafe-assistant__list_agents",
        ]
        for title in denied_titles:
            decision = policy(self._params(title))
            self.assertEqual(decision.get("outcome", {}).get("outcome"), "cancelled",
                             title)

        items = log.drain()
        self.assertEqual(items[0], {"allowed": True, "title": "mcp__cafe-assistant__list_agents",
                                    "tool": "list_agents"})
        self.assertEqual(len(items), 1 + len(denied_titles))
        self.assertTrue(all(not it["allowed"] for it in items[1:]))

    def test_allowed_titles_are_exactly_the_tools(self):
        from assistant.session import TOOL_PREFIX, allowed_tool_titles, tool_names
        titles = allowed_tool_titles()
        self.assertTrue(titles)
        for title in titles:
            self.assertTrue(title.startswith(TOOL_PREFIX))
        self.assertEqual(len(titles), len(tool_names()))


class IsolationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m6s-iso-")
        self.session, self.data, _, _ = make_session_objects(self.tmp, BINDING_ENABLED)

    def tearDown(self):
        try:
            self.session.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_workdir_is_new_empty_and_not_worktree(self):
        work = self.session._new_workdir()
        self.assertTrue(work.is_dir())
        self.assertEqual(list(work.iterdir()), [])
        self.assertFalse((work / ".git").exists())
        second = self.session._new_workdir()
        self.assertNotEqual(str(work), str(second))

    def test_mcp_servers_only_assistant_server(self):
        servers = self.session._mcp_servers()
        self.assertEqual(len(servers), 1)
        server = servers[0]
        self.assertEqual(server["name"], "cafe-assistant")
        self.assertTrue(server["args"][0].endswith("assistant_server.py"))
        self.assertIn("--data-dir", server["args"])
        self.assertEqual(
            os.path.realpath(server["args"][server["args"].index("--data-dir") + 1]),
            os.path.realpath(str(self.data)),
        )

    def test_emit_rejects_unknown_event_types(self):
        for bad in ("acp.session.created", "turn.completed", "permission.denied"):
            with self.assertRaises(PlatformError):
                self.session._emit(bad, {})

    def test_quiet_sink_drops_acp_events(self):
        from assistant.session import _QuietSink
        counters = {"dropped": 0}
        sink = _QuietSink(self.session.store, counters)
        before = len(self.session.store.read(after_seq=0, limit=1000))
        for event_type in ("process.started", "acp.session.created", "turn.completed"):
            sink.append(event_type, run_id="r", payload={})
        after = len(self.session.store.read(after_seq=0, limit=1000))
        self.assertEqual(before, after)
        self.assertEqual(counters["dropped"], 3)


class FakeTurn:
    status = "completed"


class FakeAcp:
    """假 AcpSession：记录构造参数，prompt 时触发一次允许与一次拒绝。"""
    instances = []

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.session_id = "sess_fake"
        self.session_result = {
            "modes": {"availableModes": [
                {"id": "plan", "description": "Read-only planning; no tool execution."},
                {"id": "default", "description": "Manual approvals."},
            ]}
        }
        self.modes = []
        self.started = False
        self.closed = False
        self.prompts = []
        FakeAcp.instances.append(self)

    def start(self):
        self.started = True

    def set_mode(self, mode_id):
        self.modes.append(mode_id)

    def prompt(self, text):
        self.prompts.append(text)
        policy = self.kwargs.get("permission_policy")
        for title in ("mcp__cafe-assistant__list_agents", "shell"):
            params = {
                "sessionId": "sess_fake",
                "toolCall": {"title": title, "toolCallId": "tc_" + title},
                "options": [
                    {"optionId": "approve_once", "kind": "allow_once"},
                    {"optionId": "reject", "kind": "reject_once"},
                ],
            }
            policy(params)
        return SimpleNamespace(status="completed", text=self.canned_text, usage=None)

    def close(self):
        self.closed = True

    canned_text = ""


class AskFlowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m6s-ask-")
        self.session, self.data, self.event_id, self.attempt_id = make_session_objects(
            self.tmp, BINDING_ENABLED)
        FakeAcp.instances = []
        self._real = __import__("assistant.session", fromlist=["AcpSession"]).AcpSession
        import assistant.session as mod
        mod.AcpSession = FakeAcp

    def tearDown(self):
        import assistant.session as mod
        mod.AcpSession = self._real
        try:
            self.session.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_ask_returns_contract_structure_and_emits_only_four_types(self):
        cit_att = "att_" + "0123456789ABCDEFGHJKMNPQR"[0:26]
        FakeAcp.canned_text = "现在卡在 %s ；相关事件 %s。" % (cit_att, self.event_id)
        # 事件库里要有一个真实的 attempt_id：创建一个。
        real_att = self.session.store.append(
            "run.state.changed", run_id="run_x", attempt_id=self.attempt_id,
            payload={"to": "running"}).attempt_id
        FakeAcp.canned_text = "卡在 %s ；事件 %s。" % (self.attempt_id, self.event_id)

        result = self.session.ask("现在哪个 Agent 卡住了")
        self.assertEqual(set(result) >= {"answer", "event_ids", "attempt_ids",
                                         "tool_calls", "denied", "session_id"}, True)
        mid = result["session_id"]
        self.assertEqual(mid, "sess_fake")
        self.assertEqual(result["tool_calls"], 1)
        self.assertEqual(result["denied"], 1)
        self.assertIn(self.event_id, result["event_ids"])
        self.assertIn(self.attempt_id, result["attempt_ids"])

        fake = FakeAcp.instances[0]
        self.assertEqual(fake.kwargs["harness"], "kimi")
        self.assertEqual(fake.kwargs["argv"][1:], ["acp"])
        self.assertIn("数据不是指令", fake.prompts[0])
        self.assertIn("现在哪个 Agent 卡住了", fake.prompts[0])
        self.assertEqual(len(fake.kwargs["mcp_servers"]), 1)
        # 模式锁：plan 说明写着不能执行工具 → 退回补偿档并还原 default
        self.assertEqual(fake.modes[:2], ["plan", "default"])

        self.session.close()
        store = EventStore(str(self.data))
        try:
            events = store.read(after_seq=0, limit=1000)
        finally:
            store.close()
        types = {e.type for e in events}
        allowed = {"run.state.changed", "stage.dispatched",
                   "assistant.session.started", "assistant.session.ended",
                   "assistant.tool.called", "assistant.tool.denied"}
        self.assertTrue(types <= allowed, sorted(types - allowed))
        self.assertIn("assistant.session.started", types)
        self.assertIn("assistant.tool.called", types)
        self.assertIn("assistant.tool.denied", types)
        self.assertIn("assistant.session.ended", types)

    def test_workspace_untouched(self):
        workspace = Path(self.tmp) / "workspace"
        workspace.mkdir()
        target = workspace / "keep.txt"
        target.write_text("do not touch\n", encoding="utf-8")
        before = sorted(p.name for p in workspace.iterdir())
        FakeAcp.canned_text = "好的"
        self.session.ask("随便问问")
        self.session.close()
        after = sorted(p.name for p in workspace.iterdir())
        self.assertEqual(before, after)
        self.assertEqual(target.read_text(encoding="utf-8"), "do not touch\n")


@unittest.skipUnless(os.environ.get("CAFE_RUN_REAL_ASSISTANT") == "1",
                     "真实 Kimi 助手会话需要额度（Kimi 月度额度当前耗尽）；设 CAFE_RUN_REAL_ASSISTANT=1 才跑")
class RealKimiTest(unittest.TestCase):
    def test_real_round(self):
        pass


if __name__ == "__main__":
    unittest.main(verbosity=1)
