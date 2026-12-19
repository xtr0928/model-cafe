# `tests/test_m5_service.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m5_service.py) · 行数 1505 · 类 14 · 函数/方法 107

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m5_service.py`
- **语言/类型**：python
- **行数**：1505
- **模块用途**：控制面、执行器与工头取消的验收测试（M5 契约第 7、8、9、13 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
控制面、执行器与工头取消的验收测试（M5 契约第 7、8、9、13 节）。

运行：python3 tests/test_m5_service.py

覆盖任务书点名的全部条目：
- 完成标志一：L2 未经批准不执行；人类批准后恰好执行一次；
- 完成标志二：批准后目标变了（产物／绑定／工作流包）→ conflict，不执行；
- 完成标志三：重复命令不产生第二次执行；
- 审批一次性、过期、助手身份；
- 检查顺序（审批不过时先返回 approval_required）；
- target_busy；
- dry_run；
- L1 自动放行（不写 approvals 表）；
- cancel_command；
- 执行器抛异常 → failed（不停在中间态）；
- run.cancel 只登记取消请求；
- 工头取消（阶段开始前不派发／取消未生效／老数据目录没有 run_control 表）；
- run_workflow 的 run_id 参数；
- 控制面只监听 127.0.0.1。

所有产物都落在临时目录，不往工作区里写运行产物。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`socket`、`subprocess`、`sys`、`tempfile`、`threading`、`time`、`unittest`、`urllib.error`、`urllib.request`、`control`、`control.approvals`、`control.commands`、`control.revision`、`control.service`、`core.errors`、`core.events`、`core.ids`、`runner`、`runner.artifacts`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 39 |
| `PROFILES_DIR` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 59 |
| `EXAMPLE_PKG` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-then-review')` | 62 |
| `PLATFORM_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 64 |
| `HUMAN` | — | `{'type': 'human', 'id': 'alice'}` | 65 |
| `OTHER_HUMAN` | — | `{'type': 'human', 'id': 'bob'}` | 66 |
| `ASSISTANT` | — | `{'type': 'assistant', 'id': 'assistant:helper'}` | 67 |
| `BINDING_TEXT` | — | `'schema = 1\\n\\n[bind.writer]\\nharness = "kimi"\\n\\n[bind.reviewer]\\nharness = "kimi"\\n'` | 69 |
| `FAKE_CANCELLED_HARNESS` | — | `'\\n#!/usr/bin/env python3\\nimport json\\nimport sys\\n\\n\\ndef send(obj):\\n    sys.stdout.wr…` | 92 |

## 类与继承

<a id="cls-0"></a>
### `Fixture`

