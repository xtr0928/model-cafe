# Model Cafe 架构与核心执行链

返回 [Wiki 首页](README.md) · [文件索引](files-index.md) · [类与继承](classes.md)

## 1. 总体分层

Model Cafe 是一个**本地优先、零第三方依赖**的多 Agent 工作流协作平台。核心边界是：

```mermaid
flowchart TD
    UI["Workbench SPA (platform/web/workbench)"] --> WB["Workbench HTTP Server (workbench/server.py)"]
    WB --> APP["WorkbenchApp (workbench/app.py)"]
    APP --> CONTROL["ControlPlane (control/service.py)"]
    CONTROL --> CMD["CommandStore (control/commands.py)"]
    CONTROL --> APR["ApprovalStore (control/approvals.py)"]
    CONTROL --> REV["RevisionReader (control/revision.py)"]
    CONTROL --> EXEC["Executors (control/executors.py)"]
    EXEC --> RUNNER["runner/runner.py"]
    APP --> RUNNER
    RUNNER --> FLOW["flow.py + flowpkg.py 十项校验"]
    RUNNER --> STATE["StateStore (runner/state.py)"]
    RUNNER --> ART["ArtifactStore (runner/artifacts.py)"]
    RUNNER --> SNAP["snapshot.py 只读快照"]
    RUNNER --> PRE["preflight.py 能力体检"]
    RUNNER --> HOST["host/* ACP/DSH/ZCode 会话"]
    RUNNER --> EVENTS["EventStore (core/events.py)"]
    STATE --> EVENTS
    CONTROL --> EVENTS
    OUTBOX["sync/outbox.py"] --> EVENTS
    OUTBOX --> TRANSPORT["sync/transport.py"]
    APP --> SHARE["share/export/import_report/trial"]
    APP --> PROV["providers/*"]
    APP --> ASSIST["assistant/*"]
    APP --> MCP["mcp/submit_server.py + assistant_server.py"]
    APP --> MAINT["maintenance.py"]
```

## 2. 目录与职责

