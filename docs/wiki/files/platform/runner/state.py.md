# `platform/runner/state.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/state.py) · 行数 575 · 类 1 · 函数/方法 18

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/state.py`
- **语言/类型**：python
- **行数**：575
- **模块用途**：三层状态机：Run、Stage、Attempt（M3 契约第 5 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
三层状态机：Run、Stage、Attempt（M3 契约第 5 节）。

规矩：

- 投影表 runs、stages、attempts 建在同一个 platform.db 里（EventStore 的库）。
- 每次迁移在一个 SQLite 事务里做两件事：更新投影表、追加一条事件。
  事件类型分别是 run.state.changed、stage.state.changed、attempt.state.changed，
  payload 带 from、to，以及 reason（Run、Stage）或 end_reason（Attempt）。
- 状态以投影表为准，事件是留痕；两者不一致就是 bug。
- 非法迁移抛 PlatformError（PRECONDITION_FAILED）。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`datetime`、`core.errors`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `RUN_STATES` | — | `('created', 'initialized', 'checked', 'bound', 'running', 'waiting_human', 'succeeded', '…` | 25 |
| `STAGE_STATES` | — | `('pending', 'dispatching', 'running', 'gating', 'succeeded', 'waiting_permission', 'waiti…` | 39 |
| `ATTEMPT_STATES` | — | `('created', 'starting', 'active', 'cancelling', 'ended')` | 54 |
| `END_REASONS` | — | `('completed', 'error', 'timeout', 'cancelled', 'usage_limit', 'protocol_error', 'process_…` | 62 |
| `RUN_TRANSITIONS` | — | `{'created': {'initialized', 'blocked', 'failed', 'cancelling', 'cancelled'}, 'initialized…` | 76 |
| `STAGE_TRANSITIONS` | — | `{'pending': {'dispatching', 'blocked', 'failed', 'cancelled'}, 'dispatching': {'running',…` | 100 |
| `ATTEMPT_TRANSITIONS` | — | `{'created': {'starting', 'cancelling'}, 'starting': {'active', 'cancelling', 'ended'}, 'a…` | 126 |
| `ACTIVE_ATTEMPT_STATES` | — | `('created', 'starting', 'active', 'cancelling')` | 135 |
| `EVENT_RUN_CHANGED` | — | `'run.state.changed'` | 137 |
| `EVENT_STAGE_CHANGED` | — | `'stage.state.changed'` | 138 |
| `EVENT_ATTEMPT_CHANGED` | — | `'attempt.state.changed'` | 139 |

## 类与继承

<a id="cls-0"></a>
### `StateStore`

- **定义位置**：`platform/runner/state.py:154`（[查看源码](../../../../../platform/runner/state.py#L154)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/runner/state.py`](state.py.md)
- **作用**：三层状态机。投影与事件在同一个 SQLite 事务里落盘。
- **方法**（15）：`__init__`、`_ensure_tables`、`create_run`、`backfill_run_workflow`、`create_stage`、`create_attempt`、`transition_run`、`transition_stage`、`transition_attempt`、`_check_transition`、`get_run`、`get_stage`、`get_attempt`、`list_stages`、`list_attempts`

<details><summary>docstring / 说明原文</summary>

```text
三层状态机。投影与事件在同一个 SQLite 事务里落盘。

events 是 core.events.EventStore；投影表建在它的 platform.db 里。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/runner/state.py:142`（[查看源码](../../../../../platform/runner/state.py#L142)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `now()`
- **作用**：ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。
- **主要调用**：`now`

<details><summary>docstring / 说明原文</summary>

```text
ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。
```
</details>


<a id="fn-1"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/runner/state.py:147`（[查看源码](../../../../../platform/runner/state.py#L147)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | — | — | 位置参数 | 是 | — |
  | `**details` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `PlatformError()`
- **作用**：统一抛 PlatformError（PRECONDITION_FAILED）。
- **主要调用**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
统一抛 PlatformError（PRECONDITION_FAILED）。
```
</details>


<a id="fn-2"></a>
### `StateStore.__init__`

- **定义**：`def __init__(self, events)`
- **定义位置**：`platform/runner/state.py:160`（[查看源码](../../../../../platform/runner/state.py#L160)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `StateStore` 实例
- **主要调用**：`_ensure_tables`


<a id="fn-3"></a>
### `StateStore._ensure_tables`

- **定义**：`def _ensure_tables(self) -> None`
- **定义位置**：`platform/runner/state.py:166`（[查看源码](../../../../../platform/runner/state.py#L166)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 ensure tables（主要调用 `transaction`、`execute`）
- **主要调用**：`transaction`、`execute`


<a id="fn-4"></a>
### `StateStore.create_run`

- **定义**：`def create_run(self, *, run_id, workflow_id, workflow_hash, project, data_dir) -> None`
- **定义位置**：`platform/runner/state.py:221`（[查看源码](../../../../../platform/runner/state.py#L221)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `workflow_id` | — | — | 仅关键字参数 | 是 | — |
  | `workflow_hash` | — | — | 仅关键字参数 | 是 | — |
  | `project` | — | — | 仅关键字参数 | 是 | — |
  | `data_dir` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：建一个 Run，初始状态 created。重复 id 抛错，不静默覆盖。
- **主要调用**：`_now_iso`、`transaction`、`execute`、`_fail`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
建一个 Run，初始状态 created。重复 id 抛错，不静默覆盖。
```
</details>


<a id="fn-5"></a>
### `StateStore.backfill_run_workflow`

- **定义**：`def backfill_run_workflow(self, *, run_id, workflow_id, workflow_hash) -> bool`
- **定义位置**：`platform/runner/state.py:250`（[查看源码](../../../../../platform/runner/state.py#L250)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `workflow_id` | — | — | 仅关键字参数 | 是 | — |
  | `workflow_hash` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：完整解析成功后，把 run 行里的 unknown 占位回填成真实身份。
- **主要调用**：`isinstance`、`strip`、`_fail`、`transaction`、`execute`、`_now_iso`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
完整解析成功后，把 run 行里的 unknown 占位回填成真实身份。

只允许替换 sha256:unknown；已有真实哈希时绝不覆盖。留痕由调用方
紧接着写 flow.loaded（带 hash_backfilled），这里只改投影元数据，
不伪造一次状态迁移。返回 True 表示确实进行了回填。
```
</details>


<a id="fn-6"></a>
### `StateStore.create_stage`

- **定义**：`def create_stage(self, *, stage_id, run_id, node_id, role, mode, worktree) -> None`
- **定义位置**：`platform/runner/state.py:287`（[查看源码](../../../../../platform/runner/state.py#L287)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `node_id` | — | — | 仅关键字参数 | 是 | — |
  | `role` | — | — | 仅关键字参数 | 是 | — |
  | `mode` | — | — | 仅关键字参数 | 是 | — |
  | `worktree` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：建一个 Stage，初始状态 pending。重复 id 抛错。
- **主要调用**：`_now_iso`、`transaction`、`execute`、`_fail`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
建一个 Stage，初始状态 pending。重复 id 抛错。
```
</details>


<a id="fn-7"></a>
### `StateStore.create_attempt`

- **定义**：`def create_attempt(self, *, attempt_id, stage_id, agent_id) -> None`
- **定义位置**：`platform/runner/state.py:322`（[查看源码](../../../../../platform/runner/state.py#L322)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `agent_id` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：建一个 Attempt，初始状态 created。
- **主要调用**：`_now_iso`、`transaction`、`execute`、`_fail`、`join`、`tuple`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
建一个 Attempt，初始状态 created。

同一时刻一个 Agent 最多一个活动 Attempt：同一 stage 上已有活动
Attempt 时建新的要抛错。重试要等旧 Attempt 结束后再建。
```
</details>


<a id="fn-8"></a>
### `StateStore.transition_run`

- **定义**：`def transition_run(self, run_id, to_state, *, reason = None) -> None`
- **定义位置**：`platform/runner/state.py:378`（[查看源码](../../../../../platform/runner/state.py#L378)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `to_state` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `reason` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：Run 换状态：同事务里更新投影并追加 run.state.changed。
- **主要调用**：`transaction`、`execute`、`_fail`、`_check_transition`、`_now_iso`、`append`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
Run 换状态：同事务里更新投影并追加 run.state.changed。
```
</details>


<a id="fn-9"></a>
### `StateStore.transition_stage`

- **定义**：`def transition_stage(self, stage_id, to_state, *, reason = None) -> None`
- **定义位置**：`platform/runner/state.py:401`（[查看源码](../../../../../platform/runner/state.py#L401)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |
  | `to_state` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `reason` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：Stage 换状态：同事务里更新投影并追加 stage.state.changed。
- **主要调用**：`transaction`、`execute`、`_fail`、`_check_transition`、`_now_iso`、`append`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
Stage 换状态：同事务里更新投影并追加 stage.state.changed。
```
</details>


<a id="fn-10"></a>
### `StateStore.transition_attempt`

- **定义**：`def transition_attempt(self, attempt_id, to_state, *, end_reason = None) -> None`
- **定义位置**：`platform/runner/state.py:425`（[查看源码](../../../../../platform/runner/state.py#L425)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | — | 位置参数 | 是 | — |
  | `to_state` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `end_reason` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：Attempt 换状态：同事务里更新投影并追加 attempt.state.changed。
- **主要调用**：`transaction`、`execute`、`_fail`、`_check_transition`、`list`、`_now_iso`、`append`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
Attempt 换状态：同事务里更新投影并追加 attempt.state.changed。

走到 ended 必须给 end_reason；不到 ended 不许给。
```
</details>


<a id="fn-11"></a>
### `StateStore._check_transition`

- **定义**：`def _check_transition(kind, ident, from_state, to_state, states, transitions)`
- **定义位置**：`platform/runner/state.py:497`（[查看源码](../../../../../platform/runner/state.py#L497)）
- **种类与所属**：静态方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `kind` | — | — | 位置参数 | 是 | — |
  | `ident` | — | — | 位置参数 | 是 | — |
  | `from_state` | — | — | 位置参数 | 是 | — |
  | `to_state` | — | — | 位置参数 | 是 | — |
  | `states` | — | — | 位置参数 | 是 | — |
  | `transitions` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：迁移合法性检查：状态必须在集合里，且在迁移表里。
- **主要调用**：`_fail`、`list`、`get`、`set`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
迁移合法性检查：状态必须在集合里，且在迁移表里。
```
</details>


<a id="fn-12"></a>
### `StateStore.get_run`

- **定义**：`def get_run(self, run_id) -> dict`
- **定义位置**：`platform/runner/state.py:518`（[查看源码](../../../../../platform/runner/state.py#L518)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_row_to_dict()`
- **作用**：读一个 Run 的投影。不存在抛错。
- **主要调用**：`transaction`、`execute`、`_fail`、`_row_to_dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
读一个 Run 的投影。不存在抛错。
```
</details>


<a id="fn-13"></a>
### `StateStore.get_stage`

- **定义**：`def get_stage(self, stage_id) -> dict`
- **定义位置**：`platform/runner/state.py:528`（[查看源码](../../../../../platform/runner/state.py#L528)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_row_to_dict()`
- **作用**：读一个 Stage 的投影。不存在抛错。
- **主要调用**：`transaction`、`execute`、`_fail`、`_row_to_dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
读一个 Stage 的投影。不存在抛错。
```
</details>


<a id="fn-14"></a>
### `StateStore.get_attempt`

- **定义**：`def get_attempt(self, attempt_id) -> dict`
- **定义位置**：`platform/runner/state.py:538`（[查看源码](../../../../../platform/runner/state.py#L538)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_row_to_dict()`
- **作用**：读一个 Attempt 的投影。不存在抛错。
- **主要调用**：`transaction`、`execute`、`_fail`、`_row_to_dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
读一个 Attempt 的投影。不存在抛错。
```
</details>


<a id="fn-15"></a>
### `StateStore.list_stages`

- **定义**：`def list_stages(self, run_id) -> list`
- **定义位置**：`platform/runner/state.py:548`（[查看源码](../../../../../platform/runner/state.py#L548)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：列出一个 Run 的全部 Stage（按创建时间、再按 stage_id 排）。
- **主要调用**：`transaction`、`execute`、`_row_to_dict`

<details><summary>docstring / 说明原文</summary>

```text
列出一个 Run 的全部 Stage（按创建时间、再按 stage_id 排）。
```
</details>


<a id="fn-16"></a>
### `StateStore.list_attempts`

- **定义**：`def list_attempts(self, stage_id) -> list`
- **定义位置**：`platform/runner/state.py:560`（[查看源码](../../../../../platform/runner/state.py#L560)）
- **种类与所属**：方法，属于类 `StateStore`（[StateStore](state.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：列出一个 Stage 的全部 Attempt（按创建时间、再按 attempt_id 排）。
- **主要调用**：`transaction`、`execute`、`_row_to_dict`

<details><summary>docstring / 说明原文</summary>

```text
列出一个 Stage 的全部 Attempt（按创建时间、再按 attempt_id 排）。
```
</details>


<a id="fn-17"></a>
### `_row_to_dict`

- **定义**：`def _row_to_dict(row) -> dict`
- **定义位置**：`platform/runner/state.py:573`（[查看源码](../../../../../platform/runner/state.py#L573)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：sqlite3.Row 转普通字典。
- **主要调用**：`keys`

<details><summary>docstring / 说明原文</summary>

```text
sqlite3.Row 转普通字典。
```
</details>
