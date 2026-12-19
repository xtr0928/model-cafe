#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8-T1 独立抽查的变异测试（每项都改变真实行为）。"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m8_export_spotcheck.py"

MUTATIONS = [
    (
        "P01 导出的 id 直接用源包 id（不跟目录名对齐）",
        "share/export.py",
        "    exported_id = out.name",
        "    exported_id = source_id",
    ),
    (
        "P02 导出的清单不重算（沿用源包旧清单）",
        "share/export.py",
        "        manifest = flowpkg.write_manifest(str(out))",
        "        manifest = flowpkg.load_json(os.path.join(str(src), flowpkg.MANIFEST_NAME))",
    ),
    (
        "P03 非空输出目录照覆盖",
        "share/export.py",
        "        if any(out.iterdir()):",
        "        if False:",
    ),
    (
        "P04 meta 不记来源 workflow id",
        "share/export.py",
        '            "source_workflow_id": source_id,',
        '            "source_workflow_id": None,',
    ),
    (
        "P05 前置校验的 ERROR 判定被绕过",
        "share/export.py",
        '    errors = [f for f in findings if f.level == "ERROR"]',
        "    errors = []",
    ),
]


def main():
    if not SPOT.is_file():
        print("抽查脚本不存在：%s" % SPOT)
        return 2
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m8mut-")
        try:
            dest = Path(tmp) / "platform"
            shutil.copytree(ROOT / "platform", dest,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            path = dest / rel
            text = path.read_text(encoding="utf-8")
            if text.count(old) != 1:
                invalid.append("%s（原文 %d 次）" % (name, text.count(old)))
                print("变异无效  %s  原文出现 %d 次" % (name, text.count(old)))
                continue
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            env = dict(os.environ)
            env["M8_SPOT_PLATFORM"] = str(dest)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run([sys.executable, str(SPOT)],
                                  capture_output=True, text=True, env=env, timeout=300)
            misses = [l for l in proc.stdout.splitlines() if l.strip().startswith("不过")]
            if proc.returncode != 0 and misses:
                print("抓住  %s  (不过 %d 行)" % (name, len(misses)))
                print("        %s" % misses[0].strip()[:130])
            else:
                print("漏网  %s  (退出码 %d)" % (name, proc.returncode))
                print((proc.stdout or proc.stderr)[-500:])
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
