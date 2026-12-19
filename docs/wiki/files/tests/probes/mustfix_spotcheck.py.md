# `tests/probes/mustfix_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/mustfix_spotcheck.py) · 行数 156 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/mustfix_spotcheck.py`
- **语言/类型**：python
- **行数**：156
- **模块用途**：M4-T2 独立抽查：mustFix 闭环。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4-T2 独立抽查：mustFix 闭环。

不采信子代理自己的测试；每一条都对着 M4 契约第 6 节与第 3 节第 9、10 条自己验。
运行：python3 tests/probes/mustfix_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`os`、`re`、`sys`、`runner.mustfix`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 14 |
| `problems` | — | `[]` | 24 |
| `count` | — | `0` | 25 |
| `STAGE` | — | `'stg_01M9J3HZBQWBSGZS6T0PREM009'` | 38 |
| `SHORT` | — | `STAGE[-6:]` | 39 |
| `full` | — | `{'mustFix': [item('MF-1'), item('MF-2')]}` | 50 |
| `r` | — | `parse_review(full, stage_id=STAGE)` | 51 |
| `r` | — | `parse_review({'mustFix': [item('MF-1'), {'location': 'x', 'problem': 'p', 'requirement':…` | 58 |
| `r` | — | `parse_review({'mustFix': [{'id': 'MF-1'}, {'id': 'MF-2'}, {'location': 'y'}]}, stage_id=S…` | 66 |
| `r` | — | `parse_review({'mustFix': [item('MF-%s-1' % SHORT), {'location': 'z'}]}, stage_id=STAGE)` | 69 |
| `r` | — | `parse_review({'mustFix': [item('MF-1'), item('MF-1')]}, stage_id=STAGE)` | 82 |
| `items` | — | `[item('MF-1'), item('MF-2')]` | 87 |
| `good` | — | `[{'id': 'MF-1', 'status': 'fixed', 'reason': '改了', 'evidence': 'src/a.py:12'}, {'id': 'MF…` | 89 |
| `r` | — | `check_responses(items, good)` | 91 |
| `r` | — | `check_responses(items, good[:1])` | 94 |
| `r` | — | `check_responses(items, [good[0], {'id': 'MF-2', 'status': 'rejected', 'reason': '不成立'}])` | 97 |
| `r` | — | `check_responses(items, [good[0], {'id': 'MF-2', 'status': 'rejected', 'evidence': 'x'}])` | 100 |
| `r` | — | `check_responses(items, good + [{'id': 'MF-9', 'status': 'fixed', 'reason': 'r', 'evidence…` | 103 |
| `r` | — | `check_responses(items, [good[0], {'id': 'MF-2', 'status': 'maybe', 'reason': 'r', 'eviden…` | 106 |
| `r` | — | `check_responses(items, good + [good[0]])` | 109 |
| `allc` | — | `[{'id': 'MF-1', 'verdict': 'closed'}, {'id': 'MF-2', 'verdict': 'closed'}]` | 114 |
| `r` | — | `check_verdicts(items, allc)` | 115 |
| `r` | — | `check_verdicts(items, [allc[0], {'id': 'MF-2', 'verdict': 'open'}])` | 118 |
| `r` | — | `check_verdicts(items, allc[:1])` | 121 |
| `r` | — | `check_verdicts(items, allc + [{'id': 'MF-9', 'verdict': 'closed'}])` | 124 |
| `r` | — | `check_verdicts(items, [allc[0], {'id': 'MF-2', 'verdict': 'maybe'}])` | 127 |
| `r` | — | `gate(items, good, allc)` | 132 |
| `r` | — | `gate(items, good[:1], allc)` | 135 |
| `r` | — | `gate(items, good, [allc[0], {'id': 'MF-2', 'verdict': 'open'}])` | 139 |
| `r` | — | `gate(items, [good[0], {'id': 'MF-2', 'status': 'rejected', 'reason': 'x'}], allc)` | 143 |
| `r` | — | `gate([], [], [])` | 146 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/mustfix_spotcheck.py:28`（[查看源码](../../../../../tests/probes/mustfix_spotcheck.py#L28)）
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
### `item`

- **定义**：`def item(i, **kw)`
- **定义位置**：`tests/probes/mustfix_spotcheck.py:42`（[查看源码](../../../../../tests/probes/mustfix_spotcheck.py#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `i` | — | — | 位置参数 | 是 | — |
  | `**kw` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 base`
- **作用**：函数 item（主要调用 `update`；返回 变量 base）
- **主要调用**：`update`
