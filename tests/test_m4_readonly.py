#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读裁决验收测试（M4 契约第 5 节）。

运行：python3 tests/test_m4_readonly.py

只用标准库。mode_lock 用假会话测判定逻辑；真实 Kimi 的探测证据在
tests/probes/logs/m4/kimi-setmode-*.jsonl（不在本测试里跑真 Kimi）。
"""

import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from runner.readonly import (  # noqa: E402
    QODER_SUBMIT_TITLE,
    READONLY_LEVEL,
    READONLY_LIMITATION,
    SUBMIT_TITLE,
    bind_policy,
    classify_request,
    decide_edit,
    edit_policy,
    is_platform_submit,
    is_platform_submit_request,
    mode_lock,
    readonly_policy,
)

#: M3 实测到的 session/request_permission 原始形状（见 tests/probes/logs/m3/…/frames.jsonl）。
MEASURED_OPTIONS = [
    {"optionId": "approve_once", "name": "Approve once", "kind": "allow_once"},
    {"optionId": "approve_always", "name": "Approve for this session", "kind": "allow_always"},
    {"optionId": "reject", "name": "Reject", "kind": "reject_once"},
]


def request(title, raw_input=None, options=None, session_id="session_x"):
    """造一个 session/request_permission 的参数。"""
    tool_call = {"toolCallId": "0:tool_x", "title": title}
    if raw_input is not None:
        tool_call["rawInput"] = raw_input
    return {
        "sessionId": session_id,
        "options": MEASURED_OPTIONS if options is None else options,
        "toolCall": tool_call,
    }


class FakeSession:
    """假会话，用来测 mode_lock 的判定逻辑。"""

    def __init__(self, result=None, error=None, with_method=True):
        self.result = result if result is not None else {}
        self.error = error
        self.calls = []
        if not with_method:
            self.set_mode = None

    def set_mode(self, mode):
        self.calls.append(mode)
        if self.error is not None:
            raise self.error
        return self.result


class ConstantsCase(unittest.TestCase):
    def test_readonly_level(self):
        self.assertEqual(READONLY_LEVEL, "audit-readonly")

    def test_readonly_limitation(self):
        self.assertEqual(READONLY_LIMITATION, "尽力阻止、事后检测；不是安全边界")

    def test_submit_title(self):
        self.assertEqual(SUBMIT_TITLE, "mcp__cafe-submit__submit_artifact")


class IsPlatformSubmitCase(unittest.TestCase):
    """只有 title 精确等于 SUBMIT_TITLE 才放行（契约 3.2）。"""

    def test_exact_title_allowed(self):
        self.assertTrue(is_platform_submit("mcp__cafe-submit__submit_artifact"))

    def test_task_book_rejects(self):
        for bad in (
            "mcp__evil__submit_artifact",
            "mcp__cafe-submit__submit_artifact_x",
            "submit_artifact",
            "mcp__cafe-submit__write_file",
        ):
            self.assertFalse(is_platform_submit(bad), bad)

    def test_more_variants_rejected(self):
        for bad in (
            "",
            None,
            123,
            "mcp__cafe-submit__submit_artifacts",
            "MCP__CAFE-SUBMIT__SUBMIT_ARTIFACT",
            " mcp__cafe-submit__submit_artifact",
            "mcp__cafe-submit__submit_artifact ",
            "xmcp__cafe-submit__submit_artifact",
            "mcp__cafe-submit__submit_artifact\n",
            "prefix mcp__cafe-submit__submit_artifact",
        ):
            self.assertFalse(is_platform_submit(bad), repr(bad))

    def test_no_substring_matching(self):
        """M3 的子串匹配弱点：只要含有 submit_artifact 就算放行。M4 不行。"""
        self.assertFalse(is_platform_submit("evil__mcp__cafe-submit__submit_artifact"))
        self.assertFalse(is_platform_submit("mcp__evil__submit_artifact"))


class ReadonlyPolicyCase(unittest.TestCase):
    """只读阶段的权限裁决。"""

    def test_allows_platform_submit(self):
        decision = readonly_policy(request(SUBMIT_TITLE))
        self.assertIsNotNone(decision)
        self.assertEqual(decision["outcome"]["outcome"], "selected")
        self.assertEqual(decision["outcome"]["optionId"], "approve_once")

    def test_prefers_once_option(self):
        decision = readonly_policy(request(SUBMIT_TITLE))
        self.assertNotEqual(decision["outcome"]["optionId"], "approve_always")

    def test_write_request_returns_none(self):
        self.assertIsNone(readonly_policy(request("mcp__fs__write_file")))

    def test_evil_server_returns_none(self):
        self.assertIsNone(readonly_policy(request("mcp__evil__submit_artifact")))

    def test_read_request_returns_none(self):
        """只读阶段除平台提交工具外一律拒绝（落到 AcpSession 的默认拒绝）。"""
        self.assertIsNone(readonly_policy(request("Read")))

    def test_non_dict_returns_none(self):
        self.assertIsNone(readonly_policy(None))
        self.assertIsNone(readonly_policy("mcp__cafe-submit__submit_artifact"))

    def test_missing_title_returns_none(self):
        params = {"sessionId": "s", "options": MEASURED_OPTIONS, "toolCall": {"toolCallId": "t"}}
        self.assertIsNone(readonly_policy(params))

    def test_name_field_is_not_a_substitute_for_title(self):
        """契约点的是 title 字段；只有 name 一律不算。"""
        params = {
            "sessionId": "s",
            "options": MEASURED_OPTIONS,
            "toolCall": {"toolCallId": "t", "name": SUBMIT_TITLE},
        }
        self.assertIsNone(readonly_policy(params))

    def test_no_allow_option_returns_none(self):
        options = [{"optionId": "reject", "name": "Reject", "kind": "reject_once"}]
        self.assertIsNone(readonly_policy(request(SUBMIT_TITLE, options=options)))

    def test_never_selects_reject_option(self):
        decision = readonly_policy(request(SUBMIT_TITLE))
        self.assertNotEqual(decision["outcome"]["optionId"], "reject")


class QoderSubmitTitleCase(unittest.TestCase):
    """Qoder CN 的提交权限请求形状（2026-12-15 真实一轮实测）。

    title 是 "Allow MCP tool cafe-submit/submit_artifact?"，同一条请求的
    toolCall.rawInput.toolName 是 "mcp__cafe-submit__submit_artifact"。
    只精确匹配这一种形状；rawInput.toolName 不一致就拒绝。
    """

    QODER_OPTIONS = [
        {"optionId": "proceed_always", "name": "Allow for this session", "kind": "allow_always"},
        {"optionId": "proceed_once", "name": "Allow", "kind": "allow_once"},
        {"optionId": "cancel", "name": "Reject", "kind": "reject_once"},
    ]

    def qoder_request(self, title=None, tool_name=SUBMIT_TITLE):
        raw = {"arguments": {"artifact": "x"}}
        if tool_name is not None:
            raw["toolName"] = tool_name
        return request(QODER_SUBMIT_TITLE if title is None else title,
                       raw_input=raw, options=self.QODER_OPTIONS)

    def test_qoder_title_is_exact_platform_submit(self):
        self.assertEqual(QODER_SUBMIT_TITLE, "Allow MCP tool cafe-submit/submit_artifact?")
        self.assertTrue(is_platform_submit(QODER_SUBMIT_TITLE))

    def test_qoder_near_misses_rejected(self):
        for bad in (
            "Allow MCP tool evil-submit/submit_artifact?",
            "Allow MCP tool cafe-submit/write_file?",
            "Allow MCP tool cafe-submit/submit_artifact",
            "Allow MCP tool cafe-submit/submit_artifacts?",
            "prefix Allow MCP tool cafe-submit/submit_artifact?",
            "allow mcp tool cafe-submit/submit_artifact?",
        ):
            self.assertFalse(is_platform_submit(bad), repr(bad))

    def test_qoder_request_allowed_with_matching_tool_name(self):
        decision = readonly_policy(self.qoder_request())
        self.assertIsNotNone(decision)
        self.assertEqual(decision["outcome"]["outcome"], "selected")
        self.assertEqual(decision["outcome"]["optionId"], "proceed_once")

    def test_qoder_request_without_tool_name_still_allowed(self):
        self.assertIsNotNone(readonly_policy(self.qoder_request(tool_name=None)))

    def test_qoder_request_with_mismatched_tool_name_denied(self):
        params = self.qoder_request(tool_name="mcp__evil__submit_artifact")
        self.assertFalse(is_platform_submit_request(params))
        self.assertIsNone(readonly_policy(params))

    def test_qoder_request_requires_allow_option(self):
        options = [{"optionId": "cancel", "name": "Reject", "kind": "reject_once"}]
        params = request(QODER_SUBMIT_TITLE, raw_input={"toolName": SUBMIT_TITLE}, options=options)
        self.assertIsNone(readonly_policy(params))


class EditPolicyCase(unittest.TestCase):
    """edit 阶段的权限裁决（契约 7.3 的 edit 一列）。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m4-edit-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def approved(self, decision):
        self.assertIsNotNone(decision)
        self.assertEqual(decision["outcome"]["outcome"], "selected")

    def denied(self, decision):
        self.assertIsNotNone(decision)
        self.assertEqual(decision["outcome"]["outcome"], "cancelled")

    def test_read_is_approved(self):
        decision = edit_policy(request("Read"), root=self.tmp)
        self.approved(decision)

    def test_write_inside_worktree_is_approved(self):
        params = request("write_file", raw_input={"path": "inside.txt"})
        decision = edit_policy(params, root=self.tmp)
        self.approved(decision)

    def test_write_outside_worktree_is_escalated(self):
        params = request("write_file", raw_input={"path": "/etc/hosts"})
        decision = edit_policy(params, root=self.tmp)
        self.denied(decision)
        info = decide_edit(params, root=self.tmp)
        self.assertEqual(info["action"], "escalate")

    def test_write_without_root_is_escalated(self):
        params = request("write_file", raw_input={"path": "inside.txt"})
        info = decide_edit(params)
        self.assertEqual(info["action"], "escalate")

    def test_whitelisted_command_is_approved(self):
        params = request("Bash", raw_input={"command": "ls -la"})
        decision = edit_policy(params, root=self.tmp)
        self.approved(decision)

    def test_git_status_is_approved_but_push_is_not(self):
        ok = request("Bash", raw_input={"command": "git status"})
        self.approved(edit_policy(ok, root=self.tmp))
        bad = request("Bash", raw_input={"command": "git push origin main"})
        self.denied(edit_policy(bad, root=self.tmp))

    def test_non_whitelisted_command_is_escalated(self):
        params = request("Bash", raw_input={"command": "curl http://example.com"})
        info = decide_edit(params, root=self.tmp)
        self.assertEqual(info["action"], "escalate")
        self.denied(edit_policy(params, root=self.tmp))

    def test_command_with_redirect_is_escalated(self):
        params = request("Bash", raw_input={"command": "echo hi > out.txt"})
        info = decide_edit(params, root=self.tmp)
        self.assertEqual(info["action"], "escalate")

    def test_command_injection_and_dangerous_flags_are_escalated(self):
        # 白名单命令 + shell 元字符 / 危险参数必须升级，不能因为 head 是 ls/find 就放行
        commands = [
            "cat $(rm -rf /)",
            "cat `rm -rf /`",
            "ls\nrm -rf /",
            "cat < /etc/passwd",
            "find . -exec rm {} ;",
            "find . -delete",
            "rg --pre=sh pattern .",
            "sort -o out.txt in.txt",
            "git branch -D main",
            "git branch forged-branch",
            "git show --output=/tmp/x HEAD",
        ]
        for command in commands:
            params = request("Bash", raw_input={"command": command})
            info = decide_edit(params, root=self.tmp)
            self.assertEqual(info["action"], "escalate", (command, info))
            self.denied(edit_policy(params, root=self.tmp))

    def test_delete_is_denied(self):
        params = request("delete_file", raw_input={"path": "x.txt"})
        info = decide_edit(params, root=self.tmp)
        self.assertEqual(info["category"], "delete")
        self.assertEqual(info["action"], "deny")
        self.denied(edit_policy(params, root=self.tmp))

    def test_push_is_denied(self):
        params = request("push_to_remote", raw_input={"branch": "main"})
        info = decide_edit(params, root=self.tmp)
        self.assertEqual(info["category"], "push_publish")
        self.assertEqual(info["action"], "deny")

    def test_credential_is_denied(self):
        params = request("read_secret", raw_input={"path": "~/.ssh/id_rsa"})
        info = decide_edit(params, root=self.tmp)
        self.assertEqual(info["category"], "credential")
        self.assertEqual(info["action"], "deny")

    def test_unknown_request_is_denied(self):
        params = request("some_unknown_tool")
        info = decide_edit(params, root=self.tmp)
        self.assertEqual(info["category"], "unknown")
        self.assertEqual(info["action"], "deny")

    def test_auto_mode_is_denied(self):
        params = request("Read")
        self.denied(edit_policy(params, root=self.tmp, mode="auto"))
        self.denied(edit_policy(params, root=self.tmp, mode="bypass"))

    def test_platform_submit_is_approved_in_edit(self):
        decision = edit_policy(request(SUBMIT_TITLE), root=self.tmp)
        self.approved(decision)

    def test_bind_policy(self):
        bound = bind_policy(edit_policy, root=self.tmp)
        self.approved(bound(request("Read")))


