# `tests/test_m4_leftovers.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m4_leftovers.py) · 行数 328 · 类 10 · 函数/方法 16

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m4_leftovers.py`
- **语言/类型**：python
- **行数**：328
- **模块用途**：M4 四项遗留的专项回归测试。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4 四项遗留的专项回归测试。

覆盖：权限拒绝实时落盘、真实 workflow 哈希回填、只读档位独立上报、
edit + worktree 的隔离与清理。ACP 用本仓库的假 harness，worktree 用真实 git；
不联网、不调用真实模型、不写平台默认 worktree 目录。

运行：python3 tests/test_m4_leftovers.py
```
</details>

## 依赖导入

`__future__`、`json`、`shutil`、`sys`、`tempfile`、`unittest`、`pathlib`、`types`、`test_acp`、`test_m4_wiring`、`core.errors`、`core.events`、`runner`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 23 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 24 |
| `TESTS_DIR` | — | `ROOT / 'tests'` | 25 |
| `REAL_ENSURE_BASELINE` | — | `runner_mod.gitops.ensure_baseline` | 40 |

## 类与继承

<a id="cls-0"></a>
### `RealtimeDeniedTest`

- **定义位置**：`tests/test_m4_leftovers.py:43`（[查看源码](../../../../tests/test_m4_leftovers.py#L43)）
- **继承自**：`acp_fixture.AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：类 `RealtimeDeniedTest`
- **方法**（1）：`test_denied_lands_before_turn_completed_and_only_once`


<a id="cls-1"></a>
### `HashBackfillTest`

- **定义位置**：`tests/test_m4_leftovers.py:85`（[查看源码](../../../../tests/test_m4_leftovers.py#L85)）
- **继承自**：`wiring.WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：类 `HashBackfillTest`
- **方法**（2）：`test_successful_full_parse_backfills_run_and_flow_event`、`test_runner_installs_realtime_denial_hook`


<a id="cls-2"></a>
### `StateBackfillGuardTest`

- **定义位置**：`tests/test_m4_leftovers.py:113`（[查看源码](../../../../tests/test_m4_leftovers.py#L113)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：类 `StateBackfillGuardTest`
- **方法**（3）：`setUp`、`tearDown`、`test_only_unknown_placeholder_can_be_replaced`


<a id="cls-3"></a>
### `ReadonlyTierReportTest`

- **定义位置**：`tests/test_m4_leftovers.py:154`（[查看源码](../../../../tests/test_m4_leftovers.py#L154)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：类 `ReadonlyTierReportTest`
- **方法**（1）：`test_tier_is_reported_from_stage_mode_even_without_readonly_need`


<a id="cls-4"></a>
### `QuotaTurn`

- **定义位置**：`tests/test_m4_leftovers.py:185`（[查看源码](../../../../tests/test_m4_leftovers.py#L185)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：轮次以 failed 结束，但带着驱动给的原始类别（额度耗尽）。
- **方法**（1）：`__init__`

<details><summary>docstring / 说明原文</summary>

```text
轮次以 failed 结束，但带着驱动给的原始类别（额度耗尽）。
```
</details>


<a id="cls-5"></a>
### `QuotaSession`

- **定义位置**：`tests/test_m4_leftovers.py:199`（[查看源码](../../../../tests/test_m4_leftovers.py#L199)）
- **继承自**：`wiring.FakeSession`（[FakeSession](probes/gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：类 `QuotaSession`
- **方法**（1）：`prompt`


<a id="cls-6"></a>
### `TestTurnErrorCategory`

- **定义位置**：`tests/test_m4_leftovers.py:204`（[查看源码](../../../../tests/test_m4_leftovers.py#L204)）
- **继承自**：`(WiringLikeBase := wiring.WiringTestBase)`
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：类 `TestTurnErrorCategory`
- **方法**（1）：`test_usage_limit_turn_keeps_category_and_lands_exhausted`


<a id="cls-7"></a>
### `WorktreeSuccessSession`

- **定义位置**：`tests/test_m4_leftovers.py:226`（[查看源码](../../../../tests/test_m4_leftovers.py#L226)）
- **继承自**：`wiring.FakeSession`（[FakeSession](probes/gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：类 `WorktreeSuccessSession`
- **方法**（1）：`prompt`


<a id="cls-8"></a>
### `WorktreeFailureSession`

- **定义位置**：`tests/test_m4_leftovers.py:233`（[查看源码](../../../../tests/test_m4_leftovers.py#L233)）
- **继承自**：`wiring.FakeSession`（[FakeSession](probes/gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：类 `WorktreeFailureSession`
- **方法**（1）：`prompt`


<a id="cls-9"></a>
### `WorktreeWiringTest`

- **定义位置**：`tests/test_m4_leftovers.py:240`（[查看源码](../../../../tests/test_m4_leftovers.py#L240)）
- **继承自**：`wiring.WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_leftovers.py`](test_m4_leftovers.py.md)
- **作用**：类 `WorktreeWiringTest`
- **方法**（4）：`configure`、`test_edit_worktree_is_actual_cwd_snapshot_root_and_preserved`、`test_failed_attempt_cleans_worktree_and_leaves_failure_evidence`、`test_non_edit_worktree_is_rejected_not_silently_ignored`


## 函数与方法

<a id="fn-0"></a>
### `RealtimeDeniedTest.test_denied_lands_before_turn_completed_and_only_once`

- **定义**：`def test_denied_lands_before_turn_completed_and_only_once(self)`
- **定义位置**：`tests/test_m4_leftovers.py:44`（[查看源码](../../../../tests/test_m4_leftovers.py#L44)）
- **种类与所属**：方法，属于类 `RealtimeDeniedTest`（[RealtimeDeniedTest](test_m4_leftovers.py.md#cls-0)）；类基类：`acp_fixture.AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：denied lands before turn completed and only once；调用 _DeniedCollector、_permission_guard、make_session
- **主要调用**：`_DeniedCollector`、`_permission_guard`、`make_session`、`start`、`prompt`、`assertEqual`、`events`、`len`、`assertLess`、`close`


<a id="fn-1"></a>
### `HashBackfillTest.test_successful_full_parse_backfills_run_and_flow_event`

- **定义**：`def test_successful_full_parse_backfills_run_and_flow_event(self)`
- **定义位置**：`tests/test_m4_leftovers.py:86`（[查看源码](../../../../tests/test_m4_leftovers.py#L86)）
- **种类与所属**：方法，属于类 `HashBackfillTest`（[HashBackfillTest](test_m4_leftovers.py.md#cls-1)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：successful full parse backfills run and flow event；调用 _patch、run_workflow、assertEqual
- **主要调用**：`_patch`、`run_workflow`、`assertEqual`、`only_run_id`、`run_row`、`first`、`events`、`assertIsNotNone`、`assertTrue`、`assertFalse`


<a id="fn-2"></a>
### `HashBackfillTest.test_runner_installs_realtime_denial_hook`

- **定义**：`def test_runner_installs_realtime_denial_hook(self)`
- **定义位置**：`tests/test_m4_leftovers.py:107`（[查看源码](../../../../tests/test_m4_leftovers.py#L107)）
- **种类与所属**：方法，属于类 `HashBackfillTest`（[HashBackfillTest](test_m4_leftovers.py.md#cls-1)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：runner installs realtime denial hook；调用 run_workflow、assertEqual、len
- **主要调用**：`run_workflow`、`assertEqual`、`len`、`assertTrue`、`callable`


<a id="fn-3"></a>
### `StateBackfillGuardTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_leftovers.py:114`（[查看源码](../../../../tests/test_m4_leftovers.py#L114)）
- **种类与所属**：方法，属于类 `StateBackfillGuardTest`（[StateBackfillGuardTest](test_m4_leftovers.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`EventStore`、`StateStore`）
- **主要调用**：`mkdtemp`、`EventStore`、`StateStore`


<a id="fn-4"></a>
### `StateBackfillGuardTest.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_leftovers.py:119`（[查看源码](../../../../tests/test_m4_leftovers.py#L119)）
- **种类与所属**：方法，属于类 `StateBackfillGuardTest`（[StateBackfillGuardTest](test_m4_leftovers.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-5"></a>
### `StateBackfillGuardTest.test_only_unknown_placeholder_can_be_replaced`

- **定义**：`def test_only_unknown_placeholder_can_be_replaced(self)`
- **定义位置**：`tests/test_m4_leftovers.py:123`（[查看源码](../../../../tests/test_m4_leftovers.py#L123)）
- **种类与所属**：方法，属于类 `StateBackfillGuardTest`（[StateBackfillGuardTest](test_m4_leftovers.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：only unknown placeholder can be replaced；调用 create_run、backfill_run_workflow、assertTrue
- **主要调用**：`create_run`、`backfill_run_workflow`、`assertTrue`、`assertFalse`、`assertRaises`、`get_run`、`assertEqual`


<a id="fn-6"></a>
### `ReadonlyTierReportTest.test_tier_is_reported_from_stage_mode_even_without_readonly_need`

- **定义**：`def test_tier_is_reported_from_stage_mode_even_without_readonly_need(self)`
- **定义位置**：`tests/test_m4_leftovers.py:155`（[查看源码](../../../../tests/test_m4_leftovers.py#L155)）
- **种类与所属**：方法，属于类 `ReadonlyTierReportTest`（[ReadonlyTierReportTest](test_m4_leftovers.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：tier is reported from stage mode even without readonly need；调用 SimpleNamespace、object、evaluate
- **主要调用**：`SimpleNamespace`、`object`、`evaluate`、`report_payload`、`assertEqual`、`len`、`assertIn`


<a id="fn-7"></a>
### `QuotaTurn.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/test_m4_leftovers.py:188`（[查看源码](../../../../tests/test_m4_leftovers.py#L188)）
- **种类与所属**：方法，属于类 `QuotaTurn`（[QuotaTurn](test_m4_leftovers.py.md#cls-4)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `QuotaTurn` 实例


<a id="fn-8"></a>
### `QuotaSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m4_leftovers.py:200`（[查看源码](../../../../tests/test_m4_leftovers.py#L200)）
- **种类与所属**：方法，属于类 `QuotaSession`（[QuotaSession](test_m4_leftovers.py.md#cls-5)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `QuotaTurn()`
- **作用**：方法 prompt（主要调用 `QuotaTurn`；返回 QuotaTurn()）
- **主要调用**：`QuotaTurn`


<a id="fn-9"></a>
### `TestTurnErrorCategory.test_usage_limit_turn_keeps_category_and_lands_exhausted`

- **定义**：`def test_usage_limit_turn_keeps_category_and_lands_exhausted(self)`
- **定义位置**：`tests/test_m4_leftovers.py:205`（[查看源码](../../../../tests/test_m4_leftovers.py#L205)）
- **种类与所属**：方法，属于类 `TestTurnErrorCategory`（[TestTurnErrorCategory](test_m4_leftovers.py.md#cls-6)）；类基类：`(WiringLikeBase := wiring.WiringTestBase)`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：usage limit turn keeps category and lands exhausted；调用 _patch、assertRaises、run_workflow
- **主要调用**：`_patch`、`assertRaises`、`run_workflow`、`assertEqual`、`only_run_id`、`events`、`first`、`assertIsNotNone`


<a id="fn-10"></a>
### `WorktreeSuccessSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m4_leftovers.py:227`（[查看源码](../../../../tests/test_m4_leftovers.py#L227)）
- **种类与所属**：方法，属于类 `WorktreeSuccessSession`（[WorktreeSuccessSession](test_m4_leftovers.py.md#cls-7)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Turn()`
- **作用**：方法 prompt（主要调用 `Path`、`write_text`、`_Turn`；返回 _Turn()）
- **主要调用**：`Path`、`write_text`、`_Turn`


<a id="fn-11"></a>
### `WorktreeFailureSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m4_leftovers.py:234`（[查看源码](../../../../tests/test_m4_leftovers.py#L234)）
- **种类与所属**：方法，属于类 `WorktreeFailureSession`（[WorktreeFailureSession](test_m4_leftovers.py.md#cls-8)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 prompt（主要调用 `Path`、`write_text`、`PlatformError`）
- **主要调用**：`Path`、`write_text`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-12"></a>
### `WorktreeWiringTest.configure`

- **定义**：`def configure(self, session_cls, *, mode = 'edit')`
- **定义位置**：`tests/test_m4_leftovers.py:241`（[查看源码](../../../../tests/test_m4_leftovers.py#L241)）
- **种类与所属**：方法，属于类 `WorktreeWiringTest`（[WorktreeWiringTest](test_m4_leftovers.py.md#cls-9)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_cls` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `mode` | — | `'edit'` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 node`
- **作用**：方法 configure（主要调用 `_patch`、`_Bind`、`str`、`_Node`；返回 变量 node）
- **主要调用**：`_patch`、`_Bind`、`str`、`_Node`


<a id="fn-13"></a>
### `WorktreeWiringTest.test_edit_worktree_is_actual_cwd_snapshot_root_and_preserved`

- **定义**：`def test_edit_worktree_is_actual_cwd_snapshot_root_and_preserved(self)`
- **定义位置**：`tests/test_m4_leftovers.py:256`（[查看源码](../../../../tests/test_m4_leftovers.py#L256)）
- **种类与所属**：方法，属于类 `WorktreeWiringTest`（[WorktreeWiringTest](test_m4_leftovers.py.md#cls-9)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：edit worktree is actual cwd snapshot root and preserved；调用 configure、run_workflow、assertEqual
- **主要调用**：`configure`、`run_workflow`、`assertEqual`、`Path`、`assertTrue`、`is_dir`、`assertFalse`、`str`、`only_run_id`、`events`、`first`、`loads`


<a id="fn-14"></a>
### `WorktreeWiringTest.test_failed_attempt_cleans_worktree_and_leaves_failure_evidence`

- **定义**：`def test_failed_attempt_cleans_worktree_and_leaves_failure_evidence(self)`
- **定义位置**：`tests/test_m4_leftovers.py:284`（[查看源码](../../../../tests/test_m4_leftovers.py#L284)）
- **种类与所属**：方法，属于类 `WorktreeWiringTest`（[WorktreeWiringTest](test_m4_leftovers.py.md#cls-9)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：failed attempt cleans worktree and leaves failure evidence；调用 configure、assertRaises、run_workflow
- **主要调用**：`configure`、`assertRaises`、`run_workflow`、`assertFalse`、`only_run_id`、`events`、`first`、`get`、`assertIsNotNone`、`Path`、`exists`、`append`


<a id="fn-15"></a>
### `WorktreeWiringTest.test_non_edit_worktree_is_rejected_not_silently_ignored`

- **定义**：`def test_non_edit_worktree_is_rejected_not_silently_ignored(self)`
- **定义位置**：`tests/test_m4_leftovers.py:319`（[查看源码](../../../../tests/test_m4_leftovers.py#L319)）
- **种类与所属**：方法，属于类 `WorktreeWiringTest`（[WorktreeWiringTest](test_m4_leftovers.py.md#cls-9)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：non edit worktree is rejected not silently ignored；调用 configure、assertRaises、run_workflow
- **主要调用**：`configure`、`assertRaises`、`run_workflow`、`assertEqual`、`get`、`len`
