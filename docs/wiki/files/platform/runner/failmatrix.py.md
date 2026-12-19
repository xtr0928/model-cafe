# `platform/runner/failmatrix.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/failmatrix.py) · 行数 492 · 类 2 · 函数/方法 11

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/failmatrix.py`
- **语言/类型**：python
- **行数**：492
- **模块用途**：失败矩阵（契约第 7 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
失败矩阵（契约第 7 节）。

失败矩阵是一张表：失败类别 → {动作, 可重试, 留痕, 事件类型, 终态}。
不允许「卡住不动」：每一种失败都要落到一个终态，或者落到一个写明了下一步的等待态。

本模块提供三样东西：

- FAILURE_MATRIX：契约 7.1 的那张表。**键名与取值照抄，不许改**；重试行按
  任务书补 max_retries（retry_once / kill_retry / cancel_retry 都是 1）。
- classify(category, detail)：把 PlatformError 的分类（ErrorCategory 的值）与上下文
  映射到表里的一行。**映射不到就落到 "unknown"**：动作 stop、终态 failed、
  不可重试、事件 failure.classified，返回里带 "unknown": True。
  **不允许吞掉任何失败。**
- describe(row)：给事件 payload 用的规范化字典，键固定为
  category、action、retryable、terminal、event、max_retries。

classify 的判定顺序（先命中先用）：

1. detail["failure"]（或 detail["failure_kind"]）显式给出的失败类别。
   显式给的类别不在表里 → 同样落到 unknown，不吞掉。
2. category 本身是表里的类别名（大小写与首尾空白不计）。
3. category 是超时一族的 ErrorCategory（timeout / cancelled / process_lost），
   且上下文说明阶段是握手还是一轮：握手 → handshake_timeout，一轮 → turn_timeout。
4. 都不命中 → unknown。

只按契约给得出的映射，不猜：像「工作区脏」「流程不合法」「只读违规」「mustFix
未闭环」这类失败，表里的类别名与 ErrorCategory 不同名，得由调用方在
detail["failure"] 里点名；点名不了就落 unknown，unknown 也照样落
failure.classified 事件并置终态 failed，不允许静默吞掉。

事件约定（重要）：每一次分类都要落一条 failure.classified 事件，payload 用
describe() 的结果再带上原始错误。**本模块只提供分类与描述，不写事件**：本模块不
依赖 EventStore，落事件由接线时做（契约 9.8；事件类型清单见契约第 10 节）。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`collections.abc`、`core.errors`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `TERMINAL_VALUES` | — | `('failed', 'blocked', 'waiting_human', None)` | 47 |
| `UNKNOWN_CATEGORY` | — | `'unknown'` | 50 |
| `EVENT_TYPES` | — | `frozenset({'readonly.snapshot.taken', 'readonly.snapshot.compared', 'readonly.violation',…` | 54 |
| `_TABLE` | — | `{'baseline_not_a_repo': {'action': 'reject', 'retryable': False, 'event': 'run.rejected',…` | 106 |
| `FAILURE_MATRIX` | — | `FailureMatrix(((name, MatrixRow(name, row)) for name, row in _TABLE.items()))` | 220 |
| `UNKNOWN_ROW` | — | `MatrixRow(UNKNOWN_CATEGORY, {'action': 'stop', 'retryable': False, 'event': 'failure.clas…` | 225 |
| `NEXT_ACTION` | — | `{'handshake_timeout': '杀掉会话进程并重试握手（上限 1 次）；超限转 failed 终态', 'turn_timeout': '取消本轮并终止进程组后重试…` | 236 |
| `TIMEOUT_CATEGORIES` | — | `frozenset({ErrorCategory.TIMEOUT.value, ErrorCategory.CANCELLED.value, ErrorCategory.PROC…` | 244 |
| `TIMEOUT_DEFAULTS` | — | `{ErrorCategory.TIMEOUT.value: 'turn_timeout', ErrorCategory.CANCELLED.value: 'turn_timeou…` | 253 |
| `_SCOPE_KEYS` | — | `('scope', 'phase', 'context', 'stage')` | 260 |
| `_FIELDS` | — | `('action', 'retryable', 'event', 'terminal', 'max_retries')` | 263 |

## 类与继承

<a id="cls-0"></a>
### `MatrixRow`

- **定义位置**：`platform/runner/failmatrix.py:80`（[查看源码](../../../../../platform/runner/failmatrix.py#L80)）
- **继承自**：`dict`
- **所属文件**：[`platform/runner/failmatrix.py`](failmatrix.py.md)
- **作用**：失败矩阵的一行。
- **类属性/常量**：`__slots__` = `('category',)`
- **方法**（4）：`__init__`、`copy`、`__copy__`、`__repr__`

<details><summary>docstring / 说明原文</summary>

```text
失败矩阵的一行。

内容与契约 7.1 的表逐字一致（dict 子类，与同内容的普通 dict 相等），
类别名另存在属性 category 上，不占字典键：这样每行的键集合与契约表完全
一致，而 describe() 仍能认出这一行属于哪一类。
```
</details>


<a id="cls-1"></a>
### `FailureMatrix`

- **定义位置**：`platform/runner/failmatrix.py:202`（[查看源码](../../../../../platform/runner/failmatrix.py#L202)）
- **继承自**：`dict`
- **所属文件**：[`platform/runner/failmatrix.py`](failmatrix.py.md)
- **作用**：失败矩阵本体。
- **方法**（1）：`__missing__`

<details><summary>docstring / 说明原文</summary>

```text
失败矩阵本体。

键集合与契约 7.1 的表完全一致：遍历、len、keys()、in、get() 都只看见契约里的
15 个类别，一个不多一个不少。unknown 不是契约表里的一行，它只是兜底口径。

唯一的便利口子：FAILURE_MATRIX["unknown"] 会返回兜底行（dict 的 __missing__），
方便调用方直接查兜底口径而不用另外导入 UNKNOWN_ROW。其余不存在的键照旧
抛 KeyError。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `MatrixRow.__init__`

- **定义**：`def __init__(self, category, mapping)`
- **定义位置**：`platform/runner/failmatrix.py:90`（[查看源码](../../../../../platform/runner/failmatrix.py#L90)）
- **种类与所属**：方法，属于类 `MatrixRow`（[MatrixRow](failmatrix.py.md#cls-0)）；类基类：`dict`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `category` | — | — | 位置参数 | 是 | — |
  | `mapping` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `MatrixRow` 实例
- **主要调用**：`super`


<a id="fn-1"></a>
### `MatrixRow.copy`

- **定义**：`def copy(self)`
- **定义位置**：`platform/runner/failmatrix.py:94`（[查看源码](../../../../../platform/runner/failmatrix.py#L94)）
- **种类与所属**：方法，属于类 `MatrixRow`（[MatrixRow](failmatrix.py.md#cls-0)）；类基类：`dict`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `MatrixRow()`
- **作用**：复制一行，类别名一起带走（否则内容相同的行认不出是哪一类）。
- **主要调用**：`MatrixRow`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
复制一行，类别名一起带走（否则内容相同的行认不出是哪一类）。
```
</details>


<a id="fn-2"></a>
### `MatrixRow.__copy__`

- **定义**：`def __copy__(self)`
- **定义位置**：`platform/runner/failmatrix.py:98`（[查看源码](../../../../../platform/runner/failmatrix.py#L98)）
- **种类与所属**：方法，属于类 `MatrixRow`（[MatrixRow](failmatrix.py.md#cls-0)）；类基类：`dict`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `copy()`
- **作用**：内部辅助 copy（主要调用 `copy`；返回 copy()）
- **主要调用**：`copy`


<a id="fn-3"></a>
### `MatrixRow.__repr__`

- **定义**：`def __repr__(self)`
- **定义位置**：`platform/runner/failmatrix.py:101`（[查看源码](../../../../../platform/runner/failmatrix.py#L101)）
- **种类与所属**：方法，属于类 `MatrixRow`（[MatrixRow](failmatrix.py.md#cls-0)）；类基类：`dict`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：内部辅助 repr（主要调用 `dict`；返回 表达式）
- **主要调用**：`dict`


<a id="fn-4"></a>
### `FailureMatrix.__missing__`

- **定义**：`def __missing__(self, key)`
- **定义位置**：`platform/runner/failmatrix.py:213`（[查看源码](../../../../../platform/runner/failmatrix.py#L213)）
- **种类与所属**：方法，属于类 `FailureMatrix`（[FailureMatrix](failmatrix.py.md#cls-1)）；类基类：`dict`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 UNKNOWN_ROW`
- **作用**：内部辅助 missing（主要调用 `KeyError`；返回 变量 UNKNOWN_ROW）
- **主要调用**：`KeyError`
- **可能抛出**：`KeyError`


<a id="fn-5"></a>
### `_category_name`

- **定义**：`def _category_name(category) -> str`
- **定义位置**：`platform/runner/failmatrix.py:266`（[查看源码](../../../../../platform/runner/failmatrix.py#L266)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `category` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `属性 category.value | strip() | str`
- **作用**：把 category 归一成小写字符串。ErrorCategory 取它的 value。
- **主要调用**：`isinstance`、`strip`、`getattr`、`str`

<details><summary>docstring / 说明原文</summary>

```text
把 category 归一成小写字符串。ErrorCategory 取它的 value。
```
</details>


<a id="fn-6"></a>
### `_scope_of`

- **定义**：`def _scope_of(context) -> str`
- **定义位置**：`platform/runner/failmatrix.py:278`（[查看源码](../../../../../platform/runner/failmatrix.py#L278)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `context` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str`
- **作用**：从上下文里读出阶段：handshake / turn / 空字符串。
- **主要调用**：`get`、`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
从上下文里读出阶段：handshake / turn / 空字符串。
```
</details>


<a id="fn-7"></a>
### `_match_category`

- **定义**：`def _match_category(source) -> str | None`
- **定义位置**：`platform/runner/failmatrix.py:292`（[查看源码](../../../../../platform/runner/failmatrix.py#L292)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `source` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str | None`；静态推断 `None | 表达式|None`
- **作用**：用行内容反查类别名。
- **主要调用**：`items`

<details><summary>docstring / 说明原文</summary>

```text
用行内容反查类别名。

只有内容完全相同才算命中。契约表里几行内容相同（例如四个 reject），
这种情况下按表序取第一个——调用方最好直接传带 category 的行。
```
</details>


<a id="fn-8"></a>
### `classify`

- **定义**：`def classify(category, detail = None) -> dict`
- **定义位置**：`platform/runner/failmatrix.py:309`（[查看源码](../../../../../platform/runner/failmatrix.py#L309)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `category` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：把错误分类与上下文映射到失败矩阵的一行。
- **主要调用**：`isinstance`、`update`、`_category_name`、`get`、`strip`、`_scope_of`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
把错误分类与上下文映射到失败矩阵的一行。

category：ErrorCategory 的值（也接受 ErrorCategory 本身、PlatformError
实例）、表里的类别名，或任何字符串。
detail：上下文字典。认识的键：
  - "failure" / "failure_kind"：显式的失败类别名；不在表里 → unknown。
  - "scope" / "phase" / "context" / "stage"：阶段名，含 handshake 或 turn
    时，超时一族分别归 handshake_timeout 与 turn_timeout。
  - "attempt"：第几次尝试（从 1 起）。超过该行的 max_retries 就不再重试，
    直接进 failed 终态。

返回固定键：category、action、retryable、event、terminal、max_retries、
unknown、next_action。映射不到时 category 为 "unknown"、unknown 为 True，
动作 stop、终态 failed、不可重试、事件 failure.classified。
**不允许吞掉任何失败。**
```
</details>


<a id="fn-9"></a>
### `describe`

- **定义**：`def describe(row, *, category = None) -> dict`
- **定义位置**：`platform/runner/failmatrix.py:395`（[查看源码](../../../../../platform/runner/failmatrix.py#L395)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `row` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `category` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 described`
- **作用**：给事件 payload 用的规范化字典。
- **主要调用**：`isinstance`、`strip`、`dict`、`get`、`getattr`、`_match_category`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
给事件 payload 用的规范化字典。

键固定为：category、action、retryable、terminal、event、max_retries。
row 是 unknown 时额外带一个 unknown: True 标记（见下面）。

row 可以是：
  - FAILURE_MATRIX 里的原始行（MatrixRow，带 category 属性）；
  - classify() 的返回值（带 category 的扁平字典）；
  - 一个类别名字符串。

category 关键字是显式覆盖，优先于 row 自带的 category。

认不出类别时按 unknown 处理，但行里已给的字段照样带出去，不吞掉信息。

**unknown 标记不许丢**：行里带了 unknown 标记，或这一行本身就归到 unknown，
返回的字典里必须留 unknown: True。否则 T5 拿 describe(classify(...)) 拼
failure.classified 事件时，映射不到的失败就在 payload 里消失了，等于静默
吞掉（契约 7.2 与硬约束第 13 条「不允许静默降级」）。
```
</details>


<a id="fn-10"></a>
### `validate`

- **定义**：`def validate() -> dict`
- **定义位置**：`platform/runner/failmatrix.py:459`（[查看源码](../../../../../platform/runner/failmatrix.py#L459)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：自检这张表：不许有卡住不动的行，不许有非法终态，不许没有事件。
- **主要调用**：`items`、`append`、`get`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
自检这张表：不许有卡住不动的行，不许有非法终态，不许没有事件。

返回 {"ok": bool, "problems": [...]}。
```
</details>
