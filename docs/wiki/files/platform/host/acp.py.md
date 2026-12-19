# `platform/host/acp.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/host/acp.py) · 行数 1155 · 类 4 · 函数/方法 48

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/acp.py`
- **语言/类型**：python
- **行数**：1155
- **模块用途**：ACP 驱动：会话、事件落盘、原始帧日志区（契约第 9.1 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
ACP 驱动：会话、事件落盘、原始帧日志区（契约第 9.1 节）。

平台在 ACP 里是客户端（client），harness 是服务端（agent）：

- 发 initialize / session/new / session/prompt / session/cancel / session/set_mode；
- 收 session/update 通知，转成平台事件；
- 接管三类反向请求：session/request_permission、fs/read_text_file、
  fs/write_text_file。没接管的反向请求一律回 -32601，不让对端挂住。

线程约定（重要）：
EventStore 的 sqlite 连接只在创建它的线程里用（标准库默认 check_same_thread），
所以所有事件落盘都发生在调用方线程。Peer 的泵线程收到通知或反向请求时，
只把活儿塞进内部队列，由调用方线程在等待响应的间隙 drain 出来落盘。
反向请求的应答在泵线程里立刻发出去，绝不等待调用方线程，避免互相等死。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`inspect`、`json`、`os`、`queue`、`re`、`sys`、`threading`、`time`、`dataclasses`、`datetime`、`pathlib`、`core.errors`、`core.events`、`host.jsonrpc`、`host.proc`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_HERE` | — | `Path(__file__).resolve().parent` | 38 |
| `_PLATFORM_DIR` | — | `str(_HERE.parent)` | 39 |
| `__all__` | — | `['AcpSession', 'TurnResult', 'DEFAULT_TIMEOUTS', 'PERMISSION_METHOD', 'FS_READ_METHOD', '…` | 48 |
| `PERMISSION_METHOD` | — | `'session/request_permission'` | 60 |
| `FS_READ_METHOD` | — | `'fs/read_text_file'` | 61 |
| `FS_WRITE_METHOD` | — | `'fs/write_text_file'` | 62 |
| `CONFIG_ID_MODEL` | — | `'model'` | 66 |
| `DEFAULT_TIMEOUTS` | — | `{'start_timeout': 30.0, 'first_event_timeout': 30.0, 'idle_timeout': 300.0, 'total_timeou…` | 69 |
| `DENY_ALL` | — | `'deny_all'` | 81 |
| `_UNSAFE_COMPONENT_RE` | — | `re.compile('[^A-Za-z0-9._\\\\-]')` | 83 |

## 类与继承

<a id="cls-0"></a>
### `TurnResult`

