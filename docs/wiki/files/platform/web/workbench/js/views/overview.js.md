# `platform/web/workbench/js/views/overview.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/overview.js) · 行数 968 · 类 0 · 函数/方法 44

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/overview.js`
- **语言/类型**：javascript
- **行数**：968
- **模块用途**：总览：回答「现在需要你处理什么」——先行动清单，再快速开始、本机就绪度与最近活动。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
总览：回答「现在需要你处理什么」——先行动清单，再快速开始、本机就绪度与最近活动。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `newModel`

- **定义**：`newModel()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:18`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L18)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{`
- **作用**：new Model（返回 `{`）
- **主要调用**：`Map`、`Set`


<a id="fn-1"></a>
### `actorId`

- **定义**：`actorId()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:33`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L33)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `state.boot?.actor_id || 'local-human'`
- **作用**：actor Id（返回 `state.boot?.actor_id || 'local-human'`）


<a id="fn-2"></a>
### `baseName`

- **定义**：`baseName(p)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:37`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L37)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `p` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `parts.length ? parts[parts.length - 1] : ''`
- **作用**：base Name（返回 `parts.length ? parts[parts.length - 1] : ''`）
- **主要调用**：`String`、`split`、`filter`


<a id="fn-3"></a>
### `trim`

- **定义**：`trim(text, n)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:42`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | — | 参数 | 是 | — |
  | `n` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `s.length > n ? s.slice(0, n) + '…' : s`
- **作用**：trim（返回 `s.length > n ? s.slice(0, n) + '…' : s`）
- **主要调用**：`String`、`slice`


<a id="fn-4"></a>
### `isTyping`

- **定义**：`isTyping(target)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:47`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L47)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `target` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `!!(target && target.closest && target.closest('input, textarea, select, [contenteditable="true"]'))`
- **作用**：is Typing（返回 `!!(target && target.closest && target.closest('i`）
- **主要调用**：`closest`


<a id="fn-5"></a>
### `riskBadge`

- **定义**：`riskBadge(risk)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:51`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L51)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `risk` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `badge(r, r === 'L3' ? 'bad' : r === 'L1' ? 'info' : 'warn')`
- **作用**：risk 生成徽章（返回 `badge(r, r === 'L3' ? 'bad' : r === 'L1' ? 'info`）
- **主要调用**：`String`、`toUpperCase`、`badge`


<a id="fn-6"></a>
### `requesterText`

- **定义**：`requesterText(cmd)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:56`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L56)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cmd` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `(r.type || '—') + ' : ' + (r.id || '—')`
- **作用**：requester Text（返回 `(r.type || '—') + ' : ' + (r.id || '—')`）


<a id="fn-7"></a>
### `expiryInfo`

- **定义**：`expiryInfo(expiresAt)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:61`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L61)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `expiresAt` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ expired: false, text: '有效期未知' } | { expired: true, text: '已过期' } | { expired: false, text: fmtDuration(diff) + '后过期' }`
- **作用**：expiry Info（返回 `{ expired: false, text: '有效期未知' }`）
- **主要调用**：`Date`、`getTime`、`isNaN`、`now`、`fmtDuration`


<a id="fn-8"></a>
### `summarizeApproval`

- **定义**：`summarizeApproval(item)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:69`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L69)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `parts.join('；') | '对工作流「' + wf + '」做运行前体检（不启动运行）' | pairs.join('；') | cmd.request_reason || cmd.reason || '没有可摘要的参数'`
- **作用**：summarize Approval（返回 `parts.join('；')`）
- **主要调用**：`baseName`、`String`、`test`、`push`、`keys`、`join`、`trim`、`replace`、`match`、`entries`


<a id="fn-9"></a>
### `explainCode`

- **定义**：`explainCode(code, reason)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:109`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L109)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `code` | `动态（JS）` | — | 参数 | 是 | — |
  | `reason` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `map[key] | String(reason) | key ? '操作未通过（' + key + '）' : '操作未通过'`
- **作用**：explain Code（返回 `map[key]`）
- **主要调用**：`String`


<a id="fn-10"></a>
### `checkConflict`