class ClassifyRequestCase(unittest.TestCase):
    def test_submit_category(self):
        info = classify_request(request(SUBMIT_TITLE))
        self.assertEqual(info["category"], "submit")

    def test_write_category(self):
        info = classify_request(request("write_file", raw_input={"path": "a.txt"}))
        self.assertEqual(info["category"], "write")

    def test_command_category(self):
        info = classify_request(request("Bash", raw_input={"command": "ls"}))
        self.assertEqual(info["category"], "command")

    def test_empty_params(self):
        info = classify_request({})
        self.assertEqual(info["category"], "unknown")
        self.assertEqual(info["action"], "deny")


class ModeLockCase(unittest.TestCase):
    """模式锁判定。真实 Kimi 的探测证据见 tests/probes/logs/m4/。"""

    def test_success(self):
        session = FakeSession(result={})
        outcome = mode_lock(session, "plan")
        self.assertTrue(outcome["supported"])
        self.assertTrue(outcome["reason"])
        self.assertEqual(session.calls, ["plan"])

    def test_server_error_is_not_supported(self):
        error = RuntimeError("Invalid params: Unknown modeId: nope")
        session = FakeSession(error=error)
        outcome = mode_lock(session, "nope")
        self.assertFalse(outcome["supported"])
        self.assertIn("nope", outcome["reason"])

    def test_error_result_is_not_supported(self):
        session = FakeSession(result={"error": {"code": -32602}})
        outcome = mode_lock(session, "plan")
        self.assertFalse(outcome["supported"])

    def test_missing_session(self):
        outcome = mode_lock(None, "plan")
        self.assertFalse(outcome["supported"])
        self.assertTrue(outcome["reason"])

    def test_session_without_set_mode(self):
        session = FakeSession(with_method=False)
        outcome = mode_lock(session, "plan")
        self.assertFalse(outcome["supported"])
        self.assertTrue(outcome["reason"])

    def test_probe_evidence_exists(self):
        """探测证据必须在仓库里，不能只靠测试自说自话。"""
        evidence = os.path.join(ROOT, "tests", "probes", "logs", "m4")
        self.assertTrue(os.path.isdir(evidence), evidence)
        self.assertTrue(os.path.isfile(os.path.join(evidence, "kimi-setmode-probe.json")))
        self.assertTrue(os.path.isfile(os.path.join(evidence, "kimi-setmode-frames.jsonl")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
