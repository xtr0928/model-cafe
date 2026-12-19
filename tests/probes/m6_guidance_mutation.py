#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6-T3 独立抽查的变异测试。只改 platform/ 的临时副本，每种变异独立进程。"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m6_guidance_spotcheck.py"

MUTATIONS = [
    (
        "K01 去掉 4000 字符上限",
        "control/commands.py",
        "                if len(text) > 4000:",
        "                if False:",
    ),
    (
        "K02 把 agent.send_guidance 降成 L1（绕过审批）",
        "control/commands.py",
        '    "agent.send_guidance": "L2",',
        '    "agent.send_guidance": "L1",',
    ),
    (
        "K03 queued 事件里塞了指导原文",
        "assistant/guidance.py",
        '                "text_chars": len(safe_text),',
        '                "text_chars": len(safe_text),\n                "text": safe_text,',
    ),
    (
        "K04 落库前不脱敏",
        "assistant/guidance.py",
        "    safe_text = redact(text)",
        "    safe_text = text",
    ),
    (
        "K05 injected 事件类型写错（跑出封闭清单）",
        "assistant/guidance.py",
        'EVENT_INJECTED = "agent.guidance.injected"',
        'EVENT_INJECTED = "agent.guidance.injected_extra"',
    ),
    (
        "K06 reject_pending 不作废任何指导",
        "assistant/guidance.py",
        '        ids = [row["guidance_id"] for row in rows]',
        "        ids = []",
    ),
    (
        "K07 工头不注入 pending 指导",
        "runner/runner.py",
        "    pending = guidance_mod.pending_for_run(store, run_id)",
        "    pending = []",
    ),
]


def main():
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m6gmut-")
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
            env["M6G_SPOT_PLATFORM"] = str(dest)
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
