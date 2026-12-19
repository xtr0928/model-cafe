# `tests/test_m6_guidance.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m6_guidance.py) · 行数 324 · 类 7 · 函数/方法 26

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m6_guidance.py`
- **语言/类型**：python
- **行数**：324
- **模块用途**：M6-T3 派发三档（queue 档）：人类指导的排队、注入与过期。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M6-T3 派发三档（queue 档）：人类指导的排队、注入与过期。

运行：python3 tests/test_m6_guidance.py
不开真实 harness；产物全落临时目录。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`sys`、`tempfile`、`unittest`、`pathlib`、`assistant`、`control`、`control.revision`、`control.service`、`core.errors`、`core.events`、`runner.state`、`share.export`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 19 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 20 |
| `GUIDANCE_EVENTS` | — | `{'agent.guidance.queued', 'agent.guidance.injected', 'agent.guidance.rejected'}` | 35 |

## 类与继承

<a id="cls-0"></a>
### `CommandTableCase`

- **定义位置**：`tests/test_m6_guidance.py:61`（[查看源码](../../../../tests/test_m6_guidance.py#L61)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_guidance.py`](test_m6_guidance.py.md)
- **作用**：类 `CommandTableCase`
- **方法**（2）：`test_guidance_is_L2_and_cancel_still_refused`、`test_allowed_params_and_target_kind`


<a id="cls-1"></a>
### `ValidationCase`

