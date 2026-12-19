# `tests/test_workbench.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_workbench.py) · 行数 1539 · 类 10 · 函数/方法 35

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_workbench.py`
- **语言/类型**：python
- **行数**：1539
- **模块用途**：Workbench 端到端验收测试（零第三方依赖，HTTP + 真实本地管线）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Workbench 端到端验收测试（零第三方依赖，HTTP + 真实本地管线）。

运行：python3 tests/test_workbench.py

覆盖：
- 静态页面 / bootstrap；
- 工作流创建、画布编辑保存、MANIFEST 重算与十项校验；
- 导出分享包 → 下载 zip → 上传解包 → 导入体检 → 只读试跑 → 安装；
- L2 run.start 提议 → 人类批准 → demo 全链路执行成功（阶段/产物/事件）；
- 助手只读查询与只读提议边界（不能批准）；
- provider 四道闸迁移计划 + binding.apply_update 审批写盘；
- SSE 事件流（按 seq、可续传）。
```
</details>

## 依赖导入

`__future__`、`base64`、`hashlib`、`json`、`os`、`shutil`、`socket`、`sys`、`tempfile`、`threading`、`time`、`unittest`、`urllib.error`、`urllib.request`、`http.server`、`pathlib`、`flowpkg`、`workbench.app`、`workbench.server`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 35 |
| `PLATFORM` | — | `ROOT / 'platform'` | 36 |

## 类与继承

<a id="cls-0"></a>
### `WorkbenchHttpBase`

