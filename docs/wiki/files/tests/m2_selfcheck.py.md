# `tests/m2_selfcheck.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/m2_selfcheck.py) · 行数 549 · 类 0 · 函数/方法 14

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/m2_selfcheck.py`
- **语言/类型**：python
- **行数**：549
- **模块用途**：M2 自验脚本（契约第 11 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M2 自验脚本（契约第 11 节）。

运行：python3 tests/m2_selfcheck.py

五步：
  1. 临时空目录跑 init-project，断言是 git 仓库、baseline_commit 非空、
     .gitignore 含 .env 与 *.key、dirty_paths 为空。
  2. 同一目录造一个未跟踪文件再跑：不带 --allow-dirty 必须被拒；
     带 --allow-dirty 必须成功且 dirty_paths 含该文件。
  3. run-once 用真实 Kimi 跑一轮：断言 status 为 completed、text 非空、进程已退出。
  4. 事件检查：EventStore.verify 的 ok 为真；seq 严格递增；至少出现
     project.initialized、process.started、acp.initialize.completed、
     acp.session.created、turn.started、turn.completed、process.exited。
  5. 原始帧日志区存在（frames.jsonl），且事件流里没有任何 sk- 开头的串。

第 3 步需要真实额度与网络；失败时把失败原因写进报告，不伪造通过。
第 1、2、4、5 步不依赖第 3 步：步骤 4、5 另有一轮本地假 harness 会话垫底，
所以即使 Kimi 因额度或网络失败，第 1、2、4、5 步依然能独立判定。

报告写到 tests/probes/logs/m2/selfcheck.json。
```
</details>

## 依赖导入

`importlib.util`、`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`time`、`pathlib`、`core.errors`、`core.events`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 35 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 36 |
| `REPORT_PATH` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm2' / 'selfcheck.json'` | 43 |
| `CLI` | — | `PLATFORM_DIR / 'cli.py'` | 44 |
| `REQUIRED_EVENT_TYPES` | — | `('project.initialized', 'process.started', 'acp.initialize.completed', 'acp.session.creat…` | 47 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_load_test_acp_module`

- **定义**：`def _load_test_acp_module()`
- **定义位置**：`tests/m2_selfcheck.py:61`（[查看源码](../../../../tests/m2_selfcheck.py#L61)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `变量 module`
- **作用**：从 tests/test_acp.py 里取假 harness 脚本，不重复写一份。
- **主要调用**：`spec_from_file_location`、`str`、`module_from_spec`、`exec_module`

<details><summary>docstring / 说明原文</summary>

```text
从 tests/test_acp.py 里取假 harness 脚本，不重复写一份。
```
</details>


<a id="fn-1"></a>
### `run_cli`

- **定义**：`def run_cli(args, cwd = None)`
- **定义位置**：`tests/m2_selfcheck.py:70`（[查看源码](../../../../tests/m2_selfcheck.py#L70)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：跑 platform/cli.py，返回 (returncode, stdout, stderr)。
- **主要调用**：`run`、`str`、`list`

<details><summary>docstring / 说明原文</summary>

```text
跑 platform/cli.py，返回 (returncode, stdout, stderr)。
```
</details>


<a id="fn-2"></a>
### `parse_json`

- **定义**：`def parse_json(text)`
- **定义位置**：`tests/m2_selfcheck.py:82`（[查看源码](../../../../tests/m2_selfcheck.py#L82)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `loads() | None`
- **作用**：解析 json（主要调用 `loads`；返回 loads()/None）
- **主要调用**：`loads`


<a id="fn-3"></a>
### `_fail`

- **定义**：`def _fail(msg)`
- **定义位置**：`tests/m2_selfcheck.py:89`（[查看源码](../../../../tests/m2_selfcheck.py#L89)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 fail（主要调用 `AssertionError`）
- **主要调用**：`AssertionError`
- **可能抛出**：`AssertionError`


<a id="fn-4"></a>
### `step1_init_project`

- **定义**：`def step1_init_project(tmp_root, data_dir)`
- **定义位置**：`tests/m2_selfcheck.py:96`（[查看源码](../../../../tests/m2_selfcheck.py#L96)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp_root` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 1 步：空目录 init-project。
- **主要调用**：`Path`、`mkdir`、`run_cli`、`str`、`_fail`、`parse_json`、`isinstance`、`get`、`exists`、`read_text`、`run`

<details><summary>docstring / 说明原文</summary>

```text
第 1 步：空目录 init-project。
```
</details>


<a id="fn-5"></a>
### `step2_dirty_refused`

