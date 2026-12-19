# `platform/web/workbench/js/views/runs.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/runs.js) · 行数 1816 · 类 0 · 函数/方法 73

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/runs.js`
- **语言/类型**：javascript
- **行数**：1816
- **模块用途**：运行控制台：顶部运行概览 + 左侧运行列表 · 中间实时事件流 · 右侧检视器（阶段 / 产物 / 命令 / 指导）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
运行控制台：顶部运行概览 + 左侧运行列表 · 中间实时事件流 · 右侧检视器（阶段 / 产物 / 命令 / 指导）。
事件流是事实源：首次进页面拉一次 /api/runs/{id}，之后靠 live:batch 增量追加、按需刷新检视器。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `zhEnd`

- **定义**：`zhEnd(reason)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:70`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L70)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `reason` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | END_REASON_LABELS[key] || stateLabel(reason) || String(reason)`
- **作用**：zh End（返回 `''`）
- **主要调用**：`String`、`toLowerCase`、`stateLabel`


<a id="fn-1"></a>
### `zh`

- **定义**：`zh(value)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:76`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L76)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'—' | EXTRA_LABELS[key] | stateLabel(value)`
- **作用**：zh（返回 `'—'`）
- **主要调用**：`String`、`toLowerCase`、`stateLabel`


<a id="fn-2"></a>
### `zhBadge`

- **定义**：`zhBadge(value, opts)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:83`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L83)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `badge(EXTRA_LABELS[key], tone(key)) | stateBadge(value, opts)`
- **作用**：zh 生成徽章（返回 `badge(EXTRA_LABELS[key], tone(key))`）
- **主要调用**：`String`、`toLowerCase`、`badge`、`tone`、`stateBadge`


<a id="fn-3"></a>
### `actorText`

- **定义**：`actorText(actor)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:91`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L91)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `actor` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'平台' | actor.id ? label + ' · ' + actor.id : label`
- **作用**：actor Text（返回 `'平台'`）
- **主要调用**：`String`


<a id="fn-4"></a>
### `actorShort`

- **定义**：`actorShort(actor)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:98`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L98)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `actor` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | actor.id ? label + ':' + actor.id : label`
- **作用**：actor Short（返回 `''`）
- **主要调用**：`String`


<a id="fn-5"></a>
### `kindOf`

- **定义**：`kindOf(type, cats)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:137`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L137)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `type` | `动态（JS）` | — | 参数 | 是 | — |
  | `cats` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'chat' | cats.includes('err') ? 'err' : 'perm' | cats.includes('err') ? 'err' : 'cmd' | t === 'mustfix.gate.blocked' ? 'err' : 'ok' | 'err'`
- **作用**：kind Of（返回 `'chat'`）
- **主要调用**：`String`、`includes`、`test`


<a id="fn-6"></a>
### `eventCats`

- **定义**：`eventCats(type)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:155`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L155)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `type` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `cats`
- **作用**：事件所属筛选类别（可多选）。
- **主要调用**：`String`、`test`、`push`

<details><summary>docstring / 说明原文</summary>

```text
事件所属筛选类别（可多选）。
```
</details>


<a id="fn-7"></a>
### `listNames`

