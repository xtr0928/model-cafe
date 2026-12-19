# `platform/web/workbench/js/core/parts.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/parts.js) · 行数 121 · 类 0 · 函数/方法 15

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/parts.js`
- **语言/类型**：javascript
- **行数**：121
- **模块用途**：共享展示部件：各视图用它们拼页面，保证视觉与交互一致。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
共享展示部件：各视图用它们拼页面，保证视觉与交互一致。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `emptyState`

- **定义**：`emptyState({ ico = 'inbox', title, sub = '', actions = '', small = false } = {})`
- **定义位置**：`platform/web/workbench/js/core/parts.js:8`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L8)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ ico` | `动态（JS）` | `'inbox'` | 参数 | 否 | — |
  | `title` | `动态（JS）` | — | 参数 | 是 | — |
  | `sub` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `actions` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `small` | `动态（JS）` | `false } = {}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：empty 状态（返回 `html``）
- **主要调用**：`icon`


<a id="fn-1"></a>
### `loadingBox`

- **定义**：`loadingBox(text = '加载中…')`
- **定义位置**：`platform/web/workbench/js/core/parts.js:18`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L18)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | `'加载中…'` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<div class="loading"><span class="spinner"></span>${text}</div>``
- **作用**：loading Box（返回 `html`<div class="loading"><span class="spinner">`）


<a id="fn-2"></a>
### `errorBox`

- **定义**：`errorBox(err, opts = {})`
- **定义位置**：`platform/web/workbench/js/core/parts.js:22`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L22)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `err` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：error Box（返回 `html``）
- **主要调用**：`String`、`pretty`、`icon`


<a id="fn-3"></a>
### `statTile`

- **定义**：`statTile({ label, value, sub = '', toneName = '', ico = '', act = '', data = '' } = {})`
- **定义位置**：`platform/web/workbench/js/core/parts.js:34`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L34)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ label` | `动态（JS）` | — | 参数 | 是 | — |
  | `value` | `动态（JS）` | — | 参数 | 是 | — |
  | `sub` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `toneName` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `ico` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `act` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `data` | `动态（JS）` | `'' } = {}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：stat Tile（返回 `html``）
- **主要调用**：`raw`、`icon`


<a id="fn-4"></a>
### `kv`

- **定义**：`kv(rows)`
- **定义位置**：`platform/web/workbench/js/core/parts.js:44`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L44)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rows` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<dl class="kv">${rows.filter(Boolean).map(([k, v]) => html`<dt>${k}</dt><dd>${v}</dd>`)}</dl>``
- **作用**：kv（返回 `html`<dl class="kv">${rows.filter(Boolean).map((`）
- **主要调用**：`filter`、`map`


<a id="fn-5"></a>
### `copyable`

- **定义**：`copyable(text, label)`
- **定义位置**：`platform/web/workbench/js/core/parts.js:48`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | — | 参数 | 是 | — |
  | `label` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：copyable
- **主要调用**：`icon`


<a id="fn-6"></a>
### `sectionHead`

- **定义**：`sectionHead(title, right = '')`
- **定义位置**：`platform/web/workbench/js/core/parts.js:52`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L52)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | `动态（JS）` | — | 参数 | 是 | — |
  | `right` | `动态（JS）` | `''` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：section Head


<a id="fn-7"></a>
### `jsonBlock`

- **定义**：`jsonBlock(value)`
- **定义位置**：`platform/web/workbench/js/core/parts.js:56`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L56)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<pre class="pre">${pretty(value)}</pre>``
- **作用**：json Block（返回 `html`<pre class="pre">${pretty(value)}</pre>``）
- **主要调用**：`pretty`


<a id="fn-8"></a>
### `tabs`

- **定义**：`tabs({ items, active, act = 'tab', extra = '' } = {})`
- **定义位置**：`platform/web/workbench/js/core/parts.js:60`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L60)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ items` | `动态（JS）` | — | 参数 | 是 | — |
  | `active` | `动态（JS）` | — | 参数 | 是 | — |
  | `act` | `动态（JS）` | `'tab'` | 参数 | 否 | — |
  | `extra` | `动态（JS）` | `'' } = {}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：tabs（返回 `html``）
- **主要调用**：`map`、`icon`


<a id="fn-9"></a>
### `pane`

- **定义**：`pane({ title = '', ico = '', actions = '', body, foot = '', cls = '', bodyCls = '', id = '' } = {})`
- **定义位置**：`platform/web/workbench/js/core/parts.js:72`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L72)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ title` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `ico` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `actions` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `body` | `动态（JS）` | — | 参数 | 是 | — |
  | `foot` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `cls` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `bodyCls` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `id` | `动态（JS）` | `'' } = {}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：pane（返回 `html``）
- **主要调用**：`raw`、`icon`


<a id="fn-10"></a>
### `callout`

- **定义**：`callout({ toneName = '', title = '', text = '', ico = '', actions = '' } = {})`
- **定义位置**：`platform/web/workbench/js/core/parts.js:85`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L85)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `{ toneName` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `title` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `text` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `ico` | `动态（JS）` | `''` | 参数 | 否 | — |
  | `actions` | `动态（JS）` | `'' } = {}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html``
- **作用**：callout（返回 `html``）
- **主要调用**：`icon`


<a id="fn-11"></a>
### `avatar`

- **定义**：`avatar(kind, text, large = false)`
- **定义位置**：`platform/web/workbench/js/core/parts.js:98`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L98)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `kind` | `动态（JS）` | — | 参数 | 是 | — |
  | `text` | `动态（JS）` | — | 参数 | 是 | — |
  | `large` | `动态（JS）` | `false` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：avatar
- **主要调用**：`String`、`slice`、`toUpperCase`


<a id="fn-12"></a>
### `progress`

- **定义**：`progress(pct, toneName = '')`
- **定义位置**：`platform/web/workbench/js/core/parts.js:102`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L102)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pct` | `动态（JS）` | — | 参数 | 是 | — |
  | `toneName` | `动态（JS）` | `''` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：progress
- **主要调用**：`max`、`min`、`Number`


<a id="fn-13"></a>
### `meter`

- **定义**：`meter(value, max, toneName = '')`
- **定义位置**：`platform/web/workbench/js/core/parts.js:107`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L107)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |
  | `max` | `动态（JS）` | — | 参数 | 是 | — |
  | `toneName` | `动态（JS）` | `''` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `html`<span class="meter" title="${n}/${max}">${segs}</span>``
- **作用**：meter（返回 `html`<span class="meter" title="${n}/${max}">${s`）
- **主要调用**：`max`、`min`、`Number`、`push`


<a id="fn-14"></a>
### `bindCopy`

- **定义**：`bindCopy(root)`
- **定义位置**：`platform/web/workbench/js/core/parts.js:114`（[查看源码](../../../../../../../../platform/web/workbench/js/core/parts.js#L114)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `listen(root, 'click', '[data-copy]', (el) => {`
- **作用**：绑定 复制（返回 `listen(root, 'click', '[data-copy]', (el) => {`）
- **主要调用**：`listen`、`copyText`、`then`、`toast`
