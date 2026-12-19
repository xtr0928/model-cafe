#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MCode dialect：MiniMax Code（mcode）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。

**证据分级**：

- 已实测（本机 2026-12-11，证据 tests/probes/logs/mcode2/probe.json）：
  - 入口 `mcode acp`（stdout 只走协议帧，日志写 stderr）。
  - initialize 回 protocolVersion 1、agentInfo `minimax-code` 0.8.8、
    agentCapabilities.sessionCapabilities {list/fork/resume/close}、
    promptCapabilities {image:true, embeddedContext:false}、
    _meta["minimax-code/extensions"].methods（含 session/activate、
    mcode/session/steer 等私有方法）。
  - session/new 回 sessionId、modes.availableModes {default, plan}、models、
    configOptions，其中 **permissionMode 是 config option**（不是会话模式）：
    id=permissionMode、category=`_permission`、当前值 `bypassPermissions`、
    可选值 {default("Ask"), auto("Auto"), bypassPermissions("Full access")}、
    _meta={"minimax-code/scope": "process"}。
  - 一轮 turn 回 stopReason=end_turn；实测到的 update kind：
    agent_message_chunk / agent_thought_chunk / tool_call / tool_call_update /
    session_info_update / available_commands_update / usage_update。
  - 工具调用形状：name 有值（如 run_code、grep）、kind、status、rawInput、rawOutput。
- 来自 v6 第 1.3、3.4、3.6、3.7 节与 M9 契约第 4 节（**未在本平台实跑**）：
  - 权限由 config option `permissionMode` 控制，**不是会话模式**；平台必须显式下发，
    不能靠默认（默认是 bypassPermissions，危险）。
  - 平台模式 → permissionMode 取值：ask→default、auto→auto、bypass→bypassPermissions。
  - 提问走 ACP 表单（elicitation/create）。
  - 续跑优先 resume。
  - `mcode exec` 只用于"不需要交互"的一次性只读阶段，且**必须配快照比对**；
    headless 不支持 ask 权限（--permission smart|full|off）。
- 来自 Antumi 源码（reference/repos/antumi/packages/core/src/agents/mcode/）：
  - dialect 用 permissionConfigId=`permissionMode`、preferResume=true、formQuestions=true；
    续跑走 session/resume。

**未实测、留待后续任务**：
  - session/set_mode 在 MCode 上能不能用（Antumi 的 MCode dialect 不用会话模式控权限，
    只用 config option），本 dialect 因此不把 MCode 的"平台只读档"映射到会话模式。
  - elicitation/create 表单在 MCode 上的具体字段（只按 ACP 通用形状写）。
  - session/resume 在 MCode 上的参数形状（只按 ACP 通用形状写）。
  - session/new 是否接受随请求下发的 config 选项（见 session_new_params 的注释）。

只用标准库，零依赖。
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# 导入约定：platform/ 放进 sys.path 后按 core.errors 导入。
_HERE = Path(__file__).resolve().parent
_PLATFORM_DIR = str(_HERE.parent.parent)
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import ErrorCategory, PlatformError  # noqa: E402

from . import AcpDialect

__all__ = [
    "MCodeDialect",
    "PERMISSION_CONFIG_ID",
    "PERMISSION_MODE_VALUES",
    "SESSION_MODES",
]


#: 平台作为 ACP 客户端的自报身份。
CLIENT_NAME = "model-cafe"
CLIENT_VERSION = "0.1.0"

#: 权限用的 config option id（实测：session/new 的 configOptions 里就是它）。
PERMISSION_CONFIG_ID = "permissionMode"

#: 平台权限档 → MCode 的 permissionMode 取值（实测的三个可选值）。
#: 未知档位不许瞎猜（见 permission_mode_value）。
PERMISSION_MODE_VALUES = {
    "ask": "default",
    "auto": "auto",
    "bypass": "bypassPermissions",
}

#: MCode 的会话模式（实测 availableModes）。**权限不靠它**，它只选交互风格。
SESSION_MODES = ("default", "plan")

#: 一次性只读阶段用的入口。
EXEC_COMMAND = "mcode"
EXEC_ENTRY_ARGS = ("exec",)


