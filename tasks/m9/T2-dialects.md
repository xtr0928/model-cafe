# T2 Qoder CN 与 MCode 的 ACP dialect

## 前置

T1 已验收。开工前先跑这四条并把输出贴进报告：

    python3 tests/test_acp.py
    python3 tests/test_proc.py
    python3 tests/test_m9_zcode.py
    python3 tests/probes/runner_spotcheck.py

## 必读

1. reference/notes/M9-架构契约与分工.md 全文（重点第 1、2、4、7 节）
2. reference/notes/多智能体协同平台-架构设计v6.md 第 3.4–3.7 节（两家差异是唯一依据）
3. platform/host/dialects/__init__.py 与 platform/host/dialects/kimi.py（dialect 的形状）
4. platform/host/acp.py（dialect 怎么被用：initialize／session_new／prompt／cancel／set_mode／parse_update／permission_options）
5. platform/runner/runner.py 的 HARNESSES
6. tests/probes/logs/qoder/ 与 tests/probes/logs/mcode/、mcode2/（M1 阶段的实测记录）

## 允许改动的文件

- platform/host/dialects/qoder.py（新建）
- platform/host/dialects/mcode.py（新建）
- platform/host/dialects/__init__.py（**只加** qoder／mcode 注册；既有条目一个都不许改）
- platform/runner/runner.py（**只加**：HARNESSES 加 qoder／mcode 条目；既有行为一个都不许改）
- tests/test_m9_dialects.py（新建）

## 要做什么

### 1. Qoder CN（platform/host/dialects/qoder.py）

- 二进制名按 `qoderclicn 找，**不要只找 `qodercn**；入口是**隐藏标志** `--acp。
- 配置目录 `~/.qoder-cn，可用环境变量 `QODERCN_CONFIG_DIR 改。
- **桌面版登录不算命令行登录**：dialect 要能查登录状态，未登录时给出**明确提示**（不许笼统报"启动失败"）。
- 会话丢失（Invalid session identifier）走 handoff。
- 一轮内串行；取消后有 **3 秒宽限**再终止。
- 提问是 ACP 表单：标题 `Ask user 视为提问。
- **没有 plan 模式**：只读靠 ask ＋ 拒写（必须显式说明是补偿档，硬约束 38）。

### 2. MCode（platform/host/dialects/mcode.py）

- 权限由 **config option `permissionMode** 控制（**不是**会话模式）。
- 提问走 ACP 表单。
- 续跑优先 resume。
- 模式映射：ask→default、auto→auto、bypass→bypassPermissions。
- `mcode exec 只用于"不需要交互"的一次性只读阶段，且**必须配快照比对**。

### 3. 硬约束

- **握手通过不等于支持**（硬约束 37）：没实测的能力在 dialect 里不许默认成"支持"，
  没实测的字段**不给默认值**（照 `AcpDialect 基类的做法）。
- 每家一个 dialect，**不许把别家的假设套上去**（硬约束 39）。

### 4. tests/test_m9_dialects.py

用 unittest，零依赖。至少覆盖：

- `get_dialect("qoder")／`get_dialect("mcode") 都能取到；`dialect_names() 包含这两家且**仍包含 kimi**。
- Qoder：`initialize_params／`session_new_params／`prompt_params／`cancel_params／`set_mode_params
  的形状与 Kimi 的**不同处**有断言（不许两家一模一样）。
- Qoder：没有 plan 模式——请求 plan 时必须抛错或显式说明不支持，**不许静默当成别的模式**。
- Qoder：未登录时的错误信息里带"未登录"字样与下一步提示。
- Qoder：取消后的 3 秒宽限（用假进程或时间桩断言，不起真实进程）。
- MCode：`permissionMode 作为 config option 出现在 session/new 的参数里。
- MCode：模式映射三种都对；不认识的模式抛错。
- 两家：`parse_update 对构造的 update 返回的事件类型都在既有清单内。
- 两家：`permission_options 能从构造的权限请求里取出选项。
- 回归：`tests/test_acp.py 全过，Kimi 的行为没被弄坏。

## 报告里要写

- 四条前置命令的输出。
- `python3 tests/test_m9_dialects.py 的输出。
- 两家各自**实测过什么、没实测什么**；没实测的一律写"未验证"，不许写支持。
- 真实起一次 Qoder／MCode 进程的结果（跑没跑、握手到哪一步）；跑不了就如实写原因。
