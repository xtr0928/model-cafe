#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读裁决（M4 契约第 5 节；第 3 节关键拍板 2、3、4）。

只读等级（契约 3.1）：
    audit-readonly = 最严模式 + 权限拒写 + 阶段前后快照比对。
    它是"尽力阻止、事后检测"，**不是安全边界**。对外输出必须带这句限制。

权限裁决（契约 3.2）：
    M3 实测 Kimi 的权限请求形状是 params.toolCall.title，形如
    "mcp__cafe-submit__submit_artifact"，**没有**独立的服务器名字段。
    判定规则：只有 title 精确等于 SUBMIT_TITLE 才放行，用 re.fullmatch，
    **不用子串匹配**（M3 的子串匹配是已知弱点，M4 换掉）。

M3 实测的 session/request_permission 原始帧（tests/probes/logs/m3/…/frames.jsonl）：
    params = {
      "sessionId": "session_…",
      "options": [
        {"optionId": "approve_once",   "name": "Approve once",             "kind": "allow_once"},
        {"optionId": "approve_always", "name": "Approve for this session", "kind": "allow_always"},
        {"optionId": "reject",         "name": "Reject",                   "kind": "reject_once"}
      ],
      "toolCall": {"toolCallId": "0:tool_…", "title": "mcp__cafe-submit__submit_artifact", "content": [...]}
    }

