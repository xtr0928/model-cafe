# `platform/host/dsh.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/host/dsh.py) · 行数 352 · 类 2 · 函数/方法 14

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/dsh.py`
- **语言/类型**：python
- **行数**：352
- **模块用途**：DSH 一次性驱动（M9-T3，路线②）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
DSH 一次性驱动（M9-T3，路线②）。

DSH 没有 ACP：只有一次性问答
    dsh --profile headless --json [--patch overlay.yml] [模式开关] <任务>
- 只读：--permission-mode read-only；可写：--permission-mode workspace-write + --approval-policy ask。
  **绝对不许用 danger-full-access。**
- 结构化提交靠 --patch 注入官方 MCP client（@deepseek-ai/dsh-mcp-client），
  工具以 mcp__<server>__<tool> 暴露。
- **没有流式会话、没有 resume 语义**：需要多轮或 resume 的角色必须明确拒绝。
- 账号：headless 关掉账号与凭据插件，靠环境变量 DEEPSEEK_API_KEY；未设置要明确报错。

对外形状尽量与 ZCodeSession／AcpSession 对齐（start／prompt／close／frames_path），
但 prompt 只能调一次（一次性）。
只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`subprocess`、`sys`、`time`、`dataclasses`、`core.errors`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 29 |
| `__all__` | — | `['DshSession', 'DshTurn', 'API_KEY_ENV', 'build_argv', 'build_overlay', 'parse_event_line…` | 35 |
| `API_KEY_ENV` | — | `'DEEPSEEK_API_KEY'` | 39 |
| `READONLY_ARGS` | — | `('--permission-mode', 'read-only')` | 42 |
| `EDIT_ARGS` | — | `('--permission-mode', 'workspace-write', '--approval-policy', 'ask')` | 43 |
| `MCP_CLIENT_PACKAGE` | — | `'@deepseek-ai/dsh-mcp-client'` | 45 |
| `EVENT_TYPE_MAP` | — | `{'text': 'agent.text', 'message': 'agent.text', 'assistant': 'agent.text', 'tool_call': '…` | 48 |

## 类与继承

<a id="cls-0"></a>
### `DshTurn`

- **定义位置**：`platform/host/dsh.py:64`（[查看源码](../../../../../platform/host/dsh.py#L64)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass`
- **所属文件**：[`platform/host/dsh.py`](dsh.py.md)
- **作用**：类 `DshTurn`
- **类属性/常量**：`status` = `str`、`text` = `str`、`session_id` = `str | None`、`event_refs` = `list`、`usage` = `dict | None`、`error` = `dict | None`、`stop_reason` = `str | None`
- **方法**：无


<a id="cls-1"></a>
### `DshSession`

- **定义位置**：`platform/host/dsh.py:174`（[查看源码](../../../../../platform/host/dsh.py#L174)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/dsh.py`](dsh.py.md)
- **作用**：一次性 DSH 会话。prompt 只能调一次。
- **类属性/常量**：`supports_resume` = `False`、`max_turns` = `1`
- **方法**（10）：`__init__`、`frames_path`、`_emit`、`start`、`_resolve_binary`、`prompt`、`_write_frames_line`、`set_mode`、`cancel`、`close`

<details><summary>docstring / 说明原文</summary>

```text
一次性 DSH 会话。prompt 只能调一次。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_mode_args`

- **定义**：`def _mode_args(mode)`
- **定义位置**：`platform/host/dsh.py:74`（[查看源码](../../../../../platform/host/dsh.py#L74)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list`
- **作用**：内部辅助 mode args（主要调用 `str`、`list`、`PlatformError`；返回 list）
- **主要调用**：`str`、`list`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-1"></a>
### `build_overlay`

- **定义**：`def build_overlay(mcp_servers, overlay_path, *, cwd)`
- **定义位置**：`platform/host/dsh.py:88`（[查看源码](../../../../../platform/host/dsh.py#L88)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mcp_servers` | — | — | 位置参数 | 是 | — |
  | `overlay_path` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `cwd` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `str`
- **作用**：把平台的 MCP 服务器写成 DSH 的 --patch overlay 文件。返回路径。
- **主要调用**：`isinstance`、`get`、`str`、`append`、`list`、`dict`、`dumps`、`open`、`write`

<details><summary>docstring / 说明原文</summary>

```text
把平台的 MCP 服务器写成 DSH 的 --patch overlay 文件。返回路径。
```
</details>


<a id="fn-2"></a>
### `build_argv`

- **定义**：`def build_argv(mode, *, binary = 'dsh', overlay_path = None, prompt = None)`
- **定义位置**：`platform/host/dsh.py:117`（[查看源码](../../../../../platform/host/dsh.py#L117)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mode` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `binary` | — | `'dsh'` | 仅关键字参数 | 否 | — |
  | `overlay_path` | — | `None` | 仅关键字参数 | 否 | — |
  | `prompt` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 args`
- **作用**：拼 dsh 命令行。**任何路径都不会出现 danger-full-access。**
- **主要调用**：`str`、`_mode_args`、`append`、`join`、`PlatformError`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
拼 dsh 命令行。**任何路径都不会出现 danger-full-access。**

--patch 是启动器选项，必须在 --json 这类传给应用的参数之前：
2026-12-15 在本机 dsh 0.2.2-rc.5 实测，把 --patch 放在 --json 之后会被
转发给应用层并报 unknown option '--patch'（evidence:
tests/probes/logs/m9/dsh-round.json 首跑失败的根因，修正后真实一轮通过）。
```
</details>


<a id="fn-3"></a>
### `parse_event_line`

- **定义**：`def parse_event_line(line)`
- **定义位置**：`platform/host/dsh.py:141`（[查看源码](../../../../../platform/host/dsh.py#L141)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `line` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | dict`
- **作用**：把 dsh --json 的一行解析成事件规格；解析不了返回 None。
- **主要调用**：`isinstance`、`strip`、`startswith`、`loads`、`get`、`str`、`dict`、`pop`

<details><summary>docstring / 说明原文</summary>

```text
把 dsh --json 的一行解析成事件规格；解析不了返回 None。

返回 {"type": 事件类型, "payload": {...}}；类型只在既有清单内。
```
</details>


<a id="fn-4"></a>
### `DshSession.__init__`

- **定义**：`def __init__(self, *, harness = 'dsh', argv = None, cwd, env = None, dialect = None, permission_policy = None, events = None, run_id = None, stage_id = None, attempt_id = None, agent_id = None, mcp_servers = None, timeouts = None, model = None, mode = None, **_kwargs)`
- **定义位置**：`platform/host/dsh.py:180`（[查看源码](../../../../../platform/host/dsh.py#L180)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `harness` | — | `'dsh'` | 仅关键字参数 | 否 | — |
  | `argv` | — | `None` | 仅关键字参数 | 否 | — |
  | `cwd` | — | — | 仅关键字参数 | 是 | — |
  | `env` | — | `None` | 仅关键字参数 | 否 | — |
  | `dialect` | — | `None` | 仅关键字参数 | 否 | — |
  | `permission_policy` | — | `None` | 仅关键字参数 | 否 | — |
  | `events` | — | `None` | 仅关键字参数 | 否 | — |
  | `run_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `stage_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `attempt_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `agent_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `mcp_servers` | — | `None` | 仅关键字参数 | 否 | — |
  | `timeouts` | — | `None` | 仅关键字参数 | 否 | — |
  | `model` | — | `None` | 仅关键字参数 | 否 | — |
  | `mode` | — | `None` | 仅关键字参数 | 否 | — |
  | `**_kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `DshSession` 实例
- **主要调用**：`list`、`str`、`dict`、`update`


<a id="fn-5"></a>
### `DshSession.frames_path`

- **定义**：`def frames_path(self)`
- **定义位置**：`platform/host/dsh.py:212`（[查看源码](../../../../../platform/host/dsh.py#L212)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：方法 frames path（主要调用 `Path`、`mirror_path`、`str`；返回 表达式）
- **主要调用**：`Path`、`mirror_path`、`str`


<a id="fn-6"></a>
### `DshSession._emit`

- **定义**：`def _emit(self, event_type, payload)`
- **定义位置**：`platform/host/dsh.py:224`（[查看源码](../../../../../platform/host/dsh.py#L224)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | append()`
- **作用**：内部辅助 emit（主要调用 `append`；返回 None/append()）
- **主要调用**：`append`


<a id="fn-7"></a>
### `DshSession.start`

- **定义**：`def start(self)`
- **定义位置**：`platform/host/dsh.py:234`（[查看源码](../../../../../platform/host/dsh.py#L234)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 self`
- **作用**：方法 start（主要调用 `str`、`get`、`PlatformError`、`getattr`；返回 变量 self）
- **主要调用**：`str`、`get`、`PlatformError`、`getattr`、`_mode_args`、`_resolve_binary`、`frames_path`、`mkdir`
- **可能抛出**：`PlatformError`


<a id="fn-8"></a>
### `DshSession._resolve_binary`

- **定义**：`def _resolve_binary(self)`
- **定义位置**：`platform/host/dsh.py:259`（[查看源码](../../../../../platform/host/dsh.py#L259)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `str | 变量 found`
- **作用**：内部辅助 resolve binary（主要调用 `str`、`which`、`PlatformError`；返回 str/变量 found）
- **主要调用**：`str`、`which`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-9"></a>
### `DshSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`platform/host/dsh.py:272`（[查看源码](../../../../../platform/host/dsh.py#L272)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `DshTurn()`
- **作用**：方法 prompt（主要调用 `PlatformError`、`frames_path`、`mkdir`、`build_overlay`；返回 DshTurn()）
- **主要调用**：`PlatformError`、`frames_path`、`mkdir`、`build_overlay`、`build_argv`、`_emit`、`str`、`len`、`run`、`float`、`get`、`DshTurn`
- **可能抛出**：`PlatformError`


<a id="fn-10"></a>
### `DshSession._write_frames_line`

- **定义**：`def _write_frames_line(self, direction, obj)`
- **定义位置**：`platform/host/dsh.py:321`（[查看源码](../../../../../platform/host/dsh.py#L321)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `direction` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 write frames line（主要调用 `open`、`write`、`dumps`、`strftime`）
- **主要调用**：`open`、`write`、`dumps`、`strftime`、`flush`


<a id="fn-11"></a>
### `DshSession.set_mode`

- **定义**：`def set_mode(self, mode_id)`
- **定义位置**：`platform/host/dsh.py:333`（[查看源码](../../../../../platform/host/dsh.py#L333)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：DSH 没有会话模式（模式由命令行开关决定），这是个空操作。

<details><summary>docstring / 说明原文</summary>

```text
DSH 没有会话模式（模式由命令行开关决定），这是个空操作。

工头的模式锁会调它并尝试还原 default；对 DSH 来说都不该抛错。
```
</details>


<a id="fn-12"></a>
### `DshSession.cancel`

- **定义**：`def cancel(self)`
- **定义位置**：`platform/host/dsh.py:340`（[查看源码](../../../../../platform/host/dsh.py#L340)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 cancel


<a id="fn-13"></a>
### `DshSession.close`

- **定义**：`def close(self)`
- **定义位置**：`platform/host/dsh.py:343`（[查看源码](../../../../../platform/host/dsh.py#L343)）
- **种类与所属**：方法，属于类 `DshSession`（[DshSession](dsh.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `close`）
- **主要调用**：`close`
