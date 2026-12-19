# `tests/probes/m9_dsh_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_dsh_mutation.py) · 行数 71 · 类 0 · 函数/方法 1

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_dsh_mutation.py`
- **语言/类型**：python
- **行数**：71
- **模块用途**：M9-T3 独立抽查的变异测试（只改 platform/ 临时副本）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9-T3 独立抽查的变异测试（只改 platform/ 临时副本）。
```
</details>

## 依赖导入

`__future__`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 8 |
| `SPOT` | — | `ROOT / 'tests' / 'probes' / 'm9_dsh_spotcheck.py'` | 9 |
| `MUTATIONS` | — | `[('D01 不认识的模式也放过去（accept 一切）', 'host/dsh.py', '    raise PlatformError(\\n        ErrorCat…` | 11 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_dsh_mutation.py:38`（[查看源码](../../../../../tests/probes/m9_dsh_mutation.py#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `mkdtemp`、`Path`、`copytree`、`ignore_patterns`；返回 int）
- **主要调用**：`mkdtemp`、`Path`、`copytree`、`ignore_patterns`、`read_text`、`count`、`append`、`print`、`write_text`、`replace`、`dict`、`str`
