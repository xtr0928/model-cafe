# T1 只读强制：快照比对与权限裁决

## 前置

M3 已验收。开工前先跑这三条确认没坏，并把输出贴进报告：

    python3 tests/test_m3_flow.py
    python3 tests/test_m3_artifacts.py
    python3 tests/test_events.py

## 必读

1. reference/notes/M4-架构契约与分工.md 全文（重点第 3、4、5 节）
2. platform/gitops.py 的实际接口（ensure_baseline 返回的 Baseline 有哪些字段、_status_paths 怎么写的）
3. platform/host/acp.py 里 _decide_permission 与 permission_policy 的实际签名
4. platform/core/events.py 的 EventStore.transaction() 用法

## 允许改动的文件

platform/runner/snapshot.py、platform/runner/readonly.py、tests/test_m4_snapshot.py、tests/test_m4_readonly.py、tests/probes/logs/m4/（只放证据）

## 要做什么

### 1. platform/runner/snapshot.py

按契约第 4 节的签名实现 take_snapshot 与 diff_snapshots：

- 范围：git status --porcelain -uall 的逐行输出 + 工作区文件清单与内容 sha256。
- 忽略 .git 与 ignore_prefixes 指定的目录前缀；**不忽略**未跟踪文件，也不忽略 .gitignore 里忽略的文件。
- 单文件超过 max_bytes（默认 1048576）只记 bytes 与 mtime_ns，sha256 记 None，并把这几个路径放进 digest_skipped。
- 符号链接按链接目标路径记录，不跟随。
- diff_snapshots 返回 changed / added / removed / status_changed 四类，每项带路径与前后摘要；baseline_dirty 里的路径排除。
- 摘要相同（改了又改回来）不算差异。

### 2. platform/runner/readonly.py

- READONLY_LEVEL = "audit-readonly"，READONLY_LIMITATION = "尽力阻止、事后检测；不是安全边界"。
- SUBMIT_TITLE = "mcp__cafe-submit__submit_artifact"。
- is_platform_submit(title)：用 re.fullmatch 精确判定，**不许用子串匹配**。M3 的子串匹配是已知弱点，M4 必须换掉。
- readonly_policy(params)：只放行平台提交工具，其余返回 None（交给 AcpSession 落到默认拒绝）。
- edit_policy(params)：按契约第 7.3 节的表实现 edit 一列；auto / bypass 一律拒绝。
- mode_lock(session, mode)：尝试 session/set_mode，返回 {"supported": bool, "reason": str}。**Kimi 的 session/set_mode 形状至今未实测**，你必须真跑一次探测并把原始帧存到 tests/probes/logs/m4/；锁不上就返回 supported=False 并写明原因，不许假装锁住了。

### 3. 测试

tests/test_m4_snapshot.py 与 tests/test_m4_readonly.py，覆盖：

- 快照能抓住新增、修改、删除、未跟踪文件；
- 大文件只记大小且进 digest_skipped；
- 基线脏文件被排除；
- 改了又改回来不算差异；
- 符号链接不跟随；
- is_platform_submit 对 "mcp__cafe-submit__submit_artifact" 放行，对 "mcp__evil__submit_artifact"、"mcp__cafe-submit__submit_artifact_x"、"submit_artifact"、"mcp__cafe-submit__write_file" 一律拒绝；
- readonly_policy 对写文件请求返回 None。

## 验收

1. python3 tests/test_m4_snapshot.py 与 python3 tests/test_m4_readonly.py 全过。
2. M3 回归：tests/test_m3_flow.py、tests/test_m3_artifacts.py、tests/test_events.py 仍全过。
3. 报告里给出模式锁探测的一手证据（原始帧文件路径 + supported 的结论 + 原因）。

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
