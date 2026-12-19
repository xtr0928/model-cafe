# `platform/web/workbench/js/views/inspector.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/inspector.js) · 行数 2055 · 类 0 · 函数/方法 50

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/inspector.js`
- **语言/类型**：javascript
- **行数**：2055
- **模块用途**：节点属性面板：工作流级信息 + 五种节点类型的字段编辑。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
节点属性面板：工作流级信息 + 五种节点类型的字段编辑。
所有修改都走 editor.commit（可撤销、可标脏）；文本输入按编辑会话防抖提交（一次会话一次 commit），
失焦 / 换节点 / ⌘S / ⌘Enter / cleanup 时立即 flush；只有结构变化 / 外部变更才重渲染，并在重渲染前后保留焦点与光标。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `computedVars`

- **定义**：`computedVars(template)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:34`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L34)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `template` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | Array.from(out).sort()`
- **作用**：computed Vars（返回 `''`）
- **主要调用**：`Set`、`String`、`replace`、`add`、`from`、`sort`


<a id="fn-1"></a>
### `varsHtml`

- **定义**：`varsHtml(vars)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:43`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `vars` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<span class="faint">无模板变量</span>` | vars.map((v) => html`<span class="chip mono insp-var-chip">${v}</span>`)`
- **作用**：vars Html（返回 `html`<span class="faint">无模板变量</span>``）
- **主要调用**：`map`


<a id="fn-2"></a>
### `ensureNodeTypeDefaults`

- **定义**：`ensureNodeTypeDefaults(node, flow)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:48`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |
  | `flow` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：ensure Node Type Defaults
- **主要调用**：`isArray`、`keys`、`slice`、`some`


<a id="fn-3"></a>
### `unlinkNoteNode`

- **定义**：`unlinkNoteNode(note, flow)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:93`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L93)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `note` | `动态（JS）` | — | 参数 | 是 | — |
  | `flow` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：unlink Note Node
- **主要调用**：`forEach`、`isArray`、`filter`


<a id="fn-4"></a>
### `syncNoteTargetLink`

- **定义**：`syncNoteTargetLink(note, flow, oldTarget)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:101`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L101)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `note` | `动态（JS）` | — | 参数 | 是 | — |
  | `flow` | `动态（JS）` | — | 参数 | 是 | — |
  | `oldTarget` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步 Note Target Link
- **主要调用**：`find`、`isArray`、`filter`、`includes`、`push`


<a id="fn-5"></a>
### `clearPortRefs`

- **定义**：`clearPortRefs(flow, nodeId, portId)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:121`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L121)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | `动态（JS）` | — | 参数 | 是 | — |
  | `nodeId` | `动态（JS）` | — | 参数 | 是 | — |
  | `portId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：清掉指向某个节点端口（portId 为空表示整个节点）的悬空引用。
- **主要调用**：`forEach`、`startsWith`、`isArray`、`filter`、`String`

<details><summary>docstring / 说明原文</summary>

```text
清掉指向某个节点端口（portId 为空表示整个节点）的悬空引用。
```
</details>


<a id="fn-6"></a>
### `renamePortRefs`

- **定义**：`renamePortRefs(flow, nodeId, oldPortId, newPortId)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:140`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L140)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | `动态（JS）` | — | 参数 | 是 | — |
  | `nodeId` | `动态（JS）` | — | 参数 | 是 | — |
  | `oldPortId` | `动态（JS）` | — | 参数 | 是 | — |
  | `newPortId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `r | newRef | newRef + r.slice(oldRef.length)`
- **作用**：rename Port Refs（返回 `r`）
- **主要调用**：`startsWith`、`slice`、`forEach`、`swap`、`isArray`、`map`


<a id="fn-7"></a>
### `swap`

- **定义**：`swap(r)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:144`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L144)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `r` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `r | newRef | newRef + r.slice(oldRef.length)`
- **作用**：引用格式是两段「节点ID.端口ID」，也可能带更深后缀；精确匹配与带点前缀都要替换。
- **主要调用**：`startsWith`、`slice`

<details><summary>docstring / 说明原文</summary>

```text
引用格式是两段「节点ID.端口ID」，也可能带更深后缀；精确匹配与带点前缀都要替换。
```
</details>


<a id="fn-8"></a>
### `findNodeIdInText`

