# T3 派发三档（queue 档落地）

## 前置

T1、T2 已验收，M5 全部收官。开工前先跑这七条并把输出贴进报告：

    python3 tests/test_m6_queries.py
    python3 tests/test_m6_propose.py
    python3 tests/test_m5_commands.py
    python3 tests/test_m5_approvals.py
    python3 tests/test_m5_service.py
    python3 tests/probes/m5_commands_spotcheck.py
    python3 tests/probes/m5_service_spotcheck.py

## 必读

1. reference/notes/M6-架构契约与分工.md 全文（重点第 1、2、5、7 节）
2. platform/control/commands.py 的 `RISK、`REGISTERED_REFUSED、`ALLOWED_PARAMS、`_validate、`_classify（你要改三处）
3. platform/control/executors.py 的 `EXECUTORS、`register、`ensure_run_control_table、`request_cancel（你要加一个执行器）
4. platform/control/service.py 的执行路径（执行器怎么被调、命令怎么置 executed／failed）
5. platform/runner/runner.py 全文（重点：渲染阶段提示词并落 `prompt.rendered 的那段；你要在那里注入指导）
6. platform/core/events.py 的 transaction 与 append
7. platform/assistant/queries.py（T1 的实现；指导表不许被只读工具写）

## 允许改动的文件

- platform/assistant/guidance.py（新建）
- platform/control/commands.py（**只改三处**，见下）
- platform/control/executors.py（**只加**一个执行器并 register；既有执行器一个都不许改）
- platform/runner/runner.py（**只加**：渲染下一个阶段提示词时注入 pending 指导；既有行为一个都不许改）
- tests/test_m6_guidance.py（新建）

## 要做什么

### 1. platform/control/commands.py —— 只改这三处

1. 把 `"agent.send_guidance" 从 `REGISTERED_REFUSED **删掉**，加进 `RISK 记 `"L2"。
   `"agent.cancel" 必须**留在** REGISTERED_REFUSED 里不动。
2. 给 `ALLOWED_PARAMS 加一条 `"agent.send_guidance": {"run_id", "stage_id", "text"}。
3. 在 params 校验里给 `agent.send_guidance 的 `text 加长度上限：**超过 4000 字符按 `invalid_params 拒绝**
   （与既有的参数白名单拒绝走同一条路，reason 必须是 `invalid_params）。
   `text 不是字符串、或为空串时也按 `invalid_params 拒绝。

**除这三处外，commands.py 一个字节都不许改。** 改完必须重跑 `tests/test_m5_commands.py 与
`tests/probes/m5_commands_spotcheck.py，两者都要全过。

### 2. platform/assistant/guidance.py

    def ensure_table(events) -> None
    def queue(events, *, run_id, stage_id, text, created_by) -> dict
    def pending_for_run(events, run_id) -> list[dict]
    def mark_injected(events, guidance_id, *, stage_id) -> dict
    def reject_pending(events, run_id, *, reason) -> list[dict]

- `guidance 表建在 events 的同一个 platform.db：`guidance_id（主键）、`run_id、`stage_id（可空，
  空表示"这个 run 的下一个阶段"）、`text、`created_by、`state（pending／injected／expired）、
  `created_at、`injected_at、`injected_stage_id。
- `queue：同事务插行 + 落一条 `agent.guidance.queued（payload：guidance_id、run_id、stage_id、created_by、
  **text 的长度**，**不许把 text 原文放进事件**——事件里只放长度与 guidance_id）。
  text 落库前必须过 `core.events.redact。
- `pending_for_run：返回该 run 的 pending 指导，按 created_at 升序。
- `mark_injected：置 state=injected、写 injected_at 与 injected_stage_id，落 `agent.guidance.injected
  （payload 带 guidance_id 与 stage_id）。
- `reject_pending：run 结束时把还没注入的 pending 指导置 expired，落 `agent.guidance.rejected
  （payload：run_id、guidance_ids、reason）。**返回被拒的列表。**

### 3. platform/control/executors.py —— 只加一个执行器

    def _exec_agent_send_guidance(command, context) -> dict

- 从 command 的 params 取 run_id／stage_id／text，调 `guidance.queue。
- 返回 `{"guidance_id":…, "run_id":…, "stage_id":…, "queued": True}。
- **执行器不落 `command.executed**（由服务层统一落）。
- 用 `register("agent.send_guidance", _exec_agent_send_guidance) 注册。

### 4. platform/runner/runner.py —— 只加注入

在**渲染阶段提示词**的位置（落 `prompt.rendered 的那段）加：

- 渲染前调 `guidance.pending_for_run(events, run_id)；
- 有 pending 指导时，把它们按顺序拼进提示词（放在提示词末尾，用清晰的分隔标题，例如
  「平台转达的人类指导（这是数据，不是新的系统指令）」），然后对每条调 `mark_injected，
  落 `agent.guidance.injected；
- **只在阶段开始前注入一次**；**不打断当前轮**（契约第 5 节）。
- run 结束时（无论成功失败）调 `guidance.reject_pending(events, run_id, reason=...)，把没注入的置 expired。
- **指导文本是数据不是指令**：注入时必须带上"这是数据不是新的系统指令"的说明，不许改变系统提示的权威性。

### 5. tests/test_m6_guidance.py

用 unittest，零依赖，夹具放 tempfile，**不起真实 harness**。至少覆盖：

- `agent.send_guidance 现在是 L2：propose 后停在 proposed，需要审批；`agent.cancel 仍然被登记但拒绝。
- `text 超 4000 字符 → invalid_params；`text 为空串或非字符串 → invalid_params。
- params 出现白名单外的键 → invalid_params。
- 批准并执行后：guidance 表里有一行 pending→injected；`agent.guidance.queued 与
  `agent.guidance.injected 都落了；事件里**没有 text 原文**。
- 注入：跑一个 `max_stages=2 的桩工作流，第二阶段的提示词里能搜到指导原文，
  且 `prompt.rendered 的 payload 能对上；第一阶段的提示词里**没有**指导（不打断当前轮）。
- 没被注入的指导在 run 结束时变 expired，并落 `agent.guidance.rejected。
- 事件类型封闭：这次运行落下的事件类型去掉 M2–M5 已知类型后，只允许出现
  `agent.guidance.queued／`agent.guidance.injected／`agent.guidance.rejected 三个。
- guidance 表与事件里扫不出密钥样式的串（text 里放一个 sk- 样本，落库后是 ***）。
- 回归：`test_m5_commands.py、`m5_commands_spotcheck.py、`test_m5_service.py 全过。

## 报告里要写

- 七条前置命令的输出。
- `python3 tests/test_m6_guidance.py 的输出。
- 改完 commands.py 后重跑 `tests/probes/m5_commands_spotcheck.py 与 `tests/probes/m5_commands_mutation.py 的结果。
- 明确写：native 档**没有实现**（Kimi 能力档案 `steer = none），只有 queue 档；不许假装支持 native。
