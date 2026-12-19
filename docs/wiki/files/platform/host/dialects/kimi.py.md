# `platform/host/dialects/kimi.py`

[← Wiki 首页](../../../../README.md) · [文件索引](../../../../files-index.md) · [源码](../../../../../../platform/host/dialects/kimi.py) · 行数 270 · 类 1 · 函数/方法 11

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/dialects/kimi.py`
- **语言/类型**：python
- **行数**：270
- **模块用途**：Kimi dialect：Kimi Code 2.10.0 上的 ACP 差异（契约第 9.2 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Kimi dialect：Kimi Code 2.10.0 上的 ACP 差异（契约第 9.2 节）。

形状来源：tests/probes/acp-mcp-probe.mjs（实测跑通）与本机 2026-12-11 的
真实一轮 Kimi 2.10.0 实跑：

    initialize -> {"protocolVersion": 1, "agentCapabilities": {...},
                   "authMethods": [...], "agentInfo": {"name","version"}}
    session/new -> {"sessionId", "modes", "configOptions"}
    session/prompt -> {"sessionId", "prompt": [{"type":"text","text":...}]}
    session/update -> params.update.sessionUpdate ∈
        agent_message_chunk / agent_thought_chunk / tool_call /
        tool_call_update / available_commands_update / session_info_update
    session/prompt 结果 -> {"stopReason": "end_turn"}

TODO（未实测，不要当成已验证的形状）：
  - session/set_mode：probe 没发过。按 ACP 通用形状实现（sessionId + modeId）。
  - session/cancel：probe 没发过。按 ACP 通用形状实现（sessionId）。
  - session/request_permission 的选项 kind：契约说"允许类选项的 kind 以
    allow 开头"，但 v6 文档记录 Kimi 实测是 approve_once / approve_always /
    reject。两边不一致，本文件按契约写 allow 前缀判定，并在 allow_option()
    里留 TODO 标记；M2 默认 deny_all，不影响默认路径。
  - fs/read_text_file 的 line / limit 参数：probe 没带过，本实现只读整个文件。
```
</details>

## 依赖导入

`__future__`、`.`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['KimiDialect']` | 31 |
| `CLIENT_NAME` | — | `'model-cafe'` | 34 |
| `CLIENT_VERSION` | — | `'0.1.0'` | 35 |

## 类与继承

<a id="cls-0"></a>
### `KimiDialect`

- **定义位置**：`platform/host/dialects/kimi.py:38`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L38)）
- **继承自**：`AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）
- **所属文件**：[`platform/host/dialects/kimi.py`](kimi.py.md)
- **作用**：Kimi Code 的 ACP dialect。
- **类属性/常量**：`name` = `'kimi'`、`USAGE_UPDATE_KIND` = `'usage_update'`
- **方法**（11）：`__init__`、`initialize_params`、`session_new_params`、`prompt_params`、`cancel_params`、`set_mode_params`、`set_config_option_params`、`parse_update`、`permission_options`、`allow_option`、`_normalize_server`

<details><summary>docstring / 说明原文</summary>

```text
Kimi Code 的 ACP dialect。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `KimiDialect.__init__`

- **定义**：`def __init__(self, client_name = CLIENT_NAME, client_version = CLIENT_VERSION)`
- **定义位置**：`platform/host/dialects/kimi.py:46`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L46)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `client_name` | — | `CLIENT_NAME` | 位置参数 | 否 | — |
  | `client_version` | — | `CLIENT_VERSION` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `KimiDialect` 实例


<a id="fn-1"></a>
### `KimiDialect.initialize_params`

- **定义**：`def initialize_params(self) -> dict`
- **定义位置**：`platform/host/dialects/kimi.py:52`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L52)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.initialize_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：initialize 参数：照 probe 的形状。

<details><summary>docstring / 说明原文</summary>

```text
initialize 参数：照 probe 的形状。
```
</details>


<a id="fn-2"></a>
### `KimiDialect.session_new_params`

- **定义**：`def session_new_params(self, cwd, mcp_servers) -> dict`
- **定义位置**：`platform/host/dialects/kimi.py:63`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L63)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.session_new_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `mcp_servers` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/new 参数：cwd + mcpServers。
- **主要调用**：`str`、`_normalize_server`

<details><summary>docstring / 说明原文</summary>

```text
session/new 参数：cwd + mcpServers。
```
</details>


<a id="fn-3"></a>
### `KimiDialect.prompt_params`

- **定义**：`def prompt_params(self, session_id, text) -> dict`
- **定义位置**：`platform/host/dialects/kimi.py:70`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L70)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.prompt_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/prompt 参数：sessionId + 内容块数组。

<details><summary>docstring / 说明原文</summary>

```text
session/prompt 参数：sessionId + 内容块数组。
```
</details>


<a id="fn-4"></a>
### `KimiDialect.cancel_params`

- **定义**：`def cancel_params(self, session_id) -> dict`
- **定义位置**：`platform/host/dialects/kimi.py:77`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L77)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.cancel_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/cancel 参数。

<details><summary>docstring / 说明原文</summary>

```text
session/cancel 参数。

