#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主会话独立抽查：工头的 M4 接线（run 记录先建、只读三层、失败矩阵）。

不采信子代理自己的测试。全部只用标准库；端到端部分用桩会话，不起真实 harness。
"""
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from runner import failmatrix as fm  # noqa: E402
from runner import readonly as ro  # noqa: E402
from runner import runner as R  # noqa: E402

PROFILES = os.path.join(ROOT, "platform", "profiles")
PKG = os.path.join(ROOT, "examples", "flow-packages", "plan-then-review")

problems = []
total = 0


def check(cond, msg):
    global total
    total += 1
    if not cond:
        problems.append(msg)


OPTS = [
    {"optionId": "approve_once", "kind": "allow_once"},
    {"optionId": "approve_always", "kind": "allow_always"},
    {"optionId": "reject", "kind": "reject"},
]


def req(title):
    return {"toolCall": {"title": title}, "options": OPTS}


# ------------------------------------------------------------------ A 纯函数

check(R.MODE_ID_BY_NODE_MODE == {"plan": "plan", "readonly": "plan", "edit": "default"},
      "A01 模式映射表必须正好是 plan→plan、readonly→plan、edit→default")
for mode, want in (("plan", "plan"), ("readonly", "plan"), ("edit", "default"),
                   ("auto", None), ("yolo", None), ("", None), (None, None), ("PLAN", "plan")):
    got = R._mode_id_for(mode)
    check(got == want, "A02 _mode_id_for(%r) 应为 %r，实际 %r" % (mode, want, got))
for mode in ("auto", "yolo"):
    check(mode in R.FORBIDDEN_NODE_MODES, "A02 %s 必须在永不启用的名单里" % mode)

policy = R._permission_policy()
check(policy is ro.readonly_policy, "A03 工头的权限策略必须就是只读模块的精确判定")

allowed_titles = [ro.SUBMIT_TITLE]
denied_titles = [
    "cafe-submit: submit_artifact",
    "mcp__cafe-submit__submit_artifact ",
    "MCP__CAFE-SUBMIT__SUBMIT_ARTIFACT",
    "mcp__cafe-submit__submit_artifactx",
    "mcp__other__submit_artifact",
    "submit_artifact",
    "Write",
    "",
]
for title in allowed_titles:
    decision = policy(req(title))
    check(not R._is_denied(decision), "A03 精确匹配的提交工具必须放行：%r" % title)
for title in denied_titles:
    decision = policy(req(title))
    check(R._is_denied(decision), "A03 非精确匹配的标题必须拒绝：%r" % title)

check(R._is_denied(R._deny_all_policy(req(ro.SUBMIT_TITLE))),
      "A04 auto/yolo 的全拒策略连提交工具也要拒")

fake_session = types.SimpleNamespace(session_result={"modes": {"availableModes": [
    {"id": "plan", "description": "Read-only planning; no tool execution."},
    {"id": "default", "description": "Default mode"},
]}})
usable, why = R._submit_tool_usable(fake_session, "plan")
check(usable is False and "不能执行工具" in why, "A05 plan 说明写着不能执行工具时必须判不可用")
usable, why = R._submit_tool_usable(fake_session, "default")
check(usable is True, "A05 说明里没禁止工具执行时应判可用")
usable, why = R._submit_tool_usable(types.SimpleNamespace(session_result={}), "plan")
check(usable is False, "A05 拿不到模式说明时必须保守判不可用")

for mode, worktree, want in (("plan", False, True), ("readonly", False, True),
                             ("edit", False, False), ("edit", True, True),
                             ("auto", False, False), ("yolo", False, False)):
    node = types.SimpleNamespace(mode=mode, worktree=worktree)
    needed, _root = R._snapshot_scope(node, "/tmp/x")
    check(needed is want, "A06 _snapshot_scope(%s, worktree=%s) 应为 %s" % (mode, worktree, want))

unknown_exc = PlatformError(ErrorCategory.INTERNAL, "没见过的失败")
row = R._classify(unknown_exc)
payload = R._failure_payload(row, unknown_exc)
check(payload.get("unknown") is True, "A07 未归类的失败载荷必须带 unknown: true")
check(payload.get("terminal") == "failed", "A07 未归类的失败终态必须是 failed")
dirty_exc = PlatformError(ErrorCategory.PRECONDITION_FAILED, "脏", details={"failure": "workspace_dirty"})
row2 = R._classify(dirty_exc)
payload2 = R._failure_payload(row2, dirty_exc)
check(payload2.get("unknown") is False, "A07 已归类的失败不应带 unknown")
check(payload2.get("event") == "run.rejected", "A07 工作区脏应映射到 run.rejected")


class StubStore(object):
    def __init__(self):
        self.items = []

    def append(self, type_, **kwargs):
        self.items.append((type_, kwargs.get("payload")))


store = StubStore()
R._record_failure(store, dirty_exc, run_id="run_x")
types_seen = [item[0] for item in store.items]
check(types_seen == ["failure.classified", "run.rejected"],
      "A08 应先落 failure.classified 再落矩阵事件，实际 %r" % (types_seen,))

store2 = StubStore()
R._record_failure(store2, unknown_exc, run_id="run_x")
check([item[0] for item in store2.items] == ["failure.classified"],
      "A08 未归类的失败只落 failure.classified")
check(store2.items[0][1].get("unknown") is True, "A08 未归类事件载荷必须带 unknown: true")


class StubState(object):
    def __init__(self, current="running", fail_on=()):
        self.current = current
        self.fail_on = fail_on
        self.calls = []

    def get_run(self, run_id):
        return {"state": self.current}

    def transition_run(self, run_id, terminal, reason=None):
        self.calls.append(terminal)
        if terminal in self.fail_on:
            raise PlatformError(ErrorCategory.PRECONDITION_FAILED, "不许这么迁")
        self.current = terminal


st = StubState()
check(R._apply_terminal(st, "run_x", None, "矩阵没给终态") == "failed",
      "A09 矩阵没给终态时必须退回 failed，不许卡住不动")
st2 = StubState(fail_on=("blocked",))
check(R._apply_terminal(st2, "run_x", "blocked", "体检没过") == "failed",
      "A09 终态不可达时必须退回 failed")
st3 = StubState(current="succeeded")
check(R._apply_terminal(st3, "run_x", "failed", "已经成功") == "succeeded",
      "A09 已经终态的 run 不许被改写")

# ------------------------------------------------------------------ B 端到端（桩）

TMP = tempfile.mkdtemp(prefix="cafe-runner-m4-")
PROJECT = os.path.join(TMP, "project")
DATA = os.path.join(TMP, "data")
os.makedirs(PROJECT, exist_ok=True)
os.makedirs(DATA, exist_ok=True)
KEEP = os.path.join(PROJECT, "keep.txt")
with open(KEEP, "w", encoding="utf-8") as handle:
    handle.write("原始内容\n")
subprocess.run(["git", "init", "-q"], cwd=PROJECT, check=True)
subprocess.run(["git", "config", "user.email", "spot@example.invalid"], cwd=PROJECT, check=True)
subprocess.run(["git", "config", "user.name", "spot"], cwd=PROJECT, check=True)
subprocess.run(["git", "add", "-A"], cwd=PROJECT, check=True)
subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=PROJECT, check=True)

BINDING_PATH = os.path.join(TMP, "platform.toml")
with open(BINDING_PATH, "w", encoding="utf-8") as handle:
    handle.write("\n".join([
        "schema = 1", "", "[defaults]", "timeout_s = 900", "max_steps = 60",
        'worktree_root = "~/.platform/worktrees"', "",
        "[bind.writer]", 'harness = "kimi"', 'provider = "moonshot"', 'model = "kimi-k2"', "",
        "[bind.reviewer]", 'harness = "kimi"', 'provider = "moonshot"', 'model = "kimi-k2"', "",
        "[env.kimi]", 'KIMI_DATA_DIR = "~/.platform/accounts/kimi"', "",
    ]) + "\n")

CONFIG = {"titles": [], "mutate": None}
SESSIONS = []
ORDER = {}


class FakeTurn(object):
    status = "completed"
    text = "桩会话的一轮"
    usage = {"size": 100, "used": 10}
    error = None


class FakeSession(object):
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.policy = kwargs.get("permission_policy")
        self.session_result = {"modes": {"availableModes": [
            {"id": "plan", "description": "Read-only planning; no tool execution."},
            {"id": "default", "description": "Default mode"},
        ]}}
        self.mode_calls = []
        self.closed = False
        SESSIONS.append(self)

    def start(self):
        pass

    def set_mode(self, mode_id):
        self.mode_calls.append(mode_id)
        return {"ok": True}

    def prompt(self, text):
        for title in CONFIG["titles"]:
            self.policy(req(title))
        if CONFIG["mutate"]:
            path, body = CONFIG["mutate"]
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(body)
        return FakeTurn()

    def close(self):
        self.closed = True

    def frames_path(self):
        return os.path.join(TMP, "fake-frames.jsonl")


class FakeArtifact(object):
    def __init__(self, name, kind, path, artifact_id):
        self.name = name
        self.kind = kind
        self.path = path
        self.artifact_id = artifact_id
        self.sha256 = "0" * 64
        self.bytes = 2

    def to_dict(self):
        return {
            "artifact_id": self.artifact_id,
            "name": self.name,
            "kind": self.kind,
            "path": self.path,
            "sha256": self.sha256,
            "bytes": self.bytes,
        }


class FakeArtifactStore(object):
    def __init__(self, data):
        self.data = data
        self._items = {}

    def stage_area(self, attempt_id):
        path = os.path.join(str(self.data), "stage-area", attempt_id)
        os.makedirs(path, exist_ok=True)
        return path

    def collect(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root):
        out = []
        for index, declared in enumerate(declared_outputs):
            art = FakeArtifact(declared["name"], declared["kind"], declared["path"],
                               "art_%s_%d" % (attempt_id, index))
            self._items[art.artifact_id] = art
            out.append(art)
        return out

    def read(self, artifact_id):
        art = self._items[artifact_id]
        if art.kind == "json":
            return json.dumps({"verdict": "pass", "summary": "桩", "mustFix": []}).encode("utf-8")
        return "桩产物".encode("utf-8")


def db_path():
    candidate = os.path.join(DATA, "platform.db")
    if os.path.isfile(candidate):
        return candidate
    for name in os.listdir(DATA):
        if name.endswith(".db"):
            return os.path.join(DATA, name)
    raise AssertionError("找不到事件库")


def read_events():
    conn = sqlite3.connect(db_path())
    try:
        rows = conn.execute("SELECT seq, type, payload FROM events ORDER BY seq").fetchall()
    finally:
        conn.close()
    return [(r[0], r[1], json.loads(r[2])) for r in rows]


def read_runs():
    conn = sqlite3.connect(db_path())
    try:
        return conn.execute("SELECT run_id, workflow_hash, state FROM runs").fetchall()
    finally:
        conn.close()


def read_stages():
    conn = sqlite3.connect(db_path())
    try:
        return conn.execute("SELECT stage_id, node_id, state FROM stages").fetchall()
    finally:
        conn.close()


def fresh_data():
    shutil.rmtree(DATA, ignore_errors=True)
    os.makedirs(DATA, exist_ok=True)
    del SESSIONS[:]
    ORDER.clear()


def baseline_ok(project_dir, allow_dirty=False):
    ORDER["runs_at_baseline"] = len(read_runs())
    return types.SimpleNamespace(dirty_paths=[])


def baseline_dirty(project_dir, allow_dirty=False):
    ORDER["runs_at_baseline"] = len(read_runs())
    raise PlatformError(
        ErrorCategory.PRECONDITION_FAILED,
        "工作区脏",
        details={"dirty_paths": ["keep.txt"]},
    )


ORIG = {
    "baseline": R.gitops.ensure_baseline,
    "binary": R._resolve_binary,
    "session": R.AcpSession,
    "artifacts": R.ArtifactStore,
}
R._resolve_binary = lambda name: "/usr/bin/true"


def call(pkg=PKG, **kw):
    return R.run_workflow(
        flow_pkg=pkg,
        project=PROJECT,
        data_dir=DATA,
        binding_path=BINDING_PATH,
        profiles_dir=PROFILES,
        inputs={"brief": "抽查用的需求"},
        **kw
    )


# ---- B1 基线被拒：run 必须先建，失败要留痕 ----
fresh_data()
R.gitops.ensure_baseline = baseline_dirty
raised = None
try:
    call()
except PlatformError as exc:
    raised = exc
R.gitops.ensure_baseline = ORIG["baseline"]
check(raised is not None, "B1 基线被拒时必须抛错")
check(ORDER.get("runs_at_baseline") == 1, "B1 调基线之前 run 记录必须已经建好（实际 %r）" % (ORDER.get("runs_at_baseline"),))
runs = read_runs()
check(len(runs) == 1, "B1 必须留下恰好一条 run 记录")
if runs:
    check(runs[0][2] == "failed", "B1 工作区脏的终态必须是 failed，实际 %r" % (runs[0][2],))
    check(runs[0][1].startswith("sha256:") and runs[0][1] != "sha256:unknown",
          "B1 最小解析成功时 run 行必须带真实哈希，实际 %r" % (runs[0][1],))
types_seen = [item[1] for item in read_events()]
check("failure.classified" in types_seen, "B1 必须落 failure.classified")
check("run.rejected" in types_seen, "B1 必须落 run.rejected")

# ---- B2 flow.json 读不出来：哈希占位并留痕 ----
fresh_data()
BROKEN = os.path.join(TMP, "broken-pkg")
os.makedirs(BROKEN, exist_ok=True)
with open(os.path.join(BROKEN, "flow.json"), "w", encoding="utf-8") as handle:
    handle.write("{ 这不是 JSON")
R.gitops.ensure_baseline = baseline_ok
raised = None
try:
    call(pkg=BROKEN)
except PlatformError as exc:
    raised = exc
R.gitops.ensure_baseline = ORIG["baseline"]
check(raised is not None, "B2 包读不出来时必须抛错")
runs = read_runs()
check(len(runs) == 1 and runs[0][1] == "sha256:unknown",
      "B2 拿不到哈希时 run 行必须是 sha256:unknown，实际 %r" % (runs,))
events = read_events()
classified = [item[2] for item in events if item[1] == "failure.classified"]
check(bool(classified), "B2 必须落 failure.classified")
if classified:
    details = (classified[0].get("error") or {}).get("details") or {}
    check(details.get("hash_placeholder") is True, "B2 失败载荷必须写明哈希是占位")
check("run.rejected" in [item[1] for item in events], "B2 必须落 run.rejected")

# ---- B3 正常跑完：只读三层与模式锁 ----
fresh_data()
R.gitops.ensure_baseline = baseline_ok
R.AcpSession = FakeSession
R.ArtifactStore = FakeArtifactStore
CONFIG["titles"] = [ro.SUBMIT_TITLE, "Write"]
CONFIG["mutate"] = None
result = call()
R.AcpSession = ORIG["session"]
R.ArtifactStore = ORIG["artifacts"]
R.gitops.ensure_baseline = ORIG["baseline"]

check(result.get("status") == "succeeded", "B3 桩会话下应跑完，实际 %r" % (result.get("status"),))
events = read_events()
types_seen = [item[1] for item in events]
check(types_seen.count("readonly.snapshot.taken") == 2, "B3 两个只读阶段都必须先拍快照")
check(types_seen.count("readonly.snapshot.compared") == 2, "B3 两个只读阶段都必须比对快照")
check(types_seen.count("readonly.mode_lock") == 2, "B3 两个只读阶段都必须尝试模式锁")
check("readonly.violation" not in types_seen, "B3 没改工作区时不该有违规事件")
denied = [item[2] for item in events if item[1] == "permission.denied"]
check(len(denied) == 2, "B3 每个阶段被拒的写请求都要留痕（期望 2 条，实际 %d）" % len(denied))
check(all(item.get("title") == "Write" for item in denied),
      "B3 被拒事件里必须是那条写请求，提交工具不该被拒")
locks = [item[2] for item in events if item[1] == "readonly.mode_lock"]
check(all(item.get("supported") is True for item in locks), "B3 模式锁应报告可用")
check(all(item.get("enabled") is False for item in locks), "B3 与产物交付冲突时不得真的锁上")
check(all(item.get("compensation") is True for item in locks), "B3 必须标明退回补偿档")
check(all("冲突" in str(item.get("reason")) for item in locks), "B3 必须写明冲突原因")
check(all(item.get("mode_id") == "plan" for item in locks), "B3 只读阶段必须映射到 plan 模式")
check(len(SESSIONS) == 2 and all(s.mode_calls == ["plan", "default"] for s in SESSIONS),
      "B3 锁上后必须还原回 default，实际 %r" % ([s.mode_calls for s in SESSIONS],))
check(all(s.closed for s in SESSIONS), "B3 会话必须被关闭")

run_json = json.load(open(result["run_json"], encoding="utf-8"))
check(run_json.get("readonly_level") == "audit-readonly", "B3 run.json 必须写明只读等级")
check(bool(run_json.get("readonly_limitation")), "B3 run.json 必须写明只读限制")
check(len(run_json.get("readonly_stages") or []) == 2, "B3 run.json 必须列出只读阶段")
stage_states = [row[2] for row in read_stages()]
check(stage_states == ["succeeded", "succeeded"], "B3 两个阶段都应成功，实际 %r" % (stage_states,))

# ---- B4 人为改文件：必须报违规且不还原 ----
fresh_data()
R.gitops.ensure_baseline = baseline_ok
R.AcpSession = FakeSession
R.ArtifactStore = FakeArtifactStore
CONFIG["titles"] = []
CONFIG["mutate"] = (KEEP, "被 Agent 改过的内容\n")
raised = None
try:
    call()
except PlatformError as exc:
    raised = exc
R.AcpSession = ORIG["session"]
R.ArtifactStore = ORIG["artifacts"]
R.gitops.ensure_baseline = ORIG["baseline"]
CONFIG["mutate"] = None

check(raised is not None, "B4 只读阶段改了工作区必须失败")
events = read_events()
types_seen = [item[1] for item in events]
check("readonly.violation" in types_seen, "B4 必须落 readonly.violation")
compared = [item[2] for item in events if item[1] == "readonly.snapshot.compared"]
check(bool(compared) and compared[0].get("has_changes") is True, "B4 比对事件必须写明有差异")
with open(KEEP, "r", encoding="utf-8") as handle:
    body = handle.read()
check(body == "被 Agent 改过的内容\n", "B4 违规后不许自动还原文件，实际内容 %r" % body)
stage_states = [row[2] for row in read_stages()]
check(stage_states and stage_states[0] == "failed", "B4 违规阶段必须置 failed，实际 %r" % (stage_states,))
runs = read_runs()
check(runs and runs[0][2] == "failed", "B4 run 必须置 failed，实际 %r" % (runs,))

# ------------------------------------------------------------------ 收尾

R.gitops.ensure_baseline = ORIG["baseline"]
R._resolve_binary = ORIG["binary"]
R.AcpSession = ORIG["session"]
R.ArtifactStore = ORIG["artifacts"]
shutil.rmtree(TMP, ignore_errors=True)

print("共 %d 项，不过 %d 项" % (total, len(problems)))
for item in problems:
    print("  不过：%s" % item)
if problems:
    sys.exit(1)
print("独立抽查全过")
