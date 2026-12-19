# `platform/control/approvals.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/control/approvals.py) · 行数 800 · 类 1 · 函数/方法 26

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/control/approvals.py`
- **语言/类型**：python
- **行数**：800
- **模块用途**：人工审批（M5 契约第 5、9、13.2、13.8 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
人工审批（M5 契约第 5、9、13.2、13.8 节）。

规矩：

- 审批表 approvals 建在 EventStore 的同一个 platform.db 里，用
  events.transaction()；状态变化与事件同事务（照 runner/state.py 与
  control/commands.py 的规矩）。
- **只有人类能批准**：actor.type 必须是 human，否则拒绝并落一条
  command.denied；批准人 id 与命令 requester id 相同且 requester.type 是
  human 时不许自批。
- 批准只对绑定的 action_hash 与 expected_revision 生效；命令体变了必须
  重新批准（action_hash_mismatch 时审批保持 pending，不许消耗）。
- **一次性**：mark_used 之后不能再用（approval_already_used）。
- **过期**：now 超过 expires_at → 审批与命令一起置 expired。
- request（建 pending 行）与 mark_used **不落事件**：封闭清单里没有对应
  的事件类型，command.proposed 与 command.approved 已经留痕。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`sys`、`datetime`、`control.commands`、`core.errors`、`core.events`、`core.ids`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 30 |
| `__all__` | — | `['APPROVAL_STATES', 'DEFAULT_TTL_SECONDS', 'MAX_TTL_SECONDS', 'MIN_TTL_SECONDS', 'Approva…` | 46 |
| `APPROVAL_STATES` | — | `('pending', 'granted', 'denied', 'used', 'expired')` | 55 |
| `DEFAULT_TTL_SECONDS` | — | `1800` | 58 |
| `MIN_TTL_SECONDS` | — | `1` | 59 |
| `MAX_TTL_SECONDS` | — | `86400` | 60 |
| `DEFAULT_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 62 |

## 类与继承

<a id="cls-0"></a>
### `ApprovalStore`

- **定义位置**：`platform/control/approvals.py:158`（[查看源码](../../../../../platform/control/approvals.py#L158)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/control/approvals.py`](approvals.py.md)
- **作用**：人工审批记录与审批决策。
- **方法**（14）：`__init__`、`_ensure_tables`、`get`、`request`、`approve`、`reject`、`check`、`mark_used`、`expire_due`、`_load_command`、`_load_approval`、`_deny_command`、`_transition_command`、`_expire`

<details><summary>docstring / 说明原文</summary>

