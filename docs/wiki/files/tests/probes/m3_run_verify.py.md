# `tests/probes/m3_run_verify.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../tests/probes/m3_run_verify.py) · 行数 281 · 类 0 · 函数/方法 2

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`tests/probes/m3_run_verify.py`
- **语言/类型**：python
- **行数**：281
- **模块用途**：M3 真实运行的独立复核：不采信自验脚本，自己读运行数据重算。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
M3 真实运行的独立复核：不采信自验脚本，自己读运行数据重算。

对着 M3 的完成标志验：platform run 按阶段表跑完两个阶段，产物带 sha256 提交。
运行：python3 tests/probes/m3_run_verify.py [数据根目录]
退出码：0 全过；1 有不过的。
```
</details>

## 依赖导入

`hashlib`、`json`、`os`、`re`、`sqlite3`、`sys`、`flowpkg`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `ROOT` | — | `os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` | 17 |
| `BASE` | — | `sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tests', 'probes', 'logs', 'm3',…` | 22 |
| `problems` | — | `[]` | 25 |
| `count` | — | `0` | 26 |
| `DATA` | — | `os.path.join(BASE, 'data')` | 39 |
| `PROJECT` | — | `os.path.join(BASE, 'project')` | 40 |
| `PKGDIR` | — | `os.path.join(BASE, 'pkg')` | 41 |
| `runs_dir` | — | `os.path.join(DATA, 'runs')` | 43 |
| `run_ids` | — | `sorted(os.listdir(runs_dir))` | 44 |
| `RUN_ID` | — | `run_ids[0]` | 46 |
| `RUN_DIR` | — | `os.path.join(runs_dir, RUN_ID)` | 47 |
| `flow_json` | — | `run_json.get('flow_pkg')` | 60 |
| `events` | — | `[]` | 72 |
| `seqs` | — | `[e['seq'] for e in events]` | 78 |
| `run_states` | — | `[t for _, _, t in states_of('run.state.changed', 'run_id')]` | 92 |
| `stage_map` | — | `{}` | 96 |
| `attempt_map` | — | `{}` | 104 |
| `ends` | — | `[e['payload'].get('end_reason') for e in events if e['type'] == 'attempt.state.changed' a…` | 111 |
| `db` | — | `os.path.join(DATA, 'platform.db')` | 124 |
| `con` | — | `sqlite3.connect('file:%s?mode=ro' % db, uri=True)` | 125 |
| `proj_run` | — | `con.execute('SELECT state FROM runs WHERE run_id = ?', (RUN_ID,)).fetchone()` | 127 |
| `proj_stages` | — | `{r['stage_id']: r['state'] for r in con.execute('SELECT stage_id, state FROM stages WHERE…` | 130 |
| `proj_attempts` | — | `{r['attempt_id']: (r['state'], r['end_reason']) for r in con.execute('SELECT attempt_id,…` | 134 |
| `db_events` | — | `con.execute('SELECT COUNT(*) AS n FROM events WHERE run_id = ?', (RUN_ID,)).fetchone()['n…` | 139 |
| `art_root` | — | `os.path.join(DATA, 'artifacts')` | 147 |
| `artifact_ids` | — | `sorted((x for x in os.listdir(art_root) if not x.startswith('.')))` | 148 |
| `metas` | — | `{}` | 151 |
| `stage_dirs` | — | `sorted(os.listdir(os.path.join(RUN_DIR, 'stages')))` | 156 |
| `all_ok` | — | `True` | 159 |
| `detail` | — | `[]` | 160 |
| `plan_ids` | — | `[a['artifact_id'] for a in json.load(open(os.path.join(RUN_DIR, 'stages', stage_dirs[0],…` | 184 |
| `review_result` | — | `json.load(open(os.path.join(RUN_DIR, 'stages', stage_dirs[1], 'result.json'), encoding='u…` | 186 |
| `review_ids` | — | `[a['artifact_id'] for a in review_result['artifacts']]` | 188 |
| `upstream` | — | `metas[review_ids[0]]['upstream']` | 189 |
| `found_call` | — | `False` | 197 |
| `frames_with_tool` | — | `0` | 207 |
| `staging` | — | `os.path.join(DATA, 'staging')` | 217 |
| `staged_ok` | — | `True` | 218 |
| `staged_detail` | — | `[]` | 219 |
| `declared` | — | `set()` | 230 |
| `stored_names` | — | `set()` | 236 |
| `patterns` | — | `[re.compile('sk-[A-Za-z0-9]{8,}'), re.compile('Bearer\\\\s+[A-Za-z0-9._-]{12,}')]` | 256 |
| `hits` | — | `[]` | 257 |
| `scan_files` | — | `[]` | 258 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `check`

- **定义**：`def check(name, cond, detail = '')`
- **定义位置**：`tests/probes/m3_run_verify.py:29`（[查看源码](../../../../../tests/probes/m3_run_verify.py#L29)）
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
### `states_of`

- **定义**：`def states_of(typ, key)`
- **定义位置**：`tests/probes/m3_run_verify.py:85`（[查看源码](../../../../../tests/probes/m3_run_verify.py#L85)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `typ` | — | — | 位置参数 | 是 | — |
  | `key` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `变量 out`
- **作用**：函数 states of（主要调用 `get`、`append`；返回 变量 out）
- **主要调用**：`get`、`append`
