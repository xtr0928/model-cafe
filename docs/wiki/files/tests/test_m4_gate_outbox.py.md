# `tests/test_m4_gate_outbox.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m4_gate_outbox.py) · 行数 832 · 类 18 · 函数/方法 51

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m4_gate_outbox.py`
- **语言/类型**：python
- **行数**：832
- **模块用途**：M4 接线单测（T5c：mustFix 门禁与 outbox）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4 接线单测（T5c：mustFix 门禁与 outbox）。

纯单元测试：不起真实 harness、不联网。git 基线、工作流解析、绑定、体检、
ACP 会话、产物收集、快照全部用桩替换，只验证接线本身：

- 评审缺 id 被补号，补号后的内容写回产物并进了修复阶段；
- 修复漏回应被门禁拦下并落 mustfix.gate.blocked，阶段 failed，run 置 blocked；
- 全部回应且验证 closed 时落 mustfix.gate.passed 并放行；
- 包里没有 gate 节点时只做解析与补号，不报错；
- 每个成功阶段 enqueue 两条 outbox 记录且带幂等线索；收尾 flush 一次；
- 没配置 sync_url 时 run.json 写明未启用。

运行：python3 tests/test_m4_gate_outbox.py
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.errors`、`core.events`、`runner`、`runner.state`、`sync`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 28 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 29 |
| `FAKE_TOKEN` | — | `'test-token-not-a-secret'` | 41 |
| `TOKEN_ENV` | — | `'TEST_M4_SYNC_TOKEN'` | 42 |
| `CONTENT` | — | `{}` | 45 |
| `FLUSH_CALLS` | — | `[]` | 48 |

## 类与继承

<a id="cls-0"></a>
### `_Port`

- **定义位置**：`tests/test_m4_gate_outbox.py:54`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L54)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `_Port`
- **方法**（1）：`__init__`


<a id="cls-1"></a>
### `_Node`

- **定义位置**：`tests/test_m4_gate_outbox.py:65`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L65)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `_Node`
- **类属性/常量**：`type` = `'agent_stage'`
- **方法**（1）：`__init__`


<a id="cls-2"></a>
### `_Flow`

- **定义位置**：`tests/test_m4_gate_outbox.py:86`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L86)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `_Flow`
- **方法**（1）：`__init__`


<a id="cls-3"></a>
### `_RoleBinding`

- **定义位置**：`tests/test_m4_gate_outbox.py:96`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L96)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `_RoleBinding`
- **方法**（1）：`__init__`


<a id="cls-4"></a>
### `_Bind`

- **定义位置**：`tests/test_m4_gate_outbox.py:103`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L103)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `_Bind`
- **方法**（1）：`__init__`


<a id="cls-5"></a>
### `_Report`

- **定义位置**：`tests/test_m4_gate_outbox.py:116`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L116)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `_Report`
- **类属性/常量**：`ok` = `True`、`blocked` = `[]`、`downgrades` = `[]`
- **方法**：无


<a id="cls-6"></a>
### `_Baseline`

- **定义位置**：`tests/test_m4_gate_outbox.py:122`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L122)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `_Baseline`
- **类属性/常量**：`created_repo` = `False`、`baseline_commit` = `'abc123'`、`branch` = `'main'`、`dirty_paths` = `[]`、`identity` = `{}`、`gitignore_written` = `False`、`gitignore_appended` = `[]`、`gitignore_missing` = `[]`
- **方法**：无


<a id="cls-7"></a>
### `_Turn`

- **定义位置**：`tests/test_m4_gate_outbox.py:133`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L133)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `_Turn`
- **方法**（1）：`__init__`


<a id="cls-8"></a>
### `FakeSession`

- **定义位置**：`tests/test_m4_gate_outbox.py:141`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L141)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：假 ACP 会话。
- **类属性/常量**：`instances` = `[]`
- **方法**（6）：`__init__`、`start`、`set_mode`、`prompt`、`close`、`frames_path`

<details><summary>docstring / 说明原文</summary>

```text
假 ACP 会话。
```
</details>


<a id="cls-9"></a>
### `_StubTransport`

- **定义位置**：`tests/test_m4_gate_outbox.py:179`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L179)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：假的传输层：记录请求，返回带回执的响应。
- **方法**（2）：`__init__`、`post`

<details><summary>docstring / 说明原文</summary>

```text
假的传输层：记录请求，返回带回执的响应。
```
</details>


