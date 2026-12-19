# T4 能力档案与实测矩阵

## 前置

T1、T2、T3 已验收。开工前先跑这五条并把输出贴进报告：

    python3 tests/test_m9_zcode.py
    python3 tests/test_m9_dialects.py
    python3 tests/test_m9_dsh.py
    python3 tests/test_m3_preflight.py
    python3 tests/probes/preflight_tier_spotcheck.py

## 必读

1. reference/notes/M9-架构契约与分工.md 全文（重点第 1、2、6、7 节）
2. platform/profiles/kimi.json（档案形状的基准）
3. platform/runner/preflight.py 的 load_profile、_check_profile、_check_need、_readonly_tier（体检怎么读档案）
4. platform/providers/profiles.py 与 platform/providers/gates.py（M7 的四道闸）
5. tests/probes/logs/ 下四家的实测记录目录

## 允许改动的文件

- platform/profiles/zcode.json、qoder.json、mcode.json、dsh.json（新建）
- reference/notes/M9-能力矩阵.md（新建）
- platform/host/dialects/claude.py、platform/host/dialects/codex.py（**空骨架**）
- tests/test_m9_matrix.py（新建）

**不许改 platform/profiles/kimi.json。**

## 要做什么

### 1. 四家档案

每家一份 `platform/profiles/<harness>.json，字段沿用 Kimi 档案的形状。

- **能力项一律按实测填**（硬约束 37）：没实测的写 `"unverified"，**不许写 true**。
- `capability_evidence 里每一项都要有**真实存在的证据文件路径**；没有证据就留空数组。
- `native_readonly：只有实测确认有原生只读模式才写 true。
- `readonly_compensation：按 M4 的口径，补偿档要写明 supported／status／evidence／note。
- DSH 档案必须写明 `"一次性阶段，无流式会话与 resume"。
- **不许出现任何密钥值**；`api_key_env 只写变量名。

### 2. reference/notes/M9-能力矩阵.md

一张表：每家 × 每项能力。能力项至少包含：
原生只读／模式锁／提问通道／计划通道／续跑／工具调用／流式／上下文参数／最小端到端／MCP 提交。

- 值只能是 **实测通过／实测不通过／未验证** 三种，**不许有第四种**。
- 每一格都要写**证据文件路径**；没有证据就是"未验证"。
- Claude Code 与 Codex 两行写"未实测，不支持"。

### 3. Claude／Codex 空骨架

`platform/host/dialects/claude.py 与 `codex.py：能导入、继承 `AcpDialect、**什么都不声明**
（所有方法保持基类的 NotImplementedError）。**不许在 `dialects/__init__.py 里注册它们**
（不许让它们看起来可用）。

### 4. tests/test_m9_matrix.py

用 unittest，零依赖。至少覆盖：

- 四家档案都能被 `preflight.load_profile 读出来，且**没有**任何能力项在没证据时写成通过。
- 每份档案的 `capability_evidence 里列出的路径**都真实存在**（这是防伪造的关键断言）。
- 矩阵文档：解析表格，断言每一格的值都在三种取值之内，且每一格都有证据路径。
- 矩阵里标"未验证"的能力，体检必须当作不可用：造一个需要该能力的角色绑到那家 → 体检 blocked
  或显式降级，**不许静默放行**。
- Claude／Codex：`get_dialect("claude") 必须抛 KeyError（不许被注册）；两个骨架模块能导入。
- 档案里扫不出密钥样式的串；`api_key_env 只有变量名。
- 回归：`tests/test_m3_preflight.py 与 `tests/probes/preflight_tier_spotcheck.py 全过
  （Kimi 档案没被动过）。

## 报告里要写

- 五条前置命令的输出。
- `python3 tests/test_m9_matrix.py 的输出。
- 矩阵表全文（贴进报告）。
- 明确写：哪些格是"未验证"，原因是什么（额度／登录／密钥／没测）。
  **不许把没测的写成通过。**
