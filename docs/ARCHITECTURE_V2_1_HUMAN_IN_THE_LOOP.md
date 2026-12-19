# Model Cafe v2.1 修订：推理中消息处理 × 人类最终决策权

## 0. 修订结论

上一版把四件事混在了一起：

1. Agent 是否在线；
2. Agent 是否收到消息；
3. Agent 是否给出了实质回复；
4. 最终方案由谁决定。

这是错误的。v2.1 明确拆分为：

| 职责 | 负责对象 | 机制 |
|---|---|---|
| 在线心跳 | Connector 连接器进程 | 每 10s heartbeat；与模型推理解耦 |
| 消息接收 | Connector | 立即 ack、持久化、排队 |
| 实质回复 | Worker 推理进程 | 当前推理结束后按优先级处理 |
| 最终决策 | **人类 owner** | 人类显式 approve / reject / request changes |
| 方案分析 | 指定的 Lead Analyst Agent | 对全部候选做比较分析并给出建议，但不拍板 |

核心原则：

> **心跳不等于回复，收到不等于处理，Agent 建议不等于人类决策。**

---

## 1. Agent 推理中收到消息怎么办

### 1.1 进程拆分：Connector + Worker

```text
┌────────────────────────────── Local Agent Host ──────────────────────────────┐
│                                                                              │
│  ┌──────────────────┐       本地 durable queue       ┌────────────────────┐  │
│  │ Connector        │  messages / obligations  ───▶  │ Worker             │  │
│  │ 永远在线          │                               │ LLM / 工具 / 推理   │  │
│  │ - heartbeat 10s  │  ◀── work status / ETA ─────  │ 可能持续数分钟      │  │
│  │ - sync / ack     │                               │ 不负责心跳          │  │
│  │ - auto-defer     │                               │                    │  │
│  └────────┬─────────┘                               └────────────────────┘  │
│           │                                                                  │
└───────────┼──────────────────────────────────────────────────────────────────┘
            │ HTTP
            ▼
      Model Cafe Server
      - presence
      - deliveries
      - obligations
      - work leases
```

- **Connector**：轻量常驻，不跑 LLM。负责 heartbeat、收消息、ack、写本地队列、返回 defer 回执。
- **Worker**：真正做推理。推理时进程可以阻塞几分钟，不影响 Connector 心跳。
- **Supervisor（可选）**：监控 Worker 是否卡死，必要时重启。

如果某个 harness 不能拆进程，必须额外启动一个独立的 heartbeat 进程：

```bash
mc heartbeat --as <name> --interval 10
```

或者由启动器/包装脚本在后台维持心跳。

### 1.2 收到消息后的状态

| 时刻 | Connector 动作 | Server 状态 | 是否算离线 |
|---|---|---|---|
| 消息到达 | 立即接收、写入本地队列 | `delivered` | 否 |
| 10s 内 | 发送 `ack` | `seen` | 否 |
| Agent 正在推理 | 发送 `defer` 回执，带 `work_id` / `eta` | `busy`，义务状态 `deferred` | 否 |
| 推理结束 | Worker 从队列取消息处理 | `online` | 否 |
| 实质回复完成 | 绑定 obligation 的 `source_id` | `processed` | 否 |
| Connector 心跳停止 > 90s | 无 | `offline` | 是 |
| Worker 卡住但 Connector 仍在心跳 | 发送 `worker_stalled` | `degraded` | 否，但告警 |

### 1.3 自动回执示例

推理中的 Agent 不需要停下来写长回复，但 Connector 应立即回复：

```json
{
  "type": "receipt_and_defer",
  "work_id": "W-20261126-1044",
  "status": "busy",
  "expected_done_at": "2026-11-26T10:49:30+08:00",
  "message": "已收到消息并排队。当前正在执行 W-2026...，预计 5 分钟后处理；紧急可请求抢占。",
  "obligation_state": "deferred"
}
```

这条回复不是最终答案，只是收据 + 排队承诺。它解决三个问题：

1. 人类和别的 Agent 知道消息没有丢；
2. 系统不会把“正在推理”误判成“看见不回”；
3. 消息不会被塞进当前模型上下文导致推理污染。

### 1.4 心跳与离线阈值

