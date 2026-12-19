#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T4 独立抽查的变异测试（只改 platform/ 临时副本）。"""
from __future__ import annotations
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m7_usage_spotcheck.py"

MUTATIONS = [
    ("U01 分组不看 model（粗口径）", "providers/usage.py",
     "        identity = (info[\"harness\"] or UNKNOWN, info[\"provider\"] or UNKNOWN, model)",
     "        identity = (info[\"harness\"] or UNKNOWN, info[\"provider\"] or UNKNOWN, UNKNOWN)"),
    ("U02 没用量写 0 而不是 unknown", "providers/usage.py",
     '        if not present:\n            group["usage"] = UNKNOWN',
     '        if not present:\n            group["usage"] = 0'),
    ("U03 部分有用量也当全部累加（不标 partial）", "providers/usage.py",
     "        elif len(present) < len(usages):\n            group[\"usage\"] = UNKNOWN\n            group[\"usage_partial\"] = True",
     "        elif False:\n            group[\"usage\"] = UNKNOWN\n            group[\"usage_partial\"] = True"),
    ("U04 model 优先取声明值而不是 applied", "providers/usage.py",
     "        model = info[\"applied\"] or info[\"declared\"] or UNKNOWN",
     "        model = info[\"declared\"] or info[\"applied\"] or UNKNOWN"),
    ("U05 不一致不计数", "providers/usage.py",
     '        if info["declared"] and info["applied"] and info["declared"] != info["applied"]:\n            group["model_declared_mismatch"] += 1',
     "        if False:\n            group[\"model_declared_mismatch\"] += 1"),
    ("U06 失败也计入 succeeded", "providers/usage.py",
     '        if info["outcome"] == "succeeded":\n            group["succeeded"] += 1\n        else:\n            group["failed"] += 1',
     '        group["succeeded"] += 1'),
]

def main():
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m7umut-")
        try:
            dest = Path(tmp) / "platform"
            shutil.copytree(ROOT / "platform", dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            path = dest / rel
            text = path.read_text(encoding="utf-8")
            if text.count(old) != 1:
                invalid.append("%s（原文 %d 次）" % (name, text.count(old)))
                print("变异无效  %s  原文出现 %d 次" % (name, text.count(old)))
                continue
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            env = dict(os.environ); env["M7U_SPOT_PLATFORM"] = str(dest); env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run([sys.executable, str(SPOT)], capture_output=True, text=True, env=env, timeout=300)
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
    if invalid: print("变异无效：%s" % "；".join(invalid))
    if missed: print("漏网：%s" % "；".join(missed)); return 1
    return 0 if not invalid else 1

if __name__ == "__main__":
    sys.exit(main())
