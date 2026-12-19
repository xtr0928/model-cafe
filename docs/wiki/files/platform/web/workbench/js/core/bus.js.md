# `platform/web/workbench/js/core/bus.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/bus.js) · 行数 29 · 类 0 · 函数/方法 3

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/bus.js`
- **语言/类型**：javascript
- **行数**：29
- **模块用途**：极简事件总线：视图之间只通过主题通信，不互相引用。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
极简事件总线：视图之间只通过主题通信，不互相引用。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `on`

- **定义**：`on(topic, handler)`
- **定义位置**：`platform/web/workbench/js/core/bus.js:4`（[查看源码](../../../../../../../../platform/web/workbench/js/core/bus.js#L4)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `topic` | `动态（JS）` | — | 参数 | 是 | — |
  | `handler` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `() => set.delete(handler)`
- **作用**：on（返回 `() => set.delete(handler)`）
- **主要调用**：`get`、`set`、`Set`、`add`、`delete`


<a id="fn-1"></a>
### `once`

- **定义**：`once(topic, handler)`
- **定义位置**：`platform/web/workbench/js/core/bus.js:11`（[查看源码](../../../../../../../../platform/web/workbench/js/core/bus.js#L11)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `topic` | `动态（JS）` | — | 参数 | 是 | — |
  | `handler` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `off`
- **作用**：once（返回 `off`）
- **主要调用**：`on`、`off`、`handler`


<a id="fn-2"></a>
### `emit`

- **定义**：`emit(topic, payload)`
- **定义位置**：`platform/web/workbench/js/core/bus.js:19`（[查看源码](../../../../../../../../platform/web/workbench/js/core/bus.js#L19)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `topic` | `动态（JS）` | — | 参数 | 是 | — |
  | `payload` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：emit
- **主要调用**：`get`、`handler`、`error`