- **定义**：`checkConflict(item)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:129`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L129)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ code: 'not_found', reason: '命令记录缺失，请到审批收件箱查看或拒绝。' } | { code: 'expired', reason: '审批已过期，需让发起方重新提议。' } | { code: 'already_decided', reason: '命令状态已变为「' + stateLabel(cmd.state) + '」，请刷新。' } | null`
- **作用**：check Conflict（返回 `{ code: 'not_found', reason: '命令记录缺失，请到审批收件箱查看或拒`）
- **主要调用**：`expiryInfo`、`stateLabel`


<a id="fn-11"></a>
### `runProgress`

- **定义**：`runProgress(run)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:138`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L138)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `run` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ pct: Math.max(0, Math.min(100, run.progress)), tone: tone(s) || '' } | { pct: 100, tone: 'ok' } | { pct: 100, tone: 'bad' } | { pct: 60, tone: 'warn' } | { pct: 45, tone: 'warn' }`
- **作用**：运行 Progress（返回 `{ pct: Math.max(0, Math.min(100, run.progress)),`）
- **主要调用**：`String`、`toLowerCase`、`max`、`min`、`tone`、`includes`


<a id="fn-12"></a>
### `riskTone`

- **定义**：`riskTone(risk)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:149`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L149)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `risk` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `r === 'L3' ? 'bad' : r === 'L1' ? 'info' : 'warn'`
- **作用**：risk Tone（返回 `r === 'L3' ? 'bad' : r === 'L1' ? 'info' : 'warn`）
- **主要调用**：`String`、`toUpperCase`


<a id="fn-13"></a>
### `pendingList`

- **定义**：`pendingList()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:163`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L163)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：pending List（返回 `html``）
- **主要调用**：`todoApprovalHtml`、`expiryInfo`、`get`、`checkConflict`、`has`、`explainCode`、`icon`、`riskBadge`、`summarizeApproval`、`shortId`、`requesterText`、`fmtTime`


<a id="fn-14"></a>
### `approvedList`

- **定义**：`approvedList()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:164`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L164)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：approved List（返回 `html``）
- **主要调用**：`todoApprovalHtml`、`expiryInfo`、`get`、`checkConflict`、`has`、`explainCode`、`icon`、`riskBadge`、`summarizeApproval`、`shortId`、`requesterText`、`fmtTime`


<a id="fn-15"></a>
### `runsList`

- **定义**：`runsList()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:165`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L165)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：runs List（返回 `html``）
- **主要调用**：`todoApprovalHtml`、`expiryInfo`、`get`、`checkConflict`、`has`、`explainCode`、`icon`、`riskBadge`、`summarizeApproval`、`shortId`、`requesterText`、`fmtTime`


<a id="fn-16"></a>
### `workflowsList`

- **定义**：`workflowsList()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:166`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L166)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：workflows List（返回 `html``）
- **主要调用**：`todoApprovalHtml`、`expiryInfo`、`get`、`checkConflict`、`has`、`explainCode`、`icon`、`riskBadge`、`summarizeApproval`、`shortId`、`requesterText`、`fmtTime`


<a id="fn-17"></a>
### `bindingsList`

- **定义**：`bindingsList()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:167`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L167)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：bindings List（返回 `html``）
- **主要调用**：`todoApprovalHtml`、`expiryInfo`、`get`、`checkConflict`、`has`、`explainCode`、`icon`、`riskBadge`、`summarizeApproval`、`shortId`、`requesterText`、`fmtTime`


<a id="fn-18"></a>
### `statsData`

- **定义**：`statsData()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:168`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L168)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：stats Data（返回 `html``）
- **主要调用**：`todoApprovalHtml`、`expiryInfo`、`get`、`checkConflict`、`has`、`explainCode`、`icon`、`riskBadge`、`summarizeApproval`、`shortId`、`requesterText`、`fmtTime`


<a id="fn-19"></a>
### `todoApprovalHtml`

