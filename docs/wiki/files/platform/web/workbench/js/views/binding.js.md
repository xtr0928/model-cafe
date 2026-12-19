# `platform/web/workbench/js/views/binding.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/binding.js) · 行数 1296 · 类 0 · 函数/方法 48

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/binding.js`
- **语言/类型**：javascript
- **行数**：1296
- **模块用途**：本机绑定矩阵弹窗：角色 × (harness, provider, model)，本机 harness 检测、模型候选与探测、L2 保存审批。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
本机绑定矩阵弹窗：角色 × (harness, provider, model)，本机 harness 检测、模型候选与探测、L2 保存审批。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `bindingNewId`

- **定义**：`bindingNewId(workflowId)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:17`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L17)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `workflowId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `text || 'workflow-binding'`
- **作用**：binding New Id（返回 `text || 'workflow-binding'`）
- **主要调用**：`String`、`toLowerCase`、`replace`、`slice`


<a id="fn-1"></a>
### `normalizeBindingId`

- **定义**：`normalizeBindingId(raw, workflowId)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:26`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L26)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | `动态（JS）` | — | 参数 | 是 | — |
  | `workflowId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `bindingNewId(workflowId) | text`
- **作用**：与后端 _slug 保持同口径，避免前端检查重名时与落盘 ID 不一致。
- **主要调用**：`String`、`trim`、`toLowerCase`、`replace`、`bindingNewId`、`slice`、`test`

<details><summary>docstring / 说明原文</summary>

```text
与后端 _slug 保持同口径，避免前端检查重名时与落盘 ID 不一致。
```
</details>


<a id="fn-2"></a>
### `refreshBootData`

- **定义**：`async refreshBootData()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:38`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L38)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `boot | state.boot`
- **作用**：刷新 Boot Data（返回 `boot`）
- **主要调用**：`get`、`setState`


<a id="fn-3"></a>
### `openBindingMatrix`

- **定义**：`async openBindingMatrix({ workflowId, bindingId, fallbackBindingId, focusRole, onDone } = {})`
- **定义位置**：`platform/web/workbench/js/views/binding.js:48`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L48)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ workflowId` | `动态（JS）` | — | 参数 | 是 | — |
  | `bindingId` | `动态（JS）` | — | 参数 | 是 | — |
  | `fallbackBindingId` | `动态（JS）` | — | 参数 | 是 | — |
  | `focusRole` | `动态（JS）` | — | 参数 | 是 | — |
  | `onDone }` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `state.boot?.actor_id || 'local-human' | JSON.stringify({ binding_id: cfg.binding_id || '', roles: cfg.roles || [] }) | snapshotConfig() !== m.loadedSnapshot | list.sort((a, b) => { | 1`
- **作用**：打开 Binding Matrix（返回 `state.boot?.actor_id || 'local-human'`）
- **主要调用**：`toast`、`qs`、`get`、`encodeURIComponent`、`String`、`bindingNewId`、`keys`、`actorId`、`snapshotConfig`、`stringify`、`hasUnsavedChanges`、`sortedHarnesses`


<a id="fn-4"></a>
### `recs`

