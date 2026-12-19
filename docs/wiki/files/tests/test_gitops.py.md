# `tests/test_gitops.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_gitops.py) · 行数 316 · 类 1 · 函数/方法 14

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_gitops.py`
- **语言/类型**：python
- **行数**：316
- **模块用途**：git 基线模块验收测试（契约 6.3 / 任务书 T2 验收 8 项）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
git 基线模块验收测试（契约 6.3 / 任务书 T2 验收 8 项）。

全部操作都在 tempfile 建的临时目录里做，不碰工作区本身。

运行：python3 tests/test_gitops.py
```
</details>

## 依赖导入

`os`、`subprocess`、`sys`、`tempfile`、`unittest`、`pathlib`、`gitops`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 17 |

## 类与继承

<a id="cls-0"></a>
### `GitopsTest`

- **定义位置**：`tests/test_gitops.py:46`（[查看源码](../../../../tests/test_gitops.py#L46)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_gitops.py`](test_gitops.py.md)
- **作用**：类 `GitopsTest`
- **方法**（13）：`setUp`、`_make_user_repo`、`test_01_new_dir_gets_repo_baseline_and_gitignore`、`test_02_second_run_is_idempotent`、`test_03_existing_gitignore_is_preserved_and_extended`、`test_04_dirty_repo_refused_unless_allowed`、`test_05_global_config_untouched`、`test_06_worktree_create_and_remove`、`test_07_freeze_tag`、`test_09_existing_repo_without_gitignore_is_not_touched`、`test_10_existing_repo_gitignore_content_unchanged`、`test_08_detect_non_repo`、`test_11_nested_project_inside_parent_repo_gets_own_git_and_manifest`


## 函数与方法

<a id="fn-0"></a>
### `_git`

- **定义**：`def _git(args, cwd = None)`
- **定义位置**：`tests/test_gitops.py:34`（[查看源码](../../../../tests/test_gitops.py#L34)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `run()`
- **作用**：测试用 git 调用（argv 数组，不经 shell）。
- **主要调用**：`run`、`str`

<details><summary>docstring / 说明原文</summary>

```text
测试用 git 调用（argv 数组，不经 shell）。
```
</details>


<a id="fn-1"></a>
### `GitopsTest.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_gitops.py:47`（[查看源码](../../../../tests/test_gitops.py#L47)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `TemporaryDirectory`、`addCleanup`、`Path`）
- **主要调用**：`TemporaryDirectory`、`addCleanup`、`Path`


<a id="fn-2"></a>
### `GitopsTest._make_user_repo`

- **定义**：`def _make_user_repo(self, project)`
- **定义位置**：`tests/test_gitops.py:52`（[查看源码](../../../../tests/test_gitops.py#L52)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `project` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：造一个干净的用户已有仓库（不用全局身份，只用 -c 临时指定）。
- **主要调用**：`assertEqual`、`_git`

<details><summary>docstring / 说明原文</summary>

```text
造一个干净的用户已有仓库（不用全局身份，只用 -c 临时指定）。
```
</details>


<a id="fn-3"></a>
### `GitopsTest.test_01_new_dir_gets_repo_baseline_and_gitignore`

- **定义**：`def test_01_new_dir_gets_repo_baseline_and_gitignore(self)`
- **定义位置**：`tests/test_gitops.py:74`（[查看源码](../../../../tests/test_gitops.py#L74)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 new dir gets repo baseline and gitignore；调用 ensure_baseline、assertTrue、assertEqual
- **主要调用**：`ensure_baseline`、`assertTrue`、`assertEqual`、`assertIn`、`detect`


<a id="fn-4"></a>
### `GitopsTest.test_02_second_run_is_idempotent`

- **定义**：`def test_02_second_run_is_idempotent(self)`
- **定义位置**：`tests/test_gitops.py:96`（[查看源码](../../../../tests/test_gitops.py#L96)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 second run is idempotent；调用 ensure_baseline、assertFalse、assertEqual
- **主要调用**：`ensure_baseline`、`assertFalse`、`assertEqual`


<a id="fn-5"></a>
### `GitopsTest.test_03_existing_gitignore_is_preserved_and_extended`

- **定义**：`def test_03_existing_gitignore_is_preserved_and_extended(self)`
- **定义位置**：`tests/test_gitops.py:108`（[查看源码](../../../../tests/test_gitops.py#L108)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 existing gitignore is preserved and extended；调用 mkdir、write_text、ensure_baseline
- **主要调用**：`mkdir`、`write_text`、`ensure_baseline`、`read_text`、`assertIn`、`splitlines`、`assertFalse`、`assertNotIn`、`assertEqual`


<a id="fn-6"></a>
### `GitopsTest.test_04_dirty_repo_refused_unless_allowed`

- **定义**：`def test_04_dirty_repo_refused_unless_allowed(self)`
- **定义位置**：`tests/test_gitops.py:131`（[查看源码](../../../../tests/test_gitops.py#L131)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：04 dirty repo refused unless allowed；调用 ensure_baseline、write_text、assertRaises
- **主要调用**：`ensure_baseline`、`write_text`、`assertRaises`、`assertEqual`、`assertFalse`、`assertIn`、`_git`、`assertNotEqual`


<a id="fn-7"></a>
### `GitopsTest.test_05_global_config_untouched`

- **定义**：`def test_05_global_config_untouched(self)`
- **定义位置**：`tests/test_gitops.py:152`（[查看源码](../../../../tests/test_gitops.py#L152)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：05 global config untouched；调用 _git、ensure_baseline、assertEqual
- **主要调用**：`_git`、`ensure_baseline`、`assertEqual`、`assertNotEqual`、`strip`


<a id="fn-8"></a>
### `GitopsTest.test_06_worktree_create_and_remove`

- **定义**：`def test_06_worktree_create_and_remove(self)`
- **定义位置**：`tests/test_gitops.py:182`（[查看源码](../../../../tests/test_gitops.py#L182)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：06 worktree create and remove；调用 mkdir、ensure_baseline、create_worktree
- **主要调用**：`mkdir`、`ensure_baseline`、`create_worktree`、`assertTrue`、`isabs`、`isdir`、`Path`、`_git`、`realpath`、`any`、`str`、`splitlines`


<a id="fn-9"></a>
### `GitopsTest.test_07_freeze_tag`

- **定义**：`def test_07_freeze_tag(self)`
- **定义位置**：`tests/test_gitops.py:212`（[查看源码](../../../../tests/test_gitops.py#L212)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：07 freeze tag；调用 mkdir、ensure_baseline、freeze_tag
- **主要调用**：`mkdir`、`ensure_baseline`、`freeze_tag`、`assertEqual`、`_git`、`assertIn`


<a id="fn-10"></a>
### `GitopsTest.test_09_existing_repo_without_gitignore_is_not_touched`

- **定义**：`def test_09_existing_repo_without_gitignore_is_not_touched(self)`
- **定义位置**：`tests/test_gitops.py:224`（[查看源码](../../../../tests/test_gitops.py#L224)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：09 existing repo without gitignore is not touched；调用 mkdir、_make_user_repo、ensure_baseline
- **主要调用**：`mkdir`、`_make_user_repo`、`ensure_baseline`、`assertFalse`、`assertEqual`、`assertTrue`、`assertIn`、`_git`


<a id="fn-11"></a>
### `GitopsTest.test_10_existing_repo_gitignore_content_unchanged`

- **定义**：`def test_10_existing_repo_gitignore_content_unchanged(self)`
- **定义位置**：`tests/test_gitops.py:248`（[查看源码](../../../../tests/test_gitops.py#L248)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：10 existing repo gitignore content unchanged；调用 mkdir、write_text、_make_user_repo
- **主要调用**：`mkdir`、`write_text`、`_make_user_repo`、`read_text`、`ensure_baseline`、`assertFalse`、`assertEqual`、`assertNotIn`、`_git`


<a id="fn-12"></a>
### `GitopsTest.test_08_detect_non_repo`

- **定义**：`def test_08_detect_non_repo(self)`
- **定义位置**：`tests/test_gitops.py:268`（[查看源码](../../../../tests/test_gitops.py#L268)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：08 detect non repo；调用 mkdir、detect、assertIsInstance
- **主要调用**：`mkdir`、`detect`、`assertIsInstance`、`assertFalse`、`assertIsNone`、`assertEqual`


<a id="fn-13"></a>
### `GitopsTest.test_11_nested_project_inside_parent_repo_gets_own_git_and_manifest`

- **定义**：`def test_11_nested_project_inside_parent_repo_gets_own_git_and_manifest(self)`
- **定义位置**：`tests/test_gitops.py:281`（[查看源码](../../../../tests/test_gitops.py#L281)）
- **种类与所属**：方法，属于类 `GitopsTest`（[GitopsTest](test_gitops.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：项目在外层仓库里时，必须建立项目专属 .git，而不是复用外层仓库。
- **主要调用**：`mkdir`、`_make_user_repo`、`_git`、`assertTrue`、`detect`、`assertFalse`、`ensure_baseline`、`assertNotEqual`、`assertEqual`、`str`、`assertGreaterEqual`、`verify_project_manifest`

<details><summary>docstring / 说明原文</summary>

```text
项目在外层仓库里时，必须建立项目专属 .git，而不是复用外层仓库。
```
</details>
