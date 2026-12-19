# `platform/host/dialects/mcode.py`

[← Wiki 首页](../../../../README.md) · [文件索引](../../../../files-index.md) · [源码](../../../../../../platform/host/dialects/mcode.py) · 行数 515 · 类 1 · 函数/方法 20

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/dialects/mcode.py`
- **语言/类型**：python
- **行数**：515
- **模块用途**：MCode dialect：MiniMax Code（mcode）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
MCode dialect：MiniMax Code（mcode）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。

**证据分级**：

- 已实测（本机 2026-12-11，证据 tests/probes/logs/mcode2/probe.json）：
  - 入口 `mcode acp`（stdout 只走协议帧，日志写 stderr）。
  - initialize 回 protocolVersion 1、agentInfo `minimax-code` 0.8.8、
    agentCapabilities.sessionCapabilities {list/fork/resume/close}、
    promptCapabilities {image:true, embeddedContext:false}、
    _meta["minimax-code/extensions"].methods（含 session/activate、
    mcode/session/steer 等私有方法）。
  - session/new 回 sessionId、modes.availableModes {default, plan}、models、
    configOptions，其中 **permissionMode 是 config option**（不是会话模式）：
    id=permissionMode、category=`_permission`、当前值 `bypassPermissions`、
    可选值 {default("Ask"), auto("Auto"), bypassPermissions("Full access")}、
    _meta={"minimax-code/scope": "process"}。
  - 一轮 turn 回 stopReason=end_turn；实测到的 update kind：
    agent_message_chunk / agent_thought_chunk / tool_call / tool_call_update /
    session_info_update / available_commands_update / usage_update。
  - 工具调用形状：name 有值（如 run_code、grep）、kind、status、rawInput、rawOutput。
- 来自 v6 第 1.3、3.4、3.6、3.7 节与 M9 契约第 4 节（**未在本平台实跑**）：
  - 权限由 config option `permissionMode` 控制，**不是会话模式**；平台必须显式下发，
    不能靠默认（默认是 bypassPermissions，危险）。
  - 平台模式 → permissionMode 取值：ask→default、auto→auto、bypass→bypassPermissions。
  - 提问走 ACP 表单（elicitation/create）。
  - 续跑优先 resume。
  - `mcode exec` 只用于"不需要交互"的一次性只读阶段，且**必须配快照比对**；
    headless 不支持 ask 权限（--permission smart|full|off）。
- 来自 Antumi 源码（reference/repos/antumi/packages/core/src/agents/mcode/）：
  - dialect 用 permissionConfigId=`permissionMode`、preferResume=true、formQuestions=true；
    续跑走 session/resume。

**未实测、留待后续任务**：
  - session/set_mode 在 MCode 上能不能用（Antumi 的 MCode dialect 不用会话模式控权限，
    只用 config option），本 dialect 因此不把 MCode 的"平台只读档"映射到会话模式。
  - elicitation/create 表单在 MCode 上的具体字段（只按 ACP 通用形状写）。
  - session/resume 在 MCode 上的参数形状（只按 ACP 通用形状写）。
  - session/new 是否接受随请求下发的 config 选项（见 session_new_params 的注释）。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`sys`、`pathlib`、`core.errors`、`.`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_HERE` | — | `Path(__file__).resolve().parent` | 52 |
| `_PLATFORM_DIR` | — | `str(_HERE.parent.parent)` | 53 |
| `__all__` | — | `['MCodeDialect', 'PERMISSION_CONFIG_ID', 'PERMISSION_MODE_VALUES', 'SESSION_MODES']` | 61 |
| `CLIENT_NAME` | — | `'model-cafe'` | 70 |
| `CLIENT_VERSION` | — | `'0.1.0'` | 71 |
| `PERMISSION_CONFIG_ID` | — | `'permissionMode'` | 74 |
| `PERMISSION_MODE_VALUES` | — | `{'ask': 'default', 'auto': 'auto', 'bypass': 'bypassPermissions'}` | 78 |
| `SESSION_MODES` | — | `('default', 'plan')` | 85 |
| `EXEC_COMMAND` | — | `'mcode'` | 88 |
| `EXEC_ENTRY_ARGS` | — | `('exec',)` | 89 |

## 类与继承

<a id="cls-0"></a>
### `MCodeDialect`

