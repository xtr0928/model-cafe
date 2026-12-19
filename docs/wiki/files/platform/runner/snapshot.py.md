# `platform/runner/snapshot.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/snapshot.py) · 行数 509 · 类 1 · 函数/方法 18

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/snapshot.py`
- **语言/类型**：python
- **行数**：509
- **模块用途**：工作区快照与比对（M4 契约第 4 节；第 3 节关键拍板 5、6、7）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
工作区快照与比对（M4 契约第 4 节；第 3 节关键拍板 5、6、7）。

范围（契约 3.5、3.6、3.7）：
  - git status --porcelain -uall 的逐行输出；
  - 工作区文件清单与内容 sha256。

规则：
  - 忽略 .git 与 ignore_prefixes 指定的目录前缀；
  - **不忽略**未跟踪文件，也**不忽略** .gitignore 里被忽略的文件
    （快照范围含未跟踪文件，契约 3.5）；
  - 单文件超过 max_bytes（默认 1048576）只记 bytes 与 mtime_ns，sha256 记 None，
    且路径必须进 digest_skipped，不允许静默跳过（契约 3.6）；
  - 符号链接按链接目标路径记录，不跟随；硬链接按普通文件记录；
  - diff_snapshots 返回 changed / added / removed / status_changed 四类，
    每项带路径与前后摘要；baseline_dirty 里的路径排除；
  - 摘要相同（改了又改回来）不算差异。

只用 Python 3.13 标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`os`、`subprocess`、`sys`、`dataclasses`、`datetime`、`core.errors`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 32 |
| `__all__` | — | `['Snapshot', 'take_snapshot', 'diff_snapshots', 'DEFAULT_MAX_BYTES', 'GIT_DIR_NAME', 'REA…` | 38 |
| `DEFAULT_MAX_BYTES` | — | `1048576` | 48 |
| `GIT_DIR_NAME` | — | `'.git'` | 51 |
| `READ_CHUNK_BYTES` | — | `262144` | 54 |

## 类与继承

<a id="cls-0"></a>
### `Snapshot`

- **定义位置**：`platform/runner/snapshot.py:61`（[查看源码](../../../../../platform/runner/snapshot.py#L61)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/runner/snapshot.py`](snapshot.py.md)
- **作用**：一次工作区快照。
- **类属性/常量**：`taken_at` = `str`、`root` = `str`、`status_porcelain` = `tuple`、`files` = `dict`、`digest_skipped` = `tuple`、`ignored_prefixes` = `tuple`
- **方法**（1）：`to_dict`

<details><summary>docstring / 说明原文</summary>

```text
一次工作区快照。

- taken_at：本地时区 ISO8601 字符串；
- root：快照根目录的绝对路径；
- status_porcelain：git status --porcelain -uall 的逐行输出（元组）；
- files：相对路径 -> {"sha256": str|None, "bytes": int, "mtime_ns": int}；
- digest_skipped：只记大小不记摘要的路径（元组）；
- ignored_prefixes：本快照忽略掉的目录前缀（元组）。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `Snapshot.to_dict`

- **定义**：`def to_dict(self) -> dict`
- **定义位置**：`platform/runner/snapshot.py:79`（[查看源码](../../../../../platform/runner/snapshot.py#L79)）
- **种类与所属**：方法，属于类 `Snapshot`（[Snapshot](snapshot.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：可 JSON 化的事件载荷。
- **主要调用**：`list`、`dict`、`items`

<details><summary>docstring / 说明原文</summary>

```text
可 JSON 化的事件载荷。
```
</details>


<a id="fn-1"></a>
### `_now_iso`

- **定义**：`def _now_iso() -> str`
- **定义位置**：`platform/runner/snapshot.py:94`（[查看源码](../../../../../platform/runner/snapshot.py#L94)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `now()`
- **作用**：内部辅助 now iso（主要调用 `now`；返回 now()）
- **主要调用**：`now`


<a id="fn-2"></a>
### `_normalize_prefix`

- **定义**：`def _normalize_prefix(prefix) -> str`
- **定义位置**：`platform/runner/snapshot.py:98`（[查看源码](../../../../../platform/runner/snapshot.py#L98)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `prefix` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 变量 text`
- **作用**：把目录前缀归一成相对路径形式（去掉 ./ 与结尾的 /）。
- **主要调用**：`str`、`replace`、`startswith`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
把目录前缀归一成相对路径形式（去掉 ./ 与结尾的 /）。
```
</details>


<a id="fn-3"></a>
### `_normalize_rel`

- **定义**：`def _normalize_rel(path) -> str`
- **定义位置**：`platform/runner/snapshot.py:112`（[查看源码](../../../../../platform/runner/snapshot.py#L112)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | rstrip()`
- **作用**：归一相对路径（去掉 ./ 与结尾的 /）。
- **主要调用**：`str`、`replace`、`startswith`、`rstrip`

<details><summary>docstring / 说明原文</summary>

```text
归一相对路径（去掉 ./ 与结尾的 /）。
```
</details>


<a id="fn-4"></a>
### `_under_prefix`

- **定义**：`def _under_prefix(rel_path: str, prefix: str) -> bool`
- **定义位置**：`platform/runner/snapshot.py:125`（[查看源码](../../../../../platform/runner/snapshot.py#L125)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel_path` | `str` | — | 位置参数 | 是 | — |
  | `prefix` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：rel_path 是否落在 prefix 之下（prefix 是目录前缀）。
- **主要调用**：`startswith`

<details><summary>docstring / 说明原文</summary>

```text
rel_path 是否落在 prefix 之下（prefix 是目录前缀）。
```
</details>


<a id="fn-5"></a>
### `_unquote_path`

- **定义**：`def _unquote_path(value: str) -> str`
- **定义位置**：`platform/runner/snapshot.py:132`（[查看源码](../../../../../platform/runner/snapshot.py#L132)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `_git_unquote() | join() | 变量 value`
- **作用**：还原 git 对特殊字符路径的引号与转义。
- **主要调用**：`_git_unquote`、`len`、`startswith`、`endswith`、`append`、`chr`、`int`、`join`

<details><summary>docstring / 说明原文</summary>

```text
还原 git 对特殊字符路径的引号与转义。

优先用 gitops 里的同名实现；取不到时用这里的等价实现兜底。
```
</details>


<a id="fn-6"></a>
### `_git`

- **定义**：`def _git(args, cwd, *, check = False)`
- **定义位置**：`platform/runner/snapshot.py:177`（[查看源码](../../../../../platform/runner/snapshot.py#L177)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |
  | `cwd` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `check` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None | 变量 proc`
- **作用**：内部辅助 git（主要调用 `str`、`run`；返回 None/变量 proc）
- **主要调用**：`str`、`run`


<a id="fn-7"></a>
### `_repo_toplevel`

- **定义**：`def _repo_toplevel(root: str) -> str`
- **定义位置**：`platform/runner/snapshot.py:195`（[查看源码](../../../../../platform/runner/snapshot.py#L195)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 表达式`
- **作用**：仓库根目录；不是仓库返回空串。
- **主要调用**：`_git`

<details><summary>docstring / 说明原文</summary>

```text
仓库根目录；不是仓库返回空串。
```
</details>


<a id="fn-8"></a>
### `_status_porcelain`

- **定义**：`def _status_porcelain(root: str, prefixes) -> tuple`
- **定义位置**：`platform/runner/snapshot.py:203`（[查看源码](../../../../../platform/runner/snapshot.py#L203)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `str` | — | 位置参数 | 是 | — |
  | `prefixes` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：git status --porcelain -uall 的逐行输出。
- **主要调用**：`_git`、`_repo_toplevel`、`realpath`、`relpath`、`startswith`、`_normalize_rel`、`strip`、`rstrip`、`len`、`split`、`_unquote_path`、`_under_prefix`

<details><summary>docstring / 说明原文</summary>

```text
git status --porcelain -uall 的逐行输出。

- 不是 git 仓库时返回空元组（快照仍然可用，只是没有状态行）；
- porcelain 的路径永远是仓库根相对路径，仓库根不是快照根时换算成快照根相对；
- 落在 ignore_prefixes 下的行被剔除，和文件清单保持同一套范围。
```
</details>


<a id="fn-9"></a>
### `_status_map`

- **定义**：`def _status_map(lines) -> dict`
- **定义位置**：`platform/runner/snapshot.py:263`（[查看源码](../../../../../platform/runner/snapshot.py#L263)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `lines` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 out`
- **作用**：porcelain 行 -> {相对路径: 行}。
- **主要调用**：`len`、`split`、`_normalize_rel`、`_unquote_path`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
porcelain 行 -> {相对路径: 行}。
```
</details>


<a id="fn-10"></a>
### `_sha256_file`

- **定义**：`def _sha256_file(abs_path: str) -> str`
- **定义位置**：`platform/runner/snapshot.py:279`（[查看源码](../../../../../platform/runner/snapshot.py#L279)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `abs_path` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `hexdigest()`
- **作用**：内部辅助 sha256 file（主要调用 `sha256`、`open`、`read`、`update`；返回 hexdigest()）
- **主要调用**：`sha256`、`open`、`read`、`update`、`hexdigest`


<a id="fn-11"></a>
### `_walk`

- **定义**：`def _walk(root: str, prefixes)`
- **定义位置**：`platform/runner/snapshot.py:290`（[查看源码](../../../../../platform/runner/snapshot.py#L290)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | `str` | — | 位置参数 | 是 | — |
  | `prefixes` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 entries`
- **作用**：遍历工作区，返回 (相对路径 -> 绝对路径, 相对路径 -> "file"|"symlink")。
- **主要调用**：`pop`、`join`、`list`、`scandir`、`sorted`、`any`、`_under_prefix`、`is_symlink`、`is_dir`、`append`、`is_file`

<details><summary>docstring / 说明原文</summary>

```text
遍历工作区，返回 (相对路径 -> 绝对路径, 相对路径 -> "file"|"symlink")。

- 符号链接只记录链接本身，不跟随，也不进入链接指向的目录；
- 特殊文件（管道、socket、设备）不记录。
```
</details>


<a id="fn-12"></a>
### `_entry_for`

- **定义**：`def _entry_for(abs_path: str, rel: str, max_bytes: int, skipped: list) -> dict`
- **定义位置**：`platform/runner/snapshot.py:325`（[查看源码](../../../../../platform/runner/snapshot.py#L325)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `abs_path` | `str` | — | 位置参数 | 是 | — |
  | `rel` | `str` | — | 位置参数 | 是 | — |
  | `max_bytes` | `int` | — | 位置参数 | 是 | — |
  | `skipped` | `list` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：算一个文件的条目摘要。
- **主要调用**：`lstat`、`islink`、`readlink`、`encode`、`sha256`、`len`、`append`、`_sha256_file`

<details><summary>docstring / 说明原文</summary>

```text
算一个文件的条目摘要。

符号链接：按链接目标路径记录（摘要 = 目标路径字符串的 sha256），不跟随。
普通文件：内容 sha256；超过 max_bytes 只记大小与 mtime，sha256 为 None。
```
</details>


<a id="fn-13"></a>
### `take_snapshot`

- **定义**：`def take_snapshot(root, *, ignore_prefixes = (), max_bytes = DEFAULT_MAX_BYTES) -> Snapshot`
- **定义位置**：`platform/runner/snapshot.py:362`（[查看源码](../../../../../platform/runner/snapshot.py#L362)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | — | — | 位置参数 | 是 | 工作区目录； |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `ignore_prefixes` | — | `()` | 仅关键字参数 | 否 | 额外忽略的目录前缀（相对 root，如 "runs"）； |
  | `max_bytes` | — | `DEFAULT_MAX_BYTES` | 仅关键字参数 | 否 | 单文件摘要上限，超过只记大小与 mtime 并进 digest_skipped。 |

- **输出类型**：标注 `Snapshot`；静态推断 `Snapshot()`
- **作用**：给工作区拍一张快照。
- **主要调用**：`abspath`、`expanduser`、`str`、`isdir`、`PlatformError`、`int`、`list`、`_normalize_prefix`、`append`、`insert`、`tuple`、`_walk`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
给工作区拍一张快照。

参数：
- root：工作区目录；
- ignore_prefixes：额外忽略的目录前缀（相对 root，如 "runs"）；
- max_bytes：单文件摘要上限，超过只记大小与 mtime 并进 digest_skipped。
```
</details>


<a id="fn-14"></a>
### `_same_entry`

- **定义**：`def _same_entry(before: dict, after: dict) -> bool`
- **定义位置**：`platform/runner/snapshot.py:411`（[查看源码](../../../../../platform/runner/snapshot.py#L411)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `before` | `dict` | — | 位置参数 | 是 | — |
  | `after` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：两次快照的条目是否一致。
- **主要调用**：`get`

<details><summary>docstring / 说明原文</summary>

```text
两次快照的条目是否一致。

两边都有摘要时只比摘要：改了又改回来（摘要相同）不算差异。
没有摘要可比（超大文件 / 读失败）时退到大小 + mtime，并标出这是弱比较。
```
</details>


<a id="fn-15"></a>
### `_dirty_matcher`

- **定义**：`def _dirty_matcher(baseline_dirty, root: str)`
- **定义位置**：`platform/runner/snapshot.py:427`（[查看源码](../../../../../platform/runner/snapshot.py#L427)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `baseline_dirty` | — | — | 位置参数 | 是 | — |
  | `root` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式 | 变量 excluded`
- **作用**：把 baseline_dirty 变成一个判断函数。
- **主要调用**：`set`、`list`、`str`、`isabs`、`relpath`、`_normalize_rel`、`add`

<details><summary>docstring / 说明原文</summary>

```text
把 baseline_dirty 变成一个判断函数。

gitops.ensure_baseline 返回的 Baseline.dirty_paths 是仓库相对路径，
可能是文件（"a.md"）也可能是目录（"sub/"）。目录级脏路径要覆盖其下所有文件。
```
</details>


<a id="fn-16"></a>
### `_dirty_matcher.<locals>.excluded`

- **定义**：`def excluded(path: str) -> bool`
- **定义位置**：`platform/runner/snapshot.py:449`（[查看源码](../../../../../platform/runner/snapshot.py#L449)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：函数 excluded（主要调用 `startswith`；返回 bool）
- **主要调用**：`startswith`


<a id="fn-17"></a>
### `diff_snapshots`

- **定义**：`def diff_snapshots(before, after, *, baseline_dirty = ()) -> dict`
- **定义位置**：`platform/runner/snapshot.py:460`（[查看源码](../../../../../platform/runner/snapshot.py#L460)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `before` | — | — | 位置参数 | 是 | — |
  | `after` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `baseline_dirty` | — | `()` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：比两次快照。
- **主要调用**：`isinstance`、`PlatformError`、`type`、`_dirty_matcher`、`sorted`、`set`、`excluded`、`get`、`append`、`dict`、`_same_entry`、`_status_map`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
比两次快照。

返回 {"changed": [...], "added": [...], "removed": [...], "status_changed": [...]}，
每项带 path 与前后摘要。baseline_dirty 里的路径排除（基线本来就脏）。
```
</details>
