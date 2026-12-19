# `tests/test_m5_approvals.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m5_approvals.py) · 行数 726 · 类 3 · 函数/方法 59

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m5_approvals.py`
- **语言/类型**：python
- **行数**：726
- **模块用途**：审批与 revision 验收测试（M5 契约第 5、6、9、13.3、13.8 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
审批与 revision 验收测试（M5 契约第 5、6、9、13.3、13.8 节）。

运行：python3 tests/test_m5_approvals.py

所有产物都落在临时目录，不往工作区里写运行产物。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sqlite3`、`sys`、`tempfile`、`unittest`、`datetime`、`flowpkg`、`control.approvals`、`control.commands`、`control.revision`、`core.errors`、`core.events`、`runner.artifacts`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 19 |
| `REVISION` | — | `'sha256:' + 'b' * 64` | 31 |
| `PLATFORM_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 32 |
| `HUMAN` | — | `{'type': 'human', 'id': 'alice'}` | 33 |
| `ASSISTANT` | — | `{'type': 'assistant', 'id': 'assistant:helper'}` | 34 |

## 类与继承

<a id="cls-0"></a>
### `Fixture`

- **定义位置**：`tests/test_m5_approvals.py:53`（[查看源码](../../../../tests/test_m5_approvals.py#L53)）
- **继承自**：`object`
- **所属文件**：[`tests/test_m5_approvals.py`](test_m5_approvals.py.md)
- **作用**：一个不跑 harness 的 run：一个 stage、一个 attempt、一个产物、一条门禁事件。
- **方法**（5）：`__init__`、`close`、`event_types`、`events_of`、`artifact_meta_path`

<details><summary>docstring / 说明原文</summary>

```text
一个不跑 harness 的 run：一个 stage、一个 attempt、一个产物、一条门禁事件。
```
</details>


<a id="cls-1"></a>
### `RevisionCase`

- **定义位置**：`tests/test_m5_approvals.py:142`（[查看源码](../../../../tests/test_m5_approvals.py#L142)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_approvals.py`](test_m5_approvals.py.md)
- **作用**：revision 是对目标当前状态取的指纹（契约第 6 节与 13.3 节）。
- **方法**（21）：`setUp`、`tearDown`、`test_same_state_gives_same_revision`、`test_fingerprint_ignores_key_order`、`test_revision_is_read_only`、`test_stage_revision_differs_from_run_revision`、`test_artifact_sha256_change_changes_revision`、`test_new_artifact_changes_revision`、`test_deleted_artifact_changes_revision`、`test_new_attempt_changes_revision`、`test_gate_verdict_change_changes_revision`、`test_run_state_change_changes_revision`、`test_binding_file_change_changes_revision`、`test_workflow_package_change_changes_workflow_revision`、`test_missing_run_raises`、`test_missing_stage_raises`、`test_missing_binding_file_raises`、`test_binding_sha256_unknown_and_missing_are_different`、`test_binding_loaded_source_path_key_is_understood`、`test_current_dispatches_by_kind`、`test_current_rejects_unknown_kind`

<details><summary>docstring / 说明原文</summary>

```text
revision 是对目标当前状态取的指纹（契约第 6 节与 13.3 节）。
```
</details>


<a id="cls-2"></a>
### `ApprovalCase`

