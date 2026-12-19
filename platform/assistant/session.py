#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平台助手的独立会话（M6 契约第 6 节、T4）。

- 用平台自己的 host.acp.AcpSession 起一个**独立会话**：
  - 独立 cwd（临时空目录，**不给 worktree**）；
  - MCP 配置**只挂** platform/mcp/assistant_server.py（data_dir 指向本机事件库）；
  - 模式锁走 readonly → plan 的显式映射（M4 第 19 条；锁上会挡工具时退回补偿档）。
- **权限策略**：只放行 toolCall.title **精确等于** mcp__cafe-assistant__<工具名> 的请求；
  shell、文件写、任何第三方 MCP 一律拒绝。不许按子串匹配放行。
- 助手会话自己的事件落**同一个事件库**，只用这四个类型：
  assistant.session.started / assistant.session.ended / assistant.tool.called /
  assistant.tool.denied（外加 T2 的 assistant.command.proposed）。原始协议帧落帧日志，不进事件。
- **助手挂了不影响工作 Agent**：cwd、worktree、进程完全独立。
- [assistant] 段缺失或 enabled=false → PlatformError(PRECONDITION_FAILED)，写明「助手未启用」。

只用标准库，零依赖。
"""

from __future__ import annotations

import os
import re
import shutil
import sys
import threading
import uuid
from pathlib import Path

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)
_MCP_DIR = os.path.join(_PLATFORM_DIR, "mcp")
if _MCP_DIR not in sys.path:
    sys.path.insert(0, _MCP_DIR)

from assistant.propose import DEFAULT_ASSISTANT_NAME, load_assistant_config  # noqa: E402
from assistant.prompt import system_prompt  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from core.ids import new_id  # noqa: E402
from host.acp import AcpSession  # noqa: E402
from host.dialects.kimi import KimiDialect  # noqa: E402

__all__ = [
    "AssistantSession",
    "MCP_SERVER_NAME",
    "TOOL_PREFIX",
    "EVENT_STARTED",
    "EVENT_ENDED",
    "EVENT_TOOL_CALLED",
    "EVENT_TOOL_DENIED",
]

ASSISTANT_SERVER = os.path.join(_MCP_DIR, "assistant_server.py")
MCP_SERVER_NAME = "cafe-assistant"
TOOL_PREFIX = "mcp__cafe-assistant__"

EVENT_STARTED = "assistant.session.started"
EVENT_ENDED = "assistant.session.ended"
EVENT_TOOL_CALLED = "assistant.tool.called"
EVENT_TOOL_DENIED = "assistant.tool.denied"

_ALLOWED_EVENT_TYPES = frozenset({
    EVENT_STARTED, EVENT_ENDED, EVENT_TOOL_CALLED, EVENT_TOOL_DENIED,
})

_EVENT_ID_RE = re.compile(r"\bevt_[0-9A-Z]{26}\b")
_ATTEMPT_ID_RE = re.compile(r"\batt_[0-9A-Z]{26}\b")
_NO_TOOL_EXECUTION_RE = re.compile(r"no\s+tool\s+execution|不能执行工具", re.I)

#: Kimi 的显式模式映射（M4 第 19 条）：readonly → plan。
MODE_ID_READONLY = "plan"


def tool_names():
    """assistant_server 提供的只读工具名（坏名字源：同一个模块）。"""
    try:
        import assistant_server as _srv
    except Exception:  # noqa: BLE001 - 取不到就返回空，权限策略会全拒
        return []
    return [tool.get("name") for tool in getattr(_srv, "TOOLS", []) if isinstance(tool, dict)]


def allowed_tool_titles(names=None):
    """允许放行的 toolCall.title 精确集合。"""
    names = tool_names() if names is None else names
    return {TOOL_PREFIX + str(name) for name in names if isinstance(name, str) and name}


def _allow_decision(params):
    """从权限选项里挑一个允许类选项，返回 ACP outcome。"""
    options = params.get("options") if isinstance(params, dict) else None
    if not isinstance(options, list):
        return None
    once, forever = None, None
    for item in options:
        if not isinstance(item, dict):
            continue
        kind = str(item.get("kind") or "").lower()
        if kind.endswith("once") and ("allow" in kind or "approve" in kind):
            once = item
        elif "allow" in kind or "approve" in kind:
            forever = item
    chosen = once or forever
    if not chosen or not chosen.get("optionId"):
        return None
    return {"outcome": {"outcome": "selected", "optionId": chosen.get("optionId")}}


class _DecisionLog:
    """线程安全地记下每次权限裁决（泵线程调用，调用方线程落事件）。"""

    def __init__(self):
        self._lock = threading.Lock()
        self._items = []

    def add(self, item):
        with self._lock:
            self._items.append(item)

    def drain(self):
        with self._lock:
            items = list(self._items)
            self._items = []
        return items


class _QuietSink:
    """给 AcpSession 的事件出口：把它的内部事件全部丢掉，只留帧日志路径。

    助手会话的事件类型是封闭的四个 assistant.*；AcpSession 内部的
    process.*／acp.*／turn.* 等不进事件库（原始帧仍落帧日志）。
    """

    def __init__(self, store, counters):
        self._store = store
        self._counters = counters

    def mirror_path(self, run_id):
        return self._store.mirror_path(run_id)

    def append(self, *args, **kwargs):
        self._counters["dropped"] += 1
        return type("_Dropped", (), {"seq": 0})()


class AssistantSession:
    """一个独立的助手会话（只读工具 + 只能提议写操作）。"""

    def __init__(self, *, data_dir, profiles_dir, binding_path, work_root=None,
                 harness_binary=None, model=None):
        self.data_dir = Path(str(data_dir)).expanduser().resolve()
        self.profiles_dir = str(Path(str(profiles_dir)).expanduser().resolve())
        self.binding_path = (
            str(Path(str(binding_path)).expanduser().resolve()) if binding_path else None
        )
        config = load_assistant_config(self.binding_path) if self.binding_path else None
        if not config or not config.get("enabled"):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "助手未启用：platform.toml 的 [assistant] 段缺失或 enabled = false"
                "（%s）" % (self.binding_path or "没有绑定文件"),
                details={"binding_path": self.binding_path},
            )
        self.config = config
        self.assistant_name = config.get("name") or DEFAULT_ASSISTANT_NAME
        self.allowed_commands = list(config.get("allow_commands") or [])
        self.model = model
        self.harness_binary = harness_binary
        self.work_root = (
            Path(str(work_root)).expanduser().resolve()
            if work_root else (self.data_dir / "assistant-work")
        )
        self.work_dir = None
        self.store = EventStore(str(self.data_dir))
        self.session = None
        self.session_id = None
        self._tool_calls = 0
        self._denied = 0
        self._turns = 0
        self._closed = False
        self._started = False
        self._mode_lock = None

    # ------------------------------------------------------------------ 会话

    def _new_workdir(self) -> Path:
        """每次会话一个全新的空目录（独立 cwd，不给 worktree）。"""
        self.work_root.mkdir(parents=True, exist_ok=True)
        target = self.work_root / ("session-%s" % uuid.uuid4().hex[:12])
        target.mkdir(parents=True, exist_ok=False)
        return target

    def _binary(self) -> str:
        if self.harness_binary:
            return str(self.harness_binary)
        found = shutil.which("kimi")
        if not found:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "找不到 kimi 可执行文件：助手会话需要本机有 kimi 在 PATH 里",
                details={"harness": "kimi"},
            )
        return found

    def _mcp_servers(self) -> list:
        """只挂 assistant_server 一个服务器（data_dir 指向本机事件库）。"""
        args = [
            str(ASSISTANT_SERVER),
            "--data-dir", str(self.data_dir),
            "--profiles-dir", self.profiles_dir,
        ]
        if self.binding_path:
            args += ["--platform-toml", self.binding_path]
        return [{
            "name": MCP_SERVER_NAME,
            "command": sys.executable,
            "args": args,
            "env": {"CAFE_DATA_DIR": str(self.data_dir)},
        }]

    def _emit(self, event_type, payload):
        if event_type not in _ALLOWED_EVENT_TYPES:
            raise PlatformError(
                ErrorCategory.INTERNAL,
                "助手会话不许落的事件类型：%s" % event_type,
                details={"event_type": event_type},
            )
        return self.store.append(
            event_type,
            actor={"type": "assistant", "id": "assistant:" + self.assistant_name},
            payload=dict(payload or {}),
        )

    def _policy(self, log):
        allowed = allowed_tool_titles()

        def decide(params):
            title = None
            if isinstance(params, dict):
                tool_call = params.get("toolCall")
                if isinstance(tool_call, dict):
                    title = tool_call.get("title")
            if isinstance(title, str) and title in allowed:
                log.add({"allowed": True, "title": title,
                         "tool": title[len(TOOL_PREFIX):]})
                return _allow_decision(params)
            log.add({"allowed": False, "title": title,
                     "tool": (title[len(TOOL_PREFIX):]
                              if isinstance(title, str) and title.startswith(TOOL_PREFIX)
                              else None)})
            return {"outcome": {"outcome": "cancelled"}}

        return decide

    def _try_plan_lock(self):
        """模式锁：readonly → plan 的显式映射（M4 第 19 条）。

        锁上会挡工具（说明写着不能执行工具）就退回补偿档并还原 default
        （M4 第 20 条：模式锁不得牺牲工具可调用）。
        """
        info = {"supported": False, "enabled": False, "mode_id": MODE_ID_READONLY,
                "reason": "还没尝试"}
        try:
            self.session.set_mode(MODE_ID_READONLY)
        except PlatformError as exc:
            info["reason"] = "模式锁没锁上：%s" % exc.message
            return info
        info["supported"] = True
        usable, why = self._tool_still_callable(MODE_ID_READONLY)
        if not usable:
            try:
                self.session.set_mode("default")
            except PlatformError:
                pass
            info["enabled"] = False
            info["compensation"] = True
            info["reason"] = "模式锁可用但会挡工具，退回补偿档：%s" % why
            return info
        info["enabled"] = True
        info["reason"] = why
        return info

    def _tool_still_callable(self, mode_id):
        result = getattr(self.session, "session_result", None)
        modes = result.get("modes") if isinstance(result, dict) else None
        if isinstance(modes, dict):
            for item in modes.get("availableModes") or []:
                if not isinstance(item, dict):
                    continue
                if str(item.get("id") or "") != str(mode_id):
                    continue
                description = str(item.get("description") or "")
                if _NO_TOOL_EXECUTION_RE.search(description):
                    return False, "模式 %s 的说明写着不能执行工具：%s" % (mode_id, description)
                return True, "模式 %s 的说明没有禁止工具执行" % mode_id
        return False, "会话没有回报模式说明，无法确认工具仍可调用"

    def _ensure_session(self):
        if self.session is not None:
            return
        self.work_dir = self._new_workdir()
        self._run_id = "assistant-%s" % new_id("agent").split("_", 1)[1]
        self._attempt_id = new_id("attempt")
        counters = {"dropped": 0}
        self._sink = _QuietSink(self.store, counters)
        self._log = _DecisionLog()
        env = dict(os.environ)
        env.setdefault("CAFE_DATA_DIR", str(self.data_dir))
        self.session = AcpSession(
            harness="kimi",
            argv=[self._binary(), "acp"],
            cwd=str(self.work_dir),
            env=env,
            dialect=KimiDialect(),
            events=self._sink,
            run_id=self._run_id,
            stage_id=None,
            attempt_id=self._attempt_id,
            agent_id=new_id("agent"),
            mcp_servers=self._mcp_servers(),
            permission_policy=self._policy(self._log),
            timeouts={"prompt": 600.0, "total_timeout": 720.0},
            model=self.model,
        )
        self.session.start()
        self.session_id = self.session.session_id
        self._mode_lock = self._try_plan_lock()
        self._started = True
        self._emit(EVENT_STARTED, {
            "assistant_name": self.assistant_name,
            "session_id": self.session_id,
            "work_dir": str(self.work_dir),
            "mode_lock": dict(self._mode_lock),
            "allowed_commands": list(self.allowed_commands),
            "tools": tool_names(),
            "isolation": "独立 cwd、独立进程、没有 worktree",
        })

    # ------------------------------------------------------------------ 问答

    def ask(self, question, *, timeout_s=600) -> dict:
        """问一轮。返回 {answer, event_ids, attempt_ids, tool_calls, denied, session_id}。"""
        if self._closed:
            raise PlatformError(ErrorCategory.PRECONDITION_FAILED, "助手会话已关闭")
        text = str(question if question is not None else "")
        self._ensure_session()
        if hasattr(self.session, "timeouts"):
            self.session.timeouts["prompt"] = float(timeout_s)
        prompt_text = system_prompt(
            assistant_name=self.assistant_name,
            allowed_commands=self.allowed_commands,
            tool_names=tool_names(),
        ) + "\n\n[用户的问题]\n" + text
        try:
            turn = self.session.prompt(prompt_text)
        finally:
            for item in self._log.drain():
                if item.get("allowed"):
                    self._tool_calls += 1
                    self._emit(EVENT_TOOL_CALLED, {"tool": item.get("tool"),
                                                   "title": item.get("title")})
                else:
                    self._denied += 1
                    self._emit(EVENT_TOOL_DENIED, {
                        "tool": item.get("tool"),
                        "title": item.get("title"),
                        "reason": "只放行精确匹配 %s<工具名> 的只读工具请求" % TOOL_PREFIX,
                    })
        self._turns += 1
        answer = (getattr(turn, "text", "") or "").strip()
        found_events, found_attempts = self._cited_ids(answer)
        return {
            "answer": answer,
            "event_ids": found_events,
            "attempt_ids": found_attempts,
            "tool_calls": self._tool_calls,
            "denied": self._denied,
            "session_id": self.session_id,
            "turn_status": getattr(turn, "status", None),
        }

    def _cited_ids(self, answer):
        """回答里点名、且在事件库里真实存在的 event_id／attempt_id。"""
        cited = sorted(set(_EVENT_ID_RE.findall(answer or "")))
        cited_att = sorted(set(_ATTEMPT_ID_RE.findall(answer or "")))
        if not cited and not cited_att:
            return [], []
        try:
            events = self.store.read(after_seq=0, limit=200000)
        except Exception:  # noqa: BLE001
            return [], []
        known_events = {e.event_id for e in events}
        known_attempts = {e.attempt_id for e in events if e.attempt_id}
        return ([i for i in cited if i in known_events],
                [i for i in cited_att if i in known_attempts])

    # ------------------------------------------------------------------ 收尾

    def close(self) -> dict:
        if self._closed:
            return {"closed": True, "session_id": self.session_id}
        self._closed = True
        try:
            if self.session is not None:
                self.session.close()
        except Exception:  # noqa: BLE001 - 关会话失败也要留 ended 并关库
            pass
        try:
            self._emit(EVENT_ENDED, {
                "assistant_name": self.assistant_name,
                "session_id": self.session_id,
                "turns": self._turns,
                "tool_calls": self._tool_calls,
                "denied": self._denied,
                "mode_lock": dict(self._mode_lock or {}),
            })
        except Exception:  # noqa: BLE001
            pass
        try:
            self.store.close()
        except Exception:  # noqa: BLE001
            pass
        return {"closed": True, "session_id": self.session_id,
                "turns": self._turns, "tool_calls": self._tool_calls,
                "denied": self._denied}
