# `platform/runner/flow.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/flow.py) · 行数 283 · 类 3 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/flow.py`
- **语言/类型**：python
- **行数**：283
- **模块用途**：工作流解析：只认 M1 的 flow.json（format 为 cafe.flow）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
工作流解析：只认 M1 的 flow.json（format 为 cafe.flow）。

规矩（M3 契约第 3 节）：

- 十项校验与 workflow_hash 都直接用 platform/flowpkg.py，不自己重算哈希，
  也不造第二套工作流格式。
- 校验不通过就抛 PlatformError（PRECONDITION_FAILED），details 里带校验结论。
- nodes 按 inputs 的 from_ref 做拓扑排序；依赖成环由校验器第 03 项拦下。
- globals.prompts 里 apply_to 为 all 时对每个 agent_stage 节点生效。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`dataclasses`、`flowpkg`、`core.errors`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `FLOW_FORMAT` | — | `'cafe.flow'` | 25 |
| `FLOW_FORMAT_MAJOR` | — | `'1'` | 26 |
| `AGENT_STAGE` | — | `'agent_stage'` | 29 |
| `JSON_VALIDATOR` | — | `'json_validator'` | 30 |
| `NOTE` | — | `'note'` | 31 |
| `SUPPORTED_NODE_TYPES` | — | `(AGENT_STAGE, JSON_VALIDATOR, NOTE)` | 32 |

## 类与继承

<a id="cls-0"></a>
### `Port`

- **定义位置**：`platform/runner/flow.py:36`（[查看源码](../../../../../platform/runner/flow.py#L36)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/runner/flow.py`](flow.py.md)
- **作用**：端口。输入端口的 from_ref 指来源（形如 n_plan.plan），None 表示外部输入。
- **类属性/常量**：`id` = `str`、`type` = `str`、`label` = `str`、`path` = `str | None`、`schema` = `str | None`、`required` = `bool`、`from_ref` = `str | None`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
端口。输入端口的 from_ref 指来源（形如 n_plan.plan），None 表示外部输入。
```
</details>


<a id="cls-1"></a>
### `Node`

- **定义位置**：`platform/runner/flow.py:49`（[查看源码](../../../../../platform/runner/flow.py#L49)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/runner/flow.py`](flow.py.md)
- **作用**：工作流里的一个节点。
- **类属性/常量**：`id` = `str`、`type` = `str`、`title` = `str`、`role` = `str | None`、`mode` = `str | None`、`worktree` = `bool`、`prompt_template` = `str`、`prompt_variables` = `tuple`、`system_file` = `str | None`、`inputs` = `tuple`、`outputs` = `tuple`、`timeout_s` = `int | None`、`budget_tokens` = `int | None`、`must_fix` = `bool`、`gate` = `dict | None`、`raw` = `dict`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
工作流里的一个节点。
```
</details>


<a id="cls-2"></a>
### `Flow`

- **定义位置**：`platform/runner/flow.py:72`（[查看源码](../../../../../platform/runner/flow.py#L72)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/runner/flow.py`](flow.py.md)
- **作用**：一份工作流定义。nodes 已按拓扑序排好。
- **类属性/常量**：`id` = `str`、`name` = `str`、`version` = `str`、`workflow_hash` = `str`、`roles` = `dict`、`nodes` = `tuple`、`runtime` = `dict`、`globals_prompts` = `tuple`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
一份工作流定义。nodes 已按拓扑序排好。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_port`

- **定义**：`def _port(raw: dict, *, is_input: bool) -> Port`
- **定义位置**：`platform/runner/flow.py:85`（[查看源码](../../../../../platform/runner/flow.py#L85)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | `dict` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `is_input` | `bool` | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `Port`；静态推断 `Port()`
- **作用**：把 flow.json 里的端口字典变成 Port。
- **主要调用**：`isinstance`、`Port`、`get`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
把 flow.json 里的端口字典变成 Port。
```
</details>


<a id="fn-1"></a>
### `_node`

