#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T6 会话配置项：把绑定里的模型真正应用到会话（离线单测）。

运行：python3 tests/test_m7_config_option.py

**不真跑 Kimi**：真实 Kimi 的月度额度已耗尽（2026-12-11 实测 -32603
You've reached your monthly usage limit），所以本文件用假 harness（本地
python 脚本）构造 session/new 与 session/set_config_option 的应答，验证平台
这一侧的行为。**真实端到端未做**。

覆盖（任务书 §5 与派发单）：
  1. dialect：Kimi 的参数形状是 {sessionId, configId, value}（不许用 id），
     带不带 type 都覆盖；基类是通用形状（标 TODO 未验证）；
  2. AcpSession 真的发了 session/set_config_option；
  3. 设成功 → model_applied 等于请求值，acp.session.created 两个键都在；
  4. currentValue 与请求值不一致 → 判失败；
  5. 坏值 → 抛错，错误详情带对端原话，类别按 classify_error（不是硬编码）；
  6. harness 不暴露模型配置项 → 明确失败，不静默降级；
  7. 没绑模型 → 不发 set_config_option；
  8. 额度类错误归 USAGE_LIMIT（不是 MODEL_ERROR）；
  9. context_params 闸：两字段相等 → 过；不等 → 判缺；缺省 → 维持原口径；
 10. 事件类型没跑出既有清单；
 11. runner：绑定里的模型真的传给会话，实际模型写进结果，不一致要计数留痕。

只用标准库，零依赖。
"""

import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))
sys.path.insert(0, os.path.join(ROOT, "tests"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from host.acp import AcpSession  # noqa: E402
from host.dialects import AcpDialect  # noqa: E402
from host.dialects.kimi import KimiDialect  # noqa: E402
from host.dialects.mcode import MCodeDialect  # noqa: E402
from host.jsonrpc import classify_error  # noqa: E402
from providers.gates import judge  # noqa: E402

import test_m4_wiring as wiring  # noqa: E402  （复用 M4 的接线桩）


#: 会话这一层允许出现的事件类型（契约 3.5 清单 ＋ acp.session.update）。
ALLOWED_EVENT_TYPES = frozenset(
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
    "acp.session.update",
]
)

#: 实测的模型配置项形状（Kimi 2.10.0，证据
#: tests/probes/logs/m7/kimi-config-option-probe.json）。
MODEL_OPTION = {
    "type": "select",
    "id": "model",
    "name": "Model",
    "category": "model",
    "currentValue": "kimi-code/k3.1-pro",
    "options": [
        {"value": "kimi-code/kimi-for-coding", "name": "K2.8 Preview"},
        {"value": "kimi-code/k3", "name": "K3"},
        {"value": "kimi-code/k3.1-pro", "name": "K3.1 Pro"},
    ],
}

OTHER_OPTIONS = [
    {
        "type": "select",
        "id": "thinking",
        "name": "Thinking",
        "category": "thought_level",
        "currentValue": "high",
        "options": [{"value": "low", "name": "Thinking Low"}],
    },
]


# --------------------------------------------------------------------- 假 harness
# 用法：FAKE_REPORT=<报告文件> FAKE_MODE=<模式> FAKE_SET=<设置结果> python3 fake.py
# 模式 FAKE_MODE：
#   model        session/new 的 configOptions 里有模型项（默认）
#   no_model     configOptions 里没有模型项（只有 thinking）
#   no_options   configOptions 是空数组
# 设置结果 FAKE_SET：
#   ok           回 configOptions，currentValue 等于请求值（默认）
#   wrong        回 configOptions，但 currentValue 不是请求值
#   bad_model    回 -32603，data.details 是 Kimi 那句原话
#   usage_limit  回 -32603 "You've reached your monthly usage limit"
#   auth         回 -32603 "Unauthorized: invalid api key"
FAKE_HARNESS = r"""
import json, os, sys

REPORT = os.environ.get("FAKE_REPORT", "")
MODE = os.environ.get("FAKE_MODE", "model")
SET = os.environ.get("FAKE_SET", "ok")

MODEL_OPTION = {
    "type": "select",
    "id": "model",
    "name": "Model",
    "category": "model",
    "currentValue": "kimi-code/k3.1-pro",
    "options": [
        {"value": "kimi-code/kimi-for-coding", "name": "K2.8 Preview"},
        {"value": "kimi-code/k3", "name": "K3"},
        {"value": "kimi-code/k3.1-pro", "name": "K3.1 Pro"},
    ],
}

