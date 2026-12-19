# `platform/web/workbench/js/views/canvas.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/views/canvas.js) · 行数 1130 · 类 0 · 函数/方法 51

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/views/canvas.js`
- **语言/类型**：javascript
- **行数**：1130
- **模块用途**：画布 v2：滚轮平移、⌘/Ctrl+滚轮缩放、拖空白处平移、Shift+拖框选、端口拖线、撤销重做、

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
画布 v2：滚轮平移、⌘/Ctrl+滚轮缩放、拖空白处平移、Shift+拖框选、端口拖线、撤销重做、
复制粘贴、方向键微移、网格吸附、小地图、适应窗口、按依赖自动排布。
所有修改都经 editor 提交，因此全部可撤销。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `clamp`

- **定义**：`clamp(value, lo, hi)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:29`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L29)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |
  | `lo` | `动态（JS）` | — | 参数 | 是 | — |
  | `hi` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：clamp
- **主要调用**：`round`、`parse`、`stringify`、`pathD`、`max`、`abs`


<a id="fn-1"></a>
### `snapTo`

- **定义**：`snapTo(value)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:30`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L30)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：snap To
- **主要调用**：`parse`、`stringify`、`pathD`、`max`、`abs`


<a id="fn-2"></a>
### `clone`

- **定义**：`clone(value)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:31`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L31)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：clone
- **主要调用**：`pathD`、`max`、`abs`


<a id="fn-3"></a>
### `pathD`

- **定义**：`pathD(a, b)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:33`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L33)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `a` | `动态（JS）` | — | 参数 | 是 | — |
  | `b` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：path D
- **主要调用**：`max`、`abs`


<a id="fn-4"></a>
### `mountCanvas`

- **定义**：`mountCanvas(container, editor, opts = {})`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:38`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `container` | `动态（JS）` | — | 参数 | 是 | — |
  | `editor` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `fn | map`
- **作用**：挂载 Canvas（返回 `fn`）
- **主要调用**：`push`、`String`、`icon`、`querySelector`、`Set`、`Map`、`select`、`issueMap`、`nodes`、`map`、`toUpperCase`、`mentionsId`


<a id="fn-5"></a>
### `track`

- **定义**：`track(fn)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:41`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L41)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fn` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `fn`
- **作用**：track（返回 `fn`）
- **主要调用**：`push`


<a id="fn-6"></a>
### `selectFromCanvas`

- **定义**：`selectFromCanvas(id)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:123`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L123)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：选择 From Canvas
- **主要调用**：`select`


<a id="fn-7"></a>
### `issueMap`

- **定义**：`issueMap()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:133`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L133)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `map`
- **作用**：------------------------------------------------------------ 渲染
- **主要调用**：`Map`、`nodes`、`map`、`String`、`toUpperCase`、`mentionsId`、`has`、`set`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 渲染
```
</details>


<a id="fn-8"></a>
### `nodeTags`

- **定义**：`nodeTags(node)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:149`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L149)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `tags`
- **作用**：node Tags（返回 `tags`）
- **主要调用**：`push`、`roleBinding`


<a id="fn-9"></a>
### `portHtml`

- **定义**：`portHtml(node, dir, port, linkedOut)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:174`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L174)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |
  | `dir` | `动态（JS）` | — | 参数 | 是 | — |
  | `port` | `动态（JS）` | — | 参数 | 是 | — |
  | `linkedOut` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：port Html（返回 `html``）
- **主要调用**：`has`


<a id="fn-10"></a>
### `nodeHtml`

- **定义**：`nodeHtml(node, linkedOut, issue)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:189`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L189)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `动态（JS）` | — | 参数 | 是 | — |
  | `linkedOut` | `动态（JS）` | — | 参数 | 是 | — |
  | `issue` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：node Html（返回 `html``）
- **主要调用**：`get`、`nodeTags`、`has`、`icon`、`map`、`portHtml`


<a id="fn-11"></a>
### `edgeItems`

- **定义**：`edgeItems()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:222`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L222)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `out`
- **作用**：edge Items（返回 `out`）
- **主要调用**：`nodes`、`String`、`push`


<a id="fn-12"></a>
### `refItems`

- **定义**：`refItems()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:234`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L234)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `out`
- **作用**：ref Items（返回 `out`）
- **主要调用**：`nodes`、`nodeById`、`push`、`String`、`split`


<a id="fn-13"></a>
### `renderNodes`

- **定义**：`renderNodes()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:251`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L251)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Nodes
- **主要调用**：`nodes`、`Set`、`map`、`has`、`delete`、`edgeItems`、`some`、`add`、`String`、`issueMap`、`nodeHtml`、`get`


<a id="fn-14"></a>
### `portPoint`

- **定义**：`portPoint(nodeId, dir, portId)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:276`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L276)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `nodeId` | `动态（JS）` | — | 参数 | 是 | — |
  | `dir` | `动态（JS）` | — | 参数 | 是 | — |
  | `portId` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null`
- **作用**：port Point（返回 `null`）
- **主要调用**：`get`、`getBoundingClientRect`


<a id="fn-15"></a>
### `nodeBox`

- **定义**：`nodeBox(id)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:283`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L283)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ x: p.x, y: p.y, w: s.w, h: s.h }`
- **作用**：node Box（返回 `{ x: p.x, y: p.y, w: s.w, h: s.h }`）
- **主要调用**：`get`


