# `tests/m5_selfcheck.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/m5_selfcheck.py) · 行数 592 · 类 0 · 函数/方法 14

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/m5_selfcheck.py`
- **语言/类型**：python
- **行数**：592
- **模块用途**：M5 自验（契约五步）。运行：python3 tests/m5_selfcheck.py [--clean]

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M5 自验（契约五步）。运行：python3 tests/m5_selfcheck.py [--clean]

数据写 tests/probes/logs/m5/selfcheck-data/（默认不清，只有 --clean 才清）；
报告写 tests/probes/logs/m5/selfcheck.json。每一步各落一份 stepN.json 证据。
不碰 tests/probes/logs/m2..m4 的任何东西。
```
</details>

## 依赖导入

`__future__`、`argparse`、`json`、`os`、`re`、`shutil`、`socket`、`sys`、`threading`、`time`、`pathlib`、`flowpkg`、`core.errors`、`runner.artifacts`、`runner.state`、`test_m5_service`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 22 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 23 |
| `TESTS_DIR` | — | `ROOT / 'tests'` | 24 |
| `LOG_ROOT` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm5'` | 39 |
| `REPORT_PATH` | — | `LOG_ROOT / 'selfcheck.json'` | 40 |
| `DATA_ROOT` | — | `LOG_ROOT / 'selfcheck-data'` | 41 |
| `PLAN_REVIEW_FIX` | — | `ROOT / 'examples' / 'flow-packages' / 'plan-review-fix'` | 43 |
| `PUBLIC_BINDING` | — | `ROOT / 'examples' / 'platform.toml'` | 44 |
| `KNOWN_EVENT_TYPES` | — | `{'command.proposed', 'command.approved', 'command.denied', 'command.executing', 'command.…` | 47 |
| `SECRET_PATTERNS` | — | `(re.compile('sk-[A-Za-z0-9_\\\\-]{8,}'), re.compile('(?i)\\\\bBearer\\\\s+[A-Za-z0-9\\\\-._~+/]{8…` | 55 |
| `all_event_types` | — | `set()` | 61 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `fresh`

