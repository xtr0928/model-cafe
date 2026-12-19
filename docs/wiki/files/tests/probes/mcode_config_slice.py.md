# `tests/probes/mcode_config_slice.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/mcode_config_slice.py) · 行数 23 · 类 0 · 函数/方法 1

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/mcode_config_slice.py`
- **语言/类型**：python
- **行数**：23
- **模块用途**：按行打印 MCode 配置文件片段，凭据值一律打码。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
按行打印 MCode 配置文件片段，凭据值一律打码。
```
</details>

## 依赖导入

`os`、`re`、`sys`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `MASK` | — | `[(re.compile('(?i)((?:api[_-]?key\|token\|secret\|password\|authorization)\\\\s*[:=]\\\\s*["\\\\\\']…` | 7 |
| `path` | — | `os.path.expanduser(sys.argv[1])` | 18 |
| `start` | — | `int(sys.argv[2])` | 19 |
| `end` | — | `int(sys.argv[3])` | 20 |
| `lines` | — | `open(path, encoding='utf-8', errors='replace').read().splitlines()` | 21 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `mask`

- **定义**：`def mask(line)`
- **定义位置**：`tests/probes/mcode_config_slice.py:13`（[查看源码](../../../../../tests/probes/mcode_config_slice.py#L13)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `line` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 line`
- **作用**：函数 mask（主要调用 `sub`；返回 变量 line）
- **主要调用**：`sub`
