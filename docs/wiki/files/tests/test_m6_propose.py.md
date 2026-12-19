# `tests/test_m6_propose.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m6_propose.py) · 行数 946 · 类 13 · 函数/方法 53

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m6_propose.py`
- **语言/类型**：python
- **行数**：946
- **模块用途**：助手的提议通道与助手身份的验收测试（M6 契约第 4 节 / T2 任务书）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
助手的提议通道与助手身份的验收测试（M6 契约第 4 节 / T2 任务书）。

运行：python3 tests/test_m6_propose.py

覆盖任务书验收栏要求的全部条目：
- L1（run.validate）→ next_step="auto_executed"，命令 executed，requester 是助手；
- L2（run.start）→ next_step="awaiting_human_approval"，命令停在 proposed，
  没有审批行被置 granted，没有执行；
- 白名单外的类型 → refused，**有** rejected 记录与 command.proposed／
  command.denied 两条事件；
- [assistant] 缺失或 enabled=false → assistant_disabled，不建命令；
- 助手身份 approve／reject → 被拒（actor_not_human）并落 command.denied；
- 助手提议后人类批准 → 命令可以执行（"助手提议、人类批准"这条链是通的）；
- expected_revision 由调用方给；给错时照 M5 既有口径（conflict）；
- 返回结构与 trust、requester 身份；
- 没有新增命令类型与事件类型；
- 人类／CLI 的 propose 行为没有被助手路径改掉（回归）。

所有产物都落在临时目录，不往工作区里写运行产物。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`time`、`unittest`、`assistant.propose`、`control.commands`、`control.revision`、`control.service`、`core.errors`、`core.events`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 33 |
| `PROFILES_DIR` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 54 |
| `EXAMPLE_PKG` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-then-review')` | 57 |
| `HUMAN` | — | `{'type': 'human', 'id': 'alice'}` | 59 |
| `CLI` | — | `{'type': 'cli', 'id': 'xu'}` | 60 |
| `ASSISTANT_NAME` | — | `'platform-helper'` | 63 |
| `ASSISTANT_ACTOR` | — | `{'type': 'assistant', 'id': 'assistant:' + ASSISTANT_NAME}` | 64 |
| `REVISION` | — | `'sha256:' + 'b' * 64` | 67 |
| `WRONG_REVISION` | — | `'sha256:' + 'c' * 64` | 68 |
| `BINDING_TEXT` | — | `'schema = 1\\n\\n[bind.writer]\\nharness = "kimi"\\n\\n[bind.reviewer]\\nharness = "kimi"\\n'` | 70 |
| `M5_EVENT_TYPES` | — | `frozenset({'command.proposed', 'command.approved', 'command.denied', 'command.executing',…` | 81 |
| `M6_EVENT_TYPES` | — | `frozenset({'assistant.session.started', 'assistant.session.ended', 'assistant.tool.called…` | 100 |
| `CLOSED_EVENT_TYPES` | — | `M5_EVENT_TYPES \| M6_EVENT_TYPES` | 114 |
| `NEXT_STEPS` | — | `frozenset({'auto_executed', 'awaiting_human_approval', 'refused'})` | 117 |
| `ASSISTANT_VIEW_KEYS` | — | `frozenset({'command_id', 'action_hash', 'risk', 'state', 'next_step', 'reason', 'explanat…` | 120 |

## 类与继承

<a id="cls-0"></a>
### `Fixture`

