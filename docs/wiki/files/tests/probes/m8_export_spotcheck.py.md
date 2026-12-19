# `tests/probes/m8_export_spotcheck.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m8_export_spotcheck.py) · 行数 267 · 类 0 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m8_export_spotcheck.py`
- **语言/类型**：python
- **行数**：267
- **模块用途**：M8-T1 独立抽查（主会话自写，不看子代理的测试与报告）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M8-T1 独立抽查（主会话自写，不看子代理的测试与报告）。

导出器的事实：
  T 导出结构与清单：能离线校验、哈希对得上、原包不动
  U 脱敏与路径卫生：不许带密钥样式、不许带主机绝对路径
  V 拒绝边界：坏包不导出、非空目录不覆盖、失败不留残骸
  W CLI：export 可用，import 只是骨架但可解析
```
</details>

## 依赖导入

`__future__`、`hashlib`、`json`、`os`、`shutil`、`subprocess`、`sys`、`tempfile`、`pathlib`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent.parent` | 23 |
| `PLATFORM_DIR` | — | `Path(os.environ.get('M8_SPOT_PLATFORM') or ROOT / 'platform')` | 24 |
| `SRC` | — | `ROOT / 'examples' / 'flow-packages' / 'plan-review-fix'` | 41 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m8_export_spotcheck.py:31`（[查看源码](../../../../../tests/probes/m8_export_spotcheck.py#L31)）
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
### `tree_hashes`

- **定义**：`def tree_hashes(root)`
- **定义位置**：`tests/probes/m8_export_spotcheck.py:44`（[查看源码](../../../../../tests/probes/m8_export_spotcheck.py#L44)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `root` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：函数 tree hashes（主要调用 `Path`、`sorted`、`rglob`、`is_file`；返回 变量 out）
- **主要调用**：`Path`、`sorted`、`rglob`、`is_file`、`str`、`relative_to`、`sha256`、`read_bytes`


<a id="fn-2"></a>
### `part_t`

- **定义**：`def part_t()`
- **定义位置**：`tests/probes/m8_export_spotcheck.py:54`（[查看源码](../../../../../tests/probes/m8_export_spotcheck.py#L54)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part t（主要调用 `print`、`Path`、`mkdtemp`、`tree_hashes`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`tree_hashes`、`export_package`、`check`、`is_dir`、`isinstance`、`get`、`validate`、`str`、`getattr`


<a id="fn-3"></a>
### `part_u`

- **定义**：`def part_u()`
- **定义位置**：`tests/probes/m8_export_spotcheck.py:115`（[查看源码](../../../../../tests/probes/m8_export_spotcheck.py#L115)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part u（主要调用 `print`、`Path`、`mkdtemp`、`export_package`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`export_package`、`is_file`、`read_text`、`check`、`copytree`、`sorted`、`write_text`、`type`、`exists`


<a id="fn-4"></a>
### `part_v`

- **定义**：`def part_v()`
- **定义位置**：`tests/probes/m8_export_spotcheck.py:155`（[查看源码](../../../../../tests/probes/m8_export_spotcheck.py#L155)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part v（主要调用 `print`、`Path`、`mkdtemp`、`copytree`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`copytree`、`export_package`、`check`、`exists`、`mkdir`、`loads`、`dumps`、`any`、`iterdir`


<a id="fn-5"></a>
### `part_w`

- **定义**：`def part_w()`
- **定义位置**：`tests/probes/m8_export_spotcheck.py:218`（[查看源码](../../../../../tests/probes/m8_export_spotcheck.py#L218)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `None`
- **作用**：函数 part w（主要调用 `print`、`Path`、`mkdtemp`、`dict`）
- **主要调用**：`print`、`Path`、`mkdtemp`、`dict`、`run`、`str`、`check`、`is_dir`、`rmtree`


<a id="fn-6"></a>
### `guarded`

- **定义**：`def guarded(name, fn)`
- **定义位置**：`tests/probes/m8_export_spotcheck.py:242`（[查看源码](../../../../../tests/probes/m8_export_spotcheck.py#L242)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `name` | — | — | 位置参数 | 是 | — |
  | `fn` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `None`
- **作用**：一段出错也算「不过」：抽查不许因为异常逃逸而崩掉。
- **主要调用**：`fn`、`check`、`type`

<details><summary>docstring / 说明原文</summary>

```text
一段出错也算「不过」：抽查不许因为异常逃逸而崩掉。
```
</details>


<a id="fn-7"></a>
### `main`

- **定义**：`def main()`
- **定义位置**：`tests/probes/m8_export_spotcheck.py:250`（[查看源码](../../../../../tests/probes/m8_export_spotcheck.py#L250)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `guarded`、`print`、`len`；返回 int）
- **主要调用**：`guarded`、`print`、`len`
