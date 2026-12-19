# `platform/runner/mustfix.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/mustfix.py) · 行数 380 · 类 1 · 函数/方法 10

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/mustfix.py`
- **语言/类型**：python
- **行数**：380
- **模块用途**：mustFix 闭环（契约第 6 节；v6 第 5.4 节第 2 条）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
mustFix 闭环（契约第 6 节；v6 第 5.4 节第 2 条）。

四个函数：
    parse_review(payload, *, stage_id) -> {"items": [...], "generated": [...], "errors": [...]}
    check_responses(review_items, responses) -> {"ok", "unanswered", "invalid", "errors"}
    check_verdicts(review_items, verdicts) -> {"ok", "open", "missing", "errors"}
    gate(review_items, responses, verdicts) -> {"ok", "open", "unanswered", "reason"}

规则（契约第 3 节第 9、10 条）：
- 评审产物的 mustFix 每条要有 id、location、problem、requirement；
- 缺 id 时平台生成 MF-<stage_id 末 6 位>-<n>（n 从 1 开始，按出现顺序），并放进 generated；
- 评审没给任何 mustFix 条目（空数组或没有 mustFix 字段）一律算错，
  不允许「没问题」这种无 id 结论通过；
- id 在整个评审产物里必须唯一，重复算错；
- 修复阶段逐条回应 {id, status: fixed|rejected, reason, evidence}，
  rejected 必须同时有 reason 与 evidence，缺一个算错；
- 回应里出现评审里没有的 id 算错；
- 验证阶段逐条判定 {id, verdict: closed|open}；
- 存在未回应或 open 的 id 时门禁拦下（ok 为 False）。

一切错误信息都带 id，方便定位。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['MustFixError', 'parse_review', 'check_responses', 'check_verdicts', 'gate']` | 30 |
| `RESPONSE_STATUSES` | — | `('fixed', 'rejected')` | 39 |
| `VERDICTS` | — | `('closed', 'open')` | 40 |
| `_PROBLEM_KEYS` | — | `('problem', 'title', 'issue', 'description')` | 44 |
| `_LOCATION_KEYS` | — | `('location', 'file', 'path')` | 45 |
| `_REQUIREMENT_KEYS` | — | `('requirement', 'required_change', 'expectation')` | 46 |
| `ID_PREFIX` | — | `'MF-'` | 49 |
| `ID_STAGE_TAIL` | — | `6` | 50 |

## 类与继承

<a id="cls-0"></a>
### `MustFixError`

