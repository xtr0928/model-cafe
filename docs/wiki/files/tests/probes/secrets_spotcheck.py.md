# `tests/probes/secrets_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/secrets_spotcheck.py) · 行数 129 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/secrets_spotcheck.py`
- **语言/类型**：python
- **行数**：129
- **模块用途**：core.secrets 独立抽查：来源顺序、文件解析、MiniMax Code 窄解析、不打印值。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
core.secrets 独立抽查：来源顺序、文件解析、MiniMax Code 窄解析、不打印值。
```
</details>

## 依赖导入

`__future__`、`os`、`shutil`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(os.environ.get('CAFE_SEC_SPOT_ROOT') or Path(__file__).resolve().parent.parent.paren…` | 12 |
| `YAML` | — | `'\\ncustom_provider:\\n  deepseek:\\n    name: DeepSeek\\n    options:\\n      baseURL: https:…` | 29 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/secrets_spotcheck.py:19`（[查看源码](../../../../../tests/probes/secrets_spotcheck.py#L19)）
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
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/secrets_spotcheck.py:42`（[查看源码](../../../../../tests/probes/secrets_spotcheck.py#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `Path`、`mkdtemp`、`write_text`、`check`；返回 int）
- **主要调用**：`Path`、`mkdtemp`、`write_text`、`check`、`all`、`callable`、`getattr`、`resolve_secret`、`str`、`dict`、`apply_secrets_to_env`、`get`
