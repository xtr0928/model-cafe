# `tests/m7_selfcheck.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/m7_selfcheck.py) · 行数 356 · 类 2 · 函数/方法 12

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/m7_selfcheck.py`
- **语言/类型**：python
- **行数**：356
- **模块用途**：M7 自验（契约六步）。运行：python3 tests/m7_selfcheck.py [--clean]

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7 自验（契约六步）。运行：python3 tests/m7_selfcheck.py [--clean]

数据写 tests/probes/logs/m7/data/（只有 --clean 才清空）；报告写
tests/probes/logs/m7/selfcheck.json。不碰 m2..m6 的证据目录。
```
</details>

## 依赖导入

`__future__`、`argparse`、`hashlib`、`json`、`os`、`re`、`shutil`、`sys`、`time`、`pathlib`、`types`、`core.errors`、`core.events`、`providers`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 21 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 22 |
| `LOG_ROOT` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm7'` | 35 |
| `REPORT_PATH` | — | `LOG_ROOT / 'selfcheck.json'` | 36 |
| `DATA_ROOT` | — | `LOG_ROOT / 'data'` | 37 |
| `REAL_PROFILES` | — | `PLATFORM_DIR / 'profiles'` | 38 |
| `PUBLIC_BINDING` | — | `ROOT / 'examples' / 'platform.toml'` | 39 |
| `SECRET_PATTERNS` | — | `(re.compile('sk-[A-Za-z0-9_\\\\-]{8,}'), re.compile('(?i)\\\\bBearer\\\\s+[A-Za-z0-9\\\\-._~+/]{8…` | 41 |

## 类与继承

<a id="cls-0"></a>
### `step3.<locals>.QuotaTurn`

