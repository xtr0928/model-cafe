# `platform/share/binding_diff.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/share/binding_diff.py) · 行数 151 · 类 0 · 函数/方法 4

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/share/binding_diff.py`
- **语言/类型**：python
- **行数**：151
- **模块用途**：绑定差异：把「参考实现 → 本机推荐绑定」写成 unified diff（M8-T2）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
绑定差异：把「参考实现 → 本机推荐绑定」写成 unified diff（M8-T2）。

规矩（M8 契约第 4 节）：
- **只算不写盘**：本模块一个字节都不写绑定文件（硬约束 34）。
- 新文本必须能过 runner.binding.load_binding 解析；解析不了抛 PRECONDITION_FAILED。
- 绑定文件不存在时返回 {"diff": None, "reason": "本机没有绑定文件"}，不抛异常。
- 只改推荐里列出的角色的 harness／provider／model 三行，其余逐字节保持。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`difflib`、`hashlib`、`os`、`re`、`sys`、`tempfile`、`pathlib`、`core.errors`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 24 |
| `__all__` | — | `['diff_binding', 'rewrite_binding_text']` | 31 |
| `_SECTION_RE` | — | `re.compile('^\\\\s*\\\\[bind\\\\.([A-Za-z0-9_-]+)\\\\]\\\\s*$')` | 33 |
| `_KEY_RE` | — | `re.compile('^(\\\\s*)(harness\|provider\|model)(\\\\s*=\\\\s*)(.*)$')` | 34 |
| `_FIELDS` | — | `('harness', 'provider', 'model')` | 35 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_quote`

- **定义**：`def _quote(value) -> str`
- **定义位置**：`platform/share/binding_diff.py:38`（[查看源码](../../../../../platform/share/binding_diff.py#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：内部辅助 quote（主要调用 `str`；返回 表达式）
- **主要调用**：`str`


<a id="fn-1"></a>
### `_rewrite_section`

- **定义**：`def _rewrite_section(lines, role, values)`
- **定义位置**：`platform/share/binding_diff.py:43`（[查看源码](../../../../../platform/share/binding_diff.py#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `lines` | — | — | 位置参数 | 是 | — |
  | `role` | — | — | 位置参数 | 是 | — |
  | `values` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式 | 变量 lines`
- **作用**：改写 [bind.<role>] 段里的三行；段不存在就追加整段。
- **主要调用**：`enumerate`、`match`、`group`、`get`、`isinstance`、`strip`、`append`、`_quote`、`endswith`、`len`、`range`、`lstrip`

<details><summary>docstring / 说明原文</summary>

```text
改写 [bind.<role>] 段里的三行；段不存在就追加整段。
```
</details>


<a id="fn-2"></a>
### `rewrite_binding_text`

- **定义**：`def rewrite_binding_text(current_text, recommended: dict) -> tuple`
- **定义位置**：`platform/share/binding_diff.py:88`（[查看源码](../../../../../platform/share/binding_diff.py#L88)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `current_text` | — | — | 位置参数 | 是 | — |
  | `recommended` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：返回 (新文本, 变了的角色列表)。不改任何文件。
- **主要调用**：`splitlines`、`endswith`、`sorted`、`get`、`isinstance`、`_rewrite_section`、`list`、`join`、`append`

<details><summary>docstring / 说明原文</summary>

```text
返回 (新文本, 变了的角色列表)。不改任何文件。
```
</details>


<a id="fn-3"></a>
### `diff_binding`

- **定义**：`def diff_binding(binding_path, recommended: dict) -> dict`
- **定义位置**：`platform/share/binding_diff.py:105`（[查看源码](../../../../../platform/share/binding_diff.py#L105)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `binding_path` | — | — | 位置参数 | 是 | — |
  | `recommended` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：算「当前绑定 → 推荐绑定」的 unified diff。**不写盘。**
- **主要调用**：`Path`、`str`、`is_file`、`read_text`、`rewrite_binding_text`、`mkstemp`、`fdopen`、`write`、`load_binding`、`PlatformError`、`unlink`、`join`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
算「当前绑定 → 推荐绑定」的 unified diff。**不写盘。**
```
</details>
