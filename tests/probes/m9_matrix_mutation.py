#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T4 独立抽查的变异测试。"""
from __future__ import annotations
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m9_matrix_spotcheck.py"

MUTATIONS = [
    ("T01 qoder edit 改成 contract_tested 但无证据", "platform/profiles/qoder.json",
     '"edit": "unverified"', '"edit": "contract_tested"'),
    ("T02 zcode 证据塞一个不存在的路径", "platform/profiles/zcode.json",
     '"prompt": [\n      "tests/probes/logs/m9/zcode-round.json",',
     '"prompt": [\n      "tests/probes/logs/m9/does-not-exist.json",'),
    ("T03 矩阵格子写成第四种取值", "reference/notes/M9-能力矩阵.md",
     "| 原生只读 | 未验证 |", "| 原生只读 | 基本可用 |"),
    ("T04 矩阵实测通过的证据路径不存在", "reference/notes/M9-能力矩阵.md",
     "实测通过（tests/probes/logs/qoder/submitted-review.json）",
     "实测通过（tests/probes/logs/m9/nope.json）"),
    ("T05 把 claude 注册进 dialects", "platform/host/dialects/__init__.py",
     '    if key == "zcode":\n        from .zcode import ZCodeDialect\n\n        return ZCodeDialect()',
     '    if key == "zcode":\n        from .zcode import ZCodeDialect\n\n        return ZCodeDialect()\n    if key == "claude":\n        from .claude import ClaudeDialect\n\n        return ClaudeDialect()'),
    ("T06 dsh 档案 resume 改成 true", "platform/profiles/dsh.json",
     '"resume": false,', '"resume": true,'),
]

def main():
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m9mmut-")
        try:
            dest = Path(tmp)
            shutil.copytree(ROOT / "platform", dest / "platform",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            (dest / "reference" / "notes").mkdir(parents=True)
            shutil.copyfile(ROOT / "reference/notes/M9-能力矩阵.md",
                            dest / "reference/notes/M9-能力矩阵.md")
            # 证据文件要通过（ROOT/p）能找到：把真实的 tests 链接过去，
            # 否则副本里所有证据路径都不存在，基线自己就不过，变异结论无效。
            os.symlink(str(ROOT / "tests"), str(dest / "tests"))
            path = dest / rel
            text = path.read_text(encoding="utf-8")
            if text.count(old) != 1:
                invalid.append("%s（原文 %d 次）" % (name, text.count(old)))
                print("变异无效  %s  原文出现 %d 次" % (name, text.count(old)))
                continue
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            env = dict(os.environ); env["M9M_SPOT_ROOT"] = str(dest); env["PYTHONDONTWRITEBYTECODE"] = "1"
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
