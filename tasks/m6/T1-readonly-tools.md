# T1 助手的只读工具

## 前置

M5 的 T1（命令核心）与 T2（审批与 revision）已验收。开工前先跑这五条并把输出贴进报告：

    python3 tests/test_m5_commands.py
    python3 tests/test_m5_approvals.py
    python3 tests/test_events.py
    python3 tests/test_m3_state.py
    python3 tests/test_m3_artifacts.py

## 必读

1. reference/notes/M6-架构契约与分工.md 全文（重点第 1、3 节）
2. platform/mcp/submit_server.py（**零依赖 MCP stdio 服务器的写法，照它来**）
3. platform/core/events.py（EventStore.read／read_run、redact）
4. platform/runner/state.py（StateStore 的 get_run／get_stage／get_attempt／list_stages／list_attempts）
5. platform/runner/artifacts.py（ArtifactStore.get／read／list_stage）
6. platform/control/commands.py 与 platform/control/approvals.py（get_command 与 list_pending_approvals 要用）
7. platform/flowpkg.py 的 validate、platform/runner/preflight.py 的 preflight()（doctor_flow 要用）
8. platform/runner/failmatrix.py（explain_error 要用失败矩阵的分类、动作、是否可重试）

## 允许改动的文件

- platform/assistant/__init__.py（只放包文档字符串与 __all__，**不在里面 import 子模块**）
- platform/assistant/queries.py
- platform/mcp/assistant_server.py
- tests/test_m6_queries.py

## 要做什么

### 1. platform/assistant/queries.py

一个 `QueryTools` 类，构造参数是 `(events, data_dir, profiles_dir=None)`，提供 12 个**只读**方法。**每个返回值都必须带 `"trust": "data"` 与 `"source"`（取值：`"events"`／`"state"`／`"artifacts"`／`"commands"`／`"approvals"`／`"flow"`），并且整个返回值先过 `core.events.redact`。**

签名与返回形状（**照抄，不要自己改**）：

    list_agents(filter=None) -> {"agents": [...], "count": n}
    get_agent(agent_id) -> {"agent": {...}, "recent_events": [...]}
    get_agent_events(agent_id, after=0, limit=50, types=None) -> {"events": [...], "count": n, "next_after": seq}
    list_runs(filter=None) -> {"runs": [...], "count": n}
    get_run(run_id) -> {"run": {...}, "stages": [...], "artifacts": [...]}
    get_stage(stage_id) -> {"stage": {...}, "attempts": [...], "artifacts": [...], "gate_verdict": "passed|blocked|none", "readonly": {...}}
    get_artifact_metadata(artifact_id) -> {"artifact": {...}}
    read_artifact_excerpt(artifact_id, start=0, length=4096) -> {"artifact_id","name","kind","total_bytes","start","excerpt","truncated"}
    list_pending_approvals() -> {"approvals": [...], "count": n}
    get_command(command_id) -> {"command": {...}}
    doctor_flow(flow_ref) -> {"flow_ref","findings":[...],"preflight":{...},"ok":bool}
    explain_error(event_or_attempt_id) -> {"id","kind":"event|attempt","category","action","retryable","terminal","unknown","reason","event_id","attempt_id","stage_id","run_id","suggestion"}

规矩：

