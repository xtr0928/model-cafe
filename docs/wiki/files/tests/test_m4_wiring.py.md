# `tests/test_m4_wiring.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m4_wiring.py) · 行数 652 · 类 15 · 函数/方法 47

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m4_wiring.py`
- **语言/类型**：python
- **行数**：652
- **模块用途**：M4 接线单测（T5a：run 记录先建 / 只读三层 / 失败矩阵）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4 接线单测（T5a：run 记录先建 / 只读三层 / 失败矩阵）。

纯单元测试：不起真实 harness、不联网。git 基线、工作流解析、绑定、体检、
ACP 会话、产物收集、快照全部用桩替换，只验证接线本身：
该落的落事件、该置的置终态、该拒的拒。

运行：python3 tests/test_m4_wiring.py
```
</details>

## 依赖导入

`__future__`、`json`、`shutil`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.errors`、`core.events`、`runner`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 21 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 22 |

## 类与继承

<a id="cls-0"></a>
### `_Port`

- **定义位置**：`tests/test_m4_wiring.py:36`（[查看源码](../../../../tests/test_m4_wiring.py#L36)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `_Port`
- **方法**（1）：`__init__`


<a id="cls-1"></a>
### `_Node`

- **定义位置**：`tests/test_m4_wiring.py:47`（[查看源码](../../../../tests/test_m4_wiring.py#L47)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `_Node`
- **类属性/常量**：`type` = `'agent_stage'`
- **方法**（1）：`__init__`


<a id="cls-2"></a>
### `_Flow`

- **定义位置**：`tests/test_m4_wiring.py:65`（[查看源码](../../../../tests/test_m4_wiring.py#L65)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `_Flow`
- **方法**（1）：`__init__`


<a id="cls-3"></a>
### `_RoleBinding`

- **定义位置**：`tests/test_m4_wiring.py:75`（[查看源码](../../../../tests/test_m4_wiring.py#L75)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `_RoleBinding`
- **方法**（1）：`__init__`


<a id="cls-4"></a>
### `_Bind`

- **定义位置**：`tests/test_m4_wiring.py:82`（[查看源码](../../../../tests/test_m4_wiring.py#L82)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `_Bind`
- **方法**（1）：`__init__`


<a id="cls-5"></a>
### `_Report`

- **定义位置**：`tests/test_m4_wiring.py:90`（[查看源码](../../../../tests/test_m4_wiring.py#L90)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `_Report`
- **类属性/常量**：`ok` = `True`、`blocked` = `[]`、`downgrades` = `[]`
- **方法**：无


<a id="cls-6"></a>
### `_Baseline`

- **定义位置**：`tests/test_m4_wiring.py:96`（[查看源码](../../../../tests/test_m4_wiring.py#L96)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `_Baseline`
- **类属性/常量**：`created_repo` = `False`、`baseline_commit` = `'abc123'`、`branch` = `'main'`、`dirty_paths` = `[]`、`identity` = `{}`、`gitignore_written` = `False`、`gitignore_appended` = `[]`、`gitignore_missing` = `[]`
- **方法**：无


<a id="cls-7"></a>
### `_Artifact`

- **定义位置**：`tests/test_m4_wiring.py:107`（[查看源码](../../../../tests/test_m4_wiring.py#L107)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `_Artifact`
- **方法**（2）：`__init__`、`to_dict`


<a id="cls-8"></a>
### `_Turn`

- **定义位置**：`tests/test_m4_wiring.py:127`（[查看源码](../../../../tests/test_m4_wiring.py#L127)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `_Turn`
- **方法**（1）：`__init__`


<a id="cls-9"></a>
### `FakeSession`

- **定义位置**：`tests/test_m4_wiring.py:135`（[查看源码](../../../../tests/test_m4_wiring.py#L135)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：假 ACP 会话：记录模式锁调用，模拟一次放行与一次被拒的权限请求。
- **类属性/常量**：`instances` = `[]`、`prompt_error` = `None`
- **方法**（6）：`__init__`、`start`、`set_mode`、`prompt`、`close`、`frames_path`

<details><summary>docstring / 说明原文</summary>

```text
假 ACP 会话：记录模式锁调用，模拟一次放行与一次被拒的权限请求。
```
</details>


<a id="cls-10"></a>
### `WiringTestBase`

- **定义位置**：`tests/test_m4_wiring.py:217`（[查看源码](../../../../tests/test_m4_wiring.py#L217)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `WiringTestBase`
- **方法**（11）：`setUp`、`tearDown`、`_patch`、`_install_stubs`、`_snapshot_stub`、`run_workflow`、`only_run_id`、`events`、`types`、`first`、`run_row`


<a id="cls-11"></a>
### `TestRunFirst`

- **定义位置**：`tests/test_m4_wiring.py:338`（[查看源码](../../../../tests/test_m4_wiring.py#L338)）
- **继承自**：`WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `TestRunFirst`
- **方法**（4）：`test_minimal_flow_meta_reads_id_and_hash`、`test_minimal_flow_meta_fails_gracefully`、`test_run_row_exists_before_baseline_and_keeps_placeholder`、`test_placeholder_is_written_in_events`


