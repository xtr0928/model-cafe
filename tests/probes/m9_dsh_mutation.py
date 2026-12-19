#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T3 独立抽查的变异测试（只改 platform/ 临时副本）。"""
from __future__ import annotations
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m9_dsh_spotcheck.py"

MUTATIONS = [
    ("D01 不认识的模式也放过去（accept 一切）", "host/dsh.py",
     '    raise PlatformError(\n        ErrorCategory.PRECONDITION_FAILED,\n        "DSH 只支持只读（readonly/plan）与可写（edit）两种阶段模式，收到 %r；"',
     '    return list(READONLY_ARGS)\n    raise PlatformError(\n        ErrorCategory.PRECONDITION_FAILED,\n        "DSH 只支持只读（readonly/plan）与可写（edit）两种阶段模式，收到 %r；"'),
    ("D02 edit 模式给成只读开关", "host/dsh.py",
     "    if key in (\"edit\", \"workspace-write\"):\n        return list(EDIT_ARGS)",
     "    if key in (\"edit\", \"workspace-write\"):\n        return list(READONLY_ARGS)"),
    ("D03 缺密钥时不报错", "host/dsh.py",
     "        if not str(self.env.get(API_KEY_ENV) or \"\").strip():",
     "        if False:"),
    ("D04 prompt 允许调多次", "host/dsh.py",
     "        if self._turns >= 1:",
     "        if False:"),
    ("D05 requires_resume 不拒绝", "host/dsh.py",
     '        if getattr(self, "requires_resume", False):',
     "        if False:"),
    ("D06 未知事件丢掉（返回 None）", "host/dsh.py",
     '        return {"type": "acp.session.update", "payload": {"kind": str(raw_type) or "unknown",\n                                                           "raw": obj}}',
     "        return None"),
    ("D07 overlay 包名写错", "host/dsh.py",
     "MCP_CLIENT_PACKAGE = \"@deepseek-ai/dsh-mcp-client\"",
     "MCP_CLIENT_PACKAGE = \"dsh-mcp-client\""),
    ("D08 --patch 排到 --json 之后（真实进程会报 unknown option）", "host/dsh.py",
     '    args = [str(binary), "--profile", "headless"]\n    if overlay_path:\n        args += ["--patch", str(overlay_path)]\n    args += ["--json"]',
     '    args = [str(binary), "--profile", "headless", "--json"]\n    if overlay_path:\n        args += ["--patch", str(overlay_path)]'),
]

def main():
    missed, invalid = [], []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m9dmut-")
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
            env = dict(os.environ); env["M9D_SPOT_PLATFORM"] = str(dest); env["PYTHONDONTWRITEBYTECODE"] = "1"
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
