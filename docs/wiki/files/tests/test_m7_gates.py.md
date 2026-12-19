# `tests/test_m7_gates.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m7_gates.py) · 行数 675 · 类 8 · 函数/方法 47

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m7_gates.py`
- **语言/类型**：python
- **行数**：675
- **模块用途**：M7 T2 验收测试：四道闸的判定与探针的证据形状。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7 T2 验收测试：四道闸的判定与探针的证据形状。

夹具一律手写证据表，不依赖实跑：探针实跑由主会话在 M4 收官后单独安排。
本测试也不许在 platform/profiles/providers/ 下建任何文件。

运行：python3 tests/test_m7_gates.py
```
</details>

## 依赖导入

`copy`、`hashlib`、`json`、`os`、`re`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.events`、`providers`、`providers.gates`、`providers.profiles`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 21 |
| `PROFILES_DIR` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 29 |
| `SECRET_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}')` | 32 |
| `TOOL_CALL_UPDATE` | — | `{'sessionUpdate': 'tool_call', 'toolCallId': '0:tool_1', 'title': 'Read', 'kind': 'read',…` | 362 |
| `REAL_CONFIG_OPTIONS` | — | `[{'type': 'select', 'id': 'model', 'name': 'Model', 'category': 'model', 'currentValue':…` | 467 |

## 类与继承

<a id="cls-0"></a>
### `JudgeFullEvidenceTest`

