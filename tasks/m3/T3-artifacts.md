# T3 产物提交与提交通道

## 目标

实现产物提交（临时区、校验、不可变存储、sha256 登记），把最小 JSON Schema 校验器抽成独立模块，并把 MCP 提交服务器泛化成可按阶段规格暴露工具——**同时保持 M1 行为一字不变**。

## 必读

1. reference/notes/M3-架构契约与分工.md 第 1、2、3、8 节
2. reference/notes/M2-架构契约与分工.md 第 3.4 节（脱敏口径）
3. platform/mcp/submit_server.py 现有实现：双时代握手、ttlMs 与 cacheScope、submit_review 工具、自带最小校验器
4. tests/probes/logs/ 下 M1 的实测记录（了解为什么这些行为不能改）

## 允许改动的文件

platform/runner/artifacts.py、platform/core/jsonschema.py、platform/mcp/submit_server.py、tests/test_m3_artifacts.py、tests/test_submit_server.py

## 验收

1. **M1 行为回归**（tests/test_submit_server.py）：旧式 initialize 加 tools/list 加 tools/call submit_review 的成功与校验失败两条路径；新式 server/discover 加 tools/list（必须带 ttlMs 与 cacheScope）；不给 spec 时只暴露 submit_review。
2. 给了 CAFE_MCP_STAGE_SPEC 时只暴露 spec 里的工具，submit_review 不再出现。
3. tools/call 参数不合规：回 JSON-RPC error，message 带具体字段错误，并且**不写任何文件**；合规：按 writes 落盘，json 规范化、file 与 text 原样。
4. core/jsonschema.validate：契约列出的每个关键字各测一例；未知关键字忽略且不报错；错误信息带字段路径。
5. ArtifactStore.collect：缺文件整体失败；绝对路径与含 .. 的路径拒绝；符号链接与硬链接拒绝；超过 max_bytes 拒绝；json 不合 schema 拒绝；成功时写不可变存储与 artifact.json，sha256 与字节数可复算。
6. 重复 collect 同一个 artifact_id 不得覆盖，抛 PlatformError（INTERNAL）。
7. **M2 的 tests/test_events.py 必须仍然全过。**

运行：python3 tests/test_submit_server.py；python3 tests/test_m3_artifacts.py；python3 tests/test_events.py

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
