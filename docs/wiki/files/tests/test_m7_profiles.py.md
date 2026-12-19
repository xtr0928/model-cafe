# `tests/test_m7_profiles.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m7_profiles.py) · 行数 396 · 类 7 · 函数/方法 36

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m7_profiles.py`
- **语言/类型**：python
- **行数**：396
- **模块用途**：M7 T1 验收测试：provider 档案与体检接线。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7 T1 验收测试：provider 档案与体检接线。

夹具一律放 tempfile：真实 provider 档案由 T2 的探针跑出证据后再写，
本测试不许在 platform/profiles/providers/ 下建任何文件。

运行：python3 tests/test_m7_profiles.py
```
</details>

## 依赖导入

`json`、`os`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.errors`、`providers.profiles`、`runner.binding`、`runner.preflight`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 18 |
| `PROFILES_DIR` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 36 |
| `SHIPPED_PROFILE` | — | `os.path.join(PROFILES_DIR, 'kimi.json')` | 37 |

## 类与继承

<a id="cls-0"></a>
### `FakeFlow`

- **定义位置**：`tests/test_m7_profiles.py:40`（[查看源码](../../../../tests/test_m7_profiles.py#L40)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m7_profiles.py`](test_m7_profiles.py.md)
- **作用**：最小工作流替身：只带 roles（角色名 -> needs）。
- **方法**（1）：`__init__`

<details><summary>docstring / 说明原文</summary>

```text
最小工作流替身：只带 roles（角色名 -> needs）。
```
</details>


<a id="cls-1"></a>
### `TempDirCase`

