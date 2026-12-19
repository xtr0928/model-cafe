# Model Cafe 代码逻辑审查报告

- 审查日期：2026-12-15
- 范围：`platform/` 核心状态机、工作流校验、产物、快照、只读裁决、JSON Schema、事件哈希链、控制面传输、Workbench 编辑与维护工具
- 方法：关键路径静态走查 + 异常输入模糊测试 + 针对性回归测试 + 全套既有测试

## 结论

共定位并修复 **11 项代码逻辑缺陷**。它们不是风格问题，而是在特定输入下会导致：

- 合法大事件永远被哈希链判为篡改；
- 校验器误读包外文件，或因畸形输入直接抛 `TypeError`；
- 嵌套仓库的快照差异漏报；
- 只读命令白名单可被 shell 元字符/危险参数绕过；
- 工作流保存可经符号链接写到包外；
- 严格 Schema 模式遇到畸形 schema 崩溃；
- 工作流字段类型错误拖到运行时才炸；
- 未知模板/坏 JSON/重定向等路径给出错误结果或泄漏 token。

---

## 缺陷与修复明细

### L-01 事件哈希链与超限截断顺序错位

**位置：** `platform/core/events.py::_insert_event`

**问题：**

1. 先插入事件 → 先算 `content_hash` 写入 `event_chain`；
2. 之后发现事件超过 `MAX_EVENT_BYTES`，才把 `events.payload` 改成截断标记。

结果：`verify()` 重算哈希用的是截断后的 payload，与链里的原 payload 哈希永远不一致；
另外 `_record_mirror_failure` 直接 `INSERT events`，没有写 `event_chain`，镜像失败后链断裂。

**修复：**

- 先完成截断，再计算链哈希；
- `_record_mirror_failure` 改走 `_insert_event`，保证事实库与链表同步。

**回归：** `tests/test_events.py` 新增超限事件 `chain_ok=True` 断言 + 镜像失败链一致测试。

---

### L-02 flowpkg 路径穿越与符号链接读取

**位置：** `platform/flowpkg.py`

**问题：**

- `schema`、`template_file`、`system_file`、`MANIFEST.files[].path` 直接用 `os.path.join(pkg, rel)`；
- 恶意包可用 `../../outside.json` 或绝对路径让校验器读取包外文件；
- 包内符号链接可让 schema/README 指向主机文件，导出/试跑时被复制；
- `MANIFEST.sha256.json` 顶层是数组时，09/10 校验静默跳过。

**修复：**

- 新增 `_safe_rel_path` / `_safe_pkg_file`：拒绝绝对路径、`..`、盘符、任一符号链接组件与真实路径越界；
- 新增 `_iter_tree` 显式检测文件/目录符号链接并报结构错误；
- 清单路径、schema、模板、系统提示全部走安全解析；
- 清单顶层必须是对象，否则直接报 09。

**回归：** `tests/test_flowpkg.py` 新增不安全生产 schema、清单路径穿越、符号链接、清单顶层数组测试。

---

### L-03 flowpkg 遇到畸形类型直接崩溃

**位置：** `platform/flowpkg.py`

**问题：** 对 1500 组随机字段类型变异进行模糊测试，发现 `validate()` 多处抛 `TypeError`：

- `node.type` 为 list/dict 时 `kind not in valid_types` 抛 unhashable；
- `needs` / `participants` / `injected_notes` 元素为 dict/list 时集合/成员判断崩溃；
- `prompt.variables` 含 dict/list 时 `set(declared)` 崩溃；
- 08 检查里非字符串 `other_id` 进入 `in down` 集合判断崩溃。

**修复：** 对节点/端口/角色/提示词/条件/门禁/清单各层做类型防御；非法类型变成校验 finding，不再让校验器崩溃。

**回归：** `tests/test_flowpkg.py` 畸形类型测试；本地 1500 次随机类型变异零异常。

---

### L-04 嵌套仓库的快照 `status_changed` 漏报

**位置：** `platform/runner/snapshot.py::_status_porcelain`

**问题：**

- 原先用 `relpath(toplevel, root)` 判断快照根是否在仓库子目录，方向写反成 `..`；
- porcelain 行保留仓库根相对路径，未转换成快照根相对路径；
- `baseline_dirty` 的绝对路径判断发生在 `_normalize_rel` 之后。

