# `tests/probes/host_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/host_spotcheck.py) · 行数 163 · 类 0 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/host_spotcheck.py`
- **语言/类型**：python
- **行数**：163
- **模块用途**：进程宿主与 JSON-RPC 的独立抽查（不采信子代理自己的测试）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
进程宿主与 JSON-RPC 的独立抽查（不采信子代理自己的测试）。
```
</details>

## 依赖导入

`json`、`os`、`sys`、`tempfile`、`time`、`core.errors`、`host.jsonrpc`、`host.proc`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 9 |
| `HARNESS` | — | `os.path.join(ROOT, 'tests', 'probes', 'host_harness.py')` | 16 |
| `problems` | — | `[]` | 17 |
| `h` | — | `new_host('echo')` | 40 |
| `peer` | — | `Peer(h, request_timeout=10)` | 42 |
| `h` | — | `new_host('die')` | 62 |
| `peer` | — | `Peer(h, request_timeout=5)` | 64 |
| `got` | — | `run_reverse(None)` | 91 |
| `got` | — | `run_reverse(boom_handler)` | 101 |
| `got` | — | `run_reverse(ok_handler)` | 111 |
| `h` | — | `new_host('flood')` | 116 |
| `peer` | — | `Peer(h, request_timeout=20)` | 118 |
| `h` | — | `new_host('grandchild')` | 130 |
| `notes` | — | `[]` | 132 |
| `peer` | — | `Peer(h, on_notification=lambda m, p: notes.append(p), request_timeout=5)` | 133 |
| `gpid` | — | `None` | 135 |
| `info` | — | `h.terminate(grace=2.0)` | 141 |
| `alive` | — | `True` | 144 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `new_host`

- **定义**：`def new_host(mode, **kw)`
- **定义位置**：`tests/probes/host_spotcheck.py:20`（[查看源码](../../../../../tests/probes/host_spotcheck.py#L20)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `mode` | — | — | 位置参数 | 是 | — |
  | `**kw` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `ProcHost()`
- **作用**：函数 new host（主要调用 `mkdtemp`、`ProcHost`、`dict`；返回 ProcHost()）
- **主要调用**：`mkdtemp`、`ProcHost`、`dict`


<a id="fn-1"></a>
### `wait_for`

- **定义**：`def wait_for(pred, timeout = 6.0)`
- **定义位置**：`tests/probes/host_spotcheck.py:25`（[查看源码](../../../../../tests/probes/host_spotcheck.py#L25)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pred` | — | — | 位置参数 | 是 | — |
  | `timeout` | — | `6.0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `bool`
- **作用**：函数 wait for（主要调用 `time`、`pred`、`sleep`；返回 bool）
- **主要调用**：`time`、`pred`、`sleep`


<a id="fn-2"></a>
### `check`

- **定义**：`def check(cond, msg)`
- **定义位置**：`tests/probes/host_spotcheck.py:34`（[查看源码](../../../../../tests/probes/host_spotcheck.py#L34)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cond` | — | — | 位置参数 | 是 | — |
  | `msg` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 check（主要调用 `append`）
- **主要调用**：`append`


<a id="fn-3"></a>
### `run_reverse`

- **定义**：`def run_reverse(on_request)`
- **定义位置**：`tests/probes/host_spotcheck.py:74`（[查看源码](../../../../../tests/probes/host_spotcheck.py#L74)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `on_request` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None | 表达式`
- **作用**：运行 reverse（主要调用 `new_host`、`start`、`Peer`、`wait_for`；返回 None/表达式）
- **主要调用**：`new_host`、`start`、`Peer`、`wait_for`、`close`、`isinstance`


<a id="fn-4"></a>
### `boom_handler`

- **定义**：`def boom_handler(method, params, rid)`
- **定义位置**：`tests/probes/host_spotcheck.py:97`（[查看源码](../../../../../tests/probes/host_spotcheck.py#L97)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `rid` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 boom handler（主要调用 `RuntimeError`）
- **主要调用**：`RuntimeError`
- **可能抛出**：`RuntimeError`


<a id="fn-5"></a>
### `ok_handler`

- **定义**：`def ok_handler(method, params, rid)`
- **定义位置**：`tests/probes/host_spotcheck.py:107`（[查看源码](../../../../../tests/probes/host_spotcheck.py#L107)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `method` | — | — | 位置参数 | 是 | — |
  | `params` | — | — | 位置参数 | 是 | — |
  | `rid` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：函数 ok handler（返回 dict）