- **定义位置**：`platform/host/dialects/mcode.py:92`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L92)）
- **继承自**：`AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）
- **所属文件**：[`platform/host/dialects/mcode.py`](mcode.py.md)
- **作用**：MiniMax Code 的 ACP dialect。
- **类属性/常量**：`name` = `'mcode'`、`BINARY_CANDIDATES` = `('mcode',)`、`ACP_ENTRY_ARGS` = `('acp',)`、`PERMISSION_CONFIG_ID` = `PERMISSION_CONFIG_ID`、`PERMISSION_MODE_VALUES` = `PERMISSION_MODE_VALUES`、`SESSION_MODES` = `SESSION_MODES`、`PREFER_RESUME` = `True`
- **方法**（20）：`__init__`、`permission_mode_value`、`startup_config_params`、`set_config_option_params`、`resolve_binary`、`launch_argv`、`exec_argv`、`exec_stage_allowed`、`initialize_params`、`session_new_params`、`resume_params`、`prompt_params`、`cancel_params`、`set_mode_params`、`parse_update`、`question_from_request`、`is_question_request`、`permission_options`、`allow_option`、`_normalize_server`

<details><summary>docstring / 说明原文</summary>

```text
MiniMax Code 的 ACP dialect。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `MCodeDialect.__init__`

- **定义**：`def __init__(self, client_name = CLIENT_NAME, client_version = CLIENT_VERSION, permission_mode = 'ask')`
- **定义位置**：`platform/host/dialects/mcode.py:115`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L115)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `client_name` | — | `CLIENT_NAME` | 位置参数 | 否 | — |
  | `client_version` | — | `CLIENT_VERSION` | 位置参数 | 否 | — |
  | `permission_mode` | — | `'ask'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `MCodeDialect` 实例


<a id="fn-1"></a>
### `MCodeDialect.permission_mode_value`

- **定义**：`def permission_mode_value(self, mode = None) -> str`
- **定义位置**：`platform/host/dialects/mcode.py:125`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L125)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `变量 value`
- **作用**：平台权限档 → MCode 的 permissionMode 取值。
- **主要调用**：`str`、`get`、`PlatformError`、`join`、`sorted`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
平台权限档 → MCode 的 permissionMode 取值。

ask→default、auto→auto、bypass→bypassPermissions。**不认识的档位抛错**，
不许瞎猜一个默认值。
```
</details>


<a id="fn-2"></a>
### `MCodeDialect.startup_config_params`

- **定义**：`def startup_config_params(self, session_id) -> list`
- **定义位置**：`platform/host/dialects/mcode.py:148`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L148)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.startup_config_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list`
- **作用**：握手后显式把 permissionMode 下发成 ask（default）。
- **主要调用**：`set_config_option_params`

<details><summary>docstring / 说明原文</summary>

```text
握手后显式把 permissionMode 下发成 ask（default）。

2026-12-15 实测（tests/probes/logs/m9/mcode-round.json）：session/new 的
configOptions 字段被对端忽略，会话仍停在 bypassPermissions；单独发
session/set_config_option 才真的变成 default（响应里的 currentValue 也是
default）。平台不跑 auto/yolo，所以启动一律用 ask，由平台权限策略裁决。
```
</details>


<a id="fn-3"></a>
### `MCodeDialect.set_config_option_params`

- **定义**：`def set_config_option_params(self, session_id, mode = None) -> dict`
- **定义位置**：`platform/host/dialects/mcode.py:158`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L158)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.set_config_option_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `mode` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/set_config_option 的参数：改 permissionMode。
- **主要调用**：`permission_mode_value`

<details><summary>docstring / 说明原文</summary>

```text
session/set_config_option 的参数：改 permissionMode。

形状 {sessionId, configId, value}（configId+value 这个形状在 Kimi 上实测通过，
见 tests/probes/logs/m7/kimi-config-option-probe.json；**MCode 上未实测**）。
平台当前驱动（platform/host/acp.py）还没有 set_config_option 的调用点，
这个方法先备着，后续驱动接上就用它。
```
</details>


<a id="fn-4"></a>
### `MCodeDialect.resolve_binary`

- **定义**：`def resolve_binary(cls, path = None, extra_dirs = None)`
- **定义位置**：`platform/host/dialects/mcode.py:175`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L175)）
- **种类与所属**：类方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `path` | — | `None` | 位置参数 | 否 | — |
  | `extra_dirs` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `str | None`
- **作用**：找 mcode 可执行文件，找不到返回 None。
- **主要调用**：`get`、`str`、`strip`、`append`、`Path`、`is_file`、`access`

<details><summary>docstring / 说明原文</summary>

```text
找 mcode 可执行文件，找不到返回 None。
```
</details>


<a id="fn-5"></a>
### `MCodeDialect.launch_argv`

- **定义**：`def launch_argv(cls, binary = None)`
- **定义位置**：`platform/host/dialects/mcode.py:196`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L196)）
- **种类与所属**：类方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `binary` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：起 ACP 进程的 argv：<二进制> acp。
- **主要调用**：`str`、`list`

<details><summary>docstring / 说明原文</summary>

```text
起 ACP 进程的 argv：<二进制> acp。
```
</details>


<a id="fn-6"></a>
### `MCodeDialect.exec_argv`

- **定义**：`def exec_argv(cls, binary = None, prompt = None, extra_args = None)`
- **定义位置**：`platform/host/dialects/mcode.py:203`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L203)）
- **种类与所属**：类方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `binary` | — | `None` | 位置参数 | 否 | — |
  | `prompt` | — | `None` | 位置参数 | 否 | — |
  | `extra_args` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 argv`