<a id="cls-10"></a>
### `GateOutboxTestBase`

- **定义位置**：`tests/test_m4_gate_outbox.py:197`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L197)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：四个阶段的假流程：出方案 → 评审 → 修复 → 验证。
- **类属性/常量**：`REVIEW` = `{'verdict': 'needs_revision', 'summary': '要改', 'mustFix': [{`
- **方法**（17）：`setUp`、`tearDown`、`_patch`、`_install_stubs`、`_review_ids`、`_content_for`、`_nodes`、`_install_flow`、`run_workflow`、`only_run_id`、`events`、`types`、`first`、`all_of`、`run_row`、`stages`、`run_json`

<details><summary>docstring / 说明原文</summary>

```text
四个阶段的假流程：出方案 → 评审 → 修复 → 验证。
```
</details>


<a id="cls-11"></a>
### `_Artifact`

- **定义位置**：`tests/test_m4_gate_outbox.py:474`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L474)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `_Artifact`
- **方法**（2）：`__init__`、`to_dict`


<a id="cls-12"></a>
### `TestReviewIds`

- **定义位置**：`tests/test_m4_gate_outbox.py:509`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L509)）
- **继承自**：`GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `TestReviewIds`
- **方法**（2）：`test_missing_ids_are_generated_and_written_back`、`test_generated_ids_avoid_existing_numbers`


<a id="cls-13"></a>
### `TestGateBlocks`

- **定义位置**：`tests/test_m4_gate_outbox.py:570`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L570)）
- **继承自**：`GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `TestGateBlocks`
- **方法**（2）：`test_missing_response_is_blocked`、`test_open_verdict_is_blocked`


<a id="cls-14"></a>
### `TestGatePasses`

- **定义位置**：`tests/test_m4_gate_outbox.py:622`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L622)）
- **继承自**：`GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `TestGatePasses`
- **方法**（1）：`test_all_answered_and_closed_passes`


<a id="cls-15"></a>
### `TestNoGate`

- **定义位置**：`tests/test_m4_gate_outbox.py:653`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L653)）
- **继承自**：`GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `TestNoGate`
- **方法**（1）：`test_no_gate_node_only_parses`


<a id="cls-16"></a>
### `TestOutboxWiring`

- **定义位置**：`tests/test_m4_gate_outbox.py:673`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L673)）
- **继承自**：`GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `TestOutboxWiring`
- **方法**（6）：`test_each_stage_enqueues_two_records_with_idempotency`、`test_flush_happens_once_at_the_end`、`test_not_configured_writes_reason_to_run_json`、`test_failure_path_also_flushes_once`、`test_half_configured_is_not_enabled`、`test_token_env_without_value_is_not_enabled`


<a id="cls-17"></a>
### `TestTimeoutLimit`

- **定义位置**：`tests/test_m4_gate_outbox.py:820`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L820)）
- **继承自**：`GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）
- **所属文件**：[`tests/test_m4_gate_outbox.py`](test_m4_gate_outbox.py.md)
- **作用**：类 `TestTimeoutLimit`
- **方法**（1）：`test_outbox_has_timeout_limit`


## 函数与方法

<a id="fn-0"></a>
### `_Port.__init__`