- **定义**：`def _node(raw: dict) -> Node`
- **定义位置**：`platform/runner/flow.py:100`（[查看源码](../../../../../platform/runner/flow.py#L100)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Node`；静态推断 `Node()`
- **作用**：把 flow.json 里的节点字典变成 Node。
- **主要调用**：`isinstance`、`get`、`Node`、`bool`、`tuple`、`_port`、`dict`

<details><summary>docstring / 说明原文</summary>

```text
把 flow.json 里的节点字典变成 Node。
```
</details>


<a id="fn-2"></a>
### `_upstream_ids`

- **定义**：`def _upstream_ids(node: Node, known: set) -> set`
- **定义位置**：`platform/runner/flow.py:131`（[查看源码](../../../../../platform/runner/flow.py#L131)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `Node` | — | 位置参数 | 是 | — |
  | `known` | `set` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `set`；静态推断 `变量 up`
- **作用**：节点依赖的上游节点 id（来自 inputs 的 from_ref）。
- **主要调用**：`set`、`str`、`add`

<details><summary>docstring / 说明原文</summary>

```text
节点依赖的上游节点 id（来自 inputs 的 from_ref）。
```
</details>


<a id="fn-3"></a>
### `_topo_sort`

- **定义**：`def _topo_sort(nodes: list) -> tuple`
- **定义位置**：`platform/runner/flow.py:143`（[查看源码](../../../../../platform/runner/flow.py#L143)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `nodes` | `list` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：按 inputs 的 from_ref 做拓扑排序。
- **主要调用**：`enumerate`、`set`、`visit`、`tuple`

<details><summary>docstring / 说明原文</summary>

```text
按 inputs 的 from_ref 做拓扑排序。

深度优先：先走上游，再排自己，所以一条依赖链会连着排。
同一层里按 flow.json 里的原始先后排，保证顺序稳定可预期。
依赖成环由校验器第 03 项拦下；这里再兜一层，兜不住就报错。
```
</details>


<a id="fn-4"></a>
### `_topo_sort.<locals>.visit`

- **定义**：`def visit(node_id, stack)`
- **定义位置**：`platform/runner/flow.py:158`（[查看源码](../../../../../platform/runner/flow.py#L158)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node_id` | — | — | 位置参数 | 是 | — |
  | `stack` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 visit（主要调用 `get`、`PlatformError`、`index`、`_upstream_ids`）
- **主要调用**：`get`、`PlatformError`、`index`、`_upstream_ids`、`sorted`、`visit`、`append`
- **可能抛出**：`PlatformError`


<a id="fn-5"></a>
### `_globals_prompts`

- **定义**：`def _globals_prompts(data: dict) -> tuple`
- **定义位置**：`platform/runner/flow.py:181`（[查看源码](../../../../../platform/runner/flow.py#L181)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：globals.prompts 数组；每条带上 globals.apply_to（缺省按 all 处理）。
- **主要调用**：`get`、`isinstance`、`append`、`dict`、`tuple`

<details><summary>docstring / 说明原文</summary>

```text
globals.prompts 数组；每条带上 globals.apply_to（缺省按 all 处理）。
```
</details>


<a id="fn-6"></a>
### `load_flow`

- **定义**：`def load_flow(pkg_dir) -> Flow`
- **定义位置**：`platform/runner/flow.py:197`（[查看源码](../../../../../platform/runner/flow.py#L197)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Flow`；静态推断 `Flow()`
- **作用**：读一个工作流包，返回 Flow。
- **主要调用**：`abspath`、`fspath`、`validate`、`PlatformError`、`sorted`、`str`、`load_json`、`join`、`isinstance`、`get`、`items`、`tuple`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
读一个工作流包，返回 Flow。

先跑 flowpkg 的十项校验；不通过抛 PlatformError（PRECONDITION_FAILED），
details 里带每条校验结论。
```
</details>


<a id="fn-7"></a>
### `unsupported_nodes`

- **定义**：`def unsupported_nodes(flow) -> tuple`
- **定义位置**：`platform/runner/flow.py:277`（[查看源码](../../../../../platform/runner/flow.py#L277)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：工头明确拒绝的节点（discussion_pool、human 等）。
- **主要调用**：`tuple`

<details><summary>docstring / 说明原文</summary>

```text
工头明确拒绝的节点（discussion_pool、human 等）。

agent_stage 由 harness 执行；json_validator 是确定性节点；note 是被动注入/展示
节点，不单独占一个 stage。其余类型必须明确拒绝，不静默跳过。
```
</details>
