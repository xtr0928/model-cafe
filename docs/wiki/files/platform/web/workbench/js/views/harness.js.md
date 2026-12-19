# `platform/web/workbench/js/views/harness.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/harness.js) · 行数 161 · 类 0 · 函数/方法 5

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/harness.js`
- **语言/类型**：javascript
- **行数**：161
- **模块用途**：Harness 启动台：每次打开自动探测本机 CLI，一键在终端里拉起。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Harness 启动台：每次打开自动探测本机 CLI，一键在终端里拉起。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `statusBadge`

- **定义**：`statusBadge(h)`
- **定义位置**：`platform/web/workbench/js/views/harness.js:25`（[查看源码](../../../../../../../../platform/web/workbench/js/views/harness.js#L25)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `h` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `badge('内置演练', 'warn') | h.installed ? badge('已安装', 'ok') : badge('未安装', '')`
- **作用**：status 生成徽章（返回 `badge('内置演练', 'warn')`）
- **主要调用**：`badge`


<a id="fn-1"></a>
### `card`

- **定义**：`card(h)`
- **定义位置**：`platform/web/workbench/js/views/harness.js:30`（[查看源码](../../../../../../../../platform/web/workbench/js/views/harness.js#L30)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `h` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：card（返回 `html``）
- **主要调用**：`join`、`icon`、`statusBadge`、`kv`、`copyable`


<a id="fn-2"></a>
### `render`

- **定义**：`render()`
- **定义位置**：`platform/web/workbench/js/views/harness.js:64`（[查看源码](../../../../../../../../platform/web/workbench/js/views/harness.js#L64)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染
- **主要调用**：`String`、`loadingBox`、`errorBox`、`filter`、`callout`、`map`、`fmtRelative`、`icon`、`sectionHead`、`emptyState`


<a id="fn-3"></a>
### `load`

- **定义**：`async load()`
- **定义位置**：`platform/web/workbench/js/views/harness.js:105`（[查看源码](../../../../../../../../platform/web/workbench/js/views/harness.js#L105)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：加载
- **主要调用**：`render`、`refreshDetect`


<a id="fn-4"></a>
### `launch`

- **定义**：`async launch(name, mode)`
- **定义位置**：`platform/web/workbench/js/views/harness.js:120`（[查看源码](../../../../../../../../platform/web/workbench/js/views/harness.js#L120)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `动态（JS）` | — | 参数 | 是 | — |
  | `mode` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：launch
- **主要调用**：`querySelector`、`launchHarness`、`toast`