- **定义位置**：`tests/test_m7_gates.py:91`（[查看源码](../../../../tests/test_m7_gates.py#L91)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_gates.py`](test_m7_gates.py.md)
- **作用**：四项齐全 → passed 为真、missing 为空。
- **方法**（2）：`test_01_all_gates_pass`、`test_02_verdict_shape`

<details><summary>docstring / 说明原文</summary>

```text
四项齐全 → passed 为真、missing 为空。
```
</details>


<a id="cls-1"></a>
### `JudgeMissingGateTest`

- **定义位置**：`tests/test_m7_gates.py:114`（[查看源码](../../../../tests/test_m7_gates.py#L114)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_gates.py`](test_m7_gates.py.md)
- **作用**：缺哪道闸就报哪道闸，passed 为假。
- **方法**（14）：`_judge`、`test_03_no_tool_call_events`、`test_04_tool_call_event_missing_fields`、`test_05_single_chunk_is_not_streaming`、`test_06_seq_not_increasing`、`test_07_final_text_complete_string_true`、`test_08_missing_artifact_sha256`、`test_09_short_sha256`、`test_10_zero_bytes`、`test_11_not_run_markers`、`test_12_none_section_is_missing`、`test_13_missing_order_follows_gate_names`、`test_14_evidence_not_dict`、`test_15_judge_does_not_raise`

<details><summary>docstring / 说明原文</summary>

```text
缺哪道闸就报哪道闸，passed 为假。
```
</details>


<a id="cls-2"></a>
### `JudgeStatusOptionalTest`

- **定义位置**：`tests/test_m7_gates.py:214`（[查看源码](../../../../tests/test_m7_gates.py#L214)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_gates.py`](test_m7_gates.py.md)
- **作用**：status 缺省不算缺；只有 min_e2e 明确要求 status == "succeeded"。
- **方法**（3）：`test_31_sections_without_status_still_judge_by_fields`、`test_32_min_e2e_without_status_is_missing`、`test_33_unknown_status_value_is_missing`

<details><summary>docstring / 说明原文</summary>

```text
status 缺省不算缺；只有 min_e2e 明确要求 status == "succeeded"。
```
</details>


<a id="cls-3"></a>
### `LegacyKeyConsistencyTest`

- **定义位置**：`tests/test_m7_gates.py:239`（[查看源码](../../../../tests/test_m7_gates.py#L239)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_gates.py`](test_m7_gates.py.md)
- **作用**：旧键名的 verified 与 gates.judge 口径一致。
- **方法**（3）：`_legacy_profile`、`test_16_full_evidence_same_missing`、`test_17_partial_evidence_same_missing`

<details><summary>docstring / 说明原文</summary>

```text
旧键名的 verified 与 gates.judge 口径一致。
```
</details>


<a id="cls-4"></a>
### `ApplyToProfileTest`

- **定义位置**：`tests/test_m7_gates.py:287`（[查看源码](../../../../tests/test_m7_gates.py#L287)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_gates.py`](test_m7_gates.py.md)
- **作用**：apply_to_profile：不改传入对象、字段齐全、不写密钥。
- **方法**（4）：`test_18_does_not_mutate_input`、`test_19_result_shape`、`test_20_partial_verdict_records_false`、`test_21_no_secret_in_result`

<details><summary>docstring / 说明原文</summary>

```text
apply_to_profile：不改传入对象、字段齐全、不写密钥。
```
</details>


<a id="cls-5"></a>
### `ProbeEvidenceShapeTest`

- **定义位置**：`tests/test_m7_gates.py:378`（[查看源码](../../../../tests/test_m7_gates.py#L378)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_gates.py`](test_m7_gates.py.md)
- **作用**：探针产出的证据表形状必须能被 gates.judge 收口。
- **方法**（7）：`setUp`、`test_22_evidence_file_path_shape`、`test_23_collect_updates_ignores_other_frames`、`test_24_probe_evidence_satisfies_judge`、`test_25_probe_evidence_without_tool_call_is_missing`、`test_26_streaming_single_chunk_not_streaming`、`test_27_context_params_without_config_options`

<details><summary>docstring / 说明原文</summary>

```text
探针产出的证据表形状必须能被 gates.judge 收口。
```
</details>


<a id="cls-6"></a>
### `ContextParamsModelListTest`

- **定义位置**：`tests/test_m7_gates.py:514`（[查看源码](../../../../tests/test_m7_gates.py#L514)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_gates.py`](test_m7_gates.py.md)
- **作用**：模型清单只认 configOptions；档案自证不算证据。
- **方法**（6）：`test_34_real_config_options_model_not_in_list`、`test_35_real_config_options_model_in_list`、`test_36_models_only_contain_config_options_models`、`test_37_no_model_section_is_not_proof`、`test_38_accepted_requires_non_empty_config_options`、`test_39_gate_blocks_when_model_not_listed`

<details><summary>docstring / 说明原文</summary>

```text
模型清单只认 configOptions；档案自证不算证据。
```
</details>


<a id="cls-7"></a>
### `ProbeDefaultNoProfileTest`

- **定义位置**：`tests/test_m7_gates.py:600`（[查看源码](../../../../tests/test_m7_gates.py#L600)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_gates.py`](test_m7_gates.py.md)
- **作用**：探针默认不写 provider 档案。
- **方法**（4）：`setUp`、`test_28_write_profile_defaults_to_false`、`test_29_no_profile_written_and_event_logged`、`test_30_no_profile_written_even_with_write_profile_when_gates_missing`

<details><summary>docstring / 说明原文</summary>

```text
探针默认不写 provider 档案。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `full_evidence`

- **定义**：`def full_evidence()`
- **定义位置**：`tests/test_m7_gates.py:35`（[查看源码](../../../../tests/test_m7_gates.py#L35)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：四项齐全的证据表（手写夹具）。

<details><summary>docstring / 说明原文</summary>

```text
四项齐全的证据表（手写夹具）。
```
</details>


<a id="fn-1"></a>
### `base_profile`

- **定义**：`def base_profile()`
- **定义位置**：`tests/test_m7_gates.py:72`（[查看源码](../../../../tests/test_m7_gates.py#L72)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：一份合成档案：provider 身份 + 旧键名的 verified。

<details><summary>docstring / 说明原文</summary>

```text
一份合成档案：provider 身份 + 旧键名的 verified。
```
</details>


<a id="fn-2"></a>
### `JudgeFullEvidenceTest.test_01_all_gates_pass`

- **定义**：`def test_01_all_gates_pass(self)`
- **定义位置**：`tests/test_m7_gates.py:94`（[查看源码](../../../../tests/test_m7_gates.py#L94)）
- **种类与所属**：方法，属于类 `JudgeFullEvidenceTest`（[JudgeFullEvidenceTest](test_m7_gates.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 all gates pass；调用 judge、full_evidence、assertTrue
- **主要调用**：`judge`、`full_evidence`、`assertTrue`、`assertEqual`、`sorted`、`assertIs`


<a id="fn-3"></a>
### `JudgeFullEvidenceTest.test_02_verdict_shape`

- **定义**：`def test_02_verdict_shape(self)`
- **定义位置**：`tests/test_m7_gates.py:103`（[查看源码](../../../../tests/test_m7_gates.py#L103)）
- **种类与所属**：方法，属于类 `JudgeFullEvidenceTest`（[JudgeFullEvidenceTest](test_m7_gates.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 verdict shape；调用 judge、full_evidence、assertEqual
- **主要调用**：`judge`、`full_evidence`、`assertEqual`、`set`、`assertIsInstance`、`values`


<a id="fn-4"></a>
### `JudgeMissingGateTest._judge`

- **定义**：`def _judge(self, mutate)`
- **定义位置**：`tests/test_m7_gates.py:117`（[查看源码](../../../../tests/test_m7_gates.py#L117)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mutate` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `judge()`
- **作用**：内部辅助 judge（主要调用 `full_evidence`、`mutate`、`judge`；返回 judge()）
- **主要调用**：`full_evidence`、`mutate`、`judge`


<a id="fn-5"></a>
### `JudgeMissingGateTest.test_03_no_tool_call_events`

- **定义**：`def test_03_no_tool_call_events(self)`
- **定义位置**：`tests/test_m7_gates.py:122`（[查看源码](../../../../tests/test_m7_gates.py#L122)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 no tool call events；调用 _judge、assertIn、assertFalse
- **主要调用**：`_judge`、`assertIn`、`assertFalse`


<a id="fn-6"></a>
### `JudgeMissingGateTest.test_04_tool_call_event_missing_fields`

- **定义**：`def test_04_tool_call_event_missing_fields(self)`
- **定义位置**：`tests/test_m7_gates.py:127`（[查看源码](../../../../tests/test_m7_gates.py#L127)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：04 tool call event missing fields；调用 _judge、assertIn、assertFalse
- **主要调用**：`_judge`、`assertIn`、`assertFalse`


<a id="fn-7"></a>
### `JudgeMissingGateTest.test_05_single_chunk_is_not_streaming`

- **定义**：`def test_05_single_chunk_is_not_streaming(self)`
- **定义位置**：`tests/test_m7_gates.py:136`（[查看源码](../../../../tests/test_m7_gates.py#L136)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：05 single chunk is not streaming；调用 _judge、assertIn、assertFalse
- **主要调用**：`_judge`、`assertIn`、`assertFalse`


<a id="fn-8"></a>
### `JudgeMissingGateTest.test_06_seq_not_increasing`

- **定义**：`def test_06_seq_not_increasing(self)`
- **定义位置**：`tests/test_m7_gates.py:143`（[查看源码](../../../../tests/test_m7_gates.py#L143)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：06 seq not increasing；调用 _judge、assertIn、assertFalse
- **主要调用**：`_judge`、`assertIn`、`assertFalse`


<a id="fn-9"></a>
### `JudgeMissingGateTest.test_07_final_text_complete_string_true`

- **定义**：`def test_07_final_text_complete_string_true(self)`
- **定义位置**：`tests/test_m7_gates.py:148`（[查看源码](../../../../tests/test_m7_gates.py#L148)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：07 final text complete string true；调用 _judge、assertIn、assertFalse
- **主要调用**：`_judge`、`assertIn`、`assertFalse`


<a id="fn-10"></a>
### `JudgeMissingGateTest.test_08_missing_artifact_sha256`

- **定义**：`def test_08_missing_artifact_sha256(self)`
- **定义位置**：`tests/test_m7_gates.py:155`（[查看源码](../../../../tests/test_m7_gates.py#L155)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：08 missing artifact sha256；调用 _judge、assertIn、assertFalse
- **主要调用**：`_judge`、`assertIn`、`assertFalse`


<a id="fn-11"></a>
### `JudgeMissingGateTest.test_09_short_sha256`

- **定义**：`def test_09_short_sha256(self)`
- **定义位置**：`tests/test_m7_gates.py:160`（[查看源码](../../../../tests/test_m7_gates.py#L160)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：09 short sha256；调用 _judge、assertIn、assertFalse
- **主要调用**：`_judge`、`assertIn`、`assertFalse`


<a id="fn-12"></a>
### `JudgeMissingGateTest.test_10_zero_bytes`

- **定义**：`def test_10_zero_bytes(self)`
- **定义位置**：`tests/test_m7_gates.py:167`（[查看源码](../../../../tests/test_m7_gates.py#L167)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：10 zero bytes；调用 _judge、assertIn、assertFalse
- **主要调用**：`_judge`、`assertIn`、`assertFalse`


<a id="fn-13"></a>
### `JudgeMissingGateTest.test_11_not_run_markers`

- **定义**：`def test_11_not_run_markers(self)`
- **定义位置**：`tests/test_m7_gates.py:172`（[查看源码](../../../../tests/test_m7_gates.py#L172)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：11 not run markers；调用 full_evidence、judge、assertIn
- **主要调用**：`full_evidence`、`judge`、`assertIn`、`assertFalse`


<a id="fn-14"></a>
### `JudgeMissingGateTest.test_12_none_section_is_missing`

- **定义**：`def test_12_none_section_is_missing(self)`
- **定义位置**：`tests/test_m7_gates.py:180`（[查看源码](../../../../tests/test_m7_gates.py#L180)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：12 none section is missing；调用 full_evidence、judge、assertIn
- **主要调用**：`full_evidence`、`judge`、`assertIn`、`assertFalse`


<a id="fn-15"></a>
### `JudgeMissingGateTest.test_13_missing_order_follows_gate_names`

- **定义**：`def test_13_missing_order_follows_gate_names(self)`
- **定义位置**：`tests/test_m7_gates.py:187`（[查看源码](../../../../tests/test_m7_gates.py#L187)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：13 missing order follows gate names；调用 full_evidence、pop、judge
- **主要调用**：`full_evidence`、`pop`、`judge`、`assertEqual`、`list`


<a id="fn-16"></a>
### `JudgeMissingGateTest.test_14_evidence_not_dict`

- **定义**：`def test_14_evidence_not_dict(self)`
- **定义位置**：`tests/test_m7_gates.py:194`（[查看源码](../../../../tests/test_m7_gates.py#L194)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：14 evidence not dict；调用 judge、assertEqual、list
- **主要调用**：`judge`、`assertEqual`、`list`、`assertFalse`、`assertIs`


<a id="fn-17"></a>
### `JudgeMissingGateTest.test_15_judge_does_not_raise`

- **定义**：`def test_15_judge_does_not_raise(self)`
- **定义位置**：`tests/test_m7_gates.py:202`（[查看源码](../../../../tests/test_m7_gates.py#L202)）
- **种类与所属**：方法，属于类 `JudgeMissingGateTest`（[JudgeMissingGateTest](test_m7_gates.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：15 judge does not raise；调用 judge、assertEqual、list
- **主要调用**：`judge`、`assertEqual`、`list`


<a id="fn-18"></a>
### `JudgeStatusOptionalTest.test_31_sections_without_status_still_judge_by_fields`

- **定义**：`def test_31_sections_without_status_still_judge_by_fields(self)`
- **定义位置**：`tests/test_m7_gates.py:217`（[查看源码](../../../../tests/test_m7_gates.py#L217)）
- **种类与所属**：方法，属于类 `JudgeStatusOptionalTest`（[JudgeStatusOptionalTest](test_m7_gates.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：31 sections without status still judge by fields；调用 full_evidence、pop、judge
- **主要调用**：`full_evidence`、`pop`、`judge`、`assertEqual`、`assertTrue`


<a id="fn-19"></a>
### `JudgeStatusOptionalTest.test_32_min_e2e_without_status_is_missing`

- **定义**：`def test_32_min_e2e_without_status_is_missing(self)`
- **定义位置**：`tests/test_m7_gates.py:225`（[查看源码](../../../../tests/test_m7_gates.py#L225)）
- **种类与所属**：方法，属于类 `JudgeStatusOptionalTest`（[JudgeStatusOptionalTest](test_m7_gates.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：32 min e2e without status is missing；调用 full_evidence、pop、judge
- **主要调用**：`full_evidence`、`pop`、`judge`、`assertEqual`、`assertFalse`


<a id="fn-20"></a>
### `JudgeStatusOptionalTest.test_33_unknown_status_value_is_missing`

- **定义**：`def test_33_unknown_status_value_is_missing(self)`
- **定义位置**：`tests/test_m7_gates.py:232`（[查看源码](../../../../tests/test_m7_gates.py#L232)）
- **种类与所属**：方法，属于类 `JudgeStatusOptionalTest`（[JudgeStatusOptionalTest](test_m7_gates.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：33 unknown status value is missing；调用 full_evidence、judge、assertEqual
- **主要调用**：`full_evidence`、`judge`、`assertEqual`


<a id="fn-21"></a>
### `LegacyKeyConsistencyTest._legacy_profile`

- **定义**：`def _legacy_profile(self, evidence)`
- **定义位置**：`tests/test_m7_gates.py:242`（[查看源码](../../../../tests/test_m7_gates.py#L242)）
- **种类与所属**：方法，属于类 `LegacyKeyConsistencyTest`（[LegacyKeyConsistencyTest](test_m7_gates.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `evidence` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 legacy profile（主要调用 `judge`、`base_profile`、`items`；返回 tuple）
- **主要调用**：`judge`、`base_profile`、`items`


<a id="fn-22"></a>
### `LegacyKeyConsistencyTest.test_16_full_evidence_same_missing`

- **定义**：`def test_16_full_evidence_same_missing(self)`
- **定义位置**：`tests/test_m7_gates.py:255`（[查看源码](../../../../tests/test_m7_gates.py#L255)）
- **种类与所属**：方法，属于类 `LegacyKeyConsistencyTest`（[LegacyKeyConsistencyTest](test_m7_gates.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：16 full evidence same missing；调用 full_evidence、_legacy_profile、assertEqual
- **主要调用**：`full_evidence`、`_legacy_profile`、`assertEqual`、`missing_gates`


<a id="fn-23"></a>
### `LegacyKeyConsistencyTest.test_17_partial_evidence_same_missing`

- **定义**：`def test_17_partial_evidence_same_missing(self)`
- **定义位置**：`tests/test_m7_gates.py:261`（[查看源码](../../../../tests/test_m7_gates.py#L261)）
- **种类与所属**：方法，属于类 `LegacyKeyConsistencyTest`（[LegacyKeyConsistencyTest](test_m7_gates.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：17 partial evidence same missing；调用 full_evidence、append、pop
- **主要调用**：`full_evidence`、`append`、`pop`、`_legacy_profile`、`assertEqual`、`missing_gates`


<a id="fn-24"></a>
### `ApplyToProfileTest.test_18_does_not_mutate_input`

- **定义**：`def test_18_does_not_mutate_input(self)`
- **定义位置**：`tests/test_m7_gates.py:290`（[查看源码](../../../../tests/test_m7_gates.py#L290)）
- **种类与所属**：方法，属于类 `ApplyToProfileTest`（[ApplyToProfileTest](test_m7_gates.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：18 does not mutate input；调用 base_profile、deepcopy、apply_to_profile
- **主要调用**：`base_profile`、`deepcopy`、`apply_to_profile`、`judge`、`full_evidence`、`assertEqual`、`assertIsNot`


<a id="fn-25"></a>
### `ApplyToProfileTest.test_19_result_shape`

- **定义**：`def test_19_result_shape(self)`
- **定义位置**：`tests/test_m7_gates.py:302`（[查看源码](../../../../tests/test_m7_gates.py#L302)）
- **种类与所属**：方法，属于类 `ApplyToProfileTest`（[ApplyToProfileTest](test_m7_gates.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：19 result shape；调用 apply_to_profile、base_profile、judge
- **主要调用**：`apply_to_profile`、`base_profile`、`judge`、`full_evidence`、`assertEqual`、`set`、`assertIs`


<a id="fn-26"></a>
### `ApplyToProfileTest.test_20_partial_verdict_records_false`

- **定义**：`def test_20_partial_verdict_records_false(self)`
- **定义位置**：`tests/test_m7_gates.py:319`（[查看源码](../../../../tests/test_m7_gates.py#L319)）
- **种类与所属**：方法，属于类 `ApplyToProfileTest`（[ApplyToProfileTest](test_m7_gates.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：20 partial verdict records false；调用 full_evidence、judge、apply_to_profile
- **主要调用**：`full_evidence`、`judge`、`apply_to_profile`、`base_profile`、`assertIs`


<a id="fn-27"></a>
### `ApplyToProfileTest.test_21_no_secret_in_result`

- **定义**：`def test_21_no_secret_in_result(self)`
- **定义位置**：`tests/test_m7_gates.py:329`（[查看源码](../../../../tests/test_m7_gates.py#L329)）
- **种类与所属**：方法，属于类 `ApplyToProfileTest`（[ApplyToProfileTest](test_m7_gates.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：21 no secret in result；调用 base_profile、apply_to_profile、judge
- **主要调用**：`base_profile`、`apply_to_profile`、`judge`、`full_evidence`、`dumps`、`assertIsNone`、`search`、`assertEqual`


<a id="fn-28"></a>
### `frames_of`

- **定义**：`def frames_of(updates)`
- **定义位置**：`tests/test_m7_gates.py:344`（[查看源码](../../../../tests/test_m7_gates.py#L344)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `updates` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 frames`
- **作用**：把 update 对象包成帧日志记录。
- **主要调用**：`enumerate`、`append`

<details><summary>docstring / 说明原文</summary>

```text
把 update 对象包成帧日志记录。
```
</details>


<a id="fn-29"></a>
### `chunk_update`

- **定义**：`def chunk_update(text)`
- **定义位置**：`tests/test_m7_gates.py:371`（[查看源码](../../../../tests/test_m7_gates.py#L371)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 chunk update（返回 dict）


<a id="fn-30"></a>
### `ProbeEvidenceShapeTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m7_gates.py:381`（[查看源码](../../../../tests/test_m7_gates.py#L381)）
- **种类与所属**：方法，属于类 `ProbeEvidenceShapeTest`（[ProbeEvidenceShapeTest](test_m7_gates.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `TemporaryDirectory`、`addCleanup`、`Path`）
- **主要调用**：`TemporaryDirectory`、`addCleanup`、`Path`


<a id="fn-31"></a>
### `ProbeEvidenceShapeTest.test_22_evidence_file_path_shape`

- **定义**：`def test_22_evidence_file_path_shape(self)`
- **定义位置**：`tests/test_m7_gates.py:386`（[查看源码](../../../../tests/test_m7_gates.py#L386)）
- **种类与所属**：方法，属于类 `ProbeEvidenceShapeTest`（[ProbeEvidenceShapeTest](test_m7_gates.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：22 evidence file path shape；调用 evidence_file_path、assertEqual
- **主要调用**：`evidence_file_path`、`assertEqual`


<a id="fn-32"></a>
### `ProbeEvidenceShapeTest.test_23_collect_updates_ignores_other_frames`

- **定义**：`def test_23_collect_updates_ignores_other_frames(self)`
- **定义位置**：`tests/test_m7_gates.py:390`（[查看源码](../../../../tests/test_m7_gates.py#L390)）
- **种类与所属**：方法，属于类 `ProbeEvidenceShapeTest`（[ProbeEvidenceShapeTest](test_m7_gates.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：23 collect updates ignores other frames；调用 frames_of、chunk_update、append
- **主要调用**：`frames_of`、`chunk_update`、`append`、`collect_updates`、`assertEqual`、`len`


<a id="fn-33"></a>
### `ProbeEvidenceShapeTest.test_24_probe_evidence_satisfies_judge`

- **定义**：`def test_24_probe_evidence_satisfies_judge(self)`
- **定义位置**：`tests/test_m7_gates.py:397`（[查看源码](../../../../tests/test_m7_gates.py#L397)）
- **种类与所属**：方法，属于类 `ProbeEvidenceShapeTest`（[ProbeEvidenceShapeTest](test_m7_gates.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：24 probe evidence satisfies judge；调用 collect_updates、frames_of、chunk_update
- **主要调用**：`collect_updates`、`frames_of`、`chunk_update`、`tool_calls_evidence`、`streaming_evidence`、`context_params_evidence`、`write_bytes`、`min_e2e_evidence`、`judge`、`assertTrue`、`assertEqual`、`sha256`


<a id="fn-34"></a>
### `ProbeEvidenceShapeTest.test_25_probe_evidence_without_tool_call_is_missing`

- **定义**：`def test_25_probe_evidence_without_tool_call_is_missing(self)`
- **定义位置**：`tests/test_m7_gates.py:426`（[查看源码](../../../../tests/test_m7_gates.py#L426)）
- **种类与所属**：方法，属于类 `ProbeEvidenceShapeTest`（[ProbeEvidenceShapeTest](test_m7_gates.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：25 probe evidence without tool call is missing；调用 collect_updates、frames_of、chunk_update
- **主要调用**：`collect_updates`、`frames_of`、`chunk_update`、`tool_calls_evidence`、`streaming_evidence`、`context_params_evidence`、`min_e2e_evidence`、`judge`、`assertIn`、`assertFalse`


<a id="fn-35"></a>
### `ProbeEvidenceShapeTest.test_26_streaming_single_chunk_not_streaming`

- **定义**：`def test_26_streaming_single_chunk_not_streaming(self)`
- **定义位置**：`tests/test_m7_gates.py:449`（[查看源码](../../../../tests/test_m7_gates.py#L449)）
- **种类与所属**：方法，属于类 `ProbeEvidenceShapeTest`（[ProbeEvidenceShapeTest](test_m7_gates.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：26 streaming single chunk not streaming；调用 collect_updates、frames_of、chunk_update
- **主要调用**：`collect_updates`、`frames_of`、`chunk_update`、`streaming_evidence`、`assertEqual`、`judge`、`assertIn`


<a id="fn-36"></a>
### `ProbeEvidenceShapeTest.test_27_context_params_without_config_options`

- **定义**：`def test_27_context_params_without_config_options(self)`
- **定义位置**：`tests/test_m7_gates.py:458`（[查看源码](../../../../tests/test_m7_gates.py#L458)）
- **种类与所属**：方法，属于类 `ProbeEvidenceShapeTest`（[ProbeEvidenceShapeTest](test_m7_gates.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：27 context params without config options；调用 context_params_evidence、assertIs、judge
- **主要调用**：`context_params_evidence`、`assertIs`、`judge`、`assertIn`


<a id="fn-37"></a>
### `ContextParamsModelListTest.test_34_real_config_options_model_not_in_list`

- **定义**：`def test_34_real_config_options_model_not_in_list(self)`
- **定义位置**：`tests/test_m7_gates.py:517`（[查看源码](../../../../tests/test_m7_gates.py#L517)）
- **种类与所属**：方法，属于类 `ContextParamsModelListTest`（[ContextParamsModelListTest](test_m7_gates.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：34 real config options model not in list；调用 context_params_evidence、assertIs、assertNotIn
- **主要调用**：`context_params_evidence`、`assertIs`、`assertNotIn`、`assertEqual`


<a id="fn-38"></a>
### `ContextParamsModelListTest.test_35_real_config_options_model_in_list`

- **定义**：`def test_35_real_config_options_model_in_list(self)`
- **定义位置**：`tests/test_m7_gates.py:529`（[查看源码](../../../../tests/test_m7_gates.py#L529)）
- **种类与所属**：方法，属于类 `ContextParamsModelListTest`（[ContextParamsModelListTest](test_m7_gates.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：35 real config options model in list；调用 context_params_evidence、assertIs、assertIn
- **主要调用**：`context_params_evidence`、`assertIs`、`assertIn`


<a id="fn-39"></a>
### `ContextParamsModelListTest.test_36_models_only_contain_config_options_models`

- **定义**：`def test_36_models_only_contain_config_options_models(self)`
- **定义位置**：`tests/test_m7_gates.py:538`（[查看源码](../../../../tests/test_m7_gates.py#L538)）
- **种类与所属**：方法，属于类 `ContextParamsModelListTest`（[ContextParamsModelListTest](test_m7_gates.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：36 models only contain config options models；调用 context_params_evidence、assertEqual、set
- **主要调用**：`context_params_evidence`、`assertEqual`、`set`、`assertNotIn`


<a id="fn-40"></a>
### `ContextParamsModelListTest.test_37_no_model_section_is_not_proof`

- **定义**：`def test_37_no_model_section_is_not_proof(self)`
- **定义位置**：`tests/test_m7_gates.py:555`（[查看源码](../../../../tests/test_m7_gates.py#L555)）
- **种类与所属**：方法，属于类 `ContextParamsModelListTest`（[ContextParamsModelListTest](test_m7_gates.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：37 no model section is not proof；调用 context_params_evidence、assertEqual、assertIs
- **主要调用**：`context_params_evidence`、`assertEqual`、`assertIs`


<a id="fn-41"></a>
### `ContextParamsModelListTest.test_38_accepted_requires_non_empty_config_options`

- **定义**：`def test_38_accepted_requires_non_empty_config_options(self)`
- **定义位置**：`tests/test_m7_gates.py:569`（[查看源码](../../../../tests/test_m7_gates.py#L569)）
- **种类与所属**：方法，属于类 `ContextParamsModelListTest`（[ContextParamsModelListTest](test_m7_gates.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：38 accepted requires non empty config options；调用 context_params_evidence、assertIs
- **主要调用**：`context_params_evidence`、`assertIs`


<a id="fn-42"></a>
### `ContextParamsModelListTest.test_39_gate_blocks_when_model_not_listed`

- **定义**：`def test_39_gate_blocks_when_model_not_listed(self)`
- **定义位置**：`tests/test_m7_gates.py:586`（[查看源码](../../../../tests/test_m7_gates.py#L586)）
- **种类与所属**：方法，属于类 `ContextParamsModelListTest`（[ContextParamsModelListTest](test_m7_gates.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：39 gate blocks when model not listed；调用 context_params_evidence、full_evidence、judge
- **主要调用**：`context_params_evidence`、`full_evidence`、`judge`、`assertEqual`、`assertFalse`


<a id="fn-43"></a>
### `ProbeDefaultNoProfileTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m7_gates.py:603`（[查看源码](../../../../tests/test_m7_gates.py#L603)）
- **种类与所属**：方法，属于类 `ProbeDefaultNoProfileTest`（[ProbeDefaultNoProfileTest](test_m7_gates.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `TemporaryDirectory`、`addCleanup`、`Path`、`mkdir`）
- **主要调用**：`TemporaryDirectory`、`addCleanup`、`Path`、`mkdir`


<a id="fn-44"></a>
### `ProbeDefaultNoProfileTest.test_28_write_profile_defaults_to_false`

- **定义**：`def test_28_write_profile_defaults_to_false(self)`
- **定义位置**：`tests/test_m7_gates.py:612`（[查看源码](../../../../tests/test_m7_gates.py#L612)）
- **种类与所属**：方法，属于类 `ProbeDefaultNoProfileTest`（[ProbeDefaultNoProfileTest](test_m7_gates.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：28 write profile defaults to false；调用 signature、assertIs
- **主要调用**：`signature`、`assertIs`


<a id="fn-45"></a>
### `ProbeDefaultNoProfileTest.test_29_no_profile_written_and_event_logged`

- **定义**：`def test_29_no_profile_written_and_event_logged(self)`
- **定义位置**：`tests/test_m7_gates.py:618`（[查看源码](../../../../tests/test_m7_gates.py#L618)）
- **种类与所属**：方法，属于类 `ProbeDefaultNoProfileTest`（[ProbeDefaultNoProfileTest](test_m7_gates.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：29 no profile written and event logged；调用 probe、assertFalse、assertIsNone
- **主要调用**：`probe`、`assertFalse`、`assertIsNone`、`assertEqual`、`list`、`Path`、`assertTrue`、`is_file`、`loads`、`read_text`、`EventStore`、`read`


<a id="fn-46"></a>
### `ProbeDefaultNoProfileTest.test_30_no_profile_written_even_with_write_profile_when_gates_missing`

- **定义**：`def test_30_no_profile_written_even_with_write_profile_when_gates_missing(self)`
- **定义位置**：`tests/test_m7_gates.py:661`（[查看源码](../../../../tests/test_m7_gates.py#L661)）
- **种类与所属**：方法，属于类 `ProbeDefaultNoProfileTest`（[ProbeDefaultNoProfileTest](test_m7_gates.py.md#cls-7)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：30 no profile written even with write profile when gates missing；调用 probe、assertFalse
- **主要调用**：`probe`、`assertFalse`
