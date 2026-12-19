# T5 接线与 M4 自验

> **2026-12-11 拆分说明**：本任务书一次要吞八件事、跨五个文件还要跑真实 Kimi，第一个子代理空转一小时零产出被停掉。现按文件所有权拆成四块依次做：
>
> - **T5a**（已派发）：第 1、2、4 节，只改 `platform/runner/runner.py`，另建 `tests/test_m4_wiring.py`。
> - **T5b**（已派发，与 T5a 并行）：第 6、7 节，改 `platform/runner/preflight.py`、`platform/profiles/kimi.json`、`examples/flow-packages/plan-review-fix/`、`examples/platform.toml`，另建 `tests/test_m4_preflight.py`。
> - **T5c**（串在 T5a 之后）：第 3、5 节，只改 `platform/runner/runner.py`。
> - **T5d**（串在 T5c 之后）：第 8 节，只建 `tests/m4_selfcheck.py` 与自验数据。
>
> 下面正文保持原样，作为四块共同的需求来源。

## 前置

T1、T2、T3、T4 已完成。开工前先跑这八条并把输出贴进报告：

    python3 tests/test_m4_snapshot.py
    python3 tests/test_m4_readonly.py
    python3 tests/test_m4_mustfix.py
    python3 tests/test_m4_failmatrix.py
    python3 tests/test_m4_outbox.py
    python3 tests/test_m3_flow.py
    python3 tests/test_m3_artifacts.py
    python3 tests/test_events.py

## 必读

1. reference/notes/M4-架构契约与分工.md 全文（重点第 3、9、10、11 节与第 17、18 条拍板）
2. reference/notes/M3-架构契约与分工.md 第 9、12 节（M3 的执行顺序、验收记录、M3 遗留项）
3. platform/runner/runner.py 全文（你要改的就是它）
4. platform/runner/preflight.py 全文（要加只读补偿档）
5. T1 落在 tests/probes/logs/m4/ 的模式锁探测证据
6. tasks/m4/T1-readonly.md 到 T4-outbox.md 四份任务书的「要做什么」

## 允许改动的文件

platform/runner/runner.py、platform/runner/preflight.py、platform/profiles/kimi.json、platform/cli.py（只加不改已有子命令）、examples/flow-packages/plan-review-fix/（整包）、examples/platform.toml、tests/m4_selfcheck.py、tests/probes/logs/m4/（自验数据）

## 要做什么

### 1. run 记录先建（修 M3 遗留）

现在工头是先做 git 基线、再解析工作流、最后才建 run，导致基线被拒或包校验不过时**一个事件都不留**。改成：

- 先做一次**最小解析**拿 workflow_hash；拿不到就用 `sha256:unknown` 占位并落一条事件写明。
- 建 run（created）→ 置 initialized。
- 再做 git 基线、完整解析、绑定、体检。任何一步失败都落 `run.rejected`（或 `preflight.blocked`），并按失败矩阵置终态。

### 2. 只读三层接线

- 每个阶段开始前 `take_snapshot`（plan 与 readonly 阶段必做），落 `readonly.snapshot.taken`，payload 带 level 与 digest_skipped。
- 起会话时把 `readonly_policy` 或 `edit_policy` 传给 AcpSession 的 `permission_policy`（**换掉 M3 的子串匹配策略**）。被拒的请求落 `permission.denied`。
- 尝试模式锁：`mode_lock(session, mode_id)`，结果落 `readonly.mode_lock`。**mode_id 必须显式映射**（契约第 19 条）：`plan` → `plan`，`readonly` → `plan`，`edit` → `default`；`auto` 与 `yolo` 永不启用。**不许把 node.mode 直接当 modeId 发出去。**
- **模式锁不得牺牲产物交付**（契约第 20 条）：Kimi 的 `plan` 模式说明是「Read-only planning; no tool execution」，锁上去之后平台的 `submit_artifact` 可能调不了。规则：只读阶段先试模式锁，再验提交工具是否仍可调用；锁上后提交工具调不了就退回补偿档（不锁模式，靠权限拒写 + 快照比对），并落 `readonly.mode_lock` 事件写明「模式锁可用但与产物交付冲突，未启用」。自验第 2 步必须同时断言「写请求被拒」与「产物成功提交」。
- 阶段结束后 `diff_snapshots`，落 `readonly.snapshot.compared`；plan 或 readonly 阶段有差异 → 落 `readonly.violation`，stage 置 failed，**不自动还原**。

