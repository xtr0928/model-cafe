# `tests/probes/gate_outbox_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/gate_outbox_spotcheck.py) · 行数 545 · 类 5 · 函数/方法 25

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/gate_outbox_spotcheck.py`
- **语言/类型**：python
- **行数**：545
- **模块用途**：主会话独立抽查：mustFix 门禁接线与 outbox（对着真实 server.py 跑）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
主会话独立抽查：mustFix 门禁接线与 outbox（对着真实 server.py 跑）。

不采信子代理自己的测试。全部只用标准库。
A 部分用桩会话跑真实示例包；B 部分起真实的 Model Cafe 服务端验 outbox。
```
</details>

## 依赖导入

`json`、`os`、`re`、`shutil`、`socket`、`sqlite3`、`subprocess`、`sys`、`tempfile`、`time`、`types`、`urllib.error`、`urllib.request`、`core.errors`、`core.events`、`runner`、`sync.outbox`、`sync.transport`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 22 |
| `PROFILES` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 31 |
| `PKG_GATE` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-review-fix')` | 32 |
| `PKG_NOGATE` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-then-review')` | 33 |
| `problems` | — | `[]` | 35 |
| `total` | — | `0` | 36 |
| `TMP` | — | `tempfile.mkdtemp(prefix='cafe-gate-spot-')` | 48 |
| `PROJECT` | — | `os.path.join(TMP, 'project')` | 49 |
| `DATA` | — | `os.path.join(TMP, 'data')` | 50 |
| `BINDING_PATH` | — | `os.path.join(TMP, 'platform.toml')` | 61 |
| `lines` | — | `['schema = 1', '', '[defaults]', 'timeout_s = 900', 'max_steps = 60', 'worktree_root = "~…` | 62 |
| `CONFIG` | — | `{'review': {'verdict': 'needs_revision', 'summary': '有问题', 'mustFix': [{'location': 'a',…` | 71 |
| `PROMPTS` | — | `[]` | 81 |
| `SESSIONS` | — | `[]` | 82 |
| `ORIG` | — | `{'baseline': R.gitops.ensure_baseline, 'binary': R._resolve_binary, 'session': R.AcpSessi…` | 177 |
| `result` | — | `call(PKG_GATE)` | 232 |
| `parsed` | — | `events_of('mustfix.parsed')` | 233 |
| `generated` | — | `events_of('mustfix.ids_generated')` | 234 |
| `ids` | — | `list(generated[0].get('generated') or []) if generated else []` | 237 |
| `fix_prompt` | — | `''` | 240 |
| `joined` | — | `'\\n'.join(PROMPTS)` | 245 |
| `run_json` | — | `json.load(open(result['run_json'], encoding='utf-8'))` | 255 |
| `sync_info` | — | `run_json.get('sync') or {}` | 256 |
| `raised` | — | `None` | 266 |
| `blocked` | — | `events_of('mustfix.gate.blocked')` | 272 |
| `stage_map` | — | `dict(stages)` | 280 |
| `raised` | — | `None` | 288 |
| `result` | — | `call(PKG_NOGATE)` | 301 |
| `SERVER_TMP` | — | `tempfile.mkdtemp(prefix='cafe-outbox-srv-')` | 320 |
| `PORT` | — | `free_port()` | 321 |
| `BASE` | — | `'http://127.0.0.1:%d' % PORT` | 322 |
| `proc` | — | `subprocess.Popen([sys.executable, os.path.join(ROOT, 'server.py'), '--port', str(PORT), '…` | 323 |
| `server_up` | — | `False` | 345 |
| `TOKEN` | — | `None` | 358 |
| `TASK_ID` | — | `None` | 359 |

## 类与继承

<a id="cls-0"></a>
### `FakeTurn`

- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:85`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L85)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/gate_outbox_spotcheck.py`](gate_outbox_spotcheck.py.md)
- **作用**：类 `FakeTurn`
- **类属性/常量**：`status` = `'completed'`、`text` = `'桩'`、`usage` = `{'size': 10, 'used': 1}`、`error` = `None`
- **方法**：无


<a id="cls-1"></a>
### `FakeSession`

- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:92`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L92)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/gate_outbox_spotcheck.py`](gate_outbox_spotcheck.py.md)
- **作用**：类 `FakeSession`
- **方法**（6）：`__init__`、`start`、`set_mode`、`prompt`、`close`、`frames_path`


<a id="cls-2"></a>
### `FakeArtifact`

- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:122`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L122)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/gate_outbox_spotcheck.py`](gate_outbox_spotcheck.py.md)
- **作用**：类 `FakeArtifact`
- **方法**（2）：`__init__`、`to_dict`


<a id="cls-3"></a>
### `FakeArtifactStore`

- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:136`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L136)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/gate_outbox_spotcheck.py`](gate_outbox_spotcheck.py.md)
- **作用**：类 `FakeArtifactStore`
- **方法**（4）：`__init__`、`stage_area`、`collect`、`read`


<a id="cls-4"></a>
### `Flaky`

- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:376`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L376)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/gate_outbox_spotcheck.py`](gate_outbox_spotcheck.py.md)
- **作用**：包一层真实传输：模拟「服务端已提交但客户端没收到响应」。
- **方法**（2）：`__init__`、`post`

<details><summary>docstring / 说明原文</summary>

```text
包一层真实传输：模拟「服务端已提交但客户端没收到响应」。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(cond, msg)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:39`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L39)）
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
### `FakeSession.__init__`

- **定义**：`def __init__(self, **kwargs)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:93`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L93)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeSession` 实例
- **主要调用**：`get`、`append`


<a id="fn-2"></a>
### `FakeSession.start`

- **定义**：`def start(self)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:102`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L102)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 start


<a id="fn-3"></a>
### `FakeSession.set_mode`

- **定义**：`def set_mode(self, mode_id)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:105`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L105)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 set mode（返回 dict）


<a id="fn-4"></a>
### `FakeSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:108`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L108)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `FakeTurn()`
- **作用**：方法 prompt（主要调用 `append`、`findall`、`list`、`fromkeys`；返回 FakeTurn()）
- **主要调用**：`append`、`findall`、`list`、`fromkeys`、`FakeTurn`


<a id="fn-5"></a>
### `FakeSession.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:115`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L115)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close


<a id="fn-6"></a>
### `FakeSession.frames_path`

- **定义**：`def frames_path(self)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:118`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L118)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：方法 frames path（主要调用 `join`；返回 join()）
- **主要调用**：`join`


<a id="fn-7"></a>
### `FakeArtifact.__init__`

- **定义**：`def __init__(self, name, kind, path, artifact_id)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:123`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L123)）
- **种类与所属**：方法，属于类 `FakeArtifact`（[FakeArtifact](gate_outbox_spotcheck.py.md#cls-2)）；类基类：`object`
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


<a id="fn-8"></a>
### `FakeArtifact.to_dict`

- **定义**：`def to_dict(self)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:131`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L131)）
- **种类与所属**：方法，属于类 `FakeArtifact`（[FakeArtifact](gate_outbox_spotcheck.py.md#cls-2)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 to dict（返回 dict）


<a id="fn-9"></a>
### `FakeArtifactStore.__init__`

- **定义**：`def __init__(self, data)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:137`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L137)）
- **种类与所属**：方法，属于类 `FakeArtifactStore`（[FakeArtifactStore](gate_outbox_spotcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeArtifactStore` 实例


<a id="fn-10"></a>
### `FakeArtifactStore.stage_area`

