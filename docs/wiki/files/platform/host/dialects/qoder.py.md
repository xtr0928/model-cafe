# `platform/host/dialects/qoder.py`

[← Wiki 首页](../../../../README.md) · [文件索引](../../../../files-index.md) · [源码](../../../../../../platform/host/dialects/qoder.py) · 行数 643 · 类 2 · 函数/方法 33

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/dialects/qoder.py`
- **语言/类型**：python
- **行数**：643
- **模块用途**：Qoder CN dialect：Qoder CLI CN（qoderclicn）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Qoder CN dialect：Qoder CLI CN（qoderclicn）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。

**证据分级**（本文件里每条形状都标了出处；没实测的写「未实测」，不许当成已验证）：

- 已实测（本机 2026-12-11，证据 tests/probes/logs/qoder/probe.json）：
  - 入口 `qoderclicn --acp`（`--acp` 是隐藏标志，`--help` 里不显示）。
  - initialize 回 protocolVersion 1、agentInfo `qoder-cli-cn` 1.1.110、
    authMethods[`qoderclicn-login`]、agentCapabilities.sessionCapabilities
    {list/resume/close/delete/fork/additionalDirectories}、_meta.qoder.promptQueueing=true。
  - session/new 回 sessionId、modes.availableModes
    {default/acceptEdits/auto/dontAsk/yolo}、models、configOptions[mode/model]。
  - 一轮 turn 回 stopReason=end_turn；实测到的 update kind：
    available_commands_update / agent_thought_chunk / agent_message_chunk /
    tool_call / tool_call_update。
  - 权限请求 session/request_permission 的选项 kind：allow_always / allow_once /
    reject_once（所以 allow 前缀判定在 Qoder 上与实测一致，不像 Kimi 那样有分歧）。
- 来自 Antumi 的实机录制（reference/repos/antumi/.../qoder/fixtures/，2026-12-04
  qoderclicn 1.1.105）：
  - 提问：一条 session/update 的 tool_call（title=`Ask user`，
    _meta.qoder.toolName=AskUserQuestion，rawInput.questions）+ 一条
    elicitation/create 表单请求（mode=form，message=`Answer Questions`，
    字段 title/description/oneOf）。
  - session/resume 的参数形状 {cwd, sessionId, mcpServers}。
  - 会话丢失：`Invalid session identifier "<id>"...`（-32602，data.code=
    INVALID_SESSION_IDENTIFIER）→ 平台走 handoff。
  - 未登录：session/new 回 -32000 `Authentication required`。
- 来自 v6 第 3.4/3.6/3.7 节与 M9 契约第 4 节（**未在本平台实跑**）：
  - 二进制名按 `qoderclicn` 找（`qodercn` 只是 npm 派发名）；配置目录 `~/.qoder-cn`，
    可用 `QODERCN_CONFIG_DIR` 覆盖。
  - **没有 plan 模式**：只读靠 ask（会话模式 default）＋ 平台拒写（补偿档，硬约束 38）。
  - 一轮内串行；取消后有 3 秒宽限再终止。
  - 桌面版登录不算命令行登录，必须单独 `qoderclicn login`。

**未实测、留待后续任务**：
  - session/set_mode 的线上形状（Antumi 录制里 Qoder 用的是 session/set_config_option
    {configId:"mode", value:"yolo"}；本平台 acp.py 固定发 session/set_mode，本 dialect
    按平台既有形状给出 modeId，**未在 Qoder 上实跑过**）。
  - elicitation/create 表单的平台侧应答：platform/host/acp.py 目前不接管这个方法
    （固定回 -32601），所以本 dialect **不声明** elicitation 能力，提问只靠
    tool_call 的 title=`Ask user` 识别。
  - 登录状态判定用的是配置目录里的 `.auth` 目录（Antumi 源码的登出脚本删的就是它）；
    CLI 自带 `qoderclicn status -o json`（回 logged_in），本 dialect 没用它，
    判定依据标注为「按源码形状推断」。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`sys`、`time`、`pathlib`、`core.errors`、`.`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_HERE` | — | `Path(__file__).resolve().parent` | 58 |