- **定义位置**：`tests/m7_selfcheck.py:142`（[查看源码](../../../../tests/m7_selfcheck.py#L142)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/m7_selfcheck.py`](m7_selfcheck.py.md)
- **作用**：类 `step3.<locals>.QuotaTurn`
- **类属性/常量**：`status` = `'failed'`、`text` = `''`、`usage` = `None`、`error` = `{'category': 'usage_limit', 'message': '额度耗尽', 'details': {}`
- **方法**：无


<a id="cls-1"></a>
### `step3.<locals>.Quota`

- **定义位置**：`tests/m7_selfcheck.py:146`（[查看源码](../../../../tests/m7_selfcheck.py#L146)）
- **继承自**：`wiring.FakeSession`（[FakeSession](probes/gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/m7_selfcheck.py`](m7_selfcheck.py.md)
- **作用**：类 `step3.<locals>.Quota`
- **方法**（1）：`prompt`


## 函数与方法

<a id="fn-0"></a>
### `sha256`

- **定义**：`def sha256(path)`
- **定义位置**：`tests/m7_selfcheck.py:48`（[查看源码](../../../../tests/m7_selfcheck.py#L48)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sha256()`
- **作用**：函数 sha256（主要调用 `sha256`、`Path`；返回 sha256()）
- **主要调用**：`sha256`、`Path`


<a id="fn-1"></a>
### `fresh`

- **定义**：`def fresh(step)`
- **定义位置**：`tests/m7_selfcheck.py:52`（[查看源码](../../../../tests/m7_selfcheck.py#L52)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `step` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 d`
- **作用**：函数 fresh（主要调用 `exists`、`rmtree`、`mkdir`；返回 变量 d）
- **主要调用**：`exists`、`rmtree`、`mkdir`


<a id="fn-2"></a>
### `full_evidence`

- **定义**：`def full_evidence()`
- **定义位置**：`tests/m7_selfcheck.py:60`（[查看源码](../../../../tests/m7_selfcheck.py#L60)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 full evidence（返回 dict）


<a id="fn-3"></a>
### `step1`

- **定义**：`def step1()`
- **定义位置**：`tests/m7_selfcheck.py:74`（[查看源码](../../../../tests/m7_selfcheck.py#L74)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step1（主要调用 `fresh`、`copyfile`、`dumps`、`SimpleNamespace`；返回 tuple）
- **主要调用**：`fresh`、`copyfile`、`dumps`、`SimpleNamespace`、`evaluate`、`str`、`startswith`、`join`、`list`、`any`


<a id="fn-4"></a>
### `step2`

- **定义**：`def step2()`
- **定义位置**：`tests/m7_selfcheck.py:104`（[查看源码](../../../../tests/m7_selfcheck.py#L104)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step2（主要调用 `full_evidence`、`judge`、`pop`、`update`；返回 tuple）
- **主要调用**：`full_evidence`、`judge`、`pop`、`update`


<a id="fn-5"></a>
### `step3`

- **定义**：`def step3()`
- **定义位置**：`tests/m7_selfcheck.py:131`（[查看源码](../../../../tests/m7_selfcheck.py#L131)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step3（主要调用 `fresh`、`copyfile`、`sha256`、`WiringTestBase`；返回 tuple）
- **主要调用**：`fresh`、`copyfile`、`sha256`、`WiringTestBase`、`setUp`、`_patch`、`run_workflow`、`str`、`events`、`only_run_id`、`bool`、`len`


<a id="fn-6"></a>
### `step3.<locals>.Quota.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/m7_selfcheck.py:147`（[查看源码](../../../../tests/m7_selfcheck.py#L147)）
- **种类与所属**：方法，属于类 `step3.<locals>.Quota`（[step3.<locals>.Quota](m7_selfcheck.py.md#cls-1)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `QuotaTurn()`
- **作用**：方法 prompt（主要调用 `QuotaTurn`；返回 QuotaTurn()）
- **主要调用**：`QuotaTurn`


<a id="fn-7"></a>
### `step4`

- **定义**：`def step4()`
- **定义位置**：`tests/m7_selfcheck.py:182`（[查看源码](../../../../tests/m7_selfcheck.py#L182)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step4（主要调用 `fresh`、`copyfile`、`EventStore`、`str`；返回 tuple）
- **主要调用**：`fresh`、`copyfile`、`EventStore`、`str`、`ControlPlane`、`read_text`、`replace`、`RevisionReader`、`propose`、`get`、`sha256`、`dict`


<a id="fn-8"></a>
### `step5`

- **定义**：`def step5()`
- **定义位置**：`tests/m7_selfcheck.py:249`（[查看源码](../../../../tests/m7_selfcheck.py#L249)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step5（主要调用 `E`、`aggregate`、`len`、`get`；返回 tuple）
- **主要调用**：`E`、`aggregate`、`len`、`get`


<a id="fn-9"></a>
### `step5.<locals>.E`

- **定义**：`def E(etype, att, payload)`
- **定义位置**：`tests/m7_selfcheck.py:250`（[查看源码](../../../../tests/m7_selfcheck.py#L250)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `etype` | — | — | 位置参数 | 是 | — |
  | `att` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 E（返回 dict）


<a id="fn-10"></a>
### `step6`

- **定义**：`def step6()`
- **定义位置**：`tests/m7_selfcheck.py:283`（[查看源码](../../../../tests/m7_selfcheck.py#L283)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step6（主要调用 `joinpath`、`is_file`、`read_bytes`、`search`；返回 tuple）
- **主要调用**：`joinpath`、`is_file`、`read_bytes`、`search`、`append`、`str`、`list`、`rglob`、`loads`、`read_text`、`isinstance`、`get`


<a id="fn-11"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`tests/m7_selfcheck.py:316`（[查看源码](../../../../tests/m7_selfcheck.py#L316)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `ArgumentParser`、`add_argument`、`parse_args`、`exists`；返回 int）
- **主要调用**：`ArgumentParser`、`add_argument`、`parse_args`、`exists`、`rmtree`、`mkdir`、`time`、`fn`、`type`、`append`、`bool`、`round`
