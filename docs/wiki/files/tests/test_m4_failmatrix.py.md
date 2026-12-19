# `tests/test_m4_failmatrix.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m4_failmatrix.py) · 行数 422 · 类 5 · 函数/方法 36

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m4_failmatrix.py`
- **语言/类型**：python
- **行数**：422
- **模块用途**：失败矩阵的验收测试（契约第 7 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
失败矩阵的验收测试（契约第 7 节）。

运行：python3 tests/test_m4_failmatrix.py

覆盖：
- 契约 7.1 的表逐字照抄：键名、动作、可重试、事件、终态；
- 表里每一行都能被 describe，且描述出来的字段与表一致；
- 表里没有的分类落到 unknown，且带 unknown 标记、动作 stop、终态 failed、
  不可重试、事件 failure.classified（不允许吞掉失败）；
- terminal 取值合法：只允许 failed / blocked / waiting_human / None；
- 每个失败类别都有事件类型；
- 不允许「卡住不动」：terminal 为 None 的行必须写明下一步动作；
- 重试类的行有 max_retries。

所有断言都在内存里跑，不往工作区里写运行产物。
```
</details>

## 依赖导入

`os`、`sys`、`unittest`、`core.errors`、`runner.failmatrix`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 24 |
| `CONTRACT_TABLE` | — | `{'baseline_not_a_repo': {'action': 'reject', 'retryable': False, 'event': 'run.rejected',…` | 41 |
| `RETRY_ACTIONS` | — | `{'retry_once': 1, 'kill_retry': 1, 'cancel_retry': 1}` | 135 |

## 类与继承

<a id="cls-0"></a>
### `MatrixTableCase`

