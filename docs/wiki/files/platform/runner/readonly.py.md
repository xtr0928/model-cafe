# `platform/runner/readonly.py`

[← Wiki 首页](../../../README.md) · [文件索引](../../../files-index.md) · [源码](../../../../../platform/runner/readonly.py) · 行数 638 · 类 0 · 函数/方法 20

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/runner/readonly.py`
- **语言/类型**：python
- **行数**：638
- **模块用途**：只读裁决（M4 契约第 5 节；第 3 节关键拍板 2、3、4）。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
只读裁决（M4 契约第 5 节；第 3 节关键拍板 2、3、4）。

只读等级（契约 3.1）：
    audit-readonly = 最严模式 + 权限拒写 + 阶段前后快照比对。
    它是"尽力阻止、事后检测"，**不是安全边界**。对外输出必须带这句限制。

权限裁决（契约 3.2）：
    M3 实测 Kimi 的权限请求形状是 params.toolCall.title，形如
    "mcp__cafe-submit__submit_artifact"，**没有**独立的服务器名字段。
    判定规则：只有 title 精确等于 SUBMIT_TITLE 才放行，用 re.fullmatch，
    **不用子串匹配**（M3 的子串匹配是已知弱点，M4 换掉）。

M3 实测的 session/request_permission 原始帧（tests/probes/logs/m3/…/frames.jsonl）：
    params = {
      "sessionId": "session_…",
      "options": [
        {"optionId": "approve_once",   "name": "Approve once",             "kind": "allow_once"},
        {"optionId": "approve_always", "name": "Approve for this session", "kind": "allow_always"},
        {"optionId": "reject",         "name": "Reject",                   "kind": "reject_once"}
      ],
      "toolCall": {"toolCallId": "0:tool_…", "title": "mcp__cafe-submit__submit_artifact", "content": [...]}
    }

只用 Python 3.13 标准库，零依赖。
```
</details>

## 依赖导入

`__future__`、`os`、`re`、`sys`

## 模块常量 / 全局变量