<a id="cls-12"></a>
### `TestReadonlyLayers`

- **定义位置**：`tests/test_m4_wiring.py:423`（[查看源码](../../../../tests/test_m4_wiring.py#L423)）
- **继承自**：`WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `TestReadonlyLayers`
- **方法**（5）：`test_mode_id_mapping_is_explicit`、`test_permission_policy_is_exact_not_substring`、`test_readonly_stage_snapshots_denials_and_mode_lock`、`test_readonly_violation_fails_stage_and_run`、`test_auto_mode_is_never_enabled`


<a id="cls-13"></a>
### `TestFailureMatrix`

- **定义位置**：`tests/test_m4_wiring.py:556`（[查看源码](../../../../tests/test_m4_wiring.py#L556)）
- **继承自**：`WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `TestFailureMatrix`
- **方法**（4）：`test_preflight_blocked_sets_blocked_terminal`、`test_unclassified_failure_carries_unknown_true`、`test_turn_timeout_is_retryable_then_fails`、`test_artifact_rejection_uses_matrix_event`


<a id="cls-14"></a>
### `TestFailureMatrix.test_turn_timeout_is_retryable_then_fails.<locals>._TimeoutSession`

- **定义位置**：`tests/test_m4_wiring.py:603`（[查看源码](../../../../tests/test_m4_wiring.py#L603)）
- **继承自**：`FakeSession`（[FakeSession](probes/gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/test_m4_wiring.py`](test_m4_wiring.py.md)
- **作用**：类 `TestFailureMatrix.test_turn_timeout_is_retryable_then_fails.<locals>._TimeoutSession`
- **方法**（1）：`prompt`


## 函数与方法

<a id="fn-0"></a>
### `_Port.__init__`

- **定义**：`def __init__(self, port_id, *, kind = 'file', path = None, schema = None, required = True, from_ref = None)`
- **定义位置**：`tests/test_m4_wiring.py:37`（[查看源码](../../../../tests/test_m4_wiring.py#L37)）
- **种类与所属**：方法，属于类 `_Port`（[_Port](test_m4_wiring.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `port_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `kind` | — | `'file'` | 仅关键字参数 | 否 | — |
  | `path` | — | `None` | 仅关键字参数 | 否 | — |
  | `schema` | — | `None` | 仅关键字参数 | 否 | — |
  | `required` | — | `True` | 仅关键字参数 | 否 | — |
  | `from_ref` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Port` 实例


<a id="fn-1"></a>
### `_Node.__init__`

- **定义**：`def __init__(self, node_id = 'n1', *, mode = 'readonly', role = 'writer')`
- **定义位置**：`tests/test_m4_wiring.py:50`（[查看源码](../../../../tests/test_m4_wiring.py#L50)）
- **种类与所属**：方法，属于类 `_Node`（[_Node](test_m4_wiring.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `node_id` | — | `'n1'` | 位置参数 | 否 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `mode` | — | `'readonly'` | 仅关键字参数 | 否 | — |
  | `role` | — | `'writer'` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Node` 实例
- **主要调用**：`_Port`


<a id="fn-2"></a>
### `_Flow.__init__`

- **定义**：`def __init__(self, nodes)`
- **定义位置**：`tests/test_m4_wiring.py:66`（[查看源码](../../../../tests/test_m4_wiring.py#L66)）
- **种类与所属**：方法，属于类 `_Flow`（[_Flow](test_m4_wiring.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `nodes` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Flow` 实例


<a id="fn-3"></a>
### `_RoleBinding.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/test_m4_wiring.py:76`（[查看源码](../../../../tests/test_m4_wiring.py#L76)）
- **种类与所属**：方法，属于类 `_RoleBinding`（[_RoleBinding](test_m4_wiring.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_RoleBinding` 实例


<a id="fn-4"></a>
### `_Bind.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/test_m4_wiring.py:83`（[查看源码](../../../../tests/test_m4_wiring.py#L83)）
- **种类与所属**：方法，属于类 `_Bind`（[_Bind](test_m4_wiring.py.md#cls-4)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Bind` 实例
- **主要调用**：`_RoleBinding`


<a id="fn-5"></a>
### `_Artifact.__init__`

- **定义**：`def __init__(self, name)`
- **定义位置**：`tests/test_m4_wiring.py:108`（[查看源码](../../../../tests/test_m4_wiring.py#L108)）
- **种类与所属**：方法，属于类 `_Artifact`（[_Artifact](test_m4_wiring.py.md#cls-7)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Artifact` 实例


<a id="fn-6"></a>
### `_Artifact.to_dict`

- **定义**：`def to_dict(self)`
- **定义位置**：`tests/test_m4_wiring.py:116`（[查看源码](../../../../tests/test_m4_wiring.py#L116)）
- **种类与所属**：方法，属于类 `_Artifact`（[_Artifact](test_m4_wiring.py.md#cls-7)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 to dict（返回 dict）


<a id="fn-7"></a>
### `_Turn.__init__`

- **定义**：`def __init__(self, status = 'completed', text = '干完了')`
- **定义位置**：`tests/test_m4_wiring.py:128`（[查看源码](../../../../tests/test_m4_wiring.py#L128)）
- **种类与所属**：方法，属于类 `_Turn`（[_Turn](test_m4_wiring.py.md#cls-8)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `status` | — | `'completed'` | 位置参数 | 否 | — |
  | `text` | — | `'干完了'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Turn` 实例


<a id="fn-8"></a>
### `FakeSession.__init__`

- **定义**：`def __init__(self, **kwargs)`
- **定义位置**：`tests/test_m4_wiring.py:141`（[查看源码](../../../../tests/test_m4_wiring.py#L141)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_wiring.py.md#cls-9)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeSession` 实例
- **主要调用**：`get`、`append`


<a id="fn-9"></a>
### `FakeSession.start`

- **定义**：`def start(self)`
- **定义位置**：`tests/test_m4_wiring.py:167`（[查看源码](../../../../tests/test_m4_wiring.py#L167)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_wiring.py.md#cls-9)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 start


<a id="fn-10"></a>
### `FakeSession.set_mode`

- **定义**：`def set_mode(self, mode)`
- **定义位置**：`tests/test_m4_wiring.py:170`（[查看源码](../../../../tests/test_m4_wiring.py#L170)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_wiring.py.md#cls-9)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set mode（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-11"></a>
### `FakeSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m4_wiring.py:174`（[查看源码](../../../../tests/test_m4_wiring.py#L174)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_wiring.py.md#cls-9)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Turn()`
- **作用**：方法 prompt（主要调用 `append`、`policy`、`_Turn`；返回 _Turn()）
- **主要调用**：`append`、`policy`、`_Turn`
- **可能抛出**：`prompt_error`


<a id="fn-12"></a>
### `FakeSession.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/test_m4_wiring.py:196`（[查看源码](../../../../tests/test_m4_wiring.py#L196)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_wiring.py.md#cls-9)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close


<a id="fn-13"></a>
### `FakeSession.frames_path`

- **定义**：`def frames_path(self)`
- **定义位置**：`tests/test_m4_wiring.py:199`（[查看源码](../../../../tests/test_m4_wiring.py#L199)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_wiring.py.md#cls-9)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `Path`
- **作用**：方法 frames path（主要调用 `Path`；返回 Path）
- **主要调用**：`Path`


<a id="fn-14"></a>
### `_snap`

- **定义**：`def _snap(root, files = None, status = (), digest_skipped = ())`
- **定义位置**：`tests/test_m4_wiring.py:203`（[查看源码](../../../../tests/test_m4_wiring.py#L203)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | — | — | 位置参数 | 是 | — |
  | `files` | — | `None` | 位置参数 | 否 | — |
  | `status` | — | `()` | 位置参数 | 否 | — |
  | `digest_skipped` | — | `()` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `Snapshot()`
- **作用**：内部辅助 snap（主要调用 `Snapshot`、`str`、`tuple`、`dict`；返回 Snapshot()）
- **主要调用**：`Snapshot`、`str`、`tuple`、`dict`


<a id="fn-15"></a>
### `WiringTestBase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_wiring.py:218`（[查看源码](../../../../tests/test_m4_wiring.py#L218)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `Path`、`mkdtemp`、`mkdir`、`dumps`）
- **主要调用**：`Path`、`mkdtemp`、`mkdir`、`dumps`、`_install_stubs`


<a id="fn-16"></a>
### `WiringTestBase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_wiring.py:234`（[查看源码](../../../../tests/test_m4_wiring.py#L234)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `items`、`setattr`、`rmtree`）
- **主要调用**：`items`、`setattr`、`rmtree`


<a id="fn-17"></a>
### `WiringTestBase._patch`

- **定义**：`def _patch(self, holder, name, value)`
- **定义位置**：`tests/test_m4_wiring.py:241`（[查看源码](../../../../tests/test_m4_wiring.py#L241)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `holder` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 patch（主要调用 `setdefault`、`getattr`、`setattr`）
- **主要调用**：`setdefault`、`getattr`、`setattr`


<a id="fn-18"></a>
### `WiringTestBase._install_stubs`

- **定义**：`def _install_stubs(self)`
- **定义位置**：`tests/test_m4_wiring.py:249`（[查看源码](../../../../tests/test_m4_wiring.py#L249)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 install stubs（主要调用 `_patch`）
- **主要调用**：`_patch`


<a id="fn-19"></a>
### `WiringTestBase._install_stubs.<locals>.fake_collect`

- **定义**：`def fake_collect(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root)`
- **定义位置**：`tests/test_m4_wiring.py:266`（[查看源码](../../../../tests/test_m4_wiring.py#L266)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `declared_outputs` | — | — | 仅关键字参数 | 是 | — |
  | `upstream` | — | — | 仅关键字参数 | 是 | — |
  | `schema_root` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 fake collect（主要调用 `_Artifact`；返回 list/生成器）
- **主要调用**：`_Artifact`


<a id="fn-20"></a>
### `WiringTestBase._install_stubs.<locals>.fake_read`

- **定义**：`def fake_read(self, artifact_id)`
- **定义位置**：`tests/test_m4_wiring.py:270`（[查看源码](../../../../tests/test_m4_wiring.py#L270)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bytes`
- **作用**：函数 fake read（返回 bytes）


<a id="fn-21"></a>
### `WiringTestBase._snapshot_stub`

- **定义**：`def _snapshot_stub(self, snaps)`
- **定义位置**：`tests/test_m4_wiring.py:277`（[查看源码](../../../../tests/test_m4_wiring.py#L277)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `snaps` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：按调用顺序返回快照。
- **主要调用**：`list`、`_patch`

<details><summary>docstring / 说明原文</summary>

```text
按调用顺序返回快照。
```
</details>


<a id="fn-22"></a>
### `WiringTestBase._snapshot_stub.<locals>.take_snapshot`

- **定义**：`def take_snapshot(root, *, ignore_prefixes = (), max_bytes = None)`
- **定义位置**：`tests/test_m4_wiring.py:281`（[查看源码](../../../../tests/test_m4_wiring.py#L281)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `ignore_prefixes` | — | `()` | 仅关键字参数 | 否 | — |
  | `max_bytes` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `pop() | 表达式`
- **作用**：函数 take snapshot（主要调用 `len`、`pop`；返回 pop()/表达式）
- **主要调用**：`len`、`pop`


<a id="fn-23"></a>
### `WiringTestBase.run_workflow`

- **定义**：`def run_workflow(self, **kwargs)`
- **定义位置**：`tests/test_m4_wiring.py:288`（[查看源码](../../../../tests/test_m4_wiring.py#L288)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `run_workflow()`
- **作用**：运行 workflow（主要调用 `dict`、`str`、`update`、`run_workflow`；返回 run_workflow()）
- **主要调用**：`dict`、`str`、`update`、`run_workflow`


<a id="fn-24"></a>
### `WiringTestBase.only_run_id`

- **定义**：`def only_run_id(self)`
- **定义位置**：`tests/test_m4_wiring.py:300`（[查看源码](../../../../tests/test_m4_wiring.py#L300)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 runs[0].name`
- **作用**：方法 only run id（主要调用 `sorted`、`assertEqual`、`len`；返回 属性 runs[0].name）
- **主要调用**：`sorted`、`assertEqual`、`len`


<a id="fn-25"></a>
### `WiringTestBase.events`

- **定义**：`def events(self, run_id)`
- **定义位置**：`tests/test_m4_wiring.py:305`（[查看源码](../../../../tests/test_m4_wiring.py#L305)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：方法 events（主要调用 `EventStore`、`mirror_path`、`close`、`read_text`；返回 变量 out）
- **主要调用**：`EventStore`、`mirror_path`、`close`、`read_text`、`strip`、`append`、`loads`


<a id="fn-26"></a>
### `WiringTestBase.types`

- **定义**：`def types(self, events)`
- **定义位置**：`tests/test_m4_wiring.py:317`（[查看源码](../../../../tests/test_m4_wiring.py#L317)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 types（返回 list/生成器）


<a id="fn-27"></a>
### `WiringTestBase.first`

- **定义**：`def first(self, events, event_type)`
- **定义位置**：`tests/test_m4_wiring.py:320`（[查看源码](../../../../tests/test_m4_wiring.py#L320)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 item | None`
- **作用**：方法 first（返回 变量 item/None）


<a id="fn-28"></a>
### `WiringTestBase.run_row`

- **定义**：`def run_row(self, run_id)`
- **定义位置**：`tests/test_m4_wiring.py:326`（[查看源码](../../../../tests/test_m4_wiring.py#L326)）
- **种类与所属**：方法，属于类 `WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `get_run()`
- **作用**：运行 row（主要调用 `EventStore`、`StateStore`、`get_run`、`close`；返回 get_run()）
- **主要调用**：`EventStore`、`StateStore`、`get_run`、`close`


<a id="fn-29"></a>
### `TestRunFirst.test_minimal_flow_meta_reads_id_and_hash`

- **定义**：`def test_minimal_flow_meta_reads_id_and_hash(self)`
- **定义位置**：`tests/test_m4_wiring.py:339`（[查看源码](../../../../tests/test_m4_wiring.py#L339)）
- **种类与所属**：方法，属于类 `TestRunFirst`（[TestRunFirst](test_m4_wiring.py.md#cls-11)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：minimal flow meta reads id and hash；调用 _minimal_flow_meta、assertIsNone、assertEqual
- **主要调用**：`_minimal_flow_meta`、`assertIsNone`、`assertEqual`、`assertTrue`、`startswith`


<a id="fn-30"></a>
### `TestRunFirst.test_minimal_flow_meta_fails_gracefully`

- **定义**：`def test_minimal_flow_meta_fails_gracefully(self)`
- **定义位置**：`tests/test_m4_wiring.py:346`（[查看源码](../../../../tests/test_m4_wiring.py#L346)）
- **种类与所属**：方法，属于类 `TestRunFirst`（[TestRunFirst](test_m4_wiring.py.md#cls-11)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：minimal flow meta fails gracefully；调用 mkdir、_minimal_flow_meta、assertIsNone
- **主要调用**：`mkdir`、`_minimal_flow_meta`、`assertIsNone`、`assertIsNotNone`


<a id="fn-31"></a>
### `TestRunFirst.test_run_row_exists_before_baseline_and_keeps_placeholder`

- **定义**：`def test_run_row_exists_before_baseline_and_keeps_placeholder(self)`
- **定义位置**：`tests/test_m4_wiring.py:354`（[查看源码](../../../../tests/test_m4_wiring.py#L354)）
- **种类与所属**：方法，属于类 `TestRunFirst`（[TestRunFirst](test_m4_wiring.py.md#cls-11)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：run row exists before baseline and keeps placeholder；调用 _patch、assertRaises、run_workflow
- **主要调用**：`_patch`、`assertRaises`、`run_workflow`、`only_run_id`、`events`、`types`、`assertIn`、`assertLess`、`index`、`run_row`、`assertEqual`、`first`


<a id="fn-32"></a>
### `TestRunFirst.test_run_row_exists_before_baseline_and_keeps_placeholder.<locals>.boom`

- **定义**：`def boom(*args, **kwargs)`
- **定义位置**：`tests/test_m4_wiring.py:362`（[查看源码](../../../../tests/test_m4_wiring.py#L362)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `PlatformError`）
- **主要调用**：`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-33"></a>
### `TestRunFirst.test_placeholder_is_written_in_events`

- **定义**：`def test_placeholder_is_written_in_events(self)`
- **定义位置**：`tests/test_m4_wiring.py:393`（[查看源码](../../../../tests/test_m4_wiring.py#L393)）
- **种类与所属**：方法，属于类 `TestRunFirst`（[TestRunFirst](test_m4_wiring.py.md#cls-11)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：placeholder is written in events；调用 _patch、assertRaises、run_workflow
- **主要调用**：`_patch`、`assertRaises`、`run_workflow`、`only_run_id`、`events`、`first`、`assertIsNotNone`、`assertEqual`、`assertTrue`


<a id="fn-34"></a>
### `TestRunFirst.test_placeholder_is_written_in_events.<locals>.boom`

- **定义**：`def boom(*args, **kwargs)`
- **定义位置**：`tests/test_m4_wiring.py:400`（[查看源码](../../../../tests/test_m4_wiring.py#L400)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `PlatformError`）
- **主要调用**：`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-35"></a>
### `TestReadonlyLayers.test_mode_id_mapping_is_explicit`

- **定义**：`def test_mode_id_mapping_is_explicit(self)`
- **定义位置**：`tests/test_m4_wiring.py:424`（[查看源码](../../../../tests/test_m4_wiring.py#L424)）
- **种类与所属**：方法，属于类 `TestReadonlyLayers`（[TestReadonlyLayers](test_m4_wiring.py.md#cls-12)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：mode id mapping is explicit；调用 assertEqual、assertNotIn、assertIsNone
- **主要调用**：`assertEqual`、`assertNotIn`、`assertIsNone`、`_mode_id_for`


<a id="fn-36"></a>
### `TestReadonlyLayers.test_permission_policy_is_exact_not_substring`

- **定义**：`def test_permission_policy_is_exact_not_substring(self)`
- **定义位置**：`tests/test_m4_wiring.py:435`（[查看源码](../../../../tests/test_m4_wiring.py#L435)）
- **种类与所属**：方法，属于类 `TestReadonlyLayers`（[TestReadonlyLayers](test_m4_wiring.py.md#cls-12)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：permission policy is exact not substring；调用 _permission_policy、policy、assertEqual
- **主要调用**：`_permission_policy`、`policy`、`assertEqual`、`assertIsNone`


<a id="fn-37"></a>
### `TestReadonlyLayers.test_readonly_stage_snapshots_denials_and_mode_lock`

- **定义**：`def test_readonly_stage_snapshots_denials_and_mode_lock(self)`
- **定义位置**：`tests/test_m4_wiring.py:462`（[查看源码](../../../../tests/test_m4_wiring.py#L462)）
- **种类与所属**：方法，属于类 `TestReadonlyLayers`（[TestReadonlyLayers](test_m4_wiring.py.md#cls-12)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：readonly stage snapshots denials and mode lock；调用 _snapshot_stub、_snap、run_workflow
- **主要调用**：`_snapshot_stub`、`_snap`、`run_workflow`、`events`、`types`、`assertIn`、`first`、`assertEqual`、`assertFalse`、`assertTrue`、`loads`、`Path`


<a id="fn-38"></a>
### `TestReadonlyLayers.test_readonly_violation_fails_stage_and_run`

- **定义**：`def test_readonly_violation_fails_stage_and_run(self)`
- **定义位置**：`tests/test_m4_wiring.py:507`（[查看源码](../../../../tests/test_m4_wiring.py#L507)）
- **种类与所属**：方法，属于类 `TestReadonlyLayers`（[TestReadonlyLayers](test_m4_wiring.py.md#cls-12)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：readonly violation fails stage and run；调用 _snap、_snapshot_stub、assertRaises
- **主要调用**：`_snap`、`_snapshot_stub`、`assertRaises`、`run_workflow`、`only_run_id`、`events`、`types`、`assertIn`、`first`、`assertEqual`、`run_row`、`assertTrue`


<a id="fn-39"></a>
### `TestReadonlyLayers.test_auto_mode_is_never_enabled`

- **定义**：`def test_auto_mode_is_never_enabled(self)`
- **定义位置**：`tests/test_m4_wiring.py:532`（[查看源码](../../../../tests/test_m4_wiring.py#L532)）
- **种类与所属**：方法，属于类 `TestReadonlyLayers`（[TestReadonlyLayers](test_m4_wiring.py.md#cls-12)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：auto mode is never enabled；调用 _patch、_snapshot_stub、_snap
- **主要调用**：`_patch`、`_snapshot_stub`、`_snap`、`run_workflow`、`events`、`first`、`assertIsNotNone`、`assertIsNone`、`assertFalse`、`assertIn`、`assertEqual`


<a id="fn-40"></a>
### `TestFailureMatrix.test_preflight_blocked_sets_blocked_terminal`

- **定义**：`def test_preflight_blocked_sets_blocked_terminal(self)`
- **定义位置**：`tests/test_m4_wiring.py:557`（[查看源码](../../../../tests/test_m4_wiring.py#L557)）
- **种类与所属**：方法，属于类 `TestFailureMatrix`（[TestFailureMatrix](test_m4_wiring.py.md#cls-13)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：preflight blocked sets blocked terminal；调用 _patch、assertRaises、run_workflow
- **主要调用**：`_patch`、`assertRaises`、`run_workflow`、`only_run_id`、`events`、`types`、`assertIn`、`first`、`assertEqual`、`run_row`


<a id="fn-41"></a>
### `TestFailureMatrix.test_preflight_blocked_sets_blocked_terminal.<locals>.boom`

- **定义**：`def boom(*args, **kwargs)`
- **定义位置**：`tests/test_m4_wiring.py:558`（[查看源码](../../../../tests/test_m4_wiring.py#L558)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `PlatformError`）
- **主要调用**：`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-42"></a>
### `TestFailureMatrix.test_unclassified_failure_carries_unknown_true`

- **定义**：`def test_unclassified_failure_carries_unknown_true(self)`
- **定义位置**：`tests/test_m4_wiring.py:583`（[查看源码](../../../../tests/test_m4_wiring.py#L583)）
- **种类与所属**：方法，属于类 `TestFailureMatrix`（[TestFailureMatrix](test_m4_wiring.py.md#cls-13)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unclassified failure carries unknown true；调用 RuntimeError、_snapshot_stub、_snap
- **主要调用**：`RuntimeError`、`_snapshot_stub`、`_snap`、`assertRaises`、`run_workflow`、`only_run_id`、`events`、`first`、`assertIsNotNone`、`assertTrue`、`assertEqual`、`run_row`


<a id="fn-43"></a>
### `TestFailureMatrix.test_turn_timeout_is_retryable_then_fails`

- **定义**：`def test_turn_timeout_is_retryable_then_fails(self)`
- **定义位置**：`tests/test_m4_wiring.py:602`（[查看源码](../../../../tests/test_m4_wiring.py#L602)）
- **种类与所属**：方法，属于类 `TestFailureMatrix`（[TestFailureMatrix](test_m4_wiring.py.md#cls-13)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：turn timeout is retryable then fails；调用 _patch、_snapshot_stub、_snap
- **主要调用**：`_patch`、`_snapshot_stub`、`_snap`、`assertRaises`、`run_workflow`、`only_run_id`、`events`、`first`、`assertEqual`、`assertIsNone`、`assertTrue`、`run_row`


<a id="fn-44"></a>
### `TestFailureMatrix.test_turn_timeout_is_retryable_then_fails.<locals>._TimeoutSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m4_wiring.py:604`（[查看源码](../../../../tests/test_m4_wiring.py#L604)）
- **种类与所属**：方法，属于类 `TestFailureMatrix.test_turn_timeout_is_retryable_then_fails.<locals>._TimeoutSession`（[TestFailureMatrix.test_turn_timeout_is_retryable_then_fails.<locals>._TimeoutSession](test_m4_wiring.py.md#cls-14)）；类基类：`FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Turn()`
- **作用**：方法 prompt（主要调用 `_Turn`；返回 _Turn()）
- **主要调用**：`_Turn`


<a id="fn-45"></a>
### `TestFailureMatrix.test_artifact_rejection_uses_matrix_event`

- **定义**：`def test_artifact_rejection_uses_matrix_event(self)`
- **定义位置**：`tests/test_m4_wiring.py:624`（[查看源码](../../../../tests/test_m4_wiring.py#L624)）
- **种类与所属**：方法，属于类 `TestFailureMatrix`（[TestFailureMatrix](test_m4_wiring.py.md#cls-13)）；类基类：`WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：artifact rejection uses matrix event；调用 _patch、_snapshot_stub、_snap
- **主要调用**：`_patch`、`_snapshot_stub`、`_snap`、`assertRaises`、`run_workflow`、`only_run_id`、`events`、`types`、`assertIn`、`first`、`assertEqual`、`assertIsNone`


<a id="fn-46"></a>
### `TestFailureMatrix.test_artifact_rejection_uses_matrix_event.<locals>.boom`

- **定义**：`def boom(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root)`
- **定义位置**：`tests/test_m4_wiring.py:625`（[查看源码](../../../../tests/test_m4_wiring.py#L625)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `declared_outputs` | — | — | 仅关键字参数 | 是 | — |
  | `upstream` | — | — | 仅关键字参数 | 是 | — |
  | `schema_root` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `PlatformError`）
- **主要调用**：`PlatformError`
- **可能抛出**：`PlatformError`
