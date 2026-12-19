# T5 M9 自验

## 前置

T1–T4 全部验收。开工前先跑这六条并把输出贴进报告：

    python3 tests/test_m9_zcode.py
    python3 tests/test_m9_dialects.py
    python3 tests/test_m9_dsh.py
    python3 tests/test_m9_matrix.py
    python3 tests/probes/m9_matrix_spotcheck.py
    python3 tests/probes/preflight_tier_spotcheck.py

## 必读

1. reference/notes/M9-架构契约与分工.md 全文（重点第 0、7、8 节）
2. tests/m3_selfcheck.py、tests/m4_selfcheck.py（自验脚本的写法与报告格式）
3. platform/host/ 全部驱动与 dialect
4. reference/notes/M9-能力矩阵.md

## 允许改动的文件

- tests/m9_selfcheck.py（新建）
- tests/probes/logs/m9/

**不许改 platform/ 下任何实现文件**。自验发现实现有 bug，写进报告，由主会话决定怎么修。

## 绝对禁止

- **不许清空 tests/probes/logs/m2、m3、m4、m5、m6、m7、m8 下的任何东西。** 数据只写 tests/probes/logs/m9/。
- **不许跑 tests/m3_selfcheck.py、tests/m4_selfcheck.py、tests/m5_selfcheck.py、tests/m6_selfcheck.py。**
- 不许伪造通过：跑不了就写"未验证"与原因。
- 不许用"模型说 ok"代替任何断言。

## 要做什么

写 tests/m9_selfcheck.py，六步，全过退出码 0，否则 1，报告写
tests/probes/logs/m9/selfcheck.json，数据写 tests/probes/logs/m9/data/（只有显式 --clean 才清空它）：

1. **ZCode**：完整握手序列（含反向请求应答）→ 发一轮只读提示 → 收到完整帧（若分片则重组成功）
   → 写请求被拒 → 产物提交成功。
2. **Qoder CN**：`initialize ＋ `session/new → 一轮 → 权限裁决 → 产物提交；**未登录时的提示也要验**。
3. **MCode**：ACP 一轮 ＋ 问卷表单 ＋ `permissionMode 生效；`mcode exec 的一次性只读阶段配快照比对。
4. **DSH**：`--profile headless --json 一轮 ＋ `--patch MCP 提交；
   **未设 `DEEPSEEK_API_KEY 时给出明确错误**。
5. **矩阵与降级**：矩阵里每一项都有证据路径；把某家的"未验证"能力拿去跑需要它的角色 →
   体检必须拒绝或显式降级，**不许静默放行**。
6. **回归**：Kimi 的既有能力与 M2–M8 的测试全过。

## 关于额度的硬规矩

四家实跑会消耗额度；DSH 未设密钥、ZCode 额度可能不足、Qoder 可能未登录。
**跑不了就如实写"未验证"，不许伪造通过。** 跑不了的步骤让自验以非零退出，
并在报告里写明"需要用户提供什么"（密钥／登录／额度）。

## 报告里要写

- 六条前置命令的输出。
- 六步各自的结果与关键证据字段。
- 每家**实测了哪几项、哪些是未验证**，以及未验证的原因。
- 扫一遍自验产出的全部文件，密钥样式命中数必须是 0。