OTHER_OPTIONS = [
    {
        "type": "select",
        "id": "thinking",
        "name": "Thinking",
        "category": "thought_level",
        "currentValue": "high",
        "options": [{"value": "low", "name": "Thinking Low"}],
    },
]


def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + chr(10))
    sys.stdout.flush()


def report(obj):
    if not REPORT:
        return
    with open(REPORT, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False) + chr(10))
        fh.flush()


def config_options(model_current):
    items = []
    if MODE == "model":
        item = dict(MODEL_OPTION)
        item["currentValue"] = model_current
        items.append(item)
    items.extend(OTHER_OPTIONS)
    return items


def main():
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        msg = json.loads(raw)
        if "method" not in msg:
            continue
        method = msg["method"]
        rid = msg.get("id")

        if method == "initialize":
            send({"jsonrpc": "2.0", "id": rid, "result": {
                  "protocolVersion": 1,
                  "agentCapabilities": {},
                  "agentInfo": {"name": "fake-acp", "version": "0.0.1"}}})

        elif method == "session/new":
            if MODE == "no_options":
                opts = []
            else:
                opts = config_options("kimi-code/k3.1-pro")
            send({"jsonrpc": "2.0", "id": rid, "result": {
                  "sessionId": "sess_fake_0001",
                  "modes": {"currentModeId": "default",
                            "availableModes": [{"id": "default", "name": "Default"}]},
                  "configOptions": opts}})

        elif method == "session/set_config_option":
            params = msg.get("params") or {}
            report({"kind": "set_config_option", "params": params})
            if SET == "bad_model":
                send({"jsonrpc": "2.0", "id": rid, "error": {
                      "code": -32603,
                      "message": "Internal error",
                      "data": {"details": "Model \"%s\" is not configured in config.toml."
                               % params.get("value")}}})
            elif SET == "usage_limit":
                send({"jsonrpc": "2.0", "id": rid, "error": {
                      "code": -32603,
                      "message": "You've reached your monthly usage limit"}})
            elif SET == "auth":
                send({"jsonrpc": "2.0", "id": rid, "error": {
                      "code": -32603,
                      "message": "Unauthorized: invalid api key"}})
            elif SET == "wrong":
                send({"jsonrpc": "2.0", "id": rid, "result": {
                      "configOptions": config_options("kimi-code/k3.1-pro")}})
            else:
                send({"jsonrpc": "2.0", "id": rid, "result": {
                      "configOptions": config_options(params.get("value"))}})

        elif method == "session/prompt":
            update = {
                "sessionUpdate": "agent_message_chunk",
                "content": {"type": "text", "text": "ok"},
            }
            send({"jsonrpc": "2.0", "method": "session/update",
                  "params": {"sessionId": "sess_fake_0001", "update": update}})
            send({"jsonrpc": "2.0", "id": rid, "result": {"stopReason": "end_turn"}})

        else:
            send({"jsonrpc": "2.0", "id": rid, "error": {
                  "code": -32601, "message": "fake harness 不认识 " + str(method)}})


