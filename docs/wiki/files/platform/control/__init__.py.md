# `platform/control/__init__.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/control/__init__.py) · 行数 25 · 类 0 · 函数/方法 0

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/control/__init__.py`
- **语言/类型**：python
- **行数**：25
- **模块用途**：control：控制面（Command API、审批、控制面服务）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
control：控制面（Command API、审批、控制面服务）。

M5 的分工见 reference/notes/M5-架构契约与分工.md 第 2 节：
    T1 本包：commands.py（命令核心：哈希、分类、状态机、CommandStore）
    T2 本包：approvals.py、revision.py
    T3 本包：service.py、executors.py

导入约定：把 platform 目录放进 sys.path，再用 control.commands 这样导入：

    import sys, os
    sys.path.insert(0, os.path.join(ROOT, "platform"))
    from control.commands import CommandStore

这里不 import 子模块，避免包初始化时的循环依赖与导入开销。
注意：工作区里的 platform 目录和标准库的 platform 模块同名，
不能 import control 之前先 import platform。

只用标准库，零依赖。
```
</details>

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['commands']` | 23 |

## 类与继承

本文件未定义类。

## 函数与方法

本文件不包含函数定义。