- **定义**：`def __init__(self, port_id, *, kind = 'file', path = None, schema = None, required = True, from_ref = None)`
- **定义位置**：`tests/test_m4_gate_outbox.py:55`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L55)）
- **种类与所属**：方法，属于类 `_Port`（[_Port](test_m4_gate_outbox.py.md#cls-0)）；类基类：无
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

- **定义**：`def __init__(self, node_id, *, mode = 'readonly', role = 'writer', must_fix = False, gate = None, inputs = (), outputs = (), prompt = '')`
- **定义位置**：`tests/test_m4_gate_outbox.py:68`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L68)）
- **种类与所属**：方法，属于类 `_Node`（[_Node](test_m4_gate_outbox.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `node_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `mode` | — | `'readonly'` | 仅关键字参数 | 否 | — |
  | `role` | — | `'writer'` | 仅关键字参数 | 否 | — |
  | `must_fix` | — | `False` | 仅关键字参数 | 否 | — |
  | `gate` | — | `None` | 仅关键字参数 | 否 | — |
  | `inputs` | — | `()` | 仅关键字参数 | 否 | — |
  | `outputs` | — | `()` | 仅关键字参数 | 否 | — |
  | `prompt` | — | `''` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Node` 实例
- **主要调用**：`list`


<a id="fn-2"></a>
### `_Flow.__init__`

- **定义**：`def __init__(self, nodes)`
- **定义位置**：`tests/test_m4_gate_outbox.py:87`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L87)）
- **种类与所属**：方法，属于类 `_Flow`（[_Flow](test_m4_gate_outbox.py.md#cls-2)）；类基类：无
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
- **定义位置**：`tests/test_m4_gate_outbox.py:97`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L97)）
- **种类与所属**：方法，属于类 `_RoleBinding`（[_RoleBinding](test_m4_gate_outbox.py.md#cls-3)）；类基类：无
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
- **定义位置**：`tests/test_m4_gate_outbox.py:104`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L104)）
- **种类与所属**：方法，属于类 `_Bind`（[_Bind](test_m4_gate_outbox.py.md#cls-4)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Bind` 实例
- **主要调用**：`_RoleBinding`


<a id="fn-5"></a>
### `_Turn.__init__`

- **定义**：`def __init__(self, status = 'completed', text = '干完了')`
- **定义位置**：`tests/test_m4_gate_outbox.py:134`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L134)）
- **种类与所属**：方法，属于类 `_Turn`（[_Turn](test_m4_gate_outbox.py.md#cls-7)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `status` | — | `'completed'` | 位置参数 | 否 | — |
  | `text` | — | `'干完了'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Turn` 实例


<a id="fn-6"></a>
### `FakeSession.__init__`

- **定义**：`def __init__(self, **kwargs)`
- **定义位置**：`tests/test_m4_gate_outbox.py:146`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L146)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_gate_outbox.py.md#cls-8)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeSession` 实例
- **主要调用**：`append`


<a id="fn-7"></a>
### `FakeSession.start`

- **定义**：`def start(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:163`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L163)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_gate_outbox.py.md#cls-8)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 start


<a id="fn-8"></a>
### `FakeSession.set_mode`

- **定义**：`def set_mode(self, mode)`
- **定义位置**：`tests/test_m4_gate_outbox.py:166`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L166)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_gate_outbox.py.md#cls-8)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set mode


<a id="fn-9"></a>
### `FakeSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m4_gate_outbox.py:169`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L169)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_gate_outbox.py.md#cls-8)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Turn()`
- **作用**：方法 prompt（主要调用 `_Turn`；返回 _Turn()）
- **主要调用**：`_Turn`


<a id="fn-10"></a>
### `FakeSession.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:172`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L172)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_gate_outbox.py.md#cls-8)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close


<a id="fn-11"></a>
### `FakeSession.frames_path`

- **定义**：`def frames_path(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:175`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L175)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_gate_outbox.py.md#cls-8)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `Path`
- **作用**：方法 frames path（主要调用 `Path`；返回 Path）
- **主要调用**：`Path`


<a id="fn-12"></a>
### `_StubTransport.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:182`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L182)）
- **种类与所属**：方法，属于类 `_StubTransport`（[_StubTransport](test_m4_gate_outbox.py.md#cls-9)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_StubTransport` 实例


<a id="fn-13"></a>
### `_StubTransport.post`

- **定义**：`def post(self, path, body)`
- **定义位置**：`tests/test_m4_gate_outbox.py:185`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L185)）
- **种类与所属**：方法，属于类 `_StubTransport`（[_StubTransport](test_m4_gate_outbox.py.md#cls-9)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `body` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 post（主要调用 `append`、`len`；返回 dict）
- **主要调用**：`append`、`len`


<a id="fn-14"></a>
### `GateOutboxTestBase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:210`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L210)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `Path`、`mkdtemp`、`mkdir`、`dumps`）
- **主要调用**：`Path`、`mkdtemp`、`mkdir`、`dumps`、`clear`、`_install_stubs`


<a id="fn-15"></a>
### `GateOutboxTestBase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:233`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L233)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `items`、`setattr`、`pop`、`rmtree`）
- **主要调用**：`items`、`setattr`、`pop`、`rmtree`


<a id="fn-16"></a>
### `GateOutboxTestBase._patch`

- **定义**：`def _patch(self, holder, name, value)`
- **定义位置**：`tests/test_m4_gate_outbox.py:241`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L241)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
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


<a id="fn-17"></a>
### `GateOutboxTestBase._install_stubs`

- **定义**：`def _install_stubs(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:249`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L249)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 install stubs（主要调用 `_patch`）
- **主要调用**：`_patch`