- **定义**：`def fresh(step)`
- **定义位置**：`tests/m5_selfcheck.py:64`（[查看源码](../../../../tests/m5_selfcheck.py#L64)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `step` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `Fixture()`
- **作用**：函数 fresh（主要调用 `exists`、`rmtree`、`mkdir`、`Fixture`；返回 Fixture()）
- **主要调用**：`exists`、`rmtree`、`mkdir`、`Fixture`、`str`


<a id="fn-1"></a>
### `release`

- **定义**：`def release(fx)`
- **定义位置**：`tests/m5_selfcheck.py:72`（[查看源码](../../../../tests/m5_selfcheck.py#L72)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：还原桩、关连接，但**不删数据目录**（证据要留着）。
- **主要调用**：`restore`、`close`

<details><summary>docstring / 说明原文</summary>

```text
还原桩、关连接，但**不删数据目录**（证据要留着）。
```
</details>


<a id="fn-2"></a>
### `record_events`

- **定义**：`def record_events(fx)`
- **定义位置**：`tests/m5_selfcheck.py:84`（[查看源码](../../../../tests/m5_selfcheck.py#L84)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 types`
- **作用**：收集命令域的事件类型（command.* / approval.* / run.cancel_*）。
- **主要调用**：`read`、`update`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
收集命令域的事件类型（command.* / approval.* / run.cancel_*）。

夹具造 run 时落的 binding.loaded、真实 run.start 落的 run.state.changed
是 M2/M3 的运行事件，不在这 13 个命令事件清单里，不能混进来算「越界」。
```
</details>


<a id="fn-3"></a>
### `types_of`

- **定义**：`def types_of(fx, command_id)`
- **定义位置**：`tests/m5_selfcheck.py:96`（[查看源码](../../../../tests/m5_selfcheck.py#L96)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fx` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 types of（主要调用 `read`、`getattr`、`get`；返回 list/生成器）
- **主要调用**：`read`、`getattr`、`get`


<a id="fn-4"></a>
### `do_propose`

- **定义**：`def do_propose(fx, request)`
- **定义位置**：`tests/m5_selfcheck.py:101`（[查看源码](../../../../tests/m5_selfcheck.py#L101)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fx` | — | — | 位置参数 | 是 | — |
  | `request` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：处理 propose（主要调用 `propose`；返回 变量 out）
- **主要调用**：`propose`


<a id="fn-5"></a>
### `step1`

- **定义**：`def step1()`
- **定义位置**：`tests/m5_selfcheck.py:106`（[查看源码](../../../../tests/m5_selfcheck.py#L106)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step1（主要调用 `fresh`、`stub`、`request`、`do_propose`；返回 tuple）
- **主要调用**：`fresh`、`stub`、`request`、`do_propose`、`get`、`execute`、`len`、`approve`、`dict`、`read`、`append`、`record_events`


<a id="fn-6"></a>
### `_conflict_case`

- **定义**：`def _conflict_case(step, request_factory, mutate, revision_fn)`
- **定义位置**：`tests/m5_selfcheck.py:153`（[查看源码](../../../../tests/m5_selfcheck.py#L153)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `step` | — | — | 位置参数 | 是 | — |
  | `request_factory` | — | — | 位置参数 | 是 | — |
  | `mutate` | — | — | 位置参数 | 是 | — |
  | `revision_fn` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 conflict case（主要调用 `fresh`、`stub`、`request_factory`、`do_propose`；返回 tuple）
- **主要调用**：`fresh`、`stub`、`request_factory`、`do_propose`、`get`、`approve`、`dict`、`revision_fn`、`mutate`、`execute`、`read`、`record_events`


<a id="fn-7"></a>
### `step2`

- **定义**：`def step2()`
- **定义位置**：`tests/m5_selfcheck.py:185`（[查看源码](../../../../tests/m5_selfcheck.py#L185)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step2（主要调用 `fresh`、`stub`、`make_run`、`request`；返回 tuple）
- **主要调用**：`fresh`、`stub`、`make_run`、`request`、`do_propose`、`approve`、`dict`、`run_revision`、`Path`、`loads`、`read_text`、`write_text`


<a id="fn-8"></a>
### `step2.<locals>.req_a`

- **定义**：`def req_a(fx = None)`
- **定义位置**：`tests/m5_selfcheck.py:189`（[查看源码](../../../../tests/m5_selfcheck.py#L189)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fx` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 req a


<a id="fn-9"></a>
### `step2.<locals>.a`

- **定义**：`def a()`
- **定义位置**：`tests/m5_selfcheck.py:194`（[查看源码](../../../../tests/m5_selfcheck.py#L194)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 a（主要调用 `fresh`、`stub`、`make_run`、`request`；返回 tuple）
- **主要调用**：`fresh`、`stub`、`make_run`、`request`、`release`


<a id="fn-10"></a>
### `step3`

- **定义**：`def step3()`
- **定义位置**：`tests/m5_selfcheck.py:286`（[查看源码](../../../../tests/m5_selfcheck.py#L286)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step3（主要调用 `fresh`、`stub`、`request`、`do_propose`；返回 tuple）
- **主要调用**：`fresh`、`stub`、`request`、`do_propose`、`approve`、`dict`、`execute`、`get`、`len`、`propose`、`read`、`record_events`


<a id="fn-11"></a>
### `step4`

- **定义**：`def step4()`
- **定义位置**：`tests/m5_selfcheck.py:319`（[查看源码](../../../../tests/m5_selfcheck.py#L319)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step4（主要调用 `fresh`、`stub`、`request`、`do_propose`；返回 tuple）
- **主要调用**：`fresh`、`stub`、`request`、`do_propose`、`approve`、`dict`、`execute`、`check`、`get`、`len`、`record_events`、`release`


<a id="fn-12"></a>
### `step5`

- **定义**：`def step5()`
- **定义位置**：`tests/m5_selfcheck.py:407`（[查看源码](../../../../tests/m5_selfcheck.py#L407)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step5（主要调用 `sorted`、`rglob`、`is_file`、`read_bytes`；返回 tuple）
- **主要调用**：`sorted`、`rglob`、`is_file`、`read_bytes`、`search`、`append`、`str`、`fresh`、`ControlPlaneServer`、`Thread`、`start`、`create_connection`


<a id="fn-13"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`tests/m5_selfcheck.py:544`（[查看源码](../../../../tests/m5_selfcheck.py#L544)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `ArgumentParser`、`add_argument`、`parse_args`、`exists`；返回 int）
- **主要调用**：`ArgumentParser`、`add_argument`、`parse_args`、`exists`、`rmtree`、`mkdir`、`clear`、`time`、`fn`、`type`、`write_text`、`dumps`
