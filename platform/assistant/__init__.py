#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平台助手（M6）。

这个包只放包文档与 __all__，**不在里面 import 子模块**：调用方自己写

    from assistant.queries import QueryTools

免得 import assistant 就把 core/runner/control 全拉起来（本包是只读侧，
懒一点没坏处）。

子模块：
- assistant.queries：12 个只读查询工具（M6-T1）。

只用标准库，零依赖。
"""

__all__ = ["queries"]
