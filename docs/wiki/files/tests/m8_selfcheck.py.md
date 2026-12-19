# `tests/m8_selfcheck.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/m8_selfcheck.py) · 行数 365 · 类 2 · 函数/方法 17

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/m8_selfcheck.py`
- **语言/类型**：python
- **行数**：365
- **模块用途**：M8 自验（契约第 7 节）：导出、导入报告、推荐、绑定 diff、试跑、跨机器模拟。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M8 自验（契约第 7 节）：导出、导入报告、推荐、绑定 diff、试跑、跨机器模拟。

运行：python3 tests/m8_selfcheck.py [--clean]
数据写 tests/probes/logs/m8/data/（只有 --clean 才清空）；报告写同目录上一级 selfcheck.json。
不碰 tests/probes/logs/m2..m7 的任何东西。
```
</details>

## 依赖导入

`__future__`、`argparse`、`hashlib`、`json`、`os`、`re`、`shutil`、`sys`、`time`、`pathlib`、`flowpkg`、`core.events`、`share.export`、`share.import_report`、`share.trial`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 21 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 22 |
| `SRC_PKG` | — | `ROOT / 'examples' / 'flow-packages' / 'plan-review-fix'` | 32 |
| `BINDING` | — | `ROOT / 'examples' / 'platform.toml'` | 33 |
| `PROFILES` | — | `PLATFORM_DIR / 'profiles'` | 34 |
| `LOG_ROOT` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm8'` | 36 |
| `REPORT_PATH` | — | `LOG_ROOT / 'selfcheck.json'` | 37 |
| `DATA_ROOT` | — | `LOG_ROOT / 'data'` | 38 |
| `SECRET_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}')` | 39 |
| `ABS_RE` | — | `re.compile('(/Users/\|/home/\|/tmp/\|/private/var/)')` | 40 |
| `QODER_TRIAL_BINDING` | — | `'schema = 1\\n[defaults]\\ntimeout_s = 600\\nmax_steps = 60\\nworktree_root = "~/.platform/wo…` | 226 |

## 类与继承

<a id="cls-0"></a>
### `Ctx`

