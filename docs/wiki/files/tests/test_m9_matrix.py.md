# `tests/test_m9_matrix.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m9_matrix.py) · 行数 163 · 类 5 · 函数/方法 13

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m9_matrix.py`
- **语言/类型**：python
- **行数**：163
- **模块用途**：M9-T4 能力档案与能力矩阵的测试。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9-T4 能力档案与能力矩阵的测试。

运行：python3 tests/test_m9_matrix.py
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`re`、`subprocess`、`sys`、`unittest`、`pathlib`、`types`、`host.dialects`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 19 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 20 |
| `PROFILES` | — | `PLATFORM_DIR / 'profiles'` | 27 |
| `HARNESSES` | — | `('zcode', 'qoder', 'mcode', 'dsh')` | 28 |
| `MATRIX` | — | `ROOT / 'reference' / 'notes' / 'M9-能力矩阵.md'` | 29 |
| `VALUES` | — | `('实测通过', '实测不通过', '未验证')` | 30 |
| `PATH_RE` | — | `re.compile('(tests/probes/logs/[A-Za-z0-9_./\\\\-]+)')` | 31 |
| `SECRET_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}')` | 32 |

## 类与继承

<a id="cls-0"></a>
### `ProfileCase`

- **定义位置**：`tests/test_m9_matrix.py:35`（[查看源码](../../../../tests/test_m9_matrix.py#L35)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_matrix.py`](test_m9_matrix.py.md)
- **作用**：类 `ProfileCase`
- **方法**（5）：`test_four_profiles_load`、`test_no_contract_tested_without_existing_evidence`、`test_all_evidence_paths_exist`、`test_no_secret_values`、`test_dsh_profile_says_one_shot`


<a id="cls-1"></a>
### `MatrixCase`

- **定义位置**：`tests/test_m9_matrix.py:85`（[查看源码](../../../../tests/test_m9_matrix.py#L85)）
- **继承自**：`unittest.TestCase`
- **装饰器**：`@unittest.skipUnless(MATRIX.is_file(), '需要本地 reference/notes/M9-能力矩阵.md（该目录不进公开仓库）')`
- **所属文件**：[`tests/test_m9_matrix.py`](test_m9_matrix.py.md)
- **作用**：类 `MatrixCase`
- **方法**（4）：`parse`、`test_every_cell_has_only_three_values`、`test_tested_cells_point_to_existing_evidence`、`test_claude_and_codex_rows_say_unsupported`


<a id="cls-2"></a>
### `UnverifiedIsNotUsableCase`

- **定义位置**：`tests/test_m9_matrix.py:123`（[查看源码](../../../../tests/test_m9_matrix.py#L123)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_matrix.py`](test_m9_matrix.py.md)
- **作用**：类 `UnverifiedIsNotUsableCase`
- **方法**（1）：`test_unverified_capability_blocks_or_downgrades_not_silent`


<a id="cls-3"></a>
### `SkeletonCase`

- **定义位置**：`tests/test_m9_matrix.py:134`（[查看源码](../../../../tests/test_m9_matrix.py#L134)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_matrix.py`](test_m9_matrix.py.md)
- **作用**：类 `SkeletonCase`
- **方法**（2）：`test_claude_codex_import_and_are_empty`、`test_not_registered`


<a id="cls-4"></a>
### `RegressionCase`

- **定义位置**：`tests/test_m9_matrix.py:152`（[查看源码](../../../../tests/test_m9_matrix.py#L152)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_matrix.py`](test_m9_matrix.py.md)
- **作用**：类 `RegressionCase`
- **方法**（1）：`test_kimi_preflight_still_passes`


## 函数与方法

<a id="fn-0"></a>
### `ProfileCase.test_four_profiles_load`

- **定义**：`def test_four_profiles_load(self)`
- **定义位置**：`tests/test_m9_matrix.py:36`（[查看源码](../../../../tests/test_m9_matrix.py#L36)）
- **种类与所属**：方法，属于类 `ProfileCase`（[ProfileCase](test_m9_matrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：four profiles load；调用 load_profile、str、assertEqual
- **主要调用**：`load_profile`、`str`、`assertEqual`、`get`、`assertIn`


<a id="fn-1"></a>
### `ProfileCase.test_no_contract_tested_without_existing_evidence`

- **定义**：`def test_no_contract_tested_without_existing_evidence(self)`
- **定义位置**：`tests/test_m9_matrix.py:42`（[查看源码](../../../../tests/test_m9_matrix.py#L42)）
- **种类与所属**：方法，属于类 `ProfileCase`（[ProfileCase](test_m9_matrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no contract tested without existing evidence；调用 loads、get、items
- **主要调用**：`loads`、`get`、`items`、`assertTrue`


<a id="fn-2"></a>
### `ProfileCase.test_all_evidence_paths_exist`

- **定义**：`def test_all_evidence_paths_exist(self)`
- **定义位置**：`tests/test_m9_matrix.py:55`（[查看源码](../../../../tests/test_m9_matrix.py#L55)）
- **种类与所属**：方法，属于类 `ProfileCase`（[ProfileCase](test_m9_matrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：all evidence paths exist；调用 loads、get、assertTrue
- **主要调用**：`loads`、`get`、`assertTrue`


<a id="fn-3"></a>
### `ProfileCase.test_no_secret_values`

- **定义**：`def test_no_secret_values(self)`
- **定义位置**：`tests/test_m9_matrix.py:62`（[查看源码](../../../../tests/test_m9_matrix.py#L62)）
- **种类与所属**：方法，属于类 `ProfileCase`（[ProfileCase](test_m9_matrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no secret values；调用 assertIsNone、search、loads
- **主要调用**：`assertIsNone`、`search`、`loads`、`assertNotIn`、`get`、`assertRegex`、`str`


<a id="fn-4"></a>
### `ProfileCase.test_dsh_profile_says_one_shot`

- **定义**：`def test_dsh_profile_says_one_shot(self)`
- **定义位置**：`tests/test_m9_matrix.py:73`（[查看源码](../../../../tests/test_m9_matrix.py#L73)）
- **种类与所属**：方法，属于类 `ProfileCase`（[ProfileCase](test_m9_matrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：dsh profile says one shot；调用 assertIn、loads、assertIs
- **主要调用**：`assertIn`、`loads`、`assertIs`、`get`


<a id="fn-5"></a>
### `MatrixCase.parse`

- **定义**：`def parse(self)`
- **定义位置**：`tests/test_m9_matrix.py:86`（[查看源码](../../../../tests/test_m9_matrix.py#L86)）
- **种类与所属**：方法，属于类 `MatrixCase`（[MatrixCase](test_m9_matrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：方法 parse（主要调用 `read_text`、`strip`、`append`；返回 tuple）
- **主要调用**：`read_text`、`strip`、`append`


<a id="fn-6"></a>
### `MatrixCase.test_every_cell_has_only_three_values`

- **定义**：`def test_every_cell_has_only_three_values(self)`
- **定义位置**：`tests/test_m9_matrix.py:95`（[查看源码](../../../../tests/test_m9_matrix.py#L95)）
- **种类与所属**：方法，属于类 `MatrixCase`（[MatrixCase](test_m9_matrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：every cell has only three values；调用 parse、assertGreaterEqual、len
- **主要调用**：`parse`、`assertGreaterEqual`、`len`、`assertEqual`、`assertTrue`、`any`、`startswith`


<a id="fn-7"></a>
### `MatrixCase.test_tested_cells_point_to_existing_evidence`

- **定义**：`def test_tested_cells_point_to_existing_evidence(self)`
- **定义位置**：`tests/test_m9_matrix.py:104`（[查看源码](../../../../tests/test_m9_matrix.py#L104)）
- **种类与所属**：方法，属于类 `MatrixCase`（[MatrixCase](test_m9_matrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：tested cells point to existing evidence；调用 parse、findall、assertTrue
- **主要调用**：`parse`、`findall`、`assertTrue`、`startswith`、`search`


<a id="fn-8"></a>
### `MatrixCase.test_claude_and_codex_rows_say_unsupported`

- **定义**：`def test_claude_and_codex_rows_say_unsupported(self)`
- **定义位置**：`tests/test_m9_matrix.py:113`（[查看源码](../../../../tests/test_m9_matrix.py#L113)）
- **种类与所属**：方法，属于类 `MatrixCase`（[MatrixCase](test_m9_matrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：claude and codex rows say unsupported；调用 parse、enumerate、assertEqual
- **主要调用**：`parse`、`enumerate`、`assertEqual`、`len`、`assertIn`


<a id="fn-9"></a>
### `UnverifiedIsNotUsableCase.test_unverified_capability_blocks_or_downgrades_not_silent`

- **定义**：`def test_unverified_capability_blocks_or_downgrades_not_silent(self)`
- **定义位置**：`tests/test_m9_matrix.py:124`（[查看源码](../../../../tests/test_m9_matrix.py#L124)）
- **种类与所属**：方法，属于类 `UnverifiedIsNotUsableCase`（[UnverifiedIsNotUsableCase](test_m9_matrix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unverified capability blocks or downgrades not silent；调用 SimpleNamespace、evaluate、str
- **主要调用**：`SimpleNamespace`、`evaluate`、`str`、`assertFalse`、`assertTrue`


<a id="fn-10"></a>
### `SkeletonCase.test_claude_codex_import_and_are_empty`

- **定义**：`def test_claude_codex_import_and_are_empty(self)`
- **定义位置**：`tests/test_m9_matrix.py:135`（[查看源码](../../../../tests/test_m9_matrix.py#L135)）
- **种类与所属**：方法，属于类 `SkeletonCase`（[SkeletonCase](test_m9_matrix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：claude codex import and are empty；调用 assertTrue、issubclass、assertRaises
- **主要调用**：`assertTrue`、`issubclass`、`assertRaises`、`ClaudeDialect`、`CodexDialect`


<a id="fn-11"></a>
### `SkeletonCase.test_not_registered`

- **定义**：`def test_not_registered(self)`
- **定义位置**：`tests/test_m9_matrix.py:145`（[查看源码](../../../../tests/test_m9_matrix.py#L145)）
- **种类与所属**：方法，属于类 `SkeletonCase`（[SkeletonCase](test_m9_matrix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：not registered；调用 assertRaises、get_dialect
- **主要调用**：`assertRaises`、`get_dialect`


<a id="fn-12"></a>
### `RegressionCase.test_kimi_preflight_still_passes`

- **定义**：`def test_kimi_preflight_still_passes(self)`
- **定义位置**：`tests/test_m9_matrix.py:153`（[查看源码](../../../../tests/test_m9_matrix.py#L153)）
- **种类与所属**：方法，属于类 `RegressionCase`（[RegressionCase](test_m9_matrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：kimi preflight still passes；调用 dict、run、str
- **主要调用**：`dict`、`run`、`str`、`assertEqual`
