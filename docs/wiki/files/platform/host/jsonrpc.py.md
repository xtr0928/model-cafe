# `platform/host/jsonrpc.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/host/jsonrpc.py) · 行数 371 · 类 4 · 函数/方法 19

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/jsonrpc.py`
- **语言/类型**：python
- **行数**：371
- **模块用途**：JSON-RPC 对端：请求、通知、反向请求、错误归类。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
JSON-RPC 对端：请求、通知、反向请求、错误归类。

按 M2 架构契约第 8 节实现，只用 Python 3.13 标准库。

- 一个泵线程消费 host.frames：
  - 带 id 且无 method：是响应，交给等待中的请求；
  - 带 method 且无 id：是通知，交给 on_notification；
  - 带 id 且有 method：是反向请求，交给 on_request，由调用方负责 respond。
- 响应带 error 时抛 PlatformError：code 为 -32601 用 PROTOCOL_ERROR；
  其余按 message 归类（认证、额度、模型侧错误），无法判断时用 MODEL_ERROR，
  并在 details 里保留 code 与原始 message。
- 请求超时抛 PlatformError(TIMEOUT)；进程已退出抛 PlatformError(PROCESS_LOST)。
- on_request 抛异常时，Peer 回一个 JSON-RPC error（code -32603），不让对端挂住。
```
</details>

## 依赖导入