- **定义**：`findNodeIdInText(flow, text)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:164`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L164)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | `动态（JS）` | — | 参数 | 是 | — |
  | `text` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `ids.find((id) => msg.includes(id)) || ''`
- **作用**：find Node Id In Text（返回 `ids.find((id) => msg.includes(id)) || ''`）
- **主要调用**：`String`、`map`、`filter`、`sort`、`find`、`includes`


<a id="fn-9"></a>
### `condKindOf`

- **定义**：`condKindOf(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:171`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L171)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'always' | 'never' | 'structured'`
- **作用**：cond Kind Of（返回 `'always'`）


<a id="fn-10"></a>
### `mountInspector`

- **定义**：`mountInspector(container, editor)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:177`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L177)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `container` | `动态（JS）` | — | 参数 | 是 | — |
  | `editor` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | out | false | true | nodeId`
- **作用**：挂载 Inspector（返回 `null`）
- **主要调用**：`captureFocus`、`contains`、`restoreFocus`、`querySelector`、`focus`、`setSelectionRange`、`render`、`node`、`setHtml`、`workflowHtml`、`nodeHtml`、`updateInPlace`


<a id="fn-11"></a>
### `captureFocus`

- **定义**：`captureFocus()`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:180`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L180)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | out`
- **作用**：capture 聚焦（返回 `null`）
- **主要调用**：`contains`


<a id="fn-12"></a>
### `restoreFocus`

- **定义**：`restoreFocus(snap)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:197`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L197)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `snap` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：restore 聚焦
- **主要调用**：`querySelector`、`focus`、`setSelectionRange`


<a id="fn-13"></a>
### `render`

- **定义**：`render()`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:211`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L211)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染
- **主要调用**：`captureFocus`、`node`、`contains`、`setHtml`、`workflowHtml`、`querySelector`、`focus`、`nodeHtml`、`restoreFocus`


<a id="fn-14"></a>
### `updateInPlace`

- **定义**：`updateInPlace(selector, content)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:235`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L235)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `selector` | `动态（JS）` | — | 参数 | 是 | — |
  | `content` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：只重绘节点区（不整个替换），用于稳定的局部更新。
- **主要调用**：`querySelector`、`setHtml`

<details><summary>docstring / 说明原文</summary>

```text
只重绘节点区（不整个替换），用于稳定的局部更新。
```
</details>


<a id="fn-15"></a>
### `mutate`

- **定义**：`mutate(label, mutator, opts = {})`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:240`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L240)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `label` | `动态（JS）` | — | 参数 | 是 | — |
  | `mutator` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：mutate（返回 `false`）
- **主要调用**：`commit`、`toast`、`String`、`render`


<a id="fn-16"></a>
### `updateTitleDom`

- **定义**：`updateTitleDom(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:255`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L255)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Title Dom
- **主要调用**：`querySelector`


<a id="fn-17"></a>
### `workflowHtml`

