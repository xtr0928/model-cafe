# T3 控制面、执行器与工头取消

## 前置

T1、T2 已验收。开工前先跑这六条并把输出贴进报告：

    python3 tests/test_m5_commands.py
    python3 tests/test_m5_approvals.py
    python3 tests/test_events.py
    python3 tests/test_m3_state.py
    python3 tests/test_m4_gate_outbox.py
    python3 tests/test_m4_wiring.py

## 必读

1. reference/notes/M5-架构契约与分工.md 全文（重点第 7、8 节与**第 13 节全部**）
2. platform/control/commands.py、platform/control/approvals.py、platform/control/revision.py（T1、T2 的实现）
3. platform/runner/runner.py 全文（你要加取消检查与可选 run_id；重点看 run_workflow、_run_stage、_run_stage_attempt 的结构）
4. platform/host/acp.py 的 AcpSession.cancel() 与 prompt()（取消与本轮结束的关系）
5. platform/cli.py 的 build_parser 与 main（只加不改）
6. platform/flowpkg.py 的 validate、platform/runner/flow.py 的加载入口、platform/runner/preflight.py 的 preflight()（run.validate 要用）
7. platform/runner/binding.py 的 load_binding

## 允许改动的文件

- platform/control/service.py
- platform/control/executors.py
- platform/runner/runner.py（**只加三样**：可选 run_id 参数、取消检查、取消轮询线程；既有行为一个都不许改）
- platform/cli.py（**只加** `command` 子命令；已有子命令与参数一个都不许动）
- tests/test_m5_service.py

## 要做什么

### 1. platform/control/executors.py

    EXECUTORS = {}                     # type -> callable(command, context) -> dict
    def register(type_name, fn) -> None
    def ensure_run_control_table(events) -> None
    def request_cancel(events, run_id, *, reason=None) -> dict

- `run_control` 表：run_id 主键、cancel_requested（0/1）、reason、updated_at，建在 events 的同一个 platform.db。
- request_cancel：把 cancel_requested 置 1（幂等，重复调用不报错），落一条 `run.cancel_requested`（payload 带 run_id 与 reason），返回行内容。
- 五个执行器（**只实现这五个**，其余类型在 T1 已被拒）：
  - `run.validate`：用 `flowpkg.validate(pkg)` 跑十项校验、用 `runner.flow` 的加载入口解析、用 `binding.load_binding` 读绑定、用 `preflight.preflight(flow, bind, profiles_dir=…, allow_unverified=…)` 跑体检，**不建 run 记录、不落 run 相关事件**。返回 {"findings": […], "flow_id":…, "workflow_hash":…, "preflight": report_payload(report)}。findings 非空或体检 blocked 时抛 PlatformError(PRECONDITION_FAILED)（由调用方把命令置 failed）。
  - `run.start`：用 `new_id("run")` 生成 run_id 并登记到命令记录的 run_id，然后起**后台线程**调 `run_workflow(..., run_id=run_id, max_stages=params.get("max_stages"))`。**同一目标同时只允许一个活动命令**由服务层保证（契约 13.7）。返回 {"run_id":…, "started": True}——**命令 executed 只表示"运行已启动"**。
  - `run.cancel`：调 request_cancel。**命令 executed 只表示"取消请求已登记"**，不代表已经取消完成（契约第 7 节）。
  - `binding.propose_update`：读 binding_path 当前内容，与 params["new_text"] 算 unified diff，**不落盘**。返回 {"diff": …, "current_sha256":…}。
  - `binding.apply_update`：先写 `<binding_path>.bak` 备份，再写 new_text；写之前必须把 new_text 落到临时文件用 `load_binding` 验一遍能解析，解析不了就抛 PlatformError(PRECONDITION_FAILED) 且**一个字节都不许写进原文件**。落一条 `command.executed`（由服务层统一落，执行器不落事件）。返回 {"written": path, "backup": path, "new_sha256":…}。

### 2. platform/control/service.py

零依赖 `http.server`，**只绑定 127.0.0.1**，默认端口 61901（61900 是 Model Cafe，不许占用）。六个端点：

    POST /api/commands
    GET  /api/commands/{command_id}
    POST /api/commands/{command_id}/cancel
    POST /api/approvals/{approval_id}/approve
    POST /api/approvals/{approval_id}/reject
    GET  /api/health

服务层要提供一个不依赖 HTTP 的核心函数（HTTP 只是薄壳，测试直接调它）：

    class ControlPlane:
        def __init__(self, events, data_dir)
        def propose(self, request: dict) -> dict
        def approve(self, approval_id, *, actor) -> dict
        def reject(self, approval_id, *, actor) -> dict
        def status(self, command_id) -> dict
        def cancel_command(self, command_id, *, actor) -> dict
        def execute(self, command_id) -> dict

