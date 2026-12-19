# `platform/cli.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../platform/cli.py) · 行数 1328 · 类 1 · 函数/方法 37

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/cli.py`
- **语言/类型**：python
- **行数**：1328
- **模块用途**：Model Cafe 平台命令行（M2 契约第 10 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe 平台命令行（M2 契约第 10 节）。

用法（不要用 python3 -m platform.cli，标准库 platform 会被遮蔽）：

    python3 platform/cli.py init-project <path> [--allow-dirty] [--data-dir <dir>]
    python3 platform/cli.py doctor
    python3 platform/cli.py run-once --project <path> --harness kimi         --prompt-file <file> [--data-dir <dir>] [--timeout <秒>]
    python3 platform/cli.py run --flow <包目录> --project <目录> --binding <platform.toml>         [--data-dir <目录>] [--profiles <目录>] [--allow-dirty] [--allow-unverified]         [--max-stages N] [--input <id>=<文件路径>]         [--sync-url <地址> --sync-token-env <环境变量名>]
    python3 platform/cli.py export <包目录> --out <目录> [--git]
    python3 platform/cli.py import <包目录> [--json] [--profiles DIR] [--binding FILE]

只创建或修改本任务书列出的文件；只用标准库，零依赖。
密钥值不出现在命令行参数、日志与输出里：doctor 只报版本与在不在 PATH。
```
</details>

## 依赖导入

`__future__`、`argparse`、`dataclasses`、`json`、`os`、`shutil`、`subprocess`、`sys`、`pathlib`、`gitops`、`core.errors`、`core.events`、`core.ids`、`host.acp`、`host.dialects.kimi`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_HERE` | — | `Path(__file__).resolve().parent` | 41 |
| `__all__` | — | `['main', 'build_parser']` | 52 |
| `DOCTOR_BINARIES` | — | `('kimi', 'dsh', 'zcode', 'qoderclicn', 'mcode')` | 55 |
| `HARNESSES` | — | `{'kimi': {'argv': ['kimi', 'acp'], 'dialect': lambda: KimiDialect()}}` | 58 |
| `EXTRA_BIN_DIRS` | — | `(Path.home() / '.local' / 'bin',)` | 66 |
| `VERSION_TIMEOUT` | — | `20.0` | 69 |
| `DEFAULT_PROFILES_DIR` | — | `_HERE / 'profiles'` | 639 |
| `DEFAULT_EVIDENCE_DIR` | — | `_HERE.parent / 'tests' / 'probes' / 'logs' / 'm7'` | 642 |

## 类与继承

<a id="cls-0"></a>
### `_RepoContext`

- **定义位置**：`platform/cli.py:1064`（[查看源码](../../../../platform/cli.py#L1064)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/cli.py`](cli.py.md)
- **作用**：把探测结果与路径一起带着走。
- **类属性/常量**：`__slots__` = `('path', 'state')`
- **方法**（1）：`__init__`

<details><summary>docstring / 说明原文</summary>

```text
把探测结果与路径一起带着走。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_resolve_data_dir`

