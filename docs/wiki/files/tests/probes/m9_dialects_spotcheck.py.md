# `tests/probes/m9_dialects_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_dialects_spotcheck.py) · 行数 285 · 类 0 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_dialects_spotcheck.py`
- **语言/类型**：python
- **行数**：285
- **模块用途**：M9-T2 独立抽查（主会话自写，不看子代理的测试与报告）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9-T2 独立抽查（主会话自写，不看子代理的测试与报告）。

Qoder CN 与 MCode 的契约事实：
  P 注册与既有 dialect 不被改坏
  Q Qoder：二进制、入口、登录、会话丢失、取消宽限、提问、无 plan 模式
  R MCode：permissionMode 走 config option、三档映射、未知值不瞎猜、exec 门禁
  S 解析与事件封闭：未知 kind 不丢、不新增事件类型
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 20 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M9_SPOT_PLATFORM') or ROOT / 'platform')` | 21 |
| `ALLOWED_EVENT_TYPES` | — | `{'agent.text', 'agent.thought', 'tool.call.started', 'tool.call.completed', 'tool.call.up…` | 39 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m9_dialects_spotcheck.py:28`（[查看源码](../../../../../tests/probes/m9_dialects_spotcheck.py#L28)）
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
### `part_p`

- **定义**：`def part_p()`
- **定义位置**：`tests/probes/m9_dialects_spotcheck.py:47`（[查看源码](../../../../../tests/probes/m9_dialects_spotcheck.py#L47)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part p（主要调用 `print`、`dialect_names`、`check`、`set`）
- **主要调用**：`print`、`dialect_names`、`check`、`set`、`get_dialect`、`isinstance`、`type`、`tuple`、`sorted`


<a id="fn-2"></a>
### `part_q`

- **定义**：`def part_q()`
- **定义位置**：`tests/probes/m9_dialects_spotcheck.py:79`（[查看源码](../../../../../tests/probes/m9_dialects_spotcheck.py#L79)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part q（主要调用 `print`、`QoderDialect`、`Path`、`mkdtemp`）
- **主要调用**：`print`、`QoderDialect`、`Path`、`mkdtemp`、`mkdir`、`resolve_binary`、`str`、`check`、`chmod`、`endswith`、`launch_argv`、`login_state`


<a id="fn-3"></a>
### `part_r`

- **定义**：`def part_r()`
- **定义位置**：`tests/probes/m9_dialects_spotcheck.py:202`（[查看源码](../../../../../tests/probes/m9_dialects_spotcheck.py#L202)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part r（主要调用 `print`、`MCodeDialect`、`check`、`permission_mode_value`）
- **主要调用**：`print`、`MCodeDialect`、`check`、`permission_mode_value`、`set_config_option_params`、`get`、`set`、`sorted`、`exec_stage_allowed`、`callable`、`getattr`


<a id="fn-4"></a>
### `part_s`

- **定义**：`def part_s()`
- **定义位置**：`tests/probes/m9_dialects_spotcheck.py:242`（[查看源码](../../../../../tests/probes/m9_dialects_spotcheck.py#L242)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part s（主要调用 `print`、`get_dialect`、`parse_update`、`get`）
- **主要调用**：`print`、`get_dialect`、`parse_update`、`get`、`isinstance`、`check`、`len`、`all`、`any`


<a id="fn-5"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_dialects_spotcheck.py:268`（[查看源码](../../../../../tests/probes/m9_dialects_spotcheck.py#L268)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `part_p`、`part_q`、`part_r`、`part_s`；返回 int）
- **主要调用**：`part_p`、`part_q`、`part_r`、`part_s`、`print`、`len`
