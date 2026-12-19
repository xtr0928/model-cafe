# `tests/m3_selfcheck.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/m3_selfcheck.py) · 行数 798 · 类 0 · 函数/方法 14

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/m3_selfcheck.py`
- **语言/类型**：python
- **行数**：798
- **模块用途**：M3 自验脚本（契约第 10 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M3 自验脚本（契约第 10 节）。

运行：python3 tests/m3_selfcheck.py

五步：

  1. 新示例包 examples/flow-packages/plan-then-review/ 通过 flowpkg 十项校验。
  2. 空项目目录跑 platform run：run 状态 succeeded；两个 stage 都 succeeded；
     每个阶段产物都有 artifact_id、sha256、bytes；result.json 登记与不可变存储里的
     文件重算 sha256 一致；事件 seq 严格递增；状态投影与事件一致。
  3. 产物确实来自工具调用：ACP 帧里有 submit_artifact 的 tool_call，MCP 服务器日志里
     有 tools/call；server 落盘的文件就是被提交的产物；工作区里 Agent 自己写的文件
     没有被当成产物。
  4. 体检拦截：把 flow 的角色 needs 加上未实测能力（readonly）后重跑：默认必须被拒并落
     preflight.blocked；加 --allow-unverified 必须放行并落 preflight.downgraded。
  5. 不可变性：不可变存储里 artifact_id 互不重复；同一个 attempt 重复 collect 不会覆盖
     已有 artifact_id。

第 2、3 步需要真实 Kimi 与额度；失败要写明原因与错误分类，不要伪造通过。
第 1、4、5 步不需要网络（第 4 步用 --max-stages 0，不起真实会话）。

报告写到 tests/probes/logs/m3/selfcheck.json，运行数据写到同目录下的 data/。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sqlite3`、`subprocess`、`sys`、`time`、`pathlib`、`flowpkg`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 36 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 37 |
| `CLI` | — | `PLATFORM_DIR / 'cli.py'` | 43 |
| `PACKAGE` | — | `ROOT / 'examples' / 'flow-packages' / 'plan-then-review'` | 44 |
| `BINDING` | — | `ROOT / 'examples' / 'platform.toml'` | 45 |
| `PROFILES` | — | `PLATFORM_DIR / 'profiles'` | 46 |
| `LOG_ROOT` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm3'` | 47 |
| `REPORT_PATH` | — | `LOG_ROOT / 'selfcheck.json'` | 48 |
| `DATA_ROOT` | — | `LOG_ROOT / 'data'` | 49 |
| `ALLOWED_NEEDS` | — | `('prompt', 'forms')` | 52 |
| `SUBMIT_TOOL` | — | `'submit_artifact'` | 55 |
| `BRIEF` | — | `'做一个最小的待办清单应用。\\n'` | 58 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `run_cli`

