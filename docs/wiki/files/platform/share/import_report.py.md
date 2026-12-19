# `platform/share/import_report.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/share/import_report.py) · 行数 511 · 类 0 · 函数/方法 10

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/share/import_report.py`
- **语言/类型**：python
- **行数**：511
- **模块用途**：导入体检报告（M8-T2）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
导入体检报告（M8-T2）。

build_report(pkg_dir, *, profiles_dir, binding_path=None, events=None) -> dict
render_text(report) -> str

报告六块（M8 契约第 4 节）：validation / roles / providers / recommendations /
binding_diff / notes。三态（pass／compensated／rejected）直接复用
runner.preflight.evaluate 的判定，**不另造一套口径**。

规矩：
- 导入器一个字节都不许写对方的 platform.toml（硬约束 34）：只出 diff。
- 推荐 provider 只能从**四道闸全过**的档案里选；一个都没有就写「本机没有可用 provider」。
- 读不动的字段写进 notes，不许静默丢。
- 零依赖，只用标准库。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`sys`、`tomllib`、`pathlib`、`types`、`flowpkg`、`core.errors`、`providers.profiles`、`runner`、`share.binding_diff`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 28 |
| `__all__` | — | `['build_report', 'render_text']` | 42 |
| `_NO_PROVIDER` | — | `'本机没有可用 provider'` | 44 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_load_flow_file`

