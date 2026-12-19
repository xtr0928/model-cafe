# `platform/sync/outbox.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/sync/outbox.py) · 行数 751 · 类 1 · 函数/方法 23

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/sync/outbox.py`
- **语言/类型**：python
- **行数**：751
- **模块用途**：Model Cafe outbox（契约第 8 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe outbox（契约第 8 节）。

三条硬规则：

1. **与事件同库同事务**：写表走 `events.transaction()` 的 `tx.execute`，
   落事件走 `tx.append`，不另开连接。表与事件在同一个 SQLite 事务里提交。
2. **幂等线索**：Model Cafe 服务端没有幂等键。贡献内容里必须带
   `content.platform_op = {op_id, run_id, stage_id, attempt_id}`，
   read-back（POST /api/tasks/get）就靠它找。
3. **超时不等于未提交**：发送超时或连接错误后先 read-back；查到就 ack；
   查不到且 read-back 成功才重发一次；read-back 也失败就 sync_unknown，绝不重发。

4. **读回形状要解包**：真实服务端把贡献与产物列表放在
   `response["task"]` 里（server.py 的 _task_full），旧 stub 放在响应顶层；
   两种都认。
5. **回执认整数**：真实服务端的 contribution_id 与 artifact.id 都是整数，
   统一转成字符串存进 receipt。
6. **产物按内容特征读回**：服务端不保存 platform_op，产物条目也没有 content，
   所以按 (name, sha256, size) 三项全等匹配。
7. **列表缺失 ≠ 查不到**：读回响应里没有那个列表时，无法证明这条没提交，
   一律 sync_unknown，绝不重发（防重复提交的最后一道闸）。

**连续超时重发的总上限**（T5 接线时补）：同一条操作累计超时发送达到
`max_timeout_attempts`（默认 3）次后，读回仍查不到就转 `sync_unknown` 并落
`outbox.sync_unknown` 事件，不再停在 `pending` 等下一次 flush。超时次数记在
内存里（`_timeout_counts`），不新增表列——契约 8.1 节的表结构不动。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`copy`、`json`、`time`、`datetime`、`core`、`.transport`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `TABLE_SQL` | — | `'\\nCREATE TABLE IF NOT EXISTS outbox (\\n    op_id        TEXT PRIMARY KEY,\\n    run_id…` | 45 |
| `ENDPOINTS` | — | `{'contribute': '/api/tasks/contribute', 'advance': '/api/tasks/advance', 'artifact': '/ap…` | 65 |
| `READBACK_PATH` | — | `'/api/tasks/get'` | 71 |
| `PENDING_STATES` | — | `('pending', 'sent')` | 73 |
| `_UNSET` | — | `object()` | 75 |

## 类与继承

<a id="cls-0"></a>
### `Outbox`

