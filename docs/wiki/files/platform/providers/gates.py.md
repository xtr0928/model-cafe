# `platform/providers/gates.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/providers/gates.py) · 行数 354 · 类 0 · 函数/方法 15

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/providers/gates.py`
- **语言/类型**：python
- **行数**：354
- **模块用途**：四道闸的判定（M7 T2，契约第 4 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
四道闸的判定（M7 T2，契约第 4 节）。

本模块**只判定，不起进程**：给一份探针产出的证据表，判过没过、缺哪几项。
实跑在 providers/probe.py 里。

四道闸与判定口径（契约第 4 节，硬约束 30）：

    tool_calls     真的出现过工具调用事件，每条都有 toolCallId 与 title
    streaming      session/update 分片多于一块、最终文本完整、seq 递增
    context_params 握手拿到 configOptions、参数被接受、模型在清单里
    min_e2e        一轮跑完并落盘产物，sha256 是 64 位十六进制、字节数大于 0

**保守原则**：证据字段缺失、类型不对，或是"未跑"（None／"unknown"／"skipped"），
一律判缺；只有四项全过 passed 才是真。判定不抛异常。

**不许用"模型回答 ok"代替证据**：每一条判定都只看探针写进证据表里的
结构化字段，模型说什么不算数。

只用 Python 3.13 标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`re`、`copy`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['GATE_NAMES', 'judge', 'apply_to_profile']` | 29 |
| `GATE_NAMES` | — | `('tool_calls', 'streaming', 'context_params', 'min_e2e')` | 36 |
| `_NOT_RUN` | — | `(None, 'unknown', 'skipped', 'not_run', 'not-run', 'failed', 'error')` | 39 |
| `_SHA256_RE` | — | `re.compile('^[0-9a-fA-F]{64}$')` | 42 |
| `_SECRET_PATTERNS` | — | `(re.compile('sk-[A-Za-z0-9_\\\\-]{8,}'), re.compile('(?i)\\\\bBearer\\\\s+[A-Za-z0-9\\\\-._~+/]+=…` | 45 |
| `REDACTED` | — | `'***'` | 51 |
| `_STATUS_OK` | — | `('succeeded', 'ok', 'passed', 'completed', 'success')` | 69 |
| `_SEQ_KEYS` | — | `('seq', 'seqs', 'chunk_seq', 'chunk_seqs', 'sequence', 'seq_list')` | 148 |
| `_JUDGES` | — | `(('tool_calls', _judge_tool_calls), ('streaming', _judge_streaming), ('context_params', _…` | 275 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_is_not_run`

- **定义**：`def _is_not_run(value) -> bool`
- **定义位置**：`platform/providers/gates.py:59`（[查看源码](../../../../../platform/providers/gates.py#L59)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：这个值是不是"未跑"。
- **主要调用**：`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
这个值是不是"未跑"。
```
</details>


<a id="fn-1"></a>
### `_status_problem`

- **定义**：`def _status_problem(section)`
- **定义位置**：`platform/providers/gates.py:72`（[查看源码](../../../../../platform/providers/gates.py#L72)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `section` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：证据段的 status 有没有妨碍。
- **主要调用**：`get`、`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
证据段的 status 有没有妨碍。

status 缺省不算妨碍（任务书只对 min_e2e 明确要求 status == "succeeded"）；
status 写了但不是"跑成了"那些值（"unknown"／"skipped" 等），就是没跑成。

返回 (有没有妨碍, 原因)。
```
</details>


<a id="fn-2"></a>
### `_section`

- **定义**：`def _section(evidence, name)`
- **定义位置**：`platform/providers/gates.py:88`（[查看源码](../../../../../platform/providers/gates.py#L88)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `evidence` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 value|None`
- **作用**：取某一道闸的证据段；不是字典就是 None。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
取某一道闸的证据段；不是字典就是 None。
```
</details>


<a id="fn-3"></a>
### `_nonempty`

- **定义**：`def _nonempty(value) -> bool`
- **定义位置**：`platform/providers/gates.py:96`（[查看源码](../../../../../platform/providers/gates.py#L96)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：非空容器／非空字符串。
- **主要调用**：`isinstance`、`len`

<details><summary>docstring / 说明原文</summary>

```text
非空容器／非空字符串。
```
</details>


<a id="fn-4"></a>
### `_is_int`

- **定义**：`def _is_int(value) -> bool`
- **定义位置**：`platform/providers/gates.py:103`（[查看源码](../../../../../platform/providers/gates.py#L103)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：是整数（bool 不算）。
- **主要调用**：`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
是整数（bool 不算）。
```
</details>


<a id="fn-5"></a>
### `_present`

- **定义**：`def _present(value) -> bool`
- **定义位置**：`platform/providers/gates.py:108`（[查看源码](../../../../../platform/providers/gates.py#L108)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：字段存在且有内容：不是 None，空字符串不算。
- **主要调用**：`isinstance`、`bool`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
字段存在且有内容：不是 None，空字符串不算。
```
</details>


<a id="fn-6"></a>
### `_judge_tool_calls`

