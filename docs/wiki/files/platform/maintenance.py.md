# `platform/maintenance.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../platform/maintenance.py) · 行数 613 · 类 0 · 函数/方法 19

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/maintenance.py`
- **语言/类型**：python
- **行数**：613
- **模块用途**：Workbench 维护工具：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Workbench 维护工具：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。

用法（标准库 platform 模块会遮蔽同名包，所以用脚本路径）：

    python3 platform/maintenance.py usage
    python3 platform/maintenance.py verify
    python3 platform/maintenance.py gc --apply
    python3 platform/maintenance.py backup --out /tmp/cafe-backup.zip
    python3 platform/maintenance.py restore --archive /tmp/cafe-backup.zip --workspace /tmp/restore-ws
    python3 platform/maintenance.py rebaseline --project-id default --confirm

所有写操作默认 dry-run（gc）或要求显式确认（restore / rebaseline），不写密钥。
```
</details>

## 依赖导入

`__future__`、`argparse`、`hashlib`、`json`、`os`、`shutil`、`sqlite3`、`sys`、`tempfile`、`time`、`zipfile`、`datetime`、`pathlib`、`gitops`、`core.events`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 32 |
| `PLATFORM_DIR` | — | `Path(__file__).resolve().parent` | 33 |
| `DEFAULT_WORKSPACE` | — | `ROOT / 'workbench_data'` | 44 |
| `BACKUP_FORMAT` | — | `'cafe.backup'` | 45 |
| `BACKUP_SCHEMA` | — | `1` | 46 |
| `MAX_RESTORE_BYTES` | — | `2 * 1024 * 1024 * 1024` | 47 |
| `__all__` | — | `['default_workspace', 'disk_usage', 'verify_workspace', 'write_chain_anchor', 'gc_workspa…` | 49 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `default_workspace`

