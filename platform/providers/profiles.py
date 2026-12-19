#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""provider 档案的读取与四道闸判定（M7 T1）。

档案布局：
    <profiles_dir>/providers/<harness>/<provider>.json

字段（相对现有 platform/profiles/<harness>.json 补的）：
    provider：id / label / channel / base_url / api_key_env（只写环境变量名，不写密钥值）
    model：模型身份
    verified：四道闸 tool_calls / streaming / context_params / min_e2e
    verified_at、verified_by、notes

判定口径（契约第 4 节，判定必须保守）：
    - 只有显式的布尔真值（is True）算过闸；缺失、None、字符串 "true"、数字 1 一律算没过。
    - 旧档案的 verified 键名（tool_call / stream / context / e2e）按映射表认。

只用标准库，零依赖。
"""

from __future__ import annotations

import json
from pathlib import Path

from core.errors import ErrorCategory, PlatformError

#: provider 档案在 profiles_dir 下的子目录名。
PROVIDER_DIR_NAME = "providers"

#: 四道闸。顺序即 missing_gates 的返回顺序。
GATES = ("tool_calls", "streaming", "context_params", "min_e2e")

#: 旧档案里 verified 的键名 -> 新四道闸的键名。
LEGACY_VERIFIED_KEYS = {
    "tool_call": "tool_calls",
    "stream": "streaming",
    "context": "context_params",
    "e2e": "min_e2e",
}

#: 反查表：新闸名 -> 旧键名。
_LEGACY_BY_GATE = {new: old for old, new in LEGACY_VERIFIED_KEYS.items()}

UNKNOWN = "unknown"


def _fail(message, **details):
    return PlatformError(ErrorCategory.PRECONDITION_FAILED, message, details=details)


def provider_profile_path(harness, provider, profiles_dir) -> Path:
    """provider 档案的路径：<profiles_dir>/providers/<harness>/<provider>.json。"""
    return (
        Path(profiles_dir).expanduser()
        / PROVIDER_DIR_NAME
        / str(harness)
        / ("%s.json" % provider)
    )


def has_provider_profile(harness, provider, profiles_dir) -> bool:
    """这个 provider 档案文件在不在。目录不存在返回 False。"""
    if not provider:
        return False
    return provider_profile_path(harness, provider, profiles_dir).is_file()


def load_provider_profile(harness, provider, profiles_dir):
    """读 provider 档案。

    文件不存在返回 None（不抛）；存在但读不了或不是对象，抛
    PlatformError（PRECONDITION_FAILED），details 带 path。
    """
    path = provider_profile_path(harness, provider, profiles_dir)
    if not path.is_file():
        return None
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise _fail(
            "provider 档案读不了：%s（%s）" % (path, exc),
            harness=harness,
            provider=provider,
            path=str(path),
            error=str(exc),
        ) from exc
    if not isinstance(data, dict):
        raise _fail(
            "provider 档案必须是对象：%s" % path,
            harness=harness,
            provider=provider,
            path=str(path),
        )
    return data


def list_providers(harness, profiles_dir) -> list:
    """列某个 harness 下已有的 provider 档案名（去掉 .json 后缀），升序。

    目录不存在返回空列表。
    """
    directory = (
        Path(profiles_dir).expanduser() / PROVIDER_DIR_NAME / str(harness)
    )
    if not directory.is_dir():
        return []
    names = []
    for item in directory.iterdir():
        if not item.is_file():
            continue
        if item.suffix != ".json":
            continue
        names.append(item.stem)
    return sorted(names)


def _first_str(*values):
    """第一个非空字符串；没有就是 None。"""
    for value in values:
        if isinstance(value, str) and value.strip():
            return value
    return None


def _provider_id(profile) -> str:
    """档案里的 provider id。

    优先取顶层 "provider"（字符串或对象，对象取 "id"）；没有再取
    providers[0]["id"]；再没有写 "unknown"。
    """
    raw = profile.get("provider")
    if isinstance(raw, str):
        found = _first_str(raw)
        if found:
            return found
    elif isinstance(raw, dict):
        found = _first_str(raw.get("id"))
        if found:
            return found
    providers = profile.get("providers")
    if isinstance(providers, list) and providers:
        first = providers[0]
        if isinstance(first, dict):
            found = _first_str(first.get("id"))
            if found:
                return found
    return UNKNOWN


def _model_id(profile) -> str:
    """档案里的 model。

    优先取顶层 "model"；没有再取 providers[0]["models"][0]；再没有写 "unknown"。
    """
    found = _first_str(profile.get("model"))
    if found:
        return found
    providers = profile.get("providers")
    if isinstance(providers, list) and providers:
        first = providers[0]
        if isinstance(first, dict):
            models = first.get("models")
            if isinstance(models, list) and models:
                found = _first_str(models[0])
                if found:
                    return found
    return UNKNOWN


def provider_identity(profile) -> dict:
    """档案的模型身份：{"harness", "provider", "model"}。

    三个键必须都在，认不出来的那一项写 "unknown"。
    """
    if not isinstance(profile, dict):
        profile = {}
    harness = _first_str(profile.get("harness"), profile.get("name"))
    return {
        "harness": harness if harness else UNKNOWN,
        "provider": _provider_id(profile),
        "model": _model_id(profile),
    }


def _verified_block(profile):
    """取 verified 块：顶层 "verified"；没有就取 providers[0]["verified"]。

    都没有返回 None（视为四项全缺）。
    """
    block = profile.get("verified")
    if isinstance(block, dict):
        return block
    providers = profile.get("providers")
    if isinstance(providers, list) and providers:
        first = providers[0]
        if isinstance(first, dict):
            block = first.get("verified")
            if isinstance(block, dict):
                return block
    return None


def missing_gates(profile) -> list:
    """四道闸缺哪几项，按 GATES 的顺序返回。

    口径：先找 verified 块（顶层，或 providers[0] 里）；键名先按新名找，
    找不到再按 LEGACY_VERIFIED_KEYS 映射；只有显式的布尔真值（is True）
    才算过闸。判定保守：证据不全就是缺。
    """
    if not isinstance(profile, dict):
        return list(GATES)
    block = _verified_block(profile)
    if block is None:
        return list(GATES)
    missing = []
    for gate in GATES:
        found = gate in block
        value = block.get(gate)
        if not found:
            legacy = _LEGACY_BY_GATE.get(gate)
            if legacy is not None and legacy in block:
                found = True
                value = block[legacy]
        if not (found and value is True):
            missing.append(gate)
    return missing


def is_provider_profile(profile) -> bool:
    """这份档案是不是 provider 档案。

    档案顶层有 "provider" 字段（字符串或对象）才算；默认档案
    （platform/profiles/<harness>.json）返回 False。
    """
    if not isinstance(profile, dict):
        return False
    if "provider" not in profile:
        return False
    value = profile.get("provider")
    return isinstance(value, (str, dict))
