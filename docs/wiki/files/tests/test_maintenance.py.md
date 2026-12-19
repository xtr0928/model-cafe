# `tests/test_maintenance.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_maintenance.py) · 行数 150 · 类 1 · 函数/方法 5

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_maintenance.py`
- **语言/类型**：python
- **行数**：150
- **模块用途**：维护工具验收：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
维护工具验收：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`sys`、`tempfile`、`time`、`unittest`、`zipfile`、`pathlib`、`maintenance`、`core.errors`、`core.events`、`workbench.app`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 15 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 16 |

## 类与继承

<a id="cls-0"></a>
### `MaintenanceTest`

- **定义位置**：`tests/test_maintenance.py:26`（[查看源码](../../../../tests/test_maintenance.py#L26)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_maintenance.py`](test_maintenance.py.md)
- **作用**：类 `MaintenanceTest`
- **方法**（5）：`setUp`、`test_usage_verify_and_backup_restore`、`test_gc_dry_run_and_apply_only_touches_expired_imports`、`test_event_chain_anchor_export_and_verify`、`test_rebaseline_scans_secrets_and_updates_anchor`


## 函数与方法

<a id="fn-0"></a>
### `MaintenanceTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_maintenance.py:27`（[查看源码](../../../../tests/test_maintenance.py#L27)）
- **种类与所属**：方法，属于类 `MaintenanceTest`（[MaintenanceTest](test_maintenance.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `Path`、`mkdtemp`、`addCleanup`、`WorkbenchApp`）
- **主要调用**：`Path`、`mkdtemp`、`addCleanup`、`WorkbenchApp`


<a id="fn-1"></a>
### `MaintenanceTest.test_usage_verify_and_backup_restore`

- **定义**：`def test_usage_verify_and_backup_restore(self)`
- **定义位置**：`tests/test_maintenance.py:33`（[查看源码](../../../../tests/test_maintenance.py#L33)）
- **种类与所属**：方法，属于类 `MaintenanceTest`（[MaintenanceTest](test_maintenance.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：usage verify and backup restore；调用 disk_usage、assertTrue、assertGreaterEqual
- **主要调用**：`disk_usage`、`assertTrue`、`assertGreaterEqual`、`verify_workspace`、`backup_workspace`、`ZipFile`、`assertIn`、`namelist`、`loads`、`read`、`assertEqual`、`startswith`


<a id="fn-2"></a>
### `MaintenanceTest.test_gc_dry_run_and_apply_only_touches_expired_imports`

- **定义**：`def test_gc_dry_run_and_apply_only_touches_expired_imports(self)`
- **定义位置**：`tests/test_maintenance.py:66`（[查看源码](../../../../tests/test_maintenance.py#L66)）
- **种类与所属**：方法，属于类 `MaintenanceTest`（[MaintenanceTest](test_maintenance.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gc dry run and apply only touches expired imports；调用 mkdir、time、utime
- **主要调用**：`mkdir`、`time`、`utime`、`gc_workspace`、`assertTrue`、`assertIn`、`str`、`resolve`、`assertNotIn`、`exists`、`assertFalse`


<a id="fn-3"></a>
### `MaintenanceTest.test_event_chain_anchor_export_and_verify`

- **定义**：`def test_event_chain_anchor_export_and_verify(self)`
- **定义位置**：`tests/test_maintenance.py:90`（[查看源码](../../../../tests/test_maintenance.py#L90)）
- **种类与所属**：方法，属于类 `MaintenanceTest`（[MaintenanceTest](test_maintenance.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：event chain anchor export and verify；调用 EventStore、range、append
- **主要调用**：`EventStore`、`range`、`append`、`close`、`write_chain_anchor`、`assertTrue`、`is_file`、`verify_workspace`、`loads`、`read_text`、`write_text`、`dumps`


<a id="fn-4"></a>
### `MaintenanceTest.test_rebaseline_scans_secrets_and_updates_anchor`

- **定义**：`def test_rebaseline_scans_secrets_and_updates_anchor(self)`
- **定义位置**：`tests/test_maintenance.py:115`（[查看源码](../../../../tests/test_maintenance.py#L115)）
- **种类与所属**：方法，属于类 `MaintenanceTest`（[MaintenanceTest](test_maintenance.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：rebaseline scans secrets and updates anchor；调用 create_project、assertTrue、is_file
- **主要调用**：`create_project`、`assertTrue`、`is_file`、`assertFalse`、`verify_project`、`rebaseline_project`、`assertNotEqual`、`assertRaises`、`assertIn`、`assertNotIn`、`dumps`、`to_dict`