- **定义**：`def stage_area(self, attempt_id)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:141`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L141)）
- **种类与所属**：方法，属于类 `FakeArtifactStore`（[FakeArtifactStore](gate_outbox_spotcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：方法 stage area（主要调用 `join`、`str`、`makedirs`；返回 变量 path）
- **主要调用**：`join`、`str`、`makedirs`


<a id="fn-11"></a>
### `FakeArtifactStore.collect`

- **定义**：`def collect(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:146`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L146)）
- **种类与所属**：方法，属于类 `FakeArtifactStore`（[FakeArtifactStore](gate_outbox_spotcheck.py.md#cls-3)）；类基类：`object`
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


<a id="fn-12"></a>
### `FakeArtifactStore.read`

- **定义**：`def read(self, artifact_id)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:155`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L155)）
- **种类与所属**：方法，属于类 `FakeArtifactStore`（[FakeArtifactStore](gate_outbox_spotcheck.py.md#cls-3)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dumps() | encode()`
- **作用**：方法 read（主要调用 `dumps`、`list`、`get`、`len`；返回 dumps()/encode()）
- **主要调用**：`dumps`、`list`、`get`、`len`、`enumerate`、`append`、`encode`


<a id="fn-13"></a>
### `read_events`

- **定义**：`def read_events()`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:189`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L189)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：读取 events（主要调用 `connect`、`join`、`execute`、`close`；返回 list/生成器）
- **主要调用**：`connect`、`join`、`execute`、`close`、`loads`


<a id="fn-14"></a>
### `read_states`

- **定义**：`def read_states()`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:198`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L198)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：读取 states（主要调用 `connect`、`join`、`execute`、`close`；返回 tuple）
- **主要调用**：`connect`、`join`、`execute`、`close`


<a id="fn-15"></a>
### `fresh`

- **定义**：`def fresh()`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:208`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L208)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 fresh（主要调用 `rmtree`、`makedirs`）
- **主要调用**：`rmtree`、`makedirs`


<a id="fn-16"></a>
### `call`

- **定义**：`def call(pkg)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:215`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L215)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `run_workflow()`
- **作用**：函数 call（主要调用 `run_workflow`；返回 run_workflow()）
- **主要调用**：`run_workflow`


<a id="fn-17"></a>
### `events_of`

- **定义**：`def events_of(kind)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:222`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L222)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `kind` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 events of（主要调用 `read_events`；返回 list/生成器）
- **主要调用**：`read_events`


<a id="fn-18"></a>
### `free_port`

- **定义**：`def free_port()`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:314`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L314)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `表达式`
- **作用**：函数 free port（主要调用 `socket`、`bind`、`getsockname`；返回 表达式）
- **主要调用**：`socket`、`bind`、`getsockname`


<a id="fn-19"></a>
### `post`

- **定义**：`def post(path, payload)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:333`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L333)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 post（主要调用 `dumps`、`Request`、`urlopen`、`loads`；返回 tuple）
- **主要调用**：`dumps`、`Request`、`urlopen`、`loads`、`read`


<a id="fn-20"></a>
### `Flaky.__init__`

- **定义**：`def __init__(self, inner)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:379`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L379)）
- **种类与所属**：方法，属于类 `Flaky`（[Flaky](gate_outbox_spotcheck.py.md#cls-4)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `inner` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Flaky` 实例


<a id="fn-21"></a>
### `Flaky.post`

- **定义**：`def post(self, path, body)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:385`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L385)）
- **种类与所属**：方法，属于类 `Flaky`（[Flaky](gate_outbox_spotcheck.py.md#cls-4)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `body` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict | 变量 response`
- **作用**：方法 post（主要调用 `TransportError`、`post`、`TransportTimeout`；返回 dict/变量 response）
- **主要调用**：`TransportError`、`post`、`TransportTimeout`
- **可能抛出**：`TransportError`、`TransportTimeout`


<a id="fn-22"></a>
### `server_counts`

- **定义**：`def server_counts()`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:405`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L405)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 server counts（主要调用 `post`、`get`、`len`；返回 tuple）
- **主要调用**：`post`、`get`、`len`


<a id="fn-23"></a>
### `new_outbox`

- **定义**：`def new_outbox(mode)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:411`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L411)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 new outbox（主要调用 `mkdtemp`、`EventStore`、`Flaky`、`HttpTransport`；返回 tuple）
- **主要调用**：`mkdtemp`、`EventStore`、`Flaky`、`HttpTransport`、`Outbox`


<a id="fn-24"></a>
### `events_text`

- **定义**：`def events_text(store)`
- **定义位置**：`tests/probes/gate_outbox_spotcheck.py:420`（[查看源码](../../../../../tests/probes/gate_outbox_spotcheck.py#L420)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 events text（主要调用 `transaction`、`execute`、`fetchall`、`dumps`；返回 list/生成器）
- **主要调用**：`transaction`、`execute`、`fetchall`、`dumps`、`loads`
