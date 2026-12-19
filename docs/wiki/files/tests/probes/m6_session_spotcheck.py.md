# `tests/probes/m6_session_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m6_session_spotcheck.py) · 行数 366 · 类 1 · 函数/方法 17

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m6_session_spotcheck.py`
- **语言/类型**：python
- **行数**：366
- **模块用途**：M6-T4 独立抽查（主会话自写）：助手会话。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M6-T4 独立抽查（主会话自写）：助手会话。

A 系统提示的要点与密钥卫生
B 权限策略：只放行精确匹配的只读工具，其余全拒
C 隔离：独立空 cwd、没有 worktree、只挂 assistant_server
D 未启用：明确 PRECONDITION_FAILED
E ask 流程（假 AcpSession）：事件只四种、计数对、引用 id 过滤
F CLI 能解析与未启用时的退出码
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`re`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`、`types`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 25 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M6S_SPOT_PLATFORM') or ROOT / 'platform')` | 26 |
| `BINDING_OK` | — | `'schema = 1\\n\\n[assistant]\\nenabled = true\\nname = "platform-helper"\\nallow_commands = ["…` | 43 |
| `BINDING_OFF` | — | `'schema = 1\\n\\n[assistant]\\nenabled = false\\n'` | 51 |
| `BINDING_NONE` | — | `'schema = 1\\n\\n[bind.writer]\\nharness = "kimi"\\n'` | 57 |
| `SECRET` | — | `'sk-liveFAKE0123456789abcd'` | 63 |

## 类与继承

<a id="cls-0"></a>
### `part_e.<locals>.Fake`

- **定义位置**：`tests/probes/m6_session_spotcheck.py:215`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L215)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/probes/m6_session_spotcheck.py`](m6_session_spotcheck.py.md)
- **作用**：类 `part_e.<locals>.Fake`
- **类属性/常量**：`instances` = `[]`、`answer` = `''`
- **方法**（5）：`__init__`、`start`、`set_mode`、`prompt`、`close`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:33`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L33)）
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
### `_mk`

- **定义**：`def _mk(tmp, text)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:66`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L66)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：内部辅助 mk（主要调用 `Path`、`write_text`；返回 变量 path）
- **主要调用**：`Path`、`write_text`


<a id="fn-2"></a>
### `_mkdata`

- **定义**：`def _mkdata(tmp)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:72`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L72)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 mkdata（主要调用 `Path`、`mkdir`、`EventStore`、`str`；返回 tuple）
- **主要调用**：`Path`、`mkdir`、`EventStore`、`str`、`append`、`close`


<a id="fn-3"></a>
### `part_a`

- **定义**：`def part_a()`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:82`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L82)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part a（主要调用 `print`、`system_prompt`、`check`、`search`）
- **主要调用**：`print`、`system_prompt`、`check`、`search`、`isinstance`、`len`


<a id="fn-4"></a>
### `part_b`

- **定义**：`def part_b(session_holder)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:97`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L97)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `session_holder` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part b（主要调用 `print`、`session_holder`、`_DecisionLog`、`_policy`）
- **主要调用**：`print`、`session_holder`、`_DecisionLog`、`_policy`、`policy`、`params`、`check`、`get`、`allowed_tool_titles`、`len`、`tool_names`、`all`


<a id="fn-5"></a>
### `part_b.<locals>.params`

- **定义**：`def params(title, options = True)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:105`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L105)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |
  | `options` | — | `True` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 item`
- **作用**：函数 params（返回 变量 item）


<a id="fn-6"></a>
### `part_c`

- **定义**：`def part_c(session_holder)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:147`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L147)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `session_holder` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part c（主要调用 `print`、`session_holder`、`_new_workdir`、`check`）
- **主要调用**：`print`、`session_holder`、`_new_workdir`、`check`、`is_dir`、`list`、`iterdir`、`str`、`_mcp_servers`、`len`、`endswith`、`realpath`


<a id="fn-7"></a>
### `part_d`

- **定义**：`def part_d()`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:181`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L181)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part d（主要调用 `print`、`mkdtemp`、`_mk`、`AssistantSession`）
- **主要调用**：`print`、`mkdtemp`、`_mk`、`AssistantSession`、`Path`、`check`、`getattr`、`str`、`rmtree`


<a id="fn-8"></a>
### `part_e`

- **定义**：`def part_e()`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:205`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L205)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part e（主要调用 `print`、`mkdtemp`、`_mk`、`_mkdata`）
- **主要调用**：`print`、`mkdtemp`、`_mk`、`_mkdata`、`AssistantSession`、`ask`、`check`、`isinstance`、`get`、`len`、`close`、`EventStore`


<a id="fn-9"></a>
### `part_e.<locals>.Fake.__init__`

- **定义**：`def __init__(self, **kwargs)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:218`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L218)）
- **种类与所属**：方法，属于类 `part_e.<locals>.Fake`（[part_e.<locals>.Fake](m6_session_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `part_e.<locals>.Fake` 实例
- **主要调用**：`append`


<a id="fn-10"></a>
### `part_e.<locals>.Fake.start`

- **定义**：`def start(self)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:230`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L230)）
- **种类与所属**：方法，属于类 `part_e.<locals>.Fake`（[part_e.<locals>.Fake](m6_session_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 start


<a id="fn-11"></a>
### `part_e.<locals>.Fake.set_mode`

- **定义**：`def set_mode(self, m)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:233`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L233)）
- **种类与所属**：方法，属于类 `part_e.<locals>.Fake`（[part_e.<locals>.Fake](m6_session_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `m` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set mode（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-12"></a>
### `part_e.<locals>.Fake.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:236`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L236)）
- **种类与所属**：方法，属于类 `part_e.<locals>.Fake`（[part_e.<locals>.Fake](m6_session_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `SimpleNamespace()`
- **作用**：方法 prompt（主要调用 `append`、`get`、`policy`、`SimpleNamespace`；返回 SimpleNamespace()）
- **主要调用**：`append`、`get`、`policy`、`SimpleNamespace`


<a id="fn-13"></a>
### `part_e.<locals>.Fake.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:246`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L246)）
- **种类与所属**：方法，属于类 `part_e.<locals>.Fake`（[part_e.<locals>.Fake](m6_session_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close


<a id="fn-14"></a>
### `part_f`

- **定义**：`def part_f()`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:297`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L297)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part f（主要调用 `print`、`mkdtemp`、`dict`、`run`）
- **主要调用**：`print`、`mkdtemp`、`dict`、`run`、`str`、`check`、`_mk`、`Path`、`rmtree`


<a id="fn-15"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:320`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L320)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `fn`、`check`、`type`、`get`；返回 int）
- **主要调用**：`fn`、`check`、`type`、`get`、`close`、`rmtree`、`print`、`len`


<a id="fn-16"></a>
### `main.<locals>.get_session`

- **定义**：`def get_session()`
- **定义位置**：`tests/probes/m6_session_spotcheck.py:323`（[查看源码](../../../../../tests/probes/m6_session_spotcheck.py#L323)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `表达式`
- **作用**：获取 session（主要调用 `mkdtemp`、`_mk`、`_mkdata`、`AssistantSession`；返回 表达式）
- **主要调用**：`mkdtemp`、`_mk`、`_mkdata`、`AssistantSession`
