# `platform/web/workbench/js/views/workflows.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/workflows.js) · 行数 595 · 类 0 · 函数/方法 20

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/workflows.js`
- **语言/类型**：javascript
- **行数**：595
- **模块用途**：工作流：库（卡片网格、搜索、排序、新建 / 复制 / 删除）与编辑器外壳

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
工作流：库（卡片网格、搜索、排序、新建 / 复制 / 删除）与编辑器外壳
（顶栏、本机绑定条、画布、属性面板、校验面板、离开守卫）。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `validationBadge`

- **定义**：`validationBadge(v)`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:23`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L23)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `v` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `badge('未校验', '') | badge('十项校验通过', 'ok') | badge((v.errors || 0) + ' 项错误', 'bad')`
- **作用**：validation 生成徽章（返回 `badge('未校验', '')`）
- **主要调用**：`badge`


<a id="fn-1"></a>
### `openCreateModal`

- **定义**：`openCreateModal()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:29`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L29)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false`
- **作用**：打开 创建 Modal（返回 `false`）
- **主要调用**：`openModal`、`map`、`async`、`querySelector`、`trim`、`toast`、`post`、`navigate`、`encodeURIComponent`


<a id="fn-2"></a>
### `renderLibrary`

- **定义**：`async renderLibrary(ctx)`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:76`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L76)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ctx` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `true | [wf.name, wf.id, wf.summary].some((text) => String(text || '').toLowerCase().includes(q)) | [...list].sort((a, b) => String(a.name || a.id).localeCompare(String(b.name || b.id), 'zh-CN')) | [...list].sort((a, b) => (b.node_count || 0) - (a.node_count || 0)) | [...list].sort((a, b) => String(b.modified_at || '').localeCompare(String(a.modified_at || '')))`
- **作用**：------------------------------------------------------------------ 工作流库
- **主要调用**：`visible`、`trim`、`toLowerCase`、`filter`、`some`、`String`、`includes`、`sort`、`localeCompare`、`card`、`icon`、`validationBadge`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------------ 工作流库
```
</details>


<a id="fn-3"></a>
### `visible`

- **定义**：`visible()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:80`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L80)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `true | [wf.name, wf.id, wf.summary].some((text) => String(text || '').toLowerCase().includes(q)) | [...list].sort((a, b) => String(a.name || a.id).localeCompare(String(b.name || b.id), 'zh-CN')) | [...list].sort((a, b) => (b.node_count || 0) - (a.node_count || 0)) | [...list].sort((a, b) => String(b.modified_at || '').localeCompare(String(a.modified_at || '')))`
- **作用**：visible（返回 `true`）
- **主要调用**：`trim`、`toLowerCase`、`filter`、`some`、`String`、`includes`、`sort`、`localeCompare`


<a id="fn-4"></a>
### `card`

- **定义**：`card(wf)`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:91`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L91)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `wf` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：card（返回 `html``）
- **主要调用**：`icon`、`validationBadge`、`shortId`、`fmtRelative`


<a id="fn-5"></a>
### `renderGrid`

- **定义**：`renderGrid()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:120`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L120)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Grid
- **主要调用**：`querySelector`、`visible`、`String`、`map`、`emptyState`


<a id="fn-6"></a>
### `render`

- **定义**：`render()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:133`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L133)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染
- **主要调用**：`String`、`loadingBox`、`errorBox`、`icon`、`renderGrid`


<a id="fn-7"></a>
### `load`

- **定义**：`async load()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:167`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L167)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：加载
- **主要调用**：`render`、`get`


<a id="fn-8"></a>
### `duplicate`

- **定义**：`async duplicate(id)`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:182`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L182)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：duplicate
- **主要调用**：`post`、`encodeURIComponent`、`toast`、`navigate`


<a id="fn-9"></a>
### `remove`

- **定义**：`async remove(id)`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:192`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L192)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：remove
- **主要调用**：`confirmDialog`、`del`、`encodeURIComponent`、`toast`、`load`


