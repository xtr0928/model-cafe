# `platform/providers/probe.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/providers/probe.py) · 行数 766 · 类 0 · 函数/方法 22

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/providers/probe.py`
- **语言/类型**：python
- **行数**：766
- **模块用途**：四道闸的探针：实跑一次，收集证据（M7 T2，契约第 4 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
四道闸的探针：实跑一次，收集证据（M7 T2，契约第 4 节）。

    probe(harness, provider, *, profiles_dir, data_dir, out_dir, timeout_s=600)

产物：

    - 证据表：<out_dir>/<harness>-<provider>-probe.json
    - 事件：provider.gate.checked（payload：harness、provider、model、gates、
      missing、passed、evidence_path）

四道闸可以在同一轮里一起采（省额度），但**判定是分开算的**：
gates.judge 只看证据表里各道闸自己的字段，不许互相顶替。

**探针默认不写 platform/profiles/providers/**：只有显式传 write_profile=True
且四道闸全过时，才把 apply_to_profile 的结果写进
<profiles_dir>/providers/<harness>/<provider>.json。缺任何一项就只留证据与事件。

只用 Python 3.13 标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`sys`、`copy`、`datetime`、`pathlib`、`core.errors`、`core.events`、`host.acp`、`host.dialects`、`providers.gates`、`providers.profiles`、`runner.readonly`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_HERE` | — | `Path(__file__).resolve().parent` | 35 |
| `_PLATFORM_DIR` | — | `str(_HERE.parent)` | 36 |
| `__all__` | — | `['probe', 'evidence_file_path', 'collect_updates', 'tool_calls_evidence', 'streaming_evid…` | 48 |
| `EVENT_TYPE` | — | `'provider.gate.checked'` | 60 |
| `SUBMIT_TOOL_NAME` | — | `'submit_artifact'` | 63 |
| `SUBMIT_TOOL_DESCRIPTION` | — | `'把本阶段的产物提交给平台，只有调用这个工具才算交付。'` | 64 |
| `SUBMIT_SERVER` | — | `Path(_PLATFORM_DIR) / 'mcp' / 'submit_server.py'` | 67 |
| `ARTIFACT_NAME` | — | `'probe-artifact.json'` | 70 |
| `PROBE_INPUT_TEXT` | — | `'probe input line 1\\nprobe input line 2\\nprobe input line 3\\n'` | 73 |
| `PROBE_PROMPT_TEMPLATE` | — | `'只读探针任务，请严格照做：\\n1. 用只读方式读取文件 %s，把内容读出来。\\n2. 调用 %s 工具，把这个文件的正文原样作为参数 artifact（字符串）提交。\\n3.…` | 79 |
| `_UNSET` | — | `object()` | 363 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/providers/probe.py:91`（[查看源码](../../../../../platform/providers/probe.py#L91)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `now()`
- **作用**：内部辅助 now iso（主要调用 `now`；返回 now()）
- **主要调用**：`now`


<a id="fn-1"></a>
### `_is_int`

- **定义**：`def _is_int(value) -> bool`
- **定义位置**：`platform/providers/probe.py:95`（[查看源码](../../../../../platform/providers/probe.py#L95)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：内部辅助 is int（主要调用 `isinstance`；返回 bool）
- **主要调用**：`isinstance`


<a id="fn-2"></a>
### `_write_json`

- **定义**：`def _write_json(path, payload) -> Path`
- **定义位置**：`platform/providers/probe.py:99`（[查看源码](../../../../../platform/providers/probe.py#L99)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 path`
- **作用**：内部辅助 write json（主要调用 `Path`、`mkdir`、`write_text`、`dumps`；返回 变量 path）
- **主要调用**：`Path`、`mkdir`、`write_text`、`dumps`


<a id="fn-3"></a>
### `evidence_file_path`

