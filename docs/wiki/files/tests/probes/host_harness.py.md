# `tests/probes/host_harness.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/host_harness.py) · 行数 78 · 类 0 · 函数/方法 5

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/host_harness.py`
- **语言/类型**：python
- **行数**：78
- **模块用途**：M2 进程宿主独立抽查用的假 harness，六种模式。只用标准库。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M2 进程宿主独立抽查用的假 harness，六种模式。只用标准库。
```
</details>

## 依赖导入

`json`、`subprocess`、`sys`、`time`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `MODE` | — | `sys.argv[1] if len(sys.argv) > 1 else 'echo'` | 8 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `send`

- **定义**：`def send(obj)`
- **定义位置**：`tests/probes/host_harness.py:11`（[查看源码](../../../../../tests/probes/host_harness.py#L11)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 send（主要调用 `write`、`dumps`、`flush`）
- **主要调用**：`write`、`dumps`、`flush`


<a id="fn-1"></a>
### `read_lines`

- **定义**：`def read_lines()`
- **定义位置**：`tests/probes/host_harness.py:16`（[查看源码](../../../../../tests/probes/host_harness.py#L16)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `生成器`
- **作用**：读取 lines（主要调用 `strip`；返回 生成器）
- **主要调用**：`strip`


<a id="fn-2"></a>
### `handle_requests`

- **定义**：`def handle_requests(special = None)`
- **定义位置**：`tests/probes/host_harness.py:23`（[查看源码](../../../../../tests/probes/host_harness.py#L23)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `special` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 requests（主要调用 `read_lines`、`loads`、`special[method]`、`send`）
- **主要调用**：`read_lines`、`loads`、`special[method]`、`send`


<a id="fn-3"></a>
### `slow`

- **定义**：`def slow(msg)`
- **定义位置**：`tests/probes/host_harness.py:41`（[查看源码](../../../../../tests/probes/host_harness.py#L41)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 slow（主要调用 `sleep`、`send`）
- **主要调用**：`sleep`、`send`


<a id="fn-4"></a>
### `boom`

- **定义**：`def boom(msg)`
- **定义位置**：`tests/probes/host_harness.py:45`（[查看源码](../../../../../tests/probes/host_harness.py#L45)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `send`）
- **主要调用**：`send`
