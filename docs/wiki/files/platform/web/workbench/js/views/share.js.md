# `platform/web/workbench/js/views/share.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/share.js) · 行数 1149 · 类 0 · 函数/方法 36

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/share.js`
- **语言/类型**：javascript
- **行数**：1149
- **模块用途**：分享 / 导入 / 迁移：三段式向导（① 导出 → ② 选包 → ③ 体检安装）+ 改绑计划。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
分享 / 导入 / 迁移：三段式向导（① 导出 → ② 选包 → ③ 体检安装）+ 改绑计划。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `alive`

- **定义**：`alive()`
- **定义位置**：`platform/web/workbench/js/views/share.js:61`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L61)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：alive
- **主要调用**：`syncDefaults`、`some`、`find`


<a id="fn-1"></a>
### `syncDefaults`

- **定义**：`syncDefaults()`
- **定义位置**：`platform/web/workbench/js/views/share.js:64`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L64)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 工具
- **主要调用**：`some`、`find`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 工具
```
</details>


<a id="fn-2"></a>
### `syncMig`

- **定义**：`syncMig()`
- **定义位置**：`platform/web/workbench/js/views/share.js:75`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L75)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步 Mig
- **主要调用**：`some`、`find`、`keys`、`indexOf`、`filter`


<a id="fn-3"></a>
### `parseFinding`

- **定义**：`parseFinding(text)`
- **定义位置**：`platform/web/workbench/js/views/share.js:88`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L88)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ level: 'ERROR', code: 'S', message: String(text || '') } | { level: m[1], code: m[2], message: m[3] }`
- **作用**：解析 Finding（返回 `{ level: 'ERROR', code: 'S', message: String(tex`）
- **主要调用**：`exec`、`String`


<a id="fn-4"></a>
### `idLine`

- **定义**：`idLine(t)`
- **定义位置**：`platform/web/workbench/js/views/share.js:94`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L94)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `t` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `(t.harness || '—') + ' / ' + (t.provider || '—') + ' / ' + (t.model || '—')`
- **作用**：id Line（返回 `(t.harness || '—') + ' / ' + (t.provider || '—')`）


<a id="fn-5"></a>
### `load`

- **定义**：`async load()`
- **定义位置**：`platform/web/workbench/js/views/share.js:98`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L98)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：加载
- **主要调用**：`all`、`get`、`alive`、`syncDefaults`、`setState`、`toast`


<a id="fn-6"></a>
### `refresh`

- **定义**：`async refresh()`
- **定义位置**：`platform/web/workbench/js/views/share.js:119`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L119)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：刷新
- **主要调用**：`load`、`alive`、`render`


<a id="fn-7"></a>
### `doExport`

- **定义**：`async doExport()`
- **定义位置**：`platform/web/workbench/js/views/share.js:126`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L126)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 动作
- **主要调用**：`toast`、`render`、`trim`、`post`、`encodeURIComponent`、`alive`、`load`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 动作
```
</details>


<a id="fn-8"></a>
### `pickFile`

- **定义**：`pickFile()`
- **定义位置**：`platform/web/workbench/js/views/share.js:159`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L159)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：挑选 File
- **主要调用**：`querySelector`、`click`


<a id="fn-9"></a>
### `uploadFile`

- **定义**：`async uploadFile(file)`
- **定义位置**：`platform/web/workbench/js/views/share.js:164`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L164)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `file` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：上传 File
- **主要调用**：`test`、`toast`、`render`、`Promise`、`FileReader`、`resolve`、`reject`、`Error`、`readAsDataURL`、`alive`、`String`、`split`


<a id="fn-10"></a>
### `usePackage`

- **定义**：`async usePackage(path, trial)`
- **定义位置**：`platform/web/workbench/js/views/share.js:208`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L208)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `动态（JS）` | — | 参数 | 是 | — |
  | `trial` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：use Package
- **主要调用**：`String`、`trim`、`toast`、`render`、`inspect`


<a id="fn-11"></a>
### `inspect`

- **定义**：`async inspect(trial)`
- **定义位置**：`platform/web/workbench/js/views/share.js:218`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L218)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `trial` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：inspect
- **主要调用**：`String`、`trim`、`toast`、`render`、`post`、`alive`


<a id="fn-12"></a>
### `installPackage`

