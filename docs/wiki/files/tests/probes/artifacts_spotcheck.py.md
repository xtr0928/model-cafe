# `tests/probes/artifacts_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/artifacts_spotcheck.py) · 行数 499 · 类 1 · 函数/方法 7

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/artifacts_spotcheck.py`
- **语言/类型**：python
- **行数**：499
- **模块用途**：M3-T3 独立抽查：JSON Schema 校验器、产物不可变存储、提交通道泛化。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M3-T3 独立抽查：JSON Schema 校验器、产物不可变存储、提交通道泛化。

不采信子代理自己的测试；每一条都对着 M3 契约第 8 节自己验。
运行：python3 tests/probes/artifacts_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`runner.artifacts`、`core.errors`、`core.jsonschema`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 17 |
| `SERVER` | — | `os.path.join(ROOT, 'platform', 'mcp', 'submit_server.py')` | 25 |
| `problems` | — | `[]` | 27 |
| `count` | — | `0` | 28 |
| `want_kw` | — | `('type', 'required', 'properties', 'items', 'enum', 'additionalProperties', 'minimum', 'm…` | 58 |
| `SCHEMA` | — | `{'type': 'object', 'required': ['verdict', 'summary'], 'properties': {'verdict': {'type':…` | 62 |
| `good` | — | `{'verdict': 'pass', 'summary': 'ok', 'score': 60, 'tag': 'abc', 'items': [{'id': 'a'}, {'…` | 75 |
| `tmp` | — | `tempfile.mkdtemp(prefix='cafe-t3-spot-')` | 106 |

## 类与继承

<a id="cls-0"></a>
### `FakePort`

- **定义位置**：`tests/probes/artifacts_spotcheck.py:297`（[查看源码](../../../../../tests/probes/artifacts_spotcheck.py#L297)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/artifacts_spotcheck.py`](artifacts_spotcheck.py.md)
- **作用**：类 `FakePort`
- **方法**（1）：`__init__`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/artifacts_spotcheck.py:31`（[查看源码](../../../../../tests/probes/artifacts_spotcheck.py#L31)）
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
### `expect_error`

- **定义**：`def expect_error(name, fn, category = ErrorCategory.PRECONDITION_FAILED)`
- **定义位置**：`tests/probes/artifacts_spotcheck.py:41`（[查看源码](../../../../../tests/probes/artifacts_spotcheck.py#L41)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `fn` | — | — | 位置参数 | 是 | — |
  | `category` | — | `ErrorCategory.PRECONDITION_FAILED` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 exc | None`
- **作用**：函数 expect error（主要调用 `fn`、`check`；返回 变量 exc/None）
- **主要调用**：`fn`、`check`


<a id="fn-2"></a>
### `write_stage`

- **定义**：`def write_stage(attempt_id, files)`
- **定义位置**：`tests/probes/artifacts_spotcheck.py:117`（[查看源码](../../../../../tests/probes/artifacts_spotcheck.py#L117)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `attempt_id` | — | — | 位置参数 | 是 | — |
  | `files` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 area`
- **作用**：写入 stage（主要调用 `stage_area`、`items`、`join`、`makedirs`；返回 变量 area）
- **主要调用**：`stage_area`、`items`、`join`、`makedirs`、`dirname`、`isinstance`、`open`、`write`


<a id="fn-3"></a>
### `FakePort.__init__`

- **定义**：`def __init__(self, pid, kind, path, required = True, schema = None)`
- **定义位置**：`tests/probes/artifacts_spotcheck.py:298`（[查看源码](../../../../../tests/probes/artifacts_spotcheck.py#L298)）
- **种类与所属**：方法，属于类 `FakePort`（[FakePort](artifacts_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `pid` | — | — | 位置参数 | 是 | — |
  | `kind` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `required` | — | `True` | 位置参数 | 否 | — |
  | `schema` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakePort` 实例


<a id="fn-4"></a>
### `run_server`

- **定义**：`def run_server(msgs, spec_path = None, out_dir = outdir)`
- **定义位置**：`tests/probes/artifacts_spotcheck.py:320`（[查看源码](../../../../../tests/probes/artifacts_spotcheck.py#L320)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `msgs` | — | — | 位置参数 | 是 | — |
  | `spec_path` | — | `None` | 位置参数 | 否 | — |
  | `out_dir` | — | `outdir` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：运行 server（主要调用 `dict`、`pop`、`join`、`dumps`；返回 tuple）
- **主要调用**：`dict`、`pop`、`join`、`dumps`、`run`、`encode`、`decode`、`strip`、`append`、`loads`


<a id="fn-5"></a>
### `by_id`

- **定义**：`def by_id(replies, mid)`
- **定义位置**：`tests/probes/artifacts_spotcheck.py:339`（[查看源码](../../../../../tests/probes/artifacts_spotcheck.py#L339)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `replies` | — | — | 位置参数 | 是 | — |
  | `mid` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 r | None`
- **作用**：函数 by id（主要调用 `get`；返回 变量 r/None）
- **主要调用**：`get`


<a id="fn-6"></a>
### `call`

- **定义**：`def call(mid, name, args)`
- **定义位置**：`tests/probes/artifacts_spotcheck.py:427`（[查看源码](../../../../../tests/probes/artifacts_spotcheck.py#L427)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mid` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 call（返回 dict）
