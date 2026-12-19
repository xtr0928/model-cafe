# `platform/assistant/queries.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/assistant/queries.py) · 行数 874 · 类 1 · 函数/方法 42

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/assistant/queries.py`
- **语言/类型**：python
- **行数**：874
- **模块用途**：平台助手的只读查询工具（M6 契约第 3 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
平台助手的只读查询工具（M6 契约第 3 节）。

12 个只读方法，给助手"看平台状态"的那半边能力。规矩逐条对应任务书：

- **全部只读**：不写任何表、不落任何事件。助手自己的会话事件由 M6-T4 的会话层落。
  投影表与命令表用 M5 已验收的 StateStore／CommandStore／ApprovalStore 读；
  这些 store 的构造函数只发一次 CREATE TABLE IF NOT EXISTS，查询本身不写任何行。
- **每个返回值都带 "trust": "data" 与 "source"**，并且整个返回值先过 core.events.redact。
- **不存在的 id 一律抛 PlatformError（PRECONDITION_FAILED）**，不许返回空对象冒充"没有"。
- **上限超了抛错**，不许静默截断。
- read_artifact_excerpt 只读 artifacts/ 里的产物本体，**绝不读工作区文件**。
- list_pending_approvals 不含 params 的值。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`sys`、`pathlib`、`flowpkg`、`control.approvals`、`control.commands`、`core.errors`、`core.events`、`runner`、`runner.artifacts`、`runner.binding`、`runner.flow`、`runner.preflight`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 25 |
| `__all__` | — | `['QueryTools']` | 42 |
| `REPO_ROOT` | — | `Path(__file__).resolve().parents[2]` | 48 |
| `DEFAULT_PROFILES_DIR` | — | `REPO_ROOT / 'platform' / 'profiles'` | 51 |
| `FALLBACK_BINDING` | — | `REPO_ROOT / 'examples' / 'platform.toml'` | 54 |
| `TRUST` | — | `'data'` | 57 |
| `SOURCE_EVENTS` | — | `'events'` | 58 |
| `SOURCE_STATE` | — | `'state'` | 59 |
| `SOURCE_ARTIFACTS` | — | `'artifacts'` | 60 |
| `SOURCE_COMMANDS` | — | `'commands'` | 61 |
| `SOURCE_APPROVALS` | — | `'approvals'` | 62 |
| `SOURCE_FLOW` | — | `'flow'` | 63 |
| `DEFAULT_AGENT_EVENTS_LIMIT` | — | `50` | 66 |
| `MAX_AGENT_EVENTS_LIMIT` | — | `200` | 67 |
| `DEFAULT_EXCERPT_LENGTH` | — | `4096` | 68 |
| `MAX_EXCERPT_LENGTH` | — | `16384` | 69 |
| `DEFAULT_LIST_LIMIT` | — | `100` | 70 |
| `MAX_LIST_LIMIT` | — | `500` | 71 |
| `GATE_PASSED` | — | `'mustfix.gate.passed'` | 74 |
| `GATE_BLOCKED` | — | `'mustfix.gate.blocked'` | 75 |
| `COMMAND_EVENT_TYPES` | — | `('command.proposed',) + tuple(EVENT_BY_STATE.values())` | 78 |
| `FAILURE_EVENT_TYPES` | — | `('failure.classified', 'run.rejected', 'preflight.blocked', 'artifact.rejected', 'readonl…` | 81 |
| `_EVENT_CATEGORY` | — | `{'preflight.blocked': 'preflight_blocked', 'artifact.rejected': 'artifact_schema', 'reado…` | 93 |
| `_DEFAULT_REASON` | — | `{'failure.classified': '失败已归类', 'run.rejected': '开工前被拒', 'preflight.blocked': '体检没通过', 'a…` | 102 |
| `NOT_TEXT` | — | `'产物不是文本（不是合法的 UTF-8 字节），不提供文本摘录。'` | 113 |

## 类与继承

<a id="cls-0"></a>
### `QueryTools`

- **定义位置**：`platform/assistant/queries.py:139`（[查看源码](../../../../../platform/assistant/queries.py#L139)）
- **继承自**：`object`
- **所属文件**：[`platform/assistant/queries.py`](queries.py.md)
- **作用**：助手的只读查询工具集。
- **类属性/常量**：`AGENT_FILTER_KEYS` = `('run_id', 'stage_id', 'harness', 'limit')`、`RUN_FILTER_KEYS` = `('run_id', 'state', 'limit')`
- **方法**（40）：`__init__`、`_state`、`_commands`、`_approvals`、`_artifacts`、`_all_events`、`_has_table`、`_select_rows`、`_event_view`、`_agent_view`、`_rebuild_agents`、`_fill_attempt_state`、`_agent_items`、`_agent_event_rows`、`_pack`、`_normalize_filter`、`list_agents`、`get_agent`、`get_agent_events`、`list_runs`、`_runs_rows`、`get_run`、`get_stage`、`_gate_verdict`、`_readonly_summary`、`get_artifact_metadata`、`read_artifact_excerpt`、`list_pending_approvals`、`_pending_approval_ids`、`get_command`、`doctor_flow`、`_preflight_for`、`_binding_path_for`、`explain_error`、`_attempt_row`、`_failure_for_event`、`_failure_for_attempt`、`_explain`、`_reason_for`、`_suggestion`

<details><summary>docstring / 说明原文</summary>

```text
助手的只读查询工具集。

events 是 core.events.EventStore；data_dir 是事件库所在的数据目录；
profiles_dir 是能力档案目录，缺省用 platform/profiles。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/assistant/queries.py:116`（[查看源码](../../../../../platform/assistant/queries.py#L116)）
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


<a id="fn-1"></a>
### `_checked_int`

- **定义**：`def _checked_int(value, default, maximum, name, minimum = 0)`
- **定义位置**：`platform/assistant/queries.py:123`（[查看源码](../../../../../platform/assistant/queries.py#L123)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |
  | `default` | — | — | 位置参数 | 是 | — |
  | `maximum` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `minimum` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 value`
- **作用**：整数参数：缺省用 default，超上限抛错，不静默截断。
- **主要调用**：`isinstance`、`_fail`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
整数参数：缺省用 default，超上限抛错，不静默截断。
```
</details>


<a id="fn-2"></a>
### `QueryTools.__init__`

- **定义**：`def __init__(self, events, data_dir, profiles_dir = None)`
- **定义位置**：`platform/assistant/queries.py:152`（[查看源码](../../../../../platform/assistant/queries.py#L152)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `QueryTools` 实例
- **主要调用**：`Path`


<a id="fn-3"></a>
### `QueryTools._state`

- **定义**：`def _state(self)`
- **定义位置**：`platform/assistant/queries.py:164`（[查看源码](../../../../../platform/assistant/queries.py#L164)）
- **种类与所属**：属性，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 self._state_store`
- **作用**：内部辅助 state（主要调用 `StateStore`；返回 属性 self._state_store）
- **主要调用**：`StateStore`


<a id="fn-4"></a>
### `QueryTools._commands`

- **定义**：`def _commands(self)`
- **定义位置**：`platform/assistant/queries.py:170`（[查看源码](../../../../../platform/assistant/queries.py#L170)）
- **种类与所属**：属性，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 self._command_store`
- **作用**：内部辅助 commands（主要调用 `CommandStore`；返回 属性 self._command_store）
- **主要调用**：`CommandStore`


<a id="fn-5"></a>
### `QueryTools._approvals`

- **定义**：`def _approvals(self)`
- **定义位置**：`platform/assistant/queries.py:176`（[查看源码](../../../../../platform/assistant/queries.py#L176)）
- **种类与所属**：属性，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 self._approval_store`
- **作用**：内部辅助 approvals（主要调用 `ApprovalStore`；返回 属性 self._approval_store）
- **主要调用**：`ApprovalStore`


<a id="fn-6"></a>
### `QueryTools._artifacts`

- **定义**：`def _artifacts(self)`
- **定义位置**：`platform/assistant/queries.py:182`（[查看源码](../../../../../platform/assistant/queries.py#L182)）
- **种类与所属**：属性，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 self._artifact_store`
- **作用**：内部辅助 artifacts（主要调用 `ArtifactStore`；返回 属性 self._artifact_store）
- **主要调用**：`ArtifactStore`


<a id="fn-7"></a>
### `QueryTools._all_events`

- **定义**：`def _all_events(self)`
- **定义位置**：`platform/assistant/queries.py:189`（[查看源码](../../../../../platform/assistant/queries.py#L189)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | read()`
- **作用**：按 seq 升序读全部事件（只读）。
- **主要调用**：`last_seq`、`read`

<details><summary>docstring / 说明原文</summary>

```text
按 seq 升序读全部事件（只读）。
```
</details>


<a id="fn-8"></a>
### `QueryTools._has_table`

- **定义**：`def _has_table(self, name)`
- **定义位置**：`platform/assistant/queries.py:196`（[查看源码](../../../../../platform/assistant/queries.py#L196)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：表在不在（只读查 sqlite_master）。
- **主要调用**：`transaction`、`execute`

<details><summary>docstring / 说明原文</summary>

```text
表在不在（只读查 sqlite_master）。
```
</details>


<a id="fn-9"></a>
### `QueryTools._select_rows`

- **定义**：`def _select_rows(self, sql, params = ())`
- **定义位置**：`platform/assistant/queries.py:205`（[查看源码](../../../../../platform/assistant/queries.py#L205)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `sql` | — | — | 位置参数 | 是 | — |
  | `params` | — | `()` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：跑一条只读 SELECT，返回 list[dict]。
- **主要调用**：`transaction`、`execute`、`keys`

<details><summary>docstring / 说明原文</summary>

```text
跑一条只读 SELECT，返回 list[dict]。
```
</details>


<a id="fn-10"></a>
### `QueryTools._event_view`

- **定义**：`def _event_view(event)`
- **定义位置**：`platform/assistant/queries.py:212`（[查看源码](../../../../../platform/assistant/queries.py#L212)）
- **种类与所属**：静态方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `event` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：事件对外的形状。

<details><summary>docstring / 说明原文</summary>

```text
事件对外的形状。
```
</details>


<a id="fn-11"></a>
### `QueryTools._agent_view`

- **定义**：`def _agent_view(item)`
- **定义位置**：`platform/assistant/queries.py:226`（[查看源码](../../../../../platform/assistant/queries.py#L226)）
- **种类与所属**：静态方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：agent 对外的形状（字段与任务书一致，不多不少）。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
agent 对外的形状（字段与任务书一致，不多不少）。
```
</details>


<a id="fn-12"></a>
### `QueryTools._rebuild_agents`

- **定义**：`def _rebuild_agents(self)`
- **定义位置**：`platform/assistant/queries.py:239`（[查看源码](../../../../../platform/assistant/queries.py#L239)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 result`
- **作用**：从事件里重建 agent 列表。
- **主要调用**：`_all_events`、`get`、`append`、`_fill_attempt_state`

<details><summary>docstring / 说明原文</summary>

```text
从事件里重建 agent 列表。

attempt.state.changed 给 agent_id／attempt_id／stage_id 与状态；
stage.dispatched 给 node_id／role／mode／harness／provider／model。
两种事件的先后不固定（派发在第一次状态变化之前），所以两路都收。
```
</details>


<a id="fn-13"></a>
### `QueryTools._fill_attempt_state`

- **定义**：`def _fill_attempt_state(self, agents)`
- **定义位置**：`platform/assistant/queries.py:287`（[查看源码](../../../../../platform/assistant/queries.py#L287)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `agents` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：事件里没给状态时，用 attempts 投影表补（只读）。
- **主要调用**：`get`、`_has_table`、`_select_rows`

<details><summary>docstring / 说明原文</summary>

```text
事件里没给状态时，用 attempts 投影表补（只读）。
```
</details>


<a id="fn-14"></a>
### `QueryTools._agent_items`

- **定义**：`def _agent_items(self, agent_id)`
- **定义位置**：`platform/assistant/queries.py:300`（[查看源码](../../../../../platform/assistant/queries.py#L300)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `agent_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 items`
- **作用**：某个 agent 的全部 attempt 记录（按事件顺序）。
- **主要调用**：`_rebuild_agents`、`get`、`_fail`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
某个 agent 的全部 attempt 记录（按事件顺序）。
```
</details>


<a id="fn-15"></a>
### `QueryTools._agent_event_rows`

- **定义**：`def _agent_event_rows(self, items, after = 0, types = None)`
- **定义位置**：`platform/assistant/queries.py:307`（[查看源码](../../../../../platform/assistant/queries.py#L307)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `items` | — | — | 位置参数 | 是 | — |
  | `after` | — | `0` | 位置参数 | 否 | — |
  | `types` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 rows`
- **作用**：属于某个 agent 的事件（agent_id 或 attempt_id 命中）。
- **主要调用**：`_all_events`、`any`、`get`、`append`

<details><summary>docstring / 说明原文</summary>

```text
属于某个 agent 的事件（agent_id 或 attempt_id 命中）。
```
</details>


<a id="fn-16"></a>
### `QueryTools._pack`

- **定义**：`def _pack(self, payload, source)`
- **定义位置**：`platform/assistant/queries.py:328`（[查看源码](../../../../../platform/assistant/queries.py#L328)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `source` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `redact()`
- **作用**：统一打包：加 trust 与 source，整个返回值过脱敏。
- **主要调用**：`dict`、`redact`

<details><summary>docstring / 说明原文</summary>

```text
统一打包：加 trust 与 source，整个返回值过脱敏。
```
</details>


<a id="fn-17"></a>
### `QueryTools._normalize_filter`

- **定义**：`def _normalize_filter(value, allowed, name)`
- **定义位置**：`platform/assistant/queries.py:336`（[查看源码](../../../../../platform/assistant/queries.py#L336)）
- **种类与所属**：静态方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |
  | `allowed` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：filter 只认白名单里的键，不认识的键抛错。
- **主要调用**：`isinstance`、`_fail`、`sorted`、`join`、`list`、`dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
filter 只认白名单里的键，不认识的键抛错。
```
</details>


<a id="fn-18"></a>
### `QueryTools.list_agents`

- **定义**：`def list_agents(self, filter = None)`
- **定义位置**：`platform/assistant/queries.py:354`（[查看源码](../../../../../platform/assistant/queries.py#L354)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `filter` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：列出平台上的 Agent（从事件里重建）。
- **主要调用**：`_normalize_filter`、`_checked_int`、`get`、`_rebuild_agents`、`append`、`_agent_view`、`len`、`_pack`

<details><summary>docstring / 说明原文</summary>

```text
列出平台上的 Agent（从事件里重建）。

filter 可按 run_id／stage_id／harness 过滤，可带 limit（缺省 100，上限 500）。
```
</details>


<a id="fn-19"></a>
### `QueryTools.get_agent`

- **定义**：`def get_agent(self, agent_id)`
- **定义位置**：`platform/assistant/queries.py:376`（[查看源码](../../../../../platform/assistant/queries.py#L376)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `agent_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：一个 Agent 的当前状态与最近的事件。
- **主要调用**：`_agent_items`、`_agent_event_rows`、`_event_view`、`_pack`、`_agent_view`

<details><summary>docstring / 说明原文</summary>

```text
一个 Agent 的当前状态与最近的事件。
```
</details>


<a id="fn-20"></a>
### `QueryTools.get_agent_events`

- **定义**：`def get_agent_events(self, agent_id, after = 0, limit = 50, types = None)`
- **定义位置**：`platform/assistant/queries.py:387`（[查看源码](../../../../../platform/assistant/queries.py#L387)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `agent_id` | — | — | 位置参数 | 是 | — |
  | `after` | — | `0` | 位置参数 | 否 | — |
  | `limit` | — | `50` | 位置参数 | 否 | — |
  | `types` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：按 seq 游标翻页读某个 Agent 的事件。
- **主要调用**：`_checked_int`、`isinstance`、`_fail`、`set`、`str`、`_agent_items`、`_agent_event_rows`、`_pack`、`_event_view`、`len`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
按 seq 游标翻页读某个 Agent 的事件。

after 是 seq 游标（取 seq > after 的）；next_after 是这一页最后一条的 seq。
types 给了就按事件类型过滤。
```
</details>


<a id="fn-21"></a>
### `QueryTools.list_runs`

- **定义**：`def list_runs(self, filter = None)`
- **定义位置**：`platform/assistant/queries.py:417`（[查看源码](../../../../../platform/assistant/queries.py#L417)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `filter` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：列出 Run。filter 可按 run_id／state 过滤，可带 limit（缺省 100，上限 500）。
- **主要调用**：`_normalize_filter`、`_checked_int`、`get`、`_runs_rows`、`append`、`len`、`_pack`

<details><summary>docstring / 说明原文</summary>

```text
列出 Run。filter 可按 run_id／state 过滤，可带 limit（缺省 100，上限 500）。
```
</details>


<a id="fn-22"></a>
### `QueryTools._runs_rows`

- **定义**：`def _runs_rows(self)`
- **定义位置**：`platform/assistant/queries.py:434`（[查看源码](../../../../../platform/assistant/queries.py#L434)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_select_rows() | list/生成器`
- **作用**：Run 列表：优先读 runs 投影表，表还没有就从事件里重建。
- **主要调用**：`_has_table`、`_select_rows`、`_all_events`、`setdefault`、`get`、`sorted`

<details><summary>docstring / 说明原文</summary>

```text
Run 列表：优先读 runs 投影表，表还没有就从事件里重建。
```
</details>


<a id="fn-23"></a>
### `QueryTools.get_run`

- **定义**：`def get_run(self, run_id)`
- **定义位置**：`platform/assistant/queries.py:455`（[查看源码](../../../../../platform/assistant/queries.py#L455)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：一个 Run 的投影、它的阶段与这些阶段的产物。
- **主要调用**：`_has_table`、`_fail`、`get_run`、`list_stages`、`list_stage`、`append`、`to_dict`、`_pack`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
一个 Run 的投影、它的阶段与这些阶段的产物。
```
</details>


<a id="fn-24"></a>
### `QueryTools.get_stage`

- **定义**：`def get_stage(self, stage_id)`
- **定义位置**：`platform/assistant/queries.py:471`（[查看源码](../../../../../platform/assistant/queries.py#L471)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：一个 Stage 的投影、它的尝试、产物、门禁结论与只读结论。
- **主要调用**：`_has_table`、`_fail`、`get_stage`、`list_attempts`、`to_dict`、`list_stage`、`_gate_verdict`、`_readonly_summary`、`_pack`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
一个 Stage 的投影、它的尝试、产物、门禁结论与只读结论。
```
</details>


<a id="fn-25"></a>
### `QueryTools._gate_verdict`

- **定义**：`def _gate_verdict(self, stage_id)`
- **定义位置**：`platform/assistant/queries.py:491`（[查看源码](../../../../../platform/assistant/queries.py#L491)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 verdict`
- **作用**：门禁结论：最后一条 mustfix.gate.passed → passed；blocked → blocked；都没有 → none。
- **主要调用**：`_all_events`

<details><summary>docstring / 说明原文</summary>

```text
门禁结论：最后一条 mustfix.gate.passed → passed；blocked → blocked；都没有 → none。
```
</details>


<a id="fn-26"></a>
### `QueryTools._readonly_summary`

- **定义**：`def _readonly_summary(self, stage_id)`
- **定义位置**：`platform/assistant/queries.py:506`（[查看源码](../../../../../platform/assistant/queries.py#L506)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：只读结论：快照次数、比对次数、模式锁结论与违规条数。
- **主要调用**：`_all_events`、`get`

<details><summary>docstring / 说明原文</summary>

```text
只读结论：快照次数、比对次数、模式锁结论与违规条数。
```
</details>


<a id="fn-27"></a>
### `QueryTools.get_artifact_metadata`

- **定义**：`def get_artifact_metadata(self, artifact_id)`
- **定义位置**：`platform/assistant/queries.py:536`（[查看源码](../../../../../platform/assistant/queries.py#L536)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：一个产物的元数据（不含正文）。
- **主要调用**：`get`、`_pack`、`to_dict`

<details><summary>docstring / 说明原文</summary>

```text
一个产物的元数据（不含正文）。
```
</details>


<a id="fn-28"></a>
### `QueryTools.read_artifact_excerpt`

- **定义**：`def read_artifact_excerpt(self, artifact_id, start = 0, length = 4096)`
- **定义位置**：`platform/assistant/queries.py:541`（[查看源码](../../../../../platform/assistant/queries.py#L541)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |
  | `start` | — | `0` | 位置参数 | 否 | — |
  | `length` | — | `4096` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：读产物本体的一段。
- **主要调用**：`_checked_int`、`get`、`read`、`len`、`_fail`、`decode`、`_pack`、`bool`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
读产物本体的一段。

只读 artifacts/ 里的产物本体，**不读工作区文件**。
start 与 length 都是字节口径；length 缺省 4096，上限 16384。
```
</details>


<a id="fn-29"></a>
### `QueryTools.list_pending_approvals`

- **定义**：`def list_pending_approvals(self)`
- **定义位置**：`platform/assistant/queries.py:583`（[查看源码](../../../../../platform/assistant/queries.py#L583)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：待人工批准的审批。
- **主要调用**：`_pending_approval_ids`、`get`、`append`、`_pack`、`len`

<details><summary>docstring / 说明原文</summary>

```text
待人工批准的审批。

每个元素只有 approval_id／command_id／type／risk／target／expires_at，
**不含 params 的值**。
```
</details>


<a id="fn-30"></a>
### `QueryTools._pending_approval_ids`

- **定义**：`def _pending_approval_ids(self)`
- **定义位置**：`platform/assistant/queries.py:607`（[查看源码](../../../../../platform/assistant/queries.py#L607)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | list/生成器`
- **作用**：pending 审批的 id 列表（只读）。
- **主要调用**：`_has_table`、`_select_rows`

<details><summary>docstring / 说明原文</summary>

```text
pending 审批的 id 列表（只读）。
```
</details>


<a id="fn-31"></a>
### `QueryTools.get_command`

- **定义**：`def get_command(self, command_id)`
- **定义位置**：`platform/assistant/queries.py:617`（[查看源码](../../../../../platform/assistant/queries.py#L617)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：一条命令的记录与它的状态历史。
- **主要调用**：`_has_table`、`_fail`、`get`、`_all_events`、`append`、`sort`、`_pack`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
一条命令的记录与它的状态历史。
```
</details>


<a id="fn-32"></a>
### `QueryTools.doctor_flow`

- **定义**：`def doctor_flow(self, flow_ref)`
- **定义位置**：`platform/assistant/queries.py:642`（[查看源码](../../../../../platform/assistant/queries.py#L642)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `flow_ref` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：给一个工作流包做体检：十项校验 + 能力体检。
- **主要调用**：`isinstance`、`strip`、`_fail`、`Path`、`is_dir`、`str`、`validate`、`join`、`_preflight_for`、`bool`、`get`、`_pack`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
给一个工作流包做体检：十项校验 + 能力体检。

**不建 run、不落事件**：只是体检。
```
</details>


<a id="fn-33"></a>
### `QueryTools._preflight_for`

- **定义**：`def _preflight_for(self, pkg)`
- **定义位置**：`platform/assistant/queries.py:687`（[查看源码](../../../../../platform/assistant/queries.py#L687)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict | report_payload()`
- **作用**：能力体检。拦下了就把结论原样带回，不抛给调用方。
- **主要调用**：`_binding_path_for`、`load_flow`、`str`、`load_binding`、`run_preflight`、`isinstance`、`list`、`get`、`report_payload`

<details><summary>docstring / 说明原文</summary>

```text
能力体检。拦下了就把结论原样带回，不抛给调用方。
```
</details>


<a id="fn-34"></a>
### `QueryTools._binding_path_for`

- **定义**：`def _binding_path_for(self, pkg)`
- **定义位置**：`platform/assistant/queries.py:706`（[查看源码](../../../../../platform/assistant/queries.py#L706)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 candidate`
- **作用**：绑定文件：flow_ref 同级的 platform.toml；没有就用 examples/platform.toml。
- **主要调用**：`is_file`、`_fail`、`join`、`str`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
绑定文件：flow_ref 同级的 platform.toml；没有就用 examples/platform.toml。
```
</details>


<a id="fn-35"></a>
### `QueryTools.explain_error`

- **定义**：`def explain_error(self, event_or_attempt_id)`
- **定义位置**：`platform/assistant/queries.py:722`（[查看源码](../../../../../platform/assistant/queries.py#L722)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event_or_attempt_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_pack()`
- **作用**：解释一个失败：给分类、动作、可否重试、终态与下一步建议。
- **主要调用**：`isinstance`、`strip`、`_fail`、`_all_events`、`_failure_for_event`、`_attempt_row`、`_failure_for_attempt`、`_pack`、`_explain`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
解释一个失败：给分类、动作、可否重试、终态与下一步建议。

给的是**建议**，不替人决定。
```
</details>


<a id="fn-36"></a>
### `QueryTools._attempt_row`

- **定义**：`def _attempt_row(self, attempt_id)`
- **定义位置**：`platform/assistant/queries.py:747`（[查看源码](../../../../../platform/assistant/queries.py#L747)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 表达式|None`
- **作用**：attempt 投影行；没有这张表或没有这一行就返回 None。
- **主要调用**：`_has_table`、`_select_rows`

<details><summary>docstring / 说明原文</summary>

```text
attempt 投影行；没有这张表或没有这一行就返回 None。
```
</details>


<a id="fn-37"></a>
### `QueryTools._failure_for_event`

- **定义**：`def _failure_for_event(self, event, events)`
- **定义位置**：`platform/assistant/queries.py:756`（[查看源码](../../../../../platform/assistant/queries.py#L756)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 event | 变量 candidate`
- **作用**：给定一个事件，找出对应的失败事件。
- **主要调用**：`reversed`、`_fail`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
给定一个事件，找出对应的失败事件。
```
</details>


<a id="fn-38"></a>
### `QueryTools._failure_for_attempt`

- **定义**：`def _failure_for_attempt(self, attempt, events)`
- **定义位置**：`platform/assistant/queries.py:777`（[查看源码](../../../../../platform/assistant/queries.py#L777)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempt` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 candidate | None`
- **作用**：给定一个 attempt，找出它最后一条失败事件。
- **主要调用**：`get`、`reversed`

<details><summary>docstring / 说明原文</summary>

```text
给定一个 attempt，找出它最后一条失败事件。
```
</details>


<a id="fn-39"></a>
### `QueryTools._explain`

- **定义**：`def _explain(self, failure, ident, kind)`
- **定义位置**：`platform/assistant/queries.py:794`（[查看源码](../../../../../platform/assistant/queries.py#L794)）
- **种类与所属**：方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `failure` | — | — | 位置参数 | 是 | — |
  | `ident` | — | — | 位置参数 | 是 | — |
  | `kind` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：把一条失败事件翻译成失败矩阵里的分类与建议。
- **主要调用**：`get`、`isinstance`、`strip`、`classify`、`dict`、`_reason_for`、`bool`、`_suggestion`

<details><summary>docstring / 说明原文</summary>

```text
把一条失败事件翻译成失败矩阵里的分类与建议。
```
</details>


<a id="fn-40"></a>
### `QueryTools._reason_for`

- **定义**：`def _reason_for(failure)`
- **定义位置**：`platform/assistant/queries.py:825`（[查看源码](../../../../../platform/assistant/queries.py#L825)）
- **种类与所属**：静态方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `failure` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 value | 变量 message | get()`
- **作用**：失败原因：优先取 payload 里的 reason／message／error。
- **主要调用**：`get`、`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
失败原因：优先取 payload 里的 reason／message／error。
```
</details>


<a id="fn-41"></a>
### `QueryTools._suggestion`

- **定义**：`def _suggestion(row)`
- **定义位置**：`platform/assistant/queries.py:845`（[查看源码](../../../../../platform/assistant/queries.py#L845)）
- **种类与所属**：静态方法，属于类 `QueryTools`（[QueryTools](queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 next_action | 表达式`
- **作用**：下一步可以做什么——只是建议，不替人决定。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
下一步可以做什么——只是建议，不替人决定。
```
</details>
