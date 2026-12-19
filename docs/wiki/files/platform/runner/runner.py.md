# `platform/runner/runner.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/runner.py) · 行数 3543 · 类 2 · 函数/方法 65

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/runner.py`
- **语言/类型**：python
- **行数**：3543
- **模块用途**：工头：按阶段表把一个工作流跑完（M3 契约第 9 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
工头：按阶段表把一个工作流跑完（M3 契约第 9 节）。

执行顺序（契约第 9 节）：

1. gitops.ensure_baseline（allow_dirty 透传）→ run 状态 initialized
2. flow.load_flow（十项校验）→ flow.loaded、flow.validated
3. binding.load_binding → binding.loaded
4. preflight → checked / blocked / downgraded
5. 写 run.json → run 状态 bound → running
6. 按拓扑序逐个 agent_stage 节点
7. 全部阶段跑完 → run 状态 succeeded，写 run.json 的 ended_at 与 status

纪律（三条容易踩的坑）：

- **Stage 必须先置 gating 再置 succeeded。** 迁移表不允许 running 直接到
  succeeded；gating 就是本阶段产物校验那一步（M3 没有独立门禁，产物校验即门禁）。
- **事务不嵌套。** StateStore 的每个方法自己开一个事务（EventStore.transaction()）。
  不得在 EventStore.transaction() 块里再调 StateStore 的任何方法，也不得在事务块里
  调 EventStore.append；要在一个事务里同时写投影与事件，只能用 tx.execute 与 tx.append。
- **提交服务器的两个环境变量必须成对给。** CAFE_MCP_STAGE_SPEC 与 CAFE_MCP_OUT_DIR
  只给一个，服务器会启动失败并以退出码 2 结束。
- **门禁先于成功。** mustFix 门禁在验证阶段置 succeeded 之前跑；不通过就把
  阶段置 failed、run 按失败矩阵置终态 blocked，不许先置成功再补拦。
- **outbox 收尾才 flush。** 成功与失败两条路径都要 flush 一次（放在 finally 里），
  sync_unknown 必须留痕。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`re`、`shutil`、`sqlite3`、`sys`、`threading`、`datetime`、`pathlib`、`gitops`、`core.errors`、`core.events`、`core.jsonschema`、`core.ids`、`core`、`host.acp`、`host.dialects.kimi`、`host.dialects.mcode`、`host.dialects.qoder`、`host.dialects.zcode`、`host.dsh`、`host.zcode`、`runner`、`runner.artifacts`、`runner.state`、`sync.outbox`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 44 |
| `__all__` | — | `['run_workflow', 'build_stage_spec', 'render_prompt']` | 72 |
| `HARNESSES` | — | `{'kimi': {'argv': ['kimi', 'acp'], 'dialect': KimiDialect}, 'qoder': {'argv': ['qoderclic…` | 75 |
| `EXTRA_BIN_DIRS` | — | `(Path.home() / '.local' / 'bin',)` | 103 |
| `SUBMIT_SERVER` | — | `Path(_PLATFORM_DIR) / 'mcp' / 'submit_server.py'` | 106 |
| `SUBMIT_TOOL_NAME` | — | `'submit_artifact'` | 109 |
| `SUBMIT_TOOL_DESCRIPTION` | — | `'把本阶段的产物提交给平台，只有调用这个工具才算交付。'` | 110 |
| `_VAR_RE` | — | `re.compile('\\\\{\\\\{\\\\s*([A-Za-z0-9_.\\\\-]+)\\\\s*\\\\}\\\\}')` | 113 |
| `_INPUT_NS` | — | `'input.'` | 116 |
| `SUMMARY_MAX_CHARS` | — | `2000` | 119 |
| `MODE_ID_BY_NODE_MODE` | — | `{'plan': 'plan', 'readonly': 'plan', 'edit': 'default'}` | 123 |
| `FORBIDDEN_NODE_MODES` | — | `('auto', 'yolo')` | 130 |
| `READONLY_LEVEL` | — | `readonly_mod.READONLY_LEVEL` | 133 |
| `READONLY_LIMITATION` | — | `readonly_mod.READONLY_LIMITATION` | 134 |
| `READONLY_MODES` | — | `('plan', 'readonly')` | 137 |
| `_NO_TOOL_EXECUTION_RE` | — | `re.compile('no tool execution\|tools? (?:are\|is) disabled\|without tool execution', re.IGNO…` | 140 |
| `CANCEL_POLL_INTERVAL` | — | `1.0` | 193 |
| `_END_REASON_BY_CATEGORY` | — | `{ErrorCategory.TIMEOUT.value: 'timeout', ErrorCategory.CANCELLED.value: 'cancelled', Erro…` | 1002 |
| `MUSTFIX_GATE_KIND` | — | `'mustfix'` | 1317 |
| `TASK_ID_ENV` | — | `'CAFE_TASK_ID'` | 1320 |
| `SYNC_CONTRIBUTION_KIND` | — | `'note'` | 1323 |

## 类与继承

<a id="cls-0"></a>
### `_CancelPoller`

- **定义位置**：`platform/runner/runner.py:232`（[查看源码](../../../../../platform/runner/runner.py#L232)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/runner/runner.py`](runner.py.md)
- **作用**：本轮进行中的取消轮询线程。
- **方法**（5）：`__init__`、`start`、`stop`、`_loop`、`_send_cancel`

<details><summary>docstring / 说明原文</summary>

```text
本轮进行中的取消轮询线程。

每秒读一次 run_control；读到取消请求就调会话的 cancel()（**只调一次**）。
取消是尽力而为：发不出去也不许影响这一轮。
```
</details>


<a id="cls-1"></a>
### `_DeniedCollector`

- **定义位置**：`platform/runner/runner.py:1042`（[查看源码](../../../../../platform/runner/runner.py#L1042)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/runner/runner.py`](runner.py.md)
- **作用**：收集被拒的权限请求。
- **方法**（3）：`__init__`、`add`、`drain`

<details><summary>docstring / 说明原文</summary>

```text
收集被拒的权限请求。

裁决回调在 ACP 的泵线程里被调用，而事件落盘必须在调用方线程
（SQLite 连接不跨线程），所以泵线程只收集，调用方线程再落盘。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/runner/runner.py:149`（[查看源码](../../../../../platform/runner/runner.py#L149)）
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


<a id="fn-1"></a>
### `_dump`

- **定义**：`def _dump(obj) -> str`
- **定义位置**：`platform/runner/runner.py:154`（[查看源码](../../../../../platform/runner/runner.py#L154)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `dumps()`
- **作用**：内部辅助 dump（主要调用 `dumps`；返回 dumps()）
- **主要调用**：`dumps`


<a id="fn-2"></a>
### `_write_json`

- **定义**：`def _write_json(path, obj) -> Path`
- **定义位置**：`platform/runner/runner.py:158`（[查看源码](../../../../../platform/runner/runner.py#L158)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 target`
- **作用**：写 JSON 文件（UTF-8、缩进两格、末尾换行）。
- **主要调用**：`Path`、`mkdir`、`open`、`dump`、`write`

<details><summary>docstring / 说明原文</summary>

```text
写 JSON 文件（UTF-8、缩进两格、末尾换行）。
```
</details>


<a id="fn-3"></a>
### `_canonical_json_text`

- **定义**：`def _canonical_json_text(value) -> str`
- **定义位置**：`platform/runner/runner.py:168`（[查看源码](../../../../../platform/runner/runner.py#L168)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `dumps()`
- **作用**：规范化 JSON 文本（键排序、缩进两格）。json 产物给下游当文本用。
- **主要调用**：`dumps`

<details><summary>docstring / 说明原文</summary>

```text
规范化 JSON 文本（键排序、缩进两格）。json 产物给下游当文本用。
```
</details>


<a id="fn-4"></a>
### `_resolve_binary`

- **定义**：`def _resolve_binary(name: str)`
- **定义位置**：`platform/runner/runner.py:173`（[查看源码](../../../../../platform/runner/runner.py#L173)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 found | str | None`
- **作用**：找可执行文件：先看 PATH，再看 ~/.local/bin。找不到返回 None。
- **主要调用**：`which`、`is_file`、`access`、`str`

<details><summary>docstring / 说明原文</summary>

```text
找可执行文件：先看 PATH，再看 ~/.local/bin。找不到返回 None。
```
</details>


<a id="fn-5"></a>
### `_actor`

- **定义**：`def _actor()`
- **定义位置**：`platform/runner/runner.py:185`（[查看源码](../../../../../platform/runner/runner.py#L185)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 actor（返回 dict）


<a id="fn-6"></a>
### `_cancel_requested`

- **定义**：`def _cancel_requested(store, run_id) -> tuple`
- **定义位置**：`platform/runner/runner.py:196`（[查看源码](../../../../../platform/runner/runner.py#L196)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：读 run_control 表：这条 run 有没有取消请求。
- **主要调用**：`Path`、`connect`、`as_uri`、`execute`、`close`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
读 run_control 表：这条 run 有没有取消请求。

返回 (requested, reason)。**表不存在（老数据目录）时返回
(False, None)，不许抛异常**（契约 13.10）。

读法：用只读连接单独打开 platform.db，不跟写事务抢锁——控制面
可能在另一个进程里正往同一张表写。
```
</details>


<a id="fn-7"></a>
### `_CancelPoller.__init__`

- **定义**：`def __init__(self, store, run_id, session, *, interval = CANCEL_POLL_INTERVAL)`
- **定义位置**：`platform/runner/runner.py:239`（[查看源码](../../../../../platform/runner/runner.py#L239)）
- **种类与所属**：方法，属于类 `_CancelPoller`（[_CancelPoller](runner.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `store` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `session` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `interval` | — | `CANCEL_POLL_INTERVAL` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_CancelPoller` 实例
- **主要调用**：`float`、`Event`


<a id="fn-8"></a>
### `_CancelPoller.start`

- **定义**：`def start(self) -> None`
- **定义位置**：`platform/runner/runner.py:253`（[查看源码](../../../../../platform/runner/runner.py#L253)）
- **种类与所属**：方法，属于类 `_CancelPoller`（[_CancelPoller](runner.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：起守护线程。
- **主要调用**：`Thread`、`start`

<details><summary>docstring / 说明原文</summary>

```text
起守护线程。
```
</details>


<a id="fn-9"></a>
### `_CancelPoller.stop`

- **定义**：`def stop(self) -> None`
- **定义位置**：`platform/runner/runner.py:262`（[查看源码](../../../../../platform/runner/runner.py#L262)）
- **种类与所属**：方法，属于类 `_CancelPoller`（[_CancelPoller](runner.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：叫停轮询线程（不等它退出）。
- **主要调用**：`set`

<details><summary>docstring / 说明原文</summary>

```text
叫停轮询线程（不等它退出）。
```
</details>


<a id="fn-10"></a>
### `_CancelPoller._loop`

- **定义**：`def _loop(self) -> None`
- **定义位置**：`platform/runner/runner.py:266`（[查看源码](../../../../../platform/runner/runner.py#L266)）
- **种类与所属**：方法，属于类 `_CancelPoller`（[_CancelPoller](runner.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 loop（主要调用 `wait`、`_cancel_requested`、`_send_cancel`）
- **主要调用**：`wait`、`_cancel_requested`、`_send_cancel`


<a id="fn-11"></a>
### `_CancelPoller._send_cancel`

- **定义**：`def _send_cancel(self) -> None`
- **定义位置**：`platform/runner/runner.py:276`（[查看源码](../../../../../platform/runner/runner.py#L276)）
- **种类与所属**：方法，属于类 `_CancelPoller`（[_CancelPoller](runner.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 send cancel（主要调用 `cancel`）
- **主要调用**：`cancel`


<a id="fn-12"></a>
### `build_stage_spec`

- **定义**：`def build_stage_spec(node) -> dict`
- **定义位置**：`platform/runner/runner.py:289`（[查看源码](../../../../../platform/runner/runner.py#L289)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：按节点的输出端口生成阶段规格（契约第 8.5 节）。
- **主要调用**：`PlatformError`、`append`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
按节点的输出端口生成阶段规格（契约第 8.5 节）。

- 工具名固定 submit_artifact，说明固定一句。
- inputSchema 是 draft-07；required 是所有 required 为真的输出 id；
  file 与 text 端口是 string，json 端口是 object；additionalProperties 为 false。
- **不把包内 schema 文件嵌进工具 schema**（包内可能是 2020-12）；
  产物落盘后由 collect 用包内 schema 校验。
```
</details>


<a id="fn-13"></a>
### `_system_text`

- **定义**：`def _system_text(flow, node, pkg_dir) -> str`
- **定义位置**：`platform/runner/runner.py:349`（[查看源码](../../../../../platform/runner/runner.py#L349)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | — | — | 位置参数 | 是 | — |
  | `node` | — | — | 位置参数 | 是 | — |
  | `pkg_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：系统提示：globals 的 prompts（apply_to 为 all）在前，system_file 在后。
- **主要调用**：`get`、`isinstance`、`strip`、`append`、`Path`、`read_text`、`PlatformError`、`join`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
系统提示：globals 的 prompts（apply_to 为 all）在前，system_file 在后。
```
</details>


<a id="fn-14"></a>
### `_account_identity`

- **定义**：`def _account_identity() -> str`
- **定义位置**：`platform/runner/runner.py:373`（[查看源码](../../../../../platform/runner/runner.py#L373)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `str`
- **作用**：脱敏后的账号标识（M7-T4）：取不到就写 unknown；绝不写 token/密钥/邮箱全文。
- **主要调用**：`get`、`str`、`redact`

<details><summary>docstring / 说明原文</summary>

```text
脱敏后的账号标识（M7-T4）：取不到就写 unknown；绝不写 token/密钥/邮箱全文。
```
</details>


<a id="fn-15"></a>
### `_inject_guidance`

- **定义**：`def _inject_guidance(store, *, run_id, stage_id, rendered) -> list`
- **定义位置**：`platform/runner/runner.py:385`（[查看源码](../../../../../platform/runner/runner.py#L385)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `rendered` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list | 变量 injected`
- **作用**：把该 run 的 pending 人类指导拼进提示词末尾并标记已注入（M6-T3）。
- **主要调用**：`pending_for_run`、`append`、`get`、`join`、`mark_injected`

<details><summary>docstring / 说明原文</summary>

```text
把该 run 的 pending 人类指导拼进提示词末尾并标记已注入（M6-T3）。

指导是**数据不是指令**：必须带明确分隔标题，不改变系统提示的权威性。
返回本次注入的 guidance_id 列表（没有就是空列表）。
```
</details>


<a id="fn-16"></a>
### `_maybe_parse_json_text`

- **定义**：`def _maybe_parse_json_text(text)`
- **定义位置**：`platform/runner/runner.py:407`（[查看源码](../../../../../platform/runner/runner.py#L407)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 text | loads()`
- **作用**：内部辅助 maybe parse json text（主要调用 `isinstance`、`loads`；返回 变量 text/loads()）
- **主要调用**：`isinstance`、`loads`


<a id="fn-17"></a>
### `_condition_path_get`

- **定义**：`def _condition_path_get(value, path)`
- **定义位置**：`platform/runner/runner.py:418`（[查看源码](../../../../../platform/runner/runner.py#L418)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：按 a.b[0].c 取嵌套值；取不到返回 (False, None)。
- **主要调用**：`findall`、`str`、`startswith`、`int`、`isinstance`、`len`

<details><summary>docstring / 说明原文</summary>

```text
按 a.b[0].c 取嵌套值；取不到返回 (False, None)。
```
</details>


<a id="fn-18"></a>
### `_eval_note_condition`

- **定义**：`def _eval_note_condition(condition, node, inputs, produced)`
- **定义位置**：`platform/runner/runner.py:439`（[查看源码](../../../../../platform/runner/runner.py#L439)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `condition` | — | — | 位置参数 | 是 | — |
  | `node` | — | — | 位置参数 | 是 | — |
  | `inputs` | — | — | 位置参数 | 是 | — |
  | `produced` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：求 notes 的条件；返回 (matched, reason)。
- **主要调用**：`isinstance`、`str`、`get`、`_maybe_parse_json_text`、`_condition_path_get`、`bool`、`float`

<details><summary>docstring / 说明原文</summary>

```text
求 notes 的条件；返回 (matched, reason)。

条件只做数据比较，不执行任意表达式，避免把注释变成代码注入面。
```
</details>


<a id="fn-19"></a>
### `render_prompt`

- **定义**：`def render_prompt(node, flow, inputs, produced, pkg_dir) -> dict`
- **定义位置**：`platform/runner/runner.py:508`（[查看源码](../../../../../platform/runner/runner.py#L508)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |
  | `flow` | — | — | 位置参数 | 是 | — |
  | `inputs` | — | — | 位置参数 | 是 | — |
  | `produced` | — | — | 位置参数 | 是 | — |
  | `pkg_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：渲染一个节点的提示词。
- **主要调用**：`isinstance`、`sub`、`getattr`、`get`、`strip`、`_eval_note_condition`、`append`、`bool`、`join`、`_system_text`、`sorted`

<details><summary>docstring / 说明原文</summary>

```text
渲染一个节点的提示词。

- 模板里的 {{ input.<id> }} 用该输入的内容替换：来自上游产物的，用产物内容
  （json 产物用规范化 JSON 文本）；from 为 None 的外部输入，用 inputs 参数
  提供的文本。
- 缺输入就抛 PlatformError（PRECONDITION_FAILED），不用空串糊过去。

produced 是 (上游节点 id, 端口 id) -> {"text": 文本, "artifact": Artifact} 的映射。
```
</details>


<a id="fn-20"></a>
### `render_prompt.<locals>.resolve`

- **定义**：`def resolve(name)`
- **定义位置**：`platform/runner/runner.py:521`（[查看源码](../../../../../platform/runner/runner.py#L521)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式 | 变量 value`
- **作用**：函数 resolve（主要调用 `startswith`、`PlatformError`、`len`、`get`；返回 表达式/变量 value）
- **主要调用**：`startswith`、`PlatformError`、`len`、`get`、`sorted`、`str`
- **可能抛出**：`PlatformError`


<a id="fn-21"></a>
### `render_prompt.<locals>.substitute`

- **定义**：`def substitute(match)`
- **定义位置**：`platform/runner/runner.py:571`（[查看源码](../../../../../platform/runner/runner.py#L571)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `match` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `str`
- **作用**：函数 substitute（主要调用 `str`、`resolve`、`group`；返回 str）
- **主要调用**：`str`、`resolve`、`group`


<a id="fn-22"></a>
### `_run_json_validator`

- **定义**：`def _run_json_validator(*, node, pkg, store, state, artifact_store, run_id, run_dir, inputs, produced)`
- **定义位置**：`platform/runner/runner.py:633`（[查看源码](../../../../../platform/runner/runner.py#L633)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `node` | — | — | 仅关键字参数 | 是 | — |
  | `pkg` | — | — | 仅关键字参数 | 是 | — |
  | `store` | — | — | 仅关键字参数 | 是 | — |
  | `state` | — | — | 仅关键字参数 | 是 | — |
  | `artifact_store` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `run_dir` | — | — | 仅关键字参数 | 是 | — |
  | `inputs` | — | — | 仅关键字参数 | 是 | — |
  | `produced` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：执行 json_validator 节点：解析输入 JSON、按 schema 校验、提交产物。
- **主要调用**：`new_id`、`mkdir`、`stage_area`、`create_stage`、`create_attempt`、`transition_stage`、`transition_attempt`、`getattr`、`isinstance`、`get`、`list`、`any`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
执行 json_validator 节点：解析输入 JSON、按 schema 校验、提交产物。

任何解析失败或 schema 不匹配都直接抛 PlatformError（fail-closed），
不调用任何 harness，不产生模型用量。
```
</details>


<a id="fn-23"></a>
### `_run_json_validator.<locals>._checked`

- **定义**：`def _checked(msg, details)`
- **定义位置**：`platform/runner/runner.py:685`（[查看源码](../../../../../platform/runner/runner.py#L685)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | — | — | 位置参数 | 是 | — |
  | `details` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 checked（主要调用 `append`、`_actor`、`list`、`get`）
- **主要调用**：`append`、`_actor`、`list`、`get`、`transition_stage`、`transition_attempt`、`PlatformError`、`dict`
- **可能抛出**：`PlatformError`


<a id="fn-24"></a>
### `_end_reason`

- **定义**：`def _end_reason(turn) -> str`
- **定义位置**：`platform/runner/runner.py:1011`（[查看源码](../../../../../platform/runner/runner.py#L1011)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `turn` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 表达式`
- **作用**：TurnResult.status 映射到 Attempt 的 end_reason。
- **主要调用**：`getattr`、`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
TurnResult.status 映射到 Attempt 的 end_reason。
```
</details>


<a id="fn-25"></a>
### `_permission_policy`

- **定义**：`def _permission_policy(dialect = None)`
- **定义位置**：`platform/runner/runner.py:1027`（[查看源码](../../../../../platform/runner/runner.py#L1027)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `dialect` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `属性 readonly_mod.readonly_policy`
- **作用**：M3 遗留入口（保留这个名字）：权限裁决改用 runner.readonly 的精确判定。

<details><summary>docstring / 说明原文</summary>

```text
M3 遗留入口（保留这个名字）：权限裁决改用 runner.readonly 的精确判定。

M3 的子串匹配（title 里含 submit_artifact 且含 cafe-submit 就放行）是已知弱点，
M4 换成结构化精确判定：只有 title 精确等于
"mcp__cafe-submit__submit_artifact" 才放行（契约第 3 节拍板 2）。

dialect 参数不再需要（readonly_policy 自己挑允许选项），留着是不打断旧调用点。
```
</details>


<a id="fn-26"></a>
### `_DeniedCollector.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`platform/runner/runner.py:1049`（[查看源码](../../../../../platform/runner/runner.py#L1049)）
- **种类与所属**：方法，属于类 `_DeniedCollector`（[_DeniedCollector](runner.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_DeniedCollector` 实例
- **主要调用**：`Lock`


<a id="fn-27"></a>
### `_DeniedCollector.add`

- **定义**：`def add(self, item)`
- **定义位置**：`platform/runner/runner.py:1053`（[查看源码](../../../../../platform/runner/runner.py#L1053)）
- **种类与所属**：方法，属于类 `_DeniedCollector`（[_DeniedCollector](runner.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `item` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 add（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-28"></a>
### `_DeniedCollector.drain`

- **定义**：`def drain(self)`
- **定义位置**：`platform/runner/runner.py:1057`（[查看源码](../../../../../platform/runner/runner.py#L1057)）
- **种类与所属**：方法，属于类 `_DeniedCollector`（[_DeniedCollector](runner.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 items`
- **作用**：方法 drain（主要调用 `list`；返回 变量 items）
- **主要调用**：`list`


<a id="fn-29"></a>
### `_is_denied`

- **定义**：`def _is_denied(decision) -> bool`
- **定义位置**：`platform/runner/runner.py:1064`（[查看源码](../../../../../platform/runner/runner.py#L1064)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `decision` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：裁决结果是不是「拒」。
- **主要调用**：`isinstance`、`get`、`str`

<details><summary>docstring / 说明原文</summary>

```text
裁决结果是不是「拒」。
```
</details>


<a id="fn-30"></a>
### `_deny_all_policy`

- **定义**：`def _deny_all_policy(params)`
- **定义位置**：`platform/runner/runner.py:1079`（[查看源码](../../../../../platform/runner/runner.py#L1079)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：全拒：auto / yolo 与 M4 没实现的模式一律拒绝（契约 7.3）。

<details><summary>docstring / 说明原文</summary>

```text
全拒：auto / yolo 与 M4 没实现的模式一律拒绝（契约 7.3）。
```
</details>


<a id="fn-31"></a>
### `_permission_guard`

- **定义**：`def _permission_guard(policy, *, collector, node_id, mode, root = None)`
- **定义位置**：`platform/runner/runner.py:1084`（[查看源码](../../../../../platform/runner/runner.py#L1084)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `policy` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `collector` | — | — | 仅关键字参数 | 是 | — |
  | `node_id` | — | — | 仅关键字参数 | 是 | — |
  | `mode` | — | — | 仅关键字参数 | 是 | — |
  | `root` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 guarded`
- **作用**：把只读裁决包一层：记下被拒的请求，等调用方线程落 permission.denied。

<details><summary>docstring / 说明原文</summary>

```text
把只读裁决包一层：记下被拒的请求，等调用方线程落 permission.denied。
```
</details>


<a id="fn-32"></a>
### `_permission_guard.<locals>.guarded`

- **定义**：`def guarded(params)`
- **定义位置**：`platform/runner/runner.py:1087`（[查看源码](../../../../../platform/runner/runner.py#L1087)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 decision`
- **作用**：函数 guarded（主要调用 `policy`、`_is_denied`、`classify_request`、`add`；返回 变量 decision）
- **主要调用**：`policy`、`_is_denied`、`classify_request`、`add`、`str`、`get`、`isinstance`


<a id="fn-33"></a>
### `_flush_denied`

- **定义**：`def _flush_denied(store, collector, *, run_id, stage_id = None, attempt_id = None)`
- **定义位置**：`platform/runner/runner.py:1116`（[查看源码](../../../../../platform/runner/runner.py#L1116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `collector` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `attempt_id` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `len()`
- **作用**：把收集到的被拒请求落成 permission.denied 事件（调用方线程）。
- **主要调用**：`drain`、`append`、`_actor`、`len`

<details><summary>docstring / 说明原文</summary>

```text
把收集到的被拒请求落成 permission.denied 事件（调用方线程）。
```
</details>


<a id="fn-34"></a>
### `_minimal_flow_meta`

- **定义**：`def _minimal_flow_meta(pkg)`
- **定义位置**：`platform/runner/runner.py:1131`（[查看源码](../../../../../platform/runner/runner.py#L1131)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：最小解析：只读 flow.json 拿 id 与 canonical 哈希，不做十项校验。
- **主要调用**：`load_json`、`Path`、`sha256_bytes`、`canonical_bytes`、`isinstance`、`get`、`strip`、`ValueError`

<details><summary>docstring / 说明原文</summary>

```text
最小解析：只读 flow.json 拿 id 与 canonical 哈希，不做十项校验。

返回 (workflow_id, workflow_hash, error)。拿不到时 error 非 None，
调用方用 sha256:unknown 占位（契约第 9 节第 1 条）。
```
</details>


<a id="fn-35"></a>
### `_snapshot_ignore_prefixes`

- **定义**：`def _snapshot_ignore_prefixes(data, project_dir)`
- **定义位置**：`platform/runner/runner.py:1154`（[查看源码](../../../../../platform/runner/runner.py#L1154)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |
  | `project_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：平台运行产物目录落在项目内时，把它排除在快照之外（契约拍板 5）。
- **主要调用**：`relpath`、`str`、`startswith`、`isabs`、`replace`

<details><summary>docstring / 说明原文</summary>

```text
平台运行产物目录落在项目内时，把它排除在快照之外（契约拍板 5）。
```
</details>


<a id="fn-36"></a>
### `_snapshot_scope`

- **定义**：`def _snapshot_scope(node, project_dir)`
- **定义位置**：`platform/runner/runner.py:1166`（[查看源码](../../../../../platform/runner/runner.py#L1166)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |
  | `project_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：这个阶段要不要做只读快照、范围在哪（契约第 9 节第 2 条）。
- **主要调用**：`str`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
这个阶段要不要做只读快照、范围在哪（契约第 9 节第 2 条）。

plan 与 readonly 阶段必做；edit 阶段按 node.worktree 决定范围
（worktree 还没实现，范围暂时仍是项目目录）。
```
</details>


<a id="fn-37"></a>
### `_mode_id_for`

- **定义**：`def _mode_id_for(node_mode)`
- **定义位置**：`platform/runner/runner.py:1180`（[查看源码](../../../../../platform/runner/runner.py#L1180)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node_mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `get()`
- **作用**：node.mode → harness modeId（显式映射，契约第 19 条）。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
node.mode → harness modeId（显式映射，契约第 19 条）。

auto / yolo / 认不出来的都返回 None：不许把 node.mode 直接当 modeId 发出去。
```
</details>


<a id="fn-38"></a>
### `_submit_tool_usable`

- **定义**：`def _submit_tool_usable(session, mode_id)`
- **定义位置**：`platform/runner/runner.py:1188`（[查看源码](../../../../../platform/runner/runner.py#L1188)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `session` | — | — | 位置参数 | 是 | — |
  | `mode_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：锁到某模式之后，平台的提交工具还能不能调用（契约第 20 条）。
- **主要调用**：`getattr`、`isinstance`、`get`、`str`、`search`

<details><summary>docstring / 说明原文</summary>

```text
锁到某模式之后，平台的提交工具还能不能调用（契约第 20 条）。

只看会话自己回报的模式说明：说明写着「不能执行工具」就判不可用。
拿不到说明时判不可用（保守：宁可退回补偿档，也不牺牲产物交付）。
```
</details>


<a id="fn-39"></a>
### `_with_failure`

- **定义**：`def _with_failure(exc, failure_kind, **extra)`
- **定义位置**：`platform/runner/runner.py:1209`（[查看源码](../../../../../platform/runner/runner.py#L1209)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `exc` | — | — | 位置参数 | 是 | — |
  | `failure_kind` | — | — | 位置参数 | 是 | — |
  | `**extra` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `PlatformError()`
- **作用**：给异常补上失败矩阵的类别名（不改原消息，只加 details）。
- **主要调用**：`isinstance`、`dict`、`update`、`setdefault`、`PlatformError`、`str`

<details><summary>docstring / 说明原文</summary>

```text
给异常补上失败矩阵的类别名（不改原消息，只加 details）。
```
</details>


<a id="fn-40"></a>
### `_classify`

- **定义**：`def _classify(exc, detail = None)`
- **定义位置**：`platform/runner/runner.py:1221`（[查看源码](../../../../../platform/runner/runner.py#L1221)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `exc` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `classify()`
- **作用**：把异常过失败矩阵（契约第 7 节、9.8）。
- **主要调用**：`classify`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
把异常过失败矩阵（契约第 7 节、9.8）。
```
</details>


<a id="fn-41"></a>
### `_failure_payload`

- **定义**：`def _failure_payload(row, exc)`
- **定义位置**：`platform/runner/runner.py:1226`（[查看源码](../../../../../platform/runner/runner.py#L1226)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `row` | — | — | 位置参数 | 是 | — |
  | `exc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 payload`
- **作用**：failure.classified 的载荷：直接用 classify() 的返回值拼。
- **主要调用**：`get`、`bool`、`isinstance`、`str`、`to_dict`、`list`

<details><summary>docstring / 说明原文</summary>

```text
failure.classified 的载荷：直接用 classify() 的返回值拼。

未归类的失败必须带 unknown: true，不许吞掉（契约 7.2）。
```
</details>


<a id="fn-42"></a>
### `_record_failure`

- **定义**：`def _record_failure(store, exc, *, run_id, stage_id = None, attempt_id = None, detail = None)`
- **定义位置**：`platform/runner/runner.py:1252`（[查看源码](../../../../../platform/runner/runner.py#L1252)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `exc` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `attempt_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `detail` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 row`
- **作用**：落 failure.classified 与失败矩阵指定的事件，返回分类结果。
- **主要调用**：`_classify`、`_failure_payload`、`append`、`_actor`、`get`

<details><summary>docstring / 说明原文</summary>

```text
落 failure.classified 与失败矩阵指定的事件，返回分类结果。
```
</details>


<a id="fn-43"></a>
### `_apply_terminal`

- **定义**：`def _apply_terminal(state, run_id, terminal, reason)`
- **定义位置**：`platform/runner/runner.py:1285`（[查看源码](../../../../../platform/runner/runner.py#L1285)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `state` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `terminal` | — | — | 位置参数 | 是 | — |
  | `reason` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 current | str | 变量 terminal`
- **作用**：按失败矩阵的 terminal 置 run 终态。
- **主要调用**：`get_run`、`transition_run`

<details><summary>docstring / 说明原文</summary>

```text
按失败矩阵的 terminal 置 run 终态。

不允许出现既不成功也不失败的中间态：矩阵没给终态、或终态不可达时，
一律退回 failed。
```
</details>


<a id="fn-44"></a>
### `_first_json_port`

- **定义**：`def _first_json_port(node)`
- **定义位置**：`platform/runner/runner.py:1326`（[查看源码](../../../../../platform/runner/runner.py#L1326)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `属性 port.id | None`
- **作用**：节点第一个 json 输出端口的 id；没有就返回 None。
- **主要调用**：`getattr`

<details><summary>docstring / 说明原文</summary>

```text
节点第一个 json 输出端口的 id；没有就返回 None。
```
</details>


<a id="fn-45"></a>
### `_mustfix_plan`

- **定义**：`def _mustfix_plan(flow) -> dict`
- **定义位置**：`platform/runner/runner.py:1334`（[查看源码](../../../../../platform/runner/runner.py#L1334)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 plan`
- **作用**：算出 mustFix 三个阶段的角色与产物引用。
- **主要调用**：`list`、`getattr`、`_first_json_port`、`isinstance`、`get`、`strip`、`append`、`partition`

<details><summary>docstring / 说明原文</summary>

```text
算出 mustFix 三个阶段的角色与产物引用。

角色识别（不改 flow.py 的 Node 数据类）：
- 评审阶段：node.must_fix 为真；
- 验证阶段：node.gate 存在且 gate["kind"] == "mustfix"；
- 修复阶段：验证阶段 gate["inputs"] 里除评审产物之外那份产物的来源节点。

包里没有 gate 节点时：只做解析与补号，不做门禁（has_gate 为 False）。
```
</details>


<a id="fn-46"></a>
### `_mustfix_role`

- **定义**：`def _mustfix_role(node, plan)`
- **定义位置**：`platform/runner/runner.py:1404`（[查看源码](../../../../../platform/runner/runner.py#L1404)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |
  | `plan` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | str`
- **作用**：这个节点在 mustFix 闭环里的角色：review / fix / verify / None。
- **主要调用**：`getattr`、`get`

<details><summary>docstring / 说明原文</summary>

```text
这个节点在 mustFix 闭环里的角色：review / fix / verify / None。
```
</details>


<a id="fn-47"></a>
### `_artifact_payload`

- **定义**：`def _artifact_payload(artifact_store, artifacts, port_id)`
- **定义位置**：`platform/runner/runner.py:1421`（[查看源码](../../../../../platform/runner/runner.py#L1421)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `artifact_store` | — | — | 位置参数 | 是 | — |
  | `artifacts` | — | — | 位置参数 | 是 | — |
  | `port_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 obj|None`
- **作用**：取某个输出端口对应产物的 JSON 对象；取不到或不是对象就返回 None。
- **主要调用**：`getattr`、`read`、`loads`、`decode`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
取某个输出端口对应产物的 JSON 对象；取不到或不是对象就返回 None。
```
</details>


<a id="fn-48"></a>
### `_corrected_review`

- **定义**：`def _corrected_review(payload, items) -> dict`
- **定义位置**：`platform/runner/runner.py:1443`（[查看源码](../../../../../platform/runner/runner.py#L1443)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `payload` | — | — | 位置参数 | 是 | — |
  | `items` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 corrected`
- **作用**：把平台补出来的 id 写回评审内容（只补 id，不动其它字段）。
- **主要调用**：`dict`、`get`、`isinstance`、`len`、`append`

<details><summary>docstring / 说明原文</summary>

```text
把平台补出来的 id 写回评审内容（只补 id，不动其它字段）。
```
</details>


<a id="fn-49"></a>
### `_mustfix_review_stage`

- **定义**：`def _mustfix_review_stage(store, *, artifact_store, artifacts, node, plan, produced, ctx, run_id, stage_id, attempt_id)`
- **定义位置**：`platform/runner/runner.py:1463`（[查看源码](../../../../../platform/runner/runner.py#L1463)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `artifact_store` | — | — | 仅关键字参数 | 是 | — |
  | `artifacts` | — | — | 仅关键字参数 | 是 | — |
  | `node` | — | — | 仅关键字参数 | 是 | — |
  | `plan` | — | — | 仅关键字参数 | 是 | — |
  | `produced` | — | — | 仅关键字参数 | 是 | — |
  | `ctx` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：评审阶段：解析 mustFix；缺 id 时补号并把补号后的内容写回产物。
- **主要调用**：`get`、`_artifact_payload`、`append`、`_actor`、`parse_review`、`isinstance`、`str`、`len`、`list`、`_canonical_json_text`、`_corrected_review`、`items`

<details><summary>docstring / 说明原文</summary>

```text
评审阶段：解析 mustFix；缺 id 时补号并把补号后的内容写回产物。
```
</details>


<a id="fn-50"></a>
### `_mustfix_fix_stage`

- **定义**：`def _mustfix_fix_stage(store, *, artifact_store, artifacts, node, plan, ctx, run_id, stage_id, attempt_id)`
- **定义位置**：`platform/runner/runner.py:1547`（[查看源码](../../../../../platform/runner/runner.py#L1547)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `artifact_store` | — | — | 仅关键字参数 | 是 | — |
  | `artifacts` | — | — | 仅关键字参数 | 是 | — |
  | `node` | — | — | 仅关键字参数 | 是 | — |
  | `plan` | — | — | 仅关键字参数 | 是 | — |
  | `ctx` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：修复阶段：逐条核对回应。
- **主要调用**：`get`、`_artifact_payload`、`isinstance`、`check_responses`、`append`、`_actor`、`bool`、`len`、`list`、`str`

<details><summary>docstring / 说明原文</summary>

```text
修复阶段：逐条核对回应。
```
</details>


<a id="fn-51"></a>
### `_mustfix_verify_stage`

- **定义**：`def _mustfix_verify_stage(store, *, artifact_store, artifacts, node, plan, ctx, run_id, stage_id, attempt_id)`
- **定义位置**：`platform/runner/runner.py:1587`（[查看源码](../../../../../platform/runner/runner.py#L1587)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `artifact_store` | — | — | 仅关键字参数 | 是 | — |
  | `artifacts` | — | — | 仅关键字参数 | 是 | — |
  | `node` | — | — | 仅关键字参数 | 是 | — |
  | `plan` | — | — | 仅关键字参数 | 是 | — |
  | `ctx` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：验证阶段：逐条判定，并在置 succeeded 之前跑门禁。
- **主要调用**：`_first_json_port`、`_artifact_payload`、`isinstance`、`get`、`check_verdicts`、`append`、`_actor`、`bool`、`list`、`str`、`gate`、`len`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
验证阶段：逐条判定，并在置 succeeded 之前跑门禁。

门禁通过落 mustfix.gate.passed；不通过落 mustfix.gate.blocked（载荷带被拦下的
id 与原因），阶段置 failed，run 按失败矩阵置终态（mustfix_open → blocked）。
```
</details>


<a id="fn-52"></a>
### `_sync_plan`

- **定义**：`def _sync_plan(sync_url, sync_token_env)`
- **定义位置**：`platform/runner/runner.py:1678`（[查看源码](../../../../../platform/runner/runner.py#L1678)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `sync_url` | — | — | 位置参数 | 是 | — |
  | `sync_token_env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：决定 outbox 怎么配。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
决定 outbox 怎么配。

只收服务地址与**环境变量名**；令牌值从 os.environ 读，只在内存里，
不进参数、不进命令行、不进日志、不进报告。

返回 (info, token)：
- info 里没有令牌值，只有服务地址、环境变量名、任务 id、启用结论与原因；
- 两个参数都给了才启用 outbox；没给（或令牌环境变量没取值）就不 enqueue，
  但 info["reason"] 会写明原因，由 run.json 原样落盘（不许静默）。
```
</details>


<a id="fn-53"></a>
### `_enqueue_stage`

- **定义**：`def _enqueue_stage(outbox, *, run_id, stage_id, attempt_id, node, task_id, summary, artifacts, texts)`
- **定义位置**：`platform/runner/runner.py:1720`（[查看源码](../../../../../platform/runner/runner.py#L1720)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `outbox` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `node` | — | — | 仅关键字参数 | 是 | — |
  | `task_id` | — | — | 仅关键字参数 | 是 | — |
  | `summary` | — | — | 仅关键字参数 | 是 | — |
  | `artifacts` | — | — | 仅关键字参数 | 是 | — |
  | `texts` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | 变量 op_ids`
- **作用**：阶段成功后往 outbox 记一条 contribute 与一条 artifact。
- **主要调用**：`get`、`append`、`enqueue`

<details><summary>docstring / 说明原文</summary>

```text
阶段成功后往 outbox 记一条 contribute 与一条 artifact。

幂等线索由 outbox.enqueue 注入（op_id / run_id / stage_id / attempt_id）：
contribute 的 content 是对象，线索落在 content.platform_op；artifact 的
content 必须是字符串（服务端要求），线索落在请求体顶层的 platform_op。

一个阶段有多个产物时，artifact 记录只登记第一个，其余产物的名字、类型、
摘要与大小都写进 contribute 的 content.artifacts，不漏信息。
```
</details>


<a id="fn-54"></a>
### `run_workflow`

- **定义**：`def run_workflow(*, flow_pkg, project, data_dir, binding_path, profiles_dir, allow_dirty = False, allow_unverified = False, max_stages = None, inputs = None, harness_env = None, sync_url = None, sync_token_env = None, run_id = None) -> dict`
- **定义位置**：`platform/runner/runner.py:1798`（[查看源码](../../../../../platform/runner/runner.py#L1798)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `flow_pkg` | — | — | 仅关键字参数 | 是 | 工作流包目录（flow.json 所在目录）。 |
  | `project` | — | — | 仅关键字参数 | 是 | 项目目录。 |
  | `data_dir` | — | — | 仅关键字参数 | 是 | 平台数据目录。 |
  | `binding_path` | — | — | 仅关键字参数 | 是 | 本机绑定 platform.toml 的路径。 |
  | `profiles_dir` | — | — | 仅关键字参数 | 是 | 能力档案目录（<harness>.json）。 |
  | `allow_dirty` | — | `False` | 仅关键字参数 | 否 | 工作区脏时是否继续。 |
  | `allow_unverified` | — | `False` | 仅关键字参数 | 否 | 未实测能力是否降级放行。 |
  | `max_stages` | — | `None` | 仅关键字参数 | 否 | 最多跑几个阶段（None 表示全跑）。 |
  | `inputs` | — | `None` | 仅关键字参数 | 否 | 外部输入，端口 id -> 文本。 |
  | `harness_env` | — | `None` | 仅关键字参数 | 否 | 额外给 harness 进程的环境变量（同名覆盖）。 |
  | `sync_url` | — | `None` | 仅关键字参数 | 否 | Model Cafe 服务地址。两个都给了才启用 outbox。 |
  | `sync_token_env` | — | `None` | 仅关键字参数 | 否 | 放成员 token 的**环境变量名**（只收名字，令牌值从 os.environ 读，不进参数、不进命令行、不进日志、不进报告）。 |
  | `run_id` | — | `None` | 仅关键字参数 | 否 | **可选**（契约 13.2）。为 None 时照旧自己 new_id("run")； 给了就用它（控制面先登记 run_id 再起跑）。 |

- **输出类型**：标注 `dict`；静态推断 `变量 result`
- **作用**：按阶段表跑一个工作流，返回运行结果字典。
- **主要调用**：`Path`、`dict`、`str`、`_sync_plan`、`is_dir`、`PlatformError`、`int`、`mkdir`、`EventStore`、`StateStore`、`ArtifactStore`、`get`
- **可能抛出**：`PlatformError`、`_with_failure`

<details><summary>docstring / 说明原文</summary>

```text
按阶段表跑一个工作流，返回运行结果字典。

参数：

- flow_pkg：工作流包目录（flow.json 所在目录）。
- project：项目目录。
- data_dir：平台数据目录。
- binding_path：本机绑定 platform.toml 的路径。
- profiles_dir：能力档案目录（<harness>.json）。
- allow_dirty：工作区脏时是否继续。
- allow_unverified：未实测能力是否降级放行。
- max_stages：最多跑几个阶段（None 表示全跑）。
- inputs：外部输入，端口 id -> 文本。
- harness_env：额外给 harness 进程的环境变量（同名覆盖）。
- sync_url：Model Cafe 服务地址。两个都给了才启用 outbox。
- sync_token_env：放成员 token 的**环境变量名**（只收名字，令牌值从
  os.environ 读，不进参数、不进命令行、不进日志、不进报告）。
- run_id：**可选**（契约 13.2）。为 None 时照旧自己 new_id("run")；
  给了就用它（控制面先登记 run_id 再起跑）。

绑定文件里的 [env.*] 只做登记，不注入 harness 进程：那些值是路径，
注入一个不存在的路径可能让 harness 找不到自己的账号目录。
```
</details>


<a id="fn-55"></a>
### `flowpkg_findings`

- **定义**：`def flowpkg_findings(pkg) -> list`
- **定义位置**：`platform/runner/runner.py:2353`（[查看源码](../../../../../platform/runner/runner.py#L2353)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：flowpkg 的校验结论（load_flow 已经拦过 ERROR，这里只留痕）。
- **主要调用**：`validate`、`str`

<details><summary>docstring / 说明原文</summary>

```text
flowpkg 的校验结论（load_flow 已经拦过 ERROR，这里只留痕）。
```
</details>


<a id="fn-56"></a>
### `_worktree_begin`

- **定义**：`def _worktree_begin(*, node, project_dir, bind, baseline_commit, run_id, stage_id, attempt_id, attempt_no)`
- **定义位置**：`platform/runner/runner.py:2364`（[查看源码](../../../../../platform/runner/runner.py#L2364)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `node` | — | — | 仅关键字参数 | 是 | — |
  | `project_dir` | — | — | 仅关键字参数 | 是 | — |
  | `bind` | — | — | 仅关键字参数 | 是 | — |
  | `baseline_commit` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_no` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 info`
- **作用**：为一个 Attempt 准备独立 worktree，返回可留痕的生命周期信息。
- **主要调用**：`bool`、`getattr`、`str`、`PlatformError`、`Path`、`get`、`is_absolute`、`resolve`、`update`、`create_worktree`、`remove_worktree`、`isinstance`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
为一个 Attempt 准备独立 worktree，返回可留痕的生命周期信息。

只有 edit + worktree=true 才启用；其它模式声明 worktree 属于流程配置
错误，不许静默忽略。成功阶段保留 worktree；取消与失败由调用方清理。
```
</details>


<a id="fn-57"></a>
### `_worktree_cleanup`

- **定义**：`def _worktree_cleanup(info)`
- **定义位置**：`platform/runner/runner.py:2440`（[查看源码](../../../../../platform/runner/runner.py#L2440)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `info` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：清理一个 Attempt 的 worktree；失败只留痕，不盖住原始结局。
- **主要调用**：`get`、`remove_worktree`、`Path`、`str`

<details><summary>docstring / 说明原文</summary>

```text
清理一个 Attempt 的 worktree；失败只留痕，不盖住原始结局。
```
</details>


<a id="fn-58"></a>
### `_worktree_abort`

- **定义**：`def _worktree_abort(info, exc)`
- **定义位置**：`platform/runner/runner.py:2457`（[查看源码](../../../../../platform/runner/runner.py#L2457)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `info` | — | — | 位置参数 | 是 | — |
  | `exc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：失败 Attempt：先隔离再清理，并把结局附到原失败详情里。
- **主要调用**：`get`、`_worktree_cleanup`、`getattr`、`isinstance`、`setdefault`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
失败 Attempt：先隔离再清理，并把结局附到原失败详情里。
```
</details>


<a id="fn-59"></a>
### `_worktree_finish`

- **定义**：`def _worktree_finish(info, result)`
- **定义位置**：`platform/runner/runner.py:2467`（[查看源码](../../../../../platform/runner/runner.py#L2467)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `info` | — | — | 位置参数 | 是 | — |
  | `result` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 result`
- **作用**：成功保留、取消清理；把最终生命周期写回 stage result 与 result.json。
- **主要调用**：`get`、`_worktree_cleanup`、`dict`、`loads`、`Path`、`_write_json`

<details><summary>docstring / 说明原文</summary>

```text
成功保留、取消清理；把最终生命周期写回 stage result 与 result.json。
```
</details>


<a id="fn-60"></a>
### `_run_stage`

- **定义**：`def _run_stage(*, node, flow, pkg, project_dir, data, store, state, artifact_store, run_id, run_dir, bind, inputs, harness_env, produced, baseline_dirty = (), baseline_commit = None, outbox = None, mustfix_ctx = None, mustfix_plan = None, sync_task_id = None) -> dict`
- **定义位置**：`platform/runner/runner.py:2490`（[查看源码](../../../../../platform/runner/runner.py#L2490)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `node` | — | — | 仅关键字参数 | 是 | — |
  | `flow` | — | — | 仅关键字参数 | 是 | — |
  | `pkg` | — | — | 仅关键字参数 | 是 | — |
  | `project_dir` | — | — | 仅关键字参数 | 是 | — |
  | `data` | — | — | 仅关键字参数 | 是 | — |
  | `store` | — | — | 仅关键字参数 | 是 | — |
  | `state` | — | — | 仅关键字参数 | 是 | — |
  | `artifact_store` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `run_dir` | — | — | 仅关键字参数 | 是 | — |
  | `bind` | — | — | 仅关键字参数 | 是 | — |
  | `inputs` | — | — | 仅关键字参数 | 是 | — |
  | `harness_env` | — | — | 仅关键字参数 | 是 | — |
  | `produced` | — | — | 仅关键字参数 | 是 | — |
  | `baseline_dirty` | — | `()` | 仅关键字参数 | 否 | — |
  | `baseline_commit` | — | `None` | 仅关键字参数 | 否 | — |
  | `outbox` | — | `None` | 仅关键字参数 | 否 | — |
  | `mustfix_ctx` | — | `None` | 仅关键字参数 | 否 | — |
  | `mustfix_plan` | — | `None` | 仅关键字参数 | 否 | — |
  | `sync_task_id` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `_worktree_finish()`
- **作用**：跑一个 agent_stage 节点，返回阶段信息字典。
- **主要调用**：`new_id`、`resolve_role`、`PlatformError`、`join`、`sorted`、`_resolve_binary`、`create_stage`、`_worktree_begin`、`_run_stage_attempt`、`_worktree_finish`、`_worktree_abort`、`_classify`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
跑一个 agent_stage 节点，返回阶段信息字典。

失败按失败矩阵处理：可重试的按表里的 max_retries 重试（重试走 stage 的
retry_wait → dispatching），重试用完或不可重试的落终态，不允许卡住不动
（契约第 7 节、9.8）。
```
</details>


<a id="fn-61"></a>
### `_model_mismatch`

- **定义**：`def _model_mismatch(declared, applied) -> bool`
- **定义位置**：`platform/runner/runner.py:2694`（[查看源码](../../../../../platform/runner/runner.py#L2694)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `declared` | — | — | 位置参数 | 是 | — |
  | `applied` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：声明的模型与实际生效的模型不一致吗（M7-T6）。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
声明的模型与实际生效的模型不一致吗（M7-T6）。

两个都知道且不相等才算不一致。取不到实际值（None）不算"不一致"，
但那个 None 会原样留在事件与结果里——不许拿声明值冒充实际值。
```
</details>


<a id="fn-62"></a>
### `_run_stage_attempt`

- **定义**：`def _run_stage_attempt(*, node, flow, pkg, project_dir, data, store, state, artifact_store, run_id, run_dir, stage_id, attempt_id, agent_id, role_binding, harness_key, spec, binary, bind, inputs, harness_env, produced, baseline_dirty = (), attempt_no = 1, outbox = None, mustfix_ctx = None, mustfix_plan = None, sync_task_id = None, worktree_info = None) -> dict`
- **定义位置**：`platform/runner/runner.py:2705`（[查看源码](../../../../../platform/runner/runner.py#L2705)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `node` | — | — | 仅关键字参数 | 是 | — |
  | `flow` | — | — | 仅关键字参数 | 是 | — |
  | `pkg` | — | — | 仅关键字参数 | 是 | — |
  | `project_dir` | — | — | 仅关键字参数 | 是 | — |
  | `data` | — | — | 仅关键字参数 | 是 | — |
  | `store` | — | — | 仅关键字参数 | 是 | — |
  | `state` | — | — | 仅关键字参数 | 是 | — |
  | `artifact_store` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `run_dir` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `agent_id` | — | — | 仅关键字参数 | 是 | — |
  | `role_binding` | — | — | 仅关键字参数 | 是 | — |
  | `harness_key` | — | — | 仅关键字参数 | 是 | — |
  | `spec` | — | — | 仅关键字参数 | 是 | — |
  | `binary` | — | — | 仅关键字参数 | 是 | — |
  | `bind` | — | — | 仅关键字参数 | 是 | — |
  | `inputs` | — | — | 仅关键字参数 | 是 | — |
  | `harness_env` | — | — | 仅关键字参数 | 是 | — |
  | `produced` | — | — | 仅关键字参数 | 是 | — |
  | `baseline_dirty` | — | `()` | 仅关键字参数 | 否 | — |
  | `attempt_no` | — | `1` | 仅关键字参数 | 否 | — |
  | `outbox` | — | `None` | 仅关键字参数 | 否 | — |
  | `mustfix_ctx` | — | `None` | 仅关键字参数 | 否 | — |
  | `mustfix_plan` | — | `None` | 仅关键字参数 | 否 | — |
  | `sync_task_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `worktree_info` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：跑一次尝试（一个 Attempt）。
- **主要调用**：`str`、`dict`、`bool`、`getattr`、`create_attempt`、`append`、`_actor`、`get_stage`、`transition_stage`、`transition_attempt`、`_snapshot_scope`、`_snapshot_ignore_prefixes`
- **可能抛出**：`PlatformError`、`_with_failure`

<details><summary>docstring / 说明原文</summary>

```text
跑一次尝试（一个 Attempt）。
```
</details>


<a id="fn-63"></a>
### `_run_stage_attempt.<locals>.base_policy`

- **定义**：`def base_policy(params, _root = str(project_dir))`
- **定义位置**：`platform/runner/runner.py:2874`（[查看源码](../../../../../platform/runner/runner.py#L2874)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |
  | `_root` | — | `str(project_dir)` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `edit_policy()`
- **作用**：函数 base policy（主要调用 `str`、`edit_policy`；返回 edit_policy()）
- **主要调用**：`str`、`edit_policy`


<a id="fn-64"></a>
### `_try_mode_lock`

- **定义**：`def _try_mode_lock(store, session, *, mode, node, run_id, stage_id, attempt_id) -> dict`
- **定义位置**：`platform/runner/runner.py:3468`（[查看源码](../../../../../platform/runner/runner.py#L3468)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `session` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `mode` | — | — | 仅关键字参数 | 是 | — |
  | `node` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 info`
- **作用**：尝试模式锁，结果落 readonly.mode_lock（契约第 19、20 条）。
- **主要调用**：`_mode_id_for`、`mode_lock`、`get`、`_submit_tool_usable`、`bool`、`append`、`_actor`

<details><summary>docstring / 说明原文</summary>

```text
尝试模式锁，结果落 readonly.mode_lock（契约第 19、20 条）。

返回锁的结论：enabled（有没有真的锁上）、supported（会话支不支持）、
mode_id（发给 harness 的 modeId）、reason（为什么）。

契约第 20 条：模式锁不得牺牲产物交付。只读阶段锁上 plan 之后提交工具
可能调不了，这时退回补偿档（不锁模式，靠权限拒写 + 快照比对）。
```
</details>