<a id="fn-18"></a>
### `GateOutboxTestBase._install_stubs.<locals>.fake_collect`

- **定义**：`def fake_collect(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root)`
- **定义位置**：`tests/test_m4_gate_outbox.py:268`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L268)）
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

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：函数 fake collect（主要调用 `_content_for`、`append`、`_Artifact`；返回 变量 out）
- **主要调用**：`_content_for`、`append`、`_Artifact`


<a id="fn-19"></a>
### `GateOutboxTestBase._install_stubs.<locals>.fake_read`

- **定义**：`def fake_read(self, artifact_id)`
- **定义位置**：`tests/test_m4_gate_outbox.py:277`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L277)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `get()`
- **作用**：函数 fake read（主要调用 `get`；返回 get()）
- **主要调用**：`get`


<a id="fn-20"></a>
### `GateOutboxTestBase._install_stubs.<locals>.make_outbox`

- **定义**：`def make_outbox(events, *, base_url, token, transport = None, **kwargs)`
- **定义位置**：`tests/test_m4_gate_outbox.py:283`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L283)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `base_url` | — | — | 仅关键字参数 | 是 | — |
  | `token` | — | — | 仅关键字参数 | 是 | — |
  | `transport` | — | `None` | 仅关键字参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 box`
- **作用**：构造 outbox（主要调用 `Outbox`；返回 变量 box）
- **主要调用**：`Outbox`


<a id="fn-21"></a>
### `GateOutboxTestBase._install_stubs.<locals>.make_outbox.<locals>.counting_flush`

- **定义**：`def counting_flush(*args, **kw)`
- **定义位置**：`tests/test_m4_gate_outbox.py:288`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L288)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kw` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `original()`
- **作用**：函数 counting flush（主要调用 `append`、`original`；返回 original()）
- **主要调用**：`append`、`original`


<a id="fn-22"></a>
### `GateOutboxTestBase._review_ids`

- **定义**：`def _review_ids(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:298`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L298)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：评审产物的 mustFix id 列表（评审自己给的 + 平台补的），按出现顺序。
- **主要调用**：`get`、`isinstance`、`strip`、`append`、`set`、`len`、`add`

<details><summary>docstring / 说明原文</summary>

```text
评审产物的 mustFix id 列表（评审自己给的 + 平台补的），按出现顺序。

补号规则与平台 mustfix 一致：MF-<stage 末 6 位>-<n>，避开评审已有的号。
```
</details>


<a id="fn-23"></a>
### `GateOutboxTestBase._content_for`

- **定义**：`def _content_for(self, name, stage_id)`
- **定义位置**：`tests/test_m4_gate_outbox.py:333`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L333)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `encode() | dumps() | bytes`
- **作用**：内部辅助 content for（主要调用 `encode`、`dumps`、`_review_ids`、`enumerate`；返回 encode()/dumps()/bytes）
- **主要调用**：`encode`、`dumps`、`_review_ids`、`enumerate`、`append`


<a id="fn-24"></a>
### `GateOutboxTestBase._nodes`

- **定义**：`def _nodes(self, *, with_gate = True)`
- **定义位置**：`tests/test_m4_gate_outbox.py:377`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L377)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `with_gate` | — | `True` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 nodes`
- **作用**：内部辅助 nodes（主要调用 `_Node`、`_Port`、`append`；返回 变量 nodes）
- **主要调用**：`_Node`、`_Port`、`append`


<a id="fn-25"></a>
### `GateOutboxTestBase._install_flow`

- **定义**：`def _install_flow(self, *, with_gate = True)`
- **定义位置**：`tests/test_m4_gate_outbox.py:408`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L408)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `with_gate` | — | `True` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 install flow（主要调用 `_nodes`、`_patch`）
- **主要调用**：`_nodes`、`_patch`


<a id="fn-26"></a>
### `GateOutboxTestBase.run_workflow`

- **定义**：`def run_workflow(self, **kwargs)`
- **定义位置**：`tests/test_m4_gate_outbox.py:414`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L414)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `run_workflow()`
- **作用**：运行 workflow（主要调用 `dict`、`str`、`update`、`run_workflow`；返回 run_workflow()）
- **主要调用**：`dict`、`str`、`update`、`run_workflow`


<a id="fn-27"></a>
### `GateOutboxTestBase.only_run_id`

- **定义**：`def only_run_id(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:426`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L426)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 runs[0].name`
- **作用**：方法 only run id（主要调用 `sorted`、`assertEqual`、`len`；返回 属性 runs[0].name）
- **主要调用**：`sorted`、`assertEqual`、`len`


<a id="fn-28"></a>
### `GateOutboxTestBase.events`

- **定义**：`def events(self, run_id)`
- **定义位置**：`tests/test_m4_gate_outbox.py:431`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L431)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：方法 events（主要调用 `EventStore`、`mirror_path`、`close`、`read_text`；返回 变量 out）
- **主要调用**：`EventStore`、`mirror_path`、`close`、`read_text`、`strip`、`append`、`loads`


