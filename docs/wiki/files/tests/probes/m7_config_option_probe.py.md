# `tests/probes/m7_config_option_probe.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_config_option_probe.py) · 行数 258 · 类 0 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_config_option_probe.py`
- **语言/类型**：python
- **行数**：258
- **模块用途**：实测 Kimi 2.10.0 接受哪种 session/set_config_option 参数形状（只读实验）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
实测 Kimi 2.10.0 接受哪种 session/set_config_option 参数形状（只读实验）。

背景（2026-12-11 主会话核实）：platform/host/acp.py 里完全没有 model 这个词，
AcpSession 不接受模型参数，所以绑定里的 model 目前是装饰性的——平台设不了模型，
Kimi 跑的是它自己的默认模型。ACP 规范里模型选择是 category=model 的会话配置项，
客户端用 session/set_config_option 改。本脚本实测：
  1. Kimi 到底吃哪种参数形状（configId 还是 id、带不带 type）；
  2. 给一个清单里没有的值（kimi-k2）时，Kimi 是报错还是静默忽略；
  3. 改完之后 Kimi 有没有发 config_option_update 通知。

不改 platform/ 下任何文件；只起一个真实 Kimi 会话、发请求、记结果。
运行：python3 tests/probes/m7_config_option_probe.py
退出码：0 跑完（不论结论如何）；1 脚本自身抛错。
```
</details>

## 依赖导入

`json`、`os`、`re`、`sys`、`tempfile`、`pathlib`、`core.errors`、`core.events`、`host.acp`、`host.dialects`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 25 |
| `SECRET_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}')` | 33 |
| `METHOD` | — | `'session/set_config_option'` | 34 |
| `GOOD_VALUE` | — | `'kimi-code/k3'` | 35 |
| `BAD_VALUE` | — | `'kimi-k2'` | 36 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `safe`

- **定义**：`def safe(text)`
- **定义位置**：`tests/probes/m7_config_option_probe.py:39`（[查看源码](../../../../../tests/probes/m7_config_option_probe.py#L39)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sub()`
- **作用**：函数 safe（主要调用 `sub`、`str`；返回 sub()）
- **主要调用**：`sub`、`str`


<a id="fn-1"></a>
### `clip`

- **定义**：`def clip(obj, limit = 2000)`
- **定义位置**：`tests/probes/m7_config_option_probe.py:43`（[查看源码](../../../../../tests/probes/m7_config_option_probe.py#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |
  | `limit` | — | `2000` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 text|表达式`
- **作用**：函数 clip（主要调用 `safe`、`dumps`、`len`；返回 变量 text|表达式）
- **主要调用**：`safe`、`dumps`、`len`


<a id="fn-2"></a>
### `model_option`

- **定义**：`def model_option(config_options)`
- **定义位置**：`tests/probes/m7_config_option_probe.py:48`（[查看源码](../../../../../tests/probes/m7_config_option_probe.py#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `config_options` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 item`
- **作用**：从 configOptions 里挑出模型那一项，没有就返回 None。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
从 configOptions 里挑出模型那一项，没有就返回 None。
```
</details>


<a id="fn-3"></a>
### `summarize_result`

- **定义**：`def summarize_result(result)`
- **定义位置**：`tests/probes/m7_config_option_probe.py:60`（[查看源码](../../../../../tests/probes/m7_config_option_probe.py#L60)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `result` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict | 变量 summary`
- **作用**：把一次响应压成可读的摘要：模型项的当前值与可选值。
- **主要调用**：`isinstance`、`type`、`clip`、`get`、`model_option`、`sorted`、`keys`、`len`

<details><summary>docstring / 说明原文</summary>

```text
把一次响应压成可读的摘要：模型项的当前值与可选值。
```
</details>


<a id="fn-4"></a>
### `scan_frames`

- **定义**：`def scan_frames(path)`
- **定义位置**：`tests/probes/m7_config_option_probe.py:85`（[查看源码](../../../../../tests/probes/m7_config_option_probe.py#L85)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 hits`
- **作用**：在帧日志里找 config_option_update 通知（格式不敏感地递归找）。
- **主要调用**：`Path`、`splitlines`、`strip`、`loads`、`pop`、`isinstance`、`get`、`model_option`、`append`、`clip`、`extend`、`values`

<details><summary>docstring / 说明原文</summary>

```text
在帧日志里找 config_option_update 通知（格式不敏感地递归找）。
```
</details>


<a id="fn-5"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_config_option_probe.py:116`（[查看源码](../../../../../tests/probes/m7_config_option_probe.py#L116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `Path`、`loads`、`read_text`、`get`；返回 int）
- **主要调用**：`Path`、`loads`、`read_text`、`get`、`isinstance`、`print`、`mkdtemp`、`mkdir`、`dict`、`setdefault`、`EventStore`、`AcpSession`
