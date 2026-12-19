# `platform/core/jsonschema.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/core/jsonschema.py) · 行数 394 · 类 0 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/core/jsonschema.py`
- **语言/类型**：python
- **行数**：394
- **模块用途**：最小 JSON Schema 校验器（契约第 8.3 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
最小 JSON Schema 校验器（契约第 8.3 节）。

- 默认模式保持 M3 契约：只校验 SUPPORTED_KEYWORDS，未知关键字忽略并继续，
  使 draft-07 / 2020-12 的扩展写法不会让旧包无法加载。
- 严格模式 strict=True：面向 json_validator 等 fail-closed 场景。
  支持更多常用关键字；遇到未支持的校验关键字、未知 type、非法 pattern
  或未知 format 时直接报错，不静默放过。

错误信息带字段路径：根是 "$"，对象属性是 "$.a.b"，数组元素是 "$.a[0]"。

本模块是 platform/mcp/submit_server.py、platform/runner/artifacts.py 与
Workbench json_validator 共用实现。只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`datetime`、`ipaddress`、`re`、`urllib.parse`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `SUPPORTED_KEYWORDS` | — | `('type', 'required', 'properties', 'items', 'enum', 'additionalProperties', 'minimum', 'm…` | 25 |
| `STRICT_EXTENDED_KEYWORDS` | — | `('const', 'exclusiveMinimum', 'exclusiveMaximum', 'multipleOf', 'minItems', 'maxItems', '…` | 40 |
| `ANNOTATION_KEYWORDS` | — | `frozenset({'$schema', '$id', '$comment', 'title', 'description', 'default', 'examples', '…` | 62 |
| `_TYPES` | — | `frozenset({'object', 'array', 'string', 'boolean', 'integer', 'number', 'null'})` | 79 |
| `_EMAIL_RE` | — | `re.compile('^[^@\\\\s]+@[^@\\\\s]+\\\\.[^@\\\\s]+$')` | 80 |
| `_UUID_RE` | — | `re.compile('^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$…` | 81 |
| `__all__` | — | `['SUPPORTED_KEYWORDS', 'STRICT_EXTENDED_KEYWORDS', 'ANNOTATION_KEYWORDS', 'validate', 'ty…` | 85 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `type_ok`

- **定义**：`def type_ok(value, want) -> bool`
- **定义位置**：`platform/core/jsonschema.py:94`（[查看源码](../../../../../platform/core/jsonschema.py#L94)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |
  | `want` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `any() | isinstance() | bool`
- **作用**：类型检查。want 是单个类型名或类型名列表；不认识的类型名一律放行（兼容模式）。
- **主要调用**：`isinstance`、`any`、`type_ok`

<details><summary>docstring / 说明原文</summary>

```text
类型检查。want 是单个类型名或类型名列表；不认识的类型名一律放行（兼容模式）。
```
</details>


<a id="fn-1"></a>
### `_type_names_ok`

- **定义**：`def _type_names_ok(want) -> bool`
- **定义位置**：`platform/core/jsonschema.py:115`（[查看源码](../../../../../platform/core/jsonschema.py#L115)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `want` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：内部辅助 type names ok（主要调用 `isinstance`、`bool`、`all`；返回 bool）
- **主要调用**：`isinstance`、`bool`、`all`


<a id="fn-2"></a>
### `_is_number`

- **定义**：`def _is_number(value) -> bool`
- **定义位置**：`platform/core/jsonschema.py:120`（[查看源码](../../../../../platform/core/jsonschema.py#L120)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：内部辅助 is number（主要调用 `isinstance`；返回 bool）
- **主要调用**：`isinstance`


<a id="fn-3"></a>
### `_int_keyword`

- **定义**：`def _int_keyword(schema, key, path, errs, strict, *, minimum = 0)`
- **定义位置**：`platform/core/jsonschema.py:124`（[查看源码](../../../../../platform/core/jsonschema.py#L124)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `schema` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `errs` | — | — | 位置参数 | 是 | — |
  | `strict` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `minimum` | — | `0` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None | 变量 val`
- **作用**：取非负整数型 schema 关键字；类型不对时 strict 报错、legacy 忽略。
- **主要调用**：`get`、`isinstance`、`append`

<details><summary>docstring / 说明原文</summary>

```text
取非负整数型 schema 关键字；类型不对时 strict 报错、legacy 忽略。
```
</details>


<a id="fn-4"></a>
### `_number_keyword`

- **定义**：`def _number_keyword(schema, key, path, errs, strict)`
- **定义位置**：`platform/core/jsonschema.py:137`（[查看源码](../../../../../platform/core/jsonschema.py#L137)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `schema` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `errs` | — | — | 位置参数 | 是 | — |
  | `strict` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 val`
- **作用**：取数字型 schema 关键字；类型不对时 strict 报错、legacy 忽略。
- **主要调用**：`get`、`_is_number`、`append`

<details><summary>docstring / 说明原文</summary>

```text
取数字型 schema 关键字；类型不对时 strict 报错、legacy 忽略。
```
</details>


<a id="fn-5"></a>
### `_format_ok`

- **定义**：`def _format_ok(value: str, fmt: str) -> tuple[bool, str | None]`
- **定义位置**：`platform/core/jsonschema.py:149`（[查看源码](../../../../../platform/core/jsonschema.py#L149)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `str` | — | 位置参数 | 是 | — |
  | `fmt` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple[bool, str | None]`；静态推断 `tuple`
- **作用**：严格模式的常用 format 断言；未知 format 返回错误。
- **主要调用**：`bool`、`match`、`urlparse`、`fromisoformat`、`replace`、`ip_address`

<details><summary>docstring / 说明原文</summary>

```text
严格模式的常用 format 断言；未知 format 返回错误。
```
</details>


<a id="fn-6"></a>
### `_validate`

- **定义**：`def _validate(value, schema, path, errs, strict = False)`
- **定义位置**：`platform/core/jsonschema.py:181`（[查看源码](../../../../../platform/core/jsonschema.py#L181)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |
  | `schema` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `errs` | — | — | 位置参数 | 是 | — |
  | `strict` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 validate（主要调用 `isinstance`、`append`、`set`、`sorted`）
- **主要调用**：`isinstance`、`append`、`set`、`sorted`、`str`、`get`、`_type_names_ok`、`type_ok`、`type`、`_int_keyword`、`len`、`search`


<a id="fn-7"></a>
### `validate`

- **定义**：`def validate(instance, schema, *, strict = False) -> list`
- **定义位置**：`platform/core/jsonschema.py:385`（[查看源码](../../../../../platform/core/jsonschema.py#L385)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `instance` | — | — | 位置参数 | 是 | — |
  | `schema` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `strict` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `list`；静态推断 `变量 errs`
- **作用**：校验 instance 是否符合 schema。
- **主要调用**：`_validate`

<details><summary>docstring / 说明原文</summary>

```text
校验 instance 是否符合 schema。

strict=False：保持 M3 契约，未知关键字忽略；
strict=True：fail-closed，未支持校验关键字/未知 type/坏正则/坏 format 都报错。
返回错误字符串列表，空列表表示通过。
```
</details>