- **定义**：`recs()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:92`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L92)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `state.boot?.actor_id || 'local-human'`
- **作用**：------------------------------------------------------------ 数据辅助
- **主要调用**：`actorId`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 数据辅助
```
</details>


<a id="fn-5"></a>
### `actorId`

- **定义**：`actorId()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:94`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L94)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `state.boot?.actor_id || 'local-human'`
- **作用**：actor Id（返回 `state.boot?.actor_id || 'local-human'`）


<a id="fn-6"></a>
### `snapshotConfig`

- **定义**：`snapshotConfig()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:99`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L99)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `JSON.stringify({ binding_id: cfg.binding_id || '', roles: cfg.roles || [] })`
- **作用**：只比较会被保存的绑定内容（角色 -> harness/provider/model），忽略 catalog 等只读元数据。
- **主要调用**：`stringify`

<details><summary>docstring / 说明原文</summary>

```text
只比较会被保存的绑定内容（角色 -> harness/provider/model），忽略 catalog 等只读元数据。
```
</details>


<a id="fn-7"></a>
### `hasUnsavedChanges`

- **定义**：`hasUnsavedChanges()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:104`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L104)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `snapshotConfig() !== m.loadedSnapshot`
- **作用**：has Unsaved Changes（返回 `snapshotConfig() !== m.loadedSnapshot`）
- **主要调用**：`snapshotConfig`


<a id="fn-8"></a>
### `sortedHarnesses`

- **定义**：`sortedHarnesses()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:108`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L108)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `list.sort((a, b) => { | 1 | -1 | String(a.name).localeCompare(String(b.name))`
- **作用**：sorted Harnesses（返回 `list.sort((a, b) => {`）
- **主要调用**：`slice`、`sort`、`String`、`localeCompare`


<a id="fn-9"></a>
### `harnessByName`

- **定义**：`harnessByName(name)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:117`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L117)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | (m.localHarnesses || []).find((h) => h.name === name)`
- **作用**：harness By Name（返回 `null`）
- **主要调用**：`find`


<a id="fn-10"></a>
### `providersOf`

- **定义**：`providersOf(h)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:124`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L124)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `h` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[] | h.providers | (cat && cat.providers) || []`
- **作用**：providers Of（返回 `[]`）
- **主要调用**：`isArray`、`find`


<a id="fn-11"></a>
### `providerOf`

- **定义**：`providerOf(h, pid)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:131`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L131)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `h` | `动态（JS）` | — | 参数 | 是 | — |
  | `pid` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | providersOf(h).find((p) => p.id === pid) || null`
- **作用**：provider Of（返回 `null`）
- **主要调用**：`providersOf`、`find`


<a id="fn-12"></a>
### `defaultHarness`

- **定义**：`defaultHarness()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:136`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L136)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | rec.harness | real ? real.name : ''`
- **作用**：default Harness（返回 `''`）
- **主要调用**：`sortedHarnesses`、`recs`、`some`、`find`


<a id="fn-13"></a>
### `defaultProviderFor`

- **定义**：`defaultProviderFor(h)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:150`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L150)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `h` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | pref.id | enabled ? enabled.id : ''`
- **作用**：default Provider For（返回 `''`）
- **主要调用**：`providersOf`、`find`


<a id="fn-14"></a>
### `defaultModelFor`

- **定义**：`defaultModelFor(h, pid)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:162`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L162)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `h` | `动态（JS）` | — | 参数 | 是 | — |
  | `pid` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | def | prov.models[0] | h.default_model | models[0] || ''`
- **作用**：default Model For（返回 `''`）
- **主要调用**：`providerOf`、`isArray`、`includes`、`modelsFor`


<a id="fn-15"></a>
### `modelsFor`

- **定义**：`modelsFor(harnessName, providerId)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:175`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L175)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harnessName` | `动态（JS）` | — | 参数 | 是 | — |
  | `providerId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `out`
- **作用**：models For（返回 `out`）
- **主要调用**：`harnessByName`、`Set`、`forEach`、`has`、`add`、`push`、`providersOf`、`filter`


<a id="fn-16"></a>
### `add`

- **定义**：`add(list)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:179`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L179)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `list` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：add
- **主要调用**：`has`、`add`、`push`


<a id="fn-17"></a>
### `modelNamesFor`

- **定义**：`modelNamesFor(harnessName, providerId)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:195`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L195)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harnessName` | `动态（JS）` | — | 参数 | 是 | — |
  | `providerId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `names`
- **作用**：model Names For（返回 `names`）
- **主要调用**：`harnessByName`、`providersOf`、`forEach`、`assign`


<a id="fn-18"></a>
### `gatesInfo`

- **定义**：`gatesInfo(harnessName, providerId)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:205`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L205)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harnessName` | `动态（JS）` | — | 参数 | 是 | — |
  | `providerId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ prof, gates, passed, missing, known: !!prof }`
- **作用**：gates Info（返回 `{ prof, gates, passed, missing, known: !!prof }`）
- **主要调用**：`find`、`map`、`includes`、`filter`


<a id="fn-19"></a>
### `gatesHtml`

- **定义**：`gatesHtml(harnessName, providerId, labelPrefix = '')`
- **定义位置**：`platform/web/workbench/js/views/binding.js:214`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L214)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harnessName` | `动态（JS）` | — | 参数 | 是 | — |
  | `providerId` | `动态（JS）` | — | 参数 | 是 | — |
  | `labelPrefix` | `动态（JS）` | `''` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：gates Html（返回 `html``）
- **主要调用**：`gatesInfo`、`meter`、`stateBadge`、`badge`、`map`、`icon`


<a id="fn-20"></a>
### `syncSelectionDefaults`

- **定义**：`syncSelectionDefaults()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:231`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L231)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步 Selection Defaults
- **主要调用**：`harnessByName`、`recs`、`defaultProviderFor`、`defaultModelFor`


<a id="fn-21"></a>
### `fillProbeFromProvider`

