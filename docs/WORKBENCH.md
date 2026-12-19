# Model Cafe Workbench · 本地 Agent 协作工作台

> 各家 harness 之上的工作流协作层：**可编辑、可运行、可分享、可迁移**。
> Workbench 不重写厂商协议，也不替代执行引擎；它把已经验证过的
> `runner`（工头）、`control`（命令/审批）、`share`（分享/导入/试跑）、
> `providers`（能力档案与四道闸）接成一个可操作的本地网页产品。

## 一句话启动

```bash
cd model-cafe
python3 workbench.py
# 浏览器打开 http://127.0.0.1:61903
```

或者是：

```bash
python3 platform/cli.py workbench --open
make workbench
```

默认只绑定 `127.0.0.1:61903`，与旧 Model Cafe 聊天页（`61900`）和控制面薄壳
（`61901`）互不冲突。所有运行数据默认在 `./workbench_data/`，可被 `.gitignore` 忽略。

## 它解决什么

- **在 harness 之上，而不是替代 harness**：Claude Code / Codex / Kimi / Qoder /
  MCode / ZCode / DSH 等仍由各自适配器启动；Workbench 只编排工作流、状态、审批与分享。
- **工作流可编辑**：画布式编辑 `flow.json` 的节点、角色、模式、提示词、输入/输出端口、
  `mustFix` 关系与 JSON Schema；保存时自动重算 `MANIFEST.sha256.json` 并跑十项校验。
- **工作流可运行**：每次运行从 `run.validate`（L1 自动）到 `run.start`（L2 需人类批准），
  由工头执行阶段状态机、只读快照、MCP 产物提交、不可变存储与门禁。
- **过程可观察**：事件表是事实源，页面通过 SSE 按全局 `seq` 实时续传；阶段 / Attempt /
  产物 / 快照 / 权限裁决都是投影，刷新不丢进度。
- **工作流可分享**：导出分享包会剥离 harness、绝对路径与密钥样式串，复核十项校验并打包 zip。
- **迁移有依据**：导入时体检角色能力与本机 provider 四道闸，给出绑定 diff；改绑必须先经人类
  批准，并由 `binding.apply_update` 写盘留痕。
- **Agent 协作有边界**：工作台助手只有只读查询和“提议命令”入口，不能批准、不能执行 L2；
  所有写操作都进入命令账本。

## 页面结构

1. **总览**：工作流库、最近运行、待审批、harness 可用性、事件总量与类型分布。
2. **工作流画布**：左侧包列表，中间节点图（拖动、连线由输入端口 `from` 决定），右侧
   Inspector 编辑节点、提示词、端口、Schema、角色 needs 与 mustFix 关系；顶部可保存、
   校验、导出、复制、运行。工具栏下方有本机绑定选择与「配置 Harness / 模型」入口：
   可逐角色选择 harness / provider / model，也可填供应商 Base URL 一键探测可用模型。
   点工具栏「⛶ 全屏画布」进入全屏专注模式（浏览器原生全屏 + 页面沉浸布局）；全屏后
   点击任意节点，右侧滑出该节点的配置边栏，支持关闭按钮与 Esc 退出全屏。
3. **运行与时间线**：左侧运行列表，右侧事件时间线 / 阶段与产物 / 原始数据与命令。
   事件按 `seq` 排序并实时追加；产物可点开文本预览。
4. **Agent 值班台**：从 `attempt.state.changed` 与 `stage.dispatched` 重建 Agent Attempt，
   展示 state、harness、provider、model、run/stage；点击查看最近事件。
5. **审批与命令**：L2 审批卡片显示 target、requester、params、request_reason 与到期时间；
   支持批准并执行、仅批准、拒绝；下方是完整命令账本与人工指导入队。
6. **分享 / 导入 / 迁移**：导出分享包并下载 zip；拖入 zip 或填写本地路径做导入体检与
   只读试跑；查看推荐绑定 diff；跨 harness 生成改绑计划；直接编辑绑定原文（需 L2 审批）。
