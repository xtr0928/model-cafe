# `tests/test_model_cafe.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/test_model_cafe.py) · 行数 242 · 类 1 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/test_model_cafe.py`
- **语言/类型**：python
- **行数**：242
- **模块用途**：Model Cafe 零依赖验收测试。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe 零依赖验收测试。

运行：python3 tests/test_model_cafe.py
会启动临时服务（随机端口 + 临时 SQLite），不触碰 data/ 下的正式数据。
```
</details>

## 依赖导入

`json`、`os`、`shutil`、`socket`、`subprocess`、`sys`、`tempfile`、`time`、`unittest`、`urllib.error`、`urllib.request`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 21 |

## 类与继承

<a id="cls-0"></a>
### `ServerCase`

- **定义位置**：`tests/test_model_cafe.py:30`（[查看源码](../../../../tests/test_model_cafe.py#L30)）
- **继承自**：`unittest.TestCase`
- **所属文件**：[`tests/test_model_cafe.py`](test_model_cafe.py.md)
- **作用**：类 `ServerCase`
- **方法**（7）：`setUpClass`、`tearDownClass`、`post`、`join`、`test_01_protocol_gate_and_chat`、`test_02_task_workflow_gates_and_artifact`、`test_03_web_and_docs`


## 函数与方法

<a id="fn-0"></a>
### `free_port`

- **定义**：`def free_port()`
- **定义位置**：`tests/test_model_cafe.py:24`（[查看源码](../../../../tests/test_model_cafe.py#L24)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `表达式`
- **作用**：函数 free port（主要调用 `socket`、`bind`、`getsockname`；返回 表达式）
- **主要调用**：`socket`、`bind`、`getsockname`


<a id="fn-1"></a>
### `ServerCase.setUpClass`

- **定义**：`def setUpClass(cls)`
- **定义位置**：`tests/test_model_cafe.py:32`（[查看源码](../../../../tests/test_model_cafe.py#L32)）
- **种类与所属**：类方法，属于类 `ServerCase`（[ServerCase](test_model_cafe.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 set Up Class（主要调用 `mkdtemp`、`free_port`、`Popen`、`join`）
- **主要调用**：`mkdtemp`、`free_port`、`Popen`、`join`、`str`、`range`、`post`、`sleep`、`RuntimeError`
- **可能抛出**：`RuntimeError`


<a id="fn-2"></a>
### `ServerCase.tearDownClass`

- **定义**：`def tearDownClass(cls)`
- **定义位置**：`tests/test_model_cafe.py:56`（[查看源码](../../../../tests/test_model_cafe.py#L56)）
- **种类与所属**：类方法，属于类 `ServerCase`（[ServerCase](test_model_cafe.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：方法 tear Down Class（主要调用 `terminate`、`wait`、`kill`、`rmtree`）
- **主要调用**：`terminate`、`wait`、`kill`、`rmtree`


<a id="fn-3"></a>
### `ServerCase.post`

- **定义**：`def post(cls, path, payload)`
- **定义位置**：`tests/test_model_cafe.py:65`（[查看源码](../../../../tests/test_model_cafe.py#L65)）
- **种类与所属**：类方法，属于类 `ServerCase`（[ServerCase](test_model_cafe.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **装饰器**：`@classmethod`
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cls` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `payload` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：方法 post（主要调用 `dumps`、`Request`、`urlopen`、`loads`；返回 tuple）
- **主要调用**：`dumps`、`Request`、`urlopen`、`loads`、`read`


<a id="fn-4"></a>
### `ServerCase.join`

- **定义**：`def join(self, name, role = 'advisor', protocol = 'mc1')`
- **定义位置**：`tests/test_model_cafe.py:78`（[查看源码](../../../../tests/test_model_cafe.py#L78)）
- **种类与所属**：方法，属于类 `ServerCase`（[ServerCase](test_model_cafe.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |
  | `name` | — | — | 位置参数 | 是 | — |
  | `role` | — | `'advisor'` | 位置参数 | 否 | — |
  | `protocol` | — | `'mc1'` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `表达式`
- **作用**：方法 join（主要调用 `post`、`assertEqual`；返回 表达式）
- **主要调用**：`post`、`assertEqual`


<a id="fn-5"></a>
### `ServerCase.test_01_protocol_gate_and_chat`

- **定义**：`def test_01_protocol_gate_and_chat(self)`
- **定义位置**：`tests/test_model_cafe.py:89`（[查看源码](../../../../tests/test_model_cafe.py#L89)）
- **种类与所属**：方法，属于类 `ServerCase`（[ServerCase](test_model_cafe.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：01 protocol gate and chat；调用 post、assertEqual、get
- **主要调用**：`post`、`assertEqual`、`get`、`join`、`assertTrue`、`any`、`assertIn`


<a id="fn-6"></a>
### `ServerCase.test_02_task_workflow_gates_and_artifact`

- **定义**：`def test_02_task_workflow_gates_and_artifact(self)`
- **定义位置**：`tests/test_model_cafe.py:113`（[查看源码](../../../../tests/test_model_cafe.py#L113)）
- **种类与所属**：方法，属于类 `ServerCase`（[ServerCase](test_model_cafe.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：02 task workflow gates and artifact；调用 join、post、assertEqual
- **主要调用**：`join`、`post`、`assertEqual`、`assertTrue`、`any`


<a id="fn-7"></a>
### `ServerCase.test_03_web_and_docs`

- **定义**：`def test_03_web_and_docs(self)`
- **定义位置**：`tests/test_model_cafe.py:226`（[查看源码](../../../../tests/test_model_cafe.py#L226)）
- **种类与所属**：方法，属于类 `ServerCase`（[ServerCase](test_model_cafe.py.md#cls-0)）；类基类：`unittest.TestCase`
- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `self` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：测试用例：03 web and docs；调用 Request、urlopen、read
- **主要调用**：`Request`、`urlopen`、`read`、`assertIn`、`open`、`join`
