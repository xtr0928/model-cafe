# `platform/providers/profiles.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/providers/profiles.py) · 行数 242 · 类 0 · 函数/方法 12

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/providers/profiles.py`
- **语言/类型**：python
- **行数**：242
- **模块用途**：provider 档案的读取与四道闸判定（M7 T1）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
provider 档案的读取与四道闸判定（M7 T1）。

档案布局：
    <profiles_dir>/providers/<harness>/<provider>.json

字段（相对现有 platform/profiles/<harness>.json 补的）：
    provider：id / label / channel / base_url / api_key_env（只写环境变量名，不写密钥值）
    model：模型身份
    verified：四道闸 tool_calls / streaming / context_params / min_e2e
    verified_at、verified_by、notes

判定口径（契约第 4 节，判定必须保守）：
    - 只有显式的布尔真值（is True）算过闸；缺失、None、字符串 "true"、数字 1 一律算没过。
    - 旧档案的 verified 键名（tool_call / stream / context / e2e）按映射表认。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`json`、`pathlib`、`core.errors`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `PROVIDER_DIR_NAME` | — | `'providers'` | 29 |
| `GATES` | — | `('tool_calls', 'streaming', 'context_params', 'min_e2e')` | 32 |
| `LEGACY_VERIFIED_KEYS` | — | `{'tool_call': 'tool_calls', 'stream': 'streaming', 'context': 'context_params', 'e2e': 'm…` | 35 |
| `_LEGACY_BY_GATE` | — | `{new: old for old, new in LEGACY_VERIFIED_KEYS.items()}` | 43 |
| `UNKNOWN` | — | `'unknown'` | 45 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/providers/profiles.py:48`（[查看源码](../../../../../platform/providers/profiles.py#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | — | — | 位置参数 | 是 | — |
  | `**details` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `PlatformError()`
- **作用**：内部辅助 fail（主要调用 `PlatformError`；返回 PlatformError()）
- **主要调用**：`PlatformError`


<a id="fn-1"></a>
### `provider_profile_path`

- **定义**：`def provider_profile_path(harness, provider, profiles_dir) -> Path`
- **定义位置**：`platform/providers/profiles.py:52`（[查看源码](../../../../../platform/providers/profiles.py#L52)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `表达式`
- **作用**：provider 档案的路径：<profiles_dir>/providers/<harness>/<provider>.json。
- **主要调用**：`Path`、`str`

<details><summary>docstring / 说明原文</summary>

```text
provider 档案的路径：<profiles_dir>/providers/<harness>/<provider>.json。
```
</details>


<a id="fn-2"></a>
### `has_provider_profile`

- **定义**：`def has_provider_profile(harness, provider, profiles_dir) -> bool`
- **定义位置**：`platform/providers/profiles.py:62`（[查看源码](../../../../../platform/providers/profiles.py#L62)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool | provider_profile_path()`
- **作用**：这个 provider 档案文件在不在。目录不存在返回 False。
- **主要调用**：`provider_profile_path`

<details><summary>docstring / 说明原文</summary>

```text
这个 provider 档案文件在不在。目录不存在返回 False。
```
</details>


<a id="fn-3"></a>
### `load_provider_profile`

- **定义**：`def load_provider_profile(harness, provider, profiles_dir)`
- **定义位置**：`platform/providers/profiles.py:69`（[查看源码](../../../../../platform/providers/profiles.py#L69)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 data`
- **作用**：读 provider 档案。
- **主要调用**：`provider_profile_path`、`is_file`、`open`、`load`、`_fail`、`str`、`isinstance`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
读 provider 档案。

文件不存在返回 None（不抛）；存在但读不了或不是对象，抛
PlatformError（PRECONDITION_FAILED），details 带 path。
```
</details>


<a id="fn-4"></a>
### `list_providers`

- **定义**：`def list_providers(harness, profiles_dir) -> list`
- **定义位置**：`platform/providers/profiles.py:99`（[查看源码](../../../../../platform/providers/profiles.py#L99)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `profiles_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list | sorted()`
- **作用**：列某个 harness 下已有的 provider 档案名（去掉 .json 后缀），升序。
- **主要调用**：`Path`、`str`、`is_dir`、`iterdir`、`is_file`、`append`、`sorted`

<details><summary>docstring / 说明原文</summary>

```text
列某个 harness 下已有的 provider 档案名（去掉 .json 后缀），升序。

目录不存在返回空列表。
```
</details>


<a id="fn-5"></a>
### `_first_str`

- **定义**：`def _first_str(*values)`
- **定义位置**：`platform/providers/profiles.py:119`（[查看源码](../../../../../platform/providers/profiles.py#L119)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*values` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 value | None`
- **作用**：第一个非空字符串；没有就是 None。
- **主要调用**：`isinstance`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
第一个非空字符串；没有就是 None。
```
</details>


<a id="fn-6"></a>
### `_provider_id`

- **定义**：`def _provider_id(profile) -> str`
- **定义位置**：`platform/providers/profiles.py:127`（[查看源码](../../../../../platform/providers/profiles.py#L127)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 found | 变量 UNKNOWN`
- **作用**：档案里的 provider id。
- **主要调用**：`get`、`isinstance`、`_first_str`

<details><summary>docstring / 说明原文</summary>

```text
档案里的 provider id。

优先取顶层 "provider"（字符串或对象，对象取 "id"）；没有再取
providers[0]["id"]；再没有写 "unknown"。
```
</details>


<a id="fn-7"></a>
### `_model_id`

- **定义**：`def _model_id(profile) -> str`
- **定义位置**：`platform/providers/profiles.py:152`（[查看源码](../../../../../platform/providers/profiles.py#L152)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 found | 变量 UNKNOWN`
- **作用**：档案里的 model。
- **主要调用**：`_first_str`、`get`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
档案里的 model。

优先取顶层 "model"；没有再取 providers[0]["models"][0]；再没有写 "unknown"。
```
</details>


<a id="fn-8"></a>
### `provider_identity`

- **定义**：`def provider_identity(profile) -> dict`
- **定义位置**：`platform/providers/profiles.py:172`（[查看源码](../../../../../platform/providers/profiles.py#L172)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：档案的模型身份：{"harness", "provider", "model"}。
- **主要调用**：`isinstance`、`_first_str`、`get`、`_provider_id`、`_model_id`

<details><summary>docstring / 说明原文</summary>

```text
档案的模型身份：{"harness", "provider", "model"}。

三个键必须都在，认不出来的那一项写 "unknown"。
```
</details>


<a id="fn-9"></a>
### `_verified_block`

- **定义**：`def _verified_block(profile)`
- **定义位置**：`platform/providers/profiles.py:187`（[查看源码](../../../../../platform/providers/profiles.py#L187)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 block | None`
- **作用**：取 verified 块：顶层 "verified"；没有就取 providers[0]["verified"]。
- **主要调用**：`get`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
取 verified 块：顶层 "verified"；没有就取 providers[0]["verified"]。

都没有返回 None（视为四项全缺）。
```
</details>


<a id="fn-10"></a>
### `missing_gates`

- **定义**：`def missing_gates(profile) -> list`
- **定义位置**：`platform/providers/profiles.py:205`（[查看源码](../../../../../platform/providers/profiles.py#L205)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list | 变量 missing`
- **作用**：四道闸缺哪几项，按 GATES 的顺序返回。
- **主要调用**：`isinstance`、`list`、`_verified_block`、`get`、`append`

<details><summary>docstring / 说明原文</summary>

```text
四道闸缺哪几项，按 GATES 的顺序返回。

口径：先找 verified 块（顶层，或 providers[0] 里）；键名先按新名找，
找不到再按 LEGACY_VERIFIED_KEYS 映射；只有显式的布尔真值（is True）
才算过闸。判定保守：证据不全就是缺。
```
</details>


<a id="fn-11"></a>
### `is_provider_profile`

- **定义**：`def is_provider_profile(profile) -> bool`
- **定义位置**：`platform/providers/profiles.py:231`（[查看源码](../../../../../platform/providers/profiles.py#L231)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool | isinstance()`
- **作用**：这份档案是不是 provider 档案。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
这份档案是不是 provider 档案。

档案顶层有 "provider" 字段（字符串或对象）才算；默认档案
（platform/profiles/<harness>.json）返回 False。
```
</details>
