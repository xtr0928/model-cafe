#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本机密钥读取（只在内存里注入子进程环境，绝不写文档／日志／命令行参数）。

来源顺序（先命中先用）：
  1. 进程环境变量（名字大小写敏感）；
  2. 专用密钥文件 ~/.config/model-cafe/secrets.env（可用 CAFE_SECRETS_FILE 覆盖），
     每行 NAME=VALUE，支持 export 前缀与引号；建议权限 600；
  3. MiniMax Code 里已经配置好的 provider 密钥：
     ~/.minimax/config.yaml 的 custom_provider.<provider>.options.apiKey
     （只读；当前只映射 DEEPSEEK_API_KEY -> custom_provider.deepseek.options.apiKey）。

MiniMax Code 的配置用零依赖的窄排版解析器读取：只认「缩进 + 键: 值」的映射行，
不依赖 PyYAML，也不会把整份文件读进输出／错误消息。任何函数都不打印密钥值。

只用标准库，零依赖。
"""

from __future__ import annotations

import os
import re
from pathlib import Path

__all__ = [
    "SECRET_SOURCES",
    "SECRETS_FILE_ENV",
    "DEFAULT_SECRETS_FILE",
    "MINIMAX_CONFIG_ENV",
    "DEFAULT_MINIMAX_CONFIG",
    "MINIMAX_KEY_PATHS",
    "resolve_secret",
    "get_secret",
    "apply_secrets_to_env",
    "key_source_label",
]

SECRET_SOURCES = ("env", "secrets_file", "minimax_config")

SECRETS_FILE_ENV = "CAFE_SECRETS_FILE"
DEFAULT_SECRETS_FILE = "~/.config/model-cafe/secrets.env"

MINIMAX_CONFIG_ENV = "CAFE_MINIMAX_CONFIG"
DEFAULT_MINIMAX_CONFIG = "~/.minimax/config.yaml"

#: 环境变量名 -> MiniMax Code 配置里对应的键路径。
MINIMAX_KEY_PATHS = {
    "DEEPSEEK_API_KEY": ("custom_provider", "deepseek", "options", "apiKey"),
}

_ASSIGN_RE = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")
_YAML_KEY_RE = re.compile(r"^(\s*)([A-Za-z0-9_.\-]+):(?:\s+(.*))?$")


def _unquote(raw):
    text = str(raw or "").strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        return text[1:-1]
    return text


def _read_secrets_file(path):
    """读 NAME=VALUE 文件，返回 dict。读不了返回空 dict（不抛错，不打印内容）。"""
    try:
        text = Path(path).expanduser().read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    out = {}
    for line in text.splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#"):
            continue
        match = _ASSIGN_RE.match(raw)
        if not match:
            continue
        value = _unquote(match.group(2))
        if value:
            out[match.group(1)] = value
    return out


def _yaml_path_value(text, wanted_path):
    """从简单缩进映射 YAML 文本里取指定路径的标量；找不到返回 None。

    只用于 MiniMax Code 的 config.yaml（形如 provider.options.apiKey: ...）。
    不处理列表项与多行标量；取不到就当没有，不回退猜测。
    """
    wanted = tuple(str(part) for part in wanted_path)
    stack = []  # [(indent, key)]
    for raw_line in str(text).splitlines():
        line = raw_line.rstrip("\r")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = _YAML_KEY_RE.match(line)
        if not match:
            continue
        indent = len(match.group(1).replace("\t", "  "))
        key = match.group(2)
        value = match.group(3)
        while stack and indent <= stack[-1][0]:
            stack.pop()
        path = tuple(k for _, k in stack) + (key,)
        if value is None or not value.strip():
            stack.append((indent, key))
            continue
        if path == wanted:
            scalar = _unquote(value)
            return scalar or None
    return None


def _read_minimax_key(name, config_path):
    wanted = MINIMAX_KEY_PATHS.get(name)
    if not wanted:
        return None
    try:
        text = Path(config_path).expanduser().read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    return _yaml_path_value(text, wanted)


def resolve_secret(name, *, environ=None, secrets_file=None, minimax_config=None):
    """按来源顺序找密钥，返回 (value, source)；找不到返回 (None, None)。

    value 只该放进子进程环境或内存里的请求头，绝不写日志／文档／回复／命令行参数。
    """
    env = os.environ if environ is None else environ
    raw_env = env.get(name)
    if isinstance(raw_env, str) and raw_env.strip():
        return raw_env.strip(), "env"

    file_path = (secrets_file
                 or env.get(SECRETS_FILE_ENV)
                 or DEFAULT_SECRETS_FILE)
    value = _read_secrets_file(file_path).get(name)
    if value:
        return value, "secrets_file"

    config_path = (minimax_config
                   or env.get(MINIMAX_CONFIG_ENV)
                   or DEFAULT_MINIMAX_CONFIG)
    value = _read_minimax_key(name, config_path)
    if value:
        return value, "minimax_config"
    return None, None


def get_secret(name, **kwargs):
    """只要值（找不到 None）。"""
    return resolve_secret(name, **kwargs)[0]


def apply_secrets_to_env(names, environ=None, **kwargs):
    """返回一份新的环境变量副本：已有值不覆盖，缺失的从密钥库补上。

    只动副本（dict），不改进程全局 os.environ；不打印值。
    """
    out = dict(os.environ if environ is None else environ)
    sources = {}
    for name in names:
        if isinstance(out.get(name), str) and out[name].strip():
            sources[name] = "env"
            continue
        value, source = resolve_secret(name, environ=out, **kwargs)
        if value:
            out[name] = value
            sources[name] = source
    return out, sources


def key_source_label(source):
    """给日志/证据用的来源标签（不含密钥值）。"""
    return {
        "env": "进程环境变量",
        "secrets_file": "专用密钥文件",
        "minimax_config": "MiniMax Code 已配置的 provider 密钥",
    }.get(str(source or ""), "未知")
