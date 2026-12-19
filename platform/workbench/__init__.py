#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe Workbench：各家 harness 之上的本地 Agent 协作工作台。

这一层不实现任何厂商协议；它复用已有的 runner / control / share / providers
模块，把“可视化编辑工作流 → 体检运行 → 实时事件 → 人类审批 → 分享/迁移”
接成一个可操作的本地网页产品。
"""

__all__ = ["server", "app", "demo_harness"]
