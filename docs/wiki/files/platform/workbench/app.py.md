# `platform/workbench/app.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/workbench/app.py) · 行数 4625 · 类 2 · 函数/方法 148

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/workbench/app.py`
- **语言/类型**：python
- **行数**：4625
- **模块用途**：Workbench 业务层：工作流编辑/运行/分享/迁移 + 跨 harness 协作投影。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Workbench 业务层：工作流编辑/运行/分享/迁移 + 跨 harness 协作投影。

原则：
- 不直接 speak 任何厂商协议；执行仍走 runner.py，命令仍走 ControlPlane。
- 页面看到的一切都来自 platform.db / runs 目录 / 工作流包，不把 UI 内存当事实源。
- 写操作统一经过命令/审批；Workbench 自己只做工作流编辑、导入导出、构建演示绑定。
- 只使用 Python 3.13 标准库，零第三方依赖。
```
</details>

## 依赖导入

`__future__`、`base64`、`copy`、`ipaddress`、`json`、`os`、`re`、`shutil`、`socket`、`subprocess`、`tempfile`、`threading`、`time`、`tomllib`、`urllib.error`、`urllib.parse`、`urllib.request`、`zipfile`、`contextlib`、`datetime`、`pathlib`、`typing`、`sys`、`flowpkg`、`gitops`、`assistant.propose`、`assistant.queries`、`control.commands`、`control.revision`、`control.service`、`core.errors`、`core.events`、`core.ids`、`providers.profiles`、`providers.switch`、`providers`、`runner.artifacts`、`runner.binding`、`runner.state`、`share.binding_diff`、`share.export`、`share.import_report`、`share.trial`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `Path(__file__).resolve().parent.parent` | 38 |
| `__all__` | — | `['WorkbenchApp', 'DEFAULT_HOST', 'DEFAULT_PORT', 'PRODUCT_NAME', 'SAFE_ID_RE']` | 68 |
| `DEFAULT_HOST` | — | `'127.0.0.1'` | 70 |
| `PRODUCT_NAME` | — | `'Model Cafe · Workbench'` | 71 |
| `_NO_REDIRECT_OPENER` | — | `urllib.request.build_opener(_NoRedirectHandler())` | 81 |
| `DEFAULT_PORT` | — | `61903` | 116 |
| `SAFE_ID_RE` | — | `re.compile('^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$')` | 118 |
| `VAR_RE` | — | `re.compile('\\\\{\\\\{\\\\s*([A-Za-z0-9_.\\\\-]+)\\\\s*\\\\}\\\\}')` | 119 |
| `RESERVED_PACKAGE_FILES` | — | `('flow.json', 'meta.json', 'MANIFEST.sha256.json')` | 120 |
| `_DEMO_PROFILE` | — | `{'name': 'demo', 'version': 'workbench-builtin-1', 'headless': 'acp', 'command': ['python…` | 123 |
| `_DEMO_PROVIDER_PROFILE` | — | `{**copy.deepcopy(_DEMO_PROFILE), 'harness': 'demo', 'provider': {'id': 'demo-local', 'lab…` | 177 |
| `_DEMO_BINDING_TEMPLATE` | — | `'# Workbench 离线演练绑定：所有角色都交给内置演示器，不调用模型。\\n# 要跑真实 harness，请在“分享与迁移 → 本机绑定”里改成 kimi/qoder/mc…` | 201 |
| `_HARNESS_LABELS` | — | `{'kimi': 'Kimi', 'qoder': 'Qoder CN', 'mcode': 'MCode', 'zcode': 'ZCode', 'dsh': 'DSH', '…` | 239 |
| `_KNOWN_DIALECT_HARNESSES` | — | `({'name': 'claude', 'label': 'Claude Code', 'command': ['claude']}, {'name': 'codex', 'la…` | 249 |
| `_VERSION_TOKEN_RE` | — | `re.compile('\\\\d+\\\\.\\\\d+(?:\\\\.\\\\d+)?(?:[-+][0-9A-Za-z][0-9A-Za-z.-]*)?')` | 254 |
| `_BIND_SECTION_RE` | — | `re.compile('^\\\\s*\\\\[bind\\\\.([A-Za-z0-9_-]+)\\\\]\\\\s*$')` | 354 |
| `_BIND_KEY_RE` | — | `re.compile('^(\\\\s*)(harness\|provider\|model)(\\\\s*=\\\\s*)(.*)$')` | 355 |
| `_ANY_SECTION_RE` | — | `re.compile('^\\\\s*\\\\[([^\\\\]]+)\\\\]\\\\s*$')` | 356 |
| `_FAMILY_KEYWORDS` | — | `(('qwen', ('qwen', 'qoder', 'tongyi', 'dashscope')), ('deepseek', ('deepseek',)), ('glm',…` | 500 |
| `_VENDOR_HARNESS_BY_FAMILY` | — | `{'deepseek': 'dsh', 'glm': 'zcode', 'kimi': 'kimi', 'qwen': 'qoder', 'minimax': 'mcode'}` | 507 |
| `_HARNESS_FAMILY` | — | `{'dsh': 'deepseek', 'zcode': 'glm', 'kimi': 'kimi', 'qoder': 'qwen', 'mcode': 'minimax'}` | 514 |

## 类与继承

<a id="cls-0"></a>
### `_NoRedirectHandler`

