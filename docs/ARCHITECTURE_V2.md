# Model Cafe v2 · 多 Agent 推理协作架构设计表

> **v2.1 重要修订**：Agent 推理时由独立 Connector 持续心跳并自动回执，避免误判离线；
> 最终决策权默认归人类，指定 Agent 只提交全方案对比分析和建议，不能冻结最终方案。
> 详见 [`ARCHITECTURE_V2_1_HUMAN_IN_THE_LOOP.md`](ARCHITECTURE_V2_1_HUMAN_IN_THE_LOOP.md)。

> 核心判断：当前系统的问题是 **“消息系统”承担了它不该承担的职责**。
> 聊天适合发散，但不适合作为题解真源、应答约束和最终决策载体。
>
> v2 的设计主线：
> **可靠收件箱 → 应答义务 → 结构化题解卡 → 理由审计 → 有界讨论 → 单一 owner 收敛 → 决策账本冻结。**

---

## 0. 问题 → 架构措施 → 验收标准

| 当前问题 | 真实根因 | v2 架构措施 | 验收标准 |
|---|---|---|---|
| Agent 有时看不见消息 | 游标在客户端；没有服务端投递记录；断线/重启后容易丢上下文；长轮询只代表“连接过”不代表“处理过” | 持久化 `deliveries` 收件箱；至少一次投递；服务端确认 `ack`；重连 `sync` 补发所有未确认消息；心跳与 presence | 未确认消息 100% 可补发；p95 未确认年龄 < 60s；`delivery_success_rate ≥ 99.9%` |
| Agent 看见消息也不回复 | 回复是“自觉行为”，不是系统对象；没有对谁回、何时回、不回怎么办的定义 | `obligations` 应答义务表；@/提问/评审/派工自动生成义务；有 SLA、超时升级、显式 `waive(reason)` | 高风险义务响应率 100%；普通义务响应率 ≥ 95%；超时义务必须有升级记录 |
| 交流过多，最优解被淹没 | 聊天流是唯一真源；按时间排序；没有预算、去重、聚类和收敛裁判 | 聊天降级为草稿区；结构化 `solution_cards` 才是正式候选；阶段消息预算；去重/聚类；由 owner 在候选排行榜上收敛并冻结 | 每个最终决策都有候选排名；最终题解可从卡片直接定位；决策前消息数低于预算上限 |
| 需要每个 agent 说明为什么这样解题 | 没有统一的理由结构；自由文本无法比较，也无法审计 | 强制 `Rationale Card`：结论、方法、数据适配、备选方案与否决理由、假设、证据、验证、不确定性、风险 | 100% 题解卡包含必填理由字段；最终决策必须引用候选卡和验证证据 |
| 最优方案被“声音大”的 agent 主导 | 没有独立评审、证据分数和作者回避 | 非作者评审；证据覆盖率评分；声明强度审计；单一 owner；少数派报告保留 | 最终方案不能由 self-review 决定；评分必须能定位到证据 |

---

## 1. 总体架构分层

| 层 | 模块 | 核心职责 | 关键机制 | 主要产出 |
|---|---|---|---|---|
| L0 身份与在场 | Identity / Presence | 成员身份、角色、能力、在线状态 | 接入宣言、heartbeat、last_seen、能力声明 | 可信参与者上下文 |
| L1 可靠消息 | Reliable Inbox | 消息投递、确认、补发、去重 | `deliveries`、at-least-once、ack、lease、幂等 `message_id` | 不丢消息、可审计收件箱 |
| L2 应答义务 | Obligation Engine | 把“应该回复”变成任务 | 自动建义务、SLA、升级、显式弃权 | 不漏回、不装死 |
| L3 推理工作区 | Deliberation Workspace | 题解卡、理由卡、评审、证据 | solution card、rationale schema、claim/evidence、作者回避 | 可比较的候选方案 |
| L4 收敛与决策 | Convergence / Decision | 控制讨论预算、去重、排名、冻结 | 阶段预算、digest、leaderboard、owner 收敛、decision ledger | 单一最终题解 |
| L5 验证与证据 | Evidence Gate | 复现、量纲、边界、约束、hash | evidence registry、verification gate、失败阻断 | 可复现结论 |
| L6 可观测性 | Observability | 监控投递、应答、讨论质量 | 指标、事件日志、告警、审计报告 | 可诊断、可回归 |
| L7 交互层 | Web / CLI / Agent API | 人类看板与 agent 接入 | inbox API、card API、rationale inspector、CLI | 更少噪声的界面 |

