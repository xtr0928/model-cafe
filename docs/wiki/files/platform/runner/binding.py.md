# `platform/runner/binding.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/binding.py) · 行数 160 · 类 2 · 函数/方法 3

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/binding.py`
- **语言/类型**：python
- **行数**：160
- **模块用途**：本机绑定（契约第 6 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
本机绑定（契约第 6 节）。

用标准库 tomllib 读 platform.toml。形状：

    schema = 1

    [defaults]
    timeout_s = 900
    max_steps = 60
    worktree_root = "~/.platform/worktrees"

    [bind.writer]
    harness = "kimi"
    provider = "moonshot"
    model = "kimi-k2"

    [env.kimi]
    KIMI_DATA_DIR = "~/.platform/accounts/kimi"

密钥纪律：platform.toml 里**只写密钥的环境变量名，不写值**；真实值从进程环境读。
本模块不打印、不落盘 env 里的值；看起来像密钥值的条目直接拒收。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`re`、`tomllib`、`dataclasses`、`pathlib`、`core.errors`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `BINDING_SCHEMA` | — | `1` | 38 |
| `_SECRET_VALUE_RE` | — | `re.compile('^sk-[A-Za-z0-9_\\\\-]{8,}')` | 41 |

## 类与继承

<a id="cls-0"></a>
### `RoleBinding`

- **定义位置**：`platform/runner/binding.py:45`（[查看源码](../../../../../platform/runner/binding.py#L45)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/runner/binding.py`](binding.py.md)
- **作用**：一个角色的本机绑定。provider 与 model 省略时为 None。
- **类属性/常量**：`role` = `str`、`harness` = `str`、`provider` = `str | None`、`model` = `str | None`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
一个角色的本机绑定。provider 与 model 省略时为 None。
```
</details>


<a id="cls-1"></a>
### `Binding`

- **定义位置**：`platform/runner/binding.py:55`（[查看源码](../../../../../platform/runner/binding.py#L55)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/runner/binding.py`](binding.py.md)
- **作用**：整份本机绑定。
- **类属性/常量**：`defaults` = `dict`、`roles` = `dict`、`env` = `dict`、`source_path` = `str`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
整份本机绑定。

defaults：defaults 表的原始内容。
roles：角色名 -> RoleBinding。
env：harness -> 环境变量名到值的映射（值是路径或非密钥配置）。
source_path：platform.toml 的路径。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_fail`

- **定义**：`def _fail(message, **details)`
- **定义位置**：`platform/runner/binding.py:70`（[查看源码](../../../../../platform/runner/binding.py#L70)）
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
### `load_binding`

- **定义**：`def load_binding(path) -> Binding`
- **定义位置**：`platform/runner/binding.py:74`（[查看源码](../../../../../platform/runner/binding.py#L74)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Binding`；静态推断 `Binding()`
- **作用**：读 platform.toml。
- **主要调用**：`Path`、`is_file`、`_fail`、`str`、`open`、`load`、`get`、`isinstance`、`items`、`RoleBinding`、`match`、`Binding`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
读 platform.toml。

文件不存在、解析失败、缺角色都抛 PlatformError（PRECONDITION_FAILED）。
```
</details>


<a id="fn-2"></a>
### `resolve_role`

- **定义**：`def resolve_role(binding, role) -> RoleBinding`
- **定义位置**：`platform/runner/binding.py:151`（[查看源码](../../../../../platform/runner/binding.py#L151)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `binding` | — | — | 位置参数 | 是 | — |
  | `role` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `RoleBinding`；静态推断 `表达式`
- **作用**：取角色的本机绑定。角色不在绑定里抛 PlatformError（PRECONDITION_FAILED）。
- **主要调用**：`getattr`、`_fail`、`sorted`、`str`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
取角色的本机绑定。角色不在绑定里抛 PlatformError（PRECONDITION_FAILED）。
```
</details>
