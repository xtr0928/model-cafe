#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T4 能力档案与能力矩阵的测试。

运行：python3 tests/test_m9_matrix.py
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

from host.dialects import AcpDialect, get_dialect  # noqa: E402
from runner import preflight as preflight_mod  # noqa: E402

PROFILES = PLATFORM_DIR / "profiles"
HARNESSES = ("zcode", "qoder", "mcode", "dsh")
MATRIX = ROOT / "reference" / "notes" / "M9-能力矩阵.md"
VALUES = ("实测通过", "实测不通过", "未验证")
PATH_RE = re.compile(r"(tests/probes/logs/[A-Za-z0-9_./\-]+)")
SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")


class ProfileCase(unittest.TestCase):
    def test_four_profiles_load(self):
        for name in HARNESSES:
            profile = preflight_mod.load_profile(name, str(PROFILES))
            self.assertEqual(profile.get("name"), name, name)
            self.assertIn("capability_status", profile)

    def test_no_contract_tested_without_existing_evidence(self):
        for name in HARNESSES:
            doc = json.loads((PROFILES / ("%s.json" % name)).read_text(encoding="utf-8"))
            status = doc.get("capability_status") or {}
            evidence = doc.get("capability_evidence") or {}
            for cap, value in status.items():
                if value == "contract_tested":
                    paths = evidence.get(cap) or []
                    self.assertTrue(paths, "%s.%s 写成通过却没有证据" % (name, cap))
                    for p in paths:
                        self.assertTrue((ROOT / p).is_file(),
                                        "%s.%s 的证据文件不存在：%s" % (name, cap, p))

    def test_all_evidence_paths_exist(self):
        for name in HARNESSES:
            doc = json.loads((PROFILES / ("%s.json" % name)).read_text(encoding="utf-8"))
            for cap, paths in (doc.get("capability_evidence") or {}).items():
                for p in paths:
                    self.assertTrue((ROOT / p).is_file(), "%s.%s -> %s" % (name, cap, p))

    def test_no_secret_values(self):
        for name in HARNESSES:
            text = (PROFILES / ("%s.json" % name)).read_text(encoding="utf-8")
            self.assertIsNone(SECRET_RE.search(text), name)
            doc = json.loads(text)
            self.assertNotIn("api_key", doc)
            for prov in doc.get("providers") or []:
                env = prov.get("api_key_env")
                if env is not None:
                    self.assertRegex(str(env), r"^[A-Z][A-Z0-9_]*$")

    def test_dsh_profile_says_one_shot(self):
        text = (PROFILES / "dsh.json").read_text(encoding="utf-8")
        self.assertIn("一次性阶段", text)
        self.assertIn("resume", text)
        doc = json.loads(text)
        self.assertIs(doc.get("resume"), False)


@unittest.skipUnless(
    MATRIX.is_file(),
    "需要本地 reference/notes/M9-能力矩阵.md（该目录不进公开仓库）",
)
class MatrixCase(unittest.TestCase):
    def parse(self):
        lines = [l for l in MATRIX.read_text(encoding="utf-8").splitlines() if l.strip().startswith("|")]
        header = [c.strip() for c in lines[0].strip("|").split("|")]
        rows = []
        for line in lines[2:]:
            cells = [c.strip() for c in line.strip("|").split("|")]
            rows.append(cells)
        return header, rows

    def test_every_cell_has_only_three_values(self):
        header, rows = self.parse()
        self.assertGreaterEqual(len(header), 2)
        for cells in rows:
            self.assertEqual(len(cells), len(header), cells)
            for value in cells[1:]:
                self.assertTrue(any(value.startswith(v) for v in VALUES),
                                "矩阵格子的取值不在三种之内：%r" % value)

    def test_tested_cells_point_to_existing_evidence(self):
        header, rows = self.parse()
        for cells in rows:
            for value in cells[1:]:
                for p in PATH_RE.findall(value):
                    self.assertTrue((ROOT / p).is_file(), "%s 证据不存在" % p)
                if value.startswith("实测通过") or value.startswith("实测不通过"):
                    self.assertTrue(PATH_RE.search(value), "实测结论没有证据路径：%r" % value)

    def test_claude_and_codex_rows_say_unsupported(self):
        header, rows = self.parse()
        cols = [i for i, h in enumerate(header) if h in ("Claude Code", "Codex")]
        self.assertEqual(len(cols), 2)
        for cells in rows:
            for i in cols:
                self.assertIn("未实测", cells[i])
                self.assertIn("不支持", cells[i])


class UnverifiedIsNotUsableCase(unittest.TestCase):
    def test_unverified_capability_blocks_or_downgrades_not_silent(self):
        # qoder 的 edit 仍是未验证（2026-12-14 真实一轮只验了 prompt）→ 需要 edit 的角色绑到 qoder 不能静默通过
        flow = SimpleNamespace(roles={"writer": {"needs": ["edit"]}}, nodes=[], requires={})
        binding = SimpleNamespace(roles={"writer": SimpleNamespace(
            harness="qoder", provider=None, model=None)})
        report = preflight_mod.evaluate(flow, binding, profiles_dir=str(PROFILES))
        self.assertFalse(report.ok, "未验证的 prompt 竟然被静默放行")
        self.assertTrue(report.blocked or report.downgrades)


class SkeletonCase(unittest.TestCase):
    def test_claude_codex_import_and_are_empty(self):
        import host.dialects.claude as claude
        import host.dialects.codex as codex
        self.assertTrue(issubclass(claude.ClaudeDialect, AcpDialect))
        self.assertTrue(issubclass(codex.CodexDialect, AcpDialect))
        with self.assertRaises(NotImplementedError):
            claude.ClaudeDialect().initialize_params()
        with self.assertRaises(NotImplementedError):
            codex.CodexDialect().prompt_params("s", "x")

    def test_not_registered(self):
        with self.assertRaises(KeyError):
            get_dialect("claude")
        with self.assertRaises(KeyError):
            get_dialect("codex")


class RegressionCase(unittest.TestCase):
    def test_kimi_preflight_still_passes(self):
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        for script in ("tests/test_m3_preflight.py", "tests/probes/preflight_tier_spotcheck.py"):
            proc = subprocess.run([sys.executable, str(ROOT / script)],
                                  capture_output=True, text=True, env=env, timeout=180)
            self.assertEqual(proc.returncode, 0, script + "\n" + proc.stdout[-500:] + proc.stderr[-500:])


if __name__ == "__main__":
    unittest.main(verbosity=1)
