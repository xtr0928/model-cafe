# M7-T6 会话配置项：把绑定里的模型真正应用到会话

日期：2026-12-11　派发：主会话　实现：子代理（minimax/MiniMax-M3.1-Flash）
前置：**M7-T3 收工之后**才能派（本任务与 T3 都要改 `platform/runner/runner.py`，不许并行）。

## 0. 为什么做

主会话核实：`platform/host/acp.py` 里没有 `model` 这个词，`AcpSession` 不接受模型参数，`runner.py` 只把 `role_binding.model` 写进结果与事件、从不应用到会话。所以绑定写 `kimi-k2`，实际跑的是 Kimi 自己的默认模型 `kimi-code/k3.1-pro`。这会让 M7-T4 的 `(harness, provider, model)` 归因与 M8 的导入推荐失真。

协议层面其实支持：ACP 的 Session Config Options 里，模型就是 `category: "model"` 的配置项，客户端用 `session/set_config_option` 改。**缺口在平台。**

## 1. 一手证据（已实测，不必重跑就能下结论）

证据文件：`tests/probes/logs/m7/kimi-config-option-probe.json`（脚本 `tests/probes/m7_config_option_probe.py`，真实 Kimi 2.10.0，单会话）。

- 握手初始：模型当前值 `kimi-code/k3.1-pro`，可选六个 `kimi-code/*`（`kimi-for-coding`、`kimi-for-coding-highspeed`、`k3-256k`、`k3.1-pro-highspeed`、`k3`、`k3.1-pro`）。
- `{sessionId, configId:"model", type:"select", value}` → 成功，响应 `configOptions` 里 `model.currentValue` 变成设的值。
- `{sessionId, configId, value}`（不带 type）→ 成功。
- `{sessionId, id, value}` → **失败**，`-32602 Invalid params`，`data.configId` 报 `Invalid input: expected string, received undefined`。
- `{sessionId, configId, type:"id", value}` → 成功。
- 坏值 `kimi-k2` → **失败**，`-32603 Internal error`，`data.details` 是 Kimi 原话 `Model "kimi-k2" is not configured in config.toml.`——不是静默忽略。
- 每次成功设置后，Kimi 会发一条 `session/update` 的 `config_option_update` 通知。

## 2. 硬约束

1. 只用 Python 3.13 标准库，**零依赖**；引入任何第三方库都算破例，要先问主会话。
2. **不许**在 `platform/profiles/providers/` 下建任何文件（本机四个角色的 provider 都是 `moonshot`，一旦出现 provider 档案，体检会改走它并被四道闸拦下，M3–M6 的真实运行会全崩）。
3. **不许**跑任何 `*_selfcheck.py`（`tests/m3_selfcheck.py` 会清空并重建 `tests/probes/logs/m3/data/`，毁掉 M3 一手证据）。
4. **不许**改 `tests/probes/logs/` 下任何已有文件，尤其 M4 的一手证据（里面记的 `kimi-k2` 是历史事实）。
5. **不许**跑变异测试（主会话负责）。
6. **不许**起真实 harness 会话（真实探针由主会话安排）；本轮只写代码与不依赖真实进程的单元测试。
7. 密钥只记环境变量名，值不许进代码、日志、报告、命令行。
8. **不许静默降级**：绑定了模型却设不上去，该 Attempt 必须失败并留痕，不许用默认模型顶替继续跑。
9. 既有测试必须全绿；确需改断言时改成**钉住新行为**，不许删断言、不许放宽判定。
10. **不许新增事件类型**（M7 契约第 7 节的封闭清单不变）。

## 3. 文件所有权

允许创建或修改：

- `platform/host/acp.py`
- `platform/host/dialects/__init__.py`
- `platform/host/dialects/kimi.py`
- `platform/runner/runner.py`（**只做加法**：应用模型 + 记实际模型）
- `platform/providers/probe.py`
- `platform/providers/gates.py`（**只做加法**：新增判定，不放宽现有判定）
- `platform/profiles/kimi.json`
- `examples/platform.toml`
- `tests/test_m7_config_option.py`（新建）

其它任何文件都不许动。

## 4. 要做的件

### 4.1 dialect

- 基类 `AcpDialect` 加 `set_config_option_params(session_id, config_id, value, type=None)`。默认实现给通用形状 `{"sessionId", "configId", "value"}`（可选 `type`），并标 `TODO(未验证)`——只有 Kimi 实测过。
- `KimiDialect` 用实测形状：`{"sessionId", "configId", "value"}`，`type` 传了就带上（`"select"` 或 `"id"` 都实测可用；**不许**用 `id` 键）。

### 4.2 AcpSession

- 构造参数加可选 `model=None`。
- `start()` 里 `session/new` 之后、发 `acp.session.created` 事件**之前**，若 `model` 非空：
  - 先看 `session/new` 响应的 `configOptions` 里有没有 `category == "model"`（或 `id == "model"`）的项；没有就直接失败（`PlatformError`，类别用现有的 `MODEL_ERROR` 或 `PRECONDITION_FAILED`，说明「这个 harness 不暴露模型配置项」）。
  - 有就发 `session/set_config_option`，用响应里的 `configOptions` 更新 `self.config_options`。
  - 请求失败要把对端原话带进错误详情（实测坏值会回 `Model "xxx" is not configured in config.toml.`）。
  - 设完之后校验：响应里模型项的 `currentValue` 必须等于请求值；不等也判失败。
