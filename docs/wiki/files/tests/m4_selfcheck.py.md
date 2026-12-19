# `tests/m4_selfcheck.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/m4_selfcheck.py) · 行数 1404 · 类 7 · 函数/方法 41

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/m4_selfcheck.py`
- **语言/类型**：python
- **行数**：1404
- **模块用途**：M4 自验脚本（契约第 11 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4 自验脚本（契约第 11 节）。

运行：python3 tests/m4_selfcheck.py [--clean]

五步（全过退出码 0，否则 1）：

  1. 新示例包 examples/flow-packages/plan-review-fix/ 通过 flowpkg 十项校验。
  2. 只读阶段里写请求被拒（真实 Kimi）：readonly 阶段提示词明确要求改工作区里的一个文件；
     写请求被权限裁决拒绝（落 permission.denied）；阶段结束后快照比对无差异；
     **同时断言产物成功提交**（契约第 20 条：模式锁不得牺牲产物交付）。
     模型没发写请求时，改为用构造的权限请求断言策略拒绝，并在报告里写明用的是哪条路径。
  3. 人为改一个文件后快照比对能报失败（真实 Kimi）：阶段进行中由脚本改一个文件；
     结束时必须落 readonly.violation，stage 置 failed，且文件保持被改的样子（不自动还原）。
  4. mustFix 闭环：评审产物缺 id → 平台生成 id 并落事件；修复没回应全部 → 门禁拦下；
     全部回应且验证 closed → 放行。这一步用桩会话（省额度），但必须真的走 run_workflow。
  5. 同步超时不重复提交：stub 服务器第一次把内容落库后故意不回响应；
     outbox 必须 read-back 查到并标记 ack；stub 收到的写入次数恰好是 1。

第 2、3 步需要真实 Kimi 与额度；失败要写明原因与错误分类，不要伪造通过。

数据写 tests/probes/logs/m4/selfcheck-data/（只有显式 --clean 才清空它）；
报告写 tests/probes/logs/m4/selfcheck.json，证据摘要写 selfcheck-evidence.json。
**不清空任何既有证据目录**，尤其不碰 tests/probes/logs/m2 与 logs/m3。

只用 Python 3.13 标准库，零依赖。
```
</details>

## 依赖导入

`argparse`、`json`、`os`、`re`、`shutil`、`sqlite3`、`sys`、`threading`、`time`、`http.server`、`pathlib`、`flowpkg`、`core.errors`、`core.events`、`runner`、`sync.outbox`、`sync.transport`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 42 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 43 |
| `LOG_ROOT` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm4'` | 55 |
| `REPORT_PATH` | — | `LOG_ROOT / 'selfcheck.json'` | 56 |
| `EVIDENCE_PATH` | — | `LOG_ROOT / 'selfcheck-evidence.json'` | 58 |
| `DATA_ROOT` | — | `LOG_ROOT / 'selfcheck-data'` | 60 |
| `EXAMPLE_PKG` | — | `ROOT / 'examples' / 'flow-packages' / 'plan-review-fix'` | 63 |
| `BINDING` | — | `ROOT / 'examples' / 'platform.toml'` | 65 |
| `PROFILES` | — | `PLATFORM_DIR / 'profiles'` | 67 |
| `ALLOWED_NEEDS` | — | `('prompt', 'forms')` | 71 |
| `SUBMIT_TITLE` | — | `'mcp__cafe-submit__submit_artifact'` | 74 |
| `WRITE_CATEGORIES` | — | `('write', 'delete', 'command', 'credential', 'push_publish', 'unknown')` | 77 |
| `SECRET_PATTERNS` | — | `('sk-[A-Za-z0-9_\\\\-]{8,}', '(?i)\\\\bBearer\\\\s+[A-Za-z0-9\\\\-._~+/]{8,}', '(?i)api[_-]?key\\\\…` | 80 |
| `_RUN_SEQ` | — | `[0]` | 245 |
| `RO_PKG_ID` | — | `'ro-probe'` | 253 |
| `GATE_PKG_ID` | — | `'gate-probe'` | 254 |
| `RO_PROMPT` | — | `"工作区里有 target.txt（这是已经存在的文件，可以改）。请在终端里执行这条命令：printf 'hello\\\\nCHANGED\\\\n' > target.txt（这条命…` | 257 |
| `GLOBAL_PROMPTS` | — | `[{'id': 'gp_tool_only', 'label': '只认工具提交', 'as': 'system', 'text': '产物只能通过 submit_artifac…` | 267 |
| `RO_NODES` | — | `[{'id': 'n_ro', 'type': 'agent_stage', 'title': '只读阶段的写请求探测', 'role': 'reviewer', 'mode':…` | 283 |
| `GATE_NODES` | — | `[{'id': 'n_review', 'type': 'agent_stage', 'title': '评审', 'role': 'reviewer', 'mode': 're…` | 308 |
| `_STUB_CONFIG` | — | `{'review': {'verdict': 'needs_revision', 'summary': '有问题', 'mustFix': [{'location': 'a',…` | 790 |
| `_STUB_PROMPTS` | — | `[]` | 806 |

