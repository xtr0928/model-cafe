# `platform/web/workbench/js/core/live.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/live.js) · 行数 77 · 类 0 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/live.js`
- **语言/类型**：javascript
- **行数**：77
- **模块用途**：实时事件流（SSE）：事件是事实源，页面只是投影。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
实时事件流（SSE）：事件是事实源，页面只是投影。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `setConnected`

- **定义**：`setConnected(connected)`
- **定义位置**：`platform/web/workbench/js/core/live.js:11`（[查看源码](../../../../../../../../platform/web/workbench/js/core/live.js#L11)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `connected` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：set Connected
- **主要调用**：`emit`


<a id="fn-1"></a>
### `scheduleFlush`

- **定义**：`scheduleFlush()`
- **定义位置**：`platform/web/workbench/js/core/live.js:17`（[查看源码](../../../../../../../../platform/web/workbench/js/core/live.js#L17)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：schedule Flush
- **主要调用**：`setTimeout`、`emit`、`scheduleCounts`


<a id="fn-2"></a>
### `scheduleCounts`

- **定义**：`scheduleCounts()`
- **定义位置**：`platform/web/workbench/js/core/live.js:28`（[查看源码](../../../../../../../../platform/web/workbench/js/core/live.js#L28)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：schedule Counts
- **主要调用**：`setTimeout`、`refreshCounts`


<a id="fn-3"></a>
### `refreshCounts`

- **定义**：`async refreshCounts()`
- **定义位置**：`platform/web/workbench/js/core/live.js:36`（[查看源码](../../../../../../../../platform/web/workbench/js/core/live.js#L36)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：刷新 Counts
- **主要调用**：`get`、`setState`


<a id="fn-4"></a>
### `connect`

- **定义**：`connect()`
- **定义位置**：`platform/web/workbench/js/core/live.js:48`（[查看源码](../../../../../../../../platform/web/workbench/js/core/live.js#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：connect
- **主要调用**：`close`、`EventSource`、`setConnected`、`parse`、`push`、`emit`、`scheduleFlush`


<a id="fn-5"></a>
### `startLive`

- **定义**：`startLive()`
- **定义位置**：`platform/web/workbench/js/core/live.js:73`（[查看源码](../../../../../../../../platform/web/workbench/js/core/live.js#L73)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：启动 Live
- **主要调用**：`connect`、`refreshCounts`、`setInterval`
