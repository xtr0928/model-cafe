# `tests/probes/m6_propose_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m6_propose_spotcheck.py) · 行数 344 · 类 0 · 函数/方法 12

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m6_propose_spotcheck.py`
- **语言/类型**：python
- **行数**：344
- **模块用途**：M6-T2 独立抽查（主会话自写，不看子代理的测试文件与报告）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M6-T2 独立抽查（主会话自写，不看子代理的测试文件与报告）。

核查「助手只提议不批准」这条边界与 MCP 暴露面：
  G MCP 工具清单只在启用时多一个写工具
  H 助手路径：L1 自动放行、L2 停在 proposed、白名单外留痕、禁用不建命令
  I 人类与 CLI 路径没被改坏
  J 事件类型没有跑出既有清单

运行：python3 tests/probes/m6_propose_spotcheck.py
退出码：0 全部成立；1 有事实不成立。
```
</details>

## 依赖导入

`__future__`、`json`、`shutil`、`sys`、`tempfile`、`pathlib`、`os`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 25 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M6_SPOT_PLATFORM') or ROOT / 'platform')` | 27 |
| `problems` | — | `[]` | 33 |
| `count` | — | `0` | 34 |
| `KNOWN_EVENTS` | — | `{'command.proposed', 'command.approved', 'command.executing', 'command.executed', 'comman…` | 48 |
| `REV` | — | `'sha256:unknown'` | 58 |
| `ASSISTANT_CONFIG` | — | `{'enabled': True, 'name': 'platform-helper', 'allow_commands': ['run.validate', 'run.star…` | 60 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:37`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L37)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `cond` | — | — | 位置参数 | 是 | — |
  | `detail` | — | `''` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `print`、`append`）
- **主要调用**：`print`、`append`


<a id="fn-1"></a>
### `new_plane`

- **定义**：`def new_plane(tmp, assistant_config = ASSISTANT_CONFIG)`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:68`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L68)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `tmp` | — | — | 位置参数 | 是 | — |
  | `assistant_config` | — | `ASSISTANT_CONFIG` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 new plane（主要调用 `EventStore`、`str`、`Path`、`ControlPlane`；返回 tuple）
- **主要调用**：`EventStore`、`str`、`Path`、`ControlPlane`


<a id="fn-2"></a>
### `events_of`

- **定义**：`def events_of(store)`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:77`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L77)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `read()`
- **作用**：函数 events of（主要调用 `read`；返回 read()）
- **主要调用**：`read`


<a id="fn-3"></a>
### `part_g`

- **定义**：`def part_g()`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:81`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L81)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part g（主要调用 `print`、`all_tools`、`check`、`len`）
- **主要调用**：`print`、`all_tools`、`check`、`len`、`find_tool`、`call_tool`、`object`、`dumps`、`get`、`mkdtemp`、`EventStore`、`str`


<a id="fn-4"></a>
### `part_h`

- **定义**：`def part_h()`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:126`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L126)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part h（主要调用 `print`、`mkdtemp`、`new_plane`、`propose_platform_command`）
- **主要调用**：`print`、`mkdtemp`、`new_plane`、`propose_platform_command`、`str`、`Path`、`check`、`get`、`set`、`sorted`、`hasattr`、`CommandStore`


<a id="fn-5"></a>
### `as_json`

- **定义**：`def as_json(value)`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:234`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L234)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 value | loads()`
- **作用**：投影里的 JSON 列可能已解成对象，也可能还是字符串。
- **主要调用**：`isinstance`、`loads`

<details><summary>docstring / 说明原文</summary>

```text
投影里的 JSON 列可能已解成对象，也可能还是字符串。
```
</details>


<a id="fn-6"></a>
### `CommandStoreGet`

- **定义**：`def CommandStoreGet(store, command_id)`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:241`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L241)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |
  | `command_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `CommandStore()`
- **作用**：函数 Command Store Get（主要调用 `CommandStore`；返回 CommandStore()）
- **主要调用**：`CommandStore`


<a id="fn-7"></a>
### `CommandRows`

- **定义**：`def CommandRows(store)`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:246`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L246)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `store` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list/生成器 | list`
- **作用**：函数 Command Rows（主要调用 `transaction`、`execute`；返回 list/生成器/list）
- **主要调用**：`transaction`、`execute`


<a id="fn-8"></a>
### `list_approvals`

- **定义**：`def list_approvals(data_dir)`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:257`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L257)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `data_dir` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `list | list/生成器`
- **作用**：直接读库里的审批表：不依赖控制面内部的读取方法名。
- **主要调用**：`Path`、`is_file`、`connect`、`str`、`execute`、`close`

<details><summary>docstring / 说明原文</summary>

```text
直接读库里的审批表：不依赖控制面内部的读取方法名。
```
</details>


<a id="fn-9"></a>
### `part_i`

- **定义**：`def part_i()`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:275`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L275)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part i（主要调用 `print`、`mkdtemp`、`new_plane`、`propose`）
- **主要调用**：`print`、`mkdtemp`、`new_plane`、`propose`、`CommandStore`、`check`、`get`、`as_json`、`close`、`rmtree`


<a id="fn-10"></a>
### `part_j`

- **定义**：`def part_j()`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:304`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L304)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part j（主要调用 `print`、`mkdtemp`、`new_plane`、`propose_platform_command`）
- **主要调用**：`print`、`mkdtemp`、`new_plane`、`propose_platform_command`、`sorted`、`events_of`、`check`、`dumps`、`to_dict`、`close`、`rmtree`


<a id="fn-11"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m6_propose_spotcheck.py:327`（[查看源码](../../../../../tests/probes/m6_propose_spotcheck.py#L327)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `part_g`、`part_h`、`part_i`、`part_j`；返回 int）
- **主要调用**：`part_g`、`part_h`、`part_i`、`part_j`、`print`、`len`
