# `tests/test_m9_dialects.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m9_dialects.py) · 行数 574 · 类 11 · 函数/方法 40

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m9_dialects.py`
- **语言/类型**：python
- **行数**：574
- **模块用途**：T2 Qoder CN 与 MCode 的 ACP dialect 验收测试（M9 契约第 4 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
T2 Qoder CN 与 MCode 的 ACP dialect 验收测试（M9 契约第 4 节）。

运行：python3 tests/test_m9_dialects.py

零依赖，只用标准库。**不真跑 Qoder／MCode 进程**（要登录与额度）：
全部用构造帧与临时目录构造状态。

覆盖（任务书 §4）：
  1. 注册：get_dialect("qoder")／get_dialect("mcode") 能取到，kimi 仍是原对象；
  2. Qoder：二进制名优先 qoderclicn；--acp 入口正确；
  3. Qoder：未登录时给明确错误（临时 QODERCN_CONFIG_DIR 构造未登录态）；
  4. Qoder：Invalid session identifier 判为会话丢失并走 handoff；
  5. Qoder：取消后 3 秒宽限（可注入时钟，不真睡）；
  6. Qoder：标题 "Ask user" 的表单识别为提问；
  7. Qoder：没有 plan 模式——请求 plan 明确拒绝并留痕，不静默降级；
  8. MCode：permissionMode 走 config option；ask→default、auto→auto、
     bypass→bypassPermissions；未知值不瞎猜；
  9. MCode：提问识别；resume 优先；
 10. 两家 parse_update 对未知 kind 不丢信息；
 11. 事件类型没跑出既有清单。
```
</details>

## 依赖导入

`os`、`sys`、`tempfile`、`unittest`、`core.errors`、`host.dialects`、`host.dialects.kimi`、`host.dialects.mcode`、`host.dialects.qoder`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 30 |
| `CONTRACT_EVENT_TYPES` | — | `frozenset(['project.detected', 'project.initialized', 'project.baseline_committed', 'proj…` | 40 |
| `EXTRA_EVENT_TYPES` | — | `frozenset(['acp.session.update'])` | 69 |
| `ALLOWED_EVENT_TYPES` | — | `CONTRACT_EVENT_TYPES \| EXTRA_EVENT_TYPES` | 71 |

## 类与继承

<a id="cls-0"></a>
### `TestRegistration`