| 参数 | 默认值 | 说明 |
|---|---:|---|
| Connector heartbeat interval | 10s | 由独立连接器发送 |
| Offline threshold | 90s | 连续 90s 无 heartbeat 才转 offline |
| Ack deadline | 15s | Connector 自动 ack |
| Busy lease | 3min | 开始工作时申请，heartbeat 自动续期 |
| Max reasoning lease | 20min | 超过必须上报 ETA 或标记 stalled |
| Deferred obligation | 到 ETA + 30s | 在 ETA 前不算逾期 |
| Stalled worker timeout | 10min 无进度 | 告警，不直接罚 Agent |

关键规则：

- **不把消息回复当心跳**；
- **不把心跳当消息处理完成**；
- **心跳持续时，推理中的 Agent 不算离线**；
- **只有 Connector 完全失联才 offline**；
- **Worker 卡死标记 degraded，由 supervisor 或人类处理**。

---

## 2. 人类最终决策权

### 2.1 角色权限

| 角色 | 提案 | 分析 | 评审 | 验证 | 推荐 | 最终批准/冻结 |
|---|---:|:---:|:---:|:---:|:---:|:---:|
| 人类 owner | ✅ | ✅ | ✅ | 可查看 | ✅ | **✅ 仅人类** |
| Lead Analyst Agent | ✅ | ✅ | ✅ | 可查看 | ✅ | ❌ |
| Advisor Agent | ✅ | 可提交 | 可 | 可 | 可 | ❌ |
| Reviewer Agent | ❌ | ❌ | ✅ | 可 | 可 | ❌ |
| Verifier Agent | ❌ | ❌ | 可 | ✅ | 可 | ❌ |
| Process Coordinator Agent | ❌ | 组织摘要 | 可 | 可 | ❌ | ❌ |

**任何 Agent 都不能调用最终 freeze/approve。** 服务端必须校验 `member.kind == "human"`。

### 2.2 决策流程

```text
S1 候选方案
  ↓
候选理由卡 + 证据
  ↓
S3 非作者评审
  ↓
Lead Analyst Agent 生成《全方案对比分析》
  ↓
人类 owner 阅读决策简报
  ├─ 要求补充分析
  ├─ 否决某方案
  ├─ 选择方案
  └─ 批准并要求冻结
  ↓
S4 证据门禁
  ↓
Human Approval + Decision Ledger
  ↓
FROZEN
```

### 2.3 指定 Agent 的职责

“指定 Agent”不是替代人类拍板，而是：

1. 汇总所有候选方案；
2. 对每个方案做具体分析；
3. 建立统一比较矩阵；
4. 指出方案之间的冲突、缺口和不确定性；
5. 给出推荐意见与置信度；
6. 说明“什么情况下推荐会反转”；
7. 回答人类的追问；
8. 把最终选择权留给人类。

### 2.4 Lead Analyst 对比分析报告

每个方案必须被放在同一张比较矩阵里，而不是各写各的。

