# `platform/web/workbench/js/views/agents.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/agents.js) · 行数 851 · 类 0 · 函数/方法 36

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/agents.js`
- **语言/类型**：javascript
- **行数**：851
- **模块用途**：Agent 值班台：从事件流重建 Agent Attempt 卡片（活跃 / 等待人类 / 已结束），live:batch 到达时局部更新。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Agent 值班台：从事件流重建 Agent Attempt 卡片（活跃 / 等待人类 / 已结束），live:batch 到达时局部更新。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `overlayApply`

- **定义**：`overlayApply(overlay, ev)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:25`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L25)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `overlay` | `动态（JS）` | — | 参数 | 是 | — |
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | key`
- **作用**：overlay Apply（返回 `null`）
- **主要调用**：`get`、`set`、`eventInfo`


<a id="fn-1"></a>
### `timeOf`

- **定义**：`timeOf(ts)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:66`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L66)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ts` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `Number.isNaN(t) ? 0 : t`
- **作用**：time Of（返回 `Number.isNaN(t) ? 0 : t`）
- **主要调用**：`Date`、`getTime`、`isNaN`


<a id="fn-2"></a>
### `extraFor`

- **定义**：`extraFor(model, agent)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:72`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L72)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `model` | `动态（JS）` | — | 参数 | 是 | — |
  | `agent` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | ex`
- **作用**：把「阶段级」与「尝试级」两份叠加信息合起来；最近动作取时间更新的那一条。
- **主要调用**：`get`、`timeOf`、`assign`

<details><summary>docstring / 说明原文</summary>

```text
把「阶段级」与「尝试级」两份叠加信息合起来；最近动作取时间更新的那一条。
```
</details>


<a id="fn-3"></a>
### `deriveStatus`

- **定义**：`deriveStatus(agent, ex)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:88`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L88)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `agent` | `动态（JS）` | — | 参数 | 是 | — |
  | `ex` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ key: 'ended', label: '已结束', badgeCls: bad ? 'bad' : '', endReason, stageState } | { key: 'waiting', label: '等待人类', badgeCls: 'warn', endReason: '', stageState } | { key: 'reasoning', label: '推理中', badgeCls: 'brand', endReason: '', stageState } | { key: 'online', label: '在线', badgeCls: 'info', endReason: '', stageState } | { key: 'online', label: '在线', badgeCls: 'warn', endReason: '', stageState }`
- **作用**：derive Status（返回 `{ key: 'ended', label: '已结束', badgeCls: bad ? 'b`）
- **主要调用**：`String`、`toLowerCase`、`includes`、`now`、`timeOf`


<a id="fn-4"></a>
### `groupOfKey`

- **定义**：`groupOfKey(st)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:108`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L108)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `st` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'ended' | 'waiting' | 'active'`
- **作用**：group Of Key（返回 `'ended'`）


<a id="fn-5"></a>
### `roleTitle`

- **定义**：`roleTitle(agent, ex)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:114`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L114)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `agent` | `动态（JS）` | — | 参数 | 是 | — |
  | `ex` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `(ex.role ? ex.role + ' · ' : '') + (ex.nodeId || '') | (agent.harness || 'Agent') + ' · ' + shortId(agent.attempt_id || agent.agent_id || '', 12)`
- **作用**：role Title（返回 `(ex.role ? ex.role + ' · ' : '') + (ex.nodeId ||`）
- **主要调用**：`shortId`


<a id="fn-6"></a>
### `agentCard`

- **定义**：`agentCard(agent, ex, runMeta, opts = {})`
- **定义位置**：`platform/web/workbench/js/views/agents.js:119`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L119)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `agent` | `动态（JS）` | — | 参数 | 是 | — |
  | `ex` | `动态（JS）` | — | 参数 | 是 | — |
  | `runMeta` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：agent Card
- **主要调用**：`deriveStatus`、`roleTitle`、`icon`、`shortId`、`badge`、`zhEnd`、`zhBadge`、`fmtRelative`


<a id="fn-7"></a>
### `$`

- **定义**：`$(sel)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:178`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L178)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `sel` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：DOM 单元素查询（querySelector）
- **主要调用**：`Map`


<a id="fn-8"></a>
### `rebuildGroupIndex`

- **定义**：`rebuildGroupIndex()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:195`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L195)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------- 数据 ----------
- **主要调用**：`Map`、`set`、`groupOfKey`、`deriveStatus`、`extraFor`

<details><summary>docstring / 说明原文</summary>

```text
---------- 数据 ----------
```
</details>


<a id="fn-9"></a>
### `loadAll`

- **定义**：`async loadAll(sig)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:202`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L202)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `sig` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ runs: [] }`
- **作用**：加载 All（返回 `{ runs: [] }`）
- **主要调用**：`all`、`get`、`qs`、`Map`、`map`、`Number`、`max`、`overlayApply`、`rebuildGroupIndex`


<a id="fn-10"></a>
### `groupsData`

- **定义**：`groupsData()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:231`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L231)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ groups, counts }`
- **作用**：---------- 分组与计数 ----------
- **主要调用**：`String`、`trim`、`toLowerCase`、`split`、`filter`、`Set`、`extraFor`、`deriveStatus`、`get`、`add`、`groupOfKey`、`includes`

<details><summary>docstring / 说明原文</summary>

```text
---------- 分组与计数 ----------
```
</details>


<a id="fn-11"></a>
### `sortItems`

- **定义**：`sortItems(arr)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:269`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L269)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `arr` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ groups, counts }`
- **作用**：sort Items（返回 `{ groups, counts }`）
- **主要调用**：`sortItems`


