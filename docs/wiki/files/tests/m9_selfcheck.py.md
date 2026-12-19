# `tests/m9_selfcheck.py`

[← Wiki 首页](../../README.md) · [文件索引](../../files-index.md) · [源码](../../../../tests/m9_selfcheck.py) · 行数 379 · 类 0 · 函数/方法 11

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/m9_selfcheck.py`
- **语言/类型**：python
- **行数**：379
- **模块用途**：M9 自验（契约六步）。运行：python3 tests/m9_selfcheck.py [--clean]

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M9 自验（契约六步）。运行：python3 tests/m9_selfcheck.py [--clean]

数据写 tests/probes/logs/m9/data/（只有 --clean 才清空）；报告写
tests/probes/logs/m9/selfcheck.json。不碰 m2..m8 的证据目录。
跑不了的真实 harness 步骤如实写「未验证」+ 原因，步骤算失败、自验非零退出。
```
</details>

## 依赖导入

`__future__`、`argparse`、`json`、`os`、`re`、`shutil`、`subprocess`、`sys`、`time`、`pathlib`、`glob`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `Path(__file__).resolve().parent.parent` | 21 |
| `PLATFORM_DIR` | — | `ROOT / 'platform'` | 22 |
| `LOG_ROOT` | — | `ROOT / 'tests' / 'probes' / 'logs' / 'm9'` | 26 |
| `REPORT_PATH` | — | `LOG_ROOT / 'selfcheck.json'` | 27 |
| `DATA_ROOT` | — | `LOG_ROOT / 'data'` | 28 |
| `SECRET_PATTERNS` | — | `(re.compile('sk-[A-Za-z0-9_\\\\-]{8,}'), re.compile('(?i)\\\\bBearer\\\\s+[A-Za-z0-9\\\\-._~+/]{8…` | 30 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `sha256`

