# `platform/flowpkg.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../platform/flowpkg.py) · 行数 840 · 类 1 · 函数/方法 24

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/flowpkg.py`
- **语言/类型**：python
- **行数**：840
- **模块用途**：flowpkg —— 工作流导出包：格式、sha256 清单与十项校验器（只用标准库，零依赖）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
flowpkg —— 工作流导出包：格式、sha256 清单与十项校验器（只用标准库，零依赖）。

用法：
    python3 platform/flowpkg.py manifest <包目录>   # 生成或更新 MANIFEST.sha256.json
    python3 platform/flowpkg.py validate <包目录>   # 十项校验；退出码 0 通过 / 1 有错
    python3 platform/flowpkg.py hash <包目录>       # 打印 workflow_hash

退出码：0 通过；1 校验不通过；2 用法或读写错误。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`re`、`sys`、`datetime`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `TOOL_VERSION` | — | `'flowpkg/1.0.0'` | 20 |
| `MANIFEST_NAME` | — | `'MANIFEST.sha256.json'` | 21 |
| `FLOW_NAME` | — | `'flow.json'` | 22 |
| `META_NAME` | — | `'meta.json'` | 23 |
| `VAR_RE` | — | `re.compile('\\\\{\\\\{\\\\s*([A-Za-z0-9_.\\\\-]+)\\\\s*\\\\}\\\\}')` | 24 |
| `SKIP_DIRS` | — | `{'.git'}` | 25 |

## 类与继承

<a id="cls-0"></a>
### `Finding`

- **定义位置**：`platform/flowpkg.py:28`（[查看源码](../../../../platform/flowpkg.py#L28)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/flowpkg.py`](flowpkg.py.md)
- **作用**：一条校验结论。code 是十项编号（01 到 10）或 S（结构）。
- **类属性/常量**：`__slots__` = `('code', 'level', 'message')`
- **方法**（2）：`__init__`、`__str__`

<details><summary>docstring / 说明原文</summary>

```text
一条校验结论。code 是十项编号（01 到 10）或 S（结构）。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `Finding.__init__`

- **定义**：`def __init__(self, code, level, message)`
- **定义位置**：`platform/flowpkg.py:33`（[查看源码](../../../../platform/flowpkg.py#L33)）
- **种类与所属**：方法，属于类 `Finding`（[Finding](flowpkg.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `code` | — | — | 位置参数 | 是 | — |
  | `level` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `Finding` 实例


<a id="fn-1"></a>
### `Finding.__str__`

- **定义**：`def __str__(self)`
- **定义位置**：`platform/flowpkg.py:38`（[查看源码](../../../../platform/flowpkg.py#L38)）
- **种类与所属**：方法，属于类 `Finding`（[Finding](flowpkg.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：内部辅助 str（返回 表达式）


<a id="fn-2"></a>
### `load_json`

- **定义**：`def load_json(path)`
- **定义位置**：`platform/flowpkg.py:42`（[查看源码](../../../../platform/flowpkg.py#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `loads()`
- **作用**：加载 json（主要调用 `open`、`loads`、`read`；返回 loads()）
- **主要调用**：`open`、`loads`、`read`


<a id="fn-3"></a>
### `canonical_bytes`

- **定义**：`def canonical_bytes(obj)`
- **定义位置**：`platform/flowpkg.py:47`（[查看源码](../../../../platform/flowpkg.py#L47)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `obj` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dumps()`
- **作用**：规范化：键排序、紧凑分隔、不转义中文。同一份内容永远得到同一串字节。
- **主要调用**：`dumps`

<details><summary>docstring / 说明原文</summary>

```text
规范化：键排序、紧凑分隔、不转义中文。同一份内容永远得到同一串字节。
```
</details>


<a id="fn-4"></a>
### `sha256_bytes`