<a id="fn-29"></a>
### `GateOutboxTestBase.types`

- **定义**：`def types(self, events)`
- **定义位置**：`tests/test_m4_gate_outbox.py:443`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L443)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 types（返回 list/生成器）


<a id="fn-30"></a>
### `GateOutboxTestBase.first`

- **定义**：`def first(self, events, event_type)`
- **定义位置**：`tests/test_m4_gate_outbox.py:446`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L446)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 item | None`
- **作用**：方法 first（返回 变量 item/None）


<a id="fn-31"></a>
### `GateOutboxTestBase.all_of`

- **定义**：`def all_of(self, events, event_type)`
- **定义位置**：`tests/test_m4_gate_outbox.py:452`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L452)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 all of（返回 list/生成器）


<a id="fn-32"></a>
### `GateOutboxTestBase.run_row`

- **定义**：`def run_row(self, run_id)`
- **定义位置**：`tests/test_m4_gate_outbox.py:455`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L455)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `StateStore()`
- **作用**：运行 row（主要调用 `EventStore`、`StateStore`、`close`；返回 StateStore()）
- **主要调用**：`EventStore`、`StateStore`、`close`


<a id="fn-33"></a>
### `GateOutboxTestBase.stages`

- **定义**：`def stages(self, run_id)`
- **定义位置**：`tests/test_m4_gate_outbox.py:462`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L462)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `StateStore()`
- **作用**：方法 stages（主要调用 `EventStore`、`StateStore`、`close`；返回 StateStore()）
- **主要调用**：`EventStore`、`StateStore`、`close`


<a id="fn-34"></a>
### `GateOutboxTestBase.run_json`

- **定义**：`def run_json(self, run_id)`
- **定义位置**：`tests/test_m4_gate_outbox.py:469`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L469)）
- **种类与所属**：方法，属于类 `GateOutboxTestBase`（[GateOutboxTestBase](test_m4_gate_outbox.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `loads()`
- **作用**：运行 json（主要调用 `loads`、`read_text`；返回 loads()）
- **主要调用**：`loads`、`read_text`


<a id="fn-35"></a>
### `_Artifact.__init__`

- **定义**：`def __init__(self, name, content)`
- **定义位置**：`tests/test_m4_gate_outbox.py:475`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L475)）
- **种类与所属**：方法，属于类 `_Artifact`（[_Artifact](test_m4_gate_outbox.py.md#cls-11)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `content` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Artifact` 实例
- **主要调用**：`len`


<a id="fn-36"></a>
### `_Artifact.to_dict`

- **定义**：`def to_dict(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:484`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L484)）
- **种类与所属**：方法，属于类 `_Artifact`（[_Artifact](test_m4_gate_outbox.py.md#cls-11)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 to dict（返回 dict）


<a id="fn-37"></a>
### `_snap`

- **定义**：`def _snap(root)`
- **定义位置**：`tests/test_m4_gate_outbox.py:495`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L495)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `Snapshot()`
- **作用**：内部辅助 snap（主要调用 `Snapshot`、`str`；返回 Snapshot()）
- **主要调用**：`Snapshot`、`str`


<a id="fn-38"></a>
### `TestReviewIds.test_missing_ids_are_generated_and_written_back`