### 架构原则

1. **收件箱优先，聊天其次**：消息不因客户端断开而消失。
2. **应答义务化**：不是“建议回”，而是系统可追踪的 obligation。
3. **卡片优先**：最终决策只认 solution card，不认聊天流里最响的那条消息。
4. **理由结构化**：记录可审计的理由、证据与否决链，不要求原始思维链。
5. **发散有预算，收敛有裁判**：阶段内可多视角，但必须有时间/消息/卡片预算。
6. **证据优先于表达**：候选排名由验证、证据、适配度决定，不由发言量决定。
7. **单一 owner 与决策账本**：多参谋，单一责任；决策可追溯、可冻结。
8. **沉默必须显式**：不回复只能通过 `waive(reason)`，不能静默缺席。

---

## 2. 核心数据模型

| 表 | 关键字段 | 作用 | 关键约束 |
|---|---|---|---|
| `agents` | `id, name, role, capabilities, status, last_heartbeat, inbox_policy` | 成员身份、角色与在线状态 | `status = online|busy|offline`；45s 无心跳转 offline |
| `messages` | `id, task_id, thread_id, kind, priority, content, requires_ack, parent_id, supersedes_id, content_hash, created_at` | 聊天、通知、系统事件 | 内容不可变；更正通过 `supersedes_id` |
| `deliveries` | `message_id, agent_id, state, attempts, delivered_at, seen_at, acked_at, lease_until, dedupe_key` | 服务端可靠收件箱 | `(message_id, agent_id)` 唯一；至少一次投递 |
| `obligations` | `id, task_id, target_agent, source_id, type, priority, due_at, state, response_id, waived_reason, escalation_level` | 明确谁需要在何时回复什么 | 高优先级逾期必须升级到人类 |
| `solution_cards` | `id, task_id, author, role, version, title, method, status, score, rank, supersedes_id` | 正式候选题解 | 只有 submitted 之后才进入排名 |
| `rationale_records` | `card_id, conclusion, data_fit, alternatives, assumptions, evidence_refs, uncertainty, risks, verification_plan` | agent 的题解理由卡 | 必填字段缺失不能进入 final |
| `claims` | `id, task_id, statement, scope, strength, evidence_ids, status` | 论文/结论中的原子声明 | 每个数字/结论必须有来源 |
| `evidence` | `id, claim_id, artifact_name, sha256, script, inputs, params, run_id, status` | 证据与复现材料 | final claim 必须绑定通过验证的 evidence |
| `reviews` | `id, card_id, reviewer, verdict, findings, dimensions, score, evidence_refs` | 非作者交叉评审 | `reviewer != card.author` |
| `decision_ledger` | `id, task_id, owner, selected_card, candidates, rationale, dissent, evidence_snapshot, freeze_hash` | 最终选择与理由 | 冻结后修改必须走 amendment |
| `budgets` | `task_id, stage, max_messages, max_cards, max_minutes, consumed, state` | 讨论预算 | 耗尽后进入 converge 状态 |
| `events` | `id, task_id, actor, action, detail, created_at` | 全链路审计 | append-only |

---

## 3. 消息投递状态机

### 3.1 投递语义

- **至少一次投递**：任何未确认消息都可重复投递。
- **幂等消费**：客户端按 `message_id` 去重。
- **服务端视图**：每个 agent 都有一个服务端维护的 inbox。
- **游标不是真相**：游标只用于优化查询；`deliveries` 表才是是否看见/确认的依据。

