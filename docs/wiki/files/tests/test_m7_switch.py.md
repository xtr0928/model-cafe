# `tests/test_m7_switch.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m7_switch.py) · 行数 665 · 类 6 · 函数/方法 30

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m7_switch.py`
- **语言/类型**：python
- **行数**：665
- **模块用途**：M7 T3 验收测试：切换提议（不写盘）与切换留痕。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M7 T3 验收测试：切换提议（不写盘）与切换留痕。

夹具一律在 tempfile 里造：
- 绑定文件：临时目录里的 platform.toml。
- provider 档案：**只在临时 profiles 目录里造**
  （<temp>/providers/<harness>/<provider>.json）。
  绝不往 platform/profiles/providers/ 写任何文件。

本测试不起真实 harness 会话：USAGE_LIMIT 用注入的失败验。

运行：python3 tests/test_m7_switch.py
```
</details>

## 依赖导入

`hashlib`、`io`、`json`、`os`、`re`、`subprocess`、`sys`、`tempfile`、`unittest`、`contextlib`、`pathlib`、`core.errors`、`core.events`、`providers`、`providers.profiles`、`runner`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 28 |
| `CLI` | — | `os.path.join(ROOT, 'platform', 'cli.py')` | 37 |
| `PROFILES` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 38 |
| `PKG` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-then-review')` | 39 |
| `SECRET_RE` | — | `re.compile('sk-[A-Za-z0-9_\\\\-]{8,}')` | 42 |
| `BEARER_RE` | — | `re.compile('(?i)bearer\\\\s+\\\\S{8,}')` | 43 |
| `KNOWN_EVENT_TYPES` | — | `frozenset(['project.detected', 'project.initialized', 'project.baseline_committed', 'proj…` | 46 |
| `M7_EVENT_TYPES` | — | `frozenset(['provider.gate.checked', 'provider.exhausted', 'provider.switched'])` | 136 |

## 类与继承

<a id="cls-0"></a>
### `TempFixture`

