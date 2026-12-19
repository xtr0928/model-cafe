# T4 M5 自验

## 前置

T1、T2、T3 已验收。开工前先跑这三条并把输出贴进报告：

    python3 tests/test_m5_commands.py
    python3 tests/test_m5_approvals.py
    python3 tests/test_m5_service.py

## 必读

1. reference/notes/M5-架构契约与分工.md 全文（重点第 0 节完成标志、第 10 节自验五步、第 13 节）
2. tests/m4_selfcheck.py 与 tests/m2_selfcheck.py（**只看写法**：五步结构、报告格式、退出码；**绝对不许运行它们**）
3. platform/control/ 四个模块的公开接口
4. reference/notes/M4-架构契约与分工.md 第 12 节（看主会话的验收记录怎么写）

## 允许改动的文件

- tests/m5_selfcheck.py
- tests/probes/logs/m5/（自验数据与报告）

## 要做什么

写 `tests/m5_selfcheck.py：五步，全过退出码 0，否则 1，报告写 `tests/probes/logs/m5/selfcheck.json`。**每一步都要落自己的证据文件**（帧、记录、结论），失败要写明原因与错误分类，**不许伪造通过**。

数据目录用 `tests/probes/logs/m5/selfcheck-data/`：默认**不清空**（只有显式 `--clean` 才清空），这样重复运行能看到历史。

### 第 1 步 未经批准不能执行 L2

用 `executors.register("run.start", 计数桩)` 注入桩。建一个 L2 命令（run.start，target kind=workflow），**直接调 execute** → 必须不执行、命令留在 proposed、事件里有 `command.denied`。然后人类批准（actor type=human，id 与 requester 不同）→ execute → 桩的调用次数**恰好 1**，命令 executed。断言事件序列里有 command.proposed → approval.granted → command.approved → command.executing → command.executed。

### 第 2 步 目标变了旧批准失效

同一个已批准但**尚未执行**的 L2 命令，分别做三种改动后调 execute，每种都必须**不执行**（桩调用次数不变）、命令置 `conflict`、事件里有 `command.conflict`：

1. 改产物：在临时 data_dir 的 `artifacts/` 里新增一个 `artifact.json`（stage_id 指向这个 run 的某个 stage）；
2. 改绑定：往绑定文件末尾追加一个空行（内容变了，sha256 就变了）；
3. 改工作流哈希：往工作流包里加一个文件并重算清单（用 `flowpkg.write_manifest`），让 `workflow_hash` 变。

三种都要**各自独立**验证（每次从干净状态重来），并把"改动前后的 revision 值"写进证据。

### 第 3 步 重复命令不产生第二次执行

- 同 command_id ＋ 同请求体再 propose 一次 → 返回 duplicate，桩调用次数仍是 1；
- 同 command_id ＋ 异请求体 → 返回 conflict，落 `command.conflict`，桩调用次数仍是 1；
- 执行计数**恰好 1**。

### 第 4 步 审批一次性、过期与身份

- 用过的审批：执行成功后再调一次 execute → 不得二次执行（幂等返回原命令，桩计数不变）；另外手工构造"审批已 used"的情形让 check 返回 approval_already_used。
- 过期的审批：ttl 设 1 秒，等过期后 execute → 命令置 `expired`、落 `command.expired`、不执行。
- 助手身份：actor.type = "assistant" 去 approve → 被拒（actor_not_human），落 `command.denied`，审批与命令状态都不变。
- 自批：requester 与 approver 都是 human 且 id 相同 → 被拒（self_approval）。

### 第 5 步 审计与边界

- 事件齐全：把第 1–4 步产生的所有命令的事件类型列出来，必须都在封闭清单内（13 个），不许有清单外的类型。
- 密钥样式扫描：把 commands 表、approvals 表、所有事件的全文本扫一遍，不许出现 `sk-` 开头的长串、`Bearer ` 之后的串、以及任何 `token=`／`api_key=` 形式的值。**扫到就判失败**（用正则，和 `core/events.py` 里的 _SK_RE／_BEARER_RE 同口径）。
- 控制面只监听 127.0.0.1：起一次 `command serve` 在空闲端口，用 socket 连 127.0.0.1 成功、连本机另一个网卡的地址失败；host 传 0.0.0.0 时拒绝启动。
- 真实的 run.start：另外跑**一次真实**的 `run.start`，`max_stages=0`（不起 harness、不花额度），target 是 `examples/flow-packages/plan-review-fix`，project 用一个临时 git 仓库；断言命令 executed、命令记录里有 run_id、runs 表里有这个 run 且状态是终态。这一步证明执行器不是空壳。

## 验收

1. `python3 tests/m5_selfcheck.py` 五步全过、退出码 0、报告落盘。
2. 报告里每一步都有证据文件路径与关键断言的实际值（不许只写"通过"）。
3. **不许运行 tests/m3_selfcheck.py 与 tests/m4_selfcheck.py**。

## 通用约束（完整版见 M5 契约第 1 节与第 13 节）

1. 零依赖：只用 Python 3.13 标准库，禁止 pip install 与第三方 import。
2. 不操作网页（不要打开浏览器）；需要联网时用 HTTPS_PROXY=http://127.0.0.1:7890。
3. 不编造字段、版本号或数字；不确定就写 TODO 并在报告里说明。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里。
5. **只创建或修改本任务书「允许改动的文件」一栏列出的文件**。
6. 不做 git 提交或推送；git 操作只在临时目录里做。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。
8. 导入约定：把 platform/ 放进 sys.path，用 core.events、core.errors、control.commands 这样导入。**禁止创建 platform/__init__.py**（会遮蔽标准库 platform）。
9. 不得破坏已验收模块的行为。
10. **不许跑 tests/m3_selfcheck.py 与 tests/m4_selfcheck.py**（任何参数都不许）。只跑本任务书点名的测试。
11. 小步落盘：每写完一块就写文件，不要攒一大段一次性写。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。报告里不得出现任何密钥值。
