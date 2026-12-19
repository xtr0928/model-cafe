# `tests/probes/m4_leftovers_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m4_leftovers_spotcheck.py) · 行数 454 · 类 5 · 函数/方法 15

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m4_leftovers_spotcheck.py`
- **语言/类型**：python
- **行数**：454
- **模块用途**：M4 四项遗留的独立抽查（主会话自写，不采信子代理报告与测试文件结论）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4 四项遗留的独立抽查（主会话自写，不采信子代理报告与测试文件结论）。

核查对象：工作区里的真实实现。四项：
  1. 权限拒绝实时落盘（不是阶段结束才补）。
  2. 真实 workflow 哈希回填，且只允许替换 sha256:unknown。
  3. 只读档位按阶段 mode 独立上报，不冒充运行锁结果。
  4. edit + worktree 真实隔离、成功保留、失败清理、非 edit 明确拒绝。

运行：python3 tests/probes/m4_leftovers_spotcheck.py
退出码：0 全部事实成立；1 有事实不成立。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`re`、`shutil`、`sys`、`tempfile`、`pathlib`、`types`、`unittest`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 29 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M4_SPOT_PLATFORM') or ROOT / 'platform')` | 30 |
| `TESTS_DIR` | — | `Path(os.environ.get('M4_SPOT_TESTS') or ROOT / 'tests')` | 31 |
| `problems` | — | `[]` | 36 |
| `count` | — | `0` | 37 |

## 类与继承

<a id="cls-0"></a>
### `part_e.<locals>.Writer`

- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:260`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L260)）
- **继承自**：`wiring.FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/probes/m4_leftovers_spotcheck.py`](m4_leftovers_spotcheck.py.md)
- **作用**：类 `part_e.<locals>.Writer`
- **方法**（1）：`prompt`


<a id="cls-1"></a>
### `part_e.<locals>.Boom`

- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:266`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L266)）
- **继承自**：`wiring.FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/probes/m4_leftovers_spotcheck.py`](m4_leftovers_spotcheck.py.md)
- **作用**：类 `part_e.<locals>.Boom`
- **方法**（1）：`prompt`


<a id="cls-2"></a>
### `part_f.<locals>.QuotaTurn`

- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:376`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L376)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/probes/m4_leftovers_spotcheck.py`](m4_leftovers_spotcheck.py.md)
- **作用**：类 `part_f.<locals>.QuotaTurn`
- **类属性/常量**：`status` = `'failed'`、`text` = `''`、`usage` = `None`、`error` = `{'category': 'usage_limit', 'message': 'quota', 'details': {`
- **方法**：无


<a id="cls-3"></a>
### `part_f.<locals>.Quota`

- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:382`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L382)）
- **继承自**：`wiring.FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/probes/m4_leftovers_spotcheck.py`](m4_leftovers_spotcheck.py.md)
- **作用**：类 `part_f.<locals>.Quota`
- **方法**（1）：`prompt`


<a id="cls-4"></a>
### `part_f.<locals>.Weird`

- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:386`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L386)）
- **继承自**：`wiring.FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/probes/m4_leftovers_spotcheck.py`](m4_leftovers_spotcheck.py.md)
- **作用**：类 `part_f.<locals>.Weird`
- **方法**（1）：`prompt`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:40`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L40)）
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
### `read_source`

- **定义**：`def read_source(rel)`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:50`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L50)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `read_text()|str`
- **作用**：读取 source（主要调用 `is_file`、`read_text`；返回 read_text()|str）
- **主要调用**：`is_file`、`read_text`


<a id="fn-2"></a>
### `part_a`

- **定义**：`def part_a()`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:56`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L56)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part a（主要调用 `print`、`read_source`、`check`、`search`）
- **主要调用**：`print`、`read_source`、`check`、`search`


<a id="fn-3"></a>
### `part_b`

- **定义**：`def part_b()`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:92`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L92)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part b（主要调用 `print`、`AcpTestBase`、`setUp`、`_DeniedCollector`）
- **主要调用**：`print`、`AcpTestBase`、`setUp`、`_DeniedCollector`、`_permission_guard`、`make_session`、`start`、`prompt`、`events`、`check`、`len`、`bool`


<a id="fn-4"></a>
### `part_c`

