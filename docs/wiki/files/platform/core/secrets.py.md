# `platform/core/secrets.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/core/secrets.py) · 行数 178 · 类 0 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/core/secrets.py`
- **语言/类型**：python
- **行数**：178
- **模块用途**：本机密钥读取（只在内存里注入子进程环境，绝不写文档／日志／命令行参数）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
本机密钥读取（只在内存里注入子进程环境，绝不写文档／日志／命令行参数）。

来源顺序（先命中先用）：
  1. 进程环境变量（名字大小写敏感）；
  2. 专用密钥文件 ~/.config/model-cafe/secrets.env（可用 CAFE_SECRETS_FILE 覆盖），
     每行 NAME=VALUE，支持 export 前缀与引号；建议权限 600；
  3. MiniMax Code 里已经配置好的 provider 密钥：
     ~/.minimax/config.yaml 的 custom_provider.<provider>.options.apiKey
     （只读；当前只映射 DEEPSEEK_API_KEY -> custom_provider.deepseek.options.apiKey）。

MiniMax Code 的配置用零依赖的窄排版解析器读取：只认「缩进 + 键: 值」的映射行，
不依赖 PyYAML，也不会把整份文件读进输出／错误消息。任何函数都不打印密钥值。

只用标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`re`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `__all__` | — | `['SECRET_SOURCES', 'SECRETS_FILE_ENV', 'DEFAULT_SECRETS_FILE', 'MINIMAX_CONFIG_ENV', 'DEF…` | 25 |
| `SECRET_SOURCES` | — | `('env', 'secrets_file', 'minimax_config')` | 38 |
| `SECRETS_FILE_ENV` | — | `'CAFE_SECRETS_FILE'` | 40 |
| `DEFAULT_SECRETS_FILE` | — | `'~/.config/model-cafe/secrets.env'` | 41 |
| `MINIMAX_CONFIG_ENV` | — | `'CAFE_MINIMAX_CONFIG'` | 43 |
| `DEFAULT_MINIMAX_CONFIG` | — | `'~/.minimax/config.yaml'` | 44 |
| `MINIMAX_KEY_PATHS` | — | `{'DEEPSEEK_API_KEY': ('custom_provider', 'deepseek', 'options', 'apiKey')}` | 47 |
| `_ASSIGN_RE` | — | `re.compile('^(?:export\\\\s+)?([A-Za-z_][A-Za-z0-9_]*)\\\\s*=\\\\s*(.*)$')` | 51 |
| `_YAML_KEY_RE` | — | `re.compile('^(\\\\s*)([A-Za-z0-9_.\\\\-]+):(?:\\\\s+(.*))?$')` | 52 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_unquote`

- **定义**：`def _unquote(raw)`
- **定义位置**：`platform/core/secrets.py:55`（[查看源码](../../../../../platform/core/secrets.py#L55)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式 | 变量 text`
- **作用**：内部辅助 unquote（主要调用 `str`、`len`；返回 表达式/变量 text）
- **主要调用**：`str`、`len`


<a id="fn-1"></a>
### `_read_secrets_file`