- **定义**：`workflowHtml()`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:261`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L261)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `nodeId | html``
- **作用**：------------------------------------------------------------ 工作流级信息
- **主要调用**：`entries`、`forEach`、`filter`、`includes`、`some`、`String`、`toUpperCase`、`findNodeIdInText`、`icon`、`stateBadge`、`fmtRelative`、`kv`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 工作流级信息
```
</details>


<a id="fn-18"></a>
### `findingRow`

- **定义**：`findingRow(f)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:280`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L280)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `f` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `nodeId`
- **作用**：finding Row（返回 `nodeId`）
- **主要调用**：`String`、`toUpperCase`、`findNodeIdInText`、`icon`


<a id="fn-19"></a>
### `tabsFor`

- **定义**：`tabsFor(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:407`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L407)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `list`
- **作用**：------------------------------------------------------------ 节点属性
- **主要调用**：`push`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 节点属性
```
</details>


<a id="fn-20"></a>
### `nodeHtml`

- **定义**：`nodeHtml(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:426`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L426)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：node Html（返回 `html``）
- **主要调用**：`tabsFor`、`some`、`icon`、`tabs`、`tabBody`


<a id="fn-21"></a>
### `tabBody`

- **定义**：`tabBody(node, type)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:446`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L446)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |
  | `type` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `basicTab(node, type) | promptTab(node) | portsTab(node) | relationsTab(node) | poolParamsTab(node)`
- **作用**：tab Body（返回 `basicTab(node, type)`）
- **主要调用**：`basicTab`、`promptTab`、`portsTab`、`relationsTab`、`poolParamsTab`、`validatorSchemaTab`、`noteCondTab`


<a id="fn-22"></a>
### `deletePanel`

- **定义**：`deletePanel(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:457`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L457)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：删除 Panel（返回 `html``）
- **主要调用**：`icon`


<a id="fn-23"></a>
### `basicTab`

- **定义**：`basicTab(node, type)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:465`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L465)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |
  | `type` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：basic Tab（返回 `html``）
- **主要调用**：`keys`、`isArray`、`map`、`icon`、`roleBinding`、`badge`、`kv`、`callout`、`join`、`filter`、`includes`


<a id="fn-24"></a>
### `noteModeOf`

- **定义**：`noteModeOf(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:676`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L676)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `node.note_mode || (node.target ? 'inject_prompt' : (node.attached_to ? 'attach' : 'floating'))`
- **作用**：note Mode Of（返回 `node.note_mode || (node.target ? 'inject_prompt'`）


<a id="fn-25"></a>
### `promptTab`

- **定义**：`promptTab(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:680`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L680)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：prompt Tab（返回 `html``）
- **主要调用**：`computedVars`、`varsHtml`、`icon`


<a id="fn-26"></a>
### `relationsTab`

- **定义**：`relationsTab(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:717`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L717)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：relations Tab（返回 `html``）
- **主要调用**：`join`、`kv`、`deletePanel`


<a id="fn-27"></a>
### `poolParamsTab`

- **定义**：`poolParamsTab(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:742`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L742)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：pool Params Tab（返回 `html``）
- **主要调用**：`deletePanel`


<a id="fn-28"></a>
### `validatorSchemaTab`

- **定义**：`validatorSchemaTab(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:772`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L772)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：validator Schema Tab（返回 `html``）
- **主要调用**：`map`、`filter`、`callout`、`stringify`、`deletePanel`


<a id="fn-29"></a>
### `noteCondTab`

- **定义**：`noteCondTab(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:813`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L813)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：note Cond Tab（返回 `html``）
- **主要调用**：`noteModeOf`、`condKindOf`、`filter`、`stringify`、`callout`、`map`、`icon`、`deletePanel`


<a id="fn-30"></a>
### `outputRefs`

- **定义**：`outputRefs(flow, node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:855`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L855)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | `动态（JS）` | — | 参数 | 是 | — |
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `refs`
- **作用**：------------------------------------------------------------ 端口编辑
- **主要调用**：`forEach`、`push`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 端口编辑
```
</details>


<a id="fn-31"></a>
### `portsTab`

- **定义**：`portsTab(node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:866`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L866)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：ports Tab（返回 `html``）
- **主要调用**：`isArray`、`outputRefs`、`Set`、`map`、`icon`、`has`、`deletePanel`


<a id="fn-32"></a>
### `readIntInput`

- **定义**：`readIntInput(el, { min, max, allowEmpty, fallback, label })`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:979`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L979)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `{ min` | `动态（JS）` | — | 参数 | 是 | — |
  | `max` | `动态（JS）` | — | 参数 | 是 | — |
  | `allowEmpty` | `动态（JS）` | — | 参数 | 是 | — |
  | `fallback` | `动态（JS）` | — | 参数 | 是 | — |
  | `label }` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ ok: false } | { ok: true, value: null } | { ok: true, value: n }`
- **作用**：------------------------------------------------------------ 事件处理 校验整数输入：非法时 toast 并把输入框恢复为当前 flow 里的值，不提交。
- **主要调用**：`String`、`toast`、`restore`、`trim`、`Number`、`isFinite`、`isInteger`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 事件处理 校验整数输入：非法时 toast 并把输入框恢复为当前 flow 里的值，不提交。
```
</details>


<a id="fn-33"></a>
### `restore`

- **定义**：`restore()`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:980`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L980)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：restore
- **主要调用**：`String`


<a id="fn-34"></a>
### `refreshBindings`

- **定义**：`async refreshBindings(bindingId)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1005`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1005)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `bindingId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：刷新 Bindings
- **主要调用**：`get`、`isArray`、`Error`、`toast`、`setBindingId`、`error`


<a id="fn-35"></a>
### `setJsonHint`

- **定义**：`setJsonHint(selector, text, ok)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1025`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1025)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `selector` | `动态（JS）` | — | 参数 | 是 | — |
  | `text` | `动态（JS）` | — | 参数 | 是 | — |
  | `ok` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：set Json Hint
- **主要调用**：`updateInPlace`


<a id="fn-36"></a>
### `nodeOf`

- **定义**：`nodeOf(id)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1309`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1309)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `(editor.flow.nodes || []).find((x) => x.id === id) || null`
- **作用**：node Of（返回 `(editor.flow.nodes || []).find((x) => x.id === i`）
- **主要调用**：`find`


<a id="fn-37"></a>
### `handlePortInput`

- **定义**：`handlePortInput(el, nodeId)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1510`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1510)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `nodeId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：处理 Port Input
- **主要调用**：`nodeOf`、`node`、`Number`、`isNaN`、`mutate`


<a id="fn-38"></a>
### `previewTextField`

- **定义**：`previewTextField(el)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1760`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1760)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：preview Text Field
- **主要调用**：`node`、`updateTitleDom`、`updateInPlace`、`varsHtml`、`computedVars`


<a id="fn-39"></a>
### `fieldCurrentValue`

- **定义**：`fieldCurrentValue(el, node)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1770`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1770)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `p && p[el.dataset.k] != null ? String(p[el.dataset.k]) : '' | node.title || '' | node.role || '' | (node.prompt && node.prompt.template) || '' | (node.prompt && node.prompt.system_file) || ''`
- **作用**：field Current Value（返回 `p && p[el.dataset.k] != null ? String(p[el.datas`）
- **主要调用**：`Number`、`String`、`join`


