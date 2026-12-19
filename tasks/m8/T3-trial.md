# T3 试跑

## 前置

T1、T2 已验收。开工前先跑这五条并把输出贴进报告：

    python3 tests/test_m8_export.py
    python3 tests/test_m8_import.py
    python3 tests/test_m4_wiring.py
    python3 tests/test_m4_failmatrix.py
    python3 tests/probes/runner_m4_spotcheck.py

## 必读

1. reference/notes/M8-架构契约与分工.md 全文（重点第 1、2、5、6 节）
2. platform/runner/runner.py 的 run_workflow 全文（重点 max_stages、data_dir、project、readonly 阶段的处理）
3. platform/runner/failmatrix.py（试跑失败要按它给分类与下一步）
4. platform/share/import_report.py（T2 的报告；试跑前要先看报告里有没有 rejected 角色）
5. platform/gitops.py 的 ensure_baseline（临时目录要自己建 git 基线）
6. platform/core/events.py 的 append

## 允许改动的文件

- platform/share/trial.py（新建）
- platform/cli.py（**只加** `doctor 子命令；其它一个都不许动）
- tests/test_m8_trial.py（新建）

## 要做什么

### 1. platform/share/trial.py

    def trial(pkg_dir, *, binding_path, profiles_dir, work_root=None, events=None) -> dict

- 在**临时目录**里跑一个只读阶段：`max_stages=1，且**只选 mode 为 readonly 的那个节点**。
  包里没有只读节点时，抛 PlatformError(PRECONDITION_FAILED) 并说明原因，**不许改成跑写阶段**。
- 临时目录结构：`work_root/<随机>/project（git 基线由 `gitops.ensure_baseline 建）与
  `work_root/<随机>/data（平台数据目录）。**不许碰对方的工作区**、不许写对方的 data_dir。
- 跑之前先调 T2 的 `build_report：报告里有 rejected 角色时**不许试跑**，抛 PRECONDITION_FAILED 并带上报告。
- 跑完落一条 `share.trial_finished（payload：pkg、workflow_id、ok、stage_id、artifact_ids、failure、next_step）。
- 失败时按 `failmatrix 给 `{"failure": 分类, "next_step": 下一步建议}，不许只说"失败了"。
- 返回 `{"ok": bool, "stage_id":…, "artifact_ids": […], "failure":…, "next_step":…,
  "work_root": str, "report": <T2 报告摘要>}。

### 2. platform/cli.py

只加：

    platform doctor --flow <包目录> --trial [--binding FILE] [--profiles DIR] [--json]

不带 `--trial 时只打印 T2 的体检报告文本（不跑任何东西）。

### 3. tests/test_m8_trial.py

用 unittest，零依赖。**试跑需要真实 Kimi 与额度**；没有额度时用例要能跳过（`unittest.skipUnless）
并在报告里写明跳过原因，**不许伪造通过**。至少覆盖：

- 用桩会话（不接真实 Kimi）跑通主干：临时目录被建出来、只跑只读阶段、落了 share.trial_finished、
  work_root 之外**没有任何文件被写**（对比运行前后仓库根目录的文件清单与 mtime）。
- 包里没有只读节点 → 抛 PRECONDITION_FAILED，且临时目录里没有产物。
- T2 报告里有 rejected 角色 → 抛 PRECONDITION_FAILED 且**没有起任何 harness 进程**。
- 失败分类：注入一次失败 → 返回里 failure 与 next_step 都非空。
- 试跑不碰对方工作区：对方项目目录的 git 状态前后一致（`git status --porcelain 为空）。
- 真实 Kimi 一轮（可跳过）：只读阶段 succeeded，artifact_ids 非空，产物 sha256 可重算。

## 报告里要写

- 五条前置命令的输出。
- `python3 tests/test_m8_trial.py 的输出（哪些跳过、为什么）。
- 真实试跑的结果：跑没跑、阶段结局、产物 id；跑不了就如实写"未跑"，不许伪造通过。
- 证明没有碰对方工作区（前后 `git status 对比）。
