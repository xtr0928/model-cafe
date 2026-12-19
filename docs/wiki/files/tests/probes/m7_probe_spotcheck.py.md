# `tests/probes/m7_probe_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_probe_spotcheck.py) · 行数 247 · 类 0 · 函数/方法 4

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_probe_spotcheck.py`
- **语言/类型**：python
- **行数**：247
- **模块用途**：M7-T2 探针模块的独立抽查：只验纯函数（不起会话、不碰真实档案）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T2 探针模块的独立抽查：只验纯函数（不起会话、不碰真实档案）。

不采信子代理自己的测试，也不采信实跑打印出来的结论。按契约第 4 节的口径验：
模型清单只能来自握手拿到的 configOptions；证不出来就判缺，不许用档案自证。
运行：python3 tests/probes/m7_probe_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`hashlib`、`os`、`sys`、`tempfile`、`providers`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 16 |
| `problems` | — | `[]` | 22 |
| `count` | — | `0` | 23 |
| `CONFIG_OPTIONS` | — | `[{'type': 'select', 'id': 'model', 'name': 'Model', 'category': 'model', 'currentValue':…` | 40 |
| `CONFIG_MODELS` | — | `sorted({'kimi-code/kimi-for-coding', 'kimi-code/k3-256k', 'kimi-code/k3.1-pro'})` | 51 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m7_probe_spotcheck.py:26`（[查看源码](../../../../../tests/probes/m7_probe_spotcheck.py#L26)）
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
### `section`

- **定义**：`def section(title)`
- **定义位置**：`tests/probes/m7_probe_spotcheck.py:36`（[查看源码](../../../../../tests/probes/m7_probe_spotcheck.py#L36)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 section（主要调用 `print`）
- **主要调用**：`print`


<a id="fn-2"></a>
### `frame`

- **定义**：`def frame(method, params, direction = 'in')`
- **定义位置**：`tests/probes/m7_probe_spotcheck.py:55`（[查看源码](../../../../../tests/probes/m7_probe_spotcheck.py#L55)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `direction` | — | `'in'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 frame（返回 dict）


<a id="fn-3"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_probe_spotcheck.py:59`（[查看源码](../../../../../tests/probes/m7_probe_spotcheck.py#L59)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `section`、`frame`、`collect_updates`、`check`；返回 int）
- **主要调用**：`section`、`frame`、`collect_updates`、`check`、`len`、`get`、`tool_calls_evidence`、`judge`、`streaming_evidence`、`context_params_evidence`、`isinstance`、`mkdtemp`
