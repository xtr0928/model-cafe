# T4 归因与统计

## 前置

T1、T2、**T6** 已验收。开工前先跑这五条并把输出贴进报告：

## 主会话追加的硬约束（2026-12-11）

1. **T6 排在 T4 之前**：T6（`tasks/m7/T6-session-config.md`）把绑定里的模型真正应用到会话，并在 Attempt 结果与 `stage.dispatched` 载荷里落 `model_applied`（会话实际生效的模型）。T4 的三元组归因**必须用实际模型**，不许用绑定声明值冒充。
2. **身份取值顺序**：`model` 一律优先取 `model_applied`；取不到才退回声明的 `model`；再取不到写 `"unknown"`。事件里两者都在时，以 `model_applied` 为准，并在每组结果里补一个 `"model_declared_mismatch": n`（声明值与实际值不一致的 Attempt 条数，声明值缺失就不计）——不一致必须留痕，不许悄悄按声明值统计。
3. **不许新增事件类型**（M7 契约第 7 节的封闭清单不变）。
4. 既有测试必须全绿；确需改断言时改成钉住新行为，不许删断言。
5. 不许在 `platform/profiles/providers/` 下建任何文件；不许跑任何 `*_selfcheck.py`；不许跑变异测试；不许起真实 harness 会话。

    python3 tests/test_m7_profiles.py
    python3 tests/test_m7_gates.py
    python3 tests/test_events.py
    python3 tests/test_m4_wiring.py
    python3 tests/probes/runner_m4_spotcheck.py

## 必读

1. reference/notes/M7-架构契约与分工.md 全文（重点第 1、6 节）
2. platform/providers/profiles.py 的 provider_identity
3. platform/runner/runner.py 的 result_json 构造段（"model" 与 "usage" 两个字段；你要在这里补 account）
4. platform/core/events.py 的 EventStore（read／read_run／transaction）与 redact
5. platform/host/acp.py 的 TurnResult（usage 从哪来、拿不到时是什么）

## 允许改动的文件

- platform/providers/usage.py（新建）
- platform/runner/runner.py（**只加**：result_json 与 stage.result.written 载荷里补 account 字段；既有字段一个都不许改）
- tests/test_m7_usage.py（新建）

## 要做什么

### 1. platform/providers/usage.py

    def aggregate(events) -> list[dict]
    def aggregate_db(db_path) -> list[dict]

- `aggregate(events)：events 是事件列表（每项至少有 type／payload）。**只读，不许写任何表**。
  按 `(harness, provider, model) 三元组分组统计 Attempt：
  - 一个 Attempt 的身份取自它那条 `stage.result.written 或失败事件里带的 model 身份；
    取不到就用 `attempt.state.changed 里能拿到的身份；再取不到就记 `("unknown","unknown","unknown")。
  - 每组返回

        {"identity": {"harness","provider","model"},
         "attempts": n, "succeeded": n, "failed": n,
         "usage": {"input_tokens":…, "output_tokens":…, "total_tokens":…}}

  - `usage：厂商返回了就累加；**拿不到就写字符串 "unknown"，不许写 0、不许估算**（硬约束 29）。
    同一组里有的 Attempt 有用量、有的没有时，组级 usage 写 "unknown" 并在 `"usage_partial": true 里说明。
  - 分组键用元组比较，**不许用"同一家"这种粗口径**（硬约束 32）。
  - 结果按 (harness, provider, model) 升序排列，顺序稳定。
- `aggregate_db(db_path)：只读打开 platform.db（uri mode=ro），读 events 表后调 `aggregate。
  库不存在或表不存在时抛 PlatformError(PRECONDITION_FAILED)，**不许当成空统计**。

### 2. platform/runner/runner.py

只加：result_json 里补 `"account" 字段——脱敏后的账号标识，取不到就写 "unknown"。
账号标识必须先过 `core.events.redact；**不许把 token、密钥、邮箱全文写进结果或事件**。

### 3. tests/test_m7_usage.py

用 unittest，零依赖，事件夹具手写。至少覆盖：

- 两家不同 (harness, provider, model) 的 Attempt → 分成两组，identity 三键齐全。
- 同一家不同 model → 必须分成两组（证明不是粗口径）。
- 用量缺失的 Attempt → 组级 usage 是字符串 "unknown"，不是 0、不是 None。
- 部分有、部分没有 → usage_partial 为真且 usage 为 "unknown"。
- 失败的 Attempt 计入 attempts 与 failed，不计入 succeeded。
- 身份取不到的 Attempt 归到 ("unknown","unknown","unknown")，不丢、不报错。
- 结果顺序稳定：同一批事件打乱顺序输入，输出顺序不变。
- `aggregate 不写库：调用前后 platform.db 的 sha256 不变（只读证明）。
- `aggregate_db 对不存在的库抛 PRECONDITION_FAILED。
- result_json 里的 account 字段存在，且扫不出密钥样式的串。

## 报告里要写

- 五条前置命令的输出。
- `python3 tests/test_m7_usage.py 的输出。
- 对真实事件库跑一次 `aggregate_db 的分组结果（只贴 identity 与计数，**不许贴密钥**）。
- 改动后 `runner_m4_spotcheck.py 与 `test_m4_wiring.py 的结果对比。
