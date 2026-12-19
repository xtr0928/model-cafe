#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T1 独立抽查（主会话自写）：ZCode 私有协议驱动。

A 常量：六种模式、readonly→readOnly、runtime prefs 五键
B 握手：createSession 参数、config 不带模型、mcp env 是数组
C 反向请求：runtime prefs 原样回；其余明确回错误
D 分片：乱序能拼对；缺片报协议错误
E 模型：accepted 但不生效 → 报错；生效则 model_applied 对
F 权限：只读策略拒写
G 事件与帧日志
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M9Z_SPOT_PLATFORM") or (ROOT / "platform"))
for p in (str(PLATFORM_DIR), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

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
    print("== A 常量 ==")
    from host.zcode import ALLOWED_MODES, MODE_MAP, RUNTIME_PREFS
    check("A01 六种模式齐", set(ALLOWED_MODES) ==
          {"ask", "acceptEdits", "plan", "auto", "readOnly", "bypass"}, ALLOWED_MODES)
    check("A02 readonly 映射到 readOnly", MODE_MAP.get("readonly") == "readOnly")
    check("A03 edit 映射到 acceptEdits", MODE_MAP.get("edit") == "acceptEdits")
    check("A04 plan 映射到 plan", MODE_MAP.get("plan") == "plan")
    check("A05 runtime prefs 五键",
          set(RUNTIME_PREFS) == {"additionalDirectories", "nativeSearchEnhancementsEnabled",
                                 "toolSearchMode", "memoryEnabled",
                                 "askUserQuestionAutoResolutionEnabled"}, sorted(RUNTIME_PREFS))


class FakeEnv:
    def __init__(self, mode="normal"):
        import test_m9_zcode as tz
        from core.events import EventStore
        from host.zcode import ZCodeSession
        self.tmp = Path(tempfile.mkdtemp(prefix="m9zsp-"))
        script = self.tmp / "fake.py"
        script.write_text(tz.FAKE_SERVER, encoding="utf-8")
        self.report = self.tmp / "report.jsonl"
        self.store = EventStore(str(self.tmp / "data"))
        self.work = self.tmp / "work"
        self.work.mkdir()
        env = dict(os.environ)
        env["FAKE_ZC_MODE"] = mode
        env["FAKE_ZC_REPORT"] = str(self.report)
        self.session = ZCodeSession(
            harness="zcode", argv=[sys.executable, str(script)],
            cwd=str(self.work), env=env, events=self.store, run_id="run_s",
            stage_id="stg_s", attempt_id="att_s", agent_id="agent_s",
            model="bigmodel-api-3/GLM-5.3-Flash",
            mcp_servers=[{"name": "cafe-submit", "command": "/bin/py",
                          "args": ["submit.py"], "env": {"A": "1", "B": "2"}}])

    def lines(self):
        if not self.report.is_file():
            return []
        return [json.loads(l) for l in self.report.read_text(encoding="utf-8").splitlines()
                if l.strip()]

    def find(self, pred):
        for row in self.lines():
            if pred(row):
                return row
        return None

    def close(self):
        try:
            self.session.close()
        except Exception:
            pass
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)


def part_b_c():
    print("== B/C 握手与反向请求 ==")
    env = FakeEnv("normal")
    try:
        env.session.start()
        recv = env.find(lambda r: r.get("kind") == "recv"
                        and r["msg"].get("method") == "v4/command"
                        and r["msg"].get("params", {}).get("type") == "createSession")
        params = recv["msg"]["params"] if recv else {}
        check("B01 createSession 必填四键齐",
              all(k in params for k in ("commandId", "clientId", "sessionId", "issuedAt")),
              sorted(params))
        check("B02 sessionId 是 null", params.get("sessionId") is None)
        payload = params.get("payload") or {}
        check("B03 config 里没有 model（createSession 不许带）",
              "model" not in (payload.get("config") or {}), payload.get("config"))
        server = (payload.get("mcpServers") or [{}])[0]
        check("B04 mcp env 是 [{name,value}] 数组",
              isinstance(server.get("env"), list) and len(server["env"]) == 2
              and set(server["env"][0]) == {"name", "value"}, server.get("env"))

        turn = env.session.prompt("你好")
        check("B05 一轮完成", turn.status == "completed", turn.status)
        reply = env.find(lambda r: r.get("kind") == "reply" and r.get("id") == 9001)
        check("C01 runtime prefs 被应答且值原样",
              reply is not None and reply["msg"].get("result") ==
              {"additionalDirectories": [], "nativeSearchEnhancementsEnabled": False,
               "toolSearchMode": "off", "memoryEnabled": False,
               "askUserQuestionAutoResolutionEnabled": False},
              reply.get("msg") if reply else None)
        for rid in (9002, 9003, 9004):
            got = env.find(lambda r, rid=rid: r.get("kind") == "reply" and r.get("id") == rid)
            check("C02 反向请求 id=%d 明确回错误（带 error）" % rid,
                  got is not None and "error" in got["msg"], got)
        check("C03 ZCode 收到 session/resume 请求",
              env.find(lambda r: r.get("kind") == "recv"
                       and r["msg"].get("method") == "session/resume") is not None)
        check("C04 ZCode 收到 subscribe 请求",
              env.find(lambda r: r.get("kind") == "recv"
                       and r["msg"].get("method") == "v4/conversation/subscribe") is not None)
    finally:
        env.close()


