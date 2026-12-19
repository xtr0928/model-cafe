# `tests/test_m6_session.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m6_session.py) · 行数 378 · 类 8 · 函数/方法 28

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m6_session.py`
- **语言/类型**：python
- **行数**：378
- **模块用途**：M6-T4 助手会话的测试（不起真实 harness；真实 Kimi 一轮默认跳过）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M6-T4 助手会话的测试（不起真实 harness；真实 Kimi 一轮默认跳过）。

运行：python3 tests/test_m6_session.py
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`re`、`shutil`、`sys`、`tempfile`、`unittest`、`pathlib`、`types`、`core.errors`、`core.events`、`core.ids`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 20 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 21 |
| `SECRET_SAMPLE` | — | `'sk-liveFAKE0123456789abcd'` | 29 |
| `BINDING_ENABLED` | — | `'schema = 1\\n\\n[assistant]\\nenabled = true\\nname = "platform-helper"\\nallow_commands = ["…` | 31 |
| `BINDING_DISABLED` | — | `'schema = 1\\n\\n[assistant]\\nenabled = false\\nname = "platform-helper"\\n'` | 39 |
| `BINDING_NO_SECTION` | — | `'schema = 1\\n\\n[bind.writer]\\nharness = "kimi"\\n'` | 46 |

## 类与继承

<a id="cls-0"></a>
### `PromptTest`

