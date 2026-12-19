# `tests/probes/viewer_runview.mjs`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/viewer_runview.mjs) · 行数 127 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/viewer_runview.mjs`
- **语言/类型**：javascript
- **行数**：127
- **模块用途**：1. 真实 M3 运行数据

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
1. 真实 M3 运行数据
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`check(cond, msg)`
- **定义位置**：`tests/probes/viewer_runview.mjs:12`（[查看源码](../../../../../tests/probes/viewer_runview.mjs#L12)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cond` | `动态（JS）` | — | 参数 | 是 | — |
  | `msg` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `x.to | (v.artifacts[id].upstream || []).length > 0`
- **作用**：check（返回 `x.to`）
- **主要调用**：`check`、`existsSync`、`parseEvents`、`readFileSync`、`buildRunView`、`keys`、`map`、`join`、`filter`


<a id="fn-1"></a>
### `ev`

- **定义**：`ev(seq, type, payload, extra)`
- **定义位置**：`tests/probes/viewer_runview.mjs:63`（[查看源码](../../../../../tests/probes/viewer_runview.mjs#L63)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `seq` | `动态（JS）` | — | 参数 | 是 | — |
  | `type` | `动态（JS）` | — | 参数 | 是 | — |
  | `payload` | `动态（JS）` | — | 参数 | 是 | — |
  | `extra` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `Object.assign(base, extra || {})`
- **作用**：2. 合成的 M4 事件
- **主要调用**：`assign`

<details><summary>docstring / 说明原文</summary>

```text
2. 合成的 M4 事件
```
</details>