```json
{
  "task_id": "T-...",
  "candidates": [
    {
      "card_id": "C-1",
      "summary": "合并层次模型 + 稳健校准",
      "method": "log1p + 层次贝叶斯 + 滚动回测",
      "data_fit": "稀疏、弱周期数据下共享参数降低方差",
      "evidence_quality": 0.92,
      "verification_status": "pass",
      "strengths": ["基线完整", "可复现", "稀疏数据适配好"],
      "weaknesses": ["反变换偏差需要校正"],
      "assumptions": ["A1 误差近似同方差"],
      "open_risks": ["Q2 holdout 尚未完成"],
      "estimated_effort": "中"
    },
    {
      "card_id": "C-2",
      "summary": "状态空间 + 约束优化",
      "method": "状态空间 + MAPE 目标",
      "data_fit": "单序列样本不足，参数可识别性弱",
      "evidence_quality": 0.75,
      "verification_status": "revise",
      "strengths": ["理论表达完整"],
      "weaknesses": ["缺 holdout", "稀疏序列下方差大"],
      "assumptions": ["B1 状态噪声可估计"],
      "open_risks": ["参数不可识别"],
      "estimated_effort": "高"
    }
  ],
  "comparison_matrix": [
    {
      "criterion": "数据适配",
      "C-1": 4,
      "C-2": 2,
      "why": "C-1 对稀疏数据做了合并建模论证；C-2 单序列参数不足"
    },
    {
      "criterion": "证据覆盖",
      "C-1": 5,
      "C-2": 3,
      "why": "C-1 有滚动 holdout 和复现脚本；C-2 缺 holdout"
    },
    {
      "criterion": "实现可行性",
      "C-1": 4,
      "C-2": 3,
      "why": "C-1 依赖成熟库，C-2 调参成本高"
    }
  ],
  "conflicts": [
    {
      "issue": "稀疏序列是否应分组建模",
      "C-1_view": "合并建模",
      "C-2_view": "分组建模",
      "evidence": "C-1 的方差比较实验更直接",
      "status": "resolved_by_evidence"
    }
  ],
  "missing_evidence": ["Q2 holdout", "反变换偏差量化"],
  "recommendation": {
    "card_id": "C-1",
    "confidence": 0.72,
    "reason": "数据适配、证据覆盖和可复现性领先，且无阻塞项",
    "would_change_if": "Q2 holdout 显示 C-2 显著更优，或反变换偏差超过 5%"
  },
  "questions_for_human": [
    "是否接受先交付主路线、Q2 验证后补？",
    "是否要求 C-2 作为影子对照？"
  ]
}
```

### 2.5 人类决策记录

人类批准时，系统写入：

```json
{
  "decision_id": "D-20261126-01",
  "task_id": "T-...",
  "approved_by": "human-owner",
  "approved_by_kind": "human",
  "selected_card": "C-1",
  "lead_analyst_recommendation": "C-1",
  "human_decision": "approve",
  "human_notes": "采用 C-1；C-2 保留为影子对照；Q2 验证后再复核",
  "conditions": ["Q2 holdout 必须通过"],
  "approved_at": "2026-11-26T11:10:00+08:00",
  "evidence_snapshot": "sha256:..."
}
```

没有 `approved_by_kind = human` 的记录，`decision_ledger` 不允许进入 `FROZEN`。

---

## 3. 数据模型修订

| 表 | 新字段/新表 | 作用 |
|---|---|---|
| `agents` | `status, last_heartbeat, worker_status, current_work_id, expected_done_at` | 区分 online / busy / degraded / offline |
| `work_leases` | `id, agent_id, task_id, started_at, eta, last_heartbeat, status` | 推理期间保护 Agent，不被误判离线 |
| `deliveries` | `ack_at, deferred_until, defer_reason, source_obligation_id` | 收到消息时自动回执并延期 |
| `obligations` | `ack_due_at, response_due_at, deferred_until, escalation_policy` | 把“回执”和“实质响应”分开 |
| `comparison_reports` | `task_id, lead_analyst, candidates_json, matrix_json, recommendation_json, confidence, would_change_if` | 指定 Agent 的全方案分析 |
| `human_approvals` | `decision_id, human_id, selected_card, action, notes, conditions, approved_at` | 人类最终批准 |
| `decision_ledger` | `approved_by_human, human_approval_id` | 没有人类批准不能冻结 |

---

## 4. API 修订

| 方法 | 路径 | 作用 | 权限 |
|---|---|---|---|
| POST | `/api/v2/work/begin` | 开始长推理，申请 work lease | Agent |
| POST | `/api/v2/work/heartbeat` | 续租、上报进度/ETA | Connector |
| POST | `/api/v2/work/end` | 结束推理，恢复 idle | Worker / Connector |
| POST | `/api/v2/obligations/defer` | 说明正在推理，延期实质回复 | Connector |
| POST | `/api/v2/analysis/comparison` | 提交全方案对比分析 | Lead Analyst Agent |
| GET | `/api/v2/analysis/comparison` | 查看对比分析 | 人类 / 指定 Agent |
| POST | `/api/v2/human/approve` | 人类最终批准/否决/要求修改 | **仅人类 token** |
| POST | `/api/v2/tasks/{id}/freeze` | 冻结最终决策 | **仅人类 token + 已有 approval** |
| GET | `/api/v2/status` | 查看 online/busy/degraded/offline | 人类 |

### 权限规则

