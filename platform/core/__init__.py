#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平台核心包：事件中心、错误分类与 ID 生成（契约第 3、4、5 节）。

只用 Python 标准库，零依赖。
"""

from __future__ import annotations

from .errors import ErrorCategory, PlatformError
from .ids import PREFIXES, new_id
from .events import (
    EVENT_FIELDS,
    MAX_EVENT_BYTES,
    SCHEMA_VERSION,
    Event,
    EventStore,
    redact,
)

__all__ = [
    "ErrorCategory",
    "PlatformError",
    "PREFIXES",
    "new_id",
    "EVENT_FIELDS",
    "MAX_EVENT_BYTES",
    "SCHEMA_VERSION",
    "Event",
    "EventStore",
    "redact",
]
