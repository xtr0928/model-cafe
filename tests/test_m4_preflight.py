#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""体检的只读两档（契约第 3 节第 17 条）。

只读能力分两档，不许混为一谈：
- 原生档：模式锁生效（native_readonly 为真且 capability_status.readonly 是 contract_tested）。
- 补偿档：模式锁锁不上，靠权限拒写 + 阶段前后快照比对。档案里 readonly_compensation
  为真才走这一档，且**必须记成 warning 级降级**：落 preflight.downgraded 事件，
  载荷写明「只读靠补偿手段，模式锁缺失」。
- 两档都达不到才 blocked。

本测试只做纯单元测试：读临时目录里造的档案，不起真实 harness、不跑真实 Kimi。

运行：python3 tests/test_m4_preflight.py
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
from runner.binding import load_binding  # noqa: E402
from runner.preflight import (  # noqa: E402
    CONTRACT_TESTED,
    LEVEL_ERROR,
    LEVEL_INFO,
    LEVEL_WARNING,
    READONLY_TIER_COMPENSATION,
    READONLY_TIER_NATIVE,
    PreflightReport,
    _readonly_compensation,
    _readonly_tier,
    load_profile,
    preflight,
    report_payload,
)

PROFILES_DIR = os.path.join(ROOT, "platform", "profiles")

PLATFORM_TOML = """schema = 1

[defaults]
timeout_s = 900
max_steps = 60
worktree_root = "~/.platform/worktrees"

[bind.writer]
harness = "kimi"
provider = "moonshot"
model = "kimi-k2"

[env.kimi]
KIMI_DATA_DIR = "~/.platform/accounts/kimi"
"""


class FakeFlow:
    """最小工作流替身：只带 roles（角色名 -> needs）。"""

    def __init__(self, roles):
        self.roles = roles


class FakeEvents:
    """只记 append 调用的假事件中心，用来验事件类型。"""

    def __init__(self):
        self.calls = []

    def append(self, event_type, run_id=None, payload=None, **kwargs):
        self.calls.append((event_type, run_id, payload))


def make_profile(**overrides):
    """造一份 kimi 档案的副本，按 overrides 改字段。"""
    base = {
        "name": "kimi",
        "version": "2.10.0",
        "headless": "acp",
        "command": ["kimi", "acp"],
        "modes": {"plan": None, "readonly": None, "edit": None},
        "native_readonly": False,
        "permission_channel": "acp_request",
        "question_channel": "acp_toolcall",
        "plan_review": False,
        "resume": True,
        "fork": True,
        "steer": "none",
        "usage": True,
        "mcp": True,
        "skills": False,
        "min_version": "2.10.0",
        "extensions": {},
        "providers": [],
        "capability_status": {
            "prompt": CONTRACT_TESTED,
            "forms": CONTRACT_TESTED,
            "usage": CONTRACT_TESTED,
            "readonly": "unverified",
            "edit": "unverified",
            "plan": "unverified",
            "resume": "unverified",
        },
    }
    base.update(overrides)
    return base