- **定义位置**：`tests/test_m9_dialects.py:74`（[查看源码](../../../../tests/test_m9_dialects.py#L74)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：1. 注册。
- **方法**（4）：`test_get_dialect_returns_qoder_and_mcode`、`test_dialect_names_contains_all_three`、`test_kimi_still_the_same_dialect`、`test_unknown_name_raises_key_error`

<details><summary>docstring / 说明原文</summary>

```text
1. 注册。
```
</details>


<a id="cls-1"></a>
### `TestQoderEntry`

- **定义位置**：`tests/test_m9_dialects.py:108`（[查看源码](../../../../tests/test_m9_dialects.py#L108)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：2. Qoder：二进制名与入口。
- **方法**（5）：`test_binary_name_prefers_qoderclicn`、`test_resolve_binary_finds_qoderclicn_first`、`test_resolve_binary_falls_back_to_qodercn`、`test_entry_flag_is_acp`、`test_harness_entry_uses_qoderclicn`

<details><summary>docstring / 说明原文</summary>

```text
2. Qoder：二进制名与入口。
```
</details>


<a id="cls-2"></a>
### `TestQoderLogin`

- **定义位置**：`tests/test_m9_dialects.py:150`（[查看源码](../../../../tests/test_m9_dialects.py#L150)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：3. Qoder：未登录时的明确错误。
- **方法**（4）：`test_not_logged_in_raises_with_next_step`、`test_logged_in_when_auth_dir_present`、`test_config_dir_prefers_env`、`test_auth_required_error_is_recognized`

<details><summary>docstring / 说明原文</summary>

```text
3. Qoder：未登录时的明确错误。
```
</details>


<a id="cls-3"></a>
### `TestQoderSessionLost`

- **定义位置**：`tests/test_m9_dialects.py:192`（[查看源码](../../../../tests/test_m9_dialects.py#L192)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：4. Qoder：会话丢失走 handoff。
- **类属性/常量**：`MESSAGE` = `'Invalid session identifier "nonexistent-session-id-99999".\`
- **方法**（2）：`test_invalid_session_identifier_is_session_lost`、`test_session_lost_goes_to_handoff`

<details><summary>docstring / 说明原文</summary>

```text
4. Qoder：会话丢失走 handoff。
```
</details>


<a id="cls-4"></a>
### `TestQoderCancelGrace`

- **定义位置**：`tests/test_m9_dialects.py:212`（[查看源码](../../../../tests/test_m9_dialects.py#L212)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：5. Qoder：取消后 3 秒宽限（注入时钟，不真睡）。
- **方法**（3）：`test_grace_constant_is_three_seconds`、`test_grace_with_injected_clock`、`test_pure_function_judgement`

<details><summary>docstring / 说明原文</summary>

```text
5. Qoder：取消后 3 秒宽限（注入时钟，不真睡）。
```
</details>


<a id="cls-5"></a>
### `TestQoderQuestion`

- **定义位置**：`tests/test_m9_dialects.py:237`（[查看源码](../../../../tests/test_m9_dialects.py#L237)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：6. Qoder：标题 "Ask user" 的表单识别为提问。
- **类属性/常量**：`TOOL_CALL` = `{'sessionUpdate': 'tool_call', 'toolCallId': 'call_00_ET_ANh`、`FORM_REQUEST` = `{'mode': 'form', 'sessionId': 's1', 'toolCallId': 'call_00_E`
- **方法**（4）：`test_tool_call_with_ask_user_title_is_question`、`test_form_request_is_question`、`test_form_with_ask_user_title_is_question`、`test_plain_tool_call_is_not_question`

<details><summary>docstring / 说明原文</summary>

```text
6. Qoder：标题 "Ask user" 的表单识别为提问。
```
</details>


<a id="cls-6"></a>
### `TestQoderNoPlanMode`

- **定义位置**：`tests/test_m9_dialects.py:327`（[查看源码](../../../../tests/test_m9_dialects.py#L327)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：7. Qoder：没有 plan 模式，不许静默降级。
- **方法**（3）：`test_plan_mode_is_refused_explicitly`、`test_known_modes_map_explicitly`、`test_unknown_mode_is_refused`

<details><summary>docstring / 说明原文</summary>

```text
7. Qoder：没有 plan 模式，不许静默降级。
```
</details>


<a id="cls-7"></a>
### `TestMCodePermissionMode`

- **定义位置**：`tests/test_m9_dialects.py:363`（[查看源码](../../../../tests/test_m9_dialects.py#L363)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：8. MCode：permissionMode 走 config option。
- **方法**（5）：`test_permission_mode_is_config_option`、`test_set_config_option_params_shape`、`test_three_mode_mappings`、`test_unknown_mode_is_not_guessed`、`test_permission_is_not_a_session_mode`

<details><summary>docstring / 说明原文</summary>

```text
8. MCode：permissionMode 走 config option。
```
</details>


<a id="cls-8"></a>
### `TestMCodeQuestionAndResume`

- **定义位置**：`tests/test_m9_dialects.py:413`（[查看源码](../../../../tests/test_m9_dialects.py#L413)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：9. MCode：提问识别；resume 优先。
- **类属性/常量**：`FORM_REQUEST` = `{'mode': 'form', 'sessionId': 's1', 'message': 'Answer Quest`
- **方法**（4）：`test_form_request_is_question`、`test_non_form_request_is_not_question`、`test_resume_is_preferred`、`test_exec_only_for_readonly_with_snapshot`

<details><summary>docstring / 说明原文</summary>

```text
9. MCode：提问识别；resume 优先。
```
</details>


<a id="cls-9"></a>
### `TestParseUpdateUnknownKinds`

- **定义位置**：`tests/test_m9_dialects.py:467`（[查看源码](../../../../tests/test_m9_dialects.py#L467)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：10. 两家 parse_update 对未知 kind 不丢信息。
- **类属性/常量**：`UNKNOWN` = `{'sessionUpdate': 'totally_unknown_kind', 'payload': {'anyth`
- **方法**（3）：`test_qoder_unknown_kind_keeps_payload`、`test_mcode_unknown_kind_keeps_payload`、`test_non_dict_update_is_kept`

<details><summary>docstring / 说明原文</summary>

```text
10. 两家 parse_update 对未知 kind 不丢信息。
```
</details>


<a id="cls-10"></a>
### `TestEventTypesStayInList`

- **定义位置**：`tests/test_m9_dialects.py:500`（[查看源码](../../../../tests/test_m9_dialects.py#L500)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m9_dialects.py`](test_m9_dialects.py.md)
- **作用**：11. 事件类型没跑出既有清单。
- **类属性/常量**：`QODER_UPDATES` = `[{'sessionUpdate': 'agent_message_chunk', 'content': {'type'`、`MCODE_UPDATES` = `[{'sessionUpdate': 'agent_message_chunk', 'content': {'type'`
- **方法**（3）：`test_qoder_event_types_within_list`、`test_mcode_event_types_within_list`、`test_no_new_event_types_introduced`

<details><summary>docstring / 说明原文</summary>

```text
11. 事件类型没跑出既有清单。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `TestRegistration.test_get_dialect_returns_qoder_and_mcode`

- **定义**：`def test_get_dialect_returns_qoder_and_mcode(self)`
- **定义位置**：`tests/test_m9_dialects.py:77`（[查看源码](../../../../tests/test_m9_dialects.py#L77)）
- **种类与所属**：方法，属于类 `TestRegistration`（[TestRegistration](test_m9_dialects.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：get dialect returns qoder and mcode；调用 assertIsInstance、get_dialect
- **主要调用**：`assertIsInstance`、`get_dialect`


<a id="fn-1"></a>
### `TestRegistration.test_dialect_names_contains_all_three`

- **定义**：`def test_dialect_names_contains_all_three(self)`
- **定义位置**：`tests/test_m9_dialects.py:81`（[查看源码](../../../../tests/test_m9_dialects.py#L81)）
- **种类与所属**：方法，属于类 `TestRegistration`（[TestRegistration](test_m9_dialects.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：dialect names contains all three；调用 dialect_names、assertIn
- **主要调用**：`dialect_names`、`assertIn`


<a id="fn-2"></a>
### `TestRegistration.test_kimi_still_the_same_dialect`

- **定义**：`def test_kimi_still_the_same_dialect(self)`
- **定义位置**：`tests/test_m9_dialects.py:89`（[查看源码](../../../../tests/test_m9_dialects.py#L89)）
- **种类与所属**：方法，属于类 `TestRegistration`（[TestRegistration](test_m9_dialects.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：kimi still the same dialect；调用 get_dialect、assertIsInstance、assertEqual
- **主要调用**：`get_dialect`、`assertIsInstance`、`assertEqual`、`initialize_params`、`session_new_params`、`prompt_params`


<a id="fn-3"></a>
### `TestRegistration.test_unknown_name_raises_key_error`

- **定义**：`def test_unknown_name_raises_key_error(self)`
- **定义位置**：`tests/test_m9_dialects.py:103`（[查看源码](../../../../tests/test_m9_dialects.py#L103)）
- **种类与所属**：方法，属于类 `TestRegistration`（[TestRegistration](test_m9_dialects.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown name raises key error；调用 assertRaises、get_dialect
- **主要调用**：`assertRaises`、`get_dialect`


<a id="fn-4"></a>
### `TestQoderEntry.test_binary_name_prefers_qoderclicn`

- **定义**：`def test_binary_name_prefers_qoderclicn(self)`
- **定义位置**：`tests/test_m9_dialects.py:111`（[查看源码](../../../../tests/test_m9_dialects.py#L111)）
- **种类与所属**：方法，属于类 `TestQoderEntry`（[TestQoderEntry](test_m9_dialects.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：binary name prefers qoderclicn；调用 assertEqual、assertIn
- **主要调用**：`assertEqual`、`assertIn`


<a id="fn-5"></a>
### `TestQoderEntry.test_resolve_binary_finds_qoderclicn_first`

- **定义**：`def test_resolve_binary_finds_qoderclicn_first(self)`
- **定义位置**：`tests/test_m9_dialects.py:115`（[查看源码](../../../../tests/test_m9_dialects.py#L115)）
- **种类与所属**：方法，属于类 `TestQoderEntry`（[TestQoderEntry](test_m9_dialects.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：resolve binary finds qoderclicn first；调用 TemporaryDirectory、join、open
- **主要调用**：`TemporaryDirectory`、`join`、`open`、`write`、`chmod`、`resolve_binary`、`assertEqual`


<a id="fn-6"></a>
### `TestQoderEntry.test_resolve_binary_falls_back_to_qodercn`

- **定义**：`def test_resolve_binary_falls_back_to_qodercn(self)`
- **定义位置**：`tests/test_m9_dialects.py:126`（[查看源码](../../../../tests/test_m9_dialects.py#L126)）
- **种类与所属**：方法，属于类 `TestQoderEntry`（[TestQoderEntry](test_m9_dialects.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：resolve binary falls back to qodercn；调用 TemporaryDirectory、join、open
- **主要调用**：`TemporaryDirectory`、`join`、`open`、`write`、`chmod`、`assertEqual`、`resolve_binary`


<a id="fn-7"></a>
### `TestQoderEntry.test_entry_flag_is_acp`

- **定义**：`def test_entry_flag_is_acp(self)`
- **定义位置**：`tests/test_m9_dialects.py:134`（[查看源码](../../../../tests/test_m9_dialects.py#L134)）
- **种类与所属**：方法，属于类 `TestQoderEntry`（[TestQoderEntry](test_m9_dialects.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：entry flag is acp；调用 assertEqual、launch_argv
- **主要调用**：`assertEqual`、`launch_argv`


<a id="fn-8"></a>
### `TestQoderEntry.test_harness_entry_uses_qoderclicn`

- **定义**：`def test_harness_entry_uses_qoderclicn(self)`
- **定义位置**：`tests/test_m9_dialects.py:141`（[查看源码](../../../../tests/test_m9_dialects.py#L141)）
- **种类与所属**：方法，属于类 `TestQoderEntry`（[TestQoderEntry](test_m9_dialects.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：harness entry uses qoderclicn；调用 assertEqual、assertIn、assertIs
- **主要调用**：`assertEqual`、`assertIn`、`assertIs`


<a id="fn-9"></a>
### `TestQoderLogin.test_not_logged_in_raises_with_next_step`

- **定义**：`def test_not_logged_in_raises_with_next_step(self)`
- **定义位置**：`tests/test_m9_dialects.py:153`（[查看源码](../../../../tests/test_m9_dialects.py#L153)）
- **种类与所属**：方法，属于类 `TestQoderLogin`（[TestQoderLogin](test_m9_dialects.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：not logged in raises with next step；调用 QoderDialect、TemporaryDirectory、login_state
- **主要调用**：`QoderDialect`、`TemporaryDirectory`、`login_state`、`assertFalse`、`assertRaises`、`ensure_logged_in`、`assertEqual`、`assertIn`


<a id="fn-10"></a>
### `TestQoderLogin.test_logged_in_when_auth_dir_present`

- **定义**：`def test_logged_in_when_auth_dir_present(self)`
- **定义位置**：`tests/test_m9_dialects.py:167`（[查看源码](../../../../tests/test_m9_dialects.py#L167)）
- **种类与所属**：方法，属于类 `TestQoderLogin`（[TestQoderLogin](test_m9_dialects.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：logged in when auth dir present；调用 QoderDialect、TemporaryDirectory、mkdir
- **主要调用**：`QoderDialect`、`TemporaryDirectory`、`mkdir`、`join`、`open`、`write`、`login_state`、`assertTrue`、`ensure_logged_in`


<a id="fn-11"></a>
### `TestQoderLogin.test_config_dir_prefers_env`

- **定义**：`def test_config_dir_prefers_env(self)`
- **定义位置**：`tests/test_m9_dialects.py:179`（[查看源码](../../../../tests/test_m9_dialects.py#L179)）
- **种类与所属**：方法，属于类 `TestQoderLogin`（[TestQoderLogin](test_m9_dialects.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：config dir prefers env；调用 QoderDialect、TemporaryDirectory、login_state
- **主要调用**：`QoderDialect`、`TemporaryDirectory`、`login_state`、`assertEqual`


<a id="fn-12"></a>
### `TestQoderLogin.test_auth_required_error_is_recognized`

- **定义**：`def test_auth_required_error_is_recognized(self)`
- **定义位置**：`tests/test_m9_dialects.py:185`（[查看源码](../../../../tests/test_m9_dialects.py#L185)）
- **种类与所属**：方法，属于类 `TestQoderLogin`（[TestQoderLogin](test_m9_dialects.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：auth required error is recognized；调用 assertTrue、is_auth_required_error、assertFalse
- **主要调用**：`assertTrue`、`is_auth_required_error`、`assertFalse`


<a id="fn-13"></a>
### `TestQoderSessionLost.test_invalid_session_identifier_is_session_lost`

- **定义**：`def test_invalid_session_identifier_is_session_lost(self)`
- **定义位置**：`tests/test_m9_dialects.py:200`（[查看源码](../../../../tests/test_m9_dialects.py#L200)）
- **种类与所属**：方法，属于类 `TestQoderSessionLost`（[TestQoderSessionLost](test_m9_dialects.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：invalid session identifier is session lost；调用 QoderDialect、assertTrue、is_session_lost_error
- **主要调用**：`QoderDialect`、`assertTrue`、`is_session_lost_error`、`assertFalse`


<a id="fn-14"></a>
### `TestQoderSessionLost.test_session_lost_goes_to_handoff`

- **定义**：`def test_session_lost_goes_to_handoff(self)`
- **定义位置**：`tests/test_m9_dialects.py:205`（[查看源码](../../../../tests/test_m9_dialects.py#L205)）
- **种类与所属**：方法，属于类 `TestQoderSessionLost`（[TestQoderSessionLost](test_m9_dialects.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：session lost goes to handoff；调用 QoderDialect、session_lost_handoff、assertTrue
- **主要调用**：`QoderDialect`、`session_lost_handoff`、`assertTrue`、`assertEqual`


<a id="fn-15"></a>
### `TestQoderCancelGrace.test_grace_constant_is_three_seconds`

- **定义**：`def test_grace_constant_is_three_seconds(self)`
- **定义位置**：`tests/test_m9_dialects.py:215`（[查看源码](../../../../tests/test_m9_dialects.py#L215)）
- **种类与所属**：方法，属于类 `TestQoderCancelGrace`（[TestQoderCancelGrace](test_m9_dialects.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：grace constant is three seconds；调用 assertEqual、CancelGrace
- **主要调用**：`assertEqual`、`CancelGrace`


<a id="fn-16"></a>
### `TestQoderCancelGrace.test_grace_with_injected_clock`

- **定义**：`def test_grace_with_injected_clock(self)`
- **定义位置**：`tests/test_m9_dialects.py:219`（[查看源码](../../../../tests/test_m9_dialects.py#L219)）
- **种类与所属**：方法，属于类 `TestQoderCancelGrace`（[TestQoderCancelGrace](test_m9_dialects.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：grace with injected clock；调用 CancelGrace、start、assertFalse
- **主要调用**：`CancelGrace`、`start`、`assertFalse`、`expired`、`assertAlmostEqual`、`remaining`、`assertTrue`、`assertEqual`


<a id="fn-17"></a>
### `TestQoderCancelGrace.test_pure_function_judgement`

- **定义**：`def test_pure_function_judgement(self)`
- **定义位置**：`tests/test_m9_dialects.py:231`（[查看源码](../../../../tests/test_m9_dialects.py#L231)）
- **种类与所属**：方法，属于类 `TestQoderCancelGrace`（[TestQoderCancelGrace](test_m9_dialects.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：pure function judgement；调用 assertFalse、cancel_grace_expired、assertTrue
- **主要调用**：`assertFalse`、`cancel_grace_expired`、`assertTrue`、`assertAlmostEqual`、`cancel_grace_remaining`


<a id="fn-18"></a>
### `TestQoderQuestion.test_tool_call_with_ask_user_title_is_question`

- **定义**：`def test_tool_call_with_ask_user_title_is_question(self)`
- **定义位置**：`tests/test_m9_dialects.py:285`（[查看源码](../../../../tests/test_m9_dialects.py#L285)）
- **种类与所属**：方法，属于类 `TestQoderQuestion`（[TestQoderQuestion](test_m9_dialects.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：tool call with ask user title is question；调用 QoderDialect、assertTrue、is_question_update
- **主要调用**：`QoderDialect`、`assertTrue`、`is_question_update`、`parse_update`、`assertEqual`、`len`


<a id="fn-19"></a>
### `TestQoderQuestion.test_form_request_is_question`

- **定义**：`def test_form_request_is_question(self)`
- **定义位置**：`tests/test_m9_dialects.py:299`（[查看源码](../../../../tests/test_m9_dialects.py#L299)）
- **种类与所属**：方法，属于类 `TestQoderQuestion`（[TestQoderQuestion](test_m9_dialects.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：form request is question；调用 QoderDialect、assertTrue、is_question_request
- **主要调用**：`QoderDialect`、`assertTrue`、`is_question_request`、`question_from_request`、`assertEqual`、`len`


<a id="fn-20"></a>
### `TestQoderQuestion.test_form_with_ask_user_title_is_question`

- **定义**：`def test_form_with_ask_user_title_is_question(self)`
- **定义位置**：`tests/test_m9_dialects.py:308`（[查看源码](../../../../tests/test_m9_dialects.py#L308)）
- **种类与所属**：方法，属于类 `TestQoderQuestion`（[TestQoderQuestion](test_m9_dialects.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：form with ask user title is question；调用 QoderDialect、dict、assertTrue
- **主要调用**：`QoderDialect`、`dict`、`assertTrue`、`is_question_request`、`assertEqual`、`question_from_request`


<a id="fn-21"></a>
### `TestQoderQuestion.test_plain_tool_call_is_not_question`

- **定义**：`def test_plain_tool_call_is_not_question(self)`
- **定义位置**：`tests/test_m9_dialects.py:315`（[查看源码](../../../../tests/test_m9_dialects.py#L315)）
- **种类与所属**：方法，属于类 `TestQoderQuestion`（[TestQoderQuestion](test_m9_dialects.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：plain tool call is not question；调用 QoderDialect、assertFalse、is_question_update
- **主要调用**：`QoderDialect`、`assertFalse`、`is_question_update`、`assertNotIn`、`parse_update`


<a id="fn-22"></a>
### `TestQoderNoPlanMode.test_plan_mode_is_refused_explicitly`

- **定义**：`def test_plan_mode_is_refused_explicitly(self)`
- **定义位置**：`tests/test_m9_dialects.py:330`（[查看源码](../../../../tests/test_m9_dialects.py#L330)）
- **种类与所属**：方法，属于类 `TestQoderNoPlanMode`（[TestQoderNoPlanMode](test_m9_dialects.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：plan mode is refused explicitly；调用 QoderDialect、assertRaises、set_mode_params
- **主要调用**：`QoderDialect`、`assertRaises`、`set_mode_params`、`assertEqual`、`assertIn`


<a id="fn-23"></a>
### `TestQoderNoPlanMode.test_known_modes_map_explicitly`

- **定义**：`def test_known_modes_map_explicitly(self)`
- **定义位置**：`tests/test_m9_dialects.py:341`（[查看源码](../../../../tests/test_m9_dialects.py#L341)）
- **种类与所属**：方法，属于类 `TestQoderNoPlanMode`（[TestQoderNoPlanMode](test_m9_dialects.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：known modes map explicitly；调用 QoderDialect、assertEqual、set_mode_params
- **主要调用**：`QoderDialect`、`assertEqual`、`set_mode_params`


<a id="fn-24"></a>
### `TestQoderNoPlanMode.test_unknown_mode_is_refused`

- **定义**：`def test_unknown_mode_is_refused(self)`
- **定义位置**：`tests/test_m9_dialects.py:357`（[查看源码](../../../../tests/test_m9_dialects.py#L357)）
- **种类与所属**：方法，属于类 `TestQoderNoPlanMode`（[TestQoderNoPlanMode](test_m9_dialects.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown mode is refused；调用 QoderDialect、assertRaises、set_mode_params
- **主要调用**：`QoderDialect`、`assertRaises`、`set_mode_params`


<a id="fn-25"></a>
### `TestMCodePermissionMode.test_permission_mode_is_config_option`

- **定义**：`def test_permission_mode_is_config_option(self)`
- **定义位置**：`tests/test_m9_dialects.py:366`（[查看源码](../../../../tests/test_m9_dialects.py#L366)）
- **种类与所属**：方法，属于类 `TestMCodePermissionMode`（[TestMCodePermissionMode](test_m9_dialects.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：permission mode is config option；调用 MCodeDialect、assertEqual、session_new_params
- **主要调用**：`MCodeDialect`、`assertEqual`、`session_new_params`、`len`


<a id="fn-26"></a>
### `TestMCodePermissionMode.test_set_config_option_params_shape`

- **定义**：`def test_set_config_option_params_shape(self)`
- **定义位置**：`tests/test_m9_dialects.py:375`（[查看源码](../../../../tests/test_m9_dialects.py#L375)）
- **种类与所属**：方法，属于类 `TestMCodePermissionMode`（[TestMCodePermissionMode](test_m9_dialects.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：set config option params shape；调用 MCodeDialect、set_config_option_params、assertEqual
- **主要调用**：`MCodeDialect`、`set_config_option_params`、`assertEqual`


<a id="fn-27"></a>
### `TestMCodePermissionMode.test_three_mode_mappings`

- **定义**：`def test_three_mode_mappings(self)`
- **定义位置**：`tests/test_m9_dialects.py:382`（[查看源码](../../../../tests/test_m9_dialects.py#L382)）
- **种类与所属**：方法，属于类 `TestMCodePermissionMode`（[TestMCodePermissionMode](test_m9_dialects.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：three mode mappings；调用 MCodeDialect、assertEqual、permission_mode_value
- **主要调用**：`MCodeDialect`、`assertEqual`、`permission_mode_value`


<a id="fn-28"></a>
### `TestMCodePermissionMode.test_unknown_mode_is_not_guessed`

- **定义**：`def test_unknown_mode_is_not_guessed(self)`
- **定义位置**：`tests/test_m9_dialects.py:390`（[查看源码](../../../../tests/test_m9_dialects.py#L390)）
- **种类与所属**：方法，属于类 `TestMCodePermissionMode`（[TestMCodePermissionMode](test_m9_dialects.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown mode is not guessed；调用 MCodeDialect、assertRaises、permission_mode_value
- **主要调用**：`MCodeDialect`、`assertRaises`、`permission_mode_value`、`assertEqual`


<a id="fn-29"></a>
### `TestMCodePermissionMode.test_permission_is_not_a_session_mode`

- **定义**：`def test_permission_is_not_a_session_mode(self)`
- **定义位置**：`tests/test_m9_dialects.py:399`（[查看源码](../../../../tests/test_m9_dialects.py#L399)）
- **种类与所属**：方法，属于类 `TestMCodePermissionMode`（[TestMCodePermissionMode](test_m9_dialects.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：permission is not a session mode；调用 MCodeDialect、assertRaises、set_mode_params
- **主要调用**：`MCodeDialect`、`assertRaises`、`set_mode_params`、`assertEqual`


<a id="fn-30"></a>
### `TestMCodeQuestionAndResume.test_form_request_is_question`

- **定义**：`def test_form_request_is_question(self)`
- **定义位置**：`tests/test_m9_dialects.py:433`（[查看源码](../../../../tests/test_m9_dialects.py#L433)）
- **种类与所属**：方法，属于类 `TestMCodeQuestionAndResume`（[TestMCodeQuestionAndResume](test_m9_dialects.py.md#cls-8)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：form request is question；调用 MCodeDialect、assertTrue、is_question_request
- **主要调用**：`MCodeDialect`、`assertTrue`、`is_question_request`、`question_from_request`、`assertEqual`


<a id="fn-31"></a>
### `TestMCodeQuestionAndResume.test_non_form_request_is_not_question`

- **定义**：`def test_non_form_request_is_not_question(self)`
- **定义位置**：`tests/test_m9_dialects.py:441`（[查看源码](../../../../tests/test_m9_dialects.py#L441)）
- **种类与所属**：方法，属于类 `TestMCodeQuestionAndResume`（[TestMCodeQuestionAndResume](test_m9_dialects.py.md#cls-8)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：non form request is not question；调用 MCodeDialect、assertFalse、is_question_request
- **主要调用**：`MCodeDialect`、`assertFalse`、`is_question_request`


<a id="fn-32"></a>
### `TestMCodeQuestionAndResume.test_resume_is_preferred`

- **定义**：`def test_resume_is_preferred(self)`
- **定义位置**：`tests/test_m9_dialects.py:446`（[查看源码](../../../../tests/test_m9_dialects.py#L446)）
- **种类与所属**：方法，属于类 `TestMCodeQuestionAndResume`（[TestMCodeQuestionAndResume](test_m9_dialects.py.md#cls-8)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：resume is preferred；调用 MCodeDialect、assertTrue、resume_params
- **主要调用**：`MCodeDialect`、`assertTrue`、`resume_params`、`assertEqual`、`assertIn`


<a id="fn-33"></a>
### `TestMCodeQuestionAndResume.test_exec_only_for_readonly_with_snapshot`

- **定义**：`def test_exec_only_for_readonly_with_snapshot(self)`
- **定义位置**：`tests/test_m9_dialects.py:454`（[查看源码](../../../../tests/test_m9_dialects.py#L454)）
- **种类与所属**：方法，属于类 `TestMCodeQuestionAndResume`（[TestMCodeQuestionAndResume](test_m9_dialects.py.md#cls-8)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：exec only for readonly with snapshot；调用 assertEqual、exec_stage_allowed、assertFalse
- **主要调用**：`assertEqual`、`exec_stage_allowed`、`assertFalse`、`assertIn`


<a id="fn-34"></a>
### `TestParseUpdateUnknownKinds.test_qoder_unknown_kind_keeps_payload`

- **定义**：`def test_qoder_unknown_kind_keeps_payload(self)`
- **定义位置**：`tests/test_m9_dialects.py:475`（[查看源码](../../../../tests/test_m9_dialects.py#L475)）
- **种类与所属**：方法，属于类 `TestParseUpdateUnknownKinds`（[TestParseUpdateUnknownKinds](test_m9_dialects.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：qoder unknown kind keeps payload；调用 QoderDialect、parse_update、assertEqual
- **主要调用**：`QoderDialect`、`parse_update`、`assertEqual`、`len`


<a id="fn-35"></a>
### `TestParseUpdateUnknownKinds.test_mcode_unknown_kind_keeps_payload`

- **定义**：`def test_mcode_unknown_kind_keeps_payload(self)`
- **定义位置**：`tests/test_m9_dialects.py:484`（[查看源码](../../../../tests/test_m9_dialects.py#L484)）
- **种类与所属**：方法，属于类 `TestParseUpdateUnknownKinds`（[TestParseUpdateUnknownKinds](test_m9_dialects.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：mcode unknown kind keeps payload；调用 MCodeDialect、parse_update、assertEqual
- **主要调用**：`MCodeDialect`、`parse_update`、`assertEqual`、`len`


<a id="fn-36"></a>
### `TestParseUpdateUnknownKinds.test_non_dict_update_is_kept`

- **定义**：`def test_non_dict_update_is_kept(self)`
- **定义位置**：`tests/test_m9_dialects.py:493`（[查看源码](../../../../tests/test_m9_dialects.py#L493)）
- **种类与所属**：方法，属于类 `TestParseUpdateUnknownKinds`（[TestParseUpdateUnknownKinds](test_m9_dialects.py.md#cls-9)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：non dict update is kept；调用 QoderDialect、MCodeDialect、parse_update
- **主要调用**：`QoderDialect`、`MCodeDialect`、`parse_update`、`assertEqual`


<a id="fn-37"></a>
### `TestEventTypesStayInList.test_qoder_event_types_within_list`

- **定义**：`def test_qoder_event_types_within_list(self)`
- **定义位置**：`tests/test_m9_dialects.py:537`（[查看源码](../../../../tests/test_m9_dialects.py#L537)）
- **种类与所属**：方法，属于类 `TestEventTypesStayInList`（[TestEventTypesStayInList](test_m9_dialects.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：qoder event types within list；调用 QoderDialect、set、parse_update
- **主要调用**：`QoderDialect`、`set`、`parse_update`、`assertIn`、`add`


<a id="fn-38"></a>
### `TestEventTypesStayInList.test_mcode_event_types_within_list`

- **定义**：`def test_mcode_event_types_within_list(self)`
- **定义位置**：`tests/test_m9_dialects.py:547`（[查看源码](../../../../tests/test_m9_dialects.py#L547)）
- **种类与所属**：方法，属于类 `TestEventTypesStayInList`（[TestEventTypesStayInList](test_m9_dialects.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：mcode event types within list；调用 MCodeDialect、set、parse_update
- **主要调用**：`MCodeDialect`、`set`、`parse_update`、`assertIn`、`add`


<a id="fn-39"></a>
### `TestEventTypesStayInList.test_no_new_event_types_introduced`

- **定义**：`def test_no_new_event_types_introduced(self)`
- **定义位置**：`tests/test_m9_dialects.py:557`（[查看源码](../../../../tests/test_m9_dialects.py#L557)）
- **种类与所属**：方法，属于类 `TestEventTypesStayInList`（[TestEventTypesStayInList](test_m9_dialects.py.md#cls-10)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no new event types introduced；调用 QoderDialect、MCodeDialect、parse_update
- **主要调用**：`QoderDialect`、`MCodeDialect`、`parse_update`、`assertTrue`、`startswith`
