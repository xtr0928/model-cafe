# T3 切换与留痕

## 前置

T1、T2 已验收。开工前先跑这六条并把输出贴进报告：

    python3 tests/test_m7_profiles.py
    python3 tests/test_m7_gates.py
    python3 tests/test_m5_commands.py
    python3 tests/test_m5_approvals.py
    python3 tests/test_m5_service.py
    python3 tests/probes/m5_service_spotcheck.py

## 必读

1. reference/notes/M7-架构契约与分工.md 全文（重点第 1、5、7 节）
2. platform/control/commands.py、platform/control/approvals.py、platform/control/service.py、platform/control/executors.py（M5 的命令与审批；切换要走 binding.propose_update ＋ binding.apply_update）
3. platform/providers/profiles.py、platform/providers/gates.py
4. platform/runner/failmatrix.py（USAGE_LIMIT 的分类口径）与 platform/core/errors.py 的 ErrorCategory
5. platform/runner/runner.py 的失败处理路径（哪里落失败事件；你要在那里补一条 provider.exhausted）
6. platform/runner/binding.py、platform/cli.py 的 build_parser 与 main

## 允许改动的文件

- platform/providers/switch.py（新建）
- platform/runner/runner.py（**只加**：识别到 USAGE_LIMIT 失败时落一条 provider.exhausted 事件；**不许自动换 provider**，既有行为一个都不许改）
- platform/cli.py（**只加** `provider 子命令；已有子命令与参数一个都不许动）
- tests/test_m7_switch.py（新建）

## 要做什么

### 1. platform/providers/switch.py

    def plan_switch(binding_path, *, role, to_provider, profiles_dir, reason) -> dict
    def record_switch(events, *, run_id, role, from_identity, to_identity, reason, confirmed, impact) -> dict

- `plan_switch：读当前绑定，构造把 `role 的 provider 改成 `to_provider 的**新绑定全文**（只改这一个角色的
  provider 字段，其余逐字节保持），返回

      {"role":…, "from": {"harness","provider","model"}, "to": {"harness","provider","model"},
       "diff": <unified diff 字符串>, "new_text": <新绑定全文>, "current_sha256":…,
       "gate_missing": [ … ], "blocked": bool, "reason": reason}

  - `to_identity 从 `profiles_dir/providers/<harness>/<to_provider>.json 取；档案不存在时抛
    PlatformError(PRECONDITION_FAILED)。
  - `gate_missing 用 T1 的 missing_gates；非空 → `blocked=True。
  - **本函数一个字节都不许写盘**（契约第 5 节第 4 条：M7 不自己写 platform.toml）。
  - 新全文必须能过 `load_binding 解析；解析不了就抛 PRECONDITION_FAILED。
- `record_switch：落一条 `provider.switched 事件，payload 必须有：
  `role、`from（harness/provider/model）、`to（harness/provider/model）、`reason、
  `confirmed（bool，是否人工确认）、`impact（对已产出产物的影响说明，没有就写 "none"）。
  事件类型只能在这三个之内：provider.gate.checked、provider.exhausted、provider.switched。

### 2. platform/runner/runner.py

只加一处：在**已经判定为 USAGE_LIMIT 失败**的路径上（不要新造判定），落一条 `provider.exhausted，
payload 必须带：run_id、stage_id、attempt_id、当前 provider 身份（harness／provider／model）。
**工头不许自己换 provider、不许重试、不许改绑定**（契约第 5 节）。既有失败结局与事件一个都不许改。

### 3. platform/cli.py

只加 `provider 子命令，四个：

    platform provider list [--profiles DIR]
    platform provider gate <harness> <provider> [--profiles DIR]
    platform provider switch --role <role> --to <provider> --reason <文本> [--binding FILE] [--profiles DIR]
    platform provider stats [--data-dir DIR]

- `list：列每个 harness 下的 provider、四道闸状态、缺哪几项。纯读。
- `gate：打印该 provider 的四道闸判定与证据路径。纯读。档案不存在时非零退出并写明原因。
- `switch：**只生成 diff 与提议，不落盘**（契约第 5 节第 5 条）。`blocked 为真时非零退出并列出缺哪几闸。
- `stats：调用 T4 的 aggregate（若 T4 还没落盘，就打印"统计模块未就绪"并以非零退出，**不许自己造一份统计**）。
- 四个子命令都**不许打印任何密钥值**；`api_key_env 只打印变量名。

### 4. tests/test_m7_switch.py

用 unittest，零依赖，夹具放 tempfile。至少覆盖：

- `plan_switch 不写盘：调用前后绑定文件的 sha256 与 mtime 都不变。
- `plan_switch 的 new_text 只改了目标角色的 provider，其余角色的绑定逐字不变，且能被 load_binding 解析。
- `plan_switch 对缺闸的 to_provider 返回 blocked=True 且 gate_missing 非空。
- `plan_switch 对不存在的 provider 档案抛 PRECONDITION_FAILED。
- `record_switch 落的事件类型是 provider.switched，payload 六个字段齐全。
- 事件清单封闭性：把这次运行落下的所有事件类型收集起来，去掉 M2–M6 已知类型后，
  只允许出现 provider.gate.checked／provider.exhausted／provider.switched 三个。
- 注入一次 USAGE_LIMIT 失败跑工头：必须落 provider.exhausted，payload 带 run_id／stage_id／attempt_id 与
  provider 身份；且**绑定文件一个字节没变**、没有新的 provider.switched 事件（证明工头没自动换）。
- `provider switch 子命令：blocked 时非零退出；未 blocked 时输出里有 diff 且绑定文件没变。
- 输出里没有密钥样式的串（正则 sk-[A-Za-z0-9_-]{8,} 与 (?i)bearer\s+\S{8,} 扫 stdout/stderr）。

## 报告里要写

- 六条前置命令的输出。
- `python3 tests/test_m7_switch.py 的输出。
- 真实跑一次 `platform provider list 与 `platform provider switch 的输出（贴 stdout，不许贴密钥）。
- 明确写：真实"换 provider 后跑一个阶段"这一步本机做不了（没有第二个可用且已过闸的 provider），
  只验到机制层。这是契约第 8 节写明的已知缺口，**不许伪造通过**。
