# `tests/test_submit_server.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_submit_server.py) · 行数 378 · 类 6 · 函数/方法 29

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_submit_server.py`
- **语言/类型**：python
- **行数**：378
- **模块用途**：MCP 提交服务器验收测试（契约第 8.4 节 + M1 行为回归）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
MCP 提交服务器验收测试（契约第 8.4 节 + M1 行为回归）。

运行：python3 tests/test_submit_server.py

覆盖：
- M1 回归：旧式 initialize 握手、tools/list、tools/call submit_review 的成功与校验失败两条路径；
- 新式 server/discover、tools/list 必须带 ttlMs 与 cacheScope；
- 不给 spec 时只暴露 submit_review；
- 给了 spec 只暴露 spec 里的工具，参数不合规回 JSON-RPC error 且不写任何文件，
  合规按 writes 落盘（json 规范化，file 与 text 原样）。

所有落盘都在临时目录里，不往工作区里写运行产物。
```
</details>

## 依赖导入

`contextlib`、`importlib.util`、`io`、`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`unittest`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 28 |
| `SERVER` | — | `os.path.join(ROOT, 'platform', 'mcp', 'submit_server.py')` | 30 |
| `MODERN` | — | `'2026-07-28'` | 31 |
| `STAGE_SPEC` | — | `{'server_name': 'cafe-submit', 'tools': [{'name': 'submit_artifact', 'description': '把本阶段…` | 243 |

## 类与继承

<a id="cls-0"></a>
### `ServerProc`

- **定义位置**：`tests/test_submit_server.py:46`（[查看源码](../../../../tests/test_submit_server.py#L46)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_submit_server.py`](test_submit_server.py.md)
- **作用**：把 submit_server 当子进程拉起来，用 JSON-RPC 行协议对话。
- **方法**（4）：`__init__`、`send`、`request`、`close`

<details><summary>docstring / 说明原文</summary>

```text
把 submit_server 当子进程拉起来，用 JSON-RPC 行协议对话。
```
</details>


<a id="cls-1"></a>
### `SubmitServerCase`

- **定义位置**：`tests/test_submit_server.py:116`（[查看源码](../../../../tests/test_submit_server.py#L116)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_submit_server.py`](test_submit_server.py.md)
- **作用**：类 `SubmitServerCase`
- **方法**（4）：`setUp`、`tearDown`、`start`、`start_with_spec`


<a id="cls-2"></a>
### `LegacyHandshakeCase`

- **定义位置**：`tests/test_submit_server.py:141`（[查看源码](../../../../tests/test_submit_server.py#L141)）
- **继承自**：`SubmitServerCase`（[SubmitServerCase](test_submit_server.py.md#cls-1)）
- **所属文件**：[`tests/test_submit_server.py`](test_submit_server.py.md)
- **作用**：M1 回归：旧式 initialize 握手与 tools/list。
- **方法**（4）：`test_initialize_echoes_version_and_server_info`、`test_initialize_default_version_when_missing`、`test_tools_list_exposes_only_submit_review`、`test_tools_list_without_spec_has_no_ttl_fields`

<details><summary>docstring / 说明原文</summary>

```text
M1 回归：旧式 initialize 握手与 tools/list。
```
</details>


<a id="cls-3"></a>
### `SubmitReviewCallCase`

- **定义位置**：`tests/test_submit_server.py:179`（[查看源码](../../../../tests/test_submit_server.py#L179)）
- **继承自**：`SubmitServerCase`（[SubmitServerCase](test_submit_server.py.md#cls-1)）
- **所属文件**：[`tests/test_submit_server.py`](test_submit_server.py.md)
- **作用**：M1 回归：submit_review 的成功与校验失败两条路径。
- **类属性/常量**：`good` = `{'verdict': 'pass', 'summary': '看起来没问题', 'must_fix': []}`
- **方法**（3）：`test_success_writes_review_file`、`test_validation_failure_returns_is_error_and_writes_nothing`、`test_unknown_tool_is_invalid_params`

<details><summary>docstring / 说明原文</summary>

```text
M1 回归：submit_review 的成功与校验失败两条路径。
```
</details>


<a id="cls-4"></a>
### `ModernHandshakeCase`

- **定义位置**：`tests/test_submit_server.py:213`（[查看源码](../../../../tests/test_submit_server.py#L213)）
- **继承自**：`SubmitServerCase`（[SubmitServerCase](test_submit_server.py.md#cls-1)）
- **所属文件**：[`tests/test_submit_server.py`](test_submit_server.py.md)
- **作用**：新式时代：server/discover，tools/list 必须带 ttlMs 与 cacheScope。
- **方法**（3）：`test_server_discover`、`test_tools_list_carries_ttl_and_cache_scope`、`test_unsupported_modern_version_is_rejected`

<details><summary>docstring / 说明原文</summary>

```text
新式时代：server/discover，tools/list 必须带 ttlMs 与 cacheScope。
```
</details>


<a id="cls-5"></a>
### `StageSpecCase`

- **定义位置**：`tests/test_submit_server.py:265`（[查看源码](../../../../tests/test_submit_server.py#L265)）
- **继承自**：`SubmitServerCase`（[SubmitServerCase](test_submit_server.py.md#cls-1)）
- **所属文件**：[`tests/test_submit_server.py`](test_submit_server.py.md)
- **作用**：给了 CAFE_MCP_STAGE_SPEC 之后的行为。
- **方法**（10）：`test_only_spec_tools_are_exposed`、`test_spec_tools_list_still_carries_ttl_and_cache_scope`、`test_invalid_arguments_return_jsonrpc_error_and_write_nothing`、`test_invalid_type_error_carries_field_path`、`test_valid_arguments_write_declared_outputs`、`test_unsafe_write_path_is_rejected_and_nothing_written`、`test_unknown_tool_in_spec_mode`、`test_spec_without_out_dir_fails_at_startup`、`test_spec_call_without_out_dir_returns_error`、`test_broken_spec_fails_loudly`

<details><summary>docstring / 说明原文</summary>

```text
给了 CAFE_MCP_STAGE_SPEC 之后的行为。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `load_submit_server_module`

- **定义**：`def load_submit_server_module(log_dir)`
- **定义位置**：`tests/test_submit_server.py:34`（[查看源码](../../../../tests/test_submit_server.py#L34)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `log_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 module`
- **作用**：把 submit_server 当模块加载，用来单测函数级行为。日志写到临时目录。
- **主要调用**：`pop`、`spec_from_file_location`、`module_from_spec`、`exec_module`

<details><summary>docstring / 说明原文</summary>

```text
把 submit_server 当模块加载，用来单测函数级行为。日志写到临时目录。
```
</details>


<a id="fn-1"></a>
### `ServerProc.__init__`

- **定义**：`def __init__(self, tmp = None, env_extra = None)`
- **定义位置**：`tests/test_submit_server.py:49`（[查看源码](../../../../tests/test_submit_server.py#L49)）
- **种类与所属**：方法，属于类 `ServerProc`（[ServerProc](test_submit_server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tmp` | — | `None` | 位置参数 | 否 | — |
  | `env_extra` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `ServerProc` 实例
- **主要调用**：`mkdtemp`、`join`、`makedirs`、`copy`、`pop`、`Popen`


<a id="fn-2"></a>
### `ServerProc.send`

- **定义**：`def send(self, obj)`
- **定义位置**：`tests/test_submit_server.py:77`（[查看源码](../../../../tests/test_submit_server.py#L77)）
- **种类与所属**：方法，属于类 `ServerProc`（[ServerProc](test_submit_server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 send（主要调用 `write`、`dumps`、`flush`）
- **主要调用**：`write`、`dumps`、`flush`


<a id="fn-3"></a>
### `ServerProc.request`

- **定义**：`def request(self, method, params = None, modern = False)`
- **定义位置**：`tests/test_submit_server.py:81`（[查看源码](../../../../tests/test_submit_server.py#L81)）
- **种类与所属**：方法，属于类 `ServerProc`（[ServerProc](test_submit_server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | `None` | 位置参数 | 否 | — |
  | `modern` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `loads()`
- **作用**：方法 request（主要调用 `dict`、`get`、`send`、`readline`；返回 loads()）
- **主要调用**：`dict`、`get`、`send`、`readline`、`read`、`AssertionError`、`loads`
- **可能抛出**：`AssertionError`


<a id="fn-4"></a>
### `ServerProc.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/test_submit_server.py:96`（[查看源码](../../../../tests/test_submit_server.py#L96)）
- **种类与所属**：方法，属于类 `ServerProc`（[ServerProc](test_submit_server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `close`、`wait`、`kill`、`read`）
- **主要调用**：`close`、`wait`、`kill`、`read`


<a id="fn-5"></a>
### `SubmitServerCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_submit_server.py:117`（[查看源码](../../../../tests/test_submit_server.py#L117)）
- **种类与所属**：方法，属于类 `SubmitServerCase`（[SubmitServerCase](test_submit_server.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`）
- **主要调用**：`mkdtemp`


<a id="fn-6"></a>
### `SubmitServerCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_submit_server.py:121`（[查看源码](../../../../tests/test_submit_server.py#L121)）
- **种类与所属**：方法，属于类 `SubmitServerCase`（[SubmitServerCase](test_submit_server.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-7"></a>
### `SubmitServerCase.start`

- **定义**：`def start(self, env_extra = None)`
- **定义位置**：`tests/test_submit_server.py:126`（[查看源码](../../../../tests/test_submit_server.py#L126)）
- **种类与所属**：方法，属于类 `SubmitServerCase`（[SubmitServerCase](test_submit_server.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `env_extra` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 srv`
- **作用**：方法 start（主要调用 `ServerProc`、`append`；返回 变量 srv）
- **主要调用**：`ServerProc`、`append`


<a id="fn-8"></a>
### `SubmitServerCase.start_with_spec`

- **定义**：`def start_with_spec(self, spec, out_dir = True)`
- **定义位置**：`tests/test_submit_server.py:131`（[查看源码](../../../../tests/test_submit_server.py#L131)）
- **种类与所属**：方法，属于类 `SubmitServerCase`（[SubmitServerCase](test_submit_server.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `spec` | — | — | 位置参数 | 是 | — |
  | `out_dir` | — | `True` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `start()`
- **作用**：启动 with spec（主要调用 `join`、`open`、`dump`、`start`；返回 start()）
- **主要调用**：`join`、`open`、`dump`、`start`


<a id="fn-9"></a>
### `LegacyHandshakeCase.test_initialize_echoes_version_and_server_info`

- **定义**：`def test_initialize_echoes_version_and_server_info(self)`
- **定义位置**：`tests/test_submit_server.py:144`（[查看源码](../../../../tests/test_submit_server.py#L144)）
- **种类与所属**：方法，属于类 `LegacyHandshakeCase`（[LegacyHandshakeCase](test_submit_server.py.md#cls-2)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：initialize echoes version and server info；调用 start、request、assertEqual
- **主要调用**：`start`、`request`、`assertEqual`、`assertNotIn`


<a id="fn-10"></a>
### `LegacyHandshakeCase.test_initialize_default_version_when_missing`

- **定义**：`def test_initialize_default_version_when_missing(self)`
- **定义位置**：`tests/test_submit_server.py:156`（[查看源码](../../../../tests/test_submit_server.py#L156)）
- **种类与所属**：方法，属于类 `LegacyHandshakeCase`（[LegacyHandshakeCase](test_submit_server.py.md#cls-2)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：initialize default version when missing；调用 start、request、assertEqual
- **主要调用**：`start`、`request`、`assertEqual`


<a id="fn-11"></a>
### `LegacyHandshakeCase.test_tools_list_exposes_only_submit_review`

- **定义**：`def test_tools_list_exposes_only_submit_review(self)`
- **定义位置**：`tests/test_submit_server.py:161`（[查看源码](../../../../tests/test_submit_server.py#L161)）
- **种类与所属**：方法，属于类 `LegacyHandshakeCase`（[LegacyHandshakeCase](test_submit_server.py.md#cls-2)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：tools list exposes only submit review；调用 start、request、assertEqual
- **主要调用**：`start`、`request`、`assertEqual`、`assertIs`、`assertIn`


<a id="fn-12"></a>
### `LegacyHandshakeCase.test_tools_list_without_spec_has_no_ttl_fields`

- **定义**：`def test_tools_list_without_spec_has_no_ttl_fields(self)`
- **定义位置**：`tests/test_submit_server.py:171`（[查看源码](../../../../tests/test_submit_server.py#L171)）
- **种类与所属**：方法，属于类 `LegacyHandshakeCase`（[LegacyHandshakeCase](test_submit_server.py.md#cls-2)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：tools list without spec has no ttl fields；调用 start、request、assertNotIn
- **主要调用**：`start`、`request`、`assertNotIn`


<a id="fn-13"></a>
### `SubmitReviewCallCase.test_success_writes_review_file`

- **定义**：`def test_success_writes_review_file(self)`
- **定义位置**：`tests/test_submit_server.py:184`（[查看源码](../../../../tests/test_submit_server.py#L184)）
- **种类与所属**：方法，属于类 `SubmitReviewCallCase`（[SubmitReviewCallCase](test_submit_server.py.md#cls-3)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：success writes review file；调用 start、request、dict
- **主要调用**：`start`、`request`、`dict`、`assertNotIn`、`assertEqual`、`join`、`assertTrue`、`isfile`、`open`、`load`


<a id="fn-14"></a>
### `SubmitReviewCallCase.test_validation_failure_returns_is_error_and_writes_nothing`

- **定义**：`def test_validation_failure_returns_is_error_and_writes_nothing(self)`
- **定义位置**：`tests/test_submit_server.py:194`（[查看源码](../../../../tests/test_submit_server.py#L194)）
- **种类与所属**：方法，属于类 `SubmitReviewCallCase`（[SubmitReviewCallCase](test_submit_server.py.md#cls-3)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：validation failure returns is error and writes nothing；调用 start、request、assertNotIn
- **主要调用**：`start`、`request`、`assertNotIn`、`assertIs`、`assertIn`、`assertFalse`、`exists`、`join`


<a id="fn-15"></a>
### `SubmitReviewCallCase.test_unknown_tool_is_invalid_params`

- **定义**：`def test_unknown_tool_is_invalid_params(self)`
- **定义位置**：`tests/test_submit_server.py:206`（[查看源码](../../../../tests/test_submit_server.py#L206)）
- **种类与所属**：方法，属于类 `SubmitReviewCallCase`（[SubmitReviewCallCase](test_submit_server.py.md#cls-3)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown tool is invalid params；调用 start、request、assertEqual
- **主要调用**：`start`、`request`、`assertEqual`、`assertIn`


<a id="fn-16"></a>
### `ModernHandshakeCase.test_server_discover`

- **定义**：`def test_server_discover(self)`
- **定义位置**：`tests/test_submit_server.py:216`（[查看源码](../../../../tests/test_submit_server.py#L216)）
- **种类与所属**：方法，属于类 `ModernHandshakeCase`（[ModernHandshakeCase](test_submit_server.py.md#cls-4)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：server discover；调用 start、request、assertEqual
- **主要调用**：`start`、`request`、`assertEqual`、`assertIn`


<a id="fn-17"></a>
### `ModernHandshakeCase.test_tools_list_carries_ttl_and_cache_scope`

- **定义**：`def test_tools_list_carries_ttl_and_cache_scope(self)`
- **定义位置**：`tests/test_submit_server.py:225`（[查看源码](../../../../tests/test_submit_server.py#L225)）
- **种类与所属**：方法，属于类 `ModernHandshakeCase`（[ModernHandshakeCase](test_submit_server.py.md#cls-4)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：tools list carries ttl and cache scope；调用 start、request、assertEqual
- **主要调用**：`start`、`request`、`assertEqual`


<a id="fn-18"></a>
### `ModernHandshakeCase.test_unsupported_modern_version_is_rejected`

- **定义**：`def test_unsupported_modern_version_is_rejected(self)`
- **定义位置**：`tests/test_submit_server.py:234`（[查看源码](../../../../tests/test_submit_server.py#L234)）
- **种类与所属**：方法，属于类 `ModernHandshakeCase`（[ModernHandshakeCase](test_submit_server.py.md#cls-4)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unsupported modern version is rejected；调用 start、send、loads
- **主要调用**：`start`、`send`、`loads`、`readline`、`assertEqual`


<a id="fn-19"></a>
### `StageSpecCase.test_only_spec_tools_are_exposed`

- **定义**：`def test_only_spec_tools_are_exposed(self)`
- **定义位置**：`tests/test_submit_server.py:268`（[查看源码](../../../../tests/test_submit_server.py#L268)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：only spec tools are exposed；调用 start_with_spec、request、assertEqual
- **主要调用**：`start_with_spec`、`request`、`assertEqual`、`assertNotIn`


<a id="fn-20"></a>
### `StageSpecCase.test_spec_tools_list_still_carries_ttl_and_cache_scope`

- **定义**：`def test_spec_tools_list_still_carries_ttl_and_cache_scope(self)`
- **定义位置**：`tests/test_submit_server.py:276`（[查看源码](../../../../tests/test_submit_server.py#L276)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：spec tools list still carries ttl and cache scope；调用 start_with_spec、request、assertEqual
- **主要调用**：`start_with_spec`、`request`、`assertEqual`


<a id="fn-21"></a>
### `StageSpecCase.test_invalid_arguments_return_jsonrpc_error_and_write_nothing`

- **定义**：`def test_invalid_arguments_return_jsonrpc_error_and_write_nothing(self)`
- **定义位置**：`tests/test_submit_server.py:282`（[查看源码](../../../../tests/test_submit_server.py#L282)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：invalid arguments return jsonrpc error and write nothing；调用 start_with_spec、request、assertIn
- **主要调用**：`start_with_spec`、`request`、`assertIn`、`assertEqual`、`assertFalse`、`exists`、`join`


<a id="fn-22"></a>
### `StageSpecCase.test_invalid_type_error_carries_field_path`

- **定义**：`def test_invalid_type_error_carries_field_path(self)`
- **定义位置**：`tests/test_submit_server.py:292`（[查看源码](../../../../tests/test_submit_server.py#L292)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：invalid type error carries field path；调用 start_with_spec、request、assertIn
- **主要调用**：`start_with_spec`、`request`、`assertIn`、`assertEqual`、`assertFalse`、`exists`


<a id="fn-23"></a>
### `StageSpecCase.test_valid_arguments_write_declared_outputs`

- **定义**：`def test_valid_arguments_write_declared_outputs(self)`
- **定义位置**：`tests/test_submit_server.py:301`（[查看源码](../../../../tests/test_submit_server.py#L301)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：valid arguments write declared outputs；调用 start_with_spec、request、assertNotIn
- **主要调用**：`start_with_spec`、`request`、`assertNotIn`、`assertEqual`、`join`、`assertTrue`、`isfile`、`open`、`read`、`loads`、`assertLess`、`index`


<a id="fn-24"></a>
### `StageSpecCase.test_unsafe_write_path_is_rejected_and_nothing_written`

- **定义**：`def test_unsafe_write_path_is_rejected_and_nothing_written(self)`
- **定义位置**：`tests/test_submit_server.py:321`（[查看源码](../../../../tests/test_submit_server.py#L321)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unsafe write path is rejected and nothing written；调用 loads、dumps、start_with_spec
- **主要调用**：`loads`、`dumps`、`start_with_spec`、`request`、`assertIn`、`assertEqual`、`assertFalse`、`exists`、`join`


<a id="fn-25"></a>
### `StageSpecCase.test_unknown_tool_in_spec_mode`

- **定义**：`def test_unknown_tool_in_spec_mode(self)`
- **定义位置**：`tests/test_submit_server.py:331`（[查看源码](../../../../tests/test_submit_server.py#L331)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown tool in spec mode；调用 start_with_spec、request、assertEqual
- **主要调用**：`start_with_spec`、`request`、`assertEqual`、`assertIn`


<a id="fn-26"></a>
### `StageSpecCase.test_spec_without_out_dir_fails_at_startup`

- **定义**：`def test_spec_without_out_dir_fails_at_startup(self)`
- **定义位置**：`tests/test_submit_server.py:337`（[查看源码](../../../../tests/test_submit_server.py#L337)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：spec without out dir fails at startup；调用 join、open、dump
- **主要调用**：`join`、`open`、`dump`、`start`、`wait`、`assertEqual`、`read`、`assertFalse`、`exists`


<a id="fn-27"></a>
### `StageSpecCase.test_spec_call_without_out_dir_returns_error`

- **定义**：`def test_spec_call_without_out_dir_returns_error(self)`
- **定义位置**：`tests/test_submit_server.py:349`（[查看源码](../../../../tests/test_submit_server.py#L349)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：spec call without out dir returns error；调用 join、makedirs、get
- **主要调用**：`join`、`makedirs`、`get`、`load_submit_server_module`、`StringIO`、`redirect_stdout`、`handle_spec_call`、`pop`、`loads`、`getvalue`、`assertIn`、`assertEqual`


<a id="fn-28"></a>
### `StageSpecCase.test_broken_spec_fails_loudly`

- **定义**：`def test_broken_spec_fails_loudly(self)`
- **定义位置**：`tests/test_submit_server.py:371`（[查看源码](../../../../tests/test_submit_server.py#L371)）
- **种类与所属**：方法，属于类 `StageSpecCase`（[StageSpecCase](test_submit_server.py.md#cls-5)）；类基类：`SubmitServerCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：broken spec fails loudly；调用 start、join、wait
- **主要调用**：`start`、`join`、`wait`、`assertNotEqual`
