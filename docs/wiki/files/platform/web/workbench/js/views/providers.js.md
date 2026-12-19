# `platform/web/workbench/js/views/providers.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/providers.js) · 行数 805 · 类 0 · 函数/方法 28

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/providers.js`
- **语言/类型**：javascript
- **行数**：805
- **模块用途**：Provider 与四道闸：按 harness 分组展示档案、四道闸状态、模型探测、本机发现与用量归属。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Provider 与四道闸：按 harness 分组展示档案、四道闸状态、模型探测、本机发现与用量归属。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `alive`

- **定义**：`alive()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:43`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L43)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `list.find((h) => h.name === name) || { name, installed: false, simulated: false, path: '' }`
- **作用**：alive（返回 `list.find((h) => h.name === name) || { name, ins`）
- **主要调用**：`harnessInfo`、`find`


<a id="fn-1"></a>
### `harnessInfo`

- **定义**：`harnessInfo(name)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:46`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L46)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `list.find((h) => h.name === name) || { name, installed: false, simulated: false, path: '' }`
- **作用**：---------------------------------------------------------------- 工具
- **主要调用**：`find`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 工具
```
</details>


<a id="fn-2"></a>
### `harnessOptions`

- **定义**：`harnessOptions()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:51`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L51)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[...seen.values()]`
- **作用**：harness Options（返回 `[...seen.values()]`）
- **主要调用**：`Map`、`has`、`set`、`harnessInfo`、`values`


<a id="fn-3"></a>
### `applyHarnessProfileDefaults`

- **定义**：`applyHarnessProfileDefaults(harness)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:65`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L65)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：apply Harness Profile Defaults
- **主要调用**：`find`


<a id="fn-4"></a>
### `syncDetectDefaults`

- **定义**：`syncDetectDefaults()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:73`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L73)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步 Detect Defaults
- **主要调用**：`harnessOptions`、`some`、`applyHarnessProfileDefaults`


<a id="fn-5"></a>
### `idLine`

- **定义**：`idLine(t)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:82`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L82)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `t` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `(t.harness || '—') + ' / ' + (t.provider || '—') + ' / ' + (t.model || '—')`
- **作用**：id Line（返回 `(t.harness || '—') + ' / ' + (t.provider || '—')`）


<a id="fn-6"></a>
### `load`

- **定义**：`async load()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:86`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L86)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：加载
- **主要调用**：`all`、`get`、`alive`、`syncDetectDefaults`、`toast`


<a id="fn-7"></a>
### `refresh`

- **定义**：`async refresh()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:110`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L110)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：刷新
- **主要调用**：`load`、`alive`、`render`


<a id="fn-8"></a>
### `focusDetect`

- **定义**：`focusDetect()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:116`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：聚焦 Detect
- **主要调用**：`querySelector`、`scrollIntoView`、`focus`


<a id="fn-9"></a>
### `runDetect`

- **定义**：`async runDetect()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:124`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L124)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 动作
- **主要调用**：`toast`、`trim`、`focusDetect`、`querySelector`、`render`、`post`、`alive`、`refresh`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 动作
```
</details>


<a id="fn-10"></a>
### `runDiscover`

- **定义**：`async runDiscover()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:166`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L166)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：运行 Discover
- **主要调用**：`render`、`post`、`alive`、`isArray`、`map`、`toast`


<a id="fn-11"></a>
### `openSwitchModal`

- **定义**：`openSwitchModal(harness, providerId)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:198`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L198)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | `动态（JS）` | — | 参数 | 是 | — |
  | `providerId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `sw ? sw.roles : [] | '' | html` | proposalHtml() | [`
- **作用**：---------------------------------------------------------------- 切换 Provider 弹窗
- **主要调用**：`find`、`keys`、`filter`、`push`、`roleOptions`、`planHtml`、`idLine`、`icon`、`stateBadge`、`callout`、`map`、`join`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 切换 Provider 弹窗
```
</details>


<a id="fn-12"></a>
### `roleOptions`

- **定义**：`roleOptions()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:216`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L216)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `sw ? sw.roles : []`
- **作用**：role Options（返回 `sw ? sw.roles : []`）
- **主要调用**：`find`


<a id="fn-13"></a>
### `planHtml`

- **定义**：`planHtml()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:221`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L221)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | html``
- **作用**：plan Html（返回 `''`）
- **主要调用**：`idLine`、`icon`、`stateBadge`、`callout`、`map`、`join`、`diffHtml`


<a id="fn-14"></a>
### `proposalHtml`

- **定义**：`proposalHtml()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:242`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L242)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：proposal Html（返回 `html``）
- **主要调用**：`callout`、`kv`、`badge`、`copyable`、`stateBadge`


