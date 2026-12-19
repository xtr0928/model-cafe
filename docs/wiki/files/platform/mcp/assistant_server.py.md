# `platform/mcp/assistant_server.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/mcp/assistant_server.py) · 行数 797 · 类 1 · 函数/方法 18

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/mcp/assistant_server.py`
- **语言/类型**：python
- **行数**：797
- **模块用途**：零依赖 MCP stdio server：平台助手的只读工具。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
零依赖 MCP stdio server：平台助手的只读工具。

照 platform/mcp/submit_server.py 的协议循环写（同样是 modern 2026-07-28 与
legacy 2025-11-25 两种 MCP 时代都支持），把 assistant.queries.QueryTools 的
12 个只读方法暴露成 12 个 MCP 工具，工具名就是方法名。

规矩：
- 12 个只读工具：不写任何表、不落任何事件。
- 另有 1 个写工具 propose_platform_command（M6 契约第 4 节）：助手唯一的写
  入口，**只生成计划，不直接执行**；L2 命令停在 proposed，要人类在独立会话里
  批准才会执行。它只有在 platform.toml 的 [assistant].enabled = true 时才注册
  进 tools/list（没有它，tools/list 就是 12 个只读工具）。
- data_dir 从命令行参数或环境变量拿（**不写死路径**）：
  --data-dir > CAFE_DATA_DIR > 报错退出（不自己造目录）。
- profiles_dir 可选：--profiles-dir > CAFE_PROFILES_DIR > platform/profiles。
- 工具抛 PlatformError 时转成结构化错误返回，**不许让服务器崩**。
- 除 MCP 消息外不往 stdout 写任何东西；日志写 stderr（配了日志目录才另写文件）。
- 启动时不打印任何密钥。

只用标准库，零依赖。
```
</details>

## 依赖导入

`argparse`、`json`、`os`、`sys`、`time`、`assistant`、`assistant.propose`、`assistant.queries`、`control.service`、`core.errors`、`core.events`、`core.jsonschema`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `HERE` | — | `os.path.dirname(os.path.abspath(__file__))` | 31 |
| `PLATFORM_DIR` | — | `os.path.dirname(HERE)` | 32 |
| `SERVER_NAME` | — | `'cafe-assistant'` | 47 |
| `SERVER_VERSION` | — | `'0.1.0'` | 48 |
| `MODERN_VERSION` | — | `'2026-07-28'` | 49 |
| `DEFAULT_LEGACY_VERSION` | — | `'2025-06-18'` | 50 |
| `LOG_DIR` | — | `os.environ.get('CAFE_MCP_LOG_DIR') or ''` | 53 |
| `LOG_PATH` | — | `os.path.join(LOG_DIR, 'assistant-server.log') if LOG_DIR else ''` | 54 |
| `ENV_DATA_DIR` | — | `'CAFE_DATA_DIR'` | 57 |
| `ENV_PROFILES_DIR` | — | `'CAFE_PROFILES_DIR'` | 58 |
| `ENV_PLATFORM_TOML` | — | `'CAFE_PLATFORM_TOML'` | 61 |
| `DEFAULT_PROFILES_DIR` | — | `os.path.join(os.path.dirname(PLATFORM_DIR), 'platform', 'profiles')` | 64 |
| `_FILTER_LIMIT` | — | `{'type': 'integer', 'minimum': 1, 'maximum': 500, 'description': '最多返回多少条；缺省 100，上限 500，超…` | 69 |
| `TOOLS` | — | `[{'name': 'list_agents', 'description': '列出平台上的 Agent（从事件里重建）。只读。返回 {agents: [...], count…` | 86 |
| `WRITE_TOOLS` | — | `[{'name': 'propose_platform_command', 'description': '向平台提议一条命令——助手唯一的写入口。**这个工具只生成计划，不直接…` | 319 |
| `WRITE_CHANNEL` | — | `None` | 406 |

## 类与继承

<a id="cls-0"></a>
### `WriteChannel`

