# `platform/sync/transport.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/sync/transport.py) · 行数 144 · 类 4 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/sync/transport.py`
- **语言/类型**：python
- **行数**：144
- **模块用途**：Model Cafe HTTP 传输（契约第 8.3 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe HTTP 传输（契约第 8.3 节）。

只用标准库：urllib.request、json。零依赖。

错误口径：
- socket.timeout / TimeoutError → TransportTimeout；
- URLError 且 reason 是 timeout → TransportTimeout；
- 其它网络错误（连接被拒、连接重置等）→ TransportError；
- HTTP 4xx/5xx → TransportError，带状态码与响应体摘要。

token 只出现在请求体里。任何异常消息、异常附带字段都不含 token。
TransportTimeout 是 TransportError 的子类，调用方要用 except TransportError
兜住时不会漏掉超时。
```
</details>

## 依赖导入

`__future__`、`json`、`socket`、`urllib.error`、`urllib.parse`、`urllib.request`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `MAX_ERROR_BODY` | — | `2000` | 27 |
| `REDACTED` | — | `'***'` | 28 |
| `_OPENER` | — | `urllib.request.build_opener(_NoRedirectHandler())` | 55 |

## 类与继承

<a id="cls-0"></a>
### `TransportError`

- **定义位置**：`platform/sync/transport.py:31`（[查看源码](../../../../../platform/sync/transport.py#L31)）
- **继承自**：`Exception`
- **所属文件**：[`platform/sync/transport.py`](transport.py.md)
- **作用**：传输层错误。
- **方法**（1）：`__init__`

<details><summary>docstring / 说明原文</summary>

```text
传输层错误。

status：HTTP 状态码；纯网络错误没有状态码（None）。
body：服务端响应体摘要（截断过，且已把 token 换成 ***）。
```
</details>


<a id="cls-1"></a>
### `TransportTimeout`

- **定义位置**：`platform/sync/transport.py:44`（[查看源码](../../../../../platform/sync/transport.py#L44)）
- **继承自**：`TransportError`（[TransportError](transport.py.md#cls-0)）
- **所属文件**：[`platform/sync/transport.py`](transport.py.md)
- **作用**：超时。单独一个类是为了让调用方能区分「超时」和「其它网络错误」。
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
超时。单独一个类是为了让调用方能区分「超时」和「其它网络错误」。
```
</details>


<a id="cls-2"></a>
### `_NoRedirectHandler`

- **定义位置**：`platform/sync/transport.py:48`（[查看源码](../../../../../platform/sync/transport.py#L48)）
- **继承自**：`urllib.request.HTTPRedirectHandler`
- **所属文件**：[`platform/sync/transport.py`](transport.py.md)
- **作用**：禁止自动跟随重定向：token 在请求体里，不能被 307/308 带去别的主机。
- **方法**（1）：`redirect_request`

<details><summary>docstring / 说明原文</summary>

```text
禁止自动跟随重定向：token 在请求体里，不能被 307/308 带去别的主机。
```
</details>


<a id="cls-3"></a>
### `HttpTransport`

- **定义位置**：`platform/sync/transport.py:58`（[查看源码](../../../../../platform/sync/transport.py#L58)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/sync/transport.py`](transport.py.md)
- **作用**：Model Cafe 的 HTTP 客户端。
- **方法**（4）：`__init__`、`_url`、`_safe_text`、`post`

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe 的 HTTP 客户端。

只用标准库 urllib.request。构造参数固定：base_url、token、timeout。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `TransportError.__init__`

- **定义**：`def __init__(self, message, *, status = None, body = None)`
- **定义位置**：`platform/sync/transport.py:38`（[查看源码](../../../../../platform/sync/transport.py#L38)）
- **种类与所属**：方法，属于类 `TransportError`（[TransportError](transport.py.md#cls-0)）；类基类：`Exception`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `status` | — | `None` | 仅关键字参数 | 否 | — |
  | `body` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `TransportError` 实例
- **主要调用**：`super`


<a id="fn-1"></a>
### `_NoRedirectHandler.redirect_request`

- **定义**：`def redirect_request(self, req, fp, code, msg, headers, newurl)`
- **定义位置**：`platform/sync/transport.py:51`（[查看源码](../../../../../platform/sync/transport.py#L51)）
- **种类与所属**：方法，属于类 `_NoRedirectHandler`（[_NoRedirectHandler](transport.py.md#cls-2)）；类基类：`urllib.request.HTTPRedirectHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `req` | — | — | 位置参数 | 是 | — |
  | `fp` | — | — | 位置参数 | 是 | — |
  | `code` | — | — | 位置参数 | 是 | — |
  | `msg` | — | — | 位置参数 | 是 | — |
  | `headers` | — | — | 位置参数 | 是 | — |
  | `newurl` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 redirect request


<a id="fn-2"></a>
### `HttpTransport.__init__`

- **定义**：`def __init__(self, base_url, token, *, timeout = 10.0)`
- **定义位置**：`platform/sync/transport.py:64`（[查看源码](../../../../../platform/sync/transport.py#L64)）
- **种类与所属**：方法，属于类 `HttpTransport`（[HttpTransport](transport.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `base_url` | — | — | 位置参数 | 是 | — |
  | `token` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `timeout` | — | `10.0` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `HttpTransport` 实例
- **主要调用**：`str`、`urlparse`、`ValueError`、`float`
- **可能抛出**：`ValueError`


<a id="fn-3"></a>
### `HttpTransport._url`

- **定义**：`def _url(self, path)`
- **定义位置**：`platform/sync/transport.py:74`（[查看源码](../../../../../platform/sync/transport.py#L74)）
- **种类与所属**：方法，属于类 `HttpTransport`（[HttpTransport](transport.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：内部辅助 url（主要调用 `str`、`startswith`；返回 表达式）
- **主要调用**：`str`、`startswith`


<a id="fn-4"></a>
### `HttpTransport._safe_text`

- **定义**：`def _safe_text(self, raw)`
- **定义位置**：`platform/sync/transport.py:80`（[查看源码](../../../../../platform/sync/transport.py#L80)）
- **种类与所属**：方法，属于类 `HttpTransport`（[HttpTransport](transport.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `raw` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 text`
- **作用**：把响应体转成可放进异常的文本：截断，并把 token 换成 ***。
- **主要调用**：`isinstance`、`bytes`、`str`、`replace`、`len`

<details><summary>docstring / 说明原文</summary>

```text
把响应体转成可放进异常的文本：截断，并把 token 换成 ***。
```
</details>


<a id="fn-5"></a>
### `HttpTransport.post`

- **定义**：`def post(self, path, body)`
- **定义位置**：`platform/sync/transport.py:94`（[查看源码](../../../../../platform/sync/transport.py#L94)）
- **种类与所属**：方法，属于类 `HttpTransport`（[HttpTransport](transport.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `body` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 parsed`
- **作用**：POST 一个 JSON 对象，返回解析后的 JSON 对象。
- **主要调用**：`isinstance`、`dict`、`dumps`、`Request`、`_url`、`open`、`read`、`TransportError`、`_safe_text`、`TransportTimeout`、`getattr`、`type`
- **可能抛出**：`TransportError`、`TransportTimeout`

<details><summary>docstring / 说明原文</summary>

```text
POST 一个 JSON 对象，返回解析后的 JSON 对象。

body 里可以自带 token；这里统一再写一次 token 字段（同一个值）。
成功返回 dict；失败抛 TransportTimeout 或 TransportError。
```
</details>
