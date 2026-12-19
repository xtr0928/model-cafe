#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""core.secrets 密钥读取测试：来源顺序、文件解析、MiniMax Code 配置窄解析、不泄露值。"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "platform") not in sys.path:
    sys.path.insert(0, str(ROOT / "platform"))

from core.secrets import (  # noqa: E402
    apply_secrets_to_env,
    get_secret,
    key_source_label,
    resolve_secret,
)

SAMPLE_YAML = """
defaultModel: deepseek/deepseek-flash
custom_provider:
  deepseek:
    name: DeepSeek
    kind: custom
    options:
      baseURL: https://api.deepseek.com
      authMode: api-key
      apiKey: "sk-test-only-not-real-0000000000000000"
    models:
      deepseek-flash:
        name: test
  other:
    options:
      apiKey: other-secret
dataContribution: false
"""


class SecretsCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cafe-secrets-"))
        self.secrets_file = self.tmp / "secrets.env"
        self.minimax = self.tmp / "config.yaml"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_01_env_wins_over_files(self):
        self.secrets_file.write_text("DEEPSEEK_API_KEY=file-value\n", encoding="utf-8")
        self.minimax.write_text(SAMPLE_YAML, encoding="utf-8")
        value, source = resolve_secret(
            "DEEPSEEK_API_KEY",
            environ={"DEEPSEEK_API_KEY": "env-value"},
            secrets_file=str(self.secrets_file),
            minimax_config=str(self.minimax))
        self.assertEqual((value, source), ("env-value", "env"))

    def test_02_secrets_file_second(self):
        self.secrets_file.write_text(
            "# comment\nexport DEEPSEEK_API_KEY='file-value'\nOTHER=1\n", encoding="utf-8")
        self.minimax.write_text(SAMPLE_YAML, encoding="utf-8")
        value, source = resolve_secret(
            "DEEPSEEK_API_KEY", environ={},
            secrets_file=str(self.secrets_file), minimax_config=str(self.minimax))
        self.assertEqual((value, source), ("file-value", "secrets_file"))

    def test_03_minimax_config_fallback(self):
        self.minimax.write_text(SAMPLE_YAML, encoding="utf-8")
        value, source = resolve_secret(
            "DEEPSEEK_API_KEY", environ={},
            secrets_file=str(self.tmp / "missing.env"), minimax_config=str(self.minimax))
        self.assertEqual(source, "minimax_config")
        self.assertTrue(value.startswith("sk-test-only"))
        self.assertNotIn("other-secret", value)

    def test_04_unquoted_value_and_trailing_spaces(self):
        self.minimax.write_text(
            "custom_provider:\n  deepseek:\n    options:\n      apiKey: sk-abc123   \n",
            encoding="utf-8")
        value, source = resolve_secret(
            "DEEPSEEK_API_KEY", environ={},
            secrets_file=str(self.tmp / "missing.env"), minimax_config=str(self.minimax))
        self.assertEqual((value, source), ("sk-abc123", "minimax_config"))

    def test_05_wrong_nesting_not_confused(self):
        # 同名 apiKey 不在目标路径下就不认
        self.minimax.write_text(
            "custom_provider:\n  other:\n    options:\n      apiKey: sk-wrong\n",
            encoding="utf-8")
        value, source = resolve_secret(
            "DEEPSEEK_API_KEY", environ={},
            secrets_file=str(self.tmp / "missing.env"), minimax_config=str(self.minimax))
        self.assertEqual((value, source), (None, None))

    def test_06_nothing_found_returns_none(self):
        value, source = resolve_secret(
            "DEEPSEEK_API_KEY", environ={},
            secrets_file=str(self.tmp / "missing.env"),
            minimax_config=str(self.tmp / "missing.yaml"))
        self.assertEqual((value, source), (None, None))
        self.assertIsNone(get_secret("NOT_MAPPED", environ={}, secrets_file=str(self.tmp / "x"),
                                     minimax_config=str(self.tmp / "y")))

    def test_07_apply_secrets_does_not_mutate_and_keeps_existing(self):
        self.minimax.write_text(SAMPLE_YAML, encoding="utf-8")
        env, sources = apply_secrets_to_env(
            ["DEEPSEEK_API_KEY", "OTHER_VAR"], environ={},
            secrets_file=str(self.tmp / "missing.env"), minimax_config=str(self.minimax))
        self.assertEqual(sources.get("DEEPSEEK_API_KEY"), "minimax_config")
        self.assertTrue(env["DEEPSEEK_API_KEY"].startswith("sk-test-only"))
        self.assertNotIn("OTHER_VAR", env)
        self.assertNotIn("DEEPSEEK_API_KEY", os.environ)  # 只动副本

    def test_08_apply_keeps_existing_env_value(self):
        env, sources = apply_secrets_to_env(
            ["DEEPSEEK_API_KEY"], environ={"DEEPSEEK_API_KEY": "already"},
            secrets_file=str(self.tmp / "missing.env"),
            minimax_config=str(self.tmp / "missing.yaml"))
        self.assertEqual(env["DEEPSEEK_API_KEY"], "already")
        self.assertEqual(sources.get("DEEPSEEK_API_KEY"), "env")

    def test_09_source_labels_have_no_secret(self):
        for source in ("env", "secrets_file", "minimax_config", None):
            label = key_source_label(source)
            self.assertNotIn("sk-", label)


if __name__ == "__main__":
    unittest.main(verbosity=1)
