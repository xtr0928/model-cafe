# `tests/probes/flow_state_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/flow_state_spotcheck.py) · 行数 401 · 类 0 · 函数/方法 10

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/flow_state_spotcheck.py`
- **语言/类型**：python
- **行数**：401
- **模块用途**：M3-T1 独立抽查：工作流解析与三层状态机。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M3-T1 独立抽查：工作流解析与三层状态机。

不采信子代理自己的测试；每一条都对着 M3 契约第 4、5 节自己验。
运行：python3 tests/probes/flow_state_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sqlite3`、`sys`、`tempfile`、`flowpkg`、`runner.flow`、`core.errors`、`core.events`、`runner.state`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 17 |
| `problems` | — | `[]` | 33 |
| `count` | — | `0` | 34 |
| `PKG` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'review-then-fix')` | 106 |
| `flow` | — | `load_flow(PKG)` | 107 |
| `ids` | — | `[n.id for n in flow.nodes]` | 111 |
| `unsup` | — | `[n.id for n in unsupported_nodes(flow)]` | 115 |
| `pos` | — | `{n.id: i for i, n in enumerate(flow.nodes)}` | 118 |
| `bad` | — | `[]` | 119 |
| `by_id` | — | `{n.id: n for n in flow.nodes}` | 128 |
| `n_plan` | — | `by_id['n_plan']` | 129 |
| `n_review` | — | `by_id['n_review']` | 130 |
| `n_fix` | — | `by_id['n_fix']` | 131 |
| `n_verify` | — | `by_id['n_verify']` | 132 |
| `BAD` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'broken-sample')` | 172 |
| `exc` | — | `expect_error('A6 坏包被拒（PRECONDITION_FAILED）', lambda: load_flow(BAD))` | 173 |
| `tmp` | — | `tempfile.mkdtemp(prefix='cafe-t1-spot-')` | 179 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/flow_state_spotcheck.py:37`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L37)）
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
- **定义位置**：`tests/probes/flow_state_spotcheck.py:47`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L47)）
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
### `stage_node`

- **定义**：`def stage_node(nid, inputs = (), outputs = ())`
- **定义位置**：`tests/probes/flow_state_spotcheck.py:60`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L60)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `nid` | — | — | 位置参数 | 是 | — |
  | `inputs` | — | `()` | 位置参数 | 否 | — |
  | `outputs` | — | `()` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 stage node（主要调用 `list`；返回 dict）
- **主要调用**：`list`


<a id="fn-3"></a>
### `in_port`

- **定义**：`def in_port(pid, frm)`
- **定义位置**：`tests/probes/flow_state_spotcheck.py:72`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L72)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pid` | — | — | 位置参数 | 是 | — |
  | `frm` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 in port（返回 dict）


<a id="fn-4"></a>
### `out_port`

- **定义**：`def out_port(pid)`
- **定义位置**：`tests/probes/flow_state_spotcheck.py:76`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L76)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pid` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 out port（返回 dict）


<a id="fn-5"></a>
### `mini`

- **定义**：`def mini(nodes, fmt = 'cafe.flow', version = '1.0.0')`
- **定义位置**：`tests/probes/flow_state_spotcheck.py:80`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L80)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `nodes` | — | — | 位置参数 | 是 | — |
  | `fmt` | — | `'cafe.flow'` | 位置参数 | 否 | — |
  | `version` | — | `'1.0.0'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 mini（返回 dict）


<a id="fn-6"></a>
### `build_pkg`

- **定义**：`def build_pkg(base, data)`
- **定义位置**：`tests/probes/flow_state_spotcheck.py:90`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L90)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `base` | — | — | 位置参数 | 是 | — |
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 pkg`
- **作用**：构建 pkg（主要调用 `join`、`makedirs`、`open`、`dump`；返回 变量 pkg）
- **主要调用**：`join`、`makedirs`、`open`、`dump`、`write_manifest`


<a id="fn-7"></a>
### `evs`

- **定义**：`def evs(run_id = None, typ = None, attempt_id = None)`
- **定义位置**：`tests/probes/flow_state_spotcheck.py:212`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L212)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `run_id` | — | `None` | 位置参数 | 否 | — |
  | `typ` | — | `None` | 位置参数 | 否 | — |
  | `attempt_id` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：函数 evs（主要调用 `read`、`to_dict`、`get`、`append`；返回 变量 out）
- **主要调用**：`read`、`to_dict`、`get`、`append`


<a id="fn-8"></a>
### `replay`

- **定义**：`def replay(typ, key_field, ident)`
- **定义位置**：`tests/probes/flow_state_spotcheck.py:298`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L298)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `typ` | — | — | 位置参数 | 是 | — |
  | `key_field` | — | — | 位置参数 | 是 | — |
  | `ident` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：函数 replay（主要调用 `read`、`to_dict`、`get`、`append`；返回 变量 out）
- **主要调用**：`read`、`to_dict`、`get`、`append`


<a id="fn-9"></a>
### `boom`

- **定义**：`def boom(*a, **k)`
- **定义位置**：`tests/probes/flow_state_spotcheck.py:318`（[查看源码](../../../../../tests/probes/flow_state_spotcheck.py#L318)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*a` | — | — | 可变位置参数 | 否 | — |
  | `**k` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom（主要调用 `RuntimeError`）
- **主要调用**：`RuntimeError`
- **可能抛出**：`RuntimeError`
