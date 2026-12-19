#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平台错误分类（契约第 4 节）。

只用标准库，零依赖。
"""

from __future__ import annotations

import json
from enum import Enum


class ErrorCategory(str, Enum):
    """错误分类。值是小写短横线字符串，可直接落盘。"""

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
    """平台统一异常。

    category：错误分类（ErrorCategory 或其字符串值）。
    message：给人和 Agent 看的短描述。
    retryable：调用方是否值得重试。
    details：附加信息，值必须能 JSON 序列化。
    """

    def __init__(self, category, message, *, retryable=False, details=None):
        if isinstance(category, ErrorCategory):
            self.category = category
        else:
            self.category = ErrorCategory(str(category))
        self.message = str(message)
        self.retryable = bool(retryable)
        self.details = dict(details) if details else {}
        super().__init__(self.message)

    def to_dict(self) -> dict:
        """键固定为 category、message、retryable、details。"""
        details = self.details
        try:
            json.dumps(details)
        except (TypeError, ValueError) as exc:
            raise TypeError("details 必须能 JSON 序列化: %s" % (exc,)) from exc
        return {
            "category": self.category.value,
            "message": self.message,
            "retryable": self.retryable,
            "details": details,
        }

    def __repr__(self):  # pragma: no cover - 调试用
        return "PlatformError(%s, %r, retryable=%r)" % (
            self.category.value,
            self.message,
            self.retryable,
        )
