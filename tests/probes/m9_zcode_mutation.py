#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T1 独立抽查的变异测试（只改 platform/ 临时副本）。"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m9_zcode_spotcheck.py"

MUTATIONS = [
    ("Z01 mcp env 不转成数组",
     "host/zcode.py",
     "        if isinstance(env, dict):",
     "        if False:"),
    ("Z02 runtime prefs 不应答（回错误）",
     "host/zcode.py",
     '        if method == "session/requestRuntimePreferences":',
     "        if False:"),
    ("Z03 分片按到达顺序拼（乱序就错）",
     "host/zcode.py",
     '        for i in range(slot["total"]):\n            data += slot["parts"].get(i, "")',
     '        for i in slot["parts"]:\n            data += slot["parts"][i]'),
    ("Z04 缺片不报错",
     "host/zcode.py",
     '        if self._fragments:\n            self._fragment_errors.append("有分片没到齐：%s" % ", ".join(sorted(self._fragments)))',
     "        if False:\n            pass"),
    ("Z05 accepted 就当生效（不等 state）",
     "host/zcode.py",
     '        deadline = time.time() + 5.0\n        while time.time() < deadline and self.model_applied != model_name:\n            time.sleep(0.05)\n        if self.model_applied != model_name:',
     "        deadline = time.time() + 5.0\n        if False:"),
    ("Z06 权限一律放行",
     "host/zcode.py",
     '        result = {"outcome": {"outcome": "selected"}} if allowed else {"outcome": {"outcome": "cancelled"}}',
     '        result = {"outcome": {"outcome": "selected"}}'),
    ("Z07 createSession 带模型（ZCode 4.1 会丢配置）",
     "host/zcode.py",
     '        config = {"mode": MODE_MAP.get(self.mode, "ask"), "planEnabled": False}',
     '        config = {"mode": MODE_MAP.get(self.mode, "ask"), "planEnabled": False, "model": self.model}'),
]


def main():
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m9zmut-")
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
            env["M9Z_SPOT_PLATFORM"] = str(dest)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run([sys.executable, str(SPOT)],
                                  capture_output=True, text=True, env=env, timeout=300)
            misses = [l for l in proc.stdout.splitlines() if l.strip().startswith("不过")]
            if proc.returncode != 0 and misses:
                print("抓住  %s  (不过 %d 行)" % (name, len(misses)))
                print("        %s" % misses[0].strip()[:130])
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
