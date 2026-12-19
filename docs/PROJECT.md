# Model Cafe 项目完整文档

> 仓库：<https://github.com/xtr0928/model-cafe>
>
> 一句话：**各家 harness 之上的本地多 Agent 协作与可迁移工作流工作台**。  
> 用可视化工作流描述“要做什么”，用本机绑定决定“由哪个 harness / provider / model 来做”，
> 用命令审批、事件溯源、不可变产物和门禁保证过程可追踪、可复现、可分享。

---

## 目录

1. [项目定位与目标](#1-项目定位与目标)
2. [核心能力总览](#2-核心能力总览)
3. [系统架构](#3-系统架构)
4. [仓库结构](#4-仓库结构)
5. [快速开始](#5-快速开始)
6. [工作流包格式与十项校验](#6-工作流包格式与十项校验)
7. [节点类型与执行语义](#7-节点类型与执行语义)
8. [Harness、Provider、Model 绑定体系](#8-harnessprovidermodel-绑定体系)
9. [执行引擎与状态机](#9-执行引擎与状态机)
10. [Workbench 页面与交互](#10-workbench-页面与交互)
11. [命令、审批与治理边界](#11-命令审批与治理边界)
12. [分享、导入与跨 harness 迁移](#12-分享导入与跨-harness-迁移)
13. [内置工作流与数学建模 V6.1 复刻](#13-内置工作流与数学建模-v61-复刻)
14. [安全模型与诚实边界](#14-安全模型与诚实边界)
15. [测试与验证](#15-测试与验证)
16. [配置与文件位置](#16-配置与文件位置)
17. [扩展指南](#17-扩展指南)
18. [已知限制与后续方向](#18-已知限制与后续方向)
19. [参考与致谢](#19-参考与致谢)

---

## 1. 项目定位与目标

Model Cafe 是一个**本地优先、零第三方依赖、面向多 harness 的 Agent 协作平台**。

它不重新实现各家厂商的 Agent 能力，也不替代厂商 CLI / ACP / API；它位于它们之上，负责：

- **工作流定义**：把多阶段推理任务写成可读、可校验、可版本化的 `flow.json` 包；
- **本机执行绑定**：把工作流里的“角色与能力需求”映射到本机可用的 harness / provider / model；
- **可靠执行**：状态机、只读快照、worktree 隔离、MCP 产物提交、不可变存储；
- **确定性门禁**：JSON Schema、mustFix 闭环、数值/回归门禁、失败矩阵；
- **人类审批**：所有高影响写操作和运行都由人类批准；
- **事件溯源**：事件表是事实源，页面状态只是投影；
- **可分享与迁移**：导出无密钥分享包，在另一台机器上体检、试跑、改绑并运行。

目标场景包括数学建模、长链路代码/研究任务，以及需要多模型独立参谋、交叉评审和可验证交付的复杂工作流。

### 1.1 设计原则

1. **本地优先**：默认只绑定 `127.0.0.1`，数据保存在本地 SQLite / 文件目录，无云依赖。
2. **标准库优先**：核心后端与前端均为 Python 3.11+ 标准库（验证环境 3.13）+ 原生 HTML/CSS/JS，零第三方依赖。
3. **事件是事实源**：`platform.db` 与 `events.jsonl` 记录全局递增 `seq`，UI 只是投影。
4. **写操作统一进命令账本**：页面不直接改数据库、不直接启动 harness；所有副作用走 Command + Approval。
5. **能力不静默降级**：未验证的 harness 能力默认拦截；显式 `allow_unverified` 才降级并留痕。
6. **密钥不落工作流**：工作流只写能力与角色，本机绑定只写 provider 引用和环境变量名。
7. **项目与产物不可变**：每个项目创建即建立独立 Git 基线与 `PROJECT.sha256.json`；产物按 sha256 入库，失败可追溯，分享包可复核。

---

## 2. 核心能力总览

| 能力 | 说明 |
|---|---|
| 可视化工作流画布 | 节点拖拽、连线、Inspector、全屏画布、Schema 编辑、保存自动重算 MANIFEST |
| 五类节点 | `agent_stage`、`discussion_pool`、`json_validator`、`note`、`human` |
| 十项静态校验 | 引用、依赖环、角色/needs、门禁引用、schema 文件、提示词变量、mustFix、清单、哈希等 |
| Harness / 模型配置 | 角色级矩阵；先检测本机 harness，按模型家族优先原厂 harness，读取原厂配置并自动探测模型 |
| 跨 harness 运行 | Kimi、Qoder CN、MCode、ZCode、DSH；支持 ACP 与一次性 headless 适配 |
| 离线演练 | `demo` harness 不调用模型，完整验证状态机、快照、MCP、产物与门禁 |
| 实时事件时间线 | SSE 按 `seq` 续传，阶段 / Attempt / 产物 / 权限裁决 / 命令事件 |
| 人类审批 | L1 自动校验，L2 必须人类批准；批准绑定 revision 与 action_hash |
| 只读与权限约束 | 阶段前后快照、权限裁决、`audit-readonly` 等级如实标注 |
| mustFix 闭环 | 评审输出修订单 → 回复修复 → 验证闭合 → 回归门 |
| 确定性 JSON 校验器 | 0 LLM，fail-closed，按 JSON Schema 校验并输出报告 |
| 注释/条件注入提示词 | `note` 条件求值后注入目标 `agent_stage`，双向声明防悬空 |
| 分享 / 导入 / 迁移 | 导出 zip、上传解包、导入体检、只读试跑、推荐本机绑定、四道闸改绑 |
| 本地模型探测 | 先读本机原厂配置；DSH 同时识别 `deepseek-official`、`deepseek-account` 与自定义中转 |
| 助手边界 | 只读查询与提议命令，不能批准、不能执行 L2、不能绕过审批 |
| 旧版协作室 | 61900 端口的 HTTP/CLI 多 Agent 房间仍保留，与 Workbench 互补 |

---

## 3. 系统架构

### 3.1 总览图

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                          浏览器（零依赖单页应用）                              │
│  platform/web/workbench/{index.html, css/, js/app.js, js/core/, js/views/}   │
│  总览 / 工作流画布 / 运行时间线 / Agent 值班台 / 审批 / 分享迁移 / Provider / 系统 │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │ HTTP + SSE（仅 127.0.0.1:61903）
┌───────────────────────────────────▼─────────────────────────────────────────┐
│                         Workbench Server / Business Layer                    │
│  platform/workbench/{server.py, app.py, demo_harness.py}                     │
│  - 静态页面与 API 路由                                                        │
│  - 工作流包 CRUD / 校验 / 导出 / 导入体检                                      │
│  - 本机 harness 探测 / 原厂配置读取 / 模型自动发现                              │
│  - 运行启动（只提议命令）/ 事件投影 / 绑定矩阵                                  │
└──────────────┬──────────────────────────┬──────────────────────────────┬────┘
               │                          │                              │
┌──────────────▼──────────────┐ ┌─────────▼────────────────┐ ┌──────────▼────────────┐
│ Control Plane（命令/审批）    │ │ Runner（工头）             │ │ Share / Provider / AI │
│ platform/control            │ │ platform/runner           │ │ platform/share        │
│ - CommandStore              │ │ - flow / preflight        │ │ platform/providers    │
│ - Approval / Revision       │ │ - state / artifacts       │ │ platform/assistant    │
│ - L1/L2 风险与执行器         │ │ - mustfix / readonly      │ │ - export/import/trial │
│ - 幂等与 action_hash         │ │ - failmatrix / failover   │ │ - 四道闸/切换/用量     │
└──────────────┬──────────────┘ └─────────┬────────────────┘ │ - 只读问答/提议命令    │
               │                          │                  └───────────────────────┘
               │                          │
┌──────────────▼──────────────────────────▼───────────────────────────────────┐
│                     Core / Event Store / GitOps / Sync / MCP                 │
│ - SQLite 事件库 + JSONL 镜像（platform.db / events.jsonl）                     │
│ - core/jsonschema.py 最小 JSON Schema 校验器                                  │
│ - core/secrets.py 密钥来源解析（env / secrets.env / 本机配置）                  │
│ - gitops.py 基线与项目状态                                                     │
│ - platform/mcp/submit_server.py 产物提交 MCP 服务器                            │
│ - platform/sync/outbox.py 可选远端同步 outbox                                 │
└──────────────┬──────────────────────────────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────────────────────────────┐
│                       Host Adapters（各家 harness）                           │
│ platform/host/acp.py + dialects: kimi / qoder / mcode / zcode                │
│ platform/host/dsh.py（headless 一次性）                                       │
│ platform/host/{proc.py, jsonrpc.py, snapshot.py}                             │
│ platform/workbench/demo_harness.py（内置离线演练器）                          │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 分层职责

| 层 | 目录 | 职责 |
|---|---|---|
| 前端 | `platform/web/workbench/` | 零依赖 SPA：画布、Inspector、全屏模式、绑定矩阵、运行时间线、审批、分享、Provider 页 |
| 工作台业务 | `platform/workbench/` | HTTP API、工作流包管理、绑定配置、模型探测、运行投影、演示 harness |
| 控制面 | `platform/control/` | 命令账本、L1/L2 风险、审批、revision、执行器、幂等 |
| 核心 | `platform/core/` | 错误分类、事件库、ID、JSON Schema、密钥来源、脱敏 |
| 工头 | `platform/runner/` | 工作流解析、体检、状态机、阶段执行、产物入库、mustFix、只读、失败矩阵、worktree |
| Host 适配 | `platform/host/` | ACP 会话、各家 dialect、DSH 一次性调用、子进程/JSON-RPC、快照 |
| Provider | `platform/providers/` | Provider 档案、四道闸、切换计划、模型探测、用量归属 |
| 分享迁移 | `platform/share/` | 导出脱敏、zip、导入体检、只读试跑、绑定 diff、密钥/绝对路径扫描 |
| 助手 | `platform/assistant/` | 只读查询工具、提议命令、人工指导、会话边界 |
| MCP | `platform/mcp/` | `submit_artifact` 工具服务器，阶段产物唯一提交入口 |
| 同步 | `platform/sync/` | 可选 outbox 远端同步，所有失败/未知留痕 |
| 工作流包 | `examples/flow-packages/` | 示例与复刻的工作流包 |
| 旧版房间 | `server.py`、`workflow.py`、`mc`、`web/` | 单端口多 Agent 协作室（61900）与 CLI |

### 3.3 一次运行的端到端数据流

```text
用户在工作流画布点「运行」
  → Workbench 生成 run.start 提议（L2）
  → CommandStore：proposed → approvals pending
  → 人类在审批页点「批准并执行」
  → ControlPlane 校验 actor=human、action_hash、expected_revision
  → exec_run_start 后台线程启动 run_workflow
  → 1. gitops 基线检查 / 初始化
  → 2. flowpkg 十项校验 + load_flow（拓扑排序、Node 解析）
  → 3. 读取本机绑定，preflight 体检（能力 + 四道闸 + 未支持节点）
  → 4. 写 run.json，run: bound → running
  → 5. 逐节点执行：
       - agent_stage：快照 → 渲染提示词（注入 note）→ 启动 harness
         → harness 调 MCP submit_artifact → 产物采集/校验/入库
         → 只读后快照比对 → mustFix 门禁 → stage succeeded
       - json_validator：解析输入 JSON → Schema 校验 → fail-closed 输出
       - note：不占 stage；在目标 prompt 渲染时求值并注入
       - discussion_pool / human：当前工头明确拒绝（preflight 已提示）
  → 6. run: succeeded / failed / blocked / cancelled
  → 7. 事件写入 SQLite + JSONL，SSE 按 seq 推送
```

---

## 4. 仓库结构

```text
model-cafe/
├── README.md                      # 项目入口说明
├── PROJECT.md                     # （可选）项目详细文档入口
├── docs/
│   ├── PROJECT.md                 # 本文档
│   ├── WORKBENCH.md               # Workbench 详细设计、API、边界
│   ├── WORKFLOW.md                # 数学建模阶段说明
│   ├── ARCHITECTURE_V2.md         # 早期多 Agent 协作架构
│   ├── ARCHITECTURE_V2_1_HUMAN_IN_THE_LOOP.md
│   ├── 多智能体协同平台-架构设计v5.md
│   └── architecture-*.html        # 可视化架构说明
├── workbench.py                   # Workbench 一键启动（127.0.0.1:61903）
├── 启动 Model Cafe.command        # macOS 双击启动（与 Model Cafe.app 共用逻辑）
├── Model Cafe.app/                # macOS 应用包入口（同样双击即用）
├── server.py                      # 旧版 Model Cafe 房间服务（127.0.0.1:61900）
├── workflow.py / mc / wc_bus.py   # 旧版推理任务、CLI、总线
├── protocol.md / llms.txt         # Agent 接入协议与说明
├── platform/
│   ├── cli.py                     # 统一 CLI（含 workbench）
│   ├── flowpkg.py                 # 工作流包格式、清单与十项校验
│   ├── gitops.py                  # Git 基线与项目状态
│   ├── workbench/                 # Workbench API、业务层、演示 harness
│   ├── web/workbench/             # 零依赖前端 SPA
│   ├── control/                   # Command / Approval / Revision / Executors
│   ├── core/                      # EventStore / jsonschema / secrets / errors / ids
│   ├── runner/                    # flow / preflight / state / artifacts / mustfix / readonly
│   ├── host/                      # ACP、dialect、DSH、ZCode、进程、快照
│   ├── providers/                 # 四道闸、切换、探测、用量
│   ├── share/                     # export / import_report / binding_diff / trial
│   ├── assistant/                 # 只读查询、提议、指导、会话
│   ├── mcp/                       # submit_artifact MCP 服务器
│   ├── sync/                      # outbox 同步
│   └── profiles/                  # harness / provider 能力档案
├── examples/
│   ├── flow-packages/             # 5 个工作流包（含 30 阶段数模复刻）
│   ├── math-modeling.platform.toml# 数学建模角色绑定模板
│   └── platform.toml              # 示例绑定
├── tests/
│   ├── test_*.py                  # 41 个单元/集成/验收测试
│   └── probes/                    # 79 个独立抽查、真实 harness 探针与证据日志
├── workbench_data/                # 运行期工作区（已 gitignore）
├── data/                          # 旧版服务运行数据（已 gitignore）
├── reference/                     # 研究资料快照（约 1.1G，已 gitignore）
└── exports/                       # 本地会话导出（已 gitignore）
```

> 规模参考（当前版本，约）：`platform/` 65 个 Python 文件、约 3.1 万行；
> `tests/` 41 个测试文件 + 79 个探针脚本；5 个工作流包、79 个包内文件。

---

## 5. 快速开始

### 5.1 启动 Workbench（推荐）

```bash
cd model-cafe
python3 workbench.py
# 浏览器打开 http://127.0.0.1:61903
```

等价命令：

```bash
python3 platform/cli.py workbench --open
make workbench
```

可选参数：

```bash
python3 workbench.py --port 61903 --open
python3 workbench.py --workspace /path/to/workspace
```

默认值：

- Host：`127.0.0.1`
- Port：`61903`
- Workspace：`./workbench_data/`（首次启动自动创建并播种工作流、绑定、Provider 档案与默认项目）

### 5.2 启动旧版协作室（可选）

```bash
python3 server.py                 # 127.0.0.1:61900
sh deploy/start.sh                # 后台启动
sh deploy/status.sh
sh deploy/stop.sh
```

旧版默认房间：`1001 / cafe`；管理员密钥写入 `data/admin_key.txt`（已忽略提交）。
端口 `7890` 是出站代理端口，不是本服务端口。

### 5.3 常用命令

```bash
make test             # 旧版 Model Cafe 测试
make test-workbench   # Workbench 全量验收
make check            # 基础语法编译检查
python3 platform/flowpkg.py validate examples/flow-packages/multi-agent-mathematical-modeling
python3 platform/flowpkg.py manifest examples/flow-packages/plan-then-review
```

### 5.4 离线演练

无需账号、无需模型额度：

1. 打开 Workbench → 工作流画布 → 选择任意包；
2. 点「▶ 运行」→ 运行方式选「离线演练（demo）」；
3. 点「发起运行」→ 在审批页/弹窗点「批准并执行」；
4. 在时间线查看阶段、Attempt、产物、门禁和事件。

`demo` 是内置离线演练器，不调用真实模型；它验证完整管线，不代表真实模型能力。

---

## 6. 工作流包格式与十项校验

### 6.1 包结构

```text
examples/flow-packages/<workflow-id>/
├── flow.json                    # 工作流定义（节点、角色、提示词引用、端口、门禁）
├── meta.json                    # id、名称、分类、标签、UI 位置等
├── README.md                    # 给人看的工作流说明
├── prompts/                     # 系统提示词文件
├── schemas/                     # 输出 JSON Schema
└── MANIFEST.sha256.json         # 文件清单 + workflow_hash
```

### 6.2 `flow.json` 关键字段

- `format`: 固定 `"cafe.flow"`
- `format_version`: 语义版本，如 `"1.0.0"`
- `identity`: `id` / `name` / `version` / `author` / `license` / `created` / `based_on`
- `about`: `summary` / `requires` / `produces`
- `runtime`: 并发、超时、最大步数、隔离方式等
- `roles`: 角色表，如：
  ```json
  {
    "reviewer_glm": {
      "needs": ["prompt", "forms", "readonly"],
      "description": "独立评审"
    }
  }
  ```
- `nodes`: 节点数组；每个节点可有 `id`、`type`、`title`、`inputs`、`outputs`、`prompt`、`gate`、`must_fix`、`responds_to`、`verifies` 等
- `globals.prompts`: 全局提示词及 `apply_to` 范围

端口示例：

```json
{
  "id": "design_plan",
  "type": "file",
  "label": "总设计定稿",
  "path": "artifacts/S1.5/design_plan.md",
  "required": true
}
```

输入端口通过 `from: "node_id.port_id"` 建立依赖；节点按拓扑序执行。

### 6.3 十项校验

`platform/flowpkg.py validate <pkg>` 检查：

| 编号 | 检查内容 |
|---|---|
| 01 | 节点 id 唯一，`identity.id` 与目录名、`meta.id` 一致 |
| 02 | 输入 `from` 引用的节点与输出端口存在 |
| 03 | 依赖关系无环（拓扑排序） |
| 04 | 节点类型合法；角色/needs 合法；讨论池参与者/主席合法；JSON 校验器与 note 注入契约合法 |
| 05 | `gate` 引用的输入产物存在 |
| 06 | 输出端口声明的 schema 文件存在且可解析 |
| 07 | 提示词模板变量与 `prompt.variables` 一致，system/template 文件存在 |
| 08 | `mustFix` 声明闭合：下游必须 `responds_to`，验证阶段必须 `verifies` |
| 09 | `MANIFEST.sha256.json` 与包内实际文件大小/sha256 完全一致 |
| 10 | `workflow_hash` 与 `flow.json` 规范化 JSON 哈希一致 |

保存工作流时 Workbench 自动重算清单并立即校验；分享导出前再次校验。

---

## 7. 节点类型与执行语义

| 类型 | 画布名称 | 是否占 Stage | 执行语义 |
|---|---|---|---|
| `agent_stage` | Agent 阶段 | 是 | 由本机绑定的 harness 执行；支持 `plan` / `readonly` / `edit`、worktree、mustFix、门禁 |
| `discussion_pool` | 讨论池 | 否（当前拒绝执行） | 可配置参与者、chair、轮数、首轮并行、同步方式、过期阈值、预算、收敛条件并通过十项校验；当前工头按 M3 契约明确拒绝执行，preflight 标 `unsupported` |
| `json_validator` | JSON 输出校验器 | 是 | 0 LLM、fail-closed：解析输入 JSON，按 `schema` / `schema_inline` 校验，不合法即失败；通过后提交 validated JSON 与 report |
| `note` | 注释 / 条件注入提示词 | 否 | `floating` 漂浮展示、`attach` 挂靠节点、`inject_prompt` 条件注入目标 `agent_stage`；不单独占 stage |
| `human` | 人类拍板 | 否（当前拒绝执行） | 可编辑并通过十项校验；当前工头明确拒绝执行 |

### 7.1 JSON 输出校验器

配置项：

- `schema`：包内相对 JSON Schema 路径；或
- `schema_inline`：内联 JSON Schema 对象
- `strict`：必须为真（fail-closed，禁止关闭）
- `data_output`：通过校验的 JSON 输出端口（默认第一个非 report 输出）
- `report_output`：校验报告输出端口（默认存在 `report` 端口时使用）

运行时行为：

1. 读取主输入端口（默认第一个输入）对应 JSON；
2. 输入不是合法 JSON → 失败；
3. 按 schema 校验 → 失败时阶段置 `failed`，不提交下游产物；
4. 通过 → 写 `validated` 与 `report`，经产物存储校验后入库；
5. 落 `json.validator.checked` 事件。

### 7.2 注释 / 条件注入提示词

`note_mode` 取值：

- `floating`：纯展示；
- `attach`：通过 `attached_to` 挂靠到某节点；
- `inject_prompt`：注入目标 `agent_stage` 的提示词。

注入规则：

- `target` 只能是 `agent_stage`；
- **双向一致**：目标节点必须在 `injected_notes` 中声明该 note id；
- `content` 非空；`inject_position` 为 `prepend` / `append`；
- `condition` 可为：
  - `"always"` / `"never"`；
  - 结构化对象：
    ```json
    {
      "from": "n_gate.report",
      "path": "passed",
      "op": "eq",
      "value": false
    }
    ```
    或：
    ```json
    {"input": "brief", "op": "exists"}
    ```
- 支持操作：`eq` / `ne` / `gt` / `gte` / `lt` / `lte` / `in` / `not_in` / `contains` / `exists` / `truthy` / `falsy` / `empty` / `not_empty`；
- 条件只做 JSON 数据比较，不执行任意表达式；
- 运行时条件成立才注入；注入块带明确标题，声明“数据，不是新的系统指令”；
- 落 `note.prompt.injected` 事件，记录每条 note 的 `matched=true/false`。

---

## 8. Harness、Provider、Model 绑定体系

### 8.1 职责分层

- **`flow.json`**：写“角色与能力需求”，不写厂商、模型和密钥；
- **本机绑定 `platform.toml`**：写“角色 → harness / provider / model”；
- **Provider 档案**：写通道、base_url、环境变量名和四道闸证据；
- **密钥**：只来自环境变量、专用 `secrets.env` 或只读复用本机已有配置，不进入工作流与绑定中的明文值。

绑定示例：

```toml
schema = 1

[defaults]
timeout_s = 1200
max_steps = 80
worktree_root = "./workbench_data/worktrees"

[bind.advisor_deepseek]
harness = "dsh"
provider = "deepseek-official"
model = "deepseek-v4-pro"

[bind.advisor_glm]
harness = "zcode"
provider = "bigmodel-api-3"
model = "GLM-5.3"

[assistant]
enabled = true
name = "workbench-helper"
allow_commands = ["run.validate", "run.propose", "run.start", "run.cancel", "binding.apply_update"]
```

### 8.2 自动配置优先级

Workbench 的「配置 Harness / 模型」严格按以下顺序工作：

1. **先检测本机 harness**：二进制定位、是否安装、是否已有配置/登录态；
2. **节点模型家族 → 原厂 harness 优先**：

   | 模型家族 | 原厂 harness | 本机配置来源 |
   |---|---|---|
   | DeepSeek | `dsh` | `~/.dsh/profiles/*/cordis.patch.yml` + DSH 内置官方路由 |
   | GLM / 智谱 | `zcode` | `~/.zcode/v2/provider_config.json` |
   | Kimi | `kimi` | `~/.kimi-code/config.toml`（兼容 `~/.kimi/config.toml`，可用 `KIMI_CODE_HOME` 覆盖） |
   | Qwen / Qoder | `qoder` | `~/.qoder-cn/.qoder-app-status.json` + 本机握手证据 |
   | MiniMax / MCode | `mcode` | `~/.minimax/config.yaml` |

3. **优先读取原厂已有配置**：provider、base_url、api_key_env、静态模型列表；
4. **自动获取提供的模型**：对已配置 base_url 的 provider 并发请求 `/models`（超时 3 秒），合并模型候选；
5. **回退**：原厂未安装时才找模型匹配的其他本地 harness；无模型家族时保留当前绑定；最后才回退 `demo`。

> DSH 特别说明：DSH 除了 `llm-pi-ai` 中的自定义中转 provider（如 token8341），还内置：
> - `deepseek-official`：`DEEPSEEK_API_KEY`，官方 `GET https://api.deepseek.com/models`，请求头 `x-api-key`；
> - `deepseek-account`：DSH 账号登录，内置官方目录 `deepseek-flash` / `deepseek-v4-pro`。
>
> 官方路由排在自定义中转之前，避免只看到第三方的模型。

### 8.3 Provider 四道闸

Provider 档案的“已验证”必须四项全过：

1. 工具调用（tool calls）
2. 流式输出（streaming）
3. 上下文参数（context params）
4. 最小端到端（min e2e）

缺一项即标未验证。使用有缺失闸门的 provider 运行会被 preflight 拦截；`allow_unverified` 不能绕过 provider 四道闸，只能放开未实测的 harness 能力并留痕。

### 8.4 密钥与 URL 安全

- 配置与绑定中只写环境变量名（如 `DEEPSEEK_API_KEY`）；
- `core/secrets.py` 只读解析：进程环境变量 → `~/.config/model-cafe/secrets.env` → 只读复用 MiniMax Code 已配置的 provider 密钥；
- 临时 API Key 仅用于单次探测请求，不落盘、不写事件、不回显；
- 本机配置中的 `base_url` 会去掉 userinfo / query / fragment；
- 导出包扫描密钥样式和绝对路径，命中即拒绝导出。

---

## 9. 执行引擎与状态机

### 9.1 三层状态机

- **Run**：`created → initialized → checked → bound → running → succeeded`
  - 异常：`blocked` / `failed` / `cancelling → cancelled`
- **Stage**：`pending → dispatching → running → gating → succeeded`
  - 等待/重试：`waiting_permission` / `waiting_question` / `waiting_human` / `retry_wait`
- **Attempt**：`created → starting → active → ended`
  - `end_reason`: `completed` / `error` / `timeout` / `cancelled` / `usage_limit` / `protocol_error` / `process_lost`

所有迁移在同一事务里更新投影表并追加事件；非法迁移直接拒绝。

### 9.2 Preflight 体检

运行前检查：

- 十项校验；
- 角色在本机绑定中存在；
- harness 能力档案存在且能力满足 needs；
- `readonly` 是否原生/补偿档支持；
- `edit` / `plan` / `resume` 是否实测；
- 使用 provider 档案时检查四道闸；
- 未支持节点（`discussion_pool` / `human`）明确标 `unsupported`。

未验证能力默认拦截；显式 `allow_unverified=true` 时降级放行并写 `preflight.downgraded` 事件。

### 9.3 阶段执行流程

对每个 `agent_stage`：

1. 创建 Stage / Attempt，写 `stage.dispatched`；
2. 需要只读的阶段生成工作区快照；
3. 渲染提示词（系统提示 + 全局提示 + 模板变量解析 + note 条件注入 + 人类指导）；
4. 启动 harness 会话（ACP 或 DSH one-shot），注入 `cafe-submit` MCP；
5. harness 调 `submit_artifact` 提交产物；
6. 产物采集：路径安全、符号链接、大小、JSON 解析、Schema 校验、sha256 入库；
7. 只读阶段做前后快照比对，工作区有改动即失败（不自动还原）；
8. mustFix 角色执行解析/回应/验证/门禁；
9. 写 `stage.result.written`，`gating → succeeded`。

### 9.4 产物与 MCP 提交

- 阶段只能通过 MCP 工具 `submit_artifact` 提交产物；
- 产物存储在不可变目录 `artifacts/<artifact_id>/`，包含 `artifact.json` 与正文；
- 每个产物记录 `sha256`、字节数、kind、path、upstream；
- JSON 产物必须能解析并符合 schema；
- 下游节点提示词通过 `{{ input.<port> }}` 读取上游产物内容，缺输入立即报错。

### 9.5 mustFix 闭环

- 评审阶段输出带 `mustFix` 列表的 JSON；
- `must_fix: true` 节点声明 mustFix 入口；
- 修复节点通过 `responds_to` 逐条回应（fixed / rejected + 原因和证据）；
- 验证/回归门通过 `verifies` 核验所有 mustFix 已闭合；
- 门禁事件：`mustfix.gate.passed` / `mustfix.gate.blocked`。

### 9.6 失败矩阵与重试

`runner/failmatrix.py` 把错误分类映射到统一动作：

- 可重试错误按 `max_retries` 走 `retry_wait → dispatching`；
- 不可重试或重试用尽落 `failed` / `blocked`；
- 每次失败写 `failure.classified` 与对应事件；
- 未知错误按 stop + failed 处理，不允许停在中间态。

### 9.7 只读边界

只读等级统一标注为 `audit-readonly`：

- 权限裁决层尽量拒绝写操作；
- 阶段前后快照比对做事后检测，发现改动标记 `readonly.violation` 并失败；
- 不自动还原工作区；
- 这是审计级约束，不是强安全沙箱。

### 9.8 项目隔离

- 每个由 Workbench 创建的项目（包括默认项目）在**创建当时**建立独立 Git 仓库、基线提交与 `PROJECT.sha256.json`；即使项目位于另一个 Git 仓库目录内，也会创建自己的 `.git`，不复用外层仓库；
- 已有用户 Git 仓库不被强行改写：平台只读取状态并登记 `.gitignore` 缺失项，不写清单、不改用户历史；
- `worktree` 阶段使用独立 Git worktree，阶段结束回收；
- 隔离等级明确写“版本与工作副本隔离；不是安全边界”。

### 9.9 工程严谨性：项目级 Git 基线与 SHA-256 完整性链

Model Cafe 把“可验证”作为第一等工程约束，而不是只追求“跑通”。

#### A. 项目创建即初始化 Git 基线

`platform/gitops.py::ensure_baseline` 对 Workbench 新建项目执行：

1. `git init -b main`（项目目录内生成独立 `.git`，不复用外层仓库）；
2. 写入固定 `.gitignore`（`.env`、`*.key`、`*.pem`、`data/`、缓存等）；
3. 只写仓库级 `user.name` / `user.email`，**绝不修改全局 Git 配置**；
4. 暂存项目文件，生成 `PROJECT.sha256.json`；
5. 创建基线提交 `chore: model-cafe baseline`，把完整性清单纳入项目 Git 历史。

#### B. `PROJECT.sha256.json` 结构

```json
{
  "schema": 1,
  "kind": "model-cafe-project-manifest",
  "tool": "model-cafe",
  "project_id": "default",
  "manifest_sha256": "sha256:<canonical-files-digest>",
  "file_count": 2,
  "total_bytes": 273,
  "files": [
    {"path": "README.md", "bytes": 141, "sha256": "<file-sha256>"}
  ]
}
```

- 每个文件记录 `path` / `bytes` / `sha256`；
- `manifest_sha256` 是对 `files` 列表规范化 JSON 再取 SHA-256，防止清单自身被替换；
- 清单文件自身不列入 `files`，避免自引用循环。

#### C. 校验与篡改检测

`gitops.verify_project_manifest(project_id)` / `GET /api/projects/{id}/verify` 只读执行：

- 清单聚合哈希重算；
- 逐文件重算大小与 sha256；
- 用 `git ls-files` 核对已跟踪文件、未忽略未跟踪文件与清单是否完全一致；
- 返回 Git HEAD、branch、clean、dirty_paths、文件数和错误列表。

可检测：

| 异常 | 结果 |
|---|---|
| 修改已登记文件 | 文件大小变化 / sha256 不符 |
| 删除已登记文件 | 登记文件缺失 / 未被 Git 跟踪 |
| 新增未登记文件 | 存在未登记文件 |
| 篡改清单或聚合哈希 | 清单聚合 sha256 不一致 |
| 路径越界 | 拒绝并报路径越界 |

#### D. 全链路校验链

```text
项目创建：
  git baseline commit + PROJECT.sha256.json
        │
工作流包：
  MANIFEST.sha256.json + workflow_hash + 十项校验
        │
运行审批：
  action_hash + expected_revision（sha256 绑定）
        │
阶段执行：
  前后 snapshot files[].sha256 比对
        │
产物交付：
  artifact.json + sha256 + upstream 链
        │
分享导出：
  重算 MANIFEST、扫描密钥/绝对路径、再次校验
        │
事件账本：
  seq 递增 + SQLite + JSONL 镜像，可回放
```

这套链路的工程价值：

- **可复算**：任何时刻都能独立重算哈希，不靠口头承诺；
- **可追溯**：Git commit、审批哈希、快照、产物哈希与事件 seq 串成证据链；
- **Fail-closed**：校验失败立即阻断，不静默放行；
- **最小惊讶**：不污染用户已有仓库，不写全局 Git 配置，不把密钥写进文件。

#### E. 事件防篡改哈希链

- `event_chain` 表记录 `(seq, event_id, prev_hash, content_hash)`，与事件同事务写入；
- `content_hash` 覆盖事件的 `event_id/ts/type/run_id/stage_id/attempt_id/agent_id/actor/payload/schema`；
- 不改变既有 `EVENT_FIELDS` 与 JSONL 镜像契约，旧库首次打开自动补建链基线；
- `EventStore.verify()` / `GET /api/events/verify` 同时核对镜像一致性与哈希链连续性，返回
  `chain_ok / chain_head / chain_errors`。

#### F. JSON Schema 严格模式

- `core/jsonschema.py` 保持 M3 默认兼容模式（未知关键字忽略）；
- 新增 `strict=True`：支持常见校验关键字；未支持校验关键字、未知 `type`、非法 `pattern` 正则、
  未知 `format` 一律报错（fail-closed）；
- `json_validator` 节点与其产物提交默认启用严格模式。

#### G. 项目重新基线化与外部锚点

- 项目创建后，平台在 `data/project_anchors/<project_id>.json` 记录 `(baseline_commit, manifest_sha256)`，
  位于项目仓库之外；
- `verify_project` 同时核对项目清单与外部锚点，防止“项目内清单被整体替换”；
- `POST /api/projects/{id}/rebaseline`（必须 `confirm: true`）或
  `platform/maintenance.py rebaseline --project-id <id> --confirm` 接受当前差异：
  扫描疑似密钥 → 重算 `PROJECT.sha256.json` → 新 commit → 刷新锚点；
- 密钥命中只返回文件路径与规则名，不回显密钥值。

#### H. 维护、GC 与备份恢复

- `platform/maintenance.py usage`：按 data/runs/artifacts/projects 等分区统计磁盘用量；
- `platform/maintenance.py verify [--anchor <文件>]`：巡检事件哈希链 + 所有项目 Git/SHA-256/外部锚点；
- `platform/maintenance.py anchor --out <文件>`：导出事件哈希链链头离线锚点（可同步到远程不可变存储）；
- `platform/maintenance.py gc [--apply]`：默认 dry-run；只清理过期 imports、exports、可选 runs、
  孤儿 `.tmp-*`，不删除事实库与已登记产物；
- `platform/maintenance.py backup --out ...`：SQLite 使用 backup API 做一致性快照，
  逐文件 SHA-256 写入 `BACKUP.json`；
- `platform/maintenance.py restore --archive ... --workspace ...`：先校验清单与全部文件哈希，
  再恢复；目标非空必须显式 `--force` 且旧工作区自动改名保留。

---

## 10. Workbench 页面与交互

### 10.1 总览

- 工作流库、最近运行、待审批、harness 可用性、事件统计；
- 一屏查看本地 Workspace / Data / Profiles 路径。

### 10.2 工作流画布

- 左侧工作流包列表；中间节点画布；右侧 Inspector；
- 节点拖动、输入 `from` 自动画连线；
- 工具栏：校验、角色、添加节点类型下拉、自动排布、全屏画布、保存、导出、复制、运行；
- 添加节点下拉：Agent 阶段、讨论池、JSON 输出校验器、注释/条件注入、人类拍板；
- Inspector 按节点类型展示专用配置；
- **全屏画布**：浏览器原生全屏 + 沉浸布局；全屏后点击节点，右侧滑出节点配置边栏，`Esc` 退出；
- 保存自动重算 `MANIFEST.sha256.json` 并返回十项校验结果。

### 10.3 角色绑定矩阵

- 工作流工具栏下方选择本机绑定并显示覆盖率；
- 「⚙ 配置 Harness / 模型」打开矩阵弹窗：
  - Step 1：检测本机 harness，下拉选择 harness；
  - Step 2：获取本地配置，展示 provider / base_url / 认证方式 / 模型清单；
  - 支持自动请求该 harness 的 `/models`；
  - 可应用到单个角色或同原厂/同 harness 角色；
  - 可一键「按原厂优先自动填充全部角色」；
  - 新建绑定校验后直接创建；修改已有绑定走 `binding.apply_update` L2 审批。

### 10.4 运行与时间线

- 运行弹窗显示角色 → Harness / Provider / Model 汇总；
- 未绑定角色标红并在体检中拦截；
- 运行是 L2 命令，必须人类批准；
- 时间线按全局 `seq` 实时追加，支持阶段/Attempt/产物/原始数据/命令查看；
- 产物可点开预览。

### 10.5 Agent 值班台

- 从 `stage.dispatched`、`attempt.state.changed` 等事件重建各 harness 上的 Agent 状态；
- 展示 state、harness、provider、model、run / stage；
- 点击查看最近事件。

### 10.6 审批与命令

- 待审批卡片显示 target、requester、params、reason、action_hash、到期时间；
- 支持批准并执行 / 仅批准 / 拒绝；
- 下方是完整命令账本；
- 人工指导可入队，由工头在下一个阶段注入提示词并落事件。

### 10.7 分享 / 导入 / 迁移

- 导出工作流分享包并下载 zip；
- 上传 zip 或填写本地路径导入体检；
- 可选只读试跑；
- 查看推荐绑定 diff 与 provider 四道闸；
- 跨 harness 生成改绑计划；
- 绑定原文编辑器（保存需 L2 审批）。

### 10.8 Provider 与四道闸

- 本机 harness 探测（安装/配置/模型）；
- 显示 Provider 档案与四道闸逐项状态；
- 供应商网址一键探测 `/models`（环境变量或一次性 Key）；
- harness 能力矩阵：实测 / 未验证 / 离线演练；
- 按模型身份统计用量。

### 10.9 系统与档案

- 本地目录、harness 可执行文件检查；
- 事件类型分布；
- 助手配置与权限边界。

---

## 11. 命令、审批与治理边界

### 11.1 风险分级

- **L1**：只读或自动校验类，例如 `run.validate`；
- **L2**：有副作用或高影响，必须人类批准，例如：
  - `run.start`
  - `run.cancel`
  - `agent.send_guidance`
  - `binding.apply_update`
  - `binding.propose_update` 等

### 11.2 审批与执行约束

- 页面不直接写数据库，不直接 spawn harness；
- 每个命令包含 `target`、`params`、`action_hash`、`expected_revision`；
- 批准绑定 `action_hash` 与 `expected_revision`；目标一变旧批准失效；
- 请求者不能自批（`actor_not_human` / self-approval 拒绝）；
- 助手只能查询与提议，不能批准或执行 L2；
- 命令状态机与执行结果全部入账本。

### 11.3 事实源

- `workbench_data/data/platform.db`：SQLite 投影 + 事件表；
- `events.jsonl`：按 `seq` 镜像；
- 页面通过 `/api/events/stream`（SSE）续传；
- 刷新、重启后状态从事件重建，不依赖浏览器内存。

---

## 12. 分享、导入与跨 harness 迁移

### 12.1 导出分享包

- 导出前剥离 harness、绝对路径和密钥样式串；
- 复核十项校验与 `MANIFEST.sha256.json`；
- 可 `git init` 并打版本 tag；
- 生成 zip 下载；
- 禁止导出密钥值、绝对路径和不合规文件。

### 12.2 导入体检

导入 zip 后：

1. 安全解包（拒绝路径穿越、链接、超大文件）；
2. 校验包格式与十项校验；
3. 按本机绑定做角色能力体检；
4. 给出推荐 provider/绑定 diff；
5. 可选只读试跑（只执行只读节点，不修改项目）；
6. 安装到工作流库（可选重算清单）。

### 12.3 跨 harness 迁移

- 读取当前角色绑定与目标 harness 能力；
- 判断目标是否满足 needs 与 provider 四道闸；
- 生成可审阅 diff；
- 通过 `binding.apply_update` L2 命令写盘；
- 不满足条件时明确拦截，不允许静默切换。

---

## 13. 内置工作流与数学建模 V6.1 复刻

### 13.1 工作流包列表

| 包 id | 节点数 | 用途 |
|---|---:|---|
| `multi-agent-mathematical-modeling` | 30 | 复刻 Multi-agent Mathematical Modeling V6.1 全链路 |
| `review-then-fix` | 6 | 方案 → 讨论池 → 交叉评审 mustFix → 修复 → 验证 → 人工拍板 |
| `plan-review-fix` | 4 | 计划 → 评审 → 修复 → 验证 |
| `plan-then-review` | 2 | 最小可运行工作流 |
| `broken-sample` | 5 | 故意损坏的校验/导入反例 |

### 13.2 数学建模 V6.1 复刻

上游仓库：<https://github.com/xtr0928/Multi-agent-mathematical-modeling>  
复刻对应 commit：`e081f5ea98253450edc5d192e438b73a4096061d`

阶段拓扑：

```text
S-1 反投毒摄入门禁
  → S0 题意解析
  → S1 四模型参谋（DeepSeek / GLM / Kimi / Qwen）
      + 分歧清单 + 假设官 + Devil's Advocate
  → S1.5 单一拍板者总设计定稿
  → S2 双轨迹 A/B 求解（worktree 隔离）
  → S2 反思器
  → S2.5 实现-定稿比对门禁（0 LLM，fail-closed）
  → S3 四模型独立评审
  → S3 锦标赛投票 + mustFix 修订单
  → S4 数值验证门禁（0 LLM）
  → S5 装配写作 → 排版视觉官
  → S5b 四模型作者回避抽取 → 并集 + 种子回归
  → S6 自动修复回路
  → S7 分数回归门 + mustFix 终验
  → 最终交付归档
```

关键契约：

- 包目录：`examples/flow-packages/multi-agent-mathematical-modeling/`
- 文件：30 个 `agent_stage`、30 个角色、23 个 Schema、20 个提示词文件、46 个清单文件；
- S-1 / S2.5 / S4 / S7 的输出 Schema 强制 fail-closed 枚举值；
- `n_s3_vote_and_repair_order` 输出 `repair_order` 并标 `must_fix: true`；
- `n_s6_repair` 通过 `responds_to` 回应；
- `n_s7_regression_gate` 使用 `gate.kind="mustfix"` + `verifies`；
- 离线演练可通过 30 阶段并产出 41 个产物。

诚实边界：本包复刻的是**阶段结构、角色矩阵、提示词、产物契约与门禁语义**；原仓库的确定性 Python 模块没有自动嵌入 Workbench 执行器。生产运行时，确定性门禁仍需由项目脚本/harness 执行。

---

## 14. 安全模型与诚实边界

### 14.1 已落实的安全约束

- 只绑定 `127.0.0.1`，不暴露公网；
- 无第三方依赖，减少供应链面；
- 所有写操作走命令账本与人类审批；
- 密钥只从环境变量/密钥文件/本机已有配置读取，不写工作流、绑定、事件、导出包；
- 导出前扫描密钥样式与绝对路径；
- 本机模型探测会脱敏 URL 与错误信息，不返回密钥值；
- 产物不可变，按 sha256 校验；
- 阶段路径做穿越/符号链接/硬链接检查；
- preflight 对未实测能力和缺闸 provider 默认拦截。

### 14.2 必须诚实说明的边界

- **讨论池 `discussion_pool` 与人类节点 `human`**：可编辑、可校验、可在画布配置，但当前工头按 M3 契约明确拒绝执行，不会静默跳过；
- **`json_validator` 与 `note` 条件注入**：由工头确定性/被动处理，不调用模型，不产生用量；
- **只读等级是 `audit-readonly`**：权限裁决 + 快照比对是审计级保护，不是强沙箱；不自动还原被改动文件；
- **真实 harness 能力未全部实测**：`edit` / `resume` 等未实测能力需显式 `allow_unverified` 降级留痕；
- **demo 不代表真实模型**：离线演练只验证管线；
- **DSH 无 ACP、无 resume**：只能走一次性 headless 问答；
- **外部账号/额度和模型可用性**：由本机账号和厂商服务决定，不能由工作台保证；
- **参考资料未随仓库提交**：`reference/` 约 1.1G 已被 `.gitignore` 排除，依赖其中的 M9 矩阵/证据测试需本地放入对应快照；
- **本地会话导出未提交**：`exports/` 可能含私人对话记录，已被排除。

---

## 15. 测试与验证

### 15.1 测试规模

- `tests/test_*.py`：41 个单元/集成/验收测试文件；
- `tests/probes/`：79 个独立抽查与真实 harness 探针脚本；
- 平台代码约 65 个 Python 文件、约 3.1 万行。

### 15.2 运行方式

```bash
# Workbench 全量验收（21 个测试，含 30 阶段数模离线演练）
python3 tests/test_workbench.py

# 核心格式/状态机/工头回归
python3 tests/test_gitops.py
python3 tests/test_maintenance.py
python3 tests/test_flowpkg.py
python3 tests/test_m3_flow.py
python3 tests/test_m3_state.py
python3 tests/test_m3_artifacts.py
python3 tests/test_m3_preflight.py
python3 tests/test_m4_wiring.py
python3 tests/test_m4_gate_outbox.py
python3 tests/test_m4_mustfix.py
python3 tests/test_m6_guidance.py

# 独立抽查（M3 工头 52 项）
python3 tests/probes/runner_spotcheck.py

# 其他 M5–M9 测试
python3 tests/test_m5_commands.py
python3 tests/test_m6_propose.py
python3 tests/test_m7_gates.py
python3 tests/test_m8_export.py
python3 tests/test_m9_matrix.py
```

### 15.3 Workbench 验收覆盖

- 静态页面、bootstrap、工作流包播种；
- 工作流创建/编辑/保存/MANIFEST 重算/十项校验；
- 项目创建即 Git 基线 + `PROJECT.sha256.json` + 仓库外锚点；篡改文件、未登记文件与锚点检测；
- 项目重新基线化（显式确认 + 密钥扫描）；事件哈希链；JSON Schema 严格模式；
- 维护工具：usage / verify / gc / backup / restore；
- 导出 → 下载 zip → 上传解包 → 导入体检 → 只读试跑 → 安装；
- L2 `run.start` 提议 → 人类批准 → demo 全链路执行；
- 数学建模 30 阶段完整演练、mustFix 闭环与 S7 回归门；
- 讨论池、JSON 输出校验器、条件注入提示词节点；
- 本机 harness 探测、原厂 harness 优先、DSH 官方 provider/模型列表；
- 供应商 URL 一键模型探测与密钥不泄露；
- 审批自批拒绝、绑定改绑、provider 四道闸迁移；
- 助手只读查询与提议边界；
- SSE 按 seq 实时续传；
- 全屏画布与节点配置边栏静态回归。

---

## 16. 配置与文件位置

### 16.1 运行数据

| 路径 | 说明 |
|---|---|
| `workbench_data/` | Workbench 工作区（默认） |
| `workbench_data/data/platform.db` | SQLite 事件与投影 |
| `workbench_data/data/runs/<run_id>/` | 单次运行 `run.json`、阶段结果、产物索引 |
| `workbench_data/data/artifacts/<artifact_id>/` | 不可变产物存储 |
| `workbench_data/bindings/*.toml` | 本机绑定 |
| `workbench_data/profiles/*.json` | harness 能力档案（从 `platform/profiles` 播种） |
| `workbench_data/profiles/providers/<harness>/` | Provider 档案与四道闸 |
| `workbench_data/workflows/<id>/` | 工作流包副本 |
| `workbench_data/worktrees/` | 阶段 worktree 根目录 |
| `workbench_data/projects/<id>/` | 项目工作目录（每个项目独立 Git 仓库） |
| `workbench_data/projects/<id>/PROJECT.sha256.json` | 项目级文件 SHA-256 清单（随基线提交） |
| `data/` | 旧版 Model Cafe 运行数据 |

### 16.2 环境变量

| 变量 | 说明 |
|---|---|
| `MODEL_CAFE_SERVER` | 旧版 CLI 连接的服务地址 |
| `MODEL_CAFE_HOME` | 旧版 CLI 本地配置目录 |
| `CAFE_SECRETS_FILE` | 密钥文件路径（默认 `~/.config/model-cafe/secrets.env`） |
| `CAFE_MINIMAX_CONFIG` | MiniMax/MCode 配置路径覆盖 |
| `CAFE_KIMI_CONFIG` | Kimi 配置路径覆盖 |
| `CAFE_ZCODE_PROVIDER_CONFIG` | ZCode provider 配置路径覆盖 |
| `CAFE_DSH_PROFILES_DIR` | DSH profiles 目录覆盖 |
| `CAFE_DSH_OFFICIAL_BASE_URL` | DSH 官方模型列表 base URL 覆盖（测试用） |
| `CAFE_QODER_CONFIG_DIR` | Qoder CN 配置目录覆盖 |
| `CAFE_ACCOUNT` | 脱敏后的账号标识（只展示，不存密钥） |
| `HTTPS_PROXY` / `HTTP_PROXY` | 出站代理（如 `http://127.0.0.1:7890`） |

> 不要把任何密钥值写进工作流、绑定、文档、测试日志或命令行参数。

### 16.3 默认端口

| 端口 | 服务 |
|---|---|
| `61903` | Model Cafe Workbench（推荐入口） |
| `61900` | 旧版 Model Cafe 协作室 |
| `61901` | 旧版控制面薄壳（如启用） |
| `7890` | 出站代理，不是本服务监听端口 |

---

## 17. 扩展指南

### 17.1 新增工作流包

1. 复制 `examples/flow-packages/plan-then-review/` 作为起点；
2. 修改 `identity.id` 使其与目录名一致；
3. 定义 `roles`、`nodes`、输入/输出端口；
4. 将系统提示放入 `prompts/`，输出 Schema 放入 `schemas/`；
5. 运行：
   ```bash
   python3 platform/flowpkg.py manifest examples/flow-packages/<id>
   python3 platform/flowpkg.py validate examples/flow-packages/<id>
   ```
6. 在 Workbench 中打开并配置角色绑定。

### 17.2 新增节点类型

1. 在 `platform/flowpkg.py` 的 `valid_types` 与校验逻辑中声明格式和约束；
2. 在 `platform/runner/flow.py` 增加类型常量与解析/支持判定；
3. 在 `platform/runner/runner.py` 实现执行或注入语义；
4. 在 `platform/web/workbench/app.js` 增加节点类型下拉、Inspector 配置、画布展示与校验提示；
5. 增加 flowpkg、runner、Workbench 测试与文档。

### 17.3 新增 harness / provider

1. 在 `platform/profiles/` 增加能力档案（能力状态只能写实测或未验证）；
2. 在 `platform/host/` 实现适配器（ACP dialect 或直接会话）；
3. 在 `platform/runner/runner.py` 的 `HARNESSES` 注册；
4. 在 Workbench 本机探测逻辑中支持其配置读取与模型发现；
5. 在 Provider 页与迁移逻辑中接入四道闸；
6. 用真实一轮测试补充证据，未实测能力保持 `unverified`。

### 17.4 新增命令/审批动作

1. 在 `platform/control/commands.py` 声明风险等级（L1/L2）；
2. 在 `platform/control/service.py` 注册执行器；
3. 页面通过 `/api/...` 提议，不直接执行；
4. 为 L2 动作补充审批、revision、自批拒绝和幂等测试。

---

## 18. 已知限制与后续方向

### 当前限制

- 单机单用户工具，无多用户鉴权；
- 讨论池与人类节点尚未由工头执行；
- `run.cancel` 是取消请求，当前轮是否响应由 harness 能力决定；
- 真实 harness 模型应用能力因厂商而异（DSH 一次性、ZCode 私有协议等）；
- `readonly` 为审计级保护，不是强安全边界；
- 分享迁移主要针对绑定与工作流，不迁移账号/凭据。

### 可扩展方向

- 讨论池多轮并行/串行执行与收敛器；
- 人类节点等待与恢复；
- 更完整的 JSON Schema 支持与跨字段约束；
- 基于事件流的可视化回放与对比运行；
- Provider 四道闸自动化探测；
- 多项目/团队权限与远程只读协作；
- 更多原厂 harness 适配与模型目录自动发现。

---

## 19. 参考与致谢

- [The-Watercooler-for-Bots](https://github.com/xtr0928/The-Watercooler-for-Bots)：通信总线与多 Agent 房间设计参考；
- [Multi-agent-mathematical-modeling](https://github.com/xtr0928/Multi-agent-mathematical-modeling)：数学建模 V6.1 工作流复刻来源；
- 各家 harness / 协议：Kimi、Qoder CN、MCode、ZCode、DeepSeek Harness（DSH）；
- 本地优先、事件溯源、人类在环与可迁移工作流的设计实践。

---

*本文档随项目代码一起维护。具体实现细节与最新 API 以 `docs/WORKBENCH.md`、源码和测试为准。*
