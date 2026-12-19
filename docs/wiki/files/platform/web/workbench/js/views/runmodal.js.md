# `platform/web/workbench/js/views/runmodal.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js) · 行数 801 · 类 0 · 函数/方法 28

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/runmodal.js`
- **语言/类型**：javascript
- **行数**：801
- **模块用途**：发起运行弹窗：选项目/绑定、外部输入、体检、发起 L2 运行命令并按审批卡批准/拒绝。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
发起运行弹窗：选项目/绑定、外部输入、体检、发起 L2 运行命令并按审批卡批准/拒绝。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `externalInputs`

- **定义**：`externalInputs(wf)`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:11`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L11)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `wf` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `out`
- **作用**：external Inputs（返回 `out`）
- **主要调用**：`Set`、`forEach`、`has`、`add`、`push`


<a id="fn-1"></a>
### `chooseWorkflowBinding`

- **定义**：`chooseWorkflowBinding(wf, bindings)`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:26`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L26)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `wf` | `动态（JS）` | — | 参数 | 是 | — |
  | `bindings` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `exact.id | covering.id | bindings[0] ? bindings[0].id : null`
- **作用**：choose Workflow Binding（返回 `exact.id`）
- **主要调用**：`keys`、`every`、`find`、`hasAll`


<a id="fn-2"></a>
### `hasAll`

- **定义**：`hasAll(b)`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:28`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L28)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `b` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `exact.id | covering.id | bindings[0] ? bindings[0].id : null`
- **作用**：has All（返回 `exact.id`）
- **主要调用**：`find`、`hasAll`


<a id="fn-3"></a>
### `refreshBootData`

- **定义**：`async refreshBootData()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:37`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L37)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `boot | state.boot`
- **作用**：刷新 Boot Data（返回 `boot`）
- **主要调用**：`get`、`setState`


<a id="fn-4"></a>
### `actorId`

- **定义**：`actorId()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:47`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L47)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `state.boot?.actor_id || 'local-human'`
- **作用**：actor Id（返回 `state.boot?.actor_id || 'local-human'`）


<a id="fn-5"></a>
### `openRunModal`

- **定义**：`async openRunModal({ workflow, bindingId, onStarted, save } = {})`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:51`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L51)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ workflow` | `动态（JS）` | — | 参数 | 是 | — |
  | `bindingId` | `动态（JS）` | — | 参数 | 是 | — |
  | `onStarted` | `动态（JS）` | — | 参数 | 是 | — |
  | `save }` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ ok: false, message } | { ok: true, value: null } | { ok: true, value: n } | { | html`<span class="muted">离线演练：运行前会自动把所有角色绑定到内置 <b>demo</b> 演练器（不调用任何模型）。</span>``
- **作用**：打开 运行 Modal（返回 `{ ok: false, message }`）
- **主要调用**：`toast`、`get`、`setState`、`String`、`externalInputs`、`slice`、`some`、`chooseWorkflowBinding`、`push`、`forEach`、`defaultInput`、`parseMaxStagesInput`


<a id="fn-6"></a>
### `defaultInput`

- **定义**：`defaultInput(id)`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:69`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L69)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：default Input
- **主要调用**：`slice`


<a id="fn-7"></a>
### `parseMaxStagesInput`

- **定义**：`parseMaxStagesInput()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:104`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L104)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ ok: false, message } | { ok: true, value: null } | { ok: true, value: n }`
- **作用**：解析 Max Stages Input（返回 `{ ok: false, message }`）
- **主要调用**：`String`、`trim`、`test`、`Number`、`isInteger`


<a id="fn-8"></a>
### `focusMaxStages`

- **定义**：`focusMaxStages()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:115`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L115)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：聚焦 Max Stages
- **主要调用**：`querySelector`、`focus`


<a id="fn-9"></a>
### `collectPayload`

- **定义**：`collectPayload()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:126`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L126)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{`
- **作用**：收集 Payload（返回 `{`）
- **主要调用**：`forEach`、`String`、`parseMaxStagesInput`、`trim`


<a id="fn-10"></a>
### `bindingSummaryHtml`

- **定义**：`bindingSummaryHtml()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:146`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L146)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<span class="muted">离线演练：运行前会自动把所有角色绑定到内置 <b>demo</b> 演练器（不调用任何模型）。</span>` | html`<span class="muted">工作流没有声明角色。</span>` | html`<span class="muted">还没有选择本机绑定。</span>` | html` | html`<span class="badge bad" title="未绑定角色会在体检时被拦下">${role} → 未绑定</span>``
- **作用**：binding Summary Html（返回 `html`<span class="muted">离线演练：运行前会自动把所有角色绑定到内置 <`）
- **主要调用**：`keys`、`find`、`map`


<a id="fn-11"></a>
### `bodyHtml`

- **定义**：`bodyHtml()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:167`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L167)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：body Html（返回 `html``）
- **主要调用**：`callout`、`map`、`icon`、`keys`、`bindingSummaryHtml`


<a id="fn-12"></a>
### `fixHints`

- **定义**：`fixHints(res)`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:252`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L252)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `res` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `out`
- **作用**：fix Hints（返回 `out`）
- **主要调用**：`filter`、`String`、`startsWith`、`push`、`includes`、`join`、`map`