<a id="fn-12"></a>
### `visibleGroups`

- **定义**：`visibleGroups(groups)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:278`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L278)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `groups` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `model.filter === 'all' ? groups : groups.filter((g) => g.id === model.filter)`
- **作用**：visible Groups（返回 `model.filter === 'all' ? groups : groups.filter(`）
- **主要调用**：`filter`


<a id="fn-13"></a>
### `refreshFlat`

- **定义**：`refreshFlat(groups)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:282`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L282)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `groups` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `flat`
- **作用**：刷新 Flat（返回 `flat`）
- **主要调用**：`push`、`includes`


<a id="fn-14"></a>
### `statsHtml`

- **定义**：`statsHtml(counts)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:291`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L291)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `counts` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：stats Html（返回 `html``）
- **主要调用**：`statTile`


<a id="fn-15"></a>
### `segHtml`

- **定义**：`segHtml(counts)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:300`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L300)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `counts` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：seg Html
- **主要调用**：`map`


<a id="fn-16"></a>
### `groupHtml`

- **定义**：`groupHtml(g)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:305`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L305)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `g` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | html`<section class="agent-group" data-group="${g.id}">`
- **作用**：group Html（返回 `''`）
- **主要调用**：`map`、`agentCard`


<a id="fn-17"></a>
### `resultsHtml`

- **定义**：`resultsHtml(groups)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:320`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L320)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `groups` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `emptyState({ | html`${groups.map(groupHtml)}``
- **作用**：results Html（返回 `emptyState({`）
- **主要调用**：`String`、`trim`、`some`、`emptyState`、`icon`、`map`


<a id="fn-18"></a>
### `pageHtml`

- **定义**：`pageHtml()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:343`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L343)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<div class="agent-page" id="agentPage">`
- **作用**：page Html（返回 `html`<div class="agent-page" id="agentPage">`）
- **主要调用**：`groupsData`、`visibleGroups`、`refreshFlat`、`resultsHtml`、`statsHtml`、`segHtml`、`icon`


<a id="fn-19"></a>
### `renderResults`

- **定义**：`renderResults()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:362`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L362)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：搜索只重绘结果区与计数，不重建输入框，避免中文输入法与光标被打断。
- **主要调用**：`fullRender`、`groupsData`、`visibleGroups`、`refreshFlat`、`String`、`resultsHtml`、`updateStatsBar`

<details><summary>docstring / 说明原文</summary>

```text
搜索只重绘结果区与计数，不重建输入框，避免中文输入法与光标被打断。
```
</details>


<a id="fn-20"></a>
### `fullRender`

- **定义**：`fullRender()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:375`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L375)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：full 渲染
- **主要调用**：`contains`、`setHtml`、`pageHtml`、`querySelector`、`focus`、`setSelectionRange`


<a id="fn-21"></a>
### `updateStatsBar`

- **定义**：`updateStatsBar()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:402`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L402)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Stats Bar
- **主要调用**：`groupsData`、`setHtml`、`statsHtml`、`segHtml`


<a id="fn-22"></a>
### `refreshGroupCounts`

- **定义**：`refreshGroupCounts()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:410`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L410)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：刷新 Group Counts
- **主要调用**：`querySelectorAll`、`querySelector`、`String`


<a id="fn-23"></a>
### `reorderGrids`

- **定义**：`reorderGrids()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:418`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L418)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：reorder Grids
- **主要调用**：`groupsData`、`querySelector`、`Map`、`from`、`set`、`get`、`appendChild`、`delete`、`values`、`visibleGroups`、`refreshFlat`、`querySelectorAll`


<a id="fn-24"></a>
### `applyCardUpdates`

- **定义**：`applyCardUpdates(touched)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:442`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L442)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `touched` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：局部更新：只替换受影响的那几张卡片；分组变化时退回整页重绘。
- **主要调用**：`Map`、`querySelectorAll`、`set`、`find`、`extraFor`、`deriveStatus`、`groupOfKey`、`get`、`rebuildGroupIndex`、`fullRender`、`node`、`agentCard`

<details><summary>docstring / 说明原文</summary>

```text
局部更新：只替换受影响的那几张卡片；分组变化时退回整页重绘。
```
</details>


<a id="fn-25"></a>
### `scheduleReload`

- **定义**：`scheduleReload(delay)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:479`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L479)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `delay` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：schedule Reload
- **主要调用**：`setTimeout`、`async`、`loadAll`、`fullRender`


<a id="fn-26"></a>
### `handleLive`

- **定义**：`handleLive(batch)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:496`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L496)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `batch` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：处理 Live
- **主要调用**：`isArray`、`Set`、`overlayApply`、`indexOf`、`some`、`add`、`find`、`has`、`scheduleReload`、`applyCardUpdates`


<a id="fn-27"></a>
### `moveCursor`

- **定义**：`moveCursor(delta)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:537`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L537)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `delta` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------- 键盘与筛选 ----------
- **主要调用**：`refreshFlat`、`visibleGroups`、`groupsData`、`indexOf`、`querySelectorAll`、`toggle`、`scrollIntoView`

<details><summary>docstring / 说明原文</summary>

```text
---------- 键盘与筛选 ----------
```
</details>


<a id="fn-28"></a>
### `openCursor`

- **定义**：`openCursor()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:553`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L553)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Cursor
- **主要调用**：`refreshFlat`、`visibleGroups`、`groupsData`、`find`、`openAgentDrawer`


<a id="fn-29"></a>
### `setFilter`

- **定义**：`setFilter(group)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:561`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L561)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `group` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：set Filter
- **主要调用**：`fullRender`


<a id="fn-30"></a>
### `startNewRun`

- **定义**：`startNewRun()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:567`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L567)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：启动 New 运行
- **主要调用**：`setIntent`、`navigate`


<a id="fn-31"></a>
### `reloadFromServer`

- **定义**：`async reloadFromServer(quiet)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:574`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L574)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `quiet` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：reload From Server
- **主要调用**：`loadAll`、`fullRender`、`toast`、`String`


<a id="fn-32"></a>
### `openAgentDrawer`

- **定义**：`async openAgentDrawer(initialAgent)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:586`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L586)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `initialAgent` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | items.length ? html`${items.map((x) => badge(x, ''))}` : html`<span class="muted">未绑定（按默认）</span>``
- **作用**：---------- 详情抽屉 ----------
- **主要调用**：`find`、`extraFor`、`get`、`roleTitle`、`push`、`shortId`、`Map`、`openDrawer`、`filter`、`join`、`loadingBox`、`navigate`

<details><summary>docstring / 说明原文</summary>

```text
---------- 详情抽屉 ----------
```
</details>


<a id="fn-33"></a>
### `identityBadges`

- **定义**：`identityBadges(ex, fresh)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:655`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L655)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ex` | `动态（JS）` | — | 参数 | 是 | — |
  | `fresh` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `items.length ? html`${items.map((x) => badge(x, ''))}` : html`<span class="muted">未绑定（按默认）</span>``
- **作用**：identity Badges（返回 `items.length ? html`${items.map((x) => badge(x, `）
- **主要调用**：`filter`、`map`、`badge`


<a id="fn-34"></a>
### `paint`

- **定义**：`paint()`
- **定义位置**：`platform/web/workbench/js/views/agents.js:660`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L660)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：paint
- **主要调用**：`find`、`extraFor`、`get`、`deriveStatus`、`clear`、`set`、`badge`、`zhEnd`、`zh`、`shortId`、`encodeURIComponent`、`zhBadge`


<a id="fn-35"></a>
### `applySearchValue`

- **定义**：`applySearchValue(el)`
- **定义位置**：`platform/web/workbench/js/views/agents.js:762`（[查看源码](../../../../../../../../platform/web/workbench/js/views/agents.js#L762)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：apply Search Value
- **主要调用**：`renderResults`