- **定义**：`def part_c()`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:139`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L139)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part c（主要调用 `print`、`mkdtemp`、`EventStore`、`StateStore`）
- **主要调用**：`print`、`mkdtemp`、`EventStore`、`StateStore`、`create_run`、`check`、`backfill_run_workflow`、`get_run`、`close`、`rmtree`、`WiringTestBase`、`setUp`


<a id="fn-5"></a>
### `part_d`

- **定义**：`def part_d()`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:196`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L196)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part d（主要调用 `print`、`SimpleNamespace`、`evaluate`、`check`）
- **主要调用**：`print`、`SimpleNamespace`、`evaluate`、`check`、`len`、`bool`


<a id="fn-6"></a>
### `part_d.<locals>.evaluate`

- **定义**：`def evaluate(profile, nodes, roles = None)`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:200`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L200)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |
  | `nodes` | — | — | 位置参数 | 是 | — |
  | `roles` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：函数 evaluate（主要调用 `SimpleNamespace`、`object`、`evaluate`、`report_payload`；返回 表达式）
- **主要调用**：`SimpleNamespace`、`object`、`evaluate`、`report_payload`


<a id="fn-7"></a>
### `part_e`

- **定义**：`def part_e()`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:252`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L252)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part e（主要调用 `print`、`WiringTestBase`、`setUp`、`configure`）
- **主要调用**：`print`、`WiringTestBase`、`setUp`、`configure`、`run_workflow`、`Path`、`check`、`is_dir`、`str`、`first`、`events`、`only_run_id`


<a id="fn-8"></a>
### `part_e.<locals>.Writer.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:261`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L261)）
- **种类与所属**：方法，属于类 `part_e.<locals>.Writer`（[part_e.<locals>.Writer](m4_leftovers_spotcheck.py.md#cls-0)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Turn()`
- **作用**：方法 prompt（主要调用 `Path`、`write_text`、`_Turn`；返回 _Turn()）
- **主要调用**：`Path`、`write_text`、`_Turn`


<a id="fn-9"></a>
### `part_e.<locals>.Boom.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:267`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L267)）
- **种类与所属**：方法，属于类 `part_e.<locals>.Boom`（[part_e.<locals>.Boom](m4_leftovers_spotcheck.py.md#cls-1)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 prompt（主要调用 `Path`、`PlatformError`）
- **主要调用**：`Path`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-10"></a>
### `part_e.<locals>.configure`

- **定义**：`def configure(base, session_cls, mode = 'edit', worktree = True)`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:273`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L273)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `base` | — | — | 位置参数 | 是 | — |
  | `session_cls` | — | — | 位置参数 | 是 | — |
  | `mode` | — | `'edit'` | 位置参数 | 否 | — |
  | `worktree` | — | `True` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 configure（主要调用 `_patch`、`_Bind`、`str`、`_Node`）
- **主要调用**：`_patch`、`_Bind`、`str`、`_Node`


<a id="fn-11"></a>
### `part_f`

- **定义**：`def part_f()`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:370`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L370)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part f（主要调用 `print`、`WiringTestBase`、`setUp`、`_patch`）
- **主要调用**：`print`、`WiringTestBase`、`setUp`、`_patch`、`run_workflow`、`check`、`getattr`、`events`、`only_run_id`、`first`、`bool`、`get`


<a id="fn-12"></a>
### `part_f.<locals>.Quota.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:383`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L383)）
- **种类与所属**：方法，属于类 `part_f.<locals>.Quota`（[part_f.<locals>.Quota](m4_leftovers_spotcheck.py.md#cls-3)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `QuotaTurn()`
- **作用**：方法 prompt（主要调用 `QuotaTurn`；返回 QuotaTurn()）
- **主要调用**：`QuotaTurn`


<a id="fn-13"></a>
### `part_f.<locals>.Weird.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:387`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L387)）
- **种类与所属**：方法，属于类 `part_f.<locals>.Weird`（[part_f.<locals>.Weird](m4_leftovers_spotcheck.py.md#cls-4)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 turn`
- **作用**：方法 prompt（主要调用 `QuotaTurn`；返回 变量 turn）
- **主要调用**：`QuotaTurn`


<a id="fn-14"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m4_leftovers_spotcheck.py:435`（[查看源码](../../../../../tests/probes/m4_leftovers_spotcheck.py#L435)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `part_a`、`part_b`、`part_c`、`part_d`；返回 int）
- **主要调用**：`part_a`、`part_b`、`part_c`、`part_d`、`part_e`、`part_f`、`print`、`len`
