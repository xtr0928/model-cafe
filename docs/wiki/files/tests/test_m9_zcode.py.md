# `tests/test_m9_zcode.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m9_zcode.py) · 行数 334 · 类 8 · 函数/方法 15

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m9_zcode.py`
- **语言/类型**：python
- **行数**：334
- **模块用途**：M9-T1 ZCode 专用驱动的测试（用假 ZCode 服务器，不起真实进程）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9-T1 ZCode 专用驱动的测试（用假 ZCode 服务器，不起真实进程）。

运行：python3 tests/test_m9_zcode.py
```
</details>

## 依赖导入

`__future__`、`base64`、`json`、`os`、`shutil`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.errors`、`core.events`、`host.dialects`、`host.zcode`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 19 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 20 |
| `FAKE_SERVER` | — | `'\\nimport base64, json, os, sys\\n\\nMODE = os.environ.get("FAKE_ZC_MODE", "normal")\\nREPOR…` | 29 |

## 类与继承

<a id="cls-0"></a>
### `ZCodeBase`

- **定义位置**：`tests/test_m9_zcode.py:162`（[查看源码](../../../../tests/test_m9_zcode.py#L162)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_zcode.py`](test_m9_zcode.py.md)
- **作用**：类 `ZCodeBase`
- **类属性/常量**：`mode` = `'normal'`、`to_provider` = `'bigmodel-api-3/GLM-5.3-Flash'`
- **方法**（4）：`setUp`、`tearDown`、`lines`、`first`


<a id="cls-1"></a>
### `HandshakeCase`

- **定义位置**：`tests/test_m9_zcode.py:212`（[查看源码](../../../../tests/test_m9_zcode.py#L212)）
- **继承自**：`ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）
- **所属文件**：[`tests/test_m9_zcode.py`](test_m9_zcode.py.md)
- **作用**：类 `HandshakeCase`
- **方法**（3）：`test_create_session_params_and_env_array`、`test_reverse_requests_answered`、`test_model_switch_payload_and_verified`


<a id="cls-2"></a>
### `ModelNotAppliedCase`

- **定义位置**：`tests/test_m9_zcode.py:258`（[查看源码](../../../../tests/test_m9_zcode.py#L258)）
- **继承自**：`ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）
- **所属文件**：[`tests/test_m9_zcode.py`](test_m9_zcode.py.md)
- **作用**：类 `ModelNotAppliedCase`
- **类属性/常量**：`mode` = `'not_applied'`
- **方法**（1）：`test_accepted_without_effect_is_rejected`


<a id="cls-3"></a>
### `FragmentCase`

- **定义位置**：`tests/test_m9_zcode.py:266`（[查看源码](../../../../tests/test_m9_zcode.py#L266)）
- **继承自**：`ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）
- **所属文件**：[`tests/test_m9_zcode.py`](test_m9_zcode.py.md)
- **作用**：类 `FragmentCase`
- **方法**（1）：`test_out_of_order_fragments_reassemble_to_answer`


<a id="cls-4"></a>
### `MissingFragmentCase`

- **定义位置**：`tests/test_m9_zcode.py:275`（[查看源码](../../../../tests/test_m9_zcode.py#L275)）
- **继承自**：`ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）
- **所属文件**：[`tests/test_m9_zcode.py`](test_m9_zcode.py.md)
- **作用**：类 `MissingFragmentCase`
- **类属性/常量**：`mode` = `'missing_fragment'`
- **方法**（1）：`test_missing_fragment_raises_protocol_error`


<a id="cls-5"></a>
### `PermissionCase`

- **定义位置**：`tests/test_m9_zcode.py:285`（[查看源码](../../../../tests/test_m9_zcode.py#L285)）
- **继承自**：`ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）
- **所属文件**：[`tests/test_m9_zcode.py`](test_m9_zcode.py.md)
- **作用**：类 `PermissionCase`
- **类属性/常量**：`mode` = `'permission'`
- **方法**（1）：`test_readonly_policy_denies_write_tool`


<a id="cls-6"></a>
### `ModeAndEventCase`

- **定义位置**：`tests/test_m9_zcode.py:299`（[查看源码](../../../../tests/test_m9_zcode.py#L299)）
- **继承自**：`ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）
- **所属文件**：[`tests/test_m9_zcode.py`](test_m9_zcode.py.md)
- **作用**：类 `ModeAndEventCase`
- **方法**（3）：`test_six_modes_in_mapping`、`test_events_and_frame_log`、`test_dialect_registered_as_zcode`


<a id="cls-7"></a>
### `RealZCodeCase`

- **定义位置**：`tests/test_m9_zcode.py:328`（[查看源码](../../../../tests/test_m9_zcode.py#L328)）
- **继承自**：`unittest.TestCase`
- **装饰器**：`@unittest.skipUnless(os.environ.get('CAFE_RUN_REAL_ZCODE') == '1', '真实 ZCode 需要额度；默认跳过')`
- **所属文件**：[`tests/test_m9_zcode.py`](test_m9_zcode.py.md)
- **作用**：类 `RealZCodeCase`
- **方法**（1）：`test_real_round`


## 函数与方法

<a id="fn-0"></a>
### `ZCodeBase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m9_zcode.py:166`（[查看源码](../../../../tests/test_m9_zcode.py#L166)）
- **种类与所属**：方法，属于类 `ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `Path`、`mkdtemp`、`write_text`、`EventStore`）
- **主要调用**：`Path`、`mkdtemp`、`write_text`、`EventStore`、`str`、`mkdir`、`dict`、`ZCodeSession`


<a id="fn-1"></a>
### `ZCodeBase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m9_zcode.py:189`（[查看源码](../../../../tests/test_m9_zcode.py#L189)）
- **种类与所属**：方法，属于类 `ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-2"></a>
### `ZCodeBase.lines`

- **定义**：`def lines(self)`
- **定义位置**：`tests/test_m9_zcode.py:200`（[查看源码](../../../../tests/test_m9_zcode.py#L200)）
- **种类与所属**：方法，属于类 `ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | list/生成器`
- **作用**：方法 lines（主要调用 `is_file`、`loads`、`read_text`、`strip`；返回 list/list/生成器）
- **主要调用**：`is_file`、`loads`、`read_text`、`strip`


<a id="fn-3"></a>
### `ZCodeBase.first`

- **定义**：`def first(self, predicate)`
- **定义位置**：`tests/test_m9_zcode.py:205`（[查看源码](../../../../tests/test_m9_zcode.py#L205)）
- **种类与所属**：方法，属于类 `ZCodeBase`（[ZCodeBase](test_m9_zcode.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `predicate` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 row | None`
- **作用**：方法 first（主要调用 `lines`、`predicate`；返回 变量 row/None）
- **主要调用**：`lines`、`predicate`


<a id="fn-4"></a>
### `HandshakeCase.test_create_session_params_and_env_array`

- **定义**：`def test_create_session_params_and_env_array(self)`
- **定义位置**：`tests/test_m9_zcode.py:213`（[查看源码](../../../../tests/test_m9_zcode.py#L213)）
- **种类与所属**：方法，属于类 `HandshakeCase`（[HandshakeCase](test_m9_zcode.py.md#cls-1)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：create session params and env array；调用 start、assertEqual、first
- **主要调用**：`start`、`assertEqual`、`first`、`assertIn`、`assertIsNone`、`assertIsInstance`、`set`、`assertNotIn`


<a id="fn-5"></a>
### `HandshakeCase.test_reverse_requests_answered`

- **定义**：`def test_reverse_requests_answered(self)`
- **定义位置**：`tests/test_m9_zcode.py:232`（[查看源码](../../../../tests/test_m9_zcode.py#L232)）
- **种类与所属**：方法，属于类 `HandshakeCase`（[HandshakeCase](test_m9_zcode.py.md#cls-1)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：reverse requests answered；调用 start、prompt、assertEqual
- **主要调用**：`start`、`prompt`、`assertEqual`、`first`、`assertIsNotNone`、`get`、`assertIn`


<a id="fn-6"></a>
### `HandshakeCase.test_model_switch_payload_and_verified`

- **定义**：`def test_model_switch_payload_and_verified(self)`
- **定义位置**：`tests/test_m9_zcode.py:245`（[查看源码](../../../../tests/test_m9_zcode.py#L245)）
- **种类与所属**：方法，属于类 `HandshakeCase`（[HandshakeCase](test_m9_zcode.py.md#cls-1)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：model switch payload and verified；调用 start、assertEqual、first
- **主要调用**：`start`、`assertEqual`、`first`、`assertIn`、`assertTrue`


<a id="fn-7"></a>
### `ModelNotAppliedCase.test_accepted_without_effect_is_rejected`

- **定义**：`def test_accepted_without_effect_is_rejected(self)`
- **定义位置**：`tests/test_m9_zcode.py:261`（[查看源码](../../../../tests/test_m9_zcode.py#L261)）
- **种类与所属**：方法，属于类 `ModelNotAppliedCase`（[ModelNotAppliedCase](test_m9_zcode.py.md#cls-2)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：accepted without effect is rejected；调用 assertRaises、start
- **主要调用**：`assertRaises`、`start`


<a id="fn-8"></a>
### `FragmentCase.test_out_of_order_fragments_reassemble_to_answer`

- **定义**：`def test_out_of_order_fragments_reassemble_to_answer(self)`
- **定义位置**：`tests/test_m9_zcode.py:267`（[查看源码](../../../../tests/test_m9_zcode.py#L267)）
- **种类与所属**：方法，属于类 `FragmentCase`（[FragmentCase](test_m9_zcode.py.md#cls-3)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：out of order fragments reassemble to answer；调用 start、prompt、assertEqual
- **主要调用**：`start`、`prompt`、`assertEqual`、`assertIn`


<a id="fn-9"></a>
### `MissingFragmentCase.test_missing_fragment_raises_protocol_error`

- **定义**：`def test_missing_fragment_raises_protocol_error(self)`
- **定义位置**：`tests/test_m9_zcode.py:278`（[查看源码](../../../../tests/test_m9_zcode.py#L278)）
- **种类与所属**：方法，属于类 `MissingFragmentCase`（[MissingFragmentCase](test_m9_zcode.py.md#cls-4)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing fragment raises protocol error；调用 start、assertRaises、prompt
- **主要调用**：`start`、`assertRaises`、`prompt`、`assertEqual`


<a id="fn-10"></a>
### `PermissionCase.test_readonly_policy_denies_write_tool`

- **定义**：`def test_readonly_policy_denies_write_tool(self)`
- **定义位置**：`tests/test_m9_zcode.py:288`（[查看源码](../../../../tests/test_m9_zcode.py#L288)）
- **种类与所属**：方法，属于类 `PermissionCase`（[PermissionCase](test_m9_zcode.py.md#cls-5)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：readonly policy denies write tool；调用 start、prompt、first
- **主要调用**：`start`、`prompt`、`first`、`assertIsNotNone`、`assertEqual`


<a id="fn-11"></a>
### `ModeAndEventCase.test_six_modes_in_mapping`

- **定义**：`def test_six_modes_in_mapping(self)`
- **定义位置**：`tests/test_m9_zcode.py:300`（[查看源码](../../../../tests/test_m9_zcode.py#L300)）
- **种类与所属**：方法，属于类 `ModeAndEventCase`（[ModeAndEventCase](test_m9_zcode.py.md#cls-6)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：six modes in mapping；调用 assertEqual、set
- **主要调用**：`assertEqual`、`set`


<a id="fn-12"></a>
### `ModeAndEventCase.test_events_and_frame_log`

- **定义**：`def test_events_and_frame_log(self)`
- **定义位置**：`tests/test_m9_zcode.py:306`（[查看源码](../../../../tests/test_m9_zcode.py#L306)）
- **种类与所属**：方法，属于类 `ModeAndEventCase`（[ModeAndEventCase](test_m9_zcode.py.md#cls-6)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：events and frame log；调用 start、prompt、close
- **主要调用**：`start`、`prompt`、`close`、`read`、`assertTrue`、`sorted`、`assertIn`、`frames_path`、`Path`


<a id="fn-13"></a>
### `ModeAndEventCase.test_dialect_registered_as_zcode`

- **定义**：`def test_dialect_registered_as_zcode(self)`
- **定义位置**：`tests/test_m9_zcode.py:321`（[查看源码](../../../../tests/test_m9_zcode.py#L321)）
- **种类与所属**：方法，属于类 `ModeAndEventCase`（[ModeAndEventCase](test_m9_zcode.py.md#cls-6)）；类基类：`ZCodeBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：dialect registered as zcode；调用 get_dialect、assertEqual
- **主要调用**：`get_dialect`、`assertEqual`


<a id="fn-14"></a>
### `RealZCodeCase.test_real_round`

- **定义**：`def test_real_round(self)`
- **定义位置**：`tests/test_m9_zcode.py:329`（[查看源码](../../../../tests/test_m9_zcode.py#L329)）
- **种类与所属**：方法，属于类 `RealZCodeCase`（[RealZCodeCase](test_m9_zcode.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：real round
