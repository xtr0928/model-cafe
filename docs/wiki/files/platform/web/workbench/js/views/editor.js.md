# `platform/web/workbench/js/views/editor.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/editor.js) · 行数 702 · 类 0 · 函数/方法 36

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/editor.js`
- **语言/类型**：javascript
- **行数**：702
- **模块用途**：编辑器模型：工作流详情的可编辑状态、撤销重做、保存/校验/导出/复制、角色与文件编辑。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
编辑器模型：工作流详情的可编辑状态、撤销重做、保存/校验/导出/复制、角色与文件编辑。
画布、属性面板、绑定栏都只通过这里的方法读写 flow，保证一切修改可撤销。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `clone`

- **定义**：`clone(value)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:17`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L17)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `structuredClone(value) | JSON.parse(JSON.stringify(value))`
- **作用**：clone（返回 `structuredClone(value)`）
- **主要调用**：`structuredClone`、`parse`、`stringify`


<a id="fn-1"></a>
### `defaultNodeForType`

- **定义**：`defaultNodeForType(type, flow, n, id)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:25`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L25)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `type` | `动态（JS）` | — | 参数 | 是 | — |
  | `flow` | `动态（JS）` | — | 参数 | 是 | — |
  | `n` | `动态（JS）` | — | 参数 | 是 | — |
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ | { id, type, title: '人类拍板 ' + n, inputs: [], outputs: [] }`
- **作用**：default Node For Type（返回 `{`）
- **主要调用**：`keys`、`slice`、`push`、`find`


<a id="fn-2"></a>
### `createEditor`

- **定义**：`createEditor(detail, boot = {})`
- **定义位置**：`platform/web/workbench/js/views/editor.js:70`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L70)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `detail` | `动态（JS）` | — | 参数 | 是 | — |
  | `boot` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => topics.get(topic)?.delete(fn) | null | item.label | false | true`
- **作用**：创建 Editor（返回 `() => topics.get(topic)?.delete(fn)`）
- **主要调用**：`Map`、`resolve`、`clone`、`restore`、`keys`、`assign`、`fire`、`get`、`fn`、`error`、`on`、`has`


<a id="fn-3"></a>
### `isDirty`

- **定义**：`isDirty()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:87`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L87)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：is Dirty
- **主要调用**：`clone`、`restore`、`keys`、`assign`


<a id="fn-4"></a>
### `snapshot`

- **定义**：`snapshot()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:92`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L92)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：snapshot
- **主要调用**：`restore`、`keys`、`assign`


<a id="fn-5"></a>
### `restore`

- **定义**：`restore(snap)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:93`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L93)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `snap` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：restore
- **主要调用**：`keys`、`assign`


<a id="fn-6"></a>
### `fire`

- **定义**：`fire(topic, payload)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:101`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L101)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `topic` | `动态（JS）` | — | 参数 | 是 | — |
  | `payload` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：fire
- **主要调用**：`get`、`fn`、`error`


<a id="fn-7"></a>
### `on`

- **定义**：`on(topic, fn)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:112`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L112)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `topic` | `动态（JS）` | — | 参数 | 是 | — |
  | `fn` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => topics.get(topic)?.delete(fn)`
- **作用**：on（返回 `() => topics.get(topic)?.delete(fn)`）
- **主要调用**：`has`、`set`、`Set`、`get`、`add`、`delete`


<a id="fn-8"></a>
### `ensurePositions`

- **定义**：`ensurePositions()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:117`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L117)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：ensure Positions
- **主要调用**：`forEach`、`floor`


<a id="fn-9"></a>
### `fixSelection`

- **定义**：`fixSelection()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:124`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L124)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：fix Selection
- **主要调用**：`some`


<a id="fn-10"></a>
### `commit`

- **定义**：`commit(mutator, label = '修改')`
- **定义位置**：`platform/web/workbench/js/views/editor.js:131`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L131)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mutator` | `动态（JS）` | — | 参数 | 是 | — |
  | `label` | `动态（JS）` | `'修改'` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------ 修改入口
- **主要调用**：`snapshot`、`mutator`、`restore`、`push`、`shift`、`ensurePositions`、`fixSelection`、`fire`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 修改入口
```
</details>


<a id="fn-11"></a>
### `undo`