- **定义位置**：`platform/workbench/app.py:74`（[查看源码](../../../../../platform/workbench/app.py#L74)）
- **继承自**：`urllib.request.HTTPRedirectHandler`
- **所属文件**：[`platform/workbench/app.py`](app.py.md)
- **作用**：禁止自动跟随 HTTP 重定向，防止探测请求被引到意外主机/内网地址。
- **方法**（1）：`redirect_request`

<details><summary>docstring / 说明原文</summary>

```text
禁止自动跟随 HTTP 重定向，防止探测请求被引到意外主机/内网地址。
```
</details>


<a id="cls-1"></a>
### `WorkbenchApp`

- **定义位置**：`platform/workbench/app.py:795`（[查看源码](../../../../../platform/workbench/app.py#L795)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/workbench/app.py`](app.py.md)
- **作用**：Workbench 的全部业务逻辑；HTTP 服务只是薄壳。
- **方法**（114）：`__init__`、`_ensure_workspace`、`_seed_profiles`、`_seed_providers`、`_seed_workflows`、`_seed_bindings`、`_seed_math_binding`、`_seed_projects`、`_register_demo_harness`、`_store`、`_audit`、`_binding_path`、`_workflow_pkg`、`_project_dir`、`_resolve_harness_binary`、`_harness_availability`、`_harness_profile_docs`、`list_harness_profiles`、`detect_harnesses`、`launch_harness`、`list_providers`、`get_bootstrap`、`_assistant_status`、`_package_text_files`、`_workflow_detail`、`list_workflows`、`read_workflow`、`_sync_flow_shape`、`save_workflow`、`_blank_flow`、`create_workflow`、`duplicate_workflow`、`delete_workflow`、`validate_workflow`、`workflow_preflight`、`list_projects`、`create_project`、`_project_anchor_path`、`_write_project_anchor`、`_read_project_anchor`

<details><summary>docstring / 说明原文</summary>

```text
Workbench 的全部业务逻辑；HTTP 服务只是薄壳。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_NoRedirectHandler.redirect_request`

- **定义**：`def redirect_request(self, req, fp, code, msg, headers, newurl)`
- **定义位置**：`platform/workbench/app.py:77`（[查看源码](../../../../../platform/workbench/app.py#L77)）
- **种类与所属**：方法，属于类 `_NoRedirectHandler`（[_NoRedirectHandler](app.py.md#cls-0)）；类基类：`urllib.request.HTTPRedirectHandler`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `req` | — | — | 位置参数 | 是 | — |
  | `fp` | — | — | 位置参数 | 是 | — |
  | `code` | — | — | 位置参数 | 是 | — |
  | `msg` | — | — | 位置参数 | 是 | — |
  | `headers` | — | — | 位置参数 | 是 | — |
  | `newurl` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 redirect request


<a id="fn-1"></a>
### `_assert_url_network_policy`

- **定义**：`def _assert_url_network_policy(url: str) -> None`
- **定义位置**：`platform/workbench/app.py:84`（[查看源码](../../../../../platform/workbench/app.py#L84)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `url` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：探测 URL 的本地网络边界：拒绝 link-local / unspecified / multicast 目标。
- **主要调用**：`urlparse`、`PlatformError`、`getaddrinfo`、`str`、`ip_address`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
探测 URL 的本地网络边界：拒绝 link-local / unspecified / multicast 目标。
```
</details>


<a id="fn-2"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/workbench/app.py:232`（[查看源码](../../../../../platform/workbench/app.py#L232)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `now()`
- **作用**：内部辅助 now iso（主要调用 `now`；返回 now()）
- **主要调用**：`now`


<a id="fn-3"></a>
### `_shell_quote`

- **定义**：`def _shell_quote(value) -> str`
- **定义位置**：`platform/workbench/app.py:257`（[查看源码](../../../../../platform/workbench/app.py#L257)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：POSIX shell 单引号转义，避免路径或参数注入。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
POSIX shell 单引号转义，避免路径或参数注入。
```
</details>


<a id="fn-4"></a>
### `_applescript_quote`

- **定义**：`def _applescript_quote(value) -> str`
- **定义位置**：`platform/workbench/app.py:262`（[查看源码](../../../../../platform/workbench/app.py#L262)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：把任意文本安全嵌进 AppleScript 字符串字面量。
- **主要调用**：`str`

<details><summary>docstring / 说明原文</summary>

```text
把任意文本安全嵌进 AppleScript 字符串字面量。
```
</details>


<a id="fn-5"></a>
### `_first_version_token`

- **定义**：`def _first_version_token(text: str) -> str`
- **定义位置**：`platform/workbench/app.py:267`（[查看源码](../../../../../platform/workbench/app.py#L267)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `group()|str`
- **作用**：从 --version 输出里取第一个版本号形状的 token；没有返回空串。
- **主要调用**：`search`、`str`、`group`

<details><summary>docstring / 说明原文</summary>

```text
从 --version 输出里取第一个版本号形状的 token；没有返回空串。
```
</details>


<a id="fn-6"></a>
### `_probe_binary_version`

- **定义**：`def _probe_binary_version(path: str, timeout: float = 0.8) -> str`
- **定义位置**：`platform/workbench/app.py:273`（[查看源码](../../../../../platform/workbench/app.py#L273)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `str` | — | 位置参数 | 是 | — |
  | `timeout` | `float` | `0.8` | 位置参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `str | _first_version_token()`
- **作用**：快速跑一次 <exe> --version；超时或失败返回空串，不阻塞、不联网。
- **主要调用**：`run`、`_first_version_token`

<details><summary>docstring / 说明原文</summary>

```text
快速跑一次 <exe> --version；超时或失败返回空串，不阻塞、不联网。
```
</details>


<a id="fn-7"></a>
### `_dumps`

- **定义**：`def _dumps(obj, **kwargs) -> str`
- **定义位置**：`platform/workbench/app.py:293`（[查看源码](../../../../../platform/workbench/app.py#L293)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `dumps()`
- **作用**：内部辅助 dumps（主要调用 `dumps`；返回 dumps()）
- **主要调用**：`dumps`


<a id="fn-8"></a>
### `_fail`

- **定义**：`def _fail(message: str, **details) -> PlatformError`
- **定义位置**：`platform/workbench/app.py:297`（[查看源码](../../../../../platform/workbench/app.py#L297)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | `str` | — | 位置参数 | 是 | — |
  | `**details` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：标注 `PlatformError`；静态推断 `PlatformError()`
- **作用**：内部辅助 fail（主要调用 `PlatformError`；返回 PlatformError()）
- **主要调用**：`PlatformError`


<a id="fn-9"></a>
### `_safe_id`

- **定义**：`def _safe_id(value: str, what: str = 'id') -> str`
- **定义位置**：`platform/workbench/app.py:301`（[查看源码](../../../../../platform/workbench/app.py#L301)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `str` | — | 位置参数 | 是 | — |
  | `what` | `str` | `'id'` | 位置参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `变量 value`
- **作用**：内部辅助 safe id（主要调用 `isinstance`、`match`、`_fail`；返回 变量 value）
- **主要调用**：`isinstance`、`match`、`_fail`
- **可能抛出**：`_fail`


<a id="fn-10"></a>
### `_safe_rel`

- **定义**：`def _safe_rel(value: str) -> str`
- **定义位置**：`platform/workbench/app.py:310`（[查看源码](../../../../../platform/workbench/app.py#L310)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 normalized`
- **作用**：内部辅助 safe rel（主要调用 `isinstance`、`strip`、`_fail`、`replace`；返回 变量 normalized）
- **主要调用**：`isinstance`、`strip`、`_fail`、`replace`、`startswith`、`match`、`split`、`any`
- **可能抛出**：`_fail`


<a id="fn-11"></a>
### `_safe_package_target`

- **定义**：`def _safe_package_target(pkg: Path, rel: str) -> tuple[Path, str, Path]`
- **定义位置**：`platform/workbench/app.py:326`（[查看源码](../../../../../platform/workbench/app.py#L326)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | `Path` | — | 位置参数 | 是 | — |
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple[Path, str, Path]`；静态推断 `tuple`
- **作用**：把工作流包内相对路径解析成安全落盘目标：拒绝越界与任何符号链接组件。
- **主要调用**：`_safe_rel`、`Path`、`is_symlink`、`_fail`、`resolve`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
把工作流包内相对路径解析成安全落盘目标：拒绝越界与任何符号链接组件。
```
</details>


<a id="fn-12"></a>
### `_slug`

- **定义**：`def _slug(value: str, fallback: str) -> str`
- **定义位置**：`platform/workbench/app.py:343`（[查看源码](../../../../../platform/workbench/app.py#L343)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `str` | — | 位置参数 | 是 | — |
  | `fallback` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 text`
- **作用**：内部辅助 slug（主要调用 `sub`、`str`、`strip`、`match`；返回 变量 text）
- **主要调用**：`sub`、`str`、`strip`、`match`


<a id="fn-13"></a>
### `_toml_quote`

- **定义**：`def _toml_quote(value: str) -> str`
- **定义位置**：`platform/workbench/app.py:359`（[查看源码](../../../../../platform/workbench/app.py#L359)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：内部辅助 toml quote（主要调用 `str`；返回 表达式）
- **主要调用**：`str`


<a id="fn-14"></a>
### `_clean_assignment_value`

- **定义**：`def _clean_assignment_value(value, field: str) -> str`
- **定义位置**：`platform/workbench/app.py:363`（[查看源码](../../../../../platform/workbench/app.py#L363)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |
  | `field` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 变量 text`
- **作用**：内部辅助 clean assignment value（主要调用 `isinstance`、`_fail`、`strip`、`len`；返回 str/变量 text）
- **主要调用**：`isinstance`、`_fail`、`strip`、`len`、`search`、`match`
- **可能抛出**：`_fail`


<a id="fn-15"></a>
### `_normalize_assignments`

- **定义**：`def _normalize_assignments(raw: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:383`（[查看源码](../../../../../platform/workbench/app.py#L383)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 out`
- **作用**：内部辅助 normalize assignments（主要调用 `isinstance`、`_fail`、`items`、`match`；返回 变量 out）
- **主要调用**：`isinstance`、`_fail`、`items`、`match`、`_clean_assignment_value`、`get`
- **可能抛出**：`_fail`


<a id="fn-16"></a>
### `_rewrite_binding_assignments`

- **定义**：`def _rewrite_binding_assignments(current_text: str, assignments: dict) -> str`
- **定义位置**：`platform/workbench/app.py:401`（[查看源码](../../../../../platform/workbench/app.py#L401)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `current_text` | `str` | — | 位置参数 | 是 | — |
  | `assignments` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：按角色改写 platform.toml 的 [bind.<role>]；保留注释与其他段。
- **主要调用**：`splitlines`、`endswith`、`sorted`、`get`、`enumerate`、`match`、`group`、`len`、`_toml_quote`、`append`、`range`、`set`

<details><summary>docstring / 说明原文</summary>

```text
按角色改写 platform.toml 的 [bind.<role>]；保留注释与其他段。

与 share.binding_diff.rewrite_binding_text 的区别：空 provider/model 会删除
旧行，而不是保留旧值，这样 UI 里可以明确切回「harness 默认」。
```
</details>


<a id="fn-17"></a>
### `_build_binding_text`

- **定义**：`def _build_binding_text(assignments: dict, *, worktree_root: str) -> str`
- **定义位置**：`platform/workbench/app.py:464`（[查看源码](../../../../../platform/workbench/app.py#L464)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `assignments` | `dict` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `worktree_root` | `str` | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：内部辅助 build binding text（主要调用 `_toml_quote`、`sorted`、`get`、`append`；返回 join()）
- **主要调用**：`_toml_quote`、`sorted`、`get`、`append`、`join`


<a id="fn-18"></a>
### `_unquote_scalar`

- **定义**：`def _unquote_scalar(raw)`
- **定义位置**：`platform/workbench/app.py:523`（[查看源码](../../../../../platform/workbench/app.py#L523)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式 | bool | None | 变量 text`
- **作用**：内部辅助 unquote scalar（主要调用 `str`、`len`、`split`；返回 表达式/bool/None）
- **主要调用**：`str`、`len`、`split`


<a id="fn-19"></a>
### `_parse_simple_yaml`

- **定义**：`def _parse_simple_yaml(text)`
- **定义位置**：`platform/workbench/app.py:541`（[查看源码](../../../../../platform/workbench/app.py#L541)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 parsed | dict`
- **作用**：解析常见缩进 YAML（映射/列表/标量），用于读 DSH 与 MiniMax 本机配置。
- **主要调用**：`str`、`strip`、`lstrip`、`len`、`append`、`parse_block`

<details><summary>docstring / 说明原文</summary>

```text
解析常见缩进 YAML（映射/列表/标量），用于读 DSH 与 MiniMax 本机配置。

不依赖 PyYAML；只覆盖这两类配置实际用到的形状，解析失败时返回 {}。
```
</details>


<a id="fn-20"></a>
### `_parse_simple_yaml.<locals>.parse_block`

- **定义**：`def parse_block(i, indent)`
- **定义位置**：`platform/workbench/app.py:555`（[查看源码](../../../../../platform/workbench/app.py#L555)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `i` | — | — | 位置参数 | 是 | — |
  | `indent` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：解析 block（主要调用 `len`、`startswith`、`strip`、`append`；返回 tuple）
- **主要调用**：`len`、`startswith`、`strip`、`append`、`match`、`partition`、`_unquote_scalar`、`parse_block_from_lines`、`min`、`isinstance`、`update`、`group`


<a id="fn-21"></a>
### `_parse_simple_yaml.<locals>.parse_block_from_lines`

- **定义**：`def parse_block_from_lines(lines, indent)`
- **定义位置**：`platform/workbench/app.py:598`（[查看源码](../../../../../platform/workbench/app.py#L598)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `lines` | — | — | 位置参数 | 是 | — |
  | `indent` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `parse_block()`
- **作用**：解析 block from lines（主要调用 `list`、`parse_block`；返回 parse_block()）
- **主要调用**：`list`、`parse_block`


<a id="fn-22"></a>
### `_display_local_path`

- **定义**：`def _display_local_path(path: Path) -> str`
- **定义位置**：`platform/workbench/app.py:614`（[查看源码](../../../../../platform/workbench/app.py#L614)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式 | str`
- **作用**：内部辅助 display local path（主要调用 `str`、`home`、`startswith`、`len`；返回 表达式/str）
- **主要调用**：`str`、`home`、`startswith`、`len`


<a id="fn-23"></a>
### `_merge_local_providers`

- **定义**：`def _merge_local_providers(providers) -> list`
- **定义位置**：`platform/workbench/app.py:625`（[查看源码](../../../../../platform/workbench/app.py#L625)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `providers` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：同一 harness 下重复 provider id（如多个 DSH profile）合并模型清单。
- **主要调用**：`isinstance`、`get`、`str`、`deepcopy`、`append`、`_unique_strs`、`list`、`dict`、`setdefault`、`bool`、`join`

<details><summary>docstring / 说明原文</summary>

```text
同一 harness 下重复 provider id（如多个 DSH profile）合并模型清单。
```
</details>


<a id="fn-24"></a>
### `_sanitize_local_base_url`

- **定义**：`def _sanitize_local_base_url(url)`
- **定义位置**：`platform/workbench/app.py:657`（[查看源码](../../../../../platform/workbench/app.py#L657)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `url` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | urlunparse()`
- **作用**：本机配置里的 base_url 回传/探测前去掉 userinfo、query、fragment，避免带出密钥。
- **主要调用**：`isinstance`、`strip`、`urlparse`、`urlunparse`

<details><summary>docstring / 说明原文</summary>

```text
本机配置里的 base_url 回传/探测前去掉 userinfo、query、fragment，避免带出密钥。
```
</details>


<a id="fn-25"></a>
### `_unique_strs`

- **定义**：`def _unique_strs(values) -> list`
- **定义位置**：`platform/workbench/app.py:674`（[查看源码](../../../../../platform/workbench/app.py#L674)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `values` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：内部辅助 unique strs（主要调用 `set`、`isinstance`、`strip`、`add`；返回 变量 out）
- **主要调用**：`set`、`isinstance`、`strip`、`add`、`append`


<a id="fn-26"></a>
### `_finding_views`

- **定义**：`def _finding_views(findings) -> list`
- **定义位置**：`platform/workbench/app.py:687`（[查看源码](../../../../../platform/workbench/app.py#L687)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `findings` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：内部辅助 finding views（主要调用 `getattr`、`str`；返回 list/生成器）
- **主要调用**：`getattr`、`str`


<a id="fn-27"></a>
### `_validation_from_findings`

- **定义**：`def _validation_from_findings(findings) -> dict`
- **定义位置**：`platform/workbench/app.py:695`（[查看源码](../../../../../platform/workbench/app.py#L695)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `findings` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 validation from findings（主要调用 `getattr`、`len`、`sum`、`_finding_views`；返回 dict）
- **主要调用**：`getattr`、`len`、`sum`、`_finding_views`


<a id="fn-28"></a>
### `_json_schema_example`

- **定义**：`def _json_schema_example(schema, key: str = 'value')`
- **定义位置**：`platform/workbench/app.py:705`（[查看源码](../../../../../platform/workbench/app.py#L705)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `schema` | — | — | 位置参数 | 是 | — |
  | `key` | `str` | `'value'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `str | deepcopy() | 变量 out | list | int`
- **作用**：给一份受支持的 JSON Schema 造一个能通过校验的最小实例（演练用）。
- **主要调用**：`isinstance`、`deepcopy`、`get`、`_json_schema_example`、`int`、`float`、`len`

<details><summary>docstring / 说明原文</summary>

```text
给一份受支持的 JSON Schema 造一个能通过校验的最小实例（演练用）。

工作流包可以在 schema 里写 `x-cafe-demo`（JSON Schema 扩展关键字，
校验器会忽略），显式给出离线演练器应提交的示例值。它不影响真实校验
语义，只让演示运行也能穿过 schema 与 mustFix 门禁。
```
</details>


<a id="fn-29"></a>
### `_demo_outputs_for_package`

- **定义**：`def _demo_outputs_for_package(pkg: Path) -> dict`
- **定义位置**：`platform/workbench/app.py:750`（[查看源码](../../../../../platform/workbench/app.py#L750)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict | 变量 outputs`
- **作用**：为离线演练器预生成每个输出端口的合法占位值，按落盘相对路径索引。
- **主要调用**：`loads`、`read_text`、`get`、`isinstance`、`_safe_rel`、`_json_schema_example`、`str`

<details><summary>docstring / 说明原文</summary>

```text
为离线演练器预生成每个输出端口的合法占位值，按落盘相对路径索引。
```
</details>


<a id="fn-30"></a>
### `WorkbenchApp.__init__`

- **定义**：`def __init__(self, *, workspace = None, data_dir = None, profiles_dir = None, repo_root = None, actor_id = 'local-human')`
- **定义位置**：`platform/workbench/app.py:798`（[查看源码](../../../../../platform/workbench/app.py#L798)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `workspace` | — | `None` | 仅关键字参数 | 否 | — |
  | `data_dir` | — | `None` | 仅关键字参数 | 否 | — |
  | `profiles_dir` | — | `None` | 仅关键字参数 | 否 | — |
  | `repo_root` | — | `None` | 仅关键字参数 | 否 | — |
  | `actor_id` | — | `'local-human'` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `WorkbenchApp` 实例
- **主要调用**：`Path`、`RLock`、`Event`、`_ensure_workspace`、`_register_demo_harness`


<a id="fn-31"></a>
### `WorkbenchApp._ensure_workspace`

- **定义**：`def _ensure_workspace(self) -> None`
- **定义位置**：`platform/workbench/app.py:823`（[查看源码](../../../../../platform/workbench/app.py#L823)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 ensure workspace（主要调用 `mkdir`、`_seed_profiles`、`_seed_providers`、`_seed_workflows`）
- **主要调用**：`mkdir`、`_seed_profiles`、`_seed_providers`、`_seed_workflows`、`_seed_bindings`、`_seed_math_binding`、`_seed_projects`


<a id="fn-32"></a>
### `WorkbenchApp._seed_profiles`

- **定义**：`def _seed_profiles(self) -> None`
- **定义位置**：`platform/workbench/app.py:838`（[查看源码](../../../../../platform/workbench/app.py#L838)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 seed profiles（主要调用 `is_dir`、`glob`、`exists`、`copyfile`）
- **主要调用**：`is_dir`、`glob`、`exists`、`copyfile`、`resolve`、`write_text`、`_dumps`


<a id="fn-33"></a>
### `WorkbenchApp._seed_providers`

- **定义**：`def _seed_providers(self) -> None`
- **定义位置**：`platform/workbench/app.py:849`（[查看源码](../../../../../platform/workbench/app.py#L849)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 seed providers（主要调用 `mkdir`、`exists`、`write_text`、`_dumps`）
- **主要调用**：`mkdir`、`exists`、`write_text`、`_dumps`、`is_dir`、`sorted`、`glob`、`loads`、`read_text`、`isinstance`、`get`、`str`


<a id="fn-34"></a>
### `WorkbenchApp._seed_workflows`

- **定义**：`def _seed_workflows(self) -> None`
- **定义位置**：`platform/workbench/app.py:900`（[查看源码](../../../../../platform/workbench/app.py#L900)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：按工作区记录补齐内置工作流包；不覆盖用户已有或已归档的包。
- **主要调用**：`is_file`、`loads`、`read_text`、`list`、`get`、`exists`、`is_dir`、`copytree`、`ignore_patterns`、`append`、`write_text`、`_dumps`

<details><summary>docstring / 说明原文</summary>

```text
按工作区记录补齐内置工作流包；不覆盖用户已有或已归档的包。
```
</details>


<a id="fn-35"></a>
### `WorkbenchApp._seed_bindings`

- **定义**：`def _seed_bindings(self) -> None`
- **定义位置**：`platform/workbench/app.py:937`（[查看源码](../../../../../platform/workbench/app.py#L937)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 seed bindings（主要调用 `any`、`glob`、`write_text`、`is_file`）
- **主要调用**：`any`、`glob`、`write_text`、`is_file`、`read_text`


<a id="fn-36"></a>
### `WorkbenchApp._seed_math_binding`

- **定义**：`def _seed_math_binding(self) -> None`
- **定义位置**：`platform/workbench/app.py:956`（[查看源码](../../../../../platform/workbench/app.py#L956)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：数学建模 V6.1 工作流的全角色绑定（已存在时不覆盖人工修改）。
- **主要调用**：`exists`、`is_file`、`read_text`、`replace`、`loads`、`_discover_local_harnesses`、`get`、`_recommend_assignments`、`items`、`_rewrite_binding_assignments`、`mkdir`、`write_text`

<details><summary>docstring / 说明原文</summary>

```text
数学建模 V6.1 工作流的全角色绑定（已存在时不覆盖人工修改）。

新建时先检测本机 harness：有已安装的原厂 harness 就按节点模型家族优先映射，
并读取其本地配置里的 provider / model；没有本地配置时保留模板里的原厂建议。
```
</details>


<a id="fn-37"></a>
### `WorkbenchApp._seed_projects`

- **定义**：`def _seed_projects(self) -> None`
- **定义位置**：`platform/workbench/app.py:1001`（[查看源码](../../../../../platform/workbench/app.py#L1001)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：补齐默认项目；每个 Workbench 项目从创建时就拥有独立 Git 基线与 SHA-256 清单。
- **主要调用**：`is_dir`、`mkdir`、`ensure_baseline`、`str`、`_write_project_anchor`、`_audit`、`to_dict`、`write`、`_read_project_anchor`、`loads`、`detect`、`get`

<details><summary>docstring / 说明原文</summary>

```text
补齐默认项目；每个 Workbench 项目从创建时就拥有独立 Git 基线与 SHA-256 清单。
```
</details>


<a id="fn-38"></a>
### `WorkbenchApp._register_demo_harness`

- **定义**：`def _register_demo_harness(self) -> None`
- **定义位置**：`platform/workbench/app.py:1045`（[查看源码](../../../../../platform/workbench/app.py#L1045)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：只在 Workbench 进程内注册离线演练 harness，不改动厂商适配器的含义。
- **主要调用**：`str`、`Path`

<details><summary>docstring / 说明原文</summary>

```text
只在 Workbench 进程内注册离线演练 harness，不改动厂商适配器的含义。
```
</details>


<a id="fn-39"></a>
### `WorkbenchApp._store`

- **定义**：`def _store(self)`
- **定义位置**：`platform/workbench/app.py:1059`（[查看源码](../../../../../platform/workbench/app.py#L1059)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@contextmanager`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `生成器`
- **作用**：内部辅助 store（主要调用 `EventStore`、`execute`、`close`；返回 生成器）
- **主要调用**：`EventStore`、`execute`、`close`


<a id="fn-40"></a>
### `WorkbenchApp._audit`

- **定义**：`def _audit(self, event_type: str, payload: dict) -> None`
- **定义位置**：`platform/workbench/app.py:1073`（[查看源码](../../../../../platform/workbench/app.py#L1073)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `event_type` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 audit（主要调用 `_store`、`append`）
- **主要调用**：`_store`、`append`


<a id="fn-41"></a>
### `WorkbenchApp._binding_path`

- **定义**：`def _binding_path(self, binding_id: str) -> Path`
- **定义位置**：`platform/workbench/app.py:1084`（[查看源码](../../../../../platform/workbench/app.py#L1084)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `binding_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 path`
- **作用**：内部辅助 binding path（主要调用 `_safe_id`、`is_file`、`_fail`；返回 变量 path）
- **主要调用**：`_safe_id`、`is_file`、`_fail`
- **可能抛出**：`_fail`


<a id="fn-42"></a>
### `WorkbenchApp._workflow_pkg`

- **定义**：`def _workflow_pkg(self, workflow_id: str) -> Path`
- **定义位置**：`platform/workbench/app.py:1091`（[查看源码](../../../../../platform/workbench/app.py#L1091)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 pkg`
- **作用**：内部辅助 workflow pkg（主要调用 `_safe_id`、`is_dir`、`_fail`；返回 变量 pkg）
- **主要调用**：`_safe_id`、`is_dir`、`_fail`
- **可能抛出**：`_fail`


<a id="fn-43"></a>
### `WorkbenchApp._project_dir`

- **定义**：`def _project_dir(self, project_id: str) -> Path`
- **定义位置**：`platform/workbench/app.py:1098`（[查看源码](../../../../../platform/workbench/app.py#L1098)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `project_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 path`
- **作用**：内部辅助 project dir（主要调用 `_safe_id`、`is_dir`、`_fail`；返回 变量 path）
- **主要调用**：`_safe_id`、`is_dir`、`_fail`
- **可能抛出**：`_fail`


<a id="fn-44"></a>
### `WorkbenchApp._resolve_harness_binary`

- **定义**：`def _resolve_harness_binary(binary: str) -> str`
- **定义位置**：`platform/workbench/app.py:1109`（[查看源码](../../../../../platform/workbench/app.py#L1109)）
- **种类与所属**：静态方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `binary` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 found | str`
- **作用**：解析 harness 可执行文件：先看 PATH，再看 ~/.local/bin。
- **主要调用**：`which`、`home`、`is_file`、`str`

<details><summary>docstring / 说明原文</summary>

```text
解析 harness 可执行文件：先看 PATH，再看 ~/.local/bin。
```
</details>


<a id="fn-45"></a>
### `WorkbenchApp._harness_availability`

- **定义**：`def _harness_availability(self) -> list`
- **定义位置**：`platform/workbench/app.py:1119`（[查看源码](../../../../../platform/workbench/app.py#L1119)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 result`
- **作用**：内部辅助 harness availability（主要调用 `list_harness_profiles`、`get`、`isinstance`、`_resolve_harness_binary`；返回 变量 result）
- **主要调用**：`list_harness_profiles`、`get`、`isinstance`、`_resolve_harness_binary`、`bool`、`append`


<a id="fn-46"></a>
### `WorkbenchApp._harness_profile_docs`

- **定义**：`def _harness_profile_docs(self) -> list`
- **定义位置**：`platform/workbench/app.py:1143`（[查看源码](../../../../../platform/workbench/app.py#L1143)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：读取 profiles_dir 下的 harness 能力档案原文（按文件名排序）。
- **主要调用**：`is_dir`、`sorted`、`glob`、`loads`、`read_text`、`isinstance`、`append`、`get`

<details><summary>docstring / 说明原文</summary>

```text
读取 profiles_dir 下的 harness 能力档案原文（按文件名排序）。
```
</details>


<a id="fn-47"></a>
### `WorkbenchApp.list_harness_profiles`

- **定义**：`def list_harness_profiles(self) -> list`
- **定义位置**：`platform/workbench/app.py:1158`（[查看源码](../../../../../platform/workbench/app.py#L1158)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：列出 harness profiles（主要调用 `_harness_profile_docs`、`append`、`get`、`bool`；返回 变量 out）
- **主要调用**：`_harness_profile_docs`、`append`、`get`、`bool`


<a id="fn-48"></a>
### `WorkbenchApp.detect_harnesses`

- **定义**：`def detect_harnesses(self) -> dict`
- **定义位置**：`platform/workbench/app.py:1184`（[查看源码](../../../../../platform/workbench/app.py#L1184)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：快速探测本机 harness：只看可执行文件与 --version，不联网、不读厂商配置。
- **主要调用**：`set`、`_harness_profile_docs`、`add`、`get`、`isinstance`、`append`、`bool`、`str`、`insert`、`list`、`ThreadPoolExecutor`、`min`

<details><summary>docstring / 说明原文</summary>

```text
快速探测本机 harness：只看可执行文件与 --version，不联网、不读厂商配置。
```
</details>


<a id="fn-49"></a>
### `WorkbenchApp.detect_harnesses.<locals>.probe`

- **定义**：`def probe(entry)`
- **定义位置**：`platform/workbench/app.py:1229`（[查看源码](../../../../../platform/workbench/app.py#L1229)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `entry` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 probe（主要调用 `_resolve_harness_binary`、`_probe_binary_version`；返回 tuple）
- **主要调用**：`_resolve_harness_binary`、`_probe_binary_version`


<a id="fn-50"></a>
### `WorkbenchApp.launch_harness`

- **定义**：`def launch_harness(self, payload) -> dict`
- **定义位置**：`platform/workbench/app.py:1273`（[查看源码](../../../../../platform/workbench/app.py#L1273)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：在 macOS Terminal.app 新窗口启动档案登记的 harness CLI。
- **主要调用**：`isinstance`、`PlatformError`、`get`、`strip`、`dict`、`_harness_profile_docs`、`sorted`、`str`、`Path`、`is_dir`、`resolve`、`_resolve_harness_binary`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
在 macOS Terminal.app 新窗口启动档案登记的 harness CLI。

只接受能力档案里已知的 harness 名字，命令与参数全部来自档案，
绝不执行请求体里传来的任意命令。
```
</details>


<a id="fn-51"></a>
### `WorkbenchApp.list_providers`

- **定义**：`def list_providers(self) -> list`
- **定义位置**：`platform/workbench/app.py:1409`（[查看源码](../../../../../platform/workbench/app.py#L1409)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：列出 providers（主要调用 `is_dir`、`sorted`、`iterdir`、`list_provider_profiles`；返回 变量 out）
- **主要调用**：`is_dir`、`sorted`、`iterdir`、`list_provider_profiles`、`load_provider_profile`、`isinstance`、`provider_identity`、`missing_gates`、`get`、`append`


<a id="fn-52"></a>
### `WorkbenchApp.get_bootstrap`

- **定义**：`def get_bootstrap(self) -> dict`
- **定义位置**：`platform/workbench/app.py:1446`（[查看源码](../../../../../platform/workbench/app.py#L1446)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：获取 bootstrap（主要调用 `list_harness_profiles`、`_now_iso`、`str`、`_harness_availability`；返回 dict）
- **主要调用**：`list_harness_profiles`、`_now_iso`、`str`、`_harness_availability`、`list_providers`、`list_workflows`、`list_runs`、`list_agents`、`list_approvals`、`list_projects`、`list_bindings`、`list_exports`


<a id="fn-53"></a>
### `WorkbenchApp._assistant_status`

- **定义**：`def _assistant_status(self) -> dict`
- **定义位置**：`platform/workbench/app.py:1473`（[查看源码](../../../../../platform/workbench/app.py#L1473)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 assistant status（主要调用 `list_bindings`、`get`、`append`、`bool`；返回 dict）
- **主要调用**：`list_bindings`、`get`、`append`、`bool`、`any`


<a id="fn-54"></a>
### `WorkbenchApp._package_text_files`

- **定义**：`def _package_text_files(self, pkg: Path) -> dict`
- **定义位置**：`platform/workbench/app.py:1488`（[查看源码](../../../../../platform/workbench/app.py#L1488)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `pkg` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 files`
- **作用**：内部辅助 package text files（主要调用 `resolve`、`sorted`、`rglob`、`is_symlink`；返回 变量 files）
- **主要调用**：`resolve`、`sorted`、`rglob`、`is_symlink`、`is_file`、`relative_to`、`startswith`、`stat`、`read_text`


<a id="fn-55"></a>
### `WorkbenchApp._workflow_detail`

- **定义**：`def _workflow_detail(self, workflow_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:1510`（[查看源码](../../../../../platform/workbench/app.py#L1510)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 workflow detail（主要调用 `_workflow_pkg`、`loads`、`read_text`、`_fail`；返回 dict）
- **主要调用**：`_workflow_pkg`、`loads`、`read_text`、`_fail`、`is_file`、`validate`、`str`、`_validation_from_findings`、`workflow_hash`、`isinstance`、`get`、`_package_text_files`
- **可能抛出**：`_fail`


<a id="fn-56"></a>
### `WorkbenchApp.list_workflows`

- **定义**：`def list_workflows(self) -> list`
- **定义位置**：`platform/workbench/app.py:1567`（[查看源码](../../../../../platform/workbench/app.py#L1567)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：列出 workflows（主要调用 `is_dir`、`sorted`、`iterdir`、`_workflow_detail`；返回 变量 out）
- **主要调用**：`is_dir`、`sorted`、`iterdir`、`_workflow_detail`、`append`


<a id="fn-57"></a>
### `WorkbenchApp.read_workflow`

- **定义**：`def read_workflow(self, workflow_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:1608`（[查看源码](../../../../../platform/workbench/app.py#L1608)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_workflow_detail()`
- **作用**：读取 workflow（主要调用 `_workflow_detail`；返回 _workflow_detail()）
- **主要调用**：`_workflow_detail`


<a id="fn-58"></a>
### `WorkbenchApp._sync_flow_shape`

- **定义**：`def _sync_flow_shape(self, flow: dict, wf_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:1611`（[查看源码](../../../../../platform/workbench/app.py#L1611)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `flow` | `dict` | — | 位置参数 | 是 | — |
  | `wf_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 flow`
- **作用**：内部辅助 sync flow shape（主要调用 `deepcopy`、`get`、`isinstance`、`strip`；返回 变量 flow）
- **主要调用**：`deepcopy`、`get`、`isinstance`、`strip`、`setdefault`、`sorted`、`set`、`findall`


<a id="fn-59"></a>
### `WorkbenchApp.save_workflow`

- **定义**：`def save_workflow(self, workflow_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:1646`（[查看源码](../../../../../platform/workbench/app.py#L1646)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 detail`
- **作用**：保存 workflow（主要调用 `_workflow_pkg`、`get`、`isinstance`、`_fail`；返回 变量 detail）
- **主要调用**：`_workflow_pkg`、`get`、`isinstance`、`_fail`、`_sync_flow_shape`、`deepcopy`、`_now_iso`、`_safe_package_target`、`str`、`is_file`、`unlink`、`items`
- **可能抛出**：`_fail`


<a id="fn-60"></a>
### `WorkbenchApp._blank_flow`

- **定义**：`def _blank_flow(self, wf_id: str, name: str) -> tuple`
- **定义位置**：`platform/workbench/app.py:1693`（[查看源码](../../../../../platform/workbench/app.py#L1693)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `wf_id` | `str` | — | 位置参数 | 是 | — |
  | `name` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：内部辅助 blank flow（主要调用 `now`；返回 tuple）
- **主要调用**：`now`


<a id="fn-61"></a>
### `WorkbenchApp.create_workflow`

- **定义**：`def create_workflow(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:1764`（[查看源码](../../../../../platform/workbench/app.py#L1764)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_workflow_detail()`
- **作用**：创建 workflow（主要调用 `str`、`get`、`_slug`、`int`；返回 _workflow_detail()）
- **主要调用**：`str`、`get`、`_slug`、`int`、`time`、`_safe_id`、`_fail`、`exists`、`is_dir`、`copytree`、`ignore_patterns`、`loads`
- **可能抛出**：`_fail`


<a id="fn-62"></a>
### `WorkbenchApp.duplicate_workflow`

- **定义**：`def duplicate_workflow(self, workflow_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:1814`（[查看源码](../../../../../platform/workbench/app.py#L1814)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `_workflow_detail()`
- **作用**：方法 duplicate workflow（主要调用 `_workflow_pkg`、`get`、`_safe_id`、`_slug`；返回 _workflow_detail()）
- **主要调用**：`_workflow_pkg`、`get`、`_safe_id`、`_slug`、`str`、`range`、`_fail`、`copytree`、`ignore_patterns`、`loads`、`isinstance`、`_dumps`
- **可能抛出**：`_fail`


<a id="fn-63"></a>
### `WorkbenchApp.delete_workflow`

- **定义**：`def delete_workflow(self, workflow_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:1856`（[查看源码](../../../../../platform/workbench/app.py#L1856)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：删除 workflow（主要调用 `_workflow_pkg`、`int`、`time`、`move`；返回 dict）
- **主要调用**：`_workflow_pkg`、`int`、`time`、`move`、`str`、`_audit`


<a id="fn-64"></a>
### `WorkbenchApp.validate_workflow`

- **定义**：`def validate_workflow(self, workflow_id: str, payload: dict | None = None) -> dict`
- **定义位置**：`platform/workbench/app.py:1866`（[查看源码](../../../../../platform/workbench/app.py#L1866)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict \| None` | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：校验 workflow（主要调用 `_workflow_detail`；返回 dict）
- **主要调用**：`_workflow_detail`


<a id="fn-65"></a>
### `WorkbenchApp.workflow_preflight`

- **定义**：`def workflow_preflight(self, workflow_id: str, binding_id: str | None = None, allow_unverified: bool = False) -> dict`
- **定义位置**：`platform/workbench/app.py:1876`（[查看源码](../../../../../platform/workbench/app.py#L1876)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |
  | `binding_id` | `str \| None` | `None` | 位置参数 | 否 | — |
  | `allow_unverified` | `bool` | `False` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：对工作流做十项校验 + 能力体检（只读，不建 run、不落事件）。
- **主要调用**：`_workflow_pkg`、`str`、`_demo_binding_for_workflow`、`_binding_path`、`_workflow_detail`、`load_flow`、`unsupported_nodes`、`load_binding`、`evaluate`、`bool`、`report_payload`、`get`

<details><summary>docstring / 说明原文</summary>

```text
对工作流做十项校验 + 能力体检（只读，不建 run、不落事件）。
```
</details>


<a id="fn-66"></a>
### `WorkbenchApp.list_projects`

- **定义**：`def list_projects(self) -> list`
- **定义位置**：`platform/workbench/app.py:1939`（[查看源码](../../../../../platform/workbench/app.py#L1939)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：列出 projects（主要调用 `is_dir`、`sorted`、`iterdir`、`detect`；返回 变量 out）
- **主要调用**：`is_dir`、`sorted`、`iterdir`、`detect`、`is_file`、`loads`、`read_text`、`get`、`append`、`str`、`bool`、`list`


<a id="fn-67"></a>
### `WorkbenchApp.create_project`

- **定义**：`def create_project(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:1970`（[查看源码](../../../../../platform/workbench/app.py#L1970)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：创建 project（主要调用 `str`、`get`、`_safe_id`、`_slug`；返回 dict）
- **主要调用**：`str`、`get`、`_safe_id`、`_slug`、`int`、`time`、`exists`、`_fail`、`mkdir`、`ensure_baseline`、`_audit`、`to_dict`
- **可能抛出**：`_fail`


<a id="fn-68"></a>
### `WorkbenchApp._project_anchor_path`

- **定义**：`def _project_anchor_path(self, project_id: str) -> Path`
- **定义位置**：`platform/workbench/app.py:2018`（[查看源码](../../../../../platform/workbench/app.py#L2018)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `project_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `表达式`
- **作用**：内部辅助 project anchor path（返回 表达式）


<a id="fn-69"></a>
### `WorkbenchApp._write_project_anchor`

- **定义**：`def _write_project_anchor(self, project_id: str, baseline_commit, manifest_sha256) -> None`
- **定义位置**：`platform/workbench/app.py:2021`（[查看源码](../../../../../platform/workbench/app.py#L2021)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `project_id` | `str` | — | 位置参数 | 是 | — |
  | `baseline_commit` | — | — | 位置参数 | 是 | — |
  | `manifest_sha256` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：把项目基线锚点写到项目仓库之外，防止项目内清单被整体替换。
- **主要调用**：`now`、`_project_anchor_path`、`mkdir`、`with_suffix`、`write_text`、`_dumps`、`replace`

<details><summary>docstring / 说明原文</summary>

```text
把项目基线锚点写到项目仓库之外，防止项目内清单被整体替换。
```
</details>


<a id="fn-70"></a>
### `WorkbenchApp._read_project_anchor`

- **定义**：`def _read_project_anchor(self, project_id: str)`
- **定义位置**：`platform/workbench/app.py:2039`（[查看源码](../../../../../platform/workbench/app.py#L2039)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `project_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | loads() | dict`
- **作用**：内部辅助 read project anchor（主要调用 `_project_anchor_path`、`is_file`、`loads`、`read_text`；返回 None/loads()/dict）
- **主要调用**：`_project_anchor_path`、`is_file`、`loads`、`read_text`


<a id="fn-71"></a>
### `WorkbenchApp.verify_project`

- **定义**：`def verify_project(self, project_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:2048`（[查看源码](../../../../../platform/workbench/app.py#L2048)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `project_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 result`
- **作用**：只读校验项目 Git 基线、PROJECT.sha256.json 与仓库外锚点。
- **主要调用**：`_project_dir`、`verify_project_manifest`、`str`、`_read_project_anchor`、`get`、`setdefault`、`bool`、`update`

<details><summary>docstring / 说明原文</summary>

```text
只读校验项目 Git 基线、PROJECT.sha256.json 与仓库外锚点。
```
</details>


<a id="fn-72"></a>
### `WorkbenchApp.rebaseline_project`

- **定义**：`def rebaseline_project(self, project_id: str, payload: dict | None = None) -> dict`
- **定义位置**：`platform/workbench/app.py:2075`（[查看源码](../../../../../platform/workbench/app.py#L2075)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `project_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict \| None` | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 result`
- **作用**：人类确认后重新基线化项目并刷新外部锚点。需要显式 confirm=true。
- **主要调用**：`get`、`_fail`、`_project_dir`、`rebaseline_project`、`str`、`bool`、`_write_project_anchor`、`_audit`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
人类确认后重新基线化项目并刷新外部锚点。需要显式 confirm=true。
```
</details>


<a id="fn-73"></a>
### `WorkbenchApp.verify_events`

- **定义**：`def verify_events(self) -> dict`
- **定义位置**：`platform/workbench/app.py:2098`（[查看源码](../../../../../platform/workbench/app.py#L2098)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 result`
- **作用**：只读核对事件事实库与 JSONL 镜像的一致性。
- **主要调用**：`_store`、`verify`、`bool`、`get`

<details><summary>docstring / 说明原文</summary>

```text
只读核对事件事实库与 JSONL 镜像的一致性。
```
</details>


<a id="fn-74"></a>
### `WorkbenchApp._validate_binding_text`

- **定义**：`def _validate_binding_text(self, text: str) -> dict`
- **定义位置**：`platform/workbench/app.py:2108`（[查看源码](../../../../../platform/workbench/app.py#L2108)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 validate binding text（主要调用 `mkstemp`、`fdopen`、`write`、`load_binding`；返回 dict）
- **主要调用**：`mkstemp`、`fdopen`、`write`、`load_binding`、`to_dict`、`load_assistant_config`、`sorted`、`items`、`unlink`


<a id="fn-75"></a>
### `WorkbenchApp.list_bindings`

- **定义**：`def list_bindings(self) -> list`
- **定义位置**：`platform/workbench/app.py:2141`（[查看源码](../../../../../platform/workbench/app.py#L2141)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：列出 bindings（主要调用 `is_dir`、`sorted`、`glob`、`match`；返回 变量 out）
- **主要调用**：`is_dir`、`sorted`、`glob`、`match`、`read_text`、`_validate_binding_text`、`append`、`str`、`bool`、`get`、`fromtimestamp`、`stat`


<a id="fn-76"></a>
### `WorkbenchApp.read_binding`

- **定义**：`def read_binding(self, binding_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:2171`（[查看源码](../../../../../platform/workbench/app.py#L2171)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `binding_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：读取 binding（主要调用 `_binding_path`、`read_text`、`_validate_binding_text`、`str`；返回 dict）
- **主要调用**：`_binding_path`、`read_text`、`_validate_binding_text`、`str`、`fromtimestamp`、`stat`


<a id="fn-77"></a>
### `WorkbenchApp.validate_binding`

- **定义**：`def validate_binding(self, binding_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2184`（[查看源码](../../../../../platform/workbench/app.py#L2184)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `binding_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 result`
- **作用**：校验 binding（主要调用 `_binding_path`、`get`、`isinstance`、`_fail`；返回 变量 result）
- **主要调用**：`_binding_path`、`get`、`isinstance`、`_fail`、`_validate_binding_text`
- **可能抛出**：`_fail`


<a id="fn-78"></a>
### `WorkbenchApp._propose_human_command`

- **定义**：`def _propose_human_command(self, ctype: str, target: dict, params: dict, expected_revision: str, reason: str, requester_type: str = 'workbench', assistant_config = None) -> dict`
- **定义位置**：`platform/workbench/app.py:2193`（[查看源码](../../../../../platform/workbench/app.py#L2193)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `ctype` | `str` | — | 位置参数 | 是 | — |
  | `target` | `dict` | — | 位置参数 | 是 | — |
  | `params` | `dict` | — | 位置参数 | 是 | — |
  | `expected_revision` | `str` | — | 位置参数 | 是 | — |
  | `reason` | `str` | — | 位置参数 | 是 | — |
  | `requester_type` | `str` | `'workbench'` | 位置参数 | 否 | — |
  | `assistant_config` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `propose()`
- **作用**：内部辅助 propose human command（主要调用 `new_id`、`isinstance`、`_store`、`ControlPlane`；返回 propose()）
- **主要调用**：`new_id`、`isinstance`、`_store`、`ControlPlane`、`propose`、`close_thread_resources`


<a id="fn-79"></a>
### `WorkbenchApp.apply_binding`

- **定义**：`def apply_binding(self, binding_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2215`（[查看源码](../../../../../platform/workbench/app.py#L2215)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `binding_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：应用 binding（主要调用 `_binding_path`、`get`、`isinstance`、`_fail`；返回 dict）
- **主要调用**：`_binding_path`、`get`、`isinstance`、`_fail`、`_validate_binding_text`、`_store`、`RevisionReader`、`binding_revision`、`str`、`_propose_human_command`
- **可能抛出**：`_fail`


<a id="fn-80"></a>
### `WorkbenchApp._query_tools`

- **定义**：`def _query_tools(self, store) -> QueryTools`
- **定义位置**：`platform/workbench/app.py:2242`（[查看源码](../../../../../platform/workbench/app.py#L2242)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `store` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `QueryTools`；静态推断 `QueryTools()`
- **作用**：内部辅助 query tools（主要调用 `QueryTools`；返回 QueryTools()）
- **主要调用**：`QueryTools`


<a id="fn-81"></a>
### `WorkbenchApp.list_runs`

- **定义**：`def list_runs(self, limit: int = 100) -> list`
- **定义位置**：`platform/workbench/app.py:2245`（[查看源码](../../../../../platform/workbench/app.py#L2245)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `limit` | `int` | `100` | 位置参数 | 否 | — |

- **输出类型**：标注 `list`；静态推断 `list | 变量 out`
- **作用**：列出 runs（主要调用 `max`、`min`、`int`、`_store`；返回 list/变量 out）
- **主要调用**：`max`、`min`、`int`、`_store`、`_query_tools`、`list_runs`、`list_agents`、`list_workflows`、`get`、`dict`、`Path`、`append`


<a id="fn-82"></a>
### `WorkbenchApp.get_run`

- **定义**：`def get_run(self, run_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:2273`（[查看源码](../../../../../platform/workbench/app.py#L2273)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 base`
- **作用**：获取 run（主要调用 `str`、`_fail`、`_store`、`_query_tools`；返回 变量 base）
- **主要调用**：`str`、`_fail`、`_store`、`_query_tools`、`get_run`、`list_agents`、`get`、`append`、`get_stage`、`to_dict`、`read_run`、`CommandStore`
- **可能抛出**：`_fail`


<a id="fn-83"></a>
### `WorkbenchApp.read_events`

- **定义**：`def read_events(self, *, after: int = 0, run_id: str | None = None, types: list | None = None, limit: int = 500) -> dict`
- **定义位置**：`platform/workbench/app.py:2322`（[查看源码](../../../../../platform/workbench/app.py#L2322)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `after` | `int` | `0` | 仅关键字参数 | 否 | — |
  | `run_id` | `str \| None` | `None` | 仅关键字参数 | 否 | — |
  | `types` | `list \| None` | `None` | 仅关键字参数 | 否 | — |
  | `limit` | `int` | `500` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：读取 events（主要调用 `max`、`int`、`min`、`set`；返回 dict）
- **主要调用**：`max`、`int`、`min`、`set`、`_store`、`read_run`、`read`、`append`、`to_dict`、`len`


<a id="fn-84"></a>
### `WorkbenchApp.event_stats`

- **定义**：`def event_stats(self) -> dict`
- **定义位置**：`platform/workbench/app.py:2353`（[查看源码](../../../../../platform/workbench/app.py#L2353)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 event stats（主要调用 `_store`、`last_seq`、`read`、`min`；返回 dict）
- **主要调用**：`_store`、`last_seq`、`read`、`min`、`max`、`get`、`len`、`dict`、`sorted`、`items`


<a id="fn-85"></a>
### `WorkbenchApp.list_agents`

- **定义**：`def list_agents(self) -> list`
- **定义位置**：`platform/workbench/app.py:2371`（[查看源码](../../../../../platform/workbench/app.py#L2371)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list | 变量 agents`
- **作用**：列出 agents（主要调用 `_store`、`_query_tools`、`list_agents`、`reverse`；返回 list/变量 agents）
- **主要调用**：`_store`、`_query_tools`、`list_agents`、`reverse`


<a id="fn-86"></a>
### `WorkbenchApp.get_agent`

- **定义**：`def get_agent(self, agent_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:2381`（[查看源码](../../../../../platform/workbench/app.py#L2381)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `agent_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `get_agent()`
- **作用**：获取 agent（主要调用 `_store`、`_query_tools`、`get_agent`；返回 get_agent()）
- **主要调用**：`_store`、`_query_tools`、`get_agent`


<a id="fn-87"></a>
### `WorkbenchApp.get_stage`

- **定义**：`def get_stage(self, stage_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:2386`（[查看源码](../../../../../platform/workbench/app.py#L2386)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `get_stage()`
- **作用**：获取 stage（主要调用 `_store`、`_query_tools`、`get_stage`；返回 get_stage()）
- **主要调用**：`_store`、`_query_tools`、`get_stage`


<a id="fn-88"></a>
### `WorkbenchApp.get_artifact_content`

- **定义**：`def get_artifact_content(self, artifact_id: str, payload: dict | None = None) -> dict`
- **定义位置**：`platform/workbench/app.py:2391`（[查看源码](../../../../../platform/workbench/app.py#L2391)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict \| None` | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：获取 artifact content（主要调用 `get`、`_int_arg`、`_store`、`_query_tools`；返回 dict）
- **主要调用**：`get`、`_int_arg`、`_store`、`_query_tools`、`get_artifact_metadata`、`read_artifact_excerpt`


<a id="fn-89"></a>
### `WorkbenchApp.get_artifact_content.<locals>._int_arg`

- **定义**：`def _int_arg(name, default, value)`
- **定义位置**：`platform/workbench/app.py:2396`（[查看源码](../../../../../platform/workbench/app.py#L2396)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `default` | — | — | 位置参数 | 是 | — |
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 default | int`
- **作用**：内部辅助 int arg（主要调用 `isinstance`、`_fail`、`int`；返回 变量 default/int）
- **主要调用**：`isinstance`、`_fail`、`int`
- **可能抛出**：`_fail`


<a id="fn-90"></a>
### `WorkbenchApp._write_demo_binding`

- **定义**：`def _write_demo_binding(self, target: Path, roles) -> Path`
- **定义位置**：`platform/workbench/app.py:2418`（[查看源码](../../../../../platform/workbench/app.py#L2418)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `target` | `Path` | — | 位置参数 | 是 | — |
  | `roles` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 target`
- **作用**：内部辅助 write demo binding（主要调用 `sorted`、`isinstance`、`match`、`Path`；返回 变量 target）
- **主要调用**：`sorted`、`isinstance`、`match`、`Path`、`mkdir`、`write_text`、`join`


<a id="fn-91"></a>
### `WorkbenchApp._demo_binding_for_workflow`

- **定义**：`def _demo_binding_for_workflow(self, workflow_id: str) -> Path`
- **定义位置**：`platform/workbench/app.py:2445`（[查看源码](../../../../../platform/workbench/app.py#L2445)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `_write_demo_binding()`
- **作用**：内部辅助 demo binding for workflow（主要调用 `_workflow_pkg`、`loads`、`isinstance`、`get`；返回 _write_demo_binding()）
- **主要调用**：`_workflow_pkg`、`loads`、`isinstance`、`get`、`_write_demo_binding`


<a id="fn-92"></a>
### `WorkbenchApp._demo_trial`

- **定义**：`def _demo_trial(self, pkg: Path) -> dict`
- **定义位置**：`platform/workbench/app.py:2453`（[查看源码](../../../../../platform/workbench/app.py#L2453)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `pkg` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：离线演练模式下的只读试跑：复用 trial.py 的裁剪逻辑，但注入演练产物。
- **主要调用**：`_load_flow_doc`、`_pick_readonly_node`、`_fail`、`str`、`Path`、`mkdtemp`、`mkdir`、`_build_trimmed_package`、`isinstance`、`get`、`_write_demo_binding`、`_dumps`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
离线演练模式下的只读试跑：复用 trial.py 的裁剪逻辑，但注入演练产物。
```
</details>


<a id="fn-93"></a>
### `WorkbenchApp._prepare_run_params`

- **定义**：`def _prepare_run_params(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2518`（[查看源码](../../../../../platform/workbench/app.py#L2518)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 prepare run params（主要调用 `get`、`_fail`、`_workflow_pkg`、`str`；返回 dict）
- **主要调用**：`get`、`_fail`、`_workflow_pkg`、`str`、`_project_dir`、`_demo_binding_for_workflow`、`_binding_path`、`isinstance`、`items`、`_dumps`、`_demo_outputs_for_package`、`bool`
- **可能抛出**：`_fail`


<a id="fn-94"></a>
### `WorkbenchApp.run_validate`

- **定义**：`def run_validate(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2565`（[查看源码](../../../../../platform/workbench/app.py#L2565)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：运行 validate（主要调用 `_prepare_run_params`、`_store`、`RevisionReader`、`workflow_revision`；返回 dict）
- **主要调用**：`_prepare_run_params`、`_store`、`RevisionReader`、`workflow_revision`、`str`、`_propose_human_command`、`get`、`isinstance`、`bool`


<a id="fn-95"></a>
### `WorkbenchApp.start_run`

- **定义**：`def start_run(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2597`（[查看源码](../../../../../platform/workbench/app.py#L2597)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：启动 run（主要调用 `_prepare_run_params`、`_store`、`RevisionReader`、`workflow_revision`；返回 dict）
- **主要调用**：`_prepare_run_params`、`_store`、`RevisionReader`、`workflow_revision`、`str`、`_propose_human_command`、`get`、`bool`


<a id="fn-96"></a>
### `WorkbenchApp.list_approvals`

- **定义**：`def list_approvals(self) -> dict`
- **定义位置**：`platform/workbench/app.py:2619`（[查看源码](../../../../../platform/workbench/app.py#L2619)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：列出 approvals（主要调用 `_store`、`_query_tools`、`list_pending_approvals`、`get`；返回 dict）
- **主要调用**：`_store`、`_query_tools`、`list_pending_approvals`、`get`、`get_command`、`append`、`CommandStore`、`len`


<a id="fn-97"></a>
### `WorkbenchApp.list_commands`

- **定义**：`def list_commands(self, limit: int = 100) -> dict`
- **定义位置**：`platform/workbench/app.py:2650`（[查看源码](../../../../../platform/workbench/app.py#L2650)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `limit` | `int` | `100` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：列出 commands（主要调用 `_store`、`CommandStore`、`max`、`min`；返回 dict）
- **主要调用**：`_store`、`CommandStore`、`max`、`min`、`int`、`reverse`、`len`


<a id="fn-98"></a>
### `WorkbenchApp.get_command`

- **定义**：`def get_command(self, command_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:2656`（[查看源码](../../../../../platform/workbench/app.py#L2656)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `get_command()`
- **作用**：获取 command（主要调用 `_store`、`_query_tools`、`get_command`；返回 get_command()）
- **主要调用**：`_store`、`_query_tools`、`get_command`


<a id="fn-99"></a>
### `WorkbenchApp.approve`

- **定义**：`def approve(self, approval_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2661`（[查看源码](../../../../../platform/workbench/app.py#L2661)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `approval_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 result`
- **作用**：方法 approve（主要调用 `bool`、`get`、`str`、`_store`；返回 变量 result）
- **主要调用**：`bool`、`get`、`str`、`_store`、`ControlPlane`、`approve`、`execute`、`dict`、`close_thread_resources`


<a id="fn-100"></a>
### `WorkbenchApp.reject`

- **定义**：`def reject(self, approval_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2681`（[查看源码](../../../../../platform/workbench/app.py#L2681)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `approval_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `reject()`
- **作用**：方法 reject（主要调用 `str`、`get`、`_store`、`ControlPlane`；返回 reject()）
- **主要调用**：`str`、`get`、`_store`、`ControlPlane`、`reject`、`close_thread_resources`


<a id="fn-101"></a>
### `WorkbenchApp.execute_command`

- **定义**：`def execute_command(self, command_id: str) -> dict`
- **定义位置**：`platform/workbench/app.py:2690`（[查看源码](../../../../../platform/workbench/app.py#L2690)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `execute()`
- **作用**：执行 command（主要调用 `_store`、`ControlPlane`、`execute`、`close_thread_resources`；返回 execute()）
- **主要调用**：`_store`、`ControlPlane`、`execute`、`close_thread_resources`


<a id="fn-102"></a>
### `WorkbenchApp.cancel_command`

- **定义**：`def cancel_command(self, command_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2698`（[查看源码](../../../../../platform/workbench/app.py#L2698)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `command_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `cancel_command()`
- **作用**：取消 command（主要调用 `str`、`get`、`_store`、`ControlPlane`；返回 cancel_command()）
- **主要调用**：`str`、`get`、`_store`、`ControlPlane`、`cancel_command`、`close_thread_resources`


<a id="fn-103"></a>
### `WorkbenchApp.cancel_run`

- **定义**：`def cancel_run(self, run_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2707`（[查看源码](../../../../../platform/workbench/app.py#L2707)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：取消 run（主要调用 `_store`、`RevisionReader`、`run_revision`、`_propose_human_command`；返回 dict）
- **主要调用**：`_store`、`RevisionReader`、`run_revision`、`_propose_human_command`、`str`、`get`


<a id="fn-104"></a>
### `WorkbenchApp.send_guidance`

- **定义**：`def send_guidance(self, run_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2721`（[查看源码](../../../../../platform/workbench/app.py#L2721)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 send guidance（主要调用 `str`、`get`、`_fail`、`_store`；返回 dict）
- **主要调用**：`str`、`get`、`_fail`、`_store`、`RevisionReader`、`run_revision`、`_propose_human_command`
- **可能抛出**：`_fail`


<a id="fn-105"></a>
### `WorkbenchApp._make_zip`

- **定义**：`def _make_zip(self, folder: Path, zip_path: Path) -> int`
- **定义位置**：`platform/workbench/app.py:2744`（[查看源码](../../../../../platform/workbench/app.py#L2744)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `folder` | `Path` | — | 位置参数 | 是 | — |
  | `zip_path` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `变量 count`
- **作用**：内部辅助 make zip（主要调用 `mkdir`、`ZipFile`、`sorted`、`rglob`；返回 变量 count）
- **主要调用**：`mkdir`、`ZipFile`、`sorted`、`rglob`、`is_file`、`str`、`Path`、`relative_to`、`write`


<a id="fn-106"></a>
### `WorkbenchApp.export_workflow`

- **定义**：`def export_workflow(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2757`（[查看源码](../../../../../platform/workbench/app.py#L2757)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 result`
- **作用**：导出 workflow（主要调用 `_safe_id`、`str`、`get`、`_workflow_pkg`；返回 变量 result）
- **主要调用**：`_safe_id`、`str`、`get`、`_workflow_pkg`、`_slug`、`exists`、`strftime`、`_store`、`export_package`、`bool`、`_make_zip`、`dict`


<a id="fn-107"></a>
### `WorkbenchApp.list_exports`

- **定义**：`def list_exports(self) -> list`
- **定义位置**：`platform/workbench/app.py:2780`（[查看源码](../../../../../platform/workbench/app.py#L2780)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：列出 exports（主要调用 `is_dir`、`sorted`、`iterdir`、`startswith`；返回 变量 out）
- **主要调用**：`is_dir`、`sorted`、`iterdir`、`startswith`、`is_file`、`loads`、`read_text`、`append`、`str`、`get`、`sum`、`stat`


<a id="fn-108"></a>
### `WorkbenchApp.export_zip_path`

- **定义**：`def export_zip_path(self, name: str) -> Path`
- **定义位置**：`platform/workbench/app.py:2808`（[查看源码](../../../../../platform/workbench/app.py#L2808)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `name` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 zip_path`
- **作用**：导出 zip path（主要调用 `_safe_id`、`is_dir`、`_fail`、`is_file`；返回 变量 zip_path）
- **主要调用**：`_safe_id`、`is_dir`、`_fail`、`is_file`、`_make_zip`
- **可能抛出**：`_fail`


<a id="fn-109"></a>
### `WorkbenchApp._resolve_import_path`

- **定义**：`def _resolve_import_path(self, raw_path: str) -> Path`
- **定义位置**：`platform/workbench/app.py:2818`（[查看源码](../../../../../platform/workbench/app.py#L2818)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `raw_path` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 path`
- **作用**：内部辅助 resolve import path（主要调用 `Path`、`str`、`is_absolute`、`resolve`；返回 变量 path）
- **主要调用**：`Path`、`str`、`is_absolute`、`resolve`、`exists`、`_fail`
- **可能抛出**：`_fail`


<a id="fn-110"></a>
### `WorkbenchApp.upload_import`

- **定义**：`def upload_import(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2827`（[查看源码](../../../../../platform/workbench/app.py#L2827)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 upload import（主要调用 `str`、`get`、`isinstance`、`_fail`；返回 dict）
- **主要调用**：`str`、`get`、`isinstance`、`_fail`、`b64decode`、`len`、`_slug`、`Path`、`int`、`time`、`strftime`、`mkdir`
- **可能抛出**：`_fail`


<a id="fn-111"></a>
### `WorkbenchApp.list_imports`

- **定义**：`def list_imports(self) -> list`
- **定义位置**：`platform/workbench/app.py:2897`（[查看源码](../../../../../platform/workbench/app.py#L2897)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：列出 imports（主要调用 `is_dir`、`sorted`、`iterdir`、`startswith`；返回 变量 out）
- **主要调用**：`is_dir`、`sorted`、`iterdir`、`startswith`、`is_file`、`len`、`loads`、`read_text`、`get`、`append`、`str`、`fromtimestamp`


<a id="fn-112"></a>
### `WorkbenchApp.import_inspect`

- **定义**：`def import_inspect(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2928`（[查看源码](../../../../../platform/workbench/app.py#L2928)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：导入 inspect（主要调用 `get`、`_fail`、`_resolve_import_path`、`str`；返回 dict）
- **主要调用**：`get`、`_fail`、`_resolve_import_path`、`str`、`_binding_path`、`_store`、`build_report`、`_demo_trial`、`trial_package`、`bool`
- **可能抛出**：`_fail`


<a id="fn-113"></a>
### `WorkbenchApp.import_install`

- **定义**：`def import_install(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:2981`（[查看源码](../../../../../platform/workbench/app.py#L2981)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 detail`
- **作用**：导入 install（主要调用 `get`、`_fail`、`_resolve_import_path`、`str`；返回 变量 detail）
- **主要调用**：`get`、`_fail`、`_resolve_import_path`、`str`、`is_file`、`validate`、`join`、`_finding_views`、`loads`、`isinstance`、`_safe_id`、`_slug`
- **可能抛出**：`_fail`


<a id="fn-114"></a>
### `WorkbenchApp._local_provider`

- **定义**：`def _local_provider(pid, label = None, *, base_url = None, models = None, model_names = None, auth = 'none', api_key_env = None, source = None, enabled = True, api_key = None, notes = None, auth_header = 'bearer')`
- **定义位置**：`platform/workbench/app.py:3042`（[查看源码](../../../../../platform/workbench/app.py#L3042)）
- **种类与所属**：静态方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pid` | — | — | 位置参数 | 是 | — |
  | `label` | — | `None` | 位置参数 | 否 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `base_url` | — | `None` | 仅关键字参数 | 否 | — |
  | `models` | — | `None` | 仅关键字参数 | 否 | — |
  | `model_names` | — | `None` | 仅关键字参数 | 否 | — |
  | `auth` | — | `'none'` | 仅关键字参数 | 否 | — |
  | `api_key_env` | — | `None` | 仅关键字参数 | 否 | — |
  | `source` | — | `None` | 仅关键字参数 | 否 | — |
  | `enabled` | — | `True` | 仅关键字参数 | 否 | — |
  | `api_key` | — | `None` | 仅关键字参数 | 否 | — |
  | `notes` | — | `None` | 仅关键字参数 | 否 | — |
  | `auth_header` | — | `'bearer'` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 local provider（主要调用 `str`、`_sanitize_local_base_url`、`_unique_strs`、`dict`；返回 dict）
- **主要调用**：`str`、`_sanitize_local_base_url`、`_unique_strs`、`dict`、`bool`、`list`、`isinstance`、`strip`


<a id="fn-115"></a>
### `WorkbenchApp._discover_kimi_local_internal`

- **定义**：`def _discover_kimi_local_internal(self)`
- **定义位置**：`platform/workbench/app.py:3062`（[查看源码](../../../../../platform/workbench/app.py#L3062)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 discover kimi local internal（主要调用 `home`、`get`、`Path`、`append`；返回 dict）
- **主要调用**：`home`、`get`、`Path`、`append`、`next`、`is_file`、`_display_local_path`、`loads`、`read_text`、`isinstance`、`extend`、`str`


<a id="fn-116"></a>
### `WorkbenchApp._discover_zcode_local_internal`

- **定义**：`def _discover_zcode_local_internal(self)`
- **定义位置**：`platform/workbench/app.py:3141`（[查看源码](../../../../../platform/workbench/app.py#L3141)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 discover zcode local internal（主要调用 `home`、`Path`、`get`、`is_file`；返回 dict）
- **主要调用**：`home`、`Path`、`get`、`is_file`、`append`、`_display_local_path`、`loads`、`read_text`、`isinstance`、`str`、`extend`、`_unique_strs`


<a id="fn-117"></a>
### `WorkbenchApp._dsh_official_catalog`

- **定义**：`def _dsh_official_catalog()`
- **定义位置**：`platform/workbench/app.py:3210`（[查看源码](../../../../../platform/workbench/app.py#L3210)）
- **种类与所属**：静态方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `list`
- **作用**：DSH 内置的官方模型目录（deepseek-account / deepseek-official 共用）。

<details><summary>docstring / 说明原文</summary>

```text
DSH 内置的官方模型目录（deepseek-account / deepseek-official 共用）。
```
</details>


<a id="fn-118"></a>
### `WorkbenchApp._discover_dsh_local_internal`

- **定义**：`def _discover_dsh_local_internal(self)`
- **定义位置**：`platform/workbench/app.py:3217`（[查看源码](../../../../../platform/workbench/app.py#L3217)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 discover dsh local internal（主要调用 `home`、`Path`、`get`、`is_dir`；返回 dict）
- **主要调用**：`home`、`Path`、`get`、`is_dir`、`sorted`、`iterdir`、`is_file`、`_parse_simple_yaml`、`read_text`、`isinstance`、`append`、`_display_local_path`


<a id="fn-119"></a>
### `WorkbenchApp._discover_mcode_local_internal`

- **定义**：`def _discover_mcode_local_internal(self)`
- **定义位置**：`platform/workbench/app.py:3356`（[查看源码](../../../../../platform/workbench/app.py#L3356)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 discover mcode local internal（主要调用 `home`、`Path`、`get`、`next`；返回 dict）
- **主要调用**：`home`、`Path`、`get`、`next`、`is_file`、`read_text`、`loads`、`_parse_simple_yaml`、`isinstance`、`_display_local_path`、`items`、`append`


<a id="fn-120"></a>
### `WorkbenchApp._discover_qoder_local_internal`

- **定义**：`def _discover_qoder_local_internal(self)`
- **定义位置**：`platform/workbench/app.py:3434`（[查看源码](../../../../../platform/workbench/app.py#L3434)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 discover qoder local internal（主要调用 `home`、`Path`、`get`、`is_dir`；返回 dict）
- **主要调用**：`home`、`Path`、`get`、`is_dir`、`is_file`、`append`、`_display_local_path`、`loads`、`read_text`、`bool`、`isinstance`、`_unique_strs`


<a id="fn-121"></a>
### `WorkbenchApp._discover_demo_local_internal`

- **定义**：`def _discover_demo_local_internal(self)`
- **定义位置**：`platform/workbench/app.py:3502`（[查看源码](../../../../../platform/workbench/app.py#L3502)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 discover demo local internal（主要调用 `_local_provider`；返回 dict）
- **主要调用**：`_local_provider`


<a id="fn-122"></a>
### `WorkbenchApp._fetch_provider_model_ids`

- **定义**：`def _fetch_provider_model_ids(self, base_url, secret = '', timeout = 3.0, auth_header = 'bearer')`
- **定义位置**：`platform/workbench/app.py:3516`（[查看源码](../../../../../platform/workbench/app.py#L3516)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `base_url` | — | — | 位置参数 | 是 | — |
  | `secret` | — | `''` | 位置参数 | 否 | — |
  | `timeout` | — | `3.0` | 位置参数 | 否 | — |
  | `auth_header` | — | `'bearer'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：供本机配置探测复用：GET /models，返回 (ids, endpoint, error)。
- **主要调用**：`_candidate_model_urls`、`str`、`_assert_url_network_policy`、`Request`、`open`、`read`、`loads`、`decode`、`_extract_models_from_response`、`int`、`getattr`、`redact`

<details><summary>docstring / 说明原文</summary>

```text
供本机配置探测复用：GET /models，返回 (ids, endpoint, error)。
```
</details>


<a id="fn-123"></a>
### `WorkbenchApp._public_local_provider`

- **定义**：`def _public_local_provider(self, provider)`
- **定义位置**：`platform/workbench/app.py:3560`（[查看源码](../../../../../platform/workbench/app.py#L3560)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `provider` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 public local provider（主要调用 `items`、`startswith`；返回 dict）
- **主要调用**：`items`、`startswith`


<a id="fn-124"></a>
### `WorkbenchApp._discover_local_harnesses`

- **定义**：`def _discover_local_harnesses(self, probe_network = False, harness_filter = None, provider_filter = None)`
- **定义位置**：`platform/workbench/app.py:3563`（[查看源码](../../../../../platform/workbench/app.py#L3563)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `probe_network` | — | `False` | 位置参数 | 否 | — |
  | `harness_filter` | — | `None` | 位置参数 | 否 | — |
  | `provider_filter` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：先检测本机 harness：二进制 + 原厂配置 + 可选自动获取模型。
- **主要调用**：`_harness_availability`、`list_harness_profiles`、`get`、`append`、`insert`、`_discover_demo_local_internal`、`_discover_kimi_local_internal`、`_discover_zcode_local_internal`、`_discover_dsh_local_internal`、`_discover_mcode_local_internal`、`_discover_qoder_local_internal`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
先检测本机 harness：二进制 + 原厂配置 + 可选自动获取模型。

probe_network 时可用 harness_filter / provider_filter 只探测指定目标。
返回结构里的 providers 绝不包含密钥值（内部 `_api_key` 已剔除）。
```
</details>


<a id="fn-125"></a>
### `WorkbenchApp._model_family_for_text`

- **定义**：`def _model_family_for_text(self, text: str)`
- **定义位置**：`platform/workbench/app.py:3702`（[查看源码](../../../../../platform/workbench/app.py#L3702)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `text` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 family | None`
- **作用**：内部辅助 model family for text（主要调用 `str`、`any`；返回 变量 family/None）
- **主要调用**：`str`、`any`


<a id="fn-126"></a>
### `WorkbenchApp._model_version_tokens`

- **定义**：`def _model_version_tokens(text: str) -> set`
- **定义位置**：`platform/workbench/app.py:3710`（[查看源码](../../../../../platform/workbench/app.py#L3710)）
- **种类与所属**：静态方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `set`；静态推断 `set`
- **作用**：内部辅助 model version tokens（主要调用 `set`、`findall`、`str`；返回 set）
- **主要调用**：`set`、`findall`、`str`


<a id="fn-127"></a>
### `WorkbenchApp._model_name_for`

- **定义**：`def _model_name_for(self, model_id, harness, provider_id = None)`
- **定义位置**：`platform/workbench/app.py:3713`（[查看源码](../../../../../platform/workbench/app.py#L3713)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `model_id` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider_id` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `str`
- **作用**：内部辅助 model name for（主要调用 `get`、`isinstance`、`str`；返回 str）
- **主要调用**：`get`、`isinstance`、`str`


<a id="fn-128"></a>
### `WorkbenchApp._all_harness_model_candidates`

- **定义**：`def _all_harness_model_candidates(self, harness, provider_id = None)`
- **定义位置**：`platform/workbench/app.py:3722`（[查看源码](../../../../../platform/workbench/app.py#L3722)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `provider_id` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：内部辅助 all harness model candidates（主要调用 `set`、`get`、`isinstance`、`add`；返回 变量 out）
- **主要调用**：`set`、`get`、`isinstance`、`add`、`append`、`str`、`_model_name_for`


<a id="fn-129"></a>
### `WorkbenchApp._pick_model_for_family`

- **定义**：`def _pick_model_for_family(self, harness, family, role_text, provider_id = None)`
- **定义位置**：`platform/workbench/app.py:3743`（[查看源码](../../../../../platform/workbench/app.py#L3743)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `family` | — | — | 位置参数 | 是 | — |
  | `role_text` | — | — | 位置参数 | 是 | — |
  | `provider_id` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `str | bool`
- **作用**：内部辅助 pick model for family（主要调用 `_all_harness_model_candidates`、`dict`、`any`、`str`；返回 str/bool）
- **主要调用**：`_all_harness_model_candidates`、`dict`、`any`、`str`、`_model_version_tokens`、`get`、`enumerate`


<a id="fn-130"></a>
### `WorkbenchApp._pick_default_local_harness`

- **定义**：`def _pick_default_local_harness(self, by_name, exclude_demo = True)`
- **定义位置**：`platform/workbench/app.py:3782`（[查看源码](../../../../../platform/workbench/app.py#L3782)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `by_name` | — | — | 位置参数 | 是 | — |
  | `exclude_demo` | — | `True` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 h | get() | None`
- **作用**：内部辅助 pick default local harness（主要调用 `get`；返回 变量 h/get()/None）
- **主要调用**：`get`


<a id="fn-131"></a>
### `WorkbenchApp._recommend_assignments`

- **定义**：`def _recommend_assignments(self, flow, local = None, current_roles = None)`
- **定义位置**：`platform/workbench/app.py:3796`（[查看源码](../../../../../platform/workbench/app.py#L3796)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `flow` | — | — | 位置参数 | 是 | — |
  | `local` | — | `None` | 位置参数 | 否 | — |
  | `current_roles` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 recommendations`
- **作用**：按优先级给每个角色推荐绑定：
- **主要调用**：`_discover_local_harnesses`、`get`、`isinstance`、`sorted`、`str`、`_model_family_for_text`、`dict`、`join`、`any`、`_pick_default_local_harness`、`next`、`provider_match`

<details><summary>docstring / 说明原文</summary>

```text
按优先级给每个角色推荐绑定：

1. 节点模型家族对应的原厂 harness；
2. 原厂不可用时，回退到本机已安装、模型匹配的其他 harness；
3. 无模型家族时保留现有绑定，或使用本机已配置 harness；
4. 优先读取本地配置里的 provider / model，没有模型时留空由探测补。
```
</details>


<a id="fn-132"></a>
### `WorkbenchApp._recommend_assignments.<locals>.provider_match`

- **定义**：`def provider_match(p)`
- **定义位置**：`platform/workbench/app.py:3874`（[查看源码](../../../../../platform/workbench/app.py#L3874)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `p` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | any()`
- **作用**：函数 provider match（主要调用 `join`、`str`、`get`、`any`；返回 bool/any()）
- **主要调用**：`join`、`str`、`get`、`any`


<a id="fn-133"></a>
### `WorkbenchApp.discover_local_harnesses`

- **定义**：`def discover_local_harnesses(self, payload = None)`
- **定义位置**：`platform/workbench/app.py:3907`（[查看源码](../../../../../platform/workbench/app.py#L3907)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 result`
- **作用**：API：先检测本机 harness，读取原厂配置；可选自动请求各 provider 的 /models。
- **主要调用**：`isinstance`、`bool`、`get`、`str`、`_discover_local_harnesses`、`_now_iso`、`_workflow_pkg`、`loads`、`_recommend_assignments`、`get_catalog`

<details><summary>docstring / 说明原文</summary>

```text
API：先检测本机 harness，读取原厂配置；可选自动请求各 provider 的 /models。
```
</details>


<a id="fn-134"></a>
### `WorkbenchApp.get_catalog`

- **定义**：`def get_catalog(self, _local = None) -> dict`
- **定义位置**：`platform/workbench/app.py:3938`（[查看源码](../../../../../platform/workbench/app.py#L3938)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `_local` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：返回可配置的 harness / provider / model 目录（只读）。
- **主要调用**：`_harness_availability`、`list_providers`、`isinstance`、`_discover_local_harnesses`、`get`、`list_harness_profiles`、`str`、`list`、`insert`、`bool`、`_unique_strs`、`append`

<details><summary>docstring / 说明原文</summary>

```text
返回可配置的 harness / provider / model 目录（只读）。
```
</details>


<a id="fn-135"></a>
### `WorkbenchApp._binding_roles_map`

- **定义**：`def _binding_roles_map(self, binding_id: str | None) -> dict`
- **定义位置**：`platform/workbench/app.py:4031`（[查看源码](../../../../../platform/workbench/app.py#L4031)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `binding_id` | `str \| None` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict | bool`
- **作用**：内部辅助 binding roles map（主要调用 `is_file`、`read_text`、`_validate_binding_text`、`get`；返回 dict/bool）
- **主要调用**：`is_file`、`read_text`、`_validate_binding_text`、`get`


<a id="fn-136"></a>
### `WorkbenchApp.workflow_binding_config`

- **定义**：`def workflow_binding_config(self, workflow_id: str, binding_id: str | None = None, fallback_binding_id: str | None = None) -> dict`
- **定义位置**：`platform/workbench/app.py:4044`（[查看源码](../../../../../platform/workbench/app.py#L4044)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |
  | `binding_id` | `str \| None` | `None` | 位置参数 | 否 | — |
  | `fallback_binding_id` | `str \| None` | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：给工作流画布/运行弹窗返回角色 → Harness/模型配置矩阵。
- **主要调用**：`_workflow_pkg`、`loads`、`isinstance`、`get`、`list_bindings`、`_safe_id`、`str`、`_binding_roles_map`、`_discover_local_harnesses`、`_recommend_assignments`、`items`、`setdefault`

<details><summary>docstring / 说明原文</summary>

```text
给工作流画布/运行弹窗返回角色 → Harness/模型配置矩阵。
```
</details>


<a id="fn-137"></a>
### `WorkbenchApp.configure_workflow_binding`

- **定义**：`def configure_workflow_binding(self, workflow_id: str, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:4139`（[查看源码](../../../../../platform/workbench/app.py#L4139)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `workflow_id` | `str` | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：把工作流转成一份可执行的本机绑定（角色 → harness/provider/model）。
- **主要调用**：`_workflow_pkg`、`loads`、`isinstance`、`get`、`_normalize_assignments`、`_safe_id`、`_slug`、`str`、`is_file`、`read_text`、`_rewrite_binding_assignments`、`_validate_binding_text`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
把工作流转成一份可执行的本机绑定（角色 → harness/provider/model）。

- 目标绑定不存在：校验后新建绑定文件并落审计事件（与新建工作流同口径）。
- 目标绑定已存在：生成 binding.apply_update L2 命令，由人类批准后写盘。
```
</details>


<a id="fn-138"></a>
### `WorkbenchApp._candidate_model_urls`

- **定义**：`def _candidate_model_urls(base_url: str) -> list`
- **定义位置**：`platform/workbench/app.py:4214`（[查看源码](../../../../../platform/workbench/app.py#L4214)）
- **种类与所属**：静态方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `base_url` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list`
- **作用**：内部辅助 candidate model urls（主要调用 `str`、`urlparse`、`_fail`、`len`；返回 list）
- **主要调用**：`str`、`urlparse`、`_fail`、`len`、`endswith`、`search`
- **可能抛出**：`_fail`


<a id="fn-139"></a>
### `WorkbenchApp._extract_models_from_response`

- **定义**：`def _extract_models_from_response(obj) -> list`
- **定义位置**：`platform/workbench/app.py:4234`（[查看源码](../../../../../platform/workbench/app.py#L4234)）
- **种类与所属**：静态方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@staticmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `变量 out`
- **作用**：兼容 OpenAI / 常见网关的 models 响应，返回 [{id, owned_by?}]。
- **主要调用**：`isinstance`、`get`、`set`、`strip`、`add`、`append`、`sort`

<details><summary>docstring / 说明原文</summary>

```text
兼容 OpenAI / 常见网关的 models 响应，返回 [{id, owned_by?}]。
```
</details>


<a id="fn-140"></a>
### `WorkbenchApp._save_detected_provider_profile`

- **定义**：`def _save_detected_provider_profile(self, *, harness: str, provider: str, base_url: str, api_key_env: str, models: list, model_details: list) -> dict`
- **定义位置**：`platform/workbench/app.py:4273`（[查看源码](../../../../../platform/workbench/app.py#L4273)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `harness` | `str` | — | 仅关键字参数 | 是 | — |
  | `provider` | `str` | — | 仅关键字参数 | 是 | — |
  | `base_url` | `str` | — | 仅关键字参数 | 是 | — |
  | `api_key_env` | `str` | — | 仅关键字参数 | 是 | — |
  | `models` | `list` | — | 仅关键字参数 | 是 | — |
  | `model_details` | `list` | — | 仅关键字参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：把探测到的模型写入 provider 档案（不含任何密钥值）。
- **主要调用**：`_safe_id`、`mkdir`、`is_file`、`loads`、`read_text`、`isinstance`、`deepcopy`、`pop`、`get`、`setdefault`、`dict`、`update`

<details><summary>docstring / 说明原文</summary>

```text
把探测到的模型写入 provider 档案（不含任何密钥值）。
```
</details>


<a id="fn-141"></a>
### `WorkbenchApp.detect_provider_models`

- **定义**：`def detect_provider_models(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:4329`（[查看源码](../../../../../platform/workbench/app.py#L4329)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：给定 harness + 供应商 Base URL，一键探测可用模型（默认 OpenAI /models）。
- **主要调用**：`str`、`get`、`_fail`、`_safe_id`、`match`、`is_file`、`loads`、`read_text`、`isinstance`、`_candidate_model_urls`、`strip`、`_assert_url_network_policy`
- **可能抛出**：`_fail`

<details><summary>docstring / 说明原文</summary>

```text
给定 harness + 供应商 Base URL，一键探测可用模型（默认 OpenAI /models）。
```
</details>


<a id="fn-142"></a>
### `WorkbenchApp.plan_provider_switch`

- **定义**：`def plan_provider_switch(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:4472`（[查看源码](../../../../../platform/workbench/app.py#L4472)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：规划 provider switch（主要调用 `str`、`get`、`_fail`、`_binding_path`；返回 dict）
- **主要调用**：`str`、`get`、`_fail`、`_binding_path`、`plan_switch`、`bool`
- **可能抛出**：`_fail`


<a id="fn-143"></a>
### `WorkbenchApp.provider_usage`

- **定义**：`def provider_usage(self) -> dict`
- **定义位置**：`platform/workbench/app.py:4489`（[查看源码](../../../../../platform/workbench/app.py#L4489)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 provider usage（主要调用 `_store`、`read`、`aggregate`；返回 dict）
- **主要调用**：`_store`、`read`、`aggregate`


<a id="fn-144"></a>
### `WorkbenchApp.assistant_query`

- **定义**：`def assistant_query(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:4501`（[查看源码](../../../../../platform/workbench/app.py#L4501)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `handler()`
- **作用**：方法 assistant query（主要调用 `str`、`get`、`isinstance`、`_fail`；返回 handler()）
- **主要调用**：`str`、`get`、`isinstance`、`_fail`、`_store`、`_query_tools`、`handler`
- **可能抛出**：`_fail`


<a id="fn-145"></a>
### `WorkbenchApp.assistant_ask`

- **定义**：`def assistant_ask(self, question: str) -> dict`
- **定义位置**：`platform/workbench/app.py:4529`（[查看源码](../../../../../platform/workbench/app.py#L4529)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `question` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 assistant ask（主要调用 `str`、`_fail`、`lower`、`_store`；返回 dict）
- **主要调用**：`str`、`_fail`、`lower`、`_store`、`_query_tools`、`any`、`list_pending_approvals`、`get`、`append`、`join`、`list_agents`、`len`
- **可能抛出**：`_fail`


<a id="fn-146"></a>
### `WorkbenchApp.assistant_propose`

- **定义**：`def assistant_propose(self, payload: dict) -> dict`
- **定义位置**：`platform/workbench/app.py:4595`（[查看源码](../../../../../platform/workbench/app.py#L4595)）
- **种类与所属**：方法，属于类 `WorkbenchApp`（[WorkbenchApp](app.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `payload` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `propose_platform_command()`
- **作用**：方法 assistant propose（主要调用 `str`、`get`、`_binding_path`、`load_assistant_config`；返回 propose_platform_command()）
- **主要调用**：`str`、`get`、`_binding_path`、`load_assistant_config`、`isinstance`、`_fail`、`_store`、`RevisionReader`、`ControlPlane`、`propose_platform_command`、`close_thread_resources`
- **可能抛出**：`_fail`


<a id="fn-147"></a>
### `io_bytes`

- **定义**：`def io_bytes(data: bytes)`
- **定义位置**：`platform/workbench/app.py:4622`（[查看源码](../../../../../platform/workbench/app.py#L4622)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | `bytes` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `BytesIO()`
- **作用**：小包装：把 bytes 变成 BytesIO（延迟导入，保持标准库零依赖）。
- **主要调用**：`BytesIO`

<details><summary>docstring / 说明原文</summary>

```text
小包装：把 bytes 变成 BytesIO（延迟导入，保持标准库零依赖）。
```
</details>
