#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T2 独立抽查的变异测试：确认 55 项抽查真的咬得住。

只改 platform/ 的临时副本（M9_SPOT_PLATFORM），每种变异独立进程。
运行：python3 tests/probes/m9_dialects_mutation.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m9_dialects_spotcheck.py"

MUTATIONS = [
    (
        "N01 Qoder 优先去找 qodercn（漏掉 qoderclicn）",
        "host/dialects/qoder.py",
        """BINARY_CANDIDATES = ("qoderclicn", "qodercn")""",
        """BINARY_CANDIDATES = ("qodercn", "qoderclicn")""",
    ),
    (
        "N02 Qoder 入口丢掉 --acp",
        "host/dialects/qoder.py",
        """        return [str(binary)] + list(cls.ACP_ENTRY_ARGS)""",
        """        return [str(binary)]""",
    ),
    (
        "N03 Qoder 取消宽限改成 0 秒",
        "host/dialects/qoder.py",
        """CANCEL_GRACE_SECONDS = 3.0""",
        """CANCEL_GRACE_SECONDS = 0.0""",
    ),
    (
        "N04 Qoder 把 plan 静默降级成 default",
        "host/dialects/qoder.py",
        """        if key == "plan":
            raise PlatformError(""",
        """        if key == "plan":
            return {"sessionId": session_id, "modeId": "default"}
        if False:
            raise PlatformError(""",
    ),
    (
        "N05 Qoder 登录判定永远为真",
        "host/dialects/qoder.py",
        """            logged_in = auth.is_dir() and any(auth.iterdir())""",
        """            logged_in = True""",
    ),
    (
        "N06 MCode 把 bypass 映射错",
        "host/dialects/mcode.py",
        """    "bypass": "bypassPermissions",""",
        """    "bypass": "default",""",
    ),
    (
        "N07 MCode exec 门禁永远放行",
        "host/dialects/mcode.py",
        """            return False, "mcode exec 必须配快照比对\"""",
        """            return True, "mcode exec 必须配快照比对\"""",
    ),
]


def main():
    if not SPOT.is_file():
        print("抽查脚本不存在：%s" % SPOT)
        return 2
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m9mut-")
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
            env["M9_SPOT_PLATFORM"] = str(dest)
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
