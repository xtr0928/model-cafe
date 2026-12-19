#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 真实一轮收尾的独立抽查：Qoder 提交标题判定 + MCode permissionMode 显式下发。"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(os.environ.get("M9R_SPOT_ROOT") or Path(__file__).resolve().parent.parent.parent)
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


QODER_TITLE = "Allow MCP tool cafe-submit/submit_artifact?"
QODER_OPTIONS = [
    {"optionId": "proceed_always", "name": "Allow for this session", "kind": "allow_always"},
    {"optionId": "proceed_once", "name": "Allow", "kind": "allow_once"},
    {"optionId": "cancel", "name": "Reject", "kind": "reject_once"},
]


def make_request(title, tool_name="mcp__cafe-submit__submit_artifact", options=None):
    raw = {"arguments": {"artifact": "x"}}
    if tool_name is not None:
        raw["toolName"] = tool_name
    return {
        "sessionId": "s",
        "options": QODER_OPTIONS if options is None else options,
        "toolCall": {"toolCallId": "t", "title": title, "rawInput": raw},
    }


def part_a():
    print("== A Qoder 提交标题判定 ==")
    from runner.readonly import (
        QODER_SUBMIT_TITLE, SUBMIT_TITLE, classify_request, is_platform_submit,
        is_platform_submit_request, readonly_policy,
    )
    check("A01 QODER_SUBMIT_TITLE 常量是实测标题", QODER_SUBMIT_TITLE == QODER_TITLE)
    check("A02 Qoder 标题精确匹配", is_platform_submit(QODER_TITLE))
    check("A03 Kimi 标题仍精确匹配", is_platform_submit(SUBMIT_TITLE))
    near = [
        "Allow MCP tool evil-submit/submit_artifact?",
        "Allow MCP tool cafe-submit/write_file?",
        "Allow MCP tool cafe-submit/submit_artifact",
        "prefix Allow MCP tool cafe-submit/submit_artifact?",
        "allow mcp tool cafe-submit/submit_artifact?",
    ]
    check("A04 Qoder 近似标题一律拒绝", all(not is_platform_submit(t) for t in near))
    check("A05 旧子串攻击仍拒绝",
          not is_platform_submit("evil__mcp__cafe-submit__submit_artifact")
          and not is_platform_submit("mcp__evil__submit_artifact"))
    p_ok = make_request(QODER_TITLE)
    check("A06 toolName 一致时是平台提交请求", is_platform_submit_request(p_ok))
    p_bad = make_request(QODER_TITLE, tool_name="mcp__evil__submit_artifact")
    check("A07 toolName 不一致时拒绝", not is_platform_submit_request(p_bad))
    check("A08 toolName 不一致时 readonly_policy 不表态", readonly_policy(p_bad) is None)
    d = readonly_policy(p_ok)
    check("A09 readonly_policy 放行并优先一次允许",
          isinstance(d, dict) and d.get("outcome", {}).get("outcome") == "selected"
          and d.get("outcome", {}).get("optionId") == "proceed_once", d)
    only_reject = [{"optionId": "cancel", "name": "Reject", "kind": "reject_once"}]
    check("A10 只有拒绝选项时不放行",
          readonly_policy(make_request(QODER_TITLE, options=only_reject)) is None)
    info = classify_request(p_ok)
    check("A11 分类为 submit/approve", info.get("category") == "submit"
          and info.get("action") == "approve", info)
    check("A12 无 toolName 时 Qoder 标题仍放行",
          is_platform_submit_request(make_request(QODER_TITLE, tool_name=None)))


FAKE_HARNESS = r'''
import json, os, sys
REPORT = os.environ.get("FAKE_REPORT")
FAIL_APPLY = os.environ.get("FAKE_FAIL_APPLY") == "1"

def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + chr(10))
    sys.stdout.flush()

def report(item):
    if REPORT:
        with open(REPORT, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(item, ensure_ascii=False) + chr(10))

def options(value):
    return [
        {"type": "select", "id": "permissionMode", "category": "_permission",
         "currentValue": value,
         "options": [{"value": "default", "name": "Ask"},
                     {"value": "bypassPermissions", "name": "Full access"}]},
        {"type": "select", "id": "model", "category": "model", "currentValue": "m1",
         "options": [{"value": "m1", "name": "M1"}]},
    ]

for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    msg = json.loads(raw)
    if "method" not in msg:
        continue
    method = msg["method"]
    rid = msg.get("id")
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": 1,
              "agentCapabilities": {}, "agentInfo": {"name": "fake", "version": "0"}}})
    elif method == "session/new":
        send({"jsonrpc": "2.0", "id": rid, "result": {"sessionId": "sess_1",
              "modes": {"availableModes": [{"id": "default", "name": "Default"}]},
              "configOptions": options("bypassPermissions")}})
    elif method == "session/set_config_option":
        params = msg.get("params") or {}
        report({"kind": "set_config_option", "params": params})
        value = "bypassPermissions" if FAIL_APPLY else params.get("value")
        send({"jsonrpc": "2.0", "id": rid, "result": {"configOptions": options(value)}})
    elif method == "session/prompt":
        send({"jsonrpc": "2.0", "method": "session/update", "params": {
            "sessionId": "sess_1", "update": {"sessionUpdate": "agent_message_chunk",
            "content": {"type": "text", "text": "ok"}}}})
        send({"jsonrpc": "2.0", "id": rid, "result": {"stopReason": "end_turn"}})
    else:
        send({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "no " + method}})
'''


