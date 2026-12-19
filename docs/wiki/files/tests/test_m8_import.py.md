# `tests/test_m8_import.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m8_import.py) · 行数 242 · 类 7 · 函数/方法 20

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m8_import.py`
- **语言/类型**：python
- **行数**：242
- **模块用途**：M8-T2 导入体检报告与绑定 diff 的测试。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M8-T2 导入体检报告与绑定 diff 的测试。

运行：python3 tests/test_m8_import.py
只用标准库，夹具落在临时目录。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.errors`、`share.binding_diff`、`share.export`、`share.import_report`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 21 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 22 |
| `SRC_PKG` | — | `ROOT / 'examples' / 'flow-packages' / 'plan-review-fix'` | 31 |

## 类与继承

<a id="cls-0"></a>
### `ImportReportBase`

- **定义位置**：`tests/test_m8_import.py:38`（[查看源码](../../../../tests/test_m8_import.py#L38)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m8_import.py`](test_m8_import.py.md)
- **作用**：类 `ImportReportBase`
- **方法**（5）：`setUp`、`tearDown`、`edit_profile`、`add_provider`、`roles_by_name`


<a id="cls-1"></a>
### `ReportShapeTest`

- **定义位置**：`tests/test_m8_import.py:84`（[查看源码](../../../../tests/test_m8_import.py#L84)）
- **继承自**：`ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）
- **所属文件**：[`tests/test_m8_import.py`](test_m8_import.py.md)
- **作用**：类 `ReportShapeTest`
- **方法**（3）：`test_local_satisfied_pass_or_compensated`、`test_report_has_six_blocks`、`test_notes_and_text_render`


<a id="cls-2"></a>
### `RejectRulesTest`

- **定义位置**：`tests/test_m8_import.py:112`（[查看源码](../../../../tests/test_m8_import.py#L112)）
- **继承自**：`ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）
- **所属文件**：[`tests/test_m8_import.py`](test_m8_import.py.md)
- **作用**：类 `RejectRulesTest`
- **方法**（4）：`test_missing_forms_capability_is_rejected`、`test_min_version_too_high_is_rejected_with_upgrade_hint`、`test_requires_resume_unsatisfied_is_rejected_or_one_time`、`test_no_profiles_rejects_everything_honestly`


<a id="cls-3"></a>
### `RecommendationTest`

- **定义位置**：`tests/test_m8_import.py:151`（[查看源码](../../../../tests/test_m8_import.py#L151)）
- **继承自**：`ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）
- **所属文件**：[`tests/test_m8_import.py`](test_m8_import.py.md)
- **作用**：类 `RecommendationTest`
- **方法**（2）：`test_recommendations_only_from_passed_providers`、`test_no_passed_provider_says_so`


<a id="cls-4"></a>
### `BindingDiffTest`

- **定义位置**：`tests/test_m8_import.py:176`（[查看源码](../../../../tests/test_m8_import.py#L176)）
- **继承自**：`ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）
- **所属文件**：[`tests/test_m8_import.py`](test_m8_import.py.md)
- **作用**：类 `BindingDiffTest`
- **方法**（3）：`test_diff_does_not_write_binding`、`test_binding_missing_returns_none_with_reason`、`test_bad_new_text_raises`


<a id="cls-5"></a>
### `SingleFileTest`

- **定义位置**：`tests/test_m8_import.py:206`（[查看源码](../../../../tests/test_m8_import.py#L206)）
- **继承自**：`ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）
- **所属文件**：[`tests/test_m8_import.py`](test_m8_import.py.md)
- **作用**：类 `SingleFileTest`
- **方法**（1）：`test_single_file_import_reads_roles_and_notes_unknown_fields`


<a id="cls-6"></a>
### `CliTest`

- **定义位置**：`tests/test_m8_import.py:225`（[查看源码](../../../../tests/test_m8_import.py#L225)）
- **继承自**：`ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）
- **所属文件**：[`tests/test_m8_import.py`](test_m8_import.py.md)
- **作用**：类 `CliTest`
- **方法**（1）：`test_cli_exit_nonzero_on_rejected_still_prints_report`


## 函数与方法

<a id="fn-0"></a>
### `sha256`

- **定义**：`def sha256(path)`
- **定义位置**：`tests/test_m8_import.py:34`（[查看源码](../../../../tests/test_m8_import.py#L34)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sha256()`
- **作用**：函数 sha256（主要调用 `sha256`、`Path`；返回 sha256()）
- **主要调用**：`sha256`、`Path`


<a id="fn-1"></a>
### `ImportReportBase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m8_import.py:39`（[查看源码](../../../../tests/test_m8_import.py#L39)）
- **种类与所属**：方法，属于类 `ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `Path`、`mkdtemp`、`export_package`、`copytree`）
- **主要调用**：`Path`、`mkdtemp`、`export_package`、`copytree`、`glob`、`unlink`


<a id="fn-2"></a>
### `ImportReportBase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m8_import.py:51`（[查看源码](../../../../tests/test_m8_import.py#L51)）
- **种类与所属**：方法，属于类 `ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-3"></a>
### `ImportReportBase.edit_profile`

- **定义**：`def edit_profile(self, harness, mutate)`
- **定义位置**：`tests/test_m8_import.py:54`（[查看源码](../../../../tests/test_m8_import.py#L54)）
- **种类与所属**：方法，属于类 `ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `mutate` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 edit profile（主要调用 `loads`、`read_text`、`mutate`、`write_text`）
- **主要调用**：`loads`、`read_text`、`mutate`、`write_text`、`dumps`


<a id="fn-4"></a>
### `ImportReportBase.add_provider`

- **定义**：`def add_provider(self, harness, provider, *, gates_ok = True)`
- **定义位置**：`tests/test_m8_import.py:60`（[查看源码](../../../../tests/test_m8_import.py#L60)）
- **种类与所属**：方法，属于类 `ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `gates_ok` | — | `True` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 add provider（主要调用 `mkdir`、`bool`、`dumps`）
- **主要调用**：`mkdir`、`bool`、`dumps`


<a id="fn-5"></a>
### `ImportReportBase.roles_by_name`

- **定义**：`def roles_by_name(self, report)`
- **定义位置**：`tests/test_m8_import.py:80`（[查看源码](../../../../tests/test_m8_import.py#L80)）
- **种类与所属**：方法，属于类 `ImportReportBase`（[ImportReportBase](test_m8_import.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `report` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 roles by name（返回 dict）


<a id="fn-6"></a>
### `ReportShapeTest.test_local_satisfied_pass_or_compensated`

- **定义**：`def test_local_satisfied_pass_or_compensated(self)`
- **定义位置**：`tests/test_m8_import.py:85`（[查看源码](../../../../tests/test_m8_import.py#L85)）
- **种类与所属**：方法，属于类 `ReportShapeTest`（[ReportShapeTest](test_m8_import.py.md#cls-1)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：local satisfied pass or compensated；调用 build_report、assertIn、assertTrue
- **主要调用**：`build_report`、`assertIn`、`assertTrue`、`assertEqual`、`get`


<a id="fn-7"></a>
### `ReportShapeTest.test_report_has_six_blocks`

- **定义**：`def test_report_has_six_blocks(self)`
- **定义位置**：`tests/test_m8_import.py:96`（[查看源码](../../../../tests/test_m8_import.py#L96)）
- **种类与所属**：方法，属于类 `ReportShapeTest`（[ReportShapeTest](test_m8_import.py.md#cls-1)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：report has six blocks；调用 build_report、assertIn
- **主要调用**：`build_report`、`assertIn`


<a id="fn-8"></a>
### `ReportShapeTest.test_notes_and_text_render`

- **定义**：`def test_notes_and_text_render(self)`
- **定义位置**：`tests/test_m8_import.py:102`（[查看源码](../../../../tests/test_m8_import.py#L102)）
- **种类与所属**：方法，属于类 `ReportShapeTest`（[ReportShapeTest](test_m8_import.py.md#cls-1)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：notes and text render；调用 build_report、str、assertIsNone
- **主要调用**：`build_report`、`str`、`assertIsNone`、`get`、`assertTrue`、`any`、`render_text`、`assertIn`、`assertNotIn`


<a id="fn-9"></a>
### `RejectRulesTest.test_missing_forms_capability_is_rejected`

- **定义**：`def test_missing_forms_capability_is_rejected(self)`
- **定义位置**：`tests/test_m8_import.py:113`（[查看源码](../../../../tests/test_m8_import.py#L113)）
- **种类与所属**：方法，属于类 `RejectRulesTest`（[RejectRulesTest](test_m8_import.py.md#cls-2)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing forms capability is rejected；调用 edit_profile、build_report、roles_by_name
- **主要调用**：`edit_profile`、`build_report`、`roles_by_name`、`assertEqual`、`assertIn`


<a id="fn-10"></a>
### `RejectRulesTest.test_min_version_too_high_is_rejected_with_upgrade_hint`

- **定义**：`def test_min_version_too_high_is_rejected_with_upgrade_hint(self)`
- **定义位置**：`tests/test_m8_import.py:121`（[查看源码](../../../../tests/test_m8_import.py#L121)）
- **种类与所属**：方法，属于类 `RejectRulesTest`（[RejectRulesTest](test_m8_import.py.md#cls-2)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：min version too high is rejected with upgrade hint；调用 edit_profile、build_report、roles_by_name
- **主要调用**：`edit_profile`、`build_report`、`roles_by_name`、`assertEqual`、`assertTrue`


<a id="fn-11"></a>
### `RejectRulesTest.test_requires_resume_unsatisfied_is_rejected_or_one_time`

- **定义**：`def test_requires_resume_unsatisfied_is_rejected_or_one_time(self)`
- **定义位置**：`tests/test_m8_import.py:128`（[查看源码](../../../../tests/test_m8_import.py#L128)）
- **种类与所属**：方法，属于类 `RejectRulesTest`（[RejectRulesTest](test_m8_import.py.md#cls-2)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：requires resume unsatisfied is rejected or one time；调用 edit_profile、loads、read_text
- **主要调用**：`edit_profile`、`loads`、`read_text`、`write_text`、`dumps`、`write_manifest`、`str`、`build_report`、`roles_by_name`、`assertEqual`、`assertIn`、`lower`


<a id="fn-12"></a>
### `RejectRulesTest.test_no_profiles_rejects_everything_honestly`

- **定义**：`def test_no_profiles_rejects_everything_honestly(self)`
- **定义位置**：`tests/test_m8_import.py:141`（[查看源码](../../../../tests/test_m8_import.py#L141)）
- **种类与所属**：方法，属于类 `RejectRulesTest`（[RejectRulesTest](test_m8_import.py.md#cls-2)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no profiles rejects everything honestly；调用 mkdir、build_report、assertEqual
- **主要调用**：`mkdir`、`build_report`、`assertEqual`、`assertTrue`、`assertFalse`


<a id="fn-13"></a>
### `RecommendationTest.test_recommendations_only_from_passed_providers`

- **定义**：`def test_recommendations_only_from_passed_providers(self)`
- **定义位置**：`tests/test_m8_import.py:152`（[查看源码](../../../../tests/test_m8_import.py#L152)）
- **种类与所属**：方法，属于类 `RecommendationTest`（[RecommendationTest](test_m8_import.py.md#cls-3)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：recommendations only from passed providers；调用 add_provider、build_report、assertTrue
- **主要调用**：`add_provider`、`build_report`、`assertTrue`、`items`、`assertIsNotNone`、`assertEqual`、`get`、`assertFalse`、`any`、`values`


<a id="fn-14"></a>
### `RecommendationTest.test_no_passed_provider_says_so`

- **定义**：`def test_no_passed_provider_says_so(self)`
- **定义位置**：`tests/test_m8_import.py:166`（[查看源码](../../../../tests/test_m8_import.py#L166)）
- **种类与所属**：方法，属于类 `RecommendationTest`（[RecommendationTest](test_m8_import.py.md#cls-3)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no passed provider says so；调用 build_report、assertEqual、items
- **主要调用**：`build_report`、`assertEqual`、`items`、`assertIsNone`


<a id="fn-15"></a>
### `BindingDiffTest.test_diff_does_not_write_binding`

- **定义**：`def test_diff_does_not_write_binding(self)`
- **定义位置**：`tests/test_m8_import.py:177`（[查看源码](../../../../tests/test_m8_import.py#L177)）
- **种类与所属**：方法，属于类 `BindingDiffTest`（[BindingDiffTest](test_m8_import.py.md#cls-4)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：diff does not write binding；调用 add_provider、write_text、sha256
- **主要调用**：`add_provider`、`write_text`、`sha256`、`stat`、`build_report`、`str`、`assertEqual`、`assertTrue`、`get`、`assertIn`


<a id="fn-16"></a>
### `BindingDiffTest.test_binding_missing_returns_none_with_reason`

- **定义**：`def test_binding_missing_returns_none_with_reason(self)`
- **定义位置**：`tests/test_m8_import.py:194`（[查看源码](../../../../tests/test_m8_import.py#L194)）
- **种类与所属**：方法，属于类 `BindingDiffTest`（[BindingDiffTest](test_m8_import.py.md#cls-4)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：binding missing returns none with reason；调用 diff_binding、str、assertIsNone
- **主要调用**：`diff_binding`、`str`、`assertIsNone`、`assertIn`


<a id="fn-17"></a>
### `BindingDiffTest.test_bad_new_text_raises`

- **定义**：`def test_bad_new_text_raises(self)`
- **定义位置**：`tests/test_m8_import.py:199`（[查看源码](../../../../tests/test_m8_import.py#L199)）
- **种类与所属**：方法，属于类 `BindingDiffTest`（[BindingDiffTest](test_m8_import.py.md#cls-4)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：bad new text raises；调用 write_text、assertRaises、diff_binding
- **主要调用**：`write_text`、`assertRaises`、`diff_binding`、`str`


<a id="fn-18"></a>
### `SingleFileTest.test_single_file_import_reads_roles_and_notes_unknown_fields`

- **定义**：`def test_single_file_import_reads_roles_and_notes_unknown_fields(self)`
- **定义位置**：`tests/test_m8_import.py:207`（[查看源码](../../../../tests/test_m8_import.py#L207)）
- **种类与所属**：方法，属于类 `SingleFileTest`（[SingleFileTest](test_m8_import.py.md#cls-5)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：single file import reads roles and notes unknown fields；调用 write_text、build_report、assertEqual
- **主要调用**：`write_text`、`build_report`、`assertEqual`、`join`、`assertIn`


<a id="fn-19"></a>
### `CliTest.test_cli_exit_nonzero_on_rejected_still_prints_report`

- **定义**：`def test_cli_exit_nonzero_on_rejected_still_prints_report(self)`
- **定义位置**：`tests/test_m8_import.py:226`（[查看源码](../../../../tests/test_m8_import.py#L226)）
- **种类与所属**：方法，属于类 `CliTest`（[CliTest](test_m8_import.py.md#cls-6)）；类基类：`ImportReportBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：cli exit nonzero on rejected still prints report；调用 edit_profile、dict、run
- **主要调用**：`edit_profile`、`dict`、`run`、`str`、`assertNotEqual`、`loads`、`assertTrue`、`any`
