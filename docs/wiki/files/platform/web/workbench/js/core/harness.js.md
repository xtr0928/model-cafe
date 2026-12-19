# `platform/web/workbench/js/core/harness.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/harness.js) · 行数 15 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/harness.js`
- **语言/类型**：javascript
- **行数**：15
- **模块用途**：harness 探测与启动：启动台页面、侧栏与命令面板共用。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
harness 探测与启动：启动台页面、侧栏与命令面板共用。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `refreshDetect`

- **定义**：`async refreshDetect()`
- **定义位置**：`platform/web/workbench/js/core/harness.js:5`（[查看源码](../../../../../../../../platform/web/workbench/js/core/harness.js#L5)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `data`
- **作用**：刷新 Detect（返回 `data`）
- **主要调用**：`get`、`setState`


<a id="fn-1"></a>
### `launchHarness`

- **定义**：`async launchHarness(name, opts = {})`
- **定义位置**：`platform/web/workbench/js/core/harness.js:11`（[查看源码](../../../../../../../../platform/web/workbench/js/core/harness.js#L11)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `post('/api/harnesses/launch', body)`
- **作用**：launch Harness（返回 `post('/api/harnesses/launch', body)`）
- **主要调用**：`post`
