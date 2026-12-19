#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8-T2 导入体检报告与绑定 diff 的测试。

运行：python3 tests/test_m8_import.py
只用标准库，夹具落在临时目录。
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

from core.errors import PlatformError  # noqa: E402
from share.binding_diff import diff_binding  # noqa: E402
from share.export import export_package  # noqa: E402
from share.import_report import build_report, render_text  # noqa: E402

SRC_PKG = ROOT / "examples" / "flow-packages" / "plan-review-fix"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class ImportReportBase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="m8-import-"))
        self.pkg = self.tmp / "pkg"
        export_package(SRC_PKG, self.pkg, git=False)
        self.profiles = self.tmp / "profiles"
        shutil.copytree(PLATFORM_DIR / "profiles", self.profiles)
        # 这些用例模拟「本机只有 kimi 一台」的机器状态；把别的 harness 档案去掉，
        # 否则「缺 forms 被拒」等断言会被别的 harness 满足而测不准。
        for other in self.profiles.glob("*.json"):
            if other.name != "kimi.json":
                other.unlink()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def edit_profile(self, harness, mutate):
        path = self.profiles / ("%s.json" % harness)
        doc = json.loads(path.read_text(encoding="utf-8"))
        mutate(doc)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_provider(self, harness, provider, *, gates_ok=True):
        base = self.profiles / "providers" / harness
        base.mkdir(parents=True, exist_ok=True)
        doc = {
            "schema": 2,
            "harness": harness,
            "provider": provider,
            "model": "kimi-code/k3.1-pro",
            "models": ["kimi-code/k3.1-pro"],
            "verified": {
                "tool_calls": True,
                "streaming": True,
                "context_params": bool(gates_ok),
                "min_e2e": True,
            },
        }
        (base / ("%s.json" % provider)).write_text(
            json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def roles_by_name(self, report):
        return {entry["role"]: entry for entry in report["roles"]}


class ReportShapeTest(ImportReportBase):
    def test_local_satisfied_pass_or_compensated(self):
        report = build_report(self.pkg, profiles_dir=self.profiles)
        self.assertIn("validation", report)
        self.assertTrue(report["validation"]["ok"])
        self.assertEqual({e["role"] for e in report["roles"]},
                         {"writer", "reviewer", "fixer", "verifier"})
        for entry in report["roles"]:
            self.assertIn(entry["status"], ("pass", "compensated"))
            if entry["status"] == "compensated":
                self.assertTrue(entry.get("compensation"))

    def test_report_has_six_blocks(self):
        report = build_report(self.pkg, profiles_dir=self.profiles)
        for key in ("validation", "roles", "providers", "recommendations",
                    "binding_diff", "notes"):
            self.assertIn(key, report)

    def test_notes_and_text_render(self):
        report = build_report(self.pkg, profiles_dir=self.profiles,
                              binding_path=str(self.tmp / "missing.toml"))
        self.assertIsNone(report["binding_diff"].get("diff"))
        self.assertTrue(any("binding" in note for note in report["notes"]))
        text = render_text(report)
        self.assertIn("导入体检报告", text)
        self.assertNotIn("sk-", text)


class RejectRulesTest(ImportReportBase):
    def test_missing_forms_capability_is_rejected(self):
        self.edit_profile("kimi", lambda d: d.setdefault("capability_status", {}).update(
            {"forms": "unverified"}))
        report = build_report(self.pkg, profiles_dir=self.profiles)
        entry = self.roles_by_name(report)["writer"]
        self.assertEqual(entry["status"], "rejected")
        self.assertIn("forms", entry["detail"])

    def test_min_version_too_high_is_rejected_with_upgrade_hint(self):
        self.edit_profile("kimi", lambda d: d.update({"min_version": "99.0.0"}))
        report = build_report(self.pkg, profiles_dir=self.profiles)
        entry = self.roles_by_name(report)["writer"]
        self.assertEqual(entry["status"], "rejected")
        self.assertTrue("升级" in entry["detail"] or "版本" in entry["detail"], entry["detail"])

    def test_requires_resume_unsatisfied_is_rejected_or_one_time(self):
        self.edit_profile("kimi", lambda d: d.update({"resume": False}))
        flow_path = self.pkg / "flow.json"
        doc = json.loads(flow_path.read_text(encoding="utf-8"))
        doc["requires"] = {"resume": True}
        flow_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        import flowpkg
        flowpkg.write_manifest(str(self.pkg))
        report = build_report(self.pkg, profiles_dir=self.profiles)
        entry = self.roles_by_name(report)["writer"]
        self.assertEqual(entry["status"], "rejected")
        self.assertIn("resume", entry["detail"].lower())

    def test_no_profiles_rejects_everything_honestly(self):
        empty = self.tmp / "empty-profiles"
        empty.mkdir()
        report = build_report(self.pkg, profiles_dir=empty)
        for entry in report["roles"]:
            self.assertEqual(entry["status"], "rejected")
            self.assertTrue(entry["detail"])
        self.assertFalse(report["ok"])


class RecommendationTest(ImportReportBase):
    def test_recommendations_only_from_passed_providers(self):
        self.add_provider("kimi", "moonshot", gates_ok=True)
        self.add_provider("kimi", "partial", gates_ok=False)
        report = build_report(self.pkg, profiles_dir=self.profiles)
        recs = report["recommendations"]["by_role"]
        self.assertTrue(recs)
        for role, rec in recs.items():
            self.assertIsNotNone(rec, role)
            self.assertEqual(rec["provider"], "moonshot")
        # 缺闸的 provider 必须出现在 providers 列表里、但绝不出现在推荐里
        names = {item["provider"]: item["gates_ok"] for item in report["providers"]}
        self.assertTrue(names.get("partial") is False)
        self.assertFalse(any((r or {}).get("provider") == "partial" for r in recs.values()))

    def test_no_passed_provider_says_so(self):
        report = build_report(self.pkg, profiles_dir=self.profiles)
        self.assertEqual(report["recommendations"]["note"], "本机没有可用 provider")
        for role, rec in report["recommendations"]["by_role"].items():
            self.assertIsNone(rec)
        for entry in report["roles"]:
            self.assertIsNone(entry["recommended"])
            self.assertEqual(entry["recommend_reason"], "本机没有可用 provider")


class BindingDiffTest(ImportReportBase):
    def test_diff_does_not_write_binding(self):
        self.add_provider("kimi", "moonshot", gates_ok=True)
        binding = self.tmp / "platform.toml"
        binding.write_text(
            'schema = 1\n\n[defaults]\ntimeout_s = 900\n\n[bind.writer]\n'
            'harness = "kimi"\nprovider = "old"\nmodel = "old-model"\n',
            encoding="utf-8",
        )
        before = sha256(binding)
        before_mtime = binding.stat().st_mtime_ns
        report = build_report(self.pkg, profiles_dir=self.profiles,
                              binding_path=str(binding))
        self.assertEqual(sha256(binding), before)
        self.assertEqual(binding.stat().st_mtime_ns, before_mtime)
        self.assertTrue(report["binding_diff"].get("diff"))
        self.assertIn("writer", report["binding_diff"]["changed_roles"])

    def test_binding_missing_returns_none_with_reason(self):
        result = diff_binding(str(self.tmp / "nope.toml"), {"writer": {"harness": "kimi"}})
        self.assertIsNone(result["diff"])
        self.assertIn("没有绑定文件", result["reason"])

    def test_bad_new_text_raises(self):
        binding = self.tmp / "platform.toml"
        binding.write_text("not toml at all", encoding="utf-8")
        with self.assertRaises(PlatformError):
            diff_binding(str(binding), {"writer": {"harness": "kimi"}})


class SingleFileTest(ImportReportBase):
    def test_single_file_import_reads_roles_and_notes_unknown_fields(self):
        single = self.tmp / "flow.platform.toml"
        single.write_text(
            'format = "cafe.platform"\n'
            'mystery_field = "读不动的东西"\n'
            '[roles.writer]\nneeds = ["prompt", "forms"]\n'
            '[roles.reviewer]\nneeds = ["prompt"]\n',
            encoding="utf-8",
        )
        report = build_report(single, profiles_dir=self.profiles)
        self.assertEqual(report["source"], "flow.platform.toml")
        self.assertEqual({e["role"] for e in report["roles"]}, {"writer", "reviewer"})
        joined = " ".join(report["notes"])
        self.assertIn("mystery_field", joined)
        for entry in report["roles"]:
            self.assertIn(entry["status"], ("pass", "compensated", "rejected"))


class CliTest(ImportReportBase):
    def test_cli_exit_nonzero_on_rejected_still_prints_report(self):
        self.edit_profile("kimi", lambda d: d.setdefault("capability_status", {}).update(
            {"forms": "unverified"}))
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        proc = subprocess.run(
            [sys.executable, str(PLATFORM_DIR / "cli.py"), "import", str(self.pkg),
             "--json", "--profiles", str(self.profiles)],
            capture_output=True, text=True, env=env, timeout=180,
        )
        self.assertNotEqual(proc.returncode, 0, proc.stderr[-300:])
        report = json.loads(proc.stdout)
        self.assertTrue(any(e["status"] == "rejected" for e in report["roles"]))


if __name__ == "__main__":
    unittest.main(verbosity=1)
