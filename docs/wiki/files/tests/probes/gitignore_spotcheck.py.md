# `tests/probes/gitignore_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/gitignore_spotcheck.py) · 行数 77 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/gitignore_spotcheck.py`
- **语言/类型**：python
- **行数**：77
- **模块用途**：独立抽查 .gitignore 口径：平台只在自己初始化的仓库里写；已是仓库一律不碰，只登记缺失项。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
独立抽查 .gitignore 口径：平台只在自己初始化的仓库里写；已是仓库一律不碰，只登记缺失项。
```
</details>

## 依赖导入

`os`、`subprocess`、`sys`、`tempfile`、`gitops`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 8 |
| `problems` | — | `[]` | 23 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `git`

- **定义**：`def git(*args, cwd)`
- **定义位置**：`tests/probes/gitignore_spotcheck.py:14`（[查看源码](../../../../../tests/probes/gitignore_spotcheck.py#L14)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `*args` | — | — | 可变位置参数 | 否 | — |
  | `cwd` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：未标注；静态推断 `run()`
- **作用**：函数 git（主要调用 `run`；返回 run()）
- **主要调用**：`run`


<a id="fn-1"></a>
### `commit_all`

- **定义**：`def commit_all(d)`
- **定义位置**：`tests/probes/gitignore_spotcheck.py:18`（[查看源码](../../../../../tests/probes/gitignore_spotcheck.py#L18)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `d` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 commit all（主要调用 `git`）
- **主要调用**：`git`
