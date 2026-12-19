#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本机绑定与体检验收测试（契约第 6、7 节；任务书 T2 验收 8 项）。

读写都在 tempfile 建的临时目录里做；唯一读工作区的地方是
platform/profiles/kimi.json（契约第 7 节定稿的能力档案）。

运行：python3 tests/test_m3_preflight.py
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
from runner.binding import Binding, RoleBinding, load_binding, resolve_role  # noqa: E402
from runner.preflight import (  # noqa: E402
    Check,
    PreflightReport,
    load_profile,
    preflight,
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


class BindingTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.toml_path = self.tmp / "platform.toml"
        self.toml_path.write_text(PLATFORM_TOML, encoding="utf-8")

    # 1. 能读契约第 6 节那种 platform.toml
    def test_01_load_binding_reads_contract_shape(self):
        binding = load_binding(self.toml_path)

        self.assertIsInstance(binding, Binding)
        self.assertEqual(binding.defaults["timeout_s"], 900)
        self.assertEqual(binding.defaults["max_steps"], 60)
        self.assertEqual(binding.defaults["worktree_root"], "~/.platform/worktrees")
        self.assertEqual(sorted(binding.roles), ["writer"])
        self.assertEqual(binding.env, {"kimi": {"KIMI_DATA_DIR": "~/.platform/accounts/kimi"}})
        self.assertEqual(binding.source_path, str(self.toml_path.resolve()))

        role = binding.roles["writer"]
        self.assertIsInstance(role, RoleBinding)
        self.assertEqual(role.role, "writer")
        self.assertEqual(role.harness, "kimi")
        self.assertEqual(role.provider, "moonshot")
        self.assertEqual(role.model, "kimi-k2")

    # 2. 文件不存在抛 PlatformError（PRECONDITION_FAILED）
    def test_02_load_binding_missing_file_raises(self):
        missing = self.tmp / "no-such-file.toml"
        with self.assertRaises(PlatformError) as ctx:
            load_binding(missing)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertEqual(ctx.exception.category.value, "precondition_failed")

    # 3. 缺角色抛 PlatformError（PRECONDITION_FAILED）
    def test_03_load_binding_without_role_raises(self):
        empty = self.tmp / "empty.toml"
        empty.write_text("schema = 1\n\n[defaults]\ntimeout_s = 900\n", encoding="utf-8")
        with self.assertRaises(PlatformError) as ctx:
            load_binding(empty)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    # 4. resolve_role 返回正确的 RoleBinding；未知角色抛错
    def test_04_resolve_role(self):
        binding = load_binding(self.toml_path)
        role = resolve_role(binding, "writer")
        self.assertIsInstance(role, RoleBinding)
        self.assertEqual(role, binding.roles["writer"])
        self.assertEqual(role.harness, "kimi")

        with self.assertRaises(PlatformError) as ctx:
            resolve_role(binding, "nobody")
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    # 5. platform.toml 里只写环境变量名；写进密钥值要被拒
    def test_05_secret_value_in_env_is_refused(self):
        bad = self.tmp / "bad.toml"
        bad.write_text(
            'schema = 1\n\n[bind.writer]\nharness = "kimi"\n\n[env.kimi]\n'
            'KIMI_TOKEN = "sk-abcdef0123456789"\n',
            encoding="utf-8",
        )
        with self.assertRaises(PlatformError) as ctx:
            load_binding(bad)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertNotIn("sk-abcdef0123456789", ctx.exception.message)


class PreflightTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.toml_path = self.tmp / "platform.toml"
        self.toml_path.write_text(PLATFORM_TOML, encoding="utf-8")
        self.binding = load_binding(self.toml_path)

    def _flow(self, needs):
        return FakeFlow({"writer": tuple(needs)})

    def _profiles_without_compensation(self):
        """临时 profiles 目录：把 kimi 档案的补偿档改回「不支持」。

        用来钉住规则本身：补偿档不支持时 readonly 必须仍然被拦。
        """
        profiles = self.tmp / "profiles"
        profiles.mkdir()
        data = json.loads((Path(PROFILES_DIR) / "kimi.json").read_text(encoding="utf-8"))
        data["readonly_compensation"]["supported"] = False
        data["readonly_compensation"]["status"] = "unverified"
        (profiles / "kimi.json").write_text(
            json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return str(profiles)

    # 6. needs 只有 prompt 与 forms，绑定 kimi 时 ok
    def test_06_prompt_and_forms_ok(self):
        report = preflight(
            self._flow(["prompt", "forms"]),
            self.binding,
            profiles_dir=PROFILES_DIR,
        )
        self.assertIsInstance(report, PreflightReport)
        self.assertTrue(report.ok)
        self.assertEqual(report.blocked, ())
        self.assertEqual(report.downgrades, ())

    # 7. needs 里有 readonly：补偿档不支持时仍然 blocked（规则没被放宽）
    def test_07_readonly_blocked_when_compensation_unsupported(self):
        with self.assertRaises(PlatformError) as ctx:
            preflight(
                self._flow(["prompt", "readonly"]),
                self.binding,
                profiles_dir=self._profiles_without_compensation(),
            )
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertIn("readonly", ctx.exception.details["blocked"])

    # 7b. 出厂档案的补偿档已在真实 Kimi 上实测（M4 自验第 2、3 步）：
    #     readonly 走补偿档放行，但必须留痕，并写明不是安全边界
    def test_07b_readonly_allowed_via_compensation(self):
        report = preflight(
            self._flow(["prompt", "readonly"]),
            self.binding,
            profiles_dir=PROFILES_DIR,
        )
        self.assertTrue(report.ok)
        self.assertEqual(report.blocked, ())
        self.assertIn("readonly", report.downgrades)

        warnings = [c for c in report.checks if c.level == "warning"]
        self.assertTrue(warnings, report.checks)
        detail = " ".join(c.detail for c in warnings)
        self.assertIn("补偿档", detail)
        self.assertIn("audit-readonly", detail)
        self.assertIn("不是安全边界", detail)

    # 8. 显式 allow_unverified 才放行，且降级项要留痕
    def test_08_readonly_allowed_with_allow_unverified(self):
        report = preflight(
            self._flow(["prompt", "readonly"]),
            self.binding,
            profiles_dir=PROFILES_DIR,
            allow_unverified=True,
        )
        self.assertTrue(report.ok)
        self.assertIn("readonly", report.downgrades)
        self.assertEqual(report.blocked, ())

        warnings = [c for c in report.checks if c.level == "warning"]
        self.assertTrue(warnings, report.checks)
        detail = " ".join(c.detail for c in warnings)
        self.assertIn("补偿档", detail)
        self.assertIn("不是安全边界", detail)

    # 9. needs 里有 edit 或 plan：blocked
    def test_09_edit_and_plan_blocked(self):
        for need in ("edit", "plan"):
            with self.subTest(need=need):
                with self.assertRaises(PlatformError) as ctx:
                    preflight(
                        self._flow([need]),
                        self.binding,
                        profiles_dir=PROFILES_DIR,
                    )
                self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
                self.assertIn(need, ctx.exception.details["blocked"])

    # 10. 绑定的 harness 没有档案文件：blocked，理由写清楚
    def test_10_missing_profile_blocked(self):
        empty_profiles = self.tmp / "profiles"
        empty_profiles.mkdir()
        with self.assertRaises(PlatformError) as ctx:
            preflight(
                self._flow(["prompt"]),
                self.binding,
                profiles_dir=str(empty_profiles),
            )
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertIn("profile:kimi", ctx.exception.details["blocked"])
        self.assertIn("kimi", ctx.exception.message)

    # 11. 档案 min_version 高于本机版本：blocked（用临时目录里的假档案）
    def test_11_min_version_too_high_blocked(self):
        profiles = self.tmp / "fake-profiles"
        profiles.mkdir()
        fake = {
            "name": "fakeharness",
            "version": "1.0.0",
            "headless": "acp",
            "command": ["fake-harness-not-installed", "acp"],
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
            "min_version": "99.0.0",
            "extensions": {},
            "providers": [],
            "probed_at": "2026-12-11T15:45:31+08:00",
            "probe_status": "contract_tested",
            "capability_status": {"prompt": "contract_tested", "forms": "contract_tested"},
        }
        (profiles / "fakeharness.json").write_text(
            json.dumps(fake, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        toml = self.tmp / "fake.toml"
        toml.write_text(
            'schema = 1\n\n[bind.writer]\nharness = "fakeharness"\n', encoding="utf-8"
        )
        binding = load_binding(toml)

        with self.assertRaises(PlatformError) as ctx:
            preflight(
                self._flow(["prompt", "forms"]),
                binding,
                profiles_dir=str(profiles),
            )
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertIn("version:fakeharness", ctx.exception.details["blocked"])

        # 降级放行也不放过版本过低：版本不满足不是能力降级
        with self.assertRaises(PlatformError) as ctx:
            preflight(
                self._flow(["prompt", "forms"]),
                binding,
                profiles_dir=str(profiles),
                allow_unverified=True,
            )
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    # 12. 工作流里的角色没在绑定里：blocked
    def test_12_role_not_bound_blocked(self):
        flow = FakeFlow({"writer": ("prompt",), "stranger": ("prompt",)})
        with self.assertRaises(PlatformError) as ctx:
            preflight(flow, self.binding, profiles_dir=PROFILES_DIR)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertIn("role:stranger", ctx.exception.details["blocked"])

    # 13. 报告里每个 Check 都有 name、ok、level、detail 四项
    def test_13_every_check_has_four_fields(self):
        report = preflight(
            self._flow(["prompt", "forms"]),
            self.binding,
            profiles_dir=PROFILES_DIR,
        )
        self.assertTrue(report.checks)
        for check in report.checks:
            self.assertIsInstance(check, Check)
            for field in ("name", "ok", "level", "detail"):
                self.assertTrue(hasattr(check, field), field)
            self.assertIsInstance(check.name, str)
            self.assertTrue(check.name)
            self.assertIsInstance(check.ok, bool)
            self.assertIn(check.level, ("error", "warning", "info"))
            self.assertIsInstance(check.detail, str)
            self.assertTrue(check.detail)

    # 14. 定稿的能力档案：只写实测过的，unverified 不许变成 contract_tested
    def test_14_kimi_profile_matches_contract(self):
        profile = load_profile("kimi", PROFILES_DIR)
        self.assertEqual(profile["name"], "kimi")
        self.assertEqual(profile["version"], "2.10.0")
        self.assertEqual(profile["min_version"], "2.10.0")
        self.assertEqual(profile["headless"], "acp")
        self.assertEqual(profile["command"], ["kimi", "acp"])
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
        self.assertFalse(profile["plan_review"])
        self.assertEqual(profile["probe_status"], "contract_tested")

    # 15. 禁止创建 platform/__init__.py（会遮蔽标准库 platform）
    def test_15_no_platform_package_init(self):
        self.assertFalse(os.path.exists(os.path.join(ROOT, "platform", "__init__.py")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