- **作用**：一次性只读阶段的 argv：mcode exec [prompt]。
- **主要调用**：`str`、`list`、`append`、`extend`

<details><summary>docstring / 说明原文</summary>

```text
一次性只读阶段的 argv：mcode exec [prompt]。

**只用于"不需要交互"的一次性只读阶段，且必须配快照比对**
（v6 第 3.6 节）。headless 不支持 ask 权限：遇到待处理的问卷或权限请求会失败。
```
</details>


<a id="fn-7"></a>
### `MCodeDialect.exec_stage_allowed`

- **定义**：`def exec_stage_allowed(*, readonly, snapshot_compared)`
- **定义位置**：`platform/host/dialects/mcode.py:218`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L218)）
- **种类与所属**：静态方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `readonly` | — | — | 仅关键字参数 | 是 | — |
  | `snapshot_compared` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：exec 阶段能不能用：必须是只读阶段，且配了快照比对。

<details><summary>docstring / 说明原文</summary>

```text
exec 阶段能不能用：必须是只读阶段，且配了快照比对。

返回 (bool, reason)。两个条件缺一不可（v6 第 3.6 节）。
```
</details>


<a id="fn-8"></a>
### `MCodeDialect.initialize_params`

- **定义**：`def initialize_params(self) -> dict`
- **定义位置**：`platform/host/dialects/mcode.py:231`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L231)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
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


<a id="fn-9"></a>
### `MCodeDialect.session_new_params`

- **定义**：`def session_new_params(self, cwd, mcp_servers) -> dict`
- **定义位置**：`platform/host/dialects/mcode.py:247`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L247)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.session_new_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `mcp_servers` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 params`
- **作用**：session/new 参数：cwd + mcpServers，**外加 permissionMode 这个 config option**。
- **主要调用**：`str`、`_normalize_server`、`permission_mode_value`

<details><summary>docstring / 说明原文</summary>

```text
session/new 参数：cwd + mcpServers，**外加 permissionMode 这个 config option**。

任务书口径：permissionMode 作为 config option 出现在 session/new 的参数里。
**字段名未实测**：ACP 规范里 session/new 没有"随请求下发 config 选项"这一说，
这里是按任务书要求给的形状（configOptions: [{id, value}]）；
若 MCode 拒收这个字段，后续驱动改走 session/set_config_option
（见 set_config_option_params，形状同样未实测）。

为什么要显式带：实测 MCode 的 permissionMode 当前值是 bypassPermissions，
平台必须自己下发 ask（v6 第 3.3 节：不能靠默认）。
```
</details>


<a id="fn-10"></a>
### `MCodeDialect.resume_params`

- **定义**：`def resume_params(self, session_id, cwd, mcp_servers) -> dict`
- **定义位置**：`platform/host/dialects/mcode.py:271`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L271)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `mcp_servers` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/resume 参数（续跑优先 resume）。
- **主要调用**：`str`、`_normalize_server`

<details><summary>docstring / 说明原文</summary>

```text
session/resume 参数（续跑优先 resume）。

