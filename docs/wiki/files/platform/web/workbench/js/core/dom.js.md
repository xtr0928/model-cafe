# `platform/web/workbench/js/core/dom.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/dom.js) · 行数 88 · 类 1 · 函数/方法 15

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/dom.js`
- **语言/类型**：javascript
- **行数**：88
- **模块用途**：DOM 工具：安全 HTML 模板、事件委托、常用查询。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
DOM 工具：安全 HTML 模板、事件委托、常用查询。
```
</details>

## 类与继承

<a id="cls-0"></a>
### `SafeHtml`

- **定义位置**：`platform/web/workbench/js/core/dom.js:4`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L4)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/web/workbench/js/core/dom.js`](dom.js.md)
- **作用**：JavaScript 类 `SafeHtml`
- **方法**：无


## 函数与方法

<a id="fn-0"></a>
### `raw`

- **定义**：`raw(value)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:14`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L14)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `new SafeHtml(value == null ? '' : String(value))`
- **作用**：已经是安全 HTML 的片段（不要再转义）。
- **主要调用**：`SafeHtml`、`String`

<details><summary>docstring / 说明原文</summary>

```text
已经是安全 HTML 的片段（不要再转义）。
```
</details>


<a id="fn-1"></a>
### `render`

- **定义**：`render(value)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:18`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L18)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'' | value.value | value.map(render).join('') | esc(String(value))`
- **作用**：渲染（返回 `''`）
- **主要调用**：`isArray`、`map`、`join`、`esc`、`String`


<a id="fn-2"></a>
### `html`

- **定义**：`html(strings, ...values)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:26`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L26)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `strings` | `动态（JS）` | — | 参数 | 是 | — |
  | `...values` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `new SafeHtml(out)`
- **作用**：标签模板：插值默认转义，SafeHtml 原样嵌入，数组自动拼接。
- **主要调用**：`render`、`SafeHtml`

<details><summary>docstring / 说明原文</summary>

```text
标签模板：插值默认转义，SafeHtml 原样嵌入，数组自动拼接。
```
</details>


<a id="fn-3"></a>
### `setHtml`

- **定义**：`setHtml(el, content)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:32`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L32)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `content` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `el`
- **作用**：set Html（返回 `el`）
- **主要调用**：`String`


<a id="fn-4"></a>
### `frag`

- **定义**：`frag(content)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:37`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L37)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `content` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `tpl.content`
- **作用**：frag（返回 `tpl.content`）
- **主要调用**：`createElement`、`String`


<a id="fn-5"></a>
### `node`

- **定义**：`node(content)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:43`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `content` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `frag(content).firstElementChild`
- **作用**：node（返回 `frag(content).firstElementChild`）
- **主要调用**：`frag`


<a id="fn-6"></a>
### `qs`

- **定义**：`qs(selector, root = document)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:47`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L47)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `selector` | `动态（JS）` | — | 参数 | 是 | — |
  | `root` | `动态（JS）` | `document` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => el.removeEventListener(type, handler, options)`
- **作用**：qs（返回 `() => el.removeEventListener(type, handler, opti`）
- **主要调用**：`from`、`querySelectorAll`、`on`、`addEventListener`、`removeEventListener`


<a id="fn-7"></a>
### `qsa`

- **定义**：`qsa(selector, root = document)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:48`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L48)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `selector` | `动态（JS）` | — | 参数 | 是 | — |
  | `root` | `动态（JS）` | `document` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => el.removeEventListener(type, handler, options)`
- **作用**：qsa（返回 `() => el.removeEventListener(type, handler, opti`）
- **主要调用**：`on`、`addEventListener`、`removeEventListener`


<a id="fn-8"></a>
### `on`

- **定义**：`on(el, type, handler, options)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:50`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L50)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `type` | `动态（JS）` | — | 参数 | 是 | — |
  | `handler` | `动态（JS）` | — | 参数 | 是 | — |
  | `options` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => el.removeEventListener(type, handler, options)`
- **作用**：on（返回 `() => el.removeEventListener(type, handler, opti`）
- **主要调用**：`addEventListener`、`removeEventListener`


<a id="fn-9"></a>
### `clear`

- **定义**：`clear(el)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:55`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L55)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `el`
- **作用**：清空（返回 `el`）
- **主要调用**：`removeChild`


<a id="fn-10"></a>
### `acts`

- **定义**：`acts(root, handlers, eventType = 'click')`
- **定义位置**：`platform/web/workbench/js/core/dom.js:61`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L61)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `动态（JS）` | — | 参数 | 是 | — |
  | `handlers` | `动态（JS）` | — | 参数 | 是 | — |
  | `eventType` | `动态（JS）` | `'click'` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => root.removeEventListener(eventType, listener)`
- **作用**：事件委托：带 data-act="名字" 的元素触发 handlers[名字](元素, 事件, dataset)。
- **主要调用**：`closest`、`contains`、`getAttribute`、`handler`、`addEventListener`、`removeEventListener`

<details><summary>docstring / 说明原文</summary>

```text
事件委托：带 data-act="名字" 的元素触发 handlers[名字](元素, 事件, dataset)。
```
</details>


<a id="fn-11"></a>
### `listener`

- **定义**：`listener(ev)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:62`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L62)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：listener
- **主要调用**：`closest`、`contains`、`getAttribute`、`handler`


<a id="fn-12"></a>
### `listen`

- **定义**：`listen(root, eventType, selector, handler, options)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:75`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L75)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `动态（JS）` | — | 参数 | 是 | — |
  | `eventType` | `动态（JS）` | — | 参数 | 是 | — |
  | `selector` | `动态（JS）` | — | 参数 | 是 | — |
  | `handler` | `动态（JS）` | — | 参数 | 是 | — |
  | `options` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => root.removeEventListener(eventType, listener, options)`
- **作用**：给一组元素批量绑事件，返回清理函数。
- **主要调用**：`closest`、`contains`、`handler`、`addEventListener`、`removeEventListener`

<details><summary>docstring / 说明原文</summary>

```text
给一组元素批量绑事件，返回清理函数。
```
</details>


<a id="fn-13"></a>
### `listener`

- **定义**：`listener(ev)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:76`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L76)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：listener
- **主要调用**：`closest`、`contains`、`handler`


<a id="fn-14"></a>
### `setBusy`

- **定义**：`setBusy(el, busy)`
- **定义位置**：`platform/web/workbench/js/core/dom.js:84`（[查看源码](../../../../../../../../platform/web/workbench/js/core/dom.js#L84)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |
  | `busy` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：set Busy
- **主要调用**：`toggleAttribute`
