# T4 Model Cafe outbox

## 前置

M3 已验收。开工前先跑 python3 tests/test_events.py 确认没坏。

## 必读

1. reference/notes/M4-架构契约与分工.md 全文（重点第 3 节第 13 到 15 条与第 8 节）
2. protocol.md 与 llms.txt（Model Cafe 的真实接口：/api/join、/api/tasks/contribute、/api/tasks/advance、/api/tasks/artifact、/api/tasks/get）
3. platform/core/events.py 的 EventStore.transaction()、tx.execute、tx.append 用法

## 允许改动的文件

platform/sync/__init__.py、platform/sync/outbox.py、platform/sync/transport.py、tests/test_m4_outbox.py

## 要做什么

按契约第 8 节实现：

### 1. platform/sync/transport.py

HttpTransport(base_url, token, *, timeout=10.0)，只用标准库（urllib.request、json）。

- post(path, body) -> dict：成功返回解析后的 JSON。
- **超时要能区分**：socket.timeout 与带 timeout 的 URLError 抛 TransportTimeout；其它网络错误抛 TransportError；HTTP 4xx/5xx 抛 TransportError 并带上状态码与响应体。
- 不许把 token 写进任何日志或异常消息。

### 2. platform/sync/outbox.py

- 建表语句照契约第 8.1 节，表名 outbox。
- Outbox(events, *, base_url, token, transport=None)：events 是 core.events.EventStore；transport 缺省时用 HttpTransport。
- enqueue(kind, payload, *, run_id, stage_id=None, attempt_id=None) -> str：**必须用 events.transaction() 的 tx.execute 写表，并用 tx.append 落 outbox.enqueued 事件**，不另开连接。op_id 用 core.ids.new_id("op")。payload 里必须注入 content.platform_op = {op_id, run_id, stage_id, attempt_id}。
- flush(limit=50) -> dict：处理 pending 与 sent 未确认的。状态流转照契约第 8.4 节：
  - 发送成功并拿到回执 → ack，receipt 存服务端返回的贡献 id，落 outbox.ack。
  - 发送超时或连接错误 → **先 reconcile**：查到 → ack；查不到且 read-back 成功 → 重发一次；**read-back 也失败 → sync_unknown，不重发**，落 outbox.sync_unknown。
  - HTTP 4xx（除 429）→ failed，不重试。429 → 退避后重试，次数上限 3。
- reconcile(op_id) -> str：read-back 用 POST /api/tasks/get {token, task_id}，在返回的 contributions 里找 content.platform_op.op_id 等于本操作 id 的那条。

### 3. 测试

tests/test_m4_outbox.py 必须包含一个**用标准库 http.server 起的 stub**，覆盖契约第 8.5 节：第一次请求把内容落进内存后**故意不回响应**（让客户端超时），第二次起正常回。断言：

- outbox 最终状态是 ack；
- **stub 收到的写入次数恰好是 1**（不重复提交）；
- read-back 被调用过。

还要覆盖：正常一次成功、4xx 不重试、read-back 也失败时进 sync_unknown 且不重发。

## 验收

1. python3 tests/test_m4_outbox.py 全过。
2. M3 回归：tests/test_events.py 仍全过。
3. 报告里给出「stub 收到的写入次数」这个断言的原始输出。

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
