# 类与继承关系

本页汇总项目内所有 Python/JavaScript 类。详细方法签名见各自文件页。

返回 [Wiki 首页](README.md) · [文件索引](files-index.md)

## 项目内继承关系

- `AcpDialect` ← `platform/host/dialects/claude.py.ClaudeDialect`、`platform/host/dialects/codex.py.CodexDialect`、`platform/host/dialects/kimi.py.KimiDialect`、`platform/host/dialects/mcode.py.MCodeDialect`、`platform/host/dialects/qoder.py.QoderDialect`、`platform/host/dialects/zcode.py.ZCodeDialect`
- `AcpTestBase` ← `tests/test_acp.py.EventContractCase`、`tests/test_acp.py.FsCase`、`tests/test_acp.py.PermissionCase`、`tests/test_acp.py.PromptRoundTripCase`、`tests/test_m4_leftovers.py.RealtimeDeniedTest`
- `BaseCase` ← `tests/test_m6_propose.py.AssistantCannotApproveCase`、`tests/test_m6_propose.py.AssistantViewCase`、`tests/test_m6_propose.py.ExpectedRevisionCase`、`tests/test_m6_propose.py.HumanApprovesAssistantCommandCase`、`tests/test_m6_propose.py.HumanCliRegressionCase`、`tests/test_m6_propose.py.L1AutoExecuteCase`、`tests/test_m6_propose.py.L2AwaitingApprovalCase`、`tests/test_m6_propose.py.McpRegistrationCase`、`tests/test_m6_propose.py.NoNewTypesCase`、`tests/test_m6_propose.py.NotAllowedCase`
- `EventStore` ← `tests/probes/m5_commands_spotcheck.py.FlakyStore`
- `FakeHarnessBase` ← `tests/test_m7_config_option.py.ApplyModelTest`
- `FakeSession` ← `tests/m7_selfcheck.py.step3.<locals>.Quota`、`tests/probes/m4_leftovers_spotcheck.py.part_e.<locals>.Boom`、`tests/probes/m4_leftovers_spotcheck.py.part_e.<locals>.Writer`、`tests/probes/m4_leftovers_spotcheck.py.part_f.<locals>.Quota`、`tests/probes/m4_leftovers_spotcheck.py.part_f.<locals>.Weird`、`tests/probes/m6_guidance_spotcheck.py.part_s.<locals>.Guiding`、`tests/probes/m6_guidance_spotcheck.py.part_s.<locals>.Leftover`、`tests/probes/m7_switch_spotcheck.py.part_m.<locals>.Quota`、`tests/probes/m8_trial_spotcheck.py.part_d.<locals>.Failing`、`tests/test_m4_leftovers.py.QuotaSession`、`tests/test_m4_leftovers.py.WorktreeFailureSession`、`tests/test_m4_leftovers.py.WorktreeSuccessSession`、`tests/test_m4_wiring.py.TestFailureMatrix.test_turn_timeout_is_retryable_then_fails.<locals>._TimeoutSession`、`tests/test_m6_guidance.py.RunnerInjectionCase.test_guidance_goes_into_next_stage_not_current.<locals>.Guiding`、`tests/test_m6_guidance.py.RunnerInjectionCase.test_leftover_guidance_expires_when_run_ends.<locals>.QueueOnly`、`tests/test_m7_config_option.py.RunnerModelTest.test_31_declared_mismatch_is_counted.<locals>.MismatchSession`、`tests/test_m8_trial.py._FailingSession`
- `GateOutboxTestBase` ← `tests/test_m4_gate_outbox.py.TestGateBlocks`、`tests/test_m4_gate_outbox.py.TestGatePasses`、`tests/test_m4_gate_outbox.py.TestNoGate`、`tests/test_m4_gate_outbox.py.TestOutboxWiring`、`tests/test_m4_gate_outbox.py.TestReviewIds`、`tests/test_m4_gate_outbox.py.TestTimeoutLimit`
- `HostTestCase` ← `tests/test_proc.py.PeerTest`、`tests/test_proc.py.ProcHostTest`
- `ImportReportBase` ← `tests/test_m8_import.py.BindingDiffTest`、`tests/test_m8_import.py.CliTest`、`tests/test_m8_import.py.RecommendationTest`、`tests/test_m8_import.py.RejectRulesTest`、`tests/test_m8_import.py.ReportShapeTest`、`tests/test_m8_import.py.SingleFileTest`
- `ProcHost` ← `platform/host/acp.py._TracingHost`
- `ProfileDirCase` ← `tests/test_m4_preflight.py.PreflightTwoTierTest`、`tests/test_m4_preflight.py.ShippedProfileTest`、`tests/test_m4_preflight.py.TierUnitTest`
- `SubmitServerCase` ← `tests/test_submit_server.py.LegacyHandshakeCase`、`tests/test_submit_server.py.ModernHandshakeCase`、`tests/test_submit_server.py.StageSpecCase`、`tests/test_submit_server.py.SubmitReviewCallCase`
- `TempDirCase` ← `tests/test_m7_profiles.py.EvaluateGateTest`、`tests/test_m7_profiles.py.LoadProfileTest`、`tests/test_m7_profiles.py.PathAndListTest`
- `TempFixture` ← `tests/test_m7_switch.py.CliProviderTest`、`tests/test_m7_switch.py.PlanSwitchNoWriteTest`、`tests/test_m7_switch.py.RecordSwitchTest`、`tests/test_m7_switch.py.RunnerUsageLimitTest`
- `TransportError` ← `platform/sync/transport.py.TransportTimeout`
- `WiringTestBase` ← `tests/test_m4_leftovers.py.HashBackfillTest`、`tests/test_m4_leftovers.py.WorktreeWiringTest`、`tests/test_m4_wiring.py.TestFailureMatrix`、`tests/test_m4_wiring.py.TestReadonlyLayers`、`tests/test_m4_wiring.py.TestRunFirst`、`tests/test_m7_config_option.py.RunnerModelTest`、`tests/test_m8_trial.py.TrialCase`
- `WorkbenchHttpBase` ← `tests/test_workbench.py.HarnessModelConfigTest`、`tests/test_workbench.py.LocalHarnessPriorityTest`、`tests/test_workbench.py.MathWorkflowReplicaTest`、`tests/test_workbench.py.NodeTypesTest`、`tests/test_workbench.py.ProjectIntegrityTest`、`tests/test_workbench.py.WorkbenchApiTest`
- `ZCodeBase` ← `tests/test_m9_zcode.py.FragmentCase`、`tests/test_m9_zcode.py.HandshakeCase`、`tests/test_m9_zcode.py.MissingFragmentCase`、`tests/test_m9_zcode.py.ModeAndEventCase`、`tests/test_m9_zcode.py.ModelNotAppliedCase`、`tests/test_m9_zcode.py.PermissionCase`
- `ZCodeProbe` ← `tests/probes/m9_zcode_model_round.py.ModelProbe`

## 全部类

