# `tests/probes/m6_propose_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m6_propose_mutation.py) · 行数 121 · 类 0 · 函数/方法 1

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m6_propose_mutation.py`
- **语言/类型**：python
- **行数**：121
- **模块用途**：M6-T2 独立抽查的变异测试：确认抽查真的咬得住「助手只提议不批准」这条边界。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M6-T2 独立抽查的变异测试：确认抽查真的咬得住「助手只提议不批准」这条边界。

做法：把 platform/ 拷到临时目录，只改**副本**，用 M6_SPOT_PLATFORM 把抽查
指过去，跑独立进程。原始工作区一个字节都不动。

判定「抓住」：退出码非 0 且 stdout 里有以「不过」开头的行。
运行：python3 tests/probes/m6_propose_mutation.py
```
</details>

## 依赖导入

`__future__`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 21 |
| `SPOT` | — | `ROOT / 'tests' / 'probes' / 'm6_propose_spotcheck.py'` | 22 |
| `MUTATIONS` | — | `[('M01 助手白名单失效（越界命令也当白名单内）', 'control/service.py', '        if isinstance(ctype, str) and…` | 24 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m6_propose_mutation.py:76`（[查看源码](../../../../../tests/probes/m6_propose_mutation.py#L76)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `is_file`、`print`、`mkdtemp`、`Path`；返回 int）
- **主要调用**：`is_file`、`print`、`mkdtemp`、`Path`、`copytree`、`ignore_patterns`、`read_text`、`count`、`append`、`write_text`、`replace`、`dict`
