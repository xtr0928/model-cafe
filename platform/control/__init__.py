#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""control：控制面（Command API、审批、控制面服务）。

M5 的分工见 reference/notes/M5-架构契约与分工.md 第 2 节：
    T1 本包：commands.py（命令核心：哈希、分类、状态机、CommandStore）
    T2 本包：approvals.py、revision.py
    T3 本包：service.py、executors.py

导入约定：把 platform 目录放进 sys.path，再用 control.commands 这样导入：

    import sys, os
    sys.path.insert(0, os.path.join(ROOT, "platform"))
    from control.commands import CommandStore

这里不 import 子模块，避免包初始化时的循环依赖与导入开销。
注意：工作区里的 platform 目录和标准库的 platform 模块同名，
不能 import control 之前先 import platform。

只用标准库，零依赖。
"""

__all__ = [
    "commands",
]
