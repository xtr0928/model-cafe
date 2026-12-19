# `platform/assistant/__init__.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/assistant/__init__.py) · 行数 18 · 类 0 · 函数/方法 0

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/assistant/__init__.py`
- **语言/类型**：python
- **行数**：18
- **模块用途**：平台助手（M6）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
平台助手（M6）。

这个包只放包文档与 __all__，**不在里面 import 子模块**：调用方自己写

    from assistant.queries import QueryTools

免得 import assistant 就把 core/runner/control 全拉起来（本包是只读侧，
懒一点没坏处）。

子模块：
- assistant.queries：12 个只读查询工具（M6-T1）。

只用标准库，零依赖。
```
</details>

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['queries']` | 18 |

## 类与继承

本文件未定义类。

## 函数与方法

本文件不包含函数定义。
