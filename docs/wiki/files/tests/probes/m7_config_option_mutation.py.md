# `tests/probes/m7_config_option_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_config_option_mutation.py) · 行数 174 · 类 0 · 函数/方法 15

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_config_option_mutation.py`
- **语言/类型**：python
- **行数**：174
- **模块用途**：M7 配置项证据抽查的变异测试（主会话）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7 配置项证据抽查的变异测试（主会话）。

做法：把证据文件拷成副本，在副本上做一种变异，用独立进程重跑
tests/probes/m7_config_option_spotcheck.py，判定「抓住」＝退出码非零
**且** stdout 里有以「不过」开头的行（只留非零退出码不算抓住）。

每种变异各自一个进程，不叠加。原始证据文件一个字节都不改，
跑完核对 sha256。

运行：python3 tests/probes/m7_config_option_mutation.py
```
</details>

## 依赖导入

`copy`、`hashlib`、`json`、`os`、`subprocess`、`sys`、`tempfile`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 23 |
| `EVIDENCE` | — | `os.path.join(ROOT, 'tests', 'probes', 'logs', 'm7', 'kimi-config-option-probe.json')` | 24 |
| `SPOTCHECK` | — | `os.path.join(ROOT, 'tests', 'probes', 'm7_config_option_spotcheck.py')` | 25 |
| `MUTATIONS` | — | `[('M01 初始模型当前值改成 kimi-k2', m01), ('M02 清单里塞进 kimi-k2', m02), ('M03 形状 C 改成成功', m03), ('M0…` | 102 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `find`

- **定义**：`def find(doc, label)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:28`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L28)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |
  | `label` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 item`
- **作用**：函数 find（主要调用 `get`、`isinstance`、`KeyError`；返回 变量 item）
- **主要调用**：`get`、`isinstance`、`KeyError`
- **可能抛出**：`KeyError`


<a id="fn-1"></a>
### `m01`

- **定义**：`def m01(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:35`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L35)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m01


<a id="fn-2"></a>
### `m02`

- **定义**：`def m02(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:39`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L39)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m02（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-3"></a>
### `m03`

- **定义**：`def m03(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:43`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m03（主要调用 `find`、`pop`、`get`）
- **主要调用**：`find`、`pop`、`get`


<a id="fn-4"></a>
### `m04`

- **定义**：`def m04(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:50`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L50)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m04（主要调用 `find`）
- **主要调用**：`find`


<a id="fn-5"></a>
### `m05`

- **定义**：`def m05(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:54`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L54)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m05（主要调用 `get`、`pop`）
- **主要调用**：`get`、`pop`


<a id="fn-6"></a>
### `m06`

- **定义**：`def m06(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:62`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L62)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m06（主要调用 `get`、`dumps`、`replace`）
- **主要调用**：`get`、`dumps`、`replace`


<a id="fn-7"></a>
### `m07`

- **定义**：`def m07(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:71`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L71)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m07（主要调用 `find`、`pop`）
- **主要调用**：`find`、`pop`


<a id="fn-8"></a>
### `m08`

- **定义**：`def m08(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:77`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L77)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m08


<a id="fn-9"></a>
### `m09`

- **定义**：`def m09(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:81`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L81)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m09


<a id="fn-10"></a>
### `m10`

- **定义**：`def m10(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:85`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L85)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m10（主要调用 `find`、`pop`）
- **主要调用**：`find`、`pop`


<a id="fn-11"></a>
### `m11`

- **定义**：`def m11(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:92`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L92)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m11


<a id="fn-12"></a>
### `m12`

- **定义**：`def m12(doc)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:96`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L96)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 m12（主要调用 `find`、`dumps`、`get`、`replace`）
- **主要调用**：`find`、`dumps`、`get`、`replace`


<a id="fn-13"></a>
### `sha256`

- **定义**：`def sha256(path)`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:118`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L118)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sha256()`
- **作用**：函数 sha256（主要调用 `open`、`sha256`、`read`；返回 sha256()）
- **主要调用**：`open`、`sha256`、`read`


<a id="fn-14"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_config_option_mutation.py:123`（[查看源码](../../../../../tests/probes/m7_config_option_mutation.py#L123)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `open`、`read`、`sha256`、`deepcopy`；返回 int）
- **主要调用**：`open`、`read`、`sha256`、`deepcopy`、`loads`、`mutate`、`print`、`type`、`append`、`NamedTemporaryFile`、`dump`、`close`