- **定义**：`def _load_flow_file(pkg_dir: Path, notes: list) -> tuple`
- **定义位置**：`platform/share/import_report.py:50`（[查看源码](../../../../../platform/share/import_report.py#L50)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg_dir` | `Path` | — | 位置参数 | 是 | — |
  | `notes` | `list` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple | _load_flow_file()`
- **作用**：返回 (flow_doc 或 None, 来源描述)。读不动就写 notes。
- **主要调用**：`is_file`、`loads`、`read_text`、`PlatformError`、`str`、`_single_file_to_flow`、`_load_flow_file`、`append`、`load_json`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
返回 (flow_doc 或 None, 来源描述)。读不动就写 notes。
```
</details>


<a id="fn-1"></a>
### `_single_file_to_flow`

- **定义**：`def _single_file_to_flow(raw, notes: list) -> dict`
- **定义位置**：`platform/share/import_report.py:78`（[查看源码](../../../../../platform/share/import_report.py#L78)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | — | — | 位置参数 | 是 | — |
  | `notes` | `list` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 flow`
- **作用**：把单文件 flow.platform.toml 尽量翻成 flow.json 的形状。
- **主要调用**：`isinstance`、`append`、`set`、`get`、`add`、`items`、`str`、`dict`、`join`、`sorted`

<details><summary>docstring / 说明原文</summary>

```text
把单文件 flow.platform.toml 尽量翻成 flow.json 的形状。

读不动的字段写 notes，不静默丢。
```
</details>


<a id="fn-2"></a>
### `_harness_profiles`

- **定义**：`def _harness_profiles(profiles_dir) -> list`
- **定义位置**：`platform/share/import_report.py:134`（[查看源码](../../../../../platform/share/import_report.py#L134)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profiles_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list | 变量 names`
- **作用**：profiles_dir 下有哪些 harness 档案（不含 providers 子目录）。
- **主要调用**：`Path`、`is_dir`、`sorted`、`glob`、`append`

<details><summary>docstring / 说明原文</summary>

```text
profiles_dir 下有哪些 harness 档案（不含 providers 子目录）。
```
</details>


<a id="fn-3"></a>
### `scan_providers`

- **定义**：`def scan_providers(profiles_dir) -> list`
- **定义位置**：`platform/share/import_report.py:145`（[查看源码](../../../../../platform/share/import_report.py#L145)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profiles_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：扫本机每个 harness 下的 provider 及其四道闸状态。
- **主要调用**：`Path`、`is_dir`、`sorted`、`iterdir`、`glob`、`load_provider_profile`、`append`、`list`、`provider_identity`、`missing_gates`

<details><summary>docstring / 说明原文</summary>

```text
扫本机每个 harness 下的 provider 及其四道闸状态。
```
</details>


<a id="fn-4"></a>
### `_reference_identity`

- **定义**：`def _reference_identity(flow_doc, role)`
- **定义位置**：`platform/share/import_report.py:183`（[查看源码](../../../../../platform/share/import_report.py#L183)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow_doc` | — | — | 位置参数 | 是 | — |
  | `role` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：从包里节点找回参考实现：节点里可能留着 model（导出不清 model）。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
从包里节点找回参考实现：节点里可能留着 model（导出不清 model）。
```
</details>


<a id="fn-5"></a>
### `recommend_for_role`

- **定义**：`def recommend_for_role(role, reference, passed_providers)`
- **定义位置**：`platform/share/import_report.py:198`（[查看源码](../../../../../platform/share/import_report.py#L198)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `role` | — | — | 位置参数 | 是 | — |
  | `reference` | — | — | 位置参数 | 是 | — |
  | `passed_providers` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：从已过闸的 provider 里挑最接近参考实现的一个。没有返回 None。
- **主要调用**：`get`、`append`、`sort`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
从已过闸的 provider 里挑最接近参考实现的一个。没有返回 None。
```
</details>


<a id="fn-6"></a>
### `_evaluate_roles`

- **定义**：`def _evaluate_roles(roles_needs, requires, profiles_dir, recommend_by_role, notes)`
- **定义位置**：`platform/share/import_report.py:230`（[查看源码](../../../../../platform/share/import_report.py#L230)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `roles_needs` | — | — | 位置参数 | 是 | — |
  | `requires` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | — | 位置参数 | 是 | — |
  | `recommend_by_role` | — | — | 位置参数 | 是 | — |
  | `notes` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：返回 {role: {"status", "detail", "compensation"}}。
- **主要调用**：`_harness_profiles`、`append`、`get`、`evaluate_one`

<details><summary>docstring / 说明原文</summary>

```text
返回 {role: {"status", "detail", "compensation"}}。

口径与 preflight.evaluate 一致；没有推荐 provider 时，逐个本机 harness 评估，
取最好的三态（pass > compensated > rejected）——不能因为字典序选了某个
harness 就误判整台机器。
```
</details>


<a id="fn-7"></a>
### `_evaluate_roles.<locals>.evaluate_one`

- **定义**：`def evaluate_one(role, harness, rec)`
- **定义位置**：`platform/share/import_report.py:241`（[查看源码](../../../../../platform/share/import_report.py#L241)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `role` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `rec` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 evaluate one（主要调用 `SimpleNamespace`、`list`、`dict`、`evaluate`；返回 dict）
- **主要调用**：`SimpleNamespace`、`list`、`dict`、`evaluate`、`rstrip`、`startswith`、`append`、`join`


<a id="fn-8"></a>
### `build_report`

- **定义**：`def build_report(pkg_dir, *, profiles_dir, binding_path = None, events = None) -> dict`
- **定义位置**：`platform/share/import_report.py:296`（[查看源码](../../../../../platform/share/import_report.py#L296)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg_dir` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `profiles_dir` | — | — | 仅关键字参数 | 是 | — |
  | `binding_path` | — | `None` | 仅关键字参数 | 否 | — |
  | `events` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 report`
- **作用**：对一份分享包（或单文件 flow.platform.toml）出导入体检报告。**不写盘。**
- **主要调用**：`Path`、`exists`、`PlatformError`、`str`、`is_dir`、`validate`、`any`、`getattr`、`append`、`_load_flow_file`、`isinstance`、`get`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
对一份分享包（或单文件 flow.platform.toml）出导入体检报告。**不写盘。**
```
</details>


<a id="fn-9"></a>
### `render_text`

- **定义**：`def render_text(report) -> str`
- **定义位置**：`platform/share/import_report.py:437`（[查看源码](../../../../../platform/share/import_report.py#L437)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `report` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：给人看的文本版报告（纯文本，不用 emoji）。
- **主要调用**：`append`、`get`、`join`、`items`、`rstrip`

<details><summary>docstring / 说明原文</summary>

```text
给人看的文本版报告（纯文本，不用 emoji）。
```
</details>
