# `platform/share/export.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/share/export.py) · 行数 632 · 类 0 · 函数/方法 16

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/share/export.py`
- **语言/类型**：python
- **行数**：632
- **模块用途**：分享包导出（M8-T1）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
分享包导出（M8-T1）。

把一个已过 M1 十项校验的工作流包导成"分享包"目录：

- flow.json：每个 node 的 harness 置 null；去掉一切本机绝对路径；provider／model／prompt
  作为参考实现保留。
- README.md：原包有就原样拷；没有就按 flow 生成一份最小说明。
- meta.json：分享包元信息（format=cafe.share、来源工作流 id 与 hash、导出时间、导出器）。
- prompts/、schemas/：原样拷。
- .gitignore：挡住 .env、*.key 以及文件名里带 token／credential／secret 的凭据文件。
- MANIFEST.sha256.json：用 flowpkg.write_manifest 重算。

硬约束：
- 源包校验不过（有 ERROR 级 finding）→ 抛 PlatformError(PRECONDITION_FAILED)，一个文件都不许写。
- 导出后必须再跑一次 flowpkg.validate(out_dir)；不过就报错并删掉刚写的输出目录。
- 导出物里不许出现密钥样式（sk-…、Bearer …、api_key=…、password=… 等）；
  api_key_env 只允许留环境变量名。
- 分享包不含绝对路径。

只用标准库，零依赖。不许改 platform/flowpkg.py（本模块只调用它）。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`re`、`shutil`、`subprocess`、`sys`、`datetime`、`pathlib`、`flowpkg`、`core.errors`、`core.events`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_HERE` | — | `Path(__file__).resolve().parent.parent` | 37 |
| `__all__` | — | `['export_package', 'SHARE_FORMAT', 'SHARE_FORMAT_VERSION', 'EXPORTER', 'GITIGNORE_TEXT']` | 45 |
| `SHARE_FORMAT` | — | `'cafe.share'` | 55 |
| `SHARE_FORMAT_VERSION` | — | `'1.0.0'` | 56 |
| `EXPORTER` | — | `'cafe'` | 59 |
| `GITIGNORE_TEXT` | — | `'# 分享包不收凭据文件\\n.env\\n.env.*\\n*.key\\n*.pem\\n*.p12\\n*token*\\n*Token*\\n*TOKEN*\\n*secret*\\n*Se…` | 62 |
| `_PATH_KEYS` | — | `('path', 'file', 'dir', 'schema', 'template_file', 'system_file')` | 82 |
| `_PATH_KEY_SUFFIXES` | — | `('_path', '_file')` | 85 |
| `_ABS_PATH_RE` | — | `re.compile('(?<![\\\\w:/])/(?:Users\|home\|root\|opt\|var\|tmp\|etc\|usr\|private\|Volumes\|Applicati…` | 88 |
| `_WIN_ABS_RE` | — | `re.compile('(?<![\\\\w])[A-Za-z]:[\\\\\\\\/]')` | 93 |
| `_ENV_NAME_RE` | — | `re.compile('^[A-Z][A-Z0-9_]*$')` | 96 |
| `_SECRET_TEXT_RES` | — | `(re.compile('sk-[A-Za-z0-9_\\\\-]{8,}'), re.compile('(?i)\\\\bBearer\\\\s+[A-Za-z0-9\\\\-._~+/]{8…` | 100 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_split_words`

- **定义**：`def _split_words(key)`
- **定义位置**：`platform/share/export.py:119`（[查看源码](../../../../../platform/share/export.py#L119)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器`
- **作用**：把键名切成词：下划线、短横线、点是分隔符，驼峰是边界。
- **主要调用**：`sub`、`lower`、`split`

<details><summary>docstring / 说明原文</summary>

```text
把键名切成词：下划线、短横线、点是分隔符，驼峰是边界。
```
</details>


<a id="fn-1"></a>
### `_is_sensitive_key`