规矩：

- **所有写端点要求请求体带 actor{type,id}**；`approve`／`reject` 的 actor.type 必须是 human，否则 403 并落 `command.denied`（T2 已实现，服务层把 HTTP 403 与它对上）。
- 请求体大小上限 1 MiB，超了 413。响应里不许回显密钥（params 落盘前已 redact，响应里也只给 redact 后的）。
- **propose 之后的后续动作**：
  - 风险 L1 且 dry_run 为假：自动放行——同事务把命令 `proposed → approved`，落 `command.approved`（payload 带 `auto: true` 与 `risk`），**不写 approvals 表**，然后立刻走 execute。
  - 风险 L2：调 `ApprovalStore.request` 建 pending 审批行；命令停在 proposed。
  - dry_run 为真：仍要过 revision 检查；**不执行、不需要批准**；状态 `proposed → executed`，result 里带 `dry_run: true` 与预览（可执行类型的预览 = revision + risk + 会做什么；`binding.propose_update` 的预览就是它的 diff）。
- **execute 的检查顺序固定**（契约 13.7）：
  1. 命令不存在 → code="not_found"；命令已在终态 → 原样返回（幂等，不重复执行）。
  2. L2 的审批：`ApprovalStore.check` 的结果里，reason 为 approval_expired → 命令置 `expired`（落 `command.expired`）；其余不通过 → **不执行**，命令**留在 proposed**，落 `command.denied`（reason="approval_required"），返回 code="approval_required"。
  3. 重算 revision：`RevisionReader.current(target, params=params)` 与 expected_revision 不一致 → 命令置 `conflict`（落 `command.conflict`，reason="revision_conflict"），不执行。
  4. 目标占用：`CommandStore.active_for(uniqueness_key)` 里还有别的非终态命令 → 命令置 `conflict`（reason="target_busy"），不执行。
  5. 通过：命令置 `executing`（落 `command.executing`）→ 调 EXECUTORS[type] → 成功置 `executed`（落 `command.executed`，result 存返回值）；抛 PlatformError 或任何异常 → 置 `failed`（落 `command.failed`，error 存 `exc.to_dict()` 或 {"category": "internal", "message": str(exc)}）。**不许停在中间态**（契约第 20 条）。
  6. L2 执行成功后必须 `mark_used` 掉审批（一次性）。
- **迁移时必须显式传 payload**（T1 的 `transition(..., payload={...})` 会把 payload 合并进事件载荷，行里也会记 run_id／result）：`command.executed` 要带 `run_id` 与 `result`；`command.failed` 要带 `error`；`command.conflict`／`command.expired`／`command.denied` 要带 `reason`。**不传 payload 的话事件里只有 command_id／to_state／from，前端查看器读不到结果。**
- 验收里要加一条：执行成功后，`command.executed` 事件的 payload 里确实有 `run_id` 与 `result`（不是只在 commands 表里）。
- **cancel_command**：只允许撤销状态为 proposed 或 approved 的命令 → 置 `cancelled`（落 `command.cancelled`）；executing 的命令不能撤销（返回 code="not_cancellable"）；终态命令原样返回。

### 3. platform/runner/runner.py 的三处新增

1. `run_workflow(..., run_id=None)`：新增可选关键字参数；为 None 时照旧 `new_id("run")`。
2. **取消检查**：写一个内部函数 `_cancel_requested(store, run_id) -> tuple[bool, str|None]`，读 `run_control` 表；**表不存在（老数据目录）时返回 (False, None)，不许抛异常**。在**每个阶段开始前**与**每轮结束后**各读一次。
3. **取消轮询**：在 `_run_stage_attempt` 里本轮提示词进行期间起一个守护线程，每秒读一次 `run_control`，读到取消就调 `session.cancel()`（只调一次）。

取消生效与未生效的处置（契约 13.10）：

- 阶段开始前读到取消：不派发这个阶段；run 走 `cancelling → cancelled`，落 `run.cancel_requested`？——**不许**：`run.cancel_requested` 由控制面落，工头不落。工头只做状态迁移（状态迁移本身会落 run.state.changed）。
- 本轮结束后读到取消、或轮询线程已发过取消：
  - 这一轮以 cancelled 结束 → Attempt 置 `cancelling → ended`（end_reason="cancelled"）、Stage 置 `cancelled`、Run 置 `cancelling → cancelled`。
  - **这一轮仍以 completed 结束（取消未生效）** → 落 `run.cancel_not_effective`（payload 带 run_id、stage_id、attempt_id、turn_status="completed"），**不再派发后续阶段**，Run 走 `cancelling → cancelled` 并在 reason 里写明"取消未生效"，当前阶段**保持它真实的结局**（成功就是成功，产物保留）。
