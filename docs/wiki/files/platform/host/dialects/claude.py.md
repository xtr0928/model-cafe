# `platform/host/dialects/claude.py`

[← Wiki 首页](../../../../README.md) · [文件索引](../../../../files-index.md) · [源码](../../../../../../platform/host/dialects/claude.py) · 行数 19 · 类 1 · 函数/方法 0

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/dialects/claude.py`
- **语言/类型**：python
- **行数**：19
- **模块用途**：Claude Code 的 dialect 空骨架（M9-T4）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Claude Code 的 dialect 空骨架（M9-T4）。

只做到「能导入、继承 AcpDialect、什么都不声明」：所有方法保持基类的
NotImplementedError。**不在 dialects/__init__.py 注册**（不许让它看起来可用）。
```
</details>

## 依赖导入

`__future__`、`host.dialects`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['ClaudeDialect']` | 13 |

## 类与继承

<a id="cls-0"></a>
### `ClaudeDialect`

- **定义位置**：`platform/host/dialects/claude.py:16`（[查看源码](../../../../../../platform/host/dialects/claude.py#L16)）
- **继承自**：`AcpDialect`（[AcpDialect](__init__.py.md#cls-0)）
- **所属文件**：[`platform/host/dialects/claude.py`](claude.py.md)
- **作用**：Claude Code：未实测，不支持。
- **类属性/常量**：`name` = `'claude'`
- **方法**：无

<details><summary>docstring / 说明原文</summary>

```text
Claude Code：未实测，不支持。
```
</details>


## 函数与方法

本文件不包含函数定义。
