# `tests/probes/m4_selfcheck_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m4_selfcheck_mutation.py) · 行数 135 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m4_selfcheck_mutation.py`
- **语言/类型**：python
- **行数**：135
- **模块用途**：M4 独立核查的变异测试：确认 tests/probes/m4_selfcheck_verify.py 咬得住真实证据。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M4 独立核查的变异测试：确认 tests/probes/m4_selfcheck_verify.py 咬得住真实证据。

每种变异独立一个进程，并且**只改数据副本**：把 selfcheck-data 拷到临时目录，
在副本的事件库里做手脚，临时把 selfcheck.json 的 data_root 指到副本，跑核查，
再把 selfcheck.json 原样还原并核对 sha256。真实证据一个字节都不动。

判定「抓住」：核查退出码非 0 且 stdout 里有以「不过」开头的行。
运行：python3 tests/probes/m4_selfcheck_mutation.py
退出码：0 全部抓住且报告已还原；1 有漏网或没还原干净。
```
</details>

## 依赖导入

`hashlib`、`io`、`json`、`os`、`shutil`、`sqlite3`、`subprocess`、`sys`、`tempfile`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 24 |
| `VERIFY` | — | `os.path.join(ROOT, 'tests', 'probes', 'm4_selfcheck_verify.py')` | 25 |
| `LOG_DIR` | — | `os.path.join(ROOT, 'tests', 'probes', 'logs', 'm4')` | 26 |
| `REPORT` | — | `os.path.join(LOG_DIR, 'selfcheck.json')` | 27 |
| `SRC_DATA` | — | `os.path.join(LOG_DIR, 'selfcheck-data')` | 28 |
| `MUTATIONS` | — | `[('M01 删掉所有 permission.denied（写请求其实没被拒）', ["DELETE FROM events WHERE type = 'permission.d…` | 31 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `sha256`

- **定义**：`def sha256(path)`
- **定义位置**：`tests/probes/m4_selfcheck_mutation.py:65`（[查看源码](../../../../../tests/probes/m4_selfcheck_mutation.py#L65)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `hexdigest()`
- **作用**：函数 sha256（主要调用 `sha256`、`open`、`iter`、`update`；返回 hexdigest()）
- **主要调用**：`sha256`、`open`、`iter`、`update`、`hexdigest`


<a id="fn-1"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m4_selfcheck_mutation.py:73`（[查看源码](../../../../../tests/probes/m4_selfcheck_mutation.py#L73)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `isdir`、`isfile`、`print`、`sha256`；返回 int）
- **主要调用**：`isdir`、`isfile`、`print`、`sha256`、`mkdtemp`、`join`、`copytree`、`copyfile`、`connect`、`execute`、`commit`、`close`
