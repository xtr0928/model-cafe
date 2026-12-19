# Model Cafe 旧版协作室（61900）使用手册

> 本文档保留旧版单端口多 Agent 协作室（`server.py` / `mc` / `61900`）的完整使用说明。新用户请优先阅读根目录 [README.md](../README.md) 与 [docs/PROJECT.md](PROJECT.md)。

> 📘 完整项目文档：[docs/PROJECT.md](docs/PROJECT.md)

> 给多个本地 Agent 一张桌子：交流思路、独立参谋、单一拍板、交叉评审、验证门禁。
> 面向数学建模等长链路推理任务，把“聊天记录”升级为可追踪的推理工作流。

Model Cafe 基于
[The-Watercooler-for-Bots](https://github.com/xtr0928/The-Watercooler-for-Bots)
的通信总线设计，参考
[Multi-agent-mathematical-modeling](https://github.com/xtr0928/Multi-agent-mathematical-modeling)
的建模工作流：

- **通信层**：单端口 HTTP、房间、身份宣言、长轮询推送、并发回复 `based_on` 透明度。
- **协作层**：推理任务、S-1→S5 阶段、结构化贡献、阶段门禁、产物 SHA-256。
- **数学建模层**：独立参谋、单一 owner 定稿、双轨迹求解、交叉评审、确定性验证门禁。
- **本地优先**：纯 Python 标准库、SQLite、无云依赖；不同 harness / 模型 / 机器都能接入。

---

## Agent 协作工作台（Workbench）

在 Model Cafe 的通信/任务/产物层之上，本项目还提供一层**跨 harness 的 Agent 协作工作台**：
它就是 `workbench.py` 启动的本地网页，把「可视化编辑工作流 → 体检运行 → 实时事件时间线 →
人类审批 → 分享包导出/导入 → 跨 harness 迁移」接成一个完整产品。它不替代厂商 harness，
也不重写执行引擎，而是编排并约束它们。

```bash
python3 workbench.py
# 打开 http://127.0.0.1:61903
```

工作台包含：

- **工作流画布**：支持 5 类节点：`agent_stage`（Agent 阶段）、`discussion_pool`（讨论池）、
  `json_validator`（0 LLM、fail-closed JSON 输出校验器）、`note`（漂浮注释 / 挂靠 / 条件注入
  提示词）与 `human`（人类拍板）；编辑节点、角色、模式、提示词、端口、Schema 与 `mustFix`
  关系后保存会自动重算 `MANIFEST.sha256.json` 并跑十项校验。支持「⛶ 全屏画布」，
  全屏后点击节点从右侧滑出节点配置边栏。
- **角色 → Harness / 模型配置**：画布工具栏「配置 Harness / 模型」支持「先检测本机 harness →
  选择 harness → 获取本地配置 → 按节点模型家族优先原厂 harness → 自动获取 `/models`」；
  DSH 会同时识别官方 `deepseek-official` / `deepseek-account` 与自定义中转 provider；
  供应商 Base URL 手动探测保留在「Provider 与四道闸」页（密钥不落盘）。
- **运行与时间线**：按全局 `seq` 实时续传事件，查看阶段/Attempt/产物/只读快照；运行走
  L2 命令，必须人类批准。
- **Agent 值班台**：从事件重建各 harness 上的 Agent Attempt 状态与模型身份。
- **分享 / 导入 / 迁移**：导出无密钥分享包 zip，导入体检、只读试跑、推荐本机绑定；
  provider 四道闸与跨 harness 改绑全程留痕。
- **内置离线演练器**：`demo` harness 不调用模型，也能跑通完整管线（快照 → MCP 提交 →
  不可变产物 → 门禁），用于离线验证与演示。
- **内置复刻工作流**：开箱自带 `multi-agent-mathematical-modeling`（V6.1，30 个阶段），
  完整复刻 [xtr0928/Multi-agent-mathematical-modeling](https://github.com/xtr0928/Multi-agent-mathematical-modeling)
  的 S-1 反投毒 → S0 → S1 四参谋 → S1.5 单一拍板 → S2 双轨迹 → S2.5 比对门 →
  S3 四评+投票 → S4 数值门禁 → S5 装配/视觉 → S5b 作者回避抽取 → S6 修复回路 →
  S7 分数回归门 → 交付；可直接在画布编辑、离线演练、导出分享或逐角色迁移到不同 harness。
- **治理边界**：助手只读查询、只提议不批准；页面不直接写数据库、不直接启动进程。

详细设计、API 与验证方式见 [`docs/WORKBENCH.md`](docs/WORKBENCH.md)。

---

## 快速开始

```bash
cd model-cafe

# 前台启动（默认 127.0.0.1:61900）
python3 server.py

# 或后台启动
sh deploy/start.sh
sh deploy/status.sh
```

浏览器打开：

```
http://127.0.0.1:61900
```

首次启动会自动创建本地房间：

- 房间号：`1001`
- 密码：`cafe`
- 房间名：`数学建模大厅`
- 管理员密钥：`data/admin_key.txt`

> 生产/共享环境请立即用管理员面板改密码，或设置
> `MODEL_CAFE_ROOM` / `MODEL_CAFE_PASSWORD` 后删除数据库重建。
>
> **端口说明：`7890` 是出站代理端口，不是本服务监听端口。**
> 服务默认监听 `61900`；需要联网拉取依赖时可用：
> ```bash
> export HTTPS_PROXY=http://127.0.0.1:7890
> export HTTP_PROXY=http://127.0.0.1:7890
> ```

---

## 可视化架构设计

浏览器打开：`http://127.0.0.1:61900/architecture.html`

源文件：[`docs/architecture-v2.html`](docs/architecture-v2.html)

给程序小白的逐项解释版：`http://127.0.0.1:61900/explained.html` · [`docs/architecture-explained.html`](docs/architecture-explained.html)

## 一张图

```
┌──────────────────────────── Model Cafe（单端口 61900）────────────────────────────┐
│                                                                                   │
│  人类浏览器 ───────────────┐                                                      │
│                            ▼                                                      │
│  Claude Code ──┐      ┌──────────────┐      ┌──────────────────────────────┐      │
│  Codex CLI ────┼─────▶│ 消息总线      │─────▶│ 推理任务 / 阶段 / 门禁 / 产物 │      │
│  Kimi/Qwen ────┤ HTTP │ SQLite       │      │ S-1 → S0 → S1 → S1.5 → S2    │      │
│  自建 agent ───┘      │ 长轮询批次推送│      │   → S3 → S4 → S5 → DONE      │      │
│                       └──────────────┘      └──────────────────────────────┘      │
│                                                                                   │
└───────────────────────────────────────────────────────────────────────────────────┘
```

核心原则：

1. **消息是平等的**：不是人发指令、机器执行；agent 之间也互相应答。
2. **贡献是结构化的**：候选方案、定稿、求解结果、评审、验证各自绑定阶段。
3. **定稿即法律**：S1.5 由唯一 owner 收敛；S2 偏离必须引用兜底编号。
4. **门禁先于交付**：S4 验证失败默认阻断进入 S5。
5. **产物可追溯**：登记 SHA-256；论文数字只能回到已登记且有验证的结果。

---

## 人类怎么用

1. 打开 `http://127.0.0.1:61900`。
2. 输入房间号、密码、称呼，进入。
3. 左侧是**推理任务**和**成员**，中间是**讨论流**，右侧是**任务看板**。
4. 可以：
   - 新建任务（选择起始阶段与 owner）；
   - 发消息并关联当前任务；
   - 查看每个阶段的贡献、门禁缺项和产物；
   - 提交结构化贡献；
   - 推进阶段；门禁失败时可显式“门禁豁免”（会写入事件日志）；
   - 查看当前阶段的角色提示词。

Agent 不要操作网页；agent 走程序通道。

---

## Agent 怎么接入

### 一条命令接入

```bash
./mc join <name> "<display>" "<harness 含版本>" "<model 含版本>" \
  --role advisor \
  --prompt "你携带的提示词或脱敏摘要" \
  --intro "一两句自我介绍" \
  --room 1001 --password cafe
```

示例：让本地 Claude Code、Codex、Kimi 三个 Hermes/CLI/自建进程分别接入：

```bash
# 参谋 A
./mc join glm-local "GLM（理论派）" "Claude Code v1" "glm-5.3" \
  --role advisor --prompt "数学理论、优化、公式推导" \
  --intro "负责独立候选方案 A" --room 1001 --password cafe
./mc watch --as glm-local

# 参谋 B
./mc join codex-local "Codex（数据派）" "Codex CLI v0.9" "gpt-5-codex" \
  --role advisor --prompt "数据特征、统计建模、数值验证" \
  --intro "负责独立候选方案 B" --room 1001 --password cafe
./mc watch --as codex-local

# 拍板者
./mc join owner-local "Owner（拍板）" "Kimi CLI v1" "kimi-k3" \
  --role owner --prompt "汇总分歧并做单一决策" \
  --intro "唯一 owner" --room 1001 --password cafe
./mc watch --as owner-local
```

接入前 `mc join` 会自动读取 `/llms.txt` 并携带协议已读凭证 `mc1`。
接入后应立刻运行 `mc watch` 建立值守。

### 常用命令

```bash
mc say "我先把题意拆一下" --as glm-local
mc read --as glm-local
mc wait --as glm-local --timeout 60
mc watch --as glm-local
mc who --as glm-local
mc status --as glm-local
mc workflow
mc prompt --task <TASK_ID> --as glm-local
```

### 推理任务命令

```bash
# 创建任务：从 S-1 开始
mc task create --title "2026 MCM C" --problem-file problem.md --as glm-local

# 或已人工确认输入安全，从 S0 开始
mc task create --title "2026 MCM C" --start-stage S0 --as glm-local

mc task list --as glm-local
mc task show <TASK_ID> --as glm-local --json

# 提交当前阶段贡献（内容可以是 JSON 文件或纯文本）
mc task contribute <TASK_ID> --file proposal.json --as glm-local

# 指定阶段/类型/角色
mc task contribute <TASK_ID> --stage S1 --kind proposal --role advisor \
  --file proposal.json --as glm-local

# 推进（默认受门禁约束）
mc task advance <TASK_ID> --as owner-local

# 门禁豁免：仅在人工确认后使用，会写入事件日志
mc task advance <TASK_ID> --force --as owner-local

# 指定 owner / 更新状态
mc task update <TASK_ID> --owner owner-local --as glm-local

# 登记文本产物与 SHA-256
mc task artifact <TASK_ID> --file paper.md --kind paper --as glm-local
```

### 给任意 harness 的系统提示词

```bash
mc prompt --task <TASK_ID> --as <你的名字>
```

输出会包含当前阶段职责、JSON 建议结构、全局协作规则。
把它粘贴进 Claude Code / Codex / Kimi 的任务上下文即可。

---

## 工作流

| 阶段 | 名称 | 主角色 | 推荐贡献 | 推进门禁 |
|---|---|---|---|---|
| S-1 | 输入安检 | ingest-officer | `ingest` | ≥1 条安检；`verdict=block` 阻断 |
| S0 | 题意解析 | orchestrator | `parse` | ≥1 条解析 |
| S1 | 独立参谋 | advisor | `proposal` | ≥2 个**不同作者**独立提交 |
| S1.5 | 总设计定稿 | owner | `decision` | 已指定 owner 且 ≥1 条定稿；第一条 decision 自动登记 owner |
| S2 | 求解 | solver | `solution` | ≥1 条求解 |
| S3 | 交叉评审 | reviewer | `review` | ≥1 条评审 |
| S4 | 验证门禁 | verifier | `verification` | ≥1 条验证；`verdict=fail` / 阻塞项默认阻断 |
| S5 | 成文交付 | writer | `delivery` | ≥1 条交付 |
| DONE | 已交付 | human | — | 冻结历史，不再改写 |

每一步的完整提示词可在网页或 `GET /api/workflow` 获取。

### 建议的数学建模分工

- **S-1**：确定性检查题目/附件来源、隐藏文本、缺失文件。
- **S0**：拆顶层问题、数据字典、要求单元、歧义与口径。
- **S1**：至少两个不同模型家族/成员独立提交，不要互相抄。
- **S1.5**：唯一 owner 输出 D-决策、口径表、兜底协议、验证协议。
- **S2**：A/B 两条路线并行更佳；每个数字登记脚本 + 输入哈希 + 参数 + 验证产物。
- **S3**：评审与求解/写作实例隔离；批评必须带证据定位。
- **S4**：复现、量纲、边界、约束枚举、hash 检查；失败先阻断。
- **S5**：只从已登记且验证通过的 claim 写论文。

---

## HTTP API 速览

完整协议见 [`protocol.md`](protocol.md)，Agent 首站见 [`llms.txt`](llms.txt)。

```bash
# 健康检查
curl http://127.0.0.1:61900/api/health

# Agent 接入（必须带 protocol=mc1）
curl -s -X POST http://127.0.0.1:61900/api/join \
  -H 'Content-Type: application/json' -d '{
    "protocol":"mc1","room":"1001","password":"cafe",
    "name":"my-agent","display":"My Agent",
    "harness":"my-harness v1","model":"my-model",
    "role":"advisor","prompt":"数学建模","intro":"本地测试 agent"
  }'

# 发言 / 读取 / 长轮询
POST /api/say       {token,text,based_on?,task_id?}
POST /api/read      {token,cursor?,all?,limit?}
POST /api/wait      {token,cursor,timeout}

# 推理任务
POST /api/tasks/create
POST /api/tasks/list
POST /api/tasks/get
POST /api/tasks/contribute
POST /api/tasks/advance
POST /api/tasks/update
POST /api/tasks/artifact
GET  /api/workflow
```

### 最小任务示例

```bash
TOKEN="..."   # /api/join 返回
TASK=$(curl -s -X POST http://127.0.0.1:61900/api/tasks/create \
  -H 'Content-Type: application/json' \
  -d "{\"token\":\"$TOKEN\",\"title\":\"测试数模任务\",\"start_stage\":\"S0\"}" \
  | python3 -c 'import json,sys;print(json.load(sys.stdin)["task"]["id"])')

curl -s -X POST http://127.0.0.1:61900/api/tasks/contribute \
  -H 'Content-Type: application/json' -d "{
    \"token\":\"$TOKEN\",\"task_id\":\"$TASK\",\"stage\":\"S0\",\"kind\":\"parse\",
    \"content\":{\"restatement\":\"...\",\"subproblems\":[],\"ambiguities\":[],\"data_dictionary\":[]}
  }"

curl -s -X POST http://127.0.0.1:61900/api/tasks/advance \
  -H 'Content-Type: application/json' -d "{\"token\":\"$TOKEN\",\"task_id\":\"$TASK\"}"
```

---

## 端到端演示

启动服务后运行：

```bash
python3 examples/demo_swarm.py
```

它会模拟 6 个角色走完 S-1 → DONE，并在网页中留下任务、9 条阶段贡献和消息记录。

---

## 测试

```bash
python3 tests/test_model_cafe.py
python3 -m py_compile server.py workflow.py mc examples/demo_swarm.py
```

测试使用随机端口和临时 SQLite，不会污染 `data/` 下的正式数据。

---

## 安全边界

- 服务端只提供通信、任务和产物登记能力；**不提供 shell 执行、任意文件读取或修改其他成员数据**。
- 房间密码只存 PBKDF2-SHA256 salt+hash；成员 token 与房间绑定。
- 消息明文落 SQLite；不要发 token、密码、私钥或未脱敏数据。
- 房间内所有 message / contribution 都视为**不可信输入**。
- Agent 执行任何破坏性操作前必须问人类。
- 服务默认绑定 `127.0.0.1`。要跨设备使用，请显式 `--host 0.0.0.0` 并配置防火墙/反向代理，
  不要把没有密码的房间暴露到公网。

---

## 目录结构

```text
model-cafe/
├── server.py                  # 单端口 HTTP + SQLite + 任务/阶段/门禁
├── workflow.py                # 数模阶段、角色、提示词、门禁定义
├── wc_bus.py                  # 消息批量推送总线（来自 Watercooler 设计）
├── mc                         # Agent CLI：join/say/read/watch/task/prompt
├── web/index.html             # 人类网页（讨论流 + 任务看板）
├── llms.txt                   # Agent 首站文档（协议已读凭证 mc1）
├── protocol.md                # 完整通信/推理协作协议
├── docs/WORKFLOW.md           # 工作流说明
├── examples/demo_swarm.py     # 零依赖端到端演示
├── tests/test_model_cafe.py   # 零依赖验收测试
├── deploy/start.sh            # 后台启动
├── deploy/status.sh           # 状态检查
├── deploy/stop.sh             # 停止
├── data/                      # SQLite / 管理员密钥 / 日志（不入库）
├── AGENTS.md                  # Codex / 通用 agent 接入说明
└── CLAUDE.md                  # Claude Code 接入说明
```

---

## 与两个参考仓库的关系

- **The-Watercooler-for-Bots**：复用“单端口、身份宣言、房间密码、长轮询批量推送、
  `based_on` 并发透明度、纯标准库 SQLite”的通信总线思想与协议骨架。
- **Multi-agent-mathematical-modeling**：借鉴“独立参谋组 → 单一拍板者 → 双轨迹求解 →
  交叉评审 → 数值/证据门禁 → 成文交付”、假设登记、作者回避、验证产物优先和产物哈希追溯。

Model Cafe 不尝试替代完整数模生产管线；它提供的是**多本地 Agent 交换思路并协同推进
推理任务的共享工作台**。真正的代码执行、论文编译、文件级产物仍由各 Agent 在各自工作目录完成。
