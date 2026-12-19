#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Workbench 端到端验收测试（零第三方依赖，HTTP + 真实本地管线）。

运行：python3 tests/test_workbench.py

覆盖：
- 静态页面 / bootstrap；
- 工作流创建、画布编辑保存、MANIFEST 重算与十项校验；
- 导出分享包 → 下载 zip → 上传解包 → 导入体检 → 只读试跑 → 安装；
- L2 run.start 提议 → 人类批准 → demo 全链路执行成功（阶段/产物/事件）；
- 助手只读查询与只读提议边界（不能批准）；
- provider 四道闸迁移计划 + binding.apply_update 审批写盘；
- SSE 事件流（按 seq、可续传）。
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM = ROOT / "platform"
if str(PLATFORM) not in sys.path:
    sys.path.insert(0, str(PLATFORM))

import flowpkg  # noqa: E402
from workbench.app import WorkbenchApp  # noqa: E402
from workbench.server import WorkbenchServer  # noqa: E402


class WorkbenchHttpBase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="wb-test-"))
        self.app = WorkbenchApp(workspace=self.tmp / "ws")
        self.server = WorkbenchServer(self.app, port=0)
        self.server.start_background()
        self.base = "http://127.0.0.1:%d" % self.server.port

    def tearDown(self):
        try:
            self.server.shutdown()
        except Exception:
            pass
        try:
            self.server.server_close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def request(self, method, path, body=None, timeout=45):
        raw = None
        headers = {}
        if body is not None:
            raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(self.base + path, data=raw, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                ctype = resp.headers.get("Content-Type", "")
                if "application/json" in ctype:
                    return resp.status, json.loads(data.decode("utf-8")), resp.headers
                return resp.status, data, resp.headers
        except urllib.error.HTTPError as exc:
            data = exc.read()
            try:
                payload = json.loads(data.decode("utf-8"))
            except Exception:
                payload = data
            return exc.code, payload, exc.headers

    def wait_run(self, run_id, timeout=35):
        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            st, detail, _ = self.request("GET", "/api/runs/" + run_id)
            if st == 200:
                last = detail
                if detail.get("run", {}).get("state") in (
                    "succeeded", "failed", "blocked", "cancelled"
                ):
                    return detail
            time.sleep(0.35)
        self.fail("运行没有在 %ss 内进入终态，最后状态：%r" % (timeout, last))


class WorkbenchApiTest(WorkbenchHttpBase):
    def test_01_static_and_bootstrap(self):
        st, body, _ = self.request("GET", "/")
        self.assertEqual(st, 200)
        text = body.decode("utf-8")
        self.assertIn("Model Cafe", text)
        self.assertIn("Agent 协作工作台", text)
        st, js, _ = self.request("GET", "/static/js/app.js")
        self.assertEqual(st, 200)
        self.assertIn(b"handleRoute", js)
        self.assertIn(b"startRouter", js)
        for mod in (
            "editor", "canvas", "workflows", "inspector", "binding", "runmodal",
            "runs", "agents", "approvals", "share", "providers", "system",
            "harness", "assistant", "overview",
        ):
            st, mod_js, _ = self.request("GET", "/static/js/views/%s.js" % mod)
            self.assertEqual(st, 200, mod)
            self.assertIn(b"export", mod_js)
        st, canvas_js, _ = self.request("GET", "/static/js/views/canvas.js")
        self.assertIn(b"mountCanvas", canvas_js)
        self.assertIn(b"cv-mini", canvas_js)
        st, css, _ = self.request("GET", "/static/css/tokens.css")
        self.assertEqual(st, 200)
        self.assertIn(b"--surface", css)
        self.assertIn(b"--radius-md", css)
        st, canvas_css, _ = self.request("GET", "/static/css/canvas.css")
        self.assertEqual(st, 200)
        self.assertIn(b".cv-viewport", canvas_css)

        st, boot, _ = self.request("GET", "/api/bootstrap")
        self.assertEqual(st, 200)
        self.assertTrue(boot["ok"])
        self.assertIn("local_harnesses", boot["catalog"])
        wf_ids = {w["id"] for w in boot["workflows"]}
        self.assertIn("multi-agent-mathematical-modeling", wf_ids)
        self.assertIn("plan-then-review", wf_ids)
        self.assertIn("review-then-fix", wf_ids)
        math_wf = [w for w in boot["workflows"] if w["id"] == "multi-agent-mathematical-modeling"][0]
        self.assertEqual(math_wf["node_count"], 30)
        self.assertEqual(math_wf["role_count"], 30)
        binding_ids = {b["id"] for b in boot["bindings"]}
        self.assertIn("demo", binding_ids)
        self.assertIn("kimi", binding_ids)
        self.assertIn("math-modeling", binding_ids)
        demo = [b for b in boot["bindings"] if b["id"] == "demo"][0]
        self.assertTrue(demo["text"])
        self.assertIn("assistant", demo)
        harnesses = {h["name"]: h for h in boot["harnesses"]}
        self.assertIn("demo", harnesses)
        self.assertTrue(harnesses["demo"]["simulated"])
        providers = {p["provider"]: p for p in boot["providers"]}
        self.assertTrue(providers["demo-local"]["passed"])
        self.assertIn("context_params", providers["moonshot"]["missing_gates"])

        st, pf, _ = self.request("POST", "/api/workflows/plan-then-review/preflight", {
            "binding_id": "demo",
        })
        self.assertEqual(st, 200, pf)
        self.assertTrue(pf["runnable"], pf)
        self.assertEqual(pf["unsupported_nodes"], [])
        # 讨论池与人类节点可以编辑、可以通过十项校验，但当前工头不执行，体检要明说。
        st, blocked, _ = self.request("POST", "/api/workflows/review-then-fix/preflight", {
            "binding_id": "demo",
        })
        self.assertEqual(st, 200)
        self.assertFalse(blocked["runnable"])
        node_types = {n["type"] for n in blocked["unsupported_nodes"]}
        self.assertEqual(node_types, {"discussion_pool", "human"})

    def test_01b_invalid_int_query_params_are_400(self):
        for path, fragment in (
            ("/api/artifacts/art_missing/content?start=abc", "start 必须是整数"),
            ("/api/artifacts/art_missing/content?length=true", "length 必须是整数"),
            ("/api/events?after=abc", "after 必须是整数"),
            ("/api/runs?limit=abc", "limit 必须是整数"),
        ):
            st, res, _ = self.request("GET", path)
            self.assertEqual(st, 400, (path, res))
            self.assertIn(fragment, json.dumps(res, ensure_ascii=False), path)

    def test_02_workflow_edit_manifest_and_validation(self):
        st, created, _ = self.request("POST", "/api/workflows", {
            "id": "edit-test",
            "name": "编辑测试工作流",
            "template": "blank",
        })
        self.assertEqual(st, 200, created)
        self.assertEqual(created["id"], "edit-test")
        self.assertTrue(created["validation"]["ok"])
        old_hash = created["workflow_hash"]

        flow = created["flow"]
        flow["nodes"][0]["title"] = "执行并交付"
        flow["nodes"][0]["prompt"]["template"] = "任务：\n{{ input.brief }}\n请提交 result。"
        flow["nodes"].append({
            "id": "n_report",
            "type": "agent_stage",
            "title": "汇总报告",
            "role": "worker",
            "mode": "readonly",
            "prompt": {
                "template": "基于上游结果写摘要：\n{{ input.result }}",
                "variables": ["input.result"],
            },
            "inputs": [
                {"id": "result", "type": "file", "label": "上游产物",
                 "from": "n_execute.result", "required": True},
            ],
            "outputs": [
                {"id": "report", "type": "file", "label": "报告",
                 "path": "report.md", "required": True},
            ],
            "timeout_s": 300,
        })
        meta = created["meta"]
        meta.setdefault("ui", {}).setdefault("positions", {})
        meta["ui"]["positions"]["n_execute"] = {"x": 80, "y": 70}
        meta["ui"]["positions"]["n_report"] = {"x": 390, "y": 70}
        files = dict(created["files"])
        files["prompts/worker.system.md"] = "你是测试执行者；不要编造。\n"
        files["prompts/extra-note.md"] = "工作流附加说明\n"

        st, saved, _ = self.request("PUT", "/api/workflows/edit-test", {
            "flow": flow, "meta": meta, "files": files,
        })
        self.assertEqual(st, 200, saved)
        self.assertTrue(saved["saved"])
        self.assertTrue(saved["validation"]["ok"], saved["validation"])
        self.assertNotEqual(saved["workflow_hash"], old_hash)
        self.assertEqual(saved["flow"]["nodes"][0]["title"], "执行并交付")
        self.assertIn("prompts/extra-note.md", saved["files"])

        pkg = self.app.workflows_dir / "edit-test"
        manifest = json.loads((pkg / "MANIFEST.sha256.json").read_text(encoding="utf-8"))
        listed = {item["path"] for item in manifest["files"]}
        self.assertIn("prompts/extra-note.md", listed)
        self.assertIn("prompts/worker.system.md", listed)
        self.assertEqual(manifest["workflow_hash"], saved["workflow_hash"])

        st, val, _ = self.request("POST", "/api/workflows/edit-test/validate", {})
        self.assertEqual(st, 200)
        self.assertTrue(val["ok"])

        # 故意引入悬空 schema 引用：保存应成功（草稿可存），但校验必须报错。
        bad = json.loads(json.dumps(saved["flow"]))
        bad["nodes"][1]["outputs"][0]["schema"] = "schemas/not-exist.json"
        st, draft, _ = self.request("PUT", "/api/workflows/edit-test", {
            "flow": bad, "meta": saved["meta"], "files": saved["files"],
        })
        self.assertEqual(st, 200)
        self.assertFalse(draft["validation"]["ok"])
        self.assertTrue(any("schema" in f["message"] for f in draft["validation"]["findings"]))

        # 包内符号链接不能被当成写文件通道：写 prompts/evil/pwn.md 必须拒绝
        outside = self.tmp / "outside-pkg-dir"
        outside.mkdir(exist_ok=True)
        evil_link = pkg / "prompts" / "evil"
        if evil_link.is_symlink() or evil_link.exists():
            if evil_link.is_symlink() or evil_link.is_file():
                evil_link.unlink()
        evil_link.symlink_to(outside, target_is_directory=True)
        try:
            st, blocked_write, _ = self.request("PUT", "/api/workflows/edit-test", {
                "flow": saved["flow"], "meta": saved["meta"],
                "files": {"prompts/evil/pwn.md": "should not escape"},
            })
            self.assertEqual(st, 400, blocked_write)
            self.assertFalse((outside / "pwn.md").exists())
        finally:
            if evil_link.is_symlink():
                evil_link.unlink()

        # 未知模板明确拒绝
        st, bad_template, _ = self.request("POST", "/api/workflows", {
            "id": "bad-template", "name": "坏模板", "template": "no-such-template",
        })
        self.assertEqual(st, 400, bad_template)

    def test_03_export_upload_inspect_trial_install(self):
        st, exported, _ = self.request(
            "POST", "/api/workflows/plan-then-review/export",
            {"name": "share-test", "git": False},
        )
        self.assertEqual(st, 200, exported)
        self.assertTrue(exported["ok"])
        self.assertGreaterEqual(exported["files"], 5)
        zip_path = Path(exported["zip_path"])
        self.assertTrue(zip_path.is_file())

        st, blob, headers = self.request("GET", exported["download_url"])
        self.assertEqual(st, 200)
        self.assertTrue(blob[:2] == b"PK")
        self.assertGreater(len(blob), 300)

        b64 = base64.b64encode(zip_path.read_bytes()).decode("ascii")
        st, uploaded, _ = self.request("POST", "/api/imports/upload", {
            "filename": "share-test.zip", "data_base64": b64,
        })
        self.assertEqual(st, 200, uploaded)
        self.assertTrue(Path(uploaded["path"]).is_dir())

        st, report, _ = self.request("POST", "/api/imports/inspect", {
            "path": uploaded["path"], "binding_id": "demo", "trial": False,
        })
        self.assertEqual(st, 200, report)
        self.assertTrue(report["ok"], report)
        self.assertTrue(report["report"]["validation"]["ok"])
        self.assertTrue(all(r["status"] != "rejected" for r in report["report"]["roles"]))
        self.assertTrue(report["report"]["binding_diff"].get("new_text"))

        st, trial, _ = self.request("POST", "/api/imports/inspect", {
            "path": uploaded["path"], "binding_id": "demo", "trial": True,
        })
        self.assertEqual(st, 200, trial)
        self.assertTrue(trial["trial"]["ok"], trial["trial"])
        self.assertTrue(trial["trial"]["artifact_ids"])

        st, installed, _ = self.request("POST", "/api/imports/install", {
            "path": uploaded["path"],
        })
        self.assertEqual(st, 200, installed)
        self.assertEqual(installed["id"], "share-test")
        self.assertTrue(installed["validation"]["ok"])
        self.assertTrue((self.app.workflows_dir / "share-test" / "flow.json").is_file())

    def test_04_demo_run_full_pipeline(self):
        st, validation, _ = self.request("POST", "/api/runs/validate", {
            "workflow_id": "plan-then-review",
            "project_id": "default",
            "mode": "demo",
            "inputs": {"brief": "做一个可验证的方案"},
        })
        self.assertEqual(st, 200, validation)
        self.assertTrue(validation["ok"], validation)

        st, started, _ = self.request("POST", "/api/runs/start", {
            "workflow_id": "plan-then-review",
            "project_id": "default",
            "mode": "demo",
            "inputs": {"brief": "做一个可验证的方案"},
            "reason": "workbench test run",
        })
        self.assertEqual(st, 200, started)
        self.assertTrue(started["ok"], started)
        self.assertEqual(started["command"]["state"], "proposed")
        approval_id = started["approval"]["approval_id"]

        # L2 命令未批准前不会产生 run
        self.assertEqual(self.request("GET", "/api/runs")[1]["count"] if "count" in self.request("GET", "/api/runs")[1] else len(self.request("GET", "/api/runs")[1]["runs"]), 0)

        st, approved, _ = self.request("POST", "/api/approvals/%s/approve" % approval_id, {
            "execute": True, "actor_id": "test-owner",
        })
        self.assertEqual(st, 200, approved)
        self.assertTrue(approved["ok"], approved)
        execution = approved.get("execution") or {}
        self.assertEqual(execution.get("code"), "executed", execution)
        run_id = (execution.get("result") or {}).get("run_id")
        self.assertTrue(run_id)

        detail = self.wait_run(run_id)
        self.assertEqual(detail["run"]["state"], "succeeded", detail["run"])
        self.assertEqual(len(detail["items"]), 2)
        for item in detail["items"]:
            self.assertEqual(item["stage"]["state"], "succeeded")
            self.assertEqual(len(item["artifacts"]), 1)
            self.assertGreater(item["artifacts"][0]["bytes"], 0)
        self.assertEqual(len(detail["artifacts"]), 2)
        event_types = [e["type"] for e in detail["events"]]
        self.assertIn("acp.initialize.completed", event_types)
        self.assertIn("artifact.committed", event_types)
        self.assertIn("readonly.snapshot.compared", event_types)
        self.assertIn("run.state.changed", event_types)
        self.assertNotIn("readonly.violation", event_types)
        self.assertTrue((Path(detail["run_dir"]) / "run.json").is_file())

        st, events, _ = self.request("GET", "/api/runs/%s/events?after=0" % run_id)
        self.assertEqual(st, 200)
        self.assertGreater(events["count"], 30)
        seqs = [e["seq"] for e in events["events"]]
        self.assertEqual(seqs, sorted(seqs))

        st, agents, _ = self.request("GET", "/api/agents")
        self.assertEqual(st, 200)
        mine = [a for a in agents["agents"] if a.get("run_id") == run_id]
        self.assertTrue(mine)
        self.assertTrue(all(a.get("harness") == "demo" for a in mine))

        st, approvals, _ = self.request("GET", "/api/approvals")
        self.assertEqual(approvals["count"], 0)

    def test_05_assistant_readonly_and_propose_boundary(self):
        st, answer, _ = self.request("POST", "/api/assistant/ask", {
            "question": "当前有哪些待审批？",
        })
        self.assertEqual(st, 200)
        self.assertEqual(answer["trust"], "data")
        self.assertIn("待", answer["answer"])

        # 助手提议 L2：只能停在 proposed，等待人类批准。
        binding_path = str(self.app.bindings_dir / "demo.toml")
        text = Path(binding_path).read_text(encoding="utf-8")
        st, proposal, _ = self.request("POST", "/api/assistant/propose", {
            "binding_id": "demo",
            "type": "binding.apply_update",
            "target": {"kind": "binding", "id": binding_path},
            "params": {"binding_path": binding_path, "new_text": text},
            "reason": "助手只提议，不批准",
        })
        self.assertEqual(st, 200, proposal)
        self.assertEqual(proposal.get("next_step"), "awaiting_human_approval", proposal)
        self.assertEqual(proposal.get("state"), "proposed")
        self.assertTrue(proposal.get("command_id"))

        st, approvals, _ = self.request("GET", "/api/approvals")
        self.assertEqual(approvals["count"], 1)
        item = approvals["approvals"][0]
        self.assertEqual((item["command"]["requester"] or {}).get("type"), "assistant")

        # 白名单外：建 rejected 记录、下一步 refused。
        st, refused, _ = self.request("POST", "/api/assistant/propose", {
            "binding_id": "demo",
            "type": "stage.retry",
            "target": {"kind": "stage", "id": "stg_not_exists"},
            "params": {},
            "expected_revision": "sha256:" + ("0" * 64),
            "reason": "越权尝试",
        })
        self.assertEqual(st, 200, refused)
        self.assertEqual(refused.get("next_step"), "refused")
        self.assertEqual(refused.get("state"), "rejected")

        # 非法绑定文本不生成命令。
        st, bad, _ = self.request("POST", "/api/bindings/demo/apply", {
            "new_text": "not a valid binding",
            "reason": "bad",
        })
        self.assertEqual(st, 400, bad)

    def test_06_provider_migration_and_binding_apply(self):
        st, plan_res, _ = self.request("POST", "/api/providers/switch", {
            "binding_id": "demo",
            "role": "writer",
            "to_provider": "demo-local",
            "reason": "测试跨 provider 迁移",
        })
        self.assertEqual(st, 200, plan_res)
        self.assertTrue(plan_res["ok"], plan_res)
        plan = plan_res["plan"]
        self.assertFalse(plan["blocked"])
        self.assertIn("provider = \"demo-local\"", plan["new_text"])
        self.assertIn("+provider = \"demo-local\"", plan["diff"])

        st, applied, _ = self.request("POST", "/api/bindings/demo/apply", {
            "new_text": plan["new_text"],
            "reason": "测试改绑命令",
        })
        self.assertEqual(st, 200, applied)
        approval_id = applied["proposal"]["approval"]["approval_id"]
        command = applied["proposal"]["command"]
        self.assertEqual(command["type"], "binding.apply_update")
        self.assertEqual(command["state"], "proposed")

        st, approved, _ = self.request("POST", "/api/approvals/%s/approve" % approval_id, {
            "execute": True, "actor_id": "test-owner",
        })
        self.assertEqual(st, 200, approved)
        self.assertTrue(approved["ok"], approved)
        text = (self.app.bindings_dir / "demo.toml").read_text(encoding="utf-8")
        self.assertIn('provider = "demo-local"', text)
        self.assertTrue((self.app.bindings_dir / "demo.toml.bak").is_file())

    def test_07_sse_stream(self):
        st, created, _ = self.request("POST", "/api/workflows", {
            "id": "sse-test", "name": "SSE 测试", "template": "blank",
        })
        self.assertEqual(st, 200, created)
        sock = socket.create_connection(("127.0.0.1", self.server.port), timeout=4)
        try:
            sock.sendall(
                b"GET /api/events/stream?after=0 HTTP/1.1\r\n"
                b"Host: 127.0.0.1\r\nAccept: text/event-stream\r\n\r\n"
            )
            chunks = []
            deadline = time.time() + 4
            while time.time() < deadline:
                try:
                    chunk = sock.recv(4096)
                except socket.timeout:
                    break
                if not chunk:
                    break
                chunks.append(chunk)
                if b"workbench.workflow.created" in b"".join(chunks):
                    break
            raw = b"".join(chunks)
            self.assertIn(b"HTTP/1.1 200", raw)
            self.assertIn(b"text/event-stream", raw)
            self.assertIn(b"workbench.workflow.created", raw)
            self.assertIn(b"id:", raw)
        finally:
            sock.close()


class MathWorkflowReplicaTest(WorkbenchHttpBase):
    """复刻 xtr0928/Multi-agent-mathematical-modeling V6.1 的验收。"""

    def test_math_workflow_definition_and_gates(self):
        st, wf, _ = self.request("GET", "/api/workflows/multi-agent-mathematical-modeling")
        self.assertEqual(st, 200, wf)
        self.assertTrue(wf["validation"]["ok"], wf["validation"])
        self.assertEqual(len(wf["flow"]["nodes"]), 30)
        self.assertEqual(len(wf["flow"]["roles"]), 30)
        node_map = {n["id"]: n for n in wf["flow"]["nodes"]}
        # 四模型参谋 / 四模型评审 / 四模型检测
        for fam in ("deepseek", "glm", "kimi", "qwen"):
            self.assertIn("n_s1_advisor_" + fam, node_map)
            self.assertIn("n_s3_review_" + fam, node_map)
            self.assertIn("n_s5b_detect_" + fam, node_map)
        # 关键阶段与上游一致
        for nid in ("n_s_minus_1_ingest", "n_s0_parse", "n_s1_divergence",
                    "n_s1_assumption_officer", "n_s1_da", "n_s15_owner_decision",
                    "n_s2_track_a", "n_s2_track_b", "n_s2_reflect",
                    "n_s25_fidelity_gate", "n_s3_vote_and_repair_order",
                    "n_s4_numeric_gate", "n_s5_assembly", "n_s5_visual",
                    "n_s5b_union", "n_s6_repair", "n_s7_regression_gate", "n_delivery"):
            self.assertIn(nid, node_map)
        # mustFix 闭环：S3 修订单 must_fix → S6 回应 → S7 门禁
        vote = node_map["n_s3_vote_and_repair_order"]
        repair = node_map["n_s6_repair"]
        verify = node_map["n_s7_regression_gate"]
        self.assertTrue(vote.get("must_fix"))
        self.assertIn("n_s3_vote_and_repair_order.repair_order", repair.get("responds_to", []))
        self.assertEqual(verify.get("gate", {}).get("kind"), "mustfix")
        self.assertIn("n_s3_vote_and_repair_order.repair_order", verify.get("verifies", []))
        # 确定性 fail-closed 约束在 JSON Schema 中体现
        for nid, port_id in (
            ("n_s_minus_1_ingest", "ingest_manifest"),
            ("n_s25_fidelity_gate", "fidelity_report"),
            ("n_s4_numeric_gate", "numeric_gate_report"),
            ("n_s7_regression_gate", "regression_report"),
        ):
            port = [p for p in node_map[nid]["outputs"] if p["id"] == port_id][0]
            schema = json.loads((self.app.workflows_dir / "multi-agent-mathematical-modeling" / port["schema"]).read_text(encoding="utf-8"))
            self.assertIn("x-cafe-demo", schema)

        # demo 绑定体检通过
        st, pf, _ = self.request("POST", "/api/workflows/multi-agent-mathematical-modeling/preflight", {
            "binding_id": "demo",
        })
        self.assertEqual(st, 200, pf)
        self.assertTrue(pf["runnable"])
        self.assertEqual(pf["unsupported_nodes"], [])

        # 真实 kimi 绑定：readonly 走补偿降级但 edit 未实测 → 默认拦截，显式 allow_unverified 才放行
        st, blocked, _ = self.request("POST", "/api/workflows/multi-agent-mathematical-modeling/preflight", {
            "binding_id": "math-modeling", "allow_unverified": False,
        })
        self.assertEqual(st, 200)
        self.assertFalse(blocked["runnable"])
        self.assertTrue(blocked["preflight"]["blocked"])
        # 能力/闸门拦截必须保留真实 blocked 原因，不能被误标成 flow_invalid。
        self.assertNotIn("flow_invalid", blocked["preflight"]["blocked"])
        self.assertTrue(any(
            item in ("edit", "readonly") or str(item).startswith(("role:", "profile:", "gate:"))
            for item in blocked["preflight"]["blocked"]
        ), blocked["preflight"]["blocked"])
        st, allowed, _ = self.request("POST", "/api/workflows/multi-agent-mathematical-modeling/preflight", {
            "binding_id": "math-modeling", "allow_unverified": True,
        })
        self.assertEqual(st, 200)
        self.assertTrue(allowed["runnable"], allowed["preflight"])

    def test_math_workflow_demo_full_run(self):
        """30 阶段完整复刻在离线演练模式下跑通，并经过 mustFix 门禁与 S7 回归门。"""
        st, started, _ = self.request("POST", "/api/runs/start", {
            "workflow_id": "multi-agent-mathematical-modeling",
            "project_id": "default",
            "mode": "demo",
            "inputs": {
                "problem_text": "离线演练赛题：给出可复现的数学建模结果",
                "data_paths": "",
            },
            "reason": "数学建模 V6.1 复刻全链路验收",
        })
        self.assertEqual(st, 200, started)
        self.assertTrue(started["ok"], started)
        approval_id = started["approval"]["approval_id"]
        st, approved, _ = self.request("POST", "/api/approvals/%s/approve" % approval_id, {
            "execute": True, "actor_id": "test-owner",
        })
        self.assertEqual(st, 200, approved)
        run_id = (approved.get("execution", {}).get("result") or {}).get("run_id")
        self.assertTrue(run_id)
        detail = self.wait_run(run_id, timeout=90)
        self.assertEqual(detail["run"]["state"], "succeeded", detail["run"])
        self.assertEqual(len(detail["items"]), 30)
        self.assertTrue(all(item["stage"]["state"] == "succeeded" for item in detail["items"]))
        self.assertGreaterEqual(len(detail["artifacts"]), 40)
        items = {item["stage"]["node_id"]: item for item in detail["items"]}
        self.assertEqual(items["n_s7_regression_gate"]["gate_verdict"], "passed")
        self.assertEqual(items["n_s7_regression_gate"]["stage"]["state"], "succeeded")
        event_types = [e["type"] for e in detail["events"]]
        self.assertIn("mustfix.parsed", event_types)
        self.assertIn("mustfix.responded", event_types)
        self.assertIn("mustfix.gate.passed", event_types)
        self.assertNotIn("mustfix.gate.blocked", event_types)
        self.assertIn("artifact.committed", event_types)
        # 关键产物都在
        names = {a["name"] for a in detail["artifacts"]}
        self.assertIn("design_plan", names)
        self.assertIn("repair_order", names)
        self.assertIn("repair_report", names)
        self.assertIn("regression_report", names)
        self.assertIn("delivery_manifest", names)


class HarnessModelConfigTest(WorkbenchHttpBase):
    """工作流角色 → Harness / Provider / Model 配置与一键模型探测。"""

    def test_workflow_binding_harness_and_model_edit(self):
        st, cfg, _ = self.request(
            "GET", "/api/workflows/plan-then-review/binding?binding_id=demo")
        self.assertEqual(st, 200, cfg)
        self.assertTrue(cfg["ok"])
        self.assertEqual(cfg["binding_id"], "demo")
        self.assertTrue(cfg["binding_exists"])
        self.assertEqual(len(cfg["roles"]), 2)
        harness_names = {h["name"] for h in cfg["catalog"]["harnesses"]}
        for name in ("demo", "kimi", "qoder", "mcode", "zcode", "dsh"):
            self.assertIn(name, harness_names)

        # 新建一份工作流专用绑定：writer -> kimi，reviewer -> demo
        assignments = {
            "writer": {"harness": "kimi", "provider": "", "model": "kimi-code/k3.1-pro"},
            "reviewer": {"harness": "demo", "provider": "demo-local", "model": "demo-local"},
        }
        st, created, _ = self.request("POST", "/api/workflows/plan-then-review/binding", {
            "binding_id": "plan-custom",
            "assignments": assignments,
            "reason": "为 plan-then-review 配置 harness 和模型",
        })
        self.assertEqual(st, 200, created)
        self.assertTrue(created["ok"], created)
        self.assertTrue(created["created"])
        self.assertEqual(created["binding_id"], "plan-custom")
        self.assertTrue((self.app.bindings_dir / "plan-custom.toml").is_file())

        st, detail, _ = self.request("GET", "/api/bindings/plan-custom")
        self.assertEqual(st, 200)
        self.assertTrue(detail["validation"]["ok"], detail["validation"])
        self.assertEqual(detail["validation"]["roles"]["writer"]["harness"], "kimi")
        self.assertEqual(detail["validation"]["roles"]["writer"]["model"], "kimi-code/k3.1-pro")
        self.assertEqual(detail["validation"]["roles"]["reviewer"]["harness"], "demo")
        self.assertEqual(detail["validation"]["roles"]["reviewer"]["provider"], "demo-local")

        # 修改已有绑定：必须走 L2 审批，批准前文件不变
        before = (self.app.bindings_dir / "plan-custom.toml").read_text(encoding="utf-8")
        st, res, _ = self.request("POST", "/api/workflows/plan-then-review/binding", {
            "binding_id": "plan-custom",
            "assignments": {
                "writer": {"harness": "kimi", "provider": "", "model": "kimi-code/k3"},
                "reviewer": {"harness": "demo", "provider": "", "model": "demo-local"},
            },
            "reason": "切换模型并把 reviewer 切回默认 provider",
        })
        self.assertEqual(st, 200, res)
        self.assertTrue(res["ok"], res)
        self.assertFalse(res["created"])
        self.assertTrue(res["changed"])
        self.assertIn("proposal", res)
        self.assertEqual(res["proposal"]["command"]["state"], "proposed")
        self.assertEqual((self.app.bindings_dir / "plan-custom.toml").read_text(encoding="utf-8"), before)

        approval_id = res["proposal"]["approval"]["approval_id"]
        st, approved, _ = self.request("POST", "/api/approvals/%s/approve" % approval_id, {
            "execute": True, "actor_id": "test-owner",
        })
        self.assertEqual(st, 200, approved)
        self.assertTrue(approved["ok"], approved)
        after = (self.app.bindings_dir / "plan-custom.toml").read_text(encoding="utf-8")
        self.assertIn('model = "kimi-code/k3"', after)
        # reviewer 的 provider 行被删除（切回 harness 默认），不再保留旧的 demo-local
        reviewer_block = after.split("[bind.reviewer]", 1)[1].split("[", 1)[0]
        self.assertNotIn("provider =", reviewer_block)
        self.assertIn('model = "demo-local"', reviewer_block)

        # 体检：writer 绑定 kimi（无 provider 闸门），reviewer 绑定 demo，应可运行
        st, pf, _ = self.request(
            "POST", "/api/workflows/plan-then-review/preflight",
            {"binding_id": "plan-custom"})
        self.assertEqual(st, 200, pf)
        self.assertTrue(pf["runnable"], pf["preflight"])

        # 新建绑定缺角色必须拒绝
        st, bad, _ = self.request("POST", "/api/workflows/plan-then-review/binding", {
            "binding_id": "plan-incomplete",
            "assignments": {"writer": {"harness": "kimi"}},
        })
        self.assertEqual(st, 400, bad)

    def test_one_click_detect_models_from_provider_url(self):
        auth_value = "Bearer detect-secret-token"

        class MockModelsHandler(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):  # noqa: A003
                return

            def do_GET(self):  # noqa: N802
                if self.path == "/redirect/v1/models":
                    self.send_response(302)
                    self.send_header("Location", "/v1/models")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                if self.path != "/v1/models":
                    self.send_response(404)
                    self.end_headers()
                    return
                if self.headers.get("Authorization") != auth_value:
                    body = b'{"error":"unauthorized"}'
                    self.send_response(401)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                payload = {"object": "list", "data": [
                    {"id": "mock-model-b", "owned_by": "mock"},
                    {"id": "mock-model-a", "owned_by": "mock"},
                ]}
                body = json.dumps(payload).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        mock = ThreadingHTTPServer(("127.0.0.1", 0), MockModelsHandler)
        mock.daemon_threads = True
        t = threading.Thread(target=mock.serve_forever, daemon=True)
        t.start()
        try:
            base_url = "http://127.0.0.1:%d/v1" % mock.server_address[1]
            # 错误密钥（环境变量不存在）→ 401 → 明确认证失败
            st, bad, _ = self.request("POST", "/api/providers/detect-models", {
                "harness": "kimi", "provider": "mock-relay",
                "base_url": base_url, "api_key_env": "CAFE_NO_SUCH_KEY_ENV",
                "save_profile": False,
            })
            self.assertEqual(st, 400, bad)
            self.assertIn("认证失败", json.dumps(bad, ensure_ascii=False))

            # 服务端返回重定向时不得自动跟随（防止探测被引到意外主机）
            st, redir, _ = self.request("POST", "/api/providers/detect-models", {
                "harness": "kimi", "provider": "mock-redirect",
                "base_url": "http://127.0.0.1:%d/redirect/v1" % mock.server_address[1],
                "save_profile": False,
            })
            self.assertEqual(st, 400, redir)
            self.assertIn("重定向", json.dumps(redir, ensure_ascii=False))

            # 临时 Key 一键检测并写入 Provider 档案
            st, res, _ = self.request("POST", "/api/providers/detect-models", {
                "harness": "kimi", "provider": "mock-relay",
                "base_url": base_url, "api_key": "detect-secret-token",
                "save_profile": True,
            })
            self.assertEqual(st, 200, res)
            self.assertTrue(res["ok"], res)
            self.assertEqual(res["models"], ["mock-model-a", "mock-model-b"])
            self.assertEqual(res["count"], 2)
            self.assertTrue(res["auth_used"])
            self.assertEqual(res["endpoint_used"], base_url + "/models")
            # 密钥值绝不能出现在响应或 provider 档案里
            self.assertNotIn("detect-secret-token", json.dumps(res, ensure_ascii=False))
            profile_path = Path(res["saved_profile"]["path"])
            self.assertTrue(profile_path.is_file())
            profile_text = profile_path.read_text(encoding="utf-8")
            self.assertNotIn("detect-secret-token", profile_text)
            saved = json.loads(profile_text)
            self.assertEqual(saved["provider"]["base_url"], base_url)
            self.assertEqual(saved["models"], ["mock-model-a", "mock-model-b"])

            # 检测到的模型进入 catalog，后续绑定矩阵可选
            st, catalog, _ = self.request("GET", "/api/catalog")
            self.assertEqual(st, 200)
            kimi = [h for h in catalog["harnesses"] if h["name"] == "kimi"][0]
            relay = [p for p in kimi["providers"] if p["id"] == "mock-relay"][0]
            self.assertIn("mock-model-a", relay["models"])
            self.assertIn("mock-model-b", relay["models"])
        finally:
            mock.shutdown()
            mock.server_close()


class LocalHarnessPriorityTest(WorkbenchHttpBase):
    """先检测本机 harness、原厂 harness 优先、读取原厂配置并自动获取模型。"""

    ENV_KEYS = (
        "CAFE_KIMI_CONFIG", "CAFE_ZCODE_PROVIDER_CONFIG", "CAFE_DSH_PROFILES_DIR",
        "CAFE_MINIMAX_CONFIG", "CAFE_QODER_CONFIG_DIR", "TEST_LOCAL_RELAY_KEY",
        "DEEPSEEK_API_KEY", "CAFE_DSH_OFFICIAL_BASE_URL", "KIMI_CODE_HOME", "PATH",
    )

    def _fake_bin(self, fixture, names):
        """在临时目录造可执行假 harness，让测试不依赖 CI 机器是否安装真实 CLI。"""
        bin_dir = fixture / "bin"
        bin_dir.mkdir(parents=True, exist_ok=True)
        for name in names:
            path = bin_dir / name
            path.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            path.chmod(0o755)
        os.environ["PATH"] = str(bin_dir) + os.pathsep + os.environ.get("PATH", "")
        return bin_dir

    def _save_env(self):
        return {k: os.environ.get(k) for k in self.ENV_KEYS}

    def _restore_env(self, saved):
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def test_local_harness_detection_and_original_first_recommendations(self):
        saved = self._save_env()
        try:
            fixture = self.tmp / "local-fixtures"
            fixture.mkdir(parents=True, exist_ok=True)
            # Kimi 原厂配置
            kimi_cfg = fixture / "kimi.toml"
            kimi_cfg.write_text(
                'default_model = "kimi-code/k3.1-pro"\n'
                '[models."kimi-code/k3.1-pro"]\n'
                'provider = "managed:kimi-code"\n'
                'model = "k3.1-pro"\n'
                '[providers."managed:kimi-code"]\n'
                'type = "kimi"\n'
                'base_url = "https://example.invalid/v1"\n'
                'api_key = "fake-kimi-secret-value"\n',
                encoding="utf-8",
            )
            # ZCode 原厂配置
            zcode_cfg = fixture / "zcode.json"
            zcode_cfg.write_text(json.dumps({
                "schemaVersion": 1,
                "config": {
                    "providerConfigRules": {"providerRules": [{
                        "providerId": "bigmodel-api-3",
                        "providerName": "BigModel Coding Plan 3",
                        "config": {
                            "access": {"type": "zhipu-coding-plan-api-key", "apiKey": "fake-zcode-secret-value"},
                            "modelOrder": ["GLM-5.4", "GLM-5.3", "GLM-5.3-Flash"],
                        },
                    }]},
                    "modelConfigRules": {"providerModelRules": []},
                },
            }, ensure_ascii=False), encoding="utf-8")
            # DSH 原厂 profile 配置
            dsh_profiles = fixture / "dsh-profiles"
            (dsh_profiles / "relay").mkdir(parents=True, exist_ok=True)
            (dsh_profiles / "relay" / "cordis.patch.yml").write_text(
                "- id: llm-pi-ai\n"
                "  config:\n"
                "    providers:\n"
                "      relay:\n"
                "        displayName: Relay\n"
                "        apiKeyEnv: TEST_LOCAL_RELAY_KEY\n"
                "        baseURL: https://example.invalid/v1\n"
                "        models:\n"
                "          - id: deepseek-v4-pro\n"
                "            name: DeepSeek V4 Pro\n"
                "- id: agent-default-model\n"
                "  config:\n"
                "    provider: relay\n"
                "    model: deepseek-v4-pro\n",
                encoding="utf-8",
            )
            qoder_dir = fixture / "qoder"
            qoder_dir.mkdir(parents=True, exist_ok=True)
            (qoder_dir / ".qoder-app-status.json").write_text(
                '{"logged_in": true, "product": "qodercn"}', encoding="utf-8")
            self._fake_bin(fixture, ("kimi", "zcode", "dsh", "qoder"))

            os.environ["CAFE_KIMI_CONFIG"] = str(kimi_cfg)
            os.environ["CAFE_ZCODE_PROVIDER_CONFIG"] = str(zcode_cfg)
            os.environ["CAFE_DSH_PROFILES_DIR"] = str(dsh_profiles)
            os.environ["CAFE_MINIMAX_CONFIG"] = str(fixture / "no-minimax.yaml")
            os.environ["CAFE_QODER_CONFIG_DIR"] = str(qoder_dir)

            st, res, _ = self.request("POST", "/api/harnesses/discover", {
                "workflow_id": "multi-agent-mathematical-modeling",
                "fetch_models": False,
            })
            self.assertEqual(st, 200, res)
            self.assertTrue(res["ok"], res)
            by_name = {h["name"]: h for h in res["harnesses"]}
            self.assertTrue(by_name["kimi"]["installed"])
            self.assertTrue(by_name["kimi"]["configured"])
            self.assertIn("kimi-code/k3.1-pro", by_name["kimi"]["models"])
            self.assertTrue(by_name["zcode"]["configured"])
            self.assertIn("GLM-5.3", by_name["zcode"]["models"])
            self.assertTrue(by_name["dsh"]["configured"])
            self.assertIn("deepseek-v4-pro", by_name["dsh"]["models"])

            dsh_by_pid = {p["id"]: p for p in by_name["dsh"]["providers"]}
            self.assertIn("relay", dsh_by_pid)
            self.assertIn("deepseek-v4-pro", dsh_by_pid["relay"]["models"])
            recs = res["recommendations"]
            self.assertEqual(recs["advisor_deepseek"]["harness"], "dsh")
            self.assertIn(recs["advisor_deepseek"]["provider"],
                          ("deepseek-official", "deepseek-account", "relay"))
            self.assertEqual(recs["advisor_deepseek"]["model"], "deepseek-v4-pro")
            self.assertTrue(recs["advisor_deepseek"]["original_harness"])
            self.assertEqual(recs["advisor_glm"]["harness"], "zcode")
            self.assertEqual(recs["advisor_glm"]["provider"], "bigmodel-api-3")
            self.assertEqual(recs["advisor_glm"]["model"], "GLM-5.3")
            self.assertEqual(recs["advisor_kimi"]["harness"], "kimi")
            self.assertEqual(recs["advisor_kimi"]["provider"], "managed:kimi-code")
            self.assertEqual(recs["advisor_kimi"]["model"], "kimi-code/k3.1-pro")
            self.assertEqual(recs["advisor_qwen"]["preferred_harness"], "qoder")
            if by_name["qoder"]["installed"]:
                self.assertEqual(recs["advisor_qwen"]["harness"], "qoder")
                self.assertEqual(recs["advisor_qwen"]["model"], "qmodel_38max")

            # 原厂配置里的密钥值绝不能出现在 API 响应里
            text = json.dumps(res, ensure_ascii=False)
            self.assertNotIn("fake-kimi-secret-value", text)
            self.assertNotIn("fake-zcode-secret-value", text)
            self.assertNotIn("_api_key", text)

            # 绑定矩阵接口也带本机 harness 推荐，且优先使用原厂
            st, cfg, _ = self.request(
                "GET", "/api/workflows/multi-agent-mathematical-modeling/binding?binding_id=math-modeling")
            self.assertEqual(st, 200, cfg)
            self.assertTrue(cfg["local_harnesses"])
            self.assertEqual(cfg["recommendations"]["advisor_deepseek"]["harness"], "dsh")
            self.assertEqual(cfg["recommendations"]["advisor_glm"]["harness"], "zcode")
            self.assertEqual(cfg["recommendations"]["advisor_kimi"]["harness"], "kimi")
        finally:
            self._restore_env(saved)

    def test_local_harness_auto_fetch_models_over_provider_url(self):
        saved = self._save_env()
        relay_secret = "test-relay-key-value"

        class RelayModelsHandler(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):  # noqa: A003
                return

            def do_GET(self):  # noqa: N802
                if self.path != "/v1/models":
                    self.send_response(404)
                    self.end_headers()
                    return
                if self.headers.get("Authorization") != "Bearer " + relay_secret:
                    self.send_response(401)
                    self.end_headers()
                    return
                body = json.dumps({"data": [
                    {"id": "deepseek-v4-pro"},
                    {"id": "deepseek-v4.1-flash"},
                ]}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        mock = ThreadingHTTPServer(("127.0.0.1", 0), RelayModelsHandler)
        mock.daemon_threads = True
        threading.Thread(target=mock.serve_forever, daemon=True).start()
        try:
            fixture = self.tmp / "network-fixtures"
            dsh_profiles = fixture / "dsh-profiles"
            (dsh_profiles / "relay").mkdir(parents=True, exist_ok=True)
            base_url = "http://127.0.0.1:%d/v1" % mock.server_address[1]
            (dsh_profiles / "relay" / "cordis.patch.yml").write_text(
                "- id: llm-pi-ai\n"
                "  config:\n"
                "    providers:\n"
                "      relay:\n"
                "        displayName: Local Relay\n"
                "        apiKeyEnv: TEST_LOCAL_RELAY_KEY\n"
                "        baseURL: %s\n"
                "        models:\n"
                "          - id: seed-deepseek-model\n"
                "            name: Seed DeepSeek\n"
                "- id: agent-default-model\n"
                "  config:\n"
                "    provider: relay\n"
                "    model: seed-deepseek-model\n" % base_url,
                encoding="utf-8",
            )
            os.environ["CAFE_KIMI_CONFIG"] = str(fixture / "no-kimi.toml")
            os.environ["CAFE_ZCODE_PROVIDER_CONFIG"] = str(fixture / "no-zcode.json")
            os.environ["CAFE_DSH_PROFILES_DIR"] = str(dsh_profiles)
            os.environ["CAFE_MINIMAX_CONFIG"] = str(fixture / "no-minimax.yaml")
            os.environ["CAFE_QODER_CONFIG_DIR"] = str(fixture / "no-qoder")
            os.environ["TEST_LOCAL_RELAY_KEY"] = relay_secret

            st, res, _ = self.request("POST", "/api/harnesses/discover", {
                "workflow_id": "multi-agent-mathematical-modeling",
                "fetch_models": True,
            }, timeout=45)
            self.assertEqual(st, 200, res)
            self.assertTrue(res["ok"], res)
            by_name = {h["name"]: h for h in res["harnesses"]}
            dsh = by_name["dsh"]
            relay = [p for p in dsh["providers"] if p["id"] == "relay"][0]
            self.assertTrue(relay["probe"]["ok"], relay)
            self.assertIn("deepseek-v4-pro", relay["models"])
            self.assertIn("deepseek-v4.1-flash", relay["models"])
            self.assertIn("seed-deepseek-model", relay["models"])
            self.assertGreaterEqual(res["summary"]["probed_providers"], 1)
            self.assertGreaterEqual(res["summary"]["probe_ok"], 1)
            # 自动探测也不得泄露密钥
            text = json.dumps(res, ensure_ascii=False)
            self.assertNotIn(relay_secret, text)
            self.assertNotIn("_api_key", text)

            # 按已选 harness / provider 过滤探测：只探测指定目标
            st, filtered, _ = self.request("POST", "/api/harnesses/discover", {
                "harness": "dsh", "provider": "relay", "fetch_models": True,
            })
            self.assertEqual(st, 200, filtered)
            self.assertTrue(filtered["probe_reports"], filtered)
            self.assertTrue(all(r["harness"] == "dsh" and r["provider"] == "relay"
                                for r in filtered["probe_reports"]))
            self.assertNotIn(relay_secret, json.dumps(filtered, ensure_ascii=False))
        finally:
            mock.shutdown()
            mock.server_close()
            self._restore_env(saved)


    def test_kimi_code_home_new_layout_is_discovered(self):
        saved = self._save_env()
        try:
            fixture = self.tmp / "kimi-code-home"
            fixture.mkdir(parents=True, exist_ok=True)
            (fixture / "config.toml").write_text(
                'default_model = "kimi-code/k3.1-pro"\n'
                '[models."kimi-code/k3.1-pro"]\n'
                'provider = "managed:kimi-code"\n'
                'model = "k3.1-pro"\n'
                '[providers."managed:kimi-code"]\n'
                'type = "kimi"\n'
                'base_url = "https://api.kimi.com/coding/v1"\n'
                '[providers."managed:kimi-code".oauth]\n'
                'storage = "file"\n'
                'key = "oauth/kimi-code"\n',
                encoding="utf-8",
            )
            os.environ.pop("CAFE_KIMI_CONFIG", None)
            os.environ["KIMI_CODE_HOME"] = str(fixture)
            self._fake_bin(fixture, ("kimi",))
            st, res, _ = self.request("POST", "/api/harnesses/discover", {
                "fetch_models": False,
            })
            self.assertEqual(st, 200, res)
            kimi = [h for h in res["harnesses"] if h["name"] == "kimi"][0]
            self.assertTrue(kimi["configured"], kimi)
            self.assertIn("kimi-code/k3.1-pro", kimi["models"])
            self.assertTrue(any(p["id"] == "managed:kimi-code" for p in kimi["providers"]), kimi)
        finally:
            self._restore_env(saved)

    def test_dsh_official_providers_and_official_model_listing(self):
        """DSH 不仅有中转 provider，还必须发现内置的 deepseek-official / deepseek-account。"""
        saved = self._save_env()
        official_key = "fake-dsh-official-key"

        class OfficialModelsHandler(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):  # noqa: A003
                return

            def do_GET(self):  # noqa: N802
                if self.path != "/models" or self.headers.get("x-api-key") != official_key:
                    self.send_response(401)
                    self.end_headers()
                    return
                body = json.dumps({"object": "list", "data": [
                    {"id": "deepseek-flash"},
                    {"id": "deepseek-v4-pro"},
                    {"id": "deepseek-v4.2-preview"},
                ]}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        mock = ThreadingHTTPServer(("127.0.0.1", 0), OfficialModelsHandler)
        mock.daemon_threads = True
        threading.Thread(target=mock.serve_forever, daemon=True).start()
        try:
            fixture = self.tmp / "dsh-official-fixtures"
            dsh_profiles = fixture / "dsh-profiles"
            (dsh_profiles / "headless").mkdir(parents=True, exist_ok=True)
            (dsh_profiles / "headless" / "cordis.patch.yml").write_text("[]\n", encoding="utf-8")
            self._fake_bin(fixture, ("dsh",))
            base_url = "http://127.0.0.1:%d" % mock.server_address[1]
            os.environ["CAFE_KIMI_CONFIG"] = str(fixture / "no-kimi.toml")
            os.environ["CAFE_ZCODE_PROVIDER_CONFIG"] = str(fixture / "no-zcode.json")
            os.environ["CAFE_DSH_PROFILES_DIR"] = str(dsh_profiles)
            os.environ["CAFE_MINIMAX_CONFIG"] = str(fixture / "no-minimax.yaml")
            os.environ["CAFE_QODER_CONFIG_DIR"] = str(fixture / "no-qoder")
            os.environ["CAFE_DSH_OFFICIAL_BASE_URL"] = base_url
            os.environ["DEEPSEEK_API_KEY"] = official_key

            st, res, _ = self.request("POST", "/api/harnesses/discover", {
                "workflow_id": "multi-agent-mathematical-modeling",
                "fetch_models": True,
            })
            self.assertEqual(st, 200, res)
            self.assertTrue(res["ok"], res)
            dsh = [h for h in res["harnesses"] if h["name"] == "dsh"][0]
            self.assertEqual(dsh["preferred_provider"], "deepseek-official")
            by_pid = {p["id"]: p for p in dsh["providers"]}
            self.assertIn("deepseek-official", by_pid)
            self.assertIn("deepseek-account", by_pid)
            official = by_pid["deepseek-official"]
            self.assertTrue(official["enabled"])
            self.assertEqual(official["auth_header"], "x-api-key")
            self.assertTrue(official["probe"]["ok"], official)
            for mid in ("deepseek-flash", "deepseek-v4-pro", "deepseek-v4.2-preview"):
                self.assertIn(mid, official["models"])
            account = by_pid["deepseek-account"]
            for mid in ("deepseek-flash", "deepseek-v4-pro"):
                self.assertIn(mid, account["models"])
            recs = res["recommendations"]
            self.assertEqual(recs["advisor_deepseek"]["harness"], "dsh")
            self.assertEqual(recs["advisor_deepseek"]["provider"], "deepseek-official")
            self.assertEqual(recs["advisor_deepseek"]["model"], "deepseek-v4-pro")
            self.assertEqual(recs["owner_decision"]["provider"], "deepseek-official")
            # 官方 Key 不出现在响应里
            self.assertNotIn(official_key, json.dumps(res, ensure_ascii=False))
            self.assertNotIn("_api_key", json.dumps(res, ensure_ascii=False))
        finally:
            mock.shutdown()
            mock.server_close()
            self._restore_env(saved)


class NodeTypesTest(WorkbenchHttpBase):
    """讨论池、JSON 输出校验器、注释/条件注入提示词节点。"""

    @staticmethod
    def _write_pkg(root: Path, wf_id: str, flow: dict, files: dict):
        pkg = root / wf_id
        pkg.mkdir(parents=True, exist_ok=True)
        flow = dict(flow)
        flow["identity"] = dict(flow.get("identity") or {}, id=wf_id)
        (pkg / "flow.json").write_text(json.dumps(flow, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (pkg / "meta.json").write_text(json.dumps({
            "id": wf_id, "name": flow["identity"].get("name") or wf_id, "version": "0.1.0",
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for rel, content in files.items():
            path = pkg / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        flowpkg.write_manifest(str(pkg))
        return pkg

    def test_discussion_pool_node_validation_and_preflight(self):
        flow = {
            "format": "cafe.flow", "format_version": "1.0.0",
            "identity": {"name": "讨论池验收", "version": "0.1.0"},
            "roles": {
                "writer": {"needs": ["prompt"]},
                "reviewer": {"needs": ["prompt"]},
                "chair": {"needs": ["prompt", "forms"]},
            },
            "nodes": [
                {
                    "id": "n_pool", "type": "discussion_pool", "title": "方案讨论池",
                    "participants": ["writer", "reviewer", "chair"], "chair": "chair",
                    "rounds": 3, "first_round": "parallel_independent",
                    "sync": "round_robin", "stale_after_seq": 20, "stale_after_s": 180,
                    "budget_tokens_per_turn": 60000,
                    "stop": {"max_rounds": 3, "converge": "no_new_disagreement"},
                    "inputs": [],
                    "outputs": [{"id": "consensus", "type": "json", "label": "共识",
                                 "path": "discussion/consensus.json", "required": True}],
                },
                {
                    "id": "n_write", "type": "agent_stage", "title": "写作", "role": "writer",
                    "mode": "readonly", "worktree": False,
                    "prompt": {"template": "基于共识写作", "variables": []},
                    "inputs": [{"id": "consensus", "type": "json", "label": "共识",
                                "from": "n_pool.consensus", "required": True}],
                    "outputs": [{"id": "out", "type": "file", "label": "结果",
                                 "path": "out.md", "required": True}],
                },
            ],
        }
        self._write_pkg(self.app.workflows_dir, "pool-node-test", flow, {})
        st, detail, _ = self.request("GET", "/api/workflows/pool-node-test")
        self.assertEqual(st, 200, detail)
        self.assertTrue(detail["validation"]["ok"], detail["validation"])
        pool = [n for n in detail["flow"]["nodes"] if n["id"] == "n_pool"][0]
        self.assertEqual(pool["type"], "discussion_pool")
        self.assertEqual(pool["participants"], ["writer", "reviewer", "chair"])
        self.assertEqual(pool["rounds"], 3)
        # Workbench 体检：讨论池仍被明确标为 unsupported（不是静默跳过）
        st, pf, _ = self.request("POST", "/api/workflows/pool-node-test/preflight", {
            "binding_id": "demo",
        })
        self.assertEqual(st, 200, pf)
        self.assertEqual({n["type"] for n in pf["unsupported_nodes"]}, {"discussion_pool"})

    def test_json_validator_and_conditional_note_execution(self):
        schema = {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "required": ["value", "verdict"],
            "properties": {
                "value": {"type": "integer"},
                "verdict": {"type": "string", "enum": ["PASS"]},
            },
            "additionalProperties": False,
            "x-cafe-demo": {"value": 1, "verdict": "PASS"},
        }
        flow = {
            "format": "cafe.flow", "format_version": "1.0.0",
            "identity": {"name": "校验器与条件注入", "version": "0.1.0"},
            "roles": {"worker": {"needs": ["prompt", "forms"]}},
            "nodes": [
                {
                    "id": "n_produce", "type": "agent_stage", "title": "产出 JSON",
                    "role": "worker", "mode": "readonly", "worktree": False,
                    "injected_notes": ["n_note_guard", "n_note_never"],
                    "prompt": {"template": "只输出合规 JSON。", "variables": []},
                    "inputs": [{"id": "brief", "type": "text", "label": "输入", "from": None, "required": True}],
                    "outputs": [{"id": "out", "type": "json", "label": "JSON", "path": "produce.json",
                                 "schema": "schemas/value.v1.json", "required": True}],
                },
                {
                    "id": "n_note_guard", "type": "note", "title": "条件注入提示词",
                    "note_mode": "inject_prompt", "target": "n_produce",
                    "content": "必须输出 verdict=PASS 后再提交。",
                    "condition": {"input": "brief", "op": "eq", "value": "离线演练"},
                    "inject_position": "append",
                },
                {
                    "id": "n_note_never", "type": "note", "title": "条件不成立的注入",
                    "note_mode": "inject_prompt", "target": "n_produce",
                    "content": "NEVER_INJECT_THIS_TEXT",
                    "condition": "never", "inject_position": "append",
                },
                {
                    "id": "n_validate", "type": "json_validator", "title": "JSON 输出校验器",
                    "schema": "schemas/value.v1.json", "strict": True,
                    "inputs": [{"id": "data", "type": "json", "label": "待校验 JSON",
                                "from": "n_produce.out", "required": True}],
                    "outputs": [
                        {"id": "validated", "type": "json", "label": "已校验 JSON",
                         "path": "validated/value.json", "required": True},
                        {"id": "report", "type": "json", "label": "校验报告",
                         "path": "validated/report.json", "required": True},
                    ],
                    "data_output": "validated", "report_output": "report",
                },
            ],
        }
        self._write_pkg(self.app.workflows_dir, "node-types-run", flow, {
            "schemas/value.v1.json": json.dumps(schema, ensure_ascii=False, indent=2) + "\n",
        })
        st, detail, _ = self.request("GET", "/api/workflows/node-types-run")
        self.assertEqual(st, 200, detail)
        self.assertTrue(detail["validation"]["ok"], detail["validation"])
        st, pf, _ = self.request("POST", "/api/workflows/node-types-run/preflight", {
            "binding_id": "demo",
        })
        self.assertEqual(st, 200, pf)
        self.assertTrue(pf["runnable"], pf)
        # note 不占 stage；json_validator 是确定性节点，不再被当成 unsupported
        self.assertEqual(pf["unsupported_nodes"], [])

        st, started, _ = self.request("POST", "/api/runs/start", {
            "workflow_id": "node-types-run", "project_id": "default", "mode": "demo",
            "inputs": {"brief": "离线演练"}, "reason": "节点类型验收",
        })
        self.assertEqual(st, 200, started)
        approval_id = started["approval"]["approval_id"]
        st, approved, _ = self.request("POST", "/api/approvals/%s/approve" % approval_id, {
            "execute": True, "actor_id": "test-owner",
        })
        self.assertEqual(st, 200, approved)
        run_id = (approved.get("execution", {}).get("result") or {}).get("run_id")
        self.assertTrue(run_id)
        detail = self.wait_run(run_id, timeout=90)
        self.assertEqual(detail["run"]["state"], "succeeded", detail["run"])
        items = {item["stage"]["node_id"]: item for item in detail["items"]}
        self.assertEqual(set(items), {"n_produce", "n_validate"})
        self.assertEqual(items["n_validate"]["stage"]["state"], "succeeded")
        event_types = [e["type"] for e in detail["events"]]
        self.assertIn("note.prompt.injected", event_types)
        self.assertIn("json.validator.checked", event_types)
        # 条件注入内容确实进入了 n_produce 的渲染提示词
        rendered = [e for e in detail["events"] if e["type"] == "prompt.rendered"
                    and e["payload"].get("node_id") == "n_produce"][-1]
        self.assertIn("条件注入注释 n_note_guard", rendered["payload"]["rendered"])
        self.assertIn("verdict=PASS", rendered["payload"]["rendered"])
        self.assertNotIn("NEVER_INJECT_THIS_TEXT", rendered["payload"]["rendered"])
        note_event = [e for e in detail["events"] if e["type"] == "note.prompt.injected"
                      and e["payload"].get("node_id") == "n_produce"][-1]
        by_note = {x["note_id"]: x for x in note_event["payload"]["notes"]}
        self.assertTrue(by_note["n_note_guard"]["matched"])
        self.assertFalse(by_note["n_note_never"]["matched"])
        # JSON 校验器通过并产出 validated / report
        checked = [e for e in detail["events"] if e["type"] == "json.validator.checked"
                   and e["payload"].get("node_id") == "n_validate"][-1]
        self.assertTrue(checked["payload"]["ok"], checked)
        art_names = {a["name"] for a in items["n_validate"]["artifacts"]}
        self.assertEqual(art_names, {"validated", "report"})


    def test_json_schema_strict_mode_is_fail_closed(self):
        from core.jsonschema import validate
        schema = {
            "type": "object",
            "required": ["kind", "items"],
            "properties": {
                "kind": {"type": "string", "enum": ["a"]},
                "items": {
                    "type": "array", "minItems": 1,
                    "items": {"type": "string", "const": "x"},
                },
            },
        }
        self.assertEqual(validate({"kind": "a", "items": ["x"]}, schema, strict=True), [])
        self.assertTrue(validate({"kind": "a", "items": []}, schema, strict=True))
        self.assertTrue(validate({"kind": "a", "items": ["y"]}, schema, strict=True))
        # 未支持的校验关键字在 strict 模式 fail-closed，而不是静默忽略
        self.assertTrue(any(
            "未支持" in e
            for e in validate({}, {"type": "object", "$ref": "#/x"}, strict=True)
        ))
        # 非法 pattern 正则严格报错
        self.assertTrue(validate("abc", {"type": "string", "pattern": "["}, strict=True))
        # 未知 type 严格报错
        self.assertTrue(any(
            "type 不认识" in e
            for e in validate(1, {"type": "mystery"}, strict=True)
        ))
        # 畸形 schema 不能把校验器打崩：strict 返回错误，legacy 也不抛异常
        malformed_schemas = [
            {"type": "object", "properties": {"n": {"type": "integer", "minimum": {}}}},
            {"type": "object", "required": [{}]},
            {"type": "array", "minItems": {"bad": 1}},
            {"type": "number", "maximum": None},
        ]
        for bad_schema in malformed_schemas:
            self.assertTrue(validate({"n": 1}, bad_schema, strict=True), bad_schema)
            validate({"n": 1}, bad_schema)  # 不应抛 TypeError
        # 默认兼容模式仍保持 M3 契约：未知关键字忽略
        self.assertEqual(
            validate({"a": 1}, {"type": "object", "if": {"type": "object"},
                                "then": {"required": ["never"]}}),
            [],
        )

    def test_note_injection_contract_is_fail_closed(self):
        flow = {
            "format": "cafe.flow", "format_version": "1.0.0",
            "identity": {"name": "非法注入契约", "version": "0.1.0"},
            "roles": {"worker": {"needs": ["prompt"]}},
            "nodes": [
                {"id": "n_a", "type": "agent_stage", "title": "A", "role": "worker",
                 "mode": "readonly", "worktree": False,
                 "prompt": {"template": "do", "variables": []},
                 "inputs": [], "outputs": [{"id": "o", "type": "text", "path": "o.md", "required": True}]},
                # 注入两端不一致：目标节点没有 injected_notes
                {"id": "n_note", "type": "note", "title": "坏注入",
                 "note_mode": "inject_prompt", "target": "n_a", "content": "x",
                 "condition": "always"},
            ],
        }
        pkg = self._write_pkg(self.app.workflows_dir, "bad-note-contract", flow, {})
        findings = flowpkg.validate(str(pkg))
        joined = "\n".join(f.message for f in findings)
        self.assertIn("注入两端一致", joined)
        # 未知节点 type 必须报错，不允许悄悄当 agent 跑
        bad = dict(flow)
        bad["identity"] = dict(flow["identity"], id="bad-node-type")
        bad["nodes"] = [dict(flow["nodes"][0], type="mystery_node")]
        pkg2 = self._write_pkg(self.app.workflows_dir, "bad-node-type", bad, {})
        joined2 = "\n".join(f.message for f in flowpkg.validate(str(pkg2)))
        self.assertIn("节点类型不认识", joined2)


class ProjectIntegrityTest(WorkbenchHttpBase):
    """每个项目从创建开始就有独立 Git 基线与 SHA-256 完整性清单。"""

    def test_project_git_baseline_and_sha256_manifest(self):
        # 默认项目在播种时就应具备 git + PROJECT.sha256.json
        st, projects, _ = self.request("GET", "/api/projects")
        self.assertEqual(st, 200, projects)
        default = [p for p in projects["projects"] if p["id"] == "default"][0]
        self.assertTrue(default["is_git"], default)
        self.assertTrue(default["manifest_present"], default)
        self.assertTrue(default["head"], default)
        self.assertTrue(str(default["manifest_sha256"]).startswith("sha256:"), default)
        st, verified, _ = self.request("GET", "/api/projects/default/verify")
        self.assertEqual(st, 200, verified)
        self.assertTrue(verified["ok"], verified)
        self.assertGreaterEqual(verified["file_count"], 2)

        # 新建项目立即初始化独立 git 仓库与 sha256 清单
        st, created, _ = self.request("POST", "/api/projects", {"name": "工程严谨性测试"})
        self.assertEqual(st, 200, created)
        proj = created["project"]
        project_id = proj["id"]
        self.assertTrue(proj.get("baseline_commit"), proj)
        self.assertEqual(len(proj["baseline_commit"]), 40)
        self.assertTrue(str(proj.get("manifest_sha256", "")).startswith("sha256:"), proj)
        self.assertGreaterEqual(proj.get("manifest_files", 0), 2)
        project_dir = self.app.projects_dir / project_id
        self.assertTrue((project_dir / ".git").is_dir())
        manifest_path = project_dir / "PROJECT.sha256.json"
        self.assertTrue(manifest_path.is_file())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["kind"], "model-cafe-project-manifest")
        readme = project_dir / "README.md"
        readme_entry = [item for item in manifest["files"] if item["path"] == "README.md"][0]
        readme_bytes = readme.read_bytes()
        self.assertEqual(readme_entry["bytes"], len(readme_bytes))
        self.assertEqual(readme_entry["sha256"], hashlib.sha256(readme_bytes).hexdigest())

        # 校验接口通过
        st, verified, _ = self.request("GET", "/api/projects/%s/verify" % project_id)
        self.assertEqual(st, 200, verified)
        self.assertTrue(verified["ok"], verified)
        self.assertEqual(verified["manifest_sha256"], proj["manifest_sha256"])
        self.assertEqual(verified["checked_files"], verified["file_count"])
        self.assertTrue(verified["anchor_ok"], verified)
        anchor_path = self.app.data_dir / "project_anchors" / ("%s.json" % project_id)
        self.assertTrue(anchor_path.is_file())

        # 篡改已登记文件 → sha256 校验失败
        original = readme.read_bytes()
        readme.write_text("# 被篡改的项目说明\n", encoding="utf-8")
        st, tampered, _ = self.request("GET", "/api/projects/%s/verify" % project_id)
        self.assertEqual(st, 200)
        self.assertFalse(tampered["ok"])
        self.assertTrue(any("sha256 不符" in e for e in tampered["errors"]), tampered["errors"])

        # 恢复后新增未登记文件 → 同样检测到
        readme.write_bytes(original)
        (project_dir / "unregistered.txt").write_text("not in manifest\n", encoding="utf-8")
        st, extra, _ = self.request("GET", "/api/projects/%s/verify" % project_id)
        self.assertEqual(st, 200)
        self.assertFalse(extra["ok"])
        self.assertTrue(any("未登记文件" in e for e in extra["errors"]), extra["errors"])

        # 重新基线化必须显式 confirm；确认后更新清单、commit 与外部锚点
        st, denied, _ = self.request("POST", "/api/projects/%s/rebaseline" % project_id, {})
        self.assertEqual(st, 400, denied)
        self.assertFalse(denied["ok"])
        st, rebased, _ = self.request("POST", "/api/projects/%s/rebaseline" % project_id, {
            "confirm": True, "reason": "测试接受新增文件",
        })
        self.assertEqual(st, 200, rebased)
        self.assertTrue(rebased["ok"], rebased)
        self.assertNotEqual(rebased["baseline_commit"], proj["baseline_commit"])
        st, verified_after, _ = self.request("GET", "/api/projects/%s/verify" % project_id)
        self.assertEqual(st, 200)
        self.assertTrue(verified_after["ok"], verified_after)
        self.assertTrue(verified_after["anchor_ok"], verified_after)

        # 仓库外锚点被改动 → verify 失败；重新基线化刷新锚点后恢复
        anchor_doc = json.loads(anchor_path.read_text(encoding="utf-8"))
        anchor_doc["manifest_sha256"] = "sha256:" + "0" * 64
        anchor_path.write_text(json.dumps(anchor_doc), encoding="utf-8")
        st, bad_anchor, _ = self.request("GET", "/api/projects/%s/verify" % project_id)
        self.assertEqual(st, 200)
        self.assertFalse(bad_anchor["ok"], bad_anchor)
        self.assertFalse(bad_anchor["anchor_ok"], bad_anchor)
        st, rebased2, _ = self.request("POST", "/api/projects/%s/rebaseline" % project_id, {
            "confirm": True, "reason": "刷新锚点",
        })
        self.assertEqual(st, 200, rebased2)
        self.assertTrue(self.request("GET", "/api/projects/%s/verify" % project_id)[1]["ok"])

        # 疑似密钥文件阻止重新基线化
        fake_secret = "sk-" + "Q" * 32
        leak = project_dir / "leak.txt"
        leak.write_text("API_KEY=" + fake_secret + "\n", encoding="utf-8")
        st, secret_denied, _ = self.request("POST", "/api/projects/%s/rebaseline" % project_id, {
            "confirm": True, "reason": "测试密钥扫描",
        })
        self.assertEqual(st, 400, secret_denied)
        self.assertIn("密钥", json.dumps(secret_denied, ensure_ascii=False))
        self.assertNotIn(fake_secret, json.dumps(secret_denied, ensure_ascii=False))
        leak.unlink()
        st, final_rebase, _ = self.request("POST", "/api/projects/%s/rebaseline" % project_id, {
            "confirm": True, "reason": "清理测试文件",
        })
        self.assertEqual(st, 200, final_rebase)
        self.assertTrue(final_rebase["ok"])

        # 页面响应带 CSP，禁止内联脚本
        with urllib.request.urlopen(self.base + "/", timeout=5) as resp:
            csp = resp.headers.get("Content-Security-Policy", "")
        self.assertIn("script-src 'self'", csp)
        self.assertIn("frame-ancestors 'none'", csp)

        # 事件事实库与 JSONL 镜像/哈希链可核对
        st, events_verify, _ = self.request("GET", "/api/events/verify")
        self.assertEqual(st, 200, events_verify)
        self.assertTrue(events_verify["ok"], events_verify)
        self.assertTrue(events_verify["chain_ok"], events_verify)
        self.assertGreaterEqual(events_verify["count"], 1)

        # 防 DNS rebinding：非本机 Host 头被拒绝
        req = urllib.request.Request(self.base + "/api/health", headers={"Host": "evil.example"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 403)

        # 项目创建 fail-closed：基线初始化失败时不得遗留半成品项目
        from unittest import mock
        import gitops
        from core.errors import ErrorCategory, PlatformError
        with mock.patch.object(gitops, "ensure_baseline", side_effect=PlatformError(
                ErrorCategory.IO_ERROR, "simulated git failure")):
            with self.assertRaises(PlatformError):
                self.app.create_project({"name": "基线失败项目"})
        self.assertFalse((self.app.projects_dir / "基线失败项目").exists())
        self.assertFalse((self.app.projects_dir / "base-fail-project").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