- **定义**：`undo()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:148`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L148)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | item.label`
- **作用**：undo（返回 `null`）
- **主要调用**：`pop`、`push`、`snapshot`、`restore`、`fixSelection`、`fire`


<a id="fn-12"></a>
### `redo`

- **定义**：`redo()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:160`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L160)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | item.label`
- **作用**：redo（返回 `null`）
- **主要调用**：`pop`、`push`、`snapshot`、`restore`、`fixSelection`、`fire`


<a id="fn-13"></a>
### `beginGesture`

- **定义**：`beginGesture()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:174`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L174)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：连续手势（拖动、键盘微移）：beginGesture 记快照，endGesture 收尾入撤销栈。
- **主要调用**：`snapshot`

<details><summary>docstring / 说明原文</summary>

```text
连续手势（拖动、键盘微移）：beginGesture 记快照，endGesture 收尾入撤销栈。
```
</details>


<a id="fn-14"></a>
### `endGesture`

- **定义**：`endGesture(label = '移动节点')`
- **定义位置**：`platform/web/workbench/js/views/editor.js:177`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L177)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `label` | `动态（JS）` | `'移动节点'` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：end Gesture（返回 `false`）
- **主要调用**：`stringify`、`push`、`shift`、`fire`


<a id="fn-15"></a>
### `nodeById`

- **定义**：`nodeById(nodeId)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:192`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L192)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `nodeId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `(flow.nodes || []).find((n) => n.id === nodeId) || null`
- **作用**：------------------------------------------------------------ 节点操作
- **主要调用**：`find`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 节点操作
```
</details>


<a id="fn-16"></a>
### `select`

- **定义**：`select(nodeId)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:195`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L195)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `nodeId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：选择
- **主要调用**：`nodeById`、`fire`


<a id="fn-17"></a>
### `uniqueId`

- **定义**：`uniqueId(prefix)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:201`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L201)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `prefix` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `prefix + n`
- **作用**：unique Id（返回 `prefix + n`）
- **主要调用**：`Set`、`map`、`has`


<a id="fn-18"></a>
### `addNode`

- **定义**：`addNode(type = 'agent_stage', pos = null)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:207`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L207)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `type` | `动态（JS）` | `'agent_stage'` | 参数 | 否 | — |
  | `pos` | `动态（JS）` | `null` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `nodeId`
- **作用**：add Node（返回 `nodeId`）
- **主要调用**：`uniqueId`、`commit`、`filter`、`String`、`startsWith`、`defaultNodeForType`、`push`、`find`、`includes`、`floor`、`fire`


<a id="fn-19"></a>
### `deleteNodes`

- **定义**：`deleteNodes(ids)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:228`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L228)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ids` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：删除 Nodes
- **主要调用**：`Set`、`commit`、`filter`、`has`、`forEach`、`split`、`isArray`、`String`、`fixSelection`、`fire`


<a id="fn-20"></a>
### `prefix`

- **定义**：`prefix(nodeId)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:233`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L233)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `nodeId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：prefix
- **主要调用**：`forEach`、`has`、`split`、`isArray`、`filter`、`String`


<a id="fn-21"></a>
### `duplicateNodes`

- **定义**：`duplicateNodes(ids)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:261`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L261)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ids` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `created`
- **作用**：duplicate Nodes（返回 `created`）
- **主要调用**：`commit`、`Set`、`map`、`Map`、`find`、`has`、`add`、`set`、`clone`、`forEach`、`String`、`replace`


<a id="fn-22"></a>
### `renameNodeId`

- **定义**：`renameNodeId(oldId, newId)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:312`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L312)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `oldId` | `动态（JS）` | — | 参数 | 是 | — |
  | `newId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：rename Node Id（返回 `false`）
- **主要调用**：`String`、`trim`、`nodeById`、`Error`、`commit`、`forEach`、`startsWith`、`slice`、`isArray`、`map`、`fire`


<a id="fn-23"></a>
### `connect`

- **定义**：`connect(inputNodeId, inputPortId, sourceRef)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:350`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L350)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `inputNodeId` | `动态（JS）` | — | 参数 | 是 | — |
  | `inputPortId` | `动态（JS）` | — | 参数 | 是 | — |
  | `sourceRef` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：connect（返回 `false`）
- **主要调用**：`nodeById`、`find`、`commit`


<a id="fn-24"></a>
### `adopt`

- **定义**：`adopt(res)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:365`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L365)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `res` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：------------------------------------------------------------ 落盘 采纳服务端详情。flow / files / meta / positions 一律保持对象身份（外部持有引用）， 响应缺少某一段时保留本地内容，避免一次不完整的响应把画布清空。
- **主要调用**：`keys`、`assign`、`ensurePositions`、`fixSelection`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 落盘 采纳服务端详情。flow / files / meta / positions 一律保持对象身份（外部持有引用）， 响应缺少某一段时保留本地内容，避免一次不完整的响应把画布清空。
```
</details>


