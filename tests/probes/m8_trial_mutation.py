#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8-T3 独立抽查的变异测试。"""
from __future__ import annotations
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m8_trial_spotcheck.py"

MUTATIONS = [
    ("W01 没有只读节点时改跑第一个节点（写阶段也行）", "share/trial.py",
     '        if isinstance(node, dict) and str(node.get("mode") or "").strip().lower() == READONLY_MODE:\n            return node',
     '        if isinstance(node, dict):\n            return node'),
    ("W02 体检有 rejected 也照跑", "share/trial.py",
     '    if rejected:\n        raise PlatformError(',
     '    if False:\n        raise PlatformError('),
    ("W03 失败路径不给 next_step", "share/trial.py",
     '        next_step = row.get("next_action") or row.get("action") or "stop"\n        failure_message = str(exc)',
     '        next_step = None\n        failure_message = str(exc)'),
    ("W04 不落 share.trial_finished 事件", "share/trial.py",
     '        store.append("share.trial_finished", payload=payload)',
     '        pass'),
    ("W05 doctor 不带 --trial 也去试跑", "cli.py",
     '    if getattr(args, "trial", False):\n        from share.trial import trial',
     '    if True:\n        from share.trial import trial'),
]

def main():
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m8tmut-")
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
            env = dict(os.environ); env["M8T_SPOT_PLATFORM"] = str(dest); env["PYTHONDONTWRITEBYTECODE"] = "1"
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
