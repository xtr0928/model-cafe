#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7 T2 验收测试：四道闸的判定与探针的证据形状。

夹具一律手写证据表，不依赖实跑：探针实跑由主会话在 M4 收官后单独安排。
本测试也不许在 platform/profiles/providers/ 下建任何文件。

运行：python3 tests/test_m7_gates.py
"""

import copy
import hashlib
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.events import EventStore  # noqa: E402
from providers import probe as probe_mod  # noqa: E402
from providers.gates import GATE_NAMES, apply_to_profile, judge  # noqa: E402
from providers.profiles import LEGACY_VERIFIED_KEYS, missing_gates  # noqa: E402

PROFILES_DIR = os.path.join(ROOT, "platform", "profiles")

#: 密钥样式的扫描正则（硬约束 28）。
SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")


def full_evidence():
    """四项齐全的证据表（手写夹具）。"""
    return {
        "harness": "kimi",
        "provider": "moonshot",
        "model": "kimi-k2",
        "tool_calls": {
            "status": "succeeded",
            "tool_call_events": [
                {
                    "toolCallId": "0:tool_1",
                    "title": "Read",
                    "kind": "read",
                    "status": "completed",
                }
            ],
        },
        "streaming": {
            "status": "succeeded",
            "chunks": 3,
            "final_text_complete": True,
            "seq": [1, 2, 3],
        },
        "context_params": {
            "status": "succeeded",
            "accepted": True,
            "config_options": [{"id": "model", "value": "kimi-k2"}],
            "model_listed": True,
        },
        "min_e2e": {
            "status": "succeeded",
            "artifact_sha256": "a" * 64,
            "artifact_bytes": 128,
        },
    }


def base_profile():
    """一份合成档案：provider 身份 + 旧键名的 verified。"""
    return {
        "name": "kimi",
        "version": "2.10.0",
        "headless": "acp",
        "command": ["cafe-no-such-command"],
        "mcp": True,
        "provider": {
            "id": "moonshot",
            "label": "moonshot",
            "channel": "unknown",
            "base_url": None,
            "api_key_env": "MOONSHOT_API_KEY",
        },
        "model": "kimi-k2",
    }


class JudgeFullEvidenceTest(unittest.TestCase):
    """四项齐全 → passed 为真、missing 为空。"""

    def test_01_all_gates_pass(self):
        verdict = judge(full_evidence())
        self.assertTrue(verdict["passed"], verdict)
        self.assertEqual(verdict["missing"], [])
        self.assertEqual(sorted(verdict["gates"]), sorted(GATE_NAMES))
        for name in GATE_NAMES:
            self.assertIs(verdict["gates"][name]["ok"], True)
            self.assertTrue(verdict["gates"][name]["reason"])

    def test_02_verdict_shape(self):
        verdict = judge(full_evidence())
        self.assertEqual(set(verdict), {"passed", "gates", "missing"})
        self.assertIsInstance(verdict["passed"], bool)
        self.assertIsInstance(verdict["missing"], list)
        for item in verdict["gates"].values():
            self.assertEqual(set(item), {"ok", "reason"})
            self.assertIsInstance(item["ok"], bool)
            self.assertIsInstance(item["reason"], str)


class JudgeMissingGateTest(unittest.TestCase):
    """缺哪道闸就报哪道闸，passed 为假。"""

    def _judge(self, mutate):
        evidence = full_evidence()
        mutate(evidence)
        return judge(evidence)

    def test_03_no_tool_call_events(self):
        verdict = self._judge(lambda e: e["tool_calls"].update({"tool_call_events": []}))
        self.assertIn("tool_calls", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_04_tool_call_event_missing_fields(self):
        verdict = self._judge(
            lambda e: e["tool_calls"].update(
                {"tool_call_events": [{"toolCallId": "0:tool_1"}]}
            )
        )
        self.assertIn("tool_calls", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_05_single_chunk_is_not_streaming(self):
        verdict = self._judge(
            lambda e: e["streaming"].update({"chunks": 1, "seq": [1]})
        )
        self.assertIn("streaming", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_06_seq_not_increasing(self):
        verdict = self._judge(lambda e: e["streaming"].update({"seq": [3, 1, 2]}))
        self.assertIn("streaming", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_07_final_text_complete_string_true(self):
        verdict = self._judge(
            lambda e: e["streaming"].update({"final_text_complete": "true"})
        )
        self.assertIn("streaming", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_08_missing_artifact_sha256(self):
        verdict = self._judge(lambda e: e["min_e2e"].pop("artifact_sha256"))
        self.assertIn("min_e2e", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_09_short_sha256(self):
        verdict = self._judge(
            lambda e: e["min_e2e"].update({"artifact_sha256": "a" * 63})
        )
        self.assertIn("min_e2e", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_10_zero_bytes(self):
        verdict = self._judge(lambda e: e["min_e2e"].update({"artifact_bytes": 0}))
        self.assertIn("min_e2e", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_11_not_run_markers(self):
        for marker in ("unknown", "skipped"):
            evidence = full_evidence()
            evidence["tool_calls"] = {"status": marker, "reason": "没跑"}
            verdict = judge(evidence)
            self.assertIn("tool_calls", verdict["missing"], marker)
            self.assertFalse(verdict["passed"], marker)

    def test_12_none_section_is_missing(self):
        evidence = full_evidence()
        evidence["streaming"] = None
        verdict = judge(evidence)
        self.assertIn("streaming", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_13_missing_order_follows_gate_names(self):
        evidence = full_evidence()
        for name in GATE_NAMES:
            evidence.pop(name)
        verdict = judge(evidence)
        self.assertEqual(verdict["missing"], list(GATE_NAMES))

    def test_14_evidence_not_dict(self):
        for bad in (None, [], "x", 7):
            verdict = judge(bad)
            self.assertEqual(verdict["missing"], list(GATE_NAMES), bad)
            self.assertFalse(verdict["passed"], bad)
            for name in GATE_NAMES:
                self.assertIs(verdict["gates"][name]["ok"], False)

    def test_15_judge_does_not_raise(self):
        # 证据段里塞各种怪形状，判定不许抛异常。
        evidence = {
            "tool_calls": ["不是字典"],
            "streaming": {"chunks": "很多", "final_text_complete": 1, "seq": "abc"},
            "context_params": {"accepted": "true", "config_options": {}, "model_listed": 1},
            "min_e2e": {"status": "succeeded", "artifact_sha256": 123, "artifact_bytes": True},
        }
        verdict = judge(evidence)
        self.assertEqual(verdict["missing"], list(GATE_NAMES))


class JudgeStatusOptionalTest(unittest.TestCase):
    """status 缺省不算缺；只有 min_e2e 明确要求 status == "succeeded"。"""

    def test_31_sections_without_status_still_judge_by_fields(self):
        evidence = full_evidence()
        for name in ("tool_calls", "streaming", "context_params"):
            evidence[name].pop("status")
        verdict = judge(evidence)
        self.assertEqual(verdict["missing"], [], verdict)
        self.assertTrue(verdict["passed"], verdict)

    def test_32_min_e2e_without_status_is_missing(self):
        evidence = full_evidence()
        evidence["min_e2e"].pop("status")
        verdict = judge(evidence)
        self.assertEqual(verdict["missing"], ["min_e2e"])
        self.assertFalse(verdict["passed"])

    def test_33_unknown_status_value_is_missing(self):
        evidence = full_evidence()
        evidence["context_params"]["status"] = "weird"
        verdict = judge(evidence)
        self.assertEqual(verdict["missing"], ["context_params"])


class LegacyKeyConsistencyTest(unittest.TestCase):
    """旧键名的 verified 与 gates.judge 口径一致。"""

    def _legacy_profile(self, evidence):
        verdict = judge(evidence)
        gates = verdict["gates"]
        profile = base_profile()
        legacy = {new: old for old, new in LEGACY_VERIFIED_KEYS.items()}
        profile["verified"] = {
            legacy["tool_calls"]: gates["tool_calls"]["ok"],
            legacy["streaming"]: gates["streaming"]["ok"],
            legacy["context_params"]: gates["context_params"]["ok"],
            legacy["min_e2e"]: gates["min_e2e"]["ok"],
        }
        return profile, verdict

    def test_16_full_evidence_same_missing(self):
        evidence = full_evidence()
        profile, verdict = self._legacy_profile(evidence)
        self.assertEqual(missing_gates(profile), verdict["missing"])
        self.assertEqual(missing_gates(profile), [])

    def test_17_partial_evidence_same_missing(self):
        variants = []
        one = full_evidence()
        one["tool_calls"]["tool_call_events"] = []
        variants.append(one)
        two = full_evidence()
        two["streaming"]["chunks"] = 1
        variants.append(two)
        three = full_evidence()
        three["context_params"]["model_listed"] = False
        variants.append(three)
        four = full_evidence()
        four["min_e2e"].pop("artifact_sha256")
        variants.append(four)
        five = full_evidence()
        five["streaming"]["seq"] = [2, 1]
        variants.append(five)
        for evidence in variants:
            profile, verdict = self._legacy_profile(evidence)
            self.assertEqual(
                missing_gates(profile),
                verdict["missing"],
                verdict,
            )


class ApplyToProfileTest(unittest.TestCase):
    """apply_to_profile：不改传入对象、字段齐全、不写密钥。"""

    def test_18_does_not_mutate_input(self):
        profile = base_profile()
        before = copy.deepcopy(profile)
        result = apply_to_profile(
            profile,
            judge(full_evidence()),
            verified_by="tester",
            now="2026-12-11T00:00:00+08:00",
        )
        self.assertEqual(profile, before)
        self.assertIsNot(result, profile)

    def test_19_result_shape(self):
        result = apply_to_profile(
            base_profile(),
            judge(full_evidence()),
            verified_by="tester",
            now="2026-12-11T00:00:00+08:00",
        )
        self.assertEqual(set(result["verified"]), set(GATE_NAMES))
        for name in GATE_NAMES:
            self.assertIs(result["verified"][name], True)
        self.assertEqual(result["verified_at"], "2026-12-11T00:00:00+08:00")
        self.assertEqual(result["verified_by"], "tester")
        # 原有字段原样保留
        self.assertEqual(result["name"], "kimi")
        self.assertEqual(result["provider"], base_profile()["provider"])
        self.assertEqual(result["model"], "kimi-k2")

    def test_20_partial_verdict_records_false(self):
        evidence = full_evidence()
        evidence["tool_calls"]["tool_call_events"] = []
        verdict = judge(evidence)
        result = apply_to_profile(
            base_profile(), verdict, verified_by="tester", now="2026-12-11T00:00:00+08:00"
        )
        self.assertIs(result["verified"]["tool_calls"], False)
        self.assertIs(result["verified"]["streaming"], True)

    def test_21_no_secret_in_result(self):
        profile = base_profile()
        profile["notes"] = "手滑贴了密钥 sk-abcdefgh12345678 进来"
        result = apply_to_profile(
            profile,
            judge(full_evidence()),
            verified_by="tester",
            now="2026-12-11T00:00:00+08:00",
        )
        blob = json.dumps(result, ensure_ascii=False)
        self.assertIsNone(SECRET_RE.search(blob), blob)
        # 密钥值不许原样留下，但环境变量名要留着
        self.assertEqual(result["provider"]["api_key_env"], "MOONSHOT_API_KEY")


def frames_of(updates):
    """把 update 对象包成帧日志记录。"""
    frames = []
    for index, update in enumerate(updates):
        frames.append(
            {
                "ts": "2026-12-11T00:00:0%d.000+08:00" % index,
                "dir": "in",
                "frame": {
                    "jsonrpc": "2.0",
                    "method": "session/update",
                    "params": {"sessionId": "s-1", "update": update},
                },
            }
        )
    return frames


TOOL_CALL_UPDATE = {
    "sessionUpdate": "tool_call",
    "toolCallId": "0:tool_1",
    "title": "Read",
    "kind": "read",
    "status": "pending",
}


def chunk_update(text):
    return {
        "sessionUpdate": "agent_message_chunk",
        "content": {"type": "text", "text": text},
    }


class ProbeEvidenceShapeTest(unittest.TestCase):
    """探针产出的证据表形状必须能被 gates.judge 收口。"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_22_evidence_file_path_shape(self):
        path = probe_mod.evidence_file_path(self.tmp, "kimi", "moonshot")
        self.assertEqual(path, self.tmp / "kimi-moonshot-probe.json")

    def test_23_collect_updates_ignores_other_frames(self):
        frames = frames_of([TOOL_CALL_UPDATE, chunk_update("ab")])
        frames.append({"dir": "in", "frame": {"method": "session/prompt", "params": {}}})
        frames.append({"dir": "out", "frame": {"method": "session/update", "params": {"update": chunk_update("x")}}})
        updates = probe_mod.collect_updates(frames)
        self.assertEqual(len(updates), 2)

    def test_24_probe_evidence_satisfies_judge(self):
        updates = probe_mod.collect_updates(
            frames_of([TOOL_CALL_UPDATE, chunk_update("ab"), chunk_update("cd")])
        )
        tool_calls = probe_mod.tool_calls_evidence(updates)
        streaming = probe_mod.streaming_evidence(
            updates, turn_status="completed", turn_text="abcd"
        )
        context = probe_mod.context_params_evidence(
            {"sessionId": "s-1", "configOptions": [{"id": "model", "value": "kimi-k2"}]},
            model="kimi-k2",
            provider_models=["kimi-k2"],
        )
        artifact = self.tmp / "probe-artifact.json"
        artifact.write_bytes(b'{"ok": true}')
        e2e = probe_mod.min_e2e_evidence(artifact, turn_status="completed")

        evidence = {
            "tool_calls": tool_calls,
            "streaming": streaming,
            "context_params": context,
            "min_e2e": e2e,
        }
        verdict = judge(evidence)
        self.assertTrue(verdict["passed"], verdict)
        self.assertEqual(verdict["missing"], [])
        self.assertEqual(e2e["artifact_sha256"], hashlib.sha256(b'{"ok": true}').hexdigest())
        self.assertEqual(e2e["artifact_bytes"], len(b'{"ok": true}'))

    def test_25_probe_evidence_without_tool_call_is_missing(self):
        updates = probe_mod.collect_updates(
            frames_of([chunk_update("ab"), chunk_update("cd")])
        )
        evidence = {
            "tool_calls": probe_mod.tool_calls_evidence(updates),
            "streaming": probe_mod.streaming_evidence(
                updates, turn_status="completed", turn_text="abcd"
            ),
            "context_params": probe_mod.context_params_evidence(
                {"sessionId": "s-1", "configOptions": [{"id": "model", "value": "kimi-k2"}]},
                model="kimi-k2",
                provider_models=["kimi-k2"],
            ),
            "min_e2e": probe_mod.min_e2e_evidence(
                self.tmp / "不存在.json", turn_status="completed"
            ),
        }
        verdict = judge(evidence)
        self.assertIn("tool_calls", verdict["missing"])
        self.assertIn("min_e2e", verdict["missing"])
        self.assertFalse(verdict["passed"])

    def test_26_streaming_single_chunk_not_streaming(self):
        updates = probe_mod.collect_updates(frames_of([chunk_update("abcd")]))
        streaming = probe_mod.streaming_evidence(
            updates, turn_status="completed", turn_text="abcd"
        )
        self.assertEqual(streaming["chunks"], 1)
        verdict = judge({"streaming": streaming})
        self.assertIn("streaming", verdict["missing"])

    def test_27_context_params_without_config_options(self):
        context = probe_mod.context_params_evidence({}, model="kimi-k2")
        self.assertIs(context["accepted"], False)
        verdict = judge({"context_params": context})
        self.assertIn("context_params", verdict["missing"])


