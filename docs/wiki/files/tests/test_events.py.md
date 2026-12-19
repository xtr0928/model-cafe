# `tests/test_events.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_events.py) · 行数 492 · 类 6 · 函数/方法 25

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_events.py`
- **语言/类型**：python
- **行数**：492
- **模块用途**：事件中心验收测试（契约第 3、4、5 节）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
事件中心验收测试（契约第 3、4、5 节）。

运行：python3 tests/test_events.py

所有产物都落在临时目录，不往工作区里写运行产物。
```
</details>

## 依赖导入

`copy`、`json`、`os`、`shutil`、`sqlite3`、`subprocess`、`sys`、`tempfile`、`time`、`unittest`、`core.errors`、`core.ids`、`core.events`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 21 |
| `SECRET_KEY` | — | `'sk-' + 'A' * 24` | 34 |
| `SECRET_BEARER` | — | `'Bearer zzzSECRETVALUE0123456789'` | 35 |

## 类与继承

<a id="cls-0"></a>
### `EventStoreCase`

- **定义位置**：`tests/test_events.py:38`（[查看源码](../../../../tests/test_events.py#L38)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_events.py`](test_events.py.md)
- **作用**：每个用例一个临时 data_dir。
- **方法**（14）：`setUp`、`tearDown`、`mirror_file`、`test_append_100_seq_strictly_increases`、`test_field_order_matches_event_fields`、`test_oversized_payload_is_truncated`、`test_redaction_on_write_and_input_untouched`、`test_word_matched_keys_masked_and_usage_keys_kept`、`test_seq_continues_after_reopen`、`test_verify_ok_and_duplicate_detection`、`test_verify_detects_tampered_event_content`、`test_mirror_failure_event_is_in_hash_chain`、`test_chain_head_anchor_checks_prefix_and_detects_tamper`、`test_null_run_id_goes_to_platform_mirror`

<details><summary>docstring / 说明原文</summary>

```text
每个用例一个临时 data_dir。
```
</details>


<a id="cls-1"></a>
### `IdsCase`

- **定义位置**：`tests/test_events.py:374`（[查看源码](../../../../tests/test_events.py#L374)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_events.py`](test_events.py.md)
- **作用**：类 `IdsCase`
- **方法**（4）：`test_new_id_shape_and_order`、`test_new_id_unique_within_same_millisecond`、`test_new_id_lexicographic_order_follows_time`、`test_new_id_rejects_unknown_kind`


<a id="cls-2"></a>
### `RedactCase`

- **定义位置**：`tests/test_events.py:401`（[查看源码](../../../../tests/test_events.py#L401)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_events.py`](test_events.py.md)
- **作用**：类 `RedactCase`
- **方法**（1）：`test_redact_returns_new_object`


<a id="cls-3"></a>
### `RedactWordCase`

- **定义位置**：`tests/test_events.py:414`（[查看源码](../../../../tests/test_events.py#L414)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_events.py`](test_events.py.md)
- **作用**：脱敏函数本身的口径（不经过落盘）。
- **方法**（3）：`test_masked_keys`、`test_kept_keys`、`test_string_rules_unchanged`

<details><summary>docstring / 说明原文</summary>

```text
脱敏函数本身的口径（不经过落盘）。
```
</details>


<a id="cls-4"></a>
### `ErrorsCase`

- **定义位置**：`tests/test_events.py:452`（[查看源码](../../../../tests/test_events.py#L452)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_events.py`](test_events.py.md)
- **作用**：类 `ErrorsCase`
- **方法**（2）：`test_platform_error_to_dict`、`test_category_accepts_string`


<a id="cls-5"></a>
### `ImportPathCase`

- **定义位置**：`tests/test_events.py:473`（[查看源码](../../../../tests/test_events.py#L473)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_events.py`](test_events.py.md)
- **作用**：类 `ImportPathCase`
- **方法**（1）：`test_importable_from_platform_dir`


## 函数与方法

<a id="fn-0"></a>
### `EventStoreCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_events.py:41`（[查看源码](../../../../tests/test_events.py#L41)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `mkdtemp`、`join`、`EventStore`）
- **主要调用**：`mkdtemp`、`join`、`EventStore`


<a id="fn-1"></a>
### `EventStoreCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_events.py:46`（[查看源码](../../../../tests/test_events.py#L46)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `close`、`rmtree`）
- **主要调用**：`close`、`rmtree`


<a id="fn-2"></a>
### `EventStoreCase.mirror_file`

- **定义**：`def mirror_file(self, run_id = None)`
- **定义位置**：`tests/test_events.py:53`（[查看源码](../../../../tests/test_events.py#L53)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `run_id` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：方法 mirror file（主要调用 `join`；返回 join()）
- **主要调用**：`join`


<a id="fn-3"></a>
### `EventStoreCase.test_append_100_seq_strictly_increases`

- **定义**：`def test_append_100_seq_strictly_increases(self)`
- **定义位置**：`tests/test_events.py:60`（[查看源码](../../../../tests/test_events.py#L60)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：append 100 seq strictly increases；调用 range、append、assertEqual
- **主要调用**：`range`、`append`、`assertEqual`、`len`、`set`、`sorted`、`assertTrue`、`all`、`zip`、`last_seq`、`read`


<a id="fn-4"></a>
### `EventStoreCase.test_field_order_matches_event_fields`

- **定义**：`def test_field_order_matches_event_fields(self)`
- **定义位置**：`tests/test_events.py:75`（[查看源码](../../../../tests/test_events.py#L75)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：field order matches event fields；调用 append、assertEqual、tuple
- **主要调用**：`append`、`assertEqual`、`tuple`、`to_dict`、`mirror_file`、`open`、`read`、`strip`、`len`、`loads`、`keys`、`range`


<a id="fn-5"></a>
### `EventStoreCase.test_oversized_payload_is_truncated`

- **定义**：`def test_oversized_payload_is_truncated(self)`
- **定义位置**：`tests/test_events.py:97`（[查看源码](../../../../tests/test_events.py#L97)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：oversized payload is truncated；调用 append、assertTrue、assertEqual
- **主要调用**：`append`、`assertTrue`、`assertEqual`、`set`、`keys`、`assertIsInstance`、`assertGreater`、`len`、`tuple`、`to_dict`、`read_run`、`assertNotIn`


<a id="fn-6"></a>
### `EventStoreCase.test_redaction_on_write_and_input_untouched`

- **定义**：`def test_redaction_on_write_and_input_untouched(self)`
- **定义位置**：`tests/test_events.py:127`（[查看源码](../../../../tests/test_events.py#L127)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：redaction on write and input untouched；调用 deepcopy、append、assertEqual
- **主要调用**：`deepcopy`、`append`、`assertEqual`、`assertNotEqual`、`read_run`、`open`、`mirror_file`、`read`、`assertNotIn`、`assertIn`


<a id="fn-7"></a>
### `EventStoreCase.test_word_matched_keys_masked_and_usage_keys_kept`

- **定义**：`def test_word_matched_keys_masked_and_usage_keys_kept(self)`
- **定义位置**：`tests/test_events.py:171`（[查看源码](../../../../tests/test_events.py#L171)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：3.4 新口径：整词命中才打码；用量与计数类键名原样保留。
- **主要调用**：`dict`、`update`、`deepcopy`、`append`、`assertEqual`、`read_run`、`items`、`open`、`mirror_file`、`read`、`values`、`assertNotIn`

<details><summary>docstring / 说明原文</summary>

```text
3.4 新口径：整词命中才打码；用量与计数类键名原样保留。
```
</details>


<a id="fn-8"></a>
### `EventStoreCase.test_seq_continues_after_reopen`

- **定义**：`def test_seq_continues_after_reopen(self)`
- **定义位置**：`tests/test_events.py:218`（[查看源码](../../../../tests/test_events.py#L218)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：seq continues after reopen；调用 range、append、assertEqual
- **主要调用**：`range`、`append`、`assertEqual`、`last_seq`、`close`、`EventStore`、`read`


<a id="fn-9"></a>
### `EventStoreCase.test_verify_ok_and_duplicate_detection`

- **定义**：`def test_verify_ok_and_duplicate_detection(self)`
- **定义位置**：`tests/test_events.py:237`（[查看源码](../../../../tests/test_events.py#L237)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：verify ok and duplicate detection；调用 range、append、verify
- **主要调用**：`range`、`append`、`verify`、`assertTrue`、`assertEqual`、`join`、`connect`、`execute`、`commit`、`close`、`assertFalse`、`len`


<a id="fn-10"></a>
### `EventStoreCase.test_verify_detects_tampered_event_content`

- **定义**：`def test_verify_detects_tampered_event_content(self)`
- **定义位置**：`tests/test_events.py:289`（[查看源码](../../../../tests/test_events.py#L289)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：verify detects tampered event content；调用 range、append、verify
- **主要调用**：`range`、`append`、`verify`、`assertTrue`、`str`、`join`、`connect`、`execute`、`dumps`、`commit`、`close`、`assertFalse`


<a id="fn-11"></a>
### `EventStoreCase.test_mirror_failure_event_is_in_hash_chain`

- **定义**：`def test_mirror_failure_event_is_in_hash_chain(self)`
- **定义位置**：`tests/test_events.py:316`（[查看源码](../../../../tests/test_events.py#L316)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：mirror failure event is in hash chain；调用 append、read_run、assertTrue
- **主要调用**：`append`、`read_run`、`assertTrue`、`any`、`verify`


<a id="fn-12"></a>
### `EventStoreCase.test_chain_head_anchor_checks_prefix_and_detects_tamper`

- **定义**：`def test_chain_head_anchor_checks_prefix_and_detects_tamper(self)`
- **定义位置**：`tests/test_events.py:329`（[查看源码](../../../../tests/test_events.py#L329)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：chain head anchor checks prefix and detects tamper；调用 range、append、join
- **主要调用**：`range`、`append`、`join`、`write_chain_anchor`、`assertEqual`、`verify`、`assertTrue`、`loads`、`open`、`dump`、`assertFalse`、`assertIn`


<a id="fn-13"></a>
### `EventStoreCase.test_null_run_id_goes_to_platform_mirror`

- **定义**：`def test_null_run_id_goes_to_platform_mirror(self)`
- **定义位置**：`tests/test_events.py:358`（[查看源码](../../../../tests/test_events.py#L358)）
- **种类与所属**：方法，属于类 `EventStoreCase`（[EventStoreCase](test_events.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：null run id goes to platform mirror；调用 append、mirror_file、assertTrue
- **主要调用**：`append`、`mirror_file`、`assertTrue`、`exists`、`open`、`loads`、`readline`、`assertIsNone`、`assertEqual`、`tuple`、`keys`、`len`


<a id="fn-14"></a>
### `IdsCase.test_new_id_shape_and_order`

- **定义**：`def test_new_id_shape_and_order(self)`
- **定义位置**：`tests/test_events.py:377`（[查看源码](../../../../tests/test_events.py#L377)）
- **种类与所属**：方法，属于类 `IdsCase`（[IdsCase](test_events.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：new id shape and order；调用 items、new_id、assertTrue
- **主要调用**：`items`、`new_id`、`assertTrue`、`startswith`、`len`、`assertEqual`、`assertIn`


<a id="fn-15"></a>
### `IdsCase.test_new_id_unique_within_same_millisecond`

- **定义**：`def test_new_id_unique_within_same_millisecond(self)`
- **定义位置**：`tests/test_events.py:386`（[查看源码](../../../../tests/test_events.py#L386)）
- **种类与所属**：方法，属于类 `IdsCase`（[IdsCase](test_events.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：new id unique within same millisecond；调用 new_id、range、assertEqual
- **主要调用**：`new_id`、`range`、`assertEqual`、`len`、`set`


<a id="fn-16"></a>
### `IdsCase.test_new_id_lexicographic_order_follows_time`

- **定义**：`def test_new_id_lexicographic_order_follows_time(self)`
- **定义位置**：`tests/test_events.py:390`（[查看源码](../../../../tests/test_events.py#L390)）
- **种类与所属**：方法，属于类 `IdsCase`（[IdsCase](test_events.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：new id lexicographic order follows time；调用 new_id、sleep、assertLess
- **主要调用**：`new_id`、`sleep`、`assertLess`


<a id="fn-17"></a>
### `IdsCase.test_new_id_rejects_unknown_kind`

- **定义**：`def test_new_id_rejects_unknown_kind(self)`
- **定义位置**：`tests/test_events.py:396`（[查看源码](../../../../tests/test_events.py#L396)）
- **种类与所属**：方法，属于类 `IdsCase`（[IdsCase](test_events.py.md#cls-1)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：new id rejects unknown kind；调用 assertRaises、new_id
- **主要调用**：`assertRaises`、`new_id`


<a id="fn-18"></a>
### `RedactCase.test_redact_returns_new_object`

- **定义**：`def test_redact_returns_new_object(self)`
- **定义位置**：`tests/test_events.py:402`（[查看源码](../../../../tests/test_events.py#L402)）
- **种类与所属**：方法，属于类 `RedactCase`（[RedactCase](test_events.py.md#cls-2)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：redact returns new object；调用 deepcopy、redact、assertEqual
- **主要调用**：`deepcopy`、`redact`、`assertEqual`、`assertIsNot`、`assertIsNone`


<a id="fn-19"></a>
### `RedactWordCase.test_masked_keys`

- **定义**：`def test_masked_keys(self)`
- **定义位置**：`tests/test_events.py:417`（[查看源码](../../../../tests/test_events.py#L417)）
- **种类与所属**：方法，属于类 `RedactWordCase`（[RedactWordCase](test_events.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：masked keys；调用 assertEqual、redact
- **主要调用**：`assertEqual`、`redact`


<a id="fn-20"></a>
### `RedactWordCase.test_kept_keys`

- **定义**：`def test_kept_keys(self)`
- **定义位置**：`tests/test_events.py:432`（[查看源码](../../../../tests/test_events.py#L432)）
- **种类与所属**：方法，属于类 `RedactWordCase`（[RedactWordCase](test_events.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：kept keys；调用 assertEqual、redact
- **主要调用**：`assertEqual`、`redact`


<a id="fn-21"></a>
### `RedactWordCase.test_string_rules_unchanged`

- **定义**：`def test_string_rules_unchanged(self)`
- **定义位置**：`tests/test_events.py:446`（[查看源码](../../../../tests/test_events.py#L446)）
- **种类与所属**：方法，属于类 `RedactWordCase`（[RedactWordCase](test_events.py.md#cls-3)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：string rules unchanged；调用 redact、assertEqual
- **主要调用**：`redact`、`assertEqual`


<a id="fn-22"></a>
### `ErrorsCase.test_platform_error_to_dict`

- **定义**：`def test_platform_error_to_dict(self)`
- **定义位置**：`tests/test_events.py:453`（[查看源码](../../../../tests/test_events.py#L453)）
- **种类与所属**：方法，属于类 `ErrorsCase`（[ErrorsCase](test_events.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：platform error to dict；调用 PlatformError、to_dict、assertEqual
- **主要调用**：`PlatformError`、`to_dict`、`assertEqual`、`tuple`、`keys`、`assertTrue`、`str`


<a id="fn-23"></a>
### `ErrorsCase.test_category_accepts_string`

- **定义**：`def test_category_accepts_string(self)`
- **定义位置**：`tests/test_events.py:467`（[查看源码](../../../../tests/test_events.py#L467)）
- **种类与所属**：方法，属于类 `ErrorsCase`（[ErrorsCase](test_events.py.md#cls-4)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：category accepts string；调用 PlatformError、assertEqual、to_dict
- **主要调用**：`PlatformError`、`assertEqual`、`to_dict`


<a id="fn-24"></a>
### `ImportPathCase.test_importable_from_platform_dir`

- **定义**：`def test_importable_from_platform_dir(self)`
- **定义位置**：`tests/test_events.py:474`（[查看源码](../../../../tests/test_events.py#L474)）
- **种类与所属**：方法，属于类 `ImportPathCase`（[ImportPathCase](test_events.py.md#cls-5)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：platform/ 目录进 sys.path 后，别的模块能直接 import core.events。
- **主要调用**：`join`、`run`、`assertEqual`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
platform/ 目录进 sys.path 后，别的模块能直接 import core.events。
```
</details>
