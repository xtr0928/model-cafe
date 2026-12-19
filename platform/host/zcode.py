#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZCode 专用驱动（M9-T1）：ZCode 不说 ACP，走自己的 v4 协议。

协议形状来源（不凭印象编）：
  - 主会话用 tests/probes/m9_zcode_round.py / m9_zcode_model_round.py 在真实
    ZCode 0.18.3 上实跑过（证据 tests/probes/logs/m9/zcode-round.json）；
  - Antumi 源码 reference/repos/antumi/packages/core/src/agents/zcode/zcode-app-server.ts。

要点：
- 起 zcode app-server --stdio；v4/command createSession → session/resume → v4/conversation/subscribe；
- 反向请求必须**显式应答**（回错误也行，拖着不答会重试到超时）：
    session/requestRuntimePreferences → 回 preferences 对象；
    其余（requestOfficialMcpAuthHeaders / session/readReplyLanguage /
    interaction/requestCredentialCipher / interaction/requestPermission …）→ 明确应答；
- 分片帧（kind=fragment + dataBase64）必须按序重组；缺片要报错，不许拿半截帧当完整帧；
- 选模型 createSession 时不许带；会话建立后用 switchModelConfig（thought 必给），
  accepted 不算数——要等更晚 revision 的 state 里 config.model 真的变了；
