# `tests/probes/m4_leftovers_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m4_leftovers_mutation.py) · 行数 250 · 类 0 · 函数/方法 3

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m4_leftovers_mutation.py`
- **语言/类型**：python
- **行数**：250
- **模块用途**：M4 四项遗留抽查的变异测试：确认抽查真的咬得住。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4 四项遗留抽查的变异测试：确认抽查真的咬得住。

做法：把 platform/ 与两个测试辅助文件拷到临时目录，只改**副本**里的实现，
用环境变量把抽查指到副本，跑独立进程；原始工作区一个字节都不动。

判定「抓住」：抽查退出码非 0，且 stdout 里有以「不过」开头的行。
每种变异独立进程；变异必须真的改变行为（替换不生效就报错，不算抓住）。

运行：python3 tests/probes/m4_leftovers_mutation.py
退出码：0 全部抓住；1 有漏网或变异无效。
```
</details>

## 依赖导入

`__future__`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 24 |
| `SPOT` | — | `ROOT / 'tests' / 'probes' / 'm4_leftovers_spotcheck.py'` | 25 |
| `MUTATIONS` | — | `[('M01 去掉 on_drain 钩子（拒绝退回阶段结束才落盘）', 'host/acp.py', '        finally:\\n            on_dra…` | 28 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `prepare`

- **定义**：`def prepare(tmp)`
- **定义位置**：`tests/probes/m4_leftovers_mutation.py:181`（[查看源码](../../../../../tests/probes/m4_leftovers_mutation.py#L181)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 dest`
- **作用**：函数 prepare（主要调用 `Path`、`copytree`、`ignore_patterns`、`copyfile`；返回 变量 dest）
- **主要调用**：`Path`、`copytree`、`ignore_patterns`、`copyfile`


<a id="fn-1"></a>
### `apply_mutation`

- **定义**：`def apply_mutation(dest, rel, old, new)`
- **定义位置**：`tests/probes/m4_leftovers_mutation.py:191`（[查看源码](../../../../../tests/probes/m4_leftovers_mutation.py#L191)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `dest` | — | — | 位置参数 | 是 | — |
  | `rel` | — | — | 位置参数 | 是 | — |
  | `old` | — | — | 位置参数 | 是 | — |
  | `new` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：应用 mutation（主要调用 `read_text`、`count`、`RuntimeError`、`write_text`）
- **主要调用**：`read_text`、`count`、`RuntimeError`、`write_text`、`replace`
- **可能抛出**：`RuntimeError`


<a id="fn-2"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m4_leftovers_mutation.py:199`（[查看源码](../../../../../tests/probes/m4_leftovers_mutation.py#L199)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `is_file`、`print`、`mkdtemp`、`prepare`；返回 int）
- **主要调用**：`is_file`、`print`、`mkdtemp`、`prepare`、`apply_mutation`、`append`、`dict`、`str`、`run`、`splitlines`、`strip`、`len`