- **定义**：`async installPackage()`
- **定义位置**：`platform/web/workbench/js/views/share.js:256`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L256)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：install Package
- **主要调用**：`confirmDialog`、`alive`、`render`、`post`、`toast`、`load`、`openInstalledModal`


<a id="fn-13"></a>
### `applyRecommendedBinding`

- **定义**：`async applyRecommendedBinding()`
- **定义位置**：`platform/web/workbench/js/views/share.js:292`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L292)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：apply Recommended Binding
- **主要调用**：`toast`、`join`、`confirmDialog`、`alive`、`post`、`encodeURIComponent`、`showProposal`、`load`


<a id="fn-14"></a>
### `planSwitch`

- **定义**：`async planSwitch()`
- **定义位置**：`platform/web/workbench/js/views/share.js:318`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L318)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：plan Switch
- **主要调用**：`toast`、`render`、`post`、`trim`、`alive`


<a id="fn-15"></a>
### `applySwitch`

- **定义**：`async applySwitch()`
- **定义位置**：`platform/web/workbench/js/views/share.js:355`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L355)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：apply Switch
- **主要调用**：`confirmDialog`、`idLine`、`alive`、`render`、`post`、`encodeURIComponent`、`showProposal`、`load`、`toast`


<a id="fn-16"></a>
### `openInstalledModal`

- **定义**：`openInstalledModal(out)`
- **定义位置**：`platform/web/workbench/js/views/share.js:391`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L391)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `out` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Installed Modal
- **主要调用**：`openModal`、`callout`、`kv`、`String`、`navigate`、`encodeURIComponent`、`bindCopy`


<a id="fn-17"></a>
### `showProposal`

- **定义**：`showProposal(out, title, bindingId)`
- **定义位置**：`platform/web/workbench/js/views/share.js:416`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L416)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `out` | `动态（JS）` | — | 参数 | 是 | — |
  | `title` | `动态（JS）` | — | 参数 | 是 | — |
  | `bindingId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：显示 Proposal
- **主要调用**：`openModal`、`callout`、`kv`、`badge`、`copyable`、`stateBadge`、`navigate`、`bindCopy`


<a id="fn-18"></a>
### `render`

- **定义**：`render()`
- **定义位置**：`platform/web/workbench/js/views/share.js:448`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L448)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 渲染
- **主要调用**：`String`、`loadingBox`、`errorBox`、`syncDefaults`、`syncMig`、`callout`、`map`、`stepButton`、`exportBanner`、`stepExport`、`stepPackage`、`stepInspect`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 渲染
```
</details>


<a id="fn-19"></a>
### `stepButton`

- **定义**：`stepButton(s)`
- **定义位置**：`platform/web/workbench/js/views/share.js:474`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L474)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `s` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：step Button（返回 `html``）
- **主要调用**：`icon`


<a id="fn-20"></a>
### `exportBanner`

- **定义**：`exportBanner()`
- **定义位置**：`platform/web/workbench/js/views/share.js:491`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L491)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | callout({`
- **作用**：export Banner（返回 `''`）
- **主要调用**：`callout`、`shortId`、`icon`


<a id="fn-21"></a>
### `stepExport`

- **定义**：`stepExport()`
- **定义位置**：`platform/web/workbench/js/views/share.js:505`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L505)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：step Export（返回 `html``）
- **主要调用**：`sectionHead`、`map`、`workflowCard`、`icon`、`emptyState`、`exportResultHtml`、`exportRow`


<a id="fn-22"></a>
### `workflowCard`

- **定义**：`workflowCard(w)`
- **定义位置**：`platform/web/workbench/js/views/share.js:553`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L553)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `w` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：workflow Card（返回 `html``）
- **主要调用**：`icon`


<a id="fn-23"></a>
### `exportResultHtml`

- **定义**：`exportResultHtml(ex)`
- **定义位置**：`platform/web/workbench/js/views/share.js:566`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L566)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ex` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：export Result Html（返回 `html``）
- **主要调用**：`icon`、`badge`、`kv`、`copyable`、`shortId`、`String`


<a id="fn-24"></a>
### `exportRow`

