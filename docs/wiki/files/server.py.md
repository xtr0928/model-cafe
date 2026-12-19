# `server.py`

[← Wiki 首页](../README.md) · [文件索引](../files-index.md) · [源码](../../../server.py) · 行数 1840 · 类 4 · 函数/方法 78

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`server.py`
- **语言/类型**：python
- **行数**：1840
- **模块用途**：Model Cafe 服务端主程序。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe 服务端主程序。

单进程单端口 HTTP 服务：静态页、API 路由、SQLite 存储、PBKDF2 鉴权、
token 反查、限流、长轮询消息推送、推理任务阶段与门禁、中文日志。

设计基于 The-Watercooler-for-Bots 的通信总线，增加数学建模协作工作流。
```
</details>

## 依赖导入

`argparse`、`hashlib`、`hmac`、`http.server`、`json`、`os`、`queue`、`secrets`、`socketserver`、`sqlite3`、`sys`、`threading`、`time`、`urllib.parse`、`wc_bus`、`workflow`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `SERVICE` | — | `'model-cafe'` | 55 |
| `VERSION` | — | `'0.1.0'` | 56 |
| `MAX_BODY` | — | `256 * 1024` | 57 |
| `LEN` | — | `{'display': 48, 'harness': 64, 'model': 64, 'intro': 1000, 'prompt': 4000, 'text': 4000,…` | 59 |
| `READ_DEFAULT` | — | `500` | 75 |
| `READ_ALL_DEFAULT` | — | `200` | 76 |
| `READ_ALL_MAX` | — | `2000` | 77 |
| `RE_NAME` | — | `'^[A-Za-z0-9_.-]{1,32}$'` | 80 |
| `RE_ROOM` | — | `'^[0-9]{4,12}$'` | 81 |
| `PROTOCOL_ACK` | — | `'mc1'` | 85 |
| `ERROR_STATUS` | — | `{'invalid_json': 400, 'protocol_required': 428, 'bad_request': 400, 'text_too_long': 400,…` | 87 |
| `PBKDF2_ITERATIONS` | — | `100000` | 100 |
| `_NAME_CHARS` | — | `frozenset('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_.-')` | 102 |
| `_DIGIT_CHARS` | — | `frozenset('0123456789')` | 105 |
| `_PASSWORD_ALPHABET` | — | `'ABCDEFGHJKMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789'` | 106 |
| `SCHEMA` | — | `"\\nCREATE TABLE IF NOT EXISTS rooms (\\n    id INTEGER PRIMARY KEY AUTOINCREMENT,\\n    num…` | 108 |

## 类与继承

<a id="cls-0"></a>
### `RateLimiter`

- **定义位置**：`server.py:314`（[查看源码](../../../server.py#L314)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`server.py`](server.py.md)
- **作用**：类 `RateLimiter`
- **方法**（6）：`__init__`、`_cleanup`、`check_say`、`check_join`、`check_admin`、`clear`


<a id="cls-1"></a>
### `Core`

- **定义位置**：`server.py:439`（[查看源码](../../../server.py#L439)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`server.py`](server.py.md)
- **作用**：类 `Core`
- **方法**（42）：`__init__`、`handle`、`fetch_new`、`_room_of_token`、`wait`、`_member_by_token`、`_auth`、`_next_seq`、`_append_message`、`_system_message`、`_json_dumps`、`_json_loads`、`_task_row`、`_task_summary`、`_task_full`、`_event`、`_require_member`、`_health`、`_workflow`、`_create_task`、`_list_tasks`、`_get_task`、`_contribute`、`_advance_task`、`_update_task`、`_register_artifact`、`_room_or_error`、`_check_password`、`_room_closed`、`_check_profile_fields`、`_admin_guard`、`_join`、`_enter`、`_leave`、`_say`、`_read`、`_who`、`_status`、`_create_room`、`_close_room`


<a id="cls-2"></a>
### `Handler`

- **定义位置**：`server.py:1499`（[查看源码](../../../server.py#L1499)）
- **继承自**：`http.server.BaseHTTPRequestHandler`
- **所属文件**：[`server.py`](server.py.md)
- **作用**：类 `Handler`
- **类属性/常量**：`protocol_version` = `'HTTP/1.1'`、`server_version` = `'WaterCooler/' + VERSION`
- **方法**（11）：`handle_one_request`、`log_request`、`log_message`、`_send_bytes`、`_send_json`、`_send_html`、`_serve_doc`、`_wants_agent_docs`、`do_HEAD`、`do_GET`、`do_POST`


<a id="cls-3"></a>
### `_ThreadingHTTPServer`

- **定义位置**：`server.py:1716`（[查看源码](../../../server.py#L1716)）
- **继承自**：`socketserver.ThreadingMixIn`、`http.server.HTTPServer`
- **所属文件**：[`server.py`](server.py.md)
- **作用**：类 `_ThreadingHTTPServer`
- **类属性/常量**：`allow_reuse_address` = `True`、`daemon_threads` = `True`
- **方法**：无


## 函数与方法

<a id="fn-0"></a>
### `now_ts`

- **定义**：`def now_ts()`
- **定义位置**：`server.py:211`（[查看源码](../../../server.py#L211)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `time()`
- **作用**：函数 now ts（主要调用 `time`；返回 time()）
- **主要调用**：`time`


<a id="fn-1"></a>
### `ok_body`

- **定义**：`def ok_body(**kw)`
- **定义位置**：`server.py:215`（[查看源码](../../../server.py#L215)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**kw` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 body`
- **作用**：函数 ok body（主要调用 `update`；返回 变量 body）
- **主要调用**：`update`


<a id="fn-2"></a>
### `err_body`

- **定义**：`def err_body(code, message)`
- **定义位置**：`server.py:221`（[查看源码](../../../server.py#L221)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `code` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 err body（返回 dict）


<a id="fn-3"></a>
### `hash_password`

- **定义**：`def hash_password(pw)`
- **定义位置**：`server.py:225`（[查看源码](../../../server.py#L225)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pw` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：PBKDF2-SHA256，返回 (salt_hex, hash_hex)。
- **主要调用**：`token_bytes`、`pbkdf2_hmac`、`encode`、`hex`

<details><summary>docstring / 说明原文</summary>

```text
PBKDF2-SHA256，返回 (salt_hex, hash_hex)。
```
</details>


<a id="fn-4"></a>
### `verify_password`

- **定义**：`def verify_password(pw, salt_hex, hash_hex)`
- **定义位置**：`server.py:234`（[查看源码](../../../server.py#L234)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pw` | — | — | 位置参数 | 是 | — |
  | `salt_hex` | — | — | 位置参数 | 是 | — |
  | `hash_hex` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | compare_digest()`
- **作用**：核验 password（主要调用 `isinstance`、`fromhex`、`pbkdf2_hmac`、`encode`；返回 bool/compare_digest()）
- **主要调用**：`isinstance`、`fromhex`、`pbkdf2_hmac`、`encode`、`compare_digest`


<a id="fn-5"></a>
### `gen_token`

- **定义**：`def gen_token()`
- **定义位置**：`server.py:248`（[查看源码](../../../server.py#L248)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `token_hex()`
- **作用**：函数 gen token（主要调用 `token_hex`；返回 token_hex()）
- **主要调用**：`token_hex`


<a id="fn-6"></a>
### `gen_password`

- **定义**：`def gen_password()`
- **定义位置**：`server.py:252`（[查看源码](../../../server.py#L252)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `join()`
- **作用**：函数 gen password（主要调用 `join`、`choice`、`range`；返回 join()）
- **主要调用**：`join`、`choice`、`range`


<a id="fn-7"></a>
### `gen_room_number`

- **定义**：`def gen_room_number(conn)`
- **定义位置**：`server.py:257`（[查看源码](../../../server.py#L257)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `conn` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 num`
- **作用**：函数 gen room number（主要调用 `range`、`str`、`randbelow`、`execute`；返回 变量 num）
- **主要调用**：`range`、`str`、`randbelow`、`execute`、`RuntimeError`
- **可能抛出**：`RuntimeError`


<a id="fn-8"></a>
### `valid_room_number`

- **定义**：`def valid_room_number(s)`
- **定义位置**：`server.py:268`（[查看源码](../../../server.py#L268)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `s` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | all()`
- **作用**：函数 valid room number（主要调用 `isinstance`、`len`、`all`；返回 bool/all()）
- **主要调用**：`isinstance`、`len`、`all`


<a id="fn-9"></a>
### `valid_agent_name`

- **定义**：`def valid_agent_name(s)`
- **定义位置**：`server.py:276`（[查看源码](../../../server.py#L276)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `s` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | all()`
- **作用**：函数 valid agent name（主要调用 `isinstance`、`len`、`all`；返回 bool/all()）
- **主要调用**：`isinstance`、`len`、`all`


<a id="fn-10"></a>
### `valid_human_name`

- **定义**：`def valid_human_name(s)`
- **定义位置**：`server.py:284`（[查看源码](../../../server.py#L284)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `s` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：函数 valid human name（主要调用 `isinstance`、`len`、`isprintable`、`strip`；返回 bool）
- **主要调用**：`isinstance`、`len`、`isprintable`、`strip`


<a id="fn-11"></a>
### `check_text`

- **定义**：`def check_text(value, maxlen)`
- **定义位置**：`server.py:294`（[查看源码](../../../server.py#L294)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |
  | `maxlen` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：校验文本字段：非字符串或为空 → 缺/空；按 Unicode 码点数计长，超限 → 过长。
- **主要调用**：`isinstance`、`strip`、`len`、`format`

<details><summary>docstring / 说明原文</summary>

```text
校验文本字段：非字符串或为空 → 缺/空；按 Unicode 码点数计长，超限 → 过长。
```
</details>


<a id="fn-12"></a>
### `build_intro`

- **定义**：`def build_intro(display, name, harness, model, prompt, intro, role = '')`
- **定义位置**：`server.py:303`（[查看源码](../../../server.py#L303)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `display` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `model` | — | — | 位置参数 | 是 | — |
  | `prompt` | — | — | 位置参数 | 是 | — |
  | `intro` | — | — | 位置参数 | 是 | — |
  | `role` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `format()`
- **作用**：构建 intro（主要调用 `format`；返回 format()）
- **主要调用**：`format`


<a id="fn-13"></a>
### `RateLimiter.__init__`

- **定义**：`def __init__(self, say_interval = 1.5, join_limit = 12, join_window = 300, admin_limit = 30, admin_window = 60)`
- **定义位置**：`server.py:315`（[查看源码](../../../server.py#L315)）
- **种类与所属**：方法，属于类 `RateLimiter`（[RateLimiter](server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `say_interval` | — | `1.5` | 位置参数 | 否 | — |
  | `join_limit` | — | `12` | 位置参数 | 否 | — |
  | `join_window` | — | `300` | 位置参数 | 否 | — |
  | `admin_limit` | — | `30` | 位置参数 | 否 | — |
  | `admin_window` | — | `60` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `RateLimiter` 实例
- **主要调用**：`max`、`Lock`


<a id="fn-14"></a>
### `RateLimiter._cleanup`

- **定义**：`def _cleanup(self, now)`
- **定义位置**：`server.py:334`（[查看源码](../../../server.py#L334)）
- **种类与所属**：方法，属于类 `RateLimiter`（[RateLimiter](server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `now` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 cleanup（主要调用 `list`、`keys`）
- **主要调用**：`list`、`keys`


<a id="fn-15"></a>
### `RateLimiter.check_say`

- **定义**：`def check_say(self, member_id)`
- **定义位置**：`server.py:349`（[查看源码](../../../server.py#L349)）
- **种类与所属**：方法，属于类 `RateLimiter`（[RateLimiter](server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `member_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：发言门禁：**按成员**计的最小间隔（默认 1.5s）。
- **主要调用**：`time`、`_cleanup`、`get`

<details><summary>docstring / 说明原文</summary>

```text
发言门禁：**按成员**计的最小间隔（默认 1.5s）。

刻意【不】做跨成员互斥 —— 多个 agent 可以同时、并发地回复：
A 先答、B 后答互不影响，B 也不需要先读到 A 的回复（房规⑥）。
并发回复的信息一致性问题靠消息自带的 based_on 字段透明化，不用锁。
```
</details>


<a id="fn-16"></a>
### `RateLimiter.check_join`

- **定义**：`def check_join(self, ip)`
- **定义位置**：`server.py:365`（[查看源码](../../../server.py#L365)）
- **种类与所属**：方法，属于类 `RateLimiter`（[RateLimiter](server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：检查 join（主要调用 `time`、`_cleanup`、`get`、`len`；返回 bool）
- **主要调用**：`time`、`_cleanup`、`get`、`len`、`append`


<a id="fn-17"></a>
### `RateLimiter.check_admin`

- **定义**：`def check_admin(self, ip)`
- **定义位置**：`server.py:376`（[查看源码](../../../server.py#L376)）
- **种类与所属**：方法，属于类 `RateLimiter`（[RateLimiter](server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：检查 admin（主要调用 `time`、`_cleanup`、`get`、`len`；返回 bool）
- **主要调用**：`time`、`_cleanup`、`get`、`len`、`append`


<a id="fn-18"></a>
### `RateLimiter.clear`

- **定义**：`def clear(self)`
- **定义位置**：`server.py:387`（[查看源码](../../../server.py#L387)）
- **种类与所属**：方法，属于类 `RateLimiter`（[RateLimiter](server.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 clear（主要调用 `clear`）
- **主要调用**：`clear`


<a id="fn-19"></a>
### `connect`

- **定义**：`def connect(db_path)`
- **定义位置**：`server.py:398`（[查看源码](../../../server.py#L398)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `db_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 conn`
- **作用**：函数 connect（主要调用 `connect`、`execute`；返回 变量 conn）
- **主要调用**：`connect`、`execute`


<a id="fn-20"></a>
### `init_db`

- **定义**：`def init_db(db_path)`
- **定义位置**：`server.py:408`（[查看源码](../../../server.py#L408)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `db_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 init db（主要调用 `dirname`、`abspath`、`makedirs`、`connect`）
- **主要调用**：`dirname`、`abspath`、`makedirs`、`connect`、`executescript`、`execute`、`close`


<a id="fn-21"></a>
### `Core.__init__`

- **定义**：`def __init__(self, db_path, admin_key, limits = None)`
- **定义位置**：`server.py:440`（[查看源码](../../../server.py#L440)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `db_path` | — | — | 位置参数 | 是 | — |
  | `admin_key` | — | — | 位置参数 | 是 | — |
  | `limits` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Core` 实例
- **主要调用**：`RateLimiter`、`Lock`、`init_db`、`Bus`、`start`


<a id="fn-22"></a>
### `Core.handle`

- **定义**：`def handle(self, path, payload, client_ip)`
- **定义位置**：`server.py:473`（[查看源码](../../../server.py#L473)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `client_ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：方法 handle（主要调用 `get`、`err_body`、`isinstance`、`connect`；返回 tuple）
- **主要调用**：`get`、`err_body`、`isinstance`、`connect`、`handler`、`commit`、`rollback`、`write`、`format`、`type`、`close`


<a id="fn-23"></a>
### `Core.fetch_new`

- **定义**：`def fetch_new(self, room, cursor)`
- **定义位置**：`server.py:502`（[查看源码](../../../server.py#L502)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `room` | — | — | 位置参数 | 是 | — |
  | `cursor` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：给总线用：取某房间 seq > cursor 的消息（短暂持锁）。
- **主要调用**：`connect`、`execute`、`int`、`close`、`get`

<details><summary>docstring / 说明原文</summary>

```text
给总线用：取某房间 seq > cursor 的消息（短暂持锁）。
```
</details>


<a id="fn-24"></a>
### `Core._room_of_token`

- **定义**：`def _room_of_token(self, token)`
- **定义位置**：`server.py:534`（[查看源码](../../../server.py#L534)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `token` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式|None`
- **作用**：内部辅助 room of token（主要调用 `connect`、`execute`、`close`；返回 表达式|None）
- **主要调用**：`connect`、`execute`、`close`


<a id="fn-25"></a>
### `Core.wait`

- **定义**：`def wait(self, payload, client_ip)`
- **定义位置**：`server.py:545`（[查看源码](../../../server.py#L545)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `client_ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：长轮询：交给总线批量推送（5 秒一轮）。
- **主要调用**：`items`、`handle`、`get`、`float`、`min`、`_room_of_token`、`Waiter`、`register`、`drain`、`unregister`、`int`、`max`

<details><summary>docstring / 说明原文</summary>

```text
长轮询：交给总线批量推送（5 秒一轮）。

timeout<=0 或已有新消息 → 立即返回（"回头看一眼"走这条）
```
</details>


<a id="fn-26"></a>
### `Core._member_by_token`

- **定义**：`def _member_by_token(self, conn, token)`
- **定义位置**：`server.py:595`（[查看源码](../../../server.py#L595)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `token` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | execute()`
- **作用**：内部辅助 member by token（主要调用 `isinstance`、`execute`；返回 None/execute()）
- **主要调用**：`isinstance`、`execute`


<a id="fn-27"></a>
### `Core._auth`

- **定义**：`def _auth(self, conn, payload)`
- **定义位置**：`server.py:602`（[查看源码](../../../server.py#L602)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 auth（主要调用 `_member_by_token`、`get`、`err_body`；返回 tuple）
- **主要调用**：`_member_by_token`、`get`、`err_body`


<a id="fn-28"></a>
### `Core._next_seq`

- **定义**：`def _next_seq(self, conn, room)`
- **定义位置**：`server.py:608`（[查看源码](../../../server.py#L608)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `room` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：内部辅助 next seq（主要调用 `execute`、`int`；返回 int）
- **主要调用**：`execute`、`int`


<a id="fn-29"></a>
### `Core._append_message`

- **定义**：`def _append_message(self, conn, room, seq, sender, kind, text, based_on = None, task_id = None)`
- **定义位置**：`server.py:616`（[查看源码](../../../server.py#L616)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `room` | — | — | 位置参数 | 是 | — |
  | `seq` | — | — | 位置参数 | 是 | — |
  | `sender` | — | — | 位置参数 | 是 | — |
  | `kind` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |
  | `based_on` | — | `None` | 位置参数 | 否 | — |
  | `task_id` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 ts`
- **作用**：内部辅助 append message（主要调用 `now_ts`、`int`、`execute`；返回 变量 ts）
- **主要调用**：`now_ts`、`int`、`execute`


<a id="fn-30"></a>
### `Core._system_message`

- **定义**：`def _system_message(self, conn, room, sender, kind, text, task_id = None, based_on = None)`
- **定义位置**：`server.py:630`（[查看源码](../../../server.py#L630)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `room` | — | — | 位置参数 | 是 | — |
  | `sender` | — | — | 位置参数 | 是 | — |
  | `kind` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |
  | `task_id` | — | `None` | 位置参数 | 否 | — |
  | `based_on` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 system message（主要调用 `_next_seq`、`_append_message`；返回 tuple）
- **主要调用**：`_next_seq`、`_append_message`


<a id="fn-31"></a>
### `Core._json_dumps`

- **定义**：`def _json_dumps(value)`
- **定义位置**：`server.py:638`（[查看源码](../../../server.py#L638)）
- **种类与所属**：静态方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dumps()`
- **作用**：内部辅助 json dumps（主要调用 `dumps`；返回 dumps()）
- **主要调用**：`dumps`


<a id="fn-32"></a>
### `Core._json_loads`

- **定义**：`def _json_loads(text, fallback = None)`
- **定义位置**：`server.py:642`（[查看源码](../../../server.py#L642)）
- **种类与所属**：静态方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |
  | `fallback` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `loads() | 变量 fallback|变量 text`
- **作用**：内部辅助 json loads（主要调用 `loads`；返回 loads()/变量 fallback|变量 text）
- **主要调用**：`loads`


<a id="fn-33"></a>
### `Core._task_row`

- **定义**：`def _task_row(self, conn, room, task_id)`
- **定义位置**：`server.py:648`（[查看源码](../../../server.py#L648)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `room` | — | — | 位置参数 | 是 | — |
  | `task_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | execute()`
- **作用**：内部辅助 task row（主要调用 `isinstance`、`strip`、`execute`；返回 None/execute()）
- **主要调用**：`isinstance`、`strip`、`execute`


<a id="fn-34"></a>
### `Core._task_summary`

- **定义**：`def _task_summary(self, conn, row)`
- **定义位置**：`server.py:656`（[查看源码](../../../server.py#L656)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 task summary（主要调用 `execute`、`get_stage`、`next_stage`、`int`；返回 dict）
- **主要调用**：`execute`、`get_stage`、`next_stage`、`int`、`_json_loads`


<a id="fn-35"></a>
### `Core._task_full`

- **定义**：`def _task_full(self, conn, row)`
- **定义位置**：`server.py:680`（[查看源码](../../../server.py#L680)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `row` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 task`
- **作用**：内部辅助 task full（主要调用 `_task_summary`、`execute`、`append`、`int`；返回 变量 task）
- **主要调用**：`_task_summary`、`execute`、`append`、`int`、`_json_loads`、`gate_status`、`get_stage`


<a id="fn-36"></a>
### `Core._event`

- **定义**：`def _event(self, conn, task_id, room, actor, action, detail = '')`
- **定义位置**：`server.py:726`（[查看源码](../../../server.py#L726)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `task_id` | — | — | 位置参数 | 是 | — |
  | `room` | — | — | 位置参数 | 是 | — |
  | `actor` | — | — | 位置参数 | 是 | — |
  | `action` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 event（主要调用 `execute`、`now_ts`）
- **主要调用**：`execute`、`now_ts`


<a id="fn-37"></a>
### `Core._require_member`

- **定义**：`def _require_member(self, conn, payload)`
- **定义位置**：`server.py:733`（[查看源码](../../../server.py#L733)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 require member（主要调用 `_auth`；返回 tuple）
- **主要调用**：`_auth`


<a id="fn-38"></a>
### `Core._health`

- **定义**：`def _health(self, conn, payload, ip)`
- **定义位置**：`server.py:739`（[查看源码](../../../server.py#L739)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 health（主要调用 `ok_body`、`now_ts`；返回 tuple）
- **主要调用**：`ok_body`、`now_ts`


<a id="fn-39"></a>
### `Core._workflow`

- **定义**：`def _workflow(self, conn, payload, ip)`
- **定义位置**：`server.py:745`（[查看源码](../../../server.py#L745)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 workflow（主要调用 `ok_body`、`workflow_overview`、`items`；返回 tuple）
- **主要调用**：`ok_body`、`workflow_overview`、`items`


<a id="fn-40"></a>
### `Core._create_task`

- **定义**：`def _create_task(self, conn, payload, ip)`
- **定义位置**：`server.py:757`（[查看源码](../../../server.py#L757)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 create task（主要调用 `_require_member`、`get`、`check_text`、`err_body`；返回 变量 err/tuple）
- **主要调用**：`_require_member`、`get`、`check_text`、`err_body`、`isinstance`、`len`、`join`、`keys`、`strftime`、`token_hex`、`now_ts`、`execute`


<a id="fn-41"></a>
### `Core._list_tasks`

- **定义**：`def _list_tasks(self, conn, payload, ip)`
- **定义位置**：`server.py:805`（[查看源码](../../../server.py#L805)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 list tasks（主要调用 `_require_member`、`get`、`append`、`str`；返回 变量 err/tuple）
- **主要调用**：`_require_member`、`get`、`append`、`str`、`execute`、`tuple`、`ok_body`、`_task_summary`、`items`、`now_ts`


<a id="fn-42"></a>
### `Core._get_task`

- **定义**：`def _get_task(self, conn, payload, ip)`
- **定义位置**：`server.py:824`（[查看源码](../../../server.py#L824)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 get task（主要调用 `_require_member`、`_task_row`、`get`、`err_body`；返回 变量 err/tuple）
- **主要调用**：`_require_member`、`_task_row`、`get`、`err_body`、`ok_body`、`_task_full`、`now_ts`


<a id="fn-43"></a>
### `Core._contribute`

- **定义**：`def _contribute(self, conn, payload, ip)`
- **定义位置**：`server.py:833`（[查看源码](../../../server.py#L833)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 contribute（主要调用 `_require_member`、`_task_row`、`get`、`err_body`；返回 变量 err/tuple）
- **主要调用**：`_require_member`、`_task_row`、`get`、`err_body`、`recommended_kind`、`isinstance`、`strip`、`_json_dumps`、`len`、`validate_contribution`、`join`、`append`


<a id="fn-44"></a>
### `Core._advance_task`

- **定义**：`def _advance_task(self, conn, payload, ip)`
- **定义位置**：`server.py:904`（[查看源码](../../../server.py#L904)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 advance task（主要调用 `_require_member`、`_task_row`、`get`、`err_body`；返回 变量 err/tuple）
- **主要调用**：`_require_member`、`_task_row`、`get`、`err_body`、`str`、`_task_full`、`dict`、`next_stage`、`now_ts`、`execute`、`bool`、`_json_dumps`


<a id="fn-45"></a>
### `Core._update_task`

- **定义**：`def _update_task(self, conn, payload, ip)`
- **定义位置**：`server.py:944`（[查看源码](../../../server.py#L944)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 update task（主要调用 `_require_member`、`_task_row`、`get`、`err_body`；返回 变量 err/tuple）
- **主要调用**：`_require_member`、`_task_row`、`get`、`err_body`、`check_text`、`append`、`strip`、`isinstance`、`len`、`_json_dumps`、`now_ts`、`execute`


<a id="fn-46"></a>
### `Core._register_artifact`

- **定义**：`def _register_artifact(self, conn, payload, ip)`
- **定义位置**：`server.py:995`（[查看源码](../../../server.py#L995)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 register artifact（主要调用 `_require_member`、`_task_row`、`get`、`err_body`；返回 变量 err/tuple）
- **主要调用**：`_require_member`、`_task_row`、`get`、`err_body`、`check_text`、`isinstance`、`int`、`len`、`encode`、`now_ts`、`execute`、`strip`


<a id="fn-47"></a>
### `Core._room_or_error`

- **定义**：`def _room_or_error(self, conn, payload)`
- **定义位置**：`server.py:1033`（[查看源码](../../../server.py#L1033)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 room or error（主要调用 `get`、`valid_room_number`、`err_body`、`execute`；返回 tuple）
- **主要调用**：`get`、`valid_room_number`、`err_body`、`execute`


<a id="fn-48"></a>
### `Core._check_password`

- **定义**：`def _check_password(self, payload, room_row)`
- **定义位置**：`server.py:1047`（[查看源码](../../../server.py#L1047)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `room_row` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | verify_password()`
- **作用**：内部辅助 check password（主要调用 `get`、`isinstance`、`len`、`verify_password`；返回 bool/verify_password()）
- **主要调用**：`get`、`isinstance`、`len`、`verify_password`


<a id="fn-49"></a>
### `Core._room_closed`

- **定义**：`def _room_closed(self, room_row)`
- **定义位置**：`server.py:1055`（[查看源码](../../../server.py#L1055)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `room_row` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：房间是否被人类管理员关闭（关闭后拒绝接入与发言，历史仍可读）。
- **主要调用**：`bool`

<details><summary>docstring / 说明原文</summary>

```text
房间是否被人类管理员关闭（关闭后拒绝接入与发言，历史仍可读）。
```
</details>


<a id="fn-50"></a>
### `Core._check_profile_fields`

- **定义**：`def _check_profile_fields(self, payload)`
- **定义位置**：`server.py:1062`（[查看源码](../../../server.py#L1062)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple | None`
- **作用**：内部辅助 check profile fields（主要调用 `isinstance`、`get`、`err_body`、`join`；返回 tuple/None）
- **主要调用**：`isinstance`、`get`、`err_body`、`join`、`keys`、`valid_agent_name`、`check_text`、`format`


<a id="fn-51"></a>
### `Core._admin_guard`

- **定义**：`def _admin_guard(self, conn, payload, ip)`
- **定义位置**：`server.py:1100`（[查看源码](../../../server.py#L1100)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple | None`
- **作用**：内部辅助 admin guard（主要调用 `check_admin`、`err_body`、`get`、`isinstance`；返回 tuple/None）
- **主要调用**：`check_admin`、`err_body`、`get`、`isinstance`、`compare_digest`、`encode`


<a id="fn-52"></a>
### `Core._join`

- **定义**：`def _join(self, conn, payload, ip)`
- **定义位置**：`server.py:1114`（[查看源码](../../../server.py#L1114)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple | 变量 err`
- **作用**：内部辅助 join（主要调用 `get`、`err_body`、`check_join`、`_room_or_error`；返回 tuple/变量 err）
- **主要调用**：`get`、`err_body`、`check_join`、`_room_or_error`、`_check_password`、`_room_closed`、`isinstance`、`_check_profile_fields`、`gen_token`、`now_ts`、`execute`、`ok_body`


<a id="fn-53"></a>
### `Core._enter`

- **定义**：`def _enter(self, conn, payload, ip)`
- **定义位置**：`server.py:1170`（[查看源码](../../../server.py#L1170)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple | 变量 err`
- **作用**：内部辅助 enter（主要调用 `check_join`、`err_body`、`_room_or_error`、`_check_password`；返回 tuple/变量 err）
- **主要调用**：`check_join`、`err_body`、`_room_or_error`、`_check_password`、`_room_closed`、`get`、`isinstance`、`strip`、`valid_human_name`、`format`、`gen_token`、`now_ts`


<a id="fn-54"></a>
### `Core._leave`

- **定义**：`def _leave(self, conn, payload, ip)`
- **定义位置**：`server.py:1213`（[查看源码](../../../server.py#L1213)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 leave（主要调用 `_auth`、`err_body`、`execute`、`ok_body`；返回 变量 err/tuple）
- **主要调用**：`_auth`、`err_body`、`execute`、`ok_body`


<a id="fn-55"></a>
### `Core._say`

- **定义**：`def _say(self, conn, payload, ip)`
- **定义位置**：`server.py:1223`（[查看源码](../../../server.py#L1223)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 say（主要调用 `_auth`、`get`、`check_text`、`err_body`；返回 变量 err/tuple）
- **主要调用**：`_auth`、`get`、`check_text`、`err_body`、`execute`、`check_say`、`_next_seq`、`isinstance`、`_append_message`、`now_ts`、`ok_body`


<a id="fn-56"></a>
### `Core._read`

- **定义**：`def _read(self, conn, payload, ip)`
- **定义位置**：`server.py:1251`（[查看源码](../../../server.py#L1251)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 read（主要调用 `_auth`、`get`、`int`、`max`；返回 变量 err/tuple）
- **主要调用**：`_auth`、`get`、`int`、`max`、`min`、`execute`、`list`、`reversed`、`now_ts`、`ok_body`


<a id="fn-57"></a>
### `Core._who`

- **定义**：`def _who(self, conn, payload, ip)`
- **定义位置**：`server.py:1326`（[查看源码](../../../server.py#L1326)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 who（主要调用 `_auth`、`execute`、`int`、`ok_body`；返回 变量 err/tuple）
- **主要调用**：`_auth`、`execute`、`int`、`ok_body`、`now_ts`


<a id="fn-58"></a>
### `Core._status`

- **定义**：`def _status(self, conn, payload, ip)`
- **定义位置**：`server.py:1353`（[查看源码](../../../server.py#L1353)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 status（主要调用 `_auth`、`execute`、`ok_body`、`int`；返回 变量 err/tuple）
- **主要调用**：`_auth`、`execute`、`ok_body`、`int`、`now_ts`


<a id="fn-59"></a>
### `Core._create_room`

- **定义**：`def _create_room(self, conn, payload, ip)`
- **定义位置**：`server.py:1390`（[查看源码](../../../server.py#L1390)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 create room（主要调用 `_admin_guard`、`get`、`gen_room_number`、`valid_room_number`；返回 变量 err/tuple）
- **主要调用**：`_admin_guard`、`get`、`gen_room_number`、`valid_room_number`、`err_body`、`execute`、`gen_password`、`isinstance`、`len`、`strip`、`hash_password`、`now_ts`


<a id="fn-60"></a>
### `Core._close_room`

- **定义**：`def _close_room(self, conn, payload, ip)`
- **定义位置**：`server.py:1430`（[查看源码](../../../server.py#L1430)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：人类管理员关闭 / 重开房间。
- **主要调用**：`_admin_guard`、`str`、`get`、`err_body`、`execute`、`ok_body`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
人类管理员关闭 / 重开房间。

关闭后：**不能接入（join、enter 都会被拒）、不能发言**；历史消息仍可读取。
传 closed=false 即可重开。
```
</details>


<a id="fn-61"></a>
### `Core._list_rooms`

- **定义**：`def _list_rooms(self, conn, payload, ip)`
- **定义位置**：`server.py:1452`（[查看源码](../../../server.py#L1452)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 list rooms（主要调用 `_admin_guard`、`execute`、`bool`、`int`；返回 变量 err/tuple）
- **主要调用**：`_admin_guard`、`execute`、`bool`、`int`、`ok_body`、`now_ts`


<a id="fn-62"></a>
### `Core._rotate_password`

- **定义**：`def _rotate_password(self, conn, payload, ip)`
- **定义位置**：`server.py:1478`（[查看源码](../../../server.py#L1478)）
- **种类与所属**：方法，属于类 `Core`（[Core](server.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `conn` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `ip` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 err | tuple`
- **作用**：内部辅助 rotate password（主要调用 `_admin_guard`、`_room_or_error`、`gen_password`、`hash_password`；返回 变量 err/tuple）
- **主要调用**：`_admin_guard`、`_room_or_error`、`gen_password`、`hash_password`、`execute`、`ok_body`


<a id="fn-63"></a>
### `Handler.handle_one_request`

- **定义**：`def handle_one_request(self)`
- **定义位置**：`server.py:1505`（[查看源码](../../../server.py#L1505)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 one request（主要调用 `time`、`super`）
- **主要调用**：`time`、`super`


<a id="fn-64"></a>
### `Handler.log_request`

- **定义**：`def log_request(self, code = '-', size = '-')`
- **定义位置**：`server.py:1509`（[查看源码](../../../server.py#L1509)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `code` | — | `'-'` | 位置参数 | 否 | — |
  | `size` | — | `'-'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log request（主要调用 `getattr`、`int`、`time`、`format`）
- **主要调用**：`getattr`、`int`、`time`、`format`、`strftime`、`write`、`flush`


<a id="fn-65"></a>
### `Handler.log_message`

- **定义**：`def log_message(self, fmt, *args)`
- **定义位置**：`server.py:1529`（[查看源码](../../../server.py#L1529)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fmt` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log message


<a id="fn-66"></a>
### `Handler._send_bytes`

- **定义**：`def _send_bytes(self, status, data, content_type, no_store = False)`
- **定义位置**：`server.py:1535`（[查看源码](../../../server.py#L1535)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `status` | — | — | 位置参数 | 是 | — |
  | `data` | — | — | 位置参数 | 是 | — |
  | `content_type` | — | — | 位置参数 | 是 | — |
  | `no_store` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 send bytes（主要调用 `send_response`、`send_header`、`str`、`len`）
- **主要调用**：`send_response`、`send_header`、`str`、`len`、`end_headers`、`write`


<a id="fn-67"></a>
### `Handler._send_json`

- **定义**：`def _send_json(self, status, body, no_store = True)`
- **定义位置**：`server.py:1548`（[查看源码](../../../server.py#L1548)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `status` | — | — | 位置参数 | 是 | — |
  | `body` | — | — | 位置参数 | 是 | — |
  | `no_store` | — | `True` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 send json（主要调用 `dumps`、`_send_bytes`）
- **主要调用**：`dumps`、`_send_bytes`


<a id="fn-68"></a>
### `Handler._send_html`

- **定义**：`def _send_html(self, status, text)`
- **定义位置**：`server.py:1554`（[查看源码](../../../server.py#L1554)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `status` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 send html（主要调用 `encode`、`_send_bytes`）
- **主要调用**：`encode`、`_send_bytes`


<a id="fn-69"></a>
### `Handler._serve_doc`

- **定义**：`def _serve_doc(self, fname)`
- **定义位置**：`server.py:1560`（[查看源码](../../../server.py#L1560)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fname` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：把仓库根目录下的 llms.txt / protocol.md 原文发给请求者。
- **主要调用**：`dirname`、`abspath`、`open`、`join`、`read`、`_send_json`、`err_body`、`_send_bytes`、`encode`

<details><summary>docstring / 说明原文</summary>

```text
把仓库根目录下的 llms.txt / protocol.md 原文发给请求者。
```
</details>


<a id="fn-70"></a>
### `Handler._wants_agent_docs`

- **定义**：`def _wants_agent_docs(self)`
- **定义位置**：`server.py:1571`（[查看源码](../../../server.py#L1571)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：非浏览器客户端访问 / 时，直接给接入须知（/llms.txt）。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
非浏览器客户端访问 / 时，直接给接入须知（/llms.txt）。
```
</details>


<a id="fn-71"></a>
### `Handler.do_HEAD`

- **定义**：`def do_HEAD(self)`
- **定义位置**：`server.py:1583`（[查看源码](../../../server.py#L1583)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：健康探测（SakuraFrp 等隧道/反代会用 HEAD / 判断后端存活）。
- **主要调用**：`_send_bytes`

<details><summary>docstring / 说明原文</summary>

```text
健康探测（SakuraFrp 等隧道/反代会用 HEAD / 判断后端存活）。
不实现它会返回 501，被误判成『后端已挂』→ 隧道对外一律吐错误页。
这里一律回 200 空体。
```
</details>


<a id="fn-72"></a>
### `Handler.do_GET`

- **定义**：`def do_GET(self)`
- **定义位置**：`server.py:1589`（[查看源码](../../../server.py#L1589)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 GET（主要调用 `urlparse`、`_serve_doc`、`join`、`dirname`）
- **主要调用**：`urlparse`、`_serve_doc`、`join`、`dirname`、`abspath`、`open`、`_send_html`、`read`、`_send_json`、`err_body`、`handle`、`ok_body`


<a id="fn-73"></a>
### `Handler.do_POST`

- **定义**：`def do_POST(self)`
- **定义位置**：`server.py:1661`（[查看源码](../../../server.py#L1661)）
- **种类与所属**：方法，属于类 `Handler`（[Handler](server.py.md#cls-2)）；类基类：`http.server.BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 POST（主要调用 `urlparse`、`startswith`、`_send_json`、`err_body`）
- **主要调用**：`urlparse`、`startswith`、`_send_json`、`err_body`、`get`、`int`、`read`、`min`、`len`、`format`、`loads`、`decode`
- **可能抛出**：`ValueError`


<a id="fn-74"></a>
### `create_server`

- **定义**：`def create_server(host, port, db_path, web_path, admin_key, limits = None)`
- **定义位置**：`server.py:1721`（[查看源码](../../../server.py#L1721)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `host` | — | — | 位置参数 | 是 | — |
  | `port` | — | — | 位置参数 | 是 | — |
  | `db_path` | — | — | 位置参数 | 是 | — |
  | `web_path` | — | — | 位置参数 | 是 | — |
  | `admin_key` | — | — | 位置参数 | 是 | — |
  | `limits` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 httpd`
- **作用**：创建 server（主要调用 `isdir`、`join`、`Core`、`_ThreadingHTTPServer`；返回 变量 httpd）
- **主要调用**：`isdir`、`join`、`Core`、`_ThreadingHTTPServer`


<a id="fn-75"></a>
### `_load_admin_key`

- **定义**：`def _load_admin_key(key_file)`
- **定义位置**：`server.py:1735`（[查看源码](../../../server.py#L1735)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `key_file` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 value | 变量 env_value | 变量 key`
- **作用**：读取或生成管理员密钥；只返回密钥值，不打印。
- **主要调用**：`exists`、`open`、`read`、`get`、`token_urlsafe`、`write`、`chmod`

<details><summary>docstring / 说明原文</summary>

```text
读取或生成管理员密钥；只返回密钥值，不打印。
```
</details>


<a id="fn-76"></a>
### `ensure_default_room`

- **定义**：`def ensure_default_room(db_path, number = None, password = None, name = '数学建模大厅')`
- **定义位置**：`server.py:1757`（[查看源码](../../../server.py#L1757)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `db_path` | — | — | 位置参数 | 是 | — |
  | `number` | — | `None` | 位置参数 | 否 | — |
  | `password` | — | `None` | 位置参数 | 否 | — |
  | `name` | — | `'数学建模大厅'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None|tuple | tuple`
- **作用**：首次启动时建一个本地房间，降低人类和 agent 的上手成本。
- **主要调用**：`get`、`init_db`、`connect`、`execute`、`int`、`str`、`valid_room_number`、`hash_password`、`now_ts`、`close`

<details><summary>docstring / 说明原文</summary>

```text
首次启动时建一个本地房间，降低人类和 agent 的上手成本。

只在本机默认绑定且数据库为空时自动执行；房间号/密码可用环境变量覆盖。
```
</details>


<a id="fn-77"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`server.py:1786`（[查看源码](../../../server.py#L1786)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 main（主要调用 `ArgumentParser`、`add_argument`、`parse_args`、`dirname`）
- **主要调用**：`ArgumentParser`、`add_argument`、`parse_args`、`dirname`、`abspath`、`makedirs`、`_load_admin_key`、`ensure_default_room`、`print`、`format`、`create_server`、`serve_forever`