| `_PLATFORM_DIR` | — | `str(_HERE.parent.parent)` | 59 |
| `__all__` | — | `['QoderDialect', 'CancelGrace', 'CANCEL_GRACE_SECONDS', 'BINARY_CANDIDATES', 'ACP_ENTRY_A…` | 67 |
| `CLIENT_NAME` | — | `'model-cafe'` | 77 |
| `CLIENT_VERSION` | — | `'0.1.0'` | 78 |
| `BINARY_CANDIDATES` | — | `('qoderclicn', 'qodercn')` | 82 |
| `ACP_ENTRY_ARGS` | — | `('--acp',)` | 85 |
| `CANCEL_GRACE_SECONDS` | — | `3.0` | 88 |

## 类与继承

<a id="cls-0"></a>
### `CancelGrace`

- **定义位置**：`platform/host/dialects/qoder.py:91`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L91)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/dialects/qoder.py`](qoder.py.md)
- **作用**：取消后的宽限计时器（时钟可注入，测试不必真睡 3 秒）。
- **方法**（5）：`__init__`、`start`、`elapsed`、`expired`、`remaining`

<details><summary>docstring / 说明原文</summary>

```text
取消后的宽限计时器（时钟可注入，测试不必真睡 3 秒）。

契约：取消请求发出后给 harness 3 秒自己收尾，超时才终止进程。
```
</details>


<a id="cls-1"></a>
### `QoderDialect`

- **定义位置**：`platform/host/dialects/qoder.py:122`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L122)）
- **继承自**：`AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）
- **所属文件**：[`platform/host/dialects/qoder.py`](qoder.py.md)
- **作用**：Qoder CN（qoderclicn）的 ACP dialect。
- **类属性/常量**：`name` = `'qoder'`、`BINARY_CANDIDATES` = `BINARY_CANDIDATES`、`ACP_ENTRY_ARGS` = `ACP_ENTRY_ARGS`、`CONFIG_DIR_ENV` = `'QODERCN_CONFIG_DIR'`、`DEFAULT_CONFIG_DIR_NAME` = `'.qoder-cn'`、`AUTH_DIR_NAME` = `'.auth'`、`CANCEL_GRACE_SECONDS` = `CANCEL_GRACE_SECONDS`、`PARALLEL_TURNS` = `False`、`QUESTION_TITLE` = `'Ask user'`、`LOGIN_HINT` = `'请先在终端跑 `qoderclicn login`（桌面版已登录不算命令行登录），再重试。'`、`MODE_MAP` = `{'ask': 'default', 'default': 'default', 'acceptedits': 'acc`、`NO_PLAN_MODE_NOTE` = `'Qoder CN 没有 plan 模式：只读/计划阶段用 ask（会话模式 default）＋平台拒写补偿档（v6 第`、`SESSION_LOST_PATTERN` = `'invalid session identifier'`、`SESSION_LOST_ACTION` = `'handoff'`
- **方法**（28）：`__init__`、`resolve_binary`、`launch_argv`、`config_dir`、`login_state`、`ensure_logged_in`、`is_auth_required_error`、`auth_required_error`、`is_session_lost_error`、`session_lost_handoff`、`cancel_grace`、`cancel_grace_expired`、`cancel_grace_remaining`、`initialize_params`、`session_new_params`、`resume_params`、`prompt_params`、`cancel_params`、`set_mode_params`、`parse_update`、`tool_name`、`is_question_update`、`question_payload`、`question_from_request`、`is_question_request`、`permission_options`、`allow_option`、`_normalize_server`

<details><summary>docstring / 说明原文</summary>

```text
Qoder CN（qoderclicn）的 ACP dialect。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `CancelGrace.__init__`

- **定义**：`def __init__(self, grace = CANCEL_GRACE_SECONDS, clock = None)`
- **定义位置**：`platform/host/dialects/qoder.py:97`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L97)）
- **种类与所属**：方法，属于类 `CancelGrace`（[CancelGrace](qoder.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `grace` | — | `CANCEL_GRACE_SECONDS` | 位置参数 | 否 | — |
  | `clock` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `CancelGrace` 实例
- **主要调用**：`float`


<a id="fn-1"></a>
### `CancelGrace.start`

- **定义**：`def start(self)`
- **定义位置**：`platform/host/dialects/qoder.py:102`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L102)）
- **种类与所属**：方法，属于类 `CancelGrace`（[CancelGrace](qoder.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 self`
- **作用**：记下取消时刻并返回自己（可链式调用）。
- **主要调用**：`_clock`

<details><summary>docstring / 说明原文</summary>

```text
记下取消时刻并返回自己（可链式调用）。
```
</details>


