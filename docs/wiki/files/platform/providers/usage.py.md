# `platform/providers/usage.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/providers/usage.py) · 行数 224 · 类 0 · 函数/方法 7

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/providers/usage.py`
- **语言/类型**：python
- **行数**：224
- **模块用途**：按 (harness, provider, model) 三元组统计 Attempt 用量（M7-T4）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
按 (harness, provider, model) 三元组统计 Attempt 用量（M7-T4）。

规矩：
- **只读**：不写任何表、不落事件。
- 身份取值顺序：model 优先取 model_applied（会话实际生效的模型），
  取不到才退回声明的 model，再取不到写 "unknown"。
- 声明值与实际值不一致要计数留痕（model_declared_mismatch），不许悄悄按声明值统计。
- 用量：厂商返回了就累加；**拿不到就写字符串 "unknown"，不许写 0、不许估算**；
  同一组里部分有用量、部分没有 → 组级 usage 写 "unknown" 且 usage_partial 为真。
- 分组键用三元组比较，绝不用「同一家」这种粗口径。
- 结果按 (harness, provider, model) 升序，顺序稳定。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`json`、`sqlite3`、`pathlib`、`core.errors`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['aggregate', 'aggregate_db', 'UNKNOWN']` | 26 |
| `UNKNOWN` | — | `'unknown'` | 28 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_get`

- **定义**：`def _get(obj, key, default = None)`
- **定义位置**：`platform/providers/usage.py:31`（[查看源码](../../../../../platform/providers/usage.py#L31)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |
  | `default` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `get() | getattr()`
- **作用**：内部辅助 get（主要调用 `isinstance`、`get`、`getattr`；返回 get()/getattr()）
- **主要调用**：`isinstance`、`get`、`getattr`


<a id="fn-1"></a>
### `_norm_event`

- **定义**：`def _norm_event(event)`
- **定义位置**：`platform/providers/usage.py:37`（[查看源码](../../../../../platform/providers/usage.py#L37)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `event` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：把事件对象或 dict 统一成 (type, attempt_id, payload)。
- **主要调用**：`_get`、`isinstance`、`loads`、`str`

<details><summary>docstring / 说明原文</summary>

```text
把事件对象或 dict 统一成 (type, attempt_id, payload)。
```
</details>


<a id="fn-2"></a>
### `_str_or_none`

- **定义**：`def _str_or_none(value)`
- **定义位置**：`platform/providers/usage.py:52`（[查看源码](../../../../../platform/providers/usage.py#L52)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `strip() | None`
- **作用**：内部辅助 str or none（主要调用 `isinstance`、`strip`；返回 strip()/None）
- **主要调用**：`isinstance`、`strip`


<a id="fn-3"></a>
### `_usage_dict`

- **定义**：`def _usage_dict(value)`
- **定义位置**：`platform/providers/usage.py:58`（[查看源码](../../../../../platform/providers/usage.py#L58)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | bool`
- **作用**：取出 dict 形式的用量（input/output/total_tokens）；不是就返回 None。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
取出 dict 形式的用量（input/output/total_tokens）；不是就返回 None。
```
</details>


<a id="fn-4"></a>
### `aggregate`

- **定义**：`def aggregate(events) -> list`
- **定义位置**：`platform/providers/usage.py:70`（[查看源码](../../../../../platform/providers/usage.py#L70)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 result`
- **作用**：按三元组统计 Attempt。events 是事件列表（对象或 dict 都行）。只读。
- **主要调用**：`_norm_event`、`slot`、`_str_or_none`、`get`、`_usage_dict`、`isinstance`、`append`、`sorted`、`pop`、`len`、`sum`

<details><summary>docstring / 说明原文</summary>

```text
按三元组统计 Attempt。events 是事件列表（对象或 dict 都行）。只读。
```
</details>


<a id="fn-5"></a>
### `aggregate.<locals>.slot`

- **定义**：`def slot(attempt_id)`
- **定义位置**：`platform/providers/usage.py:75`（[查看源码](../../../../../platform/providers/usage.py#L75)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `attempt_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：函数 slot（主要调用 `append`；返回 表达式）
- **主要调用**：`append`


<a id="fn-6"></a>
### `aggregate_db`

- **定义**：`def aggregate_db(db_path) -> list`
- **定义位置**：`platform/providers/usage.py:180`（[查看源码](../../../../../platform/providers/usage.py#L180)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `db_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `aggregate()`
- **作用**：只读打开 platform.db 读 events 表后调 aggregate。
- **主要调用**：`Path`、`str`、`is_file`、`PlatformError`、`connect`、`execute`、`close`、`isinstance`、`loads`、`append`、`aggregate`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
只读打开 platform.db 读 events 表后调 aggregate。

库不存在或 events 表不存在 → PlatformError(PRECONDITION_FAILED)，不当成空统计。
```
</details>
