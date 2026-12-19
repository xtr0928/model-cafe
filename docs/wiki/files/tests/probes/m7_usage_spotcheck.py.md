# `tests/probes/m7_usage_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_usage_spotcheck.py) · 行数 158 · 类 0 · 函数/方法 5

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_usage_spotcheck.py`
- **语言/类型**：python
- **行数**：158
- **模块用途**：M7-T4 独立抽查：只读归因统计。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T4 独立抽查：只读归因统计。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`sqlite3`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 15 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M7U_SPOT_PLATFORM') or ROOT / 'platform')` | 16 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m7_usage_spotcheck.py:23`（[查看源码](../../../../../tests/probes/m7_usage_spotcheck.py#L23)）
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
### `E`

- **定义**：`def E(etype, att, payload)`
- **定义位置**：`tests/probes/m7_usage_spotcheck.py:33`（[查看源码](../../../../../tests/probes/m7_usage_spotcheck.py#L33)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `etype` | — | — | 位置参数 | 是 | — |
  | `att` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 E（返回 dict）


<a id="fn-2"></a>
### `part_a`

- **定义**：`def part_a()`
- **定义位置**：`tests/probes/m7_usage_spotcheck.py:37`（[查看源码](../../../../../tests/probes/m7_usage_spotcheck.py#L37)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part a（主要调用 `print`、`E`、`aggregate`、`check`）
- **主要调用**：`print`、`E`、`aggregate`、`check`、`list`、`get`、`any`、`sorted`、`reversed`


<a id="fn-3"></a>
### `part_b`

- **定义**：`def part_b()`
- **定义位置**：`tests/probes/m7_usage_spotcheck.py:95`（[查看源码](../../../../../tests/probes/m7_usage_spotcheck.py#L95)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part b（主要调用 `print`、`Path`、`mkdtemp`、`EventStore`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`EventStore`、`str`、`append`、`close`、`sha256`、`read_bytes`、`aggregate_db`、`check`、`getattr`


<a id="fn-4"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_usage_spotcheck.py:140`（[查看源码](../../../../../tests/probes/m7_usage_spotcheck.py#L140)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `fn`、`check`、`type`、`print`；返回 int）
- **主要调用**：`fn`、`check`、`type`、`print`、`len`
