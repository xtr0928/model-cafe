# T2 propose_platform_command 与助手身份

## 前置

M6-T1（只读工具）与 M5 的 T1／T2／T3 已验收。开工前先跑这六条并把输出贴进报告：

    python3 tests/test_m6_queries.py
    python3 tests/test_m5_commands.py
    python3 tests/test_m5_approvals.py
    python3 tests/test_m5_service.py
    python3 tests/test_events.py
    python3 tests/test_m3_state.py

## 必读

1. reference/notes/M6-架构契约与分工.md 全文（重点第 1、4 节）
2. platform/control/service.py（M5 的 `ControlPlane`：propose／approve／reject／status／cancel_command／execute）
3. platform/control/commands.py（RISK、REGISTERED_REFUSED、FORBIDDEN、CommandStore）
4. platform/control/approvals.py（ApprovalStore）
5. platform/mcp/assistant_server.py（T1 的服务器，你要在里面**加**一个工具）
6. platform/runner/binding.py 与 examples/platform.toml（`[assistant]` 段的解析）
7. reference/notes/M5-架构契约与分工.md 第 13 节（助手身份与审批的边界）

## 允许改动的文件

- platform/assistant/propose.py
- platform/mcp/assistant_server.py（**只加** `propose_platform_command` 工具与它的注册）
- platform/control/service.py（**只加**助手白名单检查与助手身份路径；M5 既有行为一个都不许改）
- tests/test_m6_propose.py

## 要做什么

### 1. platform/assistant/propose.py

    def propose_platform_command(control_plane, *, type, target, parameters,
                                 expected_revision, reason, assistant_name) -> dict

- 内部调 `ControlPlane.propose`，`requester = {"type": "assistant", "id": "assistant:" + assistant_name}`。
- **助手白名单**：从 `platform.toml` 的 `[assistant].allow_commands` 读（缺省 `["run.validate", "binding.propose_update", "run.start", "run.cancel", "binding.apply_update", "agent.send_guidance"]`）；`type` 不在白名单里 → **仍然要走 ControlPlane.propose 建一条 rejected 的命令记录**（审计要求留痕），并落 `command.proposed` 与 `command.denied`（reason=`"assistant_not_allowed"`）。`[assistant]` 段缺失或 `enabled = false` → 直接返回 `{"ok": False, "code": "assistant_disabled", "next_step": "refused"}`，**不建命令**。
- 返回给助手的结构（**照抄**）：

      {"command_id":…, "action_hash":…, "risk":…, "state":…, "next_step":…,
       "reason":…, "explanation":…, "trust": "data"}

  `next_step` 只能是 `"auto_executed"`（L1，已执行）／`"awaiting_human_approval"`（L2，停在 proposed）／`"refused"`（被拒，附 reason 与 explanation）。**不许出现"已批准"这类说法，除非命令状态真是 approved。**
- L2 命令：propose 之后必须停在 `proposed`，**不许**在助手路径里调 approve 或 execute。
- `expected_revision` 由调用方给；助手路径**不许**自己算 revision 冒充。

### 2. platform/control/service.py 只加助手路径

- `ControlPlane` 加一个可选参数或方法处理助手提议：`propose(..., requester_type="assistant")` 时，先查 `[assistant].allow_commands` 白名单，不在白名单就按上面的口径落 rejected 记录与两条事件。**人类与 CLI 的 propose 行为一个字节都不许变。**
- `approve`／`reject` 的 `actor.type` 必须是 `human`（M5 已实现，**不许放松**）；助手身份去批准必须仍然被拒并落 `command.denied`。

### 3. platform/mcp/assistant_server.py 加工具

加一个 MCP 工具 `propose_platform_command`，参数 `type`／`target`／`parameters`／`expected_revision`／`reason`，内部调 `propose_platform_command(...)`。工具描述里必须写明：**这个工具只生成计划，不直接执行；L2 命令需要人类在独立会话里批准；助手不能批准任何命令。**

## 验收

1. `python3 tests/test_m6_propose.py` 全过。测试至少覆盖：
   - 助手提议 L1（run.validate）→ next_step="auto_executed"，命令 executed，requester.type 是 assistant；
   - 助手提议 L2（run.start）→ next_step="awaiting_human_approval"，命令停在 proposed，**没有** approvals 行被置 granted，**没有**执行；
   - 白名单外的类型（如 workflow.export 之外的 `stage.retry` 或 `policy.update`）→ refused，且**有** rejected 记录与 command.proposed／command.denied 两条事件；
   - `[assistant]` 缺失或 enabled=false → assistant_disabled，不建命令；
   - 助手身份 approve → 被拒（actor_not_human）并落 command.denied；
   - 助手提议后，人类批准（actor.type=human）→ 命令可以执行（证明"助手提议、人类批准"这条链是通的）；
   - 人类／CLI 的 propose 行为没被改变（回归）。
2. 回归：前置的六条测试仍全过。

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
