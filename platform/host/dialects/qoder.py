#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Qoder CN dialect：Qoder CLI CN（qoderclicn）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。

**证据分级**（本文件里每条形状都标了出处；没实测的写「未实测」，不许当成已验证）：

- 已实测（本机 2026-12-11，证据 tests/probes/logs/qoder/probe.json）：
  - 入口 `qoderclicn --acp`（`--acp` 是隐藏标志，`--help` 里不显示）。
  - initialize 回 protocolVersion 1、agentInfo `qoder-cli-cn` 1.1.110、
    authMethods[`qoderclicn-login`]、agentCapabilities.sessionCapabilities
    {list/resume/close/delete/fork/additionalDirectories}、_meta.qoder.promptQueueing=true。
  - session/new 回 sessionId、modes.availableModes
    {default/acceptEdits/auto/dontAsk/yolo}、models、configOptions[mode/model]。
  - 一轮 turn 回 stopReason=end_turn；实测到的 update kind：
    available_commands_update / agent_thought_chunk / agent_message_chunk /
    tool_call / tool_call_update。
  - 权限请求 session/request_permission 的选项 kind：allow_always / allow_once /
    reject_once（所以 allow 前缀判定在 Qoder 上与实测一致，不像 Kimi 那样有分歧）。
- 来自 Antumi 的实机录制（reference/repos/antumi/.../qoder/fixtures/，2026-12-04
  qoderclicn 1.1.105）：
  - 提问：一条 session/update 的 tool_call（title=`Ask user`，
    _meta.qoder.toolName=AskUserQuestion，rawInput.questions）+ 一条
    elicitation/create 表单请求（mode=form，message=`Answer Questions`，
    字段 title/description/oneOf）。
  - session/resume 的参数形状 {cwd, sessionId, mcpServers}。
  - 会话丢失：`Invalid session identifier "<id>"...`（-32602，data.code=
    INVALID_SESSION_IDENTIFIER）→ 平台走 handoff。
  - 未登录：session/new 回 -32000 `Authentication required`。
- 来自 v6 第 3.4/3.6/3.7 节与 M9 契约第 4 节（**未在本平台实跑**）：
  - 二进制名按 `qoderclicn` 找（`qodercn` 只是 npm 派发名）；配置目录 `~/.qoder-cn`，
    可用 `QODERCN_CONFIG_DIR` 覆盖。
  - **没有 plan 模式**：只读靠 ask（会话模式 default）＋ 平台拒写（补偿档，硬约束 38）。
  - 一轮内串行；取消后有 3 秒宽限再终止。
  - 桌面版登录不算命令行登录，必须单独 `qoderclicn login`。

**未实测、留待后续任务**：
  - session/set_mode 的线上形状（Antumi 录制里 Qoder 用的是 session/set_config_option
    {configId:"mode", value:"yolo"}；本平台 acp.py 固定发 session/set_mode，本 dialect
    按平台既有形状给出 modeId，**未在 Qoder 上实跑过**）。
  - elicitation/create 表单的平台侧应答：platform/host/acp.py 目前不接管这个方法
    （固定回 -32601），所以本 dialect **不声明** elicitation 能力，提问只靠
    tool_call 的 title=`Ask user` 识别。
  - 登录状态判定用的是配置目录里的 `.auth` 目录（Antumi 源码的登出脚本删的就是它）；
    CLI 自带 `qoderclicn status -o json`（回 logged_in），本 dialect 没用它，
    判定依据标注为「按源码形状推断」。

只用标准库，零依赖。
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

# 导入约定：platform/ 放进 sys.path 后按 core.errors 导入。
_HERE = Path(__file__).resolve().parent
_PLATFORM_DIR = str(_HERE.parent.parent)
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import ErrorCategory, PlatformError  # noqa: E402

from . import AcpDialect

__all__ = [
    "QoderDialect",
    "CancelGrace",
    "CANCEL_GRACE_SECONDS",
    "BINARY_CANDIDATES",
    "ACP_ENTRY_ARGS",
]


#: 平台作为 ACP 客户端的自报身份。
CLIENT_NAME = "model-cafe"
CLIENT_VERSION = "0.1.0"

#: 二进制名候选（按顺序找）。**qoderclicn 优先**：v6 第 3.4 节与 M9 契约第 4 节都说
#: 要按二进制名找，不要只找 qodercn（qodercn 只是 npm 派发名）。
BINARY_CANDIDATES = ("qoderclicn", "qodercn")

#: 无头入口的隐藏标志（--help 里不显示）。
ACP_ENTRY_ARGS = ("--acp",)

#: 取消后的宽限秒数（取消后 3 秒宽限再终止）。
CANCEL_GRACE_SECONDS = 3.0