- **定义**：`def _is_sensitive_key(key)`
- **定义位置**：`platform/share/export.py:126`（[查看源码](../../../../../platform/share/export.py#L126)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | any()`
- **作用**：敏感键判定（照 core.events 的口径），但"末词是 env"要放过。
- **主要调用**：`isinstance`、`_split_words`、`any`

<details><summary>docstring / 说明原文</summary>

```text
敏感键判定（照 core.events 的口径），但"末词是 env"要放过。

api_key_env 这类键的值是环境变量名，不是密钥值，允许原样保留。
```
</details>


<a id="fn-2"></a>
### `_is_env_name_key`

- **定义**：`def _is_env_name_key(key)`
- **定义位置**：`platform/share/export.py:143`（[查看源码](../../../../../platform/share/export.py#L143)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | any()`
- **作用**：键是不是"环境变量名"型（api_key_env、token_env …）。
- **主要调用**：`isinstance`、`_split_words`、`any`

<details><summary>docstring / 说明原文</summary>

```text
键是不是"环境变量名"型（api_key_env、token_env …）。
```
</details>


<a id="fn-3"></a>
### `_is_path_key`

- **定义**：`def _is_path_key(key)`
- **定义位置**：`platform/share/export.py:151`（[查看源码](../../../../../platform/share/export.py#L151)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | endswith()`
- **作用**：内部辅助 is path key（主要调用 `isinstance`、`endswith`；返回 bool/endswith()）
- **主要调用**：`isinstance`、`endswith`


<a id="fn-4"></a>
### `_check_relative_path`

- **定义**：`def _check_relative_path(value, where)`
- **定义位置**：`platform/share/export.py:159`（[查看源码](../../../../../platform/share/export.py#L159)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |
  | `where` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：路径字段必须是包内相对路径；绝对路径或含 .. 就抛错。
- **主要调用**：`isinstance`、`strip`、`replace`、`startswith`、`search`、`PlatformError`、`split`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
路径字段必须是包内相对路径；绝对路径或含 .. 就抛错。
```
</details>


<a id="fn-5"></a>
### `_walk_strings`

- **定义**：`def _walk_strings(obj)`
- **定义位置**：`platform/share/export.py:178`（[查看源码](../../../../../platform/share/export.py#L178)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `生成器`
- **作用**：遍历所有字符串值（含字典的键）。
- **主要调用**：`isinstance`、`items`、`_walk_strings`

<details><summary>docstring / 说明原文</summary>

```text
遍历所有字符串值（含字典的键）。
```
</details>


<a id="fn-6"></a>
### `_walk_json`

- **定义**：`def _walk_json(obj, path = '')`
- **定义位置**：`platform/share/export.py:193`（[查看源码](../../../../../platform/share/export.py#L193)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |
  | `path` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `生成器`
- **作用**：遍历所有 (键路径, 键, 值)。
- **主要调用**：`isinstance`、`items`、`str`、`_walk_json`、`enumerate`

<details><summary>docstring / 说明原文</summary>

```text
遍历所有 (键路径, 键, 值)。
```
</details>


<a id="fn-7"></a>
### `_clean_output`

- **定义**：`def _clean_output(out_dir, created)`
- **定义位置**：`platform/share/export.py:209`（[查看源码](../../../../../platform/share/export.py#L209)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `out_dir` | — | — | 位置参数 | 是 | — |
  | `created` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：导出失败时的清理：自己建的就整个删，本来就有（空目录）的就清空。
- **主要调用**：`rmtree`、`str`、`is_dir`、`list`、`iterdir`、`is_symlink`、`unlink`

<details><summary>docstring / 说明原文</summary>

```text
导出失败时的清理：自己建的就整个删，本来就有（空目录）的就清空。
```
</details>


<a id="fn-8"></a>
### `_sanitize_flow`

- **定义**：`def _sanitize_flow(flow, src_dir)`
- **定义位置**：`platform/share/export.py:231`（[查看源码](../../../../../platform/share/export.py#L231)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | — | — | 位置参数 | 是 | — |
  | `src_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 flow`
- **作用**：把 flow 改成可分享的形状：harness 置 null，路径必须是包内相对路径。
- **主要调用**：`isinstance`、`PlatformError`、`get`、`enumerate`、`_walk_json`、`_is_path_key`、`_check_relative_path`、`str`、`_walk_strings`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
把 flow 改成可分享的形状：harness 置 null，路径必须是包内相对路径。
```
</details>


<a id="fn-9"></a>
### `_build_readme`

- **定义**：`def _build_readme(flow, exported_id, source_id, source_hash)`
- **定义位置**：`platform/share/export.py:265`（[查看源码](../../../../../platform/share/export.py#L265)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `flow` | — | — | 位置参数 | 是 | — |
  | `exported_id` | — | — | 位置参数 | 是 | — |
  | `source_id` | — | — | 位置参数 | 是 | — |
  | `source_hash` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：原包没有 README 时，按 flow 生成一份最小说明。
- **主要调用**：`isinstance`、`get`、`append`、`str`、`sorted`、`join`、`enumerate`

<details><summary>docstring / 说明原文</summary>

```text
原包没有 README 时，按 flow 生成一份最小说明。
```
</details>


<a id="fn-10"></a>
### `_scan_text_for_secrets`

- **定义**：`def _scan_text_for_secrets(text)`
- **定义位置**：`platform/share/export.py:353`（[查看源码](../../../../../platform/share/export.py#L353)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `str | 表达式 | None`
- **作用**：文本里的密钥样式。返回第一条命中（没有就返回 None）。
- **主要调用**：`redact`、`enumerate`、`search`、`group`

<details><summary>docstring / 说明原文</summary>

```text
文本里的密钥样式。返回第一条命中（没有就返回 None）。
```
</details>


<a id="fn-11"></a>
### `_scan_json_for_secrets`

- **定义**：`def _scan_json_for_secrets(obj)`
- **定义位置**：`platform/share/export.py:370`（[查看源码](../../../../../platform/share/export.py#L370)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式 | None`
- **作用**：JSON 里的密钥：敏感键的值、以及环境变量名键的值必须是变量名。
- **主要调用**：`_walk_json`、`_is_env_name_key`、`isinstance`、`strip`、`match`、`_is_sensitive_key`

<details><summary>docstring / 说明原文</summary>

```text
JSON 里的密钥：敏感键的值、以及环境变量名键的值必须是变量名。
```
</details>


<a id="fn-12"></a>
### `_scan_output`

- **定义**：`def _scan_output(out_dir)`
- **定义位置**：`platform/share/export.py:392`（[查看源码](../../../../../platform/share/export.py#L392)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `out_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式 | None`
- **作用**：扫一遍输出目录。返回第一条问题（没有就返回 None）。
- **主要调用**：`walk`、`str`、`sorted`、`join`、`relpath`、`open`、`read`、`_scan_text_for_secrets`、`endswith`、`loads`、`_scan_json_for_secrets`

<details><summary>docstring / 说明原文</summary>

```text
扫一遍输出目录。返回第一条问题（没有就返回 None）。
```
</details>


<a id="fn-13"></a>
### `_git_init`

- **定义**：`def _git_init(out_dir, version)`
- **定义位置**：`platform/share/export.py:423`（[查看源码](../../../../../platform/share/export.py#L423)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `out_dir` | — | — | 位置参数 | 是 | — |
  | `version` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：在输出目录里 git init 并首次提交，打 tag v<version>。
- **主要调用**：`which`、`PlatformError`、`str`、`dict`、`update`、`run`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
在输出目录里 git init 并首次提交，打 tag v<version>。
```
</details>


<a id="fn-14"></a>
### `_git_init.<locals>.run`

- **定义**：`def run(argv, message)`
- **定义位置**：`platform/share/export.py:442`（[查看源码](../../../../../platform/share/export.py#L442)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 run（主要调用 `run`、`list`、`str`、`PlatformError`）
- **主要调用**：`run`、`list`、`str`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-15"></a>
### `export_package`

- **定义**：`def export_package(src_dir, out_dir, *, events = None, git = False)`
- **定义位置**：`platform/share/export.py:477`（[查看源码](../../../../../platform/share/export.py#L477)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `src_dir` | — | — | 位置参数 | 是 | — |
  | `out_dir` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `events` | — | `None` | 仅关键字参数 | 否 | — |
  | `git` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：把工作流包导成分享包。
- **主要调用**：`Path`、`is_dir`、`PlatformError`、`str`、`validate`、`join`、`load_json`、`isinstance`、`get`、`workflow_hash`、`exists`、`any`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
把工作流包导成分享包。

返回 {"out", "workflow_id", "workflow_hash", "files", "git"}。
```
</details>
