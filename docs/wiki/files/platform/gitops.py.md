# `platform/gitops.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../platform/gitops.py) · 行数 829 · 类 4 · 函数/方法 27

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/gitops.py`
- **语言/类型**：python
- **行数**：829
- **模块用途**：项目初始化与版本基线。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
项目初始化与版本基线。

契约：M2-架构契约与分工.md 第 6 节（对应 v6 第 5.0 节）。

规则要点：
- 只用 Python 3.13 标准库；所有 git 调用走 subprocess 的 argv 数组，不拼 shell。
- 提交身份只写仓库级配置（git config --local），绝不写全局配置。
- 已在仓库且工作区脏：默认拒绝（PlatformError / PRECONDITION_FAILED），
  显式 allow_dirty=True 才继续，脏路径只登记，不替用户提交。
- 不 rebase、不 amend、不动用户已有仓库的历史。

TODO: platform/core/errors.py 由 T1 提供。本模块优先按包路径导入 core.errors；
      导入不到时回退到同名的本地等价实现，保证本模块可独立运行。
      T1 落地后应走真实实现（分类与接口完全一致）。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`importlib.util`、`json`、`os`、`re`、`shutil`、`subprocess`、`sys`、`time`、`dataclasses`、`enum`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['ErrorCategory', 'PlatformError', 'RepoState', 'Baseline', 'GITIGNORE_ENTRIES', 'PROJECT…` | 34 |
| `GITIGNORE_ENTRIES` | — | `('.cafe/', '.model-cafe/', 'runs/', 'snapshots/', 'data/', 'node_modules/', '__pycache__/…` | 123 |
| `PLATFORM_DEFAULT_IDENTITY` | — | `('model-cafe', 'model-cafe@localhost')` | 143 |
| `BASELINE_COMMIT_MESSAGE` | — | `'chore: model-cafe baseline'` | 146 |
| `PROJECT_MANIFEST_NAME` | — | `'PROJECT.sha256.json'` | 149 |
| `PROJECT_MANIFEST_SCHEMA` | — | `1` | 150 |
| `_SECRET_SCAN_RULES` | — | `(('private_key_block', re.compile('-----BEGIN [A-Z ]*PRIVATE KEY-----')), ('sk_style_key'…` | 438 |
| `_BINARY_SCAN_SUFFIXES` | — | `frozenset({'.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico', '.pdf', '.zip', '.gz', '.tar…` | 451 |

## 类与继承

<a id="cls-0"></a>
### `_fallback_errors.<locals>.ErrorCategory`