```text
人工审批记录与审批决策。

events 是 core.events.EventStore；approvals 表建在它的 platform.db 里。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/control/approvals.py:68`（[查看源码](../../../../../platform/control/approvals.py#L68)）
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
- **定义位置**：`platform/control/approvals.py:75`（[查看源码](../../../../../platform/control/approvals.py#L75)）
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


<a id="fn-2"></a>
### `_now_iso`

- **定义**：`def _now_iso(moment: datetime) -> str`
- **定义位置**：`platform/control/approvals.py:80`（[查看源码](../../../../../platform/control/approvals.py#L80)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `moment` | `datetime` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `astimezone()`
- **作用**：ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。
- **主要调用**：`astimezone`

<details><summary>docstring / 说明原文</summary>

```text
ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。
```
</details>


<a id="fn-3"></a>
### `_resolve_now`

- **定义**：`def _resolve_now(now) -> datetime`
- **定义位置**：`platform/control/approvals.py:85`（[查看源码](../../../../../platform/control/approvals.py#L85)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `now` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `datetime`；静态推断 `now() | 变量 now|astimezone() | 变量 parsed|astimezone()`
- **作用**：把调用方给的 now 统一成带时区的 datetime。
- **主要调用**：`now`、`isinstance`、`astimezone`、`fromisoformat`、`_fail`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
把调用方给的 now 统一成带时区的 datetime。

None → 本机当前时间；字符串 → ISO 8601；datetime → 原样（不带时区的
按本机时区补上）。
```
</details>


<a id="fn-4"></a>
### `_parse_iso`

- **定义**：`def _parse_iso(text) -> datetime`
- **定义位置**：`platform/control/approvals.py:106`（[查看源码](../../../../../platform/control/approvals.py#L106)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `datetime`；静态推断 `fromisoformat()`
- **作用**：解析落盘的 ISO 时间。
- **主要调用**：`fromisoformat`

<details><summary>docstring / 说明原文</summary>

```text
解析落盘的 ISO 时间。
```
</details>


<a id="fn-5"></a>
### `_actor_type`

- **定义**：`def _actor_type(actor) -> str`
- **定义位置**：`platform/control/approvals.py:111`（[查看源码](../../../../../platform/control/approvals.py#L111)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `actor` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式 | str`
- **作用**：事件 payload 里的 actor_type。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
事件 payload 里的 actor_type。
```
</details>


<a id="fn-6"></a>
### `_is_human`

- **定义**：`def _is_human(actor) -> bool`
- **定义位置**：`platform/control/approvals.py:118`（[查看源码](../../../../../platform/control/approvals.py#L118)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `actor` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：actor 必须是 {"type","id"} 且 type == "human"。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
actor 必须是 {"type","id"} 且 type == "human"。
```
</details>


<a id="fn-7"></a>
### `_safe_approver`

- **定义**：`def _safe_approver(actor) -> dict`
- **定义位置**：`platform/control/approvals.py:128`（[查看源码](../../../../../platform/control/approvals.py#L128)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `actor` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict | redact()`
- **作用**：落盘的批准人：只留 type 与 id，并过 redact。
- **主要调用**：`isinstance`、`redact`、`get`

<details><summary>docstring / 说明原文</summary>

```text
落盘的批准人：只留 type 与 id，并过 redact。
```
</details>


<a id="fn-8"></a>
### `_event_actor`

- **定义**：`def _event_actor(actor) -> dict`
- **定义位置**：`platform/control/approvals.py:135`（[查看源码](../../../../../platform/control/approvals.py#L135)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `actor` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `redact() | dict`
- **作用**：事件 actor。
- **主要调用**：`isinstance`、`redact`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
事件 actor。
```
</details>


<a id="fn-9"></a>
### `_row_to_dict`

- **定义**：`def _row_to_dict(row) -> dict`
- **定义位置**：`platform/control/approvals.py:142`（[查看源码](../../../../../platform/control/approvals.py#L142)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：approvals 行转字典。
- **主要调用**：`loads`

<details><summary>docstring / 说明原文</summary>

```text
approvals 行转字典。
```
</details>


<a id="fn-10"></a>
### `ApprovalStore.__init__`

- **定义**：`def __init__(self, events)`
- **定义位置**：`platform/control/approvals.py:164`（[查看源码](../../../../../platform/control/approvals.py#L164)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `ApprovalStore` 实例
- **主要调用**：`_ensure_tables`


<a id="fn-11"></a>
### `ApprovalStore._ensure_tables`

- **定义**：`def _ensure_tables(self) -> None`
- **定义位置**：`platform/control/approvals.py:170`（[查看源码](../../../../../platform/control/approvals.py#L170)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 ensure tables（主要调用 `transaction`、`execute`）
- **主要调用**：`transaction`、`execute`


<a id="fn-12"></a>
### `ApprovalStore.get`

- **定义**：`def get(self, approval_id) -> dict | None`
- **定义位置**：`platform/control/approvals.py:198`（[查看源码](../../../../../platform/control/approvals.py#L198)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `approval_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict | None`；静态推断 `None | _row_to_dict()`
- **作用**：读一条审批。不存在返回 None。
- **主要调用**：`transaction`、`execute`、`_row_to_dict`

<details><summary>docstring / 说明原文</summary>

```text
读一条审批。不存在返回 None。
```
</details>


<a id="fn-13"></a>
### `ApprovalStore.request`

- **定义**：`def request(self, command: dict, *, ttl_seconds = DEFAULT_TTL_SECONDS, now = None) -> dict`
- **定义位置**：`platform/control/approvals.py:210`（[查看源码](../../../../../platform/control/approvals.py#L210)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command` | `dict` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `ttl_seconds` | — | `DEFAULT_TTL_SECONDS` | 仅关键字参数 | 否 | — |
  | `now` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：申请审批：为一条 L2 的 proposed 命令建 pending 行。
- **主要调用**：`_check_ttl`、`_resolve_now`、`isinstance`、`_fail`、`get`、`action_hash_of`、`transaction`、`execute`、`_row_to_dict`、`new_id`、`_now_iso`、`timedelta`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
申请审批：为一条 L2 的 proposed 命令建 pending 行。

同一个 command_id 已有 pending 行 → 幂等返回那一行。
**不落事件**（契约 13.8：command.proposed 已经留痕）。
```
</details>


<a id="fn-14"></a>
### `ApprovalStore.approve`

- **定义**：`def approve(self, approval_id, *, actor: dict, now = None) -> dict`
- **定义位置**：`platform/control/approvals.py:292`（[查看源码](../../../../../platform/control/approvals.py#L292)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `approval_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `actor` | `dict` | — | 仅关键字参数 | 是 | — |
  | `now` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：人类批准。返回 {ok, code, approval, reason}。
- **主要调用**：`_resolve_now`、`transaction`、`execute`、`_row_to_dict`、`_load_command`、`_is_human`、`_deny_command`、`_actor_type`、`get`、`_parse_iso`、`_expire`、`_load_approval`

<details><summary>docstring / 说明原文</summary>

```text
人类批准。返回 {ok, code, approval, reason}。

code：not_found／actor_not_human／self_approval／already_decided／
expired／action_hash_mismatch／granted。
```
</details>


<a id="fn-15"></a>
### `ApprovalStore.reject`

- **定义**：`def reject(self, approval_id, *, actor: dict, now = None) -> dict`
- **定义位置**：`platform/control/approvals.py:428`（[查看源码](../../../../../platform/control/approvals.py#L428)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `approval_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `actor` | `dict` | — | 仅关键字参数 | 是 | — |
  | `now` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：人类拒绝。返回 {ok, code, approval, reason}。
- **主要调用**：`_resolve_now`、`transaction`、`execute`、`_row_to_dict`、`_load_command`、`_is_human`、`_deny_command`、`_actor_type`、`_parse_iso`、`_expire`、`_load_approval`、`_safe_approver`

<details><summary>docstring / 说明原文</summary>

```text
人类拒绝。返回 {ok, code, approval, reason}。
```
</details>


<a id="fn-16"></a>
### `ApprovalStore.check`

- **定义**：`def check(self, command: dict, *, now = None) -> dict`
- **定义位置**：`platform/control/approvals.py:522`（[查看源码](../../../../../platform/control/approvals.py#L522)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command` | `dict` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `now` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：检查这条命令现在能不能凭审批执行。**不改状态、不落事件**。
- **主要调用**：`_resolve_now`、`isinstance`、`get`、`transaction`、`execute`、`_row_to_dict`、`_pick`、`_parse_iso`

<details><summary>docstring / 说明原文</summary>

```text
检查这条命令现在能不能凭审批执行。**不改状态、不落事件**。

返回 {"ok": True, "approval": 行} 或 {"ok": False, "reason": 原因}。
reason 取值：no_approval／approval_not_granted／approval_expired／
approval_already_used／action_hash_mismatch／approver_not_human／
command_mismatch。
```
</details>


<a id="fn-17"></a>
### `ApprovalStore.mark_used`

- **定义**：`def mark_used(self, approval_id, *, now = None) -> dict`
- **定义位置**：`platform/control/approvals.py:604`（[查看源码](../../../../../platform/control/approvals.py#L604)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `approval_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `now` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `_row_to_dict()`
- **作用**：把 granted 的审批置为 used（一次性）。
- **主要调用**：`_resolve_now`、`transaction`、`execute`、`_fail`、`_row_to_dict`、`_parse_iso`、`_now_iso`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
把 granted 的审批置为 used（一次性）。

只有 granted 且未过期的行能置 used；否则抛 PlatformError。
**不落事件**（封闭清单里没有"审批被用掉"的事件类型）。
```
</details>


<a id="fn-18"></a>
### `ApprovalStore.expire_due`

- **定义**：`def expire_due(self, *, now = None) -> list`
- **定义位置**：`platform/control/approvals.py:641`（[查看源码](../../../../../platform/control/approvals.py#L641)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `now` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `list`；静态推断 `变量 expired`
- **作用**：把所有到期（pending 或 granted 且 expires_at < now）的审批置 expired。
- **主要调用**：`_resolve_now`、`transaction`、`execute`、`_row_to_dict`、`_parse_iso`、`_transition_command`、`append`

<details><summary>docstring / 说明原文</summary>

```text
把所有到期（pending 或 granted 且 expires_at < now）的审批置 expired。

对应命令还没进终态的，命令一并置 expired；同事务落 command.expired。
返回被过期的 approval_id 列表。
```
</details>


<a id="fn-19"></a>
### `ApprovalStore._load_command`

- **定义**：`def _load_command(self, tx, command_id) -> dict`
- **定义位置**：`platform/control/approvals.py:688`（[查看源码](../../../../../platform/control/approvals.py#L688)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tx` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_row_to_dict()`
- **作用**：读命令投影。命令不存在抛 PlatformError（数据不一致）。
- **主要调用**：`execute`、`_fail`、`_row_to_dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
读命令投影。命令不存在抛 PlatformError（数据不一致）。
```
</details>


<a id="fn-20"></a>
### `ApprovalStore._load_approval`

- **定义**：`def _load_approval(self, tx, approval_id) -> dict | None`
- **定义位置**：`platform/control/approvals.py:699`（[查看源码](../../../../../platform/control/approvals.py#L699)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tx` | — | — | 位置参数 | 是 | — |
  | `approval_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict | None`；静态推断 `None | _row_to_dict()`
- **作用**：内部辅助 load approval（主要调用 `execute`、`_row_to_dict`；返回 None/_row_to_dict()）
- **主要调用**：`execute`、`_row_to_dict`


<a id="fn-21"></a>
### `ApprovalStore._deny_command`

- **定义**：`def _deny_command(self, tx, command, *, reason, actor, extra = None) -> None`
- **定义位置**：`platform/control/approvals.py:707`（[查看源码](../../../../../platform/control/approvals.py#L707)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tx` | — | — | 位置参数 | 是 | — |
  | `command` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `reason` | — | — | 仅关键字参数 | 是 | — |
  | `actor` | — | — | 仅关键字参数 | 是 | — |
  | `extra` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：落一条 command.denied，但**不改命令状态**。
- **主要调用**：`update`、`append`、`get`、`_event_actor`

<details><summary>docstring / 说明原文</summary>

```text
落一条 command.denied，但**不改命令状态**。

to_state 是命令当前的状态（例如仍是 proposed）——查看器靠它判断命令
停在哪儿，不许写成 denied。
```
</details>


<a id="fn-22"></a>
### `ApprovalStore._transition_command`

- **定义**：`def _transition_command(self, tx, command, to_state, *, reason, actor) -> dict`
- **定义位置**：`platform/control/approvals.py:728`（[查看源码](../../../../../platform/control/approvals.py#L728)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tx` | — | — | 位置参数 | 是 | — |
  | `command` | — | — | 位置参数 | 是 | — |
  | `to_state` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `reason` | — | — | 仅关键字参数 | 是 | — |
  | `actor` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 payload`
- **作用**：命令换状态：同事务里更新投影并追加对应事件。
- **主要调用**：`get`、`set`、`_fail`、`execute`、`_now_iso`、`now`、`append`、`_event_actor`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
命令换状态：同事务里更新投影并追加对应事件。

迁移合法性照 control.commands.COMMAND_TRANSITIONS；事件类型照
EVENT_BY_STATE。payload 一定带 command_id 与 to_state。
```
</details>


<a id="fn-23"></a>
### `ApprovalStore._expire`

- **定义**：`def _expire(self, tx, approval, command) -> None`
- **定义位置**：`platform/control/approvals.py:765`（[查看源码](../../../../../platform/control/approvals.py#L765)）
- **种类与所属**：方法，属于类 `ApprovalStore`（[ApprovalStore](approvals.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `tx` | — | — | 位置参数 | 是 | — |
  | `approval` | — | — | 位置参数 | 是 | — |
  | `command` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：审批与命令一起置 expired（同事务，落 command.expired）。
- **主要调用**：`execute`、`_transition_command`

<details><summary>docstring / 说明原文</summary>

```text
审批与命令一起置 expired（同事务，落 command.expired）。
```
</details>


<a id="fn-24"></a>
### `_check_ttl`

- **定义**：`def _check_ttl(ttl_seconds) -> int`
- **定义位置**：`platform/control/approvals.py:782`（[查看源码](../../../../../platform/control/approvals.py#L782)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ttl_seconds` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `变量 ttl_seconds`
- **作用**：ttl_seconds 必须是 1..86400 的整数。
- **主要调用**：`isinstance`、`_fail`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
ttl_seconds 必须是 1..86400 的整数。
```
</details>


<a id="fn-25"></a>
### `_pick`

- **定义**：`def _pick(rows)`
- **定义位置**：`platform/control/approvals.py:797`（[查看源码](../../../../../platform/control/approvals.py#L797)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rows` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：多条已决策的审批里挑一条：能授权的（granted/used）优先。
- **主要调用**：`sorted`

<details><summary>docstring / 说明原文</summary>

```text
多条已决策的审批里挑一条：能授权的（granted/used）优先。
```
</details>
