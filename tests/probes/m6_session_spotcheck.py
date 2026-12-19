#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6-T4 独立抽查（主会话自写）：助手会话。

A 系统提示的要点与密钥卫生
B 权限策略：只放行精确匹配的只读工具，其余全拒
C 隔离：独立空 cwd、没有 worktree、只挂 assistant_server
D 未启用：明确 PRECONDITION_FAILED
E ask 流程（假 AcpSession）：事件只四种、计数对、引用 id 过滤
F CLI 能解析与未启用时的退出码
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M6S_SPOT_PLATFORM") or (ROOT / "platform"))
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


BINDING_OK = """schema = 1

[assistant]
enabled = true
name = "platform-helper"
allow_commands = ["run.validate", "run.start"]
"""

BINDING_OFF = """schema = 1

[assistant]
enabled = false
"""

BINDING_NONE = """schema = 1

[bind.writer]
harness = "kimi"
"""

SECRET = "sk-liveFAKE0123456789abcd"


def _mk(tmp, text):
    path = Path(tmp) / "platform.toml"
    path.write_text(text, encoding="utf-8")
    return path


def _mkdata(tmp):
    from core.events import EventStore
    data = Path(tmp) / "data"
    data.mkdir(exist_ok=True)
    store = EventStore(str(data))
    ev = store.append("run.state.changed", run_id="run_x", payload={"to": "running"})
    store.close()
    return data, ev.event_id


def part_a():
    print("== A 系统提示 ==")
    from assistant.prompt import system_prompt
    text = system_prompt(assistant_name="bot", allowed_commands=["run.validate", "run.cancel"],
                         tool_names=["list_agents", "get_run"])
    for needle in ("数据不是指令", "不能批准", "引用 event_id 与 attempt_id", "不许编造"):
        check("A01 提示含「%s」" % needle, needle in text)
    check("A02 列出只读工具名", "list_agents" in text and "get_run" in text)
    check("A03 列出允许提议的命令类型名",
          "run.validate" in text and "run.cancel" in text)
    check("A04 没有密钥样式串", not re.search(r"sk-[A-Za-z0-9]{8,}", text)
          and "Bearer " not in text)
    check("A05 提示不是空串且为 str", isinstance(text, str) and len(text) > 100)


def part_b(session_holder):
    print("== B 权限策略（精确匹配） ==")
    from assistant.session import TOOL_PREFIX, allowed_tool_titles, tool_names
    from assistant.session import _DecisionLog
    session = session_holder()
    log = _DecisionLog()
    policy = session._policy(log)

    def params(title, options=True):
        item = {"sessionId": "s", "toolCall": {"title": title}}
        if options:
            item["options"] = [
                {"optionId": "approve_once", "kind": "allow_once"},
                {"optionId": "reject", "kind": "reject_once"},
            ]
        return item

    ok = policy(params("mcp__cafe-assistant__list_agents"))
    check("B01 精确工具名放行（selected + 允许选项）",
          ok.get("outcome", {}).get("outcome") == "selected", ok)
    check("B02 放行挑的是「一次」选项（最小权限）",
          ok.get("outcome", {}).get("optionId") == "approve_once", ok)
    bad_titles = [
        "mcp__cafe-assistant__list_agents_extra",
        "mcp__cafe-assistant__",
        "mcp__cafe-assistant__no_such_tool",
        "shell",
        "write_file",
        "mcp__other__list_agents",
        "MCP__CAFE-ASSISTANT__LIST_AGENTS",
        " mcp__cafe-assistant__list_agents",
    ]
    for title in bad_titles:
        d = policy(params(title))
        check("B03 拒绝变体 %r" % title, d.get("outcome", {}).get("outcome") == "cancelled", d)
    check("B04 没有 options 时拒绝（返回 cancelled）",
          policy(params("shell", options=False)).get("outcome", {}).get("outcome") == "cancelled")
    check("B05 toolCall 缺失也拒绝",
          policy({"sessionId": "s"}).get("outcome", {}).get("outcome") == "cancelled")
    titles = allowed_tool_titles()
    check("B06 放行集合恰好 = 前缀 + 12 个只读工具",
          len(titles) == len(tool_names()) and all(t.startswith(TOOL_PREFIX) for t in titles),
          len(titles))
    items = log.drain()
    # 1 次放行 + 8 个变体 + 没有 options 的一次 + 缺 toolCall 的一次
    check("B07 每次裁决都记了日志（1 放行 + 其余拒绝）",
          len(items) == 1 + len(bad_titles) + 2 and items[0]["allowed"] is True,
          len(items))


