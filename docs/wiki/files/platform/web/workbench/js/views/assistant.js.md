# `platform/web/workbench/js/views/assistant.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/assistant.js) · 行数 907 · 类 0 · 函数/方法 33

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/assistant.js`
- **语言/类型**：javascript
- **行数**：907
- **模块用途**：工作台助手侧栏：只读查询、只提议不批准；对话历史存 localStorage。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
工作台助手侧栏：只读查询、只提议不批准；对话历史存 localStorage。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `newId`

- **定义**：`newId()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:43`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'m_' + Date.now().toString(36) + '_' + Math.random().toString(36).slice(2, 7)`
- **作用**：new Id（返回 `'m_' + Date.now().toString(36) + '_' + Math.rand`）
- **主要调用**：`now`、`toString`、`random`、`slice`


<a id="fn-1"></a>
### `normalizeCard`

- **定义**：`normalizeCard(c)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:47`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L47)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `c` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | {`
- **作用**：normalize Card（返回 `null`）


<a id="fn-2"></a>
### `loadHistory`

- **定义**：`loadHistory()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:60`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L60)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[] | arr`
- **作用**：加载 History（返回 `[]`）
- **主要调用**：`getItem`、`parse`、`isArray`、`filter`、`slice`、`map`、`newId`、`now`


<a id="fn-3"></a>
### `collectCards`

- **定义**：`collectCards(data)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:84`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L84)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `[] | cards.slice(0, 10)`
- **作用**：收集 Cards（返回 `[]`）
- **主要调用**：`Set`、`normalizeCard`、`has`、`add`、`push`、`shortId`、`fmtTime`、`encodeURIComponent`、`String`、`slice`、`fmtRelative`、`stateLabel`


<a id="fn-4"></a>
### `add`

- **定义**：`add(card)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:88`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L88)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `card` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：add
- **主要调用**：`normalizeCard`、`has`、`add`、`push`


<a id="fn-5"></a>
### `fromApproval`

- **定义**：`fromApproval(item)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:96`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L96)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：from Approval
- **主要调用**：`add`、`shortId`、`fmtTime`、`encodeURIComponent`


<a id="fn-6"></a>
### `fromRun`

- **定义**：`fromRun(run, kind)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:112`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L112)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `run` | `动态（JS）` | — | 参数 | 是 | — |
  | `kind` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：from 运行
- **主要调用**：`add`、`shortId`、`String`、`slice`、`fmtRelative`、`encodeURIComponent`、`stateLabel`、`tone`


<a id="fn-7"></a>
### `fromAgent`

- **定义**：`fromAgent(agent)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:123`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L123)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `agent` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：from Agent
- **主要调用**：`filter`、`join`、`add`、`shortId`、`encodeURIComponent`、`stateLabel`、`tone`


<a id="fn-8"></a>
### `fromWorkflow`

- **定义**：`fromWorkflow(wf)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:137`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L137)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `wf` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：from Workflow
- **主要调用**：`add`、`encodeURIComponent`


<a id="fn-9"></a>
### `describeQueryResult`

- **定义**：`describeQueryResult(method, res)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:164`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L164)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `method` | `动态（JS）` | — | 参数 | 是 | — |
  | `res` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'已执行只读查询 ' + method + (bits.length ? '：' + bits.join('；') : '。') + ' 数据来自事件/状态投影，只读不会修改任何内容。'`
- **作用**：describe Query Result（返回 `'已执行只读查询 ' + method + (bits.length ? '：' + bits.`）
- **主要调用**：`push`、`isArray`、`stateLabel`、`join`


<a id="fn-10"></a>
### `renderAnswer`

- **定义**：`renderAnswer(text)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:181`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L181)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `out`
- **作用**：渲染 Answer（返回 `out`）
- **主要调用**：`String`、`split`、`trim`、`push`、`test`、`icon`、`replace`


<a id="fn-11"></a>
### `renderCards`

- **定义**：`renderCards(cards)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:199`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L199)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cards` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | html``
- **作用**：渲染 Cards（返回 `''`）
- **主要调用**：`map`、`icon`、`badge`


<a id="fn-12"></a>
### `renderMessage`

- **定义**：`renderMessage(m)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:219`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L219)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `m` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：渲染 Message（返回 `html``）
- **主要调用**：`renderAnswer`、`fmtClock`、`icon`、`renderCards`、`badge`


<a id="fn-13"></a>
### `typingBubble`

- **定义**：`typingBubble()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:242`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L242)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：typing Bubble（返回 `html``）
- **主要调用**：`icon`


<a id="fn-14"></a>
### `emptyAssistant`

- **定义**：`emptyAssistant()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:253`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L253)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `emptyState({`
- **作用**：empty Assistant（返回 `emptyState({`）
- **主要调用**：`emptyState`、`icon`


<a id="fn-15"></a>
### `mountAssistant`

