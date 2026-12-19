#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T3 独立抽查的变异测试：确认 38 项抽查真的咬得住。

只改 platform/ 的临时副本（抽查用 M7_SPOT_PLATFORM 指过去），每种变异独立进程。
运行：python3 tests/probes/m7_switch_mutation.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m7_switch_spotcheck.py"

MUTATIONS = [
    (
        "M01 plan_switch 偷偷写盘",
        "providers/switch.py",
        """    current_sha256 = "sha256:" + hashlib.sha256(raw).hexdigest()""",
        """    current_sha256 = "sha256:" + hashlib.sha256(raw).hexdigest()
    with open(path, "w", encoding="utf-8") as _h:
        _h.write(new_text)""",
    ),
    (
        "M02 缺闸也判放行",
        "providers/switch.py",
        """    blocked = bool(gate_missing)""",
        """    blocked = False""",
    ),
    (
        "M03 留痕丢掉 impact",
        "providers/switch.py",
        """        "impact": impact if isinstance(impact, str) and impact.strip() else "none",""",
        """        "impact": None,""",
    ),
    (
        "M04 工头不落 provider.exhausted",
        "runner/runner.py",
        """            if row.get("category") == "usage_limit":""",
        """            if False:""",
    ),
    (
        "M05 额度耗尽理由写错",
        "runner/runner.py",
        """                        "reason": "usage_limit",""",
        """                        "reason": "other",""",
    ),
    (
        "M06 CLI switch 直接落盘",
        "cli.py",
        """    if plan["blocked"]:
        print(""",
        """    from pathlib import Path as _P
    _P(binding_path).write_text(plan["new_text"], encoding="utf-8")
    if plan["blocked"]:
        print(""",
    ),
]


def main():
    if not SPOT.is_file():
        print("抽查脚本不存在：%s" % SPOT)
        return 2
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m7mut-")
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
            env["M7_SPOT_PLATFORM"] = str(dest)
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
