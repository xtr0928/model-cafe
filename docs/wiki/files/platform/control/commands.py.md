# `platform/control/commands.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/control/commands.py) · 行数 774 · 类 1 · 函数/方法 22

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/control/commands.py`
- **语言/类型**：python
- **行数**：774
- **模块用途**：命令核心：规范化哈希、风险分类、命令状态机与 CommandStore（M5 契约第 3、4、9、13 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
命令核心：规范化哈希、风险分类、命令状态机与 CommandStore（M5 契约第 3、4、9、13 节）。

规矩：

- 三个分类表是封闭的：RISK（可执行）、REGISTERED_REFUSED（登记但拒绝执行）、
  FORBIDDEN（L3 高权限与非法绕过，永远拒绝）。
- 两个哈希都用规范化 JSON（键排序、无空白、sha256）：
  request_hash 覆盖整个请求体（幂等判定用）；
  action_hash 只覆盖 {type, target, params, expected_revision, dry_run}
  （人类批准绑的是它，command_id／requester／reason 不进哈希）。
- 投影表 commands 建在 EventStore 的同一个 platform.db 里，
  每次状态变化与对应事件在同一个 SQLite 事务里落盘（照 runner/state.py）。
- 落盘的 params、result、error 一律先过 core.events.redact；
  command.proposed 的 payload 只放 params_keys，不放 params 的值。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`re`、`datetime`、`core.errors`、`core.events`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_REVISION_RE` | — | `re.compile('^sha256:[0-9a-fA-F]{64}$')` | 33 |
