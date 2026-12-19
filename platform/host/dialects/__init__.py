#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ACP dialect 注册表（契约第 9.2 节）。

dialect 只描述"这家 harness 与标准 ACP 的差异"：请求参数的形状、
session/update 的解析方式、权限选项的挑选规则。每个 harness 一个类。

导入约定：platform/ 放进 sys.path 后用 host.dialects.kimi 这样的路径导入。
本目录不创建 platform/__init__.py（标准库 platform 不能被遮蔽）。

只用标准库，零依赖。
"""

from __future__ import annotations

__all__ = [
    "AcpDialect",
    "get_dialect",
    "dialect_names",
    "DIALECT_NAMES",
]


class AcpDialect:
    """dialect 基类：形状全部由子类给出。

    基类只做类型约定，不提供默认形状——没有实测依据的字段不给默认值。
    """

    #: harness 名，事件里的 actor.id 用它。
    name = ""

    def initialize_params(self) -> dict:
        """initialize 请求参数。"""
        raise NotImplementedError

    def session_new_params(self, cwd, mcp_servers) -> dict:
        """session/new 请求参数。"""
        raise NotImplementedError

    def prompt_params(self, session_id, text) -> dict:
        """session/prompt 请求参数。"""
        raise NotImplementedError

    def cancel_params(self, session_id) -> dict:
        """session/cancel 请求参数。"""
        raise NotImplementedError

    def set_mode_params(self, session_id, mode) -> dict:
        """session/set_mode 请求参数。"""
        raise NotImplementedError

    def set_config_option_params(self, session_id, config_id, value, type=None) -> dict:
        """session/set_config_option 请求参数。

        通用形状：{"sessionId", "configId", "value"}；type 给了才带上。

        TODO(未验证)：这个通用形状**只在 Kimi 2.10.0 上实测过**
        （证据 tests/probes/logs/m7/kimi-config-option-probe.json，2026-12-11）。
        别的 harness 吃不吃这个形状、configId 是不是也叫这个名字，全部未验。

        子类可以覆盖这个方法，但**签名要保持一致**（session_id、config_id、
        value、type），否则平台调用点拿不到模型配置项的参数形状。
        """
        params = {
            "sessionId": session_id,
            "configId": config_id,
            "value": value,
        }
        if type is not None:
            params["type"] = type
        return params

    def startup_config_params(self, session_id) -> list:
        """握手（session/new）之后要显式下发的会话配置请求列表。

        默认空列表：多数 harness 没有这种要求。MCode 的 permissionMode 实测
        （2026-12-15，tests/probes/logs/m9/mcode-round.json）不认 session/new 里的
        configOptions 字段，必须单独发 session/set_config_option，否则会话停在
        默认的 bypassPermissions。

        每项是一个 session/set_config_option 的 params（含 configId 与 value），
        AcpSession 发完会校验响应里该配置项的 currentValue 等于请求值。
        """
        return []

    def parse_update(self, update) -> list:
        """解析一条 session/update 的 update 对象。

        返回事件规格列表，每项是 {"type": 事件类型, "payload": 载荷}。
        """
        raise NotImplementedError

    def permission_options(self, params) -> list:
        """从 session/request_permission 的参数里取出权限选项列表。"""
        raise NotImplementedError


#: 已实现的 dialect 名。平台当前落地 Kimi、Qoder CN、MCode（ZCode 不是 ACP，只占个名字）。
DIALECT_NAMES = ("kimi", "qoder", "mcode", "zcode")


def dialect_names() -> list:
    """返回可用的 dialect 名列表。"""
    return list(DIALECT_NAMES)


def get_dialect(name):
    """按名字取 dialect 实例。

    名字不认识时抛 KeyError，调用方自己转成可读错误。
    """
    key = (name or "").strip().lower()
    if key == "kimi":
        from .kimi import KimiDialect

        return KimiDialect()
    if key == "qoder":
        from .qoder import QoderDialect

        return QoderDialect()
    if key == "mcode":
        from .mcode import MCodeDialect

        return MCodeDialect()
    if key == "zcode":
        from .zcode import ZCodeDialect

        return ZCodeDialect()
    raise KeyError("没有这个 dialect: %r（可用: %s）" % (name, ", ".join(DIALECT_NAMES)))
