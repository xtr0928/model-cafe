#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JSON-RPC 对端：请求、通知、反向请求、错误归类。

按 M2 架构契约第 8 节实现，只用 Python 3.13 标准库。

- 一个泵线程消费 host.frames：
  - 带 id 且无 method：是响应，交给等待中的请求；
  - 带 method 且无 id：是通知，交给 on_notification；
  - 带 id 且有 method：是反向请求，交给 on_request，由调用方负责 respond。
- 响应带 error 时抛 PlatformError：code 为 -32601 用 PROTOCOL_ERROR；
  其余按 message 归类（认证、额度、模型侧错误），无法判断时用 MODEL_ERROR，
  并在 details 里保留 code 与原始 message。
- 请求超时抛 PlatformError(TIMEOUT)；进程已退出抛 PlatformError(PROCESS_LOST)。
- on_request 抛异常时，Peer 回一个 JSON-RPC error（code -32603），不让对端挂住。
"""

import inspect
import queue
import threading
import time

from .proc import SENTINEL

try:  # T1 落地后用平台统一的错误类型
    from core.errors import ErrorCategory, PlatformError
except ImportError:  # pragma: no cover - T1 未落地时的本地兜底
    try:
        from platform.core.errors import ErrorCategory, PlatformError
    except ImportError:
        from enum import Enum

        class ErrorCategory(str, Enum):
            PRECONDITION_FAILED = "precondition_failed"
            VERSION_INCOMPATIBLE = "version_incompatible"
            AUTH_FAILED = "auth_failed"
            PROTOCOL_ERROR = "protocol_error"
            MODEL_ERROR = "model_error"
            USAGE_LIMIT = "usage_limit"
            PROCESS_LOST = "process_lost"
            TIMEOUT = "timeout"
            CANCELLED = "cancelled"
            PERMISSION_DENIED = "permission_denied"
            IO_ERROR = "io_error"
            INTERNAL = "internal"

        class PlatformError(Exception):
            def __init__(self, category, message, *, retryable=False, details=None):
                super().__init__(message)
                self.category = category
                self.message = message
                self.retryable = retryable
                self.details = dict(details or {})

            def to_dict(self) -> dict:
                return {
                    "category": self.category,
                    "message": self.message,
                    "retryable": self.retryable,
                    "details": self.details,
                }


#: 认证类关键词（message 命中即归 AUTH_FAILED）。
_AUTH_KEYWORDS = (
    "unauthorized",
    "unauthenticated",
    "authentication",
    "auth failed",
    "auth error",
    "invalid api key",
    "invalid_api_key",
    "bad credential",
    "bad credentials",
    "forbidden",
    "401",
)

#: 额度/限流类关键词（message 命中即归 USAGE_LIMIT）。
_USAGE_KEYWORDS = (
    "quota",
    "rate limit",
    "rate_limit",
    "ratelimit",
    "usage limit",
    "usage_limit",
    "insufficient",
    "credit",
    "balance",
    "429",
    "too many requests",
    "limit reached",
)

#: 模型侧关键词（message 命中即归 MODEL_ERROR）。
_MODEL_KEYWORDS = (
    "model",
    "llm",
    "completion",
    "generation",
    "inference",
    "upstream",
)


def classify_error(code, message) -> ErrorCategory:
    """按契约第 8 节把 JSON-RPC error 归到 ErrorCategory。"""
    if code == -32601:
        return ErrorCategory.PROTOCOL_ERROR
    text = (message or "").lower()
    for kw in _AUTH_KEYWORDS:
        if kw in text:
            return ErrorCategory.AUTH_FAILED
    for kw in _USAGE_KEYWORDS:
        if kw in text:
            return ErrorCategory.USAGE_LIMIT
    for kw in _MODEL_KEYWORDS:
        if kw in text:
            return ErrorCategory.MODEL_ERROR
    return ErrorCategory.MODEL_ERROR


def _call_with_arity(fn, args):
    """按回调能接受的参数个数调用，尽量兼容 (method, params) 与 (method, params, id)。"""
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return fn(*args)
    positional = [
        p for p in sig.parameters.values()
        if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
    ]
    has_varargs = any(p.kind == p.VAR_POSITIONAL for p in sig.parameters.values())
    if has_varargs:
        return fn(*args)
    return fn(*args[: max(0, min(len(args), len(positional)))])


class _Pending:
    """一次在途请求。"""

    __slots__ = ("id", "event", "frame")

    def __init__(self, rid):
        self.id = rid
        self.event = threading.Event()
        self.frame = None


class Peer:
    """跑在 ProcHost 上的 JSON-RPC 对端。"""

    def __init__(self, host, *, on_notification=None, on_request=None, request_timeout=60.0):
        self.host = host
        self.on_notification = on_notification
        self.on_request = on_request
        self.request_timeout = float(request_timeout)

        self._lock = threading.RLock()
        self._pending: dict = {}
        self._responded: set = set()
        self._next_id = 0
        self._closed = False
        self._thread = threading.Thread(target=self._pump, name="jsonrpc-pump", daemon=True)
        self._thread.start()

    # ------------------------------------------------------------------ 泵

    def _pump(self) -> None:
        while True:
            with self._lock:
                if self._closed:
                    break
            try:
                frame = self.host.frames.get(timeout=0.2)
            except queue.Empty:
                continue
            if frame is SENTINEL:
                self._fail_pending_process_lost()
                break
            if not isinstance(frame, dict):
                continue
            try:
                self._dispatch(frame)
            except Exception:
                pass

    def _dispatch(self, frame: dict) -> None:
        has_id = frame.get("id") is not None
        method = frame.get("method")
        if method is None:
            if has_id:
                self._deliver_response(frame)
            return
        if has_id:
            self._handle_request(frame)
        else:
            self._handle_notification(frame)

    def _deliver_response(self, frame: dict) -> None:
        rid = frame.get("id")
        with self._lock:
            pending = self._pending.pop(rid, None)
        if pending is None:
            return
        pending.frame = frame
        pending.event.set()

    def _handle_notification(self, frame: dict) -> None:
        handler = self.on_notification
        if handler is None:
            return
        try:
            _call_with_arity(handler, (frame.get("method"), frame.get("params"), frame))
        except Exception:
            pass

    def _handle_request(self, frame: dict) -> None:
        rid = frame.get("id")
        method = frame.get("method")
        handler = self.on_request
        if handler is None:
            self.respond(rid, error={"code": -32601, "message": "method not found: %s" % method})
            return
        try:
            result = _call_with_arity(handler, (method, frame.get("params"), rid))
        except Exception as exc:
            if rid not in self._responded:
                self.respond(
                    rid,
                    error={"code": -32603, "message": "internal error: %s" % exc},
                )
            return
        if result is not None and rid not in self._responded:
            self.respond(rid, result=result)

    # ------------------------------------------------------------------ 请求

    def request(self, method, params, *, timeout=None) -> dict:
        """发一条请求，返回 result；失败抛 PlatformError。"""
        with self._lock:
            if self._closed:
                raise PlatformError(
                    ErrorCategory.PROCESS_LOST,
                    "Peer 已关闭",
                    details={"method": method},
                )
            if self.host.exited:
                self._raise_process_lost(method)
            self._next_id += 1
            rid = self._next_id
            pending = _Pending(rid)
            self._pending[rid] = pending

        frame = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            frame["params"] = params
        try:
            self.host.send(frame)
        except Exception as exc:
            with self._lock:
                self._pending.pop(rid, None)
            raise PlatformError(
                ErrorCategory.IO_ERROR,
                "发送请求失败：%s" % exc,
                details={"method": method, "error": str(exc)},
            ) from exc

        wait = self.request_timeout if timeout is None else float(timeout)
        signalled = pending.event.wait(wait)
        if not signalled:
            with self._lock:
                self._pending.pop(rid, None)
            raise PlatformError(
                ErrorCategory.TIMEOUT,
                "请求超时",
                details={"method": method, "timeout": wait},
            )

        frame = pending.frame or {}
        if frame.get("__process_lost__"):
            self._raise_process_lost(method)
        error = frame.get("error")
        if error is not None:
            raise self._to_platform_error(error, method)
        if "result" in frame:
            return frame["result"]
        return {}

    def notify(self, method, params) -> None:
        """发一条通知（不等响应）。"""
        frame = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            frame["params"] = params
        self.host.send(frame)

    def respond(self, id, result=None, error=None) -> None:
        """回应一条反向请求。"""
        with self._lock:
            self._responded.add(id)
        if error is not None:
            frame = {"jsonrpc": "2.0", "id": id, "error": error}
        else:
            frame = {"jsonrpc": "2.0", "id": id, "result": result}
        self.host.send(frame)

    def close(self) -> None:
        """停泵线程；在途请求按 PROCESS_LOST 失败。幂等。"""
        with self._lock:
            if self._closed:
                return
            self._closed = True
        self._fail_pending_process_lost()

    # ------------------------------------------------------------------ 错误归类

    def _to_platform_error(self, error, method) -> PlatformError:
        if isinstance(error, dict):
            code = error.get("code")
            message = error.get("message")
            data = error.get("data")
        else:
            code = None
            message = str(error)
            data = None
        text = message if isinstance(message, str) else ("" if message is None else str(message))
        category = classify_error(code, text)
        details = {
            "method": method,
            "code": code,
            "message": text,
        }
        if data is not None:
            details["data"] = data
        return PlatformError(category, text, details=details)

    # ------------------------------------------------------------------ 杂项

    def _fail_pending_process_lost(self) -> None:
        with self._lock:
            pending = list(self._pending.values())
            self._pending.clear()
        for item in pending:
            item.frame = {"__process_lost__": True}
            item.event.set()

    def _raise_process_lost(self, method):
        """进程没了：宿主超时的报 TIMEOUT，否则报 PROCESS_LOST。"""
        kind = getattr(self.host, "timeout_kind", None)
        if kind:
            raise PlatformError(
                ErrorCategory.TIMEOUT,
                "宿主超时：%s" % kind,
                details={"method": method, "timeout_kind": kind},
            )
        raise PlatformError(
            ErrorCategory.PROCESS_LOST,
            "进程已退出",
            details={"method": method},
        )

    def wait_pending(self, timeout=1.0):
        """等所有在途请求结束（测试与关闭时用）。"""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self._lock:
                if not self._pending:
                    return True
            time.sleep(0.01)
        with self._lock:
            return not self._pending