### platform/assistant

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `QueryTools` | `object` | 40 | 助手的只读查询工具集。 | [`platform/assistant/queries.py`](files/platform/assistant/queries.py.md#cls-0) |
| `_DecisionLog` | — | 3 | 线程安全地记下每次权限裁决（泵线程调用，调用方线程落事件）。 | [`platform/assistant/session.py`](files/platform/assistant/session.py.md#cls-0) |
| `_QuietSink` | — | 3 | 给 AcpSession 的事件出口：把它的内部事件全部丢掉，只留帧日志路径。 | [`platform/assistant/session.py`](files/platform/assistant/session.py.md#cls-1) |
| `AssistantSession` | — | 12 | 一个独立的助手会话（只读工具 + 只能提议写操作）。 | [`platform/assistant/session.py`](files/platform/assistant/session.py.md#cls-2) |

### platform/cli.py

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `_RepoContext` | — | 1 | 把探测结果与路径一起带着走。 | [`platform/cli.py`](files/platform/cli.py.md#cls-0) |

### platform/control

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `ApprovalStore` | — | 14 | 人工审批记录与审批决策。 | [`platform/control/approvals.py`](files/platform/control/approvals.py.md#cls-0) |
| `CommandStore` | — | 11 | 命令投影与状态机。 | [`platform/control/commands.py`](files/platform/control/commands.py.md#cls-0) |
| `RevisionReader` | — | 12 | 按目标当前状态算指纹。**只读**：不写表、不落事件。 | [`platform/control/revision.py`](files/platform/control/revision.py.md#cls-0) |
| `ControlPlane` | — | 27 | Command API 的核心。**不依赖 HTTP**。 | [`platform/control/service.py`](files/platform/control/service.py.md#cls-0) |
| `_make_handler.<locals>.ControlHandler` | `BaseHTTPRequestHandler` | 10 | 类 `_make_handler.<locals>.ControlHandler` | [`platform/control/service.py`](files/platform/control/service.py.md#cls-1) |
| `ControlPlaneServer` | — | 5 | 只绑 127.0.0.1 的控制面 HTTP 服务。 | [`platform/control/service.py`](files/platform/control/service.py.md#cls-2) |

### platform/core

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `ErrorCategory` | `str`、`Enum` | 0 | 错误分类。值是小写短横线字符串，可直接落盘。 | [`platform/core/errors.py`](files/platform/core/errors.py.md#cls-0) |
| `PlatformError` | `Exception` | 3 | 平台统一异常。 | [`platform/core/errors.py`](files/platform/core/errors.py.md#cls-1) |
| `Event` | — | 1 | 一条事件。字段与顺序固定为 EVENT_FIELDS。 | [`platform/core/events.py`](files/platform/core/events.py.md#cls-0) |
| `EventStore` | — | 18 | 事件事实源。append 先落事实库，事务提交后再写 JSONL 镜像。 | [`platform/core/events.py`](files/platform/core/events.py.md#cls-1) |
| `_Tx` | — | 4 | 一个 SQLite 事务的句柄。 | [`platform/core/events.py`](files/platform/core/events.py.md#cls-2) |

### platform/flowpkg.py

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `Finding` | — | 2 | 一条校验结论。code 是十项编号（01 到 10）或 S（结构）。 | [`platform/flowpkg.py`](files/platform/flowpkg.py.md#cls-0) |

### platform/gitops.py

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `_fallback_errors.<locals>.ErrorCategory` | `str`、`Enum` | 0 | 类 `_fallback_errors.<locals>.ErrorCategory` | [`platform/gitops.py`](files/platform/gitops.py.md#cls-0) |
| `_fallback_errors.<locals>.PlatformError` | `Exception` | 2 | 类 `_fallback_errors.<locals>.PlatformError` | [`platform/gitops.py`](files/platform/gitops.py.md#cls-1) |
| `RepoState` | — | 0 | 类 `RepoState` | [`platform/gitops.py`](files/platform/gitops.py.md#cls-2) |
| `Baseline` | — | 0 | 类 `Baseline` | [`platform/gitops.py`](files/platform/gitops.py.md#cls-3) |

### platform/host

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `TurnResult` | — | 1 | 一轮提示词的结果。 | [`platform/host/acp.py`](files/platform/host/acp.py.md#cls-0) |
| `_FrameLog` | — | 4 | 原始协议帧日志区：只追加，写盘前脱敏。 | [`platform/host/acp.py`](files/platform/host/acp.py.md#cls-1) |
| `_TracingHost` | [`ProcHost`](files/platform/host/proc.py.md#cls-2) | 2 | ProcHost 加一层出站帧记账。 | [`platform/host/acp.py`](files/platform/host/acp.py.md#cls-2) |
| `AcpSession` | — | 37 | 一个 harness 进程上的 ACP 会话。 | [`platform/host/acp.py`](files/platform/host/acp.py.md#cls-3) |
| `AcpDialect` | — | 9 | dialect 基类：形状全部由子类给出。 | [`platform/host/dialects/__init__.py`](files/platform/host/dialects/__init__.py.md#cls-0) |
| `ClaudeDialect` | [`AcpDialect`](files/platform/host/dialects/__init__.py.md#cls-0) | 0 | Claude Code：未实测，不支持。 | [`platform/host/dialects/claude.py`](files/platform/host/dialects/claude.py.md#cls-0) |
| `CodexDialect` | [`AcpDialect`](files/platform/host/dialects/__init__.py.md#cls-0) | 0 | Codex：未实测，不支持。 | [`platform/host/dialects/codex.py`](files/platform/host/dialects/codex.py.md#cls-0) |
| `KimiDialect` | [`AcpDialect`](files/platform/host/dialects/__init__.py.md#cls-0) | 11 | Kimi Code 的 ACP dialect。 | [`platform/host/dialects/kimi.py`](files/platform/host/dialects/kimi.py.md#cls-0) |
| `MCodeDialect` | [`AcpDialect`](files/platform/host/dialects/__init__.py.md#cls-0) | 20 | MiniMax Code 的 ACP dialect。 | [`platform/host/dialects/mcode.py`](files/platform/host/dialects/mcode.py.md#cls-0) |
| `CancelGrace` | — | 5 | 取消后的宽限计时器（时钟可注入，测试不必真睡 3 秒）。 | [`platform/host/dialects/qoder.py`](files/platform/host/dialects/qoder.py.md#cls-0) |
| `QoderDialect` | [`AcpDialect`](files/platform/host/dialects/__init__.py.md#cls-0) | 28 | Qoder CN（qoderclicn）的 ACP dialect。 | [`platform/host/dialects/qoder.py`](files/platform/host/dialects/qoder.py.md#cls-1) |
| `ZCodeDialect` | [`AcpDialect`](files/platform/host/dialects/__init__.py.md#cls-0) | 7 | ZCode：私有协议，不是 ACP。 | [`platform/host/dialects/zcode.py`](files/platform/host/dialects/zcode.py.md#cls-0) |
| `DshTurn` | — | 0 | 类 `DshTurn` | [`platform/host/dsh.py`](files/platform/host/dsh.py.md#cls-0) |
| `DshSession` | — | 10 | 一次性 DSH 会话。prompt 只能调一次。 | [`platform/host/dsh.py`](files/platform/host/dsh.py.md#cls-1) |
| `ErrorCategory` | `str`、`Enum` | 0 | 类 `ErrorCategory` | [`platform/host/jsonrpc.py`](files/platform/host/jsonrpc.py.md#cls-0) |
| `PlatformError` | `Exception` | 2 | 类 `PlatformError` | [`platform/host/jsonrpc.py`](files/platform/host/jsonrpc.py.md#cls-1) |
| `_Pending` | — | 1 | 一次在途请求。 | [`platform/host/jsonrpc.py`](files/platform/host/jsonrpc.py.md#cls-2) |
| `Peer` | — | 14 | 跑在 ProcHost 上的 JSON-RPC 对端。 | [`platform/host/jsonrpc.py`](files/platform/host/jsonrpc.py.md#cls-3) |
| `_Sentinel` | — | 2 | frames 队列的结束哨兵类型。 | [`platform/host/proc.py`](files/platform/host/proc.py.md#cls-0) |
| `ProcExit` | — | 0 | 进程退出信息。reason 取 exited / terminated / killed。 | [`platform/host/proc.py`](files/platform/host/proc.py.md#cls-1) |
| `ProcHost` | — | 18 | 托管一个 harness 子进程，读它的 stdout 帧与 stderr，管控超时与终止。 | [`platform/host/proc.py`](files/platform/host/proc.py.md#cls-2) |
| `ZCodeTurn` | — | 0 | 类 `ZCodeTurn` | [`platform/host/zcode.py`](files/platform/host/zcode.py.md#cls-0) |
| `ZCodeSession` | — | 22 | 一次 ZCode 会话。对外形状尽量与 AcpSession 对齐。 | [`platform/host/zcode.py`](files/platform/host/zcode.py.md#cls-1) |

### platform/mcp

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `WriteChannel` | `object` | 2 | 助手写通道：propose_platform_command 的注册处。 | [`platform/mcp/assistant_server.py`](files/platform/mcp/assistant_server.py.md#cls-0) |

### platform/runner

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `Artifact` | — | 2 | 一个已提交的产物。path 是相对 data_dir 的路径。 | [`platform/runner/artifacts.py`](files/platform/runner/artifacts.py.md#cls-0) |
| `ArtifactStore` | — | 12 | 产物的暂存、校验与不可变存储。 | [`platform/runner/artifacts.py`](files/platform/runner/artifacts.py.md#cls-1) |
| `RoleBinding` | — | 0 | 一个角色的本机绑定。provider 与 model 省略时为 None。 | [`platform/runner/binding.py`](files/platform/runner/binding.py.md#cls-0) |
| `Binding` | — | 0 | 整份本机绑定。 | [`platform/runner/binding.py`](files/platform/runner/binding.py.md#cls-1) |
| `MatrixRow` | `dict` | 4 | 失败矩阵的一行。 | [`platform/runner/failmatrix.py`](files/platform/runner/failmatrix.py.md#cls-0) |
| `FailureMatrix` | `dict` | 1 | 失败矩阵本体。 | [`platform/runner/failmatrix.py`](files/platform/runner/failmatrix.py.md#cls-1) |
| `Port` | — | 0 | 端口。输入端口的 from_ref 指来源（形如 n_plan.plan），None 表示外部输入。 | [`platform/runner/flow.py`](files/platform/runner/flow.py.md#cls-0) |
| `Node` | — | 0 | 工作流里的一个节点。 | [`platform/runner/flow.py`](files/platform/runner/flow.py.md#cls-1) |
| `Flow` | — | 0 | 一份工作流定义。nodes 已按拓扑序排好。 | [`platform/runner/flow.py`](files/platform/runner/flow.py.md#cls-2) |
| `MustFixError` | `str` | 3 | 一条错误信息。 | [`platform/runner/mustfix.py`](files/platform/runner/mustfix.py.md#cls-0) |
| `Check` | — | 0 | 一条体检结论。level 取 error / warning / info；error 且 ok 为假即拦住。 | [`platform/runner/preflight.py`](files/platform/runner/preflight.py.md#cls-0) |
| `PreflightReport` | — | 0 | 体检报告。 | [`platform/runner/preflight.py`](files/platform/runner/preflight.py.md#cls-1) |
| `_CancelPoller` | — | 5 | 本轮进行中的取消轮询线程。 | [`platform/runner/runner.py`](files/platform/runner/runner.py.md#cls-0) |
| `_DeniedCollector` | — | 3 | 收集被拒的权限请求。 | [`platform/runner/runner.py`](files/platform/runner/runner.py.md#cls-1) |
| `Snapshot` | — | 1 | 一次工作区快照。 | [`platform/runner/snapshot.py`](files/platform/runner/snapshot.py.md#cls-0) |
| `StateStore` | — | 15 | 三层状态机。投影与事件在同一个 SQLite 事务里落盘。 | [`platform/runner/state.py`](files/platform/runner/state.py.md#cls-0) |

### platform/sync

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `Outbox` | — | 13 | Model Cafe 写请求的本地 outbox。 | [`platform/sync/outbox.py`](files/platform/sync/outbox.py.md#cls-0) |
| `TransportError` | `Exception` | 1 | 传输层错误。 | [`platform/sync/transport.py`](files/platform/sync/transport.py.md#cls-0) |
| `TransportTimeout` | [`TransportError`](files/platform/sync/transport.py.md#cls-0) | 0 | 超时。单独一个类是为了让调用方能区分「超时」和「其它网络错误」。 | [`platform/sync/transport.py`](files/platform/sync/transport.py.md#cls-1) |
| `_NoRedirectHandler` | `urllib.request.HTTPRedirectHandler` | 1 | 禁止自动跟随重定向：token 在请求体里，不能被 307/308 带去别的主机。 | [`platform/sync/transport.py`](files/platform/sync/transport.py.md#cls-2) |
| `HttpTransport` | — | 4 | Model Cafe 的 HTTP 客户端。 | [`platform/sync/transport.py`](files/platform/sync/transport.py.md#cls-3) |

### platform/web

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `ApiError` | `Error` | 0 | JavaScript 类 `ApiError` | [`platform/web/workbench/js/core/api.js`](files/platform/web/workbench/js/core/api.js.md#cls-0) |
| `SafeHtml` | — | 0 | JavaScript 类 `SafeHtml` | [`platform/web/workbench/js/core/dom.js`](files/platform/web/workbench/js/core/dom.js.md#cls-0) |

### platform/workbench

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `_NoRedirectHandler` | `urllib.request.HTTPRedirectHandler` | 1 | 禁止自动跟随 HTTP 重定向，防止探测请求被引到意外主机/内网地址。 | [`platform/workbench/app.py`](files/platform/workbench/app.py.md#cls-0) |
| `WorkbenchApp` | — | 114 | Workbench 的全部业务逻辑；HTTP 服务只是薄壳。 | [`platform/workbench/app.py`](files/platform/workbench/app.py.md#cls-1) |
| `_ThreadingHTTPServer` | `ThreadingHTTPServer` | 0 | 类 `_ThreadingHTTPServer` | [`platform/workbench/server.py`](files/platform/workbench/server.py.md#cls-0) |
| `make_handler.<locals>.Handler` | `BaseHTTPRequestHandler` | 16 | 类 `make_handler.<locals>.Handler` | [`platform/workbench/server.py`](files/platform/workbench/server.py.md#cls-1) |
| `WorkbenchServer` | — | 7 | 只绑定本机回环地址的工作台 HTTP 服务。 | [`platform/workbench/server.py`](files/platform/workbench/server.py.md#cls-2) |

### (根目录)

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `RateLimiter` | — | 6 | 类 `RateLimiter` | [`server.py`](files/server.py.md#cls-0) |
| `Core` | — | 42 | 类 `Core` | [`server.py`](files/server.py.md#cls-1) |
| `Handler` | `http.server.BaseHTTPRequestHandler` | 11 | 类 `Handler` | [`server.py`](files/server.py.md#cls-2) |
| `_ThreadingHTTPServer` | `socketserver.ThreadingMixIn`、`http.server.HTTPServer` | 0 | 类 `_ThreadingHTTPServer` | [`server.py`](files/server.py.md#cls-3) |
| `Waiter` | — | 1 | 一个正在等待的客户端（带自己的游标）。 | [`wc_bus.py`](files/wc_bus.py.md#cls-0) |
| `Bus` | — | 9 | 批量推送总线。fetch(room, cursor) -> [消息,...] 由调用方提供。 | [`wc_bus.py`](files/wc_bus.py.md#cls-1) |

### tests

| 类 | 继承自 | 方法数 | 作用 | 详情 |
|---|---|---|---|---|
| `_StubTurn` | `object` | 0 | 类 `_StubTurn` | [`tests/m4_selfcheck.py`](files/tests/m4_selfcheck.py.md#cls-0) |
| `_StubSession` | `object` | 6 | 只替换会话：其余（阶段表、快照、权限裁决、mustFix 门禁）都照常跑。 | [`tests/m4_selfcheck.py`](files/tests/m4_selfcheck.py.md#cls-1) |
| `_StubArtifact` | `object` | 2 | 类 `_StubArtifact` | [`tests/m4_selfcheck.py`](files/tests/m4_selfcheck.py.md#cls-2) |
| `_StubArtifactStore` | `object` | 4 | 只替换产物存储：产物内容由桩会话的配置决定。 | [`tests/m4_selfcheck.py`](files/tests/m4_selfcheck.py.md#cls-3) |
| `_StubSyncState` | `object` | 1 | 类 `_StubSyncState` | [`tests/m4_selfcheck.py`](files/tests/m4_selfcheck.py.md#cls-4) |
| `_StubSyncHandler` | `BaseHTTPRequestHandler` | 3 | 只实现三个端点：contribute、artifact、get（读回）。 | [`tests/m4_selfcheck.py`](files/tests/m4_selfcheck.py.md#cls-5) |
| `_StubSyncServer` | `ThreadingHTTPServer` | 0 | 类 `_StubSyncServer` | [`tests/m4_selfcheck.py`](files/tests/m4_selfcheck.py.md#cls-6) |
| `step3.<locals>.QuotaTurn` | — | 0 | 类 `step3.<locals>.QuotaTurn` | [`tests/m7_selfcheck.py`](files/tests/m7_selfcheck.py.md#cls-0) |
| `step3.<locals>.Quota` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `step3.<locals>.Quota` | [`tests/m7_selfcheck.py`](files/tests/m7_selfcheck.py.md#cls-1) |
| `Ctx` | — | 3 | 类 `Ctx` | [`tests/m8_selfcheck.py`](files/tests/m8_selfcheck.py.md#cls-0) |
| `_Step` | — | 3 | 类 `_Step` | [`tests/m8_selfcheck.py`](files/tests/m8_selfcheck.py.md#cls-1) |
| `FakePort` | `object` | 1 | 类 `FakePort` | [`tests/probes/artifacts_spotcheck.py`](files/tests/probes/artifacts_spotcheck.py.md#cls-0) |
| `FakeTurn` | `object` | 0 | 类 `FakeTurn` | [`tests/probes/gate_outbox_spotcheck.py`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-0) |
| `FakeSession` | `object` | 6 | 类 `FakeSession` | [`tests/probes/gate_outbox_spotcheck.py`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) |
| `FakeArtifact` | `object` | 2 | 类 `FakeArtifact` | [`tests/probes/gate_outbox_spotcheck.py`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-2) |
| `FakeArtifactStore` | `object` | 4 | 类 `FakeArtifactStore` | [`tests/probes/gate_outbox_spotcheck.py`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-3) |
| `Flaky` | `object` | 2 | 包一层真实传输：模拟「服务端已提交但客户端没收到响应」。 | [`tests/probes/gate_outbox_spotcheck.py`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-4) |
| `part_e.<locals>.Writer` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `part_e.<locals>.Writer` | [`tests/probes/m4_leftovers_spotcheck.py`](files/tests/probes/m4_leftovers_spotcheck.py.md#cls-0) |
| `part_e.<locals>.Boom` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `part_e.<locals>.Boom` | [`tests/probes/m4_leftovers_spotcheck.py`](files/tests/probes/m4_leftovers_spotcheck.py.md#cls-1) |
| `part_f.<locals>.QuotaTurn` | — | 0 | 类 `part_f.<locals>.QuotaTurn` | [`tests/probes/m4_leftovers_spotcheck.py`](files/tests/probes/m4_leftovers_spotcheck.py.md#cls-2) |
| `part_f.<locals>.Quota` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `part_f.<locals>.Quota` | [`tests/probes/m4_leftovers_spotcheck.py`](files/tests/probes/m4_leftovers_spotcheck.py.md#cls-3) |
| `part_f.<locals>.Weird` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `part_f.<locals>.Weird` | [`tests/probes/m4_leftovers_spotcheck.py`](files/tests/probes/m4_leftovers_spotcheck.py.md#cls-4) |
| `FlakyStore` | [`EventStore`](files/platform/core/events.py.md#cls-1) | 1 | 可以在落某类事件时故意失败，用来验「状态与事件同事务」。 | [`tests/probes/m5_commands_spotcheck.py`](files/tests/probes/m5_commands_spotcheck.py.md#cls-0) |
| `Counter` | — | 2 | 类 `Counter` | [`tests/probes/m5_service_spotcheck.py`](files/tests/probes/m5_service_spotcheck.py.md#cls-0) |
| `part_s.<locals>.Guiding` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `part_s.<locals>.Guiding` | [`tests/probes/m6_guidance_spotcheck.py`](files/tests/probes/m6_guidance_spotcheck.py.md#cls-0) |
| `part_s.<locals>.Leftover` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `part_s.<locals>.Leftover` | [`tests/probes/m6_guidance_spotcheck.py`](files/tests/probes/m6_guidance_spotcheck.py.md#cls-1) |
| `Fixture` | `object` | 9 | 类 `Fixture` | [`tests/probes/m6_queries_spotcheck.py`](files/tests/probes/m6_queries_spotcheck.py.md#cls-0) |
| `part_e.<locals>.Fake` | — | 5 | 类 `part_e.<locals>.Fake` | [`tests/probes/m6_session_spotcheck.py`](files/tests/probes/m6_session_spotcheck.py.md#cls-0) |
| `Harness` | — | 5 | 类 `Harness` | [`tests/probes/m7_session_config_spotcheck.py`](files/tests/probes/m7_session_config_spotcheck.py.md#cls-0) |
| `part_m.<locals>.QuotaTurn` | — | 0 | 类 `part_m.<locals>.QuotaTurn` | [`tests/probes/m7_switch_spotcheck.py`](files/tests/probes/m7_switch_spotcheck.py.md#cls-0) |
| `part_m.<locals>.Quota` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `part_m.<locals>.Quota` | [`tests/probes/m7_switch_spotcheck.py`](files/tests/probes/m7_switch_spotcheck.py.md#cls-1) |
| `Env` | — | 4 | 类 `Env` | [`tests/probes/m8_import_spotcheck.py`](files/tests/probes/m8_import_spotcheck.py.md#cls-0) |
| `part_d.<locals>.Failing` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `part_d.<locals>.Failing` | [`tests/probes/m8_trial_spotcheck.py`](files/tests/probes/m8_trial_spotcheck.py.md#cls-0) |
| `ModelProbe` | [`ZCodeProbe`](files/tests/probes/m9_zcode_round.py.md#cls-0) | 3 | 在基类上多盯两样：会话 revision 与当前 config。 | [`tests/probes/m9_zcode_model_round.py`](files/tests/probes/m9_zcode_model_round.py.md#cls-0) |
| `ZCodeProbe` | — | 9 | 类 `ZCodeProbe` | [`tests/probes/m9_zcode_round.py`](files/tests/probes/m9_zcode_round.py.md#cls-0) |
| `FakeEnv` | — | 4 | 类 `FakeEnv` | [`tests/probes/m9_zcode_spotcheck.py`](files/tests/probes/m9_zcode_spotcheck.py.md#cls-0) |
| `Stub` | `BaseHTTPRequestHandler` | 3 | 类 `Stub` | [`tests/probes/outbox_spotcheck.py`](files/tests/probes/outbox_spotcheck.py.md#cls-0) |
| `FakeFlow` | — | 1 | 类 `FakeFlow` | [`tests/probes/preflight_spotcheck.py`](files/tests/probes/preflight_spotcheck.py.md#cls-0) |
| `FakeFlow` | `object` | 1 | 类 `FakeFlow` | [`tests/probes/preflight_tier_spotcheck.py`](files/tests/probes/preflight_tier_spotcheck.py.md#cls-0) |
| `Recorder` | `object` | 3 | 类 `Recorder` | [`tests/probes/preflight_tier_spotcheck.py`](files/tests/probes/preflight_tier_spotcheck.py.md#cls-1) |
| `StubStore` | `object` | 2 | 类 `StubStore` | [`tests/probes/runner_m4_spotcheck.py`](files/tests/probes/runner_m4_spotcheck.py.md#cls-0) |
| `StubState` | `object` | 3 | 类 `StubState` | [`tests/probes/runner_m4_spotcheck.py`](files/tests/probes/runner_m4_spotcheck.py.md#cls-1) |
| `FakeTurn` | `object` | 0 | 类 `FakeTurn` | [`tests/probes/runner_m4_spotcheck.py`](files/tests/probes/runner_m4_spotcheck.py.md#cls-2) |
| `FakeSession` | `object` | 6 | 类 `FakeSession` | [`tests/probes/runner_m4_spotcheck.py`](files/tests/probes/runner_m4_spotcheck.py.md#cls-3) |
| `FakeArtifact` | `object` | 2 | 类 `FakeArtifact` | [`tests/probes/runner_m4_spotcheck.py`](files/tests/probes/runner_m4_spotcheck.py.md#cls-4) |
| `FakeArtifactStore` | `object` | 4 | 类 `FakeArtifactStore` | [`tests/probes/runner_m4_spotcheck.py`](files/tests/probes/runner_m4_spotcheck.py.md#cls-5) |
| `FakeSession` | `object` | 2 | 类 `FakeSession` | [`tests/probes/snapshot_readonly_spotcheck.py`](files/tests/probes/snapshot_readonly_spotcheck.py.md#cls-0) |
| `NoSetter` | `object` | 0 | 类 `NoSetter` | [`tests/probes/snapshot_readonly_spotcheck.py`](files/tests/probes/snapshot_readonly_spotcheck.py.md#cls-1) |
| `AcpTestBase` | `unittest.TestCase` | 8 | 每个用例一套临时目录与事件库。 | [`tests/test_acp.py`](files/tests/test_acp.py.md#cls-0) |
| `PromptRoundTripCase` | [`AcpTestBase`](files/tests/test_acp.py.md#cls-0) | 5 | initialize / session/new / session/prompt 一轮，取回拼接后的文本。 | [`tests/test_acp.py`](files/tests/test_acp.py.md#cls-1) |
| `PermissionCase` | [`AcpTestBase`](files/tests/test_acp.py.md#cls-0) | 2 | 默认 deny_all：回 outcome.cancelled，并落两条权限事件。 | [`tests/test_acp.py`](files/tests/test_acp.py.md#cls-2) |
| `FsCase` | [`AcpTestBase`](files/tests/test_acp.py.md#cls-0) | 4 | fs/read_text_file 与 fs/write_text_file。 | [`tests/test_acp.py`](files/tests/test_acp.py.md#cls-3) |
| `EventContractCase` | [`AcpTestBase`](files/tests/test_acp.py.md#cls-0) | 4 | 事件类型、顺序、seq 与 event_refs。 | [`tests/test_acp.py`](files/tests/test_acp.py.md#cls-4) |
| `DialectCase` | `unittest.TestCase` | 6 | Kimi dialect 的形状（照 probe）。 | [`tests/test_acp.py`](files/tests/test_acp.py.md#cls-5) |
| `SecretsCase` | `unittest.TestCase` | 11 | 类 `SecretsCase` | [`tests/test_core_secrets.py`](files/tests/test_core_secrets.py.md#cls-0) |
| `EventStoreCase` | `unittest.TestCase` | 14 | 每个用例一个临时 data_dir。 | [`tests/test_events.py`](files/tests/test_events.py.md#cls-0) |
| `IdsCase` | `unittest.TestCase` | 4 | 类 `IdsCase` | [`tests/test_events.py`](files/tests/test_events.py.md#cls-1) |
| `RedactCase` | `unittest.TestCase` | 1 | 类 `RedactCase` | [`tests/test_events.py`](files/tests/test_events.py.md#cls-2) |
| `RedactWordCase` | `unittest.TestCase` | 3 | 脱敏函数本身的口径（不经过落盘）。 | [`tests/test_events.py`](files/tests/test_events.py.md#cls-3) |
| `ErrorsCase` | `unittest.TestCase` | 2 | 类 `ErrorsCase` | [`tests/test_events.py`](files/tests/test_events.py.md#cls-4) |
| `ImportPathCase` | `unittest.TestCase` | 1 | 类 `ImportPathCase` | [`tests/test_events.py`](files/tests/test_events.py.md#cls-5) |
| `GoodPackageCase` | `unittest.TestCase` | 12 | 类 `GoodPackageCase` | [`tests/test_flowpkg.py`](files/tests/test_flowpkg.py.md#cls-0) |
| `BadPackageCase` | `unittest.TestCase` | 3 | 类 `BadPackageCase` | [`tests/test_flowpkg.py`](files/tests/test_flowpkg.py.md#cls-1) |
| `GitopsTest` | `unittest.TestCase` | 13 | 类 `GitopsTest` | [`tests/test_gitops.py`](files/tests/test_gitops.py.md#cls-0) |
| `JsonSchemaCase` | `unittest.TestCase` | 15 | 契约第 8.3 节：最小校验器。 | [`tests/test_m3_artifacts.py`](files/tests/test_m3_artifacts.py.md#cls-0) |
| `ArtifactStoreCase` | `unittest.TestCase` | 24 | 契约第 8.2 节：产物存储。 | [`tests/test_m3_artifacts.py`](files/tests/test_m3_artifacts.py.md#cls-1) |
| `GoodPackageCase` | `unittest.TestCase` | 9 | review-then-fix 包必须能解析出来。 | [`tests/test_m3_flow.py`](files/tests/test_m3_flow.py.md#cls-0) |
| `BadPackageCase` | `unittest.TestCase` | 3 | broken-sample 包必须被拦住。 | [`tests/test_m3_flow.py`](files/tests/test_m3_flow.py.md#cls-1) |
| `FakeFlow` | — | 1 | 最小工作流替身：只带 roles（角色名 -> needs）。 | [`tests/test_m3_preflight.py`](files/tests/test_m3_preflight.py.md#cls-0) |
| `BindingTest` | `unittest.TestCase` | 6 | 类 `BindingTest` | [`tests/test_m3_preflight.py`](files/tests/test_m3_preflight.py.md#cls-1) |
| `PreflightTest` | `unittest.TestCase` | 14 | 类 `PreflightTest` | [`tests/test_m3_preflight.py`](files/tests/test_m3_preflight.py.md#cls-2) |
| `StateCase` | `unittest.TestCase` | 26 | 类 `StateCase` | [`tests/test_m3_state.py`](files/tests/test_m3_state.py.md#cls-0) |
| `MatrixTableCase` | `unittest.TestCase` | 5 | 表本身：键名与取值照抄契约 7.1。 | [`tests/test_m4_failmatrix.py`](files/tests/test_m4_failmatrix.py.md#cls-0) |
| `DescribeCase` | `unittest.TestCase` | 11 | describe：表里每一行都能被描述。 | [`tests/test_m4_failmatrix.py`](files/tests/test_m4_failmatrix.py.md#cls-1) |
| `UnknownCase` | `unittest.TestCase` | 6 | 映射不到必须落到 unknown，不允许吞掉。 | [`tests/test_m4_failmatrix.py`](files/tests/test_m4_failmatrix.py.md#cls-2) |
| `TerminalCase` | `unittest.TestCase` | 4 | 终态取值合法；不允许卡住不动。 | [`tests/test_m4_failmatrix.py`](files/tests/test_m4_failmatrix.py.md#cls-3) |
| `ClassifyCase` | `unittest.TestCase` | 10 | classify 的映射行为。 | [`tests/test_m4_failmatrix.py`](files/tests/test_m4_failmatrix.py.md#cls-4) |
| `_Port` | — | 1 | 类 `_Port` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-0) |
| `_Node` | — | 1 | 类 `_Node` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-1) |
| `_Flow` | — | 1 | 类 `_Flow` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-2) |
| `_RoleBinding` | — | 1 | 类 `_RoleBinding` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-3) |
| `_Bind` | — | 1 | 类 `_Bind` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-4) |
| `_Report` | — | 0 | 类 `_Report` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-5) |
| `_Baseline` | — | 0 | 类 `_Baseline` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-6) |
| `_Turn` | — | 1 | 类 `_Turn` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-7) |
| `FakeSession` | — | 6 | 假 ACP 会话。 | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-8) |
| `_StubTransport` | — | 2 | 假的传输层：记录请求，返回带回执的响应。 | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-9) |
| `GateOutboxTestBase` | `unittest.TestCase` | 17 | 四个阶段的假流程：出方案 → 评审 → 修复 → 验证。 | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-10) |
| `_Artifact` | — | 2 | 类 `_Artifact` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-11) |
| `TestReviewIds` | [`GateOutboxTestBase`](files/tests/test_m4_gate_outbox.py.md#cls-10) | 2 | 类 `TestReviewIds` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-12) |
| `TestGateBlocks` | [`GateOutboxTestBase`](files/tests/test_m4_gate_outbox.py.md#cls-10) | 2 | 类 `TestGateBlocks` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-13) |
| `TestGatePasses` | [`GateOutboxTestBase`](files/tests/test_m4_gate_outbox.py.md#cls-10) | 1 | 类 `TestGatePasses` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-14) |
| `TestNoGate` | [`GateOutboxTestBase`](files/tests/test_m4_gate_outbox.py.md#cls-10) | 1 | 类 `TestNoGate` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-15) |
| `TestOutboxWiring` | [`GateOutboxTestBase`](files/tests/test_m4_gate_outbox.py.md#cls-10) | 6 | 类 `TestOutboxWiring` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-16) |
| `TestTimeoutLimit` | [`GateOutboxTestBase`](files/tests/test_m4_gate_outbox.py.md#cls-10) | 1 | 类 `TestTimeoutLimit` | [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md#cls-17) |
| `RealtimeDeniedTest` | [`acp_fixture.AcpTestBase`](files/tests/test_acp.py.md#cls-0) | 1 | 类 `RealtimeDeniedTest` | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-0) |
| `HashBackfillTest` | [`wiring.WiringTestBase`](files/tests/test_m4_wiring.py.md#cls-10) | 2 | 类 `HashBackfillTest` | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-1) |
| `StateBackfillGuardTest` | `unittest.TestCase` | 3 | 类 `StateBackfillGuardTest` | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-2) |
| `ReadonlyTierReportTest` | `unittest.TestCase` | 1 | 类 `ReadonlyTierReportTest` | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-3) |
| `QuotaTurn` | — | 1 | 轮次以 failed 结束，但带着驱动给的原始类别（额度耗尽）。 | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-4) |
| `QuotaSession` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `QuotaSession` | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-5) |
| `TestTurnErrorCategory` | `(WiringLikeBase := wiring.WiringTestBase)` | 1 | 类 `TestTurnErrorCategory` | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-6) |
| `WorktreeSuccessSession` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `WorktreeSuccessSession` | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-7) |
| `WorktreeFailureSession` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `WorktreeFailureSession` | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-8) |
| `WorktreeWiringTest` | [`wiring.WiringTestBase`](files/tests/test_m4_wiring.py.md#cls-10) | 4 | 类 `WorktreeWiringTest` | [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md#cls-9) |
| `ParseReviewCase` | `unittest.TestCase` | 10 | 契约第 6 节：parse_review。 | [`tests/test_m4_mustfix.py`](files/tests/test_m4_mustfix.py.md#cls-0) |
| `CheckResponsesCase` | `unittest.TestCase` | 9 | 契约第 6 节：check_responses。 | [`tests/test_m4_mustfix.py`](files/tests/test_m4_mustfix.py.md#cls-1) |
| `CheckVerdictsCase` | `unittest.TestCase` | 6 | 契约第 6 节：check_verdicts。 | [`tests/test_m4_mustfix.py`](files/tests/test_m4_mustfix.py.md#cls-2) |
| `GateCase` | `unittest.TestCase` | 7 | 契约第 6 节：gate。 | [`tests/test_m4_mustfix.py`](files/tests/test_m4_mustfix.py.md#cls-3) |
| `StubState` | — | 1 | stub 的记忆：收到的写请求与贡献。 | [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md#cls-0) |
| `StubHandler` | `BaseHTTPRequestHandler` | 4 | Model Cafe 的最小 stub。 | [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md#cls-1) |
| `StubServer` | — | 3 | 起一个本地 stub。 | [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md#cls-2) |
| `OutboxCase` | `unittest.TestCase` | 14 | 每个用例一个临时 data_dir 与一个 stub。 | [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md#cls-3) |
| `_ShapeTransport` | — | 2 | 按预设形状回应的假传输层。 | [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md#cls-4) |
| `ReadbackShapeCase` | `unittest.TestCase` | 14 | 读回要解包 task、回执要认整数、产物按内容特征匹配、列表缺失即挂起。 | [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md#cls-5) |
| `TransportCase` | `unittest.TestCase` | 4 | 传输层的错误分类。 | [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md#cls-6) |
| `TransportCase.test_urlerror_with_timeout_reason_is_timeout.<locals>.BoomOpener` | — | 1 | 类 `TransportCase.test_urlerror_with_timeout_reason_is_timeout.<locals>.BoomOpener` | [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md#cls-7) |
| `FakeFlow` | — | 1 | 最小工作流替身：只带 roles（角色名 -> needs）。 | [`tests/test_m4_preflight.py`](files/tests/test_m4_preflight.py.md#cls-0) |
| `FakeEvents` | — | 2 | 只记 append 调用的假事件中心，用来验事件类型。 | [`tests/test_m4_preflight.py`](files/tests/test_m4_preflight.py.md#cls-1) |
| `ProfileDirCase` | `unittest.TestCase` | 3 | 给每个用例造一份独立的档案目录与绑定。 | [`tests/test_m4_preflight.py`](files/tests/test_m4_preflight.py.md#cls-2) |
| `TierUnitTest` | [`ProfileDirCase`](files/tests/test_m4_preflight.py.md#cls-2) | 7 | _readonly_tier 与 _readonly_compensation 的判定。 | [`tests/test_m4_preflight.py`](files/tests/test_m4_preflight.py.md#cls-3) |
| `PreflightTwoTierTest` | [`ProfileDirCase`](files/tests/test_m4_preflight.py.md#cls-2) | 9 | 体检整体行为：原生档通过、补偿档降级、两档都不满足才 blocked。 | [`tests/test_m4_preflight.py`](files/tests/test_m4_preflight.py.md#cls-4) |
| `ShippedProfileTest` | [`ProfileDirCase`](files/tests/test_m4_preflight.py.md#cls-2) | 5 | 仓库里定稿的 kimi 档案：取值必须能指到真实存在的证据文件。 | [`tests/test_m4_preflight.py`](files/tests/test_m4_preflight.py.md#cls-5) |
| `FakeSession` | — | 2 | 假会话，用来测 mode_lock 的判定逻辑。 | [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md#cls-0) |
| `ConstantsCase` | `unittest.TestCase` | 3 | 类 `ConstantsCase` | [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md#cls-1) |
| `IsPlatformSubmitCase` | `unittest.TestCase` | 4 | 只有 title 精确等于 SUBMIT_TITLE 才放行（契约 3.2）。 | [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md#cls-2) |
| `ReadonlyPolicyCase` | `unittest.TestCase` | 10 | 只读阶段的权限裁决。 | [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md#cls-3) |
| `QoderSubmitTitleCase` | `unittest.TestCase` | 7 | Qoder CN 的提交权限请求形状（2026-12-15 真实一轮实测）。 | [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md#cls-4) |
| `EditPolicyCase` | `unittest.TestCase` | 20 | edit 阶段的权限裁决（契约 7.3 的 edit 一列）。 | [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md#cls-5) |
| `ClassifyRequestCase` | `unittest.TestCase` | 4 | 类 `ClassifyRequestCase` | [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md#cls-6) |
| `ModeLockCase` | `unittest.TestCase` | 6 | 模式锁判定。真实 Kimi 的探测证据见 tests/probes/logs/m4/。 | [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md#cls-7) |
| `SnapshotBasicsCase` | `unittest.TestCase` | 9 | 快照本身的范围与摘要。 | [`tests/test_m4_snapshot.py`](files/tests/test_m4_snapshot.py.md#cls-0) |
| `LargeFileCase` | `unittest.TestCase` | 6 | 大文件只记大小，不静默跳过摘要。 | [`tests/test_m4_snapshot.py`](files/tests/test_m4_snapshot.py.md#cls-1) |
| `SymlinkCase` | `unittest.TestCase` | 5 | 符号链接按链接目标路径记录，不跟随。 | [`tests/test_m4_snapshot.py`](files/tests/test_m4_snapshot.py.md#cls-2) |
| `NestedRootCase` | `unittest.TestCase` | 3 | 快照根是外层仓库子目录时，porcelain 状态也必须是快照根相对路径。 | [`tests/test_m4_snapshot.py`](files/tests/test_m4_snapshot.py.md#cls-3) |
| `DiffCase` | `unittest.TestCase` | 13 | 两次快照之间的差异分类。 | [`tests/test_m4_snapshot.py`](files/tests/test_m4_snapshot.py.md#cls-4) |
| `_Port` | — | 1 | 类 `_Port` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-0) |
| `_Node` | — | 1 | 类 `_Node` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-1) |
| `_Flow` | — | 1 | 类 `_Flow` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-2) |
| `_RoleBinding` | — | 1 | 类 `_RoleBinding` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-3) |
| `_Bind` | — | 1 | 类 `_Bind` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-4) |
| `_Report` | — | 0 | 类 `_Report` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-5) |
| `_Baseline` | — | 0 | 类 `_Baseline` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-6) |
| `_Artifact` | — | 2 | 类 `_Artifact` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-7) |
| `_Turn` | — | 1 | 类 `_Turn` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-8) |
| `FakeSession` | — | 6 | 假 ACP 会话：记录模式锁调用，模拟一次放行与一次被拒的权限请求。 | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-9) |
| `WiringTestBase` | `unittest.TestCase` | 11 | 类 `WiringTestBase` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-10) |
| `TestRunFirst` | [`WiringTestBase`](files/tests/test_m4_wiring.py.md#cls-10) | 4 | 类 `TestRunFirst` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-11) |
| `TestReadonlyLayers` | [`WiringTestBase`](files/tests/test_m4_wiring.py.md#cls-10) | 5 | 类 `TestReadonlyLayers` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-12) |
| `TestFailureMatrix` | [`WiringTestBase`](files/tests/test_m4_wiring.py.md#cls-10) | 4 | 类 `TestFailureMatrix` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-13) |
| `TestFailureMatrix.test_turn_timeout_is_retryable_then_fails.<locals>._TimeoutSession` | [`FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `TestFailureMatrix.test_turn_timeout_is_retryable_then_fails.<locals>._TimeoutSession` | [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md#cls-14) |
| `Fixture` | `object` | 5 | 一个不跑 harness 的 run：一个 stage、一个 attempt、一个产物、一条门禁事件。 | [`tests/test_m5_approvals.py`](files/tests/test_m5_approvals.py.md#cls-0) |
| `RevisionCase` | `unittest.TestCase` | 21 | revision 是对目标当前状态取的指纹（契约第 6 节与 13.3 节）。 | [`tests/test_m5_approvals.py`](files/tests/test_m5_approvals.py.md#cls-1) |
| `ApprovalCase` | `unittest.TestCase` | 32 | 审批的绑定、一次性、过期、身份与自批（契约第 5 节与 13.8 节）。 | [`tests/test_m5_approvals.py`](files/tests/test_m5_approvals.py.md#cls-2) |
| `CommandCase` | `unittest.TestCase` | 38 | 类 `CommandCase` | [`tests/test_m5_commands.py`](files/tests/test_m5_commands.py.md#cls-0) |
| `Fixture` | `object` | 12 | 一套控制面夹具：事件中心、控制面、工作流包、绑定、项目目录。 | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-0) |
| `L2ApprovalCase` | `unittest.TestCase` | 9 | 类 `L2ApprovalCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-1) |
| `TargetChangedCase` | `unittest.TestCase` | 7 | 类 `TargetChangedCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-2) |
| `DuplicateCommandCase` | `unittest.TestCase` | 4 | 类 `DuplicateCommandCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-3) |
| `ControlPolicyCase` | `unittest.TestCase` | 9 | 类 `ControlPolicyCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-4) |
| `CancelCommandCase` | `unittest.TestCase` | 7 | 类 `CancelCommandCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-5) |
| `ExecutorFailureCase` | `unittest.TestCase` | 4 | 类 `ExecutorFailureCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-6) |
| `RunCancelCase` | `unittest.TestCase` | 5 | 类 `RunCancelCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-7) |
| `BindingExecutorCase` | `unittest.TestCase` | 5 | 类 `BindingExecutorCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-8) |
| `RunnerCancelCase` | `unittest.TestCase` | 16 | 类 `RunnerCancelCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-9) |
| `RunnerCancelCase.test_poller_calls_session_cancel_once.<locals>.FakeSession` | `object` | 1 | 类 `RunnerCancelCase.test_poller_calls_session_cancel_once.<locals>.FakeSession` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-10) |
| `RunnerCancelCase.test_poller_does_nothing_without_request.<locals>.FakeSession` | `object` | 1 | 类 `RunnerCancelCase.test_poller_does_nothing_without_request.<locals>.FakeSession` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-11) |
| `HttpServiceCase` | `unittest.TestCase` | 13 | 类 `HttpServiceCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-12) |
| `CliCommandCase` | `unittest.TestCase` | 7 | 类 `CliCommandCase` | [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md#cls-13) |
| `CommandTableCase` | `unittest.TestCase` | 2 | 类 `CommandTableCase` | [`tests/test_m6_guidance.py`](files/tests/test_m6_guidance.py.md#cls-0) |
| `ValidationCase` | `unittest.TestCase` | 8 | 类 `ValidationCase` | [`tests/test_m6_guidance.py`](files/tests/test_m6_guidance.py.md#cls-1) |
| `StoreCase` | `unittest.TestCase` | 4 | 类 `StoreCase` | [`tests/test_m6_guidance.py`](files/tests/test_m6_guidance.py.md#cls-2) |
| `ServiceFlowCase` | `unittest.TestCase` | 4 | 类 `ServiceFlowCase` | [`tests/test_m6_guidance.py`](files/tests/test_m6_guidance.py.md#cls-3) |
| `RunnerInjectionCase` | `unittest.TestCase` | 2 | 用 runner 的接线单测基座：两阶段桩工作流 + 假会话。 | [`tests/test_m6_guidance.py`](files/tests/test_m6_guidance.py.md#cls-4) |
| `RunnerInjectionCase.test_guidance_goes_into_next_stage_not_current.<locals>.Guiding` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `RunnerInjectionCase.test_guidance_goes_into_next_stage_not_current.<locals>.Guiding` | [`tests/test_m6_guidance.py`](files/tests/test_m6_guidance.py.md#cls-5) |
| `RunnerInjectionCase.test_leftover_guidance_expires_when_run_ends.<locals>.QueueOnly` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `RunnerInjectionCase.test_leftover_guidance_expires_when_run_ends.<locals>.QueueOnly` | [`tests/test_m6_guidance.py`](files/tests/test_m6_guidance.py.md#cls-6) |
| `Fixture` | `object` | 10 | 一套控制面夹具：事件中心、控制面、工作流包、绑定、项目目录。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-0) |
| `BaseCase` | `unittest.TestCase` | 6 | 共用的夹具与参数。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-1) |
| `L1AutoExecuteCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 1 | 助手提议 L1 → auto_executed，命令真的执行了。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-2) |
| `L2AwaitingApprovalCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 1 | 助手提议 L2 → awaiting_human_approval，助手不批准也不执行。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-3) |
| `NotAllowedCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 3 | 白名单外的类型：建 rejected 记录并落两条事件。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-4) |
| `AssistantDisabledCase` | `unittest.TestCase` | 7 | [assistant] 缺失或 enabled=false：不建命令。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-5) |
| `AssistantCannotApproveCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 3 | 助手身份 approve／reject 一律被拒，并落 command.denied。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-6) |
| `HumanApprovesAssistantCommandCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 1 | 助手提议、人类批准 → 命令可以执行。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-7) |
| `ExpectedRevisionCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 4 | 助手不许自己算 revision；给错时照 M5 既有口径。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-8) |
| `AssistantViewCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 3 | 返回给助手的结构与助手身份。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-9) |
| `NoNewTypesCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 2 | 事件类型与命令类型都不许越出封闭清单。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-10) |
| `HumanCliRegressionCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 3 | 助手路径不许改掉人类与 CLI 的行为。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-11) |
| `McpRegistrationCase` | [`BaseCase`](files/tests/test_m6_propose.py.md#cls-1) | 7 | propose_platform_command 在 MCP 服务器里的注册与派发。 | [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md#cls-12) |
| `Fixture` | `object` | 8 | 一个不跑 harness 的平台数据目录。 | [`tests/test_m6_queries.py`](files/tests/test_m6_queries.py.md#cls-0) |
| `QueryToolsCase` | `unittest.TestCase` | 41 | 12 个只读工具的行为。 | [`tests/test_m6_queries.py`](files/tests/test_m6_queries.py.md#cls-1) |
| `EmptyPlatformCase` | `unittest.TestCase` | 4 | 只有事件、还没有任何投影表的数据目录：查询不许建表，也不许落事件。 | [`tests/test_m6_queries.py`](files/tests/test_m6_queries.py.md#cls-2) |
| `McpServerCase` | `unittest.TestCase` | 7 | MCP stdio 服务器：initialize → tools/list → tools/call。 | [`tests/test_m6_queries.py`](files/tests/test_m6_queries.py.md#cls-3) |
| `PromptTest` | `unittest.TestCase` | 2 | 类 `PromptTest` | [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md#cls-0) |
| `DisabledTest` | `unittest.TestCase` | 4 | 类 `DisabledTest` | [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md#cls-1) |
| `PermissionPolicyTest` | `unittest.TestCase` | 5 | 类 `PermissionPolicyTest` | [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md#cls-2) |
| `IsolationTest` | `unittest.TestCase` | 6 | 类 `IsolationTest` | [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md#cls-3) |
| `FakeTurn` | — | 0 | 类 `FakeTurn` | [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md#cls-4) |
| `FakeAcp` | — | 5 | 假 AcpSession：记录构造参数，prompt 时触发一次允许与一次拒绝。 | [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md#cls-5) |
| `AskFlowTest` | `unittest.TestCase` | 4 | 类 `AskFlowTest` | [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md#cls-6) |
| `RealKimiTest` | `unittest.TestCase` | 1 | 类 `RealKimiTest` | [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md#cls-7) |
| `FakeHarnessBase` | `unittest.TestCase` | 7 | 每个用例一套临时目录、假 harness 与事件库。 | [`tests/test_m7_config_option.py`](files/tests/test_m7_config_option.py.md#cls-0) |
| `DialectParamsTest` | `unittest.TestCase` | 3 | 1. dialect 的参数形状。 | [`tests/test_m7_config_option.py`](files/tests/test_m7_config_option.py.md#cls-1) |
| `ApplyModelTest` | [`FakeHarnessBase`](files/tests/test_m7_config_option.py.md#cls-0) | 9 | 2–8. 会话这一侧：设模型、校验、失败分类。 | [`tests/test_m7_config_option.py`](files/tests/test_m7_config_option.py.md#cls-2) |
| `ContextParamsGateTest` | `unittest.TestCase` | 6 | 9. context_params 闸的新判定（只加法，不放宽现有判定）。 | [`tests/test_m7_config_option.py`](files/tests/test_m7_config_option.py.md#cls-3) |
| `RunnerModelTest` | [`wiring.WiringTestBase`](files/tests/test_m4_wiring.py.md#cls-10) | 2 | 11. runner：绑定里的模型真的传给会话，实际模型写进结果并计数。 | [`tests/test_m7_config_option.py`](files/tests/test_m7_config_option.py.md#cls-4) |
| `RunnerModelTest.test_31_declared_mismatch_is_counted.<locals>.MismatchSession` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 0 | 类 `RunnerModelTest.test_31_declared_mismatch_is_counted.<locals>.MismatchSession` | [`tests/test_m7_config_option.py`](files/tests/test_m7_config_option.py.md#cls-5) |
| `StartupConfigTest` | `unittest.TestCase` | 7 | M9 实测：MCode 不认 session/new 里的 configOptions，必须单独下发 permissionMode。 | [`tests/test_m7_config_option.py`](files/tests/test_m7_config_option.py.md#cls-6) |
| `JudgeFullEvidenceTest` | `unittest.TestCase` | 2 | 四项齐全 → passed 为真、missing 为空。 | [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md#cls-0) |
| `JudgeMissingGateTest` | `unittest.TestCase` | 14 | 缺哪道闸就报哪道闸，passed 为假。 | [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md#cls-1) |
| `JudgeStatusOptionalTest` | `unittest.TestCase` | 3 | status 缺省不算缺；只有 min_e2e 明确要求 status == "succeeded"。 | [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md#cls-2) |
| `LegacyKeyConsistencyTest` | `unittest.TestCase` | 3 | 旧键名的 verified 与 gates.judge 口径一致。 | [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md#cls-3) |
| `ApplyToProfileTest` | `unittest.TestCase` | 4 | apply_to_profile：不改传入对象、字段齐全、不写密钥。 | [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md#cls-4) |
| `ProbeEvidenceShapeTest` | `unittest.TestCase` | 7 | 探针产出的证据表形状必须能被 gates.judge 收口。 | [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md#cls-5) |
| `ContextParamsModelListTest` | `unittest.TestCase` | 6 | 模型清单只认 configOptions；档案自证不算证据。 | [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md#cls-6) |
| `ProbeDefaultNoProfileTest` | `unittest.TestCase` | 4 | 探针默认不写 provider 档案。 | [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md#cls-7) |
| `FakeFlow` | — | 1 | 最小工作流替身：只带 roles（角色名 -> needs）。 | [`tests/test_m7_profiles.py`](files/tests/test_m7_profiles.py.md#cls-0) |
| `TempDirCase` | `unittest.TestCase` | 4 | 类 `TempDirCase` | [`tests/test_m7_profiles.py`](files/tests/test_m7_profiles.py.md#cls-1) |
| `PathAndListTest` | [`TempDirCase`](files/tests/test_m7_profiles.py.md#cls-1) | 4 | 类 `PathAndListTest` | [`tests/test_m7_profiles.py`](files/tests/test_m7_profiles.py.md#cls-2) |
| `LoadProfileTest` | [`TempDirCase`](files/tests/test_m7_profiles.py.md#cls-1) | 7 | 类 `LoadProfileTest` | [`tests/test_m7_profiles.py`](files/tests/test_m7_profiles.py.md#cls-3) |
| `IdentityTest` | `unittest.TestCase` | 5 | 类 `IdentityTest` | [`tests/test_m7_profiles.py`](files/tests/test_m7_profiles.py.md#cls-4) |
| `MissingGatesTest` | `unittest.TestCase` | 7 | 类 `MissingGatesTest` | [`tests/test_m7_profiles.py`](files/tests/test_m7_profiles.py.md#cls-5) |
| `EvaluateGateTest` | [`TempDirCase`](files/tests/test_m7_profiles.py.md#cls-1) | 6 | 类 `EvaluateGateTest` | [`tests/test_m7_profiles.py`](files/tests/test_m7_profiles.py.md#cls-6) |
| `TempFixture` | `unittest.TestCase` | 3 | 公共夹具：临时绑定、临时 profiles 目录。 | [`tests/test_m7_switch.py`](files/tests/test_m7_switch.py.md#cls-0) |
| `PlanSwitchNoWriteTest` | [`TempFixture`](files/tests/test_m7_switch.py.md#cls-0) | 7 | 类 `PlanSwitchNoWriteTest` | [`tests/test_m7_switch.py`](files/tests/test_m7_switch.py.md#cls-1) |
| `RecordSwitchTest` | [`TempFixture`](files/tests/test_m7_switch.py.md#cls-0) | 4 | 类 `RecordSwitchTest` | [`tests/test_m7_switch.py`](files/tests/test_m7_switch.py.md#cls-2) |
| `RunnerUsageLimitTest` | [`TempFixture`](files/tests/test_m7_switch.py.md#cls-0) | 2 | 注入一次 USAGE_LIMIT 失败跑工头。 | [`tests/test_m7_switch.py`](files/tests/test_m7_switch.py.md#cls-3) |
| `RunnerUsageLimitTest.setUp.<locals>.FakeSession` | `object` | 5 | 桩会话：一轮就报额度耗尽。 | [`tests/test_m7_switch.py`](files/tests/test_m7_switch.py.md#cls-4) |
| `CliProviderTest` | [`TempFixture`](files/tests/test_m7_switch.py.md#cls-0) | 6 | 类 `CliProviderTest` | [`tests/test_m7_switch.py`](files/tests/test_m7_switch.py.md#cls-5) |
| `AggregateCase` | `unittest.TestCase` | 9 | 类 `AggregateCase` | [`tests/test_m7_usage.py`](files/tests/test_m7_usage.py.md#cls-0) |
| `DbCase` | `unittest.TestCase` | 5 | 类 `DbCase` | [`tests/test_m7_usage.py`](files/tests/test_m7_usage.py.md#cls-1) |
| `ResultAccountCase` | `unittest.TestCase` | 1 | 类 `ResultAccountCase` | [`tests/test_m7_usage.py`](files/tests/test_m7_usage.py.md#cls-2) |
| `FakeEvents` | — | 2 | 记录 append 调用的假事件中心。 | [`tests/test_m8_export.py`](files/tests/test_m8_export.py.md#cls-0) |
| `ExportCase` | `unittest.TestCase` | 12 | 从 examples/flow-packages/plan-review-fix 导一份分享包出来。 | [`tests/test_m8_export.py`](files/tests/test_m8_export.py.md#cls-1) |
| `RejectCase` | `unittest.TestCase` | 12 | 坏包、坏密钥、坏输出目录：都得住手，且不留残骸。 | [`tests/test_m8_export.py`](files/tests/test_m8_export.py.md#cls-2) |
| `GitCase` | `unittest.TestCase` | 3 | git：输出目录里建仓、首次提交并打 tag。 | [`tests/test_m8_export.py`](files/tests/test_m8_export.py.md#cls-3) |
| `ReadmeCase` | `unittest.TestCase` | 3 | 原包没有 README 时，按 flow 生成一份最小说明。 | [`tests/test_m8_export.py`](files/tests/test_m8_export.py.md#cls-4) |
| `EventCase` | `unittest.TestCase` | 1 | 给了 events 就落一条 share.exported。 | [`tests/test_m8_export.py`](files/tests/test_m8_export.py.md#cls-5) |
| `CliCase` | `unittest.TestCase` | 8 | platform export / import 两个子命令。 | [`tests/test_m8_export.py`](files/tests/test_m8_export.py.md#cls-6) |
| `ImportReportBase` | `unittest.TestCase` | 5 | 类 `ImportReportBase` | [`tests/test_m8_import.py`](files/tests/test_m8_import.py.md#cls-0) |
| `ReportShapeTest` | [`ImportReportBase`](files/tests/test_m8_import.py.md#cls-0) | 3 | 类 `ReportShapeTest` | [`tests/test_m8_import.py`](files/tests/test_m8_import.py.md#cls-1) |
| `RejectRulesTest` | [`ImportReportBase`](files/tests/test_m8_import.py.md#cls-0) | 4 | 类 `RejectRulesTest` | [`tests/test_m8_import.py`](files/tests/test_m8_import.py.md#cls-2) |
| `RecommendationTest` | [`ImportReportBase`](files/tests/test_m8_import.py.md#cls-0) | 2 | 类 `RecommendationTest` | [`tests/test_m8_import.py`](files/tests/test_m8_import.py.md#cls-3) |
| `BindingDiffTest` | [`ImportReportBase`](files/tests/test_m8_import.py.md#cls-0) | 3 | 类 `BindingDiffTest` | [`tests/test_m8_import.py`](files/tests/test_m8_import.py.md#cls-4) |
| `SingleFileTest` | [`ImportReportBase`](files/tests/test_m8_import.py.md#cls-0) | 1 | 类 `SingleFileTest` | [`tests/test_m8_import.py`](files/tests/test_m8_import.py.md#cls-5) |
| `CliTest` | [`ImportReportBase`](files/tests/test_m8_import.py.md#cls-0) | 1 | 类 `CliTest` | [`tests/test_m8_import.py`](files/tests/test_m8_import.py.md#cls-6) |
| `TrialCase` | [`wiring.WiringTestBase`](files/tests/test_m4_wiring.py.md#cls-10) | 9 | 类 `TrialCase` | [`tests/test_m8_trial.py`](files/tests/test_m8_trial.py.md#cls-0) |
| `_FailingSession` | [`wiring.FakeSession`](files/tests/probes/gate_outbox_spotcheck.py.md#cls-1) | 1 | 类 `_FailingSession` | [`tests/test_m8_trial.py`](files/tests/test_m8_trial.py.md#cls-1) |
| `RealTrialCase` | `unittest.TestCase` | 1 | 类 `RealTrialCase` | [`tests/test_m8_trial.py`](files/tests/test_m8_trial.py.md#cls-2) |
| `TestRegistration` | `unittest.TestCase` | 4 | 1. 注册。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-0) |
| `TestQoderEntry` | `unittest.TestCase` | 5 | 2. Qoder：二进制名与入口。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-1) |
| `TestQoderLogin` | `unittest.TestCase` | 4 | 3. Qoder：未登录时的明确错误。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-2) |
| `TestQoderSessionLost` | `unittest.TestCase` | 2 | 4. Qoder：会话丢失走 handoff。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-3) |
| `TestQoderCancelGrace` | `unittest.TestCase` | 3 | 5. Qoder：取消后 3 秒宽限（注入时钟，不真睡）。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-4) |
| `TestQoderQuestion` | `unittest.TestCase` | 4 | 6. Qoder：标题 "Ask user" 的表单识别为提问。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-5) |
| `TestQoderNoPlanMode` | `unittest.TestCase` | 3 | 7. Qoder：没有 plan 模式，不许静默降级。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-6) |
| `TestMCodePermissionMode` | `unittest.TestCase` | 5 | 8. MCode：permissionMode 走 config option。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-7) |
| `TestMCodeQuestionAndResume` | `unittest.TestCase` | 4 | 9. MCode：提问识别；resume 优先。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-8) |
| `TestParseUpdateUnknownKinds` | `unittest.TestCase` | 3 | 10. 两家 parse_update 对未知 kind 不丢信息。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-9) |
| `TestEventTypesStayInList` | `unittest.TestCase` | 3 | 11. 事件类型没跑出既有清单。 | [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md#cls-10) |
| `ArgvCase` | `unittest.TestCase` | 5 | 类 `ArgvCase` | [`tests/test_m9_dsh.py`](files/tests/test_m9_dsh.py.md#cls-0) |
| `SessionCase` | `unittest.TestCase` | 7 | 类 `SessionCase` | [`tests/test_m9_dsh.py`](files/tests/test_m9_dsh.py.md#cls-1) |
| `ProfileCase` | `unittest.TestCase` | 5 | 类 `ProfileCase` | [`tests/test_m9_matrix.py`](files/tests/test_m9_matrix.py.md#cls-0) |
| `MatrixCase` | `unittest.TestCase` | 4 | 类 `MatrixCase` | [`tests/test_m9_matrix.py`](files/tests/test_m9_matrix.py.md#cls-1) |
| `UnverifiedIsNotUsableCase` | `unittest.TestCase` | 1 | 类 `UnverifiedIsNotUsableCase` | [`tests/test_m9_matrix.py`](files/tests/test_m9_matrix.py.md#cls-2) |
| `SkeletonCase` | `unittest.TestCase` | 2 | 类 `SkeletonCase` | [`tests/test_m9_matrix.py`](files/tests/test_m9_matrix.py.md#cls-3) |
| `RegressionCase` | `unittest.TestCase` | 1 | 类 `RegressionCase` | [`tests/test_m9_matrix.py`](files/tests/test_m9_matrix.py.md#cls-4) |
| `ZCodeBase` | `unittest.TestCase` | 4 | 类 `ZCodeBase` | [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md#cls-0) |
| `HandshakeCase` | [`ZCodeBase`](files/tests/test_m9_zcode.py.md#cls-0) | 3 | 类 `HandshakeCase` | [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md#cls-1) |
| `ModelNotAppliedCase` | [`ZCodeBase`](files/tests/test_m9_zcode.py.md#cls-0) | 1 | 类 `ModelNotAppliedCase` | [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md#cls-2) |
| `FragmentCase` | [`ZCodeBase`](files/tests/test_m9_zcode.py.md#cls-0) | 1 | 类 `FragmentCase` | [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md#cls-3) |
| `MissingFragmentCase` | [`ZCodeBase`](files/tests/test_m9_zcode.py.md#cls-0) | 1 | 类 `MissingFragmentCase` | [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md#cls-4) |
| `PermissionCase` | [`ZCodeBase`](files/tests/test_m9_zcode.py.md#cls-0) | 1 | 类 `PermissionCase` | [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md#cls-5) |
| `ModeAndEventCase` | [`ZCodeBase`](files/tests/test_m9_zcode.py.md#cls-0) | 3 | 类 `ModeAndEventCase` | [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md#cls-6) |
| `RealZCodeCase` | `unittest.TestCase` | 1 | 类 `RealZCodeCase` | [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md#cls-7) |
| `MaintenanceTest` | `unittest.TestCase` | 5 | 类 `MaintenanceTest` | [`tests/test_maintenance.py`](files/tests/test_maintenance.py.md#cls-0) |
| `ServerCase` | `unittest.TestCase` | 7 | 类 `ServerCase` | [`tests/test_model_cafe.py`](files/tests/test_model_cafe.py.md#cls-0) |
| `HostTestCase` | `unittest.TestCase` | 3 | 类 `HostTestCase` | [`tests/test_proc.py`](files/tests/test_proc.py.md#cls-0) |
| `ProcHostTest` | [`HostTestCase`](files/tests/test_proc.py.md#cls-0) | 6 | 类 `ProcHostTest` | [`tests/test_proc.py`](files/tests/test_proc.py.md#cls-1) |
| `PeerTest` | [`HostTestCase`](files/tests/test_proc.py.md#cls-0) | 12 | 类 `PeerTest` | [`tests/test_proc.py`](files/tests/test_proc.py.md#cls-2) |
| `ServerProc` | — | 4 | 把 submit_server 当子进程拉起来，用 JSON-RPC 行协议对话。 | [`tests/test_submit_server.py`](files/tests/test_submit_server.py.md#cls-0) |
| `SubmitServerCase` | `unittest.TestCase` | 4 | 类 `SubmitServerCase` | [`tests/test_submit_server.py`](files/tests/test_submit_server.py.md#cls-1) |
| `LegacyHandshakeCase` | [`SubmitServerCase`](files/tests/test_submit_server.py.md#cls-1) | 4 | M1 回归：旧式 initialize 握手与 tools/list。 | [`tests/test_submit_server.py`](files/tests/test_submit_server.py.md#cls-2) |
| `SubmitReviewCallCase` | [`SubmitServerCase`](files/tests/test_submit_server.py.md#cls-1) | 3 | M1 回归：submit_review 的成功与校验失败两条路径。 | [`tests/test_submit_server.py`](files/tests/test_submit_server.py.md#cls-3) |
| `ModernHandshakeCase` | [`SubmitServerCase`](files/tests/test_submit_server.py.md#cls-1) | 3 | 新式时代：server/discover，tools/list 必须带 ttlMs 与 cacheScope。 | [`tests/test_submit_server.py`](files/tests/test_submit_server.py.md#cls-4) |
| `StageSpecCase` | [`SubmitServerCase`](files/tests/test_submit_server.py.md#cls-1) | 10 | 给了 CAFE_MCP_STAGE_SPEC 之后的行为。 | [`tests/test_submit_server.py`](files/tests/test_submit_server.py.md#cls-5) |
| `WorkbenchHttpBase` | `unittest.TestCase` | 4 | 类 `WorkbenchHttpBase` | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-0) |
| `WorkbenchApiTest` | [`WorkbenchHttpBase`](files/tests/test_workbench.py.md#cls-0) | 8 | 类 `WorkbenchApiTest` | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-1) |
| `MathWorkflowReplicaTest` | [`WorkbenchHttpBase`](files/tests/test_workbench.py.md#cls-0) | 2 | 复刻 xtr0928/Multi-agent-mathematical-modeling V6.1 的验收。 | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-2) |
| `HarnessModelConfigTest` | [`WorkbenchHttpBase`](files/tests/test_workbench.py.md#cls-0) | 2 | 工作流角色 → Harness / Provider / Model 配置与一键模型探测。 | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-3) |
| `HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler` | `BaseHTTPRequestHandler` | 2 | 类 `HarnessModelConfigTest.test_one_click_detect_models_from_provider_url.<locals>.MockModelsHandler` | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-4) |
| `LocalHarnessPriorityTest` | [`WorkbenchHttpBase`](files/tests/test_workbench.py.md#cls-0) | 7 | 先检测本机 harness、原厂 harness 优先、读取原厂配置并自动获取模型。 | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-5) |
| `LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayModelsHandler` | `BaseHTTPRequestHandler` | 2 | 类 `LocalHarnessPriorityTest.test_local_harness_auto_fetch_models_over_provider_url.<locals>.RelayMo… | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-6) |
| `LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.OfficialModelsHandler` | `BaseHTTPRequestHandler` | 2 | 类 `LocalHarnessPriorityTest.test_dsh_official_providers_and_official_model_listing.<locals>.Officia… | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-7) |
| `NodeTypesTest` | [`WorkbenchHttpBase`](files/tests/test_workbench.py.md#cls-0) | 5 | 讨论池、JSON 输出校验器、注释/条件注入提示词节点。 | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-8) |
| `ProjectIntegrityTest` | [`WorkbenchHttpBase`](files/tests/test_workbench.py.md#cls-0) | 1 | 每个项目从创建开始就有独立 Git 基线与 SHA-256 完整性清单。 | [`tests/test_workbench.py`](files/tests/test_workbench.py.md#cls-9) |