<a id="fn-40"></a>
### `scheduleTextSession`

- **定义**：`scheduleTextSession(el)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1795`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1795)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：schedule Text Session
- **主要调用**：`node`、`flushTextSession`、`clearTimeout`、`setTimeout`


<a id="fn-41"></a>
### `cancelTextSession`

- **定义**：`cancelTextSession()`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1815`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1815)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：cancel Text Session
- **主要调用**：`clearTimeout`


<a id="fn-42"></a>
### `flushTextSession`

- **定义**：`flushTextSession()`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1821`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1821)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：flush Text Session
- **主要调用**：`clearTimeout`、`nodeOf`、`fieldCurrentValue`、`has`、`trim`、`handlePortInput`、`fn`


<a id="fn-43"></a>
### `onWindowKeyDown`

- **定义**：`onWindowKeyDown(ev)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1851`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1851)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Window Key Down
- **主要调用**：`String`、`toLowerCase`、`flushTextSession`


<a id="fn-44"></a>
### `onInput`

- **定义**：`onInput(el)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1858`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1858)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：listen() 的回调约定是 (el, ev)：这里直接拿元素，不要再去 ev.target 上找。
- **主要调用**：`contains`、`scheduleTextSession`、`trim`、`setJsonHint`、`parse`、`isArray`、`has`、`previewTextField`、`fn`

<details><summary>docstring / 说明原文</summary>

```text
listen() 的回调约定是 (el, ev)：这里直接拿元素，不要再去 ev.target 上找。
```
</details>


<a id="fn-45"></a>
### `onChange`

- **定义**：`onChange(el)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:1909`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L1909)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Change
- **主要调用**：`contains`、`flushTextSession`、`render`、`node`、`Number`、`mutate`、`nodeOf`、`trim`、`some`、`toast`、`renamePortRefs`、`fn`


<a id="fn-46"></a>
### `onEditorChange`

- **定义**：`onEditorChange(payload)`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:2000`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L2000)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `payload` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Editor Change
- **主要调用**：`cancelTextSession`、`render`


<a id="fn-47"></a>
### `onEditorSelect`

- **定义**：`onEditorSelect()`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:2007`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L2007)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Editor 选择
- **主要调用**：`flushTextSession`、`render`


<a id="fn-48"></a>
### `onEditorSaved`

- **定义**：`onEditorSaved()`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:2017`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L2017)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Editor Saved
- **主要调用**：`render`


<a id="fn-49"></a>
### `onEditorBinding`

- **定义**：`onEditorBinding()`
- **定义位置**：`platform/web/workbench/js/views/inspector.js:2021`（[查看源码](../../../../../../../../platform/web/workbench/js/views/inspector.js#L2021)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Editor Binding
- **主要调用**：`render`