- 新增只读属性 `model_applied`（实际生效的模型；没绑模型时取 `configOptions` 的 `currentValue`，取不到写 `None`）。
- `acp.session.created` 的载荷里补 `model_requested` 与 `model_applied`（**加法**，原有键一个不许删）。
- 不发新的事件类型。

### 4.3 runner

- 起会话时把 `role_binding.model` 传给 `AcpSession(model=...)`。
- Attempt 结果与 `stage.dispatched` 事件载荷里补 `model_applied`（**加法**）。
- 设模型失败 → 该 Attempt 失败，走现有失败矩阵，**不许**回退默认模型继续跑。

### 4.4 probe.py

- 用档案里的模型起会话（同 4.2 的路径），`context_params` 证据里补 `model_requested`、`model_applied`、`applied_ok`（`model_applied == model_requested`）。原有字段一个不许删。

### 4.5 gates.py（只加法）

- `context_params` 判定：证据里**同时**带 `model_requested` 与 `model_applied` 时，要求 `model_listed` 为真**且** `model_applied == model_requested`；`applied_ok` 若存在也必须为显式真值。
- 这两个字段缺省时**维持现有口径**（只看 `model_listed`）。
- **不许**放宽任何现有判定；`missing` 的顺序仍按 `GATE_NAMES`。

### 4.6 档案与绑定

- `platform/profiles/kimi.json`：`providers[0].models` 改成 `["kimi-code/k3.1-pro"]`；`note`/`evidence` 里补一句依据（2026-12-11 实测：握手清单六个 `kimi-code/*`，当前默认 `kimi-code/k3.1-pro`；`kimi-k2` 不在清单里且 Kimi 明确拒绝）。**其余字段一个不许动**（尤其 `readonly_compensation` 与 `capability_status`）。
- `examples/platform.toml`：四个角色（writer／reviewer／fixer／verifier）的 `model` 改成 `kimi-code/k3.1-pro`。其余一个字节不许动。

## 5. 测试要求（`tests/test_m7_config_option.py`）

用假 peer／假响应，**不许起真实进程**。至少覆盖：

1. Kimi dialect 的参数形状：必须用 `configId`，不许用 `id`；带不带 `type` 两种都要覆盖。
2. `AcpSession` 应用模型成功：`model_applied` 等于请求值，`acp.session.created` 载荷里有 `model_requested`／`model_applied`。
3. 绑定模型不在清单里 → 抛错，错误详情里带对端原话，且**没有**任何「继续跑」的路径。
4. harness 不暴露模型配置项 → 明确失败，不静默降级。
5. 响应里 `currentValue` 不等于请求值 → 判失败。
6. 没绑模型 → **不发** `session/set_config_option`，`model_applied` 取观察值或 `None`。
7. gates 新增判定：`model_applied != model_requested` → 判缺；两字段缺省 → 与改动前结论一致。
8. 回归：`tests/test_m7_gates.py`（39）、`tests/test_m7_profiles.py`（28）、`tests/test_m3_preflight.py`（16）、`tests/probes/m7_gates_spotcheck.py`（175）、`tests/probes/m7_probe_spotcheck.py`（40）、`tests/probes/m7_profiles_spotcheck.py`（55）、`tests/probes/preflight_tier_spotcheck.py`（87）必须仍全过；确需改断言的，改成钉住新行为并在报告里逐条说明。

## 6. 交付报告

写明：改了哪些文件、每处是加法还是改动、行数、测试命令与结果、偏离任务书之处与理由、仍未验证项。**不许**声称任何未实测的东西已验证。

## 7. 验收（主会话做，子代理不用做）

主会话会：重跑全部测试、写独立抽查脚本、写变异测试（每种变异独立进程）、再跑一次真实 Kimi 探针确认模型真的被应用。

## 8. 主会话追加（2026-12-11 深夜，来自真实跑的经验）

1. **错误分类沿用既有规则，不许一律 MODEL_ERROR**：`session/set_config_option` 的失败要用 `host/jsonrpc.py` 的 `classify_error`（额度／限流关键词 → `USAGE_LIMIT`，认证关键词 → `AUTH_FAILED`，其余 → `MODEL_ERROR`）。理由：工头只在 `category == "usage_limit"` 时落 `provider.exhausted`（M7-T3 已验证）；把它错归成 `MODEL_ERROR` 会让额度耗尽永远不留痕。
2. **轮次失败的类别必须透传**：工头现在会沿用 `turn.error.category`（M4 收尾新增，认不出的才退回 `INTERNAL`）。你在驱动里把原始类别留在 `turn.error` 里，别在 `prompt()` 里吞掉。
3. **真实 Kimi 端到端这轮做不了**：2026-12-11 23:19 的真实重跑，`session/prompt` 直接返回 `-32603 You've reached your monthly usage limit`（月度额度耗尽，原始帧在 `tests/probes/logs/m4/selfcheck-data/runs/run_m4_step2-1231*/attempts/*/frames.jsonl`）。所以本任务**只写代码与离线单测**，真实设置模型的一手证据等额度恢复后由主会话补跑，报告里必须写明「未实测」。
4. **`examples/platform.toml` 的 `model = "kimi-k2"` 是错的**：真实 Kimi 明确拒绝这个值（`Model "kimi-k2" is not configured in config.toml.`）。改成实测存在的值（`kimi-code/k3.1-pro`），并把 `platform/profiles/kimi.json` 的 `models` 一并改正。**M4 的一手证据一个字节都不许改**——那里记的 `kimi-k2` 是历史事实。
5. **不许用默认模型顶替**：设不上就是该 Attempt 失败并留痕。这条与「不许静默降级」同源。