- **定义**：`def step2_dirty_refused(tmp_root, data_dir)`
- **定义位置**：`tests/m2_selfcheck.py:144`（[查看源码](../../../../tests/m2_selfcheck.py#L144)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp_root` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 2 步：脏工作区不带 --allow-dirty 被拒，带了成功。
- **主要调用**：`Path`、`write_text`、`chr`、`run_cli`、`str`、`_fail`、`parse_json`、`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
第 2 步：脏工作区不带 --allow-dirty 被拒，带了成功。
```
</details>


<a id="fn-6"></a>
### `local_fake_session`

- **定义**：`def local_fake_session(tmp_root, data_dir)`
- **定义位置**：`tests/m2_selfcheck.py:189`（[查看源码](../../../../tests/m2_selfcheck.py#L189)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp_root` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：跑一轮本地假 harness 会话。
- **主要调用**：`_load_test_acp_module`、`Path`、`mkdir`、`chr`、`write_text`、`dict`、`str`、`EventStore`、`new_id`、`AcpSession`、`KimiDialect`、`start`

<details><summary>docstring / 说明原文</summary>

```text
跑一轮本地假 harness 会话。

不需要网络。它的作用是让步骤 4、5 在没有 Kimi 的情况下也能独立判定，
顺便验证 frames.jsonl 的脱敏。
```
</details>


<a id="fn-7"></a>
### `scan_frames`

- **定义**：`def scan_frames(frames_path)`
- **定义位置**：`tests/m2_selfcheck.py:255`（[查看源码](../../../../tests/m2_selfcheck.py#L255)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `frames_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：从原始帧日志里抽出一手事实：握手、update kinds、stopReason。
- **主要调用**：`exists`、`open`、`strip`、`loads`、`get`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
从原始帧日志里抽出一手事实：握手、update kinds、stopReason。
```
</details>


<a id="fn-8"></a>
### `_has_process_exited`

- **定义**：`def _has_process_exited(events_jsonl)`
- **定义位置**：`tests/m2_selfcheck.py:304`（[查看源码](../../../../tests/m2_selfcheck.py#L304)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events_jsonl` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：事件镜像里有没有 process.exited。
- **主要调用**：`exists`、`open`、`strip`、`loads`、`get`

<details><summary>docstring / 说明原文</summary>

```text
事件镜像里有没有 process.exited。
```
</details>


<a id="fn-9"></a>
### `step3_kimi_run`

- **定义**：`def step3_kimi_run(tmp_root, data_dir)`
- **定义位置**：`tests/m2_selfcheck.py:325`（[查看源码](../../../../tests/m2_selfcheck.py#L325)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp_root` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 details`
- **作用**：第 3 步：真实 Kimi 跑一轮。失败要写清原因与错误分类。
- **主要调用**：`Path`、`mkdir`、`write_text`、`time`、`run_cli`、`str`、`parse_json`、`round`、`get`、`scan_frames`、`_has_process_exited`

<details><summary>docstring / 说明原文</summary>

```text
第 3 步：真实 Kimi 跑一轮。失败要写清原因与错误分类。
```
</details>


<a id="fn-10"></a>
### `step4_events`

- **定义**：`def step4_events(data_dir)`
- **定义位置**：`tests/m2_selfcheck.py:403`（[查看源码](../../../../tests/m2_selfcheck.py#L403)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 details`
- **作用**：第 4 步：事件库体检。
- **主要调用**：`EventStore`、`str`、`verify`、`read`、`close`、`all`、`zip`、`sorted`、`len`、`get`、`_fail`、`join`

<details><summary>docstring / 说明原文</summary>

```text
第 4 步：事件库体检。
```
</details>


<a id="fn-11"></a>
### `step5_frames_and_secrets`

- **定义**：`def step5_frames_and_secrets(data_dir, fake_info)`
- **定义位置**：`tests/m2_selfcheck.py:435`（[查看源码](../../../../tests/m2_selfcheck.py#L435)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data_dir` | — | — | 位置参数 | 是 | — |
  | `fake_info` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 details`
- **作用**：第 5 步：frames.jsonl 存在，且事件流里没有 sk- 串。
- **主要调用**：`Path`、`sorted`、`glob`、`_fail`、`read_text`、`append`、`str`、`stat`、`get`、`join`

<details><summary>docstring / 说明原文</summary>

```text
第 5 步：frames.jsonl 存在，且事件流里没有 sk- 串。
```
</details>


<a id="fn-12"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`tests/m2_selfcheck.py:468`（[查看源码](../../../../tests/m2_selfcheck.py#L468)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `list`、`mkdtemp`、`join`、`strftime`；返回 int）
- **主要调用**：`list`、`mkdtemp`、`join`、`strftime`、`split`、`record`、`local_fake_session`、`type`、`append`、`print`、`all`、`get`


<a id="fn-13"></a>
### `main.<locals>.record`

- **定义**：`def record(number, name, fn)`
- **定义位置**：`tests/m2_selfcheck.py:482`（[查看源码](../../../../tests/m2_selfcheck.py#L482)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `number` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `fn` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：函数 record（主要调用 `fn`、`str`、`type`、`append`；返回 表达式）
- **主要调用**：`fn`、`str`、`type`、`append`、`print`、`get`