<a id="fn-13"></a>
### `renderResult`

- **定义**：`renderResult()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:287`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L287)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `loadingBox('正在体检…') | html`<div>${errorBox(pfState.error, { title: '体检请求失败' })}</div>` | callout({ | html``
- **作用**：渲染 Result（返回 `loadingBox('正在体检…')`）
- **主要调用**：`loadingBox`、`errorBox`、`callout`、`filter`、`String`、`startsWith`、`join`、`icon`、`fixHints`、`map`、`toLowerCase`、`isArray`


<a id="fn-14"></a>
### `renderApproval`

- **定义**：`renderApproval()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:391`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L391)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html` | ''`
- **作用**：渲染 Approval（返回 `html``）
- **主要调用**：`callout`、`String`、`pretty`、`kv`、`icon`


<a id="fn-15"></a>
### `updateResultArea`

- **定义**：`updateResultArea()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:433`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L433)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Result Area
- **主要调用**：`querySelector`、`setHtml`、`renderResult`


<a id="fn-16"></a>
### `updateApprovalArea`

- **定义**：`updateApprovalArea()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:438`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L438)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Approval Area
- **主要调用**：`querySelector`、`setHtml`、`renderApproval`


<a id="fn-17"></a>
### `updateBindingUi`

- **定义**：`updateBindingUi()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:443`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L443)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Binding Ui
- **主要调用**：`querySelector`、`toggle`、`setHtml`、`bindingSummaryHtml`


<a id="fn-18"></a>
### `renderAllBody`

- **定义**：`renderAllBody()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:454`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L454)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 All Body
- **主要调用**：`setBody`、`bodyHtml`、`updateBindingUi`、`updateResultArea`、`updateApprovalArea`


<a id="fn-19"></a>
### `footerActions`

- **定义**：`footerActions()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:462`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L462)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[ | false`
- **作用**：footer Actions（返回 `[`）
- **主要调用**：`async`、`doPreflight`、`doStart`


<a id="fn-20"></a>
### `invalidateProposal`

- **定义**：`invalidateProposal()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:491`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L491)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：任何运行参数变化后清掉旧 proposal（旧命令不能代表新参数），底部按钮恢复为「发起运行」。
- **主要调用**：`setActions`、`footerActions`、`updateApprovalArea`

<details><summary>docstring / 说明原文</summary>

```text
任何运行参数变化后清掉旧 proposal（旧命令不能代表新参数），底部按钮恢复为「发起运行」。
```
</details>


<a id="fn-21"></a>
### `invalidatePreflight`

- **定义**：`invalidatePreflight()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:501`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L501)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：invalidate Preflight
- **主要调用**：`invalidateProposal`、`updateResultArea`


<a id="fn-22"></a>
### `doPreflight`

- **定义**：`async doPreflight()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:510`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L510)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：do Preflight
- **主要调用**：`parseMaxStagesInput`、`toast`、`focusMaxStages`、`collectPayload`、`updateResultArea`、`post`、`encodeURIComponent`


<a id="fn-23"></a>
### `doStart`

- **定义**：`async doStart(api)`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:532`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L532)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `api` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：do 启动
- **主要调用**：`parseMaxStagesInput`、`toast`、`focusMaxStages`、`save`、`updateResultArea`、`collectPayload`、`updateApprovalArea`、`post`、`isArray`、`join`、`Error`、`setActions`


<a id="fn-24"></a>
### `handleApproval`

- **定义**：`async handleApproval(kind)`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:595`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L595)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `kind` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：处理 Approval
- **主要调用**：`updateApprovalArea`、`encodeURIComponent`、`post`、`actorId`、`toast`、`refreshBootData`、`close`、`onStarted`、`error`、`String`


<a id="fn-25"></a>
### `createProject`

- **定义**：`async createProject()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:666`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L666)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：创建 Project
- **主要调用**：`trim`、`toast`、`post`、`push`、`invalidateProposal`、`renderAllBody`、`refreshBootData`、`String`


<a id="fn-26"></a>
### `openConfigBinding`

- **定义**：`openConfigBinding()`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:690`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L690)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Config Binding
- **主要调用**：`openBindingMatrix`、`async`、`refreshBootData`、`isArray`、`slice`、`some`、`push`、`querySelector`、`invalidateProposal`、`renderAllBody`、`toast`


<a id="fn-27"></a>
### `bindEvents`

- **定义**：`bindEvents(api)`
- **定义位置**：`platform/web/workbench/js/views/runmodal.js:716`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runmodal.js#L716)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `api` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：绑定 Events
- **主要调用**：`push`、`acts`、`renderAllBody`、`createProject`、`openConfigBinding`、`querySelector`、`invalidateProposal`、`doPreflight`、`handleApproval`、`listen`、`invalidatePreflight`、`updateBindingUi`
