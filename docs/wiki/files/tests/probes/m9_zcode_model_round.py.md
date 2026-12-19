# `tests/probes/m9_zcode_model_round.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_zcode_model_round.py) · 行数 314 · 类 1 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_zcode_model_round.py`
- **语言/类型**：python
- **行数**：314
- **模块用途**：ZCode 切模型后真实一轮（主会话；用户 2026-12-11 拍板绑 GLM-5.3-Flash）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
ZCode 切模型后真实一轮（主会话；用户 2026-12-11 拍板绑 GLM-5.3-Flash）。

在 tests/probes/m9_zcode_round.py 的基础上加一步：会话建好后发
`v4/command` 的 `switchModelConfig` 把模型切到目标，再跑同一轮只读探针，
确认「切得过去」且「切完真的按新模型跑」。

命令形状来源（Antumi 驱动 zcode-app-server.ts，不是我编的）：
  params = {commandId, clientId, sessionId, type, payload, issuedAt, baseRevision}
  type    = "switchModelConfig"
  payload = {provider, model, thought}
三个要点（Antumi 源码注释里写明）：
  1. createSession **不能**带模型：ZCode 4.1 会因为还没给思考强度而整份配置（含模式）丢掉；
  2. thought（思考强度）**必须**是该模型提供的档位之一，缺了 ZCode 4.1 每一轮都会失败；
  3. baseRevision 必须是会话当前 revision；同一个 revision 上发第二条会被判 stale。

不改 platform/ 下任何文件。证据落 tests/probes/logs/m9/zcode-model-round.json。
运行：python3 tests/probes/m9_zcode_model_round.py [模型 id]
退出码：0 跑完（不论成败）；1 脚本自身抛错。
```
</details>

## 依赖导入

`importlib.util`、`json`、`os`、`sys`、`tempfile`、`time`、`uuid`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `HERE` | — | `Path(__file__).resolve().parent` | 32 |
| `ROOT` | — | `HERE.parent.parent` | 33 |
| `_spec` | — | `importlib.util.spec_from_file_location('m9_zcode_round', HERE / 'm9_zcode_round.py')` | 36 |
| `mod` | — | `importlib.util.module_from_spec(_spec)` | 37 |
| `ZCodeProbe` | — | `mod.ZCodeProbe` | 40 |
| `CLIENT_ID` | — | `mod.CLIENT_ID` | 41 |
| `PROMPT` | — | `mod.PROMPT` | 42 |
| `SUBMIT_SERVER` | — | `mod.SUBMIT_SERVER` | 43 |
| `SUBMIT_TOOL_NAME` | — | `mod.SUBMIT_TOOL_NAME` | 44 |
| `ARTIFACT_NAME` | — | `mod.ARTIFACT_NAME` | 45 |
| `PROBE_INPUT_TEXT` | — | `mod.PROBE_INPUT_TEXT` | 46 |
| `_stage_spec` | — | `mod._stage_spec` | 47 |
| `artifact_info` | — | `mod.artifact_info` | 48 |
| `OUT_DIR` | — | `Path(ROOT) / 'tests' / 'probes' / 'logs' / 'm9'` | 50 |
| `DEFAULT_TARGET` | — | `'GLM-5.3-Flash'` | 51 |

## 类与继承

<a id="cls-0"></a>
### `ModelProbe`

- **定义位置**：`tests/probes/m9_zcode_model_round.py:54`（[查看源码](../../../../../tests/probes/m9_zcode_model_round.py#L54)）
- **继承自**：`ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）
- **所属文件**：[`tests/probes/m9_zcode_model_round.py`](m9_zcode_model_round.py.md)
- **作用**：在基类上多盯两样：会话 revision 与当前 config。
- **方法**（3）：`__init__`、`_handle_notification`、`_absorb`

<details><summary>docstring / 说明原文</summary>

```text
在基类上多盯两样：会话 revision 与当前 config。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `ModelProbe.__init__`

- **定义**：`def __init__(self, cwd, env)`
- **定义位置**：`tests/probes/m9_zcode_model_round.py:57`（[查看源码](../../../../../tests/probes/m9_zcode_model_round.py#L57)）
- **种类与所属**：方法，属于类 `ModelProbe`（[ModelProbe](m9_zcode_model_round.py.md#cls-0)）；类基类：`ZCodeProbe`
- **继承/覆盖**：覆盖自 `ZCodeProbe.__init__`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `ModelProbe` 实例
- **主要调用**：`super`


<a id="fn-1"></a>
### `ModelProbe._handle_notification`

- **定义**：`def _handle_notification(self, frame)`
- **定义位置**：`tests/probes/m9_zcode_model_round.py:62`（[查看源码](../../../../../tests/probes/m9_zcode_model_round.py#L62)）
- **种类与所属**：方法，属于类 `ModelProbe`（[ModelProbe](m9_zcode_model_round.py.md#cls-0)）；类基类：`ZCodeProbe`
- **继承/覆盖**：覆盖自 `ZCodeProbe._handle_notification`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 handle notification（主要调用 `super`、`get`、`isinstance`、`_absorb`）
- **主要调用**：`super`、`get`、`isinstance`、`_absorb`


<a id="fn-2"></a>
### `ModelProbe._absorb`

- **定义**：`def _absorb(self, node)`
- **定义位置**：`tests/probes/m9_zcode_model_round.py:77`（[查看源码](../../../../../tests/probes/m9_zcode_model_round.py#L77)）
- **种类与所属**：方法，属于类 `ModelProbe`（[ModelProbe](m9_zcode_model_round.py.md#cls-0)）；类基类：`ZCodeProbe`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `node` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 absorb（主要调用 `isinstance`、`get`）
- **主要调用**：`isinstance`、`get`


<a id="fn-3"></a>
### `pick_model`

- **定义**：`def pick_model(settings, wanted)`
- **定义位置**：`tests/probes/m9_zcode_model_round.py:84`（[查看源码](../../../../../tests/probes/m9_zcode_model_round.py#L84)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `settings` | — | — | 位置参数 | 是 | — |
  | `wanted` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict | None`
- **作用**：从 resume 的 settings 里挑目标模型，返回 (provider, modelId, thought, levels, default)。
- **主要调用**：`get`、`isinstance`、`str`

<details><summary>docstring / 说明原文</summary>

```text
从 resume 的 settings 里挑目标模型，返回 (provider, modelId, thought, levels, default)。
```
</details>


<a id="fn-4"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_zcode_model_round.py:110`（[查看源码](../../../../../tests/probes/m9_zcode_model_round.py#L110)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `finish()`
- **作用**：函数 main（主要调用 `len`、`Path`、`mkdtemp`、`mkdir`；返回 finish()）
- **主要调用**：`len`、`Path`、`mkdtemp`、`mkdir`、`write_text`、`dumps`、`_stage_spec`、`str`、`ModelProbe`、`dict`、`strftime`、`request`


<a id="fn-5"></a>
### `finish`

- **定义**：`def finish(probe, report, out_area, log_dir)`
- **定义位置**：`tests/probes/m9_zcode_model_round.py:269`（[查看源码](../../../../../tests/probes/m9_zcode_model_round.py#L269)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `probe` | — | — | 位置参数 | 是 | — |
  | `report` | — | — | 位置参数 | 是 | — |
  | `out_area` | — | — | 位置参数 | 是 | — |
  | `log_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 finish（主要调用 `artifact_info`、`Path`、`exists`、`read_text`；返回 int）
- **主要调用**：`artifact_info`、`Path`、`exists`、`read_text`、`str`、`count`、`close`、`mkdir`、`write_text`、`dumps`、`print`、`get`