`inspect`、`queue`、`threading`、`time`、`.proc`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_AUTH_KEYWORDS` | — | `('unauthorized', 'unauthenticated', 'authentication', 'auth failed', 'auth error', 'inval…` | 65 |
| `_USAGE_KEYWORDS` | — | `('quota', 'rate limit', 'rate_limit', 'ratelimit', 'usage limit', 'usage_limit', 'insuffi…` | 80 |
| `_MODEL_KEYWORDS` | — | `('model', 'llm', 'completion', 'generation', 'inference', 'upstream')` | 96 |

## 类与继承

<a id="cls-0"></a>
### `ErrorCategory`

- **定义位置**：`platform/host/jsonrpc.py:33`（[查看源码](../../../../../platform/host/jsonrpc.py#L33)）
- **继承自**：`str`、`Enum`
- **所属文件**：[`platform/host/jsonrpc.py`](jsonrpc.py.md)
- **作用**：类 `ErrorCategory`
- **类属性/常量**：`PRECONDITION_FAILED` = `'precondition_failed'`、`VERSION_INCOMPATIBLE` = `'version_incompatible'`、`AUTH_FAILED` = `'auth_failed'`、`PROTOCOL_ERROR` = `'protocol_error'`、`MODEL_ERROR` = `'model_error'`、`USAGE_LIMIT` = `'usage_limit'`、`PROCESS_LOST` = `'process_lost'`、`TIMEOUT` = `'timeout'`、`CANCELLED` = `'cancelled'`、`PERMISSION_DENIED` = `'permission_denied'`、`IO_ERROR` = `'io_error'`、`INTERNAL` = `'internal'`
- **方法**：无


<a id="cls-1"></a>
### `PlatformError`

- **定义位置**：`platform/host/jsonrpc.py:47`（[查看源码](../../../../../platform/host/jsonrpc.py#L47)）
- **继承自**：`Exception`
- **所属文件**：[`platform/host/jsonrpc.py`](jsonrpc.py.md)
- **作用**：类 `PlatformError`
- **方法**（2）：`__init__`、`to_dict`


<a id="cls-2"></a>
### `_Pending`

- **定义位置**：`platform/host/jsonrpc.py:139`（[查看源码](../../../../../platform/host/jsonrpc.py#L139)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/jsonrpc.py`](jsonrpc.py.md)
- **作用**：一次在途请求。
- **类属性/常量**：`__slots__` = `('id', 'event', 'frame')`
- **方法**（1）：`__init__`

<details><summary>docstring / 说明原文</summary>

```text
一次在途请求。
```
</details>


<a id="cls-3"></a>
### `Peer`

- **定义位置**：`platform/host/jsonrpc.py:150`（[查看源码](../../../../../platform/host/jsonrpc.py#L150)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/jsonrpc.py`](jsonrpc.py.md)
- **作用**：跑在 ProcHost 上的 JSON-RPC 对端。
- **方法**（14）：`__init__`、`_pump`、`_dispatch`、`_deliver_response`、`_handle_notification`、`_handle_request`、`request`、`notify`、`respond`、`close`、`_to_platform_error`、`_fail_pending_process_lost`、`_raise_process_lost`、`wait_pending`

<details><summary>docstring / 说明原文</summary>

```text
跑在 ProcHost 上的 JSON-RPC 对端。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `PlatformError.__init__`

- **定义**：`def __init__(self, category, message, *, retryable = False, details = None)`
- **定义位置**：`platform/host/jsonrpc.py:48`（[查看源码](../../../../../platform/host/jsonrpc.py#L48)）
- **种类与所属**：方法，属于类 `PlatformError`（[PlatformError](jsonrpc.py.md#cls-1)）；类基类：`Exception`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `category` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `retryable` | — | `False` | 仅关键字参数 | 否 | — |
  | `details` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `PlatformError` 实例
- **主要调用**：`super`、`dict`


<a id="fn-1"></a>
### `PlatformError.to_dict`

- **定义**：`def to_dict(self) -> dict`
- **定义位置**：`platform/host/jsonrpc.py:55`（[查看源码](../../../../../platform/host/jsonrpc.py#L55)）
- **种类与所属**：方法，属于类 `PlatformError`（[PlatformError](jsonrpc.py.md#cls-1)）；类基类：`Exception`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 to dict（返回 dict）


<a id="fn-2"></a>
### `classify_error`

- **定义**：`def classify_error(code, message) -> ErrorCategory`
- **定义位置**：`platform/host/jsonrpc.py:106`（[查看源码](../../../../../platform/host/jsonrpc.py#L106)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `code` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `ErrorCategory`；静态推断 `属性 ErrorCategory.PROTOCOL_ERROR | 属性 ErrorCategory.AUTH_FAILED | 属性 ErrorCategory.USAGE_LIMIT | 属性 ErrorCategory.MODEL_ERROR`
- **作用**：按契约第 8 节把 JSON-RPC error 归到 ErrorCategory。

<details><summary>docstring / 说明原文</summary>

```text
按契约第 8 节把 JSON-RPC error 归到 ErrorCategory。
```
</details>


<a id="fn-3"></a>
### `_call_with_arity`

- **定义**：`def _call_with_arity(fn, args)`
- **定义位置**：`platform/host/jsonrpc.py:123`（[查看源码](../../../../../platform/host/jsonrpc.py#L123)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fn` | — | — | 位置参数 | 是 | — |
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `fn()`
- **作用**：按回调能接受的参数个数调用，尽量兼容 (method, params) 与 (method, params, id)。
- **主要调用**：`signature`、`fn`、`values`、`any`、`max`、`min`、`len`

<details><summary>docstring / 说明原文</summary>

```text
按回调能接受的参数个数调用，尽量兼容 (method, params) 与 (method, params, id)。
```
</details>


<a id="fn-4"></a>
### `_Pending.__init__`

- **定义**：`def __init__(self, rid)`
- **定义位置**：`platform/host/jsonrpc.py:144`（[查看源码](../../../../../platform/host/jsonrpc.py#L144)）
- **种类与所属**：方法，属于类 `_Pending`（[_Pending](jsonrpc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `rid` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Pending` 实例
- **主要调用**：`Event`


<a id="fn-5"></a>
### `Peer.__init__`

- **定义**：`def __init__(self, host, *, on_notification = None, on_request = None, request_timeout = 60.0)`
- **定义位置**：`platform/host/jsonrpc.py:153`（[查看源码](../../../../../platform/host/jsonrpc.py#L153)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `host` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `on_notification` | — | `None` | 仅关键字参数 | 否 | — |
  | `on_request` | — | `None` | 仅关键字参数 | 否 | — |
  | `request_timeout` | — | `60.0` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Peer` 实例
- **主要调用**：`float`、`RLock`、`set`、`Thread`、`start`


<a id="fn-6"></a>
### `Peer._pump`

- **定义**：`def _pump(self) -> None`
- **定义位置**：`platform/host/jsonrpc.py:169`（[查看源码](../../../../../platform/host/jsonrpc.py#L169)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 pump（主要调用 `get`、`_fail_pending_process_lost`、`isinstance`、`_dispatch`）
- **主要调用**：`get`、`_fail_pending_process_lost`、`isinstance`、`_dispatch`


<a id="fn-7"></a>
### `Peer._dispatch`

- **定义**：`def _dispatch(self, frame: dict) -> None`
- **定义位置**：`platform/host/jsonrpc.py:188`（[查看源码](../../../../../platform/host/jsonrpc.py#L188)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 dispatch（主要调用 `get`、`_deliver_response`、`_handle_request`、`_handle_notification`）
- **主要调用**：`get`、`_deliver_response`、`_handle_request`、`_handle_notification`


<a id="fn-8"></a>
### `Peer._deliver_response`

- **定义**：`def _deliver_response(self, frame: dict) -> None`
- **定义位置**：`platform/host/jsonrpc.py:200`（[查看源码](../../../../../platform/host/jsonrpc.py#L200)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 deliver response（主要调用 `get`、`pop`、`set`）
- **主要调用**：`get`、`pop`、`set`


<a id="fn-9"></a>
### `Peer._handle_notification`

- **定义**：`def _handle_notification(self, frame: dict) -> None`
- **定义位置**：`platform/host/jsonrpc.py:209`（[查看源码](../../../../../platform/host/jsonrpc.py#L209)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 handle notification（主要调用 `_call_with_arity`、`get`）
- **主要调用**：`_call_with_arity`、`get`


<a id="fn-10"></a>
### `Peer._handle_request`

- **定义**：`def _handle_request(self, frame: dict) -> None`
- **定义位置**：`platform/host/jsonrpc.py:218`（[查看源码](../../../../../platform/host/jsonrpc.py#L218)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 handle request（主要调用 `get`、`respond`、`_call_with_arity`）
- **主要调用**：`get`、`respond`、`_call_with_arity`


<a id="fn-11"></a>
### `Peer.request`

- **定义**：`def request(self, method, params, *, timeout = None) -> dict`
- **定义位置**：`platform/host/jsonrpc.py:239`（[查看源码](../../../../../platform/host/jsonrpc.py#L239)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `timeout` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `表达式 | dict`
- **作用**：发一条请求，返回 result；失败抛 PlatformError。
- **主要调用**：`PlatformError`、`_raise_process_lost`、`_Pending`、`send`、`pop`、`str`、`float`、`wait`、`get`、`_to_platform_error`
- **可能抛出**：`PlatformError`、`_to_platform_error`

<details><summary>docstring / 说明原文</summary>

```text
发一条请求，返回 result；失败抛 PlatformError。
```
</details>


<a id="fn-12"></a>
### `Peer.notify`

- **定义**：`def notify(self, method, params) -> None`
- **定义位置**：`platform/host/jsonrpc.py:290`（[查看源码](../../../../../platform/host/jsonrpc.py#L290)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：发一条通知（不等响应）。
- **主要调用**：`send`

<details><summary>docstring / 说明原文</summary>

```text
发一条通知（不等响应）。
```
</details>


<a id="fn-13"></a>
### `Peer.respond`

- **定义**：`def respond(self, id, result = None, error = None) -> None`
- **定义位置**：`platform/host/jsonrpc.py:297`（[查看源码](../../../../../platform/host/jsonrpc.py#L297)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `id` | — | — | 位置参数 | 是 | — |
  | `result` | — | `None` | 位置参数 | 否 | — |
  | `error` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：回应一条反向请求。
- **主要调用**：`add`、`send`

<details><summary>docstring / 说明原文</summary>

```text
回应一条反向请求。
```
</details>


<a id="fn-14"></a>
### `Peer.close`

- **定义**：`def close(self) -> None`
- **定义位置**：`platform/host/jsonrpc.py:307`（[查看源码](../../../../../platform/host/jsonrpc.py#L307)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：停泵线程；在途请求按 PROCESS_LOST 失败。幂等。
- **主要调用**：`_fail_pending_process_lost`

<details><summary>docstring / 说明原文</summary>

```text
停泵线程；在途请求按 PROCESS_LOST 失败。幂等。
```
</details>


<a id="fn-15"></a>
### `Peer._to_platform_error`

- **定义**：`def _to_platform_error(self, error, method) -> PlatformError`
- **定义位置**：`platform/host/jsonrpc.py:317`（[查看源码](../../../../../platform/host/jsonrpc.py#L317)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `error` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `PlatformError`；静态推断 `PlatformError()`
- **作用**：内部辅助 to platform error（主要调用 `isinstance`、`get`、`str`、`classify_error`；返回 PlatformError()）
- **主要调用**：`isinstance`、`get`、`str`、`classify_error`、`PlatformError`


<a id="fn-16"></a>
### `Peer._fail_pending_process_lost`

- **定义**：`def _fail_pending_process_lost(self) -> None`
- **定义位置**：`platform/host/jsonrpc.py:339`（[查看源码](../../../../../platform/host/jsonrpc.py#L339)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 fail pending process lost（主要调用 `list`、`values`、`clear`、`set`）
- **主要调用**：`list`、`values`、`clear`、`set`


<a id="fn-17"></a>
### `Peer._raise_process_lost`

- **定义**：`def _raise_process_lost(self, method)`
- **定义位置**：`platform/host/jsonrpc.py:347`（[查看源码](../../../../../platform/host/jsonrpc.py#L347)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：进程没了：宿主超时的报 TIMEOUT，否则报 PROCESS_LOST。
- **主要调用**：`getattr`、`PlatformError`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
进程没了：宿主超时的报 TIMEOUT，否则报 PROCESS_LOST。
```
</details>


<a id="fn-18"></a>
### `Peer.wait_pending`

- **定义**：`def wait_pending(self, timeout = 1.0)`
- **定义位置**：`platform/host/jsonrpc.py:362`（[查看源码](../../../../../platform/host/jsonrpc.py#L362)）
- **种类与所属**：方法，属于类 `Peer`（[Peer](jsonrpc.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `1.0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `bool | 表达式`
- **作用**：等所有在途请求结束（测试与关闭时用）。
- **主要调用**：`monotonic`、`sleep`

<details><summary>docstring / 说明原文</summary>

```text
等所有在途请求结束（测试与关闭时用）。
```
</details>
