# `tests/probes/dsh_cred_scan.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/dsh_cred_scan.py) · 行数 31 · 类 0 · 函数/方法 0

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/dsh_cred_scan.py`
- **语言/类型**：python
- **行数**：31
- **模块用途**：扫描 ~/.dsh 下与凭据相关的字段名，只报告字段名、是否非空、长度，绝不打印值。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
扫描 ~/.dsh 下与凭据相关的字段名，只报告字段名、是否非空、长度，绝不打印值。
```
</details>

## 依赖导入

`os`、`re`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `BASE` | — | `os.path.expanduser('~/.dsh')` | 6 |
| `SKIP_DIRS` | — | `{'cache', 'sessions', 'storages', 'attachments', 'dsh-runtimes'}` | 7 |
| `PAT` | — | `re.compile('(?im)^([A-Za-z0-9_.-]*(?:key\|token\|secret\|credential\|authorization)[A-Za-z0-9…` | 8 |
| `EMPTY` | — | `{'""', "''", 'null', '~', ''}` | 9 |
| `hits` | — | `set()` | 11 |

## 类与继承

本文件未定义类。

## 函数与方法

本文件不包含函数定义。
