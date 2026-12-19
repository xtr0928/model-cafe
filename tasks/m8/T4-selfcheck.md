# T4 M8 自验

## 前置

T1–T3 全部验收。开工前先跑这六条并把输出贴进报告：

    python3 tests/test_m8_export.py
    python3 tests/test_m8_import.py
    python3 tests/test_m8_trial.py
    python3 tests/test_flowpkg.py
    python3 tests/test_m7_gates.py
    python3 tests/probes/m5_service_spotcheck.py

## 必读

1. reference/notes/M8-架构契约与分工.md 全文（重点第 0、6、7 节）
2. tests/m3_selfcheck.py、tests/m4_selfcheck.py（自验脚本的写法与报告格式）
3. platform/share/ 全部文件
4. platform/flowpkg.py、platform/runner/binding.py、platform/providers/

## 允许改动的文件

- tests/m8_selfcheck.py（新建）
- tests/probes/logs/m8/

**不许改 platform/ 下任何实现文件**。自验发现实现有 bug，写进报告，由主会话决定怎么修。

## 绝对禁止

- **不许清空 tests/probes/logs/m2、m3、m4、m5、m6、m7 下的任何东西。** 数据只写 tests/probes/logs/m8/。
- 不许伪造通过：跑不了就写"未跑"与原因，退出码非零。
- 不许写对方的 platform.toml。

## 要做什么

写 tests/m8_selfcheck.py，七步，全过退出码 0，否则 1，报告写
tests/probes/logs/m8/selfcheck.json，数据写 tests/probes/logs/m8/data/（只有显式 --clean 才清空它）：

1. **导出**：从 `examples/flow-packages/plan-review-fix 导出一份分享包 → 十项校验全过；
   包里没有绝对路径、没有密钥、node 的 `harness 都是 `null；`.gitignore 挡得住凭据文件名。
2. **导入报告（本机满足）**：对同一份包在本机导入 → 每个角色"通过"或"补偿通过"，补偿方式写明。
3. **导入报告（缺能力）**：造一份需要 `forms 而本机档案没有的角色 → 报告必须**拒绝**并写明缺什么；
   再造一份 `min_version 高于本机的包 → 拒绝并给升级命令。
4. **推荐 provider**：每个角色都有推荐 provider 或明确写"本机没有可用 provider"；
   推荐必须来自**已过闸**的档案。
5. **绑定 diff 不落盘**：导入前后 `platform.toml 的 sha256 不变。
6. **试跑**：只读阶段试跑成功并落 `share.trial_finished；临时目录之外没有文件被写。
   **需要真实 Kimi 与额度**；跑不了就写"未跑"与原因，这一步算失败，不许伪造通过。
7. **跨机器模拟**：把分享包拷到一个"只有 DSH 档案、没有 Kimi 档案"的假 profiles 目录里导入 →
   报告必须列出缺的能力并拒绝或降级，**不许假装通过**。

## 报告里要写

- 六条前置命令的输出。
- 七步各自的结果与关键证据字段。
- 第 6 步真实跑了没有；没跑就写明原因（额度／环境），并让自验以非零退出。
- 扫一遍自验产出的全部文件，密钥样式命中数必须是 0。
