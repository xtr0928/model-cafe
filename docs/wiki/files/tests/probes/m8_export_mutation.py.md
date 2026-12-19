# `tests/probes/m8_export_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m8_export_mutation.py) · 行数 95 · 类 0 · 函数/方法 1

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m8_export_mutation.py`
- **语言/类型**：python
- **行数**：95
- **模块用途**：M8-T1 独立抽查的变异测试（每项都改变真实行为）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M8-T1 独立抽查的变异测试（每项都改变真实行为）。
```
</details>

## 依赖导入

`__future__`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 14 |
| `SPOT` | — | `ROOT / 'tests' / 'probes' / 'm8_export_spotcheck.py'` | 15 |
| `MUTATIONS` | — | `[('P01 导出的 id 直接用源包 id（不跟目录名对齐）', 'share/export.py', '    exported_id = out.name', '    e…` | 17 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m8_export_mutation.py:51`（[查看源码](../../../../../tests/probes/m8_export_mutation.py#L51)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `is_file`、`print`、`mkdtemp`、`Path`；返回 int）
- **主要调用**：`is_file`、`print`、`mkdtemp`、`Path`、`copytree`、`ignore_patterns`、`read_text`、`count`、`append`、`write_text`、`replace`、`dict`
