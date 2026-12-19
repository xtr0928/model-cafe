# `platform/web/workbench/js/core/state.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/state.js) · 行数 53 · 类 0 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/state.js`
- **语言/类型**：javascript
- **行数**：53
- **模块用途**：全局共享状态：只放跨视图都要用的东西，视图私有状态留在各自模块里。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
全局共享状态：只放跨视图都要用的东西，视图私有状态留在各自模块里。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `setState`

- **定义**：`setState(patch, topic = 'state')`
- **定义位置**：`platform/web/workbench/js/core/state.js:16`（[查看源码](../../../../../../../../platform/web/workbench/js/core/state.js#L16)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `patch` | `动态（JS）` | — | 参数 | 是 | — |
  | `topic` | `动态（JS）` | `'state'` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：set 状态
- **主要调用**：`assign`、`emit`


<a id="fn-1"></a>
### `boot`

- **定义**：`boot()`
- **定义位置**：`platform/web/workbench/js/core/state.js:21`（[查看源码](../../../../../../../../platform/web/workbench/js/core/state.js#L21)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `state.boot || {}`
- **作用**：boot（返回 `state.boot || {}`）


<a id="fn-2"></a>
### `workflows`

- **定义**：`workflows()`
- **定义位置**：`platform/web/workbench/js/core/state.js:25`（[查看源码](../../../../../../../../platform/web/workbench/js/core/state.js#L25)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `boot().workflows || []`
- **作用**：workflows（返回 `boot().workflows || []`）
- **主要调用**：`boot`


<a id="fn-3"></a>
### `runs`

- **定义**：`runs()`
- **定义位置**：`platform/web/workbench/js/core/state.js:29`（[查看源码](../../../../../../../../platform/web/workbench/js/core/state.js#L29)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `boot().runs || []`
- **作用**：runs（返回 `boot().runs || []`）
- **主要调用**：`boot`


<a id="fn-4"></a>
### `agents`

- **定义**：`agents()`
- **定义位置**：`platform/web/workbench/js/core/state.js:33`（[查看源码](../../../../../../../../platform/web/workbench/js/core/state.js#L33)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `boot().agents || []`
- **作用**：agents（返回 `boot().agents || []`）
- **主要调用**：`boot`


<a id="fn-5"></a>
### `setIntent`

- **定义**：`setIntent(value)`
- **定义位置**：`platform/web/workbench/js/core/state.js:39`（[查看源码](../../../../../../../../platform/web/workbench/js/core/state.js#L39)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：set Intent
- **主要调用**：`navigate`、`emit`


<a id="fn-6"></a>
### `takeIntent`

- **定义**：`takeIntent()`
- **定义位置**：`platform/web/workbench/js/core/state.js:45`（[查看源码](../../../../../../../../platform/web/workbench/js/core/state.js#L45)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `value`
- **作用**：take Intent（返回 `value`）


<a id="fn-7"></a>
### `harnessList`

- **定义**：`harnessList()`
- **定义位置**：`platform/web/workbench/js/core/state.js:51`（[查看源码](../../../../../../../../platform/web/workbench/js/core/state.js#L51)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `state.detect?.harnesses || boot().harnesses || []`
- **作用**：harness List（返回 `state.detect?.harnesses || boot().harnesses || [`）
- **主要调用**：`boot`
