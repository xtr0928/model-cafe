# `tests/probes/m9_dsh_smoke.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m9_dsh_smoke.py) · 行数 72 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m9_dsh_smoke.py`
- **语言/类型**：python
- **行数**：72
- **模块用途**：M9 DSH 真实冒烟（用终端卡私密注入的 DEEPSEEK_API_KEY）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9 DSH 真实冒烟（用终端卡私密注入的 DEEPSEEK_API_KEY）。

只读一轮：dsh --profile headless --json --permission-mode read-only "只回答两个字：可用"
不打印密钥（只打印是否设置）；输出里的 sk- 样式串会被替换成 ***。
证据落 tests/probes/logs/m9/dsh-real-smoke.json（不含密钥）。
```
</details>

## 依赖导入

`json`、`os`、`re`、`sys`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 15 |
| `SECRET_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}')` | 18 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `scrub`

- **定义**：`def scrub(text)`
- **定义位置**：`tests/probes/m9_dsh_smoke.py:21`（[查看源码](../../../../../tests/probes/m9_dsh_smoke.py#L21)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 text | sub()`
- **作用**：函数 scrub（主要调用 `isinstance`、`sub`；返回 变量 text/sub()）
- **主要调用**：`isinstance`、`sub`


<a id="fn-1"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m9_dsh_smoke.py:27`（[查看源码](../../../../../tests/probes/m9_dsh_smoke.py#L27)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `resolve_secret`、`bool`、`key_source_label`、`print`；返回 int）
- **主要调用**：`resolve_secret`、`bool`、`key_source_label`、`print`、`dumps`、`apply_secrets_to_env`、`DshSession`、`str`、`start`、`prompt`、`scrub`、`type`