- **定义**：`def evidence_file_path(out_dir, harness, provider) -> Path`
- **定义位置**：`platform/providers/probe.py:108`（[查看源码](../../../../../platform/providers/probe.py#L108)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `out_dir` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `表达式`
- **作用**：证据文件路径：<out_dir>/<harness>-<provider>-probe.json。
- **主要调用**：`Path`

<details><summary>docstring / 说明原文</summary>

```text
证据文件路径：<out_dir>/<harness>-<provider>-probe.json。
```
</details>


<a id="fn-4"></a>
### `_relative_or_absolute`

- **定义**：`def _relative_or_absolute(path) -> str`
- **定义位置**：`platform/providers/probe.py:113`（[查看源码](../../../../../platform/providers/probe.py#L113)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str`
- **作用**：能相对就相对写进事件，绝对路径兜底。
- **主要调用**：`Path`、`str`、`relative_to`、`cwd`

<details><summary>docstring / 说明原文</summary>

```text
能相对就相对写进事件，绝对路径兜底。
```
</details>


<a id="fn-5"></a>
### `_load_harness_profile`

- **定义**：`def _load_harness_profile(harness, profiles_dir)`
- **定义位置**：`platform/providers/probe.py:127`（[查看源码](../../../../../platform/providers/probe.py#L127)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 data|None`
- **作用**：读 harness 的默认能力档案；没有就返回 None。
- **主要调用**：`Path`、`is_file`、`open`、`load`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
读 harness 的默认能力档案；没有就返回 None。
```
</details>


<a id="fn-6"></a>
### `_find_provider_entry`

- **定义**：`def _find_provider_entry(harness_profile, provider)`
- **定义位置**：`platform/providers/probe.py:140`（[查看源码](../../../../../platform/providers/probe.py#L140)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness_profile` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 item`
- **作用**：从 harness 档案的 providers 列表里找这个 provider。
- **主要调用**：`isinstance`、`get`、`str`

<details><summary>docstring / 说明原文</summary>

```text
从 harness 档案的 providers 列表里找这个 provider。
```
</details>


<a id="fn-7"></a>
### `_resolve_model`

- **定义**：`def _resolve_model(provider_entry, harness_profile) -> str`
- **定义位置**：`platform/providers/probe.py:153`（[查看源码](../../../../../platform/providers/probe.py#L153)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `provider_entry` | — | — | 位置参数 | 是 | — |
  | `harness_profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `strip() | str`
- **作用**：目标模型名。找不到就是 "unknown"。
- **主要调用**：`isinstance`、`get`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
目标模型名。找不到就是 "unknown"。
```
</details>


<a id="fn-8"></a>
### `build_provider_profile`

- **定义**：`def build_provider_profile(harness_profile, provider_entry, model) -> dict`
- **定义位置**：`platform/providers/probe.py:172`（[查看源码](../../../../../platform/providers/probe.py#L172)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness_profile` | — | — | 位置参数 | 是 | — |
  | `provider_entry` | — | — | 位置参数 | 是 | — |
  | `model` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 profile`
- **作用**：由 harness 档案与 provider 条目拼出 provider 档案的底稿。
- **主要调用**：`isinstance`、`deepcopy`、`pop`、`get`、`strip`、`str`

<details><summary>docstring / 说明原文</summary>

```text
由 harness 档案与 provider 条目拼出 provider 档案的底稿。

只带 provider 身份与模型，不带任何密钥值（api_key_env 只写变量名）。
```
</details>


<a id="fn-9"></a>
### `_read_frames`

- **定义**：`def _read_frames(path)`
- **定义位置**：`platform/providers/probe.py:199`（[查看源码](../../../../../platform/providers/probe.py#L199)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 frames`
- **作用**：读帧日志（JSONL）；坏行跳过。
- **主要调用**：`Path`、`is_file`、`open`、`strip`、`loads`、`isinstance`、`append`

<details><summary>docstring / 说明原文</summary>

```text
读帧日志（JSONL）；坏行跳过。
```
</details>


<a id="fn-10"></a>
### `collect_updates`

- **定义**：`def collect_updates(frames) -> list`
- **定义位置**：`platform/providers/probe.py:222`（[查看源码](../../../../../platform/providers/probe.py#L222)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `frames` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 updates`
- **作用**：从帧日志里抽出 session/update 的 update 对象，按到达顺序返回。
- **主要调用**：`isinstance`、`get`、`append`

<details><summary>docstring / 说明原文</summary>

```text
从帧日志里抽出 session/update 的 update 对象，按到达顺序返回。
```
</details>


<a id="fn-11"></a>
### `tool_calls_evidence`

- **定义**：`def tool_calls_evidence(updates) -> dict`
- **定义位置**：`platform/providers/probe.py:244`（[查看源码](../../../../../platform/providers/probe.py#L244)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `updates` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：tool_calls 的证据：数 sessionUpdate == "tool_call" 的事件。
- **主要调用**：`get`、`append`

<details><summary>docstring / 说明原文</summary>

```text
tool_calls 的证据：数 sessionUpdate == "tool_call" 的事件。

只在文字里说"我会调用工具"不算——那种情况没有 tool_call 事件。
```
</details>


<a id="fn-12"></a>
### `_chunk_records`

- **定义**：`def _chunk_records(updates)`
- **定义位置**：`platform/providers/probe.py:269`（[查看源码](../../../../../platform/providers/probe.py#L269)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `updates` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：挑出 agent_message_chunk：文本、seq、以及 seq 的来源。
- **主要调用**：`enumerate`、`get`、`isinstance`、`append`、`_is_int`、`all`、`list`、`range`、`len`

<details><summary>docstring / 说明原文</summary>

```text
挑出 agent_message_chunk：文本、seq、以及 seq 的来源。
```
</details>


<a id="fn-13"></a>
### `streaming_evidence`

- **定义**：`def streaming_evidence(updates, *, turn_status = None, turn_text = None) -> dict`
- **定义位置**：`platform/providers/probe.py:287`（[查看源码](../../../../../platform/providers/probe.py#L287)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `updates` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `turn_status` | — | `None` | 仅关键字参数 | 否 | — |
  | `turn_text` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：streaming 的证据：分片条数、seq、最终文本是否完整。
- **主要调用**：`_chunk_records`、`len`、`join`、`bool`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
streaming 的证据：分片条数、seq、最终文本是否完整。
```
</details>


<a id="fn-14"></a>
### `_models_from_config_options`

- **定义**：`def _models_from_config_options(config_options) -> list`
- **定义位置**：`platform/providers/probe.py:315`（[查看源码](../../../../../platform/providers/probe.py#L315)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `config_options` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 models`
- **作用**：从握手返回的 configOptions 里找模型清单。
- **主要调用**：`isinstance`、`list`、`values`、`get`、`any`、`lower`、`strip`、`append`

<details><summary>docstring / 说明原文</summary>

```text
从握手返回的 configOptions 里找模型清单。

实测形状（Kimi 2.10.0，tests/probes/logs/m7/kimi-moonshot-probe.json）：

    {"type": "select", "id": "model", "name": "Model", "category": "model",
     "currentValue": "kimi-code/k3.1-pro",
     "options": [{"value": "kimi-code/k3", "name": "K3"}, ...]}

只有 id／name／key／category 里带 "model" 的条目才算模型清单；
值取 value／currentValue／current／default，外加 options 里每一项的 value。
```
</details>


<a id="fn-15"></a>
### `context_params_evidence`

- **定义**：`def context_params_evidence(session_result, *, model, provider_models = None, model_applied = _UNSET) -> dict`
- **定义位置**：`platform/providers/probe.py:366`（[查看源码](../../../../../platform/providers/probe.py#L366)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `session_result` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `model` | — | — | 仅关键字参数 | 是 | — |
  | `provider_models` | — | `None` | 仅关键字参数 | 否 | — |
  | `model_applied` | — | `_UNSET` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 evidence`
- **作用**：context_params 的证据：握手拿到的 configOptions 与模型清单。
- **主要调用**：`isinstance`、`get`、`sorted`、`set`、`_models_from_config_options`、`hasattr`、`len`、`bool`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
context_params 的证据：握手拿到的 configOptions 与模型清单。

模型清单**只认 configOptions**。档案自己声明的模型（provider_models）
不是证据：拿它去凑 model_listed 就是自证，违反契约第 4 节的保守原则
（证不出来就是证不出来，判缺）。

所以：
    - configOptions 里有模型清单 -> models_source = "config_options"，
      model_listed 只看档案 model 在不在这个清单里；
    - configOptions 里一个模型都解析不出来 -> models_source = "none"，
      model_listed 一律是 False；provider_models 只作为"档案声明了什么"
      记在 provider_profile_models 里，不参与判定。
```
</details>


<a id="fn-16"></a>
### `min_e2e_evidence`

- **定义**：`def min_e2e_evidence(artifact_path, *, turn_status = None) -> dict`
- **定义位置**：`platform/providers/probe.py:431`（[查看源码](../../../../../platform/providers/probe.py#L431)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `artifact_path` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `turn_status` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：min_e2e 的证据：产物落盘并登记 sha256 与字节数。
- **主要调用**：`Path`、`is_file`、`read_bytes`、`sha256`、`len`、`str`

<details><summary>docstring / 说明原文</summary>

```text
min_e2e 的证据：产物落盘并登记 sha256 与字节数。
```
</details>


<a id="fn-17"></a>
### `_stage_spec`

- **定义**：`def _stage_spec() -> dict`
- **定义位置**：`platform/providers/probe.py:461`（[查看源码](../../../../../platform/providers/probe.py#L461)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：探针用的阶段规格：只暴露平台的提交工具。

<details><summary>docstring / 说明原文</summary>

```text
探针用的阶段规格：只暴露平台的提交工具。
```
</details>


<a id="fn-18"></a>
### `_resolve_dialect`

- **定义**：`def _resolve_dialect(harness, harness_profile)`
- **定义位置**：`platform/providers/probe.py:483`（[查看源码](../../../../../platform/providers/probe.py#L483)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `harness_profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `get_dialect()`
- **作用**：挑 dialect：档案里写了就用它，否则按 harness 名，再兜底 kimi。
- **主要调用**：`isinstance`、`get`、`strip`、`str`、`get_dialect`

<details><summary>docstring / 说明原文</summary>

```text
挑 dialect：档案里写了就用它，否则按 harness 名，再兜底 kimi。
```
</details>


<a id="fn-19"></a>
### `_probe_env`

- **定义**：`def _probe_env(provider_entry, data_dir) -> dict`
- **定义位置**：`platform/providers/probe.py:499`（[查看源码](../../../../../platform/providers/probe.py#L499)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `provider_entry` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 env`
- **作用**：会话环境变量。
- **主要调用**：`dict`、`setdefault`、`str`、`isinstance`、`get`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
会话环境变量。

密钥只从环境变量名取（api_key_env），**值不进日志、不进证据**。
```
</details>


<a id="fn-20"></a>
### `_run_session`

- **定义**：`def _run_session(*, harness, provider, harness_profile, provider_entry, model, data_dir, store, run_id, attempt_id, timeout_s)`
- **定义位置**：`platform/providers/probe.py:515`（[查看源码](../../../../../platform/providers/probe.py#L515)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `harness` | — | — | 仅关键字参数 | 是 | — |
  | `provider` | — | — | 仅关键字参数 | 是 | — |
  | `harness_profile` | — | — | 仅关键字参数 | 是 | — |
  | `provider_entry` | — | — | 仅关键字参数 | 是 | — |
  | `model` | — | — | 仅关键字参数 | 是 | — |
  | `data_dir` | — | — | 仅关键字参数 | 是 | — |
  | `store` | — | — | 仅关键字参数 | 是 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `timeout_s` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：起一轮会话，采四道闸的证据。
- **主要调用**：`Path`、`str`、`mkdir`、`write_text`、`_write_json`、`_stage_spec`、`get`、`isinstance`、`_resolve_dialect`、`strip`、`AcpSession`、`list`

<details><summary>docstring / 说明原文</summary>

```text
起一轮会话，采四道闸的证据。

返回 {"evidence": {...}, "error": str | None}。任何一道没跑成就在
evidence 里写 {"status": "unknown", "reason": ...}，不编数字。
```
</details>


<a id="fn-21"></a>
### `probe`

- **定义**：`def probe(harness, provider, *, profiles_dir, data_dir, out_dir, timeout_s = 600, write_profile = False) -> dict`
- **定义位置**：`platform/providers/probe.py:648`（[查看源码](../../../../../platform/providers/probe.py#L648)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `profiles_dir` | — | — | 仅关键字参数 | 是 | — |
  | `data_dir` | — | — | 仅关键字参数 | 是 | — |
  | `out_dir` | — | — | 仅关键字参数 | 是 | — |
  | `timeout_s` | — | `600` | 仅关键字参数 | 否 | — |
  | `write_profile` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 result`；docstring 说明：{"harness", "provider", "model", "evidence", "verdict", "passed", "missing", "evidence_path", "profile_path", "profile_written"}
- **作用**：实跑四道闸，收集证据，落事件。
- **主要调用**：`Path`、`mkdir`、`evidence_file_path`、`EventStore`、`_load_harness_profile`、`_find_provider_entry`、`_resolve_model`、`_run_session`、`_now_iso`、`judge`、`_write_json`、`append`

<details><summary>docstring / 说明原文</summary>

```text
实跑四道闸，收集证据，落事件。

参数：
    harness / provider   要验的 harness 与 provider
    profiles_dir         能力档案目录（<profiles_dir>/<harness>.json）
    data_dir             事件库与探针临时区（必须是临时目录）
    out_dir              证据落盘目录
    timeout_s            单轮超时
    write_profile        默认 False；只有显式为真且四道闸全过才写档案

返回：
    {"harness", "provider", "model", "evidence", "verdict", "passed",
     "missing", "evidence_path", "profile_path", "profile_written"}
```
</details>
