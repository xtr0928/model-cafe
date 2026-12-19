# `platform/providers/__init__.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/providers/__init__.py) · 行数 13 · 类 0 · 函数/方法 0

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/providers/__init__.py`
- **语言/类型**：python
- **行数**：13
- **模块用途**：provider 维度能力档案（M7 T1）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
provider 维度能力档案（M7 T1）。

本包只放"怎么读 provider 档案、怎么判四道闸"这类纯逻辑，不含任何真实
provider 档案文件。真实档案放在 platform/profiles/providers/<harness>/<provider>.json，
由 M7 T2 的探针跑出证据后再写。

导入约定：把 platform/ 放进 sys.path 之后按 providers.xxx 导入；
禁止创建 platform/__init__.py（会遮蔽标准库 platform）。

只用标准库，零依赖。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

本文件不包含函数定义。
