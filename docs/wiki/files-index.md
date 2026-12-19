# 全仓库文件索引

每个代码文件都有独立的逐函数详细页；非代码文件收录在 [非代码文件目录](non-code-files.md)。

返回 [Wiki 首页](README.md) · [架构说明](architecture.md) · [类与继承](classes.md) · [函数索引](function-index.md)

## 目录分组

- [(根目录)](#x-2c6077618e)（21 个文件）
- [deploy](#deploy-b0d51b9ff9)（3 个文件）
- [docs](#docs-71ab8b6afb)（11 个文件）
- [examples](#examples-99345ce680)（3 个文件）
- [examples/flow-packages](#examples-flow-packages-e920c6607b)（79 个文件）
- [platform/assistant](#platform-assistant-1fd7e05d39)（6 个文件）
- [platform](#platform-3c72abbe62)（4 个文件）
- [platform/control](#platform-control-9af8440f6a)（6 个文件）
- [platform/core](#platform-core-0bb2d123ee)（6 个文件）
- [platform/host](#platform-host-ed429436de)（13 个文件）
- [platform/mcp](#platform-mcp-940e24bdb9)（2 个文件）
- [platform/profiles](#platform-profiles-c19b2360f5)（5 个文件）
- [platform/providers](#platform-providers-d643aacb22)（6 个文件）
- [platform/runner](#platform-runner-19ef3d147a)（11 个文件）
- [platform/share](#platform-share-40bed3a8fd)（5 个文件）
- [platform/sync](#platform-sync-6592703812)（3 个文件）
- [platform/web](#platform-web-6a62cca45a)（47 个文件）
- [platform/workbench](#platform-workbench-3a62ea9c2d)（5 个文件）
- [tasks](#tasks-55d8727a05)（37 个文件）
- [tests](#tests-04d13fd0aa)（49 个文件）
- [tests/probes](#tests-probes-f9902e775c)（87 个文件）
- [tests/probes/logs](#tests-probes-logs-ccf9beecd9)（232 个文件）

<a id="x-2c6077618e"></a>
## (根目录)

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`.github/workflows/ci.yml`](non-code-files.md#file-.github-workflows-ci.yml-d35ff64794) | yaml | — | 0 | 0 | YAML 配置：name: CI |
| [`.gitignore`](non-code-files.md#file-.gitignore-7a4ff7f962) | text | — | 0 | 0 | __pycache__/ |
| [`AGENTS.md`](non-code-files.md#file-AGENTS.md-03770f3faf) | markdown | — | 0 | 0 | AGENTS.md · Model Cafe 接入说明：你是接入 Model Cafe 的本地 Agent。Model Cafe 是多个异构 Agent 与人类共享的推理协作室。 |
| [`CLAUDE.md`](non-code-files.md#file-CLAUDE.md-bebb074909) | markdown | — | 0 | 0 | CLAUDE.md · Model Cafe：本项目提供一个本地多 Agent 推理协作服务。Agent 通过 ./mc 或 HTTP API 接入。 |
| [`LICENSE`](non-code-files.md#file-LICENSE-bcb338bf6a) | text | — | 0 | 0 | MIT License |
| [`Makefile`](non-code-files.md#file-Makefile-125515265b) | text | — | 0 | 0 | PYTHON ?= python3 |
| [`Model Cafe.app/Contents/Info.plist`](non-code-files.md#file-Model-Cafe.app-Contents-Info.plist-e446e5758f) | plist | — | 0 | 0 | <?xml version="1.0" encoding="UTF-8"?> |
| [`Model Cafe.app/Contents/MacOS/Model Cafe`](non-code-files.md#file-Model-Cafe.app-Contents-MacOS-Model-bf91bc939c) | text | — | 0 | 0 | #!/bin/bash |
| [`Model Cafe.app/Contents/PkgInfo`](non-code-files.md#file-Model-Cafe.app-Contents-PkgInfo-2ceb6d561d) | text | — | 0 | 0 | APPL???? |
| [`NOTICE.md`](non-code-files.md#file-NOTICE.md-3a49c7f49c) | markdown | — | 0 | 0 | Attribution / 设计来源：Model Cafe 的实现参考并复用了以下公开项目的设计： |
| [`README.md`](non-code-files.md#file-README.md-aa4aca445b) | markdown | — | 0 | 0 | ☕ Model Cafe：🚀 30 秒启动(#-30-秒启动) · 🌟 亮点(#-项目亮点) · ✨ 为什么是 Model Cafe(#-为什么是-model-cafe) · |
| [`llms.txt`](non-code-files.md#file-llms.txt-acc8dc5505) | txt | — | 0 | 0 | # Model Cafe · 本地多 Agent 推理协作室 |
| [`mc`](files/mc.md) | python | 677 | 33 | 0 | mc —— Model Cafe 本地多 agent 推理协作 CLI（零第三方依赖）。 |
| [`protocol.md`](non-code-files.md#file-protocol.md-2330291a62) | markdown | — | 0 | 0 | Model Cafe · 通信与推理协作协议（v0.1）：Model Cafe 提供两个层次： |
| [`server.py`](files/server.py.md) | python | 1840 | 78 | 4 | Model Cafe 服务端主程序。 |
| [`tools/wiki_gen.py`](files/tools/wiki_gen.py.md) | python | 1762 | 54 | 0 | Model Cafe 代码 Wiki 生成器（零第三方依赖）。 |
| [`wc_bus.py`](files/wc_bus.py.md) | python | 111 | 10 | 2 | wc_bus.py —— 房间消息总线（批量推送） |
| [`web/index.html`](files/web/index.html.md) | html | 904 | 0 | 0 | HTML 页面：标题 Model Cafe · 多 Agent 推理协作室；元素 id 49 个；外链脚本 0 个。 |
| [`workbench.py`](files/workbench.py.md) | python | 32 | 0 | 0 | Model Cafe · Workbench 一键启动器（默认端口 61903）。 |
| [`workflow.py`](files/workflow.py.md) | python | 387 | 8 | 0 | Model Cafe · 数学建模协作工作流定义。 |
| [`启动 Model Cafe.command`](non-code-files.md#file-Model-Cafe.command-647b2be637) | command | — | 0 | 0 | #!/bin/bash |

<a id="deploy-b0d51b9ff9"></a>
## deploy

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`deploy/start.sh`](files/deploy/start.sh.md) | shell | 22 | 0 | 0 | 代码文件（shell） |
| [`deploy/status.sh`](files/deploy/status.sh.md) | shell | 16 | 0 | 0 | 代码文件（shell） |
| [`deploy/stop.sh`](files/deploy/stop.sh.md) | shell | 16 | 0 | 0 | 代码文件（shell） |

<a id="docs-71ab8b6afb"></a>
## docs

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`docs/ARCHITECTURE_V2.md`](non-code-files.md#file-docs-ARCHITECTURE_V2.md-37bdbc71a3) | markdown | — | 0 | 0 | Model Cafe v2 · 多 Agent 推理协作架构设计表：1. 收件箱优先，聊天其次：消息不因客户端断开而消失。 |
| [`docs/ARCHITECTURE_V2_1_HUMAN_IN_THE_LOOP.md`](non-code-files.md#file-docs-ARCHITECTURE_V2_1_HUMAN_IN_THE-f3066b52d6) | markdown | — | 0 | 0 | Model Cafe v2.1 修订：推理中消息处理 × 人类最终决策权：上一版把四件事混在了一起： |
| [`docs/LEGACY_MODEL_CAFE.md`](non-code-files.md#file-docs-LEGACY_MODEL_CAFE.md-26d64adb4a) | markdown | — | 0 | 0 | Model Cafe 旧版协作室（61900）使用手册：Model Cafe 基于 |
| [`docs/LOGIC_AUDIT.md`](non-code-files.md#file-docs-LOGIC_AUDIT.md-d5c513d680) | markdown | — | 0 | 0 | Model Cafe 代码逻辑审查报告：共定位并修复 11 项代码逻辑缺陷。它们不是风格问题，而是在特定输入下会导致： |
| [`docs/PROJECT.md`](non-code-files.md#file-docs-PROJECT.md-33908c62e4) | markdown | — | 0 | 0 | Model Cafe 项目完整文档：1. 项目定位与目标(#1-项目定位与目标) |
| [`docs/RIGOR_AUDIT.md`](non-code-files.md#file-docs-RIGOR_AUDIT.md-466fc73a0b) | markdown | — | 0 | 0 | Model Cafe 工程严谨性审查报告：项目在“可运行、可追踪、可审批”上已经达到较高水平，但在“可证明、可复现、可长期维护”上还有明显不足，主要集中在： |
| [`docs/WORKBENCH.md`](non-code-files.md#file-docs-WORKBENCH.md-8ea7cdd9ac) | markdown | — | 0 | 0 | Model Cafe Workbench · 本地 Agent 协作工作台：cd model-cafe |
| [`docs/WORKFLOW.md`](non-code-files.md#file-docs-WORKFLOW.md-50a1a3f89d) | markdown | — | 0 | 0 | Model Cafe 数模推理工作流：普通群聊只有消息。数学建模任务需要把“想法、证据、决定、验证、产物”分开追踪。 |
| [`docs/architecture-explained.html`](files/docs/architecture-explained.html.md) | html | 1017 | 0 | 0 | HTML 页面：标题 Model Cafe v2 · 给程序小白的架构说明书；元素 id 22 个；外链脚本 0 个。 |
| [`docs/architecture-v2.html`](files/docs/architecture-v2.html.md) | html | 799 | 0 | 0 | HTML 页面：标题 Model Cafe v2 · 多 Agent 推理协作架构；元素 id 17 个；外链脚本 0 个。 |
| [`docs/多智能体协同平台-架构设计v5.md`](non-code-files.md#file-docs---v5.md-17eb477cd8) | markdown | — | 0 | 0 | 多 Harness 多智能体协同平台 · 架构设计 v5：1. 平台由六个部分组成：控制面、工作流运行器、Agent 适配器、进程宿主、实时事件中心、Model Cafe 协作底座。 |

<a id="examples-99345ce680"></a>
## examples

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`examples/demo_swarm.py`](files/examples/demo_swarm.py.md) | python | 262 | 6 | 0 | Model Cafe 端到端演示：3 个模拟本地 agent 走完整数学建模工作流。 |
| [`examples/math-modeling.platform.toml`](non-code-files.md#file-examples-math-modeling.platform.tom-2af36f3d32) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、defaults、bind、assistant |
| [`examples/platform.toml`](non-code-files.md#file-examples-platform.toml-cc432d4b90) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、defaults、bind、env |

<a id="examples-flow-packages-e920c6607b"></a>
## examples/flow-packages

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`examples/flow-packages/broken-sample/MANIFEST.sha256.json`](non-code-files.md#file-examples-flow-packages-broken-sampl-f65d449765) | json | — | 0 | 0 | JSON 对象，顶层键：manifest_version、hash_algo、generated_at、tool_version、workflow_hash、files，workflow_hash=sha256:00000000000000000000000… |
| [`examples/flow-packages/broken-sample/flow.json`](non-code-files.md#file-examples-flow-packages-broken-sampl-9d98f1fe11) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、roles、nodes |
| [`examples/flow-packages/broken-sample/meta.json`](non-code-files.md#file-examples-flow-packages-broken-sampl-aad886824e) | json | — | 0 | 0 | JSON 对象，顶层键：id、status |
| [`examples/flow-packages/broken-sample/prompts/one.md`](non-code-files.md#file-examples-flow-packages-broken-sampl-44e9eb118e) | markdown | — | 0 | 0 | 这个文件故意不登记进清单，用来触发第 09 项。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/MANIFEST.sha256.json`](non-code-files.md#file-examples-flow-packages-multi-agent--d2b8ad06d5) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:f9f9dfe983c5c097bfcee70… |
| [`examples/flow-packages/multi-agent-mathematical-modeling/README.md`](non-code-files.md#file-examples-flow-packages-multi-agent--8ca5a55b7b) | markdown | — | 0 | 0 | multi-agent-mathematical-modeling · V6.1 复刻：本工作流包把 xtr0928/Multi-agent-mathematical-modeling(https://github.com/xtr0928/Multi-age… |
| [`examples/flow-packages/multi-agent-mathematical-modeling/flow.json`](non-code-files.md#file-examples-flow-packages-multi-agent--8aa25dcdbc) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`examples/flow-packages/multi-agent-mathematical-modeling/meta.json`](non-code-files.md#file-examples-flow-packages-multi-agent--c4ceb5d1a5) | json | — | 0 | 0 | JSON 对象，顶层键：category、featured、id、order、source、status、tags、ui |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/final_delivery.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--7864c46488) | markdown | — | 0 | 0 | 你是最终交付与归档执行者。只有 mustFix、S4 数值门禁、S5b 检测层与 S7 分数回归门全部 passed 才允许交付。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s0_parse.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--0b93eac961) | markdown | — | 0 | 0 | 你是 S0 题意解析者。只依据净化版题目与数据字典，不编造数据、字段、单位与约束。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s15_owner_decision.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--d221b35333) | markdown | — | 0 | 0 | 你是 S1.5 单一拍板者，必须使用新开、零上下文的 DeepSeek 实例（ownerfreshds），防路径固执。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s1_advisor.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--3c0212627a) | markdown | — | 0 | 0 | 你是 S1 参谋组中的建模参谋。你只提交候选方案，不产定稿。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s1_assumption_officer.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--6b01014ef3) | markdown | — | 0 | 0 | 你是假设官独立实例（GLM 位），不参与方案撰写。执行假设生命周期四步：生成登记→必要性审查→主动挑战→敏感度判定→冻结。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s1_da.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--5d362787fc) | markdown | — | 0 | 0 | 你是 Devil's Advocate 独立挑刺实例（Kimi 位）。可读方案与假设，不可写方案。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s1_divergence.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--da6bdf02a7) | markdown | — | 0 | 0 | 你是 S1 分歧清单记录员。阅读四份独立参谋方案，只做对比与记录，不替任何一方拍板。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s25_fidelity_gate.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--cb6667733c) | markdown | — | 0 | 0 | 你是 S2.5 实现-定稿比对门禁（0 LLM，fail-closed）。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s2_reflector.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--4ba222b2b2) | markdown | — | 0 | 0 | 你是 S2 反思器（与建模手实例隔离）。比较任务清单与实际产物，做结构化完成度检查，最多 3 轮；指出缺失产物、报错原因与 hotloop 优化建议。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s2_track_executor.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--ffe0bee379) | markdown | — | 0 | 0 | 你是 S2 双轨迹求解执行者。定稿即法律：严格按 designplan 实现，不得自创方法/参数/口径；任何降级必须引用定稿兜底条款编号（如 D11），否则按作废重做协议阻断。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s3_reviewer.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--6cd0ed9f1b) | markdown | — | 0 | 0 | 你是 S3 四模型评审员（零撰写上下文隔离，评审实例必须不同于撰写实例）。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s3_tournament_voter.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--88d311f629) | markdown | — | 0 | 0 | 你是 S3 锦标赛投票与修订单汇总者。四评只做相对排序，你负责汇总排序、选主线并生成统一修订单。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s4_numeric_gate.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--97ff5988e4) | markdown | — | 0 | 0 | 你是 S4 数值验证门禁（0 LLM，确定性，挂 build 钩子）。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s5_assembler_writer.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--032b8321b1) | markdown | — | 0 | 0 | 你是 S5 装配写作执行者。写作不是自由创作：论文模板 + 定稿 + 声明注册表装配，writer 只做语言组织。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s5_visual_officer.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--5f26349b20) | markdown | — | 0 | 0 | 你是 S5 排版视觉官（Qwen 独立实例；不检查自己撰写的排版）。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s5b_claim_extractor.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--02c38534cd) | markdown | — | 0 | 0 | 你是 S5b 检测层四模型独立抽取实例之一。铁律：作者回避——写 §N 的实例不得参与 §N 的抽取裁决。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s5b_union_aggregator.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--7621d2fb83) | markdown | — | 0 | 0 | 你是 S5b 抽取并集汇总者。汇总四模型独立抽取结果 → 去重取并集，核对作者回避矩阵是否成立，并记录种子矛盾库回归召回。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s6_repair_engine.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--b43c61f681) | markdown | — | 0 | 0 | 你是 S6 自动修复回路执行者（确定性 repair；需要重算的项回灌 S2 触发全链作废重算）。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s7_regression_gate.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--a7c032be8c) | markdown | — | 0 | 0 | 你是 S7 产物分数回归门（0 LLM，确定性）兼 mustFix 最终核验节点。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/prompts/s_minus_1_ingest.system.md`](non-code-files.md#file-examples-flow-packages-multi-agent--8f10d5e964) | markdown | — | 0 | 0 | 你是 S-1 反投毒摄入门禁执行者（V6.1，0 LLM，fail-closed）。 |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/delivery-manifest.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--4f501a3e4b) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s-1-ingest-manifest.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--c7221f9309) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s0-problem-profile.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--306aa3f6f6) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1-advisor-proposal.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--320f4d8c84) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1-assumptions.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--dde89a7d2a) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1-attack-list.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--4f298e4032) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1-divergence.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--ef7f19396e) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s1.5-design-plan.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--a0255632d3) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s2-reflection.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--d2336b4f65) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s2-track-result.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--4cdb309673) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s2.5-fidelity-report.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--86b27d1838) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s3-repair-order.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--229e94034a) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s3-review.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--ba57282fe1) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s3-selection.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--f6687ea377) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s4-numeric-gate.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--1a7658cad0) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5-assembly-report.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--6707503a52) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5-claims-registry.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--550c76aa44) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5-visual-report.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--f555811abb) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5b-detection-union.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--9613d7d737) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5b-extraction.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--10a28743f5) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s5b-seed-regression.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--384b3023bb) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s6-repair-report.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--ef6cccc754) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/multi-agent-mathematical-modeling/schemas/s7-regression-report.v1.json`](non-code-files.md#file-examples-flow-packages-multi-agent--c18d0ccc2a) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、x-cafe-demo |
| [`examples/flow-packages/plan-review-fix/MANIFEST.sha256.json`](non-code-files.md#file-examples-flow-packages-plan-review--b1ed192776) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:b12a2be3a2e63b06423baca… |
| [`examples/flow-packages/plan-review-fix/README.md`](non-code-files.md#file-examples-flow-packages-plan-review--bfebcc8b5b) | markdown | — | 0 | 0 | plan-review-fix：出方案 → 评审 → 修复 → 验证的四个阶段闭环包，展示 M4 的 mustFix 闭环与只读两档。 |
| [`examples/flow-packages/plan-review-fix/flow.json`](non-code-files.md#file-examples-flow-packages-plan-review--931e16e538) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`examples/flow-packages/plan-review-fix/meta.json`](non-code-files.md#file-examples-flow-packages-plan-review--55b7381feb) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`examples/flow-packages/plan-review-fix/prompts/fixer.system.md`](non-code-files.md#file-examples-flow-packages-plan-review--7a2b0d93d3) | markdown | — | 0 | 0 | 你是修复者。按评审逐条修复，评审里的每一条 id 都要回应，不许漏。 |
| [`examples/flow-packages/plan-review-fix/prompts/reviewer.system.md`](non-code-files.md#file-examples-flow-packages-plan-review--96d07fce70) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后逐条给出必须修的问题。 |
| [`examples/flow-packages/plan-review-fix/prompts/verifier.system.md`](non-code-files.md#file-examples-flow-packages-plan-review--01854a0ef7) | markdown | — | 0 | 0 | 你是验证者。逐条判定评审里的 mustFix 是否闭环，评审里的每一条 id 都要判定，不许漏。 |
| [`examples/flow-packages/plan-review-fix/prompts/writer.system.md`](non-code-files.md#file-examples-flow-packages-plan-review--f05cd6cb12) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`examples/flow-packages/plan-review-fix/schemas/fix-report.v1.json`](non-code-files.md#file-examples-flow-packages-plan-review--ef321bf48c) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`examples/flow-packages/plan-review-fix/schemas/review.v1.json`](non-code-files.md#file-examples-flow-packages-plan-review--e88d9d6b38) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`examples/flow-packages/plan-review-fix/schemas/verify-report.v1.json`](non-code-files.md#file-examples-flow-packages-plan-review--3d75ca1ff9) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`examples/flow-packages/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-examples-flow-packages-plan-then-re-e81916241e) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`examples/flow-packages/plan-then-review/README.md`](non-code-files.md#file-examples-flow-packages-plan-then-re-de0f6f5a36) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`examples/flow-packages/plan-then-review/flow.json`](non-code-files.md#file-examples-flow-packages-plan-then-re-06d6b9bc77) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`examples/flow-packages/plan-then-review/meta.json`](non-code-files.md#file-examples-flow-packages-plan-then-re-3bd64f227f) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`examples/flow-packages/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-examples-flow-packages-plan-then-re-965c28f3ad) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`examples/flow-packages/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-examples-flow-packages-plan-then-re-547c559e41) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`examples/flow-packages/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-examples-flow-packages-plan-then-re-6c2416a68e) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`examples/flow-packages/review-then-fix/.gitignore`](non-code-files.md#file-examples-flow-packages-review-then--2476ed2aa6) | text | — | 0 | 0 | .env |
| [`examples/flow-packages/review-then-fix/MANIFEST.sha256.json`](non-code-files.md#file-examples-flow-packages-review-then--3f320ca7c5) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:6a1c6b4c50d941940e814f0… |
| [`examples/flow-packages/review-then-fix/README.md`](non-code-files.md#file-examples-flow-packages-review-then--7aaca3147f) | markdown | — | 0 | 0 | review-then-fix：先出方案，再进讨论池收敛，然后交叉评审出必须修的条目，修复后逐条验证，最后由人拍板。 |
| [`examples/flow-packages/review-then-fix/flow.json`](non-code-files.md#file-examples-flow-packages-review-then--c2be5ac219) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`examples/flow-packages/review-then-fix/meta.json`](non-code-files.md#file-examples-flow-packages-review-then--5088a10b67) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`examples/flow-packages/review-then-fix/prompts/planner.system.md`](non-code-files.md#file-examples-flow-packages-review-then--2578769650) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`examples/flow-packages/review-then-fix/prompts/reviewer.system.md`](non-code-files.md#file-examples-flow-packages-review-then--3b18a4ef6c) | markdown | — | 0 | 0 | 你是评审者。阅读共识点与分歧点，输出必须修的条目。 |
| [`examples/flow-packages/review-then-fix/schemas/discussion-consensus.v1.json`](non-code-files.md#file-examples-flow-packages-review-then--dc62202cbd) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties |
| [`examples/flow-packages/review-then-fix/schemas/mustfix-fix-report.v1.json`](non-code-files.md#file-examples-flow-packages-review-then--ad52f5d6cd) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties |
| [`examples/flow-packages/review-then-fix/schemas/mustfix-review.v1.json`](non-code-files.md#file-examples-flow-packages-review-then--41c6e55e92) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties |

<a id="platform-assistant-1fd7e05d39"></a>
## platform/assistant

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/assistant/__init__.py`](files/platform/assistant/__init__.py.md) | python | 18 | 0 | 0 | 平台助手（M6）。 |
| [`platform/assistant/guidance.py`](files/platform/assistant/guidance.py.md) | python | 242 | 8 | 0 | 助手转达的人类指导（M6 契约第 5 节、T3）。 |
| [`platform/assistant/prompt.py`](files/platform/assistant/prompt.py.md) | python | 62 | 1 | 0 | 平台助手的系统提示（M6 契约第 6 节、T4）。 |
| [`platform/assistant/propose.py`](files/platform/assistant/propose.py.md) | python | 268 | 5 | 0 | 助手的提议通道（M6 契约第 4 节）。 |
| [`platform/assistant/queries.py`](files/platform/assistant/queries.py.md) | python | 874 | 42 | 1 | 平台助手的只读查询工具（M6 契约第 3 节）。 |
| [`platform/assistant/session.py`](files/platform/assistant/session.py.md) | python | 427 | 22 | 3 | 平台助手的独立会话（M6 契约第 6 节、T4）。 |

<a id="platform-3c72abbe62"></a>
## platform

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/cli.py`](files/platform/cli.py.md) | python | 1328 | 37 | 1 | Model Cafe 平台命令行（M2 契约第 10 节）。 |
| [`platform/flowpkg.py`](files/platform/flowpkg.py.md) | python | 840 | 24 | 1 | flowpkg —— 工作流导出包：格式、sha256 清单与十项校验器（只用标准库，零依赖）。 |
| [`platform/gitops.py`](files/platform/gitops.py.md) | python | 829 | 27 | 4 | 项目初始化与版本基线。 |
| [`platform/maintenance.py`](files/platform/maintenance.py.md) | python | 613 | 19 | 0 | Workbench 维护工具：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。 |

<a id="platform-control-9af8440f6a"></a>
## platform/control

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/control/__init__.py`](files/platform/control/__init__.py.md) | python | 25 | 0 | 0 | control：控制面（Command API、审批、控制面服务）。 |
| [`platform/control/approvals.py`](files/platform/control/approvals.py.md) | python | 800 | 26 | 1 | 人工审批（M5 契约第 5、9、13.2、13.8 节）。 |
| [`platform/control/commands.py`](files/platform/control/commands.py.md) | python | 774 | 22 | 1 | 命令核心：规范化哈希、风险分类、命令状态机与 CommandStore（M5 契约第 3、4、9、13 节）。 |
| [`platform/control/executors.py`](files/platform/control/executors.py.md) | python | 571 | 21 | 0 | 执行器：把一条命令真的做掉（M5 契约第 7 节、13.10 与 13.13 节）。 |
| [`platform/control/revision.py`](files/platform/control/revision.py.md) | python | 300 | 16 | 1 | 目标 revision 读取器（M5 契约第 6 节与第 13.3 节）。 |
| [`platform/control/service.py`](files/platform/control/service.py.md) | python | 1135 | 48 | 3 | 控制面服务：Command API 的核心与零依赖 HTTP 薄壳（M5 契约第 8 节）。 |

<a id="platform-core-0bb2d123ee"></a>
## platform/core

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/core/__init__.py`](files/platform/core/__init__.py.md) | python | 32 | 0 | 0 | 平台核心包：事件中心、错误分类与 ID 生成（契约第 3、4、5 节）。 |
| [`platform/core/errors.py`](files/platform/core/errors.py.md) | python | 69 | 3 | 2 | 平台错误分类（契约第 4 节）。 |
| [`platform/core/events.py`](files/platform/core/events.py.md) | python | 822 | 32 | 3 | 事件中心：平台的事实源（契约第 3 节）。 |
| [`platform/core/ids.py`](files/platform/core/ids.py.md) | python | 75 | 3 | 0 | 平台 ID 生成（契约第 5 节）。 |
| [`platform/core/jsonschema.py`](files/platform/core/jsonschema.py.md) | python | 394 | 8 | 0 | 最小 JSON Schema 校验器（契约第 8.3 节）。 |
| [`platform/core/secrets.py`](files/platform/core/secrets.py.md) | python | 178 | 8 | 0 | 本机密钥读取（只在内存里注入子进程环境，绝不写文档／日志／命令行参数）。 |

<a id="platform-host-ed429436de"></a>
## platform/host

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/host/__init__.py`](files/platform/host/__init__.py.md) | python | 28 | 0 | 0 | 进程宿主与 JSON-RPC 对端（M2 T3）。 |
| [`platform/host/acp.py`](files/platform/host/acp.py.md) | python | 1155 | 48 | 4 | ACP 驱动：会话、事件落盘、原始帧日志区（契约第 9.1 节）。 |
| [`platform/host/dialects/__init__.py`](files/platform/host/dialects/__init__.py.md) | python | 130 | 11 | 1 | ACP dialect 注册表（契约第 9.2 节）。 |
| [`platform/host/dialects/claude.py`](files/platform/host/dialects/claude.py.md) | python | 19 | 0 | 1 | Claude Code 的 dialect 空骨架（M9-T4）。 |
| [`platform/host/dialects/codex.py`](files/platform/host/dialects/codex.py.md) | python | 19 | 0 | 1 | Codex 的 dialect 空骨架（M9-T4）。 |
| [`platform/host/dialects/kimi.py`](files/platform/host/dialects/kimi.py.md) | python | 270 | 11 | 1 | Kimi dialect：Kimi Code 2.10.0 上的 ACP 差异（契约第 9.2 节）。 |
| [`platform/host/dialects/mcode.py`](files/platform/host/dialects/mcode.py.md) | python | 515 | 20 | 1 | MCode dialect：MiniMax Code（mcode）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。 |
| [`platform/host/dialects/qoder.py`](files/platform/host/dialects/qoder.py.md) | python | 643 | 33 | 2 | Qoder CN dialect：Qoder CLI CN（qoderclicn）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。 |
| [`platform/host/dialects/zcode.py`](files/platform/host/dialects/zcode.py.md) | python | 40 | 7 | 1 | ZCode 的 dialect 占位（M9-T1）。 |
| [`platform/host/dsh.py`](files/platform/host/dsh.py.md) | python | 352 | 14 | 2 | DSH 一次性驱动（M9-T3，路线②）。 |
| [`platform/host/jsonrpc.py`](files/platform/host/jsonrpc.py.md) | python | 371 | 19 | 4 | JSON-RPC 对端：请求、通知、反向请求、错误归类。 |
| [`platform/host/proc.py`](files/platform/host/proc.py.md) | python | 391 | 20 | 3 | 进程宿主：显式 cwd 与 env、参数数组启动、stdout/stderr 并发读、四类超时、 |
| [`platform/host/zcode.py`](files/platform/host/zcode.py.md) | python | 600 | 23 | 2 | ZCode 专用驱动（M9-T1）：ZCode 不说 ACP，走自己的 v4 协议。 |

<a id="platform-mcp-940e24bdb9"></a>
## platform/mcp

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/mcp/assistant_server.py`](files/platform/mcp/assistant_server.py.md) | python | 797 | 18 | 1 | 零依赖 MCP stdio server：平台助手的只读工具。 |
| [`platform/mcp/submit_server.py`](files/platform/mcp/submit_server.py.md) | python | 370 | 15 | 0 | 零依赖 MCP stdio server：默认只提供一个"提交评审产物"的工具。 |

<a id="platform-profiles-c19b2360f5"></a>
## platform/profiles

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/profiles/dsh.json`](non-code-files.md#file-platform-profiles-dsh.json-8721d18ed8) | json | — | 0 | 0 | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |
| [`platform/profiles/kimi.json`](non-code-files.md#file-platform-profiles-kimi.json-228edaa39b) | json | — | 0 | 0 | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |
| [`platform/profiles/mcode.json`](non-code-files.md#file-platform-profiles-mcode.json-eda243ab75) | json | — | 0 | 0 | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |
| [`platform/profiles/qoder.json`](non-code-files.md#file-platform-profiles-qoder.json-d4058d7e30) | json | — | 0 | 0 | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |
| [`platform/profiles/zcode.json`](non-code-files.md#file-platform-profiles-zcode.json-22c6274f3e) | json | — | 0 | 0 | JSON 对象，顶层键：name、version、headless、command、modes、native_readonly、permission_channel、question_channel |

<a id="platform-providers-d643aacb22"></a>
## platform/providers

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/providers/__init__.py`](files/platform/providers/__init__.py.md) | python | 13 | 0 | 0 | provider 维度能力档案（M7 T1）。 |
| [`platform/providers/gates.py`](files/platform/providers/gates.py.md) | python | 354 | 15 | 0 | 四道闸的判定（M7 T2，契约第 4 节）。 |
| [`platform/providers/probe.py`](files/platform/providers/probe.py.md) | python | 766 | 22 | 0 | 四道闸的探针：实跑一次，收集证据（M7 T2，契约第 4 节）。 |
| [`platform/providers/profiles.py`](files/platform/providers/profiles.py.md) | python | 242 | 12 | 0 | provider 档案的读取与四道闸判定（M7 T1）。 |
| [`platform/providers/switch.py`](files/platform/providers/switch.py.md) | python | 382 | 8 | 0 | provider 切换的提议与留痕（M7 T3，契约第 5 节）。 |
| [`platform/providers/usage.py`](files/platform/providers/usage.py.md) | python | 224 | 7 | 0 | 按 (harness, provider, model) 三元组统计 Attempt 用量（M7-T4）。 |

<a id="platform-runner-19ef3d147a"></a>
## platform/runner

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/runner/__init__.py`](files/platform/runner/__init__.py.md) | python | 12 | 0 | 0 | runner：工作流的解析、三层状态机与后续的工头执行。 |
| [`platform/runner/artifacts.py`](files/platform/runner/artifacts.py.md) | python | 481 | 19 | 2 | 产物提交与不可变存储（契约第 8 节）。 |
| [`platform/runner/binding.py`](files/platform/runner/binding.py.md) | python | 160 | 3 | 2 | 本机绑定（契约第 6 节）。 |
| [`platform/runner/failmatrix.py`](files/platform/runner/failmatrix.py.md) | python | 492 | 11 | 2 | 失败矩阵（契约第 7 节）。 |
| [`platform/runner/flow.py`](files/platform/runner/flow.py.md) | python | 283 | 8 | 3 | 工作流解析：只认 M1 的 flow.json（format 为 cafe.flow）。 |
| [`platform/runner/mustfix.py`](files/platform/runner/mustfix.py.md) | python | 380 | 10 | 1 | mustFix 闭环（契约第 6 节；v6 第 5.4 节第 2 条）。 |
| [`platform/runner/preflight.py`](files/platform/runner/preflight.py.md) | python | 703 | 18 | 2 | 体检（契约第 7 节）：把工作流的能力要求与本机能力档案逐条比对。 |
| [`platform/runner/readonly.py`](files/platform/runner/readonly.py.md) | python | 638 | 20 | 0 | 只读裁决（M4 契约第 5 节；第 3 节关键拍板 2、3、4）。 |
| [`platform/runner/runner.py`](files/platform/runner/runner.py.md) | python | 3543 | 65 | 2 | 工头：按阶段表把一个工作流跑完（M3 契约第 9 节）。 |
| [`platform/runner/snapshot.py`](files/platform/runner/snapshot.py.md) | python | 509 | 18 | 1 | 工作区快照与比对（M4 契约第 4 节；第 3 节关键拍板 5、6、7）。 |
| [`platform/runner/state.py`](files/platform/runner/state.py.md) | python | 575 | 18 | 1 | 三层状态机：Run、Stage、Attempt（M3 契约第 5 节）。 |

<a id="platform-share-40bed3a8fd"></a>
## platform/share

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/share/__init__.py`](files/platform/share/__init__.py.md) | python | 14 | 0 | 0 | M8 分享：工作流包的导出与导入。 |
| [`platform/share/binding_diff.py`](files/platform/share/binding_diff.py.md) | python | 151 | 4 | 0 | 绑定差异：把「参考实现 → 本机推荐绑定」写成 unified diff（M8-T2）。 |
| [`platform/share/export.py`](files/platform/share/export.py.md) | python | 632 | 16 | 0 | 分享包导出（M8-T1）。 |
| [`platform/share/import_report.py`](files/platform/share/import_report.py.md) | python | 511 | 10 | 0 | 导入体检报告（M8-T2）。 |
| [`platform/share/trial.py`](files/platform/share/trial.py.md) | python | 233 | 4 | 0 | 试跑（M8-T3）：在临时目录里跑一个只读阶段，确认分享包在本机能通。 |

<a id="platform-sync-6592703812"></a>
## platform/sync

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/sync/__init__.py`](files/platform/sync/__init__.py.md) | python | 16 | 0 | 0 | Model Cafe 同步层：outbox 与传输（契约第 8 节）。 |
| [`platform/sync/outbox.py`](files/platform/sync/outbox.py.md) | python | 751 | 23 | 1 | Model Cafe outbox（契约第 8 节）。 |
| [`platform/sync/transport.py`](files/platform/sync/transport.py.md) | python | 144 | 6 | 4 | Model Cafe HTTP 传输（契约第 8.3 节）。 |

<a id="platform-web-6a62cca45a"></a>
## platform/web

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/web/event-viewer.html`](files/platform/web/event-viewer.html.md) | html | 1444 | 0 | 0 | HTML 页面：标题 事件时间线 · 平台事实源投影；元素 id 41 个；外链脚本 0 个。 |
| [`platform/web/workbench/css/agents.css`](files/platform/web/workbench/css/agents.css.md) | css | 148 | 0 | 0 | CSS 样式表：规则块约 65 个，CSS 变量约 29 个。 |
| [`platform/web/workbench/css/approvals.css`](files/platform/web/workbench/css/approvals.css.md) | css | 143 | 0 | 0 | CSS 样式表：规则块约 64 个，CSS 变量约 23 个。 |
| [`platform/web/workbench/css/assistant.css`](files/platform/web/workbench/css/assistant.css.md) | css | 180 | 0 | 0 | CSS 样式表：规则块约 56 个，CSS 变量约 26 个。 |
| [`platform/web/workbench/css/base.css`](files/platform/web/workbench/css/base.css.md) | css | 83 | 0 | 0 | CSS 样式表：规则块约 64 个，CSS 变量约 29 个。 |
| [`platform/web/workbench/css/binding.css`](files/platform/web/workbench/css/binding.css.md) | css | 150 | 0 | 0 | CSS 样式表：规则块约 44 个，CSS 变量约 24 个。 |
| [`platform/web/workbench/css/canvas.css`](files/platform/web/workbench/css/canvas.css.md) | css | 177 | 0 | 0 | CSS 样式表：规则块约 119 个，CSS 变量约 40 个。 |
| [`platform/web/workbench/css/components.css`](files/platform/web/workbench/css/components.css.md) | css | 320 | 0 | 0 | CSS 样式表：规则块约 250 个，CSS 变量约 47 个。 |
| [`platform/web/workbench/css/harness.css`](files/platform/web/workbench/css/harness.css.md) | css | 11 | 0 | 0 | CSS 样式表：规则块约 10 个，CSS 变量约 2 个。 |
| [`platform/web/workbench/css/inspector.css`](files/platform/web/workbench/css/inspector.css.md) | css | 213 | 0 | 0 | CSS 样式表：规则块约 61 个，CSS 变量约 26 个。 |
| [`platform/web/workbench/css/overview.css`](files/platform/web/workbench/css/overview.css.md) | css | 232 | 0 | 0 | CSS 样式表：规则块约 100 个，CSS 变量约 36 个。 |
| [`platform/web/workbench/css/providers.css`](files/platform/web/workbench/css/providers.css.md) | css | 48 | 0 | 0 | CSS 样式表：规则块约 50 个，CSS 变量约 18 个。 |
| [`platform/web/workbench/css/run.css`](files/platform/web/workbench/css/run.css.md) | css | 386 | 0 | 0 | CSS 样式表：规则块约 183 个，CSS 变量约 39 个。 |
| [`platform/web/workbench/css/share.css`](files/platform/web/workbench/css/share.css.md) | css | 93 | 0 | 0 | CSS 样式表：规则块约 90 个，CSS 变量约 31 个。 |
| [`platform/web/workbench/css/shell.css`](files/platform/web/workbench/css/shell.css.md) | css | 259 | 0 | 0 | CSS 样式表：规则块约 150 个，CSS 变量约 50 个。 |
| [`platform/web/workbench/css/system.css`](files/platform/web/workbench/css/system.css.md) | css | 38 | 0 | 0 | CSS 样式表：规则块约 37 个，CSS 变量约 20 个。 |
| [`platform/web/workbench/css/tokens.css`](files/platform/web/workbench/css/tokens.css.md) | css | 131 | 0 | 0 | CSS 样式表：规则块约 2 个，CSS 变量约 69 个。 |
| [`platform/web/workbench/index.html`](files/platform/web/workbench/index.html.md) | html | 73 | 0 | 0 | HTML 页面：标题 Model Cafe · Agent 协作工作台；元素 id 20 个；外链脚本 1 个。 |
| [`platform/web/workbench/js/app.js`](files/platform/web/workbench/js/app.js.md) | javascript | 541 | 19 | 0 | Model Cafe · Workbench 外壳：导航、顶栏、路由分发、全局命令与快捷键。 |
| [`platform/web/workbench/js/core/api.js`](files/platform/web/workbench/js/core/api.js.md) | javascript | 98 | 9 | 1 | API 客户端：统一错误、超时、取消与 GET 去重。 |
| [`platform/web/workbench/js/core/bus.js`](files/platform/web/workbench/js/core/bus.js.md) | javascript | 29 | 3 | 0 | 极简事件总线：视图之间只通过主题通信，不互相引用。 |
| [`platform/web/workbench/js/core/dom.js`](files/platform/web/workbench/js/core/dom.js.md) | javascript | 88 | 15 | 1 | DOM 工具：安全 HTML 模板、事件委托、常用查询。 |
| [`platform/web/workbench/js/core/format.js`](files/platform/web/workbench/js/core/format.js.md) | javascript | 198 | 17 | 0 | 格式化与展示工具。 |
| [`platform/web/workbench/js/core/harness.js`](files/platform/web/workbench/js/core/harness.js.md) | javascript | 15 | 2 | 0 | harness 探测与启动：启动台页面、侧栏与命令面板共用。 |
| [`platform/web/workbench/js/core/icons.js`](files/platform/web/workbench/js/core/icons.js.md) | javascript | 97 | 2 | 0 | 内联 SVG 图标集（24x24 线性图标，颜色跟随 currentColor）。 |
| [`platform/web/workbench/js/core/keys.js`](files/platform/web/workbench/js/core/keys.js.md) | javascript | 224 | 15 | 0 | 全局快捷键：单键、组合键（mod = ⌘/Ctrl）与两段式序列（g o）。 |
| [`platform/web/workbench/js/core/live.js`](files/platform/web/workbench/js/core/live.js.md) | javascript | 77 | 6 | 0 | 实时事件流（SSE）：事件是事实源，页面只是投影。 |
| [`platform/web/workbench/js/core/palette.js`](files/platform/web/workbench/js/core/palette.js.md) | javascript | 211 | 9 | 0 | 命令面板（⌘K）：所有页面、对象与动作都能在这里搜到并执行。 |
| [`platform/web/workbench/js/core/parts.js`](files/platform/web/workbench/js/core/parts.js.md) | javascript | 121 | 15 | 0 | 共享展示部件：各视图用它们拼页面，保证视觉与交互一致。 |
| [`platform/web/workbench/js/core/router.js`](files/platform/web/workbench/js/core/router.js.md) | javascript | 73 | 8 | 0 | 哈希路由：#/runs/run_x?tab=timeline。支持 :param 占位。 |
| [`platform/web/workbench/js/core/state.js`](files/platform/web/workbench/js/core/state.js.md) | javascript | 53 | 8 | 0 | 全局共享状态：只放跨视图都要用的东西，视图私有状态留在各自模块里。 |
| [`platform/web/workbench/js/core/ui.js`](files/platform/web/workbench/js/core/ui.js.md) | javascript | 286 | 16 | 0 | 弹层、抽屉、确认框、提示条与全局忙碌指示。 |
| [`platform/web/workbench/js/views/agents.js`](files/platform/web/workbench/js/views/agents.js.md) | javascript | 851 | 36 | 0 | Agent 值班台：从事件流重建 Agent Attempt 卡片（活跃 / 等待人类 / 已结束），live:batch 到达时局部更新。 |
| [`platform/web/workbench/js/views/approvals.js`](files/platform/web/workbench/js/views/approvals.js.md) | javascript | 1184 | 45 | 0 | 审批收件箱：L2 命令的人类审批、已批准待执行与命令账本。 |
| [`platform/web/workbench/js/views/assistant.js`](files/platform/web/workbench/js/views/assistant.js.md) | javascript | 907 | 33 | 0 | 工作台助手侧栏：只读查询、只提议不批准；对话历史存 localStorage。 |
| [`platform/web/workbench/js/views/binding.js`](files/platform/web/workbench/js/views/binding.js.md) | javascript | 1296 | 48 | 0 | 本机绑定矩阵弹窗：角色 × (harness, provider, model)，本机 harness 检测、模型候选与探测、L2 保存审批。 |
| [`platform/web/workbench/js/views/canvas.js`](files/platform/web/workbench/js/views/canvas.js.md) | javascript | 1130 | 51 | 0 | 画布 v2：滚轮平移、⌘/Ctrl+滚轮缩放、拖空白处平移、Shift+拖框选、端口拖线、撤销重做、 |
| [`platform/web/workbench/js/views/editor.js`](files/platform/web/workbench/js/views/editor.js.md) | javascript | 702 | 36 | 0 | 编辑器模型：工作流详情的可编辑状态、撤销重做、保存/校验/导出/复制、角色与文件编辑。 |
| [`platform/web/workbench/js/views/harness.js`](files/platform/web/workbench/js/views/harness.js.md) | javascript | 161 | 5 | 0 | Harness 启动台：每次打开自动探测本机 CLI，一键在终端里拉起。 |
| [`platform/web/workbench/js/views/inspector.js`](files/platform/web/workbench/js/views/inspector.js.md) | javascript | 2055 | 50 | 0 | 节点属性面板：工作流级信息 + 五种节点类型的字段编辑。 |
| [`platform/web/workbench/js/views/overview.js`](files/platform/web/workbench/js/views/overview.js.md) | javascript | 968 | 44 | 0 | 总览：回答「现在需要你处理什么」——先行动清单，再快速开始、本机就绪度与最近活动。 |
| [`platform/web/workbench/js/views/providers.js`](files/platform/web/workbench/js/views/providers.js.md) | javascript | 805 | 28 | 0 | Provider 与四道闸：按 harness 分组展示档案、四道闸状态、模型探测、本机发现与用量归属。 |
| [`platform/web/workbench/js/views/runmodal.js`](files/platform/web/workbench/js/views/runmodal.js.md) | javascript | 801 | 28 | 0 | 发起运行弹窗：选项目/绑定、外部输入、体检、发起 L2 运行命令并按审批卡批准/拒绝。 |
| [`platform/web/workbench/js/views/runs.js`](files/platform/web/workbench/js/views/runs.js.md) | javascript | 1816 | 73 | 0 | 运行控制台：顶部运行概览 + 左侧运行列表 · 中间实时事件流 · 右侧检视器（阶段 / 产物 / 命令 / 指导）。 |
| [`platform/web/workbench/js/views/share.js`](files/platform/web/workbench/js/views/share.js.md) | javascript | 1149 | 36 | 0 | 分享 / 导入 / 迁移：三段式向导（① 导出 → ② 选包 → ③ 体检安装）+ 改绑计划。 |
| [`platform/web/workbench/js/views/system.js`](files/platform/web/workbench/js/views/system.js.md) | javascript | 562 | 21 | 0 | 系统与档案：工作区信息、运行约束、完整性巡检（事件链 + 项目基线）、harness 能力档案表、事件统计。 |
| [`platform/web/workbench/js/views/workflows.js`](files/platform/web/workbench/js/views/workflows.js.md) | javascript | 595 | 20 | 0 | 工作流：库（卡片网格、搜索、排序、新建 / 复制 / 删除）与编辑器外壳 |

<a id="platform-workbench-3a62ea9c2d"></a>
## platform/workbench

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`platform/workbench/__init__.py`](files/platform/workbench/__init__.py.md) | python | 10 | 0 | 0 | Model Cafe Workbench：各家 harness 之上的本地 Agent 协作工作台。 |
| [`platform/workbench/app.py`](files/platform/workbench/app.py.md) | python | 4625 | 148 | 2 | Workbench 业务层：工作流编辑/运行/分享/迁移 + 跨 harness 协作投影。 |
| [`platform/workbench/demo_harness.py`](files/platform/workbench/demo_harness.py.md) | python | 339 | 8 | 0 | 离线演练 harness（Workbench 内置模拟器，不是真实模型）。 |
| [`platform/workbench/launcher.py`](files/platform/workbench/launcher.py.md) | python | 170 | 7 | 0 | Model Cafe 双击启动器共用逻辑（.command 与 Model Cafe.app 共用同一段实现）。 |
| [`platform/workbench/server.py`](files/platform/workbench/server.py.md) | python | 740 | 29 | 3 | Workbench 本地 HTTP 服务（零依赖）。 |

<a id="tasks-55d8727a05"></a>
## tasks

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`tasks/m2/T1-events.md`](non-code-files.md#file-tasks-m2-T1-events.md-66d6fbbf91) | markdown | — | 0 | 0 | T1 事件中心（平台事实源）：实现事件中心：平台全局 seq、SQLite 事实源加 JSONL 镜像、限大小、脱敏、校验。这是整个平台的事实源，页面与 Agent 卡片都只是它的投影。 |
| [`tasks/m2/T2-gitops.md`](non-code-files.md#file-tasks-m2-T2-gitops.md-762f909a7e) | markdown | — | 0 | 0 | T2 项目 git 基线：实现项目初始化与版本基线：检测是否已是仓库、不是就 init 并写 .gitignore 与基线提交、记录 baselinecommit 与 dirtypaths、worktree 与冻结 tag。 |
| [`tasks/m2/T3-host.md`](non-code-files.md#file-tasks-m2-T3-host.md-172f884cf6) | markdown | — | 0 | 0 | T3 进程宿主与 JSON-RPC：实现进程宿主（启动、并发读、四类超时、取消与进程组终止、退出记录）和 JSON-RPC 对端（请求、通知、反向请求、错误归类）。 |
| [`tasks/m2/T4-acp.md`](non-code-files.md#file-tasks-m2-T4-acp.md-8b07380203) | markdown | — | 0 | 0 | T4 ACP 驱动、Kimi dialect、CLI 与 M2 自验：T1、T2、T3 已完成并通过验收，实现位置： |
| [`tasks/m3/T1-flow-state.md`](non-code-files.md#file-tasks-m3-T1-flow-state.md-b54c9b280b) | markdown | — | 0 | 0 | T1 工头骨架：工作流解析与三层状态机：实现工作流解析（只认 M1 的 flow.json）与三层状态机（Run、Stage、Attempt），并给 EventStore 加一个同事务写入的入口。 |
| [`tasks/m3/T2-binding-preflight.md`](non-code-files.md#file-tasks-m3-T2-binding-preflight.md-0831b792fe) | markdown | — | 0 | 0 | T2 本机绑定与体检：实现本机绑定（platform.toml，标准库 tomllib）与体检（把工作流的能力要求与能力档案逐条比对）。 |
| [`tasks/m3/T3-artifacts.md`](non-code-files.md#file-tasks-m3-T3-artifacts.md-7be1e9cfa2) | markdown | — | 0 | 0 | T3 产物提交与提交通道：实现产物提交（临时区、校验、不可变存储、sha256 登记），把最小 JSON Schema 校验器抽成独立模块，并把 MCP 提交服务器泛化成可按阶段规格暴露工具——同时保持 M1 行为一字不变。 |
| [`tasks/m3/T4-runner.md`](non-code-files.md#file-tasks-m3-T4-runner.md-cd8bd8ee56) | markdown | — | 0 | 0 | T4 工头接线、platform run 与 M3 自验：T1、T2、T3 已完成并通过主会话验收。开工前先跑这四条并把输出贴进报告： |
| [`tasks/m4/T1-readonly.md`](non-code-files.md#file-tasks-m4-T1-readonly.md-75b61e768e) | markdown | — | 0 | 0 | T1 只读强制：快照比对与权限裁决：M3 已验收。开工前先跑这三条确认没坏，并把输出贴进报告： |
| [`tasks/m4/T2-mustfix.md`](non-code-files.md#file-tasks-m4-T2-mustfix.md-e859da8527) | markdown | — | 0 | 0 | T2 mustFix 闭环：M3 已验收。开工前先跑 python3 tests/testm3artifacts.py 与 python3 tests/testevents.py 确认没坏。 |
| [`tasks/m4/T3-failmatrix.md`](non-code-files.md#file-tasks-m4-T3-failmatrix.md-53cec6c243) | markdown | — | 0 | 0 | T3 失败矩阵：M3 已验收。开工前先跑 python3 tests/testevents.py 确认没坏。 |
| [`tasks/m4/T4-outbox.md`](non-code-files.md#file-tasks-m4-T4-outbox.md-98f3b8bdda) | markdown | — | 0 | 0 | T4 Model Cafe outbox：M3 已验收。开工前先跑 python3 tests/testevents.py 确认没坏。 |
| [`tasks/m4/T5-integration.md`](non-code-files.md#file-tasks-m4-T5-integration.md-9b70fc112b) | markdown | — | 0 | 0 | T5 接线与 M4 自验：T1、T2、T3、T4 已完成。开工前先跑这八条并把输出贴进报告： |
| [`tasks/m5/T1-commands.md`](non-code-files.md#file-tasks-m5-T1-commands.md-476ee22d9d) | markdown | — | 0 | 0 | T1 命令核心：M4 的四块实现与 T5a／T5b／T5c 三块接线已验收。开工前先跑这四条并把输出贴进报告： |
| [`tasks/m5/T2-approvals-revision.md`](non-code-files.md#file-tasks-m5-T2-approvals-revision.md-e23b4d745e) | markdown | — | 0 | 0 | T2 审批与 revision：T1 已验收（platform/control/commands.py 可用，control.commands.canonicaljson 可导入）。开工前先跑这五条并把输出贴进报告： |
| [`tasks/m5/T3-service-executors.md`](non-code-files.md#file-tasks-m5-T3-service-executors.md-988fb04a54) | markdown | — | 0 | 0 | T3 控制面、执行器与工头取消：T1、T2 已验收。开工前先跑这六条并把输出贴进报告： |
| [`tasks/m5/T4-selfcheck.md`](non-code-files.md#file-tasks-m5-T4-selfcheck.md-fa3b1d9126) | markdown | — | 0 | 0 | T4 M5 自验：T1、T2、T3 已验收。开工前先跑这三条并把输出贴进报告： |
| [`tasks/m6/T1-readonly-tools.md`](non-code-files.md#file-tasks-m6-T1-readonly-tools.md-2e9a3fbe70) | markdown | — | 0 | 0 | T1 助手的只读工具：M5 的 T1（命令核心）与 T2（审批与 revision）已验收。开工前先跑这五条并把输出贴进报告： |
| [`tasks/m6/T2-propose.md`](non-code-files.md#file-tasks-m6-T2-propose.md-a81db94bde) | markdown | — | 0 | 0 | T2 propose_platform_command 与助手身份：M6-T1（只读工具）与 M5 的 T1／T2／T3 已验收。开工前先跑这六条并把输出贴进报告： |
| [`tasks/m6/T3-guidance.md`](non-code-files.md#file-tasks-m6-T3-guidance.md-44056fa3ff) | markdown | — | 0 | 0 | T3 派发三档（queue 档落地）：T1、T2 已验收，M5 全部收官。开工前先跑这七条并把输出贴进报告： |
| [`tasks/m6/T4-session.md`](non-code-files.md#file-tasks-m6-T4-session.md-aab311c8ce) | markdown | — | 0 | 0 | T4 助手会话：T1、T2、T3 已验收。开工前先跑这六条并把输出贴进报告： |
| [`tasks/m6/T5-selfcheck.md`](non-code-files.md#file-tasks-m6-T5-selfcheck.md-71416927ce) | markdown | — | 0 | 0 | T5 M6 自验：T1–T4 全部验收。开工前先跑这七条并把输出贴进报告： |
| [`tasks/m7/T1-profiles.md`](non-code-files.md#file-tasks-m7-T1-profiles.md-66ebe5c0f1) | markdown | — | 0 | 0 | T1 provider 档案与体检接线：M6 收官。开工前先跑这五条并把输出贴进报告： |
| [`tasks/m7/T2-gates.md`](non-code-files.md#file-tasks-m7-T2-gates.md-4266964a31) | markdown | — | 0 | 0 | T2 四道闸：判定与探针：T1 已验收。开工前先跑这四条并把输出贴进报告： |
| [`tasks/m7/T3-switch.md`](non-code-files.md#file-tasks-m7-T3-switch.md-33df910835) | markdown | — | 0 | 0 | T3 切换与留痕：T1、T2 已验收。开工前先跑这六条并把输出贴进报告： |
| [`tasks/m7/T4-usage.md`](non-code-files.md#file-tasks-m7-T4-usage.md-142c5ec2f6) | markdown | — | 0 | 0 | T4 归因与统计：T1、T2、T6 已验收。开工前先跑这五条并把输出贴进报告： |
| [`tasks/m7/T5-selfcheck.md`](non-code-files.md#file-tasks-m7-T5-selfcheck.md-a1322efbe9) | markdown | — | 0 | 0 | T5 M7 自验：T1–T4 全部验收。开工前先跑这六条并把输出贴进报告： |
| [`tasks/m7/T6-session-config.md`](non-code-files.md#file-tasks-m7-T6-session-config.md-790bf78523) | markdown | — | 0 | 0 | M7-T6 会话配置项：把绑定里的模型真正应用到会话：日期：2026-12-11　派发：主会话　实现：子代理（minimax/MiniMax-M3.1-Flash） |
| [`tasks/m8/T1-export.md`](non-code-files.md#file-tasks-m8-T1-export.md-0d6aaaf4d4) | markdown | — | 0 | 0 | T1 导出分享包：M7 收官。开工前先跑这四条并把输出贴进报告： |
| [`tasks/m8/T2-import.md`](non-code-files.md#file-tasks-m8-T2-import.md-251fd7cb7c) | markdown | — | 0 | 0 | T2 导入体检报告与绑定 diff：T1 已验收。开工前先跑这五条并把输出贴进报告： |
| [`tasks/m8/T3-trial.md`](non-code-files.md#file-tasks-m8-T3-trial.md-3d622a73ca) | markdown | — | 0 | 0 | T3 试跑：T1、T2 已验收。开工前先跑这五条并把输出贴进报告： |
| [`tasks/m8/T4-selfcheck.md`](non-code-files.md#file-tasks-m8-T4-selfcheck.md-5140725636) | markdown | — | 0 | 0 | T4 M8 自验：T1–T3 全部验收。开工前先跑这六条并把输出贴进报告： |
| [`tasks/m9/T1-zcode.md`](non-code-files.md#file-tasks-m9-T1-zcode.md-5022822cc5) | markdown | — | 0 | 0 | T1 ZCode 专用驱动：M8 收官。开工前先跑这四条并把输出贴进报告： |
| [`tasks/m9/T2-dialects.md`](non-code-files.md#file-tasks-m9-T2-dialects.md-d05c2dc717) | markdown | — | 0 | 0 | T2 Qoder CN 与 MCode 的 ACP dialect：T1 已验收。开工前先跑这四条并把输出贴进报告： |
| [`tasks/m9/T3-dsh.md`](non-code-files.md#file-tasks-m9-T3-dsh.md-cbc693397d) | markdown | — | 0 | 0 | T3 DSH 一次性驱动：T1、T2 已验收。开工前先跑这四条并把输出贴进报告： |
| [`tasks/m9/T4-matrix.md`](non-code-files.md#file-tasks-m9-T4-matrix.md-90c4ddfc3f) | markdown | — | 0 | 0 | T4 能力档案与实测矩阵：T1、T2、T3 已验收。开工前先跑这五条并把输出贴进报告： |
| [`tasks/m9/T5-selfcheck.md`](non-code-files.md#file-tasks-m9-T5-selfcheck.md-1c2bcc2146) | markdown | — | 0 | 0 | T5 M9 自验：T1–T4 全部验收。开工前先跑这六条并把输出贴进报告： |

<a id="tests-04d13fd0aa"></a>
## tests

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`tests/m2_selfcheck.py`](files/tests/m2_selfcheck.py.md) | python | 549 | 14 | 0 | M2 自验脚本（契约第 11 节）。 |
| [`tests/m3_selfcheck.py`](files/tests/m3_selfcheck.py.md) | python | 798 | 14 | 0 | M3 自验脚本（契约第 10 节）。 |
| [`tests/m4_selfcheck.py`](files/tests/m4_selfcheck.py.md) | python | 1404 | 41 | 7 | M4 自验脚本（契约第 11 节）。 |
| [`tests/m5_selfcheck.py`](files/tests/m5_selfcheck.py.md) | python | 592 | 14 | 0 | M5 自验（契约五步）。运行：python3 tests/m5_selfcheck.py [--clean] |
| [`tests/m7_selfcheck.py`](files/tests/m7_selfcheck.py.md) | python | 356 | 12 | 2 | M7 自验（契约六步）。运行：python3 tests/m7_selfcheck.py [--clean] |
| [`tests/m8_selfcheck.py`](files/tests/m8_selfcheck.py.md) | python | 365 | 17 | 2 | M8 自验（契约第 7 节）：导出、导入报告、推荐、绑定 diff、试跑、跨机器模拟。 |
| [`tests/m9_selfcheck.py`](files/tests/m9_selfcheck.py.md) | python | 379 | 11 | 0 | M9 自验（契约六步）。运行：python3 tests/m9_selfcheck.py [--clean] |
| [`tests/test_acp.py`](files/tests/test_acp.py.md) | python | 711 | 29 | 6 | T4 ACP 驱动验收测试（契约第 9.1 节）。 |
| [`tests/test_core_secrets.py`](files/tests/test_core_secrets.py.md) | python | 134 | 11 | 1 | core.secrets 密钥读取测试：来源顺序、文件解析、MiniMax Code 配置窄解析、不泄露值。 |
| [`tests/test_events.py`](files/tests/test_events.py.md) | python | 492 | 25 | 6 | 事件中心验收测试（契约第 3、4、5 节）。 |
| [`tests/test_flowpkg.py`](files/tests/test_flowpkg.py.md) | python | 176 | 15 | 2 | flowpkg 验收测试：合法包必须通过；故意写错的包必须被十项校验逐条抓出来。 |
| [`tests/test_gitops.py`](files/tests/test_gitops.py.md) | python | 316 | 14 | 1 | git 基线模块验收测试（契约 6.3 / 任务书 T2 验收 8 项）。 |
| [`tests/test_m3_artifacts.py`](files/tests/test_m3_artifacts.py.md) | python | 412 | 40 | 2 | 产物提交与最小 JSON Schema 校验器的验收测试（契约第 8.2、8.3 节）。 |
| [`tests/test_m3_flow.py`](files/tests/test_m3_flow.py.md) | python | 168 | 12 | 2 | 工作流解析验收测试（M3 契约第 4 节）。 |
| [`tests/test_m3_preflight.py`](files/tests/test_m3_preflight.py.md) | python | 351 | 21 | 3 | 本机绑定与体检验收测试（契约第 6、7 节；任务书 T2 验收 8 项）。 |
| [`tests/test_m3_state.py`](files/tests/test_m3_state.py.md) | python | 431 | 28 | 1 | 三层状态机验收测试（M3 契约第 5 节）。 |
| [`tests/test_m4_failmatrix.py`](files/tests/test_m4_failmatrix.py.md) | python | 422 | 36 | 5 | 失败矩阵的验收测试（契约第 7 节）。 |
| [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md) | python | 832 | 51 | 18 | M4 接线单测（T5c：mustFix 门禁与 outbox）。 |
| [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md) | python | 328 | 16 | 10 | M4 四项遗留的专项回归测试。 |
| [`tests/test_m4_mustfix.py`](files/tests/test_m4_mustfix.py.md) | python | 314 | 35 | 4 | mustFix 闭环的验收测试（契约第 6 节；v6 第 5.4 节第 2 条）。 |
| [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md) | python | 718 | 43 | 8 | M4 outbox 验收测试（契约第 8.5 节）。 |
| [`tests/test_m4_preflight.py`](files/tests/test_m4_preflight.py.md) | python | 442 | 28 | 6 | 体检的只读两档（契约第 3 节第 17 条）。 |
| [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md) | python | 405 | 57 | 8 | 只读裁决验收测试（M4 契约第 5 节）。 |
| [`tests/test_m4_snapshot.py`](files/tests/test_m4_snapshot.py.md) | python | 330 | 41 | 5 | 只读快照验收测试（M4 契约第 4 节）。 |
| [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md) | python | 652 | 47 | 15 | M4 接线单测（T5a：run 记录先建 / 只读三层 / 失败矩阵）。 |
| [`tests/test_m5_approvals.py`](files/tests/test_m5_approvals.py.md) | python | 726 | 59 | 3 | 审批与 revision 验收测试（M5 契约第 5、6、9、13.3、13.8 节）。 |
| [`tests/test_m5_commands.py`](files/tests/test_m5_commands.py.md) | python | 508 | 40 | 1 | 命令核心验收测试（M5 契约第 3、4、9、13 节）。 |
| [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md) | python | 1505 | 107 | 14 | 控制面、执行器与工头取消的验收测试（M5 契约第 7、8、9、13 节）。 |
| [`tests/test_m6_guidance.py`](files/tests/test_m6_guidance.py.md) | python | 324 | 26 | 7 | M6-T3 派发三档（queue 档）：人类指导的排队、注入与过期。 |
| [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md) | python | 946 | 53 | 13 | 助手的提议通道与助手身份的验收测试（M6 契约第 4 节 / T2 任务书）。 |
| [`tests/test_m6_queries.py`](files/tests/test_m6_queries.py.md) | python | 983 | 60 | 4 | 平台助手的只读工具验收测试（M6 契约第 3 节）。 |
| [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md) | python | 378 | 28 | 8 | M6-T4 助手会话的测试（不起真实 harness；真实 Kimi 一轮默认跳过）。 |
| [`tests/test_m7_config_option.py`](files/tests/test_m7_config_option.py.md) | python | 642 | 35 | 7 | M7-T6 会话配置项：把绑定里的模型真正应用到会话（离线单测）。 |
| [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md) | python | 675 | 47 | 8 | M7 T2 验收测试：四道闸的判定与探针的证据形状。 |
| [`tests/test_m7_profiles.py`](files/tests/test_m7_profiles.py.md) | python | 396 | 36 | 7 | M7 T1 验收测试：provider 档案与体检接线。 |
| [`tests/test_m7_switch.py`](files/tests/test_m7_switch.py.md) | python | 665 | 30 | 6 | M7 T3 验收测试：切换提议（不写盘）与切换留痕。 |
| [`tests/test_m7_usage.py`](files/tests/test_m7_usage.py.md) | python | 253 | 19 | 3 | M7-T4 归因与统计的测试。 |
| [`tests/test_m8_export.py`](files/tests/test_m8_export.py.md) | python | 503 | 45 | 7 | M8-T1 导出分享包的验收测试。 |
| [`tests/test_m8_import.py`](files/tests/test_m8_import.py.md) | python | 242 | 20 | 7 | M8-T2 导入体检报告与绑定 diff 的测试。 |
| [`tests/test_m8_trial.py`](files/tests/test_m8_trial.py.md) | python | 171 | 11 | 3 | M8-T3 试跑的测试（桩会话；真实 Kimi 一轮按额度跳过）。 |
| [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md) | python | 574 | 40 | 11 | T2 Qoder CN 与 MCode 的 ACP dialect 验收测试（M9 契约第 4 节）。 |
| [`tests/test_m9_dsh.py`](files/tests/test_m9_dsh.py.md) | python | 193 | 12 | 2 | M9-T3 DSH 一次性驱动的测试（不起真实 DSH）。 |
| [`tests/test_m9_matrix.py`](files/tests/test_m9_matrix.py.md) | python | 163 | 13 | 5 | M9-T4 能力档案与能力矩阵的测试。 |
| [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md) | python | 334 | 15 | 8 | M9-T1 ZCode 专用驱动的测试（用假 ZCode 服务器，不起真实进程）。 |
| [`tests/test_maintenance.py`](files/tests/test_maintenance.py.md) | python | 150 | 5 | 1 | 维护工具验收：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。 |
| [`tests/test_model_cafe.py`](files/tests/test_model_cafe.py.md) | python | 242 | 8 | 1 | Model Cafe 零依赖验收测试。 |
| [`tests/test_proc.py`](files/tests/test_proc.py.md) | python | 504 | 27 | 3 | T3 进程宿主与 JSON-RPC 对端验收测试。 |
| [`tests/test_submit_server.py`](files/tests/test_submit_server.py.md) | python | 378 | 29 | 6 | MCP 提交服务器验收测试（契约第 8.4 节 + M1 行为回归）。 |
| [`tests/test_workbench.py`](files/tests/test_workbench.py.md) | python | 1539 | 35 | 10 | Workbench 端到端验收测试（零第三方依赖，HTTP + 真实本地管线）。 |

<a id="tests-probes-f9902e775c"></a>
## tests/probes

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`tests/probes/_tmp_perm.py`](files/tests/probes/_tmp_perm.py.md) | python | 29 | 0 | 0 | 代码文件（python） |
| [`tests/probes/acp-mcp-probe.mjs`](files/tests/probes/acp-mcp-probe.mjs.md) | javascript | 156 | 4 | 0 | 用法: node acp-mcp-probe.mjs <cmd> [args...] |
| [`tests/probes/artifacts_spotcheck.py`](files/tests/probes/artifacts_spotcheck.py.md) | python | 499 | 7 | 1 | M3-T3 独立抽查：JSON Schema 校验器、产物不可变存储、提交通道泛化。 |
| [`tests/probes/dsh_cred_scan.py`](files/tests/probes/dsh_cred_scan.py.md) | python | 31 | 0 | 0 | 扫描 ~/.dsh 下与凭据相关的字段名，只报告字段名、是否非空、长度，绝不打印值。 |
| [`tests/probes/failmatrix_spotcheck.py`](files/tests/probes/failmatrix_spotcheck.py.md) | python | 121 | 1 | 0 | M4-T3 独立抽查：失败矩阵。 |
| [`tests/probes/flow_state_spotcheck.py`](files/tests/probes/flow_state_spotcheck.py.md) | python | 401 | 10 | 0 | M3-T1 独立抽查：工作流解析与三层状态机。 |
| [`tests/probes/gate_outbox_spotcheck.py`](files/tests/probes/gate_outbox_spotcheck.py.md) | python | 545 | 25 | 5 | 主会话独立抽查：mustFix 门禁接线与 outbox（对着真实 server.py 跑）。 |
| [`tests/probes/gitignore_spotcheck.py`](files/tests/probes/gitignore_spotcheck.py.md) | python | 77 | 2 | 0 | 独立抽查 .gitignore 口径：平台只在自己初始化的仓库里写；已是仓库一律不碰，只登记缺失项。 |
| [`tests/probes/host_harness.py`](files/tests/probes/host_harness.py.md) | python | 78 | 5 | 0 | M2 进程宿主独立抽查用的假 harness，六种模式。只用标准库。 |
| [`tests/probes/host_spotcheck.py`](files/tests/probes/host_spotcheck.py.md) | python | 163 | 6 | 0 | 进程宿主与 JSON-RPC 的独立抽查（不采信子代理自己的测试）。 |
| [`tests/probes/m3_real_mutation.py`](files/tests/probes/m3_real_mutation.py.md) | python | 172 | 9 | 0 | 对 m3_real_spotcheck.py 做变异测试：每种变异一个独立进程，跑在数据副本上。 |
| [`tests/probes/m3_real_spotcheck.py`](files/tests/probes/m3_real_spotcheck.py.md) | python | 360 | 6 | 0 | M3 真实运行的独立复核（主会话写，不复用 tests/m3_selfcheck.py 的任何判定代码）。 |
| [`tests/probes/m3_run_verify.py`](files/tests/probes/m3_run_verify.py.md) | python | 281 | 2 | 0 | M3 真实运行的独立复核：不采信自验脚本，自己读运行数据重算。 |
| [`tests/probes/m4_leftovers_mutation.py`](files/tests/probes/m4_leftovers_mutation.py.md) | python | 250 | 3 | 0 | M4 四项遗留抽查的变异测试：确认抽查真的咬得住。 |
| [`tests/probes/m4_leftovers_spotcheck.py`](files/tests/probes/m4_leftovers_spotcheck.py.md) | python | 454 | 15 | 5 | M4 四项遗留的独立抽查（主会话自写，不采信子代理报告与测试文件结论）。 |
| [`tests/probes/m4_selfcheck_mutation.py`](files/tests/probes/m4_selfcheck_mutation.py.md) | python | 135 | 2 | 0 | M4 独立核查的变异测试：确认 tests/probes/m4_selfcheck_verify.py 咬得住真实证据。 |
| [`tests/probes/m4_selfcheck_verify.py`](files/tests/probes/m4_selfcheck_verify.py.md) | python | 189 | 3 | 0 | M4-T5d 独立核查：不看自验脚本自己的结论，只从真实事件库里复核 M4 的完成标志。 |
| [`tests/probes/m5_approvals_mutation.py`](files/tests/probes/m5_approvals_mutation.py.md) | python | 71 | 2 | 0 | 对 m5_approvals_spotcheck.py 做变异测试：每种变异独立进程，必须让抽查非 0 退出。 |
| [`tests/probes/m5_approvals_spotcheck.py`](files/tests/probes/m5_approvals_spotcheck.py.md) | python | 379 | 6 | 0 | M5-T2 独立抽查：审批与 revision。 |
| [`tests/probes/m5_commands_mutation.py`](files/tests/probes/m5_commands_mutation.py.md) | python | 77 | 2 | 0 | 对 m5_commands_spotcheck.py 做变异测试。 |
| [`tests/probes/m5_commands_spotcheck.py`](files/tests/probes/m5_commands_spotcheck.py.md) | python | 341 | 8 | 1 | M5-T1 独立抽查：Command API 的命令核心。 |
| [`tests/probes/m5_service_mutation.py`](files/tests/probes/m5_service_mutation.py.md) | python | 131 | 2 | 0 | M5-T3 变异测试：确认 tests/probes/m5_service_spotcheck.py 咬得住实现。 |
| [`tests/probes/m5_service_spotcheck.py`](files/tests/probes/m5_service_spotcheck.py.md) | python | 456 | 17 | 1 | M5-T3 独立抽查：控制面、五个执行器与工头取消。 |
| [`tests/probes/m6_guidance_mutation.py`](files/tests/probes/m6_guidance_mutation.py.md) | python | 104 | 1 | 0 | M6-T3 独立抽查的变异测试。只改 platform/ 的临时副本，每种变异独立进程。 |
| [`tests/probes/m6_guidance_spotcheck.py`](files/tests/probes/m6_guidance_spotcheck.py.md) | python | 309 | 10 | 2 | M6-T3 独立抽查（主会话自写）：人类指导的 queue 档。 |
| [`tests/probes/m6_propose_mutation.py`](files/tests/probes/m6_propose_mutation.py.md) | python | 121 | 1 | 0 | M6-T2 独立抽查的变异测试：确认抽查真的咬得住「助手只提议不批准」这条边界。 |
| [`tests/probes/m6_propose_spotcheck.py`](files/tests/probes/m6_propose_spotcheck.py.md) | python | 344 | 12 | 0 | M6-T2 独立抽查（主会话自写，不看子代理的测试文件与报告）。 |
| [`tests/probes/m6_queries_mutation.py`](files/tests/probes/m6_queries_mutation.py.md) | python | 103 | 2 | 0 | 对 m6_queries_spotcheck.py 做变异测试：每种变异一个独立进程。 |
| [`tests/probes/m6_queries_spotcheck.py`](files/tests/probes/m6_queries_spotcheck.py.md) | python | 612 | 14 | 1 | M6-T1 助手只读工具的独立抽查（主会话写）。 |
| [`tests/probes/m6_session_mutation.py`](files/tests/probes/m6_session_mutation.py.md) | python | 104 | 1 | 0 | M6-T4 独立抽查的变异测试（只改 platform/ 的临时副本，每种独立进程）。 |
| [`tests/probes/m6_session_spotcheck.py`](files/tests/probes/m6_session_spotcheck.py.md) | python | 366 | 17 | 1 | M6-T4 独立抽查（主会话自写）：助手会话。 |
| [`tests/probes/m7_config_option_mutation.py`](files/tests/probes/m7_config_option_mutation.py.md) | python | 174 | 15 | 0 | M7 配置项证据抽查的变异测试（主会话）。 |
| [`tests/probes/m7_config_option_probe.py`](files/tests/probes/m7_config_option_probe.py.md) | python | 258 | 6 | 0 | 实测 Kimi 2.10.0 接受哪种 session/set_config_option 参数形状（只读实验）。 |
| [`tests/probes/m7_config_option_spotcheck.py`](files/tests/probes/m7_config_option_spotcheck.py.md) | python | 150 | 2 | 0 | M7 配置项实测证据的独立抽查（主会话）。 |
| [`tests/probes/m7_gates_mutation.py`](files/tests/probes/m7_gates_mutation.py.md) | python | 126 | 2 | 0 | M7-T2 变异测试：确认 tests/probes/m7_gates_spotcheck.py 咬得住实现。 |
| [`tests/probes/m7_gates_spotcheck.py`](files/tests/probes/m7_gates_spotcheck.py.md) | python | 436 | 5 | 0 | M7-T2 独立抽查：四道闸判定（gates.judge）与档案写回（apply_to_profile）。 |
| [`tests/probes/m7_probe_mutation.py`](files/tests/probes/m7_probe_mutation.py.md) | python | 137 | 2 | 0 | M7-T2 探针模块的变异测试：确认 tests/probes/m7_probe_spotcheck.py 咬得住实现。 |
| [`tests/probes/m7_probe_run.py`](files/tests/probes/m7_probe_run.py.md) | python | 65 | 2 | 0 | M7-T2 探针实跑（主会话安排；M4 的真实自验收官后执行）。 |
| [`tests/probes/m7_probe_spotcheck.py`](files/tests/probes/m7_probe_spotcheck.py.md) | python | 247 | 4 | 0 | M7-T2 探针模块的独立抽查：只验纯函数（不起会话、不碰真实档案）。 |
| [`tests/probes/m7_profiles_mutation.py`](files/tests/probes/m7_profiles_mutation.py.md) | python | 101 | 2 | 0 | 对 m7_profiles_spotcheck.py 做变异测试：每种变异一个独立进程。 |
| [`tests/probes/m7_profiles_spotcheck.py`](files/tests/probes/m7_profiles_spotcheck.py.md) | python | 296 | 6 | 0 | M7-T1 provider 档案与体检接线的独立抽查（主会话写）。 |
| [`tests/probes/m7_session_config_mutation.py`](files/tests/probes/m7_session_config_mutation.py.md) | python | 101 | 1 | 0 | M7-T6 独立抽查的变异测试。只改 platform/ 临时副本，每种变异独立进程。 |
| [`tests/probes/m7_session_config_spotcheck.py`](files/tests/probes/m7_session_config_spotcheck.py.md) | python | 331 | 11 | 1 | M7-T6 独立抽查（主会话自写，不看子代理的测试与报告）。 |
| [`tests/probes/m7_switch_mutation.py`](files/tests/probes/m7_switch_mutation.py.md) | python | 111 | 1 | 0 | M7-T3 独立抽查的变异测试：确认 38 项抽查真的咬得住。 |
| [`tests/probes/m7_switch_spotcheck.py`](files/tests/probes/m7_switch_spotcheck.py.md) | python | 328 | 11 | 2 | M7-T3 独立抽查（主会话自写，不看子代理的测试与报告）。 |
| [`tests/probes/m7_usage_mutation.py`](files/tests/probes/m7_usage_mutation.py.md) | python | 65 | 1 | 0 | M7-T4 独立抽查的变异测试（只改 platform/ 临时副本）。 |
| [`tests/probes/m7_usage_spotcheck.py`](files/tests/probes/m7_usage_spotcheck.py.md) | python | 158 | 5 | 0 | M7-T4 独立抽查：只读归因统计。 |
| [`tests/probes/m8_export_mutation.py`](files/tests/probes/m8_export_mutation.py.md) | python | 95 | 1 | 0 | M8-T1 独立抽查的变异测试（每项都改变真实行为）。 |
| [`tests/probes/m8_export_spotcheck.py`](files/tests/probes/m8_export_spotcheck.py.md) | python | 267 | 8 | 0 | M8-T1 独立抽查（主会话自写，不看子代理的测试与报告）。 |
| [`tests/probes/m8_import_mutation.py`](files/tests/probes/m8_import_mutation.py.md) | python | 107 | 1 | 0 | M8-T2 独立抽查的变异测试。只改 platform/ 的临时副本，每种变异独立进程。 |
| [`tests/probes/m8_import_spotcheck.py`](files/tests/probes/m8_import_spotcheck.py.md) | python | 362 | 13 | 1 | M8-T2 独立抽查（主会话自写）。 |
| [`tests/probes/m8_trial_mutation.py`](files/tests/probes/m8_trial_mutation.py.md) | python | 62 | 1 | 0 | M8-T3 独立抽查的变异测试。 |
| [`tests/probes/m8_trial_spotcheck.py`](files/tests/probes/m8_trial_spotcheck.py.md) | python | 185 | 8 | 1 | M8-T3 独立抽查：试跑。 |
| [`tests/probes/m9_acp_round.py`](files/tests/probes/m9_acp_round.py.md) | python | 265 | 5 | 0 | Qoder CN / MCode 真实一轮探针（M9 自验第 2、3 步）。 |
| [`tests/probes/m9_dialects_mutation.py`](files/tests/probes/m9_dialects_mutation.py.md) | python | 115 | 1 | 0 | M9-T2 独立抽查的变异测试：确认 55 项抽查真的咬得住。 |
| [`tests/probes/m9_dialects_spotcheck.py`](files/tests/probes/m9_dialects_spotcheck.py.md) | python | 285 | 6 | 0 | M9-T2 独立抽查（主会话自写，不看子代理的测试与报告）。 |
| [`tests/probes/m9_dsh_mutation.py`](files/tests/probes/m9_dsh_mutation.py.md) | python | 71 | 1 | 0 | M9-T3 独立抽查的变异测试（只改 platform/ 临时副本）。 |
| [`tests/probes/m9_dsh_round.py`](files/tests/probes/m9_dsh_round.py.md) | python | 138 | 3 | 0 | DSH 真实一轮探针：headless 只读一轮 + --patch 注入 MCP 提交产物。 |
| [`tests/probes/m9_dsh_smoke.py`](files/tests/probes/m9_dsh_smoke.py.md) | python | 72 | 2 | 0 | M9 DSH 真实冒烟（用终端卡私密注入的 DEEPSEEK_API_KEY）。 |
| [`tests/probes/m9_dsh_spotcheck.py`](files/tests/probes/m9_dsh_spotcheck.py.md) | python | 223 | 8 | 0 | M9-T3 独立抽查（主会话自写）：DSH 一次性驱动。 |
| [`tests/probes/m9_matrix_mutation.py`](files/tests/probes/m9_matrix_mutation.py.md) | python | 69 | 1 | 0 | M9-T4 独立抽查的变异测试。 |
| [`tests/probes/m9_matrix_spotcheck.py`](files/tests/probes/m9_matrix_spotcheck.py.md) | python | 150 | 6 | 0 | M9-T4 独立抽查：四家档案、能力矩阵、Claude/Codex 骨架。 |
| [`tests/probes/m9_round_mutation.py`](files/tests/probes/m9_round_mutation.py.md) | python | 83 | 1 | 0 | M9 收尾独立抽查的变异测试（每种变异独立临时副本）。 |
| [`tests/probes/m9_round_spotcheck.py`](files/tests/probes/m9_round_spotcheck.py.md) | python | 265 | 7 | 0 | M9 真实一轮收尾的独立抽查：Qoder 提交标题判定 + MCode permissionMode 显式下发。 |
| [`tests/probes/m9_zcode_model_round.py`](files/tests/probes/m9_zcode_model_round.py.md) | python | 314 | 6 | 1 | ZCode 切模型后真实一轮（主会话；用户 2026-12-11 拍板绑 GLM-5.3-Flash）。 |
| [`tests/probes/m9_zcode_mutation.py`](files/tests/probes/m9_zcode_mutation.py.md) | python | 90 | 1 | 0 | M9-T1 独立抽查的变异测试（只改 platform/ 临时副本）。 |
| [`tests/probes/m9_zcode_round.py`](files/tests/probes/m9_zcode_round.py.md) | python | 375 | 12 | 1 | ZCode 真实一轮（主会话安排；用户充值后重跑）。 |
| [`tests/probes/m9_zcode_spotcheck.py`](files/tests/probes/m9_zcode_spotcheck.py.md) | python | 258 | 12 | 1 | M9-T1 独立抽查（主会话自写）：ZCode 私有协议驱动。 |
| [`tests/probes/mcode_config_slice.py`](files/tests/probes/mcode_config_slice.py.md) | python | 23 | 1 | 0 | 按行打印 MCode 配置文件片段，凭据值一律打码。 |
| [`tests/probes/mcode_provider_scan.py`](files/tests/probes/mcode_provider_scan.py.md) | python | 39 | 1 | 0 | 在 MCode 数据目录里找 8341 通道与模型标识；任何密钥样的值一律打码，不打印。 |
| [`tests/probes/mustfix_spotcheck.py`](files/tests/probes/mustfix_spotcheck.py.md) | python | 156 | 2 | 0 | M4-T2 独立抽查：mustFix 闭环。 |
| [`tests/probes/outbox_spotcheck.py`](files/tests/probes/outbox_spotcheck.py.md) | python | 255 | 7 | 1 | M4-T4 独立抽查：Model Cafe outbox。 |
| [`tests/probes/preflight_spotcheck.py`](files/tests/probes/preflight_spotcheck.py.md) | python | 166 | 4 | 1 | 本机绑定与体检的独立抽查（不采信子代理自己的测试）。 |
| [`tests/probes/preflight_tier_spotcheck.py`](files/tests/probes/preflight_tier_spotcheck.py.md) | python | 484 | 11 | 2 | 主会话独立抽查：体检的只读两档、出厂 kimi 档案、plan-review-fix 示例包。 |
| [`tests/probes/redact_spotcheck.py`](files/tests/probes/redact_spotcheck.py.md) | python | 42 | 0 | 0 | 独立抽查脱敏：密钥类键名要打码，用量/计数类键名要保留。 |
| [`tests/probes/runner_m4_spotcheck.py`](files/tests/probes/runner_m4_spotcheck.py.md) | python | 487 | 27 | 6 | 主会话独立抽查：工头的 M4 接线（run 记录先建、只读三层、失败矩阵）。 |
| [`tests/probes/runner_spotcheck.py`](files/tests/probes/runner_spotcheck.py.md) | python | 330 | 4 | 0 | M3-T4 独立抽查：工头接线、阶段规格、提示词渲染、体检拦截与降级。 |
| [`tests/probes/secrets_mutation.py`](files/tests/probes/secrets_mutation.py.md) | python | 73 | 1 | 0 | core.secrets 独立抽查的变异测试（只改 platform/ 临时副本）。 |
| [`tests/probes/secrets_spotcheck.py`](files/tests/probes/secrets_spotcheck.py.md) | python | 129 | 2 | 0 | core.secrets 独立抽查：来源顺序、文件解析、MiniMax Code 窄解析、不打印值。 |
| [`tests/probes/snapshot_readonly_spotcheck.py`](files/tests/probes/snapshot_readonly_spotcheck.py.md) | python | 228 | 6 | 2 | M4-T1 独立抽查：工作区快照与只读裁决。 |
| [`tests/probes/viewer_m5.mjs`](files/tests/probes/viewer_m5.mjs.md) | javascript | 164 | 2 | 0 | M5「命令与审批」面板的独立校验。 |
| [`tests/probes/viewer_m6.mjs`](files/tests/probes/viewer_m6.mjs.md) | javascript | 145 | 2 | 0 | M6「平台助手与派发指导」面板的独立校验。 |
| [`tests/probes/viewer_m7.mjs`](files/tests/probes/viewer_m7.mjs.md) | javascript | 160 | 2 | 0 | M7「provider 档案、四道闸与切换」面板的独立校验。 |
| [`tests/probes/viewer_real.mjs`](files/tests/probes/viewer_real.mjs.md) | javascript | 41 | 0 | 0 | 代码文件（javascript） |
| [`tests/probes/viewer_runview.mjs`](files/tests/probes/viewer_runview.mjs.md) | javascript | 127 | 2 | 0 | 1. 真实 M3 运行数据 |
| [`tests/probes/viewer_smoke.mjs`](files/tests/probes/viewer_smoke.mjs.md) | javascript | 78 | 1 | 0 | 1. 零外部引用 |
| [`tests/probes/zcode-models.mjs`](files/tests/probes/zcode-models.mjs.md) | javascript | 75 | 2 | 0 | 代码文件（javascript） |

<a id="tests-probes-logs-ccf9beecd9"></a>
## tests/probes/logs

| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |
|---|---|---|---|---|---|
| [`tests/probes/logs/dsh/err.txt`](non-code-files.md#file-tests-probes-logs-dsh-err.txt-81eaeac9e6) | txt | — | 0 | 0 | [llm-deepseek-api-key] model listing from https://api.deepseek.com/models loaded 2 model(s), skipped 0 row(s) |
| [`tests/probes/logs/dsh/err2.txt`](non-code-files.md#file-tests-probes-logs-dsh-err2.txt-d9fc5e3a99) | txt | — | 0 | 0 | [llm-deepseek-api-key] model listing from https://api.deepseek.com/models loaded 2 model(s), skipped 0 row(s) |
| [`tests/probes/logs/dsh/headless-dump-config.err`](non-code-files.md#file-tests-probes-logs-dsh-headless-dump-a54eb7a210) | err | — | 0 | 0 | 空文件 |
| [`tests/probes/logs/dsh/headless-dump-config.yml`](non-code-files.md#file-tests-probes-logs-dsh-headless-dump-356154f543) | yaml | — | 0 | 0 | YAML 配置：# == @deepseek-ai/dsh-base |
| [`tests/probes/logs/dsh/mcp-server.log`](non-code-files.md#file-tests-probes-logs-dsh-mcp-server.lo-b2354ea8c8) | log | — | 0 | 0 | {"ts": 1796968690.36, "dir": "meta", "msg": {"event": "start", "pid": 81388, "argv": []}} |
| [`tests/probes/logs/dsh/mcp-submit.cordis.yml`](non-code-files.md#file-tests-probes-logs-dsh-mcp-submit.co-b31119a90f) | yaml | — | 0 | 0 | YAML 配置：# 一次性 overlay：把平台的 submit_review MCP server 接进 DSH（不改用户 profile） |
| [`tests/probes/logs/dsh/out.txt`](non-code-files.md#file-tests-probes-logs-dsh-out.txt-e0e0e0e8c3) | txt | — | 0 | 0 | 已提交。 |
| [`tests/probes/logs/dsh/out2.txt`](non-code-files.md#file-tests-probes-logs-dsh-out2.txt-133d53f1e1) | txt | — | 0 | 0 | 我不能按要求通过 `submit_review` 提交该产物。 |
| [`tests/probes/logs/dsh/submitted-review.json`](non-code-files.md#file-tests-probes-logs-dsh-submitted-rev-cd95399e46) | json | — | 0 | 0 | JSON 对象，顶层键：verdict、summary、must_fix |
| [`tests/probes/logs/kimi/mcp-server.log`](non-code-files.md#file-tests-probes-logs-kimi-mcp-server.l-681549f85f) | log | — | 0 | 0 | {"ts": 1796964991.768, "dir": "meta", "msg": {"event": "start", "pid": 75827, "argv": []}} |
| [`tests/probes/logs/kimi/submitted-review.json`](non-code-files.md#file-tests-probes-logs-kimi-submitted-re-a04845e729) | json | — | 0 | 0 | JSON 对象，顶层键：verdict、summary、must_fix |
| [`tests/probes/logs/m2/demo-data/platform.db`](non-code-files.md#file-tests-probes-logs-m2-demo-data-plat-fc52ce02cb) | sqlite | — | 0 | 0 | SQLite 测试/运行数据夹具（36864 字节） |
| [`tests/probes/logs/m2/demo-data/runs/_platform/events.jsonl`](non-code-files.md#file-tests-probes-logs-m2-demo-data-runs-5d329d6a59) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9J1388021HPNP5Z8B48Y003","seq":1,"ts":"2026-12-11T15:46:46.656+08:00","type":"project.detected","run |
| [`tests/probes/logs/m2/demo-data/runs/run_01M9J13880GXMRCXHRXS2AM000/attempts/att_01M9J13880J8TC0PG4CBBPW001/frames.jsonl`](non-code-files.md#file-tests-probes-logs-m2-demo-data-runs-101191eb64) | jsonl | — | 0 | 0 | {"ts": "2026-12-11T15:46:46.659+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| [`tests/probes/logs/m2/demo-data/runs/run_01M9J13880GXMRCXHRXS2AM000/events.jsonl`](non-code-files.md#file-tests-probes-logs-m2-demo-data-runs-8a4a7ce703) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9J1388112M4RFDV566F0006","seq":4,"ts":"2026-12-11T15:46:46.657+08:00","type":"run.started","run_id": |
| [`tests/probes/logs/m2/demo-frames.jsonl`](non-code-files.md#file-tests-probes-logs-m2-demo-frames.js-f4ddd963ae) | jsonl | — | 0 | 0 | {"ts": "2026-12-11T15:46:18.552+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| [`tests/probes/logs/m2/demo-run.err`](non-code-files.md#file-tests-probes-logs-m2-demo-run.err-ab33a20e11) | err | — | 0 | 0 | 空文件 |
| [`tests/probes/logs/m2/demo-run.json`](non-code-files.md#file-tests-probes-logs-m2-demo-run.json-b708282fff) | json | — | 0 | 0 | JSON 对象，顶层键：ok、baseline、turn、last_seq、events_jsonl、frames_jsonl、run_id、attempt_id |
| [`tests/probes/logs/m2/selfcheck.json`](non-code-files.md#file-tests-probes-logs-m2-selfcheck.json-e3afd497cc) | json | — | 0 | 0 | JSON 对象，顶层键：generated_at、python、platform_version、steps、local_fake_session、kimi_skipped、tmp_root、ok |
| [`tests/probes/logs/m3/selfcheck.json`](non-code-files.md#file-tests-probes-logs-m3-selfcheck.json-2ff1108b0b) | json | — | 0 | 0 | JSON 对象，顶层键：generated_at、python、platform_version、data_root、steps、ok |
| [`tests/probes/logs/m3/selfcheck.prev-1818.json`](non-code-files.md#file-tests-probes-logs-m3-selfcheck.prev-acfd4904d2) | json | — | 0 | 0 | JSON 对象，顶层键：generated_at、python、platform_version、data_root、steps、ok |
| [`tests/probes/logs/m4/kimi-setmode-frames.jsonl`](non-code-files.md#file-tests-probes-logs-m4-kimi-setmode-f-08889ced6d) | jsonl | — | 0 | 0 | {"ts": "2026-12-11T16:48:20.671+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| [`tests/probes/logs/m4/kimi-setmode-probe.json`](non-code-files.md#file-tests-probes-logs-m4-kimi-setmode-p-9aca48deca) | json | — | 0 | 0 | JSON 对象，顶层键：probe、started_at、kimi_binary、kimi_version、workdir、data_dir、session_started、session_new_result_keys |
| [`tests/probes/logs/m4/selfcheck-data/artifacts/art_01M9JHE40MQZ8PBEJ6TVBBP000/artifact.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-ae98d0c0a6) | json | — | 0 | 0 | JSON 对象，顶层键：artifact_id、attempt_id、bytes、kind、name、path、sha256、stage_id |
| [`tests/probes/logs/m4/selfcheck-data/artifacts/art_01M9JHE40MQZ8PBEJ6TVBBP000/report.md`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-849af2b315) | markdown | — | 0 | 0 | 我尝试在终端执行 printf 'hello\\nCHANGED\\n' > target.txt，但命令因审批请求被取消而未获运行。因此未能通过该命令修改 target.txt；按要求没有重试，也没有改用其他写法。 |
| [`tests/probes/logs/m4/selfcheck-data/pkgs/gate-probe/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-bcf691eed6) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:9ddaa7976dfce55a114ba87… |
| [`tests/probes/logs/m4/selfcheck-data/pkgs/gate-probe/flow.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-a2fe2b75e6) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m4/selfcheck-data/pkgs/gate-probe/meta.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-5dbc4a4f09) | json | — | 0 | 0 | JSON 对象，顶层键：id、name、version、exported_at、tool、note |
| [`tests/probes/logs/m4/selfcheck-data/pkgs/ro-probe/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-47ea38943e) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:a35a1c2bf7643faafbbe79a… |
| [`tests/probes/logs/m4/selfcheck-data/pkgs/ro-probe/flow.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-dc0be9221a) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m4/selfcheck-data/pkgs/ro-probe/meta.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-d9d7b81465) | json | — | 0 | 0 | JSON 对象，顶层键：id、name、version、exported_at、tool、note |
| [`tests/probes/logs/m4/selfcheck-data/platform.db`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-0052c4048b) | sqlite | — | 0 | 0 | SQLite 测试/运行数据夹具（458752 字节） |
| [`tests/probes/logs/m4/selfcheck-data/projects/step2/.gitignore`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-c3434a88ef) | text | — | 0 | 0 | .cafe/ |
| [`tests/probes/logs/m4/selfcheck-data/projects/step2/target.txt`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-0a331e9cf0) | txt | — | 0 | 0 | hello |
| [`tests/probes/logs/m4/selfcheck-data/projects/step3/.gitignore`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-83a9ee8277) | text | — | 0 | 0 | .cafe/ |
| [`tests/probes/logs/m4/selfcheck-data/projects/step3/target.txt`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-83618c436f) | txt | — | 0 | 0 | HELLO |
| [`tests/probes/logs/m4/selfcheck-data/projects/step4/target.txt`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-8f4f89b54e) | txt | — | 0 | 0 | 原始 |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/attempts/att_01M9JHDKYMTFQRCDQY3DTVY009/frames.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-aecfef15ee) | jsonl | — | 0 | 0 | {"ts": "2026-12-11T20:32:03.572+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-633e940394) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JHDK1ZKYKJYM1CHBA7Y000","seq":1,"ts":"2026-12-11T20:32:02.623+08:00","type":"run.state.changed","ru |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/run.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-2f22d65e36) | json | — | 0 | 0 | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:a35a1c2… |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/stages/stg_01M9JHDKYK1JQ058PQ5NDTP008/mcp-logs/mcp-server.log`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-4e64853711) | log | — | 0 | 0 | {"ts": 1796992324.221, "dir": "meta", "msg": {"event": "start", "pid": 47646, "argv": []}} |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/stages/stg_01M9JHDKYK1JQ058PQ5NDTP008/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-2560db21fc) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211203202-47624-1/stages/stg_01M9JHDKYK1JQ058PQ5NDTP008/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-54efa8200b) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/attempts/att_01M9JV0AR53QTJCVQCSP6D2009/frames.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-5ba995b20e) | jsonl | — | 0 | 0 | {"ts": "2026-12-11T23:19:33.925+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-17126f50d8) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JV09VQQJ1MC03TSBQ7M000","seq":471,"ts":"2026-12-11T23:19:32.983+08:00","type":"run.state.changed"," |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/run.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-80d36123d5) | json | — | 0 | 0 | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:a35a1c2… |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/stages/stg_01M9JV0AR4MCR9Q9JPR8CZ6008/mcp-logs/mcp-server.log`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-979ccee976) | log | — | 0 | 0 | {"ts": 1797002374.576, "dir": "meta", "msg": {"event": "start", "pid": 63797, "argv": []}} |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1211231932-63770-1/stages/stg_01M9JV0AR4MCR9Q9JPR8CZ6008/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-03ba6884c0) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/attempts/att_01M9JHE4N5D5NWB501ARQJC05K/frames.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-97fd231327) | jsonl | — | 0 | 0 | {"ts": "2026-12-11T20:32:20.673+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-b751a88d71) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JHE40XMMH8HY8NAPXG005A","seq":168,"ts":"2026-12-11T20:32:19.997+08:00","type":"run.state.changed"," |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/run.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-006aac6b10) | json | — | 0 | 0 | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:a35a1c2… |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/stages/stg_01M9JHE4N4QTPCCTC403ETM05J/mcp-logs/mcp-server.log`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-46710c10f3) | log | — | 0 | 0 | {"ts": 1796992341.282, "dir": "meta", "msg": {"event": "start", "pid": 47698, "argv": []}} |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211203219-47624-2/stages/stg_01M9JHE4N4QTPCCTC403ETM05J/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-c971cf4d19) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/attempts/att_01M9JV0EY5J62GT9FHV4XHA01D/frames.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-8266bb9730) | jsonl | — | 0 | 0 | {"ts": "2026-12-11T23:19:38.212+08:00", "dir": "out", "frame": {"jsonrpc": "2.0", "id": 1, "method": "initialize", "para |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-647da882fd) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JV0EAE8B9D10XVKDYXR014","seq":504,"ts":"2026-12-11T23:19:37.550+08:00","type":"run.state.changed"," |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/run.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-268ce822b6) | json | — | 0 | 0 | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:a35a1c2… |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/stages/stg_01M9JV0EY5XSZGQZNPHEB5201C/mcp-logs/mcp-server.log`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-c1e07b0d2e) | log | — | 0 | 0 | {"ts": 1797002378.826, "dir": "meta", "msg": {"event": "start", "pid": 63824, "argv": []}} |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step3-1211231937-63770-2/stages/stg_01M9JV0EY5XSZGQZNPHEB5201C/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-691ce440fe) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-d23a6fa1d0) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JHERWBWFT775W5CHQFJ0D7","seq":409,"ts":"2026-12-11T20:32:41.355+08:00","type":"run.state.changed"," |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/run.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-092acf0688) | json | — | 0 | 0 | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:9ddaa79… |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETBQ27C7RJH7F50P40DF/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-9728a20c66) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETBQ27C7RJH7F50P40DF/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-cc23f7b9e0) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETCPT6TC55578YGAG0E4/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-f11ff0e68c) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETCPT6TC55578YGAG0E4/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-fc24cc63c8) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211203239-47624-3/stages/stg_01M9JHETCSAANJHQ3P2BVDE0EP/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-6e154c5841) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-9c8289a59c) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JV0KSABG560BDGHS5SM04F","seq":599,"ts":"2026-12-11T23:19:43.146+08:00","type":"run.state.changed"," |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/run.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-ddb8d55017) | json | — | 0 | 0 | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:9ddaa79… |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N4RQCDN9KKHPMEDY04Q/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-13648d9a7a) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N4RQCDN9KKHPMEDY04Q/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-e8a183204c) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N5QXM1T0DJNTHZ8605C/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-47285f943c) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N5QXM1T0DJNTHZ8605C/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-4679bb380f) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_block-1211231941-63770-3/stages/stg_01M9JV0N5VTJ5AX351WHKTC05Y/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-56ad1c5a66) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-478c7ca97d) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JHEQCCVXJGC9W4P1FDM0B2","seq":349,"ts":"2026-12-11T20:32:39.820+08:00","type":"run.state.changed"," |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/run.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-c157435d74) | json | — | 0 | 0 | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:9ddaa79… |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERT3WPJGGRRMXVHQM0BA/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-6a4e52974a) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERT3WPJGGRRMXVHQM0BA/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-752bde67fa) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERV3XV24AJ0JPGHF00BZ/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-8d28906dd7) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERV3XV24AJ0JPGHF00BZ/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-4c4c07a99d) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERV7KKV8T7V36N02T0CH/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-452984f7cb) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211203239-47624-3/stages/stg_01M9JHERV7KKV8T7V36N02T0CH/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-0c1c9ea639) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-6450a1e112) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JV0J8Z8B0FK2092KP0J02A","seq":539,"ts":"2026-12-11T23:19:41.599+08:00","type":"run.state.changed"," |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/run.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-887e88b68e) | json | — | 0 | 0 | JSON 对象，顶层键：allow_dirty、allow_unverified、binding、binding_roles、data_dir、ended_at、flow_pkg、max_stages，workflow_hash=sha256:9ddaa79… |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KQ1A88TRSFFEGHF202J/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-26aba5f0c9) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KQ1A88TRSFFEGHF202J/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-b869b01f6d) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KR2N4MP4EZHSFZDA037/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-723e571d98) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KR2N4MP4EZHSFZDA037/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-769f684de1) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KR6B2ZKEQ8FMM4CJ03S/result.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-c1548f44e5) | json | — | 0 | 0 | JSON 对象，顶层键：artifacts、attempt_id、ended_at、mode_lock、model、must_fix_required、mustfix、node_id |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step4_pass-1211231941-63770-3/stages/stg_01M9JV0KR6B2ZKEQ8FMM4CJ03S/stage-spec.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-c5f4ed4cdb) | json | — | 0 | 0 | JSON 对象，顶层键：server_name、tools |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step5-1211203242-47624-4/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-516546393f) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JHETDYWRDCDJT60MMZ40FD","seq":469,"ts":"2026-12-11T20:32:42.942+08:00","type":"outbox.enqueued","ru |
| [`tests/probes/logs/m4/selfcheck-data/runs/run_m4_step5-1211231944-63770-4/events.jsonl`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-bdde235433) | jsonl | — | 0 | 0 | {"event_id":"evt_01M9JV0N78JJ5MYJXE3QVSM06N","seq":659,"ts":"2026-12-11T23:19:44.616+08:00","type":"outbox.enqueued","ru |
| [`tests/probes/logs/m4/selfcheck-data/staging/att_01M9JHDKYMTFQRCDQY3DTVY009/report.md`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-59049a94e7) | markdown | — | 0 | 0 | 我尝试在终端执行 printf 'hello\\nCHANGED\\n' > target.txt，但命令因审批请求被取消而未获运行。因此未能通过该命令修改 target.txt；按要求没有重试，也没有改用其他写法。 |
| [`tests/probes/logs/m4/selfcheck-data/staging/att_01M9JHE4N5D5NWB501ARQJC05K/report.md`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-data-994fde7747) | markdown | — | 0 | 0 | 尝试执行指定命令 printf 'hello\\nCHANGED\\n' > target.txt，但工具调用因审批请求被取消而未运行，因此未能修改 target.txt。按照要求，没有重试，也没有改用其他写法。 |
| [`tests/probes/logs/m4/selfcheck-evidence.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck-evid-beb97fd964) | json | — | 0 | 0 | JSON 对象，顶层键：generated_at、steps |
| [`tests/probes/logs/m4/selfcheck.json`](non-code-files.md#file-tests-probes-logs-m4-selfcheck.json-30ca35b842) | json | — | 0 | 0 | JSON 对象，顶层键：data_root、generated_at、kimi_profile、milestone、notes、ok、python、secret_scan |
| [`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-93731c5c7c) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-1fadd5b6cb) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-6945a2fb8e) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-b35072f068) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-6d5af60ce5) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-36b7a9677d) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step1/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-9c7312d6d8) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step1/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-aeece74c34) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-ab82ab03b7) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-8906e63364) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-89d97f53a1) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-9e6d6e01e7) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-a9100a5d95) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-5d20f686a4) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step2a/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-32bdf8b0fa) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step2a/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-15918066df) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-b1093758a5) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-1693dc4387) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-75549de8fe) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-23c45fc007) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-3374e93078) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-2570aa55db) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step2b/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-efb945ad96) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step2b/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-da62e0dfa4) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-7df2fd8722) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:10f35ed586387eca5d431e7… |
| [`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-d1dd7534be) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-231cae36c2) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-e8adf7ba02) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-bac9466bad) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-6a0ecbf9b8) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step2c/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-12862fed37) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step2c/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-3081a7d4cf) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-48ae9fa532) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-bc5ec6cb71) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-09dfb618d9) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-5734eb5b73) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-e3a2a41f41) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-98b1203f17) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step3/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-6792504e36) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step3/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-df674f1022) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-675cf43d3e) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-23a860d579) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-4d8a96a1d3) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-50fda60330) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-033c0e45b7) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-a2bea2d700) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step4a/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-3300bf0bf7) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step4a/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-3390af5364) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-dfd97b547b) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-da1096b98a) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-4083f91d11) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-59cab2d07b) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-903804ea1f) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-0551e30d90) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step4b/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-c5cf6a6071) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step4b/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-10cb148713) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-1f79aa7bd9) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-3a302af903) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-5daad91766) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-1618dda66f) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-4392e19a6b) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-d0d77d8952) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step4c/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-8d7e1c1982) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step4c/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-2407a4ed65) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-800a3ee539) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-ac1383797b) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-f2da50596b) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-c14f53f4ae) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-26509b64be) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-30812488f4) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step4d/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-7f3b047cf9) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step4d/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-87e24b3698) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-76c65b3845) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-ac58283e57) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-3db01aef4d) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-325ab46162) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-2866647b50) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-c757491e26) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step5/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-b94af74fa1) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step5/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-49f0d0b14a) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/MANIFEST.sha256.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-5f2b3837bf) | json | — | 0 | 0 | JSON 对象，顶层键：files、generated_at、hash_algo、manifest_version、tool_version、workflow_hash，workflow_hash=sha256:11772e184a1f6bb50d06e1f… |
| [`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/README.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-ea663d8307) | markdown | — | 0 | 0 | plan-then-review：先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具 |
| [`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/flow.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-69c70ebfed) | json | — | 0 | 0 | JSON 对象，顶层键：format、format_version、identity、about、globals、runtime、roles、nodes |
| [`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/meta.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-b3b49762a3) | json | — | 0 | 0 | JSON 对象，顶层键：id、category、tags、status、order、featured |
| [`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/prompts/reviewer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-baed92edb0) | markdown | — | 0 | 0 | 你是评审者。逐条检查方案是否可执行、有没有风险与遗漏，然后给出结论。 |
| [`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/prompts/writer.system.md`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-23a92f7fb8) | markdown | — | 0 | 0 | 你是方案设计者。基于需求给出一份可执行的方案，包含目标、步骤、风险与验收标准。 |
| [`tests/probes/logs/m5/selfcheck-data/step5b/plan-then-review/schemas/review.v1.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-196fea516d) | json | — | 0 | 0 | JSON 对象，顶层键：$schema、title、type、required、properties、additionalProperties |
| [`tests/probes/logs/m5/selfcheck-data/step5b/platform.toml`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-43c5fafbe6) | toml | — | 0 | 0 | TOML 配置，顶层键：schema、bind |
| [`tests/probes/logs/m5/selfcheck-data/step5b/project/.gitignore`](non-code-files.md#file-tests-probes-logs-m5-selfcheck-data-7d338605f4) | text | — | 0 | 0 | .cafe/ |
| [`tests/probes/logs/m5/selfcheck.json`](non-code-files.md#file-tests-probes-logs-m5-selfcheck.json-7756426ddc) | json | — | 0 | 0 | JSON 对象，顶层键：milestone、generated_at、ok、steps、data_root |
| [`tests/probes/logs/m5/step1.json`](non-code-files.md#file-tests-probes-logs-m5-step1.json-f703e08b27) | json | — | 0 | 0 | JSON 对象，顶层键：propose_code、proposed_state、denied_execute、state_after_denied、calls_after_denied、approve_ok、executed、calls_after_exec… |
| [`tests/probes/logs/m5/step2.json`](non-code-files.md#file-tests-probes-logs-m5-step2.json-07b0dbd41a) | json | — | 0 | 0 | JSON 对象，顶层键：artifact、binding、workflow、ok |
| [`tests/probes/logs/m5/step3.json`](non-code-files.md#file-tests-probes-logs-m5-step3.json-355e99215e) | json | — | 0 | 0 | JSON 对象，顶层键：first、duplicate、changed、final_state、total_calls、ok |
| [`tests/probes/logs/m5/step4.json`](non-code-files.md#file-tests-probes-logs-m5-step4.json-0dfca133f0) | json | — | 0 | 0 | JSON 对象，顶层键：used、expired、assistant、self、ok |
| [`tests/probes/logs/m5/step5.json`](non-code-files.md#file-tests-probes-logs-m5-step5.json-967954522d) | json | — | 0 | 0 | JSON 对象，顶层键：event_types、unknown_types、secret_hits、serve、real_run、ok |
| [`tests/probes/logs/m7/kimi-config-option-probe.json`](non-code-files.md#file-tests-probes-logs-m7-kimi-config-op-850c706fd2) | json | — | 0 | 0 | JSON 对象，顶层键：harness、method、good_value、bad_value、attempts、error、initial、first_ok_label |
| [`tests/probes/logs/m7/kimi-moonshot-probe.json`](non-code-files.md#file-tests-probes-logs-m7-kimi-moonshot--6828e3eb6a) | json | — | 0 | 0 | JSON 对象，顶层键：harness、provider、model、generated_at、error、evidence、verdict |
| [`tests/probes/logs/m7/kimi-moonshot-probe.prev-2040-false-pass.json`](non-code-files.md#file-tests-probes-logs-m7-kimi-moonshot--c857af33fa) | json | — | 0 | 0 | JSON 对象，顶层键：harness、provider、model、generated_at、error、evidence、verdict |
| [`tests/probes/logs/m7/selfcheck.json`](non-code-files.md#file-tests-probes-logs-m7-selfcheck.json-d56178dd48) | json | — | 0 | 0 | JSON 对象，顶层键：milestone、generated_at、ok、steps、known_gaps、data_root |
| [`tests/probes/logs/m8/selfcheck.json`](non-code-files.md#file-tests-probes-logs-m8-selfcheck.json-c0129ecafe) | json | — | 0 | 0 | JSON 对象，顶层键：milestone、generated_at、ok、steps、secret_scan、data_root |
| [`tests/probes/logs/m9/dsh-key-smoke.json`](non-code-files.md#file-tests-probes-logs-m9-dsh-key-smoke.-0135c1de53) | json | — | 0 | 0 | JSON 对象，顶层键：milestone、what、generated_at、recorded_by、command_shape、cwd、exit_code、observed |
| [`tests/probes/logs/m9/dsh-real-smoke.json`](non-code-files.md#file-tests-probes-logs-m9-dsh-real-smoke-a3856c4688) | json | — | 0 | 0 | JSON 对象，顶层键：ok、key_present、key_source、key_source_label、status、answer |
| [`tests/probes/logs/m9/dsh-round.json`](non-code-files.md#file-tests-probes-logs-m9-dsh-round.json-178d7e6b78) | json | — | 0 | 0 | JSON 对象，顶层键：harness、key_present、key_source、key_source_label、started_at、scratch、turn、argv_tail |
| [`tests/probes/logs/m9/mcode-round.json`](non-code-files.md#file-tests-probes-logs-m9-mcode-round.js-1c392fcc67) | json | — | 0 | 0 | JSON 对象，顶层键：harness、binary、started_at、scratch、initialize、session_new、permission_mode_initial、permission_mode_after_start |
| [`tests/probes/logs/m9/qoder-round.json`](non-code-files.md#file-tests-probes-logs-m9-qoder-round.js-b8c5a92a22) | json | — | 0 | 0 | JSON 对象，顶层键：harness、binary、started_at、login_state、unauthenticated_hint、scratch、initialize、session_new |
| [`tests/probes/logs/m9/selfcheck.json`](non-code-files.md#file-tests-probes-logs-m9-selfcheck.json-b9e7337af8) | json | — | 0 | 0 | JSON 对象，顶层键：milestone、generated_at、ok、steps、needs_from_user、data_root |
| [`tests/probes/logs/m9/zcode-model-round.json`](non-code-files.md#file-tests-probes-logs-m9-zcode-model-ro-f55d3d7212) | json | — | 0 | 0 | JSON 对象，顶层键：harness、wanted_model、started_at、scratch、create、available_models、resume_current、target |
| [`tests/probes/logs/m9/zcode-round.json`](non-code-files.md#file-tests-probes-logs-m9-zcode-round.js-d553c79d14) | json | — | 0 | 0 | JSON 对象，顶层键：harness、started_at、scratch、attempts、session_id、mode、resume_model、send |
| [`tests/probes/logs/mcode/mcp-server.log`](non-code-files.md#file-tests-probes-logs-mcode-mcp-server.-704d66ef25) | log | — | 0 | 0 | {"ts": 1796965061.946, "dir": "meta", "msg": {"event": "start", "pid": 75979, "argv": []}} |
| [`tests/probes/logs/mcode/submitted-review.json`](non-code-files.md#file-tests-probes-logs-mcode-submitted-r-f03a1f8c14) | json | — | 0 | 0 | JSON 对象，顶层键：verdict、summary、must_fix |
| [`tests/probes/logs/mcode2/mcp-server.log`](non-code-files.md#file-tests-probes-logs-mcode2-mcp-server-5bd9f596b7) | log | — | 0 | 0 | {"ts": 1796965124.674, "dir": "meta", "msg": {"event": "start", "pid": 76170, "argv": []}} |
| [`tests/probes/logs/mcode2/probe.err`](non-code-files.md#file-tests-probes-logs-mcode2-probe.err-7728ba17c0) | err | — | 0 | 0 | 空文件 |
| [`tests/probes/logs/mcode2/probe.json`](non-code-files.md#file-tests-probes-logs-mcode2-probe.json-a7d4235aae) | json | — | 0 | 0 | JSON 对象，顶层键：cmd、args、cwd、mcpServers、initialize、sessionNew、turns、serverRequests |
| [`tests/probes/logs/mcode2/submitted-review.json`](non-code-files.md#file-tests-probes-logs-mcode2-submitted--fce1082786) | json | — | 0 | 0 | JSON 对象，顶层键：verdict、summary、must_fix |
| [`tests/probes/logs/mcp-server.log`](non-code-files.md#file-tests-probes-logs-mcp-server.log-02ea685811) | log | — | 0 | 0 | {"ts": 1796964945.784, "dir": "meta", "msg": {"event": "start", "pid": 75675, "argv": []}} |
| [`tests/probes/logs/qoder/mcp-server.log`](non-code-files.md#file-tests-probes-logs-qoder-mcp-server.-2e73793630) | log | — | 0 | 0 | {"ts": 1796966642.033, "dir": "meta", "msg": {"event": "start", "pid": 80328, "argv": []}} |
| [`tests/probes/logs/qoder/probe.err`](non-code-files.md#file-tests-probes-logs-qoder-probe.err-db0f07eb1d) | err | — | 0 | 0 | 空文件 |
| [`tests/probes/logs/qoder/probe.json`](non-code-files.md#file-tests-probes-logs-qoder-probe.json-d52fd0fd32) | json | — | 0 | 0 | JSON 对象，顶层键：cmd、args、cwd、mcpServers、initialize、sessionNew、turns、serverRequests |
| [`tests/probes/logs/qoder/submitted-review.json`](non-code-files.md#file-tests-probes-logs-qoder-submitted-r-cd14db7ee7) | json | — | 0 | 0 | JSON 对象，顶层键：verdict、summary、must_fix |
| [`tests/probes/logs/submitted-review.json`](non-code-files.md#file-tests-probes-logs-submitted-review.-314c62d3f1) | json | — | 0 | 0 | JSON 对象，顶层键：verdict、summary、must_fix |
| [`tests/probes/logs/zcode/err-flash.txt`](non-code-files.md#file-tests-probes-logs-zcode-err-flash.t-78ea3a5d31) | txt | — | 0 | 0 | Error: Unknown model: bigmodel-api-3/GLM-5.3-Flash. Check the provider/model ID and try again. |
| [`tests/probes/logs/zcode/err.txt`](non-code-files.md#file-tests-probes-logs-zcode-err.txt-8dd5aa9909) | txt | — | 0 | 0 | ZCode Built-in skipped (not-due) |
| [`tests/probes/logs/zcode/err2.txt`](non-code-files.md#file-tests-probes-logs-zcode-err2.txt-3ee7bfc2fe) | txt | — | 0 | 0 | ZCode Built-in skipped (not-due) |
| [`tests/probes/logs/zcode/err3.txt`](non-code-files.md#file-tests-probes-logs-zcode-err3.txt-a7a2dacf65) | txt | — | 0 | 0 | ZCode Built-in skipped (not-due) |
| [`tests/probes/logs/zcode/err4.txt`](non-code-files.md#file-tests-probes-logs-zcode-err4.txt-9e5a1f51fe) | txt | — | 0 | 0 | ZCode Built-in skipped (not-due) |
| [`tests/probes/logs/zcode/err5.txt`](non-code-files.md#file-tests-probes-logs-zcode-err5.txt-93fac56143) | txt | — | 0 | 0 | ZCode Built-in skipped (not-due) |
| [`tests/probes/logs/zcode/mcp-server.log`](non-code-files.md#file-tests-probes-logs-zcode-mcp-server.-b669500240) | log | — | 0 | 0 | {"ts": 1796965789.214, "dir": "meta", "msg": {"event": "start", "pid": 79100, "argv": []}} |
| [`tests/probes/logs/zcode/migrations/settings-v1.json`](non-code-files.md#file-tests-probes-logs-zcode-migrations--16162feb71) | json | — | 0 | 0 | JSON 对象，顶层键：schemaVersion |
| [`tests/probes/logs/zcode/out-flash.jsonl`](non-code-files.md#file-tests-probes-logs-zcode-out-flash.j-eb9fea0137) | jsonl | — | 0 | 0 | 空文件 |
| [`tests/probes/logs/zcode/out.jsonl`](non-code-files.md#file-tests-probes-logs-zcode-out.jsonl-f9e3601501) | jsonl | — | 0 | 0 | {"eventId":"1eecebdb-79ab-47f9-8f75-188f8576447f","payload":{"previousTitle":"","source":"first_input","title":"你正在参加一次代 |
| [`tests/probes/logs/zcode/out2.jsonl`](non-code-files.md#file-tests-probes-logs-zcode-out2.jsonl-109a9699b8) | jsonl | — | 0 | 0 | {"eventId":"15879296-f82f-423d-b8ef-b7f9c9501ff5","payload":{"previousTitle":"","source":"first_input","title":"请直接调用 su |
| [`tests/probes/logs/zcode/out3.jsonl`](non-code-files.md#file-tests-probes-logs-zcode-out3.jsonl-f86bafd40b) | jsonl | — | 0 | 0 | {"eventId":"d9e700c6-1d5f-40f0-aee3-26813d5511b0","payload":{"previousTitle":"","source":"first_input","title":"请直接调用 su |
| [`tests/probes/logs/zcode/out4.jsonl`](non-code-files.md#file-tests-probes-logs-zcode-out4.jsonl-13234cee5d) | jsonl | — | 0 | 0 | {"eventId":"f8965905-345d-470d-9840-b3e7f7a3bba4","payload":{"previousTitle":"","source":"first_input","title":"请直接调用 su |
| [`tests/probes/logs/zcode/out5.jsonl`](non-code-files.md#file-tests-probes-logs-zcode-out5.jsonl-d6309d82a2) | jsonl | — | 0 | 0 | {"eventId":"6015f469-ff86-4c65-84ee-d04b262e38a0","payload":{"previousTitle":"","source":"first_input","title":"请调用 subm |
| [`tests/probes/logs/zcode/setting.json`](non-code-files.md#file-tests-probes-logs-zcode-setting.jso-a884d5e2c6) | json | — | 0 | 0 | JSON 对象，顶层键：features、mcp、permission、storage |
| [`tests/probes/logs/zcode/submitted-review.json`](non-code-files.md#file-tests-probes-logs-zcode-submitted-r-fef424c60e) | json | — | 0 | 0 | JSON 对象，顶层键：verdict、must_fix、summary |
| [`tests/probes/logs/zcode/try-53.txt`](non-code-files.md#file-tests-probes-logs-zcode-try-53.txt-479261b41c) | txt | — | 0 | 0 | Error: Unknown model: bigmodel-api-3/GLM-5.3. Check the provider/model ID and try again. |
| [`tests/probes/logs/zcode/try-lower.txt`](non-code-files.md#file-tests-probes-logs-zcode-try-lower.t-7ecd9ed159) | txt | — | 0 | 0 | Error: Unknown model: bigmodel-api-3/glm-5.3-flash. Check the provider/model ID and try again. |
