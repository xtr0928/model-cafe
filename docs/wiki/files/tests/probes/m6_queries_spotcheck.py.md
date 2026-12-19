# `tests/probes/m6_queries_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m6_queries_spotcheck.py) · 行数 612 · 类 1 · 函数/方法 14

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m6_queries_spotcheck.py`
- **语言/类型**：python
- **行数**：612
- **模块用途**：M6-T1 助手只读工具的独立抽查（主会话写）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M6-T1 助手只读工具的独立抽查（主会话写）。

用法：python3 tests/probes/m6_queries_spotcheck.py

按 M6 契约第 3 节与 tasks/m6/T1-readonly-tools.md 的**契约条文**断言，
不复用 tests/test_m6_queries.py 的任何判定代码，夹具也另建一套。
任何一项对不上就打印 FAIL 行并以非零退出。
```
</details>

## 依赖导入

`json`、`os`、`re`、`shutil`、`subprocess`、`sys`、`tempfile`、`assistant.queries`、`control.approvals`、`control.commands`、`core.errors`、`core.events`、`runner.artifacts`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 20 |
| `PLATFORM_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 31 |
| `HUMAN` | — | `{'type': 'human', 'id': 'xu'}` | 32 |
| `REVISION` | — | `'sha256:' + 'c' * 64` | 33 |
| `TOOL_NAMES` | — | `('list_agents', 'get_agent', 'get_agent_events', 'list_runs', 'get_run', 'get_stage', 'ge…` | 35 |
| `SOURCES` | — | `('events', 'state', 'artifacts', 'commands', 'approvals', 'flow')` | 40 |
| `TEXT_BODY` | — | `'审查意见：这一条要改。\\n' * 400` | 42 |
| `BINARY_BODY` | — | `bytes(range(256)) * 8` | 43 |
| `PARAM_MARK` | — | `'/tmp/DISTINCTIVE_PARAM_MARKER_VALUE'` | 44 |
| `SECRET` | — | `'sk-ABCDEFGH12345678'` | 45 |
| `PASS` | — | `[]` | 47 |
| `FAIL` | — | `[]` | 48 |

## 类与继承

<a id="cls-0"></a>
### `Fixture`

- **定义位置**：`tests/probes/m6_queries_spotcheck.py:71`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L71)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/m6_queries_spotcheck.py`](m6_queries_spotcheck.py.md)
- **作用**：类 `Fixture`
- **方法**（9）：`__init__`、`_runs`、`_events`、`_artifacts`、`_command`、`event_count`、`table_counts`、`file_listing`、`close`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, ok, detail = '')`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:51`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L51)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `ok` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `append`、`print`）
- **主要调用**：`append`、`print`


<a id="fn-1"></a>
### `raises_precondition`

- **定义**：`def raises_precondition(fn, *args, **kwargs)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:60`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L60)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fn` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 raises precondition（主要调用 `fn`、`str`、`type`；返回 tuple）
- **主要调用**：`fn`、`str`、`type`


<a id="fn-2"></a>
### `Fixture.__init__`

- **定义**：`def __init__(self, tmp)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:72`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L72)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](m6_queries_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Fixture` 实例
- **主要调用**：`join`、`makedirs`、`EventStore`、`StateStore`、`ArtifactStore`、`CommandStore`、`ApprovalStore`、`_runs`、`_events`、`_artifacts`、`_command`


<a id="fn-3"></a>
### `Fixture._runs`

- **定义**：`def _runs(self)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:87`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L87)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](m6_queries_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 runs（主要调用 `create_run`、`transition_run`、`create_stage`、`create_attempt`）
- **主要调用**：`create_run`、`transition_run`、`create_stage`、`create_attempt`


<a id="fn-4"></a>
### `Fixture._events`

- **定义**：`def _events(self)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:100`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L100)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](m6_queries_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 events（主要调用 `append`、`transition_attempt`、`range`）
- **主要调用**：`append`、`transition_attempt`、`range`


<a id="fn-5"></a>
### `Fixture._artifacts`

- **定义**：`def _artifacts(self)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:163`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L163)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](m6_queries_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 artifacts（主要调用 `stage_area`、`open`、`join`、`write`）
- **主要调用**：`stage_area`、`open`、`join`、`write`、`collect`


<a id="fn-6"></a>
### `Fixture._command`

- **定义**：`def _command(self)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:191`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L191)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](m6_queries_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 command（主要调用 `propose`、`get`、`AssertionError`、`request`）
- **主要调用**：`propose`、`get`、`AssertionError`、`request`
- **可能抛出**：`AssertionError`


<a id="fn-7"></a>
### `Fixture.event_count`

- **定义**：`def event_count(self)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:209`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L209)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](m6_queries_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `len()`
- **作用**：方法 event count（主要调用 `len`、`read`；返回 len()）
- **主要调用**：`len`、`read`


<a id="fn-8"></a>
### `Fixture.table_counts`

- **定义**：`def table_counts(self)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:212`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L212)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](m6_queries_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：方法 table counts（主要调用 `transaction`、`execute`、`int`；返回 变量 out）
- **主要调用**：`transaction`、`execute`、`int`


<a id="fn-9"></a>
### `Fixture.file_listing`

- **定义**：`def file_listing(self)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:220`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L220)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](m6_queries_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sorted()`
- **作用**：方法 file listing（主要调用 `walk`、`endswith`、`join`、`append`；返回 sorted()）
- **主要调用**：`walk`、`endswith`、`join`、`append`、`relpath`、`getsize`、`sorted`


<a id="fn-10"></a>
### `Fixture.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:230`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L230)）
- **种类与所属**：方法，属于类 `Fixture`（[Fixture](m6_queries_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `close`）
- **主要调用**：`close`


<a id="fn-11"></a>
### `mcp_call`

- **定义**：`def mcp_call(data_dir, requests, profiles_dir = None)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:238`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L238)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data_dir` | — | — | 位置参数 | 是 | — |
  | `requests` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：起一次助手服务器，按顺序发请求，收齐响应后退出。
- **主要调用**：`join`、`Popen`、`dumps`、`communicate`、`kill`、`splitlines`、`strip`、`append`、`loads`

<details><summary>docstring / 说明原文</summary>

```text
起一次助手服务器，按顺序发请求，收齐响应后退出。
```
</details>


<a id="fn-12"></a>
### `by_id`

- **定义**：`def by_id(responses, msg_id)`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:265`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L265)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `responses` | — | — | 位置参数 | 是 | — |
  | `msg_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 item | None`
- **作用**：函数 by id（主要调用 `get`；返回 变量 item/None）
- **主要调用**：`get`


<a id="fn-13"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m6_queries_spotcheck.py:273`（[查看源码](../../../../../tests/probes/m6_queries_spotcheck.py#L273)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `mkdtemp`、`Fixture`、`QueryTools`、`join`；返回 int）
- **主要调用**：`mkdtemp`、`Fixture`、`QueryTools`、`join`、`callable`、`getattr`、`check`、`exists`、`list_agents`、`get_agent`、`get_agent_events`、`list_runs`