- **定义位置**：`platform/host/acp.py:124`（[查看源码](../../../../../platform/host/acp.py#L124)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass`
- **所属文件**：[`platform/host/acp.py`](acp.py.md)
- **作用**：一轮提示词的结果。
- **类属性/常量**：`status` = `str`、`text` = `str`、`session_id` = `str`、`event_refs` = `list`、`usage` = `dict | None`、`error` = `dict | None`
- **方法**（1）：`to_dict`

<details><summary>docstring / 说明原文</summary>

```text
一轮提示词的结果。
```
</details>


<a id="cls-1"></a>
### `_FrameLog`

- **定义位置**：`platform/host/acp.py:145`（[查看源码](../../../../../platform/host/acp.py#L145)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/acp.py`](acp.py.md)
- **作用**：原始协议帧日志区：只追加，写盘前脱敏。
- **方法**（4）：`__init__`、`open`、`write`、`close`

<details><summary>docstring / 说明原文</summary>

```text
原始协议帧日志区：只追加，写盘前脱敏。
```
</details>


<a id="cls-2"></a>
### `_TracingHost`

- **定义位置**：`platform/host/acp.py:196`（[查看源码](../../../../../platform/host/acp.py#L196)）
- **继承自**：`ProcHost`（[ProcHost](proc.py.md#cls-2)）
- **所属文件**：[`platform/host/acp.py`](acp.py.md)
- **作用**：ProcHost 加一层出站帧记账。
- **方法**（2）：`__init__`、`send`

<details><summary>docstring / 说明原文</summary>

```text
ProcHost 加一层出站帧记账。
```
</details>


<a id="cls-3"></a>
### `AcpSession`

- **定义位置**：`platform/host/acp.py:212`（[查看源码](../../../../../platform/host/acp.py#L212)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/acp.py`](acp.py.md)
- **作用**：一个 harness 进程上的 ACP 会话。
- **方法**（37）：`__init__`、`frames_path`、`events_path`、`model_applied`、`start`、`close`、`prompt`、`cancel`、`set_mode`、`_config_option_items`、`_find_model_option`、`_current_model_value`、`_model_config_params`、`_apply_model`、`_apply_startup_config`、`_config_option_error`、`_on_request`、`_respond`、`_decide_permission`、`_normalize_decision`、`_read_text_file`、`_on_notification`、`_enqueue`、`_drain`、`_drain_until_quiet`、`_handle_update`、`_handle_permission`、`_request`、`_emit`、`_initialize_payload`、`_session_payload`、`_map_stop_reason`、`_joined_text`、`_on_outbound_frame`、`_on_inbound_frame`、`_log_process_exited`、`_wait_group_gone`

<details><summary>docstring / 说明原文</summary>

```text
一个 harness 进程上的 ACP 会话。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_safe_component`

- **定义**：`def _safe_component(name) -> str`
- **定义位置**：`platform/host/acp.py:86`（[查看源码](../../../../../platform/host/acp.py#L86)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 变量 safe`
- **作用**：把 run_id / attempt_id 变成安全的单层目录名。
- **主要调用**：`sub`、`str`

<details><summary>docstring / 说明原文</summary>

```text
把 run_id / attempt_id 变成安全的单层目录名。
```
</details>


<a id="fn-1"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/host/acp.py:96`（[查看源码](../../../../../platform/host/acp.py#L96)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `now()`
- **作用**：内部辅助 now iso（主要调用 `now`；返回 now()）
- **主要调用**：`now`


<a id="fn-2"></a>
### `_peer_error_text`

- **定义**：`def _peer_error_text(message, data) -> str`
- **定义位置**：`platform/host/acp.py:100`（[查看源码](../../../../../platform/host/acp.py#L100)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | — | — | 位置参数 | 是 | — |
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：把对端报错的正文拼成一段文本（给 classify_error 用）。
- **主要调用**：`isinstance`、`strip`、`append`、`get`、`dumps`、`join`

<details><summary>docstring / 说明原文</summary>

```text
把对端报错的正文拼成一段文本（给 classify_error 用）。

有些 harness 把正文塞在 error.data 里（例如 Kimi 的 data.details），
只看顶层 message 会漏掉额度／认证的关键词，所以两处都收。
```
</details>


<a id="fn-3"></a>
### `TurnResult.to_dict`

- **定义**：`def to_dict(self) -> dict`
- **定义位置**：`platform/host/acp.py:134`（[查看源码](../../../../../platform/host/acp.py#L134)）
- **种类与所属**：方法，属于类 `TurnResult`（[TurnResult](acp.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 to dict（主要调用 `list`；返回 dict）
- **主要调用**：`list`


<a id="fn-4"></a>
### `_FrameLog.__init__`

- **定义**：`def __init__(self, path)`
- **定义位置**：`platform/host/acp.py:148`（[查看源码](../../../../../platform/host/acp.py#L148)）
- **种类与所属**：方法，属于类 `_FrameLog`（[_FrameLog](acp.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_FrameLog` 实例
- **主要调用**：`Path`、`Lock`


<a id="fn-5"></a>
### `_FrameLog.open`

- **定义**：`def open(self)`
- **定义位置**：`platform/host/acp.py:154`（[查看源码](../../../../../platform/host/acp.py#L154)）
- **种类与所属**：方法，属于类 `_FrameLog`（[_FrameLog](acp.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 open（主要调用 `mkdir`、`chmod`、`open`、`str`）
- **主要调用**：`mkdir`、`chmod`、`open`、`str`、`fdopen`


<a id="fn-6"></a>
### `_FrameLog.write`

- **定义**：`def write(self, direction, frame)`
- **定义位置**：`platform/host/acp.py:169`（[查看源码](../../../../../platform/host/acp.py#L169)）
- **种类与所属**：方法，属于类 `_FrameLog`（[_FrameLog](acp.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `direction` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 write（主要调用 `_now_iso`、`redact`、`dumps`、`write`）
- **主要调用**：`_now_iso`、`redact`、`dumps`、`write`、`flush`


<a id="fn-7"></a>
### `_FrameLog.close`

- **定义**：`def close(self)`
- **定义位置**：`platform/host/acp.py:184`（[查看源码](../../../../../platform/host/acp.py#L184)）
- **种类与所属**：方法，属于类 `_FrameLog`（[_FrameLog](acp.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `flush`、`close`）
- **主要调用**：`flush`、`close`


<a id="fn-8"></a>
### `_TracingHost.__init__`

- **定义**：`def __init__(self, *args, on_send = None, **kwargs)`
- **定义位置**：`platform/host/acp.py:199`（[查看源码](../../../../../platform/host/acp.py#L199)）
- **种类与所属**：方法，属于类 `_TracingHost`（[_TracingHost](acp.py.md#cls-2)）；类基类：`ProcHost`
- **继承/覆盖**：覆盖自 `ProcHost.__init__`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `on_send` | — | `None` | 仅关键字参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_TracingHost` 实例
- **主要调用**：`super`


<a id="fn-9"></a>
### `_TracingHost.send`

- **定义**：`def send(self, obj)`
- **定义位置**：`platform/host/acp.py:203`（[查看源码](../../../../../platform/host/acp.py#L203)）
- **种类与所属**：方法，属于类 `_TracingHost`（[_TracingHost](acp.py.md#cls-2)）；类基类：`ProcHost`
- **继承/覆盖**：覆盖自 `ProcHost.send`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 send（主要调用 `_on_send`、`super`）
- **主要调用**：`_on_send`、`super`


<a id="fn-10"></a>
### `AcpSession.__init__`

- **定义**：`def __init__(self, *, harness, argv, cwd, env, dialect, events, run_id, stage_id = None, attempt_id, agent_id, mcp_servers = None, permission_policy = None, timeouts = None, model = None)`
- **定义位置**：`platform/host/acp.py:215`（[查看源码](../../../../../platform/host/acp.py#L215)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `harness` | — | — | 仅关键字参数 | 是 | — |
  | `argv` | — | — | 仅关键字参数 | 是 | — |
  | `cwd` | — | — | 仅关键字参数 | 是 | — |
  | `env` | — | — | 仅关键字参数 | 是 | — |
  | `dialect` | — | — | 仅关键字参数 | 是 | — |
  | `events` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `agent_id` | — | — | 仅关键字参数 | 是 | — |
  | `mcp_servers` | — | `None` | 仅关键字参数 | 否 | — |
  | `permission_policy` | — | `None` | 仅关键字参数 | 否 | — |
  | `timeouts` | — | `None` | 仅关键字参数 | 否 | — |
  | `model` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `AcpSession` 实例
- **主要调用**：`list`、`str`、`dict`、`update`、`isinstance`、`strip`、`Queue`、`Lock`


<a id="fn-11"></a>
### `AcpSession.frames_path`

- **定义**：`def frames_path(self) -> Path`
- **定义位置**：`platform/host/acp.py:286`（[查看源码](../../../../../platform/host/acp.py#L286)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `表达式`
- **作用**：原始帧日志路径：data_dir/runs/<run_id>/attempts/<attempt_id>/frames.jsonl。
- **主要调用**：`Path`、`mirror_path`、`_safe_component`

<details><summary>docstring / 说明原文</summary>

```text
原始帧日志路径：data_dir/runs/<run_id>/attempts/<attempt_id>/frames.jsonl。

目录从事件镜像的同一份 run 目录推出来，保证两者落在同一个 run 下。
```
</details>


<a id="fn-12"></a>
### `AcpSession.events_path`

- **定义**：`def events_path(self) -> Path`
- **定义位置**：`platform/host/acp.py:295`（[查看源码](../../../../../platform/host/acp.py#L295)）
- **种类与所属**：属性，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `Path`
- **作用**：本 run 的事件镜像路径。
- **主要调用**：`Path`、`mirror_path`

<details><summary>docstring / 说明原文</summary>

```text
本 run 的事件镜像路径。
```
</details>


<a id="fn-13"></a>
### `AcpSession.model_applied`

- **定义**：`def model_applied(self)`
- **定义位置**：`platform/host/acp.py:300`（[查看源码](../../../../../platform/host/acp.py#L300)）
- **种类与所属**：属性，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 self._model_applied`
- **作用**：实际生效的模型（M7-T6，只读）。

<details><summary>docstring / 说明原文</summary>

```text
实际生效的模型（M7-T6，只读）。

绑了模型：session/set_config_option 设成功、且对端回报的 currentValue
与请求值一致时的那个值。没绑模型：握手 configOptions 里的当前值
（取不到就是 None）。**取不到就是 None，不许拿请求值冒充。**
```
</details>


<a id="fn-14"></a>
### `AcpSession.start`

- **定义**：`def start(self) -> None`
- **定义位置**：`platform/host/acp.py:311`（[查看源码](../../../../../platform/host/acp.py#L311)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：起进程、initialize、session/new。
- **主要调用**：`PlatformError`、`_FrameLog`、`frames_path`、`open`、`_TracingHost`、`start`、`getpgid`、`_emit`、`list`、`Peer`、`_request`、`initialize_params`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
起进程、initialize、session/new。
```
</details>


<a id="fn-15"></a>
### `AcpSession.close`

- **定义**：`def close(self) -> None`
- **定义位置**：`platform/host/acp.py:401`（[查看源码](../../../../../platform/host/acp.py#L401)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：幂等关闭：终止整个进程组，确认进程组已退出。
- **主要调用**：`close`、`_wait_group_gone`、`_drain`、`_log_process_exited`

<details><summary>docstring / 说明原文</summary>

```text
幂等关闭：终止整个进程组，确认进程组已退出。
```
</details>


<a id="fn-16"></a>
### `AcpSession.prompt`

- **定义**：`def prompt(self, text) -> TurnResult`
- **定义位置**：`platform/host/acp.py:430`（[查看源码](../../../../../platform/host/acp.py#L430)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `TurnResult`；静态推断 `TurnResult()`
- **作用**：发一轮提示词，等结果，收集文本与事件。
- **主要调用**：`PlatformError`、`_drain`、`_emit`、`str`、`len`、`prompt_params`、`_request`、`to_dict`、`list`、`TurnResult`、`_joined_text`、`isinstance`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
发一轮提示词，等结果，收集文本与事件。
```
</details>


<a id="fn-17"></a>
### `AcpSession.cancel`

- **定义**：`def cancel(self) -> None`
- **定义位置**：`platform/host/acp.py:508`（[查看源码](../../../../../platform/host/acp.py#L508)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：请求中止当前轮。
- **主要调用**：`notify`、`cancel_params`

<details><summary>docstring / 说明原文</summary>

```text
请求中止当前轮。

TODO(未验证)：Kimi 上的 session/cancel 形状没实测过，
这里按 ACP 通用形状发通知（通知不等待响应，避免对端不回就挂住）。
```
</details>


<a id="fn-18"></a>
### `AcpSession.set_mode`

- **定义**：`def set_mode(self, mode) -> None`
- **定义位置**：`platform/host/acp.py:522`（[查看源码](../../../../../platform/host/acp.py#L522)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：切换会话模式。
- **主要调用**：`PlatformError`、`_request`、`set_mode_params`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
切换会话模式。

TODO(未验证)：Kimi 上的 session/set_mode 形状没实测过，
这里按 ACP 通用形状发请求。
```
</details>


<a id="fn-19"></a>
### `AcpSession._config_option_items`

- **定义**：`def _config_option_items(config_options)`
- **定义位置**：`platform/host/acp.py:543`（[查看源码](../../../../../platform/host/acp.py#L543)）
- **种类与所属**：静态方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `config_options` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器 | 变量 items | list`
- **作用**：把 configOptions 整成条目列表（list 或 dict 都认）。
- **主要调用**：`isinstance`、`items`、`dict`、`setdefault`、`append`

<details><summary>docstring / 说明原文</summary>

```text
把 configOptions 整成条目列表（list 或 dict 都认）。
```
</details>


<a id="fn-20"></a>
### `AcpSession._find_model_option`

- **定义**：`def _find_model_option(cls, config_options)`
- **定义位置**：`platform/host/acp.py:559`（[查看源码](../../../../../platform/host/acp.py#L559)）
- **种类与所属**：类方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `config_options` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 item | None`
- **作用**：找模型那个配置项（category == "model" 或 id == "model"）；没有就是 None。
- **主要调用**：`_config_option_items`、`get`、`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
找模型那个配置项（category == "model" 或 id == "model"）；没有就是 None。

实测形状（Kimi 2.10.0）：
    {"type": "select", "id": "model", "name": "Model", "category": "model",
     "currentValue": "kimi-code/k3.1-pro", "options": [...]}
```
</details>


<a id="fn-21"></a>
### `AcpSession._current_model_value`

- **定义**：`def _current_model_value(cls, config_options)`
- **定义位置**：`platform/host/acp.py:574`（[查看源码](../../../../../platform/host/acp.py#L574)）
- **种类与所属**：类方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `config_options` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | strip()`
- **作用**：模型配置项的当前值；取不到就是 None。
- **主要调用**：`_find_model_option`、`get`、`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
模型配置项的当前值；取不到就是 None。
```
</details>


<a id="fn-22"></a>
### `AcpSession._model_config_params`

- **定义**：`def _model_config_params(self, value)`
- **定义位置**：`platform/host/acp.py:585`（[查看源码](../../../../../platform/host/acp.py#L585)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `method()`
- **作用**：问 dialect 要 session/set_config_option 的参数形状。
- **主要调用**：`getattr`、`PlatformError`、`signature`、`list`、`values`、`any`、`sorted`、`method`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
问 dialect 要 session/set_config_option 的参数形状。

dialect 之间的签名不统一：基类与 Kimi 是
(session_id, config_id, value, type=None)，MCode 那份是
(session_id, mode=None)（只管 permissionMode，不是模型）。所以这里按签名
判断：认不出模型形状就明确失败，不许瞎发一个请求。
```
</details>


<a id="fn-23"></a>
### `AcpSession._apply_model`

- **定义**：`def _apply_model(self)`
- **定义位置**：`platform/host/acp.py:627`（[查看源码](../../../../../platform/host/acp.py#L627)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：把绑定里的模型真的设到这个会话上（M7-T6）。
- **主要调用**：`_current_model_value`、`_find_model_option`、`PlatformError`、`str`、`get`、`_config_option_items`、`_model_config_params`、`_request`、`_config_option_error`、`isinstance`、`dict`
- **可能抛出**：`PlatformError`、`_config_option_error`

<details><summary>docstring / 说明原文</summary>

```text
把绑定里的模型真的设到这个会话上（M7-T6）。

- 没绑模型：什么都不发，只观察 configOptions 里的当前值。
- 绑了模型：握手拿到的 configOptions 里必须有模型项；没有就明确失败
  （这个 harness 不暴露模型配置项），不许拿默认模型顶替。
- 设完必须校验：响应里模型项的 currentValue 要等于请求值，不等就失败。
```
</details>


<a id="fn-24"></a>
### `AcpSession._apply_startup_config`

- **定义**：`def _apply_startup_config(self)`
- **定义位置**：`platform/host/acp.py:688`（[查看源码](../../../../../platform/host/acp.py#L688)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：按 dialect 要求在握手后显式下发启动配置（M9：MCode 的 permissionMode）。
- **主要调用**：`getattr`、`callable`、`getter`、`isinstance`、`_request`、`dict`、`update`、`get`、`PlatformError`、`_config_option_items`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
按 dialect 要求在握手后显式下发启动配置（M9：MCode 的 permissionMode）。

MCode 实测不认 session/new 里的 configOptions 字段，必须单独发
session/set_config_option；设完校验响应里的 currentValue 等于请求值，
不等就明确失败（不许假装已经设上了）。
```
</details>


<a id="fn-25"></a>
### `AcpSession._config_option_error`

- **定义**：`def _config_option_error(self, exc, params)`
- **定义位置**：`platform/host/acp.py:742`（[查看源码](../../../../../platform/host/acp.py#L742)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `exc` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `PlatformError()`
- **作用**：把 session/set_config_option 的失败整成平台错误。
- **主要调用**：`dict`、`str`、`get`、`isinstance`、`strip`、`_peer_error_text`、`classify_error`、`update`、`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
把 session/set_config_option 的失败整成平台错误。

类别沿用 host/jsonrpc.py 的 classify_error（额度／限流 → USAGE_LIMIT，
认证 → AUTH_FAILED，其余 → MODEL_ERROR），**不许一律 MODEL_ERROR**：
工头只在 usage_limit 时落 provider.exhausted，归错类就永远不留痕。
对端原话（Kimi 实测会回 Model "xxx" is not configured in config.toml.）
一并带进 details。
```
</details>


<a id="fn-26"></a>
### `AcpSession._on_request`

- **定义**：`def _on_request(self, method, params, rid)`
- **定义位置**：`platform/host/acp.py:786`（[查看源码](../../../../../platform/host/acp.py#L786)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `rid` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：Peer 泵线程里的反向请求入口。
- **主要调用**：`_decide_permission`、`_enqueue`、`_respond`、`_read_text_file`

<details><summary>docstring / 说明原文</summary>

```text
Peer 泵线程里的反向请求入口。

必须立刻应答，不能等调用方线程，否则两边互等。
```
</details>


<a id="fn-27"></a>
### `AcpSession._respond`

- **定义**：`def _respond(self, peer, rid, result = None, error = None)`
- **定义位置**：`platform/host/acp.py:828`（[查看源码](../../../../../platform/host/acp.py#L828)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `peer` | — | — | 位置参数 | 是 | — |
  | `rid` | — | — | 位置参数 | 是 | — |
  | `result` | — | `None` | 位置参数 | 否 | — |
  | `error` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 respond（主要调用 `respond`）
- **主要调用**：`respond`


<a id="fn-28"></a>
### `AcpSession._decide_permission`

- **定义**：`def _decide_permission(self, params)`
- **定义位置**：`platform/host/acp.py:839`（[查看源码](../../../../../platform/host/acp.py#L839)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：算权限裁决结果，同时备好事件载荷。
- **主要调用**：`permission_options`、`chooser`、`_normalize_decision`、`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
算权限裁决结果，同时备好事件载荷。
```
</details>


<a id="fn-29"></a>
### `AcpSession._normalize_decision`

- **定义**：`def _normalize_decision(decision)`
- **定义位置**：`platform/host/acp.py:879`（[查看源码](../../../../../platform/host/acp.py#L879)）
- **种类与所属**：静态方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `decision` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：把回调给的裁决整成 ACP 的 outcome 结构。
- **主要调用**：`isinstance`、`get`、`PlatformError`、`type`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
把回调给的裁决整成 ACP 的 outcome 结构。

允许 None（等价于拒绝）、字符串、或 {"outcome": ...} 结构。
```
</details>


<a id="fn-30"></a>
### `AcpSession._read_text_file`

- **定义**：`def _read_text_file(self, params)`
- **定义位置**：`platform/host/acp.py:900`（[查看源码](../../../../../platform/host/acp.py#L900)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：读文件：只允许 cwd 之内；越界或读不到都回 -32000。
- **主要调用**：`isinstance`、`get`、`realpath`、`isabs`、`join`、`startswith`、`isfile`、`open`、`read`

<details><summary>docstring / 说明原文</summary>

```text
读文件：只允许 cwd 之内；越界或读不到都回 -32000。
```
</details>


<a id="fn-31"></a>
### `AcpSession._on_notification`

- **定义**：`def _on_notification(self, method, params, frame)`
- **定义位置**：`platform/host/acp.py:924`（[查看源码](../../../../../platform/host/acp.py#L924)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：Peer 泵线程：把 session/update 塞进队列，由调用方线程落盘。
- **主要调用**：`isinstance`、`get`、`_enqueue`

<details><summary>docstring / 说明原文</summary>

```text
Peer 泵线程：把 session/update 塞进队列，由调用方线程落盘。
```
</details>


<a id="fn-32"></a>
### `AcpSession._enqueue`

- **定义**：`def _enqueue(self, item)`
- **定义位置**：`platform/host/acp.py:931`（[查看源码](../../../../../platform/host/acp.py#L931)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `item` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 enqueue（主要调用 `put`）
- **主要调用**：`put`


<a id="fn-33"></a>
### `AcpSession._drain`

- **定义**：`def _drain(self)`
- **定义位置**：`platform/host/acp.py:935`（[查看源码](../../../../../platform/host/acp.py#L935)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：把队列里的活儿做掉（调用方线程）。
- **主要调用**：`get_nowait`、`_handle_update`、`_handle_permission`、`getattr`、`on_drain`

<details><summary>docstring / 说明原文</summary>

```text
把队列里的活儿做掉（调用方线程）。

on_drain 是可选的调用方线程钩子：工头用它把泵线程收集到的
permission.denied 立即落盘，而不是等整个阶段结束。队列处理异常时
也执行一次，尽量保住已经发生的拒绝留痕。
```
</details>


<a id="fn-34"></a>
### `AcpSession._drain_until_quiet`

- **定义**：`def _drain_until_quiet(self, quiet = 0.25, timeout = 2.0)`
- **定义位置**：`platform/host/acp.py:958`（[查看源码](../../../../../platform/host/acp.py#L958)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `quiet` | — | `0.25` | 位置参数 | 否 | — |
  | `timeout` | — | `2.0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：等到队列安静下来，把尾随通知收干净。
- **主要调用**：`monotonic`、`empty`、`sleep`、`_drain`

<details><summary>docstring / 说明原文</summary>

```text
等到队列安静下来，把尾随通知收干净。

有些 harness 会把用量之类的更新紧跟在 session/prompt 的结果后面发，
结果先到、更新后到。不等这一小会儿，这轮就统计不到用量。
```
</details>


<a id="fn-35"></a>
### `AcpSession._handle_update`

- **定义**：`def _handle_update(self, update)`
- **定义位置**：`platform/host/acp.py:977`（[查看源码](../../../../../platform/host/acp.py#L977)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `update` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 handle update（主要调用 `parse_update`、`isinstance`、`get`、`append`）
- **主要调用**：`parse_update`、`isinstance`、`get`、`append`、`_emit`


<a id="fn-36"></a>
### `AcpSession._handle_permission`

- **定义**：`def _handle_permission(self, payload)`
- **定义位置**：`platform/host/acp.py:999`（[查看源码](../../../../../platform/host/acp.py#L999)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 handle permission（主要调用 `isinstance`、`_emit`、`get`、`dict`）
- **主要调用**：`isinstance`、`_emit`、`get`、`dict`


<a id="fn-37"></a>
### `AcpSession._request`

- **定义**：`def _request(self, method, params, timeout, settle = False)`
- **定义位置**：`platform/host/acp.py:1009`（[查看源码](../../../../../platform/host/acp.py#L1009)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | — | 位置参数 | 是 | — |
  | `settle` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：发请求并在等待期间 drain 队列。
- **主要调用**：`PlatformError`、`Thread`、`start`、`is_alive`、`_drain`、`join`、`_drain_until_quiet`、`isinstance`、`get`
- **可能抛出**：`PlatformError`、`error`

<details><summary>docstring / 说明原文</summary>

```text
发请求并在等待期间 drain 队列。

Peer.request 会阻塞，所以放到工作线程里跑；调用方线程负责 drain，
保证事件顺序与响应到达顺序一致。
```
</details>


<a id="fn-38"></a>
### `AcpSession._request.<locals>.worker`

- **定义**：`def worker()`
- **定义位置**：`platform/host/acp.py:1025`（[查看源码](../../../../../platform/host/acp.py#L1025)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 worker（主要调用 `request`）
- **主要调用**：`request`


<a id="fn-39"></a>
### `AcpSession._emit`

- **定义**：`def _emit(self, event_type, payload)`
- **定义位置**：`platform/host/acp.py:1055`（[查看源码](../../../../../platform/host/acp.py#L1055)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 event`
- **作用**：内部辅助 emit（主要调用 `append`；返回 变量 event）
- **主要调用**：`append`


<a id="fn-40"></a>
### `AcpSession._initialize_payload`

- **定义**：`def _initialize_payload(result)`
- **定义位置**：`platform/host/acp.py:1070`（[查看源码](../../../../../platform/host/acp.py#L1070)）
- **种类与所属**：静态方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `result` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 payload`
- **作用**：内部辅助 initialize payload（主要调用 `isinstance`；返回 变量 payload）
- **主要调用**：`isinstance`


<a id="fn-41"></a>
### `AcpSession._session_payload`

- **定义**：`def _session_payload(self, result)`
- **定义位置**：`platform/host/acp.py:1078`（[查看源码](../../../../../platform/host/acp.py#L1078)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `result` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 payload`
- **作用**：内部辅助 session payload（主要调用 `isinstance`、`get`；返回 变量 payload）
- **主要调用**：`isinstance`、`get`


<a id="fn-42"></a>
### `AcpSession._map_stop_reason`

- **定义**：`def _map_stop_reason(stop_reason)`
- **定义位置**：`platform/host/acp.py:1091`（[查看源码](../../../../../platform/host/acp.py#L1091)）
- **种类与所属**：静态方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `stop_reason` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `str`
- **作用**：把 stopReason 映射成 TurnResult.status。

<details><summary>docstring / 说明原文</summary>

```text
把 stopReason 映射成 TurnResult.status。

end_turn 是正常结束；cancelled 是被取消；max_tokens / max_turn_requests
/ refusal 是"轮次结束了但没完成"，算失败；没见过的 stopReason 按失败处理。
```
</details>


<a id="fn-43"></a>
### `AcpSession._joined_text`

- **定义**：`def _joined_text(self)`
- **定义位置**：`platform/host/acp.py:1103`（[查看源码](../../../../../platform/host/acp.py#L1103)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：内部辅助 joined text（主要调用 `join`；返回 join()）
- **主要调用**：`join`


<a id="fn-44"></a>
### `AcpSession._on_outbound_frame`

- **定义**：`def _on_outbound_frame(self, frame)`
- **定义位置**：`platform/host/acp.py:1108`（[查看源码](../../../../../platform/host/acp.py#L1108)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 on outbound frame（主要调用 `write`）
- **主要调用**：`write`


<a id="fn-45"></a>
### `AcpSession._on_inbound_frame`

- **定义**：`def _on_inbound_frame(self, frame)`
- **定义位置**：`platform/host/acp.py:1112`（[查看源码](../../../../../platform/host/acp.py#L1112)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 on inbound frame（主要调用 `write`）
- **主要调用**：`write`


<a id="fn-46"></a>
### `AcpSession._log_process_exited`

- **定义**：`def _log_process_exited(self, exit_info)`
- **定义位置**：`platform/host/acp.py:1118`（[查看源码](../../../../../platform/host/acp.py#L1118)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `exit_info` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 log process exited（主要调用 `_emit`）
- **主要调用**：`_emit`


<a id="fn-47"></a>
### `AcpSession._wait_group_gone`

- **定义**：`def _wait_group_gone(self, timeout = 10.0)`
- **定义位置**：`platform/host/acp.py:1137`（[查看源码](../../../../../platform/host/acp.py#L1137)）
- **种类与所属**：方法，属于类 `AcpSession`（[AcpSession](acp.py.md#cls-3)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `10.0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：确认整个进程组已经退出（契约：close 之后进程组必须已退出）。
- **主要调用**：`monotonic`、`killpg`、`sleep`

<details><summary>docstring / 说明原文</summary>

```text
确认整个进程组已经退出（契约：close 之后进程组必须已退出）。
```
</details>