- **定义位置**：`platform/sync/outbox.py:256`（[查看源码](../../../../../platform/sync/outbox.py#L256)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/sync/outbox.py`](outbox.py.md)
- **作用**：Model Cafe 写请求的本地 outbox。
- **方法**（13）：`__init__`、`_ensure_table`、`get`、`list_ops`、`enqueue`、`flush`、`_load_pending`、`_process`、`_count_timeout`、`_send`、`_sleep_backoff`、`reconcile`、`_apply`

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe 写请求的本地 outbox。

events：core.events.EventStore，表与事件同库同事务。
base_url / token：Model Cafe 服务地址与成员 token。
transport：可注入的传输对象，默认 HttpTransport；注入时由它负责带 token。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/sync/outbox.py:78`（[查看源码](../../../../../platform/sync/outbox.py#L78)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `now()`
- **作用**：ISO 8601 带时区，毫秒精度（与 core.events 同一口径）。
- **主要调用**：`now`

<details><summary>docstring / 说明原文</summary>

```text
ISO 8601 带时区，毫秒精度（与 core.events 同一口径）。
```
</details>


<a id="fn-1"></a>
### `_new_op_id`

- **定义**：`def _new_op_id() -> str`
- **定义位置**：`platform/sync/outbox.py:83`（[查看源码](../../../../../platform/sync/outbox.py#L83)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `new_id() | 表达式`
- **作用**：生成 outbox 的 op_id。
- **主要调用**：`new_id`

<details><summary>docstring / 说明原文</summary>

```text
生成 outbox 的 op_id。

任务书要求用 `core.ids.new_id("op")`，但 core/ids.py 的 PREFIXES 目前
没有 "op"，而 core/ids.py 不在本任务可改动的文件里。所以先按契约调用
new_id("op")；不认识 "op" 时退回用同一个生成器造 "op_" 前缀，
格式与其它 ID 一致（op_ + 26 位 Crockford base32）。

TODO: core/ids.py 的所有者把 "op" 补进 PREFIXES 后，这里可以简化成
直接 new_id("op")。
```
</details>


<a id="fn-2"></a>
### `_receipt_value`

- **定义**：`def _receipt_value(value)`
- **定义位置**：`platform/sync/outbox.py:100`（[查看源码](../../../../../platform/sync/outbox.py#L100)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 value|None | str`
- **作用**：回执值：字符串与整数都认，统一转成字符串（布尔不算）。
- **主要调用**：`isinstance`、`str`

<details><summary>docstring / 说明原文</summary>

```text
回执值：字符串与整数都认，统一转成字符串（布尔不算）。
```
</details>


<a id="fn-3"></a>
### `_extract_receipt`

- **定义**：`def _extract_receipt(response) -> str | None`
- **定义位置**：`platform/sync/outbox.py:111`（[查看源码](../../../../../platform/sync/outbox.py#L111)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `response` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str | None`；静态推断 `None | 变量 value`
- **作用**：从服务端响应里找贡献 id。
- **主要调用**：`isinstance`、`_receipt_value`、`get`

<details><summary>docstring / 说明原文</summary>

```text
从服务端响应里找贡献 id。

真实服务端回的是**整数**（contribution_id、artifact.id），旧 stub 回的是字符串；
两种都认，统一转成字符串存进 receipt。

响应形状没有在 protocol.md 里写死，所以按几种常见形状找：顶层
id / contribution_id，或 contribution / result / data / receipt / artifact 里的 id。
找不到返回 None——这不算失败，标记成未确认（sent），下一轮 flush 先 read-back。
```
</details>


<a id="fn-4"></a>
### `_receipt_from`

- **定义**：`def _receipt_from(entry)`
- **定义位置**：`platform/sync/outbox.py:137`（[查看源码](../../../../../platform/sync/outbox.py#L137)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `entry` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 value`
- **作用**：从一条服务端记录里取它的 id（整数或字符串都行，统一成字符串）。
- **主要调用**：`isinstance`、`_receipt_value`、`get`

<details><summary>docstring / 说明原文</summary>

```text
从一条服务端记录里取它的 id（整数或字符串都行，统一成字符串）。
```
</details>


<a id="fn-5"></a>
### `_op_id_of`

- **定义**：`def _op_id_of(contribution) -> str | None`
- **定义位置**：`platform/sync/outbox.py:148`（[查看源码](../../../../../platform/sync/outbox.py#L148)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `contribution` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str | None`；静态推断 `None | 变量 op_id`
- **作用**：从一条贡献里取 content.platform_op.op_id。
- **主要调用**：`isinstance`、`get`、`loads`

<details><summary>docstring / 说明原文</summary>

```text
从一条贡献里取 content.platform_op.op_id。

content 可能是对象，也可能是服务端存下来的 JSON 字符串，两种都认。
```
</details>


<a id="fn-6"></a>
### `_task_lists`

- **定义**：`def _task_lists(response)`
- **定义位置**：`platform/sync/outbox.py:175`（[查看源码](../../../../../platform/sync/outbox.py#L175)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `response` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：从读回响应里取贡献列表与产物列表。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
从读回响应里取贡献列表与产物列表。

真实服务端把列表放在 response["task"] 里（server.py 的 _task_full：
task.contributions 与 task.artifacts）；旧 stub 放在响应顶层。两种都认。

返回 (contributions, artifacts)；取不到就是 None。

**列表缺失不等于查不到**：列表缺失时无法证明这条操作没提交，
只能 sync_unknown，绝不重发（防止重复提交的最后一道闸）。
```
</details>


<a id="fn-7"></a>
### `_contributions_listed`

- **定义**：`def _contributions_listed(response) -> bool`
- **定义位置**：`platform/sync/outbox.py:211`（[查看源码](../../../../../platform/sync/outbox.py#L211)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `response` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `isinstance()`
- **作用**：读回响应里有没有带贡献列表。
- **主要调用**：`_task_lists`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
读回响应里有没有带贡献列表。
```
</details>


<a id="fn-8"></a>
### `_find_contribution`

- **定义**：`def _find_contribution(response, op_id)`
- **定义位置**：`platform/sync/outbox.py:217`（[查看源码](../../../../../platform/sync/outbox.py#L217)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `response` | — | — | 位置参数 | 是 | — |
  | `op_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 item`
- **作用**：在 read-back 的响应里找 op_id 对应的那条贡献。找不到返回 None。
- **主要调用**：`_task_lists`、`isinstance`、`_op_id_of`

<details><summary>docstring / 说明原文</summary>

```text
在 read-back 的响应里找 op_id 对应的那条贡献。找不到返回 None。
```
</details>


<a id="fn-9"></a>
### `_find_artifact`

- **定义**：`def _find_artifact(response, body)`
- **定义位置**：`platform/sync/outbox.py:228`（[查看源码](../../../../../platform/sync/outbox.py#L228)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `response` | — | — | 位置参数 | 是 | — |
  | `body` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：按 (name, sha256, size) 三项全等在产物列表里找这条操作。
- **主要调用**：`_task_lists`、`isinstance`、`str`、`get`

<details><summary>docstring / 说明原文</summary>

```text
按 (name, sha256, size) 三项全等在产物列表里找这条操作。

服务端不保存请求体里的多余字段（platform_op 会被丢掉），产物条目里也没有
content，所以只能按这三项内容特征匹配（都取自该 op 的请求体）。

返回 (found, listed)：found 是匹配到的那条（没有则 None）；
listed 表示产物列表本身在不在（不在就不能证明缺席）。
```
</details>


<a id="fn-10"></a>
### `Outbox.__init__`

- **定义**：`def __init__(self, events, *, base_url, token, transport = None, backoff_base = 0.5, max_rate_limit_attempts = 3, max_timeout_attempts = 3, sleeper = None)`
- **定义位置**：`platform/sync/outbox.py:264`（[查看源码](../../../../../platform/sync/outbox.py#L264)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `base_url` | — | — | 仅关键字参数 | 是 | — |
  | `token` | — | — | 仅关键字参数 | 是 | — |
  | `transport` | — | `None` | 仅关键字参数 | 否 | — |
  | `backoff_base` | — | `0.5` | 仅关键字参数 | 否 | — |
  | `max_rate_limit_attempts` | — | `3` | 仅关键字参数 | 否 | — |
  | `max_timeout_attempts` | — | `3` | 仅关键字参数 | 否 | — |
  | `sleeper` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Outbox` 实例
- **主要调用**：`HttpTransport`、`float`、`int`、`_ensure_table`


<a id="fn-11"></a>
### `Outbox._ensure_table`

- **定义**：`def _ensure_table(self) -> None`
- **定义位置**：`platform/sync/outbox.py:293`（[查看源码](../../../../../platform/sync/outbox.py#L293)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：建表。走 events 的同一条连接，不另开连接。
- **主要调用**：`transaction`、`execute`

<details><summary>docstring / 说明原文</summary>

```text
建表。走 events 的同一条连接，不另开连接。
```
</details>


<a id="fn-12"></a>
### `Outbox.get`

- **定义**：`def get(self, op_id)`
- **定义位置**：`platform/sync/outbox.py:298`（[查看源码](../../../../../platform/sync/outbox.py#L298)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `op_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict|None`
- **作用**：读一行 outbox，返回 dict；没有就返回 None。
- **主要调用**：`transaction`、`execute`、`fetchone`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
读一行 outbox，返回 dict；没有就返回 None。
```
</details>


<a id="fn-13"></a>
### `Outbox.list_ops`

- **定义**：`def list_ops(self, state = None)`
- **定义位置**：`platform/sync/outbox.py:305`（[查看源码](../../../../../platform/sync/outbox.py#L305)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `state` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：列出 outbox 行，可按 state 过滤。
- **主要调用**：`transaction`、`execute`、`fetchall`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
列出 outbox 行，可按 state 过滤。
```
</details>


<a id="fn-14"></a>
### `Outbox.enqueue`

- **定义**：`def enqueue(self, kind, payload, *, run_id, stage_id = None, attempt_id = None) -> str`
- **定义位置**：`platform/sync/outbox.py:320`（[查看源码](../../../../../platform/sync/outbox.py#L320)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `kind` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `attempt_id` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `变量 op_id`
- **作用**：记一条待发送的写请求，返回 op_id。
- **主要调用**：`ValueError`、`isinstance`、`TypeError`、`_new_op_id`、`deepcopy`、`get`、`_now_iso`、`transaction`、`execute`、`dumps`、`append`
- **可能抛出**：`ValueError`、`TypeError`

<details><summary>docstring / 说明原文</summary>

```text
记一条待发送的写请求，返回 op_id。

payload 是请求体（不含 token）。幂等线索会被注入：
- kind == "contribute"：写进 payload["content"]["platform_op"]；
  content 必须是对象，缺了就建一个空的。
- kind == "advance"/"artifact"：content 是对象时同样注入，
  否则放到 payload["platform_op"]（服务端会忽略多余字段）。

写表与落 outbox.enqueued 事件在同一个事务里。
```
</details>


<a id="fn-15"></a>
### `Outbox.flush`

- **定义**：`def flush(self, limit = 50) -> dict`
- **定义位置**：`platform/sync/outbox.py:394`（[查看源码](../../../../../platform/sync/outbox.py#L394)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `limit` | — | `50` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 summary`
- **作用**：处理 pending 与 sent 未确认的条目。
- **主要调用**：`max`、`int`、`_load_pending`、`_process`、`append`、`type`、`get`

<details><summary>docstring / 说明原文</summary>

```text
处理 pending 与 sent 未确认的条目。

返回统计：processed、ack、failed、sync_unknown、sent、pending、errors。
```
</details>


<a id="fn-16"></a>
### `Outbox._load_pending`

- **定义**：`def _load_pending(self, limit)`
- **定义位置**：`platform/sync/outbox.py:423`（[查看源码](../../../../../platform/sync/outbox.py#L423)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `limit` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：内部辅助 load pending（主要调用 `transaction`、`execute`、`fetchall`、`dict`；返回 list/生成器）
- **主要调用**：`transaction`、`execute`、`fetchall`、`dict`


<a id="fn-17"></a>
### `Outbox._process`

- **定义**：`def _process(self, row)`
- **定义位置**：`platform/sync/outbox.py:437`（[查看源码](../../../../../platform/sync/outbox.py#L437)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 state | 表达式 | str`
- **作用**：处理一行：发送 →（不确定时）read-back → 必要时重发一次。
- **主要调用**：`reconcile`、`_send`、`_count_timeout`、`_apply`

<details><summary>docstring / 说明原文</summary>

```text
处理一行：发送 →（不确定时）read-back → 必要时重发一次。

连续超时重发的总上限是 max_timeout_attempts（默认 3）：同一条操作
累计超时发送达到上限后，读回仍查不到就转 sync_unknown，不再停在
pending 等下一次 flush（每次重发前都先 read-back，不会重复提交）。
```
</details>


<a id="fn-18"></a>
### `Outbox._count_timeout`

- **定义**：`def _count_timeout(self, op_id, outcome) -> int`
- **定义位置**：`platform/sync/outbox.py:501`（[查看源码](../../../../../platform/sync/outbox.py#L501)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `op_id` | — | — | 位置参数 | 是 | — |
  | `outcome` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `get() | 变量 count`
- **作用**：记一次超时发送，返回这条 op 累计的超时次数。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
记一次超时发送，返回这条 op 累计的超时次数。
```
</details>


<a id="fn-19"></a>
### `Outbox._send`

- **定义**：`def _send(self, row)`
- **定义位置**：`platform/sync/outbox.py:509`（[查看源码](../../../../../platform/sync/outbox.py#L509)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：发一次。返回 {"kind": ack|failed|sent|uncertain, ...}。
- **主要调用**：`get`、`_apply`、`loads`、`int`、`post`、`str`、`_sleep_backoff`、`_extract_receipt`

<details><summary>docstring / 说明原文</summary>

```text
发一次。返回 {"kind": ack|failed|sent|uncertain, ...}。
```
</details>


<a id="fn-20"></a>
### `Outbox._sleep_backoff`

- **定义**：`def _sleep_backoff(self, attempts)`
- **定义位置**：`platform/sync/outbox.py:600`（[查看源码](../../../../../platform/sync/outbox.py#L600)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempts` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：429 的退避：base * 2^(attempts-1)。
- **主要调用**：`max`、`_sleep`

<details><summary>docstring / 说明原文</summary>

```text
429 的退避：base * 2^(attempts-1)。
```
</details>


<a id="fn-21"></a>
### `Outbox.reconcile`

- **定义**：`def reconcile(self, op_id) -> str`
- **定义位置**：`platform/sync/outbox.py:608`（[查看源码](../../../../../platform/sync/outbox.py#L608)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `op_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str`
- **作用**：read-back 核对一条操作。
- **主要调用**：`get`、`loads`、`_apply`、`post`、`type`、`_find_artifact`、`_find_contribution`、`_contributions_listed`、`_receipt_from`

<details><summary>docstring / 说明原文</summary>

```text
read-back 核对一条操作。

返回：ack（查到并已标记）、pending（read-back 成功且**确实没有**这条）、
sync_unknown（read-back 失败，或读回响应里没有那个列表、无法证明缺席）、
missing（没有这条操作）。

贡献按 content.platform_op.op_id 匹配；产物按 (name, sha256, size)
三项内容特征匹配（服务端不保存 platform_op，产物条目也没有 content）。
```
</details>


<a id="fn-22"></a>
### `Outbox._apply`

- **定义**：`def _apply(self, op_id, *, state = _UNSET, attempts = _UNSET, receipt = _UNSET, error = _UNSET, event_type = None, event_payload = None, meta = None)`
- **定义位置**：`platform/sync/outbox.py:705`（[查看源码](../../../../../platform/sync/outbox.py#L705)）
- **种类与所属**：方法，属于类 `Outbox`（[Outbox](outbox.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `op_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `state` | — | `_UNSET` | 仅关键字参数 | 否 | — |
  | `attempts` | — | `_UNSET` | 仅关键字参数 | 否 | — |
  | `receipt` | — | `_UNSET` | 仅关键字参数 | 否 | — |
  | `error` | — | `_UNSET` | 仅关键字参数 | 否 | — |
  | `event_type` | — | `None` | 仅关键字参数 | 否 | — |
  | `event_payload` | — | `None` | 仅关键字参数 | 否 | — |
  | `meta` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：改一行 outbox；带 event_type 时同事务落一条事件。
- **主要调用**：`append`、`int`、`_now_iso`、`join`、`pop`、`transaction`、`execute`、`tuple`、`get`

<details><summary>docstring / 说明原文</summary>

```text
改一行 outbox；带 event_type 时同事务落一条事件。
```
</details>