- 不许把"取消未生效"写成取消成功；不许让 run 停在 cancelling 不动。

### 4. platform/cli.py 只加 command 子命令

    python3 platform/cli.py command propose  --data-dir <dir> --request <json 文件> [--actor-type cli --actor-id <id>]
    python3 platform/cli.py command approve  --data-dir <dir> --approval <id> --actor-id <id>
    python3 platform/cli.py command reject   --data-dir <dir> --approval <id> --actor-id <id>
    python3 platform/cli.py command status   --data-dir <dir> --command <id>
    python3 platform/cli.py command serve    --data-dir <dir> [--host 127.0.0.1] [--port 61901]

approve／reject 的 actor-type 固定是 human（CLI 就是人在敲）。**serve  refuses to bind anything but 127.0.0.1**（host 传别的就报错退出）。已有子命令与参数一个都不许改。

## 验收

1. `python3 tests/test_m5_service.py` 全过。测试至少要覆盖：
   - 完成标志一：L2 命令（run.start）未经批准调 execute → 不执行、命令留在 proposed、落 command.denied；人类批准后 execute → 恰好执行一次（用 `executors.register` 注入计数桩）。
   - 完成标志二：批准后、执行前分别改产物／改绑定文件／改工作流包内容 → execute 返回 conflict、命令置 conflict、桩的调用次数仍是 0。
   - 完成标志三：同 command_id 同请求体重复 propose → duplicate 且桩只被调一次；同 command_id 异请求体 → conflict；执行计数恰好 1。
   - 审批一次性、过期、助手身份：用过的审批不能再执行；过期的审批让命令置 expired；助手身份 approve 被拒并落 command.denied。
   - 顺序：审批不过时**不许**走到 revision 检查（用"revision 也变了"的情形断言返回的是 approval_required 而不是 revision_conflict）。
   - target_busy：两个不同 command_id 打同一个目标 → 第二个 conflict。
   - dry_run：不执行、不需要批准、状态 executed、result 里 dry_run 为 true。
   - L1 自动放行：run.validate 不需要批准就执行，且**不写 approvals 表**。
   - cancel_command：proposed／approved 可撤销（落 command.cancelled）；executing 不可撤销；终态原样返回。
   - 不停在中间态：执行器抛异常 → 命令 failed 且落 command.failed。
   - run.cancel 执行器：只登记取消请求（run_control 里 cancel_requested=1 且落了 run.cancel_requested），命令 executed **不代表已取消**。
   - 工头取消：用一个假的 store／状态（不跑真实 Kimi）验证——阶段开始前读到取消就不派发；本轮仍 completed 时落 run.cancel_not_effective 且 run 走 cancelling → cancelled；老数据目录没有 run_control 表时不报错。
   - run_workflow 新增的 run_id 参数：传 None 时行为与现在一致（既有测试全过就是证明），传值时用它。
   - 服务只监听 127.0.0.1：起一次 `command serve` 在空闲端口，断言 socket 绑的是 127.0.0.1；host 传 0.0.0.0 时拒绝启动。
2. 回归：前置的六条测试仍全过，**另外** `tests/test_m3_flow.py`、`tests/test_m3_artifacts.py`、`tests/test_m4_preflight.py` 也必须全过（你改了 runner.py）。

## 通用约束（完整版见 M5 契约第 1 节与第 13 节）

1. 零依赖：只用 Python 3.13 标准库，禁止 pip install 与第三方 import。
2. 不操作网页（不要打开浏览器）；需要联网时用 HTTPS_PROXY=http://127.0.0.1:7890。
3. 不编造字段、版本号或数字；不确定就写 TODO 并在报告里说明。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里。
5. **只创建或修改本任务书「允许改动的文件」一栏列出的文件**。
6. 不做 git 提交或推送；git 操作只在临时目录里做。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。
8. 导入约定：把 platform/ 放进 sys.path，用 core.events、core.errors、control.commands 这样导入。**禁止创建 platform/__init__.py**（会遮蔽标准库 platform）。
9. 不得破坏已验收模块的行为。
10. **不许跑 tests/m3_selfcheck.py 与 tests/m4_selfcheck.py**（任何参数都不许）。只跑本任务书点名的测试。
11. 小步落盘：每写完一块就写文件，不要攒一大段一次性写。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。报告里不得出现任何密钥值。
