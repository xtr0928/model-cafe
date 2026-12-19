# `tests/probes/m7_probe_run.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_probe_run.py) · 行数 65 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_probe_run.py`
- **语言/类型**：python
- **行数**：65
- **模块用途**：M7-T2 探针实跑（主会话安排；M4 的真实自验收官后执行）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T2 探针实跑（主会话安排；M4 的真实自验收官后执行）。

用 platform/profiles 下的 harness 档案起一次真实 Kimi 会话，收集四道闸证据，
落到 tests/probes/logs/m7/。**不写 platform/profiles/providers/**
（write_profile 保持默认的 False），所以不会影响任何已验收的体检行为。

运行：python3 tests/probes/m7_probe_run.py
退出码：0 跑完（不论过没过闸）；1 探针本身抛错。
```
</details>

## 依赖导入

`json`、`os`、`re`、`sys`、`tempfile`、`providers.probe`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 19 |
| `SECRET_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}')` | 24 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `safe`

- **定义**：`def safe(text)`
- **定义位置**：`tests/probes/m7_probe_run.py:27`（[查看源码](../../../../../tests/probes/m7_probe_run.py#L27)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sub()`
- **作用**：打印前把密钥样式换成 ***。
- **主要调用**：`sub`、`str`

<details><summary>docstring / 说明原文</summary>

```text
打印前把密钥样式换成 ***。
```
</details>


<a id="fn-1"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_probe_run.py:32`（[查看源码](../../../../../tests/probes/m7_probe_run.py#L32)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `mkdtemp`、`join`、`probe`、`print`；返回 int）
- **主要调用**：`mkdtemp`、`join`、`probe`、`print`、`type`、`safe`、`get`、`dumps`
