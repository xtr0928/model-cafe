# `tests/probes/m4_selfcheck_verify.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m4_selfcheck_verify.py) · 行数 189 · 类 0 · 函数/方法 3

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m4_selfcheck_verify.py`
- **语言/类型**：python
- **行数**：189
- **模块用途**：M4-T5d 独立核查：不看自验脚本自己的结论，只从真实事件库里复核 M4 的完成标志。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4-T5d 独立核查：不看自验脚本自己的结论，只从真实事件库里复核 M4 的完成标志。

核查对象：tests/probes/logs/m4/selfcheck-data/ 里的事件库（真实 Kimi 跑出来的）。
运行：python3 tests/probes/m4_selfcheck_verify.py
退出码：0 全部事实成立；1 有事实不成立；2 没有自验数据（不算通过）。
```
</details>

## 依赖导入

`json`、`os`、`re`、`sys`、`core.events`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 15 |
| `LOG_DIR` | — | `os.path.join(ROOT, 'tests', 'probes', 'logs', 'm4')` | 20 |
| `REPORT` | — | `os.path.join(LOG_DIR, 'selfcheck.json')` | 21 |
| `DEFAULT_DATA` | — | `os.path.join(LOG_DIR, 'selfcheck-data')` | 22 |
| `problems` | — | `[]` | 24 |
| `count` | — | `0` | 25 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m4_selfcheck_verify.py:28`（[查看源码](../../../../../tests/probes/m4_selfcheck_verify.py#L28)）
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


<a id="fn-1"></a>
### `known_event_types`

- **定义**：`def known_event_types()`
- **定义位置**：`tests/probes/m4_selfcheck_verify.py:38`（[查看源码](../../../../../tests/probes/m4_selfcheck_verify.py#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `变量 known`
- **作用**：从查看器的 TYPE_LABELS 与失败矩阵里取已知事件类型，作为封闭清单。
- **主要调用**：`set`、`join`、`isfile`、`open`、`read`、`finditer`、`group`、`split`、`add`

<details><summary>docstring / 说明原文</summary>

```text
从查看器的 TYPE_LABELS 与失败矩阵里取已知事件类型，作为封闭清单。
```
</details>


<a id="fn-2"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m4_selfcheck_verify.py:65`（[查看源码](../../../../../tests/probes/m4_selfcheck_verify.py#L65)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `isfile`、`open`、`load`、`get`；返回 int）
- **主要调用**：`isfile`、`open`、`load`、`get`、`isdir`、`join`、`print`、`EventStore`、`read`、`close`、`check`、`len`
