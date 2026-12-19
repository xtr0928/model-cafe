# Model Cafe 代码 Wiki

> 本 Wiki 由 `tools/wiki_gen.py` 基于仓库源码自动生成，覆盖每个代码文件中的类、继承关系、函数、方法、嵌套函数、参数、返回类型与作用说明。

生成时间：2026-12-19T13:39:45+08:00

## 统计

| 指标 | 数量 |
|---|---|
| 仓库纳入统计文件 | 641 |
| 代码文件（Python/JS/Shell/HTML/CSS/mc） | 263 |
| Python 文件 | 202 |
| JavaScript 文件 | 37 |
| HTML/CSS 文件 | 21 |
| Shell 脚本 | 3 |
| 非代码文件（文档/配置/夹具/日志） | 378 |
| 类（含嵌套类） | 375 |
| 函数/方法（含嵌套函数） | 3931 |
| 带 docstring 的函数/方法 | 975 |

## 快速导航

- [架构与核心执行链](architecture.md)
- [全仓库文件索引](files-index.md)
- [函数与方法总索引](function-index.md)
- [类与继承关系](classes.md)
- [非代码文件目录](non-code-files.md)
- [维护/重新生成](#重新生成)

## 阅读指南

每个代码文件页包含：

1. **文件概述**：路径、语言、行数、模块 docstring；
2. **依赖导入**与**模块常量**；
3. **类与继承**：定义位置、直接基类、解析到的项目内基类、装饰器、类属性、方法列表；
4. **函数与方法**：
   - 定义签名（`def`/`async def`、参数注解、默认值、返回注解）；
   - 种类与所属类（含基类，以及是否覆盖基类方法）；
   - 参数表（名称/类型/默认值/位置或关键字种类/是否必填/说明）；
   - 输出类型（源码标注 + AST 静态推断 + docstring 返回值说明）；
   - 作用（优先 docstring 首行，否则按命名与调用/返回自动概述）；
   - 主要调用、可能抛出的异常、docstring 原文。

> 说明：Python 的函数/类由 AST 精确提取；JavaScript 使用静态正则提取函数声明与箭头函数，返回类型标注为“动态（JS）”，并给出代码中的 return 片段；非代码文件没有函数，统一收录在 [非代码文件目录](non-code-files.md)。

## 按包导航

### (根目录脚本与入口)

- [`deploy/start.sh`](files/deploy/start.sh.md) — 代码文件
- [`deploy/status.sh`](files/deploy/status.sh.md) — 代码文件
- [`deploy/stop.sh`](files/deploy/stop.sh.md) — 代码文件
- [`docs/architecture-explained.html`](files/docs/architecture-explained.html.md) — HTML 页面：标题 Model Cafe v2 · 给程序小白的架构说明书；元素 id 22 个；外链脚本 0 个。
- [`docs/architecture-v2.html`](files/docs/architecture-v2.html.md) — HTML 页面：标题 Model Cafe v2 · 多 Agent 推理协作架构；元素 id 17 个；外链脚本 0 个。
- [`mc`](files/mc.md) — mc —— Model Cafe 本地多 agent 推理协作 CLI（零第三方依赖）。
- [`server.py`](files/server.py.md) — Model Cafe 服务端主程序。
- [`tools/wiki_gen.py`](files/tools/wiki_gen.py.md) — Model Cafe 代码 Wiki 生成器（零第三方依赖）。
- [`wc_bus.py`](files/wc_bus.py.md) — wc_bus.py —— 房间消息总线（批量推送）
- [`web/index.html`](files/web/index.html.md) — HTML 页面：标题 Model Cafe · 多 Agent 推理协作室；元素 id 49 个；外链脚本 0 个。
- [`workbench.py`](files/workbench.py.md) — Model Cafe · Workbench 一键启动器（默认端口 61903）。
- [`workflow.py`](files/workflow.py.md) — Model Cafe · 数学建模协作工作流定义。

### examples

- [`examples/demo_swarm.py`](files/examples/demo_swarm.py.md) — Model Cafe 端到端演示：3 个模拟本地 agent 走完整数学建模工作流。

### platform/assistant

- [`platform/assistant/__init__.py`](files/platform/assistant/__init__.py.md) — 平台助手（M6）。
- [`platform/assistant/guidance.py`](files/platform/assistant/guidance.py.md) — 助手转达的人类指导（M6 契约第 5 节、T3）。
- [`platform/assistant/prompt.py`](files/platform/assistant/prompt.py.md) — 平台助手的系统提示（M6 契约第 6 节、T4）。
- [`platform/assistant/propose.py`](files/platform/assistant/propose.py.md) — 助手的提议通道（M6 契约第 4 节）。
- [`platform/assistant/queries.py`](files/platform/assistant/queries.py.md) — 平台助手的只读查询工具（M6 契约第 3 节）。
- [`platform/assistant/session.py`](files/platform/assistant/session.py.md) — 平台助手的独立会话（M6 契约第 6 节、T4）。

### platform

- [`platform/cli.py`](files/platform/cli.py.md) — Model Cafe 平台命令行（M2 契约第 10 节）。
- [`platform/flowpkg.py`](files/platform/flowpkg.py.md) — flowpkg —— 工作流导出包：格式、sha256 清单与十项校验器（只用标准库，零依赖）。
- [`platform/gitops.py`](files/platform/gitops.py.md) — 项目初始化与版本基线。
- [`platform/maintenance.py`](files/platform/maintenance.py.md) — Workbench 维护工具：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。

### platform/control

- [`platform/control/__init__.py`](files/platform/control/__init__.py.md) — control：控制面（Command API、审批、控制面服务）。
- [`platform/control/approvals.py`](files/platform/control/approvals.py.md) — 人工审批（M5 契约第 5、9、13.2、13.8 节）。
- [`platform/control/commands.py`](files/platform/control/commands.py.md) — 命令核心：规范化哈希、风险分类、命令状态机与 CommandStore（M5 契约第 3、4、9、13 节）。
- [`platform/control/executors.py`](files/platform/control/executors.py.md) — 执行器：把一条命令真的做掉（M5 契约第 7 节、13.10 与 13.13 节）。
- [`platform/control/revision.py`](files/platform/control/revision.py.md) — 目标 revision 读取器（M5 契约第 6 节与第 13.3 节）。
- [`platform/control/service.py`](files/platform/control/service.py.md) — 控制面服务：Command API 的核心与零依赖 HTTP 薄壳（M5 契约第 8 节）。

### platform/core

- [`platform/core/__init__.py`](files/platform/core/__init__.py.md) — 平台核心包：事件中心、错误分类与 ID 生成（契约第 3、4、5 节）。
- [`platform/core/errors.py`](files/platform/core/errors.py.md) — 平台错误分类（契约第 4 节）。
- [`platform/core/events.py`](files/platform/core/events.py.md) — 事件中心：平台的事实源（契约第 3 节）。
- [`platform/core/ids.py`](files/platform/core/ids.py.md) — 平台 ID 生成（契约第 5 节）。
- [`platform/core/jsonschema.py`](files/platform/core/jsonschema.py.md) — 最小 JSON Schema 校验器（契约第 8.3 节）。
- [`platform/core/secrets.py`](files/platform/core/secrets.py.md) — 本机密钥读取（只在内存里注入子进程环境，绝不写文档／日志／命令行参数）。

### platform/host

- [`platform/host/__init__.py`](files/platform/host/__init__.py.md) — 进程宿主与 JSON-RPC 对端（M2 T3）。
- [`platform/host/acp.py`](files/platform/host/acp.py.md) — ACP 驱动：会话、事件落盘、原始帧日志区（契约第 9.1 节）。
- [`platform/host/dialects/__init__.py`](files/platform/host/dialects/__init__.py.md) — ACP dialect 注册表（契约第 9.2 节）。
- [`platform/host/dialects/claude.py`](files/platform/host/dialects/claude.py.md) — Claude Code 的 dialect 空骨架（M9-T4）。
- [`platform/host/dialects/codex.py`](files/platform/host/dialects/codex.py.md) — Codex 的 dialect 空骨架（M9-T4）。
- [`platform/host/dialects/kimi.py`](files/platform/host/dialects/kimi.py.md) — Kimi dialect：Kimi Code 2.10.0 上的 ACP 差异（契约第 9.2 节）。
- [`platform/host/dialects/mcode.py`](files/platform/host/dialects/mcode.py.md) — MCode dialect：MiniMax Code（mcode）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。
- [`platform/host/dialects/qoder.py`](files/platform/host/dialects/qoder.py.md) — Qoder CN dialect：Qoder CLI CN（qoderclicn）上的 ACP 差异（契约第 9.2 节、M9 第 4 节）。
- [`platform/host/dialects/zcode.py`](files/platform/host/dialects/zcode.py.md) — ZCode 的 dialect 占位（M9-T1）。
- [`platform/host/dsh.py`](files/platform/host/dsh.py.md) — DSH 一次性驱动（M9-T3，路线②）。
- [`platform/host/jsonrpc.py`](files/platform/host/jsonrpc.py.md) — JSON-RPC 对端：请求、通知、反向请求、错误归类。
- [`platform/host/proc.py`](files/platform/host/proc.py.md) — 进程宿主：显式 cwd 与 env、参数数组启动、stdout/stderr 并发读、四类超时、
- [`platform/host/zcode.py`](files/platform/host/zcode.py.md) — ZCode 专用驱动（M9-T1）：ZCode 不说 ACP，走自己的 v4 协议。

### platform/mcp

- [`platform/mcp/assistant_server.py`](files/platform/mcp/assistant_server.py.md) — 零依赖 MCP stdio server：平台助手的只读工具。
- [`platform/mcp/submit_server.py`](files/platform/mcp/submit_server.py.md) — 零依赖 MCP stdio server：默认只提供一个"提交评审产物"的工具。

### platform/providers

- [`platform/providers/__init__.py`](files/platform/providers/__init__.py.md) — provider 维度能力档案（M7 T1）。
- [`platform/providers/gates.py`](files/platform/providers/gates.py.md) — 四道闸的判定（M7 T2，契约第 4 节）。
- [`platform/providers/probe.py`](files/platform/providers/probe.py.md) — 四道闸的探针：实跑一次，收集证据（M7 T2，契约第 4 节）。
- [`platform/providers/profiles.py`](files/platform/providers/profiles.py.md) — provider 档案的读取与四道闸判定（M7 T1）。
- [`platform/providers/switch.py`](files/platform/providers/switch.py.md) — provider 切换的提议与留痕（M7 T3，契约第 5 节）。
- [`platform/providers/usage.py`](files/platform/providers/usage.py.md) — 按 (harness, provider, model) 三元组统计 Attempt 用量（M7-T4）。

### platform/runner

- [`platform/runner/__init__.py`](files/platform/runner/__init__.py.md) — runner：工作流的解析、三层状态机与后续的工头执行。
- [`platform/runner/artifacts.py`](files/platform/runner/artifacts.py.md) — 产物提交与不可变存储（契约第 8 节）。
- [`platform/runner/binding.py`](files/platform/runner/binding.py.md) — 本机绑定（契约第 6 节）。
- [`platform/runner/failmatrix.py`](files/platform/runner/failmatrix.py.md) — 失败矩阵（契约第 7 节）。
- [`platform/runner/flow.py`](files/platform/runner/flow.py.md) — 工作流解析：只认 M1 的 flow.json（format 为 cafe.flow）。
- [`platform/runner/mustfix.py`](files/platform/runner/mustfix.py.md) — mustFix 闭环（契约第 6 节；v6 第 5.4 节第 2 条）。
- [`platform/runner/preflight.py`](files/platform/runner/preflight.py.md) — 体检（契约第 7 节）：把工作流的能力要求与本机能力档案逐条比对。
- [`platform/runner/readonly.py`](files/platform/runner/readonly.py.md) — 只读裁决（M4 契约第 5 节；第 3 节关键拍板 2、3、4）。
- [`platform/runner/runner.py`](files/platform/runner/runner.py.md) — 工头：按阶段表把一个工作流跑完（M3 契约第 9 节）。
- [`platform/runner/snapshot.py`](files/platform/runner/snapshot.py.md) — 工作区快照与比对（M4 契约第 4 节；第 3 节关键拍板 5、6、7）。
- [`platform/runner/state.py`](files/platform/runner/state.py.md) — 三层状态机：Run、Stage、Attempt（M3 契约第 5 节）。

### platform/share

- [`platform/share/__init__.py`](files/platform/share/__init__.py.md) — M8 分享：工作流包的导出与导入。
- [`platform/share/binding_diff.py`](files/platform/share/binding_diff.py.md) — 绑定差异：把「参考实现 → 本机推荐绑定」写成 unified diff（M8-T2）。
- [`platform/share/export.py`](files/platform/share/export.py.md) — 分享包导出（M8-T1）。
- [`platform/share/import_report.py`](files/platform/share/import_report.py.md) — 导入体检报告（M8-T2）。
- [`platform/share/trial.py`](files/platform/share/trial.py.md) — 试跑（M8-T3）：在临时目录里跑一个只读阶段，确认分享包在本机能通。

### platform/sync

- [`platform/sync/__init__.py`](files/platform/sync/__init__.py.md) — Model Cafe 同步层：outbox 与传输（契约第 8 节）。
- [`platform/sync/outbox.py`](files/platform/sync/outbox.py.md) — Model Cafe outbox（契约第 8 节）。
- [`platform/sync/transport.py`](files/platform/sync/transport.py.md) — Model Cafe HTTP 传输（契约第 8.3 节）。

### platform/web

- [`platform/web/event-viewer.html`](files/platform/web/event-viewer.html.md) — HTML 页面：标题 事件时间线 · 平台事实源投影；元素 id 41 个；外链脚本 0 个。
- [`platform/web/workbench/css/agents.css`](files/platform/web/workbench/css/agents.css.md) — CSS 样式表：规则块约 65 个，CSS 变量约 29 个。
- [`platform/web/workbench/css/approvals.css`](files/platform/web/workbench/css/approvals.css.md) — CSS 样式表：规则块约 64 个，CSS 变量约 23 个。
- [`platform/web/workbench/css/assistant.css`](files/platform/web/workbench/css/assistant.css.md) — CSS 样式表：规则块约 56 个，CSS 变量约 26 个。
- [`platform/web/workbench/css/base.css`](files/platform/web/workbench/css/base.css.md) — CSS 样式表：规则块约 64 个，CSS 变量约 29 个。
- [`platform/web/workbench/css/binding.css`](files/platform/web/workbench/css/binding.css.md) — CSS 样式表：规则块约 44 个，CSS 变量约 24 个。
- [`platform/web/workbench/css/canvas.css`](files/platform/web/workbench/css/canvas.css.md) — CSS 样式表：规则块约 119 个，CSS 变量约 40 个。
- [`platform/web/workbench/css/components.css`](files/platform/web/workbench/css/components.css.md) — CSS 样式表：规则块约 250 个，CSS 变量约 47 个。
- [`platform/web/workbench/css/harness.css`](files/platform/web/workbench/css/harness.css.md) — CSS 样式表：规则块约 10 个，CSS 变量约 2 个。
- [`platform/web/workbench/css/inspector.css`](files/platform/web/workbench/css/inspector.css.md) — CSS 样式表：规则块约 61 个，CSS 变量约 26 个。
- [`platform/web/workbench/css/overview.css`](files/platform/web/workbench/css/overview.css.md) — CSS 样式表：规则块约 100 个，CSS 变量约 36 个。
- [`platform/web/workbench/css/providers.css`](files/platform/web/workbench/css/providers.css.md) — CSS 样式表：规则块约 50 个，CSS 变量约 18 个。
- [`platform/web/workbench/css/run.css`](files/platform/web/workbench/css/run.css.md) — CSS 样式表：规则块约 183 个，CSS 变量约 39 个。
- [`platform/web/workbench/css/share.css`](files/platform/web/workbench/css/share.css.md) — CSS 样式表：规则块约 90 个，CSS 变量约 31 个。
- [`platform/web/workbench/css/shell.css`](files/platform/web/workbench/css/shell.css.md) — CSS 样式表：规则块约 150 个，CSS 变量约 50 个。
- [`platform/web/workbench/css/system.css`](files/platform/web/workbench/css/system.css.md) — CSS 样式表：规则块约 37 个，CSS 变量约 20 个。
- [`platform/web/workbench/css/tokens.css`](files/platform/web/workbench/css/tokens.css.md) — CSS 样式表：规则块约 2 个，CSS 变量约 69 个。
- [`platform/web/workbench/index.html`](files/platform/web/workbench/index.html.md) — HTML 页面：标题 Model Cafe · Agent 协作工作台；元素 id 20 个；外链脚本 1 个。
- [`platform/web/workbench/js/app.js`](files/platform/web/workbench/js/app.js.md) — Model Cafe · Workbench 外壳：导航、顶栏、路由分发、全局命令与快捷键。
- [`platform/web/workbench/js/core/api.js`](files/platform/web/workbench/js/core/api.js.md) — API 客户端：统一错误、超时、取消与 GET 去重。
- [`platform/web/workbench/js/core/bus.js`](files/platform/web/workbench/js/core/bus.js.md) — 极简事件总线：视图之间只通过主题通信，不互相引用。
- [`platform/web/workbench/js/core/dom.js`](files/platform/web/workbench/js/core/dom.js.md) — DOM 工具：安全 HTML 模板、事件委托、常用查询。
- [`platform/web/workbench/js/core/format.js`](files/platform/web/workbench/js/core/format.js.md) — 格式化与展示工具。
- [`platform/web/workbench/js/core/harness.js`](files/platform/web/workbench/js/core/harness.js.md) — harness 探测与启动：启动台页面、侧栏与命令面板共用。
- [`platform/web/workbench/js/core/icons.js`](files/platform/web/workbench/js/core/icons.js.md) — 内联 SVG 图标集（24x24 线性图标，颜色跟随 currentColor）。
- [`platform/web/workbench/js/core/keys.js`](files/platform/web/workbench/js/core/keys.js.md) — 全局快捷键：单键、组合键（mod = ⌘/Ctrl）与两段式序列（g o）。
- [`platform/web/workbench/js/core/live.js`](files/platform/web/workbench/js/core/live.js.md) — 实时事件流（SSE）：事件是事实源，页面只是投影。
- [`platform/web/workbench/js/core/palette.js`](files/platform/web/workbench/js/core/palette.js.md) — 命令面板（⌘K）：所有页面、对象与动作都能在这里搜到并执行。
- [`platform/web/workbench/js/core/parts.js`](files/platform/web/workbench/js/core/parts.js.md) — 共享展示部件：各视图用它们拼页面，保证视觉与交互一致。
- [`platform/web/workbench/js/core/router.js`](files/platform/web/workbench/js/core/router.js.md) — 哈希路由：#/runs/run_x?tab=timeline。支持 :param 占位。
- [`platform/web/workbench/js/core/state.js`](files/platform/web/workbench/js/core/state.js.md) — 全局共享状态：只放跨视图都要用的东西，视图私有状态留在各自模块里。
- [`platform/web/workbench/js/core/ui.js`](files/platform/web/workbench/js/core/ui.js.md) — 弹层、抽屉、确认框、提示条与全局忙碌指示。
- [`platform/web/workbench/js/views/agents.js`](files/platform/web/workbench/js/views/agents.js.md) — Agent 值班台：从事件流重建 Agent Attempt 卡片（活跃 / 等待人类 / 已结束），live:batch 到达时局部更新。
- [`platform/web/workbench/js/views/approvals.js`](files/platform/web/workbench/js/views/approvals.js.md) — 审批收件箱：L2 命令的人类审批、已批准待执行与命令账本。
- [`platform/web/workbench/js/views/assistant.js`](files/platform/web/workbench/js/views/assistant.js.md) — 工作台助手侧栏：只读查询、只提议不批准；对话历史存 localStorage。
- [`platform/web/workbench/js/views/binding.js`](files/platform/web/workbench/js/views/binding.js.md) — 本机绑定矩阵弹窗：角色 × (harness, provider, model)，本机 harness 检测、模型候选与探测、L2 保存审批。
- [`platform/web/workbench/js/views/canvas.js`](files/platform/web/workbench/js/views/canvas.js.md) — 画布 v2：滚轮平移、⌘/Ctrl+滚轮缩放、拖空白处平移、Shift+拖框选、端口拖线、撤销重做、
- [`platform/web/workbench/js/views/editor.js`](files/platform/web/workbench/js/views/editor.js.md) — 编辑器模型：工作流详情的可编辑状态、撤销重做、保存/校验/导出/复制、角色与文件编辑。
- [`platform/web/workbench/js/views/harness.js`](files/platform/web/workbench/js/views/harness.js.md) — Harness 启动台：每次打开自动探测本机 CLI，一键在终端里拉起。
- [`platform/web/workbench/js/views/inspector.js`](files/platform/web/workbench/js/views/inspector.js.md) — 节点属性面板：工作流级信息 + 五种节点类型的字段编辑。
- [`platform/web/workbench/js/views/overview.js`](files/platform/web/workbench/js/views/overview.js.md) — 总览：回答「现在需要你处理什么」——先行动清单，再快速开始、本机就绪度与最近活动。
- [`platform/web/workbench/js/views/providers.js`](files/platform/web/workbench/js/views/providers.js.md) — Provider 与四道闸：按 harness 分组展示档案、四道闸状态、模型探测、本机发现与用量归属。
- [`platform/web/workbench/js/views/runmodal.js`](files/platform/web/workbench/js/views/runmodal.js.md) — 发起运行弹窗：选项目/绑定、外部输入、体检、发起 L2 运行命令并按审批卡批准/拒绝。
- [`platform/web/workbench/js/views/runs.js`](files/platform/web/workbench/js/views/runs.js.md) — 运行控制台：顶部运行概览 + 左侧运行列表 · 中间实时事件流 · 右侧检视器（阶段 / 产物 / 命令 / 指导）。
- [`platform/web/workbench/js/views/share.js`](files/platform/web/workbench/js/views/share.js.md) — 分享 / 导入 / 迁移：三段式向导（① 导出 → ② 选包 → ③ 体检安装）+ 改绑计划。
- [`platform/web/workbench/js/views/system.js`](files/platform/web/workbench/js/views/system.js.md) — 系统与档案：工作区信息、运行约束、完整性巡检（事件链 + 项目基线）、harness 能力档案表、事件统计。
- [`platform/web/workbench/js/views/workflows.js`](files/platform/web/workbench/js/views/workflows.js.md) — 工作流：库（卡片网格、搜索、排序、新建 / 复制 / 删除）与编辑器外壳

### platform/workbench

- [`platform/workbench/__init__.py`](files/platform/workbench/__init__.py.md) — Model Cafe Workbench：各家 harness 之上的本地 Agent 协作工作台。
- [`platform/workbench/app.py`](files/platform/workbench/app.py.md) — Workbench 业务层：工作流编辑/运行/分享/迁移 + 跨 harness 协作投影。
- [`platform/workbench/demo_harness.py`](files/platform/workbench/demo_harness.py.md) — 离线演练 harness（Workbench 内置模拟器，不是真实模型）。
- [`platform/workbench/launcher.py`](files/platform/workbench/launcher.py.md) — Model Cafe 双击启动器共用逻辑（.command 与 Model Cafe.app 共用同一段实现）。
- [`platform/workbench/server.py`](files/platform/workbench/server.py.md) — Workbench 本地 HTTP 服务（零依赖）。

### tests

- [`tests/m2_selfcheck.py`](files/tests/m2_selfcheck.py.md) — M2 自验脚本（契约第 11 节）。
- [`tests/m3_selfcheck.py`](files/tests/m3_selfcheck.py.md) — M3 自验脚本（契约第 10 节）。
- [`tests/m4_selfcheck.py`](files/tests/m4_selfcheck.py.md) — M4 自验脚本（契约第 11 节）。
- [`tests/m5_selfcheck.py`](files/tests/m5_selfcheck.py.md) — M5 自验（契约五步）。运行：python3 tests/m5_selfcheck.py [--clean]
- [`tests/m7_selfcheck.py`](files/tests/m7_selfcheck.py.md) — M7 自验（契约六步）。运行：python3 tests/m7_selfcheck.py [--clean]
- [`tests/m8_selfcheck.py`](files/tests/m8_selfcheck.py.md) — M8 自验（契约第 7 节）：导出、导入报告、推荐、绑定 diff、试跑、跨机器模拟。
- [`tests/m9_selfcheck.py`](files/tests/m9_selfcheck.py.md) — M9 自验（契约六步）。运行：python3 tests/m9_selfcheck.py [--clean]
- [`tests/test_acp.py`](files/tests/test_acp.py.md) — T4 ACP 驱动验收测试（契约第 9.1 节）。
- [`tests/test_core_secrets.py`](files/tests/test_core_secrets.py.md) — core.secrets 密钥读取测试：来源顺序、文件解析、MiniMax Code 配置窄解析、不泄露值。
- [`tests/test_events.py`](files/tests/test_events.py.md) — 事件中心验收测试（契约第 3、4、5 节）。
- [`tests/test_flowpkg.py`](files/tests/test_flowpkg.py.md) — flowpkg 验收测试：合法包必须通过；故意写错的包必须被十项校验逐条抓出来。
- [`tests/test_gitops.py`](files/tests/test_gitops.py.md) — git 基线模块验收测试（契约 6.3 / 任务书 T2 验收 8 项）。
- [`tests/test_m3_artifacts.py`](files/tests/test_m3_artifacts.py.md) — 产物提交与最小 JSON Schema 校验器的验收测试（契约第 8.2、8.3 节）。
- [`tests/test_m3_flow.py`](files/tests/test_m3_flow.py.md) — 工作流解析验收测试（M3 契约第 4 节）。
- [`tests/test_m3_preflight.py`](files/tests/test_m3_preflight.py.md) — 本机绑定与体检验收测试（契约第 6、7 节；任务书 T2 验收 8 项）。
- [`tests/test_m3_state.py`](files/tests/test_m3_state.py.md) — 三层状态机验收测试（M3 契约第 5 节）。
- [`tests/test_m4_failmatrix.py`](files/tests/test_m4_failmatrix.py.md) — 失败矩阵的验收测试（契约第 7 节）。
- [`tests/test_m4_gate_outbox.py`](files/tests/test_m4_gate_outbox.py.md) — M4 接线单测（T5c：mustFix 门禁与 outbox）。
- [`tests/test_m4_leftovers.py`](files/tests/test_m4_leftovers.py.md) — M4 四项遗留的专项回归测试。
- [`tests/test_m4_mustfix.py`](files/tests/test_m4_mustfix.py.md) — mustFix 闭环的验收测试（契约第 6 节；v6 第 5.4 节第 2 条）。
- [`tests/test_m4_outbox.py`](files/tests/test_m4_outbox.py.md) — M4 outbox 验收测试（契约第 8.5 节）。
- [`tests/test_m4_preflight.py`](files/tests/test_m4_preflight.py.md) — 体检的只读两档（契约第 3 节第 17 条）。
- [`tests/test_m4_readonly.py`](files/tests/test_m4_readonly.py.md) — 只读裁决验收测试（M4 契约第 5 节）。
- [`tests/test_m4_snapshot.py`](files/tests/test_m4_snapshot.py.md) — 只读快照验收测试（M4 契约第 4 节）。
- [`tests/test_m4_wiring.py`](files/tests/test_m4_wiring.py.md) — M4 接线单测（T5a：run 记录先建 / 只读三层 / 失败矩阵）。
- [`tests/test_m5_approvals.py`](files/tests/test_m5_approvals.py.md) — 审批与 revision 验收测试（M5 契约第 5、6、9、13.3、13.8 节）。
- [`tests/test_m5_commands.py`](files/tests/test_m5_commands.py.md) — 命令核心验收测试（M5 契约第 3、4、9、13 节）。
- [`tests/test_m5_service.py`](files/tests/test_m5_service.py.md) — 控制面、执行器与工头取消的验收测试（M5 契约第 7、8、9、13 节）。
- [`tests/test_m6_guidance.py`](files/tests/test_m6_guidance.py.md) — M6-T3 派发三档（queue 档）：人类指导的排队、注入与过期。
- [`tests/test_m6_propose.py`](files/tests/test_m6_propose.py.md) — 助手的提议通道与助手身份的验收测试（M6 契约第 4 节 / T2 任务书）。
- [`tests/test_m6_queries.py`](files/tests/test_m6_queries.py.md) — 平台助手的只读工具验收测试（M6 契约第 3 节）。
- [`tests/test_m6_session.py`](files/tests/test_m6_session.py.md) — M6-T4 助手会话的测试（不起真实 harness；真实 Kimi 一轮默认跳过）。
- [`tests/test_m7_config_option.py`](files/tests/test_m7_config_option.py.md) — M7-T6 会话配置项：把绑定里的模型真正应用到会话（离线单测）。
- [`tests/test_m7_gates.py`](files/tests/test_m7_gates.py.md) — M7 T2 验收测试：四道闸的判定与探针的证据形状。
- [`tests/test_m7_profiles.py`](files/tests/test_m7_profiles.py.md) — M7 T1 验收测试：provider 档案与体检接线。
- [`tests/test_m7_switch.py`](files/tests/test_m7_switch.py.md) — M7 T3 验收测试：切换提议（不写盘）与切换留痕。
- [`tests/test_m7_usage.py`](files/tests/test_m7_usage.py.md) — M7-T4 归因与统计的测试。
- [`tests/test_m8_export.py`](files/tests/test_m8_export.py.md) — M8-T1 导出分享包的验收测试。
- [`tests/test_m8_import.py`](files/tests/test_m8_import.py.md) — M8-T2 导入体检报告与绑定 diff 的测试。
- [`tests/test_m8_trial.py`](files/tests/test_m8_trial.py.md) — M8-T3 试跑的测试（桩会话；真实 Kimi 一轮按额度跳过）。
- [`tests/test_m9_dialects.py`](files/tests/test_m9_dialects.py.md) — T2 Qoder CN 与 MCode 的 ACP dialect 验收测试（M9 契约第 4 节）。
- [`tests/test_m9_dsh.py`](files/tests/test_m9_dsh.py.md) — M9-T3 DSH 一次性驱动的测试（不起真实 DSH）。
- [`tests/test_m9_matrix.py`](files/tests/test_m9_matrix.py.md) — M9-T4 能力档案与能力矩阵的测试。
- [`tests/test_m9_zcode.py`](files/tests/test_m9_zcode.py.md) — M9-T1 ZCode 专用驱动的测试（用假 ZCode 服务器，不起真实进程）。
- [`tests/test_maintenance.py`](files/tests/test_maintenance.py.md) — 维护工具验收：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。
- [`tests/test_model_cafe.py`](files/tests/test_model_cafe.py.md) — Model Cafe 零依赖验收测试。
- [`tests/test_proc.py`](files/tests/test_proc.py.md) — T3 进程宿主与 JSON-RPC 对端验收测试。
- [`tests/test_submit_server.py`](files/tests/test_submit_server.py.md) — MCP 提交服务器验收测试（契约第 8.4 节 + M1 行为回归）。
- [`tests/test_workbench.py`](files/tests/test_workbench.py.md) — Workbench 端到端验收测试（零第三方依赖，HTTP + 真实本地管线）。

### tests/probes

- [`tests/probes/_tmp_perm.py`](files/tests/probes/_tmp_perm.py.md) — 代码文件
- [`tests/probes/acp-mcp-probe.mjs`](files/tests/probes/acp-mcp-probe.mjs.md) — 用法: node acp-mcp-probe.mjs <cmd> [args...]
- [`tests/probes/artifacts_spotcheck.py`](files/tests/probes/artifacts_spotcheck.py.md) — M3-T3 独立抽查：JSON Schema 校验器、产物不可变存储、提交通道泛化。
- [`tests/probes/dsh_cred_scan.py`](files/tests/probes/dsh_cred_scan.py.md) — 扫描 ~/.dsh 下与凭据相关的字段名，只报告字段名、是否非空、长度，绝不打印值。
- [`tests/probes/failmatrix_spotcheck.py`](files/tests/probes/failmatrix_spotcheck.py.md) — M4-T3 独立抽查：失败矩阵。
- [`tests/probes/flow_state_spotcheck.py`](files/tests/probes/flow_state_spotcheck.py.md) — M3-T1 独立抽查：工作流解析与三层状态机。
- [`tests/probes/gate_outbox_spotcheck.py`](files/tests/probes/gate_outbox_spotcheck.py.md) — 主会话独立抽查：mustFix 门禁接线与 outbox（对着真实 server.py 跑）。
- [`tests/probes/gitignore_spotcheck.py`](files/tests/probes/gitignore_spotcheck.py.md) — 独立抽查 .gitignore 口径：平台只在自己初始化的仓库里写；已是仓库一律不碰，只登记缺失项。
- [`tests/probes/host_harness.py`](files/tests/probes/host_harness.py.md) — M2 进程宿主独立抽查用的假 harness，六种模式。只用标准库。
- [`tests/probes/host_spotcheck.py`](files/tests/probes/host_spotcheck.py.md) — 进程宿主与 JSON-RPC 的独立抽查（不采信子代理自己的测试）。
- [`tests/probes/m3_real_mutation.py`](files/tests/probes/m3_real_mutation.py.md) — 对 m3_real_spotcheck.py 做变异测试：每种变异一个独立进程，跑在数据副本上。
- [`tests/probes/m3_real_spotcheck.py`](files/tests/probes/m3_real_spotcheck.py.md) — M3 真实运行的独立复核（主会话写，不复用 tests/m3_selfcheck.py 的任何判定代码）。
- [`tests/probes/m3_run_verify.py`](files/tests/probes/m3_run_verify.py.md) — M3 真实运行的独立复核：不采信自验脚本，自己读运行数据重算。
- [`tests/probes/m4_leftovers_mutation.py`](files/tests/probes/m4_leftovers_mutation.py.md) — M4 四项遗留抽查的变异测试：确认抽查真的咬得住。
- [`tests/probes/m4_leftovers_spotcheck.py`](files/tests/probes/m4_leftovers_spotcheck.py.md) — M4 四项遗留的独立抽查（主会话自写，不采信子代理报告与测试文件结论）。
- [`tests/probes/m4_selfcheck_mutation.py`](files/tests/probes/m4_selfcheck_mutation.py.md) — M4 独立核查的变异测试：确认 tests/probes/m4_selfcheck_verify.py 咬得住真实证据。
- [`tests/probes/m4_selfcheck_verify.py`](files/tests/probes/m4_selfcheck_verify.py.md) — M4-T5d 独立核查：不看自验脚本自己的结论，只从真实事件库里复核 M4 的完成标志。
- [`tests/probes/m5_approvals_mutation.py`](files/tests/probes/m5_approvals_mutation.py.md) — 对 m5_approvals_spotcheck.py 做变异测试：每种变异独立进程，必须让抽查非 0 退出。
- [`tests/probes/m5_approvals_spotcheck.py`](files/tests/probes/m5_approvals_spotcheck.py.md) — M5-T2 独立抽查：审批与 revision。
- [`tests/probes/m5_commands_mutation.py`](files/tests/probes/m5_commands_mutation.py.md) — 对 m5_commands_spotcheck.py 做变异测试。
- [`tests/probes/m5_commands_spotcheck.py`](files/tests/probes/m5_commands_spotcheck.py.md) — M5-T1 独立抽查：Command API 的命令核心。
- [`tests/probes/m5_service_mutation.py`](files/tests/probes/m5_service_mutation.py.md) — M5-T3 变异测试：确认 tests/probes/m5_service_spotcheck.py 咬得住实现。
- [`tests/probes/m5_service_spotcheck.py`](files/tests/probes/m5_service_spotcheck.py.md) — M5-T3 独立抽查：控制面、五个执行器与工头取消。
- [`tests/probes/m6_guidance_mutation.py`](files/tests/probes/m6_guidance_mutation.py.md) — M6-T3 独立抽查的变异测试。只改 platform/ 的临时副本，每种变异独立进程。
- [`tests/probes/m6_guidance_spotcheck.py`](files/tests/probes/m6_guidance_spotcheck.py.md) — M6-T3 独立抽查（主会话自写）：人类指导的 queue 档。
- [`tests/probes/m6_propose_mutation.py`](files/tests/probes/m6_propose_mutation.py.md) — M6-T2 独立抽查的变异测试：确认抽查真的咬得住「助手只提议不批准」这条边界。
- [`tests/probes/m6_propose_spotcheck.py`](files/tests/probes/m6_propose_spotcheck.py.md) — M6-T2 独立抽查（主会话自写，不看子代理的测试文件与报告）。
- [`tests/probes/m6_queries_mutation.py`](files/tests/probes/m6_queries_mutation.py.md) — 对 m6_queries_spotcheck.py 做变异测试：每种变异一个独立进程。
- [`tests/probes/m6_queries_spotcheck.py`](files/tests/probes/m6_queries_spotcheck.py.md) — M6-T1 助手只读工具的独立抽查（主会话写）。
- [`tests/probes/m6_session_mutation.py`](files/tests/probes/m6_session_mutation.py.md) — M6-T4 独立抽查的变异测试（只改 platform/ 的临时副本，每种独立进程）。
- [`tests/probes/m6_session_spotcheck.py`](files/tests/probes/m6_session_spotcheck.py.md) — M6-T4 独立抽查（主会话自写）：助手会话。
- [`tests/probes/m7_config_option_mutation.py`](files/tests/probes/m7_config_option_mutation.py.md) — M7 配置项证据抽查的变异测试（主会话）。
- [`tests/probes/m7_config_option_probe.py`](files/tests/probes/m7_config_option_probe.py.md) — 实测 Kimi 2.10.0 接受哪种 session/set_config_option 参数形状（只读实验）。
- [`tests/probes/m7_config_option_spotcheck.py`](files/tests/probes/m7_config_option_spotcheck.py.md) — M7 配置项实测证据的独立抽查（主会话）。
- [`tests/probes/m7_gates_mutation.py`](files/tests/probes/m7_gates_mutation.py.md) — M7-T2 变异测试：确认 tests/probes/m7_gates_spotcheck.py 咬得住实现。
- [`tests/probes/m7_gates_spotcheck.py`](files/tests/probes/m7_gates_spotcheck.py.md) — M7-T2 独立抽查：四道闸判定（gates.judge）与档案写回（apply_to_profile）。
- [`tests/probes/m7_probe_mutation.py`](files/tests/probes/m7_probe_mutation.py.md) — M7-T2 探针模块的变异测试：确认 tests/probes/m7_probe_spotcheck.py 咬得住实现。
- [`tests/probes/m7_probe_run.py`](files/tests/probes/m7_probe_run.py.md) — M7-T2 探针实跑（主会话安排；M4 的真实自验收官后执行）。
- [`tests/probes/m7_probe_spotcheck.py`](files/tests/probes/m7_probe_spotcheck.py.md) — M7-T2 探针模块的独立抽查：只验纯函数（不起会话、不碰真实档案）。
- [`tests/probes/m7_profiles_mutation.py`](files/tests/probes/m7_profiles_mutation.py.md) — 对 m7_profiles_spotcheck.py 做变异测试：每种变异一个独立进程。
- [`tests/probes/m7_profiles_spotcheck.py`](files/tests/probes/m7_profiles_spotcheck.py.md) — M7-T1 provider 档案与体检接线的独立抽查（主会话写）。
- [`tests/probes/m7_session_config_mutation.py`](files/tests/probes/m7_session_config_mutation.py.md) — M7-T6 独立抽查的变异测试。只改 platform/ 临时副本，每种变异独立进程。
- [`tests/probes/m7_session_config_spotcheck.py`](files/tests/probes/m7_session_config_spotcheck.py.md) — M7-T6 独立抽查（主会话自写，不看子代理的测试与报告）。
- [`tests/probes/m7_switch_mutation.py`](files/tests/probes/m7_switch_mutation.py.md) — M7-T3 独立抽查的变异测试：确认 38 项抽查真的咬得住。
- [`tests/probes/m7_switch_spotcheck.py`](files/tests/probes/m7_switch_spotcheck.py.md) — M7-T3 独立抽查（主会话自写，不看子代理的测试与报告）。
- [`tests/probes/m7_usage_mutation.py`](files/tests/probes/m7_usage_mutation.py.md) — M7-T4 独立抽查的变异测试（只改 platform/ 临时副本）。
- [`tests/probes/m7_usage_spotcheck.py`](files/tests/probes/m7_usage_spotcheck.py.md) — M7-T4 独立抽查：只读归因统计。
- [`tests/probes/m8_export_mutation.py`](files/tests/probes/m8_export_mutation.py.md) — M8-T1 独立抽查的变异测试（每项都改变真实行为）。
- [`tests/probes/m8_export_spotcheck.py`](files/tests/probes/m8_export_spotcheck.py.md) — M8-T1 独立抽查（主会话自写，不看子代理的测试与报告）。
- [`tests/probes/m8_import_mutation.py`](files/tests/probes/m8_import_mutation.py.md) — M8-T2 独立抽查的变异测试。只改 platform/ 的临时副本，每种变异独立进程。
- [`tests/probes/m8_import_spotcheck.py`](files/tests/probes/m8_import_spotcheck.py.md) — M8-T2 独立抽查（主会话自写）。
- [`tests/probes/m8_trial_mutation.py`](files/tests/probes/m8_trial_mutation.py.md) — M8-T3 独立抽查的变异测试。
- [`tests/probes/m8_trial_spotcheck.py`](files/tests/probes/m8_trial_spotcheck.py.md) — M8-T3 独立抽查：试跑。
- [`tests/probes/m9_acp_round.py`](files/tests/probes/m9_acp_round.py.md) — Qoder CN / MCode 真实一轮探针（M9 自验第 2、3 步）。
- [`tests/probes/m9_dialects_mutation.py`](files/tests/probes/m9_dialects_mutation.py.md) — M9-T2 独立抽查的变异测试：确认 55 项抽查真的咬得住。
- [`tests/probes/m9_dialects_spotcheck.py`](files/tests/probes/m9_dialects_spotcheck.py.md) — M9-T2 独立抽查（主会话自写，不看子代理的测试与报告）。
- [`tests/probes/m9_dsh_mutation.py`](files/tests/probes/m9_dsh_mutation.py.md) — M9-T3 独立抽查的变异测试（只改 platform/ 临时副本）。
- [`tests/probes/m9_dsh_round.py`](files/tests/probes/m9_dsh_round.py.md) — DSH 真实一轮探针：headless 只读一轮 + --patch 注入 MCP 提交产物。
- [`tests/probes/m9_dsh_smoke.py`](files/tests/probes/m9_dsh_smoke.py.md) — M9 DSH 真实冒烟（用终端卡私密注入的 DEEPSEEK_API_KEY）。
- [`tests/probes/m9_dsh_spotcheck.py`](files/tests/probes/m9_dsh_spotcheck.py.md) — M9-T3 独立抽查（主会话自写）：DSH 一次性驱动。
- [`tests/probes/m9_matrix_mutation.py`](files/tests/probes/m9_matrix_mutation.py.md) — M9-T4 独立抽查的变异测试。
- [`tests/probes/m9_matrix_spotcheck.py`](files/tests/probes/m9_matrix_spotcheck.py.md) — M9-T4 独立抽查：四家档案、能力矩阵、Claude/Codex 骨架。
- [`tests/probes/m9_round_mutation.py`](files/tests/probes/m9_round_mutation.py.md) — M9 收尾独立抽查的变异测试（每种变异独立临时副本）。
- [`tests/probes/m9_round_spotcheck.py`](files/tests/probes/m9_round_spotcheck.py.md) — M9 真实一轮收尾的独立抽查：Qoder 提交标题判定 + MCode permissionMode 显式下发。
- [`tests/probes/m9_zcode_model_round.py`](files/tests/probes/m9_zcode_model_round.py.md) — ZCode 切模型后真实一轮（主会话；用户 2026-12-11 拍板绑 GLM-5.3-Flash）。
- [`tests/probes/m9_zcode_mutation.py`](files/tests/probes/m9_zcode_mutation.py.md) — M9-T1 独立抽查的变异测试（只改 platform/ 临时副本）。
- [`tests/probes/m9_zcode_round.py`](files/tests/probes/m9_zcode_round.py.md) — ZCode 真实一轮（主会话安排；用户充值后重跑）。
- [`tests/probes/m9_zcode_spotcheck.py`](files/tests/probes/m9_zcode_spotcheck.py.md) — M9-T1 独立抽查（主会话自写）：ZCode 私有协议驱动。
- [`tests/probes/mcode_config_slice.py`](files/tests/probes/mcode_config_slice.py.md) — 按行打印 MCode 配置文件片段，凭据值一律打码。
- [`tests/probes/mcode_provider_scan.py`](files/tests/probes/mcode_provider_scan.py.md) — 在 MCode 数据目录里找 8341 通道与模型标识；任何密钥样的值一律打码，不打印。
- [`tests/probes/mustfix_spotcheck.py`](files/tests/probes/mustfix_spotcheck.py.md) — M4-T2 独立抽查：mustFix 闭环。
- [`tests/probes/outbox_spotcheck.py`](files/tests/probes/outbox_spotcheck.py.md) — M4-T4 独立抽查：Model Cafe outbox。
- [`tests/probes/preflight_spotcheck.py`](files/tests/probes/preflight_spotcheck.py.md) — 本机绑定与体检的独立抽查（不采信子代理自己的测试）。
- [`tests/probes/preflight_tier_spotcheck.py`](files/tests/probes/preflight_tier_spotcheck.py.md) — 主会话独立抽查：体检的只读两档、出厂 kimi 档案、plan-review-fix 示例包。
- [`tests/probes/redact_spotcheck.py`](files/tests/probes/redact_spotcheck.py.md) — 独立抽查脱敏：密钥类键名要打码，用量/计数类键名要保留。
- [`tests/probes/runner_m4_spotcheck.py`](files/tests/probes/runner_m4_spotcheck.py.md) — 主会话独立抽查：工头的 M4 接线（run 记录先建、只读三层、失败矩阵）。
- [`tests/probes/runner_spotcheck.py`](files/tests/probes/runner_spotcheck.py.md) — M3-T4 独立抽查：工头接线、阶段规格、提示词渲染、体检拦截与降级。
- [`tests/probes/secrets_mutation.py`](files/tests/probes/secrets_mutation.py.md) — core.secrets 独立抽查的变异测试（只改 platform/ 临时副本）。
- [`tests/probes/secrets_spotcheck.py`](files/tests/probes/secrets_spotcheck.py.md) — core.secrets 独立抽查：来源顺序、文件解析、MiniMax Code 窄解析、不打印值。
- [`tests/probes/snapshot_readonly_spotcheck.py`](files/tests/probes/snapshot_readonly_spotcheck.py.md) — M4-T1 独立抽查：工作区快照与只读裁决。
- [`tests/probes/viewer_m5.mjs`](files/tests/probes/viewer_m5.mjs.md) — M5「命令与审批」面板的独立校验。
- [`tests/probes/viewer_m6.mjs`](files/tests/probes/viewer_m6.mjs.md) — M6「平台助手与派发指导」面板的独立校验。
- [`tests/probes/viewer_m7.mjs`](files/tests/probes/viewer_m7.mjs.md) — M7「provider 档案、四道闸与切换」面板的独立校验。
- [`tests/probes/viewer_real.mjs`](files/tests/probes/viewer_real.mjs.md) — 代码文件
- [`tests/probes/viewer_runview.mjs`](files/tests/probes/viewer_runview.mjs.md) — 1. 真实 M3 运行数据
- [`tests/probes/viewer_smoke.mjs`](files/tests/probes/viewer_smoke.mjs.md) — 1. 零外部引用
- [`tests/probes/zcode-models.mjs`](files/tests/probes/zcode-models.mjs.md) — 代码文件

## 重新生成

```bash
python3 tools/wiki_gen.py
# 或
make wiki
```
