#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7 T1 验收测试：provider 档案与体检接线。

夹具一律放 tempfile：真实 provider 档案由 T2 的探针跑出证据后再写，
本测试不许在 platform/profiles/providers/ 下建任何文件。

运行：python3 tests/test_m7_profiles.py
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from providers.profiles import (  # noqa: E402
    GATES,
    LEGACY_VERIFIED_KEYS,
    has_provider_profile,
    is_provider_profile,
    list_providers,
    load_provider_profile,
    missing_gates,
    provider_identity,
    provider_profile_path,
)
from runner.binding import Binding, RoleBinding  # noqa: E402
from runner.preflight import evaluate, load_profile  # noqa: E402

PROFILES_DIR = os.path.join(ROOT, "platform", "profiles")
SHIPPED_PROFILE = os.path.join(PROFILES_DIR, "kimi.json")


class FakeFlow:
    """最小工作流替身：只带 roles（角色名 -> needs）。"""

    def __init__(self, roles):
        self.roles = roles


def base_profile(**over):
    """一份合成档案：prompt 与 forms 已实测，其余能力不声明。"""
    profile = {
        "name": "fakeh",
        "version": "1.0.0",
        "headless": "acp",
        "command": ["cafe-no-such-command"],
        "native_readonly": False,
        "question_channel": "acp_toolcall",
        "mcp": True,
        "resume": True,
        "plan_review": False,
        "capability_status": {
            "prompt": "contract_tested",
            "forms": "contract_tested",
        },
    }
    profile.update(over)
    return profile


def write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


class TempDirCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.profiles = self.tmp / "profiles"
        self.profiles.mkdir()

    def write_default(self, harness="fakeh", profile=None):
        write_json(self.profiles / ("%s.json" % harness), profile or base_profile())

    def write_provider(self, harness, provider, profile):
        write_json(
            self.profiles / "providers" / harness / ("%s.json" % provider), profile
        )

    def binding(self, role="writer", harness="fakeh", provider=None, model=None):
        return Binding(
            defaults={},
            roles={
                role: RoleBinding(
                    role=role, harness=harness, provider=provider, model=model
                )
            },
            env={},
            source_path="",
        )


class PathAndListTest(TempDirCase):
    def test_01_provider_profile_path_shape(self):
        path = provider_profile_path("kimi", "moonshot", self.profiles)
        self.assertEqual(
            path, self.profiles / "providers" / "kimi" / "moonshot.json"
        )

    def test_02_has_provider_profile(self):
        self.assertFalse(has_provider_profile("kimi", "moonshot", self.profiles))
        self.write_provider("kimi", "moonshot", base_profile())
        self.assertTrue(has_provider_profile("kimi", "moonshot", self.profiles))
        self.assertFalse(has_provider_profile("kimi", "other", self.profiles))

    def test_03_list_providers_missing_dir_is_empty(self):
        self.assertEqual(list_providers("kimi", self.profiles), [])

    def test_04_list_providers_sorted(self):
        self.write_provider("kimi", "zeta", base_profile())
        self.write_provider("kimi", "alpha", base_profile())
        self.write_provider("kimi", "mid", base_profile())
        write_json(self.profiles / "providers" / "kimi" / "not-json.txt", {})
        self.assertEqual(list_providers("kimi", self.profiles), ["alpha", "mid", "zeta"])
        self.assertEqual(list_providers("other", self.profiles), [])