- **定义**：`todoApprovalHtml(item)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:170`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L170)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：todo Approval Html（返回 `html``）
- **主要调用**：`expiryInfo`、`get`、`checkConflict`、`has`、`explainCode`、`icon`、`riskBadge`、`summarizeApproval`、`shortId`、`requesterText`、`fmtTime`、`encodeURIComponent`


<a id="fn-20"></a>
### `todoRunHtml`

- **定义**：`todoRunHtml(run, label, kind)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:210`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L210)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `run` | `动态（JS）` | — | 参数 | 是 | — |
  | `label` | `动态（JS）` | — | 参数 | 是 | — |
  | `kind` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：todo 运行 Html（返回 `html``）
- **主要调用**：`fmtRelative`、`stateBadge`、`shortId`、`map`、`encodeURIComponent`、`icon`


<a id="fn-21"></a>
### `bindingCoverage`

- **定义**：`bindingCoverage(wf)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:232`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L232)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `wf` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ chosen, binding, roles, unbound, covered }`
- **作用**：binding Coverage（返回 `{ chosen, binding, roles, unbound, covered }`）
- **主要调用**：`bindingsList`、`isArray`、`some`、`keys`、`filter`、`includes`、`find`


<a id="fn-22"></a>
### `bindingUnboundInner`

- **定义**：`bindingUnboundInner(cov)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:262`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L262)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cov` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<span class="hint">读不到这个工作流的角色声明，无法核对绑定覆盖率。</span>` | html` | html`<span class="badge ok">${icon('check', 11)}全部角色已绑定</span>``
- **作用**：binding Unbound Inner（返回 `html`<span class="hint">读不到这个工作流的角色声明，无法核对绑定覆盖率。`）
- **主要调用**：`slice`、`map`、`icon`


<a id="fn-23"></a>
### `wfBindingRow`

- **定义**：`wfBindingRow(wf, cov)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:273`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L273)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `wf` | `动态（JS）` | — | 参数 | 是 | — |
  | `cov` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：wf Binding Row（返回 `html``）
- **主要调用**：`bindingsList`、`badge`、`map`、`keys`、`bindingUnboundInner`、`encodeURIComponent`


<a id="fn-24"></a>
### `updateBindingRow`

- **定义**：`updateBindingRow(wfId)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:303`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L303)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `wfId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：切换对照绑定后只更新这一行的覆盖率徽章、未绑定角色与按钮文案，不整页重绘，保留下拉焦点与滚动位置。
- **主要调用**：`workflowsList`、`find`、`from`、`querySelectorAll`、`render`、`bindingCoverage`、`querySelector`、`String`、`badge`、`bindingUnboundInner`

<details><summary>docstring / 说明原文</summary>

```text
切换对照绑定后只更新这一行的覆盖率徽章、未绑定角色与按钮文案，不整页重绘，保留下拉焦点与滚动位置。
```
</details>


<a id="fn-25"></a>
### `runRowHtml`

- **定义**：`runRowHtml(run)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:328`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L328)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `run` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：运行 Row Html（返回 `html``）
- **主要调用**：`runProgress`、`Number`、`encodeURIComponent`、`stateBadge`、`shortId`、`fmtRelative`、`progress`、`icon`


<a id="fn-26"></a>
### `eventStatsHtml`

- **定义**：`eventStatsHtml()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:349`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L349)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<div class="hint">事件统计暂不可用（/api/events/stats 请求失败）。</div>` | html`<div class="hint">还没有事件。发起一次运行后，这里会显示事件类型计数；事件是事实源，页面只是投影。</div>` | html``
- **作用**：事件 Stats Html（返回 `html`<div class="hint">事件统计暂不可用（/api/events/stat`）
- **主要调用**：`statsData`、`entries`、`max`、`map`、`Number`、`slice`、`fmtNumber`、`progress`


<a id="fn-27"></a>
### `render`

- **定义**：`render()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:382`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L382)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `!!(c && c.roles && c.unbound.length) | !!(c && c.roles == null)`
- **作用**：渲染（返回 `!!(c && c.roles && c.unbound.length)`）
- **主要调用**：`String`、`loadingBox`、`errorBox`、`pendingList`、`runsList`、`workflowsList`、`bindingsList`、`filter`、`includes`、`harnessList`、`Map`、`map`


<a id="fn-28"></a>
### `fetchAll`

- **定义**：`async fetchAll(signal)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:667`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L667)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `signal` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | [wf.id, roles] | [wf.id, model.wfRoles[wf.id] || null] | { boot, stats, wfRoles: Object.fromEntries(pairs) }`
- **作用**：获取 All（返回 `null`）
- **主要调用**：`all`、`get`、`map`、`async`、`encodeURIComponent`、`keys`、`fromEntries`