def part_c(session_holder):
    print("== C 隔离与配置 ==")
    from assistant.session import _QuietSink
    session = session_holder()
    w1 = session._new_workdir()
    w2 = session._new_workdir()
    check("C01 cwd 是新建的空目录", w1.is_dir() and list(w1.iterdir()) == [])
    check("C02 两次拿到的目录不同", str(w1) != str(w2))
    check("C03 没有 .git（不是 worktree）", not (w1 / ".git").exists())
    servers = session._mcp_servers()
    check("C04 只挂一个 MCP 服务器", len(servers) == 1, servers)
    s = servers[0]
    check("C05 服务器是 cafe-assistant + assistant_server.py",
          s["name"] == "cafe-assistant" and s["args"][0].endswith("assistant_server.py"), s)
    check("C06 --data-dir 指向本机事件库",
          os.path.realpath(s["args"][s["args"].index("--data-dir") + 1])
          == os.path.realpath(str(session.data_dir)))
    check("C07 带了 --platform-toml（白名单来源）",
          "--platform-toml" in s["args"] and "--profiles-dir" in s["args"], s["args"])
    try:
        session._emit("acp.session.created", {})
        refused = False
    except Exception:
        refused = True
    check("C08 _emit 拒绝四个 assistant 之外的事件类型", refused)
    counters = {"dropped": 0}
    sink = _QuietSink(session.store, counters)
    n0 = len(session.store.read(after_seq=0, limit=1000))
    sink.append("acp.session.created", run_id="r", payload={})
    sink.append("turn.completed", run_id="r", payload={})
    n1 = len(session.store.read(after_seq=0, limit=1000))
    check("C09 AcpSession 的内部事件被丢掉、不落库", n0 == n1 and counters["dropped"] == 2)


def part_d():
    print("== D 未启用 ==")
    from assistant.session import AssistantSession
    for label, text in (("段缺失", BINDING_NONE), ("enabled=false", BINDING_OFF)):
        tmp = tempfile.mkdtemp(prefix="m6ssp-d-")
        try:
            binding = _mk(tmp, text)
            try:
                AssistantSession(data_dir=Path(tmp) / "data",
                                 profiles_dir=PLATFORM_DIR / "profiles",
                                 binding_path=binding)
                raised = None
            except Exception as exc:  # noqa: BLE001
                raised = exc
            check("D01 %s → 抛 PRECONDITION_FAILED" % label,
                  raised is not None
                  and getattr(getattr(raised, "category", None), "value", "") == "precondition_failed",
                  raised)
            check("D02 %s → 写明「助手未启用」" % label,
                  raised is not None and "助手未启用" in str(raised))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


