# `tests/probes/m5_commands_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m5_commands_mutation.py) · 行数 77 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m5_commands_mutation.py`
- **语言/类型**：python
- **行数**：77
- **模块用途**：对 m5_commands_spotcheck.py 做变异测试。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
对 m5_commands_spotcheck.py 做变异测试。

每种变异在**独立进程**里跑（避免前一种变异污染后一种），必须让抽查退出码非 0。
用法：python3 tests/probes/m5_commands_mutation.py
```
</details>

## 依赖导入

`json`、`os`、`runpy`、`subprocess`、`sys`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 14 |
| `SPOT` | — | `os.path.join(ROOT, 'tests', 'probes', 'm5_commands_spotcheck.py')` | 16 |
| `MUTATIONS` | — | `{'risk': '风险表改档（run.start 变 L1）', 'transition': '状态机放行（proposed 可直接 executed）', 'canonica…` | 18 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `apply`

- **定义**：`def apply(name)`
- **定义位置**：`tests/probes/m5_commands_mutation.py:27`（[查看源码](../../../../../tests/probes/m5_commands_mutation.py#L27)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 apply（主要调用 `add`、`hasattr`、`SystemExit`）
- **主要调用**：`add`、`hasattr`、`SystemExit`
- **可能抛出**：`SystemExit`


<a id="fn-1"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m5_commands_mutation.py:48`（[查看源码](../../../../../tests/probes/m5_commands_mutation.py#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int | 属性 exc.code|int`
- **作用**：函数 main（主要调用 `len`、`apply`、`run_path`、`isinstance`；返回 int/属性 exc.code|int）
- **主要调用**：`len`、`apply`、`run_path`、`isinstance`、`items`、`run`、`abspath`、`startswith`、`print`、`strip`、`append`、`join`