- **定义位置**：`platform/runner/mustfix.py:53`（[查看源码](../../../../../platform/runner/mustfix.py#L53)）
- **继承自**：`str`
- **所属文件**：[`platform/runner/mustfix.py`](mustfix.py.md)
- **作用**：一条错误信息。
- **方法**（3）：`__new__`、`get`、`to_dict`

<details><summary>docstring / 说明原文</summary>

```text
一条错误信息。

是 str 的子类，可以直接拼进日志或报告；同时带 id 与 message 属性，
方便调用方按 id 定位。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `MustFixError.__new__`

- **定义**：`def __new__(cls, message, *, id = None)`
- **定义位置**：`platform/runner/mustfix.py:60`（[查看源码](../../../../../platform/runner/mustfix.py#L60)）
- **种类与所属**：方法，属于类 `MustFixError`（[MustFixError](mustfix.py.md#cls-0)）；类基类：`str`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `id` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 obj`
- **作用**：内部辅助 new（主要调用 `super`、`str`；返回 变量 obj）
- **主要调用**：`super`、`str`


<a id="fn-1"></a>
### `MustFixError.get`

- **定义**：`def get(self, key, default = None)`
- **定义位置**：`platform/runner/mustfix.py:66`（[查看源码](../../../../../platform/runner/mustfix.py#L66)）
- **种类与所属**：方法，属于类 `MustFixError`（[MustFixError](mustfix.py.md#cls-0)）；类基类：`str`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |
  | `default` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `属性 self.id | 属性 self.message | 变量 default`
- **作用**：兼容 dict 风格的读取：只认 "id" 与 "message"。

<details><summary>docstring / 说明原文</summary>

```text
兼容 dict 风格的读取：只认 "id" 与 "message"。
```
</details>


<a id="fn-2"></a>
### `MustFixError.to_dict`

- **定义**：`def to_dict(self) -> dict`
- **定义位置**：`platform/runner/mustfix.py:74`（[查看源码](../../../../../platform/runner/mustfix.py#L74)）
- **种类与所属**：方法，属于类 `MustFixError`（[MustFixError](mustfix.py.md#cls-0)）；类基类：`str`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 to dict（返回 dict）


<a id="fn-3"></a>
### `_first_str`

- **定义**：`def _first_str(entry, keys)`
- **定义位置**：`platform/runner/mustfix.py:78`（[查看源码](../../../../../platform/runner/mustfix.py#L78)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `entry` | — | — | 位置参数 | 是 | — |
  | `keys` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | strip()`
- **作用**：按 keys 顺序取第一个非空字符串值，都没有则返回 None。
- **主要调用**：`isinstance`、`get`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
按 keys 顺序取第一个非空字符串值，都没有则返回 None。
```
</details>


<a id="fn-4"></a>
### `_stage_suffix`

- **定义**：`def _stage_suffix(stage_id) -> str`
- **定义位置**：`platform/runner/mustfix.py:89`（[查看源码](../../../../../platform/runner/mustfix.py#L89)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 表达式`
- **作用**：stage_id 的末 6 位，作为生成 id 的中间段。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
stage_id 的末 6 位，作为生成 id 的中间段。
```
</details>


<a id="fn-5"></a>
### `_review_ids`

- **定义**：`def _review_ids(review_items)`
- **定义位置**：`platform/runner/mustfix.py:97`（[查看源码](../../../../../platform/runner/mustfix.py#L97)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `review_items` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 ids`
- **作用**：从评审条目里取 id 列表（按出现顺序，去重）。
- **主要调用**：`set`、`isinstance`、`get`、`strip`、`add`、`append`

<details><summary>docstring / 说明原文</summary>

```text
从评审条目里取 id 列表（按出现顺序，去重）。
```
</details>


<a id="fn-6"></a>
### `parse_review`

- **定义**：`def parse_review(payload: dict, *, stage_id: str) -> dict`
- **定义位置**：`platform/runner/mustfix.py:115`（[查看源码](../../../../../platform/runner/mustfix.py#L115)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `payload` | `dict` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `stage_id` | `str` | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：从评审产物里取 mustFix 数组。
- **主要调用**：`isinstance`、`append`、`MustFixError`、`type`、`get`、`set`、`strip`、`add`、`_stage_suffix`、`enumerate`、`dict`、`any`

<details><summary>docstring / 说明原文</summary>

```text
从评审产物里取 mustFix 数组。

返回 {"items": [...], "generated": [...], "errors": [...]}：
- items：归一化后的条目，每条至少有 id / location / problem / requirement；
- generated：平台补出来的 id（字符串列表，按出现顺序）；
- errors：错误信息列表，每条尽量带 id。
```
</details>


<a id="fn-7"></a>
### `check_responses`

- **定义**：`def check_responses(review_items, responses) -> dict`
- **定义位置**：`platform/runner/mustfix.py:200`（[查看源码](../../../../../platform/runner/mustfix.py#L200)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `review_items` | — | — | 位置参数 | 是 | — |
  | `responses` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：核对修复阶段的逐条回应。
- **主要调用**：`_review_ids`、`isinstance`、`append`、`MustFixError`、`type`、`enumerate`、`get`、`strip`、`join`、`_first_str`

<details><summary>docstring / 说明原文</summary>

```text
核对修复阶段的逐条回应。

返回 {"ok": bool, "unanswered": [...], "invalid": [...], "errors": [...]}：
- unanswered：评审里有、回应里没有的 id；
- invalid：不合规的回应（id 不认识、重复、status 非法、rejected 缺 reason/evidence）；
- errors：错误信息列表，每条带 id。
```
</details>


<a id="fn-8"></a>
### `check_verdicts`

- **定义**：`def check_verdicts(review_items, verdicts) -> dict`
- **定义位置**：`platform/runner/mustfix.py:279`（[查看源码](../../../../../platform/runner/mustfix.py#L279)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `review_items` | — | — | 位置参数 | 是 | — |
  | `verdicts` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：核对验证阶段的逐条判定。
- **主要调用**：`_review_ids`、`isinstance`、`append`、`MustFixError`、`type`、`enumerate`、`get`、`strip`、`join`

<details><summary>docstring / 说明原文</summary>

```text
核对验证阶段的逐条判定。

返回 {"ok": bool, "open": [...], "missing": [...], "errors": [...]}：
- open：判为 open 的 id；
- missing：评审里有、判定里没有的 id；
- errors：错误信息列表，每条带 id。
```
</details>


<a id="fn-9"></a>
### `gate`

- **定义**：`def gate(review_items, responses, verdicts) -> dict`
- **定义位置**：`platform/runner/mustfix.py:344`（[查看源码](../../../../../platform/runner/mustfix.py#L344)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `review_items` | — | — | 位置参数 | 是 | — |
  | `responses` | — | — | 位置参数 | 是 | — |
  | `verdicts` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：汇总回应与判定，给出放行结论。
- **主要调用**：`check_responses`、`check_verdicts`、`_review_ids`、`append`、`join`、`extend`、`len`、`list`

<details><summary>docstring / 说明原文</summary>

```text
汇总回应与判定，给出放行结论。

返回 {"ok": bool, "open": [...], "unanswered": [...], "reason": str}。
存在未回应、open 或校验错误时 ok 必须是 False。
```
</details>