**影响：** 项目目录位于外层 Git 仓库内时，修改文件后的 `status_changed` 恒为空。

**修复：**

- 正确区分“快照根是仓库子目录”和“仓库根是快照根子目录”两种情况；
- 将 porcelain 路径转换/补齐为快照根相对路径；
- `_dirty_matcher` 先判绝对路径再归一化。

**回归：** `tests/test_m4_snapshot.py::NestedRootCase`。

---

### L-05 只读命令白名单可被 shell 元字符与危险参数绕过

**位置：** `platform/runner/readonly.py::_command_allowed`

**问题：** 只检查 head 是否在白名单，且仅拒绝 `>`：

- `cat $(rm -rf /)`、反引号、换行、`<` 输入重定向均被放行；
- `find . -delete`、`find . -exec rm {} ;` 被放行；
- `rg --pre=...`、`fd -x`、`sort -o out` 可执行外部命令或写文件；
- `git branch -D main`、`git branch forged` 可写仓库；
- `git show --output=/tmp/x` 可写文件。

**修复：**

- 命令级拒绝 `$`、反引号、`<`、`>`、换行/回车；
- 命令参数级拒绝 find/rg/fd/sort/date 的执行/写文件参数；
- `git branch` 只允许只读列出参数；
- 拒绝 git `--output`、`--ext-diff`、`--textconv`。

**回归：** `tests/test_m4_readonly.py` 新增 11 组绕过用例，全部升级给人类而非放行。

---

### L-06 Workbench 保存工作流可经符号链接逃逸包外

**位置：** `platform/workbench/app.py::save_workflow`

**问题：** 写文件前只用 `_safe_rel` 做了字符串层检查；若包内 `prompts/evil` 是指向包外的符号链接，写入 `prompts/evil/pwn.md` 会落到工作流目录之外。

**修复：**

- 新增 `_safe_package_target`：逐段拒绝符号链接组件，并验证解析后路径仍在包根内；
- 删除/写入/读取包文本文件全部使用安全路径；
- `_package_text_files` 跳过符号链接与越界路径。

**回归：** `tests/test_workbench.py::test_02_workflow_edit_manifest_and_validation` 新增符号链接写逃逸断言。

---

### L-07 严格 JSON Schema 遇到畸形 schema 抛 TypeError

**位置：** `platform/core/jsonschema.py`

**问题：** 2000 次 schema 类型变异测试发现：

- `minimum/maximum` 为 dict/None 时数值比较崩溃；
- `minLength/maxLength/minItems/maxItems/minProperties/maxProperties` 非法类型时比较崩溃；
- `required` 含 dict/list 时 `key not in value` 抛 unhashable；
- `pattern` 非字符串、`format` 非字符串未报错；
- `allOf/anyOf/oneOf/not/if` 非法类型静默忽略。

**修复：**

- 新增 `_int_keyword` / `_number_keyword`：非法 schema 关键字在 strict 模式报错、legacy 模式安全忽略；
- `required/pattern/format/allOf/anyOf/oneOf/not/if` 增加类型检查；
- 默认 M3 兼容模式保持不变。

**回归：** `tests/test_workbench.py::NodeTypesTest.test_json_schema_strict_mode_is_fail_closed` 加入畸形 schema 断言；2000 次随机变异零崩溃。

---

### L-08 工作流字段类型错误拖到运行时崩溃

**位置：** `platform/flowpkg.py`、`platform/runner/flow.py`、`platform/runner/runner.py`

**问题：**

- `prompt.template` 为数字时 flowpkg 直接跳过，`render_prompt` 里 `re.sub` 崩溃；
- `node.mode`/`worktree`/`timeout_s` 类型错误时，运行时 `.strip()` 或 `float()` 抛异常；
- prompt/system_file 非字符串同样拖到运行时。

**修复：**

- flowpkg 04/07 明确校验 `mode/worktree/timeout_s/budget_tokens/prompt` 类型并报 finding；
- runner 侧做防御性类型收敛（非字符串 prompt 不会进入正则）。

**回归：** `tests/test_flowpkg.py::test_non_string_prompt_and_mode_are_findings`。

---

### L-09 未知工作流模板静默不创建目录

**位置：** `platform/workbench/app.py::create_workflow`

**问题：** `template` 传未知值时跳过两个模板分支，最后 `_workflow_detail` 报“工作流不存在”，错误原因失真且可能留下不一致状态。