TODO(未验证)：probe 从未发过 session/cancel。这里按 ACP 通用形状实现。
```
</details>


<a id="fn-5"></a>
### `KimiDialect.set_mode_params`

- **定义**：`def set_mode_params(self, session_id, mode) -> dict`
- **定义位置**：`platform/host/dialects/kimi.py:84`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L84)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.set_mode_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/set_mode 参数。

<details><summary>docstring / 说明原文</summary>

```text
session/set_mode 参数。

TODO(未验证)：probe 从未发过 session/set_mode。这里按 ACP 通用形状实现。
```
</details>


<a id="fn-6"></a>
### `KimiDialect.set_config_option_params`

- **定义**：`def set_config_option_params(self, session_id, config_id, value, type = None) -> dict`
- **定义位置**：`platform/host/dialects/kimi.py:91`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L91)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.set_config_option_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `config_id` | — | — | 位置参数 | 是 | — |
  | `value` | — | — | 位置参数 | 是 | — |
  | `type` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 params`
- **作用**：session/set_config_option 参数（**实测形状**，Kimi 2.10.0）。

<details><summary>docstring / 说明原文</summary>

```text
session/set_config_option 参数（**实测形状**，Kimi 2.10.0）。

实测（2026-12-11，证据 tests/probes/logs/m7/kimi-config-option-probe.json，
真实 Kimi 2.10.0 单会话）：

    {sessionId, configId, value}              -> 成功
    {sessionId, configId, type, value}        -> 成功（type 用 select / id 都行）
    {sessionId, id, value}                    -> 失败（-32602 Invalid params，
                                                data.configId 报 expected string）

所以键名必须是 **configId**，不许用 id。type 给了才带上。
```
</details>


<a id="fn-7"></a>
### `KimiDialect.parse_update`

- **定义**：`def parse_update(self, update) -> list`
- **定义位置**：`platform/host/dialects/kimi.py:115`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L115)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.parse_update`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `update` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list`
- **作用**：把一条 session/update 的 update 对象解析成事件规格列表。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
把一条 session/update 的 update 对象解析成事件规格列表。

未识别的 kind 不丢，原样记成 acp.session.update 事件。
```
</details>


<a id="fn-8"></a>
### `KimiDialect.permission_options`

- **定义**：`def permission_options(self, params) -> list`
- **定义位置**：`platform/host/dialects/kimi.py:207`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L207)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.permission_options`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list | list/生成器`
- **作用**：取出 session/request_permission 的选项列表。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
取出 session/request_permission 的选项列表。

契约：每项有 optionId 与 kind；允许类选项的 kind 以 allow 开头。
TODO(未验证)：Kimi 实测的 kind 是 approve_once / approve_always /
reject，与契约的 allow 前缀不一致。M2 默认 deny_all，不走选择分支。
```
</details>


<a id="fn-9"></a>
### `KimiDialect.allow_option`

- **定义**：`def allow_option(self, options) -> dict`
- **定义位置**：`platform/host/dialects/kimi.py:221`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L221)）
- **种类与所属**：方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `options` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 item | dict`
- **作用**：从选项里挑一个允许类选项；没有就返回空 dict。
- **主要调用**：`isinstance`、`str`、`get`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
从选项里挑一个允许类选项；没有就返回空 dict。

TODO(未验证)：判定用契约的 allow 前缀；Kimi 实测可能是 approve 前缀。
```
</details>


<a id="fn-10"></a>
### `KimiDialect._normalize_server`

- **定义**：`def _normalize_server(item) -> dict`
- **定义位置**：`platform/host/dialects/kimi.py:237`（[查看源码](../../../../../../platform/host/dialects/kimi.py#L237)）
- **种类与所属**：静态方法，属于类 `KimiDialect`（[KimiDialect](kimi.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：把一个 MCP server 条目整成 probe 的形状。
- **主要调用**：`isinstance`、`TypeError`、`type`、`get`、`items`、`str`
- **可能抛出**：`TypeError`

<details><summary>docstring / 说明原文</summary>

```text
把一个 MCP server 条目整成 probe 的形状。

name / command / args / env，其中 env 是 {"name","value"} 的数组。
```
</details>
