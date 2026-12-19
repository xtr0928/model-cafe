#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ACP 驱动：会话、事件落盘、原始帧日志区（契约第 9.1 节）。

平台在 ACP 里是客户端（client），harness 是服务端（agent）：

- 发 initialize / session/new / session/prompt / session/cancel / session/set_mode；
- 收 session/update 通知，转成平台事件；
- 接管三类反向请求：session/request_permission、fs/read_text_file、
  fs/write_text_file。没接管的反向请求一律回 -32601，不让对端挂住。

线程约定（重要）：
EventStore 的 sqlite 连接只在创建它的线程里用（标准库默认 check_same_thread），
所以所有事件落盘都发生在调用方线程。Peer 的泵线程收到通知或反向请求时，
只把活儿塞进内部队列，由调用方线程在等待响应的间隙 drain 出来落盘。
反向请求的应答在泵线程里立刻发出去，绝不等待调用方线程，避免互相等死。

只用标准库，零依赖。
"""

from __future__ import annotations

import inspect
import json
import os
import queue
import re
import sys
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

# 导入约定：platform/ 放进 sys.path 后按 core.errors / host.proc 导入。
# platform/ 自己不带 __init__.py，这里把它的父目录（即 platform/ 本身）
# 补进 sys.path，保证本文件被单独导入时也能找到 core 与 host。
_HERE = Path(__file__).resolve().parent
_PLATFORM_DIR = str(_HERE.parent)
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import redact  # noqa: E402
from host.jsonrpc import Peer, classify_error  # noqa: E402
from host.proc import ProcHost  # noqa: E402

__all__ = [
    "AcpSession",
    "TurnResult",
    "DEFAULT_TIMEOUTS",
    "PERMISSION_METHOD",
    "FS_READ_METHOD",
    "FS_WRITE_METHOD",
    "DENY_ALL",
    "CONFIG_ID_MODEL",
]

#: 平台接管的三类反向请求。
PERMISSION_METHOD = "session/request_permission"
FS_READ_METHOD = "fs/read_text_file"
FS_WRITE_METHOD = "fs/write_text_file"

#: 模型这个会话配置项的 configId（ACP 里模型的 category 也是 "model"）。
#: 实测见 tests/probes/logs/m7/kimi-config-option-probe.json（Kimi 2.10.0）。
CONFIG_ID_MODEL = "model"

#: 默认超时（秒）。timeouts 参数可以逐项覆盖。
DEFAULT_TIMEOUTS = {
    "start_timeout": 30.0,
    "first_event_timeout": 30.0,
    "idle_timeout": 300.0,
    "total_timeout": 1200.0,
    "initialize": 60.0,
    "session_new": 60.0,
    "prompt": 900.0,
    "request": 60.0,
}

#: M2 默认权限策略：一律拒绝（回 outcome.cancelled）。
DENY_ALL = "deny_all"

_UNSAFE_COMPONENT_RE = re.compile(r"[^A-Za-z0-9._\-]")


def _safe_component(name) -> str:
    """把 run_id / attempt_id 变成安全的单层目录名。"""
    if name is None or name == "":
        return "_platform"
    safe = _UNSAFE_COMPONENT_RE.sub("_", str(name))
    if safe in ("", ".", ".."):
        return "_platform"
    return safe


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _peer_error_text(message, data) -> str:
    """把对端报错的正文拼成一段文本（给 classify_error 用）。

    有些 harness 把正文塞在 error.data 里（例如 Kimi 的 data.details），
    只看顶层 message 会漏掉额度／认证的关键词，所以两处都收。
    """
    parts = []
    if isinstance(message, str) and message.strip():
        parts.append(message.strip())
    if isinstance(data, dict):
        for key in ("details", "message", "reason"):
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                parts.append(value.strip())
        try:
            parts.append(json.dumps(data, ensure_ascii=False))
        except (TypeError, ValueError):
            pass
    elif isinstance(data, str) and data.strip():
        parts.append(data.strip())
    return " ".join(parts)


@dataclass
class TurnResult:
    """一轮提示词的结果。"""

    status: str            # completed / cancelled / failed / timeout
    text: str
    session_id: str
    event_refs: list = field(default_factory=list)   # 本轮相关事件的 seq
    usage: dict | None = None
    error: dict | None = None                          # PlatformError.to_dict()

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "text": self.text,
            "session_id": self.session_id,
            "event_refs": list(self.event_refs),
            "usage": self.usage,
            "error": self.error,
        }


class _FrameLog:
    """原始协议帧日志区：只追加，写盘前脱敏。"""

    def __init__(self, path):
        self.path = Path(path)
        self._lock = threading.Lock()
        self._fh = None
        self._failed = False

    def open(self):
        if self._fh is not None:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.chmod(self.path.parent, 0o700)
            except OSError:
                pass
            fd = os.open(str(self.path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            self._fh = os.fdopen(fd, "a", encoding="utf-8")
        except OSError:
            self._failed = True
            self._fh = None

    def write(self, direction, frame):
        if self._fh is None:
            return
        record = {"ts": _now_iso(), "dir": direction, "frame": redact(frame)}
        try:
            line = json.dumps(record, ensure_ascii=False, default=str)
        except (TypeError, ValueError):
            return
        with self._lock:
            try:
                self._fh.write(line + "\n")
                self._fh.flush()
            except (OSError, ValueError):
                self._failed = True

    def close(self):
        with self._lock:
            if self._fh is None:
                return
            try:
                self._fh.flush()
                self._fh.close()
            except (OSError, ValueError):
                pass
            self._fh = None


class _TracingHost(ProcHost):
    """ProcHost 加一层出站帧记账。"""

    def __init__(self, *args, on_send=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._on_send = on_send

    def send(self, obj):
        if self._on_send is not None:
            try:
                self._on_send(obj)
            except Exception:
                pass
        super().send(obj)


class AcpSession:
    """一个 harness 进程上的 ACP 会话。"""

    def __init__(
        self,
        *,
        harness,
        argv,
        cwd,
        env,
        dialect,
        events,
        run_id,
        stage_id=None,
        attempt_id,
        agent_id,
        mcp_servers=None,
        permission_policy=None,
        timeouts=None,
        model=None,
    ):
        self.harness = harness
        self.argv = list(argv)
        self.cwd = str(cwd)
        self.env = dict(env)
        self.dialect = dialect
        self.events = events
        self.run_id = run_id
        self.stage_id = stage_id
        self.attempt_id = attempt_id
        self.agent_id = agent_id
        self.mcp_servers = list(mcp_servers or [])
        self.permission_policy = permission_policy
        self.timeouts = dict(DEFAULT_TIMEOUTS)
        if timeouts:
            self.timeouts.update(timeouts)
        #: 绑定里要用的模型（M7-T6）。给了就在 session/new 之后真的设上去；
        #: 设不上就让这一轮失败，不许拿默认模型顶替（硬约束：不许静默降级）。
        self.model = str(model).strip() if isinstance(model, str) and model.strip() else None

        # 平台侧的回调钩子。M2 没有实测到 elicitation / plan 的协议方法，
        # 所以 on_question 与 on_plan 只是占位，不绑定任何方法名。
        self.on_permission = None
        self.on_question = None
        self.on_plan = None

        self.session_id = None
        self.initialize_result = None
        self.session_result = None
        #: session/new 回来的 configOptions（设完模型后按对端的响应更新）。
        self.config_options = None
        #: 实际生效的模型（M7-T6）。没绑模型时取 configOptions 的当前值。
        self._model_applied = None

        self._host = None
        self._peer = None
        self._pgid = None
        self._started = False
        self._closed = False
        self._exited_logged = False
        self._cancel_requested = False

        self._queue = queue.Queue()
        self._queue_lock = threading.Lock()
        self._text_buffer = []
        self._usage = None
        self._turn_refs = None
        self._turn_status = None
        self._stop_reason = None

        self._frames = None

    # ------------------------------------------------------------------ 路径

    def frames_path(self) -> Path:
        """原始帧日志路径：data_dir/runs/<run_id>/attempts/<attempt_id>/frames.jsonl。

        目录从事件镜像的同一份 run 目录推出来，保证两者落在同一个 run 下。
        """
        run_dir = Path(self.events.mirror_path(self.run_id)).parent
        return run_dir / "attempts" / _safe_component(self.attempt_id) / "frames.jsonl"

    @property
    def events_path(self) -> Path:
        """本 run 的事件镜像路径。"""
        return Path(self.events.mirror_path(self.run_id))

    @property
    def model_applied(self):
        """实际生效的模型（M7-T6，只读）。

        绑了模型：session/set_config_option 设成功、且对端回报的 currentValue
        与请求值一致时的那个值。没绑模型：握手 configOptions 里的当前值
        （取不到就是 None）。**取不到就是 None，不许拿请求值冒充。**
        """
        return self._model_applied

    # ------------------------------------------------------------------ 生命周期

    def start(self) -> None:
        """起进程、initialize、session/new。"""
        if self._started:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "会话已经启动过",
                details={"harness": self.harness},
            )

        self._frames = _FrameLog(self.frames_path())
        self._frames.open()

        host = _TracingHost(
            self.argv,
            cwd=self.cwd,
            env=self.env,
            start_timeout=self.timeouts["start_timeout"],
            first_event_timeout=self.timeouts["first_event_timeout"],
            idle_timeout=self.timeouts["idle_timeout"],
            total_timeout=self.timeouts["total_timeout"],
            on_frame=self._on_inbound_frame,
            on_send=self._on_outbound_frame,
        )
        self._host = host
        try:
            host.start()
        except OSError as exc:
            raise PlatformError(
                ErrorCategory.IO_ERROR,
                "启动 harness 失败：%s" % exc,
                details={"argv": self.argv, "cwd": self.cwd},
            ) from exc

        try:
            self._pgid = os.getpgid(host.pid)
        except OSError:
            self._pgid = None

        self._emit(
            "process.started",
            {"argv": list(self.argv), "cwd": self.cwd, "pid": host.pid},
        )

        self._peer = Peer(
            host,
            on_notification=self._on_notification,
            on_request=self._on_request,
            request_timeout=self.timeouts["request"],
        )

        try:
            result = self._request(
                "initialize",
                self.dialect.initialize_params(),
                timeout=self.timeouts["initialize"],
            )
        except PlatformError as exc:
            self._emit("error.raised", {"stage": "initialize", "error": exc.to_dict()})
            raise
        self.initialize_result = result
        self._emit("acp.initialize.completed", self._initialize_payload(result))

        try:
            result = self._request(
                "session/new",
                self.dialect.session_new_params(self.cwd, self.mcp_servers),
                timeout=self.timeouts["session_new"],
            )
        except PlatformError as exc:
            self._emit("error.raised", {"stage": "session/new", "error": exc.to_dict()})
            raise
        self.session_result = result
        self.session_id = result.get("sessionId") if isinstance(result, dict) else None
        if isinstance(result, dict):
            self.config_options = result.get("configOptions")
        # M7-T6：绑了模型就真的设到会话上。设不上 → 这一轮失败并留痕，
        # 不许拿对端的默认模型顶替（不许静默降级）。事件在 acp.session.created 之前落。
        try:
            self._apply_model()
            self._apply_startup_config()
        except PlatformError as exc:
            self._emit(
                "error.raised",
                {"stage": "session/set_config_option", "error": exc.to_dict()},
            )
            raise
        self._emit("acp.session.created", self._session_payload(result))

        self._started = True

    def close(self) -> None:
        """幂等关闭：终止整个进程组，确认进程组已退出。"""
        if self._closed:
            return
        self._closed = True

        peer = self._peer
        if peer is not None:
            try:
                peer.close()
            except Exception:
                pass

        host = self._host
        exit_info = None
        if host is not None:
            try:
                exit_info = host.close()
            except Exception:
                exit_info = host.exit
            self._wait_group_gone()

        self._drain()
        self._log_process_exited(exit_info)
        if self._frames is not None:
            self._frames.close()

    # ------------------------------------------------------------------ 一轮

    def prompt(self, text) -> TurnResult:
        """发一轮提示词，等结果，收集文本与事件。"""
        if not self._started or self._peer is None:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "会话还没启动",
                details={"harness": self.harness},
            )

        # 上一轮之后可能还有零星通知。先把它们落盘，但不归到这一轮。
        self._drain()

        self._cancel_requested = False
        self._text_buffer = []
        self._usage = None
        self._turn_refs = []
        self._turn_status = None
        self._stop_reason = None

        self._emit("turn.started", {"summary": str(text)[:500], "chars": len(str(text))})

        params = self.dialect.prompt_params(self.session_id, text)
        try:
            result = self._request(
                "session/prompt",
                params,
                timeout=self.timeouts["prompt"],
                settle=True,
            )
        except PlatformError as exc:
            status = "timeout" if exc.category == ErrorCategory.TIMEOUT else "failed"
            if exc.category == ErrorCategory.CANCELLED:
                status = "cancelled"
            self._emit("turn.failed", {"error": exc.to_dict(), "status": status})
            self._turn_status = status
            refs = list(self._turn_refs or [])
            self._turn_refs = None
            return TurnResult(
                status=status,
                text=self._joined_text(),
                session_id=self.session_id,
                event_refs=refs,
                usage=None,
                error=exc.to_dict(),
            )

        stop_reason = result.get("stopReason") if isinstance(result, dict) else None
        self._stop_reason = stop_reason
        usage = result.get("usage") if isinstance(result, dict) else None
        if not isinstance(usage, dict) or not usage:
            # session/prompt 结果里没有 usage 时，用 session/update 的用量更新兜底。
            usage = self._usage

        status = self._map_stop_reason(stop_reason)
        if status == "completed":
            self._emit("turn.completed", {"stopReason": stop_reason, "usage": usage})
        elif status == "cancelled":
            self._emit("turn.cancelled", {"stopReason": stop_reason})
        else:
            self._emit(
                "turn.failed",
                {"stopReason": stop_reason, "status": status},
            )
        self._turn_status = status

        refs = list(self._turn_refs or [])
        # 本轮结束：之后落的事件不再算进这一轮。
        self._turn_refs = None

        return TurnResult(
            status=status,
            text=self._joined_text(),
            session_id=self.session_id,
            event_refs=refs,
            usage=usage,
            error=None,
        )

    def cancel(self) -> None:
        """请求中止当前轮。

        TODO(未验证)：Kimi 上的 session/cancel 形状没实测过，
        这里按 ACP 通用形状发通知（通知不等待响应，避免对端不回就挂住）。
        """
        if not self._started or self._peer is None:
            return
        self._cancel_requested = True
        try:
            self._peer.notify("session/cancel", self.dialect.cancel_params(self.session_id))
        except Exception:
            pass

    def set_mode(self, mode) -> None:
        """切换会话模式。

        TODO(未验证)：Kimi 上的 session/set_mode 形状没实测过，
        这里按 ACP 通用形状发请求。
        """
        if not self._started or self._peer is None:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "会话还没启动",
                details={"harness": self.harness},
            )
        self._request(
            "session/set_mode",
            self.dialect.set_mode_params(self.session_id, mode),
            timeout=self.timeouts["request"],
        )

    # ------------------------------------------------------------------ 模型（M7-T6）

    @staticmethod
    def _config_option_items(config_options):
        """把 configOptions 整成条目列表（list 或 dict 都认）。"""
        if isinstance(config_options, list):
            return [item for item in config_options if isinstance(item, dict)]
        if isinstance(config_options, dict):
            items = []
            for key, value in config_options.items():
                if not isinstance(value, dict):
                    continue
                item = dict(value)
                item.setdefault("id", key)
                items.append(item)
            return items
        return []

    @classmethod
    def _find_model_option(cls, config_options):
        """找模型那个配置项（category == "model" 或 id == "model"）；没有就是 None。

        实测形状（Kimi 2.10.0）：
            {"type": "select", "id": "model", "name": "Model", "category": "model",
             "currentValue": "kimi-code/k3.1-pro", "options": [...]}
        """
        for item in cls._config_option_items(config_options):
            for key in ("category", "id"):
                value = item.get(key)
                if isinstance(value, str) and value.strip().lower() == CONFIG_ID_MODEL:
                    return item
        return None

    @classmethod
    def _current_model_value(cls, config_options):
        """模型配置项的当前值；取不到就是 None。"""
        item = cls._find_model_option(config_options)
        if item is None:
            return None
        for key in ("currentValue", "value", "current", "default"):
            value = item.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        return None

    def _model_config_params(self, value):
        """问 dialect 要 session/set_config_option 的参数形状。

        dialect 之间的签名不统一：基类与 Kimi 是
        (session_id, config_id, value, type=None)，MCode 那份是
        (session_id, mode=None)（只管 permissionMode，不是模型）。所以这里按签名
        判断：认不出模型形状就明确失败，不许瞎发一个请求。
        """
        method = getattr(self.dialect, "set_config_option_params", None)
        if method is None:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "这个 harness 的 dialect 没有 set_config_option_params，设不了模型",
                details={
                    "failure_reason": "model_config_option_unsupported",
                    "harness": self.harness,
                    "requested_model": value,
                },
            )
        try:
            signature = inspect.signature(method)
        except (TypeError, ValueError):
            signature = None
        parameters = list(signature.parameters.values()) if signature is not None else []
        names = {item.name for item in parameters}
        varargs = any(
            item.kind in (item.VAR_POSITIONAL, item.VAR_KEYWORD) for item in parameters
        )
        if names and not varargs and not ({"config_id", "value"} & names):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "这个 harness 的 dialect 的 set_config_option_params 不支持模型配置项"
                "（只支持别的配置档），设不了模型",
                details={
                    "failure_reason": "model_config_option_unsupported",
                    "harness": self.harness,
                    "requested_model": value,
                    "params": sorted(names),
                },
            )
        return method(self.session_id, CONFIG_ID_MODEL, value)

    def _apply_model(self):
        """把绑定里的模型真的设到这个会话上（M7-T6）。

        - 没绑模型：什么都不发，只观察 configOptions 里的当前值。
        - 绑了模型：握手拿到的 configOptions 里必须有模型项；没有就明确失败
          （这个 harness 不暴露模型配置项），不许拿默认模型顶替。
        - 设完必须校验：响应里模型项的 currentValue 要等于请求值，不等就失败。
        """
        requested = self.model
        if not requested:
            self._model_applied = self._current_model_value(self.config_options)
            return

        option = self._find_model_option(self.config_options)
        if option is None:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "这个 harness 不暴露模型配置项（session/new 的 configOptions 里没有模型项），"
                "绑定里的模型 %r 设不上去" % (requested,),
                details={
                    "failure_reason": "model_config_option_missing",
                    "harness": self.harness,
                    "requested_model": requested,
                    "config_ids": [
                        str(item.get("id") or item.get("category") or "")
                        for item in self._config_option_items(self.config_options)
                    ],
                    "note": "这个 harness 不暴露模型配置项",
                },
            )

        params = self._model_config_params(requested)
        try:
            result = self._request(
                "session/set_config_option",
                params,
                timeout=self.timeouts["request"],
            )
        except PlatformError as exc:
            raise self._config_option_error(exc, params) from exc

        options = result.get("configOptions") if isinstance(result, dict) else None
        if options is not None:
            self.config_options = options
        applied = self._current_model_value(self.config_options)
        if applied != requested:
            raise PlatformError(
                ErrorCategory.MODEL_ERROR,
                "模型没有真的生效：请求 %r，实际生效 %r" % (requested, applied),
                details={
                    "failure_reason": "model_not_applied",
                    "harness": self.harness,
                    "requested_model": requested,
                    "applied_model": applied,
                    # 对端没回 configOptions 就没法校验生效值（保守判失败）。
                    "response_has_config_options": options is not None,
                    "params": dict(params),
                },
            )
        self._model_applied = applied

    def _apply_startup_config(self):
        """按 dialect 要求在握手后显式下发启动配置（M9：MCode 的 permissionMode）。

        MCode 实测不认 session/new 里的 configOptions 字段，必须单独发
        session/set_config_option；设完校验响应里的 currentValue 等于请求值，
        不等就明确失败（不许假装已经设上了）。
        """
        getter = getattr(self.dialect, "startup_config_params", None)
        if not callable(getter):
            return
        requests = getter(self.session_id) or []
        for params in requests:
            if not isinstance(params, dict):
                continue
            try:
                result = self._request(
                    "session/set_config_option",
                    params,
                    timeout=self.timeouts["request"],
                )
            except PlatformError as exc:
                details = dict(exc.details or {})
                details.update({
                    "failure_reason": "startup_config_option_failed",
                    "harness": self.harness,
                    "config_id": params.get("configId"),
                    "params": dict(params),
                })
                raise PlatformError(exc.category, exc.message, details=details) from exc
            options = result.get("configOptions") if isinstance(result, dict) else None
            if options is not None:
                self.config_options = options
            config_id = params.get("configId")
            expected = params.get("value")
            applied = None
            for item in self._config_option_items(self.config_options):
                if item.get("id") == config_id or item.get("category") == config_id:
                    applied = item.get("currentValue")
                    break
            if applied != expected:
                raise PlatformError(
                    ErrorCategory.PRECONDITION_FAILED,
                    "启动配置没有真的生效：%s 请求 %r，实际 %r"
                    % (config_id, expected, applied),
                    details={
                        "failure_reason": "startup_config_not_applied",
                        "harness": self.harness,
                        "config_id": config_id,
                        "requested_value": expected,
                        "applied_value": applied,
                        "response_has_config_options": options is not None,
                    },
                )

    def _config_option_error(self, exc, params):
        """把 session/set_config_option 的失败整成平台错误。

        类别沿用 host/jsonrpc.py 的 classify_error（额度／限流 → USAGE_LIMIT，
        认证 → AUTH_FAILED，其余 → MODEL_ERROR），**不许一律 MODEL_ERROR**：
        工头只在 usage_limit 时落 provider.exhausted，归错类就永远不留痕。
        对端原话（Kimi 实测会回 Model "xxx" is not configured in config.toml.）
        一并带进 details。
        """
        details = dict(exc.details or {})
        peer_message = str(details.get("message") or exc.message or "")
        peer_data = details.get("data")
        peer_details = None
        if isinstance(peer_data, dict):
            for key in ("details", "message", "reason"):
                value = peer_data.get(key)
                if isinstance(value, str) and value.strip():
                    peer_details = value
                    break
        peer_text = _peer_error_text(peer_message, peer_data)
        category = exc.category
        if category == ErrorCategory.MODEL_ERROR:
            # 对端把正文塞在 data 里时按正文再归一次（额度耗尽常是这样）。
            reclassified = classify_error(details.get("code"), peer_text)
            if reclassified != ErrorCategory.MODEL_ERROR:
                category = reclassified
        details.update(
            {
                "failure_reason": "model_config_option_failed",
                "config_id": CONFIG_ID_MODEL,
                "requested_model": self.model,
                "params": dict(params),
                "peer_message": peer_message,
                "peer_details": peer_details,
                "peer_text": peer_text,
            }
        )
        if peer_data is not None:
            details["peer_data"] = peer_data
        return PlatformError(category, exc.message, details=details)


    # ------------------------------------------------------------------ 反向请求

    def _on_request(self, method, params, rid):
        """Peer 泵线程里的反向请求入口。

        必须立刻应答，不能等调用方线程，否则两边互等。
        """
        peer = self._peer
        try:
            if method == PERMISSION_METHOD:
                decision, payload = self._decide_permission(params)
                self._enqueue(("permission", payload))
                self._respond(peer, rid, result=decision)
                return None
            if method == FS_READ_METHOD:
                content, error = self._read_text_file(params)
                if error is not None:
                    self._respond(peer, rid, error=error)
                    return None
                self._respond(peer, rid, result={"content": content})
                return None
            if method == FS_WRITE_METHOD:
                # M2 一律拒绝写入，M4 再开。
                self._respond(
                    peer,
                    rid,
                    error={"code": -32000, "message": "M2 阶段不开放写文件"},
                )
                return None
        except Exception as exc:  # pragma: no cover - 兜底，别把对端挂住
            self._respond(
                peer,
                rid,
                error={"code": -32603, "message": "internal error: %s" % exc},
            )
            return None

        self._respond(
            peer,
            rid,
            error={"code": -32601, "message": "平台不接管这个方法: %s" % method},
        )
        return None

    def _respond(self, peer, rid, result=None, error=None):
        if peer is None:
            return
        try:
            if error is not None:
                peer.respond(rid, error=error)
            else:
                peer.respond(rid, result=result)
        except Exception:
            pass

    def _decide_permission(self, params):
        """算权限裁决结果，同时备好事件载荷。"""
        options = []
        try:
            options = self.dialect.permission_options(params) or []
        except Exception:
            options = []

        decision = None
        source = DENY_ALL
        for chooser in (self.on_permission, self.permission_policy):
            if chooser is None:
                continue
            try:
                decision = chooser(params)
            except Exception:
                decision = None
            if decision is not None:
                source = "on_permission" if chooser is self.on_permission else "policy"
                break

        normalized = self._normalize_decision(decision)
        payload = {
            "session_id": (params or {}).get("sessionId") if isinstance(params, dict) else None,
            "tool_call": (params or {}).get("toolCall") if isinstance(params, dict) else None,
            "options": [
                {
                    "option_id": item.get("optionId"),
                    "name": item.get("name"),
                    "kind": item.get("kind"),
                }
                for item in options
                if isinstance(item, dict)
            ],
            "decided_by": source,
            "outcome": normalized.get("outcome", {}).get("outcome"),
        }
        return normalized, payload

    @staticmethod
    def _normalize_decision(decision):
        """把回调给的裁决整成 ACP 的 outcome 结构。

        允许 None（等价于拒绝）、字符串、或 {"outcome": ...} 结构。
        """
        if decision is None:
            return {"outcome": {"outcome": "cancelled"}}
        if isinstance(decision, str):
            return {"outcome": {"outcome": decision}}
        if isinstance(decision, dict):
            inner = decision.get("outcome")
            if isinstance(inner, str):
                return {"outcome": {"outcome": inner}}
            if isinstance(inner, dict):
                return {"outcome": inner}
        raise PlatformError(
            ErrorCategory.INTERNAL,
            "权限裁决格式不认识",
            details={"decision_type": type(decision).__name__},
        )

    def _read_text_file(self, params):
        """读文件：只允许 cwd 之内；越界或读不到都回 -32000。"""
        path = params.get("path") if isinstance(params, dict) else None
        if not isinstance(path, str) or not path:
            return None, {"code": -32000, "message": "缺少 path"}

        root = os.path.realpath(self.cwd)
        target = path if os.path.isabs(path) else os.path.join(self.cwd, path)
        real = os.path.realpath(target)
        if real != root and not real.startswith(root + os.sep):
            return None, {"code": -32000, "message": "路径超出工作目录"}
        if not os.path.isfile(real):
            return None, {"code": -32000, "message": "文件不存在或不是普通文件"}
        # TODO(未验证)：fs/read_text_file 的 line / limit 参数没实测过
        # （probe 没带过），这里按整文件返回。
        try:
            with open(real, "r", encoding="utf-8", errors="replace") as handle:
                content = handle.read()
        except OSError as exc:
            return None, {"code": -32000, "message": "读取失败: %s" % exc}
        return content, None

    # ------------------------------------------------------------------ 通知

    def _on_notification(self, method, params, frame):
        """Peer 泵线程：把 session/update 塞进队列，由调用方线程落盘。"""
        if method != "session/update":
            return
        update = params.get("update") if isinstance(params, dict) else None
        self._enqueue(("update", update))

    def _enqueue(self, item):
        with self._queue_lock:
            self._queue.put(item)

    def _drain(self):
        """把队列里的活儿做掉（调用方线程）。

        on_drain 是可选的调用方线程钩子：工头用它把泵线程收集到的
        permission.denied 立即落盘，而不是等整个阶段结束。队列处理异常时
        也执行一次，尽量保住已经发生的拒绝留痕。
        """
        try:
            while True:
                with self._queue_lock:
                    try:
                        kind, payload = self._queue.get_nowait()
                    except queue.Empty:
                        break
                if kind == "update":
                    self._handle_update(payload)
                elif kind == "permission":
                    self._handle_permission(payload)
        finally:
            on_drain = getattr(self, "on_drain", None)
            if on_drain is not None:
                on_drain()

    def _drain_until_quiet(self, quiet=0.25, timeout=2.0):
        """等到队列安静下来，把尾随通知收干净。

        有些 harness 会把用量之类的更新紧跟在 session/prompt 的结果后面发，
        结果先到、更新后到。不等这一小会儿，这轮就统计不到用量。
        """
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self._queue_lock:
                empty = self._queue.empty()
            if empty:
                time.sleep(quiet)
                with self._queue_lock:
                    if self._queue.empty():
                        return
            else:
                time.sleep(0.02)
        self._drain()

    def _handle_update(self, update):
        try:
            specs = self.dialect.parse_update(update) or []
        except Exception:
            return
        for spec in specs:
            if not isinstance(spec, dict):
                continue
            event_type = spec.get("type")
            payload = spec.get("payload")
            if not event_type:
                continue
            if event_type == "agent.text":
                text = payload.get("text") if isinstance(payload, dict) else None
                if isinstance(text, str):
                    self._text_buffer.append(text)
            # dialect 可以额外给 usage，驱动层据此填本轮用量。
            usage = spec.get("usage")
            if isinstance(usage, dict) and usage:
                self._usage = usage
            self._emit(event_type, payload if isinstance(payload, dict) else {})

    def _handle_permission(self, payload):
        payload = payload if isinstance(payload, dict) else {}
        self._emit("permission.requested", payload)
        outcome = payload.get("outcome")
        resolved = dict(payload)
        resolved["outcome"] = outcome
        self._emit("permission.resolved", resolved)

    # ------------------------------------------------------------------ 请求

    def _request(self, method, params, timeout, settle=False):
        """发请求并在等待期间 drain 队列。

        Peer.request 会阻塞，所以放到工作线程里跑；调用方线程负责 drain，
        保证事件顺序与响应到达顺序一致。
        """
        peer = self._peer
        if peer is None:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "会话还没启动",
                details={"method": method},
            )

        box = {}

        def worker():
            try:
                box["result"] = peer.request(method, params, timeout=timeout)
            except BaseException as exc:  # noqa: BLE001 - 原样转交给调用方
                box["error"] = exc

        thread = threading.Thread(target=worker, name="acp-request", daemon=True)
        thread.start()
        while thread.is_alive():
            self._drain()
            thread.join(0.02)
        self._drain()
        if settle:
            # 结果回来之后可能还有尾随通知（比如 Kimi 的 usage_update 紧跟着
            # session/prompt 的结果发）。给它一小段静默窗口，把尾随更新收干净。
            self._drain_until_quiet()

        if "error" in box:
            error = box["error"]
            if isinstance(error, PlatformError):
                raise error
            raise PlatformError(
                ErrorCategory.INTERNAL,
                "请求失败：%s" % error,
                details={"method": method},
            ) from error
        return box.get("result") or {}

    # ------------------------------------------------------------------ 事件

    def _emit(self, event_type, payload):
        event = self.events.append(
            event_type,
            run_id=self.run_id,
            stage_id=self.stage_id,
            attempt_id=self.attempt_id,
            agent_id=self.agent_id,
            actor={"type": "harness", "id": self.harness},
            payload=payload or {},
        )
        if self._turn_refs is not None:
            self._turn_refs.append(event.seq)
        return event

    @staticmethod
    def _initialize_payload(result):
        payload = {"protocolVersion": None}
        if isinstance(result, dict):
            for key in ("protocolVersion", "agentCapabilities", "authMethods", "agentInfo"):
                if key in result:
                    payload[key] = result[key]
        return payload

    def _session_payload(self, result):
        payload = {"session_id": None}
        if isinstance(result, dict):
            payload["session_id"] = result.get("sessionId")
            for key in ("modes", "configOptions"):
                if key in result:
                    payload[key] = result[key]
        # M7-T6（加法）：请求的模型与实际生效的模型。原有键一个不许删。
        payload["model_requested"] = self.model
        payload["model_applied"] = self._model_applied
        return payload

    @staticmethod
    def _map_stop_reason(stop_reason):
        """把 stopReason 映射成 TurnResult.status。

        end_turn 是正常结束；cancelled 是被取消；max_tokens / max_turn_requests
        / refusal 是"轮次结束了但没完成"，算失败；没见过的 stopReason 按失败处理。
        """
        if stop_reason == "end_turn":
            return "completed"
        if stop_reason == "cancelled":
            return "cancelled"
        return "failed"

    def _joined_text(self):
        return "".join(self._text_buffer)

    # ------------------------------------------------------------------ 帧日志

    def _on_outbound_frame(self, frame):
        if self._frames is not None:
            self._frames.write("out", frame)

    def _on_inbound_frame(self, frame):
        if self._frames is not None:
            self._frames.write("in", frame)

    # ------------------------------------------------------------------ 收尾

    def _log_process_exited(self, exit_info):
        if self._exited_logged:
            return
        self._exited_logged = True
        payload = {"code": None, "signal": None, "reason": "not_started"}
        if exit_info is not None:
            payload = {
                "code": exit_info.code,
                "signal": exit_info.signal,
                "reason": exit_info.reason,
            }
        elif self._host is not None and self._host.exit is not None:
            payload = {
                "code": self._host.exit.code,
                "signal": self._host.exit.signal,
                "reason": self._host.exit.reason,
            }
        self._emit("process.exited", payload)

    def _wait_group_gone(self, timeout=10.0):
        """确认整个进程组已经退出（契约：close 之后进程组必须已退出）。"""
        if self._pgid is None:
            return True
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                os.killpg(self._pgid, 0)
            except (ProcessLookupError, PermissionError):
                return True
            except OSError:
                return True
            time.sleep(0.05)
        try:
            os.killpg(self._pgid, 9)
        except OSError:
            return True
        time.sleep(0.2)
        return True
