# `platform/host/dialects/__init__.py`

[← Wiki 首页](../../../../README.md) · [文件索引](../../../../files-index.md) · [源码](../../../../../../platform/host/dialects/__init__.py) · 行数 130 · 类 1 · 函数/方法 11

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/dialects/__init__.py`
- **语言/类型**：python
- **行数**：130
- **模块用途**：ACP dialect 注册表（契约第 9.2 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
ACP dialect 注册表（契约第 9.2 节）。

dialect 只描述"这家 harness 与标准 ACP 的差异"：请求参数的形状、
session/update 的解析方式、权限选项的挑选规则。每个 harness 一个类。

导入约定：platform/ 放进 sys.path 后用 host.dialects.kimi 这样的路径导入。
本目录不创建 platform/__init__.py（标准库 platform 不能被遮蔽）。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['AcpDialect', 'get_dialect', 'dialect_names', 'DIALECT_NAMES']` | 16 |
| `DIALECT_NAMES` | — | `('kimi', 'qoder', 'mcode', 'zcode')` | 100 |

## 类与继承

<a id="cls-0"></a>
### `AcpDialect`

- **定义位置**：`platform/host/dialects/__init__.py:24`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L24)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/host/dialects/__init__.py`](__init__.py.md)
- **作用**：dialect 基类：形状全部由子类给出。
- **类属性/常量**：`name` = `''`
- **方法**（9）：`initialize_params`、`session_new_params`、`prompt_params`、`cancel_params`、`set_mode_params`、`set_config_option_params`、`startup_config_params`、`parse_update`、`permission_options`

<details><summary>docstring / 说明原文</summary>

```text
dialect 基类：形状全部由子类给出。

基类只做类型约定，不提供默认形状——没有实测依据的字段不给默认值。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `AcpDialect.initialize_params`

- **定义**：`def initialize_params(self) -> dict`
- **定义位置**：`platform/host/dialects/__init__.py:33`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L33)）
- **种类与所属**：方法，属于类 `AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：initialize 请求参数。
- **可能抛出**：`NotImplementedError`

<details><summary>docstring / 说明原文</summary>

```text
initialize 请求参数。
```
</details>


<a id="fn-1"></a>
### `AcpDialect.session_new_params`

- **定义**：`def session_new_params(self, cwd, mcp_servers) -> dict`
- **定义位置**：`platform/host/dialects/__init__.py:37`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L37)）
- **种类与所属**：方法，属于类 `AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `mcp_servers` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：session/new 请求参数。
- **可能抛出**：`NotImplementedError`

<details><summary>docstring / 说明原文</summary>

```text
session/new 请求参数。
```
</details>


<a id="fn-2"></a>
### `AcpDialect.prompt_params`

- **定义**：`def prompt_params(self, session_id, text) -> dict`
- **定义位置**：`platform/host/dialects/__init__.py:41`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L41)）
- **种类与所属**：方法，属于类 `AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：session/prompt 请求参数。
- **可能抛出**：`NotImplementedError`

<details><summary>docstring / 说明原文</summary>

```text
session/prompt 请求参数。
```
</details>


<a id="fn-3"></a>
### `AcpDialect.cancel_params`

- **定义**：`def cancel_params(self, session_id) -> dict`
- **定义位置**：`platform/host/dialects/__init__.py:45`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L45)）
- **种类与所属**：方法，属于类 `AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：session/cancel 请求参数。
- **可能抛出**：`NotImplementedError`

<details><summary>docstring / 说明原文</summary>

```text
session/cancel 请求参数。
```
</details>


<a id="fn-4"></a>
### `AcpDialect.set_mode_params`

- **定义**：`def set_mode_params(self, session_id, mode) -> dict`
- **定义位置**：`platform/host/dialects/__init__.py:49`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L49)）
- **种类与所属**：方法，属于类 `AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `None`
- **作用**：session/set_mode 请求参数。
- **可能抛出**：`NotImplementedError`

<details><summary>docstring / 说明原文</summary>

```text
session/set_mode 请求参数。
```
</details>


<a id="fn-5"></a>
### `AcpDialect.set_config_option_params`

- **定义**：`def set_config_option_params(self, session_id, config_id, value, type = None) -> dict`
- **定义位置**：`platform/host/dialects/__init__.py:53`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L53)）
- **种类与所属**：方法，属于类 `AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |
  | `config_id` | — | — | 位置参数 | 是 | — |
  | `value` | — | — | 位置参数 | 是 | — |
  | `type` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 params`
- **作用**：session/set_config_option 请求参数。

<details><summary>docstring / 说明原文</summary>

```text
session/set_config_option 请求参数。

