# `tests/probes/runner_m4_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/runner_m4_spotcheck.py) · 行数 487 · 类 6 · 函数/方法 27

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/runner_m4_spotcheck.py`
- **语言/类型**：python
- **行数**：487
- **模块用途**：主会话独立抽查：工头的 M4 接线（run 记录先建、只读三层、失败矩阵）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
主会话独立抽查：工头的 M4 接线（run 记录先建、只读三层、失败矩阵）。

不采信子代理自己的测试。全部只用标准库；端到端部分用桩会话，不起真实 harness。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sqlite3`、`subprocess`、`sys`、`tempfile`、`types`、`core.errors`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 16 |
| `PROFILES` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 24 |
| `PKG` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-then-review')` | 25 |
| `problems` | — | `[]` | 27 |
| `total` | — | `0` | 28 |
| `OPTS` | — | `[{'optionId': 'approve_once', 'kind': 'allow_once'}, {'optionId': 'approve_always', 'kind…` | 38 |
| `policy` | — | `R._permission_policy()` | 60 |
| `allowed_titles` | — | `[ro.SUBMIT_TITLE]` | 63 |
| `denied_titles` | — | `['cafe-submit: submit_artifact', 'mcp__cafe-submit__submit_artifact ', 'MCP__CAFE-SUBMIT_…` | 64 |
| `fake_session` | — | `types.SimpleNamespace(session_result={'modes': {'availableModes': [{'id': 'plan', 'descri…` | 84 |
| `unknown_exc` | — | `PlatformError(ErrorCategory.INTERNAL, '没见过的失败')` | 102 |
| `row` | — | `R._classify(unknown_exc)` | 103 |
| `payload` | — | `R._failure_payload(row, unknown_exc)` | 104 |
| `dirty_exc` | — | `PlatformError(ErrorCategory.PRECONDITION_FAILED, '脏', details={'failure': 'workspace_dirt…` | 107 |
| `row2` | — | `R._classify(dirty_exc)` | 108 |
| `payload2` | — | `R._failure_payload(row2, dirty_exc)` | 109 |
| `store` | — | `StubStore()` | 122 |
| `types_seen` | — | `[item[0] for item in store.items]` | 124 |
| `store2` | — | `StubStore()` | 128 |
| `st` | — | `StubState()` | 151 |
| `st2` | — | `StubState(fail_on=('blocked',))` | 154 |
| `st3` | — | `StubState(current='succeeded')` | 157 |
| `TMP` | — | `tempfile.mkdtemp(prefix='cafe-runner-m4-')` | 163 |
| `PROJECT` | — | `os.path.join(TMP, 'project')` | 164 |
| `DATA` | — | `os.path.join(TMP, 'data')` | 165 |
| `KEEP` | — | `os.path.join(PROJECT, 'keep.txt')` | 168 |
| `BINDING_PATH` | — | `os.path.join(TMP, 'platform.toml')` | 177 |
| `CONFIG` | — | `{'titles': [], 'mutate': None}` | 187 |
| `SESSIONS` | — | `[]` | 188 |
| `ORDER` | — | `{}` | 189 |
| `ORIG` | — | `{'baseline': R.gitops.ensure_baseline, 'binary': R._resolve_binary, 'session': R.AcpSessi…` | 336 |
| `raised` | — | `None` | 360 |
| `runs` | — | `read_runs()` | 368 |
| `types_seen` | — | `[item[1] for item in read_events()]` | 374 |
| `BROKEN` | — | `os.path.join(TMP, 'broken-pkg')` | 380 |
| `raised` | — | `None` | 385 |
| `runs` | — | `read_runs()` | 392 |
| `events` | — | `read_events()` | 395 |
| `classified` | — | `[item[2] for item in events if item[1] == 'failure.classified']` | 396 |
| `result` | — | `call()` | 410 |
| `events` | — | `read_events()` | 416 |
| `types_seen` | — | `[item[1] for item in events]` | 417 |
| `denied` | — | `[item[2] for item in events if item[1] == 'permission.denied']` | 422 |
| `locks` | — | `[item[2] for item in events if item[1] == 'readonly.mode_lock']` | 426 |
| `run_json` | — | `json.load(open(result['run_json'], encoding='utf-8'))` | 436 |
| `stage_states` | — | `[row[2] for row in read_stages()]` | 440 |
| `raised` | — | `None` | 450 |
| `events` | — | `read_events()` | 461 |
| `types_seen` | — | `[item[1] for item in events]` | 462 |
| `compared` | — | `[item[2] for item in events if item[1] == 'readonly.snapshot.compared']` | 464 |
| `stage_states` | — | `[row[2] for row in read_stages()]` | 469 |
| `runs` | — | `read_runs()` | 471 |

## 类与继承

<a id="cls-0"></a>
### `StubStore`

- **定义位置**：`tests/probes/runner_m4_spotcheck.py:114`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L114)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/runner_m4_spotcheck.py`](runner_m4_spotcheck.py.md)
- **作用**：类 `StubStore`
- **方法**（2）：`__init__`、`append`


<a id="cls-1"></a>
### `StubState`

- **定义位置**：`tests/probes/runner_m4_spotcheck.py:135`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L135)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/runner_m4_spotcheck.py`](runner_m4_spotcheck.py.md)
- **作用**：类 `StubState`
- **方法**（3）：`__init__`、`get_run`、`transition_run`