- **定义**：`fillProbeFromProvider()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:241`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L241)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：fill Probe From Provider
- **主要调用**：`harnessByName`、`providerOf`


<a id="fn-22"></a>
### `adoptConfig`

- **定义**：`adoptConfig(cfg)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:251`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L251)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cfg` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：adopt Config
- **主要调用**：`harnessByName`、`defaultHarness`、`syncSelectionDefaults`、`fillProbeFromProvider`


<a id="fn-23"></a>
### `resetEditingRole`

- **定义**：`resetEditingRole()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:267`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L267)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：重置 Editing Role
- **主要调用**：`some`、`find`


<a id="fn-24"></a>
### `applyLocalToRow`

- **定义**：`applyLocalToRow(idx)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:278`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L278)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `idx` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：apply Local To Row（返回 `false`）


<a id="fn-25"></a>
### `renderTargetOptions`

- **定义**：`renderTargetOptions()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:290`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L290)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `opts`
- **作用**：------------------------------------------------------------ 渲染
- **主要调用**：`map`、`some`、`push`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 渲染
```
</details>


<a id="fn-26"></a>
### `harnessOptions`

- **定义**：`harnessOptions(list, selected)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:302`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L302)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `list` | `动态（JS）` | — | 参数 | 是 | — |
  | `selected` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<option value="">先检测本机 Harness</option>` | list.map((h) => {`
- **作用**：harness Options（返回 `html`<option value="">先检测本机 Harness</option>``）
- **主要调用**：`map`、`join`


<a id="fn-27"></a>
### `harnessNote`

- **定义**：`harnessNote(name)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:314`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L314)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'还没有检测到可选 harness' | '未找到该 harness' | parts.join(' · ')`
- **作用**：harness Note（返回 `'还没有检测到可选 harness'`）
- **主要调用**：`harnessByName`、`push`、`join`


<a id="fn-28"></a>
### `coverageHtml`

- **定义**：`coverageHtml(rows, bound, unbound)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:328`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L328)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rows` | `动态（JS）` | — | 参数 | 是 | — |
  | `bound` | `动态（JS）` | — | 参数 | 是 | — |
  | `unbound` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `callout({ toneName: 'warn', title: '工作流没有角色', text: '先在编辑器的「角色管理」里添加角色，再回来配置本机绑定。' }) | html``
- **作用**：coverage Html（返回 `callout({ toneName: 'warn', title: '工作流没有角色', te`）
- **主要调用**：`callout`、`round`、`badge`、`progress`、`map`、`icon`


<a id="fn-29"></a>
### `localHarnessSection`

- **定义**：`localHarnessSection()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:350`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L350)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：local Harness Section（返回 `html``）
- **主要调用**：`sortedHarnesses`、`filter`、`entries`、`map`、`join`、`badge`、`harnessOptions`、`harnessNote`


<a id="fn-30"></a>
### `probeHtml`

- **定义**：`probeHtml(h, prov)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:404`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L404)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `h` | `动态（JS）` | — | 参数 | 是 | — |
  | `prov` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：probe Html（返回 `html``）
- **主要调用**：`icon`、`callout`、`String`、`gatesHtml`、`slice`、`map`


<a id="fn-31"></a>
### `localConfigSection`

- **定义**：`localConfigSection()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:450`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L450)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：local Config Section（返回 `html``）
- **主要调用**：`harnessByName`、`providersOf`、`find`、`modelsFor`、`slice`、`includes`、`unshift`、`modelNamesFor`、`join`、`map`、`filter`、`kv`


<a id="fn-32"></a>
### `editRowHtml`

- **定义**：`editRowHtml(row, idx, harnesses)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:551`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L551)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `row` | `动态（JS）` | — | 参数 | 是 | — |
  | `idx` | `动态（JS）` | — | 参数 | 是 | — |
  | `harnesses` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：edit Row Html（返回 `html``）
- **主要调用**：`harnessByName`、`providersOf`、`modelsFor`、`modelNamesFor`、`slice`、`includes`、`unshift`、`concat`、`map`、`icon`、`gatesHtml`


<a id="fn-33"></a>
### `matrixSection`

- **定义**：`matrixSection(rows)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:598`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L598)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rows` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `ua - ub | a.idx - b.idx | html``
- **作用**：matrix Section（返回 `ua - ub`）
- **主要调用**：`sortedHarnesses`、`map`、`sort`、`recs`、`forEach`、`push`、`join`、`icon`、`editRowHtml`


<a id="fn-34"></a>
### `bodyHtml`

- **定义**：`bodyHtml()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:664`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L664)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：body Html（返回 `html``）
- **主要调用**：`filter`、`find`、`renderTargetOptions`、`bindingNewId`、`badge`、`icon`、`coverageHtml`、`localHarnessSection`、`localConfigSection`、`matrixSection`、`callout`