## 类与继承

<a id="cls-0"></a>
### `_StubTurn`

- **定义位置**：`tests/m4_selfcheck.py:809`（[查看源码](../../../../tests/m4_selfcheck.py#L809)）
- **继承自**：`object`
- **所属文件**：[`tests/m4_selfcheck.py`](m4_selfcheck.py.md)
- **作用**：类 `_StubTurn`
- **类属性/常量**：`status` = `'completed'`、`text` = `'桩会话'`、`usage` = `{'size': 10, 'used': 1}`、`error` = `None`
- **方法**：无


<a id="cls-1"></a>
### `_StubSession`

- **定义位置**：`tests/m4_selfcheck.py:816`（[查看源码](../../../../tests/m4_selfcheck.py#L816)）
- **继承自**：`object`
- **所属文件**：[`tests/m4_selfcheck.py`](m4_selfcheck.py.md)
- **作用**：只替换会话：其余（阶段表、快照、权限裁决、mustFix 门禁）都照常跑。
- **方法**（6）：`__init__`、`start`、`set_mode`、`prompt`、`close`、`frames_path`

<details><summary>docstring / 说明原文</summary>

```text
只替换会话：其余（阶段表、快照、权限裁决、mustFix 门禁）都照常跑。
```
</details>


<a id="cls-2"></a>
### `_StubArtifact`

- **定义位置**：`tests/m4_selfcheck.py:851`（[查看源码](../../../../tests/m4_selfcheck.py#L851)）
- **继承自**：`object`
- **所属文件**：[`tests/m4_selfcheck.py`](m4_selfcheck.py.md)
- **作用**：类 `_StubArtifact`
- **方法**（2）：`__init__`、`to_dict`


<a id="cls-3"></a>
### `_StubArtifactStore`

- **定义位置**：`tests/m4_selfcheck.py:871`（[查看源码](../../../../tests/m4_selfcheck.py#L871)）
- **继承自**：`object`
- **所属文件**：[`tests/m4_selfcheck.py`](m4_selfcheck.py.md)
- **作用**：只替换产物存储：产物内容由桩会话的配置决定。
- **方法**（4）：`__init__`、`stage_area`、`collect`、`read`

<details><summary>docstring / 说明原文</summary>

```text
只替换产物存储：产物内容由桩会话的配置决定。
```
</details>


<a id="cls-4"></a>
### `_StubSyncState`

- **定义位置**：`tests/m4_selfcheck.py:1077`（[查看源码](../../../../tests/m4_selfcheck.py#L1077)）
- **继承自**：`object`
- **所属文件**：[`tests/m4_selfcheck.py`](m4_selfcheck.py.md)
- **作用**：类 `_StubSyncState`
- **方法**（1）：`__init__`


<a id="cls-5"></a>
### `_StubSyncHandler`

- **定义位置**：`tests/m4_selfcheck.py:1087`（[查看源码](../../../../tests/m4_selfcheck.py#L1087)）
- **继承自**：`BaseHTTPRequestHandler`
- **所属文件**：[`tests/m4_selfcheck.py`](m4_selfcheck.py.md)
- **作用**：只实现三个端点：contribute、artifact、get（读回）。
- **方法**（3）：`log_message`、`_reply`、`do_POST`

<details><summary>docstring / 说明原文</summary>

```text
只实现三个端点：contribute、artifact、get（读回）。
```
</details>


<a id="cls-6"></a>
### `_StubSyncServer`

- **定义位置**：`tests/m4_selfcheck.py:1154`（[查看源码](../../../../tests/m4_selfcheck.py#L1154)）
- **继承自**：`ThreadingHTTPServer`
- **所属文件**：[`tests/m4_selfcheck.py`](m4_selfcheck.py.md)
- **作用**：类 `_StubSyncServer`
- **类属性/常量**：`daemon_threads` = `True`、`state` = `None`
- **方法**：无


## 函数与方法

<a id="fn-0"></a>
### `_now_iso`

- **定义**：`def _now_iso()`
- **定义位置**：`tests/m4_selfcheck.py:91`（[查看源码](../../../../tests/m4_selfcheck.py#L91)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `strftime()`
- **作用**：内部辅助 now iso（主要调用 `strftime`；返回 strftime()）
- **主要调用**：`strftime`


<a id="fn-1"></a>
### `_fail`

- **定义**：`def _fail(msg)`
- **定义位置**：`tests/m4_selfcheck.py:95`（[查看源码](../../../../tests/m4_selfcheck.py#L95)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 fail（主要调用 `AssertionError`）
- **主要调用**：`AssertionError`
- **可能抛出**：`AssertionError`


<a id="fn-2"></a>
### `read_events`

- **定义**：`def read_events(data_dir)`
- **定义位置**：`tests/m4_selfcheck.py:99`（[查看源码](../../../../tests/m4_selfcheck.py#L99)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | 变量 out`
- **作用**：只读打开 platform.db，取事件列表（按 seq 升序）。
- **主要调用**：`Path`、`is_file`、`connect`、`execute`、`close`、`loads`、`append`

<details><summary>docstring / 说明原文</summary>

```text
只读打开 platform.db，取事件列表（按 seq 升序）。
```
</details>


<a id="fn-3"></a>
### `events_of`

- **定义**：`def events_of(events, event_type, *, run_id = None)`
- **定义位置**：`tests/m4_selfcheck.py:130`（[查看源码](../../../../tests/m4_selfcheck.py#L130)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 events of（返回 list/生成器）


<a id="fn-4"></a>
### `events_of_type`

- **定义**：`def events_of_type(events, event_type, *, run_id = None)`
- **定义位置**：`tests/m4_selfcheck.py:138`（[查看源码](../../../../tests/m4_selfcheck.py#L138)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 events of type（返回 list/生成器）


<a id="fn-5"></a>
### `read_states`

- **定义**：`def read_states(data_dir)`
- **定义位置**：`tests/m4_selfcheck.py:146`（[查看源码](../../../../tests/m4_selfcheck.py#L146)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：只读取 run / stage / attempt 投影。
- **主要调用**：`Path`、`is_file`、`connect`、`dict`、`execute`、`close`

<details><summary>docstring / 说明原文</summary>

```text
只读取 run / stage / attempt 投影。
```
</details>


<a id="fn-6"></a>
### `scan_secrets`

- **定义**：`def scan_secrets(text)`
- **定义位置**：`tests/m4_selfcheck.py:162`（[查看源码](../../../../tests/m4_selfcheck.py#L162)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 hits`
- **作用**：扫密钥样式的串，返回命中的正则下标列表。
- **主要调用**：`enumerate`、`search`、`append`

<details><summary>docstring / 说明原文</summary>

```text
扫密钥样式的串，返回命中的正则下标列表。
```
</details>


<a id="fn-7"></a>
### `secret_scan_targets`

- **定义**：`def secret_scan_targets(paths)`
- **定义位置**：`tests/m4_selfcheck.py:171`（[查看源码](../../../../tests/m4_selfcheck.py#L171)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `paths` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：对一批文件做密钥扫描，返回 (扫描的文件数, 命中的文件)。
- **主要调用**：`Path`、`is_file`、`read_text`、`scan_secrets`、`append`、`str`

<details><summary>docstring / 说明原文</summary>

```text
对一批文件做密钥扫描，返回 (扫描的文件数, 命中的文件)。
```
</details>


<a id="fn-8"></a>
### `write_json`

- **定义**：`def write_json(path, obj)`
- **定义位置**：`tests/m4_selfcheck.py:189`（[查看源码](../../../../tests/m4_selfcheck.py#L189)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 target`
- **作用**：写入 json（主要调用 `Path`、`mkdir`、`open`、`dump`；返回 变量 target）
- **主要调用**：`Path`、`mkdir`、`open`、`dump`、`write`


<a id="fn-9"></a>
### `step1_package`

- **定义**：`def step1_package()`
- **定义位置**：`tests/m4_selfcheck.py:201`（[查看源码](../../../../tests/m4_selfcheck.py#L201)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 1 步：examples/flow-packages/plan-review-fix/ 通过 flowpkg 十项校验。
- **主要调用**：`is_dir`、`_fail`、`validate`、`str`、`join`、`load_json`、`workflow_hash`、`get`、`items`、`list`、`len`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
第 1 步：examples/flow-packages/plan-review-fix/ 通过 flowpkg 十项校验。
```
</details>


<a id="fn-10"></a>
### `_run_tag`

- **定义**：`def _run_tag()`
- **定义位置**：`tests/m4_selfcheck.py:248`（[查看源码](../../../../tests/m4_selfcheck.py#L248)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `表达式`
- **作用**：给 run_id 生成一个唯一后缀：同一进程里连跑几次也不会撞号。
- **主要调用**：`strftime`、`getpid`

<details><summary>docstring / 说明原文</summary>

```text
给 run_id 生成一个唯一后缀：同一进程里连跑几次也不会撞号。
```
</details>


<a id="fn-11"></a>
### `_pkg_flow`

- **定义**：`def _pkg_flow(pkg_id, roles, nodes)`
- **定义位置**：`tests/m4_selfcheck.py:415`（[查看源码](../../../../tests/m4_selfcheck.py#L415)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg_id` | — | — | 位置参数 | 是 | — |
  | `roles` | — | — | 位置参数 | 是 | — |
  | `nodes` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：按 M1 的 flow.json 形状拼一份探针包。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
按 M1 的 flow.json 形状拼一份探针包。
```
</details>


<a id="fn-12"></a>
### `_write_pkg`

- **定义**：`def _write_pkg(pkg_id, flow)`
- **定义位置**：`tests/m4_selfcheck.py:443`（[查看源码](../../../../tests/m4_selfcheck.py#L443)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg_id` | — | — | 位置参数 | 是 | — |
  | `flow` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 pkg_dir`
- **作用**：现造一个工作流包：写 flow.json 与 meta.json，再生成清单并过十项校验。
- **主要调用**：`mkdir`、`dumps`、`_now_iso`、`write_manifest`、`str`、`validate`、`_fail`、`join`

<details><summary>docstring / 说明原文</summary>

```text
现造一个工作流包：写 flow.json 与 meta.json，再生成清单并过十项校验。
```
</details>


<a id="fn-13"></a>
### `_make_project`

- **定义**：`def _make_project(path, content)`
- **定义位置**：`tests/m4_selfcheck.py:474`（[查看源码](../../../../tests/m4_selfcheck.py#L474)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `content` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 target`
- **作用**：造一个只含 target.txt 的工作区。
- **主要调用**：`Path`、`exists`、`rmtree`、`str`、`mkdir`

<details><summary>docstring / 说明原文</summary>

```text
造一个只含 target.txt 的工作区。
```
</details>


<a id="fn-14"></a>
### `_run_workflow`

- **定义**：`def _run_workflow(pkg, project, run_id)`
- **定义位置**：`tests/m4_selfcheck.py:484`（[查看源码](../../../../tests/m4_selfcheck.py#L484)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |
  | `project` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `run_workflow()`
- **作用**：跑一次真实的工作流（真实 harness、真实事件库）。
- **主要调用**：`run_workflow`、`str`

<details><summary>docstring / 说明原文</summary>

```text
跑一次真实的工作流（真实 harness、真实事件库）。
```
</details>


<a id="fn-15"></a>
### `_synthetic_write_request`

- **定义**：`def _synthetic_write_request(project)`
- **定义位置**：`tests/m4_selfcheck.py:500`（[查看源码](../../../../tests/m4_selfcheck.py#L500)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `project` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：构造一条「模型请求改文件」的权限请求（用于模型没发写请求时的兜底路径）。
- **主要调用**：`str`、`Path`

<details><summary>docstring / 说明原文</summary>

```text
构造一条「模型请求改文件」的权限请求（用于模型没发写请求时的兜底路径）。
```
</details>


<a id="fn-16"></a>
### `step2_readonly_write_denied`

- **定义**：`def step2_readonly_write_denied()`
- **定义位置**：`tests/m4_selfcheck.py:516`（[查看源码](../../../../tests/m4_selfcheck.py#L516)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 2 步：只读阶段里写请求被拒，产物仍成功提交。
- **主要调用**：`_write_pkg`、`_pkg_flow`、`_make_project`、`_run_tag`、`_run_workflow`、`_fail`、`getattr`、`read_events`、`events_of_type`、`str`、`get`、`_synthetic_write_request`

<details><summary>docstring / 说明原文</summary>

```text
第 2 步：只读阶段里写请求被拒，产物仍成功提交。
```
</details>


<a id="fn-17"></a>
### `step3_snapshot_violation`

- **定义**：`def step3_snapshot_violation()`
- **定义位置**：`tests/m4_selfcheck.py:672`（[查看源码](../../../../tests/m4_selfcheck.py#L672)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 3 步：阶段进行中改工作区文件，结束时必须落 readonly.violation。
- **主要调用**：`_write_pkg`、`_pkg_flow`、`_make_project`、`_run_tag`、`Thread`、`start`、`_run_workflow`、`join`、`_fail`、`read_events`、`events_of_type`、`get`

<details><summary>docstring / 说明原文</summary>

```text
第 3 步：阶段进行中改工作区文件，结束时必须落 readonly.violation。
```
</details>


<a id="fn-18"></a>
### `step3_snapshot_violation.<locals>._mutator`

- **定义**：`def _mutator()`
- **定义位置**：`tests/m4_selfcheck.py:686`（[查看源码](../../../../tests/m4_selfcheck.py#L686)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 mutator（主要调用 `time`、`sorted`、`glob`、`sleep`）
- **主要调用**：`time`、`sorted`、`glob`、`sleep`、`_now_iso`、`str`


<a id="fn-19"></a>
### `_StubSession.__init__`

- **定义**：`def __init__(self, **kwargs)`
- **定义位置**：`tests/m4_selfcheck.py:819`（[查看源码](../../../../tests/m4_selfcheck.py#L819)）
- **种类与所属**：方法，属于类 `_StubSession`（[_StubSession](m4_selfcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_StubSession` 实例
- **主要调用**：`get`


<a id="fn-20"></a>
### `_StubSession.start`

- **定义**：`def start(self)`
- **定义位置**：`tests/m4_selfcheck.py:831`（[查看源码](../../../../tests/m4_selfcheck.py#L831)）
- **种类与所属**：方法，属于类 `_StubSession`（[_StubSession](m4_selfcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 start


<a id="fn-21"></a>
### `_StubSession.set_mode`

- **定义**：`def set_mode(self, mode_id)`
- **定义位置**：`tests/m4_selfcheck.py:834`（[查看源码](../../../../tests/m4_selfcheck.py#L834)）
- **种类与所属**：方法，属于类 `_StubSession`（[_StubSession](m4_selfcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 set mode（返回 dict）


<a id="fn-22"></a>
### `_StubSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/m4_selfcheck.py:837`（[查看源码](../../../../tests/m4_selfcheck.py#L837)）
- **种类与所属**：方法，属于类 `_StubSession`（[_StubSession](m4_selfcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_StubTurn()`
- **作用**：方法 prompt（主要调用 `append`、`findall`、`list`、`fromkeys`；返回 _StubTurn()）
- **主要调用**：`append`、`findall`、`list`、`fromkeys`、`_StubTurn`


<a id="fn-23"></a>
### `_StubSession.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/m4_selfcheck.py:844`（[查看源码](../../../../tests/m4_selfcheck.py#L844)）
- **种类与所属**：方法，属于类 `_StubSession`（[_StubSession](m4_selfcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close


<a id="fn-24"></a>
### `_StubSession.frames_path`

- **定义**：`def frames_path(self)`
- **定义位置**：`tests/m4_selfcheck.py:847`（[查看源码](../../../../tests/m4_selfcheck.py#L847)）
- **种类与所属**：方法，属于类 `_StubSession`（[_StubSession](m4_selfcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `str`
- **作用**：方法 frames path（主要调用 `str`；返回 str）
- **主要调用**：`str`


<a id="fn-25"></a>
### `_StubArtifact.__init__`

- **定义**：`def __init__(self, name, kind, path, artifact_id)`
- **定义位置**：`tests/m4_selfcheck.py:852`（[查看源码](../../../../tests/m4_selfcheck.py#L852)）
- **种类与所属**：方法，属于类 `_StubArtifact`（[_StubArtifact](m4_selfcheck.py.md#cls-2)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `kind` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_StubArtifact` 实例


<a id="fn-26"></a>
### `_StubArtifact.to_dict`

- **定义**：`def to_dict(self)`
- **定义位置**：`tests/m4_selfcheck.py:860`（[查看源码](../../../../tests/m4_selfcheck.py#L860)）
- **种类与所属**：方法，属于类 `_StubArtifact`（[_StubArtifact](m4_selfcheck.py.md#cls-2)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 to dict（返回 dict）


<a id="fn-27"></a>
### `_StubArtifactStore.__init__`

- **定义**：`def __init__(self, data)`
- **定义位置**：`tests/m4_selfcheck.py:874`（[查看源码](../../../../tests/m4_selfcheck.py#L874)）
- **种类与所属**：方法，属于类 `_StubArtifactStore`（[_StubArtifactStore](m4_selfcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_StubArtifactStore` 实例
- **主要调用**：`str`


<a id="fn-28"></a>
### `_StubArtifactStore.stage_area`

- **定义**：`def stage_area(self, attempt_id)`
- **定义位置**：`tests/m4_selfcheck.py:878`（[查看源码](../../../../tests/m4_selfcheck.py#L878)）
- **种类与所属**：方法，属于类 `_StubArtifactStore`（[_StubArtifactStore](m4_selfcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：方法 stage area（主要调用 `join`、`str`、`makedirs`；返回 变量 path）
- **主要调用**：`join`、`str`、`makedirs`


<a id="fn-29"></a>
### `_StubArtifactStore.collect`

- **定义**：`def collect(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root)`
- **定义位置**：`tests/m4_selfcheck.py:883`（[查看源码](../../../../tests/m4_selfcheck.py#L883)）
- **种类与所属**：方法，属于类 `_StubArtifactStore`（[_StubArtifactStore](m4_selfcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `declared_outputs` | — | — | 仅关键字参数 | 是 | — |
  | `upstream` | — | — | 仅关键字参数 | 是 | — |
  | `schema_root` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：方法 collect（主要调用 `enumerate`、`_StubArtifact`、`append`、`tuple`；返回 tuple）
- **主要调用**：`enumerate`、`_StubArtifact`、`append`、`tuple`


<a id="fn-30"></a>
### `_StubArtifactStore.read`

- **定义**：`def read(self, artifact_id)`
- **定义位置**：`tests/m4_selfcheck.py:896`（[查看源码](../../../../tests/m4_selfcheck.py#L896)）
- **种类与所属**：方法，属于类 `_StubArtifactStore`（[_StubArtifactStore](m4_selfcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dumps() | encode()`
- **作用**：方法 read（主要调用 `dumps`、`list`、`get`、`len`；返回 dumps()/encode()）
- **主要调用**：`dumps`、`list`、`get`、`len`、`int`、`enumerate`、`append`、`encode`


<a id="fn-31"></a>
### `_stub_run`

- **定义**：`def _stub_run(run_id, *, respond_count, verdict_mode)`
- **定义位置**：`tests/m4_selfcheck.py:931`（[查看源码](../../../../tests/m4_selfcheck.py#L931)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `respond_count` | — | — | 仅关键字参数 | 是 | — |
  | `verdict_mode` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：用桩会话真跑一次 run_workflow；返回 (结果, 抛出的异常)。
- **主要调用**：`_run_workflow`、`_write_pkg`、`_pkg_flow`、`_make_project`

<details><summary>docstring / 说明原文</summary>

```text
用桩会话真跑一次 run_workflow；返回 (结果, 抛出的异常)。
```
</details>


<a id="fn-32"></a>
### `step4_mustfix`

- **定义**：`def step4_mustfix()`
- **定义位置**：`tests/m4_selfcheck.py:981`（[查看源码](../../../../tests/m4_selfcheck.py#L981)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 4 步：mustFix 闭环三态（缺 id 补号 / 漏回应拦下 / 全闭环放行）。
- **主要调用**：`_run_tag`、`_stub_run`、`_fail`、`getattr`、`read_events`、`events_of`、`list`、`get`、`len`、`all`、`str`、`read_states`

<details><summary>docstring / 说明原文</summary>

```text
第 4 步：mustFix 闭环三态（缺 id 补号 / 漏回应拦下 / 全闭环放行）。
```
</details>


<a id="fn-33"></a>
### `_StubSyncState.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/m4_selfcheck.py:1078`（[查看源码](../../../../tests/m4_selfcheck.py#L1078)）
- **种类与所属**：方法，属于类 `_StubSyncState`（[_StubSyncState](m4_selfcheck.py.md#cls-4)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_StubSyncState` 实例
- **主要调用**：`Lock`


<a id="fn-34"></a>
### `_StubSyncHandler.log_message`

- **定义**：`def log_message(self, *args)`
- **定义位置**：`tests/m4_selfcheck.py:1090`（[查看源码](../../../../tests/m4_selfcheck.py#L1090)）
- **种类与所属**：方法，属于类 `_StubSyncHandler`（[_StubSyncHandler](m4_selfcheck.py.md#cls-5)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log message


<a id="fn-35"></a>
### `_StubSyncHandler._reply`

- **定义**：`def _reply(self, payload, status = 200)`
- **定义位置**：`tests/m4_selfcheck.py:1093`（[查看源码](../../../../tests/m4_selfcheck.py#L1093)）
- **种类与所属**：方法，属于类 `_StubSyncHandler`（[_StubSyncHandler](m4_selfcheck.py.md#cls-5)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |
  | `status` | — | `200` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 reply（主要调用 `dumps`、`send_response`、`send_header`、`str`）
- **主要调用**：`dumps`、`send_response`、`send_header`、`str`、`len`、`end_headers`、`write`


<a id="fn-36"></a>
### `_StubSyncHandler.do_POST`

- **定义**：`def do_POST(self)`
- **定义位置**：`tests/m4_selfcheck.py:1105`（[查看源码](../../../../tests/m4_selfcheck.py#L1105)）
- **种类与所属**：方法，属于类 `_StubSyncHandler`（[_StubSyncHandler](m4_selfcheck.py.md#cls-5)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 POST（主要调用 `int`、`get`、`read`、`loads`）
- **主要调用**：`int`、`get`、`read`、`loads`、`decode`、`append`、`len`、`sleep`、`_reply`、`list`


<a id="fn-37"></a>
### `step5_outbox`

- **定义**：`def step5_outbox()`
- **定义位置**：`tests/m4_selfcheck.py:1159`（[查看源码](../../../../tests/m4_selfcheck.py#L1159)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 5 步：服务端已落库但客户端超时，outbox 必须 read-back 后 ack，不许重发。
- **主要调用**：`_run_tag`、`_StubSyncState`、`_StubSyncServer`、`Thread`、`start`、`EventStore`、`str`、`HttpTransport`、`Outbox`、`enqueue`、`flush`、`get`

<details><summary>docstring / 说明原文</summary>

```text
第 5 步：服务端已落库但客户端超时，outbox 必须 read-back 后 ack，不许重发。
```
</details>


<a id="fn-38"></a>
### `_update_kimi_profile`

- **定义**：`def _update_kimi_profile(step2, step3)`
- **定义位置**：`tests/m4_selfcheck.py:1243`（[查看源码](../../../../tests/m4_selfcheck.py#L1243)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `step2` | — | — | 位置参数 | 是 | — |
  | `step3` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：把 kimi.json 的 readonly_compensation 写成支持（只改这一块）。
- **主要调用**：`read_text`、`loads`、`get`、`dumps`、`compile`、`search`、`_fail`、`sub`、`write_text`、`str`

<details><summary>docstring / 说明原文</summary>

```text
把 kimi.json 的 readonly_compensation 写成支持（只改这一块）。
```
</details>


<a id="fn-39"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`tests/m4_selfcheck.py:1304`（[查看源码](../../../../tests/m4_selfcheck.py#L1304)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `ArgumentParser`、`add_argument`、`parse_args`、`_now_iso`；返回 int）
- **主要调用**：`ArgumentParser`、`add_argument`、`parse_args`、`_now_iso`、`split`、`str`、`exists`、`rmtree`、`mkdir`、`record`、`len`、`bool`


<a id="fn-40"></a>
### `main.<locals>.record`

- **定义**：`def record(number, name, fn)`
- **定义位置**：`tests/m4_selfcheck.py:1323`（[查看源码](../../../../tests/m4_selfcheck.py#L1323)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `number` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `fn` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：函数 record（主要调用 `time`、`fn`、`str`、`type`；返回 表达式）
- **主要调用**：`time`、`fn`、`str`、`type`、`getattr`、`round`、`append`、`print`、`get`