- 只用标准库，零依赖。
"""

from __future__ import annotations

import base64
import json
import os
import queue
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import dataclass, field

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import ErrorCategory, PlatformError  # noqa: E402

__all__ = ["ZCodeSession", "ZCodeTurn", "MODE_MAP", "RUNTIME_PREFS", "CLIENT_ID"]

CLIENT_ID = "model-cafe"
RUNTIME_PREFS = {
    "additionalDirectories": [],
    "nativeSearchEnhancementsEnabled": False,
    "toolSearchMode": "off",
    "memoryEnabled": False,
    "askUserQuestionAutoResolutionEnabled": False,
}
MODE_MAP = {
    "ask": "ask",
    "readonly": "readOnly",
    "plan": "plan",
    "edit": "acceptEdits",
    "auto": "auto",
    "bypass": "bypass",
}
ALLOWED_MODES = tuple(sorted(MODE_MAP.values()))
DEFAULT_THOUGHT = "max"


@dataclass
class ZCodeTurn:
    status: str
    text: str = ""
    session_id: str | None = None
    event_refs: list = field(default_factory=list)
    usage: dict | None = None
    error: dict | None = None
    stop_reason: str | None = None


def _dumps(obj):
    return json.dumps(obj, ensure_ascii=False)


class ZCodeSession:
    """一次 ZCode 会话。对外形状尽量与 AcpSession 对齐。"""

    def __init__(self, *, harness="zcode", argv=None, cwd, env=None, dialect=None,
                 permission_policy=None, events=None, run_id=None, stage_id=None,
                 attempt_id=None, agent_id=None, mcp_servers=None, timeouts=None,
                 model=None, mode=None, **kwargs):
        self.harness = harness
        self.argv = list(argv or ["zcode", "app-server", "--stdio"])
        self.cwd = str(cwd)
        self.env = dict(env if env is not None else os.environ)
        self.dialect = dialect
        self.permission_policy = permission_policy
        self.events = events
        self.run_id = run_id
        self.stage_id = stage_id
        self.attempt_id = attempt_id
        self.agent_id = agent_id
        self.mcp_servers = list(mcp_servers or [])
        self.timeouts = {"prompt": 600.0, "request": 40.0, "total_timeout": 720.0}
        if timeouts:
            self.timeouts.update(timeouts)
        self.model = model
        self.mode = mode or "ask"
        self.on_drain = None
        self.session_id = None
        self.model_applied = None
        self.session_result = None
        self.config_options = []
        self.revision = None

        self._proc = None
        self._pending = {}
        self._lock = threading.Lock()
        self._frames = None
        self._frames_path = None
        self._closed = False
        self._reverse = []
        self._text = []
        self._turn_states = []
        self._phases = []
        self._deltas = []
        self._fragments = {}
        self._fragment_errors = []
        self._done = threading.Event()
        self._turn_error = None
        self._usage = None
        self._model_selection = []
        self._event_refs = []
        self._stderr_tail = ""

    # ------------------------------------------------------------------ 帧日志
    def frames_path(self):
        from pathlib import Path
        base = None
        if self.events is not None and self.run_id:
            try:
                base = Path(self.events.mirror_path(self.run_id)).parent
            except Exception:  # noqa: BLE001
                base = None
        if base is None:
            base = Path(self.cwd) / ".zcode-runs" / str(self.run_id or "run")
        return base / "attempts" / str(self.attempt_id or "att") / "frames.jsonl"

    def _write_frame(self, direction, frame):
        if self._frames is None:
            return
        try:
            self._frames.write(_dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                                       "dir": direction, "frame": frame}) + "\n")
            self._frames.flush()
        except Exception:  # noqa: BLE001
            pass

    # ------------------------------------------------------------------ 事件
    def _emit(self, event_type, payload):
        if self.events is None:
            return None
        ev = self.events.append(
            event_type,
            run_id=self.run_id, stage_id=self.stage_id, attempt_id=self.attempt_id,
            agent_id=self.agent_id,
            actor={"type": "harness", "id": self.harness},
            payload=payload or {},
        )
        if ev is not None and getattr(ev, "seq", None) is not None:
            self._event_refs.append(ev.seq)
        return ev

    # ------------------------------------------------------------------ 进程
    def start(self):
        path = self.frames_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        self._frames_path = path
        self._frames = open(path, "a", encoding="utf-8")
        try:
            self._proc = subprocess.Popen(
                self.argv, cwd=self.cwd, env=self.env,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, bufsize=1,
            )
        except OSError as exc:
            raise PlatformError(
                ErrorCategory.IO_ERROR,
                "启动 ZCode 失败：%s" % exc,
                details={"argv": self.argv, "cwd": self.cwd},
            ) from exc
        threading.Thread(target=self._read_stdout, daemon=True).start()
        threading.Thread(target=self._read_stderr, daemon=True).start()
        self._emit("process.started", {"argv": list(self.argv), "cwd": self.cwd,
                                       "pid": getattr(self._proc, "pid", None)})

        # createSession：不许带模型（ZCode 4.1 会因为缺思考强度把整份配置连模式丢掉）
        config = {"mode": MODE_MAP.get(self.mode, "ask"), "planEnabled": False}
        payload = {
            "workspaceId": self.cwd,
            "config": config,
            "mcpServers": [self._zcode_mcp_server(item) for item in self.mcp_servers],
        }
        frame = self._command("createSession", payload, timeout=60.0)
        result = (frame or {}).get("result") or {}
        inner = result.get("result") if isinstance(result, dict) else None
        sid = inner.get("sessionId") if isinstance(inner, dict) else None
        if not sid:
            err = (frame or {}).get("error") or result
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "ZCode createSession 没拿到 sessionId：%s" % _dumps(err)[:600],
                details={"frame": frame},
            )
        self.session_id = sid

        # session/resume：拿 settings.model（当前模型，不许假设）
        resume = self._request("session/resume", {
            "sessionId": sid,
            "workspace": {"workspaceKey": self.cwd, "workspacePath": self.cwd},
            "mcpServers": [],
        }, timeout=self.timeouts["request"])
        settings = ((resume or {}).get("result") or {}).get("settings") or {}
        model_info = settings.get("model") if isinstance(settings, dict) else {}
        current = None
        if isinstance(model_info, dict):
            cur = model_info.get("current")
            if isinstance(cur, dict):
                current = cur.get("ref") or cur.get("model") or cur.get("label")
            elif isinstance(cur, str):
                current = cur
        self.session_result = {
            "sessionId": sid,
            "model": {"current": current, "available": (model_info or {}).get("available")},
        }

        # 订阅会话帧
        self._request("v4/conversation/subscribe", {
            "topic": "conversation/%s" % sid,
            "connectionId": CLIENT_ID,
            "clientMode": "desktop-continuous",
            "workspace": {"workspaceKey": self.cwd, "workspacePath": self.cwd},
        }, timeout=self.timeouts["request"])

        # 按绑定设模型（accepted 不算数，要等 state 里 config.model 变）
        if self.model:
            self._switch_model(self.model)

        self._emit("acp.session.created", {
            "session_id": sid,
            "model_requested": self.model,
            "model_applied": self.model_applied,
            "modes": {"available": list(ALLOWED_MODES)},
        })
        return self

    @staticmethod
    def _zcode_mcp_server(item):
        """runner 给的是 {name, command, args, env:{k:v}}；ZCode 要 env 数组。"""
        if not isinstance(item, dict):
            return item
        env = item.get("env")
        if isinstance(env, dict):
            env = [{"name": str(k), "value": str(v)} for k, v in env.items()]
        elif not isinstance(env, list):
            env = []
        return {
            "name": item.get("name"),
            "command": item.get("command"),
            "args": list(item.get("args") or []),
            "env": env,
        }

    def _switch_model(self, target):
        """switchModelConfig：thought 必给；accepted 不等于生效，要等 state 变。"""
        if not self.session_id:
            raise PlatformError(ErrorCategory.PRECONDITION_FAILED, "ZCode 会话还没建立")
        provider = None
        model_name = target
        if "/" in str(target):
            model_name = str(target)
        payload = {"provider": provider, "model": model_name, "thought": DEFAULT_THOUGHT}
        frame = self._command("switchModelConfig", payload, timeout=self.timeouts["request"],
                              extra={"baseRevision": self.revision or 0})
        result = (frame or {}).get("result") or {}
        status = result.get("status") if isinstance(result, dict) else None
        if status != "accepted":
            raise PlatformError(
                ErrorCategory.MODEL_ERROR,
                "ZCode 切模型没被接受：%s" % _dumps((frame or {}).get("error") or result)[:400],
                details={"requested_model": target, "frame": frame},
            )
        # accepted 不等于生效：要等更晚 revision 的 state 里 config.model 真的变成目标值。
        deadline = time.time() + 5.0
        while time.time() < deadline and self.model_applied != model_name:
            time.sleep(0.05)
        if self.model_applied != model_name:
            raise PlatformError(
                ErrorCategory.MODEL_ERROR,
                "ZCode 接受了切模型但没有生效：请求 %r，实际 %r" % (model_name, self.model_applied),
                details={"requested_model": target, "applied_model": self.model_applied},
            )

    # ------------------------------------------------------------------ 读写帧
    def _send(self, obj):
        with self._lock:
            proc = self._proc
        if proc is None or proc.stdin is None:
            return
        try:
            proc.stdin.write(_dumps(obj) + "\n")
            proc.stdin.flush()
            self._write_frame("out", obj)
        except (BrokenPipeError, ValueError, OSError):
            pass

    def _request(self, method, params, timeout=40.0):
        rid = "req-%s" % uuid.uuid4().hex[:12]
        box = queue.Queue()
        with self._lock:
            self._pending[rid] = box
        self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        try:
            return box.get(timeout=timeout)
        except queue.Empty:
            with self._lock:
                self._pending.pop(rid, None)
            raise PlatformError(
                ErrorCategory.TIMEOUT,
                "ZCode 请求超时：%s（%.0fs）" % (method, timeout),
                details={"method": method},
            )

    def _command(self, ctype, payload, timeout=40.0, extra=None):
        params = {
            "commandId": str(uuid.uuid4()),
            "clientId": CLIENT_ID,
            "sessionId": self.session_id,
            "type": ctype,
            "payload": payload,
            "issuedAt": int(time.time() * 1000),
        }
        if extra:
            params.update(extra)
        return self._request("v4/command", params, timeout=timeout)

    def _read_stderr(self):
        proc = self._proc
        if proc is None or proc.stderr is None:
            return
        try:
            for line in proc.stderr:
                self._stderr_tail = (self._stderr_tail + line)[-2000:]
        except Exception:  # noqa: BLE001
            pass

    def _read_stdout(self):
        proc = self._proc
        if proc is None or proc.stdout is None:
            return
        try:
            for line in proc.stdout:
                line = line.strip()
                if not line:
                    continue
                try:
                    frame = json.loads(line)
                except ValueError:
                    continue
                self._write_frame("in", frame)
                if not isinstance(frame, dict):
                    continue
                if frame.get("id") is not None and frame.get("method"):
                    self._handle_reverse(frame)
                elif frame.get("id") is not None:
                    with self._lock:
                        box = self._pending.pop(str(frame["id"]), None)
                    if box is not None:
                        box.put(frame)
                else:
                    self._handle_notification(frame)
        finally:
            self._done.set()
            with self._lock:
                pending = list(self._pending.values())
            for box in pending:
                box.put({"error": {"code": -1, "message": "ZCode 进程已退出"}})

    def _handle_reverse(self, frame):
        method = frame.get("method")
        self._reverse.append(str(method))
        params = frame.get("params") or {}
        if method == "session/requestRuntimePreferences":
            self._send({"jsonrpc": "2.0", "id": frame["id"], "result": dict(RUNTIME_PREFS)})
            return
        if method == "interaction/requestPermission":
            self._answer_permission(frame, params)
            return
        # 其余一律明确回错误（不拖着不答）
        self._send({
            "jsonrpc": "2.0", "id": frame["id"],
            "error": {"code": -32601, "message": "model-cafe 不接管这个方法: %s" % method},
        })

    def _answer_permission(self, frame, params):
        decision = None
        if self.permission_policy is not None:
            try:
                decision = self.permission_policy(params)
            except Exception:  # noqa: BLE001 - 裁决出错按拒绝
                decision = None
        allowed = False
        if isinstance(decision, dict):
            outcome = decision.get("outcome")
            if isinstance(outcome, dict):
                allowed = outcome.get("outcome") == "selected"
            elif isinstance(outcome, str):
                allowed = outcome == "selected"
        elif isinstance(decision, str):
            allowed = decision == "selected"
        result = {"outcome": {"outcome": "selected"}} if allowed else {"outcome": {"outcome": "cancelled"}}
        self._send({"jsonrpc": "2.0", "id": frame["id"], "result": result})

    def _handle_notification(self, frame):
        method = frame.get("method")
        if method != "v4/conversation/frame":
            return
        params = frame.get("params") or {}
        kind = params.get("kind")
        if kind == "fragment":
            self._handle_fragment(params)
            return
        inner = params.get("frame") if isinstance(params.get("frame"), dict) else params
        self._consume_conversation_frame(inner)

    def _handle_fragment(self, params):
        """分片重组：按 fragmentId 分组、按 index 排序；缺片要报错。"""
        fid = params.get("fragmentId") or params.get("id") or params.get("key")
        total = params.get("total")
        index = params.get("index")
        blob = params.get("dataBase64")
        if fid is None or total is None or index is None or blob is None:
            self._fragment_errors.append("分片字段不全：%s" % _dumps(params)[:200])
            return
        slot = self._fragments.setdefault(str(fid), {"total": int(total), "parts": {}})
        slot["total"] = int(total)
        slot["parts"][int(index)] = blob
        if len(slot["parts"]) < slot["total"]:
            return
        if len(slot["parts"]) != slot["total"]:
            self._fragment_errors.append("分片数不一致：%s" % fid)
            return
        data = ""
        for i in range(slot["total"]):
            data += slot["parts"].get(i, "")
        del self._fragments[str(fid)]
        try:
            raw = base64.b64decode(data).decode("utf-8")
            inner = json.loads(raw)
        except Exception as exc:  # noqa: BLE001
            self._fragment_errors.append("分片重组失败：%s" % exc)
            return
        self._consume_conversation_frame(inner)

    def _consume_conversation_frame(self, inner):
        if not isinstance(inner, dict):
            return
        payload = inner.get("payload") if isinstance(inner.get("payload"), dict) else inner
        deltas = payload.get("deltas") if isinstance(payload, dict) else None
        if isinstance(deltas, list):
            for op in deltas:
                if not isinstance(op, dict):
                    continue
                self._deltas.append(op)
                row = op.get("row")
                if isinstance(row, dict):
                    if row.get("kind") == "turnHeader":
                        state = row.get("state")
                        if isinstance(state, str):
                            self._turn_states.append(state)
                            if state.startswith("completed"):
                                self._done.set()
                    if str(row.get("kind") or "").lower().startswith("tool"):
                        self._usage = self._usage  # tool row，无副作用
                patch = op.get("patch")
                if isinstance(patch, dict):
                    control = patch.get("control")
                    if isinstance(control, dict) and control.get("phase"):
                        self._phases.append(control["phase"])
                        if str(control["phase"]).startswith("completed"):
                            self._done.set()
                    cfg = patch.get("config")
                    if isinstance(cfg, dict) and cfg.get("model"):
                        self.model_applied = cfg.get("model")
        # 文本内容：deltas 里 row 带 text 的、或 payload 带 text/chunks
        text = payload.get("text") if isinstance(payload, dict) else None
        if isinstance(text, str):
            self._text.append(text)

    def _collect_text(self):
        # 尽量把 deltas 里的文本片段拼起来
        chunks = []
        for op in self._deltas:
            row = op.get("row") if isinstance(op, dict) else None
            if isinstance(row, dict):
                for key in ("text", "delta", "content"):
                    value = row.get(key)
                    if isinstance(value, str) and value:
                        chunks.append(value)
        for item in self._text:
            chunks.append(item)
        return "".join(chunks)

    # ------------------------------------------------------------------ 一轮
    def prompt(self, text):
        if self._closed:
            raise PlatformError(ErrorCategory.PRECONDITION_FAILED, "ZCode 会话已关闭")
        if not self.session_id:
            raise PlatformError(ErrorCategory.PRECONDITION_FAILED, "ZCode 会话还没启动")
        self._text = []
        self._deltas = []
        self._turn_states = []
        self._phases = []
        self._fragment_errors = []
        self._done.clear()
        self._event_refs = []
        self._emit("turn.started", {"summary": str(text)[:500], "chars": len(str(text))})
        self._command("sendText", {"text": str(text)}, timeout=self.timeouts["request"])
        timeout = float(self.timeouts.get("prompt") or 600.0)
        finished = self._done.wait(timeout=timeout)
        status = "completed"
        if not finished:
            status = "timeout"
        else:
            states = [s for s in self._turn_states if isinstance(s, str)]
            if any(s.startswith("completedError") or s.startswith("completedFailure")
                   for s in states):
                status = "failed"
            elif any(s.startswith("cancelled") for s in states):
                status = "cancelled"
        if self._fragments:
            self._fragment_errors.append("有分片没到齐：%s" % ", ".join(sorted(self._fragments)))
        if self._fragment_errors:
            self._emit("turn.failed", {"error": {"message": "分片重组失败"},
                                       "status": "failed"})
            raise PlatformError(
                ErrorCategory.PROTOCOL_ERROR,
                "ZCode 帧分片重组失败：%s" % "；".join(self._fragment_errors[:3]),
                details={"fragment_errors": list(self._fragment_errors)},
            )
        answer = self._collect_text()
        if status == "completed":
            self._emit("turn.completed", {"stopReason": "end_turn", "usage": self._usage})
        else:
            self._emit("turn.failed", {"status": status})
        return ZCodeTurn(status=status, text=answer, session_id=self.session_id,
                         event_refs=list(self._event_refs), usage=self._usage)

    def set_mode(self, mode_id):
        """切会话模式。形状按源码写，**未实测**（M9 契约第 3 节）。"""
        target = MODE_MAP.get(str(mode_id), str(mode_id))
        frame = self._command("switchCollaborationMode", {"mode": target},
                              timeout=self.timeouts["request"],
                              extra={"baseRevision": self.revision or 0})
        result = (frame or {}).get("result") or {}
        status = result.get("status") if isinstance(result, dict) else None
        if status not in (None, "accepted"):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "ZCode 切模式没被接受：%s" % _dumps((frame or {}).get("error") or result)[:300],
                details={"mode": target, "frame": frame},
            )

    def cancel(self):
        try:
            self._send({"jsonrpc": "2.0", "method": "session/cancel",
                        "params": {"sessionId": self.session_id}})
        except Exception:  # noqa: BLE001
            pass

    def close(self):
        if self._closed:
            return
        self._closed = True
        proc = self._proc
        if proc is not None:
            try:
                if proc.stdin:
                    proc.stdin.close()
            except Exception:  # noqa: BLE001
                pass
            try:
                proc.terminate()
                proc.wait(timeout=5)
            except Exception:  # noqa: BLE001
                try:
                    proc.kill()
                except Exception:  # noqa: BLE001
                    pass
        if self._frames is not None:
            try:
                self._frames.close()
            except Exception:  # noqa: BLE001
                pass
            self._frames = None
        self._emit("process.exited", {"code": getattr(proc, "returncode", None),
                                      "reason": "closed"})
