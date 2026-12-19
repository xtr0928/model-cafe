#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T2 Qoder CN 与 MCode 的 ACP dialect 验收测试（M9 契约第 4 节）。

运行：python3 tests/test_m9_dialects.py

零依赖，只用标准库。**不真跑 Qoder／MCode 进程**（要登录与额度）：
全部用构造帧与临时目录构造状态。

覆盖（任务书 §4）：
  1. 注册：get_dialect("qoder")／get_dialect("mcode") 能取到，kimi 仍是原对象；
  2. Qoder：二进制名优先 qoderclicn；--acp 入口正确；
  3. Qoder：未登录时给明确错误（临时 QODERCN_CONFIG_DIR 构造未登录态）；
  4. Qoder：Invalid session identifier 判为会话丢失并走 handoff；
  5. Qoder：取消后 3 秒宽限（可注入时钟，不真睡）；
  6. Qoder：标题 "Ask user" 的表单识别为提问；
  7. Qoder：没有 plan 模式——请求 plan 明确拒绝并留痕，不静默降级；
  8. MCode：permissionMode 走 config option；ask→default、auto→auto、
     bypass→bypassPermissions；未知值不瞎猜；
  9. MCode：提问识别；resume 优先；
 10. 两家 parse_update 对未知 kind 不丢信息；
 11. 事件类型没跑出既有清单。
