# `platform/core/errors.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/core/errors.py) · 行数 69 · 类 2 · 函数/方法 3

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/core/errors.py`
- **语言/类型**：python
- **行数**：69
- **模块用途**：平台错误分类（契约第 4 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
平台错误分类（契约第 4 节）。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`json`、`enum`

## 类与继承

<a id="cls-0"></a>
### `ErrorCategory`

- **定义位置**：`platform/core/errors.py:14`（[查看源码](../../../../../platform/core/errors.py#L14)）
- **继承自**：`str`、`Enum`
- **所属文件**：[`platform/core/errors.py`](errors.py.md)
- **作用**：错误分类。值是小写短横线字符串，可直接落盘。
- **类属性/常量**：`PRECONDITION_FAILED` = `'precondition_failed'`、`VERSION_INCOMPATIBLE` = `'version_incompatible'`、`AUTH_FAILED` = `'auth_failed'`、`PROTOCOL_ERROR` = `'protocol_error'`、`MODEL_ERROR` = `'model_error'`、`USAGE_LIMIT` = `'usage_limit'`、`PROCESS_LOST` = `'process_lost'`、`TIMEOUT` = `'timeout'`、`CANCELLED` = `'cancelled'`、`PERMISSION_DENIED` = `'permission_denied'`、`IO_ERROR` = `'io_error'`、`INTERNAL` = `'internal'`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
错误分类。值是小写短横线字符串，可直接落盘。
```
</details>


<a id="cls-1"></a>
### `PlatformError`

- **定义位置**：`platform/core/errors.py:31`（[查看源码](../../../../../platform/core/errors.py#L31)）
- **继承自**：`Exception`
- **所属文件**：[`platform/core/errors.py`](errors.py.md)
- **作用**：平台统一异常。
- **方法**（3）：`__init__`、`to_dict`、`__repr__`

<details><summary>docstring / 说明原文</summary>

```text
平台统一异常。

category：错误分类（ErrorCategory 或其字符串值）。
message：给人和 Agent 看的短描述。
retryable：调用方是否值得重试。
details：附加信息，值必须能 JSON 序列化。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `PlatformError.__init__`

- **定义**：`def __init__(self, category, message, *, retryable = False, details = None)`
- **定义位置**：`platform/core/errors.py:40`（[查看源码](../../../../../platform/core/errors.py#L40)）
- **种类与所属**：方法，属于类 `PlatformError`（[PlatformError](errors.py.md#cls-1)）；类基类：`Exception`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `category` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `retryable` | — | `False` | 仅关键字参数 | 否 | — |
  | `details` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `PlatformError` 实例
- **主要调用**：`isinstance`、`ErrorCategory`、`str`、`bool`、`dict`、`super`


<a id="fn-1"></a>
### `PlatformError.to_dict`

- **定义**：`def to_dict(self) -> dict`
- **定义位置**：`platform/core/errors.py:50`（[查看源码](../../../../../platform/core/errors.py#L50)）
- **种类与所属**：方法，属于类 `PlatformError`（[PlatformError](errors.py.md#cls-1)）；类基类：`Exception`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：键固定为 category、message、retryable、details。
- **主要调用**：`dumps`、`TypeError`
- **可能抛出**：`TypeError`

<details><summary>docstring / 说明原文</summary>

```text
键固定为 category、message、retryable、details。
```
</details>


<a id="fn-2"></a>
### `PlatformError.__repr__`

- **定义**：`def __repr__(self)`
- **定义位置**：`platform/core/errors.py:64`（[查看源码](../../../../../platform/core/errors.py#L64)）
- **种类与所属**：方法，属于类 `PlatformError`（[PlatformError](errors.py.md#cls-1)）；类基类：`Exception`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：内部辅助 repr（返回 表达式）
