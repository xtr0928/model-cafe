# `tests/probes/m6_guidance_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m6_guidance_spotcheck.py) · 行数 309 · 类 2 · 函数/方法 10

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m6_guidance_spotcheck.py`
- **语言/类型**：python
- **行数**：309
- **模块用途**：M6-T3 独立抽查（主会话自写）：人类指导的 queue 档。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M6-T3 独立抽查（主会话自写）：人类指导的 queue 档。

P 命令表：agent.send_guidance 是 L2；agent.cancel 仍拒
Q 参数校验：长度上限 4000、空串／非字符串、白名单外键
R 存储：排队顺序、事件不含原文、落库脱敏、注入/过期事件
S 工头接线：只进下一个阶段、不打断当前轮；run 结束作废未注入
T 服务流：未批准不执行；批准后执行并排队
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`sqlite3`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 22 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M6G_SPOT_PLATFORM') or ROOT / 'platform')` | 23 |
| `GUIDANCE_EVENTS` | — | `{'agent.guidance.queued', 'agent.guidance.injected', 'agent.guidance.rejected'}` | 41 |

## 类与继承

<a id="cls-0"></a>
### `part_s.<locals>.Guiding`

- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:174`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L174)）
- **继承自**：`wiring.FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/probes/m6_guidance_spotcheck.py`](m6_guidance_spotcheck.py.md)
- **作用**：类 `part_s.<locals>.Guiding`
- **方法**（1）：`prompt`


<a id="cls-1"></a>
### `part_s.<locals>.Leftover`

- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:216`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L216)）
- **继承自**：`wiring.FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/probes/m6_guidance_spotcheck.py`](m6_guidance_spotcheck.py.md)
- **作用**：类 `part_s.<locals>.Leftover`
- **方法**（1）：`prompt`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:31`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L31)）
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
### `part_p`

- **定义**：`def part_p()`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:45`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L45)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part p（主要调用 `print`、`check`、`get`、`set`）
- **主要调用**：`print`、`check`、`get`、`set`


<a id="fn-2"></a>
### `part_q`

- **定义**：`def part_q()`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:60`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L60)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part q（主要调用 `print`、`Path`、`mkdtemp`、`EventStore`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`EventStore`、`str`、`ControlPlane`、`propose`、`check`、`enumerate`、`close`、`rmtree`


<a id="fn-3"></a>
### `part_q.<locals>.propose`

- **定义**：`def propose(cid, params, run_id = 'run_probe')`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:68`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L68)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cid` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | `'run_probe'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `propose()`
- **作用**：函数 propose（主要调用 `propose`；返回 propose()）
- **主要调用**：`propose`


<a id="fn-4"></a>
### `part_r`

- **定义**：`def part_r()`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:98`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L98)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part r（主要调用 `print`、`Path`、`mkdtemp`、`EventStore`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`EventStore`、`str`、`ensure_table`、`queue`、`pending_for_run`、`check`、`read`、`len`、`dumps`


<a id="fn-5"></a>
### `part_s`

- **定义**：`def part_s()`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:160`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L160)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part s（主要调用 `print`、`WiringTestBase`、`setUp`、`_patch`）
- **主要调用**：`print`、`WiringTestBase`、`setUp`、`_patch`、`run_workflow`、`only_run_id`、`events`、`check`、`len`、`get`、`connect`、`str`


<a id="fn-6"></a>
### `part_s.<locals>.Guiding.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:175`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L175)）
- **种类与所属**：方法，属于类 `part_s.<locals>.Guiding`（[part_s.<locals>.Guiding](m6_guidance_spotcheck.py.md#cls-0)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Turn()`
- **作用**：方法 prompt（主要调用 `append`、`len`、`queue`、`_Turn`；返回 _Turn()）
- **主要调用**：`append`、`len`、`queue`、`_Turn`


<a id="fn-7"></a>
### `part_s.<locals>.Leftover.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:217`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L217)）
- **种类与所属**：方法，属于类 `part_s.<locals>.Leftover`（[part_s.<locals>.Leftover](m6_guidance_spotcheck.py.md#cls-1)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Turn()`
- **作用**：方法 prompt（主要调用 `queue`、`_Turn`；返回 _Turn()）
- **主要调用**：`queue`、`_Turn`


<a id="fn-8"></a>
### `part_t`

- **定义**：`def part_t()`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:242`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L242)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part t（主要调用 `print`、`Path`、`mkdtemp`、`EventStore`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`EventStore`、`str`、`StateStore`、`create_run`、`ControlPlane`、`RevisionReader`、`propose`、`check`、`execute`


<a id="fn-9"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m6_guidance_spotcheck.py:291`（[查看源码](../../../../../tests/probes/m6_guidance_spotcheck.py#L291)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `fn`、`check`、`type`、`print`；返回 int）
- **主要调用**：`fn`、`check`、`type`、`print`、`len`
