# T2 本机绑定与体检

## 目标

实现本机绑定（platform.toml，标准库 tomllib）与体检（把工作流的能力要求与能力档案逐条比对）。

## 必读

1. reference/notes/M3-架构契约与分工.md 第 1、2、3、6、7 节
2. reference/notes/多智能体协同平台-架构设计v6.md 第 3.2 节（能力档案）、第 5.2 节（本机绑定）、第 11.2 节（体检规则）

## 允许改动的文件

platform/runner/binding.py、platform/runner/preflight.py、platform/profiles/kimi.json、tests/test_m3_preflight.py

## 硬性要求

platform/profiles/kimi.json 的内容**照 M3 契约第 7 节原样抄**，不许自行增加能力，也不许把 unverified 改成 contract_tested。档案只写我们实测过的东西。

## 验收

1. load_binding 能读契约第 6 节那种 platform.toml；缺角色抛 PlatformError（PRECONDITION_FAILED）；文件不存在抛同样的错。
2. resolve_role 返回正确的 RoleBinding。
3. 角色 needs 只有 prompt 与 forms、绑定 kimi 时，preflight 返回 ok。
4. needs 里有 readonly：默认 blocked；allow_unverified 为真时 ok，且 downgrades 列出这一项。
5. needs 里有 edit 或 plan：blocked。
6. 绑定的 harness 没有档案文件：blocked，理由写清楚。
7. 档案 min_version 高于本机版本：blocked。这条用临时目录里的假档案测，不要去改真实的 kimi。
8. 报告里每个 Check 都有 name、ok、level、detail 四项。

运行：python3 tests/test_m3_preflight.py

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