def part_b():
    print("== B MCode permissionMode 显式下发 ==")
    from core.errors import ErrorCategory, PlatformError
    from core.events import EventStore
    from host.acp import AcpSession
    from host.dialects import AcpDialect
    from host.dialects.kimi import KimiDialect
    from host.dialects.mcode import MCodeDialect

    params = MCodeDialect().startup_config_params("sess_x")
    check("B01 MCode 启动配置是 permissionMode=default",
          params == [{"sessionId": "sess_x", "configId": "permissionMode", "value": "default"}],
          params)
    check("B02 Kimi 与基类没有启动配置",
          KimiDialect().startup_config_params("s") == []
          and AcpDialect().startup_config_params("s") == [])

    tmp = tempfile.mkdtemp(prefix="m9r-spot-")
    try:
        harness = Path(tmp) / "fake.py"
        harness.write_text(FAKE_HARNESS, encoding="utf-8")

        def run_once(fail_apply=False):
            report_path = Path(tmp) / ("report-%s.jsonl" % fail_apply)
            env = dict(os.environ)
            env["FAKE_REPORT"] = str(report_path)
            env["FAKE_FAIL_APPLY"] = "1" if fail_apply else "0"
            store = EventStore(str(Path(tmp) / ("data-%s" % fail_apply)))
            session = AcpSession(
                harness="mcode", argv=[sys.executable, str(harness)], cwd=tmp, env=env,
                dialect=MCodeDialect(), events=store, run_id="r1", stage_id=None,
                attempt_id="a1", agent_id="g1", mcp_servers=[],
                timeouts={"prompt": 20.0, "total_timeout": 60.0},
            )
            calls = []
            if report_path.exists():
                calls = [json.loads(l) for l in report_path.read_text(encoding="utf-8").splitlines() if l.strip()]
            return session, store, calls, env, report_path

        session, store, calls, env, report_path = run_once()
        try:
            session.start()
            items = AcpSession._config_option_items(session.config_options)
            perm = [i for i in items if i.get("id") == "permissionMode"]
            check("B03 握手后 permissionMode 被设成 default",
                  bool(perm) and perm[0].get("currentValue") == "default", perm)
            calls = [json.loads(l) for l in report_path.read_text(encoding="utf-8").splitlines() if l.strip()]
            sets = [c for c in calls if c.get("kind") == "set_config_option"]
            check("B04 真的发了 session/set_config_option",
                  len(sets) == 1 and sets[0]["params"].get("configId") == "permissionMode"
                  and sets[0]["params"].get("value") == "default", sets)
            turn = session.prompt("hi")
            check("B05 握手后一轮正常", turn.status == "completed", turn.status)
        finally:
            try:
                session.close()
            except Exception:
                pass
            try:
                store.close()
            except Exception:
                pass

        session2, store2, _, _, _ = run_once(fail_apply=True)
        try:
            raised = None
            try:
                session2.start()
            except PlatformError as exc:
                raised = exc
            check("B06 对端没生效时明确失败",
                  raised is not None and raised.category == ErrorCategory.PRECONDITION_FAILED
                  and (raised.details or {}).get("failure_reason") == "startup_config_not_applied",
                  raised)
        finally:
            try:
                session2.close()
            except Exception:
                pass
            try:
                store2.close()
            except Exception:
                pass
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_c():
    print("== C 档案与证据 ==")
    for name, key in (("qoder", "prompt"), ("mcode", "prompt")):
        doc = json.loads((PLATFORM_DIR / "profiles" / ("%s.json" % name)).read_text(encoding="utf-8"))
        status = (doc.get("capability_status") or {}).get(key)
        paths = (doc.get("capability_evidence") or {}).get(key) or []
        check("C01 %s 的 prompt 是 contract_tested 且有现存证据" % name,
              status == "contract_tested" and bool(paths)
              and all((ROOT / p).is_file() for p in paths), (status, paths))
    mcode = json.loads((PLATFORM_DIR / "profiles" / "mcode.json").read_text(encoding="utf-8"))
    check("C02 mcode 档案写明 session/new 忽略 configOptions",
          "configOptions" in json.dumps(mcode, ensure_ascii=False)
          and "bypassPermissions" in json.dumps(mcode, ensure_ascii=False))


def main():
    for fn in (part_a, part_b, part_c):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            check("%s 段没有抛异常" % fn.__name__, False, "%s: %s" % (type(exc).__name__, exc))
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