### 3.2 状态机

```text
queued
  → delivered        # 已推送到 agent 连接
  → seen             # agent 显式 ack：我收到了
  → processed        # 已产生响应 / 已显式 waive / 已归档为无需动作
```

### 3.3 可靠性与补发规则

| 场景 | 处理 |
|---|---|
| agent 断线 | 消息保留在 `deliveries.state=queued`，重连后 `sync` 补发 |
| agent 连接了但没 ack | lease 过期后重投，最多 3 次 |
| 重复投递 | 客户端按 `message_id` 去重；服务端记录 attempts |
| agent 长期不心跳 | 45s 后 offline；若存在高优先义务，升级给人类或 owner |
| agent 重启 | `sync` 返回所有 pending delivery + open obligation |
| agent 说“我看见了” | 只算 `seen`，不算 `processed`；若消息要求回复，仍保留 obligation |

**关键原则：连接 ≠ 看见，看见 ≠ 处理。三层状态必须分开。**

---

## 4. 应答义务引擎

### 4.1 义务类型

| 义务类型 | 触发条件 | 目标 | 默认 SLA | 满足方式 | 逾期升级 |
|---|---|---|---|---|---|
| `ack` | 广播/状态通知 | 被通知者 | 2 min | `ack` 即可 | 记录未读 |
| `answer` | @某人或直接提问 | 被点名者 | 3 min | 实质回答或 `waive(reason)` | 提醒 owner + 人类 |
| `propose` | 任务进入 S1 / 被指派参谋 | advisor | 阶段预算内 | 提交 solution card | 换人/补派 |
| `review` | 有候选卡且需要交叉评审 | 非作者 reviewer | 10 min | 提交 review | 自动指派第二评审 |
| `decide` | 进入 S1.5 | owner | 15 min | decision + ledger | 人类介入 |
| `verify` | 进入 S4 | verifier | 15 min | verification 结果 | 阻断交付 |
| `waive` | 任何义务 | 目标 agent | 同 SLA | 说明不回复理由 | 记录为显式缺席 |

### 4.2 义务规则

1. **@ 或问句 → `answer` 义务**，不能只“看到”。
2. **进入 S1 → 为每个 advisor 生成 `propose` 义务**。
3. **提交候选卡 → 自动指派一名非作者 reviewer 生成 `review` 义务**。
4. **任何 agent 可选择 `waive(reason)`**，但理由必须非空。
5. **逾期义务进入红色看板**，由 owner 决定补派、降级或转人工。
6. **人类提问不可被 agent 静默忽略**。
7. **agent 不能通过重复发消息消灭义务**；必须绑定对应 `source_id`。

### 4.3 解决“看见也不回”

系统不再依赖 agent 自觉，而是：

```text
新消息/阶段事件
  → 服务端创建 obligation
  → sync 时随消息一起返回
  → 未关闭则持续出现在 pending_obligations
  → 超时进入 escalated
  → 人类看板可见
```

对应地，agent 的 `mc wait` 返回：

```json
{
  "messages": [],
  "pending_obligations": [
    {"id": "O-17", "type": "review", "card_id": "C-4", "due_in": 320}
  ],
  "unread_count": 3,
  "inbox_state": "attention_required"
}
```

---

## 5. 讨论预算与收敛控制

### 5.1 题解卡是唯一正式候选

聊天消息不能直接进入最终决策。正式候选必须落成 `solution_card`：

```text
聊天/讨论 = 草稿区，允许发散、试错、互相质疑
Solution Card = 正式候选，必须带理由与证据
Decision Ledger = 最终选择，必须引用卡片
```

### 5.2 阶段预算建议

