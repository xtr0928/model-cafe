# `tests/test_m3_flow.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m3_flow.py) · 行数 168 · 类 2 · 函数/方法 12

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m3_flow.py`
- **语言/类型**：python
- **行数**：168
- **模块用途**：工作流解析验收测试（M3 契约第 4 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
工作流解析验收测试（M3 契约第 4 节）。

运行：python3 tests/test_m3_flow.py

只读示例包，不往工作区里写东西。
```
</details>

## 依赖导入

`os`、`sys`、`unittest`、`flowpkg`、`core.errors`、`runner.flow`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 14 |
| `GOOD` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'review-then-fix')` | 27 |
| `BAD` | — | `os.path.join(ROOT, 'examples', 'flow-packages', 'broken-sample')` | 28 |

## 类与继承

<a id="cls-0"></a>
### `GoodPackageCase`

- **定义位置**：`tests/test_m3_flow.py:31`（[查看源码](../../../../tests/test_m3_flow.py#L31)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m3_flow.py`](test_m3_flow.py.md)
- **作用**：review-then-fix 包必须能解析出来。
- **方法**（9）：`setUpClass`、`test_flow_identity`、`test_six_nodes_parsed`、`test_topological_order`、`test_workflow_hash_matches_flowpkg`、`test_roles_complete`、`test_node_fields`、`test_runtime_and_globals`、`test_unsupported_nodes`

<details><summary>docstring / 说明原文</summary>

```text
review-then-fix 包必须能解析出来。
```
</details>


<a id="cls-1"></a>
### `BadPackageCase`