<a id="fn-10"></a>
### `renderInspectorFallback`

- **定义**：`renderInspectorFallback(el, editor)`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:269`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L269)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `editor` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------------ 编辑器
- **主要调用**：`node`、`String`、`callout`、`pretty`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------------ 编辑器
```
</details>


<a id="fn-11"></a>
### `renderEditor`

- **定义**：`async renderEditor(ctx)`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:285`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L285)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ctx` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：渲染 Editor（返回 `html``）
- **主要调用**：`String`、`loadingBox`、`get`、`encodeURIComponent`、`errorBox`、`icon`、`acts`、`navigate`、`createEditor`、`querySelector`、`cleanup`、`mountCanvas`


<a id="fn-12"></a>
### `renderBind`

- **定义**：`renderBind()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:357`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L357)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 绑定
- **主要调用**：`keys`、`find`、`filter`、`String`、`icon`、`map`


<a id="fn-13"></a>
### `renderFindings`

- **定义**：`renderFindings()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:376`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L376)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：渲染 Findings（返回 `html``）
- **主要调用**：`nodes`、`map`、`String`、`badge`、`toUpperCase`、`find`、`mentionsId`


<a id="fn-14"></a>
### `renderStatus`

- **定义**：`renderStatus()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:408`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L408)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Status
- **主要调用**：`querySelector`、`isDirty`、`canUndo`、`canRedo`、`String`、`validationBadge`


<a id="fn-15"></a>
### `openRun`

- **定义**：`async openRun()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:419`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L419)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 运行
- **主要调用**：`import`、`toast`、`isDirty`、`save`、`openRunModal`、`navigate`、`encodeURIComponent`


<a id="fn-16"></a>
### `openMatrix`

- **定义**：`async openMatrix()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:445`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L445)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Matrix
- **主要调用**：`import`、`toast`、`node`、`openBindingMatrix`、`async`、`get`、`setBindingId`、`renderBind`


<a id="fn-17"></a>
### `removeWorkflow`

- **定义**：`async removeWorkflow()`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:470`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L470)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：remove Workflow
- **主要调用**：`confirmDialog`、`remove`、`toast`、`setLeaveGuard`、`navigate`


<a id="fn-18"></a>
### `key`

- **定义**：`key(combo, handler, description, allowInInput = false)`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:536`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L536)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `combo` | `动态（JS）` | — | 参数 | 是 | — |
  | `handler` | `动态（JS）` | — | 参数 | 是 | — |
  | `description` | `动态（JS）` | — | 参数 | 是 | — |
  | `allowInInput` | `动态（JS）` | `false` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：⌘S / ⌘Enter 在属性面板输入框里也要生效：属性面板已在 window 捕获阶段先 flush 待提交编辑。
- **主要调用**：`cleanup`、`bindKey`、`key`、`save`

<details><summary>docstring / 说明原文</summary>

```text
⌘S / ⌘Enter 在属性面板输入框里也要生效：属性面板已在 window 捕获阶段先 flush 待提交编辑。
```
</details>


<a id="fn-19"></a>
### `consumeIntent`

- **定义**：`consumeIntent(intent)`
- **定义位置**：`platform/web/workbench/js/views/workflows.js:573`（[查看源码](../../../../../../../../platform/web/workbench/js/views/workflows.js#L573)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `intent` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：已经停在这个工作流时 navigate() 不会触发路由，所以意图通过总线广播过来： 适用就立刻消费（并清掉全局意图），不适用就留给 takeIntent 交给别的页面。
- **主要调用**：`takeIntent`、`openRun`

<details><summary>docstring / 说明原文</summary>

```text
已经停在这个工作流时 navigate() 不会触发路由，所以意图通过总线广播过来： 适用就立刻消费（并清掉全局意图），不适用就留给 takeIntent 交给别的页面。
```
</details>