#: 实测的 configOptions 形状（Kimi 2.10.0 真跑，证据见
#: tests/probes/logs/m7/kimi-moonshot-probe.json）。原样抄下来当夹具。
REAL_CONFIG_OPTIONS = [
    {
        "type": "select",
        "id": "model",
        "name": "Model",
        "category": "model",
        "currentValue": "kimi-code/k3.1-pro",
        "options": [
            {"value": "kimi-code/kimi-for-coding", "name": "K2.8 Preview"},
            {"value": "kimi-code/kimi-for-coding-highspeed", "name": "K2.7 Code Highspeed"},
            {"value": "kimi-code/k3-256k", "name": "K3-256k (Retiring Dec 18)"},
            {
                "value": "kimi-code/k3.1-pro-highspeed",
                "name": "K3.1 Pro Highspeed 2x Usage Cost",
            },
            {"value": "kimi-code/k3", "name": "K3 (Retiring Dec 18)"},
            {"value": "kimi-code/k3.1-pro", "name": "K3.1 Pro"},
        ],
    },
    {
        "type": "select",
        "id": "thinking",
        "name": "Thinking",
        "category": "thought_level",
        "currentValue": "high",
        "options": [
            {"value": "low", "name": "Thinking Low"},
            {"value": "high", "name": "Thinking High"},
            {"value": "max", "name": "Thinking Max"},
        ],
    },
    {
        "type": "select",
        "id": "mode",
        "name": "Mode",
        "category": "mode",
        "currentValue": "default",
        "options": [
            {"value": "default", "name": "Default"},
            {"value": "plan", "name": "Plan"},
            {"value": "auto", "name": "Auto"},
            {"value": "yolo", "name": "YOLO"},
        ],
    },
]


