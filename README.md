<div align="center">

# ☕ Model Cafe

### 把一堆各有所长的 coding agent，变成一条可运行、可审批、可分享、可迁移的工作流

**可视化画布 · 原厂 Harness 优先 · 人类审批 · 事件溯源 · 确定性门禁**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/dependencies-0-2ea44f)](#-30-秒启动)
[![Local First](https://img.shields.io/badge/local--first-127.0.0.1-0ea5e9)](#-安全与诚实边界)
[![Workbench](https://img.shields.io/badge/Workbench-61903-f59e0b)](#-30-秒启动)
[![Tests](https://img.shields.io/badge/tests-902%20passing-22c55e)](#-测试与验证)
[![CI](https://github.com/xtr0928/model-cafe/actions/workflows/ci.yml/badge.svg)](https://github.com/xtr0928/model-cafe/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE)
[![Docs](https://img.shields.io/badge/docs-完整项目文档-8b5cf6)](docs/PROJECT.md)

[🚀 30 秒启动](#-30-秒启动) · [🌟 亮点](#-项目亮点) · [✨ 为什么是 Model Cafe](#-为什么是-model-cafe) ·
[🧩 核心能力](#-核心能力) · [🏗 工程严谨性](#-工程严谨性可复算的证据链) · [📘 完整文档](docs/PROJECT.md)

</div>

---

> 你手上有一串很强的 coding agent：**Kimi、Qoder、MCode、ZCode、DSH、Claude Code、Codex……**
> 但真实任务从来不是一次聊天，而是一条要**分工、独立参谋、交叉评审、修复、验收**的链路。
>
> Model Cafe 把这条链路画成一张图：工作流文件只写「要做什么」，本机绑定决定「用哪个 harness / 模型来做」，
> 所有关键动作都要过**命令与人类审批**，每一步都留下**可复算的证据**。

---

## 🚀 30 秒启动

### 方式一：双击（macOS，不敲命令）

双击仓库根目录的 `启动 Model Cafe.command`，或 `Model Cafe.app`。

- 只需要 Python 3.11+（**零第三方依赖**）；版本不够会打印并弹窗提示。
- 启动器先探 `61903`：已有本服务在跑 → 直接用浏览器打开，不重复启动；
  没有 → 启动服务、健康检查通过后自动打开浏览器；服务退出时终端给提示并等你按键。
- 打开后地址是 <http://127.0.0.1:61903/>。

### 方式二：命令行

```bash
git clone https://github.com/xtr0928/model-cafe.git
cd model-cafe

python3 workbench.py            # 默认 --host 127.0.0.1 --port 61903
# 或等价：python3 platform/cli.py workbench --open
```

不需要装依赖、不需要云服务、不需要 API Key。

### 第一次跑通（离线，不花一个 token）

1. 打开**工作流画布**；
2. 点 **「▶ 运行」** → 选 **「离线演练（demo）」**；
3. 点「发起运行」→ 在弹窗或审批页点 **「批准并执行」**；
4. 在时间线上看阶段、Attempt、产物、门禁与事件逐条落地。

### 想接真实模型

- 按 `g h` 进 **Harness 启动台**：App 会自动探测本机已装的 CLI（Kimi / Qoder / MCode / ZCode / DSH / Claude / Codex），
  点按钮就在 Terminal 新窗口把它拉起来，不用自己拼命令。
- 画布工具栏 **「⚙ 配置 Harness / 模型」**：检测本机 harness → 选 harness → 读原厂配置 → 自动拉 `/models` → 保存绑定。

---

## 🌟 项目亮点

| | 能力 | 一句话 |
|---|---|---|
| 🎨 | **Workflow Canvas** | 浏览器里拖节点、连端口、改提示词、配 Schema；保存自动重算清单并跑十项校验 |
| 🧩 | **五类节点** | Agent 阶段、讨论池、JSON 输出校验器、注释/条件注入、人类拍板 |
| 🚀 | **Harness 启动台** | 自动探测本机 CLI，一键在 Terminal 里拉起，不用敲命令 |
| 🧠 | **原厂 Harness 优先** | 先扫本机，再按模型家族选原厂 harness（DSH / ZCode / Kimi / Qoder / MCode） |
| 🔍 | **自动读原厂配置与模型** | 读本机已有 provider 配置；DSH 同时识别官方 `deepseek-official` / `deepseek-account` 与自定义中转 |
| 🛡️ | **Command + Approval** | L1 自动校验、L2 必须人类批准；助手只能查询和提议，不能批准 |
| 📡 | **事件溯源** | 事件表是唯一事实源，SSE 按 `seq` 续传，刷新/重启不丢过程 |
| 🔁 | **mustFix 闭环** | 评审出修订单 → 逐条回应 → 验证闭合 → 分数/回归门 |
| 🧪 | **0 LLM 硬门禁** | JSON Schema、数值门禁、S7 回归门、fail-closed；不合法直接阻断 |
| 📦 | **可分享可迁移** | 导出无密钥分享包 → 导入体检 → 只读试跑 → 推荐绑定 → 跨 harness 改绑 |
| 🎭 | **离线可演练** | 内置 `demo` harness 不调用模型，也能完整跑通 30 阶段数学建模管线 |
| 🧱 | **本地优先零依赖** | Python 标准库 + 原生 ES Module 前端（无构建、无 CDN），只监听 `127.0.0.1` |

---

## ✨ 为什么是 Model Cafe

| 现实问题 | 常见做法 | Model Cafe 的做法 |
|---|---|---|
| 各家 Agent 各自为战 | 被单一厂商锁定 | `flow.json` 描述能力，本机绑定映射 harness，可跨 harness 迁移 |
| 长链路过程像黑盒 | 只看到聊天记录 | 阶段 / Attempt / 产物 / 快照 / 权限裁决全部事件化 |
| 工作流难以分享 | 截图、文档、口头描述 | 导出脱敏分享包，另一台机器导入体检、试跑、改绑 |
| 未验证能力偷偷跑 | 「能跑就行」 | preflight 拦截；`allow_unverified` 必须显式降级并留痕 |
| 输出质量靠目测 | 人工反复粘贴 | JSON 输出校验器 + mustFix 闭环 + 回归门 fail-closed |
| Agent 权力过大 | 直接改库、直接执行 | 所有副作用走 Command API；L2 必须人类批准 |
| 中转模型遮住官方模型 | 只显示第三方模型列表 | DSH 内置官方 `deepseek-official` / `deepseek-account` 优先展示 |

### 核心设计哲学

> **工作流写「要什么」，绑定写「用谁」，审批决定「能不能做」。**

- 🧊 **控制面与执行面分离**：UI 不直接启动 harness，不直接写数据库；
- 📜 **事件是事实源**：页面只是投影，状态可重建、过程可回放；
- 🧱 **产物不可变**：按 sha256 入库，输入输出有来源、有校验、有上下游；
- ⚖️ **能力诚实**：未实测就写未验证，不静默降级、不拿 demo 冒充真实模型；
- 🔐 **密钥不落文件**：工作流、绑定、事件、导出包都不包含密钥值。

---

## 🧩 核心能力

### 1. 🎨 可视化工作流画布

- 拖拽节点、端口连线、Inspector 实时编辑；一键自动排布、复制工作流、导出分享包；
- 保存自动重算 `MANIFEST.sha256.json` 并跑**十项校验**；
- 画布手势齐全：滚轮平移、⌘/Ctrl+滚轮缩放、Shift 框选、端口拖线、小地图、适应窗口；
- 有未保存修改时离开页面会先确认，刷新也不会丢状态。

### 2. 🧱 五类节点，覆盖「执行 + 校验 + 注释」

| 节点类型 | 用途 | 当前状态 |
|---|---|---|
| `agent_stage` | 交给某个 harness 执行的分工阶段 | ✅ 真实执行 / 离线演练 |
| `discussion_pool` | 多参与者、主席、轮数、预算、收敛条件的讨论池 | ✅ 可编辑、可校验；工头按契约明确提示不支持执行 |
| `json_validator` | 0 LLM、fail-closed 的 JSON 输出校验器 | ✅ 确定性执行，失败即阻断 |
| `note` | 漂浮注释 / 挂靠 / 条件注入提示词到 `agent_stage` | ✅ 条件求值 + 运行时注入 |
| `human` | 人类拍板节点 | ✅ 可编辑、可校验；当前工头明确拒绝执行 |

### 3. 🚀 Harness 启动台 + 原厂优先的绑定体系

```text
先检测本机 Harness
  → 按节点模型家族选原厂 Harness
  → 读取原厂已有配置
  → 自动请求 /models 获取模型
  → 原厂不可用才回退其他本地 Harness
  → 最后才使用 demo
```

| 模型家族 | 原厂 Harness | 本机配置来源 |
|---|---|---|
| DeepSeek | `dsh` | `~/.dsh/profiles/*/cordis.patch.yml` + 官方 `deepseek-official` / `deepseek-account` |
| GLM / 智谱 | `zcode` | `~/.zcode/v2/provider_config.json` |
| Kimi | `kimi` | `~/.kimi-code/config.toml`（兼容 `~/.kimi/config.toml`，可用 `KIMI_CODE_HOME` 覆盖） |
| Qwen / Qoder | `qoder` | `~/.qoder-cn/.qoder-app-status.json` + 本机握手模型证据 |
| MiniMax / MCode | `mcode` | `~/.minimax/config.yaml` |

> **DSH 官方模型不再被中转遮蔽**：除 `llm-pi-ai` 自定义 provider 外，自动识别
> `deepseek-official`（`DEEPSEEK_API_KEY`，官方 `/models` 用 `x-api-key`）与 `deepseek-account`（DSH 账号），
> 内置官方目录 `deepseek-flash` / `deepseek-v4-pro`。

### 4. 🛡️ 命令、审批与治理

- 命令账本记录 `target / params / action_hash / expected_revision`；
- L2 操作（`run.start`、`run.cancel`、`binding.apply_update` 等）必须人类批准；
- 批准与 revision 绑定，目标变化旧批准立即失效；
- 助手只读查询、只提议，不能批准、不能绕过审批；所有写操作留痕可回放。

### 5. 📡 事件时间线

- SQLite 事件库 + JSONL 镜像；SSE 按全局 `seq` 实时续传；
- 一屏查看阶段状态、Attempt、产物、权限裁决、mustFix、命令；
- 支持按 `run_id` / `types` 过滤，刷新不丢进度。

### 6. 📦 分享、导入与跨 Harness 迁移

```text
导出分享包（剥离 harness / 绝对路径 / 密钥）
  → zip 上传/下载
  → 安全解包 + 导入体检
  → 本机 Provider 四道闸检查
  → 只读试跑
  → 推荐绑定 diff
  → 人类审批后改绑
  → 安装到工作流库
```

### 7. 🧪 确定性门禁与 mustFix

- **十项静态校验**：引用、依赖环、角色 needs、gate、schema、提示词变量、mustFix、清单、哈希；
- **mustFix 闭环**：评审修订单 → 修复回应 → 验证闭合 → 回归门；
- **JSON 输出校验器**：0 LLM，Schema 不通过即失败；
- **只读快照**：阶段前后比对，发现改动标记 `readonly.violation`；
- **失败矩阵**：可重试/不可重试统一分类，不留在中间态。

---

## 🏗 工程严谨性：可复算的证据链

> **不是「能跑就算」，而是让每一次创建、修改、审批、执行和分享都留下可复算的指纹。**

Model Cafe 用**项目级 Git 版本控制 + SHA-256 完整性链 + 事件溯源 + 人类审批**，
把「AI 干活」从不可追踪的黑盒变成可验证、可复现、可审计的工程系统。

### 1. 项目专属 Git 基线（创建即初始化）

每个由 Workbench 创建的项目——包括默认项目——在**创建当时**就完成：

1. `git init -b main`，建立**项目专属** Git 仓库（即使工作区位于外层 Git 仓库内，也不复用外层仓库）；
2. 写入固定 `.gitignore`（排除 `.env`、`*.key`、`*.pem`、运行缓存等）；
3. 仅写仓库级提交身份，**绝不改用户全局 git config**；
4. 生成 `PROJECT.sha256.json` 完整性清单；
5. 创建 `chore: model-cafe baseline` 基线提交，清单随项目历史一起版本化。

> 已有用户 Git 仓库不会被强行改写：平台只读取状态并登记缺失项。

### 2. 项目级 SHA-256 完整性校验

```json
{
  "schema": 1,
  "kind": "model-cafe-project-manifest",
  "project_id": "default",
  "manifest_sha256": "sha256:c2dd9e...",
  "file_count": 2,
  "total_bytes": 273,
  "files": [{ "path": "README.md", "bytes": 141, "sha256": "8f2d..." }]
}
```

- 每个版本化文件记录 `path + bytes + sha256`；
- `manifest_sha256` 是对全部文件条目的规范化 JSON 再取 SHA-256，防止清单自身被篡改；
- `GET /api/projects/{id}/verify` 只读校验：文件被改 → sha256 不符；文件被删 → 登记缺失；
  新增未登记文件 → 报未登记；清单聚合哈希被改 → 聚合不一致；仓库外锚点被替换 → 与锚点不一致；
- 人工确认后可用 `POST /api/projects/{id}/rebaseline`（必须 `confirm: true`）或
  `platform/maintenance.py rebaseline` 接受当前差异；重新基线化前会扫描疑似密钥，命中则拒绝且不回显密钥值。

```bash
# 校验某个项目的 Git 基线与 SHA-256 清单
curl http://127.0.0.1:61903/api/projects/default/verify

# 人工确认后重新基线化（例子）
curl -X POST http://127.0.0.1:61903/api/projects/default/rebaseline \
  -H 'Content-Type: application/json' \
  -d '{"confirm": true, "reason": "接受本轮项目文件修改"}'
```

### 3. 全链路校验，不止项目文件

| 层次 | 校验载体 | 能发现什么 |
|---|---|---|
| 🗂️ **项目** | `PROJECT.sha256.json` + Git baseline commit | 文件篡改、缺失、新增未登记文件、清单伪造 |
| 📦 **工作流包** | `MANIFEST.sha256.json` + `workflow_hash` | 包内文件增删改、`flow.json` 与哈希不一致 |
| 🛡️ **命令审批** | `action_hash` + `expected_revision` | 目标在批准后被改动、旧批准被重放 |
| 📸 **阶段快照** | 前后快照 `files[].sha256` | 只读阶段偷偷改文件、改了又改回也能识别 |
| 🧊 **不可变产物** | `artifact.json` + `sha256` + upstream | 产物被替换、上下游链断裂 |
| 📤 **分享导出** | 导出前重算清单 + 重扫密钥/绝对路径 | 分享包被篡改、泄露密钥 |
| 📜 **事件账本** | 全局 `seq` + `prev_hash/content_hash` 哈希链 + SQLite + JSONL 镜像 | 过程不可回放、单条事件被改、状态与事实不一致 |

事件自身还带**防篡改哈希链**：任何一条事件内容被改，重算即断裂；`GET /api/events/verify` 与
`platform/maintenance.py verify` 返回 `chain_ok / chain_head / chain_errors`。
JSON 校验器默认 **strict**：遇到未支持的关键字、未知 `type`、非法 `pattern` 直接报错，不静默放行。

### 4. 备份、GC 与巡检

```bash
# 完整性巡检：事件哈希链 + 项目 Git/SHA-256 + 仓库外锚点
python3 platform/maintenance.py verify

# 磁盘用量与安全 GC（默认 dry-run，--apply 才删除）
python3 platform/maintenance.py usage
python3 platform/maintenance.py gc --apply

# 一致性备份（SQLite backup API + 清单逐文件 SHA-256）
python3 platform/maintenance.py backup --out /tmp/model-cafe-backup.zip
python3 platform/maintenance.py restore --archive /tmp/model-cafe-backup.zip --workspace /tmp/restore-ws
```

---

## 🗺 架构一图流

```mermaid
flowchart TB
    UI["🖥️ Workbench SPA<br/>零依赖 ES Module"] -->|HTTP + SSE| WB["⚙️ Workbench API<br/>工作流 / 绑定 / 运行投影"]
    WB --> CP["🛡️ Control Plane<br/>Commands · Approvals · Revisions"]
    WB --> RUN["🧭 Runner 工头<br/>State Machine · Artifacts · Gates"]
    CP --> EV[("📜 Event Store<br/>SQLite + JSONL")]
    RUN --> EV
    RUN --> HOST["🔌 Host Adapters<br/>Kimi · Qoder · MCode · ZCode · DSH · Demo"]
    RUN --> MCP["📦 MCP submit_artifact"]
    WB --> PROV["🔍 Providers & 四道闸"]
    WB --> SHARE["📤 Share / Import / Trial"]
    HOST --> LLM["☁️ 厂商模型 / 本机账号"]
```

```text
浏览器点击「运行」
  → Workbench 提议 run.start（L2）
  → 人类批准（校验 action_hash + revision）
  → Runner：基线检查 → 十项校验 → preflight 体检
  → 逐阶段：快照 → 渲染提示词 → harness 执行 → MCP 提交产物
            → 产物校验入库 → 只读比对 → mustFix 门禁
  → 事件写 SQLite + JSONL → SSE 实时推送
  → Run 终态：succeeded / failed / blocked / cancelled
```

**前端结构**（`platform/web/workbench/`，无构建、无 CDN，服务端 CSP 为 `script-src 'self'`）：

- `index.html` — 外壳骨架；样式按模块拆成 16 个 CSS 文件，`css/tokens.css` 是设计令牌（明暗两套主题）；
- `js/app.js` — 启动、路由、顶栏、侧栏、主题、命令面板、SSE；
- `js/core/` — `bus / state / api / dom / format / icons / ui / keys / palette / router / live / parts / harness`；
- `js/views/` — `overview / workflows / editor / canvas / inspector / binding / runmodal / runs / agents / approvals / harness / share / providers / system / assistant`。

---

## 🔄 内置数学建模 V6.1 工作流

开箱自带 `multi-agent-mathematical-modeling`：**30 个阶段、30 个角色、41 个演练产物**，完整复刻
[xtr0928/Multi-agent-mathematical-modeling](https://github.com/xtr0928/Multi-agent-mathematical-modeling)：

```text
S-1 反投毒摄入门禁
  → S0 题意解析
  → S1 四模型参谋（DeepSeek / GLM / Kimi / Qwen）+ 分歧清单 + 假设官 + Devil's Advocate
  → S1.5 单一拍板者总设计定稿
  → S2 双轨迹 A/B 求解（worktree 隔离）→ S2 反思器
  → S2.5 实现-定稿比对门禁（0 LLM，fail-closed）
  → S3 四模型独立评审 → 锦标赛投票 + mustFix 修订单
  → S4 数值验证门禁（0 LLM）
  → S5 装配写作 → 排版视觉官
  → S5b 四模型作者回避抽取 → 并集 + 种子回归
  → S6 自动修复回路
  → S7 分数回归门 + mustFix 终验
  → 最终交付归档
```

- 四个模型家族各拆成独立角色，可分别绑定不同 harness / provider / model；
- `n_s3_vote_and_repair_order` 标 `must_fix: true`；`n_s6_repair` 通过 `responds_to` 逐条回应；
- `n_s7_regression_gate` 用 `gate.kind="mustfix"` + `verifies` 终验；所有确定性门禁 Schema 强制 fail-closed 枚举值。

完整节点映射见 [docs/WORKBENCH.md](docs/WORKBENCH.md#内置复刻工作流多智能体数学建模管线-v61)。

---

## 🖥 Workbench 导览

| 页面 | 你能做什么 |
|---|---|
| 🏠 **总览** | 一屏查看工作流、运行、待审批、harness 与事件统计 |
| 🎨 **工作流画布** | 拖拽编辑、五类节点、Inspector、校验、导出、运行 |
| 📡 **运行与时间线** | 实时事件、阶段/Attempt/产物、只读快照、命令追踪 |
| 🛰️ **Agent 值班台** | 从事件重建各 harness 上的 Agent 状态与模型身份 |
| ✅ **审批与命令** | 批准/拒绝 L2 命令、查看账本、入队人工指导 |
| 🚀 **Harness 启动台** | 探测本机 CLI，一键在 Terminal 里拉起 |
| 📦 **分享 / 导入 / 迁移** | 导出 zip、导入体检、只读试跑、推荐绑定、跨 harness 改绑 |
| 🔌 **Provider 与四道闸** | 能力矩阵、四道闸、供应商 `/models` 探测、用量归属 |
| ⚙️ **系统与档案** | 本地目录、harness 可用性、事件分布、助手边界 |
| 🤖 **助手侧栏** | 只读问答与命令提议（不能批准、不能执行 L2） |

**常用快捷键**

- 全局：`⌘K` 命令面板 · `⌘J` 助手 · `⌘⇧L` 明暗主题 · `[` 折叠侧栏 · `?` 快捷键帮助 ·
  `g o / g r / g a / g p / g w / g h / g s / g v / g y` 跳转页面；
- 画布：滚轮平移 · `⌘/Ctrl+滚轮` 缩放 · `Shift+拖` 框选 · 端口拖线 · `Del` 断线 ·
  `⌘Z / ⌘⇧Z / ⌘Y` 撤销重做 · `⌘C / ⌘V / ⌘D` 复制粘贴 · 方向键微移（`Shift` ×5）·
  `n` 或双击空白加节点 · `j / k` 切换节点 · `=` / `-` 缩放 · `0` 适应窗口；
- 编辑器：`⌘S` 保存 · `⌘↵` 发起运行 · `⌘E` 导出分享包。

---

## 🧪 测试与验证

```bash
make check          # 编译检查
make test-core      # 核心契约 + 维护工具测试
make test-all       # 全量 unittest（M2–M9 + Workbench + 探针）

python3 tests/test_workbench.py            # Workbench 验收 21 项（含 30 阶段数模离线演练）
python3 tests/probes/runner_spotcheck.py   # 52 项独立抽查
```

当前覆盖：

- ✅ 工作流包编辑 / MANIFEST / 十项校验；
- ✅ 项目创建即 Git 基线 + `PROJECT.sha256.json` + 篡改/未登记文件检测；
- ✅ 导出 → 上传 → 导入体检 → 只读试跑 → 安装；
- ✅ L2 运行审批 → 30 阶段 demo 全链路；
- ✅ mustFix 闭环与 S7 回归门；讨论池 / JSON 输出校验器 / 条件注入提示词节点；
- ✅ 本机 harness 探测、原厂优先、DSH 官方模型；供应商 URL 一键模型探测与密钥不泄露；
- ✅ 助手只读与提议边界；SSE 事件流、画布交互、配置矩阵；
- ✅ 真实 Kimi 2.10.0：ACP prompt、MCP submit、只读补偿档、`plan-review-fix` 4 阶段 mustFix 闭环；
- ✅ 浏览器实测：11 个页面零 console 报错、零失败请求；画布手势、撤销重做、离开守卫逐项通过。

---

## 🔐 安全与诚实边界

**已落实**

- 只绑定 `127.0.0.1`，默认不暴露公网；
- Python 标准库 + 原生前端，**零第三方依赖**；CSP `script-src 'self'`，无内联脚本、无外链 CDN；
- 所有写操作走命令账本；L2 必须人类批准；
- 密钥只来自环境变量 / 密钥文件 / 本机已有配置，永不写入工作流、绑定、事件、导出包；
- 导出扫描密钥样式与绝对路径；产物不可变、按 sha256 校验、路径安全校验；
- 未实测能力与缺失四道闸默认拦截。

**诚实边界**

- `discussion_pool` 与 `human` 可编辑、可校验，但当前工头**明确拒绝执行**，不会静默跳过；
- `json_validator` 与 `note` 条件注入由工头确定性/被动处理，不调用模型；
- `readonly` 是 `audit-readonly` 审计级保护，不是强安全沙箱；
- `demo` 只验证管线，不代表真实模型能力；DSH 无 ACP / 无 resume，仅支持一次性执行；
- 双击启动器目前只写了 macOS；Windows / Linux 请用 `python3 workbench.py`；
- `reference/` 与 `exports/` 不随仓库提交（体积/隐私原因）。

---

## 📚 文档地图

| 文档 | 内容 |
|---|---|
| [docs/PROJECT.md](docs/PROJECT.md) | **完整项目文档**：架构、格式、节点、工头、Workbench、测试、扩展指南 |
| [docs/WORKBENCH.md](docs/WORKBENCH.md) | Workbench 页面、API、绑定矩阵、模型探测、数学建模复刻映射 |
| [docs/WORKFLOW.md](docs/WORKFLOW.md) | 数学建模阶段与多 Agent 分工说明 |
| [docs/LEGACY_MODEL_CAFE.md](docs/LEGACY_MODEL_CAFE.md) | 旧版 61900 协作室、CLI 与 HTTP API 手册 |
| [docs/RIGOR_AUDIT.md](docs/RIGOR_AUDIT.md) | 工程严谨性审查报告：发现、修复与剩余风险 |
| [docs/LOGIC_AUDIT.md](docs/LOGIC_AUDIT.md) | 代码逻辑审查报告：边界错误、模糊测试与修复验证 |
| [docs/wiki/README.md](docs/wiki/README.md) | 全项目代码 Wiki：逐文件、逐类/函数、参数、返回类型 |
| [docs/architecture-v2.html](docs/architecture-v2.html) | 可视化架构图 |
| [examples/flow-packages/](examples/flow-packages/) | 5 个内置工作流包与 Schema / Prompt 示例 |

---

## 🗺 Roadmap

- [ ] 讨论池多轮并行/串行执行与收敛器
- [ ] 人类节点等待与恢复
- [ ] 更多原厂 harness 适配与模型目录发现
- [ ] Provider 四道闸自动化探测
- [ ] 运行回放、对比与分支实验
- [ ] 更细粒度的团队权限与远程只读协作

---

## 🙏 参考与致谢

- [The-Watercooler-for-Bots](https://github.com/xtr0928/The-Watercooler-for-Bots)：多 Agent 通信总线设计参考
- [Multi-agent-mathematical-modeling](https://github.com/xtr0928/Multi-agent-mathematical-modeling)：数学建模 V6.1 工作流来源
- 以及 Kimi、Qoder CN、MCode、ZCode、DeepSeek Harness 等本地 harness 生态

---

<div align="center">

**如果这个项目对你有帮助，欢迎 Star ⭐**

[⬆ 回到顶部](#-model-cafe) · [📘 完整项目文档](docs/PROJECT.md) · [🚀 立即启动](#-30-秒启动)

</div>