形状 {cwd, sessionId, mcpServers}，按 ACP 通用形状写，**MCode 上未实测**。
```
</details>


<a id="fn-11"></a>
### `MCodeDialect.prompt_params`

- **定义**：`def prompt_params(self, session_id, text) -> dict`
- **定义位置**：`platform/host/dialects/mcode.py:282`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L282)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.prompt_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/prompt 参数：sessionId + 内容块数组。

<details><summary>docstring / 说明原文</summary>

```text
session/prompt 参数：sessionId + 内容块数组。
```
</details>


<a id="fn-12"></a>
### `MCodeDialect.cancel_params`

- **定义**：`def cancel_params(self, session_id) -> dict`
- **定义位置**：`platform/host/dialects/mcode.py:289`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L289)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.cancel_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/cancel 参数：sessionId（按 ACP 通用形状，**MCode 上未实测**）。

<details><summary>docstring / 说明原文</summary>

```text
session/cancel 参数：sessionId（按 ACP 通用形状，**MCode 上未实测**）。
```
</details>


<a id="fn-13"></a>
### `MCodeDialect.set_mode_params`

- **定义**：`def set_mode_params(self, session_id, mode) -> dict`
- **定义位置**：`platform/host/dialects/mcode.py:293`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L293)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.set_mode_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：session/set_mode 参数。
- **主要调用**：`str`、`lower`、`PlatformError`、`join`、`list`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
session/set_mode 参数。

**MCode 的权限不靠会话模式**（靠 config option permissionMode），所以这里
不做平台档位的映射：
- `default` 原样透传（实测存在的会话模式）；
- `plan` 明确拒绝：MCode 的 plan 是"先出计划"，与平台只读档语义不同，
  平台只读档走 ask（permissionMode=default）＋ 平台拒写（v6 第 3.7 节）；
- 其余一律报错，不许静默当成别的模式。
```
</details>


<a id="fn-14"></a>
### `MCodeDialect.parse_update`

- **定义**：`def parse_update(self, update) -> list`
- **定义位置**：`platform/host/dialects/mcode.py:332`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L332)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.parse_update`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `update` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list`
- **作用**：把一条 session/update 的 update 对象解析成事件规格列表。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
把一条 session/update 的 update 对象解析成事件规格列表。

实测到的 kind：agent_message_chunk / agent_thought_chunk / tool_call /
tool_call_update / session_info_update / available_commands_update /
usage_update。未识别的 kind 不丢，原样记成 acp.session.update。

**usage_update 不单独抽 usage**：MCode 的 usage 字段形状没实测过
（Kimi 实测是 {"used","size"}），这里整条原样落进 acp.session.update 的
payload，信息不丢。
```
</details>


<a id="fn-15"></a>
### `MCodeDialect.question_from_request`

- **定义**：`def question_from_request(self, params)`
- **定义位置**：`platform/host/dialects/mcode.py:413`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L413)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | dict`
- **作用**：从 ACP 表单请求（elicitation/create）里取出问题。
- **主要调用**：`isinstance`、`get`、`items`、`append`

<details><summary>docstring / 说明原文</summary>

```text
从 ACP 表单请求（elicitation/create）里取出问题。

按 ACP 通用形状写：{mode: "form", message, requestedSchema: {properties: {...}}}，
字段的 description/title 是问题，oneOf/enum 是选项。
**MCode 上的具体字段未实测**（M1 的一轮实跑没抓到提问）。
```
</details>


<a id="fn-16"></a>
### `MCodeDialect.is_question_request`

- **定义**：`def is_question_request(self, params) -> bool`
- **定义位置**：`platform/host/dialects/mcode.py:447`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L447)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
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


<a id="fn-17"></a>
### `MCodeDialect.permission_options`

- **定义**：`def permission_options(self, params) -> list`
- **定义位置**：`platform/host/dialects/mcode.py:453`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L453)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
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

**MCode 上的选项 kind 未实测**（M1 的一轮实跑没收到过权限请求），这里只透传。
```
</details>


<a id="fn-18"></a>
### `MCodeDialect.allow_option`

- **定义**：`def allow_option(self, options) -> dict`
- **定义位置**：`platform/host/dialects/mcode.py:465`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L465)）
- **种类与所属**：方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `options` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 item | dict`
- **作用**：挑一个允许类选项。
- **主要调用**：`isinstance`、`str`、`get`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
挑一个允许类选项。

**未实测**：MCode 的选项 kind 没抓到。按 ACP 契约"允许类选项的 kind 以 allow 开头"
判定（同 Kimi 的处理），只读阶段默认 deny_all 时不走这条路径。
```
</details>


<a id="fn-19"></a>
### `MCodeDialect._normalize_server`

- **定义**：`def _normalize_server(item) -> dict`
- **定义位置**：`platform/host/dialects/mcode.py:482`（[查看源码](../../../../../../platform/host/dialects/mcode.py#L482)）
- **种类与所属**：静态方法，属于类 `MCodeDialect`（[MCodeDialect](mcode.py.md#cls-0)）；类基类：`AcpDialect`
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
