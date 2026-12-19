#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8-T2 独立抽查的变异测试。只改 platform/ 的临时副本，每种变异独立进程。"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m8_import_spotcheck.py"

MUTATIONS = [
    (
        "M01 推荐不看四道闸（缺闸的也推）",
        "share/import_report.py",
        '    passed = [item for item in providers if not item.get("missing_gates") and item.get("identity")]',
        "    passed = list(providers)",
    ),
    (
        "M02 角色状态漏掉档案级错误（版本过高也算通过）",
        "share/import_report.py",
        '            if check.name.startswith("profile.%s." % harness) or check.name == "profile.%s" % harness or check.name == "role.%s" % role:\n                errors.append(check)',
        '            if False:\n                errors.append(check)',
    ),
    (
        "M03 绑定 diff 偷偷落盘",
        "share/binding_diff.py",
        "    new_text, changed_roles = rewrite_binding_text(current_text, recommended or {})",
        "    new_text, changed_roles = rewrite_binding_text(current_text, recommended or {})\n    Path(str(path)).write_text(new_text, encoding='utf-8')",
    ),
    (
        "M04 缺绑定文件时改成抛异常",
        "share/binding_diff.py",
        '    if not path.is_file():\n        return {"diff": None, "reason": "本机没有绑定文件"}',
        '    if not path.is_file():\n        raise RuntimeError("no binding")',
    ),
    (
        "M05 单文件读不动的字段不进 notes",
        "share/import_report.py",
        '    if unknown:\n        notes.append("单文件里这些字段读不动：%s" % "、".join(sorted(unknown)))',
        "    if False:\n        notes.append(\"x\")",
    ),
    (
        "M06 事件里不写 rejected_roles / compensated_roles",
        "share/import_report.py",
        '                "rejected_roles": rejected_roles,\n                "compensated_roles": compensated_roles,',
        '                "rejected_roles": [],\n                "compensated_roles": [],',
    ),
    (
        "M07 没有可用 provider 时不吭声",
        "share/import_report.py",
        '        if rec is None and recommendations["note"] is None:\n            recommendations["note"] = _NO_PROVIDER',
        '        if False:\n            recommendations["note"] = _NO_PROVIDER',
    ),
]


def main():
    if not SPOT.is_file():
        print("抽查脚本不存在：%s" % SPOT)
        return 2
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m8imut-")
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
            env["M8I_SPOT_PLATFORM"] = str(dest)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run([sys.executable, str(SPOT)],
                                  capture_output=True, text=True, env=env, timeout=300)
            misses = [l for l in proc.stdout.splitlines() if l.strip().startswith("不过")]
            if proc.returncode != 0 and misses:
                print("抓住  %s  (不过 %d 行)" % (name, len(misses)))
                print("        %s" % misses[0].strip()[:130])
            else:
                print("漏网  %s  (退出码 %d)" % (name, proc.returncode))
                print((proc.stdout or proc.stderr)[-600:])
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
