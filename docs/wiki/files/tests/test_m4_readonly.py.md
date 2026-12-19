# `tests/test_m4_readonly.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m4_readonly.py) · 行数 405 · 类 8 · 函数/方法 57

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m4_readonly.py`
- **语言/类型**：python
- **行数**：405
- **模块用途**：只读裁决验收测试（M4 契约第 5 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
只读裁决验收测试（M4 契约第 5 节）。

运行：python3 tests/test_m4_readonly.py

只用标准库。mode_lock 用假会话测判定逻辑；真实 Kimi 的探测证据在
tests/probes/logs/m4/kimi-setmode-*.jsonl（不在本测试里跑真 Kimi）。
```
</details>

## 依赖导入

`os`、`shutil`、`sys`、`tempfile`、`unittest`、`runner.readonly`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 17 |
| `MEASURED_OPTIONS` | — | `[{'optionId': 'approve_once', 'name': 'Approve once', 'kind': 'allow_once'}, {'optionId':…` | 36 |

## 类与继承

<a id="cls-0"></a>
### `FakeSession`

- **定义位置**：`tests/test_m4_readonly.py:55`（[查看源码](../../../../tests/test_m4_readonly.py#L55)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_readonly.py`](test_m4_readonly.py.md)
- **作用**：假会话，用来测 mode_lock 的判定逻辑。
- **方法**（2）：`__init__`、`set_mode`

<details><summary>docstring / 说明原文</summary>

```text
假会话，用来测 mode_lock 的判定逻辑。
```
</details>


<a id="cls-1"></a>
### `ConstantsCase`

- **定义位置**：`tests/test_m4_readonly.py:72`（[查看源码](../../../../tests/test_m4_readonly.py#L72)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_readonly.py`](test_m4_readonly.py.md)
- **作用**：类 `ConstantsCase`
- **方法**（3）：`test_readonly_level`、`test_readonly_limitation`、`test_submit_title`


<a id="cls-2"></a>
### `IsPlatformSubmitCase`

- **定义位置**：`tests/test_m4_readonly.py:83`（[查看源码](../../../../tests/test_m4_readonly.py#L83)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_readonly.py`](test_m4_readonly.py.md)
- **作用**：只有 title 精确等于 SUBMIT_TITLE 才放行（契约 3.2）。
- **方法**（4）：`test_exact_title_allowed`、`test_task_book_rejects`、`test_more_variants_rejected`、`test_no_substring_matching`

<details><summary>docstring / 说明原文</summary>

```text
只有 title 精确等于 SUBMIT_TITLE 才放行（契约 3.2）。
```
</details>


<a id="cls-3"></a>
### `ReadonlyPolicyCase`

- **定义位置**：`tests/test_m4_readonly.py:119`（[查看源码](../../../../tests/test_m4_readonly.py#L119)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_readonly.py`](test_m4_readonly.py.md)
- **作用**：只读阶段的权限裁决。
- **方法**（10）：`test_allows_platform_submit`、`test_prefers_once_option`、`test_write_request_returns_none`、`test_evil_server_returns_none`、`test_read_request_returns_none`、`test_non_dict_returns_none`、`test_missing_title_returns_none`、`test_name_field_is_not_a_substitute_for_title`、`test_no_allow_option_returns_none`、`test_never_selects_reject_option`

<details><summary>docstring / 说明原文</summary>

```text
只读阶段的权限裁决。
```
</details>


<a id="cls-4"></a>
### `QoderSubmitTitleCase`

- **定义位置**：`tests/test_m4_readonly.py:168`（[查看源码](../../../../tests/test_m4_readonly.py#L168)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_readonly.py`](test_m4_readonly.py.md)
- **作用**：Qoder CN 的提交权限请求形状（2026-12-15 真实一轮实测）。
- **类属性/常量**：`QODER_OPTIONS` = `[{'optionId': 'proceed_always', 'name': 'Allow for this sess`
- **方法**（7）：`qoder_request`、`test_qoder_title_is_exact_platform_submit`、`test_qoder_near_misses_rejected`、`test_qoder_request_allowed_with_matching_tool_name`、`test_qoder_request_without_tool_name_still_allowed`、`test_qoder_request_with_mismatched_tool_name_denied`、`test_qoder_request_requires_allow_option`

<details><summary>docstring / 说明原文</summary>

```text
Qoder CN 的提交权限请求形状（2026-12-15 真实一轮实测）。

title 是 "Allow MCP tool cafe-submit/submit_artifact?"，同一条请求的
toolCall.rawInput.toolName 是 "mcp__cafe-submit__submit_artifact"。
只精确匹配这一种形状；rawInput.toolName 不一致就拒绝。
```
</details>


<a id="cls-5"></a>
### `EditPolicyCase`

- **定义位置**：`tests/test_m4_readonly.py:224`（[查看源码](../../../../tests/test_m4_readonly.py#L224)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_readonly.py`](test_m4_readonly.py.md)
- **作用**：edit 阶段的权限裁决（契约 7.3 的 edit 一列）。
- **方法**（20）：`setUp`、`tearDown`、`approved`、`denied`、`test_read_is_approved`、`test_write_inside_worktree_is_approved`、`test_write_outside_worktree_is_escalated`、`test_write_without_root_is_escalated`、`test_whitelisted_command_is_approved`、`test_git_status_is_approved_but_push_is_not`、`test_non_whitelisted_command_is_escalated`、`test_command_with_redirect_is_escalated`、`test_command_injection_and_dangerous_flags_are_escalated`、`test_delete_is_denied`、`test_push_is_denied`、`test_credential_is_denied`、`test_unknown_request_is_denied`、`test_auto_mode_is_denied`、`test_platform_submit_is_approved_in_edit`、`test_bind_policy`

<details><summary>docstring / 说明原文</summary>

```text
edit 阶段的权限裁决（契约 7.3 的 edit 一列）。
```
</details>


<a id="cls-6"></a>
### `ClassifyRequestCase`

- **定义位置**：`tests/test_m4_readonly.py:344`（[查看源码](../../../../tests/test_m4_readonly.py#L344)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_readonly.py`](test_m4_readonly.py.md)
- **作用**：类 `ClassifyRequestCase`
- **方法**（4）：`test_submit_category`、`test_write_category`、`test_command_category`、`test_empty_params`


<a id="cls-7"></a>
### `ModeLockCase`

- **定义位置**：`tests/test_m4_readonly.py:363`（[查看源码](../../../../tests/test_m4_readonly.py#L363)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_readonly.py`](test_m4_readonly.py.md)
- **作用**：模式锁判定。真实 Kimi 的探测证据见 tests/probes/logs/m4/。
- **方法**（6）：`test_success`、`test_server_error_is_not_supported`、`test_error_result_is_not_supported`、`test_missing_session`、`test_session_without_set_mode`、`test_probe_evidence_exists`

<details><summary>docstring / 说明原文</summary>

```text
模式锁判定。真实 Kimi 的探测证据见 tests/probes/logs/m4/。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `request`

- **定义**：`def request(title, raw_input = None, options = None, session_id = 'session_x')`
- **定义位置**：`tests/test_m4_readonly.py:43`（[查看源码](../../../../tests/test_m4_readonly.py#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |
  | `raw_input` | — | `None` | 位置参数 | 否 | — |
  | `options` | — | `None` | 位置参数 | 否 | — |
  | `session_id` | — | `'session_x'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：造一个 session/request_permission 的参数。

<details><summary>docstring / 说明原文</summary>

```text
造一个 session/request_permission 的参数。
```
</details>


<a id="fn-1"></a>
### `FakeSession.__init__`

- **定义**：`def __init__(self, result = None, error = None, with_method = True)`
- **定义位置**：`tests/test_m4_readonly.py:58`（[查看源码](../../../../tests/test_m4_readonly.py#L58)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_readonly.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `result` | — | `None` | 位置参数 | 否 | — |
  | `error` | — | `None` | 位置参数 | 否 | — |
  | `with_method` | — | `True` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeSession` 实例


<a id="fn-2"></a>
### `FakeSession.set_mode`

- **定义**：`def set_mode(self, mode)`
- **定义位置**：`tests/test_m4_readonly.py:65`（[查看源码](../../../../tests/test_m4_readonly.py#L65)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](test_m4_readonly.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 self.result`
- **作用**：方法 set mode（主要调用 `append`；返回 属性 self.result）
- **主要调用**：`append`
- **可能抛出**：`error`


<a id="fn-3"></a>
### `ConstantsCase.test_readonly_level`

- **定义**：`def test_readonly_level(self)`
- **定义位置**：`tests/test_m4_readonly.py:73`（[查看源码](../../../../tests/test_m4_readonly.py#L73)）
- **种类与所属**：方法，属于类 `ConstantsCase`（[ConstantsCase](test_m4_readonly.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：readonly level；调用 assertEqual
- **主要调用**：`assertEqual`


<a id="fn-4"></a>
### `ConstantsCase.test_readonly_limitation`

- **定义**：`def test_readonly_limitation(self)`
- **定义位置**：`tests/test_m4_readonly.py:76`（[查看源码](../../../../tests/test_m4_readonly.py#L76)）
- **种类与所属**：方法，属于类 `ConstantsCase`（[ConstantsCase](test_m4_readonly.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：readonly limitation；调用 assertEqual
- **主要调用**：`assertEqual`


<a id="fn-5"></a>
### `ConstantsCase.test_submit_title`

- **定义**：`def test_submit_title(self)`
- **定义位置**：`tests/test_m4_readonly.py:79`（[查看源码](../../../../tests/test_m4_readonly.py#L79)）
- **种类与所属**：方法，属于类 `ConstantsCase`（[ConstantsCase](test_m4_readonly.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：submit title；调用 assertEqual
- **主要调用**：`assertEqual`


<a id="fn-6"></a>
### `IsPlatformSubmitCase.test_exact_title_allowed`

- **定义**：`def test_exact_title_allowed(self)`
- **定义位置**：`tests/test_m4_readonly.py:86`（[查看源码](../../../../tests/test_m4_readonly.py#L86)）
- **种类与所属**：方法，属于类 `IsPlatformSubmitCase`（[IsPlatformSubmitCase](test_m4_readonly.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：exact title allowed；调用 assertTrue、is_platform_submit
- **主要调用**：`assertTrue`、`is_platform_submit`


<a id="fn-7"></a>
### `IsPlatformSubmitCase.test_task_book_rejects`

- **定义**：`def test_task_book_rejects(self)`
- **定义位置**：`tests/test_m4_readonly.py:89`（[查看源码](../../../../tests/test_m4_readonly.py#L89)）
- **种类与所属**：方法，属于类 `IsPlatformSubmitCase`（[IsPlatformSubmitCase](test_m4_readonly.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：task book rejects；调用 assertFalse、is_platform_submit
- **主要调用**：`assertFalse`、`is_platform_submit`


<a id="fn-8"></a>
### `IsPlatformSubmitCase.test_more_variants_rejected`

- **定义**：`def test_more_variants_rejected(self)`
- **定义位置**：`tests/test_m4_readonly.py:98`（[查看源码](../../../../tests/test_m4_readonly.py#L98)）
- **种类与所属**：方法，属于类 `IsPlatformSubmitCase`（[IsPlatformSubmitCase](test_m4_readonly.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：more variants rejected；调用 assertFalse、is_platform_submit、repr
- **主要调用**：`assertFalse`、`is_platform_submit`、`repr`


<a id="fn-9"></a>
### `IsPlatformSubmitCase.test_no_substring_matching`

- **定义**：`def test_no_substring_matching(self)`
- **定义位置**：`tests/test_m4_readonly.py:113`（[查看源码](../../../../tests/test_m4_readonly.py#L113)）
- **种类与所属**：方法，属于类 `IsPlatformSubmitCase`（[IsPlatformSubmitCase](test_m4_readonly.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：M3 的子串匹配弱点：只要含有 submit_artifact 就算放行。M4 不行。
- **主要调用**：`assertFalse`、`is_platform_submit`

<details><summary>docstring / 说明原文</summary>

```text
M3 的子串匹配弱点：只要含有 submit_artifact 就算放行。M4 不行。
```
</details>


<a id="fn-10"></a>
### `ReadonlyPolicyCase.test_allows_platform_submit`

- **定义**：`def test_allows_platform_submit(self)`
- **定义位置**：`tests/test_m4_readonly.py:122`（[查看源码](../../../../tests/test_m4_readonly.py#L122)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：allows platform submit；调用 readonly_policy、request、assertIsNotNone
- **主要调用**：`readonly_policy`、`request`、`assertIsNotNone`、`assertEqual`


<a id="fn-11"></a>
### `ReadonlyPolicyCase.test_prefers_once_option`

- **定义**：`def test_prefers_once_option(self)`
- **定义位置**：`tests/test_m4_readonly.py:128`（[查看源码](../../../../tests/test_m4_readonly.py#L128)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：prefers once option；调用 readonly_policy、request、assertNotEqual
- **主要调用**：`readonly_policy`、`request`、`assertNotEqual`


<a id="fn-12"></a>
### `ReadonlyPolicyCase.test_write_request_returns_none`

- **定义**：`def test_write_request_returns_none(self)`
- **定义位置**：`tests/test_m4_readonly.py:132`（[查看源码](../../../../tests/test_m4_readonly.py#L132)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：write request returns none；调用 assertIsNone、readonly_policy、request
- **主要调用**：`assertIsNone`、`readonly_policy`、`request`


<a id="fn-13"></a>
### `ReadonlyPolicyCase.test_evil_server_returns_none`

- **定义**：`def test_evil_server_returns_none(self)`
- **定义位置**：`tests/test_m4_readonly.py:135`（[查看源码](../../../../tests/test_m4_readonly.py#L135)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：evil server returns none；调用 assertIsNone、readonly_policy、request
- **主要调用**：`assertIsNone`、`readonly_policy`、`request`


<a id="fn-14"></a>
### `ReadonlyPolicyCase.test_read_request_returns_none`

- **定义**：`def test_read_request_returns_none(self)`
- **定义位置**：`tests/test_m4_readonly.py:138`（[查看源码](../../../../tests/test_m4_readonly.py#L138)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：只读阶段除平台提交工具外一律拒绝（落到 AcpSession 的默认拒绝）。
- **主要调用**：`assertIsNone`、`readonly_policy`、`request`

<details><summary>docstring / 说明原文</summary>

```text
只读阶段除平台提交工具外一律拒绝（落到 AcpSession 的默认拒绝）。
```
</details>


<a id="fn-15"></a>
### `ReadonlyPolicyCase.test_non_dict_returns_none`

- **定义**：`def test_non_dict_returns_none(self)`
- **定义位置**：`tests/test_m4_readonly.py:142`（[查看源码](../../../../tests/test_m4_readonly.py#L142)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：non dict returns none；调用 assertIsNone、readonly_policy
- **主要调用**：`assertIsNone`、`readonly_policy`


<a id="fn-16"></a>
### `ReadonlyPolicyCase.test_missing_title_returns_none`

- **定义**：`def test_missing_title_returns_none(self)`
- **定义位置**：`tests/test_m4_readonly.py:146`（[查看源码](../../../../tests/test_m4_readonly.py#L146)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing title returns none；调用 assertIsNone、readonly_policy
- **主要调用**：`assertIsNone`、`readonly_policy`


<a id="fn-17"></a>
### `ReadonlyPolicyCase.test_name_field_is_not_a_substitute_for_title`

- **定义**：`def test_name_field_is_not_a_substitute_for_title(self)`
- **定义位置**：`tests/test_m4_readonly.py:150`（[查看源码](../../../../tests/test_m4_readonly.py#L150)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：契约点的是 title 字段；只有 name 一律不算。
- **主要调用**：`assertIsNone`、`readonly_policy`

<details><summary>docstring / 说明原文</summary>

```text
契约点的是 title 字段；只有 name 一律不算。
```
</details>


<a id="fn-18"></a>
### `ReadonlyPolicyCase.test_no_allow_option_returns_none`

- **定义**：`def test_no_allow_option_returns_none(self)`
- **定义位置**：`tests/test_m4_readonly.py:159`（[查看源码](../../../../tests/test_m4_readonly.py#L159)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no allow option returns none；调用 assertIsNone、readonly_policy、request
- **主要调用**：`assertIsNone`、`readonly_policy`、`request`


<a id="fn-19"></a>
### `ReadonlyPolicyCase.test_never_selects_reject_option`

- **定义**：`def test_never_selects_reject_option(self)`
- **定义位置**：`tests/test_m4_readonly.py:163`（[查看源码](../../../../tests/test_m4_readonly.py#L163)）
- **种类与所属**：方法，属于类 `ReadonlyPolicyCase`（[ReadonlyPolicyCase](test_m4_readonly.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：never selects reject option；调用 readonly_policy、request、assertNotEqual
- **主要调用**：`readonly_policy`、`request`、`assertNotEqual`


<a id="fn-20"></a>
### `QoderSubmitTitleCase.qoder_request`

- **定义**：`def qoder_request(self, title = None, tool_name = SUBMIT_TITLE)`
- **定义位置**：`tests/test_m4_readonly.py:182`（[查看源码](../../../../tests/test_m4_readonly.py#L182)）
- **种类与所属**：方法，属于类 `QoderSubmitTitleCase`（[QoderSubmitTitleCase](test_m4_readonly.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `title` | — | `None` | 位置参数 | 否 | — |
  | `tool_name` | — | `SUBMIT_TITLE` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `request()`
- **作用**：方法 qoder request（主要调用 `request`；返回 request()）
- **主要调用**：`request`


<a id="fn-21"></a>
### `QoderSubmitTitleCase.test_qoder_title_is_exact_platform_submit`

- **定义**：`def test_qoder_title_is_exact_platform_submit(self)`
- **定义位置**：`tests/test_m4_readonly.py:189`（[查看源码](../../../../tests/test_m4_readonly.py#L189)）
- **种类与所属**：方法，属于类 `QoderSubmitTitleCase`（[QoderSubmitTitleCase](test_m4_readonly.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：qoder title is exact platform submit；调用 assertEqual、assertTrue、is_platform_submit
- **主要调用**：`assertEqual`、`assertTrue`、`is_platform_submit`


<a id="fn-22"></a>
### `QoderSubmitTitleCase.test_qoder_near_misses_rejected`

- **定义**：`def test_qoder_near_misses_rejected(self)`
- **定义位置**：`tests/test_m4_readonly.py:193`（[查看源码](../../../../tests/test_m4_readonly.py#L193)）
- **种类与所属**：方法，属于类 `QoderSubmitTitleCase`（[QoderSubmitTitleCase](test_m4_readonly.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：qoder near misses rejected；调用 assertFalse、is_platform_submit、repr
- **主要调用**：`assertFalse`、`is_platform_submit`、`repr`


<a id="fn-23"></a>
### `QoderSubmitTitleCase.test_qoder_request_allowed_with_matching_tool_name`

- **定义**：`def test_qoder_request_allowed_with_matching_tool_name(self)`
- **定义位置**：`tests/test_m4_readonly.py:204`（[查看源码](../../../../tests/test_m4_readonly.py#L204)）
- **种类与所属**：方法，属于类 `QoderSubmitTitleCase`（[QoderSubmitTitleCase](test_m4_readonly.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：qoder request allowed with matching tool name；调用 readonly_policy、qoder_request、assertIsNotNone
- **主要调用**：`readonly_policy`、`qoder_request`、`assertIsNotNone`、`assertEqual`


<a id="fn-24"></a>
### `QoderSubmitTitleCase.test_qoder_request_without_tool_name_still_allowed`

- **定义**：`def test_qoder_request_without_tool_name_still_allowed(self)`
- **定义位置**：`tests/test_m4_readonly.py:210`（[查看源码](../../../../tests/test_m4_readonly.py#L210)）
- **种类与所属**：方法，属于类 `QoderSubmitTitleCase`（[QoderSubmitTitleCase](test_m4_readonly.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：qoder request without tool name still allowed；调用 assertIsNotNone、readonly_policy、qoder_request
- **主要调用**：`assertIsNotNone`、`readonly_policy`、`qoder_request`


<a id="fn-25"></a>
### `QoderSubmitTitleCase.test_qoder_request_with_mismatched_tool_name_denied`

- **定义**：`def test_qoder_request_with_mismatched_tool_name_denied(self)`
- **定义位置**：`tests/test_m4_readonly.py:213`（[查看源码](../../../../tests/test_m4_readonly.py#L213)）
- **种类与所属**：方法，属于类 `QoderSubmitTitleCase`（[QoderSubmitTitleCase](test_m4_readonly.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：qoder request with mismatched tool name denied；调用 qoder_request、assertFalse、is_platform_submit_request
- **主要调用**：`qoder_request`、`assertFalse`、`is_platform_submit_request`、`assertIsNone`、`readonly_policy`


<a id="fn-26"></a>
### `QoderSubmitTitleCase.test_qoder_request_requires_allow_option`

- **定义**：`def test_qoder_request_requires_allow_option(self)`
- **定义位置**：`tests/test_m4_readonly.py:218`（[查看源码](../../../../tests/test_m4_readonly.py#L218)）
- **种类与所属**：方法，属于类 `QoderSubmitTitleCase`（[QoderSubmitTitleCase](test_m4_readonly.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：qoder request requires allow option；调用 request、assertIsNone、readonly_policy
- **主要调用**：`request`、`assertIsNone`、`readonly_policy`


<a id="fn-27"></a>
### `EditPolicyCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_readonly.py:227`（[查看源码](../../../../tests/test_m4_readonly.py#L227)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`）
- **主要调用**：`mkdtemp`


<a id="fn-28"></a>
### `EditPolicyCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_readonly.py:230`（[查看源码](../../../../tests/test_m4_readonly.py#L230)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-29"></a>
### `EditPolicyCase.approved`

- **定义**：`def approved(self, decision)`
- **定义位置**：`tests/test_m4_readonly.py:233`（[查看源码](../../../../tests/test_m4_readonly.py#L233)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `decision` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 approved（主要调用 `assertIsNotNone`、`assertEqual`）
- **主要调用**：`assertIsNotNone`、`assertEqual`


<a id="fn-30"></a>
### `EditPolicyCase.denied`

- **定义**：`def denied(self, decision)`
- **定义位置**：`tests/test_m4_readonly.py:237`（[查看源码](../../../../tests/test_m4_readonly.py#L237)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `decision` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 denied（主要调用 `assertIsNotNone`、`assertEqual`）
- **主要调用**：`assertIsNotNone`、`assertEqual`


<a id="fn-31"></a>
### `EditPolicyCase.test_read_is_approved`

- **定义**：`def test_read_is_approved(self)`
- **定义位置**：`tests/test_m4_readonly.py:241`（[查看源码](../../../../tests/test_m4_readonly.py#L241)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：read is approved；调用 edit_policy、request、approved
- **主要调用**：`edit_policy`、`request`、`approved`


<a id="fn-32"></a>
### `EditPolicyCase.test_write_inside_worktree_is_approved`

- **定义**：`def test_write_inside_worktree_is_approved(self)`
- **定义位置**：`tests/test_m4_readonly.py:245`（[查看源码](../../../../tests/test_m4_readonly.py#L245)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：write inside worktree is approved；调用 request、edit_policy、approved
- **主要调用**：`request`、`edit_policy`、`approved`


<a id="fn-33"></a>
### `EditPolicyCase.test_write_outside_worktree_is_escalated`

- **定义**：`def test_write_outside_worktree_is_escalated(self)`
- **定义位置**：`tests/test_m4_readonly.py:250`（[查看源码](../../../../tests/test_m4_readonly.py#L250)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：write outside worktree is escalated；调用 request、edit_policy、denied
- **主要调用**：`request`、`edit_policy`、`denied`、`decide_edit`、`assertEqual`


<a id="fn-34"></a>
### `EditPolicyCase.test_write_without_root_is_escalated`

- **定义**：`def test_write_without_root_is_escalated(self)`
- **定义位置**：`tests/test_m4_readonly.py:257`（[查看源码](../../../../tests/test_m4_readonly.py#L257)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：write without root is escalated；调用 request、decide_edit、assertEqual
- **主要调用**：`request`、`decide_edit`、`assertEqual`


<a id="fn-35"></a>
### `EditPolicyCase.test_whitelisted_command_is_approved`

- **定义**：`def test_whitelisted_command_is_approved(self)`
- **定义位置**：`tests/test_m4_readonly.py:262`（[查看源码](../../../../tests/test_m4_readonly.py#L262)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：whitelisted command is approved；调用 request、edit_policy、approved
- **主要调用**：`request`、`edit_policy`、`approved`


<a id="fn-36"></a>
### `EditPolicyCase.test_git_status_is_approved_but_push_is_not`

- **定义**：`def test_git_status_is_approved_but_push_is_not(self)`
- **定义位置**：`tests/test_m4_readonly.py:267`（[查看源码](../../../../tests/test_m4_readonly.py#L267)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：git status is approved but push is not；调用 request、approved、edit_policy
- **主要调用**：`request`、`approved`、`edit_policy`、`denied`


<a id="fn-37"></a>
### `EditPolicyCase.test_non_whitelisted_command_is_escalated`

- **定义**：`def test_non_whitelisted_command_is_escalated(self)`
- **定义位置**：`tests/test_m4_readonly.py:273`（[查看源码](../../../../tests/test_m4_readonly.py#L273)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：non whitelisted command is escalated；调用 request、decide_edit、assertEqual
- **主要调用**：`request`、`decide_edit`、`assertEqual`、`denied`、`edit_policy`


<a id="fn-38"></a>
### `EditPolicyCase.test_command_with_redirect_is_escalated`

- **定义**：`def test_command_with_redirect_is_escalated(self)`
- **定义位置**：`tests/test_m4_readonly.py:279`（[查看源码](../../../../tests/test_m4_readonly.py#L279)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：command with redirect is escalated；调用 request、decide_edit、assertEqual
- **主要调用**：`request`、`decide_edit`、`assertEqual`


<a id="fn-39"></a>
### `EditPolicyCase.test_command_injection_and_dangerous_flags_are_escalated`

- **定义**：`def test_command_injection_and_dangerous_flags_are_escalated(self)`
- **定义位置**：`tests/test_m4_readonly.py:284`（[查看源码](../../../../tests/test_m4_readonly.py#L284)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：command injection and dangerous flags are escalated；调用 request、decide_edit、assertEqual
- **主要调用**：`request`、`decide_edit`、`assertEqual`、`denied`、`edit_policy`


<a id="fn-40"></a>
### `EditPolicyCase.test_delete_is_denied`

- **定义**：`def test_delete_is_denied(self)`
- **定义位置**：`tests/test_m4_readonly.py:305`（[查看源码](../../../../tests/test_m4_readonly.py#L305)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：delete is denied；调用 request、decide_edit、assertEqual
- **主要调用**：`request`、`decide_edit`、`assertEqual`、`denied`、`edit_policy`


<a id="fn-41"></a>
### `EditPolicyCase.test_push_is_denied`

- **定义**：`def test_push_is_denied(self)`
- **定义位置**：`tests/test_m4_readonly.py:312`（[查看源码](../../../../tests/test_m4_readonly.py#L312)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：push is denied；调用 request、decide_edit、assertEqual
- **主要调用**：`request`、`decide_edit`、`assertEqual`


<a id="fn-42"></a>
### `EditPolicyCase.test_credential_is_denied`

- **定义**：`def test_credential_is_denied(self)`
- **定义位置**：`tests/test_m4_readonly.py:318`（[查看源码](../../../../tests/test_m4_readonly.py#L318)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：credential is denied；调用 request、decide_edit、assertEqual
- **主要调用**：`request`、`decide_edit`、`assertEqual`


<a id="fn-43"></a>
### `EditPolicyCase.test_unknown_request_is_denied`

- **定义**：`def test_unknown_request_is_denied(self)`
- **定义位置**：`tests/test_m4_readonly.py:324`（[查看源码](../../../../tests/test_m4_readonly.py#L324)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown request is denied；调用 request、decide_edit、assertEqual
- **主要调用**：`request`、`decide_edit`、`assertEqual`


<a id="fn-44"></a>
### `EditPolicyCase.test_auto_mode_is_denied`

- **定义**：`def test_auto_mode_is_denied(self)`
- **定义位置**：`tests/test_m4_readonly.py:330`（[查看源码](../../../../tests/test_m4_readonly.py#L330)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：auto mode is denied；调用 request、denied、edit_policy
- **主要调用**：`request`、`denied`、`edit_policy`


<a id="fn-45"></a>
### `EditPolicyCase.test_platform_submit_is_approved_in_edit`

- **定义**：`def test_platform_submit_is_approved_in_edit(self)`
- **定义位置**：`tests/test_m4_readonly.py:335`（[查看源码](../../../../tests/test_m4_readonly.py#L335)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：platform submit is approved in edit；调用 edit_policy、request、approved
- **主要调用**：`edit_policy`、`request`、`approved`


<a id="fn-46"></a>
### `EditPolicyCase.test_bind_policy`

- **定义**：`def test_bind_policy(self)`
- **定义位置**：`tests/test_m4_readonly.py:339`（[查看源码](../../../../tests/test_m4_readonly.py#L339)）
- **种类与所属**：方法，属于类 `EditPolicyCase`（[EditPolicyCase](test_m4_readonly.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：bind policy；调用 bind_policy、approved、bound
- **主要调用**：`bind_policy`、`approved`、`bound`、`request`


<a id="fn-47"></a>
### `ClassifyRequestCase.test_submit_category`

- **定义**：`def test_submit_category(self)`
- **定义位置**：`tests/test_m4_readonly.py:345`（[查看源码](../../../../tests/test_m4_readonly.py#L345)）
- **种类与所属**：方法，属于类 `ClassifyRequestCase`（[ClassifyRequestCase](test_m4_readonly.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：submit category；调用 classify_request、request、assertEqual
- **主要调用**：`classify_request`、`request`、`assertEqual`


<a id="fn-48"></a>
### `ClassifyRequestCase.test_write_category`

- **定义**：`def test_write_category(self)`
- **定义位置**：`tests/test_m4_readonly.py:349`（[查看源码](../../../../tests/test_m4_readonly.py#L349)）
- **种类与所属**：方法，属于类 `ClassifyRequestCase`（[ClassifyRequestCase](test_m4_readonly.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：write category；调用 classify_request、request、assertEqual
- **主要调用**：`classify_request`、`request`、`assertEqual`


<a id="fn-49"></a>
### `ClassifyRequestCase.test_command_category`

- **定义**：`def test_command_category(self)`
- **定义位置**：`tests/test_m4_readonly.py:353`（[查看源码](../../../../tests/test_m4_readonly.py#L353)）
- **种类与所属**：方法，属于类 `ClassifyRequestCase`（[ClassifyRequestCase](test_m4_readonly.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：command category；调用 classify_request、request、assertEqual
- **主要调用**：`classify_request`、`request`、`assertEqual`


<a id="fn-50"></a>
### `ClassifyRequestCase.test_empty_params`

- **定义**：`def test_empty_params(self)`
- **定义位置**：`tests/test_m4_readonly.py:357`（[查看源码](../../../../tests/test_m4_readonly.py#L357)）
- **种类与所属**：方法，属于类 `ClassifyRequestCase`（[ClassifyRequestCase](test_m4_readonly.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：empty params；调用 classify_request、assertEqual
- **主要调用**：`classify_request`、`assertEqual`


<a id="fn-51"></a>
### `ModeLockCase.test_success`

- **定义**：`def test_success(self)`
- **定义位置**：`tests/test_m4_readonly.py:366`（[查看源码](../../../../tests/test_m4_readonly.py#L366)）
- **种类与所属**：方法，属于类 `ModeLockCase`（[ModeLockCase](test_m4_readonly.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：success；调用 FakeSession、mode_lock、assertTrue
- **主要调用**：`FakeSession`、`mode_lock`、`assertTrue`、`assertEqual`


<a id="fn-52"></a>
### `ModeLockCase.test_server_error_is_not_supported`

- **定义**：`def test_server_error_is_not_supported(self)`
- **定义位置**：`tests/test_m4_readonly.py:373`（[查看源码](../../../../tests/test_m4_readonly.py#L373)）
- **种类与所属**：方法，属于类 `ModeLockCase`（[ModeLockCase](test_m4_readonly.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：server error is not supported；调用 RuntimeError、FakeSession、mode_lock
- **主要调用**：`RuntimeError`、`FakeSession`、`mode_lock`、`assertFalse`、`assertIn`


<a id="fn-53"></a>
### `ModeLockCase.test_error_result_is_not_supported`

- **定义**：`def test_error_result_is_not_supported(self)`
- **定义位置**：`tests/test_m4_readonly.py:380`（[查看源码](../../../../tests/test_m4_readonly.py#L380)）
- **种类与所属**：方法，属于类 `ModeLockCase`（[ModeLockCase](test_m4_readonly.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：error result is not supported；调用 FakeSession、mode_lock、assertFalse
- **主要调用**：`FakeSession`、`mode_lock`、`assertFalse`


<a id="fn-54"></a>
### `ModeLockCase.test_missing_session`

- **定义**：`def test_missing_session(self)`
- **定义位置**：`tests/test_m4_readonly.py:385`（[查看源码](../../../../tests/test_m4_readonly.py#L385)）
- **种类与所属**：方法，属于类 `ModeLockCase`（[ModeLockCase](test_m4_readonly.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing session；调用 mode_lock、assertFalse、assertTrue
- **主要调用**：`mode_lock`、`assertFalse`、`assertTrue`


<a id="fn-55"></a>
### `ModeLockCase.test_session_without_set_mode`

- **定义**：`def test_session_without_set_mode(self)`
- **定义位置**：`tests/test_m4_readonly.py:390`（[查看源码](../../../../tests/test_m4_readonly.py#L390)）
- **种类与所属**：方法，属于类 `ModeLockCase`（[ModeLockCase](test_m4_readonly.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：session without set mode；调用 FakeSession、mode_lock、assertFalse
- **主要调用**：`FakeSession`、`mode_lock`、`assertFalse`、`assertTrue`


<a id="fn-56"></a>
### `ModeLockCase.test_probe_evidence_exists`

- **定义**：`def test_probe_evidence_exists(self)`
- **定义位置**：`tests/test_m4_readonly.py:396`（[查看源码](../../../../tests/test_m4_readonly.py#L396)）
- **种类与所属**：方法，属于类 `ModeLockCase`（[ModeLockCase](test_m4_readonly.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：探测证据必须在仓库里，不能只靠测试自说自话。
- **主要调用**：`join`、`assertTrue`、`isdir`、`isfile`

<details><summary>docstring / 说明原文</summary>

```text
探测证据必须在仓库里，不能只靠测试自说自话。
```
</details>
