# T3 进程宿主与 JSON-RPC

## 目标

实现进程宿主（启动、并发读、四类超时、取消与进程组终止、退出记录）和 JSON-RPC 对端（请求、通知、反向请求、错误归类）。

## 必读

- reference/notes/M2-架构契约与分工.md 第 1、2、7、8 节
- reference/notes/多智能体协同平台-架构设计v6.md 第 4 节（进程宿主）

## 允许改动的文件

platform/host/__init__.py、platform/host/proc.py、platform/host/jsonrpc.py、tests/test_proc.py

## 要实现什么

严格按契约第 7、8 节的签名实现。宿主用 subprocess.Popen 加 start_new_session=True，终止时对进程组发信号。stdout 与 stderr 各一个读线程。

## 验收（tests/test_proc.py，unittest）

测试用的假 harness 用 sys.executable 加 -c 加 argv 数组启动，不要拼 shell。至少覆盖：

1. 启动、send、收到帧；子进程狂写 20000 行 stderr 的同时仍能正常回帧（验证并发读不假死）。
2. stdout 上的非 JSON 行进 protocol_errors，不进 frames。
3. 超过 max_frame_bytes 的帧算协议错误。
4. terminate：整个进程组（含子进程）被终止，返回 ProcExit，reason 为 terminated 或 killed；close 幂等，第二次调用不抛。
5. 进程自己退出后，frames 里有哨兵，wait_exit 返回退出码。
6. Peer：正常请求返回 result；响应带 error 时抛 PlatformError 且 details 里有 code；超时抛 TIMEOUT；进程退出后抛 PROCESS_LOST；反向请求交给 on_request；on_request 抛异常时对端收到 code 为 -32603 的 error。

运行：python3 tests/test_proc.py

## 通用约束（摘自契约第 1 节，完整版见契约）

1. 零依赖：只用 Python 3.13 标准库，禁止 pip install 与第三方 import。
2. 不操作网页，不联网。
3. 不编造字段：不确定就写 TODO 并在报告里说明。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里。
5. 只创建或修改本任务书列出的文件。
6. 不做 git 提交或推送；git 操作只在临时目录里做。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。