| 目录/模块 | 职责 | 代表文件 |
|---|---|---|
| 根入口 | 启动脚本、兼容旧版 61900 服务、`mc` 协作 CLI、工作流校验/资产管理 | [`server.py`](files/server.py.md)、[`workbench.py`](files/workbench.py.md)、[`workflow.py`](files/workflow.py.md)、[`mc`](files/mc.md) |
| `platform/core` | 事实源事件库、错误分类、ID、JSON Schema、本机密钥读取 | [`platform/core/events.py`](files/platform/core/events.py.md)、[`platform/core/errors.py`](files/platform/core/errors.py.md)、[`platform/core/ids.py`](files/platform/core/ids.py.md)、[`platform/core/jsonschema.py`](files/platform/core/jsonschema.py.md)、[`platform/core/secrets.py`](files/platform/core/secrets.py.md) |
| `platform/runner` | 工作流解析、拓扑排序、阶段执行、状态机、快照、只读裁决、产物不可变存储、mustFix、失败矩阵、预检 | [`platform/runner/runner.py`](files/platform/runner/runner.py.md)、[`platform/runner/state.py`](files/platform/runner/state.py.md)、[`platform/runner/flow.py`](files/platform/runner/flow.py.md)、[`platform/runner/artifacts.py`](files/platform/runner/artifacts.py.md) |
| `platform/control` | Command API、L1/L2 审批、revision 指纹、执行器与 HTTP 薄壳 | [`platform/control/commands.py`](files/platform/control/commands.py.md)、[`platform/control/approvals.py`](files/platform/control/approvals.py.md)、[`platform/control/revision.py`](files/platform/control/revision.py.md)、[`platform/control/service.py`](files/platform/control/service.py.md)、[`platform/control/executors.py`](files/platform/control/executors.py.md) |
| `platform/host` | 子进程 JSON-RPC、ACP 会话、DSH/ZCode 私有协议与各 harness dialect | [`platform/host/acp.py`](files/platform/host/acp.py.md)、[`platform/host/dsh.py`](files/platform/host/dsh.py.md)、[`platform/host/zcode.py`](files/platform/host/zcode.py.md)、[`platform/host/jsonrpc.py`](files/platform/host/jsonrpc.py.md) |
| `platform/workbench` | Workbench 业务层、本地 HTTP/SSE 服务、内置演示 harness | [`platform/workbench/app.py`](files/platform/workbench/app.py.md)、[`platform/workbench/server.py`](files/platform/workbench/server.py.md)、[`platform/workbench/demo_harness.py`](files/platform/workbench/demo_harness.py.md) |
| `platform/share` | 分享包导出、导入体检、只读试跑、绑定 diff | [`platform/share/export.py`](files/platform/share/export.py.md)、[`platform/share/import_report.py`](files/platform/share/import_report.py.md)、[`platform/share/trial.py`](files/platform/share/trial.py.md)、[`platform/share/binding_diff.py`](files/platform/share/binding_diff.py.md) |
| `platform/providers` | 四道闸判定、provider 档案、本机探测、切换与用量归属 | [`platform/providers/gates.py`](files/platform/providers/gates.py.md)、[`platform/providers/profiles.py`](files/platform/providers/profiles.py.md)、[`platform/providers/probe.py`](files/platform/providers/probe.py.md)、[`platform/providers/switch.py`](files/platform/providers/switch.py.md)、[`platform/providers/usage.py`](files/platform/providers/usage.py.md) |
| `platform/assistant` | 只读查询、命令提议、提示词注入、人类指导与助手会话 | [`platform/assistant/queries.py`](files/platform/assistant/queries.py.md)、[`platform/assistant/propose.py`](files/platform/assistant/propose.py.md)、[`platform/assistant/prompt.py`](files/platform/assistant/prompt.py.md)、[`platform/assistant/guidance.py`](files/platform/assistant/guidance.py.md)、[`platform/assistant/session.py`](files/platform/assistant/session.py.md) |
| `platform/sync` | 跨机事件/产物 outbox 与 HTTP 传输 | [`platform/sync/outbox.py`](files/platform/sync/outbox.py.md)、[`platform/sync/transport.py`](files/platform/sync/transport.py.md) |
| `platform/mcp` | Agent 调用的提交工具 MCP server 与助手 MCP server | [`platform/mcp/submit_server.py`](files/platform/mcp/submit_server.py.md)、[`platform/mcp/assistant_server.py`](files/platform/mcp/assistant_server.py.md) |
| `platform/web/workbench` | 零构建原生 SPA（画布、运行、审批、分享、Provider、系统巡检） | `platform/web/workbench/app.js`、[`platform/web/workbench/index.html`](files/platform/web/workbench/index.html.md)、`platform/web/workbench/styles.css` |
| `platform/maintenance.py` | 用量、完整性巡检、安全 GC、备份/恢复、项目重基线、链头锚点 | [`platform/maintenance.py`](files/platform/maintenance.py.md) |
| `tools/wiki_gen.py` | 本 Wiki 的自动生成器 | [`tools/wiki_gen.py`](files/tools/wiki_gen.py.md) |

## 3. 核心执行链

### 3.1 工作流运行

1. 用户在画布发起运行 → Workbench 生成命令提议（`run.start` 是 L2，必须人类批准）；
2. `ControlPlane.execute()` 依次执行四步：审批检查 → 重算 `expected_revision` → 目标占用检查 → 执行器；
3. `exec_run_start` 生成 `run_id` 并在后台线程调用 `run_workflow()`；
4. `run_workflow`：
   - 先建 `runs` 记录（即使后续失败也留痕）；
   - `gitops.ensure_baseline` 确保项目 Git 基线与 `PROJECT.sha256.json`；
   - `flowpkg.validate` 十项校验 + `runner/flow.py` 拓扑排序；
   - `binding.load_binding` + `preflight.preflight` 能力/四道闸体检；
   - 按拓扑序逐个节点执行：
     - `agent_stage`：只读快照 → 构造 MCP `submit_artifact` 工具 → 启动 harness 会话 → 权限裁决 → 产物收集 → mustFix 门禁；
     - `json_validator`：0 LLM，解析输入 JSON → 严格 Schema 校验 → 提交产物；
     - `note`：不占 stage，作为条件注入提示词；
   - 每步写事件，状态投影与事件同 SQLite 事务；
   - 结束写入 `run.json`、flush outbox、作废未注入指导、关闭数据库连接。
