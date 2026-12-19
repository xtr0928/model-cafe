#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T4 独立抽查：四家档案、能力矩阵、Claude/Codex 骨架。"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(os.environ.get("M9M_SPOT_ROOT") or Path(__file__).resolve().parent.parent.parent)
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

problems, count = [], 0


def check(name, cond, detail=""):
    global count
    count += 1
    if cond:
        print("  通过  %s" % name)
    else:
        print("  不过  %s  %s" % (name, detail))
        problems.append("%s %s" % (name, detail))


HARNESSES = ("zcode", "qoder", "mcode", "dsh")
VALUES = ("实测通过", "实测不通过", "未验证")
PATH_RE = re.compile(r"(tests/probes/logs/[A-Za-z0-9_./\-]+)")


def part_a():
    print("== A 档案 ==")
    from runner import preflight as preflight_mod
    for name in HARNESSES:
        doc = json.loads((PLATFORM_DIR / "profiles" / ("%s.json" % name)).read_text(encoding="utf-8"))
        try:
            loaded = preflight_mod.load_profile(name, str(PLATFORM_DIR / "profiles"))
            ok_load = loaded.get("name") == name
        except Exception:  # noqa: BLE001
            ok_load = False
        check("A01 %s 档案能被 load_profile 读出" % name, ok_load)
        bad = []
        for cap, value in (doc.get("capability_status") or {}).items():
            if value == "contract_tested":
                paths = (doc.get("capability_evidence") or {}).get(cap) or []
                if not paths:
                    bad.append(cap)
        check("A02 %s 没有无证据的 contract_tested" % name, not bad, bad)
        missing = []
        for cap, paths in (doc.get("capability_evidence") or {}).items():
            for p in paths:
                if not (ROOT / p).is_file():
                    missing.append(p)
        check("A03 %s 的证据路径都真实存在" % name, not missing, missing)
        text = (PLATFORM_DIR / "profiles" / ("%s.json" % name)).read_text(encoding="utf-8")
        check("A04 %s 档案里没有密钥样式串" % name,
              re.search(r"sk-[A-Za-z0-9]{8,}", text) is None)
    dsh = json.loads((PLATFORM_DIR / "profiles" / "dsh.json").read_text(encoding="utf-8"))
    check("A05 DSH 档案写明一次性/无 resume", "一次性阶段" in dsh.get("note", "")
          and "resume" in dsh.get("note", "") and dsh.get("resume") is False)


def part_b():
    print("== B 能力矩阵 ==")
    matrix = ROOT / "reference" / "notes" / "M9-能力矩阵.md"
    lines = [l for l in matrix.read_text(encoding="utf-8").splitlines() if l.strip().startswith("|")]
    header = [c.strip() for c in lines[0].strip("|").split("|")]
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines[2:]]
    check("B01 表头有七家", {"ZCode", "Kimi", "Qoder CN", "MCode", "DSH",
                              "Claude Code", "Codex"} <= set(header), header)
    bad = []
    missing = []
    for cells in rows:
        for value in cells[1:]:
            if not any(value.startswith(v) for v in VALUES):
                bad.append(value)
            for p in PATH_RE.findall(value):
                if not (ROOT / p).is_file():
                    missing.append(p)
            if value.startswith("实测通过") and not PATH_RE.search(value):
                bad.append("无证据的实测通过：%s" % value)
    check("B02 每格取值只在三种之内", not bad, bad[:3])
    check("B03 实测结论的证据文件都存在", not missing, missing[:3])
    claude_cols = [i for i, h in enumerate(header) if h in ("Claude Code", "Codex")]
    ok = all("未实测" in cells[i] and "不支持" in cells[i] for cells in rows for i in claude_cols)
    check("B04 Claude/Codex 两列写明未实测、不支持", ok)


def part_c():
    print("== C 未验证不可用 ==")
    from runner import preflight as preflight_mod
    # qoder 的 prompt 2026-12-14 真实一轮后是 contract_tested；用仍未验证的 edit
    flow = SimpleNamespace(roles={"writer": {"needs": ["edit"]}}, nodes=[], requires={})
    binding = SimpleNamespace(roles={"writer": SimpleNamespace(harness="qoder", provider=None, model=None)})
    rep = preflight_mod.evaluate(flow, binding, profiles_dir=str(PLATFORM_DIR / "profiles"))
    check("C01 qoder 未验证 edit 的动态绑定不被静默放行",
          rep.ok is False and (rep.blocked or rep.downgrades),
          (rep.ok, rep.blocked, rep.downgrades))


def part_d():
    print("== D 骨架 ==")
    from host.dialects import AcpDialect, get_dialect
    import host.dialects.claude as claude
    import host.dialects.codex as codex
    check("D01 两个骨架都继承 AcpDialect",
          issubclass(claude.ClaudeDialect, AcpDialect)
          and issubclass(codex.CodexDialect, AcpDialect))
    ok = True
    for cls in (claude.ClaudeDialect, codex.CodexDialect):
        try:
            cls().initialize_params()
            ok = False
        except NotImplementedError:
            pass
    check("D02 骨架什么都不声明（方法保持 NotImplementedError）", ok)
    for name in ("claude", "codex"):
        try:
            get_dialect(name)
            registered = True
        except KeyError:
            registered = False
        check("D03 %s 不许注册进 dialects" % name, not registered)


def main():
    for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d)):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            check("%s 段没有抛异常" % name, False, "%s: %s" % (type(exc).__name__, exc))
    print("")
    print("独立抽查 %d 项" % count)
    if problems:
        print("不过 %d 项：" % len(problems))
        for item in problems:
            print("  - %s" % item)
        return 1
    print("独立抽查全过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
