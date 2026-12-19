#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""provider 维度能力档案（M7 T1）。

本包只放"怎么读 provider 档案、怎么判四道闸"这类纯逻辑，不含任何真实
provider 档案文件。真实档案放在 platform/profiles/providers/<harness>/<provider>.json，
由 M7 T2 的探针跑出证据后再写。

导入约定：把 platform/ 放进 sys.path 之后按 providers.xxx 导入；
禁止创建 platform/__init__.py（会遮蔽标准库 platform）。

只用标准库，零依赖。
"""
