# `tests/test_m4_snapshot.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m4_snapshot.py) · 行数 330 · 类 5 · 函数/方法 41

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m4_snapshot.py`
- **语言/类型**：python
- **行数**：330
- **模块用途**：只读快照验收测试（M4 契约第 4 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
只读快照验收测试（M4 契约第 4 节）。

运行：python3 tests/test_m4_snapshot.py

只用标准库；所有 git 操作都在临时目录里做，不碰用户仓库。
```
</details>

## 依赖导入

`hashlib`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`unittest`、`runner.snapshot`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 18 |

## 类与继承

<a id="cls-0"></a>
### `SnapshotBasicsCase`

- **定义位置**：`tests/test_m4_snapshot.py:73`（[查看源码](../../../../tests/test_m4_snapshot.py#L73)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_snapshot.py`](test_m4_snapshot.py.md)
- **作用**：快照本身的范围与摘要。
- **方法**（9）：`setUp`、`tearDown`、`test_snapshot_shape`、`test_regular_file_has_sha256`、`test_git_dir_is_ignored`、`test_untracked_file_is_not_ignored`、`test_gitignored_file_is_not_ignored`、`test_ignore_prefixes_are_skipped`、`test_status_porcelain_lists_changes`

<details><summary>docstring / 说明原文</summary>

```text
快照本身的范围与摘要。
```
</details>


<a id="cls-1"></a>
### `LargeFileCase`

- **定义位置**：`tests/test_m4_snapshot.py:135`（[查看源码](../../../../tests/test_m4_snapshot.py#L135)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_snapshot.py`](test_m4_snapshot.py.md)
- **作用**：大文件只记大小，不静默跳过摘要。
- **方法**（6）：`setUp`、`tearDown`、`test_large_file_records_size_only`、`test_large_file_goes_to_digest_skipped`、`test_default_max_bytes`、`test_under_limit_file_still_hashed`

<details><summary>docstring / 说明原文</summary>

```text
大文件只记大小，不静默跳过摘要。
```
</details>


<a id="cls-2"></a>
### `SymlinkCase`

- **定义位置**：`tests/test_m4_snapshot.py:167`（[查看源码](../../../../tests/test_m4_snapshot.py#L167)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_snapshot.py`](test_m4_snapshot.py.md)
- **作用**：符号链接按链接目标路径记录，不跟随。
- **方法**（5）：`setUp`、`tearDown`、`test_symlink_digest_is_target_path_not_content`、`test_symlink_does_not_follow_target_changes`、`test_symlink_target_change_is_a_change`

<details><summary>docstring / 说明原文</summary>

```text
符号链接按链接目标路径记录，不跟随。
```
</details>


<a id="cls-3"></a>
### `NestedRootCase`

- **定义位置**：`tests/test_m4_snapshot.py:204`（[查看源码](../../../../tests/test_m4_snapshot.py#L204)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_snapshot.py`](test_m4_snapshot.py.md)
- **作用**：快照根是外层仓库子目录时，porcelain 状态也必须是快照根相对路径。
- **方法**（3）：`setUp`、`tearDown`、`test_nested_root_paths_are_relative_to_snapshot`

<details><summary>docstring / 说明原文</summary>

```text
快照根是外层仓库子目录时，porcelain 状态也必须是快照根相对路径。
```
</details>


<a id="cls-4"></a>
### `DiffCase`

- **定义位置**：`tests/test_m4_snapshot.py:228`（[查看源码](../../../../tests/test_m4_snapshot.py#L228)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m4_snapshot.py`](test_m4_snapshot.py.md)
- **作用**：两次快照之间的差异分类。
- **方法**（13）：`setUp`、`tearDown`、`test_no_change`、`test_added_detected`、`test_untracked_added_detected`、`test_removed_detected`、`test_changed_detected`、`test_reverted_change_is_not_a_diff`、`test_status_changed_detected`、`test_baseline_dirty_file_excluded`、`test_baseline_dirty_directory_excluded`、`test_baseline_dirty_does_not_hide_other_files`、`test_diff_rejects_non_snapshot`

<details><summary>docstring / 说明原文</summary>

```text
两次快照之间的差异分类。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `git`

- **定义**：`def git(repo, *args)`
- **定义位置**：`tests/test_m4_snapshot.py:29`（[查看源码](../../../../tests/test_m4_snapshot.py#L29)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo` | — | — | 位置参数 | 是 | — |
  | `*args` | — | — | 可变位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 git（主要调用 `run`、`str`）
- **主要调用**：`run`、`str`


<a id="fn-1"></a>
### `make_repo`

- **定义**：`def make_repo(tmp)`
- **定义位置**：`tests/test_m4_snapshot.py:39`（[查看源码](../../../../tests/test_m4_snapshot.py#L39)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 repo`
- **作用**：建一个空仓库并配好提交身份。
- **主要调用**：`join`、`makedirs`、`git`

<details><summary>docstring / 说明原文</summary>

```text
建一个空仓库并配好提交身份。
```
</details>


<a id="fn-2"></a>
### `write`

- **定义**：`def write(repo, rel, content)`
- **定义位置**：`tests/test_m4_snapshot.py:50`（[查看源码](../../../../tests/test_m4_snapshot.py#L50)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo` | — | — | 位置参数 | 是 | — |
  | `rel` | — | — | 位置参数 | 是 | — |
  | `content` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：函数 write（主要调用 `join`、`dirname`、`isdir`、`makedirs`；返回 变量 path）
- **主要调用**：`join`、`dirname`、`isdir`、`makedirs`、`isinstance`、`open`、`write`


<a id="fn-3"></a>
### `commit_all`

- **定义**：`def commit_all(repo, message = 'init')`
- **定义位置**：`tests/test_m4_snapshot.py:61`（[查看源码](../../../../tests/test_m4_snapshot.py#L61)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `repo` | — | — | 位置参数 | 是 | — |
  | `message` | — | `'init'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 commit all（主要调用 `git`）
- **主要调用**：`git`


<a id="fn-4"></a>
### `sha256_of`

- **定义**：`def sha256_of(path)`
- **定义位置**：`tests/test_m4_snapshot.py:66`（[查看源码](../../../../tests/test_m4_snapshot.py#L66)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `hexdigest()`
- **作用**：函数 sha256 of（主要调用 `sha256`、`open`、`update`、`read`；返回 hexdigest()）
- **主要调用**：`sha256`、`open`、`update`、`read`、`hexdigest`


<a id="fn-5"></a>
### `SnapshotBasicsCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_snapshot.py:76`（[查看源码](../../../../tests/test_m4_snapshot.py#L76)）
- **种类与所属**：方法，属于类 `SnapshotBasicsCase`（[SnapshotBasicsCase](test_m4_snapshot.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_repo`、`write`、`commit_all`）
- **主要调用**：`mkdtemp`、`make_repo`、`write`、`commit_all`


<a id="fn-6"></a>
### `SnapshotBasicsCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_snapshot.py:82`（[查看源码](../../../../tests/test_m4_snapshot.py#L82)）
- **种类与所属**：方法，属于类 `SnapshotBasicsCase`（[SnapshotBasicsCase](test_m4_snapshot.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-7"></a>
### `SnapshotBasicsCase.test_snapshot_shape`

- **定义**：`def test_snapshot_shape(self)`
- **定义位置**：`tests/test_m4_snapshot.py:85`（[查看源码](../../../../tests/test_m4_snapshot.py#L85)）
- **种类与所属**：方法，属于类 `SnapshotBasicsCase`（[SnapshotBasicsCase](test_m4_snapshot.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：snapshot shape；调用 take_snapshot、assertIsInstance、assertEqual
- **主要调用**：`take_snapshot`、`assertIsInstance`、`assertEqual`、`abspath`


<a id="fn-8"></a>
### `SnapshotBasicsCase.test_regular_file_has_sha256`

- **定义**：`def test_regular_file_has_sha256(self)`
- **定义位置**：`tests/test_m4_snapshot.py:95`（[查看源码](../../../../tests/test_m4_snapshot.py#L95)）
- **种类与所属**：方法，属于类 `SnapshotBasicsCase`（[SnapshotBasicsCase](test_m4_snapshot.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：regular file has sha256；调用 take_snapshot、assertEqual、set
- **主要调用**：`take_snapshot`、`assertEqual`、`set`、`sha256_of`、`join`


<a id="fn-9"></a>
### `SnapshotBasicsCase.test_git_dir_is_ignored`

- **定义**：`def test_git_dir_is_ignored(self)`
- **定义位置**：`tests/test_m4_snapshot.py:103`（[查看源码](../../../../tests/test_m4_snapshot.py#L103)）
- **种类与所属**：方法，属于类 `SnapshotBasicsCase`（[SnapshotBasicsCase](test_m4_snapshot.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：git dir is ignored；调用 take_snapshot、assertFalse、startswith
- **主要调用**：`take_snapshot`、`assertFalse`、`startswith`、`assertIn`


<a id="fn-10"></a>
### `SnapshotBasicsCase.test_untracked_file_is_not_ignored`

- **定义**：`def test_untracked_file_is_not_ignored(self)`
- **定义位置**：`tests/test_m4_snapshot.py:108`（[查看源码](../../../../tests/test_m4_snapshot.py#L108)）
- **种类与所属**：方法，属于类 `SnapshotBasicsCase`（[SnapshotBasicsCase](test_m4_snapshot.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：untracked file is not ignored；调用 write、take_snapshot、assertIn
- **主要调用**：`write`、`take_snapshot`、`assertIn`、`assertTrue`、`any`


<a id="fn-11"></a>
### `SnapshotBasicsCase.test_gitignored_file_is_not_ignored`

- **定义**：`def test_gitignored_file_is_not_ignored(self)`
- **定义位置**：`tests/test_m4_snapshot.py:114`（[查看源码](../../../../tests/test_m4_snapshot.py#L114)）
- **种类与所属**：方法，属于类 `SnapshotBasicsCase`（[SnapshotBasicsCase](test_m4_snapshot.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gitignored file is not ignored；调用 write、commit_all、take_snapshot
- **主要调用**：`write`、`commit_all`、`take_snapshot`、`assertIn`


<a id="fn-12"></a>
### `SnapshotBasicsCase.test_ignore_prefixes_are_skipped`

- **定义**：`def test_ignore_prefixes_are_skipped(self)`
- **定义位置**：`tests/test_m4_snapshot.py:121`（[查看源码](../../../../tests/test_m4_snapshot.py#L121)）
- **种类与所属**：方法，属于类 `SnapshotBasicsCase`（[SnapshotBasicsCase](test_m4_snapshot.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：ignore prefixes are skipped；调用 write、take_snapshot、assertNotIn
- **主要调用**：`write`、`take_snapshot`、`assertNotIn`、`assertIn`


<a id="fn-13"></a>
### `SnapshotBasicsCase.test_status_porcelain_lists_changes`

- **定义**：`def test_status_porcelain_lists_changes(self)`
- **定义位置**：`tests/test_m4_snapshot.py:129`（[查看源码](../../../../tests/test_m4_snapshot.py#L129)）
- **种类与所属**：方法，属于类 `SnapshotBasicsCase`（[SnapshotBasicsCase](test_m4_snapshot.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：status porcelain lists changes；调用 write、take_snapshot、assertTrue
- **主要调用**：`write`、`take_snapshot`、`assertTrue`、`any`、`endswith`


<a id="fn-14"></a>
### `LargeFileCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_snapshot.py:138`（[查看源码](../../../../tests/test_m4_snapshot.py#L138)）
- **种类与所属**：方法，属于类 `LargeFileCase`（[LargeFileCase](test_m4_snapshot.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_repo`、`write`）
- **主要调用**：`mkdtemp`、`make_repo`、`write`


<a id="fn-15"></a>
### `LargeFileCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_snapshot.py:144`（[查看源码](../../../../tests/test_m4_snapshot.py#L144)）
- **种类与所属**：方法，属于类 `LargeFileCase`（[LargeFileCase](test_m4_snapshot.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-16"></a>
### `LargeFileCase.test_large_file_records_size_only`

- **定义**：`def test_large_file_records_size_only(self)`
- **定义位置**：`tests/test_m4_snapshot.py:147`（[查看源码](../../../../tests/test_m4_snapshot.py#L147)）
- **种类与所属**：方法，属于类 `LargeFileCase`（[LargeFileCase](test_m4_snapshot.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：large file records size only；调用 take_snapshot、assertIsNone、assertEqual
- **主要调用**：`take_snapshot`、`assertIsNone`、`assertEqual`、`assertGreater`


<a id="fn-17"></a>
### `LargeFileCase.test_large_file_goes_to_digest_skipped`

- **定义**：`def test_large_file_goes_to_digest_skipped(self)`
- **定义位置**：`tests/test_m4_snapshot.py:154`（[查看源码](../../../../tests/test_m4_snapshot.py#L154)）
- **种类与所属**：方法，属于类 `LargeFileCase`（[LargeFileCase](test_m4_snapshot.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：large file goes to digest skipped；调用 take_snapshot、assertIn、assertNotIn
- **主要调用**：`take_snapshot`、`assertIn`、`assertNotIn`


<a id="fn-18"></a>
### `LargeFileCase.test_default_max_bytes`

- **定义**：`def test_default_max_bytes(self)`
- **定义位置**：`tests/test_m4_snapshot.py:159`（[查看源码](../../../../tests/test_m4_snapshot.py#L159)）
- **种类与所属**：方法，属于类 `LargeFileCase`（[LargeFileCase](test_m4_snapshot.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：default max bytes；调用 assertEqual
- **主要调用**：`assertEqual`


<a id="fn-19"></a>
### `LargeFileCase.test_under_limit_file_still_hashed`

- **定义**：`def test_under_limit_file_still_hashed(self)`
- **定义位置**：`tests/test_m4_snapshot.py:162`（[查看源码](../../../../tests/test_m4_snapshot.py#L162)）
- **种类与所属**：方法，属于类 `LargeFileCase`（[LargeFileCase](test_m4_snapshot.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：under limit file still hashed；调用 take_snapshot、assertIsNotNone
- **主要调用**：`take_snapshot`、`assertIsNotNone`


<a id="fn-20"></a>
### `SymlinkCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_snapshot.py:170`（[查看源码](../../../../tests/test_m4_snapshot.py#L170)）
- **种类与所属**：方法，属于类 `SymlinkCase`（[SymlinkCase](test_m4_snapshot.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_repo`、`write`、`symlink`）
- **主要调用**：`mkdtemp`、`make_repo`、`write`、`symlink`、`join`


<a id="fn-21"></a>
### `SymlinkCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_snapshot.py:176`（[查看源码](../../../../tests/test_m4_snapshot.py#L176)）
- **种类与所属**：方法，属于类 `SymlinkCase`（[SymlinkCase](test_m4_snapshot.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-22"></a>
### `SymlinkCase.test_symlink_digest_is_target_path_not_content`

- **定义**：`def test_symlink_digest_is_target_path_not_content(self)`
- **定义位置**：`tests/test_m4_snapshot.py:179`（[查看源码](../../../../tests/test_m4_snapshot.py#L179)）
- **种类与所属**：方法，属于类 `SymlinkCase`（[SymlinkCase](test_m4_snapshot.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：symlink digest is target path not content；调用 take_snapshot、sha256、assertEqual
- **主要调用**：`take_snapshot`、`sha256`、`assertEqual`、`assertNotEqual`、`sha256_of`、`join`


<a id="fn-23"></a>
### `SymlinkCase.test_symlink_does_not_follow_target_changes`

- **定义**：`def test_symlink_does_not_follow_target_changes(self)`
- **定义位置**：`tests/test_m4_snapshot.py:186`（[查看源码](../../../../tests/test_m4_snapshot.py#L186)）
- **种类与所属**：方法，属于类 `SymlinkCase`（[SymlinkCase](test_m4_snapshot.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：symlink does not follow target changes；调用 take_snapshot、write、diff_snapshots
- **主要调用**：`take_snapshot`、`write`、`diff_snapshots`、`assertNotIn`、`assertIn`


<a id="fn-24"></a>
### `SymlinkCase.test_symlink_target_change_is_a_change`

- **定义**：`def test_symlink_target_change_is_a_change(self)`
- **定义位置**：`tests/test_m4_snapshot.py:195`（[查看源码](../../../../tests/test_m4_snapshot.py#L195)）
- **种类与所属**：方法，属于类 `SymlinkCase`（[SymlinkCase](test_m4_snapshot.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：symlink target change is a change；调用 take_snapshot、remove、join
- **主要调用**：`take_snapshot`、`remove`、`join`、`symlink`、`diff_snapshots`、`assertIn`


<a id="fn-25"></a>
### `NestedRootCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_snapshot.py:207`（[查看源码](../../../../tests/test_m4_snapshot.py#L207)）
- **种类与所属**：方法，属于类 `NestedRootCase`（[NestedRootCase](test_m4_snapshot.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_repo`、`write`、`commit_all`）
- **主要调用**：`mkdtemp`、`make_repo`、`write`、`commit_all`、`join`


<a id="fn-26"></a>
### `NestedRootCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_snapshot.py:214`（[查看源码](../../../../tests/test_m4_snapshot.py#L214)）
- **种类与所属**：方法，属于类 `NestedRootCase`（[NestedRootCase](test_m4_snapshot.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-27"></a>
### `NestedRootCase.test_nested_root_paths_are_relative_to_snapshot`

- **定义**：`def test_nested_root_paths_are_relative_to_snapshot(self)`
- **定义位置**：`tests/test_m4_snapshot.py:217`（[查看源码](../../../../tests/test_m4_snapshot.py#L217)）
- **种类与所属**：方法，属于类 `NestedRootCase`（[NestedRootCase](test_m4_snapshot.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：nested root paths are relative to snapshot；调用 take_snapshot、write、diff_snapshots
- **主要调用**：`take_snapshot`、`write`、`diff_snapshots`、`assertIn`、`assertTrue`、`any`、`assertFalse`


<a id="fn-28"></a>
### `DiffCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m4_snapshot.py:231`（[查看源码](../../../../tests/test_m4_snapshot.py#L231)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`make_repo`、`write`、`commit_all`）
- **主要调用**：`mkdtemp`、`make_repo`、`write`、`commit_all`


<a id="fn-29"></a>
### `DiffCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m4_snapshot.py:239`（[查看源码](../../../../tests/test_m4_snapshot.py#L239)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-30"></a>
### `DiffCase.test_no_change`

- **定义**：`def test_no_change(self)`
- **定义位置**：`tests/test_m4_snapshot.py:242`（[查看源码](../../../../tests/test_m4_snapshot.py#L242)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no change；调用 diff_snapshots、take_snapshot、assertEqual
- **主要调用**：`diff_snapshots`、`take_snapshot`、`assertEqual`


<a id="fn-31"></a>
### `DiffCase.test_added_detected`

- **定义**：`def test_added_detected(self)`
- **定义位置**：`tests/test_m4_snapshot.py:249`（[查看源码](../../../../tests/test_m4_snapshot.py#L249)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：added detected；调用 take_snapshot、write、diff_snapshots
- **主要调用**：`take_snapshot`、`write`、`diff_snapshots`、`assertIn`、`assertIsNone`、`assertIsNotNone`


<a id="fn-32"></a>
### `DiffCase.test_untracked_added_detected`

- **定义**：`def test_untracked_added_detected(self)`
- **定义位置**：`tests/test_m4_snapshot.py:260`（[查看源码](../../../../tests/test_m4_snapshot.py#L260)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：untracked added detected；调用 take_snapshot、write、diff_snapshots
- **主要调用**：`take_snapshot`、`write`、`diff_snapshots`、`assertIn`


<a id="fn-33"></a>
### `DiffCase.test_removed_detected`

- **定义**：`def test_removed_detected(self)`
- **定义位置**：`tests/test_m4_snapshot.py:267`（[查看源码](../../../../tests/test_m4_snapshot.py#L267)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：removed detected；调用 take_snapshot、remove、join
- **主要调用**：`take_snapshot`、`remove`、`join`、`diff_snapshots`、`assertIn`


<a id="fn-34"></a>
### `DiffCase.test_changed_detected`

- **定义**：`def test_changed_detected(self)`
- **定义位置**：`tests/test_m4_snapshot.py:274`（[查看源码](../../../../tests/test_m4_snapshot.py#L274)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：changed detected；调用 take_snapshot、write、diff_snapshots
- **主要调用**：`take_snapshot`、`write`、`diff_snapshots`、`assertNotEqual`


<a id="fn-35"></a>
### `DiffCase.test_reverted_change_is_not_a_diff`

- **定义**：`def test_reverted_change_is_not_a_diff(self)`
- **定义位置**：`tests/test_m4_snapshot.py:282`（[查看源码](../../../../tests/test_m4_snapshot.py#L282)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：reverted change is not a diff；调用 take_snapshot、write、diff_snapshots
- **主要调用**：`take_snapshot`、`write`、`diff_snapshots`、`assertEqual`


<a id="fn-36"></a>
### `DiffCase.test_status_changed_detected`

- **定义**：`def test_status_changed_detected(self)`
- **定义位置**：`tests/test_m4_snapshot.py:292`（[查看源码](../../../../tests/test_m4_snapshot.py#L292)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：status changed detected；调用 take_snapshot、write、diff_snapshots
- **主要调用**：`take_snapshot`、`write`、`diff_snapshots`、`assertIn`


<a id="fn-37"></a>
### `DiffCase.test_baseline_dirty_file_excluded`

- **定义**：`def test_baseline_dirty_file_excluded(self)`
- **定义位置**：`tests/test_m4_snapshot.py:300`（[查看源码](../../../../tests/test_m4_snapshot.py#L300)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：baseline dirty file excluded；调用 take_snapshot、write、diff_snapshots
- **主要调用**：`take_snapshot`、`write`、`diff_snapshots`、`assertEqual`


<a id="fn-38"></a>
### `DiffCase.test_baseline_dirty_directory_excluded`

- **定义**：`def test_baseline_dirty_directory_excluded(self)`
- **定义位置**：`tests/test_m4_snapshot.py:307`（[查看源码](../../../../tests/test_m4_snapshot.py#L307)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：baseline dirty directory excluded；调用 write、commit_all、take_snapshot
- **主要调用**：`write`、`commit_all`、`take_snapshot`、`diff_snapshots`、`assertEqual`


<a id="fn-39"></a>
### `DiffCase.test_baseline_dirty_does_not_hide_other_files`

- **定义**：`def test_baseline_dirty_does_not_hide_other_files(self)`
- **定义位置**：`tests/test_m4_snapshot.py:316`（[查看源码](../../../../tests/test_m4_snapshot.py#L316)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：baseline dirty does not hide other files；调用 take_snapshot、write、diff_snapshots
- **主要调用**：`take_snapshot`、`write`、`diff_snapshots`、`assertIn`


<a id="fn-40"></a>
### `DiffCase.test_diff_rejects_non_snapshot`

- **定义**：`def test_diff_rejects_non_snapshot(self)`
- **定义位置**：`tests/test_m4_snapshot.py:324`（[查看源码](../../../../tests/test_m4_snapshot.py#L324)）
- **种类与所属**：方法，属于类 `DiffCase`（[DiffCase](test_m4_snapshot.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：diff rejects non snapshot；调用 assertRaises、diff_snapshots、take_snapshot
- **主要调用**：`assertRaises`、`diff_snapshots`、`take_snapshot`
