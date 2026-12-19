# `tests/probes/m7_session_config_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_session_config_mutation.py) · 行数 101 · 类 0 · 函数/方法 1

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_session_config_mutation.py`
- **语言/类型**：python
- **行数**：101
- **模块用途**：M7-T6 独立抽查的变异测试。只改 platform/ 临时副本，每种变异独立进程。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T6 独立抽查的变异测试。只改 platform/ 临时副本，每种变异独立进程。
```
</details>

## 依赖导入

`__future__`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 14 |
| `SPOT` | — | `ROOT / 'tests' / 'probes' / 'm7_session_config_spotcheck.py'` | 15 |
| `MUTATIONS` | — | `[('Q01 设完不校验生效值（对端不认账也当成功）', 'host/acp.py', '        if applied != requested:\\n…` | 17 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_session_config_mutation.py:57`（[查看源码](../../../../../tests/probes/m7_session_config_mutation.py#L57)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `is_file`、`print`、`mkdtemp`、`Path`；返回 int）
- **主要调用**：`is_file`、`print`、`mkdtemp`、`Path`、`copytree`、`ignore_patterns`、`read_text`、`count`、`append`、`write_text`、`replace`、`dict`
