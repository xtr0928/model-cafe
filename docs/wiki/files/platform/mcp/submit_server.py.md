# `platform/mcp/submit_server.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/mcp/submit_server.py) · 行数 370 · 类 0 · 函数/方法 15

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/mcp/submit_server.py`
- **语言/类型**：python
- **行数**：370
- **模块用途**：零依赖 MCP stdio server：默认只提供一个"提交评审产物"的工具。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
零依赖 MCP stdio server：默认只提供一个"提交评审产物"的工具。

用途：实测各家 harness 是否会真的调用平台通过 ACP mcpServers 传进来的工具，
以及服务端校验失败之后模型会不会自己重试。

同时支持两种 MCP 时代：
- modern（2026-07-28 及以后）：没有握手，每个请求在 params._meta 里带协议版本；
  必须实现 server/discover。
- legacy（2025-11-25 及以前）：initialize 握手。

传输：stdin/stdout 上每行一条 JSON-RPC 消息，消息里不得含换行。
除 MCP 消息外不往 stdout 写任何东西；日志写到文件与 stderr。

M3 泛化（契约第 8.4 节）：给了 CAFE_MCP_STAGE_SPEC 就只暴露 spec 里的工具，
不合规的参数回 JSON-RPC error 且一个文件都不写；不给 spec 时行为与 M1 完全一致。
```
</details>

## 依赖导入

`json`、`os`、`sys`、`time`、`core.jsonschema`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `HERE` | — | `os.path.dirname(os.path.abspath(__file__))` | 25 |
| `PLATFORM_DIR` | — | `os.path.dirname(HERE)` | 26 |
| `SERVER_NAME` | — | `'cafe-submit'` | 33 |
| `SERVER_VERSION` | — | `'0.1.0'` | 34 |
| `MODERN_VERSION` | — | `'2026-07-28'` | 35 |
| `DEFAULT_LEGACY_VERSION` | — | `'2025-06-18'` | 36 |
| `LOG_DIR` | — | `os.environ.get('CAFE_MCP_LOG_DIR') or os.path.join(HERE, '..', '..', 'tests', 'probes', '…` | 38 |
| `LOG_PATH` | — | `os.path.join(LOG_DIR, 'mcp-server.log')` | 39 |
| `OUT_PATH` | — | `os.path.join(LOG_DIR, 'submitted-review.json')` | 40 |
| `STAGE_SPEC_PATH` | — | `os.environ.get('CAFE_MCP_STAGE_SPEC')` | 43 |
| `OUT_DIR` | — | `os.environ.get('CAFE_MCP_OUT_DIR')` | 44 |
| `REVIEW_SCHEMA` | — | `{'$schema': 'http://json-schema.org/draft-07/schema#', 'type': 'object', 'properties': {'…` | 47 |
| `TOOLS` | — | `[{'name': 'submit_review', 'description': '提交评审结论。这是交付评审产物的唯一方式；不要用普通文字回答代替。', 'inputSche…` | 71 |
| `SPEC` | — | `None` | 80 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `load_stage_spec`

