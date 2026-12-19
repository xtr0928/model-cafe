# `platform/runner/__init__.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/__init__.py) · 行数 12 · 类 0 · 函数/方法 0

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/__init__.py`
- **语言/类型**：python
- **行数**：12
- **模块用途**：runner：工作流的解析、三层状态机与后续的工头执行。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
runner：工作流的解析、三层状态机与后续的工头执行。

M3 的分工见 reference/notes/M3-架构契约与分工.md 第 2 节：
    T1 本包：flow.py（工作流解析）、state.py（Run/Stage/Attempt 状态机）
    T2 本包：binding.py、preflight.py
    T3 本包：artifacts.py
    T4 本包：runner.py

只用标准库，零依赖。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

本文件不包含函数定义。
