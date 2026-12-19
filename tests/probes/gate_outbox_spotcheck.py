#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主会话独立抽查：mustFix 门禁接线与 outbox（对着真实 server.py 跑）。

不采信子代理自己的测试。全部只用标准库。
A 部分用桩会话跑真实示例包；B 部分起真实的 Model Cafe 服务端验 outbox。
"""
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import types
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner import runner as R  # noqa: E402
from sync.outbox import Outbox  # noqa: E402
from sync.transport import HttpTransport, TransportError, TransportTimeout  # noqa: E402

PROFILES = os.path.join(ROOT, "platform", "profiles")
PKG_GATE = os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix")
PKG_NOGATE = os.path.join(ROOT, "examples", "flow-packages", "plan-then-review")

problems = []
total = 0


def check(cond, msg):
    global total
    total += 1
    if not cond:
        problems.append(msg)


# ------------------------------------------------------------------ A 门禁接线

TMP = tempfile.mkdtemp(prefix="cafe-gate-spot-")
PROJECT = os.path.join(TMP, "project")
DATA = os.path.join(TMP, "data")
os.makedirs(PROJECT, exist_ok=True)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(PROJECT, "keep.txt"), "w", encoding="utf-8") as handle:
    handle.write("原始\n")
subprocess.run(["git", "init", "-q"], cwd=PROJECT, check=True)
subprocess.run(["git", "config", "user.email", "spot@example.invalid"], cwd=PROJECT, check=True)
subprocess.run(["git", "config", "user.name", "spot"], cwd=PROJECT, check=True)
subprocess.run(["git", "add", "-A"], cwd=PROJECT, check=True)
subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=PROJECT, check=True)

BINDING_PATH = os.path.join(TMP, "platform.toml")
lines = ["schema = 1", "", "[defaults]", "timeout_s = 900", "max_steps = 60",
         'worktree_root = "~/.platform/worktrees"', ""]
for role in ("writer", "reviewer", "fixer", "verifier"):
    lines += ["[bind.%s]" % role, 'harness = "kimi"', 'provider = "moonshot"',
              'model = "kimi-k2"', ""]
lines += ["[env.kimi]", 'KIMI_DATA_DIR = "~/.platform/accounts/kimi"', ""]
with open(BINDING_PATH, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")

CONFIG = {
    "review": {"verdict": "needs_revision", "summary": "有问题",
               "mustFix": [
                   {"location": "a", "problem": "p1", "requirement": "r1"},
                   {"location": "b", "problem": "p2", "requirement": "r2"},
               ]},
    "fix_mode": "all",
    "verdict_mode": "all_closed",
    "seen_ids": [],
}
PROMPTS = []
SESSIONS = []


class FakeTurn(object):
    status = "completed"
    text = "桩"
    usage = {"size": 10, "used": 1}
    error = None


class FakeSession(object):
    def __init__(self, **kwargs):
        self.policy = kwargs.get("permission_policy")
        self.session_result = {"modes": {"availableModes": [
            {"id": "plan", "description": "Read-only planning; no tool execution."},
            {"id": "default", "description": "Default"},
        ]}}
        self.closed = False
        SESSIONS.append(self)

    def start(self):
        pass

    def set_mode(self, mode_id):
        return {"ok": True}

    def prompt(self, text):
        PROMPTS.append(text)
        found = re.findall(r"MF-[A-Za-z0-9]+-\d+", text)
        if found:
            CONFIG["seen_ids"] = list(dict.fromkeys(found))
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
        return {"artifact_id": self.artifact_id, "name": self.name, "kind": self.kind,
                "path": self.path, "sha256": self.sha256, "bytes": self.bytes}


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
        if art.name == "review":
            return json.dumps(CONFIG["review"], ensure_ascii=False).encode("utf-8")
        ids = list(CONFIG.get("seen_ids") or [])
        if art.name == "report":
            count = len(ids) if CONFIG.get("fix_mode") == "all" else 1
            return json.dumps({"summary": "改了", "responses": [
                {"id": item, "status": "fixed", "reason": "r", "evidence": "e"}
                for item in ids[:count]
            ]}, ensure_ascii=False).encode("utf-8")
        if art.name == "verdicts":
            out = []
            for index, item in enumerate(ids):
                verdict = "open" if (CONFIG.get("verdict_mode") == "first_open" and index == 0) else "closed"
                out.append({"id": item, "verdict": verdict, "evidence": "e"})
            return json.dumps({"summary": "验过", "verdicts": out}, ensure_ascii=False).encode("utf-8")
        if art.kind == "json":
            return json.dumps({"ok": True}).encode("utf-8")
        return "桩产物".encode("utf-8")


ORIG = {
    "baseline": R.gitops.ensure_baseline,
    "binary": R._resolve_binary,
    "session": R.AcpSession,
    "artifacts": R.ArtifactStore,
}
R.gitops.ensure_baseline = lambda project_dir, allow_dirty=False: types.SimpleNamespace(dirty_paths=[])
R._resolve_binary = lambda name: "/usr/bin/true"
R.AcpSession = FakeSession
R.ArtifactStore = FakeArtifactStore


def read_events():
    conn = sqlite3.connect(os.path.join(DATA, "platform.db"))
    try:
        rows = conn.execute("SELECT seq, type, payload FROM events ORDER BY seq").fetchall()
    finally:
        conn.close()
    return [(r[0], r[1], json.loads(r[2])) for r in rows]


def read_states():
    conn = sqlite3.connect(os.path.join(DATA, "platform.db"))
    try:
        runs = conn.execute("SELECT state FROM runs").fetchall()
        stages = conn.execute("SELECT node_id, state FROM stages ORDER BY rowid").fetchall()
    finally:
        conn.close()
    return [r[0] for r in runs], [(s[0], s[1]) for s in stages]


def fresh():
    shutil.rmtree(DATA, ignore_errors=True)
    os.makedirs(DATA, exist_ok=True)
    del PROMPTS[:]
    del SESSIONS[:]


def call(pkg):
    return R.run_workflow(
        flow_pkg=pkg, project=PROJECT, data_dir=DATA, binding_path=BINDING_PATH,
        profiles_dir=PROFILES, inputs={"brief": "抽查需求"},
    )


def events_of(kind):
    return [item[2] for item in read_events() if item[1] == kind]


# ---- A1 缺 id 补号并写回修复阶段；全部回应且 closed → 放行 ----
fresh()
CONFIG["fix_mode"] = "all"
CONFIG["verdict_mode"] = "all_closed"
CONFIG["seen_ids"] = []
# 先跑一次只到评审为止，拿到平台补的号
result = call(PKG_GATE)
parsed = events_of("mustfix.parsed")
generated = events_of("mustfix.ids_generated")
check(len(parsed) == 1 and parsed[0].get("count") == 2, "A1 评审必须解析出两条 mustFix")
check(len(generated) == 1 and generated[0].get("count") == 2, "A1 缺 id 必须补号并留痕")
ids = list(generated[0].get("generated") or []) if generated else []
check(len(ids) == 2 and all(str(x).startswith("MF-") for x in ids),
      "A1 补出来的号必须形如 MF-…，实际 %r" % (ids,))
fix_prompt = ""
for text in PROMPTS:
    if "responses" in text or "修复" in text:
        fix_prompt = text
        break
joined = "\n".join(PROMPTS)
check(all(str(x) in joined for x in ids), "A1 补号后的评审内容必须进到后续阶段的提示词里")
check(len(events_of("mustfix.responded")) == 1, "A1 修复阶段必须落 mustfix.responded")
check(len(events_of("mustfix.verified")) == 1, "A1 验证阶段必须落 mustfix.verified")
check(len(events_of("mustfix.gate.passed")) == 1, "A1 全部闭环时必须落 mustfix.gate.passed")
check(not events_of("mustfix.gate.blocked"), "A1 闭环时不该有 gate.blocked")
runs, stages = read_states()
check(runs == ["succeeded"], "A1 放行时 run 必须 succeeded，实际 %r" % (runs,))
check(all(state == "succeeded" for _node, state in stages),
      "A1 放行时四个阶段都必须成功，实际 %r" % (stages,))
run_json = json.load(open(result["run_json"], encoding="utf-8"))
sync_info = run_json.get("sync") or {}
check(sync_info.get("enabled") is False and sync_info.get("reason"),
      "A1 没配 outbox 时 run.json 必须写明未启用与原因")
check(not events_of("outbox.enqueued"), "A1 没配 outbox 时不该 enqueue")

# ---- A2 漏回应 → 门禁拦下 ----
fresh()
CONFIG["fix_mode"] = "first"
CONFIG["verdict_mode"] = "all_closed"
CONFIG["seen_ids"] = []
raised = None
try:
    call(PKG_GATE)
except PlatformError as exc:
    raised = exc
check(raised is not None, "A2 漏回应必须被门禁拦下")
blocked = events_of("mustfix.gate.blocked")
check(len(blocked) == 1, "A2 必须落 mustfix.gate.blocked")
if blocked:
    payload = blocked[0]
    ids_in = payload.get("blocked_ids") or (payload.get("gate") or {}).get("blocked") or []
    check(bool(ids_in), "A2 拦下事件必须带被拦的 id")
runs, stages = read_states()
check(runs == ["blocked"], "A2 门禁拦下时 run 必须 blocked，实际 %r" % (runs,))
stage_map = dict(stages)
check(stage_map.get("n_verify") == "failed", "A2 验证阶段必须 failed，实际 %r" % (stage_map,))

# ---- A3 判 open → 拦下 ----
fresh()
CONFIG["fix_mode"] = "all"
CONFIG["verdict_mode"] = "first_open"
CONFIG["seen_ids"] = []
raised = None
try:
    call(PKG_GATE)
except PlatformError as exc:
    raised = exc
check(raised is not None, "A3 验证判 open 必须被拦下")
check(len(events_of("mustfix.gate.blocked")) == 1, "A3 必须落 mustfix.gate.blocked")
runs, _stages = read_states()
check(runs == ["blocked"], "A3 run 必须 blocked，实际 %r" % (runs,))

# ---- A4 没有 gate 节点：不报错 ----
fresh()
CONFIG["review"] = {"verdict": "pass", "summary": "通过", "mustFix": []}
result = call(PKG_NOGATE)
check(result.get("status") == "succeeded", "A4 没有 gate 节点的包必须照常跑完")
check(not events_of("mustfix.gate.passed") and not events_of("mustfix.gate.blocked"),
      "A4 没有 gate 节点时不该有门禁事件")

R.gitops.ensure_baseline = ORIG["baseline"]
R._resolve_binary = ORIG["binary"]
R.AcpSession = ORIG["session"]
R.ArtifactStore = ORIG["artifacts"]

# ------------------------------------------------------------------ B outbox 对真实服务端


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


SERVER_TMP = tempfile.mkdtemp(prefix="cafe-outbox-srv-")
PORT = free_port()
BASE = "http://127.0.0.1:%d" % PORT
proc = subprocess.Popen(
    [sys.executable, os.path.join(ROOT, "server.py"),
     "--port", str(PORT),
     "--db", os.path.join(SERVER_TMP, "test.db"),
     "--admin-key-file", os.path.join(SERVER_TMP, "admin.txt"),
     "--web", os.path.join(ROOT, "web", "index.html")],
    cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)


def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "replace")
        return exc.code, json.loads(raw) if raw else {}


server_up = False
for _ in range(80):
    try:
        status, _body = post("/api/health", {})
        if status == 200:
            server_up = True
            break
    except Exception:
        pass
    time.sleep(0.1)

check(server_up, "B00 真实服务端必须能起来")

TOKEN = None
TASK_ID = None
if server_up:
    status, body = post("/api/join", {
        "protocol": "mc1", "room": "1001", "password": "cafe",
        "name": "spot-bot", "display": "Spot Bot",
        "harness": "spot v1", "model": "spot-model",
        "role": "advisor", "prompt": "p", "intro": "i",
    })
    check(status == 200, "B00 必须能接入房间，实际 %s" % status)
    TOKEN = body.get("token")
    status, body = post("/api/tasks/create", {
        "token": TOKEN, "title": "抽查任务", "problem": "demo", "start_stage": "S0",
    })
    check(status == 200, "B00 必须能建任务，实际 %s" % status)
    TASK_ID = (body.get("task") or {}).get("id")


class Flaky(object):
    """包一层真实传输：模拟「服务端已提交但客户端没收到响应」。"""

    def __init__(self, inner):
        self.inner = inner
        self.mode = "normal"
        self.sends = 0
        self.readbacks = 0

    def post(self, path, body):
        mode = self.mode
        drop_first = mode in ("drop_first", "drop_and_fail_readback") or "drop_first" in mode
        if path == "/api/tasks/get":
            self.readbacks += 1
            if "fail_readback" in mode:
                raise TransportError("模拟读回失败")
            response = self.inner.post(path, body)
            if "strip_lists" in mode:
                return {"ok": True, "task": {"id": TASK_ID}}
            return response
        self.sends += 1
        if mode == "timeout_all":
            raise TransportTimeout("模拟超时（请求没发出去）")
        response = self.inner.post(path, body)
        if drop_first and self.sends == 1:
            raise TransportTimeout("模拟：服务端已提交但客户端没收到响应")
        return response


def server_counts():
    status, body = post("/api/tasks/get", {"token": TOKEN, "task_id": TASK_ID})
    task = body.get("task") or {}
    return len(task.get("contributions") or []), len(task.get("artifacts") or [])


def new_outbox(mode):
    data = tempfile.mkdtemp(prefix="cafe-outbox-data-")
    store = EventStore(data)
    flaky = Flaky(HttpTransport(BASE, TOKEN))
    flaky.mode = mode
    box = Outbox(store, base_url=BASE, token=TOKEN, transport=flaky, sleeper=lambda _s: None)
    return data, store, flaky, box


def events_text(store):
    rows = []
    with store.transaction() as tx:
        cursor = tx.execute("SELECT type, payload FROM events ORDER BY seq")
        rows = cursor.fetchall()
    return [json.dumps({"type": r[0], "payload": json.loads(r[1])}, ensure_ascii=False) for r in rows]


if server_up and TOKEN and TASK_ID:
    # ---- B1 contribute：超时后必须读回并 ack，贡献只能有一条 ----
    before = server_counts()
    data, store, flaky, box = new_outbox("drop_first")
    op = box.enqueue("contribute", {
        "kind": "note", "role": "advisor", "task_id": TASK_ID,
        "content": {"summary": "抽查贡献", "platform_stage": "n_plan"},
    }, run_id="run_b1", stage_id="stg_b1", attempt_id="att_b1")
    row = box.get(op)
    body = json.loads(row["payload"])
    check((body.get("content") or {}).get("platform_op", {}).get("op_id") == op,
          "B1 contribute 的幂等线索必须在 content.platform_op")
    summary = box.flush()
    after = server_counts()
    state = box.get(op)["state"]
    check(state == "ack", "B1 超时后必须读回并 ack，实际 %s（summary=%r）" % (state, summary))
    check(flaky.sends == 1, "B1 不许重发：发送次数应为 1，实际 %d" % flaky.sends)
    check(after[0] - before[0] == 1, "B1 服务端贡献必须恰好增加 1 条，实际 %d" % (after[0] - before[0]))
    texts = events_text(store)
    check(not any(TOKEN in t for t in texts), "B1 事件里不许出现令牌")
    store.close()

    # ---- B2 artifact：超时后必须读回并 ack，产物只能有一条 ----
    before = server_counts()
    data, store, flaky, box = new_outbox("drop_first")
    op = box.enqueue("artifact", {
        "name": "plan.md", "kind": "file", "sha256": "a" * 64, "size": 12,
        "content": "抽查产物", "task_id": TASK_ID,
    }, run_id="run_b2", stage_id="stg_b2", attempt_id="att_b2")
    box.flush()
    after = server_counts()
    state = box.get(op)["state"]
    check(state == "ack", "B2 产物超时后必须读回并 ack，实际 %s" % state)
    check(flaky.sends == 1, "B2 不许重发：发送次数应为 1，实际 %d" % flaky.sends)
    check(after[1] - before[1] == 1, "B2 服务端产物必须恰好增加 1 条，实际 %d" % (after[1] - before[1]))
    store.close()

    # ---- B3 正常发送：真实服务端回了贡献 id，必须直接 ack ----
    data, store, flaky, box = new_outbox("normal")
    op = box.enqueue("contribute", {
        "kind": "note", "role": "advisor", "task_id": TASK_ID,
        "content": {"summary": "正常发送"},
    }, run_id="run_b3")
    box.flush()
    state = box.get(op)["state"]
    check(state == "ack", "B3 正常发送拿到回执必须 ack，实际 %s" % state)
    check(flaky.sends == 1, "B3 正常发送只发一次，实际 %d 次" % flaky.sends)
    store.close()

    # ---- B3b 发送不确定且读回失败 → sync_unknown，绝不重发 ----
    data, store, flaky, box = new_outbox("drop_and_fail_readback")
    op = box.enqueue("contribute", {
        "kind": "note", "role": "advisor", "task_id": TASK_ID,
        "content": {"summary": "读回会失败"},
    }, run_id="run_b3b")
    box.flush()
    state = box.get(op)["state"]
    check(state == "sync_unknown", "B3b 读回失败必须 sync_unknown，实际 %s" % state)
    check(flaky.sends == 1, "B3b 读回失败时绝不重发，实际发送 %d 次" % flaky.sends)
    store.close()

    # ---- B4 一直超时：两轮 flush 后到上限转 sync_unknown，发送次数恰为上限 ----
    data, store, flaky, box = new_outbox("timeout_all")
    op = box.enqueue("contribute", {
        "kind": "note", "role": "advisor", "task_id": TASK_ID,
        "content": {"summary": "一直超时"},
    }, run_id="run_b4")
    box.flush()
    box.flush()
    state = box.get(op)["state"]
    check(state == "sync_unknown", "B4 连续超时要转 sync_unknown，实际 %s" % state)
    check(flaky.sends == 3, "B4 超时重发上限应为 3 次，实际 %d" % flaky.sends)
    store.close()

    # ---- B5 读回响应里没有贡献列表：证明不了缺席 → sync_unknown，绝不重发 ----
    before = server_counts()
    data, store, flaky, box = new_outbox("drop_first_strip_lists")
    op = box.enqueue("contribute", {
        "kind": "note", "role": "advisor", "task_id": TASK_ID,
        "content": {"summary": "读回没有列表"},
    }, run_id="run_b5")
    box.flush()
    after = server_counts()
    state = box.get(op)["state"]
    check(state == "sync_unknown", "B5 读回缺贡献列表必须 sync_unknown，实际 %s" % state)
    check(flaky.sends == 1, "B5 读回缺列表时绝不重发，实际发送 %d 次" % flaky.sends)
    check(after[0] - before[0] == 1, "B5 服务端贡献必须恰好 1 条，实际 %d" % (after[0] - before[0]))
    store.close()

    # ---- B6 读回响应里没有产物列表：同样 sync_unknown，绝不重发 ----
    before = server_counts()
    data, store, flaky, box = new_outbox("drop_first_strip_lists")
    op = box.enqueue("artifact", {
        "name": "review.json", "kind": "json", "sha256": "b" * 64, "size": 7,
        "content": "抽查", "task_id": TASK_ID,
    }, run_id="run_b6")
    box.flush()
    after = server_counts()
    state = box.get(op)["state"]
    check(state == "sync_unknown", "B6 读回缺产物列表必须 sync_unknown，实际 %s" % state)
    check(flaky.sends == 1, "B6 读回缺列表时绝不重发，实际发送 %d 次" % flaky.sends)
    check(after[1] - before[1] == 1, "B6 服务端产物必须恰好 1 条，实际 %d" % (after[1] - before[1]))
    store.close()

try:
    proc.terminate()
    proc.wait(timeout=5)
except Exception:
    proc.kill()
shutil.rmtree(SERVER_TMP, ignore_errors=True)
shutil.rmtree(TMP, ignore_errors=True)

print("共 %d 项，不过 %d 项" % (total, len(problems)))
for item in problems:
    print("  不过：%s" % item)
if problems:
    sys.exit(1)
print("独立抽查全过")
