# `tests/test_m3_preflight.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m3_preflight.py) · 行数 351 · 类 3 · 函数/方法 21

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m3_preflight.py`
- **语言/类型**：python
- **行数**：351
- **模块用途**：本机绑定与体检验收测试（契约第 6、7 节；任务书 T2 验收 8 项）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
本机绑定与体检验收测试（契约第 6、7 节；任务书 T2 验收 8 项）。

读写都在 tempfile 建的临时目录里做；唯一读工作区的地方是
platform/profiles/kimi.json（契约第 7 节定稿的能力档案）。

运行：python3 tests/test_m3_preflight.py
```
</details>

## 依赖导入

`json`、`os`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.errors`、`runner.binding`、`runner.preflight`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 18 |
| `PROFILES_DIR` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 30 |
| `PLATFORM_TOML` | — | `'schema = 1\\n\\n[defaults]\\ntimeout_s = 900\\nmax_steps = 60\\nworktree_root = "~/.platform/…` | 32 |

## 类与继承

<a id="cls-0"></a>
### `FakeFlow`

- **定义位置**：`tests/test_m3_preflight.py:49`（[查看源码](../../../../tests/test_m3_preflight.py#L49)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m3_preflight.py`](test_m3_preflight.py.md)
- **作用**：最小工作流替身：只带 roles（角色名 -> needs）。
- **方法**（1）：`__init__`

<details><summary>docstring / 说明原文</summary>

```text
最小工作流替身：只带 roles（角色名 -> needs）。
```
</details>


<a id="cls-1"></a>
### `BindingTest`

- **定义位置**：`tests/test_m3_preflight.py:56`（[查看源码](../../../../tests/test_m3_preflight.py#L56)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m3_preflight.py`](test_m3_preflight.py.md)
- **作用**：类 `BindingTest`
- **方法**（6）：`setUp`、`test_01_load_binding_reads_contract_shape`、`test_02_load_binding_missing_file_raises`、`test_03_load_binding_without_role_raises`、`test_04_resolve_role`、`test_05_secret_value_in_env_is_refused`


<a id="cls-2"></a>
### `PreflightTest`

- **定义位置**：`tests/test_m3_preflight.py:125`（[查看源码](../../../../tests/test_m3_preflight.py#L125)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m3_preflight.py`](test_m3_preflight.py.md)
- **作用**：类 `PreflightTest`
- **方法**（14）：`setUp`、`_flow`、`_profiles_without_compensation`、`test_06_prompt_and_forms_ok`、`test_07_readonly_blocked_when_compensation_unsupported`、`test_07b_readonly_allowed_via_compensation`、`test_08_readonly_allowed_with_allow_unverified`、`test_09_edit_and_plan_blocked`、`test_10_missing_profile_blocked`、`test_11_min_version_too_high_blocked`、`test_12_role_not_bound_blocked`、`test_13_every_check_has_four_fields`、`test_14_kimi_profile_matches_contract`、`test_15_no_platform_package_init`


## 函数与方法

<a id="fn-0"></a>
### `FakeFlow.__init__`

- **定义**：`def __init__(self, roles)`
- **定义位置**：`tests/test_m3_preflight.py:52`（[查看源码](../../../../tests/test_m3_preflight.py#L52)）
- **种类与所属**：方法，属于类 `FakeFlow`（[FakeFlow](test_m3_preflight.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `roles` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeFlow` 实例


<a id="fn-1"></a>
### `BindingTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m3_preflight.py:57`（[查看源码](../../../../tests/test_m3_preflight.py#L57)）
- **种类与所属**：方法，属于类 `BindingTest`（[BindingTest](test_m3_preflight.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `TemporaryDirectory`、`addCleanup`、`Path`、`write_text`）
- **主要调用**：`TemporaryDirectory`、`addCleanup`、`Path`、`write_text`


<a id="fn-2"></a>
### `BindingTest.test_01_load_binding_reads_contract_shape`

- **定义**：`def test_01_load_binding_reads_contract_shape(self)`
- **定义位置**：`tests/test_m3_preflight.py:65`（[查看源码](../../../../tests/test_m3_preflight.py#L65)）
- **种类与所属**：方法，属于类 `BindingTest`（[BindingTest](test_m3_preflight.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 load binding reads contract shape；调用 load_binding、assertIsInstance、assertEqual
- **主要调用**：`load_binding`、`assertIsInstance`、`assertEqual`、`sorted`、`str`、`resolve`


<a id="fn-3"></a>
### `BindingTest.test_02_load_binding_missing_file_raises`

- **定义**：`def test_02_load_binding_missing_file_raises(self)`
- **定义位置**：`tests/test_m3_preflight.py:84`（[查看源码](../../../../tests/test_m3_preflight.py#L84)）
- **种类与所属**：方法，属于类 `BindingTest`（[BindingTest](test_m3_preflight.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 load binding missing file raises；调用 assertRaises、load_binding、assertEqual
- **主要调用**：`assertRaises`、`load_binding`、`assertEqual`


<a id="fn-4"></a>
### `BindingTest.test_03_load_binding_without_role_raises`

- **定义**：`def test_03_load_binding_without_role_raises(self)`
- **定义位置**：`tests/test_m3_preflight.py:92`（[查看源码](../../../../tests/test_m3_preflight.py#L92)）
- **种类与所属**：方法，属于类 `BindingTest`（[BindingTest](test_m3_preflight.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 load binding without role raises；调用 write_text、assertRaises、load_binding
- **主要调用**：`write_text`、`assertRaises`、`load_binding`、`assertEqual`


<a id="fn-5"></a>
### `BindingTest.test_04_resolve_role`

- **定义**：`def test_04_resolve_role(self)`
- **定义位置**：`tests/test_m3_preflight.py:100`（[查看源码](../../../../tests/test_m3_preflight.py#L100)）
- **种类与所属**：方法，属于类 `BindingTest`（[BindingTest](test_m3_preflight.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：04 resolve role；调用 load_binding、resolve_role、assertIsInstance
- **主要调用**：`load_binding`、`resolve_role`、`assertIsInstance`、`assertEqual`、`assertRaises`


<a id="fn-6"></a>
### `BindingTest.test_05_secret_value_in_env_is_refused`

- **定义**：`def test_05_secret_value_in_env_is_refused(self)`
- **定义位置**：`tests/test_m3_preflight.py:112`（[查看源码](../../../../tests/test_m3_preflight.py#L112)）
- **种类与所属**：方法，属于类 `BindingTest`（[BindingTest](test_m3_preflight.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：05 secret value in env is refused；调用 write_text、assertRaises、load_binding
- **主要调用**：`write_text`、`assertRaises`、`load_binding`、`assertEqual`、`assertNotIn`


<a id="fn-7"></a>
### `PreflightTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m3_preflight.py:126`（[查看源码](../../../../tests/test_m3_preflight.py#L126)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `TemporaryDirectory`、`addCleanup`、`Path`、`write_text`）
- **主要调用**：`TemporaryDirectory`、`addCleanup`、`Path`、`write_text`、`load_binding`


<a id="fn-8"></a>
### `PreflightTest._flow`

- **定义**：`def _flow(self, needs)`
- **定义位置**：`tests/test_m3_preflight.py:134`（[查看源码](../../../../tests/test_m3_preflight.py#L134)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `needs` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `FakeFlow()`
- **作用**：内部辅助 flow（主要调用 `FakeFlow`、`tuple`；返回 FakeFlow()）
- **主要调用**：`FakeFlow`、`tuple`


<a id="fn-9"></a>
### `PreflightTest._profiles_without_compensation`

- **定义**：`def _profiles_without_compensation(self)`
- **定义位置**：`tests/test_m3_preflight.py:137`（[查看源码](../../../../tests/test_m3_preflight.py#L137)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `str`
- **作用**：临时 profiles 目录：把 kimi 档案的补偿档改回「不支持」。
- **主要调用**：`mkdir`、`loads`、`Path`、`dumps`、`str`

<details><summary>docstring / 说明原文</summary>

```text
临时 profiles 目录：把 kimi 档案的补偿档改回「不支持」。

用来钉住规则本身：补偿档不支持时 readonly 必须仍然被拦。
```
</details>


<a id="fn-10"></a>
### `PreflightTest.test_06_prompt_and_forms_ok`

- **定义**：`def test_06_prompt_and_forms_ok(self)`
- **定义位置**：`tests/test_m3_preflight.py:152`（[查看源码](../../../../tests/test_m3_preflight.py#L152)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：06 prompt and forms ok；调用 preflight、_flow、assertIsInstance
- **主要调用**：`preflight`、`_flow`、`assertIsInstance`、`assertTrue`、`assertEqual`


<a id="fn-11"></a>
### `PreflightTest.test_07_readonly_blocked_when_compensation_unsupported`

- **定义**：`def test_07_readonly_blocked_when_compensation_unsupported(self)`
- **定义位置**：`tests/test_m3_preflight.py:164`（[查看源码](../../../../tests/test_m3_preflight.py#L164)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：07 readonly blocked when compensation unsupported；调用 assertRaises、preflight、_flow
- **主要调用**：`assertRaises`、`preflight`、`_flow`、`_profiles_without_compensation`、`assertEqual`、`assertIn`


<a id="fn-12"></a>
### `PreflightTest.test_07b_readonly_allowed_via_compensation`

- **定义**：`def test_07b_readonly_allowed_via_compensation(self)`
- **定义位置**：`tests/test_m3_preflight.py:176`（[查看源码](../../../../tests/test_m3_preflight.py#L176)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：07b readonly allowed via compensation；调用 preflight、_flow、assertTrue
- **主要调用**：`preflight`、`_flow`、`assertTrue`、`assertEqual`、`assertIn`、`join`


<a id="fn-13"></a>
### `PreflightTest.test_08_readonly_allowed_with_allow_unverified`

- **定义**：`def test_08_readonly_allowed_with_allow_unverified(self)`
- **定义位置**：`tests/test_m3_preflight.py:194`（[查看源码](../../../../tests/test_m3_preflight.py#L194)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：08 readonly allowed with allow unverified；调用 preflight、_flow、assertTrue
- **主要调用**：`preflight`、`_flow`、`assertTrue`、`assertIn`、`assertEqual`、`join`


<a id="fn-14"></a>
### `PreflightTest.test_09_edit_and_plan_blocked`

- **定义**：`def test_09_edit_and_plan_blocked(self)`
- **定义位置**：`tests/test_m3_preflight.py:212`（[查看源码](../../../../tests/test_m3_preflight.py#L212)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：09 edit and plan blocked；调用 subTest、assertRaises、preflight
- **主要调用**：`subTest`、`assertRaises`、`preflight`、`_flow`、`assertEqual`、`assertIn`


<a id="fn-15"></a>
### `PreflightTest.test_10_missing_profile_blocked`

- **定义**：`def test_10_missing_profile_blocked(self)`
- **定义位置**：`tests/test_m3_preflight.py:225`（[查看源码](../../../../tests/test_m3_preflight.py#L225)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：10 missing profile blocked；调用 mkdir、assertRaises、preflight
- **主要调用**：`mkdir`、`assertRaises`、`preflight`、`_flow`、`str`、`assertEqual`、`assertIn`


<a id="fn-16"></a>
### `PreflightTest.test_11_min_version_too_high_blocked`

- **定义**：`def test_11_min_version_too_high_blocked(self)`
- **定义位置**：`tests/test_m3_preflight.py:239`（[查看源码](../../../../tests/test_m3_preflight.py#L239)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：11 min version too high blocked；调用 mkdir、dumps、write_text
- **主要调用**：`mkdir`、`dumps`、`write_text`、`load_binding`、`assertRaises`、`preflight`、`_flow`、`str`、`assertEqual`、`assertIn`


<a id="fn-17"></a>
### `PreflightTest.test_12_role_not_bound_blocked`

- **定义**：`def test_12_role_not_bound_blocked(self)`
- **定义位置**：`tests/test_m3_preflight.py:295`（[查看源码](../../../../tests/test_m3_preflight.py#L295)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：12 role not bound blocked；调用 FakeFlow、assertRaises、preflight
- **主要调用**：`FakeFlow`、`assertRaises`、`preflight`、`assertEqual`、`assertIn`


<a id="fn-18"></a>
### `PreflightTest.test_13_every_check_has_four_fields`

- **定义**：`def test_13_every_check_has_four_fields(self)`
- **定义位置**：`tests/test_m3_preflight.py:303`（[查看源码](../../../../tests/test_m3_preflight.py#L303)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：13 every check has four fields；调用 preflight、_flow、assertTrue
- **主要调用**：`preflight`、`_flow`、`assertTrue`、`assertIsInstance`、`hasattr`、`assertIn`


<a id="fn-19"></a>
### `PreflightTest.test_14_kimi_profile_matches_contract`

- **定义**：`def test_14_kimi_profile_matches_contract(self)`
- **定义位置**：`tests/test_m3_preflight.py:322`（[查看源码](../../../../tests/test_m3_preflight.py#L322)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：14 kimi profile matches contract；调用 load_profile、assertEqual、assertFalse
- **主要调用**：`load_profile`、`assertEqual`、`assertFalse`


<a id="fn-20"></a>
### `PreflightTest.test_15_no_platform_package_init`

- **定义**：`def test_15_no_platform_package_init(self)`
- **定义位置**：`tests/test_m3_preflight.py:346`（[查看源码](../../../../tests/test_m3_preflight.py#L346)）
- **种类与所属**：方法，属于类 `PreflightTest`（[PreflightTest](test_m3_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：15 no platform package init；调用 assertFalse、exists、join
- **主要调用**：`assertFalse`、`exists`、`join`
