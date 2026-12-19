#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T1 ZCode 专用驱动的测试（用假 ZCode 服务器，不起真实进程）。

运行：python3 tests/test_m9_zcode.py
"""

from __future__ import annotations

import base64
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

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from host.dialects import get_dialect  # noqa: E402
from host.zcode import ALLOWED_MODES, MODE_MAP, RUNTIME_PREFS, ZCodeSession  # noqa: E402

FAKE_SERVER = r'''
import base64, json, os, sys

MODE = os.environ.get("FAKE_ZC_MODE", "normal")
REPORT = os.environ.get("FAKE_ZC_REPORT", "")
state = {"replies": {}, "waiting": [], "command": {}, "params": [], "sid": "sess_z1"}

def log(obj):
    if REPORT:
        with open(REPORT, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(obj, ensure_ascii=False) + "\n")

def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()

def inner_frame(deltas):
    return {"payload": {"deltas": deltas}}

def send_fragments(frame_obj, fid, total=2, send_count=None):
    raw = json.dumps(frame_obj, ensure_ascii=False).encode("utf-8")
    b64 = base64.b64encode(raw).decode("ascii")
    mid = max(1, len(b64) // total)
    parts = [b64[i*mid:(i+1)*mid] for i in range(total - 1)]
    parts.append(b64[(total - 1) * mid:])
    order = list(range(total))
    order.reverse()   # 乱序到达
    count = total if send_count is None else send_count
    for i in order[:count]:
        send({"jsonrpc": "2.0", "method": "v4/conversation/frame", "params": {
            "kind": "fragment", "fragmentId": fid, "index": i,
            "total": total, "dataBase64": parts[i]}})

def continue_turn():
    if MODE == "missing_fragment":
        send_fragments(inner_frame([{"row": {"kind": "turnHeader", "state": "running"}}]),
                       "f_missing", total=2, send_count=1)
        send({"jsonrpc": "2.0", "method": "v4/conversation/frame", "params": {
            "kind": "frame", "frame": inner_frame([
                {"row": {"kind": "turnHeader", "state": "completedSuccess"}}])}})
        return
    if MODE == "permission":
        state["waiting"].append("perm")
        send({"jsonrpc": "2.0", "id": 9100, "method": "interaction/requestPermission",
              "params": {"sessionId": state["sid"],
                         "toolCall": {"title": "write_file", "rawInput": {"path": "/tmp/x"}},
                         "options": [{"optionId": "allow_once", "kind": "allow_once"},
                                     {"optionId": "reject", "kind": "reject_once"}]}})
        return
    # normal：两块分片（乱序）拼出一段带文本的帧，再发完成帧
    send_fragments(inner_frame([{"row": {"kind": "turnHeader", "state": "running"}},
                                {"row": {"kind": "text", "text": "hello "}},
                                {"row": {"kind": "text", "text": "world"}}]), "f1", total=2)
    send({"jsonrpc": "2.0", "method": "v4/conversation/frame", "params": {
        "kind": "frame", "frame": inner_frame([
            {"row": {"kind": "turnHeader", "state": "completedSuccess"}}])}})

def maybe_continue():
    if MODE == "permission" and "perm" in state["waiting"] and 9100 in state["replies"]:
        state["waiting"].remove("perm")
        log({"kind": "permission_response", "response": state["replies"][9100]})
        send({"jsonrpc": "2.0", "method": "v4/conversation/frame", "params": {
            "kind": "frame", "frame": inner_frame([
                {"row": {"kind": "turnHeader", "state": "completedSuccess"}}])}})
        return
    if state["waiting"]:
        return
    if state.get("after_prompt"):
        state["after_prompt"] = False
        continue_turn()

EXPECTED = [9001, 9002, 9003, 9004]

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    msg = json.loads(line)
    log({"kind": "recv", "msg": msg})

    if "method" in msg:
        method = msg["method"]
        rid = msg.get("id")
        params = msg.get("params") or {}
        if method == "v4/command":
            ctype = params.get("type")
            state["command"] = params
            if ctype == "createSession":
                send({"jsonrpc": "2.0", "id": rid, "result": {
                    "status": "accepted", "result": {"sessionId": state["sid"]}}})
            elif ctype == "switchModelConfig":
                send({"jsonrpc": "2.0", "id": rid, "result": {"status": "accepted"}})
                if MODE != "not_applied":
                    send({"jsonrpc": "2.0", "method": "v4/conversation/frame", "params": {
                        "kind": "frame", "frame": inner_frame([
                            {"patch": {"config": {"model": params["payload"]["model"]}}}])}})
            elif ctype == "sendText":
                send({"jsonrpc": "2.0", "id": rid, "result": {"status": "accepted"}})
                state["waiting"] = list(EXPECTED)
                send({"jsonrpc": "2.0", "id": 9001, "method": "session/requestRuntimePreferences",
                      "params": {"scope": "runtime-materialization", "sessionId": state["sid"]}})
                send({"jsonrpc": "2.0", "id": 9002, "method": "interaction/requestOfficialMcpAuthHeaders",
                      "params": {"mcpKey": "k", "pluginId": "p", "requestId": "r", "targetOrigin": "o", "workspace": "w"}})
                send({"jsonrpc": "2.0", "id": 9003, "method": "session/readReplyLanguage",
                      "params": {"sessionId": state["sid"]}})
                send({"jsonrpc": "2.0", "id": 9004, "method": "interaction/requestCredentialCipher",
                      "params": {"operation": "op", "requestId": "r", "value": "v"}})
                state["after_prompt"] = True
                maybe_continue()
            else:
                send({"jsonrpc": "2.0", "id": rid, "result": {"status": "accepted"}})
        elif method == "session/resume":
            send({"jsonrpc": "2.0", "id": rid, "result": {"settings": {"model": {
                "current": {"ref": "bigmodel-api-3/GLM-5.4"},
                "available": [{"ref": "bigmodel-api-3/GLM-5.4"},
                              {"ref": "bigmodel-api-3/GLM-5.3-Flash"}]}}}})
        elif method == "v4/conversation/subscribe":
            send({"jsonrpc": "2.0", "id": rid, "result": {"ok": True}})
        elif method == "session/cancel":
            log({"kind": "cancel", "params": params})
        else:
            send({"jsonrpc": "2.0", "id": rid, "result": {}})
    else:
        rid = msg.get("id")
        if rid in EXPECTED or rid == 9100:
            state["replies"][rid] = msg
            if rid in state["waiting"]:
                state["waiting"].remove(rid)
            log({"kind": "reply", "id": rid, "msg": msg})
            maybe_continue()
'''


class ZCodeBase(unittest.TestCase):
    mode = "normal"
    to_provider = "bigmodel-api-3/GLM-5.3-Flash"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="m9-zcode-"))
        self.script = self.tmp / "fake_zcode.py"
        self.script.write_text(FAKE_SERVER, encoding="utf-8")
        self.report = self.tmp / "report.jsonl"
        self.data = self.tmp / "data"
        self.store = EventStore(str(self.data))
        self.work = self.tmp / "work"
        self.work.mkdir()
        env = dict(os.environ)
        env["FAKE_ZC_MODE"] = self.mode
        env["FAKE_ZC_REPORT"] = str(self.report)
        self.session = ZCodeSession(
            harness="zcode", argv=[sys.executable, str(self.script)],
            cwd=str(self.work), env=env, events=self.store,
            run_id="run_z", stage_id="stg_z", attempt_id="att_z",
            agent_id="agent_z", model=self.to_provider,
            mcp_servers=[{"name": "cafe-submit", "command": "/usr/bin/python3",
                          "args": ["submit_server.py"],
                          "env": {"CAFE_MCP_STAGE_SPEC": "/tmp/spec.json",
                                  "CAFE_MCP_OUT_DIR": "/tmp/out"}}],
        )

    def tearDown(self):
        try:
            self.session.close()
        except Exception:
            pass
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def lines(self):
        if not self.report.is_file():
            return []
        return [json.loads(l) for l in self.report.read_text(encoding="utf-8").splitlines() if l.strip()]

    def first(self, predicate):
        for row in self.lines():
            if predicate(row):
                return row
        return None


class HandshakeCase(ZCodeBase):
    def test_create_session_params_and_env_array(self):
        self.session.start()
        self.assertEqual(self.session.session_id, "sess_z1")
        recv = self.first(lambda r: r.get("kind") == "recv"
                          and r["msg"].get("method") == "v4/command"
                          and r["msg"].get("params", {}).get("type") == "createSession")
        params = recv["msg"]["params"]
        for key in ("commandId", "clientId", "sessionId", "issuedAt", "type", "payload"):
            self.assertIn(key, params)
        self.assertIsNone(params["sessionId"])
        self.assertEqual(params["clientId"], "model-cafe")
        payload = params["payload"]
        self.assertIn("workspaceId", payload)
        self.assertEqual(payload["config"]["planEnabled"], False)
        server = payload["mcpServers"][0]
        self.assertIsInstance(server["env"], list)
        self.assertEqual(set(server["env"][0]), {"name", "value"})
        self.assertNotIn("model", payload["config"])  # createSession 不许带模型

    def test_reverse_requests_answered(self):
        self.session.start()
        turn = self.session.prompt("你好")
        self.assertEqual(turn.status, "completed")
        reply = self.first(lambda r: r.get("kind") == "reply" and r.get("id") == 9001)
        self.assertIsNotNone(reply, "RuntimePreferences 没被应答")
        result = reply["msg"].get("result")
        self.assertEqual(result, RUNTIME_PREFS)
        for rid in (9002, 9003, 9004):
            got = self.first(lambda r, rid=rid: r.get("kind") == "reply" and r.get("id") == rid)
            self.assertIsNotNone(got, rid)
            self.assertIn("error", got["msg"])  # 明确回错误

    def test_model_switch_payload_and_verified(self):
        self.session.start()
        self.assertEqual(self.session.model_applied, self.to_provider)
        recv = self.first(lambda r: r.get("kind") == "recv"
                          and r["msg"].get("method") == "v4/command"
                          and r["msg"].get("params", {}).get("type") == "switchModelConfig")
        payload = recv["msg"]["params"]["payload"]
        self.assertEqual(payload["model"], self.to_provider)
        self.assertIn("thought", payload)
        self.assertTrue(payload["thought"])
        self.assertIn("baseRevision", recv["msg"]["params"])


class ModelNotAppliedCase(ZCodeBase):
    mode = "not_applied"

    def test_accepted_without_effect_is_rejected(self):
        with self.assertRaises(PlatformError):
            self.session.start()


class FragmentCase(ZCodeBase):
    def test_out_of_order_fragments_reassemble_to_answer(self):
        self.session.start()
        turn = self.session.prompt("你好")
        self.assertEqual(turn.status, "completed")
        self.assertIn("hello", turn.text)
        self.assertIn("world", turn.text)


class MissingFragmentCase(ZCodeBase):
    mode = "missing_fragment"

    def test_missing_fragment_raises_protocol_error(self):
        self.session.start()
        with self.assertRaises(PlatformError) as caught:
            self.session.prompt("你好")
        self.assertEqual(caught.exception.category.value, "protocol_error")


class PermissionCase(ZCodeBase):
    mode = "permission"

    def test_readonly_policy_denies_write_tool(self):
        from runner import readonly as readonly_mod
        self.session.permission_policy = readonly_mod.readonly_policy
        self.session.start()
        self.session.prompt("写文件")
        reply = self.first(lambda r: r.get("kind") == "permission_response")
        self.assertIsNotNone(reply)
        outcome = reply["response"]["result"]["outcome"]["outcome"]
        self.assertEqual(outcome, "cancelled")


class ModeAndEventCase(ZCodeBase):
    def test_six_modes_in_mapping(self):
        self.assertEqual(set(ALLOWED_MODES),
                         {"ask", "acceptEdits", "plan", "auto", "readOnly", "bypass"})
        self.assertEqual(MODE_MAP["readonly"], "readOnly")
        self.assertEqual(MODE_MAP["edit"], "acceptEdits")

    def test_events_and_frame_log(self):
        self.session.start()
        self.session.prompt("你好")
        self.session.close()
        events = self.store.read(after_seq=0, limit=1000)
        types = {e.type for e in events}
        allowed = {"process.started", "process.exited", "acp.session.created",
                   "turn.started", "turn.completed", "turn.failed", "agent.text"}
        self.assertTrue(types <= allowed, sorted(types - allowed))
        self.assertIn("acp.session.created", types)
        self.assertIn("turn.completed", types)
        frames = self.session.frames_path()
        self.assertTrue(Path(frames).is_file(), frames)
        self.assertTrue(Path(frames).read_text(encoding="utf-8").strip())

    def test_dialect_registered_as_zcode(self):
        d = get_dialect("zcode")
        self.assertEqual(d.name, "zcode")


@unittest.skipUnless(os.environ.get("CAFE_RUN_REAL_ZCODE") == "1",
                     "真实 ZCode 需要额度；默认跳过")
class RealZCodeCase(unittest.TestCase):
    def test_real_round(self):
        pass


if __name__ == "__main__":
    unittest.main(verbosity=1)