<a id="cls-2"></a>
### `FakeTurn`

- **定义位置**：`tests/probes/runner_m4_spotcheck.py:192`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L192)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/runner_m4_spotcheck.py`](runner_m4_spotcheck.py.md)
- **作用**：类 `FakeTurn`
- **类属性/常量**：`status` = `'completed'`、`text` = `'桩会话的一轮'`、`usage` = `{'size': 100, 'used': 10}`、`error` = `None`
- **方法**：无


<a id="cls-3"></a>
### `FakeSession`

- **定义位置**：`tests/probes/runner_m4_spotcheck.py:199`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L199)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/runner_m4_spotcheck.py`](runner_m4_spotcheck.py.md)
- **作用**：类 `FakeSession`
- **方法**（6）：`__init__`、`start`、`set_mode`、`prompt`、`close`、`frames_path`


<a id="cls-4"></a>
### `FakeArtifact`

- **定义位置**：`tests/probes/runner_m4_spotcheck.py:234`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L234)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/runner_m4_spotcheck.py`](runner_m4_spotcheck.py.md)
- **作用**：类 `FakeArtifact`
- **方法**（2）：`__init__`、`to_dict`


<a id="cls-5"></a>
### `FakeArtifactStore`

- **定义位置**：`tests/probes/runner_m4_spotcheck.py:254`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L254)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/runner_m4_spotcheck.py`](runner_m4_spotcheck.py.md)
- **作用**：类 `FakeArtifactStore`
- **方法**（4）：`__init__`、`stage_area`、`collect`、`read`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(cond, msg)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:31`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L31)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cond` | — | — | 位置参数 | 是 | — |
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-1"></a>
### `req`

- **定义**：`def req(title)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:45`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L45)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 req（返回 dict）


<a id="fn-2"></a>
### `StubStore.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:115`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L115)）
- **种类与所属**：方法，属于类 `StubStore`（[StubStore](runner_m4_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `StubStore` 实例


<a id="fn-3"></a>
### `StubStore.append`

- **定义**：`def append(self, type_, **kwargs)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:118`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L118)）
- **种类与所属**：方法，属于类 `StubStore`（[StubStore](runner_m4_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type_` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 append（主要调用 `append`、`get`）
- **主要调用**：`append`、`get`


<a id="fn-4"></a>
### `StubState.__init__`

- **定义**：`def __init__(self, current = 'running', fail_on = ())`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:136`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L136)）
- **种类与所属**：方法，属于类 `StubState`（[StubState](runner_m4_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `current` | — | `'running'` | 位置参数 | 否 | — |
  | `fail_on` | — | `()` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `StubState` 实例


<a id="fn-5"></a>
### `StubState.get_run`

- **定义**：`def get_run(self, run_id)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:141`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L141)）
- **种类与所属**：方法，属于类 `StubState`（[StubState](runner_m4_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：获取 run（返回 dict）


<a id="fn-6"></a>
### `StubState.transition_run`

- **定义**：`def transition_run(self, run_id, terminal, reason = None)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:144`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L144)）
- **种类与所属**：方法，属于类 `StubState`（[StubState](runner_m4_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `terminal` | — | — | 位置参数 | 是 | — |
  | `reason` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：状态迁移 run（主要调用 `append`、`PlatformError`）
- **主要调用**：`append`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-7"></a>
### `FakeSession.__init__`

- **定义**：`def __init__(self, **kwargs)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:200`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L200)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](runner_m4_spotcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeSession` 实例
- **主要调用**：`get`、`append`


<a id="fn-8"></a>
### `FakeSession.start`

- **定义**：`def start(self)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:211`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L211)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](runner_m4_spotcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 start


<a id="fn-9"></a>
### `FakeSession.set_mode`

- **定义**：`def set_mode(self, mode_id)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:214`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L214)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](runner_m4_spotcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 set mode（主要调用 `append`；返回 dict）
- **主要调用**：`append`


<a id="fn-10"></a>
### `FakeSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:218`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L218)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](runner_m4_spotcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `FakeTurn()`
- **作用**：方法 prompt（主要调用 `policy`、`req`、`open`、`write`；返回 FakeTurn()）
- **主要调用**：`policy`、`req`、`open`、`write`、`FakeTurn`


<a id="fn-11"></a>
### `FakeSession.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:227`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L227)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](runner_m4_spotcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close


<a id="fn-12"></a>
### `FakeSession.frames_path`

- **定义**：`def frames_path(self)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:230`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L230)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](runner_m4_spotcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：方法 frames path（主要调用 `join`；返回 join()）
- **主要调用**：`join`


<a id="fn-13"></a>
### `FakeArtifact.__init__`

- **定义**：`def __init__(self, name, kind, path, artifact_id)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:235`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L235)）
- **种类与所属**：方法，属于类 `FakeArtifact`（[FakeArtifact](runner_m4_spotcheck.py.md#cls-4)）；类基类：`object`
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
- **作用**：初始化 `FakeArtifact` 实例


<a id="fn-14"></a>
### `FakeArtifact.to_dict`

- **定义**：`def to_dict(self)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:243`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L243)）
- **种类与所属**：方法，属于类 `FakeArtifact`（[FakeArtifact](runner_m4_spotcheck.py.md#cls-4)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 to dict（返回 dict）


<a id="fn-15"></a>
### `FakeArtifactStore.__init__`

- **定义**：`def __init__(self, data)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:255`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L255)）
- **种类与所属**：方法，属于类 `FakeArtifactStore`（[FakeArtifactStore](runner_m4_spotcheck.py.md#cls-5)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeArtifactStore` 实例


<a id="fn-16"></a>
### `FakeArtifactStore.stage_area`

- **定义**：`def stage_area(self, attempt_id)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:259`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L259)）
- **种类与所属**：方法，属于类 `FakeArtifactStore`（[FakeArtifactStore](runner_m4_spotcheck.py.md#cls-5)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：方法 stage area（主要调用 `join`、`str`、`makedirs`；返回 变量 path）
- **主要调用**：`join`、`str`、`makedirs`


<a id="fn-17"></a>
### `FakeArtifactStore.collect`

- **定义**：`def collect(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:264`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L264)）
- **种类与所属**：方法，属于类 `FakeArtifactStore`（[FakeArtifactStore](runner_m4_spotcheck.py.md#cls-5)）；类基类：`object`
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

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：方法 collect（主要调用 `enumerate`、`FakeArtifact`、`append`；返回 变量 out）
- **主要调用**：`enumerate`、`FakeArtifact`、`append`


<a id="fn-18"></a>
### `FakeArtifactStore.read`

- **定义**：`def read(self, artifact_id)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:273`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L273)）
- **种类与所属**：方法，属于类 `FakeArtifactStore`（[FakeArtifactStore](runner_m4_spotcheck.py.md#cls-5)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dumps() | encode()`
- **作用**：方法 read（主要调用 `dumps`、`encode`；返回 dumps()/encode()）
- **主要调用**：`dumps`、`encode`


<a id="fn-19"></a>
### `db_path`

- **定义**：`def db_path()`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:280`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L280)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `变量 candidate | join()`
- **作用**：函数 db path（主要调用 `join`、`isfile`、`listdir`、`endswith`；返回 变量 candidate/join()）
- **主要调用**：`join`、`isfile`、`listdir`、`endswith`、`AssertionError`
- **可能抛出**：`AssertionError`


<a id="fn-20"></a>
### `read_events`

- **定义**：`def read_events()`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:290`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L290)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：读取 events（主要调用 `connect`、`db_path`、`execute`、`close`；返回 list/生成器）
- **主要调用**：`connect`、`db_path`、`execute`、`close`、`loads`


