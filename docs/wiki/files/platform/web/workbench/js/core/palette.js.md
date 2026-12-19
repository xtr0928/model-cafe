# `platform/web/workbench/js/core/palette.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/palette.js) · 行数 211 · 类 0 · 函数/方法 9

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/palette.js`
- **语言/类型**：javascript
- **行数**：211
- **模块用途**：命令面板（⌘K）：所有页面、对象与动作都能在这里搜到并执行。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
命令面板（⌘K）：所有页面、对象与动作都能在这里搜到并执行。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `registerCommands`

- **定义**：`registerCommands(provider)`
- **定义位置**：`platform/web/workbench/js/core/palette.js:10`（[查看源码](../../../../../../../../platform/web/workbench/js/core/palette.js#L10)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `provider` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => providers.delete(provider)`
- **作用**：register Commands（返回 `() => providers.delete(provider)`）
- **主要调用**：`add`、`delete`


<a id="fn-1"></a>
### `collect`

- **定义**：`collect()`
- **定义位置**：`platform/web/workbench/js/core/palette.js:15`（[查看源码](../../../../../../../../platform/web/workbench/js/core/palette.js#L15)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `all`
- **作用**：收集（返回 `all`）
- **主要调用**：`provider`、`push`、`error`


<a id="fn-2"></a>
### `match`

- **定义**：`match(cmd, q)`
- **定义位置**：`platform/web/workbench/js/core/palette.js:29`（[查看源码](../../../../../../../../platform/web/workbench/js/core/palette.js#L29)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cmd` | `动态（JS）` | — | 参数 | 是 | — |
  | `q` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ score: (cmd.priority || 0) + 1, positions: [] } | { score: 100 - direct, positions } | { score: 60 - spread, positions } | { score: 20, positions: [] } | null`
- **作用**：match（返回 `{ score: (cmd.priority || 0) + 1, positions: [] `）
- **主要调用**：`String`、`toLowerCase`、`indexOf`、`push`、`join`、`includes`


<a id="fn-3"></a>
### `highlight`

- **定义**：`highlight(text, positions)`
- **定义位置**：`platform/web/workbench/js/core/palette.js:55`（[查看源码](../../../../../../../../platform/web/workbench/js/core/palette.js#L55)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | — | 参数 | 是 | — |
  | `positions` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `esc(text) | out + esc(text.slice(last))`
- **作用**：highlight（返回 `esc(text)`）
- **主要调用**：`esc`、`slice`


<a id="fn-4"></a>
### `isPaletteOpen`

- **定义**：`isPaletteOpen()`
- **定义位置**：`platform/web/workbench/js/core/palette.js:66`（[查看源码](../../../../../../../../platform/web/workbench/js/core/palette.js#L66)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `!!openState`
- **作用**：is Palette 打开（返回 `!!openState`）


<a id="fn-5"></a>
### `openPalette`

- **定义**：`openPalette(initial = '')`
- **定义位置**：`platform/web/workbench/js/core/palette.js:70`（[查看源码](../../../../../../../../platform/web/workbench/js/core/palette.js#L70)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `initial` | `动态（JS）` | `''` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Palette
- **主要调用**：`focus`、`createElement`、`String`、`icon`、`querySelector`、`render`、`collect`、`when`、`match`、`push`、`sort`、`localeCompare`


<a id="fn-6"></a>
### `render`

- **定义**：`render()`
- **定义位置**：`platform/web/workbench/js/core/palette.js:97`（[查看源码](../../../../../../../../platform/web/workbench/js/core/palette.js#L97)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染
- **主要调用**：`collect`、`when`、`match`、`push`、`sort`、`String`、`localeCompare`、`Map`、`slice`、`has`、`set`、`get`


<a id="fn-7"></a>
### `move`

- **定义**：`move(delta)`
- **定义位置**：`platform/web/workbench/js/core/palette.js:142`（[查看源码](../../../../../../../../platform/web/workbench/js/core/palette.js#L142)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `delta` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：move
- **主要调用**：`render`


<a id="fn-8"></a>
### `run`

- **定义**：`async run(index)`
- **定义位置**：`platform/web/workbench/js/core/palette.js:148`（[查看源码](../../../../../../../../platform/web/workbench/js/core/palette.js#L148)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `index` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：运行
- **主要调用**：`close`、`run`、`toast`、`String`、`render`
