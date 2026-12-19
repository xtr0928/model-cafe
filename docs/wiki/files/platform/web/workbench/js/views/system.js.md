# `platform/web/workbench/js/views/system.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/system.js) · 行数 562 · 类 0 · 函数/方法 21

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/system.js`
- **语言/类型**：javascript
- **行数**：562
- **模块用途**：系统与档案：工作区信息、运行约束、完整性巡检（事件链 + 项目基线）、harness 能力档案表、事件统计。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
系统与档案：工作区信息、运行约束、完整性巡检（事件链 + 项目基线）、harness 能力档案表、事件统计。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `alive`

- **定义**：`alive()`
- **定义位置**：`platform/web/workbench/js/views/system.js:40`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L40)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[p.id, { ok: true, data }] | [p.id, { ok: false, error: err }]`
- **作用**：alive（返回 `[p.id, { ok: true, data }]`）
- **主要调用**：`verifyProjects`、`all`、`map`、`async`、`get`、`encodeURIComponent`、`alive`


<a id="fn-1"></a>
### `verifyProjects`

- **定义**：`async verifyProjects()`
- **定义位置**：`platform/web/workbench/js/views/system.js:43`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L43)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[p.id, { ok: true, data }] | [p.id, { ok: false, error: err }]`
- **作用**：---------------------------------------------------------------- 数据
- **主要调用**：`all`、`map`、`async`、`get`、`encodeURIComponent`、`alive`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 数据
```
</details>


<a id="fn-2"></a>
### `loadAll`

- **定义**：`async loadAll()`
- **定义位置**：`platform/web/workbench/js/views/system.js:59`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L59)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：加载 All
- **主要调用**：`allSettled`、`get`、`alive`、`setState`、`verifyProjects`、`Date`、`toISOString`


<a id="fn-3"></a>
### `recheck`

- **定义**：`async recheck()`
- **定义位置**：`platform/web/workbench/js/views/system.js:91`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L91)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 动作
- **主要调用**：`render`、`loadAll`、`alive`、`toast`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 动作
```
</details>


<a id="fn-4"></a>
### `verifyOne`

- **定义**：`async verifyOne(id)`
- **定义位置**：`platform/web/workbench/js/views/system.js:109`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L109)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：verify One
- **主要调用**：`render`、`get`、`encodeURIComponent`、`alive`、`toast`


<a id="fn-5"></a>
### `rebaseline`

- **定义**：`async rebaseline(id)`
- **定义位置**：`platform/web/workbench/js/views/system.js:130`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L130)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：rebaseline
- **主要调用**：`find`、`confirmDialog`、`alive`、`render`、`post`、`encodeURIComponent`、`toast`、`String`、`slice`、`loadAll`


<a id="fn-6"></a>
### `createProject`

- **定义**：`async createProject()`
- **定义位置**：`platform/web/workbench/js/views/system.js:166`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L166)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：创建 Project
- **主要调用**：`querySelector`、`trim`、`toast`、`focus`、`confirmDialog`、`alive`、`render`、`post`、`String`、`slice`、`loadAll`


<a id="fn-7"></a>
### `focusNewProject`

- **定义**：`focusNewProject()`
- **定义位置**：`platform/web/workbench/js/views/system.js:204`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L204)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：聚焦 New Project
- **主要调用**：`querySelector`、`scrollIntoView`、`focus`


<a id="fn-8"></a>
### `render`

- **定义**：`render()`
- **定义位置**：`platform/web/workbench/js/views/system.js:213`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L213)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 渲染
- **主要调用**：`String`、`loadingBox`、`errorBox`、`fmtClock`、`icon`、`workspaceCard`、`rulesCard`、`integritySection`、`profilesSection`、`statsSection`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 渲染
```
</details>


<a id="fn-9"></a>
### `workspaceCard`

- **定义**：`workspaceCard(boot)`
- **定义位置**：`platform/web/workbench/js/views/system.js:237`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L237)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `boot` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：workspace Card（返回 `html``）
- **主要调用**：`icon`、`badge`、`kv`、`copyable`


<a id="fn-10"></a>
### `rulesCard`

- **定义**：`rulesCard()`
- **定义位置**：`platform/web/workbench/js/views/system.js:261`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L261)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：rules Card（返回 `html``）
- **主要调用**：`icon`、`map`


