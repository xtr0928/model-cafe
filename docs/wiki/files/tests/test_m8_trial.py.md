# `tests/test_m8_trial.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m8_trial.py) · 行数 171 · 类 3 · 函数/方法 11

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m8_trial.py`
- **语言/类型**：python
- **行数**：171
- **模块用途**：M8-T3 试跑的测试（桩会话；真实 Kimi 一轮按额度跳过）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M8-T3 试跑的测试（桩会话；真实 Kimi 一轮按额度跳过）。

运行：python3 tests/test_m8_trial.py
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`unittest`、`pathlib`、`flowpkg`、`test_m4_wiring`、`runner`、`core.errors`、`core.events`、`share.trial`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 19 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 20 |
| `REAL_LOAD_FLOW` | — | `flow_mod.load_flow` | 31 |
| `REAL_LOAD_BINDING` | — | `binding_mod.load_binding` | 32 |
| `SRC_PKG` | — | `ROOT / 'examples' / 'flow-packages' / 'plan-review-fix'` | 38 |
| `BINDING` | — | `ROOT / 'examples' / 'platform.toml'` | 39 |
| `PROFILES` | — | `PLATFORM_DIR / 'profiles'` | 40 |

## 类与继承

<a id="cls-0"></a>
### `TrialCase`

- **定义位置**：`tests/test_m8_trial.py:43`（[查看源码](../../../../tests/test_m8_trial.py#L43)）
- **继承自**：`wiring.WiringTestBase`（[WiringTestBase](test_m4_wiring.py.md#cls-10)）
- **所属文件**：[`tests/test_m8_trial.py`](test_m8_trial.py.md)
- **作用**：类 `TrialCase`
- **方法**（9）：`setUp`、`tearDown`、`make_pkg`、`run_trial`、`test_stub_run_only_readonly_stage_and_event`、`test_no_readonly_node_raises_without_products`、`test_rejected_role_blocks_before_any_harness`、`test_failure_is_classified_with_next_step`、`test_other_project_untouched`


<a id="cls-1"></a>
### `_FailingSession`

- **定义位置**：`tests/test_m8_trial.py:158`（[查看源码](../../../../tests/test_m8_trial.py#L158)）
- **继承自**：`wiring.FakeSession`（[FakeSession](probes/gate_outbox_spotcheck.py.md#cls-1)）
- **所属文件**：[`tests/test_m8_trial.py`](test_m8_trial.py.md)
- **作用**：类 `_FailingSession`
- **方法**（1）：`prompt`


<a id="cls-2"></a>
### `RealTrialCase`

- **定义位置**：`tests/test_m8_trial.py:165`（[查看源码](../../../../tests/test_m8_trial.py#L165)）
- **继承自**：`unittest.TestCase`
- **装饰器**：`@unittest.skipUnless(os.environ.get('CAFE_RUN_REAL_TRIAL') == '1', '真实 Kimi 试跑需要额度；默认跳过')`
- **所属文件**：[`tests/test_m8_trial.py`](test_m8_trial.py.md)
- **作用**：类 `RealTrialCase`
- **方法**（1）：`test_real_trial`


## 函数与方法

<a id="fn-0"></a>
### `TrialCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m8_trial.py:44`（[查看源码](../../../../tests/test_m8_trial.py#L44)）
- **种类与所属**：方法，属于类 `TrialCase`（[TrialCase](test_m8_trial.py.md#cls-0)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：覆盖自 `WiringTestBase.setUp`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `super`、`_patch`、`EventStore`、`str`）
- **主要调用**：`super`、`_patch`、`EventStore`、`str`


<a id="fn-1"></a>
### `TrialCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m8_trial.py:58`（[查看源码](../../../../tests/test_m8_trial.py#L58)）
- **种类与所属**：方法，属于类 `TrialCase`（[TrialCase](test_m8_trial.py.md#cls-0)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：覆盖自 `WiringTestBase.tearDown`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`super`）
- **主要调用**：`close`、`super`


<a id="fn-2"></a>
### `TrialCase.make_pkg`

- **定义**：`def make_pkg(self, *, drop_mustfix = True, drop_readonly = False)`
- **定义位置**：`tests/test_m8_trial.py:65`（[查看源码](../../../../tests/test_m8_trial.py#L65)）
- **种类与所属**：方法，属于类 `TrialCase`（[TrialCase](test_m8_trial.py.md#cls-0)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `drop_mustfix` | — | `True` | 仅关键字参数 | 否 | — |
  | `drop_readonly` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 pkg`
- **作用**：构造 pkg（主要调用 `copytree`、`loads`、`get`、`pop`；返回 变量 pkg）
- **主要调用**：`copytree`、`loads`、`get`、`pop`、`str`、`dumps`、`write_manifest`


