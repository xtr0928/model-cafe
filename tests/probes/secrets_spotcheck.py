#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""core.secrets 独立抽查：来源顺序、文件解析、MiniMax Code 窄解析、不打印值。"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(os.environ.get("CAFE_SEC_SPOT_ROOT") or Path(__file__).resolve().parent.parent.parent)
if str(ROOT / "platform") not in sys.path:
    sys.path.insert(0, str(ROOT / "platform"))

problems, count = [], 0


def check(name, cond, detail=""):
    global count
    count += 1
    if cond:
        print("  通过  %s" % name)
    else:
        print("  不过  %s  %s" % (name, detail))
        problems.append("%s %s" % (name, detail))


YAML = """
custom_provider:
  deepseek:
    name: DeepSeek
    options:
      baseURL: https://api.deepseek.com
      apiKey: sk-fake-value-for-test-000000
  decoy:
    options:
      apiKey: sk-wrong-path
"""


def main():
    from core import secrets
    tmp = Path(tempfile.mkdtemp(prefix="cafe-sec-spot-"))
    try:
        sf = tmp / "secrets.env"
        cfg = tmp / "config.yaml"
        cfg.write_text(YAML, encoding="utf-8")

        check("A01 导出函数齐全",
              all(callable(getattr(secrets, n, None)) for n in
                  ("resolve_secret", "get_secret", "apply_secrets_to_env", "key_source_label")))

        value, source = secrets.resolve_secret(
            "DEEPSEEK_API_KEY", environ={"DEEPSEEK_API_KEY": "env-v"},
            secrets_file=str(sf), minimax_config=str(cfg))
        check("A02 环境变量优先", (value, source) == ("env-v", "env"), (value, source))

        sf.write_text("# c\nexport DEEPSEEK_API_KEY=\"file-v\"\n", encoding="utf-8")
        value, source = secrets.resolve_secret(
            "DEEPSEEK_API_KEY", environ={}, secrets_file=str(sf), minimax_config=str(cfg))
        check("A03 专用密钥文件第二（支持 export 与引号）",
              (value, source) == ("file-v", "secrets_file"), (value, source))

        value, source = secrets.resolve_secret(
            "DEEPSEEK_API_KEY", environ={}, secrets_file=str(tmp / "none.env"),
            minimax_config=str(cfg))
        check("A04 MiniMax Code 配置兜底且只取对应路径",
              (value, source) == ("sk-fake-value-for-test-000000", "minimax_config"),
              (value, source))

        bad_cfg = tmp / "bad.yaml"
        bad_cfg.write_text("custom_provider:\n  decoy:\n    options:\n      apiKey: sk-wrong\n",
                           encoding="utf-8")
        value, source = secrets.resolve_secret(
            "DEEPSEEK_API_KEY", environ={}, secrets_file=str(tmp / "none.env"),
            minimax_config=str(bad_cfg))
        check("A05 路径不对就不认（不抓同名的 apiKey）", (value, source) == (None, None),
              (value, source))

        check("A06 没映射的变量不会去读配置",
              secrets.resolve_secret("OTHER_KEY", environ={}, secrets_file=str(tmp / "none.env"),
                                     minimax_config=str(cfg)) == (None, None))

        before = dict(os.environ)
        env, sources = secrets.apply_secrets_to_env(
            ["DEEPSEEK_API_KEY"], environ={}, secrets_file=str(tmp / "none.env"),
            minimax_config=str(cfg))
        check("A07 apply 只动副本并标注来源",
              env.get("DEEPSEEK_API_KEY") == "sk-fake-value-for-test-000000"
              and sources.get("DEEPSEEK_API_KEY") == "minimax_config"
              and os.environ == before, sources)

        env2, sources2 = secrets.apply_secrets_to_env(
            ["DEEPSEEK_API_KEY"], environ={"DEEPSEEK_API_KEY": "keep"},
            secrets_file=str(tmp / "none.env"), minimax_config=str(cfg))
        check("A08 已有环境变量不覆盖", env2["DEEPSEEK_API_KEY"] == "keep"
              and sources2["DEEPSEEK_API_KEY"] == "env")

        labels = [secrets.key_source_label(s) for s in
                  ("env", "secrets_file", "minimax_config", None)]
        check("A09 来源标签不含密钥值",
              all("sk-" not in x and "fake" not in x for x in labels), labels)

        real_cfg = Path.home() / ".minimax" / "config.yaml"
        if real_cfg.is_file():
            value, source = secrets.resolve_secret(
                "DEEPSEEK_API_KEY", environ={}, secrets_file=str(tmp / "none.env"))
            check("A10 本机真实 MiniMax Code 配置可解析出非空密钥（不打印值）",
                  bool(value) and source in ("minimax_config", "secrets_file", "env"),
                  source)
        dsh_src = (ROOT / "platform" / "host" / "dsh.py").read_text(encoding="utf-8")
        check("A11 DshSession 自己仍然要求环境变量（未设就明确报错，不偷偷读盘）",
              "self.env.get(API_KEY_ENV)" in dsh_src and "core.secrets" not in dsh_src)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("")
    print("独立抽查 %d 项" % count)
    if problems:
        print("不过 %d 项：" % len(problems))
        for p in problems:
            print("  - %s" % p)
        return 1
    print("独立抽查全过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
