# `tests/test_m8_export.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m8_export.py) · 行数 503 · 类 7 · 函数/方法 45

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m8_export.py`
- **语言/类型**：python
- **行数**：503
- **模块用途**：M8-T1 导出分享包的验收测试。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M8-T1 导出分享包的验收测试。

运行：python3 tests/test_m8_export.py

零依赖，只用标准库；夹具全在 tempfile 里。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`re`、`shutil`、`subprocess`、`sys`、`tempfile`、`unittest`、`flowpkg`、`core.errors`、`share.export`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 22 |
| `EXAMPLE` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'plan-review-fix')` | 29 |
| `CLI` | — | `os.path.join(ROOT, 'platform', 'cli.py')` | 30 |
| `SECRET_PATTERNS` | — | `(re.compile('sk-[A-Za-z0-9_\\\\-]{8,}'), re.compile('(?i)\\\\bBearer\\\\s+[A-Za-z0-9\\\\-._~+/]{8…` | 33 |
| `ABS_PATTERNS` | — | `(re.compile('(?<![\\\\w:/])/(?:Users\|home\|root\|opt\|var\|tmp\|etc\|usr\|private)(?:/\|\\\\b)'), re.…` | 41 |

## 类与继承

<a id="cls-0"></a>
### `FakeEvents`

