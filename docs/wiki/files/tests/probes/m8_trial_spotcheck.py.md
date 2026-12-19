# `tests/probes/m8_trial_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m8_trial_spotcheck.py) · 行数 185 · 类 1 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m8_trial_spotcheck.py`
- **语言/类型**：python
- **行数**：185
- **模块用途**：M8-T3 独立抽查：试跑。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M8-T3 独立抽查：试跑。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 8 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M8T_SPOT_PLATFORM') or ROOT / 'platform')` | 9 |
| `SRC_PKG` | — | `ROOT / 'examples' / 'flow-packages' / 'plan-review-fix'` | 22 |
| `BINDING` | — | `ROOT / 'examples' / 'platform.toml'` | 23 |
| `PROFILES` | — | `PLATFORM_DIR / 'profiles'` | 24 |

## 类与继承

<a id="cls-0"></a>
### `part_d.<locals>.Failing`

- **定义位置**：`tests/probes/m8_trial_spotcheck.py:133`（[查看源码](../../../../../tests/probes/m8_trial_spotcheck.py#L133)）
- **继承自**：`wiring.FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/probes/m8_trial_spotcheck.py`](m8_trial_spotcheck.py.md)
- **作用**：类 `part_d.<locals>.Failing`
- **方法**（1）：`prompt`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m8_trial_spotcheck.py:15`（[查看源码](../../../../../tests/probes/m8_trial_spotcheck.py#L15)）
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
### `make_pkg`

- **定义**：`def make_pkg(tmp, *, drop_readonly = False)`
- **定义位置**：`tests/probes/m8_trial_spotcheck.py:26`（[查看源码](../../../../../tests/probes/m8_trial_spotcheck.py#L26)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `drop_readonly` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 pkg`
- **作用**：构造 pkg（主要调用 `Path`、`exists`、`rmtree`、`copytree`；返回 变量 pkg）
- **主要调用**：`Path`、`exists`、`rmtree`、`copytree`、`loads`、`get`、`pop`、`str`、`dumps`、`write_manifest`


<a id="fn-2"></a>
### `part_a`

- **定义**：`def part_a()`
- **定义位置**：`tests/probes/m8_trial_spotcheck.py:41`（[查看源码](../../../../../tests/probes/m8_trial_spotcheck.py#L41)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part a（主要调用 `print`、`mkdtemp`、`make_pkg`、`trial`）
- **主要调用**：`print`、`mkdtemp`、`make_pkg`、`trial`、`str`、`Path`、`check`、`mkdir`、`rmtree`


<a id="fn-3"></a>
### `part_b`

- **定义**：`def part_b()`
- **定义位置**：`tests/probes/m8_trial_spotcheck.py:74`（[查看源码](../../../../../tests/probes/m8_trial_spotcheck.py#L74)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part b（主要调用 `print`、`WiringTestBase`、`setUp`、`mkdtemp`）
- **主要调用**：`print`、`WiringTestBase`、`setUp`、`mkdtemp`、`EventStore`、`str`、`Path`、`_patch`、`make_pkg`、`trial`、`check`、`set`


<a id="fn-4"></a>
### `part_d`

- **定义**：`def part_d()`
- **定义位置**：`tests/probes/m8_trial_spotcheck.py:116`（[查看源码](../../../../../tests/probes/m8_trial_spotcheck.py#L116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part d（主要调用 `print`、`WiringTestBase`、`setUp`、`mkdtemp`）
- **主要调用**：`print`、`WiringTestBase`、`setUp`、`mkdtemp`、`_patch`、`make_pkg`、`trial`、`str`、`Path`、`check`、`bool`、`get`


<a id="fn-5"></a>
### `part_d.<locals>.Failing.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/m8_trial_spotcheck.py:134`（[查看源码](../../../../../tests/probes/m8_trial_spotcheck.py#L134)）
- **种类与所属**：方法，属于类 `part_d.<locals>.Failing`（[part_d.<locals>.Failing](m8_trial_spotcheck.py.md#cls-0)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 prompt（主要调用 `PE`）
- **主要调用**：`PE`
- **可能抛出**：`PE`


<a id="fn-6"></a>
### `part_c`

- **定义**：`def part_c()`
- **定义位置**：`tests/probes/m8_trial_spotcheck.py:149`（[查看源码](../../../../../tests/probes/m8_trial_spotcheck.py#L149)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part c（主要调用 `print`、`mkdtemp`、`dict`、`run`）
- **主要调用**：`print`、`mkdtemp`、`dict`、`run`、`str`、`check`、`Path`、`export_package`、`rmtree`


<a id="fn-7"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m8_trial_spotcheck.py:172`（[查看源码](../../../../../tests/probes/m8_trial_spotcheck.py#L172)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `fn`、`check`、`type`、`print`；返回 int）
- **主要调用**：`fn`、`check`、`type`、`print`、`len`