<a id="fn-2"></a>
### `CancelGrace.elapsed`

- **定义**：`def elapsed(self)`
- **定义位置**：`platform/host/dialects/qoder.py:107`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L107)）
- **种类与所属**：方法，属于类 `CancelGrace`（[CancelGrace](qoder.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `float | max()`
- **作用**：取消后已经过的秒数；还没 start 过算 0。
- **主要调用**：`max`、`_clock`

<details><summary>docstring / 说明原文</summary>

```text
取消后已经过的秒数；还没 start 过算 0。
```
</details>


<a id="fn-3"></a>
### `CancelGrace.expired`

- **定义**：`def expired(self)`
- **定义位置**：`platform/host/dialects/qoder.py:113`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L113)）
- **种类与所属**：方法，属于类 `CancelGrace`（[CancelGrace](qoder.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：宽限是否已过（可以终止进程了）。
- **主要调用**：`elapsed`

<details><summary>docstring / 说明原文</summary>

```text
宽限是否已过（可以终止进程了）。
```
</details>


<a id="fn-4"></a>
### `CancelGrace.remaining`

- **定义**：`def remaining(self)`
- **定义位置**：`platform/host/dialects/qoder.py:117`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L117)）
- **种类与所属**：方法，属于类 `CancelGrace`（[CancelGrace](qoder.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `max()`
- **作用**：还剩多少秒宽限；不低于 0。
- **主要调用**：`max`、`elapsed`

<details><summary>docstring / 说明原文</summary>

```text
还剩多少秒宽限；不低于 0。
```
</details>


<a id="fn-5"></a>
### `QoderDialect.__init__`

- **定义**：`def __init__(self, client_name = CLIENT_NAME, client_version = CLIENT_VERSION)`
- **定义位置**：`platform/host/dialects/qoder.py:171`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L171)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `client_name` | — | `CLIENT_NAME` | 位置参数 | 否 | — |
  | `client_version` | — | `CLIENT_VERSION` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `QoderDialect` 实例


<a id="fn-6"></a>
### `QoderDialect.resolve_binary`

- **定义**：`def resolve_binary(cls, path = None, extra_dirs = None)`
- **定义位置**：`platform/host/dialects/qoder.py:178`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L178)）
- **种类与所属**：类方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `path` | — | `None` | 位置参数 | 否 | — |
  | `extra_dirs` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `str | None`
- **作用**：按 BINARY_CANDIDATES 的顺序找可执行文件，找不到返回 None。
- **主要调用**：`list`、`get`、`str`、`strip`、`append`、`Path`、`is_file`、`access`

<details><summary>docstring / 说明原文</summary>

```text
按 BINARY_CANDIDATES 的顺序找可执行文件，找不到返回 None。

先找 qoderclicn（**实测的二进制名**），再退回 qodercn（npm 派发名）。
```
</details>


<a id="fn-7"></a>
### `QoderDialect.launch_argv`

- **定义**：`def launch_argv(cls, binary = None)`
- **定义位置**：`platform/host/dialects/qoder.py:203`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L203)）
- **种类与所属**：类方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `binary` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：起进程用的 argv：<二进制> --acp（隐藏标志）。
- **主要调用**：`str`、`list`

<details><summary>docstring / 说明原文</summary>

```text
起进程用的 argv：<二进制> --acp（隐藏标志）。
```
</details>


<a id="fn-8"></a>
### `QoderDialect.config_dir`

- **定义**：`def config_dir(self, env = None)`
- **定义位置**：`platform/host/dialects/qoder.py:211`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L211)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `env` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `Path | 表达式`
- **作用**：配置目录：QODERCN_CONFIG_DIR 优先，否则 ~/.qoder-cn。
- **主要调用**：`get`、`Path`、`home`

<details><summary>docstring / 说明原文</summary>

```text
配置目录：QODERCN_CONFIG_DIR 优先，否则 ~/.qoder-cn。
```
</details>


<a id="fn-9"></a>
### `QoderDialect.login_state`

- **定义**：`def login_state(self, env = None)`
- **定义位置**：`platform/host/dialects/qoder.py:219`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L219)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `env` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：查命令行登录状态。
- **主要调用**：`config_dir`、`is_dir`、`any`、`iterdir`、`bool`、`str`

<details><summary>docstring / 说明原文</summary>

