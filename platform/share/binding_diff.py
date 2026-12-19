#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""绑定差异：把「参考实现 → 本机推荐绑定」写成 unified diff（M8-T2）。

规矩（M8 契约第 4 节）：
- **只算不写盘**：本模块一个字节都不写绑定文件（硬约束 34）。
- 新文本必须能过 runner.binding.load_binding 解析；解析不了抛 PRECONDITION_FAILED。
- 绑定文件不存在时返回 {"diff": None, "reason": "本机没有绑定文件"}，不抛异常。
- 只改推荐里列出的角色的 harness／provider／model 三行，其余逐字节保持。

只用标准库，零依赖。
"""

from __future__ import annotations

import difflib
import hashlib
import os
import re
import sys
import tempfile
from pathlib import Path

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from runner import binding as binding_mod  # noqa: E402

__all__ = ["diff_binding", "rewrite_binding_text"]

_SECTION_RE = re.compile(r"^\s*\[bind\.([A-Za-z0-9_-]+)\]\s*$")
_KEY_RE = re.compile(r"^(\s*)(harness|provider|model)(\s*=\s*)(.*)$")
_FIELDS = ("harness", "provider", "model")


def _quote(value) -> str:
    text = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return '"%s"' % text


def _rewrite_section(lines, role, values):
    """改写 [bind.<role>] 段里的三行；段不存在就追加整段。"""
    header = "[bind.%s]" % role
    start = None
    for index, line in enumerate(lines):
        match = _SECTION_RE.match(line)
        if match and match.group(1) == role:
            start = index
            break
    if start is None:
        block = ["", header + "\n"]
        for key in _FIELDS:
            value = values.get(key)
            if isinstance(value, str) and value.strip():
                block.append("%s = %s\n" % (key, _quote(value)))
        # 上一段最后一行没有换行时补一个，别把新表头粘到上一行后面
        if lines and not lines[-1].endswith("\n"):
            lines[-1] = lines[-1] + "\n"
        return lines + block
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if lines[index].lstrip().startswith("["):
            end = index
            break
    seen = set()
    for index in range(start + 1, end):
        match = _KEY_RE.match(lines[index])
        if not match:
            continue
        indent, key, sep, _old = match.groups()
        if key not in _FIELDS:
            continue
        value = values.get(key)
        seen.add(key)
        if isinstance(value, str) and value.strip():
            lines[index] = "%s%s%s%s\n" % (indent, key, sep, _quote(value))
    # 缺的字段补在段尾
    for offset, key in enumerate(_FIELDS):
        value = values.get(key)
        if key in seen or not (isinstance(value, str) and value.strip()):
            continue
        lines.insert(end + offset, "%s = %s\n" % (key, _quote(value)))
    return lines


def rewrite_binding_text(current_text, recommended: dict) -> tuple:
    """返回 (新文本, 变了的角色列表)。不改任何文件。"""
    lines = current_text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] = lines[-1] + "\n"
    changed = []
    for role in sorted(recommended or {}):
        values = recommended.get(role)
        if not isinstance(values, dict):
            continue
        new_lines = _rewrite_section(list(lines), role, values)
        if "".join(new_lines) != "".join(lines):
            changed.append(role)
        lines = new_lines
    return "".join(lines), changed


def diff_binding(binding_path, recommended: dict) -> dict:
    """算「当前绑定 → 推荐绑定」的 unified diff。**不写盘。**"""
    if not binding_path:
        return {"diff": None, "reason": "本机没有绑定文件"}
    path = Path(str(binding_path)).expanduser()
    if not path.is_file():
        return {"diff": None, "reason": "本机没有绑定文件"}
    try:
        current_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return {"diff": None, "reason": "本机绑定文件读不了：%s" % exc}

    new_text, changed_roles = rewrite_binding_text(current_text, recommended or {})

    # 新文本必须能过 load_binding：写临时文件验证，绝不碰原文件。
    fd, temp_name = tempfile.mkstemp(prefix="cafe-bindcheck-", suffix=".toml")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(new_text)
        try:
            binding_mod.load_binding(temp_name)
        except PlatformError as exc:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "推荐绑定解析不了：%s" % exc.message,
                details={"reason": exc.message},
            ) from exc
    finally:
        try:
            os.unlink(temp_name)
        except OSError:
            pass

    diff = "".join(
        difflib.unified_diff(
            current_text.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile="%s.current" % path,
            tofile="%s.recommended" % path,
        )
    )
    return {
        "diff": diff,
        "current_sha256": "sha256:" + hashlib.sha256(current_text.encode("utf-8")).hexdigest(),
        "new_text": new_text,
        "changed_roles": changed_roles,
    }