class ContextParamsModelListTest(unittest.TestCase):
    """模型清单只认 configOptions；档案自证不算证据。"""

    def test_34_real_config_options_model_not_in_list(self):
        # 档案里 provider 的 model 是 kimi-k2，握手给的清单里没有它。
        evidence = probe_mod.context_params_evidence(
            {"sessionId": "s-1", "configOptions": REAL_CONFIG_OPTIONS},
            model="kimi-k2",
            provider_models=["kimi-k2"],
        )
        self.assertIs(evidence["model_listed"], False)
        self.assertNotIn("kimi-k2", evidence["models"])
        self.assertEqual(evidence["models_source"], "config_options")
        self.assertIs(evidence["accepted"], True)

    def test_35_real_config_options_model_in_list(self):
        evidence = probe_mod.context_params_evidence(
            {"sessionId": "s-1", "configOptions": REAL_CONFIG_OPTIONS},
            model="kimi-code/k3",
            provider_models=["kimi-k2"],
        )
        self.assertIs(evidence["model_listed"], True)
        self.assertIn("kimi-code/k3", evidence["models"])

    def test_36_models_only_contain_config_options_models(self):
        evidence = probe_mod.context_params_evidence(
            {"sessionId": "s-1", "configOptions": REAL_CONFIG_OPTIONS},
            model="kimi-k2",
            provider_models=["kimi-k2", "档案自己说的模型"],
        )
        expected = {
            "kimi-code/kimi-for-coding",
            "kimi-code/kimi-for-coding-highspeed",
            "kimi-code/k3-256k",
            "kimi-code/k3.1-pro-highspeed",
            "kimi-code/k3",
            "kimi-code/k3.1-pro",
        }
        self.assertEqual(set(evidence["models"]), expected)
        self.assertNotIn("档案自己说的模型", evidence["models"])

    def test_37_no_model_section_is_not_proof(self):
        # configOptions 里只有 thinking/mode，没有任何模型段。
        config_options = [item for item in REAL_CONFIG_OPTIONS if item["id"] != "model"]
        evidence = probe_mod.context_params_evidence(
            {"sessionId": "s-1", "configOptions": config_options},
            model="kimi-k2",
            provider_models=["kimi-k2"],
        )
        self.assertEqual(evidence["models"], [])
        self.assertEqual(evidence["models_source"], "none")
        self.assertIs(evidence["model_listed"], False)
        # 档案声明的模型只作记录，不参与判定
        self.assertEqual(evidence["provider_profile_models"], ["kimi-k2"])

    def test_38_accepted_requires_non_empty_config_options(self):
        without = probe_mod.context_params_evidence(
            {"sessionId": "s-1"}, model="kimi-k2", provider_models=["kimi-k2"]
        )
        self.assertIs(without["accepted"], False)
        empty = probe_mod.context_params_evidence(
            {"sessionId": "s-1", "configOptions": []},
            model="kimi-k2",
            provider_models=["kimi-k2"],
        )
        self.assertIs(empty["accepted"], False)
        # sessionId 也没有更不行
        no_session = probe_mod.context_params_evidence(
            {"configOptions": REAL_CONFIG_OPTIONS}, model="kimi-code/k3"
        )
        self.assertIs(no_session["accepted"], False)

    def test_39_gate_blocks_when_model_not_listed(self):
        # 端到端过一遍 gates.judge：kimi-k2 不在清单里，context_params 必须判缺。
        context = probe_mod.context_params_evidence(
            {"sessionId": "s-1", "configOptions": REAL_CONFIG_OPTIONS},
            model="kimi-k2",
            provider_models=["kimi-k2"],
        )
        evidence = full_evidence()
        evidence["context_params"] = context
        verdict = judge(evidence)
        self.assertEqual(verdict["missing"], ["context_params"])
        self.assertFalse(verdict["passed"])


