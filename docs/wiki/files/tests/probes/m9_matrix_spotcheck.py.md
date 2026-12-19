# `tests/probes/m9_matrix_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_matrix_spotcheck.py) · 行数 150 · 类 0 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_matrix_spotcheck.py`
- **语言/类型**：python
- **行数**：150
- **模块用途**：M9-T4 独立抽查：四家档案、能力矩阵、Claude/Codex 骨架。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9-T4 独立抽查：四家档案、能力矩阵、Claude/Codex 骨架。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`re`、`sys`、`pathlib`、`types`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(os.environ.get('M9M_SPOT_ROOT') or Path(__file__).resolve().parent.parent.parent)` | 14 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 15 |
| `HARNESSES` | — | `('zcode', 'qoder', 'mcode', 'dsh')` | 32 |
| `VALUES` | — | `('实测通过', '实测不通过', '未验证')` | 33 |
| `PATH_RE` | — | `re.compile('(tests/probes/logs/[A-Za-z0-9_./\\\\-]+)')` | 34 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m9_matrix_spotcheck.py:22`（[查看源码](../../../../../tests/probes/m9_matrix_spotcheck.py#L22)）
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
### `part_a`

- **定义**：`def part_a()`
- **定义位置**：`tests/probes/m9_matrix_spotcheck.py:37`（[查看源码](../../../../../tests/probes/m9_matrix_spotcheck.py#L37)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part a（主要调用 `print`、`loads`、`load_profile`、`str`）
- **主要调用**：`print`、`loads`、`load_profile`、`str`、`get`、`check`、`append`、`search`


<a id="fn-2"></a>
### `part_b`

- **定义**：`def part_b()`
- **定义位置**：`tests/probes/m9_matrix_spotcheck.py:69`（[查看源码](../../../../../tests/probes/m9_matrix_spotcheck.py#L69)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part b（主要调用 `print`、`read_text`、`strip`、`check`）
- **主要调用**：`print`、`read_text`、`strip`、`check`、`set`、`any`、`startswith`、`append`、`findall`、`search`、`enumerate`、`all`


<a id="fn-3"></a>
### `part_c`

- **定义**：`def part_c()`
- **定义位置**：`tests/probes/m9_matrix_spotcheck.py:95`（[查看源码](../../../../../tests/probes/m9_matrix_spotcheck.py#L95)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part c（主要调用 `print`、`SimpleNamespace`、`evaluate`、`str`）
- **主要调用**：`print`、`SimpleNamespace`、`evaluate`、`str`、`check`


<a id="fn-4"></a>
### `part_d`

- **定义**：`def part_d()`
- **定义位置**：`tests/probes/m9_matrix_spotcheck.py:107`（[查看源码](../../../../../tests/probes/m9_matrix_spotcheck.py#L107)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part d（主要调用 `print`、`check`、`issubclass`、`cls`）
- **主要调用**：`print`、`check`、`issubclass`、`cls`、`get_dialect`


<a id="fn-5"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_matrix_spotcheck.py:132`（[查看源码](../../../../../tests/probes/m9_matrix_spotcheck.py#L132)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `fn`、`check`、`type`、`print`；返回 int）
- **主要调用**：`fn`、`check`、`type`、`print`、`len`
