#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T4 ACP 驱动验收测试（契约第 9.1 节）。

运行：python3 tests/test_acp.py

不需要网络，也不需要 Kimi：假 ACP harness 是本文件里的一段脚本，
运行时写到临时目录里用 sys.executable 启动，产物全落临时目录。
"""

import json
import os
import shutil
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.events import EventStore  # noqa: E402
from host.acp import AcpSession, TurnResult  # noqa: E402
from host.dialects.kimi import KimiDialect  # noqa: E402

#: 契约 3.5 的事件类型清单。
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

#: 契约 9.2 要求"其余 kind 原样记事件，不要丢"，但 3.5 的类型清单是封闭的，
#: 没有放"未建模的 session/update"的桶。这里用 acp.session.update 收这类更新
#: （沿用 acp.* 命名），并且原始帧本来就在 frames.jsonl 里原样留着。
#: 这是契约内部的一处张力，已在报告里标明。
EXTRA_EVENT_TYPES = frozenset(["acp.session.update"])

#: 允许出现的事件类型全集。
ALLOWED_EVENT_TYPES = CONTRACT_EVENT_TYPES | EXTRA_EVENT_TYPES

#: 假 harness 里埋的假密钥，用来验证 frames.jsonl 写盘前脱敏。
FAKE_SECRET = "sk-FAKEKEY0123456789ABCDEF"


# --------------------------------------------------------------------- 假 harness
# 用法：FAKE_REPORT=<报告文件> FAKE_MODE=<模式> python3 fake_harness.py
# 模式：
#   normal  发文本与工具更新，发五类反向请求，收到应答后再回 session/prompt 结果
#   simple  发文本更新后立刻回 session/prompt 结果
FAKE_HARNESS = r'''
import json, os, subprocess, sys

REPORT = os.environ.get("FAKE_REPORT", "")
MODE = os.environ.get("FAKE_MODE", "normal")
SECRET = "sk-FAKEKEY0123456789ABCDEF"
OUTSIDE = os.environ.get("FAKE_OUTSIDE", "../outside.txt")

REVERSE = {}


def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + chr(10))
    sys.stdout.flush()


def report(obj):
    if not REPORT:
        return
    with open(REPORT, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False) + chr(10))
        fh.flush()


def main():
    grandchild = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)"])
    report({"kind": "pids", "pid": os.getpid(), "grandchild_pid": grandchild.pid})

    pending_prompt = None

    def maybe_finish():
        if pending_prompt is None:
            return
        if len(REVERSE) and sum(1 for v in REVERSE.values() if v.get("done")) < len(REVERSE):
            return
        result = {"stopReason": "end_turn"}
        if os.environ.get("FAKE_RESULT_USAGE", "1") == "1":
            result["usage"] = {"input_tokens": 3, "output_tokens": 5}
        send({"jsonrpc": "2.0", "id": pending_prompt, "result": result})
        report({"kind": "prompt_result", "stopReason": "end_turn"})

    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        msg = json.loads(raw)

        if "method" in msg:
            method = msg["method"]
            rid = msg.get("id")

            if method == "initialize":
                send({"jsonrpc": "2.0", "id": rid, "result": {
                    "protocolVersion": 1,
                    "agentCapabilities": {
                        "loadSession": True,
                        "promptCapabilities": {"image": True, "audio": False,
                                               "embeddedContext": True},
                    },
                    "agentInfo": {"name": "fake-acp", "version": "0.0.1"},
                    "authMethods": [{"id": "login", "type": "terminal",
                                     "name": "Login with account"}],
                }})

            elif method == "session/new":
                send({"jsonrpc": "2.0", "id": rid, "result": {
                    "sessionId": "sess_fake_0001",
                    "modes": {"currentModeId": "default",
                              "availableModes": [{"id": "default", "name": "Default"}]},
                    "configOptions": [],
                }})

            elif method == "session/prompt":
                sid = "sess_fake_0001"
                send({"jsonrpc": "2.0", "method": "session/update", "params": {
                    "sessionId": sid, "update": {
                        "sessionUpdate": "agent_message_chunk",
                        "content": {"type": "text", "text": "Hello "}}}})
                send({"jsonrpc": "2.0", "method": "session/update", "params": {
                    "sessionId": sid, "update": {
                        "sessionUpdate": "agent_message_chunk",
                        "content": {"type": "text", "text": "world"}}}})
                send({"jsonrpc": "2.0", "method": "session/update", "params": {
                    "sessionId": sid, "update": {
                        "sessionUpdate": "agent_thought_chunk",
                        "content": {"type": "text", "text": "thinking about it"}}}})
                send({"jsonrpc": "2.0", "method": "session/update", "params": {
                    "sessionId": sid, "update": {
                        "sessionUpdate": "tool_call",
                        "toolCallId": "tool_1",
                        "name": "ReadFile",
                        "kind": "read",
                        "status": "pending",
                        "rawInput": {"path": "inside.txt", "api_key": SECRET}}}})
                send({"jsonrpc": "2.0", "method": "session/update", "params": {
                    "sessionId": sid, "update": {
                        "sessionUpdate": "tool_call_update",
                        "toolCallId": "tool_1",
                        "status": "completed",
                        "rawOutput": {"bytes": 12}}}})
                # 未建模的 kind 也不能丢
                send({"jsonrpc": "2.0", "method": "session/update", "params": {
                    "sessionId": sid, "update": {
                        "sessionUpdate": "usage_update",
                        "used": 42,
                        "size": 1000}}})

                if MODE == "normal":
                    REVERSE[9001] = {"method": "session/request_permission", "done": False}
                    REVERSE[9002] = {"method": "fs/read_text_file", "done": False}
                    REVERSE[9003] = {"method": "fs/read_text_file", "done": False}
                    REVERSE[9004] = {"method": "fs/write_text_file", "done": False}
                    REVERSE[9005] = {"method": "unknown/method", "done": False}
                    send({"jsonrpc": "2.0", "id": 9001, "method": "session/request_permission",
                          "params": {"sessionId": sid, "toolCall": {"toolCallId": "tool_1"},
                                     "options": [{"optionId": "allow_once", "name": "Allow once",
                                                  "kind": "allow_once"},
                                                 {"optionId": "reject", "name": "Reject",
                                                  "kind": "reject_once"}]}})
                    send({"jsonrpc": "2.0", "id": 9002, "method": "fs/read_text_file",
                          "params": {"sessionId": sid, "path": "inside.txt"}})
                    send({"jsonrpc": "2.0", "id": 9003, "method": "fs/read_text_file",
                          "params": {"sessionId": sid, "path": OUTSIDE}})
                    send({"jsonrpc": "2.0", "id": 9004, "method": "fs/write_text_file",
                          "params": {"sessionId": sid, "path": "inside.txt", "content": "nope"}})
                    send({"jsonrpc": "2.0", "id": 9005, "method": "unknown/method",
                          "params": {"anything": 1}})
                    pending_prompt = rid
                else:
                    send({"jsonrpc": "2.0", "id": rid,
                          "result": {"stopReason": "end_turn"}})

            elif method == "session/set_mode":
                send({"jsonrpc": "2.0", "id": rid, "result": {"currentModeId": "plan"}})

            elif method == "session/cancel":
                report({"kind": "cancel", "params": msg.get("params")})

            else:
                send({"jsonrpc": "2.0", "id": rid,
                      "error": {"code": -32601, "message": "fake harness 不认识 " + str(method)}})

        else:
            # 对我们发出去的反向请求的应答
            rid = msg.get("id")
            if rid in REVERSE:
                REVERSE[rid]["done"] = True
                report({"kind": "reverse_response", "id": rid,
                        "method": REVERSE[rid]["method"], "response": msg})
                maybe_finish()


main()
'''


class AcpTestBase(unittest.TestCase):
    """每个用例一套临时目录与事件库。"""

    mode = "normal"
    #: session/prompt 的结果里带不带 usage。
    result_usage = True

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-acp-")
        self.workdir = os.path.join(self.tmp, "work")
        self.data_dir = os.path.join(self.tmp, "data")
        os.makedirs(self.workdir)
        with open(os.path.join(self.workdir, "inside.txt"), "w", encoding="utf-8") as fh:
            fh.write("inside content" + chr(10))
        with open(os.path.join(self.tmp, "outside.txt"), "w", encoding="utf-8") as fh:
            fh.write("secret outside" + chr(10))

        self.harness_path = os.path.join(self.tmp, "fake_harness.py")
        with open(self.harness_path, "w", encoding="utf-8") as fh:
            fh.write(FAKE_HARNESS)

        self.report_path = os.path.join(self.tmp, "report.jsonl")
        self.store = EventStore(self.data_dir)
        self.session = None

    def tearDown(self):
        if self.session is not None:
            try:
                self.session.close()
            except Exception:
                pass
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---------- 工具 ----------

    def make_session(self, **kwargs):
        env = dict(os.environ)
        env["FAKE_REPORT"] = self.report_path
        env["FAKE_MODE"] = self.mode
        env["FAKE_OUTSIDE"] = os.path.join(self.tmp, "outside.txt")
        env["FAKE_RESULT_USAGE"] = "1" if self.result_usage else "0"
        self.session = AcpSession(
            harness="fake",
            argv=[sys.executable, self.harness_path],
            cwd=self.workdir,
            env=env,
            dialect=KimiDialect(),
            events=self.store,
            run_id="run_test_0001",
            stage_id="stg_test_0001",
            attempt_id="att_test_0001",
            agent_id="agent_test_0001",
            **kwargs
        )
        return self.session

    def report(self):
        out = []
        if not os.path.exists(self.report_path):
            return out
        with open(self.report_path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out

    def events(self):
        return self.store.read_run("run_test_0001")

    def event_types(self):
        return [e.type for e in self.events()]

    def reverse_response(self, method):
        for item in self.report():
            if item.get("kind") == "reverse_response" and item.get("method") == method:
                return item["response"]
        return None

    def wait_gone(self, pid, timeout=8.0):
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                os.kill(pid, 0)
            except OSError:
                return True
            time.sleep(0.05)
        return False


class PromptRoundTripCase(AcpTestBase):
    """initialize / session/new / session/prompt 一轮，取回拼接后的文本。"""

    def test_full_round_trip(self):
        session = self.make_session()
        session.start()

        events = self.events()
        types = [e.type for e in events]
        self.assertEqual(types[0], "process.started")
        self.assertIn("acp.initialize.completed", types)
        self.assertIn("acp.session.created", types)

        init_event = [e for e in events if e.type == "acp.initialize.completed"][0]
        self.assertEqual(init_event.payload["protocolVersion"], 1)
        self.assertEqual(init_event.actor, {"type": "harness", "id": "fake"})

        session_event = [e for e in events if e.type == "acp.session.created"][0]
        self.assertEqual(session_event.payload["session_id"], "sess_fake_0001")

        result = session.prompt("say hello")
        self.assertIsInstance(result, TurnResult)
        self.assertEqual(result.status, "completed")
        self.assertEqual(result.text, "Hello world")
        self.assertEqual(result.session_id, "sess_fake_0001")
        self.assertIsNone(result.error)
        self.assertEqual(result.usage, {"input_tokens": 3, "output_tokens": 5})

        # 事件顺序：turn.started 在 turn.completed 之前，agent.text 在中间。
        types = self.event_types()
        self.assertLess(types.index("turn.started"), types.index("agent.text"))
        self.assertLess(types.index("agent.text"), types.index("turn.completed"))
        self.assertEqual(types[-1], "turn.completed")

        # 文本事件拼起来的也是同一段文本
        text = "".join(
            e.payload.get("text", "") for e in self.events() if e.type == "agent.text"
        )
        self.assertEqual(text, "Hello world")

        session.close()

    def test_close_is_idempotent_and_kills_process_group(self):
        session = self.make_session()
        session.start()
        session.prompt("say hello")

        pids = [r for r in self.report() if r.get("kind") == "pids"]
        self.assertEqual(len(pids), 1)
        harness_pid = pids[0]["pid"]
        grandchild_pid = pids[0]["grandchild_pid"]

        session.close()
        session.close()  # 幂等

        self.assertTrue(session._host.exited)
        self.assertTrue(
            self.wait_gone(harness_pid), "harness 进程应已退出"
        )
        self.assertTrue(
            self.wait_gone(grandchild_pid), "同进程组的孙进程应一起被终止"
        )

        types = self.event_types()
        self.assertEqual(types[-1], "process.exited")
        exited = [e for e in self.events() if e.type == "process.exited"][0]
        self.assertIn(exited.payload["reason"], ("exited", "terminated", "killed"))

    def test_unmapped_update_kind_is_kept(self):
        session = self.make_session()
        session.start()
        session.prompt("say hello")

        types = self.event_types()
        self.assertIn("acp.session.update", types)
        unmapped = [e for e in self.events() if e.type == "acp.session.update"]
        self.assertTrue(unmapped)
        payload = unmapped[0].payload
        self.assertEqual(payload["session_update"], "usage_update")
        self.assertEqual(payload["update"]["used"], 42)

    def test_usage_falls_back_to_update_when_result_has_none(self):
        self.result_usage = False
        session = self.make_session()
        session.start()
        result = session.prompt("say hello")
        # session/prompt 的结果里没有 usage 时，用 update 的用量兜底
        self.assertEqual(result.usage, {"used": 42, "size": 1000})

    def test_frames_log_is_written_and_redacted(self):
        session = self.make_session()
        session.start()
        session.prompt("say hello")
        session.close()

        path = session.frames_path()
        self.assertTrue(path.exists(), "frames.jsonl 应该存在：%s" % path)
        raw = path.read_text(encoding="utf-8")
        self.assertNotIn(FAKE_SECRET, raw, "frames.jsonl 里不应出现密钥原值")
        self.assertIn("***", raw)

        lines = [json.loads(l) for l in raw.splitlines() if l.strip()]
        self.assertTrue(lines)
        for line in lines:
            self.assertIn(line["dir"], ("in", "out"))
            self.assertIn("frame", line)
        # 双向都记了
        dirs = {line["dir"] for line in lines}
        self.assertEqual(dirs, {"in", "out"})


class PermissionCase(AcpTestBase):
    """默认 deny_all：回 outcome.cancelled，并落两条权限事件。"""

    def test_permission_denied_by_default(self):
        session = self.make_session()
        session.start()
        result = session.prompt("say hello")

        self.assertEqual(result.status, "completed")

        response = self.reverse_response("session/request_permission")
        self.assertIsNotNone(response, "harness 应该收到权限请求的应答")
        outcome = response["result"]["outcome"]
        self.assertEqual(outcome["outcome"], "cancelled")

        types = self.event_types()
        self.assertIn("permission.requested", types)
        self.assertIn("permission.resolved", types)
        self.assertLess(
            types.index("permission.requested"), types.index("permission.resolved")
        )

        requested = [e for e in self.events() if e.type == "permission.requested"][0]
        self.assertEqual(requested.payload["outcome"], "cancelled")
        self.assertEqual(requested.payload["decided_by"], "deny_all")
        resolved = [e for e in self.events() if e.type == "permission.resolved"][0]
        self.assertEqual(resolved.payload["outcome"], "cancelled")

    def test_permission_policy_can_be_replaced(self):
        session = self.make_session(
            permission_policy=lambda params: {
                "outcome": {"outcome": "selected", "optionId": "allow_once"}
            }
        )
        session.start()
        session.prompt("say hello")

        response = self.reverse_response("session/request_permission")
        outcome = response["result"]["outcome"]
        self.assertEqual(outcome["outcome"], "selected")
        self.assertEqual(outcome["optionId"], "allow_once")

        requested = [e for e in self.events() if e.type == "permission.requested"][0]
        self.assertEqual(requested.payload["decided_by"], "policy")


class FsCase(AcpTestBase):
    """fs/read_text_file 与 fs/write_text_file。"""

    def test_read_inside_cwd_allowed(self):
        session = self.make_session()
        session.start()
        session.prompt("say hello")

        ok = self.reverse_response("fs/read_text_file")
        denied = [
            item for item in self.report()
            if item.get("kind") == "reverse_response"
            and item.get("id") == 9002
        ]
        self.assertTrue(denied)
        # 9002 是 cwd 之内的路径，应该拿到内容
        self.assertEqual(ok["result"]["content"], "inside content" + chr(10))

    def test_read_outside_cwd_rejected(self):
        session = self.make_session()
        session.start()
        session.prompt("say hello")

        outside = None
        for item in self.report():
            if item.get("kind") == "reverse_response" and item.get("id") == 9003:
                outside = item["response"]
        self.assertIsNotNone(outside)
        self.assertIn("error", outside)
        self.assertEqual(outside["error"]["code"], -32000)
        self.assertIn("超出工作目录", outside["error"]["message"])

    def test_write_always_rejected(self):
        session = self.make_session()
        session.start()
        session.prompt("say hello")

        write = None
        for item in self.report():
            if item.get("kind") == "reverse_response" and item.get("id") == 9004:
                write = item["response"]
        self.assertIsNotNone(write)
        self.assertIn("error", write)
        self.assertEqual(write["error"]["code"], -32000)

        # 被拒的写入不能落盘
        with open(os.path.join(self.workdir, "inside.txt"), "r", encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "inside content" + chr(10))

    def test_unhandled_reverse_request_gets_32601(self):
        session = self.make_session()
        session.start()
        result = session.prompt("say hello")

        unknown = None
        for item in self.report():
            if item.get("kind") == "reverse_response" and item.get("id") == 9005:
                unknown = item["response"]
        self.assertIsNotNone(unknown, "对端不能挂住，必须收到 -32601")
        self.assertIn("error", unknown)
        self.assertEqual(unknown["error"]["code"], -32601)
        # 对端没挂住：这一轮照样正常结束
        self.assertEqual(result.status, "completed")


class EventContractCase(AcpTestBase):
    """事件类型、顺序、seq 与 event_refs。"""

    def test_event_types_and_order(self):
        session = self.make_session()
        session.start()
        session.prompt("say hello")
        session.close()

        types = self.event_types()
        expected_prefix = [
            "process.started",
            "acp.initialize.completed",
            "acp.session.created",
            "turn.started",
        ]
        self.assertEqual(types[: len(expected_prefix)], expected_prefix)

        turn_types = types[types.index("turn.started") : types.index("turn.completed") + 1]
        self.assertEqual(
            turn_types,
            [
                "turn.started",
                "agent.text",
                "agent.text",
                "agent.thought",
                "tool.call.started",
                "tool.call.completed",
                "acp.session.update",
                "permission.requested",
                "permission.resolved",
                "turn.completed",
            ],
        )

        for event in self.events():
            self.assertIn(
                event.type,
                ALLOWED_EVENT_TYPES,
                "出现了契约 3.5 之外的事件类型：%s" % event.type,
            )

    def test_seq_strictly_increases(self):
        session = self.make_session()
        session.start()
        session.prompt("say hello")
        session.close()

        seqs = [e.seq for e in self.events()]
        self.assertTrue(seqs)
        for earlier, later in zip(seqs, seqs[1:]):
            self.assertLess(earlier, later, "seq 必须严格递增")

    def test_event_refs_are_this_turn_seqs(self):
        session = self.make_session()
        session.start()
        result = session.prompt("say hello")

        events = self.events()
        start_index = [i for i, e in enumerate(events) if e.type == "turn.started"][-1]
        end_index = [i for i, e in enumerate(events) if e.type == "turn.completed"][-1]
        expected = [e.seq for e in events[start_index : end_index + 1]]

        self.assertEqual(result.event_refs, expected)
        self.assertTrue(all(isinstance(s, int) for s in result.event_refs))
        self.assertTrue(all(s in [e.seq for e in events] for s in result.event_refs))

    def test_event_payload_and_actor_shape(self):
        session = self.make_session()
        session.start()
        session.prompt("say hello")

        for event in self.events():
            self.assertEqual(event.actor["type"], "harness")
            self.assertEqual(event.actor["id"], "fake")
            self.assertEqual(event.run_id, "run_test_0001")
            self.assertEqual(event.stage_id, "stg_test_0001")
            self.assertEqual(event.attempt_id, "att_test_0001")
            self.assertEqual(event.agent_id, "agent_test_0001")
            self.assertEqual(event.schema, 1)


class DialectCase(unittest.TestCase):
    """Kimi dialect 的形状（照 probe）。"""

    def setUp(self):
        self.dialect = KimiDialect()

    def test_initialize_params(self):
        params = self.dialect.initialize_params()
        self.assertEqual(params["protocolVersion"], 1)
        self.assertTrue(params["clientCapabilities"]["fs"]["readTextFile"])
        self.assertFalse(params["clientCapabilities"]["fs"]["writeTextFile"])
        self.assertFalse(params["clientCapabilities"]["terminal"])
        self.assertIn("name", params["clientInfo"])
        self.assertIn("version", params["clientInfo"])

    def test_session_new_params(self):
        params = self.dialect.session_new_params("/tmp/x", [])
        self.assertEqual(params["cwd"], "/tmp/x")
        self.assertEqual(params["mcpServers"], [])

        params = self.dialect.session_new_params(
            "/tmp/x",
            [{"name": "cafe-submit", "command": "python3", "args": ["s.py"], "env": {"A": "B"}}],
        )
        server = params["mcpServers"][0]
        self.assertEqual(server["name"], "cafe-submit")
        self.assertEqual(server["args"], ["s.py"])
        self.assertEqual(server["env"], [{"name": "A", "value": "B"}])

    def test_prompt_params(self):
        params = self.dialect.prompt_params("s1", "hi")
        self.assertEqual(params["sessionId"], "s1")
        self.assertEqual(params["prompt"], [{"type": "text", "text": "hi"}])

    def test_parse_update(self):
        specs = self.dialect.parse_update(
            {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "hi"}}
        )
        self.assertEqual(specs[0]["type"], "agent.text")
        self.assertEqual(specs[0]["payload"]["text"], "hi")

        specs = self.dialect.parse_update({"sessionUpdate": "tool_call", "toolCallId": "t1"})
        self.assertEqual(specs[0]["type"], "tool.call.started")

        # Kimi 2.10.0 实测：tool_call 用 title，不带 name
        specs = self.dialect.parse_update({
            "sessionUpdate": "tool_call", "toolCallId": "t2",
            "title": "select_tools", "status": "pending",
        })
        self.assertEqual(specs[0]["type"], "tool.call.started")
        self.assertEqual(specs[0]["payload"]["tool_name"], "select_tools")

        # 中间态 in_progress 不是 completed，收入 acp.session.update
        specs = self.dialect.parse_update({
            "sessionUpdate": "tool_call_update", "toolCallId": "t2",
            "status": "in_progress",
        })
        self.assertEqual(specs[0]["type"], "acp.session.update")

        # 显式 completed 才记 tool.call.completed
        specs = self.dialect.parse_update({
            "sessionUpdate": "tool_call_update", "toolCallId": "t2",
            "status": "completed",
        })
        self.assertEqual(specs[0]["type"], "tool.call.completed")

        # 无 status 的旧契约形状保持 completed
        specs = self.dialect.parse_update({"sessionUpdate": "tool_call_update", "toolCallId": "t1"})
        self.assertEqual(specs[0]["type"], "tool.call.completed")

        specs = self.dialect.parse_update({"sessionUpdate": "available_commands_update"})
        self.assertEqual(len(specs), 1)
        self.assertIn("type", specs[0])
        self.assertIn("payload", specs[0])

    def test_permission_options(self):
        options = self.dialect.permission_options(
            {"options": [{"optionId": "a", "kind": "allow_once"}, {"optionId": "b", "kind": "reject_once"}]}
        )
        self.assertEqual(len(options), 2)
        self.assertEqual(self.dialect.allow_option(options)["optionId"], "a")


if __name__ == "__main__":
    unittest.main(verbosity=2)
