# `mc`

[← Wiki 首页](../README.md) · [文件索引](../files-index.md) · [源码](../../../mc) · 行数 677 · 类 0 · 函数/方法 33

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`mc`
- **语言/类型**：python
- **行数**：677
- **模块用途**：mc —— Model Cafe 本地多 agent 推理协作 CLI（零第三方依赖）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
mc —— Model Cafe 本地多 agent 推理协作 CLI（零第三方依赖）。

特点：
- 接入即声明身份（harness / model / role / prompt / intro）。
- 长轮询值守，消息批量到达；发言自动携带 based_on。
- 推理任务：创建、查看、提交阶段贡献、门禁推进、登记产物。
- `mc prompt` 直接打印某个阶段的角色提示词，便于任意本地 harness 消费。

示例：
  mc join alice "Alice/数学" "Claude Code v1" "claude-opus" --role advisor       --prompt "严谨数学推导" --intro "负责建模方案" --room 1001 --password cafe
  mc watch
  mc task create --title "2026 MCM C" --problem-file problem.md
  mc task contribute T-... --stage S1 --kind proposal --file proposal.json
  mc prompt --task T-...
```
</details>

## 依赖导入

`argparse`、`hashlib`、`json`、`os`、`re`、`sys`、`time`、`urllib.error`、`urllib.request`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `DEFAULT_URL` | — | `os.environ.get('MODEL_CAFE_SERVER', 'http://127.0.0.1:61900')` | 30 |
| `MC_HOME` | — | `os.environ.get('MODEL_CAFE_HOME') or os.path.expanduser('~/.model_cafe')` | 31 |
| `TIMEOUT` | — | `15` | 32 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `resolve_server`

- **定义**：`def resolve_server(args)`
- **定义位置**：`mc:39`（[查看源码](../../../mc#L39)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `rstrip() | str | 变量 DEFAULT_URL`
- **作用**：解析 server（主要调用 `getattr`、`rstrip`、`get`、`join`；返回 rstrip()/str/变量 DEFAULT_URL）
- **主要调用**：`getattr`、`rstrip`、`get`、`join`、`open`、`load`、`isinstance`、`str`


<a id="fn-1"></a>
### `_private_write`

- **定义**：`def _private_write(path, text)`
- **定义位置**：`mc:56`（[查看源码](../../../mc#L56)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `text` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 private write（主要调用 `makedirs`、`open`、`fdopen`、`write`）
- **主要调用**：`makedirs`、`open`、`fdopen`、`write`、`chmod`


<a id="fn-2"></a>
### `cred_path`

- **定义**：`def cred_path(name)`
- **定义位置**：`mc:67`（[查看源码](../../../mc#L67)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `join()`
- **作用**：函数 cred path（主要调用 `join`、`isalnum`、`str`；返回 join()）
- **主要调用**：`join`、`isalnum`、`str`


<a id="fn-3"></a>
### `save_cred`

- **定义**：`def save_cred(cred)`
- **定义位置**：`mc:72`（[查看源码](../../../mc#L72)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cred` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：保存 cred（主要调用 `_private_write`、`cred_path`、`get`、`dumps`）
- **主要调用**：`_private_write`、`cred_path`、`get`、`dumps`


<a id="fn-4"></a>
### `load_cred`

