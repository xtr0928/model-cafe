# T2 导入体检报告与绑定 diff

## 前置

T1 已验收。开工前先跑这五条并把输出贴进报告：

    python3 tests/test_m8_export.py
    python3 tests/test_flowpkg.py
    python3 tests/test_m7_profiles.py
    python3 tests/test_m7_gates.py
    python3 tests/test_m3_preflight.py

## 必读

1. reference/notes/M8-架构契约与分工.md 全文（重点第 1、2、4、6 节）
2. platform/share/export.py（T1 的实现与导出包形状）
3. platform/flowpkg.py 的 validate 与 Finding
4. platform/providers/profiles.py 的 list_providers、load_provider_profile、missing_gates、provider_identity
5. platform/providers/gates.py 的 judge
6. platform/runner/preflight.py 的 evaluate 与 _check_need（"通过／补偿通过／拒绝"的三态口径要和它一致）
7. platform/runner/binding.py 的 load_binding 与 Binding 结构
8. platform/cli.py 的 `import 子命令骨架（T1 留的）

## 允许改动的文件

- platform/share/import_report.py（新建）
- platform/share/binding_diff.py（新建）
- platform/cli.py（**只把 `import 子命令接到 T2 的实现上**；其它一个都不许动）
- tests/test_m8_import.py（新建）

## 要做什么

### 1. platform/share/import_report.py

    def build_report(pkg_dir, *, profiles_dir, binding_path=None, events=None) -> dict
    def render_text(report) -> str

报告必须是 dict，**至少**包含这六块：

1. `"validation"：`flowpkg.validate(pkg_dir) 的结论（findings 列表、ok）。
2. `"roles"：每个角色一条
   `{"role":…, "needs": […], "status": "pass"|"compensated"|"rejected", "detail": …,
     "compensation": …（仅 compensated 时有，写明补偿方式）,
     "recommended": {"harness","provider","model"} | None, "recommend_reason": …}
   - 三态口径必须与 `preflight.evaluate 一致：能过就 pass；靠补偿手段过就 compensated 并写明补偿方式；
     过不了就 rejected 并写明缺什么。
   - 拒绝规则（v6 第 11.2 节）：needs 里的 `forms 没有表单或工具调用通道 → rejected；
     `requires.resume 不满足 → rejected 或要求改成一次性（写明是哪一种）；
     档案 `min_version 高于本机 → rejected 并给升级命令。
3. `"providers"：本机每个 harness 下的 provider、四道闸状态、缺哪几项。
4. `"recommendations"：每个角色的推荐 provider。**只能从已过闸（四道闸全过）的 provider 里选**；
   按与参考实现（包里的 provider／model）的匹配度排序；一个都没有就写 `"本机没有可用 provider"。
5. `"binding_diff"：把"参考实现 → 本机推荐绑定"的差异写成 unified diff，**只展示不落盘**（硬约束 34）。
   没有 binding_path 时这一块写 `None 并说明原因。
6. `"notes"：读不动的字段要写明原因，**不许静默丢**。

- `render_text(report)：给人看的文本版，结构清楚、纯文本、不用 emoji。
- 给了 events 就落一条 `share.imported（payload：pkg、workflow_id、ok、rejected_roles、compensated_roles）。
- **导入器一个字节都不许写对方的 platform.toml**（硬约束 34）。要改就走 M5 的
  `binding.propose_update ＋ 人类批准的 `binding.apply_update；报告里只给 diff。

### 2. platform/share/binding_diff.py

    def diff_binding(binding_path, recommended: dict) -> dict

- 读当前绑定文本，按 `recommended（role → {harness, provider, model}）构造新文本，
  返回 `{"diff": <unified diff>, "current_sha256":…, "new_text":…, "changed_roles": […]}。
- **不写盘**。新文本必须能过 `load_binding 解析，解析不了就抛 PRECONDITION_FAILED。
- 绑定文件不存在时返回 `{"diff": None, "reason": "本机没有绑定文件"}，不抛异常。

### 3. 单文件 flow.platform.toml 的导入

`build_report 要能接受一个 `flow.platform.toml **文件**（v6 第 11.4 节）而不是包目录：
读不动的字段写进 `"notes" 并说明原因，**不许静默丢**；能读的部分照常出报告。

### 4. platform/cli.py

把 `import 接到 `build_report ＋ `render_text：`--json 时输出 JSON，否则输出文本；
报告里有 rejected 角色时**以非零退出**（让脚本能判），但仍然要把完整报告打出来。

### 5. tests/test_m8_import.py

用 unittest，零依赖，夹具放 tempfile。至少覆盖：

- 本机满足：对 T1 导出的包导入 → 每个角色 status 是 pass 或 compensated，compensated 的 compensation 非空。
- 缺能力：造一个 needs 含 `forms 而档案没有的角色 → status 是 rejected，detail 写明缺什么。
- `min_version 高于本机 → rejected，detail 里带升级命令。
- `requires.resume 不满足 → rejected 或写明"要求改成一次性"。
- 推荐 provider 只来自已过闸档案：造一个缺闸 provider，它**不许**出现在 recommendations 里。
- 本机一个过闸 provider 都没有 → recommend_reason 写"本机没有可用 provider"，不编造。
- 绑定 diff 不落盘：导入前后 platform.toml 的 sha256 与 mtime 都不变。
- 绑定文件不存在 → binding_diff 为 None 且 notes 里有原因，不抛异常。
- 报告里的 notes：故意放一个读不动的字段，notes 里必须写明原因。
- 单文件 flow.platform.toml 能导入，读不动的字段写进 notes。
- 报告里扫不出密钥样式的串；api_key_env 只有变量名。
- `import 子命令：有 rejected 角色时退出码非零，但 stdout 里仍有完整报告。

## 报告里要写

- 五条前置命令的输出。
- `python3 tests/test_m8_import.py 的输出。
- 真实导入一份 T1 导出的包，贴文本版报告（不许贴密钥）。
- 明确写：导入器没有写 platform.toml（用 sha256 前后对比证明）。
