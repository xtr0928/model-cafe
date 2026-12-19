# `platform/web/workbench/js/core/ui.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/ui.js) · 行数 286 · 类 0 · 函数/方法 16

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/ui.js`
- **语言/类型**：javascript
- **行数**：286
- **模块用途**：弹层、抽屉、确认框、提示条与全局忙碌指示。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
弹层、抽屉、确认框、提示条与全局忙碌指示。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `overlayDepth`

- **定义**：`overlayDepth()`
- **定义位置**：`platform/web/workbench/js/core/ui.js:11`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L11)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `stack.length`
- **作用**：overlay Depth（返回 `stack.length`）


<a id="fn-1"></a>
### `topOverlay`

- **定义**：`topOverlay()`
- **定义位置**：`platform/web/workbench/js/core/ui.js:15`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L15)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `stack[stack.length - 1] || null`
- **作用**：top Overlay（返回 `stack[stack.length - 1] || null`）


<a id="fn-2"></a>
### `closeTopOverlay`

- **定义**：`closeTopOverlay()`
- **定义位置**：`platform/web/workbench/js/core/ui.js:19`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L19)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `true | false`
- **作用**：关闭 Top Overlay（返回 `true`）
- **主要调用**：`topOverlay`、`close`


<a id="fn-3"></a>
### `overlays`

- **定义**：`overlays()`
- **定义位置**：`platform/web/workbench/js/core/ui.js:28`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L28)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `document.getElementById('overlays')`
- **作用**：overlays（返回 `document.getElementById('overlays')`）
- **主要调用**：`getElementById`


<a id="fn-4"></a>
### `registerOverlay`

- **定义**：`registerOverlay(el, opts = {})`
- **定义位置**：`platform/web/workbench/js/core/ui.js:33`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L33)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `entry`
- **作用**：挂一个弹层到栈里：Esc 关闭最上层，关闭后焦点回到原处。
- **主要调用**：`remove`、`indexOf`、`splice`、`onClose`、`contains`、`focus`、`overlays`、`appendChild`、`push`

<details><summary>docstring / 说明原文</summary>

```text
挂一个弹层到栈里：Esc 关闭最上层，关闭后焦点回到原处。
```
</details>


<a id="fn-5"></a>
### `renderInto`

- **定义**：`renderInto(el, content)`
- **定义位置**：`platform/web/workbench/js/core/ui.js:56`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L56)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `content` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `el | setHtml(el, content)`
- **作用**：渲染 Into（返回 `el`）
- **主要调用**：`appendChild`、`content`、`setHtml`


<a id="fn-6"></a>
### `actionClass`

- **定义**：`actionClass(a)`
- **定义位置**：`platform/web/workbench/js/core/ui.js:74`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L74)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `a` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：action Class
- **主要调用**：`filter`、`join`


<a id="fn-7"></a>
### `openSheet`

- **定义**：`openSheet(kind, opts = {})`
- **定义位置**：`platform/web/workbench/js/core/ui.js:78`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L78)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `kind` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Sheet
- **主要调用**：`createElement`、`setAttribute`、`String`、`icon`、`querySelector`、`Map`、`close`、`setBody`、`renderInto`、`setTitle`、`setSubtitle`、`after`


<a id="fn-8"></a>
### `openModal`

- **定义**：`openModal(opts = {})`
- **定义位置**：`platform/web/workbench/js/core/ui.js:204`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L204)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `openSheet('modal', opts)`
- **作用**：打开 Modal（返回 `openSheet('modal', opts)`）
- **主要调用**：`openSheet`


<a id="fn-9"></a>
### `openDrawer`

- **定义**：`openDrawer(opts = {})`
- **定义位置**：`platform/web/workbench/js/core/ui.js:208`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L208)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `openSheet('drawer', opts)`
- **作用**：打开 Drawer（返回 `openSheet('drawer', opts)`）
- **主要调用**：`openSheet`


<a id="fn-10"></a>
### `confirmDialog`

- **定义**：`confirmDialog(opts = {})`
- **定义位置**：`platform/web/workbench/js/core/ui.js:212`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L212)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `new Promise((resolve) => {`
- **作用**：confirm Dialog（返回 `new Promise((resolve) => {`）
- **主要调用**：`Promise`、`resolve`、`openModal`、`done`


<a id="fn-11"></a>
### `done`

- **定义**：`done(value)`
- **定义位置**：`platform/web/workbench/js/core/ui.js:215`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L215)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：done
- **主要调用**：`resolve`


<a id="fn-12"></a>
### `toast`

- **定义**：`toast(message, kind = '', opts = {})`
- **定义位置**：`platform/web/workbench/js/core/ui.js:237`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L237)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | `动态（JS）` | — | 参数 | 是 | — |
  | `kind` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `remove`
- **作用**：在页面右上角显示短暂提示
- **主要调用**：`createElement`、`setAttribute`、`appendChild`、`String`、`icon`、`add`、`setTimeout`、`remove`、`querySelector`、`addEventListener`


<a id="fn-13"></a>
### `remove`

- **定义**：`remove()`
- **定义位置**：`platform/web/workbench/js/core/ui.js:255`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L255)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：remove
- **主要调用**：`add`、`setTimeout`、`remove`


<a id="fn-14"></a>
### `busy`

- **定义**：`busy(delta)`
- **定义位置**：`platform/web/workbench/js/core/ui.js:267`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L267)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `delta` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：busy
- **主要调用**：`max`、`createElement`、`appendChild`、`toggle`


<a id="fn-15"></a>
### `withBusy`

- **定义**：`async withBusy(promise)`
- **定义位置**：`platform/web/workbench/js/core/ui.js:277`（[查看源码](../../../../../../../../platform/web/workbench/js/core/ui.js#L277)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `promise` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `await promise`
- **作用**：with Busy（返回 `await promise`）
- **主要调用**：`busy`