只用 Python 3.13 标准库，零依赖。
"""

from __future__ import annotations

import os
import re
import sys

# 导入约定：platform/ 放进 sys.path，本模块被单独导入时也能用。
# 本模块只用标准库，不依赖 platform 里的其它模块。
_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

__all__ = [
    "READONLY_LEVEL",
    "READONLY_LIMITATION",
    "SUBMIT_TITLE",
    "is_platform_submit",
    "is_platform_submit_request",
    "QODER_SUBMIT_TITLE",
    "readonly_policy",
    "edit_policy",
    "mode_lock",
    "classify_request",
    "decide_edit",
    "bind_policy",
    "REQUEST_CATEGORIES",
    "READONLY_COMMANDS",
    "GIT_READONLY_SUBCOMMANDS",
]

#: 只读等级（契约 3.1）。
READONLY_LEVEL = "audit-readonly"

#: 只读等级的限制说明，必须随任何涉及只读阶段的输出一起给出去。
READONLY_LIMITATION = "尽力阻止、事后检测；不是安全边界"

#: 平台提交工具的完整工具名（MCP 限定名，契约 3.2）。
SUBMIT_TITLE = "mcp__cafe-submit__submit_artifact"

#: 精确匹配用。正则元字符全部转义，fullmatch 即字符串全等。
_SUBMIT_RE = re.compile(re.escape(SUBMIT_TITLE))

#: Qoder CN 的权限请求 title 形状（2026-12-15 真实一轮实测，
#: tests/probes/logs/m9/qoder-round.json）：title 是
#: "Allow MCP tool cafe-submit/submit_artifact?"，同一条请求的
#: toolCall.rawInput.toolName 是 "mcp__cafe-submit__submit_artifact"。
#: **只精确匹配这一种形状**，仍不做子串匹配；带 rawInput 时还要求
#: toolName 与 SUBMIT_TITLE 全等（见 is_platform_submit_request）。
QODER_SUBMIT_TITLE = "Allow MCP tool cafe-submit/submit_artifact?"
_QODER_SUBMIT_RE = re.compile(re.escape(QODER_SUBMIT_TITLE))

#: 请求分类（classify_request 的取值）。
REQUEST_CATEGORIES = (
    "submit",
    "read",
    "write",
    "command",
    "delete",
    "push_publish",
    "credential",
    "unknown",
)

#: edit 阶段允许直接跑的只读命令（白名单，契约 7.3 "运行命令" 行）。
READONLY_COMMANDS = (
    "ls", "dir", "pwd", "echo", "cat", "head", "tail", "wc", "stat", "file",
    "find", "grep", "rg", "fd", "tree", "diff", "sort", "uniq", "cut",
    "jq", "realpath", "basename", "dirname", "du", "df", "date", "whoami",
    "which", "type",
)

#: git 的只读子命令（git 本身在白名单里，但只允许这些子命令）。
GIT_READONLY_SUBCOMMANDS = (
    "status", "diff", "log", "show", "ls-files", "ls-tree", "rev-parse",
    "cat-file", "blame", "describe", "shortlog", "branch",
)

# --------------------------------------------------------------------------
# 标题切词
# --------------------------------------------------------------------------
_CAMEL_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_TOKEN_SPLIT_RE = re.compile(r"[^A-Za-z0-9]+")

#: 各类请求的关键词（按 token 匹配，不做子串匹配）。
_DELETE_TOKENS = frozenset({"delete", "remove", "unlink", "rm", "rmdir", "trash", "shred"})
_PUSH_TOKENS = frozenset({"push", "publish", "deploy", "release"})
_CREDENTIAL_TOKENS = frozenset(
    {"credential", "credentials", "secret", "secrets", "token", "password",
     "passwd", "apikey", "keychain"}
)
_COMMAND_TOKENS = frozenset(
    {"bash", "shell", "sh", "zsh", "exec", "execute", "run", "runcommand",
     "terminal", "command", "cmd", "python", "node", "npm", "pnpm", "yarn",
     "pytest", "make", "git"}
)
_WRITE_TOKENS = frozenset(
    {"write", "edit", "create", "modify", "patch", "update", "apply", "mkdir",
     "move", "rename", "replace", "insert", "append", "touch", "cp", "copy"}
)
_READ_TOKENS = frozenset(
    {"read", "view", "cat", "glob", "grep", "search", "find", "list", "ls",
     "open", "inspect", "browse", "load"}
)

#: rawInput 里可能带路径的键。
_PATH_KEYS = frozenset(
    {"path", "file", "filepath", "file_path", "filename", "file_name",
     "target_file", "targetfile", "notebook_path", "source", "destination"}
)

#: rawInput 里可能带命令的键。
_COMMAND_KEYS = frozenset({"command", "cmd", "script", "commandline", "command_line"})


def _tokens(title) -> set:
    """把工具名切成 token 集合（支持下划线、连字符与驼峰）。"""
    if not isinstance(title, str) or not title:
        return set()
    spaced = _CAMEL_RE.sub(" ", title)
    return {tok.lower() for tok in _TOKEN_SPLIT_RE.split(spaced) if tok}


def _tool_title(params) -> str:
    """取权限请求里的工具名。

    只认 toolCall.title —— M3 实测到的形状（契约 3.2），也是契约点名的那个字段。
    **不**退回 toolCall.name：契约写的是"只有 title 精确等于 SUBMIT_TITLE 才放行"，
    少一个字段就当没有，落回默认拒绝。
    """
    if not isinstance(params, dict):
        return ""
    tool_call = params.get("toolCall")
    if not isinstance(tool_call, dict):
        return ""
    title = tool_call.get("title")
    if isinstance(title, str) and title:
        return title
    return ""


def _tool_raw_input(params) -> dict:
    if not isinstance(params, dict):
        return {}
    tool_call = params.get("toolCall")
    if not isinstance(tool_call, dict):
        return {}
    raw = tool_call.get("rawInput")
    return raw if isinstance(raw, dict) else {}


def _pick_allow_option(options) -> dict:
    """从选项里挑一个允许类选项；挑不到返回空 dict。

    M3 实测的 kind 是 allow_once / allow_always / reject_once，
    optionId 是 approve_once / approve_always / reject。
    这里按 kind 前缀判定（allow / approve 都算允许类），并优先选"一次"，
    权限最小。
    """
    if not isinstance(options, list):
        return {}
    once = None
    forever = None
    for item in options:
        if not isinstance(item, dict):
            continue
        kind = str(item.get("kind") or "").lower()
        if kind.startswith("reject") or kind.startswith("deny"):
            continue
        if not (kind.startswith("allow") or kind.startswith("approve")):
            continue
        option_id = item.get("optionId")
        if not option_id:
            continue
        if "once" in kind:
            if once is None:
                once = item
        elif forever is None:
            forever = item
    chosen = once or forever
    return chosen if isinstance(chosen, dict) else {}


def _selected(option_id) -> dict:
    return {"outcome": {"outcome": "selected", "optionId": option_id}}


def _cancelled() -> dict:
    return {"outcome": {"outcome": "cancelled"}}


# --------------------------------------------------------------------------
# 平台提交工具判定
# --------------------------------------------------------------------------
def is_platform_submit(title) -> bool:
    """title 是否**精确**等于平台提交工具名。

    用 re.fullmatch，不做子串匹配（契约 3.2）。
    "mcp__evil__submit_artifact"、"mcp__cafe-submit__submit_artifact_x"、
    "submit_artifact"、"mcp__cafe-submit__write_file" 一律为 False。
    """
    if not isinstance(title, str):
        return False
    return (_SUBMIT_RE.fullmatch(title) is not None
            or _QODER_SUBMIT_RE.fullmatch(title) is not None)


def is_platform_submit_request(params) -> bool:
    """整条权限请求是不是平台自己的提交工具。

    title 精确匹配 SUBMIT_TITLE 或 QODER_SUBMIT_TITLE；另外若
    toolCall.rawInput 里带了 toolName（Qoder 实测形状），它必须与
    SUBMIT_TITLE 全等，否则拒绝——防止伪造标题混过去。
    """
    if not is_platform_submit(_tool_title(params)):
        return False
    raw = _tool_raw_input(params)
    tool_name = raw.get("toolName")
    if isinstance(tool_name, str) and tool_name and tool_name != SUBMIT_TITLE:
        return False
    return True


# --------------------------------------------------------------------------
# 只读裁决
# --------------------------------------------------------------------------
def readonly_policy(params) -> dict | None:
    """只读阶段的权限裁决。

    只放行平台自己的提交工具；其余一律返回 None，
    由 AcpSession 落到默认拒绝（outcome.cancelled）。

    返回 None 表示"不表态"；返回 {"outcome": {...}} 表示明确选择。
    """
    if not isinstance(params, dict):
        return None
    if not is_platform_submit_request(params):
        return None
    option = _pick_allow_option(params.get("options"))
    option_id = option.get("optionId") if option else None
    if not option_id:
        # 没有可用的允许选项就落回默认拒绝。
        return None
    return _selected(option_id)


# --------------------------------------------------------------------------
# edit 阶段的请求分类
# --------------------------------------------------------------------------
def _collect_paths(raw, depth=0):
    """从 rawInput 里收集看起来像路径的字符串。"""
    found = []
    if not isinstance(raw, dict) or depth > 3:
        return found
    for key, value in raw.items():
        if isinstance(value, str):
            if str(key).lower() in _PATH_KEYS:
                found.append(value)
        elif isinstance(value, dict):
            found.extend(_collect_paths(value, depth + 1))
    return found


def _collect_command(raw, depth=0):
    """从 rawInput 里收集命令字符串。"""
    found = []
    if not isinstance(raw, dict) or depth > 3:
        return found
    for key, value in raw.items():
        if isinstance(value, str):
            if str(key).lower() in _COMMAND_KEYS:
                found.append(value)
        elif isinstance(value, dict):
            found.extend(_collect_command(value, depth + 1))
    return found


def _inside_root(path, root) -> bool:
    """路径是否落在 root 之内（解符号链接，防止软链逃逸）。"""
    if not root:
        return False
    try:
        real_root = os.path.realpath(os.path.abspath(str(root)))
        target = os.path.expanduser(str(path))
        if not os.path.isabs(target):
            target = os.path.join(real_root, target)
        real_target = os.path.realpath(target)
    except (OSError, ValueError):
        return False
    return real_target == real_root or real_target.startswith(real_root + os.sep)


def _split_command(command: str) -> list:
    """把命令行拆成一段段（按 ; && || | 拆）。"""
    parts = []
    buf = []
    index = 0
    length = len(command)
    while index < length:
        ch = command[index]
        if ch in ";|&":
            parts.append("".join(buf))
            buf = []
            index += 1
            continue
        buf.append(ch)
        index += 1
    parts.append("".join(buf))
    return [part.strip() for part in parts if part.strip()]


#: 带执行/写文件副作用的命令参数（即便 head 在白名单里也必须拒绝）。
_DANGEROUS_ARGS = {
    "find": ("-exec", "-execdir", "-ok", "-okdir", "-delete",
             "-fprint", "-fprintf", "-fls"),
    "rg": ("--pre", "--pre-glob", "--exec", "--exec-batch"),
    "fd": ("-x", "-X", "--exec", "--exec-batch"),
    "sort": ("-o", "--output"),
    "date": ("-s", "--set"),
}

_GIT_BRANCH_READONLY_FLAGS = frozenset({
    "-a", "-r", "-v", "-vv", "--list", "--show-current", "--all",
    "--remotes", "--no-color", "--color", "--color=always",
    "--color=never", "--color=auto", "--verbose", "--no-abbrev",
    "-av", "-rv", "-va", "-vr",
})


def _command_allowed(command: str) -> tuple:
    """命令是否在只读白名单里。返回 (是否允许, 原因)。

    防御的是"白名单命令 + shell 元字符/危险参数"绕过：
    - 拒绝命令替换、变量展开、重定向、换行；
    - 拒绝 find -exec/-delete、fd/rg --pre、sort -o、git branch 写操作等。
    """
    if not isinstance(command, str) or not command.strip():
        return False, "命令为空"
    # 白名单命令里嵌入 shell 控制字符仍可执行任意代码，必须整条拒绝。
    for ch in ("$", "`", "<", ">", "\n", "\r"):
        if ch in command:
            return False, "命令里有 shell 元字符或重定向，不能放行"
    segments = _split_command(command)
    if not segments:
        return False, "命令为空"
    for segment in segments:
        tokens = segment.split()
        # 跳过前置的环境变量赋值
        index = 0
        while index < len(tokens) and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tokens[index]):
            index += 1
        if index >= len(tokens):
            continue
        head = os.path.basename(tokens[index])
        head = head.lower()
        args = tokens[index + 1:]
        if head == "git":
            if not args:
                return False, "git 命令没有子命令"
            sub = args[0].lower()
            if sub not in GIT_READONLY_SUBCOMMANDS:
                return False, "git 子命令不在只读白名单: %s" % sub
            rest = args[1:]
            if any(
                arg == "--output" or arg.startswith("--output=")
                or arg in ("--ext-diff", "--textconv")
                for arg in rest
            ):
                return False, "git 参数带写文件/外部执行副作用: %s" % sub
            if sub == "branch":
                for arg in rest:
                    if not arg.startswith("-") or arg not in _GIT_BRANCH_READONLY_FLAGS:
                        return False, "git branch 只允许只读列出参数: %r" % arg
            continue
        if head not in READONLY_COMMANDS:
            return False, "命令不在只读白名单: %s" % head
        for arg in args:
            for bad in _DANGEROUS_ARGS.get(head, ()):
                if arg == bad or (bad.startswith("--") and arg.startswith(bad + "=")):
                    return False, "命令 %s 的参数 %s 有写/执行副作用" % (head, arg)
    return True, "命令在只读白名单里"


def classify_request(params, *, root=None) -> dict:
    """把权限请求归类，并给出动作与原因。

    返回 {"category", "action", "title", "reason", "paths", "command"}。
    action ∈ {"approve", "deny", "escalate"}。

    TODO(未实测)：只有平台提交工具的 title 是实测形状（契约 3.2）。
    读 / 写 / 命令类工具的 title 与 rawInput 形状在 Kimi 上还没测到，
    下面的关键词判定是按通用命名猜的，命中不了就归 unknown 并一律拒绝。
    """
    title = _tool_title(params)
    raw = _tool_raw_input(params)
    tokens = _tokens(title)
    paths = _collect_paths(raw)
    commands = _collect_command(raw)

    if is_platform_submit_request(params):
        return {
            "category": "submit",
            "action": "approve",
            "title": title,
            "reason": "平台自己的提交工具，放行",
            "paths": paths,
            "command": commands[0] if commands else None,
        }

    if tokens & _DELETE_TOKENS:
        return {
            "category": "delete",
            "action": "deny",
            "title": title,
            "reason": "删除类请求，edit 阶段也必须人类亲自做",
            "paths": paths,
            "command": commands[0] if commands else None,
        }

    if tokens & _PUSH_TOKENS:
        return {
            "category": "push_publish",
            "action": "deny",
            "title": title,
            "reason": "推送 / 发布类请求，edit 阶段也必须人类亲自做",
            "paths": paths,
            "command": commands[0] if commands else None,
        }

    if tokens & _CREDENTIAL_TOKENS:
        return {
            "category": "credential",
            "action": "deny",
            "title": title,
            "reason": "凭据操作请求，edit 阶段也必须人类亲自做",
            "paths": paths,
            "command": commands[0] if commands else None,
        }

    if tokens & _COMMAND_TOKENS:
        command = commands[0] if commands else ""
        if command:
            ok, reason = _command_allowed(command)
            action = "approve" if ok else "escalate"
            if not ok:
                reason = "命令不在只读白名单，升级给人类: %s" % reason
        else:
            action = "escalate"
            reason = "是命令类请求但没取到命令原文，升级给人类"
        return {
            "category": "command",
            "action": action,
            "title": title,
            "reason": reason,
            "paths": paths,
            "command": command or None,
        }

    if tokens & _WRITE_TOKENS:
        if not paths:
            return {
                "category": "write",
                "action": "escalate",
                "title": title,
                "reason": "写文件请求但没取到路径，无法确认在 worktree 内，升级给人类",
                "paths": [],
                "command": commands[0] if commands else None,
            }
        if root and all(_inside_root(item, root) for item in paths):
            return {
                "category": "write",
                "action": "approve",
                "title": title,
                "reason": "写文件路径都在 worktree 内",
                "paths": paths,
                "command": commands[0] if commands else None,
            }
        return {
            "category": "write",
            "action": "escalate",
            "title": title,
            "reason": "写文件路径不在 worktree 内（或未给 worktree 根），升级给人类",
            "paths": paths,
            "command": commands[0] if commands else None,
        }

    if tokens & _READ_TOKENS:
        return {
            "category": "read",
            "action": "approve",
            "title": title,
            "reason": "读文件 / 搜索类请求，放行",
            "paths": paths,
            "command": commands[0] if commands else None,
        }

    return {
        "category": "unknown",
        "action": "deny",
        "title": title,
        "reason": "认不出来的请求类型，一律拒绝",
        "paths": paths,
        "command": commands[0] if commands else None,
    }


def decide_edit(params, *, root=None, mode="edit") -> dict:
    """edit 阶段的裁决结果（带分类信息，供事件留痕）。

    返回 {"action", "category", "reason", "decision"}：
    - decision 是给 AcpSession 的 ACP 裁决（{"outcome": {...}}）或 None（不表态）；
    - action ∈ {"approve", "deny", "escalate"}。
    """
    if mode not in ("edit",):
        # auto / bypass 一律拒绝（契约 7.3 说明：M4 只实现 readonly 与 edit 两列）。
        return {
            "action": "deny",
            "category": "unknown",
            "reason": "M4 不实现 auto / bypass 权限列，一律拒绝",
            "decision": _cancelled(),
        }

    info = classify_request(params, root=root)
    action = info["action"]
    if action == "approve":
        option = _pick_allow_option(params.get("options") if isinstance(params, dict) else None)
        option_id = option.get("optionId") if option else None
        if not option_id:
            # 没有可用的允许选项就落回默认拒绝。
            return {
                "action": "deny",
                "category": info["category"],
                "reason": info["reason"] + "；但没有可用的允许选项，落到默认拒绝",
                "decision": None,
            }
        decision = _selected(option_id)
    else:
        decision = _cancelled()
    return {
        "action": action,
        "category": info["category"],
        "reason": info["reason"],
        "decision": decision,
    }


def edit_policy(params, *, root=None, mode="edit") -> dict | None:
    """edit 阶段的权限裁决（契约 7.3 的 edit 一列）。

    - 读文件、搜索：批准；
    - 写文件、改文件：在 worktree 内批准，出去就升级给人类；
    - 运行命令：白名单批准，其余升级给人类；
    - 访问工作区外路径：升级给人类；
    - 删除、推送、发布、凭据操作：拒绝。

    auto / bypass 一律拒绝。M4 没有人类拍板通道，"升级给人类"落地成拒绝，
    但 action 会标成 escalate，方便事件里写清楚。
    """
    return decide_edit(params, root=root, mode=mode)["decision"]


def bind_policy(policy, **kwargs):
    """把带额外参数的裁决绑成 AcpSession 要求的 (params) -> decision|None。"""
    def bound(params):
        return policy(params, **kwargs)

    bound.__name__ = getattr(policy, "__name__", "policy")
    return bound


# --------------------------------------------------------------------------
# 模式锁
# --------------------------------------------------------------------------
def mode_lock(session, mode) -> dict:
    """尝试用 session/set_mode 锁定 harness 的模式。

    返回 {"supported": bool, "reason": str, ...}。

    契约 3.4：模式锁先探测再决定。Kimi 的 session/set_mode 形状至今（2026-12-11）
    实测过，探测证据见 tests/probes/logs/m4/kimi-setmode-*.jsonl；
    锁不上就返回 supported=False 并写明原因，不允许假装锁住了。
    """
    outcome = {"supported": False, "reason": "", "mode": mode}
    if session is None:
        outcome["reason"] = "会话不存在，无法尝试锁定模式"
        return outcome
    setter = getattr(session, "set_mode", None)
    if not callable(setter):
        outcome["reason"] = "会话对象没有 set_mode 方法，无法锁定模式"
        return outcome
    try:
        raw = setter(mode)
    except Exception as exc:  # noqa: BLE001 - 任何失败都要变成 supported=False
        reason = "session/set_mode 调用失败: %s: %s" % (type(exc).__name__, exc)
        outcome["reason"] = reason
        if hasattr(exc, "to_dict"):
            try:
                outcome["error"] = exc.to_dict()
            except Exception:
                outcome["error"] = {"message": str(exc)}
        else:
            outcome["error"] = {"message": str(exc)}
        return outcome
    if isinstance(raw, dict) and (raw.get("error") or raw.get("ok") is False):
        outcome["reason"] = "session/set_mode 返回失败: %s" % raw
        outcome["result"] = raw
        return outcome
    outcome["supported"] = True
    outcome["reason"] = "session/set_mode 返回成功"
    outcome["result"] = raw
    return outcome
