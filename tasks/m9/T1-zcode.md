# T1 ZCode 专用驱动

## 前置

M8 收官。开工前先跑这四条并把输出贴进报告：

    python3 tests/test_acp.py
    python3 tests/test_proc.py
    python3 tests/test_events.py
    python3 tests/probes/runner_spotcheck.py

## 必读

1. reference/notes/M9-架构契约与分工.md 全文（重点第 1、2、3、7 节）
2. reference/notes/多智能体协同平台-架构设计v6.md 第 1.1 与 3.4–3.7 节（ZCode 的实测序列是唯一依据）
3. platform/host/acp.py 全文（AcpSession 的形状：start／prompt／cancel／set_mode／帧日志／事件落盘／权限裁决）
4. platform/host/proc.py 的 ProcHost 与 platform/host/jsonrpc.py 的 Peer
5. platform/host/dialects/__init__.py 与 platform/host/dialects/kimi.py
6. platform/runner/runner.py 的 HARNESSES 与按 harness 起会话的地方（你要加 zcode 分派）
7. tests/probes/logs/zcode/（M1 阶段 ZCode 的 MCP 实测记录，可作握手形状的参考）

## 允许改动的文件

- platform/host/zcode.py（新建）
- platform/host/dialects/zcode.py（新建）
- platform/host/dialects/__init__.py（**只加** zcode 注册；既有条目与既有行为一个都不许改）
- platform/runner/runner.py（**只加**：HARNESSES 加 zcode 条目、按 harness 分派到新驱动；既有行为一个都不许改）
- tests/test_m9_zcode.py（新建）

**不许改 platform/host/acp.py 的既有行为**（只允许加可选参数）。**不许改 core/、sync/、flowpkg.py。**

## 要做什么

ZCode **不说 ACP**，走自己的协议。实现 `platform/host/zcode.py 里的 `ZCodeSession，
对外形状尽量与 `AcpSession 对齐（`start／`prompt／`cancel／`set_mode／`frames_path／`close），
让工头不用大改就能用。

### 1. 握手序列（v6 第 3.5 节，逐条实现）

1. `zcode app-server --stdio 起进程。
2. 发 `v4/command：`type: "createSession"，`payload 带 `workspaceId、`config: {mode, planEnabled}、`mcpServers；
   `params **必须**有 `commandId、`clientId、`sessionId: null、`issuedAt。
3. **应答反向请求 `session/requestRuntimePreferences**（scope=`runtime-materialization）：
   `additionalDirectories、`nativeSearchEnhancementsEnabled、`toolSearchMode、`memoryEnabled、
   `askUserQuestionAutoResolutionEnabled。**不应答整条命令会失败**（硬约束 40）。
4. 收到 `accepted 与 `sessionId 后发 `session/resume（带 `workspace: {workspaceKey, workspacePath}）。
5. 发 `v4/conversation/subscribe（`topic: "conversation/<sessionId>"、`connectionId、
   `clientMode: "desktop-continuous"），之后收 `v4/conversation/frame（wireVersion 3，`kind: "complete"，
   payload 是 `snapshot 或 `deltas）。
6. **分片重组**：大帧会拆成 `fragment ＋ `dataBase64，必须按序重组。
   **重组失败要报错，不许拿半截帧当完整帧用。**
7. **权限**：`interaction/requestPermission 的应答——只读阶段拒写，edit 阶段按平台策略。
   `requestOfficialMcpAuthHeaders 要么明确拒绝、要么实现，**不许拖着不答**。
8. 模式切换（六种：ask／acceptEdits／plan／auto／readOnly／bypass）与续跑（providerSessionId／handoff）。

### 2. 只读优先走原生档

ZCode 有**原生 readOnly**：只读阶段优先走原生档（M4 第 17 条），锁不上才退回补偿档。
锁没锁上必须落 `readonly.mode_lock 并写明原因，**不许静默**。

### 3. 事件

M9 **不新增事件类型**：复用 host 层既有事件（`process.*、`acp.*、`turn.*、`permission.*、`tool.call.*）。
ZCode 自己的协议帧落帧日志，**不进事件 payload**。

### 4. tests/test_m9_zcode.py

用 unittest，零依赖。**起真实 ZCode 需要额度**；没有额度时相关用例用 `unittest.skipUnless 跳过
并在报告里写明原因，**不许伪造通过**。至少覆盖（用构造的帧，不起进程）：

- createSession 的 params 四个必填键齐全，`sessionId 是 `null。
- 反向请求 `session/requestRuntimePreferences **被应答**（构造一条，断言驱动发出了应答帧）。
- `requestOfficialMcpAuthHeaders 被明确拒绝或实现，**不许挂着不答**。
- 分片重组：把一个完整帧拆成 3 片乱序到达 → 重组结果与原帧逐字相同；
  缺一片 → 抛错，**不许**返回半截帧。
- 权限裁决：只读阶段的写请求被拒；edit 阶段按策略放行。
- 模式切换六种都能发出正确的请求。
- 帧日志与事件：事件类型没有跑出既有清单。
- 真实 ZCode 一轮（可跳过）：完整握手 → 一轮只读提示 → 收到完整帧 → 写请求被拒 → 产物提交成功。

## 报告里要写

- 四条前置命令的输出。
- `python3 tests/test_m9_zcode.py 的输出（哪些跳过、为什么）。
- 真实 ZCode 跑没跑；跑不了就写明原因（额度／登录／环境），**不许伪造通过**。
- 握手序列七步各自有没有实测证据。

