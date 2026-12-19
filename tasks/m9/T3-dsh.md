# T3 DSH 一次性驱动

## 前置

T1、T2 已验收。开工前先跑这四条并把输出贴进报告：

    python3 tests/test_proc.py
    python3 tests/test_acp.py
    python3 tests/test_m9_zcode.py
    python3 tests/test_m9_dialects.py

## 必读

1. reference/notes/M9-架构契约与分工.md 全文（重点第 1、2、5、7 节）
2. reference/notes/多智能体协同平台-架构设计v6.md 第 3.4 节与附录 D（DSH 路线②与 --patch MCP 注入的实测）
3. platform/host/proc.py 的 ProcHost（一次性进程怎么起、怎么收 stdout、怎么等退出）
4. platform/host/zcode.py（T1 的驱动形状；DSH 的对外形状要跟它对齐）
5. platform/runner/runner.py 的 HARNESSES 与阶段执行路径
6. tests/probes/logs/dsh/（M1 阶段的 DSH 实测记录）

## 允许改动的文件

- platform/host/dsh.py（新建）
- platform/runner/runner.py（**只加**：HARNESSES 加 dsh 条目、一次性阶段的分派；既有行为一个都不许改）
- tests/test_m9_dsh.py（新建）

## 要做什么

### 1. platform/host/dsh.py

走路线②：`dsh --profile headless --json 一次性问答，逐行事件。

- 只读：`--permission-mode read-only；可写：`workspace-write ＋ `--approval-policy ask。
  **绝对不许用 `danger-full-access。**
- 结构化提交靠 `--patch 注入官方 MCP client（`@deepseek-ai/dsh-mcp-client），
  工具以 `mcp__<server>__<tool> 暴露（附录 D 已实测）。
- **没有流式会话、没有 resume 语义**（硬约束 41）：需要多轮或 resume 的角色，
  驱动必须明确拒绝，不许假装能跑。
- 账号：headless 关掉账号与凭据插件，靠环境变量 `DEEPSEEK_API_KEY。
  **未设置时驱动要给出明确错误**（写明缺哪个环境变量），**不许假装能跑**。
- 对外形状与 `ZCodeSession／`AcpSession 对齐（`start／`prompt／`close／`frames_path），
  但 `prompt 只能调一次（一次性）。

### 2. platform/runner/runner.py

只加：HARNESSES 加 `dsh 条目；执行阶段时按 harness 分派到一次性驱动。
**既有 Kimi／ZCode／Qoder／MCode 的分派一个都不许改。**

### 3. tests/test_m9_dsh.py

用 unittest，零依赖。至少覆盖：

- 命令行拼装：只读阶段带 `--permission-mode read-only；可写阶段带 `workspace-write ＋ `--approval-policy ask；
  **任何情况下 argv 里都不出现 `danger-full-access**（用断言扫全部拼装路径）。
- `--profile headless 与 `--json 都在 argv 里。
- `--patch 注入 MCP client 的参数形状正确，工具名以 `mcp__<server>__<tool> 暴露。
- 未设 `DEEPSEEK_API_KEY → 抛明确错误，错误信息里写明缺哪个环境变量。
  （测试里**不许**设置真实密钥；用一个假的环境变量名做反例。）
- 需要多轮或 resume 的角色 → 明确拒绝，错误里写明"DSH 只能跑一次性阶段"。
- `prompt 调第二次 → 抛错（一次性语义）。
- 逐行 JSON 事件的解析：构造几行，解析出的事件类型都在既有清单内。
- 回归：`tests/test_proc.py 全过。

## 报告里要写

- 四条前置命令的输出。
- `python3 tests/test_m9_dsh.py 的输出。
- 真实 DSH 跑没跑；**本机没有 `DEEPSEEK_API_KEY，跑不了就如实写"未验证"**，
  并写明需要用户提供密钥（聊天里贴过的 DeepSeek key 已泄漏，须作废换新，M9 不得使用）。
- argv 拼装的全部路径里没有 `danger-full-access 的证明。
