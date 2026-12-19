# `tests/test_m7_usage.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m7_usage.py) · 行数 253 · 类 3 · 函数/方法 19

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m7_usage.py`
- **语言/类型**：python
- **行数**：253
- **模块用途**：M7-T4 归因与统计的测试。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T4 归因与统计的测试。

运行：python3 tests/test_m7_usage.py
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`shutil`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.errors`、`core.events`、`providers.usage`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 19 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 20 |

## 类与继承

<a id="cls-0"></a>
### `AggregateCase`

- **定义位置**：`tests/test_m7_usage.py:53`（[查看源码](../../../../tests/test_m7_usage.py#L53)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_usage.py`](test_m7_usage.py.md)
- **作用**：类 `AggregateCase`
- **方法**（9）：`test_two_harness_triples_are_two_groups`、`test_same_harness_different_model_is_two_groups`、`test_missing_usage_is_unknown_string_not_zero`、`test_partial_usage_marks_partial`、`test_usage_is_summed_when_all_present`、`test_failed_attempt_counted_as_failed_not_succeeded`、`test_unknown_identity_is_not_dropped`、`test_order_is_stable_under_shuffle`、`test_model_prefers_applied_and_counts_mismatch`


<a id="cls-1"></a>
### `DbCase`

- **定义位置**：`tests/test_m7_usage.py:165`（[查看源码](../../../../tests/test_m7_usage.py#L165)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_usage.py`](test_m7_usage.py.md)
- **作用**：类 `DbCase`
- **方法**（5）：`setUp`、`tearDown`、`test_aggregate_and_readonly`、`test_missing_db_raises_precondition`、`test_db_without_events_table_raises`


<a id="cls-2"></a>
### `ResultAccountCase`

- **定义位置**：`tests/test_m7_usage.py:206`（[查看源码](../../../../tests/test_m7_usage.py#L206)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_usage.py`](test_m7_usage.py.md)
- **作用**：类 `ResultAccountCase`
- **方法**（1）：`test_result_json_has_account_and_no_secret`


## 函数与方法

<a id="fn-0"></a>
### `ev`

- **定义**：`def ev(etype, attempt_id, payload)`
- **定义位置**：`tests/test_m7_usage.py:31`（[查看源码](../../../../tests/test_m7_usage.py#L31)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `etype` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 ev（返回 dict）


<a id="fn-1"></a>
### `dispatch`

- **定义**：`def dispatch(attempt_id, harness, provider, model, applied = None)`
- **定义位置**：`tests/test_m7_usage.py:35`（[查看源码](../../../../tests/test_m7_usage.py#L35)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `attempt_id` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `model` | — | — | 位置参数 | 是 | — |
  | `applied` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `ev()`
- **作用**：函数 dispatch（主要调用 `ev`；返回 ev()）
- **主要调用**：`ev`


<a id="fn-2"></a>
### `result_written`

- **定义**：`def result_written(attempt_id, *, applied = None, status = 'succeeded', usage = None)`
- **定义位置**：`tests/test_m7_usage.py:42`（[查看源码](../../../../tests/test_m7_usage.py#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `attempt_id` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `applied` | — | `None` | 仅关键字参数 | 否 | — |
  | `status` | — | `'succeeded'` | 仅关键字参数 | 否 | — |
  | `usage` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `ev()`
- **作用**：函数 result written（主要调用 `ev`；返回 ev()）
- **主要调用**：`ev`


<a id="fn-3"></a>
### `ended`

- **定义**：`def ended(attempt_id, end_reason = 'completed')`
- **定义位置**：`tests/test_m7_usage.py:49`（[查看源码](../../../../tests/test_m7_usage.py#L49)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `attempt_id` | — | — | 位置参数 | 是 | — |
  | `end_reason` | — | `'completed'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `ev()`
- **作用**：函数 ended（主要调用 `ev`；返回 ev()）
- **主要调用**：`ev`


<a id="fn-4"></a>
### `AggregateCase.test_two_harness_triples_are_two_groups`

- **定义**：`def test_two_harness_triples_are_two_groups(self)`
- **定义位置**：`tests/test_m7_usage.py:54`（[查看源码](../../../../tests/test_m7_usage.py#L54)）
- **种类与所属**：方法，属于类 `AggregateCase`（[AggregateCase](test_m7_usage.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：two harness triples are two groups；调用 dispatch、result_written、ended
- **主要调用**：`dispatch`、`result_written`、`ended`、`aggregate`、`assertEqual`、`len`、`assertTrue`、`all`、`set`


<a id="fn-5"></a>
### `AggregateCase.test_same_harness_different_model_is_two_groups`

- **定义**：`def test_same_harness_different_model_is_two_groups(self)`
- **定义位置**：`tests/test_m7_usage.py:69`（[查看源码](../../../../tests/test_m7_usage.py#L69)）
- **种类与所属**：方法，属于类 `AggregateCase`（[AggregateCase](test_m7_usage.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：same harness different model is two groups；调用 dispatch、result_written、aggregate
- **主要调用**：`dispatch`、`result_written`、`aggregate`、`assertEqual`、`len`


<a id="fn-6"></a>
### `AggregateCase.test_missing_usage_is_unknown_string_not_zero`

- **定义**：`def test_missing_usage_is_unknown_string_not_zero(self)`
- **定义位置**：`tests/test_m7_usage.py:81`（[查看源码](../../../../tests/test_m7_usage.py#L81)）
- **种类与所属**：方法，属于类 `AggregateCase`（[AggregateCase](test_m7_usage.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing usage is unknown string not zero；调用 dispatch、result_written、aggregate
- **主要调用**：`dispatch`、`result_written`、`aggregate`、`assertEqual`、`assertNotEqual`、`assertIsNotNone`


<a id="fn-7"></a>
### `AggregateCase.test_partial_usage_marks_partial`

- **定义**：`def test_partial_usage_marks_partial(self)`
- **定义位置**：`tests/test_m7_usage.py:91`（[查看源码](../../../../tests/test_m7_usage.py#L91)）
- **种类与所属**：方法，属于类 `AggregateCase`（[AggregateCase](test_m7_usage.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：partial usage marks partial；调用 dispatch、result_written、aggregate
- **主要调用**：`dispatch`、`result_written`、`aggregate`、`assertEqual`、`len`、`assertTrue`


<a id="fn-8"></a>
### `AggregateCase.test_usage_is_summed_when_all_present`

- **定义**：`def test_usage_is_summed_when_all_present(self)`
- **定义位置**：`tests/test_m7_usage.py:103`（[查看源码](../../../../tests/test_m7_usage.py#L103)）
- **种类与所属**：方法，属于类 `AggregateCase`（[AggregateCase](test_m7_usage.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：usage is summed when all present；调用 dispatch、result_written、aggregate
- **主要调用**：`dispatch`、`result_written`、`aggregate`、`assertEqual`、`assertFalse`


<a id="fn-9"></a>
### `AggregateCase.test_failed_attempt_counted_as_failed_not_succeeded`

- **定义**：`def test_failed_attempt_counted_as_failed_not_succeeded(self)`
- **定义位置**：`tests/test_m7_usage.py:114`（[查看源码](../../../../tests/test_m7_usage.py#L114)）
- **种类与所属**：方法，属于类 `AggregateCase`（[AggregateCase](test_m7_usage.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：failed attempt counted as failed not succeeded；调用 dispatch、result_written、ended
- **主要调用**：`dispatch`、`result_written`、`ended`、`ev`、`aggregate`、`assertEqual`


<a id="fn-10"></a>
### `AggregateCase.test_unknown_identity_is_not_dropped`

- **定义**：`def test_unknown_identity_is_not_dropped(self)`
- **定义位置**：`tests/test_m7_usage.py:128`（[查看源码](../../../../tests/test_m7_usage.py#L128)）
- **种类与所属**：方法，属于类 `AggregateCase`（[AggregateCase](test_m7_usage.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown identity is not dropped；调用 ev、aggregate、assertEqual
- **主要调用**：`ev`、`aggregate`、`assertEqual`、`len`


<a id="fn-11"></a>
### `AggregateCase.test_order_is_stable_under_shuffle`

- **定义**：`def test_order_is_stable_under_shuffle(self)`
- **定义位置**：`tests/test_m7_usage.py:136`（[查看源码](../../../../tests/test_m7_usage.py#L136)）
- **种类与所属**：方法，属于类 `AggregateCase`（[AggregateCase](test_m7_usage.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：order is stable under shuffle；调用 dispatch、result_written、aggregate
- **主要调用**：`dispatch`、`result_written`、`aggregate`、`list`、`reversed`、`assertEqual`


<a id="fn-12"></a>
### `AggregateCase.test_model_prefers_applied_and_counts_mismatch`

- **定义**：`def test_model_prefers_applied_and_counts_mismatch(self)`
- **定义位置**：`tests/test_m7_usage.py:151`（[查看源码](../../../../tests/test_m7_usage.py#L151)）
- **种类与所属**：方法，属于类 `AggregateCase`（[AggregateCase](test_m7_usage.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：model prefers applied and counts mismatch；调用 dispatch、result_written、aggregate
- **主要调用**：`dispatch`、`result_written`、`aggregate`、`assertEqual`、`len`


<a id="fn-13"></a>
### `DbCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m7_usage.py:166`（[查看源码](../../../../tests/test_m7_usage.py#L166)）
- **种类与所属**：方法，属于类 `DbCase`（[DbCase](test_m7_usage.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `Path`、`mkdtemp`、`EventStore`、`str`）
- **主要调用**：`Path`、`mkdtemp`、`EventStore`、`str`、`append`、`close`


<a id="fn-14"></a>
### `DbCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m7_usage.py:178`（[查看源码](../../../../tests/test_m7_usage.py#L178)）
- **种类与所属**：方法，属于类 `DbCase`（[DbCase](test_m7_usage.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-15"></a>
### `DbCase.test_aggregate_and_readonly`

- **定义**：`def test_aggregate_and_readonly(self)`
- **定义位置**：`tests/test_m7_usage.py:181`（[查看源码](../../../../tests/test_m7_usage.py#L181)）
- **种类与所属**：方法，属于类 `DbCase`（[DbCase](test_m7_usage.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：aggregate and readonly；调用 sha256、read_bytes、aggregate_db
- **主要调用**：`sha256`、`read_bytes`、`aggregate_db`、`assertEqual`


<a id="fn-16"></a>
### `DbCase.test_missing_db_raises_precondition`

- **定义**：`def test_missing_db_raises_precondition(self)`
- **定义位置**：`tests/test_m7_usage.py:190`（[查看源码](../../../../tests/test_m7_usage.py#L190)）
- **种类与所属**：方法，属于类 `DbCase`（[DbCase](test_m7_usage.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing db raises precondition；调用 assertRaises、aggregate_db、assertEqual
- **主要调用**：`assertRaises`、`aggregate_db`、`assertEqual`


<a id="fn-17"></a>
### `DbCase.test_db_without_events_table_raises`

- **定义**：`def test_db_without_events_table_raises(self)`
- **定义位置**：`tests/test_m7_usage.py:195`（[查看源码](../../../../tests/test_m7_usage.py#L195)）
- **种类与所属**：方法，属于类 `DbCase`（[DbCase](test_m7_usage.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：db without events table raises；调用 connect、str、execute
- **主要调用**：`connect`、`str`、`execute`、`commit`、`close`、`assertRaises`、`aggregate_db`


<a id="fn-18"></a>
### `ResultAccountCase.test_result_json_has_account_and_no_secret`

- **定义**：`def test_result_json_has_account_and_no_secret(self)`
- **定义位置**：`tests/test_m7_usage.py:207`（[查看源码](../../../../tests/test_m7_usage.py#L207)）
- **种类与所属**：方法，属于类 `ResultAccountCase`（[ResultAccountCase](test_m7_usage.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：result json has account and no secret；调用 WiringTestBase、setUp、get
- **主要调用**：`WiringTestBase`、`setUp`、`get`、`_patch`、`run_workflow`、`pop`、`tearDown`、`loads`、`Path`、`assertIn`、`assertIsInstance`、`assertNotIn`