- **定义**：`listNames(list, key)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:168`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L168)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `list` | `动态（JS）` | — | 参数 | 是 | — |
  | `key` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | list.map((x) => { | String(x) | name + ' · ' + fmtBytes(x.bytes) | name`
- **作用**：list Names（返回 `''`）
- **主要调用**：`isArray`、`map`、`String`、`fmtBytes`、`filter`、`join`


<a id="fn-8"></a>
### `eventText`

- **定义**：`eventText(ev)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:180`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L180)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `zh(p.from) + ' → ' + zh(p.to) + (p.reason ? ' · ' + p.reason : '') | zh(p.from) + ' → ' + zh(p.to) + (p.end_reason ? ' · ' + zhEnd(p.end_reason) : '') | (p.node_id || '阶段') + (p.role ? '（' + p.role + '）' : '') + ' → ' + who | '阶段结果已写入 · ' + zh(p.status) + (ids ? ' · 产物 ' + ids + ' 个' : '') | '提示词已渲染（' + len + ' 字）' + guide + notes`
- **作用**：事件 Text（返回 `zh(p.from) + ' → ' + zh(p.to) + (p.reason ? ' · `）
- **主要调用**：`zh`、`zhEnd`、`filter`、`join`、`Number`、`isArray`、`listNames`、`shortId`、`actorText`、`split`


<a id="fn-9"></a>
### `eventInfo`

- **定义**：`eventInfo(ev)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:326`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L326)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ kind: kindOf(type, cats), cats, ico, label, text }`
- **作用**：给一条事件生成中文视图信息：{ kind, cats, ico, label, text }。
- **主要调用**：`String`、`eventCats`、`includes`、`test`、`eventText`、`kindOf`

<details><summary>docstring / 说明原文</summary>

```text
给一条事件生成中文视图信息：{ kind, cats, ico, label, text }。
```
</details>


<a id="fn-10"></a>
### `eventRow`

- **定义**：`eventRow(ev)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:340`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L340)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：事件 Row
- **主要调用**：`eventInfo`、`actorShort`、`icon`、`actorText`、`fmtClock`


<a id="fn-11"></a>
### `toggleEventRow`

- **定义**：`toggleEventRow(el, lookup)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:360`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L360)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `lookup` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：点击事件行展开 / 收起 payload（首次展开时才生成 JSON）。
- **主要调用**：`querySelector`、`contains`、`Number`、`lookup`、`get`、`String`、`pretty`、`add`、`setAttribute`、`remove`

<details><summary>docstring / 说明原文</summary>

```text
点击事件行展开 / 收起 payload（首次展开时才生成 JSON）。
```
</details>


<a id="fn-12"></a>
### `bindEventToggles`

- **定义**：`bindEventToggles(root, lookup)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:385`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L385)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `动态（JS）` | — | 参数 | 是 | — |
  | `lookup` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => {`
- **作用**：给一个独立容器（如抽屉）绑定事件行展开与键盘操作；lookup 可以是函数或 Map(seq → ev)。
- **主要调用**：`acts`、`toggleEventRow`、`listen`、`preventDefault`、`offAct`、`offKey`

<details><summary>docstring / 说明原文</summary>

```text
给一个独立容器（如抽屉）绑定事件行展开与键盘操作；lookup 可以是函数或 Map(seq → ev)。
```
</details>


<a id="fn-13"></a>
### `runItem`

- **定义**：`runItem(r, opts = {})`
- **定义位置**：`platform/web/workbench/js/views/runs.js:399`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L399)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `r` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：运行 Item
- **主要调用**：`zhBadge`、`shortId`、`icon`、`fmtRelative`、`fmtClock`


<a id="fn-14"></a>
### `basename`

- **定义**：`basename(path)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:413`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L413)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `parts.length ? parts[parts.length - 1] : ''`
- **作用**：basename（返回 `parts.length ? parts[parts.length - 1] : ''`）
- **主要调用**：`String`、`split`、`filter`


<a id="fn-15"></a>
### `elapsedText`

- **定义**：`elapsedText(run, isActive)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:418`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L418)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `run` | `动态（JS）` | — | 参数 | 是 | — |
  | `isActive` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `(isActive ? '已运行 ' : '耗时 ') + (ms > 0 ? fmtDuration(ms) : '—')`
- **作用**：elapsed Text（返回 `(isActive ? '已运行 ' : '耗时 ') + (ms > 0 ? fmtDurat`）
- **主要调用**：`Date`、`getTime`、`now`、`max`、`fmtDuration`


<a id="fn-16"></a>
### `overviewBar`

- **定义**：`overviewBar({ run, wfName, items, agents })`
- **定义位置**：`platform/web/workbench/js/views/runs.js:425`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L425)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ run` | `动态（JS）` | — | 参数 | 是 | — |
  | `wfName` | `动态（JS）` | — | 参数 | 是 | — |
  | `items` | `动态（JS）` | — | 参数 | 是 | — |
  | `agents }` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<header class="run-head">`
