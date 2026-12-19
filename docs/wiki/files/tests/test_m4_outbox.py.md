# `tests/test_m4_outbox.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m4_outbox.py) · 行数 718 · 类 8 · 函数/方法 43

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m4_outbox.py`
- **语言/类型**：python
- **行数**：718
- **模块用途**：M4 outbox 验收测试（契约第 8.5 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4 outbox 验收测试（契约第 8.5 节）。

运行：python3 tests/test_m4_outbox.py

用一个标准库 http.server 起的 stub 当 Model Cafe：
- 第一次 contribute 请求把内容落进内存后**故意不回响应**（让客户端超时）；
- 第二次起正常回。

覆盖：超时后 read-back 查到并 ack 且写入次数恰好是 1、正常一次成功、
4xx 不重试、read-back 也失败进 sync_unknown 且不重发。

所有产物落在临时目录，不往工作区里写运行产物。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sys`、`tempfile`、`threading`、`time`、`unittest`、`urllib.error`、`urllib.request`、`http.server`、`core.events`、`sync.outbox`、`sync.transport`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 29 |
| `TOKEN` | — | `'test-token-not-a-secret'` | 40 |
| `CLIENT_TIMEOUT` | — | `0.5` | 43 |
| `HANG_SECONDS` | — | `2.0` | 44 |

## 类与继承

<a id="cls-0"></a>
### `StubState`