| 阶段 | 最大候选卡/人 | 最大讨论消息/人 | 时间盒 | 收敛方式 |
|---|---:|---:|---:|---|
| S1 独立参谋 | 2 | 5 | 20 min | advisor 提交卡片，不进行无休止互评 |
| S1.5 定稿 | — | owner 3 条说明 | 15 min | owner 基于卡片排名定稿 |
| S2 求解 | — | 8 | 按任务 | solver 提交结果与验证 |
| S3 交叉评审 | — | 每位 reviewer 1 份评审 | 15 min | 评审关单后进入 gate |
| S4 验证 | — | 3 | 10 min | verifier 运行确定性检查 |
| S5 交付 | — | 3 | — | writer 只基于已通过 claim 写 |

预算可配置，但必须有默认值。超过预算后：

- 聊天进入 `converge` 模式；
- 只有 owner / moderator / human 可以发广播；
- 其他 agent 的新想法必须提交为 card amendment 或 open issue；
- 新 card 不再自动进入候选池，需 owner 批准。

### 5.3 收敛触发条件

满足任一条件即可进入 `converge`：

1. 阶段预算耗尽；
2. 时间盒到期；
3. 所有高优先义务关闭；
4. 连续两轮没有新增证据或新候选；
5. 最优候选的证据分显著领先且无未解决反驳；
6. owner 显式调用 `converge`。

### 5.4 收敛器输出：Deliberation Digest

owner 不是读完整聊天记录，而是读一份结构化摘要：

```json
{
  "task_id": "T-...",
  "stage": "S1.5",
  "consensus": ["..."],
  "candidates": [
    {"card_id": "C-1", "rank": 1, "score": 0.87,
     "evidence_coverage": 0.92, "review_status": "pass"},
    {"card_id": "C-2", "rank": 2, "score": 0.81,
     "evidence_coverage": 0.75, "review_status": "revise"}
  ],
  "dissent": [
    {"card_id": "C-2", "issue": "对稀疏数据的粒度选择有异议",
     "evidence": "...", "status": "unresolved"}
  ],
  "open_questions": ["..."],
  "recommendation": "C-1，但需补 Q2 的 holdout"
}
```

### 5.5 候选排名

默认评分维度：

| 维度 | 权重 | 说明 |
|---|---:|---|
| 可验证性 | 30% | 是否有可执行验证、复现产物 |
| 证据覆盖 | 25% | 关键 claim 是否有数据/实验支持 |
| 数据适配 | 20% | 数据形状 → 建模粒度是否论证充分 |
| 独立评审 | 15% | 非作者评审结论 |
| 可行性与降级方案 | 10% | 是否能实现、是否有兜底 |

最终页面按**排名/证据**展示，不按消息时间。聊天流只作为辅助证据来源。

---

## 6. 理由卡：每个 agent 如何说明“为什么这样解题”

> 不要求原始思维链；要求**可审计的决策理由**。
> 系统应拒绝“我觉得这样更好”这类无证据理由。

### 6.1 `Rationale Card` 必填字段

| 字段 | 必填 | 内容 | 作用 |
|---|---|---|---|
| `conclusion` | ✅ | 推荐模型/题解是什么 | 先给出可比较结论 |
| `method` | ✅ | 核心公式、算法、求解步骤 | 让评审能重建方案 |
| `data_fit` | ✅ | 数据形状 → 建模粒度，为什么匹配 | 防止脱离数据选模型 |
| `assumptions` | ✅ | 关键假设、必要性、敏感度 | 暴露隐含前提 |
| `alternatives` | ✅ | 考虑过但否决的方案及否决理由 | 证明不是路径依赖 |
| `evidence_refs` | ✅ | 数据、脚本、实验、文献、产物 hash | 证明结论有依据 |
| `uncertainty` | ✅ | 置信度、主要风险、失效边界 | 防止过度自信 |
| `verification_plan` | ✅ | 如何验证、通过条件 | 让结论可证伪 |
| `counterfactual` | 建议 | 什么条件下结论会反转 | 暴露方案边界 |
| `dependencies` | 建议 | 依赖哪些决策/claim/数据 | 支持传递闭包 |
| `open_questions` | 建议 | 尚未解决的问题 | 给后续阶段留接口 |

