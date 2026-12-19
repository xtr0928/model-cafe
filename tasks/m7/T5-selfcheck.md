# T5 M7 自验

## 前置

T1–T4 全部验收。开工前先跑这六条并把输出贴进报告：

    python3 tests/test_m7_profiles.py
    python3 tests/test_m7_gates.py
    python3 tests/test_m7_switch.py
    python3 tests/test_m7_usage.py
    python3 tests/test_m5_service.py
    python3 tests/probes/m5_service_spotcheck.py

## 必读

1. reference/notes/M7-架构契约与分工.md 全文（重点第 0、7、8 节）
2. tests/m3_selfcheck.py、tests/m4_selfcheck.py（自验脚本的写法与报告格式）
3. platform/providers/ 全部文件
4. platform/runner/preflight.py、platform/runner/runner.py、platform/control/

## 允许改动的文件

- tests/m7_selfcheck.py（新建）
- tests/probes/logs/m7/

**不许改 platform/ 下任何实现文件**。自验发现实现有 bug，写进报告，由主会话决定怎么修。

## 绝对禁止

- **不许清空 tests/probes/logs/m2、m3、m4、m5、m6 下的任何东西。** 你的数据只写 tests/probes/logs/m7/。
- 不许伪造通过：跑不了就写"未跑"与原因，退出码非零。
- 不许用"模型回答 ok"代替任何一道闸的证据。

## 要做什么

写 tests/m7_selfcheck.py，六步，全过退出码 0，否则 1，报告写
tests/probes/logs/m7/selfcheck.json，数据写 tests/probes/logs/m7/data/（只有显式 --clean 才清空它）：

1. **未过闸不可用**：造一个 `verified 缺两项的 provider 档案（放自验数据目录，用临时 profiles_dir），
   让一个需要 readonly 能力的角色绑到它 → 体检必须 blocked，且报告写明缺哪几闸；
   再验一次带 allow_unverified=True → **仍然被拦**（硬约束 30）。
2. **过闸判定**：给四份探针证据（齐／缺工具调用／缺流式／缺端到端）→ 判定结论必须与证据一致；
   证据不全时必须是"未验证"。
3. **耗尽留痕**：注入一次 USAGE_LIMIT 失败 → 必须落 provider.exhausted 且带当前 provider 身份与
   run_id／stage_id／attempt_id；**工头不许自己换 provider**：绑定文件 sha256 前后一致，
   且这次运行里没有 provider.switched 事件。
4. **切换留痕与人工确认**：走 binding.propose_update → 人类批准 binding.apply_update → 落
   provider.switched，六个字段齐全；**未批准时 platform.toml 一个字节都不许变**。
5. **归因与统计**：造若干 Attempt 事件（不同 provider／model）→ 统计按三元组分组正确；
   用量缺失时是 "unknown" 而不是 0。
6. **密钥扫描**：扫自验产出的全部档案、事件、报告，密钥样式（sk-…、Bearer …、api_key=…）
   命中数为 0；api_key_env 只有变量名。

## 报告里要写

- 六条前置命令的输出。
- 六步各自的结果与关键证据字段。
- **已知缺口（必须写进报告，不许伪造通过）**：本机没有第二个可用且已过闸的 provider，
  "真实换 provider 后跑一个阶段"这一步做不了；完成标志 1 只验到机制层
  （耗尽留痕 → 提议 → 批准 → 改绑 → 新 run 用新 provider 的绑定）。
  真实切换需要用户提供第二个 provider 的账号与密钥。
  **聊天里贴过的 DeepSeek 官方 key 与 token8341 中转 key 已泄漏，须作废换新，M7 不得使用。**
