#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DSH 一次性驱动（M9-T3，路线②）。

DSH 没有 ACP：只有一次性问答
    dsh --profile headless --json [--patch overlay.yml] [模式开关] <任务>
- 只读：--permission-mode read-only；可写：--permission-mode workspace-write + --approval-policy ask。
  **绝对不许用 danger-full-access。**
- 结构化提交靠 --patch 注入官方 MCP client（@deepseek-ai/dsh-mcp-client），
  工具以 mcp__<server>__<tool> 暴露。
- **没有流式会话、没有 resume 语义**：需要多轮或 resume 的角色必须明确拒绝。
- 账号：headless 关掉账号与凭据插件，靠环境变量 DEEPSEEK_API_KEY；未设置要明确报错。

对外形状尽量与 ZCodeSession／AcpSession 对齐（start／prompt／close／frames_path），
但 prompt 只能调一次（一次性）。
只用标准库，零依赖。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import ErrorCategory, PlatformError  # noqa: E402

__all__ = ["DshSession", "DshTurn", "API_KEY_ENV", "build_argv", "build_overlay",
           "parse_event_line", "EVENT_TYPE_MAP"]

#: DSH headless 靠这个环境变量拿模型密钥。
API_KEY_ENV = "DEEPSEEK_API_KEY"

#: 允许出现的 permission-mode 值（**danger-full-access 永不出现**）。
READONLY_ARGS = ("--permission-mode", "read-only")
EDIT_ARGS = ("--permission-mode", "workspace-write", "--approval-policy", "ask")

MCP_CLIENT_PACKAGE = "@deepseek-ai/dsh-mcp-client"

#: dsh --json 的逐行事件 → 平台既有事件类型（未知的落 acp.session.update，不丢）。
EVENT_TYPE_MAP = {
    "text": "agent.text",
    "message": "agent.text",
    "assistant": "agent.text",
    "tool_call": "tool.call.started",
    "tool_call_started": "tool.call.started",
    "tool_call_completed": "tool.call.completed",
    "tool_result": "tool.call.completed",
    "done": "turn.completed",
    "completed": "turn.completed",
    "error": "turn.failed",
    "failed": "turn.failed",
}


@dataclass
class DshTurn:
    status: str
    text: str = ""
    session_id: str | None = None
    event_refs: list = field(default_factory=list)
    usage: dict | None = None
    error: dict | None = None
    stop_reason: str | None = None


def _mode_args(mode):
    key = str(mode or "").strip().lower()
    if key in ("readonly", "plan", "read-only"):
        return list(READONLY_ARGS)
    if key in ("edit", "workspace-write"):
        return list(EDIT_ARGS)
    raise PlatformError(
        ErrorCategory.PRECONDITION_FAILED,
        "DSH 只支持只读（readonly/plan）与可写（edit）两种阶段模式，收到 %r；"
        "不许用 danger-full-access" % (mode,),
        details={"mode": mode},
    )


def build_overlay(mcp_servers, overlay_path, *, cwd):
    """把平台的 MCP 服务器写成 DSH 的 --patch overlay 文件。返回路径。"""
    items = []
    for item in mcp_servers or []:
        if not isinstance(item, dict) or not item.get("name"):
            continue
        env = item.get("env")
        if isinstance(env, list):
            env = {str(x.get("name")): str(x.get("value")) for x in env if isinstance(x, dict)}
        items.append({
            "insert": [{
                "id": item["name"],
                "name": MCP_CLIENT_PACKAGE,
                "config": {
                    "serverName": item["name"],
                    "transport": "stdio",
                    "command": item.get("command"),
                    "args": list(item.get("args") or []),
                    "env": dict(env or {}),
                    "cwd": str(cwd),
                },
            }]
        })
    text = json.dumps(items, ensure_ascii=False, indent=2) + "\n"
    with open(overlay_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return str(overlay_path)


def build_argv(mode, *, binary="dsh", overlay_path=None, prompt=None):
    """拼 dsh 命令行。**任何路径都不会出现 danger-full-access。**

    --patch 是启动器选项，必须在 --json 这类传给应用的参数之前：
    2026-12-15 在本机 dsh 0.2.2-rc.5 实测，把 --patch 放在 --json 之后会被
    转发给应用层并报 unknown option '--patch'（evidence:
    tests/probes/logs/m9/dsh-round.json 首跑失败的根因，修正后真实一轮通过）。
    """
    args = [str(binary), "--profile", "headless"]
    if overlay_path:
        args += ["--patch", str(overlay_path)]
    args += ["--json"]
    args += _mode_args(mode)
    if prompt is not None:
        args.append(str(prompt))
    if "danger-full-access" in " ".join(args):
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "DSH 命令行里不许出现 danger-full-access",
            details={"argv": args},
        )
    return args