- **定义**：`def sha256(path)`
- **定义位置**：`tests/m9_selfcheck.py:37`（[查看源码](../../../../tests/m9_selfcheck.py#L37)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `sha256()`
- **作用**：函数 sha256（主要调用 `sha256`、`Path`；返回 sha256()）
- **主要调用**：`sha256`、`Path`


<a id="fn-1"></a>
### `fresh`

- **定义**：`def fresh(step)`
- **定义位置**：`tests/m9_selfcheck.py:42`（[查看源码](../../../../tests/m9_selfcheck.py#L42)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `step` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 d`
- **作用**：函数 fresh（主要调用 `exists`、`rmtree`、`mkdir`；返回 变量 d）
- **主要调用**：`exists`、`rmtree`、`mkdir`


<a id="fn-2"></a>
### `step1_zcode`

- **定义**：`def step1_zcode()`
- **定义位置**：`tests/m9_selfcheck.py:50`（[查看源码](../../../../tests/m9_selfcheck.py#L50)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：ZCode：用有额度的 GLM-5.3-Flash 真跑一轮（切模型 → 提示 → 提交产物）。
- **主要调用**：`is_file`、`sha256`、`run`、`str`、`loads`、`read_text`、`get`、`any`、`isinstance`、`startswith`、`update`、`bool`

<details><summary>docstring / 说明原文</summary>

```text
ZCode：用有额度的 GLM-5.3-Flash 真跑一轮（切模型 → 提示 → 提交产物）。
```
</details>


<a id="fn-3"></a>
### `_expected_probe_sha`

- **定义**：`def _expected_probe_sha()`
- **定义位置**：`tests/m9_selfcheck.py:82`（[查看源码](../../../../tests/m9_selfcheck.py#L82)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `set`
- **作用**：探针输入的 sha256 集合：原样正文，或去掉末尾换行后的正文。
- **主要调用**：`sha256`、`encode`、`rstrip`

<details><summary>docstring / 说明原文</summary>

```text
探针输入的 sha256 集合：原样正文，或去掉末尾换行后的正文。

模型提交时可能省掉末尾换行（2026-12-14 实测 Qoder 两次分别交了 57 与 56 字节），
两种都算原文提交成功；正文内容仍按完整文本比对，不是只看长度。
```
</details>


<a id="fn-4"></a>
### `_run_acp_probe`

- **定义**：`def _run_acp_probe(harness, env = None, timeout = 300)`
- **定义位置**：`tests/m9_selfcheck.py:96`（[查看源码](../../../../tests/m9_selfcheck.py#L96)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `harness` | — | — | 位置参数 | 是 | — |
  | `env` | — | `None` | 位置参数 | 否 | — |
  | `timeout` | — | `300` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `tuple`
- **作用**：内部辅助 run acp probe（主要调用 `dict`、`update`、`run`、`str`；返回 tuple）
- **主要调用**：`dict`、`update`、`run`、`str`、`is_file`、`loads`、`read_text`


<a id="fn-5"></a>
### `step2_qoder`

- **定义**：`def step2_qoder()`
- **定义位置**：`tests/m9_selfcheck.py:107`（[查看源码](../../../../tests/m9_selfcheck.py#L107)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：Qoder CN：AcpSession 真实一轮（权限裁决 + 产物提交 + 未登录提示）。
- **主要调用**：`_run_acp_probe`、`get`、`isinstance`、`_expected_probe_sha`、`bool`、`any`、`all`、`values`、`len`

<details><summary>docstring / 说明原文</summary>

```text
Qoder CN：AcpSession 真实一轮（权限裁决 + 产物提交 + 未登录提示）。
```
</details>


<a id="fn-6"></a>
### `step3_mcode`

- **定义**：`def step3_mcode()`
- **定义位置**：`tests/m9_selfcheck.py:153`（[查看源码](../../../../tests/m9_selfcheck.py#L153)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：MCode：ACP 真实一轮 + permissionMode 由驱动显式下发（session/set_config_option）。
- **主要调用**：`get`、`_run_acp_probe`、`_expected_probe_sha`、`all`、`values`

<details><summary>docstring / 说明原文</summary>

```text
MCode：ACP 真实一轮 + permissionMode 由驱动显式下发（session/set_config_option）。
```
</details>


<a id="fn-7"></a>
### `step4_dsh`

- **定义**：`def step4_dsh()`
- **定义位置**：`tests/m9_selfcheck.py:192`（[查看源码](../../../../tests/m9_selfcheck.py#L192)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step4 dsh（主要调用 `resolve_secret`、`bool`、`items`、`DshSession`；返回 tuple）
- **主要调用**：`resolve_secret`、`bool`、`items`、`DshSession`、`str`、`start`、`close`、`type`、`dict`、`get`、`run`、`is_file`


<a id="fn-8"></a>
### `step5_matrix`

- **定义**：`def step5_matrix()`
- **定义位置**：`tests/m9_selfcheck.py:264`（[查看源码](../../../../tests/m9_selfcheck.py#L264)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：矩阵每项有证据路径；未验证能力不能静默放行。
- **主要调用**：`read_text`、`findall`、`splitlines`、`strip`、`startswith`、`append`、`SimpleNamespace`、`evaluate`、`str`、`bool`、`len`

<details><summary>docstring / 说明原文</summary>

```text
矩阵每项有证据路径；未验证能力不能静默放行。
```
</details>


<a id="fn-9"></a>
### `step6_regression`

- **定义**：`def step6_regression()`
- **定义位置**：`tests/m9_selfcheck.py:296`（[查看源码](../../../../tests/m9_selfcheck.py#L296)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：未标注；静态推断 `tuple`
- **作用**：函数 step6 regression（主要调用 `dict`、`run`、`str`、`sorted`；返回 tuple）
- **主要调用**：`dict`、`run`、`str`、`sorted`、`glob`、`append`、`basename`、`len`


<a id="fn-10"></a>
### `main`

- **定义**：`def main(argv = None)`
- **定义位置**：`tests/m9_selfcheck.py:325`（[查看源码](../../../../tests/m9_selfcheck.py#L325)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `argv` | — | `None` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `int`
- **作用**：函数 main（主要调用 `ArgumentParser`、`add_argument`、`parse_args`、`exists`；返回 int）
- **主要调用**：`ArgumentParser`、`add_argument`、`parse_args`、`exists`、`rmtree`、`mkdir`、`time`、`fn`、`type`、`append`、`bool`、`round`
