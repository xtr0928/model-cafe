# `platform/control/revision.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/control/revision.py) · 行数 300 · 类 1 · 函数/方法 16

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/control/revision.py`
- **语言/类型**：python
- **行数**：300
- **模块用途**：目标 revision 读取器（M5 契约第 6 节与第 13.3 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
目标 revision 读取器（M5 契约第 6 节与第 13.3 节）。

revision 是**对目标当前状态取的指纹**，不是自增计数器：任何状态变化
（改产物、加 Attempt、改门禁结论、改 run 状态、改绑定、改工作流包）
都会自然让旧批准失效。

口径（照契约 13.3 定死，一个字都不许自行改）：

- run_revision = fingerprint({workflow_hash, binding_sha256, status, stages})
- stage_revision = fingerprint({workflow_hash, binding_sha256, node_id,
                                attempt_ids, artifact_sha256s, gate_verdict, state})
- binding_revision = "sha256:" + sha256(文件字节)
- workflow_revision = fingerprint({workflow_hash, binding_sha256})

其中：

- workflow_hash：runs 表的 workflow_hash（StateStore.get_run 读）。
- binding_sha256：该 run 的事件里**最后一条** `binding.loaded` 的 payload 里的
  绑定路径，对该文件的**字节**算 sha256（格式 "sha256:"+hex）；
  没有这条事件 → "sha256:unknown"；路径不存在或读不出来 → "sha256:missing"。
- status：runs 表的 state。
- stages：按 (node_id, stage_id) 升序，每个元素是
  {node_id, attempt_ids, artifact_sha256s, gate_verdict}：
  - attempt_ids：StateStore.list_attempts(stage_id) 的 attempt_id 列表，升序；
  - artifact_sha256s：ArtifactStore(data_dir).list_stage(stage_id) 的条目，
    取 {artifact_id, name, sha256, bytes}，按 artifact_id 升序；
  - gate_verdict：该 stage 的事件里最后一条 mustfix.gate.passed → "passed"，
    最后一条 mustfix.gate.blocked → "blocked"，都没有 → "none"；
    两条都有时取 seq 更大的那条。
- attempt_ids 升序；stages 升序；键顺序由规范化 JSON 保证（键排序）。

run_id 或 stage_id 不存在 → 抛 PlatformError（PRECONDITION_FAILED），
**不许返回占位值**（占位只用于 binding_sha256 那一项）。

本模块**只读**：不写任何表、不落任何事件。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`os`、`sys`、`datetime`、`pathlib`、`flowpkg`、`control.commands`、`core.errors`、`runner.artifacts`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 50 |
| `__all__` | — | `['REVISION_MISSING', 'REVISION_UNKNOWN', 'RevisionReader']` | 60 |
| `REVISION_UNKNOWN` | — | `'sha256:unknown'` | 67 |
| `REVISION_MISSING` | — | `'sha256:missing'` | 68 |
| `_BINDING_PATH_KEYS` | — | `('binding', 'source_path')` | 73 |
| `_GATE_PASSED` | — | `'mustfix.gate.passed'` | 76 |
| `_GATE_BLOCKED` | — | `'mustfix.gate.blocked'` | 77 |

## 类与继承

<a id="cls-0"></a>
### `RevisionReader`

- **定义位置**：`platform/control/revision.py:113`（[查看源码](../../../../../platform/control/revision.py#L113)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/control/revision.py`](revision.py.md)
- **作用**：按目标当前状态算指纹。**只读**：不写表、不落事件。
- **方法**（12）：`__init__`、`_states`、`_artifact_store`、`run_revision`、`stage_revision`、`binding_revision`、`workflow_revision`、`current`、`_run_binding_sha256`、`_attempt_ids`、`_artifact_sha256s`、`_gate_verdict`

<details><summary>docstring / 说明原文</summary>

