# `tests/probes/m7_switch_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m7_switch_spotcheck.py) · 行数 328 · 类 2 · 函数/方法 11

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m7_switch_spotcheck.py`
- **语言/类型**：python
- **行数**：328
- **模块用途**：M7-T3 独立抽查（主会话自写，不看子代理的测试与报告）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7-T3 独立抽查（主会话自写，不看子代理的测试与报告）。

核查「切换只提议、不自己写盘」与「额度耗尽只留痕、不自动换」：
  K 纯函数：plan_switch 的边界
  L 留痕：record_switch 的事件形状
  M 工头：额度耗尽只落 provider.exhausted，不重试、不换、不改绑定
  N CLI：四个子命令的读写边界与密钥卫生
  O 事件封闭：只有三个 provider 事件

运行：python3 tests/probes/m7_switch_spotcheck.py
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 26 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M7_SPOT_PLATFORM') or ROOT / 'platform')` | 27 |
| `PROVIDER_EVENTS` | — | `{'provider.gate.checked', 'provider.exhausted', 'provider.switched'}` | 45 |
| `BINDING` | — | `'schema = 1\\n\\n[defaults]\\ntimeout_s = 900\\nworktree_root = "~/.platform/worktrees"\\n\\n[b…` | 47 |

## 类与继承

<a id="cls-0"></a>
### `part_m.<locals>.QuotaTurn`

- **定义位置**：`tests/probes/m7_switch_spotcheck.py:221`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L221)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/probes/m7_switch_spotcheck.py`](m7_switch_spotcheck.py.md)
- **作用**：类 `part_m.<locals>.QuotaTurn`
- **类属性/常量**：`status` = `'failed'`、`text` = `''`、`usage` = `None`、`error` = `{'category': 'usage_limit', 'message': '月度额度用完', 'details': `
- **方法**：无


<a id="cls-1"></a>
### `part_m.<locals>.Quota`

- **定义位置**：`tests/probes/m7_switch_spotcheck.py:227`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L227)）
- **继承自**：`wiring.FakeSession`（[FakeSession](gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/probes/m7_switch_spotcheck.py`](m7_switch_spotcheck.py.md)
- **作用**：类 `part_m.<locals>.Quota`
- **方法**（1）：`prompt`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:35`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L35)）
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
### `write_profile`

- **定义**：`def write_profile(profiles_dir, harness, provider, *, gates = ('tool_calls', 'streaming', 'context_params', 'min_e2e'), evidence = None)`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:65`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L65)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profiles_dir` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `gates` | — | `('tool_calls', 'streaming', 'context_params', 'min_e2e')` | 仅关键字参数 | 否 | — |
  | `evidence` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：写入 profile（主要调用 `Path`、`mkdir`、`get`、`write_text`；返回 变量 path）
- **主要调用**：`Path`、`mkdir`、`get`、`write_text`、`dumps`


<a id="fn-2"></a>
### `sha`

- **定义**：`def sha(path)`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:84`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L84)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sha256()`
- **作用**：函数 sha（主要调用 `sha256`、`Path`；返回 sha256()）
- **主要调用**：`sha256`、`Path`


<a id="fn-3"></a>
### `part_k`

- **定义**：`def part_k()`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:88`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L88)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part k（主要调用 `print`、`Path`、`mkdtemp`、`write_text`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`write_text`、`write_profile`、`read_bytes`、`sha`、`stat`、`plan_switch`、`str`、`check`、`set`


<a id="fn-4"></a>
### `_ensure_file`

- **定义**：`def _ensure_file(path, text)`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:173`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L173)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：内部辅助 ensure file（主要调用 `Path`、`mkdir`、`write_text`；返回 变量 path）
- **主要调用**：`Path`、`mkdir`、`write_text`


<a id="fn-5"></a>
### `part_l`

- **定义**：`def part_l()`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:180`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L180)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part l（主要调用 `print`、`Path`、`mkdtemp`、`EventStore`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`EventStore`、`str`、`record_switch`、`check`、`set`、`sorted`、`read`、`len`、`bool`


<a id="fn-6"></a>
### `part_m`

- **定义**：`def part_m()`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:215`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L215)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part m（主要调用 `print`、`WiringTestBase`、`setUp`、`_Bind`）
- **主要调用**：`print`、`WiringTestBase`、`setUp`、`_Bind`、`_patch`、`run_workflow`、`events`、`only_run_id`、`check`、`len`、`all`、`get`


<a id="fn-7"></a>
### `part_m.<locals>.Quota.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:228`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L228)）
- **种类与所属**：方法，属于类 `part_m.<locals>.Quota`（[part_m.<locals>.Quota](m7_switch_spotcheck.py.md#cls-1)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `QuotaTurn()`
- **作用**：方法 prompt（主要调用 `QuotaTurn`；返回 QuotaTurn()）
- **主要调用**：`QuotaTurn`


<a id="fn-8"></a>
### `part_n`

- **定义**：`def part_n()`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:270`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L270)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part n（主要调用 `print`、`Path`、`mkdtemp`、`write_text`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`write_text`、`write_profile`、`sha`、`run`、`str`、`check`、`rmtree`


<a id="fn-9"></a>
### `part_n.<locals>.run`

- **定义**：`def run(args)`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:283`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L283)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `run()`
- **作用**：函数 run（主要调用 `dict`、`run`、`str`；返回 run()）
- **主要调用**：`dict`、`run`、`str`


<a id="fn-10"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m7_switch_spotcheck.py:311`（[查看源码](../../../../../tests/probes/m7_switch_spotcheck.py#L311)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `part_k`、`part_l`、`part_m`、`part_n`；返回 int）
- **主要调用**：`part_k`、`part_l`、`part_m`、`part_n`、`print`、`len`