| `_REVISION_UNKNOWN` | — | `'sha256:unknown'` | 34 |
| `SECRET_PARAM_KEYS` | — | `frozenset({'token', 'api_key', 'password', 'secret', 'authorization'})` | 37 |
| `DEFAULT_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 41 |
| `RISK` | — | `{'run.validate': 'L1', 'binding.propose_update': 'L1', 'run.start': 'L2', 'run.cancel': '…` | 83 |
| `REGISTERED_REFUSED` | — | `{'agent.cancel': 'Kimi 能力档案 steer = none，会话内中断未接线', 'stage.retry': '工头没有只重跑某个阶段的入口，需要 res…` | 94 |
| `FORBIDDEN` | — | `{'policy.update': 'l3', 'approval.policy.update': 'l3', 'bypass.enable': 'l3', 'secret.re…` | 102 |
| `ALLOWED_PARAMS` | — | `{'run.validate': {'flow_pkg', 'project', 'binding_path', 'profiles_dir'}, 'run.start': {'…` | 118 |
| `TARGET_KINDS` | — | `{'run', 'stage', 'binding', 'workflow'}` | 140 |
| `TARGET_KIND_BY_TYPE` | — | `{'run.validate': 'workflow', 'run.start': 'workflow', 'run.cancel': 'run', 'agent.send_gu…` | 142 |
| `COMMAND_STATES` | — | `('proposed', 'approved', 'executing', 'executed', 'failed', 'rejected', 'expired', 'confl…` | 153 |
| `TERMINAL_STATES` | — | `frozenset({'executed', 'failed', 'rejected', 'expired', 'conflict', 'cancelled'})` | 165 |
| `COMMAND_TRANSITIONS` | — | `{'proposed': {'approved', 'rejected', 'expired', 'conflict', 'cancelled'}, 'approved': {'…` | 169 |
| `EVENT_BY_STATE` | — | `{'approved': 'command.approved', 'executing': 'command.executing', 'executed': 'command.e…` | 177 |
| `NEXT_STEP_BY_REASON` | — | `{'not_implemented': '该能力尚未接线，M5 不提供执行器；等对应能力落地后再实现。', 'l3_forbidden': 'L3 命令在 M5 永远拒绝；请改用…` | 189 |

## 类与继承

<a id="cls-0"></a>
### `CommandStore`

- **定义位置**：`platform/control/commands.py:245`（[查看源码](../../../../../platform/control/commands.py#L245)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/control/commands.py`](commands.py.md)
- **作用**：命令投影与状态机。
- **方法**（11）：`__init__`、`_ensure_tables`、`_validate`、`_classify`、`propose`、`transition`、`get`、`list_commands`、`uniqueness_key`、`active_for`、`_row_to_dict`

<details><summary>docstring / 说明原文</summary>

```text
命令投影与状态机。

events 是 core.events.EventStore；commands 表建在它的 platform.db 里。
每次状态变化与对应事件在同一个事务里落盘（照 runner/state.py）。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `canonical_json`

- **定义**：`def canonical_json(value) -> str`
- **定义位置**：`platform/control/commands.py:44`（[查看源码](../../../../../platform/control/commands.py#L44)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `dumps()`
- **作用**：规范化 JSON：键排序、无空白、不转义非 ASCII。
- **主要调用**：`dumps`

<details><summary>docstring / 说明原文</summary>

```text
规范化 JSON：键排序、无空白、不转义非 ASCII。

值必须能 JSON 序列化，否则抛 TypeError。
```
</details>


<a id="fn-1"></a>
### `_sha256_of`

- **定义**：`def _sha256_of(value) -> str`
- **定义位置**：`platform/control/commands.py:52`（[查看源码](../../../../../platform/control/commands.py#L52)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：规范化后取 sha256，返回 "sha256:" 加 64 位小写十六进制。
- **主要调用**：`sha256`、`canonical_json`

<details><summary>docstring / 说明原文</summary>

```text
规范化后取 sha256，返回 "sha256:" 加 64 位小写十六进制。
```
</details>


<a id="fn-2"></a>
### `request_hash`

- **定义**：`def request_hash(request: dict) -> str`
- **定义位置**：`platform/control/commands.py:58`（[查看源码](../../../../../platform/control/commands.py#L58)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `request` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `_sha256_of()`
- **作用**：整个请求体的哈希：幂等判定用。
- **主要调用**：`_sha256_of`

<details><summary>docstring / 说明原文</summary>

```text
整个请求体的哈希：幂等判定用。
```
</details>


<a id="fn-3"></a>
### `action_hash`

- **定义**：`def action_hash(request: dict) -> str`
- **定义位置**：`platform/control/commands.py:63`（[查看源码](../../../../../platform/control/commands.py#L63)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `request` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `_sha256_of()`
- **作用**：动作哈希：人类批准绑的是它。
- **主要调用**：`_sha256_of`、`get`

<details><summary>docstring / 说明原文</summary>

```text
动作哈希：人类批准绑的是它。

只覆盖 type、target、params、expected_revision、dry_run；
command_id、requester、reason 不进哈希。
```
</details>


<a id="fn-4"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/control/commands.py:202`（[查看源码](../../../../../platform/control/commands.py#L202)）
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


<a id="fn-5"></a>
### `_dumps`

- **定义**：`def _dumps(obj) -> str`
- **定义位置**：`platform/control/commands.py:207`（[查看源码](../../../../../platform/control/commands.py#L207)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `dumps()`
- **作用**：落库用的 JSON 文本。
- **主要调用**：`dumps`

<details><summary>docstring / 说明原文</summary>

```text
落库用的 JSON 文本。
```
</details>


<a id="fn-6"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/control/commands.py:212`（[查看源码](../../../../../platform/control/commands.py#L212)）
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


<a id="fn-7"></a>
### `_is_digest`

- **定义**：`def _is_digest(value) -> bool`
- **定义位置**：`platform/control/commands.py:217`（[查看源码](../../../../../platform/control/commands.py#L217)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：expected_revision：sha256:<64 位十六进制> 或 sha256:unknown。
- **主要调用**：`isinstance`、`bool`、`match`

<details><summary>docstring / 说明原文</summary>

```text
expected_revision：sha256:<64 位十六进制> 或 sha256:unknown。
```
</details>


<a id="fn-8"></a>
### `_has_secret_key`

- **定义**：`def _has_secret_key(params: dict) -> bool`
- **定义位置**：`platform/control/commands.py:226`（[查看源码](../../../../../platform/control/commands.py#L226)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：params 里有没有密钥类键名（整词、忽略大小写）。
- **主要调用**：`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
params 里有没有密钥类键名（整词、忽略大小写）。

整词匹配：键名去掉大小写后与白名单完全相同才算命中，
这样 run.start 的 sync_token_env 这类合法键不会被误伤。
```
</details>


<a id="fn-9"></a>
### `_forbidden_explanation`

- **定义**：`def _forbidden_explanation(category: str) -> str`
- **定义位置**：`platform/control/commands.py:238`（[查看源码](../../../../../platform/control/commands.py#L238)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `category` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str`
- **作用**：FORBIDDEN 的类别说明。

<details><summary>docstring / 说明原文</summary>

```text
FORBIDDEN 的类别说明。
```
</details>


<a id="fn-10"></a>
### `CommandStore.__init__`

- **定义**：`def __init__(self, events)`
- **定义位置**：`platform/control/commands.py:252`（[查看源码](../../../../../platform/control/commands.py#L252)）
- **种类与所属**：方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `CommandStore` 实例
- **主要调用**：`_ensure_tables`


<a id="fn-11"></a>
### `CommandStore._ensure_tables`

- **定义**：`def _ensure_tables(self) -> None`
- **定义位置**：`platform/control/commands.py:258`（[查看源码](../../../../../platform/control/commands.py#L258)）
- **种类与所属**：方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 ensure tables（主要调用 `transaction`、`execute`）
- **主要调用**：`transaction`、`execute`


<a id="fn-12"></a>
### `CommandStore._validate`

- **定义**：`def _validate(request) -> tuple`
- **定义位置**：`platform/control/commands.py:295`（[查看源码](../../../../../platform/control/commands.py#L295)）
- **种类与所属**：静态方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `request` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：校验请求体。返回 (ok, 原因)。不合格的不建记录、不落事件。
- **主要调用**：`isinstance`、`_is_digest`、`canonical_json`

<details><summary>docstring / 说明原文</summary>

```text
校验请求体。返回 (ok, 原因)。不合格的不建记录、不落事件。
```
</details>


<a id="fn-13"></a>
### `CommandStore._classify`

- **定义**：`def _classify(request: dict) -> dict`
- **定义位置**：`platform/control/commands.py:356`（[查看源码](../../../../../platform/control/commands.py#L356)）
- **种类与所属**：静态方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `request` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `denied() | dict`
- **作用**：分类命令类型。
- **主要调用**：`action_hash`、`bool`、`dict`、`sorted`、`keys`、`denied`、`_has_secret_key`、`set`、`join`、`get`、`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
分类命令类型。

返回 {state, risk, reason, explanation, next_step, events}：
events 是 [(事件类型, payload 额外字段), ...]。
```
</details>


<a id="fn-14"></a>
### `CommandStore._classify.<locals>.denied`

- **定义**：`def denied(reason, explanation, next_step, risk = None)`
- **定义位置**：`platform/control/commands.py:379`（[查看源码](../../../../../platform/control/commands.py#L379)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `reason` | — | — | 位置参数 | 是 | — |
  | `explanation` | — | — | 位置参数 | 是 | — |
  | `next_step` | — | — | 位置参数 | 是 | — |
  | `risk` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 denied（主要调用 `dict`；返回 dict）
- **主要调用**：`dict`


<a id="fn-15"></a>
### `CommandStore.propose`

- **定义**：`def propose(self, request: dict) -> dict`
- **定义位置**：`platform/control/commands.py:491`（[查看源码](../../../../../platform/control/commands.py#L491)）
- **种类与所属**：方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `request` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：提议一条命令。
- **主要调用**：`_validate`、`request_hash`、`action_hash`、`_classify`、`get`、`_now_iso`、`redact`、`dict`、`transaction`、`execute`、`_row_to_dict`、`append`

<details><summary>docstring / 说明原文</summary>

```text
提议一条命令。

返回 {"ok": bool, "code": str, "command": dict|None, "reason": str|None}。
```
</details>


<a id="fn-16"></a>
### `CommandStore.transition`

- **定义**：`def transition(self, command_id, to_state, *, reason = None, result = None, error = None, actor = None, payload = None) -> dict`
- **定义位置**：`platform/control/commands.py:602`（[查看源码](../../../../../platform/control/commands.py#L602)）
- **种类与所属**：方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |
  | `to_state` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `reason` | — | `None` | 仅关键字参数 | 否 | — |
  | `result` | — | `None` | 仅关键字参数 | 否 | — |
  | `error` | — | `None` | 仅关键字参数 | 否 | — |
  | `actor` | — | `None` | 仅关键字参数 | 否 | — |
  | `payload` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `get()`
- **作用**：命令换状态：同事务里更新投影并追加对应事件。
- **主要调用**：`_fail`、`list`、`transaction`、`execute`、`get`、`set`、`redact`、`isinstance`、`update`、`_dumps`、`_now_iso`、`append`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
命令换状态：同事务里更新投影并追加对应事件。

非法迁移抛 PlatformError（PRECONDITION_FAILED）。
```
</details>


<a id="fn-17"></a>
### `CommandStore.get`

- **定义**：`def get(self, command_id) -> dict | None`
- **定义位置**：`platform/control/commands.py:693`（[查看源码](../../../../../platform/control/commands.py#L693)）
- **种类与所属**：方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict | None`；静态推断 `None | _row_to_dict()`
- **作用**：读一条命令的投影。不存在返回 None。
- **主要调用**：`transaction`、`execute`、`_row_to_dict`

<details><summary>docstring / 说明原文</summary>

```text
读一条命令的投影。不存在返回 None。
```
</details>


<a id="fn-18"></a>
### `CommandStore.list_commands`

- **定义**：`def list_commands(self, *, states = None, limit = 100) -> list`
- **定义位置**：`platform/control/commands.py:703`（[查看源码](../../../../../platform/control/commands.py#L703)）
- **种类与所属**：方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `states` | — | `None` | 仅关键字参数 | 否 | — |
  | `limit` | — | `100` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：列命令（按创建时间、command_id 升序）。
- **主要调用**：`list`、`join`、`tuple`、`int`、`transaction`、`execute`、`_row_to_dict`

<details><summary>docstring / 说明原文</summary>

```text
列命令（按创建时间、command_id 升序）。
```
</details>


<a id="fn-19"></a>
### `CommandStore.uniqueness_key`

- **定义**：`def uniqueness_key(self, command: dict) -> tuple`
- **定义位置**：`platform/control/commands.py:719`（[查看源码](../../../../../platform/control/commands.py#L719)）
- **种类与所属**：方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：目标的唯一性键。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
目标的唯一性键。

workflow 目标带上 project；其余按目标种类与 id。
```
</details>


<a id="fn-20"></a>
### `CommandStore.active_for`

- **定义**：`def active_for(self, key: tuple) -> list`
- **定义位置**：`platform/control/commands.py:732`（[查看源码](../../../../../platform/control/commands.py#L732)）
- **种类与所属**：方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `key` | `tuple` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：某个唯一性键下状态不在终态的命令。
- **主要调用**：`tuple`、`list_commands`、`uniqueness_key`、`append`

<details><summary>docstring / 说明原文</summary>

```text
某个唯一性键下状态不在终态的命令。
```
</details>


<a id="fn-21"></a>
### `CommandStore._row_to_dict`

- **定义**：`def _row_to_dict(row) -> dict`
- **定义位置**：`platform/control/commands.py:746`（[查看源码](../../../../../platform/control/commands.py#L746)）
- **种类与所属**：静态方法，属于类 `CommandStore`（[CommandStore](commands.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：sqlite3.Row 转普通字典（JSON 列解开）。
- **主要调用**：`loads`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
sqlite3.Row 转普通字典（JSON 列解开）。

reason 是当前状态的 reason（与 runner/state.py 同一口径）：
提议时是请求里的审计理由或拒绝码，迁移时被迁移理由覆盖。
request_reason 永远保留请求体里的原始理由。
```
</details>
