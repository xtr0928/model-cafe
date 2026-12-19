# `tests/probes/preflight_tier_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/preflight_tier_spotcheck.py) · 行数 484 · 类 2 · 函数/方法 11

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/preflight_tier_spotcheck.py`
- **语言/类型**：python
- **行数**：484
- **模块用途**：主会话独立抽查：体检的只读两档、出厂 kimi 档案、plan-review-fix 示例包。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
主会话独立抽查：体检的只读两档、出厂 kimi 档案、plan-review-fix 示例包。

不采信子代理自己的测试。全部只用标准库。
```
</details>

## 依赖导入

`hashlib`、`json`、`os`、`re`、`shutil`、`subprocess`、`sys`、`tempfile`、`core.errors`、`runner.binding`、`runner.preflight`、`flowpkg`、`runner.flow`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 16 |
| `PROFILES` | — | `os.path.join(ROOT, 'platform', 'profiles')` | 35 |
| `PKG_NEW` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-review-fix')` | 36 |
| `PKG_M3` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-then-review')` | 37 |
| `problems` | — | `[]` | 39 |
| `total` | — | `0` | 40 |
| `TMP` | — | `tempfile.mkdtemp(prefix='cafe-tier-spot-')` | 127 |
| `FAKE_PROFILES` | — | `os.path.join(TMP, 'profiles')` | 128 |
| `BINDING` | — | `load_binding(write_binding(TMP, {'writer': 'fakeh'}))` | 130 |
| `native` | — | `with_status(base_profile(native_readonly=True), 'readonly', CONTRACT_TESTED)` | 165 |
| `item` | — | `ro_check(rep)` | 167 |
| `half1` | — | `with_status(base_profile(native_readonly=True), 'readonly', 'unverified')` | 175 |
| `half2` | — | `with_status(base_profile(native_readonly=False), 'readonly', CONTRACT_TESTED)` | 180 |
| `comp` | — | `with_status(base_profile(), 'readonly', 'unverified')` | 184 |
| `item` | — | `ro_check(rep)` | 187 |
| `bool_comp` | — | `base_profile()` | 197 |
| `str_ok` | — | `base_profile()` | 202 |
| `str_bad` | — | `base_profile()` | 207 |
| `dict_status` | — | `base_profile()` | 212 |
| `dict_false` | — | `base_profile()` | 217 |
| `missing` | — | `base_profile()` | 222 |
| `weird` | — | `base_profile()` | 227 |
| `item` | — | `ro_check(rep)` | 230 |
| `item` | — | `ro_check(rep)` | 241 |
| `edit_ok` | — | `with_status(base_profile(), 'edit', CONTRACT_TESTED)` | 250 |
| `matrix` | — | `[]` | 255 |
| `silent` | — | `0` | 266 |
| `bad_native` | — | `0` | 279 |
| `bad_comp` | — | `0` | 288 |
| `payload` | — | `report_payload(rep)` | 299 |
| `shape_ok` | — | `all((set(entry.keys()) == {'name', 'ok', 'level', 'detail'} for entry in payload['checks'…` | 300 |
| `kimi_path` | — | `os.path.join(PROFILES, 'kimi.json')` | 308 |
| `kimi` | — | `json.loads(kimi_text)` | 311 |
| `comp_block` | — | `kimi.get('readonly_compensation')` | 315 |
| `missing_paths` | — | `[]` | 326 |
| `allowed` | — | `{CONTRACT_TESTED, 'unverified'}` | 336 |
| `bad_values` | — | `['%s=%r' % (key, value) for key, value in (kimi.get('capability_status') or {}).items() i…` | 337 |
| `no_evidence` | — | `[key for key, value in (kimi.get('capability_status') or {}).items() if value == CONTRACT…` | 344 |
| `secret_hits` | — | `[]` | 351 |
| `kimi_binding` | — | `load_binding(write_binding(TMP, {'writer': 'kimi'}))` | 357 |
| `flow_ro` | — | `FakeFlow({'writer': ('prompt', 'forms', 'readonly')})` | 358 |
| `rep_k` | — | `evaluate(flow_ro, kimi_binding, profiles_dir=PROFILES)` | 359 |
| `warn_k` | — | `[c for c in rep_k.checks if getattr(c, 'level', '') == 'warning']` | 362 |
| `detail_k` | — | `' '.join((getattr(c, 'detail', '') for c in warn_k))` | 363 |
| `alt_profiles` | — | `os.path.join(TMP, 'profiles-no-comp')` | 367 |
| `alt_kimi` | — | `json.loads(kimi_text)` | 369 |
| `rep_alt` | — | `evaluate(flow_ro, kimi_binding, profiles_dir=alt_profiles)` | 374 |
| `rep_k2` | — | `evaluate(flow_ro, kimi_binding, profiles_dir=PROFILES, allow_unverified=True)` | 377 |
| `rep_k3` | — | `evaluate(FakeFlow({'writer': ('prompt', 'forms')}), kimi_binding, profiles_dir=PROFILES)` | 379 |
| `findings` | — | `flowpkg.validate(PKG_NEW)` | 384 |
| `errors` | — | `[f for f in findings if getattr(f, 'level', '') == 'ERROR']` | 385 |
| `manifest_path` | — | `os.path.join(PKG_NEW, 'MANIFEST.sha256.json')` | 388 |
| `flow` | — | `load_flow(PKG_NEW)` | 395 |
| `order` | — | `[node.id for node in flow.nodes]` | 396 |
| `nodes` | — | `{node['id']: node for node in raw['nodes']}` | 401 |
| `modes` | — | `sorted({node.get('mode') for node in raw['nodes']})` | 414 |
| `node_by_id` | — | `{node.id: node for node in flow.nodes}` | 417 |
| `out_paths` | — | `{}` | 421 |
| `missing_refs` | — | `[]` | 430 |
| `wiring` | — | `{node['id']: [p.get('from') for p in node.get('inputs') or []] for node in raw['nodes']}` | 440 |
| `tamper_src` | — | `os.path.join(PKG_NEW, 'prompts', 'writer.system.md')` | 445 |
| `before` | — | `hashlib.sha256(open(tamper_src, 'rb').read()).hexdigest()` | 446 |
| `tamper_dir` | — | `os.path.join(TMP, 'tampered')` | 447 |
| `tampered` | — | `flowpkg.validate(tamper_dir)` | 451 |
| `after` | — | `hashlib.sha256(open(tamper_src, 'rb').read()).hexdigest()` | 454 |
| `m3_findings` | — | `flowpkg.validate(PKG_M3)` | 465 |

