#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZCode 的 dialect 占位（M9-T1）。

ZCode 不说 ACP：它走自己的 v4 协议（zcode app-server --stdio）。
本类不实现 ACP 的请求形状；只是给 dialects 注册表一个名字。
"""

from __future__ import annotations

from host.dialects import AcpDialect

__all__ = ["ZCodeDialect"]


class ZCodeDialect(AcpDialect):
    """ZCode：私有协议，不是 ACP。"""

    name = "zcode"

    def initialize_params(self) -> dict:
        raise NotImplementedError("ZCode 不说 ACP：见 host.zcode.ZCodeSession")

    def session_new_params(self, cwd, mcp_servers) -> dict:
        raise NotImplementedError("ZCode 不说 ACP：见 host.zcode.ZCodeSession")

    def prompt_params(self, session_id, text) -> dict:
        raise NotImplementedError("ZCode 不说 ACP：见 host.zcode.ZCodeSession")

    def cancel_params(self, session_id) -> dict:
        raise NotImplementedError("ZCode 不说 ACP：见 host.zcode.ZCodeSession")

    def set_mode_params(self, session_id, mode) -> dict:
        raise NotImplementedError("ZCode 不说 ACP：见 host.zcode.ZCodeSession")

    def parse_update(self, update) -> list:
        raise NotImplementedError("ZCode 不说 ACP：帧解析在 host.zcode 里")

    def permission_options(self, params) -> list:
        raise NotImplementedError("ZCode 不说 ACP：权限应答在 host.zcode 里")