7. **Provider 与四道闸**：工具调用 / 流式 / 上下文参数 / 最小端到端逐项展示；harness
   能力矩阵明确区分实测、未验证与内置演练器。
8. **系统与档案**：本地目录、harness 是否有可执行文件、事件分布、助手配置边界。

## 节点类型与执行语义

工作流画布支持以下节点类型，节点工具栏可切换类型，Inspector 会展开对应配置项：

| type | 画布名称 | 执行语义 |
|---|---|---|
| `agent_stage` | Agent 阶段 | 由本机绑定的 harness 执行，支持 plan / readonly / edit、mustFix 与门禁 |
| `discussion_pool` | 讨论池 | 可编辑参与者、主席、轮数、首轮并行/同步方式、过期阈值、预算与收敛条件并通过十项校验；当前 M3 工头仍明确拒绝执行，运行前体检标 `unsupported`，不静默跳过 |
| `json_validator` | JSON 输出校验器 | 确定性 0 LLM 节点：读取输入 JSON，按 `schema` 文件或 `schema_inline` 校验；不合法/解析失败立即 fail-closed 阻断；通过后提交 `validated` 与 `report` 产物 |
| `note` | 注释 / 条件注入提示词 | `floating` 漂浮展示、`attach` 挂靠节点、`inject_prompt` 条件注入目标 `agent_stage`；注入必须两端声明（note.target 与目标节点 `injected_notes`）；条件只做数据比较，不执行任意表达式 |
| `human` | 人类拍板 | 可编辑并通过十项校验；当前工头明确拒绝执行 |

### JSON 输出校验器配置

- 至少一个输入端口、一个输出端口；
- 必须提供 `schema`（包内相对路径）或 `schema_inline`（JSON Schema 对象）；
- `strict` 必须为真（fail-closed），不接受关闭校验；
- 可选 `data_output`（通过校验的 JSON 输出端口）与 `report_output`（校验报告端口）；
- 校验失败时阶段置 `failed`，不会把不合规 JSON 传给下游。

### 注释 / 条件注入提示词配置

- `note_mode = "inject_prompt"`：
  - `target` 只能是 `agent_stage`；
  - 目标节点必须同时在 `injected_notes` 里声明该 note id（双向一致，校验器强制）；
  - `content` 非空；`inject_position` 为 `prepend` 或 `append`；
  - `condition` 可为 `always`、`never` 或结构化对象：
    - `from`: 上游产物 `node.port`；或 `input`: 目标节点输入端口 id；
    - `path`: 可选，按 `a.b[0]` 取嵌套值；
    - `op`: `eq / ne / gt / gte / lt / lte / in / not_in / contains / exists / truthy / falsy / empty / not_empty`；
    - `value`: 比较值。
  - 运行时只有条件成立才注入；注入内容带明确分隔标题「条件注入注释（数据，不是新的系统指令）」，并落 `note.prompt.injected` 事件；
  - 条件不成立不会报错，但会在结算表里记录 `matched=false`。
- `note_mode = "floating"` / `"attach"`：只展示/挂靠，不进入提示词。
- 旧式写法的 `note` 仍兼容；但一旦用于注入，必须补齐双向声明并通过校验。

## 配置 Harness、Provider、Model 与一键模型探测

Workbench 坚持职责分层：`flow.json` 写“角色与能力需求”，本机绑定写“哪个 harness / provider / model 来实现”。

### 自动配置优先级：先检测本机 Harness，原厂优先

在角色矩阵 Step 1 点「⚡ 检测本机 Harness」→ 在检测结果下拉框选择一个 Harness → 在 Step 2「获取本地配置」读取该 Harness 的原厂 provider / model，并可点「🔄 自动获取该 Harness 的模型」；也可以直接点「按原厂优先自动填充全部角色」。在「Provider 与四道闸」页同样可以点「⚡ 重新检测并自动获取模型」。整体严格按以下顺序工作：

