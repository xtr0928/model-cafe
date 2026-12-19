# `platform/share/trial.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/share/trial.py) · 行数 233 · 类 0 · 函数/方法 4

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/share/trial.py`
- **语言/类型**：python
- **行数**：233
- **模块用途**：试跑（M8-T3）：在临时目录里跑一个只读阶段，确认分享包在本机能通。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
试跑（M8-T3）：在临时目录里跑一个只读阶段，确认分享包在本机能通。

规矩（M8 契约第 5 节）：
- 临时目录：work_root/<随机>/project（git 基线由 gitops.ensure_baseline 建）与
  work_root/<随机>/data（平台数据目录）。**不许碰对方工作区、不许写对方的 data_dir。**
- 只选 mode 为 readonly 的节点（没有就 PRECONDITION_FAILED，不许改成跑写阶段）。
- 先看 T2 报告：有 rejected 角色 → 不许试跑（PRECONDITION_FAILED 并带报告）。
- 落一条 share.trial_finished；失败按 failmatrix 给 failure 与 next_step。
- 零依赖，只用标准库。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`sys`、`tempfile`、`uuid`、`pathlib`、`flowpkg`、`core.errors`、`core.events`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 24 |
| `__all__` | — | `['trial', 'READONLY_MODE']` | 33 |
| `READONLY_MODE` | — | `'readonly'` | 35 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_load_flow_doc`

- **定义**：`def _load_flow_doc(pkg: Path)`
- **定义位置**：`platform/share/trial.py:38`（[查看源码](../../../../../platform/share/trial.py#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `load_json()`
- **作用**：内部辅助 load flow doc（主要调用 `is_file`、`PlatformError`、`str`、`load_json`；返回 load_json()）
- **主要调用**：`is_file`、`PlatformError`、`str`、`load_json`
- **可能抛出**：`PlatformError`


<a id="fn-1"></a>
### `_pick_readonly_node`

- **定义**：`def _pick_readonly_node(flow_doc)`
- **定义位置**：`platform/share/trial.py:56`（[查看源码](../../../../../platform/share/trial.py#L56)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow_doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 node | None`
- **作用**：内部辅助 pick readonly node（主要调用 `isinstance`、`get`、`str`；返回 变量 node/None）
- **主要调用**：`isinstance`、`get`、`str`


<a id="fn-2"></a>
### `_build_trimmed_package`

- **定义**：`def _build_trimmed_package(pkg: Path, node: dict, dest: Path) -> Path`
- **定义位置**：`platform/share/trial.py:64`（[查看源码](../../../../../platform/share/trial.py#L64)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | `Path` | — | 位置参数 | 是 | — |
  | `node` | `dict` | — | 位置参数 | 是 | — |
  | `dest` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 out_pkg`
- **作用**：在临时目录里造一份「只含这个只读节点」的小包。
- **主要调用**：`mkdir`、`_load_flow_doc`、`loads`、`dumps`、`get`、`isinstance`、`PlatformError`、`pop`、`str`、`dict`、`iterdir`、`is_dir`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
在临时目录里造一份「只含这个只读节点」的小包。

上游输入（from_ref）改成外部输入，由调用方用占位文本喂进去；
这样不需要真跑前面的阶段。
```
</details>


<a id="fn-3"></a>
### `trial`

- **定义**：`def trial(pkg_dir, *, binding_path, profiles_dir, work_root = None, events = None) -> dict`
- **定义位置**：`platform/share/trial.py:112`（[查看源码](../../../../../platform/share/trial.py#L112)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg_dir` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `binding_path` | — | — | 仅关键字参数 | 是 | — |
  | `profiles_dir` | — | — | 仅关键字参数 | 是 | — |
  | `work_root` | — | `None` | 仅关键字参数 | 否 | — |
  | `events` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：在临时目录里跑一个只读阶段。返回结论 dict；不写对方工作区。
- **主要调用**：`Path`、`str`、`is_dir`、`PlatformError`、`build_report`、`get`、`join`、`_load_flow_doc`、`_pick_readonly_node`、`mkdir`、`mkdtemp`、`_build_trimmed_package`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
在临时目录里跑一个只读阶段。返回结论 dict；不写对方工作区。
```
</details>
