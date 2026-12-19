# `platform/workbench/demo_harness.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/workbench/demo_harness.py) · 行数 339 · 类 0 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/workbench/demo_harness.py`
- **语言/类型**：python
- **行数**：339
- **模块用途**：离线演练 harness（Workbench 内置模拟器，不是真实模型）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
离线演练 harness（Workbench 内置模拟器，不是真实模型）。

它说最小 ACP：initialize / session/new / session/set_mode /
session/set_config_option / session/prompt。收到 prompt 时，读取平台通过
session/new 传进来的 cafe-submit MCP server，调用 submit_artifact 提交
Workbench 预先生成的演练产物，然后正常结束这一轮。

用途：
- 没有网络、没有额度、没有账号时，也能验证完整的工作流管线：
  工头状态机 → 阶段派发 → 只读快照 → MCP 提交 → 不可变产物 → 门禁 → 结束。
- 它不会调用任何模型，所有产物内容都明确写着“离线演练”。

这个文件只写协议消息到 stdout；诊断写 stderr。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`subprocess`、`sys`

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_send`

- **定义**：`def _send(obj) -> None`
- **定义位置**：`platform/workbench/demo_harness.py:26`（[查看源码](../../../../../platform/workbench/demo_harness.py#L26)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 send（主要调用 `write`、`dumps`、`flush`）
- **主要调用**：`write`、`dumps`、`flush`


<a id="fn-1"></a>
### `_err`

- **定义**：`def _err(message: str) -> None`
- **定义位置**：`platform/workbench/demo_harness.py:31`（[查看源码](../../../../../platform/workbench/demo_harness.py#L31)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 err（主要调用 `write`、`flush`）
- **主要调用**：`write`、`flush`


<a id="fn-2"></a>
### `_mcp_call`

- **定义**：`def _mcp_call(server: dict, arguments: dict) -> dict`
- **定义位置**：`platform/workbench/demo_harness.py:36`（[查看源码](../../../../../platform/workbench/demo_harness.py#L36)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `server` | `dict` | — | 位置参数 | 是 | — |
  | `arguments` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `rpc()`
- **作用**：启动平台传入的 MCP server，握手后调用一次 submit_artifact。
- **主要调用**：`get`、`str`、`dict`、`isinstance`、`items`、`Popen`、`rpc`、`close`、`terminate`、`wait`、`kill`

<details><summary>docstring / 说明原文</summary>

```text
启动平台传入的 MCP server，握手后调用一次 submit_artifact。
```
</details>


<a id="fn-3"></a>
### `_mcp_call.<locals>.rpc`

- **定义**：`def rpc(msg_id, method, params)`
- **定义位置**：`platform/workbench/demo_harness.py:58`（[查看源码](../../../../../platform/workbench/demo_harness.py#L58)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msg_id` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict | 变量 obj`
- **作用**：函数 rpc（主要调用 `write`、`dumps`、`flush`、`readline`；返回 dict/变量 obj）
- **主要调用**：`write`、`dumps`、`flush`、`readline`、`strip`、`loads`、`get`


<a id="fn-4"></a>
### `_load_spec`

- **定义**：`def _load_spec(server: dict)`
- **定义位置**：`platform/workbench/demo_harness.py:108`（[查看源码](../../../../../platform/workbench/demo_harness.py#L108)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `server` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | load()`
- **作用**：内部辅助 load spec（主要调用 `get`、`isinstance`、`str`、`items`；返回 None/load()）
- **主要调用**：`get`、`isinstance`、`str`、`items`、`isfile`、`open`、`load`、`_err`


<a id="fn-5"></a>
### `_default_value`

- **定义**：`def _default_value(prop: dict)`
- **定义位置**：`platform/workbench/demo_harness.py:128`（[查看源码](../../../../../platform/workbench/demo_harness.py#L128)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `prop` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `str | dict | list | int | float`
- **作用**：内部辅助 default value（主要调用 `isinstance`、`get`、`int`、`float`；返回 str/dict/list）
- **主要调用**：`isinstance`、`get`、`int`、`float`


<a id="fn-6"></a>
### `_build_arguments`

- **定义**：`def _build_arguments(server: dict) -> dict`
- **定义位置**：`platform/workbench/demo_harness.py:147`（[查看源码](../../../../../platform/workbench/demo_harness.py#L147)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `server` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 args`
- **作用**：内部辅助 build arguments（主要调用 `_load_spec`、`loads`、`get`、`isinstance`；返回 变量 args）
- **主要调用**：`_load_spec`、`loads`、`get`、`isinstance`、`items`、`_default_value`


<a id="fn-7"></a>
### `main`

- **定义**：`def main() -> int`
- **定义位置**：`platform/workbench/demo_harness.py:184`（[查看源码](../../../../../platform/workbench/demo_harness.py#L184)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：函数 main（主要调用 `strip`、`loads`、`get`、`_send`；返回 int）
- **主要调用**：`strip`、`loads`、`get`、`_send`、`isinstance`、`join`、`str`、`len`、`_build_arguments`、`sorted`、`keys`、`_mcp_call`