```text
按目标当前状态算指纹。**只读**：不写表、不落事件。

events 是 core.events.EventStore；data_dir 是产物与投影所在的根目录。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/control/revision.py:80`（[查看源码](../../../../../platform/control/revision.py#L80)）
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
### `_fingerprint`

- **定义**：`def _fingerprint(obj) -> str`
- **定义位置**：`platform/control/revision.py:87`（[查看源码](../../../../../platform/control/revision.py#L87)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：规范化 JSON 后取 sha256，返回 "sha256:" + 64 位小写十六进制。
- **主要调用**：`sha256`、`canonical_json`

<details><summary>docstring / 说明原文</summary>

```text
规范化 JSON 后取 sha256，返回 "sha256:" + 64 位小写十六进制。
```
</details>


<a id="fn-2"></a>
### `_sha256_of_file`

- **定义**：`def _sha256_of_file(path) -> str`
- **定义位置**：`platform/control/revision.py:93`（[查看源码](../../../../../platform/control/revision.py#L93)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：文件字节的 sha256，格式 "sha256:"+hex。读不出来抛 OSError。
- **主要调用**：`sha256`、`open`、`iter`、`update`、`hexdigest`

<details><summary>docstring / 说明原文</summary>

```text
文件字节的 sha256，格式 "sha256:"+hex。读不出来抛 OSError。
```
</details>


<a id="fn-3"></a>
### `_binding_path`

- **定义**：`def _binding_path(payload) -> str | None`
- **定义位置**：`platform/control/revision.py:102`（[查看源码](../../../../../platform/control/revision.py#L102)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str | None`；静态推断 `None | 变量 value`
- **作用**：从 binding.loaded 的 payload 里取绑定路径；取不到返回 None。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
从 binding.loaded 的 payload 里取绑定路径；取不到返回 None。
```
</details>


<a id="fn-4"></a>
### `RevisionReader.__init__`

- **定义**：`def __init__(self, events, data_dir)`
- **定义位置**：`platform/control/revision.py:119`（[查看源码](../../../../../platform/control/revision.py#L119)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `RevisionReader` 实例
- **主要调用**：`Path`


<a id="fn-5"></a>
### `RevisionReader._states`

- **定义**：`def _states(self) -> StateStore`
- **定义位置**：`platform/control/revision.py:128`（[查看源码](../../../../../platform/control/revision.py#L128)）
- **种类与所属**：属性，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `StateStore`；静态推断 `属性 self._state`
- **作用**：StateStore。表建在 EventStore 的同一个库里，缺失时补建是它的固有行为。
- **主要调用**：`StateStore`

<details><summary>docstring / 说明原文</summary>

```text
StateStore。表建在 EventStore 的同一个库里，缺失时补建是它的固有行为。
```
</details>


<a id="fn-6"></a>
### `RevisionReader._artifact_store`

- **定义**：`def _artifact_store(self) -> ArtifactStore`
- **定义位置**：`platform/control/revision.py:135`（[查看源码](../../../../../platform/control/revision.py#L135)）
- **种类与所属**：属性，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@property`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `ArtifactStore`；静态推断 `属性 self._artifacts`
- **作用**：内部辅助 artifact store（主要调用 `ArtifactStore`；返回 属性 self._artifacts）
- **主要调用**：`ArtifactStore`


<a id="fn-7"></a>
### `RevisionReader.run_revision`

- **定义**：`def run_revision(self, run_id) -> str`
- **定义位置**：`platform/control/revision.py:142`（[查看源码](../../../../../platform/control/revision.py#L142)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `_fingerprint()`
- **作用**：run 目标的指纹。run 不存在抛 PlatformError。
- **主要调用**：`get_run`、`read_run`、`list_stages`、`append`、`_attempt_ids`、`_artifact_sha256s`、`_gate_verdict`、`sort`、`_fingerprint`、`_run_binding_sha256`

<details><summary>docstring / 说明原文</summary>

```text
run 目标的指纹。run 不存在抛 PlatformError。
```
</details>


<a id="fn-8"></a>
### `RevisionReader.stage_revision`

- **定义**：`def stage_revision(self, stage_id) -> str`
- **定义位置**：`platform/control/revision.py:171`（[查看源码](../../../../../platform/control/revision.py#L171)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `_fingerprint()`
- **作用**：stage 目标的指纹。stage 不存在抛 PlatformError。
- **主要调用**：`get_stage`、`get_run`、`read_run`、`_fingerprint`、`_run_binding_sha256`、`_attempt_ids`、`_artifact_sha256s`、`_gate_verdict`

<details><summary>docstring / 说明原文</summary>

```text
stage 目标的指纹。stage 不存在抛 PlatformError。
```
</details>


<a id="fn-9"></a>
### `RevisionReader.binding_revision`

- **定义**：`def binding_revision(self, binding_path) -> str`
- **定义位置**：`platform/control/revision.py:189`（[查看源码](../../../../../platform/control/revision.py#L189)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `binding_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `_sha256_of_file()`
- **作用**：binding 目标的指纹：绑定文件字节的 sha256。
- **主要调用**：`str`、`_fail`、`_sha256_of_file`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
binding 目标的指纹：绑定文件字节的 sha256。

文件不存在或读不出来 → 抛 PlatformError（PRECONDITION_FAILED）。
```
</details>


<a id="fn-10"></a>
### `RevisionReader.workflow_revision`

- **定义**：`def workflow_revision(self, flow_pkg, binding_path) -> str`
- **定义位置**：`platform/control/revision.py:206`（[查看源码](../../../../../platform/control/revision.py#L206)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `flow_pkg` | — | — | 位置参数 | 是 | — |
  | `binding_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `_fingerprint()`
- **作用**：workflow 目标的指纹：工作流包哈希与绑定文件哈希。
- **主要调用**：`workflow_hash`、`str`、`_fail`、`_fingerprint`、`binding_revision`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
workflow 目标的指纹：工作流包哈希与绑定文件哈希。
```
</details>


<a id="fn-11"></a>
### `RevisionReader.current`

- **定义**：`def current(self, target: dict, *, params: dict | None = None) -> str`
- **定义位置**：`platform/control/revision.py:223`（[查看源码](../../../../../platform/control/revision.py#L223)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `target` | `dict` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `params` | `dict \| None` | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `run_revision() | stage_revision() | binding_revision() | workflow_revision()`
- **作用**：按 target["kind"] 分派。
- **主要调用**：`isinstance`、`_fail`、`get`、`run_revision`、`stage_revision`、`binding_revision`、`workflow_revision`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
按 target["kind"] 分派。
```
</details>


<a id="fn-12"></a>
### `RevisionReader._run_binding_sha256`

- **定义**：`def _run_binding_sha256(self, events) -> str`
- **定义位置**：`platform/control/revision.py:250`（[查看源码](../../../../../platform/control/revision.py#L250)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 REVISION_UNKNOWN | 变量 REVISION_MISSING | _sha256_of_file()`
- **作用**：该 run 的 binding_sha256：最后一条 binding.loaded 事件的绑定路径。
- **主要调用**：`_binding_path`、`_sha256_of_file`

<details><summary>docstring / 说明原文</summary>

```text
该 run 的 binding_sha256：最后一条 binding.loaded 事件的绑定路径。
```
</details>


<a id="fn-13"></a>
### `RevisionReader._attempt_ids`

- **定义**：`def _attempt_ids(self, stage_id) -> list`
- **定义位置**：`platform/control/revision.py:266`（[查看源码](../../../../../platform/control/revision.py#L266)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `sorted()`
- **作用**：该 stage 的 attempt_id 列表，升序。
- **主要调用**：`list_attempts`、`sorted`

<details><summary>docstring / 说明原文</summary>

```text
该 stage 的 attempt_id 列表，升序。
```
</details>


<a id="fn-14"></a>
### `RevisionReader._artifact_sha256s`

- **定义**：`def _artifact_sha256s(self, stage_id) -> list`
- **定义位置**：`platform/control/revision.py:271`（[查看源码](../../../../../platform/control/revision.py#L271)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：该 stage 的产物摘要列表，按 artifact_id 升序。
- **主要调用**：`list_stage`、`sorted`

<details><summary>docstring / 说明原文</summary>

```text
该 stage 的产物摘要列表，按 artifact_id 升序。
```
</details>


<a id="fn-15"></a>
### `RevisionReader._gate_verdict`

- **定义**：`def _gate_verdict(self, events, stage_id) -> str`
- **定义位置**：`platform/control/revision.py:284`（[查看源码](../../../../../platform/control/revision.py#L284)）
- **种类与所属**：方法，属于类 `RevisionReader`（[RevisionReader](revision.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `events` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 verdict`
- **作用**：该 stage 的门禁结论；两条都有时取 seq 更大的那条。

<details><summary>docstring / 说明原文</summary>

```text
该 stage 的门禁结论；两条都有时取 seq 更大的那条。
```
</details>
