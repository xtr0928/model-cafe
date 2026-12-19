# T1 工头骨架：工作流解析与三层状态机

## 目标

实现工作流解析（只认 M1 的 flow.json）与三层状态机（Run、Stage、Attempt），并给 EventStore 加一个同事务写入的入口。

## 必读

1. reference/notes/M3-架构契约与分工.md 第 1、2、3、4、5 节
2. reference/notes/M2-架构契约与分工.md 第 3 节（事件契约）与第 15 节（验收记录）
3. platform/flowpkg.py：十项校验器与 workflow_hash 的用法，直接复用，不要自己重算哈希
4. examples/flow-packages/review-then-fix/flow.json：真实包样例
5. examples/flow-packages/broken-sample/：故意写错的包，校验器要能拦下

## 允许改动的文件

platform/runner/__init__.py、platform/runner/flow.py、platform/runner/state.py、platform/core/events.py（**只加 transaction 与 _Tx，不改任何已有行为**）、tests/test_m3_flow.py、tests/test_m3_state.py

## 验收

1. load_flow 对 review-then-fix 包：解析出 6 个节点；拓扑序正确（n_plan 在 n_discuss 之前，n_verify 在 n_fix 之后）；workflow_hash 与 flowpkg.workflow_hash 的结果一致；roles 齐全。
2. load_flow 对 broken-sample 包必须抛 PlatformError（PRECONDITION_FAILED），details 里带校验结论。
3. unsupported_nodes 能挑出 discussion_pool 与 human 节点。
4. StateStore：run、stage、attempt 的创建与合法迁移都成功；非法迁移抛 PlatformError（PRECONDITION_FAILED）。
5. 同事务：人为让事务里的 append 抛错时，投影表不许被改动（必须回滚）。
6. 状态与事件一致：连续迁移若干次后，事件里的 to 序列与投影表当前状态对得上。
7. 重复 create 同一个 id 必须抛错，不许静默覆盖。
8. **M2 的 tests/test_events.py 19 项必须仍然全过。**

运行：python3 tests/test_m3_flow.py；python3 tests/test_m3_state.py；python3 tests/test_events.py

## 通用约束（摘自 M3 契约第 1 节，完整版见契约）

1. 零依赖：只用 Python 3.13 标准库，禁止 pip install 与第三方 import。
2. 不操作网页，不联网（真实 Kimi 本机调用除外）。
3. 不编造字段：不确定就写 TODO 并在报告里说明。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里；写盘前脱敏。
5. 只创建或修改本任务书列出的文件。
6. 不做 git 提交或推送；git 操作只在临时目录里做。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。
8. 导入约定：把 platform/ 放进 sys.path，用 core.events、core.errors、gitops、host.proc、host.jsonrpc、host.acp、runner.flow 这样导入。禁止创建 platform/__init__.py。
9. 不得破坏已验收模块的行为。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。