- **定义位置**：`tests/test_m3_flow.py:138`（[查看源码](../../../../tests/test_m3_flow.py#L138)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m3_flow.py`](test_m3_flow.py.md)
- **作用**：broken-sample 包必须被拦住。
- **方法**（3）：`test_load_flow_raises_precondition_failed`、`test_details_carry_validation_findings`、`test_missing_package_is_rejected`

<details><summary>docstring / 说明原文</summary>

```text
broken-sample 包必须被拦住。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `GoodPackageCase.setUpClass`

- **定义**：`def setUpClass(cls)`
- **定义位置**：`tests/test_m3_flow.py:35`（[查看源码](../../../../tests/test_m3_flow.py#L35)）
- **种类与所属**：类方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_m3_flow.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up Class（主要调用 `load_flow`）
- **主要调用**：`load_flow`


<a id="fn-1"></a>
### `GoodPackageCase.test_flow_identity`

- **定义**：`def test_flow_identity(self)`
- **定义位置**：`tests/test_m3_flow.py:38`（[查看源码](../../../../tests/test_m3_flow.py#L38)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_m3_flow.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：flow identity；调用 assertIsInstance、assertEqual、assertTrue
- **主要调用**：`assertIsInstance`、`assertEqual`、`assertTrue`


<a id="fn-2"></a>
### `GoodPackageCase.test_six_nodes_parsed`

- **定义**：`def test_six_nodes_parsed(self)`
- **定义位置**：`tests/test_m3_flow.py:45`（[查看源码](../../../../tests/test_m3_flow.py#L45)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_m3_flow.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：six nodes parsed；调用 assertEqual、len、assertIsInstance
- **主要调用**：`assertEqual`、`len`、`assertIsInstance`、`assertTrue`


<a id="fn-3"></a>
### `GoodPackageCase.test_topological_order`

- **定义**：`def test_topological_order(self)`
- **定义位置**：`tests/test_m3_flow.py:51`（[查看源码](../../../../tests/test_m3_flow.py#L51)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_m3_flow.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：topological order；调用 assertEqual、assertLess、index
- **主要调用**：`assertEqual`、`assertLess`、`index`


<a id="fn-4"></a>
### `GoodPackageCase.test_workflow_hash_matches_flowpkg`

- **定义**：`def test_workflow_hash_matches_flowpkg(self)`
- **定义位置**：`tests/test_m3_flow.py:61`（[查看源码](../../../../tests/test_m3_flow.py#L61)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_m3_flow.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：workflow hash matches flowpkg；调用 assertEqual、workflow_hash、assertTrue
- **主要调用**：`assertEqual`、`workflow_hash`、`assertTrue`、`startswith`


<a id="fn-5"></a>
### `GoodPackageCase.test_roles_complete`

- **定义**：`def test_roles_complete(self)`
- **定义位置**：`tests/test_m3_flow.py:65`（[查看源码](../../../../tests/test_m3_flow.py#L65)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_m3_flow.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：roles complete；调用 assertEqual、set
- **主要调用**：`assertEqual`、`set`


<a id="fn-6"></a>
### `GoodPackageCase.test_node_fields`

- **定义**：`def test_node_fields(self)`
- **定义位置**：`tests/test_m3_flow.py:77`（[查看源码](../../../../tests/test_m3_flow.py#L77)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_m3_flow.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：node fields；调用 assertEqual、assertFalse、assertIn
- **主要调用**：`assertEqual`、`assertFalse`、`assertIn`、`assertIsInstance`、`assertIsNone`、`assertTrue`、`assertIsNotNone`


<a id="fn-7"></a>
### `GoodPackageCase.test_runtime_and_globals`

- **定义**：`def test_runtime_and_globals(self)`
- **定义位置**：`tests/test_m3_flow.py:118`（[查看源码](../../../../tests/test_m3_flow.py#L118)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_m3_flow.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：runtime and globals；调用 assertEqual、get、assertTrue
- **主要调用**：`assertEqual`、`get`、`assertTrue`


<a id="fn-8"></a>
### `GoodPackageCase.test_unsupported_nodes`

- **定义**：`def test_unsupported_nodes(self)`
- **定义位置**：`tests/test_m3_flow.py:126`（[查看源码](../../../../tests/test_m3_flow.py#L126)）
- **种类与所属**：方法，属于类 `GoodPackageCase`（[GoodPackageCase](test_m3_flow.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unsupported nodes；调用 unsupported_nodes、sorted、assertIn
- **主要调用**：`unsupported_nodes`、`sorted`、`assertIn`、`assertEqual`、`assertNotEqual`


<a id="fn-9"></a>
### `BadPackageCase.test_load_flow_raises_precondition_failed`

- **定义**：`def test_load_flow_raises_precondition_failed(self)`
- **定义位置**：`tests/test_m3_flow.py:141`（[查看源码](../../../../tests/test_m3_flow.py#L141)）
- **种类与所属**：方法，属于类 `BadPackageCase`（[BadPackageCase](test_m3_flow.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：load flow raises precondition failed；调用 assertRaises、load_flow、assertEqual
- **主要调用**：`assertRaises`、`load_flow`、`assertEqual`


<a id="fn-10"></a>
### `BadPackageCase.test_details_carry_validation_findings`

- **定义**：`def test_details_carry_validation_findings(self)`
- **定义位置**：`tests/test_m3_flow.py:148`（[查看源码](../../../../tests/test_m3_flow.py#L148)）
- **种类与所属**：方法，属于类 `BadPackageCase`（[BadPackageCase](test_m3_flow.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：details carry validation findings；调用 assertRaises、load_flow、assertIn
- **主要调用**：`assertRaises`、`load_flow`、`assertIn`、`assertTrue`、`set`、`join`


<a id="fn-11"></a>
### `BadPackageCase.test_missing_package_is_rejected`

- **定义**：`def test_missing_package_is_rejected(self)`
- **定义位置**：`tests/test_m3_flow.py:161`（[查看源码](../../../../tests/test_m3_flow.py#L161)）
- **种类与所属**：方法，属于类 `BadPackageCase`（[BadPackageCase](test_m3_flow.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing package is rejected；调用 assertRaises、load_flow、join
- **主要调用**：`assertRaises`、`load_flow`、`join`、`assertEqual`
