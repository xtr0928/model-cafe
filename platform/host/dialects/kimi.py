#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kimi dialect：Kimi Code 2.10.0 上的 ACP 差异（契约第 9.2 节）。

形状来源：tests/probes/acp-mcp-probe.mjs（实测跑通）与本机 2026-12-11 的
真实一轮 Kimi 2.10.0 实跑：

    initialize -> {"protocolVersion": 1, "agentCapabilities": {...},
                   "authMethods": [...], "agentInfo": {"name","version"}}
    session/new -> {"sessionId", "modes", "configOptions"}
    session/prompt -> {"sessionId", "prompt": [{"type":"text","text":...}]}
    session/update -> params.update.sessionUpdate ∈
        agent_message_chunk / agent_thought_chunk / tool_call /
        tool_call_update / available_commands_update / session_info_update
    session/prompt 结果 -> {"stopReason": "end_turn"}

TODO（未实测，不要当成已验证的形状）：
  - session/set_mode：probe 没发过。按 ACP 通用形状实现（sessionId + modeId）。
  - session/cancel：probe 没发过。按 ACP 通用形状实现（sessionId）。
  - session/request_permission 的选项 kind：契约说"允许类选项的 kind 以
    allow 开头"，但 v6 文档记录 Kimi 实测是 approve_once / approve_always /
    reject。两边不一致，本文件按契约写 allow 前缀判定，并在 allow_option()
    里留 TODO 标记；M2 默认 deny_all，不影响默认路径。
  - fs/read_text_file 的 line / limit 参数：probe 没带过，本实现只读整个文件。
