# `tests/test_m4_preflight.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m4_preflight.py) · 行数 442 · 类 6 · 函数/方法 28

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m4_preflight.py`
- **语言/类型**：python
- **行数**：442
- **模块用途**：体检的只读两档（契约第 3 节第 17 条）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
体检的只读两档（契约第 3 节第 17 条）。

只读能力分两档，不许混为一谈：
- 原生档：模式锁生效（native_readonly 为真且 capability_status.readonly 是 contract_tested）。
- 补偿档：模式锁锁不上，靠权限拒写 + 阶段前后快照比对。档案里 readonly_compensation
  为真才走这一档，且**必须记成 warning 级降级**：落 preflight.downgraded 事件，
  载荷写明「只读靠补偿手段，模式锁缺失」。
- 两档都达不到才 blocked。

本测试只做纯单元测试：读临时目录里造的档案，不起真实 harness、不跑真实 Kimi。

运行：python3 tests/test_m4_preflight.py
```
</details>

## 依赖导入

`json`、`os`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.errors`、`runner.binding`、`runner.preflight`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 24 |
| `PROFILES_DIR` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 44 |
| `PLATFORM_TOML` | — | `'schema = 1\\n\\n[defaults]\\ntimeout_s = 900\\nmax_steps = 60\\nworktree_root = "~/.platform/…` | 46 |

## 类与继承

<a id="cls-0"></a>
### `FakeFlow`

