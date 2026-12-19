# `tests/test_m6_queries.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m6_queries.py) · 行数 983 · 类 4 · 函数/方法 60

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m6_queries.py`
- **语言/类型**：python
- **行数**：983
- **模块用途**：平台助手的只读工具验收测试（M6 契约第 3 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
平台助手的只读工具验收测试（M6 契约第 3 节）。

运行：python3 tests/test_m6_queries.py

覆盖任务书验收栏要求的全部条目：12 个方法的返回形状与 trust／source、
上限超了抛错、不存在的 id 抛错、事件游标翻页与 types 过滤、门禁结论三种取值、
产物摘录的截断与"不是文本"、待批列表不含 params 的值、explain_error 对事件与
attempt 两种输入的矩阵分类、只读（调用前后事件数与表不变）、脱敏。

外加：MCP stdio 服务器起一次进程走 initialize → tools/list → tools/call。

所有产物都落在临时目录，不往工作区里写运行产物。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`unittest`、`assistant.queries`、`control.approvals`、`control.commands`、`core.errors`、`core.events`、`runner.artifacts`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 25 |
| `PLATFORM_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 36 |
| `HUMAN` | — | `{'type': 'human', 'id': 'xu'}` | 37 |
| `REVISION` | — | `'sha256:' + 'b' * 64` | 38 |
| `TOOL_NAMES` | — | `('list_agents', 'get_agent', 'get_agent_events', 'list_runs', 'get_run', 'get_stage', 'ge…` | 41 |
| `SOURCES` | — | `('events', 'state', 'artifacts', 'commands', 'approvals', 'flow')` | 57 |
| `TEXT_BODY` | — | `'第一行\\n第二行\\n第三行\\n' * 200` | 60 |
| `BINARY_BODY` | — | `bytes(range(256)) * 4` | 61 |

## 类与继承

<a id="cls-0"></a>
### `Fixture`