<a id="fn-16"></a>
### `drawEdges`

- **定义**：`drawEdges()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:289`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L289)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：draw Edges
- **主要调用**：`getBoundingClientRect`、`edgeItems`、`lastIndexOf`、`slice`、`portPoint`、`pathD`、`esc`、`url`、`refItems`、`nodeBox`、`min`


<a id="fn-17"></a>
### `syncSelection`

- **定义**：`syncSelection()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:317`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L317)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：同步 Selection
- **主要调用**：`querySelectorAll`、`toggle`、`has`、`updateMini`


<a id="fn-18"></a>
### `applyView`

- **定义**：`applyView()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:326`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L326)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------ 视图变换
- **主要调用**：`translate`、`scale`、`getBoundingClientRect`、`round`、`updateMiniViewport`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 视图变换
```
</details>


<a id="fn-19"></a>
### `zoomAt`

- **定义**：`zoomAt(clientX, clientY, next)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:337`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L337)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `clientX` | `动态（JS）` | — | 参数 | 是 | — |
  | `clientY` | `动态（JS）` | — | 参数 | 是 | — |
  | `next` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：zoom At
- **主要调用**：`clamp`、`getBoundingClientRect`、`applyView`


<a id="fn-20"></a>
### `zoomBy`

- **定义**：`zoomBy(factor)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:350`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L350)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `factor` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：zoom By
- **主要调用**：`getBoundingClientRect`、`zoomAt`


<a id="fn-21"></a>
### `bounds`

- **定义**：`bounds()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:355`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L355)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | { x: x0, y: y0, w: Math.max(1, x1 - x0), h: Math.max(1, y1 - y0) }`
- **作用**：bounds（返回 `null`）
- **主要调用**：`nodes`、`nodeBox`、`min`、`max`


<a id="fn-22"></a>
### `fitView`

- **定义**：`fitView(pad = 56)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:372`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L372)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pad` | `动态（JS）` | `56` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：fit View
- **主要调用**：`getBoundingClientRect`、`bounds`、`applyView`、`clamp`、`min`


<a id="fn-23"></a>
### `focusNode`

- **定义**：`focusNode(id)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:390`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L390)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：聚焦 Node
- **主要调用**：`getBoundingClientRect`、`nodeBox`、`applyView`


<a id="fn-24"></a>
### `updateMini`

- **定义**：`updateMini()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:414`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L414)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------ 小地图
- **主要调用**：`bounds`、`min`、`round`、`nodes`、`nodeBox`、`get`、`has`、`max`、`updateMiniViewport`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 小地图
```
</details>


<a id="fn-25"></a>
### `updateMiniViewport`

- **定义**：`updateMiniViewport()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:437`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L437)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Mini Viewport
- **主要调用**：`getBoundingClientRect`、`round`


<a id="fn-26"></a>
### `miniJump`

- **定义**：`miniJump(ev)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:450`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L450)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：mini Jump
- **主要调用**：`getBoundingClientRect`、`applyView`


<a id="fn-27"></a>
### `addNode`

- **定义**：`addNode(type, worldPos)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:462`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L462)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `type` | `动态（JS）` | — | 参数 | 是 | — |
  | `worldPos` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `id`
- **作用**：------------------------------------------------------------ 编辑动作
- **主要调用**：`getBoundingClientRect`、`addNode`、`snapTo`、`clear`、`add`、`syncSelection`、`focusNode`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 编辑动作
```
</details>


<a id="fn-28"></a>
### `openAddMenu`

- **定义**：`openAddMenu(worldPos)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:476`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L476)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `worldPos` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Add Menu
- **主要调用**：`openModal`、`map`、`icon`、`acts`、`close`、`addNode`


<a id="fn-29"></a>
### `deleteSelection`

- **定义**：`deleteSelection()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:502`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L502)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：删除 Selection
- **主要调用**：`connect`、`drawEdges`、`clear`、`deleteNodes`、`toast`


<a id="fn-30"></a>
### `duplicateSelection`

- **定义**：`duplicateSelection()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:517`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L517)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：duplicate Selection
- **主要调用**：`duplicateNodes`、`clear`、`add`、`syncSelection`


<a id="fn-31"></a>
### `copySelection`

- **定义**：`copySelection()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:526`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L526)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：复制 Selection
- **主要调用**：`map`、`nodeById`、`filter`、`clone`、`toast`


<a id="fn-32"></a>
### `pasteClipboard`

- **定义**：`pasteClipboard()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:537`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L537)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：paste Clipboard
- **主要调用**：`commit`、`Set`、`map`、`Map`、`has`、`add`、`set`、`clone`、`forEach`、`String`、`replace`、`isArray`


<a id="fn-33"></a>
### `nudge`

- **定义**：`nudge(dx, dy)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:601`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L601)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `dx` | `动态（JS）` | — | 参数 | 是 | — |
  | `dy` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：nudge
- **主要调用**：`onPointerUp`、`beginGesture`、`setNodePosition`、`get`、`drawEdges`、`updateMini`、`endGesture`


<a id="fn-34"></a>
### `cycle`

- **定义**：`cycle(step)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:623`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L623)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `step` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：cycle
- **主要调用**：`nodes`、`findIndex`、`clear`、`add`、`selectFromCanvas`、`syncSelection`、`focusNode`


<a id="fn-35"></a>
### `autoLayout`

- **定义**：`autoLayout()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:638`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L638)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `depth.get(id) | 0 | value`
- **作用**：auto Layout（返回 `depth.get(id)`）
- **主要调用**：`nodes`、`Map`、`map`、`Set`、`has`、`get`、`add`、`of`、`String`、`split`、`max`、`depthOf`


<a id="fn-36"></a>
### `depthOf`

- **定义**：`depthOf(id)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:644`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L644)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `depth.get(id) | 0 | value`
- **作用**：depth Of（返回 `depth.get(id)`）
- **主要调用**：`has`、`get`、`add`、`of`、`String`、`split`、`max`、`depthOf`、`delete`、`set`


<a id="fn-37"></a>
### `setHover`

- **定义**：`setHover(el)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:681`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L681)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------ 指针交互
- **主要调用**：`remove`、`add`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 指针交互
```
</details>


