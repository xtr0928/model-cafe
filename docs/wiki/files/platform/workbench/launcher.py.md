# `platform/workbench/launcher.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/workbench/launcher.py) · 行数 170 · 类 0 · 函数/方法 7

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/workbench/launcher.py`
- **语言/类型**：python
- **行数**：170
- **模块用途**：Model Cafe 双击启动器共用逻辑（.command 与 Model Cafe.app 共用同一段实现）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe 双击启动器共用逻辑（.command 与 Model Cafe.app 共用同一段实现）。

行为：
- 61903 已有本服务在监听 → 直接用浏览器打开已有地址，不重复启动；
- 否则启动 workbench.py（127.0.0.1:61903），健康检查通过后打开浏览器；
- 服务退出时打印明确提示，等待用户按键再关闭终端窗口。
```
</details>

## 依赖导入

`__future__`、`json`、`os`、`subprocess`、`sys`、`time`、`urllib.request`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `HOST` | — | `'127.0.0.1'` | 21 |
| `PORT` | — | `61903` | 22 |
| `SERVICE` | — | `'model-cafe-workbench'` | 23 |
| `PRODUCT` | — | `'Model Cafe · Workbench'` | 24 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_url`

- **定义**：`def _url(port: int = PORT) -> str`
- **定义位置**：`platform/workbench/launcher.py:27`（[查看源码](../../../../../platform/workbench/launcher.py#L27)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `port` | `int` | `PORT` | 位置参数 | 否 | — |

- **输出类型**：标注 `str`；静态推断 `表达式`
- **作用**：内部辅助 url（返回 表达式）


<a id="fn-1"></a>
### `_health_ok`

- **定义**：`def _health_ok(port: int = PORT) -> bool`
- **定义位置**：`platform/workbench/launcher.py:31`（[查看源码](../../../../../platform/workbench/launcher.py#L31)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `port` | `int` | `PORT` | 位置参数 | 否 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：本服务是否已在监听（/api/health 返回预期 service）。
- **主要调用**：`urlopen`、`loads`、`read`、`bool`、`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
本服务是否已在监听（/api/health 返回预期 service）。
```
</details>


<a id="fn-2"></a>
### `_port_taken`

- **定义**：`def _port_taken(port: int = PORT) -> bool`
- **定义位置**：`platform/workbench/launcher.py:41`（[查看源码](../../../../../platform/workbench/launcher.py#L41)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `port` | `int` | `PORT` | 位置参数 | 否 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：端口是否被任意进程占用（TCP 可连接）。
- **主要调用**：`create_connection`

<details><summary>docstring / 说明原文</summary>

```text
端口是否被任意进程占用（TCP 可连接）。
```
</details>


<a id="fn-3"></a>
### `_open_browser`

- **定义**：`def _open_browser(url: str) -> None`
- **定义位置**：`platform/workbench/launcher.py:51`（[查看源码](../../../../../platform/workbench/launcher.py#L51)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `url` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 open browser（主要调用 `Popen`、`open`）
- **主要调用**：`Popen`、`open`


<a id="fn-4"></a>
### `_pause`

- **定义**：`def _pause(message: str) -> None`
- **定义位置**：`platform/workbench/launcher.py:62`（[查看源码](../../../../../platform/workbench/launcher.py#L62)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：内部辅助 pause（主要调用 `print`、`isatty`、`input`）
- **主要调用**：`print`、`isatty`、`input`


<a id="fn-5"></a>
### `_alert`

- **定义**：`def _alert(message: str) -> None`
- **定义位置**：`platform/workbench/launcher.py:71`（[查看源码](../../../../../platform/workbench/launcher.py#L71)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `None`；静态推断 `None`
- **作用**：弹窗提示（macOS）；失败时忽略，调用方仍会打印。
- **主要调用**：`run`

<details><summary>docstring / 说明原文</summary>

```text
弹窗提示（macOS）；失败时忽略，调用方仍会打印。
```
</details>


<a id="fn-6"></a>
### `main`

- **定义**：`def main(argv = None) -> int`
- **定义位置**：`platform/workbench/launcher.py:86`（[查看源码](../../../../../platform/workbench/launcher.py#L86)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：标注 `int`；静态推断 `int`
- **作用**：函数 main（主要调用 `list`、`Path`、`index`、`len`；返回 int）
- **主要调用**：`list`、`Path`、`index`、`len`、`_pause`、`split`、`_url`、`_health_ok`、`print`、`_open_browser`、`_port_taken`、`_alert`
