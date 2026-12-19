# `platform/runner/artifacts.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/artifacts.py) · 行数 481 · 类 2 · 函数/方法 19

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/artifacts.py`
- **语言/类型**：python
- **行数**：481
- **模块用途**：产物提交与不可变存储（契约第 8 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
产物提交与不可变存储（契约第 8 节）。

存储布局（相对 data_dir）：
    staging/<attempt_id>/            临时产物区，MCP 提交服务器写这里
    artifacts/<artifact_id>/          不可变存储，产物本体 + artifact.json

collect 的校验顺序（契约第 8.2 节）：
    1. 声明的每个输出必须在临时区里存在，缺一个就整体失败；
    2. 路径安全：拒绝绝对路径、拒绝含 ".." 的路径、拒绝符号链接与硬链接；
    3. 大小：单文件不超过 max_bytes；
    4. kind 为 json 的必须能解析，并通过包内声明的 schema；
    5. 算 sha256 与字节数；
    6. 复制到 artifacts/<artifact_id>/，写 artifact.json；
    7. 已存在的 artifact_id 目录不得覆盖。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`shutil`、`stat`、`sys`、`tempfile`、`time`、`dataclasses`、`pathlib`、`core.errors`、`core.ids`、`core.jsonschema`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 34 |
| `__all__` | — | `['ARTIFACT_ID_PREFIX', 'DEFAULT_MAX_BYTES', 'KINDS', 'Artifact', 'ArtifactStore', 'new_ar…` | 42 |
| `ARTIFACT_ID_PREFIX` | — | `'art_'` | 51 |
| `DEFAULT_MAX_BYTES` | — | `8388608` | 52 |
| `KINDS` | — | `('file', 'json', 'text')` | 53 |
| `_TIME_CHARS` | — | `10` | 55 |
| `_RANDOM_CHARS` | — | `16` | 56 |

## 类与继承

<a id="cls-0"></a>
### `Artifact`

- **定义位置**：`platform/runner/artifacts.py:82`（[查看源码](../../../../../platform/runner/artifacts.py#L82)）
- **继承自**：无（根类/普通类）
- **装饰器**：`@dataclass(frozen=True)`
- **所属文件**：[`platform/runner/artifacts.py`](artifacts.py.md)
- **作用**：一个已提交的产物。path 是相对 data_dir 的路径。
- **类属性/常量**：`artifact_id` = `str`、`stage_id` = `str`、`attempt_id` = `str`、`name` = `str`、`kind` = `str`、`path` = `str`、`sha256` = `str`、`bytes` = `int`、`upstream` = `tuple`
- **方法**（2）：`to_dict`、`from_dict`

<details><summary>docstring / 说明原文</summary>

```text
一个已提交的产物。path 是相对 data_dir 的路径。
```
</details>


<a id="cls-1"></a>
### `ArtifactStore`

- **定义位置**：`platform/runner/artifacts.py:176`（[查看源码](../../../../../platform/runner/artifacts.py#L176)）
- **继承自**：无（根类/普通类）
- **所属文件**：[`platform/runner/artifacts.py`](artifacts.py.md)
- **作用**：产物的暂存、校验与不可变存储。
- **方法**（12）：`__init__`、`stage_area`、`collect`、`_prepare_one`、`_check_no_links`、`_load_schema`、`_commit`、`_artifact_dir`、`_read_meta`、`get`、`read`、`list_stage`

<details><summary>docstring / 说明原文</summary>

```text
产物的暂存、校验与不可变存储。
```
</details>


## 函数与方法

<a id="fn-0"></a>
### `_encode`

- **定义**：`def _encode(value: int, width: int) -> str`
- **定义位置**：`platform/runner/artifacts.py:59`（[查看源码](../../../../../platform/runner/artifacts.py#L59)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `int` | — | 位置参数 | 是 | — |
  | `width` | `int` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `join()`
- **作用**：把非负整数编成定宽 Crockford base32（大端，高位在前）。
- **主要调用**：`range`、`append`、`ValueError`、`join`、`reversed`
- **可能抛出**：`ValueError`

<details><summary>docstring / 说明原文</summary>

```text
把非负整数编成定宽 Crockford base32（大端，高位在前）。
```
</details>


<a id="fn-1"></a>
### `new_artifact_id`

- **定义**：`def new_artifact_id() -> str`
- **定义位置**：`platform/runner/artifacts.py:70`（[查看源码](../../../../../platform/runner/artifacts.py#L70)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：生成产物 ID：前缀 art_ + 26 位 Crockford base32，格式与既有 ID 一致。
- **主要调用**：`_encode`、`int`、`time`、`from_bytes`、`urandom`

<details><summary>docstring / 说明原文</summary>

```text
生成产物 ID：前缀 art_ + 26 位 Crockford base32，格式与既有 ID 一致。

前 10 位是毫秒时间戳，后 16 位是随机数，因此字典序与时间序一致。
```
</details>


<a id="fn-2"></a>
### `Artifact.to_dict`

- **定义**：`def to_dict(self) -> dict`
- **定义位置**：`platform/runner/artifacts.py:95`（[查看源码](../../../../../platform/runner/artifacts.py#L95)）
- **种类与所属**：方法，属于类 `Artifact`（[Artifact](artifacts.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：方法 to dict（主要调用 `list`；返回 dict）
- **主要调用**：`list`


<a id="fn-3"></a>
### `Artifact.from_dict`

- **定义**：`def from_dict(cls, data: dict) -> 'Artifact'`
- **定义位置**：`platform/runner/artifacts.py:109`（[查看源码](../../../../../platform/runner/artifacts.py#L109)）
- **种类与所属**：类方法，属于类 `Artifact`（[Artifact](artifacts.py.md#cls-0)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `data` | `dict` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `'Artifact'`；静态推断 `cls()`
- **作用**：方法 from dict（主要调用 `cls`、`int`、`tuple`、`get`；返回 cls()）
- **主要调用**：`cls`、`int`、`tuple`、`get`


<a id="fn-4"></a>
### `_field`

- **定义**：`def _field(decl, names, default = None)`
- **定义位置**：`platform/runner/artifacts.py:123`（[查看源码](../../../../../platform/runner/artifacts.py#L123)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `decl` | — | — | 位置参数 | 是 | — |
  | `names` | — | — | 位置参数 | 是 | — |
  | `default` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 value | 变量 default`
- **作用**：从声明里取字段，兼容字典与带属性的对象（flow.Port 之类）。
- **主要调用**：`isinstance`、`get`、`getattr`

<details><summary>docstring / 说明原文</summary>

```text
从声明里取字段，兼容字典与带属性的对象（flow.Port 之类）。
```
</details>


<a id="fn-5"></a>
### `_normalize_outputs`

- **定义**：`def _normalize_outputs(declared_outputs)`
- **定义位置**：`platform/runner/artifacts.py:135`（[查看源码](../../../../../platform/runner/artifacts.py#L135)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `declared_outputs` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | 变量 items`
- **作用**：把声明输出统一成 dict 列表。
- **主要调用**：`isinstance`、`items`、`dict`、`setdefault`、`append`、`_field`、`bool`、`list`

<details><summary>docstring / 说明原文</summary>

```text
把声明输出统一成 dict 列表。

每一项至少有 name、kind、path；schema 与 required 可选。
```
</details>


<a id="fn-6"></a>
### `_safe_relative`

- **定义**：`def _safe_relative(rel: str) -> bool`
- **定义位置**：`platform/runner/artifacts.py:161`（[查看源码](../../../../../platform/runner/artifacts.py#L161)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `rel` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：相对路径安全检查：非空、不绝对、不含 .. 、不含空段。
- **主要调用**：`isinstance`、`startswith`、`isabs`、`replace`

<details><summary>docstring / 说明原文</summary>

```text
相对路径安全检查：非空、不绝对、不含 .. 、不含空段。
```
</details>


<a id="fn-7"></a>
### `ArtifactStore.__init__`

- **定义**：`def __init__(self, data_dir)`
- **定义位置**：`platform/runner/artifacts.py:179`（[查看源码](../../../../../platform/runner/artifacts.py#L179)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：初始化 `ArtifactStore` 实例
- **主要调用**：`Path`


<a id="fn-8"></a>
### `ArtifactStore.stage_area`

- **定义**：`def stage_area(self, attempt_id) -> Path`
- **定义位置**：`platform/runner/artifacts.py:186`（[查看源码](../../../../../platform/runner/artifacts.py#L186)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `变量 path`
- **作用**：返回并创建临时产物区 data_dir/staging/<attempt_id>/。
- **主要调用**：`str`、`mkdir`

<details><summary>docstring / 说明原文</summary>

```text
返回并创建临时产物区 data_dir/staging/<attempt_id>/。
```
</details>


<a id="fn-9"></a>
### `ArtifactStore.collect`

- **定义**：`def collect(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root, max_bytes = DEFAULT_MAX_BYTES, strict_schema = False) -> tuple`
- **定义位置**：`platform/runner/artifacts.py:194`（[查看源码](../../../../../platform/runner/artifacts.py#L194)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `attempt_id` | — | — | 仅关键字参数 | 是 | — |
  | `stage_id` | — | — | 仅关键字参数 | 是 | — |
  | `declared_outputs` | — | — | 仅关键字参数 | 是 | — |
  | `upstream` | — | — | 仅关键字参数 | 是 | — |
  | `schema_root` | — | — | 仅关键字参数 | 是 | — |
  | `max_bytes` | — | `DEFAULT_MAX_BYTES` | 仅关键字参数 | 否 | — |
  | `strict_schema` | — | `False` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：校验并提交一组产物，返回 tuple[Artifact, ...]。
- **主要调用**：`stage_area`、`tuple`、`_normalize_outputs`、`append`、`_prepare_one`、`_commit`

<details><summary>docstring / 说明原文</summary>

```text
校验并提交一组产物，返回 tuple[Artifact, ...]。

任何一项校验不通过就整体失败，一个文件都不落盘。
```
</details>


<a id="fn-10"></a>
### `ArtifactStore._prepare_one`

- **定义**：`def _prepare_one(self, decl, stage_area, stage_id, attempt_id, schema_root, max_bytes, strict_schema = False)`
- **定义位置**：`platform/runner/artifacts.py:224`（[查看源码](../../../../../platform/runner/artifacts.py#L224)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `decl` | — | — | 位置参数 | 是 | — |
  | `stage_area` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |
  | `attempt_id` | — | — | 位置参数 | 是 | — |
  | `schema_root` | — | — | 位置参数 | 是 | — |
  | `max_bytes` | — | — | 位置参数 | 是 | — |
  | `strict_schema` | — | `False` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 prepare one（主要调用 `_field`、`bool`、`isinstance`、`PlatformError`；返回 dict）
- **主要调用**：`_field`、`bool`、`isinstance`、`PlatformError`、`str`、`list`、`_safe_relative`、`exists`、`is_symlink`、`_check_no_links`、`is_file`、`stat`
- **可能抛出**：`PlatformError`


<a id="fn-11"></a>
### `ArtifactStore._check_no_links`

- **定义**：`def _check_no_links(self, target: Path, name, rel)`
- **定义位置**：`platform/runner/artifacts.py:311`（[查看源码](../../../../../platform/runner/artifacts.py#L311)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `target` | `Path` | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `rel` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：拒绝符号链接与硬链接。
- **主要调用**：`Path`、`is_symlink`、`PlatformError`、`lstat`、`S_ISLNK`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
拒绝符号链接与硬链接。
```
</details>


<a id="fn-12"></a>
### `ArtifactStore._load_schema`

- **定义**：`def _load_schema(self, schema_root, schema_rel, name)`
- **定义位置**：`platform/runner/artifacts.py:338`（[查看源码](../../../../../platform/runner/artifacts.py#L338)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `schema_root` | — | — | 位置参数 | 是 | — |
  | `schema_rel` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 schema`
- **作用**：内部辅助 load schema（主要调用 `_safe_relative`、`PlatformError`、`Path`、`open`；返回 变量 schema）
- **主要调用**：`_safe_relative`、`PlatformError`、`Path`、`open`、`load`、`isinstance`
- **可能抛出**：`PlatformError`


<a id="fn-13"></a>
### `ArtifactStore._commit`

- **定义**：`def _commit(self, item, upstream_tuple) -> Artifact`
- **定义位置**：`platform/runner/artifacts.py:369`（[查看源码](../../../../../platform/runner/artifacts.py#L369)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `item` | — | — | 位置参数 | 是 | — |
  | `upstream_tuple` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Artifact`；静态推断 `变量 artifact`
- **作用**：把单个产物写进不可变存储。
- **主要调用**：`new_artifact_id`、`exists`、`PlatformError`、`mkdir`、`Path`、`mkdtemp`、`str`、`copyfile`、`Artifact`、`tuple`、`open`、`dump`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
把单个产物写进不可变存储。
```
</details>


<a id="fn-14"></a>
### `ArtifactStore._artifact_dir`

- **定义**：`def _artifact_dir(self, artifact_id) -> Path`
- **定义位置**：`platform/runner/artifacts.py:424`（[查看源码](../../../../../platform/runner/artifacts.py#L424)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Path`；静态推断 `表达式`
- **作用**：内部辅助 artifact dir（主要调用 `str`；返回 表达式）
- **主要调用**：`str`


<a id="fn-15"></a>
### `ArtifactStore._read_meta`

- **定义**：`def _read_meta(self, artifact_id) -> dict`
- **定义位置**：`platform/runner/artifacts.py:427`（[查看源码](../../../../../platform/runner/artifacts.py#L427)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `load()`
- **作用**：内部辅助 read meta（主要调用 `_artifact_dir`、`open`、`load`、`PlatformError`；返回 load()）
- **主要调用**：`_artifact_dir`、`open`、`load`、`PlatformError`
- **可能抛出**：`PlatformError`


<a id="fn-16"></a>
### `ArtifactStore.get`

- **定义**：`def get(self, artifact_id) -> Artifact`
- **定义位置**：`platform/runner/artifacts.py:445`（[查看源码](../../../../../platform/runner/artifacts.py#L445)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `Artifact`；静态推断 `from_dict()`
- **作用**：按 artifact_id 取产物元数据。
- **主要调用**：`from_dict`、`_read_meta`

<details><summary>docstring / 说明原文</summary>

```text
按 artifact_id 取产物元数据。
```
</details>


<a id="fn-17"></a>
### `ArtifactStore.read`

- **定义**：`def read(self, artifact_id) -> bytes`
- **定义位置**：`platform/runner/artifacts.py:449`（[查看源码](../../../../../platform/runner/artifacts.py#L449)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `artifact_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bytes`；静态推断 `read_bytes()`
- **作用**：按 artifact_id 读产物本体。
- **主要调用**：`_read_meta`、`read_bytes`、`PlatformError`
- **可能抛出**：`PlatformError`

<details><summary>docstring / 说明原文</summary>

```text
按 artifact_id 读产物本体。
```
</details>


<a id="fn-18"></a>
### `ArtifactStore.list_stage`

- **定义**：`def list_stage(self, stage_id) -> tuple`
- **定义位置**：`platform/runner/artifacts.py:462`（[查看源码](../../../../../platform/runner/artifacts.py#L462)）
- **种类与所属**：方法，属于类 `ArtifactStore`（[ArtifactStore](artifacts.py.md#cls-1)）；类基类：无
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `stage_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：列出某个阶段的全部产物，按 artifact_id 排序（与时间序一致）。
- **主要调用**：`exists`、`sorted`、`iterdir`、`is_dir`、`startswith`、`is_file`、`open`、`load`、`get`、`append`、`from_dict`、`sort`

<details><summary>docstring / 说明原文</summary>

```text
列出某个阶段的全部产物，按 artifact_id 排序（与时间序一致）。
```
</details>