- **作用**：overview Bar（返回 `html`<header class="run-head">`）
- **主要调用**：`map`、`filter`、`includes`、`has`、`round`、`basename`、`icon`、`zhBadge`、`copyable`、`fmtTime`、`elapsedText`、`progress`


<a id="fn-17"></a>
### `artifactRow`

- **定义**：`artifactRow(a, opts = {})`
- **定义位置**：`platform/web/workbench/js/views/runs.js:469`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L469)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `a` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<div class="run-art">`
- **作用**：artifact Row（返回 `html`<div class="run-art">`）
- **主要调用**：`icon`、`fmtBytes`、`shortId`、`Number`


<a id="fn-18"></a>
### `stageCard`

- **定义**：`stageCard(item)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:481`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L481)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<article class="card run-stage">`
- **作用**：stage Card（返回 `html`<article class="card run-stage">`）
- **主要调用**：`zhBadge`、`copyable`、`shortId`、`badge`、`zh`、`tone`、`icon`、`map`、`zhEnd`、`fmtClock`、`artifactRow`


<a id="fn-19"></a>
### `isPendingCommand`

- **定义**：`isPendingCommand(cmd)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:523`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L523)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cmd` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `state === 'proposed' || state === 'pending' || state === 'approved' || state === 'executing'`
- **作用**：is Pending Command（返回 `state === 'proposed' || state === 'pending' || s`）
- **主要调用**：`String`、`toLowerCase`


<a id="fn-20"></a>
### `commandCard`

- **定义**：`commandCard(cmd)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:528`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L528)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cmd` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | html`<article class="card run-cmd${isPendingCommand(cmd) ? ' is-pending' : ''}">`
- **作用**：command Card（返回 `''`）
- **主要调用**：`String`、`toLowerCase`、`isPendingCommand`、`icon`、`zhBadge`、`badge`、`fmtRelative`、`shortId`、`pretty`


<a id="fn-21"></a>
### `collectArtifacts`

- **定义**：`collectArtifacts(d)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:555`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L555)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `d` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[] | out`
- **作用**：收集 Artifacts（返回 `[]`）
- **主要调用**：`Set`、`of`、`has`、`add`、`push`


<a id="fn-22"></a>
### `inspectorStages`

- **定义**：`inspectorStages(d)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:579`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L579)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `d` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`${items.map(stageCard)}``
- **作用**：inspector Stages（返回 `html`${items.map(stageCard)}``）
- **主要调用**：`emptyState`、`map`


<a id="fn-23"></a>
### `inspectorArtifacts`

- **定义**：`inspectorArtifacts(d)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:587`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L587)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `d` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：inspector Artifacts
- **主要调用**：`collectArtifacts`、`emptyState`、`icon`、`map`、`artifactRow`


<a id="fn-24"></a>
### `inspectorCommands`

- **定义**：`inspectorCommands(d)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:595`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L595)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `d` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：inspector Commands
- **主要调用**：`slice`、`reverse`、`some`、`icon`、`map`、`emptyState`


<a id="fn-25"></a>
### `artifactDrawerBody`

- **定义**：`artifactDrawerBody(st)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:601`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L601)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `st` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<div class="run-art-drawer">`
- **作用**：artifact Drawer Body（返回 `html`<div class="run-art-drawer">`）
- **主要调用**：`kv`、`copyable`、`fmtBytes`、`fmtNumber`、`icon`


<a id="fn-26"></a>
### `openArtifactDrawer`

- **定义**：`openArtifactDrawer(artifactId, hint = {})`
- **定义位置**：`platform/web/workbench/js/views/runs.js:621`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L621)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `artifactId` | `动态（JS）` | — | 参数 | 是 | — |
  | `hint` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false`
- **作用**：产物预览抽屉：文本类分段加载（GET /api/artifacts/{id}/content?start=&length=）。
- **主要调用**：`Number`、`openDrawer`、`loadingBox`、`toast`、`copyText`、`then`、`fmtNumber`、`offCopy`、`bindCopy`、`bindBodyEvents`、`querySelector`、`on`

<details><summary>docstring / 说明原文</summary>

```text
产物预览抽屉：文本类分段加载（GET /api/artifacts/{id}/content?start=&length=）。
```
</details>


<a id="fn-27"></a>
### `bindBodyEvents`

- **定义**：`bindBodyEvents()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:661`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L661)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：绑定 Body Events
- **主要调用**：`querySelector`、`on`、`loadChunk`


<a id="fn-28"></a>
### `paint`

- **定义**：`paint()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:668`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L668)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：paint
- **主要调用**：`setBody`、`errorBox`、`bindBodyEvents`、`loadingBox`、`setTitle`、`artifactDrawerBody`