## 主会话追加：一手实测（2026-12-11 21:02，充值后重跑）

证据：`tests/probes/logs/m9/zcode-round.json`（脚本 `tests/probes/m9_zcode_round.py`，真实 ZCode 0.18.3 的 `app-server --stdio`，用户充值后额度可用）。**下面每一条都是实测到的，不是推测。**

1. `createSession` 用 `config: {mode: "yolo", planEnabled: false}` **一次成功**；本轮**没有**出现 `interaction/requestPermission`。夹具里的 `build` 本轮没试，**别当成已验证**。
2. `mcpServers` 每项的 `env` 是**数组** `[{"name": ..., "value": ...}]`（本轮实测可用）；形状取自 Antumi 夹具 `reference/repos/antumi/packages/core/src/agents/zcode/fixtures/zcode-session.jsonl`。
3. 反向请求实测到**四种**：
   - `session/requestRuntimePreferences`（params：`scope`、`sessionId`）——必须应答；
   - `interaction/requestOfficialMcpAuthHeaders`（params：`mcpKey`、`pluginId`、`requestId`、`targetOrigin`、`workspace`）——会反复重试；
   - **`session/readReplyLanguage`（params：`sessionId`）——v6 第 3.5 节与本任务书原先都没写**；
   - **`interaction/requestCredentialCipher`（params：`operation`、`requestId`、`value`）——同样没写**。
   本轮对后三种一律回 `-32601` 明确错误，**轮次仍然 completedSuccess**。驱动必须显式应答（回错误也行），**不许拖着不答**（硬约束 40）。后两种要不要真实现，由主会话另行决定；本轮只证明「回错误不会让轮次失败」。
4. 模型从 `session/resume` 的 `result.settings.model` 读：`current` 与 `available`（每项有 `ref`／`label`／`providerLabel`／`contextWindow`）。本轮 `current` 是 `bigmodel-api-3 / GLM-5.4`（`reasoningLevel=max`），可用三个：GLM-5.4（500000）、GLM-5.3（500000）、GLM-5.3-Flash（1000000）。**不许假设模型，一律从 resume 读**；帧里的 `modelSelection` 可作二次印证。
5. 订阅后收 `v4/conversation/frame`：本轮 1220 帧、**0 个分片**（分片重组仍必须实现，本轮没被触发）。
6. 轮次完成的判据（实测可用）：`deltas` 里 `turnHeader` 行的 `state` 变成 `completed*`（本轮 `completedSuccess`），或 `state.updated` 的 `control.phase` 变成 `completedSuccess`。
7. 平台**当前**的提交服务器（`submit_artifact`）被调用 1 次，产物落盘：`sha256 = 1a29fba1eb0abea0324cd1b80480335b08721ce7dc44fc52f8dc27e13d74c223`、57 字节（主会话独立核对一致）。

## 主会话追加：切模型一手实测（2026-12-11，脚本 `tests/probes/m9_zcode_model_round.py`，证据 `tests/probes/logs/m9/zcode-model-round.json`）

1. **权威形状**（Antumi 源码 `reference/repos/antumi/packages/core/src/agents/zcode/zcode-app-server.ts`）：`v4/command` 的 `params = {commandId, clientId, sessionId, type, payload, issuedAt, ...extra}`；选模型是 `type: "switchModelConfig"`、`payload = {provider, model, thought}`、`extra` 带 `baseRevision`（可选 `baseLogEpoch`）。
2. **实测**：切换前 `revision=0`、`config.model=GLM-5.4`；发 `switchModelConfig`（`payload {provider:"bigmodel-api-3", model:"GLM-5.3-Flash", thought:"max"}`、`baseRevision: 0`、`baseLogEpoch` 取自 subscribe ack）→ `result.status = "accepted"`；之后 `state.updated` 的 `patch.config.model` 变成 `GLM-5.3-Flash`、`revision` 0→1、`modelSelection` 同步更新（`switch_applied=true`）。
3. **三条硬规矩**（源码注释 + 实测印证）：① `createSession` **不许**带模型——ZCode 4.1 会因为缺思考强度把整份配置连模式一起丢掉；② `payload.thought` **必须**给，三个模型的档位都是 `low/high/max`、默认 `max`；③ 同一 revision 上发第二条会被判 stale，**`accepted` 不等于已生效**，生效判据是更新的 revision 的 state 里 config 真的变了。
4. 切换后 sendText 一轮：`completedSuccess`，全部帧里 `modelSelection` 都是 `GLM-5.3-Flash`，`submit_artifact` 调用 1 次，产物 `sha256 = 1a29fba1eb0abea0324cd1b80480335b08721ce7dc44fc52f8dc27e13d74c223`、57 字节（主会话独立核对一致）。
5. **平台决定（用户 2026-12-11 拍板）**：ZCode 绑 `bigmodel-api-3 / GLM-5.3-Flash`、思考档位 `max`（上下文 100 万）。驱动必须在会话建立后按绑定发 `switchModelConfig` 并**核对生效**；没生效的 Attempt 算失败并留痕，**不许拿默认模型顶替**（与 M7-T6 同口径）。
6. **仍未实测**：`session/cancel`、`interaction/requestPermission` 的应答形状、`switchCollaborationMode`。这些在实现时按源码形状写，并在报告里标明「未实测」。
