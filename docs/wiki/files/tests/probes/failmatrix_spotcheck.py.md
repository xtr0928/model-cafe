# `tests/probes/failmatrix_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/failmatrix_spotcheck.py) · 行数 121 · 类 0 · 函数/方法 1

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/failmatrix_spotcheck.py`
- **语言/类型**：python
- **行数**：121
- **模块用途**：M4-T3 独立抽查：失败矩阵。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4-T3 独立抽查：失败矩阵。

不采信子代理自己的测试；每一条都对着 M4 契约第 7 节自己验。
运行：python3 tests/probes/failmatrix_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`os`、`sys`、`core.errors`、`runner`、`runner.failmatrix`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 13 |
| `problems` | — | `[]` | 20 |
| `count` | — | `0` | 21 |
| `CONTRACT_KEYS` | — | `['baseline_not_a_repo', 'workspace_dirty', 'flow_invalid', 'binding_missing_role', 'harne…` | 34 |
| `ALLOWED_TERMINAL` | — | `{'failed', 'blocked', 'waiting_human', None}` | 40 |
| `unknown` | — | `classify('完全没见过的失败')` | 73 |
| `exc` | — | `PlatformError(ErrorCategory.PRECONDITION_FAILED, '抽查错误')` | 85 |
| `row_exc` | — | `classify(exc)` | 86 |
| `row_timeout` | — | `classify(ErrorCategory.TIMEOUT)` | 90 |
| `d_unknown` | — | `describe(unknown, category='unknown')` | 101 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/failmatrix_spotcheck.py:24`（[查看源码](../../../../../tests/probes/failmatrix_spotcheck.py#L24)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `cond` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `print`、`append`）
- **主要调用**：`print`、`append`
