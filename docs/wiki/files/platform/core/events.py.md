# `platform/core/events.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/core/events.py) · 行数 822 · 类 3 · 函数/方法 32

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/core/events.py`
- **语言/类型**：python
- **行数**：822
- **模块用途**：事件中心：平台的事实源（契约第 3 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
事件中心：平台的事实源（契约第 3 节）。

- 全局单调 seq：SQLite 自增主键，跨阶段、跨 Agent、跨运行共用一套。
- 事实源：data_dir/platform.db（sqlite3，WAL，synchronous=FULL）。
- 镜像：data_dir/runs/<run_id>/events.jsonl；run_id 为空写到 runs/_platform/。
- 先持久化再对外可见：事务提交之后才追加镜像并 fsync。
- 限大小：单条事件序列化超过 MAX_EVENT_BYTES 时替换 payload 为截断标记。
- 脱敏：写盘前按契约 3.4 递归脱敏。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`contextlib`、`hashlib`、`json`、`os`、`re`、`sqlite3`、`dataclasses`、`datetime`、`pathlib`、`.ids`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `SCHEMA_VERSION` | — | `1` | 29 |
| `MAX_EVENT_BYTES` | — | `32768` | 30 |
| `EVENT_FIELDS` | — | `('event_id', 'seq', 'ts', 'type', 'run_id', 'stage_id', 'attempt_id', 'agent_id', 'actor'…` | 31 |
| `PLATFORM_RUN_ID` | — | `'_platform'` | 46 |
| `DEFAULT_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 48 |
| `GENESIS_HASH` | — | `'sha256:' + '0' * 64` | 51 |
| `EVENT_CHAIN_ANCHOR_NAME` | — | `'event_chain_anchor.json'` | 54 |
| `SENSITIVE_WORDS` | — | `frozenset({'key', 'token', 'secret', 'password', 'credential', 'authorization'})` | 77 |
| `EXEMPT_LAST_WORDS` | — | `frozenset({'count', 'usage', 'limit', 'budget', 'total', 'tokens', 'length', 'size', 'quo…` | 89 |
| `REDACTED` | — | `'***'` | 104 |
| `_SK_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}')` | 106 |
| `_BEARER_RE` | — | `re.compile('(?i)\\\\bBearer\\\\s+[A-Za-z0-9\\\\-._~+/]+=*')` | 107 |
| `_UNSAFE_NAME_RE` | — | `re.compile('[^A-Za-z0-9._\\\\-]')` | 108 |

## 类与继承

<a id="cls-0"></a>
### `Event`

- **定义位置**：`platform/core/events.py:112`（[查看源码](../../../../../platform/core/events.py#L112)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/core/events.py`](events.py.md)
- **作用**：一条事件。字段与顺序固定为 EVENT_FIELDS。
- **类属性/常量**：`event_id` = `str`、`seq` = `int`、`ts` = `str`、`type` = `str`、`run_id` = `str | None`、`stage_id` = `str | None`、`attempt_id` = `str | None`、`agent_id` = `str | None`、`actor` = `dict`、`payload` = `dict`、`schema` = `int`
- **方法**（1）：`to_dict`

<details><summary>docstring / 说明原文</summary>

```text
一条事件。字段与顺序固定为 EVENT_FIELDS。
```
</details>


<a id="cls-1"></a>
### `EventStore`

- **定义位置**：`platform/core/events.py:224`（[查看源码](../../../../../platform/core/events.py#L224)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/core/events.py`](events.py.md)
- **作用**：事件事实源。append 先落事实库，事务提交后再写 JSONL 镜像。
- **方法**（18）：`__init__`、`_last_chain_hash`、`_backfill_event_chain`、`mirror_path`、`append`、`_insert_event`、`_write_mirror`、`_record_mirror_failure`、`transaction`、`last_seq`、`read`、`read_run`、`_row_to_event`、`write_chain_anchor`、`verify`、`close`、`__enter__`、`__exit__`

<details><summary>docstring / 说明原文</summary>

```text
事件事实源。append 先落事实库，事务提交后再写 JSONL 镜像。
```
</details>


<a id="cls-2"></a>
### `_Tx`

- **定义位置**：`platform/core/events.py:776`（[查看源码](../../../../../platform/core/events.py#L776)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/core/events.py`](events.py.md)
- **作用**：一个 SQLite 事务的句柄。
- **方法**（4）：`__init__`、`append`、`execute`、`pending_mirrors`

<details><summary>docstring / 说明原文</summary>

```text
一个 SQLite 事务的句柄。

append 与 execute 走 EventStore 的同一条连接，所以投影表的更新与
事件写入落在同一个事务里：要么都成功，要么都不落盘。

append 的参数与 EventStore.append 完全一致。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_event_content_hash`

- **定义**：`def _event_content_hash(*, seq, event_id, ts, type, run_id, stage_id, attempt_id, agent_id, actor_text, payload_text, schema)`
- **定义位置**：`platform/core/events.py:57`（[查看源码](../../../../../platform/core/events.py#L57)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `seq` | — | — | 仅关键字参数 | 是 | — |
  | `event_id` | — | — | 仅关键字参数 | 是 | — |
  | `ts` | — | — | 仅关键字参数 | 是 | — |
  | `type` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `agent_id` | — | — | 仅关键字参数 | 是 | — |
  | `actor_text` | — | — | 仅关键字参数 | 是 | — |
  | `payload_text` | — | — | 仅关键字参数 | 是 | — |
  | `schema` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：单条事件的规范化内容哈希（覆盖除链字段外的全部事实字段）。
- **主要调用**：`int`、`dumps`、`sha256`、`encode`

<details><summary>docstring / 说明原文</summary>

```text
单条事件的规范化内容哈希（覆盖除链字段外的全部事实字段）。
```
</details>


<a id="fn-1"></a>
### `Event.to_dict`

- **定义**：`def to_dict(self) -> dict`
- **定义位置**：`platform/core/events.py:127`（[查看源码](../../../../../platform/core/events.py#L127)）
- **种类与所属**：方法，属于类 `Event`（[Event](events.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：键顺序严格等于 EVENT_FIELDS。

<details><summary>docstring / 说明原文</summary>

```text
键顺序严格等于 EVENT_FIELDS。
```
</details>


<a id="fn-2"></a>
### `_dumps`

- **定义**：`def _dumps(obj) -> str`
- **定义位置**：`platform/core/events.py:144`（[查看源码](../../../../../platform/core/events.py#L144)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `dumps()`
- **作用**：内部辅助 dumps（主要调用 `dumps`；返回 dumps()）
- **主要调用**：`dumps`


<a id="fn-3"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/core/events.py:148`（[查看源码](../../../../../platform/core/events.py#L148)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `now()`
- **作用**：ISO 8601 带时区，毫秒精度。
- **主要调用**：`now`

<details><summary>docstring / 说明原文</summary>

```text
ISO 8601 带时区，毫秒精度。
```
</details>


<a id="fn-4"></a>
### `_split_words`

- **定义**：`def _split_words(key: str) -> list`
- **定义位置**：`platform/core/events.py:153`（[查看源码](../../../../../platform/core/events.py#L153)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `key` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：把键名切成词：下划线、短横线、点是分隔符，驼峰是边界。
- **主要调用**：`sub`、`lower`、`split`

<details><summary>docstring / 说明原文</summary>

```text
把键名切成词：下划线、短横线、点是分隔符，驼峰是边界。
```
</details>


<a id="fn-5"></a>
### `_is_sensitive_key`

- **定义**：`def _is_sensitive_key(key) -> bool`
- **定义位置**：`platform/core/events.py:160`（[查看源码](../../../../../platform/core/events.py#L160)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool | any()`
- **作用**：整词命中敏感词才算敏感键；末词是计数/用量类的一律不脱敏。
- **主要调用**：`isinstance`、`_split_words`、`any`

<details><summary>docstring / 说明原文</summary>

```text
整词命中敏感词才算敏感键；末词是计数/用量类的一律不脱敏。
```
</details>


<a id="fn-6"></a>
### `_redact_text`

- **定义**：`def _redact_text(text: str) -> str`
- **定义位置**：`platform/core/events.py:172`（[查看源码](../../../../../platform/core/events.py#L172)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 text`
- **作用**：内部辅助 redact text（主要调用 `sub`；返回 变量 text）
- **主要调用**：`sub`


<a id="fn-7"></a>
### `redact`

- **定义**：`def redact(value)`
- **定义位置**：`platform/core/events.py:178`（[查看源码](../../../../../platform/core/events.py#L178)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out | list/生成器 | tuple | _redact_text() | 变量 value`
- **作用**：递归脱敏。
- **主要调用**：`isinstance`、`items`、`_is_sensitive_key`、`redact`、`tuple`、`_redact_text`

<details><summary>docstring / 说明原文</summary>

```text
递归脱敏。

键名整词命中敏感词的，整值换成 ***；末词是计数/用量类的键名原样保留；
字符串里的 sk- 长串与 Bearer 之后的串换成 ***。
返回新对象，不修改入参。
```
</details>


<a id="fn-8"></a>
### `_truncate_payload`

- **定义**：`def _truncate_payload(payload: dict) -> dict`
- **定义位置**：`platform/core/events.py:202`（[查看源码](../../../../../platform/core/events.py#L202)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：把超限 payload 换成截断标记对象。
- **主要调用**：`_dumps`、`encode`、`len`、`sha256`

<details><summary>docstring / 说明原文</summary>

```text
把超限 payload 换成截断标记对象。
```
</details>


<a id="fn-9"></a>
### `_safe_name`

- **定义**：`def _safe_name(name: str | None) -> str`
- **定义位置**：`platform/core/events.py:214`（[查看源码](../../../../../platform/core/events.py#L214)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `str \| None` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 PLATFORM_RUN_ID | 变量 safe`
- **作用**：把 run_id 变成安全的单层目录名。
- **主要调用**：`sub`、`str`

<details><summary>docstring / 说明原文</summary>

```text
把 run_id 变成安全的单层目录名。
```
</details>


<a id="fn-10"></a>
### `EventStore.__init__`

- **定义**：`def __init__(self, data_dir)`
- **定义位置**：`platform/core/events.py:227`（[查看源码](../../../../../platform/core/events.py#L227)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `EventStore` 实例
- **主要调用**：`Path`、`mkdir`、`connect`、`str`、`execute`、`_backfill_event_chain`


<a id="fn-11"></a>
### `EventStore._last_chain_hash`

- **定义**：`def _last_chain_hash(self) -> str`
- **定义位置**：`platform/core/events.py:276`（[查看源码](../../../../../platform/core/events.py#L276)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str|变量 GENESIS_HASH`
- **作用**：内部辅助 last chain hash（主要调用 `execute`、`str`；返回 str|变量 GENESIS_HASH）
- **主要调用**：`execute`、`str`


<a id="fn-12"></a>
### `EventStore._backfill_event_chain`

- **定义**：`def _backfill_event_chain(self) -> None`
- **定义位置**：`platform/core/events.py:282`（[查看源码](../../../../../platform/core/events.py#L282)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：旧库升级：首次见到无链事件时，按现有顺序补建哈希链基线。
- **主要调用**：`int`、`execute`、`_event_content_hash`

<details><summary>docstring / 说明原文</summary>

```text
旧库升级：首次见到无链事件时，按现有顺序补建哈希链基线。
```
</details>


<a id="fn-13"></a>
### `EventStore.mirror_path`

- **定义**：`def mirror_path(self, run_id) -> Path`
- **定义位置**：`platform/core/events.py:326`（[查看源码](../../../../../platform/core/events.py#L326)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `表达式`
- **作用**：某个 run 的镜像文件路径；run_id 为空时落在 _platform 下。
- **主要调用**：`_safe_name`

<details><summary>docstring / 说明原文</summary>

```text
某个 run 的镜像文件路径；run_id 为空时落在 _platform 下。
```
</details>


<a id="fn-14"></a>
### `EventStore.append`

- **定义**：`def append(self, type, *, run_id = None, stage_id = None, attempt_id = None, agent_id = None, actor = None, payload = None) -> Event`
- **定义位置**：`platform/core/events.py:332`（[查看源码](../../../../../platform/core/events.py#L332)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `stage_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `attempt_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `agent_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `actor` | — | `None` | 仅关键字参数 | 否 | — |
  | `payload` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `Event`；静态推断 `变量 event`
- **作用**：追加一条事件，返回带 seq 的 Event。
- **主要调用**：`execute`、`_insert_event`、`_write_mirror`

<details><summary>docstring / 说明原文</summary>

```text
追加一条事件，返回带 seq 的 Event。

第一个参数名就叫 type（遮蔽内建类型是故意的）。
```
</details>


<a id="fn-15"></a>
### `EventStore._insert_event`

- **定义**：`def _insert_event(self, type, *, run_id = None, stage_id = None, attempt_id = None, agent_id = None, actor = None, payload = None) -> Event`
- **定义位置**：`platform/core/events.py:370`（[查看源码](../../../../../platform/core/events.py#L370)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `stage_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `attempt_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `agent_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `actor` | — | `None` | 仅关键字参数 | 否 | — |
  | `payload` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `Event`；静态推断 `变量 event`
- **作用**：把一条事件写进事实库：不开事务也不提交，事务边界由调用方决定。
- **主要调用**：`dict`、`redact`、`new_id`、`_now_iso`、`_dumps`、`execute`、`int`、`Event`、`len`、`to_dict`、`_truncate_payload`、`replace`

<details><summary>docstring / 说明原文</summary>

```text
把一条事件写进事实库：不开事务也不提交，事务边界由调用方决定。

append 与 _Tx.append 共用这一段，保证两条路径写出的事件完全一样。
```
</details>


<a id="fn-16"></a>
### `EventStore._write_mirror`

- **定义**：`def _write_mirror(self, run_id, event: Event) -> None`
- **定义位置**：`platform/core/events.py:453`（[查看源码](../../../../../platform/core/events.py#L453)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `event` | `Event` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 write mirror（主要调用 `mirror_path`、`mkdir`、`open`、`write`）
- **主要调用**：`mirror_path`、`mkdir`、`open`、`write`、`_dumps`、`to_dict`、`flush`、`fsync`、`fileno`、`append`、`str`、`_record_mirror_failure`


<a id="fn-17"></a>
### `EventStore._record_mirror_failure`

- **定义**：`def _record_mirror_failure(self, run_id, exc) -> None`
- **定义位置**：`platform/core/events.py:467`（[查看源码](../../../../../platform/core/events.py#L467)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `exc` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：镜像写失败：只往事实库记一条 mirror.failed，不再镜像（避免递归）。
- **主要调用**：`execute`、`_insert_event`、`dict`、`redact`、`str`、`mirror_path`

<details><summary>docstring / 说明原文</summary>

```text
镜像写失败：只往事实库记一条 mirror.failed，不再镜像（避免递归）。

仍通过 `_insert_event` 写入，保证 event_chain 与事实库同步。
```
</details>


<a id="fn-18"></a>
### `EventStore.transaction`

- **定义**：`def transaction(self)`
- **定义位置**：`platform/core/events.py:496`（[查看源码](../../../../../platform/core/events.py#L496)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@contextlib.contextmanager`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `生成器`
- **作用**：同事务上下文：投影表更新与事件写入放进同一个块里。
- **主要调用**：`execute`、`_Tx`、`pending_mirrors`、`_write_mirror`

<details><summary>docstring / 说明原文</summary>

```text
同事务上下文：投影表更新与事件写入放进同一个块里。

用法：
    with store.transaction() as tx:
        tx.execute("UPDATE runs SET state = ? WHERE run_id = ?", ("running", rid))
        tx.append("run.state.changed", run_id=rid, payload={"from": ..., "to": "running"})

块内正常走完就提交，块内抛异常就整体回滚：投影与事件都不落盘。
镜像在提交之后才追加，顺序与事件一致。
```
</details>


<a id="fn-19"></a>
### `EventStore.last_seq`

- **定义**：`def last_seq(self) -> int`
- **定义位置**：`platform/core/events.py:523`（[查看源码](../../../../../platform/core/events.py#L523)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：方法 last seq（主要调用 `execute`、`int`；返回 int）
- **主要调用**：`execute`、`int`


<a id="fn-20"></a>
### `EventStore.read`

- **定义**：`def read(self, after_seq = 0, limit = 1000) -> list`
- **定义位置**：`platform/core/events.py:529`（[查看源码](../../../../../platform/core/events.py#L529)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `after_seq` | — | `0` | 位置参数 | 否 | — |
  | `limit` | — | `1000` | 位置参数 | 否 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：按 seq 升序读事件。
- **主要调用**：`execute`、`int`、`_row_to_event`

<details><summary>docstring / 说明原文</summary>

```text
按 seq 升序读事件。
```
</details>


<a id="fn-21"></a>
### `EventStore.read_run`

- **定义**：`def read_run(self, run_id, after_seq = 0) -> list`
- **定义位置**：`platform/core/events.py:539`（[查看源码](../../../../../platform/core/events.py#L539)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `after_seq` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：读某个 run 的事件，按 seq 升序。
- **主要调用**：`execute`、`int`、`_row_to_event`

<details><summary>docstring / 说明原文</summary>

```text
读某个 run 的事件，按 seq 升序。
```
</details>


<a id="fn-22"></a>
### `EventStore._row_to_event`

- **定义**：`def _row_to_event(row) -> Event`
- **定义位置**：`platform/core/events.py:552`（[查看源码](../../../../../platform/core/events.py#L552)）
- **种类与所属**：静态方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Event`；静态推断 `Event()`
- **作用**：内部辅助 row to event（主要调用 `Event`、`int`、`loads`；返回 Event()）
- **主要调用**：`Event`、`int`、`loads`


<a id="fn-23"></a>
### `EventStore.write_chain_anchor`

- **定义**：`def write_chain_anchor(self, path = None) -> dict`
- **定义位置**：`platform/core/events.py:569`（[查看源码](../../../../../platform/core/events.py#L569)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 anchor`
- **作用**：把当前事件哈希链链头写成离线/外部可保存的锚点文件。
- **主要调用**：`Path`、`mkdir`、`execute`、`int`、`str`、`_now_iso`、`with_name`、`write_text`、`dumps`、`replace`

<details><summary>docstring / 说明原文</summary>

```text
把当前事件哈希链链头写成离线/外部可保存的锚点文件。

锚点记录 last_seq 与 chain_head；之后继续追加事件不会让锚点失效，
因为 verify 只核对锚点覆盖的前缀。把该文件复制到远程/不可变存储，
即可检测“整条本地链被重算篡改”的情况。
```
</details>


<a id="fn-24"></a>
### `EventStore.verify`

- **定义**：`def verify(self, anchor_path = None) -> dict`
- **定义位置**：`platform/core/events.py:602`（[查看源码](../../../../../platform/core/events.py#L602)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `anchor_path` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：核对事实库与镜像。
- **主要调用**：`execute`、`len`、`int`、`all`、`zip`、`sorted`、`glob`、`open`、`strip`、`loads`、`str`、`get`
- **可能抛出**：`ValueError`

<details><summary>docstring / 说明原文</summary>

```text
核对事实库与镜像。

返回键：ok、count、seq_monotonic、duplicate_ids、mirror_count、mirror_mismatch。
```
</details>


<a id="fn-25"></a>
### `EventStore.close`

- **定义**：`def close(self) -> None`
- **定义位置**：`platform/core/events.py:759`（[查看源码](../../../../../platform/core/events.py#L759)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：关闭连接。幂等。
- **主要调用**：`getattr`、`close`

<details><summary>docstring / 说明原文</summary>

```text
关闭连接。幂等。
```
</details>


<a id="fn-26"></a>
### `EventStore.__enter__`

- **定义**：`def __enter__(self)`
- **定义位置**：`platform/core/events.py:768`（[查看源码](../../../../../platform/core/events.py#L768)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 self`
- **作用**：内部辅助 enter（返回 变量 self）


<a id="fn-27"></a>
### `EventStore.__exit__`

- **定义**：`def __exit__(self, exc_type, exc, tb)`
- **定义位置**：`platform/core/events.py:771`（[查看源码](../../../../../platform/core/events.py#L771)）
- **种类与所属**：方法，属于类 `EventStore`（[EventStore](events.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `exc_type` | — | — | 位置参数 | 是 | — |
  | `exc` | — | — | 位置参数 | 是 | — |
  | `tb` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：内部辅助 exit（主要调用 `close`；返回 bool）
- **主要调用**：`close`


<a id="fn-28"></a>
### `_Tx.__init__`

- **定义**：`def __init__(self, store)`
- **定义位置**：`platform/core/events.py:785`（[查看源码](../../../../../platform/core/events.py#L785)）
- **种类与所属**：方法，属于类 `_Tx`（[_Tx](events.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `store` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Tx` 实例


<a id="fn-29"></a>
### `_Tx.append`

- **定义**：`def append(self, type, *, run_id = None, stage_id = None, attempt_id = None, agent_id = None, actor = None, payload = None) -> Event`
- **定义位置**：`platform/core/events.py:789`（[查看源码](../../../../../platform/core/events.py#L789)）
- **种类与所属**：方法，属于类 `_Tx`（[_Tx](events.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `stage_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `attempt_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `agent_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `actor` | — | `None` | 仅关键字参数 | 否 | — |
  | `payload` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `Event`；静态推断 `变量 event`
- **作用**：在事务里追加一条事件，返回带 seq 的 Event。
- **主要调用**：`_insert_event`、`append`

<details><summary>docstring / 说明原文</summary>

```text
在事务里追加一条事件，返回带 seq 的 Event。

镜像不在这里写：等事务提交之后由 EventStore.transaction 统一追加。
```
</details>


<a id="fn-30"></a>
### `_Tx.execute`

- **定义**：`def execute(self, sql, params = ())`
- **定义位置**：`platform/core/events.py:816`（[查看源码](../../../../../platform/core/events.py#L816)）
- **种类与所属**：方法，属于类 `_Tx`（[_Tx](events.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `sql` | — | — | 位置参数 | 是 | — |
  | `params` | — | `()` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `execute()`
- **作用**：在事务里执行一条 SQL，返回 sqlite3.Cursor。
- **主要调用**：`execute`

<details><summary>docstring / 说明原文</summary>

```text
在事务里执行一条 SQL，返回 sqlite3.Cursor。
```
</details>


<a id="fn-31"></a>
### `_Tx.pending_mirrors`

- **定义**：`def pending_mirrors(self)`
- **定义位置**：`platform/core/events.py:820`（[查看源码](../../../../../platform/core/events.py#L820)）
- **种类与所属**：方法，属于类 `_Tx`（[_Tx](events.py.md#cls-2)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list`
- **作用**：本事务里追加过的事件 [(run_id, Event), ...]，提交后照此顺序写镜像。
- **主要调用**：`list`

<details><summary>docstring / 说明原文</summary>

```text
本事务里追加过的事件 [(run_id, Event), ...]，提交后照此顺序写镜像。
```
</details>
