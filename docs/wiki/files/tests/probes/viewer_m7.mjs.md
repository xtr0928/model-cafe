# `tests/probes/viewer_m7.mjs`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/viewer_m7.mjs) · 行数 160 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/viewer_m7.mjs`
- **语言/类型**：javascript
- **行数**：160
- **模块用途**：M7「provider 档案、四道闸与切换」面板的独立校验。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7「provider 档案、四道闸与切换」面板的独立校验。
用法：node tests/probes/viewer_m7.mjs            正常校验
node tests/probes/viewer_m7.mjs --mutate   变异校验（应失败，证明断言咬得住）
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`check(cond, msg)`
- **定义位置**：`tests/probes/viewer_m7.mjs:24`（[查看源码](../../../../../tests/probes/viewer_m7.mjs#L24)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cond` | `动态（JS）` | — | 参数 | 是 | — |
  | `msg` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `Object.assign(base, extra || {})`
- **作用**：check（返回 `Object.assign(base, extra || {})`）
- **主要调用**：`ev`、`assign`


<a id="fn-1"></a>
### `ev`

- **定义**：`ev(seq, type, payload, extra)`
- **定义位置**：`tests/probes/viewer_m7.mjs:26`（[查看源码](../../../../../tests/probes/viewer_m7.mjs#L26)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `seq` | `动态（JS）` | — | 参数 | 是 | — |
  | `type` | `动态（JS）` | — | 参数 | 是 | — |
  | `payload` | `动态（JS）` | — | 参数 | 是 | — |
  | `extra` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `Object.assign(base, extra || {})`
- **作用**：ev（返回 `Object.assign(base, extra || {})`）
- **主要调用**：`assign`