- **定义位置**：`tests/test_m4_failmatrix.py:138`（[查看源码](../../../../tests/test_m4_failmatrix.py#L138)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_failmatrix.py`](test_m4_failmatrix.py.md)
- **作用**：表本身：键名与取值照抄契约 7.1。
- **方法**（5）：`test_keys_match_contract`、`test_row_values_match_contract`、`test_retry_rows_have_max_retries`、`test_no_extra_row_keys`、`test_validate_reports_ok`

<details><summary>docstring / 说明原文</summary>

```text
表本身：键名与取值照抄契约 7.1。
```
</details>


<a id="cls-1"></a>
### `DescribeCase`

- **定义位置**：`tests/test_m4_failmatrix.py:175`（[查看源码](../../../../tests/test_m4_failmatrix.py#L175)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_failmatrix.py`](test_m4_failmatrix.py.md)
- **作用**：describe：表里每一行都能被描述。
- **方法**（11）：`test_every_row_describable`、`test_describe_of_classify_result`、`test_describe_by_name`、`test_describe_of_copied_row_keeps_category`、`test_unknown_row_reachable_by_name`、`test_matrix_key_set_is_contract_only`、`test_describe_keeps_unknown_marker`、`test_describe_keeps_unknown_marker_with_explicit_category`、`test_describe_of_unknown_row_keeps_marker`、`test_describe_of_known_row_has_no_unknown_marker`、`test_describe_explicit_category_overrides_row`

<details><summary>docstring / 说明原文</summary>

```text
describe：表里每一行都能被描述。
```
</details>


<a id="cls-2"></a>
### `UnknownCase`

- **定义位置**：`tests/test_m4_failmatrix.py:269`（[查看源码](../../../../tests/test_m4_failmatrix.py#L269)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_failmatrix.py`](test_m4_failmatrix.py.md)
- **作用**：映射不到必须落到 unknown，不允许吞掉。
- **方法**（6）：`test_unmapped_category_goes_unknown`、`test_unmapped_error_category_goes_unknown`、`test_explicit_unknown_failure_name_goes_unknown`、`test_unknown_row_fields`、`test_describe_unknown_keeps_fields`、`test_every_error_category_classifies`

<details><summary>docstring / 说明原文</summary>

```text
映射不到必须落到 unknown，不允许吞掉。
```
</details>


<a id="cls-3"></a>
### `TerminalCase`

- **定义位置**：`tests/test_m4_failmatrix.py:324`（[查看源码](../../../../tests/test_m4_failmatrix.py#L324)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_failmatrix.py`](test_m4_failmatrix.py.md)
- **作用**：终态取值合法；不允许卡住不动。
- **方法**（4）：`test_terminal_values_allowed`、`test_every_category_has_event_type`、`test_no_stuck_rows`、`test_next_action_covers_every_none_terminal_row`

<details><summary>docstring / 说明原文</summary>

```text
终态取值合法；不允许卡住不动。
```
</details>


<a id="cls-4"></a>
### `ClassifyCase`

- **定义位置**：`tests/test_m4_failmatrix.py:353`（[查看源码](../../../../tests/test_m4_failmatrix.py#L353)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_failmatrix.py`](test_m4_failmatrix.py.md)
- **作用**：classify 的映射行为。
- **方法**（10）：`test_direct_category_name`、`test_explicit_failure_in_detail`、`test_usage_limit`、`test_permission_denied`、`test_timeout_scope_handshake`、`test_timeout_scope_turn`、`test_timeout_without_scope`、`test_platform_error_input`、`test_retry_exhausted_goes_terminal`、`test_retry_within_budget_stays_open`

<details><summary>docstring / 说明原文</summary>

```text
classify 的映射行为。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `MatrixTableCase.test_keys_match_contract`

- **定义**：`def test_keys_match_contract(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:141`（[查看源码](../../../../tests/test_m4_failmatrix.py#L141)）
- **种类与所属**：方法，属于类 `MatrixTableCase`（[MatrixTableCase](test_m4_failmatrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：keys match contract；调用 assertEqual、sorted
- **主要调用**：`assertEqual`、`sorted`


<a id="fn-1"></a>
### `MatrixTableCase.test_row_values_match_contract`

- **定义**：`def test_row_values_match_contract(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:144`（[查看源码](../../../../tests/test_m4_failmatrix.py#L144)）
- **种类与所属**：方法，属于类 `MatrixTableCase`（[MatrixTableCase](test_m4_failmatrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：row values match contract；调用 items、assertEqual
- **主要调用**：`items`、`assertEqual`


<a id="fn-2"></a>
### `MatrixTableCase.test_retry_rows_have_max_retries`

- **定义**：`def test_retry_rows_have_max_retries(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:152`（[查看源码](../../../../tests/test_m4_failmatrix.py#L152)）
- **种类与所属**：方法，属于类 `MatrixTableCase`（[MatrixTableCase](test_m4_failmatrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：retry rows have max retries；调用 items、assertEqual、get
- **主要调用**：`items`、`assertEqual`、`get`、`fail`


<a id="fn-3"></a>
### `MatrixTableCase.test_no_extra_row_keys`

- **定义**：`def test_no_extra_row_keys(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:164`（[查看源码](../../../../tests/test_m4_failmatrix.py#L164)）
- **种类与所属**：方法，属于类 `MatrixTableCase`（[MatrixTableCase](test_m4_failmatrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：除了 max_retries，行里不许多出别的键。
- **主要调用**：`items`、`assertTrue`、`set`

<details><summary>docstring / 说明原文</summary>

```text
除了 max_retries，行里不许多出别的键。
```
</details>


<a id="fn-4"></a>
### `MatrixTableCase.test_validate_reports_ok`

- **定义**：`def test_validate_reports_ok(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:170`（[查看源码](../../../../tests/test_m4_failmatrix.py#L170)）
- **种类与所属**：方法，属于类 `MatrixTableCase`（[MatrixTableCase](test_m4_failmatrix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：validate reports ok；调用 validate、assertTrue
- **主要调用**：`validate`、`assertTrue`


<a id="fn-5"></a>
### `DescribeCase.test_every_row_describable`

- **定义**：`def test_every_row_describable(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:178`（[查看源码](../../../../tests/test_m4_failmatrix.py#L178)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：every row describable；调用 items、describe、assertEqual
- **主要调用**：`items`、`describe`、`assertEqual`、`sorted`


<a id="fn-6"></a>
### `DescribeCase.test_describe_of_classify_result`

- **定义**：`def test_describe_of_classify_result(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:201`（[查看源码](../../../../tests/test_m4_failmatrix.py#L201)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：describe of classify result；调用 classify、describe、assertEqual
- **主要调用**：`classify`、`describe`、`assertEqual`


<a id="fn-7"></a>
### `DescribeCase.test_describe_by_name`

- **定义**：`def test_describe_by_name(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:208`（[查看源码](../../../../tests/test_m4_failmatrix.py#L208)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：describe by name；调用 describe、assertEqual
- **主要调用**：`describe`、`assertEqual`


<a id="fn-8"></a>
### `DescribeCase.test_describe_of_copied_row_keeps_category`

- **定义**：`def test_describe_of_copied_row_keeps_category(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:214`（[查看源码](../../../../tests/test_m4_failmatrix.py#L214)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：复制一行以后仍然认得出是哪一类。
- **主要调用**：`items`、`describe`、`copy`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
复制一行以后仍然认得出是哪一类。
```
</details>


<a id="fn-9"></a>
### `DescribeCase.test_unknown_row_reachable_by_name`

- **定义**：`def test_unknown_row_reachable_by_name(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:220`（[查看源码](../../../../tests/test_m4_failmatrix.py#L220)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：兜底行可以直接按名字取到。
- **主要调用**：`assertEqual`、`assertFalse`

<details><summary>docstring / 说明原文</summary>

```text
兜底行可以直接按名字取到。
```
</details>


<a id="fn-10"></a>
### `DescribeCase.test_matrix_key_set_is_contract_only`

- **定义**：`def test_matrix_key_set_is_contract_only(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:227`（[查看源码](../../../../tests/test_m4_failmatrix.py#L227)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：表里的键就是契约那 15 个，遍历时不多不少。
- **主要调用**：`assertEqual`、`sorted`、`len`

<details><summary>docstring / 说明原文</summary>

```text
表里的键就是契约那 15 个，遍历时不多不少。
```
</details>


<a id="fn-11"></a>
### `DescribeCase.test_describe_keeps_unknown_marker`

- **定义**：`def test_describe_keeps_unknown_marker(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:232`（[查看源码](../../../../tests/test_m4_failmatrix.py#L232)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：回归：映射不到的失败在 describe 之后不许把 unknown 标记丢掉。
- **主要调用**：`describe`、`classify`、`assertIs`、`get`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
回归：映射不到的失败在 describe 之后不许把 unknown 标记丢掉。

丢了就等于在事件 payload 里静默吞掉（契约 7.2、硬约束第 13 条）。
```
</details>


<a id="fn-12"></a>
### `DescribeCase.test_describe_keeps_unknown_marker_with_explicit_category`

- **定义**：`def test_describe_keeps_unknown_marker_with_explicit_category(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:241`（[查看源码](../../../../tests/test_m4_failmatrix.py#L241)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：describe keeps unknown marker with explicit category；调用 describe、classify、assertIs
- **主要调用**：`describe`、`classify`、`assertIs`、`get`、`assertEqual`


<a id="fn-13"></a>
### `DescribeCase.test_describe_of_unknown_row_keeps_marker`

- **定义**：`def test_describe_of_unknown_row_keeps_marker(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:248`（[查看源码](../../../../tests/test_m4_failmatrix.py#L248)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：直接把兜底行交给 describe，标记也得在。
- **主要调用**：`describe`、`dict`、`assertIs`、`get`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
直接把兜底行交给 describe，标记也得在。
```
</details>


<a id="fn-14"></a>
### `DescribeCase.test_describe_of_known_row_has_no_unknown_marker`

- **定义**：`def test_describe_of_known_row_has_no_unknown_marker(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:254`（[查看源码](../../../../tests/test_m4_failmatrix.py#L254)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：已知类别不该被标成 unknown。
- **主要调用**：`items`、`describe`、`assertNotEqual`、`get`

<details><summary>docstring / 说明原文</summary>

```text
已知类别不该被标成 unknown。
```
</details>


<a id="fn-15"></a>
### `DescribeCase.test_describe_explicit_category_overrides_row`

- **定义**：`def test_describe_explicit_category_overrides_row(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:262`（[查看源码](../../../../tests/test_m4_failmatrix.py#L262)）
- **种类与所属**：方法，属于类 `DescribeCase`（[DescribeCase](test_m4_failmatrix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：显式给的 category 优先于行自带的。
- **主要调用**：`describe`、`assertEqual`

<details><summary>docstring / 说明原文</summary>

```text
显式给的 category 优先于行自带的。
```
</details>


<a id="fn-16"></a>
### `UnknownCase.test_unmapped_category_goes_unknown`

- **定义**：`def test_unmapped_category_goes_unknown(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:272`（[查看源码](../../../../tests/test_m4_failmatrix.py#L272)）
- **种类与所属**：方法，属于类 `UnknownCase`（[UnknownCase](test_m4_failmatrix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unmapped category goes unknown；调用 classify、assertTrue、assertEqual
- **主要调用**：`classify`、`assertTrue`、`assertEqual`、`assertFalse`


<a id="fn-17"></a>
### `UnknownCase.test_unmapped_error_category_goes_unknown`

- **定义**：`def test_unmapped_error_category_goes_unknown(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:281`（[查看源码](../../../../tests/test_m4_failmatrix.py#L281)）
- **种类与所属**：方法，属于类 `UnknownCase`（[UnknownCase](test_m4_failmatrix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unmapped error category goes unknown；调用 classify、assertTrue、assertEqual
- **主要调用**：`classify`、`assertTrue`、`assertEqual`


<a id="fn-18"></a>
### `UnknownCase.test_explicit_unknown_failure_name_goes_unknown`

- **定义**：`def test_explicit_unknown_failure_name_goes_unknown(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:288`（[查看源码](../../../../tests/test_m4_failmatrix.py#L288)）
- **种类与所属**：方法，属于类 `UnknownCase`（[UnknownCase](test_m4_failmatrix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：explicit unknown failure name goes unknown；调用 classify、assertTrue、assertEqual
- **主要调用**：`classify`、`assertTrue`、`assertEqual`


<a id="fn-19"></a>
### `UnknownCase.test_unknown_row_fields`

- **定义**：`def test_unknown_row_fields(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:294`（[查看源码](../../../../tests/test_m4_failmatrix.py#L294)）
- **种类与所属**：方法，属于类 `UnknownCase`（[UnknownCase](test_m4_failmatrix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown row fields；调用 assertEqual、assertFalse
- **主要调用**：`assertEqual`、`assertFalse`


<a id="fn-20"></a>
### `UnknownCase.test_describe_unknown_keeps_fields`

- **定义**：`def test_describe_unknown_keeps_fields(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:300`（[查看源码](../../../../tests/test_m4_failmatrix.py#L300)）
- **种类与所属**：方法，属于类 `UnknownCase`（[UnknownCase](test_m4_failmatrix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：describe unknown keeps fields；调用 describe、dict、assertEqual
- **主要调用**：`describe`、`dict`、`assertEqual`


<a id="fn-21"></a>
### `UnknownCase.test_every_error_category_classifies`

- **定义**：`def test_every_error_category_classifies(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:307`（[查看源码](../../../../tests/test_m4_failmatrix.py#L307)）
- **种类与所属**：方法，属于类 `UnknownCase`（[UnknownCase](test_m4_failmatrix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：每个 ErrorCategory 都要能分类，不许抛异常，也不许丢字段。
- **主要调用**：`classify`、`assertIn`

<details><summary>docstring / 说明原文</summary>

```text
每个 ErrorCategory 都要能分类，不许抛异常，也不许丢字段。
```
</details>


<a id="fn-22"></a>
### `TerminalCase.test_terminal_values_allowed`

- **定义**：`def test_terminal_values_allowed(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:327`（[查看源码](../../../../tests/test_m4_failmatrix.py#L327)）
- **种类与所属**：方法，属于类 `TerminalCase`（[TerminalCase](test_m4_failmatrix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：terminal values allowed；调用 items、assertIn
- **主要调用**：`items`、`assertIn`


<a id="fn-23"></a>
### `TerminalCase.test_every_category_has_event_type`

- **定义**：`def test_every_category_has_event_type(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:332`（[查看源码](../../../../tests/test_m4_failmatrix.py#L332)）
- **种类与所属**：方法，属于类 `TerminalCase`（[TerminalCase](test_m4_failmatrix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：every category has event type；调用 items、assertIsInstance、assertTrue
- **主要调用**：`items`、`assertIsInstance`、`assertTrue`、`assertIn`、`assertEqual`


<a id="fn-24"></a>
### `TerminalCase.test_no_stuck_rows`

- **定义**：`def test_no_stuck_rows(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:339`（[查看源码](../../../../tests/test_m4_failmatrix.py#L339)）
- **种类与所属**：方法，属于类 `TerminalCase`（[TerminalCase](test_m4_failmatrix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：terminal 为 None 的行必须写明下一步动作。
- **主要调用**：`items`、`assertTrue`、`get`

<details><summary>docstring / 说明原文</summary>

```text
terminal 为 None 的行必须写明下一步动作。
```
</details>


<a id="fn-25"></a>
### `TerminalCase.test_next_action_covers_every_none_terminal_row`

- **定义**：`def test_next_action_covers_every_none_terminal_row(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:347`（[查看源码](../../../../tests/test_m4_failmatrix.py#L347)）
- **种类与所属**：方法，属于类 `TerminalCase`（[TerminalCase](test_m4_failmatrix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：next action covers every none terminal row；调用 items、assertIn
- **主要调用**：`items`、`assertIn`


<a id="fn-26"></a>
### `ClassifyCase.test_direct_category_name`

- **定义**：`def test_direct_category_name(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:356`（[查看源码](../../../../tests/test_m4_failmatrix.py#L356)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：direct category name；调用 classify、assertFalse、assertEqual
- **主要调用**：`classify`、`assertFalse`、`assertEqual`


<a id="fn-27"></a>
### `ClassifyCase.test_explicit_failure_in_detail`

- **定义**：`def test_explicit_failure_in_detail(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:364`（[查看源码](../../../../tests/test_m4_failmatrix.py#L364)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：explicit failure in detail；调用 classify、assertFalse、assertEqual
- **主要调用**：`classify`、`assertFalse`、`assertEqual`


<a id="fn-28"></a>
### `ClassifyCase.test_usage_limit`

- **定义**：`def test_usage_limit(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:370`（[查看源码](../../../../tests/test_m4_failmatrix.py#L370)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：usage limit；调用 classify、assertFalse、assertEqual
- **主要调用**：`classify`、`assertFalse`、`assertEqual`


<a id="fn-29"></a>
### `ClassifyCase.test_permission_denied`

- **定义**：`def test_permission_denied(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:377`（[查看源码](../../../../tests/test_m4_failmatrix.py#L377)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：permission denied；调用 classify、assertFalse、assertEqual
- **主要调用**：`classify`、`assertFalse`、`assertEqual`


<a id="fn-30"></a>
### `ClassifyCase.test_timeout_scope_handshake`

- **定义**：`def test_timeout_scope_handshake(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:383`（[查看源码](../../../../tests/test_m4_failmatrix.py#L383)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：timeout scope handshake；调用 classify、assertEqual
- **主要调用**：`classify`、`assertEqual`


<a id="fn-31"></a>
### `ClassifyCase.test_timeout_scope_turn`

- **定义**：`def test_timeout_scope_turn(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:389`（[查看源码](../../../../tests/test_m4_failmatrix.py#L389)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：timeout scope turn；调用 classify、assertEqual
- **主要调用**：`classify`、`assertEqual`


<a id="fn-32"></a>
### `ClassifyCase.test_timeout_without_scope`

- **定义**：`def test_timeout_without_scope(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:394`（[查看源码](../../../../tests/test_m4_failmatrix.py#L394)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：timeout without scope；调用 classify、assertFalse、assertIn
- **主要调用**：`classify`、`assertFalse`、`assertIn`


<a id="fn-33"></a>
### `ClassifyCase.test_platform_error_input`

- **定义**：`def test_platform_error_input(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:399`（[查看源码](../../../../tests/test_m4_failmatrix.py#L399)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：platform error input；调用 PlatformError、classify、assertEqual
- **主要调用**：`PlatformError`、`classify`、`assertEqual`


<a id="fn-34"></a>
### `ClassifyCase.test_retry_exhausted_goes_terminal`

- **定义**：`def test_retry_exhausted_goes_terminal(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:407`（[查看源码](../../../../tests/test_m4_failmatrix.py#L407)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：重试次数用完就不许再卡住，要进终态。
- **主要调用**：`classify`、`assertEqual`、`assertFalse`

<details><summary>docstring / 说明原文</summary>

```text
重试次数用完就不许再卡住，要进终态。
```
</details>


<a id="fn-35"></a>
### `ClassifyCase.test_retry_within_budget_stays_open`

- **定义**：`def test_retry_within_budget_stays_open(self)`
- **定义位置**：`tests/test_m4_failmatrix.py:415`（[查看源码](../../../../tests/test_m4_failmatrix.py#L415)）
- **种类与所属**：方法，属于类 `ClassifyCase`（[ClassifyCase](test_m4_failmatrix.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：retry within budget stays open；调用 classify、assertIsNone、assertTrue
- **主要调用**：`classify`、`assertIsNone`、`assertTrue`