<a id="fn-25"></a>
### `save`

- **定义**：`save(opts = {})`
- **定义位置**：`platform/web/workbench/js/views/editor.js:392`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L392)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `run`
- **作用**：保存串行化：并发保存按顺序落盘，后一次总是携带最新内容。
- **主要调用**：`then`、`doSave`

<details><summary>docstring / 说明原文</summary>

```text
保存串行化：并发保存按顺序落盘，后一次总是携带最新内容。
```
</details>


<a id="fn-26"></a>
### `doSave`

- **定义**：`async doSave(opts)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:397`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L397)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `opts` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `res`
- **作用**：do 保存（返回 `res`）
- **主要调用**：`clone`、`busy`、`put`、`encodeURIComponent`、`adopt`、`fire`、`toast`


<a id="fn-27"></a>
### `validate`

- **定义**：`async validate()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:430`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L430)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `res`
- **作用**：validate（返回 `res`）
- **主要调用**：`isDirty`、`save`、`post`、`encodeURIComponent`、`fire`、`toast`


<a id="fn-28"></a>
### `exportPkg`

- **定义**：`exportPkg()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:439`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L439)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `new Promise((resolve) => {`
- **作用**：export Pkg（返回 `new Promise((resolve) => {`）
- **主要调用**：`Promise`、`openModal`、`callout`、`async`、`querySelector`、`trim`、`isDirty`、`save`、`post`、`encodeURIComponent`、`toast`、`openDrawer`


<a id="fn-29"></a>
### `duplicate`

- **定义**：`async duplicate()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:494`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L494)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `res`
- **作用**：duplicate（返回 `res`）
- **主要调用**：`isDirty`、`save`、`post`、`encodeURIComponent`、`toast`


<a id="fn-30"></a>
### `remove`

- **定义**：`async remove()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:500`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L500)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：remove
- **主要调用**：`del`、`encodeURIComponent`


<a id="fn-31"></a>
### `openRolesModal`

- **定义**：`openRolesModal()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:506`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L506)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------ 角色
- **主要调用**：`createElement`、`entries`、`String`、`callout`、`map`、`icon`、`includes`、`render`、`acts`、`querySelector`、`trim`、`toast`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 角色
```
</details>


<a id="fn-32"></a>
### `render`

- **定义**：`render()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:508`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L508)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染
- **主要调用**：`entries`、`String`、`callout`、`map`、`icon`、`includes`


<a id="fn-33"></a>
### `openFileEditor`

- **定义**：`openFileEditor(path, label)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:581`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L581)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `动态（JS）` | — | 参数 | 是 | — |
  | `label` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------ 包内文件
- **主要调用**：`openModal`、`querySelector`、`commit`、`toast`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 包内文件
```
</details>


<a id="fn-34"></a>
### `chooseBinding`

- **定义**：`chooseBinding()`
- **定义位置**：`platform/web/workbench/js/views/editor.js:614`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L614)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `exact.id | covering.id | bindings[0] ? bindings[0].id : null`
- **作用**：------------------------------------------------------------ 绑定
- **主要调用**：`keys`、`every`、`find`、`hasAll`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 绑定
```
</details>


<a id="fn-35"></a>
### `hasAll`

- **定义**：`hasAll(b)`
- **定义位置**：`platform/web/workbench/js/views/editor.js:616`（[查看源码](../../../../../../../../platform/web/workbench/js/views/editor.js#L616)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `b` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `exact.id | covering.id | bindings[0] ? bindings[0].id : null`
- **作用**：has All（返回 `exact.id`）
- **主要调用**：`find`、`hasAll`
