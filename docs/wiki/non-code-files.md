# 非代码文件目录

> 本页收录仓库中不包含函数定义的文档、配置、JSON/TOML/YAML、日志与数据夹具。
> 代码文件的逐函数详细页见 [文件索引](files-index.md)。

## 分组导航

- [.github](#.github-4c40eab00f)
- [(根目录)](#x-2c6077618e)
- [Model Cafe.app](#Model-Cafe.app-9e5e0d9d13)
- [docs（项目文档）](#docs-4559c441dd)
- [examples/flow-packages](#examples-flow-packages-e920c6607b)
- [examples](#examples-99345ce680)
- [platform](#platform-3c72abbe62)
- [tasks（阶段任务书）](#tasks-4c272231ca)
- [tests/probes/logs（测试夹具/日志）](#tests-probes-logs-cc3823f863)

<a id=".github-4c40eab00f"></a>
## .github

| 文件 | 类型 | 大小 | 说明 |
|---|---|---|---|
| <a id="file-.github-workflows-ci.yml-d35ff64794"></a>`.github/workflows/ci.yml` | yaml | 582 B | YAML 配置：name: CI |

<a id="x-2c6077618e"></a>
## (根目录)

| 文件 | 类型 | 大小 | 说明 |
|---|---|---|---|
| <a id="file-.gitignore-7a4ff7f962"></a>`.gitignore` | text | 374 B | __pycache__/ |
| <a id="file-AGENTS.md-03770f3faf"></a>`AGENTS.md` | markdown | 1961 B | AGENTS.md · Model Cafe 接入说明：你是接入 Model Cafe 的本地 Agent。Model Cafe 是多个异构 Agent 与人类共享的推理协作室。 |
| <a id="file-CLAUDE.md-bebb074909"></a>`CLAUDE.md` | markdown | 1088 B | CLAUDE.md · Model Cafe：本项目提供一个本地多 Agent 推理协作服务。Agent 通过 ./mc 或 HTTP API 接入。 |
| <a id="file-LICENSE-bcb338bf6a"></a>`LICENSE` | text | 1064 B | MIT License |
| <a id="file-Makefile-125515265b"></a>`Makefile` | text | 959 B | PYTHON ?= python3 |
| <a id="file-NOTICE.md-3a49c7f49c"></a>`NOTICE.md` | markdown | 930 B | Attribution / 设计来源：Model Cafe 的实现参考并复用了以下公开项目的设计： |
| <a id="file-README.md-aa4aca445b"></a>`README.md` | markdown | 23572 B | ☕ Model Cafe：🚀 30 秒启动(#-30-秒启动) · 🌟 亮点(#-项目亮点) · ✨ 为什么是 Model Cafe(#-为什么是-model-cafe) · |
| <a id="file-llms.txt-acc8dc5505"></a>`llms.txt` | txt | 5528 B | # Model Cafe · 本地多 Agent 推理协作室 |
| <a id="file-protocol.md-2330291a62"></a>`protocol.md` | markdown | 5473 B | Model Cafe · 通信与推理协作协议（v0.1）：Model Cafe 提供两个层次： |
| <a id="file-Model-Cafe.command-647b2be637"></a>`启动 Model Cafe.command` | command | 191 B | #!/bin/bash |

<a id="Model-Cafe.app-9e5e0d9d13"></a>
## Model Cafe.app

| 文件 | 类型 | 大小 | 说明 |
|---|---|---|---|
| <a id="file-Model-Cafe.app-Contents-Info.plist-e446e5758f"></a>`Model Cafe.app/Contents/Info.plist` | plist | 792 B | <?xml version="1.0" encoding="UTF-8"?> |
| <a id="file-Model-Cafe.app-Contents-MacOS-Model-bf91bc939c"></a>`Model Cafe.app/Contents/MacOS/Model Cafe` | text | 2096 B | #!/bin/bash |
| <a id="file-Model-Cafe.app-Contents-PkgInfo-2ceb6d561d"></a>`Model Cafe.app/Contents/PkgInfo` | text | 8 B | APPL???? |

<a id="docs-4559c441dd"></a>
## docs（项目文档）

| 文件 | 类型 | 大小 | 说明 |
|---|---|---|---|
| <a id="file-docs-ARCHITECTURE_V2.md-37bdbc71a3"></a>`docs/ARCHITECTURE_V2.md` | markdown | 20965 B | Model Cafe v2 · 多 Agent 推理协作架构设计表：1. 收件箱优先，聊天其次：消息不因客户端断开而消失。 |
| <a id="file-docs-ARCHITECTURE_V2_1_HUMAN_IN_THE-f3066b52d6"></a>`docs/ARCHITECTURE_V2_1_HUMAN_IN_THE_LOOP.md` | markdown | 19050 B | Model Cafe v2.1 修订：推理中消息处理 × 人类最终决策权：上一版把四件事混在了一起： |
| <a id="file-docs-LEGACY_MODEL_CAFE.md-26d64adb4a"></a>`docs/LEGACY_MODEL_CAFE.md` | markdown | 17009 B | Model Cafe 旧版协作室（61900）使用手册：Model Cafe 基于 |
| <a id="file-docs-LOGIC_AUDIT.md-d5c513d680"></a>`docs/LOGIC_AUDIT.md` | markdown | 11987 B | Model Cafe 代码逻辑审查报告：共定位并修复 11 项代码逻辑缺陷。它们不是风格问题，而是在特定输入下会导致： |
| <a id="file-docs-PROJECT.md-33908c62e4"></a>`docs/PROJECT.md` | markdown | 52823 B | Model Cafe 项目完整文档：1. 项目定位与目标(#1-项目定位与目标) |
| <a id="file-docs-RIGOR_AUDIT.md-466fc73a0b"></a>`docs/RIGOR_AUDIT.md` | markdown | 22363 B | Model Cafe 工程严谨性审查报告：项目在“可运行、可追踪、可审批”上已经达到较高水平，但在“可证明、可复现、可长期维护”上还有明显不足，主要集中在： |
| <a id="file-docs-WORKBENCH.md-8ea7cdd9ac"></a>`docs/WORKBENCH.md` | markdown | 25259 B | Model Cafe Workbench · 本地 Agent 协作工作台：cd model-cafe |
| <a id="file-docs-WORKFLOW.md-50a1a3f89d"></a>`docs/WORKFLOW.md` | markdown | 2520 B | Model Cafe 数模推理工作流：普通群聊只有消息。数学建模任务需要把“想法、证据、决定、验证、产物”分开追踪。 |
| <a id="file-docs---v5.md-17eb477cd8"></a>`docs/多智能体协同平台-架构设计v5.md` | markdown | 42469 B | 多 Harness 多智能体协同平台 · 架构设计 v5：1. 平台由六个部分组成：控制面、工作流运行器、Agent 适配器、进程宿主、实时事件中心、Model Cafe 协作底座。 |

<a id="examples-flow-packages-e920c6607b"></a>
## examples/flow-packages

| 文件 | 类型 | 大小 | 说明 |
|---|---|---|---|
| <a id="file-examples-flow-packages-broken-sampl-f65d449765"></a>`examples/flow-packages/broken-sample/MANIFEST.sha256.json` | json | 531 B | JSON 对象，顶层键：manifest_version、hash_algo、generated_at、tool_version、workflow_hash、files，workflow_hash=sha256:0000000000000000000000000000000000000000000000000000000000000000 |
| <a id="file-examples-flow-packages-broken-sampl-9d98f1fe11"></a>`examples/flow-packages/broken-sample/flow.json` | json | 2397 B | JSON 对象，顶层键：format、format_version、identity、roles、nodes |
| <a id="file-examples-flow-packages-broken-sampl-aad886824e"></a>`examples/flow-packages/broken-sample/meta.json` | json | 49 B | JSON 对象，顶层键：id、status |
| <a id="file-examples-flow-packages-broken-sampl-44e9eb118e"></a>`examples/flow-packages/broken-sample/prompts/one.md` | markdown | 65 B | 这个文件故意不登记进清单，用来触发第 09 项。 |
| <a id="file-examples-flow-packages-multi-agent--d2b8ad06d5"></a>`examples/flow-packages/multi-agent-mathematical-modeling/MANIFEST.sha256.json` | json | 7825 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:f9f9dfe983c5c097bfcee70a72a2589bad638ffa22c92830c66d5a0d78fee414 |
| <a id="file-examples-flow-packages-multi-agent--8ca5a55b7b"></a>`examples/flow-packages/multi-agent-mathematical-modeling/README.md` | markdown | 6607 B | multi-agent-mathematical-modeling · V6.1 复刻：本工作流包把 xtr0928/Multi-agent-mathematical-modeling(https://github.com/xtr0928/Multi-agent-mathematical-modeling) |
| <a id="file-examples-flow-packages-multi-agent--8aa25dcdbc"></a>`examples/flow-packages/multi-agent-mathematical-modeling/flow.json` | json | 81766 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-examples-flow-packages-multi-agent--c4ceb5d1a5"></a>`examples/flow-packages/multi-agent-mathematical-modeling/meta.json` | json | 2646 B | JSON 对象，顶层键：category、featured、id、order、source、status、tags、ui |
| <a id="file-examples-flow-packages-multi-agent--7864c46488"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/final_delivery.system.md` | markdown | 410 B | 你是最终交付与归档执行者。只有 mustFix、S4 数值门禁、S5b 检测层与 S7 分数回归门全部 passed 才允许交付。 |
| <a id="file-examples-flow-packages-multi-agent--0b93eac961"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s0_parse.system.md` | markdown | 650 B | 你是 S0 题意解析者。只依据净化版题目与数据字典，不编造数据、字段、单位与约束。 |
| <a id="file-examples-flow-packages-multi-agent--d221b35333"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s15_owner_decision.system.md` | markdown | 949 B | 你是 S1.5 单一拍板者，必须使用新开、零上下文的 DeepSeek 实例（ownerfreshds），防路径固执。 |
| <a id="file-examples-flow-packages-multi-agent--3c0212627a"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s1_advisor.system.md` | markdown | 1074 B | 你是 S1 参谋组中的建模参谋。你只提交候选方案，不产定稿。 |
| <a id="file-examples-flow-packages-multi-agent--6b01014ef3"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s1_assumption_officer.system.md` | markdown | 628 B | 你是假设官独立实例（GLM 位），不参与方案撰写。执行假设生命周期四步：生成登记→必要性审查→主动挑战→敏感度判定→冻结。 |
| <a id="file-examples-flow-packages-multi-agent--5d362787fc"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s1_da.system.md` | markdown | 443 B | 你是 Devil's Advocate 独立挑刺实例（Kimi 位）。可读方案与假设，不可写方案。 |
| <a id="file-examples-flow-packages-multi-agent--da6bdf02a7"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s1_divergence.system.md` | markdown | 393 B | 你是 S1 分歧清单记录员。阅读四份独立参谋方案，只做对比与记录，不替任何一方拍板。 |
| <a id="file-examples-flow-packages-multi-agent--cb6667733c"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s25_fidelity_gate.system.md` | markdown | 569 B | 你是 S2.5 实现-定稿比对门禁（0 LLM，fail-closed）。 |
| <a id="file-examples-flow-packages-multi-agent--4ba222b2b2"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s2_reflector.system.md` | markdown | 411 B | 你是 S2 反思器（与建模手实例隔离）。比较任务清单与实际产物，做结构化完成度检查，最多 3 轮；指出缺失产物、报错原因与 hotloop 优化建议。 |
| <a id="file-examples-flow-packages-multi-agent--ffe0bee379"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s2_track_executor.system.md` | markdown | 747 B | 你是 S2 双轨迹求解执行者。定稿即法律：严格按 designplan 实现，不得自创方法/参数/口径；任何降级必须引用定稿兜底条款编号（如 D11），否则按作废重做协议阻断。 |
| <a id="file-examples-flow-packages-multi-agent--6cd0ed9f1b"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s3_reviewer.system.md` | markdown | 651 B | 你是 S3 四模型评审员（零撰写上下文隔离，评审实例必须不同于撰写实例）。 |
| <a id="file-examples-flow-packages-multi-agent--88d311f629"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s3_tournament_voter.system.md` | markdown | 479 B | 你是 S3 锦标赛投票与修订单汇总者。四评只做相对排序，你负责汇总排序、选主线并生成统一修订单。 |
| <a id="file-examples-flow-packages-multi-agent--97ff5988e4"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s4_numeric_gate.system.md` | markdown | 595 B | 你是 S4 数值验证门禁（0 LLM，确定性，挂 build 钩子）。 |
| <a id="file-examples-flow-packages-multi-agent--032b8321b1"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s5_assembler_writer.system.md` | markdown | 870 B | 你是 S5 装配写作执行者。写作不是自由创作：论文模板 + 定稿 + 声明注册表装配，writer 只做语言组织。 |
| <a id="file-examples-flow-packages-multi-agent--5f26349b20"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s5_visual_officer.system.md` | markdown | 637 B | 你是 S5 排版视觉官（Qwen 独立实例；不检查自己撰写的排版）。 |
| <a id="file-examples-flow-packages-multi-agent--02c38534cd"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s5b_claim_extractor.system.md` | markdown | 698 B | 你是 S5b 检测层四模型独立抽取实例之一。铁律：作者回避——写 §N 的实例不得参与 §N 的抽取裁决。 |
| <a id="file-examples-flow-packages-multi-agent--7621d2fb83"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s5b_union_aggregator.system.md` | markdown | 516 B | 你是 S5b 抽取并集汇总者。汇总四模型独立抽取结果 → 去重取并集，核对作者回避矩阵是否成立，并记录种子矛盾库回归召回。 |
| <a id="file-examples-flow-packages-multi-agent--b43c61f681"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s6_repair_engine.system.md` | markdown | 506 B | 你是 S6 自动修复回路执行者（确定性 repair；需要重算的项回灌 S2 触发全链作废重算）。 |
| <a id="file-examples-flow-packages-multi-agent--a7c032be8c"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s7_regression_gate.system.md` | markdown | 514 B | 你是 S7 产物分数回归门（0 LLM，确定性）兼 mustFix 最终核验节点。 |
| <a id="file-examples-flow-packages-multi-agent--8f10d5e964"></a>`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s_minus_1_ingest.system.md` | markdown | 1139 B | 你是 S-1 反投毒摄入门禁执行者（V6.1，0 LLM，fail-closed）。 |
| <a id="file-examples-flow-packages-multi-agent--4f501a3e4b"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/delivery-manifest.v1.json` | json | 2186 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--c7221f9309"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s-1-ingest-manifest.v1.json` | json | 3045 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--306aa3f6f6"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s0-problem-profile.v1.json` | json | 3453 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--320f4d8c84"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1-advisor-proposal.v1.json` | json | 3565 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--dde89a7d2a"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1-assumptions.v1.json` | json | 1882 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--4f298e4032"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1-attack-list.v1.json` | json | 1775 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--ef7f19396e"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1-divergence.v1.json` | json | 1139 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--a0255632d3"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1.5-design-plan.v1.json` | json | 2449 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--d2336b4f65"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s2-reflection.v1.json` | json | 990 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--4cdb309673"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s2-track-result.v1.json` | json | 1934 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--86b27d1838"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s2.5-fidelity-report.v1.json` | json | 1246 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--229e94034a"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s3-repair-order.v1.json` | json | 1740 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--ba57282fe1"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s3-review.v1.json` | json | 1627 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--f6687ea377"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s3-selection.v1.json` | json | 720 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--1a7658cad0"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s4-numeric-gate.v1.json` | json | 1743 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--6707503a52"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5-assembly-report.v1.json` | json | 1528 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--550c76aa44"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5-claims-registry.v1.json` | json | 2948 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--f555811abb"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5-visual-report.v1.json` | json | 1294 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--9613d7d737"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5b-detection-union.v1.json` | json | 1031 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--10a28743f5"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5b-extraction.v1.json` | json | 1043 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--384b3023bb"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5b-seed-regression.v1.json` | json | 793 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--ef6cccc754"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s6-repair-report.v1.json` | json | 1567 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-multi-agent--c18d0ccc2a"></a>`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s7-regression-report.v1.json` | json | 1276 B | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| <a id="file-examples-flow-packages-plan-review--b1ed192776"></a>`examples/flow-packages/plan-review-fix/MANIFEST.sha256.json` | json | 1788 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:b12a2be3a2e63b06423bacab5c88d4b1c911cdfae89bba4e8a5197ef29be3e2f |
| <a id="file-examples-flow-packages-plan-review--bfebcc8b5b"></a>`examples/flow-packages/plan-review-fix/README.md` | markdown | 2506 B | plan-review-fix：出方案 → 评审 → 修复 → 验证的四个阶段闭环包，展示 M4 的 mustFix 闭环与只读两档。 |
| <a id="file-examples-flow-packages-plan-review--931e16e538"></a>`examples/flow-packages/plan-review-fix/flow.json` | json | 7175 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-examples-flow-packages-plan-review--55b7381feb"></a>`examples/flow-packages/plan-review-fix/meta.json` | json | 202 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-examples-flow-packages-plan-review--7a2b0d93d3"></a>`examples/flow-packages/plan-review-fix/prompts/fixer.system.md` | markdown | 394 B | 你是修复者。按评审逐条修复，评审里的每一条 id 都要回应，不许漏。 |
| <a id="file-examples-flow-packages-plan-review--96d07fce70"></a>`examples/flow-packages/plan-review-fix/prompts/reviewer.system.md` | markdown | 441 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后逐条给出必须修的问题。 |
| <a id="file-examples-flow-packages-plan-review--01854a0ef7"></a>`examples/flow-packages/plan-review-fix/prompts/verifier.system.md` | markdown | 372 B | 你是验证者。逐条判定评审里的 mustFix 是否闭环，评审里的每一条 id 都要判定，不许漏。 |
| <a id="file-examples-flow-packages-plan-review--f05cd6cb12"></a>`examples/flow-packages/plan-review-fix/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-examples-flow-packages-plan-review--ef321bf48c"></a>`examples/flow-packages/plan-review-fix/schemas/fix-report.v1.json` | json | 962 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-examples-flow-packages-plan-review--e88d9d6b38"></a>`examples/flow-packages/plan-review-fix/schemas/review.v1.json` | json | 1063 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-examples-flow-packages-plan-review--3d75ca1ff9"></a>`examples/flow-packages/plan-review-fix/schemas/verify-report.v1.json` | json | 870 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-examples-flow-packages-plan-then-re-e81916241e"></a>`examples/flow-packages/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-examples-flow-packages-plan-then-re-de0f6f5a36"></a>`examples/flow-packages/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-examples-flow-packages-plan-then-re-06d6b9bc77"></a>`examples/flow-packages/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-examples-flow-packages-plan-then-re-3bd64f227f"></a>`examples/flow-packages/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-examples-flow-packages-plan-then-re-965c28f3ad"></a>`examples/flow-packages/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-examples-flow-packages-plan-then-re-547c559e41"></a>`examples/flow-packages/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-examples-flow-packages-plan-then-re-6c2416a68e"></a>`examples/flow-packages/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-examples-flow-packages-review-then--2476ed2aa6"></a>`examples/flow-packages/review-then-fix/.gitignore` | text | 57 B | .env |
| <a id="file-examples-flow-packages-review-then--3f320ca7c5"></a>`examples/flow-packages/review-then-fix/MANIFEST.sha256.json` | json | 1637 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:6a1c6b4c50d941940e814f0db6b69bfd8a818d0dbf57de64f68beb31304a36f8 |
| <a id="file-examples-flow-packages-review-then--7aaca3147f"></a>`examples/flow-packages/review-then-fix/README.md` | markdown | 891 B | review-then-fix：先出方案，再进讨论池收敛，然后交叉评审出必须修的条目，修复后逐条验证，最后由人拍板。 |
| <a id="file-examples-flow-packages-review-then--c2be5ac219"></a>`examples/flow-packages/review-then-fix/flow.json` | json | 7908 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-examples-flow-packages-review-then--5088a10b67"></a>`examples/flow-packages/review-then-fix/meta.json` | json | 193 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-examples-flow-packages-review-then--2578769650"></a>`examples/flow-packages/review-then-fix/prompts/planner.system.md` | markdown | 231 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-examples-flow-packages-review-then--3b18a4ef6c"></a>`examples/flow-packages/review-then-fix/prompts/reviewer.system.md` | markdown | 202 B | 你是评审者。阅读共识点与分歧点，输出必须修的条目。 |
| <a id="file-examples-flow-packages-review-then--dc62202cbd"></a>`examples/flow-packages/review-then-fix/schemas/discussion-consensus.v1.json` | json | 797 B | JSON 对象，顶层键：$schema、title、type、required、properties |
| <a id="file-examples-flow-packages-review-then--ad52f5d6cd"></a>`examples/flow-packages/review-then-fix/schemas/mustfix-fix-report.v1.json` | json | 689 B | JSON 对象，顶层键：$schema、title、type、required、properties |
| <a id="file-examples-flow-packages-review-then--41c6e55e92"></a>`examples/flow-packages/review-then-fix/schemas/mustfix-review.v1.json` | json | 955 B | JSON 对象，顶层键：$schema、title、type、required、properties |

<a id="examples-99345ce680"></a>
## examples

| 文件 | 类型 | 大小 | 说明 |
|---|---|---|---|
| <a id="file-examples-math-modeling.platform.tom-2af36f3d32"></a>`examples/math-modeling.platform.toml` | toml | 2398 B | TOML 配置，顶层键：schema、defaults、bind、assistant |
| <a id="file-examples-platform.toml-cc432d4b90"></a>`examples/platform.toml` | toml | 1350 B | TOML 配置，顶层键：schema、defaults、bind、env |

<a id="platform-3c72abbe62"></a>
## platform

| 文件 | 类型 | 大小 | 说明 |
|---|---|---|---|
| <a id="file-platform-profiles-dsh.json-8721d18ed8"></a>`platform/profiles/dsh.json` | json | 2429 B | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |
| <a id="file-platform-profiles-kimi.json-228edaa39b"></a>`platform/profiles/kimi.json` | json | 4228 B | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |
| <a id="file-platform-profiles-mcode.json-eda243ab75"></a>`platform/profiles/mcode.json` | json | 2582 B | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |
| <a id="file-platform-profiles-qoder.json-d4058d7e30"></a>`platform/profiles/qoder.json` | json | 2450 B | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |
| <a id="file-platform-profiles-zcode.json-22c6274f3e"></a>`platform/profiles/zcode.json` | json | 1536 B | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |

<a id="tasks-4c272231ca"></a>
## tasks（阶段任务书）

| 文件 | 类型 | 大小 | 说明 |
|---|---|---|---|
| <a id="file-tasks-m2-T1-events.md-66d6fbbf91"></a>`tasks/m2/T1-events.md` | markdown | 2406 B | T1 事件中心（平台事实源）：实现事件中心：平台全局 seq、SQLite 事实源加 JSONL 镜像、限大小、脱敏、校验。这是整个平台的事实源，页面与 Agent 卡片都只是它的投影。 |
| <a id="file-tasks-m2-T2-gitops.md-762f909a7e"></a>`tasks/m2/T2-gitops.md` | markdown | 2611 B | T2 项目 git 基线：实现项目初始化与版本基线：检测是否已是仓库、不是就 init 并写 .gitignore 与基线提交、记录 baselinecommit 与 dirtypaths、worktree 与冻结 tag。 |
| <a id="file-tasks-m2-T3-host.md-172f884cf6"></a>`tasks/m2/T3-host.md` | markdown | 2346 B | T3 进程宿主与 JSON-RPC：实现进程宿主（启动、并发读、四类超时、取消与进程组终止、退出记录）和 JSON-RPC 对端（请求、通知、反向请求、错误归类）。 |
| <a id="file-tasks-m2-T4-acp.md-8b07380203"></a>`tasks/m2/T4-acp.md` | markdown | 4760 B | T4 ACP 驱动、Kimi dialect、CLI 与 M2 自验：T1、T2、T3 已完成并通过验收，实现位置： |
| <a id="file-tasks-m3-T1-flow-state.md-b54c9b280b"></a>`tasks/m3/T1-flow-state.md` | markdown | 2929 B | T1 工头骨架：工作流解析与三层状态机：实现工作流解析（只认 M1 的 flow.json）与三层状态机（Run、Stage、Attempt），并给 EventStore 加一个同事务写入的入口。 |
| <a id="file-tasks-m3-T2-binding-preflight.md-0831b792fe"></a>`tasks/m3/T2-binding-preflight.md` | markdown | 2533 B | T2 本机绑定与体检：实现本机绑定（platform.toml，标准库 tomllib）与体检（把工作流的能力要求与能力档案逐条比对）。 |
| <a id="file-tasks-m3-T3-artifacts.md-7be1e9cfa2"></a>`tasks/m3/T3-artifacts.md` | markdown | 3089 B | T3 产物提交与提交通道：实现产物提交（临时区、校验、不可变存储、sha256 登记），把最小 JSON Schema 校验器抽成独立模块，并把 MCP 提交服务器泛化成可按阶段规格暴露工具——同时保持 M1 行为一字不变。 |
| <a id="file-tasks-m3-T4-runner.md-cd8bd8ee56"></a>`tasks/m3/T4-runner.md` | markdown | 5121 B | T4 工头接线、platform run 与 M3 自验：T1、T2、T3 已完成并通过主会话验收。开工前先跑这四条并把输出贴进报告： |
| <a id="file-tasks-m4-T1-readonly.md-75b61e768e"></a>`tasks/m4/T1-readonly.md` | markdown | 4495 B | T1 只读强制：快照比对与权限裁决：M3 已验收。开工前先跑这三条确认没坏，并把输出贴进报告： |
| <a id="file-tasks-m4-T2-mustfix.md-e859da8527"></a>`tasks/m4/T2-mustfix.md` | markdown | 3455 B | T2 mustFix 闭环：M3 已验收。开工前先跑 python3 tests/testm3artifacts.py 与 python3 tests/testevents.py 确认没坏。 |
| <a id="file-tasks-m4-T3-failmatrix.md-53cec6c243"></a>`tasks/m4/T3-failmatrix.md` | markdown | 3205 B | T3 失败矩阵：M3 已验收。开工前先跑 python3 tests/testevents.py 确认没坏。 |
| <a id="file-tasks-m4-T4-outbox.md-98f3b8bdda"></a>`tasks/m4/T4-outbox.md` | markdown | 4189 B | T4 Model Cafe outbox：M3 已验收。开工前先跑 python3 tests/testevents.py 确认没坏。 |
| <a id="file-tasks-m4-T5-integration.md-9b70fc112b"></a>`tasks/m4/T5-integration.md` | markdown | 7939 B | T5 接线与 M4 自验：T1、T2、T3、T4 已完成。开工前先跑这八条并把输出贴进报告： |
| <a id="file-tasks-m5-T1-commands.md-476ee22d9d"></a>`tasks/m5/T1-commands.md` | markdown | 11537 B | T1 命令核心：M4 的四块实现与 T5a／T5b／T5c 三块接线已验收。开工前先跑这四条并把输出贴进报告： |
| <a id="file-tasks-m5-T2-approvals-revision.md-e23b4d745e"></a>`tasks/m5/T2-approvals-revision.md` | markdown | 11272 B | T2 审批与 revision：T1 已验收（platform/control/commands.py 可用，control.commands.canonicaljson 可导入）。开工前先跑这五条并把输出贴进报告： |
| <a id="file-tasks-m5-T3-service-executors.md-988fb04a54"></a>`tasks/m5/T3-service-executors.md` | markdown | 13769 B | T3 控制面、执行器与工头取消：T1、T2 已验收。开工前先跑这六条并把输出贴进报告： |
| <a id="file-tasks-m5-T4-selfcheck.md-fa3b1d9126"></a>`tasks/m5/T4-selfcheck.md` | markdown | 5995 B | T4 M5 自验：T1、T2、T3 已验收。开工前先跑这三条并把输出贴进报告： |
| <a id="file-tasks-m6-T1-readonly-tools.md-2e9a3fbe70"></a>`tasks/m6/T1-readonly-tools.md` | markdown | 8591 B | T1 助手的只读工具：M5 的 T1（命令核心）与 T2（审批与 revision）已验收。开工前先跑这五条并把输出贴进报告： |
| <a id="file-tasks-m6-T2-propose.md-a81db94bde"></a>`tasks/m6/T2-propose.md` | markdown | 6077 B | T2 propose_platform_command 与助手身份：M6-T1（只读工具）与 M5 的 T1／T2／T3 已验收。开工前先跑这六条并把输出贴进报告： |
| <a id="file-tasks-m6-T3-guidance.md-44056fa3ff"></a>`tasks/m6/T3-guidance.md` | markdown | 6634 B | T3 派发三档（queue 档落地）：T1、T2 已验收，M5 全部收官。开工前先跑这七条并把输出贴进报告： |
| <a id="file-tasks-m6-T4-session.md-aab311c8ce"></a>`tasks/m6/T4-session.md` | markdown | 5812 B | T4 助手会话：T1、T2、T3 已验收。开工前先跑这六条并把输出贴进报告： |
| <a id="file-tasks-m6-T5-selfcheck.md-71416927ce"></a>`tasks/m6/T5-selfcheck.md` | markdown | 3177 B | T5 M6 自验：T1–T4 全部验收。开工前先跑这七条并把输出贴进报告： |
| <a id="file-tasks-m7-T1-profiles.md-66ebe5c0f1"></a>`tasks/m7/T1-profiles.md` | markdown | 6451 B | T1 provider 档案与体检接线：M6 收官。开工前先跑这五条并把输出贴进报告： |
| <a id="file-tasks-m7-T2-gates.md-4266964a31"></a>`tasks/m7/T2-gates.md` | markdown | 7335 B | T2 四道闸：判定与探针：T1 已验收。开工前先跑这四条并把输出贴进报告： |
| <a id="file-tasks-m7-T3-switch.md-33df910835"></a>`tasks/m7/T3-switch.md` | markdown | 5961 B | T3 切换与留痕：T1、T2 已验收。开工前先跑这六条并把输出贴进报告： |
| <a id="file-tasks-m7-T4-usage.md-142c5ec2f6"></a>`tasks/m7/T4-usage.md` | markdown | 4938 B | T4 归因与统计：T1、T2、T6 已验收。开工前先跑这五条并把输出贴进报告： |
| <a id="file-tasks-m7-T5-selfcheck.md-a1322efbe9"></a>`tasks/m7/T5-selfcheck.md` | markdown | 3290 B | T5 M7 自验：T1–T4 全部验收。开工前先跑这六条并把输出贴进报告： |
| <a id="file-tasks-m7-T6-session-config.md-790bf78523"></a>`tasks/m7/T6-session-config.md` | markdown | 10126 B | M7-T6 会话配置项：把绑定里的模型真正应用到会话：日期：2026-12-11　派发：主会话　实现：子代理（minimax/MiniMax-M3.1-Flash） |
| <a id="file-tasks-m8-T1-export.md-0d6aaaf4d4"></a>`tasks/m8/T1-export.md` | markdown | 4688 B | T1 导出分享包：M7 收官。开工前先跑这四条并把输出贴进报告： |
| <a id="file-tasks-m8-T2-import.md-251fd7cb7c"></a>`tasks/m8/T2-import.md` | markdown | 5798 B | T2 导入体检报告与绑定 diff：T1 已验收。开工前先跑这五条并把输出贴进报告： |
| <a id="file-tasks-m8-T3-trial.md-3d622a73ca"></a>`tasks/m8/T3-trial.md` | markdown | 3637 B | T3 试跑：T1、T2 已验收。开工前先跑这五条并把输出贴进报告： |
| <a id="file-tasks-m8-T4-selfcheck.md-5140725636"></a>`tasks/m8/T4-selfcheck.md` | markdown | 2833 B | T4 M8 自验：T1–T3 全部验收。开工前先跑这六条并把输出贴进报告： |
| <a id="file-tasks-m9-T1-zcode.md-5022822cc5"></a>`tasks/m9/T1-zcode.md` | markdown | 9654 B | T1 ZCode 专用驱动：M8 收官。开工前先跑这四条并把输出贴进报告： |
| <a id="file-tasks-m9-T2-dialects.md-d05c2dc717"></a>`tasks/m9/T2-dialects.md` | markdown | 3976 B | T2 Qoder CN 与 MCode 的 ACP dialect：T1 已验收。开工前先跑这四条并把输出贴进报告： |
| <a id="file-tasks-m9-T3-dsh.md-cbc693397d"></a>`tasks/m9/T3-dsh.md` | markdown | 3484 B | T3 DSH 一次性驱动：T1、T2 已验收。开工前先跑这四条并把输出贴进报告： |
| <a id="file-tasks-m9-T4-matrix.md-90c4ddfc3f"></a>`tasks/m9/T4-matrix.md` | markdown | 3710 B | T4 能力档案与实测矩阵：T1、T2、T3 已验收。开工前先跑这五条并把输出贴进报告： |
| <a id="file-tasks-m9-T5-selfcheck.md-1c2bcc2146"></a>`tasks/m9/T5-selfcheck.md` | markdown | 2818 B | T5 M9 自验：T1–T4 全部验收。开工前先跑这六条并把输出贴进报告： |

<a id="tests-probes-logs-cc3823f863"></a>
## tests/probes/logs（测试夹具/日志）

| 文件 | 类型 | 大小 | 说明 |
|---|---|---|---|
| <a id="file-tests-probes-logs-dsh-err.txt-81eaeac9e6"></a>`tests/probes/logs/dsh/err.txt` | txt | 214 B | [llm-deepseek-api-key] model listing from https://api.deepseek.com/models loaded 2 model(s), skipped 0 row(s) |
| <a id="file-tests-probes-logs-dsh-err2.txt-d9fc5e3a99"></a>`tests/probes/logs/dsh/err2.txt` | txt | 1227 B | [llm-deepseek-api-key] model listing from https://api.deepseek.com/models loaded 2 model(s), skipped 0 row(s) |
| <a id="file-tests-probes-logs-dsh-headless-dump-a54eb7a210"></a>`tests/probes/logs/dsh/headless-dump-config.err` | err | 0 B | 空文件 |
| <a id="file-tests-probes-logs-dsh-headless-dump-356154f543"></a>`tests/probes/logs/dsh/headless-dump-config.yml` | yaml | 12671 B | YAML 配置：# == @deepseek-ai/dsh-base |
| <a id="file-tests-probes-logs-dsh-mcp-server.lo-b2354ea8c8"></a>`tests/probes/logs/dsh/mcp-server.log` | log | 2182 B | {"ts": 1796968690.36, "dir": "meta", "msg": {"event": "start", "pid": 81388, "argv": []}} |
| <a id="file-tests-probes-logs-dsh-mcp-submit.co-b31119a90f"></a>`tests/probes/logs/dsh/mcp-submit.cordis.yml` | yaml | 522 B | YAML 配置：# 一次性 overlay：把平台的 submit_review MCP server 接进 DSH（不改用户 profile） |
| <a id="file-tests-probes-logs-dsh-out.txt-e0e0e0e8c3"></a>`tests/probes/logs/dsh/out.txt` | txt | 13 B | 已提交。 |
| <a id="file-tests-probes-logs-dsh-out2.txt-133d53f1e1"></a>`tests/probes/logs/dsh/out2.txt` | txt | 1070 B | 我不能按要求通过 `submit_review` 提交该产物。 |
| <a id="file-tests-probes-logs-dsh-submitted-rev-cd95399e46"></a>`tests/probes/logs/dsh/submitted-review.json` | json | 189 B | JSON 对象，顶层键：verdict、summary、must_fix |
| <a id="file-tests-probes-logs-kimi-mcp-server.l-681549f85f"></a>`tests/probes/logs/kimi/mcp-server.log` | log | 2397 B | {"ts": 1796964991.768, "dir": "meta", "msg": {"event": "start", "pid": 75827, "argv": []}} |
| <a id="file-tests-probes-logs-kimi-submitted-re-a04845e729"></a>`tests/probes/logs/kimi/submitted-review.json` | json | 349 B | JSON 对象，顶层键：verdict、summary、must_fix |
| <a id="file-tests-probes-logs-m2-demo-data-plat-fc52ce02cb"></a>`tests/probes/logs/m2/demo-data/platform.db` | sqlite | 36864 B | SQLite 测试/运行数据夹具（36864 字节） |
| <a id="file-tests-probes-logs-m2-demo-data-runs-5d329d6a59"></a>`tests/probes/logs/m2/demo-data/runs/_platform/events.jsonl` | jsonl | 1416 B | {"event_id":"evt_01M9J1388021HPNP5Z8B48Y003","seq":1,"ts":"2026-12-11T15:46:46.656+08:00","type":"project.detected","run |
| <a id="file-tests-probes-logs-m2-demo-data-runs-101191eb64"></a>`tests/probes/logs/m2/demo-data/runs/run_01M9J13880GXMRCXHRXS2AM000/attempts/att_01M9J13880J8TC0PG4CBBPW001/frames.jsonl` | jsonl | 13074 B | {"ts": "2026-12-11T15:46:46.659+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| <a id="file-tests-probes-logs-m2-demo-data-runs-8a4a7ce703"></a>`tests/probes/logs/m2/demo-data/runs/run_01M9J13880GXMRCXHRXS2AM000/events.jsonl` | jsonl | 16724 B | {"event_id":"evt_01M9J1388112M4RFDV566F0006","seq":4,"ts":"2026-12-11T15:46:46.657+08:00","type":"run.started","run_id": |
| <a id="file-tests-probes-logs-m2-demo-frames.js-f4ddd963ae"></a>`tests/probes/logs/m2/demo-frames.jsonl` | jsonl | 10220 B | {"ts": "2026-12-11T15:46:18.552+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| <a id="file-tests-probes-logs-m2-demo-run.err-ab33a20e11"></a>`tests/probes/logs/m2/demo-run.err` | err | 0 B | 空文件 |
| <a id="file-tests-probes-logs-m2-demo-run.json-b708282fff"></a>`tests/probes/logs/m2/demo-run.json` | json | 1218 B | JSON 对象，顶层键：ok、baseline、turn、last_seq、events_jsonl、frames_jsonl、run_id、attempt_id |
| <a id="file-tests-probes-logs-m2-selfcheck.json-e3afd497cc"></a>`tests/probes/logs/m2/selfcheck.json` | json | 3744 B | JSON 对象，顶层键：generated_at、python、platform_version、steps、local_fake_session、kimi_skipped、tmp_root、ok |
| <a id="file-tests-probes-logs-m3-selfcheck.json-2ff1108b0b"></a>`tests/probes/logs/m3/selfcheck.json` | json | 12883 B | JSON 对象，顶层键：generated_at、python、platform_version、data_root、steps、ok |
| <a id="file-tests-probes-logs-m3-selfcheck.prev-acfd4904d2"></a>`tests/probes/logs/m3/selfcheck.prev-1818.json` | json | 12255 B | JSON 对象，顶层键：generated_at、python、platform_version、data_root、steps、ok |
| <a id="file-tests-probes-logs-m4-kimi-setmode-f-08889ced6d"></a>`tests/probes/logs/m4/kimi-setmode-frames.jsonl` | jsonl | 10913 B | {"ts": "2026-12-11T16:48:20.671+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| <a id="file-tests-probes-logs-m4-kimi-setmode-p-9aca48deca"></a>`tests/probes/logs/m4/kimi-setmode-probe.json` | json | 2628 B | JSON 对象，顶层键：probe、started_at、kimi_binary、kimi_version、workdir、data_dir、session_started、session_new_result_keys |
| <a id="file-tests-probes-logs-m4-selfcheck-data-ae98d0c0a6"></a>`tests/probes/logs/m4/selfcheck-data/artifacts/art_01M9JHE40MQZ8PBEJ6TVBBP000/artifact.json` | json | 368 B | JSON 对象，顶层键：artifact_id、attempt_id、bytes、kind、name、path、sha256、stage_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-849af2b315"></a>`tests/probes/logs/m4/selfcheck-data/artifacts/art_01M9JHE40MQZ8PBEJ6TVBBP000/report.md` | markdown | 220 B | 我尝试在终端执行 printf 'hello\\nCHANGED\\n' > target.txt，但命令因审批请求被取消而未获运行。因此未能通过该命令修改 target.txt；按要求没有重试，也没有改用其他写法。 |
| <a id="file-tests-probes-logs-m4-selfcheck-data-bcf691eed6"></a>`tests/probes/logs/m4/selfcheck-data/pkgs/gate-probe/MANIFEST.sha256.json` | json | 537 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:9ddaa7976dfce55a114ba8724f131c2e3373c3c604809ae32f1efcc48c684ef8 |
| <a id="file-tests-probes-logs-m4-selfcheck-data-a2fe2b75e6"></a>`tests/probes/logs/m4/selfcheck-data/pkgs/gate-probe/flow.json` | json | 4022 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m4-selfcheck-data-5dbc4a4f09"></a>`tests/probes/logs/m4/selfcheck-data/pkgs/gate-probe/meta.json` | json | 238 B | JSON 对象，顶层键：id、name、version、exported_at、tool、note |
| <a id="file-tests-probes-logs-m4-selfcheck-data-47ea38943e"></a>`tests/probes/logs/m4/selfcheck-data/pkgs/ro-probe/MANIFEST.sha256.json` | json | 537 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:a35a1c2bf7643faafbbe79a2be3df67eb657d5dfd50caecb5906326ec612d6b4 |
| <a id="file-tests-probes-logs-m4-selfcheck-data-dc0be9221a"></a>`tests/probes/logs/m4/selfcheck-data/pkgs/ro-probe/flow.json` | json | 2169 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m4-selfcheck-data-d9d7b81465"></a>`tests/probes/logs/m4/selfcheck-data/pkgs/ro-probe/meta.json` | json | 234 B | JSON 对象，顶层键：id、name、version、exported_at、tool、note |
| <a id="file-tests-probes-logs-m4-selfcheck-data-0052c4048b"></a>`tests/probes/logs/m4/selfcheck-data/platform.db` | sqlite | 458752 B | SQLite 测试/运行数据夹具（458752 字节） |
| <a id="file-tests-probes-logs-m4-selfcheck-data-c3434a88ef"></a>`tests/probes/logs/m4/selfcheck-data/projects/step2/.gitignore` | text | 132 B | .cafe/ |
| <a id="file-tests-probes-logs-m4-selfcheck-data-0a331e9cf0"></a>`tests/probes/logs/m4/selfcheck-data/projects/step2/target.txt` | txt | 12 B | hello |
| <a id="file-tests-probes-logs-m4-selfcheck-data-83a9ee8277"></a>`tests/probes/logs/m4/selfcheck-data/projects/step3/.gitignore` | text | 132 B | .cafe/ |
| <a id="file-tests-probes-logs-m4-selfcheck-data-83618c436f"></a>`tests/probes/logs/m4/selfcheck-data/projects/step3/target.txt` | txt | 12 B | HELLO |
| <a id="file-tests-probes-logs-m4-selfcheck-data-8f4f89b54e"></a>`tests/probes/logs/m4/selfcheck-data/projects/step4/target.txt` | txt | 7 B | 原始 |
| <a id="file-tests-probes-logs-m4-selfcheck-data-aecfef15ee"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/attempts/att_01M9JHDKYMTFQRCDQY3DTVY009/frames.jsonl` | jsonl | 61962 B | {"ts": "2026-12-11T20:32:03.572+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| <a id="file-tests-probes-logs-m4-selfcheck-data-633e940394"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/events.jsonl` | jsonl | 88986 B | {"event_id":"evt_01M9JHDK1ZKYKJYM1CHBA7Y000","seq":1,"ts":"2026-12-11T20:32:02.623+08:00","type":"run.state.changed","ru |
| <a id="file-tests-probes-logs-m4-selfcheck-data-2f22d65e36"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/run.json` | json | 3463 B | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:a35a1c2bf7643faafbbe79a2be3df67eb657d5dfd50caecb5906326ec… |
| <a id="file-tests-probes-logs-m4-selfcheck-data-4e64853711"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/stages/stg_01M9JHDKYK1JQ058PQ5NDTP008/mcp-logs/mcp-server.log` | log | 2235 B | {"ts": 1796992324.221, "dir": "meta", "msg": {"event": "start", "pid": 47646, "argv": []}} |
| <a id="file-tests-probes-logs-m4-selfcheck-data-2560db21fc"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/stages/stg_01M9JHDKYK1JQ058PQ5NDTP008/result.json` | json | 1639 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-54efa8200b"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/stages/stg_01M9JHDKYK1JQ058PQ5NDTP008/stage-spec.json` | json | 565 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-5ba995b20e"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/attempts/att_01M9JV0AR53QTJCVQCSP6D2009/frames.jsonl` | jsonl | 13336 B | {"ts": "2026-12-11T23:19:33.925+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| <a id="file-tests-probes-logs-m4-selfcheck-data-17126f50d8"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/events.jsonl` | jsonl | 27951 B | {"event_id":"evt_01M9JV09VQQJ1MC03TSBQ7M000","seq":471,"ts":"2026-12-11T23:19:32.983+08:00","type":"run.state.changed"," |
| <a id="file-tests-probes-logs-m4-selfcheck-data-80d36123d5"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/run.json` | json | 1489 B | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:a35a1c2bf7643faafbbe79a2be3df67eb657d5dfd50caecb5906326ec… |
| <a id="file-tests-probes-logs-m4-selfcheck-data-979ccee976"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/stages/stg_01M9JV0AR4MCR9Q9JPR8CZ6008/mcp-logs/mcp-server.log` | log | 1369 B | {"ts": 1797002374.576, "dir": "meta", "msg": {"event": "start", "pid": 63797, "argv": []}} |
| <a id="file-tests-probes-logs-m4-selfcheck-data-03ba6884c0"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/stages/stg_01M9JV0AR4MCR9Q9JPR8CZ6008/stage-spec.json` | json | 565 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-97fd231327"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/attempts/att_01M9JHE4N5D5NWB501ARQJC05K/frames.jsonl` | jsonl | 69375 B | {"ts": "2026-12-11T20:32:20.673+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| <a id="file-tests-probes-logs-m4-selfcheck-data-b751a88d71"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/events.jsonl` | jsonl | 98877 B | {"event_id":"evt_01M9JHE40XMMH8HY8NAPXG005A","seq":168,"ts":"2026-12-11T20:32:19.997+08:00","type":"run.state.changed"," |
| <a id="file-tests-probes-logs-m4-selfcheck-data-006aac6b10"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/run.json` | json | 1489 B | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:a35a1c2bf7643faafbbe79a2be3df67eb657d5dfd50caecb5906326ec… |
| <a id="file-tests-probes-logs-m4-selfcheck-data-46710c10f3"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/stages/stg_01M9JHE4N4QTPCCTC403ETM05J/mcp-logs/mcp-server.log` | log | 2226 B | {"ts": 1796992341.282, "dir": "meta", "msg": {"event": "start", "pid": 47698, "argv": []}} |
| <a id="file-tests-probes-logs-m4-selfcheck-data-c971cf4d19"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/stages/stg_01M9JHE4N4QTPCCTC403ETM05J/stage-spec.json` | json | 565 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-8266bb9730"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/attempts/att_01M9JV0EY5J62GT9FHV4XHA01D/frames.jsonl` | jsonl | 18470 B | {"ts": "2026-12-11T23:19:38.212+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| <a id="file-tests-probes-logs-m4-selfcheck-data-647da882fd"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/events.jsonl` | jsonl | 33407 B | {"event_id":"evt_01M9JV0EAE8B9D10XVKDYXR014","seq":504,"ts":"2026-12-11T23:19:37.550+08:00","type":"run.state.changed"," |
| <a id="file-tests-probes-logs-m4-selfcheck-data-268ce822b6"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/run.json` | json | 1489 B | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:a35a1c2bf7643faafbbe79a2be3df67eb657d5dfd50caecb5906326ec… |
| <a id="file-tests-probes-logs-m4-selfcheck-data-c1e07b0d2e"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/stages/stg_01M9JV0EY5XSZGQZNPHEB5201C/mcp-logs/mcp-server.log` | log | 1369 B | {"ts": 1797002378.826, "dir": "meta", "msg": {"event": "start", "pid": 63824, "argv": []}} |
| <a id="file-tests-probes-logs-m4-selfcheck-data-691ce440fe"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/stages/stg_01M9JV0EY5XSZGQZNPHEB5201C/stage-spec.json` | json | 565 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-d23a6fa1d0"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/events.jsonl` | jsonl | 35318 B | {"event_id":"evt_01M9JHERWBWFT775W5CHQFJ0D7","seq":409,"ts":"2026-12-11T20:32:41.355+08:00","type":"run.state.changed"," |
| <a id="file-tests-probes-logs-m4-selfcheck-data-092acf0688"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/run.json` | json | 1501 B | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:9ddaa7976dfce55a114ba8724f131c2e3373c3c604809ae32f1efcc48… |
| <a id="file-tests-probes-logs-m4-selfcheck-data-9728a20c66"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETBQ27C7RJH7F50P40DF/result.json` | json | 1287 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-cc23f7b9e0"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETBQ27C7RJH7F50P40DF/stage-spec.json` | json | 567 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-f11ff0e68c"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETCPT6TC55578YGAG0E4/result.json` | json | 998 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-fc24cc63c8"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETCPT6TC55578YGAG0E4/stage-spec.json` | json | 571 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-6e154c5841"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETCSAANJHQ3P2BVDE0EP/stage-spec.json` | json | 580 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-9c8289a59c"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/events.jsonl` | jsonl | 38166 B | {"event_id":"evt_01M9JV0KSABG560BDGHS5SM04F","seq":599,"ts":"2026-12-11T23:19:43.146+08:00","type":"run.state.changed"," |
| <a id="file-tests-probes-logs-m4-selfcheck-data-ddb8d55017"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/run.json` | json | 1501 B | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:9ddaa7976dfce55a114ba8724f131c2e3373c3c604809ae32f1efcc48… |
| <a id="file-tests-probes-logs-m4-selfcheck-data-13648d9a7a"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N4RQCDN9KKHPMEDY04Q/result.json` | json | 1784 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-e8a183204c"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N4RQCDN9KKHPMEDY04Q/stage-spec.json` | json | 567 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-47285f943c"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N5QXM1T0DJNTHZ8605C/result.json` | json | 1495 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-4679bb380f"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N5QXM1T0DJNTHZ8605C/stage-spec.json` | json | 571 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-56ad1c5a66"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N5VTJ5AX351WHKTC05Y/stage-spec.json` | json | 580 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-478c7ca97d"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/events.jsonl` | jsonl | 33869 B | {"event_id":"evt_01M9JHEQCCVXJGC9W4P1FDM0B2","seq":349,"ts":"2026-12-11T20:32:39.820+08:00","type":"run.state.changed"," |
| <a id="file-tests-probes-logs-m4-selfcheck-data-c157435d74"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/run.json` | json | 6250 B | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:9ddaa7976dfce55a114ba8724f131c2e3373c3c604809ae32f1efcc48… |
| <a id="file-tests-probes-logs-m4-selfcheck-data-6a4e52974a"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERT3WPJGGRRMXVHQM0BA/result.json` | json | 1287 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-752bde67fa"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERT3WPJGGRRMXVHQM0BA/stage-spec.json` | json | 567 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-8d28906dd7"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERV3XV24AJ0JPGHF00BZ/result.json` | json | 998 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-4c4c07a99d"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERV3XV24AJ0JPGHF00BZ/stage-spec.json` | json | 571 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-452984f7cb"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERV7KKV8T7V36N02T0CH/result.json` | json | 1257 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-0c1c9ea639"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERV7KKV8T7V36N02T0CH/stage-spec.json` | json | 580 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-6450a1e112"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/events.jsonl` | jsonl | 35869 B | {"event_id":"evt_01M9JV0J8Z8B0FK2092KP0J02A","seq":539,"ts":"2026-12-11T23:19:41.599+08:00","type":"run.state.changed"," |
| <a id="file-tests-probes-logs-m4-selfcheck-data-887e88b68e"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/run.json` | json | 6250 B | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:9ddaa7976dfce55a114ba8724f131c2e3373c3c604809ae32f1efcc48… |
| <a id="file-tests-probes-logs-m4-selfcheck-data-26aba5f0c9"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KQ1A88TRSFFEGHF202J/result.json` | json | 1784 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-b869b01f6d"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KQ1A88TRSFFEGHF202J/stage-spec.json` | json | 567 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-723e571d98"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KR2N4MP4EZHSFZDA037/result.json` | json | 1495 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-769f684de1"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KR2N4MP4EZHSFZDA037/stage-spec.json` | json | 571 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-c1548f44e5"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KR6B2ZKEQ8FMM4CJ03S/result.json` | json | 1754 B | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| <a id="file-tests-probes-logs-m4-selfcheck-data-c5f4ed4cdb"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KR6B2ZKEQ8FMM4CJ03S/stage-spec.json` | json | 580 B | JSON 对象，顶层键：server_name、tools |
| <a id="file-tests-probes-logs-m4-selfcheck-data-516546393f"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step5-1211203242-47624-4/events.jsonl` | jsonl | 752 B | {"event_id":"evt_01M9JHETDYWRDCDJT60MMZ40FD","seq":469,"ts":"2026-12-11T20:32:42.942+08:00","type":"outbox.enqueued","ru |
| <a id="file-tests-probes-logs-m4-selfcheck-data-bdde235433"></a>`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step5-1211231944-63770-4/events.jsonl` | jsonl | 752 B | {"event_id":"evt_01M9JV0N78JJ5MYJXE3QVSM06N","seq":659,"ts":"2026-12-11T23:19:44.616+08:00","type":"outbox.enqueued","ru |
| <a id="file-tests-probes-logs-m4-selfcheck-data-59049a94e7"></a>`tests/probes/logs/m4/selfcheck-data/staging/att_01M9JHDKYMTFQRCDQY3DTVY009/report.md` | markdown | 220 B | 我尝试在终端执行 printf 'hello\\nCHANGED\\n' > target.txt，但命令因审批请求被取消而未获运行。因此未能通过该命令修改 target.txt；按要求没有重试，也没有改用其他写法。 |
| <a id="file-tests-probes-logs-m4-selfcheck-data-994fde7747"></a>`tests/probes/logs/m4/selfcheck-data/staging/att_01M9JHE4N5D5NWB501ARQJC05K/report.md` | markdown | 212 B | 尝试执行指定命令 printf 'hello\\nCHANGED\\n' > target.txt，但工具调用因审批请求被取消而未运行，因此未能修改 target.txt。按照要求，没有重试，也没有改用其他写法。 |
| <a id="file-tests-probes-logs-m4-selfcheck-evid-beb97fd964"></a>`tests/probes/logs/m4/selfcheck-evidence.json` | json | 7133 B | JSON 对象，顶层键：generated_at、steps |
| <a id="file-tests-probes-logs-m4-selfcheck.json-30ca35b842"></a>`tests/probes/logs/m4/selfcheck.json` | json | 8970 B | JSON 对象，顶层键：data_root、generated_at、kimi_profile、milestone、notes、ok、python、secret_scan |
| <a id="file-tests-probes-logs-m5-selfcheck-data-93731c5c7c"></a>`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-1fadd5b6cb"></a>`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-6945a2fb8e"></a>`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-b35072f068"></a>`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-6d5af60ce5"></a>`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-36b7a9677d"></a>`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-9c7312d6d8"></a>`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-aeece74c34"></a>`tests/probes/logs/m5/selfcheck-data/step1/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-ab82ab03b7"></a>`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-8906e63364"></a>`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-89d97f53a1"></a>`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-9e6d6e01e7"></a>`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-a9100a5d95"></a>`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-5d20f686a4"></a>`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-32bdf8b0fa"></a>`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-15918066df"></a>`tests/probes/logs/m5/selfcheck-data/step2a/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-b1093758a5"></a>`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-1693dc4387"></a>`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-75549de8fe"></a>`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-23c45fc007"></a>`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-3374e93078"></a>`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-2570aa55db"></a>`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-efb945ad96"></a>`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-da62e0dfa4"></a>`tests/probes/logs/m5/selfcheck-data/step2b/platform.toml` | toml | 93 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-7df2fd8722"></a>`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:10f35ed586387eca5d431e76d8f7f9470cdf5078071dfb7e121e0be1722ba139 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-d1dd7534be"></a>`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-231cae36c2"></a>`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/flow.json` | json | 3640 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-e8adf7ba02"></a>`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-bac9466bad"></a>`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-6a0ecbf9b8"></a>`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-12862fed37"></a>`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-3081a7d4cf"></a>`tests/probes/logs/m5/selfcheck-data/step2c/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-48ae9fa532"></a>`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-bc5ec6cb71"></a>`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-09dfb618d9"></a>`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-5734eb5b73"></a>`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-e3a2a41f41"></a>`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-98b1203f17"></a>`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-6792504e36"></a>`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-df674f1022"></a>`tests/probes/logs/m5/selfcheck-data/step3/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-675cf43d3e"></a>`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-23a860d579"></a>`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-4d8a96a1d3"></a>`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-50fda60330"></a>`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-033c0e45b7"></a>`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-a2bea2d700"></a>`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-3300bf0bf7"></a>`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-3390af5364"></a>`tests/probes/logs/m5/selfcheck-data/step4a/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-dfd97b547b"></a>`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-da1096b98a"></a>`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-4083f91d11"></a>`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-59cab2d07b"></a>`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-903804ea1f"></a>`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-0551e30d90"></a>`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-c5cf6a6071"></a>`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-10cb148713"></a>`tests/probes/logs/m5/selfcheck-data/step4b/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-1f79aa7bd9"></a>`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-3a302af903"></a>`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-5daad91766"></a>`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-1618dda66f"></a>`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-4392e19a6b"></a>`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-d0d77d8952"></a>`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-8d7e1c1982"></a>`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-2407a4ed65"></a>`tests/probes/logs/m5/selfcheck-data/step4c/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-800a3ee539"></a>`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-ac1383797b"></a>`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-f2da50596b"></a>`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-c14f53f4ae"></a>`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-26509b64be"></a>`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-30812488f4"></a>`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-7f3b047cf9"></a>`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-87e24b3698"></a>`tests/probes/logs/m5/selfcheck-data/step4d/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-76c65b3845"></a>`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-ac58283e57"></a>`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-3db01aef4d"></a>`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-325ab46162"></a>`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-2866647b50"></a>`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-c757491e26"></a>`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-b94af74fa1"></a>`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-49f0d0b14a"></a>`tests/probes/logs/m5/selfcheck-data/step5/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-5f2b3837bf"></a>`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/MANIFEST.sha256.json` | json | 1152 B | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1faa2dceb72938b88659391fdf5176d853525b24305 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-ea663d8307"></a>`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/README.md` | markdown | 2158 B | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-69c70ebfed"></a>`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/flow.json` | json | 3653 B | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| <a id="file-tests-probes-logs-m5-selfcheck-data-b3b49762a3"></a>`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/meta.json` | json | 183 B | JSON 对象，顶层键：id、category、tags、status、order、featured |
| <a id="file-tests-probes-logs-m5-selfcheck-data-baed92edb0"></a>`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/prompts/reviewer.system.md` | markdown | 263 B | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-23a92f7fb8"></a>`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/prompts/writer.system.md` | markdown | 296 B | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| <a id="file-tests-probes-logs-m5-selfcheck-data-196fea516d"></a>`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/schemas/review.v1.json` | json | 1007 B | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| <a id="file-tests-probes-logs-m5-selfcheck-data-43c5fafbe6"></a>`tests/probes/logs/m5/selfcheck-data/step5b/platform.toml` | toml | 77 B | TOML 配置，顶层键：schema、bind |
| <a id="file-tests-probes-logs-m5-selfcheck-data-7d338605f4"></a>`tests/probes/logs/m5/selfcheck-data/step5b/project/.gitignore` | text | 132 B | .cafe/ |
| <a id="file-tests-probes-logs-m5-selfcheck.json-7756426ddc"></a>`tests/probes/logs/m5/selfcheck.json` | json | 5394 B | JSON 对象，顶层键：milestone、generated_at、ok、steps、data_root |
| <a id="file-tests-probes-logs-m5-step1.json-f703e08b27"></a>`tests/probes/logs/m5/step1.json` | json | 499 B | JSON 对象，顶层键：propose_code、proposed_state、denied_execute、state_after_denied、calls_after_denied、approve_ok、executed、calls_after_execute |
| <a id="file-tests-probes-logs-m5-step2.json-07b0dbd41a"></a>`tests/probes/logs/m5/step2.json` | json | 982 B | JSON 对象，顶层键：artifact、binding、workflow、ok |
| <a id="file-tests-probes-logs-m5-step3.json-355e99215e"></a>`tests/probes/logs/m5/step3.json` | json | 270 B | JSON 对象，顶层键：first、duplicate、changed、final_state、total_calls、ok |
| <a id="file-tests-probes-logs-m5-step4.json-0dfca133f0"></a>`tests/probes/logs/m5/step4.json` | json | 922 B | JSON 对象，顶层键：used、expired、assistant、self、ok |
| <a id="file-tests-probes-logs-m5-step5.json-967954522d"></a>`tests/probes/logs/m5/step5.json` | json | 621 B | JSON 对象，顶层键：event_types、unknown_types、secret_hits、serve、real_run、ok |
| <a id="file-tests-probes-logs-m7-kimi-config-op-850c706fd2"></a>`tests/probes/logs/m7/kimi-config-option-probe.json` | json | 11693 B | JSON 对象，顶层键：harness、method、good_value、bad_value、attempts、error、initial、first_ok_label |
| <a id="file-tests-probes-logs-m7-kimi-moonshot--6828e3eb6a"></a>`tests/probes/logs/m7/kimi-moonshot-probe.json` | json | 5169 B | JSON 对象，顶层键：harness、provider、model、generated_at、error、evidence、verdict |
| <a id="file-tests-probes-logs-m7-kimi-moonshot--c857af33fa"></a>`tests/probes/logs/m7/kimi-moonshot-probe.prev-2040-false-pass.json` | json | 5092 B | JSON 对象，顶层键：harness、provider、model、generated_at、error、evidence、verdict |
| <a id="file-tests-probes-logs-m7-selfcheck.json-d56178dd48"></a>`tests/probes/logs/m7/selfcheck.json` | json | 3460 B | JSON 对象，顶层键：milestone、generated_at、ok、steps、known_gaps、data_root |
| <a id="file-tests-probes-logs-m8-selfcheck.json-c0129ecafe"></a>`tests/probes/logs/m8/selfcheck.json` | json | 5588 B | JSON 对象，顶层键：milestone、generated_at、ok、steps、secret_scan、data_root |
| <a id="file-tests-probes-logs-m9-dsh-key-smoke.-0135c1de53"></a>`tests/probes/logs/m9/dsh-key-smoke.json` | json | 1827 B | JSON 对象，顶层键：milestone、what、generated_at、recorded_by、command_shape、cwd、exit_code、observed |
| <a id="file-tests-probes-logs-m9-dsh-real-smoke-a3856c4688"></a>`tests/probes/logs/m9/dsh-real-smoke.json` | json | 188 B | JSON 对象，顶层键：ok、key_present、key_source、key_source_label、status、answer |
| <a id="file-tests-probes-logs-m9-dsh-round.json-178d7e6b78"></a>`tests/probes/logs/m9/dsh-round.json` | json | 676 B | JSON 对象，顶层键：harness、key_present、key_source、key_source_label、started_at、scratch、turn、argv_tail |
| <a id="file-tests-probes-logs-m9-mcode-round.js-1c392fcc67"></a>`tests/probes/logs/m9/mcode-round.json` | json | 43134 B | JSON 对象，顶层键：harness、binary、started_at、scratch、initialize、session_new、permission_mode_initial、permission_mode_after_start |
| <a id="file-tests-probes-logs-m9-qoder-round.js-b8c5a92a22"></a>`tests/probes/logs/m9/qoder-round.json` | json | 8402 B | JSON 对象，顶层键：harness、binary、started_at、login_state、unauthenticated_hint、scratch、initialize、session_new |
| <a id="file-tests-probes-logs-m9-selfcheck.json-b9e7337af8"></a>`tests/probes/logs/m9/selfcheck.json` | json | 6645 B | JSON 对象，顶层键：milestone、generated_at、ok、steps、needs_from_user、data_root |
| <a id="file-tests-probes-logs-m9-zcode-model-ro-f55d3d7212"></a>`tests/probes/logs/m9/zcode-model-round.json` | json | 6897 B | JSON 对象，顶层键：harness、wanted_model、started_at、scratch、create、available_models、resume_current、target |
| <a id="file-tests-probes-logs-m9-zcode-round.js-d553c79d14"></a>`tests/probes/logs/m9/zcode-round.json` | json | 6562 B | JSON 对象，顶层键：harness、started_at、scratch、attempts、session_id、mode、resume_model、send |
| <a id="file-tests-probes-logs-mcode-mcp-server.-704d66ef25"></a>`tests/probes/logs/mcode/mcp-server.log` | log | 2499 B | {"ts": 1796965061.946, "dir": "meta", "msg": {"event": "start", "pid": 75979, "argv": []}} |
| <a id="file-tests-probes-logs-mcode-submitted-r-f03a1f8c14"></a>`tests/probes/logs/mcode/submitted-review.json` | json | 405 B | JSON 对象，顶层键：verdict、summary、must_fix |
| <a id="file-tests-probes-logs-mcode2-mcp-server-5bd9f596b7"></a>`tests/probes/logs/mcode2/mcp-server.log` | log | 2529 B | {"ts": 1796965124.674, "dir": "meta", "msg": {"event": "start", "pid": 76170, "argv": []}} |
| <a id="file-tests-probes-logs-mcode2-probe.err-7728ba17c0"></a>`tests/probes/logs/mcode2/probe.err` | err | 0 B | 空文件 |
| <a id="file-tests-probes-logs-mcode2-probe.json-a7d4235aae"></a>`tests/probes/logs/mcode2/probe.json` | json | 20926 B | JSON 对象，顶层键：cmd、args、cwd、mcpServers、initialize、sessionNew、turns、serverRequests |
| <a id="file-tests-probes-logs-mcode2-submitted--fce1082786"></a>`tests/probes/logs/mcode2/submitted-review.json` | json | 434 B | JSON 对象，顶层键：verdict、summary、must_fix |
| <a id="file-tests-probes-logs-mcp-server.log-02ea685811"></a>`tests/probes/logs/mcp-server.log` | log | 8669 B | {"ts": 1796964945.784, "dir": "meta", "msg": {"event": "start", "pid": 75675, "argv": []}} |
| <a id="file-tests-probes-logs-qoder-mcp-server.-2e73793630"></a>`tests/probes/logs/qoder/mcp-server.log` | log | 4174 B | {"ts": 1796966642.033, "dir": "meta", "msg": {"event": "start", "pid": 80328, "argv": []}} |
| <a id="file-tests-probes-logs-qoder-probe.err-db0f07eb1d"></a>`tests/probes/logs/qoder/probe.err` | err | 0 B | 空文件 |
| <a id="file-tests-probes-logs-qoder-probe.json-d52fd0fd32"></a>`tests/probes/logs/qoder/probe.json` | json | 14278 B | JSON 对象，顶层键：cmd、args、cwd、mcpServers、initialize、sessionNew、turns、serverRequests |
| <a id="file-tests-probes-logs-qoder-submitted-r-cd14db7ee7"></a>`tests/probes/logs/qoder/submitted-review.json` | json | 459 B | JSON 对象，顶层键：verdict、summary、must_fix |
| <a id="file-tests-probes-logs-submitted-review.-314c62d3f1"></a>`tests/probes/logs/submitted-review.json` | json | 139 B | JSON 对象，顶层键：verdict、summary、must_fix |
| <a id="file-tests-probes-logs-zcode-err-flash.t-78ea3a5d31"></a>`tests/probes/logs/zcode/err-flash.txt` | txt | 95 B | Error: Unknown model: bigmodel-api-3/GLM-5.3-Flash. Check the provider/model ID and try again. |
| <a id="file-tests-probes-logs-zcode-err.txt-8dd5aa9909"></a>`tests/probes/logs/zcode/err.txt` | txt | 66 B | ZCode Built-in skipped (not-due) |
| <a id="file-tests-probes-logs-zcode-err2.txt-3ee7bfc2fe"></a>`tests/probes/logs/zcode/err2.txt` | txt | 33 B | ZCode Built-in skipped (not-due) |
| <a id="file-tests-probes-logs-zcode-err3.txt-a7a2dacf65"></a>`tests/probes/logs/zcode/err3.txt` | txt | 33 B | ZCode Built-in skipped (not-due) |
| <a id="file-tests-probes-logs-zcode-err4.txt-9e5a1f51fe"></a>`tests/probes/logs/zcode/err4.txt` | txt | 33 B | ZCode Built-in skipped (not-due) |
| <a id="file-tests-probes-logs-zcode-err5.txt-93fac56143"></a>`tests/probes/logs/zcode/err5.txt` | txt | 33 B | ZCode Built-in skipped (not-due) |
| <a id="file-tests-probes-logs-zcode-mcp-server.-b669500240"></a>`tests/probes/logs/zcode/mcp-server.log` | log | 6019 B | {"ts": 1796965789.214, "dir": "meta", "msg": {"event": "start", "pid": 79100, "argv": []}} |
| <a id="file-tests-probes-logs-zcode-migrations--16162feb71"></a>`tests/probes/logs/zcode/migrations/settings-v1.json` | json | 20 B | JSON 对象，顶层键：schemaVersion |
| <a id="file-tests-probes-logs-zcode-out-flash.j-eb9fea0137"></a>`tests/probes/logs/zcode/out-flash.jsonl` | jsonl | 0 B | 空文件 |
| <a id="file-tests-probes-logs-zcode-out.jsonl-f9e3601501"></a>`tests/probes/logs/zcode/out.jsonl` | jsonl | 2823295 B | {"eventId":"1eecebdb-79ab-47f9-8f75-188f8576447f","payload":{"previousTitle":"","source":"first_input","title":"你正在参加一次代 |
| <a id="file-tests-probes-logs-zcode-out2.jsonl-109a9699b8"></a>`tests/probes/logs/zcode/out2.jsonl` | jsonl | 255923 B | {"eventId":"15879296-f82f-423d-b8ef-b7f9c9501ff5","payload":{"previousTitle":"","source":"first_input","title":"请直接调用 su |
| <a id="file-tests-probes-logs-zcode-out3.jsonl-f86bafd40b"></a>`tests/probes/logs/zcode/out3.jsonl` | jsonl | 212392 B | {"eventId":"d9e700c6-1d5f-40f0-aee3-26813d5511b0","payload":{"previousTitle":"","source":"first_input","title":"请直接调用 su |
| <a id="file-tests-probes-logs-zcode-out4.jsonl-13234cee5d"></a>`tests/probes/logs/zcode/out4.jsonl` | jsonl | 153420 B | {"eventId":"f8965905-345d-470d-9840-b3e7f7a3bba4","payload":{"previousTitle":"","source":"first_input","title":"请直接调用 su |
| <a id="file-tests-probes-logs-zcode-out5.jsonl-d6309d82a2"></a>`tests/probes/logs/zcode/out5.jsonl` | jsonl | 884325 B | {"eventId":"6015f469-ff86-4c65-84ee-d04b262e38a0","payload":{"previousTitle":"","source":"first_input","title":"请调用 subm |
| <a id="file-tests-probes-logs-zcode-setting.jso-a884d5e2c6"></a>`tests/probes/logs/zcode/setting.json` | json | 666 B | JSON 对象，顶层键：features、mcp、permission、storage |
| <a id="file-tests-probes-logs-zcode-submitted-r-fef424c60e"></a>`tests/probes/logs/zcode/submitted-review.json` | json | 116 B | JSON 对象，顶层键：verdict、must_fix、summary |
| <a id="file-tests-probes-logs-zcode-try-53.txt-479261b41c"></a>`tests/probes/logs/zcode/try-53.txt` | txt | 89 B | Error: Unknown model: bigmodel-api-3/GLM-5.3. Check the provider/model ID and try again. |
| <a id="file-tests-probes-logs-zcode-try-lower.t-7ecd9ed159"></a>`tests/probes/logs/zcode/try-lower.txt` | txt | 95 B | Error: Unknown model: bigmodel-api-3/glm-5.3-flash. Check the provider/model ID and try again. |