- **定义**：`def _resolve_data_dir(explicit, project = None) -> Path`
- **定义位置**：`platform/cli.py:75`（[查看源码](../../../../platform/cli.py#L75)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `explicit` | — | — | 位置参数 | 是 | — |
  | `project` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `Path`；静态推断 `Path | 表达式`
- **作用**：data_dir：显式参数 > 环境变量 CAFE_DATA_DIR > 项目目录下的 .cafe。
- **主要调用**：`Path`、`get`、`cwd`

<details><summary>docstring / 说明原文</summary>

```text
data_dir：显式参数 > 环境变量 CAFE_DATA_DIR > 项目目录下的 .cafe。
```
</details>


<a id="fn-1"></a>
### `_resolve_binary`

- **定义**：`def _resolve_binary(name: str)`
- **定义位置**：`platform/cli.py:87`（[查看源码](../../../../platform/cli.py#L87)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 found | str | None`
- **作用**：找可执行文件：先看 PATH，再看 ~/.local/bin。找不到返回 None。
- **主要调用**：`which`、`is_file`、`access`、`str`

<details><summary>docstring / 说明原文</summary>

```text
找可执行文件：先看 PATH，再看 ~/.local/bin。找不到返回 None。
```
</details>


<a id="fn-2"></a>
### `_binary_version`

- **定义**：`def _binary_version(path) -> str`
- **定义位置**：`platform/cli.py:99`（[查看源码](../../../../platform/cli.py#L99)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 变量 line`
- **作用**：跑一次 --version，取第一行；失败返回空串。
- **主要调用**：`run`、`splitlines`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
跑一次 --version，取第一行；失败返回空串。
```
</details>


<a id="fn-3"></a>
### `_dump`

- **定义**：`def _dump(obj) -> str`
- **定义位置**：`platform/cli.py:119`（[查看源码](../../../../platform/cli.py#L119)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `dumps()`
- **作用**：内部辅助 dump（主要调用 `dumps`；返回 dumps()）
- **主要调用**：`dumps`


<a id="fn-4"></a>
### `_read_prompt`

- **定义**：`def _read_prompt(path) -> str`
- **定义位置**：`platform/cli.py:123`（[查看源码](../../../../platform/cli.py#L123)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `read_text()`
- **作用**：内部辅助 read prompt（主要调用 `Path`、`read_text`、`PlatformError`、`str`；返回 read_text()）
- **主要调用**：`Path`、`read_text`、`PlatformError`、`str`
- **可能抛出**：`PlatformError`


<a id="fn-5"></a>
### `_emit_project_events`

- **定义**：`def _emit_project_events(store, baseline, repo_state) -> None`
- **定义位置**：`platform/cli.py:138`（[查看源码](../../../../platform/cli.py#L138)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `baseline` | — | — | 位置参数 | 是 | — |
  | `repo_state` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：项目层事件。顺序：detected → initialized → baseline_committed → dirty_recorded。
- **主要调用**：`append`、`list`

<details><summary>docstring / 说明原文</summary>

```text
项目层事件。顺序：detected → initialized → baseline_committed → dirty_recorded。
```
</details>


<a id="fn-6"></a>
### `cmd_init_project`

- **定义**：`def cmd_init_project(args) -> int`
- **定义位置**：`platform/cli.py:188`（[查看源码](../../../../platform/cli.py#L188)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：函数 cmd init project（主要调用 `Path`、`is_dir`、`PlatformError`、`str`；返回 int）
- **主要调用**：`Path`、`is_dir`、`PlatformError`、`str`、`_resolve_data_dir`、`detect`、`ensure_baseline`、`EventStore`、`append`、`list`、`get`、`close`
- **可能抛出**：`PlatformError`


<a id="fn-7"></a>
### `cmd_doctor`

- **定义**：`def cmd_doctor(args) -> int`
- **定义位置**：`platform/cli.py:230`（[查看源码](../../../../platform/cli.py#L230)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：函数 cmd doctor（主要调用 `append`、`split`、`which`、`_binary_version`；返回 int）
- **主要调用**：`append`、`split`、`which`、`_binary_version`、`_resolve_binary`、`print`、`chr`


<a id="fn-8"></a>
### `cmd_doctor_dispatch`

- **定义**：`def cmd_doctor_dispatch(args) -> int`
- **定义位置**：`platform/cli.py:257`（[查看源码](../../../../platform/cli.py#L257)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `cmd_doctor_flow() | cmd_doctor()`
- **作用**：doctor 的入口：带 --flow 走分享包体检/试跑；否则走原来的本机环境体检。
- **主要调用**：`getattr`、`cmd_doctor_flow`、`cmd_doctor`

<details><summary>docstring / 说明原文</summary>

```text
doctor 的入口：带 --flow 走分享包体检/试跑；否则走原来的本机环境体检。
```
</details>


<a id="fn-9"></a>
### `cmd_run_once`

- **定义**：`def cmd_run_once(args) -> int`
- **定义位置**：`platform/cli.py:264`（[查看源码](../../../../platform/cli.py#L264)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：函数 cmd run once（主要调用 `Path`、`is_dir`、`PlatformError`、`str`；返回 int）
- **主要调用**：`Path`、`is_dir`、`PlatformError`、`str`、`join`、`sorted`、`_resolve_data_dir`、`_read_prompt`、`detect`、`ensure_baseline`、`EventStore`、`new_id`
- **可能抛出**：`PlatformError`


<a id="fn-10"></a>
### `cmd_run`

- **定义**：`def cmd_run(args) -> int`
- **定义位置**：`platform/cli.py:425`（[查看源码](../../../../platform/cli.py#L425)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：按阶段表跑一个工作流（M3 契约第 9 节）。
- **主要调用**：`Path`、`is_dir`、`PlatformError`、`str`、`is_file`、`_resolve_data_dir`、`partition`、`strip`、`_read_prompt`、`run_workflow`、`bool`、`print`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
按阶段表跑一个工作流（M3 契约第 9 节）。
```
</details>


<a id="fn-11"></a>
### `_command_control`

- **定义**：`def _command_control(args)`
- **定义位置**：`platform/cli.py:499`（[查看源码](../../../../platform/cli.py#L499)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：造一个控制面核心（事件中心 + 控制面）。
- **主要调用**：`Path`、`EventStore`、`ControlPlane`

<details><summary>docstring / 说明原文</summary>

```text
造一个控制面核心（事件中心 + 控制面）。
```
</details>


<a id="fn-12"></a>
### `_cmd_command_propose`

- **定义**：`def _cmd_command_propose(args) -> int`
- **定义位置**：`platform/cli.py:508`（[查看源码](../../../../platform/cli.py#L508)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：command propose：读请求文件，提议一条命令。
- **主要调用**：`Path`、`read_text`、`PlatformError`、`str`、`loads`、`isinstance`、`get`、`_command_control`、`propose`、`close`、`print`、`_dump`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
command propose：读请求文件，提议一条命令。
```
</details>


<a id="fn-13"></a>
### `_cmd_command_approve`

- **定义**：`def _cmd_command_approve(args) -> int`
- **定义位置**：`platform/cli.py:548`（[查看源码](../../../../platform/cli.py#L548)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：command approve：人类批准（actor.type 固定 human）。
- **主要调用**：`_command_control`、`approve`、`close`、`print`、`_dump`、`get`

<details><summary>docstring / 说明原文</summary>

```text
command approve：人类批准（actor.type 固定 human）。
```
</details>


<a id="fn-14"></a>
### `_cmd_command_reject`

- **定义**：`def _cmd_command_reject(args) -> int`
- **定义位置**：`platform/cli.py:559`（[查看源码](../../../../platform/cli.py#L559)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：command reject：人类拒绝（actor.type 固定 human）。
- **主要调用**：`_command_control`、`reject`、`close`、`print`、`_dump`、`get`

<details><summary>docstring / 说明原文</summary>

```text
command reject：人类拒绝（actor.type 固定 human）。
```
</details>


<a id="fn-15"></a>
### `_cmd_command_status`

- **定义**：`def _cmd_command_status(args) -> int`
- **定义位置**：`platform/cli.py:570`（[查看源码](../../../../platform/cli.py#L570)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：command status：查一条命令。
- **主要调用**：`_command_control`、`status`、`close`、`print`、`_dump`、`get`

<details><summary>docstring / 说明原文</summary>

```text
command status：查一条命令。
```
</details>


<a id="fn-16"></a>
### `_cmd_command_serve`

- **定义**：`def _cmd_command_serve(args) -> int`
- **定义位置**：`platform/cli.py:581`（[查看源码](../../../../platform/cli.py#L581)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：command serve：起控制面 HTTP 服务（只绑 127.0.0.1）。
- **主要调用**：`PlatformError`、`_command_control`、`ControlPlaneServer`、`print`、`_dump`、`serve_forever`、`server_close`、`close`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
command serve：起控制面 HTTP 服务（只绑 127.0.0.1）。
```
</details>


<a id="fn-17"></a>
### `cmd_command`

- **定义**：`def cmd_command(args) -> int`
- **定义位置**：`platform/cli.py:615`（[查看源码](../../../../platform/cli.py#L615)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `handler()`
- **作用**：command 子命令的总入口。
- **主要调用**：`getattr`、`get`、`PlatformError`、`sorted`、`handler`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
command 子命令的总入口。
```
</details>


<a id="fn-18"></a>
### `_resolve_profiles_dir`

- **定义**：`def _resolve_profiles_dir(args) -> Path`
- **定义位置**：`platform/cli.py:645`（[查看源码](../../../../platform/cli.py#L645)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `Path | resolve()`
- **作用**：能力档案目录：显式参数 > 默认 platform/profiles。
- **主要调用**：`getattr`、`Path`、`resolve`

<details><summary>docstring / 说明原文</summary>

```text
能力档案目录：显式参数 > 默认 platform/profiles。
```
</details>


<a id="fn-19"></a>
### `_provider_profile_path`

- **定义**：`def _provider_profile_path(harness, provider, profiles_dir) -> Path`
- **定义位置**：`platform/cli.py:653`（[查看源码](../../../../platform/cli.py#L653)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `表达式`
- **作用**：provider 档案路径：<profiles_dir>/providers/<harness>/<provider>.json。
- **主要调用**：`Path`、`str`

<details><summary>docstring / 说明原文</summary>

```text
provider 档案路径：<profiles_dir>/providers/<harness>/<provider>.json。
```
</details>


<a id="fn-20"></a>
### `_gate_status`

- **定义**：`def _gate_status(profile) -> dict`
- **定义位置**：`platform/cli.py:663`（[查看源码](../../../../platform/cli.py#L663)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：按档案里的 verified 块给四道闸的结论。
- **主要调用**：`list`、`missing_gates`

<details><summary>docstring / 说明原文</summary>

```text
按档案里的 verified 块给四道闸的结论。

口径与 T1 的 missing_gates 一致：只有显式的真值（is True）算过闸。
```
</details>


<a id="fn-21"></a>
### `_evidence_path_for`

- **定义**：`def _evidence_path_for(harness, provider, profiles_dir)`
- **定义位置**：`platform/cli.py:685`（[查看源码](../../../../platform/cli.py#L685)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `strip() | str | None`
- **作用**：证据文件路径：档案里写了就用档案的，否则看默认的探针证据目录。
- **主要调用**：`load_provider_profile`、`isinstance`、`get`、`strip`、`is_file`、`str`

<details><summary>docstring / 说明原文</summary>

```text
证据文件路径：档案里写了就用档案的，否则看默认的探针证据目录。
```
</details>


<a id="fn-22"></a>
### `_cmd_provider_list`

- **定义**：`def _cmd_provider_list(args) -> int`
- **定义位置**：`platform/cli.py:700`（[查看源码](../../../../platform/cli.py#L700)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：provider list：列每个 harness 下的 provider 与四道闸状态。纯读。
- **主要调用**：`_resolve_profiles_dir`、`is_dir`、`sorted`、`iterdir`、`list_providers`、`load_provider_profile`、`_gate_status`、`provider_identity`、`get`、`isinstance`、`strip`、`append`

<details><summary>docstring / 说明原文</summary>

```text
provider list：列每个 harness 下的 provider 与四道闸状态。纯读。
```
</details>


<a id="fn-23"></a>
### `_cmd_provider_gate`

- **定义**：`def _cmd_provider_gate(args) -> int`
- **定义位置**：`platform/cli.py:751`（[查看源码](../../../../platform/cli.py#L751)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：provider gate：打印某个 provider 的四道闸判定与证据路径。纯读。
- **主要调用**：`_resolve_profiles_dir`、`load_provider_profile`、`PlatformError`、`_provider_profile_path`、`str`、`_gate_status`、`provider_identity`、`print`、`_dump`、`get`、`_evidence_path_for`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
provider gate：打印某个 provider 的四道闸判定与证据路径。纯读。
```
</details>


<a id="fn-24"></a>
### `_resolve_binding_path`

- **定义**：`def _resolve_binding_path(args) -> Path`
- **定义位置**：`platform/cli.py:791`（[查看源码](../../../../platform/cli.py#L791)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `Path | 表达式`
- **作用**：本机绑定文件：显式参数 > 环境变量 CAFE_BINDING > 当前目录的 platform.toml。
- **主要调用**：`getattr`、`Path`、`get`、`cwd`

<details><summary>docstring / 说明原文</summary>

```text
本机绑定文件：显式参数 > 环境变量 CAFE_BINDING > 当前目录的 platform.toml。
```
</details>


<a id="fn-25"></a>
### `_cmd_provider_switch`

- **定义**：`def _cmd_provider_switch(args) -> int`
- **定义位置**：`platform/cli.py:802`（[查看源码](../../../../platform/cli.py#L802)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：provider switch：只生成 diff 与提议，**不落盘**（契约第 5 节第 4、5 条）。
- **主要调用**：`_resolve_profiles_dir`、`_resolve_binding_path`、`plan_switch`、`print`、`_dump`

<details><summary>docstring / 说明原文</summary>

```text
provider switch：只生成 diff 与提议，**不落盘**（契约第 5 节第 4、5 条）。
```
</details>


<a id="fn-26"></a>
### `_cmd_provider_stats`

- **定义**：`def _cmd_provider_stats(args) -> int`
- **定义位置**：`platform/cli.py:856`（[查看源码](../../../../platform/cli.py#L856)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：provider stats：按模型身份统计用量。T4 的统计模块没落盘就明说未就绪。
- **主要调用**：`print`、`Path`、`cwd`、`EventStore`、`read`、`close`、`_dump`、`str`、`aggregate`

<details><summary>docstring / 说明原文</summary>

```text
provider stats：按模型身份统计用量。T4 的统计模块没落盘就明说未就绪。
```
</details>


<a id="fn-27"></a>
### `cmd_provider`

- **定义**：`def cmd_provider(args) -> int`
- **定义位置**：`platform/cli.py:878`（[查看源码](../../../../platform/cli.py#L878)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `handler()`
- **作用**：provider 子命令的总入口。
- **主要调用**：`getattr`、`get`、`PlatformError`、`sorted`、`handler`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
provider 子命令的总入口。
```
</details>


<a id="fn-28"></a>
### `cmd_export`

- **定义**：`def cmd_export(args) -> int`
- **定义位置**：`platform/cli.py:900`（[查看源码](../../../../platform/cli.py#L900)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：export：把工作流包导成分享包（不含绑定、密钥与绝对路径）。
- **主要调用**：`Path`、`getattr`、`PlatformError`、`str`、`EventStore`、`_resolve_data_dir`、`export_package`、`bool`、`close`、`print`、`_dump`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
export：把工作流包导成分享包（不含绑定、密钥与绝对路径）。
```
</details>


<a id="fn-29"></a>
### `cmd_import`

- **定义**：`def cmd_import(args) -> int`
- **定义位置**：`platform/cli.py:926`（[查看源码](../../../../platform/cli.py#L926)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：import：导入体检报告。
- **主要调用**：`print`、`build_report`、`Path`、`_resolve_profiles_dir`、`getattr`、`_dump`、`render_text`、`get`

<details><summary>docstring / 说明原文</summary>

```text
import：导入体检报告。

T1 只留骨架：导入模块（platform/share/import_report.py，M8-T2）没落盘时，
打印"导入模块未就绪（等 M8-T2）"并以非零退出。T2 落盘后由 T2 接管这段。
```
</details>


<a id="fn-30"></a>
### `cmd_assistant`

- **定义**：`def cmd_assistant(args) -> int`
- **定义位置**：`platform/cli.py:955`（[查看源码](../../../../platform/cli.py#L955)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `_assistant_serve() | int`
- **作用**：assistant ask / serve：起独立的助手会话（M6-T4）。
- **主要调用**：`getattr`、`_resolve_data_dir`、`_resolve_profiles_dir`、`_resolve_binding_path`、`AssistantSession`、`_assistant_serve`、`bool`、`str`、`print`、`ask`、`_dump`、`get`

<details><summary>docstring / 说明原文</summary>

```text
assistant ask / serve：起独立的助手会话（M6-T4）。
```
</details>


<a id="fn-31"></a>
### `_assistant_serve`

- **定义**：`def _assistant_serve(session, *, as_json = False) -> int`
- **定义位置**：`platform/cli.py:993`（[查看源码](../../../../platform/cli.py#L993)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `session` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `as_json` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：常驻问答：从 stdin 逐行读问题。空行跳过；遇到 EOF 退出。
- **主要调用**：`strip`、`ask`、`print`、`_dump`、`get`

<details><summary>docstring / 说明原文</summary>

```text
常驻问答：从 stdin 逐行读问题。空行跳过；遇到 EOF 退出。
```
</details>


<a id="fn-32"></a>
### `cmd_doctor_flow`

- **定义**：`def cmd_doctor_flow(args) -> int`
- **定义位置**：`platform/cli.py:1012`（[查看源码](../../../../platform/cli.py#L1012)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：doctor --flow <包目录> [--trial]：只打体检报告；--trial 才在临时目录试跑。
- **主要调用**：`Path`、`_resolve_profiles_dir`、`_resolve_binding_path`、`getattr`、`trial`、`print`、`_dump`、`get`、`join`、`build_report`、`render_text`、`any`

<details><summary>docstring / 说明原文</summary>

```text
doctor --flow <包目录> [--trial]：只打体检报告；--trial 才在临时目录试跑。
```
</details>


<a id="fn-33"></a>
### `cmd_workbench`

- **定义**：`def cmd_workbench(args) -> int`
- **定义位置**：`platform/cli.py:1047`（[查看源码](../../../../platform/cli.py#L1047)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `run_server()`
- **作用**：起 Workbench 本地网页服务（只绑 127.0.0.1，默认端口 61903）。
- **主要调用**：`run_server`、`getattr`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
起 Workbench 本地网页服务（只绑 127.0.0.1，默认端口 61903）。
```
</details>


<a id="fn-34"></a>
### `_RepoContext.__init__`

- **定义**：`def __init__(self, path, state)`
- **定义位置**：`platform/cli.py:1069`（[查看源码](../../../../platform/cli.py#L1069)）
- **种类与所属**：方法，属于类 `_RepoContext`（[_RepoContext](cli.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `state` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_RepoContext` 实例


<a id="fn-35"></a>
### `build_parser`

- **定义**：`def build_parser() -> argparse.ArgumentParser`
- **定义位置**：`platform/cli.py:1077`（[查看源码](../../../../platform/cli.py#L1077)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `argparse.ArgumentParser`；静态推断 `变量 parser`
- **作用**：构建 parser（主要调用 `ArgumentParser`、`add_subparsers`、`add_parser`、`add_argument`；返回 变量 parser）
- **主要调用**：`ArgumentParser`、`add_subparsers`、`add_parser`、`add_argument`、`set_defaults`


<a id="fn-36"></a>
### `main`

- **定义**：`def main(argv = None) -> int`
- **定义位置**：`platform/cli.py:1314`（[查看源码](../../../../platform/cli.py#L1314)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `int`；静态推断 `int | func()`
- **作用**：函数 main（主要调用 `build_parser`、`parse_args`、`getattr`、`print_help`；返回 int/func()）
- **主要调用**：`build_parser`、`parse_args`、`getattr`、`print_help`、`func`、`print`、`_dump`、`to_dict`