- **定义位置**：`platform/mcp/assistant_server.py:379`（[查看源码](../../../../../platform/mcp/assistant_server.py#L379)）
- **继承自**：`object`
- **所属文件**：[`platform/mcp/assistant_server.py`](assistant_server.py.md)
- **作用**：助手写通道：propose_platform_command 的注册处。
- **方法**（2）：`__init__`、`propose_platform_command`

<details><summary>docstring / 说明原文</summary>

```text
助手写通道：propose_platform_command 的注册处。

只有 platform.toml 的 [assistant].enabled = true 才建这个对象：
没有它，tools/list 里就只有 12 个只读工具（T1 已验收），
调 propose_platform_command 得到结构化的「助手不可用」错误。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_filter_schema`

- **定义**：`def _filter_schema(properties, description)`
- **定义位置**：`platform/mcp/assistant_server.py:77`（[查看源码](../../../../../platform/mcp/assistant_server.py#L77)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `properties` | — | — | 位置参数 | 是 | — |
  | `description` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 filter schema（返回 dict）


<a id="fn-1"></a>
### `WriteChannel.__init__`

- **定义**：`def __init__(self, control_plane, assistant_name)`
- **定义位置**：`platform/mcp/assistant_server.py:387`（[查看源码](../../../../../platform/mcp/assistant_server.py#L387)）
- **种类与所属**：方法，属于类 `WriteChannel`（[WriteChannel](assistant_server.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `control_plane` | — | — | 位置参数 | 是 | — |
  | `assistant_name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `WriteChannel` 实例


<a id="fn-2"></a>
### `WriteChannel.propose_platform_command`

- **定义**：`def propose_platform_command(self, type, target, parameters, expected_revision, reason)`
- **定义位置**：`platform/mcp/assistant_server.py:391`（[查看源码](../../../../../platform/mcp/assistant_server.py#L391)）
- **种类与所属**：方法，属于类 `WriteChannel`（[WriteChannel](assistant_server.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type` | — | — | 位置参数 | 是 | — |
  | `target` | — | — | 位置参数 | 是 | — |
  | `parameters` | — | — | 位置参数 | 是 | — |
  | `expected_revision` | — | — | 位置参数 | 是 | — |
  | `reason` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `propose_platform_command()`
- **作用**：提议一条命令。type 是 MCP 参数名，这里遮住内建 type 不影响。
- **主要调用**：`propose_platform_command`

<details><summary>docstring / 说明原文</summary>

```text
提议一条命令。type 是 MCP 参数名，这里遮住内建 type 不影响。
```
</details>


<a id="fn-3"></a>
### `all_tools`

- **定义**：`def all_tools()`
- **定义位置**：`platform/mcp/assistant_server.py:409`（[查看源码](../../../../../platform/mcp/assistant_server.py#L409)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `list | 表达式`
- **作用**：当前注册的工具：12 个只读工具 + 启用了的助手写工具。
- **主要调用**：`list`

<details><summary>docstring / 说明原文</summary>

```text
当前注册的工具：12 个只读工具 + 启用了的助手写工具。
```
</details>


<a id="fn-4"></a>
### `log`

- **定义**：`def log(direction, obj)`
- **定义位置**：`platform/mcp/assistant_server.py:419`（[查看源码](../../../../../platform/mcp/assistant_server.py#L419)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `direction` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：日志写 stderr；配了日志目录才另写文件。
- **主要调用**：`dumps`、`round`、`time`、`write`、`flush`、`makedirs`、`open`

<details><summary>docstring / 说明原文</summary>

```text
日志写 stderr；配了日志目录才另写文件。
```
</details>


<a id="fn-5"></a>
### `write`

- **定义**：`def write(obj)`
- **定义位置**：`platform/mcp/assistant_server.py:438`（[查看源码](../../../../../platform/mcp/assistant_server.py#L438)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：stdout 只写 MCP 消息。
- **主要调用**：`write`、`dumps`、`flush`、`log`

<details><summary>docstring / 说明原文</summary>

```text
stdout 只写 MCP 消息。
```
</details>


<a id="fn-6"></a>
### `result`

- **定义**：`def result(msg_id, payload, modern)`
- **定义位置**：`platform/mcp/assistant_server.py:445`（[查看源码](../../../../../platform/mcp/assistant_server.py#L445)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg_id` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `modern` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 result（主要调用 `dict`、`setdefault`、`write`）
- **主要调用**：`dict`、`setdefault`、`write`


<a id="fn-7"></a>
### `error`

- **定义**：`def error(msg_id, code, message, data = None)`
- **定义位置**：`platform/mcp/assistant_server.py:452`（[查看源码](../../../../../platform/mcp/assistant_server.py#L452)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg_id` | — | — | 位置参数 | 是 | — |
  | `code` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |
  | `data` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 error（主要调用 `write`）
- **主要调用**：`write`


<a id="fn-8"></a>
### `instructions`

- **定义**：`def instructions()`
- **定义位置**：`platform/mcp/assistant_server.py:459`（[查看源码](../../../../../platform/mcp/assistant_server.py#L459)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `变量 text`
- **作用**：函数 instructions（主要调用 `join`、`len`；返回 变量 text）
- **主要调用**：`join`、`len`


<a id="fn-9"></a>
### `find_tool`

- **定义**：`def find_tool(name)`
- **定义位置**：`platform/mcp/assistant_server.py:478`（[查看源码](../../../../../platform/mcp/assistant_server.py#L478)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 tool | None`
- **作用**：查找 tool（返回 变量 tool/None）


<a id="fn-10"></a>
### `call_tool`

- **定义**：`def call_tool(tools, name, args)`
- **定义位置**：`platform/mcp/assistant_server.py:490`（[查看源码](../../../../../platform/mcp/assistant_server.py#L490)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tools` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：调一个工具。返回 (成功?, 载荷)。工具出错时载荷是结构化错误。
- **主要调用**：`getattr`、`method`

<details><summary>docstring / 说明原文</summary>

```text
调一个工具。返回 (成功?, 载荷)。工具出错时载荷是结构化错误。
```
</details>


<a id="fn-11"></a>
### `handle_tool_call`

- **定义**：`def handle_tool_call(msg_id, tools, name, args, modern)`
- **定义位置**：`platform/mcp/assistant_server.py:538`（[查看源码](../../../../../platform/mcp/assistant_server.py#L538)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg_id` | — | — | 位置参数 | 是 | — |
  | `tools` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `args` | — | — | 位置参数 | 是 | — |
  | `modern` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 tool call（主要调用 `find_tool`、`error`、`validate_instance`、`join`）
- **主要调用**：`find_tool`、`error`、`validate_instance`、`join`、`call_tool`、`dumps`、`result`


<a id="fn-12"></a>
### `handle`

- **定义**：`def handle(msg, tools)`
- **定义位置**：`platform/mcp/assistant_server.py:571`（[查看源码](../../../../../platform/mcp/assistant_server.py#L571)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | — | — | 位置参数 | 是 | — |
  | `tools` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 handle（主要调用 `get`、`result`、`instructions`、`error`）
- **主要调用**：`get`、`result`、`instructions`、`error`、`isinstance`、`all_tools`、`handle_tool_call`


<a id="fn-13"></a>
### `resolve_data_dir`

- **定义**：`def resolve_data_dir(explicit)`
- **定义位置**：`platform/mcp/assistant_server.py:654`（[查看源码](../../../../../platform/mcp/assistant_server.py#L654)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `explicit` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `abspath() | None`
- **作用**：data_dir：显式参数 > 环境变量 > 报错（不自己造目录）。
- **主要调用**：`abspath`、`expanduser`、`get`

<details><summary>docstring / 说明原文</summary>

```text
data_dir：显式参数 > 环境变量 > 报错（不自己造目录）。
```
</details>


<a id="fn-14"></a>
### `resolve_profiles_dir`

- **定义**：`def resolve_profiles_dir(explicit)`
- **定义位置**：`platform/mcp/assistant_server.py:664`（[查看源码](../../../../../platform/mcp/assistant_server.py#L664)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `explicit` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `abspath() | 变量 DEFAULT_PROFILES_DIR`
- **作用**：profiles_dir：显式参数 > 环境变量 > platform/profiles。
- **主要调用**：`abspath`、`expanduser`、`get`

<details><summary>docstring / 说明原文</summary>

```text
profiles_dir：显式参数 > 环境变量 > platform/profiles。
```
</details>


<a id="fn-15"></a>
### `resolve_platform_toml`

- **定义**：`def resolve_platform_toml(explicit)`
- **定义位置**：`platform/mcp/assistant_server.py:674`（[查看源码](../../../../../platform/mcp/assistant_server.py#L674)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `explicit` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `abspath() | None`
- **作用**：platform.toml：显式参数 > 环境变量 > 没有（助手不可用）。
- **主要调用**：`abspath`、`expanduser`、`get`

<details><summary>docstring / 说明原文</summary>

```text
platform.toml：显式参数 > 环境变量 > 没有（助手不可用）。
```
</details>


<a id="fn-16"></a>
### `build_write_channel`

- **定义**：`def build_write_channel(events, data_dir, platform_toml)`
- **定义位置**：`platform/mcp/assistant_server.py:684`（[查看源码](../../../../../platform/mcp/assistant_server.py#L684)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |
  | `platform_toml` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | WriteChannel()`
- **作用**：按 platform.toml 的 [assistant] 段建助手写通道。
- **主要调用**：`isfile`、`load_assistant_config`、`write`、`isinstance`、`get`、`ControlPlane`、`WriteChannel`

<details><summary>docstring / 说明原文</summary>

```text
按 platform.toml 的 [assistant] 段建助手写通道。

没有 platform.toml、没有 [assistant] 段、enabled = false → 返回 None：
tools/list 里就只有 12 个只读工具（T1 已验收的形状），助手不可用。
platform.toml 坏了 → 写 stderr 并返回 None：只读工具照常工作，
但配置写错这件事要让人看见，不许悄悄当成"助手没启用"。
```
</details>


<a id="fn-17"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`platform/mcp/assistant_server.py:708`（[查看源码](../../../../../platform/mcp/assistant_server.py#L708)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `ArgumentParser`、`add_argument`、`parse_args`、`resolve_data_dir`；返回 int）
- **主要调用**：`ArgumentParser`、`add_argument`、`parse_args`、`resolve_data_dir`、`write`、`isdir`、`isfile`、`join`、`resolve_profiles_dir`、`EventStore`、`QueryTools`、`build_write_channel`
