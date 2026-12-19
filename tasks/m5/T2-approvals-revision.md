# T2 审批与 revision

## 前置

T1 已验收（`platform/control/commands.py` 可用，`control.commands.canonical_json` 可导入）。开工前先跑这五条并把输出贴进报告：

    python3 tests/test_m5_commands.py
    python3 tests/test_events.py
    python3 tests/test_m3_state.py
    python3 tests/test_m3_artifacts.py
    python3 tests/test_m4_gate_outbox.py

## 必读

1. reference/notes/M5-架构契约与分工.md 全文（重点第 5、6 节与**第 13 节全部**）
2. platform/control/commands.py（T1 的实现，你要调用它）
3. platform/core/events.py（EventStore、transaction、read_run、redact）
4. platform/runner/state.py（StateStore 的 get_run／list_stages／list_attempts）
5. platform/runner/artifacts.py（ArtifactStore.list_stage 与 artifact.json 的字段）
6. platform/runner/runner.py 里落 `binding.loaded`、`mustfix.gate.passed`、`mustfix.gate.blocked` 三处事件的代码（看 payload 的确切形状）
7. platform/flowpkg.py 的 workflow_hash

## 允许改动的文件

- platform/control/approvals.py
- platform/control/revision.py
- tests/test_m5_approvals.py

## 要做什么

### 1. platform/control/revision.py

revision 是**对目标当前状态取的指纹**（契约第 6 节与 13.3），不是自增计数器。

    from control.commands import canonical_json

    def _fingerprint(obj) -> str        # "sha256:" + sha256(canonical_json(obj))

    class RevisionReader:
        def __init__(self, events, data_dir)
        def run_revision(self, run_id) -> str
        def stage_revision(self, stage_id) -> str
        def binding_revision(self, binding_path) -> str
        def workflow_revision(self, flow_pkg, binding_path) -> str
        def current(self, target: dict, *, params: dict | None = None) -> str

口径（**一个字都不许自己改**）：

- **run_revision** = _fingerprint({workflow_hash, binding_sha256, status, stages})：
  - workflow_hash：runs 表的 workflow_hash（用 `StateStore.get_run` 读）。
  - binding_sha256：该 run 的事件里最后一条 `binding.loaded` 的 payload["binding"] 路径，对**该文件的字节**算 sha256（格式 `"sha256:"+hex`）；没有这条事件 → `"sha256:unknown"`；路径不存在或读不出来 → `"sha256:missing"`。
  - status：runs 表的 state。
  - stages：按 (node_id, stage_id) 升序，每个元素是 {node_id, attempt_ids, artifact_sha256s, gate_verdict}：
    - attempt_ids：`StateStore.list_attempts(stage_id)` 的 attempt_id 列表，升序。
    - artifact_sha256s：`ArtifactStore(data_dir).list_stage(stage_id)` 的条目，取 {artifact_id, name, sha256, bytes}，按 artifact_id 升序。
    - gate_verdict：`events.read_run(run_id)` 里属于这个 stage 的事件中，最后一条 `mustfix.gate.passed` → "passed"，最后一条 `mustfix.gate.blocked` → "blocked"，都没有 → "none"。（两条都有时取 seq 更大的那条。）
- **stage_revision** = _fingerprint({workflow_hash, binding_sha256, node_id, attempt_ids, artifact_sha256s, gate_verdict, state})，其中 workflow_hash 与 binding_sha256 取自它所属的 run（口径同上），state 取 stages 表的 state。
- **binding_revision(path)** = `"sha256:" + sha256(文件字节)`；文件不存在 → 抛 PlatformError(PRECONDITION_FAILED)。
- **workflow_revision(flow_pkg, binding_path)** = _fingerprint({workflow_hash: flowpkg.workflow_hash(pkg), binding_sha256: binding_revision(binding_path)})。
- **current(target, params)** 按 target["kind"] 分派：run → run_revision(target["id"])；stage → stage_revision；binding → binding_revision(target["id"])；workflow → workflow_revision(params["flow_pkg"], params["binding_path"])。
- run_id 或 stage_id 不存在 → 抛 PlatformError(PRECONDITION_FAILED)，**不许返回占位值**（占位只用于 binding_sha256 那一项）。
- 这个模块**只读**，不许写任何表、不许落任何事件。

### 2. platform/control/approvals.py

    class ApprovalStore:
        def __init__(self, events)
        def request(self, command: dict, *, ttl_seconds=1800, now=None) -> dict
        def approve(self, approval_id, *, actor: dict, now=None) -> dict
        def reject(self, approval_id, *, actor: dict, now=None) -> dict
        def check(self, command: dict, *, now=None) -> dict
        def mark_used(self, approval_id, *, now=None) -> dict
        def expire_due(self, *, now=None) -> list
        def get(self, approval_id) -> dict | None

**表**：`approvals`，建在 events 的同一个 platform.db 里，用 `events.transaction()`。列至少：approval_id（主键）、command_id、action_hash、expected_revision、approver（JSON）、state、created_at、expires_at、used_at、denied_reason。状态集合：`("pending", "granted", "denied", "used", "expired")`。