- **定义位置**：`tests/test_m6_session.py:76`（[查看源码](../../../../tests/test_m6_session.py#L76)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_session.py`](test_m6_session.py.md)
- **作用**：类 `PromptTest`
- **方法**（2）：`test_system_prompt_required_points`、`test_prompt_does_not_include_secret_values`


<a id="cls-1"></a>
### `DisabledTest`

- **定义位置**：`tests/test_m6_session.py:99`（[查看源码](../../../../tests/test_m6_session.py#L99)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_session.py`](test_m6_session.py.md)
- **作用**：类 `DisabledTest`
- **方法**（4）：`setUp`、`tearDown`、`test_missing_section_raises_precondition`、`test_disabled_raises_precondition`


<a id="cls-2"></a>
### `PermissionPolicyTest`

- **定义位置**：`tests/test_m6_session.py:133`（[查看源码](../../../../tests/test_m6_session.py#L133)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_session.py`](test_m6_session.py.md)
- **作用**：类 `PermissionPolicyTest`
- **方法**（5）：`setUp`、`tearDown`、`_params`、`test_exact_title_allowed_and_variants_denied`、`test_allowed_titles_are_exactly_the_tools`


<a id="cls-3"></a>
### `IsolationTest`

- **定义位置**：`tests/test_m6_session.py:194`（[查看源码](../../../../tests/test_m6_session.py#L194)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_session.py`](test_m6_session.py.md)
- **作用**：类 `IsolationTest`
- **方法**（6）：`setUp`、`tearDown`、`test_workdir_is_new_empty_and_not_worktree`、`test_mcp_servers_only_assistant_server`、`test_emit_rejects_unknown_event_types`、`test_quiet_sink_drops_acp_events`


<a id="cls-4"></a>
### `FakeTurn`

- **定义位置**：`tests/test_m6_session.py:243`（[查看源码](../../../../tests/test_m6_session.py#L243)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m6_session.py`](test_m6_session.py.md)
- **作用**：类 `FakeTurn`
- **类属性/常量**：`status` = `'completed'`
- **方法**：无


<a id="cls-5"></a>
### `FakeAcp`

- **定义位置**：`tests/test_m6_session.py:247`（[查看源码](../../../../tests/test_m6_session.py#L247)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m6_session.py`](test_m6_session.py.md)
- **作用**：假 AcpSession：记录构造参数，prompt 时触发一次允许与一次拒绝。
- **类属性/常量**：`instances` = `[]`、`canned_text` = `''`
- **方法**（5）：`__init__`、`start`、`set_mode`、`prompt`、`close`

<details><summary>docstring / 说明原文</summary>

```text
假 AcpSession：记录构造参数，prompt 时触发一次允许与一次拒绝。
```
</details>


<a id="cls-6"></a>
### `AskFlowTest`

- **定义位置**：`tests/test_m6_session.py:293`（[查看源码](../../../../tests/test_m6_session.py#L293)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_session.py`](test_m6_session.py.md)
- **作用**：类 `AskFlowTest`
- **方法**（4）：`setUp`、`tearDown`、`test_ask_returns_contract_structure_and_emits_only_four_types`、`test_workspace_untouched`


<a id="cls-7"></a>
### `RealKimiTest`

- **定义位置**：`tests/test_m6_session.py:372`（[查看源码](../../../../tests/test_m6_session.py#L372)）
- **继承自**：`unittest.TestCase`
- **装饰器**：`@unittest.skipUnless(os.environ.get('CAFE_RUN_REAL_ASSISTANT') == '1', '真实 Kimi 助手会话需要额度（Kimi 月度额度当前耗尽）；设 CAFE_RUN_REAL_ASSISTANT=1 才跑')`
- **所属文件**：[`tests/test_m6_session.py`](test_m6_session.py.md)
- **作用**：类 `RealKimiTest`
- **方法**（1）：`test_real_round`


## 函数与方法

<a id="fn-0"></a>
### `make_session_objects`

- **定义**：`def make_session_objects(tmp, binding_text)`
- **定义位置**：`tests/test_m6_session.py:53`（[查看源码](../../../../tests/test_m6_session.py#L53)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |
  | `binding_text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：构造 session objects（主要调用 `Path`、`write_text`、`mkdir`、`EventStore`；返回 tuple）
- **主要调用**：`Path`、`write_text`、`mkdir`、`EventStore`、`str`、`append`、`new_id`、`close`、`AssistantSession`


<a id="fn-1"></a>
### `PromptTest.test_system_prompt_required_points`

- **定义**：`def test_system_prompt_required_points(self)`
- **定义位置**：`tests/test_m6_session.py:77`（[查看源码](../../../../tests/test_m6_session.py#L77)）
- **种类与所属**：方法，属于类 `PromptTest`（[PromptTest](test_m6_session.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：system prompt required points；调用 system_prompt、assertIn、assertNotRegex
- **主要调用**：`system_prompt`、`assertIn`、`assertNotRegex`、`assertNotIn`


<a id="fn-2"></a>
### `PromptTest.test_prompt_does_not_include_secret_values`

- **定义**：`def test_prompt_does_not_include_secret_values(self)`
- **定义位置**：`tests/test_m6_session.py:91`（[查看源码](../../../../tests/test_m6_session.py#L91)）
- **种类与所属**：方法，属于类 `PromptTest`（[PromptTest](test_m6_session.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：prompt does not include secret values；调用 system_prompt、assertNotIn、assertIn
- **主要调用**：`system_prompt`、`assertNotIn`、`assertIn`


<a id="fn-3"></a>
### `DisabledTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_session.py:100`（[查看源码](../../../../tests/test_m6_session.py#L100)）
- **种类与所属**：方法，属于类 `DisabledTest`（[DisabledTest](test_m6_session.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`）
- **主要调用**：`mkdtemp`


<a id="fn-4"></a>
### `DisabledTest.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_session.py:103`（[查看源码](../../../../tests/test_m6_session.py#L103)）
- **种类与所属**：方法，属于类 `DisabledTest`（[DisabledTest](test_m6_session.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-5"></a>
### `DisabledTest.test_missing_section_raises_precondition`

- **定义**：`def test_missing_section_raises_precondition(self)`
- **定义位置**：`tests/test_m6_session.py:106`（[查看源码](../../../../tests/test_m6_session.py#L106)）
- **种类与所属**：方法，属于类 `DisabledTest`（[DisabledTest](test_m6_session.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing section raises precondition；调用 Path、write_text、assertRaises
- **主要调用**：`Path`、`write_text`、`assertRaises`、`AssistantSession`、`assertEqual`、`assertIn`


<a id="fn-6"></a>
### `DisabledTest.test_disabled_raises_precondition`

- **定义**：`def test_disabled_raises_precondition(self)`
- **定义位置**：`tests/test_m6_session.py:119`（[查看源码](../../../../tests/test_m6_session.py#L119)）
- **种类与所属**：方法，属于类 `DisabledTest`（[DisabledTest](test_m6_session.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：disabled raises precondition；调用 Path、write_text、assertRaises
- **主要调用**：`Path`、`write_text`、`assertRaises`、`AssistantSession`、`assertEqual`、`assertIn`


<a id="fn-7"></a>
### `PermissionPolicyTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_session.py:134`（[查看源码](../../../../tests/test_m6_session.py#L134)）
- **种类与所属**：方法，属于类 `PermissionPolicyTest`（[PermissionPolicyTest](test_m6_session.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_session_objects`）
- **主要调用**：`mkdtemp`、`make_session_objects`


<a id="fn-8"></a>
### `PermissionPolicyTest.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_session.py:138`（[查看源码](../../../../tests/test_m6_session.py#L138)）
- **种类与所属**：方法，属于类 `PermissionPolicyTest`（[PermissionPolicyTest](test_m6_session.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-9"></a>
### `PermissionPolicyTest._params`

- **定义**：`def _params(title)`
- **定义位置**：`tests/test_m6_session.py:146`（[查看源码](../../../../tests/test_m6_session.py#L146)）
- **种类与所属**：静态方法，属于类 `PermissionPolicyTest`（[PermissionPolicyTest](test_m6_session.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 params（返回 dict）


<a id="fn-10"></a>
### `PermissionPolicyTest.test_exact_title_allowed_and_variants_denied`

- **定义**：`def test_exact_title_allowed_and_variants_denied(self)`
- **定义位置**：`tests/test_m6_session.py:156`（[查看源码](../../../../tests/test_m6_session.py#L156)）
- **种类与所属**：方法，属于类 `PermissionPolicyTest`（[PermissionPolicyTest](test_m6_session.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：exact title allowed and variants denied；调用 _DecisionLog、_policy、policy
- **主要调用**：`_DecisionLog`、`_policy`、`policy`、`_params`、`assertEqual`、`get`、`drain`、`len`、`assertTrue`、`all`


<a id="fn-11"></a>
### `PermissionPolicyTest.test_allowed_titles_are_exactly_the_tools`

- **定义**：`def test_allowed_titles_are_exactly_the_tools(self)`
- **定义位置**：`tests/test_m6_session.py:185`（[查看源码](../../../../tests/test_m6_session.py#L185)）
- **种类与所属**：方法，属于类 `PermissionPolicyTest`（[PermissionPolicyTest](test_m6_session.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：allowed titles are exactly the tools；调用 allowed_tool_titles、assertTrue、startswith
- **主要调用**：`allowed_tool_titles`、`assertTrue`、`startswith`、`assertEqual`、`len`、`tool_names`


<a id="fn-12"></a>
### `IsolationTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_session.py:195`（[查看源码](../../../../tests/test_m6_session.py#L195)）
- **种类与所属**：方法，属于类 `IsolationTest`（[IsolationTest](test_m6_session.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_session_objects`）
- **主要调用**：`mkdtemp`、`make_session_objects`


<a id="fn-13"></a>
### `IsolationTest.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_session.py:199`（[查看源码](../../../../tests/test_m6_session.py#L199)）
- **种类与所属**：方法，属于类 `IsolationTest`（[IsolationTest](test_m6_session.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-14"></a>
### `IsolationTest.test_workdir_is_new_empty_and_not_worktree`

- **定义**：`def test_workdir_is_new_empty_and_not_worktree(self)`
- **定义位置**：`tests/test_m6_session.py:206`（[查看源码](../../../../tests/test_m6_session.py#L206)）
- **种类与所属**：方法，属于类 `IsolationTest`（[IsolationTest](test_m6_session.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：workdir is new empty and not worktree；调用 _new_workdir、assertTrue、is_dir
- **主要调用**：`_new_workdir`、`assertTrue`、`is_dir`、`assertEqual`、`list`、`iterdir`、`assertFalse`、`assertNotEqual`、`str`


<a id="fn-15"></a>
### `IsolationTest.test_mcp_servers_only_assistant_server`

- **定义**：`def test_mcp_servers_only_assistant_server(self)`
- **定义位置**：`tests/test_m6_session.py:214`（[查看源码](../../../../tests/test_m6_session.py#L214)）
- **种类与所属**：方法，属于类 `IsolationTest`（[IsolationTest](test_m6_session.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：mcp servers only assistant server；调用 _mcp_servers、assertEqual、len
- **主要调用**：`_mcp_servers`、`assertEqual`、`len`、`assertTrue`、`endswith`、`assertIn`、`realpath`、`index`、`str`


<a id="fn-16"></a>
### `IsolationTest.test_emit_rejects_unknown_event_types`

- **定义**：`def test_emit_rejects_unknown_event_types(self)`
- **定义位置**：`tests/test_m6_session.py:226`（[查看源码](../../../../tests/test_m6_session.py#L226)）
- **种类与所属**：方法，属于类 `IsolationTest`（[IsolationTest](test_m6_session.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：emit rejects unknown event types；调用 assertRaises、_emit
- **主要调用**：`assertRaises`、`_emit`


<a id="fn-17"></a>
### `IsolationTest.test_quiet_sink_drops_acp_events`

- **定义**：`def test_quiet_sink_drops_acp_events(self)`
- **定义位置**：`tests/test_m6_session.py:231`（[查看源码](../../../../tests/test_m6_session.py#L231)）
- **种类与所属**：方法，属于类 `IsolationTest`（[IsolationTest](test_m6_session.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：quiet sink drops acp events；调用 _QuietSink、len、read
- **主要调用**：`_QuietSink`、`len`、`read`、`append`、`assertEqual`


<a id="fn-18"></a>
### `FakeAcp.__init__`

- **定义**：`def __init__(self, **kwargs)`
- **定义位置**：`tests/test_m6_session.py:251`（[查看源码](../../../../tests/test_m6_session.py#L251)）
- **种类与所属**：方法，属于类 `FakeAcp`（[FakeAcp](test_m6_session.py.md#cls-5)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeAcp` 实例
- **主要调用**：`append`


<a id="fn-19"></a>
### `FakeAcp.start`

- **定义**：`def start(self)`
- **定义位置**：`tests/test_m6_session.py:266`（[查看源码](../../../../tests/test_m6_session.py#L266)）
- **种类与所属**：方法，属于类 `FakeAcp`（[FakeAcp](test_m6_session.py.md#cls-5)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 start


<a id="fn-20"></a>
### `FakeAcp.set_mode`

- **定义**：`def set_mode(self, mode_id)`
- **定义位置**：`tests/test_m6_session.py:269`（[查看源码](../../../../tests/test_m6_session.py#L269)）
- **种类与所属**：方法，属于类 `FakeAcp`（[FakeAcp](test_m6_session.py.md#cls-5)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set mode（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-21"></a>
### `FakeAcp.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m6_session.py:272`（[查看源码](../../../../tests/test_m6_session.py#L272)）
- **种类与所属**：方法，属于类 `FakeAcp`（[FakeAcp](test_m6_session.py.md#cls-5)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `SimpleNamespace()`
- **作用**：方法 prompt（主要调用 `append`、`get`、`policy`、`SimpleNamespace`；返回 SimpleNamespace()）
- **主要调用**：`append`、`get`、`policy`、`SimpleNamespace`


<a id="fn-22"></a>
### `FakeAcp.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/test_m6_session.py:287`（[查看源码](../../../../tests/test_m6_session.py#L287)）
- **种类与所属**：方法，属于类 `FakeAcp`（[FakeAcp](test_m6_session.py.md#cls-5)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close


<a id="fn-23"></a>
### `AskFlowTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_session.py:294`（[查看源码](../../../../tests/test_m6_session.py#L294)）
- **种类与所属**：方法，属于类 `AskFlowTest`（[AskFlowTest](test_m6_session.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_session_objects`、`__import__`）
- **主要调用**：`mkdtemp`、`make_session_objects`、`__import__`


<a id="fn-24"></a>
### `AskFlowTest.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_session.py:303`（[查看源码](../../../../tests/test_m6_session.py#L303)）
- **种类与所属**：方法，属于类 `AskFlowTest`（[AskFlowTest](test_m6_session.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-25"></a>
### `AskFlowTest.test_ask_returns_contract_structure_and_emits_only_four_types`

- **定义**：`def test_ask_returns_contract_structure_and_emits_only_four_types(self)`
- **定义位置**：`tests/test_m6_session.py:312`（[查看源码](../../../../tests/test_m6_session.py#L312)）
- **种类与所属**：方法，属于类 `AskFlowTest`（[AskFlowTest](test_m6_session.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：ask returns contract structure and emits only four types；调用 append、ask、assertEqual
- **主要调用**：`append`、`ask`、`assertEqual`、`set`、`assertIn`、`len`、`close`、`EventStore`、`str`、`read`、`assertTrue`、`sorted`


<a id="fn-26"></a>
### `AskFlowTest.test_workspace_untouched`

- **定义**：`def test_workspace_untouched(self)`
- **定义位置**：`tests/test_m6_session.py:356`（[查看源码](../../../../tests/test_m6_session.py#L356)）
- **种类与所属**：方法，属于类 `AskFlowTest`（[AskFlowTest](test_m6_session.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：workspace untouched；调用 Path、mkdir、write_text
- **主要调用**：`Path`、`mkdir`、`write_text`、`sorted`、`iterdir`、`ask`、`close`、`assertEqual`、`read_text`


<a id="fn-27"></a>
### `RealKimiTest.test_real_round`

- **定义**：`def test_real_round(self)`
- **定义位置**：`tests/test_m6_session.py:373`（[查看源码](../../../../tests/test_m6_session.py#L373)）
- **种类与所属**：方法，属于类 `RealKimiTest`（[RealKimiTest](test_m6_session.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：real round