<a id="fn-29"></a>
### `applyFetched`

- **定义**：`applyFetched(data)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:687`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L687)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：apply Fetched
- **主要调用**：`pendingList`、`keys`、`some`、`delete`、`setState`


<a id="fn-30"></a>
### `initialLoad`

- **定义**：`async initialLoad()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:702`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L702)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：initial 加载
- **主要调用**：`render`、`fetchAll`、`applyFetched`


<a id="fn-31"></a>
### `loadSilent`

- **定义**：`async loadSilent(opts = {})`
- **定义位置**：`platform/web/workbench/js/views/overview.js:719`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L719)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：加载 Silent
- **主要调用**：`fetchAll`、`applyFetched`、`render`、`toast`、`String`


<a id="fn-32"></a>
### `selectTodo`

- **定义**：`selectTodo(id)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:732`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L732)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：选择 Todo
- **主要调用**：`querySelectorAll`、`toggle`


<a id="fn-33"></a>
### `moveTodo`

- **定义**：`moveTodo(delta)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:739`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L739)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `delta` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：move Todo
- **主要调用**：`from`、`querySelectorAll`、`findIndex`、`forEach`、`toggle`、`scrollIntoView`


<a id="fn-34"></a>
### `openTodo`

- **定义**：`openTodo(id)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:750`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L750)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Todo
- **主要调用**：`startsWith`、`navigate`、`encodeURIComponent`、`slice`


<a id="fn-35"></a>
### `focusEl`

- **定义**：`focusEl(el)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:756`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L756)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：聚焦 El
- **主要调用**：`focus`


<a id="fn-36"></a>
### `jumpSection`

- **定义**：`jumpSection(key)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:765`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L765)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `key` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：jump Section
- **主要调用**：`querySelector`、`scrollIntoView`、`selectTodo`、`focusEl`、`not`


<a id="fn-37"></a>
### `inlineApprove`

- **定义**：`async inlineApprove(id)`
- **定义位置**：`platform/web/workbench/js/views/overview.js:792`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L792)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：inline Approve
- **主要调用**：`pendingList`、`find`、`get`、`checkConflict`、`toast`、`explainCode`、`requesterText`、`summarizeApproval`、`shortId`、`confirmDialog`、`join`、`add`


<a id="fn-38"></a>
### `quickRun`

- **定义**：`quickRun()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:845`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L845)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：quick 运行
- **主要调用**：`workflowsList`、`toast`、`navigate`、`setIntent`、`encodeURIComponent`


<a id="fn-39"></a>
### `quickNew`

- **定义**：`quickNew()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:856`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L856)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：quick New
- **主要调用**：`setIntent`、`navigate`


<a id="fn-40"></a>
### `quickHarness`

- **定义**：`quickHarness()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:861`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L861)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：quick Harness
- **主要调用**：`navigate`


<a id="fn-41"></a>
### `quickShare`

- **定义**：`quickShare()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:865`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L865)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：quick Share
- **主要调用**：`navigate`


<a id="fn-42"></a>
### `jumpQuick`

- **定义**：`jumpQuick()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:869`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L869)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：jump Quick
- **主要调用**：`querySelector`、`scrollIntoView`、`focusEl`、`not`


<a id="fn-43"></a>
### `scheduleLive`

- **定义**：`scheduleLive()`
- **定义位置**：`platform/web/workbench/js/views/overview.js:943`（[查看源码](../../../../../../../../platform/web/workbench/js/views/overview.js#L943)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：schedule Live
- **主要调用**：`setTimeout`、`loadSilent`
