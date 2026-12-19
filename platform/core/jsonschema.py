#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""最小 JSON Schema 校验器（契约第 8.3 节）。

- 默认模式保持 M3 契约：只校验 SUPPORTED_KEYWORDS，未知关键字忽略并继续，
  使 draft-07 / 2020-12 的扩展写法不会让旧包无法加载。
- 严格模式 strict=True：面向 json_validator 等 fail-closed 场景。
  支持更多常用关键字；遇到未支持的校验关键字、未知 type、非法 pattern
  或未知 format 时直接报错，不静默放过。

错误信息带字段路径：根是 "$"，对象属性是 "$.a.b"，数组元素是 "$.a[0]"。

本模块是 platform/mcp/submit_server.py、platform/runner/artifacts.py 与
Workbench json_validator 共用实现。只用标准库，零依赖。
"""

from __future__ import annotations

import datetime as _dt
import ipaddress
import re
import urllib.parse

# M3 契约的固定关键字清单（tests/test_m3_artifacts.py 会逐项断言，不要改顺序/内容）。
SUPPORTED_KEYWORDS = (
    "type",
    "required",
    "properties",
    "items",
    "enum",
    "additionalProperties",
    "minimum",
    "maximum",
    "minLength",
    "maxLength",
    "pattern",
)

#: 严格模式额外支持的校验关键字。
STRICT_EXTENDED_KEYWORDS = (
    "const",
    "exclusiveMinimum",
    "exclusiveMaximum",
    "multipleOf",
    "minItems",
    "maxItems",
    "uniqueItems",
    "minProperties",
    "maxProperties",
    "contains",
    "allOf",
    "anyOf",
    "oneOf",
    "not",
    "if",
    "then",
    "else",
    "format",
)

#: 注释/元数据关键字，严格模式下允许出现但不参与实例校验。
ANNOTATION_KEYWORDS = frozenset({
    "$schema",
    "$id",
    "$comment",
    "title",
    "description",
    "default",
    "examples",
    "deprecated",
    "readOnly",
    "writeOnly",
    "contentEncoding",
    "contentMediaType",
    "$defs",
    "definitions",
})

_TYPES = frozenset({"object", "array", "string", "boolean", "integer", "number", "null"})
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)

__all__ = [
    "SUPPORTED_KEYWORDS",
    "STRICT_EXTENDED_KEYWORDS",
    "ANNOTATION_KEYWORDS",
    "validate",
    "type_ok",
]


def type_ok(value, want) -> bool:
    """类型检查。want 是单个类型名或类型名列表；不认识的类型名一律放行（兼容模式）。"""
    if isinstance(want, list):
        return any(type_ok(value, w) for w in want)
    if want == "object":
        return isinstance(value, dict)
    if want == "array":
        return isinstance(value, list)
    if want == "string":
        return isinstance(value, str)
    if want == "boolean":
        return isinstance(value, bool)
    if want == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if want == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if want == "null":
        return value is None
    return True


def _type_names_ok(want) -> bool:
    names = want if isinstance(want, list) else [want]
    return bool(names) and all(isinstance(name, str) and name in _TYPES for name in names)


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _int_keyword(schema, key, path, errs, strict, *, minimum=0):
    """取非负整数型 schema 关键字；类型不对时 strict 报错、legacy 忽略。"""
    if key not in schema:
        return None
    val = schema.get(key)
    if not isinstance(val, int) or isinstance(val, bool) or val < minimum:
        if strict:
            errs.append("%s: schema 的 %s 必须是 >=%d 的整数，实际是 %r"
                        % (path, key, minimum, val))
        return None
    return val


def _number_keyword(schema, key, path, errs, strict):
    """取数字型 schema 关键字；类型不对时 strict 报错、legacy 忽略。"""
    if key not in schema:
        return None
    val = schema.get(key)
    if not _is_number(val):
        if strict:
            errs.append("%s: schema 的 %s 必须是数字，实际是 %r" % (path, key, val))
        return None
    return val


def _format_ok(value: str, fmt: str) -> tuple[bool, str | None]:
    """严格模式的常用 format 断言；未知 format 返回错误。"""
    if fmt == "email":
        return bool(_EMAIL_RE.match(value)), "不是合法 email"
    if fmt == "uri":
        parsed = urllib.parse.urlparse(value)
        return bool(parsed.scheme), "不是合法 URI"
    if fmt == "uuid":
        return bool(_UUID_RE.match(value)), "不是合法 UUID"
    if fmt == "date":
        try:
            _dt.date.fromisoformat(value)
            return True, None
        except ValueError:
            return False, "不是合法 date"
    if fmt == "date-time":
        try:
            if "T" not in value and "t" not in value:
                return False, "不是合法 date-time"
            _dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
            return True, None
        except ValueError:
            return False, "不是合法 date-time"
    if fmt in ("ipv4", "ipv6"):
        try:
            ipaddress.ip_address(value)
            return True, None
        except ValueError:
            return False, "不是合法 IP"
    return False, "不支持的 format：%s" % fmt


def _validate(value, schema, path, errs, strict=False):
    if not isinstance(schema, dict):
        errs.append("%s: schema 必须是对象" % (path,))
        return

    if strict:
        allowed = set(SUPPORTED_KEYWORDS) | set(STRICT_EXTENDED_KEYWORDS) | ANNOTATION_KEYWORDS
        for key in sorted(schema):
            if key in allowed or str(key).startswith("x-"):
                continue
            errs.append("%s: schema 使用了未支持的关键字 %s（strict 模式 fail-closed）" % (path, key))
        if "$ref" in schema:
            errs.append("%s: strict 模式不支持 $ref" % path)

    want = schema.get("type")
    if want:
        if strict and not _type_names_ok(want):
            errs.append("%s: schema 的 type 不认识：%r" % (path, want))
            return
        if not type_ok(value, want):
            errs.append("%s: 应为 %s，实际是 %s" % (path, want, type(value).__name__))
            return

    if strict and "const" in schema and value != schema.get("const"):
        errs.append("%s: 必须等于常量 %r，实际是 %r" % (path, schema.get("const"), value))

    if "enum" in schema:
        allowed = schema["enum"]
        if isinstance(allowed, list) and value not in allowed:
            errs.append("%s: 只能取 %s 之一，实际是 %r" % (path, allowed, value))

    if isinstance(value, str):
        min_len = _int_keyword(schema, "minLength", path, errs, strict)
        max_len = _int_keyword(schema, "maxLength", path, errs, strict)
        if min_len is not None and len(value) < min_len:
            errs.append("%s: 字符串长度至少 %d" % (path, min_len))
        if max_len is not None and len(value) > max_len:
            errs.append("%s: 字符串长度最多 %d" % (path, max_len))
        if "pattern" in schema:
            pattern = schema["pattern"]
            if isinstance(pattern, str):
                try:
                    matched = re.search(pattern, value) is not None
                except re.error as exc:
                    if strict:
                        errs.append("%s: schema pattern 正则非法：%s" % (path, exc))
                    matched = True
                if not matched:
                    errs.append("%s: 不匹配模式 %s" % (path, pattern))
            elif strict:
                errs.append("%s: schema 的 pattern 必须是字符串，实际是 %r" % (path, pattern))
        if strict and "format" in schema:
            fmt = schema.get("format")
            if not isinstance(fmt, str):
                errs.append("%s: schema 的 format 必须是字符串，实际是 %r" % (path, fmt))
            else:
                ok, why = _format_ok(value, fmt)
                if not ok:
                    errs.append("%s: %s" % (path, why))

    if _is_number(value):
        minimum = _number_keyword(schema, "minimum", path, errs, strict)
        maximum = _number_keyword(schema, "maximum", path, errs, strict)
        if minimum is not None and value < minimum:
            errs.append("%s: 数值不能小于 %s" % (path, minimum))
        if maximum is not None and value > maximum:
            errs.append("%s: 数值不能大于 %s" % (path, maximum))
        if strict:
            if "exclusiveMinimum" in schema:
                bound = schema["exclusiveMinimum"]
                if not _is_number(bound):
                    errs.append("%s: schema exclusiveMinimum 必须是数字" % path)
                elif value <= bound:
                    errs.append("%s: 数值必须大于 %s" % (path, bound))
            if "exclusiveMaximum" in schema:
                bound = schema["exclusiveMaximum"]
                if not _is_number(bound):
                    errs.append("%s: schema exclusiveMaximum 必须是数字" % path)
                elif value >= bound:
                    errs.append("%s: 数值必须小于 %s" % (path, bound))
            if "multipleOf" in schema:
                factor = schema["multipleOf"]
                if not _is_number(factor) or factor == 0:
                    errs.append("%s: schema multipleOf 必须是非零数字" % path)
                else:
                    quotient = value / factor
                    if abs(quotient - round(quotient)) > 1e-9:
                        errs.append("%s: 数值必须是 %s 的倍数" % (path, factor))

    if isinstance(value, dict):
        props = schema.get("properties")
        if not isinstance(props, dict):
            props = {}
        required = schema.get("required")
        if strict and required is not None and not isinstance(required, list):
            errs.append("%s: schema required 必须是数组" % path)
        if isinstance(required, list):
            for key in required:
                if not isinstance(key, str):
                    if strict:
                        errs.append("%s: schema required 的项必须是字符串，实际是 %r"
                                    % (path, key))
                    continue
                if key not in value:
                    errs.append("%s: 缺少必填字段 %s" % (path, key))
        if strict:
            min_props = _int_keyword(schema, "minProperties", path, errs, strict)
            max_props = _int_keyword(schema, "maxProperties", path, errs, strict)
            if min_props is not None and len(value) < min_props:
                errs.append("%s: 对象字段数至少 %d" % (path, min_props))
            if max_props is not None and len(value) > max_props:
                errs.append("%s: 对象字段数最多 %d" % (path, max_props))
        extra_schema = schema.get("additionalProperties")
        if extra_schema is False:
            for key in value:
                if key not in props:
                    errs.append("%s: 不允许的额外字段 %s" % (path, key))
        elif strict and isinstance(extra_schema, dict):
            for key in value:
                if key not in props:
                    _validate(value[key], extra_schema, path + "." + str(key), errs, strict=True)
        for key, sub in props.items():
            if key in value:
                _validate(value[key], sub, path + "." + key, errs, strict=strict)

    if isinstance(value, list):
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for i, item in enumerate(value):
                _validate(item, item_schema, "%s[%d]" % (path, i), errs, strict=strict)
        if strict:
            min_items = _int_keyword(schema, "minItems", path, errs, strict)
            max_items = _int_keyword(schema, "maxItems", path, errs, strict)
            if min_items is not None and len(value) < min_items:
                errs.append("%s: 数组元素至少 %d 个" % (path, min_items))
            if max_items is not None and len(value) > max_items:
                errs.append("%s: 数组元素最多 %d 个" % (path, max_items))
            if schema.get("uniqueItems") is True:
                seen = []
                for item in value:
                    if item in seen:
                        errs.append("%s: 数组元素必须唯一" % path)
                        break
                    seen.append(item)
            if "contains" in schema and isinstance(schema["contains"], dict):
                matched = False
                for item in value:
                    probe = []
                    _validate(item, schema["contains"], path, probe, strict=True)
                    if not probe:
                        matched = True
                        break
                if not matched:
                    errs.append("%s: 数组必须包含至少一个满足 contains 的元素" % path)

    if not strict:
        return

    for kw in ("allOf", "anyOf", "oneOf"):
        if kw in schema:
            if not isinstance(schema[kw], list):
                errs.append("%s: schema 的 %s 必须是数组" % (path, kw))
                continue
            if kw == "allOf":
                for sub in schema[kw]:
                    _validate(value, sub, path, errs, strict=True)
            elif kw == "anyOf":
                passed = False
                for sub in schema[kw]:
                    probe = []
                    _validate(value, sub, path, probe, strict=True)
                    if not probe:
                        passed = True
                        break
                if not passed:
                    errs.append("%s: 不满足 anyOf 任一分支" % path)
            else:
                matches = 0
                for sub in schema[kw]:
                    probe = []
                    _validate(value, sub, path, probe, strict=True)
                    if not probe:
                        matches += 1
                if matches != 1:
                    errs.append("%s: 必须且只能满足 oneOf 一个分支（实际 %d 个）" % (path, matches))
    if "not" in schema:
        if not isinstance(schema["not"], dict):
            errs.append("%s: schema 的 not 必须是对象" % path)
        else:
            probe = []
            _validate(value, schema["not"], path, probe, strict=True)
            if not probe:
                errs.append("%s: 不能匹配 not 子 schema" % path)
    if "if" in schema:
        if not isinstance(schema["if"], dict):
            errs.append("%s: schema 的 if 必须是对象" % path)
        else:
            probe = []
            _validate(value, schema["if"], path, probe, strict=True)
            branch = schema.get("then") if not probe else schema.get("else")
            if branch is not None:
                _validate(value, branch, path, errs, strict=True)


def validate(instance, schema, *, strict=False) -> list:
    """校验 instance 是否符合 schema。

    strict=False：保持 M3 契约，未知关键字忽略；
    strict=True：fail-closed，未支持校验关键字/未知 type/坏正则/坏 format 都报错。
    返回错误字符串列表，空列表表示通过。
    """
    errs = []
    _validate(instance, schema, "$", errs, strict=strict)
    return errs