- **定义**：`exportRow(e)`
- **定义位置**：`platform/web/workbench/js/views/share.js:592`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L592)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `e` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：export Row（返回 `html``）
- **主要调用**：`fmtTime`、`fmtRelative`、`fmtBytes`、`icon`


<a id="fn-25"></a>
### `stepPackage`

- **定义**：`stepPackage()`
- **定义位置**：`platform/web/workbench/js/views/share.js:606`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L606)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：step Package（返回 `html``）
- **主要调用**：`sectionHead`、`icon`、`loadingBox`、`callout`、`map`、`fmtRelative`、`emptyState`


<a id="fn-26"></a>
### `stepInspect`

- **定义**：`stepInspect()`
- **定义位置**：`platform/web/workbench/js/views/share.js:651`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L651)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：step Inspect（返回 `html``）
- **主要调用**：`copyable`、`shortId`、`map`、`icon`、`loadingBox`、`errorBox`、`emptyState`、`reportHtml`、`installedHtml`


<a id="fn-27"></a>
### `validationBlock`

- **定义**：`validationBlock(validation)`
- **定义位置**：`platform/web/workbench/js/views/share.js:685`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L685)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `validation` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html` | checkRow(code, title, items, failed)`
- **作用**：validation Block（返回 `html``）
- **主要调用**：`sectionHead`、`callout`、`map`、`Map`、`has`、`set`、`get`、`push`、`filter`、`checkRow`、`keys`、`some`


<a id="fn-28"></a>
### `checkRow`

- **定义**：`checkRow(code, title, items, failed)`
- **定义位置**：`platform/web/workbench/js/views/share.js:725`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L725)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `code` | `动态（JS）` | — | 参数 | 是 | — |
  | `title` | `动态（JS）` | — | 参数 | 是 | — |
  | `items` | `动态（JS）` | — | 参数 | 是 | — |
  | `failed` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：check Row（返回 `html``）
- **主要调用**：`filter`、`icon`、`stateBadge`、`map`


<a id="fn-29"></a>
### `rolesBlock`

- **定义**：`rolesBlock(roles)`
- **定义位置**：`platform/web/workbench/js/views/share.js:741`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L741)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `roles` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：roles Block（返回 `html``）
- **主要调用**：`sectionHead`、`callout`、`map`、`stateBadge`


<a id="fn-30"></a>
### `providersBlock`

- **定义**：`providersBlock(list)`
- **定义位置**：`platform/web/workbench/js/views/share.js:771`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L771)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `list` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：providers Block（返回 `html``）
- **主要调用**：`sectionHead`、`map`、`stateBadge`、`join`、`callout`


<a id="fn-31"></a>
### `bindingDiffBlock`

- **定义**：`bindingDiffBlock(bd, res)`
- **定义位置**：`platform/web/workbench/js/views/share.js:793`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L793)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `bd` | `动态（JS）` | — | 参数 | 是 | — |
  | `res` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：binding Diff Block（返回 `html``）
- **主要调用**：`sectionHead`、`callout`、`join`、`diffHtml`、`icon`


<a id="fn-32"></a>
### `trialBlock`

- **定义**：`trialBlock(trial)`
- **定义位置**：`platform/web/workbench/js/views/share.js:815`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L815)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `trial` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | html``
- **作用**：trial Block（返回 `''`）
- **主要调用**：`sectionHead`、`callout`、`badge`


<a id="fn-33"></a>
### `reportHtml`

- **定义**：`reportHtml(res)`
- **定义位置**：`platform/web/workbench/js/views/share.js:842`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L842)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `res` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：report Html（返回 `html``）
- **主要调用**：`filter`、`stateBadge`、`badge`、`validationBlock`、`rolesBlock`、`providersBlock`、`bindingDiffBlock`、`trialBlock`、`callout`、`map`、`icon`


<a id="fn-34"></a>
### `installedHtml`

- **定义**：`installedHtml(out)`
- **定义位置**：`platform/web/workbench/js/views/share.js:891`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L891)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `out` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `callout({`
- **作用**：installed Html（返回 `callout({`）
- **主要调用**：`callout`、`icon`


<a id="fn-35"></a>
### `migrationHtml`

- **定义**：`migrationHtml()`
- **定义位置**：`platform/web/workbench/js/views/share.js:902`（[查看源码](../../../../../../../../platform/web/workbench/js/views/share.js#L902)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：migration Html（返回 `html``）
- **主要调用**：`find`、`keys`、`filter`、`sectionHead`、`map`、`icon`、`errorBox`、`idLine`、`stateBadge`、`callout`、`join`、`diffHtml`