5. 任意失败都经过 `failmatrix` 分类并落 `failure.classified`，Run/Stage/Attempt 不允许停在中间态。

### 3.2 事件与完整性链

- 所有事实事件写入 `platform.db` 的 `events` 表（全局严格递增 `seq`），并在事务提交后追加到 `runs/<run_id>/events.jsonl`；
- `event_chain` 表保存每条事件的 `prev_hash/content_hash`，`EventStore.verify()` 同时核对镜像一致性和哈希链；
- 可导出离线链头锚点（`platform/maintenance.py anchor`），防止整链重算篡改；
- 项目级 `PROJECT.sha256.json` + 仓库外锚点 + Git baseline 构成项目完整性边界；
- 工作流包 `MANIFEST.sha256.json` + `workflow_hash` + 十项校验构成包完整性边界；
- 产物 `artifact.json + sha256` 不可变存储；命令审批绑定 `action_hash + expected_revision`。

### 3.3 只读与权限

- 只读等级统一输出 `audit-readonly`（尽力阻止、事后检测；不是安全边界）；
- 只读阶段：MCP 权限裁决只放行平台提交工具 + 阶段前后快照比对；
- edit 阶段：写路径限制在 worktree 根内，命令白名单拒绝 shell 元字符、重定向、find -exec/-delete、git branch 写操作等；
- 只读阶段出现快照差异直接 `readonly_violation` 失败且不自动还原。

## 4. 状态机与错误语义

- Run：`created → initialized → checked → bound → running → succeeded/blocked/failed/cancelled`
- Stage：`pending → dispatching → running → gating → succeeded`，支持 `retry_wait`、`waiting_*`、`blocked/failed/cancelled`
- Attempt：`created → starting → active → ended`，取消走 `cancelling → ended`
- 失败矩阵 `runner/failmatrix.py` 把错误类别映射为 `terminal / retryable / max_retries / next_action`；不可重试或重试耗尽后落终态。

## 5. 类与继承概览

项目的类以数据对象和独立服务为主，继承层级很浅：

- `ErrorCategory(str, Enum)`、`PlatformError(Exception)` 定义统一错误语义；
- `AcpDialect` 是所有 harness dialect 的基类：`KimiDialect / QCodeDialect / MCodeDialect / QoderDialect / ZCodeDialect` 等继承它；
- `_TracingHost(ProcHost)` 扩展进程宿主；`TransportTimeout(TransportError)` 细分超时；
- `Artifact / Flow / Node / Port / Snapshot / Event / Baseline / RepoState / Check / PreflightReport / RoleBinding / Binding` 为不可变或数据投影对象；
- 服务类（`EventStore / StateStore / ArtifactStore / CommandStore / ApprovalStore / ControlPlane / WorkbenchApp / Outbox` 等）以组合而非深继承组织。

完整基类、覆盖关系与每个类的方法列表见 [类与继承关系](classes.md)。

## 6. 测试与可复现性

- `make check`：全量 `compileall` + `mc` 语法检查；
- `make test-core`：核心契约（事件、流包、状态机、产物、M4、维护工具）；
- `make test-workbench`：Workbench HTTP 端到端；
- 额外契约：M5/M6/M8/M9 测试与 spotcheck 探针；
- GitHub Actions 在 Python 3.13 上执行上述测试；
- M9 matrix 在缺少本地 `reference/` 研究资料时自动 skip，不把未提交资料当依赖。

---

> 本页为架构导读；逐文件、逐函数的精确定义与参数/返回类型请从 [文件索引](files-index.md) 进入。
