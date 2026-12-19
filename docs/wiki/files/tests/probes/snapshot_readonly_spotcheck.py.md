# `tests/probes/snapshot_readonly_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/snapshot_readonly_spotcheck.py) · 行数 228 · 类 2 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/snapshot_readonly_spotcheck.py`
- **语言/类型**：python
- **行数**：228
- **模块用途**：M4-T1 独立抽查：工作区快照与只读裁决。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4-T1 独立抽查：工作区快照与只读裁决。

不采信子代理自己的测试；每一条都对着 M4 契约第 4、5 节与第 3 节第 2 到 8 条自己验。
运行：python3 tests/probes/snapshot_readonly_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`hashlib`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`runner`、`runner.snapshot`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 17 |
| `problems` | — | `[]` | 23 |
| `count` | — | `0` | 24 |
| `tmp` | — | `tempfile.mkdtemp(prefix='cafe-m4-t1-')` | 48 |

## 类与继承

<a id="cls-0"></a>
### `FakeSession`

- **定义位置**：`tests/probes/snapshot_readonly_spotcheck.py:194`（[查看源码](../../../../../tests/probes/snapshot_readonly_spotcheck.py#L194)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/snapshot_readonly_spotcheck.py`](snapshot_readonly_spotcheck.py.md)
- **作用**：类 `FakeSession`
- **方法**（2）：`__init__`、`set_mode`


<a id="cls-1"></a>
### `NoSetter`

- **定义位置**：`tests/probes/snapshot_readonly_spotcheck.py:213`（[查看源码](../../../../../tests/probes/snapshot_readonly_spotcheck.py#L213)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/snapshot_readonly_spotcheck.py`](snapshot_readonly_spotcheck.py.md)
- **作用**：类 `NoSetter`
- **方法**：无


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/snapshot_readonly_spotcheck.py:27`（[查看源码](../../../../../tests/probes/snapshot_readonly_spotcheck.py#L27)）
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
### `git`

- **定义**：`def git(args, cwd)`
- **定义位置**：`tests/probes/snapshot_readonly_spotcheck.py:37`（[查看源码](../../../../../tests/probes/snapshot_readonly_spotcheck.py#L37)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 git（主要调用 `run`）
- **主要调用**：`run`


<a id="fn-2"></a>
### `write`

- **定义**：`def write(path, text)`
- **定义位置**：`tests/probes/snapshot_readonly_spotcheck.py:42`（[查看源码](../../../../../tests/probes/snapshot_readonly_spotcheck.py#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 write（主要调用 `makedirs`、`dirname`、`open`、`write`）
- **主要调用**：`makedirs`、`dirname`、`open`、`write`


<a id="fn-3"></a>
### `req`

- **定义**：`def req(title, raw = None)`
- **定义位置**：`tests/probes/snapshot_readonly_spotcheck.py:150`（[查看源码](../../../../../tests/probes/snapshot_readonly_spotcheck.py#L150)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |
  | `raw` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 req（返回 dict）


<a id="fn-4"></a>
### `FakeSession.__init__`

- **定义**：`def __init__(self, fail = False)`
- **定义位置**：`tests/probes/snapshot_readonly_spotcheck.py:195`（[查看源码](../../../../../tests/probes/snapshot_readonly_spotcheck.py#L195)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](snapshot_readonly_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fail` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeSession` 实例


<a id="fn-5"></a>
### `FakeSession.set_mode`

- **定义**：`def set_mode(self, mode)`
- **定义位置**：`tests/probes/snapshot_readonly_spotcheck.py:199`（[查看源码](../../../../../tests/probes/snapshot_readonly_spotcheck.py#L199)）
- **种类与所属**：方法，属于类 `FakeSession`（[FakeSession](snapshot_readonly_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set mode（主要调用 `RuntimeError`）
- **主要调用**：`RuntimeError`
- **可能抛出**：`RuntimeError`
