# `tests/test_m9_dsh.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m9_dsh.py) · 行数 193 · 类 2 · 函数/方法 12

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m9_dsh.py`
- **语言/类型**：python
- **行数**：193
- **模块用途**：M9-T3 DSH 一次性驱动的测试（不起真实 DSH）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9-T3 DSH 一次性驱动的测试（不起真实 DSH）。

运行：python3 tests/test_m9_dsh.py
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.errors`、`core.events`、`host.dsh`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 18 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 19 |
| `FAKE_DSH` | — | `'#!/usr/bin/env python3\\nimport json, os, sys\\nreport = os.environ.get("FAKE_DSH_REPORT")…` | 29 |

## 类与继承

<a id="cls-0"></a>
### `ArgvCase`

- **定义位置**：`tests/test_m9_dsh.py:41`（[查看源码](../../../../tests/test_m9_dsh.py#L41)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dsh.py`](test_m9_dsh.py.md)
- **作用**：类 `ArgvCase`
- **方法**（5）：`test_readonly_args`、`test_edit_args`、`test_never_danger_full_access_any_path`、`test_patch_overlay_shape`、`test_parse_event_lines_types_closed`


<a id="cls-1"></a>
### `SessionCase`

- **定义位置**：`tests/test_m9_dsh.py:101`（[查看源码](../../../../tests/test_m9_dsh.py#L101)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dsh.py`](test_m9_dsh.py.md)
- **作用**：类 `SessionCase`
- **方法**（7）：`setUp`、`tearDown`、`make`、`test_missing_api_key_raises_and_names_variable`、`test_prompt_once_then_second_raises`、`test_requires_resume_rejected`、`test_events_and_overlay_written`


## 函数与方法

<a id="fn-0"></a>
### `ArgvCase.test_readonly_args`

- **定义**：`def test_readonly_args(self)`
- **定义位置**：`tests/test_m9_dsh.py:42`（[查看源码](../../../../tests/test_m9_dsh.py#L42)）
- **种类与所属**：方法，属于类 `ArgvCase`（[ArgvCase](test_m9_dsh.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：readonly args；调用 build_argv、assertIn、assertEqual
- **主要调用**：`build_argv`、`assertIn`、`assertEqual`、`index`


<a id="fn-1"></a>
### `ArgvCase.test_edit_args`

- **定义**：`def test_edit_args(self)`
- **定义位置**：`tests/test_m9_dsh.py:50`（[查看源码](../../../../tests/test_m9_dsh.py#L50)）
- **种类与所属**：方法，属于类 `ArgvCase`（[ArgvCase](test_m9_dsh.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：edit args；调用 build_argv、assertEqual、index
- **主要调用**：`build_argv`、`assertEqual`、`index`


<a id="fn-2"></a>
### `ArgvCase.test_never_danger_full_access_any_path`

- **定义**：`def test_never_danger_full_access_any_path(self)`
- **定义位置**：`tests/test_m9_dsh.py:55`（[查看源码](../../../../tests/test_m9_dsh.py#L55)）
- **种类与所属**：方法，属于类 `ArgvCase`（[ArgvCase](test_m9_dsh.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：never danger full access any path；调用 build_argv、assertNotIn、join
- **主要调用**：`build_argv`、`assertNotIn`、`join`、`assertRaises`


<a id="fn-3"></a>
### `ArgvCase.test_patch_overlay_shape`

- **定义**：`def test_patch_overlay_shape(self)`
- **定义位置**：`tests/test_m9_dsh.py:64`（[查看源码](../../../../tests/test_m9_dsh.py#L64)）
- **种类与所属**：方法，属于类 `ArgvCase`（[ArgvCase](test_m9_dsh.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：patch overlay shape；调用 mkdtemp、build_overlay、join
- **主要调用**：`mkdtemp`、`build_overlay`、`join`、`loads`、`Path`、`assertEqual`、`rmtree`


<a id="fn-4"></a>
### `ArgvCase.test_parse_event_lines_types_closed`

- **定义**：`def test_parse_event_lines_types_closed(self)`
- **定义位置**：`tests/test_m9_dsh.py:83`（[查看源码](../../../../tests/test_m9_dsh.py#L83)）
- **种类与所属**：方法，属于类 `ArgvCase`（[ArgvCase](test_m9_dsh.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：parse event lines types closed；调用 dumps、parse_event_line、assertIsNone
- **主要调用**：`dumps`、`parse_event_line`、`assertIsNone`、`assertIn`、`assertEqual`


<a id="fn-5"></a>
### `SessionCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m9_dsh.py:102`（[查看源码](../../../../tests/test_m9_dsh.py#L102)）
- **种类与所属**：方法，属于类 `SessionCase`（[SessionCase](test_m9_dsh.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `Path`、`mkdtemp`、`write_text`、`chmod`）
- **主要调用**：`Path`、`mkdtemp`、`write_text`、`chmod`、`EventStore`、`str`、`mkdir`


<a id="fn-6"></a>
### `SessionCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m9_dsh.py:112`（[查看源码](../../../../tests/test_m9_dsh.py#L112)）
- **种类与所属**：方法，属于类 `SessionCase`（[SessionCase](test_m9_dsh.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-7"></a>
### `SessionCase.make`

- **定义**：`def make(self, mode = 'readonly', env = None, mcp = None)`
- **定义位置**：`tests/test_m9_dsh.py:119`（[查看源码](../../../../tests/test_m9_dsh.py#L119)）
- **种类与所属**：方法，属于类 `SessionCase`（[SessionCase](test_m9_dsh.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode` | — | `'readonly'` | 位置参数 | 否 | — |
  | `env` | — | `None` | 位置参数 | 否 | — |
  | `mcp` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `DshSession()`
- **作用**：方法 make（主要调用 `dict`、`setdefault`、`str`、`DshSession`；返回 DshSession()）
- **主要调用**：`dict`、`setdefault`、`str`、`DshSession`


<a id="fn-8"></a>
### `SessionCase.test_missing_api_key_raises_and_names_variable`

- **定义**：`def test_missing_api_key_raises_and_names_variable(self)`
- **定义位置**：`tests/test_m9_dsh.py:133`（[查看源码](../../../../tests/test_m9_dsh.py#L133)）
- **种类与所属**：方法，属于类 `SessionCase`（[SessionCase](test_m9_dsh.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing api key raises and names variable；调用 dict、pop、make
- **主要调用**：`dict`、`pop`、`make`、`assertRaises`、`start`、`assertIn`、`assertEqual`


<a id="fn-9"></a>
### `SessionCase.test_prompt_once_then_second_raises`

- **定义**：`def test_prompt_once_then_second_raises(self)`
- **定义位置**：`tests/test_m9_dsh.py:142`（[查看源码](../../../../tests/test_m9_dsh.py#L142)）
- **种类与所属**：方法，属于类 `SessionCase`（[SessionCase](test_m9_dsh.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：prompt once then second raises；调用 dict、str、make
- **主要调用**：`dict`、`str`、`make`、`start`、`prompt`、`assertEqual`、`assertIn`、`assertRaises`


<a id="fn-10"></a>
### `SessionCase.test_requires_resume_rejected`

- **定义**：`def test_requires_resume_rejected(self)`
- **定义位置**：`tests/test_m9_dsh.py:155`（[查看源码](../../../../tests/test_m9_dsh.py#L155)）
- **种类与所属**：方法，属于类 `SessionCase`（[SessionCase](test_m9_dsh.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：requires resume rejected；调用 dict、make、assertRaises
- **主要调用**：`dict`、`make`、`assertRaises`、`start`、`assertIn`


<a id="fn-11"></a>
### `SessionCase.test_events_and_overlay_written`

- **定义**：`def test_events_and_overlay_written(self)`
- **定义位置**：`tests/test_m9_dsh.py:164`（[查看源码](../../../../tests/test_m9_dsh.py#L164)）
- **种类与所属**：方法，属于类 `SessionCase`（[SessionCase](test_m9_dsh.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：events and overlay written；调用 dict、str、make
- **主要调用**：`dict`、`str`、`make`、`start`、`prompt`、`assertEqual`、`frames_path`、`assertTrue`、`is_file`、`loads`、`read_text`、`assertIn`
