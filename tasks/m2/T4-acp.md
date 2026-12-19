# T4 ACP 驱动、Kimi dialect、CLI 与 M2 自验

## 前置（主会话已验收，不必重做）

T1、T2、T3 已完成并通过验收，实现位置：

- platform/core/ids.py、platform/core/errors.py、platform/core/events.py
- platform/gitops.py
- platform/host/proc.py、platform/host/jsonrpc.py

导入约定（契约第 1 节第 9 条）：把 platform/ 放进 sys.path，然后 from core.events import EventStore, redact、from core.errors import PlatformError, ErrorCategory、import gitops、from host.proc import ProcHost、from host.jsonrpc import Peer。**禁止创建 platform/__init__.py**，标准库 platform 会被遮蔽。

Peer 的回调签名（主会话实测确认）：

- on_notification(method, params, frame)
- on_request(method, params, rid)：可以返回结果让 Peer 代回，也可以自己调 peer.respond(rid, result=..., error=...)
- 没人接管的反向请求，Peer 会回 -32601；回调抛异常，Peer 会回 -32603

Baseline 现在多一个字段 gitignore_missing（契约 6.3）。

## 必读

1. reference/notes/M2-架构契约与分工.md 第 1、2、3、4、7、8、9、10、11 节。特别注意：第 1 节第 9 条导入约定；第 3.3 节原始协议帧日志区 frames.jsonl 由你写；第 3.4 节脱敏新口径；第 6.3 节 Baseline 的 gitignore_missing。
2. tests/probes/acp-mcp-probe.mjs：Kimi Code 2.10.0 实测跑通的协议形状，dialect 照它写，不要改形状。
3. tests/probes/host_harness.py 与 tests/probes/host_spotcheck.py：主会话写的独立抽查，可以参考怎么写假 harness。
4. reference/notes/多智能体协同平台-架构设计v6.md 第 3.1 节（统一接口）、第 4 节（进程宿主）、第 8.1 节（事件）。

## 允许改动的文件

platform/host/acp.py、platform/host/dialects/__init__.py、platform/host/dialects/kimi.py、platform/cli.py、tests/test_acp.py、tests/m2_selfcheck.py

其余文件一律不许动。

## 要实现什么

1. AcpSession：按契约第 9.1 节。平台必须接管 session/request_permission、fs/read_text_file、fs/write_text_file；没接管的反向请求一律回 -32601，不能让对端挂住。M2 默认权限策略 deny_all。close 幂等且关闭后进程组已退出。
2. KimiDialect：按契约第 9.2 节，形状照 probe。set_mode 与 cancel 未实测，写 TODO。
3. frames.jsonl：AcpSession 把每一帧原始协议收发写进 data_dir/runs/<run_id>/attempts/<attempt_id>/frames.jsonl，写盘前用 core.events.redact 脱敏。
4. platform/cli.py：init-project、doctor、run-once 三个子命令。调用方式是 python3 platform/cli.py <子命令>，由 cli.py 自己把 platform/ 插进 sys.path。
5. tests/test_acp.py：用自己写的假 ACP harness 覆盖（不需要网络、不需要 Kimi）：
   - initialize、session/new、session/prompt 一轮，取回拼接后的文本，close 幂等且进程组已退出；
   - session/request_permission 默认 deny_all：回 outcome.cancelled，并落 permission.requested 与 permission.resolved 事件；
   - fs/read_text_file：cwd 之内可读，越界回 -32000；fs/write_text_file：一律回 -32000；
   - 没接管的反向请求回 -32601，对端不挂住；
   - 事件类型与顺序符合契约 3.5，seq 严格递增，TurnResult.event_refs 是本轮事件的 seq。
6. tests/m2_selfcheck.py：契约第 11 节的五步。

## 验收

1. python3 tests/test_acp.py 全过。
2. python3 tests/m2_selfcheck.py 的第 1、2、4、5 步必须过（不需要网络）。
3. 第 3 步用真实 Kimi 跑一轮。kimi 在 ~/.local/bin/kimi，PATH 里没有就显式加进去。若因额度或网络失败，把失败原因与错误分类写进报告，不要伪造通过。
4. 报告里必须给出这些一手证据：Kimi initialize 返回的 protocolVersion、agentCapabilities、authMethods；session/update 出现过哪些 sessionUpdate kind；session/prompt 的 stopReason。
5. 给出 tests/probes/logs/m2/selfcheck.json 的路径与关键字段。

## 通用约束（摘自契约第 1 节，完整版见契约）

1. 零依赖：只用 Python 3.13 标准库，禁止 pip install 与第三方 import。
2. 不操作网页，不联网（Kimi 本机调用除外）。
3. 不编造字段：不确定就写 TODO 并在报告里说明。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里。
5. 只创建或修改本任务书列出的文件。
6. 不做 git 提交或推送；git 操作只在自验用的临时目录里做。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。