- **定义位置**：`platform/gitops.py:82`（[查看源码](../../../../platform/gitops.py#L82)）
- **继承自**：`str`、`Enum`
- **所属文件**：[`platform/gitops.py`](gitops.py.md)
- **作用**：类 `_fallback_errors.<locals>.ErrorCategory`
- **类属性/常量**：`PRECONDITION_FAILED` = `'precondition_failed'`、`VERSION_INCOMPATIBLE` = `'version_incompatible'`、`AUTH_FAILED` = `'auth_failed'`、`PROTOCOL_ERROR` = `'protocol_error'`、`MODEL_ERROR` = `'model_error'`、`USAGE_LIMIT` = `'usage_limit'`、`PROCESS_LOST` = `'process_lost'`、`TIMEOUT` = `'timeout'`、`CANCELLED` = `'cancelled'`、`PERMISSION_DENIED` = `'permission_denied'`、`IO_ERROR` = `'io_error'`、`INTERNAL` = `'internal'`
- **方法**：无


<a id="cls-1"></a>
### `_fallback_errors.<locals>.PlatformError`

- **定义位置**：`platform/gitops.py:96`（[查看源码](../../../../platform/gitops.py#L96)）
- **继承自**：`Exception`
- **所属文件**：[`platform/gitops.py`](gitops.py.md)
- **作用**：类 `_fallback_errors.<locals>.PlatformError`
- **方法**（2）：`__init__`、`to_dict`


<a id="cls-2"></a>
### `RepoState`

- **定义位置**：`platform/gitops.py:154`（[查看源码](../../../../platform/gitops.py#L154)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/gitops.py`](gitops.py.md)
- **作用**：类 `RepoState`
- **类属性/常量**：`is_repo` = `bool`、`head` = `str | None`、`branch` = `str | None`、`clean` = `bool`、`dirty_paths` = `list[str]`、`git_version` = `str`
- **方法**：无


<a id="cls-3"></a>
### `Baseline`

- **定义位置**：`platform/gitops.py:164`（[查看源码](../../../../platform/gitops.py#L164)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/gitops.py`](gitops.py.md)
- **作用**：类 `Baseline`
- **类属性/常量**：`created_repo` = `bool`、`baseline_commit` = `str | None`、`branch` = `str | None`、`dirty_paths` = `list[str]`、`identity` = `dict`、`gitignore_written` = `bool`、`gitignore_appended` = `list[str]`、`gitignore_missing` = `list[str]`、`manifest_path` = `str | None`、`manifest_sha256` = `str | None`、`manifest_files` = `int`
- **方法**：无


## 函数与方法

<a id="fn-0"></a>
### `_load_errors`

- **定义**：`def _load_errors()`
- **定义位置**：`platform/gitops.py:55`（[查看源码](../../../../platform/gitops.py#L55)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple | _fallback_errors()`
- **作用**：内部辅助 load errors（主要调用 `Path`、`is_file`、`spec_from_file_location`、`str`；返回 tuple/_fallback_errors()）
- **主要调用**：`Path`、`is_file`、`spec_from_file_location`、`str`、`module_from_spec`、`setdefault`、`exec_module`、`_fallback_errors`


<a id="fn-1"></a>
### `_fallback_errors`

- **定义**：`def _fallback_errors()`
- **定义位置**：`platform/gitops.py:81`（[查看源码](../../../../platform/gitops.py#L81)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 fallback errors（返回 tuple）


<a id="fn-2"></a>
### `_fallback_errors.<locals>.PlatformError.__init__`

- **定义**：`def __init__(self, category, message, *, retryable = False, details = None)`
- **定义位置**：`platform/gitops.py:97`（[查看源码](../../../../platform/gitops.py#L97)）
- **种类与所属**：方法，属于类 `_fallback_errors.<locals>.PlatformError`（[_fallback_errors.<locals>.PlatformError](gitops.py.md#cls-1)）；类基类：`Exception`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `category` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `retryable` | — | `False` | 仅关键字参数 | 否 | — |
  | `details` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `_fallback_errors.<locals>.PlatformError` 实例
- **主要调用**：`super`、`dict`


<a id="fn-3"></a>
### `_fallback_errors.<locals>.PlatformError.to_dict`

- **定义**：`def to_dict(self)`
- **定义位置**：`platform/gitops.py:104`（[查看源码](../../../../platform/gitops.py#L104)）
- **种类与所属**：方法，属于类 `_fallback_errors.<locals>.PlatformError`（[_fallback_errors.<locals>.PlatformError](gitops.py.md#cls-1)）；类基类：`Exception`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 to dict（返回 dict）


<a id="fn-4"></a>
### `_git`

- **定义**：`def _git(args, cwd, *, check = True)`
- **定义位置**：`platform/gitops.py:182`（[查看源码](../../../../platform/gitops.py#L182)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `check` | — | `True` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 proc`
- **作用**：执行 git 命令。argv 数组形式，不经 shell。
- **主要调用**：`str`、`run`、`PlatformError`、`join`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
执行 git 命令。argv 数组形式，不经 shell。
```
</details>


<a id="fn-5"></a>
### `_abs_dir`

- **定义**：`def _abs_dir(path) -> Path`
- **定义位置**：`platform/gitops.py:219`（[查看源码](../../../../platform/gitops.py#L219)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 p`
- **作用**：把入参转成绝对目录路径；不存在则报 IO_ERROR。
- **主要调用**：`Path`、`is_absolute`、`cwd`、`normpath`、`str`、`is_dir`、`PlatformError`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
把入参转成绝对目录路径；不存在则报 IO_ERROR。
```
</details>


<a id="fn-6"></a>
### `_abs_path`

- **定义**：`def _abs_path(path) -> Path`
- **定义位置**：`platform/gitops.py:234`（[查看源码](../../../../platform/gitops.py#L234)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `Path`
- **作用**：内部辅助 abs path（主要调用 `Path`、`is_absolute`、`cwd`、`normpath`；返回 Path）
- **主要调用**：`Path`、`is_absolute`、`cwd`、`normpath`、`str`


<a id="fn-7"></a>
### `_git_version`

- **定义**：`def _git_version() -> str`
- **定义位置**：`platform/gitops.py:241`（[查看源码](../../../../platform/gitops.py#L241)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：内部辅助 git version（主要调用 `_git`、`cwd`；返回 表达式）
- **主要调用**：`_git`、`cwd`


<a id="fn-8"></a>
### `_unquote_path`

- **定义**：`def _unquote_path(value: str) -> str`
- **定义位置**：`platform/gitops.py:246`（[查看源码](../../../../platform/gitops.py#L246)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join() | 变量 value`
- **作用**：git 对含特殊字符的路径会加引号与转义，这里做还原。
- **主要调用**：`len`、`startswith`、`endswith`、`append`、`chr`、`int`、`join`

<details><summary>docstring / 说明原文</summary>

```text
git 对含特殊字符的路径会加引号与转义，这里做还原。
```
</details>


<a id="fn-9"></a>
### `_status_paths`

- **定义**：`def _status_paths(repo_dir) -> list[str]`
- **定义位置**：`platform/gitops.py:291`（[查看源码](../../../../platform/gitops.py#L291)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list[str]`；静态推断 `list | 变量 paths`
- **作用**：git status --porcelain 的路径列表（含未跟踪文件，仓库相对路径）。
- **主要调用**：`_git`、`strip`、`len`、`split`、`append`、`_unquote_path`

<details><summary>docstring / 说明原文</summary>

```text
git status --porcelain 的路径列表（含未跟踪文件，仓库相对路径）。
```
</details>


<a id="fn-10"></a>
### `detect`

- **定义**：`def detect(path, *, own_root = False) -> RepoState`
- **定义位置**：`platform/gitops.py:311`（[查看源码](../../../../platform/gitops.py#L311)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `own_root` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `RepoState`；静态推断 `RepoState()`
- **作用**：检测目录是否在 git 仓库里；已在仓库则记录 HEAD、分支与脏文件。
- **主要调用**：`_abs_dir`、`_git_version`、`_git`、`RepoState`、`realpath`、`strip`、`str`、`_status_paths`

<details><summary>docstring / 说明原文</summary>

```text
检测目录是否在 git 仓库里；已在仓库则记录 HEAD、分支与脏文件。

own_root=True 时要求该目录本身就是仓库根（目录下有自己的 .git），
用于项目级基线：避免把外层仓库误当成项目自己的版本控制。
```
</details>


<a id="fn-11"></a>
### `_missing_gitignore_entries`

- **定义**：`def _missing_gitignore_entries(repo_dir) -> list[str]`
- **定义位置**：`platform/gitops.py:353`（[查看源码](../../../../platform/gitops.py#L353)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list[str]`；静态推断 `list | list/生成器`
- **作用**：只读地算出 .gitignore 里缺失的固定条目；文件不存在则全部缺失。
- **主要调用**：`exists`、`list`、`read_text`、`strip`、`splitlines`

<details><summary>docstring / 说明原文</summary>

```text
只读地算出 .gitignore 里缺失的固定条目；文件不存在则全部缺失。
```
</details>


<a id="fn-12"></a>
### `_write_gitignore`

- **定义**：`def _write_gitignore(repo_dir) -> tuple[bool, list[str]]`
- **定义位置**：`platform/gitops.py:363`（[查看源码](../../../../platform/gitops.py#L363)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple[bool, list[str]]`；静态推断 `tuple`
- **作用**：只对平台自己初始化的仓库调用：返回 (是否整份写入, 追加的条目)。
- **主要调用**：`exists`、`write_text`、`join`、`read_text`、`strip`、`splitlines`、`endswith`、`open`、`write`

<details><summary>docstring / 说明原文</summary>

```text
只对平台自己初始化的仓库调用：返回 (是否整份写入, 追加的条目)。

文件不存在则整份写入；已存在则不覆盖用户内容，只追加缺失条目。
```
</details>


<a id="fn-13"></a>
### `_ensure_identity`

- **定义**：`def _ensure_identity(repo_dir, name, email) -> dict`
- **定义位置**：`platform/gitops.py:385`（[查看源码](../../../../platform/gitops.py#L385)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo_dir` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `email` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 ensure identity（主要调用 `_git`、`bool`、`strip`；返回 dict）
- **主要调用**：`_git`、`bool`、`strip`


<a id="fn-14"></a>
### `_init_repo`

- **定义**：`def _init_repo(repo_dir) -> None`
- **定义位置**：`platform/gitops.py:406`（[查看源码](../../../../platform/gitops.py#L406)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 init repo（主要调用 `_git`）
- **主要调用**：`_git`


<a id="fn-15"></a>
### `_tracked_paths`

- **定义**：`def _tracked_paths(repo_dir) -> list[str]`
- **定义位置**：`platform/gitops.py:414`（[查看源码](../../../../platform/gitops.py#L414)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list[str]`；静态推断 `sorted()`
- **作用**：git 索引里的文件路径（已 git add 的内容），按字典序稳定排序。
- **主要调用**：`_git`、`sorted`

<details><summary>docstring / 说明原文</summary>

```text
git 索引里的文件路径（已 git add 的内容），按字典序稳定排序。
```
</details>


<a id="fn-16"></a>
### `_file_sha256`

- **定义**：`def _file_sha256(path: Path) -> tuple[int, str]`
- **定义位置**：`platform/gitops.py:420`（[查看源码](../../../../platform/gitops.py#L420)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `Path` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple[int, str]`；静态推断 `tuple`
- **作用**：计算单个项目文件的 (bytes, sha256)。符号链接按链接目标文本计算。
- **主要调用**：`is_symlink`、`readlink`、`len`、`sha256`、`open`、`read`、`update`、`hexdigest`

<details><summary>docstring / 说明原文</summary>

```text
计算单个项目文件的 (bytes, sha256)。符号链接按链接目标文本计算。
```
</details>


<a id="fn-17"></a>
### `scan_project_secrets`

- **定义**：`def scan_project_secrets(path, tracked_paths = None) -> list[dict]`
- **定义位置**：`platform/gitops.py:457`（[查看源码](../../../../platform/gitops.py#L457)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `tracked_paths` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `list[dict]`；静态推断 `变量 findings`
- **作用**：扫描项目文件中的疑似密钥；返回 [{path, rules}]，绝不把密钥值写进结果。
- **主要调用**：`_abs_dir`、`sorted`、`rglob`、`is_file`、`relative_to`、`append`、`is_symlink`、`lower`、`stat`、`read_text`、`search`

<details><summary>docstring / 说明原文</summary>

```text
扫描项目文件中的疑似密钥；返回 [{path, rules}]，绝不把密钥值写进结果。
```
</details>


<a id="fn-18"></a>
### `_manifest_digest`

- **定义**：`def _manifest_digest(files: list[dict]) -> str`
- **定义位置**：`platform/gitops.py:490`（[查看源码](../../../../platform/gitops.py#L490)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `files` | `list[dict]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：内部辅助 manifest digest（主要调用 `dumps`、`sha256`；返回 表达式）
- **主要调用**：`dumps`、`sha256`


<a id="fn-19"></a>
### `_write_project_manifest`

- **定义**：`def _write_project_manifest(repo_dir, project_id = None) -> dict`
- **定义位置**：`platform/gitops.py:497`（[查看源码](../../../../platform/gitops.py#L497)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo_dir` | — | — | 位置参数 | 是 | — |
  | `project_id` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 manifest`
- **作用**：为已暂存的项目文件生成 PROJECT.sha256.json（不含清单自身）。
- **主要调用**：`_tracked_paths`、`exists`、`is_symlink`、`_file_sha256`、`append`、`_manifest_digest`、`len`、`sum`、`write_text`、`dumps`

<details><summary>docstring / 说明原文</summary>

```text
为已暂存的项目文件生成 PROJECT.sha256.json（不含清单自身）。
```
</details>


<a id="fn-20"></a>
### `_commit_baseline`

- **定义**：`def _commit_baseline(repo_dir, *, project_id = None, scan_secrets = False) -> tuple[str, dict]`
- **定义位置**：`platform/gitops.py:527`（[查看源码](../../../../platform/gitops.py#L527)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo_dir` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `project_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `scan_secrets` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `tuple[str, dict]`；静态推断 `tuple`
- **作用**：内部辅助 commit baseline（主要调用 `_git`、`scan_project_secrets`、`_tracked_paths`、`PlatformError`；返回 tuple）
- **主要调用**：`_git`、`scan_project_secrets`、`_tracked_paths`、`PlatformError`、`_write_project_manifest`
- **可能抛出**：`PlatformError`


<a id="fn-21"></a>
### `verify_project_manifest`

- **定义**：`def verify_project_manifest(path) -> dict`
- **定义位置**：`platform/gitops.py:554`（[查看源码](../../../../platform/gitops.py#L554)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 out`
- **作用**：校验项目级 Git 基线与 PROJECT.sha256.json。只读，不改工作区。
- **主要调用**：`_abs_dir`、`str`、`is_file`、`append`、`loads`、`read_text`、`isinstance`、`get`、`replace`、`startswith`、`split`、`len`

<details><summary>docstring / 说明原文</summary>

```text
校验项目级 Git 基线与 PROJECT.sha256.json。只读，不改工作区。

检查：清单自身聚合哈希、每个登记文件的大小与 sha256、Git 已跟踪/未忽略文件
是否与清单完全一致（发现篡改、缺失、未登记文件都返回 ok=False）。
```
</details>


<a id="fn-22"></a>
### `rebaseline_project`

- **定义**：`def rebaseline_project(path, *, project_id = None, message = 'chore: model-cafe rebaseline', scan_secrets = True, allow_secrets = False) -> dict`
- **定义位置**：`platform/gitops.py:639`（[查看源码](../../../../platform/gitops.py#L639)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `project_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `message` | — | `'chore: model-cafe rebaseline'` | 仅关键字参数 | 否 | — |
  | `scan_secrets` | — | `True` | 仅关键字参数 | 否 | — |
  | `allow_secrets` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：人工确认后重新基线化项目：重算 PROJECT.sha256.json 并提交新 commit。
- **主要调用**：`_abs_dir`、`detect`、`PlatformError`、`str`、`_git`、`_tracked_paths`、`scan_project_secrets`、`_write_project_manifest`、`verify_project_manifest`、`bool`、`get`、`strip`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
人工确认后重新基线化项目：重算 PROJECT.sha256.json 并提交新 commit。

注意：这是对当前工作区差异的显式接受；不会 amend 或改写历史。
```
</details>


<a id="fn-23"></a>
### `ensure_baseline`

- **定义**：`def ensure_baseline(path, *, allow_dirty = False, identity = PLATFORM_DEFAULT_IDENTITY, project_id = None, own_repo_only = False, scan_secrets = False) -> Baseline`
- **定义位置**：`platform/gitops.py:694`（[查看源码](../../../../platform/gitops.py#L694)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `allow_dirty` | — | `False` | 仅关键字参数 | 否 | — |
  | `identity` | — | `PLATFORM_DEFAULT_IDENTITY` | 仅关键字参数 | 否 | — |
  | `project_id` | — | `None` | 仅关键字参数 | 否 | — |
  | `own_repo_only` | — | `False` | 仅关键字参数 | 否 | — |
  | `scan_secrets` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `Baseline`；静态推断 `Baseline()`
- **作用**：确保项目目录有 git 基线。
- **主要调用**：`_abs_dir`、`detect`、`PlatformError`、`list`、`_init_repo`、`_write_gitignore`、`_ensure_identity`、`_commit_baseline`、`get`、`len`、`_git`、`strip`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
确保项目目录有 git 基线。

不是仓库：git init（默认分支 main）→ 写 .gitignore → 仓库级身份 → 基线提交。
已是仓库：不重新初始化，只记录 HEAD；不写也不追加 .gitignore，只把缺失条目登记进
gitignore_missing；工作区脏时默认拒绝，allow_dirty=True 才继续，
脏文件只登记（dirty_paths），不替用户提交。
```
</details>


<a id="fn-24"></a>
### `create_worktree`

- **定义**：`def create_worktree(repo, baseline_commit, worktree_path, branch) -> str`
- **定义位置**：`platform/gitops.py:770`（[查看源码](../../../../platform/gitops.py#L770)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo` | — | — | 位置参数 | 是 | — |
  | `baseline_commit` | — | — | 位置参数 | 是 | — |
  | `worktree_path` | — | — | 位置参数 | 是 | — |
  | `branch` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str`
- **作用**：从 baseline_commit 开一个独立 worktree，返回 worktree 绝对路径。
- **主要调用**：`_abs_dir`、`_abs_path`、`mkdir`、`_git`、`str`、`PlatformError`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
从 baseline_commit 开一个独立 worktree，返回 worktree 绝对路径。
```
</details>


<a id="fn-25"></a>
### `remove_worktree`

- **定义**：`def remove_worktree(repo, worktree_path) -> None`
- **定义位置**：`platform/gitops.py:800`（[查看源码](../../../../platform/gitops.py#L800)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo` | — | — | 位置参数 | 是 | — |
  | `worktree_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：先隔离再清理：把 worktree 目录移开，再摘掉 git 元数据并删除隔离目录。
- **主要调用**：`_abs_dir`、`_abs_path`、`exists`、`getpid`、`int`、`time`、`rename`、`_git`、`str`、`rmtree`

<details><summary>docstring / 说明原文</summary>

```text
先隔离再清理：把 worktree 目录移开，再摘掉 git 元数据并删除隔离目录。
```
</details>


<a id="fn-26"></a>
### `freeze_tag`

- **定义**：`def freeze_tag(repo, stage_id, n) -> str`
- **定义位置**：`platform/gitops.py:824`（[查看源码](../../../../platform/gitops.py#L824)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |
  | `n` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 tag`
- **作用**：给当前 HEAD 打冻结标签 freeze/<stage_id>/v<n>，返回标签名。
- **主要调用**：`_abs_dir`、`_git`

<details><summary>docstring / 说明原文</summary>

```text
给当前 HEAD 打冻结标签 freeze/<stage_id>/v<n>，返回标签名。
```
</details>
