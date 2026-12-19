# `tests/probes/m9_acp_round.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_acp_round.py) · 行数 265 · 类 0 · 函数/方法 5

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_acp_round.py`
- **语言/类型**：python
- **行数**：265
- **模块用途**：Qoder CN / MCode 真实一轮探针（M9 自验第 2、3 步）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Qoder CN / MCode 真实一轮探针（M9 自验第 2、3 步）。

用平台真正的 AcpSession + dialect + 只读权限策略 + submit_server（MCP）跑一轮：
  initialize → session/new → 只读提示词 → 权限裁决 → submit_artifact 提交产物。

运行：python3 tests/probes/m9_acp_round.py qoder|mcode
证据：tests/probes/logs/m9/<harness>-round.json（不含密钥）。
退出码：0 跑完（不论成败）；1 脚本自身抛错。
```
</details>

## 依赖导入

`hashlib`、`json`、`os`、`re`、`sys`、`tempfile`、`time`、`pathlib`、`core.errors`、`core.events`、`host.acp`、`host.dialects.qoder`、`host.dialects.mcode`、`providers.probe`、`runner.readonly`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 21 |
| `OUT_DIR` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm9'` | 39 |
| `SECRET_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}')` | 40 |
| `DIALECTS` | — | `{'qoder': QoderDialect, 'mcode': MCodeDialect}` | 42 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `scrub`

- **定义**：`def scrub(value)`
- **定义位置**：`tests/probes/m9_acp_round.py:45`（[查看源码](../../../../../tests/probes/m9_acp_round.py#L45)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sub() | dict | list/生成器 | 变量 value`
- **作用**：函数 scrub（主要调用 `isinstance`、`sub`、`scrub`、`items`；返回 sub()/dict/list/生成器）
- **主要调用**：`isinstance`、`sub`、`scrub`、`items`


<a id="fn-1"></a>
### `artifact_info`

- **定义**：`def artifact_info(path)`
- **定义位置**：`tests/probes/m9_acp_round.py:55`（[查看源码](../../../../../tests/probes/m9_acp_round.py#L55)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 artifact info（主要调用 `Path`、`is_file`、`str`、`read_bytes`；返回 dict）
- **主要调用**：`Path`、`is_file`、`str`、`read_bytes`、`len`、`sha256`


<a id="fn-2"></a>
### `config_item`

- **定义**：`def config_item(config_options, wanted_id)`
- **定义位置**：`tests/probes/m9_acp_round.py:64`（[查看源码](../../../../../tests/probes/m9_acp_round.py#L64)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `config_options` | — | — | 位置参数 | 是 | — |
  | `wanted_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 item | None`
- **作用**：函数 config item（主要调用 `isinstance`、`list`、`values`、`get`；返回 变量 item/None）
- **主要调用**：`isinstance`、`list`、`values`、`get`


<a id="fn-3"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_acp_round.py:73`（[查看源码](../../../../../tests/probes/m9_acp_round.py#L73)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int | finish()`
- **作用**：函数 main（主要调用 `len`、`print`、`dialect_cls`、`resolve_binary`；返回 int/finish()）
- **主要调用**：`len`、`print`、`dialect_cls`、`resolve_binary`、`strftime`、`login_state`、`mkdtemp`、`ensure_logged_in`、`str`、`scrub`、`get`、`finish`


<a id="fn-4"></a>
### `finish`

- **定义**：`def finish(report, dirs, scratch)`
- **定义位置**：`tests/probes/m9_acp_round.py:230`（[查看源码](../../../../../tests/probes/m9_acp_round.py#L230)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `report` | — | — | 位置参数 | 是 | — |
  | `dirs` | — | — | 位置参数 | 是 | — |
  | `scratch` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 finish（主要调用 `get`、`Path`、`artifact_info`、`items`；返回 int）
- **主要调用**：`get`、`Path`、`artifact_info`、`items`、`exists`、`read_text`、`count`、`mkdir`、`write_text`、`dumps`、`scrub`、`print`
