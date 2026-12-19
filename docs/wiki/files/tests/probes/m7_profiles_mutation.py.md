# `tests/probes/m7_profiles_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_profiles_mutation.py) · 行数 101 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_profiles_mutation.py`
- **语言/类型**：python
- **行数**：101
- **模块用途**：对 m7_profiles_spotcheck.py 做变异测试：每种变异一个独立进程。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
对 m7_profiles_spotcheck.py 做变异测试：每种变异一个独立进程。

用法：python3 tests/probes/m7_profiles_mutation.py

预期：每种变异都必须让抽查以非零退出。漏掉就说明抽查有洞。
结束时核对两个实现文件的 sha256 与开工前一致。
```
</details>

## 依赖导入

`hashlib`、`io`、`os`、`subprocess`、`sys`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 17 |
| `PROFILES` | — | `os.path.join(ROOT, 'platform', 'providers', 'profiles.py')` | 18 |
| `PREFLIGHT` | — | `os.path.join(ROOT, 'platform', 'runner', 'preflight.py')` | 19 |
| `SPOT` | — | `os.path.join(ROOT, 'tests', 'probes', 'm7_profiles_spotcheck.py')` | 20 |
| `MUTATIONS` | — | `[('GATES 顺序颠倒', PROFILES, 'GATES = ("tool_calls", "streaming", "context_params", "min_e2e…` | 31 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `sha256`

- **定义**：`def sha256(path)`
- **定义位置**：`tests/probes/m7_profiles_mutation.py:23`（[查看源码](../../../../../tests/probes/m7_profiles_mutation.py#L23)）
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
- **定义位置**：`tests/probes/m7_profiles_mutation.py:64`（[查看源码](../../../../../tests/probes/m7_profiles_mutation.py#L64)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `sha256`、`open`、`count`、`append`；返回 int）
- **主要调用**：`sha256`、`open`、`count`、`append`、`print`、`replace`、`run`、`splitlines`、`startswith`、`len`、`all`、`join`
