# `tests/probes/m5_service_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m5_service_spotcheck.py) · 行数 456 · 类 1 · 函数/方法 17

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m5_service_spotcheck.py`
- **语言/类型**：python
- **行数**：456
- **模块用途**：M5-T3 独立抽查：控制面、五个执行器与工头取消。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M5-T3 独立抽查：控制面、五个执行器与工头取消。

不采信子代理自己的测试。按 M5 契约第 0、7、8 节与第 13 节逐条验：
三条完成标志（未经批准不能执行 L2／目标变了旧批准失效／重复命令不产生第二次执行）、
检查顺序、一次性与过期、助手身份、dry_run、L1 自动放行、撤销命令、不停在中间态、
run.cancel 只登记请求、工头取消与老数据目录兼容、控制面只监听 127.0.0.1。
运行：python3 tests/probes/m5_service_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`inspect`、`json`、`os`、`shutil`、`socket`、`sqlite3`、`subprocess`、`sys`、`tempfile`、`time`、`core.errors`、`core.events`、`control`、`control.service`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 24 |
| `problems` | — | `[]` | 34 |
| `count` | — | `0` | 35 |
| `current_section` | — | `''` | 36 |

## 类与继承

<a id="cls-0"></a>
### `Counter`

- **定义位置**：`tests/probes/m5_service_spotcheck.py:103`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L103)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/probes/m5_service_spotcheck.py`](m5_service_spotcheck.py.md)
- **作用**：类 `Counter`
- **方法**（2）：`__init__`、`__call__`


## 函数与方法

<a id="fn-0"></a>
### `section`

- **定义**：`def section(title)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:39`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L39)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：打段落标题，并记下当前段落（抽查崩了要能说出崩在哪一段）。
- **主要调用**：`print`

<details><summary>docstring / 说明原文</summary>

```text
打段落标题，并记下当前段落（抽查崩了要能说出崩在哪一段）。
```
</details>


<a id="fn-1"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:46`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L46)）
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


<a id="fn-2"></a>
### `types_of`

- **定义**：`def types_of(store, after = 0)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:56`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L56)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `after` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 types of（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-3"></a>
### `events_of`

- **定义**：`def events_of(store, after = 0)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:60`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L60)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `after` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：函数 events of（主要调用 `read`；返回 list/生成器）
- **主要调用**：`read`


<a id="fn-4"></a>
### `pending_approval_id`

- **定义**：`def pending_approval_id(db_path, command_id)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:64`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L64)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `db_path` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式|None`
- **作用**：函数 pending approval id（主要调用 `connect`、`execute`、`close`；返回 表达式|None）
- **主要调用**：`connect`、`execute`、`close`


<a id="fn-5"></a>
### `count_approvals`

- **定义**：`def count_approvals(db_path, command_id)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:75`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L75)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `db_path` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：函数 count approvals（主要调用 `connect`、`execute`、`close`；返回 表达式）
- **主要调用**：`connect`、`execute`、`close`


<a id="fn-6"></a>
### `run_control_row`

- **定义**：`def run_control_row(db_path, run_id)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:84`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L84)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `db_path` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 row`
- **作用**：运行 control row（主要调用 `connect`、`execute`、`close`；返回 变量 row）
- **主要调用**：`connect`、`execute`、`close`


<a id="fn-7"></a>
### `free_port`

- **定义**：`def free_port()`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:95`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L95)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `变量 port`
- **作用**：函数 free port（主要调用 `socket`、`bind`、`getsockname`、`close`；返回 变量 port）
- **主要调用**：`socket`、`bind`、`getsockname`、`close`


<a id="fn-8"></a>
### `Counter.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:104`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L104)）
- **种类与所属**：方法，属于类 `Counter`（[Counter](m5_service_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Counter` 实例


<a id="fn-9"></a>
### `Counter.__call__`

- **定义**：`def __call__(self, command, context = None)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:107`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L107)）
- **种类与所属**：方法，属于类 `Counter`（[Counter](m5_service_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 call（返回 dict）


<a id="fn-10"></a>
### `make_pkg`

- **定义**：`def make_pkg(tmp)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:112`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L112)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 pkg`
- **作用**：构造 pkg（主要调用 `join`、`copytree`；返回 变量 pkg）
- **主要调用**：`join`、`copytree`


<a id="fn-11"></a>
### `base_request`

- **定义**：`def base_request(pkg, binding, **over)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:119`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L119)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |
  | `binding` | — | — | 位置参数 | 是 | — |
  | `**over` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 req`
- **作用**：函数 base request（主要调用 `join`、`update`；返回 变量 req）
- **主要调用**：`join`、`update`


<a id="fn-12"></a>
### `_main_body`

- **定义**：`def _main_body()`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:135`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L135)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：内部辅助 main body（主要调用 `mkdtemp`、`join`、`EventStore`、`ControlPlane`；返回 int）
- **主要调用**：`mkdtemp`、`join`、`EventStore`、`ControlPlane`、`make_pkg`、`copyfile`、`RevisionReader`、`Counter`、`register`、`section`、`propose`、`new_request`


<a id="fn-13"></a>
### `_main_body.<locals>.new_request`

- **定义**：`def new_request(cid, **over)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:151`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L151)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cid` | — | — | 位置参数 | 是 | — |
  | `**over` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 req`
- **作用**：函数 new request（主要调用 `base_request`、`dict`、`workflow_revision`；返回 变量 req）
- **主要调用**：`base_request`、`dict`、`workflow_revision`


<a id="fn-14"></a>
### `_main_body.<locals>.boom`

- **定义**：`def boom(command, context = None)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:325`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L325)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | — | — | 位置参数 | 是 | — |
  | `context` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `PlatformError`）
- **主要调用**：`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-15"></a>
### `_mutate_pkg`

- **定义**：`def _mutate_pkg(pkg)`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:428`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L428)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 mutate pkg（主要调用 `join`、`open`、`load`、`str`）
- **主要调用**：`join`、`open`、`load`、`str`、`get`、`dump`、`write_manifest`


<a id="fn-16"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m5_service_spotcheck.py:439`（[查看源码](../../../../../tests/probes/m5_service_spotcheck.py#L439)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `_main_body() | int`
- **作用**：跑抽查；自己崩了也要报成「不过」，不能只留一个非零退出码。
- **主要调用**：`_main_body`、`print`、`type`、`append`、`len`

<details><summary>docstring / 说明原文</summary>

```text
跑抽查；自己崩了也要报成「不过」，不能只留一个非零退出码。
```
</details>
