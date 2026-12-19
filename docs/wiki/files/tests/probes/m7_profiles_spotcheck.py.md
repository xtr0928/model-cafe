# `tests/probes/m7_profiles_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_profiles_spotcheck.py) · 行数 296 · 类 0 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_profiles_spotcheck.py`
- **语言/类型**：python
- **行数**：296
- **模块用途**：M7-T1 provider 档案与体检接线的独立抽查（主会话写）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T1 provider 档案与体检接线的独立抽查（主会话写）。

用法：python3 tests/probes/m7_profiles_spotcheck.py

按 M7 契约第 3、4 节与 tasks/m7/T1-profiles.md 的契约条文断言，
夹具全部自建（临时目录），不复用 tests/test_m7_profiles.py 的判定代码。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sys`、`tempfile`、`pathlib`、`core.errors`、`providers`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 18 |
| `PASS` | — | `[]` | 25 |
| `FAIL` | — | `[]` | 26 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, ok, detail = '')`
- **定义位置**：`tests/probes/m7_profiles_spotcheck.py:29`（[查看源码](../../../../../tests/probes/m7_profiles_spotcheck.py#L29)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `ok` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `append`、`print`）
- **主要调用**：`append`、`print`


<a id="fn-1"></a>
### `raises_precondition`

- **定义**：`def raises_precondition(fn, *args, **kwargs)`
- **定义位置**：`tests/probes/m7_profiles_spotcheck.py:38`（[查看源码](../../../../../tests/probes/m7_profiles_spotcheck.py#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fn` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 raises precondition（主要调用 `fn`、`str`、`type`；返回 tuple）
- **主要调用**：`fn`、`str`、`type`


<a id="fn-2"></a>
### `write_json`

- **定义**：`def write_json(path, obj)`
- **定义位置**：`tests/probes/m7_profiles_spotcheck.py:48`（[查看源码](../../../../../tests/probes/m7_profiles_spotcheck.py#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：写入 json（主要调用 `Path`、`mkdir`、`write_text`、`dumps`；返回 变量 path）
- **主要调用**：`Path`、`mkdir`、`write_text`、`dumps`


<a id="fn-3"></a>
### `make_profiles`

- **定义**：`def make_profiles(tmp)`
- **定义位置**：`tests/probes/m7_profiles_spotcheck.py:55`（[查看源码](../../../../../tests/probes/m7_profiles_spotcheck.py#L55)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 root`
- **作用**：一个临时 profiles 目录：默认档案 + 两个 provider 档案。
- **主要调用**：`Path`、`mkdir`、`write_json`

<details><summary>docstring / 说明原文</summary>

```text
一个临时 profiles 目录：默认档案 + 两个 provider 档案。
```
</details>


<a id="fn-4"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_profiles_spotcheck.py:90`（[查看源码](../../../../../tests/probes/m7_profiles_spotcheck.py#L90)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `mkdtemp`、`make_profiles`、`check`、`callable`；返回 int）
- **主要调用**：`mkdtemp`、`make_profiles`、`check`、`callable`、`getattr`、`tuple`、`repr`、`Path`、`provider_profile_path`、`str`、`has_provider_profile`、`load_provider_profile`


<a id="fn-5"></a>
### `_guarded`

- **定义**：`def _guarded()`
- **定义位置**：`tests/probes/m7_profiles_spotcheck.py:287`（[查看源码](../../../../../tests/probes/m7_profiles_spotcheck.py#L287)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `main() | int`
- **作用**：内部辅助 guarded（主要调用 `main`、`print`、`type`；返回 main()/int）
- **主要调用**：`main`、`print`、`type`
