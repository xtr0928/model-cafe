# `tests/probes/m6_queries_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m6_queries_mutation.py) · 行数 103 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m6_queries_mutation.py`
- **语言/类型**：python
- **行数**：103
- **模块用途**：对 m6_queries_spotcheck.py 做变异测试：每种变异一个独立进程。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
对 m6_queries_spotcheck.py 做变异测试：每种变异一个独立进程。

用法：python3 tests/probes/m6_queries_mutation.py

每种变异临时改一个实现文件、跑一次抽查、立刻还原。
预期：每种变异都必须让抽查以非零退出。漏掉就说明抽查有洞。
结束时核对两个实现文件的 sha256 与开工前一致。
```
</details>

## 依赖导入

`hashlib`、`io`、`os`、`subprocess`、`sys`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 18 |
| `QUERIES` | — | `os.path.join(ROOT, 'platform', 'assistant', 'queries.py')` | 19 |
| `SERVER` | — | `os.path.join(ROOT, 'platform', 'mcp', 'assistant_server.py')` | 20 |
| `SPOT` | — | `os.path.join(ROOT, 'tests', 'probes', 'm6_queries_spotcheck.py')` | 21 |
| `MUTATIONS` | — | `[('trust 改成 instruction', QUERIES, 'result["trust"] = TRUST', 'result["trust"] = "instruc…` | 32 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `sha256`

- **定义**：`def sha256(path)`
- **定义位置**：`tests/probes/m6_queries_mutation.py:24`（[查看源码](../../../../../tests/probes/m6_queries_mutation.py#L24)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `hexdigest()`
- **作用**：函数 sha256（主要调用 `sha256`、`open`、`iter`、`update`；返回 hexdigest()）
- **主要调用**：`sha256`、`open`、`iter`、`update`、`hexdigest`


<a id="fn-1"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m6_queries_mutation.py:65`（[查看源码](../../../../../tests/probes/m6_queries_mutation.py#L65)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `sha256`、`open`、`append`、`print`；返回 int）
- **主要调用**：`sha256`、`open`、`append`、`print`、`replace`、`run`、`splitlines`、`startswith`、`len`、`all`、`join`