| 名称 | 注解 | 值预览 | 行 |
|---|---|---|---|
| `_PLATFORM_DIR` | — | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` | 37 |
| `__all__` | — | `['READONLY_LEVEL', 'READONLY_LIMITATION', 'SUBMIT_TITLE', 'is_platform_submit', 'is_platf…` | 41 |
| `READONLY_LEVEL` | — | `'audit-readonly'` | 60 |
| `READONLY_LIMITATION` | — | `'尽力阻止、事后检测；不是安全边界'` | 63 |
| `SUBMIT_TITLE` | — | `'mcp__cafe-submit__submit_artifact'` | 66 |
| `_SUBMIT_RE` | — | `re.compile(re.escape(SUBMIT_TITLE))` | 69 |
| `QODER_SUBMIT_TITLE` | — | `'Allow MCP tool cafe-submit/submit_artifact?'` | 77 |
| `_QODER_SUBMIT_RE` | — | `re.compile(re.escape(QODER_SUBMIT_TITLE))` | 78 |
| `REQUEST_CATEGORIES` | — | `('submit', 'read', 'write', 'command', 'delete', 'push_publish', 'credential', 'unknown')` | 81 |
| `READONLY_COMMANDS` | — | `('ls', 'dir', 'pwd', 'echo', 'cat', 'head', 'tail', 'wc', 'stat', 'file', 'find', 'grep',…` | 93 |
| `GIT_READONLY_SUBCOMMANDS` | — | `('status', 'diff', 'log', 'show', 'ls-files', 'ls-tree', 'rev-parse', 'cat-file', 'blame'…` | 101 |
| `_CAMEL_RE` | — | `re.compile('(?<=[a-z0-9])(?=[A-Z])')` | 109 |
| `_TOKEN_SPLIT_RE` | — | `re.compile('[^A-Za-z0-9]+')` | 110 |
| `_DELETE_TOKENS` | — | `frozenset({'delete', 'remove', 'unlink', 'rm', 'rmdir', 'trash', 'shred'})` | 113 |
| `_PUSH_TOKENS` | — | `frozenset({'push', 'publish', 'deploy', 'release'})` | 114 |
| `_CREDENTIAL_TOKENS` | — | `frozenset({'credential', 'credentials', 'secret', 'secrets', 'token', 'password', 'passwd…` | 115 |
| `_COMMAND_TOKENS` | — | `frozenset({'bash', 'shell', 'sh', 'zsh', 'exec', 'execute', 'run', 'runcommand', 'termina…` | 119 |
| `_WRITE_TOKENS` | — | `frozenset({'write', 'edit', 'create', 'modify', 'patch', 'update', 'apply', 'mkdir', 'mov…` | 124 |
| `_READ_TOKENS` | — | `frozenset({'read', 'view', 'cat', 'glob', 'grep', 'search', 'find', 'list', 'ls', 'open',…` | 128 |
| `_PATH_KEYS` | — | `frozenset({'path', 'file', 'filepath', 'file_path', 'filename', 'file_name', 'target_file…` | 134 |
| `_COMMAND_KEYS` | — | `frozenset({'command', 'cmd', 'script', 'commandline', 'command_line'})` | 140 |
| `_DANGEROUS_ARGS` | — | `{'find': ('-exec', '-execdir', '-ok', '-okdir', '-delete', '-fprint', '-fprintf', '-fls')…` | 340 |
| `_GIT_BRANCH_READONLY_FLAGS` | — | `frozenset({'-a', '-r', '-v', '-vv', '--list', '--show-current', '--all', '--remotes', '--…` | 349 |

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `_tokens`

- **定义**：`def _tokens(title) -> set`
- **定义位置**：`platform/runner/readonly.py:143`（[查看源码](../../../../../platform/runner/readonly.py#L143)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `set`；静态推断 `set | list/生成器`
- **作用**：把工具名切成 token 集合（支持下划线、连字符与驼峰）。
- **主要调用**：`isinstance`、`set`、`sub`、`lower`、`split`

<details><summary>docstring / 说明原文</summary>

```text
把工具名切成 token 集合（支持下划线、连字符与驼峰）。
```
</details>


<a id="fn-1"></a>
### `_tool_title`

- **定义**：`def _tool_title(params) -> str`
- **定义位置**：`platform/runner/readonly.py:151`（[查看源码](../../../../../platform/runner/readonly.py#L151)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `str`；静态推断 `str | 变量 title`
- **作用**：取权限请求里的工具名。
- **主要调用**：`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
取权限请求里的工具名。

只认 toolCall.title —— M3 实测到的形状（契约 3.2），也是契约点名的那个字段。
**不**退回 toolCall.name：契约写的是"只有 title 精确等于 SUBMIT_TITLE 才放行"，
少一个字段就当没有，落回默认拒绝。
```
</details>


<a id="fn-2"></a>
### `_tool_raw_input`

- **定义**：`def _tool_raw_input(params) -> dict`
- **定义位置**：`platform/runner/readonly.py:169`（[查看源码](../../../../../platform/runner/readonly.py#L169)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict | 变量 raw|dict`
- **作用**：内部辅助 tool raw input（主要调用 `isinstance`、`get`；返回 dict/变量 raw|dict）
- **主要调用**：`isinstance`、`get`


<a id="fn-3"></a>
### `_pick_allow_option`

- **定义**：`def _pick_allow_option(options) -> dict`
- **定义位置**：`platform/runner/readonly.py:179`（[查看源码](../../../../../platform/runner/readonly.py#L179)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `options` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict | 变量 chosen|dict`
- **作用**：从选项里挑一个允许类选项；挑不到返回空 dict。
- **主要调用**：`isinstance`、`str`、`get`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
从选项里挑一个允许类选项；挑不到返回空 dict。

M3 实测的 kind 是 allow_once / allow_always / reject_once，
optionId 是 approve_once / approve_always / reject。
这里按 kind 前缀判定（allow / approve 都算允许类），并优先选"一次"，
权限最小。
```
</details>


<a id="fn-4"></a>
### `_selected`

- **定义**：`def _selected(option_id) -> dict`
- **定义位置**：`platform/runner/readonly.py:211`（[查看源码](../../../../../platform/runner/readonly.py#L211)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `option_id` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 selected（返回 dict）


<a id="fn-5"></a>
### `_cancelled`

- **定义**：`def _cancelled() -> dict`
- **定义位置**：`platform/runner/readonly.py:215`（[查看源码](../../../../../platform/runner/readonly.py#L215)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：内部辅助 cancelled（返回 dict）


<a id="fn-6"></a>
### `is_platform_submit`

- **定义**：`def is_platform_submit(title) -> bool`
- **定义位置**：`platform/runner/readonly.py:222`（[查看源码](../../../../../platform/runner/readonly.py#L222)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `title` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：title 是否**精确**等于平台提交工具名。
- **主要调用**：`isinstance`、`fullmatch`

<details><summary>docstring / 说明原文</summary>

```text
title 是否**精确**等于平台提交工具名。

用 re.fullmatch，不做子串匹配（契约 3.2）。
"mcp__evil__submit_artifact"、"mcp__cafe-submit__submit_artifact_x"、
"submit_artifact"、"mcp__cafe-submit__write_file" 一律为 False。
```
</details>


<a id="fn-7"></a>
### `is_platform_submit_request`

- **定义**：`def is_platform_submit_request(params) -> bool`
- **定义位置**：`platform/runner/readonly.py:235`（[查看源码](../../../../../platform/runner/readonly.py#L235)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：整条权限请求是不是平台自己的提交工具。
- **主要调用**：`is_platform_submit`、`_tool_title`、`_tool_raw_input`、`get`、`isinstance`

<details><summary>docstring / 说明原文</summary>

```text
整条权限请求是不是平台自己的提交工具。

title 精确匹配 SUBMIT_TITLE 或 QODER_SUBMIT_TITLE；另外若
toolCall.rawInput 里带了 toolName（Qoder 实测形状），它必须与
SUBMIT_TITLE 全等，否则拒绝——防止伪造标题混过去。
```
</details>


<a id="fn-8"></a>
### `readonly_policy`

- **定义**：`def readonly_policy(params) -> dict | None`
- **定义位置**：`platform/runner/readonly.py:254`（[查看源码](../../../../../platform/runner/readonly.py#L254)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict | None`；静态推断 `None | _selected()`
- **作用**：只读阶段的权限裁决。
- **主要调用**：`isinstance`、`is_platform_submit_request`、`_pick_allow_option`、`get`、`_selected`

<details><summary>docstring / 说明原文</summary>

```text
只读阶段的权限裁决。

只放行平台自己的提交工具；其余一律返回 None，
由 AcpSession 落到默认拒绝（outcome.cancelled）。

返回 None 表示"不表态"；返回 {"outcome": {...}} 表示明确选择。
```
</details>


<a id="fn-9"></a>
### `_collect_paths`

- **定义**：`def _collect_paths(raw, depth = 0)`
- **定义位置**：`platform/runner/readonly.py:277`（[查看源码](../../../../../platform/runner/readonly.py#L277)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | — | — | 位置参数 | 是 | — |
  | `depth` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 found`
- **作用**：从 rawInput 里收集看起来像路径的字符串。
- **主要调用**：`isinstance`、`items`、`str`、`append`、`extend`、`_collect_paths`

<details><summary>docstring / 说明原文</summary>

```text
从 rawInput 里收集看起来像路径的字符串。
```
</details>


<a id="fn-10"></a>
### `_collect_command`

- **定义**：`def _collect_command(raw, depth = 0)`
- **定义位置**：`platform/runner/readonly.py:291`（[查看源码](../../../../../platform/runner/readonly.py#L291)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `raw` | — | — | 位置参数 | 是 | — |
  | `depth` | — | `0` | 位置参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 found`
- **作用**：从 rawInput 里收集命令字符串。
- **主要调用**：`isinstance`、`items`、`str`、`append`、`extend`、`_collect_command`

<details><summary>docstring / 说明原文</summary>

```text
从 rawInput 里收集命令字符串。
```
</details>


<a id="fn-11"></a>
### `_inside_root`

- **定义**：`def _inside_root(path, root) -> bool`
- **定义位置**：`platform/runner/readonly.py:305`（[查看源码](../../../../../platform/runner/readonly.py#L305)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | — | — | 位置参数 | 是 | — |
  | `root` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `bool`；静态推断 `bool`
- **作用**：路径是否落在 root 之内（解符号链接，防止软链逃逸）。
- **主要调用**：`realpath`、`abspath`、`str`、`expanduser`、`isabs`、`join`、`startswith`

<details><summary>docstring / 说明原文</summary>

```text
路径是否落在 root 之内（解符号链接，防止软链逃逸）。
```
</details>


<a id="fn-12"></a>
### `_split_command`

- **定义**：`def _split_command(command: str) -> list`
- **定义位置**：`platform/runner/readonly.py:320`（[查看源码](../../../../../platform/runner/readonly.py#L320)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `list`；静态推断 `list/生成器`
- **作用**：把命令行拆成一段段（按 ; && || | 拆）。
- **主要调用**：`len`、`append`、`join`、`strip`

<details><summary>docstring / 说明原文</summary>

```text
把命令行拆成一段段（按 ; && || | 拆）。
```
</details>


<a id="fn-13"></a>
### `_command_allowed`

- **定义**：`def _command_allowed(command: str) -> tuple`
- **定义位置**：`platform/runner/readonly.py:357`（[查看源码](../../../../../platform/runner/readonly.py#L357)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `command` | `str` | — | 位置参数 | 是 | — |

- **输出类型**：标注 `tuple`；静态推断 `tuple`
- **作用**：命令是否在只读白名单里。返回 (是否允许, 原因)。
- **主要调用**：`isinstance`、`strip`、`_split_command`、`split`、`len`、`match`、`basename`、`lower`、`any`、`startswith`、`get`

<details><summary>docstring / 说明原文</summary>

```text
命令是否在只读白名单里。返回 (是否允许, 原因)。

防御的是"白名单命令 + shell 元字符/危险参数"绕过：
- 拒绝命令替换、变量展开、重定向、换行；
- 拒绝 find -exec/-delete、fd/rg --pre、sort -o、git branch 写操作等。
```
</details>


<a id="fn-14"></a>
### `classify_request`

- **定义**：`def classify_request(params, *, root = None) -> dict`
- **定义位置**：`platform/runner/readonly.py:411`（[查看源码](../../../../../platform/runner/readonly.py#L411)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `root` | — | `None` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：把权限请求归类，并给出动作与原因。
- **主要调用**：`_tool_title`、`_tool_raw_input`、`_tokens`、`_collect_paths`、`_collect_command`、`is_platform_submit_request`、`_command_allowed`、`all`、`_inside_root`

<details><summary>docstring / 说明原文</summary>

```text
把权限请求归类，并给出动作与原因。

返回 {"category", "action", "title", "reason", "paths", "command"}。
action ∈ {"approve", "deny", "escalate"}。

TODO(未实测)：只有平台提交工具的 title 是实测形状（契约 3.2）。
读 / 写 / 命令类工具的 title 与 rawInput 形状在 Kimi 上还没测到，
下面的关键词判定是按通用命名猜的，命中不了就归 unknown 并一律拒绝。
```
</details>


<a id="fn-15"></a>
### `decide_edit`

- **定义**：`def decide_edit(params, *, root = None, mode = 'edit') -> dict`
- **定义位置**：`platform/runner/readonly.py:534`（[查看源码](../../../../../platform/runner/readonly.py#L534)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `root` | — | `None` | 仅关键字参数 | 否 | — |
  | `mode` | — | `'edit'` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict`；静态推断 `dict`
- **作用**：edit 阶段的裁决结果（带分类信息，供事件留痕）。
- **主要调用**：`_cancelled`、`classify_request`、`_pick_allow_option`、`isinstance`、`get`、`_selected`

<details><summary>docstring / 说明原文</summary>

```text
edit 阶段的裁决结果（带分类信息，供事件留痕）。

返回 {"action", "category", "reason", "decision"}：
- decision 是给 AcpSession 的 ACP 裁决（{"outcome": {...}}）或 None（不表态）；
- action ∈ {"approve", "deny", "escalate"}。
```
</details>


<a id="fn-16"></a>
### `edit_policy`

- **定义**：`def edit_policy(params, *, root = None, mode = 'edit') -> dict | None`
- **定义位置**：`platform/runner/readonly.py:574`（[查看源码](../../../../../platform/runner/readonly.py#L574)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |
  | `*` | — | — | 仅关键字分隔符 | 否 | — |
  | `root` | — | `None` | 仅关键字参数 | 否 | — |
  | `mode` | — | `'edit'` | 仅关键字参数 | 否 | — |

- **输出类型**：标注 `dict | None`；静态推断 `表达式`
- **作用**：edit 阶段的权限裁决（契约 7.3 的 edit 一列）。
- **主要调用**：`decide_edit`

<details><summary>docstring / 说明原文</summary>

```text
edit 阶段的权限裁决（契约 7.3 的 edit 一列）。

- 读文件、搜索：批准；
- 写文件、改文件：在 worktree 内批准，出去就升级给人类；
- 运行命令：白名单批准，其余升级给人类；
- 访问工作区外路径：升级给人类；
- 删除、推送、发布、凭据操作：拒绝。

auto / bypass 一律拒绝。M4 没有人类拍板通道，"升级给人类"落地成拒绝，
但 action 会标成 escalate，方便事件里写清楚。
```
</details>


<a id="fn-17"></a>
### `bind_policy`

- **定义**：`def bind_policy(policy, **kwargs)`
- **定义位置**：`platform/runner/readonly.py:589`（[查看源码](../../../../../platform/runner/readonly.py#L589)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `policy` | — | — | 位置参数 | 是 | — |
  | `**kwargs` | — | — | 可变关键字参数 | 否 | — |

- **输出类型**：未标注；静态推断 `变量 bound`
- **作用**：把带额外参数的裁决绑成 AcpSession 要求的 (params) -> decision|None。
- **主要调用**：`getattr`

<details><summary>docstring / 说明原文</summary>

```text
把带额外参数的裁决绑成 AcpSession 要求的 (params) -> decision|None。
```
</details>


<a id="fn-18"></a>
### `bind_policy.<locals>.bound`

- **定义**：`def bound(params)`
- **定义位置**：`platform/runner/readonly.py:591`（[查看源码](../../../../../platform/runner/readonly.py#L591)）
- **种类与所属**：嵌套函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | — | — | 位置参数 | 是 | — |

- **输出类型**：未标注；静态推断 `policy()`
- **作用**：函数 bound（主要调用 `policy`；返回 policy()）
- **主要调用**：`policy`


<a id="fn-19"></a>
### `mode_lock`

- **定义**：`def mode_lock(session, mode) -> dict`
- **定义位置**：`platform/runner/readonly.py:601`（[查看源码](../../../../../platform/runner/readonly.py#L601)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `session` | — | — | 位置参数 | 是 | — |
  | `mode` | — | — | 位置参数 | 是 | — |

- **输出类型**：标注 `dict`；静态推断 `变量 outcome`
- **作用**：尝试用 session/set_mode 锁定 harness 的模式。
- **主要调用**：`getattr`、`callable`、`setter`、`type`、`hasattr`、`to_dict`、`str`、`isinstance`、`get`

<details><summary>docstring / 说明原文</summary>

```text
尝试用 session/set_mode 锁定 harness 的模式。

返回 {"supported": bool, "reason": str, ...}。

契约 3.4：模式锁先探测再决定。Kimi 的 session/set_mode 形状至今（2026-12-11）
实测过，探测证据见 tests/probes/logs/m4/kimi-setmode-*.jsonl；
锁不上就返回 supported=False 并写明原因，不允许假装锁住了。
```
</details>
