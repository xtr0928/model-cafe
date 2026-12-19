# `tests/test_m3_artifacts.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_m3_artifacts.py) · 行数 412 · 类 2 · 函数/方法 40

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_m3_artifacts.py`
- **语言/类型**：python
- **行数**：412
- **模块用途**：产物提交与最小 JSON Schema 校验器的验收测试（契约第 8.2、8.3 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
产物提交与最小 JSON Schema 校验器的验收测试（契约第 8.2、8.3 节）。

运行：python3 tests/test_m3_artifacts.py

覆盖：
- core.jsonschema.validate：契约列出的每个关键字各测一例，未知关键字忽略不报错，
  错误信息带字段路径；
- ArtifactStore.collect：缺文件整体失败、绝对路径与含 ".." 的路径拒绝、
  符号链接与硬链接拒绝、超过 max_bytes 拒绝、json 不合 schema 拒绝；
- 成功时写不可变存储与 artifact.json，sha256 与字节数可复算；
- 重复 collect 同一个 artifact_id 不得覆盖，抛 PlatformError（INTERNAL）。

所有落盘都在临时目录里，不往工作区里写运行产物。
```
</details>

## 依赖导入

`hashlib`、`importlib.util`、`json`、`os`、`shutil`、`sys`、`tempfile`、`types`、`unittest`、`core.errors`、`core.ids`、`core.jsonschema`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 28 |
| `artifacts` | — | `_load_module('m3_artifacts', os.path.join(ROOT, 'platform', 'runner', 'artifacts.py'))` | 44 |

## 类与继承

<a id="cls-0"></a>
### `JsonSchemaCase`