<a id="fn-35"></a>
### `captureFocus`

- **定义**：`captureFocus(root)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:707`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L707)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | out`
- **作用**：capture 聚焦（返回 `null`）
- **主要调用**：`contains`


<a id="fn-36"></a>
### `restoreFocus`

- **定义**：`restoreFocus(root, snap)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:724`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L724)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `动态（JS）` | — | 参数 | 是 | — |
  | `snap` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：restore 聚焦
- **主要调用**：`querySelector`、`focus`、`setSelectionRange`


<a id="fn-37"></a>
### `render`

- **定义**：`render(opts = {})`
- **定义位置**：`platform/web/workbench/js/views/binding.js:738`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L738)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染
- **主要调用**：`captureFocus`、`setHtml`、`bodyHtml`、`restoreFocus`、`updateFooter`、`querySelector`、`scrollIntoView`


<a id="fn-38"></a>
### `updateFooter`

- **定义**：`updateFooter()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:761`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L761)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false`
- **作用**：更新 Footer（返回 `false`）
- **主要调用**：`setActions`、`async`、`reloadTarget`、`saveBinding`


<a id="fn-39"></a>
### `applyRec`

- **定义**：`applyRec()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:793`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L793)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------ 动作
- **主要调用**：`recs`、`forEach`、`toast`、`render`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 动作
```
</details>


<a id="fn-40"></a>
### `fillDemo`

- **定义**：`fillDemo()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:812`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L812)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：fill Demo
- **主要调用**：`forEach`、`toast`、`render`


<a id="fn-41"></a>
### `discoverHarnesses`

- **定义**：`async discoverHarnesses(fetchModels)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:820`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L820)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fetchModels` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：discover Harnesses
- **主要调用**：`toast`、`render`、`post`、`isArray`、`filter`、`harnessByName`、`defaultModelFor`、`defaultHarness`、`syncSelectionDefaults`、`fillProbeFromProvider`


<a id="fn-42"></a>
### `probeModels`

- **定义**：`async probeModels()`
- **定义位置**：`platform/web/workbench/js/views/binding.js:866`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L866)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：probe Models
- **主要调用**：`toast`、`trim`、`render`、`post`


<a id="fn-43"></a>
### `reloadTarget`

- **定义**：`async reloadTarget(value)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:900`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L900)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：reload Target
- **主要调用**：`hasUnsavedChanges`、`confirmDialog`、`render`、`encodeURIComponent`、`get`、`qs`、`bindingNewId`、`adoptConfig`、`resetEditingRole`、`snapshotConfig`、`toast`、`String`


<a id="fn-44"></a>
### `notifyDone`

- **定义**：`notifyDone(bindingId)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:938`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L938)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `bindingId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：notify Done
- **主要调用**：`onDone`、`error`


<a id="fn-45"></a>
### `showBindingApproval`

- **定义**：`showBindingApproval({ approval, command, bindingId })`
- **定义位置**：`platform/web/workbench/js/views/binding.js:948`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L948)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ approval` | `动态（JS）` | — | 参数 | 是 | — |
  | `command` | `动态（JS）` | — | 参数 | 是 | — |
  | `bindingId }` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false`
- **作用**：显示 Binding Approval（返回 `false`）
- **主要调用**：`toast`、`openModal`、`kv`、`callout`、`async`、`post`、`encodeURIComponent`、`actorId`、`refreshBootData`、`notifyDone`、`bindCopy`


<a id="fn-46"></a>
### `saveBinding`

- **定义**：`async saveBinding(api)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:1014`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L1014)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `api` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：保存 Binding
- **主要调用**：`toast`、`String`、`trim`、`push`、`slice`、`join`、`normalizeBindingId`、`get`、`isArray`、`Error`、`concat`、`some`


<a id="fn-47"></a>
### `bindEvents`

- **定义**：`bindEvents(api)`
- **定义位置**：`platform/web/workbench/js/views/binding.js:1100`（[查看源码](../../../../../../../../platform/web/workbench/js/views/binding.js#L1100)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `api` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------ 交互事件
- **主要调用**：`push`、`acts`、`discoverHarnesses`、`applyRec`、`fillDemo`、`probeModels`、`render`、`Number`、`querySelector`、`findIndex`、`toast`、`applyLocalToRow`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 交互事件
```
</details>
