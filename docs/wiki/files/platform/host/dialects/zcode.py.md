# `platform/host/dialects/zcode.py`

[← Wiki 首页](../../../../README.md) · [文件索引](../../../../files-index.md) · [源码](../../../../../../platform/host/dialects/zcode.py) · 行数 40 · 类 1 · 函数/方法 7

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/dialects/zcode.py`
- **语言/类型**：python
- **行数**：40
- **模块用途**：ZCode 的 dialect 占位（M9-T1）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
ZCode 的 dialect 占位（M9-T1）。

ZCode 不说 ACP：它走自己的 v4 协议（zcode app-server --stdio）。
本类不实现 ACP 的请求形状；只是给 dialects 注册表一个名字。
```
</details>

## 依赖导入

`__future__`、`host.dialects`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['ZCodeDialect']` | 13 |

## 类与继承

<a id="cls-0"></a>
### `ZCodeDialect`

- **定义位置**：`platform/host/dialects/zcode.py:16`（[查看源码](../../../../../../platform/host/dialects/zcode.py#L16)）
- **继承自**：`AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）
- **所属文件**：[`platform/host/dialects/zcode.py`](zcode.py.md)
- **作用**：ZCode：私有协议，不是 ACP。
- **类属性/常量**：`name` = `'zcode'`
- **方法**（7）：`initialize_params`、`session_new_params`、`prompt_params`、`cancel_params`、`set_mode_params`、`parse_update`、`permission_options`

<details><summary>docstring / 说明原文</summary>

```text
ZCode：私有协议，不是 ACP。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `ZCodeDialect.initialize_params`

- **定义**：`def initialize_params(self) -> dict`
- **定义位置**：`platform/host/dialects/zcode.py:21`（[查看源码](../../../../../../platform/host/dialects/zcode.py#L21)）
- **种类与所属**：方法，属于类 `ZCodeDialect`（[ZCodeDialect](zcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.initialize_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：方法 initialize params（主要调用 `NotImplementedError`）
- **主要调用**：`NotImplementedError`
- **可能抛出**：`NotImplementedError`


<a id="fn-1"></a>
### `ZCodeDialect.session_new_params`

- **定义**：`def session_new_params(self, cwd, mcp_servers) -> dict`
- **定义位置**：`platform/host/dialects/zcode.py:24`（[查看源码](../../../../../../platform/host/dialects/zcode.py#L24)）
- **种类与所属**：方法，属于类 `ZCodeDialect`（[ZCodeDialect](zcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.session_new_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `mcp_servers` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：方法 session new params（主要调用 `NotImplementedError`）
- **主要调用**：`NotImplementedError`
- **可能抛出**：`NotImplementedError`


<a id="fn-2"></a>
### `ZCodeDialect.prompt_params`

- **定义**：`def prompt_params(self, session_id, text) -> dict`
- **定义位置**：`platform/host/dialects/zcode.py:27`（[查看源码](../../../../../../platform/host/dialects/zcode.py#L27)）
- **种类与所属**：方法，属于类 `ZCodeDialect`（[ZCodeDialect](zcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.prompt_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：方法 prompt params（主要调用 `NotImplementedError`）
- **主要调用**：`NotImplementedError`
- **可能抛出**：`NotImplementedError`


<a id="fn-3"></a>
### `ZCodeDialect.cancel_params`

- **定义**：`def cancel_params(self, session_id) -> dict`
- **定义位置**：`platform/host/dialects/zcode.py:30`（[查看源码](../../../../../../platform/host/dialects/zcode.py#L30)）
- **种类与所属**：方法，属于类 `ZCodeDialect`（[ZCodeDialect](zcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.cancel_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：取消 params（主要调用 `NotImplementedError`）
- **主要调用**：`NotImplementedError`
- **可能抛出**：`NotImplementedError`


<a id="fn-4"></a>
### `ZCodeDialect.set_mode_params`

- **定义**：`def set_mode_params(self, session_id, mode) -> dict`
- **定义位置**：`platform/host/dialects/zcode.py:33`（[查看源码](../../../../../../platform/host/dialects/zcode.py#L33)）
- **种类与所属**：方法，属于类 `ZCodeDialect`（[ZCodeDialect](zcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.set_mode_params`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：方法 set mode params（主要调用 `NotImplementedError`）
- **主要调用**：`NotImplementedError`
- **可能抛出**：`NotImplementedError`


<a id="fn-5"></a>
### `ZCodeDialect.parse_update`

- **定义**：`def parse_update(self, update) -> list`
- **定义位置**：`platform/host/dialects/zcode.py:36`（[查看源码](../../../../../../platform/host/dialects/zcode.py#L36)）
- **种类与所属**：方法，属于类 `ZCodeDialect`（[ZCodeDialect](zcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.parse_update`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `update` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `None`
- **作用**：解析 update（主要调用 `NotImplementedError`）
- **主要调用**：`NotImplementedError`
- **可能抛出**：`NotImplementedError`


<a id="fn-6"></a>
### `ZCodeDialect.permission_options`

- **定义**：`def permission_options(self, params) -> list`
- **定义位置**：`platform/host/dialects/zcode.py:39`（[查看源码](../../../../../../platform/host/dialects/zcode.py#L39)）
- **种类与所属**：方法，属于类 `ZCodeDialect`（[ZCodeDialect](zcode.py.md#cls-0)）；类基类：`AcpDialect`
- **继承/覆盖**：覆盖自 `AcpDialect.permission_options`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `None`
- **作用**：方法 permission options（主要调用 `NotImplementedError`）
- **主要调用**：`NotImplementedError`
- **可能抛出**：`NotImplementedError`