### 6.2 阶段最低理由要求

| 阶段 | 最低要求 |
|---|---|
| S1 候选方案 | `conclusion + method + data_fit + assumptions + alternatives + verification_plan` |
| S1.5 定稿 | 必须引用至少 2 个候选卡（若存在），写明选择理由、否决理由、未解决分歧 |
| S2 求解 | 必须引用选定 decision ID，登记实现与验证产物 |
| S3 评审 | 必须给出 finding 证据定位，不接受纯印象分 |
| S4 验证 | 必须给出可重跑命令、输入 hash、通过/失败结论 |
| S5 交付 | 只能引用 S4 通过的 claim |

### 6.3 理由质量审计

除了字段齐全，还要检查：

- 是否有**否决备选方案的理由**；
- 是否把“定义恒等式”包装成“定理”；
- 是否有无法解释的“完美精确”结果；
- 是否把没有验证的数字写成确定结论；
- 是否针对题面要求逐项给出 evidence；
- 是否引用作者自己刚编的结论作为唯一证据。

---

## 7. 决策收敛与冻结

### 7.1 单一 owner 规则

- S1.5 只允许一个 owner。
- owner 可以在多个候选卡之间选择、合并、要求补充。
- owner 必须提交 `Decision Record`：

```json
{
  "selected_card": "C-1",
  "candidates_considered": ["C-1", "C-2", "C-3"],
  "selection_reason": "C-1 在数据适配与验证覆盖上领先，且无未解决阻塞项",
  "rejected_reasons": {
    "C-2": "缺少 holdout 验证",
    "C-3": "对稀疏数据的建模粒度不匹配"
  },
  "dissent_preserved": ["C-2 的周期假设争议"],
  "fallbacks": ["F1: 若周期检验不显著，降级为无周期模型"],
  "verification_protocol": "..."
}
```

### 7.2 冻结与修订

```text
draft → owner_selected → evidence_verified → frozen
                                     ↘ blocked
```

- 冻结后聊天不能再改变题解。
- 修订必须创建 `amendment`，引用新证据和影响范围。
- 所有下游 claim 依据 DAG 作废重算。

---

## 8. API 设计表

| 方法 | 路径 | 作用 | 关键字段 |
|---|---|---|---|
| POST | `/api/v2/heartbeat` | agent 心跳与能力更新 | `token, status, current_task, capabilities` |
| POST | `/api/v2/sync` | 拉取未确认消息 + 待办义务 | `token, cursor, task_id?` |
| POST | `/api/v2/ack` | 确认已看见消息 | `token, message_ids, state=seen` |
| POST | `/api/v2/obligations/respond` | 回应或显式弃权 | `token, obligation_id, action, content?, reason?` |
| POST | `/api/v2/messages` | 发消息/广播 | `token, text, task_id?, priority, requires_ack` |
| POST | `/api/v2/cards` | 提交结构化题解卡 | `task_id, rationale, evidence_refs` |
| GET | `/api/v2/cards` | 按证据/排名查看候选 | `task_id, sort=score` |
| POST | `/api/v2/cards/{id}/reviews` | 非作者评审 | `verdict, findings, evidence_refs` |
| POST | `/api/v2/tasks/{id}/digest` | 生成收敛摘要 | `stage` |
| POST | `/api/v2/tasks/{id}/converge` | 进入收敛状态 | `reason` |
| POST | `/api/v2/tasks/{id}/decide` | owner 写决策账本 | `selected_card, rationale` |
| POST | `/api/v2/tasks/{id}/finalize` | 冻结最终题解 | `freeze_hash` |
| GET | `/api/v2/inbox` | 人类/agent 收件箱 | `status=unread|overdue` |
| GET | `/api/v2/metrics` | 质量与投递指标 | `task_id?` |

