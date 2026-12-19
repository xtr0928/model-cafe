# `platform/web/workbench/js/views/approvals.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/approvals.js) · 行数 1184 · 类 0 · 函数/方法 45

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/approvals.js`
- **语言/类型**：javascript
- **行数**：1184
- **模块用途**：审批收件箱：L2 命令的人类审批、已批准待执行与命令账本。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
审批收件箱：L2 命令的人类审批、已批准待执行与命令账本。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `newModel`

- **定义**：`newModel()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:18`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L18)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{`
- **作用**：new Model（返回 `{`）
- **主要调用**：`Set`、`Map`


<a id="fn-1"></a>
### `actorId`

- **定义**：`actorId()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:39`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L39)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `state.boot?.actor_id || 'local-human'`
- **作用**：actor Id（返回 `state.boot?.actor_id || 'local-human'`）


<a id="fn-2"></a>
### `baseName`

- **定义**：`baseName(p)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:43`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L43)）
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
- **定义位置**：`platform/web/workbench/js/views/approvals.js:48`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L48)）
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
- **定义位置**：`platform/web/workbench/js/views/approvals.js:53`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L53)）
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
- **定义位置**：`platform/web/workbench/js/views/approvals.js:57`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L57)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `risk` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `badge(r + (r === 'L2' ? ' · 人类批准' : ''), cls)`
- **作用**：risk 生成徽章（返回 `badge(r + (r === 'L2' ? ' · 人类批准' : ''), cls)`）
- **主要调用**：`String`、`toUpperCase`、`badge`


<a id="fn-6"></a>
### `requesterText`

- **定义**：`requesterText(cmd)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:63`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L63)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cmd` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `(r.type || '—') + ' : ' + (r.id || '—')`
- **作用**：requester Text（返回 `(r.type || '—') + ' : ' + (r.id || '—')`）


<a id="fn-7"></a>
### `bindingRolesFromText`

- **定义**：`bindingRolesFromText(text)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:68`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L68)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `roles`
- **作用**：binding Roles From Text（返回 `roles`）
- **主要调用**：`exec`、`String`、`includes`、`push`


<a id="fn-8"></a>
### `expiryInfo`

- **定义**：`expiryInfo(expiresAt)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:78`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L78)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `expiresAt` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ expired: false, text: '有效期未知', full: '有效期未知' } | { expired: true, text: '已过期', full: '已过期（' + fmtTime(expiresAt) + '）' } | { expired: false, text: fmtDuration(diff) + '后过期', full: '剩余 ' + fmtDuration(diff) }`
- **作用**：expiry Info（返回 `{ expired: false, text: '有效期未知', full: '有效期未知' }`）
- **主要调用**：`Date`、`getTime`、`isNaN`、`now`、`fmtTime`、`fmtDuration`


<a id="fn-9"></a>
### `humanMode`

- **定义**：`humanMode(params)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:86`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L86)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `demo ? '离线演练（demo，不调用模型）' : '真实 harness（会调用本机 CLI / 模型）'`
- **作用**：human Mode（返回 `demo ? '离线演练（demo，不调用模型）' : '真实 harness（会调用本机 CL`）
- **主要调用**：`String`、`test`


<a id="fn-10"></a>
### `summarizeImpact`

- **定义**：`summarizeImpact(item)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:93`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L93)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `parts.join('；') | '对工作流「' + wf + '」做运行前体检（只体检，不启动运行）' | '预览本机绑定 ' + id + ' 的变更' + roleCount + (bits.length ? '：' + bits.join('，') : '') + '；只算 diff，不落盘' | pairs.join('；') | cmd.request_reason || cmd.reason || '没有可摘要的参数'`
- **作用**：summarize Impact（返回 `parts.join('；')`）
- **主要调用**：`baseName`、`humanMode`、`push`、`keys`、`join`、`trim`、`String`、`replace`、`bindingRolesFromText`、`find`、`filter`、`includes`


<a id="fn-11"></a>
### `explainCode`

- **定义**：`explainCode(code, reason)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:148`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L148)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `code` | `动态（JS）` | — | 参数 | 是 | — |
  | `reason` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `map[key] | String(reason) | key ? '操作未通过（' + key + '）' : '操作未通过'`
- **作用**：explain Code（返回 `map[key]`）
- **主要调用**：`String`


<a id="fn-12"></a>
### `unifiedDiff`

