# T4 工头接线、platform run 与 M3 自验

## 前置

T1、T2、T3 已完成并通过主会话验收。开工前先跑这四条并把输出贴进报告：

    python3 tests/test_m3_flow.py
    python3 tests/test_m3_state.py
    python3 tests/test_m3_preflight.py
    python3 tests/test_m3_artifacts.py

## 必读

1. reference/notes/M3-架构契约与分工.md 全文（重点第 9、10 节）
2. reference/notes/M2-架构契约与分工.md 第 9、10 节（AcpSession 与 CLI 的既有约定）
3. platform/host/acp.py 的实际签名（AcpSession 的构造参数、start、prompt、close、mcp_servers 的形状）
4. platform/cli.py 现有的三个子命令（只加 run，不改它们）

## 验收前必知的四条补充口径（2026-12-11 主会话补）

1. **Stage 必须先置 gating 再置 succeeded**。迁移表不允许 running 直接到 succeeded；gating 就是本阶段产物校验那一步。详见契约第 5 节口径补记与第 9 节第 6 步。
2. **事务纪律**：StateStore 的每个方法自己开事务。不得在 `EventStore.transaction()` 块里再调 StateStore 的任何方法，也不得在事务块里调 `EventStore.append`（嵌套会直接报 SQLite 错误）。要在一个事务里同时写投影与事件，只能用 `tx.execute` 与 `tx.append`。
3. **提交服务器在阶段规格模式下必须给 `CAFE_MCP_OUT_DIR`**。给了 `CAFE_MCP_STAGE_SPEC` 却没给落盘目录时，服务器会启动失败并以退出码 2 结束（这是 T3 验收时抓到并修正的缺陷 E11）。工头起服务器时这两个环境变量必须成对给。
4. **契约第 12 节已写 T1／T2／T3 的验收记录**，接线前先读一遍，尤其是 T1 的状态机口径与 T3 的产物不可变规则。

## 允许改动的文件

platform/runner/runner.py、platform/cli.py（**只加 run 子命令**）、examples/flow-packages/plan-then-review/（整包）、examples/platform.toml（新建，示例绑定）、tests/m3_selfcheck.py

## 示例包要求

examples/flow-packages/plan-then-review/ 要跟 review-then-fix 的目录约定一致：flow.json、meta.json、README.md、prompts/、schemas/、MANIFEST.sha256.json。

- flow.json 用 format 为 cafe.flow、format_version 为 1.0.0。
- 两个 agent_stage 节点：n_plan（角色 writer，输出 plan.md，类型 file）与 n_review（角色 reviewer，输入 from n_plan.plan，输出 review.json，类型 json 且带 schema）。
- **角色 needs 只用 prompt 与 forms**，不要写 readonly、edit、plan——那些能力我们没实测过，写了会被体检拦下。
- 节点 mode 可以照 v6 的形状写 plan 与 readonly，但**必须在 README 里写明：M3 不强制只读，只读强制是 M4 的事**。
- schemas/ 下的 schema 用 draft-07，并显式带 $schema。
- 最后用 python3 platform/flowpkg.py manifest 生成 MANIFEST.sha256.json，并 validate 通过。

## 示例绑定 examples/platform.toml

自验要用一份本机绑定。新建 `examples/platform.toml`，形状照契约第 6 节：schema = 1、[defaults]、[bind.writer] 与 [bind.reviewer] 都绑 kimi（provider 写 moonshot，model 写 kimi-k2）、[env.kimi] 写 KIMI_DATA_DIR。

**只写环境变量名，绝不写任何密钥值**；这份文件会被提交进仓库。

## 验收

1. python3 tests/m3_selfcheck.py 的第 1、4 步必须过（不需要网络）。
2. 第 2、3 步用真实 Kimi 跑通：两个阶段都 succeeded，产物带 artifact_id、sha256、bytes，且产物确实来自 tools/call。kimi 在 ~/.local/bin/kimi，PATH 里没有就显式加进去。若因额度或网络失败，写明原因与错误分类，不要伪造通过。
3. 第 5 步的断言必须成立。
4. 因为你改了 platform/cli.py，必须重跑 tests/test_acp.py 与 M2 自验的第 1、2、4、5 步，确认没被弄坏。
5. 报告里给出一手证据：两个阶段的 artifact_id 与 sha256、result.json 的关键字段、frames.jsonl 里 tools/call 的存在、事件类型清单、run.json 的关键字段、tests/probes/logs/m3/selfcheck.json 的路径。

运行：python3 tests/m3_selfcheck.py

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
