# `tests/test_flowpkg.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_flowpkg.py) · 行数 176 · 类 2 · 函数/方法 15

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_flowpkg.py`
- **语言/类型**：python
- **行数**：176
- **模块用途**：flowpkg 验收测试：合法包必须通过；故意写错的包必须被十项校验逐条抓出来。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
flowpkg 验收测试：合法包必须通过；故意写错的包必须被十项校验逐条抓出来。

运行：python3 tests/test_flowpkg.py
```
</details>

## 依赖导入

`os`、`shutil`、`sys`、`tempfile`、`unittest`、`flowpkg`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 14 |
| `GOOD` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'review-then-fix')` | 19 |
| `BAD` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'broken-sample')` | 20 |

## 类与继承

<a id="cls-0"></a>
### `GoodPackageCase`

- **定义位置**：`tests/test_flowpkg.py:23`（[查看源码](../../../../tests/test_flowpkg.py#L23)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_flowpkg.py`](test_flowpkg.py.md)
- **作用**：类 `GoodPackageCase`
- **方法**（12）：`setUp`、`tearDown`、`test_manifest_then_validate`、`test_workflow_hash_is_stable`、`test_tampered_file_is_caught`、`test_unsafe_schema_path_is_rejected`、`test_manifest_path_traversal_is_rejected`、`test_symlink_in_package_is_rejected`、`test_malformed_types_return_findings_not_crash`、`test_non_string_prompt_and_mode_are_findings`、`test_port_paths_types_and_gate_dependency_cycle`、`test_manifest_top_level_must_be_object`


<a id="cls-1"></a>
### `BadPackageCase`

- **定义位置**：`tests/test_flowpkg.py:161`（[查看源码](../../../../tests/test_flowpkg.py#L161)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_flowpkg.py`](test_flowpkg.py.md)
- **作用**：类 `BadPackageCase`
- **方法**（3）：`setUp`、`test_every_check_fires`、`test_no_structural_error`


## 函数与方法

<a id="fn-0"></a>
### `GoodPackageCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_flowpkg.py:24`（[查看源码](../../../../tests/test_flowpkg.py#L24)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`copytree`）
- **主要调用**：`mkdtemp`、`join`、`copytree`


<a id="fn-1"></a>
### `GoodPackageCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_flowpkg.py:29`（[查看源码](../../../../tests/test_flowpkg.py#L29)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-2"></a>
### `GoodPackageCase.test_manifest_then_validate`

- **定义**：`def test_manifest_then_validate(self)`
- **定义位置**：`tests/test_flowpkg.py:32`（[查看源码](../../../../tests/test_flowpkg.py#L32)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：manifest then validate；调用 write_manifest、assertEqual、assertTrue
- **主要调用**：`write_manifest`、`assertEqual`、`assertTrue`、`startswith`、`validate`、`str`


<a id="fn-3"></a>
### `GoodPackageCase.test_workflow_hash_is_stable`

- **定义**：`def test_workflow_hash_is_stable(self)`
- **定义位置**：`tests/test_flowpkg.py:39`（[查看源码](../../../../tests/test_flowpkg.py#L39)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：workflow hash is stable；调用 workflow_hash、assertEqual
- **主要调用**：`workflow_hash`、`assertEqual`


<a id="fn-4"></a>
### `GoodPackageCase.test_tampered_file_is_caught`

- **定义**：`def test_tampered_file_is_caught(self)`
- **定义位置**：`tests/test_flowpkg.py:44`（[查看源码](../../../../tests/test_flowpkg.py#L44)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：tampered file is caught；调用 write_manifest、join、open
- **主要调用**：`write_manifest`、`join`、`open`、`write`、`validate`、`assertIn`


<a id="fn-5"></a>
### `GoodPackageCase.test_unsafe_schema_path_is_rejected`

- **定义**：`def test_unsafe_schema_path_is_rejected(self)`
- **定义位置**：`tests/test_flowpkg.py:52`（[查看源码](../../../../tests/test_flowpkg.py#L52)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unsafe schema path is rejected；调用 join、open、write
- **主要调用**：`join`、`open`、`write`、`load_json`、`get`、`isinstance`、`assertTrue`、`dump`、`write_manifest`、`validate`、`any`


<a id="fn-6"></a>
### `GoodPackageCase.test_manifest_path_traversal_is_rejected`

- **定义**：`def test_manifest_path_traversal_is_rejected(self)`
- **定义位置**：`tests/test_flowpkg.py:76`（[查看源码](../../../../tests/test_flowpkg.py#L76)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：manifest path traversal is rejected；调用 write_manifest、join、load_json
- **主要调用**：`write_manifest`、`join`、`load_json`、`append`、`open`、`dump`、`validate`、`assertTrue`、`any`


<a id="fn-7"></a>
### `GoodPackageCase.test_symlink_in_package_is_rejected`

- **定义**：`def test_symlink_in_package_is_rejected(self)`
- **定义位置**：`tests/test_flowpkg.py:87`（[查看源码](../../../../tests/test_flowpkg.py#L87)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：symlink in package is rejected；调用 write_manifest、join、open
- **主要调用**：`write_manifest`、`join`、`open`、`write`、`lexists`、`unlink`、`symlink`、`validate`、`assertTrue`、`any`


<a id="fn-8"></a>
### `GoodPackageCase.test_malformed_types_return_findings_not_crash`

- **定义**：`def test_malformed_types_return_findings_not_crash(self)`
- **定义位置**：`tests/test_flowpkg.py:100`（[查看源码](../../../../tests/test_flowpkg.py#L100)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：malformed types return findings not crash；调用 join、load_json、get
- **主要调用**：`join`、`load_json`、`get`、`open`、`dump`、`write_manifest`、`validate`、`assertTrue`、`any`


<a id="fn-9"></a>
### `GoodPackageCase.test_non_string_prompt_and_mode_are_findings`

- **定义**：`def test_non_string_prompt_and_mode_are_findings(self)`
- **定义位置**：`tests/test_flowpkg.py:113`（[查看源码](../../../../tests/test_flowpkg.py#L113)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：non string prompt and mode are findings；调用 join、load_json、open
- **主要调用**：`join`、`load_json`、`open`、`dump`、`write_manifest`、`validate`、`assertIn`


<a id="fn-10"></a>
### `GoodPackageCase.test_port_paths_types_and_gate_dependency_cycle`

- **定义**：`def test_port_paths_types_and_gate_dependency_cycle(self)`
- **定义位置**：`tests/test_flowpkg.py:132`（[查看源码](../../../../tests/test_flowpkg.py#L132)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：port paths types and gate dependency cycle；调用 join、load_json、get
- **主要调用**：`join`、`load_json`、`get`、`append`、`open`、`dump`、`write_manifest`、`validate`、`assertIn`


<a id="fn-11"></a>
### `GoodPackageCase.test_manifest_top_level_must_be_object`

- **定义**：`def test_manifest_top_level_must_be_object(self)`
- **定义位置**：`tests/test_flowpkg.py:153`（[查看源码](../../../../tests/test_flowpkg.py#L153)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_flowpkg.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：manifest top level must be object；调用 open、join、write
- **主要调用**：`open`、`join`、`write`、`validate`、`assertTrue`、`any`


<a id="fn-12"></a>
### `BadPackageCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_flowpkg.py:162`（[查看源码](../../../../tests/test_flowpkg.py#L162)）
- **种类与所属**：方法，属于类 `BadPackageCase`（[BadPackageCase](test_flowpkg.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `validate`）
- **主要调用**：`validate`


<a id="fn-13"></a>
### `BadPackageCase.test_every_check_fires`

- **定义**：`def test_every_check_fires(self)`
- **定义位置**：`tests/test_flowpkg.py:165`（[查看源码](../../../../tests/test_flowpkg.py#L165)）
- **种类与所属**：方法，属于类 `BadPackageCase`（[BadPackageCase](test_flowpkg.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：every check fires；调用 assertIn
- **主要调用**：`assertIn`


<a id="fn-14"></a>
### `BadPackageCase.test_no_structural_error`

- **定义**：`def test_no_structural_error(self)`
- **定义位置**：`tests/test_flowpkg.py:170`（[查看源码](../../../../tests/test_flowpkg.py#L170)）
- **种类与所属**：方法，属于类 `BadPackageCase`（[BadPackageCase](test_flowpkg.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no structural error；调用 assertNotIn
- **主要调用**：`assertNotIn`
