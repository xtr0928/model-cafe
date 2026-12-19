# `platform/host/__init__.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/host/__init__.py) · 行数 28 · 类 0 · 函数/方法 0

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/host/__init__.py`
- **语言/类型**：python
- **行数**：28
- **模块用途**：进程宿主与 JSON-RPC 对端（M2 T3）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
进程宿主与 JSON-RPC 对端（M2 T3）。

只导出本包内的东西，别处用下面的方式导入：

    import sys, os
    sys.path.insert(0, os.path.join(ROOT, "platform"))
    from host.proc import ProcHost, ProcExit
    from host.jsonrpc import Peer

注意：工作区里的 platform 目录和标准库的 platform 模块同名，
必须把 platform 目录本身放进 sys.path，不能 import platform.host。
```
</details>

## 依赖导入

`.proc`、`.jsonrpc`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['ProcExit', 'ProcHost', 'SENTINEL', 'EOF_SENTINEL', 'Peer', 'PlatformError', 'ErrorCateg…` | 19 |

## 类与继承

本文件未定义类。

## 函数与方法

本文件不包含函数定义。
