# `workbench.py`

[← Wiki 首页](../README.md) · [文件索引](../files-index.md) · [源码](../../../workbench.py) · 行数 32 · 类 0 · 函数/方法 0

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`workbench.py`
- **语言/类型**：python
- **行数**：32
- **模块用途**：Model Cafe · Workbench 一键启动器（默认端口 61903）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe · Workbench 一键启动器（默认端口 61903）。

    python3 workbench.py
    python3 workbench.py --port 61903 --open
    python3 workbench.py --workspace /path/to/workspace

等价于 python3 platform/cli.py workbench。默认只绑定 127.0.0.1。
```
</details>

## 依赖导入

`__future__`、`sys`、`pathlib`、`workbench.server`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent` | 24 |
| `PLATFORM` | — | `ROOT / 'platform'` | 25 |

## 类与继承

本文件未定义类。

## 函数与方法

本文件不包含函数定义。