- **定义**：`def sha256_bytes(data)`
- **定义位置**：`platform/flowpkg.py:53`（[查看源码](../../../../platform/flowpkg.py#L53)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sha256()`
- **作用**：函数 sha256 bytes（主要调用 `sha256`；返回 sha256()）
- **主要调用**：`sha256`


<a id="fn-5"></a>
### `sha256_file`

- **定义**：`def sha256_file(path)`
- **定义位置**：`platform/flowpkg.py:57`（[查看源码](../../../../platform/flowpkg.py#L57)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `hexdigest()`
- **作用**：函数 sha256 file（主要调用 `sha256`、`open`、`iter`、`update`；返回 hexdigest()）
- **主要调用**：`sha256`、`open`、`iter`、`update`、`hexdigest`


<a id="fn-6"></a>
### `_iter_tree`

- **定义**：`def _iter_tree(pkg)`
- **定义位置**：`platform/flowpkg.py:65`（[查看源码](../../../../platform/flowpkg.py#L65)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：遍历包内普通文件与符号链接（不跟随符号链接）。
- **主要调用**：`walk`、`sorted`、`join`、`relpath`、`islink`、`append`

<details><summary>docstring / 说明原文</summary>

```text
遍历包内普通文件与符号链接（不跟随符号链接）。
```
</details>


<a id="fn-7"></a>
### `_safe_rel_path`

- **定义**：`def _safe_rel_path(rel)`
- **定义位置**：`platform/flowpkg.py:93`（[查看源码](../../../../platform/flowpkg.py#L93)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | 表达式`
- **作用**：包内相对路径：非空、非绝对、非 ~、不含 . / .. / 空段或盘符。
- **主要调用**：`isinstance`、`strip`、`replace`、`startswith`、`isabs`、`match`、`any`、`split`

<details><summary>docstring / 说明原文</summary>

```text
包内相对路径：非空、非绝对、非 ~、不含 . / .. / 空段或盘符。
```
</details>


<a id="fn-8"></a>
### `_safe_pkg_file`

- **定义**：`def _safe_pkg_file(pkg, rel)`
- **定义位置**：`platform/flowpkg.py:105`（[查看源码](../../../../platform/flowpkg.py#L105)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |
  | `rel` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 变量 candidate`
- **作用**：把包内相对路径解析成安全绝对路径；越界或符号链接返回 None。
- **主要调用**：`_safe_rel_path`、`realpath`、`join`、`replace`、`islink`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
把包内相对路径解析成安全绝对路径；越界或符号链接返回 None。
```
</details>


<a id="fn-9"></a>
### `iter_files`

- **定义**：`def iter_files(pkg)`
- **定义位置**：`platform/flowpkg.py:123`（[查看源码](../../../../platform/flowpkg.py#L123)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 files_out`
- **作用**：包内所有应登记的文件（相对路径，POSIX 分隔），跳过 .git、清单与符号链接。
- **主要调用**：`_iter_tree`

<details><summary>docstring / 说明原文</summary>

```text
包内所有应登记的文件（相对路径，POSIX 分隔），跳过 .git、清单与符号链接。
```
</details>


<a id="fn-10"></a>
### `workflow_hash`

- **定义**：`def workflow_hash(pkg)`
- **定义位置**：`platform/flowpkg.py:129`（[查看源码](../../../../platform/flowpkg.py#L129)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：函数 workflow hash（主要调用 `sha256_bytes`、`canonical_bytes`、`load_json`、`join`；返回 表达式）
- **主要调用**：`sha256_bytes`、`canonical_bytes`、`load_json`、`join`


<a id="fn-11"></a>
### `build_manifest`

- **定义**：`def build_manifest(pkg)`
- **定义位置**：`platform/flowpkg.py:133`（[查看源码](../../../../platform/flowpkg.py#L133)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：构建 manifest（主要调用 `iter_files`、`join`、`append`、`getsize`；返回 dict）
- **主要调用**：`iter_files`、`join`、`append`、`getsize`、`sha256_file`、`now`、`workflow_hash`


<a id="fn-12"></a>
### `write_manifest`

- **定义**：`def write_manifest(pkg)`
- **定义位置**：`platform/flowpkg.py:152`（[查看源码](../../../../platform/flowpkg.py#L152)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 data`
- **作用**：写入 manifest（主要调用 `build_manifest`、`join`、`open`、`dump`；返回 变量 data）
- **主要调用**：`build_manifest`、`join`、`open`、`dump`、`write`


<a id="fn-13"></a>
### `_ports`

- **定义**：`def _ports(node, key)`
- **定义位置**：`platform/flowpkg.py:160`（[查看源码](../../../../platform/flowpkg.py#L160)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 value|list`
- **作用**：内部辅助 ports（主要调用 `get`、`isinstance`；返回 变量 value|list）
- **主要调用**：`get`、`isinstance`


<a id="fn-14"></a>
### `_ref`

- **定义**：`def _ref(text)`
- **定义位置**：`platform/flowpkg.py:165`（[查看源码](../../../../platform/flowpkg.py#L165)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：把 "节点.端口" 拆开；不是这个形状就返回 (None, None)。
- **主要调用**：`isinstance`、`split`

<details><summary>docstring / 说明原文</summary>

```text
把 "节点.端口" 拆开；不是这个形状就返回 (None, None)。
```
</details>


<a id="fn-15"></a>
### `validate`

- **定义**：`def validate(pkg)`
- **定义位置**：`platform/flowpkg.py:175`（[查看源码](../../../../platform/flowpkg.py#L175)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pkg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 findings`
- **作用**：函数 validate（主要调用 `load_json`、`join`、`add`、`isinstance`；返回 变量 findings）
- **主要调用**：`load_json`、`join`、`add`、`isinstance`、`get`、`exists`、`_iter_tree`、`enumerate`、`setdefault`、`set`、`_ports`、`basename`


<a id="fn-16"></a>
### `validate.<locals>.add`

- **定义**：`def add(code, message, level = 'ERROR')`
- **定义位置**：`platform/flowpkg.py:178`（[查看源码](../../../../platform/flowpkg.py#L178)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `code` | — | — | 位置参数 | 是 | — |
  | `message` | — | — | 位置参数 | 是 | — |
  | `level` | — | `'ERROR'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 add（主要调用 `append`、`Finding`）
- **主要调用**：`append`、`Finding`


<a id="fn-17"></a>
### `validate.<locals>.output_ids`

- **定义**：`def output_ids(node_id)`
- **定义位置**：`platform/flowpkg.py:269`（[查看源码](../../../../platform/flowpkg.py#L269)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | list/生成器`
- **作用**：函数 output ids（主要调用 `get`、`_ports`、`isinstance`；返回 list/list/生成器）
- **主要调用**：`get`、`_ports`、`isinstance`


<a id="fn-18"></a>
### `validate.<locals>.dfs`

- **定义**：`def dfs(node_id)`
- **定义位置**：`platform/flowpkg.py:326`（[查看源码](../../../../platform/flowpkg.py#L326)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：函数 dfs（主要调用 `append`、`get`、`dfs`、`index`；返回 bool）
- **主要调用**：`append`、`get`、`dfs`、`index`、`add`、`join`、`pop`


<a id="fn-19"></a>
### `validate.<locals>.validate_note_condition`

- **定义**：`def validate_note_condition(cond, note_id, target)`
- **定义位置**：`platform/flowpkg.py:354`（[查看源码](../../../../platform/flowpkg.py#L354)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cond` | — | — | 位置参数 | 是 | — |
  | `note_id` | — | — | 位置参数 | 是 | — |
  | `target` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：校验 note condition（主要调用 `isinstance`、`add`、`get`、`_ref`）
- **主要调用**：`isinstance`、`add`、`get`、`_ref`、`output_ids`、`_ports`


<a id="fn-20"></a>
### `validate.<locals>.note_mode_of`

- **定义**：`def note_mode_of(node)`
- **定义位置**：`platform/flowpkg.py:382`（[查看源码](../../../../platform/flowpkg.py#L382)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `strip() | str`
- **作用**：函数 note mode of（主要调用 `get`、`isinstance`、`strip`；返回 strip()/str）
- **主要调用**：`get`、`isinstance`、`strip`


<a id="fn-21"></a>
### `validate.<locals>.reachable`

- **定义**：`def reachable(start)`
- **定义位置**：`platform/flowpkg.py:709`（[查看源码](../../../../platform/flowpkg.py#L709)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `start` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `set | 变量 found`
- **作用**：函数 reachable（主要调用 `isinstance`、`set`、`pop`、`get`；返回 set/变量 found）
- **主要调用**：`isinstance`、`set`、`pop`、`get`、`add`、`append`


<a id="fn-22"></a>
### `validate.<locals>.refs_of`

- **定义**：`def refs_of(node, key)`
- **定义位置**：`platform/flowpkg.py:722`（[查看源码](../../../../platform/flowpkg.py#L722)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `node` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器|list`
- **作用**：函数 refs of（主要调用 `get`、`isinstance`；返回 list/生成器|list）
- **主要调用**：`get`、`isinstance`


<a id="fn-23"></a>
### `main`

- **定义**：`def main(argv)`
- **定义位置**：`platform/flowpkg.py:808`（[查看源码](../../../../platform/flowpkg.py#L808)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `len`、`write`、`isdir`、`write_manifest`；返回 int）
- **主要调用**：`len`、`write`、`isdir`、`write_manifest`、`print`、`workflow_hash`、`validate`