<a id="fn-29"></a>
### `loadChunk`

- **定义**：`async loadChunk(reset)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:683`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L683)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `reset` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：加载 Chunk
- **主要调用**：`paint`、`querySelector`、`setAttribute`、`get`、`encodeURIComponent`、`qs`、`Number`、`contains`


<a id="fn-30"></a>
### `showProposalResult`

- **定义**：`showProposalResult(res, what)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:723`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L723)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `res` | `动态（JS）` | — | 参数 | 是 | — |
  | `what` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：显示 Proposal Result
- **主要调用**：`toast`、`openModal`、`callout`、`kv`、`zhBadge`、`navigate`


<a id="fn-31"></a>
### `$`

- **定义**：`$(sel)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:769`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L769)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `sel` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：DOM 单元素查询（querySelector）
- **主要调用**：`String`、`Map`


<a id="fn-32"></a>
### `startNewRun`

- **定义**：`startNewRun()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:794`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L794)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------- 工具函数 ----------
- **主要调用**：`setIntent`、`navigate`

<details><summary>docstring / 说明原文</summary>

```text
---------- 工具函数 ----------
```
</details>


<a id="fn-33"></a>
### `filteredRuns`

- **定义**：`filteredRuns()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:801`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L801)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `model.runs.filter((r) => { | false | true | tokens.every((t) => hay.includes(t))`
- **作用**：filtered Runs（返回 `model.runs.filter((r) => {`）
- **主要调用**：`find`、`String`、`trim`、`toLowerCase`、`split`、`filter`、`match`、`zh`、`join`、`every`、`includes`


<a id="fn-34"></a>
### `syncCursorClass`

- **定义**：`syncCursorClass(scroll)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:812`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L812)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `scroll` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步 Cursor Class
- **主要调用**：`querySelectorAll`、`toggle`、`scrollIntoView`


<a id="fn-35"></a>
### `moveCursor`

- **定义**：`moveCursor(delta)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:824`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L824)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `delta` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：move Cursor
- **主要调用**：`filteredRuns`、`findIndex`、`syncCursorClass`


<a id="fn-36"></a>
### `updateSide`

- **定义**：`updateSide()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:833`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L833)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Side
- **主要调用**：`querySelector`、`String`、`querySelectorAll`、`find`、`filter`、`toggle`、`setAttribute`、`filteredRuns`、`setHtml`、`emptyState`、`icon`、`some`


<a id="fn-37"></a>
### `mergeEvent`

- **定义**：`mergeEvent(ev)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:863`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L863)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：merge 事件（返回 `false`）
- **主要调用**：`has`、`set`、`push`


<a id="fn-38"></a>
### `hayOf`

- **定义**：`hayOf(ev)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:870`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L870)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `hay`
- **作用**：hay Of（返回 `hay`）
- **主要调用**：`get`、`eventInfo`、`stringify`、`slice`、`actorShort`、`join`、`toLowerCase`、`set`


<a id="fn-39"></a>
### `streamFiltersActive`

- **定义**：`streamFiltersActive()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:887`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L887)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `!!(f.cat !== 'all' || f.stage || f.agent || String(f.q || '').trim())`
- **作用**：stream Filters Active（返回 `!!(f.cat !== 'all' || f.stage || f.agent || Stri`）
- **主要调用**：`String`、`trim`


<a id="fn-40"></a>
### `streamMatches`

- **定义**：`streamMatches(ev, f)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:892`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L892)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |
  | `f` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：stream Matches（返回 `false`）
- **主要调用**：`eventCats`、`includes`、`get`、`hayOf`


<a id="fn-41"></a>
### `computeVisible`

- **定义**：`computeVisible()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:908`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L908)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `out`
- **作用**：compute Visible（返回 `out`）
- **主要调用**：`streamMatches`、`push`


<a id="fn-42"></a>
### `groupEvents`

- **定义**：`groupEvents(list)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:915`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L915)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `list` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `groups`
- **作用**：group Events（返回 `groups`）
- **主要调用**：`Map`、`get`、`set`、`push`


<a id="fn-43"></a>
### `groupHead`

- **定义**：`groupHead(g, count)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:931`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L931)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `g` | `动态（JS）` | — | 参数 | 是 | — |
  | `count` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：group Head
