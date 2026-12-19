# `platform/host/proc.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/host/proc.py) · 行数 391 · 类 3 · 函数/方法 20

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/proc.py`
- **语言/类型**：python
- **行数**：391
- **模块用途**：进程宿主：显式 cwd 与 env、参数数组启动、stdout/stderr 并发读、四类超时、

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
进程宿主：显式 cwd 与 env、参数数组启动、stdout/stderr 并发读、四类超时、
取消与进程组终止、退出码与信号记录。

按 M2 架构契约第 7 节实现，只用 Python 3.13 标准库：

- 子进程用 subprocess.Popen(start_new_session=True) 起，参数数组直接传，不拼 shell。
- stdout 与 stderr 各一个读线程，避免管道写满造成假死。
- stdout 按行读 JSON 帧；非 JSON 行算协议错误，不进 frames。
- 单帧超过 max_frame_bytes 视为协议错误，不解析。
- 进程退出后往 frames 队列放一个哨兵 SENTINEL，唤醒所有等待中的消费者。
- 四类超时分别计时：start_timeout / first_event_timeout / idle_timeout / total_timeout。
  ProcHost 只提供计时依据与退出信息（timeout_kind），不抛 PlatformError；
  调用方（Peer、AcpSession）据此转成 PlatformError(TIMEOUT)。
```
</details>

## 依赖导入

`collections`、`json`、`os`、`queue`、`signal`、`subprocess`、`threading`、`time`、`dataclasses`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `SENTINEL` | — | `_Sentinel()` | 42 |
| `EOF_SENTINEL` | — | `SENTINEL` | 43 |
| `PROTOCOL_ERROR_MAX_CHARS` | — | `2000` | 46 |
| `STDERR_TAIL_LINES` | — | `500` | 49 |

## 类与继承

<a id="cls-0"></a>
### `_Sentinel`