```text
查命令行登录状态。

判据：配置目录下的 `.auth` 目录存在且非空（Antumi 源码的登出脚本删的就是它，
本机 ~/.qoder-cn/.auth 也是这个形状）。**这是按源码形状推断，不是实跑登录态查询**；
CLI 自带的 `qoderclicn status -o json`（回 logged_in）本 dialect 没用。

返回 {"logged_in": bool, "config_dir": str, "reason": str, "source": str}。
```
</details>


<a id="fn-10"></a>
### `QoderDialect.ensure_logged_in`

- **定义**：`def ensure_logged_in(self, env = None)`
- **定义位置**：`platform/host/dialects/qoder.py:246`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L246)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `env` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 state`
- **作用**：未登录就抛明确错误（带「未登录」字样与下一步提示）。
- **主要调用**：`login_state`、`PlatformError`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
未登录就抛明确错误（带「未登录」字样与下一步提示）。
```
</details>


<a id="fn-11"></a>
### `QoderDialect.is_auth_required_error`

- **定义**：`def is_auth_required_error(message)`
- **定义位置**：`platform/host/dialects/qoder.py:263`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L263)）
- **种类与所属**：静态方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：从错误文本里认「未登录」（实测：-32000 Authentication required）。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
从错误文本里认「未登录」（实测：-32000 Authentication required）。
```
</details>


<a id="fn-12"></a>
### `QoderDialect.auth_required_error`

- **定义**：`def auth_required_error(self, message = None)`
- **定义位置**：`platform/host/dialects/qoder.py:268`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L268)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `message` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `PlatformError()`
- **作用**：把对端的未登录错误翻译成平台错误（含「未登录」与下一步）。
- **主要调用**：`PlatformError`、`str`

<details><summary>docstring / 说明原文</summary>

```text
把对端的未登录错误翻译成平台错误（含「未登录」与下一步）。
```
</details>


<a id="fn-13"></a>
### `QoderDialect.is_session_lost_error`

- **定义**：`def is_session_lost_error(self, message)`
- **定义位置**：`platform/host/dialects/qoder.py:289`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L289)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：是不是会话丢失（Invalid session identifier）。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
是不是会话丢失（Invalid session identifier）。
```
</details>


<a id="fn-14"></a>
### `QoderDialect.session_lost_handoff`

- **定义**：`def session_lost_handoff(self, message = None)`
- **定义位置**：`platform/host/dialects/qoder.py:293`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L293)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `message` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：会话丢失 → handoff 的结论（平台据此换路径，不把整条命令判死）。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
会话丢失 → handoff 的结论（平台据此换路径，不把整条命令判死）。
```
</details>


<a id="fn-15"></a>
### `QoderDialect.cancel_grace`

- **定义**：`def cancel_grace(self, clock = None)`
- **定义位置**：`platform/host/dialects/qoder.py:304`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L304)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `clock` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `CancelGrace()`
- **作用**：新建一个取消宽限计时器（时钟可注入）。
- **主要调用**：`CancelGrace`

<details><summary>docstring / 说明原文</summary>

```text
新建一个取消宽限计时器（时钟可注入）。
```
</details>


<a id="fn-16"></a>
### `QoderDialect.cancel_grace_expired`

- **定义**：`def cancel_grace_expired(cls, elapsed, grace = CANCEL_GRACE_SECONDS)`
- **定义位置**：`platform/host/dialects/qoder.py:309`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L309)）
- **种类与所属**：类方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `elapsed` | — | — | 位置参数 | 是 | — |
  | `grace` | — | `CANCEL_GRACE_SECONDS` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：纯函数判定：取消后过了这么多秒，是否可以终止。
- **主要调用**：`float`

<details><summary>docstring / 说明原文</summary>

```text
纯函数判定：取消后过了这么多秒，是否可以终止。
```
</details>


<a id="fn-17"></a>
### `QoderDialect.cancel_grace_remaining`

- **定义**：`def cancel_grace_remaining(cls, elapsed, grace = CANCEL_GRACE_SECONDS)`
- **定义位置**：`platform/host/dialects/qoder.py:314`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L314)）
- **种类与所属**：类方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `elapsed` | — | — | 位置参数 | 是 | — |
  | `grace` | — | `CANCEL_GRACE_SECONDS` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `max()`
- **作用**：纯函数判定：还剩多少秒宽限。
- **主要调用**：`max`、`float`

<details><summary>docstring / 说明原文</summary>

```text
纯函数判定：还剩多少秒宽限。
```
</details>


<a id="fn-18"></a>
### `QoderDialect.initialize_params`

- **定义**：`def initialize_params(self) -> dict`
- **定义位置**：`platform/host/dialects/qoder.py:320`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L320)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.initialize_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：initialize 参数。

<details><summary>docstring / 说明原文</summary>

```text
initialize 参数。

