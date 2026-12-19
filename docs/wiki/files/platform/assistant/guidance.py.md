# `platform/assistant/guidance.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/assistant/guidance.py) · 行数 242 · 类 0 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/assistant/guidance.py`
- **语言/类型**：python
- **行数**：242
- **模块用途**：助手转达的人类指导（M6 契约第 5 节、T3）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
助手转达的人类指导（M6 契约第 5 节、T3）。

queue 档：助手只能**排队**一条指导，由工头在**下一个阶段的提示词**里注入；
**不打断当前轮**（native 档未实现：Kimi 能力档案 steer = none）。

规矩：
- guidance 表建在 events 的同一个 platform.db 里。
- text 落库前必须过 core.events.redact。
- agent.guidance.queued 的 payload **只放长度与 guidance_id**，不许放 text 原文。
- 状态：pending → injected（下个阶段注入了）／expired（run 结束了还没注入）。
- 只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`sys`、`datetime`、`core.errors`、`core.events`、`core.ids`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 22 |
| `__all__` | — | `['ensure_table', 'queue', 'pending_for_run', 'mark_injected', 'reject_pending', 'TABLE_NA…` | 30 |
| `TABLE_NAME` | — | `'guidance'` | 42 |
| `EVENT_QUEUED` | — | `'agent.guidance.queued'` | 43 |
| `EVENT_INJECTED` | — | `'agent.guidance.injected'` | 44 |
| `EVENT_REJECTED` | — | `'agent.guidance.rejected'` | 45 |
| `_DEFAULT_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 47 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/assistant/guidance.py:50`（[查看源码](../../../../../platform/assistant/guidance.py#L50)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `now()`
- **作用**：内部辅助 now iso（主要调用 `now`；返回 now()）
- **主要调用**：`now`


<a id="fn-1"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/assistant/guidance.py:54`（[查看源码](../../../../../platform/assistant/guidance.py#L54)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | — | — | 位置参数 | 是 | — |
  | `**details` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `PlatformError()`
- **作用**：内部辅助 fail（主要调用 `PlatformError`；返回 PlatformError()）
- **主要调用**：`PlatformError`


<a id="fn-2"></a>
### `_row_to_dict`

- **定义**：`def _row_to_dict(row) -> dict`
- **定义位置**：`platform/assistant/guidance.py:58`（[查看源码](../../../../../platform/assistant/guidance.py#L58)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 row to dict（返回 dict）


<a id="fn-3"></a>
### `ensure_table`

- **定义**：`def ensure_table(events) -> None`
- **定义位置**：`platform/assistant/guidance.py:72`（[查看源码](../../../../../platform/assistant/guidance.py#L72)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：建 guidance 表（幂等）。
- **主要调用**：`_fail`、`transaction`、`execute`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
建 guidance 表（幂等）。
```
</details>


<a id="fn-4"></a>
### `queue`

- **定义**：`def queue(events, *, run_id, stage_id, text, created_by) -> dict`
- **定义位置**：`platform/assistant/guidance.py:97`（[查看源码](../../../../../platform/assistant/guidance.py#L97)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `text` | — | — | 仅关键字参数 | 是 | — |
  | `created_by` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：排一条指导。同事务：插行 + 落 agent.guidance.queued（**不含 text 原文**）。
- **主要调用**：`isinstance`、`strip`、`_fail`、`redact`、`str`、`new_id`、`_now_iso`、`ensure_table`、`transaction`、`execute`、`append`、`dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
排一条指导。同事务：插行 + 落 agent.guidance.queued（**不含 text 原文**）。
```
</details>


<a id="fn-5"></a>
### `pending_for_run`

- **定义**：`def pending_for_run(events, run_id) -> list`
- **定义位置**：`platform/assistant/guidance.py:152`（[查看源码](../../../../../platform/assistant/guidance.py#L152)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：该 run 还没注入的指导，按 created_at 升序。
- **主要调用**：`_fail`、`ensure_table`、`transaction`、`execute`、`_row_to_dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
该 run 还没注入的指导，按 created_at 升序。
```
</details>


<a id="fn-6"></a>
### `mark_injected`

- **定义**：`def mark_injected(events, guidance_id, *, stage_id) -> dict`
- **定义位置**：`platform/assistant/guidance.py:166`（[查看源码](../../../../../platform/assistant/guidance.py#L166)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `guidance_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_row_to_dict()`
- **作用**：把一条 pending 指导置 injected，并落 agent.guidance.injected。
- **主要调用**：`_fail`、`ensure_table`、`_now_iso`、`transaction`、`execute`、`append`、`dict`、`_row_to_dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
把一条 pending 指导置 injected，并落 agent.guidance.injected。
```
</details>


<a id="fn-7"></a>
### `reject_pending`

- **定义**：`def reject_pending(events, run_id, *, reason) -> list`
- **定义位置**：`platform/assistant/guidance.py:202`（[查看源码](../../../../../platform/assistant/guidance.py#L202)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `reason` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list | list/生成器`
- **作用**：run 结束时把还没注入的 pending 指导置 expired，落 agent.guidance.rejected。
- **主要调用**：`_fail`、`ensure_table`、`_now_iso`、`transaction`、`execute`、`join`、`append`、`dict`、`str`、`_row_to_dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
run 结束时把还没注入的 pending 指导置 expired，落 agent.guidance.rejected。

返回被拒（expired）的列表。没有 pending 时不落事件，返回空列表。
```
</details>