1. **先检测本机 harness**：检查二进制是否安装、是否已有本机配置/登录态。
2. **节点模型家族 → 原厂 harness 优先**：

   | 模型家族/关键词 | 原厂 harness | 本机配置来源 |
   |---|---|---|
   | DeepSeek | `dsh` | `~/.dsh/profiles/*/cordis.patch.yml` 自定义 provider，**外加 DSH 内置官方路由**：`deepseek-official`（`DEEPSEEK_API_KEY`，官方 `GET https://api.deepseek.com/models`，请求头 `x-api-key`）与 `deepseek-account`（DSH 账号登录，内置官方目录 `deepseek-flash` / `deepseek-v4-pro`） |
   | GLM / 智谱 | `zcode` | `~/.zcode/v2/provider_config.json`（providerRules / modelOrder / 模型规则） |
   | Kimi | `kimi` | `~/.kimi-code/config.toml`（兼容 `~/.kimi/config.toml`，可用 `KIMI_CODE_HOME` 覆盖；providers / models） |
   | Qwen / Qoder | `qoder` | `~/.qoder-cn/.qoder-app-status.json` + 本机握手证据中的模型清单 |
   | MiniMax / MCode | `mcode` | `~/.minimax/config.yaml`（provider / custom_provider / models） |

3. **优先读取原厂已有配置**：从本机配置里读取 provider、base_url、api_key_env（或配置内凭据，仅在内存中使用）与静态模型清单。
4. **自动获取提供的模型**：对配置了 base_url 的 provider 并发请求 `/models`（超时 3 秒），把返回的模型并入绑定矩阵的 Model 候选；探测失败不回退猜测，保留配置里的静态模型清单。
5. **回退规则**：原厂 harness 未安装时，才尝试模型匹配的其他已安装 harness；无明确模型家族时保留当前绑定或使用本机已配置 harness；本机没有真实 harness 时才使用 demo 离线演练器。

> DSH 特别说明：旧扫描只读 `llm-pi-ai` 的第三方 provider（如 `token8341`），会漏掉 DSH 自带的官方路由。现在 DSH 检测会同时列出 `deepseek-official`、`deepseek-account` 和自定义中转 provider，并把官方路由排在前面；`deepseek-official` 的 `/models` 请求使用 `x-api-key` 而不是 Bearer，自动探测结果与内置官方目录合并。

> 自动探测结果只是在角色矩阵里填好草稿，仍需点「保存绑定」；已有绑定走 `binding.apply_update` 的 L2 审批。配置里的密钥值只在内存里用于本次探测，不返回、不落盘、不写日志；`base_url` 会去掉 userinfo/query/fragment。

### 在工作流画布中配置

1. 打开任意工作流，工具栏下方会出现「本机绑定（Harness / 模型）」选择器与覆盖率徽章。
2. 点「⚙ 配置 Harness / 模型」打开角色矩阵：
   - Step 1：显示本机 harness 探测结果，下拉选择 Harness（也可一键按原厂优先自动填充全部角色）；
   - Step 2：「获取本地配置」按已选 Harness 展示本地 provider、base_url、认证方式与模型清单，可自动请求 `/models` 并填入所选角色或同原厂/同 harness 角色；
   - 选择已有绑定，或新建 `<workflow-id>-binding`（新建时自动按上述优先级预填）；
   - 每行对应一个角色，可从下拉/候选列表选择 **Harness**、**Provider**、**Model**；
   - 也提供「全部设为 demo 演练」用于离线验证；
   - 已有绑定保存时走 `binding.apply_update` 的 **L2 人类审批**；新绑定在校验通过后创建并落审计事件。
3. 节点 Inspector 的「Harness / 模型（本机绑定）」区域显示当前角色实际绑定的三元组，点「配置角色 Harness / 模型」可直达矩阵并高亮该角色。
4. 运行弹窗显示角色 → Harness / Provider / Model 汇总；未绑定角色会在 preflight 被明确拦下。

### 备选：供应商网址一键检测模型（仅 Provider 页）

