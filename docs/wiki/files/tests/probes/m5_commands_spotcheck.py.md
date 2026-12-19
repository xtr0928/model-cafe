# `tests/probes/m5_commands_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m5_commands_spotcheck.py) · 行数 341 · 类 1 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m5_commands_spotcheck.py`
- **语言/类型**：python
- **行数**：341
- **模块用途**：M5-T1 独立抽查：Command API 的命令核心。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M5-T1 独立抽查：Command API 的命令核心。

不采信子代理自己的测试。按 M5 契约第 3、4、9 节与第 13 节逐条验：
规范化与两个哈希、三张封闭分类表、状态机、幂等、拒绝留痕、同事务、脱敏。
运行：python3 tests/probes/m5_commands_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`json`、`os`、`sqlite3`、`sys`、`tempfile`、`core.errors`、`core.events`、`core`、`control`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 17 |
| `problems` | — | `[]` | 25 |
| `count` | — | `0` | 26 |
| `CLOSED_EVENTS` | — | `{'command.proposed', 'command.approved', 'command.denied', 'command.executing', 'command.…` | 39 |

## 类与继承

<a id="cls-0"></a>
### `FlakyStore`

- **定义位置**：`tests/probes/m5_commands_spotcheck.py:47`（[查看源码](../../../../../tests/probes/m5_commands_spotcheck.py#L47)）
- **继承自**：`EventStore`（[EventStore](../../platform/core/events.py.md#cls-1)）
- **所属文件**：[`tests/probes/m5_commands_spotcheck.py`](m5_commands_spotcheck.py.md)
- **作用**：可以在落某类事件时故意失败，用来验「状态与事件同事务」。
- **类属性/常量**：`fail_type` = `None`
- **方法**（1）：`_insert_event`

<details><summary>docstring / 说明原文</summary>

```text
可以在落某类事件时故意失败，用来验「状态与事件同事务」。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m5_commands_spotcheck.py:29`（[查看源码](../../../../../tests/probes/m5_commands_spotcheck.py#L29)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `cond` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `print`、`append`）
- **主要调用**：`print`、`append`


<a id="fn-1"></a>
### `FlakyStore._insert_event`

- **定义**：`def _insert_event(self, type, **kw)`
- **定义位置**：`tests/probes/m5_commands_spotcheck.py:52`（[查看源码](../../../../../tests/probes/m5_commands_spotcheck.py#L52)）
- **种类与所属**：方法，属于类 `FlakyStore`（[FlakyStore](m5_commands_spotcheck.py.md#cls-0)）；类基类：`EventStore`
- **继承/覆盖**：覆盖自 `EventStore._insert_event`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type` | — | — | 位置参数 | 是 | — |
  | `**kw` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `_insert_event()`
- **作用**：内部辅助 insert event（主要调用 `RuntimeError`、`_insert_event`；返回 _insert_event()）
- **主要调用**：`RuntimeError`、`_insert_event`
- **可能抛出**：`RuntimeError`


<a id="fn-2"></a>
### `events_of`

- **定义**：`def events_of(store, after = 0)`
- **定义位置**：`tests/probes/m5_commands_spotcheck.py:58`（[查看源码](../../../../../tests/probes/m5_commands_spotcheck.py#L58)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `after` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 events of（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-3"></a>
### `types_of`

- **定义**：`def types_of(store, after = 0)`
- **定义位置**：`tests/probes/m5_commands_spotcheck.py:62`（[查看源码](../../../../../tests/probes/m5_commands_spotcheck.py#L62)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `after` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 types of（主要调用 `events_of`；返回 list/生成器）
- **主要调用**：`events_of`


<a id="fn-4"></a>
### `base_request`

- **定义**：`def base_request(**over)`
- **定义位置**：`tests/probes/m5_commands_spotcheck.py:66`（[查看源码](../../../../../tests/probes/m5_commands_spotcheck.py#L66)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**over` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 req`
- **作用**：函数 base request（主要调用 `update`；返回 变量 req）
- **主要调用**：`update`


<a id="fn-5"></a>
### `as_params`

- **定义**：`def as_params(value)`
- **定义位置**：`tests/probes/m5_commands_spotcheck.py:82`（[查看源码](../../../../../tests/probes/m5_commands_spotcheck.py#L82)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `loads() | dict | bool`
- **作用**：函数 as params（主要调用 `isinstance`、`loads`；返回 loads()/dict/bool）
- **主要调用**：`isinstance`、`loads`


<a id="fn-6"></a>
### `row_state`

- **定义**：`def row_state(db_path, command_id)`
- **定义位置**：`tests/probes/m5_commands_spotcheck.py:91`（[查看源码](../../../../../tests/probes/m5_commands_spotcheck.py#L91)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `db_path` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式|None`
- **作用**：函数 row state（主要调用 `connect`、`execute`、`fetchone`、`close`；返回 表达式|None）
- **主要调用**：`connect`、`execute`、`fetchone`、`close`


<a id="fn-7"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m5_commands_spotcheck.py:101`（[查看源码](../../../../../tests/probes/m5_commands_spotcheck.py#L101)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `mkdtemp`、`FlakyStore`、`join`、`CommandStore`；返回 int）
- **主要调用**：`mkdtemp`、`FlakyStore`、`join`、`CommandStore`、`print`、`check`、`canonical_json`、`base_request`、`request_hash`、`len`、`action_hash`、`dumps`