- **定义位置**：`tests/test_m5_service.py:142`（[查看源码](../../../../tests/test_m5_service.py#L142)）
- **继承自**：`object`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：一套控制面夹具：事件中心、控制面、工作流包、绑定、项目目录。
- **方法**（12）：`__init__`、`stub`、`restore`、`close`、`next_command_id`、`revision_for`、`request`、`make_run`、`events_of`、`event_types`、`approval_rows`、`run_control_row`

<details><summary>docstring / 说明原文</summary>

```text
一套控制面夹具：事件中心、控制面、工作流包、绑定、项目目录。
```
</details>


<a id="cls-1"></a>
### `L2ApprovalCase`

- **定义位置**：`tests/test_m5_service.py:315`（[查看源码](../../../../tests/test_m5_service.py#L315)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `L2ApprovalCase`
- **方法**（9）：`setUp`、`tearDown`、`test_unapproved_l2_does_not_execute`、`test_human_approval_executes_exactly_once`、`test_execute_twice_does_not_execute_twice`、`test_approval_is_one_time`、`test_expired_approval_expires_command`、`test_human_reject_moves_command_to_rejected`、`test_assistant_cannot_approve`


<a id="cls-2"></a>
### `TargetChangedCase`

- **定义位置**：`tests/test_m5_service.py:450`（[查看源码](../../../../tests/test_m5_service.py#L450)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `TargetChangedCase`
- **方法**（7）：`setUp`、`tearDown`、`_approve_and_execute`、`test_binding_file_change_conflicts`、`test_workflow_package_change_conflicts`、`test_artifact_change_conflicts`、`test_approval_is_checked_before_revision`


<a id="cls-3"></a>
### `DuplicateCommandCase`

- **定义位置**：`tests/test_m5_service.py:548`（[查看源码](../../../../tests/test_m5_service.py#L548)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `DuplicateCommandCase`
- **方法**（4）：`setUp`、`tearDown`、`test_same_command_id_same_body_is_duplicate`、`test_same_command_id_different_body_conflicts`


<a id="cls-4"></a>
### `ControlPolicyCase`

- **定义位置**：`tests/test_m5_service.py:593`（[查看源码](../../../../tests/test_m5_service.py#L593)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `ControlPolicyCase`
- **方法**（9）：`setUp`、`tearDown`、`test_target_busy_conflicts`、`test_dry_run_needs_no_approval_and_does_not_execute`、`test_dry_run_still_checks_revision`、`test_dry_run_preview_is_the_diff`、`test_run_validate_on_broken_package_fails_command`、`test_real_run_start_executor_creates_a_run`、`test_l1_auto_approved_without_approvals_row`


<a id="cls-5"></a>
### `CancelCommandCase`

- **定义位置**：`tests/test_m5_service.py:744`（[查看源码](../../../../tests/test_m5_service.py#L744)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `CancelCommandCase`
- **方法**（7）：`setUp`、`tearDown`、`test_proposed_command_can_be_cancelled`、`test_approved_command_can_be_cancelled`、`test_executing_command_cannot_be_cancelled`、`test_terminal_command_is_returned_as_is`、`test_unknown_command`


<a id="cls-6"></a>
### `ExecutorFailureCase`

- **定义位置**：`tests/test_m5_service.py:802`（[查看源码](../../../../tests/test_m5_service.py#L802)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `ExecutorFailureCase`
- **方法**（4）：`setUp`、`tearDown`、`test_executor_error_fails_command`、`test_unexpected_error_fails_command`


<a id="cls-7"></a>
### `RunCancelCase`

- **定义位置**：`tests/test_m5_service.py:851`（[查看源码](../../../../tests/test_m5_service.py#L851)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `RunCancelCase`
- **方法**（5）：`setUp`、`tearDown`、`test_uncomputable_revision_leaves_command_in_terminal_state`、`test_run_cancel_only_registers_request`、`test_request_cancel_is_idempotent`


<a id="cls-8"></a>
### `BindingExecutorCase`

- **定义位置**：`tests/test_m5_service.py:920`（[查看源码](../../../../tests/test_m5_service.py#L920)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `BindingExecutorCase`
- **方法**（5）：`setUp`、`tearDown`、`test_propose_update_does_not_write`、`test_apply_update_writes_backup_and_new_text`、`test_apply_update_rejects_unparsable_text_without_writing`


<a id="cls-9"></a>
### `RunnerCancelCase`

- **定义位置**：`tests/test_m5_service.py:980`（[查看源码](../../../../tests/test_m5_service.py#L980)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `RunnerCancelCase`
- **方法**（16）：`setUp`、`tearDown`、`open_store`、`request_cancel`、`run_workflow`、`events_of`、`test_old_data_dir_without_run_control_table`、`test_cancel_requested_is_read_from_run_control`、`test_poller_calls_session_cancel_once`、`test_poller_does_nothing_without_request`、`test_stage_is_not_dispatched_when_cancel_requested`、`test_cancel_not_effective_cancels_run_and_leaves_event`、`test_attempt_reports_cancel_not_effective_flag`、`test_turn_cancelled_cancels_attempt_stage_and_run`、`test_run_id_parameter_is_used`、`test_run_id_none_generates_one`


<a id="cls-10"></a>
### `RunnerCancelCase.test_poller_calls_session_cancel_once.<locals>.FakeSession`

- **定义位置**：`tests/test_m5_service.py:1051`（[查看源码](../../../../tests/test_m5_service.py#L1051)）
- **继承自**：`object`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `RunnerCancelCase.test_poller_calls_session_cancel_once.<locals>.FakeSession`
- **方法**（1）：`cancel`


<a id="cls-11"></a>
### `RunnerCancelCase.test_poller_does_nothing_without_request.<locals>.FakeSession`

- **定义位置**：`tests/test_m5_service.py:1074`（[查看源码](../../../../tests/test_m5_service.py#L1074)）
- **继承自**：`object`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `RunnerCancelCase.test_poller_does_nothing_without_request.<locals>.FakeSession`
- **方法**（1）：`cancel`


<a id="cls-12"></a>
### `HttpServiceCase`

- **定义位置**：`tests/test_m5_service.py:1248`（[查看源码](../../../../tests/test_m5_service.py#L1248)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `HttpServiceCase`
- **方法**（13）：`setUp`、`tearDown`、`url`、`post`、`get`、`test_binds_loopback_only`、`test_health`、`test_propose_over_http`、`test_write_endpoint_requires_actor`、`test_body_too_large_is_413`、`test_assistant_approve_is_403`、`test_reject_over_http`、`test_cancel_over_http`


<a id="cls-13"></a>
### `CliCommandCase`

- **定义位置**：`tests/test_m5_service.py:1379`（[查看源码](../../../../tests/test_m5_service.py#L1379)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_service.py`](test_m5_service.py.md)
- **作用**：类 `CliCommandCase`
- **方法**（7）：`setUp`、`tearDown`、`cli`、`test_serve_refuses_non_loopback_host`、`test_serve_binds_loopback`、`test_approve_over_cli`、`test_propose_and_status_over_cli`


## 函数与方法

<a id="fn-0"></a>
### `write_text`

- **定义**：`def write_text(path, text)`
- **定义位置**：`tests/test_m5_service.py:80`（[查看源码](../../../../tests/test_m5_service.py#L80)）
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
### `read_text`

- **定义**：`def read_text(path)`
- **定义位置**：`tests/test_m5_service.py:86`（[查看源码](../../../../tests/test_m5_service.py#L86)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `read()`
- **作用**：读取 text（主要调用 `open`、`read`；返回 read()）
- **主要调用**：`open`、`read`


<a id="fn-2"></a>
### `Fixture.__init__`

- **定义**：`def __init__(self, tmp)`
- **定义位置**：`tests/test_m5_service.py:145`（[查看源码](../../../../tests/test_m5_service.py#L145)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Fixture` 实例
- **主要调用**：`join`、`EventStore`、`CommandStore`、`ApprovalStore`、`RevisionReader`、`ControlPlane`、`copytree`、`write_text`、`makedirs`


<a id="fn-3"></a>
### `Fixture.stub`

- **定义**：`def stub(self, type_name, result = None)`
- **定义位置**：`tests/test_m5_service.py:166`（[查看源码](../../../../tests/test_m5_service.py#L166)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type_name` | — | — | 位置参数 | 是 | — |
  | `result` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 calls`
- **作用**：注册一个计数桩，返回记录调用次数的列表。
- **主要调用**：`append`、`get`、`register`

<details><summary>docstring / 说明原文</summary>

```text
注册一个计数桩，返回记录调用次数的列表。
```
</details>


<a id="fn-4"></a>
### `Fixture.stub.<locals>.wrapper`

- **定义**：`def wrapper(command, context)`
- **定义位置**：`tests/test_m5_service.py:170`（[查看源码](../../../../tests/test_m5_service.py#L170)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `result() | dict`
- **作用**：函数 wrapper（主要调用 `append`、`callable`、`result`、`isinstance`；返回 result()/dict）
- **主要调用**：`append`、`callable`、`result`、`isinstance`、`dict`


<a id="fn-5"></a>
### `Fixture.restore`

- **定义**：`def restore(self)`
- **定义位置**：`tests/test_m5_service.py:182`（[查看源码](../../../../tests/test_m5_service.py#L182)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 restore（主要调用 `pop`、`register`）
- **主要调用**：`pop`、`register`


<a id="fn-6"></a>
### `Fixture.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/test_m5_service.py:190`（[查看源码](../../../../tests/test_m5_service.py#L190)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `restore`、`close`、`rmtree`）
- **主要调用**：`restore`、`close`、`rmtree`


<a id="fn-7"></a>
### `Fixture.next_command_id`

- **定义**：`def next_command_id(self)`
- **定义位置**：`tests/test_m5_service.py:200`（[查看源码](../../../../tests/test_m5_service.py#L200)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：方法 next command id（返回 表达式）


<a id="fn-8"></a>
### `Fixture.revision_for`

- **定义**：`def revision_for(self, request)`
- **定义位置**：`tests/test_m5_service.py:204`（[查看源码](../../../../tests/test_m5_service.py#L204)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `request` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `workflow_revision() | binding_revision() | run_revision()`
- **作用**：按目标种类算当前的 revision。
- **主要调用**：`get`、`workflow_revision`、`binding_revision`、`run_revision`、`AssertionError`
- **可能抛出**：`AssertionError`

<details><summary>docstring / 说明原文</summary>

```text
按目标种类算当前的 revision。
```
</details>


<a id="fn-9"></a>
### `Fixture.request`

- **定义**：`def request(self, **overrides)`
- **定义位置**：`tests/test_m5_service.py:218`（[查看源码](../../../../tests/test_m5_service.py#L218)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**overrides` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 request`
- **作用**：一份默认的 run.start 请求（L2）。
- **主要调用**：`next_command_id`、`update`、`get`、`revision_for`

<details><summary>docstring / 说明原文</summary>

```text
一份默认的 run.start 请求（L2）。
```
</details>


<a id="fn-10"></a>
### `Fixture.make_run`

- **定义**：`def make_run(self, run_id = 'run_1')`
- **定义位置**：`tests/test_m5_service.py:240`（[查看源码](../../../../tests/test_m5_service.py#L240)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | `'run_1'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 run_id`
- **作用**：造一条带 stage／attempt／产物的 run（run 目标的 revision 用它）。
- **主要调用**：`StateStore`、`create_run`、`transition_run`、`create_stage`、`create_attempt`、`append`、`dict`、`ArtifactStore`、`stage_area`、`open`、`join`、`write`

<details><summary>docstring / 说明原文</summary>

```text
造一条带 stage／attempt／产物的 run（run 目标的 revision 用它）。
```
</details>


<a id="fn-11"></a>
### `Fixture.events_of`

- **定义**：`def events_of(self, type_name)`
- **定义位置**：`tests/test_m5_service.py:293`（[查看源码](../../../../tests/test_m5_service.py#L293)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type_name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 events of（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-12"></a>
### `Fixture.event_types`

- **定义**：`def event_types(self)`
- **定义位置**：`tests/test_m5_service.py:296`（[查看源码](../../../../tests/test_m5_service.py#L296)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 event types（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-13"></a>
### `Fixture.approval_rows`

- **定义**：`def approval_rows(self)`
- **定义位置**：`tests/test_m5_service.py:299`（[查看源码](../../../../tests/test_m5_service.py#L299)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 approval rows（主要调用 `execute`、`dict`；返回 list/生成器）
- **主要调用**：`execute`、`dict`


<a id="fn-14"></a>
### `Fixture.run_control_row`

- **定义**：`def run_control_row(self, run_id)`
- **定义位置**：`tests/test_m5_service.py:305`（[查看源码](../../../../tests/test_m5_service.py#L305)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_service.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict|None`
- **作用**：运行 control row（主要调用 `execute`、`dict`；返回 dict|None）
- **主要调用**：`execute`、`dict`


<a id="fn-15"></a>
### `L2ApprovalCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:316`（[查看源码](../../../../tests/test_m5_service.py#L316)）
- **种类与所属**：方法，属于类 `L2ApprovalCase`（[L2ApprovalCase](test_m5_service.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-16"></a>
### `L2ApprovalCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:320`（[查看源码](../../../../tests/test_m5_service.py#L320)）
- **种类与所属**：方法，属于类 `L2ApprovalCase`（[L2ApprovalCase](test_m5_service.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-17"></a>
### `L2ApprovalCase.test_unapproved_l2_does_not_execute`

- **定义**：`def test_unapproved_l2_does_not_execute(self)`
- **定义位置**：`tests/test_m5_service.py:323`（[查看源码](../../../../tests/test_m5_service.py#L323)）
- **种类与所属**：方法，属于类 `L2ApprovalCase`（[L2ApprovalCase](test_m5_service.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unapproved l2 does not execute；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`assertEqual`、`assertIsNotNone`、`get`、`execute`、`assertFalse`、`len`、`events_of`


<a id="fn-18"></a>
### `L2ApprovalCase.test_human_approval_executes_exactly_once`

- **定义**：`def test_human_approval_executes_exactly_once(self)`
- **定义位置**：`tests/test_m5_service.py:343`（[查看源码](../../../../tests/test_m5_service.py#L343)）
- **种类与所属**：方法，属于类 `L2ApprovalCase`（[L2ApprovalCase](test_m5_service.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：human approval executes exactly once；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`assertTrue`、`assertEqual`、`get`、`execute`、`len`、`events_of`


<a id="fn-19"></a>
### `L2ApprovalCase.test_execute_twice_does_not_execute_twice`

- **定义**：`def test_execute_twice_does_not_execute_twice(self)`
- **定义位置**：`tests/test_m5_service.py:370`（[查看源码](../../../../tests/test_m5_service.py#L370)）
- **种类与所属**：方法，属于类 `L2ApprovalCase`（[L2ApprovalCase](test_m5_service.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：execute twice does not execute twice；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`execute`、`assertTrue`、`assertEqual`、`len`


<a id="fn-20"></a>
### `L2ApprovalCase.test_approval_is_one_time`

- **定义**：`def test_approval_is_one_time(self)`
- **定义位置**：`tests/test_m5_service.py:381`（[查看源码](../../../../tests/test_m5_service.py#L381)）
- **种类与所属**：方法，属于类 `L2ApprovalCase`（[L2ApprovalCase](test_m5_service.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：approval is one time；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`execute`、`get`、`check`、`assertFalse`、`assertEqual`


<a id="fn-21"></a>
### `L2ApprovalCase.test_expired_approval_expires_command`

- **定义**：`def test_expired_approval_expires_command(self)`
- **定义位置**：`tests/test_m5_service.py:394`（[查看源码](../../../../tests/test_m5_service.py#L394)）
- **种类与所属**：方法，属于类 `L2ApprovalCase`（[L2ApprovalCase](test_m5_service.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：expired approval expires command；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`transaction`、`execute`、`assertFalse`、`assertEqual`、`get`、`len`、`events_of`


<a id="fn-22"></a>
### `L2ApprovalCase.test_human_reject_moves_command_to_rejected`

- **定义**：`def test_human_reject_moves_command_to_rejected(self)`
- **定义位置**：`tests/test_m5_service.py:415`（[查看源码](../../../../tests/test_m5_service.py#L415)）
- **种类与所属**：方法，属于类 `L2ApprovalCase`（[L2ApprovalCase](test_m5_service.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：human reject moves command to rejected；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`reject`、`dict`、`assertTrue`、`assertEqual`、`get`、`len`、`events_of`


<a id="fn-23"></a>
### `L2ApprovalCase.test_assistant_cannot_approve`

- **定义**：`def test_assistant_cannot_approve(self)`
- **定义位置**：`tests/test_m5_service.py:430`（[查看源码](../../../../tests/test_m5_service.py#L430)）
- **种类与所属**：方法，属于类 `L2ApprovalCase`（[L2ApprovalCase](test_m5_service.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：assistant cannot approve；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`assertFalse`、`assertEqual`、`get`、`len`、`events_of`


<a id="fn-24"></a>
### `TargetChangedCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:451`（[查看源码](../../../../tests/test_m5_service.py#L451)）
- **种类与所属**：方法，属于类 `TargetChangedCase`（[TargetChangedCase](test_m5_service.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-25"></a>
### `TargetChangedCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:455`（[查看源码](../../../../tests/test_m5_service.py#L455)）
- **种类与所属**：方法，属于类 `TargetChangedCase`（[TargetChangedCase](test_m5_service.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-26"></a>
### `TargetChangedCase._approve_and_execute`

- **定义**：`def _approve_and_execute(self, request)`
- **定义位置**：`tests/test_m5_service.py:458`（[查看源码](../../../../tests/test_m5_service.py#L458)）
- **种类与所属**：方法，属于类 `TargetChangedCase`（[TargetChangedCase](test_m5_service.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `request` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `execute()`
- **作用**：内部辅助 approve and execute（主要调用 `propose`、`assertEqual`、`approve`、`dict`；返回 execute()）
- **主要调用**：`propose`、`assertEqual`、`approve`、`dict`、`execute`


<a id="fn-27"></a>
### `TargetChangedCase.test_binding_file_change_conflicts`

- **定义**：`def test_binding_file_change_conflicts(self)`
- **定义位置**：`tests/test_m5_service.py:464`（[查看源码](../../../../tests/test_m5_service.py#L464)）
- **种类与所属**：方法，属于类 `TargetChangedCase`（[TargetChangedCase](test_m5_service.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：binding file change conflicts；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`write_text`、`execute`、`assertFalse`、`assertEqual`、`get`、`len`、`events_of`


<a id="fn-28"></a>
### `TargetChangedCase.test_workflow_package_change_conflicts`

- **定义**：`def test_workflow_package_change_conflicts(self)`
- **定义位置**：`tests/test_m5_service.py:485`（[查看源码](../../../../tests/test_m5_service.py#L485)）
- **种类与所属**：方法，属于类 `TargetChangedCase`（[TargetChangedCase](test_m5_service.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：workflow package change conflicts；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`join`、`open`、`load`、`dump`、`execute`、`assertFalse`、`assertEqual`


<a id="fn-29"></a>
### `TargetChangedCase.test_artifact_change_conflicts`

- **定义**：`def test_artifact_change_conflicts(self)`
- **定义位置**：`tests/test_m5_service.py:503`（[查看源码](../../../../tests/test_m5_service.py#L503)）
- **种类与所属**：方法，属于类 `TargetChangedCase`（[TargetChangedCase](test_m5_service.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：artifact change conflicts；调用 stub、make_run、request
- **主要调用**：`stub`、`make_run`、`request`、`propose`、`approve`、`dict`、`join`、`open`、`load`、`dump`、`execute`、`assertFalse`


<a id="fn-30"></a>
### `TargetChangedCase.test_approval_is_checked_before_revision`

- **定义**：`def test_approval_is_checked_before_revision(self)`
- **定义位置**：`tests/test_m5_service.py:530`（[查看源码](../../../../tests/test_m5_service.py#L530)）
- **种类与所属**：方法，属于类 `TargetChangedCase`（[TargetChangedCase](test_m5_service.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：顺序：审批不过时先返回 approval_required，不许走到 revision 检查。
- **主要调用**：`stub`、`request`、`propose`、`write_text`、`execute`、`assertFalse`、`assertEqual`、`assertNotEqual`、`get`、`len`

<details><summary>docstring / 说明原文</summary>

```text
顺序：审批不过时先返回 approval_required，不许走到 revision 检查。
```
</details>


<a id="fn-31"></a>
### `DuplicateCommandCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:549`（[查看源码](../../../../tests/test_m5_service.py#L549)）
- **种类与所属**：方法，属于类 `DuplicateCommandCase`（[DuplicateCommandCase](test_m5_service.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-32"></a>
### `DuplicateCommandCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:553`（[查看源码](../../../../tests/test_m5_service.py#L553)）
- **种类与所属**：方法，属于类 `DuplicateCommandCase`（[DuplicateCommandCase](test_m5_service.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-33"></a>
### `DuplicateCommandCase.test_same_command_id_same_body_is_duplicate`

- **定义**：`def test_same_command_id_same_body_is_duplicate(self)`
- **定义位置**：`tests/test_m5_service.py:556`（[查看源码](../../../../tests/test_m5_service.py#L556)）
- **种类与所属**：方法，属于类 `DuplicateCommandCase`（[DuplicateCommandCase](test_m5_service.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：same command id same body is duplicate；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`assertEqual`、`approve`、`dict`、`execute`、`len`、`get`


<a id="fn-34"></a>
### `DuplicateCommandCase.test_same_command_id_different_body_conflicts`

- **定义**：`def test_same_command_id_different_body_conflicts(self)`
- **定义位置**：`tests/test_m5_service.py:573`（[查看源码](../../../../tests/test_m5_service.py#L573)）
- **种类与所属**：方法，属于类 `DuplicateCommandCase`（[DuplicateCommandCase](test_m5_service.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：same command id different body conflicts；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`assertEqual`、`dict`、`assertFalse`、`len`、`get`、`events_of`、`assertTrue`


<a id="fn-35"></a>
### `ControlPolicyCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:594`（[查看源码](../../../../tests/test_m5_service.py#L594)）
- **种类与所属**：方法，属于类 `ControlPolicyCase`（[ControlPolicyCase](test_m5_service.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-36"></a>
### `ControlPolicyCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:598`（[查看源码](../../../../tests/test_m5_service.py#L598)）
- **种类与所属**：方法，属于类 `ControlPolicyCase`（[ControlPolicyCase](test_m5_service.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-37"></a>
### `ControlPolicyCase.test_target_busy_conflicts`

- **定义**：`def test_target_busy_conflicts(self)`
- **定义位置**：`tests/test_m5_service.py:601`（[查看源码](../../../../tests/test_m5_service.py#L601)）
- **种类与所属**：方法，属于类 `ControlPolicyCase`（[ControlPolicyCase](test_m5_service.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：target busy conflicts；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`execute`、`assertFalse`、`assertEqual`、`len`、`get`


<a id="fn-38"></a>
### `ControlPolicyCase.test_dry_run_needs_no_approval_and_does_not_execute`

- **定义**：`def test_dry_run_needs_no_approval_and_does_not_execute(self)`
- **定义位置**：`tests/test_m5_service.py:615`（[查看源码](../../../../tests/test_m5_service.py#L615)）
- **种类与所属**：方法，属于类 `ControlPolicyCase`（[ControlPolicyCase](test_m5_service.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：dry run needs no approval and does not execute；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`assertTrue`、`assertEqual`、`assertIn`、`len`、`approval_rows`


<a id="fn-39"></a>
### `ControlPolicyCase.test_dry_run_still_checks_revision`

- **定义**：`def test_dry_run_still_checks_revision(self)`
- **定义位置**：`tests/test_m5_service.py:630`（[查看源码](../../../../tests/test_m5_service.py#L630)）
- **种类与所属**：方法，属于类 `ControlPolicyCase`（[ControlPolicyCase](test_m5_service.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：dry run still checks revision；调用 request、write_text、propose
- **主要调用**：`request`、`write_text`、`propose`、`assertFalse`、`assertEqual`、`get`


<a id="fn-40"></a>
### `ControlPolicyCase.test_dry_run_preview_is_the_diff`

- **定义**：`def test_dry_run_preview_is_the_diff(self)`
- **定义位置**：`tests/test_m5_service.py:640`（[查看源码](../../../../tests/test_m5_service.py#L640)）
- **种类与所属**：方法，属于类 `ControlPolicyCase`（[ControlPolicyCase](test_m5_service.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：dry run preview is the diff；调用 request、propose、assertEqual
- **主要调用**：`request`、`propose`、`assertEqual`、`assertIn`、`read_text`


<a id="fn-41"></a>
### `ControlPolicyCase.test_run_validate_on_broken_package_fails_command`

- **定义**：`def test_run_validate_on_broken_package_fails_command(self)`
- **定义位置**：`tests/test_m5_service.py:658`（[查看源码](../../../../tests/test_m5_service.py#L658)）
- **种类与所属**：方法，属于类 `ControlPolicyCase`（[ControlPolicyCase](test_m5_service.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：findings 非空 → 抛 PlatformError → 命令置 failed。
- **主要调用**：`join`、`copytree`、`request`、`propose`、`assertFalse`、`assertEqual`、`get`、`events_of`、`len`、`assertTrue`

<details><summary>docstring / 说明原文</summary>

```text
findings 非空 → 抛 PlatformError → 命令置 failed。
```
</details>


<a id="fn-42"></a>
### `ControlPolicyCase.test_real_run_start_executor_creates_a_run`

- **定义**：`def test_real_run_start_executor_creates_a_run(self)`
- **定义位置**：`tests/test_m5_service.py:682`（[查看源码](../../../../tests/test_m5_service.py#L682)）
- **种类与所属**：方法，属于类 `ControlPolicyCase`（[ControlPolicyCase](test_m5_service.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：真的 run.start 执行器：起后台线程建出 run（max_stages=0，不起 harness）。
- **主要调用**：`request`、`propose`、`assertEqual`、`approve`、`dict`、`execute`、`assertTrue`、`startswith`、`StateStore`、`time`、`get_run`、`sleep`

<details><summary>docstring / 说明原文</summary>

```text
真的 run.start 执行器：起后台线程建出 run（max_stages=0，不起 harness）。
```
</details>


<a id="fn-43"></a>
### `ControlPolicyCase.test_l1_auto_approved_without_approvals_row`

- **定义**：`def test_l1_auto_approved_without_approvals_row(self)`
- **定义位置**：`tests/test_m5_service.py:718`（[查看源码](../../../../tests/test_m5_service.py#L718)）
- **种类与所属**：方法，属于类 `ControlPolicyCase`（[ControlPolicyCase](test_m5_service.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：l1 auto approved without approvals row；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`assertTrue`、`assertEqual`、`len`、`approval_rows`、`events_of`


<a id="fn-44"></a>
### `CancelCommandCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:745`（[查看源码](../../../../tests/test_m5_service.py#L745)）
- **种类与所属**：方法，属于类 `CancelCommandCase`（[CancelCommandCase](test_m5_service.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-45"></a>
### `CancelCommandCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:749`（[查看源码](../../../../tests/test_m5_service.py#L749)）
- **种类与所属**：方法，属于类 `CancelCommandCase`（[CancelCommandCase](test_m5_service.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-46"></a>
### `CancelCommandCase.test_proposed_command_can_be_cancelled`

- **定义**：`def test_proposed_command_can_be_cancelled(self)`
- **定义位置**：`tests/test_m5_service.py:752`（[查看源码](../../../../tests/test_m5_service.py#L752)）
- **种类与所属**：方法，属于类 `CancelCommandCase`（[CancelCommandCase](test_m5_service.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：proposed command can be cancelled；调用 request、propose、cancel_command
- **主要调用**：`request`、`propose`、`cancel_command`、`dict`、`assertTrue`、`assertEqual`、`get`、`events_of`、`len`


<a id="fn-47"></a>
### `CancelCommandCase.test_approved_command_can_be_cancelled`

- **定义**：`def test_approved_command_can_be_cancelled(self)`
- **定义位置**：`tests/test_m5_service.py:762`（[查看源码](../../../../tests/test_m5_service.py#L762)）
- **种类与所属**：方法，属于类 `CancelCommandCase`（[CancelCommandCase](test_m5_service.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：approved command can be cancelled；调用 request、propose、approve
- **主要调用**：`request`、`propose`、`approve`、`dict`、`cancel_command`、`assertTrue`、`assertEqual`、`get`


<a id="fn-48"></a>
### `CancelCommandCase.test_executing_command_cannot_be_cancelled`

- **定义**：`def test_executing_command_cannot_be_cancelled(self)`
- **定义位置**：`tests/test_m5_service.py:771`（[查看源码](../../../../tests/test_m5_service.py#L771)）
- **种类与所属**：方法，属于类 `CancelCommandCase`（[CancelCommandCase](test_m5_service.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：executing command cannot be cancelled；调用 request、propose、transaction
- **主要调用**：`request`、`propose`、`transaction`、`execute`、`cancel_command`、`dict`、`assertFalse`、`assertEqual`、`get`


<a id="fn-49"></a>
### `CancelCommandCase.test_terminal_command_is_returned_as_is`

- **定义**：`def test_terminal_command_is_returned_as_is(self)`
- **定义位置**：`tests/test_m5_service.py:785`（[查看源码](../../../../tests/test_m5_service.py#L785)）
- **种类与所属**：方法，属于类 `CancelCommandCase`（[CancelCommandCase](test_m5_service.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：terminal command is returned as is；调用 request、propose、cancel_command
- **主要调用**：`request`、`propose`、`cancel_command`、`dict`、`assertTrue`、`assertEqual`


<a id="fn-50"></a>
### `CancelCommandCase.test_unknown_command`

- **定义**：`def test_unknown_command(self)`
- **定义位置**：`tests/test_m5_service.py:793`（[查看源码](../../../../tests/test_m5_service.py#L793)）
- **种类与所属**：方法，属于类 `CancelCommandCase`（[CancelCommandCase](test_m5_service.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown command；调用 cancel_command、dict、assertFalse
- **主要调用**：`cancel_command`、`dict`、`assertFalse`、`assertEqual`


<a id="fn-51"></a>
### `ExecutorFailureCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:803`（[查看源码](../../../../tests/test_m5_service.py#L803)）
- **种类与所属**：方法，属于类 `ExecutorFailureCase`（[ExecutorFailureCase](test_m5_service.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-52"></a>
### `ExecutorFailureCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:807`（[查看源码](../../../../tests/test_m5_service.py#L807)）
- **种类与所属**：方法，属于类 `ExecutorFailureCase`（[ExecutorFailureCase](test_m5_service.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-53"></a>
### `ExecutorFailureCase.test_executor_error_fails_command`

- **定义**：`def test_executor_error_fails_command(self)`
- **定义位置**：`tests/test_m5_service.py:810`（[查看源码](../../../../tests/test_m5_service.py#L810)）
- **种类与所属**：方法，属于类 `ExecutorFailureCase`（[ExecutorFailureCase](test_m5_service.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：executor error fails command；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`execute`、`assertFalse`、`assertEqual`、`get`、`events_of`、`len`


<a id="fn-54"></a>
### `ExecutorFailureCase.test_executor_error_fails_command.<locals>.boom`

- **定义**：`def boom(command, context)`
- **定义位置**：`tests/test_m5_service.py:811`（[查看源码](../../../../tests/test_m5_service.py#L811)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `PlatformError`）
- **主要调用**：`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-55"></a>
### `ExecutorFailureCase.test_unexpected_error_fails_command`

- **定义**：`def test_unexpected_error_fails_command(self)`
- **定义位置**：`tests/test_m5_service.py:832`（[查看源码](../../../../tests/test_m5_service.py#L832)）
- **种类与所属**：方法，属于类 `ExecutorFailureCase`（[ExecutorFailureCase](test_m5_service.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unexpected error fails command；调用 stub、request、propose
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`execute`、`assertFalse`、`assertEqual`、`get`、`events_of`


<a id="fn-56"></a>
### `ExecutorFailureCase.test_unexpected_error_fails_command.<locals>.boom`

- **定义**：`def boom(command, context)`
- **定义位置**：`tests/test_m5_service.py:833`（[查看源码](../../../../tests/test_m5_service.py#L833)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `RuntimeError`）
- **主要调用**：`RuntimeError`
- **可能抛出**：`RuntimeError`


<a id="fn-57"></a>
### `RunCancelCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:852`（[查看源码](../../../../tests/test_m5_service.py#L852)）
- **种类与所属**：方法，属于类 `RunCancelCase`（[RunCancelCase](test_m5_service.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-58"></a>
### `RunCancelCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:856`（[查看源码](../../../../tests/test_m5_service.py#L856)）
- **种类与所属**：方法，属于类 `RunCancelCase`（[RunCancelCase](test_m5_service.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-59"></a>
### `RunCancelCase.test_uncomputable_revision_leaves_command_in_terminal_state`

- **定义**：`def test_uncomputable_revision_leaves_command_in_terminal_state(self)`
- **定义位置**：`tests/test_m5_service.py:859`（[查看源码](../../../../tests/test_m5_service.py#L859)）
- **种类与所属**：方法，属于类 `RunCancelCase`（[RunCancelCase](test_m5_service.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：重算 revision 失败（目标不存在）：命令必须落到终态，不许停在 approved。
- **主要调用**：`stub`、`request`、`propose`、`approve`、`dict`、`execute`、`assertFalse`、`assertEqual`、`get`、`len`、`assertIn`

<details><summary>docstring / 说明原文</summary>

```text
重算 revision 失败（目标不存在）：命令必须落到终态，不许停在 approved。
```
</details>


<a id="fn-60"></a>
### `RunCancelCase.test_run_cancel_only_registers_request`

- **定义**：`def test_run_cancel_only_registers_request(self)`
- **定义位置**：`tests/test_m5_service.py:880`（[查看源码](../../../../tests/test_m5_service.py#L880)）
- **种类与所属**：方法，属于类 `RunCancelCase`（[RunCancelCase](test_m5_service.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：run cancel only registers request；调用 make_run、request、propose
- **主要调用**：`make_run`、`request`、`propose`、`approve`、`dict`、`execute`、`assertTrue`、`assertEqual`、`run_control_row`、`assertIsNotNone`、`events_of`、`len`


<a id="fn-61"></a>
### `RunCancelCase.test_request_cancel_is_idempotent`

- **定义**：`def test_request_cancel_is_idempotent(self)`
- **定义位置**：`tests/test_m5_service.py:907`（[查看源码](../../../../tests/test_m5_service.py#L907)）
- **种类与所属**：方法，属于类 `RunCancelCase`（[RunCancelCase](test_m5_service.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：request cancel is idempotent；调用 make_run、request_cancel、assertEqual
- **主要调用**：`make_run`、`request_cancel`、`assertEqual`、`len`、`events_of`


<a id="fn-62"></a>
### `BindingExecutorCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:921`（[查看源码](../../../../tests/test_m5_service.py#L921)）
- **种类与所属**：方法，属于类 `BindingExecutorCase`（[BindingExecutorCase](test_m5_service.py.md#cls-8)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-63"></a>
### `BindingExecutorCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:925`（[查看源码](../../../../tests/test_m5_service.py#L925)）
- **种类与所属**：方法，属于类 `BindingExecutorCase`（[BindingExecutorCase](test_m5_service.py.md#cls-8)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-64"></a>
### `BindingExecutorCase.test_propose_update_does_not_write`

- **定义**：`def test_propose_update_does_not_write(self)`
- **定义位置**：`tests/test_m5_service.py:928`（[查看源码](../../../../tests/test_m5_service.py#L928)）
- **种类与所属**：方法，属于类 `BindingExecutorCase`（[BindingExecutorCase](test_m5_service.py.md#cls-8)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：propose update does not write；调用 request、propose、assertEqual
- **主要调用**：`request`、`propose`、`assertEqual`、`assertIn`、`assertTrue`、`startswith`、`read_text`


<a id="fn-65"></a>
### `BindingExecutorCase.test_apply_update_writes_backup_and_new_text`

- **定义**：`def test_apply_update_writes_backup_and_new_text(self)`
- **定义位置**：`tests/test_m5_service.py:945`（[查看源码](../../../../tests/test_m5_service.py#L945)）
- **种类与所属**：方法，属于类 `BindingExecutorCase`（[BindingExecutorCase](test_m5_service.py.md#cls-8)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：apply update writes backup and new text；调用 request、propose、approve
- **主要调用**：`request`、`propose`、`approve`、`dict`、`execute`、`assertTrue`、`assertEqual`、`read_text`


<a id="fn-66"></a>
### `BindingExecutorCase.test_apply_update_rejects_unparsable_text_without_writing`

- **定义**：`def test_apply_update_rejects_unparsable_text_without_writing(self)`
- **定义位置**：`tests/test_m5_service.py:961`（[查看源码](../../../../tests/test_m5_service.py#L961)）
- **种类与所属**：方法，属于类 `BindingExecutorCase`（[BindingExecutorCase](test_m5_service.py.md#cls-8)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：apply update rejects unparsable text without writing；调用 request、propose、approve
- **主要调用**：`request`、`propose`、`approve`、`dict`、`execute`、`assertFalse`、`assertEqual`、`read_text`、`exists`


<a id="fn-67"></a>
### `RunnerCancelCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:981`（[查看源码](../../../../tests/test_m5_service.py#L981)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`copytree`、`write_text`）
- **主要调用**：`mkdtemp`、`join`、`copytree`、`write_text`、`makedirs`


<a id="fn-68"></a>
### `RunnerCancelCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:992`（[查看源码](../../../../tests/test_m5_service.py#L992)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-69"></a>
### `RunnerCancelCase.open_store`

- **定义**：`def open_store(self)`
- **定义位置**：`tests/test_m5_service.py:997`（[查看源码](../../../../tests/test_m5_service.py#L997)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `EventStore()`
- **作用**：打开 store（主要调用 `EventStore`；返回 EventStore()）
- **主要调用**：`EventStore`


<a id="fn-70"></a>
### `RunnerCancelCase.request_cancel`

- **定义**：`def request_cancel(self, run_id, reason = '验收')`
- **定义位置**：`tests/test_m5_service.py:1000`（[查看源码](../../../../tests/test_m5_service.py#L1000)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `reason` | — | `'验收'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `request_cancel()`
- **作用**：方法 request cancel（主要调用 `open_store`、`request_cancel`、`close`；返回 request_cancel()）
- **主要调用**：`open_store`、`request_cancel`、`close`


<a id="fn-71"></a>
### `RunnerCancelCase.run_workflow`

- **定义**：`def run_workflow(self, **overrides)`
- **定义位置**：`tests/test_m5_service.py:1007`（[查看源码](../../../../tests/test_m5_service.py#L1007)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**overrides` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `run_workflow()`
- **作用**：运行 workflow（主要调用 `update`、`run_workflow`；返回 run_workflow()）
- **主要调用**：`update`、`run_workflow`


<a id="fn-72"></a>
### `RunnerCancelCase.events_of`

- **定义**：`def events_of(self, type_name)`
- **定义位置**：`tests/test_m5_service.py:1018`（[查看源码](../../../../tests/test_m5_service.py#L1018)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type_name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 events of（主要调用 `open_store`、`read`、`close`；返回 list/生成器）
- **主要调用**：`open_store`、`read`、`close`


<a id="fn-73"></a>
### `RunnerCancelCase.test_old_data_dir_without_run_control_table`

- **定义**：`def test_old_data_dir_without_run_control_table(self)`
- **定义位置**：`tests/test_m5_service.py:1027`（[查看源码](../../../../tests/test_m5_service.py#L1027)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：老数据目录没有 run_control 表：不许抛异常。
- **主要调用**：`open_store`、`_cancel_requested`、`close`、`assertFalse`、`assertIsNone`

<details><summary>docstring / 说明原文</summary>

```text
老数据目录没有 run_control 表：不许抛异常。
```
</details>


<a id="fn-74"></a>
### `RunnerCancelCase.test_cancel_requested_is_read_from_run_control`

- **定义**：`def test_cancel_requested_is_read_from_run_control(self)`
- **定义位置**：`tests/test_m5_service.py:1037`（[查看源码](../../../../tests/test_m5_service.py#L1037)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：cancel requested is read from run control；调用 request_cancel、open_store、_cancel_requested
- **主要调用**：`request_cancel`、`open_store`、`_cancel_requested`、`close`、`assertTrue`、`assertEqual`


<a id="fn-75"></a>
### `RunnerCancelCase.test_poller_calls_session_cancel_once`

- **定义**：`def test_poller_calls_session_cancel_once(self)`
- **定义位置**：`tests/test_m5_service.py:1047`（[查看源码](../../../../tests/test_m5_service.py#L1047)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：poller calls session cancel once；调用 request_cancel、open_store、_CancelPoller
- **主要调用**：`request_cancel`、`open_store`、`_CancelPoller`、`FakeSession`、`start`、`time`、`sleep`、`stop`、`close`、`assertEqual`、`len`、`assertTrue`


<a id="fn-76"></a>
### `RunnerCancelCase.test_poller_calls_session_cancel_once.<locals>.FakeSession.cancel`

- **定义**：`def cancel(self)`
- **定义位置**：`tests/test_m5_service.py:1052`（[查看源码](../../../../tests/test_m5_service.py#L1052)）
- **种类与所属**：方法，属于类 `RunnerCancelCase.test_poller_calls_session_cancel_once.<locals>.FakeSession`（[RunnerCancelCase.test_poller_calls_session_cancel_once.<locals>.FakeSession](test_m5_service.py.md#cls-10)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 cancel（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-77"></a>
### `RunnerCancelCase.test_poller_does_nothing_without_request`

- **定义**：`def test_poller_does_nothing_without_request(self)`
- **定义位置**：`tests/test_m5_service.py:1071`（[查看源码](../../../../tests/test_m5_service.py#L1071)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：poller does nothing without request；调用 open_store、_CancelPoller、FakeSession
- **主要调用**：`open_store`、`_CancelPoller`、`FakeSession`、`start`、`sleep`、`stop`、`close`、`assertEqual`、`assertFalse`


<a id="fn-78"></a>
### `RunnerCancelCase.test_poller_does_nothing_without_request.<locals>.FakeSession.cancel`

- **定义**：`def cancel(self)`
- **定义位置**：`tests/test_m5_service.py:1075`（[查看源码](../../../../tests/test_m5_service.py#L1075)）
- **种类与所属**：方法，属于类 `RunnerCancelCase.test_poller_does_nothing_without_request.<locals>.FakeSession`（[RunnerCancelCase.test_poller_does_nothing_without_request.<locals>.FakeSession](test_m5_service.py.md#cls-11)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 cancel（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-79"></a>
### `RunnerCancelCase.test_stage_is_not_dispatched_when_cancel_requested`

- **定义**：`def test_stage_is_not_dispatched_when_cancel_requested(self)`
- **定义位置**：`tests/test_m5_service.py:1091`（[查看源码](../../../../tests/test_m5_service.py#L1091)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：阶段开始前读到取消：这个阶段不派发，run 走 cancelling → cancelled。
- **主要调用**：`request_cancel`、`run_workflow`、`assertEqual`、`len`、`events_of`、`get`、`assertTrue`

<details><summary>docstring / 说明原文</summary>

```text
阶段开始前读到取消：这个阶段不派发，run 走 cancelling → cancelled。
```
</details>


<a id="fn-80"></a>
### `RunnerCancelCase.test_cancel_not_effective_cancels_run_and_leaves_event`

- **定义**：`def test_cancel_not_effective_cancels_run_and_leaves_event(self)`
- **定义位置**：`tests/test_m5_service.py:1107`（[查看源码](../../../../tests/test_m5_service.py#L1107)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：这一轮仍以 completed 结束 → 落 run.cancel_not_effective，
- **主要调用**：`run_workflow`、`assertEqual`、`len`、`events_of`、`assertTrue`、`get`、`assertIn`

<details><summary>docstring / 说明原文</summary>

```text
这一轮仍以 completed 结束 → 落 run.cancel_not_effective，
run 走 cancelling → cancelled，不再派发后续阶段。
```
</details>


<a id="fn-81"></a>
### `RunnerCancelCase.test_cancel_not_effective_cancels_run_and_leaves_event.<locals>.fake_stage`

- **定义**：`def fake_stage(**kwargs)`
- **定义位置**：`tests/test_m5_service.py:1111`（[查看源码](../../../../tests/test_m5_service.py#L1111)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 fake stage（主要调用 `request_cancel`、`new_id`；返回 dict）
- **主要调用**：`request_cancel`、`new_id`


<a id="fn-82"></a>
### `RunnerCancelCase.test_attempt_reports_cancel_not_effective_flag`

- **定义**：`def test_attempt_reports_cancel_not_effective_flag(self)`
- **定义位置**：`tests/test_m5_service.py:1154`（[查看源码](../../../../tests/test_m5_service.py#L1154)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：工头把"取消未生效"这个结论传给上层（不再派发后续阶段）。
- **主要调用**：`run_workflow`、`assertEqual`、`len`、`get`、`events_of`、`assertIn`

<details><summary>docstring / 说明原文</summary>

```text
工头把"取消未生效"这个结论传给上层（不再派发后续阶段）。
```
</details>


<a id="fn-83"></a>
### `RunnerCancelCase.test_attempt_reports_cancel_not_effective_flag.<locals>.fake_stage`

- **定义**：`def fake_stage(**kwargs)`
- **定义位置**：`tests/test_m5_service.py:1157`（[查看源码](../../../../tests/test_m5_service.py#L1157)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 fake stage（主要调用 `new_id`；返回 dict）
- **主要调用**：`new_id`


<a id="fn-84"></a>
### `RunnerCancelCase.test_turn_cancelled_cancels_attempt_stage_and_run`

- **定义**：`def test_turn_cancelled_cancels_attempt_stage_and_run(self)`
- **定义位置**：`tests/test_m5_service.py:1189`（[查看源码](../../../../tests/test_m5_service.py#L1189)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：取消生效：这一轮以 cancelled 结束 → Attempt 走 cancelling → ended，
- **主要调用**：`join`、`makedirs`、`open`、`write`、`lstrip`、`chmod`、`get`、`run_workflow`、`assertEqual`、`len`、`open_store`、`StateStore`

<details><summary>docstring / 说明原文</summary>

```text
取消生效：这一轮以 cancelled 结束 → Attempt 走 cancelling → ended，
Stage 置 cancelled，Run 走 cancelling → cancelled。

用一个假 harness（不跑真实 Kimi）：session/prompt 直接回
stopReason=cancelled。
```
</details>


<a id="fn-85"></a>
### `RunnerCancelCase.test_run_id_parameter_is_used`

- **定义**：`def test_run_id_parameter_is_used(self)`
- **定义位置**：`tests/test_m5_service.py:1229`（[查看源码](../../../../tests/test_m5_service.py#L1229)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：run id parameter is used；调用 run_workflow、assertEqual、open_store
- **主要调用**：`run_workflow`、`assertEqual`、`open_store`、`StateStore`、`close`


<a id="fn-86"></a>
### `RunnerCancelCase.test_run_id_none_generates_one`

- **定义**：`def test_run_id_none_generates_one(self)`
- **定义位置**：`tests/test_m5_service.py:1239`（[查看源码](../../../../tests/test_m5_service.py#L1239)）
- **种类与所属**：方法，属于类 `RunnerCancelCase`（[RunnerCancelCase](test_m5_service.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：run id none generates one；调用 run_workflow、assertTrue、startswith
- **主要调用**：`run_workflow`、`assertTrue`、`startswith`、`assertNotEqual`


<a id="fn-87"></a>
### `HttpServiceCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:1249`（[查看源码](../../../../tests/test_m5_service.py#L1249)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`、`ControlPlaneServer`、`Thread`）
- **主要调用**：`mkdtemp`、`Fixture`、`ControlPlaneServer`、`Thread`、`start`


<a id="fn-88"></a>
### `HttpServiceCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:1257`（[查看源码](../../../../tests/test_m5_service.py#L1257)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `shutdown`、`server_close`、`close`）
- **主要调用**：`shutdown`、`server_close`、`close`


<a id="fn-89"></a>
### `HttpServiceCase.url`

- **定义**：`def url(self, path)`
- **定义位置**：`tests/test_m5_service.py:1265`（[查看源码](../../../../tests/test_m5_service.py#L1265)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：方法 url（返回 表达式）


<a id="fn-90"></a>
### `HttpServiceCase.post`

- **定义**：`def post(self, path, payload)`
- **定义位置**：`tests/test_m5_service.py:1268`（[查看源码](../../../../tests/test_m5_service.py#L1268)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：方法 post（主要调用 `dumps`、`Request`、`url`、`urlopen`；返回 tuple）
- **主要调用**：`dumps`、`Request`、`url`、`urlopen`、`loads`、`read`


<a id="fn-91"></a>
### `HttpServiceCase.get`

- **定义**：`def get(self, path)`
- **定义位置**：`tests/test_m5_service.py:1283`（[查看源码](../../../../tests/test_m5_service.py#L1283)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：方法 get（主要调用 `urlopen`、`url`、`loads`、`read`；返回 tuple）
- **主要调用**：`urlopen`、`url`、`loads`、`read`


<a id="fn-92"></a>
### `HttpServiceCase.test_binds_loopback_only`

- **定义**：`def test_binds_loopback_only(self)`
- **定义位置**：`tests/test_m5_service.py:1294`（[查看源码](../../../../tests/test_m5_service.py#L1294)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：binds loopback only；调用 assertEqual、socket、settimeout
- **主要调用**：`assertEqual`、`socket`、`settimeout`、`connect`、`close`


<a id="fn-93"></a>
### `HttpServiceCase.test_health`

- **定义**：`def test_health(self)`
- **定义位置**：`tests/test_m5_service.py:1304`（[查看源码](../../../../tests/test_m5_service.py#L1304)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：health；调用 get、assertEqual、assertTrue
- **主要调用**：`get`、`assertEqual`、`assertTrue`


<a id="fn-94"></a>
### `HttpServiceCase.test_propose_over_http`

- **定义**：`def test_propose_over_http(self)`
- **定义位置**：`tests/test_m5_service.py:1310`（[查看源码](../../../../tests/test_m5_service.py#L1310)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：propose over http；调用 request、post、assertEqual
- **主要调用**：`request`、`post`、`assertEqual`、`get`


<a id="fn-95"></a>
### `HttpServiceCase.test_write_endpoint_requires_actor`

- **定义**：`def test_write_endpoint_requires_actor(self)`
- **定义位置**：`tests/test_m5_service.py:1323`（[查看源码](../../../../tests/test_m5_service.py#L1323)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：write endpoint requires actor；调用 post、request、assertEqual
- **主要调用**：`post`、`request`、`assertEqual`


<a id="fn-96"></a>
### `HttpServiceCase.test_body_too_large_is_413`

- **定义**：`def test_body_too_large_is_413(self)`
- **定义位置**：`tests/test_m5_service.py:1328`（[查看源码](../../../../tests/test_m5_service.py#L1328)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：body too large is 413；调用 post、assertEqual
- **主要调用**：`post`、`assertEqual`


<a id="fn-97"></a>
### `HttpServiceCase.test_assistant_approve_is_403`

- **定义**：`def test_assistant_approve_is_403(self)`
- **定义位置**：`tests/test_m5_service.py:1340`（[查看源码](../../../../tests/test_m5_service.py#L1340)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：assistant approve is 403；调用 request、propose、post
- **主要调用**：`request`、`propose`、`post`、`assertEqual`、`events_of`、`len`


<a id="fn-98"></a>
### `HttpServiceCase.test_reject_over_http`

- **定义**：`def test_reject_over_http(self)`
- **定义位置**：`tests/test_m5_service.py:1354`（[查看源码](../../../../tests/test_m5_service.py#L1354)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：reject over http；调用 request、propose、post
- **主要调用**：`request`、`propose`、`post`、`assertEqual`


<a id="fn-99"></a>
### `HttpServiceCase.test_cancel_over_http`

- **定义**：`def test_cancel_over_http(self)`
- **定义位置**：`tests/test_m5_service.py:1365`（[查看源码](../../../../tests/test_m5_service.py#L1365)）
- **种类与所属**：方法，属于类 `HttpServiceCase`（[HttpServiceCase](test_m5_service.py.md#cls-12)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：cancel over http；调用 request、propose、post
- **主要调用**：`request`、`propose`、`post`、`assertEqual`


<a id="fn-100"></a>
### `CliCommandCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_service.py:1380`（[查看源码](../../../../tests/test_m5_service.py#L1380)）
- **种类与所属**：方法，属于类 `CliCommandCase`（[CliCommandCase](test_m5_service.py.md#cls-13)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`Fixture`）
- **主要调用**：`mkdtemp`、`join`、`Fixture`


<a id="fn-101"></a>
### `CliCommandCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_service.py:1385`（[查看源码](../../../../tests/test_m5_service.py#L1385)）
- **种类与所属**：方法，属于类 `CliCommandCase`（[CliCommandCase](test_m5_service.py.md#cls-13)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-102"></a>
### `CliCommandCase.cli`

- **定义**：`def cli(self, *args)`
- **定义位置**：`tests/test_m5_service.py:1388`（[查看源码](../../../../tests/test_m5_service.py#L1388)）
- **种类与所属**：方法，属于类 `CliCommandCase`（[CliCommandCase](test_m5_service.py.md#cls-13)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `run()`
- **作用**：方法 cli（主要调用 `run`、`join`、`list`；返回 run()）
- **主要调用**：`run`、`join`、`list`


<a id="fn-103"></a>
### `CliCommandCase.test_serve_refuses_non_loopback_host`

- **定义**：`def test_serve_refuses_non_loopback_host(self)`
- **定义位置**：`tests/test_m5_service.py:1396`（[查看源码](../../../../tests/test_m5_service.py#L1396)）
- **种类与所属**：方法，属于类 `CliCommandCase`（[CliCommandCase](test_m5_service.py.md#cls-13)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：serve refuses non loopback host；调用 cli、assertNotEqual、assertIn
- **主要调用**：`cli`、`assertNotEqual`、`assertIn`


<a id="fn-104"></a>
### `CliCommandCase.test_serve_binds_loopback`

- **定义**：`def test_serve_binds_loopback(self)`
- **定义位置**：`tests/test_m5_service.py:1403`（[查看源码](../../../../tests/test_m5_service.py#L1403)）
- **种类与所属**：方法，属于类 `CliCommandCase`（[CliCommandCase](test_m5_service.py.md#cls-13)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：serve binds loopback；调用 socket、bind、getsockname
- **主要调用**：`socket`、`bind`、`getsockname`、`close`、`Popen`、`join`、`str`、`readline`、`assertTrue`、`loads`、`assertEqual`、`settimeout`


<a id="fn-105"></a>
### `CliCommandCase.test_approve_over_cli`

- **定义**：`def test_approve_over_cli(self)`
- **定义位置**：`tests/test_m5_service.py:1457`（[查看源码](../../../../tests/test_m5_service.py#L1457)）
- **种类与所属**：方法，属于类 `CliCommandCase`（[CliCommandCase](test_m5_service.py.md#cls-13)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：approve over cli；调用 request、propose、cli
- **主要调用**：`request`、`propose`、`cli`、`assertEqual`、`loads`、`get`


<a id="fn-106"></a>
### `CliCommandCase.test_propose_and_status_over_cli`

- **定义**：`def test_propose_and_status_over_cli(self)`
- **定义位置**：`tests/test_m5_service.py:1478`（[查看源码](../../../../tests/test_m5_service.py#L1478)）
- **种类与所属**：方法，属于类 `CliCommandCase`（[CliCommandCase](test_m5_service.py.md#cls-13)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：propose and status over cli；调用 request、join、open
- **主要调用**：`request`、`join`、`open`、`dump`、`cli`、`assertEqual`、`loads`、`assertTrue`