- **定义**：`def _judge_tool_calls(section)`
- **定义位置**：`platform/providers/gates.py:122`（[查看源码](../../../../../platform/providers/gates.py#L122)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `section` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：tool_calls：真的有工具调用事件，每条都有 toolCallId 与 title。
- **主要调用**：`_status_problem`、`get`、`isinstance`、`enumerate`、`_present`、`len`

<details><summary>docstring / 说明原文</summary>

```text
tool_calls：真的有工具调用事件，每条都有 toolCallId 与 title。

只在文本里说"我会调用工具"不算——那种情况根本没有 tool_call 事件。
```
</details>


<a id="fn-7"></a>
### `_seq_list`

- **定义**：`def _seq_list(section)`
- **定义位置**：`platform/providers/gates.py:151`（[查看源码](../../../../../platform/providers/gates.py#L151)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `section` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 value|None | None`
- **作用**：取 seq 列表；没有就返回 None。
- **主要调用**：`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
取 seq 列表；没有就返回 None。
```
</details>


<a id="fn-8"></a>
### `_judge_streaming`

- **定义**：`def _judge_streaming(section)`
- **定义位置**：`platform/providers/gates.py:160`（[查看源码](../../../../../platform/providers/gates.py#L160)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `section` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：streaming：分片多于一块、最终文本完整、seq 递增。
- **主要调用**：`_status_problem`、`get`、`_is_int`、`_seq_list`、`enumerate`

<details><summary>docstring / 说明原文</summary>

```text
streaming：分片多于一块、最终文本完整、seq 递增。

seq 列表在就用它判递增；探针没写 seq 列表时退回 "seq_monotonic" 标记，
那个标记也必须是显式的 True 才算数。
```
</details>


<a id="fn-9"></a>
### `_judge_context_params`

- **定义**：`def _judge_context_params(section)`
- **定义位置**：`platform/providers/gates.py:201`（[查看源码](../../../../../platform/providers/gates.py#L201)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `section` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：context_params：参数被接受、握手拿到 configOptions、模型在清单里。
- **主要调用**：`_status_problem`、`get`、`_nonempty`、`_judge_applied_model`

<details><summary>docstring / 说明原文</summary>

```text
context_params：参数被接受、握手拿到 configOptions、模型在清单里。

M7-T6（加法）：证据里带 model_requested／model_applied 时，
还要「实际生效的模型等于请求的模型」才算过——声明值不算数。
这两个字段缺省时**维持现有口径**（只看 model_listed）。
```
</details>


<a id="fn-10"></a>
### `_judge_applied_model`

- **定义**：`def _judge_applied_model(section)`
- **定义位置**：`platform/providers/gates.py:227`（[查看源码](../../../../../platform/providers/gates.py#L227)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `section` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：M7-T6：请求的模型与实际生效的模型必须一致。
- **主要调用**：`get`、`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
M7-T6：请求的模型与实际生效的模型必须一致。

两个字段都缺省 → 维持现有口径（通过，交给上面的判定）。
缺一个、或者不相等 → 判缺（不许拿声明值冒充实际生效值）。
applied_ok 存在时也必须是显式真值。
```
</details>


<a id="fn-11"></a>
### `_judge_min_e2e`

- **定义**：`def _judge_min_e2e(section)`
- **定义位置**：`platform/providers/gates.py:255`（[查看源码](../../../../../platform/providers/gates.py#L255)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `section` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：min_e2e：一轮跑完、产物 sha256 是 64 位十六进制、字节数大于 0。
- **主要调用**：`get`、`_is_not_run`、`isinstance`、`match`、`_is_int`

<details><summary>docstring / 说明原文</summary>

```text
min_e2e：一轮跑完、产物 sha256 是 64 位十六进制、字节数大于 0。
```
</details>


<a id="fn-12"></a>
### `judge`

- **定义**：`def judge(evidence) -> dict`
- **定义位置**：`platform/providers/gates.py:288`（[查看源码](../../../../../platform/providers/gates.py#L288)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `evidence` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`；docstring 说明：{"passed": bool, "gates": {闸名: {"ok": bool, "reason": str}}, "missing": [缺项, ...]}   # 按 GATE_NAMES 顺序 evidence 不是 dict 时返回四项全缺，不抛异常。
- **作用**：判定一份证据表。
- **主要调用**：`isinstance`、`list`、`checker`、`_section`、`bool`、`append`

<details><summary>docstring / 说明原文</summary>

```text
判定一份证据表。

返回：

    {"passed": bool,
     "gates": {闸名: {"ok": bool, "reason": str}},
     "missing": [缺项, ...]}   # 按 GATE_NAMES 顺序

evidence 不是 dict 时返回四项全缺，不抛异常。
```
</details>


<a id="fn-13"></a>
### `_scrub_secrets`

- **定义**：`def _scrub_secrets(value)`
- **定义位置**：`platform/providers/gates.py:316`（[查看源码](../../../../../platform/providers/gates.py#L316)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict | list/生成器 | tuple | 变量 out | 变量 value`
- **作用**：把字符串里的密钥样式换成 ***（硬约束 28：档案里只许有环境变量名）。
- **主要调用**：`isinstance`、`_scrub_secrets`、`items`、`tuple`、`sub`

<details><summary>docstring / 说明原文</summary>

```text
把字符串里的密钥样式换成 ***（硬约束 28：档案里只许有环境变量名）。
```
</details>


<a id="fn-14"></a>
### `apply_to_profile`

- **定义**：`def apply_to_profile(profile, verdict, *, verified_by, now) -> dict`
- **定义位置**：`platform/providers/gates.py:332`（[查看源码](../../../../../platform/providers/gates.py#L332)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |
  | `verdict` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `verified_by` | — | — | 仅关键字参数 | 是 | — |
  | `now` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_scrub_secrets()`
- **作用**：把判定结论写进档案，返回**新的** dict（不改传入对象）。
- **主要调用**：`isinstance`、`deepcopy`、`get`、`_scrub_secrets`

<details><summary>docstring / 说明原文</summary>

```text
把判定结论写进档案，返回**新的** dict（不改传入对象）。

写 verified（四道闸名 -> bool）、verified_at=now、verified_by=verified_by，
其余原有字段原样保留。

只有 verdict 里显式 ok 为真的闸才算过闸；verdict 缺项一律记 False
（保守原则）。返回的档案里不许出现密钥值。
```
</details>
