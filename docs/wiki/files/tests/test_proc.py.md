# `tests/test_proc.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_proc.py) · 行数 504 · 类 3 · 函数/方法 27

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_proc.py`
- **语言/类型**：python
- **行数**：504
- **模块用途**：T3 进程宿主与 JSON-RPC 对端验收测试。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
T3 进程宿主与 JSON-RPC 对端验收测试。

运行：python3 tests/test_proc.py

假 harness 一律用 sys.executable 加 -c 加 argv 数组启动，不拼 shell；
所有运行产物都落在临时目录里。
```
</details>

## 依赖导入

`json`、`os`、`queue`、`sys`、`tempfile`、`threading`、`time`、`unittest`、`host.jsonrpc`、`host.proc`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 20 |
| `NL` | — | `chr(10)` | 27 |
| `SCRIPT_STDERR_FLOOD` | — | `'\\nimport sys, json\\nfor i in range(20000):\\n    sys.stderr.write("stderr line %d" % i +…` | 32 |
| `SCRIPT_NON_JSON` | — | `'\\nimport sys, json\\nsys.stdout.write("this is not a json frame" + chr(10))\\nsys.stdout.w…` | 51 |
| `SCRIPT_BIG_FRAME` | — | `'\\nimport sys\\nsys.stdout.write("x" * 200000 + chr(10))\\nsys.stdout.flush()\\nsys.exit(0)\\…` | 60 |
| `SCRIPT_PROCESS_GROUP` | — | `'\\nimport sys, os, json, time\\ntick = sys.argv[1]\\npid = os.fork()\\nif pid == 0:\\n    # 孙…` | 68 |
| `SCRIPT_EXIT_7` | — | `'\\nimport sys\\nsys.exit(7)\\n'` | 87 |
| `SCRIPT_SILENT` | — | `'\\nimport time\\ntime.sleep(120)\\n'` | 93 |
| `SCRIPT_NOTIFY_ONLY` | — | `'\\nimport sys, json, time\\nsys.stdout.write(json.dumps({"jsonrpc": "2.0", "method": "hell…` | 99 |
| `SCRIPT_PEER` | — | `'\\nimport sys, json\\n\\ndef send(obj):\\n    sys.stdout.write(json.dumps(obj) + chr(10))\\n…` | 107 |

## 类与继承

<a id="cls-0"></a>
### `HostTestCase`