- **定义**：`def default_workspace() -> Path`
- **定义位置**：`platform/maintenance.py:61`（[查看源码](../../../../platform/maintenance.py#L61)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `Path`；静态推断 `变量 DEFAULT_WORKSPACE`
- **作用**：函数 default workspace（返回 变量 DEFAULT_WORKSPACE）


<a id="fn-1"></a>
### `_sha256_file`

- **定义**：`def _sha256_file(path: Path) -> tuple[int, str]`
- **定义位置**：`platform/maintenance.py:65`（[查看源码](../../../../platform/maintenance.py#L65)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple[int, str]`；静态推断 `tuple`
- **作用**：内部辅助 sha256 file（主要调用 `sha256`、`open`、`read`、`len`；返回 tuple）
- **主要调用**：`sha256`、`open`、`read`、`len`、`update`、`hexdigest`


<a id="fn-2"></a>
### `_canonical_digest`

- **定义**：`def _canonical_digest(obj) -> str`
- **定义位置**：`platform/maintenance.py:78`（[查看源码](../../../../platform/maintenance.py#L78)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：内部辅助 canonical digest（主要调用 `dumps`、`sha256`、`encode`；返回 表达式）
- **主要调用**：`dumps`、`sha256`、`encode`


<a id="fn-3"></a>
### `_safe_arcname`

- **定义**：`def _safe_arcname(name: str) -> str`
- **定义位置**：`platform/maintenance.py:83`（[查看源码](../../../../platform/maintenance.py#L83)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：内部辅助 safe arcname（主要调用 `str`、`PurePosixPath`、`startswith`、`any`；返回 join()）
- **主要调用**：`str`、`PurePosixPath`、`startswith`、`any`、`ValueError`、`len`、`join`
- **可能抛出**：`ValueError`


<a id="fn-4"></a>
### `_within`

- **定义**：`def _within(base: Path, target: Path) -> bool`
- **定义位置**：`platform/maintenance.py:93`（[查看源码](../../../../platform/maintenance.py#L93)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `base` | `Path` | — | 位置参数 | 是 | — |
  | `target` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：内部辅助 within（主要调用 `commonpath`、`str`、`resolve`；返回 bool）
- **主要调用**：`commonpath`、`str`、`resolve`


<a id="fn-5"></a>
### `_looks_like_workspace`

- **定义**：`def _looks_like_workspace(workspace: Path) -> bool`
- **定义位置**：`platform/maintenance.py:100`（[查看源码](../../../../platform/maintenance.py#L100)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `workspace` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `any()`
- **作用**：内部辅助 looks like workspace（主要调用 `any`；返回 any()）
- **主要调用**：`any`


<a id="fn-6"></a>
### `disk_usage`

- **定义**：`def disk_usage(workspace = None) -> dict`
- **定义位置**：`platform/maintenance.py:107`（[查看源码](../../../../platform/maintenance.py#L107)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `workspace` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 report`
- **作用**：函数 disk usage（主要调用 `Path`、`default_workspace`、`str`、`is_dir`；返回 变量 report）
- **主要调用**：`Path`、`default_workspace`、`str`、`is_dir`、`items`、`is_file`、`stat`、`rglob`、`is_symlink`、`exists`、`sum`、`values`


<a id="fn-7"></a>
### `verify_workspace`

- **定义**：`def verify_workspace(workspace = None, anchor_path = None) -> dict`
- **定义位置**：`platform/maintenance.py:149`（[查看源码](../../../../platform/maintenance.py#L149)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `workspace` | — | `None` | 位置参数 | 否 | — |
  | `anchor_path` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：核验 workspace（主要调用 `Path`、`default_workspace`、`EventStore`、`verify`；返回 dict）
- **主要调用**：`Path`、`default_workspace`、`EventStore`、`verify`、`close`、`str`、`is_dir`、`sorted`、`iterdir`、`verify_project_manifest`、`is_file`、`loads`


<a id="fn-8"></a>
### `write_chain_anchor`

- **定义**：`def write_chain_anchor(workspace = None, out_path = None) -> dict`
- **定义位置**：`platform/maintenance.py:197`（[查看源码](../../../../platform/maintenance.py#L197)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `workspace` | — | `None` | 位置参数 | 否 | — |
  | `out_path` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：导出事件哈希链链头锚点；默认写到 data/event_chain_anchor.json。
- **主要调用**：`Path`、`default_workspace`、`EventStore`、`write_chain_anchor`、`close`、`str`

<details><summary>docstring / 说明原文</summary>

```text
导出事件哈希链链头锚点；默认写到 data/event_chain_anchor.json。
```
</details>


<a id="fn-9"></a>
### `_candidate_size`

- **定义**：`def _candidate_size(path: Path) -> int`
- **定义位置**：`platform/maintenance.py:213`（[查看源码](../../../../platform/maintenance.py#L213)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `int`；静态推断 `属性 path.stat().st_size | 变量 total`
- **作用**：内部辅助 candidate size（主要调用 `is_file`、`stat`、`rglob`、`is_symlink`；返回 属性 path.stat().st_size/变量 total）
- **主要调用**：`is_file`、`stat`、`rglob`、`is_symlink`


<a id="fn-10"></a>
### `gc_workspace`

- **定义**：`def gc_workspace(workspace = None, *, keep_import_days = 7, keep_export_days = 30, keep_run_days = None, stale_temp_hours = 24, apply = False) -> dict`
- **定义位置**：`platform/maintenance.py:226`（[查看源码](../../../../platform/maintenance.py#L226)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `workspace` | — | `None` | 位置参数 | 否 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `keep_import_days` | — | `7` | 仅关键字参数 | 否 | — |
  | `keep_export_days` | — | `30` | 仅关键字参数 | 否 | — |
  | `keep_run_days` | — | `None` | 仅关键字参数 | 否 | — |
  | `stale_temp_hours` | — | `24` | 仅关键字参数 | 否 | — |
  | `apply` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：只清理明确的缓存/过期导入导出/孤儿临时目录；不删事实库与已登记产物。
- **主要调用**：`Path`、`default_workspace`、`time`、`sorted`、`stat`、`consider`、`iterdir`、`is_dir`、`rglob`、`any`、`startswith`、`append`

<details><summary>docstring / 说明原文</summary>

```text
只清理明确的缓存/过期导入导出/孤儿临时目录；不删事实库与已登记产物。
```
</details>


<a id="fn-11"></a>
### `gc_workspace.<locals>.consider`

- **定义**：`def consider(path: Path, reason: str)`
- **定义位置**：`platform/maintenance.py:233`（[查看源码](../../../../platform/maintenance.py#L233)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `Path` | — | 位置参数 | 是 | — |
  | `reason` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 consider（主要调用 `exists`、`_within`、`stat`、`append`）
- **主要调用**：`exists`、`_within`、`stat`、`append`、`str`、`_candidate_size`、`round`


<a id="fn-12"></a>
### `_snapshot_sqlite`

- **定义**：`def _snapshot_sqlite(src: Path, dst: Path) -> None`
- **定义位置**：`platform/maintenance.py:325`（[查看源码](../../../../platform/maintenance.py#L325)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `src` | `Path` | — | 位置参数 | 是 | — |
  | `dst` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 snapshot sqlite（主要调用 `mkdir`、`connect`、`str`、`backup`）
- **主要调用**：`mkdir`、`connect`、`str`、`backup`、`close`


<a id="fn-13"></a>
### `_collect_backup_files`

- **定义**：`def _collect_backup_files(ws: Path, *, include_runs = False, include_artifacts = False)`
- **定义位置**：`platform/maintenance.py:338`（[查看源码](../../../../platform/maintenance.py#L338)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ws` | `Path` | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `include_runs` | — | `False` | 仅关键字参数 | 否 | — |
  | `include_artifacts` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 items`
- **作用**：返回 [(arcname, Path)]；platform.db 单独用 SQLite backup 生成快照。
- **主要调用**：`append`、`is_dir`、`sorted`、`rglob`、`is_file`、`is_symlink`、`relative_to`

<details><summary>docstring / 说明原文</summary>

```text
返回 [(arcname, Path)]；platform.db 单独用 SQLite backup 生成快照。
```
</details>


<a id="fn-14"></a>
### `backup_workspace`

- **定义**：`def backup_workspace(workspace = None, out_path = None, *, include_runs = False, include_artifacts = False) -> dict`
- **定义位置**：`platform/maintenance.py:363`（[查看源码](../../../../platform/maintenance.py#L363)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `workspace` | — | `None` | 位置参数 | 否 | — |
  | `out_path` | — | `None` | 位置参数 | 否 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `include_runs` | — | `False` | 仅关键字参数 | 否 | — |
  | `include_artifacts` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：备份 workspace（主要调用 `Path`、`default_workspace`、`is_dir`、`FileNotFoundError`；返回 dict）
- **主要调用**：`Path`、`default_workspace`、`is_dir`、`FileNotFoundError`、`ValueError`、`mkdir`、`mkdtemp`、`is_file`、`_snapshot_sqlite`、`append`、`extend`、`_collect_backup_files`
- **可能抛出**：`FileNotFoundError`、`ValueError`


<a id="fn-15"></a>
### `restore_backup`

- **定义**：`def restore_backup(archive, workspace = None, *, force = False) -> dict`
- **定义位置**：`platform/maintenance.py:425`（[查看源码](../../../../platform/maintenance.py#L425)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `archive` | — | — | 位置参数 | 是 | — |
  | `workspace` | — | `None` | 位置参数 | 否 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `force` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：恢复 backup（主要调用 `Path`、`default_workspace`、`is_file`、`FileNotFoundError`；返回 dict）
- **主要调用**：`Path`、`default_workspace`、`is_file`、`FileNotFoundError`、`exists`、`any`、`iterdir`、`ValueError`、`mkdtemp`、`ZipFile`、`namelist`、`loads`
- **可能抛出**：`FileNotFoundError`、`ValueError`


<a id="fn-16"></a>
### `rebaseline_project`

- **定义**：`def rebaseline_project(workspace = None, project_id = 'default', *, confirm = False, allow_secrets = False, message = 'chore: model-cafe rebaseline') -> dict`
- **定义位置**：`platform/maintenance.py:503`（[查看源码](../../../../platform/maintenance.py#L503)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `workspace` | — | `None` | 位置参数 | 否 | — |
  | `project_id` | — | `'default'` | 位置参数 | 否 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `confirm` | — | `False` | 仅关键字参数 | 否 | — |
  | `allow_secrets` | — | `False` | 仅关键字参数 | 否 | — |
  | `message` | — | `'chore: model-cafe rebaseline'` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 result`
- **作用**：函数 rebaseline project（主要调用 `ValueError`、`Path`、`default_workspace`、`is_dir`；返回 变量 result）
- **主要调用**：`ValueError`、`Path`、`default_workspace`、`is_dir`、`FileNotFoundError`、`rebaseline_project`、`str`、`get`、`now`、`mkdir`、`with_suffix`、`write_text`
- **可能抛出**：`ValueError`、`FileNotFoundError`


<a id="fn-17"></a>
### `_build_parser`

- **定义**：`def _build_parser()`
- **定义位置**：`platform/maintenance.py:537`（[查看源码](../../../../platform/maintenance.py#L537)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `变量 parser`
- **作用**：内部辅助 build parser（主要调用 `ArgumentParser`、`add_argument`、`str`、`default_workspace`；返回 变量 parser）
- **主要调用**：`ArgumentParser`、`add_argument`、`str`、`default_workspace`、`add_subparsers`、`add_parser`


<a id="fn-18"></a>
### `main`

- **定义**：`def main(argv = None) -> int`
- **定义位置**：`platform/maintenance.py:574`（[查看源码](../../../../platform/maintenance.py#L574)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：函数 main（主要调用 `_build_parser`、`disk_usage`、`verify_workspace`、`write_chain_anchor`；返回 int）
- **主要调用**：`_build_parser`、`disk_usage`、`verify_workspace`、`write_chain_anchor`、`gc_workspace`、`backup_workspace`、`restore_backup`、`rebaseline_project`、`ValueError`、`print`、`dumps`、`str`
- **可能抛出**：`ValueError`