### 3. mustFix 门禁接线

评审阶段产物进 `parse_review`（落 `mustfix.parsed`，补了编号就落 `mustfix.ids_generated`）；修复阶段产物进 `check_responses`（落 `mustfix.responded`）；验证阶段产物进 `check_verdicts`（落 `mustfix.verified`）；`gate` 通过落 `mustfix.gate.passed`，不通过落 `mustfix.gate.blocked` 并把 stage 置 failed。

### 4. 失败矩阵接线

所有失败都过 `failmatrix.classify`，落 `failure.classified`，并按表里的 terminal 置终态。不允许出现既不成功也不失败的中间态。

**注意**：落事件时直接用 `classify()` 的返回值拼 payload。`describe()` 正在补「保留 unknown 标记」这一处（T3 修正中，主会话已抓到过一次丢失）。无论用哪个，**未归类的失败在事件 payload 里都必须带 `unknown: true`**，不许吞掉。

### 5. outbox 接线

每个阶段成功后往 outbox 记一条 `contribute` 与一条 `artifact`（内容带幂等线索）；run 收尾时 `flush` 一次。`sync_unknown` 必须留痕，不许吞。

**补一条（主会话在 T4 验收时发现）**：连续两次都超时的操作现在会停在 `pending` 等下一次 flush。契约只给了 429 的次数上限，没给超时重发的总上限。接线时要么给个上限（建议 3 次），要么在重试若干次后转 `sync_unknown`，并在事件里写明。

### 6. 体检的只读补偿档

按契约第 17 条改 `platform/runner/preflight.py`：readonly 需求先判原生档，不满足再判补偿档（档案里 `readonly_compensation` 为真），补偿档记 warning 级降级并落 `preflight.downgraded`，两档都不满足才 blocked。

同时按 T1 的探测证据更新 `platform/profiles/kimi.json`：`capability_status.readonly` 与 `readonly_compensation` 的取值必须能指到证据文件；**没有证据就写 unverified，不许先写支持**。

### 7. 新示例包 examples/flow-packages/plan-review-fix/

目录约定跟 plan-then-review 一致。四个 agent_stage 节点：

- n_plan（角色 writer，输出 plan.md）
- n_review（角色 reviewer，mode readonly，must_fix 为真，输出 review.json 带 schema，mustFix 列表）
- n_fix（角色 fixer，mode edit，responds_to n_review.review，输出 fix-report.json）
- n_verify（角色 verifier，mode readonly，verifies n_review.review 与 n_fix.report，带 gate）

最后用 `python3 platform/flowpkg.py manifest` 生成清单并 validate 通过。`examples/platform.toml` 要补上 fixer 与 verifier 两个角色的绑定（都绑 kimi）。

### 8. tests/m4_selfcheck.py

按契约第 11 节的五步写，全过退出码 0，否则 1，报告写 tests/probes/logs/m4/selfcheck.json。第 2、3 步要真实 Kimi；失败要写明原因与错误分类，**不要伪造通过**。

## 验收

1. python3 tests/m4_selfcheck.py 五步全过。
2. M3 与 M4 的全部单元测试仍全过；tests/m2_selfcheck.py --skip-kimi 仍全过。
3. 报告里给出一手证据：只读阶段被拒的权限请求、快照比对的结论、mustFix 门禁的判定、outbox 的状态、模式锁的结论与证据文件路径。

## 通用约束（完整版见 M4 契约第 1 节）

1. 零依赖：只用 Python 3.13 标准库。
2. 不操作网页；需要联网时用 HTTPS_PROXY=http://127.0.0.1:7890。
3. 不编造字段、版本号或数字。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里。
5. 只创建或修改本任务书列出的文件。
6. 不做 git 提交或推送。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。
8. 导入约定：把 platform/ 放进 sys.path。**禁止创建 platform/__init__.py**。
9. 不得破坏已验收模块的行为。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。