- **定义**：`def run_cli(args, cwd = None, timeout = 3600)`
- **定义位置**：`tests/m3_selfcheck.py:64`（[查看源码](../../../../tests/m3_selfcheck.py#L64)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | `None` | 位置参数 | 否 | — |
  | `timeout` | — | `3600` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：跑 platform/cli.py，返回 (returncode, stdout, stderr)。
- **主要调用**：`run`、`str`、`list`

<details><summary>docstring / 说明原文</summary>

```text
跑 platform/cli.py，返回 (returncode, stdout, stderr)。
```
</details>


<a id="fn-1"></a>
### `parse_json`

- **定义**：`def parse_json(text)`
- **定义位置**：`tests/m3_selfcheck.py:77`（[查看源码](../../../../tests/m3_selfcheck.py#L77)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `loads() | None`
- **作用**：解析 json（主要调用 `loads`；返回 loads()/None）
- **主要调用**：`loads`


<a id="fn-2"></a>
### `_fail`

- **定义**：`def _fail(msg)`
- **定义位置**：`tests/m3_selfcheck.py:84`（[查看源码](../../../../tests/m3_selfcheck.py#L84)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 fail（主要调用 `AssertionError`）
- **主要调用**：`AssertionError`
- **可能抛出**：`AssertionError`


<a id="fn-3"></a>
### `_sha256_file`

- **定义**：`def _sha256_file(path)`
- **定义位置**：`tests/m3_selfcheck.py:88`（[查看源码](../../../../tests/m3_selfcheck.py#L88)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `hexdigest()`
- **作用**：内部辅助 sha256 file（主要调用 `sha256`、`open`、`iter`、`update`；返回 hexdigest()）
- **主要调用**：`sha256`、`open`、`iter`、`update`、`hexdigest`


<a id="fn-4"></a>
### `_read_db`

- **定义**：`def _read_db(data_dir)`
- **定义位置**：`tests/m3_selfcheck.py:98`（[查看源码](../../../../tests/m3_selfcheck.py#L98)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：只读打开 platform.db，返回 (events, runs, stages, attempts)。
- **主要调用**：`Path`、`connect`、`dict`、`execute`、`close`

<details><summary>docstring / 说明原文</summary>

```text
只读打开 platform.db，返回 (events, runs, stages, attempts)。
```
</details>


<a id="fn-5"></a>
### `_replay`

- **定义**：`def _replay(events, event_type, key)`
- **定义位置**：`tests/m3_selfcheck.py:119`（[查看源码](../../../../tests/m3_selfcheck.py#L119)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：按事件重放某个对象的状态序列。
- **主要调用**：`get`、`loads`、`append`

<details><summary>docstring / 说明原文</summary>

```text
按事件重放某个对象的状态序列。
```
</details>


<a id="fn-6"></a>
### `step1_package`

- **定义**：`def step1_package()`
- **定义位置**：`tests/m3_selfcheck.py:135`（[查看源码](../../../../tests/m3_selfcheck.py#L135)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 1 步：示例包通过 flowpkg 十项校验。
- **主要调用**：`is_dir`、`_fail`、`validate`、`str`、`join`、`load_json`、`workflow_hash`、`get`、`items`、`list`、`len`

<details><summary>docstring / 说明原文</summary>

```text
第 1 步：示例包通过 flowpkg 十项校验。
```
</details>


<a id="fn-7"></a>
### `step2_run`

- **定义**：`def step2_run()`
- **定义位置**：`tests/m3_selfcheck.py:171`（[查看源码](../../../../tests/m3_selfcheck.py#L171)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `变量 details`
- **作用**：第 2 步：空项目目录跑 platform run，核对状态、产物与事件。
- **主要调用**：`mkdir`、`write_text`、`time`、`run_cli`、`str`、`parse_json`、`round`、`get`、`_fail`、`len`、`Path`、`is_file`

<details><summary>docstring / 说明原文</summary>

```text
第 2 步：空项目目录跑 platform run，核对状态、产物与事件。
```
</details>


<a id="fn-8"></a>
### `step3_tool_call_evidence`

- **定义**：`def step3_tool_call_evidence()`
- **定义位置**：`tests/m3_selfcheck.py:364`（[查看源码](../../../../tests/m3_selfcheck.py#L364)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 3 步：产物来自 MCP 工具调用，不是工作区里 Agent 自己写的文件。
- **主要调用**：`_read_db`、`Path`、`_fail`、`is_file`、`open`、`strip`、`loads`、`get`、`str`、`append`、`isinstance`、`sorted`

<details><summary>docstring / 说明原文</summary>

```text
第 3 步：产物来自 MCP 工具调用，不是工作区里 Agent 自己写的文件。
```
</details>


<a id="fn-9"></a>
### `_copy_package_with_unverified_need`

- **定义**：`def _copy_package_with_unverified_need(dest_root)`
- **定义位置**：`tests/m3_selfcheck.py:512`（[查看源码](../../../../tests/m3_selfcheck.py#L512)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `dest_root` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 target`
- **作用**：复制示例包，给 writer 的 needs 加上未实测能力 readonly，并重出清单。
- **主要调用**：`Path`、`exists`、`rmtree`、`str`、`copytree`、`load_json`、`list`、`open`、`dump`、`write`、`write_manifest`、`validate`

<details><summary>docstring / 说明原文</summary>

```text
复制示例包，给 writer 的 needs 加上未实测能力 readonly，并重出清单。
```
</details>


<a id="fn-10"></a>
### `step4_preflight_gate`

- **定义**：`def step4_preflight_gate()`
- **定义位置**：`tests/m3_selfcheck.py:532`（[查看源码](../../../../tests/m3_selfcheck.py#L532)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 4 步：未实测能力默认被拦，显式放行要留痕。
- **主要调用**：`_copy_package_with_unverified_need`、`exists`、`rmtree`、`str`、`mkdir`、`write_text`、`run_cli`、`parse_json`、`get`、`_fail`、`_read_db`、`loads`

<details><summary>docstring / 说明原文</summary>

```text
第 4 步：未实测能力默认被拦，显式放行要留痕。
```
</details>


<a id="fn-11"></a>
### `step5_immutable`

- **定义**：`def step5_immutable()`
- **定义位置**：`tests/m3_selfcheck.py:630`（[查看源码](../../../../tests/m3_selfcheck.py#L630)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：第 5 步：artifact_id 互不重复；重复 collect 不覆盖已有产物。
- **主要调用**：`Path`、`sorted`、`iterdir`、`is_file`、`parse_json`、`read_text`、`append`、`get`、`_fail`、`len`、`set`、`_sha256_file`

<details><summary>docstring / 说明原文</summary>

```text
第 5 步：artifact_id 互不重复；重复 collect 不覆盖已有产物。
```
</details>


<a id="fn-12"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`tests/m3_selfcheck.py:730`（[查看源码](../../../../tests/m3_selfcheck.py#L730)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `list`、`strftime`、`split`、`str`；返回 int）
- **主要调用**：`list`、`strftime`、`split`、`str`、`exists`、`rmtree`、`mkdir`、`record`、`append`、`print`、`all`、`get`


<a id="fn-13"></a>
### `main.<locals>.record`

- **定义**：`def record(number, name, fn)`
- **定义位置**：`tests/m3_selfcheck.py:743`（[查看源码](../../../../tests/m3_selfcheck.py#L743)）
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