- **定义位置**：`tests/test_m6_guidance.py:73`（[查看源码](../../../../tests/test_m6_guidance.py#L73)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_guidance.py`](test_m6_guidance.py.md)
- **作用**：类 `ValidationCase`
- **方法**（8）：`setUp`、`tearDown`、`propose_with`、`test_text_too_long_is_invalid_params`、`test_text_at_limit_is_accepted`、`test_empty_text_is_invalid_params`、`test_unknown_param_is_invalid_params`、`test_cancel_still_not_implemented`


<a id="cls-2"></a>
### `StoreCase`

- **定义位置**：`tests/test_m6_guidance.py:118`（[查看源码](../../../../tests/test_m6_guidance.py#L118)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_guidance.py`](test_m6_guidance.py.md)
- **作用**：类 `StoreCase`
- **方法**（4）：`setUp`、`tearDown`、`test_queue_pending_inject_reject_lifecycle`、`test_text_is_redacted_before_storing`


<a id="cls-3"></a>
### `ServiceFlowCase`

- **定义位置**：`tests/test_m6_guidance.py:172`（[查看源码](../../../../tests/test_m6_guidance.py#L172)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_guidance.py`](test_m6_guidance.py.md)
- **作用**：类 `ServiceFlowCase`
- **方法**（4）：`setUp`、`tearDown`、`approval_id_for`、`test_approve_then_execute_queues_guidance`


<a id="cls-4"></a>
### `RunnerInjectionCase`

- **定义位置**：`tests/test_m6_guidance.py:222`（[查看源码](../../../../tests/test_m6_guidance.py#L222)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m6_guidance.py`](test_m6_guidance.py.md)
- **作用**：用 runner 的接线单测基座：两阶段桩工作流 + 假会话。
- **方法**（2）：`test_guidance_goes_into_next_stage_not_current`、`test_leftover_guidance_expires_when_run_ends`

<details><summary>docstring / 说明原文</summary>

```text
用 runner 的接线单测基座：两阶段桩工作流 + 假会话。
```
</details>


<a id="cls-5"></a>
### `RunnerInjectionCase.test_guidance_goes_into_next_stage_not_current.<locals>.Guiding`

- **定义位置**：`tests/test_m6_guidance.py:240`（[查看源码](../../../../tests/test_m6_guidance.py#L240)）
- **继承自**：`wiring.FakeSession`（[FakeSession](probes/gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_guidance.py`](test_m6_guidance.py.md)
- **作用**：类 `RunnerInjectionCase.test_guidance_goes_into_next_stage_not_current.<locals>.Guiding`
- **方法**（1）：`prompt`


<a id="cls-6"></a>
### `RunnerInjectionCase.test_leftover_guidance_expires_when_run_ends.<locals>.QueueOnly`

- **定义位置**：`tests/test_m6_guidance.py:286`（[查看源码](../../../../tests/test_m6_guidance.py#L286)）
- **继承自**：`wiring.FakeSession`（[FakeSession](probes/gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/test_m6_guidance.py`](test_m6_guidance.py.md)
- **作用**：类 `RunnerInjectionCase.test_leftover_guidance_expires_when_run_ends.<locals>.QueueOnly`
- **方法**（1）：`prompt`


## 函数与方法

<a id="fn-0"></a>
### `make_plane`

- **定义**：`def make_plane(tmp)`
- **定义位置**：`tests/test_m6_guidance.py:40`（[查看源码](../../../../tests/test_m6_guidance.py#L40)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：构造 plane（主要调用 `join`、`EventStore`、`StateStore`、`ControlPlane`；返回 tuple）
- **主要调用**：`join`、`EventStore`、`StateStore`、`ControlPlane`


<a id="fn-1"></a>
### `make_request`

- **定义**：`def make_request(command_id, *, params, run_id = 'run_probe', requester = None)`
- **定义位置**：`tests/test_m6_guidance.py:48`（[查看源码](../../../../tests/test_m6_guidance.py#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `params` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | `'run_probe'` | 仅关键字参数 | 否 | — |
  | `requester` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：构造 request（返回 dict）


<a id="fn-2"></a>
### `CommandTableCase.test_guidance_is_L2_and_cancel_still_refused`

- **定义**：`def test_guidance_is_L2_and_cancel_still_refused(self)`
- **定义位置**：`tests/test_m6_guidance.py:62`（[查看源码](../../../../tests/test_m6_guidance.py#L62)）
- **种类与所属**：方法，属于类 `CommandTableCase`（[CommandTableCase](test_m6_guidance.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：guidance is L2 and cancel still refused；调用 assertEqual、get、assertNotIn
- **主要调用**：`assertEqual`、`get`、`assertNotIn`、`assertIn`


<a id="fn-3"></a>
### `CommandTableCase.test_allowed_params_and_target_kind`

- **定义**：`def test_allowed_params_and_target_kind(self)`
- **定义位置**：`tests/test_m6_guidance.py:67`（[查看源码](../../../../tests/test_m6_guidance.py#L67)）
- **种类与所属**：方法，属于类 `CommandTableCase`（[CommandTableCase](test_m6_guidance.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：allowed params and target kind；调用 assertEqual
- **主要调用**：`assertEqual`


<a id="fn-4"></a>
### `ValidationCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_guidance.py:74`（[查看源码](../../../../tests/test_m6_guidance.py#L74)）
- **种类与所属**：方法，属于类 `ValidationCase`（[ValidationCase](test_m6_guidance.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_plane`）
- **主要调用**：`mkdtemp`、`make_plane`


<a id="fn-5"></a>
### `ValidationCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_guidance.py:78`（[查看源码](../../../../tests/test_m6_guidance.py#L78)）
- **种类与所属**：方法，属于类 `ValidationCase`（[ValidationCase](test_m6_guidance.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-6"></a>
### `ValidationCase.propose_with`

- **定义**：`def propose_with(self, command_id, params)`
- **定义位置**：`tests/test_m6_guidance.py:82`（[查看源码](../../../../tests/test_m6_guidance.py#L82)）
- **种类与所属**：方法，属于类 `ValidationCase`（[ValidationCase](test_m6_guidance.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `propose()`
- **作用**：提议 with（主要调用 `propose`、`make_request`；返回 propose()）
- **主要调用**：`propose`、`make_request`


<a id="fn-7"></a>
### `ValidationCase.test_text_too_long_is_invalid_params`

- **定义**：`def test_text_too_long_is_invalid_params(self)`
- **定义位置**：`tests/test_m6_guidance.py:85`（[查看源码](../../../../tests/test_m6_guidance.py#L85)）
- **种类与所属**：方法，属于类 `ValidationCase`（[ValidationCase](test_m6_guidance.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：text too long is invalid params；调用 propose_with、assertEqual
- **主要调用**：`propose_with`、`assertEqual`


<a id="fn-8"></a>
### `ValidationCase.test_text_at_limit_is_accepted`

- **定义**：`def test_text_at_limit_is_accepted(self)`
- **定义位置**：`tests/test_m6_guidance.py:90`（[查看源码](../../../../tests/test_m6_guidance.py#L90)）
- **种类与所属**：方法，属于类 `ValidationCase`（[ValidationCase](test_m6_guidance.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：text at limit is accepted；调用 propose_with、assertEqual
- **主要调用**：`propose_with`、`assertEqual`


<a id="fn-9"></a>
### `ValidationCase.test_empty_text_is_invalid_params`

- **定义**：`def test_empty_text_is_invalid_params(self)`
- **定义位置**：`tests/test_m6_guidance.py:94`（[查看源码](../../../../tests/test_m6_guidance.py#L94)）
- **种类与所属**：方法，属于类 `ValidationCase`（[ValidationCase](test_m6_guidance.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：empty text is invalid params；调用 enumerate、propose_with、assertEqual
- **主要调用**：`enumerate`、`propose_with`、`assertEqual`


<a id="fn-10"></a>
### `ValidationCase.test_unknown_param_is_invalid_params`

- **定义**：`def test_unknown_param_is_invalid_params(self)`
- **定义位置**：`tests/test_m6_guidance.py:100`（[查看源码](../../../../tests/test_m6_guidance.py#L100)）
- **种类与所属**：方法，属于类 `ValidationCase`（[ValidationCase](test_m6_guidance.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown param is invalid params；调用 propose_with、assertEqual
- **主要调用**：`propose_with`、`assertEqual`


<a id="fn-11"></a>
### `ValidationCase.test_cancel_still_not_implemented`

- **定义**：`def test_cancel_still_not_implemented(self)`
- **定义位置**：`tests/test_m6_guidance.py:105`（[查看源码](../../../../tests/test_m6_guidance.py#L105)）
- **种类与所属**：方法，属于类 `ValidationCase`（[ValidationCase](test_m6_guidance.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：cancel still not implemented；调用 propose、assertEqual
- **主要调用**：`propose`、`assertEqual`


<a id="fn-12"></a>
### `StoreCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_guidance.py:119`（[查看源码](../../../../tests/test_m6_guidance.py#L119)）
- **种类与所属**：方法，属于类 `StoreCase`（[StoreCase](test_m6_guidance.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`EventStore`、`join`、`StateStore`）
- **主要调用**：`mkdtemp`、`EventStore`、`join`、`StateStore`


<a id="fn-13"></a>
### `StoreCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_guidance.py:124`（[查看源码](../../../../tests/test_m6_guidance.py#L124)）
- **种类与所属**：方法，属于类 `StoreCase`（[StoreCase](test_m6_guidance.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-14"></a>
### `StoreCase.test_queue_pending_inject_reject_lifecycle`

- **定义**：`def test_queue_pending_inject_reject_lifecycle(self)`
- **定义位置**：`tests/test_m6_guidance.py:128`（[查看源码](../../../../tests/test_m6_guidance.py#L128)）
- **种类与所属**：方法，属于类 `StoreCase`（[StoreCase](test_m6_guidance.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：queue pending inject reject lifecycle；调用 ensure_table、queue、assertEqual
- **主要调用**：`ensure_table`、`queue`、`assertEqual`、`pending_for_run`、`read`、`len`、`assertNotIn`、`dumps`、`mark_injected`、`reject_pending`、`assertIn`


<a id="fn-15"></a>
### `StoreCase.test_text_is_redacted_before_storing`

- **定义**：`def test_text_is_redacted_before_storing(self)`
- **定义位置**：`tests/test_m6_guidance.py:158`（[查看源码](../../../../tests/test_m6_guidance.py#L158)）
- **种类与所属**：方法，属于类 `StoreCase`（[StoreCase](test_m6_guidance.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：text is redacted before storing；调用 queue、assertNotIn、read
- **主要调用**：`queue`、`assertNotIn`、`read`、`dumps`、`execute`


<a id="fn-16"></a>
### `ServiceFlowCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m6_guidance.py:173`（[查看源码](../../../../tests/test_m6_guidance.py#L173)）
- **种类与所属**：方法，属于类 `ServiceFlowCase`（[ServiceFlowCase](test_m6_guidance.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_plane`、`create_run`）
- **主要调用**：`mkdtemp`、`make_plane`、`create_run`


<a id="fn-17"></a>
### `ServiceFlowCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m6_guidance.py:182`（[查看源码](../../../../tests/test_m6_guidance.py#L182)）
- **种类与所属**：方法，属于类 `ServiceFlowCase`（[ServiceFlowCase](test_m6_guidance.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-18"></a>
### `ServiceFlowCase.approval_id_for`

- **定义**：`def approval_id_for(self, command_id)`
- **定义位置**：`tests/test_m6_guidance.py:186`（[查看源码](../../../../tests/test_m6_guidance.py#L186)）
- **种类与所属**：方法，属于类 `ServiceFlowCase`（[ServiceFlowCase](test_m6_guidance.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式|None`
- **作用**：方法 approval id for（主要调用 `execute`；返回 表达式|None）
- **主要调用**：`execute`


<a id="fn-19"></a>
### `ServiceFlowCase.test_approve_then_execute_queues_guidance`

- **定义**：`def test_approve_then_execute_queues_guidance(self)`
- **定义位置**：`tests/test_m6_guidance.py:193`（[查看源码](../../../../tests/test_m6_guidance.py#L193)）
- **种类与所属**：方法，属于类 `ServiceFlowCase`（[ServiceFlowCase](test_m6_guidance.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：approve then execute queues guidance；调用 RevisionReader、make_request、propose
- **主要调用**：`RevisionReader`、`make_request`、`propose`、`assertEqual`、`execute`、`approval_id_for`、`assertIsNotNone`、`approve`、`assertTrue`、`get`、`len`、`read`


<a id="fn-20"></a>
### `RunnerInjectionCase.test_guidance_goes_into_next_stage_not_current`

- **定义**：`def test_guidance_goes_into_next_stage_not_current(self)`
- **定义位置**：`tests/test_m6_guidance.py:225`（[查看源码](../../../../tests/test_m6_guidance.py#L225)）
- **种类与所属**：方法，属于类 `RunnerInjectionCase`（[RunnerInjectionCase](test_m6_guidance.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：guidance goes into next stage not current；调用 mkdtemp、WiringTestBase、setUp
- **主要调用**：`mkdtemp`、`WiringTestBase`、`setUp`、`_Node`、`_patch`、`run_workflow`、`only_run_id`、`events`、`assertEqual`、`len`、`assertNotIn`、`get`


<a id="fn-21"></a>
### `RunnerInjectionCase.test_guidance_goes_into_next_stage_not_current.<locals>.Guiding.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m6_guidance.py:241`（[查看源码](../../../../tests/test_m6_guidance.py#L241)）
- **种类与所属**：方法，属于类 `RunnerInjectionCase.test_guidance_goes_into_next_stage_not_current.<locals>.Guiding`（[RunnerInjectionCase.test_guidance_goes_into_next_stage_not_current.<locals>.Guiding](test_m6_guidance.py.md#cls-5)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Turn()`
- **作用**：方法 prompt（主要调用 `append`、`len`、`queue`、`_Turn`；返回 _Turn()）
- **主要调用**：`append`、`len`、`queue`、`_Turn`


<a id="fn-22"></a>
### `RunnerInjectionCase.test_leftover_guidance_expires_when_run_ends`

- **定义**：`def test_leftover_guidance_expires_when_run_ends(self)`
- **定义位置**：`tests/test_m6_guidance.py:276`（[查看源码](../../../../tests/test_m6_guidance.py#L276)）
- **种类与所属**：方法，属于类 `RunnerInjectionCase`（[RunnerInjectionCase](test_m6_guidance.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：leftover guidance expires when run ends；调用 WiringTestBase、setUp、_patch
- **主要调用**：`WiringTestBase`、`setUp`、`_patch`、`run_workflow`、`only_run_id`、`events`、`assertIn`、`assertEqual`、`len`、`_sqlite3_connect`、`execute`、`close`


<a id="fn-23"></a>
### `RunnerInjectionCase.test_leftover_guidance_expires_when_run_ends.<locals>.QueueOnly.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m6_guidance.py:287`（[查看源码](../../../../tests/test_m6_guidance.py#L287)）
- **种类与所属**：方法，属于类 `RunnerInjectionCase.test_leftover_guidance_expires_when_run_ends.<locals>.QueueOnly`（[RunnerInjectionCase.test_leftover_guidance_expires_when_run_ends.<locals>.QueueOnly](test_m6_guidance.py.md#cls-6)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Turn()`
- **作用**：方法 prompt（主要调用 `queue`、`_Turn`；返回 _Turn()）
- **主要调用**：`queue`、`_Turn`


<a id="fn-24"></a>
### `_sqlite3_connect`

- **定义**：`def _sqlite3_connect(data_dir)`
- **定义位置**：`tests/test_m6_guidance.py:314`（[查看源码](../../../../tests/test_m6_guidance.py#L314)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `connect()`
- **作用**：内部辅助 sqlite3 connect（主要调用 `connect`、`str`、`Path`；返回 connect()）
- **主要调用**：`connect`、`str`、`Path`


<a id="fn-25"></a>
### `self_store_rows`

- **定义**：`def self_store_rows(base, run_id)`
- **定义位置**：`tests/test_m6_guidance.py:319`（[查看源码](../../../../tests/test_m6_guidance.py#L319)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `base` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 self store rows
