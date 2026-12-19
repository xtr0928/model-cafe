# `platform/providers/switch.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/providers/switch.py) · 行数 382 · 类 0 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/providers/switch.py`
- **语言/类型**：python
- **行数**：382
- **模块用途**：provider 切换的提议与留痕（M7 T3，契约第 5 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
provider 切换的提议与留痕（M7 T3，契约第 5 节）。

两件事，只做这两件：

1. `plan_switch`：读当前绑定，算出"把某个角色的 provider 换成另一个"之后的
   **新绑定全文**与 unified diff。**一个字节都不写盘**（契约第 5 节第 4 条：
   M7 不自己写 platform.toml）。切换要落盘时走 M5 的
   `binding.propose_update`（L1）＋ `binding.apply_update`（L2，人类批准）。

2. `record_switch`：落一条 `provider.switched` 事件，写明原 provider、新
   provider、原因、是否人工确认、对已产出产物的影响（契约第 5 节第 3 条）。

口径：

- 只有"显式的真值"才算人工确认：`confirmed` 字段是布尔，只有真值才算
  （硬约束 31）。
- 未过闸就是不可用：目标 provider 的四道闸只要缺一项，`plan_switch` 就
  `blocked=True` 并列出缺哪几项（硬约束 30）。
- 密钥纪律：档案与事件里只可能出现环境变量**名**，不许出现密钥值
  （硬约束 28）。本模块不打印任何密钥值。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`difflib`、`hashlib`、`re`、`tomllib`、`pathlib`、`core.errors`、`providers.profiles`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['M7_EVENT_TYPES', 'SWITCH_EVENT_TYPE', 'UNKNOWN', 'plan_switch', 'record_switch']` | 45 |
| `M7_EVENT_TYPES` | — | `('provider.gate.checked', 'provider.exhausted', 'provider.switched')` | 54 |
| `SWITCH_EVENT_TYPE` | — | `'provider.switched'` | 61 |
| `UNKNOWN` | — | `'unknown'` | 64 |
| `_SECRET_VALUE_RE` | — | `re.compile('^sk-[A-Za-z0-9_\\\\-]{8,}')` | 67 |
| `_HEADER_RE` | — | `re.compile('^\\\\s*\\\\[([^\\\\[\\\\]]+)\\\\]\\\\s*$')` | 70 |
| `_PROVIDER_LINE_RE` | — | `re.compile('^(?P<prefix>\\\\s*provider\\\\s*=\\\\s*)(?P<quote>["\\'])(?P<value>[^"\\']*)(?P=quote…` | 73 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/providers/switch.py:78`（[查看源码](../../../../../platform/providers/switch.py#L78)）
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
### `_identity`

- **定义**：`def _identity(value) -> dict`
- **定义位置**：`platform/providers/switch.py:83`（[查看源码](../../../../../platform/providers/switch.py#L83)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 out`
- **作用**：把身份规整成 {"harness", "provider", "model"}，缺的写 "unknown"。
- **主要调用**：`isinstance`、`get`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
把身份规整成 {"harness", "provider", "model"}，缺的写 "unknown"。
```
</details>


<a id="fn-2"></a>
### `_split_key_path`

- **定义**：`def _split_key_path(text) -> list`
- **定义位置**：`platform/providers/switch.py:93`（[查看源码](../../../../../platform/providers/switch.py#L93)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：把 TOML 表头里的点号路径拆开（引号里的点不算分隔符）。
- **主要调用**：`str`、`append`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
把 TOML 表头里的点号路径拆开（引号里的点不算分隔符）。
```
</details>


<a id="fn-3"></a>
### `_quote_value`

- **定义**：`def _quote_value(value: str, quote: str) -> str`
- **定义位置**：`platform/providers/switch.py:117`（[查看源码](../../../../../platform/providers/switch.py#L117)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `str` | — | 位置参数 | 是 | — |
  | `quote` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：按原来的引号风格写回一个字符串值。
- **主要调用**：`str`、`_fail`、`replace`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
按原来的引号风格写回一个字符串值。
```
</details>


<a id="fn-4"></a>
### `_rewrite_provider`

- **定义**：`def _rewrite_provider(text: str, role: str, to_provider: str) -> str`
- **定义位置**：`platform/providers/switch.py:129`（[查看源码](../../../../../platform/providers/switch.py#L129)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `str` | — | 位置参数 | 是 | — |
  | `role` | `str` | — | 位置参数 | 是 | — |
  | `to_provider` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：把 [bind.<role>] 段里的 provider 字段改成 to_provider，其余逐字节保持。
- **主要调用**：`splitlines`、`len`、`enumerate`、`match`、`_split_key_path`、`group`、`_fail`、`range`、`rstrip`、`_quote_value`、`join`、`endswith`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
把 [bind.<role>] 段里的 provider 字段改成 to_provider，其余逐字节保持。

- 段里的 provider 行存在：只改那一行的值，引号风格与行尾注释都保留。
- 段里没有 provider 行：在段头下面补一行 provider = "..."。
- 找不到 [bind.<role>] 段：抛 PRECONDITION_FAILED。

不动别的角色的任何字节。
```
</details>


<a id="fn-5"></a>
### `_validate_binding_text`

- **定义**：`def _validate_binding_text(text: str, path) -> None`
- **定义位置**：`platform/providers/switch.py:180`（[查看源码](../../../../../platform/providers/switch.py#L180)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `str` | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：按 runner.binding.load_binding 的口径在**内存里**校验新绑定全文。
- **主要调用**：`loads`、`_fail`、`str`、`get`、`isinstance`、`items`、`match`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
按 runner.binding.load_binding 的口径在**内存里**校验新绑定全文。

load_binding 只接受路径，而 plan_switch 一个字节都不许写盘，所以这里
照它的口径做同样的检查（schema、bind/env 表形状、角色必须有 harness、
env 的值不许像密钥值）。校验不过抛 PRECONDITION_FAILED。
```
</details>


<a id="fn-6"></a>
### `plan_switch`

- **定义**：`def plan_switch(binding_path, *, role, to_provider, profiles_dir, reason) -> dict`
- **定义位置**：`platform/providers/switch.py:231`（[查看源码](../../../../../platform/providers/switch.py#L231)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `binding_path` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `role` | — | — | 仅关键字参数 | 是 | — |
  | `to_provider` | — | — | 仅关键字参数 | 是 | — |
  | `profiles_dir` | — | — | 仅关键字参数 | 是 | — |
  | `reason` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`；docstring 说明：{"role", "from", "to", "diff", "new_text", "current_sha256", "gate_missing", "blocked", "reason"} - from/to 是 {"harness", "provider", "model"} 三元组。 - from 取自当前绑定里该角色的绑定；to 取自目标 provider 的档案。 - gate_mi
- **作用**：算一次 provider 切换的提议。**不写盘**。
- **主要调用**：`Path`、`is_file`、`_fail`、`str`、`read_bytes`、`decode`、`load_binding`、`sorted`、`load_provider_profile`、`provider_profile_path`、`_identity`、`provider_identity`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
算一次 provider 切换的提议。**不写盘**。

参数：
    binding_path  本机绑定文件（platform.toml）的路径。
    role          要换 provider 的角色名。
    to_provider   要换成的 provider id。
    profiles_dir  能力档案目录；目标 provider 的档案在
                  <profiles_dir>/providers/<harness>/<to_provider>.json。
    reason        切换原因（写进返回值，人工确认与留痕时用）。

返回：
    {"role", "from", "to", "diff", "new_text", "current_sha256",
     "gate_missing", "blocked", "reason"}

    - from/to 是 {"harness", "provider", "model"} 三元组。
    - from 取自当前绑定里该角色的绑定；to 取自目标 provider 的档案。
    - gate_missing 是目标 provider 缺的四道闸（用 T1 的 missing_gates）。
      非空即 blocked=True（未过闸就是不可用）。
    - diff 是当前绑定与新绑定全文之间的 unified diff。
    - current_sha256 是当前绑定文件的 sha256（"sha256:"+十六进制），
      与控制面算的 binding revision 同一口径。

档案不存在抛 PlatformError（PRECONDITION_FAILED）。
```
</details>


<a id="fn-7"></a>
### `record_switch`

- **定义**：`def record_switch(events, *, run_id, role, from_identity, to_identity, reason, confirmed, impact) -> dict`
- **定义位置**：`platform/providers/switch.py:342`（[查看源码](../../../../../platform/providers/switch.py#L342)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `events` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `run_id` | — | — | 仅关键字参数 | 是 | — |
  | `role` | — | — | 仅关键字参数 | 是 | — |
  | `from_identity` | — | — | 仅关键字参数 | 是 | — |
  | `to_identity` | — | — | 仅关键字参数 | 是 | — |
  | `reason` | — | — | 仅关键字参数 | 是 | — |
  | `confirmed` | — | — | 仅关键字参数 | 是 | — |
  | `impact` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 payload`
- **作用**：落一条 provider.switched 事件（契约第 5 节第 3 条）。
- **主要调用**：`hasattr`、`_fail`、`str`、`_identity`、`bool`、`isinstance`、`strip`、`append`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
落一条 provider.switched 事件（契约第 5 节第 3 条）。

参数：
    events     事件中心（core.events.EventStore 一类，有 append 方法）。
    run_id     这条切换属于哪次运行（可为 None）。
    role       被换 provider 的角色名。
    from_identity / to_identity  {"harness", "provider", "model"} 三元组。
    reason     切换原因。
    confirmed  是否人工确认；只有真值才算人工确认（硬约束 31）。
    impact     对已产出产物的影响说明；没有就写 "none"。

返回落盘用的 payload（六个字段齐全）。
```
</details>
