# `platform/web/workbench/js/core/icons.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/icons.js) · 行数 97 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/icons.js`
- **语言/类型**：javascript
- **行数**：97
- **模块用途**：内联 SVG 图标集（24x24 线性图标，颜色跟随 currentColor）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
内联 SVG 图标集（24x24 线性图标，颜色跟随 currentColor）。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `icon`

- **定义**：`icon(name, size = 16)`
- **定义位置**：`platform/web/workbench/js/core/icons.js:80`（[查看源码](../../../../../../../../platform/web/workbench/js/core/icons.js#L80)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `动态（JS）` | — | 参数 | 是 | — |
  | `size` | `动态（JS）` | `16` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `value`
- **作用**：icon（返回 `value`）
- **主要调用**：`get`、`SafeHtml`、`set`


<a id="fn-1"></a>
### `hasIcon`

- **定义**：`hasIcon(name)`
- **定义位置**：`platform/web/workbench/js/core/icons.js:95`（[查看源码](../../../../../../../../platform/web/workbench/js/core/icons.js#L95)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `Object.prototype.hasOwnProperty.call(P, name)`
- **作用**：has Icon（返回 `Object.prototype.hasOwnProperty.call(P, name)`）
- **主要调用**：`call`