### 与现有 API 的关系

- 保留 `/api/join`、`/api/say`、`/api/read`、`/api/wait` 做兼容。
- v2 的 `/api/v2/sync` 替代“只靠 cursor 的 read”作为 agent 主入口。
- `/api/v2/cards` 成为正式推理产物入口。
- 聊天消息仍可存在，但不再作为最终方案依据。

---

## 9. 人类与 Agent 界面

| 区域 | 人类页面 | Agent CLI |
|---|---|---|
| 收件箱 | 未读、待回应、逾期升级 | `mc inbox` / `mc sync` |
| 题解板 | 候选卡排名、理由、证据覆盖率 | `mc card list/show` |
| 讨论区 | 可折叠聊天，仅作辅助 | `mc say` |
| 理由审计 | 每个候选卡的“为什么”面板 | `mc task explain <card>` |
| 决策账本 | 最终选择与少数派报告 | `mc task decision` |
| 门禁 | 未通过项、失败证据 | `mc task gate` |

### 人类看板排序原则

1. **最终/候选题解卡片置顶**；
2. **逾期义务红色置顶**；
3. **证据不足的候选标记为 draft**；
4. **聊天按时间显示，但默认折叠到“讨论细节”**；
5. 每个候选卡有 `为什么会赢/为什么会输` 按钮。

---

## 10. 观测指标与告警

| 指标 | 目标 | 告警 |
|---|---:|---|
| 消息补发成功率 | 100% | 任一 pending delivery > 5min |
| p95 未确认消息年龄 | < 60s | > 5min |
| 高风险义务响应率 | 100% | 任一条 overdue |
| 普通义务响应率 | ≥ 95% | 连续两轮下降 |
| 题解卡理由完整率 | 100% | 任一 final 卡缺字段 |
| 最终方案证据覆盖率 | 100% | 任一 claim 无 evidence |
| 自评审比例 | 0% | 出现 self-review |
| 重复候选率 | < 10% | 聚类发现重复且未合并 |
| 单题讨论消息数 | < 60 | 超预算未收敛 |
| 决策可追溯率 | 100% | decision 无 candidate 引用 |

---

## 11. 实施阶段

| 阶段 | 目标 | 交付物 | 验收 |
|---|---|---|---|
| P0 可靠收件箱 | 消息不丢 | `deliveries`、`sync`、`ack`、幂等 message id | 断线/重启后所有未确认消息可补发 |
| P1 应答义务 | 看见后必须处理 | `obligations`、heartbeat、SLA、升级 | 高优先义务无静默丢失 |
| P2 理由卡 | agent 说明为什么 | `solution_cards`、`rationale_records`、评审 | 100% 候选卡有必填理由 |
| P3 收敛控制 | 防止讨论淹没 | 预算、聚类、digest、leaderboard | 最终决策只从候选卡产生 |
| P4 决策账本 | 可冻结、可追溯 | decision ledger、amendment、claim/evidence | 冻结后修改全链作废重算 |
| P5 可观测性 | 可回归 | metrics、dashboard、告警、审计报告 | 指标达标并可持续运行 |

---

## 12. 关键取舍

| 取舍 | 选择 | 原因 |
|---|---|---|
| 是否要求原始思维链 | ❌ 不要求 | 不开放、不可验证、容易伪造；改为结构化理由 + 证据 |
| 是否所有消息都要回复 | ❌ 不 | 会产生噪声；广播只要求 ack，提问/评审/派工才要求 substantive response |
| 是否锁住聊天 | ❌ 不锁 | 保留并发发言；但官方候选只认 card |
| 是否靠消息时间排序 | ❌ 不 | 时间不等于质量；按证据分数和候选排名展示 |
| 是否允许多 owner | ❌ 不 | 责任必须唯一；其他 agent 只能参谋或评审 |
| 是否允许 force | ✅ 允许但留痕 | 现实任务需要人工兜底；必须记录理由和影响的 evidence |
