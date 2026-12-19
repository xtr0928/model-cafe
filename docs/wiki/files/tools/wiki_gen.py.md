# `tools/wiki_gen.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tools/wiki_gen.py) · 行数 1762 · 类 0 · 函数/方法 54

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tools/wiki_gen.py`
- **语言/类型**：python
- **行数**：1762
- **模块用途**：Model Cafe 代码 Wiki 生成器（零第三方依赖）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe 代码 Wiki 生成器（零第三方依赖）。

用法：
    python3 tools/wiki_gen.py
    make wiki

生成内容：
    docs/wiki/README.md                Wiki 首页与阅读指南
    docs/wiki/architecture.md          架构、模块关系与核心执行链
    docs/wiki/files-index.md           全仓库文件索引
    docs/wiki/non-code-files.md        非代码文件目录（配置/文档/夹具/日志）
    docs/wiki/classes.md               全项目类与继承关系
    docs/wiki/function-index*.md       函数/方法速查索引（按区域拆分）
    docs/wiki/files/<path>.md          每个代码文件的逐函数详细页

范围：
- 详细页覆盖所有 tracked 的代码文件：.py / .js / .mjs / .sh / .html / .css 与 mc；
- Python 使用 AST 提取类、继承、方法、函数、嵌套函数、参数、注解、返回推断、
  调用、抛出异常与 docstring；JavaScript 使用静态正则提取函数与返回片段；
- 非代码文件（JSON/TOML/YAML/Markdown/日志/夹具等）统一进入 non-code-files.md。
```
</details>

## 依赖导入

`__future__`、`ast`、`hashlib`、`json`、`os`、`posixpath`、`re`、`subprocess`、`sys`、`tomllib`、`collections`、`datetime`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 40 |
| `WIKI_DIR` | — | `ROOT / 'docs' / 'wiki'` | 41 |
| `FILES_DIR` | — | `WIKI_DIR / 'files'` | 42 |
| `FUNCTION_INDEX_DIR` | — | `WIKI_DIR / 'function-index'` | 43 |
| `CODE_SUFFIXES` | — | `('.py', '.js', '.mjs', '.sh', '.html', '.css')` | 45 |
| `CODE_NAMES` | — | `{'mc'}` | 46 |
| `IGNORED_PREFIXES` | — | `('docs/wiki/',)` | 47 |
| `IGNORED_DIRS` | — | `{'.git', '__pycache__', 'reference', 'exports', 'workbench_data', '.venv', 'node_modules'}` | 48 |
| `VERB_MAP` | — | `(('get_', '获取'), ('list_', '列出'), ('load_', '加载'), ('read_', '读取'), ('write_', '写入'), ('s…` | 50 |
| `JS_VERB_MAP` | — | `{'render': '渲染', 'load': '加载', 'refresh': '刷新', 'fetch': '获取', 'api': '调用 API', 'open': '…` | 71 |
| `JS_FUNC_RE` | — | `re.compile('^(\\\\s*)(?:export\\\\s+)?(async\\\\s+)?function\\\\s+([A-Za-z_$][\\\\w$]*)\\\\s*\\\\(([^)]…` | 620 |
| `JS_ARROW_RE` | — | `re.compile('^(\\\\s*)(?:export\\\\s+)?(?:const\|let\|var)\\\\s+([A-Za-z_$][\\\\w$]*)\\\\s*=\\\\s*(async…` | 621 |
| `JS_CLASS_RE` | — | `re.compile('^(\\\\s*)(?:export\\\\s+)?class\\\\s+([A-Za-z_$][\\\\w$]*)(?:\\\\s+extends\\\\s+([A-Za-z_…` | 625 |
| `JS_SPECIAL_PURPOSE` | — | `{'$': 'DOM 单元素查询（querySelector）', '$$': 'DOM 多元素查询（querySelectorAll）', 'esc': 'HTML 转义，防止…` | 684 |
| `SHELL_FUNC_RE` | — | `re.compile('^\\\\s*(?:function\\\\s+)?([A-Za-z_]\\\\w*)\\\\s*\\\\(\\\\)\\\\s*\\\\{')` | 811 |
| `FUNCTION_INDEX_TITLES` | — | `{'platform-core': 'platform/core 核心事件与基础库', 'platform-runner': 'platform/runner 执行引擎', 'p…` | 1378 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `tracked_files`

