# `tests/test_m7_config_option.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m7_config_option.py) · 行数 642 · 类 7 · 函数/方法 35

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m7_config_option.py`
- **语言/类型**：python
- **行数**：642
- **模块用途**：M7-T6 会话配置项：把绑定里的模型真正应用到会话（离线单测）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T6 会话配置项：把绑定里的模型真正应用到会话（离线单测）。

运行：python3 tests/test_m7_config_option.py

**不真跑 Kimi**：真实 Kimi 的月度额度已耗尽（2026-12-11 实测 -32603
You've reached your monthly usage limit），所以本文件用假 harness（本地
python 脚本）构造 session/new 与 session/set_config_option 的应答，验证平台
这一侧的行为。**真实端到端未做**。

覆盖（任务书 §5 与派发单）：
  1. dialect：Kimi 的参数形状是 {sessionId, configId, value}（不许用 id），
     带不带 type 都覆盖；基类是通用形状（标 TODO 未验证）；
  2. AcpSession 真的发了 session/set_config_option；
  3. 设成功 → model_applied 等于请求值，acp.session.created 两个键都在；
  4. currentValue 与请求值不一致 → 判失败；
  5. 坏值 → 抛错，错误详情带对端原话，类别按 classify_error（不是硬编码）；
  6. harness 不暴露模型配置项 → 明确失败，不静默降级；
  7. 没绑模型 → 不发 set_config_option；
  8. 额度类错误归 USAGE_LIMIT（不是 MODEL_ERROR）；
  9. context_params 闸：两字段相等 → 过；不等 → 判缺；缺省 → 维持原口径；
 10. 事件类型没跑出既有清单；
 11. runner：绑定里的模型真的传给会话，实际模型写进结果，不一致要计数留痕。

只用标准库，零依赖。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sys`、`tempfile`、`unittest`、`core.errors`、`core.events`、`host.acp`、`host.dialects`、`host.dialects.kimi`、`host.dialects.mcode`、`host.jsonrpc`、`providers.gates`、`test_m4_wiring`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 36 |
| `ALLOWED_EVENT_TYPES` | — | `frozenset(['project.detected', 'project.initialized', 'project.baseline_committed', 'proj…` | 53 |
| `MODEL_OPTION` | — | `{'type': 'select', 'id': 'model', 'name': 'Model', 'category': 'model', 'currentValue': '…` | 84 |
| `OTHER_OPTIONS` | — | `[{'type': 'select', 'id': 'thinking', 'name': 'Thinking', 'category': 'thought_level', 'c…` | 97 |
| `FAKE_HARNESS` | — | `'\\nimport json, os, sys\\n\\nREPORT = os.environ.get("FAKE_REPORT", "")\\nMODE = os.environ.…` | 121 |

## 类与继承

<a id="cls-0"></a>
### `FakeHarnessBase`