形状与 Kimi 相同（protocolVersion 1 + clientCapabilities.fs + clientInfo）。
**不声明 elicitation**：platform/host/acp.py 目前不接管 elicitation/create
（固定回 -32601），声明了也答不了。
```
</details>


<a id="fn-19"></a>
### `QoderDialect.session_new_params`

- **定义**：`def session_new_params(self, cwd, mcp_servers) -> dict`
- **定义位置**：`platform/host/dialects/qoder.py:336`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L336)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.session_new_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `mcp_servers` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/new 参数：cwd + mcpServers（实测 probe 就是这个形状）。
- **主要调用**：`str`、`_normalize_server`

<details><summary>docstring / 说明原文</summary>

```text
session/new 参数：cwd + mcpServers（实测 probe 就是这个形状）。
```
</details>


<a id="fn-20"></a>
### `QoderDialect.resume_params`

- **定义**：`def resume_params(self, session_id, cwd, mcp_servers) -> dict`
- **定义位置**：`platform/host/dialects/qoder.py:343`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L343)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `mcp_servers` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/resume 参数：{cwd, sessionId, mcpServers}（Antumi 实机录制形状）。
- **主要调用**：`str`、`_normalize_server`

<details><summary>docstring / 说明原文</summary>

```text
session/resume 参数：{cwd, sessionId, mcpServers}（Antumi 实机录制形状）。
```
</details>


<a id="fn-21"></a>
### `QoderDialect.prompt_params`

- **定义**：`def prompt_params(self, session_id, text) -> dict`
- **定义位置**：`platform/host/dialects/qoder.py:351`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L351)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.prompt_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/prompt 参数：sessionId + 内容块数组（实测 probe 形状）。

<details><summary>docstring / 说明原文</summary>

```text
session/prompt 参数：sessionId + 内容块数组（实测 probe 形状）。
```
</details>


<a id="fn-22"></a>
### `QoderDialect.cancel_params`

- **定义**：`def cancel_params(self, session_id) -> dict`
- **定义位置**：`platform/host/dialects/qoder.py:358`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L358)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.cancel_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/cancel 参数：sessionId（Antumi 实机录制形状）。

<details><summary>docstring / 说明原文</summary>

```text
session/cancel 参数：sessionId（Antumi 实机录制形状）。
```
</details>


<a id="fn-23"></a>
### `QoderDialect.set_mode_params`

- **定义**：`def set_mode_params(self, session_id, mode) -> dict`
- **定义位置**：`platform/host/dialects/qoder.py:362`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L362)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.set_mode_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/set_mode 参数。
- **主要调用**：`lower`、`PlatformError`、`get`、`join`、`sorted`、`set`、`values`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
session/set_mode 参数。

平台模式 → Qoder 会话模式（显式映射，见 MODE_MAP）。
**plan 不许静默降级**：Qoder 没有 plan 模式，这里抛错，让调用方
（runner 的模式锁）记下「不支持」并走 ask ＋ 拒写补偿档。
```
</details>


<a id="fn-24"></a>
### `QoderDialect.parse_update`

- **定义**：`def parse_update(self, update) -> list`
- **定义位置**：`platform/host/dialects/qoder.py:398`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L398)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.parse_update`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `update` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list`
- **作用**：把一条 session/update 的 update 对象解析成事件规格列表。
- **主要调用**：`isinstance`、`get`、`tool_name`、`is_question_update`、`question_payload`

<details><summary>docstring / 说明原文</summary>

```text
把一条 session/update 的 update 对象解析成事件规格列表。

实测到的 kind：agent_message_chunk / agent_thought_chunk / tool_call /
tool_call_update / available_commands_update。其余 kind 不丢，原样记成
acp.session.update（沿用 Kimi 的处理方式，事件类型不新增）。
```
</details>


<a id="fn-25"></a>
### `QoderDialect.tool_name`

