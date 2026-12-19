# `tests/test_m3_state.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m3_state.py) · 行数 431 · 类 1 · 函数/方法 28

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m3_state.py`
- **语言/类型**：python
- **行数**：431
- **模块用途**：三层状态机验收测试（M3 契约第 5 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
三层状态机验收测试（M3 契约第 5 节）。

运行：python3 tests/test_m3_state.py

所有产物都落在临时目录，不往工作区里写运行产物。
```
</details>

## 依赖导入

`os`、`shutil`、`sys`、`tempfile`、`unittest`、`core.events`、`core.errors`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 16 |
| `RUN_ID` | — | `'run_0123456789ABCDEFGHJKMNPQ'` | 30 |
| `STAGE_ID` | — | `'stg_0123456789ABCDEFGHJKMNPQ'` | 31 |
| `ATTEMPT_ID` | — | `'att_0123456789ABCDEFGHJKMNPQ'` | 32 |

## 类与继承

<a id="cls-0"></a>
### `StateCase`

- **定义位置**：`tests/test_m3_state.py:35`（[查看源码](../../../../tests/test_m3_state.py#L35)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m3_state.py`](test_m3_state.py.md)
- **作用**：类 `StateCase`
- **方法**（26）：`setUp`、`tearDown`、`make_run`、`make_stage`、`make_attempt`、`test_create_run_stage_attempt`、`test_duplicate_create_raises`、`test_unknown_parent_raises`、`test_one_active_attempt_per_agent`、`test_run_main_path`、`test_run_failed_and_blocked_paths`、`test_stage_main_path`、`test_attempt_main_path`、`test_illegal_run_transition_raises`、`test_terminal_state_is_final`、`test_illegal_stage_transition_raises`、`test_illegal_attempt_transition_raises`、`test_unknown_state_raises`、`test_attempt_end_reason_rules`、`test_state_sets_are_complete`、`test_transaction_rolls_back_projection_when_append_fails`、`test_transaction_rolls_back_event_append`、`test_successful_transition_writes_event_and_projection`、`test_event_sequence_matches_projection`、`test_list_stages`、`test_retry_creates_new_attempt`


## 函数与方法

<a id="fn-0"></a>
### `StateCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m3_state.py:36`（[查看源码](../../../../tests/test_m3_state.py#L36)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`EventStore`、`StateStore`）
- **主要调用**：`mkdtemp`、`join`、`EventStore`、`StateStore`


<a id="fn-1"></a>
### `StateCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m3_state.py:42`（[查看源码](../../../../tests/test_m3_state.py#L42)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-2"></a>
### `StateCase.make_run`

- **定义**：`def make_run(self, run_id = RUN_ID)`
- **定义位置**：`tests/test_m3_state.py:49`（[查看源码](../../../../tests/test_m3_state.py#L49)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | `RUN_ID` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 run_id`
- **作用**：构造 run（主要调用 `create_run`；返回 变量 run_id）
- **主要调用**：`create_run`


<a id="fn-3"></a>
### `StateCase.make_stage`

- **定义**：`def make_stage(self, stage_id = STAGE_ID, run_id = RUN_ID)`
- **定义位置**：`tests/test_m3_state.py:59`（[查看源码](../../../../tests/test_m3_state.py#L59)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | `STAGE_ID` | 位置参数 | 否 | — |
  | `run_id` | — | `RUN_ID` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 stage_id`
- **作用**：构造 stage（主要调用 `create_stage`；返回 变量 stage_id）
- **主要调用**：`create_stage`


<a id="fn-4"></a>
### `StateCase.make_attempt`

- **定义**：`def make_attempt(self, attempt_id = ATTEMPT_ID, stage_id = STAGE_ID, agent_id = 'agent-a')`
- **定义位置**：`tests/test_m3_state.py:70`（[查看源码](../../../../tests/test_m3_state.py#L70)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | `ATTEMPT_ID` | 位置参数 | 否 | — |
  | `stage_id` | — | `STAGE_ID` | 位置参数 | 否 | — |
  | `agent_id` | — | `'agent-a'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 attempt_id`
- **作用**：构造 attempt（主要调用 `create_attempt`；返回 变量 attempt_id）
- **主要调用**：`create_attempt`


<a id="fn-5"></a>
### `StateCase.test_create_run_stage_attempt`

- **定义**：`def test_create_run_stage_attempt(self)`
- **定义位置**：`tests/test_m3_state.py:78`（[查看源码](../../../../tests/test_m3_state.py#L78)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：create run stage attempt；调用 make_run、make_stage、make_attempt
- **主要调用**：`make_run`、`make_stage`、`make_attempt`、`get_run`、`assertEqual`、`get_stage`、`get_attempt`、`assertIsNone`


<a id="fn-6"></a>
### `StateCase.test_duplicate_create_raises`

- **定义**：`def test_duplicate_create_raises(self)`
- **定义位置**：`tests/test_m3_state.py:102`（[查看源码](../../../../tests/test_m3_state.py#L102)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：duplicate create raises；调用 make_run、assertRaises、assertEqual
- **主要调用**：`make_run`、`assertRaises`、`assertEqual`、`get_run`、`make_stage`、`make_attempt`


<a id="fn-7"></a>
### `StateCase.test_unknown_parent_raises`

- **定义**：`def test_unknown_parent_raises(self)`
- **定义位置**：`tests/test_m3_state.py:118`（[查看源码](../../../../tests/test_m3_state.py#L118)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown parent raises；调用 assertRaises、create_stage、assertEqual
- **主要调用**：`assertRaises`、`create_stage`、`assertEqual`、`create_attempt`


<a id="fn-8"></a>
### `StateCase.test_one_active_attempt_per_agent`

- **定义**：`def test_one_active_attempt_per_agent(self)`
- **定义位置**：`tests/test_m3_state.py:135`（[查看源码](../../../../tests/test_m3_state.py#L135)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：one active attempt per agent；调用 make_run、make_stage、make_attempt
- **主要调用**：`make_run`、`make_stage`、`make_attempt`、`assertRaises`、`create_attempt`、`assertEqual`


<a id="fn-9"></a>
### `StateCase.test_run_main_path`

- **定义**：`def test_run_main_path(self)`
- **定义位置**：`tests/test_m3_state.py:147`（[查看源码](../../../../tests/test_m3_state.py#L147)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：run main path；调用 make_run、transition_run、assertEqual
- **主要调用**：`make_run`、`transition_run`、`assertEqual`、`get_run`


<a id="fn-10"></a>
### `StateCase.test_run_failed_and_blocked_paths`

- **定义**：`def test_run_failed_and_blocked_paths(self)`
- **定义位置**：`tests/test_m3_state.py:153`（[查看源码](../../../../tests/test_m3_state.py#L153)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：run failed and blocked paths；调用 make_run、transition_run、assertEqual
- **主要调用**：`make_run`、`transition_run`、`assertEqual`、`get_run`


<a id="fn-11"></a>
### `StateCase.test_stage_main_path`

- **定义**：`def test_stage_main_path(self)`
- **定义位置**：`tests/test_m3_state.py:164`（[查看源码](../../../../tests/test_m3_state.py#L164)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：stage main path；调用 make_run、make_stage、transition_stage
- **主要调用**：`make_run`、`make_stage`、`transition_stage`、`assertEqual`、`get_stage`


<a id="fn-12"></a>
### `StateCase.test_attempt_main_path`

- **定义**：`def test_attempt_main_path(self)`
- **定义位置**：`tests/test_m3_state.py:171`（[查看源码](../../../../tests/test_m3_state.py#L171)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：attempt main path；调用 make_run、make_stage、make_attempt
- **主要调用**：`make_run`、`make_stage`、`make_attempt`、`transition_attempt`、`get_attempt`、`assertEqual`


<a id="fn-13"></a>
### `StateCase.test_illegal_run_transition_raises`

- **定义**：`def test_illegal_run_transition_raises(self)`
- **定义位置**：`tests/test_m3_state.py:184`（[查看源码](../../../../tests/test_m3_state.py#L184)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：illegal run transition raises；调用 make_run、assertRaises、transition_run
- **主要调用**：`make_run`、`assertRaises`、`transition_run`、`assertEqual`、`get_run`


<a id="fn-14"></a>
### `StateCase.test_terminal_state_is_final`

- **定义**：`def test_terminal_state_is_final(self)`
- **定义位置**：`tests/test_m3_state.py:192`（[查看源码](../../../../tests/test_m3_state.py#L192)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：terminal state is final；调用 make_run、transition_run、assertRaises
- **主要调用**：`make_run`、`transition_run`、`assertRaises`、`assertEqual`、`get_run`


<a id="fn-15"></a>
### `StateCase.test_illegal_stage_transition_raises`

- **定义**：`def test_illegal_stage_transition_raises(self)`
- **定义位置**：`tests/test_m3_state.py:199`（[查看源码](../../../../tests/test_m3_state.py#L199)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：illegal stage transition raises；调用 make_run、make_stage、assertRaises
- **主要调用**：`make_run`、`make_stage`、`assertRaises`、`transition_stage`、`assertEqual`、`get_stage`


<a id="fn-16"></a>
### `StateCase.test_illegal_attempt_transition_raises`

- **定义**：`def test_illegal_attempt_transition_raises(self)`
- **定义位置**：`tests/test_m3_state.py:207`（[查看源码](../../../../tests/test_m3_state.py#L207)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：illegal attempt transition raises；调用 make_run、make_stage、make_attempt
- **主要调用**：`make_run`、`make_stage`、`make_attempt`、`assertRaises`、`transition_attempt`、`assertEqual`、`get_attempt`


<a id="fn-17"></a>
### `StateCase.test_unknown_state_raises`

- **定义**：`def test_unknown_state_raises(self)`
- **定义位置**：`tests/test_m3_state.py:216`（[查看源码](../../../../tests/test_m3_state.py#L216)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown state raises；调用 make_run、assertRaises、transition_run
- **主要调用**：`make_run`、`assertRaises`、`transition_run`


<a id="fn-18"></a>
### `StateCase.test_attempt_end_reason_rules`

- **定义**：`def test_attempt_end_reason_rules(self)`
- **定义位置**：`tests/test_m3_state.py:221`（[查看源码](../../../../tests/test_m3_state.py#L221)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：attempt end reason rules；调用 make_run、make_stage、make_attempt
- **主要调用**：`make_run`、`make_stage`、`make_attempt`、`transition_attempt`、`assertRaises`、`assertEqual`、`get_attempt`


<a id="fn-19"></a>
### `StateCase.test_state_sets_are_complete`

- **定义**：`def test_state_sets_are_complete(self)`
- **定义位置**：`tests/test_m3_state.py:238`（[查看源码](../../../../tests/test_m3_state.py#L238)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：state sets are complete；调用 assertEqual、set
- **主要调用**：`assertEqual`、`set`


<a id="fn-20"></a>
### `StateCase.test_transaction_rolls_back_projection_when_append_fails`

- **定义**：`def test_transaction_rolls_back_projection_when_append_fails(self)`
- **定义位置**：`tests/test_m3_state.py:291`（[查看源码](../../../../tests/test_m3_state.py#L291)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：transaction rolls back projection when append fails；调用 make_run、get_run、len
- **主要调用**：`make_run`、`get_run`、`len`、`read_run`、`assertRaises`、`transition_run`、`assertEqual`


<a id="fn-21"></a>
### `StateCase.test_transaction_rolls_back_projection_when_append_fails.<locals>.boom`

- **定义**：`def boom(value)`
- **定义位置**：`tests/test_m3_state.py:298`（[查看源码](../../../../tests/test_m3_state.py#L298)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `RuntimeError`）
- **主要调用**：`RuntimeError`
- **可能抛出**：`RuntimeError`


<a id="fn-22"></a>
### `StateCase.test_transaction_rolls_back_event_append`

- **定义**：`def test_transaction_rolls_back_event_append(self)`
- **定义位置**：`tests/test_m3_state.py:313`（[查看源码](../../../../tests/test_m3_state.py#L313)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：事务里 append 抛错时，同事务里已写入的事件也要回滚掉。
- **主要调用**：`make_run`、`assertRaises`、`transaction`、`execute`、`append`、`assertEqual`、`get_run`、`len`、`read_run`

<details><summary>docstring / 说明原文</summary>

```text
事务里 append 抛错时，同事务里已写入的事件也要回滚掉。
```
</details>


<a id="fn-23"></a>
### `StateCase.test_transaction_rolls_back_event_append.<locals>.maybe_boom`

- **定义**：`def maybe_boom(value)`
- **定义位置**：`tests/test_m3_state.py:319`（[查看源码](../../../../tests/test_m3_state.py#L319)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `original()`
- **作用**：函数 maybe boom（主要调用 `RuntimeError`、`original`；返回 original()）
- **主要调用**：`RuntimeError`、`original`
- **可能抛出**：`RuntimeError`


<a id="fn-24"></a>
### `StateCase.test_successful_transition_writes_event_and_projection`

- **定义**：`def test_successful_transition_writes_event_and_projection(self)`
- **定义位置**：`tests/test_m3_state.py:341`（[查看源码](../../../../tests/test_m3_state.py#L341)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：successful transition writes event and projection；调用 make_run、transition_run、read_run
- **主要调用**：`make_run`、`transition_run`、`read_run`、`assertEqual`、`len`、`get_run`


<a id="fn-25"></a>
### `StateCase.test_event_sequence_matches_projection`

- **定义**：`def test_event_sequence_matches_projection(self)`
- **定义位置**：`tests/test_m3_state.py:355`（[查看源码](../../../../tests/test_m3_state.py#L355)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：event sequence matches projection；调用 make_run、make_stage、make_attempt
- **主要调用**：`make_run`、`make_stage`、`make_attempt`、`transition_run`、`transition_stage`、`transition_attempt`、`read_run`、`setdefault`、`get`、`assertEqual`、`get_run`、`get_stage`


<a id="fn-26"></a>
### `StateCase.test_list_stages`

- **定义**：`def test_list_stages(self)`
- **定义位置**：`tests/test_m3_state.py:398`（[查看源码](../../../../tests/test_m3_state.py#L398)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：list stages；调用 make_run、make_stage、create_stage
- **主要调用**：`make_run`、`make_stage`、`create_stage`、`list_stages`、`assertEqual`、`len`


<a id="fn-27"></a>
### `StateCase.test_retry_creates_new_attempt`

- **定义**：`def test_retry_creates_new_attempt(self)`
- **定义位置**：`tests/test_m3_state.py:414`（[查看源码](../../../../tests/test_m3_state.py#L414)）
- **种类与所属**：方法，属于类 `StateCase`（[StateCase](test_m3_state.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：retry creates new attempt；调用 make_run、make_stage、make_attempt
- **主要调用**：`make_run`、`make_stage`、`make_attempt`、`transition_attempt`、`create_attempt`、`list_attempts`、`assertEqual`、`len`
