# `platform/host/zcode.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/host/zcode.py) · 行数 600 · 类 2 · 函数/方法 23

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/zcode.py`
- **语言/类型**：python
- **行数**：600
- **模块用途**：ZCode 专用驱动（M9-T1）：ZCode 不说 ACP，走自己的 v4 协议。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
ZCode 专用驱动（M9-T1）：ZCode 不说 ACP，走自己的 v4 协议。

协议形状来源（不凭印象编）：
  - 主会话用 tests/probes/m9_zcode_round.py / m9_zcode_model_round.py 在真实
    ZCode 0.18.3 上实跑过（证据 tests/probes/logs/m9/zcode-round.json）；
  - Antumi 源码 reference/repos/antumi/packages/core/src/agents/zcode/zcode-app-server.ts。

要点：
- 起 zcode app-server --stdio；v4/command createSession → session/resume → v4/conversation/subscribe；
- 反向请求必须**显式应答**（回错误也行，拖着不答会重试到超时）：
    session/requestRuntimePreferences → 回 preferences 对象；
    其余（requestOfficialMcpAuthHeaders / session/readReplyLanguage /
    interaction/requestCredentialCipher / interaction/requestPermission …）→ 明确应答；
- 分片帧（kind=fragment + dataBase64）必须按序重组；缺片要报错，不许拿半截帧当完整帧；
- 选模型 createSession 时不许带；会话建立后用 switchModelConfig（thought 必给），
  accepted 不算数——要等更晚 revision 的 state 里 config.model 真的变了；
- 只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`base64`、`json`、`os`、`queue`、`subprocess`、`sys`、`threading`、`time`、`uuid`、`dataclasses`、`core.errors`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 35 |
| `__all__` | — | `['ZCodeSession', 'ZCodeTurn', 'MODE_MAP', 'RUNTIME_PREFS', 'CLIENT_ID']` | 41 |
| `CLIENT_ID` | — | `'model-cafe'` | 43 |
| `RUNTIME_PREFS` | — | `{'additionalDirectories': [], 'nativeSearchEnhancementsEnabled': False, 'toolSearchMode':…` | 44 |
| `MODE_MAP` | — | `{'ask': 'ask', 'readonly': 'readOnly', 'plan': 'plan', 'edit': 'acceptEdits', 'auto': 'au…` | 51 |
| `ALLOWED_MODES` | — | `tuple(sorted(MODE_MAP.values()))` | 59 |
| `DEFAULT_THOUGHT` | — | `'max'` | 60 |

## 类与继承

<a id="cls-0"></a>
### `ZCodeTurn`

- **定义位置**：`platform/host/zcode.py:64`（[查看源码](../../../../../platform/host/zcode.py#L64)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass`
- **所属文件**：[`platform/host/zcode.py`](zcode.py.md)
- **作用**：类 `ZCodeTurn`
- **类属性/常量**：`status` = `str`、`text` = `str`、`session_id` = `str | None`、`event_refs` = `list`、`usage` = `dict | None`、`error` = `dict | None`、`stop_reason` = `str | None`
- **方法**：无


<a id="cls-1"></a>
### `ZCodeSession`

- **定义位置**：`platform/host/zcode.py:78`（[查看源码](../../../../../platform/host/zcode.py#L78)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/zcode.py`](zcode.py.md)
- **作用**：一次 ZCode 会话。对外形状尽量与 AcpSession 对齐。
- **方法**（22）：`__init__`、`frames_path`、`_write_frame`、`_emit`、`start`、`_zcode_mcp_server`、`_switch_model`、`_send`、`_request`、`_command`、`_read_stderr`、`_read_stdout`、`_handle_reverse`、`_answer_permission`、`_handle_notification`、`_handle_fragment`、`_consume_conversation_frame`、`_collect_text`、`prompt`、`set_mode`、`cancel`、`close`

<details><summary>docstring / 说明原文</summary>

```text
一次 ZCode 会话。对外形状尽量与 AcpSession 对齐。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_dumps`

- **定义**：`def _dumps(obj)`
- **定义位置**：`platform/host/zcode.py:74`（[查看源码](../../../../../platform/host/zcode.py#L74)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dumps()`
- **作用**：内部辅助 dumps（主要调用 `dumps`；返回 dumps()）
- **主要调用**：`dumps`


<a id="fn-1"></a>
### `ZCodeSession.__init__`

- **定义**：`def __init__(self, *, harness = 'zcode', argv = None, cwd, env = None, dialect = None, permission_policy = None, events = None, run_id = None, stage_id = None, attempt_id = None, agent_id = None, mcp_servers = None, timeouts = None, model = None, mode = None, **kwargs)`
- **定义位置**：`platform/host/zcode.py:81`（[查看源码](../../../../../platform/host/zcode.py#L81)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `harness` | — | `'zcode'` | 仅关键字参数 | 否 | — |
  | `argv` | — | `None` | 仅关键字参数 | 否 | — |
  | `cwd` | — | — | 仅关键字参数 | 是 | — |
  | `env` | — | `None` | 仅关键字参数 | 否 | — |
  | `dialect` | — | `None` | 仅关键字参数 | 否 | — |
  | `permission_policy` | — | `None` | 仅关键字参数 | 否 | — |
  | `events` | — | `None` | 仅关键字参数 | 否 | — |
  | `run_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `stage_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `attempt_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `agent_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `mcp_servers` | — | `None` | 仅关键字参数 | 否 | — |
  | `timeouts` | — | `None` | 仅关键字参数 | 否 | — |
  | `model` | — | `None` | 仅关键字参数 | 否 | — |
  | `mode` | — | `None` | 仅关键字参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `ZCodeSession` 实例
- **主要调用**：`list`、`str`、`dict`、`update`、`Lock`、`Event`


<a id="fn-2"></a>
### `ZCodeSession.frames_path`

- **定义**：`def frames_path(self)`
- **定义位置**：`platform/host/zcode.py:130`（[查看源码](../../../../../platform/host/zcode.py#L130)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：方法 frames path（主要调用 `Path`、`mirror_path`、`str`；返回 表达式）
- **主要调用**：`Path`、`mirror_path`、`str`


<a id="fn-3"></a>
### `ZCodeSession._write_frame`

- **定义**：`def _write_frame(self, direction, frame)`
- **定义位置**：`platform/host/zcode.py:142`（[查看源码](../../../../../platform/host/zcode.py#L142)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `direction` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 write frame（主要调用 `write`、`_dumps`、`strftime`、`flush`）
- **主要调用**：`write`、`_dumps`、`strftime`、`flush`


<a id="fn-4"></a>
### `ZCodeSession._emit`

- **定义**：`def _emit(self, event_type, payload)`
- **定义位置**：`platform/host/zcode.py:153`（[查看源码](../../../../../platform/host/zcode.py#L153)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 ev`
- **作用**：内部辅助 emit（主要调用 `append`、`getattr`；返回 None/变量 ev）
- **主要调用**：`append`、`getattr`


<a id="fn-5"></a>
### `ZCodeSession.start`

- **定义**：`def start(self)`
- **定义位置**：`platform/host/zcode.py:168`（[查看源码](../../../../../platform/host/zcode.py#L168)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 self`
- **作用**：方法 start（主要调用 `frames_path`、`mkdir`、`open`、`Popen`；返回 变量 self）
- **主要调用**：`frames_path`、`mkdir`、`open`、`Popen`、`PlatformError`、`Thread`、`_emit`、`list`、`getattr`、`get`、`_zcode_mcp_server`、`_command`
- **可能抛出**：`PlatformError`


<a id="fn-6"></a>
### `ZCodeSession._zcode_mcp_server`

- **定义**：`def _zcode_mcp_server(item)`
- **定义位置**：`platform/host/zcode.py:251`（[查看源码](../../../../../platform/host/zcode.py#L251)）
- **种类与所属**：静态方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `item` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 item | dict`
- **作用**：runner 给的是 {name, command, args, env:{k:v}}；ZCode 要 env 数组。
- **主要调用**：`isinstance`、`get`、`str`、`items`、`list`

<details><summary>docstring / 说明原文</summary>

```text
runner 给的是 {name, command, args, env:{k:v}}；ZCode 要 env 数组。
```
</details>


<a id="fn-7"></a>
### `ZCodeSession._switch_model`

- **定义**：`def _switch_model(self, target)`
- **定义位置**：`platform/host/zcode.py:267`（[查看源码](../../../../../platform/host/zcode.py#L267)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `target` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：switchModelConfig：thought 必给；accepted 不等于生效，要等 state 变。
- **主要调用**：`PlatformError`、`str`、`_command`、`isinstance`、`get`、`_dumps`、`time`、`sleep`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
switchModelConfig：thought 必给；accepted 不等于生效，要等 state 变。
```
</details>


<a id="fn-8"></a>
### `ZCodeSession._send`

- **定义**：`def _send(self, obj)`
- **定义位置**：`platform/host/zcode.py:298`（[查看源码](../../../../../platform/host/zcode.py#L298)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 send（主要调用 `write`、`_dumps`、`flush`、`_write_frame`）
- **主要调用**：`write`、`_dumps`、`flush`、`_write_frame`


<a id="fn-9"></a>
### `ZCodeSession._request`

- **定义**：`def _request(self, method, params, timeout = 40.0)`
- **定义位置**：`platform/host/zcode.py:310`（[查看源码](../../../../../platform/host/zcode.py#L310)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `40.0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `get()`
- **作用**：内部辅助 request（主要调用 `uuid4`、`Queue`、`_send`、`get`；返回 get()）
- **主要调用**：`uuid4`、`Queue`、`_send`、`get`、`pop`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-10"></a>
### `ZCodeSession._command`

- **定义**：`def _command(self, ctype, payload, timeout = 40.0, extra = None)`
- **定义位置**：`platform/host/zcode.py:327`（[查看源码](../../../../../platform/host/zcode.py#L327)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `ctype` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `40.0` | 位置参数 | 否 | — |
  | `extra` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `_request()`
- **作用**：内部辅助 command（主要调用 `str`、`uuid4`、`int`、`time`；返回 _request()）
- **主要调用**：`str`、`uuid4`、`int`、`time`、`update`、`_request`


<a id="fn-11"></a>
### `ZCodeSession._read_stderr`

- **定义**：`def _read_stderr(self)`
- **定义位置**：`platform/host/zcode.py:340`（[查看源码](../../../../../platform/host/zcode.py#L340)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 read stderr


<a id="fn-12"></a>
### `ZCodeSession._read_stdout`

- **定义**：`def _read_stdout(self)`
- **定义位置**：`platform/host/zcode.py:350`（[查看源码](../../../../../platform/host/zcode.py#L350)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 read stdout（主要调用 `strip`、`loads`、`_write_frame`、`isinstance`）
- **主要调用**：`strip`、`loads`、`_write_frame`、`isinstance`、`get`、`_handle_reverse`、`pop`、`str`、`put`、`_handle_notification`、`set`、`list`


<a id="fn-13"></a>
### `ZCodeSession._handle_reverse`

- **定义**：`def _handle_reverse(self, frame)`
- **定义位置**：`platform/host/zcode.py:382`（[查看源码](../../../../../platform/host/zcode.py#L382)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 handle reverse（主要调用 `get`、`append`、`str`、`_send`）
- **主要调用**：`get`、`append`、`str`、`_send`、`dict`、`_answer_permission`


<a id="fn-14"></a>
### `ZCodeSession._answer_permission`

- **定义**：`def _answer_permission(self, frame, params)`
- **定义位置**：`platform/host/zcode.py:398`（[查看源码](../../../../../platform/host/zcode.py#L398)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 answer permission（主要调用 `permission_policy`、`isinstance`、`get`、`_send`）
- **主要调用**：`permission_policy`、`isinstance`、`get`、`_send`


<a id="fn-15"></a>
### `ZCodeSession._handle_notification`

- **定义**：`def _handle_notification(self, frame)`
- **定义位置**：`platform/host/zcode.py:417`（[查看源码](../../../../../platform/host/zcode.py#L417)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 handle notification（主要调用 `get`、`_handle_fragment`、`isinstance`、`_consume_conversation_frame`）
- **主要调用**：`get`、`_handle_fragment`、`isinstance`、`_consume_conversation_frame`


<a id="fn-16"></a>
### `ZCodeSession._handle_fragment`

- **定义**：`def _handle_fragment(self, params)`
- **定义位置**：`platform/host/zcode.py:429`（[查看源码](../../../../../platform/host/zcode.py#L429)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：分片重组：按 fragmentId 分组、按 index 排序；缺片要报错。
- **主要调用**：`get`、`append`、`_dumps`、`setdefault`、`str`、`int`、`len`、`range`、`b64decode`、`loads`、`_consume_conversation_frame`

<details><summary>docstring / 说明原文</summary>

```text
分片重组：按 fragmentId 分组、按 index 排序；缺片要报错。
```
</details>


<a id="fn-17"></a>
### `ZCodeSession._consume_conversation_frame`

- **定义**：`def _consume_conversation_frame(self, inner)`
- **定义位置**：`platform/host/zcode.py:458`（[查看源码](../../../../../platform/host/zcode.py#L458)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `inner` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 consume conversation frame（主要调用 `isinstance`、`get`、`append`、`startswith`）
- **主要调用**：`isinstance`、`get`、`append`、`startswith`、`set`、`str`


<a id="fn-18"></a>
### `ZCodeSession._collect_text`

- **定义**：`def _collect_text(self)`
- **定义位置**：`platform/host/zcode.py:493`（[查看源码](../../../../../platform/host/zcode.py#L493)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：内部辅助 collect text（主要调用 `isinstance`、`get`、`append`、`join`；返回 join()）
- **主要调用**：`isinstance`、`get`、`append`、`join`


<a id="fn-19"></a>
### `ZCodeSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`platform/host/zcode.py:508`（[查看源码](../../../../../platform/host/zcode.py#L508)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `ZCodeTurn()`
- **作用**：方法 prompt（主要调用 `PlatformError`、`clear`、`_emit`、`str`；返回 ZCodeTurn()）
- **主要调用**：`PlatformError`、`clear`、`_emit`、`str`、`len`、`_command`、`float`、`get`、`wait`、`isinstance`、`any`、`startswith`
- **可能抛出**：`PlatformError`


<a id="fn-20"></a>
### `ZCodeSession.set_mode`

- **定义**：`def set_mode(self, mode_id)`
- **定义位置**：`platform/host/zcode.py:552`（[查看源码](../../../../../platform/host/zcode.py#L552)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：切会话模式。形状按源码写，**未实测**（M9 契约第 3 节）。
- **主要调用**：`get`、`str`、`_command`、`isinstance`、`PlatformError`、`_dumps`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
切会话模式。形状按源码写，**未实测**（M9 契约第 3 节）。
```
</details>


<a id="fn-21"></a>
### `ZCodeSession.cancel`

- **定义**：`def cancel(self)`
- **定义位置**：`platform/host/zcode.py:567`（[查看源码](../../../../../platform/host/zcode.py#L567)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 cancel（主要调用 `_send`）
- **主要调用**：`_send`


<a id="fn-22"></a>
### `ZCodeSession.close`

- **定义**：`def close(self)`
- **定义位置**：`platform/host/zcode.py:574`（[查看源码](../../../../../platform/host/zcode.py#L574)）
- **种类与所属**：方法，属于类 `ZCodeSession`（[ZCodeSession](zcode.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `close`、`terminate`、`wait`、`kill`）
- **主要调用**：`close`、`terminate`、`wait`、`kill`、`_emit`、`getattr`
