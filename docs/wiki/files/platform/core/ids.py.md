# `platform/core/ids.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/core/ids.py) · 行数 75 · 类 0 · 函数/方法 3

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/core/ids.py`
- **语言/类型**：python
- **行数**：75
- **模块用途**：平台 ID 生成（契约第 5 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
平台 ID 生成（契约第 5 节）。

格式：前缀_26 位 Crockford base32。
    前 10 位编码毫秒时间戳（定宽 50 位，大端），后 16 位随机。
因此字典序与时间序一致，同一毫秒内多次生成不重复。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`threading`、`time`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `PREFIXES` | — | `{'event': 'evt', 'run': 'run', 'stage': 'stg', 'attempt': 'att', 'agent': 'agent', 'comma…` | 18 |
| `CROCKFORD_ALPHABET` | — | `'0123456789ABCDEFGHJKMNPQRSTVWXYZ'` | 29 |
| `TIME_CHARS` | — | `10` | 31 |
| `RANDOM_CHARS` | — | `16` | 32 |
| `_TIME_LOCK` | — | `threading.Lock()` | 34 |
| `_COUNTER` | — | `0` | 35 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_encode`

- **定义**：`def _encode(value: int, width: int) -> str`
- **定义位置**：`platform/core/ids.py:38`（[查看源码](../../../../../platform/core/ids.py#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `int` | — | 位置参数 | 是 | — |
  | `width` | `int` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：把非负整数编成定宽 base32 字符串（大端，高位在前）。
- **主要调用**：`ValueError`、`range`、`append`、`join`、`reversed`
- **可能抛出**：`ValueError`

<details><summary>docstring / 说明原文</summary>

```text
把非负整数编成定宽 base32 字符串（大端，高位在前）。
```
</details>


<a id="fn-1"></a>
### `_now_ms`

- **定义**：`def _now_ms() -> int`
- **定义位置**：`platform/core/ids.py:51`（[查看源码](../../../../../platform/core/ids.py#L51)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：内部辅助 now ms（主要调用 `int`、`time`；返回 int）
- **主要调用**：`int`、`time`


<a id="fn-2"></a>
### `new_id`

- **定义**：`def new_id(kind: str) -> str`
- **定义位置**：`platform/core/ids.py:55`（[查看源码](../../../../../platform/core/ids.py#L55)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `kind` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：按 kind 生成一个新 ID。
- **主要调用**：`KeyError`、`_encode`、`_now_ms`、`from_bytes`、`urandom`
- **可能抛出**：`KeyError`

<details><summary>docstring / 说明原文</summary>

```text
按 kind 生成一个新 ID。

kind 取 PREFIXES 的键（event / run / stage / attempt / agent）。
返回 前缀_26 位 Crockford base32。
```
</details>
