#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T3 DSH 一次性驱动的测试（不起真实 DSH）。

运行：python3 tests/test_m9_dsh.py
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

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from host.dsh import (  # noqa: E402
    API_KEY_ENV, DshSession, EVENT_TYPE_MAP, build_argv, build_overlay, parse_event_line,
)

FAKE_DSH = r'''#!/usr/bin/env python3
import json, os, sys
report = os.environ.get("FAKE_DSH_REPORT")
if report:
    with open(report, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"argv": sys.argv}) + "\n")
print(json.dumps({"type": "text", "text": "dsh 回答"}))
print(json.dumps({"type": "tool_call", "name": "mcp__cafe-submit__submit_artifact"}))
print(json.dumps({"type": "done"}))
'''


class ArgvCase(unittest.TestCase):
    def test_readonly_args(self):
        argv = build_argv("readonly", prompt="干活")
        self.assertIn("--permission-mode", argv)
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "read-only")
        self.assertIn("--profile", argv)
        self.assertEqual(argv[argv.index("--profile") + 1], "headless")
        self.assertIn("--json", argv)

    def test_edit_args(self):
        argv = build_argv("edit", prompt="改文件")
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "workspace-write")
        self.assertEqual(argv[argv.index("--approval-policy") + 1], "ask")

    def test_never_danger_full_access_any_path(self):
        for mode in ("readonly", "plan", "edit"):
            for overlay in (None, "/tmp/x.json"):
                argv = build_argv(mode, overlay_path=overlay, prompt="p")
                self.assertNotIn("danger-full-access", " ".join(argv))
        for bad in ("auto", "bypass", "danger-full-access", "yolo", ""):
            with self.assertRaises(PlatformError):
                build_argv(bad, prompt="p")

    def test_patch_overlay_shape(self):
        servers = [{"name": "cafe-submit", "command": "python3",
                    "args": ["submit_server.py"],
                    "env": {"CAFE_MCP_STAGE_SPEC": "/tmp/spec.json"}}]
        tmp = tempfile.mkdtemp(prefix="m9-dsh-ov-")
        try:
            path = build_overlay(servers, os.path.join(tmp, "overlay.json"), cwd="/work")
            doc = json.loads(Path(path).read_text(encoding="utf-8"))
            entry = doc[0]["insert"][0]
            self.assertEqual(entry["name"], "@deepseek-ai/dsh-mcp-client")
            cfg = entry["config"]
            self.assertEqual(cfg["serverName"], "cafe-submit")
            self.assertEqual(cfg["transport"], "stdio")
            self.assertEqual(cfg["command"], "python3")
            self.assertEqual(cfg["args"], ["submit_server.py"])
            self.assertEqual(cfg["env"]["CAFE_MCP_STAGE_SPEC"], "/tmp/spec.json")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_parse_event_lines_types_closed(self):
        allowed = {"agent.text", "tool.call.started", "tool.call.completed",
                   "turn.completed", "turn.failed", "acp.session.update"}
        lines = [
            json.dumps({"type": "text", "text": "hi"}),
            json.dumps({"type": "tool_call", "name": "x"}),
            json.dumps({"type": "done"}),
            json.dumps({"type": "brand_new_kind", "foo": 1}),
            "not json at all",
        ]
        parsed = [parse_event_line(line) for line in lines]
        self.assertIsNone(parsed[4])
        for spec in parsed[:4]:
            self.assertIn(spec["type"], allowed)
        self.assertEqual(parsed[3]["type"], "acp.session.update")
        self.assertEqual(parsed[0]["payload"]["text"], "hi")


class SessionCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="m9-dsh-"))
        self.script = self.tmp / "fake_dsh.py"
        self.script.write_text(FAKE_DSH, encoding="utf-8")
        os.chmod(self.script, 0o755)
        self.report = self.tmp / "report.jsonl"
        self.store = EventStore(str(self.tmp / "data"))
        self.work = self.tmp / "work"
        self.work.mkdir()

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make(self, mode="readonly", env=None, mcp=None):
        merged = dict(os.environ)
        merged.setdefault("FAKE_DSH_REPORT", str(self.report))
        if env is not None:
            merged = env
        return DshSession(
            harness="dsh", argv=[str(self.script)],
            cwd=str(self.work), env=merged, events=self.store, run_id="run_d",
            stage_id="stg_d", attempt_id="att_d", agent_id="agent_d",
            mcp_servers=mcp if mcp is not None else [
                {"name": "cafe-submit", "command": "python3", "args": ["submit_server.py"]}],
            mode=mode,
        )

    def test_missing_api_key_raises_and_names_variable(self):
        env = dict(os.environ)
        env.pop(API_KEY_ENV, None)
        session = self.make(env=env)
        with self.assertRaises(PlatformError) as caught:
            session.start()
        self.assertIn(API_KEY_ENV, caught.exception.message)
        self.assertEqual(caught.exception.category.value, "precondition_failed")

    def test_prompt_once_then_second_raises(self):
        env = dict(os.environ)
        env[API_KEY_ENV] = "fake-test-value-not-a-real-key"
        env["FAKE_DSH_REPORT"] = str(self.report)
        session = self.make(env=env)
        session.start()
        turn = session.prompt("只回答一次")
        self.assertEqual(turn.status, "completed")
        self.assertIn("dsh 回答", turn.text)
        with self.assertRaises(PlatformError) as caught:
            session.prompt("第二次")
        self.assertIn("一次性", caught.exception.message)

    def test_requires_resume_rejected(self):
        env = dict(os.environ)
        env[API_KEY_ENV] = "fake-test-value-not-a-real-key"
        session = self.make(env=env)
        session.requires_resume = True
        with self.assertRaises(PlatformError) as caught:
            session.start()
        self.assertIn("DSH 只能跑一次性阶段", caught.exception.message)

    def test_events_and_overlay_written(self):
        env = dict(os.environ)
        env[API_KEY_ENV] = "fake-test-value-not-a-real-key"
        env["FAKE_DSH_REPORT"] = str(self.report)
        session = self.make(env=env)
        session.start()
        turn = session.prompt("请回答")
        self.assertEqual(turn.status, "completed")
        # overlay 写到了帧目录旁，且带 --patch
        overlay = session.frames_path().parent / "dsh-mcp-overlay.json"
        self.assertTrue(overlay.is_file(), overlay)
        rec = json.loads(self.report.read_text(encoding="utf-8").splitlines()[0])
        argv = rec["argv"]
        self.assertIn("--patch", argv)
        self.assertIn("--json", argv)
        self.assertIn("headless", argv)
        # 2026-12-15 实测：--patch 是启动器选项，必须在 --json 这类应用参数之前
        self.assertLess(argv.index("--patch"), argv.index("--json"))
        self.assertNotIn("danger-full-access", " ".join(argv))
        types = {e.type for e in self.store.read(after_seq=0, limit=1000)}
        self.assertIn("agent.text", types)
        self.assertIn("turn.completed", types)
        self.assertTrue(types <= {"process.started", "process.exited", "turn.started",
                                  "turn.completed", "turn.failed", "agent.text",
                                  "tool.call.started", "tool.call.completed",
                                  "acp.session.update"}, sorted(types))


if __name__ == "__main__":
    unittest.main(verbosity=1)