<a id="fn-3"></a>
### `TrialCase.run_trial`

- **定义**：`def run_trial(self, pkg, work_root = None)`
- **定义位置**：`tests/test_m8_trial.py:81`（[查看源码](../../../../tests/test_m8_trial.py#L81)）
- **种类与所属**：方法，属于类 `TrialCase`（[TrialCase](test_m8_trial.py.md#cls-0)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `pkg` | — | — | 位置参数 | 是 | — |
  | `work_root` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `trial()`
- **作用**：运行 trial（主要调用 `trial`、`str`；返回 trial()）
- **主要调用**：`trial`、`str`


<a id="fn-4"></a>
### `TrialCase.test_stub_run_only_readonly_stage_and_event`

- **定义**：`def test_stub_run_only_readonly_stage_and_event(self)`
- **定义位置**：`tests/test_m8_trial.py:86`（[查看源码](../../../../tests/test_m8_trial.py#L86)）
- **种类与所属**：方法，属于类 `TrialCase`（[TrialCase](test_m8_trial.py.md#cls-0)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：stub run only readonly stage and event；调用 make_pkg、iterdir、run_trial
- **主要调用**：`make_pkg`、`iterdir`、`run_trial`、`assertTrue`、`assertIsNotNone`、`Path`、`realpath`、`str`、`read`、`assertEqual`、`len`、`assertIn`


<a id="fn-5"></a>
### `TrialCase.test_no_readonly_node_raises_without_products`

- **定义**：`def test_no_readonly_node_raises_without_products(self)`
- **定义位置**：`tests/test_m8_trial.py:111`（[查看源码](../../../../tests/test_m8_trial.py#L111)）
- **种类与所属**：方法，属于类 `TrialCase`（[TrialCase](test_m8_trial.py.md#cls-0)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no readonly node raises without products；调用 make_pkg、assertRaises、run_trial
- **主要调用**：`make_pkg`、`assertRaises`、`run_trial`、`assertEqual`、`len`、`assertFalse`、`exists`


<a id="fn-6"></a>
### `TrialCase.test_rejected_role_blocks_before_any_harness`

- **定义**：`def test_rejected_role_blocks_before_any_harness(self)`
- **定义位置**：`tests/test_m8_trial.py:120`（[查看源码](../../../../tests/test_m8_trial.py#L120)）
- **种类与所属**：方法，属于类 `TrialCase`（[TrialCase](test_m8_trial.py.md#cls-0)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：rejected role blocks before any harness；调用 make_pkg、mkdir、assertRaises
- **主要调用**：`make_pkg`、`mkdir`、`assertRaises`、`trial`、`str`、`assertEqual`、`len`


<a id="fn-7"></a>
### `TrialCase.test_failure_is_classified_with_next_step`

- **定义**：`def test_failure_is_classified_with_next_step(self)`
- **定义位置**：`tests/test_m8_trial.py:131`（[查看源码](../../../../tests/test_m8_trial.py#L131)）
- **种类与所属**：方法，属于类 `TrialCase`（[TrialCase](test_m8_trial.py.md#cls-0)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：failure is classified with next step；调用 make_pkg、_patch、run_trial
- **主要调用**：`make_pkg`、`_patch`、`run_trial`、`assertFalse`、`assertTrue`


<a id="fn-8"></a>
### `TrialCase.test_other_project_untouched`

- **定义**：`def test_other_project_untouched(self)`
- **定义位置**：`tests/test_m8_trial.py:139`（[查看源码](../../../../tests/test_m8_trial.py#L139)）
- **种类与所属**：方法，属于类 `TrialCase`（[TrialCase](test_m8_trial.py.md#cls-0)）；类基类：`wiring.WiringTestBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：other project untouched；调用 make_pkg、mkdir、run
- **主要调用**：`make_pkg`、`mkdir`、`run`、`str`、`run_trial`、`assertEqual`


<a id="fn-9"></a>
### `_FailingSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m8_trial.py:159`（[查看源码](../../../../tests/test_m8_trial.py#L159)）
- **种类与所属**：方法，属于类 `_FailingSession`（[_FailingSession](test_m8_trial.py.md#cls-1)）；类基类：`wiring.FakeSession`
- **继承/覆盖**：覆盖自 `FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`、`FakeSession.prompt`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 prompt（主要调用 `PlatformError`）
- **主要调用**：`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-10"></a>
### `RealTrialCase.test_real_trial`

- **定义**：`def test_real_trial(self)`
- **定义位置**：`tests/test_m8_trial.py:166`（[查看源码](../../../../tests/test_m8_trial.py#L166)）
- **种类与所属**：方法，属于类 `RealTrialCase`（[RealTrialCase](test_m8_trial.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：real trial