- **定义**：`unifiedDiff(oldText, newText, label)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:173`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L173)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `oldText` | `动态（JS）` | — | 参数 | 是 | — |
  | `newText` | `动态（JS）` | — | 参数 | 是 | — |
  | `label` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | ['--- a/' + label, '+++ b/' + label, '@@ -1,' + n + ' +1,' + m + ' @@'].concat(lines).join('\n')`
- **作用**：unified Diff（返回 `''`）
- **主要调用**：`String`、`split`、`from`、`Int32Array`、`max`、`push`、`some`、`concat`、`join`


<a id="fn-13"></a>
### `bindingIdOf`

- **定义**：`bindingIdOf(item)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:206`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L206)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `target.id || baseName(params.binding_path).replace(/\.toml$/, '')`
- **作用**：binding Id Of（返回 `target.id || baseName(params.binding_path).repla`）
- **主要调用**：`baseName`、`replace`


<a id="fn-14"></a>
### `diffFor`

- **定义**：`async diffFor(item, signal)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:213`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L213)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |
  | `signal` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ text: params.diff } | { error: '命令参数里没有 new_text，无法计算绑定变更 diff。' } | { error: '读不到当前绑定 ' + (id || '（未知 id）') + ' 的文本，无法生成 diff；可展开命令参数 JSON 查看 new_text。' } | { text: '', same: true } | { text }`
- **作用**：diff For（返回 `{ text: params.diff }`）
- **主要调用**：`bindingIdOf`、`find`、`get`、`encodeURIComponent`、`unifiedDiff`


<a id="fn-15"></a>
### `historyHtml`

- **定义**：`historyHtml(history)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:238`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L238)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `history` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<div class="hint">没有状态历史记录。</div>` | html``
- **作用**：history Html（返回 `html`<div class="hint">没有状态历史记录。</div>``）
- **主要调用**：`map`、`tone`、`test`、`stateBadge`


<a id="fn-16"></a>
### `findItem`

- **定义**：`findItem(id)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:271`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L271)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null`
- **作用**：find Item（返回 `null`）
- **主要调用**：`conflictOf`、`get`、`expiryInfo`、`includes`、`explainCode`、`fmtTime`、`stateLabel`


<a id="fn-17"></a>
### `conflictOf`

- **定义**：`conflictOf(item)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:273`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L273)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null`
- **作用**：conflict Of（返回 `null`）
- **主要调用**：`get`、`expiryInfo`、`includes`、`explainCode`、`fmtTime`、`stateLabel`


<a id="fn-18"></a>
### `detailHtml`

- **定义**：`detailHtml(item)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:293`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L293)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：detail Html（返回 `html``）
- **主要调用**：`String`、`includes`、`get`、`loadingBox`、`callout`、`diffHtml`、`jsonBlock`、`historyHtml`、`kv`、`copyable`、`fmtTime`、`shortId`


<a id="fn-19"></a>
### `cardHtml`

- **定义**：`cardHtml(item, index)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:340`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L340)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |
  | `index` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：card Html（返回 `html``）
- **主要调用**：`conflictOf`、`has`、`expiryInfo`、`icon`、`riskBadge`、`stateBadge`、`badge`、`summarizeImpact`、`requesterText`、`copyable`、`shortId`、`fmtTime`


<a id="fn-20"></a>
### `renderPending`

- **定义**：`renderPending()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:400`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L400)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Pending
- **主要调用**：`querySelector`、`String`、`emptyState`、`icon`、`map`、`cardHtml`


<a id="fn-21"></a>
### `renderApproved`

- **定义**：`renderApproved()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:422`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L422)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：渲染 Approved（返回 `html``）
- **主要调用**：`querySelector`、`String`、`icon`、`map`、`has`、`riskBadge`、`stateBadge`、`summarizeImpact`、`shortId`、`fmtRelative`


<a id="fn-22"></a>
### `renderLedger`

- **定义**：`renderLedger()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:459`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L459)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：渲染 Ledger（返回 `html``）
- **主要调用**：`querySelector`、`filter`、`String`、`emptyState`、`map`、`stateBadge`、`riskBadge`、`copyable`、`shortId`、`fmtTime`、`fmtRelative`


<a id="fn-23"></a>
### `renderGuideRuns`

- **定义**：`renderGuideRuns()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:523`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L523)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Guide Runs
- **主要调用**：`querySelector`、`some`、`String`、`map`、`shortId`、`stateLabel`


<a id="fn-24"></a>
### `renderData`

- **定义**：`renderData()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:539`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L539)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Data
- **主要调用**：`renderPending`、`renderApproved`、`renderLedger`、`renderGuideRuns`


<a id="fn-25"></a>
### `renderShell`

- **定义**：`renderShell()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:546`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L546)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Shell
- **主要调用**：`String`、`loadingBox`、`errorBox`、`icon`、`map`、`callout`、`renderData`


<a id="fn-26"></a>
### `applySelection`

- **定义**：`applySelection(scroll)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:657`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L657)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `scroll` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：apply Selection
- **主要调用**：`querySelectorAll`、`toggle`、`setAttribute`、`scrollIntoView`


<a id="fn-27"></a>
### `selectCard`

- **定义**：`selectCard(id, scroll)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:666`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L666)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |
  | `scroll` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：选择 Card
- **主要调用**：`applySelection`


<a id="fn-28"></a>
### `move`

- **定义**：`move(delta)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:672`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L672)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `delta` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：move
- **主要调用**：`findIndex`、`applySelection`


<a id="fn-29"></a>
### `ensureDiff`

- **定义**：`async ensureDiff(item)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:681`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L681)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：ensure Diff
- **主要调用**：`has`、`add`、`diffFor`、`set`、`String`、`delete`、`renderPending`


<a id="fn-30"></a>
### `toggleExpand`

- **定义**：`toggleExpand(id)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:696`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L696)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：切换 Expand
- **主要调用**：`findItem`、`has`、`delete`、`add`、`String`、`includes`、`ensureDiff`、`renderPending`


<a id="fn-31"></a>
### `applyFocus`

- **定义**：`applyFocus()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:712`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L712)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：apply 聚焦
- **主要调用**：`find`、`add`、`String`、`includes`、`ensureDiff`


<a id="fn-32"></a>
### `applyData`

- **定义**：`applyData(ap, cm, runsData)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:725`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L725)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ap` | `动态（JS）` | — | 参数 | 是 | — |
  | `cm` | `动态（JS）` | — | 参数 | 是 | — |
  | `runsData` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：apply Data
