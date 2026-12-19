# `tests/test_acp.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_acp.py) · 行数 711 · 类 6 · 函数/方法 29

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_acp.py`
- **语言/类型**：python
- **行数**：711
- **模块用途**：T4 ACP 驱动验收测试（契约第 9.1 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
T4 ACP 驱动验收测试（契约第 9.1 节）。

运行：python3 tests/test_acp.py

不需要网络，也不需要 Kimi：假 ACP harness 是本文件里的一段脚本，
运行时写到临时目录里用 sys.executable 启动，产物全落临时目录。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sys`、`tempfile`、`time`、`unittest`、`core.events`、`host.acp`、`host.dialects.kimi`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 19 |
| `CONTRACT_EVENT_TYPES` | — | `frozenset(['project.detected', 'project.initialized', 'project.baseline_committed', 'proj…` | 27 |
| `EXTRA_EVENT_TYPES` | — | `frozenset(['acp.session.update'])` | 59 |
| `ALLOWED_EVENT_TYPES` | — | `CONTRACT_EVENT_TYPES \| EXTRA_EVENT_TYPES` | 62 |
| `FAKE_SECRET` | — | `'sk-FAKEKEY0123456789ABCDEF'` | 65 |
| `FAKE_HARNESS` | — | `'\\nimport json, os, subprocess, sys\\n\\nREPORT = os.environ.get("FAKE_REPORT", "")\\nMODE =…` | 73 |

## 类与继承

<a id="cls-0"></a>
### `AcpTestBase`