- **定义**：`def _read_secrets_file(path)`
- **定义位置**：`platform/core/secrets.py:62`（[查看源码](../../../../../platform/core/secrets.py#L62)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict | 变量 out`
- **作用**：读 NAME=VALUE 文件，返回 dict。读不了返回空 dict（不抛错，不打印内容）。
- **主要调用**：`Path`、`splitlines`、`strip`、`startswith`、`match`、`_unquote`、`group`

<details><summary>docstring / 说明原文</summary>

```text
读 NAME=VALUE 文件，返回 dict。读不了返回空 dict（不抛错，不打印内容）。
```
</details>


<a id="fn-2"></a>
### `_yaml_path_value`

- **定义**：`def _yaml_path_value(text, wanted_path)`
- **定义位置**：`platform/core/secrets.py:82`（[查看源码](../../../../../platform/core/secrets.py#L82)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | — | — | 位置参数 | 是 | — |
  | `wanted_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `bool | None`
- **作用**：从简单缩进映射 YAML 文本里取指定路径的标量；找不到返回 None。
- **主要调用**：`tuple`、`str`、`rstrip`、`strip`、`lstrip`、`match`、`len`、`group`、`pop`、`append`、`_unquote`

<details><summary>docstring / 说明原文</summary>

```text
从简单缩进映射 YAML 文本里取指定路径的标量；找不到返回 None。

只用于 MiniMax Code 的 config.yaml（形如 provider.options.apiKey: ...）。
不处理列表项与多行标量；取不到就当没有，不回退猜测。
```
</details>


<a id="fn-3"></a>
### `_read_minimax_key`

- **定义**：`def _read_minimax_key(name, config_path)`
- **定义位置**：`platform/core/secrets.py:112`（[查看源码](../../../../../platform/core/secrets.py#L112)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `config_path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | _yaml_path_value()`
- **作用**：内部辅助 read minimax key（主要调用 `get`、`Path`、`_yaml_path_value`；返回 None/_yaml_path_value()）
- **主要调用**：`get`、`Path`、`_yaml_path_value`


<a id="fn-4"></a>
### `resolve_secret`

- **定义**：`def resolve_secret(name, *, environ = None, secrets_file = None, minimax_config = None)`
- **定义位置**：`platform/core/secrets.py:123`（[查看源码](../../../../../platform/core/secrets.py#L123)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `environ` | — | `None` | 仅关键字参数 | 否 | — |
  | `secrets_file` | — | `None` | 仅关键字参数 | 否 | — |
  | `minimax_config` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：按来源顺序找密钥，返回 (value, source)；找不到返回 (None, None)。
- **主要调用**：`get`、`isinstance`、`strip`、`_read_secrets_file`、`_read_minimax_key`

<details><summary>docstring / 说明原文</summary>

```text
按来源顺序找密钥，返回 (value, source)；找不到返回 (None, None)。

value 只该放进子进程环境或内存里的请求头，绝不写日志／文档／回复／命令行参数。
```
</details>


<a id="fn-5"></a>
### `get_secret`

- **定义**：`def get_secret(name, **kwargs)`
- **定义位置**：`platform/core/secrets.py:149`（[查看源码](../../../../../platform/core/secrets.py#L149)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：只要值（找不到 None）。
- **主要调用**：`resolve_secret`

<details><summary>docstring / 说明原文</summary>

```text
只要值（找不到 None）。
```
</details>


<a id="fn-6"></a>
### `apply_secrets_to_env`

- **定义**：`def apply_secrets_to_env(names, environ = None, **kwargs)`
- **定义位置**：`platform/core/secrets.py:154`（[查看源码](../../../../../platform/core/secrets.py#L154)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `names` | — | — | 位置参数 | 是 | — |
  | `environ` | — | `None` | 位置参数 | 否 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：返回一份新的环境变量副本：已有值不覆盖，缺失的从密钥库补上。
- **主要调用**：`dict`、`isinstance`、`get`、`strip`、`resolve_secret`

<details><summary>docstring / 说明原文</summary>

```text
返回一份新的环境变量副本：已有值不覆盖，缺失的从密钥库补上。

只动副本（dict），不改进程全局 os.environ；不打印值。
```
</details>


<a id="fn-7"></a>
### `key_source_label`

- **定义**：`def key_source_label(source)`
- **定义位置**：`platform/core/secrets.py:172`（[查看源码](../../../../../platform/core/secrets.py#L172)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `source` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `get()`
- **作用**：给日志/证据用的来源标签（不含密钥值）。
- **主要调用**：`get`、`str`

<details><summary>docstring / 说明原文</summary>

```text
给日志/证据用的来源标签（不含密钥值）。
```
</details>