class CancelGrace:
    """取消后的宽限计时器（时钟可注入，测试不必真睡 3 秒）。

    契约：取消请求发出后给 harness 3 秒自己收尾，超时才终止进程。
    """

    def __init__(self, grace=CANCEL_GRACE_SECONDS, clock=None):
        self.grace = float(grace)
        self._clock = clock if clock is not None else time.monotonic
        self._started_at = None

    def start(self):
        """记下取消时刻并返回自己（可链式调用）。"""
        self._started_at = self._clock()
        return self

    def elapsed(self):
        """取消后已经过的秒数；还没 start 过算 0。"""
        if self._started_at is None:
            return 0.0
        return max(0.0, self._clock() - self._started_at)

    def expired(self):
        """宽限是否已过（可以终止进程了）。"""
        return self.elapsed() >= self.grace

    def remaining(self):
        """还剩多少秒宽限；不低于 0。"""
        return max(0.0, self.grace - self.elapsed())


class QoderDialect(AcpDialect):
    """Qoder CN（qoderclicn）的 ACP dialect。"""

    name = "qoder"

    #: 二进制名候选（第一个是首选）。
    BINARY_CANDIDATES = BINARY_CANDIDATES

    #: 无头入口标志。
    ACP_ENTRY_ARGS = ACP_ENTRY_ARGS

    #: 配置目录环境变量与默认目录名。
    CONFIG_DIR_ENV = "QODERCN_CONFIG_DIR"
    DEFAULT_CONFIG_DIR_NAME = ".qoder-cn"

    #: 凭据目录名（Antumi 的登出脚本删的就是这个目录）。
    AUTH_DIR_NAME = ".auth"

    #: 取消后的宽限秒数。
    CANCEL_GRACE_SECONDS = CANCEL_GRACE_SECONDS

    #: 一轮内串行（不并发发提示词）。
    PARALLEL_TURNS = False

    #: 提问的 tool_call 标题（实测：Ask user）。
    QUESTION_TITLE = "Ask user"

    #: 未登录时的下一步提示。
    LOGIN_HINT = "请先在终端跑 `qoderclicn login`（桌面版已登录不算命令行登录），再重试。"

    #: 平台模式 → Qoder 会话模式（实测 availableModes：
    #: default/acceptEdits/auto/dontAsk/yolo；v6 第 3.4 节：ask→default、
    #: acceptEdits 与 auto 同名、bypass→yolo）。**没有 plan**。
    MODE_MAP = {
        "ask": "default",
        "default": "default",
        "acceptedits": "acceptEdits",
        "auto": "auto",
        "dontask": "dontAsk",
        "yolo": "yolo",
        "bypass": "yolo",
    }

    #: Qoder 没有 plan 模式时的补偿说明（硬约束 38：显式降级，不许静默）。
    NO_PLAN_MODE_NOTE = (
        "Qoder CN 没有 plan 模式：只读/计划阶段用 ask（会话模式 default）＋"
        "平台拒写补偿档（v6 第 3.7 节 Qoder 列：ask ＋ 拒写）。"
    )

    def __init__(self, client_name=CLIENT_NAME, client_version=CLIENT_VERSION):
        self.client_name = client_name
        self.client_version = client_version

    # ------------------------------------------------------------------ 进程入口

    @classmethod
    def resolve_binary(cls, path=None, extra_dirs=None):
        """按 BINARY_CANDIDATES 的顺序找可执行文件，找不到返回 None。

        先找 qoderclicn（**实测的二进制名**），再退回 qodercn（npm 派发名）。
        """
        names = list(cls.BINARY_CANDIDATES)
        search_dirs = []
        raw_path = path if path is not None else os.environ.get("PATH", "")
        for chunk in str(raw_path).split(os.pathsep):
            chunk = chunk.strip()
            if chunk:
                search_dirs.append(Path(chunk))
        for directory in extra_dirs or ():
            search_dirs.append(Path(directory))
        for name in names:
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
        """起进程用的 argv：<二进制> --acp（隐藏标志）。"""
        if binary is None:
            binary = cls.BINARY_CANDIDATES[0]
        return [str(binary)] + list(cls.ACP_ENTRY_ARGS)

    # ------------------------------------------------------------------ 登录状态

    def config_dir(self, env=None):
        """配置目录：QODERCN_CONFIG_DIR 优先，否则 ~/.qoder-cn。"""
        environ = os.environ if env is None else env
        raw = (environ.get(self.CONFIG_DIR_ENV) or "").strip()
        if raw:
            return Path(raw).expanduser()
        return Path.home() / self.DEFAULT_CONFIG_DIR_NAME

    def login_state(self, env=None):
        """查命令行登录状态。

        判据：配置目录下的 `.auth` 目录存在且非空（Antumi 源码的登出脚本删的就是它，
        本机 ~/.qoder-cn/.auth 也是这个形状）。**这是按源码形状推断，不是实跑登录态查询**；
        CLI 自带的 `qoderclicn status -o json`（回 logged_in）本 dialect 没用。

        返回 {"logged_in": bool, "config_dir": str, "reason": str, "source": str}。
        """
        directory = self.config_dir(env)
        auth = directory / self.AUTH_DIR_NAME
        logged_in = False
        try:
            logged_in = auth.is_dir() and any(auth.iterdir())
        except OSError:
            logged_in = False
        if logged_in:
            reason = "配置目录 %s 下有 %s，命令行已登录" % (directory, self.AUTH_DIR_NAME)
        else:
            reason = "配置目录 %s 下没有 %s，命令行未登录" % (directory, self.AUTH_DIR_NAME)
        return {
            "logged_in": bool(logged_in),
            "config_dir": str(directory),
            "reason": reason,
            "source": "config_dir_auth",
        }

    def ensure_logged_in(self, env=None):
        """未登录就抛明确错误（带「未登录」字样与下一步提示）。"""
        state = self.login_state(env)
        if state["logged_in"]:
            return state
        raise PlatformError(
            ErrorCategory.AUTH_FAILED,
            "Qoder CN 未登录：%s。%s" % (state["reason"], self.LOGIN_HINT),
            details={
                "harness": self.name,
                "config_dir": state["config_dir"],
                "next_step": "qoderclicn login",
                "login_source": state["source"],
            },
        )

    @staticmethod
    def is_auth_required_error(message):
        """从错误文本里认「未登录」（实测：-32000 Authentication required）。"""
        text = str(message or "").lower()
        return "authentication required" in text or "not logged in" in text

    def auth_required_error(self, message=None):
        """把对端的未登录错误翻译成平台错误（含「未登录」与下一步）。"""
        return PlatformError(
            ErrorCategory.AUTH_FAILED,
            "Qoder CN 未登录：%s%s"
            % (str(message or "对端要求登录"), self.LOGIN_HINT),
            details={
                "harness": self.name,
                "next_step": "qoderclicn login",
                "source_message": str(message or ""),
            },
        )

    # ------------------------------------------------------------------ 会话丢失

    #: 会话丢失的报文特征（实测：Invalid session identifier ...）。
    SESSION_LOST_PATTERN = "invalid session identifier"

    #: 会话丢失时的动作：走 handoff（不硬失败）。
    SESSION_LOST_ACTION = "handoff"

    def is_session_lost_error(self, message):
        """是不是会话丢失（Invalid session identifier）。"""
        return self.SESSION_LOST_PATTERN in str(message or "").lower()

    def session_lost_handoff(self, message=None):
        """会话丢失 → handoff 的结论（平台据此换路径，不把整条命令判死）。"""
        return {
            "session_lost": True,
            "action": self.SESSION_LOST_ACTION,
            "reason": str(message or ""),
            "harness": self.name,
        }

    # ------------------------------------------------------------------ 取消宽限

    def cancel_grace(self, clock=None):
        """新建一个取消宽限计时器（时钟可注入）。"""
        return CancelGrace(self.CANCEL_GRACE_SECONDS, clock=clock)

    @classmethod
    def cancel_grace_expired(cls, elapsed, grace=CANCEL_GRACE_SECONDS):
        """纯函数判定：取消后过了这么多秒，是否可以终止。"""
        return float(elapsed) >= float(grace)

    @classmethod
    def cancel_grace_remaining(cls, elapsed, grace=CANCEL_GRACE_SECONDS):
        """纯函数判定：还剩多少秒宽限。"""
        return max(0.0, float(grace) - float(elapsed))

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
        """session/new 参数：cwd + mcpServers（实测 probe 就是这个形状）。"""
        return {
            "cwd": str(cwd),
            "mcpServers": [self._normalize_server(item) for item in (mcp_servers or [])],
        }

    def resume_params(self, session_id, cwd, mcp_servers) -> dict:
        """session/resume 参数：{cwd, sessionId, mcpServers}（Antumi 实机录制形状）。"""
        return {
            "cwd": str(cwd),
            "sessionId": session_id,
            "mcpServers": [self._normalize_server(item) for item in (mcp_servers or [])],
        }

    def prompt_params(self, session_id, text) -> dict:
        """session/prompt 参数：sessionId + 内容块数组（实测 probe 形状）。"""
        return {
            "sessionId": session_id,
            "prompt": [{"type": "text", "text": text}],
        }

    def cancel_params(self, session_id) -> dict:
        """session/cancel 参数：sessionId（Antumi 实机录制形状）。"""
        return {"sessionId": session_id}

    def set_mode_params(self, session_id, mode) -> dict:
        """session/set_mode 参数。

        平台模式 → Qoder 会话模式（显式映射，见 MODE_MAP）。
        **plan 不许静默降级**：Qoder 没有 plan 模式，这里抛错，让调用方
        （runner 的模式锁）记下「不支持」并走 ask ＋ 拒写补偿档。
        """
        raw = (mode or "").strip()
        key = raw.lower()
        if key == "plan":
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                self.NO_PLAN_MODE_NOTE,
                details={
                    "harness": self.name,
                    "requested_mode": raw,
                    "compensation": "ask+deny_writes",
                    "note": "no_plan_mode",
                },
            )
        target = self.MODE_MAP.get(key)
        if target is None:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "Qoder CN 不认识这个模式: %r（可用: %s）"
                % (raw, ", ".join(sorted(set(self.MODE_MAP.values())))),
                details={
                    "harness": self.name,
                    "requested_mode": raw,
                    "known_modes": sorted(set(self.MODE_MAP.values())),
                },
            )
        return {"sessionId": session_id, "modeId": target}

    # ------------------------------------------------------------------ 解析

    def parse_update(self, update) -> list:
        """把一条 session/update 的 update 对象解析成事件规格列表。

        实测到的 kind：agent_message_chunk / agent_thought_chunk / tool_call /
        tool_call_update / available_commands_update。其余 kind 不丢，原样记成
        acp.session.update（沿用 Kimi 的处理方式，事件类型不新增）。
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
            payload = {
                "tool_call_id": update.get("toolCallId"),
                "tool_name": self.tool_name(update),
                "tool_kind": update.get("kind"),
                "status": update.get("status"),
                "raw_input": update.get("rawInput"),
            }
            title = update.get("title")
            if isinstance(title, str) and title:
                payload["title"] = title
            if self.is_question_update(update):
                # 提问识别（实测：title="Ask user"）。事件类型不新增，
                # 只在 tool.call.started 的载荷里标一下。
                payload["is_question"] = True
                payload["question"] = self.question_payload(update)
            return [{"type": "tool.call.started", "payload": payload}]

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

    def tool_name(self, update):
        """工具名（实测：Qoder 的 tool_call 常不带 name，名字在 title 或 rawInput.toolName）。

        顺序：显式 name → title=="Ask user" 归一成 AskUserQuestion →
        rawInput.toolName（MCP 工具的 mcp__server__tool）→ title → None。
        """
        if not isinstance(update, dict):
            return None
        name = update.get("name")
        if isinstance(name, str) and name:
            return name
        title = update.get("title")
        if isinstance(title, str) and title:
            if title == self.QUESTION_TITLE:
                return "AskUserQuestion"
            return title
        raw = update.get("rawInput")
        if isinstance(raw, dict):
            tool_name = raw.get("toolName")
            if isinstance(tool_name, str) and tool_name:
                return tool_name
        return None

    def is_question_update(self, update) -> bool:
        """这条 update 是不是提问（实测：tool_call 的 title 是 "Ask user"）。"""
        if not isinstance(update, dict):
            return False
        if update.get("sessionUpdate") != "tool_call":
            return False
        if update.get("title") == self.QUESTION_TITLE:
            return True
        meta = update.get("_meta")
        if isinstance(meta, dict):
            qoder = meta.get("qoder")
            if isinstance(qoder, dict) and qoder.get("toolName") == "AskUserQuestion":
                return True
        return False

    def question_payload(self, update):
        """从提问的 tool_call 里取出问题（实测 rawInput.questions 形状）。

        形状 [{header, question, multiSelect, options:[{label, description}]}]。
        """
        if not isinstance(update, dict):
            return None
        raw = update.get("rawInput")
        questions = raw.get("questions") if isinstance(raw, dict) else None
        if not isinstance(questions, list):
            return {"source": "tool_call", "questions": []}
        normalized = []
        for item in questions:
            if not isinstance(item, dict):
                continue
            options = []
            for option in item.get("options") or []:
                if isinstance(option, dict):
                    options.append(
                        {
                            "label": option.get("label"),
                            "description": option.get("description"),
                        }
                    )
            normalized.append(
                {
                    "header": item.get("header"),
                    "question": item.get("question"),
                    "multi_select": item.get("multiSelect"),
                    "options": options,
                }
            )
        return {"source": "tool_call", "questions": normalized}

    def question_from_request(self, params):
        """从 elicitation/create 表单请求里取出问题（Antumi 实机录制形状）。

        Qoder 的表单：message="Answer Questions"，requestedSchema.properties 里
        每个字段带 title/description/oneOf；**问题写在字段描述里**（v6 第 3.4 节）。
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

        实测 Qoder 的选项 kind：allow_always / allow_once / reject_once。
        """
        if not isinstance(params, dict):
            return []
        options = params.get("options")
        if not isinstance(options, list):
            return []
        return [item for item in options if isinstance(item, dict)]

    def allow_option(self, options) -> dict:
        """从选项里挑一个允许类选项（Qoder 实测 kind 以 allow 开头）。"""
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
