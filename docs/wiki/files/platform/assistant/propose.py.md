# `platform/assistant/propose.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/assistant/propose.py) · 行数 268 · 类 0 · 函数/方法 5

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/assistant/propose.py`
- **语言/类型**：python
- **行数**：268
- **模块用途**：助手的提议通道（M6 契约第 4 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
助手的提议通道（M6 契约第 4 节）。

规矩：

- **只提议，不批准**：助手在这条路径上永远不批准任何命令，也不执行 L2 命令。
  L1 命令由控制面按平台策略自动放行（next_step=auto_executed），
  L2 命令停在 proposed，等人类在独立会话里批准（next_step=awaiting_human_approval）。
- **白名单**：命令类型必须在 platform.toml 的 [assistant].allow_commands 里。
  白名单外的命令**也要建一条 rejected 的命令记录**（审计要求留痕），
  并落 command.proposed 与 command.denied（reason=assistant_not_allowed）。
- **助手不可用**：[assistant] 段缺失或 enabled=false 时**不建命令**，
  直接返回 {"ok": False, "code": "assistant_disabled", "next_step": "refused"}。
- **expected_revision 由调用方给**：助手路径不许自己算 revision 冒充。
- 返回给助手的 next_step 是**封闭清单**：
  auto_executed（L1，已执行）／awaiting_human_approval（L2，停在 proposed）／
  refused（被拒，附 reason 与 explanation）。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`sys`、`tomllib`、`pathlib`、`control.service`、`core.errors`、`core.ids`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 30 |
| `__all__` | — | `['DEFAULT_ASSISTANT_NAME', 'load_assistant_config', 'propose_platform_command']` | 38 |
| `DEFAULT_ASSISTANT_NAME` | — | `'platform-helper'` | 45 |
| `NEXT_AUTO_EXECUTED` | — | `'auto_executed'` | 48 |
| `NEXT_AWAITING_APPROVAL` | — | `'awaiting_human_approval'` | 49 |
| `NEXT_REFUSED` | — | `'refused'` | 50 |
| `_EXPLANATIONS` | — | `{'assistant_not_allowed': '命令类型不在助手的可提议白名单（[assistant].allow_commands）里，助手不能提议它；需要这条命令时请让…` | 53 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/assistant/propose.py:73`（[查看源码](../../../../../platform/assistant/propose.py#L73)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | — | — | 位置参数 | 是 | — |
  | `**details` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `PlatformError()`
- **作用**：统一抛 PlatformError（PRECONDITION_FAILED）。
- **主要调用**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
统一抛 PlatformError（PRECONDITION_FAILED）。
```
</details>


<a id="fn-1"></a>
### `load_assistant_config`

- **定义**：`def load_assistant_config(path)`
- **定义位置**：`platform/assistant/propose.py:80`（[查看源码](../../../../../platform/assistant/propose.py#L80)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | dict`
- **作用**：读 platform.toml 的 [assistant] 段。
- **主要调用**：`Path`、`is_file`、`open`、`load`、`_fail`、`str`、`get`、`isinstance`、`list`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
读 platform.toml 的 [assistant] 段。

返回 {"enabled": bool, "name": str, "allow_commands": [str], "source": str}；
文件不存在或没有 [assistant] 段 → 返回 None（助手不可用）。

解析失败（文件坏了、字段类型不对）抛 PlatformError（PRECONDITION_FAILED）：
配置写错要让人看见，不许悄悄当成"助手没启用"。
```
</details>


<a id="fn-2"></a>
### `_explanation`

- **定义**：`def _explanation(next_step, reason, detail)`
- **定义位置**：`platform/assistant/propose.py:151`（[查看源码](../../../../../platform/assistant/propose.py#L151)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `next_step` | — | — | 位置参数 | 是 | — |
  | `reason` | — | — | 位置参数 | 是 | — |
  | `detail` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 detail | 表达式 | str`
- **作用**：给助手看的一句话说明（永远不是空串）。

<details><summary>docstring / 说明原文</summary>

```text
给助手看的一句话说明（永远不是空串）。
```
</details>


<a id="fn-3"></a>
### `_assistant_view`

- **定义**：`def _assistant_view(outcome)`
- **定义位置**：`platform/assistant/propose.py:167`（[查看源码](../../../../../platform/assistant/propose.py#L167)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `outcome` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：把控制面的结果翻成给助手看的结构（照 M6 契约第 4 节）。
- **主要调用**：`get`、`isinstance`、`_explanation`

<details><summary>docstring / 说明原文</summary>

```text
把控制面的结果翻成给助手看的结构（照 M6 契约第 4 节）。

{"command_id", "action_hash", "risk", "state", "next_step",
 "reason", "explanation", "trust"}
```
</details>


<a id="fn-4"></a>
### `propose_platform_command`

- **定义**：`def propose_platform_command(control_plane, *, type, target, parameters, expected_revision, reason, assistant_name = None)`
- **定义位置**：`platform/assistant/propose.py:216`（[查看源码](../../../../../platform/assistant/propose.py#L216)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `control_plane` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `type` | — | — | 仅关键字参数 | 是 | — |
  | `target` | — | — | 仅关键字参数 | 是 | — |
  | `parameters` | — | — | 仅关键字参数 | 是 | — |
  | `expected_revision` | — | — | 仅关键字参数 | 是 | — |
  | `reason` | — | — | 仅关键字参数 | 是 | — |
  | `assistant_name` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict | _assistant_view()`
- **作用**：助手唯一的写入口：向控制面提议一条命令。
- **主要调用**：`getattr`、`isinstance`、`get`、`new_id`、`propose`、`_assistant_view`

<details><summary>docstring / 说明原文</summary>

```text
助手唯一的写入口：向控制面提议一条命令。

- requester 固定是 {"type": "assistant", "id": "assistant:" + assistant_name}。
- 助手不可用（[assistant] 段缺失或 enabled=false）→ 不建命令，
  返回 {"ok": False, "code": "assistant_disabled", "next_step": "refused"}。
- 白名单外的命令类型 → 仍然建一条 rejected 的命令记录（审计留痕），
  并落 command.proposed 与 command.denied（reason=assistant_not_allowed）。
- L2 命令停在 proposed：助手路径不批准、不执行。
- expected_revision 由调用方给：助手路径不许自己算 revision 冒充。
- assistant_name 缺省取 platform.toml 的 [assistant].name，再缺省 platform-helper。
```
</details>
