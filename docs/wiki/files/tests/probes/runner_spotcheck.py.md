# `tests/probes/runner_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/runner_spotcheck.py) · 行数 330 · 类 0 · 函数/方法 4

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/runner_spotcheck.py`
- **语言/类型**：python
- **行数**：330
- **模块用途**：M3-T4 独立抽查：工头接线、阶段规格、提示词渲染、体检拦截与降级。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M3-T4 独立抽查：工头接线、阶段规格、提示词渲染、体检拦截与降级。

不采信子代理自己的自验；每一条都对着 M3 契约第 9 节自己验。
不发起真实会话（不消耗额度）：只跑不需要 harness 的路径。
运行：python3 tests/probes/runner_spotcheck.py
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sys`、`tempfile`、`flowpkg`、`runner.flow`、`runner.runner`、`core.errors`、`host.dialects.kimi`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 17 |
| `PKG` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-then-review')` | 28 |
| `BINDING` | — | `os.path.join(ROOT, 'examples', 'platform.toml')` | 29 |
| `PROFILES` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 30 |
| `problems` | — | `[]` | 32 |
| `count` | — | `0` | 33 |
| `findings` | — | `flowpkg.validate(PKG)` | 63 |
| `errors` | — | `[str(f) for f in findings if f.level == 'ERROR']` | 64 |
| `flow` | — | `load_flow(PKG)` | 66 |
| `ids` | — | `[n.id for n in flow.nodes]` | 67 |
| `n_plan` | — | `flow.nodes[0]` | 74 |
| `n_review` | — | `flow.nodes[1]` | 75 |
| `spec` | — | `build_stage_spec(n_plan)` | 88 |
| `tool` | — | `spec['tools'][0]` | 89 |
| `spec2` | — | `build_stage_spec(n_review)` | 106 |
| `bad` | — | `flow_mod._node({'id': 'x', 'type': 'agent_stage', 'role': 'writer', 'prompt': {'template'…` | 111 |
| `bad2` | — | `flow_mod._node({'id': 'x', 'type': 'agent_stage', 'role': 'writer', 'prompt': {'template'…` | 115 |
| `r` | — | `render_prompt(n_plan, flow, {'brief': '需求原文'}, {}, PKG)` | 124 |
| `produced` | — | `{('n_plan', 'plan'): {'text': '上游方案正文', 'artifact': None}}` | 134 |
| `r2` | — | `render_prompt(n_review, flow, {}, produced, PKG)` | 135 |
| `weird` | — | `flow_mod._node({'id': 'w', 'type': 'agent_stage', 'role': 'writer', 'prompt': {'template'…` | 138 |
| `policy` | — | `runner_mod._permission_policy(KimiDialect())` | 148 |
| `allow_opts` | — | `[{'optionId': 'allow', 'name': 'Allow', 'kind': 'allow_once'}, {'optionId': 'reject', 'na…` | 149 |
| `ok` | — | `policy({'toolCall': {'title': 'mcp__cafe-submit__submit_artifact'}, 'options': allow_opts…` | 151 |
| `tmp` | — | `tempfile.mkdtemp(prefix='cafe-t4-spot-')` | 165 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/runner_spotcheck.py:36`（[查看源码](../../../../../tests/probes/runner_spotcheck.py#L36)）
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
- **定义位置**：`tests/probes/runner_spotcheck.py:46`（[查看源码](../../../../../tests/probes/runner_spotcheck.py#L46)）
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
### `fresh`

- **定义**：`def fresh(tag)`
- **定义位置**：`tests/probes/runner_spotcheck.py:167`（[查看源码](../../../../../tests/probes/runner_spotcheck.py#L167)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tag` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 fresh（主要调用 `join`、`makedirs`；返回 tuple）
- **主要调用**：`join`、`makedirs`


<a id="fn-3"></a>
### `events_of`

- **定义**：`def events_of(data, run_id = None)`
- **定义位置**：`tests/probes/runner_spotcheck.py:173`（[查看源码](../../../../../tests/probes/runner_spotcheck.py#L173)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：函数 events of（主要调用 `join`、`isdir`、`sorted`、`listdir`；返回 变量 out）
- **主要调用**：`join`、`isdir`、`sorted`、`listdir`、`isfile`、`open`、`strip`、`append`、`loads`
