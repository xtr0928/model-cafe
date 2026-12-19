# T2 mustFix 闭环

## 前置

M3 已验收。开工前先跑 python3 tests/test_m3_artifacts.py 与 python3 tests/test_events.py 确认没坏。

## 必读

1. reference/notes/M4-架构契约与分工.md 全文（重点第 3 节第 9、10 条与第 6 节）
2. reference/notes/多智能体协同平台-架构设计v6.md 第 5.4 节第 2 条
3. examples/flow-packages/review-then-fix/schemas/mustfix-review.v1.json 与 mustfix-fix-report.v1.json（现有 schema 的形状）

## 允许改动的文件

platform/runner/mustfix.py、tests/test_m4_mustfix.py

## 要做什么

按契约第 6 节的签名实现四个函数：

- parse_review(payload, *, stage_id)：从评审产物里取 mustFix 数组。每条要有 id、location、problem、requirement。缺 id 的条目由平台生成 MF-<stage_id 末 6 位>-<n>（n 从 1 开始，按出现顺序），并放进 generated。返回 {"items": [...], "generated": [...], "errors": [...]}。
  **评审没给任何 mustFix 条目（空数组或没有 mustFix 字段）时，errors 里必须有一条明确的错误**，不允许「没问题」这种无 id 结论通过。
- check_responses(review_items, responses)：修复阶段的逐条回应。回应形状 {id, status: fixed|rejected, reason, evidence}。status 为 rejected 时 reason 与 evidence 必须都在，缺一个就记成错误。返回 {"ok": bool, "unanswered": [...], "invalid": [...], "errors": [...]}。
- check_verdicts(review_items, verdicts)：验证阶段逐条判定 {id, verdict: closed|open}。返回 {"ok": bool, "open": [...], "missing": [...], "errors": [...]}。
- gate(review_items, responses, verdicts)：汇总上面两个，返回 {"ok": bool, "open": [...], "unanswered": [...], "reason": str}。**存在未回应或 open 的 id 时 ok 必须为 False**。

规则：

- id 必须在整个评审产物里唯一，重复算错误。
- 回应里出现评审里没有的 id，算错误。
- 一切错误信息要带 id，方便定位。

## 验收

1. python3 tests/test_m4_mustfix.py 全过，测试至少覆盖：正常闭环、缺 id 生成、重复 id、rejected 缺 evidence、漏回应一条、验证判 open、空 mustFix 被拒。
2. M3 回归：tests/test_m3_artifacts.py 与 tests/test_events.py 仍全过。

## 通用约束（完整版见 M4 契约第 1 节）

1. 零依赖：只用 Python 3.13 标准库，禁止 pip install 与第三方 import。
2. 不操作网页（不要打开浏览器）；需要联网时用 HTTPS_PROXY=http://127.0.0.1:7890。
3. 不编造字段、版本号或数字；不确定就写 TODO 并在报告里说明。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里。
5. **只创建或修改本任务书「允许改动的文件」一栏列出的文件**。尤其不许碰 platform/runner/runner.py 与 platform/cli.py——接线由 T5 做。
6. 不做 git 提交或推送；git 操作只在临时目录里做。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。
8. 导入约定：把 platform/ 放进 sys.path，用 core.events、core.errors、gitops、runner.snapshot 这样导入。**禁止创建 platform/__init__.py**（会遮蔽标准库 platform）。
9. 不得破坏已验收模块的行为。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。报告里不得出现任何密钥值。