- **定义位置**：`tests/test_m8_export.py:82`（[查看源码](../../../../tests/test_m8_export.py#L82)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`tests/test_m8_export.py`](test_m8_export.py.md)
- **作用**：记录 append 调用的假事件中心。
- **方法**（2）：`__init__`、`append`

<details><summary>docstring / 说明原文</summary>

```text
记录 append 调用的假事件中心。
```
</details>


<a id="cls-1"></a>
### `ExportCase`

- **定义位置**：`tests/test_m8_export.py:94`（[查看源码](../../../../tests/test_m8_export.py#L94)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m8_export.py`](test_m8_export.py.md)
- **作用**：从 examples/flow-packages/plan-review-fix 导一份分享包出来。
- **方法**（12）：`setUp`、`tearDown`、`test_output_layout_matches_source`、`test_manifest_hash_and_validate`、`test_meta_has_all_fields`、`test_every_node_harness_is_null`、`test_no_absolute_paths_in_output`、`test_no_secret_patterns_in_output`、`test_gitignore_blocks_credential_names`、`test_source_package_untouched`、`test_example_package_in_repo_untouched`、`test_no_git_dir_when_git_false`

<details><summary>docstring / 说明原文</summary>

```text
从 examples/flow-packages/plan-review-fix 导一份分享包出来。
```
</details>


<a id="cls-2"></a>
### `RejectCase`

- **定义位置**：`tests/test_m8_export.py:222`（[查看源码](../../../../tests/test_m8_export.py#L222)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m8_export.py`](test_m8_export.py.md)
- **作用**：坏包、坏密钥、坏输出目录：都得住手，且不留残骸。
- **方法**（12）：`setUp`、`tearDown`、`assert_out_clean`、`test_broken_source_is_rejected`、`test_broken_flow_field_is_rejected`、`test_secret_in_prompt_is_rejected`、`test_secret_field_in_flow_is_rejected`、`test_api_key_env_keeps_only_variable_name`、`test_api_key_env_with_real_value_is_rejected`、`test_absolute_path_in_flow_is_rejected`、`test_existing_nonempty_out_dir_is_rejected`、`test_second_export_to_same_dir_leaves_no_residue`

<details><summary>docstring / 说明原文</summary>

```text
坏包、坏密钥、坏输出目录：都得住手，且不留残骸。
```
</details>


<a id="cls-3"></a>
### `GitCase`

- **定义位置**：`tests/test_m8_export.py:353`（[查看源码](../../../../tests/test_m8_export.py#L353)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m8_export.py`](test_m8_export.py.md)
- **作用**：git：输出目录里建仓、首次提交并打 tag。
- **方法**（3）：`setUp`、`tearDown`、`test_git_init_commit_and_tag`

<details><summary>docstring / 说明原文</summary>

```text
--git：输出目录里建仓、首次提交并打 tag。
```
</details>


<a id="cls-4"></a>
### `ReadmeCase`

- **定义位置**：`tests/test_m8_export.py:388`（[查看源码](../../../../tests/test_m8_export.py#L388)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m8_export.py`](test_m8_export.py.md)
- **作用**：原包没有 README 时，按 flow 生成一份最小说明。
- **方法**（3）：`setUp`、`tearDown`、`test_generated_readme`

<details><summary>docstring / 说明原文</summary>

```text
原包没有 README 时，按 flow 生成一份最小说明。
```
</details>


<a id="cls-5"></a>
### `EventCase`

- **定义位置**：`tests/test_m8_export.py:415`（[查看源码](../../../../tests/test_m8_export.py#L415)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m8_export.py`](test_m8_export.py.md)
- **作用**：给了 events 就落一条 share.exported。
- **方法**（1）：`test_share_exported_event`

<details><summary>docstring / 说明原文</summary>

```text
给了 events 就落一条 share.exported。
```
</details>


<a id="cls-6"></a>
### `CliCase`

- **定义位置**：`tests/test_m8_export.py:438`（[查看源码](../../../../tests/test_m8_export.py#L438)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m8_export.py`](test_m8_export.py.md)
- **作用**：platform export / import 两个子命令。
- **方法**（8）：`setUp`、`tearDown`、`run_cli`、`test_export_cli`、`test_export_cli_with_out_flag`、`test_export_cli_on_broken_package_fails`、`test_import_subcommand_help`、`test_top_level_help_lists_export_and_import`

<details><summary>docstring / 说明原文</summary>

```text
platform export / import 两个子命令。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `sha256_file`

- **定义**：`def sha256_file(path)`
- **定义位置**：`tests/test_m8_export.py:47`（[查看源码](../../../../tests/test_m8_export.py#L47)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `hexdigest()`
- **作用**：函数 sha256 file（主要调用 `sha256`、`open`、`iter`、`update`；返回 hexdigest()）
- **主要调用**：`sha256`、`open`、`iter`、`update`、`hexdigest`


<a id="fn-1"></a>
### `tree_hashes`

- **定义**：`def tree_hashes(root)`
- **定义位置**：`tests/test_m8_export.py:55`（[查看源码](../../../../tests/test_m8_export.py#L55)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：目录里每个文件的 sha256（相对路径 → sha256），跳过 .git。
- **主要调用**：`walk`、`sorted`、`join`、`relpath`、`sha256_file`

<details><summary>docstring / 说明原文</summary>

```text
目录里每个文件的 sha256（相对路径 → sha256），跳过 .git。
```
</details>


<a id="fn-2"></a>
### `rel_files`

- **定义**：`def rel_files(root)`
- **定义位置**：`tests/test_m8_export.py:67`（[查看源码](../../../../tests/test_m8_export.py#L67)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sorted()`
- **作用**：函数 rel files（主要调用 `walk`、`sorted`、`join`、`append`；返回 sorted()）
- **主要调用**：`walk`、`sorted`、`join`、`append`、`relpath`


<a id="fn-3"></a>
### `read_text`

- **定义**：`def read_text(path)`
- **定义位置**：`tests/test_m8_export.py:77`（[查看源码](../../../../tests/test_m8_export.py#L77)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `read()`
- **作用**：读取 text（主要调用 `open`、`read`；返回 read()）
- **主要调用**：`open`、`read`


<a id="fn-4"></a>
### `FakeEvents.__init__`

- **定义**：`def __init__(self)`
- **定义位置**：`tests/test_m8_export.py:85`（[查看源码](../../../../tests/test_m8_export.py#L85)）
- **种类与所属**：方法，属于类 `FakeEvents`（[FakeEvents](test_m8_export.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `FakeEvents` 实例


<a id="fn-5"></a>
### `FakeEvents.append`

- **定义**：`def append(self, type, **kwargs)`
- **定义位置**：`tests/test_m8_export.py:88`（[查看源码](../../../../tests/test_m8_export.py#L88)）
- **种类与所属**：方法，属于类 `FakeEvents`（[FakeEvents](test_m8_export.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `type` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 append（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-6"></a>
### `ExportCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m8_export.py:97`（[查看源码](../../../../tests/test_m8_export.py#L97)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`copytree`、`export_package`）
- **主要调用**：`mkdtemp`、`join`、`copytree`、`export_package`


<a id="fn-7"></a>
### `ExportCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m8_export.py:104`（[查看源码](../../../../tests/test_m8_export.py#L104)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-8"></a>
### `ExportCase.test_output_layout_matches_source`

- **定义**：`def test_output_layout_matches_source(self)`
- **定义位置**：`tests/test_m8_export.py:108`（[查看源码](../../../../tests/test_m8_export.py#L108)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：output layout matches source；调用 rel_files、assertEqual、sorted
- **主要调用**：`rel_files`、`assertEqual`、`sorted`、`set`、`open`、`join`、`read`


<a id="fn-9"></a>
### `ExportCase.test_manifest_hash_and_validate`

- **定义**：`def test_manifest_hash_and_validate(self)`
- **定义位置**：`tests/test_m8_export.py:123`（[查看源码](../../../../tests/test_m8_export.py#L123)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：manifest hash and validate；调用 loads、read_text、join
- **主要调用**：`loads`、`read_text`、`join`、`assertEqual`、`workflow_hash`、`validate`、`str`


<a id="fn-10"></a>
### `ExportCase.test_meta_has_all_fields`

- **定义**：`def test_meta_has_all_fields(self)`
- **定义位置**：`tests/test_m8_export.py:133`（[查看源码](../../../../tests/test_m8_export.py#L133)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：meta has all fields；调用 loads、read_text、join
- **主要调用**：`loads`、`read_text`、`join`、`assertIn`、`assertEqual`、`workflow_hash`


<a id="fn-11"></a>
### `ExportCase.test_every_node_harness_is_null`

- **定义**：`def test_every_node_harness_is_null(self)`
- **定义位置**：`tests/test_m8_export.py:153`（[查看源码](../../../../tests/test_m8_export.py#L153)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：every node harness is null；调用 loads、read_text、join
- **主要调用**：`loads`、`read_text`、`join`、`assertTrue`、`assertIn`、`assertIsNone`


<a id="fn-12"></a>
### `ExportCase.test_no_absolute_paths_in_output`

- **定义**：`def test_no_absolute_paths_in_output(self)`
- **定义位置**：`tests/test_m8_export.py:161`（[查看源码](../../../../tests/test_m8_export.py#L161)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no absolute paths in output；调用 rel_files、read_text、join
- **主要调用**：`rel_files`、`read_text`、`join`、`assertNotIn`、`str`、`assertIsNone`、`search`、`loads`、`get`、`isinstance`、`assertFalse`、`startswith`


<a id="fn-13"></a>
### `ExportCase.test_no_secret_patterns_in_output`

- **定义**：`def test_no_secret_patterns_in_output(self)`
- **定义位置**：`tests/test_m8_export.py:187`（[查看源码](../../../../tests/test_m8_export.py#L187)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no secret patterns in output；调用 rel_files、read_text、join
- **主要调用**：`rel_files`、`read_text`、`join`、`assertIsNone`、`search`


<a id="fn-14"></a>
### `ExportCase.test_gitignore_blocks_credential_names`

- **定义**：`def test_gitignore_blocks_credential_names(self)`
- **定义位置**：`tests/test_m8_export.py:196`（[查看源码](../../../../tests/test_m8_export.py#L196)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：gitignore blocks credential names；调用 read_text、join、assertTrue
- **主要调用**：`read_text`、`join`、`assertTrue`、`any`、`splitlines`


<a id="fn-15"></a>
### `ExportCase.test_source_package_untouched`

- **定义**：`def test_source_package_untouched(self)`
- **定义位置**：`tests/test_m8_export.py:205`（[查看源码](../../../../tests/test_m8_export.py#L205)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：source package untouched；调用 tree_hashes、export_package、join
- **主要调用**：`tree_hashes`、`export_package`、`join`、`assertEqual`


<a id="fn-16"></a>
### `ExportCase.test_example_package_in_repo_untouched`

- **定义**：`def test_example_package_in_repo_untouched(self)`
- **定义位置**：`tests/test_m8_export.py:210`（[查看源码](../../../../tests/test_m8_export.py#L210)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：example package in repo untouched；调用 tree_hashes、export_package、join
- **主要调用**：`tree_hashes`、`export_package`、`join`、`assertEqual`


<a id="fn-17"></a>
### `ExportCase.test_no_git_dir_when_git_false`

- **定义**：`def test_no_git_dir_when_git_false(self)`
- **定义位置**：`tests/test_m8_export.py:216`（[查看源码](../../../../tests/test_m8_export.py#L216)）
- **种类与所属**：方法，属于类 `ExportCase`（[ExportCase](test_m8_export.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：no git dir when git false；调用 assertFalse、exists、join
- **主要调用**：`assertFalse`、`exists`、`join`


<a id="fn-18"></a>
### `RejectCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m8_export.py:225`（[查看源码](../../../../tests/test_m8_export.py#L225)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`copytree`）
- **主要调用**：`mkdtemp`、`join`、`copytree`


<a id="fn-19"></a>
### `RejectCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m8_export.py:231`（[查看源码](../../../../tests/test_m8_export.py#L231)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-20"></a>
### `RejectCase.assert_out_clean`

- **定义**：`def assert_out_clean(self)`
- **定义位置**：`tests/test_m8_export.py:234`（[查看源码](../../../../tests/test_m8_export.py#L234)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 assert out clean（主要调用 `exists`、`assertEqual`、`listdir`）
- **主要调用**：`exists`、`assertEqual`、`listdir`


<a id="fn-21"></a>
### `RejectCase.test_broken_source_is_rejected`

- **定义**：`def test_broken_source_is_rejected(self)`
- **定义位置**：`tests/test_m8_export.py:241`（[查看源码](../../../../tests/test_m8_export.py#L241)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：broken source is rejected；调用 join、open、write
- **主要调用**：`join`、`open`、`write`、`assertRaises`、`export_package`、`assertEqual`、`assertFalse`、`exists`、`assert_out_clean`


<a id="fn-22"></a>
### `RejectCase.test_broken_flow_field_is_rejected`

- **定义**：`def test_broken_flow_field_is_rejected(self)`
- **定义位置**：`tests/test_m8_export.py:251`（[查看源码](../../../../tests/test_m8_export.py#L251)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：broken flow field is rejected；调用 join、loads、read_text
- **主要调用**：`join`、`loads`、`read_text`、`open`、`dump`、`write_manifest`、`assertRaises`、`export_package`、`assertEqual`、`assertFalse`、`exists`


<a id="fn-23"></a>
### `RejectCase.test_secret_in_prompt_is_rejected`

- **定义**：`def test_secret_in_prompt_is_rejected(self)`
- **定义位置**：`tests/test_m8_export.py:264`（[查看源码](../../../../tests/test_m8_export.py#L264)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：secret in prompt is rejected；调用 join、open、write
- **主要调用**：`join`、`open`、`write`、`write_manifest`、`assertEqual`、`validate`、`assertRaises`、`export_package`、`assertIn`、`assertFalse`、`exists`、`assert_out_clean`


<a id="fn-24"></a>
### `RejectCase.test_secret_field_in_flow_is_rejected`

- **定义**：`def test_secret_field_in_flow_is_rejected(self)`
- **定义位置**：`tests/test_m8_export.py:279`（[查看源码](../../../../tests/test_m8_export.py#L279)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：secret field in flow is rejected；调用 join、loads、read_text
- **主要调用**：`join`、`loads`、`read_text`、`open`、`dump`、`write_manifest`、`assertRaises`、`export_package`、`assertEqual`、`assertFalse`、`exists`


<a id="fn-25"></a>
### `RejectCase.test_api_key_env_keeps_only_variable_name`

- **定义**：`def test_api_key_env_keeps_only_variable_name(self)`
- **定义位置**：`tests/test_m8_export.py:291`（[查看源码](../../../../tests/test_m8_export.py#L291)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：api key env keeps only variable name；调用 join、loads、read_text
- **主要调用**：`join`、`loads`、`read_text`、`open`、`dump`、`write_manifest`、`export_package`、`assertEqual`


<a id="fn-26"></a>
### `RejectCase.test_api_key_env_with_real_value_is_rejected`

- **定义**：`def test_api_key_env_with_real_value_is_rejected(self)`
- **定义位置**：`tests/test_m8_export.py:302`（[查看源码](../../../../tests/test_m8_export.py#L302)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：api key env with real value is rejected；调用 join、loads、read_text
- **主要调用**：`join`、`loads`、`read_text`、`open`、`dump`、`write_manifest`、`assertRaises`、`export_package`、`assertEqual`、`assertFalse`、`exists`


<a id="fn-27"></a>
### `RejectCase.test_absolute_path_in_flow_is_rejected`

- **定义**：`def test_absolute_path_in_flow_is_rejected(self)`
- **定义位置**：`tests/test_m8_export.py:315`（[查看源码](../../../../tests/test_m8_export.py#L315)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：absolute path in flow is rejected；调用 join、loads、read_text
- **主要调用**：`join`、`loads`、`read_text`、`open`、`dump`、`write_manifest`、`assertRaises`、`export_package`、`assertEqual`、`assertFalse`、`exists`


<a id="fn-28"></a>
### `RejectCase.test_existing_nonempty_out_dir_is_rejected`

- **定义**：`def test_existing_nonempty_out_dir_is_rejected(self)`
- **定义位置**：`tests/test_m8_export.py:328`（[查看源码](../../../../tests/test_m8_export.py#L328)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：existing nonempty out dir is rejected；调用 makedirs、join、open
- **主要调用**：`makedirs`、`join`、`open`、`write`、`assertRaises`、`export_package`、`assertEqual`、`listdir`、`read_text`


<a id="fn-29"></a>
### `RejectCase.test_second_export_to_same_dir_leaves_no_residue`

- **定义**：`def test_second_export_to_same_dir_leaves_no_residue(self)`
- **定义位置**：`tests/test_m8_export.py:340`（[查看源码](../../../../tests/test_m8_export.py#L340)）
- **种类与所属**：方法，属于类 `RejectCase`（[RejectCase](test_m8_export.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：second export to same dir leaves no residue；调用 export_package、tree_hashes、assertEqual
- **主要调用**：`export_package`、`tree_hashes`、`assertEqual`、`AssertionError`
- **可能抛出**：`AssertionError`


<a id="fn-30"></a>
### `GitCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m8_export.py:356`（[查看源码](../../../../tests/test_m8_export.py#L356)）
- **种类与所属**：方法，属于类 `GitCase`（[GitCase](test_m8_export.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`copytree`）
- **主要调用**：`mkdtemp`、`join`、`copytree`


<a id="fn-31"></a>
### `GitCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m8_export.py:362`（[查看源码](../../../../tests/test_m8_export.py#L362)）
- **种类与所属**：方法，属于类 `GitCase`（[GitCase](test_m8_export.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-32"></a>
### `GitCase.test_git_init_commit_and_tag`

- **定义**：`def test_git_init_commit_and_tag(self)`
- **定义位置**：`tests/test_m8_export.py:366`（[查看源码](../../../../tests/test_m8_export.py#L366)）
- **种类与所属**：方法，属于类 `GitCase`（[GitCase](test_m8_export.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@unittest.skipUnless(shutil.which('git'), '本机没有 git')`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：git init commit and tag；调用 export_package、assertTrue、isdir
- **主要调用**：`export_package`、`assertTrue`、`isdir`、`join`、`run`、`assertIn`、`assertEqual`、`len`、`skipUnless`、`which`


<a id="fn-33"></a>
### `ReadmeCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m8_export.py:391`（[查看源码](../../../../tests/test_m8_export.py#L391)）
- **种类与所属**：方法，属于类 `ReadmeCase`（[ReadmeCase](test_m8_export.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`copytree`、`remove`）
- **主要调用**：`mkdtemp`、`join`、`copytree`、`remove`、`write_manifest`


<a id="fn-34"></a>
### `ReadmeCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m8_export.py:399`（[查看源码](../../../../tests/test_m8_export.py#L399)）
- **种类与所属**：方法，属于类 `ReadmeCase`（[ReadmeCase](test_m8_export.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-35"></a>
### `ReadmeCase.test_generated_readme`

- **定义**：`def test_generated_readme(self)`
- **定义位置**：`tests/test_m8_export.py:402`（[查看源码](../../../../tests/test_m8_export.py#L402)）
- **种类与所属**：方法，属于类 `ReadmeCase`（[ReadmeCase](test_m8_export.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：generated readme；调用 export_package、read_text、join
- **主要调用**：`export_package`、`read_text`、`join`、`assertIn`、`assertNotIn`


<a id="fn-36"></a>
### `EventCase.test_share_exported_event`

- **定义**：`def test_share_exported_event(self)`
- **定义位置**：`tests/test_m8_export.py:418`（[查看源码](../../../../tests/test_m8_export.py#L418)）
- **种类与所属**：方法，属于类 `EventCase`（[EventCase](test_m8_export.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：share exported event；调用 mkdtemp、join、copytree
- **主要调用**：`mkdtemp`、`join`、`copytree`、`FakeEvents`、`export_package`、`assertEqual`、`len`、`get`、`assertIn`、`rmtree`


<a id="fn-37"></a>
### `CliCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m8_export.py:441`（[查看源码](../../../../tests/test_m8_export.py#L441)）
- **种类与所属**：方法，属于类 `CliCase`（[CliCase](test_m8_export.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`）
- **主要调用**：`mkdtemp`


<a id="fn-38"></a>
### `CliCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m8_export.py:444`（[查看源码](../../../../tests/test_m8_export.py#L444)）
- **种类与所属**：方法，属于类 `CliCase`（[CliCase](test_m8_export.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-39"></a>
### `CliCase.run_cli`

- **定义**：`def run_cli(self, argv)`
- **定义位置**：`tests/test_m8_export.py:447`（[查看源码](../../../../tests/test_m8_export.py#L447)）
- **种类与所属**：方法，属于类 `CliCase`（[CliCase](test_m8_export.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `argv` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `run()`
- **作用**：运行 cli（主要调用 `run`、`list`；返回 run()）
- **主要调用**：`run`、`list`


<a id="fn-40"></a>
### `CliCase.test_export_cli`

- **定义**：`def test_export_cli(self)`
- **定义位置**：`tests/test_m8_export.py:455`（[查看源码](../../../../tests/test_m8_export.py#L455)）
- **种类与所属**：方法，属于类 `CliCase`（[CliCase](test_m8_export.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：export cli；调用 join、run_cli、assertEqual
- **主要调用**：`join`、`run_cli`、`assertEqual`、`loads`、`realpath`、`assertTrue`、`startswith`、`assertGreater`、`assertFalse`、`isfile`、`str`、`validate`


<a id="fn-41"></a>
### `CliCase.test_export_cli_with_out_flag`

- **定义**：`def test_export_cli_with_out_flag(self)`
- **定义位置**：`tests/test_m8_export.py:471`（[查看源码](../../../../tests/test_m8_export.py#L471)）
- **种类与所属**：方法，属于类 `CliCase`（[CliCase](test_m8_export.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：export cli with out flag；调用 join、run_cli、assertEqual
- **主要调用**：`join`、`run_cli`、`assertEqual`、`assertTrue`、`isfile`


<a id="fn-42"></a>
### `CliCase.test_export_cli_on_broken_package_fails`

- **定义**：`def test_export_cli_on_broken_package_fails(self)`
- **定义位置**：`tests/test_m8_export.py:477`（[查看源码](../../../../tests/test_m8_export.py#L477)）
- **种类与所属**：方法，属于类 `CliCase`（[CliCase](test_m8_export.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：export cli on broken package fails；调用 join、copytree、open
- **主要调用**：`join`、`copytree`、`open`、`write`、`run_cli`、`assertEqual`、`assertIn`、`assertFalse`、`exists`


<a id="fn-43"></a>
### `CliCase.test_import_subcommand_help`

- **定义**：`def test_import_subcommand_help(self)`
- **定义位置**：`tests/test_m8_export.py:488`（[查看源码](../../../../tests/test_m8_export.py#L488)）
- **种类与所属**：方法，属于类 `CliCase`（[CliCase](test_m8_export.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：import subcommand help；调用 run_cli、assertEqual、assertIn
- **主要调用**：`run_cli`、`assertEqual`、`assertIn`


<a id="fn-44"></a>
### `CliCase.test_top_level_help_lists_export_and_import`

- **定义**：`def test_top_level_help_lists_export_and_import(self)`
- **定义位置**：`tests/test_m8_export.py:495`（[查看源码](../../../../tests/test_m8_export.py#L495)）
- **种类与所属**：方法，属于类 `CliCase`（[CliCase](test_m8_export.py.md#cls-6)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：top level help lists export and import；调用 run_cli、assertEqual、assertIn
- **主要调用**：`run_cli`、`assertEqual`、`assertIn`