- **定义位置**：`tests/test_workbench.py:45`（[查看源码](../../../../tests/test_workbench.py#L45)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：类 `WorkbenchHttpBase`
- **方法**（4）：`setUp`、`tearDown`、`request`、`wait_run`


<a id="cls-1"></a>
### `WorkbenchApiTest`

- **定义位置**：`tests/test_workbench.py:101`（[查看源码](../../../../tests/test_workbench.py#L101)）
- **继承自**：`WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：类 `WorkbenchApiTest`
- **方法**（8）：`test_01_static_and_bootstrap`、`test_01b_invalid_int_query_params_are_400`、`test_02_workflow_edit_manifest_and_validation`、`test_03_export_upload_inspect_trial_install`、`test_04_demo_run_full_pipeline`、`test_05_assistant_readonly_and_propose_boundary`、`test_06_provider_migration_and_binding_apply`、`test_07_sse_stream`


<a id="cls-2"></a>
### `MathWorkflowReplicaTest`

- **定义位置**：`tests/test_workbench.py:506`（[查看源码](../../../../tests/test_workbench.py#L506)）
- **继承自**：`WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：复刻 xtr0928/Multi-agent-mathematical-modeling V6.1 的验收。
- **方法**（2）：`test_math_workflow_definition_and_gates`、`test_math_workflow_demo_full_run`

<details><summary>docstring / 说明原文</summary>

```text
复刻 xtr0928/Multi-agent-mathematical-modeling V6.1 的验收。
```
</details>


<a id="cls-3"></a>
### `HarnessModelConfigTest`

- **定义位置**：`tests/test_workbench.py:619`（[查看源码](../../../../tests/test_workbench.py#L619)）
- **继承自**：`WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：工作流角色 → Harness / Provider / Model 配置与一键模型探测。
- **方法**（2）：`test_workflow_binding_harness_and_model_edit`、`test_one_click_detect_models_from_provider_url`

<details><summary>docstring / 说明原文</summary>

```text
工作流角色 → Harness / Provider / Model 配置与一键模型探测。
```
</details>


<a id="cls-4"></a>
### `HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler`

- **定义位置**：`tests/test_workbench.py:706`（[查看源码](../../../../tests/test_workbench.py#L706)）
- **继承自**：`BaseHTTPRequestHandler`
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：类 `HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler`
- **方法**（2）：`log_message`、`do_GET`


<a id="cls-5"></a>
### `LocalHarnessPriorityTest`

- **定义位置**：`tests/test_workbench.py:798`（[查看源码](../../../../tests/test_workbench.py#L798)）
- **继承自**：`WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：先检测本机 harness、原厂 harness 优先、读取原厂配置并自动获取模型。
- **类属性/常量**：`ENV_KEYS` = `('CAFE_KIMI_CONFIG', 'CAFE_ZCODE_PROVIDER_CONFIG', 'CAFE_DSH`
- **方法**（7）：`_fake_bin`、`_save_env`、`_restore_env`、`test_local_harness_detection_and_original_first_recommendations`、`test_local_harness_auto_fetch_models_over_provider_url`、`test_kimi_code_home_new_layout_is_discovered`、`test_dsh_official_providers_and_official_model_listing`

<details><summary>docstring / 说明原文</summary>

```text
先检测本机 harness、原厂 harness 优先、读取原厂配置并自动获取模型。
```
</details>


<a id="cls-6"></a>
### `LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayModelsHandler`

- **定义位置**：`tests/test_workbench.py:950`（[查看源码](../../../../tests/test_workbench.py#L950)）
- **继承自**：`BaseHTTPRequestHandler`
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：类 `LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayModelsHandler`
- **方法**（2）：`log_message`、`do_GET`


<a id="cls-7"></a>
### `LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.OfficialModelsHandler`

- **定义位置**：`tests/test_workbench.py:1077`（[查看源码](../../../../tests/test_workbench.py#L1077)）
- **继承自**：`BaseHTTPRequestHandler`
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：类 `LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.OfficialModelsHandler`
- **方法**（2）：`log_message`、`do_GET`


<a id="cls-8"></a>
### `NodeTypesTest`

- **定义位置**：`tests/test_workbench.py:1149`（[查看源码](../../../../tests/test_workbench.py#L1149)）
- **继承自**：`WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：讨论池、JSON 输出校验器、注释/条件注入提示词节点。
- **方法**（5）：`_write_pkg`、`test_discussion_pool_node_validation_and_preflight`、`test_json_validator_and_conditional_note_execution`、`test_json_schema_strict_mode_is_fail_closed`、`test_note_injection_contract_is_fail_closed`

<details><summary>docstring / 说明原文</summary>

```text
讨论池、JSON 输出校验器、注释/条件注入提示词节点。
```
</details>


<a id="cls-9"></a>
### `ProjectIntegrityTest`

- **定义位置**：`tests/test_workbench.py:1397`（[查看源码](../../../../tests/test_workbench.py#L1397)）
- **继承自**：`WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）
- **所属文件**：[`tests/test_workbench.py`](test_workbench.py.md)
- **作用**：每个项目从创建开始就有独立 Git 基线与 SHA-256 完整性清单。
- **方法**（1）：`test_project_git_baseline_and_sha256_manifest`

<details><summary>docstring / 说明原文</summary>

```text
每个项目从创建开始就有独立 Git 基线与 SHA-256 完整性清单。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `WorkbenchHttpBase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_workbench.py:46`（[查看源码](../../../../tests/test_workbench.py#L46)）
- **种类与所属**：方法，属于类 `WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `Path`、`mkdtemp`、`WorkbenchApp`、`WorkbenchServer`）
- **主要调用**：`Path`、`mkdtemp`、`WorkbenchApp`、`WorkbenchServer`、`start_background`


<a id="fn-1"></a>
### `WorkbenchHttpBase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_workbench.py:53`（[查看源码](../../../../tests/test_workbench.py#L53)）
- **种类与所属**：方法，属于类 `WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `shutdown`、`server_close`、`rmtree`）
- **主要调用**：`shutdown`、`server_close`、`rmtree`


<a id="fn-2"></a>
### `WorkbenchHttpBase.request`

- **定义**：`def request(self, method, path, body = None, timeout = 45)`
- **定义位置**：`tests/test_workbench.py:64`（[查看源码](../../../../tests/test_workbench.py#L64)）
- **种类与所属**：方法，属于类 `WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `method` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `body` | — | `None` | 位置参数 | 否 | — |
  | `timeout` | — | `45` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：方法 request（主要调用 `dumps`、`Request`、`urlopen`、`read`；返回 tuple）
- **主要调用**：`dumps`、`Request`、`urlopen`、`read`、`get`、`loads`、`decode`


<a id="fn-3"></a>
### `WorkbenchHttpBase.wait_run`

- **定义**：`def wait_run(self, run_id, timeout = 35)`
- **定义位置**：`tests/test_workbench.py:86`（[查看源码](../../../../tests/test_workbench.py#L86)）
- **种类与所属**：方法，属于类 `WorkbenchHttpBase`（[WorkbenchHttpBase](test_workbench.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `35` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 detail`
- **作用**：方法 wait run（主要调用 `time`、`request`、`get`、`sleep`；返回 变量 detail）
- **主要调用**：`time`、`request`、`get`、`sleep`、`fail`


<a id="fn-4"></a>
### `WorkbenchApiTest.test_01_static_and_bootstrap`

- **定义**：`def test_01_static_and_bootstrap(self)`
- **定义位置**：`tests/test_workbench.py:102`（[查看源码](../../../../tests/test_workbench.py#L102)）
- **种类与所属**：方法，属于类 `WorkbenchApiTest`（[WorkbenchApiTest](test_workbench.py.md#cls-1)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 static and bootstrap；调用 request、assertEqual、decode
- **主要调用**：`request`、`assertEqual`、`decode`、`assertIn`、`assertTrue`、`assertFalse`


<a id="fn-5"></a>
### `WorkbenchApiTest.test_01b_invalid_int_query_params_are_400`

- **定义**：`def test_01b_invalid_int_query_params_are_400(self)`
- **定义位置**：`tests/test_workbench.py:171`（[查看源码](../../../../tests/test_workbench.py#L171)）
- **种类与所属**：方法，属于类 `WorkbenchApiTest`（[WorkbenchApiTest](test_workbench.py.md#cls-1)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01b invalid int query params are 400；调用 request、assertEqual、assertIn
- **主要调用**：`request`、`assertEqual`、`assertIn`、`dumps`


<a id="fn-6"></a>
### `WorkbenchApiTest.test_02_workflow_edit_manifest_and_validation`

- **定义**：`def test_02_workflow_edit_manifest_and_validation(self)`
- **定义位置**：`tests/test_workbench.py:182`（[查看源码](../../../../tests/test_workbench.py#L182)）
- **种类与所属**：方法，属于类 `WorkbenchApiTest`（[WorkbenchApiTest](test_workbench.py.md#cls-1)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 workflow edit manifest and validation；调用 request、assertEqual、assertTrue
- **主要调用**：`request`、`assertEqual`、`assertTrue`、`append`、`setdefault`、`dict`、`assertNotEqual`、`assertIn`、`loads`、`dumps`、`assertFalse`、`any`


<a id="fn-7"></a>
### `WorkbenchApiTest.test_03_export_upload_inspect_trial_install`

- **定义**：`def test_03_export_upload_inspect_trial_install(self)`
- **定义位置**：`tests/test_workbench.py:280`（[查看源码](../../../../tests/test_workbench.py#L280)）
- **种类与所属**：方法，属于类 `WorkbenchApiTest`（[WorkbenchApiTest](test_workbench.py.md#cls-1)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 export upload inspect trial install；调用 request、assertEqual、assertTrue
- **主要调用**：`request`、`assertEqual`、`assertTrue`、`assertGreaterEqual`、`Path`、`is_file`、`assertGreater`、`len`、`b64encode`、`read_bytes`、`all`、`get`


<a id="fn-8"></a>
### `WorkbenchApiTest.test_04_demo_run_full_pipeline`

- **定义**：`def test_04_demo_run_full_pipeline(self)`
- **定义位置**：`tests/test_workbench.py:327`（[查看源码](../../../../tests/test_workbench.py#L327)）
- **种类与所属**：方法，属于类 `WorkbenchApiTest`（[WorkbenchApiTest](test_workbench.py.md#cls-1)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：04 demo run full pipeline；调用 request、assertEqual、assertTrue
- **主要调用**：`request`、`assertEqual`、`assertTrue`、`len`、`get`、`wait_run`、`assertGreater`、`assertIn`、`assertNotIn`、`Path`、`sorted`、`all`


<a id="fn-9"></a>
### `WorkbenchApiTest.test_05_assistant_readonly_and_propose_boundary`

- **定义**：`def test_05_assistant_readonly_and_propose_boundary(self)`
- **定义位置**：`tests/test_workbench.py:393`（[查看源码](../../../../tests/test_workbench.py#L393)）
- **种类与所属**：方法，属于类 `WorkbenchApiTest`（[WorkbenchApiTest](test_workbench.py.md#cls-1)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：05 assistant readonly and propose boundary；调用 request、assertEqual、assertIn
- **主要调用**：`request`、`assertEqual`、`assertIn`、`str`、`Path`、`get`、`assertTrue`


<a id="fn-10"></a>
### `WorkbenchApiTest.test_06_provider_migration_and_binding_apply`

- **定义**：`def test_06_provider_migration_and_binding_apply(self)`
- **定义位置**：`tests/test_workbench.py:441`（[查看源码](../../../../tests/test_workbench.py#L441)）
- **种类与所属**：方法，属于类 `WorkbenchApiTest`（[WorkbenchApiTest](test_workbench.py.md#cls-1)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：06 provider migration and binding apply；调用 request、assertEqual、assertTrue
- **主要调用**：`request`、`assertEqual`、`assertTrue`、`assertFalse`、`assertIn`


<a id="fn-11"></a>
### `WorkbenchApiTest.test_07_sse_stream`

- **定义**：`def test_07_sse_stream(self)`
- **定义位置**：`tests/test_workbench.py:474`（[查看源码](../../../../tests/test_workbench.py#L474)）
- **种类与所属**：方法，属于类 `WorkbenchApiTest`（[WorkbenchApiTest](test_workbench.py.md#cls-1)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：07 sse stream；调用 request、assertEqual、create_connection
- **主要调用**：`request`、`assertEqual`、`create_connection`、`sendall`、`time`、`recv`、`append`、`join`、`assertIn`、`close`


<a id="fn-12"></a>
### `MathWorkflowReplicaTest.test_math_workflow_definition_and_gates`

- **定义**：`def test_math_workflow_definition_and_gates(self)`
- **定义位置**：`tests/test_workbench.py:509`（[查看源码](../../../../tests/test_workbench.py#L509)）
- **种类与所属**：方法，属于类 `MathWorkflowReplicaTest`（[MathWorkflowReplicaTest](test_workbench.py.md#cls-2)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：math workflow definition and gates；调用 request、assertEqual、assertTrue
- **主要调用**：`request`、`assertEqual`、`assertTrue`、`len`、`assertIn`、`get`、`loads`、`assertFalse`、`assertNotIn`、`any`、`str`


<a id="fn-13"></a>
### `MathWorkflowReplicaTest.test_math_workflow_demo_full_run`

- **定义**：`def test_math_workflow_demo_full_run(self)`
- **定义位置**：`tests/test_workbench.py:575`（[查看源码](../../../../tests/test_workbench.py#L575)）
- **种类与所属**：方法，属于类 `MathWorkflowReplicaTest`（[MathWorkflowReplicaTest](test_workbench.py.md#cls-2)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：30 阶段完整复刻在离线演练模式下跑通，并经过 mustFix 门禁与 S7 回归门。
- **主要调用**：`request`、`assertEqual`、`assertTrue`、`get`、`wait_run`、`len`、`all`、`assertGreaterEqual`、`assertIn`、`assertNotIn`

<details><summary>docstring / 说明原文</summary>

```text
30 阶段完整复刻在离线演练模式下跑通，并经过 mustFix 门禁与 S7 回归门。
```
</details>


<a id="fn-14"></a>
### `HarnessModelConfigTest.test_workflow_binding_harness_and_model_edit`

- **定义**：`def test_workflow_binding_harness_and_model_edit(self)`
- **定义位置**：`tests/test_workbench.py:622`（[查看源码](../../../../tests/test_workbench.py#L622)）
- **种类与所属**：方法，属于类 `HarnessModelConfigTest`（[HarnessModelConfigTest](test_workbench.py.md#cls-3)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：workflow binding harness and model edit；调用 request、assertEqual、assertTrue
- **主要调用**：`request`、`assertEqual`、`assertTrue`、`len`、`assertIn`、`assertFalse`、`split`、`assertNotIn`


<a id="fn-15"></a>
### `HarnessModelConfigTest.test_one_click_detect_models_from_provider_url`

- **定义**：`def test_one_click_detect_models_from_provider_url(self)`
- **定义位置**：`tests/test_workbench.py:703`（[查看源码](../../../../tests/test_workbench.py#L703)）
- **种类与所属**：方法，属于类 `HarnessModelConfigTest`（[HarnessModelConfigTest](test_workbench.py.md#cls-3)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：one click detect models from provider url；调用 ThreadingHTTPServer、Thread、start
- **主要调用**：`ThreadingHTTPServer`、`Thread`、`start`、`request`、`assertEqual`、`assertIn`、`dumps`、`assertTrue`、`assertNotIn`、`Path`、`is_file`、`read_text`


<a id="fn-16"></a>
### `HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler.log_message`

- **定义**：`def log_message(self, fmt, *args)`
- **定义位置**：`tests/test_workbench.py:707`（[查看源码](../../../../tests/test_workbench.py#L707)）
- **种类与所属**：方法，属于类 `HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler`（[HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler](test_workbench.py.md#cls-4)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fmt` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log message


<a id="fn-17"></a>
### `HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler.do_GET`

- **定义**：`def do_GET(self)`
- **定义位置**：`tests/test_workbench.py:710`（[查看源码](../../../../tests/test_workbench.py#L710)）
- **种类与所属**：方法，属于类 `HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler`（[HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler](test_workbench.py.md#cls-4)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 GET（主要调用 `send_response`、`send_header`、`end_headers`、`get`）
- **主要调用**：`send_response`、`send_header`、`end_headers`、`get`、`str`、`len`、`write`、`dumps`


<a id="fn-18"></a>
### `LocalHarnessPriorityTest._fake_bin`

- **定义**：`def _fake_bin(self, fixture, names)`
- **定义位置**：`tests/test_workbench.py:807`（[查看源码](../../../../tests/test_workbench.py#L807)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest`（[LocalHarnessPriorityTest](test_workbench.py.md#cls-5)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fixture` | — | — | 位置参数 | 是 | — |
  | `names` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 bin_dir`
- **作用**：在临时目录造可执行假 harness，让测试不依赖 CI 机器是否安装真实 CLI。
- **主要调用**：`mkdir`、`write_text`、`chmod`、`str`、`get`

<details><summary>docstring / 说明原文</summary>

```text
在临时目录造可执行假 harness，让测试不依赖 CI 机器是否安装真实 CLI。
```
</details>


<a id="fn-19"></a>
### `LocalHarnessPriorityTest._save_env`

- **定义**：`def _save_env(self)`
- **定义位置**：`tests/test_workbench.py:818`（[查看源码](../../../../tests/test_workbench.py#L818)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest`（[LocalHarnessPriorityTest](test_workbench.py.md#cls-5)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 save env（主要调用 `get`；返回 dict）
- **主要调用**：`get`


<a id="fn-20"></a>
### `LocalHarnessPriorityTest._restore_env`

- **定义**：`def _restore_env(self, saved)`
- **定义位置**：`tests/test_workbench.py:821`（[查看源码](../../../../tests/test_workbench.py#L821)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest`（[LocalHarnessPriorityTest](test_workbench.py.md#cls-5)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `saved` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 restore env（主要调用 `items`、`pop`）
- **主要调用**：`items`、`pop`


<a id="fn-21"></a>
### `LocalHarnessPriorityTest.test_local_harness_detection_and_original_first_recommendations`

- **定义**：`def test_local_harness_detection_and_original_first_recommendations(self)`
- **定义位置**：`tests/test_workbench.py:828`（[查看源码](../../../../tests/test_workbench.py#L828)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest`（[LocalHarnessPriorityTest](test_workbench.py.md#cls-5)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：local harness detection and original first recommendations；调用 _save_env、mkdir、write_text
- **主要调用**：`_save_env`、`mkdir`、`write_text`、`dumps`、`_fake_bin`、`str`、`request`、`assertEqual`、`assertTrue`、`assertIn`、`assertNotIn`、`_restore_env`


<a id="fn-22"></a>
### `LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url`

- **定义**：`def test_local_harness_auto_fetch_models_over_provider_url(self)`
- **定义位置**：`tests/test_workbench.py:946`（[查看源码](../../../../tests/test_workbench.py#L946)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest`（[LocalHarnessPriorityTest](test_workbench.py.md#cls-5)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：local harness auto fetch models over provider url；调用 _save_env、ThreadingHTTPServer、Thread
- **主要调用**：`_save_env`、`ThreadingHTTPServer`、`Thread`、`str`、`request`、`assertEqual`、`assertTrue`、`assertIn`、`assertGreaterEqual`、`dumps`、`assertNotIn`、`all`


<a id="fn-23"></a>
### `LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayModelsHandler.log_message`

- **定义**：`def log_message(self, fmt, *args)`
- **定义位置**：`tests/test_workbench.py:951`（[查看源码](../../../../tests/test_workbench.py#L951)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayModelsHandler`（[LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayModelsHandler](test_workbench.py.md#cls-6)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fmt` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log message


<a id="fn-24"></a>
### `LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayModelsHandler.do_GET`

- **定义**：`def do_GET(self)`
- **定义位置**：`tests/test_workbench.py:954`（[查看源码](../../../../tests/test_workbench.py#L954)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayModelsHandler`（[LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayModelsHandler](test_workbench.py.md#cls-6)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 GET（主要调用 `send_response`、`end_headers`、`get`、`dumps`）
- **主要调用**：`send_response`、`end_headers`、`get`、`dumps`、`send_header`、`str`、`len`、`write`


<a id="fn-25"></a>
### `LocalHarnessPriorityTest.test_kimi_code_home_new_layout_is_discovered`

- **定义**：`def test_kimi_code_home_new_layout_is_discovered(self)`
- **定义位置**：`tests/test_workbench.py:1040`（[查看源码](../../../../tests/test_workbench.py#L1040)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest`（[LocalHarnessPriorityTest](test_workbench.py.md#cls-5)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：kimi code home new layout is discovered；调用 _save_env、mkdir、pop
- **主要调用**：`_save_env`、`mkdir`、`pop`、`str`、`_fake_bin`、`request`、`assertEqual`、`assertTrue`、`assertIn`、`any`、`_restore_env`


<a id="fn-26"></a>
### `LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing`

- **定义**：`def test_dsh_official_providers_and_official_model_listing(self)`
- **定义位置**：`tests/test_workbench.py:1072`（[查看源码](../../../../tests/test_workbench.py#L1072)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest`（[LocalHarnessPriorityTest](test_workbench.py.md#cls-5)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：DSH 不仅有中转 provider，还必须发现内置的 deepseek-official / deepseek-account。
- **主要调用**：`_save_env`、`ThreadingHTTPServer`、`Thread`、`_fake_bin`、`str`、`request`、`assertEqual`、`assertTrue`、`assertIn`、`assertNotIn`、`dumps`、`shutdown`

<details><summary>docstring / 说明原文</summary>

```text
DSH 不仅有中转 provider，还必须发现内置的 deepseek-official / deepseek-account。
```
</details>


<a id="fn-27"></a>
### `LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.OfficialModelsHandler.log_message`

- **定义**：`def log_message(self, fmt, *args)`
- **定义位置**：`tests/test_workbench.py:1078`（[查看源码](../../../../tests/test_workbench.py#L1078)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.OfficialModelsHandler`（[LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.OfficialModelsHandler](test_workbench.py.md#cls-7)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `fmt` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 log message


<a id="fn-28"></a>
### `LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.OfficialModelsHandler.do_GET`

- **定义**：`def do_GET(self)`
- **定义位置**：`tests/test_workbench.py:1081`（[查看源码](../../../../tests/test_workbench.py#L1081)）
- **种类与所属**：方法，属于类 `LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.OfficialModelsHandler`（[LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.OfficialModelsHandler](test_workbench.py.md#cls-7)）；类基类：`BaseHTTPRequestHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：处理 GET（主要调用 `get`、`send_response`、`end_headers`、`dumps`）
- **主要调用**：`get`、`send_response`、`end_headers`、`dumps`、`send_header`、`str`、`len`、`write`


<a id="fn-29"></a>
### `NodeTypesTest._write_pkg`

- **定义**：`def _write_pkg(root: Path, wf_id: str, flow: dict, files: dict)`
- **定义位置**：`tests/test_workbench.py:1153`（[查看源码](../../../../tests/test_workbench.py#L1153)）
- **种类与所属**：静态方法，属于类 `NodeTypesTest`（[NodeTypesTest](test_workbench.py.md#cls-8)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `Path` | — | 位置参数 | 是 | — |
  | `wf_id` | `str` | — | 位置参数 | 是 | — |
  | `flow` | `dict` | — | 位置参数 | 是 | — |
  | `files` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 pkg`
- **作用**：内部辅助 write pkg（主要调用 `mkdir`、`dict`、`get`、`dumps`；返回 变量 pkg）
- **主要调用**：`mkdir`、`dict`、`get`、`dumps`、`items`、`write_text`、`write_manifest`、`str`


<a id="fn-30"></a>
### `NodeTypesTest.test_discussion_pool_node_validation_and_preflight`

- **定义**：`def test_discussion_pool_node_validation_and_preflight(self)`
- **定义位置**：`tests/test_workbench.py:1169`（[查看源码](../../../../tests/test_workbench.py#L1169)）
- **种类与所属**：方法，属于类 `NodeTypesTest`（[NodeTypesTest](test_workbench.py.md#cls-8)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：discussion pool node validation and preflight；调用 _write_pkg、request、assertEqual
- **主要调用**：`_write_pkg`、`request`、`assertEqual`、`assertTrue`


<a id="fn-31"></a>
### `NodeTypesTest.test_json_validator_and_conditional_note_execution`

- **定义**：`def test_json_validator_and_conditional_note_execution(self)`
- **定义位置**：`tests/test_workbench.py:1216`（[查看源码](../../../../tests/test_workbench.py#L1216)）
- **种类与所属**：方法，属于类 `NodeTypesTest`（[NodeTypesTest](test_workbench.py.md#cls-8)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：json validator and conditional note execution；调用 _write_pkg、dumps、request
- **主要调用**：`_write_pkg`、`dumps`、`request`、`assertEqual`、`assertTrue`、`get`、`wait_run`、`set`、`assertIn`、`assertNotIn`、`assertFalse`


<a id="fn-32"></a>
### `NodeTypesTest.test_json_schema_strict_mode_is_fail_closed`

- **定义**：`def test_json_schema_strict_mode_is_fail_closed(self)`
- **定义位置**：`tests/test_workbench.py:1323`（[查看源码](../../../../tests/test_workbench.py#L1323)）
- **种类与所属**：方法，属于类 `NodeTypesTest`（[NodeTypesTest](test_workbench.py.md#cls-8)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：json schema strict mode is fail closed；调用 assertEqual、validate、assertTrue
- **主要调用**：`assertEqual`、`validate`、`assertTrue`、`any`


<a id="fn-33"></a>
### `NodeTypesTest.test_note_injection_contract_is_fail_closed`

- **定义**：`def test_note_injection_contract_is_fail_closed(self)`
- **定义位置**：`tests/test_workbench.py:1368`（[查看源码](../../../../tests/test_workbench.py#L1368)）
- **种类与所属**：方法，属于类 `NodeTypesTest`（[NodeTypesTest](test_workbench.py.md#cls-8)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：note injection contract is fail closed；调用 _write_pkg、validate、str
- **主要调用**：`_write_pkg`、`validate`、`str`、`join`、`assertIn`、`dict`


<a id="fn-34"></a>
### `ProjectIntegrityTest.test_project_git_baseline_and_sha256_manifest`

- **定义**：`def test_project_git_baseline_and_sha256_manifest(self)`
- **定义位置**：`tests/test_workbench.py:1400`（[查看源码](../../../../tests/test_workbench.py#L1400)）
- **种类与所属**：方法，属于类 `ProjectIntegrityTest`（[ProjectIntegrityTest](test_workbench.py.md#cls-9)）；类基类：`WorkbenchHttpBase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：project git baseline and sha256 manifest；调用 request、assertEqual、assertTrue
- **主要调用**：`request`、`assertEqual`、`assertTrue`、`str`、`assertGreaterEqual`、`get`、`len`、`is_file`、`loads`、`read_text`、`read_bytes`、`sha256`