class ProbeDefaultNoProfileTest(unittest.TestCase):
    """探针默认不写 provider 档案。"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.profiles = self.tmp / "profiles"
        self.profiles.mkdir()
        self.data = self.tmp / "data"
        self.out = self.tmp / "out"

    def test_28_write_profile_defaults_to_false(self):
        import inspect

        signature = inspect.signature(probe_mod.probe)
        self.assertIs(signature.parameters["write_profile"].default, False)

    def test_29_no_profile_written_and_event_logged(self):
        # 没有这个 harness 的能力档案：探针起不了会话，四道闸全缺，
        # 但证据与事件必须留下，档案目录不许被创建。
        result = probe_mod.probe(
            "no-such-harness",
            "no-such-provider",
            profiles_dir=self.profiles,
            data_dir=self.data,
            out_dir=self.out,
        )
        self.assertFalse(result["profile_written"])
        self.assertIsNone(result["profile_path"])
        self.assertFalse((self.profiles / "providers").exists())
        self.assertEqual(result["missing"], list(GATE_NAMES))
        self.assertFalse(result["passed"])

        evidence_path = Path(result["evidence_path"])
        self.assertTrue(evidence_path.is_file())
        doc = json.loads(evidence_path.read_text(encoding="utf-8"))
        self.assertEqual(doc["verdict"]["missing"], list(GATE_NAMES))
        self.assertEqual(doc["evidence"]["tool_calls"]["status"], "unknown")

        store = EventStore(self.data)
        try:
            events = store.read()
        finally:
            store.close()
        gate_events = [e for e in events if e.type == "provider.gate.checked"]
        self.assertEqual(len(gate_events), 1, [e.type for e in events])
        payload = gate_events[0].payload
        for key in (
            "harness",
            "provider",
            "model",
            "gates",
            "missing",
            "passed",
            "evidence_path",
        ):
            self.assertIn(key, payload)
        self.assertFalse(payload["passed"])
        self.assertEqual(payload["missing"], list(GATE_NAMES))

    def test_30_no_profile_written_even_with_write_profile_when_gates_missing(self):
        result = probe_mod.probe(
            "no-such-harness",
            "no-such-provider",
            profiles_dir=self.profiles,
            data_dir=self.data,
            out_dir=self.out,
            write_profile=True,
        )
        self.assertFalse(result["profile_written"])
        self.assertFalse((self.profiles / "providers").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