- **定义位置**：`tests/test_acp.py:229`（[查看源码](../../../../tests/test_acp.py#L229)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_acp.py`](test_acp.py.md)
- **作用**：每个用例一套临时目录与事件库。
- **类属性/常量**：`mode` = `'normal'`、`result_usage` = `True`
- **方法**（8）：`setUp`、`tearDown`、`make_session`、`report`、`events`、`event_types`、`reverse_response`、`wait_gone`

<details><summary>docstring / 说明原文</summary>

```text
每个用例一套临时目录与事件库。
```
</details>


<a id="cls-1"></a>
### `PromptRoundTripCase`

- **定义位置**：`tests/test_acp.py:323`（[查看源码](../../../../tests/test_acp.py#L323)）
- **继承自**：`AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）
- **所属文件**：[`tests/test_acp.py`](test_acp.py.md)
- **作用**：initialize / session/new / session/prompt 一轮，取回拼接后的文本。
- **方法**（5）：`test_full_round_trip`、`test_close_is_idempotent_and_kills_process_group`、`test_unmapped_update_kind_is_kept`、`test_usage_falls_back_to_update_when_result_has_none`、`test_frames_log_is_written_and_redacted`

<details><summary>docstring / 说明原文</summary>

```text
initialize / session/new / session/prompt 一轮，取回拼接后的文本。
```
</details>


<a id="cls-2"></a>
### `PermissionCase`

- **定义位置**：`tests/test_acp.py:434`（[查看源码](../../../../tests/test_acp.py#L434)）
- **继承自**：`AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）
- **所属文件**：[`tests/test_acp.py`](test_acp.py.md)
- **作用**：默认 deny_all：回 outcome.cancelled，并落两条权限事件。
- **方法**（2）：`test_permission_denied_by_default`、`test_permission_policy_can_be_replaced`

<details><summary>docstring / 说明原文</summary>

```text
默认 deny_all：回 outcome.cancelled，并落两条权限事件。
```
</details>


<a id="cls-3"></a>
### `FsCase`

- **定义位置**：`tests/test_acp.py:480`（[查看源码](../../../../tests/test_acp.py#L480)）
- **继承自**：`AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）
- **所属文件**：[`tests/test_acp.py`](test_acp.py.md)
- **作用**：fs/read_text_file 与 fs/write_text_file。
- **方法**（4）：`test_read_inside_cwd_allowed`、`test_read_outside_cwd_rejected`、`test_write_always_rejected`、`test_unhandled_reverse_request_gets_32601`

<details><summary>docstring / 说明原文</summary>

```text
fs/read_text_file 与 fs/write_text_file。
```
</details>


<a id="cls-4"></a>
### `EventContractCase`

- **定义位置**：`tests/test_acp.py:545`（[查看源码](../../../../tests/test_acp.py#L545)）
- **继承自**：`AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）
- **所属文件**：[`tests/test_acp.py`](test_acp.py.md)
- **作用**：事件类型、顺序、seq 与 event_refs。
- **方法**（4）：`test_event_types_and_order`、`test_seq_strictly_increases`、`test_event_refs_are_this_turn_seqs`、`test_event_payload_and_actor_shape`

<details><summary>docstring / 说明原文</summary>

```text
事件类型、顺序、seq 与 event_refs。
```
</details>


<a id="cls-5"></a>
### `DialectCase`

- **定义位置**：`tests/test_acp.py:627`（[查看源码](../../../../tests/test_acp.py#L627)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_acp.py`](test_acp.py.md)
- **作用**：Kimi dialect 的形状（照 probe）。
- **方法**（6）：`setUp`、`test_initialize_params`、`test_session_new_params`、`test_prompt_params`、`test_parse_update`、`test_permission_options`

<details><summary>docstring / 说明原文</summary>

```text
Kimi dialect 的形状（照 probe）。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `AcpTestBase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_acp.py:236`（[查看源码](../../../../tests/test_acp.py#L236)）
- **种类与所属**：方法，属于类 `AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`makedirs`、`open`）
- **主要调用**：`mkdtemp`、`join`、`makedirs`、`open`、`write`、`chr`、`EventStore`


<a id="fn-1"></a>
### `AcpTestBase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_acp.py:254`（[查看源码](../../../../tests/test_acp.py#L254)）
- **种类与所属**：方法，属于类 `AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-2"></a>
### `AcpTestBase.make_session`

- **定义**：`def make_session(self, **kwargs)`
- **定义位置**：`tests/test_acp.py:268`（[查看源码](../../../../tests/test_acp.py#L268)）
- **种类与所属**：方法，属于类 `AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `属性 self.session`
- **作用**：构造 session（主要调用 `dict`、`join`、`AcpSession`、`KimiDialect`；返回 属性 self.session）
- **主要调用**：`dict`、`join`、`AcpSession`、`KimiDialect`


<a id="fn-3"></a>
### `AcpTestBase.report`

- **定义**：`def report(self)`
- **定义位置**：`tests/test_acp.py:289`（[查看源码](../../../../tests/test_acp.py#L289)）
- **种类与所属**：方法，属于类 `AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：方法 report（主要调用 `exists`、`open`、`strip`、`append`；返回 变量 out）
- **主要调用**：`exists`、`open`、`strip`、`append`、`loads`


<a id="fn-4"></a>
### `AcpTestBase.events`

- **定义**：`def events(self)`
- **定义位置**：`tests/test_acp.py:300`（[查看源码](../../../../tests/test_acp.py#L300)）
- **种类与所属**：方法，属于类 `AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `read_run()`
- **作用**：方法 events（主要调用 `read_run`；返回 read_run()）
- **主要调用**：`read_run`


<a id="fn-5"></a>
### `AcpTestBase.event_types`

- **定义**：`def event_types(self)`
- **定义位置**：`tests/test_acp.py:303`（[查看源码](../../../../tests/test_acp.py#L303)）
- **种类与所属**：方法，属于类 `AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 event types（主要调用 `events`；返回 list/生成器）
- **主要调用**：`events`


<a id="fn-6"></a>
### `AcpTestBase.reverse_response`

- **定义**：`def reverse_response(self, method)`
- **定义位置**：`tests/test_acp.py:306`（[查看源码](../../../../tests/test_acp.py#L306)）
- **种类与所属**：方法，属于类 `AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式 | None`
- **作用**：方法 reverse response（主要调用 `report`、`get`；返回 表达式/None）
- **主要调用**：`report`、`get`


<a id="fn-7"></a>
### `AcpTestBase.wait_gone`

- **定义**：`def wait_gone(self, pid, timeout = 8.0)`
- **定义位置**：`tests/test_acp.py:312`（[查看源码](../../../../tests/test_acp.py#L312)）
- **种类与所属**：方法，属于类 `AcpTestBase`（[AcpTestBase](test_acp.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `pid` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `8.0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：方法 wait gone（主要调用 `time`、`kill`、`sleep`；返回 bool）
- **主要调用**：`time`、`kill`、`sleep`


<a id="fn-8"></a>
### `PromptRoundTripCase.test_full_round_trip`

- **定义**：`def test_full_round_trip(self)`
- **定义位置**：`tests/test_acp.py:326`（[查看源码](../../../../tests/test_acp.py#L326)）
- **种类与所属**：方法，属于类 `PromptRoundTripCase`（[PromptRoundTripCase](test_acp.py.md#cls-1)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：full round trip；调用 make_session、start、events
- **主要调用**：`make_session`、`start`、`events`、`assertEqual`、`assertIn`、`prompt`、`assertIsInstance`、`assertIsNone`、`event_types`、`assertLess`、`index`、`join`


<a id="fn-9"></a>
### `PromptRoundTripCase.test_close_is_idempotent_and_kills_process_group`

- **定义**：`def test_close_is_idempotent_and_kills_process_group(self)`
- **定义位置**：`tests/test_acp.py:365`（[查看源码](../../../../tests/test_acp.py#L365)）
- **种类与所属**：方法，属于类 `PromptRoundTripCase`（[PromptRoundTripCase](test_acp.py.md#cls-1)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：close is idempotent and kills process group；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`report`、`get`、`assertEqual`、`len`、`close`、`assertTrue`、`wait_gone`、`event_types`、`events`


<a id="fn-10"></a>
### `PromptRoundTripCase.test_unmapped_update_kind_is_kept`

- **定义**：`def test_unmapped_update_kind_is_kept(self)`
- **定义位置**：`tests/test_acp.py:391`（[查看源码](../../../../tests/test_acp.py#L391)）
- **种类与所属**：方法，属于类 `PromptRoundTripCase`（[PromptRoundTripCase](test_acp.py.md#cls-1)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unmapped update kind is kept；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`event_types`、`assertIn`、`events`、`assertTrue`、`assertEqual`


<a id="fn-11"></a>
### `PromptRoundTripCase.test_usage_falls_back_to_update_when_result_has_none`

- **定义**：`def test_usage_falls_back_to_update_when_result_has_none(self)`
- **定义位置**：`tests/test_acp.py:404`（[查看源码](../../../../tests/test_acp.py#L404)）
- **种类与所属**：方法，属于类 `PromptRoundTripCase`（[PromptRoundTripCase](test_acp.py.md#cls-1)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：usage falls back to update when result has none；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`assertEqual`


<a id="fn-12"></a>
### `PromptRoundTripCase.test_frames_log_is_written_and_redacted`

- **定义**：`def test_frames_log_is_written_and_redacted(self)`
- **定义位置**：`tests/test_acp.py:412`（[查看源码](../../../../tests/test_acp.py#L412)）
- **种类与所属**：方法，属于类 `PromptRoundTripCase`（[PromptRoundTripCase](test_acp.py.md#cls-1)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：frames log is written and redacted；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`close`、`frames_path`、`assertTrue`、`exists`、`read_text`、`assertNotIn`、`assertIn`、`loads`、`splitlines`


<a id="fn-13"></a>
### `PermissionCase.test_permission_denied_by_default`

- **定义**：`def test_permission_denied_by_default(self)`
- **定义位置**：`tests/test_acp.py:437`（[查看源码](../../../../tests/test_acp.py#L437)）
- **种类与所属**：方法，属于类 `PermissionCase`（[PermissionCase](test_acp.py.md#cls-2)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：permission denied by default；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`assertEqual`、`reverse_response`、`assertIsNotNone`、`event_types`、`assertIn`、`assertLess`、`index`、`events`


<a id="fn-14"></a>
### `PermissionCase.test_permission_policy_can_be_replaced`

- **定义**：`def test_permission_policy_can_be_replaced(self)`
- **定义位置**：`tests/test_acp.py:462`（[查看源码](../../../../tests/test_acp.py#L462)）
- **种类与所属**：方法，属于类 `PermissionCase`（[PermissionCase](test_acp.py.md#cls-2)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：permission policy can be replaced；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`reverse_response`、`assertEqual`、`events`


<a id="fn-15"></a>
### `FsCase.test_read_inside_cwd_allowed`

- **定义**：`def test_read_inside_cwd_allowed(self)`
- **定义位置**：`tests/test_acp.py:483`（[查看源码](../../../../tests/test_acp.py#L483)）
- **种类与所属**：方法，属于类 `FsCase`（[FsCase](test_acp.py.md#cls-3)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：read inside cwd allowed；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`reverse_response`、`report`、`get`、`assertTrue`、`assertEqual`、`chr`


<a id="fn-16"></a>
### `FsCase.test_read_outside_cwd_rejected`

- **定义**：`def test_read_outside_cwd_rejected(self)`
- **定义位置**：`tests/test_acp.py:498`（[查看源码](../../../../tests/test_acp.py#L498)）
- **种类与所属**：方法，属于类 `FsCase`（[FsCase](test_acp.py.md#cls-3)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：read outside cwd rejected；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`report`、`get`、`assertIsNotNone`、`assertIn`、`assertEqual`


<a id="fn-17"></a>
### `FsCase.test_write_always_rejected`

- **定义**：`def test_write_always_rejected(self)`
- **定义位置**：`tests/test_acp.py:512`（[查看源码](../../../../tests/test_acp.py#L512)）
- **种类与所属**：方法，属于类 `FsCase`（[FsCase](test_acp.py.md#cls-3)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：write always rejected；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`report`、`get`、`assertIsNotNone`、`assertIn`、`assertEqual`、`open`、`join`、`read`、`chr`


<a id="fn-18"></a>
### `FsCase.test_unhandled_reverse_request_gets_32601`

- **定义**：`def test_unhandled_reverse_request_gets_32601(self)`
- **定义位置**：`tests/test_acp.py:529`（[查看源码](../../../../tests/test_acp.py#L529)）
- **种类与所属**：方法，属于类 `FsCase`（[FsCase](test_acp.py.md#cls-3)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unhandled reverse request gets 32601；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`report`、`get`、`assertIsNotNone`、`assertIn`、`assertEqual`


<a id="fn-19"></a>
### `EventContractCase.test_event_types_and_order`

- **定义**：`def test_event_types_and_order(self)`
- **定义位置**：`tests/test_acp.py:548`（[查看源码](../../../../tests/test_acp.py#L548)）
- **种类与所属**：方法，属于类 `EventContractCase`（[EventContractCase](test_acp.py.md#cls-4)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：event types and order；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`close`、`event_types`、`assertEqual`、`len`、`index`、`events`、`assertIn`


<a id="fn-20"></a>
### `EventContractCase.test_seq_strictly_increases`

- **定义**：`def test_seq_strictly_increases(self)`
- **定义位置**：`tests/test_acp.py:587`（[查看源码](../../../../tests/test_acp.py#L587)）
- **种类与所属**：方法，属于类 `EventContractCase`（[EventContractCase](test_acp.py.md#cls-4)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：seq strictly increases；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`close`、`events`、`assertTrue`、`zip`、`assertLess`


<a id="fn-21"></a>
### `EventContractCase.test_event_refs_are_this_turn_seqs`

- **定义**：`def test_event_refs_are_this_turn_seqs(self)`
- **定义位置**：`tests/test_acp.py:598`（[查看源码](../../../../tests/test_acp.py#L598)）
- **种类与所属**：方法，属于类 `EventContractCase`（[EventContractCase](test_acp.py.md#cls-4)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：event refs are this turn seqs；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`events`、`enumerate`、`assertEqual`、`assertTrue`、`all`、`isinstance`


<a id="fn-22"></a>
### `EventContractCase.test_event_payload_and_actor_shape`

- **定义**：`def test_event_payload_and_actor_shape(self)`
- **定义位置**：`tests/test_acp.py:612`（[查看源码](../../../../tests/test_acp.py#L612)）
- **种类与所属**：方法，属于类 `EventContractCase`（[EventContractCase](test_acp.py.md#cls-4)）；类基类：`AcpTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：event payload and actor shape；调用 make_session、start、prompt
- **主要调用**：`make_session`、`start`、`prompt`、`events`、`assertEqual`


<a id="fn-23"></a>
### `DialectCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_acp.py:630`（[查看源码](../../../../tests/test_acp.py#L630)）
- **种类与所属**：方法，属于类 `DialectCase`（[DialectCase](test_acp.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `KimiDialect`）
- **主要调用**：`KimiDialect`


<a id="fn-24"></a>
### `DialectCase.test_initialize_params`

- **定义**：`def test_initialize_params(self)`
- **定义位置**：`tests/test_acp.py:633`（[查看源码](../../../../tests/test_acp.py#L633)）
- **种类与所属**：方法，属于类 `DialectCase`（[DialectCase](test_acp.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：initialize params；调用 initialize_params、assertEqual、assertTrue
- **主要调用**：`initialize_params`、`assertEqual`、`assertTrue`、`assertFalse`、`assertIn`


<a id="fn-25"></a>
### `DialectCase.test_session_new_params`

- **定义**：`def test_session_new_params(self)`
- **定义位置**：`tests/test_acp.py:642`（[查看源码](../../../../tests/test_acp.py#L642)）
- **种类与所属**：方法，属于类 `DialectCase`（[DialectCase](test_acp.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：session new params；调用 session_new_params、assertEqual
- **主要调用**：`session_new_params`、`assertEqual`


<a id="fn-26"></a>
### `DialectCase.test_prompt_params`

- **定义**：`def test_prompt_params(self)`
- **定义位置**：`tests/test_acp.py:656`（[查看源码](../../../../tests/test_acp.py#L656)）
- **种类与所属**：方法，属于类 `DialectCase`（[DialectCase](test_acp.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：prompt params；调用 prompt_params、assertEqual
- **主要调用**：`prompt_params`、`assertEqual`


<a id="fn-27"></a>
### `DialectCase.test_parse_update`

- **定义**：`def test_parse_update(self)`
- **定义位置**：`tests/test_acp.py:661`（[查看源码](../../../../tests/test_acp.py#L661)）
- **种类与所属**：方法，属于类 `DialectCase`（[DialectCase](test_acp.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：parse update；调用 parse_update、assertEqual、len
- **主要调用**：`parse_update`、`assertEqual`、`len`、`assertIn`


<a id="fn-28"></a>
### `DialectCase.test_permission_options`

- **定义**：`def test_permission_options(self)`
- **定义位置**：`tests/test_acp.py:702`（[查看源码](../../../../tests/test_acp.py#L702)）
- **种类与所属**：方法，属于类 `DialectCase`（[DialectCase](test_acp.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：permission options；调用 permission_options、assertEqual、len
- **主要调用**：`permission_options`、`assertEqual`、`len`、`allow_option`
