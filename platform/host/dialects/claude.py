#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Claude Code 的 dialect 空骨架（M9-T4）。

只做到「能导入、继承 AcpDialect、什么都不声明」：所有方法保持基类的
NotImplementedError。**不在 dialects/__init__.py 注册**（不许让它看起来可用）。
"""

from __future__ import annotations

from host.dialects import AcpDialect

__all__ = ["ClaudeDialect"]


class ClaudeDialect(AcpDialect):
    """Claude Code：未实测，不支持。"""

    name = "claude"
