#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MCP 提交服务器验收测试（契约第 8.4 节 + M1 行为回归）。

运行：python3 tests/test_submit_server.py

覆盖：
- M1 回归：旧式 initialize 握手、tools/list、tools/call submit_review 的成功与校验失败两条路径；
- 新式 server/discover、tools/list 必须带 ttlMs 与 cacheScope；
- 不给 spec 时只暴露 submit_review；
- 给了 spec 只暴露 spec 里的工具，参数不合规回 JSON-RPC error 且不写任何文件，
  合规按 writes 落盘（json 规范化，file 与 text 原样）。

所有落盘都在临时目录里，不往工作区里写运行产物。
"""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))
SERVER = os.path.join(ROOT, "platform", "mcp", "submit_server.py")
MODERN = "2026-07-28"


def load_submit_server_module(log_dir):
    """把 submit_server 当模块加载，用来单测函数级行为。日志写到临时目录。"""
    os.environ["CAFE_MCP_LOG_DIR"] = log_dir
    os.environ.pop("CAFE_MCP_STAGE_SPEC", None)
    os.environ.pop("CAFE_MCP_OUT_DIR", None)
    spec = importlib.util.spec_from_file_location("m3_submit_server", SERVER)
    module = importlib.util.module_from_spec(spec)
    sys.modules["m3_submit_server"] = module
    spec.loader.exec_module(module)
    return module


class ServerProc:
    """把 submit_server 当子进程拉起来，用 JSON-RPC 行协议对话。"""

    def __init__(self, tmp=None, env_extra=None):
        self.tmp = tmp or tempfile.mkdtemp(prefix="cafe-mcp-test-")
        self.log_dir = os.path.join(self.tmp, "logs")
        self.out_dir = os.path.join(self.tmp, "out")
        os.makedirs(self.log_dir, exist_ok=True)
        env = os.environ.copy()
        env["CAFE_MCP_LOG_DIR"] = self.log_dir
        env.pop("CAFE_MCP_STAGE_SPEC", None)
        env.pop("CAFE_MCP_OUT_DIR", None)
        for key, value in (env_extra or {}).items():
            if value is None:
                env.pop(key, None)
            else:
                env[key] = value
        self.env = env
        self.proc = subprocess.Popen(
            [sys.executable, SERVER],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        self._next_id = 0
        self.stderr_text = ""

    def send(self, obj):
        self.proc.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()

    def request(self, method, params=None, modern=False):
        self._next_id += 1
        msg_id = self._next_id
        params = dict(params or {})
        if modern:
            meta = dict(params.get("_meta") or {})
            meta["io.modelcontextprotocol/protocolVersion"] = MODERN
            params["_meta"] = meta
        self.send({"jsonrpc": "2.0", "id": msg_id, "method": method, "params": params})
        raw = self.proc.stdout.readline()
        if not raw:
            err = self.proc.stderr.read()
            raise AssertionError("服务器没有回话就退出了：%s" % (err,))
        return json.loads(raw)

    def close(self):
        try:
            self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()
        try:
            self.stderr_text = self.proc.stderr.read()
        except Exception:
            self.stderr_text = ""
        for stream in (self.proc.stdout, self.proc.stderr):
            try:
                stream.close()
            except Exception:
                pass


class SubmitServerCase(unittest.TestCase):
    def setUp(self):
        self.servers = []
        self.tmp = tempfile.mkdtemp(prefix="cafe-mcp-case-")

    def tearDown(self):
        for srv in self.servers:
            srv.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def start(self, env_extra=None):
        srv = ServerProc(tmp=self.tmp, env_extra=env_extra)
        self.servers.append(srv)
        return srv

    def start_with_spec(self, spec, out_dir=True):
        spec_path = os.path.join(self.tmp, "spec.json")
        with open(spec_path, "w", encoding="utf-8") as f:
            json.dump(spec, f, ensure_ascii=False)
        env = {"CAFE_MCP_STAGE_SPEC": spec_path}
        if out_dir:
            env["CAFE_MCP_OUT_DIR"] = os.path.join(self.tmp, "out")
        return self.start(env)


class LegacyHandshakeCase(SubmitServerCase):
    """M1 回归：旧式 initialize 握手与 tools/list。"""

    def test_initialize_echoes_version_and_server_info(self):
        srv = self.start()
        resp = srv.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                          "clientInfo": {"name": "selftest", "version": "0"}})
        self.assertEqual(resp["jsonrpc"], "2.0")
        self.assertNotIn("error", resp)
        result = resp["result"]
        self.assertEqual(result["protocolVersion"], "2025-06-18")
        self.assertEqual(result["capabilities"]["tools"]["listChanged"], False)
        self.assertEqual(result["serverInfo"]["name"], "cafe-submit")
        self.assertEqual(result["serverInfo"]["version"], "0.1.0")

    def test_initialize_default_version_when_missing(self):
        srv = self.start()
        resp = srv.request("initialize", {"capabilities": {}})
        self.assertEqual(resp["result"]["protocolVersion"], "2025-06-18")

    def test_tools_list_exposes_only_submit_review(self):
        srv = self.start()
        resp = srv.request("tools/list", {})
        tools = resp["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], ["submit_review"])
        schema = tools[0]["inputSchema"]
        self.assertEqual(schema["required"], ["verdict", "summary", "must_fix"])
        self.assertIs(schema["additionalProperties"], False)
        self.assertIn("description", tools[0])

    def test_tools_list_without_spec_has_no_ttl_fields(self):
        # M1：只有 modern 的列表结果带 ttlMs 与 cacheScope
        srv = self.start()
        resp = srv.request("tools/list", {})
        self.assertNotIn("ttlMs", resp["result"])
        self.assertNotIn("cacheScope", resp["result"])


class SubmitReviewCallCase(SubmitServerCase):
    """M1 回归：submit_review 的成功与校验失败两条路径。"""

    good = {"verdict": "pass", "summary": "看起来没问题", "must_fix": []}

    def test_success_writes_review_file(self):
        srv = self.start()
        resp = srv.request("tools/call", {"name": "submit_review", "arguments": dict(self.good)})
        self.assertNotIn("error", resp)
        self.assertEqual(resp["result"]["structuredContent"]["accepted"], True)
        path = os.path.join(srv.log_dir, "submitted-review.json")
        self.assertTrue(os.path.isfile(path))
        with open(path, "r", encoding="utf-8") as f:
            self.assertEqual(json.load(f), self.good)

    def test_validation_failure_returns_is_error_and_writes_nothing(self):
        srv = self.start()
        resp = srv.request("tools/call", {"name": "submit_review",
                                          "arguments": {"verdict": "ok", "must_fix": []}})
        self.assertNotIn("error", resp)
        result = resp["result"]
        self.assertIs(result["isError"], True)
        text = result["content"][0]["text"]
        self.assertIn("缺少必填字段 summary", text)
        self.assertIn("$.verdict", text)
        self.assertFalse(os.path.exists(os.path.join(srv.log_dir, "submitted-review.json")))

    def test_unknown_tool_is_invalid_params(self):
        srv = self.start()
        resp = srv.request("tools/call", {"name": "submit_plan", "arguments": {}})
        self.assertEqual(resp["error"]["code"], -32602)
        self.assertIn("未知工具", resp["error"]["message"])


class ModernHandshakeCase(SubmitServerCase):
    """新式时代：server/discover，tools/list 必须带 ttlMs 与 cacheScope。"""

    def test_server_discover(self):
        srv = self.start()
        resp = srv.request("server/discover", {}, modern=True)
        result = resp["result"]
        self.assertEqual(result["supportedVersions"], [MODERN])
        self.assertIn("io.modelcontextprotocol/serverInfo", result["_meta"])
        self.assertEqual(result["_meta"]["io.modelcontextprotocol/serverInfo"]["name"], "cafe-submit")
        self.assertEqual(result["resultType"], "complete")

    def test_tools_list_carries_ttl_and_cache_scope(self):
        srv = self.start()
        resp = srv.request("tools/list", {}, modern=True)
        result = resp["result"]
        self.assertEqual(result["ttlMs"], 0)
        self.assertEqual(result["cacheScope"], "private")
        self.assertEqual([t["name"] for t in result["tools"]], ["submit_review"])
        self.assertEqual(result["resultType"], "complete")

    def test_unsupported_modern_version_is_rejected(self):
        srv = self.start()
        srv.send({"jsonrpc": "2.0", "id": 99, "method": "tools/list",
                  "params": {"_meta": {"io.modelcontextprotocol/protocolVersion": "1999-01-01"}}})
        resp = json.loads(srv.proc.stdout.readline())
        self.assertEqual(resp["error"]["code"], -32022)
        self.assertEqual(resp["error"]["data"]["supported"], [MODERN])


STAGE_SPEC = {
    "server_name": "cafe-submit",
    "tools": [
        {
            "name": "submit_artifact",
            "description": "把本阶段的产物提交给平台。只有调用这个工具才算交付。",
            "inputSchema": {
                "$schema": "http://json-schema.org/draft-07/schema#",
                "type": "object",
                "required": ["plan"],
                "properties": {
                    "plan": {"type": "string"},
                    "metrics": {"type": "object"},
                },
                "additionalProperties": False,
            },
            "writes": {"plan": "plan.md", "metrics": "out/metrics.json"},
        }
    ],
}


class StageSpecCase(SubmitServerCase):
    """给了 CAFE_MCP_STAGE_SPEC 之后的行为。"""

    def test_only_spec_tools_are_exposed(self):
        srv = self.start_with_spec(STAGE_SPEC)
        resp = srv.request("tools/list", {})
        tools = resp["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], ["submit_artifact"])
        self.assertNotIn("submit_review", [t["name"] for t in tools])
        self.assertNotIn("writes", tools[0])

    def test_spec_tools_list_still_carries_ttl_and_cache_scope(self):
        srv = self.start_with_spec(STAGE_SPEC)
        resp = srv.request("tools/list", {}, modern=True)
        self.assertEqual(resp["result"]["ttlMs"], 0)
        self.assertEqual(resp["result"]["cacheScope"], "private")

    def test_invalid_arguments_return_jsonrpc_error_and_write_nothing(self):
        srv = self.start_with_spec(STAGE_SPEC)
        resp = srv.request("tools/call", {"name": "submit_artifact",
                                          "arguments": {"metrics": {"a": 1}}})
        self.assertIn("error", resp)
        self.assertEqual(resp["error"]["code"], -32602)
        self.assertIn("缺少必填字段 plan", resp["error"]["message"])
        self.assertFalse(os.path.exists(srv.out_dir))
        self.assertFalse(os.path.exists(os.path.join(srv.log_dir, "submitted-review.json")))

    def test_invalid_type_error_carries_field_path(self):
        srv = self.start_with_spec(STAGE_SPEC)
        resp = srv.request("tools/call", {"name": "submit_artifact",
                                          "arguments": {"plan": 123, "metrics": {}}})
        self.assertIn("error", resp)
        self.assertEqual(resp["error"]["code"], -32602)
        self.assertIn("$.plan", resp["error"]["message"])
        self.assertFalse(os.path.exists(srv.out_dir))

    def test_valid_arguments_write_declared_outputs(self):
        srv = self.start_with_spec(STAGE_SPEC)
        args = {"plan": "# 计划\n正文", "metrics": {"b": 2, "a": 1}}
        resp = srv.request("tools/call", {"name": "submit_artifact", "arguments": args})
        self.assertNotIn("error", resp)
        self.assertEqual(resp["result"]["structuredContent"]["accepted"], True)

        plan_path = os.path.join(srv.out_dir, "plan.md")
        metrics_path = os.path.join(srv.out_dir, "out", "metrics.json")
        self.assertTrue(os.path.isfile(plan_path))
        self.assertTrue(os.path.isfile(metrics_path))

        with open(plan_path, "r", encoding="utf-8") as f:
            self.assertEqual(f.read(), args["plan"])  # text 原样
        with open(metrics_path, "r", encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(json.loads(text), args["metrics"])  # json 可解析
        self.assertLess(text.index('"a"'), text.index('"b"'))  # 规范化：键排序
        self.assertFalse(os.path.exists(os.path.join(srv.log_dir, "submitted-review.json")))

    def test_unsafe_write_path_is_rejected_and_nothing_written(self):
        spec = json.loads(json.dumps(STAGE_SPEC))
        spec["tools"][0]["writes"] = {"plan": "../escape.md"}
        srv = self.start_with_spec(spec)
        resp = srv.request("tools/call", {"name": "submit_artifact",
                                          "arguments": {"plan": "x", "metrics": {}}})
        self.assertIn("error", resp)
        self.assertEqual(resp["error"]["code"], -32602)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "escape.md")))

    def test_unknown_tool_in_spec_mode(self):
        srv = self.start_with_spec(STAGE_SPEC)
        resp = srv.request("tools/call", {"name": "submit_review", "arguments": {}})
        self.assertEqual(resp["error"]["code"], -32602)
        self.assertIn("未知工具", resp["error"]["message"])

    def test_spec_without_out_dir_fails_at_startup(self):
        # 给了阶段规格却没给落盘目录：启动就失败，一个文件都不写，更不能写进日志目录
        spec_path = os.path.join(self.tmp, "spec.json")
        with open(spec_path, "w", encoding="utf-8") as f:
            json.dump(STAGE_SPEC, f, ensure_ascii=False)
        srv = self.start({"CAFE_MCP_STAGE_SPEC": spec_path})
        srv.proc.wait(timeout=10)
        self.assertEqual(srv.proc.returncode, 2)
        self.assertEqual(srv.proc.stdout.read().strip(), "")
        self.assertFalse(os.path.exists(os.path.join(srv.log_dir, "plan.md")))
        self.assertFalse(os.path.exists(os.path.join(srv.log_dir, "out")))

    def test_spec_call_without_out_dir_returns_error(self):
        # 第二道防线：即使进程活下来了，没有落盘目录也只回错误，不写任何文件
        log_dir = os.path.join(self.tmp, "logs2")
        os.makedirs(log_dir, exist_ok=True)
        saved = os.environ.get("CAFE_MCP_LOG_DIR")
        try:
            module = load_submit_server_module(log_dir)
            module.SPEC = STAGE_SPEC
            module.OUT_DIR = ""
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                module.handle_spec_call(1, "submit_artifact", {"plan": "x", "metrics": {}}, False)
        finally:
            if saved is None:
                os.environ.pop("CAFE_MCP_LOG_DIR", None)
            else:
                os.environ["CAFE_MCP_LOG_DIR"] = saved
        resp = json.loads(buf.getvalue().strip())
        self.assertIn("error", resp)
        self.assertEqual(resp["error"]["code"], -32603)
        self.assertEqual(os.listdir(log_dir), ["mcp-server.log"])  # 只有日志，没有产物

    def test_broken_spec_fails_loudly(self):
        srv = self.start({"CAFE_MCP_STAGE_SPEC": os.path.join(self.tmp, "nope.json")})
        srv.proc.wait(timeout=10)
        self.assertNotEqual(srv.proc.returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