<a id="fn-11"></a>
### `integritySection`

- **定义**：`integritySection()`
- **定义位置**：`platform/web/workbench/js/views/system.js:286`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L286)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：integrity Section（返回 `html``）
- **主要调用**：`sectionHead`、`errorBox`、`eventsBlock`、`projectBlock`、`newProjectRow`


<a id="fn-12"></a>
### `eventsBlock`

- **定义**：`eventsBlock(ev)`
- **定义位置**：`platform/web/workbench/js/views/system.js:297`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L297)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | html``
- **作用**：events Block（返回 `''`）
- **主要调用**：`icon`、`stateBadge`、`badge`、`kv`、`fmtNumber`、`copyable`、`shortId`、`slice`、`join`、`callout`、`map`


<a id="fn-13"></a>
### `projectBlock`

- **定义**：`projectBlock(projs)`
- **定义位置**：`platform/web/workbench/js/views/system.js:340`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L340)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `projs` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：project Block（返回 `html``）
- **主要调用**：`sectionHead`、`errorBox`、`map`、`projectRow`、`emptyState`


<a id="fn-14"></a>
### `projectRow`

- **定义**：`projectRow(p)`
- **定义位置**：`platform/web/workbench/js/views/system.js:351`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L351)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `p` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：project Row（返回 `html``）
- **主要调用**：`badge`、`isArray`、`split`、`pop`、`stateBadge`、`slice`、`icon`、`copyable`、`shortId`、`callout`、`String`、`join`


<a id="fn-15"></a>
### `newProjectRow`

- **定义**：`newProjectRow()`
- **定义位置**：`platform/web/workbench/js/views/system.js:392`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L392)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：new Project Row（返回 `html``）
- **主要调用**：`icon`


<a id="fn-16"></a>
### `boolCell`

- **定义**：`boolCell(v)`
- **定义位置**：`platform/web/workbench/js/views/system.js:407`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L407)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `v` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `v ? badge('支持', 'ok') : badge('不支持', '')`
- **作用**：bool Cell（返回 `v ? badge('支持', 'ok') : badge('不支持', '')`）
- **主要调用**：`badge`


<a id="fn-17"></a>
### `probeBadge`

- **定义**：`probeBadge(status)`
- **定义位置**：`platform/web/workbench/js/views/system.js:411`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L411)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `status` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `badge('未探测', '') | badge('契约实测', 'ok') | badge('内置演练器', 'warn') | badge(status, '')`
- **作用**：probe 生成徽章（返回 `badge('未探测', '')`）
- **主要调用**：`badge`


<a id="fn-18"></a>
### `profilesSection`

- **定义**：`profilesSection(boot)`
- **定义位置**：`platform/web/workbench/js/views/system.js:418`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L418)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `boot` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：profiles Section（返回 `html``）
- **主要调用**：`Map`、`map`、`sectionHead`、`get`、`badge`、`stateBadge`、`boolCell`、`probeBadge`、`emptyState`


<a id="fn-19"></a>
### `barPanel`

- **定义**：`barPanel({ title, ico, entries, emptyTitle, emptySub, act, actLabel })`
- **定义位置**：`platform/web/workbench/js/views/system.js:456`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L456)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ title` | `动态（JS）` | — | 参数 | 是 | — |
  | `ico` | `动态（JS）` | — | 参数 | 是 | — |
  | `entries` | `动态（JS）` | — | 参数 | 是 | — |
  | `emptyTitle` | `动态（JS）` | — | 参数 | 是 | — |
  | `emptySub` | `动态（JS）` | — | 参数 | 是 | — |
  | `act` | `动态（JS）` | — | 参数 | 是 | — |
  | `actLabel }` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：bar Panel（返回 `html``）
- **主要调用**：`slice`、`max`、`map`、`Number`、`reduce`、`icon`、`fmtNumber`、`round`、`emptyState`


<a id="fn-20"></a>
### `statsSection`

- **定义**：`statsSection()`
- **定义位置**：`platform/web/workbench/js/views/system.js:491`（[查看源码](../../../../../../../../platform/web/workbench/js/views/system.js#L491)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：stats Section（返回 `html``）
- **主要调用**：`fmtNumber`、`sectionHead`、`errorBox`、`barPanel`、`entries`