- **定义位置**：`tests/test_m3_artifacts.py:47`（[查看源码](../../../../tests/test_m3_artifacts.py#L47)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m3_artifacts.py`](test_m3_artifacts.py.md)
- **作用**：契约第 8.3 节：最小校验器。
- **方法**（15）：`test_supported_keywords_list`、`test_type_keyword`、`test_required_keyword`、`test_properties_keyword`、`test_items_keyword`、`test_enum_keyword`、`test_additional_properties_keyword`、`test_minimum_keyword`、`test_maximum_keyword`、`test_min_length_keyword`、`test_max_length_keyword`、`test_pattern_keyword`、`test_unknown_keywords_are_ignored`、`test_error_lists_are_independent`、`test_m1_review_schema_still_validates`

<details><summary>docstring / 说明原文</summary>

```text
契约第 8.3 节：最小校验器。
```
</details>


<a id="cls-1"></a>
### `ArtifactStoreCase`

- **定义位置**：`tests/test_m3_artifacts.py:162`（[查看源码](../../../../tests/test_m3_artifacts.py#L162)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_m3_artifacts.py`](test_m3_artifacts.py.md)
- **作用**：契约第 8.2 节：产物存储。
- **方法**（24）：`setUp`、`tearDown`、`write_stage_file`、`write_schema`、`declare`、`collect`、`artifacts_dir`、`assert_nothing_committed`、`test_missing_file_fails_whole_collect`、`test_absolute_path_is_rejected`、`test_parent_dir_path_is_rejected`、`test_symlink_is_rejected`、`test_hardlink_is_rejected`、`test_too_large_is_rejected`、`test_json_not_parseable_is_rejected`、`test_json_not_matching_schema_is_rejected`、`test_json_schema_error_carries_field_path`、`test_json_with_unknown_schema_keywords_passes`、`test_success_writes_immutable_store`、`test_collect_accepts_port_like_objects`、`test_collect_accepts_mapping_of_port_like_objects`、`test_upstream_is_recorded`、`test_duplicate_artifact_id_is_not_overwritten`、`test_missing_artifact_raises`

<details><summary>docstring / 说明原文</summary>

```text
契约第 8.2 节：产物存储。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_load_module`

- **定义**：`def _load_module(name, path)`
- **定义位置**：`tests/test_m3_artifacts.py:36`（[查看源码](../../../../tests/test_m3_artifacts.py#L36)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 module`
- **作用**：内部辅助 load module（主要调用 `spec_from_file_location`、`module_from_spec`、`exec_module`；返回 变量 module）
- **主要调用**：`spec_from_file_location`、`module_from_spec`、`exec_module`


<a id="fn-1"></a>
### `JsonSchemaCase.test_supported_keywords_list`

- **定义**：`def test_supported_keywords_list(self)`
- **定义位置**：`tests/test_m3_artifacts.py:50`（[查看源码](../../../../tests/test_m3_artifacts.py#L50)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：supported keywords list；调用 assertEqual
- **主要调用**：`assertEqual`


<a id="fn-2"></a>
### `JsonSchemaCase.test_type_keyword`

- **定义**：`def test_type_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:57`（[查看源码](../../../../tests/test_m3_artifacts.py#L57)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：type keyword；调用 assertEqual、validate、len
- **主要调用**：`assertEqual`、`validate`、`len`、`assertIn`


<a id="fn-3"></a>
### `JsonSchemaCase.test_required_keyword`

- **定义**：`def test_required_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:64`（[查看源码](../../../../tests/test_m3_artifacts.py#L64)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：required keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`、`assertIn`


<a id="fn-4"></a>
### `JsonSchemaCase.test_properties_keyword`

- **定义**：`def test_properties_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:70`（[查看源码](../../../../tests/test_m3_artifacts.py#L70)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：properties keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`、`assertIn`


<a id="fn-5"></a>
### `JsonSchemaCase.test_items_keyword`

- **定义**：`def test_items_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:78`（[查看源码](../../../../tests/test_m3_artifacts.py#L78)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：items keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`、`assertIn`


<a id="fn-6"></a>
### `JsonSchemaCase.test_enum_keyword`

- **定义**：`def test_enum_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:86`（[查看源码](../../../../tests/test_m3_artifacts.py#L86)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：enum keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`、`assertIn`


<a id="fn-7"></a>
### `JsonSchemaCase.test_additional_properties_keyword`

- **定义**：`def test_additional_properties_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:92`（[查看源码](../../../../tests/test_m3_artifacts.py#L92)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：additional properties keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`、`assertIn`


<a id="fn-8"></a>
### `JsonSchemaCase.test_minimum_keyword`

- **定义**：`def test_minimum_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:99`（[查看源码](../../../../tests/test_m3_artifacts.py#L99)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：minimum keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`、`assertIn`


<a id="fn-9"></a>
### `JsonSchemaCase.test_maximum_keyword`

- **定义**：`def test_maximum_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:105`（[查看源码](../../../../tests/test_m3_artifacts.py#L105)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：maximum keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`


<a id="fn-10"></a>
### `JsonSchemaCase.test_min_length_keyword`

- **定义**：`def test_min_length_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:110`（[查看源码](../../../../tests/test_m3_artifacts.py#L110)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：min length keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`


<a id="fn-11"></a>
### `JsonSchemaCase.test_max_length_keyword`

- **定义**：`def test_max_length_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:115`（[查看源码](../../../../tests/test_m3_artifacts.py#L115)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：max length keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`


<a id="fn-12"></a>
### `JsonSchemaCase.test_pattern_keyword`

- **定义**：`def test_pattern_keyword(self)`
- **定义位置**：`tests/test_m3_artifacts.py:120`（[查看源码](../../../../tests/test_m3_artifacts.py#L120)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：pattern keyword；调用 validate、assertEqual、len
- **主要调用**：`validate`、`assertEqual`、`len`


<a id="fn-13"></a>
### `JsonSchemaCase.test_unknown_keywords_are_ignored`

- **定义**：`def test_unknown_keywords_are_ignored(self)`
- **定义位置**：`tests/test_m3_artifacts.py:125`（[查看源码](../../../../tests/test_m3_artifacts.py#L125)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：unknown keywords are ignored；调用 assertEqual、validate
- **主要调用**：`assertEqual`、`validate`


<a id="fn-14"></a>
### `JsonSchemaCase.test_error_lists_are_independent`

- **定义**：`def test_error_lists_are_independent(self)`
- **定义位置**：`tests/test_m3_artifacts.py:139`（[查看源码](../../../../tests/test_m3_artifacts.py#L139)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：error lists are independent；调用 validate、append、assertEqual
- **主要调用**：`validate`、`append`、`assertEqual`


<a id="fn-15"></a>
### `JsonSchemaCase.test_m1_review_schema_still_validates`

- **定义**：`def test_m1_review_schema_still_validates(self)`
- **定义位置**：`tests/test_m3_artifacts.py:144`（[查看源码](../../../../tests/test_m3_artifacts.py#L144)）
- **种类与所属**：方法，属于类 `JsonSchemaCase`（[JsonSchemaCase](test_m3_artifacts.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：m1 review schema still validates；调用 validate、assertEqual
- **主要调用**：`validate`、`assertEqual`


<a id="fn-16"></a>
### `ArtifactStoreCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_m3_artifacts.py:165`（[查看源码](../../../../tests/test_m3_artifacts.py#L165)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`makedirs`、`ArtifactStore`）
- **主要调用**：`mkdtemp`、`join`、`makedirs`、`ArtifactStore`、`stage_area`


<a id="fn-17"></a>
### `ArtifactStoreCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_m3_artifacts.py:175`（[查看源码](../../../../tests/test_m3_artifacts.py#L175)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-18"></a>
### `ArtifactStoreCase.write_stage_file`

- **定义**：`def write_stage_file(self, rel, content)`
- **定义位置**：`tests/test_m3_artifacts.py:180`（[查看源码](../../../../tests/test_m3_artifacts.py#L180)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `rel` | — | — | 位置参数 | 是 | — |
  | `content` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：写入 stage file（主要调用 `join`、`str`、`makedirs`、`dirname`；返回 变量 path）
- **主要调用**：`join`、`str`、`makedirs`、`dirname`、`isinstance`、`open`、`write`


<a id="fn-19"></a>
### `ArtifactStoreCase.write_schema`

- **定义**：`def write_schema(self, rel, schema)`
- **定义位置**：`tests/test_m3_artifacts.py:188`（[查看源码](../../../../tests/test_m3_artifacts.py#L188)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `rel` | — | — | 位置参数 | 是 | — |
  | `schema` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 path`
- **作用**：写入 schema（主要调用 `join`、`makedirs`、`dirname`、`open`；返回 变量 path）
- **主要调用**：`join`、`makedirs`、`dirname`、`open`、`dump`


<a id="fn-20"></a>
### `ArtifactStoreCase.declare`

- **定义**：`def declare(self, name, kind, path, schema = None, required = True)`
- **定义位置**：`tests/test_m3_artifacts.py:195`（[查看源码](../../../../tests/test_m3_artifacts.py#L195)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `kind` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `schema` | — | `None` | 位置参数 | 否 | — |
  | `required` | — | `True` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：方法 declare（返回 dict）


<a id="fn-21"></a>
### `ArtifactStoreCase.collect`

- **定义**：`def collect(self, outputs, **kwargs)`
- **定义位置**：`tests/test_m3_artifacts.py:198`（[查看源码](../../../../tests/test_m3_artifacts.py#L198)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `outputs` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `collect()`
- **作用**：方法 collect（主要调用 `update`、`collect`；返回 collect()）
- **主要调用**：`update`、`collect`


<a id="fn-22"></a>
### `ArtifactStoreCase.artifacts_dir`

- **定义**：`def artifacts_dir(self)`
- **定义位置**：`tests/test_m3_artifacts.py:209`（[查看源码](../../../../tests/test_m3_artifacts.py#L209)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：方法 artifacts dir（主要调用 `join`；返回 join()）
- **主要调用**：`join`


<a id="fn-23"></a>
### `ArtifactStoreCase.assert_nothing_committed`

- **定义**：`def assert_nothing_committed(self)`
- **定义位置**：`tests/test_m3_artifacts.py:212`（[查看源码](../../../../tests/test_m3_artifacts.py#L212)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 assert nothing committed（主要调用 `artifacts_dir`、`isdir`、`assertEqual`、`listdir`）
- **主要调用**：`artifacts_dir`、`isdir`、`assertEqual`、`listdir`


<a id="fn-24"></a>
### `ArtifactStoreCase.test_missing_file_fails_whole_collect`

- **定义**：`def test_missing_file_fails_whole_collect(self)`
- **定义位置**：`tests/test_m3_artifacts.py:219`（[查看源码](../../../../tests/test_m3_artifacts.py#L219)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing file fails whole collect；调用 write_stage_file、declare、assertRaises
- **主要调用**：`write_stage_file`、`declare`、`assertRaises`、`collect`、`assertEqual`、`assert_nothing_committed`


<a id="fn-25"></a>
### `ArtifactStoreCase.test_absolute_path_is_rejected`

- **定义**：`def test_absolute_path_is_rejected(self)`
- **定义位置**：`tests/test_m3_artifacts.py:228`（[查看源码](../../../../tests/test_m3_artifacts.py#L228)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：absolute path is rejected；调用 write_stage_file、assertRaises、collect
- **主要调用**：`write_stage_file`、`assertRaises`、`collect`、`declare`、`assertEqual`、`assert_nothing_committed`


<a id="fn-26"></a>
### `ArtifactStoreCase.test_parent_dir_path_is_rejected`

- **定义**：`def test_parent_dir_path_is_rejected(self)`
- **定义位置**：`tests/test_m3_artifacts.py:235`（[查看源码](../../../../tests/test_m3_artifacts.py#L235)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：parent dir path is rejected；调用 write_stage_file、assertRaises、collect
- **主要调用**：`write_stage_file`、`assertRaises`、`collect`、`declare`、`assertEqual`、`assert_nothing_committed`


<a id="fn-27"></a>
### `ArtifactStoreCase.test_symlink_is_rejected`

- **定义**：`def test_symlink_is_rejected(self)`
- **定义位置**：`tests/test_m3_artifacts.py:242`（[查看源码](../../../../tests/test_m3_artifacts.py#L242)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：symlink is rejected；调用 write_stage_file、symlink、join
- **主要调用**：`write_stage_file`、`symlink`、`join`、`str`、`assertRaises`、`collect`、`declare`、`assertEqual`、`assert_nothing_committed`


<a id="fn-28"></a>
### `ArtifactStoreCase.test_hardlink_is_rejected`

- **定义**：`def test_hardlink_is_rejected(self)`
- **定义位置**：`tests/test_m3_artifacts.py:251`（[查看源码](../../../../tests/test_m3_artifacts.py#L251)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：hardlink is rejected；调用 write_stage_file、link、join
- **主要调用**：`write_stage_file`、`link`、`join`、`assertRaises`、`collect`、`declare`、`assertEqual`、`assert_nothing_committed`


<a id="fn-29"></a>
### `ArtifactStoreCase.test_too_large_is_rejected`

- **定义**：`def test_too_large_is_rejected(self)`
- **定义位置**：`tests/test_m3_artifacts.py:259`（[查看源码](../../../../tests/test_m3_artifacts.py#L259)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：too large is rejected；调用 write_stage_file、assertRaises、collect
- **主要调用**：`write_stage_file`、`assertRaises`、`collect`、`declare`、`assertEqual`、`assert_nothing_committed`


<a id="fn-30"></a>
### `ArtifactStoreCase.test_json_not_parseable_is_rejected`

- **定义**：`def test_json_not_parseable_is_rejected(self)`
- **定义位置**：`tests/test_m3_artifacts.py:266`（[查看源码](../../../../tests/test_m3_artifacts.py#L266)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：json not parseable is rejected；调用 write_stage_file、assertRaises、collect
- **主要调用**：`write_stage_file`、`assertRaises`、`collect`、`declare`、`assertEqual`、`assert_nothing_committed`


<a id="fn-31"></a>
### `ArtifactStoreCase.test_json_not_matching_schema_is_rejected`

- **定义**：`def test_json_not_matching_schema_is_rejected(self)`
- **定义位置**：`tests/test_m3_artifacts.py:273`（[查看源码](../../../../tests/test_m3_artifacts.py#L273)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：json not matching schema is rejected；调用 write_schema、write_stage_file、dumps
- **主要调用**：`write_schema`、`write_stage_file`、`dumps`、`assertRaises`、`collect`、`declare`、`assertEqual`、`assert_nothing_committed`


<a id="fn-32"></a>
### `ArtifactStoreCase.test_json_schema_error_carries_field_path`

- **定义**：`def test_json_schema_error_carries_field_path(self)`
- **定义位置**：`tests/test_m3_artifacts.py:282`（[查看源码](../../../../tests/test_m3_artifacts.py#L282)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：json schema error carries field path；调用 write_schema、write_stage_file、dumps
- **主要调用**：`write_schema`、`write_stage_file`、`dumps`、`assertRaises`、`collect`、`declare`、`assertIn`


<a id="fn-33"></a>
### `ArtifactStoreCase.test_json_with_unknown_schema_keywords_passes`

- **定义**：`def test_json_with_unknown_schema_keywords_passes(self)`
- **定义位置**：`tests/test_m3_artifacts.py:290`（[查看源码](../../../../tests/test_m3_artifacts.py#L290)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：json with unknown schema keywords passes；调用 write_schema、write_stage_file、dumps
- **主要调用**：`write_schema`、`write_stage_file`、`dumps`、`collect`、`declare`、`assertEqual`、`len`


<a id="fn-34"></a>
### `ArtifactStoreCase.test_success_writes_immutable_store`

- **定义**：`def test_success_writes_immutable_store(self)`
- **定义位置**：`tests/test_m3_artifacts.py:302`（[查看源码](../../../../tests/test_m3_artifacts.py#L302)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：success writes immutable store；调用 write_schema、write_stage_file、dumps
- **主要调用**：`write_schema`、`write_stage_file`、`dumps`、`collect`、`declare`、`assertEqual`、`len`、`assertIsInstance`、`sorted`、`assertTrue`、`startswith`、`all`


<a id="fn-35"></a>
### `ArtifactStoreCase.test_collect_accepts_port_like_objects`

- **定义**：`def test_collect_accepts_port_like_objects(self)`
- **定义位置**：`tests/test_m3_artifacts.py:361`（[查看源码](../../../../tests/test_m3_artifacts.py#L361)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：collect accepts port like objects；调用 write_stage_file、SimpleNamespace、collect
- **主要调用**：`write_stage_file`、`SimpleNamespace`、`collect`、`assertEqual`


<a id="fn-36"></a>
### `ArtifactStoreCase.test_collect_accepts_mapping_of_port_like_objects`

- **定义**：`def test_collect_accepts_mapping_of_port_like_objects(self)`
- **定义位置**：`tests/test_m3_artifacts.py:369`（[查看源码](../../../../tests/test_m3_artifacts.py#L369)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：collect accepts mapping of port like objects；调用 write_stage_file、SimpleNamespace、collect
- **主要调用**：`write_stage_file`、`SimpleNamespace`、`collect`、`assertEqual`、`len`


<a id="fn-37"></a>
### `ArtifactStoreCase.test_upstream_is_recorded`

- **定义**：`def test_upstream_is_recorded(self)`
- **定义位置**：`tests/test_m3_artifacts.py:378`（[查看源码](../../../../tests/test_m3_artifacts.py#L378)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：upstream is recorded；调用 write_stage_file、collect、declare
- **主要调用**：`write_stage_file`、`collect`、`declare`、`assertEqual`、`join`、`artifacts_dir`、`open`、`load`


<a id="fn-38"></a>
### `ArtifactStoreCase.test_duplicate_artifact_id_is_not_overwritten`

- **定义**：`def test_duplicate_artifact_id_is_not_overwritten(self)`
- **定义位置**：`tests/test_m3_artifacts.py:386`（[查看源码](../../../../tests/test_m3_artifacts.py#L386)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：duplicate artifact id is not overwritten；调用 write_stage_file、collect、declare
- **主要调用**：`write_stage_file`、`collect`、`declare`、`assertEqual`、`join`、`artifacts_dir`、`open`、`read`、`assertRaises`


<a id="fn-39"></a>
### `ArtifactStoreCase.test_missing_artifact_raises`

- **定义**：`def test_missing_artifact_raises(self)`
- **定义位置**：`tests/test_m3_artifacts.py:406`（[查看源码](../../../../tests/test_m3_artifacts.py#L406)）
- **种类与所属**：方法，属于类 `ArtifactStoreCase`（[ArtifactStoreCase](test_m3_artifacts.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：missing artifact raises；调用 assertRaises、get
- **主要调用**：`assertRaises`、`get`