class LoadProfileTest(TempDirCase):
    def test_05_default_profile_unchanged(self):
        """不给 provider：与改动前逐字节一致（内容等于出厂档案原文）。"""
        with open(SHIPPED_PROFILE, "r", encoding="utf-8") as handle:
            shipped = json.load(handle)
        self.assertEqual(load_profile("kimi", PROFILES_DIR), shipped)

    def test_06_provider_missing_falls_back_to_default(self):
        """给了 provider 但文件不存在：仍返回默认档案。"""
        self.write_default("fakeh")
        default = load_profile("fakeh", str(self.profiles))
        self.assertEqual(
            load_profile("fakeh", str(self.profiles), provider="nosuch"), default
        )

    def test_07_provider_exists_returns_provider_profile(self):
        """给了 provider 且文件存在：返回 provider 档案。"""
        self.write_default("fakeh")
        provider_profile = base_profile(
            provider="provA", model="model-a", verified={"tool_calls": True}
        )
        self.write_provider("fakeh", "provA", provider_profile)
        got = load_profile("fakeh", str(self.profiles), provider="provA")
        self.assertEqual(got, provider_profile)
        self.assertNotEqual(got, load_profile("fakeh", str(self.profiles)))

    def test_08_shipped_kimi_provider_still_default(self):
        """出厂档案目录下没有 providers/kimi/moonshot.json 时仍走默认档案。"""
        self.assertFalse(
            has_provider_profile("kimi", "moonshot", PROFILES_DIR),
            "platform/profiles/providers/ 下不许建文件",
        )
        with open(SHIPPED_PROFILE, "r", encoding="utf-8") as handle:
            shipped = json.load(handle)
        self.assertEqual(
            load_profile("kimi", PROFILES_DIR, provider="moonshot"), shipped
        )

    def test_09_load_provider_profile_missing_returns_none(self):
        self.assertIsNone(
            load_provider_profile("kimi", "nosuch", str(self.profiles))
        )

    def test_10_load_provider_profile_broken_raises(self):
        path = self.profiles / "providers" / "kimi" / "broken.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{not json", encoding="utf-8")
        with self.assertRaises(PlatformError) as ctx:
            load_provider_profile("kimi", "broken", str(self.profiles))
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertIn("path", ctx.exception.details)
        self.assertEqual(ctx.exception.details["path"], str(path))

    def test_11_load_provider_profile_not_object_raises(self):
        write_json(self.profiles / "providers" / "kimi" / "list.json", [1, 2])
        with self.assertRaises(PlatformError) as ctx:
            load_provider_profile("kimi", "list", str(self.profiles))
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertIn("path", ctx.exception.details)


class IdentityTest(unittest.TestCase):
    def test_12_identity_from_top_level_string(self):
        identity = provider_identity(
            {"harness": "kimi", "provider": "moonshot", "model": "kimi-k2"}
        )
        self.assertEqual(
            identity, {"harness": "kimi", "provider": "moonshot", "model": "kimi-k2"}
        )

    def test_13_identity_from_top_level_object(self):
        identity = provider_identity(
            {"harness": "kimi", "provider": {"id": "moonshot"}, "model": "kimi-k2"}
        )
        self.assertEqual(identity["provider"], "moonshot")
        self.assertEqual(identity["model"], "kimi-k2")
        self.assertEqual(identity["harness"], "kimi")

    def test_14_identity_from_providers_list(self):
        identity = provider_identity(
            {
                "name": "kimi",
                "providers": [
                    {"id": "moonshot", "models": ["kimi-k2", "kimi-k2b"]}
                ],
            }
        )
        self.assertEqual(identity["provider"], "moonshot")
        self.assertEqual(identity["model"], "kimi-k2")
        self.assertEqual(identity["harness"], "kimi")

    def test_15_identity_unknown_but_three_keys_always(self):
        identity = provider_identity({})
        self.assertEqual(set(identity.keys()), {"harness", "provider", "model"})
        self.assertEqual(identity["provider"], "unknown")
        self.assertEqual(identity["model"], "unknown")
        self.assertEqual(identity["harness"], "unknown")

    def test_16_is_provider_profile(self):
        self.assertTrue(is_provider_profile({"provider": "moonshot"}))
        self.assertTrue(is_provider_profile({"provider": {"id": "moonshot"}}))
        self.assertFalse(is_provider_profile({"name": "kimi"}))
        with open(SHIPPED_PROFILE, "r", encoding="utf-8") as handle:
            self.assertFalse(is_provider_profile(json.load(handle)))


