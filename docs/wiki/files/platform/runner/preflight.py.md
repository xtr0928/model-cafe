# `platform/runner/preflight.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/preflight.py) · 行数 703 · 类 2 · 函数/方法 18

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/preflight.py`
- **语言/类型**：python
- **行数**：703
- **模块用途**：体检（契约第 7 节）：把工作流的能力要求与本机能力档案逐条比对。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
体检（契约第 7 节）：把工作流的能力要求与本机能力档案逐条比对。

判定规则（契约第 7 节第 3 条）：

- prompt：headless 不是 none，且 capability_status.prompt 是 contract_tested。
- forms：question_channel 是 acp_form 或 acp_toolcall，或 mcp 为真，
  且 capability_status.forms 是 contract_tested。
- readonly：分两档（契约第 3 节第 17 条）。
  原生档：native_readonly 为真且 capability_status.readonly 是 contract_tested。
  补偿档：档案里 readonly_compensation 为真（模式锁锁不上，靠权限拒写加快照比对）；
  补偿档记 warning 级降级并落 preflight.downgraded。
  两档都达不到才 blocked。
- edit：capability_status.edit 是 contract_tested，否则 blocked。
- plan：plan_review 为真且 capability_status.plan 是 contract_tested，否则 blocked。
- requires.resume：resume 为真且 capability_status.resume 是 contract_tested。

只有 capability_status 为 contract_tested 才算支持。不满足默认 blocked（抛
PlatformError，PRECONDITION_FAILED）；显式 allow_unverified 才降级放行，
降级项记进 downgrades 并留痕（不静默）。

事件：契约要求落 preflight.completed / preflight.blocked / preflight.downgraded。
本模块的契约签名里没有事件中心，所以由调用方（工头）落事件；传 events 进来时
本模块自己落。载荷用 report_payload() 拼。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`json`、`re`、`shutil`、`subprocess`、`dataclasses`、`pathlib`、`core.errors`、`runner.binding`、`providers.profiles`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `CONTRACT_TESTED` | — | `'contract_tested'` | 48 |
| `READONLY_TIER_NATIVE` | — | `'native'` | 53 |
| `READONLY_TIER_COMPENSATION` | — | `'compensation'` | 54 |
| `LEVEL_ERROR` | — | `'error'` | 56 |
| `LEVEL_WARNING` | — | `'warning'` | 57 |
| `LEVEL_INFO` | — | `'info'` | 58 |
| `NEED_CAPABILITY` | — | `{'prompt': 'prompt', 'forms': 'forms', 'readonly': 'readonly', 'edit': 'edit', 'plan': 'p…` | 62 |
| `_VERSION_RE` | — | `re.compile('(\\\\d+(?:\\\\.\\\\d+)*)')` | 72 |

## 类与继承

<a id="cls-0"></a>
### `Check`

- **定义位置**：`platform/runner/preflight.py:76`（[查看源码](../../../../../platform/runner/preflight.py#L76)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/runner/preflight.py`](preflight.py.md)
- **作用**：一条体检结论。level 取 error / warning / info；error 且 ok 为假即拦住。
- **类属性/常量**：`name` = `str`、`ok` = `bool`、`level` = `str`、`detail` = `str`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
一条体检结论。level 取 error / warning / info；error 且 ok 为假即拦住。
```
</details>


<a id="cls-1"></a>
### `PreflightReport`

- **定义位置**：`platform/runner/preflight.py:86`（[查看源码](../../../../../platform/runner/preflight.py#L86)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/runner/preflight.py`](preflight.py.md)
- **作用**：体检报告。
- **类属性/常量**：`ok` = `bool`、`checks` = `tuple`、`blocked` = `tuple`、`downgrades` = `tuple`、`readonly_tiers` = `tuple`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
体检报告。

ok：没有拦住项时为真。
checks：逐条结论，每条都有 name、ok、level、detail。
blocked：拦住项标识（needs 项名，或 role:角色 / profile:harness / version:harness）。
downgrades：显式放行的降级项标识（needs 项名）。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `load_profile`

- **定义**：`def load_profile(harness, profiles_dir, provider = None) -> dict`
- **定义位置**：`platform/runner/preflight.py:107`（[查看源码](../../../../../platform/runner/preflight.py#L107)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | — | 位置参数 | 是 | — |
  | `provider` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 provider_profile | 变量 data`
- **作用**：读能力档案。
- **主要调用**：`has_provider_profile`、`load_provider_profile`、`Path`、`is_file`、`PlatformError`、`str`、`open`、`load`、`isinstance`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
读能力档案。

给了 provider 且 <profiles_dir>/providers/<harness>/<provider>.json 存在时读它；
否则完全走原来的逻辑，读 profiles_dir/<harness>.json。

文件不存在或解析失败抛 PlatformError（PRECONDITION_FAILED）。
```
</details>


<a id="fn-1"></a>
### `_parse_version`

- **定义**：`def _parse_version(text)`
- **定义位置**：`platform/runner/preflight.py:147`（[查看源码](../../../../../platform/runner/preflight.py#L147)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | tuple`
- **作用**：从一段文本里抠出版本号，返回整数元组；抠不出返回 None。
- **主要调用**：`search`、`tuple`、`int`、`group`

<details><summary>docstring / 说明原文</summary>

```text
从一段文本里抠出版本号，返回整数元组；抠不出返回 None。
```
</details>


<a id="fn-2"></a>
### `_version_tuple`

- **定义**：`def _version_tuple(value)`
- **定义位置**：`platform/runner/preflight.py:155`（[查看源码](../../../../../platform/runner/preflight.py#L155)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | tuple | _parse_version()`
- **作用**：把档案里的版本字段变成整数元组；认不出来返回 None。
- **主要调用**：`isinstance`、`append`、`int`、`tuple`、`_parse_version`、`str`

<details><summary>docstring / 说明原文</summary>

```text
把档案里的版本字段变成整数元组；认不出来返回 None。
```
</details>


<a id="fn-3"></a>
### `_version_lt`

- **定义**：`def _version_lt(left, right)`
- **定义位置**：`platform/runner/preflight.py:170`（[查看源码](../../../../../platform/runner/preflight.py#L170)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `left` | — | — | 位置参数 | 是 | — |
  | `right` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：left < right（短的一边补 0）。
- **主要调用**：`max`、`len`

<details><summary>docstring / 说明原文</summary>

```text
left < right（短的一边补 0）。
```
</details>


<a id="fn-4"></a>
### `_cli_version`

- **定义**：`def _cli_version(executable)`
- **定义位置**：`platform/runner/preflight.py:178`（[查看源码](../../../../../platform/runner/preflight.py#L178)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `executable` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：跑一次 <exe> --version。返回 (版本元组或 None, 出错说明或 None)。
- **主要调用**：`run`、`_parse_version`

<details><summary>docstring / 说明原文</summary>

```text
跑一次 <exe> --version。返回 (版本元组或 None, 出错说明或 None)。
```
</details>


<a id="fn-5"></a>
### `_capability_result`

- **定义**：`def _capability_result(profile, capability)`
- **定义位置**：`platform/runner/preflight.py:201`（[查看源码](../../../../../platform/runner/preflight.py#L201)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |
  | `capability` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：能力是否满足。返回 (满足与否, 失败原因列表)。
- **主要调用**：`get`、`isinstance`、`append`、`_readonly_tier`、`extend`

<details><summary>docstring / 说明原文</summary>

```text
能力是否满足。返回 (满足与否, 失败原因列表)。

只有 capability_status 为 contract_tested 才算支持。
```
</details>


<a id="fn-6"></a>
### `_readonly_compensation`

- **定义**：`def _readonly_compensation(profile)`
- **定义位置**：`platform/runner/preflight.py:240`（[查看源码](../../../../../platform/runner/preflight.py#L240)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：能力档案里"只读补偿档"的结论。
- **主要调用**：`get`、`isinstance`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
能力档案里"只读补偿档"的结论。

返回 (是否支持, 说明)。档案里 readonly_compensation 可以写成：

- 布尔值：True 表示补偿档可用；
- 字符串：只有 contract_tested 算支持（其余按不支持）；
- 对象：{"supported": bool, "status": ..., "note": ...}，
  supported 为布尔值时按它算，否则按 status 是否为 contract_tested 算。

没写这个条目一律按不支持（契约第 3 节第 18 条：没有证据就写 unverified）。
```
</details>


<a id="fn-7"></a>
### `_readonly_tier`

- **定义**：`def _readonly_tier(profile)`
- **定义位置**：`platform/runner/preflight.py:271`（[查看源码](../../../../../platform/runner/preflight.py#L271)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：只读能力分两档判定（契约第 3 节第 17 条）。
- **主要调用**：`get`、`isinstance`、`append`、`_readonly_compensation`

<details><summary>docstring / 说明原文</summary>

```text
只读能力分两档判定（契约第 3 节第 17 条）。

返回 (档位, 原因列表)：
- READONLY_TIER_NATIVE：原生档（模式锁生效）；
- READONLY_TIER_COMPENSATION：补偿档（模式锁锁不上，靠权限拒写 + 快照比对）；
- None：两档都达不到。

补偿档必须记 warning 级降级并落 preflight.downgraded，不许静默放行。
```
</details>


<a id="fn-8"></a>
### `_role_needs`

- **定义**：`def _role_needs(value)`
- **定义位置**：`platform/runner/preflight.py:302`（[查看源码](../../../../../platform/runner/preflight.py#L302)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：角色的 needs 统一成字符串元组。
- **主要调用**：`isinstance`、`get`、`tuple`

<details><summary>docstring / 说明原文</summary>

```text
角色的 needs 统一成字符串元组。

兼容两种形状：直接给 needs 元组，或给 {"needs": [...]}。
```
</details>


<a id="fn-9"></a>
### `_flow_requires_resume`

- **定义**：`def _flow_requires_resume(flow) -> bool`
- **定义位置**：`platform/runner/preflight.py:320`（[查看源码](../../../../../platform/runner/preflight.py#L320)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：工作流级 requires.resume。
- **主要调用**：`getattr`、`isinstance`、`bool`、`get`

<details><summary>docstring / 说明原文</summary>

```text
工作流级 requires.resume。

TODO: 契约第 4 节的 Flow 定义里没有 requires 字段，这里做防御性读取，
等主会话确认字段位置后收紧。
```
</details>


<a id="fn-10"></a>
### `_unique`

- **定义**：`def _unique(items)`
- **定义位置**：`platform/runner/preflight.py:332`（[查看源码](../../../../../platform/runner/preflight.py#L332)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `items` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：内部辅助 unique（主要调用 `append`；返回 变量 out）
- **主要调用**：`append`


<a id="fn-11"></a>
### `_check_profile`

- **定义**：`def _check_profile(add, blocked, rb, profile)`
- **定义位置**：`platform/runner/preflight.py:340`（[查看源码](../../../../../platform/runner/preflight.py#L340)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `add` | — | — | 位置参数 | 是 | — |
  | `blocked` | — | — | 位置参数 | 是 | — |
  | `rb` | — | — | 位置参数 | 是 | — |
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：命令行与版本两项检查。
- **主要调用**：`get`、`isinstance`、`all`、`add`、`which`、`_version_tuple`、`_cli_version`、`join`、`str`、`_version_lt`、`append`

<details><summary>docstring / 说明原文</summary>

```text
命令行与版本两项检查。
```
</details>


<a id="fn-12"></a>
### `_check_readonly_need`

- **定义**：`def _check_readonly_need(add, blocked, downgrades, role, need, profile, allow_unverified)`
- **定义位置**：`platform/runner/preflight.py:430`（[查看源码](../../../../../platform/runner/preflight.py#L430)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `add` | — | — | 位置参数 | 是 | — |
  | `blocked` | — | — | 位置参数 | 是 | — |
  | `downgrades` | — | — | 位置参数 | 是 | — |
  | `role` | — | — | 位置参数 | 是 | — |
  | `need` | — | — | 位置参数 | 是 | — |
  | `profile` | — | — | 位置参数 | 是 | — |
  | `allow_unverified` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：readonly 这一条 need 的判定：分原生档与补偿档（契约第 3 节第 17 条）。
- **主要调用**：`_readonly_tier`、`add`、`join`、`append`

<details><summary>docstring / 说明原文</summary>

```text
readonly 这一条 need 的判定：分原生档与补偿档（契约第 3 节第 17 条）。

- 原生档：模式锁生效（native_readonly 且 capability_status.readonly 是 contract_tested），
  按 info 放行，不记降级；
- 补偿档：档案里 readonly_compensation 为真（模式锁锁不上，靠权限拒写 + 快照比对），
  按 warning 放行，记进 downgrades，事件落 preflight.downgraded，
  载荷写明「只读靠补偿手段，模式锁缺失」；
- 两档都达不到：默认 blocked；显式 allow_unverified 才降级放行。
```
</details>


<a id="fn-13"></a>
### `_check_need`

- **定义**：`def _check_need(add, blocked, downgrades, role, need, profile, allow_unverified)`
- **定义位置**：`platform/runner/preflight.py:476`（[查看源码](../../../../../platform/runner/preflight.py#L476)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `add` | — | — | 位置参数 | 是 | — |
  | `blocked` | — | — | 位置参数 | 是 | — |
  | `downgrades` | — | — | 位置参数 | 是 | — |
  | `role` | — | — | 位置参数 | 是 | — |
  | `need` | — | — | 位置参数 | 是 | — |
  | `profile` | — | — | 位置参数 | 是 | — |
  | `allow_unverified` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：一条 need 的判定。
- **主要调用**：`get`、`_check_readonly_need`、`_capability_result`、`add`、`join`、`append`

<details><summary>docstring / 说明原文</summary>

```text
一条 need 的判定。
```
</details>


<a id="fn-14"></a>
### `evaluate`

- **定义**：`def evaluate(flow, binding: Binding, *, profiles_dir, allow_unverified = False) -> PreflightReport`
- **定义位置**：`platform/runner/preflight.py:517`（[查看源码](../../../../../platform/runner/preflight.py#L517)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | — | — | 位置参数 | 是 | — |
  | `binding` | `Binding` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `profiles_dir` | — | — | 仅关键字参数 | 是 | — |
  | `allow_unverified` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `PreflightReport`；静态推断 `PreflightReport()`
- **作用**：体检的判断部分，不抛异常。
- **主要调用**：`getattr`、`isinstance`、`add`、`append`、`len`、`join`、`sorted`、`str`、`setdefault`、`set`、`_flow_requires_resume`、`list`

<details><summary>docstring / 说明原文</summary>

```text
体检的判断部分，不抛异常。

返回 PreflightReport：ok 为假表示有拦住项。
```
</details>


<a id="fn-15"></a>
### `evaluate.<locals>.add`

- **定义**：`def add(name, ok, level, detail)`
- **定义位置**：`platform/runner/preflight.py:527`（[查看源码](../../../../../platform/runner/preflight.py#L527)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `ok` | — | — | 位置参数 | 是 | — |
  | `level` | — | — | 位置参数 | 是 | — |
  | `detail` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 add（主要调用 `append`、`Check`、`bool`）
- **主要调用**：`append`、`Check`、`bool`


<a id="fn-16"></a>
### `report_payload`

- **定义**：`def report_payload(report) -> dict`
- **定义位置**：`platform/runner/preflight.py:641`（[查看源码](../../../../../platform/runner/preflight.py#L641)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `report` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：体检结果的载荷，给事件用。
- **主要调用**：`bool`、`list`、`dict`、`getattr`

<details><summary>docstring / 说明原文</summary>

```text
体检结果的载荷，给事件用。
```
</details>


<a id="fn-17"></a>
### `preflight`

- **定义**：`def preflight(flow, binding: Binding, *, profiles_dir, allow_unverified = False, events = None, run_id = None) -> PreflightReport`
- **定义位置**：`platform/runner/preflight.py:660`（[查看源码](../../../../../platform/runner/preflight.py#L660)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | — | — | 位置参数 | 是 | — |
  | `binding` | `Binding` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `profiles_dir` | — | — | 仅关键字参数 | 是 | — |
  | `allow_unverified` | — | `False` | 仅关键字参数 | 否 | — |
  | `events` | — | `None` | 仅关键字参数 | 否 | — |
  | `run_id` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `PreflightReport`；静态推断 `变量 report`
- **作用**：体检。
- **主要调用**：`evaluate`、`report_payload`、`append`、`PlatformError`、`join`、`list`、`bool`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
体检。

有拦住项就抛 PlatformError（PRECONDITION_FAILED），拦住原因放进 details。
显式 allow_unverified 时未实测的能力降级放行，降级项记进 downgrades（留痕）。

events 给了事件中心就落 preflight.completed / preflight.blocked /
preflight.downgraded；不传就由调用方落。
```
</details>
