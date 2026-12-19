#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本机绑定（契约第 6 节）。

用标准库 tomllib 读 platform.toml。形状：

    schema = 1

    [defaults]
    timeout_s = 900
    max_steps = 60
    worktree_root = "~/.platform/worktrees"

    [bind.writer]
    harness = "kimi"
    provider = "moonshot"
    model = "kimi-k2"

    [env.kimi]
    KIMI_DATA_DIR = "~/.platform/accounts/kimi"

密钥纪律：platform.toml 里**只写密钥的环境变量名，不写值**；真实值从进程环境读。
本模块不打印、不落盘 env 里的值；看起来像密钥值的条目直接拒收。

只用标准库，零依赖。
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from core.errors import ErrorCategory, PlatformError

#: platform.toml 认识的 schema 版本。
BINDING_SCHEMA = 1

#: 疑似密钥值的写法（与 core.events 的脱敏规则一致）。
_SECRET_VALUE_RE = re.compile(r"^sk-[A-Za-z0-9_\-]{8,}")


@dataclass(frozen=True)
class RoleBinding:
    """一个角色的本机绑定。provider 与 model 省略时为 None。"""

    role: str
    harness: str
    provider: str | None
    model: str | None


@dataclass(frozen=True)
class Binding:
    """整份本机绑定。

    defaults：defaults 表的原始内容。
    roles：角色名 -> RoleBinding。
    env：harness -> 环境变量名到值的映射（值是路径或非密钥配置）。
    source_path：platform.toml 的路径。
    """

    defaults: dict
    roles: dict
    env: dict
    source_path: str


def _fail(message, **details):
    return PlatformError(ErrorCategory.PRECONDITION_FAILED, message, details=details)


def load_binding(path) -> Binding:
    """读 platform.toml。

    文件不存在、解析失败、缺角色都抛 PlatformError（PRECONDITION_FAILED）。
    """
    src = Path(path).expanduser()
    if not src.is_file():
        raise _fail("本机绑定文件不存在：%s" % src, path=str(src))

    try:
        with open(src, "rb") as handle:
            data = tomllib.load(handle)
    except tomllib.TOMLDecodeError as exc:
        raise _fail("本机绑定文件解析失败：%s（%s）" % (src, exc),
                    path=str(src), error=str(exc)) from exc
    except OSError as exc:
        raise _fail("本机绑定文件读不了：%s（%s）" % (src, exc),
                    path=str(src), error=str(exc)) from exc

    schema = data.get("schema", BINDING_SCHEMA)
    if schema != BINDING_SCHEMA:
        raise _fail("本机绑定文件 schema 不认识：%r（只支持 %d）" % (schema, BINDING_SCHEMA),
                    path=str(src), schema=schema)

    defaults = data.get("defaults") or {}
    if not isinstance(defaults, dict):
        raise _fail("platform.toml 的 [defaults] 必须是表", path=str(src))

    bind = data.get("bind") or {}
    if not isinstance(bind, dict):
        raise _fail("platform.toml 的 [bind] 必须是表", path=str(src))

    env = data.get("env") or {}
    if not isinstance(env, dict):
        raise _fail("platform.toml 的 [env] 必须是表", path=str(src))

    roles = {}
    for role, table in bind.items():
        if not isinstance(table, dict):
            raise _fail("[bind.%s] 必须是表" % role, path=str(src), role=role)
        harness = table.get("harness")
        if not isinstance(harness, str) or not harness:
            raise _fail("[bind.%s] 缺 harness" % role, path=str(src), role=role)
        provider = table.get("provider")
        model = table.get("model")
        roles[role] = RoleBinding(
            role=role,
            harness=harness,
            provider=provider if isinstance(provider, str) and provider else None,
            model=model if isinstance(model, str) and model else None,
        )
    if not roles:
        raise _fail("本机绑定里一个角色都没有（[bind.*] 是空的）", path=str(src))

    env_out = {}
    for harness, table in env.items():
        if not isinstance(table, dict):
            raise _fail("[env.%s] 必须是表" % harness, path=str(src), harness=harness)
        cleaned = {}
        for name, value in table.items():
            if isinstance(value, str) and _SECRET_VALUE_RE.match(value):
                raise _fail(
                    "[env.%s] 的 %s 像是密钥值：platform.toml 只写环境变量名，不写值"
                    % (harness, name),
                    path=str(src), harness=harness, name=name,
                )
            cleaned[name] = value
        env_out[harness] = cleaned

    return Binding(
        defaults=dict(defaults),
        roles=roles,
        env=env_out,
        source_path=str(src.resolve()),
    )


def resolve_role(binding, role) -> RoleBinding:
    """取角色的本机绑定。角色不在绑定里抛 PlatformError（PRECONDITION_FAILED）。"""
    roles = getattr(binding, "roles", None) or {}
    if role not in roles:
        raise _fail(
            "本机绑定里没有角色：%s" % role,
            role=role,
            available=sorted(str(key) for key in roles),
        )
    return roles[role]