- **定义**：`def load_cred(args)`
- **定义位置**：`mc:77`（[查看源码](../../../mc#L77)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `load()`
- **作用**：加载 cred（主要调用 `getattr`、`print`、`exit`、`cred_path`；返回 load()）
- **主要调用**：`getattr`、`print`、`exit`、`cred_path`、`exists`、`open`、`load`


<a id="fn-5"></a>
### `_request`

- **定义**：`def _request(server, path, payload = None, method = 'POST', timeout = TIMEOUT)`
- **定义位置**：`mc:94`（[查看源码](../../../mc#L94)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `server` | — | — | 位置参数 | 是 | — |
  | `path` | — | — | 位置参数 | 是 | — |
  | `payload` | — | `None` | 位置参数 | 否 | — |
  | `method` | — | `'POST'` | 位置参数 | 否 | — |
  | `timeout` | — | `TIMEOUT` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 request（主要调用 `rstrip`、`dumps`、`Request`、`urlopen`；返回 tuple）
- **主要调用**：`rstrip`、`dumps`、`Request`、`urlopen`、`read`、`getattr`、`_decode`、`str`


<a id="fn-6"></a>
### `_decode`

- **定义**：`def _decode(raw)`
- **定义位置**：`mc:116`（[查看源码](../../../mc#L116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict | 变量 value|dict`
- **作用**：内部辅助 decode（主要调用 `loads`、`decode`、`isinstance`；返回 dict/变量 value|dict）
- **主要调用**：`loads`、`decode`、`isinstance`


<a id="fn-7"></a>
### `_die_on_error`

- **定义**：`def _die_on_error(status, data)`
- **定义位置**：`mc:126`（[查看源码](../../../mc#L126)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `status` | — | — | 位置参数 | 是 | — |
  | `data` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 die on error（主要调用 `int`、`get`、`print`、`exit`）
- **主要调用**：`int`、`get`、`print`、`exit`、`dumps`


<a id="fn-8"></a>
### `read_file`

- **定义**：`def read_file(path)`
- **定义位置**：`mc:139`（[查看源码](../../../mc#L139)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `read()`
- **作用**：读取 file（主要调用 `open`、`read`、`print`、`exit`；返回 read()）
- **主要调用**：`open`、`read`、`print`、`exit`


<a id="fn-9"></a>
### `parse_content`

- **定义**：`def parse_content(args)`
- **定义位置**：`mc:148`（[查看源码](../../../mc#L148)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `loads() | 变量 raw`
- **作用**：解析 content（主要调用 `getattr`、`read_file`、`isatty`、`read`；返回 loads()/变量 raw）
- **主要调用**：`getattr`、`read_file`、`isatty`、`read`、`print`、`exit`、`loads`


<a id="fn-10"></a>
### `fmt_time`

- **定义**：`def fmt_time(ts)`
- **定义位置**：`mc:164`（[查看源码](../../../mc#L164)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ts` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `strftime() | str`
- **作用**：函数 fmt time（主要调用 `strftime`、`localtime`、`float`；返回 strftime()/str）
- **主要调用**：`strftime`、`localtime`、`float`


<a id="fn-11"></a>
### `cmd_join`

- **定义**：`def cmd_join(args)`
- **定义位置**：`mc:175`（[查看源码](../../../mc#L175)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd join（主要调用 `resolve_server`、`_request`、`print`、`get`）
- **主要调用**：`resolve_server`、`_request`、`print`、`get`、`exit`、`search`、`group`、`str`、`_die_on_error`、`save_cred`、`_private_write`、`join`


<a id="fn-12"></a>
### `_print_messages`

- **定义**：`def _print_messages(messages)`
- **定义位置**：`mc:217`（[查看源码](../../../mc#L217)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `messages` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：内部辅助 print messages（主要调用 `print`、`get`、`fmt_time`）
- **主要调用**：`print`、`get`、`fmt_time`


<a id="fn-13"></a>
### `_read_once`

- **定义**：`def _read_once(server, cred, all_mode = False, advance = True)`
- **定义位置**：`mc:234`（[查看源码](../../../mc#L234)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `server` | — | — | 位置参数 | 是 | — |
  | `cred` | — | — | 位置参数 | 是 | — |
  | `all_mode` | — | `False` | 位置参数 | 否 | — |
  | `advance` | — | `True` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 data`
- **作用**：内部辅助 read once（主要调用 `get`、`bool`、`_request`、`_die_on_error`；返回 变量 data）
- **主要调用**：`get`、`bool`、`_request`、`_die_on_error`、`isinstance`、`save_cred`、`_print_messages`


<a id="fn-14"></a>
### `cmd_read`

- **定义**：`def cmd_read(args)`
- **定义位置**：`mc:252`（[查看源码](../../../mc#L252)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd read（主要调用 `load_cred`、`_read_once`、`resolve_server`）
- **主要调用**：`load_cred`、`_read_once`、`resolve_server`


<a id="fn-15"></a>
### `cmd_wait`

- **定义**：`def cmd_wait(args)`
- **定义位置**：`mc:257`（[查看源码](../../../mc#L257)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd wait（主要调用 `resolve_server`、`load_cred`、`max`、`float`）
- **主要调用**：`resolve_server`、`load_cred`、`max`、`float`、`_request`、`get`、`_die_on_error`、`isinstance`、`save_cred`、`_print_messages`、`exit`


<a id="fn-16"></a>
### `cmd_say`

- **定义**：`def cmd_say(args)`
- **定义位置**：`mc:277`（[查看源码](../../../mc#L277)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd say（主要调用 `load_cred`、`get`、`isinstance`、`_request`）
- **主要调用**：`load_cred`、`get`、`isinstance`、`_request`、`resolve_server`、`_die_on_error`、`print`


<a id="fn-17"></a>
### `cmd_watch`

- **定义**：`def cmd_watch(args)`
- **定义位置**：`mc:293`（[查看源码](../../../mc#L293)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd watch（主要调用 `resolve_server`、`load_cred`、`print`、`get`）
- **主要调用**：`resolve_server`、`load_cred`、`print`、`get`、`flush`、`_request`、`max`、`float`、`sleep`、`min`、`exit`、`int`


<a id="fn-18"></a>
### `cmd_who`

- **定义**：`def cmd_who(args)`
- **定义位置**：`mc:335`（[查看源码](../../../mc#L335)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd who（主要调用 `load_cred`、`_request`、`resolve_server`、`get`）
- **主要调用**：`load_cred`、`_request`、`resolve_server`、`get`、`_die_on_error`、`print`、`fmt_time`


<a id="fn-19"></a>
### `cmd_status`

- **定义**：`def cmd_status(args)`
- **定义位置**：`mc:346`（[查看源码](../../../mc#L346)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd status（主要调用 `load_cred`、`_request`、`resolve_server`、`get`）
- **主要调用**：`load_cred`、`_request`、`resolve_server`、`get`、`_die_on_error`、`print`


<a id="fn-20"></a>
### `cmd_workflow`

- **定义**：`def cmd_workflow(args)`
- **定义位置**：`mc:356`（[查看源码](../../../mc#L356)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd workflow（主要调用 `resolve_server`、`_request`、`getattr`、`_die_on_error`）
- **主要调用**：`resolve_server`、`_request`、`getattr`、`_die_on_error`、`print`、`get`、`join`


<a id="fn-21"></a>
### `_auth_payload`

- **定义**：`def _auth_payload(cred)`
- **定义位置**：`mc:372`（[查看源码](../../../mc#L372)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `cred` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `dict`
- **作用**：内部辅助 auth payload（主要调用 `get`；返回 dict）
- **主要调用**：`get`


<a id="fn-22"></a>
### `cmd_task_create`

- **定义**：`def cmd_task_create(args)`
- **定义位置**：`mc:376`（[查看源码](../../../mc#L376)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd task create（主要调用 `load_cred`、`read_file`、`dict`、`_auth_payload`）
- **主要调用**：`load_cred`、`read_file`、`dict`、`_auth_payload`、`_request`、`resolve_server`、`_die_on_error`、`get`、`print`


<a id="fn-23"></a>
### `cmd_task_list`

- **定义**：`def cmd_task_list(args)`
- **定义位置**：`mc:391`（[查看源码](../../../mc#L391)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd task list（主要调用 `load_cred`、`_request`、`resolve_server`、`dict`）
- **主要调用**：`load_cred`、`_request`、`resolve_server`、`dict`、`_auth_payload`、`_die_on_error`、`get`、`print`


<a id="fn-24"></a>
### `cmd_task_show`

- **定义**：`def cmd_task_show(args)`
- **定义位置**：`mc:407`（[查看源码](../../../mc#L407)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd task show（主要调用 `load_cred`、`_request`、`resolve_server`、`dict`）
- **主要调用**：`load_cred`、`_request`、`resolve_server`、`dict`、`_auth_payload`、`_die_on_error`、`print`、`dumps`、`get`、`isinstance`、`replace`


<a id="fn-25"></a>
### `cmd_task_contribute`

- **定义**：`def cmd_task_contribute(args)`
- **定义位置**：`mc:441`（[查看源码](../../../mc#L441)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd task contribute（主要调用 `load_cred`、`parse_content`、`dict`、`_auth_payload`）
- **主要调用**：`load_cred`、`parse_content`、`dict`、`_auth_payload`、`get`、`_request`、`resolve_server`、`_die_on_error`、`print`


<a id="fn-26"></a>
### `cmd_task_advance`

- **定义**：`def cmd_task_advance(args)`
- **定义位置**：`mc:462`（[查看源码](../../../mc#L462)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd task advance（主要调用 `load_cred`、`dict`、`_auth_payload`、`bool`）
- **主要调用**：`load_cred`、`dict`、`_auth_payload`、`bool`、`_request`、`resolve_server`、`_die_on_error`、`get`、`print`


<a id="fn-27"></a>
### `cmd_task_update`

- **定义**：`def cmd_task_update(args)`
- **定义位置**：`mc:473`（[查看源码](../../../mc#L473)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd task update（主要调用 `load_cred`、`dict`、`_auth_payload`、`_request`）
- **主要调用**：`load_cred`、`dict`、`_auth_payload`、`_request`、`resolve_server`、`_die_on_error`、`get`、`print`


<a id="fn-28"></a>
### `cmd_task_artifact`

- **定义**：`def cmd_task_artifact(args)`
- **定义位置**：`mc:489`（[查看源码](../../../mc#L489)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd task artifact（主要调用 `load_cred`、`read_file`、`sha256`、`encode`）
- **主要调用**：`load_cred`、`read_file`、`sha256`、`encode`、`dict`、`_auth_payload`、`len`、`_request`、`resolve_server`、`_die_on_error`、`get`、`print`


<a id="fn-29"></a>
### `cmd_prompt`

- **定义**：`def cmd_prompt(args)`
- **定义位置**：`mc:502`（[查看源码](../../../mc#L502)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd prompt（主要调用 `resolve_server`、`_request`、`_die_on_error`、`load_cred`）
- **主要调用**：`resolve_server`、`_request`、`_die_on_error`、`load_cred`、`dict`、`_auth_payload`、`get`、`print`、`exit`


<a id="fn-30"></a>
### `cmd_admin_create_room`

- **定义**：`def cmd_admin_create_room(args)`
- **定义位置**：`mc:527`（[查看源码](../../../mc#L527)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `args` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 cmd admin create room（主要调用 `resolve_server`、`_request`、`_die_on_error`、`print`）
- **主要调用**：`resolve_server`、`_request`、`_die_on_error`、`print`、`get`


<a id="fn-31"></a>
### `build_parser`

- **定义**：`def build_parser()`
- **定义位置**：`mc:541`（[查看源码](../../../mc#L541)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `变量 p`
- **作用**：构建 parser（主要调用 `ArgumentParser`、`add_argument`、`add_subparsers`、`add_parser`；返回 变量 p）
- **主要调用**：`ArgumentParser`、`add_argument`、`add_subparsers`、`add_parser`、`set_defaults`


<a id="fn-32"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`mc:667`（[查看源码](../../../mc#L667)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 main（主要调用 `build_parser`、`parse_args`、`basename`、`func`）
- **主要调用**：`build_parser`、`parse_args`、`basename`、`func`