通用形状：{"sessionId", "configId", "value"}；type 给了才带上。

TODO(未验证)：这个通用形状**只在 Kimi 2.10.0 上实测过**
（证据 tests/probes/logs/m7/kimi-config-option-probe.json，2026-12-11）。
别的 harness 吃不吃这个形状、configId 是不是也叫这个名字，全部未验。

子类可以覆盖这个方法，但**签名要保持一致**（session_id、config_id、
value、type），否则平台调用点拿不到模型配置项的参数形状。
```
</details>


<a id="fn-6"></a>
### `AcpDialect.startup_config_params`

- **定义**：`def startup_config_params(self, session_id) -> list`
- **定义位置**：`platform/host/dialects/__init__.py:74`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L74)）
- **种类与所属**：方法，属于类 `AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `session_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list`
- **作用**：握手（session/new）之后要显式下发的会话配置请求列表。

<details><summary>docstring / 说明原文</summary>

```text
握手（session/new）之后要显式下发的会话配置请求列表。

默认空列表：多数 harness 没有这种要求。MCode 的 permissionMode 实测
（2026-12-15，tests/probes/logs/m9/mcode-round.json）不认 session/new 里的
configOptions 字段，必须单独发 session/set_config_option，否则会话停在
默认的 bypassPermissions。

每项是一个 session/set_config_option 的 params（含 configId 与 value），
AcpSession 发完会校验响应里该配置项的 currentValue 等于请求值。
```
</details>


<a id="fn-7"></a>
### `AcpDialect.parse_update`

- **定义**：`def parse_update(self, update) -> list`
- **定义位置**：`platform/host/dialects/__init__.py:87`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L87)）
- **种类与所属**：方法，属于类 `AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `update` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `None`
- **作用**：解析一条 session/update 的 update 对象。
- **可能抛出**：`NotImplementedError`

<details><summary>docstring / 说明原文</summary>

```text
解析一条 session/update 的 update 对象。

返回事件规格列表，每项是 {"type": 事件类型, "payload": 载荷}。
```
</details>


<a id="fn-8"></a>
### `AcpDialect.permission_options`

- **定义**：`def permission_options(self, params) -> list`
- **定义位置**：`platform/host/dialects/__init__.py:94`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L94)）
- **种类与所属**：方法，属于类 `AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `None`
- **作用**：从 session/request_permission 的参数里取出权限选项列表。
- **可能抛出**：`NotImplementedError`

<details><summary>docstring / 说明原文</summary>

```text
从 session/request_permission 的参数里取出权限选项列表。
```
</details>


<a id="fn-9"></a>
### `dialect_names`

- **定义**：`def dialect_names() -> list`
- **定义位置**：`platform/host/dialects/__init__.py:103`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L103)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `list`；静态推断 `list`
- **作用**：返回可用的 dialect 名列表。
- **主要调用**：`list`

<details><summary>docstring / 说明原文</summary>

```text
返回可用的 dialect 名列表。
```
</details>


<a id="fn-10"></a>
### `get_dialect`

- **定义**：`def get_dialect(name)`
- **定义位置**：`platform/host/dialects/__init__.py:108`（[查看源码](../../../../../../platform/host/dialects/__init__.py#L108)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `KimiDialect() | QoderDialect() | MCodeDialect() | ZCodeDialect()`
- **作用**：按名字取 dialect 实例。
- **主要调用**：`KimiDialect`、`QoderDialect`、`MCodeDialect`、`ZCodeDialect`、`KeyError`、`join`
- **可能抛出**：`KeyError`

<details><summary>docstring / 说明原文</summary>

```text
按名字取 dialect 实例。

名字不认识时抛 KeyError，调用方自己转成可读错误。
```
</details>
