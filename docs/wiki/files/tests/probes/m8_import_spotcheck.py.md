# `tests/probes/m8_import_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m8_import_spotcheck.py) · 行数 362 · 类 1 · 函数/方法 13

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m8_import_spotcheck.py`
- **语言/类型**：python
- **行数**：362
- **模块用途**：M8-T2 独立抽查（主会话自写）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M8-T2 独立抽查（主会话自写）。

事实清单：
  A 报告六块与校验结论
  B 角色三态（通过／补偿／拒绝）——含版本过高、缺 forms、resume 不满足
  C 推荐只来自已过闸的 provider；没有就明说
  D 绑定 diff 只算不写；缺文件不抛；坏文本要抛
  E 单文件 flow.platform.toml 可读；读不动的字段进 notes
  F 事件与密钥卫生
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 25 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M8I_SPOT_PLATFORM') or ROOT / 'platform')` | 26 |

## 类与继承

<a id="cls-0"></a>
### `Env`

- **定义位置**：`tests/probes/m8_import_spotcheck.py:47`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L47)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/probes/m8_import_spotcheck.py`](m8_import_spotcheck.py.md)
- **作用**：类 `Env`
- **方法**（4）：`__init__`、`edit_kimi`、`add_provider`、`cleanup`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:33`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L33)）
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
### `sha`

- **定义**：`def sha(path)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:43`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sha256()`
- **作用**：函数 sha（主要调用 `sha256`、`Path`；返回 sha256()）
- **主要调用**：`sha256`、`Path`


<a id="fn-2"></a>
### `Env.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:48`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L48)）
- **种类与所属**：方法，属于类 `Env`（[Env](m8_import_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Env` 实例
- **主要调用**：`Path`、`mkdtemp`、`export_package`、`copytree`、`glob`、`unlink`


<a id="fn-3"></a>
### `Env.edit_kimi`

- **定义**：`def edit_kimi(self, fn)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:61`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L61)）
- **种类与所属**：方法，属于类 `Env`（[Env](m8_import_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fn` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 edit kimi（主要调用 `loads`、`read_text`、`fn`、`write_text`）
- **主要调用**：`loads`、`read_text`、`fn`、`write_text`、`dumps`


<a id="fn-4"></a>
### `Env.add_provider`

- **定义**：`def add_provider(self, name, *, ok = True)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:67`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L67)）
- **种类与所属**：方法，属于类 `Env`（[Env](m8_import_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `ok` | — | `True` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 add provider（主要调用 `mkdir`、`bool`、`dumps`）
- **主要调用**：`mkdir`、`bool`、`dumps`


<a id="fn-5"></a>
### `Env.cleanup`

- **定义**：`def cleanup(self)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:75`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L75)）
- **种类与所属**：方法，属于类 `Env`（[Env](m8_import_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 cleanup（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-6"></a>
### `part_a`

- **定义**：`def part_a(env)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:79`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L79)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part a（主要调用 `print`、`build_report`、`check`、`all`）
- **主要调用**：`print`、`build_report`、`check`、`all`、`get`


<a id="fn-7"></a>
### `part_b`

- **定义**：`def part_b(env)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:94`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L94)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part b（主要调用 `print`、`build_report`、`check`、`bool`）
- **主要调用**：`print`、`build_report`、`check`、`bool`、`get`、`Env`、`edit_kimi`、`cleanup`、`loads`、`dumps`、`write_manifest`、`str`


<a id="fn-8"></a>
### `part_c`

- **定义**：`def part_c(env)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:158`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L158)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part c（主要调用 `print`、`Env`、`add_provider`、`build_report`）
- **主要调用**：`print`、`Env`、`add_provider`、`build_report`、`check`、`all`、`get`、`values`、`any`、`cleanup`


<a id="fn-9"></a>
### `part_d`

- **定义**：`def part_d(env)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:198`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L198)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part d（主要调用 `print`、`Env`、`add_provider`、`write_text`）
- **主要调用**：`print`、`Env`、`add_provider`、`write_text`、`sha`、`stat`、`build_report`、`str`、`check`、`bool`、`get`、`load_binding`


<a id="fn-10"></a>
### `part_e`

- **定义**：`def part_e(env)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:249`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L249)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part e（主要调用 `print`、`write_text`、`build_report`、`check`）
- **主要调用**：`print`、`write_text`、`build_report`、`check`、`any`、`len`、`render_text`、`dumps`


<a id="fn-11"></a>
### `part_f`

- **定义**：`def part_f(env)`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:274`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L274)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `env` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part f（主要调用 `print`、`EventStore`、`str`、`build_report`）
- **主要调用**：`print`、`EventStore`、`str`、`build_report`、`read`、`check`、`len`、`get`、`isinstance`、`close`、`Env`、`edit_kimi`


<a id="fn-12"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m8_import_spotcheck.py:339`（[查看源码](../../../../../tests/probes/m8_import_spotcheck.py#L339)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `Env`、`fn`、`check`、`type`；返回 int）
- **主要调用**：`Env`、`fn`、`check`、`type`、`cleanup`、`print`、`len`