<a id="fn-38"></a>
### `compatible`

- **定义**：`compatible(from, portEl)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:688`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L688)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `from` | `动态（JS）` | — | 参数 | 是 | — |
  | `portEl` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：compatible（返回 `false`）


<a id="fn-39"></a>
### `onPointerDown`

- **定义**：`onPointerDown(ev)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:696`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L696)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Pointer Down
- **主要调用**：`closest`、`preventDefault`、`focus`、`add`、`portPoint`、`setAttribute`、`pathD`、`edgeItems`、`find`、`drawEdges`、`has`、`delete`


<a id="fn-40"></a>
### `onPointerMove`

- **定义**：`onPointerMove(ev)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:768`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L768)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Pointer Move
- **主要调用**：`hypot`、`applyView`、`keys`、`snapTo`、`round`、`setNodePosition`、`get`、`drawEdges`、`updateMini`、`getBoundingClientRect`、`setAttribute`、`pathD`


<a id="fn-41"></a>
### `finishConnect`

- **定义**：`finishConnect(from, targetEl)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:826`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L826)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `from` | `动态（JS）` | — | 参数 | 是 | — |
  | `targetEl` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：finish Connect
- **主要调用**：`toast`、`nodeById`、`find`、`connect`


<a id="fn-42"></a>
### `onPointerUp`

- **定义**：`onPointerUp()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:845`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L845)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Pointer Up
- **主要调用**：`remove`、`clear`、`selectFromCanvas`、`syncSelection`、`drawEdges`、`querySelectorAll`、`endGesture`、`finishConnect`、`min`、`max`、`nodes`、`nodeBox`


<a id="fn-43"></a>
### `cancelGesture`

- **定义**：`cancelGesture()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:886`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L886)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：cancel Gesture（返回 `false`）
- **主要调用**：`remove`、`syncSelection`、`keys`、`setNodePosition`、`get`、`querySelectorAll`、`drawEdges`、`endGesture`


<a id="fn-44"></a>
### `onWheel`

- **定义**：`onWheel(ev)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:913`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L913)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Wheel
- **主要调用**：`preventDefault`、`zoomAt`、`exp`、`applyView`


<a id="fn-45"></a>
### `onPointerCancel`

- **定义**：`onPointerCancel()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:926`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L926)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：------------------------------------------------------------ 绑定 指针被系统打断（pointercancel）或窗口失焦时收尾手势，否则拖动会卡在半路。
- **主要调用**：`cancelGesture`

<details><summary>docstring / 说明原文</summary>

```text
------------------------------------------------------------ 绑定 指针被系统打断（pointercancel）或窗口失焦时收尾手势，否则拖动会卡在半路。
```
</details>


<a id="fn-46"></a>
### `onWindowBlur`

- **定义**：`onWindowBlur()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:929`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L929)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Window Blur
- **主要调用**：`cancelGesture`


<a id="fn-47"></a>
### `onKeyUp`

- **定义**：`onKeyUp(ev)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:934`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L934)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Key Up


<a id="fn-48"></a>
### `onMiniMove`

- **定义**：`onMiniMove(ev)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:937`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L937)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Mini Move
- **主要调用**：`miniJump`


<a id="fn-49"></a>
### `onMiniUp`

- **定义**：`onMiniUp()`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:940`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L940)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Mini Up


<a id="fn-50"></a>
### `key`

- **定义**：`key(combo, handler, description)`
- **定义位置**：`platform/web/workbench/js/views/canvas.js:1000`（[查看源码](../../../../../../../../platform/web/workbench/js/views/canvas.js#L1000)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `combo` | `动态（JS）` | — | 参数 | 是 | — |
  | `handler` | `动态（JS）` | — | 参数 | 是 | — |
  | `description` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：key
- **主要调用**：`key`、`undo`、`toast`