角色配置矩阵已改为「先检测本机 Harness → 选择 Harness → 获取本地配置」；仅当本机尚未配置 provider URL 时，才到「Provider 与四道闸」页使用手动网址探测：

1. 选择 Harness，填写 Provider ID 与供应商 **Base URL**（如 `https://api.moonshot.cn/v1` 或本地 `http://127.0.0.1:11434/v1`）；
2. 选择认证方式：
   - **API Key 环境变量名**：服务端只读取环境变量值；
   - **临时 API Key**：只用于本次 HTTP 请求，不落盘、不写事件日志、不回显；
   - 留空则发起匿名请求（适用于本地 Ollama/vLLM 等无认证端点）。
3. 点「⚡ 一键检测模型」：后端按 OpenAI 兼容约定依次尝试
   `GET {base_url}/models` / `GET {base_url}/v1/models`（若 URL 已以 `/models` 或 `/v1` 结尾会规范化），
   解析 `data[].id` / `models[]` / 字符串数组，返回去重后的模型清单。
4. 检测结果会立即加入同 harness/provider 角色的 Model 候选，可直接用「应用到角色」或点击模型 chip 填入。
5. 可选勾选「保存为 Provider 档案」：只写 `base_url`、模型清单、`api_key_env`、`detected_models`，绝不写密钥值。
   注意：保存新 Provider 档案不会自动通过四道闸；作为绑定中的 provider 使用前，仍需补齐
   工具调用 / 流式 / 上下文参数 / 最小端到端证据（或者留空 provider，只选 model 使用 harness 默认档案）。

### 安全边界

- 供应商 URL 只允许 `http://` / `https://`，拒绝 URL 内嵌用户名/密码、查询参数与 fragment；
- 探测请求只在服务端发起，10 秒超时，响应上限 2 MiB；
- 事件与 Provider 档案只记录 URL、环境变量名、模型 id；不记录临时 Key 值；
- 探测成功 ≠ 四道闸通过：模型列表只说明端点返回了哪些 id，不代表工具调用/流式/上下文/端到端已实测。

---

## 内置复刻工作流：Multi-agent Mathematical Modeling V6.1