- **定义位置**：`tests/test_m6_queries.py:64`（[查看源码](../../../../tests/test_m6_queries.py#L64)）
- **继承自**：`object`
- **所属文件**：[`tests/test_m6_queries.py`](test_m6_queries.py.md)
- **作用**：一个不跑 harness 的平台数据目录。
- **方法**（8）：`__init__`、`_build_runs`、`_build_events`、`_build_artifacts`、`_build_command`、`close`、`event_count`、`table_counts`

<details><summary>docstring / 说明原文</summary>

```text
一个不跑 harness 的平台数据目录。

三条命令用来说明门禁结论的三种取值：
stg_1 门禁通过、stg_2 门禁拦下、stg_3 没有门禁事件、stg_4 先过后拦。
```
</details>


<a id="cls-1"></a>
### `QueryToolsCase`

- **定义位置**：`tests/test_m6_queries.py:352`（[查看源码](../../../../tests/test_m6_queries.py#L352)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_queries.py`](test_m6_queries.py.md)
- **作用**：12 个只读工具的行为。
- **方法**（41）：`setUp`、`tearDown`、`assert_precondition`、`test_every_return_has_trust_and_source`、`test_list_agents_shape`、`test_list_agents_filters`、`test_list_agents_unknown_filter_key_raises`、`test_list_agents_limit_over_max_raises`、`test_get_agent_shape`、`test_get_agent_missing_raises`、`test_get_agent_events_cursor_paging`、`test_get_agent_events_types_filter`、`test_get_agent_events_limit_over_max_raises`、`test_get_agent_events_missing_agent_raises`、`test_list_runs_shape`、`test_list_runs_unknown_filter_key_raises`、`test_list_runs_limit_over_max_raises`、`test_get_run_shape`、`test_get_run_missing_raises`、`test_get_stage_gate_verdict_three_values`、`test_get_stage_shape_and_readonly`、`test_get_stage_missing_raises`、`test_get_artifact_metadata_shape`、`test_get_artifact_metadata_missing_raises`、`test_read_artifact_excerpt_truncated`、`test_read_artifact_excerpt_not_text`、`test_read_artifact_excerpt_never_reads_workspace`、`test_read_artifact_excerpt_limits_raise`、`test_read_artifact_excerpt_missing_raises`、`test_list_pending_approvals_shape_without_params`、`test_get_command_shape_and_history`、`test_get_command_missing_raises`、`test_doctor_flow_shape`、`test_doctor_flow_missing_pkg_raises`、`test_explain_error_by_event`、`test_explain_error_by_attempt`、`test_explain_error_unknown_category_is_unknown`、`test_explain_error_missing_raises`、`test_all_tools_are_read_only`、`test_read_only_when_a_tool_raises`

<details><summary>docstring / 说明原文</summary>

```text
12 个只读工具的行为。
```
</details>


<a id="cls-2"></a>
### `EmptyPlatformCase`

- **定义位置**：`tests/test_m6_queries.py:769`（[查看源码](../../../../tests/test_m6_queries.py#L769)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_queries.py`](test_m6_queries.py.md)
- **作用**：只有事件、还没有任何投影表的数据目录：查询不许建表，也不许落事件。
- **方法**（4）：`setUp`、`tearDown`、`tables`、`test_queries_do_not_create_tables_or_events`

<details><summary>docstring / 说明原文</summary>

```text
只有事件、还没有任何投影表的数据目录：查询不许建表，也不许落事件。
```
</details>


<a id="cls-3"></a>
### `McpServerCase`

- **定义位置**：`tests/test_m6_queries.py:828`（[查看源码](../../../../tests/test_m6_queries.py#L828)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_queries.py`](test_m6_queries.py.md)
- **作用**：MCP stdio 服务器：initialize → tools/list → tools/call。
- **方法**（7）：`setUp`、`tearDown`、`start`、`call`、`test_server_protocol_roundtrip`、`test_server_rejects_unknown_tool_and_bad_args`、`test_server_requires_data_dir`

<details><summary>docstring / 说明原文</summary>

```text
MCP stdio 服务器：initialize → tools/list → tools/call。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `Fixture.__init__`

- **定义**：`def __init__(self, tmp)`
- **定义位置**：`tests/test_m6_queries.py:71`（[查看源码](../../../../tests/test_m6_queries.py#L71)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Fixture` 实例
- **主要调用**：`join`、`EventStore`、`StateStore`、`ArtifactStore`、`CommandStore`、`ApprovalStore`、`_build_runs`、`_build_events`、`_build_artifacts`、`_build_command`


<a id="fn-1"></a>
### `Fixture._build_runs`

- **定义**：`def _build_runs(self)`
- **定义位置**：`tests/test_m6_queries.py:87`（[查看源码](../../../../tests/test_m6_queries.py#L87)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 build runs（主要调用 `create_run`、`transition_run`、`create_stage`、`create_attempt`）
- **主要调用**：`create_run`、`transition_run`、`create_stage`、`create_attempt`


<a id="fn-2"></a>
### `Fixture._build_events`

- **定义**：`def _build_events(self)`
- **定义位置**：`tests/test_m6_queries.py:120`（[查看源码](../../../../tests/test_m6_queries.py#L120)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 build events（主要调用 `append`、`transition_attempt`、`range`）
- **主要调用**：`append`、`transition_attempt`、`range`


<a id="fn-3"></a>
### `Fixture._build_artifacts`

- **定义**：`def _build_artifacts(self)`
- **定义位置**：`tests/test_m6_queries.py:277`（[查看源码](../../../../tests/test_m6_queries.py#L277)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 build artifacts（主要调用 `stage_area`、`open`、`join`、`write`）
- **主要调用**：`stage_area`、`open`、`join`、`write`、`collect`


<a id="fn-4"></a>
### `Fixture._build_command`

- **定义**：`def _build_command(self)`
- **定义位置**：`tests/test_m6_queries.py:308`（[查看源码](../../../../tests/test_m6_queries.py#L308)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 build command（主要调用 `propose`、`get`、`request`）
- **主要调用**：`propose`、`get`、`request`


<a id="fn-5"></a>
### `Fixture.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/test_m6_queries.py:326`（[查看源码](../../../../tests/test_m6_queries.py#L326)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-6"></a>
### `Fixture.event_count`

- **定义**：`def event_count(self)`
- **定义位置**：`tests/test_m6_queries.py:333`（[查看源码](../../../../tests/test_m6_queries.py#L333)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `len()`
- **作用**：方法 event count（主要调用 `len`、`read`；返回 len()）
- **主要调用**：`len`、`read`


<a id="fn-7"></a>
### `Fixture.table_counts`

- **定义**：`def table_counts(self)`
- **定义位置**：`tests/test_m6_queries.py:336`（[查看源码](../../../../tests/test_m6_queries.py#L336)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](test_m6_queries.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 counts`
- **作用**：方法 table counts（主要调用 `transaction`、`execute`、`int`；返回 变量 counts）
- **主要调用**：`transaction`、`execute`、`int`


<a id="fn-8"></a>
### `QueryToolsCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_queries.py:355`（[查看源码](../../../../tests/test_m6_queries.py#L355)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`、`QueryTools`）
- **主要调用**：`mkdtemp`、`Fixture`、`QueryTools`


<a id="fn-9"></a>
### `QueryToolsCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_queries.py:360`（[查看源码](../../../../tests/test_m6_queries.py#L360)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-10"></a>
### `QueryToolsCase.assert_precondition`

- **定义**：`def assert_precondition(self, func, *args, **kwargs)`
- **定义位置**：`tests/test_m6_queries.py:363`（[查看源码](../../../../tests/test_m6_queries.py#L363)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `func` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `属性 caught.exception`
- **作用**：方法 assert precondition（主要调用 `assertRaises`、`func`、`assertEqual`；返回 属性 caught.exception）
- **主要调用**：`assertRaises`、`func`、`assertEqual`


<a id="fn-11"></a>
### `QueryToolsCase.test_every_return_has_trust_and_source`

- **定义**：`def test_every_return_has_trust_and_source(self)`
- **定义位置**：`tests/test_m6_queries.py:371`（[查看源码](../../../../tests/test_m6_queries.py#L371)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：every return has trust and source；调用 join、getattr、assertEqual
- **主要调用**：`join`、`getattr`、`assertEqual`、`get`、`assertIn`


<a id="fn-12"></a>
### `QueryToolsCase.test_list_agents_shape`

- **定义**：`def test_list_agents_shape(self)`
- **定义位置**：`tests/test_m6_queries.py:401`（[查看源码](../../../../tests/test_m6_queries.py#L401)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list agents shape；调用 list_agents、assertEqual、len
- **主要调用**：`list_agents`、`assertEqual`、`len`、`sorted`、`keys`


<a id="fn-13"></a>
### `QueryToolsCase.test_list_agents_filters`

- **定义**：`def test_list_agents_filters(self)`
- **定义位置**：`tests/test_m6_queries.py:430`（[查看源码](../../../../tests/test_m6_queries.py#L430)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list agents filters；调用 assertEqual、list_agents
- **主要调用**：`assertEqual`、`list_agents`


<a id="fn-14"></a>
### `QueryToolsCase.test_list_agents_unknown_filter_key_raises`

- **定义**：`def test_list_agents_unknown_filter_key_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:437`（[查看源码](../../../../tests/test_m6_queries.py#L437)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list agents unknown filter key raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-15"></a>
### `QueryToolsCase.test_list_agents_limit_over_max_raises`

- **定义**：`def test_list_agents_limit_over_max_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:440`（[查看源码](../../../../tests/test_m6_queries.py#L440)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list agents limit over max raises；调用 assert_precondition、assertEqual、list_agents
- **主要调用**：`assert_precondition`、`assertEqual`、`list_agents`


<a id="fn-16"></a>
### `QueryToolsCase.test_get_agent_shape`

- **定义**：`def test_get_agent_shape(self)`
- **定义位置**：`tests/test_m6_queries.py:447`（[查看源码](../../../../tests/test_m6_queries.py#L447)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get agent shape；调用 get_agent、assertEqual、assertTrue
- **主要调用**：`get_agent`、`assertEqual`、`assertTrue`、`sorted`、`keys`


<a id="fn-17"></a>
### `QueryToolsCase.test_get_agent_missing_raises`

- **定义**：`def test_get_agent_missing_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:469`（[查看源码](../../../../tests/test_m6_queries.py#L469)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get agent missing raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-18"></a>
### `QueryToolsCase.test_get_agent_events_cursor_paging`

- **定义**：`def test_get_agent_events_cursor_paging(self)`
- **定义位置**：`tests/test_m6_queries.py:474`（[查看源码](../../../../tests/test_m6_queries.py#L474)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get agent events cursor paging；调用 get_agent_events、assertEqual、assertTrue
- **主要调用**：`get_agent_events`、`assertEqual`、`assertTrue`、`all`、`len`、`set`


<a id="fn-19"></a>
### `QueryToolsCase.test_get_agent_events_types_filter`

- **定义**：`def test_get_agent_events_types_filter(self)`
- **定义位置**：`tests/test_m6_queries.py:487`（[查看源码](../../../../tests/test_m6_queries.py#L487)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get agent events types filter；调用 get_agent_events、assertTrue、assertEqual
- **主要调用**：`get_agent_events`、`assertTrue`、`assertEqual`


<a id="fn-20"></a>
### `QueryToolsCase.test_get_agent_events_limit_over_max_raises`

- **定义**：`def test_get_agent_events_limit_over_max_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:496`（[查看源码](../../../../tests/test_m6_queries.py#L496)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get agent events limit over max raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-21"></a>
### `QueryToolsCase.test_get_agent_events_missing_agent_raises`

- **定义**：`def test_get_agent_events_missing_agent_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:499`（[查看源码](../../../../tests/test_m6_queries.py#L499)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get agent events missing agent raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-22"></a>
### `QueryToolsCase.test_list_runs_shape`

- **定义**：`def test_list_runs_shape(self)`
- **定义位置**：`tests/test_m6_queries.py:504`（[查看源码](../../../../tests/test_m6_queries.py#L504)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list runs shape；调用 list_runs、assertEqual
- **主要调用**：`list_runs`、`assertEqual`


<a id="fn-23"></a>
### `QueryToolsCase.test_list_runs_unknown_filter_key_raises`

- **定义**：`def test_list_runs_unknown_filter_key_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:512`（[查看源码](../../../../tests/test_m6_queries.py#L512)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list runs unknown filter key raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-24"></a>
### `QueryToolsCase.test_list_runs_limit_over_max_raises`

- **定义**：`def test_list_runs_limit_over_max_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:515`（[查看源码](../../../../tests/test_m6_queries.py#L515)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list runs limit over max raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-25"></a>
### `QueryToolsCase.test_get_run_shape`

- **定义**：`def test_get_run_shape(self)`
- **定义位置**：`tests/test_m6_queries.py:518`（[查看源码](../../../../tests/test_m6_queries.py#L518)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get run shape；调用 get_run、assertEqual、len
- **主要调用**：`get_run`、`assertEqual`、`len`


<a id="fn-26"></a>
### `QueryToolsCase.test_get_run_missing_raises`

- **定义**：`def test_get_run_missing_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:524`（[查看源码](../../../../tests/test_m6_queries.py#L524)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get run missing raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-27"></a>
### `QueryToolsCase.test_get_stage_gate_verdict_three_values`

- **定义**：`def test_get_stage_gate_verdict_three_values(self)`
- **定义位置**：`tests/test_m6_queries.py:529`（[查看源码](../../../../tests/test_m6_queries.py#L529)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get stage gate verdict three values；调用 assertEqual、get_stage
- **主要调用**：`assertEqual`、`get_stage`


<a id="fn-28"></a>
### `QueryToolsCase.test_get_stage_shape_and_readonly`

- **定义**：`def test_get_stage_shape_and_readonly(self)`
- **定义位置**：`tests/test_m6_queries.py:536`（[查看源码](../../../../tests/test_m6_queries.py#L536)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get stage shape and readonly；调用 get_stage、assertEqual、len
- **主要调用**：`get_stage`、`assertEqual`、`len`


<a id="fn-29"></a>
### `QueryToolsCase.test_get_stage_missing_raises`

- **定义**：`def test_get_stage_missing_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:549`（[查看源码](../../../../tests/test_m6_queries.py#L549)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get stage missing raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-30"></a>
### `QueryToolsCase.test_get_artifact_metadata_shape`

- **定义**：`def test_get_artifact_metadata_shape(self)`
- **定义位置**：`tests/test_m6_queries.py:554`（[查看源码](../../../../tests/test_m6_queries.py#L554)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get artifact metadata shape；调用 get_artifact_metadata、assertEqual、assertTrue
- **主要调用**：`get_artifact_metadata`、`assertEqual`、`assertTrue`、`startswith`


<a id="fn-31"></a>
### `QueryToolsCase.test_get_artifact_metadata_missing_raises`

- **定义**：`def test_get_artifact_metadata_missing_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:561`（[查看源码](../../../../tests/test_m6_queries.py#L561)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get artifact metadata missing raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-32"></a>
### `QueryToolsCase.test_read_artifact_excerpt_truncated`

- **定义**：`def test_read_artifact_excerpt_truncated(self)`
- **定义位置**：`tests/test_m6_queries.py:564`（[查看源码](../../../../tests/test_m6_queries.py#L564)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：read artifact excerpt truncated；调用 len、encode、read_artifact_excerpt
- **主要调用**：`len`、`encode`、`read_artifact_excerpt`、`assertEqual`、`sorted`、`keys`、`assertTrue`、`assertFalse`、`endswith`


<a id="fn-33"></a>
### `QueryToolsCase.test_read_artifact_excerpt_not_text`

- **定义**：`def test_read_artifact_excerpt_not_text(self)`
- **定义位置**：`tests/test_m6_queries.py:595`（[查看源码](../../../../tests/test_m6_queries.py#L595)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：read artifact excerpt not text；调用 read_artifact_excerpt、assertIn、assertEqual
- **主要调用**：`read_artifact_excerpt`、`assertIn`、`assertEqual`、`len`


<a id="fn-34"></a>
### `QueryToolsCase.test_read_artifact_excerpt_never_reads_workspace`

- **定义**：`def test_read_artifact_excerpt_never_reads_workspace(self)`
- **定义位置**：`tests/test_m6_queries.py:601`（[查看源码](../../../../tests/test_m6_queries.py#L601)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：read artifact excerpt never reads workspace；调用 join、makedirs、open
- **主要调用**：`join`、`makedirs`、`open`、`write`、`read_artifact_excerpt`、`assertNotIn`、`assertIn`


<a id="fn-35"></a>
### `QueryToolsCase.test_read_artifact_excerpt_limits_raise`

- **定义**：`def test_read_artifact_excerpt_limits_raise(self)`
- **定义位置**：`tests/test_m6_queries.py:610`（[查看源码](../../../../tests/test_m6_queries.py#L610)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：read artifact excerpt limits raise；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-36"></a>
### `QueryToolsCase.test_read_artifact_excerpt_missing_raises`

- **定义**：`def test_read_artifact_excerpt_missing_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:624`（[查看源码](../../../../tests/test_m6_queries.py#L624)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：read artifact excerpt missing raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-37"></a>
### `QueryToolsCase.test_list_pending_approvals_shape_without_params`

- **定义**：`def test_list_pending_approvals_shape_without_params(self)`
- **定义位置**：`tests/test_m6_queries.py:629`（[查看源码](../../../../tests/test_m6_queries.py#L629)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list pending approvals shape without params；调用 list_pending_approvals、assertEqual、sorted
- **主要调用**：`list_pending_approvals`、`assertEqual`、`sorted`、`keys`、`assertTrue`、`dumps`、`assertNotIn`


<a id="fn-38"></a>
### `QueryToolsCase.test_get_command_shape_and_history`

- **定义**：`def test_get_command_shape_and_history(self)`
- **定义位置**：`tests/test_m6_queries.py:658`（[查看源码](../../../../tests/test_m6_queries.py#L658)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get command shape and history；调用 get_command、assertEqual、assertTrue
- **主要调用**：`get_command`、`assertEqual`、`assertTrue`、`sorted`、`keys`


<a id="fn-39"></a>
### `QueryToolsCase.test_get_command_missing_raises`

- **定义**：`def test_get_command_missing_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:671`（[查看源码](../../../../tests/test_m6_queries.py#L671)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get command missing raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-40"></a>
### `QueryToolsCase.test_doctor_flow_shape`

- **定义**：`def test_doctor_flow_shape(self)`
- **定义位置**：`tests/test_m6_queries.py:676`（[查看源码](../../../../tests/test_m6_queries.py#L676)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：doctor flow shape；调用 join、doctor_flow、assertEqual
- **主要调用**：`join`、`doctor_flow`、`assertEqual`、`assertIsInstance`、`assertIn`


<a id="fn-41"></a>
### `QueryToolsCase.test_doctor_flow_missing_pkg_raises`

- **定义**：`def test_doctor_flow_missing_pkg_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:688`（[查看源码](../../../../tests/test_m6_queries.py#L688)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：doctor flow missing pkg raises；调用 assert_precondition、join
- **主要调用**：`assert_precondition`、`join`


<a id="fn-42"></a>
### `QueryToolsCase.test_explain_error_by_event`

- **定义**：`def test_explain_error_by_event(self)`
- **定义位置**：`tests/test_m6_queries.py:693`（[查看源码](../../../../tests/test_m6_queries.py#L693)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：explain error by event；调用 explain_error、assertEqual、assertTrue
- **主要调用**：`explain_error`、`assertEqual`、`assertTrue`、`assertIsNone`、`assertFalse`


<a id="fn-43"></a>
### `QueryToolsCase.test_explain_error_by_attempt`

- **定义**：`def test_explain_error_by_attempt(self)`
- **定义位置**：`tests/test_m6_queries.py:708`（[查看源码](../../../../tests/test_m6_queries.py#L708)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：explain error by attempt；调用 explain_error、assertEqual、assertTrue
- **主要调用**：`explain_error`、`assertEqual`、`assertTrue`


<a id="fn-44"></a>
### `QueryToolsCase.test_explain_error_unknown_category_is_unknown`

- **定义**：`def test_explain_error_unknown_category_is_unknown(self)`
- **定义位置**：`tests/test_m6_queries.py:716`（[查看源码](../../../../tests/test_m6_queries.py#L716)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：explain error unknown category is unknown；调用 explain_error、assertEqual、assertTrue
- **主要调用**：`explain_error`、`assertEqual`、`assertTrue`、`assertFalse`


<a id="fn-45"></a>
### `QueryToolsCase.test_explain_error_missing_raises`

- **定义**：`def test_explain_error_missing_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:724`（[查看源码](../../../../tests/test_m6_queries.py#L724)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：explain error missing raises；调用 assert_precondition
- **主要调用**：`assert_precondition`


<a id="fn-46"></a>
### `QueryToolsCase.test_all_tools_are_read_only`

- **定义**：`def test_all_tools_are_read_only(self)`
- **定义位置**：`tests/test_m6_queries.py:729`（[查看源码](../../../../tests/test_m6_queries.py#L729)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：all tools are read only；调用 event_count、table_counts、list_agents
- **主要调用**：`event_count`、`table_counts`、`list_agents`、`get_agent`、`get_agent_events`、`list_runs`、`get_run`、`get_stage`、`get_artifact_metadata`、`read_artifact_excerpt`、`list_pending_approvals`、`get_command`


<a id="fn-47"></a>
### `QueryToolsCase.test_read_only_when_a_tool_raises`

- **定义**：`def test_read_only_when_a_tool_raises(self)`
- **定义位置**：`tests/test_m6_queries.py:749`（[查看源码](../../../../tests/test_m6_queries.py#L749)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：read only when a tool raises；调用 event_count、table_counts、assert_precondition
- **主要调用**：`event_count`、`table_counts`、`assert_precondition`、`assertEqual`


<a id="fn-48"></a>
### `QueryToolsCase.test_results_are_redacted`

- **定义**：`def test_results_are_redacted(self)`
- **定义位置**：`tests/test_m6_queries.py:759`（[查看源码](../../../../tests/test_m6_queries.py#L759)）
- **种类与所属**：方法，属于类 `QueryToolsCase`（[QueryToolsCase](test_m6_queries.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：results are redacted；调用 get_agent_events、assertEqual、assertIn
- **主要调用**：`get_agent_events`、`assertEqual`、`assertIn`、`assertNotIn`、`dumps`


<a id="fn-49"></a>
### `EmptyPlatformCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_queries.py:772`（[查看源码](../../../../tests/test_m6_queries.py#L772)）
- **种类与所属**：方法，属于类 `EmptyPlatformCase`（[EmptyPlatformCase](test_m6_queries.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`EventStore`、`append`）
- **主要调用**：`mkdtemp`、`join`、`EventStore`、`append`、`QueryTools`


<a id="fn-50"></a>
### `EmptyPlatformCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_queries.py:794`（[查看源码](../../../../tests/test_m6_queries.py#L794)）
- **种类与所属**：方法，属于类 `EmptyPlatformCase`（[EmptyPlatformCase](test_m6_queries.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-51"></a>
### `EmptyPlatformCase.tables`

- **定义**：`def tables(self)`
- **定义位置**：`tests/test_m6_queries.py:801`（[查看源码](../../../../tests/test_m6_queries.py#L801)）
- **种类与所属**：方法，属于类 `EmptyPlatformCase`（[EmptyPlatformCase](test_m6_queries.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sorted()`
- **作用**：方法 tables（主要调用 `transaction`、`execute`、`sorted`；返回 sorted()）
- **主要调用**：`transaction`、`execute`、`sorted`


<a id="fn-52"></a>
### `EmptyPlatformCase.test_queries_do_not_create_tables_or_events`

- **定义**：`def test_queries_do_not_create_tables_or_events(self)`
- **定义位置**：`tests/test_m6_queries.py:808`（[查看源码](../../../../tests/test_m6_queries.py#L808)）
- **种类与所属**：方法，属于类 `EmptyPlatformCase`（[EmptyPlatformCase](test_m6_queries.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：queries do not create tables or events；调用 tables、len、read
- **主要调用**：`tables`、`len`、`read`、`assertEqual`、`list_agents`、`list_runs`、`list_pending_approvals`、`assertRaises`、`call`


<a id="fn-53"></a>
### `McpServerCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_queries.py:831`（[查看源码](../../../../tests/test_m6_queries.py#L831)）
- **种类与所属**：方法，属于类 `McpServerCase`（[McpServerCase](test_m6_queries.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`Fixture`）
- **主要调用**：`mkdtemp`、`Fixture`


<a id="fn-54"></a>
### `McpServerCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_queries.py:836`（[查看源码](../../../../tests/test_m6_queries.py#L836)）
- **种类与所属**：方法，属于类 `McpServerCase`（[McpServerCase](test_m6_queries.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`terminate`、`wait`、`rmtree`）
- **主要调用**：`close`、`terminate`、`wait`、`rmtree`


<a id="fn-55"></a>
### `McpServerCase.start`

- **定义**：`def start(self)`
- **定义位置**：`tests/test_m6_queries.py:854`（[查看源码](../../../../tests/test_m6_queries.py#L854)）
- **种类与所属**：方法，属于类 `McpServerCase`（[McpServerCase](test_m6_queries.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 start（主要调用 `Popen`、`join`）
- **主要调用**：`Popen`、`join`


<a id="fn-56"></a>
### `McpServerCase.call`

- **定义**：`def call(self, msg)`
- **定义位置**：`tests/test_m6_queries.py:869`（[查看源码](../../../../tests/test_m6_queries.py#L869)）
- **种类与所属**：方法，属于类 `McpServerCase`（[McpServerCase](test_m6_queries.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `loads()`
- **作用**：方法 call（主要调用 `write`、`dumps`、`flush`、`readline`；返回 loads()）
- **主要调用**：`write`、`dumps`、`flush`、`readline`、`assertTrue`、`loads`


<a id="fn-57"></a>
### `McpServerCase.test_server_protocol_roundtrip`

- **定义**：`def test_server_protocol_roundtrip(self)`
- **定义位置**：`tests/test_m6_queries.py:876`（[查看源码](../../../../tests/test_m6_queries.py#L876)）
- **种类与所属**：方法，属于类 `McpServerCase`（[McpServerCase](test_m6_queries.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：server protocol roundtrip；调用 start、call、assertIn
- **主要调用**：`start`、`call`、`assertIn`、`assertEqual`、`len`、`sorted`、`assertTrue`、`get`


<a id="fn-58"></a>
### `McpServerCase.test_server_rejects_unknown_tool_and_bad_args`

- **定义**：`def test_server_rejects_unknown_tool_and_bad_args(self)`
- **定义位置**：`tests/test_m6_queries.py:937`（[查看源码](../../../../tests/test_m6_queries.py#L937)）
- **种类与所属**：方法，属于类 `McpServerCase`（[McpServerCase](test_m6_queries.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：server rejects unknown tool and bad args；调用 start、call、assertIn
- **主要调用**：`start`、`call`、`assertIn`


<a id="fn-59"></a>
### `McpServerCase.test_server_requires_data_dir`

- **定义**：`def test_server_requires_data_dir(self)`
- **定义位置**：`tests/test_m6_queries.py:966`（[查看源码](../../../../tests/test_m6_queries.py#L966)）
- **种类与所属**：方法，属于类 `McpServerCase`（[McpServerCase](test_m6_queries.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：server requires data dir；调用 dict、pop、Popen
- **主要调用**：`dict`、`pop`、`Popen`、`join`、`communicate`、`assertEqual`、`assertIn`