- **主要调用**：`icon`、`get`、`badge`、`zhBadge`、`shortId`


<a id="fn-44"></a>
### `groupHtml`

- **定义**：`groupHtml(g)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:947`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L947)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `g` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：group Html
- **主要调用**：`groupHead`、`map`


<a id="fn-45"></a>
### `scrollToBottomNow`

- **定义**：`scrollToBottomNow()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:951`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L951)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：滚动 To Bottom Now


<a id="fn-46"></a>
### `updateFollowButton`

- **定义**：`updateFollowButton()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:956`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L956)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Follow Button
- **主要调用**：`querySelector`


<a id="fn-47"></a>
### `updateStreamCount`

- **定义**：`updateStreamCount(visible, shown)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:965`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L965)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `visible` | `动态（JS）` | — | 参数 | 是 | — |
  | `shown` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Stream Count
- **主要调用**：`streamFiltersActive`


<a id="fn-48"></a>
### `renderStreamAll`

- **定义**：`renderStreamAll(opts)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:976`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L976)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `opts` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Stream All
- **主要调用**：`computeVisible`、`max`、`slice`、`updateStreamCount`、`setHtml`、`emptyState`、`updateFollowButton`、`icon`、`groupEvents`、`min`、`map`、`scrollToBottomNow`


<a id="fn-49"></a>
### `appendEventLive`

- **定义**：`appendEventLive(ev)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1006`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1006)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：事件流增量追加：SSE 新事件只插一行，不整栏重绘。
- **主要调用**：`streamMatches`、`updateStreamCount`、`querySelector`、`remove`、`groupEvents`、`querySelectorAll`、`node`、`groupHtml`、`appendChild`、`eventRow`、`add`、`max`

<details><summary>docstring / 说明原文</summary>

```text
事件流增量追加：SSE 新事件只插一行，不整栏重绘。
```
</details>


<a id="fn-50"></a>
### `onStreamScroll`

- **定义**：`onStreamScroll()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1070`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1070)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Stream 滚动
- **主要调用**：`updateFollowButton`


<a id="fn-51"></a>
### `toggleFollow`

- **定义**：`toggleFollow(force)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1083`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1083)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `force` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：切换 Follow
- **主要调用**：`scrollToBottomNow`、`updateFollowButton`


<a id="fn-52"></a>
### `loadEarlier`

- **定义**：`loadEarlier()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1090`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1090)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：加载 Earlier
- **主要调用**：`renderStreamAll`、`updateFollowButton`


<a id="fn-53"></a>
### `syncStreamControls`

- **定义**：`syncStreamControls()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1104`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1104)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步 Stream Controls


<a id="fn-54"></a>
### `setStreamFilter`

- **定义**：`setStreamFilter(patch)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1116`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `patch` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：set Stream Filter
- **主要调用**：`assign`、`String`、`trim`、`toLowerCase`、`split`、`filter`、`syncStreamControls`、`renderStreamAll`、`scrollToBottomNow`


<a id="fn-55"></a>
### `rebuildStreamOptions`