- **agent 从事件里重建**：`attempt.state.changed` 给出 agent_id／attempt_id／stage_id，`stage.dispatched` 给出 node_id／role／mode／harness／provider／model。`list_agents` 的每个元素是 {agent_id, attempt_id, stage_id, run_id, harness, provider, model, state}；`filter` 支持按 run_id／stage_id／harness 过滤（给了不认识的键就抛 PlatformError(PRECONDITION_FAILED)）。
- `get_agent_events` 的每条事件是 {seq, event_id, ts, type, run_id, stage_id, attempt_id, payload}；`after` 是 seq 游标，`next_after` 是这一页最后一条的 seq；`types` 给了就按 type 过滤。
- `get_stage` 的 `gate_verdict` 口径与 M5 的 revision 一致（该 stage 最后一条 `mustfix.gate.passed` → passed，最后一条 `mustfix.gate.blocked` → blocked，都没有 → none）；`readonly` 里放该 stage 的快照次数、比对次数、模式锁结论与违规条数。
- `read_artifact_excerpt` 只读 `artifacts/` 里的产物本体，**不许读工作区文件**；`excerpt` 是文本（不是二进制时按 UTF-8 解码，失败就写明"不是文本"）；`truncated` 表示还有后续。
- `list_pending_approvals` 每个元素只放 {approval_id, command_id, type, risk, target, expires_at}，**不含 params 的值**。
- `get_command` 返回命令记录（params 已 redact），并附 `"history"`：从事件里按 seq 升序列出该命令的状态事件 {seq, type, to_state, reason}。
- `doctor_flow`：`flow_ref` 是包目录；跑 `flowpkg.validate` 与 `preflight.preflight`（绑定文件路径从 `flow_ref` 同级的 `platform.toml` 找，找不到就用 `examples/platform.toml`；profiles_dir 缺省用 `platform/profiles`），返回结论，**不建 run、不落事件**。
- `explain_error`：给一个 event_id 或 attempt_id，从事件里找出对应的失败信息（`failure.classified`／`run.rejected`／`preflight.blocked`／`artifact.rejected`／`readonly.violation`／`permission.denied`／`mustfix.gate.blocked`），填 category／action／retryable／terminal／unknown（照失败矩阵，**不许自己编**），`suggestion` 写"下一步可以做什么"（只给建议，不替人决定）。找不到就抛 PlatformError(PRECONDITION_FAILED)。
- **所有方法只读**：不许写任何表、不许落任何事件（助手自己的会话事件由 T4 的会话层落）。
- 上限：`get_agent_events` 的 limit 缺省 50、最大 200；`read_artifact_excerpt` 的 length 缺省 4096、最大 16384；`list_agents`／`list_runs` 缺省 100、最大 500。超上限就抛 PlatformError(PRECONDITION_FAILED)，**不许静默截断**。
- 任何 id 不存在 → 抛 PlatformError(PRECONDITION_FAILED)，**不许返回空对象冒充"没有"**。

### 2. platform/mcp/assistant_server.py

零依赖 MCP stdio 服务器，**照 `platform/mcp/submit_server.py` 的协议循环写**，把上面 12 个方法暴露成 12 个 MCP 工具（工具名就是方法名）。要求：

- data_dir 从**命令行参数或环境变量**拿（**不许把路径写死**）；profiles_dir 可选。
- 工具抛 PlatformError 时，服务器把它转成结构化错误返回（`{"error": {"category":…, "message":…}, "trust": "data"}`），**不许让服务器崩**。
- 每个工具的 inputSchema 要写清楚（类型、必填、默认值、上限）。
- **本任务只做这 12 个只读工具**；`propose_platform_command` 由 T2 加，你不要写。
- 服务器启动时**不许打印任何密钥**，日志写 stderr。

## 验收

1. `python3 tests/test_m6_queries.py` 全过。测试至少覆盖：12 个方法各自的正常返回形状与 `trust`／`source` 字段；上限超了抛错；不存在的 id 抛错；`get_agent_events` 的游标翻页与 types 过滤；`get_stage` 的 gate_verdict 三种取值；`read_artifact_excerpt` 的截断与"不是文本"；`list_pending_approvals` 不含 params 值；`explain_error` 对 event 与 attempt 两种输入都能给出矩阵里的分类与动作；**只读**（调用前后事件数不变、表不变）；脱敏（构造带敏感键的事件，查询结果里是 ***）。
2. MCP 服务器：起一次进程，用 JSON-RPC 走 `initialize` → `tools/list`（应有 12 个工具）→ `tools/call` 调一个工具成功、调一个不存在的 id 返回结构化错误。
3. 回归：前置的五条测试仍全过。

## 通用约束（完整版见 M6 契约第 1 节）

1. 零依赖：只用 Python 3.13 标准库，禁止 pip install 与第三方 import。
2. 不操作网页（不要打开浏览器）；需要联网时用 HTTPS_PROXY=http://127.0.0.1:7890。
3. 不编造字段、版本号或数字；不确定就写 TODO 并在报告里说明。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里。
5. **只创建或修改本任务书「允许改动的文件」一栏列出的文件**。
6. 不做 git 提交或推送；git 操作只在临时目录里做。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。
8. 导入约定：把 platform/ 放进 sys.path，用 core.events、runner.state、control.commands 这样导入。**禁止创建 platform/__init__.py**（会遮蔽标准库 platform）。
9. 不得破坏已验收模块的行为。
10. **不许跑任何 *_selfcheck.py**（m2／m3／m4／m5／m6 都不许）。只跑本任务书点名的测试。
11. 小步落盘：每写完一块就写文件，不要攒一大段一次性写。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。报告里不得出现任何密钥值。
