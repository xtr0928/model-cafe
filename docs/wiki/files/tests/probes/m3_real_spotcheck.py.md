# `tests/probes/m3_real_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m3_real_spotcheck.py) · 行数 360 · 类 0 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m3_real_spotcheck.py`
- **语言/类型**：python
- **行数**：360
- **模块用途**：M3 真实运行的独立复核（主会话写，不复用 tests/m3_selfcheck.py 的任何判定代码）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M3 真实运行的独立复核（主会话写，不复用 tests/m3_selfcheck.py 的任何判定代码）。

用法：python3 tests/probes/m3_real_spotcheck.py [数据根]

数据根默认 tests/probes/logs/m3/data/data。
它只读：事件库、事件流、不可变存储、帧日志、MCP 日志、工作区。
任何一项对不上就打印 FAIL 行并以非零退出；全过打印 OK 行并退出 0。
```
</details>

## 依赖导入

`hashlib`、`json`、`sqlite3`、`sys`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 18 |
| `DEFAULT_DATA` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm3' / 'data' / 'data'` | 19 |
| `PASS` | — | `[]` | 21 |
| `FAIL` | — | `[]` | 22 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, ok, detail = '')`
- **定义位置**：`tests/probes/m3_real_spotcheck.py:25`（[查看源码](../../../../../tests/probes/m3_real_spotcheck.py#L25)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `ok` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `append`、`print`）
- **主要调用**：`append`、`print`


<a id="fn-1"></a>
### `sha256_file`

- **定义**：`def sha256_file(path)`
- **定义位置**：`tests/probes/m3_real_spotcheck.py:34`（[查看源码](../../../../../tests/probes/m3_real_spotcheck.py#L34)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `hexdigest()`
- **作用**：函数 sha256 file（主要调用 `sha256`、`open`、`iter`、`update`；返回 hexdigest()）
- **主要调用**：`sha256`、`open`、`iter`、`update`、`hexdigest`


<a id="fn-2"></a>
### `load_events_db`

- **定义**：`def load_events_db(db_path)`
- **定义位置**：`tests/probes/m3_real_spotcheck.py:42`（[查看源码](../../../../../tests/probes/m3_real_spotcheck.py#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `db_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：加载 events db（主要调用 `connect`、`dict`、`execute`、`close`；返回 tuple）
- **主要调用**：`connect`、`dict`、`execute`、`close`


<a id="fn-3"></a>
### `load_events_jsonl`

- **定义**：`def load_events_jsonl(path)`
- **定义位置**：`tests/probes/m3_real_spotcheck.py:57`（[查看源码](../../../../../tests/probes/m3_real_spotcheck.py#L57)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：加载 events jsonl（主要调用 `open`、`strip`、`append`、`loads`；返回 变量 out）
- **主要调用**：`open`、`strip`、`append`、`loads`


<a id="fn-4"></a>
### `replay`

- **定义**：`def replay(events, event_type, key)`
- **定义位置**：`tests/probes/m3_real_spotcheck.py:67`（[查看源码](../../../../../tests/probes/m3_real_spotcheck.py#L67)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `event_type` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：按事件重放某类对象的状态序列：[(对象 id, to)]。
- **主要调用**：`get`、`isinstance`、`loads`、`append`

<details><summary>docstring / 说明原文</summary>

```text
按事件重放某类对象的状态序列：[(对象 id, to)]。
```
</details>


<a id="fn-5"></a>
### `main`

- **定义**：`def main(argv)`
- **定义位置**：`tests/probes/m3_real_spotcheck.py:82`（[查看源码](../../../../../tests/probes/m3_real_spotcheck.py#L82)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `len`、`Path`、`is_dir`、`print`；返回 int）
- **主要调用**：`len`、`Path`、`is_dir`、`print`、`check`、`is_file`、`str`、`load_events_db`、`sorted`、`load_events_jsonl`、`int`、`next`
