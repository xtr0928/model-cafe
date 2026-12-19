#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""助手的提议通道（M6 契约第 4 节）。

规矩：

- **只提议，不批准**：助手在这条路径上永远不批准任何命令，也不执行 L2 命令。
  L1 命令由控制面按平台策略自动放行（next_step=auto_executed），
  L2 命令停在 proposed，等人类在独立会话里批准（next_step=awaiting_human_approval）。
- **白名单**：命令类型必须在 platform.toml 的 [assistant].allow_commands 里。
  白名单外的命令**也要建一条 rejected 的命令记录**（审计要求留痕），
  并落 command.proposed 与 command.denied（reason=assistant_not_allowed）。
- **助手不可用**：[assistant] 段缺失或 enabled=false 时**不建命令**，
  直接返回 {"ok": False, "code": "assistant_disabled", "next_step": "refused"}。
- **expected_revision 由调用方给**：助手路径不许自己算 revision 冒充。
- 返回给助手的 next_step 是**封闭清单**：
  auto_executed（L1，已执行）／awaiting_human_approval（L2，停在 proposed）／
  refused（被拒，附 reason 与 explanation）。

只用标准库，零依赖。
"""

from __future__ import annotations

import os
import sys
import tomllib
from pathlib import Path

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from control.service import ASSISTANT_DEFAULT_ALLOW_COMMANDS  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.ids import new_id  # noqa: E402

__all__ = [
    "DEFAULT_ASSISTANT_NAME",
    "load_assistant_config",
    "propose_platform_command",
]

#: [assistant].name 的缺省值（契约第 1 节第 22 条）。
DEFAULT_ASSISTANT_NAME = "platform-helper"

#: 返回给助手的 next_step 取值（封闭清单）。
NEXT_AUTO_EXECUTED = "auto_executed"
NEXT_AWAITING_APPROVAL = "awaiting_human_approval"
NEXT_REFUSED = "refused"

#: 常见拒绝原因给助手看的一句话说明。
_EXPLANATIONS = {
    "assistant_not_allowed": (
        "命令类型不在助手的可提议白名单（[assistant].allow_commands）里，"
        "助手不能提议它；需要这条命令时请让人类在独立会话里提议。"
    ),
    "invalid_params": "params 里有该命令类型不允许的键；按参数白名单改正后重试。",
    "invalid_target": "target 的 kind 与 id 与该命令类型不匹配；改正后重试。",
    "secret_in_params": "params 里不许放密钥；只允许写环境变量名。",
    "unknown_type": "该命令类型未登记；助手不能提议未登记的命令。",
    "not_implemented": "该命令类型已登记但拒绝执行（能力还没接线）。",
    "l3_forbidden": "L3 高权限命令永远拒绝执行。",
    "illegal_bypass": "绕过门禁、伪造批准、篡改审计的命令永远拒绝。",
    "invalid_request": "请求体不合法（缺字段或字段类型不对）。",
    "approval_required": "命令需要人类批准，现在还没有批准。",
    "revision_conflict": "目标在提议之后变了（revision 不一致），命令没有执行。",
    "target_busy": "同一个目标上还有别的命令在跑，命令没有执行。",
    "failed": "命令执行失败（命令记录里是 failed）。",
}


def _fail(message, **details):
    """统一抛 PlatformError（PRECONDITION_FAILED）。"""
    return PlatformError(
        ErrorCategory.PRECONDITION_FAILED, message, details=details
    )


def load_assistant_config(path):
    """读 platform.toml 的 [assistant] 段。

    返回 {"enabled": bool, "name": str, "allow_commands": [str], "source": str}；
    文件不存在或没有 [assistant] 段 → 返回 None（助手不可用）。

    解析失败（文件坏了、字段类型不对）抛 PlatformError（PRECONDITION_FAILED）：
    配置写错要让人看见，不许悄悄当成"助手没启用"。
    """
    if not path:
        return None
    src = Path(path).expanduser()
    if not src.is_file():
        return None
    try:
        with open(src, "rb") as handle:
            data = tomllib.load(handle)
    except tomllib.TOMLDecodeError as exc:
        raise _fail(
            "platform.toml 解析失败：%s（%s）" % (src, exc),
            path=str(src),
            error=str(exc),
        ) from exc
    except OSError as exc:
        raise _fail(
            "platform.toml 读不了：%s（%s）" % (src, exc),
            path=str(src),
            error=str(exc),
        ) from exc

    section = data.get("assistant")
    if not isinstance(section, dict):
        # [assistant] 段缺失：助手不可用（不是错误）。
        return None

    enabled = section.get("enabled", True)
    if not isinstance(enabled, bool):
        raise _fail(
            "platform.toml 的 [assistant].enabled 必须是布尔值",
            path=str(src),
            enabled=enabled,
        )

    name = section.get("name", DEFAULT_ASSISTANT_NAME)
    if not isinstance(name, str) or not name:
        raise _fail(
            "platform.toml 的 [assistant].name 必须是非空字符串",
            path=str(src),
            name=name,
        )

    allow = section.get("allow_commands")
    if allow is None:
        allow = list(ASSISTANT_DEFAULT_ALLOW_COMMANDS)
    elif not isinstance(allow, list):
        raise _fail(
            "platform.toml 的 [assistant].allow_commands 必须是数组",
            path=str(src),
            allow_commands=allow,
        )
    else:
        allow = [item for item in allow if isinstance(item, str)]

    return {
        "enabled": enabled,
        "name": name,
        "allow_commands": allow,
        "source": str(src),
    }


def _explanation(next_step, reason, detail):
    """给助手看的一句话说明（永远不是空串）。"""
    if detail:
        return detail
    if reason in _EXPLANATIONS:
        return _EXPLANATIONS[reason]
    if next_step == NEXT_AUTO_EXECUTED:
        return "L1 命令按平台策略自动放行，已经执行完成。"
    if next_step == NEXT_AWAITING_APPROVAL:
        return (
            "L2 命令已提议，停在 proposed：需要人类在独立会话里批准后才会执行；"
            "助手不能批准任何命令。"
        )
    return "命令被拒绝：%s" % (reason or "原因未记录")


def _assistant_view(outcome):
    """把控制面的结果翻成给助手看的结构（照 M6 契约第 4 节）。

    {"command_id", "action_hash", "risk", "state", "next_step",
     "reason", "explanation", "trust"}
    """
    command = outcome.get("command") or {}
    if not isinstance(command, dict):
        command = {}
    code = outcome.get("code")
    state = command.get("state")
    reason = outcome.get("reason")
    explanation = outcome.get("explanation")

    if state == "executed":
        next_step = NEXT_AUTO_EXECUTED
    elif state == "proposed":
        next_step = NEXT_AWAITING_APPROVAL
    else:
        next_step = NEXT_REFUSED

    if code in ("invalid_request", "failed"):
        # 这两个 code 的 reason 是给人看的一句话，理由字段放机器读的原因。
        detail = reason if isinstance(reason, str) else None
        reason = code
        if not explanation:
            explanation = detail

    if next_step != NEXT_REFUSED:
        # 没被拒就没有拒绝理由。
        reason = None
    elif not reason:
        reason = code

    if not explanation:
        explanation = _explanation(next_step, reason, None)

    return {
        "command_id": command.get("command_id"),
        "action_hash": command.get("action_hash"),
        "risk": command.get("risk"),
        "state": state,
        "next_step": next_step,
        "reason": reason,
        "explanation": explanation,
        "trust": "data",
    }


def propose_platform_command(
    control_plane,
    *,
    type,
    target,
    parameters,
    expected_revision,
    reason,
    assistant_name=None,
):
    """助手唯一的写入口：向控制面提议一条命令。

    - requester 固定是 {"type": "assistant", "id": "assistant:" + assistant_name}。
    - 助手不可用（[assistant] 段缺失或 enabled=false）→ 不建命令，
      返回 {"ok": False, "code": "assistant_disabled", "next_step": "refused"}。
    - 白名单外的命令类型 → 仍然建一条 rejected 的命令记录（审计留痕），
      并落 command.proposed 与 command.denied（reason=assistant_not_allowed）。
    - L2 命令停在 proposed：助手路径不批准、不执行。
    - expected_revision 由调用方给：助手路径不许自己算 revision 冒充。
    - assistant_name 缺省取 platform.toml 的 [assistant].name，再缺省 platform-helper。
    """
    config = getattr(control_plane, "assistant_config", None)
    if not isinstance(config, dict) or not config.get("enabled"):
        return {"ok": False, "code": "assistant_disabled", "next_step": NEXT_REFUSED}

    if assistant_name is None:
        assistant_name = config.get("name") or DEFAULT_ASSISTANT_NAME
    if not isinstance(assistant_name, str) or not assistant_name:
        return {
            "ok": False,
            "code": "invalid_request",
            "next_step": NEXT_REFUSED,
            "reason": "invalid_request",
            "explanation": "assistant_name 必须是非空字符串。",
            "trust": "data",
        }

    request = {
        "command_id": new_id("command"),
        "type": type,
        "target": target,
        "params": parameters if isinstance(parameters, dict) else {},
        "expected_revision": expected_revision,
        "requester": {"type": "assistant", "id": "assistant:" + assistant_name},
        "dry_run": False,
        "reason": reason if isinstance(reason, str) else "",
    }

    outcome = control_plane.propose(request, requester_type="assistant")
    if outcome.get("code") == "assistant_disabled":
        # 控制面说助手不可用：不建命令，直接回助手。
        return {"ok": False, "code": "assistant_disabled", "next_step": NEXT_REFUSED}
    return _assistant_view(outcome)