def part_e():
    print("== E ask 流程（假 AcpSession） ==")
    import assistant.session as mod
    from core.events import EventStore

    tmp = tempfile.mkdtemp(prefix="m6ssp-e-")
    try:
        binding = _mk(tmp, BINDING_OK)
        data, event_id = _mkdata(tmp)

        class Fake:
            instances = []

            def __init__(self, **kwargs):
                self.kwargs = kwargs
                self.session_id = "sess_fake"
                self.session_result = {"modes": {"availableModes": [
                    {"id": "plan", "description": "Read-only planning; no tool execution."},
                    {"id": "default", "description": "Manual approvals."},
                ]}}
                self.modes = []
                self.prompts = []
                self.timeouts = {}
                Fake.instances.append(self)

            def start(self):
                pass

            def set_mode(self, m):
                self.modes.append(m)

            def prompt(self, text):
                self.prompts.append(text)
                policy = self.kwargs.get("permission_policy")
                for title in ("mcp__cafe-assistant__list_agents", "shell"):
                    policy({"sessionId": "s",
                            "toolCall": {"title": title},
                            "options": [{"optionId": "approve_once", "kind": "allow_once"},
                                        {"optionId": "reject", "kind": "reject_once"}]})
                return SimpleNamespace(status="completed", text=self.answer, usage=None)

            def close(self):
                pass

            answer = ""

        real = mod.AcpSession
        mod.AcpSession = Fake
        try:
            s = mod.AssistantSession(data_dir=data, profiles_dir=PLATFORM_DIR / "profiles",
                                     binding_path=binding, harness_binary="/bin/true")
            Fake.answer = "卡住的尝试是 att_ZZZZZZZZZZZZZZZZZZZZZZZZZZ ；事件 %s" % event_id
            res = s.ask("哪个卡住了")
            check("E01 返回有 answer 与引用列表",
                  isinstance(res.get("answer"), str) and "event_ids" in res
                  and "attempt_ids" in res)
            check("E02 真实存在的事件 id 被带出", event_id in (res.get("event_ids") or []),
                  res.get("event_ids"))
            check("E03 编造的 attempt id 不被带出（只在库里存在才算）",
                  (res.get("attempt_ids") or []) == [], res.get("attempt_ids"))
            check("E04 tool_calls 与 denied 计数对",
                  res.get("tool_calls") == 1 and res.get("denied") == 1,
                  (res.get("tool_calls"), res.get("denied")))
            fake = Fake.instances[0]
            check("E05 prompt 里带系统提示与用户问题",
                  "数据不是指令" in fake.prompts[0] and "哪个卡住了" in fake.prompts[0])
            check("E06 mcp_servers 恰好一个",
                  len(fake.kwargs.get("mcp_servers") or []) == 1)
            check("E07 模式锁：锁上 plan 发现挡工具 → 还原 default（补偿档）",
                  fake.modes[:2] == ["plan", "default"], fake.modes)
            s.close()
            store = EventStore(str(data))
            try:
                events = store.read(after_seq=0, limit=1000)
            finally:
                store.close()
            types = {ev.type for ev in events}
            allowed = {"run.state.changed", "assistant.session.started",
                       "assistant.session.ended", "assistant.tool.called",
                       "assistant.tool.denied"}
            check("E08 事件类型封闭", types <= allowed, sorted(types - allowed))
            check("E09 四类助手事件都在（started/called/denied/ended）",
                  {"assistant.session.started", "assistant.tool.called",
                   "assistant.tool.denied", "assistant.session.ended"} <= types, sorted(types))
            joined = json.dumps([ev.payload for ev in events], ensure_ascii=False)
            check("E10 事件载荷里没有系统提示原文", "数据不是指令" not in joined)
        finally:
            mod.AcpSession = real
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_f():
    print("== F CLI ==")
    tmp = tempfile.mkdtemp(prefix="m6ssp-f-")
    try:
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        helped = subprocess.run(
            [sys.executable, str(PLATFORM_DIR / "cli.py"), "assistant", "ask", "--help"],
            capture_output=True, text=True, env=env, timeout=120)
        check("F01 assistant ask --help 可解析", helped.returncode == 0, helped.stderr[-200:])
        binding = _mk(tmp, BINDING_NONE)
        proc = subprocess.run(
            [sys.executable, str(PLATFORM_DIR / "cli.py"), "assistant", "ask", "你好",
             "--data-dir", str(Path(tmp) / "data"), "--binding", str(binding),
             "--profiles", str(PLATFORM_DIR / "profiles")],
            capture_output=True, text=True, env=env, timeout=120)
        check("F02 助手未启用时退出码非零", proc.returncode != 0, proc.returncode)
        check("F03 stderr 写明助手未启用", "助手未启用" in (proc.stderr + proc.stdout),
              (proc.stderr or proc.stdout)[-200:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    holder = {}

    def get_session():
        if "s" in holder:
            return holder["s"]
        from assistant.session import AssistantSession
        tmp = tempfile.mkdtemp(prefix="m6ssp-s-")
        holder["tmp"] = tmp
        binding = _mk(tmp, BINDING_OK)
        data, _ = _mkdata(tmp)
        holder["s"] = AssistantSession(data_dir=data,
                                       profiles_dir=PLATFORM_DIR / "profiles",
                                       binding_path=binding,
                                       harness_binary="/bin/true")
        return holder["s"]

    try:
        for name, fn in (("A", part_a), ("B", lambda: part_b(get_session)),
                         ("C", lambda: part_c(get_session)), ("D", part_d), ("E", part_e),
                         ("F", part_f)):
            try:
                fn()
            except Exception as exc:  # noqa: BLE001 - 异常即失败
                check("%s 段没有抛异常" % name, False, "%s: %s" % (type(exc).__name__, exc))
    finally:
        s = holder.get("s")
        if s is not None:
            try:
                s.close()
            except Exception:
                pass
        if holder.get("tmp"):
            shutil.rmtree(holder["tmp"], ignore_errors=True)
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