- **定义位置**：`tests/test_m4_preflight.py:63`（[查看源码](../../../../tests/test_m4_preflight.py#L63)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_preflight.py`](test_m4_preflight.py.md)
- **作用**：最小工作流替身：只带 roles（角色名 -> needs）。
- **方法**（1）：`__init__`

<details><summary>docstring / 说明原文</summary>

```text
最小工作流替身：只带 roles（角色名 -> needs）。
```
</details>


<a id="cls-1"></a>
### `FakeEvents`

- **定义位置**：`tests/test_m4_preflight.py:70`（[查看源码](../../../../tests/test_m4_preflight.py#L70)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_preflight.py`](test_m4_preflight.py.md)
- **作用**：只记 append 调用的假事件中心，用来验事件类型。
- **方法**（2）：`__init__`、`append`

<details><summary>docstring / 说明原文</summary>

```text
只记 append 调用的假事件中心，用来验事件类型。
```
</details>


<a id="cls-2"></a>
### `ProfileDirCase`

- **定义位置**：`tests/test_m4_preflight.py:115`（[查看源码](../../../../tests/test_m4_preflight.py#L115)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_preflight.py`](test_m4_preflight.py.md)
- **作用**：给每个用例造一份独立的档案目录与绑定。
- **方法**（3）：`setUp`、`write_profile`、`flow`

<details><summary>docstring / 说明原文</summary>

```text
给每个用例造一份独立的档案目录与绑定。
```
</details>


<a id="cls-3"></a>
### `TierUnitTest`

- **定义位置**：`tests/test_m4_preflight.py:139`（[查看源码](../../../../tests/test_m4_preflight.py#L139)）
- **继承自**：`ProfileDirCase`（[ProfileDirCase](test_m4_preflight.py.md#cls-2)）
- **所属文件**：[`tests/test_m4_preflight.py`](test_m4_preflight.py.md)
- **作用**：_readonly_tier 与 _readonly_compensation 的判定。
- **方法**（7）：`test_01_native_tier_detected`、`test_02_native_tier_needs_both_conditions`、`test_03_compensation_tier_detected`、`test_04_compensation_dict_shape`、`test_05_compensation_string_shape`、`test_06_compensation_absent_or_unknown_shape`、`test_07_both_tiers_fail_is_none`

<details><summary>docstring / 说明原文</summary>

```text
_readonly_tier 与 _readonly_compensation 的判定。
```
</details>


<a id="cls-4"></a>
### `PreflightTwoTierTest`

- **定义位置**：`tests/test_m4_preflight.py:218`（[查看源码](../../../../tests/test_m4_preflight.py#L218)）
- **继承自**：`ProfileDirCase`（[ProfileDirCase](test_m4_preflight.py.md#cls-2)）
- **所属文件**：[`tests/test_m4_preflight.py`](test_m4_preflight.py.md)
- **作用**：体检整体行为：原生档通过、补偿档降级、两档都不满足才 blocked。
- **方法**（9）：`test_08_native_tier_passes_without_downgrade`、`test_09_compensation_tier_downgrades_with_warning`、`test_10_compensation_tier_reports_readonly_level`、`test_11_both_tiers_fail_blocks`、`test_12_both_tiers_fail_emits_blocked_event`、`test_13_allow_unverified_still_works`、`test_14_compensation_does_not_affect_other_needs`、`test_15_every_check_has_four_fields`、`test_16_report_payload_carries_downgrades`

<details><summary>docstring / 说明原文</summary>

```text
体检整体行为：原生档通过、补偿档降级、两档都不满足才 blocked。
```
</details>


<a id="cls-5"></a>
### `ShippedProfileTest`

- **定义位置**：`tests/test_m4_preflight.py:377`（[查看源码](../../../../tests/test_m4_preflight.py#L377)）
- **继承自**：`ProfileDirCase`（[ProfileDirCase](test_m4_preflight.py.md#cls-2)）
- **所属文件**：[`tests/test_m4_preflight.py`](test_m4_preflight.py.md)
- **作用**：仓库里定稿的 kimi 档案：取值必须能指到真实存在的证据文件。
- **方法**（5）：`_profile`、`test_17_shipped_capability_status`、`test_18_every_supported_capability_points_to_evidence`、`test_19_compensation_points_to_evidence`、`test_20_shipped_compensation_shape_is_understood`

<details><summary>docstring / 说明原文</summary>

```text
仓库里定稿的 kimi 档案：取值必须能指到真实存在的证据文件。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `FakeFlow.__init__`

- **定义**：`def __init__(self, roles)`
- **定义位置**：`tests/test_m4_preflight.py:66`（[查看源码](../../../../tests/test_m4_preflight.py#L66)）
- **种类与所属**：方法，属于类 `FakeFlow`（[FakeFlow](test_m4_preflight.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `roles` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeFlow` 实例


<a id="fn-1"></a>
### `FakeEvents.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/test_m4_preflight.py:73`（[查看源码](../../../../tests/test_m4_preflight.py#L73)）
- **种类与所属**：方法，属于类 `FakeEvents`（[FakeEvents](test_m4_preflight.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeEvents` 实例


<a id="fn-2"></a>
### `FakeEvents.append`

- **定义**：`def append(self, event_type, run_id = None, payload = None, **kwargs)`
- **定义位置**：`tests/test_m4_preflight.py:76`（[查看源码](../../../../tests/test_m4_preflight.py#L76)）
- **种类与所属**：方法，属于类 `FakeEvents`（[FakeEvents](test_m4_preflight.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | `None` | 位置参数 | 否 | — |
  | `payload` | — | `None` | 位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 append（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-3"></a>
### `make_profile`

- **定义**：`def make_profile(**overrides)`
- **定义位置**：`tests/test_m4_preflight.py:80`（[查看源码](../../../../tests/test_m4_preflight.py#L80)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**overrides` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 base`
- **作用**：造一份 kimi 档案的副本，按 overrides 改字段。
- **主要调用**：`update`

<details><summary>docstring / 说明原文</summary>

```text
造一份 kimi 档案的副本，按 overrides 改字段。
```
</details>


<a id="fn-4"></a>
### `ProfileDirCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_preflight.py:118`（[查看源码](../../../../tests/test_m4_preflight.py#L118)）
- **种类与所属**：方法，属于类 `ProfileDirCase`（[ProfileDirCase](test_m4_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `TemporaryDirectory`、`addCleanup`、`Path`、`mkdir`）
- **主要调用**：`TemporaryDirectory`、`addCleanup`、`Path`、`mkdir`、`write_text`、`load_binding`


<a id="fn-5"></a>
### `ProfileDirCase.write_profile`

- **定义**：`def write_profile(self, profile, name = 'kimi')`
- **定义位置**：`tests/test_m4_preflight.py:130`（[查看源码](../../../../tests/test_m4_preflight.py#L130)）
- **种类与所属**：方法，属于类 `ProfileDirCase`（[ProfileDirCase](test_m4_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `profile` | — | — | 位置参数 | 是 | — |
  | `name` | — | `'kimi'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：写入 profile（主要调用 `write_text`、`dumps`；返回 变量 path）
- **主要调用**：`write_text`、`dumps`


<a id="fn-6"></a>
### `ProfileDirCase.flow`

- **定义**：`def flow(self, needs)`
- **定义位置**：`tests/test_m4_preflight.py:135`（[查看源码](../../../../tests/test_m4_preflight.py#L135)）
- **种类与所属**：方法，属于类 `ProfileDirCase`（[ProfileDirCase](test_m4_preflight.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `needs` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `FakeFlow()`
- **作用**：方法 flow（主要调用 `FakeFlow`、`tuple`；返回 FakeFlow()）
- **主要调用**：`FakeFlow`、`tuple`


<a id="fn-7"></a>
### `TierUnitTest.test_01_native_tier_detected`

- **定义**：`def test_01_native_tier_detected(self)`
- **定义位置**：`tests/test_m4_preflight.py:143`（[查看源码](../../../../tests/test_m4_preflight.py#L143)）
- **种类与所属**：方法，属于类 `TierUnitTest`（[TierUnitTest](test_m4_preflight.py.md#cls-3)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 native tier detected；调用 make_profile、dict、_readonly_tier
- **主要调用**：`make_profile`、`dict`、`_readonly_tier`、`assertEqual`


<a id="fn-8"></a>
### `TierUnitTest.test_02_native_tier_needs_both_conditions`

- **定义**：`def test_02_native_tier_needs_both_conditions(self)`
- **定义位置**：`tests/test_m4_preflight.py:155`（[查看源码](../../../../tests/test_m4_preflight.py#L155)）
- **种类与所属**：方法，属于类 `TierUnitTest`（[TierUnitTest](test_m4_preflight.py.md#cls-3)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 native tier needs both conditions；调用 make_profile、_readonly_tier、assertNotEqual
- **主要调用**：`make_profile`、`_readonly_tier`、`assertNotEqual`、`dict`


<a id="fn-9"></a>
### `TierUnitTest.test_03_compensation_tier_detected`

- **定义**：`def test_03_compensation_tier_detected(self)`
- **定义位置**：`tests/test_m4_preflight.py:169`（[查看源码](../../../../tests/test_m4_preflight.py#L169)）
- **种类与所属**：方法，属于类 `TierUnitTest`（[TierUnitTest](test_m4_preflight.py.md#cls-3)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 compensation tier detected；调用 make_profile、_readonly_tier、assertEqual
- **主要调用**：`make_profile`、`_readonly_tier`、`assertEqual`、`assertTrue`


<a id="fn-10"></a>
### `TierUnitTest.test_04_compensation_dict_shape`

- **定义**：`def test_04_compensation_dict_shape(self)`
- **定义位置**：`tests/test_m4_preflight.py:176`（[查看源码](../../../../tests/test_m4_preflight.py#L176)）
- **种类与所属**：方法，属于类 `TierUnitTest`（[TierUnitTest](test_m4_preflight.py.md#cls-3)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：04 compensation dict shape；调用 _readonly_compensation、assertTrue、assertFalse
- **主要调用**：`_readonly_compensation`、`assertTrue`、`assertFalse`


<a id="fn-11"></a>
### `TierUnitTest.test_05_compensation_string_shape`

- **定义**：`def test_05_compensation_string_shape(self)`
- **定义位置**：`tests/test_m4_preflight.py:198`（[查看源码](../../../../tests/test_m4_preflight.py#L198)）
- **种类与所属**：方法，属于类 `TierUnitTest`（[TierUnitTest](test_m4_preflight.py.md#cls-3)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：05 compensation string shape；调用 _readonly_compensation、assertTrue、assertFalse
- **主要调用**：`_readonly_compensation`、`assertTrue`、`assertFalse`


<a id="fn-12"></a>
### `TierUnitTest.test_06_compensation_absent_or_unknown_shape`

- **定义**：`def test_06_compensation_absent_or_unknown_shape(self)`
- **定义位置**：`tests/test_m4_preflight.py:205`（[查看源码](../../../../tests/test_m4_preflight.py#L205)）
- **种类与所属**：方法，属于类 `TierUnitTest`（[TierUnitTest](test_m4_preflight.py.md#cls-3)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：06 compensation absent or unknown shape；调用 _readonly_compensation、assertFalse
- **主要调用**：`_readonly_compensation`、`assertFalse`


<a id="fn-13"></a>
### `TierUnitTest.test_07_both_tiers_fail_is_none`

- **定义**：`def test_07_both_tiers_fail_is_none(self)`
- **定义位置**：`tests/test_m4_preflight.py:212`（[查看源码](../../../../tests/test_m4_preflight.py#L212)）
- **种类与所属**：方法，属于类 `TierUnitTest`（[TierUnitTest](test_m4_preflight.py.md#cls-3)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：07 both tiers fail is none；调用 _readonly_tier、make_profile、assertIsNone
- **主要调用**：`_readonly_tier`、`make_profile`、`assertIsNone`、`assertTrue`


<a id="fn-14"></a>
### `PreflightTwoTierTest.test_08_native_tier_passes_without_downgrade`

- **定义**：`def test_08_native_tier_passes_without_downgrade(self)`
- **定义位置**：`tests/test_m4_preflight.py:222`（[查看源码](../../../../tests/test_m4_preflight.py#L222)）
- **种类与所属**：方法，属于类 `PreflightTwoTierTest`（[PreflightTwoTierTest](test_m4_preflight.py.md#cls-4)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：08 native tier passes without downgrade；调用 write_profile、make_profile、dict
- **主要调用**：`write_profile`、`make_profile`、`dict`、`preflight`、`flow`、`str`、`assertIsInstance`、`assertTrue`、`assertEqual`、`assertIn`


<a id="fn-15"></a>
### `PreflightTwoTierTest.test_09_compensation_tier_downgrades_with_warning`

- **定义**：`def test_09_compensation_tier_downgrades_with_warning(self)`
- **定义位置**：`tests/test_m4_preflight.py:247`（[查看源码](../../../../tests/test_m4_preflight.py#L247)）
- **种类与所属**：方法，属于类 `PreflightTwoTierTest`（[PreflightTwoTierTest](test_m4_preflight.py.md#cls-4)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：09 compensation tier downgrades with warning；调用 write_profile、make_profile、FakeEvents
- **主要调用**：`write_profile`、`make_profile`、`FakeEvents`、`preflight`、`flow`、`str`、`assertTrue`、`assertEqual`、`assertIn`、`assertNotIn`


<a id="fn-16"></a>
### `PreflightTwoTierTest.test_10_compensation_tier_reports_readonly_level`

- **定义**：`def test_10_compensation_tier_reports_readonly_level(self)`
- **定义位置**：`tests/test_m4_preflight.py:275`（[查看源码](../../../../tests/test_m4_preflight.py#L275)）
- **种类与所属**：方法，属于类 `PreflightTwoTierTest`（[PreflightTwoTierTest](test_m4_preflight.py.md#cls-4)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：10 compensation tier reports readonly level；调用 write_profile、make_profile、FakeEvents
- **主要调用**：`write_profile`、`make_profile`、`FakeEvents`、`preflight`、`flow`、`str`、`join`、`assertIn`


<a id="fn-17"></a>
### `PreflightTwoTierTest.test_11_both_tiers_fail_blocks`

- **定义**：`def test_11_both_tiers_fail_blocks(self)`
- **定义位置**：`tests/test_m4_preflight.py:290`（[查看源码](../../../../tests/test_m4_preflight.py#L290)）
- **种类与所属**：方法，属于类 `PreflightTwoTierTest`（[PreflightTwoTierTest](test_m4_preflight.py.md#cls-4)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：11 both tiers fail blocks；调用 write_profile、make_profile、assertRaises
- **主要调用**：`write_profile`、`make_profile`、`assertRaises`、`preflight`、`flow`、`str`、`assertEqual`、`assertIn`


<a id="fn-18"></a>
### `PreflightTwoTierTest.test_12_both_tiers_fail_emits_blocked_event`

- **定义**：`def test_12_both_tiers_fail_emits_blocked_event(self)`
- **定义位置**：`tests/test_m4_preflight.py:302`（[查看源码](../../../../tests/test_m4_preflight.py#L302)）
- **种类与所属**：方法，属于类 `PreflightTwoTierTest`（[PreflightTwoTierTest](test_m4_preflight.py.md#cls-4)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：12 both tiers fail emits blocked event；调用 write_profile、make_profile、FakeEvents
- **主要调用**：`write_profile`、`make_profile`、`FakeEvents`、`assertRaises`、`preflight`、`flow`、`str`、`assertIn`、`assertNotIn`


<a id="fn-19"></a>
### `PreflightTwoTierTest.test_13_allow_unverified_still_works`

- **定义**：`def test_13_allow_unverified_still_works(self)`
- **定义位置**：`tests/test_m4_preflight.py:317`（[查看源码](../../../../tests/test_m4_preflight.py#L317)）
- **种类与所属**：方法，属于类 `PreflightTwoTierTest`（[PreflightTwoTierTest](test_m4_preflight.py.md#cls-4)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：13 allow unverified still works；调用 write_profile、make_profile、preflight
- **主要调用**：`write_profile`、`make_profile`、`preflight`、`flow`、`str`、`assertTrue`、`assertIn`、`any`


<a id="fn-20"></a>
### `PreflightTwoTierTest.test_14_compensation_does_not_affect_other_needs`

- **定义**：`def test_14_compensation_does_not_affect_other_needs(self)`
- **定义位置**：`tests/test_m4_preflight.py:332`（[查看源码](../../../../tests/test_m4_preflight.py#L332)）
- **种类与所属**：方法，属于类 `PreflightTwoTierTest`（[PreflightTwoTierTest](test_m4_preflight.py.md#cls-4)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：14 compensation does not affect other needs；调用 write_profile、make_profile、subTest
- **主要调用**：`write_profile`、`make_profile`、`subTest`、`assertRaises`、`preflight`、`flow`、`str`、`assertIn`


<a id="fn-21"></a>
### `PreflightTwoTierTest.test_15_every_check_has_four_fields`

- **定义**：`def test_15_every_check_has_four_fields(self)`
- **定义位置**：`tests/test_m4_preflight.py:345`（[查看源码](../../../../tests/test_m4_preflight.py#L345)）
- **种类与所属**：方法，属于类 `PreflightTwoTierTest`（[PreflightTwoTierTest](test_m4_preflight.py.md#cls-4)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：15 every check has four fields；调用 write_profile、make_profile、preflight
- **主要调用**：`write_profile`、`make_profile`、`preflight`、`flow`、`str`、`assertTrue`、`hasattr`、`assertIsInstance`、`assertIn`


<a id="fn-22"></a>
### `PreflightTwoTierTest.test_16_report_payload_carries_downgrades`

- **定义**：`def test_16_report_payload_carries_downgrades(self)`
- **定义位置**：`tests/test_m4_preflight.py:364`（[查看源码](../../../../tests/test_m4_preflight.py#L364)）
- **种类与所属**：方法，属于类 `PreflightTwoTierTest`（[PreflightTwoTierTest](test_m4_preflight.py.md#cls-4)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：16 report payload carries downgrades；调用 write_profile、make_profile、preflight
- **主要调用**：`write_profile`、`make_profile`、`preflight`、`flow`、`str`、`report_payload`、`assertTrue`、`assertIn`


<a id="fn-23"></a>
### `ShippedProfileTest._profile`

- **定义**：`def _profile(self)`
- **定义位置**：`tests/test_m4_preflight.py:380`（[查看源码](../../../../tests/test_m4_preflight.py#L380)）
- **种类与所属**：方法，属于类 `ShippedProfileTest`（[ShippedProfileTest](test_m4_preflight.py.md#cls-5)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `load_profile()`
- **作用**：内部辅助 profile（主要调用 `load_profile`；返回 load_profile()）
- **主要调用**：`load_profile`


<a id="fn-24"></a>
### `ShippedProfileTest.test_17_shipped_capability_status`

- **定义**：`def test_17_shipped_capability_status(self)`
- **定义位置**：`tests/test_m4_preflight.py:384`（[查看源码](../../../../tests/test_m4_preflight.py#L384)）
- **种类与所属**：方法，属于类 `ShippedProfileTest`（[ShippedProfileTest](test_m4_preflight.py.md#cls-5)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：17 shipped capability status；调用 _profile、assertEqual、assertFalse
- **主要调用**：`_profile`、`assertEqual`、`assertFalse`


<a id="fn-25"></a>
### `ShippedProfileTest.test_18_every_supported_capability_points_to_evidence`

- **定义**：`def test_18_every_supported_capability_points_to_evidence(self)`
- **定义位置**：`tests/test_m4_preflight.py:401`（[查看源码](../../../../tests/test_m4_preflight.py#L401)）
- **种类与所属**：方法，属于类 `ShippedProfileTest`（[ShippedProfileTest](test_m4_preflight.py.md#cls-5)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：18 every supported capability points to evidence；调用 _profile、get、assertIsInstance
- **主要调用**：`_profile`、`get`、`assertIsInstance`、`items`、`assertTrue`、`isfile`、`join`


<a id="fn-26"></a>
### `ShippedProfileTest.test_19_compensation_points_to_evidence`

- **定义**：`def test_19_compensation_points_to_evidence(self)`
- **定义位置**：`tests/test_m4_preflight.py:418`（[查看源码](../../../../tests/test_m4_preflight.py#L418)）
- **种类与所属**：方法，属于类 `ShippedProfileTest`（[ShippedProfileTest](test_m4_preflight.py.md#cls-5)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：19 compensation points to evidence；调用 _profile、get、assertIsInstance
- **主要调用**：`_profile`、`get`、`assertIsInstance`、`assertIn`、`assertTrue`、`isfile`、`join`、`assertFalse`


<a id="fn-27"></a>
### `ShippedProfileTest.test_20_shipped_compensation_shape_is_understood`

- **定义**：`def test_20_shipped_compensation_shape_is_understood(self)`
- **定义位置**：`tests/test_m4_preflight.py:434`（[查看源码](../../../../tests/test_m4_preflight.py#L434)）
- **种类与所属**：方法，属于类 `ShippedProfileTest`（[ShippedProfileTest](test_m4_preflight.py.md#cls-5)）；类基类：`ProfileDirCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：20 shipped compensation shape is understood；调用 _profile、_readonly_compensation、assertIsInstance
- **主要调用**：`_profile`、`_readonly_compensation`、`assertIsInstance`、`assertTrue`