- **定义**：`rebuildStreamOptions()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1127`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1127)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ attempt_id: a.attempt_id || '', agent_id: a.agent_id || '', label }`
- **作用**：rebuild Stream Options（返回 `{ attempt_id: a.attempt_id || '', agent_id: a.ag`）
- **主要调用**：`map`、`filter`、`some`、`join`、`String`、`shortId`、`get`、`Map`、`has`


<a id="fn-56"></a>
### `syncGuideFromDom`

- **定义**：`syncGuideFromDom()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1159`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1159)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步 Guide From Dom


<a id="fn-57"></a>
### `renderHeader`

- **定义**：`renderHeader()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1168`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1168)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Header
- **主要调用**：`setHtml`、`badge`、`icon`、`overviewBar`


<a id="fn-58"></a>
### `inspectorGuidance`

- **定义**：`inspectorGuidance(d)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1185`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1185)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `d` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<div class="run-guide">`
- **作用**：inspector Guidance（返回 `html`<div class="run-guide">`）
- **主要调用**：`callout`、`map`、`zh`、`shortId`、`icon`


<a id="fn-59"></a>
### `updateGuideOptions`

- **定义**：`updateGuideOptions()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1218`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1218)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Guide Options
- **主要调用**：`renderInspector`、`String`、`map`、`zh`、`shortId`


<a id="fn-60"></a>
### `renderInspector`

- **定义**：`renderInspector()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1230`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1230)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Inspector
- **主要调用**：`collectArtifacts`、`setHtml`、`tabs`、`errorBox`、`loadingBox`、`inspectorStages`、`inspectorArtifacts`、`inspectorCommands`、`inspectorGuidance`


<a id="fn-61"></a>
### `openGuidanceTab`

- **定义**：`openGuidanceTab()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1262`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1262)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Guidance Tab
- **主要调用**：`syncGuideFromDom`、`renderInspector`、`focus`


<a id="fn-62"></a>
### `applyDetail`

- **定义**：`applyDetail(detail)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1270`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1270)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `detail` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：apply Detail
- **主要调用**：`mergeEvent`、`sort`、`Map`、`set`、`has`、`findIndex`、`find`、`renderHeader`、`rebuildStreamOptions`、`updateSide`、`renderInspectorTabsOnly`、`updateGuideOptions`


<a id="fn-63"></a>
### `renderInspectorTabsOnly`

- **定义**：`renderInspectorTabsOnly()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1315`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1315)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Inspector Tabs Only
- **主要调用**：`setHtml`、`tabs`、`collectArtifacts`


<a id="fn-64"></a>
### `renderDetailError`

- **定义**：`renderDetailError(err)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1331`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1331)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `err` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Detail Error
- **主要调用**：`setHtml`、`badge`、`icon`、`errorBox`、`renderInspector`


<a id="fn-65"></a>
### `refreshDetail`

- **定义**：`async refreshDetail()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1356`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1356)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：刷新 Detail
- **主要调用**：`get`、`encodeURIComponent`、`applyDetail`、`renderDetailError`、`scheduleDetailRefresh`


<a id="fn-66"></a>
### `scheduleDetailRefresh`

- **定义**：`scheduleDetailRefresh(delay)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1379`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1379)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `delay` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：schedule Detail 刷新
- **主要调用**：`setTimeout`、`refreshDetail`


<a id="fn-67"></a>
### `scheduleListRefresh`

- **定义**：`scheduleListRefresh(delay)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1387`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1387)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `delay` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：schedule List 刷新
- **主要调用**：`setTimeout`、`async`、`get`、`qs`、`updateSide`


<a id="fn-68"></a>
### `sendGuidance`

- **定义**：`async sendGuidance()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1403`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1403)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：send Guidance
- **主要调用**：`syncGuideFromDom`、`String`、`trim`、`toast`、`focus`、`setAttribute`、`post`、`encodeURIComponent`、`renderInspector`、`scheduleDetailRefresh`、`contains`、`removeAttribute`


<a id="fn-69"></a>
### `cancelCurrentRun`

- **定义**：`async cancelCurrentRun()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1450`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1450)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：cancel Current 运行
- **主要调用**：`has`、`toast`、`confirmDialog`、`post`、`encodeURIComponent`、`showProposalResult`、`scheduleDetailRefresh`、`String`


<a id="fn-70"></a>
### `handleLive`

- **定义**：`handleLive(batch)`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1476`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1476)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `batch` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------- 实时事件 ----------
- **主要调用**：`isArray`、`find`、`renderHeader`、`mergeEvent`、`appendEventLive`、`test`、`scheduleDetailRefresh`、`scheduleListRefresh`

<details><summary>docstring / 说明原文</summary>

```text
---------- 实时事件 ----------
```
</details>


<a id="fn-71"></a>
### `pageSkeleton`

- **定义**：`pageSkeleton()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1509`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1509)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<div class="run-page">`
- **作用**：---------- 骨架 ----------
- **主要调用**：`icon`、`map`

<details><summary>docstring / 说明原文</summary>

```text
---------- 骨架 ----------
```
</details>


<a id="fn-72"></a>
### `renderNoRuns`

- **定义**：`renderNoRuns()`
- **定义位置**：`platform/web/workbench/js/views/runs.js:1548`（[查看源码](../../../../../../../../platform/web/workbench/js/views/runs.js#L1548)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 No Runs
- **主要调用**：`setHtml`、`emptyState`、`icon`
