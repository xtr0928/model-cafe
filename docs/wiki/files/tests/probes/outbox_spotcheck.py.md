# `tests/probes/outbox_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/outbox_spotcheck.py) · 行数 255 · 类 1 · 函数/方法 7

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/outbox_spotcheck.py`
- **语言/类型**：python
- **行数**：255
- **模块用途**：M4-T4 独立抽查：Model Cafe outbox。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4-T4 独立抽查：Model Cafe outbox。

不采信子代理自己的测试；用我自己起的 stub 服务器验 M4 的第三条完成标志：
**同步超时不重复提交**。
运行：python3 tests/probes/outbox_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sqlite3`、`sys`、`tempfile`、`threading`、`time`、`http.server`、`core.events`、`sync.outbox`、`sync.transport`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 21 |
| `problems` | — | `[]` | 28 |
| `count` | — | `0` | 29 |
| `TOKEN` | — | `'tok_spotcheck_secret_value'` | 42 |
| `server` | — | `ThreadingHTTPServer(('127.0.0.1', 0), Stub)` | 123 |
| `port` | — | `server.server_address[1]` | 124 |
| `thread` | — | `threading.Thread(target=server.serve_forever, daemon=True)` | 125 |
| `BASE` | — | `'http://127.0.0.1:%d' % port` | 127 |
| `tmp` | — | `tempfile.mkdtemp(prefix='cafe-m4-outbox-')` | 129 |

## 类与继承

<a id="cls-0"></a>
### `Stub`

- **定义位置**：`tests/probes/outbox_spotcheck.py:45`（[查看源码](../../../../../tests/probes/outbox_spotcheck.py#L45)）
- **继承自**：`BaseHTTPRequestHandler`
- **所属文件**：[`tests/probes/outbox_spotcheck.py`](outbox_spotcheck.py.md)
- **作用**：类 `Stub`
- **类属性/常量**：`mode` = `'ok'`、`delay` = `2.0`、`writes` = `[]`、`gets` = `[]`、`store` = `[]`
- **方法**（3）：`log_message`、`_send`、`do_POST`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/outbox_spotcheck.py:32`（[查看源码](../../../../../tests/probes/outbox_spotcheck.py#L32)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `cond` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `print`、`append`）
- **主要调用**：`print`、`append`


<a id="fn-1"></a>
### `Stub.log_message`

- **定义**：`def log_message(self, fmt, *args)`
- **定义位置**：`tests/probes/outbox_spotcheck.py:52`（[查看源码](../../../../../tests/probes/outbox_spotcheck.py#L52)）
- **种类与所属**：方法，属于类 `Stub`（[Stub](outbox_spotcheck.py.md#cls-0)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fmt` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log message


<a id="fn-2"></a>
### `Stub._send`

- **定义**：`def _send(self, code, obj)`
- **定义位置**：`tests/probes/outbox_spotcheck.py:55`（[查看源码](../../../../../tests/probes/outbox_spotcheck.py#L55)）
- **种类与所属**：方法，属于类 `Stub`（[Stub](outbox_spotcheck.py.md#cls-0)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `code` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 send（主要调用 `dumps`、`send_response`、`send_header`、`str`）
- **主要调用**：`dumps`、`send_response`、`send_header`、`str`、`len`、`end_headers`、`write`


<a id="fn-3"></a>
### `Stub.do_POST`

- **定义**：`def do_POST(self)`
- **定义位置**：`tests/probes/outbox_spotcheck.py:66`（[查看源码](../../../../../tests/probes/outbox_spotcheck.py#L66)）
- **种类与所属**：方法，属于类 `Stub`（[Stub](outbox_spotcheck.py.md#cls-0)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 POST（主要调用 `int`、`get`、`read`、`loads`）
- **主要调用**：`int`、`get`、`read`、`loads`、`decode`、`endswith`、`append`、`_send`、`list`、`len`、`sleep`


<a id="fn-4"></a>
### `reset`

- **定义**：`def reset(mode, delay = 2.0)`
- **定义位置**：`tests/probes/outbox_spotcheck.py:115`（[查看源码](../../../../../tests/probes/outbox_spotcheck.py#L115)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mode` | — | — | 位置参数 | 是 | — |
  | `delay` | — | `2.0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 reset


<a id="fn-5"></a>
### `fresh`

- **定义**：`def fresh(tag)`
- **定义位置**：`tests/probes/outbox_spotcheck.py:131`（[查看源码](../../../../../tests/probes/outbox_spotcheck.py#L131)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tag` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 fresh（主要调用 `join`、`EventStore`、`Outbox`、`HttpTransport`；返回 tuple）
- **主要调用**：`join`、`EventStore`、`Outbox`、`HttpTransport`


<a id="fn-6"></a>
### `payload`

- **定义**：`def payload()`
- **定义位置**：`tests/probes/outbox_spotcheck.py:138`（[查看源码](../../../../../tests/probes/outbox_spotcheck.py#L138)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 payload（返回 dict）
