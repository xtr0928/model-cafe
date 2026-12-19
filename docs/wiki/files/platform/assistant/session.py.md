# `platform/assistant/session.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/assistant/session.py) · 行数 427 · 类 3 · 函数/方法 22

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/assistant/session.py`
- **语言/类型**：python
- **行数**：427
- **模块用途**：平台助手的独立会话（M6 契约第 6 节、T4）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
平台助手的独立会话（M6 契约第 6 节、T4）。

- 用平台自己的 host.acp.AcpSession 起一个**独立会话**：
  - 独立 cwd（临时空目录，**不给 worktree**）；
  - MCP 配置**只挂** platform/mcp/assistant_server.py（data_dir 指向本机事件库）；
  - 模式锁走 readonly → plan 的显式映射（M4 第 19 条；锁上会挡工具时退回补偿档）。
- **权限策略**：只放行 toolCall.title **精确等于** mcp__cafe-assistant__<工具名> 的请求；
  shell、文件写、任何第三方 MCP 一律拒绝。不许按子串匹配放行。
- 助手会话自己的事件落**同一个事件库**，只用这四个类型：
  assistant.session.started / assistant.session.ended / assistant.tool.called /
  assistant.tool.denied（外加 T2 的 assistant.command.proposed）。原始协议帧落帧日志，不进事件。
- **助手挂了不影响工作 Agent**：cwd、worktree、进程完全独立。
- [assistant] 段缺失或 enabled=false → PlatformError(PRECONDITION_FAILED)，写明「助手未启用」。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`re`、`shutil`、`sys`、`threading`、`uuid`、`pathlib`、`assistant.propose`、`assistant.prompt`、`core.errors`、`core.events`、`core.ids`、`host.acp`、`host.dialects.kimi`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 30 |
| `_MCP_DIR` | — | `os.path.join(_PLATFORM_DIR, 'mcp')` | 33 |
| `__all__` | — | `['AssistantSession', 'MCP_SERVER_NAME', 'TOOL_PREFIX', 'EVENT_STARTED', 'EVENT_ENDED', 'E…` | 45 |
| `ASSISTANT_SERVER` | — | `os.path.join(_MCP_DIR, 'assistant_server.py')` | 55 |
| `MCP_SERVER_NAME` | — | `'cafe-assistant'` | 56 |
| `TOOL_PREFIX` | — | `'mcp__cafe-assistant__'` | 57 |
| `EVENT_STARTED` | — | `'assistant.session.started'` | 59 |
| `EVENT_ENDED` | — | `'assistant.session.ended'` | 60 |
| `EVENT_TOOL_CALLED` | — | `'assistant.tool.called'` | 61 |
| `EVENT_TOOL_DENIED` | — | `'assistant.tool.denied'` | 62 |
| `_ALLOWED_EVENT_TYPES` | — | `frozenset({EVENT_STARTED, EVENT_ENDED, EVENT_TOOL_CALLED, EVENT_TOOL_DENIED})` | 64 |
| `_EVENT_ID_RE` | — | `re.compile('\\\\bevt_[0-9A-Z]{26}\\\\b')` | 68 |
| `_ATTEMPT_ID_RE` | — | `re.compile('\\\\batt_[0-9A-Z]{26}\\\\b')` | 69 |
| `_NO_TOOL_EXECUTION_RE` | — | `re.compile('no\\\\s+tool\\\\s+execution\|不能执行工具', re.I)` | 70 |
| `MODE_ID_READONLY` | — | `'plan'` | 73 |

## 类与继承

<a id="cls-0"></a>
### `_DecisionLog`

- **定义位置**：`platform/assistant/session.py:111`（[查看源码](../../../../../platform/assistant/session.py#L111)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/assistant/session.py`](session.py.md)
- **作用**：线程安全地记下每次权限裁决（泵线程调用，调用方线程落事件）。
- **方法**（3）：`__init__`、`add`、`drain`

<details><summary>docstring / 说明原文</summary>

```text
线程安全地记下每次权限裁决（泵线程调用，调用方线程落事件）。
```
</details>


<a id="cls-1"></a>
### `_QuietSink`

- **定义位置**：`platform/assistant/session.py:129`（[查看源码](../../../../../platform/assistant/session.py#L129)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/assistant/session.py`](session.py.md)
- **作用**：给 AcpSession 的事件出口：把它的内部事件全部丢掉，只留帧日志路径。
- **方法**（3）：`__init__`、`mirror_path`、`append`

<details><summary>docstring / 说明原文</summary>

```text
给 AcpSession 的事件出口：把它的内部事件全部丢掉，只留帧日志路径。

助手会话的事件类型是封闭的四个 assistant.*；AcpSession 内部的
process.*／acp.*／turn.* 等不进事件库（原始帧仍落帧日志）。
```
</details>


<a id="cls-2"></a>
### `AssistantSession`

- **定义位置**：`platform/assistant/session.py:148`（[查看源码](../../../../../platform/assistant/session.py#L148)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/assistant/session.py`](session.py.md)
- **作用**：一个独立的助手会话（只读工具 + 只能提议写操作）。
- **方法**（12）：`__init__`、`_new_workdir`、`_binary`、`_mcp_servers`、`_emit`、`_policy`、`_try_plan_lock`、`_tool_still_callable`、`_ensure_session`、`ask`、`_cited_ids`、`close`

<details><summary>docstring / 说明原文</summary>

```text
一个独立的助手会话（只读工具 + 只能提议写操作）。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `tool_names`

- **定义**：`def tool_names()`
- **定义位置**：`platform/assistant/session.py:76`（[查看源码](../../../../../platform/assistant/session.py#L76)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `list | list/生成器`
- **作用**：assistant_server 提供的只读工具名（坏名字源：同一个模块）。
- **主要调用**：`get`、`getattr`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
assistant_server 提供的只读工具名（坏名字源：同一个模块）。
```
</details>


<a id="fn-1"></a>
### `allowed_tool_titles`

- **定义**：`def allowed_tool_titles(names = None)`
- **定义位置**：`platform/assistant/session.py:85`（[查看源码](../../../../../platform/assistant/session.py#L85)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `names` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：允许放行的 toolCall.title 精确集合。
- **主要调用**：`tool_names`、`str`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
允许放行的 toolCall.title 精确集合。
```
</details>


<a id="fn-2"></a>
### `_allow_decision`

- **定义**：`def _allow_decision(params)`
- **定义位置**：`platform/assistant/session.py:91`（[查看源码](../../../../../platform/assistant/session.py#L91)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | dict`
- **作用**：从权限选项里挑一个允许类选项，返回 ACP outcome。
- **主要调用**：`isinstance`、`get`、`str`、`endswith`

<details><summary>docstring / 说明原文</summary>

```text
从权限选项里挑一个允许类选项，返回 ACP outcome。
```
</details>


<a id="fn-3"></a>
### `_DecisionLog.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`platform/assistant/session.py:114`（[查看源码](../../../../../platform/assistant/session.py#L114)）
- **种类与所属**：方法，属于类 `_DecisionLog`（[_DecisionLog](session.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_DecisionLog` 实例
- **主要调用**：`Lock`


<a id="fn-4"></a>
### `_DecisionLog.add`

- **定义**：`def add(self, item)`
- **定义位置**：`platform/assistant/session.py:118`（[查看源码](../../../../../platform/assistant/session.py#L118)）
- **种类与所属**：方法，属于类 `_DecisionLog`（[_DecisionLog](session.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `item` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 add（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-5"></a>
### `_DecisionLog.drain`

- **定义**：`def drain(self)`
- **定义位置**：`platform/assistant/session.py:122`（[查看源码](../../../../../platform/assistant/session.py#L122)）
- **种类与所属**：方法，属于类 `_DecisionLog`（[_DecisionLog](session.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 items`
- **作用**：方法 drain（主要调用 `list`；返回 变量 items）
- **主要调用**：`list`


<a id="fn-6"></a>
### `_QuietSink.__init__`

- **定义**：`def __init__(self, store, counters)`
- **定义位置**：`platform/assistant/session.py:136`（[查看源码](../../../../../platform/assistant/session.py#L136)）
- **种类与所属**：方法，属于类 `_QuietSink`（[_QuietSink](session.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `store` | — | — | 位置参数 | 是 | — |
  | `counters` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_QuietSink` 实例


<a id="fn-7"></a>
### `_QuietSink.mirror_path`

- **定义**：`def mirror_path(self, run_id)`
- **定义位置**：`platform/assistant/session.py:140`（[查看源码](../../../../../platform/assistant/session.py#L140)）
- **种类与所属**：方法，属于类 `_QuietSink`（[_QuietSink](session.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `mirror_path()`
- **作用**：方法 mirror path（主要调用 `mirror_path`；返回 mirror_path()）
- **主要调用**：`mirror_path`


<a id="fn-8"></a>
### `_QuietSink.append`

- **定义**：`def append(self, *args, **kwargs)`
- **定义位置**：`platform/assistant/session.py:143`（[查看源码](../../../../../platform/assistant/session.py#L143)）
- **种类与所属**：方法，属于类 `_QuietSink`（[_QuietSink](session.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `type()`
- **作用**：方法 append（主要调用 `type`；返回 type()）
- **主要调用**：`type`


<a id="fn-9"></a>
### `AssistantSession.__init__`

- **定义**：`def __init__(self, *, data_dir, profiles_dir, binding_path, work_root = None, harness_binary = None, model = None)`
- **定义位置**：`platform/assistant/session.py:151`（[查看源码](../../../../../platform/assistant/session.py#L151)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `data_dir` | — | — | 仅关键字参数 | 是 | — |
  | `profiles_dir` | — | — | 仅关键字参数 | 是 | — |
  | `binding_path` | — | — | 仅关键字参数 | 是 | — |
  | `work_root` | — | `None` | 仅关键字参数 | 否 | — |
  | `harness_binary` | — | `None` | 仅关键字参数 | 否 | — |
  | `model` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `AssistantSession` 实例
- **主要调用**：`Path`、`str`、`load_assistant_config`、`get`、`PlatformError`、`list`、`EventStore`
- **可能抛出**：`PlatformError`


<a id="fn-10"></a>
### `AssistantSession._new_workdir`

- **定义**：`def _new_workdir(self) -> Path`
- **定义位置**：`platform/assistant/session.py:188`（[查看源码](../../../../../platform/assistant/session.py#L188)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 target`
- **作用**：每次会话一个全新的空目录（独立 cwd，不给 worktree）。
- **主要调用**：`mkdir`、`uuid4`

<details><summary>docstring / 说明原文</summary>

```text
每次会话一个全新的空目录（独立 cwd，不给 worktree）。
```
</details>


<a id="fn-11"></a>
### `AssistantSession._binary`

- **定义**：`def _binary(self) -> str`
- **定义位置**：`platform/assistant/session.py:195`（[查看源码](../../../../../platform/assistant/session.py#L195)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 变量 found`
- **作用**：内部辅助 binary（主要调用 `str`、`which`、`PlatformError`；返回 str/变量 found）
- **主要调用**：`str`、`which`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-12"></a>
### `AssistantSession._mcp_servers`

- **定义**：`def _mcp_servers(self) -> list`
- **定义位置**：`platform/assistant/session.py:207`（[查看源码](../../../../../platform/assistant/session.py#L207)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list`
- **作用**：只挂 assistant_server 一个服务器（data_dir 指向本机事件库）。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
只挂 assistant_server 一个服务器（data_dir 指向本机事件库）。
```
</details>


<a id="fn-13"></a>
### `AssistantSession._emit`

- **定义**：`def _emit(self, event_type, payload)`
- **定义位置**：`platform/assistant/session.py:223`（[查看源码](../../../../../platform/assistant/session.py#L223)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `append()`
- **作用**：内部辅助 emit（主要调用 `PlatformError`、`append`、`dict`；返回 append()）
- **主要调用**：`PlatformError`、`append`、`dict`
- **可能抛出**：`PlatformError`


<a id="fn-14"></a>
### `AssistantSession._policy`

- **定义**：`def _policy(self, log)`
- **定义位置**：`platform/assistant/session.py:236`（[查看源码](../../../../../platform/assistant/session.py#L236)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `log` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 decide`
- **作用**：内部辅助 policy（主要调用 `allowed_tool_titles`；返回 变量 decide）
- **主要调用**：`allowed_tool_titles`


<a id="fn-15"></a>
### `AssistantSession._policy.<locals>.decide`

- **定义**：`def decide(params)`
- **定义位置**：`platform/assistant/session.py:239`（[查看源码](../../../../../platform/assistant/session.py#L239)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_allow_decision() | dict`
- **作用**：函数 decide（主要调用 `isinstance`、`get`、`add`、`len`；返回 _allow_decision()/dict）
- **主要调用**：`isinstance`、`get`、`add`、`len`、`_allow_decision`、`startswith`


<a id="fn-16"></a>
### `AssistantSession._try_plan_lock`

- **定义**：`def _try_plan_lock(self)`
- **定义位置**：`platform/assistant/session.py:257`（[查看源码](../../../../../platform/assistant/session.py#L257)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 info`
- **作用**：模式锁：readonly → plan 的显式映射（M4 第 19 条）。
- **主要调用**：`set_mode`、`_tool_still_callable`

<details><summary>docstring / 说明原文</summary>

```text
模式锁：readonly → plan 的显式映射（M4 第 19 条）。

锁上会挡工具（说明写着不能执行工具）就退回补偿档并还原 default
（M4 第 20 条：模式锁不得牺牲工具可调用）。
```
</details>


<a id="fn-17"></a>
### `AssistantSession._tool_still_callable`

- **定义**：`def _tool_still_callable(self, mode_id)`
- **定义位置**：`platform/assistant/session.py:285`（[查看源码](../../../../../platform/assistant/session.py#L285)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 tool still callable（主要调用 `getattr`、`isinstance`、`get`、`str`；返回 tuple）
- **主要调用**：`getattr`、`isinstance`、`get`、`str`、`search`


<a id="fn-18"></a>
### `AssistantSession._ensure_session`

- **定义**：`def _ensure_session(self)`
- **定义位置**：`platform/assistant/session.py:300`（[查看源码](../../../../../platform/assistant/session.py#L300)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 ensure session（主要调用 `_new_workdir`、`new_id`、`_QuietSink`、`_DecisionLog`）
- **主要调用**：`_new_workdir`、`new_id`、`_QuietSink`、`_DecisionLog`、`dict`、`setdefault`、`str`、`AcpSession`、`_binary`、`KimiDialect`、`_mcp_servers`、`_policy`


<a id="fn-19"></a>
### `AssistantSession.ask`

- **定义**：`def ask(self, question, *, timeout_s = 600) -> dict`
- **定义位置**：`platform/assistant/session.py:343`（[查看源码](../../../../../platform/assistant/session.py#L343)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `question` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `timeout_s` | — | `600` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：问一轮。返回 {answer, event_ids, attempt_ids, tool_calls, denied, session_id}。
- **主要调用**：`PlatformError`、`str`、`_ensure_session`、`hasattr`、`float`、`system_prompt`、`tool_names`、`prompt`、`drain`、`get`、`_emit`、`getattr`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
问一轮。返回 {answer, event_ids, attempt_ids, tool_calls, denied, session_id}。
```
</details>


<a id="fn-20"></a>
### `AssistantSession._cited_ids`

- **定义**：`def _cited_ids(self, answer)`
- **定义位置**：`platform/assistant/session.py:384`（[查看源码](../../../../../platform/assistant/session.py#L384)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `answer` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：回答里点名、且在事件库里真实存在的 event_id／attempt_id。
- **主要调用**：`sorted`、`set`、`findall`、`read`

<details><summary>docstring / 说明原文</summary>

```text
回答里点名、且在事件库里真实存在的 event_id／attempt_id。
```
</details>


<a id="fn-21"></a>
### `AssistantSession.close`

- **定义**：`def close(self) -> dict`
- **定义位置**：`platform/assistant/session.py:401`（[查看源码](../../../../../platform/assistant/session.py#L401)）
- **种类与所属**：方法，属于类 `AssistantSession`（[AssistantSession](session.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 close（主要调用 `close`、`_emit`、`dict`；返回 dict）
- **主要调用**：`close`、`_emit`、`dict`
