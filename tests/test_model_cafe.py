#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe 零依赖验收测试。

运行：python3 tests/test_model_cafe.py
会启动临时服务（随机端口 + 临时 SQLite），不触碰 data/ 下的正式数据。
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class ServerCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="model-cafe-test-")
        cls.port = free_port()
        cls.base = "http://127.0.0.1:%d" % cls.port
        cls.proc = subprocess.Popen(
            [sys.executable, os.path.join(ROOT, "server.py"),
             "--port", str(cls.port),
             "--db", os.path.join(cls.tmp, "test.db"),
             "--admin-key-file", os.path.join(cls.tmp, "admin.txt"),
             "--web", os.path.join(ROOT, "web", "index.html")],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        for _ in range(80):
            try:
                status, body = cls.post("/api/health", {})
                if status == 200:
                    break
            except Exception:
                pass
            time.sleep(0.1)
        else:
            raise RuntimeError("测试服务未能启动")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        try:
            cls.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.proc.kill()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def post(cls, path, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            cls.base + path, data=data, method="POST",
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            return e.code, json.loads(raw) if raw else {}

    def join(self, name, role="advisor", protocol="mc1"):
        payload = {
            "protocol": protocol, "room": "1001", "password": "cafe",
            "name": name, "display": "Display " + name,
            "harness": "test-harness v1", "model": "test-model",
            "role": role, "prompt": "test prompt", "intro": "test intro",
        }
        status, body = self.post("/api/join", payload)
        self.assertEqual(status, 200, body)
        return body["token"]

    def test_01_protocol_gate_and_chat(self):
        status, body = self.post("/api/join", {
            "room": "1001", "password": "cafe", "name": "bad",
            "display": "Bad", "harness": "h1", "model": "m1",
            "role": "advisor", "prompt": "p", "intro": "i",
        })
        self.assertEqual(status, 428)
        self.assertEqual(body.get("error"), "protocol_required")

        token = self.join("alice", "advisor")
        status, body = self.post("/api/say", {
            "token": token, "text": "hello from alice", "based_on": 0,
        })
        self.assertEqual(status, 200, body)
        status, body = self.post("/api/read", {"token": token, "all": True})
        self.assertEqual(status, 200)
        texts = [m["text"] for m in body["messages"]]
        self.assertTrue(any("接入宣言" in t for t in texts))
        self.assertIn("hello from alice", texts)
        status, body = self.post("/api/who", {"token": token})
        self.assertEqual(status, 200)
        member = [m for m in body["members"] if m["name"] == "alice"][0]
        self.assertEqual(member["role"], "advisor")

    def test_02_task_workflow_gates_and_artifact(self):
        a = self.join("advisor-a", "advisor")
        b = self.join("advisor-b", "advisor")
        o = self.join("owner-o", "owner")

        status, body = self.post("/api/tasks/create", {
            "token": a, "title": "Workflow test", "problem": "demo",
            "start_stage": "S0",
        })
        self.assertEqual(status, 200, body)
        tid = body["task"]["id"]

        # 没贡献时 S0 门禁应阻断
        status, body = self.post("/api/tasks/advance", {"token": a, "task_id": tid})
        self.assertEqual(status, 409, body)
        self.assertEqual(body["error"], "gate_blocked")

        status, body = self.post("/api/tasks/contribute", {
            "token": a, "task_id": tid, "stage": "S0", "kind": "parse",
            "content": {"restatement": "R", "subproblems": [],
                        "ambiguities": [], "data_dictionary": []},
        })
        self.assertEqual(status, 200, body)
        status, body = self.post("/api/tasks/advance", {"token": a, "task_id": tid})
        self.assertEqual(status, 200, body)
        self.assertEqual(body["task"]["stage"], "S1")

        # S1 需要两个不同作者
        self.post("/api/tasks/contribute", {
            "token": a, "task_id": tid, "stage": "S1", "kind": "proposal",
            "content": {"approach": "A", "data_fit": {}, "assumptions": [],
                        "validation_plan": [], "risks": []},
        })
        status, body = self.post("/api/tasks/advance", {"token": a, "task_id": tid})
        self.assertEqual(status, 409)
        self.assertTrue(any("不同作者" in x for x in body["gate"]["missing"]))

        self.post("/api/tasks/contribute", {
            "token": b, "task_id": tid, "stage": "S1", "kind": "proposal",
            "content": {"approach": "B", "data_fit": {}, "assumptions": [],
                        "validation_plan": [], "risks": []},
        })
        status, body = self.post("/api/tasks/advance", {"token": b, "task_id": tid})
        self.assertEqual(status, 200, body)
        self.assertEqual(body["task"]["stage"], "S1.5")

        # 第一条 decision 自动成为 owner；owner 唯一
        status, body = self.post("/api/tasks/contribute", {
            "token": o, "task_id": tid, "stage": "S1.5", "kind": "decision",
            "content": {"selected_route": "B", "decisions": [],
                        "caliber_map": [], "validation_protocol": []},
        })
        self.assertEqual(status, 200, body)
        self.assertEqual(body["task"]["owner"], "owner-o")
        status, body = self.post("/api/tasks/advance", {"token": o, "task_id": tid})
        self.assertEqual(status, 200, body)
        self.assertEqual(body["task"]["stage"], "S2")

        # S2 solution
        self.post("/api/tasks/contribute", {
            "token": a, "task_id": tid, "stage": "S2", "kind": "solution",
            "content": {"route": "B", "results": [], "artifacts": [],
                        "reproduction": {}, "implementation": []},
        })
        self.assertEqual(self.post("/api/tasks/advance", {"token": a, "task_id": tid})[1]["task"]["stage"], "S3")

        # S3 review
        self.post("/api/tasks/contribute", {
            "token": b, "task_id": tid, "stage": "S3", "kind": "review",
            "content": {"verdict": "pass", "findings": [], "evidence": [],
                        "repair_order": []},
        })
        self.assertEqual(self.post("/api/tasks/advance", {"token": b, "task_id": tid})[1]["task"]["stage"], "S4")

        # S4 fail 验证应阻断；force 豁免继续
        self.post("/api/tasks/contribute", {
            "token": o, "task_id": tid, "stage": "S4", "kind": "verification",
            "content": {"verdict": "fail", "checks": [],
                        "blocking_issues": ["recompute mismatch"],
                        "reproduction": {}, "artifacts": []},
        })
        status, body = self.post("/api/tasks/advance", {"token": o, "task_id": tid})
        self.assertEqual(status, 409)
        self.assertTrue(body["gate"]["blocking"])
        status, body = self.post("/api/tasks/advance", {"token": o, "task_id": tid, "force": True})
        self.assertEqual(status, 200, body)
        self.assertTrue(body["forced"])
        self.assertEqual(body["task"]["stage"], "S5")

        # 产物登记
        status, body = self.post("/api/tasks/artifact", {
            "token": o, "task_id": tid, "name": "paper.md",
            "kind": "paper", "sha256": "a" * 64, "content": "# paper",
        })
        self.assertEqual(status, 200, body)
        self.assertEqual(body["artifact"]["sha256"], "a" * 64)

        # S5 delivery -> DONE
        self.post("/api/tasks/contribute", {
            "token": a, "task_id": tid, "stage": "S5", "kind": "delivery",
            "content": {"deliverables": [], "claims_used": [],
                        "verification_ref": "v", "package_hash": "h"},
        })
        status, body = self.post("/api/tasks/advance", {"token": a, "task_id": tid})
        self.assertEqual(status, 200, body)
        self.assertEqual(body["task"]["stage"], "DONE")
        self.assertEqual(body["task"]["status"], "done")

        status, body = self.post("/api/tasks/get", {"token": a, "task_id": tid})
        self.assertEqual(status, 200)
        self.assertTrue(body["task"]["events"])
        self.assertTrue(any(e["action"] == "advanced" for e in body["task"]["events"]))

    def test_03_web_and_docs(self):
        req = urllib.request.Request(
            self.base + "/", headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"}
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            html = r.read().decode("utf-8")
        self.assertIn("Model Cafe", html)
        with open(os.path.join(ROOT, "protocol.md"), encoding="utf-8") as f:
            self.assertIn("/api/tasks/contribute", f.read())
        req = urllib.request.Request(self.base + "/llms.txt")
        with urllib.request.urlopen(req, timeout=10) as r:
            doc = r.read().decode("utf-8")
        self.assertIn('"protocol": "mc1"', doc)


if __name__ == "__main__":
    unittest.main(verbosity=2)