"""

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from host.dialects import DIALECT_NAMES, dialect_names, get_dialect  # noqa: E402
from host.dialects.kimi import KimiDialect  # noqa: E402
from host.dialects.mcode import MCodeDialect  # noqa: E402
from host.dialects.qoder import CancelGrace, QoderDialect  # noqa: E402

#: 契约 3.5 的事件类型清单（与 tests/test_acp.py 同源）。
CONTRACT_EVENT_TYPES = frozenset(
    [
        "project.detected",
        "project.initialized",
        "project.baseline_committed",
        "project.dirty_recorded",
        "run.started",
        "run.finished",
        "run.failed",
        "process.started",
        "process.exited",
        "acp.initialize.completed",
        "acp.session.created",
        "turn.started",
        "agent.text",
        "agent.thought",
        "tool.call.started",
        "tool.call.completed",
        "permission.requested",
        "permission.resolved",
        "turn.completed",
        "turn.failed",
        "turn.cancelled",
        "error.raised",
        "mirror.failed",
    ]
)

#: 未建模的 sessionUpdate 落在 acp.session.update（沿用 Kimi 的既有做法）。
EXTRA_EVENT_TYPES = frozenset(["acp.session.update"])

ALLOWED_EVENT_TYPES = CONTRACT_EVENT_TYPES | EXTRA_EVENT_TYPES


class TestRegistration(unittest.TestCase):
    """1. 注册。"""

    def test_get_dialect_returns_qoder_and_mcode(self):
        self.assertIsInstance(get_dialect("qoder"), QoderDialect)
        self.assertIsInstance(get_dialect("mcode"), MCodeDialect)

    def test_dialect_names_contains_all_three(self):
        names = dialect_names()
        self.assertIn("qoder", names)
        self.assertIn("mcode", names)
        self.assertIn("kimi", names)
        for name in ("qoder", "mcode"):
            self.assertIn(name, DIALECT_NAMES)

    def test_kimi_still_the_same_dialect(self):
        dialect = get_dialect("kimi")
        self.assertIsInstance(dialect, KimiDialect)
        self.assertEqual(dialect.name, "kimi")
        # Kimi 的形状没被动过。
        self.assertEqual(dialect.initialize_params()["protocolVersion"], 1)
        self.assertEqual(
            dialect.session_new_params("/tmp", [])["mcpServers"], []
        )
        self.assertEqual(
            dialect.prompt_params("s1", "hi"),
            {"sessionId": "s1", "prompt": [{"type": "text", "text": "hi"}]},
        )

    def test_unknown_name_raises_key_error(self):
        with self.assertRaises(KeyError):
            get_dialect("nope")


class TestQoderEntry(unittest.TestCase):
    """2. Qoder：二进制名与入口。"""

    def test_binary_name_prefers_qoderclicn(self):
        self.assertEqual(QoderDialect.BINARY_CANDIDATES[0], "qoderclicn")
        self.assertIn("qodercn", QoderDialect.BINARY_CANDIDATES)

    def test_resolve_binary_finds_qoderclicn_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            qoderclicn = os.path.join(tmp, "qoderclicn")
            qodercn = os.path.join(tmp, "qodercn")
            for path in (qoderclicn, qodercn):
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write("#!/bin/sh\n")
                os.chmod(path, 0o755)
            found = QoderDialect.resolve_binary(path=tmp)
            self.assertEqual(found, qoderclicn)

    def test_resolve_binary_falls_back_to_qodercn(self):
        with tempfile.TemporaryDirectory() as tmp:
            qodercn = os.path.join(tmp, "qodercn")
            with open(qodercn, "w", encoding="utf-8") as handle:
                handle.write("#!/bin/sh\n")
            os.chmod(qodercn, 0o755)
            self.assertEqual(QoderDialect.resolve_binary(path=tmp), qodercn)

    def test_entry_flag_is_acp(self):
        self.assertEqual(QoderDialect.ACP_ENTRY_ARGS, ("--acp",))
        self.assertEqual(
            QoderDialect.launch_argv("/usr/local/bin/qoderclicn"),
            ["/usr/local/bin/qoderclicn", "--acp"],
        )

    def test_harness_entry_uses_qoderclicn(self):
        from runner import runner as runner_mod

        entry = runner_mod.HARNESSES["qoder"]
        self.assertEqual(entry["argv"][0], "qoderclicn")
        self.assertIn("--acp", entry["argv"])
        self.assertIs(entry["dialect"], QoderDialect)


class TestQoderLogin(unittest.TestCase):
    """3. Qoder：未登录时的明确错误。"""

    def test_not_logged_in_raises_with_next_step(self):
        dialect = QoderDialect()
        with tempfile.TemporaryDirectory() as tmp:
            env = {"QODERCN_CONFIG_DIR": tmp}
            state = dialect.login_state(env=env)
            self.assertFalse(state["logged_in"])
            with self.assertRaises(PlatformError) as caught:
                dialect.ensure_logged_in(env=env)
        exc = caught.exception
        self.assertEqual(exc.category, ErrorCategory.AUTH_FAILED)
        self.assertIn("未登录", exc.message)
        self.assertIn("qoderclicn login", exc.message)
        self.assertEqual(exc.details["next_step"], "qoderclicn login")

    def test_logged_in_when_auth_dir_present(self):
        dialect = QoderDialect()
        with tempfile.TemporaryDirectory() as tmp:
            os.mkdir(os.path.join(tmp, ".auth"))
            with open(os.path.join(tmp, ".auth", "user"), "w", encoding="utf-8") as handle:
                handle.write("{}")
            env = {"QODERCN_CONFIG_DIR": tmp}
            state = dialect.login_state(env=env)
            self.assertTrue(state["logged_in"])
            # 已登录时不抛错。
            self.assertTrue(dialect.ensure_logged_in(env=env)["logged_in"])

    def test_config_dir_prefers_env(self):
        dialect = QoderDialect()
        with tempfile.TemporaryDirectory() as tmp:
            state = dialect.login_state(env={"QODERCN_CONFIG_DIR": tmp})
            self.assertEqual(state["config_dir"], tmp)

    def test_auth_required_error_is_recognized(self):
        self.assertTrue(
            QoderDialect.is_auth_required_error("-32000 Authentication required")
        )
        self.assertFalse(QoderDialect.is_auth_required_error("some other error"))


class TestQoderSessionLost(unittest.TestCase):
    """4. Qoder：会话丢失走 handoff。"""

    MESSAGE = (
        'Invalid session identifier "nonexistent-session-id-99999".\n'
        "  Use --list-sessions to see available sessions."
    )

    def test_invalid_session_identifier_is_session_lost(self):
        dialect = QoderDialect()
        self.assertTrue(dialect.is_session_lost_error(self.MESSAGE))
        self.assertFalse(dialect.is_session_lost_error("connection closed"))

    def test_session_lost_goes_to_handoff(self):
        dialect = QoderDialect()
        outcome = dialect.session_lost_handoff(self.MESSAGE)
        self.assertTrue(outcome["session_lost"])
        self.assertEqual(outcome["action"], "handoff")


class TestQoderCancelGrace(unittest.TestCase):
    """5. Qoder：取消后 3 秒宽限（注入时钟，不真睡）。"""

    def test_grace_constant_is_three_seconds(self):
        self.assertEqual(QoderDialect.CANCEL_GRACE_SECONDS, 3.0)
        self.assertEqual(CancelGrace().grace, 3.0)

    def test_grace_with_injected_clock(self):
        now = [100.0]
        grace = CancelGrace(clock=lambda: now[0])
        grace.start()
        self.assertFalse(grace.expired())
        now[0] = 100.0 + 2.9
        self.assertFalse(grace.expired())
        self.assertAlmostEqual(grace.remaining(), 0.1, places=6)
        now[0] = 100.0 + 3.0
        self.assertTrue(grace.expired())
        self.assertEqual(grace.remaining(), 0.0)

    def test_pure_function_judgement(self):
        self.assertFalse(QoderDialect.cancel_grace_expired(2.99))
        self.assertTrue(QoderDialect.cancel_grace_expired(3.0))
        self.assertAlmostEqual(QoderDialect.cancel_grace_remaining(1.0), 2.0, places=6)


class TestQoderQuestion(unittest.TestCase):
    """6. Qoder：标题 "Ask user" 的表单识别为提问。"""

    TOOL_CALL = {
        "sessionUpdate": "tool_call",
        "toolCallId": "call_00_ET_ANhkXyHF2FH09LBJvi1O1306",
        "status": "pending",
        "title": "Ask user",
        "kind": "other",
        "rawInput": {
            "questions": [
                {
                    "header": "Color",
                    "question": "Which color do you prefer?",
                    "multiSelect": False,
                    "options": [
                        {"label": "Red", "description": "Choose red as your preferred color."},
                        {"label": "Blue", "description": "Choose blue as your preferred color."},
                    ],
                }
            ]
        },
        "_meta": {"qoder": {"toolName": "AskUserQuestion"}},
    }

    FORM_REQUEST = {
        "mode": "form",
        "sessionId": "s1",
        "toolCallId": "call_00_ET_ANhkXyHF2FH09LBJvi1O1306",
        "message": "Answer Questions",
        "requestedSchema": {
            "type": "object",
            "title": "Answer Questions",
            "properties": {
                "q0": {
                    "type": "string",
                    "title": "Color",
                    "description": "Which color do you prefer?",
                    "oneOf": [
                        {"const": "Red", "title": "Red"},
                        {"const": "Blue", "title": "Blue"},
                    ],
                }
            },
        },
        "_meta": {"qoder": {"toolName": "AskUserQuestion"}},
    }

    def test_tool_call_with_ask_user_title_is_question(self):
        dialect = QoderDialect()
        self.assertTrue(dialect.is_question_update(self.TOOL_CALL))
        specs = dialect.parse_update(self.TOOL_CALL)
        payload = specs[0]["payload"]
        self.assertTrue(payload["is_question"])
        self.assertEqual(payload["tool_name"], "AskUserQuestion")
        questions = payload["question"]["questions"]
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0]["question"], "Which color do you prefer?")
        self.assertEqual(
            [opt["label"] for opt in questions[0]["options"]], ["Red", "Blue"]
        )

    def test_form_request_is_question(self):
        dialect = QoderDialect()
        self.assertTrue(dialect.is_question_request(self.FORM_REQUEST))
        parsed = dialect.question_from_request(self.FORM_REQUEST)
        self.assertEqual(parsed["source"], "elicitation_form")
        self.assertEqual(len(parsed["questions"]), 1)
        self.assertEqual(parsed["questions"][0]["question"], "Which color do you prefer?")
        self.assertEqual(parsed["questions"][0]["options"], ["Red", "Blue"])

    def test_form_with_ask_user_title_is_question(self):
        dialect = QoderDialect()
        request = dict(self.FORM_REQUEST)
        request["message"] = "Ask user"
        self.assertTrue(dialect.is_question_request(request))
        self.assertEqual(dialect.question_from_request(request)["message"], "Ask user")

    def test_plain_tool_call_is_not_question(self):
        dialect = QoderDialect()
        update = {
            "sessionUpdate": "tool_call",
            "toolCallId": "call_x",
            "title": "ls -la",
            "kind": "execute",
        }
        self.assertFalse(dialect.is_question_update(update))
        self.assertNotIn("is_question", dialect.parse_update(update)[0]["payload"])


class TestQoderNoPlanMode(unittest.TestCase):
    """7. Qoder：没有 plan 模式，不许静默降级。"""

    def test_plan_mode_is_refused_explicitly(self):
        dialect = QoderDialect()
        with self.assertRaises(PlatformError) as caught:
            dialect.set_mode_params("s1", "plan")
        exc = caught.exception
        self.assertEqual(exc.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertIn("没有 plan 模式", exc.message)
        # 留痕：补偿档写进 details。
        self.assertEqual(exc.details["compensation"], "ask+deny_writes")
        self.assertEqual(exc.details["note"], "no_plan_mode")

    def test_known_modes_map_explicitly(self):
        dialect = QoderDialect()
        self.assertEqual(
            dialect.set_mode_params("s1", "ask"), {"sessionId": "s1", "modeId": "default"}
        )
        self.assertEqual(
            dialect.set_mode_params("s1", "acceptEdits"),
            {"sessionId": "s1", "modeId": "acceptEdits"},
        )
        self.assertEqual(
            dialect.set_mode_params("s1", "auto"), {"sessionId": "s1", "modeId": "auto"}
        )
        self.assertEqual(
            dialect.set_mode_params("s1", "bypass"), {"sessionId": "s1", "modeId": "yolo"}
        )

    def test_unknown_mode_is_refused(self):
        dialect = QoderDialect()
        with self.assertRaises(PlatformError):
            dialect.set_mode_params("s1", "whatever")


class TestMCodePermissionMode(unittest.TestCase):
    """8. MCode：permissionMode 走 config option。"""

    def test_permission_mode_is_config_option(self):
        dialect = MCodeDialect()
        self.assertEqual(dialect.PERMISSION_CONFIG_ID, "permissionMode")
        params = dialect.session_new_params("/tmp", [])
        options = params["configOptions"]
        self.assertEqual(len(options), 1)
        self.assertEqual(options[0]["id"], "permissionMode")
        self.assertEqual(options[0]["value"], "default")

    def test_set_config_option_params_shape(self):
        dialect = MCodeDialect()
        params = dialect.set_config_option_params("s1", "ask")
        self.assertEqual(
            params, {"sessionId": "s1", "configId": "permissionMode", "value": "default"}
        )

    def test_three_mode_mappings(self):
        dialect = MCodeDialect()
        self.assertEqual(dialect.permission_mode_value("ask"), "default")
        self.assertEqual(dialect.permission_mode_value("auto"), "auto")
        self.assertEqual(
            dialect.permission_mode_value("bypass"), "bypassPermissions"
        )

    def test_unknown_mode_is_not_guessed(self):
        dialect = MCodeDialect()
        for bad in ("plan", "readonly", "yolo", "", "whatever"):
            with self.assertRaises(PlatformError) as caught:
                dialect.permission_mode_value(bad)
            self.assertEqual(
                caught.exception.category, ErrorCategory.PRECONDITION_FAILED
            )

    def test_permission_is_not_a_session_mode(self):
        dialect = MCodeDialect()
        # plan 不许当成会话模式用。
        with self.assertRaises(PlatformError) as caught:
            dialect.set_mode_params("s1", "plan")
        self.assertEqual(
            caught.exception.details["note"], "permission_is_config_option"
        )
        # default 是实测存在的会话模式，可以透传。
        self.assertEqual(
            dialect.set_mode_params("s1", "default"), {"sessionId": "s1", "modeId": "default"}
        )


class TestMCodeQuestionAndResume(unittest.TestCase):
    """9. MCode：提问识别；resume 优先。"""

    FORM_REQUEST = {
        "mode": "form",
        "sessionId": "s1",
        "message": "Answer Questions",
        "requestedSchema": {
            "type": "object",
            "properties": {
                "q0": {
                    "type": "string",
                    "title": "Color",
                    "description": "Which color do you prefer?",
                    "oneOf": [{"const": "Red"}, {"const": "Blue"}],
                }
            },
        },
    }

    def test_form_request_is_question(self):
        dialect = MCodeDialect()
        self.assertTrue(dialect.is_question_request(self.FORM_REQUEST))
        parsed = dialect.question_from_request(self.FORM_REQUEST)
        self.assertEqual(parsed["source"], "elicitation_form")
        self.assertEqual(parsed["questions"][0]["question"], "Which color do you prefer?")
        self.assertEqual(parsed["questions"][0]["options"], ["Red", "Blue"])

    def test_non_form_request_is_not_question(self):
        dialect = MCodeDialect()
        self.assertFalse(dialect.is_question_request({"mode": "form"}))
        self.assertFalse(dialect.is_question_request("nope"))

    def test_resume_is_preferred(self):
        dialect = MCodeDialect()
        self.assertTrue(dialect.PREFER_RESUME)
        params = dialect.resume_params("s1", "/tmp", [])
        self.assertEqual(params["sessionId"], "s1")
        self.assertEqual(params["cwd"], "/tmp")
        self.assertIn("mcpServers", params)

    def test_exec_only_for_readonly_with_snapshot(self):
        self.assertEqual(
            MCodeDialect.exec_stage_allowed(readonly=True, snapshot_compared=True),
            (True, "只读阶段且已配快照比对"),
        )
        ok, reason = MCodeDialect.exec_stage_allowed(readonly=False, snapshot_compared=True)
        self.assertFalse(ok)
        self.assertIn("只读", reason)
        ok, reason = MCodeDialect.exec_stage_allowed(readonly=True, snapshot_compared=False)
        self.assertFalse(ok)
        self.assertIn("快照比对", reason)


class TestParseUpdateUnknownKinds(unittest.TestCase):
    """10. 两家 parse_update 对未知 kind 不丢信息。"""

    UNKNOWN = {
        "sessionUpdate": "totally_unknown_kind",
        "payload": {"anything": 1},
    }

    def test_qoder_unknown_kind_keeps_payload(self):
        dialect = QoderDialect()
        specs = dialect.parse_update(self.UNKNOWN)
        self.assertEqual(len(specs), 1)
        self.assertEqual(specs[0]["type"], "acp.session.update")
        payload = specs[0]["payload"]
        self.assertEqual(payload["session_update"], "totally_unknown_kind")
        self.assertEqual(payload["update"], self.UNKNOWN)

    def test_mcode_unknown_kind_keeps_payload(self):
        dialect = MCodeDialect()
        specs = dialect.parse_update(self.UNKNOWN)
        self.assertEqual(len(specs), 1)
        self.assertEqual(specs[0]["type"], "acp.session.update")
        payload = specs[0]["payload"]
        self.assertEqual(payload["session_update"], "totally_unknown_kind")
        self.assertEqual(payload["update"], self.UNKNOWN)

    def test_non_dict_update_is_kept(self):
        for dialect in (QoderDialect(), MCodeDialect()):
            specs = dialect.parse_update("weird")
            self.assertEqual(specs[0]["type"], "acp.session.update")
            self.assertEqual(specs[0]["payload"]["update"], "weird")


class TestEventTypesStayInList(unittest.TestCase):
    """11. 事件类型没跑出既有清单。"""

    QODER_UPDATES = [
        {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "hi"}},
        {"sessionUpdate": "agent_thought_chunk", "content": {"type": "text", "text": "t"}},
        {
            "sessionUpdate": "tool_call",
            "toolCallId": "c1",
            "name": "ls",
            "kind": "execute",
            "status": "pending",
            "rawInput": {"command": "ls"},
        },
        {"sessionUpdate": "tool_call_update", "toolCallId": "c1", "status": "completed"},
        {"sessionUpdate": "available_commands_update", "availableCommands": []},
        {"sessionUpdate": "totally_unknown_kind"},
    ]

    MCODE_UPDATES = [
        {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "hi"}},
        {"sessionUpdate": "agent_thought_chunk", "content": {"type": "text", "text": "t"}},
        {
            "sessionUpdate": "tool_call",
            "toolCallId": "c1",
            "name": "run_code",
            "kind": "other",
            "status": "pending",
            "rawInput": {"a": 1},
        },
        {"sessionUpdate": "tool_call_update", "toolCallId": "c1", "status": "failed"},
        {"sessionUpdate": "session_info_update", "sessionId": "s1"},
        {"sessionUpdate": "available_commands_update", "availableCommands": []},
        {"sessionUpdate": "usage_update", "used": 1, "size": 2},
        {"sessionUpdate": "totally_unknown_kind"},
    ]

    def test_qoder_event_types_within_list(self):
        dialect = QoderDialect()
        seen = set()
        for update in self.QODER_UPDATES:
            for spec in dialect.parse_update(update):
                self.assertIn(spec["type"], ALLOWED_EVENT_TYPES)
                seen.add(spec["type"])
        self.assertIn("agent.text", seen)
        self.assertIn("tool.call.started", seen)

    def test_mcode_event_types_within_list(self):
        dialect = MCodeDialect()
        seen = set()
        for update in self.MCODE_UPDATES:
            for spec in dialect.parse_update(update):
                self.assertIn(spec["type"], ALLOWED_EVENT_TYPES)
                seen.add(spec["type"])
        self.assertIn("agent.text", seen)
        self.assertIn("tool.call.started", seen)

    def test_no_new_event_types_introduced(self):
        # 两家只允许复用既有清单；这里显式断言没有出现清单外的前缀。
        for dialect, updates in (
            (QoderDialect(), self.QODER_UPDATES),
            (MCodeDialect(), self.MCODE_UPDATES),
        ):
            for update in updates:
                for spec in dialect.parse_update(update):
                    self.assertTrue(
                        spec["type"].startswith(
                            ("agent.", "acp.", "tool.", "turn.", "permission.", "process.")
                        ),
                        spec["type"],
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
