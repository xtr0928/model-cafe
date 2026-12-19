#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T3 独立抽查（主会话自写）：DSH 一次性驱动。"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M9D_SPOT_PLATFORM") or (ROOT / "platform"))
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


def part_a():
    print("== A 命令行 ==")
    from host.dsh import build_argv
    ro = build_argv("readonly", prompt="p")
    check("A01 只读带 read-only", ro[ro.index("--permission-mode") + 1] == "read-only")
    check("A02 有 --profile headless 与 --json",
          "--profile" in ro and ro[ro.index("--profile") + 1] == "headless" and "--json" in ro)
    ed = build_argv("edit", prompt="p")
    check("A03 可写带 workspace-write + approval-policy ask",
          ed[ed.index("--permission-mode") + 1] == "workspace-write"
          and ed[ed.index("--approval-policy") + 1] == "ask")
    ok = True
    for mode in ("readonly", "plan", "edit"):
        for ov in (None, "/tmp/o.json"):
            if "danger-full-access" in " ".join(build_argv(mode, overlay_path=ov, prompt="p")):
                ok = False
    check("A04 所有合法拼装路径都不含 danger-full-access", ok)
    bad_ok = True
    for bad in ("auto", "bypass", "danger-full-access", "yolo", ""):
        try:
            build_argv(bad, prompt="p")
            bad_ok = False
        except Exception:
            pass
    check("A05 不认识的模式（含 danger-full-access）一律拒绝", bad_ok)


def part_b():
    print("== B --patch overlay ==")
    from host.dsh import build_overlay
    tmp = Path(tempfile.mkdtemp(prefix="m9dsp-b-"))
    try:
        servers = [{"name": "cafe-submit", "command": "python3", "args": ["s.py"],
                    "env": [{"name": "K", "value": "V"}]}]
        path = build_overlay(servers, tmp / "ov.json", cwd="/w")
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
        entry = doc[0]["insert"][0]
        check("B01 包名是 @deepseek-ai/dsh-mcp-client",
              entry.get("name") == "@deepseek-ai/dsh-mcp-client", entry.get("name"))
        cfg = entry.get("config") or {}
        check("B02 serverName/transport/command/args 齐",
              cfg.get("serverName") == "cafe-submit" and cfg.get("transport") == "stdio"
              and cfg.get("command") == "python3" and cfg.get("args") == ["s.py"], cfg)
        check("B03 env 列表被转成字典", cfg.get("env") == {"K": "V"}, cfg.get("env"))
        check("B04 cwd 写进 config", cfg.get("cwd") == "/w", cfg.get("cwd"))
        from host.dsh import build_argv
        argv = build_argv("readonly", overlay_path=path, prompt="p")
        check("B05 argv 带 --patch 与路径",
              argv[argv.index("--patch") + 1] == path)
        # 2026-12-15 实测：--patch 是启动器选项，必须在 --json 之前
        check("B06 --patch 排在 --json 之前",
              argv.index("--patch") < argv.index("--json"), argv)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _session(tmp, env):
    from core.events import EventStore
    from host.dsh import DshSession
    script = Path(tmp) / "fake_dsh.py"
    script.write_text('#!/usr/bin/env python3\nprint(\'{"type":"text","text":"答"}\')\n'
                      'print(\'{"type":"done"}\')\n', encoding="utf-8")
    os.chmod(script, 0o755)
    store = EventStore(str(Path(tmp) / "data"))
    s = DshSession(harness="dsh", argv=[str(script)], cwd=str(Path(tmp) / "w"),
                   env=env, events=store, run_id="run_q", stage_id="stg_q",
                   attempt_id="att_q", agent_id="agent_q", mode="readonly")
    (Path(tmp) / "w").mkdir(exist_ok=True)
    return s, store


def part_c():
    print("== C 密钥 ==")
    from core.errors import PlatformError
    from host.dsh import API_KEY_ENV
    tmp = tempfile.mkdtemp(prefix="m9dsp-c-")
    try:
        env = dict(os.environ)
        env.pop(API_KEY_ENV, None)
        env["FAKE_DSH_REPORT"] = str(Path(tmp) / "r.jsonl")
        s, store = _session(tmp, env)
        try:
            raised = None
            try:
                s.start()
            except PlatformError as exc:
                raised = exc
            check("C01 缺 DEEPSEEK_API_KEY 抛 PRECONDITION_FAILED",
                  raised is not None and raised.category.value == "precondition_failed", raised)
            check("C02 错误信息里点名缺哪个环境变量",
                  raised is not None and API_KEY_ENV in raised.message)
        finally:
            store.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_d():
    print("== D 一次性语义 ==")
    from core.errors import PlatformError
    from host.dsh import API_KEY_ENV
    tmp = tempfile.mkdtemp(prefix="m9dsp-d-")
    try:
        env = dict(os.environ)
        env[API_KEY_ENV] = "fake-test-value"
        s, store = _session(tmp, env)
        try:
            s.start()
            t = s.prompt("一")
            check("D01 第一次 prompt 完成", t.status == "completed", t.status)
            try:
                s.prompt("二")
                second = None
            except PlatformError as exc:
                second = exc
            check("D02 第二次 prompt 抛错并写明一次性",
                  second is not None and "一次性" in second.message, second)
            s2 = s
            s2.requires_resume = True
            # 重新构造一个测 requires_resume
            s3, store3 = _session(tmp, env)
            s3.requires_resume = True
            try:
                s3.start()
                r3 = None
            except PlatformError as exc:
                r3 = exc
            check("D03 需要 resume 的角色被拒绝且写明原因",
                  r3 is not None and "DSH 只能跑一次性阶段" in r3.message, r3)
            store3.close()
        finally:
            store.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_e():
    print("== E 事件解析与落盘 ==")
    from host.dsh import parse_event_line, API_KEY_ENV
    from host.dsh import EVENT_TYPE_MAP
    known = {"agent.text", "tool.call.started", "tool.call.completed",
             "turn.completed", "turn.failed", "acp.session.update"}
    check("E01 映射表的值都在既有清单内", set(EVENT_TYPE_MAP.values()) <= known,
          set(EVENT_TYPE_MAP.values()) - known)
    unknown = parse_event_line(json.dumps({"type": "weird_kind", "x": 1}))
    check("E02 未知 kind 落 acp.session.update（不丢）",
          unknown is not None and unknown["type"] == "acp.session.update", unknown)
    check("E03 非 JSON 行返回 None", parse_event_line("hello") is None)
    txt = parse_event_line(json.dumps({"type": "text", "text": "abc"}))
    check("E04 text 翻成 agent.text 并带文本",
          txt["type"] == "agent.text" and txt["payload"]["text"] == "abc", txt)

    tmp = tempfile.mkdtemp(prefix="m9dsp-e-")
    try:
        env = dict(os.environ)
        env[API_KEY_ENV] = "fake-test-value"
        s, store = _session(tmp, env)
        try:
            s.start()
            s.prompt("问")
            types = {e.type for e in store.read(after_seq=0, limit=100)}
            allowed = {"process.started", "process.exited", "turn.started",
                       "turn.completed", "turn.failed", "agent.text",
                       "tool.call.started", "tool.call.completed", "acp.session.update"}
            check("E05 落下的事件类型封闭", types <= allowed, sorted(types - allowed))
            check("E06 有 agent.text 与 turn.completed",
                  {"agent.text", "turn.completed"} <= types, sorted(types))
        finally:
            store.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e)):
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
