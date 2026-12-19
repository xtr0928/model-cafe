#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6-T2 独立抽查的变异测试：确认抽查真的咬得住「助手只提议不批准」这条边界。

做法：把 platform/ 拷到临时目录，只改**副本**，用 M6_SPOT_PLATFORM 把抽查
指过去，跑独立进程。原始工作区一个字节都不动。

判定「抓住」：退出码非 0 且 stdout 里有以「不过」开头的行。
运行：python3 tests/probes/m6_propose_mutation.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m6_propose_spotcheck.py"

MUTATIONS = [
    (
        "M01 助手白名单失效（越界命令也当白名单内）",
        "control/service.py",
        """        if isinstance(ctype, str) and ctype in self._assistant_allow_commands():""",
        """        if True:""",
    ),
    (
        # 禁用路径有两道守卫（propose.py 先返回），所以「禁用仍建命令」在这里
        # 改不出来，属等效变异。改成改外部可见的 next_step：谎称已放行。
        "M02 助手禁用时谎称 auto_executed",
        "assistant/propose.py",
        """    if not isinstance(config, dict) or not config.get("enabled"):
        return {"ok": False, "code": "assistant_disabled", "next_step": NEXT_REFUSED}""",
        """    if not isinstance(config, dict) or not config.get("enabled"):
        return {"ok": False, "code": "assistant_disabled", "next_step": NEXT_AUTO_EXECUTED}""",
    ),
    (
        "M03 把停着的 L2 说成已执行（谎报 auto_executed）",
        "assistant/propose.py",
        """    elif state == "proposed":
        next_step = NEXT_AWAITING_APPROVAL""",
        """    elif state == "proposed":
        next_step = NEXT_AUTO_EXECUTED""",
    ),
    (
        "M04 写工具无条件挂进 tools/list",
        "mcp/assistant_server.py",
        """    if WRITE_CHANNEL is None:
        return list(TOOLS)""",
        """    if False:
        return list(TOOLS)""",
    ),
    (
        "M05 助手不可用时退回旧的错误形状（丢掉 assistant_disabled）",
        "mcp/assistant_server.py",
        """                "ok": False,
                "code": "assistant_disabled",
                "next_step": "refused",""",
        """                "ok": False,
                "code": "precondition_failed",
                "next_step": "refused",""",
    ),
    (
        "M06 requester 丢掉助手前缀",
        "assistant/propose.py",
        """        "requester": {"type": "assistant", "id": "assistant:" + assistant_name},""",
        """        "requester": {"type": "assistant", "id": assistant_name},""",
    ),
]


def main():
    if not SPOT.is_file():
        print("抽查脚本不存在：%s" % SPOT)
        return 2
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m6mut-")
        try:
            dest = Path(tmp) / "platform"
            shutil.copytree(ROOT / "platform", dest,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            path = dest / rel
            text = path.read_text(encoding="utf-8")
            if text.count(old) != 1:
                invalid.append("%s（原文出现 %d 次）" % (name, text.count(old)))
                print("变异无效  %s  原文出现 %d 次" % (name, text.count(old)))
                continue
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            env = dict(os.environ)
            env["M6_SPOT_PLATFORM"] = str(dest)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run([sys.executable, str(SPOT)],
                                  capture_output=True, text=True, env=env, timeout=300)
            misses = [l for l in proc.stdout.splitlines() if l.strip().startswith("不过")]
            if proc.returncode != 0 and misses:
                print("抓住  %s  (退出码 %d, 不过 %d 行)" % (name, proc.returncode, len(misses)))
                print("        %s" % misses[0].strip()[:130])
            else:
                print("漏网  %s  (退出码 %d)" % (name, proc.returncode))
                print((proc.stdout or proc.stderr)[-800:])
                missed.append(name)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    print("")
    print("变异测试 %d/%d 抓住" % (len(MUTATIONS) - len(missed) - len(invalid), len(MUTATIONS)))
    if invalid:
        print("变异无效 %d 项：%s" % (len(invalid), "；".join(invalid)))
    if missed:
        print("漏网 %d 项：%s" % (len(missed), "；".join(missed)))
        return 1
    return 0 if not invalid else 1


if __name__ == "__main__":
    sys.exit(main())
