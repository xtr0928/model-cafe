# `tests/probes/preflight_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/preflight_spotcheck.py) · 行数 166 · 类 1 · 函数/方法 4

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/preflight_spotcheck.py`
- **语言/类型**：python
- **行数**：166
- **模块用途**：本机绑定与体检的独立抽查（不采信子代理自己的测试）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
本机绑定与体检的独立抽查（不采信子代理自己的测试）。
```
</details>

## 依赖导入

`json`、`os`、`sys`、`tempfile`、`core.errors`、`runner.binding`、`runner.preflight`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 8 |
| `PROFILES` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 15 |
| `problems` | — | `[]` | 16 |
| `tmp` | — | `tempfile.mkdtemp(prefix='cafe-preflight-')` | 42 |
| `bpath` | — | `write_binding(tmp)` | 43 |
| `binding` | — | `load_binding(bpath)` | 44 |
| `flow_ok` | — | `FakeFlow({'writer': ('prompt',), 'reviewer': ('prompt', 'forms')})` | 47 |
| `rep` | — | `preflight(flow_ok, binding, profiles_dir=PROFILES)` | 48 |
| `STRICT` | — | `strict_profiles()` | 71 |
| `flow_ro` | — | `FakeFlow({'writer': ('prompt',), 'reviewer': ('prompt', 'forms', 'readonly')})` | 72 |
| `raised` | — | `None` | 73 |
| `rep3` | — | `preflight(flow_ro, binding, profiles_dir=STRICT, allow_unverified=True)` | 83 |
| `rep3c` | — | `preflight(flow_ro, binding, profiles_dir=PROFILES)` | 88 |
| `flow_unbound` | — | `FakeFlow({'writer': ('prompt',), 'ghost': ('prompt',)})` | 105 |
| `hit` | — | `None` | 106 |
| `bpath6` | — | `write_binding(tmp, roles={'writer': 'nosuchharness'})` | 114 |
| `b6` | — | `load_binding(bpath6)` | 115 |
| `hit` | — | `None` | 116 |
| `fake_profiles` | — | `os.path.join(tmp, 'profiles')` | 124 |
| `hit` | — | `None` | 131 |
| `bpath8` | — | `write_binding(tmp, extra_env=['KIMI_API_KEY = "sk-abcdef1234567890"'])` | 139 |
| `hit` | — | `None` | 140 |
| `expected_caps` | — | `{'prompt': 'contract_tested', 'forms': 'contract_tested', 'usage': 'contract_tested', 're…` | 150 |

## 类与继承

<a id="cls-0"></a>
### `FakeFlow`

- **定义位置**：`tests/probes/preflight_spotcheck.py:24`（[查看源码](../../../../../tests/probes/preflight_spotcheck.py#L24)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/probes/preflight_spotcheck.py`](preflight_spotcheck.py.md)
- **作用**：类 `FakeFlow`
- **方法**（1）：`__init__`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(cond, msg)`
- **定义位置**：`tests/probes/preflight_spotcheck.py:19`（[查看源码](../../../../../tests/probes/preflight_spotcheck.py#L19)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cond` | — | — | 位置参数 | 是 | — |
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-1"></a>
### `FakeFlow.__init__`

- **定义**：`def __init__(self, roles)`
- **定义位置**：`tests/probes/preflight_spotcheck.py:25`（[查看源码](../../../../../tests/probes/preflight_spotcheck.py#L25)）
- **种类与所属**：方法，属于类 `FakeFlow`（[FakeFlow](preflight_spotcheck.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `roles` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeFlow` 实例


<a id="fn-2"></a>
### `write_binding`

- **定义**：`def write_binding(dirpath, extra_env = None, roles = None)`
- **定义位置**：`tests/probes/preflight_spotcheck.py:29`（[查看源码](../../../../../tests/probes/preflight_spotcheck.py#L29)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `dirpath` | — | — | 位置参数 | 是 | — |
  | `extra_env` | — | `None` | 位置参数 | 否 | — |
  | `roles` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：写入 binding（主要调用 `join`、`open`、`write`；返回 变量 path）
- **主要调用**：`join`、`open`、`write`


<a id="fn-3"></a>
### `strict_profiles`

- **定义**：`def strict_profiles()`
- **定义位置**：`tests/probes/preflight_spotcheck.py:56`（[查看源码](../../../../../tests/probes/preflight_spotcheck.py#L56)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `join()`
- **作用**：函数 strict profiles（主要调用 `mkdtemp`、`copytree`、`join`、`load`；返回 join()）
- **主要调用**：`mkdtemp`、`copytree`、`join`、`load`、`open`、`dict`、`get`、`update`、`setdefault`、`dump`