- **定义位置**：`platform/host/proc.py:29`（[查看源码](../../../../../platform/host/proc.py#L29)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/proc.py`](proc.py.md)
- **作用**：frames 队列的结束哨兵类型。
- **类属性/常量**：`__slots__` = `()`
- **方法**（2）：`__repr__`、`__bool__`

<details><summary>docstring / 说明原文</summary>

```text
frames 队列的结束哨兵类型。
```
</details>


<a id="cls-1"></a>
### `ProcExit`

- **定义位置**：`platform/host/proc.py:53`（[查看源码](../../../../../platform/host/proc.py#L53)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/host/proc.py`](proc.py.md)
- **作用**：进程退出信息。reason 取 exited / terminated / killed。
- **类属性/常量**：`code` = `int | None`、`signal` = `str | None`、`reason` = `str`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
进程退出信息。reason 取 exited / terminated / killed。
```
</details>


<a id="cls-2"></a>
### `ProcHost`

- **定义位置**：`platform/host/proc.py:61`（[查看源码](../../../../../platform/host/proc.py#L61)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/proc.py`](proc.py.md)
- **作用**：托管一个 harness 子进程，读它的 stdout 帧与 stderr，管控超时与终止。
- **方法**（18）：`__init__`、`start`、`send`、`_read_stdout`、`_handle_stdout_line`、`_record_protocol_error`、`_read_stderr`、`_wait_process`、`_build_exit`、`_maybe_sentinel`、`exited`、`wait_exit`、`_signal_group`、`terminate`、`close`、`_close_pipes`、`_watch_timeouts`、`_check_timeouts`

<details><summary>docstring / 说明原文</summary>

```text
托管一个 harness 子进程，读它的 stdout 帧与 stderr，管控超时与终止。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_Sentinel.__repr__`

- **定义**：`def __repr__(self) -> str`
- **定义位置**：`platform/host/proc.py:34`（[查看源码](../../../../../platform/host/proc.py#L34)）
- **种类与所属**：方法，属于类 `_Sentinel`（[_Sentinel](proc.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str`
- **作用**：内部辅助 repr（返回 str）


<a id="fn-1"></a>
### `_Sentinel.__bool__`

- **定义**：`def __bool__(self) -> bool`
- **定义位置**：`platform/host/proc.py:37`（[查看源码](../../../../../platform/host/proc.py#L37)）
- **种类与所属**：方法，属于类 `_Sentinel`（[_Sentinel](proc.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：内部辅助 bool（返回 bool）


<a id="fn-2"></a>
### `ProcHost.__init__`

- **定义**：`def __init__(self, argv, *, cwd, env, start_timeout = 30.0, first_event_timeout = 30.0, idle_timeout = 120.0, total_timeout = 900.0, max_frame_bytes = 8 * 1024 * 1024, on_frame = None, on_stderr = None)`
- **定义位置**：`platform/host/proc.py:64`（[查看源码](../../../../../platform/host/proc.py#L64)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `argv` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `cwd` | — | — | 仅关键字参数 | 是 | — |
  | `env` | — | — | 仅关键字参数 | 是 | — |
  | `start_timeout` | — | `30.0` | 仅关键字参数 | 否 | — |
  | `first_event_timeout` | — | `30.0` | 仅关键字参数 | 否 | — |
  | `idle_timeout` | — | `120.0` | 仅关键字参数 | 否 | — |
  | `total_timeout` | — | `900.0` | 仅关键字参数 | 否 | — |
  | `max_frame_bytes` | — | `8 * 1024 * 1024` | 仅关键字参数 | 否 | — |
  | `on_frame` | — | `None` | 仅关键字参数 | 否 | — |
  | `on_stderr` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `ProcHost` 实例
- **主要调用**：`list`、`fspath`、`dict`、`float`、`int`、`Queue`、`deque`、`RLock`、`Event`


<a id="fn-3"></a>
### `ProcHost.start`

- **定义**：`def start(self) -> None`
- **定义位置**：`platform/host/proc.py:110`（[查看源码](../../../../../platform/host/proc.py#L110)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：起子进程，并拉起读 stdout、读 stderr、等退出、盯超时四个线程。
- **主要调用**：`RuntimeError`、`Popen`、`dict`、`monotonic`、`Thread`、`start`
- **可能抛出**：`RuntimeError`

<details><summary>docstring / 说明原文</summary>

```text
起子进程，并拉起读 stdout、读 stderr、等退出、盯超时四个线程。
```
</details>


<a id="fn-4"></a>
### `ProcHost.send`

- **定义**：`def send(self, obj: dict) -> None`
- **定义位置**：`platform/host/proc.py:137`（[查看源码](../../../../../platform/host/proc.py#L137)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `obj` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：写一行 JSON 并 flush。
- **主要调用**：`RuntimeError`、`dumps`、`write`、`flush`
- **可能抛出**：`RuntimeError`

<details><summary>docstring / 说明原文</summary>

```text
写一行 JSON 并 flush。
```
</details>


<a id="fn-5"></a>
### `ProcHost._read_stdout`

- **定义**：`def _read_stdout(self) -> None`
- **定义位置**：`platform/host/proc.py:149`（[查看源码](../../../../../platform/host/proc.py#L149)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 read stdout（主要调用 `readline`、`_handle_stdout_line`、`_maybe_sentinel`）
- **主要调用**：`readline`、`_handle_stdout_line`、`_maybe_sentinel`


<a id="fn-6"></a>
### `ProcHost._handle_stdout_line`

- **定义**：`def _handle_stdout_line(self, raw: bytes) -> None`
- **定义位置**：`platform/host/proc.py:163`（[查看源码](../../../../../platform/host/proc.py#L163)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `raw` | `bytes` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 handle stdout line（主要调用 `monotonic`、`len`、`decode`、`_record_protocol_error`）
- **主要调用**：`monotonic`、`len`、`decode`、`_record_protocol_error`、`repr`、`strip`、`loads`、`isinstance`、`get`、`put`、`on_frame`


<a id="fn-7"></a>
### `ProcHost._record_protocol_error`

- **定义**：`def _record_protocol_error(self, text: str) -> None`
- **定义位置**：`platform/host/proc.py:204`（[查看源码](../../../../../platform/host/proc.py#L204)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 record protocol error（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-8"></a>
### `ProcHost._read_stderr`

- **定义**：`def _read_stderr(self) -> None`
- **定义位置**：`platform/host/proc.py:208`（[查看源码](../../../../../platform/host/proc.py#L208)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 read stderr（主要调用 `readline`、`decode`、`append`、`on_stderr`）
- **主要调用**：`readline`、`decode`、`append`、`on_stderr`


<a id="fn-9"></a>
### `ProcHost._wait_process`

- **定义**：`def _wait_process(self) -> None`
- **定义位置**：`platform/host/proc.py:229`（[查看源码](../../../../../platform/host/proc.py#L229)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 wait process（主要调用 `wait`、`_build_exit`、`set`、`join`）
- **主要调用**：`wait`、`_build_exit`、`set`、`join`、`is_alive`、`close`、`_close_pipes`、`_maybe_sentinel`


<a id="fn-10"></a>
### `ProcHost._build_exit`

- **定义**：`def _build_exit(self, code: int | None) -> ProcExit`
- **定义位置**：`platform/host/proc.py:251`（[查看源码](../../../../../platform/host/proc.py#L251)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `code` | `int \| None` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `ProcExit`；静态推断 `ProcExit()`
- **作用**：内部辅助 build exit（主要调用 `ProcExit`、`Signals`、`int`；返回 ProcExit()）
- **主要调用**：`ProcExit`、`Signals`、`int`


<a id="fn-11"></a>
### `ProcHost._maybe_sentinel`

- **定义**：`def _maybe_sentinel(self) -> None`
- **定义位置**：`platform/host/proc.py:266`（[查看源码](../../../../../platform/host/proc.py#L266)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 maybe sentinel（主要调用 `put`）
- **主要调用**：`put`


<a id="fn-12"></a>
### `ProcHost.exited`

- **定义**：`def exited(self) -> bool`
- **定义位置**：`platform/host/proc.py:274`（[查看源码](../../../../../platform/host/proc.py#L274)）
- **种类与所属**：属性，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：进程是否已经退出。

<details><summary>docstring / 说明原文</summary>

```text
进程是否已经退出。
```
</details>


<a id="fn-13"></a>
### `ProcHost.wait_exit`

- **定义**：`def wait_exit(self, timeout = None) -> ProcExit`
- **定义位置**：`platform/host/proc.py:278`（[查看源码](../../../../../platform/host/proc.py#L278)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `ProcExit`；静态推断 `属性 self.exit`
- **作用**：等进程退出并返回退出信息；超时抛内置 TimeoutError，由调用方转 PlatformError(TIMEOUT)。
- **主要调用**：`wait`、`TimeoutError`
- **可能抛出**：`TimeoutError`

<details><summary>docstring / 说明原文</summary>

```text
等进程退出并返回退出信息；超时抛内置 TimeoutError，由调用方转 PlatformError(TIMEOUT)。
```
</details>


<a id="fn-14"></a>
### `ProcHost._signal_group`

- **定义**：`def _signal_group(self, sig: int) -> None`
- **定义位置**：`platform/host/proc.py:290`（[查看源码](../../../../../platform/host/proc.py#L290)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `sig` | `int` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 signal group（主要调用 `poll`、`killpg`、`getpgid`、`send_signal`）
- **主要调用**：`poll`、`killpg`、`getpgid`、`send_signal`


<a id="fn-15"></a>
### `ProcHost.terminate`

- **定义**：`def terminate(self, *, grace = 5.0) -> ProcExit`
- **定义位置**：`platform/host/proc.py:302`（[查看源码](../../../../../platform/host/proc.py#L302)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `grace` | — | `5.0` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `ProcExit`；静态推断 `属性 self.exit | ProcExit()`
- **作用**：先 SIGTERM 整个进程组，超时后 SIGKILL。
- **主要调用**：`ProcExit`、`_signal_group`、`wait`

<details><summary>docstring / 说明原文</summary>

```text
先 SIGTERM 整个进程组，超时后 SIGKILL。
```
</details>


<a id="fn-16"></a>
### `ProcHost.close`

- **定义**：`def close(self) -> ProcExit`
- **定义位置**：`platform/host/proc.py:321`（[查看源码](../../../../../platform/host/proc.py#L321)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `ProcExit`；静态推断 `属性 self.exit | 变量 result`
- **作用**：幂等；没退出先 terminate。
- **主要调用**：`_close_pipes`、`terminate`

<details><summary>docstring / 说明原文</summary>

```text
幂等；没退出先 terminate。
```
</details>


<a id="fn-17"></a>
### `ProcHost._close_pipes`

- **定义**：`def _close_pipes(self) -> None`
- **定义位置**：`platform/host/proc.py:331`（[查看源码](../../../../../platform/host/proc.py#L331)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：收掉子进程的三个管道，避免文件描述符泄漏。
- **主要调用**：`close`

<details><summary>docstring / 说明原文</summary>

```text
收掉子进程的三个管道，避免文件描述符泄漏。
```
</details>


<a id="fn-18"></a>
### `ProcHost._watch_timeouts`

- **定义**：`def _watch_timeouts(self) -> None`
- **定义位置**：`platform/host/proc.py:349`（[查看源码](../../../../../platform/host/proc.py#L349)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 watch timeouts（主要调用 `wait`、`_check_timeouts`）
- **主要调用**：`wait`、`_check_timeouts`


<a id="fn-19"></a>
### `ProcHost._check_timeouts`

- **定义**：`def _check_timeouts(self) -> None`
- **定义位置**：`platform/host/proc.py:356`（[查看源码](../../../../../platform/host/proc.py#L356)）
- **种类与所属**：方法，属于类 `ProcHost`（[ProcHost](proc.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 check timeouts（主要调用 `monotonic`、`append`、`min`、`terminate`）
- **主要调用**：`monotonic`、`append`、`min`、`terminate`
