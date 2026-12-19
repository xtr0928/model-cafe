# `tests/test_m4_mustfix.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m4_mustfix.py) · 行数 314 · 类 4 · 函数/方法 35

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m4_mustfix.py`
- **语言/类型**：python
- **行数**：314
- **模块用途**：mustFix 闭环的验收测试（契约第 6 节；v6 第 5.4 节第 2 条）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
mustFix 闭环的验收测试（契约第 6 节；v6 第 5.4 节第 2 条）。

运行：python3 tests/test_m4_mustfix.py

覆盖：
- 正常闭环：评审给 id，逐条 fixed，验证 closed，门禁放行；
- 缺 id：平台生成 MF-<stage_id 末 6 位>-<n> 并放进 generated；
- 重复 id：算错，错误信息带 id；
- rejected 缺 reason 或缺 evidence：算错，错误信息带 id；
- 漏回应一条：unanswered 里有该 id，门禁拦下；
- 验证判 open：open 里有该 id，门禁拦下；
- 空 mustFix（空数组与缺字段两种）：算错，不允许「没问题」通过；
- 回应里出现评审没有的 id：算错；
- 判定缺一条、判定 id 不认识：算错。

不落盘，全在内存里跑。
```
</details>

## 依赖导入

`os`、`sys`、`unittest`、`runner.mustfix`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 25 |
| `STAGE_ID` | — | `'stg_01HZY3ABCDEF9'` | 35 |

## 类与继承

<a id="cls-0"></a>
### `ParseReviewCase`