- **定义位置**：`tests/test_m7_config_option.py:246`（[查看源码](../../../../tests/test_m7_config_option.py#L246)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_config_option.py`](test_m7_config_option.py.md)
- **作用**：每个用例一套临时目录、假 harness 与事件库。
- **类属性/常量**：`mode` = `'model'`、`set_result` = `'ok'`
- **方法**（7）：`setUp`、`tearDown`、`make_session`、`report`、`set_config_calls`、`events`、`event_types`

<details><summary>docstring / 说明原文</summary>

```text
每个用例一套临时目录、假 harness 与事件库。
```
</details>


<a id="cls-1"></a>
### `DialectParamsTest`

- **定义位置**：`tests/test_m7_config_option.py:320`（[查看源码](../../../../tests/test_m7_config_option.py#L320)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_config_option.py`](test_m7_config_option.py.md)
- **作用**：1. dialect 的参数形状。
- **方法**（3）：`test_01_kimi_uses_config_id_not_id`、`test_02_kimi_with_type_keeps_config_id`、`test_03_base_dialect_generic_shape`

<details><summary>docstring / 说明原文</summary>

```text
1. dialect 的参数形状。
```
</details>


<a id="cls-2"></a>
### `ApplyModelTest`

- **定义位置**：`tests/test_m7_config_option.py:360`（[查看源码](../../../../tests/test_m7_config_option.py#L360)）
- **继承自**：`FakeHarnessBase`（[FakeHarnessBase](test_m7_config_option.py.md#cls-0)）
- **所属文件**：[`tests/test_m7_config_option.py`](test_m7_config_option.py.md)
- **作用**：2–8. 会话这一侧：设模型、校验、失败分类。
- **方法**（9）：`test_10_session_sends_set_config_option`、`test_11_model_applied_and_event_payload`、`test_12_current_value_mismatch_fails`、`test_13_bad_value_keeps_peer_words`、`test_14_usage_limit_is_not_model_error`、`test_15_auth_failure_is_classified`、`test_16_harness_without_model_option_fails`、`test_17_no_model_bound_sends_nothing`、`test_18_event_types_stay_in_closed_list`

<details><summary>docstring / 说明原文</summary>

```text
2–8. 会话这一侧：设模型、校验、失败分类。
```
</details>


<a id="cls-3"></a>
### `ContextParamsGateTest`

- **定义位置**：`tests/test_m7_config_option.py:474`（[查看源码](../../../../tests/test_m7_config_option.py#L474)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_config_option.py`](test_m7_config_option.py.md)
- **作用**：9. context_params 闸的新判定（只加法，不放宽现有判定）。
- **方法**（6）：`_section`、`test_20_equal_models_pass`、`test_21_different_models_are_missing`、`test_22_missing_fields_keep_old_rule`、`test_23_only_one_field_is_missing`、`test_24_applied_ok_must_be_true`

<details><summary>docstring / 说明原文</summary>

```text
9. context_params 闸的新判定（只加法，不放宽现有判定）。
```
</details>


<a id="cls-4"></a>
### `RunnerModelTest`

- **定义位置**：`tests/test_m7_config_option.py:533`（[查看源码](../../../../tests/test_m7_config_option.py#L533)）
- **继承自**：`wiring.WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）
- **所属文件**：[`tests/test_m7_config_option.py`](test_m7_config_option.py.md)
- **作用**：11. runner：绑定里的模型真的传给会话，实际模型写进结果并计数。
- **方法**（2）：`test_30_runner_passes_bound_model`、`test_31_declared_mismatch_is_counted`

<details><summary>docstring / 说明原文</summary>

```text
11. runner：绑定里的模型真的传给会话，实际模型写进结果并计数。
```
</details>


<a id="cls-5"></a>
### `RunnerModelTest.test_31_declared_mismatch_is_counted.<locals>.MismatchSession`

- **定义位置**：`tests/test_m7_config_option.py:546`（[查看源码](../../../../tests/test_m7_config_option.py#L546)）
- **继承自**：`wiring.FakeSession`（[FakeSession](probes/gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/test_m7_config_option.py`](test_m7_config_option.py.md)
- **作用**：类 `RunnerModelTest.test_31_declared_mismatch_is_counted.<locals>.MismatchSession`
- **类属性/常量**：`model_applied` = `'kimi-code/k3.1-pro'`
- **方法**：无


<a id="cls-6"></a>
### `StartupConfigTest`

- **定义位置**：`tests/test_m7_config_option.py:556`（[查看源码](../../../../tests/test_m7_config_option.py#L556)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_config_option.py`](test_m7_config_option.py.md)
- **作用**：M9 实测：MCode 不认 session/new 里的 configOptions，必须单独下发 permissionMode。
- **类属性/常量**：`PERMISSION_OPTIONS` = `[{'type': 'select', 'id': 'permissionMode', 'name': 'Permiss`
- **方法**（7）：`_session`、`test_01_mcode_startup_asks_permission_mode_default`、`test_02_other_dialects_have_no_startup_config`、`test_03_apply_startup_config_sends_and_verifies`、`test_04_startup_config_not_applied_raises`、`test_05_missing_option_in_response_raises`、`test_06_peer_error_keeps_category_and_adds_reason`

<details><summary>docstring / 说明原文</summary>

```text
M9 实测：MCode 不认 session/new 里的 configOptions，必须单独下发 permissionMode。

真实一轮证据 tests/probes/logs/m9/mcode-round.json：session/new 之后仍是
bypassPermissions，发 session/set_config_option 才变成 default。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `FakeHarnessBase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m7_config_option.py:252`（[查看源码](../../../../tests/test_m7_config_option.py#L252)）
- **种类与所属**：方法，属于类 `FakeHarnessBase`（[FakeHarnessBase](test_m7_config_option.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`makedirs`、`open`）
- **主要调用**：`mkdtemp`、`join`、`makedirs`、`open`、`write`、`EventStore`


<a id="fn-1"></a>
### `FakeHarnessBase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m7_config_option.py:264`（[查看源码](../../../../tests/test_m7_config_option.py#L264)）
- **种类与所属**：方法，属于类 `FakeHarnessBase`（[FakeHarnessBase](test_m7_config_option.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-2"></a>
### `FakeHarnessBase.make_session`

- **定义**：`def make_session(self, model = None)`
- **定义位置**：`tests/test_m7_config_option.py:276`（[查看源码](../../../../tests/test_m7_config_option.py#L276)）
- **种类与所属**：方法，属于类 `FakeHarnessBase`（[FakeHarnessBase](test_m7_config_option.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `model` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `属性 self.session`
- **作用**：构造 session（主要调用 `dict`、`AcpSession`、`KimiDialect`；返回 属性 self.session）
- **主要调用**：`dict`、`AcpSession`、`KimiDialect`


<a id="fn-3"></a>
### `FakeHarnessBase.report`

- **定义**：`def report(self)`
- **定义位置**：`tests/test_m7_config_option.py:296`（[查看源码](../../../../tests/test_m7_config_option.py#L296)）
- **种类与所属**：方法，属于类 `FakeHarnessBase`（[FakeHarnessBase](test_m7_config_option.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：方法 report（主要调用 `exists`、`open`、`strip`、`append`；返回 变量 out）
- **主要调用**：`exists`、`open`、`strip`、`append`、`loads`


<a id="fn-4"></a>
### `FakeHarnessBase.set_config_calls`

- **定义**：`def set_config_calls(self)`
- **定义位置**：`tests/test_m7_config_option.py:307`（[查看源码](../../../../tests/test_m7_config_option.py#L307)）
- **种类与所属**：方法，属于类 `FakeHarnessBase`（[FakeHarnessBase](test_m7_config_option.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 set config calls（主要调用 `report`、`get`；返回 list/生成器）
- **主要调用**：`report`、`get`


<a id="fn-5"></a>
### `FakeHarnessBase.events`

- **定义**：`def events(self)`
- **定义位置**：`tests/test_m7_config_option.py:313`（[查看源码](../../../../tests/test_m7_config_option.py#L313)）
- **种类与所属**：方法，属于类 `FakeHarnessBase`（[FakeHarnessBase](test_m7_config_option.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `read_run()`
- **作用**：方法 events（主要调用 `read_run`；返回 read_run()）
- **主要调用**：`read_run`


<a id="fn-6"></a>
### `FakeHarnessBase.event_types`

- **定义**：`def event_types(self)`
- **定义位置**：`tests/test_m7_config_option.py:316`（[查看源码](../../../../tests/test_m7_config_option.py#L316)）
- **种类与所属**：方法，属于类 `FakeHarnessBase`（[FakeHarnessBase](test_m7_config_option.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 event types（主要调用 `events`；返回 list/生成器）
- **主要调用**：`events`


<a id="fn-7"></a>
### `DialectParamsTest.test_01_kimi_uses_config_id_not_id`

- **定义**：`def test_01_kimi_uses_config_id_not_id(self)`
- **定义位置**：`tests/test_m7_config_option.py:323`（[查看源码](../../../../tests/test_m7_config_option.py#L323)）
- **种类与所属**：方法，属于类 `DialectParamsTest`（[DialectParamsTest](test_m7_config_option.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 kimi uses config id not id；调用 KimiDialect、assertEqual、assertNotIn
- **主要调用**：`KimiDialect`、`assertEqual`、`assertNotIn`


<a id="fn-8"></a>
### `DialectParamsTest.test_02_kimi_with_type_keeps_config_id`

- **定义**：`def test_02_kimi_with_type_keeps_config_id(self)`
- **定义位置**：`tests/test_m7_config_option.py:337`（[查看源码](../../../../tests/test_m7_config_option.py#L337)）
- **种类与所属**：方法，属于类 `DialectParamsTest`（[DialectParamsTest](test_m7_config_option.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 kimi with type keeps config id；调用 KimiDialect、assertEqual、assertNotIn
- **主要调用**：`KimiDialect`、`assertEqual`、`assertNotIn`


<a id="fn-9"></a>
### `DialectParamsTest.test_03_base_dialect_generic_shape`

- **定义**：`def test_03_base_dialect_generic_shape(self)`
- **定义位置**：`tests/test_m7_config_option.py:350`（[查看源码](../../../../tests/test_m7_config_option.py#L350)）
- **种类与所属**：方法，属于类 `DialectParamsTest`（[DialectParamsTest](test_m7_config_option.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 base dialect generic shape；调用 AcpDialect、assertEqual、assertNotIn
- **主要调用**：`AcpDialect`、`assertEqual`、`assertNotIn`


<a id="fn-10"></a>
### `ApplyModelTest.test_10_session_sends_set_config_option`

- **定义**：`def test_10_session_sends_set_config_option(self)`
- **定义位置**：`tests/test_m7_config_option.py:363`（[查看源码](../../../../tests/test_m7_config_option.py#L363)）
- **种类与所属**：方法，属于类 `ApplyModelTest`（[ApplyModelTest](test_m7_config_option.py.md#cls-2)）；类基类：`FakeHarnessBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：10 session sends set config option；调用 make_session、start、set_config_calls
- **主要调用**：`make_session`、`start`、`set_config_calls`、`assertEqual`、`len`、`assertNotIn`


<a id="fn-11"></a>
### `ApplyModelTest.test_11_model_applied_and_event_payload`

- **定义**：`def test_11_model_applied_and_event_payload(self)`
- **定义位置**：`tests/test_m7_config_option.py:374`（[查看源码](../../../../tests/test_m7_config_option.py#L374)）
- **种类与所属**：方法，属于类 `ApplyModelTest`（[ApplyModelTest](test_m7_config_option.py.md#cls-2)）；类基类：`FakeHarnessBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：11 model applied and event payload；调用 make_session、start、assertEqual
- **主要调用**：`make_session`、`start`、`assertEqual`、`events`、`len`、`assertIn`


<a id="fn-12"></a>
### `ApplyModelTest.test_12_current_value_mismatch_fails`

- **定义**：`def test_12_current_value_mismatch_fails(self)`
- **定义位置**：`tests/test_m7_config_option.py:390`（[查看源码](../../../../tests/test_m7_config_option.py#L390)）
- **种类与所属**：方法，属于类 `ApplyModelTest`（[ApplyModelTest](test_m7_config_option.py.md#cls-2)）；类基类：`FakeHarnessBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：12 current value mismatch fails；调用 make_session、assertRaises、start
- **主要调用**：`make_session`、`assertRaises`、`start`、`assertEqual`、`get`、`assertNotEqual`、`assertNotIn`、`event_types`


<a id="fn-13"></a>
### `ApplyModelTest.test_13_bad_value_keeps_peer_words`

- **定义**：`def test_13_bad_value_keeps_peer_words(self)`
- **定义位置**：`tests/test_m7_config_option.py:403`（[查看源码](../../../../tests/test_m7_config_option.py#L403)）
- **种类与所属**：方法，属于类 `ApplyModelTest`（[ApplyModelTest](test_m7_config_option.py.md#cls-2)）；类基类：`FakeHarnessBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：13 bad value keeps peer words；调用 make_session、assertRaises、start
- **主要调用**：`make_session`、`assertRaises`、`start`、`assertIn`、`get`、`assertEqual`、`classify_error`、`assertNotIn`、`event_types`


<a id="fn-14"></a>
### `ApplyModelTest.test_14_usage_limit_is_not_model_error`

- **定义**：`def test_14_usage_limit_is_not_model_error(self)`
- **定义位置**：`tests/test_m7_config_option.py:425`（[查看源码](../../../../tests/test_m7_config_option.py#L425)）
- **种类与所属**：方法，属于类 `ApplyModelTest`（[ApplyModelTest](test_m7_config_option.py.md#cls-2)）；类基类：`FakeHarnessBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：14 usage limit is not model error；调用 make_session、assertRaises、start
- **主要调用**：`make_session`、`assertRaises`、`start`、`assertEqual`、`assertNotEqual`


<a id="fn-15"></a>
### `ApplyModelTest.test_15_auth_failure_is_classified`

- **定义**：`def test_15_auth_failure_is_classified(self)`
- **定义位置**：`tests/test_m7_config_option.py:434`（[查看源码](../../../../tests/test_m7_config_option.py#L434)）
- **种类与所属**：方法，属于类 `ApplyModelTest`（[ApplyModelTest](test_m7_config_option.py.md#cls-2)）；类基类：`FakeHarnessBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：15 auth failure is classified；调用 make_session、assertRaises、start
- **主要调用**：`make_session`、`assertRaises`、`start`、`assertEqual`


<a id="fn-16"></a>
### `ApplyModelTest.test_16_harness_without_model_option_fails`

- **定义**：`def test_16_harness_without_model_option_fails(self)`
- **定义位置**：`tests/test_m7_config_option.py:441`（[查看源码](../../../../tests/test_m7_config_option.py#L441)）
- **种类与所属**：方法，属于类 `ApplyModelTest`（[ApplyModelTest](test_m7_config_option.py.md#cls-2)）；类基类：`FakeHarnessBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：16 harness without model option fails；调用 make_session、assertRaises、start
- **主要调用**：`make_session`、`assertRaises`、`start`、`assertEqual`、`get`、`assertIn`、`set_config_calls`、`assertNotIn`、`event_types`


<a id="fn-17"></a>
### `ApplyModelTest.test_17_no_model_bound_sends_nothing`

- **定义**：`def test_17_no_model_bound_sends_nothing(self)`
- **定义位置**：`tests/test_m7_config_option.py:455`（[查看源码](../../../../tests/test_m7_config_option.py#L455)）
- **种类与所属**：方法，属于类 `ApplyModelTest`（[ApplyModelTest](test_m7_config_option.py.md#cls-2)）；类基类：`FakeHarnessBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：17 no model bound sends nothing；调用 make_session、start、assertEqual
- **主要调用**：`make_session`、`start`、`assertEqual`、`set_config_calls`、`events`、`assertIsNone`


<a id="fn-18"></a>
### `ApplyModelTest.test_18_event_types_stay_in_closed_list`

- **定义**：`def test_18_event_types_stay_in_closed_list(self)`
- **定义位置**：`tests/test_m7_config_option.py:467`（[查看源码](../../../../tests/test_m7_config_option.py#L467)）
- **种类与所属**：方法，属于类 `ApplyModelTest`（[ApplyModelTest](test_m7_config_option.py.md#cls-2)）；类基类：`FakeHarnessBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：18 event types stay in closed list；调用 make_session、start、event_types
- **主要调用**：`make_session`、`start`、`event_types`、`assertIn`


<a id="fn-19"></a>
### `ContextParamsGateTest._section`

- **定义**：`def _section(self, **extra)`
- **定义位置**：`tests/test_m7_config_option.py:477`（[查看源码](../../../../tests/test_m7_config_option.py#L477)）
- **种类与所属**：方法，属于类 `ContextParamsGateTest`（[ContextParamsGateTest](test_m7_config_option.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**extra` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 section`
- **作用**：内部辅助 section（主要调用 `update`；返回 变量 section）
- **主要调用**：`update`


<a id="fn-20"></a>
### `ContextParamsGateTest.test_20_equal_models_pass`

- **定义**：`def test_20_equal_models_pass(self)`
- **定义位置**：`tests/test_m7_config_option.py:487`（[查看源码](../../../../tests/test_m7_config_option.py#L487)）
- **种类与所属**：方法，属于类 `ContextParamsGateTest`（[ContextParamsGateTest](test_m7_config_option.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：20 equal models pass；调用 judge、_section、assertNotIn
- **主要调用**：`judge`、`_section`、`assertNotIn`


<a id="fn-21"></a>
### `ContextParamsGateTest.test_21_different_models_are_missing`

- **定义**：`def test_21_different_models_are_missing(self)`
- **定义位置**：`tests/test_m7_config_option.py:495`（[查看源码](../../../../tests/test_m7_config_option.py#L495)）
- **种类与所属**：方法，属于类 `ContextParamsGateTest`（[ContextParamsGateTest](test_m7_config_option.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：21 different models are missing；调用 judge、_section、assertIn
- **主要调用**：`judge`、`_section`、`assertIn`、`assertFalse`


<a id="fn-22"></a>
### `ContextParamsGateTest.test_22_missing_fields_keep_old_rule`

- **定义**：`def test_22_missing_fields_keep_old_rule(self)`
- **定义位置**：`tests/test_m7_config_option.py:504`（[查看源码](../../../../tests/test_m7_config_option.py#L504)）
- **种类与所属**：方法，属于类 `ContextParamsGateTest`（[ContextParamsGateTest](test_m7_config_option.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：22 missing fields keep old rule；调用 judge、_section、assertNotIn
- **主要调用**：`judge`、`_section`、`assertNotIn`、`assertIn`


<a id="fn-23"></a>
### `ContextParamsGateTest.test_23_only_one_field_is_missing`

- **定义**：`def test_23_only_one_field_is_missing(self)`
- **定义位置**：`tests/test_m7_config_option.py:514`（[查看源码](../../../../tests/test_m7_config_option.py#L514)）
- **种类与所属**：方法，属于类 `ContextParamsGateTest`（[ContextParamsGateTest](test_m7_config_option.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：23 only one field is missing；调用 judge、_section、assertIn
- **主要调用**：`judge`、`_section`、`assertIn`


<a id="fn-24"></a>
### `ContextParamsGateTest.test_24_applied_ok_must_be_true`

- **定义**：`def test_24_applied_ok_must_be_true(self)`
- **定义位置**：`tests/test_m7_config_option.py:524`（[查看源码](../../../../tests/test_m7_config_option.py#L524)）
- **种类与所属**：方法，属于类 `ContextParamsGateTest`（[ContextParamsGateTest](test_m7_config_option.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：24 applied ok must be true；调用 judge、_section、assertIn
- **主要调用**：`judge`、`_section`、`assertIn`


<a id="fn-25"></a>
### `RunnerModelTest.test_30_runner_passes_bound_model`

- **定义**：`def test_30_runner_passes_bound_model(self)`
- **定义位置**：`tests/test_m7_config_option.py:536`（[查看源码](../../../../tests/test_m7_config_option.py#L536)）
- **种类与所属**：方法，属于类 `RunnerModelTest`（[RunnerModelTest](test_m7_config_option.py.md#cls-4)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：30 runner passes bound model；调用 run_workflow、assertTrue、assertEqual
- **主要调用**：`run_workflow`、`assertTrue`、`assertEqual`、`get`、`assertIn`


<a id="fn-26"></a>
### `RunnerModelTest.test_31_declared_mismatch_is_counted`

- **定义**：`def test_31_declared_mismatch_is_counted(self)`
- **定义位置**：`tests/test_m7_config_option.py:545`（[查看源码](../../../../tests/test_m7_config_option.py#L545)）
- **种类与所属**：方法，属于类 `RunnerModelTest`（[RunnerModelTest](test_m7_config_option.py.md#cls-4)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：31 declared mismatch is counted；调用 _patch、run_workflow、assertTrue
- **主要调用**：`_patch`、`run_workflow`、`assertTrue`、`assertEqual`


<a id="fn-27"></a>
### `StartupConfigTest._session`

- **定义**：`def _session(self, dialect, response = None, error = None, initial = None)`
- **定义位置**：`tests/test_m7_config_option.py:570`（[查看源码](../../../../tests/test_m7_config_option.py#L570)）
- **种类与所属**：方法，属于类 `StartupConfigTest`（[StartupConfigTest](test_m7_config_option.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `dialect` | — | — | 位置参数 | 是 | — |
  | `response` | — | `None` | 位置参数 | 否 | — |
  | `error` | — | `None` | 位置参数 | 否 | — |
  | `initial` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 session`
- **作用**：内部辅助 session（主要调用 `__new__`；返回 变量 session）
- **主要调用**：`__new__`


<a id="fn-28"></a>
### `StartupConfigTest._session.<locals>.fake_request`

- **定义**：`def fake_request(method, params, timeout = None)`
- **定义位置**：`tests/test_m7_config_option.py:579`（[查看源码](../../../../tests/test_m7_config_option.py#L579)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 response`
- **作用**：函数 fake request（主要调用 `append`；返回 变量 response）
- **主要调用**：`append`
- **可能抛出**：`error`


<a id="fn-29"></a>
### `StartupConfigTest.test_01_mcode_startup_asks_permission_mode_default`

- **定义**：`def test_01_mcode_startup_asks_permission_mode_default(self)`
- **定义位置**：`tests/test_m7_config_option.py:588`（[查看源码](../../../../tests/test_m7_config_option.py#L588)）
- **种类与所属**：方法，属于类 `StartupConfigTest`（[StartupConfigTest](test_m7_config_option.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 mcode startup asks permission mode default；调用 MCodeDialect、assertEqual
- **主要调用**：`MCodeDialect`、`assertEqual`


<a id="fn-30"></a>
### `StartupConfigTest.test_02_other_dialects_have_no_startup_config`

- **定义**：`def test_02_other_dialects_have_no_startup_config(self)`
- **定义位置**：`tests/test_m7_config_option.py:593`（[查看源码](../../../../tests/test_m7_config_option.py#L593)）
- **种类与所属**：方法，属于类 `StartupConfigTest`（[StartupConfigTest](test_m7_config_option.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 other dialects have no startup config；调用 assertEqual、KimiDialect、AcpDialect
- **主要调用**：`assertEqual`、`KimiDialect`、`AcpDialect`


<a id="fn-31"></a>
### `StartupConfigTest.test_03_apply_startup_config_sends_and_verifies`

- **定义**：`def test_03_apply_startup_config_sends_and_verifies(self)`
- **定义位置**：`tests/test_m7_config_option.py:597`（[查看源码](../../../../tests/test_m7_config_option.py#L597)）
- **种类与所属**：方法，属于类 `StartupConfigTest`（[StartupConfigTest](test_m7_config_option.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 apply startup config sends and verifies；调用 _session、MCodeDialect、_apply_startup_config
- **主要调用**：`_session`、`MCodeDialect`、`_apply_startup_config`、`assertEqual`、`len`、`_config_option_items`


<a id="fn-32"></a>
### `StartupConfigTest.test_04_startup_config_not_applied_raises`

- **定义**：`def test_04_startup_config_not_applied_raises(self)`
- **定义位置**：`tests/test_m7_config_option.py:611`（[查看源码](../../../../tests/test_m7_config_option.py#L611)）
- **种类与所属**：方法，属于类 `StartupConfigTest`（[StartupConfigTest](test_m7_config_option.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：04 startup config not applied raises；调用 _session、MCodeDialect、assertRaises
- **主要调用**：`_session`、`MCodeDialect`、`assertRaises`、`_apply_startup_config`、`assertEqual`、`get`


<a id="fn-33"></a>
### `StartupConfigTest.test_05_missing_option_in_response_raises`

- **定义**：`def test_05_missing_option_in_response_raises(self)`
- **定义位置**：`tests/test_m7_config_option.py:622`（[查看源码](../../../../tests/test_m7_config_option.py#L622)）
- **种类与所属**：方法，属于类 `StartupConfigTest`（[StartupConfigTest](test_m7_config_option.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：05 missing option in response raises；调用 _session、MCodeDialect、assertRaises
- **主要调用**：`_session`、`MCodeDialect`、`assertRaises`、`_apply_startup_config`、`assertEqual`、`get`


<a id="fn-34"></a>
### `StartupConfigTest.test_06_peer_error_keeps_category_and_adds_reason`

- **定义**：`def test_06_peer_error_keeps_category_and_adds_reason(self)`
- **定义位置**：`tests/test_m7_config_option.py:630`（[查看源码](../../../../tests/test_m7_config_option.py#L630)）
- **种类与所属**：方法，属于类 `StartupConfigTest`（[StartupConfigTest](test_m7_config_option.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：06 peer error keeps category and adds reason；调用 PlatformError、_session、MCodeDialect
- **主要调用**：`PlatformError`、`_session`、`MCodeDialect`、`assertRaises`、`_apply_startup_config`、`assertEqual`、`get`