- **定义位置**：`tests/m8_selfcheck.py:61`（[查看源码](../../../../tests/m8_selfcheck.py#L61)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/m8_selfcheck.py`](m8_selfcheck.py.md)
- **作用**：类 `Ctx`
- **方法**（3）：`__init__`、`record`、`step`


<a id="cls-1"></a>
### `_Step`

- **定义位置**：`tests/m8_selfcheck.py:76`（[查看源码](../../../../tests/m8_selfcheck.py#L76)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/m8_selfcheck.py`](m8_selfcheck.py.md)
- **作用**：类 `_Step`
- **方法**（3）：`__init__`、`__enter__`、`__exit__`


## 函数与方法

<a id="fn-0"></a>
### `sha256`

- **定义**：`def sha256(path)`
- **定义位置**：`tests/m8_selfcheck.py:43`（[查看源码](../../../../tests/m8_selfcheck.py#L43)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sha256()`
- **作用**：函数 sha256（主要调用 `sha256`、`Path`；返回 sha256()）
- **主要调用**：`sha256`、`Path`


<a id="fn-1"></a>
### `scan_outputs`

- **定义**：`def scan_outputs(root)`
- **定义位置**：`tests/m8_selfcheck.py:47`（[查看源码](../../../../tests/m8_selfcheck.py#L47)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 hits`
- **作用**：扫描 outputs（主要调用 `Path`、`is_file`、`read_text`、`search`；返回 变量 hits）
- **主要调用**：`Path`、`is_file`、`read_text`、`search`、`append`、`str`


<a id="fn-2"></a>
### `Ctx.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/m8_selfcheck.py:62`（[查看源码](../../../../tests/m8_selfcheck.py#L62)）
- **种类与所属**：方法，属于类 `Ctx`（[Ctx](m8_selfcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Ctx` 实例


<a id="fn-3"></a>
### `Ctx.record`

- **定义**：`def record(self, step, name, ok, details, started)`
- **定义位置**：`tests/m8_selfcheck.py:66`（[查看源码](../../../../tests/m8_selfcheck.py#L66)）
- **种类与所属**：方法，属于类 `Ctx`（[Ctx](m8_selfcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `step` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `ok` | — | — | 位置参数 | 是 | — |
  | `details` | — | — | 位置参数 | 是 | — |
  | `started` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 record（主要调用 `append`、`bool`、`round`、`time`）
- **主要调用**：`append`、`bool`、`round`、`time`


<a id="fn-4"></a>
### `Ctx.step`

- **定义**：`def step(self, number, name)`
- **定义位置**：`tests/m8_selfcheck.py:72`（[查看源码](../../../../tests/m8_selfcheck.py#L72)）
- **种类与所属**：方法，属于类 `Ctx`（[Ctx](m8_selfcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `number` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `_Step()`
- **作用**：方法 step（主要调用 `_Step`；返回 _Step()）
- **主要调用**：`_Step`


<a id="fn-5"></a>
### `_Step.__init__`

- **定义**：`def __init__(self, ctx, number, name)`
- **定义位置**：`tests/m8_selfcheck.py:77`（[查看源码](../../../../tests/m8_selfcheck.py#L77)）
- **种类与所属**：方法，属于类 `_Step`（[_Step](m8_selfcheck.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `ctx` | — | — | 位置参数 | 是 | — |
  | `number` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_Step` 实例
- **主要调用**：`time`


<a id="fn-6"></a>
### `_Step.__enter__`

- **定义**：`def __enter__(self)`
- **定义位置**：`tests/m8_selfcheck.py:83`（[查看源码](../../../../tests/m8_selfcheck.py#L83)）
- **种类与所属**：方法，属于类 `_Step`（[_Step](m8_selfcheck.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 self`
- **作用**：内部辅助 enter（返回 变量 self）


<a id="fn-7"></a>
### `_Step.__exit__`

- **定义**：`def __exit__(self, exc_type, exc, tb)`
- **定义位置**：`tests/m8_selfcheck.py:86`（[查看源码](../../../../tests/m8_selfcheck.py#L86)）
- **种类与所属**：方法，属于类 `_Step`（[_Step](m8_selfcheck.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `exc_type` | — | — | 位置参数 | 是 | — |
  | `exc` | — | — | 位置参数 | 是 | — |
  | `tb` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：内部辅助 exit（主要调用 `record`；返回 bool）
- **主要调用**：`record`


<a id="fn-8"></a>
### `step1`

- **定义**：`def step1(ctx)`
- **定义位置**：`tests/m8_selfcheck.py:94`（[查看源码](../../../../tests/m8_selfcheck.py#L94)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ctx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 step1（主要调用 `step`、`exists`、`rmtree`、`export_package`）
- **主要调用**：`step`、`exists`、`rmtree`、`export_package`、`validate`、`str`、`getattr`、`load_json`、`get`、`rglob`、`is_file`、`read_text`


<a id="fn-9"></a>
### `step2`

- **定义**：`def step2(ctx)`
- **定义位置**：`tests/m8_selfcheck.py:124`（[查看源码](../../../../tests/m8_selfcheck.py#L124)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ctx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 step2（主要调用 `step`、`build_report`、`str`、`get`）
- **主要调用**：`step`、`build_report`、`str`、`get`、`bool`


<a id="fn-10"></a>
### `step3`

- **定义**：`def step3(ctx)`
- **定义位置**：`tests/m8_selfcheck.py:140`（[查看源码](../../../../tests/m8_selfcheck.py#L140)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ctx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 step3（主要调用 `step`、`exists`、`rmtree`、`mkdir`）
- **主要调用**：`step`、`exists`、`rmtree`、`mkdir`、`loads`、`setdefault`、`dumps`、`build_report`、`str`、`len`、`bool`


<a id="fn-11"></a>
### `step4`

- **定义**：`def step4(ctx)`
- **定义位置**：`tests/m8_selfcheck.py:174`（[查看源码](../../../../tests/m8_selfcheck.py#L174)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ctx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 step4（主要调用 `step`、`exists`、`rmtree`、`mkdir`）
- **主要调用**：`step`、`exists`、`rmtree`、`mkdir`、`copyfile`、`dumps`、`build_report`、`str`、`all`、`get`、`values`


<a id="fn-12"></a>
### `step5`

- **定义**：`def step5(ctx)`
- **定义位置**：`tests/m8_selfcheck.py:212`（[查看源码](../../../../tests/m8_selfcheck.py#L212)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ctx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 step5（主要调用 `step`、`mkdir`、`copyfile`、`sha256`）
- **主要调用**：`step`、`mkdir`、`copyfile`、`sha256`、`build_report`、`str`、`bool`、`get`


<a id="fn-13"></a>
### `_trial_summary`

- **定义**：`def _trial_summary(res)`
- **定义位置**：`tests/m8_selfcheck.py:246`（[查看源码](../../../../tests/m8_selfcheck.py#L246)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `res` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 trial summary（主要调用 `get`；返回 dict）
- **主要调用**：`get`


<a id="fn-14"></a>
### `step6`

- **定义**：`def step6(ctx)`
- **定义位置**：`tests/m8_selfcheck.py:256`（[查看源码](../../../../tests/m8_selfcheck.py#L256)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ctx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 step6（主要调用 `step`、`exists`、`rmtree`、`mkdir`）
- **主要调用**：`step`、`exists`、`rmtree`、`mkdir`、`trial`、`str`、`_trial_summary`、`bool`、`get`、`type`、`write_text`、`EventStore`


<a id="fn-15"></a>
### `step7`

- **定义**：`def step7(ctx)`
- **定义位置**：`tests/m8_selfcheck.py:299`（[查看源码](../../../../tests/m8_selfcheck.py#L299)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ctx` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 step7（主要调用 `step`、`exists`、`rmtree`、`mkdir`）
- **主要调用**：`step`、`exists`、`rmtree`、`mkdir`、`copyfile`、`build_report`、`str`、`all`、`values`、`loads`、`setdefault`、`dumps`


<a id="fn-16"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`tests/m8_selfcheck.py:332`（[查看源码](../../../../tests/m8_selfcheck.py#L332)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `ArgumentParser`、`add_argument`、`parse_args`、`exists`；返回 int）
- **主要调用**：`ArgumentParser`、`add_argument`、`parse_args`、`exists`、`rmtree`、`mkdir`、`Ctx`、`fn`、`scan_outputs`、`strftime`、`all`、`len`