<a id="fn-15"></a>
### `bodyHtml`

- **定义**：`bodyHtml()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:262`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L262)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `proposalHtml() | html``
- **作用**：body Html（返回 `proposalHtml()`）
- **主要调用**：`proposalHtml`、`roleOptions`、`callout`、`icon`、`stateBadge`、`map`、`errorBox`、`loadingBox`、`planHtml`


<a id="fn-16"></a>
### `actionsFor`

- **定义**：`actionsFor()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:296`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L296)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[ | false`
- **作用**：actions For（返回 `[`）
- **主要调用**：`navigate`、`async`、`doApply`、`doPlan`


<a id="fn-17"></a>
### `doPlan`

- **定义**：`async doPlan(api)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:316`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L316)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `api` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：do Plan
- **主要调用**：`toast`、`setBody`、`bodyHtml`、`setBusy`、`post`、`trim`、`setActions`、`actionsFor`


<a id="fn-18"></a>
### `doApply`

- **定义**：`async doApply(api)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:346`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L346)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `api` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：do Apply
- **主要调用**：`setBusy`、`post`、`encodeURIComponent`、`setBody`、`bodyHtml`、`setActions`、`actionsFor`、`toast`


<a id="fn-19"></a>
### `render`

- **定义**：`render()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:402`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L402)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：---------------------------------------------------------------- 渲染
- **主要调用**：`String`、`loadingBox`、`errorBox`、`filter`、`harnessInfo`、`Map`、`get`、`set`、`push`、`callout`、`statTile`、`icon`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 渲染
```
</details>


<a id="fn-20"></a>
### `groupHtml`

- **定义**：`groupHtml(g)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:468`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L468)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `g` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：group Html（返回 `html``）
- **主要调用**：`icon`、`badge`、`stateBadge`、`map`、`providerCard`


<a id="fn-21"></a>
### `providerCard`

- **定义**：`providerCard(p)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:483`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L483)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `p` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：provider Card（返回 `html``）
- **主要调用**：`filter`、`indexOf`、`isArray`、`stateBadge`、`map`、`icon`、`meter`、`kv`、`copyable`、`slice`、`fmtRelative`


<a id="fn-22"></a>
### `detectCard`

- **定义**：`detectCard()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:535`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L535)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：detect Card（返回 `html``）
- **主要调用**：`harnessOptions`、`icon`、`map`、`errorBox`、`attemptsHtml`、`detectResultHtml`


<a id="fn-23"></a>
### `attemptsHtml`

- **定义**：`attemptsHtml(err)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:586`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L586)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `err` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | html``
- **作用**：attempts Html（返回 `''`）
- **主要调用**：`isArray`、`map`


<a id="fn-24"></a>
### `detectResultHtml`

- **定义**：`detectResultHtml(res)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:596`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L596)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `res` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：detect Result Html（返回 `html``）
- **主要调用**：`filter`、`callout`、`slice`、`map`、`icon`


<a id="fn-25"></a>
### `discoverCard`

- **定义**：`discoverCard()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:621`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L621)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：discover Card（返回 `html``）
- **主要调用**：`icon`、`errorBox`、`loadingBox`、`discoverResultHtml`


<a id="fn-26"></a>
### `discoverResultHtml`

- **定义**：`discoverResultHtml(res)`
- **定义位置**：`platform/web/workbench/js/views/providers.js:644`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L644)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `res` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：discover Result Html（返回 `html``）
- **主要调用**：`statTile`、`map`、`badge`、`stateBadge`、`slice`、`emptyState`、`fmtRelative`


<a id="fn-27"></a>
### `usageSection`

- **定义**：`usageSection()`
- **定义位置**：`platform/web/workbench/js/views/providers.js:677`（[查看源码](../../../../../../../../platform/web/workbench/js/views/providers.js#L677)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：usage Section（返回 `html``）
- **主要调用**：`sectionHead`、`errorBox`、`map`、`fmtNumber`、`badge`、`emptyState`、`icon`
