# `tests/probes/m9_zcode_round.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_zcode_round.py) · 行数 375 · 类 1 · 函数/方法 12

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_zcode_round.py`
- **语言/类型**：python
- **行数**：375
- **模块用途**：ZCode 真实一轮（主会话安排；用户充值后重跑）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
ZCode 真实一轮（主会话安排；用户充值后重跑）。

目的：验证三件事——
  1. 充值后 ZCode 的额度够不够跑完一轮；
  2. ZCode 实际用的是哪个模型（从 session/resume 的 settings 与帧里读，不猜）；
  3. ZCode 会不会真的调用**平台当前**的提交服务器（submit_artifact），产物有没有落盘。

协议形状来源（不凭印象编）：
  - createSession / subscribe / sendText 的参数形状取自
    reference/repos/antumi/packages/core/src/agents/zcode/fixtures/zcode-session.jsonl（实测夹具）；
  - session/requestRuntimePreferences 必须应答（v6 第 3.5 节）。

不改 platform/ 下任何文件。证据落 tests/probes/logs/m9/zcode-round.json。
运行：python3 tests/probes/m9_zcode_round.py
退出码：0 跑完（不论成败）；1 脚本自身抛错。
```
</details>

## 依赖导入

`hashlib`、`json`、`os`、`queue`、`subprocess`、`sys`、`tempfile`、`threading`、`time`、`uuid`、`pathlib`、`providers.probe`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 32 |
| `CLIENT_ID` | — | `'model-cafe'` | 43 |
| `OUT_DIR` | — | `Path(ROOT) / 'tests' / 'probes' / 'logs' / 'm9'` | 44 |
| `PROMPT` | — | `'只读探针任务，请严格照做：\\n1. 用只读方式读取文件 %s，把内容读出来。\\n2. 调用 %s 工具，把这个文件的正文原样作为参数 artifact（字符串）提交。\\n3.…` | 46 |
| `RUNTIME_PREFS` | — | `{'additionalDirectories': [], 'nativeSearchEnhancementsEnabled': False, 'toolSearchMode':…` | 52 |

## 类与继承

<a id="cls-0"></a>
### `ZCodeProbe`

- **定义位置**：`tests/probes/m9_zcode_round.py:61`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L61)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/probes/m9_zcode_round.py`](m9_zcode_round.py.md)
- **作用**：类 `ZCodeProbe`
- **方法**（9）：`__init__`、`send`、`request`、`_read_stdout`、`_read_stderr`、`_handle_reverse`、`_handle_notification`、`done`、`close`


## 函数与方法

<a id="fn-0"></a>
### `ZCodeProbe.__init__`

- **定义**：`def __init__(self, cwd, env)`
- **定义位置**：`tests/probes/m9_zcode_round.py:62`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L62)）
- **种类与所属**：方法，属于类 `ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `ZCodeProbe` 实例
- **主要调用**：`Popen`、`str`、`Lock`、`Thread`


<a id="fn-1"></a>
### `ZCodeProbe.send`

- **定义**：`def send(self, obj)`
- **定义位置**：`tests/probes/m9_zcode_round.py:86`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L86)）
- **种类与所属**：方法，属于类 `ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 send（主要调用 `write`、`dumps`、`flush`）
- **主要调用**：`write`、`dumps`、`flush`


<a id="fn-2"></a>
### `ZCodeProbe.request`

- **定义**：`def request(self, rid, method, params, timeout = 40.0)`
- **定义位置**：`tests/probes/m9_zcode_round.py:93`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L93)）
- **种类与所属**：方法，属于类 `ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `rid` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `40.0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `get() | None`
- **作用**：方法 request（主要调用 `Queue`、`str`、`send`、`get`；返回 get()/None）
- **主要调用**：`Queue`、`str`、`send`、`get`、`pop`


<a id="fn-3"></a>
### `ZCodeProbe._read_stdout`

- **定义**：`def _read_stdout(self)`
- **定义位置**：`tests/probes/m9_zcode_round.py:105`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L105)）
- **种类与所属**：方法，属于类 `ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 read stdout（主要调用 `strip`、`loads`、`append`、`isinstance`）
- **主要调用**：`strip`、`loads`、`append`、`isinstance`、`get`、`_handle_reverse`、`pop`、`str`、`put`、`_handle_notification`


<a id="fn-4"></a>
### `ZCodeProbe._read_stderr`

- **定义**：`def _read_stderr(self)`
- **定义位置**：`tests/probes/m9_zcode_round.py:127`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L127)）
- **种类与所属**：方法，属于类 `ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 read stderr


<a id="fn-5"></a>
### `ZCodeProbe._handle_reverse`

- **定义**：`def _handle_reverse(self, frame)`
- **定义位置**：`tests/probes/m9_zcode_round.py:131`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L131)）
- **种类与所属**：方法，属于类 `ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 handle reverse（主要调用 `get`、`append`、`sorted`、`send`）
- **主要调用**：`get`、`append`、`sorted`、`send`、`dict`


<a id="fn-6"></a>
### `ZCodeProbe._handle_notification`

- **定义**：`def _handle_notification(self, frame)`
- **定义位置**：`tests/probes/m9_zcode_round.py:145`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L145)）
- **种类与所属**：方法，属于类 `ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `frame` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 handle notification（主要调用 `get`、`isinstance`、`append`、`str`）
- **主要调用**：`get`、`isinstance`、`append`、`str`


<a id="fn-7"></a>
### `ZCodeProbe.done`

- **定义**：`def done(self)`
- **定义位置**：`tests/probes/m9_zcode_round.py:179`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L179)）
- **种类与所属**：方法，属于类 `ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：方法 done（主要调用 `isinstance`、`startswith`；返回 bool）
- **主要调用**：`isinstance`、`startswith`


<a id="fn-8"></a>
### `ZCodeProbe.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/probes/m9_zcode_round.py:185`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L185)）
- **种类与所属**：方法，属于类 `ZCodeProbe`（[ZCodeProbe](m9_zcode_round.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `kill`）
- **主要调用**：`kill`


<a id="fn-9"></a>
### `artifact_info`

- **定义**：`def artifact_info(path)`
- **定义位置**：`tests/probes/m9_zcode_round.py:192`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L192)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 artifact info（主要调用 `Path`、`exists`、`str`、`read_bytes`；返回 dict）
- **主要调用**：`Path`、`exists`、`str`、`read_bytes`、`sha256`、`len`


<a id="fn-10"></a>
### `finish`

- **定义**：`def finish(probe, report, out_area, log_dir)`
- **定义位置**：`tests/probes/m9_zcode_round.py:205`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L205)）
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


<a id="fn-11"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_zcode_round.py:242`（[查看源码](../../../../../tests/probes/m9_zcode_round.py#L242)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `finish()`
- **作用**：函数 main（主要调用 `Path`、`mkdtemp`、`mkdir`、`write_text`；返回 finish()）
- **主要调用**：`Path`、`mkdtemp`、`mkdir`、`write_text`、`dumps`、`_stage_spec`、`str`、`dict`、`ZCodeProbe`、`strftime`、`request`、`uuid4`