**修复：** 创建前显式校验模板白名单，直接返回明确 400。
**回归：** `tests/test_workbench.py::test_02_workflow_edit_manifest_and_validation`。

---

### L-10 revision 遇到坏 flow.json 抛 ValueError 而非 PlatformError

**位置：** `platform/control/revision.py::workflow_revision`

**问题：** `flowpkg.workflow_hash()` 对坏 JSON 抛 `ValueError`，原代码只捕获 `OSError`，命令执行时变成 500/INTERNAL，而不是可解释的 `PRECONDITION_FAILED`。

**修复：** 捕获 `(OSError, ValueError)` 并包装为 `PlatformError`。
**回归：** 既有 revision/控制面测试保持通过。

---

### L-11 同步传输跟随重定向可能导致 token 泄漏

**位置：** `platform/sync/transport.py::HttpTransport.post`

**问题：**

- token 写在 POST 请求体里，`urllib.request.urlopen` 会自动跟随 3xx；
- 307/308 会保留请求体，把 token 原样转发到重定向目标；
- `base_url` 未限制协议。

**修复：**

- 使用禁用重定向的 opener，3xx 以 `TransportError` 失败；
- `base_url` 只允许 `http://` / `https://` 且必须有 host。

**回归：** `tests/test_m4_outbox.py` 全套通过。

---

## 未发现逻辑缺陷但已复查的关键路径

- `runner/state.py` 三层状态迁移表与终态无出边约束；
- `control/approvals.py` 审批绑定 `action_hash + expected_revision`、自批拒绝、一次性消耗；
- `control/commands.py` 封闭分类表、params 白名单、密钥键拒绝；
- `runner/mustfix.py` 补号、逐条回应/判定与门禁汇总；
- `runner/artifacts.py` 路径/链接/大小/schema/不可变提交顺序；
- `share/export.py` 密钥不回显扫描与导出后复核；
- Workbench 的 Host 校验、CSP、origin 校验与导入解包上限。

## 验证结果

```text
make check                                              OK
make test-core                                          OK
python3 tests/test_workbench.py                         19 OK
python3 tests/test_m4_snapshot.py                       26 OK
python3 tests/test_m4_readonly.py                       49 OK
python3 tests/test_m5_commands.py                       33 OK
python3 tests/test_m5_approvals.py                      47 OK
python3 tests/test_m6_guidance.py                       12 OK
python3 tests/test_m8_export.py                         27 OK
python3 tests/test_m9_matrix.py                         12 OK
python3 tests/probes/runner_spotcheck.py                52 项全过
python3 tests/probes/artifacts_spotcheck.py             71 项全过
```

## 第二轮补足（原“后续可选增强”已全部落地）

1. **flowpkg 输出路径 / 端口类型 / 依赖边校验**
   - 输出端口必须有安全相对 `path`，同节点路径不可重复；
   - 端口 `type` 只允许 `file / text / json`；
   - `gate.inputs`、`responds_to`、`verifies` 全部纳入拓扑排序与成环检查；
   - 回归：`tests/test_flowpkg.py::test_port_paths_types_and_gate_dependency_cycle`。
2. **事件哈希链离线/外部链头锚定**
   - `EventStore.write_chain_anchor(path)` 导出 `last_seq + chain_head + event_count`；
   - `EventStore.verify(anchor_path=...)` 核对锚点覆盖前缀，后续追加事件不会使旧锚点失效；
   - `maintenance.py anchor` / `verify --anchor` 提供命令行入口；系统页显示“链头锚点一致/不一致”；
   - 回归：`tests/test_events.py::test_chain_head_anchor_checks_prefix_and_detects_tamper`、`tests/test_maintenance.py`。
3. **产物摘录参数严格 400**
   - `get_artifact_content` 与 Workbench HTTP 查询参数 `start/length/after/limit` 统一做整数校验；
   - 非法值返回 400，不再抛 500；`QueryTools` 继续执行长度/范围上限；
   - 回归：`tests/test_workbench.py::test_01b_invalid_int_query_params_are_400`。
4. **前端长列表窗口化分页**
   - 运行列表支持 200 → 500 分批加载；
   - 运行详情事件时间线默认只渲染最近 200 条，可“加载更早 200 条”；
   - 避免单次 DOM 渲染数千条事件阻塞页面，同时保留按 seq 的完整事实源。
