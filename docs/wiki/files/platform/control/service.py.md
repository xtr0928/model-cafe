# `platform/control/service.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/control/service.py) · 行数 1135 · 类 3 · 函数/方法 48

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/control/service.py`
- **语言/类型**：python
- **行数**：1135
- **模块用途**：控制面服务：Command API 的核心与零依赖 HTTP 薄壳（M5 契约第 8 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
控制面服务：Command API 的核心与零依赖 HTTP 薄壳（M5 契约第 8 节）。

规矩：

- **核心不依赖 HTTP**：ControlPlane 的方法就是全部逻辑，HTTP 只是薄壳，
  测试直接调核心。
- **只绑定 127.0.0.1**（契约第 1 节硬约束第 17 条）：默认端口 61901，
  61900 是 Model Cafe，不许占用。别的地址一律拒绝启动。
- **执行前的检查顺序固定**（契约 13.7）：
  ① 审批 → ② 重算 revision → ③ 目标占用 → ④ 执行。
- **不许停在中间态**（契约第 20 条）：执行成功置 executed，抛错置 failed。
- **迁移必须显式传 payload**（T1 的 transition 会把 payload 合并进事件
  载荷）：command.executed 带 run_id 与 result，command.failed 带 error，
  command.conflict／expired／denied 带 reason。不传 payload 的话事件里
  只有 command_id／to_state／from，前端查看器读不到结果。
- **响应里不回显密钥**：落盘前已 redact，响应里也再过一遍 redact。
- 请求体大小上限 1 MiB，超了 413。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`sys`、`threading`、`datetime`、`http.server`、`pathlib`、`urllib.parse`、`control`、`control.approvals`、`control.commands`、`control.revision`、`core.errors`、`core.events`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 35 |
| `__all__` | — | `['ASSISTANT_DEFAULT_ALLOW_COMMANDS', 'ControlPlane', 'ControlPlaneServer', 'DEFAULT_HOST'…` | 56 |
| `DEFAULT_HOST` | — | `'127.0.0.1'` | 67 |
| `DEFAULT_PORT` | — | `61901` | 70 |
| `MAX_BODY_BYTES` | — | `1024 * 1024` | 73 |
| `DEFAULT_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 75 |
| `CANCELLABLE_STATES` | — | `('proposed', 'approved')` | 78 |
| `ASSISTANT_DEFAULT_ALLOW_COMMANDS` | — | `('run.validate', 'binding.propose_update', 'run.start', 'run.cancel', 'binding.apply_upda…` | 82 |
| `ASSISTANT_NOT_ALLOWED_REASON` | — | `'assistant_not_allowed'` | 92 |
| `ASSISTANT_NOT_ALLOWED_EXPLANATION` | — | `'命令类型不在助手的可提议白名单（[assistant].allow_commands）里，助手不能提议它；需要这条命令时请让人类在独立会话里提议。'` | 95 |
| `ASSISTANT_NOT_ALLOWED_NEXT_STEP` | — | `'让人类在独立会话里提议这条命令，或换一个白名单内的命令类型。'` | 101 |

## 类与继承

<a id="cls-0"></a>
### `ControlPlane`

- **定义位置**：`platform/control/service.py:122`（[查看源码](../../../../../platform/control/service.py#L122)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/control/service.py`](service.py.md)
- **作用**：Command API 的核心。**不依赖 HTTP**。
- **方法**（27）：`__init__`、`assistant_config`、`set_assistant_config`、`_assistant_allow_commands`、`_bundle`、`close_thread_resources`、`events`、`commands`、`approvals`、`revision`、`_context`、`propose`、`_propose_as_assistant`、`_record_assistant_denied`、`approve`、`reject`、`status`、`cancel_command`、`execute`、`_execute_dry_run`、`_preview`、`_fail_command`、`_conflict_command`、`_error_of`、`_deny`、`_with_command`、`_ttl_of`

<details><summary>docstring / 说明原文</summary>

```text
Command API 的核心。**不依赖 HTTP**。

events 是 core.events.EventStore；data_dir 是平台数据目录
（命令表、审批表、run_control 表都建在 events 的同一个 platform.db 里）。
```
</details>


<a id="cls-1"></a>
### `_make_handler.<locals>.ControlHandler`

- **定义位置**：`platform/control/service.py:913`（[查看源码](../../../../../platform/control/service.py#L913)）
- **继承自**：`BaseHTTPRequestHandler`
- **所属文件**：[`platform/control/service.py`](service.py.md)
- **作用**：类 `_make_handler.<locals>.ControlHandler`
- **类属性/常量**：`server_version` = `'CafeControlPlane/1.0'`、`protocol_version` = `'HTTP/1.1'`
- **方法**（10）：`log_message`、`_send`、`_drain`、`_read_body`、`do_GET`、`_do_GET`、`do_POST`、`_do_POST`、`_handle_propose`、`_approval_status`


<a id="cls-2"></a>
### `ControlPlaneServer`

- **定义位置**：`platform/control/service.py:1097`（[查看源码](../../../../../platform/control/service.py#L1097)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/control/service.py`](service.py.md)
- **作用**：只绑 127.0.0.1 的控制面 HTTP 服务。
- **方法**（5）：`__init__`、`server_address`、`serve_forever`、`shutdown`、`server_close`

<details><summary>docstring / 说明原文</summary>

```text
只绑 127.0.0.1 的控制面 HTTP 服务。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/control/service.py:106`（[查看源码](../../../../../platform/control/service.py#L106)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | — | — | 位置参数 | 是 | — |
  | `**details` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `PlatformError()`
- **作用**：统一抛 PlatformError（PRECONDITION_FAILED）。
- **主要调用**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
统一抛 PlatformError（PRECONDITION_FAILED）。
```
</details>


<a id="fn-1"></a>
### `_dumps`

- **定义**：`def _dumps(obj) -> str`
- **定义位置**：`platform/control/service.py:113`（[查看源码](../../../../../platform/control/service.py#L113)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `dumps()`
- **作用**：内部辅助 dumps（主要调用 `dumps`；返回 dumps()）
- **主要调用**：`dumps`


<a id="fn-2"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/control/service.py:117`（[查看源码](../../../../../platform/control/service.py#L117)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `now()`
- **作用**：ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。
- **主要调用**：`now`

<details><summary>docstring / 说明原文</summary>

```text
ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。
```
</details>


<a id="fn-3"></a>
### `ControlPlane.__init__`

- **定义**：`def __init__(self, events, data_dir, *, assistant_config = None)`
- **定义位置**：`platform/control/service.py:129`（[查看源码](../../../../../platform/control/service.py#L129)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `assistant_config` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `ControlPlane` 实例
- **主要调用**：`Path`、`local`、`ensure_run_control_table`


<a id="fn-4"></a>
### `ControlPlane.assistant_config`

- **定义**：`def assistant_config(self)`
- **定义位置**：`platform/control/service.py:144`（[查看源码](../../../../../platform/control/service.py#L144)）
- **种类与所属**：属性，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 self._assistant_config`
- **作用**：助手配置（platform.toml 的 [assistant] 段解析结果），没有就是 None。

<details><summary>docstring / 说明原文</summary>

```text
助手配置（platform.toml 的 [assistant] 段解析结果），没有就是 None。
```
</details>


<a id="fn-5"></a>
### `ControlPlane.set_assistant_config`

- **定义**：`def set_assistant_config(self, config) -> None`
- **定义位置**：`platform/control/service.py:148`（[查看源码](../../../../../platform/control/service.py#L148)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `config` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：设助手配置。None 或缺 enabled 一律按「助手不可用」处置。

<details><summary>docstring / 说明原文</summary>

```text
设助手配置。None 或缺 enabled 一律按「助手不可用」处置。
```
</details>


<a id="fn-6"></a>
### `ControlPlane._assistant_allow_commands`

- **定义**：`def _assistant_allow_commands(self) -> list`
- **定义位置**：`platform/control/service.py:152`（[查看源码](../../../../../platform/control/service.py#L152)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list | list/生成器`
- **作用**：助手可提议的命令类型白名单。
- **主要调用**：`isinstance`、`get`、`list`

<details><summary>docstring / 说明原文</summary>

```text
助手可提议的命令类型白名单。
```
</details>


<a id="fn-7"></a>
### `ControlPlane._bundle`

- **定义**：`def _bundle(self) -> dict`
- **定义位置**：`platform/control/service.py:164`（[查看源码](../../../../../platform/control/service.py#L164)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 bundle`
- **作用**：当前线程的一套依赖（事件中心、命令表、审批表、revision）。
- **主要调用**：`getattr`、`current_thread`、`main_thread`、`EventStore`、`execute`、`CommandStore`、`ApprovalStore`、`RevisionReader`

<details><summary>docstring / 说明原文</summary>

```text
当前线程的一套依赖（事件中心、命令表、审批表、revision）。
```
</details>


<a id="fn-8"></a>
### `ControlPlane.close_thread_resources`

- **定义**：`def close_thread_resources(self) -> None`
- **定义位置**：`platform/control/service.py:188`（[查看源码](../../../../../platform/control/service.py#L188)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：关掉当前线程自己开的那条连接（HTTP 处理器每个请求结束调一次）。
- **主要调用**：`getattr`、`get`、`close`

<details><summary>docstring / 说明原文</summary>

```text
关掉当前线程自己开的那条连接（HTTP 处理器每个请求结束调一次）。
```
</details>


<a id="fn-9"></a>
### `ControlPlane.events`

- **定义**：`def events(self)`
- **定义位置**：`platform/control/service.py:201`（[查看源码](../../../../../platform/control/service.py#L201)）
- **种类与所属**：属性，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：当前线程的事件中心。
- **主要调用**：`_bundle`

<details><summary>docstring / 说明原文</summary>

```text
当前线程的事件中心。
```
</details>


<a id="fn-10"></a>
### `ControlPlane.commands`

- **定义**：`def commands(self)`
- **定义位置**：`platform/control/service.py:206`（[查看源码](../../../../../platform/control/service.py#L206)）
- **种类与所属**：属性，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：当前线程的命令表。
- **主要调用**：`_bundle`

<details><summary>docstring / 说明原文</summary>

```text
当前线程的命令表。
```
</details>


<a id="fn-11"></a>
### `ControlPlane.approvals`

- **定义**：`def approvals(self)`
- **定义位置**：`platform/control/service.py:211`（[查看源码](../../../../../platform/control/service.py#L211)）
- **种类与所属**：属性，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：当前线程的审批表。
- **主要调用**：`_bundle`

<details><summary>docstring / 说明原文</summary>

```text
当前线程的审批表。
```
</details>


<a id="fn-12"></a>
### `ControlPlane.revision`

- **定义**：`def revision(self)`
- **定义位置**：`platform/control/service.py:216`（[查看源码](../../../../../platform/control/service.py#L216)）
- **种类与所属**：属性，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：当前线程的 revision 读取器。
- **主要调用**：`_bundle`

<details><summary>docstring / 说明原文</summary>

```text
当前线程的 revision 读取器。
```
</details>


<a id="fn-13"></a>
### `ControlPlane._context`

- **定义**：`def _context(self, command = None) -> dict`
- **定义位置**：`platform/control/service.py:222`（[查看源码](../../../../../platform/control/service.py#L222)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：给执行器的上下文。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
给执行器的上下文。
```
</details>


<a id="fn-14"></a>
### `ControlPlane.propose`

- **定义**：`def propose(self, request: dict, *, requester_type = None) -> dict`
- **定义位置**：`platform/control/service.py:234`（[查看源码](../../../../../platform/control/service.py#L234)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `request` | `dict` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `requester_type` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict | _propose_as_assistant() | 变量 outcome | execute()`
- **作用**：提议一条命令，并按风险与 dry_run 决定下一步。
- **主要调用**：`isinstance`、`_propose_as_assistant`、`propose`、`get`、`execute`、`transition`、`dict`、`_ttl_of`、`request`

<details><summary>docstring / 说明原文</summary>

```text
提议一条命令，并按风险与 dry_run 决定下一步。

- L1 且非 dry_run：**自动放行**（proposed → approved，落
  command.approved 带 auto: true 与 risk），**不写 approvals 表**，
  然后立刻走 execute。
- L2：建 pending 审批行，命令停在 proposed。
- dry_run：不需要批准，也不执行；走预览路径（proposed → executed）。
- requester_type="assistant"：走助手路径（M6 契约第 4 节），
  先查 [assistant].allow_commands 白名单。**人类与 CLI 的路径
  一个字节都不变。**
```
</details>


<a id="fn-15"></a>
### `ControlPlane._propose_as_assistant`

- **定义**：`def _propose_as_assistant(self, request: dict) -> dict`
- **定义位置**：`platform/control/service.py:296`（[查看源码](../../../../../platform/control/service.py#L296)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `request` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict | propose() | _record_assistant_denied()`
- **作用**：助手身份提议命令。
- **主要调用**：`isinstance`、`get`、`_assistant_allow_commands`、`propose`、`_record_assistant_denied`

<details><summary>docstring / 说明原文</summary>

```text
助手身份提议命令。

- 助手不可用（[assistant] 段缺失或 enabled=false）→ **不建命令**。
- 白名单外的类型 → 建一条 rejected 的命令记录（审计要求留痕），
  落 command.proposed 与 command.denied（reason=assistant_not_allowed）。
- 白名单内的类型 → 与人类同一条流程：L1 自动放行并执行，
  L2 停在 proposed，等人类在独立会话里批准。
```
</details>


<a id="fn-16"></a>
### `ControlPlane._record_assistant_denied`

- **定义**：`def _record_assistant_denied(self, request: dict) -> dict`
- **定义位置**：`platform/control/service.py:320`（[查看源码](../../../../../platform/control/service.py#L320)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `request` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：白名单外的助手提议：建一条 rejected 的命令记录并留痕。
- **主要调用**：`_validate`、`get`、`redact`、`dict`、`_now_iso`、`action_hash`、`bool`、`sorted`、`keys`、`transaction`、`execute`、`_dumps`

<details><summary>docstring / 说明原文</summary>

```text
白名单外的助手提议：建一条 rejected 的命令记录并留痕。

这里不走 CommandStore.propose 的分类：分类表给出的拒绝理由是
not_implemented／l3_forbidden／unknown_type，而契约要求助手
白名单外的拒绝理由固定是 assistant_not_allowed，审计看的是这个。
```
</details>


<a id="fn-17"></a>
### `ControlPlane.approve`

- **定义**：`def approve(self, approval_id, *, actor) -> dict`
- **定义位置**：`platform/control/service.py:418`（[查看源码](../../../../../platform/control/service.py#L418)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `approval_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `actor` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_with_command()`
- **作用**：人类批准。**批准本身不执行**：批准后命令停在 approved，
- **主要调用**：`approve`、`_with_command`

<details><summary>docstring / 说明原文</summary>

```text
人类批准。**批准本身不执行**：批准后命令停在 approved，
执行由 execute 决定（契约 13.7 的顺序）。
```
</details>


<a id="fn-18"></a>
### `ControlPlane.reject`

- **定义**：`def reject(self, approval_id, *, actor) -> dict`
- **定义位置**：`platform/control/service.py:424`（[查看源码](../../../../../platform/control/service.py#L424)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `approval_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `actor` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_with_command()`
- **作用**：人类拒绝。
- **主要调用**：`reject`、`_with_command`

<details><summary>docstring / 说明原文</summary>

```text
人类拒绝。
```
</details>


<a id="fn-19"></a>
### `ControlPlane.status`

- **定义**：`def status(self, command_id) -> dict`
- **定义位置**：`platform/control/service.py:431`（[查看源码](../../../../../platform/control/service.py#L431)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：查一条命令。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
查一条命令。
```
</details>


<a id="fn-20"></a>
### `ControlPlane.cancel_command`

- **定义**：`def cancel_command(self, command_id, *, actor = None) -> dict`
- **定义位置**：`platform/control/service.py:443`（[查看源码](../../../../../platform/control/service.py#L443)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `actor` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：撤销一条命令：只有 proposed 或 approved 能撤销。
- **主要调用**：`get`、`transition`、`isinstance`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
撤销一条命令：只有 proposed 或 approved 能撤销。

executing 的命令不能撤销（code="not_cancellable"）；终态命令
原样返回。
```
</details>


<a id="fn-21"></a>
### `ControlPlane.execute`

- **定义**：`def execute(self, command_id) -> dict`
- **定义位置**：`platform/control/service.py:488`（[查看源码](../../../../../platform/control/service.py#L488)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict | _conflict_command() | _execute_dry_run() | _fail_command()`
- **作用**：执行一条命令。检查顺序固定（契约 13.7）。
- **主要调用**：`get`、`bool`、`expire_due`、`check`、`transition`、`dict`、`_deny`、`current`、`_conflict_command`、`PlatformError`、`uniqueness_key`、`active_for`

<details><summary>docstring / 说明原文</summary>

```text
执行一条命令。检查顺序固定（契约 13.7）。

① 审批 → ② 重算 revision → ③ 目标占用 → ④ 执行。
```
</details>


<a id="fn-22"></a>
### `ControlPlane._execute_dry_run`

- **定义**：`def _execute_dry_run(self, command, current_revision) -> dict`
- **定义位置**：`platform/control/service.py:704`（[查看源码](../../../../../platform/control/service.py#L704)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command` | — | — | 位置参数 | 是 | — |
  | `current_revision` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：dry_run：永不执行、永不需要批准；结果里带 dry_run 与预览。
- **主要调用**：`_preview`、`get`、`transition`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
dry_run：永不执行、永不需要批准；结果里带 dry_run 与预览。

状态走 proposed → approved → executing → executed：T1 的命令状态机
没有 proposed → executed 这条边（COMMAND_TRANSITIONS 是封闭的），
所以经 approved／executing 走到 executed，终态与要求一致。
```
</details>


<a id="fn-23"></a>
### `ControlPlane._preview`

- **定义**：`def _preview(self, command, current_revision) -> dict`
- **定义位置**：`platform/control/service.py:752`（[查看源码](../../../../../platform/control/service.py#L752)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command` | — | — | 位置参数 | 是 | — |
  | `current_revision` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 preview`
- **作用**：dry_run 的预览：revision + risk + 会做什么。
- **主要调用**：`get`、`fn`、`_context`、`_fail`、`to_dict`、`isinstance`、`update`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
dry_run 的预览：revision + risk + 会做什么。
```
</details>


<a id="fn-24"></a>
### `ControlPlane._fail_command`

- **定义**：`def _fail_command(self, command_id, exc) -> dict`
- **定义位置**：`platform/control/service.py:776`（[查看源码](../../../../../platform/control/service.py#L776)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |
  | `exc` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：执行失败：置 failed（落 command.failed，带 error）。
- **主要调用**：`_error_of`、`transition`、`get`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
执行失败：置 failed（落 command.failed，带 error）。

只在命令已经进入 executing 时用——状态机里 failed 只在 executing 之后
才合法（proposed／approved 没有到 failed 的边）。
```
</details>


<a id="fn-25"></a>
### `ControlPlane._conflict_command`

- **定义**：`def _conflict_command(self, command_id, exc) -> dict`
- **定义位置**：`platform/control/service.py:803`（[查看源码](../../../../../platform/control/service.py#L803)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |
  | `exc` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：执行之前就失败（重算 revision 失败等）：置 conflict。
- **主要调用**：`_error_of`、`transition`、`dict`、`get`

<details><summary>docstring / 说明原文</summary>

```text
执行之前就失败（重算 revision 失败等）：置 conflict。

proposed／approved → conflict 是状态机允许的边；这样命令一定落到
终态，不会停在中间态（契约第 20 条）。
```
</details>


<a id="fn-26"></a>
### `ControlPlane._error_of`

- **定义**：`def _error_of(exc) -> dict`
- **定义位置**：`platform/control/service.py:830`（[查看源码](../../../../../platform/control/service.py#L830)）
- **种类与所属**：静态方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `exc` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `to_dict() | dict`
- **作用**：异常统一成可落盘的 error 字典。
- **主要调用**：`isinstance`、`to_dict`、`str`

<details><summary>docstring / 说明原文</summary>

```text
异常统一成可落盘的 error 字典。
```
</details>


<a id="fn-27"></a>
### `ControlPlane._deny`

- **定义**：`def _deny(self, command, *, reason, extra = None, actor = None) -> None`
- **定义位置**：`platform/control/service.py:841`（[查看源码](../../../../../platform/control/service.py#L841)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `reason` | — | — | 仅关键字参数 | 是 | — |
  | `extra` | — | `None` | 仅关键字参数 | 否 | — |
  | `actor` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：落一条 command.denied，**不改命令状态**。
- **主要调用**：`get`、`update`、`transaction`、`append`、`isinstance`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
落一条 command.denied，**不改命令状态**。

to_state 是命令当前的状态（查看器靠它判断命令停在哪儿）。
```
</details>


<a id="fn-28"></a>
### `ControlPlane._with_command`

- **定义**：`def _with_command(self, result) -> dict`
- **定义位置**：`platform/control/service.py:862`（[查看源码](../../../../../platform/control/service.py#L862)）
- **种类与所属**：方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `result` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 out`
- **作用**：给审批结果补上命令记录。
- **主要调用**：`dict`、`get`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
给审批结果补上命令记录。
```
</details>


<a id="fn-29"></a>
### `ControlPlane._ttl_of`

- **定义**：`def _ttl_of(request) -> int`
- **定义位置**：`platform/control/service.py:873`（[查看源码](../../../../../platform/control/service.py#L873)）
- **种类与所属**：静态方法，属于类 `ControlPlane`（[ControlPlane](service.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `request` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `变量 DEFAULT_TTL_SECONDS | 变量 value`
- **作用**：approval_ttl_seconds：缺省 1800，上限 86400。
- **主要调用**：`get`、`isinstance`、`_fail`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
approval_ttl_seconds：缺省 1800，上限 86400。
```
</details>


<a id="fn-30"></a>
### `_actor_of`

- **定义**：`def _actor_of(body) -> dict | None`
- **定义位置**：`platform/control/service.py:896`（[查看源码](../../../../../platform/control/service.py#L896)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `body` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict | None`；静态推断 `None | dict`
- **作用**：请求体里的 actor{type,id}；没有或不成形就是 None。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
请求体里的 actor{type,id}；没有或不成形就是 None。
```
</details>


<a id="fn-31"></a>
### `_make_handler`

- **定义**：`def _make_handler(control: ControlPlane)`
- **定义位置**：`platform/control/service.py:910`（[查看源码](../../../../../platform/control/service.py#L910)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `control` | `ControlPlane` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 ControlHandler`
- **作用**：按控制面造一个 HTTP 处理器类。

<details><summary>docstring / 说明原文</summary>

```text
按控制面造一个 HTTP 处理器类。
```
</details>


<a id="fn-32"></a>
### `_make_handler.<locals>.ControlHandler.log_message`

- **定义**：`def log_message(self, fmt, *args)`
- **定义位置**：`platform/control/service.py:918`（[查看源码](../../../../../platform/control/service.py#L918)）
- **种类与所属**：方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fmt` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log message


<a id="fn-33"></a>
### `_make_handler.<locals>.ControlHandler._send`

- **定义**：`def _send(self, code: int, payload) -> None`
- **定义位置**：`platform/control/service.py:923`（[查看源码](../../../../../platform/control/service.py#L923)）
- **种类与所属**：方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `code` | `int` | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 send（主要调用 `_dumps`、`redact`、`send_response`、`send_header`）
- **主要调用**：`_dumps`、`redact`、`send_response`、`send_header`、`str`、`len`、`end_headers`、`write`


<a id="fn-34"></a>
### `_make_handler.<locals>.ControlHandler._drain`

- **定义**：`def _drain(self, length: int) -> None`
- **定义位置**：`platform/control/service.py:934`（[查看源码](../../../../../platform/control/service.py#L934)）
- **种类与所属**：方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `length` | `int` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：把请求体读掉扔了（超限时用），免得连接状态坏掉。
- **主要调用**：`int`、`read`、`min`、`len`

<details><summary>docstring / 说明原文</summary>

```text
把请求体读掉扔了（超限时用），免得连接状态坏掉。
```
</details>


<a id="fn-35"></a>
### `_make_handler.<locals>.ControlHandler._read_body`

- **定义**：`def _read_body(self)`
- **定义位置**：`platform/control/service.py:947`（[查看源码](../../../../../platform/control/service.py#L947)）
- **种类与所属**：方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：读请求体。返回 (body_dict, error_response)。
- **主要调用**：`int`、`get`、`_drain`、`read`、`loads`、`decode`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
读请求体。返回 (body_dict, error_response)。
```
</details>


<a id="fn-36"></a>
### `_make_handler.<locals>.ControlHandler.do_GET`

- **定义**：`def do_GET(self)`
- **定义位置**：`platform/control/service.py:977`（[查看源码](../../../../../platform/control/service.py#L977)）
- **种类与所属**：方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 GET（主要调用 `_do_GET`、`close_thread_resources`）
- **主要调用**：`_do_GET`、`close_thread_resources`


<a id="fn-37"></a>
### `_make_handler.<locals>.ControlHandler._do_GET`

- **定义**：`def _do_GET(self)`
- **定义位置**：`platform/control/service.py:983`（[查看源码](../../../../../platform/control/service.py#L983)）
- **种类与所属**：方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 do GET（主要调用 `urlparse`、`_send`、`len`、`list_commands`）
- **主要调用**：`urlparse`、`_send`、`len`、`list_commands`、`startswith`、`status`、`get`


<a id="fn-38"></a>
### `_make_handler.<locals>.ControlHandler.do_POST`

- **定义**：`def do_POST(self)`
- **定义位置**：`platform/control/service.py:1003`（[查看源码](../../../../../platform/control/service.py#L1003)）
- **种类与所属**：方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 POST（主要调用 `_do_POST`、`close_thread_resources`）
- **主要调用**：`_do_POST`、`close_thread_resources`


<a id="fn-39"></a>
### `_make_handler.<locals>.ControlHandler._do_POST`

- **定义**：`def _do_POST(self)`
- **定义位置**：`platform/control/service.py:1009`（[查看源码](../../../../../platform/control/service.py#L1009)）
- **种类与所属**：方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 do POST（主要调用 `urlparse`、`_read_body`、`_send`、`_actor_of`）
- **主要调用**：`urlparse`、`_read_body`、`_send`、`_actor_of`、`_handle_propose`、`startswith`、`endswith`、`len`、`cancel_command`、`get`、`execute`、`approve`


<a id="fn-40"></a>
### `_make_handler.<locals>.ControlHandler._handle_propose`

- **定义**：`def _handle_propose(self, body, actor) -> None`
- **定义位置**：`platform/control/service.py:1056`（[查看源码](../../../../../platform/control/service.py#L1056)）
- **种类与所属**：方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `body` | — | — | 位置参数 | 是 | — |
  | `actor` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 handle propose（主要调用 `get`、`isinstance`、`items`、`dict`）
- **主要调用**：`get`、`isinstance`、`items`、`dict`、`propose`、`_send`


<a id="fn-41"></a>
### `_make_handler.<locals>.ControlHandler._approval_status`

- **定义**：`def _approval_status(result) -> int`
- **定义位置**：`platform/control/service.py:1082`（[查看源码](../../../../../platform/control/service.py#L1082)）
- **种类与所属**：静态方法，属于类 `_make_handler.<locals>.ControlHandler`（[_make_handler.<locals>.ControlHandler](service.py.md#cls-1)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `result` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：内部辅助 approval status（主要调用 `get`；返回 int）
- **主要调用**：`get`


<a id="fn-42"></a>
### `ControlPlaneServer.__init__`

- **定义**：`def __init__(self, control: ControlPlane, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT)`
- **定义位置**：`platform/control/service.py:1100`（[查看源码](../../../../../platform/control/service.py#L1100)）
- **种类与所属**：方法，属于类 `ControlPlaneServer`（[ControlPlaneServer](service.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `control` | `ControlPlane` | — | 位置参数 | 是 | — |
  | `host` | `str` | `DEFAULT_HOST` | 位置参数 | 否 | — |
  | `port` | `int` | `DEFAULT_PORT` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `ControlPlaneServer` 实例
- **主要调用**：`_fail`、`int`、`_make_handler`、`ThreadingHTTPServer`
- **可能抛出**：`_fail`


<a id="fn-43"></a>
### `ControlPlaneServer.server_address`

- **定义**：`def server_address(self)`
- **定义位置**：`platform/control/service.py:1118`（[查看源码](../../../../../platform/control/service.py#L1118)）
- **种类与所属**：属性，属于类 `ControlPlaneServer`（[ControlPlaneServer](service.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 self._httpd.server_address`
- **作用**：方法 server address（返回 属性 self._httpd.server_address）


<a id="fn-44"></a>
### `ControlPlaneServer.serve_forever`

- **定义**：`def serve_forever(self) -> None`
- **定义位置**：`platform/control/service.py:1121`（[查看源码](../../../../../platform/control/service.py#L1121)）
- **种类与所属**：方法，属于类 `ControlPlaneServer`（[ControlPlaneServer](service.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：方法 serve forever（主要调用 `serve_forever`）
- **主要调用**：`serve_forever`


<a id="fn-45"></a>
### `ControlPlaneServer.shutdown`

- **定义**：`def shutdown(self) -> None`
- **定义位置**：`platform/control/service.py:1124`（[查看源码](../../../../../platform/control/service.py#L1124)）
- **种类与所属**：方法，属于类 `ControlPlaneServer`（[ControlPlaneServer](service.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：方法 shutdown（主要调用 `shutdown`）
- **主要调用**：`shutdown`


<a id="fn-46"></a>
### `ControlPlaneServer.server_close`

- **定义**：`def server_close(self) -> None`
- **定义位置**：`platform/control/service.py:1127`（[查看源码](../../../../../platform/control/service.py#L1127)）
- **种类与所属**：方法，属于类 `ControlPlaneServer`（[ControlPlaneServer](service.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：方法 server close（主要调用 `server_close`）
- **主要调用**：`server_close`


<a id="fn-47"></a>
### `build_server`

- **定义**：`def build_server(events, data_dir, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT) -> ControlPlaneServer`
- **定义位置**：`platform/control/service.py:1131`（[查看源码](../../../../../platform/control/service.py#L1131)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |
  | `host` | `str` | `DEFAULT_HOST` | 位置参数 | 否 | — |
  | `port` | `int` | `DEFAULT_PORT` | 位置参数 | 否 | — |

- **输出类型**：标注 `ControlPlaneServer`；静态推断 `ControlPlaneServer()`
- **作用**：造一个控制面服务（先造核心，再包 HTTP）。
- **主要调用**：`ControlPlane`、`ControlPlaneServer`

<details><summary>docstring / 说明原文</summary>

```text
造一个控制面服务（先造核心，再包 HTTP）。
```
</details>
