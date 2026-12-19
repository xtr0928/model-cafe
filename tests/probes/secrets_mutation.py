#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""core.secrets 独立抽查的变异测试（只改 platform/ 临时副本）。"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "secrets_spotcheck.py"

MUTATIONS = [
    ("S01 环境变量优先被去掉", "core/secrets.py",
     "    if isinstance(raw_env, str) and raw_env.strip():\n        return raw_env.strip(), \"env\"",
     "    if False:\n        return raw_env.strip(), \"env\""),
    ("S02 secrets 文件不处理引号", "core/secrets.py",
     "def _unquote(raw):\n    text = str(raw or \"\").strip()\n    if len(text) >= 2 and text[0] == text[-1] and text[0] in (\"'\", '\"'):\n        return text[1:-1]\n    return text",
     "def _unquote(raw):\n    return str(raw or \"\").strip()"),
    ("S03 窄解析只看最后一个键（会认错路径）", "core/secrets.py",
     "        if path == wanted:\n            scalar = _unquote(value)",
     "        if path[-1] == wanted[-1]:\n            scalar = _unquote(value)"),
    ("S04 MiniMax Code 配置兜底被关掉", "core/secrets.py",
     "    wanted = MINIMAX_KEY_PATHS.get(name)\n    if not wanted:\n        return None",
     "    wanted = None\n    if not wanted:\n        return None"),
]


def main():
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="cafe-sec-mut-")
        try:
            dest = Path(tmp)
            shutil.copytree(ROOT / "platform", dest / "platform",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            path = dest / "platform" / rel
            text = path.read_text(encoding="utf-8")
            if text.count(old) != 1:
                invalid.append("%s（原文 %d 次）" % (name, text.count(old)))
                print("变异无效  %s  原文出现 %d 次" % (name, text.count(old)))
                continue
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            env = dict(os.environ)
            env["CAFE_SEC_SPOT_ROOT"] = str(dest)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run([sys.executable, str(SPOT)], capture_output=True,
                                  text=True, env=env, timeout=120)
            misses = [l for l in proc.stdout.splitlines() if l.strip().startswith("不过")]
            if proc.returncode != 0 and misses:
                print("抓住  %s  (不过 %d 行)" % (name, len(misses)))
                print("        %s" % misses[0].strip()[:120])
            else:
                print("漏网  %s  (退出码 %d)" % (name, proc.returncode))
                print((proc.stdout or proc.stderr)[-400:])
                missed.append(name)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    print("")
    print("变异测试 %d/%d 抓住" % (len(MUTATIONS) - len(missed) - len(invalid), len(MUTATIONS)))
    if invalid:
        print("变异无效：%s" % "；".join(invalid))
    if missed:
        print("漏网：%s" % "；".join(missed))
        return 1
    return 0 if not invalid else 1


if __name__ == "__main__":
    sys.exit(main())