- **定义位置**：`tests/test_m4_outbox.py:47`（[查看源码](../../../../tests/test_m4_outbox.py#L47)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_outbox.py`](test_m4_outbox.py.md)
- **作用**：stub 的记忆：收到的写请求与贡献。
- **方法**（1）：`__init__`

<details><summary>docstring / 说明原文</summary>

```text
stub 的记忆：收到的写请求与贡献。
```
</details>


<a id="cls-1"></a>
### `StubHandler`

- **定义位置**：`tests/test_m4_outbox.py:65`（[查看源码](../../../../tests/test_m4_outbox.py#L65)）
- **继承自**：`BaseHTTPRequestHandler`
- **所属文件**：[`tests/test_m4_outbox.py`](test_m4_outbox.py.md)
- **作用**：Model Cafe 的最小 stub。
- **类属性/常量**：`protocol_version` = `'HTTP/1.1'`
- **方法**（4）：`log_message`、`_read_body`、`_respond`、`do_POST`

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe 的最小 stub。
```
</details>


<a id="cls-2"></a>
### `StubServer`

- **定义位置**：`tests/test_m4_outbox.py:145`（[查看源码](../../../../tests/test_m4_outbox.py#L145)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_outbox.py`](test_m4_outbox.py.md)
- **作用**：起一个本地 stub。
- **方法**（3）：`__init__`、`base_url`、`stop`

<details><summary>docstring / 说明原文</summary>

```text
起一个本地 stub。
```
</details>


<a id="cls-3"></a>
### `OutboxCase`

- **定义位置**：`tests/test_m4_outbox.py:168`（[查看源码](../../../../tests/test_m4_outbox.py#L168)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_outbox.py`](test_m4_outbox.py.md)
- **作用**：每个用例一个临时 data_dir 与一个 stub。
- **方法**（14）：`setUp`、`tearDown`、`enqueue_contribute`、`report`、`event_types`、`test_timeout_then_readback_acks_with_single_write`、`test_normal_single_send_acks`、`test_4xx_fails_without_retry`、`test_readback_failure_goes_sync_unknown_without_resend`、`test_readback_miss_resends_once`、`test_429_retries_up_to_three_times_then_fails`、`test_consecutive_timeouts_go_sync_unknown_after_limit`、`test_enqueue_writes_row_and_event_in_one_store`、`test_enqueue_rejects_unknown_kind`

<details><summary>docstring / 说明原文</summary>

```text
每个用例一个临时 data_dir 与一个 stub。
```
</details>


<a id="cls-4"></a>
### `_ShapeTransport`

- **定义位置**：`tests/test_m4_outbox.py:425`（[查看源码](../../../../tests/test_m4_outbox.py#L425)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_outbox.py`](test_m4_outbox.py.md)
- **作用**：按预设形状回应的假传输层。
- **方法**（2）：`__init__`、`post`

<details><summary>docstring / 说明原文</summary>

```text
按预设形状回应的假传输层。

write_response：写请求的响应；readbacks：读回响应依次取出。
元素是异常实例时直接抛出。
```
</details>


<a id="cls-5"></a>
### `ReadbackShapeCase`

- **定义位置**：`tests/test_m4_outbox.py:451`（[查看源码](../../../../tests/test_m4_outbox.py#L451)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_outbox.py`](test_m4_outbox.py.md)
- **作用**：读回要解包 task、回执要认整数、产物按内容特征匹配、列表缺失即挂起。
- **方法**（14）：`setUp`、`tearDown`、`make_outbox`、`enqueue_contribute`、`enqueue_artifact`、`event_types`、`test_int_contribution_id_becomes_receipt`、`test_int_artifact_id_becomes_receipt`、`test_readback_unwraps_task_contributions`、`test_artifact_readback_matches_by_name_sha256_size`、`test_artifact_not_matching_is_pending`、`test_missing_contribution_list_goes_sync_unknown_without_resend`、`test_missing_artifact_list_goes_sync_unknown_without_resend`、`test_empty_list_counts_as_proven_absent`

<details><summary>docstring / 说明原文</summary>

```text
读回要解包 task、回执要认整数、产物按内容特征匹配、列表缺失即挂起。
```
</details>


<a id="cls-6"></a>
### `TransportCase`

- **定义位置**：`tests/test_m4_outbox.py:658`（[查看源码](../../../../tests/test_m4_outbox.py#L658)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_outbox.py`](test_m4_outbox.py.md)
- **作用**：传输层的错误分类。
- **方法**（4）：`test_http_error_carries_status_and_body`、`test_timeout_is_distinguishable`、`test_urlerror_with_timeout_reason_is_timeout`、`test_connection_error_is_plain_transport_error`

<details><summary>docstring / 说明原文</summary>

```text
传输层的错误分类。
```
</details>


<a id="cls-7"></a>
### `TransportCase.test_urlerror_with_timeout_reason_is_timeout.<locals>.BoomOpener`

- **定义位置**：`tests/test_m4_outbox.py:688`（[查看源码](../../../../tests/test_m4_outbox.py#L688)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m4_outbox.py`](test_m4_outbox.py.md)
- **作用**：类 `TransportCase.test_urlerror_with_timeout_reason_is_timeout.<locals>.BoomOpener`
- **方法**（1）：`open`


## 函数与方法

<a id="fn-0"></a>
### `StubState.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/test_m4_outbox.py:50`（[查看源码](../../../../tests/test_m4_outbox.py#L50)）
- **种类与所属**：方法，属于类 `StubState`（[StubState](test_m4_outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `StubState` 实例


<a id="fn-1"></a>
### `StubHandler.log_message`

- **定义**：`def log_message(self, *args, **kwargs)`
- **定义位置**：`tests/test_m4_outbox.py:70`（[查看源码](../../../../tests/test_m4_outbox.py#L70)）
- **种类与所属**：方法，属于类 `StubHandler`（[StubHandler](test_m4_outbox.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log message


<a id="fn-2"></a>
### `StubHandler._read_body`

- **定义**：`def _read_body(self)`
- **定义位置**：`tests/test_m4_outbox.py:75`（[查看源码](../../../../tests/test_m4_outbox.py#L75)）
- **种类与所属**：方法，属于类 `StubHandler`（[StubHandler](test_m4_outbox.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `loads() | dict`
- **作用**：内部辅助 read body（主要调用 `int`、`get`、`read`、`loads`；返回 loads()/dict）
- **主要调用**：`int`、`get`、`read`、`loads`、`decode`


<a id="fn-3"></a>
### `StubHandler._respond`

- **定义**：`def _respond(self, status, obj)`
- **定义位置**：`tests/test_m4_outbox.py:83`（[查看源码](../../../../tests/test_m4_outbox.py#L83)）
- **种类与所属**：方法，属于类 `StubHandler`（[StubHandler](test_m4_outbox.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `status` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 respond（主要调用 `dumps`、`send_response`、`send_header`、`str`）
- **主要调用**：`dumps`、`send_response`、`send_header`、`str`、`len`、`end_headers`、`write`


<a id="fn-4"></a>
### `StubHandler.do_POST`

- **定义**：`def do_POST(self)`
- **定义位置**：`tests/test_m4_outbox.py:95`（[查看源码](../../../../tests/test_m4_outbox.py#L95)）
- **种类与所属**：方法，属于类 `StubHandler`（[StubHandler](test_m4_outbox.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 POST（主要调用 `_read_body`、`append`、`get`、`sleep`）
- **主要调用**：`_read_body`、`append`、`get`、`sleep`、`_respond`


<a id="fn-5"></a>
### `StubServer.__init__`

- **定义**：`def __init__(self, **kwargs)`
- **定义位置**：`tests/test_m4_outbox.py:148`（[查看源码](../../../../tests/test_m4_outbox.py#L148)）
- **种类与所属**：方法，属于类 `StubServer`（[StubServer](test_m4_outbox.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `StubServer` 实例
- **主要调用**：`StubState`、`items`、`setattr`、`ThreadingHTTPServer`、`Thread`、`start`


<a id="fn-6"></a>
### `StubServer.base_url`

- **定义**：`def base_url(self)`
- **定义位置**：`tests/test_m4_outbox.py:159`（[查看源码](../../../../tests/test_m4_outbox.py#L159)）
- **种类与所属**：属性，属于类 `StubServer`（[StubServer](test_m4_outbox.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：方法 base url（返回 表达式）


<a id="fn-7"></a>
### `StubServer.stop`

- **定义**：`def stop(self)`
- **定义位置**：`tests/test_m4_outbox.py:163`（[查看源码](../../../../tests/test_m4_outbox.py#L163)）
- **种类与所属**：方法，属于类 `StubServer`（[StubServer](test_m4_outbox.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 stop（主要调用 `shutdown`、`server_close`）
- **主要调用**：`shutdown`、`server_close`


<a id="fn-8"></a>
### `OutboxCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_outbox.py:171`（[查看源码](../../../../tests/test_m4_outbox.py#L171)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`EventStore`、`StubServer`）
- **主要调用**：`mkdtemp`、`join`、`EventStore`、`StubServer`、`Outbox`、`HttpTransport`


<a id="fn-9"></a>
### `OutboxCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_outbox.py:184`（[查看源码](../../../../tests/test_m4_outbox.py#L184)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `stop`、`close`、`rmtree`）
- **主要调用**：`stop`、`close`、`rmtree`


<a id="fn-10"></a>
### `OutboxCase.enqueue_contribute`

- **定义**：`def enqueue_contribute(self, run_id = 'run-1', stage_id = 'S1', attempt_id = 'att-1')`
- **定义位置**：`tests/test_m4_outbox.py:197`（[查看源码](../../../../tests/test_m4_outbox.py#L197)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | `'run-1'` | 位置参数 | 否 | — |
  | `stage_id` | — | `'S1'` | 位置参数 | 否 | — |
  | `attempt_id` | — | `'att-1'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `enqueue()`
- **作用**：方法 enqueue contribute（主要调用 `enqueue`；返回 enqueue()）
- **主要调用**：`enqueue`


<a id="fn-11"></a>
### `OutboxCase.report`

- **定义**：`def report(self, label, op_id)`
- **定义位置**：`tests/test_m4_outbox.py:212`（[查看源码](../../../../tests/test_m4_outbox.py#L212)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `label` | — | — | 位置参数 | 是 | — |
  | `op_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：把 stub 的计数与 outbox 状态原样打出来，方便验收时核对。
- **主要调用**：`get`、`print`

<details><summary>docstring / 说明原文</summary>

```text
把 stub 的计数与 outbox 状态原样打出来，方便验收时核对。
```
</details>


<a id="fn-12"></a>
### `OutboxCase.event_types`

- **定义**：`def event_types(self)`
- **定义位置**：`tests/test_m4_outbox.py:226`（[查看源码](../../../../tests/test_m4_outbox.py#L226)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 event types（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-13"></a>
### `OutboxCase.test_timeout_then_readback_acks_with_single_write`

- **定义**：`def test_timeout_then_readback_acks_with_single_write(self)`
- **定义位置**：`tests/test_m4_outbox.py:231`（[查看源码](../../../../tests/test_m4_outbox.py#L231)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：第一次落库后不回响应（客户端超时）→ read-back 查到 → ack，写入次数恰好 1。
- **主要调用**：`enqueue_contribute`、`flush`、`get`、`assertEqual`、`report`、`assertGreaterEqual`、`assertIn`、`event_types`

<details><summary>docstring / 说明原文</summary>

```text
第一次落库后不回响应（客户端超时）→ read-back 查到 → ack，写入次数恰好 1。
```
</details>


<a id="fn-14"></a>
### `OutboxCase.test_normal_single_send_acks`

- **定义**：`def test_normal_single_send_acks(self)`
- **定义位置**：`tests/test_m4_outbox.py:270`（[查看源码](../../../../tests/test_m4_outbox.py#L270)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：normal single send acks；调用 enqueue_contribute、flush、get
- **主要调用**：`enqueue_contribute`、`flush`、`get`、`assertEqual`、`report`


<a id="fn-15"></a>
### `OutboxCase.test_4xx_fails_without_retry`

- **定义**：`def test_4xx_fails_without_retry(self)`
- **定义位置**：`tests/test_m4_outbox.py:283`（[查看源码](../../../../tests/test_m4_outbox.py#L283)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：4xx fails without retry；调用 enqueue_contribute、flush、get
- **主要调用**：`enqueue_contribute`、`flush`、`get`、`assertEqual`、`assertIn`、`report`、`event_types`


<a id="fn-16"></a>
### `OutboxCase.test_readback_failure_goes_sync_unknown_without_resend`

- **定义**：`def test_readback_failure_goes_sync_unknown_without_resend(self)`
- **定义位置**：`tests/test_m4_outbox.py:306`（[查看源码](../../../../tests/test_m4_outbox.py#L306)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：readback failure goes sync unknown without resend；调用 enqueue_contribute、flush、get
- **主要调用**：`enqueue_contribute`、`flush`、`get`、`assertEqual`、`assertGreaterEqual`、`report`、`assertIn`、`event_types`


<a id="fn-17"></a>
### `OutboxCase.test_readback_miss_resends_once`

- **定义**：`def test_readback_miss_resends_once(self)`
- **定义位置**：`tests/test_m4_outbox.py:333`（[查看源码](../../../../tests/test_m4_outbox.py#L333)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：readback miss resends once；调用 enqueue_contribute、flush、get
- **主要调用**：`enqueue_contribute`、`flush`、`get`、`assertEqual`、`report`


<a id="fn-18"></a>
### `OutboxCase.test_429_retries_up_to_three_times_then_fails`

- **定义**：`def test_429_retries_up_to_three_times_then_fails(self)`
- **定义位置**：`tests/test_m4_outbox.py:349`（[查看源码](../../../../tests/test_m4_outbox.py#L349)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：429 retries up to three times then fails；调用 enqueue_contribute、flush、get
- **主要调用**：`enqueue_contribute`、`flush`、`get`、`assertEqual`、`report`


<a id="fn-19"></a>
### `OutboxCase.test_consecutive_timeouts_go_sync_unknown_after_limit`

- **定义**：`def test_consecutive_timeouts_go_sync_unknown_after_limit(self)`
- **定义位置**：`tests/test_m4_outbox.py:362`（[查看源码](../../../../tests/test_m4_outbox.py#L362)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：连续超时重发超过上限（3 次）就转 sync_unknown，不再停在 pending。
- **主要调用**：`enqueue_contribute`、`flush`、`get`、`assertEqual`、`assertIn`、`event_types`、`report`

<details><summary>docstring / 说明原文</summary>

```text
连续超时重发超过上限（3 次）就转 sync_unknown，不再停在 pending。
```
</details>


<a id="fn-20"></a>
### `OutboxCase.test_enqueue_writes_row_and_event_in_one_store`

- **定义**：`def test_enqueue_writes_row_and_event_in_one_store(self)`
- **定义位置**：`tests/test_m4_outbox.py:393`（[查看源码](../../../../tests/test_m4_outbox.py#L393)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：enqueue writes row and event in one store；调用 enqueue_contribute、get、assertEqual
- **主要调用**：`enqueue_contribute`、`get`、`assertEqual`、`join`、`assertTrue`、`exists`、`read`、`len`、`loads`、`assertNotIn`


<a id="fn-21"></a>
### `OutboxCase.test_enqueue_rejects_unknown_kind`

- **定义**：`def test_enqueue_rejects_unknown_kind(self)`
- **定义位置**：`tests/test_m4_outbox.py:416`（[查看源码](../../../../tests/test_m4_outbox.py#L416)）
- **种类与所属**：方法，属于类 `OutboxCase`（[OutboxCase](test_m4_outbox.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：enqueue rejects unknown kind；调用 assertRaises、enqueue
- **主要调用**：`assertRaises`、`enqueue`


<a id="fn-22"></a>
### `_ShapeTransport.__init__`

- **定义**：`def __init__(self, write_response = None, readbacks = ())`
- **定义位置**：`tests/test_m4_outbox.py:432`（[查看源码](../../../../tests/test_m4_outbox.py#L432)）
- **种类与所属**：方法，属于类 `_ShapeTransport`（[_ShapeTransport](test_m4_outbox.py.md#cls-4)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `write_response` | — | `None` | 位置参数 | 否 | — |
  | `readbacks` | — | `()` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_ShapeTransport` 实例
- **主要调用**：`list`


<a id="fn-23"></a>
### `_ShapeTransport.post`

- **定义**：`def post(self, path, body)`
- **定义位置**：`tests/test_m4_outbox.py:438`（[查看源码](../../../../tests/test_m4_outbox.py#L438)）
- **种类与所属**：方法，属于类 `_ShapeTransport`（[_ShapeTransport](test_m4_outbox.py.md#cls-4)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `body` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 item | 属性 self.write_response`
- **作用**：方法 post（主要调用 `pop`、`isinstance`；返回 变量 item/属性 self.write_response）
- **主要调用**：`pop`、`isinstance`
- **可能抛出**：`item`、`write_response`


<a id="fn-24"></a>
### `ReadbackShapeCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_outbox.py:454`（[查看源码](../../../../tests/test_m4_outbox.py#L454)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`EventStore`）
- **主要调用**：`mkdtemp`、`join`、`EventStore`


<a id="fn-25"></a>
### `ReadbackShapeCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_outbox.py:460`（[查看源码](../../../../tests/test_m4_outbox.py#L460)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-26"></a>
### `ReadbackShapeCase.make_outbox`

- **定义**：`def make_outbox(self, transport)`
- **定义位置**：`tests/test_m4_outbox.py:467`（[查看源码](../../../../tests/test_m4_outbox.py#L467)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `transport` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `Outbox()`
- **作用**：构造 outbox（主要调用 `Outbox`；返回 Outbox()）
- **主要调用**：`Outbox`


<a id="fn-27"></a>
### `ReadbackShapeCase.enqueue_contribute`

- **定义**：`def enqueue_contribute(self, box, op_content = None)`
- **定义位置**：`tests/test_m4_outbox.py:477`（[查看源码](../../../../tests/test_m4_outbox.py#L477)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `box` | — | — | 位置参数 | 是 | — |
  | `op_content` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `enqueue()`
- **作用**：方法 enqueue contribute（主要调用 `enqueue`；返回 enqueue()）
- **主要调用**：`enqueue`


<a id="fn-28"></a>
### `ReadbackShapeCase.enqueue_artifact`

- **定义**：`def enqueue_artifact(self, box)`
- **定义位置**：`tests/test_m4_outbox.py:492`（[查看源码](../../../../tests/test_m4_outbox.py#L492)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `box` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `enqueue()`
- **作用**：方法 enqueue artifact（主要调用 `enqueue`；返回 enqueue()）
- **主要调用**：`enqueue`


<a id="fn-29"></a>
### `ReadbackShapeCase.event_types`

- **定义**：`def event_types(self)`
- **定义位置**：`tests/test_m4_outbox.py:508`（[查看源码](../../../../tests/test_m4_outbox.py#L508)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 event types（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-30"></a>
### `ReadbackShapeCase.test_int_contribution_id_becomes_receipt`

- **定义**：`def test_int_contribution_id_becomes_receipt(self)`
- **定义位置**：`tests/test_m4_outbox.py:513`（[查看源码](../../../../tests/test_m4_outbox.py#L513)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：真实服务端回的是整数 contribution_id：照样要 ack。
- **主要调用**：`_ShapeTransport`、`make_outbox`、`enqueue_contribute`、`flush`、`get`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
真实服务端回的是整数 contribution_id：照样要 ack。
```
</details>


<a id="fn-31"></a>
### `ReadbackShapeCase.test_int_artifact_id_becomes_receipt`

- **定义**：`def test_int_artifact_id_becomes_receipt(self)`
- **定义位置**：`tests/test_m4_outbox.py:525`（[查看源码](../../../../tests/test_m4_outbox.py#L525)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：产物端点回的是整数 artifact.id：照样要 ack。
- **主要调用**：`_ShapeTransport`、`make_outbox`、`enqueue_artifact`、`flush`、`get`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
产物端点回的是整数 artifact.id：照样要 ack。
```
</details>


<a id="fn-32"></a>
### `ReadbackShapeCase.test_readback_unwraps_task_contributions`

- **定义**：`def test_readback_unwraps_task_contributions(self)`
- **定义位置**：`tests/test_m4_outbox.py:538`（[查看源码](../../../../tests/test_m4_outbox.py#L538)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：贡献列表在 response["task"]["contributions"] 里也能读回。
- **主要调用**：`_ShapeTransport`、`make_outbox`、`enqueue_contribute`、`flush`、`assertEqual`、`get`、`loads`、`append`、`reconcile`

<details><summary>docstring / 说明原文</summary>

```text
贡献列表在 response["task"]["contributions"] 里也能读回。
```
</details>


<a id="fn-33"></a>
### `ReadbackShapeCase.test_artifact_readback_matches_by_name_sha256_size`

- **定义**：`def test_artifact_readback_matches_by_name_sha256_size(self)`
- **定义位置**：`tests/test_m4_outbox.py:563`（[查看源码](../../../../tests/test_m4_outbox.py#L563)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：产物按 (name, sha256, size) 三项全等读回。
- **主要调用**：`_ShapeTransport`、`make_outbox`、`enqueue_artifact`、`flush`、`append`、`assertEqual`、`reconcile`、`get`

<details><summary>docstring / 说明原文</summary>

```text
产物按 (name, sha256, size) 三项全等读回。
```
</details>


<a id="fn-34"></a>
### `ReadbackShapeCase.test_artifact_not_matching_is_pending`

- **定义**：`def test_artifact_not_matching_is_pending(self)`
- **定义位置**：`tests/test_m4_outbox.py:585`（[查看源码](../../../../tests/test_m4_outbox.py#L585)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：三项不全等就是没提交：列表在，允许重发（返回 pending）。
- **主要调用**：`_ShapeTransport`、`make_outbox`、`enqueue_artifact`、`flush`、`append`、`assertEqual`、`reconcile`、`get`

<details><summary>docstring / 说明原文</summary>

```text
三项不全等就是没提交：列表在，允许重发（返回 pending）。
```
</details>


<a id="fn-35"></a>
### `ReadbackShapeCase.test_missing_contribution_list_goes_sync_unknown_without_resend`

- **定义**：`def test_missing_contribution_list_goes_sync_unknown_without_resend(self)`
- **定义位置**：`tests/test_m4_outbox.py:607`（[查看源码](../../../../tests/test_m4_outbox.py#L607)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：读回响应里没有贡献列表：证明不了缺席 → sync_unknown，绝不重发。
- **主要调用**：`_ShapeTransport`、`TransportTimeout`、`make_outbox`、`enqueue_contribute`、`flush`、`get`、`assertEqual`、`assertIn`、`dumps`、`read`、`event_types`

<details><summary>docstring / 说明原文</summary>

```text
读回响应里没有贡献列表：证明不了缺席 → sync_unknown，绝不重发。
```
</details>


<a id="fn-36"></a>
### `ReadbackShapeCase.test_missing_artifact_list_goes_sync_unknown_without_resend`

- **定义**：`def test_missing_artifact_list_goes_sync_unknown_without_resend(self)`
- **定义位置**：`tests/test_m4_outbox.py:626`（[查看源码](../../../../tests/test_m4_outbox.py#L626)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：读回响应里没有产物列表：同样 sync_unknown，不重发。
- **主要调用**：`_ShapeTransport`、`TransportTimeout`、`make_outbox`、`enqueue_artifact`、`flush`、`get`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
读回响应里没有产物列表：同样 sync_unknown，不重发。
```
</details>


<a id="fn-37"></a>
### `ReadbackShapeCase.test_empty_list_counts_as_proven_absent`

- **定义**：`def test_empty_list_counts_as_proven_absent(self)`
- **定义位置**：`tests/test_m4_outbox.py:640`（[查看源码](../../../../tests/test_m4_outbox.py#L640)）
- **种类与所属**：方法，属于类 `ReadbackShapeCase`（[ReadbackShapeCase](test_m4_outbox.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：列表在但为空 → 证明确实没提交，允许重发（不是 sync_unknown）。
- **主要调用**：`_ShapeTransport`、`TransportTimeout`、`make_outbox`、`enqueue_contribute`、`flush`、`get`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
列表在但为空 → 证明确实没提交，允许重发（不是 sync_unknown）。
```
</details>


<a id="fn-38"></a>
### `TransportCase.test_http_error_carries_status_and_body`

- **定义**：`def test_http_error_carries_status_and_body(self)`
- **定义位置**：`tests/test_m4_outbox.py:661`（[查看源码](../../../../tests/test_m4_outbox.py#L661)）
- **种类与所属**：方法，属于类 `TransportCase`（[TransportCase](test_m4_outbox.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：http error carries status and body；调用 StubServer、HttpTransport、assertRaises
- **主要调用**：`StubServer`、`HttpTransport`、`assertRaises`、`post`、`assertEqual`、`assertIn`、`assertNotIn`、`str`、`stop`


<a id="fn-39"></a>
### `TransportCase.test_timeout_is_distinguishable`

- **定义**：`def test_timeout_is_distinguishable(self)`
- **定义位置**：`tests/test_m4_outbox.py:674`（[查看源码](../../../../tests/test_m4_outbox.py#L674)）
- **种类与所属**：方法，属于类 `TransportCase`（[TransportCase](test_m4_outbox.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：timeout is distinguishable；调用 StubServer、HttpTransport、assertRaises
- **主要调用**：`StubServer`、`HttpTransport`、`assertRaises`、`post`、`assertNotIn`、`str`、`stop`


<a id="fn-40"></a>
### `TransportCase.test_urlerror_with_timeout_reason_is_timeout`

- **定义**：`def test_urlerror_with_timeout_reason_is_timeout(self)`
- **定义位置**：`tests/test_m4_outbox.py:684`（[查看源码](../../../../tests/test_m4_outbox.py#L684)）
- **种类与所属**：方法，属于类 `TransportCase`（[TransportCase](test_m4_outbox.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：urlerror with timeout reason is timeout；调用 BoomOpener、HttpTransport、assertRaises
- **主要调用**：`BoomOpener`、`HttpTransport`、`assertRaises`、`post`


<a id="fn-41"></a>
### `TransportCase.test_urlerror_with_timeout_reason_is_timeout.<locals>.BoomOpener.open`

- **定义**：`def open(self, request, timeout = None)`
- **定义位置**：`tests/test_m4_outbox.py:689`（[查看源码](../../../../tests/test_m4_outbox.py#L689)）
- **种类与所属**：方法，属于类 `TransportCase.test_urlerror_with_timeout_reason_is_timeout.<locals>.BoomOpener`（[TransportCase.test_urlerror_with_timeout_reason_is_timeout.<locals>.BoomOpener](test_m4_outbox.py.md#cls-7)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `request` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 open（主要调用 `URLError`、`timeout`）
- **主要调用**：`URLError`、`timeout`
- **可能抛出**：`URLError`


<a id="fn-42"></a>
### `TransportCase.test_connection_error_is_plain_transport_error`

- **定义**：`def test_connection_error_is_plain_transport_error(self)`
- **定义位置**：`tests/test_m4_outbox.py:701`（[查看源码](../../../../tests/test_m4_outbox.py#L701)）
- **种类与所属**：方法，属于类 `TransportCase`（[TransportCase](test_m4_outbox.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：connection error is plain transport error；调用 socket、bind、getsockname
- **主要调用**：`socket`、`bind`、`getsockname`、`close`、`HttpTransport`、`assertRaises`、`post`、`assertNotIsInstance`、`assertIsNone`
