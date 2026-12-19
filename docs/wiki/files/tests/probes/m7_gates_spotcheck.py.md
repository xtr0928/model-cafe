# `tests/probes/m7_gates_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_gates_spotcheck.py) · 行数 436 · 类 0 · 函数/方法 5

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_gates_spotcheck.py`
- **语言/类型**：python
- **行数**：436
- **模块用途**：M7-T2 独立抽查：四道闸判定（gates.judge）与档案写回（apply_to_profile）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T2 独立抽查：四道闸判定（gates.judge）与档案写回（apply_to_profile）。

不采信子代理自己的测试。按 M7 契约第 4 节的判定表与「保守原则」逐条验：
四项证据齐全才 passed；字段缺失、类型不对、写成"未跑"一律判缺；
判定不抛异常；apply_to_profile 不改传入对象、不写密钥值；
与 T1 的 missing_gates 对同一份证据得出同样的缺项集合。
运行：python3 tests/probes/m7_gates_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`copy`、`os`、`re`、`sys`、`providers`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 18 |
| `problems` | — | `[]` | 24 |
| `count` | — | `0` | 25 |
| `REMOVE` | — | `object()` | 27 |
| `FOUR` | — | `('tool_calls', 'streaming', 'context_params', 'min_e2e')` | 28 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m7_gates_spotcheck.py:31`（[查看源码](../../../../../tests/probes/m7_gates_spotcheck.py#L31)）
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
### `full_evidence`

- **定义**：`def full_evidence(**over)`
- **定义位置**：`tests/probes/m7_gates_spotcheck.py:41`（[查看源码](../../../../../tests/probes/m7_gates_spotcheck.py#L41)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**over` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 ev`
- **作用**：一份四项齐全的证据；over 里给 REMOVE 就是把那一段删掉。
- **主要调用**：`items`、`pop`

<details><summary>docstring / 说明原文</summary>

```text
一份四项齐全的证据；over 里给 REMOVE 就是把那一段删掉。
```
</details>


<a id="fn-2"></a>
### `expect`

- **定义**：`def expect(name, evidence, want_missing, want_passed)`
- **定义位置**：`tests/probes/m7_gates_spotcheck.py:74`（[查看源码](../../../../../tests/probes/m7_gates_spotcheck.py#L74)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `evidence` | — | — | 位置参数 | 是 | — |
  | `want_missing` | — | — | 位置参数 | 是 | — |
  | `want_passed` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 verdict`
- **作用**：判定一份证据：不该抛异常，missing 与 passed 都要对。
- **主要调用**：`judge`、`check`、`repr`、`get`、`list`、`isinstance`、`tuple`、`keys`、`all`

<details><summary>docstring / 说明原文</summary>

```text
判定一份证据：不该抛异常，missing 与 passed 都要对。
```
</details>


<a id="fn-3"></a>
### `section`

- **定义**：`def section(title)`
- **定义位置**：`tests/probes/m7_gates_spotcheck.py:99`（[查看源码](../../../../../tests/probes/m7_gates_spotcheck.py#L99)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 section（主要调用 `print`）
- **主要调用**：`print`


<a id="fn-4"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_gates_spotcheck.py:103`（[查看源码](../../../../../tests/probes/m7_gates_spotcheck.py#L103)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `section`、`check`、`tuple`、`expect`；返回 int）
- **主要调用**：`section`、`check`、`tuple`、`expect`、`full_evidence`、`all`、`deepcopy`、`judge`、`apply_to_profile`、`repr`、`isinstance`、`get`
