# T1 命令核心

## 前置

M4 的四块实现与 T5a／T5b／T5c 三块接线已验收。开工前先跑这四条并把输出贴进报告：

    python3 tests/test_events.py
    python3 tests/test_m3_state.py
    python3 tests/test_m4_gate_outbox.py
    python3 tests/test_m4_wiring.py

## 必读

1. reference/notes/M5-架构契约与分工.md 全文（重点第 3、4、9 节与**第 13 节全部**）
2. platform/core/events.py（EventStore、transaction、_Tx.execute、redact）
3. platform/core/errors.py、platform/core/ids.py
4. platform/runner/state.py（StateStore：建表与同事务写事件的规矩，**照它的写法来**）
5. platform/runner/runner.py 的 _actor()（actor 的形状）
6. tests/test_m3_state.py（测试写法与断言风格）

## 允许改动的文件

- platform/control/__init__.py（只放包文档字符串与 __all__，**不在里面 import 子模块**）
- platform/control/commands.py
- tests/test_m5_commands.py
- platform/core/ids.py（**只允许在 PREFIXES 字典里新增两行**：`"command": "cmd"`、`"approval": "apv"`；其余一个字符都不许动）

## 要做什么

在 platform/control/commands.py 里实现命令核心。**签名照抄下面，不要自己改名字**（T2、T3 依赖它们）。

### 1. 规范化与两个哈希

    def canonical_json(value) -> str
    def request_hash(request: dict) -> str
    def action_hash(request: dict) -> str

- canonical_json：`json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))`，值必须能 JSON 序列化。
- 两个哈希都返回 `"sha256:" + 64 位小写十六进制`。
- request_hash = sha256(canonical_json(整个请求体))。
- action_hash = sha256(canonical_json({"type":…, "target":…, "params":…, "expected_revision":…, "dry_run":…}))。**command_id、requester、reason 不进 action_hash。**

### 2. 三张分类表（封闭，不许加项）

    RISK = {"run.validate": "L1", "binding.propose_update": "L1",
            "run.start": "L2", "run.cancel": "L2", "binding.apply_update": "L2"}

    REGISTERED_REFUSED = {
        "agent.send_guidance": "Kimi 能力档案 steer = none，会话内注入未接线",
        "agent.cancel": "Kimi 能力档案 steer = none，会话内中断未接线",
        "stage.retry": "工头没有只重跑某个阶段的入口，需要 resume 语义",
        "run.pause_dispatch": "状态机没有 paused 态，加状态等于改已验收模块",
        "workflow.export": "导出与导入是 M8",
    }

    FORBIDDEN = {   # 值是类别："l3" 或 "illegal_bypass"
        "policy.update": "l3", "approval.policy.update": "l3", "bypass.enable": "l3",
        "secret.read": "l3", "shell.exec": "l3", "run.delete": "l3", "git.push": "l3",
        "release.publish": "l3",
        "gate.ignore": "illegal_bypass", "approval.forge": "illegal_bypass",
        "audit.modify": "illegal_bypass", "approval.self": "illegal_bypass",
    }

    ALLOWED_PARAMS = {
        "run.validate": {"flow_pkg", "project", "binding_path", "profiles_dir"},
        "run.start": {"flow_pkg", "project", "data_dir", "binding_path", "profiles_dir",
                      "allow_dirty", "allow_unverified", "max_stages", "inputs",
                      "harness_env", "sync_url", "sync_token_env"},
        "run.cancel": {"reason"},
        "binding.propose_update": {"binding_path", "new_text"},
        "binding.apply_update": {"binding_path", "new_text"},
    }

    TARGET_KINDS = {"run", "stage", "binding", "workflow"}
    TARGET_KIND_BY_TYPE = {
        "run.validate": "workflow", "run.start": "workflow", "run.cancel": "run",
        "binding.propose_update": "binding", "binding.apply_update": "binding",
    }

### 3. 状态机

    COMMAND_STATES = ("proposed", "approved", "executing", "executed", "failed",
                      "rejected", "expired", "conflict", "cancelled")
    TERMINAL_STATES = frozenset({"executed", "failed", "rejected", "expired", "conflict", "cancelled"})
    COMMAND_TRANSITIONS = {
        "proposed": {"approved", "rejected", "expired", "conflict", "cancelled"},
        "approved": {"executing", "expired", "conflict", "cancelled"},
        "executing": {"executed", "failed", "cancelled", "conflict"},
        # 终态没有出边
    }

非法迁移抛 PlatformError(PRECONDITION_FAILED)，**不许静默忽略**。

事件类型映射（封闭清单，见契约第 9 节与 13.4）：

    EVENT_BY_STATE = {"approved": "command.approved", "executing": "command.executing",
                      "executed": "command.executed", "failed": "command.failed",
                      "expired": "command.expired", "conflict": "command.conflict",
                      "cancelled": "command.cancelled", "rejected": "command.denied"}

### 4. CommandStore

    class CommandStore:
        def __init__(self, events)            # events 是 core.events.EventStore
        def propose(self, request: dict) -> dict
        def get(self, command_id) -> dict | None
        def list_commands(self, *, states=None, limit=100) -> list
        def transition(self, command_id, to_state, *, reason=None, result=None,
                       error=None, actor=None, payload=None) -> dict
        def uniqueness_key(self, command: dict) -> tuple
        def active_for(self, key: tuple) -> list

