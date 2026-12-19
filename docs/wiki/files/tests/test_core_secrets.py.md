# `tests/test_core_secrets.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_core_secrets.py) · 行数 134 · 类 1 · 函数/方法 11

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_core_secrets.py`
- **语言/类型**：python
- **行数**：134
- **模块用途**：core.secrets 密钥读取测试：来源顺序、文件解析、MiniMax Code 配置窄解析、不泄露值。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
core.secrets 密钥读取测试：来源顺序、文件解析、MiniMax Code 配置窄解析、不泄露值。
```
</details>

## 依赖导入

`__future__`、`os`、`shutil`、`sys`、`tempfile`、`unittest`、`pathlib`、`core.secrets`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 13 |
| `SAMPLE_YAML` | — | `'\\ndefaultModel: deepseek/deepseek-flash\\ncustom_provider:\\n  deepseek:\\n    name: DeepSe…` | 24 |

## 类与继承

<a id="cls-0"></a>
### `SecretsCase`

- **定义位置**：`tests/test_core_secrets.py:44`（[查看源码](../../../../tests/test_core_secrets.py#L44)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_core_secrets.py`](test_core_secrets.py.md)
- **作用**：类 `SecretsCase`
- **方法**（11）：`setUp`、`tearDown`、`test_01_env_wins_over_files`、`test_02_secrets_file_second`、`test_03_minimax_config_fallback`、`test_04_unquoted_value_and_trailing_spaces`、`test_05_wrong_nesting_not_confused`、`test_06_nothing_found_returns_none`、`test_07_apply_secrets_does_not_mutate_and_keeps_existing`、`test_08_apply_keeps_existing_env_value`、`test_09_source_labels_have_no_secret`


## 函数与方法

<a id="fn-0"></a>
### `SecretsCase.setUp`

- **定义**：`def setUp(self)`
- **定义位置**：`tests/test_core_secrets.py:45`（[查看源码](../../../../tests/test_core_secrets.py#L45)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up（主要调用 `Path`、`mkdtemp`）
- **主要调用**：`Path`、`mkdtemp`


<a id="fn-1"></a>
### `SecretsCase.tearDown`

- **定义**：`def tearDown(self)`
- **定义位置**：`tests/test_core_secrets.py:50`（[查看源码](../../../../tests/test_core_secrets.py#L50)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down（主要调用 `rmtree`）
- **主要调用**：`rmtree`


<a id="fn-2"></a>
### `SecretsCase.test_01_env_wins_over_files`

- **定义**：`def test_01_env_wins_over_files(self)`
- **定义位置**：`tests/test_core_secrets.py:53`（[查看源码](../../../../tests/test_core_secrets.py#L53)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 env wins over files；调用 write_text、resolve_secret、str
- **主要调用**：`write_text`、`resolve_secret`、`str`、`assertEqual`


<a id="fn-3"></a>
### `SecretsCase.test_02_secrets_file_second`

- **定义**：`def test_02_secrets_file_second(self)`
- **定义位置**：`tests/test_core_secrets.py:63`（[查看源码](../../../../tests/test_core_secrets.py#L63)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 secrets file second；调用 write_text、resolve_secret、str
- **主要调用**：`write_text`、`resolve_secret`、`str`、`assertEqual`


<a id="fn-4"></a>
### `SecretsCase.test_03_minimax_config_fallback`

- **定义**：`def test_03_minimax_config_fallback(self)`
- **定义位置**：`tests/test_core_secrets.py:72`（[查看源码](../../../../tests/test_core_secrets.py#L72)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 minimax config fallback；调用 write_text、resolve_secret、str
- **主要调用**：`write_text`、`resolve_secret`、`str`、`assertEqual`、`assertTrue`、`startswith`、`assertNotIn`


<a id="fn-5"></a>
### `SecretsCase.test_04_unquoted_value_and_trailing_spaces`

- **定义**：`def test_04_unquoted_value_and_trailing_spaces(self)`
- **定义位置**：`tests/test_core_secrets.py:81`（[查看源码](../../../../tests/test_core_secrets.py#L81)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：04 unquoted value and trailing spaces；调用 write_text、resolve_secret、str
- **主要调用**：`write_text`、`resolve_secret`、`str`、`assertEqual`


<a id="fn-6"></a>
### `SecretsCase.test_05_wrong_nesting_not_confused`

- **定义**：`def test_05_wrong_nesting_not_confused(self)`
- **定义位置**：`tests/test_core_secrets.py:90`（[查看源码](../../../../tests/test_core_secrets.py#L90)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：05 wrong nesting not confused；调用 write_text、resolve_secret、str
- **主要调用**：`write_text`、`resolve_secret`、`str`、`assertEqual`


<a id="fn-7"></a>
### `SecretsCase.test_06_nothing_found_returns_none`

- **定义**：`def test_06_nothing_found_returns_none(self)`
- **定义位置**：`tests/test_core_secrets.py:100`（[查看源码](../../../../tests/test_core_secrets.py#L100)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：06 nothing found returns none；调用 resolve_secret、str、assertEqual
- **主要调用**：`resolve_secret`、`str`、`assertEqual`、`assertIsNone`、`get_secret`


<a id="fn-8"></a>
### `SecretsCase.test_07_apply_secrets_does_not_mutate_and_keeps_existing`

- **定义**：`def test_07_apply_secrets_does_not_mutate_and_keeps_existing(self)`
- **定义位置**：`tests/test_core_secrets.py:109`（[查看源码](../../../../tests/test_core_secrets.py#L109)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：07 apply secrets does not mutate and keeps existing；调用 write_text、apply_secrets_to_env、str
- **主要调用**：`write_text`、`apply_secrets_to_env`、`str`、`assertEqual`、`get`、`assertTrue`、`startswith`、`assertNotIn`


<a id="fn-9"></a>
### `SecretsCase.test_08_apply_keeps_existing_env_value`

- **定义**：`def test_08_apply_keeps_existing_env_value(self)`
- **定义位置**：`tests/test_core_secrets.py:119`（[查看源码](../../../../tests/test_core_secrets.py#L119)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：08 apply keeps existing env value；调用 apply_secrets_to_env、str、assertEqual
- **主要调用**：`apply_secrets_to_env`、`str`、`assertEqual`、`get`


<a id="fn-10"></a>
### `SecretsCase.test_09_source_labels_have_no_secret`

- **定义**：`def test_09_source_labels_have_no_secret(self)`
- **定义位置**：`tests/test_core_secrets.py:127`（[查看源码](../../../../tests/test_core_secrets.py#L127)）
- **种类与所属**：方法，属于类 `SecretsCase`（[SecretsCase](test_core_secrets.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：09 source labels have no secret；调用 key_source_label、assertNotIn
- **主要调用**：`key_source_label`、`assertNotIn`