- **定义**：`mountAssistant(el)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:265`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L265)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ open() {}, close() {}, toggle() {}, focus() {} } | el.__asstApi | false`
- **作用**：挂载 Assistant（返回 `{ open() {}, close() {}, toggle() {}, focus() {}`）
- **主要调用**：`open`、`close`、`toggle`、`focus`、`loadHistory`、`String`、`icon`、`map`、`querySelector`、`persist`、`slice`、`setItem`


<a id="fn-16"></a>
### `msgsEl`

- **定义**：`msgsEl()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:302`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L302)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：msgs El
- **主要调用**：`persist`、`slice`、`setItem`、`stringify`


<a id="fn-17"></a>
### `persist`

- **定义**：`persist()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:304`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L304)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：persist
- **主要调用**：`slice`、`setItem`、`stringify`


<a id="fn-18"></a>
### `updateSendState`

- **定义**：`updateSendState()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:313`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L313)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Send 状态
- **主要调用**：`querySelector`


<a id="fn-19"></a>
### `renderMessages`

- **定义**：`renderMessages()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:321`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L321)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Messages
- **主要调用**：`msgsEl`、`String`、`emptyAssistant`、`map`、`typingBubble`


<a id="fn-20"></a>
### `pushAssistant`

- **定义**：`pushAssistant(msg)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:334`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L334)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：push Assistant
- **主要调用**：`push`、`newId`、`String`、`isArray`、`map`、`filter`、`slice`、`now`、`persist`


<a id="fn-21"></a>
### `ask`

- **定义**：`ask(question, opts = {})`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:349`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L349)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `question` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：ask（返回 `false`）
- **主要调用**：`String`、`trim`、`toast`、`push`、`newId`、`now`、`persist`、`renderMessages`、`updateSendState`、`post`、`then`、`pushAssistant`


<a id="fn-22"></a>
### `clearHistory`

- **定义**：`clearHistory()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:390`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L390)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：清空 History
- **主要调用**：`persist`、`renderMessages`、`updateSendState`、`toast`


<a id="fn-23"></a>
### `retryMessage`

- **定义**：`retryMessage(id)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:400`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L400)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：retry Message
- **主要调用**：`findIndex`、`toast`、`splice`、`persist`、`ask`、`min`、`renderMessages`


<a id="fn-24"></a>
### `openQueryModal`

- **定义**：`openQueryModal()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:420`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L420)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：打开 Query Modal（返回 `false`）
- **主要调用**：`map`、`openModal`、`async`、`querySelector`、`trim`、`parse`、`toast`、`isArray`、`post`、`pushAssistant`、`describeQueryResult`、`collectCards`


<a id="fn-25"></a>
### `sync`

- **定义**：`sync()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:491`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L491)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步
- **主要调用**：`find`


<a id="fn-26"></a>
### `proposeContext`

- **定义**：`proposeContext()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:502`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L502)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：propose Context
- **主要调用**：`filter`、`map`、`isArray`


<a id="fn-27"></a>
### `proposeTemplate`

- **定义**：`proposeTemplate(type, bindingId)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:511`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L511)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `type` | `动态（JS）` | — | 参数 | 是 | — |
  | `bindingId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ kind, id, params }`
- **作用**：propose Template（返回 `{ kind, id, params }`）
- **主要调用**：`find`


<a id="fn-28"></a>
### `openApprovalResultModal`

- **定义**：`openApprovalResultModal(info)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:551`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L551)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `info` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Approval Result Modal
- **主要调用**：`openModal`、`callout`、`kv`、`copyable`、`shortId`、`navigate`、`encodeURIComponent`、`bindCopy`


<a id="fn-29"></a>
### `openProposeModal`

- **定义**：`openProposeModal()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:584`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L584)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false`
- **作用**：打开 Propose Modal（返回 `false`）
- **主要调用**：`proposeContext`、`find`、`includes`、`proposeTemplate`、`openModal`、`callout`、`map`、`async`、`querySelector`、`trim`、`toast`、`parse`


<a id="fn-30"></a>
### `fillTemplate`

- **定义**：`fillTemplate()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:747`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L747)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：fill Template
- **主要调用**：`proposeTemplate`、`stringify`


<a id="fn-31"></a>
### `syncTypes`

- **定义**：`syncTypes()`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:756`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L756)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步 Types
- **主要调用**：`proposeContext`、`find`、`String`、`map`、`includes`、`fillTemplate`


<a id="fn-32"></a>
### `sendQuestion`

- **定义**：`sendQuestion(q)`
- **定义位置**：`platform/web/workbench/js/views/assistant.js:778`（[查看源码](../../../../../../../../platform/web/workbench/js/views/assistant.js#L778)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `q` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：send Question（返回 `false`）
- **主要调用**：`String`、`trim`、`toast`、`ask`
