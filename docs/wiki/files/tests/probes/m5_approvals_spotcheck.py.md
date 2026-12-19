# `tests/probes/m5_approvals_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m5_approvals_spotcheck.py) · 行数 379 · 类 0 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m5_approvals_spotcheck.py`
- **语言/类型**：python
- **行数**：379
- **模块用途**：M5-T2 独立抽查：审批与 revision。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M5-T2 独立抽查：审批与 revision。

不采信子代理自己的测试。按 M5 契约第 5、6 节与第 13.3、13.8 节逐条验：
revision 是状态指纹（改产物／加 Attempt／改门禁／改状态／改绑定／改工作流都要变）、
审批的绑定与一次性、过期、身份、自批、失效留痕。
运行：python3 tests/probes/m5_approvals_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sqlite3`、`sys`、`tempfile`、`core.errors`、`core.events`、`runner.state`、`runner.artifacts`、`control`、`control.approvals`、`control.revision`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 19 |
| `problems` | — | `[]` | 30 |
| `count` | — | `0` | 31 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m5_approvals_spotcheck.py:34`（[查看源码](../../../../../tests/probes/m5_approvals_spotcheck.py#L34)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `cond` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `print`、`append`）
- **主要调用**：`print`、`append`


<a id="fn-1"></a>
### `types_of`

- **定义**：`def types_of(store, after = 0)`
- **定义位置**：`tests/probes/m5_approvals_spotcheck.py:44`（[查看源码](../../../../../tests/probes/m5_approvals_spotcheck.py#L44)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `after` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 types of（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-2"></a>
### `events_of`

- **定义**：`def events_of(store, after = 0)`
- **定义位置**：`tests/probes/m5_approvals_spotcheck.py:48`（[查看源码](../../../../../tests/probes/m5_approvals_spotcheck.py#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `after` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 events of（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-3"></a>
### `make_fixture`

- **定义**：`def make_fixture(tmp)`
- **定义位置**：`tests/probes/m5_approvals_spotcheck.py:52`（[查看源码](../../../../../tests/probes/m5_approvals_spotcheck.py#L52)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：造一个不跑 harness 的 run：一个 stage、一个 attempt、一个产物、一条门禁事件。
- **主要调用**：`join`、`EventStore`、`StateStore`、`ArtifactStore`、`open`、`write`、`create_run`、`transition_run`、`create_stage`、`create_attempt`、`append`、`stage_area`

<details><summary>docstring / 说明原文</summary>

```text
造一个不跑 harness 的 run：一个 stage、一个 attempt、一个产物、一条门禁事件。
```
</details>


<a id="fn-4"></a>
### `base_request`

- **定义**：`def base_request(**over)`
- **定义位置**：`tests/probes/m5_approvals_spotcheck.py:90`（[查看源码](../../../../../tests/probes/m5_approvals_spotcheck.py#L90)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**over` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 req`
- **作用**：函数 base request（主要调用 `update`；返回 变量 req）
- **主要调用**：`update`


<a id="fn-5"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m5_approvals_spotcheck.py:106`（[查看源码](../../../../../tests/probes/m5_approvals_spotcheck.py#L106)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `mkdtemp`、`make_fixture`、`RevisionReader`、`CommandStore`；返回 int）
- **主要调用**：`mkdtemp`、`make_fixture`、`RevisionReader`、`CommandStore`、`ApprovalStore`、`print`、`run_revision`、`check`、`startswith`、`len`、`types_of`、`stage_revision`