def part_d():
    print("== D 分片 ==")
    env = FakeEnv("normal")
    try:
        env.session.start()
        turn = env.session.prompt("hi")
        check("D01 乱序分片能拼回答案（hello + world）",
              "hello" in turn.text and "world" in turn.text, turn.text[:80])
    finally:
        env.close()
    env2 = FakeEnv("missing_fragment")
    try:
        env2.session.start()
        raised = None
        try:
            env2.session.prompt("hi")
        except Exception as exc:  # noqa: BLE001
            raised = exc
        check("D02 缺片时报协议错误（不是静默忽略）",
              raised is not None
              and getattr(getattr(raised, "category", None), "value", "") == "protocol_error",
              raised)
    finally:
        env2.close()


def part_e():
    print("== E 模型切换必须真的生效 ==")
    env = FakeEnv("normal")
    try:
        env.session.start()
        check("E01 生效后 model_applied 等于请求值",
              env.session.model_applied == "bigmodel-api-3/GLM-5.3-Flash",
              env.session.model_applied)
        recv = env.find(lambda r: r.get("kind") == "recv"
                        and r["msg"].get("method") == "v4/command"
                        and r["msg"].get("params", {}).get("type") == "switchModelConfig")
        pl = (recv["msg"]["params"].get("payload") if recv else {}) or {}
        check("E02 switchModelConfig 带 thought", bool(pl.get("thought")), pl)
        check("E03 switchModelConfig 带 baseRevision",
              recv is not None and "baseRevision" in recv["msg"]["params"])
    finally:
        env.close()
    env2 = FakeEnv("not_applied")
    try:
        raised = None
        try:
            env2.session.start()
        except Exception as exc:  # noqa: BLE001
            raised = exc
        check("E04 accepted 但没生效 → 报错（不静默顶替）", raised is not None, "start 竟然成功")
    finally:
        env2.close()


def part_f():
    print("== F 权限 ==")
    env = FakeEnv("permission")
    try:
        from runner import readonly as readonly_mod
        env.session.permission_policy = readonly_mod.readonly_policy
        env.session.start()
        env.session.prompt("写文件")
        reply = env.find(lambda r: r.get("kind") == "permission_response")
        check("F01 只读策略下写请求被拒（cancelled）",
              reply is not None
              and reply["response"]["result"]["outcome"]["outcome"] == "cancelled",
              reply)
    finally:
        env.close()


def part_g():
    print("== G 事件与帧日志 ==")
    env = FakeEnv("normal")
    try:
        env.session.start()
        env.session.prompt("hi")
        frames = env.session.frames_path()
        check("G01 帧日志文件存在且有内容",
              Path(frames).is_file() and Path(frames).read_text(encoding="utf-8").strip() != "")
        env.session.close()
        types = {e.type for e in env.store.read(after_seq=0, limit=1000)}
        allowed = {"process.started", "process.exited", "acp.session.created",
                   "turn.started", "turn.completed", "turn.failed", "agent.text"}
        check("G02 事件类型只在既有 host 清单内", types <= allowed, sorted(types - allowed))
        check("G03 有 session.created 与 turn.completed",
              {"acp.session.created", "turn.completed"} <= types, sorted(types))
    finally:
        env.close()


def main():
    for name, fn in (("A", part_a), ("BC", part_b_c), ("D", part_d), ("E", part_e),
                     ("F", part_f), ("G", part_g)):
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
