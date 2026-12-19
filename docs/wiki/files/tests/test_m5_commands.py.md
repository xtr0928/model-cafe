# `tests/test_m5_commands.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m5_commands.py) · 行数 508 · 类 1 · 函数/方法 40

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m5_commands.py`
- **语言/类型**：python
- **行数**：508
- **模块用途**：命令核心验收测试（M5 契约第 3、4、9、13 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
命令核心验收测试（M5 契约第 3、4、9、13 节）。

运行：python3 tests/test_m5_commands.py

所有产物都落在临时目录，不往工作区里写运行产物。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sys`、`tempfile`、`unittest`、`control.commands`、`core.errors`、`core.events`、`core.ids`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 17 |
| `REVISION` | — | `'sha256:' + 'a' * 64` | 40 |
| `UNKNOWN_REVISION` | — | `'sha256:unknown'` | 41 |
| `COMMAND_ID` | — | `'cmd_0123456789ABCDEFGHJKMNPQ'` | 43 |

## 类与继承

<a id="cls-0"></a>
### `CommandCase`

- **定义位置**：`tests/test_m5_commands.py:62`（[查看源码](../../../../tests/test_m5_commands.py#L62)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m5_commands.py`](test_m5_commands.py.md)
- **作用**：类 `CommandCase`
- **方法**（38）：`setUp`、`tearDown`、`events_of`、`event_types`、`test_canonical_json_sorts_keys`、`test_hashes_are_sha256_prefixed`、`test_hash_key_order_does_not_matter`、`test_action_hash_excludes_command_id_requester_reason`、`test_action_hash_tracks_params_and_revision`、`test_duplicate_is_idempotent`、`test_same_id_different_body_conflicts`、`test_risk_table`、`test_each_executable_type_creates_with_right_risk`、`_assert_rejected`、`test_registered_refused_is_rejected_with_reason`、`test_forbidden_l3_is_rejected`、`test_forbidden_illegal_bypass_is_rejected`、`test_unknown_type_is_rejected`、`test_invalid_params_is_rejected`、`test_secret_in_params_is_rejected`、`test_wrong_target_kind_is_rejected`、`test_invalid_request_creates_nothing`、`test_l2_full_path`、`test_illegal_transitions_raise`、`test_terminal_states_have_no_out_edges`、`test_transition_payload_carries_command_id_and_state`、`test_transition_defaults_actor`、`test_transition_on_unknown_command_raises`、`test_state_and_event_land_in_one_transaction`、`test_params_are_redacted_on_disk`、`test_proposed_payload_has_params_keys_only`、`test_result_and_error_are_redacted`、`test_uniqueness_key_workflow_includes_project`、`test_uniqueness_key_other_targets`、`test_active_for_skips_terminal`、`test_list_commands_filters_by_state`、`test_new_prefixes`、`test_classification_tables_are_closed`


## 函数与方法

<a id="fn-0"></a>
### `make_request`

- **定义**：`def make_request(**overrides)`
- **定义位置**：`tests/test_m5_commands.py:46`（[查看源码](../../../../tests/test_m5_commands.py#L46)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**overrides` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 request`
- **作用**：一份合法的 run.start 请求。
- **主要调用**：`update`

<details><summary>docstring / 说明原文</summary>

```text
一份合法的 run.start 请求。
```
</details>


<a id="fn-1"></a>
### `CommandCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m5_commands.py:63`（[查看源码](../../../../tests/test_m5_commands.py#L63)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`EventStore`、`CommandStore`）
- **主要调用**：`mkdtemp`、`join`、`EventStore`、`CommandStore`


<a id="fn-2"></a>
### `CommandCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m5_commands.py:69`（[查看源码](../../../../tests/test_m5_commands.py#L69)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-3"></a>
### `CommandCase.events_of`

- **定义**：`def events_of(self, event_type)`
- **定义位置**：`tests/test_m5_commands.py:78`（[查看源码](../../../../tests/test_m5_commands.py#L78)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 events of（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-4"></a>
### `CommandCase.event_types`

- **定义**：`def event_types(self)`
- **定义位置**：`tests/test_m5_commands.py:81`（[查看源码](../../../../tests/test_m5_commands.py#L81)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 event types（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-5"></a>
### `CommandCase.test_canonical_json_sorts_keys`

- **定义**：`def test_canonical_json_sorts_keys(self)`
- **定义位置**：`tests/test_m5_commands.py:86`（[查看源码](../../../../tests/test_m5_commands.py#L86)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：canonical json sorts keys；调用 assertEqual、canonical_json
- **主要调用**：`assertEqual`、`canonical_json`


<a id="fn-6"></a>
### `CommandCase.test_hashes_are_sha256_prefixed`

- **定义**：`def test_hashes_are_sha256_prefixed(self)`
- **定义位置**：`tests/test_m5_commands.py:92`（[查看源码](../../../../tests/test_m5_commands.py#L92)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：hashes are sha256 prefixed；调用 make_request、request_hash、action_hash
- **主要调用**：`make_request`、`request_hash`、`action_hash`、`assertTrue`、`startswith`、`len`、`assertEqual`、`lower`、`int`


<a id="fn-7"></a>
### `CommandCase.test_hash_key_order_does_not_matter`

- **定义**：`def test_hash_key_order_does_not_matter(self)`
- **定义位置**：`tests/test_m5_commands.py:101`（[查看源码](../../../../tests/test_m5_commands.py#L101)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：hash key order does not matter；调用 make_request、assertEqual、request_hash
- **主要调用**：`make_request`、`assertEqual`、`request_hash`、`action_hash`


<a id="fn-8"></a>
### `CommandCase.test_action_hash_excludes_command_id_requester_reason`

- **定义**：`def test_action_hash_excludes_command_id_requester_reason(self)`
- **定义位置**：`tests/test_m5_commands.py:116`（[查看源码](../../../../tests/test_m5_commands.py#L116)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：action hash excludes command id requester reason；调用 make_request、assertEqual、action_hash
- **主要调用**：`make_request`、`assertEqual`、`action_hash`


<a id="fn-9"></a>
### `CommandCase.test_action_hash_tracks_params_and_revision`

- **定义**：`def test_action_hash_tracks_params_and_revision(self)`
- **定义位置**：`tests/test_m5_commands.py:122`（[查看源码](../../../../tests/test_m5_commands.py#L122)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：action hash tracks params and revision；调用 make_request、assertNotEqual、action_hash
- **主要调用**：`make_request`、`assertNotEqual`、`action_hash`


<a id="fn-10"></a>
### `CommandCase.test_duplicate_is_idempotent`

- **定义**：`def test_duplicate_is_idempotent(self)`
- **定义位置**：`tests/test_m5_commands.py:135`（[查看源码](../../../../tests/test_m5_commands.py#L135)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：duplicate is idempotent；调用 make_request、propose、assertEqual
- **主要调用**：`make_request`、`propose`、`assertEqual`、`assertTrue`、`len`、`read`


<a id="fn-11"></a>
### `CommandCase.test_same_id_different_body_conflicts`

- **定义**：`def test_same_id_different_body_conflicts(self)`
- **定义位置**：`tests/test_m5_commands.py:147`（[查看源码](../../../../tests/test_m5_commands.py#L147)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：same id different body conflicts；调用 propose、make_request、assertEqual
- **主要调用**：`propose`、`make_request`、`assertEqual`、`len`、`read`、`assertFalse`、`events_of`、`assertIn`、`get`


<a id="fn-12"></a>
### `CommandCase.test_risk_table`

- **定义**：`def test_risk_table(self)`
- **定义位置**：`tests/test_m5_commands.py:173`（[查看源码](../../../../tests/test_m5_commands.py#L173)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：risk table；调用 assertEqual、set、keys
- **主要调用**：`assertEqual`、`set`、`keys`、`assertTrue`、`values`


<a id="fn-13"></a>
### `CommandCase.test_each_executable_type_creates_with_right_risk`

- **定义**：`def test_each_executable_type_creates_with_right_risk(self)`
- **定义位置**：`tests/test_m5_commands.py:191`（[查看源码](../../../../tests/test_m5_commands.py#L191)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：each executable type creates with right risk；调用 enumerate、items、make_request
- **主要调用**：`enumerate`、`items`、`make_request`、`propose`、`assertEqual`


<a id="fn-14"></a>
### `CommandCase._assert_rejected`

- **定义**：`def _assert_rejected(self, request, expected_reason)`
- **定义位置**：`tests/test_m5_commands.py:211`（[查看源码](../../../../tests/test_m5_commands.py#L211)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `request` | — | — | 位置参数 | 是 | — |
  | `expected_reason` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 result`
- **作用**：内部辅助 assert rejected（主要调用 `propose`、`assertEqual`、`assertFalse`、`event_types`；返回 变量 result）
- **主要调用**：`propose`、`assertEqual`、`assertFalse`、`event_types`、`assertIn`、`events_of`、`assertTrue`、`get`


<a id="fn-15"></a>
### `CommandCase.test_registered_refused_is_rejected_with_reason`

- **定义**：`def test_registered_refused_is_rejected_with_reason(self)`
- **定义位置**：`tests/test_m5_commands.py:229`（[查看源码](../../../../tests/test_m5_commands.py#L229)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：registered refused is rejected with reason；调用 items、make_request、replace
- **主要调用**：`items`、`make_request`、`replace`、`_assert_rejected`、`events_of`、`assertIn`


<a id="fn-16"></a>
### `CommandCase.test_forbidden_l3_is_rejected`

- **定义**：`def test_forbidden_l3_is_rejected(self)`
- **定义位置**：`tests/test_m5_commands.py:239`（[查看源码](../../../../tests/test_m5_commands.py#L239)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：forbidden l3 is rejected；调用 items、make_request、replace
- **主要调用**：`items`、`make_request`、`replace`、`_assert_rejected`


<a id="fn-17"></a>
### `CommandCase.test_forbidden_illegal_bypass_is_rejected`

- **定义**：`def test_forbidden_illegal_bypass_is_rejected(self)`
- **定义位置**：`tests/test_m5_commands.py:249`（[查看源码](../../../../tests/test_m5_commands.py#L249)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：forbidden illegal bypass is rejected；调用 items、make_request、replace
- **主要调用**：`items`、`make_request`、`replace`、`_assert_rejected`


<a id="fn-18"></a>
### `CommandCase.test_unknown_type_is_rejected`

- **定义**：`def test_unknown_type_is_rejected(self)`
- **定义位置**：`tests/test_m5_commands.py:259`（[查看源码](../../../../tests/test_m5_commands.py#L259)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown type is rejected；调用 make_request、_assert_rejected
- **主要调用**：`make_request`、`_assert_rejected`


<a id="fn-19"></a>
### `CommandCase.test_invalid_params_is_rejected`

- **定义**：`def test_invalid_params_is_rejected(self)`
- **定义位置**：`tests/test_m5_commands.py:263`（[查看源码](../../../../tests/test_m5_commands.py#L263)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：invalid params is rejected；调用 make_request、_assert_rejected
- **主要调用**：`make_request`、`_assert_rejected`


<a id="fn-20"></a>
### `CommandCase.test_secret_in_params_is_rejected`

- **定义**：`def test_secret_in_params_is_rejected(self)`
- **定义位置**：`tests/test_m5_commands.py:267`（[查看源码](../../../../tests/test_m5_commands.py#L267)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：secret in params is rejected；调用 make_request、_assert_rejected
- **主要调用**：`make_request`、`_assert_rejected`


<a id="fn-21"></a>
### `CommandCase.test_wrong_target_kind_is_rejected`

- **定义**：`def test_wrong_target_kind_is_rejected(self)`
- **定义位置**：`tests/test_m5_commands.py:271`（[查看源码](../../../../tests/test_m5_commands.py#L271)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：wrong target kind is rejected；调用 make_request、_assert_rejected、assertEqual
- **主要调用**：`make_request`、`_assert_rejected`、`assertEqual`


<a id="fn-22"></a>
### `CommandCase.test_invalid_request_creates_nothing`

- **定义**：`def test_invalid_request_creates_nothing(self)`
- **定义位置**：`tests/test_m5_commands.py:276`（[查看源码](../../../../tests/test_m5_commands.py#L276)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：invalid request creates nothing；调用 make_request、propose、assertEqual
- **主要调用**：`make_request`、`propose`、`assertEqual`、`assertFalse`、`assertIsNone`、`assertTrue`、`read`、`list_commands`


<a id="fn-23"></a>
### `CommandCase.test_l2_full_path`

- **定义**：`def test_l2_full_path(self)`
- **定义位置**：`tests/test_m5_commands.py:300`（[查看源码](../../../../tests/test_m5_commands.py#L300)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：l2 full path；调用 propose、make_request、transition
- **主要调用**：`propose`、`make_request`、`transition`、`get`、`assertEqual`、`event_types`、`assertIn`


<a id="fn-24"></a>
### `CommandCase.test_illegal_transitions_raise`

- **定义**：`def test_illegal_transitions_raise(self)`
- **定义位置**：`tests/test_m5_commands.py:323`（[查看源码](../../../../tests/test_m5_commands.py#L323)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：illegal transitions raise；调用 propose、make_request、assertRaises
- **主要调用**：`propose`、`make_request`、`assertRaises`、`transition`、`assertEqual`、`get`


<a id="fn-25"></a>
### `CommandCase.test_terminal_states_have_no_out_edges`

- **定义**：`def test_terminal_states_have_no_out_edges(self)`
- **定义位置**：`tests/test_m5_commands.py:337`（[查看源码](../../../../tests/test_m5_commands.py#L337)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：terminal states have no out edges；调用 assertEqual、frozenset、get
- **主要调用**：`assertEqual`、`frozenset`、`get`、`set`


<a id="fn-26"></a>
### `CommandCase.test_transition_payload_carries_command_id_and_state`

- **定义**：`def test_transition_payload_carries_command_id_and_state(self)`
- **定义位置**：`tests/test_m5_commands.py:345`（[查看源码](../../../../tests/test_m5_commands.py#L345)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：transition payload carries command id and state；调用 propose、make_request、transition
- **主要调用**：`propose`、`make_request`、`transition`、`events_of`、`assertEqual`


<a id="fn-27"></a>
### `CommandCase.test_transition_defaults_actor`

- **定义**：`def test_transition_defaults_actor(self)`
- **定义位置**：`tests/test_m5_commands.py:353`（[查看源码](../../../../tests/test_m5_commands.py#L353)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：transition defaults actor；调用 propose、make_request、transition
- **主要调用**：`propose`、`make_request`、`transition`、`events_of`、`assertEqual`


<a id="fn-28"></a>
### `CommandCase.test_transition_on_unknown_command_raises`

- **定义**：`def test_transition_on_unknown_command_raises(self)`
- **定义位置**：`tests/test_m5_commands.py:359`（[查看源码](../../../../tests/test_m5_commands.py#L359)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：transition on unknown command raises；调用 assertRaises、transition
- **主要调用**：`assertRaises`、`transition`


<a id="fn-29"></a>
### `CommandCase.test_state_and_event_land_in_one_transaction`

- **定义**：`def test_state_and_event_land_in_one_transaction(self)`
- **定义位置**：`tests/test_m5_commands.py:365`（[查看源码](../../../../tests/test_m5_commands.py#L365)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：state and event land in one transaction；调用 propose、make_request、assertRaises
- **主要调用**：`propose`、`make_request`、`assertRaises`、`transition`、`assertEqual`、`get`、`events_of`


<a id="fn-30"></a>
### `CommandCase.test_state_and_event_land_in_one_transaction.<locals>.boom`

- **定义**：`def boom(*args, **kwargs)`
- **定义位置**：`tests/test_m5_commands.py:369`（[查看源码](../../../../tests/test_m5_commands.py#L369)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `RuntimeError`）
- **主要调用**：`RuntimeError`
- **可能抛出**：`RuntimeError`


<a id="fn-31"></a>
### `CommandCase.test_params_are_redacted_on_disk`

- **定义**：`def test_params_are_redacted_on_disk(self)`
- **定义位置**：`tests/test_m5_commands.py:385`（[查看源码](../../../../tests/test_m5_commands.py#L385)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：params are redacted on disk；调用 make_request、propose、assertEqual
- **主要调用**：`make_request`、`propose`、`assertEqual`


<a id="fn-32"></a>
### `CommandCase.test_proposed_payload_has_params_keys_only`

- **定义**：`def test_proposed_payload_has_params_keys_only(self)`
- **定义位置**：`tests/test_m5_commands.py:396`（[查看源码](../../../../tests/test_m5_commands.py#L396)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：proposed payload has params keys only；调用 make_request、propose、events_of
- **主要调用**：`make_request`、`propose`、`events_of`、`assertEqual`、`sorted`、`dumps`、`assertNotIn`、`action_hash`、`assertFalse`


<a id="fn-33"></a>
### `CommandCase.test_result_and_error_are_redacted`

- **定义**：`def test_result_and_error_are_redacted(self)`
- **定义位置**：`tests/test_m5_commands.py:412`（[查看源码](../../../../tests/test_m5_commands.py#L412)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：result and error are redacted；调用 propose、make_request、transition
- **主要调用**：`propose`、`make_request`、`transition`、`assertEqual`


<a id="fn-34"></a>
### `CommandCase.test_uniqueness_key_workflow_includes_project`

- **定义**：`def test_uniqueness_key_workflow_includes_project(self)`
- **定义位置**：`tests/test_m5_commands.py:424`（[查看源码](../../../../tests/test_m5_commands.py#L424)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：uniqueness key workflow includes project；调用 propose、make_request、get
- **主要调用**：`propose`、`make_request`、`get`、`assertEqual`、`uniqueness_key`


<a id="fn-35"></a>
### `CommandCase.test_uniqueness_key_other_targets`

- **定义**：`def test_uniqueness_key_other_targets(self)`
- **定义位置**：`tests/test_m5_commands.py:432`（[查看源码](../../../../tests/test_m5_commands.py#L432)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：uniqueness key other targets；调用 propose、make_request、get
- **主要调用**：`propose`、`make_request`、`get`、`assertEqual`、`uniqueness_key`


<a id="fn-36"></a>
### `CommandCase.test_active_for_skips_terminal`

- **定义**：`def test_active_for_skips_terminal(self)`
- **定义位置**：`tests/test_m5_commands.py:446`（[查看源码](../../../../tests/test_m5_commands.py#L446)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：active for skips terminal；调用 propose、make_request、assertEqual
- **主要调用**：`propose`、`make_request`、`assertEqual`、`len`、`active_for`、`transition`


<a id="fn-37"></a>
### `CommandCase.test_list_commands_filters_by_state`

- **定义**：`def test_list_commands_filters_by_state(self)`
- **定义位置**：`tests/test_m5_commands.py:458`（[查看源码](../../../../tests/test_m5_commands.py#L458)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list commands filters by state；调用 propose、make_request、assertEqual
- **主要调用**：`propose`、`make_request`、`assertEqual`、`len`、`list_commands`


<a id="fn-38"></a>
### `CommandCase.test_new_prefixes`

- **定义**：`def test_new_prefixes(self)`
- **定义位置**：`tests/test_m5_commands.py:475`（[查看源码](../../../../tests/test_m5_commands.py#L475)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：new prefixes；调用 assertTrue、new_id、assertEqual
- **主要调用**：`assertTrue`、`new_id`、`assertEqual`


<a id="fn-39"></a>
### `CommandCase.test_classification_tables_are_closed`

- **定义**：`def test_classification_tables_are_closed(self)`
- **定义位置**：`tests/test_m5_commands.py:490`（[查看源码](../../../../tests/test_m5_commands.py#L490)）
- **种类与所属**：方法，属于类 `CommandCase`（[CommandCase](test_m5_commands.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：classification tables are closed；调用 assertEqual、set、keys
- **主要调用**：`assertEqual`、`set`、`keys`、`len`
