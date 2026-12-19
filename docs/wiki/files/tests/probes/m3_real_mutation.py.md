# `tests/probes/m3_real_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m3_real_mutation.py) · 行数 172 · 类 0 · 函数/方法 9

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m3_real_mutation.py`
- **语言/类型**：python
- **行数**：172
- **模块用途**：对 m3_real_spotcheck.py 做变异测试：每种变异一个独立进程，跑在数据副本上。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
对 m3_real_spotcheck.py 做变异测试：每种变异一个独立进程，跑在数据副本上。

用法：python3 tests/probes/m3_real_mutation.py
预期：每种变异都必须让复核脚本以非零退出。变异没被抓住就是复核有洞。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sqlite3`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 18 |
| `SRC_DATA` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm3' / 'data' / 'data'` | 19 |
| `CHECKER` | — | `ROOT / 'tests' / 'probes' / 'm3_real_spotcheck.py'` | 20 |
| `MUTATIONS` | — | `[('改产物本体字节', m_artifact_bytes), ('塞一个无提交事件的异物', m_orphan_artifact), ('塞一个自洽的无事件异物', m_orp…` | 127 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `m_artifact_bytes`

- **定义**：`def m_artifact_bytes(data)`
- **定义位置**：`tests/probes/m3_real_mutation.py:23`（[查看源码](../../../../../tests/probes/m3_real_mutation.py#L23)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：改一个产物本体的字节。
- **主要调用**：`sorted`、`loads`、`write_bytes`、`read_bytes`

<details><summary>docstring / 说明原文</summary>

```text
改一个产物本体的字节。
```
</details>


<a id="fn-1"></a>
### `m_orphan_artifact`

- **定义**：`def m_orphan_artifact(data)`
- **定义位置**：`tests/probes/m3_real_mutation.py:30`（[查看源码](../../../../../tests/probes/m3_real_mutation.py#L30)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：塞一个没有提交事件、内容也不同的产物。
- **主要调用**：`sorted`、`loads`、`mkdir`、`write_text`、`stat`、`dumps`

<details><summary>docstring / 说明原文</summary>

```text
塞一个没有提交事件、内容也不同的产物。
```
</details>


<a id="fn-2"></a>
### `m_orphan_artifact_consistent`

- **定义**：`def m_orphan_artifact_consistent(data)`
- **定义位置**：`tests/probes/m3_real_mutation.py:47`（[查看源码](../../../../../tests/probes/m3_real_mutation.py#L47)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：塞一个 sha256 与字节数都自洽、但内容与已提交产物不同的无事件产物。
- **主要调用**：`sorted`、`loads`、`mkdir`、`encode`、`write_bytes`、`sha256`、`len`、`dumps`

<details><summary>docstring / 说明原文</summary>

```text
塞一个 sha256 与字节数都自洽、但内容与已提交产物不同的无事件产物。

这条变异专门考 C27b：C23/C24 会放行，只有 C27b 该抓。
```
</details>


<a id="fn-3"></a>
### `m_result_missing_artifact`

- **定义**：`def m_result_missing_artifact(data)`
- **定义位置**：`tests/probes/m3_real_mutation.py:69`（[查看源码](../../../../../tests/probes/m3_real_mutation.py#L69)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：从某个阶段的 result.json 里删掉一条产物登记。
- **主要调用**：`sorted`、`loads`、`read_text`、`write_text`、`dumps`

<details><summary>docstring / 说明原文</summary>

```text
从某个阶段的 result.json 里删掉一条产物登记。
```
</details>


<a id="fn-4"></a>
### `m_stage_state`

- **定义**：`def m_stage_state(data)`
- **定义位置**：`tests/probes/m3_real_mutation.py:79`（[查看源码](../../../../../tests/probes/m3_real_mutation.py#L79)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：把事件库里的阶段终态改掉。
- **主要调用**：`connect`、`str`、`execute`、`commit`、`close`

<details><summary>docstring / 说明原文</summary>

```text
把事件库里的阶段终态改掉。
```
</details>


<a id="fn-5"></a>
### `m_stream_seq`

- **定义**：`def m_stream_seq(data)`
- **定义位置**：`tests/probes/m3_real_mutation.py:89`（[查看源码](../../../../../tests/probes/m3_real_mutation.py#L89)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：只改磁盘事件流里的一条 seq。
- **主要调用**：`sorted`、`read_text`、`loads`、`int`、`dumps`、`write_text`、`join`

<details><summary>docstring / 说明原文</summary>

```text
只改磁盘事件流里的一条 seq。
```
</details>


<a id="fn-6"></a>
### `m_snapshot_dirty`

- **定义**：`def m_snapshot_dirty(data)`
- **定义位置**：`tests/probes/m3_real_mutation.py:100`（[查看源码](../../../../../tests/probes/m3_real_mutation.py#L100)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：把快照比对结论改成有差异。
- **主要调用**：`connect`、`str`、`execute`、`loads`、`dumps`、`commit`、`close`

<details><summary>docstring / 说明原文</summary>

```text
把快照比对结论改成有差异。
```
</details>


<a id="fn-7"></a>
### `m_mcp_log_wrong_tool`

- **定义**：`def m_mcp_log_wrong_tool(data)`
- **定义位置**：`tests/probes/m3_real_mutation.py:118`（[查看源码](../../../../../tests/probes/m3_real_mutation.py#L118)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：把 MCP 日志里的 tools/call 改成别的工具名。
- **主要调用**：`sorted`、`read_text`、`write_text`、`replace`

<details><summary>docstring / 说明原文</summary>

```text
把 MCP 日志里的 tools/call 改成别的工具名。
```
</details>


<a id="fn-8"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m3_real_mutation.py:139`（[查看源码](../../../../../tests/probes/m3_real_mutation.py#L139)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `is_dir`、`print`、`Path`、`mkdtemp`；返回 int）
- **主要调用**：`is_dir`、`print`、`Path`、`mkdtemp`、`copytree`、`str`、`fn`、`run`、`splitlines`、`startswith`、`len`、`append`
