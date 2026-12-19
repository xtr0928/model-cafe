# `tests/probes/m9_round_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_round_spotcheck.py) · 行数 265 · 类 0 · 函数/方法 7

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_round_spotcheck.py`
- **语言/类型**：python
- **行数**：265
- **模块用途**：M9 真实一轮收尾的独立抽查：Qoder 提交标题判定 + MCode permissionMode 显式下发。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9 真实一轮收尾的独立抽查：Qoder 提交标题判定 + MCode permissionMode 显式下发。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(os.environ.get('M9R_SPOT_ROOT') or Path(__file__).resolve().parent.parent.parent)` | 14 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 15 |
| `QODER_TITLE` | — | `'Allow MCP tool cafe-submit/submit_artifact?'` | 32 |
| `QODER_OPTIONS` | — | `[{'optionId': 'proceed_always', 'name': 'Allow for this session', 'kind': 'allow_always'}…` | 33 |
| `FAKE_HARNESS` | — | `'\\nimport json, os, sys\\nREPORT = os.environ.get("FAKE_REPORT")\\nFAIL_APPLY = os.environ.…` | 90 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m9_round_spotcheck.py:22`（[查看源码](../../../../../tests/probes/m9_round_spotcheck.py#L22)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `cond` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `print`、`append`）
- **主要调用**：`print`、`append`


<a id="fn-1"></a>
### `make_request`

- **定义**：`def make_request(title, tool_name = 'mcp__cafe-submit__submit_artifact', options = None)`
- **定义位置**：`tests/probes/m9_round_spotcheck.py:40`（[查看源码](../../../../../tests/probes/m9_round_spotcheck.py#L40)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |
  | `tool_name` | — | `'mcp__cafe-submit__submit_artifact'` | 位置参数 | 否 | — |
  | `options` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：构造 request（返回 dict）


<a id="fn-2"></a>
### `part_a`

- **定义**：`def part_a()`
- **定义位置**：`tests/probes/m9_round_spotcheck.py:51`（[查看源码](../../../../../tests/probes/m9_round_spotcheck.py#L51)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part a（主要调用 `print`、`check`、`is_platform_submit`、`all`）
- **主要调用**：`print`、`check`、`is_platform_submit`、`all`、`make_request`、`is_platform_submit_request`、`readonly_policy`、`isinstance`、`get`、`classify_request`


<a id="fn-3"></a>
### `part_b`

- **定义**：`def part_b()`
- **定义位置**：`tests/probes/m9_round_spotcheck.py:145`（[查看源码](../../../../../tests/probes/m9_round_spotcheck.py#L145)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part b（主要调用 `print`、`MCodeDialect`、`check`、`KimiDialect`）
- **主要调用**：`print`、`MCodeDialect`、`check`、`KimiDialect`、`AcpDialect`、`mkdtemp`、`Path`、`write_text`、`run_once`、`start`、`_config_option_items`、`get`


<a id="fn-4"></a>
### `part_b.<locals>.run_once`

- **定义**：`def run_once(fail_apply = False)`
- **定义位置**：`tests/probes/m9_round_spotcheck.py:167`（[查看源码](../../../../../tests/probes/m9_round_spotcheck.py#L167)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fail_apply` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：运行 once（主要调用 `Path`、`dict`、`str`、`EventStore`；返回 tuple）
- **主要调用**：`Path`、`dict`、`str`、`EventStore`、`AcpSession`、`MCodeDialect`、`exists`、`loads`、`read_text`、`strip`


<a id="fn-5"></a>
### `part_c`

- **定义**：`def part_c()`
- **定义位置**：`tests/probes/m9_round_spotcheck.py:232`（[查看源码](../../../../../tests/probes/m9_round_spotcheck.py#L232)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part c（主要调用 `print`、`loads`、`get`、`check`）
- **主要调用**：`print`、`loads`、`get`、`check`、`bool`、`all`、`dumps`


<a id="fn-6"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_round_spotcheck.py:247`（[查看源码](../../../../../tests/probes/m9_round_spotcheck.py#L247)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `fn`、`check`、`type`、`print`；返回 int）
- **主要调用**：`fn`、`check`、`type`、`print`、`len`
