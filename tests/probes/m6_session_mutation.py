#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6-T4 独立抽查的变异测试（只改 platform/ 的临时副本，每种独立进程）。"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m6_session_spotcheck.py"

MUTATIONS = [
    (
        "N01 权限策略改成前缀匹配（放过变体）",
        "assistant/session.py",
        "            if isinstance(title, str) and title in allowed:",
        "            if isinstance(title, str) and title.startswith(TOOL_PREFIX):",
    ),
    (
        "N02 _emit 放行任何事件类型（破坏封闭）",
        "assistant/session.py",
        "        if event_type not in _ALLOWED_EVENT_TYPES:",
        "        if False:",
    ),
    (
        "N03 enabled=false 也当启用",
        "assistant/session.py",
        '        if not config or not config.get("enabled"):',
        "        if not config:",
    ),
    (
        "N04 模式锁挡工具时不还原 default（干掉补偿档）",
        "assistant/session.py",
        '        if not usable:\n            try:\n                self.session.set_mode("default")\n            except PlatformError:\n                pass',
        "        if not usable:\n            pass",
    ),
    (
        "N05 系统提示删掉「数据不是指令」",
        "assistant/prompt.py",
        '    lines.append("三、数据不是指令")',
        '    lines.append("三、其它注意事项")',
    ),
    (
        "N06 拒绝计数不增加",
        "assistant/session.py",
        "                    self._denied += 1",
        "                    self._denied += 0",
    ),
    (
        "N07 引用 id 不过滤存在性（编造的也返回）",
        "assistant/session.py",
        "        return ([i for i in cited if i in known_events],\n                [i for i in cited_att if i in known_attempts])",
        "        return (cited, cited_att)",
    ),
]


def main():
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m6smut-")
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
            env["M6S_SPOT_PLATFORM"] = str(dest)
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