**request**：只接受 RISK 为 L2 且状态为 proposed 的命令，否则抛 PlatformError(PRECONDITION_FAILED)。同一个 command_id 已有 pending 行 → 直接返回那一行（幂等）。新建时 action_hash 与 expected_revision 取自命令，expires_at = now + ttl_seconds；ttl_seconds 必须是 1..86400 的整数，超范围抛 PlatformError(PRECONDITION_FAILED)。**不落事件**（契约 13.8）。返回 `{"ok": True, "approval": 行}`。

**approve**（返回 `{"ok": bool, "code": str, "approval": dict|None, "reason": str|None}`）：

1. approval_id 不存在 → `code="not_found"`。
2. **身份**：actor 必须是 `{"type","id"}` 且 actor["type"] == "human"；否则 → `code="actor_not_human"`，**落一条 `command.denied`**（payload 带 command_id、reason="actor_not_human"、actor_type），不改任何状态。
3. **禁止自批**：命令 requester.type == "human" 且 requester.id == actor["id"] → `code="self_approval"`，落 `command.denied`，不改状态。
4. 状态不是 pending → `code="already_decided"`（granted／denied／used）或 `code="expired"`。
5. 已过期（now > expires_at）→ 把审批置 expired、命令置 expired（同事务，落 `command.expired`），`code="expired"`。
6. 命令当前 action_hash 或 expected_revision 与审批行绑定的不一致 → `code="action_hash_mismatch"`，落 `command.denied`，**审批保持 pending**（不许消耗）。
7. 通过：审批置 granted（approver 记 actor），命令 `proposed → approved`，**同事务**落 `approval.granted` 与 `command.approved`。`code="granted"`。

**reject**：同样要求 human 身份（否则 actor_not_human + 落 command.denied）；状态必须 pending；通过则审批置 denied、命令 `proposed → rejected`，同事务落 `approval.denied` 与 `command.denied`。`code="rejected"`。

**check(command)**：返回 `{"ok": True, "approval": 行}` 或 `{"ok": False, "reason": …}`，reason 取值只允许：`no_approval`、`approval_not_granted`、`approval_expired`、`approval_already_used`、`action_hash_mismatch`、`approver_not_human`、`command_mismatch`（审批的 command_id 与命令不符）。检查顺序：有没有审批行 → 是不是这个命令的 → action_hash 与 expected_revision 是否仍一致 → 状态是否 granted → 是否已用过（used_at 有值）→ 是否过期 → approver.type 是否 human。**check 不改状态、不落事件**（过期由 expire_due 或执行器处理）。

**mark_used**：只有 granted 且未过期的行能置 used（used_at = now）；否则抛 PlatformError(PRECONDITION_FAILED)。同事务落 `approval.granted`？——**不许**：封闭清单里没有"审批被用掉"的事件，mark_used **不落事件**。

**expire_due**：把所有 state 为 pending 或 granted 且 expires_at < now 的行置 expired；若对应命令还不在终态，命令置 expired；同事务落 `command.expired`。返回被过期的 approval_id 列表。

**所有落盘的 approver／actor 都要过 `core.events.redact`。**

### 3. 审批事件的 payload（前端查看器依赖，必须照这个形状落）

`approval.granted` 与 `approval.denied` 的 payload 必须包含：

- `command_id`、`approval_id`、`action_hash`、`expected_revision`、`approver`（`{"type","id"}`，落盘前过 redact）、`reason`（拒绝时写原因）。

`command.approved`／`command.denied`／`command.conflict`／`command.expired`／`command.cancelled`／`command.executing`／`command.executed`／`command.failed` 的 payload 必须包含 `command_id` 与 `to_state`（**这条最要紧：查看器靠 `to_state` 判断命令现在停在哪个状态**——「未批准不许执行」时 `to_state` 仍是 `"proposed"`，不能写成 denied）。执行成功时 `command.executed` 的 payload 还要带 `run_id`（有的话）与 `result`。


## 验收

1. `python3 tests/test_m5_approvals.py` 全过。测试至少要覆盖：
   - revision：同一状态连算两次结果相同；键顺序不影响；改产物（新增一个 artifact.json、改 sha256、删一个）、加一个 attempt、改门禁事件（先 passed 后 blocked）、改 run 状态、改绑定文件内容、改工作流包内容——**每一种都必须让指纹变化**；只读、不落事件（事件数不变）。
   - revision：run 不存在抛 PlatformError；没有 binding.loaded 事件时 binding_sha256 是 sha256:unknown；绑定文件不存在时是 sha256:missing。
   - 审批：L2 提议后有 pending 行且不落事件；human 批准后 granted + 两条事件；助手身份批准被拒且落 command.denied、状态不变；自批被拒；重复批准 already_decided；action_hash 不一致时保持 pending。
   - 一次性：mark_used 之后再 check → approval_already_used。
   - 过期：ttl 到期后 approve → expired、命令 expired、落 command.expired；expire_due 能批量过期。
   - reject 路径：审批 denied、命令 rejected、两条事件。
   - command_mismatch：拿 A 命令的审批去 check B 命令。
2. 回归：前置的五条测试仍全过。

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
