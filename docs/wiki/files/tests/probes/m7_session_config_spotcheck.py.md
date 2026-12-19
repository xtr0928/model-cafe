# `tests/probes/m7_session_config_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_session_config_spotcheck.py) · 行数 331 · 类 1 · 函数/方法 11

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_session_config_spotcheck.py`
- **语言/类型**：python
- **行数**：331
- **模块用途**：M7-T6 独立抽查（主会话自写，不看子代理的测试与报告）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T6 独立抽查（主会话自写，不看子代理的测试与报告）。

用最小假 harness 直接验握手期的模型设置行为：
  X 模型真的设上去了、失败时真的失败（不静默顶替）
  Y dialect 形状与错误分类
  Z 闸与归因：context_params 新判定、runner 的 model_applied／mismatch
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 20 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M7C_SPOT_PLATFORM') or ROOT / 'platform')` | 21 |
| `FAKE` | — | `'\\nimport json, os, sys\\n\\nMODE = os.environ.get("FAKE_MODEL_MODE", "has")\\nMODEL_OPTION…` | 39 |

## 类与继承

<a id="cls-0"></a>
### `Harness`

- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:104`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L104)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/probes/m7_session_config_spotcheck.py`](m7_session_config_spotcheck.py.md)
- **作用**：类 `Harness`
- **方法**（5）：`__init__`、`open`、`frames`、`events`、`close`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:28`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L28)）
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
### `Harness.__init__`

- **定义**：`def __init__(self, mode)`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:105`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L105)）
- **种类与所属**：方法，属于类 `Harness`（[Harness](m7_session_config_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Harness` 实例
- **主要调用**：`Path`、`mkdtemp`、`write_text`、`mkdir`、`EventStore`、`str`


<a id="fn-2"></a>
### `Harness.open`

- **定义**：`def open(self, model = None)`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:117`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L117)）
- **种类与所属**：方法，属于类 `Harness`（[Harness](m7_session_config_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `model` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `属性 self.session`
- **作用**：方法 open（主要调用 `dict`、`AcpSession`、`str`、`KimiDialect`；返回 属性 self.session）
- **主要调用**：`dict`、`AcpSession`、`str`、`KimiDialect`


<a id="fn-3"></a>
### `Harness.frames`

- **定义**：`def frames(self)`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:130`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L130)）
- **种类与所属**：方法，属于类 `Harness`（[Harness](m7_session_config_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | list/生成器`
- **作用**：方法 frames（主要调用 `frames_path`、`Path`、`loads`、`strip`；返回 list/list/生成器）
- **主要调用**：`frames_path`、`Path`、`loads`、`strip`


<a id="fn-4"></a>
### `Harness.events`

- **定义**：`def events(self)`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:136`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L136)）
- **种类与所属**：方法，属于类 `Harness`（[Harness](m7_session_config_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `read_run()`
- **作用**：方法 events（主要调用 `read_run`；返回 read_run()）
- **主要调用**：`read_run`


<a id="fn-5"></a>
### `Harness.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:139`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L139)）
- **种类与所属**：方法，属于类 `Harness`（[Harness](m7_session_config_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-6"></a>
### `part_x`

- **定义**：`def part_x()`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:148`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L148)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part x（主要调用 `print`、`Harness`、`open`、`start`）
- **主要调用**：`print`、`Harness`、`open`、`start`、`check`、`frames`、`get`、`len`、`sorted`、`events`、`bool`、`close`


<a id="fn-7"></a>
### `part_y`

- **定义**：`def part_y()`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:253`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L253)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part y（主要调用 `print`、`check`、`hasattr`、`AcpDialect`）
- **主要调用**：`print`、`check`、`hasattr`、`AcpDialect`、`set_config_option_params`、`get`、`KimiDialect`、`MCodeDialect`


<a id="fn-8"></a>
### `part_z`

- **定义**：`def part_z()`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:279`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L279)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part z（主要调用 `print`、`context_ok`、`dict`、`check`）
- **主要调用**：`print`、`context_ok`、`dict`、`check`


<a id="fn-9"></a>
### `part_z.<locals>.context_ok`

- **定义**：`def context_ok(section)`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:283`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L283)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `section` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 context ok（主要调用 `judge`；返回 tuple）
- **主要调用**：`judge`


<a id="fn-10"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_session_config_spotcheck.py:313`（[查看源码](../../../../../tests/probes/m7_session_config_spotcheck.py#L313)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `fn`、`check`、`type`、`print`；返回 int）
- **主要调用**：`fn`、`check`、`type`、`print`、`len`
