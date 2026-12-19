# `tests/probes/m9_dsh_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_dsh_spotcheck.py) · 行数 223 · 类 0 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_dsh_spotcheck.py`
- **语言/类型**：python
- **行数**：223
- **模块用途**：M9-T3 独立抽查（主会话自写）：DSH 一次性驱动。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9-T3 独立抽查（主会话自写）：DSH 一次性驱动。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 14 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M9D_SPOT_PLATFORM') or ROOT / 'platform')` | 15 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m9_dsh_spotcheck.py:22`（[查看源码](../../../../../tests/probes/m9_dsh_spotcheck.py#L22)）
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
- **定义位置**：`tests/probes/m9_dsh_spotcheck.py:32`（[查看源码](../../../../../tests/probes/m9_dsh_spotcheck.py#L32)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part a（主要调用 `print`、`build_argv`、`check`、`index`）
- **主要调用**：`print`、`build_argv`、`check`、`index`、`join`


<a id="fn-2"></a>
### `part_b`

- **定义**：`def part_b()`
- **定义位置**：`tests/probes/m9_dsh_spotcheck.py:59`（[查看源码](../../../../../tests/probes/m9_dsh_spotcheck.py#L59)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part b（主要调用 `print`、`Path`、`mkdtemp`、`build_overlay`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`build_overlay`、`loads`、`check`、`get`、`build_argv`、`index`、`rmtree`


<a id="fn-3"></a>
### `_session`

- **定义**：`def _session(tmp, env)`
- **定义位置**：`tests/probes/m9_dsh_spotcheck.py:88`（[查看源码](../../../../../tests/probes/m9_dsh_spotcheck.py#L88)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |
  | `env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 session（主要调用 `Path`、`write_text`、`chmod`、`EventStore`；返回 tuple）
- **主要调用**：`Path`、`write_text`、`chmod`、`EventStore`、`str`、`DshSession`


<a id="fn-4"></a>
### `part_c`

- **定义**：`def part_c()`
- **定义位置**：`tests/probes/m9_dsh_spotcheck.py:103`（[查看源码](../../../../../tests/probes/m9_dsh_spotcheck.py#L103)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part c（主要调用 `print`、`mkdtemp`、`dict`、`pop`）
- **主要调用**：`print`、`mkdtemp`、`dict`、`pop`、`str`、`Path`、`_session`、`start`、`check`、`close`、`rmtree`


<a id="fn-5"></a>
### `part_d`

- **定义**：`def part_d()`
- **定义位置**：`tests/probes/m9_dsh_spotcheck.py:129`（[查看源码](../../../../../tests/probes/m9_dsh_spotcheck.py#L129)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part d（主要调用 `print`、`mkdtemp`、`dict`、`_session`）
- **主要调用**：`print`、`mkdtemp`、`dict`、`_session`、`start`、`prompt`、`check`、`close`、`rmtree`


<a id="fn-6"></a>
### `part_e`

- **定义**：`def part_e()`
- **定义位置**：`tests/probes/m9_dsh_spotcheck.py:168`（[查看源码](../../../../../tests/probes/m9_dsh_spotcheck.py#L168)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part e（主要调用 `print`、`check`、`set`、`values`）
- **主要调用**：`print`、`check`、`set`、`values`、`parse_event_line`、`dumps`、`mkdtemp`、`dict`、`_session`、`start`、`prompt`、`read`


<a id="fn-7"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_dsh_spotcheck.py:205`（[查看源码](../../../../../tests/probes/m9_dsh_spotcheck.py#L205)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `fn`、`check`、`type`、`print`；返回 int）
- **主要调用**：`fn`、`check`、`type`、`print`、`len`