class MissingGatesTest(unittest.TestCase):
    def test_17_all_true_is_empty(self):
        verified = {
            "tool_calls": True,
            "streaming": True,
            "context_params": True,
            "min_e2e": True,
        }
        self.assertEqual(missing_gates({"verified": verified}), [])

    def test_18_missing_two_in_gate_order(self):
        verified = {"tool_calls": True, "context_params": True}
        self.assertEqual(
            missing_gates({"verified": verified}), ["streaming", "min_e2e"]
        )

    def test_19_only_explicit_true_passes(self):
        """字符串 "true" 与数字 1 都不算过闸。"""
        verified = {
            "tool_calls": "true",
            "streaming": 1,
            "context_params": True,
            "min_e2e": True,
        }
        self.assertEqual(
            missing_gates({"verified": verified}), ["tool_calls", "streaming"]
        )

    def test_20_legacy_keys_map(self):
        verified = {"tool_call": True, "stream": True, "context": True, "e2e": True}
        self.assertEqual(missing_gates({"verified": verified}), [])
        self.assertEqual(
            sorted(LEGACY_VERIFIED_KEYS.values()), sorted(GATES)
        )

    def test_21_no_verified_means_all_missing(self):
        self.assertEqual(missing_gates({}), list(GATES))
        self.assertEqual(missing_gates({"verified": None}), list(GATES))

    def test_22_verified_from_providers_list(self):
        profile = {
            "providers": [
                {
                    "id": "moonshot",
                    "models": ["kimi-k2"],
                    "verified": {
                        "tool_call": True,
                        "stream": True,
                        "context": False,
                        "e2e": True,
                    },
                }
            ]
        }
        self.assertEqual(missing_gates(profile), ["context_params"])

    def test_23_new_key_wins_over_legacy_key(self):
        profile = {
            "verified": {
                "tool_calls": False,
                "tool_call": True,
                "streaming": True,
                "context_params": True,
                "min_e2e": True,
            }
        }
        self.assertEqual(missing_gates(profile), ["tool_calls"])


class EvaluateGateTest(TempDirCase):
    def _provider_profile(self, verified):
        return base_profile(
            provider="provA", model="model-a", verified=verified
        )

    def test_24_missing_gates_blocks_role(self):
        self.write_default("fakeh")
        self.write_provider(
            "fakeh",
            "provA",
            self._provider_profile({"tool_calls": True, "streaming": True}),
        )
        report = evaluate(
            FakeFlow({"writer": ("prompt", "forms")}),
            self.binding(provider="provA"),
            profiles_dir=str(self.profiles),
        )
        self.assertFalse(report.ok)
        self.assertIn("gate:writer:context_params", report.blocked)
        self.assertIn("gate:writer:min_e2e", report.blocked)
        self.assertNotIn("gate:writer:tool_calls", report.blocked)
        gate_checks = [c for c in report.checks if c.name == "gate.writer"]
        self.assertTrue(gate_checks)
        self.assertFalse(gate_checks[0].ok)
        self.assertEqual(gate_checks[0].level, "error")
        self.assertIn("context_params", gate_checks[0].detail)
        self.assertIn("min_e2e", gate_checks[0].detail)

    def test_25_allow_unverified_does_not_release_gates(self):
        """allow_unverified 不许放行四道闸（硬约束 30）。"""
        self.write_default("fakeh")
        self.write_provider(
            "fakeh", "provA", self._provider_profile({"tool_calls": True})
        )
        report = evaluate(
            FakeFlow({"writer": ("prompt", "forms")}),
            self.binding(provider="provA"),
            profiles_dir=str(self.profiles),
            allow_unverified=True,
        )
        self.assertFalse(report.ok)
        self.assertIn("gate:writer:streaming", report.blocked)
        self.assertIn("gate:writer:context_params", report.blocked)
        self.assertIn("gate:writer:min_e2e", report.blocked)

    def test_26_no_provider_profile_no_gate_entries(self):
        """没有 provider 档案时，blocked 里不出现任何 gate: 前缀项。"""
        self.write_default("fakeh")
        report = evaluate(
            FakeFlow({"writer": ("prompt", "forms")}),
            self.binding(provider="provA"),
            profiles_dir=str(self.profiles),
        )
        self.assertTrue(report.ok)
        self.assertEqual([b for b in report.blocked if b.startswith("gate:")], [])

    def test_27_default_profile_no_gate_entries(self):
        """不给 provider（绑定的 provider 为空）时也不查闸。"""
        self.write_default("fakeh")
        report = evaluate(
            FakeFlow({"writer": ("prompt", "forms")}),
            self.binding(provider=None),
            profiles_dir=str(self.profiles),
        )
        self.assertTrue(report.ok)
        self.assertEqual([b for b in report.blocked if b.startswith("gate:")], [])

    def test_28_provider_profile_with_all_gates_passes(self):
        """四道闸全过 → provider 档案本身不拦。"""
        self.write_default("fakeh")
        self.write_provider(
            "fakeh",
            "provA",
            self._provider_profile(
                {
                    "tool_calls": True,
                    "streaming": True,
                    "context_params": True,
                    "min_e2e": True,
                }
            ),
        )
        report = evaluate(
            FakeFlow({"writer": ("prompt", "forms")}),
            self.binding(provider="provA"),
            profiles_dir=str(self.profiles),
        )
        self.assertTrue(report.ok)
        self.assertEqual([b for b in report.blocked if b.startswith("gate:")], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