class ProfileDirCase(unittest.TestCase):
    """给每个用例造一份独立的档案目录与绑定。"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

        self.profiles = self.tmp / "profiles"
        self.profiles.mkdir()

        toml_path = self.tmp / "platform.toml"
        toml_path.write_text(PLATFORM_TOML, encoding="utf-8")
        self.binding = load_binding(toml_path)

    def write_profile(self, profile, name="kimi"):
        path = self.profiles / ("%s.json" % name)
        path.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def flow(self, needs):
        return FakeFlow({"writer": tuple(needs)})


class TierUnitTest(ProfileDirCase):
    """_readonly_tier 与 _readonly_compensation 的判定。"""

    # 1. 原生档：native_readonly 为真且 capability_status.readonly 是 contract_tested
    def test_01_native_tier_detected(self):
        profile = make_profile(
            native_readonly=True,
            capability_status=dict(
                make_profile()["capability_status"], readonly=CONTRACT_TESTED
            ),
        )
        tier, reasons = _readonly_tier(profile)
        self.assertEqual(tier, READONLY_TIER_NATIVE)
        self.assertEqual(reasons, [])

    # 2. 原生档差一项（档案没写 contract_tested）就不算原生档
    def test_02_native_tier_needs_both_conditions(self):
        profile = make_profile(native_readonly=True)
        tier, _ = _readonly_tier(profile)
        self.assertNotEqual(tier, READONLY_TIER_NATIVE)

        profile = make_profile(
            capability_status=dict(
                make_profile()["capability_status"], readonly=CONTRACT_TESTED
            )
        )
        tier, _ = _readonly_tier(profile)
        self.assertNotEqual(tier, READONLY_TIER_NATIVE)

    # 3. 补偿档：原生档不满足，但档案里 readonly_compensation 为真
    def test_03_compensation_tier_detected(self):
        profile = make_profile(readonly_compensation=True)
        tier, reasons = _readonly_tier(profile)
        self.assertEqual(tier, READONLY_TIER_COMPENSATION)
        self.assertTrue(reasons)

    # 4. 补偿档的对象写法：supported 为真也算
    def test_04_compensation_dict_shape(self):
        ok, _ = _readonly_compensation(
            {"readonly_compensation": {"supported": True, "status": CONTRACT_TESTED}}
        )
        self.assertTrue(ok)

        ok, _ = _readonly_compensation(
            {"readonly_compensation": {"supported": False, "status": "unverified"}}
        )
        self.assertFalse(ok)

        # 没写 supported 就按 status 判断
        ok, _ = _readonly_compensation(
            {"readonly_compensation": {"status": CONTRACT_TESTED}}
        )
        self.assertTrue(ok)
        ok, _ = _readonly_compensation(
            {"readonly_compensation": {"status": "unverified"}}
        )
        self.assertFalse(ok)

    # 5. 补偿档的字符串写法：只有 contract_tested 算支持
    def test_05_compensation_string_shape(self):
        ok, _ = _readonly_compensation({"readonly_compensation": CONTRACT_TESTED})
        self.assertTrue(ok)
        ok, _ = _readonly_compensation({"readonly_compensation": "unverified"})
        self.assertFalse(ok)

    # 6. 档案里没有这个条目，或写法不认识，都按不支持
    def test_06_compensation_absent_or_unknown_shape(self):
        ok, _ = _readonly_compensation({})
        self.assertFalse(ok)
        ok, _ = _readonly_compensation({"readonly_compensation": 42})
        self.assertFalse(ok)

    # 7. 两档都达不到：tier 是 None
    def test_07_both_tiers_fail_is_none(self):
        tier, reasons = _readonly_tier(make_profile())
        self.assertIsNone(tier)
        self.assertTrue(reasons)


class PreflightTwoTierTest(ProfileDirCase):
    """体检整体行为：原生档通过、补偿档降级、两档都不满足才 blocked。"""

    # 8. 原生档：readonly need 放行，不记降级
    def test_08_native_tier_passes_without_downgrade(self):
        self.write_profile(
            make_profile(
                native_readonly=True,
                capability_status=dict(
                    make_profile()["capability_status"], readonly=CONTRACT_TESTED
                ),
            )
        )
        report = preflight(
            self.flow(["prompt", "readonly"]),
            self.binding,
            profiles_dir=str(self.profiles),
        )
        self.assertIsInstance(report, PreflightReport)
        self.assertTrue(report.ok)
        self.assertEqual(report.blocked, ())
        self.assertEqual(report.downgrades, ())

        check = [c for c in report.checks if c.name == "capability.writer.readonly"][0]
        self.assertEqual(check.level, LEVEL_INFO)
        self.assertTrue(check.ok)
        self.assertIn("原生档", check.detail)

    # 9. 补偿档：放行但记 warning 级降级，并落 preflight.downgraded
    def test_09_compensation_tier_downgrades_with_warning(self):
        self.write_profile(make_profile(readonly_compensation=True))
        events = FakeEvents()
        report = preflight(
            self.flow(["prompt", "readonly"]),
            self.binding,
            profiles_dir=str(self.profiles),
            events=events,
            run_id="run_test",
        )
        self.assertTrue(report.ok)
        self.assertEqual(report.blocked, ())
        self.assertIn("readonly", report.downgrades)

        check = [c for c in report.checks if c.name == "capability.writer.readonly"][0]
        self.assertEqual(check.level, LEVEL_WARNING)
        self.assertTrue(check.ok)
        self.assertIn("补偿档", check.detail)
        self.assertIn("只读靠补偿手段，模式锁缺失", check.detail)

        # 事件：落的是 preflight.downgraded，不是 completed
        types = [call[0] for call in events.calls]
        self.assertIn("preflight.downgraded", types)
        self.assertNotIn("preflight.completed", types)
        payload = [c[2] for c in events.calls if c[0] == "preflight.downgraded"][0]
        self.assertIn("readonly", payload["downgrades"])

    # 10. 补偿档时对外的只读等级与限制说明要跟着出去
    def test_10_compensation_tier_reports_readonly_level(self):
        self.write_profile(make_profile(readonly_compensation=True))
        events = FakeEvents()
        preflight(
            self.flow(["readonly"]),
            self.binding,
            profiles_dir=str(self.profiles),
            events=events,
        )
        payload = [c[2] for c in events.calls if c[0] == "preflight.downgraded"][0]
        details = " ".join(c["detail"] for c in payload["checks"])
        self.assertIn("audit-readonly", details)
        self.assertIn("不是安全边界", details)

    # 11. 两档都不满足：blocked
    def test_11_both_tiers_fail_blocks(self):
        self.write_profile(make_profile())
        with self.assertRaises(PlatformError) as ctx:
            preflight(
                self.flow(["prompt", "readonly"]),
                self.binding,
                profiles_dir=str(self.profiles),
            )
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertIn("readonly", ctx.exception.details["blocked"])

    # 12. 两档都不满足时，blocked 事件照落
    def test_12_both_tiers_fail_emits_blocked_event(self):
        self.write_profile(make_profile())
        events = FakeEvents()
        with self.assertRaises(PlatformError):
            preflight(
                self.flow(["readonly"]),
                self.binding,
                profiles_dir=str(self.profiles),
                events=events,
            )
        types = [call[0] for call in events.calls]
        self.assertIn("preflight.blocked", types)
        self.assertNotIn("preflight.downgraded", types)

    # 13. allow_unverified 仍然能把两档都不满足的 readonly 降级放行
    def test_13_allow_unverified_still_works(self):
        self.write_profile(make_profile())
        report = preflight(
            self.flow(["prompt", "readonly"]),
            self.binding,
            profiles_dir=str(self.profiles),
            allow_unverified=True,
        )
        self.assertTrue(report.ok)
        self.assertIn("readonly", report.downgrades)
        warnings = [c for c in report.checks if c.level == LEVEL_WARNING]
        self.assertTrue(warnings)
        self.assertTrue(any("降级" in c.detail for c in warnings), warnings)

    # 14. 补偿档不改变别的 need：edit / plan 仍然 blocked
    def test_14_compensation_does_not_affect_other_needs(self):
        self.write_profile(make_profile(readonly_compensation=True))
        for need in ("edit", "plan"):
            with self.subTest(need=need):
                with self.assertRaises(PlatformError) as ctx:
                    preflight(
                        self.flow([need]),
                        self.binding,
                        profiles_dir=str(self.profiles),
                    )
                self.assertIn(need, ctx.exception.details["blocked"])

    # 15. 每个结论项仍有 name、ok、level、detail 四项
    def test_15_every_check_has_four_fields(self):
        self.write_profile(make_profile(readonly_compensation=True))
        report = preflight(
            self.flow(["prompt", "readonly"]),
            self.binding,
            profiles_dir=str(self.profiles),
        )
        self.assertTrue(report.checks)
        for check in report.checks:
            for field in ("name", "ok", "level", "detail"):
                self.assertTrue(hasattr(check, field), field)
            self.assertIsInstance(check.name, str)
            self.assertTrue(check.name)
            self.assertIsInstance(check.ok, bool)
            self.assertIn(check.level, (LEVEL_ERROR, LEVEL_WARNING, LEVEL_INFO))
            self.assertIsInstance(check.detail, str)
            self.assertTrue(check.detail)

    # 16. report_payload 能把降级项带出去
    def test_16_report_payload_carries_downgrades(self):
        self.write_profile(make_profile(readonly_compensation=True))
        report = preflight(
            self.flow(["readonly"]),
            self.binding,
            profiles_dir=str(self.profiles),
        )
        payload = report_payload(report)
        self.assertTrue(payload["ok"])
        self.assertIn("readonly", payload["downgrades"])
        self.assertTrue(payload["checks"])


class ShippedProfileTest(ProfileDirCase):
    """仓库里定稿的 kimi 档案：取值必须能指到真实存在的证据文件。"""

    def _profile(self):
        return load_profile("kimi", PROFILES_DIR)

    # 17. 定稿档案的 capability_status 与 M3 已验收的裁定一致
    def test_17_shipped_capability_status(self):
        profile = self._profile()
        self.assertEqual(
            profile["capability_status"],
            {
                "prompt": "contract_tested",
                "forms": "contract_tested",
                "usage": "contract_tested",
                "readonly": "unverified",
                "edit": "unverified",
                "plan": "unverified",
                "resume": "unverified",
            },
        )
        self.assertFalse(profile["native_readonly"])

    # 18. 每个非 unverified 的能力取值都能指到真实存在的证据文件
    def test_18_every_supported_capability_points_to_evidence(self):
        profile = self._profile()
        evidence = profile.get("capability_evidence")
        self.assertIsInstance(evidence, dict)
        for capability, status in profile["capability_status"].items():
            paths = evidence.get(capability)
            self.assertIsInstance(paths, list, capability)
            if status == "unverified":
                continue
            self.assertTrue(paths, "能力 %s 是 %s，却没有证据文件" % (capability, status))
            for rel in paths:
                self.assertTrue(
                    os.path.isfile(os.path.join(ROOT, rel)),
                    "能力 %s 的证据文件不存在：%s" % (capability, rel),
                )

    # 19. 补偿档的取值也要能指到证据文件
    def test_19_compensation_points_to_evidence(self):
        profile = self._profile()
        compensation = profile.get("readonly_compensation")
        self.assertIsInstance(compensation, dict)
        self.assertIn("supported", compensation)
        self.assertIn("status", compensation)
        for rel in compensation.get("evidence") or []:
            self.assertTrue(
                os.path.isfile(os.path.join(ROOT, rel)),
                "补偿档的证据文件不存在：%s" % rel,
            )
        # 没实测就写 unverified，不许先写支持
        if compensation.get("status") != "contract_tested":
            self.assertFalse(compensation.get("supported"))

    # 20. 补偿档的取值形状能被体检认出来
    def test_20_shipped_compensation_shape_is_understood(self):
        profile = self._profile()
        ok, note = _readonly_compensation(profile)
        self.assertIsInstance(ok, bool)
        self.assertTrue(note)


if __name__ == "__main__":
    unittest.main(verbosity=2)