- **定义**：`def tool_name(self, update)`
- **定义位置**：`platform/host/dialects/qoder.py:477`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L477)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `update` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 name | str | 变量 title | 变量 tool_name`
- **作用**：工具名（实测：Qoder 的 tool_call 常不带 name，名字在 title 或 rawInput.toolName）。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
工具名（实测：Qoder 的 tool_call 常不带 name，名字在 title 或 rawInput.toolName）。

顺序：显式 name → title=="Ask user" 归一成 AskUserQuestion →
rawInput.toolName（MCP 工具的 mcp__server__tool）→ title → None。
```
</details>


<a id="fn-26"></a>
### `QoderDialect.is_question_update`

- **定义**：`def is_question_update(self, update) -> bool`
- **定义位置**：`platform/host/dialects/qoder.py:500`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L500)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `update` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：这条 update 是不是提问（实测：tool_call 的 title 是 "Ask user"）。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
这条 update 是不是提问（实测：tool_call 的 title 是 "Ask user"）。
```
</details>


<a id="fn-27"></a>
### `QoderDialect.question_payload`

- **定义**：`def question_payload(self, update)`
- **定义位置**：`platform/host/dialects/qoder.py:515`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L515)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `update` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | dict`
- **作用**：从提问的 tool_call 里取出问题（实测 rawInput.questions 形状）。
- **主要调用**：`isinstance`、`get`、`append`

<details><summary>docstring / 说明原文</summary>

```text
从提问的 tool_call 里取出问题（实测 rawInput.questions 形状）。

形状 [{header, question, multiSelect, options:[{label, description}]}]。
```
</details>


<a id="fn-28"></a>
### `QoderDialect.question_from_request`

- **定义**：`def question_from_request(self, params)`
- **定义位置**：`platform/host/dialects/qoder.py:549`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L549)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | dict`
- **作用**：从 elicitation/create 表单请求里取出问题（Antumi 实机录制形状）。
- **主要调用**：`isinstance`、`get`、`items`、`append`

<details><summary>docstring / 说明原文</summary>

```text
从 elicitation/create 表单请求里取出问题（Antumi 实机录制形状）。

Qoder 的表单：message="Answer Questions"，requestedSchema.properties 里
每个字段带 title/description/oneOf；**问题写在字段描述里**（v6 第 3.4 节）。
```
</details>


<a id="fn-29"></a>
### `QoderDialect.is_question_request`

- **定义**：`def is_question_request(self, params) -> bool`
- **定义位置**：`platform/host/dialects/qoder.py:579`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L579)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：这个反向请求是不是提问表单。
- **主要调用**：`question_from_request`

<details><summary>docstring / 说明原文</summary>

```text
这个反向请求是不是提问表单。
```
</details>


<a id="fn-30"></a>
### `QoderDialect.permission_options`

- **定义**：`def permission_options(self, params) -> list`
- **定义位置**：`platform/host/dialects/qoder.py:585`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L585)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.permission_options`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list | list/生成器`
- **作用**：取出 session/request_permission 的选项列表。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
取出 session/request_permission 的选项列表。

实测 Qoder 的选项 kind：allow_always / allow_once / reject_once。
```
</details>


<a id="fn-31"></a>
### `QoderDialect.allow_option`

- **定义**：`def allow_option(self, options) -> dict`
- **定义位置**：`platform/host/dialects/qoder.py:597`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L597)）
- **种类与所属**：方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `options` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 item | dict`
- **作用**：从选项里挑一个允许类选项（Qoder 实测 kind 以 allow 开头）。
- **主要调用**：`isinstance`、`str`、`get`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
从选项里挑一个允许类选项（Qoder 实测 kind 以 allow 开头）。
```
</details>


<a id="fn-32"></a>
### `QoderDialect._normalize_server`

- **定义**：`def _normalize_server(item) -> dict`
- **定义位置**：`platform/host/dialects/qoder.py:610`（[查看源码](../../../../../../platform/host/dialects/qoder.py#L610)）
- **种类与所属**：静态方法，属于类 `QoderDialect`（[QoderDialect](qoder.py.md#cls-1)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：把一个 MCP server 条目整成实测的形状。
- **主要调用**：`isinstance`、`TypeError`、`type`、`get`、`items`、`str`
- **可能抛出**：`TypeError`

<details><summary>docstring / 说明原文</summary>

```text
把一个 MCP server 条目整成实测的形状。

name / command / args / env，其中 env 是 {"name","value"} 的数组。
```
</details>