class MCodeDialect(AcpDialect):
    """MiniMax Code 的 ACP dialect。"""

    name = "mcode"

    #: 二进制名（实测：mcode）。
    BINARY_CANDIDATES = ("mcode",)

    #: 无头入口（实测：mcode acp）。
    ACP_ENTRY_ARGS = ("acp",)

    #: 权限用的 config option id。
    PERMISSION_CONFIG_ID = PERMISSION_CONFIG_ID

    #: 平台权限档 → permissionMode 取值。
    PERMISSION_MODE_VALUES = PERMISSION_MODE_VALUES

    #: MCode 的会话模式（实测）。
    SESSION_MODES = SESSION_MODES

    #: 续跑优先 resume。
    PREFER_RESUME = True

    def __init__(self, client_name=CLIENT_NAME, client_version=CLIENT_VERSION, permission_mode="ask"):
        self.client_name = client_name
        self.client_version = client_version
        #: 平台这次要的权限档（ask/auto/bypass）。默认 ask：
        #: MCode 的 permissionMode 实测默认是 bypassPermissions，平台必须显式下发，
        #: 不能靠默认。
        self.permission_mode = permission_mode

    # ------------------------------------------------------------------ 权限档

    def permission_mode_value(self, mode=None) -> str:
        """平台权限档 → MCode 的 permissionMode 取值。

        ask→default、auto→auto、bypass→bypassPermissions。**不认识的档位抛错**，
        不许瞎猜一个默认值。
        """
        raw = mode if mode is not None else self.permission_mode
        key = str(raw or "").strip().lower()
        value = self.PERMISSION_MODE_VALUES.get(key)
        if value is None:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "MCode 的 permissionMode 不认识这个权限档: %r（可用: %s）"
                % (raw, ", ".join(sorted(self.PERMISSION_MODE_VALUES))),
                details={
                    "harness": self.name,
                    "requested_mode": str(raw),
                    "known_modes": sorted(self.PERMISSION_MODE_VALUES),
                    "config_id": self.PERMISSION_CONFIG_ID,
                },
            )
        return value

    def startup_config_params(self, session_id) -> list:
        """握手后显式把 permissionMode 下发成 ask（default）。

        2026-12-15 实测（tests/probes/logs/m9/mcode-round.json）：session/new 的
        configOptions 字段被对端忽略，会话仍停在 bypassPermissions；单独发
        session/set_config_option 才真的变成 default（响应里的 currentValue 也是
        default）。平台不跑 auto/yolo，所以启动一律用 ask，由平台权限策略裁决。
        """
        return [self.set_config_option_params(session_id, "ask")]

    def set_config_option_params(self, session_id, mode=None) -> dict:
        """session/set_config_option 的参数：改 permissionMode。

        形状 {sessionId, configId, value}（configId+value 这个形状在 Kimi 上实测通过，
        见 tests/probes/logs/m7/kimi-config-option-probe.json；**MCode 上未实测**）。
        平台当前驱动（platform/host/acp.py）还没有 set_config_option 的调用点，
        这个方法先备着，后续驱动接上就用它。
        """
        return {
            "sessionId": session_id,
            "configId": self.PERMISSION_CONFIG_ID,
            "value": self.permission_mode_value(mode),
        }

    # ------------------------------------------------------------------ 进程入口

    @classmethod
    def resolve_binary(cls, path=None, extra_dirs=None):
        """找 mcode 可执行文件，找不到返回 None。"""
        search_dirs = []
        raw_path = path if path is not None else os.environ.get("PATH", "")
        for chunk in str(raw_path).split(os.pathsep):
            chunk = chunk.strip()
            if chunk:
                search_dirs.append(Path(chunk))
        for directory in extra_dirs or ():
            search_dirs.append(Path(directory))
        for name in cls.BINARY_CANDIDATES:
            for directory in search_dirs:
                candidate = directory / name
                try:
                    if candidate.is_file() and os.access(str(candidate), os.X_OK):
                        return str(candidate)
                except OSError:
                    continue
        return None

    @classmethod
    def launch_argv(cls, binary=None):
        """起 ACP 进程的 argv：<二进制> acp。"""
        if binary is None:
            binary = cls.BINARY_CANDIDATES[0]
        return [str(binary)] + list(cls.ACP_ENTRY_ARGS)

    @classmethod
    def exec_argv(cls, binary=None, prompt=None, extra_args=None):
        """一次性只读阶段的 argv：mcode exec [prompt]。

        **只用于"不需要交互"的一次性只读阶段，且必须配快照比对**
        （v6 第 3.6 节）。headless 不支持 ask 权限：遇到待处理的问卷或权限请求会失败。
        """
        if binary is None:
            binary = cls.BINARY_CANDIDATES[0]
        argv = [str(binary)] + list(EXEC_ENTRY_ARGS)
        if prompt:
            argv.append(str(prompt))
        argv.extend(str(item) for item in (extra_args or ()))
        return argv

    @staticmethod
    def exec_stage_allowed(*, readonly, snapshot_compared):
        """exec 阶段能不能用：必须是只读阶段，且配了快照比对。

        返回 (bool, reason)。两个条件缺一不可（v6 第 3.6 节）。
        """
        if not readonly:
            return False, "mcode exec 只用于只读阶段"
        if not snapshot_compared:
            return False, "mcode exec 必须配快照比对"
        return True, "只读阶段且已配快照比对"

    # ------------------------------------------------------------------ 请求

    def initialize_params(self) -> dict:
        """initialize 参数。

        形状与 Kimi 相同（protocolVersion 1 + clientCapabilities.fs + clientInfo）。
        **不声明 elicitation**：platform/host/acp.py 目前不接管 elicitation/create
        （固定回 -32601），声明了也答不了。
        """
        return {
            "protocolVersion": 1,
            "clientCapabilities": {
                "fs": {"readTextFile": True, "writeTextFile": False},
                "terminal": False,
            },
            "clientInfo": {"name": self.client_name, "version": self.client_version},
        }

    def session_new_params(self, cwd, mcp_servers) -> dict:
        """session/new 参数：cwd + mcpServers，**外加 permissionMode 这个 config option**。

        任务书口径：permissionMode 作为 config option 出现在 session/new 的参数里。
        **字段名未实测**：ACP 规范里 session/new 没有"随请求下发 config 选项"这一说，
        这里是按任务书要求给的形状（configOptions: [{id, value}]）；
        若 MCode 拒收这个字段，后续驱动改走 session/set_config_option
        （见 set_config_option_params，形状同样未实测）。

        为什么要显式带：实测 MCode 的 permissionMode 当前值是 bypassPermissions，
        平台必须自己下发 ask（v6 第 3.3 节：不能靠默认）。
        """
        params = {
            "cwd": str(cwd),
            "mcpServers": [self._normalize_server(item) for item in (mcp_servers or [])],
        }
        params["configOptions"] = [
            {
                "id": self.PERMISSION_CONFIG_ID,
                "value": self.permission_mode_value(),
            }
        ]
        return params

    def resume_params(self, session_id, cwd, mcp_servers) -> dict:
        """session/resume 参数（续跑优先 resume）。

        形状 {cwd, sessionId, mcpServers}，按 ACP 通用形状写，**MCode 上未实测**。
        """
        return {
            "cwd": str(cwd),
            "sessionId": session_id,
            "mcpServers": [self._normalize_server(item) for item in (mcp_servers or [])],
        }

    def prompt_params(self, session_id, text) -> dict:
        """session/prompt 参数：sessionId + 内容块数组。"""
        return {
            "sessionId": session_id,
            "prompt": [{"type": "text", "text": text}],
        }

    def cancel_params(self, session_id) -> dict:
        """session/cancel 参数：sessionId（按 ACP 通用形状，**MCode 上未实测**）。"""
        return {"sessionId": session_id}

    def set_mode_params(self, session_id, mode) -> dict:
        """session/set_mode 参数。

        **MCode 的权限不靠会话模式**（靠 config option permissionMode），所以这里
        不做平台档位的映射：
        - `default` 原样透传（实测存在的会话模式）；
        - `plan` 明确拒绝：MCode 的 plan 是"先出计划"，与平台只读档语义不同，
          平台只读档走 ask（permissionMode=default）＋ 平台拒写（v6 第 3.7 节）；
        - 其余一律报错，不许静默当成别的模式。
        """
        raw = str(mode or "").strip()
        key = raw.lower()
        if key == "default":
            return {"sessionId": session_id, "modeId": "default"}
        if key == "plan":
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "MCode 的权限由 config option permissionMode 控制，不是会话模式；"
                "平台只读档用 ask（permissionMode=default）＋ 平台拒写补偿档",
                details={
                    "harness": self.name,
                    "requested_mode": raw,
                    "compensation": "ask+deny_writes",
                    "config_id": self.PERMISSION_CONFIG_ID,
                    "note": "permission_is_config_option",
                },
            )
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "MCode 的会话模式只有 %s，不认识 %r" % (", ".join(self.SESSION_MODES), raw),
            details={
                "harness": self.name,
                "requested_mode": raw,
                "session_modes": list(self.SESSION_MODES),
            },
        )

    # ------------------------------------------------------------------ 解析

    def parse_update(self, update) -> list:
        """把一条 session/update 的 update 对象解析成事件规格列表。

        实测到的 kind：agent_message_chunk / agent_thought_chunk / tool_call /
        tool_call_update / session_info_update / available_commands_update /
        usage_update。未识别的 kind 不丢，原样记成 acp.session.update。

        **usage_update 不单独抽 usage**：MCode 的 usage 字段形状没实测过
        （Kimi 实测是 {"used","size"}），这里整条原样落进 acp.session.update 的
        payload，信息不丢。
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
            return [
                {
                    "type": "tool.call.started",
                    "payload": {
                        "tool_call_id": update.get("toolCallId"),
                        "tool_name": update.get("name"),
                        "tool_kind": update.get("kind"),
                        "status": update.get("status"),
                        "raw_input": update.get("rawInput"),
                    },
                }
            ]

        if kind == "tool_call_update":
            status = update.get("status")
            # 只有终态（或旧形状无 status）才记完成；in_progress/pending 等
            # 中间分片收入 acp.session.update，避免每片输出都变成一条假完成。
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

        return [
            {
                "type": "acp.session.update",
                "payload": {"session_update": kind, "update": update},
            }
        ]

    # ------------------------------------------------------------------ 提问

    def question_from_request(self, params):
        """从 ACP 表单请求（elicitation/create）里取出问题。

        按 ACP 通用形状写：{mode: "form", message, requestedSchema: {properties: {...}}}，
        字段的 description/title 是问题，oneOf/enum 是选项。
        **MCode 上的具体字段未实测**（M1 的一轮实跑没抓到提问）。
        """
        if not isinstance(params, dict):
            return None
        schema = params.get("requestedSchema")
        properties = schema.get("properties") if isinstance(schema, dict) else None
        if not isinstance(properties, dict) or not properties:
            return None
        message = params.get("message")
        questions = []
        for field, spec in properties.items():
            spec = spec if isinstance(spec, dict) else {}
            choices = []
            for option in spec.get("oneOf") or []:
                if isinstance(option, dict) and option.get("const") is not None:
                    choices.append(option.get("const"))
            if not choices:
                for option in spec.get("enum") or []:
                    choices.append(option)
            questions.append(
                {
                    "field": field,
                    "header": spec.get("title"),
                    "question": spec.get("description") or spec.get("title") or message,
                    "options": choices,
                }
            )
        return {"source": "elicitation_form", "message": message, "questions": questions}

    def is_question_request(self, params) -> bool:
        """这个反向请求是不是提问表单。"""
        return self.question_from_request(params) is not None

    # ------------------------------------------------------------------ 权限

    def permission_options(self, params) -> list:
        """取出 session/request_permission 的选项列表。

        **MCode 上的选项 kind 未实测**（M1 的一轮实跑没收到过权限请求），这里只透传。
        """
        if not isinstance(params, dict):
            return []
        options = params.get("options")
        if not isinstance(options, list):
            return []
        return [item for item in options if isinstance(item, dict)]

    def allow_option(self, options) -> dict:
        """挑一个允许类选项。

        **未实测**：MCode 的选项 kind 没抓到。按 ACP 契约"允许类选项的 kind 以 allow 开头"
        判定（同 Kimi 的处理），只读阶段默认 deny_all 时不走这条路径。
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
        """把一个 MCP server 条目整成实测的形状。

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