- **主要调用**：`findIndex`、`some`、`min`、`max`、`delete`、`keys`、`setState`


<a id="fn-33"></a>
### `refreshBoot`

- **定义**：`refreshBoot()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:742`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L742)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `get('/api/bootstrap', { signal: ctx.signal }).then((boot) => {`
- **作用**：刷新 Boot（返回 `get('/api/bootstrap', { signal: ctx.signal }).th`）
- **主要调用**：`get`、`then`、`setState`


<a id="fn-34"></a>
### `reload`

- **定义**：`async reload(opts = {})`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:749`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L749)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：reload
- **主要调用**：`all`、`get`、`applyData`、`querySelector`、`renderShell`、`renderData`、`refreshBoot`、`toast`、`String`


<a id="fn-35"></a>
### `initialLoad`

- **定义**：`async initialLoad()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:772`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L772)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：initial 加载
- **主要调用**：`renderShell`、`all`、`get`、`applyData`、`applyFocus`、`querySelector`、`scrollIntoView`、`refreshBoot`


<a id="fn-36"></a>
### `doApprove`

- **定义**：`async doApprove(id, mode)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:798`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L798)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |
  | `mode` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：do Approve
- **主要调用**：`findItem`、`conflictOf`、`toast`、`requesterText`、`summarizeImpact`、`shortId`、`expiryInfo`、`actorId`、`confirmDialog`、`join`、`add`、`delete`


<a id="fn-37"></a>
### `cmdBrief`

- **定义**：`cmdBrief(cmd)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:877`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L877)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cmd` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[`
- **作用**：cmd Brief（返回 `[`）
- **主要调用**：`shortId`、`summarizeImpact`、`join`


<a id="fn-38"></a>
### `executeCommand`

- **定义**：`async executeCommand(cmdId)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:888`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L888)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cmdId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：execute Command
- **主要调用**：`find`、`confirmDialog`、`cmdBrief`、`add`、`post`、`encodeURIComponent`、`toast`、`explainCode`、`String`、`delete`、`reload`


<a id="fn-39"></a>
### `cancelCommand`

- **定义**：`async cancelCommand(cmdId)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:919`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L919)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cmdId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：cancel Command
- **主要调用**：`find`、`confirmDialog`、`cmdBrief`、`add`、`post`、`encodeURIComponent`、`actorId`、`toast`、`explainCode`、`String`、`delete`、`reload`


<a id="fn-40"></a>
### `showCommandDetail`

- **定义**：`async showCommandDetail(cmdId)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:946`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L946)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cmdId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：显示 Command Detail
- **主要调用**：`get`、`encodeURIComponent`、`openModal`、`shortId`、`stateBadge`、`riskBadge`、`kv`、`copyable`、`requesterText`、`fmtTime`、`summarizeImpact`、`jsonBlock`


<a id="fn-41"></a>
### `openProposalModal`

- **定义**：`openProposalModal(proposal, title)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:999`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L999)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `proposal` | `动态（JS）` | — | 参数 | 是 | — |
  | `title` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Proposal Modal
- **主要调用**：`openModal`、`callout`、`kv`、`copyable`、`shortId`、`navigate`、`encodeURIComponent`、`onMount`、`bindCopy`


<a id="fn-42"></a>
### `sendGuidance`

- **定义**：`async sendGuidance()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:1038`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L1038)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：send Guidance
- **主要调用**：`querySelector`、`trim`、`toast`、`post`、`encodeURIComponent`、`openProposalModal`、`reload`、`refreshBoot`、`String`


<a id="fn-43"></a>
### `keyAction`

- **定义**：`keyAction(mode)`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:1078`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L1078)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mode` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：key Action
- **主要调用**：`findItem`、`toast`、`doApprove`


<a id="fn-44"></a>
### `scheduleLive`

- **定义**：`scheduleLive()`
- **定义位置**：`platform/web/workbench/js/views/approvals.js:1163`（[查看源码](../../../../../../../../platform/web/workbench/js/views/approvals.js#L1163)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：schedule Live
- **主要调用**：`setTimeout`、`reload`