## 类与继承

<a id="cls-0"></a>
### `FakeFlow`

- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:50`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L50)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/preflight_tier_spotcheck.py`](preflight_tier_spotcheck.py.md)
- **作用**：类 `FakeFlow`
- **方法**（1）：`__init__`


<a id="cls-1"></a>
### `Recorder`

- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:55`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L55)）
- **继承自**：`object`
- **所属文件**：[`tests/probes/preflight_tier_spotcheck.py`](preflight_tier_spotcheck.py.md)
- **作用**：类 `Recorder`
- **方法**（3）：`__init__`、`append`、`types`


## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(cond, msg)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:43`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L43)）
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
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:51`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L51)）
- **种类与所属**：方法，属于类 `FakeFlow`（[FakeFlow](preflight_tier_spotcheck.py.md#cls-0)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `roles` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeFlow` 实例


<a id="fn-2"></a>
### `Recorder.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:56`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L56)）
- **种类与所属**：方法，属于类 `Recorder`（[Recorder](preflight_tier_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Recorder` 实例


<a id="fn-3"></a>
### `Recorder.append`

- **定义**：`def append(self, type_, run_id = None, payload = None)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:59`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L59)）
- **种类与所属**：方法，属于类 `Recorder`（[Recorder](preflight_tier_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type_` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | `None` | 位置参数 | 否 | — |
  | `payload` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 append（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-4"></a>
### `Recorder.types`

- **定义**：`def types(self)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:62`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L62)）
- **种类与所属**：方法，属于类 `Recorder`（[Recorder](preflight_tier_spotcheck.py.md#cls-1)）；类基类：`object`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：方法 types（返回 list/生成器）


<a id="fn-5"></a>
### `write_binding`

- **定义**：`def write_binding(dirpath, roles)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:66`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L66)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `dirpath` | — | — | 位置参数 | 是 | — |
  | `roles` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：写入 binding（主要调用 `items`、`join`、`open`、`write`；返回 变量 path）
- **主要调用**：`items`、`join`、`open`、`write`


<a id="fn-6"></a>
### `base_profile`

- **定义**：`def base_profile(**over)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:91`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L91)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `**over` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 prof`
- **作用**：函数 base profile（主要调用 `update`；返回 变量 prof）
- **主要调用**：`update`


<a id="fn-7"></a>
### `status_of`

- **定义**：`def status_of(profile, capability)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:116`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |
  | `capability` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 status of（主要调用 `dict`、`get`；返回 dict）
- **主要调用**：`dict`、`get`


<a id="fn-8"></a>
### `with_status`

- **定义**：`def with_status(profile, capability, value)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:120`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L120)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |
  | `capability` | — | — | 位置参数 | 是 | — |
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：函数 with status（主要调用 `dict`、`get`；返回 变量 out）
- **主要调用**：`dict`、`get`


<a id="fn-9"></a>
### `scenario`

- **定义**：`def scenario(profile, needs = ('prompt', 'forms', 'readonly'), allow_unverified = False)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:133`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L133)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `profile` | — | — | 位置参数 | 是 | — |
  | `needs` | — | `('prompt', 'forms', 'readonly')` | 位置参数 | 否 | — |
  | `allow_unverified` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：写一份合成档案，跑 evaluate 与 preflight。返回 (report, events, raised)。
- **主要调用**：`join`、`open`、`dump`、`FakeFlow`、`tuple`、`evaluate`、`Recorder`、`preflight`

<details><summary>docstring / 说明原文</summary>

```text
写一份合成档案，跑 evaluate 与 preflight。返回 (report, events, raised)。
```
</details>


<a id="fn-10"></a>
### `ro_check`

- **定义**：`def ro_check(report)`
- **定义位置**：`tests/probes/preflight_tier_spotcheck.py:156`（[查看源码](../../../../../tests/probes/preflight_tier_spotcheck.py#L156)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `report` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 item | None`
- **作用**：函数 ro check（返回 变量 item/None）