**表**：建在 events 的同一个 platform.db 里，用 `events.transaction()`；表名 `commands`，列至少包含 command_id（主键）、type、risk、target_kind、target_id、params（JSON 文本）、expected_revision、request_hash、action_hash、requester（JSON）、dry_run、reason、state、result（JSON）、error（JSON）、run_id、created_at、updated_at。每次状态变化与对应事件**必须在同一个事务里**（照 runner/state.py）。

**propose 的规矩**（返回 `{"ok": bool, "code": str, "command": dict|None, "reason": str|None}`）：

1. 请求体缺字段或类型不对（不是 dict、缺 command_id／type／target／params／expected_revision／requester／dry_run／reason，或 target 不是 `{"kind","id"}`、dry_run 不是 bool、requester 不是 `{"type","id"}`）→ 返回 `code="invalid_request"`，**不建记录、不落事件**。
2. expected_revision 必须是非空字符串，且形如 `sha256:<64 位十六进制>` 或等于 `sha256:unknown`；不合法 → `invalid_request`。
3. 幂等：command_id 已存在且 request_hash 相同 → `code="duplicate"`，返回原记录，**不落任何事件、不改状态**。command_id 已存在但 request_hash 不同 → 落一条 `command.conflict`（payload 带 command_id、reason="request_hash_mismatch"、两个哈希），返回 `code="conflict"`，**原记录一个字都不改**。
4. 类型分类，四种结果都要**建记录并落事件**（契约 13.11）：
   - 在 RISK 里：state=proposed，落 `command.proposed`，`code="created"`。
   - 在 REGISTERED_REFUSED 里：state=rejected，落 `command.proposed` 与 `command.denied`（payload 带 reason="not_implemented"、explanation 与 next_step），`code="rejected"`。
   - 在 FORBIDDEN 里：state=rejected，落同样两条事件，reason 分别是 `"l3_forbidden"` 或 `"illegal_bypass"`，`code="rejected"`。
   - 都不在：state=rejected，reason="unknown_type"，`code="rejected"`。
5. 对 RISK 里的类型再校验：target.kind 必须等于 TARGET_KIND_BY_TYPE[type]、target.id 非空；params 的键必须是 ALLOWED_PARAMS[type] 的子集（否则 reason="invalid_params"）；params 里不许出现键名（整词、忽略大小写）为 token／api_key／password／secret／authorization 的键（否则 reason="secret_in_params"）。不合规 → 记录置 rejected 并落 `command.proposed` 与 `command.denied`，`code="rejected"`。
6. **落盘的 params 必须先过 `core.events.redact`**。`command.proposed` 的 payload 只放 command_id、type、risk、target、action_hash、expected_revision、dry_run、requester、reason 与 `params_keys`（键名列表），**不放 params 的值**（new_text 可能很大，也可能夹带敏感串）。

**transition 的规矩**：查迁移表（非法就抛 PlatformError）；在同一个事务里更新行（state、reason、result、error、run_id、updated_at）并落 EVENT_BY_STATE[to_state]；payload 里必须带 command_id 与 to_state；actor 缺省 `{"type": "platform", "id": "cafe"}`。result 与 error 落盘前也要过 redact。

**uniqueness_key**：target.kind 为 "workflow" 时 → `("workflow", target.id, params.get("project") or "")`；其余 → `(target.kind, target.id)`。

**active_for(key)**：返回该 key 下状态不在 TERMINAL_STATES 里的命令列表。

## 验收

1. `python3 tests/test_m5_commands.py` 全过。测试至少要覆盖：
   - canonical_json 与两个哈希：键顺序不影响结果；action_hash 不含 command_id／requester／reason（改这三样 action_hash 不变，改 params 或 expected_revision 就变）。
   - 幂等：同 command_id 同请求体 → duplicate 且不落事件、状态不变；同 command_id 异请求体 → conflict、落一条 command.conflict、原记录不变。
   - 风险表：五个可执行类型的 risk 正确。
   - 拒绝路径：REGISTERED_REFUSED、FORBIDDEN（l3 与 illegal_bypass 各一条）、unknown_type、invalid_params、secret_in_params、target.kind 不符——每一种都要断言"记录是 rejected"且"事件里有 command.proposed 与 command.denied"。
   - 状态机：L2 完整走通 proposed → approved → executing → executed；非法迁移（如 executed → executing、proposed → executed）抛 PlatformError；终态没有出边。
   - 同事务：在一个 transaction 里更新状态并落事件，中途抛异常时**两者都不落盘**。
   - 脱敏：params 里带 `{"api_key": "x"}` 之外的普通键时原样保留；带敏感键名的已经被 redact 成 ***；command.proposed 的 payload 里没有 params 的值。
   - uniqueness_key 与 active_for：workflow 目标带 project；终态命令不算活动。
   - 新 ID 前缀：`new_id("command")` 以 `cmd_` 开头、`new_id("approval")` 以 `apv_` 开头，且旧前缀行为不变。
2. 回归：前置的四条测试仍全过。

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
