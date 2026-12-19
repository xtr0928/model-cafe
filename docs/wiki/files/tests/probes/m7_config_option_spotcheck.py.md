# `tests/probes/m7_config_option_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_config_option_spotcheck.py) · 行数 150 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_config_option_spotcheck.py`
- **语言/类型**：python
- **行数**：150
- **模块用途**：M7 配置项实测证据的独立抽查（主会话）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7 配置项实测证据的独立抽查（主会话）。

对象：tests/probes/logs/m7/kimi-config-option-probe.json
（脚本 tests/probes/m7_config_option_probe.py 在真实 Kimi 2.10.0 上跑出来的一手证据）

抽查只读证据文件，逐条核对事实；任何一条不成立就打印「不过」行并以退出码 1 收场。
未捕获的异常一律转成「不过」行——只留非零退出码不算抓住。

运行：python3 tests/probes/m7_config_option_spotcheck.py [证据路径]
```
</details>

## 依赖导入

`json`、`os`、`re`、`sys`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 19 |
| `DEFAULT` | — | `os.path.join(ROOT, 'tests', 'probes', 'logs', 'm7', 'kimi-config-option-probe.json')` | 20 |
| `SECRET_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}\|Bearer\\\\s+[A-Za-z0-9._\\\\-]{8,}')` | 22 |
| `FAILED` | — | `[]` | 24 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, ok, detail = '')`
- **定义位置**：`tests/probes/m7_config_option_spotcheck.py:27`（[查看源码](../../../../../tests/probes/m7_config_option_spotcheck.py#L27)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `ok` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `print`、`append`）
- **主要调用**：`print`、`append`


<a id="fn-1"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_config_option_spotcheck.py:38`（[查看源码](../../../../../tests/probes/m7_config_option_spotcheck.py#L38)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `len`、`open`、`loads`、`print`；返回 int）
- **主要调用**：`len`、`open`、`loads`、`print`、`type`、`check`、`isinstance`、`get`、`all`、`startswith`、`items`、`dumps`