- **定义**：`def load_stage_spec(path)`
- **定义位置**：`platform/mcp/submit_server.py:83`（[查看源码](../../../../../platform/mcp/submit_server.py#L83)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 spec`
- **作用**：读 CAFE_MCP_STAGE_SPEC。返回 None 表示没有 spec（M1 模式）。
- **主要调用**：`open`、`load`、`isinstance`、`ValueError`、`get`
- **可能抛出**：`ValueError`

<details><summary>docstring / 说明原文</summary>

```text
读 CAFE_MCP_STAGE_SPEC。返回 None 表示没有 spec（M1 模式）。
```
</details>


<a id="fn-1"></a>
### `log`

- **定义**：`def log(direction, obj)`
- **定义位置**：`platform/mcp/submit_server.py:103`（[查看源码](../../../../../platform/mcp/submit_server.py#L103)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `direction` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 log（主要调用 `makedirs`、`open`、`write`、`dumps`）
- **主要调用**：`makedirs`、`open`、`write`、`dumps`、`round`、`time`


<a id="fn-2"></a>
### `write`

- **定义**：`def write(obj)`
- **定义位置**：`platform/mcp/submit_server.py:112`（[查看源码](../../../../../platform/mcp/submit_server.py#L112)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 write（主要调用 `write`、`dumps`、`flush`、`log`）
- **主要调用**：`write`、`dumps`、`flush`、`log`


<a id="fn-3"></a>
### `result`

- **定义**：`def result(msg_id, payload, modern)`
- **定义位置**：`platform/mcp/submit_server.py:118`（[查看源码](../../../../../platform/mcp/submit_server.py#L118)）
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


<a id="fn-4"></a>
### `error`

- **定义**：`def error(msg_id, code, message, data = None)`
- **定义位置**：`platform/mcp/submit_server.py:125`（[查看源码](../../../../../platform/mcp/submit_server.py#L125)）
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


<a id="fn-5"></a>
### `advertised_tools`

- **定义**：`def advertised_tools()`
- **定义位置**：`platform/mcp/submit_server.py:132`（[查看源码](../../../../../platform/mcp/submit_server.py#L132)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `变量 TOOLS | 变量 out`
- **作用**：要暴露给客户端的工具列表。spec 模式下不暴露 writes（那是平台内部的事）。
- **主要调用**：`get`、`append`

<details><summary>docstring / 说明原文</summary>

```text
要暴露给客户端的工具列表。spec 模式下不暴露 writes（那是平台内部的事）。
```
</details>


<a id="fn-6"></a>
### `instructions`

- **定义**：`def instructions()`
- **定义位置**：`platform/mcp/submit_server.py:149`（[查看源码](../../../../../platform/mcp/submit_server.py#L149)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `str | 表达式`
- **作用**：函数 instructions（主要调用 `join`、`get`；返回 str/表达式）
- **主要调用**：`join`、`get`


<a id="fn-7"></a>
### `find_spec_tool`

- **定义**：`def find_spec_tool(name)`
- **定义位置**：`platform/mcp/submit_server.py:157`（[查看源码](../../../../../platform/mcp/submit_server.py#L157)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 tool | None`
- **作用**：查找 spec tool（主要调用 `get`；返回 变量 tool/None）
- **主要调用**：`get`


<a id="fn-8"></a>
### `safe_relative`

- **定义**：`def safe_relative(rel)`
- **定义位置**：`platform/mcp/submit_server.py:164`（[查看源码](../../../../../platform/mcp/submit_server.py#L164)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：落盘路径安全检查：相对路径、不含 .. 、不含空段。
- **主要调用**：`isinstance`、`startswith`、`isabs`、`replace`

<details><summary>docstring / 说明原文</summary>

```text
落盘路径安全检查：相对路径、不含 .. 、不含空段。
```
</details>


<a id="fn-9"></a>
### `canonical_json`

- **定义**：`def canonical_json(value)`
- **定义位置**：`platform/mcp/submit_server.py:178`（[查看源码](../../../../../platform/mcp/submit_server.py#L178)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：规范化 JSON：键排序、UTF-8 不转义、缩进两格。
- **主要调用**：`dumps`

<details><summary>docstring / 说明原文</summary>

```text
规范化 JSON：键排序、UTF-8 不转义、缩进两格。
```
</details>


<a id="fn-10"></a>
### `render_value`

- **定义**：`def render_value(value)`
- **定义位置**：`platform/mcp/submit_server.py:183`（[查看源码](../../../../../platform/mcp/submit_server.py#L183)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `encode() | canonical_json()`
- **作用**：按值的类型决定落盘内容：对象与数组写规范化 JSON，字符串原样。
- **主要调用**：`isinstance`、`encode`、`canonical_json`

<details><summary>docstring / 说明原文</summary>

```text
按值的类型决定落盘内容：对象与数组写规范化 JSON，字符串原样。
```
</details>


<a id="fn-11"></a>
### `handle`

- **定义**：`def handle(msg)`
- **定义位置**：`platform/mcp/submit_server.py:190`（[查看源码](../../../../../platform/mcp/submit_server.py#L190)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 handle（主要调用 `get`、`result`、`instructions`、`error`）
- **主要调用**：`get`、`result`、`instructions`、`error`、`isinstance`、`advertised_tools`、`handle_m1_call`、`handle_spec_call`


<a id="fn-12"></a>
### `handle_m1_call`

- **定义**：`def handle_m1_call(msg_id, name, args, modern)`
- **定义位置**：`platform/mcp/submit_server.py:260`（[查看源码](../../../../../platform/mcp/submit_server.py#L260)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg_id` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `args` | — | — | 位置参数 | 是 | — |
  | `modern` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：M1 原路径：一字不改。
- **主要调用**：`error`、`validate_instance`、`join`、`result`、`makedirs`、`open`、`dump`

<details><summary>docstring / 说明原文</summary>

```text
M1 原路径：一字不改。
```
</details>


<a id="fn-13"></a>
### `handle_spec_call`

- **定义**：`def handle_spec_call(msg_id, name, args, modern)`
- **定义位置**：`platform/mcp/submit_server.py:281`（[查看源码](../../../../../platform/mcp/submit_server.py#L281)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg_id` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `args` | — | — | 位置参数 | 是 | — |
  | `modern` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：阶段规格模式：先校验 arguments，不合规回 JSON-RPC error 且不写任何文件。
- **主要调用**：`error`、`find_spec_tool`、`get`、`isinstance`、`validate_instance`、`join`、`items`、`safe_relative`、`dirname`、`makedirs`、`open`、`write`

<details><summary>docstring / 说明原文</summary>

```text
阶段规格模式：先校验 arguments，不合规回 JSON-RPC error 且不写任何文件。
```
</details>


<a id="fn-14"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`platform/mcp/submit_server.py:330`（[查看源码](../../../../../platform/mcp/submit_server.py#L330)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 main（主要调用 `log`、`getpid`、`load_stage_spec`、`write`）
- **主要调用**：`log`、`getpid`、`load_stage_spec`、`write`、`repr`、`exit`、`get`、`decode`、`loads`、`str`、`error`、`handle`