<a id="fn-21"></a>
### `read_runs`

- **定义**：`def read_runs()`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:299`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L299)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `execute()`
- **作用**：读取 runs（主要调用 `connect`、`db_path`、`execute`、`close`；返回 execute()）
- **主要调用**：`connect`、`db_path`、`execute`、`close`


<a id="fn-22"></a>
### `read_stages`

- **定义**：`def read_stages()`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:307`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L307)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `execute()`
- **作用**：读取 stages（主要调用 `connect`、`db_path`、`execute`、`close`；返回 execute()）
- **主要调用**：`connect`、`db_path`、`execute`、`close`


<a id="fn-23"></a>
### `fresh_data`

- **定义**：`def fresh_data()`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:315`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L315)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 fresh data（主要调用 `rmtree`、`makedirs`、`clear`）
- **主要调用**：`rmtree`、`makedirs`、`clear`


<a id="fn-24"></a>
### `baseline_ok`

- **定义**：`def baseline_ok(project_dir, allow_dirty = False)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:322`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L322)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `project_dir` | — | — | 位置参数 | 是 | — |
  | `allow_dirty` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `SimpleNamespace()`
- **作用**：函数 baseline ok（主要调用 `len`、`read_runs`、`SimpleNamespace`；返回 SimpleNamespace()）
- **主要调用**：`len`、`read_runs`、`SimpleNamespace`


<a id="fn-25"></a>
### `baseline_dirty`

- **定义**：`def baseline_dirty(project_dir, allow_dirty = False)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:327`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L327)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `project_dir` | — | — | 位置参数 | 是 | — |
  | `allow_dirty` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 baseline dirty（主要调用 `len`、`read_runs`、`PlatformError`）
- **主要调用**：`len`、`read_runs`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-26"></a>
### `call`

- **定义**：`def call(pkg = PKG, **kw)`
- **定义位置**：`tests/probes/runner_m4_spotcheck.py:345`（[查看源码](../../../../../tests/probes/runner_m4_spotcheck.py#L345)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | `PKG` | 位置参数 | 否 | — |
  | `**kw` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `run_workflow()`
- **作用**：函数 call（主要调用 `run_workflow`；返回 run_workflow()）
- **主要调用**：`run_workflow`