main()
"""


class FakeHarnessBase(unittest.TestCase):
    """每个用例一套临时目录、假 harness 与事件库。"""

    mode = "model"
    set_result = "ok"

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-config-option-")
        self.workdir = os.path.join(self.tmp, "work")
        self.data_dir = os.path.join(self.tmp, "data")
        os.makedirs(self.workdir)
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

    def make_session(self, model=None):
        env = dict(os.environ)
        env["FAKE_REPORT"] = self.report_path
        env["FAKE_MODE"] = self.mode
        env["FAKE_SET"] = self.set_result
        self.session = AcpSession(
            harness="fake",
            argv=[sys.executable, self.harness_path],
            cwd=self.workdir,
            env=env,
            dialect=KimiDialect(),
            events=self.store,
            run_id="run_cfg_0001",
            stage_id="stg_cfg_0001",
            attempt_id="att_cfg_0001",
            agent_id="agent_cfg_0001",
            model=model,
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

    def set_config_calls(self):
        return [
            item for item in self.report()
            if item.get("kind") == "set_config_option"
        ]

    def events(self):
        return self.store.read_run("run_cfg_0001")

    def event_types(self):
        return [item.type for item in self.events()]


class DialectParamsTest(unittest.TestCase):
    """1. dialect 的参数形状。"""

    def test_01_kimi_uses_config_id_not_id(self):
        params = KimiDialect().set_config_option_params(
            "sess_1", "model", "kimi-code/k3.1-pro"
        )
        self.assertEqual(
            params,
            {
                "sessionId": "sess_1",
                "configId": "model",
                "value": "kimi-code/k3.1-pro",
            },
        )
        self.assertNotIn("id", params)  # 实测：用 id 会 -32602 Invalid params

    def test_02_kimi_with_type_keeps_config_id(self):
        params = KimiDialect().set_config_option_params(
            "sess_1", "model", "kimi-code/k3", "select"
        )
        self.assertEqual(params["configId"], "model")
        self.assertEqual(params["type"], "select")
        self.assertNotIn("id", params)
        # 不给 type 就不带这个键
        params2 = KimiDialect().set_config_option_params(
            "sess_1", "model", "kimi-code/k3"
        )
        self.assertNotIn("type", params2)

    def test_03_base_dialect_generic_shape(self):
        params = AcpDialect().set_config_option_params(
            "sess_1", "model", "some-model"
        )
        self.assertEqual(params["sessionId"], "sess_1")
        self.assertEqual(params["configId"], "model")
        self.assertEqual(params["value"], "some-model")
        self.assertNotIn("type", params)


class ApplyModelTest(FakeHarnessBase):
    """2–8. 会话这一侧：设模型、校验、失败分类。"""

    def test_10_session_sends_set_config_option(self):
        session = self.make_session(model="kimi-code/k3")
        session.start()
        calls = self.set_config_calls()
        self.assertEqual(len(calls), 1, "必须真的发一次 session/set_config_option")
        params = calls[0]["params"]
        self.assertEqual(params["sessionId"], "sess_fake_0001")
        self.assertEqual(params["configId"], "model")
        self.assertEqual(params["value"], "kimi-code/k3")
        self.assertNotIn("id", params)

    def test_11_model_applied_and_event_payload(self):
        session = self.make_session(model="kimi-code/k3")
        session.start()
        self.assertEqual(session.model_applied, "kimi-code/k3")
        created = [
            item for item in self.events() if item.type == "acp.session.created"
        ]
        self.assertEqual(len(created), 1)
        payload = created[0].payload
        self.assertIn("model_requested", payload)
        self.assertIn("model_applied", payload)
        self.assertEqual(payload["model_requested"], "kimi-code/k3")
        self.assertEqual(payload["model_applied"], "kimi-code/k3")
        # 原有键一个不许删
        self.assertEqual(payload["session_id"], "sess_fake_0001")

    def test_12_current_value_mismatch_fails(self):
        self.set_result = "wrong"
        session = self.make_session(model="kimi-code/k3")
        with self.assertRaises(PlatformError) as ctx:
            session.start()
        error = ctx.exception
        self.assertEqual(error.category, ErrorCategory.MODEL_ERROR)
        self.assertEqual(error.details.get("failure_reason"), "model_not_applied")
        self.assertEqual(error.details.get("requested_model"), "kimi-code/k3")
        self.assertNotEqual(error.details.get("applied_model"), "kimi-code/k3")
        # 不许当成功：没有 acp.session.created 事件
        self.assertNotIn("acp.session.created", self.event_types())

    def test_13_bad_value_keeps_peer_words(self):
        self.set_result = "bad_model"
        session = self.make_session(model="kimi-k2")
        with self.assertRaises(PlatformError) as ctx:
            session.start()
        error = ctx.exception
        details = error.details
        # 对端原话必须进详情
        self.assertIn(
            'Model "kimi-k2" is not configured in config.toml.',
            details.get("peer_details") or "",
        )
        self.assertIn("not configured in config.toml", details.get("peer_text") or "")
        # 类别按 classify_error 走，不是硬编码
        self.assertEqual(
            error.category,
            classify_error(-32603, details.get("peer_text") or ""),
        )
        self.assertEqual(error.category, ErrorCategory.MODEL_ERROR)
        # 没有继续跑的路径：没有 acp.session.created
        self.assertNotIn("acp.session.created", self.event_types())

    def test_14_usage_limit_is_not_model_error(self):
        self.set_result = "usage_limit"
        session = self.make_session(model="kimi-code/k3")
        with self.assertRaises(PlatformError) as ctx:
            session.start()
        error = ctx.exception
        self.assertEqual(error.category, ErrorCategory.USAGE_LIMIT)
        self.assertNotEqual(error.category, ErrorCategory.MODEL_ERROR)

    def test_15_auth_failure_is_classified(self):
        self.set_result = "auth"
        session = self.make_session(model="kimi-code/k3")
        with self.assertRaises(PlatformError) as ctx:
            session.start()
        self.assertEqual(ctx.exception.category, ErrorCategory.AUTH_FAILED)

    def test_16_harness_without_model_option_fails(self):
        self.mode = "no_model"
        session = self.make_session(model="kimi-code/k3")
        with self.assertRaises(PlatformError) as ctx:
            session.start()
        error = ctx.exception
        self.assertEqual(
            error.details.get("failure_reason"), "model_config_option_missing"
        )
        self.assertIn("不暴露模型配置项", error.message)
        # 不许静默降级：没发 set_config_option，也没有会话创建事件
        self.assertEqual(self.set_config_calls(), [])
        self.assertNotIn("acp.session.created", self.event_types())

    def test_17_no_model_bound_sends_nothing(self):
        session = self.make_session(model=None)
        session.start()
        self.assertEqual(self.set_config_calls(), [])
        # 没绑模型 → 取观察到的当前值
        self.assertEqual(session.model_applied, "kimi-code/k3.1-pro")
        created = [
            item for item in self.events() if item.type == "acp.session.created"
        ][0]
        self.assertIsNone(created.payload["model_requested"])
        self.assertEqual(created.payload["model_applied"], "kimi-code/k3.1-pro")

    def test_18_event_types_stay_in_closed_list(self):
        session = self.make_session(model="kimi-code/k3")
        session.start()
        for event_type in self.event_types():
            self.assertIn(event_type, ALLOWED_EVENT_TYPES, event_type)


class ContextParamsGateTest(unittest.TestCase):
    """9. context_params 闸的新判定（只加法，不放宽现有判定）。"""

    def _section(self, **extra):
        section = {
            "status": "succeeded",
            "accepted": True,
            "config_options": [{"id": "model", "value": "kimi-code/k3"}],
            "model_listed": True,
        }
        section.update(extra)
        return section

    def test_20_equal_models_pass(self):
        verdict = judge({"context_params": self._section(
            model_requested="kimi-code/k3",
            model_applied="kimi-code/k3",
            applied_ok=True,
        )})
        self.assertNotIn("context_params", verdict["missing"])

    def test_21_different_models_are_missing(self):
        verdict = judge({"context_params": self._section(
            model_requested="kimi-code/k3",
            model_applied="kimi-code/k3.1-pro",
            applied_ok=False,
        )})
        self.assertIn("context_params", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_22_missing_fields_keep_old_rule(self):
        # 两字段缺省 → 维持现有口径（只看 model_listed）
        verdict = judge({"context_params": self._section()})
        self.assertNotIn("context_params", verdict["missing"])
        # model_listed 为假仍然判缺（既有判定没被放宽）
        bad = self._section()
        bad["model_listed"] = False
        verdict2 = judge({"context_params": bad})
        self.assertIn("context_params", verdict2["missing"])

    def test_23_only_one_field_is_missing(self):
        verdict = judge({"context_params": self._section(
            model_requested="kimi-code/k3",
        )})
        self.assertIn("context_params", verdict["missing"])
        verdict2 = judge({"context_params": self._section(
            model_applied="kimi-code/k3",
        )})
        self.assertIn("context_params", verdict2["missing"])

    def test_24_applied_ok_must_be_true(self):
        verdict = judge({"context_params": self._section(
            model_requested="kimi-code/k3",
            model_applied="kimi-code/k3",
            applied_ok="yes",
        )})
        self.assertIn("context_params", verdict["missing"])


class RunnerModelTest(wiring.WiringTestBase):
    """11. runner：绑定里的模型真的传给会话，实际模型写进结果并计数。"""

    def test_30_runner_passes_bound_model(self):
        result = self.run_workflow()
        self.assertTrue(wiring.FakeSession.instances)
        kwargs = wiring.FakeSession.instances[0].kwargs
        self.assertEqual(kwargs.get("model"), "kimi-k2")
        stage = result["stages"][0]
        self.assertEqual(stage["model"]["model_requested"], "kimi-k2")
        self.assertIn("model_applied", stage["model"])

    def test_31_declared_mismatch_is_counted(self):
        class MismatchSession(wiring.FakeSession):
            model_applied = "kimi-code/k3.1-pro"

        self._patch(wiring.runner_mod, "AcpSession", MismatchSession)
        result = self.run_workflow()
        stage = result["stages"][0]
        self.assertTrue(stage["model_declared_mismatch"])
        self.assertEqual(result["model_declared_mismatch"], 1)


class StartupConfigTest(unittest.TestCase):
    """M9 实测：MCode 不认 session/new 里的 configOptions，必须单独下发 permissionMode。

    真实一轮证据 tests/probes/logs/m9/mcode-round.json：session/new 之后仍是
    bypassPermissions，发 session/set_config_option 才变成 default。
    """

    PERMISSION_OPTIONS = [
        {"type": "select", "id": "permissionMode", "name": "Permission mode",
         "category": "_permission", "currentValue": "default",
         "options": [{"value": "default", "name": "Ask"},
                     {"value": "bypassPermissions", "name": "Full access"}]},
    ]

    def _session(self, dialect, response=None, error=None, initial=None):
        session = object.__new__(AcpSession)
        session.harness = "fake"
        session.dialect = dialect
        session.session_id = "sess_1"
        session.config_options = initial
        session.timeouts = {"request": 1.0}
        session.calls = []

        def fake_request(method, params, timeout=None):
            session.calls.append((method, params))
            if error is not None:
                raise error
            return response

        session._request = fake_request
        return session

    def test_01_mcode_startup_asks_permission_mode_default(self):
        params = MCodeDialect().startup_config_params("sess_1")
        self.assertEqual(params, [{"sessionId": "sess_1", "configId": "permissionMode",
                                   "value": "default"}])

    def test_02_other_dialects_have_no_startup_config(self):
        self.assertEqual(KimiDialect().startup_config_params("sess_1"), [])
        self.assertEqual(AcpDialect().startup_config_params("sess_1"), [])

    def test_03_apply_startup_config_sends_and_verifies(self):
        session = self._session(MCodeDialect(),
                                response={"configOptions": self.PERMISSION_OPTIONS},
                                initial=[{"id": "permissionMode",
                                          "currentValue": "bypassPermissions"}])
        session._apply_startup_config()
        self.assertEqual(len(session.calls), 1)
        method, params = session.calls[0]
        self.assertEqual(method, "session/set_config_option")
        self.assertEqual(params["configId"], "permissionMode")
        self.assertEqual(params["value"], "default")
        item = AcpSession._config_option_items(session.config_options)[0]
        self.assertEqual(item["currentValue"], "default")

    def test_04_startup_config_not_applied_raises(self):
        stale = [{"type": "select", "id": "permissionMode",
                  "currentValue": "bypassPermissions"}]
        session = self._session(MCodeDialect(), response={"configOptions": stale})
        with self.assertRaises(PlatformError) as ctx:
            session._apply_startup_config()
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertEqual(ctx.exception.details.get("failure_reason"),
                         "startup_config_not_applied")
        self.assertEqual(ctx.exception.details.get("applied_value"), "bypassPermissions")

    def test_05_missing_option_in_response_raises(self):
        session = self._session(MCodeDialect(), response={"configOptions": [
            {"id": "model", "category": "model", "currentValue": "x"}]})
        with self.assertRaises(PlatformError) as ctx:
            session._apply_startup_config()
        self.assertEqual(ctx.exception.details.get("failure_reason"),
                         "startup_config_not_applied")

    def test_06_peer_error_keeps_category_and_adds_reason(self):
        err = PlatformError(ErrorCategory.USAGE_LIMIT, "You have reached your limit")
        session = self._session(MCodeDialect(), error=err)
        with self.assertRaises(PlatformError) as ctx:
            session._apply_startup_config()
        self.assertEqual(ctx.exception.category, ErrorCategory.USAGE_LIMIT)
        self.assertEqual(ctx.exception.details.get("failure_reason"),
                         "startup_config_option_failed")
        self.assertEqual(ctx.exception.details.get("config_id"), "permissionMode")


if __name__ == "__main__":
    unittest.main(verbosity=2)
