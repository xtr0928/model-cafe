# `tests/probes/m5_approvals_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m5_approvals_mutation.py) · 行数 71 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m5_approvals_mutation.py`
- **语言/类型**：python
- **行数**：71
- **模块用途**：对 m5_approvals_spotcheck.py 做变异测试：每种变异独立进程，必须让抽查非 0 退出。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
对 m5_approvals_spotcheck.py 做变异测试：每种变异独立进程，必须让抽查非 0 退出。
```
</details>

## 依赖导入

`os`、`runpy`、`subprocess`、`sys`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 9 |
| `SPOT` | — | `os.path.join(ROOT, 'tests', 'probes', 'm5_approvals_spotcheck.py')` | 11 |
| `MUTATIONS` | — | `{'artifacts': 'revision 不看产物', 'gate': 'revision 不看门禁事件', 'binding': 'revision 不读绑定文件', '…` | 13 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `apply`

- **定义**：`def apply(name)`
- **定义位置**：`tests/probes/m5_approvals_mutation.py:23`（[查看源码](../../../../../tests/probes/m5_approvals_mutation.py#L23)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 apply（主要调用 `SystemExit`）
- **主要调用**：`SystemExit`
- **可能抛出**：`SystemExit`


<a id="fn-1"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m5_approvals_mutation.py:44`（[查看源码](../../../../../tests/probes/m5_approvals_mutation.py#L44)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int | 属性 exc.code|int`
- **作用**：函数 main（主要调用 `len`、`apply`、`run_path`、`isinstance`；返回 int/属性 exc.code|int）
- **主要调用**：`len`、`apply`、`run_path`、`isinstance`、`items`、`run`、`abspath`、`startswith`、`print`、`strip`、`append`、`join`
