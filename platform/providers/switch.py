#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""provider 切换的提议与留痕（M7 T3，契约第 5 节）。

两件事，只做这两件：

1. `plan_switch`：读当前绑定，算出"把某个角色的 provider 换成另一个"之后的
   **新绑定全文**与 unified diff。**一个字节都不写盘**（契约第 5 节第 4 条：
   M7 不自己写 platform.toml）。切换要落盘时走 M5 的
   `binding.propose_update`（L1）＋ `binding.apply_update`（L2，人类批准）。

2. `record_switch`：落一条 `provider.switched` 事件，写明原 provider、新
   provider、原因、是否人工确认、对已产出产物的影响（契约第 5 节第 3 条）。

口径：

- 只有"显式的真值"才算人工确认：`confirmed` 字段是布尔，只有真值才算
  （硬约束 31）。
- 未过闸就是不可用：目标 provider 的四道闸只要缺一项，`plan_switch` 就
  `blocked=True` 并列出缺哪几项（硬约束 30）。
- 密钥纪律：档案与事件里只可能出现环境变量**名**，不许出现密钥值
  （硬约束 28）。本模块不打印任何密钥值。

只用标准库，零依赖。
"""

from __future__ import annotations

import difflib
import hashlib
import re
import tomllib
from pathlib import Path

from core.errors import ErrorCategory, PlatformError
from providers.profiles import (
    GATES,
    load_provider_profile,
    missing_gates,
    provider_identity,
    provider_profile_path,
)
from runner import binding as binding_mod

__all__ = [
    "M7_EVENT_TYPES",
    "SWITCH_EVENT_TYPE",
    "UNKNOWN",
    "plan_switch",
    "record_switch",
]

#: M7 新增的事件类型（契约第 7 节的封闭清单）。
M7_EVENT_TYPES = (
    "provider.gate.checked",
    "provider.exhausted",
    "provider.switched",
)

#: 切换留痕的事件类型。
SWITCH_EVENT_TYPE = "provider.switched"

#: 认不出来的字段写这个值（与 providers.profiles 的口径一致）。
UNKNOWN = "unknown"

#: 疑似密钥值的写法（与 runner.binding 的口径一致：platform.toml 只写变量名）。
_SECRET_VALUE_RE = re.compile(r"^sk-[A-Za-z0-9_\-]{8,}")

#: TOML 表头：[bind.writer]
_HEADER_RE = re.compile(r"^\s*\[([^\[\]]+)\]\s*$")

#: 角色表里的 provider 赋值行：provider = "moonshot"
_PROVIDER_LINE_RE = re.compile(
    r'''^(?P<prefix>\s*provider\s*=\s*)(?P<quote>["'])(?P<value>[^"']*)(?P=quote)(?P<tail>.*)$'''
)


def _fail(message, **details):
    """统一抛 PlatformError（PRECONDITION_FAILED）。"""
    return PlatformError(ErrorCategory.PRECONDITION_FAILED, message, details=details)


def _identity(value) -> dict:
    """把身份规整成 {"harness", "provider", "model"}，缺的写 "unknown"。"""
    data = value if isinstance(value, dict) else {}
    out = {}
    for key in ("harness", "provider", "model"):
        item = data.get(key)
        out[key] = item if isinstance(item, str) and item.strip() else UNKNOWN
    return out


def _split_key_path(text) -> list:
    """把 TOML 表头里的点号路径拆开（引号里的点不算分隔符）。"""
    parts = []
    buf = ""
    quote = None
    for ch in str(text):
        if quote is not None:
            buf += ch
            if ch == quote:
                quote = None
            continue
        if ch in ("\"", "'"):
            quote = ch
            buf += ch
            continue
        if ch == ".":
            parts.append(buf)
            buf = ""
            continue
        buf += ch
    parts.append(buf)
    return [part.strip().strip("\"'") for part in parts]


def _quote_value(value: str, quote: str) -> str:
    """按原来的引号风格写回一个字符串值。"""
    text = str(value)
    if quote == "'":
        # TOML 字面量字符串里不能有单引号。
        if "'" in text:
            raise _fail("provider 名里有单引号，换一种引号写法", value=text)
        return "'%s'" % text
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return '"%s"' % escaped


def _rewrite_provider(text: str, role: str, to_provider: str) -> str:
    """把 [bind.<role>] 段里的 provider 字段改成 to_provider，其余逐字节保持。

    - 段里的 provider 行存在：只改那一行的值，引号风格与行尾注释都保留。
    - 段里没有 provider 行：在段头下面补一行 provider = "..."。
    - 找不到 [bind.<role>] 段：抛 PRECONDITION_FAILED。

    不动别的角色的任何字节。
    """
    lines = text.splitlines(keepends=True)
    start = None
    end = len(lines)
    for index, line in enumerate(lines):
        match = _HEADER_RE.match(line)
        if not match:
            continue
        path = _split_key_path(match.group(1))
        if path == ["bind", role]:
            start = index
            continue
        if start is not None:
            end = index
            break
    if start is None:
        raise _fail(
            "绑定文件里没有角色的独立段：%s" % role,
            role=role,
            hint="绑定必须是 [bind.%s] 这样的独立表" % role,
        )

    for index in range(start + 1, end):
        body = lines[index].rstrip("\r\n")
        eol = lines[index][len(body):]
        match = _PROVIDER_LINE_RE.match(body)
        if not match:
            continue
        new_line = (
            match.group("prefix")
            + _quote_value(to_provider, match.group("quote"))
            + match.group("tail")
            + eol
        )
        lines[index] = new_line
        return "".join(lines)

    # 段里没有 provider 行：在段头下面补一行。
    eol = "\r\n" if lines[start].endswith("\r\n") else "\n"
    lines.insert(start + 1, 'provider = "%s"%s' % (to_provider, eol))
    return "".join(lines)


def _validate_binding_text(text: str, path) -> None:
    """按 runner.binding.load_binding 的口径在**内存里**校验新绑定全文。

    load_binding 只接受路径，而 plan_switch 一个字节都不许写盘，所以这里
    照它的口径做同样的检查（schema、bind/env 表形状、角色必须有 harness、
    env 的值不许像密钥值）。校验不过抛 PRECONDITION_FAILED。
    """
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise _fail(
            "新绑定内容解析失败：%s（%s）" % (path, exc),
            path=str(path),
            error=str(exc),
        ) from exc

    schema = data.get("schema", binding_mod.BINDING_SCHEMA)
    if schema != binding_mod.BINDING_SCHEMA:
        raise _fail(
            "新绑定内容 schema 不认识：%r（只支持 %d）"
            % (schema, binding_mod.BINDING_SCHEMA),
            path=str(path),
            schema=schema,
        )
    for key in ("defaults", "bind", "env"):
        if key in data and not isinstance(data[key], dict):
            raise _fail("新绑定内容的 [%s] 必须是表" % key, path=str(path))
    roles = data.get("bind") or {}
    if not roles:
        raise _fail("新绑定内容里一个角色都没有（[bind.*] 是空的）", path=str(path))
    for name, table in roles.items():
        if not isinstance(table, dict):
            raise _fail("新绑定内容的 [bind.%s] 必须是表" % name, path=str(path))
        harness = table.get("harness")
        if not isinstance(harness, str) or not harness:
            raise _fail("新绑定内容的 [bind.%s] 缺 harness" % name, path=str(path))
    env = data.get("env") or {}
    for harness, table in env.items():
        if not isinstance(table, dict):
            raise _fail("新绑定内容的 [env.%s] 必须是表" % harness, path=str(path))
        for key, value in table.items():
            if isinstance(value, str) and _SECRET_VALUE_RE.match(value):
                raise _fail(
                    "新绑定内容的 [env.%s] 的 %s 像是密钥值：platform.toml 只写环境变量名，不写值"
                    % (harness, key),
                    path=str(path),
                    harness=harness,
                    name=key,
                )


def plan_switch(binding_path, *, role, to_provider, profiles_dir, reason) -> dict:
    """算一次 provider 切换的提议。**不写盘**。

    参数：
        binding_path  本机绑定文件（platform.toml）的路径。
        role          要换 provider 的角色名。
        to_provider   要换成的 provider id。
        profiles_dir  能力档案目录；目标 provider 的档案在
                      <profiles_dir>/providers/<harness>/<to_provider>.json。
        reason        切换原因（写进返回值，人工确认与留痕时用）。

    返回：
        {"role", "from", "to", "diff", "new_text", "current_sha256",
         "gate_missing", "blocked", "reason"}

        - from/to 是 {"harness", "provider", "model"} 三元组。
        - from 取自当前绑定里该角色的绑定；to 取自目标 provider 的档案。
        - gate_missing 是目标 provider 缺的四道闸（用 T1 的 missing_gates）。
          非空即 blocked=True（未过闸就是不可用）。
        - diff 是当前绑定与新绑定全文之间的 unified diff。
        - current_sha256 是当前绑定文件的 sha256（"sha256:"+十六进制），
          与控制面算的 binding revision 同一口径。

    档案不存在抛 PlatformError（PRECONDITION_FAILED）。
    """
    path = Path(binding_path).expanduser()
    if not path.is_file():
        raise _fail("本机绑定文件不存在：%s" % path, path=str(path))
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise _fail(
            "本机绑定文件读不了：%s（%s）" % (path, exc),
            path=str(path),
            error=str(exc),
        ) from exc
    try:
        current_text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise _fail(
            "本机绑定文件不是合法 UTF-8：%s（%s）" % (path, exc),
            path=str(path),
            error=str(exc),
        ) from exc

    # 当前绑定必须能过 load_binding（顺带拿到角色的绑定）。
    binding = binding_mod.load_binding(path)
    if role not in binding.roles:
        raise _fail(
            "本机绑定里没有角色：%s" % role,
            role=role,
            available=sorted(binding.roles),
        )
    role_binding = binding.roles[role]
    harness = role_binding.harness

    # 目标 provider 的档案：没有就明确报错（不许拿默认档案糊过去）。
    profile = load_provider_profile(harness, to_provider, profiles_dir)
    if profile is None:
        raise _fail(
            "provider 档案不存在：%s" % provider_profile_path(harness, to_provider, profiles_dir),
            harness=harness,
            provider=to_provider,
            profiles_dir=str(profiles_dir),
        )

    from_identity = _identity(
        {
            "harness": harness,
            "provider": role_binding.provider,
            "model": role_binding.model,
        }
    )
    target = provider_identity(profile)
    to_identity = _identity(
        {
            "harness": target["harness"] if target["harness"] != UNKNOWN else harness,
            "provider": target["provider"] if target["provider"] != UNKNOWN else to_provider,
            "model": target["model"] if target["model"] != UNKNOWN else from_identity["model"],
        }
    )

    gate_missing = list(missing_gates(profile))
    blocked = bool(gate_missing)

    new_text = _rewrite_provider(current_text, role, to_provider)
    _validate_binding_text(new_text, path)

    diff = "".join(
        difflib.unified_diff(
            current_text.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile="%s.current" % path,
            tofile="%s.proposed" % path,
        )
    )
    current_sha256 = "sha256:" + hashlib.sha256(raw).hexdigest()

    return {
        "role": role,
        "from": from_identity,
        "to": to_identity,
        "diff": diff,
        "new_text": new_text,
        "current_sha256": current_sha256,
        "gate_missing": gate_missing,
        "blocked": blocked,
        "reason": reason,
    }


def record_switch(
    events,
    *,
    run_id,
    role,
    from_identity,
    to_identity,
    reason,
    confirmed,
    impact,
) -> dict:
    """落一条 provider.switched 事件（契约第 5 节第 3 条）。

    参数：
        events     事件中心（core.events.EventStore 一类，有 append 方法）。
        run_id     这条切换属于哪次运行（可为 None）。
        role       被换 provider 的角色名。
        from_identity / to_identity  {"harness", "provider", "model"} 三元组。
        reason     切换原因。
        confirmed  是否人工确认；只有真值才算人工确认（硬约束 31）。
        impact     对已产出产物的影响说明；没有就写 "none"。

    返回落盘用的 payload（六个字段齐全）。
    """
    if events is None or not hasattr(events, "append"):
        raise _fail("record_switch 需要事件中心")
    payload = {
        "role": str(role),
        "from": _identity(from_identity),
        "to": _identity(to_identity),
        "reason": "" if reason is None else str(reason),
        "confirmed": bool(confirmed),
        "impact": impact if isinstance(impact, str) and impact.strip() else "none",
    }
    events.append(
        SWITCH_EVENT_TYPE,
        run_id=run_id,
        actor={"type": "platform", "id": "cafe"},
        payload=payload,
    )
    return payload