- **定义位置**：`tests/test_m6_propose.py:140`（[查看源码](../../../../tests/test_m6_propose.py#L140)）
- **继承自**：`object`
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：一套控制面夹具：事件中心、控制面、工作流包、绑定、项目目录。
- **方法**（10）：`__init__`、`workflow_revision`、`validate_params`、`start_params`、`events_of`、`event_types`、`command_rows`、`approval_rows`、`run_rows`、`close`

<details><summary>docstring / 说明原文</summary>

```text
一套控制面夹具：事件中心、控制面、工作流包、绑定、项目目录。
```
</details>


<a id="cls-1"></a>
### `BaseCase`

- **定义位置**：`tests/test_m6_propose.py:231`（[查看源码](../../../../tests/test_m6_propose.py#L231)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：共用的夹具与参数。
- **方法**（6）：`setUp`、`tearDown`、`workflow_revision`、`validate_params`、`start_params`、`assistant_propose`

<details><summary>docstring / 说明原文</summary>

```text
共用的夹具与参数。
```
</details>


<a id="cls-2"></a>
### `L1AutoExecuteCase`

- **定义位置**：`tests/test_m6_propose.py:270`（[查看源码](../../../../tests/test_m6_propose.py#L270)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：助手提议 L1 → auto_executed，命令真的执行了。
- **方法**（1）：`test_l1_run_validate_is_auto_executed`

<details><summary>docstring / 说明原文</summary>

```text
助手提议 L1 → auto_executed，命令真的执行了。
```
</details>


<a id="cls-3"></a>
### `L2AwaitingApprovalCase`

- **定义位置**：`tests/test_m6_propose.py:316`（[查看源码](../../../../tests/test_m6_propose.py#L316)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：助手提议 L2 → awaiting_human_approval，助手不批准也不执行。
- **方法**（1）：`test_l2_run_start_stops_at_proposed`

<details><summary>docstring / 说明原文</summary>

```text
助手提议 L2 → awaiting_human_approval，助手不批准也不执行。
```
</details>


<a id="cls-4"></a>
### `NotAllowedCase`

- **定义位置**：`tests/test_m6_propose.py:355`（[查看源码](../../../../tests/test_m6_propose.py#L355)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：白名单外的类型：建 rejected 记录并落两条事件。
- **方法**（3）：`test_stage_retry_is_refused_with_records`、`test_l3_type_outside_allow_list_is_refused_with_records`、`test_allow_list_is_read_from_config`

<details><summary>docstring / 说明原文</summary>

```text
白名单外的类型：建 rejected 记录并落两条事件。
```
</details>


<a id="cls-5"></a>
### `AssistantDisabledCase`

- **定义位置**：`tests/test_m6_propose.py:431`（[查看源码](../../../../tests/test_m6_propose.py#L431)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：[assistant] 缺失或 enabled=false：不建命令。
- **方法**（7）：`setUp`、`tearDown`、`_assert_disabled`、`test_missing_assistant_section_creates_no_command`、`test_disabled_assistant_creates_no_command`、`test_platform_toml_without_assistant_section_is_disabled`、`test_platform_toml_with_assistant_section_is_enabled`

<details><summary>docstring / 说明原文</summary>

```text
[assistant] 缺失或 enabled=false：不建命令。
```
</details>


<a id="cls-6"></a>
### `AssistantCannotApproveCase`

- **定义位置**：`tests/test_m6_propose.py:496`（[查看源码](../../../../tests/test_m6_propose.py#L496)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：助手身份 approve／reject 一律被拒，并落 command.denied。
- **方法**（3）：`_pending_approval`、`test_assistant_approve_is_refused`、`test_assistant_reject_is_refused`

<details><summary>docstring / 说明原文</summary>

```text
助手身份 approve／reject 一律被拒，并落 command.denied。
```
</details>


<a id="cls-7"></a>
### `HumanApprovesAssistantCommandCase`

- **定义位置**：`tests/test_m6_propose.py:543`（[查看源码](../../../../tests/test_m6_propose.py#L543)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：助手提议、人类批准 → 命令可以执行。
- **方法**（1）：`test_human_can_approve_assistant_proposal`

<details><summary>docstring / 说明原文</summary>

```text
助手提议、人类批准 → 命令可以执行。
```
</details>


<a id="cls-8"></a>
### `ExpectedRevisionCase`

- **定义位置**：`tests/test_m6_propose.py:585`（[查看源码](../../../../tests/test_m6_propose.py#L585)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：助手不许自己算 revision；给错时照 M5 既有口径。
- **方法**（4）：`test_stored_revision_is_exactly_what_caller_gave`、`test_wrong_revision_conflicts_for_l1`、`test_wrong_revision_conflicts_when_executed_for_l2`、`test_missing_revision_is_refused_without_command`

<details><summary>docstring / 说明原文</summary>

```text
助手不许自己算 revision；给错时照 M5 既有口径。
```
</details>


<a id="cls-9"></a>
### `AssistantViewCase`

- **定义位置**：`tests/test_m6_propose.py:636`（[查看源码](../../../../tests/test_m6_propose.py#L636)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：返回给助手的结构与助手身份。
- **方法**（3）：`test_view_has_all_keys_for_every_next_step`、`test_requester_is_assistant`、`test_assistant_name_follows_config`

<details><summary>docstring / 说明原文</summary>

```text
返回给助手的结构与助手身份。
```
</details>


<a id="cls-10"></a>
### `NoNewTypesCase`

- **定义位置**：`tests/test_m6_propose.py:693`（[查看源码](../../../../tests/test_m6_propose.py#L693)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：事件类型与命令类型都不许越出封闭清单。
- **方法**（2）：`test_event_types_are_in_the_closed_list`、`test_command_types_are_registered`

<details><summary>docstring / 说明原文</summary>

```text
事件类型与命令类型都不许越出封闭清单。
```
</details>


<a id="cls-11"></a>
### `HumanCliRegressionCase`

- **定义位置**：`tests/test_m6_propose.py:732`（[查看源码](../../../../tests/test_m6_propose.py#L732)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：助手路径不许改掉人类与 CLI 的行为。
- **方法**（3）：`test_cli_l2_still_proposes_with_pending_approval`、`test_cli_l1_still_auto_executes`、`test_cli_refused_type_keeps_its_own_reason`

<details><summary>docstring / 说明原文</summary>

```text
助手路径不许改掉人类与 CLI 的行为。
```
</details>


<a id="cls-12"></a>
### `McpRegistrationCase`

- **定义位置**：`tests/test_m6_propose.py:792`（[查看源码](../../../../tests/test_m6_propose.py#L792)）
- **继承自**：`BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_propose.py`](test_m6_propose.py.md)
- **作用**：propose_platform_command 在 MCP 服务器里的注册与派发。
- **方法**（7）：`setUp`、`tearDown`、`_args`、`test_write_tool_is_listed_when_assistant_enabled`、`test_write_tool_call_goes_through_the_assistant_path`、`test_server_registers_the_write_tool_over_stdio`、`test_without_assistant_the_write_tool_is_not_listed`

<details><summary>docstring / 说明原文</summary>

```text
propose_platform_command 在 MCP 服务器里的注册与派发。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `write_text`

- **定义**：`def write_text(path, text)`
- **定义位置**：`tests/test_m6_propose.py:134`（[查看源码](../../../../tests/test_m6_propose.py#L134)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：写入 text（主要调用 `open`、`write`；返回 变量 path）
- **主要调用**：`open`、`write`


<a id="fn-1"></a>
### `Fixture.__init__`

- **定义**：`def __init__(self, tmp, *, assistant = True, enabled = True, allow = None, name = ASSISTANT_NAME)`
- **定义位置**：`tests/test_m6_propose.py:143`（[查看源码](../../../../tests/test_m6_propose.py#L143)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tmp` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `assistant` | — | `True` | 仅关键字参数 | 否 | — |
  | `enabled` | — | `True` | 仅关键字参数 | 否 | — |
  | `allow` | — | `None` | 仅关键字参数 | 否 | — |
  | `name` | — | `ASSISTANT_NAME` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Fixture` 实例
- **主要调用**：`join`、`EventStore`、`CommandStore`、`RevisionReader`、`list`、`ControlPlane`、`copytree`、`write_text`、`makedirs`


<a id="fn-2"></a>
### `Fixture.workflow_revision`

- **定义**：`def workflow_revision(self)`
- **定义位置**：`tests/test_m6_propose.py:174`（[查看源码](../../../../tests/test_m6_propose.py#L174)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `workflow_revision()`
- **作用**：方法 workflow revision（主要调用 `workflow_revision`；返回 workflow_revision()）
- **主要调用**：`workflow_revision`


<a id="fn-3"></a>
### `Fixture.validate_params`

- **定义**：`def validate_params(self)`
- **定义位置**：`tests/test_m6_propose.py:177`（[查看源码](../../../../tests/test_m6_propose.py#L177)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：校验 params（返回 dict）


<a id="fn-4"></a>
### `Fixture.start_params`

- **定义**：`def start_params(self)`
- **定义位置**：`tests/test_m6_propose.py:185`（[查看源码](../../../../tests/test_m6_propose.py#L185)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：启动 params（返回 dict）


<a id="fn-5"></a>
### `Fixture.events_of`

- **定义**：`def events_of(self, type_name)`
- **定义位置**：`tests/test_m6_propose.py:197`（[查看源码](../../../../tests/test_m6_propose.py#L197)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type_name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 events of（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-6"></a>
### `Fixture.event_types`

- **定义**：`def event_types(self)`
- **定义位置**：`tests/test_m6_propose.py:200`（[查看源码](../../../../tests/test_m6_propose.py#L200)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 event types（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-7"></a>
### `Fixture.command_rows`

- **定义**：`def command_rows(self)`
- **定义位置**：`tests/test_m6_propose.py:203`（[查看源码](../../../../tests/test_m6_propose.py#L203)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 command rows（主要调用 `execute`、`dict`；返回 list/生成器）
- **主要调用**：`execute`、`dict`


<a id="fn-8"></a>
### `Fixture.approval_rows`

- **定义**：`def approval_rows(self)`
- **定义位置**：`tests/test_m6_propose.py:209`（[查看源码](../../../../tests/test_m6_propose.py#L209)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 approval rows（主要调用 `execute`、`dict`；返回 list/生成器）
- **主要调用**：`execute`、`dict`


<a id="fn-9"></a>
### `Fixture.run_rows`

- **定义**：`def run_rows(self)`
- **定义位置**：`tests/test_m6_propose.py:215`（[查看源码](../../../../tests/test_m6_propose.py#L215)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | list/生成器`
- **作用**：运行 rows（主要调用 `execute`、`dict`；返回 list/list/生成器）
- **主要调用**：`execute`、`dict`


<a id="fn-10"></a>
### `Fixture.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/test_m6_propose.py:223`（[查看源码](../../../../tests/test_m6_propose.py#L223)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_propose.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-11"></a>
### `BaseCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_propose.py:234`（[查看源码](../../../../tests/test_m6_propose.py#L234)）
- **种类与所属**：方法，属于类 `BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-12"></a>
### `BaseCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_propose.py:238`（[查看源码](../../../../tests/test_m6_propose.py#L238)）
- **种类与所属**：方法，属于类 `BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-13"></a>
### `BaseCase.workflow_revision`

- **定义**：`def workflow_revision(self)`
- **定义位置**：`tests/test_m6_propose.py:243`（[查看源码](../../../../tests/test_m6_propose.py#L243)）
- **种类与所属**：方法，属于类 `BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `workflow_revision()`
- **作用**：方法 workflow revision（主要调用 `workflow_revision`；返回 workflow_revision()）
- **主要调用**：`workflow_revision`


<a id="fn-14"></a>
### `BaseCase.validate_params`

- **定义**：`def validate_params(self)`
- **定义位置**：`tests/test_m6_propose.py:246`（[查看源码](../../../../tests/test_m6_propose.py#L246)）
- **种类与所属**：方法，属于类 `BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `validate_params()`
- **作用**：校验 params（主要调用 `validate_params`；返回 validate_params()）
- **主要调用**：`validate_params`


<a id="fn-15"></a>
### `BaseCase.start_params`

- **定义**：`def start_params(self)`
- **定义位置**：`tests/test_m6_propose.py:249`（[查看源码](../../../../tests/test_m6_propose.py#L249)）
- **种类与所属**：方法，属于类 `BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `start_params()`
- **作用**：启动 params（主要调用 `start_params`；返回 start_params()）
- **主要调用**：`start_params`


<a id="fn-16"></a>
### `BaseCase.assistant_propose`

- **定义**：`def assistant_propose(self, **kwargs)`
- **定义位置**：`tests/test_m6_propose.py:254`（[查看源码](../../../../tests/test_m6_propose.py#L254)）
- **种类与所属**：方法，属于类 `BaseCase`（[BaseCase](test_m6_propose.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `propose_platform_command()`
- **作用**：方法 assistant propose（主要调用 `validate_params`、`workflow_revision`、`update`、`propose_platform_command`；返回 propose_platform_command()）
- **主要调用**：`validate_params`、`workflow_revision`、`update`、`propose_platform_command`


<a id="fn-17"></a>
### `L1AutoExecuteCase.test_l1_run_validate_is_auto_executed`

- **定义**：`def test_l1_run_validate_is_auto_executed(self)`
- **定义位置**：`tests/test_m6_propose.py:273`（[查看源码](../../../../tests/test_m6_propose.py#L273)）
- **种类与所属**：方法，属于类 `L1AutoExecuteCase`（[L1AutoExecuteCase](test_m6_propose.py.md#cls-2)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：l1 run validate is auto executed；调用 assistant_propose、assertEqual、assertIsNone
- **主要调用**：`assistant_propose`、`assertEqual`、`assertIsNone`、`assertTrue`、`startswith`、`get`、`assertIsNotNone`、`event_types`、`assertIn`、`events_of`、`approval_rows`、`assertNotIn`


<a id="fn-18"></a>
### `L2AwaitingApprovalCase.test_l2_run_start_stops_at_proposed`

- **定义**：`def test_l2_run_start_stops_at_proposed(self)`
- **定义位置**：`tests/test_m6_propose.py:319`（[查看源码](../../../../tests/test_m6_propose.py#L319)）
- **种类与所属**：方法，属于类 `L2AwaitingApprovalCase`（[L2AwaitingApprovalCase](test_m6_propose.py.md#cls-3)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：l2 run start stops at proposed；调用 assistant_propose、start_params、assertEqual
- **主要调用**：`assistant_propose`、`start_params`、`assertEqual`、`assertIsNone`、`get`、`approval_rows`、`len`、`event_types`、`assertNotIn`、`run_rows`、`dumps`


<a id="fn-19"></a>
### `NotAllowedCase.test_stage_retry_is_refused_with_records`

- **定义**：`def test_stage_retry_is_refused_with_records(self)`
- **定义位置**：`tests/test_m6_propose.py:358`（[查看源码](../../../../tests/test_m6_propose.py#L358)）
- **种类与所属**：方法，属于类 `NotAllowedCase`（[NotAllowedCase](test_m6_propose.py.md#cls-4)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：stage retry is refused with records；调用 assistant_propose、assertEqual、assertTrue
- **主要调用**：`assistant_propose`、`assertEqual`、`assertTrue`、`get`、`assertIsNotNone`、`events_of`、`len`、`approval_rows`、`assertNotIn`、`event_types`


<a id="fn-20"></a>
### `NotAllowedCase.test_l3_type_outside_allow_list_is_refused_with_records`

- **定义**：`def test_l3_type_outside_allow_list_is_refused_with_records(self)`
- **定义位置**：`tests/test_m6_propose.py:391`（[查看源码](../../../../tests/test_m6_propose.py#L391)）
- **种类与所属**：方法，属于类 `NotAllowedCase`（[NotAllowedCase](test_m6_propose.py.md#cls-4)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：l3 type outside allow list is refused with records；调用 assistant_propose、assertEqual、assertTrue
- **主要调用**：`assistant_propose`、`assertEqual`、`assertTrue`、`get`、`len`、`events_of`


<a id="fn-21"></a>
### `NotAllowedCase.test_allow_list_is_read_from_config`

- **定义**：`def test_allow_list_is_read_from_config(self)`
- **定义位置**：`tests/test_m6_propose.py:406`（[查看源码](../../../../tests/test_m6_propose.py#L406)）
- **种类与所属**：方法，属于类 `NotAllowedCase`（[NotAllowedCase](test_m6_propose.py.md#cls-4)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：白名单由 [assistant].allow_commands 决定。
- **主要调用**：`Fixture`、`propose_platform_command`、`validate_params`、`workflow_revision`、`assertEqual`、`get`、`close`

<details><summary>docstring / 说明原文</summary>

```text
白名单由 [assistant].allow_commands 决定。
```
</details>


<a id="fn-22"></a>
### `AssistantDisabledCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_propose.py:434`（[查看源码](../../../../tests/test_m6_propose.py#L434)）
- **种类与所属**：方法，属于类 `AssistantDisabledCase`（[AssistantDisabledCase](test_m6_propose.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`）
- **主要调用**：`mkdtemp`


<a id="fn-23"></a>
### `AssistantDisabledCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_propose.py:437`（[查看源码](../../../../tests/test_m6_propose.py#L437)）
- **种类与所属**：方法，属于类 `AssistantDisabledCase`（[AssistantDisabledCase](test_m6_propose.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-24"></a>
### `AssistantDisabledCase._assert_disabled`

- **定义**：`def _assert_disabled(self, fx)`
- **定义位置**：`tests/test_m6_propose.py:440`（[查看源码](../../../../tests/test_m6_propose.py#L440)）
- **种类与所属**：方法，属于类 `AssistantDisabledCase`（[AssistantDisabledCase](test_m6_propose.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 assert disabled（主要调用 `propose_platform_command`、`validate_params`、`workflow_revision`、`assertEqual`）
- **主要调用**：`propose_platform_command`、`validate_params`、`workflow_revision`、`assertEqual`、`command_rows`、`event_types`


<a id="fn-25"></a>
### `AssistantDisabledCase.test_missing_assistant_section_creates_no_command`

- **定义**：`def test_missing_assistant_section_creates_no_command(self)`
- **定义位置**：`tests/test_m6_propose.py:458`（[查看源码](../../../../tests/test_m6_propose.py#L458)）
- **种类与所属**：方法，属于类 `AssistantDisabledCase`（[AssistantDisabledCase](test_m6_propose.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing assistant section creates no command；调用 Fixture、_assert_disabled、close
- **主要调用**：`Fixture`、`_assert_disabled`、`close`


<a id="fn-26"></a>
### `AssistantDisabledCase.test_disabled_assistant_creates_no_command`

- **定义**：`def test_disabled_assistant_creates_no_command(self)`
- **定义位置**：`tests/test_m6_propose.py:465`（[查看源码](../../../../tests/test_m6_propose.py#L465)）
- **种类与所属**：方法，属于类 `AssistantDisabledCase`（[AssistantDisabledCase](test_m6_propose.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：disabled assistant creates no command；调用 Fixture、_assert_disabled、close
- **主要调用**：`Fixture`、`_assert_disabled`、`close`


<a id="fn-27"></a>
### `AssistantDisabledCase.test_platform_toml_without_assistant_section_is_disabled`

- **定义**：`def test_platform_toml_without_assistant_section_is_disabled(self)`
- **定义位置**：`tests/test_m6_propose.py:472`（[查看源码](../../../../tests/test_m6_propose.py#L472)）
- **种类与所属**：方法，属于类 `AssistantDisabledCase`（[AssistantDisabledCase](test_m6_propose.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：platform.toml 里没有 [assistant] 段 → 助手不可用。
- **主要调用**：`join`、`write_text`、`assertIsNone`、`load_assistant_config`

<details><summary>docstring / 说明原文</summary>

```text
platform.toml 里没有 [assistant] 段 → 助手不可用。
```
</details>


<a id="fn-28"></a>
### `AssistantDisabledCase.test_platform_toml_with_assistant_section_is_enabled`

- **定义**：`def test_platform_toml_with_assistant_section_is_enabled(self)`
- **定义位置**：`tests/test_m6_propose.py:478`（[查看源码](../../../../tests/test_m6_propose.py#L478)）
- **种类与所属**：方法，属于类 `AssistantDisabledCase`（[AssistantDisabledCase](test_m6_propose.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：platform toml with assistant section is enabled；调用 join、write_text、load_assistant_config
- **主要调用**：`join`、`write_text`、`load_assistant_config`、`assertTrue`、`assertEqual`、`list`


<a id="fn-29"></a>
### `AssistantCannotApproveCase._pending_approval`

- **定义**：`def _pending_approval(self)`
- **定义位置**：`tests/test_m6_propose.py:499`（[查看源码](../../../../tests/test_m6_propose.py#L499)）
- **种类与所属**：方法，属于类 `AssistantCannotApproveCase`（[AssistantCannotApproveCase](test_m6_propose.py.md#cls-6)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 pending approval（主要调用 `assistant_propose`、`start_params`、`approval_rows`、`assertEqual`；返回 tuple）
- **主要调用**：`assistant_propose`、`start_params`、`approval_rows`、`assertEqual`、`len`


<a id="fn-30"></a>
### `AssistantCannotApproveCase.test_assistant_approve_is_refused`

- **定义**：`def test_assistant_approve_is_refused(self)`
- **定义位置**：`tests/test_m6_propose.py:508`（[查看源码](../../../../tests/test_m6_propose.py#L508)）
- **种类与所属**：方法，属于类 `AssistantCannotApproveCase`（[AssistantCannotApproveCase](test_m6_propose.py.md#cls-6)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：assistant approve is refused；调用 _pending_approval、approve、dict
- **主要调用**：`_pending_approval`、`approve`、`dict`、`assertFalse`、`assertEqual`、`get`、`approval_rows`、`assertNotIn`、`event_types`、`events_of`、`len`


<a id="fn-31"></a>
### `AssistantCannotApproveCase.test_assistant_reject_is_refused`

- **定义**：`def test_assistant_reject_is_refused(self)`
- **定义位置**：`tests/test_m6_propose.py:525`（[查看源码](../../../../tests/test_m6_propose.py#L525)）
- **种类与所属**：方法，属于类 `AssistantCannotApproveCase`（[AssistantCannotApproveCase](test_m6_propose.py.md#cls-6)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：assistant reject is refused；调用 _pending_approval、reject、dict
- **主要调用**：`_pending_approval`、`reject`、`dict`、`assertFalse`、`assertEqual`、`get`、`approval_rows`、`events_of`、`len`


<a id="fn-32"></a>
### `HumanApprovesAssistantCommandCase.test_human_can_approve_assistant_proposal`

- **定义**：`def test_human_can_approve_assistant_proposal(self)`
- **定义位置**：`tests/test_m6_propose.py:546`（[查看源码](../../../../tests/test_m6_propose.py#L546)）
- **种类与所属**：方法，属于类 `HumanApprovesAssistantCommandCase`（[HumanApprovesAssistantCommandCase](test_m6_propose.py.md#cls-7)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：human can approve assistant proposal；调用 assistant_propose、start_params、assertEqual
- **主要调用**：`assistant_propose`、`start_params`、`assertEqual`、`approval_rows`、`approve`、`dict`、`assertTrue`、`execute`、`startswith`、`get`、`StateStore`、`time`


<a id="fn-33"></a>
### `ExpectedRevisionCase.test_stored_revision_is_exactly_what_caller_gave`

- **定义**：`def test_stored_revision_is_exactly_what_caller_gave(self)`
- **定义位置**：`tests/test_m6_propose.py:588`（[查看源码](../../../../tests/test_m6_propose.py#L588)）
- **种类与所属**：方法，属于类 `ExpectedRevisionCase`（[ExpectedRevisionCase](test_m6_propose.py.md#cls-8)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：stored revision is exactly what caller gave；调用 workflow_revision、assistant_propose、get
- **主要调用**：`workflow_revision`、`assistant_propose`、`get`、`assertEqual`


<a id="fn-34"></a>
### `ExpectedRevisionCase.test_wrong_revision_conflicts_for_l1`

- **定义**：`def test_wrong_revision_conflicts_for_l1(self)`
- **定义位置**：`tests/test_m6_propose.py:594`（[查看源码](../../../../tests/test_m6_propose.py#L594)）
- **种类与所属**：方法，属于类 `ExpectedRevisionCase`（[ExpectedRevisionCase](test_m6_propose.py.md#cls-8)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：wrong revision conflicts for l1；调用 assistant_propose、assertEqual、get
- **主要调用**：`assistant_propose`、`assertEqual`、`get`、`assertNotIn`、`event_types`


<a id="fn-35"></a>
### `ExpectedRevisionCase.test_wrong_revision_conflicts_when_executed_for_l2`

- **定义**：`def test_wrong_revision_conflicts_when_executed_for_l2(self)`
- **定义位置**：`tests/test_m6_propose.py:603`（[查看源码](../../../../tests/test_m6_propose.py#L603)）
- **种类与所属**：方法，属于类 `ExpectedRevisionCase`（[ExpectedRevisionCase](test_m6_propose.py.md#cls-8)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：wrong revision conflicts when executed for l2；调用 assistant_propose、start_params、assertEqual
- **主要调用**：`assistant_propose`、`start_params`、`assertEqual`、`approval_rows`、`approve`、`dict`、`execute`、`assertFalse`、`get`、`assertNotIn`、`event_types`


<a id="fn-36"></a>
### `ExpectedRevisionCase.test_missing_revision_is_refused_without_command`

- **定义**：`def test_missing_revision_is_refused_without_command(self)`
- **定义位置**：`tests/test_m6_propose.py:623`（[查看源码](../../../../tests/test_m6_propose.py#L623)）
- **种类与所属**：方法，属于类 `ExpectedRevisionCase`（[ExpectedRevisionCase](test_m6_propose.py.md#cls-8)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：助手不许自己补一个 revision：给不出就是给不出。
- **主要调用**：`assistant_propose`、`assertEqual`、`assertIsNone`、`command_rows`、`event_types`

<details><summary>docstring / 说明原文</summary>

```text
助手不许自己补一个 revision：给不出就是给不出。
```
</details>


<a id="fn-37"></a>
### `AssistantViewCase.test_view_has_all_keys_for_every_next_step`

- **定义**：`def test_view_has_all_keys_for_every_next_step(self)`
- **定义位置**：`tests/test_m6_propose.py:639`（[查看源码](../../../../tests/test_m6_propose.py#L639)）
- **种类与所属**：方法，属于类 `AssistantViewCase`（[AssistantViewCase](test_m6_propose.py.md#cls-9)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：view has all keys for every next step；调用 assistant_propose、start_params、assertEqual
- **主要调用**：`assistant_propose`、`start_params`、`assertEqual`、`set`、`keys`、`assertIn`、`assertTrue`、`assertNotIn`、`dumps`


<a id="fn-38"></a>
### `AssistantViewCase.test_requester_is_assistant`

- **定义**：`def test_requester_is_assistant(self)`
- **定义位置**：`tests/test_m6_propose.py:659`（[查看源码](../../../../tests/test_m6_propose.py#L659)）
- **种类与所属**：方法，属于类 `AssistantViewCase`（[AssistantViewCase](test_m6_propose.py.md#cls-9)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：requester is assistant；调用 assistant_propose、get、assertEqual
- **主要调用**：`assistant_propose`、`get`、`assertEqual`、`events_of`


<a id="fn-39"></a>
### `AssistantViewCase.test_assistant_name_follows_config`

- **定义**：`def test_assistant_name_follows_config(self)`
- **定义位置**：`tests/test_m6_propose.py:670`（[查看源码](../../../../tests/test_m6_propose.py#L670)）
- **种类与所属**：方法，属于类 `AssistantViewCase`（[AssistantViewCase](test_m6_propose.py.md#cls-9)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：assistant name follows config；调用 Fixture、propose_platform_command、validate_params
- **主要调用**：`Fixture`、`propose_platform_command`、`validate_params`、`workflow_revision`、`get`、`assertEqual`、`close`


<a id="fn-40"></a>
### `NoNewTypesCase.test_event_types_are_in_the_closed_list`

- **定义**：`def test_event_types_are_in_the_closed_list(self)`
- **定义位置**：`tests/test_m6_propose.py:696`（[查看源码](../../../../tests/test_m6_propose.py#L696)）
- **种类与所属**：方法，属于类 `NoNewTypesCase`（[NoNewTypesCase](test_m6_propose.py.md#cls-10)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：event types are in the closed list；调用 assistant_propose、start_params、approve
- **主要调用**：`assistant_propose`、`start_params`、`approve`、`approval_rows`、`dict`、`set`、`event_types`、`assertTrue`、`assertEqual`


<a id="fn-41"></a>
### `NoNewTypesCase.test_command_types_are_registered`

- **定义**：`def test_command_types_are_registered(self)`
- **定义位置**：`tests/test_m6_propose.py:716`（[查看源码](../../../../tests/test_m6_propose.py#L716)）
- **种类与所属**：方法，属于类 `NoNewTypesCase`（[NoNewTypesCase](test_m6_propose.py.md#cls-10)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：command types are registered；调用 assistant_propose、set、command_rows
- **主要调用**：`assistant_propose`、`set`、`command_rows`、`assertIn`


<a id="fn-42"></a>
### `HumanCliRegressionCase.test_cli_l2_still_proposes_with_pending_approval`

- **定义**：`def test_cli_l2_still_proposes_with_pending_approval(self)`
- **定义位置**：`tests/test_m6_propose.py:735`（[查看源码](../../../../tests/test_m6_propose.py#L735)）
- **种类与所属**：方法，属于类 `HumanCliRegressionCase`（[HumanCliRegressionCase](test_m6_propose.py.md#cls-11)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：cli l2 still proposes with pending approval；调用 start_params、workflow_revision、dict
- **主要调用**：`start_params`、`workflow_revision`、`dict`、`propose`、`assertEqual`、`approval_rows`


<a id="fn-43"></a>
### `HumanCliRegressionCase.test_cli_l1_still_auto_executes`

- **定义**：`def test_cli_l1_still_auto_executes(self)`
- **定义位置**：`tests/test_m6_propose.py:752`（[查看源码](../../../../tests/test_m6_propose.py#L752)）
- **种类与所属**：方法，属于类 `HumanCliRegressionCase`（[HumanCliRegressionCase](test_m6_propose.py.md#cls-11)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：cli l1 still auto executes；调用 validate_params、workflow_revision、dict
- **主要调用**：`validate_params`、`workflow_revision`、`dict`、`propose`、`assertEqual`


<a id="fn-44"></a>
### `HumanCliRegressionCase.test_cli_refused_type_keeps_its_own_reason`

- **定义**：`def test_cli_refused_type_keeps_its_own_reason(self)`
- **定义位置**：`tests/test_m6_propose.py:767`（[查看源码](../../../../tests/test_m6_propose.py#L767)）
- **种类与所属**：方法，属于类 `HumanCliRegressionCase`（[HumanCliRegressionCase](test_m6_propose.py.md#cls-11)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：CLI 提议登记但拒绝执行的类型：理由仍是 not_implemented，
- **主要调用**：`dict`、`propose`、`assertEqual`、`events_of`、`len`

<details><summary>docstring / 说明原文</summary>

```text
CLI 提议登记但拒绝执行的类型：理由仍是 not_implemented，
不是助手路径的 assistant_not_allowed。
```
</details>


<a id="fn-45"></a>
### `McpRegistrationCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_propose.py:795`（[查看源码](../../../../tests/test_m6_propose.py#L795)）
- **种类与所属**：方法，属于类 `McpRegistrationCase`（[McpRegistrationCase](test_m6_propose.py.md#cls-12)）；类基类：`BaseCase`
- **继承/覆盖**：覆盖自 `BaseCase.setUp`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `super`、`join`、`spec_from_file_location`、`module_from_spec`）
- **主要调用**：`super`、`join`、`spec_from_file_location`、`module_from_spec`、`exec_module`


<a id="fn-46"></a>
### `McpRegistrationCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_propose.py:807`（[查看源码](../../../../tests/test_m6_propose.py#L807)）
- **种类与所属**：方法，属于类 `McpRegistrationCase`（[McpRegistrationCase](test_m6_propose.py.md#cls-12)）；类基类：`BaseCase`
- **继承/覆盖**：覆盖自 `BaseCase.tearDown`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `super`）
- **主要调用**：`super`


<a id="fn-47"></a>
### `McpRegistrationCase._args`

- **定义**：`def _args(self)`
- **定义位置**：`tests/test_m6_propose.py:811`（[查看源码](../../../../tests/test_m6_propose.py#L811)）
- **种类与所属**：方法，属于类 `McpRegistrationCase`（[McpRegistrationCase](test_m6_propose.py.md#cls-12)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 args（主要调用 `validate_params`、`workflow_revision`；返回 dict）
- **主要调用**：`validate_params`、`workflow_revision`


<a id="fn-48"></a>
### `McpRegistrationCase.test_write_tool_is_listed_when_assistant_enabled`

- **定义**：`def test_write_tool_is_listed_when_assistant_enabled(self)`
- **定义位置**：`tests/test_m6_propose.py:820`（[查看源码](../../../../tests/test_m6_propose.py#L820)）
- **种类与所属**：方法，属于类 `McpRegistrationCase`（[McpRegistrationCase](test_m6_propose.py.md#cls-12)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：write tool is listed when assistant enabled；调用 WriteChannel、all_tools、assertIn
- **主要调用**：`WriteChannel`、`all_tools`、`assertIn`、`assertEqual`、`len`、`find_tool`、`assertIsNotNone`、`sorted`


<a id="fn-49"></a>
### `McpRegistrationCase.test_write_tool_call_goes_through_the_assistant_path`

- **定义**：`def test_write_tool_call_goes_through_the_assistant_path(self)`
- **定义位置**：`tests/test_m6_propose.py:839`（[查看源码](../../../../tests/test_m6_propose.py#L839)）
- **种类与所属**：方法，属于类 `McpRegistrationCase`（[McpRegistrationCase](test_m6_propose.py.md#cls-12)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：write tool call goes through the assistant path；调用 WriteChannel、call_tool、_args
- **主要调用**：`WriteChannel`、`call_tool`、`_args`、`assertTrue`、`assertEqual`、`get`


<a id="fn-50"></a>
### `McpRegistrationCase.test_server_registers_the_write_tool_over_stdio`

- **定义**：`def test_server_registers_the_write_tool_over_stdio(self)`
- **定义位置**：`tests/test_m6_propose.py:853`（[查看源码](../../../../tests/test_m6_propose.py#L853)）
- **种类与所属**：方法，属于类 `McpRegistrationCase`（[McpRegistrationCase](test_m6_propose.py.md#cls-12)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：真起一次 MCP 进程：tools/list 有 13 个工具，tools/call 能提议。
- **主要调用**：`join`、`write_text`、`Popen`、`call`、`assertEqual`、`len`、`assertIn`、`_args`、`get`、`close`、`terminate`、`wait`

<details><summary>docstring / 说明原文</summary>

```text
真起一次 MCP 进程：tools/list 有 13 个工具，tools/call 能提议。
```
</details>


<a id="fn-51"></a>
### `McpRegistrationCase.test_server_registers_the_write_tool_over_stdio.<locals>.call`

- **定义**：`def call(msg)`
- **定义位置**：`tests/test_m6_propose.py:878`（[查看源码](../../../../tests/test_m6_propose.py#L878)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `loads()`
- **作用**：函数 call（主要调用 `write`、`dumps`、`flush`、`readline`；返回 loads()）
- **主要调用**：`write`、`dumps`、`flush`、`readline`、`assertTrue`、`loads`


<a id="fn-52"></a>
### `McpRegistrationCase.test_without_assistant_the_write_tool_is_not_listed`

- **定义**：`def test_without_assistant_the_write_tool_is_not_listed(self)`
- **定义位置**：`tests/test_m6_propose.py:924`（[查看源码](../../../../tests/test_m6_propose.py#L924)）
- **种类与所属**：方法，属于类 `McpRegistrationCase`（[McpRegistrationCase](test_m6_propose.py.md#cls-12)）；类基类：`BaseCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：without assistant the write tool is not listed；调用 all_tools、assertNotIn、assertEqual
- **主要调用**：`all_tools`、`assertNotIn`、`assertEqual`、`len`、`call_tool`、`_args`、`assertFalse`、`assertIn`、`command_rows`
