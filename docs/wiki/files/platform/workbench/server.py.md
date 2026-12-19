# `platform/workbench/server.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/workbench/server.py) · 行数 740 · 类 3 · 函数/方法 29

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/workbench/server.py`
- **语言/类型**：python
- **行数**：740
- **模块用途**：Workbench 本地 HTTP 服务（零依赖）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Workbench 本地 HTTP 服务（零依赖）。

- 只监听 127.0.0.1；默认端口 61903（61900 是 Model Cafe 旧聊天页，
  61901 是控制面薄壳，互不冲突）。
- 静态页面来自 platform/web/workbench/；数据接口全部走 WorkbenchApp。
- SSE 端点 /api/events/stream 只读事件表，支持 after / Last-Event-ID 断点续传。
```
</details>

## 依赖导入

`__future__`、`argparse`、`json`、`mimetypes`、`os`、`sys`、`threading`、`time`、`traceback`、`urllib.parse`、`http.server`、`pathlib`、`workbench.app`、`core.errors`、`core.events`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_HERE` | — | `Path(__file__).resolve().parent` | 32 |
| `_PLATFORM_DIR` | — | `_HERE.parent` | 33 |
| `__all__` | — | `['WorkbenchServer', 'make_handler', 'run_server', 'main']` | 41 |
| `MAX_JSON_BODY` | — | `4 * 1024 * 1024` | 43 |
| `MAX_UPLOAD_BODY` | — | `32 * 1024 * 1024` | 44 |
| `_MIME` | — | `{'.html': 'text/html; charset=utf-8', '.js': 'application/javascript; charset=utf-8', '.c…` | 46 |

## 类与继承

<a id="cls-0"></a>
### `_ThreadingHTTPServer`

- **定义位置**：`platform/workbench/server.py:58`（[查看源码](../../../../../platform/workbench/server.py#L58)）
- **继承自**：`ThreadingHTTPServer`
- **所属文件**：[`platform/workbench/server.py`](server.py.md)
- **作用**：类 `_ThreadingHTTPServer`
- **类属性/常量**：`daemon_threads` = `True`、`allow_reuse_address` = `True`
- **方法**：无


<a id="cls-1"></a>
### `make_handler.<locals>.Handler`

- **定义位置**：`platform/workbench/server.py:87`（[查看源码](../../../../../platform/workbench/server.py#L87)）
- **继承自**：`BaseHTTPRequestHandler`
- **所属文件**：[`platform/workbench/server.py`](server.py.md)
- **作用**：类 `make_handler.<locals>.Handler`
- **类属性/常量**：`server_version` = `'ModelCafeWorkbench/1.0'`、`protocol_version` = `'HTTP/1.1'`
- **方法**（16）：`log_message`、`_send_bytes`、`_send_json`、`_send_file`、`_host_allowed`、`_int_query`、`_read_json`、`_query`、`do_GET`、`_do_get`、`_stream_events`、`do_POST`、`do_PUT`、`do_DELETE`、`_handle_write`、`_do_write`


<a id="cls-2"></a>
### `WorkbenchServer`

- **定义位置**：`platform/workbench/server.py:644`（[查看源码](../../../../../platform/workbench/server.py#L644)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/workbench/server.py`](server.py.md)
- **作用**：只绑定本机回环地址的工作台 HTTP 服务。
- **方法**（7）：`__init__`、`server_address`、`url`、`serve_forever`、`shutdown`、`server_close`、`start_background`

<details><summary>docstring / 说明原文</summary>

```text
只绑定本机回环地址的工作台 HTTP 服务。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_json_bytes`

- **定义**：`def _json_bytes(payload) -> bytes`
- **定义位置**：`platform/workbench/server.py:63`（[查看源码](../../../../../platform/workbench/server.py#L63)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bytes`；静态推断 `dumps()`
- **作用**：内部辅助 json bytes（主要调用 `dumps`；返回 dumps()）
- **主要调用**：`dumps`


<a id="fn-1"></a>
### `_error_payload`

- **定义**：`def _error_payload(exc: PlatformError) -> tuple[int, dict]`
- **定义位置**：`platform/workbench/server.py:67`（[查看源码](../../../../../platform/workbench/server.py#L67)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `exc` | `PlatformError` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple[int, dict]`；静态推断 `tuple`
- **作用**：内部辅助 error payload（主要调用 `lower`、`to_dict`；返回 tuple）
- **主要调用**：`lower`、`to_dict`


<a id="fn-2"></a>
### `make_handler`

- **定义**：`def make_handler(app: WorkbenchApp)`
- **定义位置**：`platform/workbench/server.py:84`（[查看源码](../../../../../platform/workbench/server.py#L84)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `app` | `WorkbenchApp` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 Handler`
- **作用**：给 WorkbenchApp 造一个 HTTP 处理器类。

<details><summary>docstring / 说明原文</summary>

```text
给 WorkbenchApp 造一个 HTTP 处理器类。
```
</details>


<a id="fn-3"></a>
### `make_handler.<locals>.Handler.log_message`

- **定义**：`def log_message(self, fmt, *args)`
- **定义位置**：`platform/workbench/server.py:91`（[查看源码](../../../../../platform/workbench/server.py#L91)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fmt` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log message


<a id="fn-4"></a>
### `make_handler.<locals>.Handler._send_bytes`

- **定义**：`def _send_bytes(self, status: int, body: bytes, content_type: str, extra_headers: dict | None = None) -> None`
- **定义位置**：`platform/workbench/server.py:95`（[查看源码](../../../../../platform/workbench/server.py#L95)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `status` | `int` | — | 位置参数 | 是 | — |
  | `body` | `bytes` | — | 位置参数 | 是 | — |
  | `content_type` | `str` | — | 位置参数 | 是 | — |
  | `extra_headers` | `dict \| None` | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 send bytes（主要调用 `send_response`、`send_header`、`str`、`len`）
- **主要调用**：`send_response`、`send_header`、`str`、`len`、`end_headers`、`write`


<a id="fn-5"></a>
### `make_handler.<locals>.Handler._send_json`

- **定义**：`def _send_json(self, status: int, payload) -> None`
- **定义位置**：`platform/workbench/server.py:119`（[查看源码](../../../../../platform/workbench/server.py#L119)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `status` | `int` | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 send json（主要调用 `_send_bytes`、`_json_bytes`）
- **主要调用**：`_send_bytes`、`_json_bytes`


<a id="fn-6"></a>
### `make_handler.<locals>.Handler._send_file`

- **定义**：`def _send_file(self, path: Path, download_name: str | None = None) -> None`
- **定义位置**：`platform/workbench/server.py:122`（[查看源码](../../../../../platform/workbench/server.py#L122)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | `Path` | — | 位置参数 | 是 | — |
  | `download_name` | `str \| None` | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 send file（主要调用 `is_file`、`_send_json`、`read_bytes`、`get`）
- **主要调用**：`is_file`、`_send_json`、`read_bytes`、`get`、`lower`、`guess_type`、`str`、`replace`、`_send_bytes`


<a id="fn-7"></a>
### `make_handler.<locals>.Handler._host_allowed`

- **定义**：`def _host_allowed(self) -> bool`
- **定义位置**：`platform/workbench/server.py:133`（[查看源码](../../../../../platform/workbench/server.py#L133)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：防 DNS rebinding：Host 必须是本机回环地址加本服务端口。
- **主要调用**：`get`、`int`、`getattr`、`set`、`add`

<details><summary>docstring / 说明原文</summary>

```text
防 DNS rebinding：Host 必须是本机回环地址加本服务端口。
```
</details>


<a id="fn-8"></a>
### `make_handler.<locals>.Handler._int_query`

- **定义**：`def _int_query(query: dict, name: str, default: int) -> int`
- **定义位置**：`platform/workbench/server.py:146`（[查看源码](../../../../../platform/workbench/server.py#L146)）
- **种类与所属**：静态方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `query` | `dict` | — | 位置参数 | 是 | — |
  | `name` | `str` | — | 位置参数 | 是 | — |
  | `default` | `int` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `变量 default | int`
- **作用**：内部辅助 int query（主要调用 `get`、`int`、`PlatformError`；返回 变量 default/int）
- **主要调用**：`get`、`int`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-9"></a>
### `make_handler.<locals>.Handler._read_json`

- **定义**：`def _read_json(self, *, max_bytes: int = MAX_JSON_BODY)`
- **定义位置**：`platform/workbench/server.py:159`（[查看源码](../../../../../platform/workbench/server.py#L159)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `max_bytes` | `int` | `MAX_JSON_BODY` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 read json（主要调用 `int`、`get`、`read`、`loads`；返回 tuple）
- **主要调用**：`int`、`get`、`read`、`loads`、`decode`、`isinstance`


<a id="fn-10"></a>
### `make_handler.<locals>.Handler._query`

- **定义**：`def _query(self) -> dict`
- **定义位置**：`platform/workbench/server.py:181`（[查看源码](../../../../../platform/workbench/server.py#L181)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 query（主要调用 `urlparse`、`parse_qs`；返回 dict）
- **主要调用**：`urlparse`、`parse_qs`


<a id="fn-11"></a>
### `make_handler.<locals>.Handler.do_GET`

- **定义**：`def do_GET(self)`
- **定义位置**：`platform/workbench/server.py:186`（[查看源码](../../../../../platform/workbench/server.py#L186)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 GET（主要调用 `_host_allowed`、`_send_json`、`_do_get`、`_error_payload`）
- **主要调用**：`_host_allowed`、`_send_json`、`_do_get`、`_error_payload`、`print_exc`、`str`


<a id="fn-12"></a>
### `make_handler.<locals>.Handler._do_get`

- **定义**：`def _do_get(self)`
- **定义位置**：`platform/workbench/server.py:205`（[查看源码](../../../../../platform/workbench/server.py#L205)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 do get（主要调用 `urlparse`、`_query`、`_stream_events`、`_send_json`）
- **主要调用**：`urlparse`、`_query`、`_stream_events`、`_send_json`、`strftime`、`str`、`_send_file`、`startswith`、`len`、`_safe_static`、`get_bootstrap`、`list_workflows`


<a id="fn-13"></a>
### `make_handler.<locals>.Handler._stream_events`

- **定义**：`def _stream_events(self, query: dict) -> None`
- **定义位置**：`platform/workbench/server.py:389`（[查看源码](../../../../../platform/workbench/server.py#L389)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `query` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 stream events（主要调用 `get`、`int`、`PlatformError`、`send_response`）
- **主要调用**：`get`、`int`、`PlatformError`、`send_response`、`send_header`、`end_headers`、`EventStore`、`write`、`flush`、`time`、`is_set`、`read_run`
- **可能抛出**：`PlatformError`


<a id="fn-14"></a>
### `make_handler.<locals>.Handler.do_POST`

- **定义**：`def do_POST(self)`
- **定义位置**：`platform/workbench/server.py:454`（[查看源码](../../../../../platform/workbench/server.py#L454)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 POST（主要调用 `_handle_write`）
- **主要调用**：`_handle_write`


<a id="fn-15"></a>
### `make_handler.<locals>.Handler.do_PUT`

- **定义**：`def do_PUT(self)`
- **定义位置**：`platform/workbench/server.py:457`（[查看源码](../../../../../platform/workbench/server.py#L457)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 PUT（主要调用 `_handle_write`）
- **主要调用**：`_handle_write`


<a id="fn-16"></a>
### `make_handler.<locals>.Handler.do_DELETE`

- **定义**：`def do_DELETE(self)`
- **定义位置**：`platform/workbench/server.py:460`（[查看源码](../../../../../platform/workbench/server.py#L460)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 DELETE（主要调用 `_handle_write`）
- **主要调用**：`_handle_write`


<a id="fn-17"></a>
### `make_handler.<locals>.Handler._handle_write`

- **定义**：`def _handle_write(self, method: str)`
- **定义位置**：`platform/workbench/server.py:463`（[查看源码](../../../../../platform/workbench/server.py#L463)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 handle write（主要调用 `_do_write`、`_error_payload`、`_send_json`、`print_exc`）
- **主要调用**：`_do_write`、`_error_payload`、`_send_json`、`print_exc`、`str`


<a id="fn-18"></a>
### `make_handler.<locals>.Handler._do_write`

- **定义**：`def _do_write(self, method: str)`
- **定义位置**：`platform/workbench/server.py:476`（[查看源码](../../../../../platform/workbench/server.py#L476)）
- **种类与所属**：方法，属于类 `make_handler.<locals>.Handler`（[make_handler.<locals>.Handler](server.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 do write（主要调用 `_host_allowed`、`_send_json`、`urlparse`、`rstrip`）
- **主要调用**：`_host_allowed`、`_send_json`、`urlparse`、`rstrip`、`_query`、`get`、`_read_json`、`create_workflow`、`startswith`、`unquote`、`path[len`、`len`


<a id="fn-19"></a>
### `_safe_static`

- **定义**：`def _safe_static(rel: str) -> str`
- **定义位置**：`platform/workbench/server.py:636`（[查看源码](../../../../../platform/workbench/server.py#L636)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 normalized`
- **作用**：内部辅助 safe static（主要调用 `unquote`、`replace`、`startswith`、`split`；返回 变量 normalized）
- **主要调用**：`unquote`、`replace`、`startswith`、`split`、`ValueError`
- **可能抛出**：`ValueError`


<a id="fn-20"></a>
### `WorkbenchServer.__init__`

- **定义**：`def __init__(self, app: WorkbenchApp, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT)`
- **定义位置**：`platform/workbench/server.py:647`（[查看源码](../../../../../platform/workbench/server.py#L647)）
- **种类与所属**：方法，属于类 `WorkbenchServer`（[WorkbenchServer](server.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `app` | `WorkbenchApp` | — | 位置参数 | 是 | — |
  | `host` | `str` | `DEFAULT_HOST` | 位置参数 | 否 | — |
  | `port` | `int` | `DEFAULT_PORT` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `WorkbenchServer` 实例
- **主要调用**：`PlatformError`、`int`、`make_handler`、`_ThreadingHTTPServer`
- **可能抛出**：`PlatformError`


<a id="fn-21"></a>
### `WorkbenchServer.server_address`

- **定义**：`def server_address(self)`
- **定义位置**：`platform/workbench/server.py:662`（[查看源码](../../../../../platform/workbench/server.py#L662)）
- **种类与所属**：属性，属于类 `WorkbenchServer`（[WorkbenchServer](server.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 self._httpd.server_address`
- **作用**：方法 server address（返回 属性 self._httpd.server_address）


<a id="fn-22"></a>
### `WorkbenchServer.url`

- **定义**：`def url(self) -> str`
- **定义位置**：`platform/workbench/server.py:666`（[查看源码](../../../../../platform/workbench/server.py#L666)）
- **种类与所属**：属性，属于类 `WorkbenchServer`（[WorkbenchServer](server.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：方法 url（返回 表达式）


<a id="fn-23"></a>
### `WorkbenchServer.serve_forever`

- **定义**：`def serve_forever(self) -> None`
- **定义位置**：`platform/workbench/server.py:669`（[查看源码](../../../../../platform/workbench/server.py#L669)）
- **种类与所属**：方法，属于类 `WorkbenchServer`（[WorkbenchServer](server.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：方法 serve forever（主要调用 `serve_forever`、`set`）
- **主要调用**：`serve_forever`、`set`


<a id="fn-24"></a>
### `WorkbenchServer.shutdown`

- **定义**：`def shutdown(self) -> None`
- **定义位置**：`platform/workbench/server.py:675`（[查看源码](../../../../../platform/workbench/server.py#L675)）
- **种类与所属**：方法，属于类 `WorkbenchServer`（[WorkbenchServer](server.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：方法 shutdown（主要调用 `set`、`shutdown`）
- **主要调用**：`set`、`shutdown`


<a id="fn-25"></a>
### `WorkbenchServer.server_close`

- **定义**：`def server_close(self) -> None`
- **定义位置**：`platform/workbench/server.py:682`（[查看源码](../../../../../platform/workbench/server.py#L682)）
- **种类与所属**：方法，属于类 `WorkbenchServer`（[WorkbenchServer](server.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：方法 server close（主要调用 `server_close`）
- **主要调用**：`server_close`


<a id="fn-26"></a>
### `WorkbenchServer.start_background`

- **定义**：`def start_background(self) -> threading.Thread`
- **定义位置**：`platform/workbench/server.py:688`（[查看源码](../../../../../platform/workbench/server.py#L688)）
- **种类与所属**：方法，属于类 `WorkbenchServer`（[WorkbenchServer](server.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `threading.Thread`；静态推断 `变量 thread`
- **作用**：启动 background（主要调用 `Thread`、`start`；返回 变量 thread）
- **主要调用**：`Thread`、`start`


<a id="fn-27"></a>
### `run_server`

- **定义**：`def run_server(*, workspace = None, data_dir = None, profiles_dir = None, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT, open_browser: bool = False) -> int`
- **定义位置**：`platform/workbench/server.py:694`（[查看源码](../../../../../platform/workbench/server.py#L694)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `workspace` | — | `None` | 仅关键字参数 | 否 | — |
  | `data_dir` | — | `None` | 仅关键字参数 | 否 | — |
  | `profiles_dir` | — | `None` | 仅关键字参数 | 否 | — |
  | `host` | `str` | `DEFAULT_HOST` | 仅关键字参数 | 否 | — |
  | `port` | `int` | `DEFAULT_PORT` | 仅关键字参数 | 否 | — |
  | `open_browser` | `bool` | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：运行 server（主要调用 `WorkbenchApp`、`WorkbenchServer`、`print`、`open`；返回 int）
- **主要调用**：`WorkbenchApp`、`WorkbenchServer`、`print`、`open`、`serve_forever`、`shutdown`、`server_close`


<a id="fn-28"></a>
### `main`

- **定义**：`def main(argv = None) -> int`
- **定义位置**：`platform/workbench/server.py:720`（[查看源码](../../../../../platform/workbench/server.py#L720)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `int`；静态推断 `run_server()`
- **作用**：函数 main（主要调用 `ArgumentParser`、`add_argument`、`parse_args`、`run_server`；返回 run_server()）
- **主要调用**：`ArgumentParser`、`add_argument`、`parse_args`、`run_server`