- **定义位置**：`tests/test_m4_mustfix.py:57`（[查看源码](../../../../tests/test_m4_mustfix.py#L57)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_mustfix.py`](test_m4_mustfix.py.md)
- **作用**：契约第 6 节：parse_review。
- **方法**（10）：`test_normal_review_keeps_items`、`test_missing_id_generated`、`test_generated_id_uses_stage_tail`、`test_duplicate_id_is_error`、`test_duplicate_generated_id_avoids_collision`、`test_empty_mustfix_rejected`、`test_missing_mustfix_field_rejected`、`test_mustfix_not_a_list_rejected`、`test_payload_not_object_rejected`、`test_item_not_object_rejected`

<details><summary>docstring / 说明原文</summary>

```text
契约第 6 节：parse_review。
```
</details>


<a id="cls-1"></a>
### `CheckResponsesCase`

- **定义位置**：`tests/test_m4_mustfix.py:125`（[查看源码](../../../../tests/test_m4_mustfix.py#L125)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_mustfix.py`](test_m4_mustfix.py.md)
- **作用**：契约第 6 节：check_responses。
- **方法**（9）：`setUp`、`test_all_answered`、`test_missing_one_response`、`test_rejected_without_evidence`、`test_rejected_without_reason`、`test_rejected_with_reason_and_evidence_ok`、`test_unknown_id_in_response`、`test_illegal_status`、`test_duplicate_response`

<details><summary>docstring / 说明原文</summary>

```text
契约第 6 节：check_responses。
```
</details>


<a id="cls-2"></a>
### `CheckVerdictsCase`

- **定义位置**：`tests/test_m4_mustfix.py:203`（[查看源码](../../../../tests/test_m4_mustfix.py#L203)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_mustfix.py`](test_m4_mustfix.py.md)
- **作用**：契约第 6 节：check_verdicts。
- **方法**（6）：`setUp`、`test_all_closed`、`test_one_open`、`test_missing_verdict`、`test_unknown_id`、`test_illegal_verdict`

<details><summary>docstring / 说明原文</summary>

```text
契约第 6 节：check_verdicts。
```
</details>


<a id="cls-3"></a>
### `GateCase`

- **定义位置**：`tests/test_m4_mustfix.py:249`（[查看源码](../../../../tests/test_m4_mustfix.py#L249)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_mustfix.py`](test_m4_mustfix.py.md)
- **作用**：契约第 6 节：gate。
- **方法**（7）：`setUp`、`test_gate_passes`、`test_gate_blocks_on_unanswered`、`test_gate_blocks_on_open`、`test_gate_blocks_on_invalid_response`、`test_gate_blocks_on_empty_review`、`test_gate_end_to_end_with_generated_ids`

<details><summary>docstring / 说明原文</summary>

```text
契约第 6 节：gate。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_review`

- **定义**：`def _review(*items)`
- **定义位置**：`tests/test_m4_mustfix.py:38`（[查看源码](../../../../tests/test_m4_mustfix.py#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*items` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 review（主要调用 `list`；返回 dict）
- **主要调用**：`list`


<a id="fn-1"></a>
### `_item`

- **定义**：`def _item(mfid, **kwargs)`
- **定义位置**：`tests/test_m4_mustfix.py:42`（[查看源码](../../../../tests/test_m4_mustfix.py#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mfid` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 data`
- **作用**：内部辅助 item（主要调用 `update`；返回 变量 data）
- **主要调用**：`update`


<a id="fn-2"></a>
### `_errors_text`

- **定义**：`def _errors_text(result)`
- **定义位置**：`tests/test_m4_mustfix.py:53`（[查看源码](../../../../tests/test_m4_mustfix.py#L53)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `result` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：内部辅助 errors text（主要调用 `join`、`str`；返回 join()）
- **主要调用**：`join`、`str`


<a id="fn-3"></a>
### `ParseReviewCase.test_normal_review_keeps_items`

- **定义**：`def test_normal_review_keeps_items(self)`
- **定义位置**：`tests/test_m4_mustfix.py:60`（[查看源码](../../../../tests/test_m4_mustfix.py#L60)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：normal review keeps items；调用 parse_review、_review、_item
- **主要调用**：`parse_review`、`_review`、`_item`、`assertEqual`


<a id="fn-4"></a>
### `ParseReviewCase.test_missing_id_generated`

- **定义**：`def test_missing_id_generated(self)`
- **定义位置**：`tests/test_m4_mustfix.py:68`（[查看源码](../../../../tests/test_m4_mustfix.py#L68)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing id generated；调用 _review、_item、parse_review
- **主要调用**：`_review`、`_item`、`parse_review`、`assertEqual`、`len`


<a id="fn-5"></a>
### `ParseReviewCase.test_generated_id_uses_stage_tail`

- **定义**：`def test_generated_id_uses_stage_tail(self)`
- **定义位置**：`tests/test_m4_mustfix.py:80`（[查看源码](../../../../tests/test_m4_mustfix.py#L80)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：generated id uses stage tail；调用 parse_review、_review、assertEqual
- **主要调用**：`parse_review`、`_review`、`assertEqual`


<a id="fn-6"></a>
### `ParseReviewCase.test_duplicate_id_is_error`

- **定义**：`def test_duplicate_id_is_error(self)`
- **定义位置**：`tests/test_m4_mustfix.py:84`（[查看源码](../../../../tests/test_m4_mustfix.py#L84)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：duplicate id is error；调用 parse_review、_review、_item
- **主要调用**：`parse_review`、`_review`、`_item`、`assertTrue`、`assertIn`、`_errors_text`


<a id="fn-7"></a>
### `ParseReviewCase.test_duplicate_generated_id_avoids_collision`

- **定义**：`def test_duplicate_generated_id_avoids_collision(self)`
- **定义位置**：`tests/test_m4_mustfix.py:89`（[查看源码](../../../../tests/test_m4_mustfix.py#L89)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：duplicate generated id avoids collision；调用 parse_review、_review、_item
- **主要调用**：`parse_review`、`_review`、`_item`、`assertEqual`


<a id="fn-8"></a>
### `ParseReviewCase.test_empty_mustfix_rejected`

- **定义**：`def test_empty_mustfix_rejected(self)`
- **定义位置**：`tests/test_m4_mustfix.py:98`（[查看源码](../../../../tests/test_m4_mustfix.py#L98)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：empty mustfix rejected；调用 parse_review、_review、assertTrue
- **主要调用**：`parse_review`、`_review`、`assertTrue`、`assertEqual`、`assertIn`、`_errors_text`


<a id="fn-9"></a>
### `ParseReviewCase.test_missing_mustfix_field_rejected`

- **定义**：`def test_missing_mustfix_field_rejected(self)`
- **定义位置**：`tests/test_m4_mustfix.py:104`（[查看源码](../../../../tests/test_m4_mustfix.py#L104)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing mustfix field rejected；调用 parse_review、assertTrue、assertEqual
- **主要调用**：`parse_review`、`assertTrue`、`assertEqual`


<a id="fn-10"></a>
### `ParseReviewCase.test_mustfix_not_a_list_rejected`

- **定义**：`def test_mustfix_not_a_list_rejected(self)`
- **定义位置**：`tests/test_m4_mustfix.py:110`（[查看源码](../../../../tests/test_m4_mustfix.py#L110)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：mustfix not a list rejected；调用 parse_review、assertTrue、assertEqual
- **主要调用**：`parse_review`、`assertTrue`、`assertEqual`


<a id="fn-11"></a>
### `ParseReviewCase.test_payload_not_object_rejected`

- **定义**：`def test_payload_not_object_rejected(self)`
- **定义位置**：`tests/test_m4_mustfix.py:115`（[查看源码](../../../../tests/test_m4_mustfix.py#L115)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：payload not object rejected；调用 parse_review、assertTrue、assertEqual
- **主要调用**：`parse_review`、`assertTrue`、`assertEqual`


<a id="fn-12"></a>
### `ParseReviewCase.test_item_not_object_rejected`

- **定义**：`def test_item_not_object_rejected(self)`
- **定义位置**：`tests/test_m4_mustfix.py:120`（[查看源码](../../../../tests/test_m4_mustfix.py#L120)）
- **种类与所属**：方法，属于类 `ParseReviewCase`（[ParseReviewCase](test_m4_mustfix.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：item not object rejected；调用 parse_review、assertTrue
- **主要调用**：`parse_review`、`assertTrue`


<a id="fn-13"></a>
### `CheckResponsesCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_mustfix.py:128`（[查看源码](../../../../tests/test_m4_mustfix.py#L128)）
- **种类与所属**：方法，属于类 `CheckResponsesCase`（[CheckResponsesCase](test_m4_mustfix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `_item`）
- **主要调用**：`_item`


<a id="fn-14"></a>
### `CheckResponsesCase.test_all_answered`

- **定义**：`def test_all_answered(self)`
- **定义位置**：`tests/test_m4_mustfix.py:131`（[查看源码](../../../../tests/test_m4_mustfix.py#L131)）
- **种类与所属**：方法，属于类 `CheckResponsesCase`（[CheckResponsesCase](test_m4_mustfix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：all answered；调用 check_responses、assertTrue、assertEqual
- **主要调用**：`check_responses`、`assertTrue`、`assertEqual`


<a id="fn-15"></a>
### `CheckResponsesCase.test_missing_one_response`

- **定义**：`def test_missing_one_response(self)`
- **定义位置**：`tests/test_m4_mustfix.py:141`（[查看源码](../../../../tests/test_m4_mustfix.py#L141)）
- **种类与所属**：方法，属于类 `CheckResponsesCase`（[CheckResponsesCase](test_m4_mustfix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing one response；调用 check_responses、assertFalse、assertEqual
- **主要调用**：`check_responses`、`assertFalse`、`assertEqual`


<a id="fn-16"></a>
### `CheckResponsesCase.test_rejected_without_evidence`

- **定义**：`def test_rejected_without_evidence(self)`
- **定义位置**：`tests/test_m4_mustfix.py:148`（[查看源码](../../../../tests/test_m4_mustfix.py#L148)）
- **种类与所属**：方法，属于类 `CheckResponsesCase`（[CheckResponsesCase](test_m4_mustfix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：rejected without evidence；调用 check_responses、assertFalse、assertIn
- **主要调用**：`check_responses`、`assertFalse`、`assertIn`、`_errors_text`、`assertEqual`


<a id="fn-17"></a>
### `CheckResponsesCase.test_rejected_without_reason`

- **定义**：`def test_rejected_without_reason(self)`
- **定义位置**：`tests/test_m4_mustfix.py:159`（[查看源码](../../../../tests/test_m4_mustfix.py#L159)）
- **种类与所属**：方法，属于类 `CheckResponsesCase`（[CheckResponsesCase](test_m4_mustfix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：rejected without reason；调用 check_responses、assertFalse、assertIn
- **主要调用**：`check_responses`、`assertFalse`、`assertIn`、`_errors_text`


<a id="fn-18"></a>
### `CheckResponsesCase.test_rejected_with_reason_and_evidence_ok`

- **定义**：`def test_rejected_with_reason_and_evidence_ok(self)`
- **定义位置**：`tests/test_m4_mustfix.py:168`（[查看源码](../../../../tests/test_m4_mustfix.py#L168)）
- **种类与所属**：方法，属于类 `CheckResponsesCase`（[CheckResponsesCase](test_m4_mustfix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：rejected with reason and evidence ok；调用 check_responses、assertTrue、assertEqual
- **主要调用**：`check_responses`、`assertTrue`、`assertEqual`


<a id="fn-19"></a>
### `CheckResponsesCase.test_unknown_id_in_response`

- **定义**：`def test_unknown_id_in_response(self)`
- **定义位置**：`tests/test_m4_mustfix.py:176`（[查看源码](../../../../tests/test_m4_mustfix.py#L176)）
- **种类与所属**：方法，属于类 `CheckResponsesCase`（[CheckResponsesCase](test_m4_mustfix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown id in response；调用 check_responses、assertFalse、assertIn
- **主要调用**：`check_responses`、`assertFalse`、`assertIn`、`_errors_text`


<a id="fn-20"></a>
### `CheckResponsesCase.test_illegal_status`

- **定义**：`def test_illegal_status(self)`
- **定义位置**：`tests/test_m4_mustfix.py:185`（[查看源码](../../../../tests/test_m4_mustfix.py#L185)）
- **种类与所属**：方法，属于类 `CheckResponsesCase`（[CheckResponsesCase](test_m4_mustfix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：illegal status；调用 check_responses、assertFalse、assertIn
- **主要调用**：`check_responses`、`assertFalse`、`assertIn`、`_errors_text`


<a id="fn-21"></a>
### `CheckResponsesCase.test_duplicate_response`

- **定义**：`def test_duplicate_response(self)`
- **定义位置**：`tests/test_m4_mustfix.py:193`（[查看源码](../../../../tests/test_m4_mustfix.py#L193)）
- **种类与所属**：方法，属于类 `CheckResponsesCase`（[CheckResponsesCase](test_m4_mustfix.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：duplicate response；调用 check_responses、assertFalse、assertIn
- **主要调用**：`check_responses`、`assertFalse`、`assertIn`、`_errors_text`


<a id="fn-22"></a>
### `CheckVerdictsCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_mustfix.py:206`（[查看源码](../../../../tests/test_m4_mustfix.py#L206)）
- **种类与所属**：方法，属于类 `CheckVerdictsCase`（[CheckVerdictsCase](test_m4_mustfix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `_item`）
- **主要调用**：`_item`


<a id="fn-23"></a>
### `CheckVerdictsCase.test_all_closed`

- **定义**：`def test_all_closed(self)`
- **定义位置**：`tests/test_m4_mustfix.py:209`（[查看源码](../../../../tests/test_m4_mustfix.py#L209)）
- **种类与所属**：方法，属于类 `CheckVerdictsCase`（[CheckVerdictsCase](test_m4_mustfix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：all closed；调用 check_verdicts、assertTrue、assertEqual
- **主要调用**：`check_verdicts`、`assertTrue`、`assertEqual`


<a id="fn-24"></a>
### `CheckVerdictsCase.test_one_open`

- **定义**：`def test_one_open(self)`
- **定义位置**：`tests/test_m4_mustfix.py:218`（[查看源码](../../../../tests/test_m4_mustfix.py#L218)）
- **种类与所属**：方法，属于类 `CheckVerdictsCase`（[CheckVerdictsCase](test_m4_mustfix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：one open；调用 check_verdicts、assertFalse、assertEqual
- **主要调用**：`check_verdicts`、`assertFalse`、`assertEqual`


<a id="fn-25"></a>
### `CheckVerdictsCase.test_missing_verdict`

- **定义**：`def test_missing_verdict(self)`
- **定义位置**：`tests/test_m4_mustfix.py:226`（[查看源码](../../../../tests/test_m4_mustfix.py#L226)）
- **种类与所属**：方法，属于类 `CheckVerdictsCase`（[CheckVerdictsCase](test_m4_mustfix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing verdict；调用 check_verdicts、assertFalse、assertEqual
- **主要调用**：`check_verdicts`、`assertFalse`、`assertEqual`


<a id="fn-26"></a>
### `CheckVerdictsCase.test_unknown_id`

- **定义**：`def test_unknown_id(self)`
- **定义位置**：`tests/test_m4_mustfix.py:231`（[查看源码](../../../../tests/test_m4_mustfix.py#L231)）
- **种类与所属**：方法，属于类 `CheckVerdictsCase`（[CheckVerdictsCase](test_m4_mustfix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown id；调用 check_verdicts、assertFalse、assertIn
- **主要调用**：`check_verdicts`、`assertFalse`、`assertIn`、`_errors_text`


<a id="fn-27"></a>
### `CheckVerdictsCase.test_illegal_verdict`

- **定义**：`def test_illegal_verdict(self)`
- **定义位置**：`tests/test_m4_mustfix.py:240`（[查看源码](../../../../tests/test_m4_mustfix.py#L240)）
- **种类与所属**：方法，属于类 `CheckVerdictsCase`（[CheckVerdictsCase](test_m4_mustfix.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：illegal verdict；调用 check_verdicts、assertFalse、assertIn
- **主要调用**：`check_verdicts`、`assertFalse`、`assertIn`、`_errors_text`


<a id="fn-28"></a>
### `GateCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_mustfix.py:252`（[查看源码](../../../../tests/test_m4_mustfix.py#L252)）
- **种类与所属**：方法，属于类 `GateCase`（[GateCase](test_m4_mustfix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `_item`）
- **主要调用**：`_item`


<a id="fn-29"></a>
### `GateCase.test_gate_passes`

- **定义**：`def test_gate_passes(self)`
- **定义位置**：`tests/test_m4_mustfix.py:263`（[查看源码](../../../../tests/test_m4_mustfix.py#L263)）
- **种类与所属**：方法，属于类 `GateCase`（[GateCase](test_m4_mustfix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gate passes；调用 gate、assertTrue、assertEqual
- **主要调用**：`gate`、`assertTrue`、`assertEqual`


<a id="fn-30"></a>
### `GateCase.test_gate_blocks_on_unanswered`

- **定义**：`def test_gate_blocks_on_unanswered(self)`
- **定义位置**：`tests/test_m4_mustfix.py:270`（[查看源码](../../../../tests/test_m4_mustfix.py#L270)）
- **种类与所属**：方法，属于类 `GateCase`（[GateCase](test_m4_mustfix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gate blocks on unanswered；调用 gate、assertFalse、assertEqual
- **主要调用**：`gate`、`assertFalse`、`assertEqual`、`assertIn`


<a id="fn-31"></a>
### `GateCase.test_gate_blocks_on_open`

- **定义**：`def test_gate_blocks_on_open(self)`
- **定义位置**：`tests/test_m4_mustfix.py:276`（[查看源码](../../../../tests/test_m4_mustfix.py#L276)）
- **种类与所属**：方法，属于类 `GateCase`（[GateCase](test_m4_mustfix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gate blocks on open；调用 gate、assertFalse、assertEqual
- **主要调用**：`gate`、`assertFalse`、`assertEqual`、`assertIn`


<a id="fn-32"></a>
### `GateCase.test_gate_blocks_on_invalid_response`

- **定义**：`def test_gate_blocks_on_invalid_response(self)`
- **定义位置**：`tests/test_m4_mustfix.py:286`（[查看源码](../../../../tests/test_m4_mustfix.py#L286)）
- **种类与所属**：方法，属于类 `GateCase`（[GateCase](test_m4_mustfix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gate blocks on invalid response；调用 gate、assertFalse、assertIn
- **主要调用**：`gate`、`assertFalse`、`assertIn`


<a id="fn-33"></a>
### `GateCase.test_gate_blocks_on_empty_review`

- **定义**：`def test_gate_blocks_on_empty_review(self)`
- **定义位置**：`tests/test_m4_mustfix.py:295`（[查看源码](../../../../tests/test_m4_mustfix.py#L295)）
- **种类与所属**：方法，属于类 `GateCase`（[GateCase](test_m4_mustfix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gate blocks on empty review；调用 gate、assertFalse、assertTrue
- **主要调用**：`gate`、`assertFalse`、`assertTrue`


<a id="fn-34"></a>
### `GateCase.test_gate_end_to_end_with_generated_ids`

- **定义**：`def test_gate_end_to_end_with_generated_ids(self)`
- **定义位置**：`tests/test_m4_mustfix.py:300`（[查看源码](../../../../tests/test_m4_mustfix.py#L300)）
- **种类与所属**：方法，属于类 `GateCase`（[GateCase](test_m4_mustfix.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gate end to end with generated ids；调用 parse_review、_review、assertEqual
- **主要调用**：`parse_review`、`_review`、`assertEqual`、`gate`、`assertTrue`
