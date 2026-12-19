# T3 失败矩阵

## 前置

M3 已验收。开工前先跑 python3 tests/test_events.py 确认没坏。

## 必读

1. reference/notes/M4-架构契约与分工.md 全文（重点第 3 节第 11 条与第 7 节）
2. reference/notes/多智能体协同平台-架构设计v6.md 第 5.6 节的失败矩阵表
3. platform/core/errors.py 的 ErrorCategory 取值
4. platform/core/events.py 的 EventStore.transaction() 与 append 用法

## 允许改动的文件

platform/runner/failmatrix.py、tests/test_m4_failmatrix.py

## 要做什么

按契约第 7 节实现：

- FAILURE_MATRIX：契约里给了完整的一张表，照抄，键名不许改。每行含 action、retryable、event、terminal；重试类的行还要有 max_retries（retry_once 与 kill_retry 默认 1，cancel_retry 默认 1）。
- classify(category, detail) -> dict：把 PlatformError 的分类（ErrorCategory 的值）与上下文映射到表里的一行。**映射不到就归到 "unknown"**，这一行的动作是 stop、终态 failed、retryable False、事件 failure.classified，并且必须在返回里带 "unknown": True，**不允许吞掉**。
- describe(row) -> dict：给事件 payload 用的规范化字典（category、action、retryable、terminal、event、max_retries）。
- 约定：每一次分类都要落 failure.classified 事件；本任务只提供分类与描述，**不写事件**（落事件由 T5 接线时做），但要在 docstring 里写清楚。

规则：

- 不允许出现「卡住不动」：表里的每一行都必须有 terminal 或明确的等待态；terminal 为 None 的行必须写明下一步动作（重试或保持）。
- 终端态只允许 failed / blocked / waiting_human / None。

## 验收

1. python3 tests/test_m4_failmatrix.py 全过，测试至少覆盖：表里每一行都能被 describe、表里没有的分类落到 unknown 且带 unknown 标记、terminal 取值合法、每个失败类别都有事件类型。
2. M3 回归：tests/test_events.py 仍全过。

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