- **定义位置**：`tests/test_m5_approvals.py:357`（[查看源码](../../../../tests/test_m5_approvals.py#L357)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_approvals.py`](test_m5_approvals.py.md)
- **作用**：审批的绑定、一次性、过期、身份与自批（契约第 5 节与 13.8 节）。
- **方法**（32）：`setUp`、`tearDown`、`propose`、`pending_for`、`test_request_creates_pending_row_without_events`、`test_request_is_idempotent`、`test_request_rejects_bad_ttl`、`test_request_rejects_non_l2`、`test_request_rejects_non_proposed_command`、`test_human_approve_grants_and_logs_two_events`、`test_approval_event_payload_shape`、`test_command_event_payload_carries_to_state`、`test_assistant_approve_is_denied_and_keeps_state`、`test_self_approval_is_refused`、`test_repeat_approve_is_already_decided`、`test_approve_unknown_approval_is_not_found`、`test_action_hash_mismatch_keeps_approval_pending`、`test_approve_on_decided_command_is_already_decided`、`test_reject_path`、`test_assistant_reject_is_denied`、`test_mark_used_is_one_shot`、`test_mark_used_requires_granted`、`test_expired_approval_expires_command`、`test_expire_due_batch`、`test_expire_due_skips_fresh_approvals`、`test_check_on_granted_approval`、`test_check_without_approval`、`test_check_with_other_command_approval_is_command_mismatch`、`test_check_on_pending_only_approval_is_no_approval`、`test_check_reports_expired`、`test_check_does_not_change_state_or_log_events`、`test_approver_is_redacted_on_disk`

<details><summary>docstring / 说明原文</summary>

```text
审批的绑定、一次性、过期、身份与自批（契约第 5 节与 13.8 节）。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `make_request`

- **定义**：`def make_request(**overrides)`
- **定义位置**：`tests/test_m5_approvals.py:37`（[查看源码](../../../../tests/test_m5_approvals.py#L37)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**overrides` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 request`
- **作用**：一份合法的 L2（run.start）请求。
- **主要调用**：`update`

<details><summary>docstring / 说明原文</summary>

```text
一份合法的 L2（run.start）请求。
```
</details>


<a id="fn-1"></a>
### `Fixture.__init__`

- **定义**：`def __init__(self, tmp)`
- **定义位置**：`tests/test_m5_approvals.py:56`（[查看源码](../../../../tests/test_m5_approvals.py#L56)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_approvals.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Fixture` 实例
- **主要调用**：`join`、`EventStore`、`StateStore`、`ArtifactStore`、`open`、`write`、`create_run`、`transition_run`、`create_stage`、`create_attempt`、`append`、`stage_area`


<a id="fn-2"></a>
### `Fixture.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/test_m5_approvals.py:123`（[查看源码](../../../../tests/test_m5_approvals.py#L123)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_approvals.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-3"></a>
### `Fixture.event_types`

- **定义**：`def event_types(self)`
- **定义位置**：`tests/test_m5_approvals.py:132`（[查看源码](../../../../tests/test_m5_approvals.py#L132)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_approvals.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 event types（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-4"></a>
### `Fixture.events_of`

- **定义**：`def events_of(self, event_type)`
- **定义位置**：`tests/test_m5_approvals.py:135`（[查看源码](../../../../tests/test_m5_approvals.py#L135)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_approvals.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 events of（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-5"></a>
### `Fixture.artifact_meta_path`

- **定义**：`def artifact_meta_path(self, artifact)`
- **定义位置**：`tests/test_m5_approvals.py:138`（[查看源码](../../../../tests/test_m5_approvals.py#L138)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m5_approvals.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：方法 artifact meta path（主要调用 `join`；返回 join()）
- **主要调用**：`join`


<a id="fn-6"></a>
### `RevisionCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_approvals.py:145`（[查看源码](../../../../tests/test_m5_approvals.py#L145)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-7"></a>
### `RevisionCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_approvals.py:149`（[查看源码](../../../../tests/test_m5_approvals.py#L149)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-8"></a>
### `RevisionCase.test_same_state_gives_same_revision`

- **定义**：`def test_same_state_gives_same_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:154`（[查看源码](../../../../tests/test_m5_approvals.py#L154)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：same state gives same revision；调用 run_revision、assertEqual、assertTrue
- **主要调用**：`run_revision`、`assertEqual`、`assertTrue`、`startswith`、`len`


<a id="fn-9"></a>
### `RevisionCase.test_fingerprint_ignores_key_order`

- **定义**：`def test_fingerprint_ignores_key_order(self)`
- **定义位置**：`tests/test_m5_approvals.py:161`（[查看源码](../../../../tests/test_m5_approvals.py#L161)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：fingerprint ignores key order；调用 assertEqual、_fingerprint
- **主要调用**：`assertEqual`、`_fingerprint`


<a id="fn-10"></a>
### `RevisionCase.test_revision_is_read_only`

- **定义**：`def test_revision_is_read_only(self)`
- **定义位置**：`tests/test_m5_approvals.py:167`（[查看源码](../../../../tests/test_m5_approvals.py#L167)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：revision is read only；调用 len、event_types、run_revision
- **主要调用**：`len`、`event_types`、`run_revision`、`stage_revision`、`binding_revision`、`assertEqual`


<a id="fn-11"></a>
### `RevisionCase.test_stage_revision_differs_from_run_revision`

- **定义**：`def test_stage_revision_differs_from_run_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:174`（[查看源码](../../../../tests/test_m5_approvals.py#L174)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：stage revision differs from run revision；调用 assertNotEqual、stage_revision、run_revision
- **主要调用**：`assertNotEqual`、`stage_revision`、`run_revision`


<a id="fn-12"></a>
### `RevisionCase.test_artifact_sha256_change_changes_revision`

- **定义**：`def test_artifact_sha256_change_changes_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:182`（[查看源码](../../../../tests/test_m5_approvals.py#L182)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：artifact sha256 change changes revision；调用 run_revision、artifact_meta_path、open
- **主要调用**：`run_revision`、`artifact_meta_path`、`open`、`load`、`dump`、`assertNotEqual`


<a id="fn-13"></a>
### `RevisionCase.test_new_artifact_changes_revision`

- **定义**：`def test_new_artifact_changes_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:193`（[查看源码](../../../../tests/test_m5_approvals.py#L193)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：new artifact changes revision；调用 run_revision、join、makedirs
- **主要调用**：`run_revision`、`join`、`makedirs`、`open`、`dump`、`assertNotEqual`


<a id="fn-14"></a>
### `RevisionCase.test_deleted_artifact_changes_revision`

- **定义**：`def test_deleted_artifact_changes_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:212`（[查看源码](../../../../tests/test_m5_approvals.py#L212)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：deleted artifact changes revision；调用 run_revision、rmtree、join
- **主要调用**：`run_revision`、`rmtree`、`join`、`assertNotEqual`


<a id="fn-15"></a>
### `RevisionCase.test_new_attempt_changes_revision`

- **定义**：`def test_new_attempt_changes_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:218`（[查看源码](../../../../tests/test_m5_approvals.py#L218)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：new attempt changes revision；调用 run_revision、transition_attempt、create_attempt
- **主要调用**：`run_revision`、`transition_attempt`、`create_attempt`、`assertNotEqual`


<a id="fn-16"></a>
### `RevisionCase.test_gate_verdict_change_changes_revision`

- **定义**：`def test_gate_verdict_change_changes_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:228`（[查看源码](../../../../tests/test_m5_approvals.py#L228)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gate verdict change changes revision；调用 run_revision、append、assertNotEqual
- **主要调用**：`run_revision`、`append`、`assertNotEqual`


<a id="fn-17"></a>
### `RevisionCase.test_run_state_change_changes_revision`

- **定义**：`def test_run_state_change_changes_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:239`（[查看源码](../../../../tests/test_m5_approvals.py#L239)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：run state change changes revision；调用 run_revision、transition_run、assertNotEqual
- **主要调用**：`run_revision`、`transition_run`、`assertNotEqual`


<a id="fn-18"></a>
### `RevisionCase.test_binding_file_change_changes_revision`

- **定义**：`def test_binding_file_change_changes_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:244`（[查看源码](../../../../tests/test_m5_approvals.py#L244)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：binding file change changes revision；调用 run_revision、open、write
- **主要调用**：`run_revision`、`open`、`write`、`assertNotEqual`


<a id="fn-19"></a>
### `RevisionCase.test_workflow_package_change_changes_workflow_revision`

- **定义**：`def test_workflow_package_change_changes_workflow_revision(self)`
- **定义位置**：`tests/test_m5_approvals.py:250`（[查看源码](../../../../tests/test_m5_approvals.py#L250)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：workflow package change changes workflow revision；调用 join、copytree、workflow_revision
- **主要调用**：`join`、`copytree`、`workflow_revision`、`open`、`load`、`str`、`get`、`dump`、`write_manifest`、`assertNotEqual`


<a id="fn-20"></a>
### `RevisionCase.test_missing_run_raises`

- **定义**：`def test_missing_run_raises(self)`
- **定义位置**：`tests/test_m5_approvals.py:270`（[查看源码](../../../../tests/test_m5_approvals.py#L270)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing run raises；调用 assertRaises、run_revision、assertEqual
- **主要调用**：`assertRaises`、`run_revision`、`assertEqual`


<a id="fn-21"></a>
### `RevisionCase.test_missing_stage_raises`

- **定义**：`def test_missing_stage_raises(self)`
- **定义位置**：`tests/test_m5_approvals.py:275`（[查看源码](../../../../tests/test_m5_approvals.py#L275)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing stage raises；调用 assertRaises、stage_revision、assertEqual
- **主要调用**：`assertRaises`、`stage_revision`、`assertEqual`


<a id="fn-22"></a>
### `RevisionCase.test_missing_binding_file_raises`

- **定义**：`def test_missing_binding_file_raises(self)`
- **定义位置**：`tests/test_m5_approvals.py:280`（[查看源码](../../../../tests/test_m5_approvals.py#L280)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing binding file raises；调用 assertRaises、binding_revision、join
- **主要调用**：`assertRaises`、`binding_revision`、`join`、`assertEqual`


<a id="fn-23"></a>
### `RevisionCase.test_binding_sha256_unknown_and_missing_are_different`

- **定义**：`def test_binding_sha256_unknown_and_missing_are_different(self)`
- **定义位置**：`tests/test_m5_approvals.py:285`（[查看源码](../../../../tests/test_m5_approvals.py#L285)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：binding sha256 unknown and missing are different；调用 create_run、run_revision、append
- **主要调用**：`create_run`、`run_revision`、`append`、`join`、`assertNotEqual`


<a id="fn-24"></a>
### `RevisionCase.test_binding_loaded_source_path_key_is_understood`

- **定义**：`def test_binding_loaded_source_path_key_is_understood(self)`
- **定义位置**：`tests/test_m5_approvals.py:304`（[查看源码](../../../../tests/test_m5_approvals.py#L304)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：binding loaded source path key is understood；调用 create_run、run_revision、append
- **主要调用**：`create_run`、`run_revision`、`append`、`assertNotEqual`、`open`、`write`


<a id="fn-25"></a>
### `RevisionCase.test_current_dispatches_by_kind`

- **定义**：`def test_current_dispatches_by_kind(self)`
- **定义位置**：`tests/test_m5_approvals.py:327`（[查看源码](../../../../tests/test_m5_approvals.py#L327)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：current dispatches by kind；调用 join、copytree、assertEqual
- **主要调用**：`join`、`copytree`、`assertEqual`、`current`、`run_revision`、`stage_revision`、`binding_revision`、`workflow_revision`


<a id="fn-26"></a>
### `RevisionCase.test_current_rejects_unknown_kind`

- **定义**：`def test_current_rejects_unknown_kind(self)`
- **定义位置**：`tests/test_m5_approvals.py:352`（[查看源码](../../../../tests/test_m5_approvals.py#L352)）
- **种类与所属**：方法，属于类 `RevisionCase`（[RevisionCase](test_m5_approvals.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：current rejects unknown kind；调用 assertRaises、current
- **主要调用**：`assertRaises`、`current`


<a id="fn-27"></a>
### `ApprovalCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_approvals.py:360`（[查看源码](../../../../tests/test_m5_approvals.py#L360)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-28"></a>
### `ApprovalCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_approvals.py:366`（[查看源码](../../../../tests/test_m5_approvals.py#L366)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-29"></a>
### `ApprovalCase.propose`

- **定义**：`def propose(self, **overrides)`
- **定义位置**：`tests/test_m5_approvals.py:371`（[查看源码](../../../../tests/test_m5_approvals.py#L371)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**overrides` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `get()`
- **作用**：方法 propose（主要调用 `make_request`、`propose`、`assertTrue`、`get`；返回 get()）
- **主要调用**：`make_request`、`propose`、`assertTrue`、`get`


<a id="fn-30"></a>
### `ApprovalCase.pending_for`

- **定义**：`def pending_for(self, command)`
- **定义位置**：`tests/test_m5_approvals.py:377`（[查看源码](../../../../tests/test_m5_approvals.py#L377)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：方法 pending for（主要调用 `request`、`assertTrue`；返回 表达式）
- **主要调用**：`request`、`assertTrue`


<a id="fn-31"></a>
### `ApprovalCase.test_request_creates_pending_row_without_events`

- **定义**：`def test_request_creates_pending_row_without_events(self)`
- **定义位置**：`tests/test_m5_approvals.py:384`（[查看源码](../../../../tests/test_m5_approvals.py#L384)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：request creates pending row without events；调用 propose、len、event_types
- **主要调用**：`propose`、`len`、`event_types`、`request`、`assertTrue`、`assertEqual`


<a id="fn-32"></a>
### `ApprovalCase.test_request_is_idempotent`

- **定义**：`def test_request_is_idempotent(self)`
- **定义位置**：`tests/test_m5_approvals.py:397`（[查看源码](../../../../tests/test_m5_approvals.py#L397)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：request is idempotent；调用 propose、pending_for、request
- **主要调用**：`propose`、`pending_for`、`request`、`assertEqual`


<a id="fn-33"></a>
### `ApprovalCase.test_request_rejects_bad_ttl`

- **定义**：`def test_request_rejects_bad_ttl(self)`
- **定义位置**：`tests/test_m5_approvals.py:403`（[查看源码](../../../../tests/test_m5_approvals.py#L403)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：request rejects bad ttl；调用 propose、assertRaises、request
- **主要调用**：`propose`、`assertRaises`、`request`、`assertEqual`


<a id="fn-34"></a>
### `ApprovalCase.test_request_rejects_non_l2`

- **定义**：`def test_request_rejects_non_l2(self)`
- **定义位置**：`tests/test_m5_approvals.py:410`（[查看源码](../../../../tests/test_m5_approvals.py#L410)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：request rejects non l2；调用 propose、make_request、assertTrue
- **主要调用**：`propose`、`make_request`、`assertTrue`、`assertRaises`、`request`、`get`


<a id="fn-35"></a>
### `ApprovalCase.test_request_rejects_non_proposed_command`

- **定义**：`def test_request_rejects_non_proposed_command(self)`
- **定义位置**：`tests/test_m5_approvals.py:422`（[查看源码](../../../../tests/test_m5_approvals.py#L422)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：request rejects non proposed command；调用 propose、transition、assertRaises
- **主要调用**：`propose`、`transition`、`assertRaises`、`request`、`get`


<a id="fn-36"></a>
### `ApprovalCase.test_human_approve_grants_and_logs_two_events`

- **定义**：`def test_human_approve_grants_and_logs_two_events(self)`
- **定义位置**：`tests/test_m5_approvals.py:430`（[查看源码](../../../../tests/test_m5_approvals.py#L430)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：human approve grants and logs two events；调用 propose、pending_for、len
- **主要调用**：`propose`、`pending_for`、`len`、`event_types`、`approve`、`assertTrue`、`assertEqual`、`get`


<a id="fn-37"></a>
### `ApprovalCase.test_approval_event_payload_shape`

- **定义**：`def test_approval_event_payload_shape(self)`
- **定义位置**：`tests/test_m5_approvals.py:441`（[查看源码](../../../../tests/test_m5_approvals.py#L441)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：approval event payload shape；调用 propose、pending_for、approve
- **主要调用**：`propose`、`pending_for`、`approve`、`events_of`、`assertIn`、`assertEqual`


<a id="fn-38"></a>
### `ApprovalCase.test_command_event_payload_carries_to_state`

- **定义**：`def test_command_event_payload_carries_to_state(self)`
- **定义位置**：`tests/test_m5_approvals.py:462`（[查看源码](../../../../tests/test_m5_approvals.py#L462)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：command event payload carries to state；调用 propose、pending_for、approve
- **主要调用**：`propose`、`pending_for`、`approve`、`events_of`、`assertEqual`


<a id="fn-39"></a>
### `ApprovalCase.test_assistant_approve_is_denied_and_keeps_state`

- **定义**：`def test_assistant_approve_is_denied_and_keeps_state(self)`
- **定义位置**：`tests/test_m5_approvals.py:470`（[查看源码](../../../../tests/test_m5_approvals.py#L470)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：assistant approve is denied and keeps state；调用 propose、pending_for、len
- **主要调用**：`propose`、`pending_for`、`len`、`event_types`、`approve`、`assertFalse`、`assertEqual`、`events_of`、`get`


<a id="fn-40"></a>
### `ApprovalCase.test_self_approval_is_refused`

- **定义**：`def test_self_approval_is_refused(self)`
- **定义位置**：`tests/test_m5_approvals.py:487`（[查看源码](../../../../tests/test_m5_approvals.py#L487)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：self approval is refused；调用 propose、pending_for、len
- **主要调用**：`propose`、`pending_for`、`len`、`event_types`、`approve`、`assertFalse`、`assertEqual`、`events_of`、`get`


<a id="fn-41"></a>
### `ApprovalCase.test_repeat_approve_is_already_decided`

- **定义**：`def test_repeat_approve_is_already_decided(self)`
- **定义位置**：`tests/test_m5_approvals.py:501`（[查看源码](../../../../tests/test_m5_approvals.py#L501)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：repeat approve is already decided；调用 propose、pending_for、approve
- **主要调用**：`propose`、`pending_for`、`approve`、`assertFalse`、`assertEqual`


<a id="fn-42"></a>
### `ApprovalCase.test_approve_unknown_approval_is_not_found`

- **定义**：`def test_approve_unknown_approval_is_not_found(self)`
- **定义位置**：`tests/test_m5_approvals.py:509`（[查看源码](../../../../tests/test_m5_approvals.py#L509)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：approve unknown approval is not found；调用 approve、assertFalse、assertEqual
- **主要调用**：`approve`、`assertFalse`、`assertEqual`


<a id="fn-43"></a>
### `ApprovalCase.test_action_hash_mismatch_keeps_approval_pending`

- **定义**：`def test_action_hash_mismatch_keeps_approval_pending(self)`
- **定义位置**：`tests/test_m5_approvals.py:514`（[查看源码](../../../../tests/test_m5_approvals.py#L514)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：action hash mismatch keeps approval pending；调用 propose、pending_for、connect
- **主要调用**：`propose`、`pending_for`、`connect`、`join`、`execute`、`commit`、`close`、`len`、`event_types`、`approve`、`assertFalse`、`assertEqual`


<a id="fn-44"></a>
### `ApprovalCase.test_approve_on_decided_command_is_already_decided`

- **定义**：`def test_approve_on_decided_command_is_already_decided(self)`
- **定义位置**：`tests/test_m5_approvals.py:536`（[查看源码](../../../../tests/test_m5_approvals.py#L536)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：approve on decided command is already decided；调用 propose、pending_for、transition
- **主要调用**：`propose`、`pending_for`、`transition`、`approve`、`assertFalse`、`assertEqual`、`get`


<a id="fn-45"></a>
### `ApprovalCase.test_reject_path`

- **定义**：`def test_reject_path(self)`
- **定义位置**：`tests/test_m5_approvals.py:548`（[查看源码](../../../../tests/test_m5_approvals.py#L548)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：reject path；调用 propose、pending_for、len
- **主要调用**：`propose`、`pending_for`、`len`、`event_types`、`reject`、`assertTrue`、`assertEqual`、`get`、`events_of`、`assertIn`


<a id="fn-46"></a>
### `ApprovalCase.test_assistant_reject_is_denied`

- **定义**：`def test_assistant_reject_is_denied(self)`
- **定义位置**：`tests/test_m5_approvals.py:573`（[查看源码](../../../../tests/test_m5_approvals.py#L573)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：assistant reject is denied；调用 propose、pending_for、len
- **主要调用**：`propose`、`pending_for`、`len`、`event_types`、`reject`、`assertFalse`、`assertEqual`、`get`


<a id="fn-47"></a>
### `ApprovalCase.test_mark_used_is_one_shot`

- **定义**：`def test_mark_used_is_one_shot(self)`
- **定义位置**：`tests/test_m5_approvals.py:585`（[查看源码](../../../../tests/test_m5_approvals.py#L585)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：mark used is one shot；调用 propose、pending_for、approve
- **主要调用**：`propose`、`pending_for`、`approve`、`len`、`event_types`、`mark_used`、`assertEqual`、`assertTrue`、`check`、`get`、`assertFalse`、`assertRaises`


<a id="fn-48"></a>
### `ApprovalCase.test_mark_used_requires_granted`

- **定义**：`def test_mark_used_requires_granted(self)`
- **定义位置**：`tests/test_m5_approvals.py:601`（[查看源码](../../../../tests/test_m5_approvals.py#L601)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：mark used requires granted；调用 propose、pending_for、assertRaises
- **主要调用**：`propose`、`pending_for`、`assertRaises`、`mark_used`


<a id="fn-49"></a>
### `ApprovalCase.test_expired_approval_expires_command`

- **定义**：`def test_expired_approval_expires_command(self)`
- **定义位置**：`tests/test_m5_approvals.py:609`（[查看源码](../../../../tests/test_m5_approvals.py#L609)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：expired approval expires command；调用 propose、pending_for、now
- **主要调用**：`propose`、`pending_for`、`now`、`timedelta`、`len`、`event_types`、`approve`、`assertFalse`、`assertEqual`、`get`、`events_of`


<a id="fn-50"></a>
### `ApprovalCase.test_expire_due_batch`

- **定义**：`def test_expire_due_batch(self)`
- **定义位置**：`tests/test_m5_approvals.py:625`（[查看源码](../../../../tests/test_m5_approvals.py#L625)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：expire due batch；调用 propose、pending_for、now
- **主要调用**：`propose`、`pending_for`、`now`、`timedelta`、`len`、`event_types`、`expire_due`、`assertIn`、`assertEqual`、`get`


<a id="fn-51"></a>
### `ApprovalCase.test_expire_due_skips_fresh_approvals`

- **定义**：`def test_expire_due_skips_fresh_approvals(self)`
- **定义位置**：`tests/test_m5_approvals.py:642`（[查看源码](../../../../tests/test_m5_approvals.py#L642)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：expire due skips fresh approvals；调用 propose、pending_for、assertEqual
- **主要调用**：`propose`、`pending_for`、`assertEqual`、`expire_due`、`get`


<a id="fn-52"></a>
### `ApprovalCase.test_check_on_granted_approval`

- **定义**：`def test_check_on_granted_approval(self)`
- **定义位置**：`tests/test_m5_approvals.py:650`（[查看源码](../../../../tests/test_m5_approvals.py#L650)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：check on granted approval；调用 propose、pending_for、approve
- **主要调用**：`propose`、`pending_for`、`approve`、`check`、`get`、`assertTrue`、`assertEqual`


<a id="fn-53"></a>
### `ApprovalCase.test_check_without_approval`

- **定义**：`def test_check_without_approval(self)`
- **定义位置**：`tests/test_m5_approvals.py:658`（[查看源码](../../../../tests/test_m5_approvals.py#L658)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：check without approval；调用 propose、check、get
- **主要调用**：`propose`、`check`、`get`、`assertFalse`、`assertEqual`


<a id="fn-54"></a>
### `ApprovalCase.test_check_with_other_command_approval_is_command_mismatch`

- **定义**：`def test_check_with_other_command_approval_is_command_mismatch(self)`
- **定义位置**：`tests/test_m5_approvals.py:664`（[查看源码](../../../../tests/test_m5_approvals.py#L664)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：check with other command approval is command mismatch；调用 propose、pending_for、approve
- **主要调用**：`propose`、`pending_for`、`approve`、`check`、`assertFalse`、`assertEqual`


<a id="fn-55"></a>
### `ApprovalCase.test_check_on_pending_only_approval_is_no_approval`

- **定义**：`def test_check_on_pending_only_approval_is_no_approval(self)`
- **定义位置**：`tests/test_m5_approvals.py:680`（[查看源码](../../../../tests/test_m5_approvals.py#L680)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：check on pending only approval is no approval；调用 propose、pending_for、check
- **主要调用**：`propose`、`pending_for`、`check`、`get`、`assertFalse`、`assertEqual`


<a id="fn-56"></a>
### `ApprovalCase.test_check_reports_expired`

- **定义**：`def test_check_reports_expired(self)`
- **定义位置**：`tests/test_m5_approvals.py:687`（[查看源码](../../../../tests/test_m5_approvals.py#L687)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：check reports expired；调用 propose、pending_for、approve
- **主要调用**：`propose`、`pending_for`、`approve`、`now`、`timedelta`、`check`、`get`、`assertFalse`、`assertEqual`


<a id="fn-57"></a>
### `ApprovalCase.test_check_does_not_change_state_or_log_events`

- **定义**：`def test_check_does_not_change_state_or_log_events(self)`
- **定义位置**：`tests/test_m5_approvals.py:700`（[查看源码](../../../../tests/test_m5_approvals.py#L700)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：check does not change state or log events；调用 propose、pending_for、approve
- **主要调用**：`propose`、`pending_for`、`approve`、`len`、`event_types`、`check`、`get`、`assertEqual`


<a id="fn-58"></a>
### `ApprovalCase.test_approver_is_redacted_on_disk`

- **定义**：`def test_approver_is_redacted_on_disk(self)`
- **定义位置**：`tests/test_m5_approvals.py:712`（[查看源码](../../../../tests/test_m5_approvals.py#L712)）
- **种类与所属**：方法，属于类 `ApprovalCase`（[ApprovalCase](test_m5_approvals.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：approver is redacted on disk；调用 propose、pending_for、approve
- **主要调用**：`propose`、`pending_for`、`approve`、`get`、`assertIsInstance`、`assertEqual`、`events_of`
