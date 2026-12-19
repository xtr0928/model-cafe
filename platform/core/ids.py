#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平台 ID 生成（契约第 5 节）。

格式：前缀_26 位 Crockford base32。
    前 10 位编码毫秒时间戳（定宽 50 位，大端），后 16 位随机。
因此字典序与时间序一致，同一毫秒内多次生成不重复。

只用标准库，零依赖。
"""

from __future__ import annotations

import os
import threading
import time

PREFIXES = {
    "event": "evt",
    "run": "run",
    "stage": "stg",
    "attempt": "att",
    "agent": "agent",
    "command": "cmd",
    "approval": "apv",
}

# Crockford base32：去掉 I、L、O、U，避免手抄混淆。
CROCKFORD_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"

TIME_CHARS = 10
RANDOM_CHARS = 16

_TIME_LOCK = threading.Lock()
_COUNTER = 0


def _encode(value: int, width: int) -> str:
    """把非负整数编成定宽 base32 字符串（大端，高位在前）。"""
    if value < 0:
        raise ValueError("只能编码非负整数")
    chars = []
    for _ in range(width):
        chars.append(CROCKFORD_ALPHABET[value & 0x1F])
        value >>= 5
    if value:
        raise ValueError("数值超出 %d 位 base32 的容量" % width)
    return "".join(reversed(chars))


def _now_ms() -> int:
    return int(time.time() * 1000)


def new_id(kind: str) -> str:
    """按 kind 生成一个新 ID。

    kind 取 PREFIXES 的键（event / run / stage / attempt / agent）。
    返回 前缀_26 位 Crockford base32。
    """
    if kind not in PREFIXES:
        raise KeyError("未知的 ID 类型: %r" % (kind,))
    prefix = PREFIXES[kind]

    time_part = _encode(_now_ms(), TIME_CHARS)

    # 64 位随机 + 16 位进程内计数器，同一毫秒内也保证不重复。
    with _TIME_LOCK:
        global _COUNTER
        counter = _COUNTER & 0xFFFF
        _COUNTER = (_COUNTER + 1) & 0xFFFF
    rand = int.from_bytes(os.urandom(8), "big")
    random_part = _encode((rand << 16) | counter, RANDOM_CHARS)

    return "%s_%s%s" % (prefix, time_part, random_part)