- **定义位置**：`tests/test_proc.py:186`（[查看源码](../../../../tests/test_proc.py#L186)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_proc.py`](test_proc.py.md)
- **作用**：类 `HostTestCase`
- **方法**（3）：`setUp`、`tearDown`、`make_host`


<a id="cls-1"></a>
### `ProcHostTest`

- **定义位置**：`tests/test_proc.py:208`（[查看源码](../../../../tests/test_proc.py#L208)）
- **继承自**：`HostTestCase`（[HostTestCase](test_proc.py.md#cls-0)）
- **所属文件**：[`tests/test_proc.py`](test_proc.py.md)
- **作用**：类 `ProcHostTest`
- **方法**（6）：`test_start_send_and_frame_while_stderr_floods`、`test_non_json_line_goes_to_protocol_errors`、`test_oversized_frame_is_protocol_error`、`test_terminate_kills_whole_process_group`、`test_exit_code_and_sentinel`、`test_four_timeouts_are_measured`


<a id="cls-2"></a>
### `PeerTest`

- **定义位置**：`tests/test_proc.py:351`（[查看源码](../../../../tests/test_proc.py#L351)）
- **继承自**：`HostTestCase`（[HostTestCase](test_proc.py.md#cls-0)）
- **所属文件**：[`tests/test_proc.py`](test_proc.py.md)
- **作用**：类 `PeerTest`
- **方法**（12）：`setUp`、`on_notification`、`make_peer`、`test_request_returns_result`、`test_response_error_raises_platform_error_with_code`、`test_request_timeout_raises_timeout`、`test_process_exit_raises_process_lost`、`test_pending_request_raises_process_lost_when_process_dies`、`test_notification_goes_to_callback`、`test_reverse_request_handled_and_answered`、`test_reverse_request_exception_answers_internal_error`、`test_reverse_request_without_handler_answers_method_not_found`


## 函数与方法

<a id="fn-0"></a>
### `child_env`

- **定义**：`def child_env()`
- **定义位置**：`tests/test_proc.py:157`（[查看源码](../../../../tests/test_proc.py#L157)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：给子进程的显式 env。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
给子进程的显式 env。
```
</details>


<a id="fn-1"></a>
### `make_argv`

- **定义**：`def make_argv(script, *args)`
- **定义位置**：`tests/test_proc.py:167`（[查看源码](../../../../tests/test_proc.py#L167)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `script` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list`
- **作用**：参数数组启动，不拼 shell。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
参数数组启动，不拼 shell。
```
</details>


<a id="fn-2"></a>
### `drain`

- **定义**：`def drain(host, limit = 200, timeout = 10.0)`
- **定义位置**：`tests/test_proc.py:172`（[查看源码](../../../../tests/test_proc.py#L172)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `host` | — | — | 位置参数 | 是 | — |
  | `limit` | — | `200` | 位置参数 | 否 | — |
  | `timeout` | — | `10.0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：把 frames 队列里的东西取出来，遇到哨兵就停。
- **主要调用**：`len`、`get`、`append`

<details><summary>docstring / 说明原文</summary>

```text
把 frames 队列里的东西取出来，遇到哨兵就停。
```
</details>


<a id="fn-3"></a>
### `HostTestCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_proc.py:187`（[查看源码](../../../../tests/test_proc.py#L187)）
- **种类与所属**：方法，属于类 `HostTestCase`（[HostTestCase](test_proc.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `TemporaryDirectory`）
- **主要调用**：`TemporaryDirectory`


<a id="fn-4"></a>
### `HostTestCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_proc.py:192`（[查看源码](../../../../tests/test_proc.py#L192)）
- **种类与所属**：方法，属于类 `HostTestCase`（[HostTestCase](test_proc.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`cleanup`）
- **主要调用**：`close`、`cleanup`


<a id="fn-5"></a>
### `HostTestCase.make_host`

- **定义**：`def make_host(self, script, *args, **kwargs)`
- **定义位置**：`tests/test_proc.py:200`（[查看源码](../../../../tests/test_proc.py#L200)）
- **种类与所属**：方法，属于类 `HostTestCase`（[HostTestCase](test_proc.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `script` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 host`
- **作用**：构造 host（主要调用 `setdefault`、`child_env`、`ProcHost`、`make_argv`；返回 变量 host）
- **主要调用**：`setdefault`、`child_env`、`ProcHost`、`make_argv`、`append`


<a id="fn-6"></a>
### `ProcHostTest.test_start_send_and_frame_while_stderr_floods`

- **定义**：`def test_start_send_and_frame_while_stderr_floods(self)`
- **定义位置**：`tests/test_proc.py:209`（[查看源码](../../../../tests/test_proc.py#L209)）
- **种类与所属**：方法，属于类 `ProcHostTest`（[ProcHostTest](test_proc.py.md#cls-1)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：1. 启动、send、收到帧；狂写 stderr 不假死。
- **主要调用**：`make_host`、`start`、`send`、`get`、`fail`、`assertIsInstance`、`assertEqual`、`len`

<details><summary>docstring / 说明原文</summary>

```text
1. 启动、send、收到帧；狂写 stderr 不假死。
```
</details>


<a id="fn-7"></a>
### `ProcHostTest.test_non_json_line_goes_to_protocol_errors`

- **定义**：`def test_non_json_line_goes_to_protocol_errors(self)`
- **定义位置**：`tests/test_proc.py:227`（[查看源码](../../../../tests/test_proc.py#L227)）
- **种类与所属**：方法，属于类 `ProcHostTest`（[ProcHostTest](test_proc.py.md#cls-1)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：2. stdout 上的非 JSON 行进 protocol_errors，不进 frames。
- **主要调用**：`make_host`、`start`、`drain`、`isinstance`、`assertEqual`、`len`、`assertIn`、`assertTrue`、`assertLessEqual`

<details><summary>docstring / 说明原文</summary>

```text
2. stdout 上的非 JSON 行进 protocol_errors，不进 frames。
```
</details>


<a id="fn-8"></a>
### `ProcHostTest.test_oversized_frame_is_protocol_error`

- **定义**：`def test_oversized_frame_is_protocol_error(self)`
- **定义位置**：`tests/test_proc.py:241`（[查看源码](../../../../tests/test_proc.py#L241)）
- **种类与所属**：方法，属于类 `ProcHostTest`（[ProcHostTest](test_proc.py.md#cls-1)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：3. 超过 max_frame_bytes 的帧算协议错误，不解析、不进 frames。
- **主要调用**：`make_host`、`start`、`drain`、`assertEqual`、`isinstance`、`assertIn`、`len`、`assertLessEqual`

<details><summary>docstring / 说明原文</summary>

```text
3. 超过 max_frame_bytes 的帧算协议错误，不解析、不进 frames。
```
</details>


<a id="fn-9"></a>
### `ProcHostTest.test_terminate_kills_whole_process_group`

- **定义**：`def test_terminate_kills_whole_process_group(self)`
- **定义位置**：`tests/test_proc.py:253`（[查看源码](../../../../tests/test_proc.py#L253)）
- **种类与所属**：方法，属于类 `ProcHostTest`（[ProcHostTest](test_proc.py.md#cls-1)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：4. terminate 终止整个进程组（含孙进程），close 幂等。
- **主要调用**：`join`、`make_host`、`start`、`get`、`assertEqual`、`sleep`、`getsize`、`assertGreater`、`terminate`、`assertIsInstance`、`assertIn`、`assertTrue`

<details><summary>docstring / 说明原文</summary>

```text
4. terminate 终止整个进程组（含孙进程），close 幂等。
```
</details>


<a id="fn-10"></a>
### `ProcHostTest.test_exit_code_and_sentinel`

- **定义**：`def test_exit_code_and_sentinel(self)`
- **定义位置**：`tests/test_proc.py:304`（[查看源码](../../../../tests/test_proc.py#L304)）
- **种类与所属**：方法，属于类 `ProcHostTest`（[ProcHostTest](test_proc.py.md#cls-1)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：5. 进程自己退出后 frames 里有哨兵，wait_exit 返回退出码。
- **主要调用**：`make_host`、`start`、`wait_exit`、`assertEqual`、`assertIsNone`、`assertTrue`、`drain`、`assertIn`

<details><summary>docstring / 说明原文</summary>

```text
5. 进程自己退出后 frames 里有哨兵，wait_exit 返回退出码。
```
</details>


<a id="fn-11"></a>
### `ProcHostTest.test_four_timeouts_are_measured`

- **定义**：`def test_four_timeouts_are_measured(self)`
- **定义位置**：`tests/test_proc.py:318`（[查看源码](../../../../tests/test_proc.py#L318)）
- **种类与所属**：方法，属于类 `ProcHostTest`（[ProcHostTest](test_proc.py.md#cls-1)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：四类超时分别计时：start / first_event / idle。
- **主要调用**：`make_host`、`start`、`monotonic`、`sleep`、`assertEqual`、`wait_exit`

<details><summary>docstring / 说明原文</summary>

```text
四类超时分别计时：start / first_event / idle。
```
</details>


<a id="fn-12"></a>
### `PeerTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_proc.py:352`（[查看源码](../../../../tests/test_proc.py#L352)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：覆盖自 `HostTestCase.setUp`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `super`、`Event`）
- **主要调用**：`super`、`Event`


<a id="fn-13"></a>
### `PeerTest.on_notification`

- **定义**：`def on_notification(self, method, params, frame = None)`
- **定义位置**：`tests/test_proc.py:359`（[查看源码](../../../../tests/test_proc.py#L359)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `frame` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 on notification（主要调用 `append`、`set`）
- **主要调用**：`append`、`set`


<a id="fn-14"></a>
### `PeerTest.make_peer`

- **定义**：`def make_peer(self, **kwargs)`
- **定义位置**：`tests/test_proc.py:366`（[查看源码](../../../../tests/test_proc.py#L366)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：构造 peer（主要调用 `make_host`、`start`、`Peer`、`addCleanup`；返回 tuple）
- **主要调用**：`make_host`、`start`、`Peer`、`addCleanup`


<a id="fn-15"></a>
### `PeerTest.test_request_returns_result`

- **定义**：`def test_request_returns_result(self)`
- **定义位置**：`tests/test_proc.py:374`（[查看源码](../../../../tests/test_proc.py#L374)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：6. 正常请求返回 result。
- **主要调用**：`make_peer`、`request`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
6. 正常请求返回 result。
```
</details>


<a id="fn-16"></a>
### `PeerTest.test_response_error_raises_platform_error_with_code`

- **定义**：`def test_response_error_raises_platform_error_with_code(self)`
- **定义位置**：`tests/test_proc.py:380`（[查看源码](../../../../tests/test_proc.py#L380)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：6. 响应带 error 时抛 PlatformError，details 里有 code。
- **主要调用**：`make_peer`、`assertRaises`、`request`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
6. 响应带 error 时抛 PlatformError，details 里有 code。
```
</details>


<a id="fn-17"></a>
### `PeerTest.test_request_timeout_raises_timeout`

- **定义**：`def test_request_timeout_raises_timeout(self)`
- **定义位置**：`tests/test_proc.py:404`（[查看源码](../../../../tests/test_proc.py#L404)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：6. 请求超时抛 TIMEOUT。
- **主要调用**：`make_peer`、`monotonic`、`assertRaises`、`request`、`assertEqual`、`assertLess`

<details><summary>docstring / 说明原文</summary>

```text
6. 请求超时抛 TIMEOUT。
```
</details>


<a id="fn-18"></a>
### `PeerTest.test_process_exit_raises_process_lost`

- **定义**：`def test_process_exit_raises_process_lost(self)`
- **定义位置**：`tests/test_proc.py:413`（[查看源码](../../../../tests/test_proc.py#L413)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：6. 进程退出后抛 PROCESS_LOST。
- **主要调用**：`make_peer`、`notify`、`monotonic`、`sleep`、`assertTrue`、`assertRaises`、`request`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
6. 进程退出后抛 PROCESS_LOST。
```
</details>


<a id="fn-19"></a>
### `PeerTest.test_pending_request_raises_process_lost_when_process_dies`

- **定义**：`def test_pending_request_raises_process_lost_when_process_dies(self)`
- **定义位置**：`tests/test_proc.py:426`（[查看源码](../../../../tests/test_proc.py#L426)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：进程死掉时，在途请求也要失败成 PROCESS_LOST。
- **主要调用**：`make_peer`、`Thread`、`start`、`sleep`、`notify`、`join`、`assertIn`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
进程死掉时，在途请求也要失败成 PROCESS_LOST。
```
</details>


<a id="fn-20"></a>
### `PeerTest.test_pending_request_raises_process_lost_when_process_dies.<locals>.worker`

- **定义**：`def worker()`
- **定义位置**：`tests/test_proc.py:431`（[查看源码](../../../../tests/test_proc.py#L431)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 worker（主要调用 `request`）
- **主要调用**：`request`


<a id="fn-21"></a>
### `PeerTest.test_notification_goes_to_callback`

- **定义**：`def test_notification_goes_to_callback(self)`
- **定义位置**：`tests/test_proc.py:445`（[查看源码](../../../../tests/test_proc.py#L445)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：通知交给 on_notification。
- **主要调用**：`make_peer`、`notify`、`assertTrue`、`wait`、`assertIn`

<details><summary>docstring / 说明原文</summary>

```text
通知交给 on_notification。
```
</details>


<a id="fn-22"></a>
### `PeerTest.test_reverse_request_handled_and_answered`

- **定义**：`def test_reverse_request_handled_and_answered(self)`
- **定义位置**：`tests/test_proc.py:452`（[查看源码](../../../../tests/test_proc.py#L452)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：6. 反向请求交给 on_request，由它 respond。
- **主要调用**：`make_host`、`start`、`Peer`、`addCleanup`、`request`、`assertTrue`、`wait`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
6. 反向请求交给 on_request，由它 respond。
```
</details>


<a id="fn-23"></a>
### `PeerTest.test_reverse_request_handled_and_answered.<locals>.on_request`

- **定义**：`def on_request(method, params, rid)`
- **定义位置**：`tests/test_proc.py:456`（[查看源码](../../../../tests/test_proc.py#L456)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `rid` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 on request（主要调用 `respond`）
- **主要调用**：`respond`


<a id="fn-24"></a>
### `PeerTest.test_reverse_request_exception_answers_internal_error`

- **定义**：`def test_reverse_request_exception_answers_internal_error(self)`
- **定义位置**：`tests/test_proc.py:473`（[查看源码](../../../../tests/test_proc.py#L473)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：6. on_request 抛异常时对端收到 code 为 -32603 的 error。
- **主要调用**：`make_host`、`start`、`Peer`、`addCleanup`、`request`、`assertTrue`、`wait`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
6. on_request 抛异常时对端收到 code 为 -32603 的 error。
```
</details>


<a id="fn-25"></a>
### `PeerTest.test_reverse_request_exception_answers_internal_error.<locals>.on_request`

- **定义**：`def on_request(method, params, rid)`
- **定义位置**：`tests/test_proc.py:476`（[查看源码](../../../../tests/test_proc.py#L476)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `rid` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 on request（主要调用 `RuntimeError`）
- **主要调用**：`RuntimeError`
- **可能抛出**：`RuntimeError`


<a id="fn-26"></a>
### `PeerTest.test_reverse_request_without_handler_answers_method_not_found`

- **定义**：`def test_reverse_request_without_handler_answers_method_not_found(self)`
- **定义位置**：`tests/test_proc.py:490`（[查看源码](../../../../tests/test_proc.py#L490)）
- **种类与所属**：方法，属于类 `PeerTest`（[PeerTest](test_proc.py.md#cls-2)）；类基类：`HostTestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：没人接管反向请求时回 -32601，不能让对端挂住。
- **主要调用**：`make_host`、`start`、`Peer`、`addCleanup`、`request`、`assertTrue`、`wait`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
没人接管反向请求时回 -32601，不能让对端挂住。
```
</details>
