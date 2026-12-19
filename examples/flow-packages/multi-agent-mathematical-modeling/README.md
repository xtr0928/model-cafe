# multi-agent-mathematical-modeling · V6.1 复刻

本工作流包把 [xtr0928/Multi-agent-mathematical-modeling](https://github.com/xtr0928/Multi-agent-mathematical-modeling)
的 **V6.1 数模管线**复刻到 Model Cafe Workbench 中，作为可直接编辑、运行、分享、迁移的
`cafe.flow` 工作流包。

- 上游 commit：`e081f5ea98253450edc5d192e438b73a4096061d`
- 上游工作流：`S-1 反投毒摄入门禁 → S0 题意解析 → S1 四模型参谋+分歧清单+假设官+DA → S1.5 单一拍板者定稿 → S2 双轨迹 A/B → S2.5 实现-定稿比对门禁 → S3 四模型评审+投票 → S4 数值门禁 → S5 装配写作+排版视觉官 → S5b 四模型作者回避抽取 → S6 自动修复回路 → S7 产物分数回归门 → 最终交付`
- 上游调用预算：完整场次约 30 次 LLM 调用（本包中确定性门禁节点为 0 LLM；四模型节点按角色分别绑定本机 harness/provider/model）

## 节点与上游映射

| Workbench 节点 | 角色 | 上游阶段 / 代码 |
|---|---|---|
| `n_s_minus_1_ingest` | `ingest_officer` | S-1，`pipeline/ingest/anti_poison_gate.py`（V6.1，8 类 30 项，fail-closed） |
| `n_s0_parse` | `problem_parser` | S0，`orchestrator.s0_parse` + `2analysis-modeling` |
| `n_s1_advisor_deepseek/glm/kimi/qwen` | `advisor_*` | S1 四模型参谋，`orchestrator.s1_advisors_propose` + `ROLE_PROMPTS['advisor']` |
| `n_s1_divergence` | `divergence_lister` | S1 分歧清单，`orchestrator.s1_divergence` |
| `n_s1_assumption_officer` | `assumption_officer` | S1 假设官，`assumptions/officer.py` |
| `n_s1_da` | `devils_advocate` | S1 DA 挑战，`reflect/devils_advocate.py` |
| `n_s15_owner_decision` | `owner_decision` | S1.5 单一拍板者（新开零上下文 DeepSeek），`orchestrator.s15_owner_decide` + `ROLE_PROMPTS['owner_decision']` |
| `n_s2_track_a/b` | `track_a_executor` / `track_b_executor` | S2 双轨迹执行，`orchestrator.s2_dual_track` + `3coding-visual` |
| `n_s2_reflect` | `reflector` | S2 反思器，`reflect/reflector.py` |
| `n_s25_fidelity_gate` | `fidelity_gate` | S2.5 实现-定稿比对，`gate/design_fidelity_gate.py`（0 LLM） |
| `n_s3_review_deepseek/glm/kimi/qwen` | `reviewer_*` | S3 四模型评审，`orchestrator.s3_review` + `mathmodel-judge-perspective` v2.9 |
| `n_s3_vote_and_repair_order` | `tournament_voter` | S3 锦标赛投票 + mustFix 修订单，`orchestrator.s3_tournament` |
| `n_s4_numeric_gate` | `numeric_gate` | S4 数值门禁，`gate/numeric_gate.py`（0 LLM） |
| `n_s5_assembly` | `writer_assembler` | S5 装配写作，`writing/assembly_rules.py` + `5writing` |
| `n_s5_visual` | `visual_officer` | S5 排版视觉官，`layout/layout_gate.py` + Qwen 视觉官 |
| `n_s5b_detect_*` | `detector_*` | S5b 四模型独立抽取，`orchestrator.s5b_detect`（作者回避） |
| `n_s5b_union` | `detection_aggregator` | S5b 并集 + 种子矛盾库回归 |
| `n_s6_repair` | `repair_engine` | S6 自动修复回路，`orchestrator.s6_repair_loop` + mustFix responses |
| `n_s7_regression_gate` | `regression_gate` | S7 产物分数回归门，`orchestrator.s7_regression_gate` + mustFix 核验 |
| `n_delivery` | `delivery_writer` | 最终交付与归档，`orchestrator.s6_deliver` + `6verity` |

## 模型角色绑定建议

本包把“四模型”拆成独立角色，方便在 Workbench 的本机绑定中逐角色映射到不同
harness/provider/model：

- `advisor_deepseek` / `reviewer_deepseek` / `detector_deepseek` → DeepSeek 家族
- `advisor_glm` / `reviewer_glm` / `detector_glm` → GLM 家族
- `advisor_kimi` / `reviewer_kimi` / `detector_kimi` → Kimi 家族
- `advisor_qwen` / `reviewer_qwen` / `detector_qwen` / `visual_officer` → Qwen 家族
- `owner_decision` 必须是**新开零上下文**实例（建议独立 DeepSeek 实例）
- `track_a_executor` / `track_b_executor` 建议绑定不同模型家族实现双轨迹独立
- `ingest_officer` / `fidelity_gate` / `numeric_gate` / `regression_gate` 是确定性门禁位（0 LLM）；生产环境应绑定本地脚本执行器或由 harness 执行仓库内 `pipeline/` 的确定性模块

离线演练时，Workbench 的 `demo` 模式会自动把所有角色映射到内置演练器；真实运行时请在绑定里逐角色指定 harness/provider/model，并勾选 `allow_unverified`（真实 harness 的 edit/readonly 尚未全部实测时）。

## 门禁与 mustFix 闭环

- **S3 修订单** `n_s3_vote_and_repair_order` 是 mustFix 闭环入口：其 JSON 输出 `repair_order` 必须包含非空 `mustFix`，每条带唯一 id / location / problem / requirement / severity。
- **S6 修复** `n_s6_repair` 通过 `responds_to: n_s3_vote_and_repair_order.repair_order` 逐条回应 `fixed|rejected`，rejected 必须附 reason 与 evidence。
- **S7 回归门** `n_s7_regression_gate` 通过 `gate.kind = mustfix` 与 `verifies` 逐条核验，并在产物校验前挂 mustFix 门禁。
- **确定性 fail-closed**：S-1、S2.5、S4、S7 的输出 JSON Schema 强制 `blocked=false / status=pass / passed=true / verdict=PASS`；一旦真实执行产出 fail，产物校验直接拦截阶段，不会静默放行。
- **只读快照**：所有 `readonly` 阶段由工头做阶段前后快照比对；`edit` 阶段开 worktree。

## 离线演练

在工作台里选中本工作流，点「运行」→ 运行方式选「离线演练（demo）」→「发起运行」→
「批准并运行」。内置演练器不调用任何模型，但会真实经过：
工头状态机 → 只读快照 → ACP → MCP `submit_artifact` → JSON Schema 校验 →
不可变产物 → mustFix 门禁 → S7 回归门 → 交付。

## 诚实边界

1. 本包复刻的是**工作流结构、角色分工、提示词、产物契约与门禁语义**；原仓库的确定性 Python 模块（`pipeline/ingest/`、`pipeline/gate/`、`pipeline/engine/` 等）没有被复制进本工作流包，也不会被 Workbench 自动执行。
2. 生产执行时，确定性门禁节点仍由所绑定的 harness/脚本执行；强烈建议把原仓库 `pipeline/` 放进项目目录并在提示词/绑定中调用，或者将本包与 Workbench 的命令/审批控制面结合。
3. 离线演练器的 JSON 输出由 schema 的 `x-cafe-demo` 扩展提供，用来穿过 schema 与 mustFix 门禁；它不代表真实数学建模结果，不可用于论文或竞赛提交。
4. Workbench 当前工头按拓扑序执行 `agent_stage`；“四模型并行”在 Workbench 中表现为四个独立角色节点与独立绑定，执行顺序可能按拓扑/资源调度而非严格墙钟并行。