- **定义**：`def test_missing_ids_are_generated_and_written_back(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:510`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L510)）
- **种类与所属**：方法，属于类 `TestReviewIds`（[TestReviewIds](test_m4_gate_outbox.py.md#cls-12)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：评审缺 id 被补号，补号后的内容要进到修复阶段。
- **主要调用**：`_install_flow`、`run_workflow`、`events`、`types`、`assertIn`、`first`、`assertTrue`、`assertEqual`、`len`、`all_of`

<details><summary>docstring / 说明原文</summary>

```text
评审缺 id 被补号，补号后的内容要进到修复阶段。
```
</details>


<a id="fn-39"></a>
### `TestReviewIds.test_generated_ids_avoid_existing_numbers`

- **定义**：`def test_generated_ids_avoid_existing_numbers(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:540`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L540)）
- **种类与所属**：方法，属于类 `TestReviewIds`（[TestReviewIds](test_m4_gate_outbox.py.md#cls-12)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：评审自己给了 id 时，平台补的号避开它。
- **主要调用**：`_install_flow`、`run_workflow`、`events`、`first`、`assertIsNotNone`、`assertNotIn`、`assertEqual`、`len`、`assertIn`、`run_row`

<details><summary>docstring / 说明原文</summary>

```text
评审自己给了 id 时，平台补的号避开它。
```
</details>


<a id="fn-40"></a>
### `TestGateBlocks.test_missing_response_is_blocked`

- **定义**：`def test_missing_response_is_blocked(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:571`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L571)）
- **种类与所属**：方法，属于类 `TestGateBlocks`（[TestGateBlocks](test_m4_gate_outbox.py.md#cls-13)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：修复漏回应被门禁拦下：落 mustfix.gate.blocked，阶段 failed，run blocked。
- **主要调用**：`_install_flow`、`assertRaises`、`run_workflow`、`only_run_id`、`events`、`types`、`assertIn`、`assertNotIn`、`first`、`assertEqual`、`assertTrue`、`run_row`

<details><summary>docstring / 说明原文</summary>

```text
修复漏回应被门禁拦下：落 mustfix.gate.blocked，阶段 failed，run blocked。
```
</details>


<a id="fn-41"></a>
### `TestGateBlocks.test_open_verdict_is_blocked`

- **定义**：`def test_open_verdict_is_blocked(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:603`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L603)）
- **种类与所属**：方法，属于类 `TestGateBlocks`（[TestGateBlocks](test_m4_gate_outbox.py.md#cls-13)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：验证判 open 也拦下。
- **主要调用**：`_install_flow`、`assertRaises`、`run_workflow`、`only_run_id`、`events`、`first`、`assertIsNotNone`、`assertTrue`、`assertEqual`、`run_row`

<details><summary>docstring / 说明原文</summary>

```text
验证判 open 也拦下。
```
</details>


<a id="fn-42"></a>
### `TestGatePasses.test_all_answered_and_closed_passes`

- **定义**：`def test_all_answered_and_closed_passes(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:623`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L623)）
- **种类与所属**：方法，属于类 `TestGatePasses`（[TestGatePasses](test_m4_gate_outbox.py.md#cls-14)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：全部回应且验证 closed：落 mustfix.gate.passed 并放行。
- **主要调用**：`_install_flow`、`run_workflow`、`events`、`types`、`assertIn`、`assertNotIn`、`first`、`assertTrue`、`assertEqual`、`run_row`

<details><summary>docstring / 说明原文</summary>

```text
全部回应且验证 closed：落 mustfix.gate.passed 并放行。
```
</details>


<a id="fn-43"></a>
### `TestNoGate.test_no_gate_node_only_parses`

- **定义**：`def test_no_gate_node_only_parses(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:654`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L654)）
- **种类与所属**：方法，属于类 `TestNoGate`（[TestNoGate](test_m4_gate_outbox.py.md#cls-15)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：包里没有 gate 节点：只做解析与补号，不做门禁，也不报错。
- **主要调用**：`_install_flow`、`run_workflow`、`events`、`types`、`assertIn`、`assertNotIn`、`assertEqual`、`run_row`

<details><summary>docstring / 说明原文</summary>

```text
包里没有 gate 节点：只做解析与补号，不做门禁，也不报错。
```
</details>


<a id="fn-44"></a>
### `TestOutboxWiring.test_each_stage_enqueues_two_records_with_idempotency`

- **定义**：`def test_each_stage_enqueues_two_records_with_idempotency(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:674`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L674)）
- **种类与所属**：方法，属于类 `TestOutboxWiring`（[TestOutboxWiring](test_m4_gate_outbox.py.md#cls-16)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：每个成功阶段 enqueue 两条 outbox 记录，且带幂等线索。
- **主要调用**：`_StubTransport`、`_install_flow`、`run_workflow`、`EventStore`、`transaction`、`execute`、`dict`、`fetchall`、`close`、`assertEqual`、`len`、`sorted`

<details><summary>docstring / 说明原文</summary>

```text
每个成功阶段 enqueue 两条 outbox 记录，且带幂等线索。
```
</details>


<a id="fn-45"></a>
### `TestOutboxWiring.test_flush_happens_once_at_the_end`

- **定义**：`def test_flush_happens_once_at_the_end(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:728`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L728)）
- **种类与所属**：方法，属于类 `TestOutboxWiring`（[TestOutboxWiring](test_m4_gate_outbox.py.md#cls-16)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：run 收尾 flush 一次。
- **主要调用**：`_StubTransport`、`_install_flow`、`run_workflow`、`assertEqual`、`len`、`run_json`、`assertTrue`

<details><summary>docstring / 说明原文</summary>

```text
run 收尾 flush 一次。
```
</details>


<a id="fn-46"></a>
### `TestOutboxWiring.test_not_configured_writes_reason_to_run_json`

- **定义**：`def test_not_configured_writes_reason_to_run_json(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:747`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L747)）
- **种类与所属**：方法，属于类 `TestOutboxWiring`（[TestOutboxWiring](test_m4_gate_outbox.py.md#cls-16)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：没配置 sync_url 时 run.json 要写明未启用与原因。
- **主要调用**：`_StubTransport`、`_install_flow`、`run_workflow`、`run_json`、`assertFalse`、`assertTrue`、`assertIn`、`assertIsNone`、`assertEqual`、`len`

<details><summary>docstring / 说明原文</summary>

```text
没配置 sync_url 时 run.json 要写明未启用与原因。
```
</details>


<a id="fn-47"></a>
### `TestOutboxWiring.test_failure_path_also_flushes_once`

- **定义**：`def test_failure_path_also_flushes_once(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:769`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L769)）
- **种类与所属**：方法，属于类 `TestOutboxWiring`（[TestOutboxWiring](test_m4_gate_outbox.py.md#cls-16)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：run 失败（门禁拦下）时收尾也要 flush 一次。
- **主要调用**：`_StubTransport`、`_install_flow`、`assertRaises`、`run_workflow`、`only_run_id`、`assertEqual`、`len`、`run_json`、`assertTrue`

<details><summary>docstring / 说明原文</summary>

```text
run 失败（门禁拦下）时收尾也要 flush 一次。
```
</details>


<a id="fn-48"></a>
### `TestOutboxWiring.test_half_configured_is_not_enabled`

- **定义**：`def test_half_configured_is_not_enabled(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:791`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L791)）
- **种类与所属**：方法，属于类 `TestOutboxWiring`（[TestOutboxWiring](test_m4_gate_outbox.py.md#cls-16)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：只给一半参数不启用 outbox，且写明原因。
- **主要调用**：`_StubTransport`、`_install_flow`、`run_workflow`、`run_json`、`assertFalse`、`assertIn`

<details><summary>docstring / 说明原文</summary>

```text
只给一半参数不启用 outbox，且写明原因。
```
</details>


<a id="fn-49"></a>
### `TestOutboxWiring.test_token_env_without_value_is_not_enabled`

- **定义**：`def test_token_env_without_value_is_not_enabled(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:801`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L801)）
- **种类与所属**：方法，属于类 `TestOutboxWiring`（[TestOutboxWiring](test_m4_gate_outbox.py.md#cls-16)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：令牌环境变量没取值时不启用 outbox，且写明原因（不静默）。
- **主要调用**：`_StubTransport`、`pop`、`_install_flow`、`run_workflow`、`run_json`、`assertFalse`、`assertIn`、`assertNotIn`、`dumps`

<details><summary>docstring / 说明原文</summary>

```text
令牌环境变量没取值时不启用 outbox，且写明原因（不静默）。
```
</details>


<a id="fn-50"></a>
### `TestTimeoutLimit.test_outbox_has_timeout_limit`

- **定义**：`def test_outbox_has_timeout_limit(self)`
- **定义位置**：`tests/test_m4_gate_outbox.py:821`（[查看源码](../../../../tests/test_m4_gate_outbox.py#L821)）
- **种类与所属**：方法，属于类 `TestTimeoutLimit`（[TestTimeoutLimit](test_m4_gate_outbox.py.md#cls-17)）；类基类：`GateOutboxTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：outbox has timeout limit；调用 EventStore、Outbox、assertEqual
- **主要调用**：`EventStore`、`Outbox`、`assertEqual`、`close`
