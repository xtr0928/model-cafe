# `platform/web/workbench/js/core/keys.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/keys.js) · 行数 224 · 类 0 · 函数/方法 15

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/keys.js`
- **语言/类型**：javascript
- **行数**：224
- **模块用途**：全局快捷键：单键、组合键（mod = ⌘/Ctrl）与两段式序列（g o）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
全局快捷键：单键、组合键（mod = ⌘/Ctrl）与两段式序列（g o）。
规则：
- 文本输入框里只放行显式 allowInInput 的绑定和全局 mod 组合（⌘K / ⌘J / ⌘⇧L / ⌘⇧R / Esc），
视图自己的单键与 mod 组合一律不触发、不 preventDefault，避免劫持文本复制粘贴撤销。
- 焦点在按钮 / 链接 / 复选框等控件上时，Enter、空格、方向键、退格等交给控件自己处理。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `normalizeKey`

- **定义**：`normalizeKey(key)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:23`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L23)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `key` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'space' | String(key).toLowerCase()`
- **作用**：normalize Key（返回 `'space'`）
- **主要调用**：`String`、`toLowerCase`


<a id="fn-1"></a>
### `normalizeStep`

- **定义**：`normalizeStep(step)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:28`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L28)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `step` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `mods.concat(key ? [key] : []).join('+')`
- **作用**：normalize Step（返回 `mods.concat(key ? [key] : []).join('+')`）
- **主要调用**：`split`、`map`、`trim`、`toLowerCase`、`filter`、`push`、`sort`、`concat`、`join`


<a id="fn-2"></a>
### `comboOf`

- **定义**：`comboOf(ev)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:43`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | parts.join('+')`
- **作用**：combo Of（返回 `null`）
- **主要调用**：`has`、`push`、`normalizeKey`、`join`


<a id="fn-3"></a>
### `isEditable`

- **定义**：`isEditable(el)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:54`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L54)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true | TEXT_INPUT_TYPES.has((el.type || 'text').toLowerCase())`
- **作用**：正在输入文本的元素：这些元素里视图快捷键一律让路。
- **主要调用**：`has`、`toLowerCase`

<details><summary>docstring / 说明原文</summary>

```text
正在输入文本的元素：这些元素里视图快捷键一律让路。
```
</details>


<a id="fn-4"></a>
### `isControl`

- **定义**：`isControl(el)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:64`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L64)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `el` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | true`
- **作用**：本身可交互的控件：Enter / 空格 / 方向键 / 退格要留给控件。
- **主要调用**：`isEditable`、`getAttribute`

<details><summary>docstring / 说明原文</summary>

```text
本身可交互的控件：Enter / 空格 / 方向键 / 退格要留给控件。
```
</details>


<a id="fn-5"></a>
### `active`

- **定义**：`active(binding)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:73`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L73)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `binding` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `binding.scope === 'global' || binding.scope === scope`
- **作用**：active（返回 `binding.scope === 'global' || binding.scope === `）


<a id="fn-6"></a>
### `clearPending`

- **定义**：`clearPending()`
- **定义位置**：`platform/web/workbench/js/core/keys.js:77`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L77)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：清空 Pending
- **主要调用**：`clearTimeout`


<a id="fn-7"></a>
### `fire`

- **定义**：`fire(binding, ev)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:85`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L85)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `binding` | `动态（JS）` | — | 参数 | 是 | — |
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：fire
- **主要调用**：`handler`、`error`


<a id="fn-8"></a>
### `onKeyDown`

- **定义**：`onKeyDown(ev)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:94`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L94)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ev` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Key Down
- **主要调用**：`comboOf`、`normalizeKey`、`test`、`split`、`filter`、`join`、`overlayDepth`、`preventDefault`、`closeTopOverlay`、`isEditable`、`isControl`、`clearPending`


<a id="fn-9"></a>
### `bindKey`

- **定义**：`bindKey(combo, handler, opts = {})`
- **定义位置**：`platform/web/workbench/js/core/keys.js:160`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L160)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `combo` | `动态（JS）` | — | 参数 | 是 | — |
  | `handler` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => {`
- **作用**：绑定 Key（返回 `() => {`）
- **主要调用**：`trim`、`split`、`map`、`push`、`indexOf`、`splice`


<a id="fn-10"></a>
### `setScope`

- **定义**：`setScope(name)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:178`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L178)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：set Scope


<a id="fn-11"></a>
### `currentScope`

- **定义**：`currentScope()`
- **定义位置**：`platform/web/workbench/js/core/keys.js:182`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L182)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `scope`
- **作用**：current Scope（返回 `scope`）


<a id="fn-12"></a>
### `listBindings`

- **定义**：`listBindings()`
- **定义位置**：`platform/web/workbench/js/core/keys.js:186`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L186)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `bindings.filter(active).filter((b) => b.description)`
- **作用**：list Bindings（返回 `bindings.filter(active).filter((b) => b.descript`）
- **主要调用**：`filter`


<a id="fn-13"></a>
### `startKeys`

- **定义**：`startKeys()`
- **定义位置**：`platform/web/workbench/js/core/keys.js:190`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L190)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：启动 Keys
- **主要调用**：`addEventListener`、`bindKey`、`emit`


<a id="fn-14"></a>
### `comboLabel`

- **定义**：`comboLabel(combo)`
- **定义位置**：`platform/web/workbench/js/core/keys.js:198`（[查看源码](../../../../../../../../platform/web/workbench/js/core/keys.js#L198)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `combo` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `combo | isMac ? '⌘' : 'Ctrl' | isMac ? '⌥' : 'Alt' | isMac ? '⇧' : 'Shift' | 'esc'`
- **作用**：combo Label（返回 `combo`）
- **主要调用**：`test`、`trim`、`split`、`map`、`toLowerCase`、`toUpperCase`、`join`
