# `tests/probes/redact_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/redact_spotcheck.py) · 行数 42 · 类 0 · 函数/方法 0

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/redact_spotcheck.py`
- **语言/类型**：python
- **行数**：42
- **模块用途**：独立抽查脱敏：密钥类键名要打码，用量/计数类键名要保留。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
独立抽查脱敏：密钥类键名要打码，用量/计数类键名要保留。
```
</details>

## 依赖导入

`os`、`sys`、`core.events`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 6 |
| `sample` | — | `{'api_key': 'abcdef123456', 'access_token': 'tok-xyz', 'Authorization': 'Basic Zm9v', 'pa…` | 11 |
| `out` | — | `redact(sample)` | 22 |
| `problems` | — | `[]` | 25 |

## 类与继承

本文件未定义类。

## 函数与方法

本文件不包含函数定义。