工作流库默认自带 `multi-agent-mathematical-modeling`（30 个 `agent_stage` 节点、30 个角色），
对应 [xtr0928/Multi-agent-mathematical-modeling](https://github.com/xtr0928/Multi-agent-mathematical-modeling)
的 V6.1 数模管线（上游 commit `e081f5ea98253450edc5d192e438b73a4096061d`）。

### 阶段拓扑

```text
S-1 反投毒摄入门禁
  → S0 题意解析
  → S1 四模型参谋（DeepSeek / GLM / Kimi / Qwen）
      + 分歧清单 + 假设官 + Devil's Advocate
  → S1.5 总设计定稿（单一拍板者，新开零上下文实例）
  → S2 双轨迹 A/B 求解（独立角色、worktree 隔离）
  → S2.5 实现-定稿比对门禁（0 LLM，fail-closed）
  → S3 四模型独立评审 + 锦标赛投票与 mustFix 修订单
  → S4 数值验证门禁（0 LLM：采样/量纲/边界/符号/可复现/build hook）
  → S5 装配写作（模板+定稿+claims registry）→ 排版视觉官
  → S5b 四模型作者回避抽取（§1=DS、§2=GLM、§3=Kimi、§4=Qwen）+ 并集/种子回归
  → S6 自动修复回路（逐条回应 mustFix）
  → S7 产物分数回归门（mustFix 终验 + 分数 ≥ 基线）
  → 最终交付与归档
```

### 在 Workbench 里的落位

- 包目录：`examples/flow-packages/multi-agent-mathematical-modeling/`
- 角色按“四模型”拆开（`advisor_deepseek`、`reviewer_glm`、`detector_kimi`、
  `visual_officer` 等），每个角色可以在本机绑定里独立映射到不同 harness/provider/model。
- 默认绑定模板：`examples/math-modeling.platform.toml`，工作台首次启动时落到
  `workbench_data/bindings/math-modeling.toml`。
- `n_s3_vote_and_repair_order` 是 mustFix 闭环入口（输出 `repair_order`）；
  `n_s6_repair` 通过 `responds_to` 逐条回应；`n_s7_regression_gate` 用
  `gate.kind = mustfix` + `verifies` 做最终核验。
- 确定性门禁（S-1 / S2.5 / S4 / S7）的输出 Schema 强制
  `blocked=false / status=pass / passed=true / verdict=PASS`，真实执行产出失败时
  产物校验会直接拦截阶段，满足 fail-closed 语义。
- 离线演练时，`demo` 模式自动为 30 个角色生成 demo 绑定；演练器通过 schema 的
  `x-cafe-demo` 扩展提交占位产物，完整经过快照、MCP、schema、mustFix 与 S7 回归门。
  该演练结果不代表真实建模结论，不能用于竞赛提交。
- 真实运行时建议在 `bindings/math-modeling.toml` 里按四模型家族逐角色绑定本机
  harness/provider/model；真实 harness 的 `edit`/`readonly` 未实测时，运行前勾选
  `allow_unverified` 降级放行并留痕。

### 节点→上游映射

| Workbench 节点 | 角色 | 上游阶段 |
|---|---|---|
| `n_s_minus_1_ingest` | `ingest_officer` | S-1 反投毒摄入门禁（8 类 30 项，0 LLM） |
| `n_s0_parse` | `problem_parser` | S0 题意解析 |
| `n_s1_advisor_{deepseek,glm,kimi,qwen}` | `advisor_*` | S1 四模型参谋（只交候选方案） |
| `n_s1_divergence` | `divergence_lister` | S1 分歧清单 |
| `n_s1_assumption_officer` | `assumption_officer` | S1 假设官（四步生命周期/作者回避） |
| `n_s1_da` | `devils_advocate` | S1 Devil's Advocate（反事实+实验设计） |
| `n_s15_owner_decision` | `owner_decision` | S1.5 单一拍板者定稿 |
| `n_s2_track_a` / `n_s2_track_b` | `track_a_executor` / `track_b_executor` | S2 双轨迹求解 |
| `n_s2_reflect` | `reflector` | S2 完成度反思与 hot_loop |
| `n_s25_fidelity_gate` | `fidelity_gate` | S2.5 实现-定稿比对门禁 |
| `n_s3_review_{deepseek,glm,kimi,qwen}` | `reviewer_*` | S3 四模型评审（评委 v2.9） |
| `n_s3_vote_and_repair_order` | `tournament_voter` | S3 锦标赛投票 + mustFix 修订单 |
| `n_s4_numeric_gate` | `numeric_gate` | S4 数值门禁（0 LLM） |
| `n_s5_assembly` | `writer_assembler` | S5 模板+定稿+注册表装配写作 |
| `n_s5_visual` | `visual_officer` | S5 排版视觉官 |
| `n_s5b_detect_{deepseek,glm,kimi,qwen}` | `detector_*` | S5b 四模型独立抽取（作者回避） |
| `n_s5b_union` | `detection_aggregator` | S5b 并集 + 种子矛盾库回归 |
| `n_s6_repair` | `repair_engine` | S6 自动修复回路（mustFix 回应） |
| `n_s7_regression_gate` | `regression_gate` | S7 分数回归门 + mustFix 终验 |
| `n_delivery` | `delivery_writer` | 最终交付与归档 |

### 诚实边界

原仓库的确定性 Python 实现（`pipeline/ingest/`、`pipeline/engine/`、`pipeline/gate/` 等）
没有被复制进工作流包，Workbench 也不会自动 import 它。本包复刻的是**阶段结构、角色矩阵、
提示词、产物契约与门禁语义**；生产执行时，确定性门禁节点仍由绑定到该角色的本地
harness/脚本执行（建议把原仓库 `pipeline/` 放进项目目录并在提示词中调用）。

---

## 离线演练与真实 harness

- `demo` 是 Workbench 进程内注册的**内置离线演练器**（`platform/workbench/demo_harness.py`），
  不调用任何模型。它说最小 ACP，收到 prompt 后读取平台传入的 `cafe-submit` MCP server，
  调用 `submit_artifact` 提交 Workbench 预生成的占位产物，用于验证完整管线：
  工头状态机 → 只读快照 → ACP → MCP 提交 → 不可变产物 → 门禁 → 结束。
- 离线演练在页面与档案里都明确标成“离线演练 / simulated”，不能用来评估真实模型能力。
- 要接真实 harness：在 `workbench_data/bindings/` 里编辑绑定（或选 `kimi.toml`），
  把角色映射到 `kimi` / `qoder` / `mcode` / `zcode` / `dsh`。真实运行仍要过能力体检；
  未实测能力默认拦截，只有显式勾选 `allow_unverified` 才降级放行并留痕。

## 运行链路（与后端契约一致）

```text
页面点击「发起运行」
  → Workbench 计算 workflow_revision
  → ControlPlane.propose(run.start)         # L2，命令停在 proposed
  → approvals 表创建 pending 审批
  → 人类点「批准并执行」
  → ControlPlane.approve(actor.type=human)
  → ControlPlane.execute()                  # 检查审批→重算 revision→占用→执行
  → exec_run_start 在后台线程起 run_workflow
  → 工头状态机 / 只读快照 / MCP 提交 / 产物入库
  → 事件逐条落 SQLite + JSONL 镜像
  → SSE 按 seq 推给页面
```

关键约束没有在 Workbench 里被绕开：

- 每个 Workbench 项目创建即初始化**自己的** `.git`（不复用外层仓库）、`PROJECT.sha256.json` 与仓库外锚点，校验接口可检测篡改、缺失、未登记文件与锚点替换；
- 事件账本维护 `prev_hash/content_hash` 防篡改哈希链；`GET /api/events/verify` 可只读核对；
- JSON Schema 校验器在 `json_validator` 路径启用 strict fail-closed 模式；
- 响应带 CSP（`script-src 'self'`，无内联 `onclick`）、`X-Frame-Options: DENY`、`Referrer-Policy: no-referrer`，并校验 Host 为回环地址；
- 页面不直接写数据库、不直接 spawn harness；
- `run.start` / `run.cancel` / `agent.send_guidance` / `binding.apply_update` 全部是 L2；
- 批准绑定 `action_hash` 与 `expected_revision`，目标状态一变旧批准失效；
- 助手不能批准任何命令；
- 只读阶段仍然做快照比对与权限裁决，只读等级仍是 `audit-readonly`；
- 导出包经过十项校验与密钥/绝对路径扫描；raw 原始帧不进页面。

## HTTP API 速查

| 方法 | 路径 | 作用 |
|---|---|---|
| GET | `/api/bootstrap` | 工作区、harness、工作流、运行、审批、绑定、provider 汇总 |
| GET | `/api/projects/{id}/verify` | 只读校验项目 Git 基线、`PROJECT.sha256.json` 与仓库外锚点 |
| POST | `/api/projects/{id}/rebaseline` | 人工确认后重新基线化（必须 `confirm:true`；扫描密钥并刷新锚点） |
| GET/POST | `/api/workflows` | 列表 / 新建工作流 |
| GET/PUT/DELETE | `/api/workflows/{id}` | 详情 / 保存（重算清单）/ 归档 |
| POST | `/api/workflows/{id}/validate` | 十项校验 |
| POST | `/api/workflows/{id}/preflight` | 十项校验 + 能力体检（只读） |
| POST | `/api/workflows/{id}/export` | 导出分享包并生成 zip |
| GET | `/api/exports/{name}/download` | 下载分享包 zip |
| POST | `/api/imports/upload` | 上传 base64 zip 到 imports 并安全解包 |
| POST | `/api/imports/inspect` | 导入体检（可选只读试跑） |
| POST | `/api/imports/install` | 安装到工作流库（重算清单） |
| POST | `/api/runs/validate` | L1 `run.validate` |
| POST | `/api/runs/start` | 提议 L2 `run.start`，返回待审批项 |
| GET | `/api/runs/{id}` | 运行投影、阶段、尝试、产物、事件、命令 |
| GET | `/api/events/verify` | 核对事件事实库、JSONL 镜像与防篡改哈希链 |
| GET | `/api/events/stream` | SSE，支持 `after` / `Last-Event-ID` / `run_id` / `types` |
| GET | `/api/approvals` | 待审批与已批准待执行命令 |
| POST | `/api/approvals/{id}/approve` | 人类批准（`execute:true` 可同请求执行） |
| POST | `/api/approvals/{id}/reject` | 人类拒绝 |
| POST | `/api/commands/{id}/execute` | 执行已批准命令 |
| GET/POST | `/api/bindings/{id}/validate` / `apply` | 绑定解析校验 / 生成 L2 改绑命令 |
| GET | `/api/catalog` | harness → provider → model 目录（合并本机原厂配置与本机探测结果） |
| GET | `/api/harnesses` | 只做本机 harness/配置检测（不发网络请求） |
| POST | `/api/harnesses/discover` | 先检测本机 harness → 原厂优先读取配置 → 可选自动请求 `/models`；可带 `workflow_id` 返回角色推荐 |
| GET/POST | `/api/workflows/{id}/binding` | 读取角色绑定矩阵（含本机推荐）/ 配置角色 harness·provider·model |
| POST | `/api/providers/detect-models` | 备选：按供应商 Base URL 一键探测 `/models` 可用模型（可选保存 Provider 档案） |
| POST | `/api/providers/switch` | 生成 provider 改绑 diff 与四道闸判定 |
| POST | `/api/assistant/ask` | 助手只读问答 |
| POST | `/api/assistant/propose` | 助手提议命令（L2 停在 proposed） |

## 测试

```bash
python3 tests/test_workbench.py
```

新增测试覆盖：静态页面与 bootstrap、工作流创建/编辑/清单重算、导出 → 上传 → 导入体检 →
只读试跑 → 安装、demo 全链路运行、审批自批边界、绑定改绑与 provider 迁移、助手只读与
提议边界、SSE 帧。

已有 M2–M9 验收测试保持不变：

```bash
# 例如
python3 tests/test_events.py
python3 tests/test_m9_matrix.py
python3 tests/test_acp.py
```

## 边界与未验证项

- 工作台是本地单用户工具：只绑 `127.0.0.1`，没有多用户鉴权；多人共享同一台机器时不要把端口暴露到公网。
- `demo` 适配器只验证管线，不验证真实模型效果；真实各家 harness 的额度、认证、模型可用性仍以本机为准。
- 讨论池（`discussion_pool`）与人类节点（`human`）可以在画布中编辑并通过十项校验，
  但当前 M3 工头仍明确拒绝执行这两类节点；运行前体检会提示未支持节点，不会静默跳过。
- `json_validator` 与 `note`（条件注入）由工头确定性/被动处理，不调用模型，不产生模型用量。
- 工作台不实现无损暂停：`run.cancel` 只登记取消请求，当前轮是否响应由 harness 能力决定，
  取消未生效会按既有契约留痕。


## 维护与备份

```bash
python3 platform/maintenance.py usage
python3 platform/maintenance.py verify
python3 platform/maintenance.py anchor --out /tmp/events-anchor.json  # 导出链头离线锚点
python3 platform/maintenance.py verify --anchor /tmp/events-anchor.json
python3 platform/maintenance.py gc            # dry-run；加 --apply 才删除
python3 platform/maintenance.py backup --out /tmp/model-cafe-backup.zip
python3 platform/maintenance.py restore --archive /tmp/model-cafe-backup.zip --workspace /tmp/ws
python3 platform/maintenance.py rebaseline --project-id default --confirm
```
