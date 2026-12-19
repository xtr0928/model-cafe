# `tests/probes/m5_service_mutation.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m5_service_mutation.py) · 行数 131 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m5_service_mutation.py`
- **语言/类型**：python
- **行数**：131
- **模块用途**：M5-T3 变异测试：确认 tests/probes/m5_service_spotcheck.py 咬得住实现。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M5-T3 变异测试：确认 tests/probes/m5_service_spotcheck.py 咬得住实现。

每种变异独立一个进程：备份 -> 写变异 -> 跑抽查 -> 还原 -> 核对 sha256。
判定「抓住」：抽查退出码非 0 且 stdout 里有「不过」行（未捕获异常直接崩掉不算）。
运行：python3 tests/probes/m5_service_mutation.py
退出码：0 全部抓住且全部还原；1 有漏网、锚点不唯一或没还原干净。
```
</details>

## 依赖导入

`hashlib`、`io`、`os`、`shutil`、`subprocess`、`sys`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 18 |
| `SPOT` | — | `os.path.join(ROOT, 'tests', 'probes', 'm5_service_spotcheck.py')` | 19 |
| `SVC` | — | `os.path.join(ROOT, 'platform', 'control', 'service.py')` | 21 |
| `EXE` | — | `os.path.join(ROOT, 'platform', 'control', 'executors.py')` | 22 |
| `RUN` | — | `os.path.join(ROOT, 'platform', 'runner', 'runner.py')` | 23 |
| `MUTATIONS` | — | `[('M01 关掉 L2 审批检查', SVC, '        if not dry_run and risk == "L2":', '        if False:')…` | 25 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `sha256`

- **定义**：`def sha256(path)`
- **定义位置**：`tests/probes/m5_service_mutation.py:71`（[查看源码](../../../../../tests/probes/m5_service_mutation.py#L71)）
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
- **定义位置**：`tests/probes/m5_service_mutation.py:79`（[查看源码](../../../../../tests/probes/m5_service_mutation.py#L79)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `open`、`count`、`print`、`len`；返回 int）
- **主要调用**：`open`、`count`、`print`、`len`、`setdefault`、`sha256`、`copyfile`、`replace`、`run`、`remove`、`strip`、`bool`
