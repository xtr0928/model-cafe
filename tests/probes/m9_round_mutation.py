#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 收尾独立抽查的变异测试（每种变异独立临时副本）。"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m9_round_spotcheck.py"

MUTATIONS = [
    ("T01 去掉 Qoder 提交标题识别", "platform/runner/readonly.py",
     "or _QODER_SUBMIT_RE.fullmatch(title) is not None",
     "or False"),
    ("T02 Qoder 标题改成子串匹配", "platform/runner/readonly.py",
     "or _QODER_SUBMIT_RE.fullmatch(title) is not None",
     "or _QODER_SUBMIT_RE.search(title) is not None"),
    ("T03 去掉 rawInput.toolName 交叉校验", "platform/runner/readonly.py",
     "if isinstance(tool_name, str) and tool_name and tool_name != SUBMIT_TITLE:",
     "if False:"),
    ("T04 MCode 启动不再下发 permissionMode", "platform/host/dialects/mcode.py",
     'return [self.set_config_option_params(session_id, "ask")]',
     "return []"),
    ("T05 启动配置不校验生效值", "platform/host/acp.py",
     "if applied != expected:",
     "if False:"),
    ("T06 握手后不调用启动配置", "platform/host/acp.py",
     "            self._apply_startup_config()",
     "            pass"),
    ("T07 qoder 档案把 prompt 改回未验证", "platform/profiles/qoder.json",
     '"prompt": "contract_tested",',
     '"prompt": "unverified",'),
]


def main():
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m9rmut-")
        try:
            dest = Path(tmp)
            shutil.copytree(ROOT / "platform", dest / "platform",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            os.symlink(str(ROOT / "tests"), str(dest / "tests"))
            path = dest / rel
            text = path.read_text(encoding="utf-8")
            if text.count(old) != 1:
                invalid.append("%s（原文 %d 次）" % (name, text.count(old)))
                print("变异无效  %s  原文出现 %d 次" % (name, text.count(old)))
                continue
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            env = dict(os.environ)
            env["M9R_SPOT_ROOT"] = str(dest)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run([sys.executable, str(SPOT)], capture_output=True,
                                  text=True, env=env, timeout=180)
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
    if invalid:
        print("变异无效：%s" % "；".join(invalid))
    if missed:
        print("漏网：%s" % "；".join(missed))
        return 1
    return 0 if not invalid else 1


if __name__ == "__main__":
    sys.exit(main())
