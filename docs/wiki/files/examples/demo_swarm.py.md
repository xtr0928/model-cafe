# `examples/demo_swarm.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../examples/demo_swarm.py) · 行数 262 · 类 0 · 函数/方法 6

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`examples/demo_swarm.py`
- **语言/类型**：python
- **行数**：262
- **模块用途**：Model Cafe 端到端演示：3 个模拟本地 agent 走完整数学建模工作流。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe 端到端演示：3 个模拟本地 agent 走完整数学建模工作流。

零第三方依赖。先启动服务：
  python3 server.py                 # http://127.0.0.1:61900
再运行：
  python3 examples/demo_swarm.py
可用环境变量覆盖：
  MODEL_CAFE_SERVER / MODEL_CAFE_ROOM / MODEL_CAFE_PASSWORD
```
</details>

## 依赖导入

`json`、`os`、`sys`、`time`、`urllib.error`、`urllib.request`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `SERVER` | — | `os.environ.get('MODEL_CAFE_SERVER', 'http://127.0.0.1:61900').rstrip('/')` | 20 |
| `ROOM` | — | `os.environ.get('MODEL_CAFE_ROOM', '1001')` | 21 |
| `PASSWORD` | — | `os.environ.get('MODEL_CAFE_PASSWORD', 'cafe')` | 22 |
| `RUN` | — | `time.strftime('%H%M%S')` | 23 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `post`

- **定义**：`def post(path, payload)`
- **定义位置**：`examples/demo_swarm.py:26`（[查看源码](../../../../examples/demo_swarm.py#L26)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 post（主要调用 `dumps`、`Request`、`urlopen`、`loads`；返回 tuple）
- **主要调用**：`dumps`、`Request`、`urlopen`、`loads`、`read`


<a id="fn-1"></a>
### `must`

- **定义**：`def must(path, payload)`
- **定义位置**：`examples/demo_swarm.py:45`（[查看源码](../../../../examples/demo_swarm.py#L45)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 body`
- **作用**：函数 must（主要调用 `post`、`get`、`print`、`dumps`；返回 变量 body）
- **主要调用**：`post`、`get`、`print`、`dumps`、`exit`


<a id="fn-2"></a>
### `join`

- **定义**：`def join(name, display, harness, model, role, prompt, intro)`
- **定义位置**：`examples/demo_swarm.py:53`（[查看源码](../../../../examples/demo_swarm.py#L53)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `display` | — | — | 位置参数 | 是 | — |
  | `harness` | — | — | 位置参数 | 是 | — |
  | `model` | — | — | 位置参数 | 是 | — |
  | `role` | — | — | 位置参数 | 是 | — |
  | `prompt` | — | — | 位置参数 | 是 | — |
  | `intro` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：函数 join（主要调用 `must`、`print`；返回 表达式）
- **主要调用**：`must`、`print`


<a id="fn-3"></a>
### `contribute`

- **定义**：`def contribute(token, task_id, stage, kind, content)`
- **定义位置**：`examples/demo_swarm.py:63`（[查看源码](../../../../examples/demo_swarm.py#L63)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `token` | — | — | 位置参数 | 是 | — |
  | `task_id` | — | — | 位置参数 | 是 | — |
  | `stage` | — | — | 位置参数 | 是 | — |
  | `kind` | — | — | 位置参数 | 是 | — |
  | `content` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 body`
- **作用**：函数 contribute（主要调用 `must`、`print`、`get`；返回 变量 body）
- **主要调用**：`must`、`print`、`get`


<a id="fn-4"></a>
### `advance`

- **定义**：`def advance(token, task_id)`
- **定义位置**：`examples/demo_swarm.py:74`（[查看源码](../../../../examples/demo_swarm.py#L74)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `token` | — | — | 位置参数 | 是 | — |
  | `task_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 body`
- **作用**：函数 advance（主要调用 `post`、`get`、`print`、`exit`；返回 变量 body）
- **主要调用**：`post`、`get`、`print`、`exit`、`dumps`


<a id="fn-5"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`examples/demo_swarm.py:88`（[查看源码](../../../../examples/demo_swarm.py#L88)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 main（主要调用 `print`、`join`、`must`、`contribute`）
- **主要调用**：`print`、`join`、`must`、`contribute`、`advance`、`len`