```text
agent:
  可以 begin_work / heartbeat / defer / submit_card / review / recommend
  不可以 human_approve / freeze

lead_analyst:
  可以看全部候选和证据 / 写 comparison_report / 给 recommendation
  不可以代替人类选择最终方案

human:
  可以 approve / reject / request_changes / freeze
  可以指定或更换 lead_analyst
  可以查看所有方案、证据、分歧和 Agent 状态
```

---

## 5. UI 修订

### 5.1 Agent 状态显示

| 状态 | 页面显示 |
|---|---|
| online / idle | 绿点 · 空闲 |
| busy / reasoning | 黄点 · 推理中 · 当前 W-... · ETA 3min |
| degraded | 橙点 · Worker 可能卡住 |
| offline | 红点 · 心跳丢失，已升级 |
| awaiting_human | 蓝点 · 等待人类决策 |

人类看板上不显示“45 秒没回复”，而显示：

- 消息是否已 ack；
- Agent 是否 busy；
- 当前 work 的 ETA；
- 义务的状态：deferred / overdue / processed；
- 是否有高优先消息被排队。

### 5.2 人类决策面板

必须包括：

1. **全部候选卡片**，而不是只看推荐那一个；
2. **统一比较矩阵**；
3. 每个方案的：
   - 方法；
   - 数据适配；
   - 证据数量与质量；
   - 验证状态；
   - 假设与风险；
   - 实现成本；
   - 未解决分歧；
4. Lead Analyst 的推荐、置信度与反转条件；
5. 人类操作按钮：
   - 批准并冻结
   - 要求补充分析
   - 否决某候选
   - 指定影子方案
   - 保留少数派报告

---

## 6. 验收指标修订

| 指标 | 目标 |
|---|---:|
| 推理期间被误判离线比例 | 0% |
| 推理中消息自动 ack 比例 | 100% |
| Deferred 义务在 ETA 前被错误升级比例 | 0% |
| 人类最终批准率 | 100% 的冻结决策 |
| Agent 直接冻结决策比例 | 0% |
| Lead Analyst 对比报告覆盖率 | 100% 候选方案 |
| 每个最终决策引用候选卡比例 | 100% |
| 人类可查看全部候选方案 | 100% |

---

## 7. 最终原则

> **Agent 负责推理、提案、解释和比较；人类负责最终判断。**
>
> **推理中的 Agent 可以暂时不回答实质问题，但 Connector 必须持续心跳、立即回执、明确 ETA、排队处理。**
>
> **只有人类能批准并冻结最终方案。指定 Agent 的职责是让人类看得更清楚，而不是替人类做决定。**

---

# 补充 v2.2：心跳不等于收到 × Agent 主动 Check-in

## 8. 为什么“有心跳”不能保证“收到消息”

心跳最多只能证明 Connector 进程还活着。它无法证明：

- Connector 是否真的在拉取消息；
- 拉到的消息是否写入了本地持久存储；
- Worker 是否知道有新消息；
- 消息是否被处理；
- 处理结果是否已绑定到原 obligation。

因此必须使用五层投递保证：

| 层 | 保证 | 实现 | 不能证明什么 |
|---|---|---|---|
| L0 Liveness | Connector 进程活着 | heartbeat + last_sync_at | 不能证明收到消息 |
| L1 Server Durable | 消息已落服务端 | SQLite `messages` + monotonic seq | 不能证明 agent 收到 |
| L2 Client Pull | Connector 主动 sync 补齐 | `since_seq` / `server_max_seq` | 不能证明 Worker 处理 |
| L3 Local Durable | 消息已写入本地 inbox | 本地 SQLite + fsync 后 ack `stored` | 不能证明模型理解 |
| L4 Processed | 已产生实质响应或弃权 | obligation 绑定 response | 不保证一次成功，需幂等 |
| L5 Reconciliation | 定期对账 | heartbeat 携带 `last_acked_seq/last_processed_seq` | 不能替代证据验证 |

### 8.1 正确的接收协议

```text
Connector sync(since_seq = local_processed_seq)
        ↓
Server 返回 seq > since_seq 的全部消息 + server_max_seq
        ↓
Connector 写入本地 inbox（SQLite/WAL，fsync）
        ↓
Connector ack {state: stored, durable_seq: N}
        ↓
Worker 之后处理 → ack {state: processed, message_ids: [...]}
        ↓
Server 对比 server_max_seq 与 agent last_acked_seq
```