- **定义**：`def tracked_files() -> list[str]`
- **定义位置**：`tools/wiki_gen.py:87`（[查看源码](../../../../tools/wiki_gen.py#L87)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `list[str]`；静态推断 `变量 out`
- **作用**：返回所有纳入仓库的文件（含未提交的新文件，排除 wiki 自身与运行目录）。
- **主要调用**：`set`、`check_output`、`str`、`update`、`decode`、`walk`、`Path`、`add`、`sorted`、`startswith`、`split`、`any`

<details><summary>docstring / 说明原文</summary>

```text
返回所有纳入仓库的文件（含未提交的新文件，排除 wiki 自身与运行目录）。
```
</details>


<a id="fn-1"></a>
### `is_code_file`

- **定义**：`def is_code_file(rel: str) -> bool`
- **定义位置**：`tools/wiki_gen.py:116`（[查看源码](../../../../tools/wiki_gen.py#L116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool | endswith()`
- **作用**：函数 is code file（主要调用 `basename`、`endswith`；返回 bool/endswith()）
- **主要调用**：`basename`、`endswith`


<a id="fn-2"></a>
### `is_python_file`

- **定义**：`def is_python_file(rel: str) -> bool`
- **定义位置**：`tools/wiki_gen.py:123`（[查看源码](../../../../tools/wiki_gen.py#L123)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：函数 is python file（主要调用 `endswith`、`basename`；返回 bool）
- **主要调用**：`endswith`、`basename`


<a id="fn-3"></a>
### `read_text`

- **定义**：`def read_text(rel: str) -> str`
- **定义位置**：`tools/wiki_gen.py:135`（[查看源码](../../../../tools/wiki_gen.py#L135)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式 | str`
- **作用**：读取 text（返回 表达式/str）


<a id="fn-4"></a>
### `md_escape`

- **定义**：`def md_escape(value) -> str`
- **定义位置**：`tools/wiki_gen.py:142`（[查看源码](../../../../tools/wiki_gen.py#L142)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `strip()`
- **作用**：函数 md escape（主要调用 `str`、`replace`、`strip`；返回 strip()）
- **主要调用**：`str`、`replace`、`strip`


<a id="fn-5"></a>
### `td`

- **定义**：`def td(value, limit: int | None = None) -> str`
- **定义位置**：`tools/wiki_gen.py:148`（[查看源码](../../../../tools/wiki_gen.py#L148)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |
  | `limit` | `int \| None` | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `md_escape()`
- **作用**：函数 td（主要调用 `str`、`len`、`rstrip`、`md_escape`；返回 md_escape()）
- **主要调用**：`str`、`len`、`rstrip`、`md_escape`


<a id="fn-6"></a>
### `clean_doc`

- **定义**：`def clean_doc(doc) -> str`
- **定义位置**：`tools/wiki_gen.py:155`（[查看源码](../../../../tools/wiki_gen.py#L155)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | join()`
- **作用**：函数 clean doc（主要调用 `rstrip`、`str`、`strip`、`pop`；返回 str/join()）
- **主要调用**：`rstrip`、`str`、`strip`、`pop`、`join`


<a id="fn-7"></a>
### `first_sentence`

- **定义**：`def first_sentence(doc: str) -> str`
- **定义位置**：`tools/wiki_gen.py:164`（[查看源码](../../../../tools/wiki_gen.py#L164)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `sub() | str`
- **作用**：函数 first sentence（主要调用 `strip`、`sub`；返回 sub()/str）
- **主要调用**：`strip`、`sub`


<a id="fn-8"></a>
### `humanize_identifier`

- **定义**：`def humanize_identifier(name: str) -> str`
- **定义位置**：`tools/wiki_gen.py:172`（[查看源码](../../../../tools/wiki_gen.py#L172)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `变量 text`
- **作用**：函数 humanize identifier（主要调用 `sub`、`str`、`replace`；返回 变量 text）
- **主要调用**：`sub`、`str`、`replace`


<a id="fn-9"></a>
### `code_link_from_page`

- **定义**：`def code_link_from_page(source_rel: str, page_rel: str) -> str`
- **定义位置**：`tools/wiki_gen.py:179`（[查看源码](../../../../tools/wiki_gen.py#L179)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `source_rel` | `str` | — | 位置参数 | 是 | — |
  | `page_rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `relpath()`
- **作用**：从 wiki 页面（相对 docs/wiki）计算到仓库源码的相对链接。
- **主要调用**：`dirname`、`join`、`relpath`

<details><summary>docstring / 说明原文</summary>

```text
从 wiki 页面（相对 docs/wiki）计算到仓库源码的相对链接。
```
</details>


<a id="fn-10"></a>
### `wiki_link_from_page`

- **定义**：`def wiki_link_from_page(target_rel: str, page_rel: str) -> str`
- **定义位置**：`tools/wiki_gen.py:187`（[查看源码](../../../../tools/wiki_gen.py#L187)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `target_rel` | `str` | — | 位置参数 | 是 | — |
  | `page_rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `relpath()`
- **作用**：从 wiki 页面到另一个 wiki 页面（target_rel 相对 docs/wiki）的相对链接。
- **主要调用**：`dirname`、`relpath`

<details><summary>docstring / 说明原文</summary>

```text
从 wiki 页面到另一个 wiki 页面（target_rel 相对 docs/wiki）的相对链接。
```
</details>


<a id="fn-11"></a>
### `anchor_slug`

- **定义**：`def anchor_slug(value: str) -> str`
- **定义位置**：`tools/wiki_gen.py:193`（[查看源码](../../../../tools/wiki_gen.py#L193)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：函数 anchor slug（主要调用 `sha1`、`str`、`sub`；返回 表达式）
- **主要调用**：`sha1`、`str`、`sub`


<a id="fn-12"></a>
### `_unparse`

- **定义**：`def _unparse(node, default = '') -> str`
- **定义位置**：`tools/wiki_gen.py:202`（[查看源码](../../../../tools/wiki_gen.py#L202)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |
  | `default` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `变量 default | unparse()`
- **作用**：内部辅助 unparse（主要调用 `unparse`；返回 变量 default/unparse()）
- **主要调用**：`unparse`


<a id="fn-13"></a>
### `_arg_records`

- **定义**：`def _arg_records(args: ast.arguments) -> list[dict]`
- **定义位置**：`tools/wiki_gen.py:211`（[查看源码](../../../../tools/wiki_gen.py#L211)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | `ast.arguments` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list[dict]`；静态推断 `变量 records`
- **作用**：内部辅助 arg records（主要调用 `list`、`len`、`enumerate`、`append`；返回 变量 records）
- **主要调用**：`list`、`len`、`enumerate`、`append`、`_unparse`、`zip`


<a id="fn-14"></a>
### `_format_signature`

- **定义**：`def _format_signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str`
- **定义位置**：`tools/wiki_gen.py:259`（[查看源码](../../../../tools/wiki_gen.py#L259)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `ast.FunctionDef \| ast.AsyncFunctionDef` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：内部辅助 format signature（主要调用 `list`、`len`、`enumerate`、`append`；返回 表达式）
- **主要调用**：`list`、`len`、`enumerate`、`append`、`one`、`_unparse`、`zip`、`isinstance`、`join`


<a id="fn-15"></a>
### `_format_signature.<locals>.one`

- **定义**：`def one(arg, default)`
- **定义位置**：`tools/wiki_gen.py:265`（[查看源码](../../../../tools/wiki_gen.py#L265)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `arg` | — | — | 位置参数 | 是 | — |
  | `default` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 text`
- **作用**：函数 one（主要调用 `_unparse`；返回 变量 text）
- **主要调用**：`_unparse`


<a id="fn-16"></a>
### `_iter_function_nodes`

- **定义**：`def _iter_function_nodes(node: ast.AST)`
- **定义位置**：`tools/wiki_gen.py:296`（[查看源码](../../../../tools/wiki_gen.py#L296)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `ast.AST` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `生成器`
- **作用**：遍历函数体，但不进入嵌套函数/类/lambda。
- **主要调用**：`iter_child_nodes`、`isinstance`、`_iter_function_nodes`

<details><summary>docstring / 说明原文</summary>

```text
遍历函数体，但不进入嵌套函数/类/lambda。
```
</details>


<a id="fn-17"></a>
### `_callee_name`

- **定义**：`def _callee_name(call: ast.Call) -> str`
- **定义位置**：`tools/wiki_gen.py:305`（[查看源码](../../../../tools/wiki_gen.py#L305)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `call` | `ast.Call` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式|str`
- **作用**：内部辅助 callee name（主要调用 `_unparse`、`split`；返回 表达式|str）
- **主要调用**：`_unparse`、`split`


<a id="fn-18"></a>
### `_infer_expr_type`

- **定义**：`def _infer_expr_type(expr) -> str`
- **定义位置**：`tools/wiki_gen.py:311`（[查看源码](../../../../tools/wiki_gen.py#L311)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `expr` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 属性 type(value).__name__ | 变量 name | 表达式|str | 表达式`
- **作用**：内部辅助 infer expr type（主要调用 `isinstance`、`type`、`_callee_name`、`_unparse`；返回 str/属性 type(value).__name__/变量 name）
- **主要调用**：`isinstance`、`type`、`_callee_name`、`_unparse`、`_infer_expr_type`


<a id="fn-19"></a>
### `_analyze_function_body`

- **定义**：`def _analyze_function_body(node) -> dict`
- **定义位置**：`tools/wiki_gen.py:354`（[查看源码](../../../../tools/wiki_gen.py#L354)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 analyze function body（主要调用 `_iter_function_nodes`、`isinstance`、`_callee_name`、`append`；返回 dict）
- **主要调用**：`_iter_function_nodes`、`isinstance`、`_callee_name`、`append`、`_unparse`、`split`、`_infer_expr_type`


<a id="fn-20"></a>
### `_parse_doc_sections`

- **定义**：`def _parse_doc_sections(doc: str) -> dict`
- **定义位置**：`tools/wiki_gen.py:385`（[查看源码](../../../../tools/wiki_gen.py#L385)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 parse doc sections（主要调用 `strip`、`lower`、`match`、`group`；返回 dict）
- **主要调用**：`strip`、`lower`、`match`、`group`、`isspace`、`append`、`join`


<a id="fn-21"></a>
### `_infer_python_purpose`

- **定义**：`def _infer_python_purpose(node, name: str, doc: str, owner: str | None, body: dict, kind: str) -> str`
- **定义位置**：`tools/wiki_gen.py:424`（[查看源码](../../../../tools/wiki_gen.py#L424)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |
  | `name` | `str` | — | 位置参数 | 是 | — |
  | `doc` | `str` | — | 位置参数 | 是 | — |
  | `owner` | `str \| None` | — | 位置参数 | 是 | — |
  | `body` | `dict` | — | 位置参数 | 是 | — |
  | `kind` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `first_sentence() | 表达式 | 变量 purpose`
- **作用**：内部辅助 infer python purpose（主要调用 `first_sentence`、`startswith`、`humanize_identifier`、`get`；返回 first_sentence()/表达式/变量 purpose）
- **主要调用**：`first_sentence`、`startswith`、`humanize_identifier`、`get`、`join`、`len`、`append`


<a id="fn-22"></a>
### `_collect_imports`

- **定义**：`def _collect_imports(tree: ast.Module) -> list[str]`
- **定义位置**：`tools/wiki_gen.py:458`（[查看源码](../../../../tools/wiki_gen.py#L458)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tree` | `ast.Module` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list[str]`；静态推断 `变量 mods`
- **作用**：内部辅助 collect imports（主要调用 `isinstance`、`append`；返回 变量 mods）
- **主要调用**：`isinstance`、`append`


<a id="fn-23"></a>
### `_collect_constants`

- **定义**：`def _collect_constants(body: list, owner: str | None = None) -> list[dict]`
- **定义位置**：`tools/wiki_gen.py:472`（[查看源码](../../../../tools/wiki_gen.py#L472)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `body` | `list` | — | 位置参数 | 是 | — |
  | `owner` | `str \| None` | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `list[dict]`；静态推断 `变量 out`
- **作用**：内部辅助 collect constants（主要调用 `isinstance`、`_unparse`、`append`、`getattr`；返回 变量 out）
- **主要调用**：`isinstance`、`_unparse`、`append`、`getattr`


<a id="fn-24"></a>
### `analyze_python`

- **定义**：`def analyze_python(rel: str) -> dict`
- **定义位置**：`tools/wiki_gen.py:493`（[查看源码](../../../../tools/wiki_gen.py#L493)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：函数 analyze python（主要调用 `read_text`、`splitlines`、`parse`、`len`；返回 dict）
- **主要调用**：`read_text`、`splitlines`、`parse`、`len`、`str`、`clean_doc`、`get_docstring`、`visit`、`_collect_imports`、`_collect_constants`


<a id="fn-25"></a>
### `analyze_python.<locals>.record_class`

- **定义**：`def record_class(node: ast.ClassDef, qualname: str, parent_class: str | None)`
- **定义位置**：`tools/wiki_gen.py:510`（[查看源码](../../../../tools/wiki_gen.py#L510)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | `ast.ClassDef` | — | 位置参数 | 是 | — |
  | `qualname` | `str` | — | 位置参数 | 是 | — |
  | `parent_class` | `str \| None` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 rec`
- **作用**：记录 class（主要调用 `clean_doc`、`get_docstring`、`_unparse`、`first_sentence`；返回 变量 rec）
- **主要调用**：`clean_doc`、`get_docstring`、`_unparse`、`first_sentence`、`_collect_constants`、`append`


<a id="fn-26"></a>
### `analyze_python.<locals>.record_function`

- **定义**：`def record_function(node, qualname: str, owner: dict | None, in_function: bool)`
- **定义位置**：`tools/wiki_gen.py:532`（[查看源码](../../../../tools/wiki_gen.py#L532)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |
  | `qualname` | `str` | — | 位置参数 | 是 | — |
  | `owner` | `dict \| None` | — | 位置参数 | 是 | — |
  | `in_function` | `bool` | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 rec`
- **作用**：记录 function（主要调用 `clean_doc`、`get_docstring`、`_analyze_function_body`、`_parse_doc_sections`；返回 变量 rec）
- **主要调用**：`clean_doc`、`get_docstring`、`_analyze_function_body`、`_parse_doc_sections`、`_arg_records`、`get`、`lstrip`、`_unparse`、`isinstance`、`_format_signature`、`_infer_python_purpose`、`append`


<a id="fn-27"></a>
### `analyze_python.<locals>.visit`

- **定义**：`def visit(node, prefix: str = '', owner: dict | None = None, in_function: bool = False)`
- **定义位置**：`tools/wiki_gen.py:586`（[查看源码](../../../../tools/wiki_gen.py#L586)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |
  | `prefix` | `str` | `''` | 位置参数 | 否 | — |
  | `owner` | `dict \| None` | `None` | 位置参数 | 否 | — |
  | `in_function` | `bool` | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 visit（主要调用 `isinstance`、`record_class`、`visit`、`record_function`）
- **主要调用**：`isinstance`、`record_class`、`visit`、`record_function`、`iter_child_nodes`


<a id="fn-28"></a>
### `_is_separator_comment`

- **定义**：`def _is_separator_comment(text: str) -> bool`
- **定义位置**：`tools/wiki_gen.py:628`（[查看源码](../../../../tools/wiki_gen.py#L628)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：内部辅助 is separator comment（主要调用 `sub`、`str`、`set`；返回 bool）
- **主要调用**：`sub`、`str`、`set`


<a id="fn-29"></a>
### `_preceding_comment`

- **定义**：`def _preceding_comment(lines: list[str], index: int) -> str`
- **定义位置**：`tools/wiki_gen.py:633`（[查看源码](../../../../tools/wiki_gen.py#L633)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `lines` | `list[str]` | — | 位置参数 | 是 | — |
  | `index` | `int` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：内部辅助 preceding comment（主要调用 `len`、`strip`、`startswith`、`_is_separator_comment`；返回 join()）
- **主要调用**：`len`、`strip`、`startswith`、`_is_separator_comment`、`append`、`endswith`、`join`、`reversed`


<a id="fn-30"></a>
### `_js_module_doc`

- **定义**：`def _js_module_doc(lines: list[str]) -> str`
- **定义位置**：`tools/wiki_gen.py:659`（[查看源码](../../../../tools/wiki_gen.py#L659)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `lines` | `list[str]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：内部辅助 js module doc（主要调用 `strip`、`startswith`、`endswith`、`append`；返回 join()）
- **主要调用**：`strip`、`startswith`、`endswith`、`append`、`join`


<a id="fn-31"></a>
### `_js_purpose`

- **定义**：`def _js_purpose(name: str, comment: str, returns: list[str]) -> str`
- **定义位置**：`tools/wiki_gen.py:697`（[查看源码](../../../../tools/wiki_gen.py#L697)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | `str` | — | 位置参数 | 是 | — |
  | `comment` | `str` | — | 位置参数 | 是 | — |
  | `returns` | `list[str]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式 | splitlines() | 变量 purpose`
- **作用**：内部辅助 js purpose（主要调用 `splitlines`、`findall`、`lower`、`append`；返回 表达式/splitlines()/变量 purpose）
- **主要调用**：`splitlines`、`findall`、`lower`、`append`、`get`、`join`


<a id="fn-32"></a>
### `analyze_js`

- **定义**：`def analyze_js(rel: str) -> dict`
- **定义位置**：`tools/wiki_gen.py:713`（[查看源码](../../../../tools/wiki_gen.py#L713)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：函数 analyze js（主要调用 `read_text`、`splitlines`、`enumerate`、`match`；返回 dict）
- **主要调用**：`read_text`、`splitlines`、`enumerate`、`match`、`append`、`group`、`_preceding_comment`、`len`、`bool`、`range`、`min`、`strip`


<a id="fn-33"></a>
### `analyze_shell`

- **定义**：`def analyze_shell(rel: str) -> dict`
- **定义位置**：`tools/wiki_gen.py:814`（[查看源码](../../../../tools/wiki_gen.py#L814)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：函数 analyze shell（主要调用 `read_text`、`splitlines`、`enumerate`、`match`；返回 dict）
- **主要调用**：`read_text`、`splitlines`、`enumerate`、`match`、`_preceding_comment`、`group`、`append`、`len`


<a id="fn-34"></a>
### `analyze_code_file`

- **定义**：`def analyze_code_file(rel: str) -> dict`
- **定义位置**：`tools/wiki_gen.py:843`（[查看源码](../../../../tools/wiki_gen.py#L843)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `analyze_python() | analyze_js() | analyze_shell() | 变量 info`
- **作用**：函数 analyze code file（主要调用 `is_python_file`、`analyze_python`、`endswith`、`analyze_js`；返回 analyze_python()/analyze_js()/analyze_shell()）
- **主要调用**：`is_python_file`、`analyze_python`、`endswith`、`analyze_js`、`analyze_shell`、`read_text`、`splitlines`、`rsplit`、`len`、`search`、`findall`、`group`


<a id="fn-35"></a>
### `summarize_noncode`

- **定义**：`def summarize_noncode(rel: str) -> tuple[str, str]`
- **定义位置**：`tools/wiki_gen.py:877`（[查看源码](../../../../tools/wiki_gen.py#L877)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple[str, str]`；静态推断 `tuple`
- **作用**：返回 (文件类型, 一句话摘要)。
- **主要调用**：`lower`、`stat`、`lstrip`、`read_text`、`splitlines`、`startswith`、`strip`、`set`、`sub`、`loads`、`isinstance`、`list`

<details><summary>docstring / 说明原文</summary>

```text
返回 (文件类型, 一句话摘要)。
```
</details>


<a id="fn-36"></a>
### `_base_simple_name`

- **定义**：`def _base_simple_name(base: str) -> str`
- **定义位置**：`tools/wiki_gen.py:945`（[查看源码](../../../../tools/wiki_gen.py#L945)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `base` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：内部辅助 base simple name（主要调用 `str`、`split`；返回 表达式）
- **主要调用**：`str`、`split`


<a id="fn-37"></a>
### `build_class_registry`

- **定义**：`def build_class_registry(analyses: dict[str, dict]) -> dict[str, list[dict]]`
- **定义位置**：`tools/wiki_gen.py:950`（[查看源码](../../../../tools/wiki_gen.py#L950)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `analyses` | `dict[str, dict]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict[str, list[dict]]`；静态推断 `变量 registry`
- **作用**：构建 class registry（主要调用 `items`、`get`、`setdefault`；返回 变量 registry）
- **主要调用**：`items`、`get`、`setdefault`


<a id="fn-38"></a>
### `resolve_base`

- **定义**：`def resolve_base(cls: dict, registry: dict[str, list[dict]]) -> dict | None`
- **定义位置**：`tools/wiki_gen.py:959`（[查看源码](../../../../tools/wiki_gen.py#L959)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | `dict` | — | 位置参数 | 是 | — |
  | `registry` | `dict[str, list[dict]]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict | None`；静态推断 `None | 变量 candidate | 表达式|None`
- **作用**：解析 base（主要调用 `get`、`_base_simple_name`、`len`；返回 None/变量 candidate/表达式|None）
- **主要调用**：`get`、`_base_simple_name`、`len`


<a id="fn-39"></a>
### `find_overrides`

- **定义**：`def find_overrides(cls: dict, method_name: str, registry: dict[str, list[dict]]) -> list[dict]`
- **定义位置**：`tools/wiki_gen.py:973`（[查看源码](../../../../tools/wiki_gen.py#L973)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | `dict` | — | 位置参数 | 是 | — |
  | `method_name` | `str` | — | 位置参数 | 是 | — |
  | `registry` | `dict[str, list[dict]]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list[dict]`；静态推断 `变量 found`
- **作用**：查找 overrides（主要调用 `set`、`pop`、`get`、`_base_simple_name`；返回 变量 found）
- **主要调用**：`set`、`pop`、`get`、`_base_simple_name`、`add`、`split`、`append`


<a id="fn-40"></a>
### `render_doc_block`

- **定义**：`def render_doc_block(doc: str) -> str`
- **定义位置**：`tools/wiki_gen.py:996`（[查看源码](../../../../tools/wiki_gen.py#L996)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `doc` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 表达式`
- **作用**：渲染 doc block（主要调用 `replace`；返回 str/表达式）
- **主要调用**：`replace`


<a id="fn-41"></a>
### `render_class_section`

- **定义**：`def render_class_section(cls: dict, rel: str, page_rel: str, registry, analyses) -> str`
- **定义位置**：`tools/wiki_gen.py:1003`（[查看源码](../../../../tools/wiki_gen.py#L1003)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | `dict` | — | 位置参数 | 是 | — |
  | `rel` | `str` | — | 位置参数 | 是 | — |
  | `page_rel` | `str` | — | 位置参数 | 是 | — |
  | `registry` | — | — | 位置参数 | 是 | — |
  | `analyses` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：渲染 class section（主要调用 `code_link_from_page`、`append`、`get`、`_base_simple_name`；返回 join()）
- **主要调用**：`code_link_from_page`、`append`、`get`、`_base_simple_name`、`wiki_link_from_page`、`join`、`len`、`split`、`render_doc_block`


<a id="fn-42"></a>
### `render_function_section`

- **定义**：`def render_function_section(fn: dict, rel: str, page_rel: str, registry, analyses) -> str`
- **定义位置**：`tools/wiki_gen.py:1045`（[查看源码](../../../../tools/wiki_gen.py#L1045)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fn` | `dict` | — | 位置参数 | 是 | — |
  | `rel` | `str` | — | 位置参数 | 是 | — |
  | `page_rel` | `str` | — | 位置参数 | 是 | — |
  | `registry` | — | — | 位置参数 | 是 | — |
  | `analyses` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：渲染 function section（主要调用 `code_link_from_page`、`append`、`replace`、`get`；返回 join()）
- **主要调用**：`code_link_from_page`、`append`、`replace`、`get`、`wiki_link_from_page`、`join`、`find_overrides`、`md_escape`、`td`、`render_doc_block`


<a id="fn-43"></a>
### `render_code_file_page`

- **定义**：`def render_code_file_page(rel: str, analysis: dict, page_rel: str, registry, analyses) -> str`
- **定义位置**：`tools/wiki_gen.py:1127`（[查看源码](../../../../tools/wiki_gen.py#L1127)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |
  | `analysis` | `dict` | — | 位置参数 | 是 | — |
  | `page_rel` | `str` | — | 位置参数 | 是 | — |
  | `registry` | — | — | 位置参数 | 是 | — |
  | `analyses` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：渲染 code file page（主要调用 `code_link_from_page`、`wiki_link_from_page`、`get`、`append`；返回 表达式）
- **主要调用**：`code_link_from_page`、`wiki_link_from_page`、`get`、`append`、`len`、`first_sentence`、`render_doc_block`、`join`、`md_escape`、`td`、`render_class_section`、`render_function_section`


<a id="fn-44"></a>
### `render_noncode_page`

- **定义**：`def render_noncode_page(items: list[tuple[str, str, str, int]]) -> str`
- **定义位置**：`tools/wiki_gen.py:1199`（[查看源码](../../../../tools/wiki_gen.py#L1199)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `items` | `list[tuple[str, str, str, int]]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：items: (rel, kind, summary, size).
- **主要调用**：`OrderedDict`、`split`、`startswith`、`setdefault`、`append`、`anchor_slug`、`items`、`md_escape`、`td`、`join`

<details><summary>docstring / 说明原文</summary>

```text
items: (rel, kind, summary, size).
```
</details>


<a id="fn-45"></a>
### `render_files_index`

- **定义**：`def render_files_index(all_files: list[str], analyses: dict[str, dict], noncode_items: list[tuple[str, str, str, int]]) -> str`
- **定义位置**：`tools/wiki_gen.py:1238`（[查看源码](../../../../tools/wiki_gen.py#L1238)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `all_files` | `list[str]` | — | 位置参数 | 是 | — |
  | `analyses` | `dict[str, dict]` | — | 位置参数 | 是 | — |
  | `noncode_items` | `list[tuple[str, str, str, int]]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：渲染 files index（主要调用 `OrderedDict`、`startswith`、`split`、`len`；返回 表达式）
- **主要调用**：`OrderedDict`、`startswith`、`split`、`len`、`join`、`setdefault`、`append`、`anchor_slug`、`items`、`first_sentence`、`get`、`md_escape`


<a id="fn-46"></a>
### `render_classes_page`

- **定义**：`def render_classes_page(analyses: dict[str, dict], registry: dict[str, list[dict]]) -> str`
- **定义位置**：`tools/wiki_gen.py:1302`（[查看源码](../../../../tools/wiki_gen.py#L1302)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `analyses` | `dict[str, dict]` | — | 位置参数 | 是 | — |
  | `registry` | `dict[str, list[dict]]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：渲染 classes page（主要调用 `items`、`get`、`_base_simple_name`、`setdefault`；返回 表达式）
- **主要调用**：`items`、`get`、`_base_simple_name`、`setdefault`、`append`、`sorted`、`join`、`set`、`OrderedDict`、`split`、`startswith`、`md_escape`


<a id="fn-47"></a>
### `function_index_group`

- **定义**：`def function_index_group(rel: str) -> str`
- **定义位置**：`tools/wiki_gen.py:1358`（[查看源码](../../../../tools/wiki_gen.py#L1358)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式 | str`
- **作用**：把函数索引按包/测试阶段拆成适中大小的页面。
- **主要调用**：`startswith`、`split`、`len`、`basename`

<details><summary>docstring / 说明原文</summary>

```text
把函数索引按包/测试阶段拆成适中大小的页面。
```
</details>


<a id="fn-48"></a>
### `render_function_index`

- **定义**：`def render_function_index(group: str, pairs: list[tuple[str, list[dict]]]) -> str`
- **定义位置**：`tools/wiki_gen.py:1405`（[查看源码](../../../../tools/wiki_gen.py#L1405)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `group` | `str` | — | 位置参数 | 是 | — |
  | `pairs` | `list[tuple[str, list[dict]]]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：渲染 function index（主要调用 `get`、`join`、`append`、`td`；返回 表达式）
- **主要调用**：`get`、`join`、`append`、`td`、`md_escape`


<a id="fn-49"></a>
### `render_function_index_home`

- **定义**：`def render_function_index_home(analyses: dict[str, dict], groups: dict[str, int]) -> str`
- **定义位置**：`tools/wiki_gen.py:1425`（[查看源码](../../../../tools/wiki_gen.py#L1425)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `analyses` | `dict[str, dict]` | — | 位置参数 | 是 | — |
  | `groups` | `dict[str, int]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：渲染 function index home（主要调用 `sorted`、`get`、`append`、`join`；返回 join()）
- **主要调用**：`sorted`、`get`、`append`、`join`


<a id="fn-50"></a>
### `render_wiki_home`

- **定义**：`def render_wiki_home(all_files: list[str], analyses: dict[str, dict], noncode_count: int, class_count: int, function_count: int, documented: int) -> str`
- **定义位置**：`tools/wiki_gen.py:1437`（[查看源码](../../../../tools/wiki_gen.py#L1437)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `all_files` | `list[str]` | — | 位置参数 | 是 | — |
  | `analyses` | `dict[str, dict]` | — | 位置参数 | 是 | — |
  | `noncode_count` | `int` | — | 位置参数 | 是 | — |
  | `class_count` | `int` | — | 位置参数 | 是 | — |
  | `function_count` | `int` | — | 位置参数 | 是 | — |
  | `documented` | `int` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：渲染 wiki home（主要调用 `get`、`now`、`len`、`OrderedDict`；返回 表达式）
- **主要调用**：`get`、`now`、`len`、`OrderedDict`、`startswith`、`split`、`join`、`setdefault`、`items`、`append`、`first_sentence`


<a id="fn-51"></a>
### `render_architecture`

- **定义**：`def render_architecture(analyses: dict[str, dict]) -> str`
- **定义位置**：`tools/wiki_gen.py:1513`（[查看源码](../../../../tools/wiki_gen.py#L1513)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `analyses` | `dict[str, dict]` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：渲染 architecture（主要调用 `link`；返回 表达式）
- **主要调用**：`link`


<a id="fn-52"></a>
### `render_architecture.<locals>.link`

- **定义**：`def link(rel: str, label: str | None = None) -> str`
- **定义位置**：`tools/wiki_gen.py:1514`（[查看源码](../../../../tools/wiki_gen.py#L1514)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |
  | `label` | `str \| None` | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：函数 link（返回 表达式）


<a id="fn-53"></a>
### `main`

- **定义**：`def main() -> int`
- **定义位置**：`tools/wiki_gen.py:1675`（[查看源码](../../../../tools/wiki_gen.py#L1675)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：函数 main（主要调用 `tracked_files`、`is_code_file`、`analyze_code_file`、`build_class_registry`；返回 int）
- **主要调用**：`tracked_files`、`is_code_file`、`analyze_code_file`、`build_class_registry`、`exists`、`sorted`、`rglob`、`is_file`、`unlink`、`is_dir`、`rmdir`、`mkdir`