def parse_event_line(line):
    """把 dsh --json 的一行解析成事件规格；解析不了返回 None。

    返回 {"type": 事件类型, "payload": {...}}；类型只在既有清单内。
    """
    if not isinstance(line, str):
        return None
    text = line.strip()
    if not text or not text.startswith("{"):
        return None
    try:
        obj = json.loads(text)
    except ValueError:
        return None
    if not isinstance(obj, dict):
        return None
    raw_type = obj.get("type") or obj.get("event") or obj.get("kind") or ""
    key = str(raw_type).strip().lower()
    event_type = EVENT_TYPE_MAP.get(key)
    if event_type is None:
        return {"type": "acp.session.update", "payload": {"kind": str(raw_type) or "unknown",
                                                           "raw": obj}}
    payload = dict(obj)
    payload.pop("type", None)
    payload.pop("event", None)
    if event_type == "agent.text":
        text_value = obj.get("text")
        if not isinstance(text_value, str):
            text_value = obj.get("content") if isinstance(obj.get("content"), str) else ""
        payload = {"text": text_value}
    return {"type": event_type, "payload": payload}


class DshSession:
    """一次性 DSH 会话。prompt 只能调一次。"""

    supports_resume = False
    max_turns = 1

    def __init__(self, *, harness="dsh", argv=None, cwd, env=None, dialect=None,
                 permission_policy=None, events=None, run_id=None, stage_id=None,
                 attempt_id=None, agent_id=None, mcp_servers=None, timeouts=None,
                 model=None, mode=None, **_kwargs):
        self.harness = harness
        self.argv = list(argv or ["dsh"])
        self.cwd = str(cwd)
        self.env = dict(env if env is not None else os.environ)
        self.permission_policy = permission_policy
        self.events = events
        self.run_id = run_id
        self.stage_id = stage_id
        self.attempt_id = attempt_id
        self.agent_id = agent_id
        self.mcp_servers = list(mcp_servers or [])
        self.timeouts = {"prompt": 600.0, "total_timeout": 720.0}
        if timeouts:
            self.timeouts.update(timeouts)
        self.model = model
        self.mode = mode or "readonly"
        self.session_id = None
        self.session_result = {"modes": {"available": ["read-only", "workspace-write"]}}
        self.model_applied = None
        self.on_drain = None
        self._turns = 0
        self._closed = False
        self._started = False
        self._frames = None
        self._frames_path = None
        self._overlay_path = None

    # ------------------------------------------------------------------ 路径
    def frames_path(self):
        from pathlib import Path
        base = None
        if self.events is not None and self.run_id:
            try:
                base = Path(self.events.mirror_path(self.run_id)).parent
            except Exception:  # noqa: BLE001
                base = None
        if base is None:
            base = Path(self.cwd) / ".dsh-runs" / str(self.run_id or "run")
        return base / "attempts" / str(self.attempt_id or "att") / "frames.jsonl"

    def _emit(self, event_type, payload):
        if self.events is None:
            return None
        return self.events.append(
            event_type, run_id=self.run_id, stage_id=self.stage_id,
            attempt_id=self.attempt_id, agent_id=self.agent_id,
            actor={"type": "harness", "id": self.harness}, payload=payload or {},
        )

    # ------------------------------------------------------------------ 生命周期
    def start(self):
        # 1) 密钥：没有 DEEPSEEK_API_KEY 就明确报错，不许假装能跑
        if not str(self.env.get(API_KEY_ENV) or "").strip():
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "DSH 缺少环境变量 %s：headless 关掉了账号与凭据插件，只能靠它；"
                "未设置时跑不了" % API_KEY_ENV,
                details={"missing_env": API_KEY_ENV},
            )
        # 2) 一次性驱动不支持 resume：需要多轮/续跑的直接拒绝
        if getattr(self, "requires_resume", False):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "DSH 只能跑一次性阶段：不支持 resume 语义",
                details={"harness": "dsh"},
            )
        # 3) 模式与参数先校验（danger-full-access 永不出现）
        _ = _mode_args(self.mode)
        self._binary = self._resolve_binary()
        path = self.frames_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        self._frames_path = path
        self._started = True
        return self

    def _resolve_binary(self):
        explicit = self.argv[0] if self.argv else "dsh"
        if os.path.sep in str(explicit):
            return str(explicit)
        found = shutil.which(str(explicit))
        if not found:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "找不到 dsh 可执行文件：%s（需要本机有 dsh）" % explicit,
                details={"binary": explicit},
            )
        return found

    def prompt(self, text):
        if self._closed:
            raise PlatformError(ErrorCategory.PRECONDITION_FAILED, "DSH 会话已关闭")
        if self._turns >= 1:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "DSH 只能跑一次性阶段：prompt 只能调用一次",
                details={"turns": self._turns},
            )
        self._turns += 1
        if self._overlay_path is None and self.mcp_servers:
            overlay = self.frames_path().parent / "dsh-mcp-overlay.json"
            overlay.parent.mkdir(parents=True, exist_ok=True)
            self._overlay_path = build_overlay(self.mcp_servers, overlay, cwd=self.cwd)
        argv = build_argv(self.mode, binary=self._binary, overlay_path=self._overlay_path,
                          prompt=text)
        self._emit("process.started", {"argv": argv, "cwd": self.cwd})
        self._emit("turn.started", {"summary": str(text)[:500], "chars": len(str(text))})
        try:
            proc = subprocess.run(argv, cwd=self.cwd, env=self.env, capture_output=True,
                                  text=True, timeout=float(self.timeouts.get("prompt") or 600.0))
        except subprocess.TimeoutExpired:
            self._emit("turn.failed", {"status": "timeout"})
            return DshTurn(status="timeout", error={"message": "dsh 超时"})
        except OSError as exc:
            raise PlatformError(ErrorCategory.IO_ERROR, "启动 dsh 失败：%s" % exc,
                                details={"argv": argv}) from exc

        chunks = []
        self._write_frames_line("out", {"argv": argv})
        for line in (proc.stdout or "").splitlines():
            spec = parse_event_line(line)
            if spec is None:
                if line.strip():
                    chunks.append(line.strip())
                continue
            if spec["type"] == "agent.text":
                chunks.append(spec["payload"].get("text") or "")
            self._emit(spec["type"], spec["payload"])
        self._emit("process.exited", {"code": proc.returncode, "reason": "exited"})
        answer = "\n".join(c for c in chunks if c).strip()
        if proc.returncode != 0:
            self._emit("turn.failed", {"status": "failed", "returncode": proc.returncode})
            return DshTurn(status="failed", text=answer,
                           error={"message": (proc.stderr or "")[-400:],
                                  "returncode": proc.returncode})
        self._emit("turn.completed", {"stopReason": "end_turn"})
        return DshTurn(status="completed", text=answer)

    def _write_frames_line(self, direction, obj):
        if self._frames is None and self._frames_path is not None:
            self._frames = open(self._frames_path, "a", encoding="utf-8")
        if self._frames is not None:
            try:
                self._frames.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                                               "dir": direction, "frame": obj},
                                              ensure_ascii=False) + "\n")
                self._frames.flush()
            except Exception:  # noqa: BLE001
                pass

    def set_mode(self, mode_id):
        """DSH 没有会话模式（模式由命令行开关决定），这是个空操作。

        工头的模式锁会调它并尝试还原 default；对 DSH 来说都不该抛错。
        """
        return None

    def cancel(self):
        return None

    def close(self):
        if self._closed:
            return
        self._closed = True
        if self._frames is not None:
            try:
                self._frames.close()
            except Exception:  # noqa: BLE001
                pass
            self._frames = None