"""

from __future__ import annotations

from . import AcpDialect

__all__ = ["KimiDialect"]

#: 平台作为 ACP 客户端的自报身份。
CLIENT_NAME = "model-cafe"
CLIENT_VERSION = "0.1.0"


class KimiDialect(AcpDialect):
    """Kimi Code 的 ACP dialect。"""

    name = "kimi"

    #: 用量类更新 kind。Kimi 2.10.0 实测到过。
    USAGE_UPDATE_KIND = "usage_update"

    def __init__(self, client_name=CLIENT_NAME, client_version=CLIENT_VERSION):
        self.client_name = client_name
        self.client_version = client_version

    # ------------------------------------------------------------------ 请求

    def initialize_params(self) -> dict:
        """initialize 参数：照 probe 的形状。"""
        return {
            "protocolVersion": 1,
            "clientCapabilities": {
                "fs": {"readTextFile": True, "writeTextFile": False},
                "terminal": False,
            },
            "clientInfo": {"name": self.client_name, "version": self.client_version},
        }

    def session_new_params(self, cwd, mcp_servers) -> dict:
        """session/new 参数：cwd + mcpServers。"""
        return {
            "cwd": str(cwd),
            "mcpServers": [self._normalize_server(item) for item in (mcp_servers or [])],
        }

    def prompt_params(self, session_id, text) -> dict:
        """session/prompt 参数：sessionId + 内容块数组。"""
        return {
            "sessionId": session_id,
            "prompt": [{"type": "text", "text": text}],
        }

    def cancel_params(self, session_id) -> dict:
        """session/cancel 参数。

        TODO(未验证)：probe 从未发过 session/cancel。这里按 ACP 通用形状实现。
        """
        return {"sessionId": session_id}

    def set_mode_params(self, session_id, mode) -> dict:
        """session/set_mode 参数。

        TODO(未验证)：probe 从未发过 session/set_mode。这里按 ACP 通用形状实现。
        """
        return {"sessionId": session_id, "modeId": mode}

    def set_config_option_params(self, session_id, config_id, value, type=None) -> dict:
        """session/set_config_option 参数（**实测形状**，Kimi 2.10.0）。

        实测（2026-12-11，证据 tests/probes/logs/m7/kimi-config-option-probe.json，
        真实 Kimi 2.10.0 单会话）：

            {sessionId, configId, value}              -> 成功
            {sessionId, configId, type, value}        -> 成功（type 用 select / id 都行）
            {sessionId, id, value}                    -> 失败（-32602 Invalid params，
                                                        data.configId 报 expected string）

        所以键名必须是 **configId**，不许用 id。type 给了才带上。
        """
        params = {
            "sessionId": session_id,
            "configId": config_id,
            "value": value,
        }
        if type is not None:
            params["type"] = type
        return params

    # ------------------------------------------------------------------ 解析

    def parse_update(self, update) -> list:
        """把一条 session/update 的 update 对象解析成事件规格列表。

        未识别的 kind 不丢，原样记成 acp.session.update 事件。
        """
        if not isinstance(update, dict):
            return [{"type": "acp.session.update", "payload": {"update": update}}]

        kind = update.get("sessionUpdate")

        if kind == "agent_message_chunk":
            content = update.get("content")
            text = content.get("text") if isinstance(content, dict) else None
            return [
                {
                    "type": "agent.text",
                    "payload": {"text": text if isinstance(text, str) else "", "session_update": kind},
                }
            ]

        if kind == "agent_thought_chunk":
            content = update.get("content")
            text = content.get("text") if isinstance(content, dict) else None
            return [
                {
                    "type": "agent.thought",
                    "payload": {"text": text if isinstance(text, str) else "", "session_update": kind},
                }
            ]

        if kind == "tool_call":
            title = update.get("title")
            payload = {
                "tool_call_id": update.get("toolCallId"),
                # Kimi 2.10.0 实测 tool_call 用 title（如 select_tools /
                # mcp__cafe-submit__submit_artifact），旧字段 name 继续兼容。
                "tool_name": update.get("name") or title,
                "tool_kind": update.get("kind"),
                "status": update.get("status"),
                "raw_input": update.get("rawInput"),
            }
            if isinstance(title, str) and title:
                payload["title"] = title
            return [{"type": "tool.call.started", "payload": payload}]

        if kind == "tool_call_update":
            status = update.get("status")
            # Kimi 在工具执行期间发送大量 status=in_progress 的分片输出；
            # 它们不是“完成”，若都记成 tool.call.completed 会制造成百上千条
            # 假完成事件。中间态收入 acp.session.update（不丢原始 update），
            # 只有显式 completed/failed/error 或未带 status 的旧形状才记 completed。
            if status is not None and status not in ("completed", "failed", "error", "cancelled"):
                return [
                    {
                        "type": "acp.session.update",
                        "payload": {"session_update": kind, "update": update},
                    }
                ]
            return [
                {
                    "type": "tool.call.completed",
                    "payload": {
                        "tool_call_id": update.get("toolCallId"),
                        "status": status,
                        "raw_output": update.get("rawOutput"),
                    },
                }
            ]

        if kind == self.USAGE_UPDATE_KIND:
            # Kimi 实测形状：{"sessionUpdate": "usage_update", "used": <int>, "size": <int>}。
            # 契约 9.2 要求其余 kind 不丢；事件类型沿用 acp.session.update，
            # 契约 3.5 的清单里没有这一项，已在报告里标明。
            # 额外给规格带上 usage 键，驱动层据此填 TurnResult.usage。
            return [
                {
                    "type": "acp.session.update",
                    "payload": {"session_update": kind, "update": update},
                    "usage": {
                        "used": update.get("used"),
                        "size": update.get("size"),
                    },
                }
            ]

        return [
            {
                "type": "acp.session.update",
                "payload": {"session_update": kind, "update": update},
            }
        ]

    def permission_options(self, params) -> list:
        """取出 session/request_permission 的选项列表。

        契约：每项有 optionId 与 kind；允许类选项的 kind 以 allow 开头。
        TODO(未验证)：Kimi 实测的 kind 是 approve_once / approve_always /
        reject，与契约的 allow 前缀不一致。M2 默认 deny_all，不走选择分支。
        """
        if not isinstance(params, dict):
            return []
        options = params.get("options")
        if not isinstance(options, list):
            return []
        return [item for item in options if isinstance(item, dict)]

    def allow_option(self, options) -> dict:
        """从选项里挑一个允许类选项；没有就返回空 dict。

        TODO(未验证)：判定用契约的 allow 前缀；Kimi 实测可能是 approve 前缀。
        """
        for item in options or []:
            if not isinstance(item, dict):
                continue
            kind = str(item.get("kind") or "")
            if kind.startswith("allow"):
                return item
        return {}

    # ------------------------------------------------------------------ 内部

    @staticmethod
    def _normalize_server(item) -> dict:
        """把一个 MCP server 条目整成 probe 的形状。

        name / command / args / env，其中 env 是 {"name","value"} 的数组。
        """
        if not isinstance(item, dict):
            raise TypeError("mcpServers 每项必须是 dict，实际是 %r" % (type(item).__name__,))

        name = item.get("name")
        command = item.get("command")
        args = item.get("args") or []
        env = item.get("env") or []

        if isinstance(env, dict):
            env = [{"name": k, "value": v} for k, v in env.items()]
        elif isinstance(env, list):
            env = [
                {"name": entry.get("name"), "value": entry.get("value")}
                if isinstance(entry, dict)
                else {"name": str(entry), "value": ""}
                for entry in env
            ]
        else:
            raise TypeError("mcpServers 的 env 必须是 dict 或数组，实际是 %r" % (type(env).__name__,))

        if isinstance(args, str):
            args = [args]

        return {
            "name": name,
            "command": command,
            "args": [str(a) for a in args],
            "env": env,
        }