- **定义位置**：`tests/test_m7_profiles.py:74`（[查看源码](../../../../tests/test_m7_profiles.py#L74)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_profiles.py`](test_m7_profiles.py.md)
- **作用**：类 `TempDirCase`
- **方法**（4）：`setUp`、`write_default`、`write_provider`、`binding`


<a id="cls-2"></a>
### `PathAndListTest`

- **定义位置**：`tests/test_m7_profiles.py:103`（[查看源码](../../../../tests/test_m7_profiles.py#L103)）
- **继承自**：`TempDirCase`（[TempDirCase](test_m7_profiles.py.md#cls-1)）
- **所属文件**：[`tests/test_m7_profiles.py`](test_m7_profiles.py.md)
- **作用**：类 `PathAndListTest`
- **方法**（4）：`test_01_provider_profile_path_shape`、`test_02_has_provider_profile`、`test_03_list_providers_missing_dir_is_empty`、`test_04_list_providers_sorted`


<a id="cls-3"></a>
### `LoadProfileTest`

- **定义位置**：`tests/test_m7_profiles.py:128`（[查看源码](../../../../tests/test_m7_profiles.py#L128)）
- **继承自**：`TempDirCase`（[TempDirCase](test_m7_profiles.py.md#cls-1)）
- **所属文件**：[`tests/test_m7_profiles.py`](test_m7_profiles.py.md)
- **作用**：类 `LoadProfileTest`
- **方法**（7）：`test_05_default_profile_unchanged`、`test_06_provider_missing_falls_back_to_default`、`test_07_provider_exists_returns_provider_profile`、`test_08_shipped_kimi_provider_still_default`、`test_09_load_provider_profile_missing_returns_none`、`test_10_load_provider_profile_broken_raises`、`test_11_load_provider_profile_not_object_raises`


<a id="cls-4"></a>
### `IdentityTest`

- **定义位置**：`tests/test_m7_profiles.py:189`（[查看源码](../../../../tests/test_m7_profiles.py#L189)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_profiles.py`](test_m7_profiles.py.md)
- **作用**：类 `IdentityTest`
- **方法**（5）：`test_12_identity_from_top_level_string`、`test_13_identity_from_top_level_object`、`test_14_identity_from_providers_list`、`test_15_identity_unknown_but_three_keys_always`、`test_16_is_provider_profile`


<a id="cls-5"></a>
### `MissingGatesTest`

- **定义位置**：`tests/test_m7_profiles.py:234`（[查看源码](../../../../tests/test_m7_profiles.py#L234)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_profiles.py`](test_m7_profiles.py.md)
- **作用**：类 `MissingGatesTest`
- **方法**（7）：`test_17_all_true_is_empty`、`test_18_missing_two_in_gate_order`、`test_19_only_explicit_true_passes`、`test_20_legacy_keys_map`、`test_21_no_verified_means_all_missing`、`test_22_verified_from_providers_list`、`test_23_new_key_wins_over_legacy_key`


<a id="cls-6"></a>
### `EvaluateGateTest`

- **定义位置**：`tests/test_m7_profiles.py:303`（[查看源码](../../../../tests/test_m7_profiles.py#L303)）
- **继承自**：`TempDirCase`（[TempDirCase](test_m7_profiles.py.md#cls-1)）
- **所属文件**：[`tests/test_m7_profiles.py`](test_m7_profiles.py.md)
- **作用**：类 `EvaluateGateTest`
- **方法**（6）：`_provider_profile`、`test_24_missing_gates_blocks_role`、`test_25_allow_unverified_does_not_release_gates`、`test_26_no_provider_profile_no_gate_entries`、`test_27_default_profile_no_gate_entries`、`test_28_provider_profile_with_all_gates_passes`


## 函数与方法

<a id="fn-0"></a>
### `FakeFlow.__init__`

- **定义**：`def __init__(self, roles)`
- **定义位置**：`tests/test_m7_profiles.py:43`（[查看源码](../../../../tests/test_m7_profiles.py#L43)）
- **种类与所属**：方法，属于类 `FakeFlow`（[FakeFlow](test_m7_profiles.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `roles` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeFlow` 实例


<a id="fn-1"></a>
### `base_profile`

- **定义**：`def base_profile(**over)`
- **定义位置**：`tests/test_m7_profiles.py:47`（[查看源码](../../../../tests/test_m7_profiles.py#L47)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**over` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 profile`
- **作用**：一份合成档案：prompt 与 forms 已实测，其余能力不声明。
- **主要调用**：`update`

<details><summary>docstring / 说明原文</summary>

```text
一份合成档案：prompt 与 forms 已实测，其余能力不声明。
```
</details>


<a id="fn-2"></a>
### `write_json`

- **定义**：`def write_json(path, payload)`
- **定义位置**：`tests/test_m7_profiles.py:68`（[查看源码](../../../../tests/test_m7_profiles.py#L68)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：写入 json（主要调用 `Path`、`mkdir`、`write_text`、`dumps`）
- **主要调用**：`Path`、`mkdir`、`write_text`、`dumps`


<a id="fn-3"></a>
### `TempDirCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m7_profiles.py:75`（[查看源码](../../../../tests/test_m7_profiles.py#L75)）
- **种类与所属**：方法，属于类 `TempDirCase`（[TempDirCase](test_m7_profiles.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `TemporaryDirectory`、`addCleanup`、`Path`、`mkdir`）
- **主要调用**：`TemporaryDirectory`、`addCleanup`、`Path`、`mkdir`


<a id="fn-4"></a>
### `TempDirCase.write_default`

- **定义**：`def write_default(self, harness = 'fakeh', profile = None)`
- **定义位置**：`tests/test_m7_profiles.py:82`（[查看源码](../../../../tests/test_m7_profiles.py#L82)）
- **种类与所属**：方法，属于类 `TempDirCase`（[TempDirCase](test_m7_profiles.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `harness` | — | `'fakeh'` | 位置参数 | 否 | — |
  | `profile` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：写入 default（主要调用 `write_json`、`base_profile`）
- **主要调用**：`write_json`、`base_profile`


<a id="fn-5"></a>
### `TempDirCase.write_provider`

- **定义**：`def write_provider(self, harness, provider, profile)`
- **定义位置**：`tests/test_m7_profiles.py:85`（[查看源码](../../../../tests/test_m7_profiles.py#L85)）
- **种类与所属**：方法，属于类 `TempDirCase`（[TempDirCase](test_m7_profiles.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：写入 provider（主要调用 `write_json`）
- **主要调用**：`write_json`


<a id="fn-6"></a>
### `TempDirCase.binding`

- **定义**：`def binding(self, role = 'writer', harness = 'fakeh', provider = None, model = None)`
- **定义位置**：`tests/test_m7_profiles.py:90`（[查看源码](../../../../tests/test_m7_profiles.py#L90)）
- **种类与所属**：方法，属于类 `TempDirCase`（[TempDirCase](test_m7_profiles.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `role` | — | `'writer'` | 位置参数 | 否 | — |
  | `harness` | — | `'fakeh'` | 位置参数 | 否 | — |
  | `provider` | — | `None` | 位置参数 | 否 | — |
  | `model` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `Binding()`
- **作用**：方法 binding（主要调用 `Binding`、`RoleBinding`；返回 Binding()）
- **主要调用**：`Binding`、`RoleBinding`


<a id="fn-7"></a>
### `PathAndListTest.test_01_provider_profile_path_shape`

- **定义**：`def test_01_provider_profile_path_shape(self)`
- **定义位置**：`tests/test_m7_profiles.py:104`（[查看源码](../../../../tests/test_m7_profiles.py#L104)）
- **种类与所属**：方法，属于类 `PathAndListTest`（[PathAndListTest](test_m7_profiles.py.md#cls-2)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 provider profile path shape；调用 provider_profile_path、assertEqual
- **主要调用**：`provider_profile_path`、`assertEqual`


<a id="fn-8"></a>
### `PathAndListTest.test_02_has_provider_profile`

- **定义**：`def test_02_has_provider_profile(self)`
- **定义位置**：`tests/test_m7_profiles.py:110`（[查看源码](../../../../tests/test_m7_profiles.py#L110)）
- **种类与所属**：方法，属于类 `PathAndListTest`（[PathAndListTest](test_m7_profiles.py.md#cls-2)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 has provider profile；调用 assertFalse、has_provider_profile、write_provider
- **主要调用**：`assertFalse`、`has_provider_profile`、`write_provider`、`base_profile`、`assertTrue`


<a id="fn-9"></a>
### `PathAndListTest.test_03_list_providers_missing_dir_is_empty`

- **定义**：`def test_03_list_providers_missing_dir_is_empty(self)`
- **定义位置**：`tests/test_m7_profiles.py:116`（[查看源码](../../../../tests/test_m7_profiles.py#L116)）
- **种类与所属**：方法，属于类 `PathAndListTest`（[PathAndListTest](test_m7_profiles.py.md#cls-2)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 list providers missing dir is empty；调用 assertEqual、list_providers
- **主要调用**：`assertEqual`、`list_providers`


<a id="fn-10"></a>
### `PathAndListTest.test_04_list_providers_sorted`

- **定义**：`def test_04_list_providers_sorted(self)`
- **定义位置**：`tests/test_m7_profiles.py:119`（[查看源码](../../../../tests/test_m7_profiles.py#L119)）
- **种类与所属**：方法，属于类 `PathAndListTest`（[PathAndListTest](test_m7_profiles.py.md#cls-2)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：04 list providers sorted；调用 write_provider、base_profile、write_json
- **主要调用**：`write_provider`、`base_profile`、`write_json`、`assertEqual`、`list_providers`


<a id="fn-11"></a>
### `LoadProfileTest.test_05_default_profile_unchanged`

- **定义**：`def test_05_default_profile_unchanged(self)`
- **定义位置**：`tests/test_m7_profiles.py:129`（[查看源码](../../../../tests/test_m7_profiles.py#L129)）
- **种类与所属**：方法，属于类 `LoadProfileTest`（[LoadProfileTest](test_m7_profiles.py.md#cls-3)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：不给 provider：与改动前逐字节一致（内容等于出厂档案原文）。
- **主要调用**：`open`、`load`、`assertEqual`、`load_profile`

<details><summary>docstring / 说明原文</summary>

```text
不给 provider：与改动前逐字节一致（内容等于出厂档案原文）。
```
</details>


<a id="fn-12"></a>
### `LoadProfileTest.test_06_provider_missing_falls_back_to_default`

- **定义**：`def test_06_provider_missing_falls_back_to_default(self)`
- **定义位置**：`tests/test_m7_profiles.py:135`（[查看源码](../../../../tests/test_m7_profiles.py#L135)）
- **种类与所属**：方法，属于类 `LoadProfileTest`（[LoadProfileTest](test_m7_profiles.py.md#cls-3)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：给了 provider 但文件不存在：仍返回默认档案。
- **主要调用**：`write_default`、`load_profile`、`str`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
给了 provider 但文件不存在：仍返回默认档案。
```
</details>


<a id="fn-13"></a>
### `LoadProfileTest.test_07_provider_exists_returns_provider_profile`

- **定义**：`def test_07_provider_exists_returns_provider_profile(self)`
- **定义位置**：`tests/test_m7_profiles.py:143`（[查看源码](../../../../tests/test_m7_profiles.py#L143)）
- **种类与所属**：方法，属于类 `LoadProfileTest`（[LoadProfileTest](test_m7_profiles.py.md#cls-3)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：给了 provider 且文件存在：返回 provider 档案。
- **主要调用**：`write_default`、`base_profile`、`write_provider`、`load_profile`、`str`、`assertEqual`、`assertNotEqual`

<details><summary>docstring / 说明原文</summary>

```text
给了 provider 且文件存在：返回 provider 档案。
```
</details>


<a id="fn-14"></a>
### `LoadProfileTest.test_08_shipped_kimi_provider_still_default`

- **定义**：`def test_08_shipped_kimi_provider_still_default(self)`
- **定义位置**：`tests/test_m7_profiles.py:154`（[查看源码](../../../../tests/test_m7_profiles.py#L154)）
- **种类与所属**：方法，属于类 `LoadProfileTest`（[LoadProfileTest](test_m7_profiles.py.md#cls-3)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：出厂档案目录下没有 providers/kimi/moonshot.json 时仍走默认档案。
- **主要调用**：`assertFalse`、`has_provider_profile`、`open`、`load`、`assertEqual`、`load_profile`

<details><summary>docstring / 说明原文</summary>

```text
出厂档案目录下没有 providers/kimi/moonshot.json 时仍走默认档案。
```
</details>


<a id="fn-15"></a>
### `LoadProfileTest.test_09_load_provider_profile_missing_returns_none`

- **定义**：`def test_09_load_provider_profile_missing_returns_none(self)`
- **定义位置**：`tests/test_m7_profiles.py:166`（[查看源码](../../../../tests/test_m7_profiles.py#L166)）
- **种类与所属**：方法，属于类 `LoadProfileTest`（[LoadProfileTest](test_m7_profiles.py.md#cls-3)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：09 load provider profile missing returns none；调用 assertIsNone、load_provider_profile、str
- **主要调用**：`assertIsNone`、`load_provider_profile`、`str`


<a id="fn-16"></a>
### `LoadProfileTest.test_10_load_provider_profile_broken_raises`

- **定义**：`def test_10_load_provider_profile_broken_raises(self)`
- **定义位置**：`tests/test_m7_profiles.py:171`（[查看源码](../../../../tests/test_m7_profiles.py#L171)）
- **种类与所属**：方法，属于类 `LoadProfileTest`（[LoadProfileTest](test_m7_profiles.py.md#cls-3)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：10 load provider profile broken raises；调用 mkdir、write_text、assertRaises
- **主要调用**：`mkdir`、`write_text`、`assertRaises`、`load_provider_profile`、`str`、`assertEqual`、`assertIn`


<a id="fn-17"></a>
### `LoadProfileTest.test_11_load_provider_profile_not_object_raises`

- **定义**：`def test_11_load_provider_profile_not_object_raises(self)`
- **定义位置**：`tests/test_m7_profiles.py:181`（[查看源码](../../../../tests/test_m7_profiles.py#L181)）
- **种类与所属**：方法，属于类 `LoadProfileTest`（[LoadProfileTest](test_m7_profiles.py.md#cls-3)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：11 load provider profile not object raises；调用 write_json、assertRaises、load_provider_profile
- **主要调用**：`write_json`、`assertRaises`、`load_provider_profile`、`str`、`assertEqual`、`assertIn`


<a id="fn-18"></a>
### `IdentityTest.test_12_identity_from_top_level_string`

- **定义**：`def test_12_identity_from_top_level_string(self)`
- **定义位置**：`tests/test_m7_profiles.py:190`（[查看源码](../../../../tests/test_m7_profiles.py#L190)）
- **种类与所属**：方法，属于类 `IdentityTest`（[IdentityTest](test_m7_profiles.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：12 identity from top level string；调用 provider_identity、assertEqual
- **主要调用**：`provider_identity`、`assertEqual`


<a id="fn-19"></a>
### `IdentityTest.test_13_identity_from_top_level_object`

- **定义**：`def test_13_identity_from_top_level_object(self)`
- **定义位置**：`tests/test_m7_profiles.py:198`（[查看源码](../../../../tests/test_m7_profiles.py#L198)）
- **种类与所属**：方法，属于类 `IdentityTest`（[IdentityTest](test_m7_profiles.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：13 identity from top level object；调用 provider_identity、assertEqual
- **主要调用**：`provider_identity`、`assertEqual`


<a id="fn-20"></a>
### `IdentityTest.test_14_identity_from_providers_list`

- **定义**：`def test_14_identity_from_providers_list(self)`
- **定义位置**：`tests/test_m7_profiles.py:206`（[查看源码](../../../../tests/test_m7_profiles.py#L206)）
- **种类与所属**：方法，属于类 `IdentityTest`（[IdentityTest](test_m7_profiles.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：14 identity from providers list；调用 provider_identity、assertEqual
- **主要调用**：`provider_identity`、`assertEqual`


<a id="fn-21"></a>
### `IdentityTest.test_15_identity_unknown_but_three_keys_always`

- **定义**：`def test_15_identity_unknown_but_three_keys_always(self)`
- **定义位置**：`tests/test_m7_profiles.py:219`（[查看源码](../../../../tests/test_m7_profiles.py#L219)）
- **种类与所属**：方法，属于类 `IdentityTest`（[IdentityTest](test_m7_profiles.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：15 identity unknown but three keys always；调用 provider_identity、assertEqual、set
- **主要调用**：`provider_identity`、`assertEqual`、`set`、`keys`


<a id="fn-22"></a>
### `IdentityTest.test_16_is_provider_profile`

- **定义**：`def test_16_is_provider_profile(self)`
- **定义位置**：`tests/test_m7_profiles.py:226`（[查看源码](../../../../tests/test_m7_profiles.py#L226)）
- **种类与所属**：方法，属于类 `IdentityTest`（[IdentityTest](test_m7_profiles.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：16 is provider profile；调用 assertTrue、is_provider_profile、assertFalse
- **主要调用**：`assertTrue`、`is_provider_profile`、`assertFalse`、`open`、`load`


<a id="fn-23"></a>
### `MissingGatesTest.test_17_all_true_is_empty`

- **定义**：`def test_17_all_true_is_empty(self)`
- **定义位置**：`tests/test_m7_profiles.py:235`（[查看源码](../../../../tests/test_m7_profiles.py#L235)）
- **种类与所属**：方法，属于类 `MissingGatesTest`（[MissingGatesTest](test_m7_profiles.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：17 all true is empty；调用 assertEqual、missing_gates
- **主要调用**：`assertEqual`、`missing_gates`


<a id="fn-24"></a>
### `MissingGatesTest.test_18_missing_two_in_gate_order`

- **定义**：`def test_18_missing_two_in_gate_order(self)`
- **定义位置**：`tests/test_m7_profiles.py:244`（[查看源码](../../../../tests/test_m7_profiles.py#L244)）
- **种类与所属**：方法，属于类 `MissingGatesTest`（[MissingGatesTest](test_m7_profiles.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：18 missing two in gate order；调用 assertEqual、missing_gates
- **主要调用**：`assertEqual`、`missing_gates`


<a id="fn-25"></a>
### `MissingGatesTest.test_19_only_explicit_true_passes`

- **定义**：`def test_19_only_explicit_true_passes(self)`
- **定义位置**：`tests/test_m7_profiles.py:250`（[查看源码](../../../../tests/test_m7_profiles.py#L250)）
- **种类与所属**：方法，属于类 `MissingGatesTest`（[MissingGatesTest](test_m7_profiles.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：字符串 "true" 与数字 1 都不算过闸。
- **主要调用**：`assertEqual`、`missing_gates`

<details><summary>docstring / 说明原文</summary>

```text
字符串 "true" 与数字 1 都不算过闸。
```
</details>


<a id="fn-26"></a>
### `MissingGatesTest.test_20_legacy_keys_map`

- **定义**：`def test_20_legacy_keys_map(self)`
- **定义位置**：`tests/test_m7_profiles.py:262`（[查看源码](../../../../tests/test_m7_profiles.py#L262)）
- **种类与所属**：方法，属于类 `MissingGatesTest`（[MissingGatesTest](test_m7_profiles.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：20 legacy keys map；调用 assertEqual、missing_gates、sorted
- **主要调用**：`assertEqual`、`missing_gates`、`sorted`、`values`


<a id="fn-27"></a>
### `MissingGatesTest.test_21_no_verified_means_all_missing`

- **定义**：`def test_21_no_verified_means_all_missing(self)`
- **定义位置**：`tests/test_m7_profiles.py:269`（[查看源码](../../../../tests/test_m7_profiles.py#L269)）
- **种类与所属**：方法，属于类 `MissingGatesTest`（[MissingGatesTest](test_m7_profiles.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：21 no verified means all missing；调用 assertEqual、missing_gates、list
- **主要调用**：`assertEqual`、`missing_gates`、`list`


<a id="fn-28"></a>
### `MissingGatesTest.test_22_verified_from_providers_list`

- **定义**：`def test_22_verified_from_providers_list(self)`
- **定义位置**：`tests/test_m7_profiles.py:273`（[查看源码](../../../../tests/test_m7_profiles.py#L273)）
- **种类与所属**：方法，属于类 `MissingGatesTest`（[MissingGatesTest](test_m7_profiles.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：22 verified from providers list；调用 assertEqual、missing_gates
- **主要调用**：`assertEqual`、`missing_gates`


<a id="fn-29"></a>
### `MissingGatesTest.test_23_new_key_wins_over_legacy_key`

- **定义**：`def test_23_new_key_wins_over_legacy_key(self)`
- **定义位置**：`tests/test_m7_profiles.py:290`（[查看源码](../../../../tests/test_m7_profiles.py#L290)）
- **种类与所属**：方法，属于类 `MissingGatesTest`（[MissingGatesTest](test_m7_profiles.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：23 new key wins over legacy key；调用 assertEqual、missing_gates
- **主要调用**：`assertEqual`、`missing_gates`


<a id="fn-30"></a>
### `EvaluateGateTest._provider_profile`

- **定义**：`def _provider_profile(self, verified)`
- **定义位置**：`tests/test_m7_profiles.py:304`（[查看源码](../../../../tests/test_m7_profiles.py#L304)）
- **种类与所属**：方法，属于类 `EvaluateGateTest`（[EvaluateGateTest](test_m7_profiles.py.md#cls-6)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `verified` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `base_profile()`
- **作用**：内部辅助 provider profile（主要调用 `base_profile`；返回 base_profile()）
- **主要调用**：`base_profile`


<a id="fn-31"></a>
### `EvaluateGateTest.test_24_missing_gates_blocks_role`

- **定义**：`def test_24_missing_gates_blocks_role(self)`
- **定义位置**：`tests/test_m7_profiles.py:309`（[查看源码](../../../../tests/test_m7_profiles.py#L309)）
- **种类与所属**：方法，属于类 `EvaluateGateTest`（[EvaluateGateTest](test_m7_profiles.py.md#cls-6)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：24 missing gates blocks role；调用 write_default、write_provider、_provider_profile
- **主要调用**：`write_default`、`write_provider`、`_provider_profile`、`evaluate`、`FakeFlow`、`binding`、`str`、`assertFalse`、`assertIn`、`assertNotIn`、`assertTrue`、`assertEqual`


<a id="fn-32"></a>
### `EvaluateGateTest.test_25_allow_unverified_does_not_release_gates`

- **定义**：`def test_25_allow_unverified_does_not_release_gates(self)`
- **定义位置**：`tests/test_m7_profiles.py:332`（[查看源码](../../../../tests/test_m7_profiles.py#L332)）
- **种类与所属**：方法，属于类 `EvaluateGateTest`（[EvaluateGateTest](test_m7_profiles.py.md#cls-6)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：allow_unverified 不许放行四道闸（硬约束 30）。
- **主要调用**：`write_default`、`write_provider`、`_provider_profile`、`evaluate`、`FakeFlow`、`binding`、`str`、`assertFalse`、`assertIn`

<details><summary>docstring / 说明原文</summary>

```text
allow_unverified 不许放行四道闸（硬约束 30）。
```
</details>


<a id="fn-33"></a>
### `EvaluateGateTest.test_26_no_provider_profile_no_gate_entries`

- **定义**：`def test_26_no_provider_profile_no_gate_entries(self)`
- **定义位置**：`tests/test_m7_profiles.py:349`（[查看源码](../../../../tests/test_m7_profiles.py#L349)）
- **种类与所属**：方法，属于类 `EvaluateGateTest`（[EvaluateGateTest](test_m7_profiles.py.md#cls-6)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：没有 provider 档案时，blocked 里不出现任何 gate: 前缀项。
- **主要调用**：`write_default`、`evaluate`、`FakeFlow`、`binding`、`str`、`assertTrue`、`assertEqual`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
没有 provider 档案时，blocked 里不出现任何 gate: 前缀项。
```
</details>


<a id="fn-34"></a>
### `EvaluateGateTest.test_27_default_profile_no_gate_entries`

- **定义**：`def test_27_default_profile_no_gate_entries(self)`
- **定义位置**：`tests/test_m7_profiles.py:360`（[查看源码](../../../../tests/test_m7_profiles.py#L360)）
- **种类与所属**：方法，属于类 `EvaluateGateTest`（[EvaluateGateTest](test_m7_profiles.py.md#cls-6)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：不给 provider（绑定的 provider 为空）时也不查闸。
- **主要调用**：`write_default`、`evaluate`、`FakeFlow`、`binding`、`str`、`assertTrue`、`assertEqual`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
不给 provider（绑定的 provider 为空）时也不查闸。
```
</details>


<a id="fn-35"></a>
### `EvaluateGateTest.test_28_provider_profile_with_all_gates_passes`

- **定义**：`def test_28_provider_profile_with_all_gates_passes(self)`
- **定义位置**：`tests/test_m7_profiles.py:371`（[查看源码](../../../../tests/test_m7_profiles.py#L371)）
- **种类与所属**：方法，属于类 `EvaluateGateTest`（[EvaluateGateTest](test_m7_profiles.py.md#cls-6)）；类基类：`TempDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：四道闸全过 → provider 档案本身不拦。
- **主要调用**：`write_default`、`write_provider`、`_provider_profile`、`evaluate`、`FakeFlow`、`binding`、`str`、`assertTrue`、`assertEqual`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
四道闸全过 → provider 档案本身不拦。
```
</details>
