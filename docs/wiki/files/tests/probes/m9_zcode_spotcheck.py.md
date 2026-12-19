# `tests/probes/m9_zcode_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_zcode_spotcheck.py) · 行数 258 · 类 1 · 函数/方法 12

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_zcode_spotcheck.py`
- **语言/类型**：python
- **行数**：258
- **模块用途**：M9-T1 独立抽查（主会话自写）：ZCode 私有协议驱动。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9-T1 独立抽查（主会话自写）：ZCode 私有协议驱动。

A 常量：六种模式、readonly→readOnly、runtime prefs 五键
B 握手：createSession 参数、config 不带模型、mcp env 是数组
C 反向请求：runtime prefs 原样回；其余明确回错误
D 分片：乱序能拼对；缺片报协议错误
E 模型：accepted 但不生效 → 报错；生效则 model_applied 对
F 权限：只读策略拒写
G 事件与帧日志
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 23 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M9Z_SPOT_PLATFORM') or ROOT / 'platform')` | 24 |

## 类与继承

<a id="cls-0"></a>
### `FakeEnv`

- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:56`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L56)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/probes/m9_zcode_spotcheck.py`](m9_zcode_spotcheck.py.md)
- **作用**：类 `FakeEnv`
- **方法**（4）：`__init__`、`lines`、`find`、`close`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:32`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L32)）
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
### `part_a`

- **定义**：`def part_a()`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:42`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part a（主要调用 `print`、`check`、`set`、`get`）
- **主要调用**：`print`、`check`、`set`、`get`、`sorted`


<a id="fn-2"></a>
### `FakeEnv.__init__`

- **定义**：`def __init__(self, mode = 'normal')`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:57`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L57)）
- **种类与所属**：方法，属于类 `FakeEnv`（[FakeEnv](m9_zcode_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode` | — | `'normal'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeEnv` 实例
- **主要调用**：`Path`、`mkdtemp`、`write_text`、`EventStore`、`str`、`mkdir`、`dict`、`ZCodeSession`


<a id="fn-3"></a>
### `FakeEnv.lines`

- **定义**：`def lines(self)`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:79`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L79)）
- **种类与所属**：方法，属于类 `FakeEnv`（[FakeEnv](m9_zcode_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | list/生成器`
- **作用**：方法 lines（主要调用 `is_file`、`loads`、`read_text`、`strip`；返回 list/list/生成器）
- **主要调用**：`is_file`、`loads`、`read_text`、`strip`


<a id="fn-4"></a>
### `FakeEnv.find`

- **定义**：`def find(self, pred)`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:85`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L85)）
- **种类与所属**：方法，属于类 `FakeEnv`（[FakeEnv](m9_zcode_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `pred` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 row | None`
- **作用**：方法 find（主要调用 `lines`、`pred`；返回 变量 row/None）
- **主要调用**：`lines`、`pred`


<a id="fn-5"></a>
### `FakeEnv.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:91`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L91)）
- **种类与所属**：方法，属于类 `FakeEnv`（[FakeEnv](m9_zcode_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-6"></a>
### `part_b_c`

- **定义**：`def part_b_c()`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:103`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L103)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part b c（主要调用 `print`、`FakeEnv`、`start`、`find`）
- **主要调用**：`print`、`FakeEnv`、`start`、`find`、`check`、`all`、`sorted`、`get`、`isinstance`、`len`、`set`、`prompt`


<a id="fn-7"></a>
### `part_d`

- **定义**：`def part_d()`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:147`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L147)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part d（主要调用 `print`、`FakeEnv`、`start`、`prompt`）
- **主要调用**：`print`、`FakeEnv`、`start`、`prompt`、`check`、`close`、`getattr`


<a id="fn-8"></a>
### `part_e`

- **定义**：`def part_e()`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:173`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L173)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part e（主要调用 `print`、`FakeEnv`、`start`、`check`）
- **主要调用**：`print`、`FakeEnv`、`start`、`check`、`find`、`get`、`bool`、`close`


<a id="fn-9"></a>
### `part_f`

- **定义**：`def part_f()`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:202`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L202)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part f（主要调用 `print`、`FakeEnv`、`start`、`prompt`）
- **主要调用**：`print`、`FakeEnv`、`start`、`prompt`、`find`、`check`、`close`


<a id="fn-10"></a>
### `part_g`

- **定义**：`def part_g()`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:219`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L219)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part g（主要调用 `print`、`FakeEnv`、`start`、`prompt`）
- **主要调用**：`print`、`FakeEnv`、`start`、`prompt`、`frames_path`、`check`、`Path`、`close`、`read`、`sorted`


<a id="fn-11"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_zcode_spotcheck.py:239`（[查看源码](../../../../../tests/probes/m9_zcode_spotcheck.py#L239)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `fn`、`check`、`type`、`print`；返回 int）
- **主要调用**：`fn`、`check`、`type`、`print`、`len`