- **定义位置**：`tests/test_m7_switch.py:200`（[查看源码](../../../../tests/test_m7_switch.py#L200)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m7_switch.py`](test_m7_switch.py.md)
- **作用**：公共夹具：临时绑定、临时 profiles 目录。
- **方法**（3）：`setUp`、`write_provider`、`plan`

<details><summary>docstring / 说明原文</summary>

```text
公共夹具：临时绑定、临时 profiles 目录。
```
</details>


<a id="cls-1"></a>
### `PlanSwitchNoWriteTest`

- **定义位置**：`tests/test_m7_switch.py:246`（[查看源码](../../../../tests/test_m7_switch.py#L246)）
- **继承自**：`TempFixture`（[TempFixture](test_m7_switch.py.md#cls-0)）
- **所属文件**：[`tests/test_m7_switch.py`](test_m7_switch.py.md)
- **作用**：类 `PlanSwitchNoWriteTest`
- **方法**（7）：`test_01_does_not_touch_binding_file`、`test_02_only_target_role_provider_changed`、`test_03_diff_and_shape`、`test_04_missing_gates_blocks`、`test_05_missing_provider_archive_raises_precondition_failed`、`test_06_missing_role_raises_precondition_failed`、`test_07_role_without_provider_line_gets_one`


<a id="cls-2"></a>
### `RecordSwitchTest`

- **定义位置**：`tests/test_m7_switch.py:361`（[查看源码](../../../../tests/test_m7_switch.py#L361)）
- **继承自**：`TempFixture`（[TempFixture](test_m7_switch.py.md#cls-0)）
- **所属文件**：[`tests/test_m7_switch.py`](test_m7_switch.py.md)
- **作用**：类 `RecordSwitchTest`
- **方法**（4）：`setUp`、`test_08_event_type_and_payload`、`test_09_confirmed_and_impact_defaults`、`test_10_event_type_closure`


<a id="cls-3"></a>
### `RunnerUsageLimitTest`

- **定义位置**：`tests/test_m7_switch.py:433`（[查看源码](../../../../tests/test_m7_switch.py#L433)）
- **继承自**：`TempFixture`（[TempFixture](test_m7_switch.py.md#cls-0)）
- **所属文件**：[`tests/test_m7_switch.py`](test_m7_switch.py.md)
- **作用**：注入一次 USAGE_LIMIT 失败跑工头。
- **方法**（2）：`setUp`、`test_11_exhausted_event_landed_and_no_auto_switch`

<details><summary>docstring / 说明原文</summary>

```text
注入一次 USAGE_LIMIT 失败跑工头。

不起真实会话：用桩会话在 prompt 阶段抛 USAGE_LIMIT。
```
</details>


<a id="cls-4"></a>
### `RunnerUsageLimitTest.setUp.<locals>.FakeSession`

- **定义位置**：`tests/test_m7_switch.py:448`（[查看源码](../../../../tests/test_m7_switch.py#L448)）
- **继承自**：`object`
- **所属文件**：[`tests/test_m7_switch.py`](test_m7_switch.py.md)
- **作用**：桩会话：一轮就报额度耗尽。
- **方法**（5）：`__init__`、`start`、`prompt`、`close`、`frames_path`

<details><summary>docstring / 说明原文</summary>

```text
桩会话：一轮就报额度耗尽。
```
</details>


<a id="cls-5"></a>
### `CliProviderTest`

- **定义位置**：`tests/test_m7_switch.py:537`（[查看源码](../../../../tests/test_m7_switch.py#L537)）
- **继承自**：`TempFixture`（[TempFixture](test_m7_switch.py.md#cls-0)）
- **所属文件**：[`tests/test_m7_switch.py`](test_m7_switch.py.md)
- **作用**：类 `CliProviderTest`
- **方法**（6）：`run_cli`、`test_12_switch_blocked_exits_nonzero`、`test_13_switch_ok_prints_diff_and_binding_unchanged`、`test_14_list_and_gate_are_readonly`、`test_15_no_secret_in_output`、`test_16_stats_ready_outputs_aggregate`


## 函数与方法

<a id="fn-0"></a>
### `sha256_of`

- **定义**：`def sha256_of(path) -> str`
- **定义位置**：`tests/test_m7_switch.py:141`（[查看源码](../../../../tests/test_m7_switch.py#L141)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `sha256()`
- **作用**：文件的 sha256（十六进制，不带前缀）。
- **主要调用**：`sha256`、`Path`

<details><summary>docstring / 说明原文</summary>

```text
文件的 sha256（十六进制，不带前缀）。
```
</details>


<a id="fn-1"></a>
### `provider_archive`

- **定义**：`def provider_archive(harness, provider, *, model, verified) -> dict`
- **定义位置**：`tests/test_m7_switch.py:146`（[查看源码](../../../../tests/test_m7_switch.py#L146)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `model` | — | — | 仅关键字参数 | 是 | — |
  | `verified` | — | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：造一份 provider 档案（只在临时目录里用）。
- **主要调用**：`dict`

<details><summary>docstring / 说明原文</summary>

```text
造一份 provider 档案（只在临时目录里用）。
```
</details>


<a id="fn-2"></a>
### `binding_text`

- **定义**：`def binding_text(roles) -> str`
- **定义位置**：`tests/test_m7_switch.py:168`（[查看源码](../../../../tests/test_m7_switch.py#L168)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `roles` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：造一份绑定全文（角色名 -> provider）。
- **主要调用**：`extend`、`join`

<details><summary>docstring / 说明原文</summary>

```text
造一份绑定全文（角色名 -> provider）。
```
</details>


<a id="fn-3"></a>
### `TempFixture.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m7_switch.py:203`（[查看源码](../../../../tests/test_m7_switch.py#L203)）
- **种类与所属**：方法，属于类 `TempFixture`（[TempFixture](test_m7_switch.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `TemporaryDirectory`、`addCleanup`、`Path`、`write_text`）
- **主要调用**：`TemporaryDirectory`、`addCleanup`、`Path`、`write_text`、`binding_text`


<a id="fn-4"></a>
### `TempFixture.write_provider`

- **定义**：`def write_provider(self, provider, *, model = 'alt-model', verified = None, harness = 'kimi')`
- **定义位置**：`tests/test_m7_switch.py:215`（[查看源码](../../../../tests/test_m7_switch.py#L215)）
- **种类与所属**：方法，属于类 `TempFixture`（[TempFixture](test_m7_switch.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `model` | — | `'alt-model'` | 仅关键字参数 | 否 | — |
  | `verified` | — | `None` | 仅关键字参数 | 否 | — |
  | `harness` | — | `'kimi'` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：在临时 profiles 目录里造一份 provider 档案。
- **主要调用**：`write_text`、`dumps`、`provider_archive`

<details><summary>docstring / 说明原文</summary>

```text
在临时 profiles 目录里造一份 provider 档案。
```
</details>


<a id="fn-5"></a>
### `TempFixture.plan`

- **定义**：`def plan(self, **kwargs)`
- **定义位置**：`tests/test_m7_switch.py:231`（[查看源码](../../../../tests/test_m7_switch.py#L231)）
- **种类与所属**：方法，属于类 `TempFixture`（[TempFixture](test_m7_switch.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `plan_switch()`
- **作用**：方法 plan（主要调用 `update`、`plan_switch`；返回 plan_switch()）
- **主要调用**：`update`、`plan_switch`


<a id="fn-6"></a>
### `PlanSwitchNoWriteTest.test_01_does_not_touch_binding_file`

- **定义**：`def test_01_does_not_touch_binding_file(self)`
- **定义位置**：`tests/test_m7_switch.py:247`（[查看源码](../../../../tests/test_m7_switch.py#L247)）
- **种类与所属**：方法，属于类 `PlanSwitchNoWriteTest`（[PlanSwitchNoWriteTest](test_m7_switch.py.md#cls-1)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 does not touch binding file；调用 write_provider、sha256_of、stat
- **主要调用**：`write_provider`、`sha256_of`、`stat`、`plan`、`assertEqual`、`assertNotEqual`、`read_text`


<a id="fn-7"></a>
### `PlanSwitchNoWriteTest.test_02_only_target_role_provider_changed`

- **定义**：`def test_02_only_target_role_provider_changed(self)`
- **定义位置**：`tests/test_m7_switch.py:260`（[查看源码](../../../../tests/test_m7_switch.py#L260)）
- **种类与所属**：方法，属于类 `PlanSwitchNoWriteTest`（[PlanSwitchNoWriteTest](test_m7_switch.py.md#cls-1)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 only target role provider changed；调用 write_provider、read_text、plan
- **主要调用**：`write_provider`、`read_text`、`plan`、`assertIn`、`assertNotIn`、`split`、`assertEqual`、`write_text`、`load_binding`


<a id="fn-8"></a>
### `PlanSwitchNoWriteTest.test_03_diff_and_shape`

- **定义**：`def test_03_diff_and_shape(self)`
- **定义位置**：`tests/test_m7_switch.py:289`（[查看源码](../../../../tests/test_m7_switch.py#L289)）
- **种类与所属**：方法，属于类 `PlanSwitchNoWriteTest`（[PlanSwitchNoWriteTest](test_m7_switch.py.md#cls-1)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 diff and shape；调用 write_provider、plan、assertEqual
- **主要调用**：`write_provider`、`plan`、`assertEqual`、`set`、`assertFalse`、`assertTrue`、`strip`、`assertIn`、`startswith`、`sha256_of`


<a id="fn-9"></a>
### `PlanSwitchNoWriteTest.test_04_missing_gates_blocks`

- **定义**：`def test_04_missing_gates_blocks(self)`
- **定义位置**：`tests/test_m7_switch.py:315`（[查看源码](../../../../tests/test_m7_switch.py#L315)）
- **种类与所属**：方法，属于类 `PlanSwitchNoWriteTest`（[PlanSwitchNoWriteTest](test_m7_switch.py.md#cls-1)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：04 missing gates blocks；调用 write_provider、plan、assertTrue
- **主要调用**：`write_provider`、`plan`、`assertTrue`、`assertEqual`


<a id="fn-10"></a>
### `PlanSwitchNoWriteTest.test_05_missing_provider_archive_raises_precondition_failed`

- **定义**：`def test_05_missing_provider_archive_raises_precondition_failed(self)`
- **定义位置**：`tests/test_m7_switch.py:330`（[查看源码](../../../../tests/test_m7_switch.py#L330)）
- **种类与所属**：方法，属于类 `PlanSwitchNoWriteTest`（[PlanSwitchNoWriteTest](test_m7_switch.py.md#cls-1)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：05 missing provider archive raises precondition failed；调用 assertRaises、plan、assertEqual
- **主要调用**：`assertRaises`、`plan`、`assertEqual`


<a id="fn-11"></a>
### `PlanSwitchNoWriteTest.test_06_missing_role_raises_precondition_failed`

- **定义**：`def test_06_missing_role_raises_precondition_failed(self)`
- **定义位置**：`tests/test_m7_switch.py:335`（[查看源码](../../../../tests/test_m7_switch.py#L335)）
- **种类与所属**：方法，属于类 `PlanSwitchNoWriteTest`（[PlanSwitchNoWriteTest](test_m7_switch.py.md#cls-1)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：06 missing role raises precondition failed；调用 write_provider、assertRaises、plan
- **主要调用**：`write_provider`、`assertRaises`、`plan`、`assertEqual`


<a id="fn-12"></a>
### `PlanSwitchNoWriteTest.test_07_role_without_provider_line_gets_one`

- **定义**：`def test_07_role_without_provider_line_gets_one(self)`
- **定义位置**：`tests/test_m7_switch.py:341`（[查看源码](../../../../tests/test_m7_switch.py#L341)）
- **种类与所属**：方法，属于类 `PlanSwitchNoWriteTest`（[PlanSwitchNoWriteTest](test_m7_switch.py.md#cls-1)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：07 role without provider line gets one；调用 read_text、write_text、replace
- **主要调用**：`read_text`、`write_text`、`replace`、`write_provider`、`plan`、`assertIn`、`load_binding`、`assertEqual`


<a id="fn-13"></a>
### `RecordSwitchTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m7_switch.py:362`（[查看源码](../../../../tests/test_m7_switch.py#L362)）
- **种类与所属**：方法，属于类 `RecordSwitchTest`（[RecordSwitchTest](test_m7_switch.py.md#cls-2)）；类基类：`TempFixture`
- **继承/覆盖**：覆盖自 `TempFixture.setUp`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `super`、`EventStore`、`addCleanup`）
- **主要调用**：`super`、`EventStore`、`addCleanup`


<a id="fn-14"></a>
### `RecordSwitchTest.test_08_event_type_and_payload`

- **定义**：`def test_08_event_type_and_payload(self)`
- **定义位置**：`tests/test_m7_switch.py:368`（[查看源码](../../../../tests/test_m7_switch.py#L368)）
- **种类与所属**：方法，属于类 `RecordSwitchTest`（[RecordSwitchTest](test_m7_switch.py.md#cls-2)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：08 event type and payload；调用 record_switch、assertEqual、set
- **主要调用**：`record_switch`、`assertEqual`、`set`、`read`、`len`、`assertIs`


<a id="fn-15"></a>
### `RecordSwitchTest.test_09_confirmed_and_impact_defaults`

- **定义**：`def test_09_confirmed_and_impact_defaults(self)`
- **定义位置**：`tests/test_m7_switch.py:398`（[查看源码](../../../../tests/test_m7_switch.py#L398)）
- **种类与所属**：方法，属于类 `RecordSwitchTest`（[RecordSwitchTest](test_m7_switch.py.md#cls-2)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：09 confirmed and impact defaults；调用 record_switch、read、assertIs
- **主要调用**：`record_switch`、`read`、`assertIs`、`assertEqual`


<a id="fn-16"></a>
### `RecordSwitchTest.test_10_event_type_closure`

- **定义**：`def test_10_event_type_closure(self)`
- **定义位置**：`tests/test_m7_switch.py:413`（[查看源码](../../../../tests/test_m7_switch.py#L413)）
- **种类与所属**：方法，属于类 `RecordSwitchTest`（[RecordSwitchTest](test_m7_switch.py.md#cls-2)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：10 event type closure；调用 record_switch、read、assertTrue
- **主要调用**：`record_switch`、`read`、`assertTrue`、`sorted`


<a id="fn-17"></a>
### `RunnerUsageLimitTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m7_switch.py:439`（[查看源码](../../../../tests/test_m7_switch.py#L439)）
- **种类与所属**：方法，属于类 `RunnerUsageLimitTest`（[RunnerUsageLimitTest](test_m7_switch.py.md#cls-3)）；类基类：`TempFixture`
- **继承/覆盖**：覆盖自 `TempFixture.setUp`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `super`、`mkdir`、`addCleanup`）
- **主要调用**：`super`、`mkdir`、`addCleanup`


<a id="fn-18"></a>
### `RunnerUsageLimitTest.setUp.<locals>.FakeSession.__init__`

- **定义**：`def __init__(self, **kwargs)`
- **定义位置**：`tests/test_m7_switch.py:451`（[查看源码](../../../../tests/test_m7_switch.py#L451)）
- **种类与所属**：方法，属于类 `RunnerUsageLimitTest.setUp.<locals>.FakeSession`（[RunnerUsageLimitTest.setUp.<locals>.FakeSession](test_m7_switch.py.md#cls-4)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `RunnerUsageLimitTest.setUp.<locals>.FakeSession` 实例


<a id="fn-19"></a>
### `RunnerUsageLimitTest.setUp.<locals>.FakeSession.start`

- **定义**：`def start(self)`
- **定义位置**：`tests/test_m7_switch.py:454`（[查看源码](../../../../tests/test_m7_switch.py#L454)）
- **种类与所属**：方法，属于类 `RunnerUsageLimitTest.setUp.<locals>.FakeSession`（[RunnerUsageLimitTest.setUp.<locals>.FakeSession](test_m7_switch.py.md#cls-4)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 start


<a id="fn-20"></a>
### `RunnerUsageLimitTest.setUp.<locals>.FakeSession.prompt`

- **定义**：`def prompt(self, text)`
- **定义位置**：`tests/test_m7_switch.py:457`（[查看源码](../../../../tests/test_m7_switch.py#L457)）
- **种类与所属**：方法，属于类 `RunnerUsageLimitTest.setUp.<locals>.FakeSession`（[RunnerUsageLimitTest.setUp.<locals>.FakeSession](test_m7_switch.py.md#cls-4)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 prompt（主要调用 `PlatformError`）
- **主要调用**：`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-21"></a>
### `RunnerUsageLimitTest.setUp.<locals>.FakeSession.close`

- **定义**：`def close(self)`
- **定义位置**：`tests/test_m7_switch.py:464`（[查看源码](../../../../tests/test_m7_switch.py#L464)）
- **种类与所属**：方法，属于类 `RunnerUsageLimitTest.setUp.<locals>.FakeSession`（[RunnerUsageLimitTest.setUp.<locals>.FakeSession](test_m7_switch.py.md#cls-4)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 close


<a id="fn-22"></a>
### `RunnerUsageLimitTest.setUp.<locals>.FakeSession.frames_path`

- **定义**：`def frames_path(self)`
- **定义位置**：`tests/test_m7_switch.py:467`（[查看源码](../../../../tests/test_m7_switch.py#L467)）
- **种类与所属**：方法，属于类 `RunnerUsageLimitTest.setUp.<locals>.FakeSession`（[RunnerUsageLimitTest.setUp.<locals>.FakeSession](test_m7_switch.py.md#cls-4)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `str`
- **作用**：方法 frames path（主要调用 `str`；返回 str）
- **主要调用**：`str`


<a id="fn-23"></a>
### `RunnerUsageLimitTest.test_11_exhausted_event_landed_and_no_auto_switch`

- **定义**：`def test_11_exhausted_event_landed_and_no_auto_switch(self)`
- **定义位置**：`tests/test_m7_switch.py:481`（[查看源码](../../../../tests/test_m7_switch.py#L481)）
- **种类与所属**：方法，属于类 `RunnerUsageLimitTest`（[RunnerUsageLimitTest](test_m7_switch.py.md#cls-3)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：11 exhausted event landed and no auto switch；调用 read_bytes、sha256_of、run_workflow
- **主要调用**：`read_bytes`、`sha256_of`、`run_workflow`、`assertIsNotNone`、`assertEqual`、`EventStore`、`read`、`close`、`assertIn`、`sorted`、`set`、`len`


<a id="fn-24"></a>
### `CliProviderTest.run_cli`

- **定义**：`def run_cli(self, argv)`
- **定义位置**：`tests/test_m7_switch.py:538`（[查看源码](../../../../tests/test_m7_switch.py#L538)）
- **种类与所属**：方法，属于类 `CliProviderTest`（[CliProviderTest](test_m7_switch.py.md#cls-5)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `argv` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：跑 CLI，返回 (退出码, stdout, stderr)。
- **主要调用**：`run`

<details><summary>docstring / 说明原文</summary>

```text
跑 CLI，返回 (退出码, stdout, stderr)。
```
</details>


<a id="fn-25"></a>
### `CliProviderTest.test_12_switch_blocked_exits_nonzero`

- **定义**：`def test_12_switch_blocked_exits_nonzero(self)`
- **定义位置**：`tests/test_m7_switch.py:549`（[查看源码](../../../../tests/test_m7_switch.py#L549)）
- **种类与所属**：方法，属于类 `CliProviderTest`（[CliProviderTest](test_m7_switch.py.md#cls-5)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：12 switch blocked exits nonzero；调用 write_provider、sha256_of、run_cli
- **主要调用**：`write_provider`、`sha256_of`、`run_cli`、`str`、`assertNotEqual`、`assertIn`、`assertEqual`


<a id="fn-26"></a>
### `CliProviderTest.test_13_switch_ok_prints_diff_and_binding_unchanged`

- **定义**：`def test_13_switch_ok_prints_diff_and_binding_unchanged(self)`
- **定义位置**：`tests/test_m7_switch.py:577`（[查看源码](../../../../tests/test_m7_switch.py#L577)）
- **种类与所属**：方法，属于类 `CliProviderTest`（[CliProviderTest](test_m7_switch.py.md#cls-5)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：13 switch ok prints diff and binding unchanged；调用 write_provider、sha256_of、run_cli
- **主要调用**：`write_provider`、`sha256_of`、`run_cli`、`str`、`assertEqual`、`assertIn`


<a id="fn-27"></a>
### `CliProviderTest.test_14_list_and_gate_are_readonly`

- **定义**：`def test_14_list_and_gate_are_readonly(self)`
- **定义位置**：`tests/test_m7_switch.py:599`（[查看源码](../../../../tests/test_m7_switch.py#L599)）
- **种类与所属**：方法，属于类 `CliProviderTest`（[CliProviderTest](test_m7_switch.py.md#cls-5)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：14 list and gate are readonly；调用 write_provider、sha256_of、run_cli
- **主要调用**：`write_provider`、`sha256_of`、`run_cli`、`str`、`assertEqual`、`loads`、`assertTrue`、`assertIn`、`assertNotEqual`


<a id="fn-28"></a>
### `CliProviderTest.test_15_no_secret_in_output`

- **定义**：`def test_15_no_secret_in_output(self)`
- **定义位置**：`tests/test_m7_switch.py:634`（[查看源码](../../../../tests/test_m7_switch.py#L634)）
- **种类与所属**：方法，属于类 `CliProviderTest`（[CliProviderTest](test_m7_switch.py.md#cls-5)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：15 no secret in output；调用 write_provider、str、run_cli
- **主要调用**：`write_provider`、`str`、`run_cli`、`append`、`join`、`assertIsNone`、`search`


<a id="fn-29"></a>
### `CliProviderTest.test_16_stats_ready_outputs_aggregate`

- **定义**：`def test_16_stats_ready_outputs_aggregate(self)`
- **定义位置**：`tests/test_m7_switch.py:656`（[查看源码](../../../../tests/test_m7_switch.py#L656)）
- **种类与所属**：方法，属于类 `CliProviderTest`（[CliProviderTest](test_m7_switch.py.md#cls-5)）；类基类：`TempFixture`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：16 stats ready outputs aggregate；调用 run_cli、str、assertEqual
- **主要调用**：`run_cli`、`str`、`assertEqual`、`assertIn`