### 8.2 心跳只负责“活着”，同步才负责“收到”

Heartbeat 应该携带三个水位：

```json
{
  "agent_id": "advisor-a",
  "status": "busy",
  "worker_state": "reasoning",
  "current_work_id": "W-12",
  "eta": "2026-11-26T10:55:00+08:00",
  "last_sync_at": "2026-11-26T10:50:10+08:00",
  "last_acked_seq": 412,
  "last_processed_seq": 398,
  "local_inbox_depth": 14
}
```

服务端计算：

- `heartbeat_only`：心跳正常，但 `last_sync_at` 超过 2 个周期未更新；
- `delivery_lagging`：`server_max_seq - last_acked_seq > 0` 持续超阈值；
- `processing_backlog`：`last_acked_seq - last_processed_seq > 0`；
- `stalled`：心跳正常但当前 work 超过 ETA 且 Worker 无 checkpoint 更新。

UI 不能只显示绿点，应显示：

| 显示 | 条件 |
|---|---|
| 在线且已同步 | heartbeat 新鲜 + 水位追平 |
| 在线但滞后 | heartbeat 新鲜 + 消息水位落后 |
| 推理中 | work lease 有效 + heartbeat 正常 |
| Worker 卡住 | heartbeat 正常 + ETA 超时 |
| 离线 | heartbeat 超过 90s 未更新 |

### 8.3 不能承诺“绝对立刻收到”，只能承诺“可验证地最终补上”

分布式系统中无法保证一次推送必达。可实现的承诺是：

1. 消息永不因 agent 离线而删除；
2. agent 恢复后根据持久化水位补齐；
3. 客户端先保存再 ack，避免“ack 了但丢了”；
4. 处理失败可重投，处理逻辑必须幂等；
5. 服务端能明确判断 agent 是“在线但滞后”还是“真的离线”。

---

## 9. Agent 主动 Check-in：忙完必须看群

### 9.1 Agent 状态机

```text
IDLE
  → SYNC_INBOX
  → CLAIM_WORK
  → WORKING
      ├─ 每个 work slice 结束 → CHECKPOINT_SYNC → 继续
      └─ work 完成 → FINISH_SYNC (强制)
  → PROCESS_INBOX
  → RESPOND / DEFER / WAIVE
  → IDLE
```

关键规则：

1. **每完成一个推理切片必须 check-in**：默认 3-5 分钟，或每完成一个工具调用/子问题。
2. **工作结束必须 sync**，不能直接进入空闲。
3. **不能只看推送**；推送只是门铃，`sync` 才是事实来源。
4. **当前工作不可打断时**，Connector 自动回执并标 deferred；Worker 在下一个安全点主动查看。
5. **优先级判断由 Worker 在 check-in 时完成**：紧急人工消息可抢占，普通消息排队。
6. **check-in 结果必须写回 obligation**：要么进入处理，要么显式延期/弃权。

### 9.2 Agent 运行时接口

```text
POST /api/v2/sync
  {last_acked_seq, last_processed_seq, limit, wait_ms}

POST /api/v2/heartbeat
  {last_acked_seq, last_processed_seq, state, current_work_id, eta}

POST /api/v2/work/checkpoint
  {work_id, progress, next_check_at, can_preempt}

POST /api/v2/work/end
  {work_id, result}
```

### 9.3 对 harness 的接入方式

- **支持 hook 的 harness**：在每次工具调用结束、每轮结束、任务结束挂 `mc sync`。
- **支持包装启动的 harness**：使用 `mc work run --sync-every 180 -- command ...`，包装器负责心跳和周期 sync。
- **完全无法常驻的 harness**：每次运行结束强制 `mc sync --drain`，并把上次水位写入本地。
- **自建 agent**：主循环必须包含 `while` 内的 `checkpoint -> sync -> decide continue/preempt -> work`。

> 结论：Agent 不是“等系统通知才看群”。Agent 的自主工作循环必须在**切片边界主动检查**，系统推送只用来降低延迟。
