# `tests/probes/acp-mcp-probe.mjs`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/acp-mcp-probe.mjs) · 行数 156 · 类 0 · 函数/方法 4

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/acp-mcp-probe.mjs`
- **语言/类型**：javascript
- **行数**：156
- **模块用途**：用法: node acp-mcp-probe.mjs <cmd> [args...]

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
用法: node acp-mcp-probe.mjs <cmd> [args...]
环境: PROBE_CWD, MCP_SERVER, MCP_LOG_DIR, TURNS(JSON 数组), INIT_TIMEOUT, SESSION_TIMEOUT, PROMPT_TIMEOUT
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `send`

- **定义**：`send(obj)`
- **定义位置**：`tests/probes/acp-mcp-probe.mjs:28`（[查看源码](../../../../../tests/probes/acp-mcp-probe.mjs#L28)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：send
- **主要调用**：`write`、`stringify`


<a id="fn-1"></a>
### `waitFor`

- **定义**：`waitFor(id, ms)`
- **定义位置**：`tests/probes/acp-mcp-probe.mjs:31`（[查看源码](../../../../../tests/probes/acp-mcp-probe.mjs#L31)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |
  | `ms` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `new Promise((resolve) => {`
- **作用**：wait For（返回 `new Promise((resolve) => {`）
- **主要调用**：`Promise`、`setTimeout`、`delete`、`resolve`、`set`、`clearTimeout`


<a id="fn-2"></a>
### `onUpdate`

- **定义**：`onUpdate(params)`
- **定义位置**：`tests/probes/acp-mcp-probe.mjs:38`（[查看源码](../../../../../tests/probes/acp-mcp-probe.mjs#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on 更新
- **主要调用**：`push`、`find`、`stringify`、`slice`


<a id="fn-3"></a>
### `onServerRequest`

- **定义**：`onServerRequest(msg)`
- **定义位置**：`tests/probes/acp-mcp-probe.mjs:58`（[查看源码](../../../../../tests/probes/acp-mcp-probe.mjs#L58)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Server Request
- **主要调用**：`push`、`stringify`、`slice`、`isArray`、`find`、`String`、`startsWith`、`send`、`readFileSync`
