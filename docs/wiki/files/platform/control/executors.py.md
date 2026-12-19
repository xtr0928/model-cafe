# `platform/control/executors.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/control/executors.py) · 行数 571 · 类 0 · 函数/方法 21

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/control/executors.py`
- **语言/类型**：python
- **行数**：571
- **模块用途**：执行器：把一条命令真的做掉（M5 契约第 7 节、13.10 与 13.13 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
执行器：把一条命令真的做掉（M5 契约第 7 节、13.10 与 13.13 节）。

规矩：

- EXECUTORS 是 type -> callable(command, context) -> dict 的注册表；
  register(type, fn) 往里放。自验用计数桩替换某个 type 来断言
  「恰好执行一次」。
- **执行器不落事件**（command.executed 由服务层统一落）；执行器只管做事
  与返回值。唯一的例外是 run.cancel：它要落 run.cancel_requested，
  那是取消请求本身的登记，不是命令的状态变化。
- run.validate **不建 run 记录、不落 run 相关事件**：只跑校验、体检，
  返回结论。
- run.start 的「命令 executed」只表示**运行已启动**，不表示运行跑完了。
- run.cancel 的「命令 executed」只表示**取消请求已登记**，不表示已经取消
  （契约第 7 节）。
- run_control 表建在 EventStore 的同一个 platform.db 里：run_id 主键、
  cancel_requested（0/1）、reason、updated_at。工头在每个阶段开始前与
  每轮结束后读它（契约 13.10）。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`difflib`、`hashlib`、`os`、`shutil`、`sys`、`tempfile`、`threading`、`datetime`、`pathlib`、`flowpkg`、`core.errors`、`core.ids`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 37 |
| `__all__` | — | `['EXECUTORS', 'PREVIEWS', 'ensure_run_control_table', 'get_executor', 'register', 'regist…` | 48 |
| `EXECUTORS` | — | `{}` | 59 |
| `PREVIEWS` | — | `{}` | 62 |
| `DEFAULT_ACTOR` | — | `{'type': 'platform', 'id': 'cafe'}` | 64 |
| `ACTION_BY_TYPE` | — | `{'run.validate': '跑工作流包十项校验、解析工作流、读本机绑定并做体检；不建 run 记录，不改任何文件。', 'run.start': '按阶段表在后台线程里起…` | 67 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/control/executors.py:80`（[查看源码](../../../../../platform/control/executors.py#L80)）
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
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/control/executors.py:85`（[查看源码](../../../../../platform/control/executors.py#L85)）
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


<a id="fn-2"></a>
### `_sha256_text`

- **定义**：`def _sha256_text(text: str) -> str`
- **定义位置**：`platform/control/executors.py:92`（[查看源码](../../../../../platform/control/executors.py#L92)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：文本的 sha256，格式 "sha256:" 加 64 位小写十六进制。
- **主要调用**：`sha256`、`encode`

<details><summary>docstring / 说明原文</summary>

```text
文本的 sha256，格式 "sha256:" 加 64 位小写十六进制。
```
</details>


<a id="fn-3"></a>
### `_read_text`

- **定义**：`def _read_text(path) -> str`
- **定义位置**：`platform/control/executors.py:97`（[查看源码](../../../../../platform/control/executors.py#L97)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `Path`
- **作用**：读文本文件；读不出来抛 PlatformError（IO 错误归 PRECONDITION_FAILED）。
- **主要调用**：`Path`、`_fail`、`str`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
读文本文件；读不出来抛 PlatformError（IO 错误归 PRECONDITION_FAILED）。
```
</details>


<a id="fn-4"></a>
### `_params`

- **定义**：`def _params(command) -> dict`
- **定义位置**：`platform/control/executors.py:109`（[查看源码](../../../../../platform/control/executors.py#L109)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 values|dict`
- **作用**：命令的 params（没有就是空表）。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
命令的 params（没有就是空表）。
```
</details>


<a id="fn-5"></a>
### `_context_value`

- **定义**：`def _context_value(context, key, default = None)`
- **定义位置**：`platform/control/executors.py:115`（[查看源码](../../../../../platform/control/executors.py#L115)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `context` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |
  | `default` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 default|变量 value`
- **作用**：从 context 里取一个值（context 是字典）。
- **主要调用**：`isinstance`、`get`、`getattr`

<details><summary>docstring / 说明原文</summary>

```text
从 context 里取一个值（context 是字典）。
```
</details>


<a id="fn-6"></a>
### `register`

- **定义**：`def register(type_name, fn) -> None`
- **定义位置**：`platform/control/executors.py:127`（[查看源码](../../../../../platform/control/executors.py#L127)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `type_name` | — | — | 位置参数 | 是 | — |
  | `fn` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：注册（或替换）一个执行器。
- **主要调用**：`isinstance`、`_fail`、`callable`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
注册（或替换）一个执行器。
```
</details>


<a id="fn-7"></a>
### `register_preview`

- **定义**：`def register_preview(type_name, fn) -> None`
- **定义位置**：`platform/control/executors.py:136`（[查看源码](../../../../../platform/control/executors.py#L136)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `type_name` | — | — | 位置参数 | 是 | — |
  | `fn` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：注册一个 dry_run 预览函数（不做事，只返回会做什么）。
- **主要调用**：`isinstance`、`_fail`、`callable`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
注册一个 dry_run 预览函数（不做事，只返回会做什么）。
```
</details>


<a id="fn-8"></a>
### `get_executor`

- **定义**：`def get_executor(type_name)`
- **定义位置**：`platform/control/executors.py:145`（[查看源码](../../../../../platform/control/executors.py#L145)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `type_name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `get()`
- **作用**：取执行器；没有就是 None。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
取执行器；没有就是 None。
```
</details>


<a id="fn-9"></a>
### `ensure_run_control_table`

- **定义**：`def ensure_run_control_table(events) -> None`
- **定义位置**：`platform/control/executors.py:153`（[查看源码](../../../../../platform/control/executors.py#L153)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：建 run_control 表（幂等）。建在 events 的同一个 platform.db 里。
- **主要调用**：`transaction`、`execute`

<details><summary>docstring / 说明原文</summary>

```text
建 run_control 表（幂等）。建在 events 的同一个 platform.db 里。
```
</details>


<a id="fn-10"></a>
### `read_run_control`

- **定义**：`def read_run_control(events, run_id) -> dict`
- **定义位置**：`platform/control/executors.py:168`（[查看源码](../../../../../platform/control/executors.py#L168)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 default | dict`
- **作用**：读一条 run_control；表不存在或没有这行都返回默认值（没有取消请求）。
- **主要调用**：`transaction`、`execute`、`int`

<details><summary>docstring / 说明原文</summary>

```text
读一条 run_control；表不存在或没有这行都返回默认值（没有取消请求）。
```
</details>


<a id="fn-11"></a>
### `request_cancel`

- **定义**：`def request_cancel(events, run_id, *, reason = None) -> dict`
- **定义位置**：`platform/control/executors.py:193`（[查看源码](../../../../../platform/control/executors.py#L193)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `reason` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：登记取消请求：cancel_requested 置 1（幂等），落 run.cancel_requested。
- **主要调用**：`isinstance`、`_fail`、`ensure_run_control_table`、`_now_iso`、`transaction`、`execute`、`int`、`append`、`dict`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
登记取消请求：cancel_requested 置 1（幂等），落 run.cancel_requested。

幂等口径：**只有第一次登记（0 -> 1）才落事件**；重复调用不报错、
不重复留痕，行的 reason 与 updated_at 仍会更新。
```
</details>


<a id="fn-12"></a>
### `exec_run_validate`

- **定义**：`def exec_run_validate(command, context) -> dict`
- **定义位置**：`platform/control/executors.py:242`（[查看源码](../../../../../platform/control/executors.py#L242)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：跑十项校验、解析工作流、读绑定、跑体检；**不建 run 记录、不落事件**。
- **主要调用**：`_params`、`get`、`_context_value`、`_fail`、`str`、`validate`、`load_flow`、`dict`、`setdefault`、`PlatformError`、`load_binding`、`preflight`
- **可能抛出**：`_fail`、`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
跑十项校验、解析工作流、读绑定、跑体检；**不建 run 记录、不落事件**。

findings 非空或体检被拦 → 抛 PlatformError（PRECONDITION_FAILED），
由调用方把命令置 failed。
```
</details>


<a id="fn-13"></a>
### `exec_run_start`

- **定义**：`def exec_run_start(command, context) -> dict`
- **定义位置**：`platform/control/executors.py:321`（[查看源码](../../../../../platform/control/executors.py#L321)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：生成 run_id，在后台线程里起 run_workflow。
- **主要调用**：`_params`、`get`、`_context_value`、`_fail`、`new_id`、`bool`、`isinstance`、`Thread`、`start`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
生成 run_id，在后台线程里起 run_workflow。

**命令 executed 只表示「运行已启动」**（契约第 7 节）。
```
</details>


<a id="fn-14"></a>
### `exec_run_start.<locals>._worker`

- **定义**：`def _worker()`
- **定义位置**：`platform/control/executors.py:352`（[查看源码](../../../../../platform/control/executors.py#L352)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 worker（主要调用 `run_workflow`）
- **主要调用**：`run_workflow`


<a id="fn-15"></a>
### `exec_run_cancel`

- **定义**：`def exec_run_cancel(command, context) -> dict`
- **定义位置**：`platform/control/executors.py:387`（[查看源码](../../../../../platform/control/executors.py#L387)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：登记取消请求。**命令 executed 只表示「取消请求已登记」**。
- **主要调用**：`isinstance`、`get`、`_fail`、`_params`、`_context_value`、`request_cancel`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
登记取消请求。**命令 executed 只表示「取消请求已登记」**。
```
</details>


<a id="fn-16"></a>
### `_binding_diff`

- **定义**：`def _binding_diff(path, new_text) -> str`
- **定义位置**：`platform/control/executors.py:411`（[查看源码](../../../../../platform/control/executors.py#L411)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `new_text` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：当前绑定内容与新内容的 unified diff（纯内存，不落盘）。
- **主要调用**：`_read_text`、`unified_diff`、`splitlines`、`str`、`join`

<details><summary>docstring / 说明原文</summary>

```text
当前绑定内容与新内容的 unified diff（纯内存，不落盘）。
```
</details>


<a id="fn-17"></a>
### `exec_binding_propose_update`

- **定义**：`def exec_binding_propose_update(command, context) -> dict`
- **定义位置**：`platform/control/executors.py:423`（[查看源码](../../../../../platform/control/executors.py#L423)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：算改绑 diff，**不落盘**。
- **主要调用**：`_params`、`get`、`_fail`、`isinstance`、`_read_text`、`_binding_diff`、`_sha256_text`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
算改绑 diff，**不落盘**。
```
</details>


<a id="fn-18"></a>
### `exec_binding_apply_update`

- **定义**：`def exec_binding_apply_update(command, context) -> dict`
- **定义位置**：`platform/control/executors.py:439`（[查看源码](../../../../../platform/control/executors.py#L439)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：写新绑定：先备份，再写；写之前必须先验一遍新内容能解析。
- **主要调用**：`_params`、`get`、`_fail`、`isinstance`、`Path`、`exists`、`str`、`mkdtemp`、`join`、`open`、`write`、`load_binding`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
写新绑定：先备份，再写；写之前必须先验一遍新内容能解析。

解析不了就抛 PlatformError（PRECONDITION_FAILED），**原文件一个字节
都不许动**（连 .bak 都不写）。
```
</details>


<a id="fn-19"></a>
### `_exec_agent_send_guidance`

- **定义**：`def _exec_agent_send_guidance(command, context) -> dict`
- **定义位置**：`platform/control/executors.py:505`（[查看源码](../../../../../platform/control/executors.py#L505)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：把一条人类指导排进队列（queue 档）。
- **主要调用**：`_params`、`isinstance`、`get`、`strip`、`_fail`、`_context_value`、`queue`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
把一条人类指导排进队列（queue 档）。

只排不注入：工头在**下一个阶段**渲染提示词时取走它（不打断当前轮）。
**执行器不落 command.executed**（由服务层统一落）。
```
</details>


<a id="fn-20"></a>
### `preview_binding_propose_update`

- **定义**：`def preview_binding_propose_update(command, context) -> dict`
- **定义位置**：`platform/control/executors.py:545`（[查看源码](../../../../../platform/control/executors.py#L545)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：binding.propose_update 的预览就是它的 diff。
- **主要调用**：`_params`、`get`、`_fail`、`isinstance`、`_read_text`、`_binding_diff`、`_sha256_text`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
binding.propose_update 的预览就是它的 diff。
```
</details>
