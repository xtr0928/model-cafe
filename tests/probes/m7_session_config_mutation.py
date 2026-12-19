#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T6 独立抽查的变异测试。只改 platform/ 临时副本，每种变异独立进程。"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m7_session_config_spotcheck.py"

MUTATIONS = [
    (
        "Q01 设完不校验生效值（对端不认账也当成功）",
        "host/acp.py",
        '        if applied != requested:\n            raise PlatformError(',
        '        if False:\n            raise PlatformError(',
    ),
    (
        "Q02 没有模型配置项时静默放过",
        "host/acp.py",
        '        option = self._find_model_option(self.config_options)\n        if option is None:\n            raise PlatformError(',
        '        option = self._find_model_option(self.config_options)\n        if False:\n            raise PlatformError(',
    ),
    (
        "Q03 额度错误一律归 model_error",
        "host/acp.py",
        '        details = dict(exc.details or {})\n        peer_message = str(details.get("message") or exc.message or "")',
        '        details = dict(exc.details or {})\n        raise PlatformError(ErrorCategory.MODEL_ERROR, "quota", details=details)\n        peer_message = str(details.get("message") or exc.message or "")',
    ),
    (
        "Q04 Kimi 用 id 键而不是 configId",
        "host/dialects/kimi.py",
        '            "configId": config_id,',
        '            "id": config_id,',
    ),
    (
        "Q05 闸不看实际生效值（只认声明）",
        "providers/gates.py",
        '    if applied.strip() != requested.strip():',
        '    if False:',
    ),
    (
        "Q06 设成功后不记实际模型",
        "host/acp.py",
        '        self._model_applied = applied',
        '        self._model_applied = None',
    ),
]


def main():
    if not SPOT.is_file():
        print("抽查脚本不存在：%s" % SPOT)
        return 2
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m7cmut-")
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
            env["M7C_SPOT_PLATFORM"] = str(dest)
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
