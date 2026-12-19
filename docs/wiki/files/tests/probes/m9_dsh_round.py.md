# `tests/probes/m9_dsh_round.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_dsh_round.py) · 行数 138 · 类 0 · 函数/方法 3

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_dsh_round.py`
- **语言/类型**：python
- **行数**：138
- **模块用途**：DSH 真实一轮探针：headless 只读一轮 + --patch 注入 MCP 提交产物。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
DSH 真实一轮探针：headless 只读一轮 + --patch 注入 MCP 提交产物。

密钥来源由 core.secrets 解析（环境变量 -> 专用密钥文件 -> MiniMax Code 配置），
只放进子进程环境，不打印、不写盘。
证据：tests/probes/logs/m9/dsh-round.json（不含密钥）。
运行：python3 tests/probes/m9_dsh_round.py
退出码：0 跑完（不论成败）；1 脚本自身抛错或没有密钥来源。
```
</details>

## 依赖导入

`hashlib`、`json`、`os`、`sys`、`tempfile`、`time`、`pathlib`、`core.secrets`、`host.dsh`、`providers.probe`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 19 |
| `OUT_DIR` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm9'` | 33 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `artifact_info`

- **定义**：`def artifact_info(path)`
- **定义位置**：`tests/probes/m9_dsh_round.py:36`（[查看源码](../../../../../tests/probes/m9_dsh_round.py#L36)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 artifact info（主要调用 `Path`、`is_file`、`read_bytes`、`len`；返回 dict）
- **主要调用**：`Path`、`is_file`、`read_bytes`、`len`、`sha256`


<a id="fn-1"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_dsh_round.py:44`（[查看源码](../../../../../tests/probes/m9_dsh_round.py#L44)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `finish()`
- **作用**：函数 main（主要调用 `resolve_secret`、`bool`、`key_source_label`、`strftime`；返回 finish()）
- **主要调用**：`resolve_secret`、`bool`、`key_source_label`、`strftime`、`finish`、`apply_secrets_to_env`、`Path`、`mkdtemp`、`mkdir`、`write_text`、`dumps`、`_stage_spec`


<a id="fn-2"></a>
### `finish`

- **定义**：`def finish(report)`
- **定义位置**：`tests/probes/m9_dsh_round.py:116`（[查看源码](../../../../../tests/probes/m9_dsh_round.py#L116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `report` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 finish（主要调用 `mkdir`、`write_text`、`dumps`、`print`；返回 int）
- **主要调用**：`mkdir`、`write_text`、`dumps`、`print`、`get`、`bool`、`str`
