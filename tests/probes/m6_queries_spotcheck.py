#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6-T1 助手只读工具的独立抽查（主会话写）。

用法：python3 tests/probes/m6_queries_spotcheck.py

按 M6 契约第 3 节与 tasks/m6/T1-readonly-tools.md 的**契约条文**断言，
不复用 tests/test_m6_queries.py 的任何判定代码，夹具也另建一套。
任何一项对不上就打印 FAIL 行并以非零退出。
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from assistant.queries import QueryTools  # noqa: E402
from control.approvals import ApprovalStore  # noqa: E402
from control.commands import CommandStore  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner.artifacts import ArtifactStore  # noqa: E402
from runner.state import StateStore  # noqa: E402

PLATFORM_ACTOR = {"type": "platform", "id": "cafe"}
HUMAN = {"type": "human", "id": "xu"}
REVISION = "sha256:" + "c" * 64

TOOL_NAMES = (
    "list_agents", "get_agent", "get_agent_events", "list_runs", "get_run",
    "get_stage", "get_artifact_metadata", "read_artifact_excerpt",
    "list_pending_approvals", "get_command", "doctor_flow", "explain_error",
)
SOURCES = ("events", "state", "artifacts", "commands", "approvals", "flow")

TEXT_BODY = ("审查意见：这一条要改。\n" * 400)          # 远大于 4096
BINARY_BODY = bytes(range(256)) * 8
PARAM_MARK = "/tmp/DISTINCTIVE_PARAM_MARKER_VALUE"
SECRET = "sk-ABCDEFGH12345678"

PASS = []
FAIL = []


def check(name, ok, detail=""):
    if ok:
        PASS.append(name)
        print("OK   %s" % name)
    else:
        FAIL.append((name, detail))
        print("FAIL %s :: %s" % (name, detail))


def raises_precondition(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except PlatformError as exc:
        return exc.category == ErrorCategory.PRECONDITION_FAILED, str(exc.category)
    except Exception as exc:  # noqa: BLE001
        return False, "抛了 %s：%s" % (type(exc).__name__, exc)
    return False, "没抛异常"


# ---------------------------------------------------------------- 夹具
class Fixture(object):
    def __init__(self, tmp):
        self.tmp = tmp
        self.data = os.path.join(tmp, "data")
        self.project = os.path.join(tmp, "project")
        os.makedirs(self.project, exist_ok=True)
        self.store = EventStore(self.data)
        self.state = StateStore(self.store)
        self.artifacts = ArtifactStore(self.data)
        self.commands = CommandStore(self.store)
        self.approvals = ApprovalStore(self.store)
        self._runs()
        self._events()
        self._artifacts()
        self._command()

    def _runs(self):
        self.state.create_run(
            run_id="run_A", workflow_id="wf_x", workflow_hash="sha256:" + "a" * 64,
            project=self.project, data_dir=self.data)
        for to in ("initialized", "checked", "bound", "running"):
            self.state.transition_run("run_A", to)
        for sid, node in (("stg_A", "n_plan"), ("stg_B", "n_review"),
                          ("stg_C", "n_fix"), ("stg_D", "n_verify")):
            self.state.create_stage(stage_id=sid, run_id="run_A", node_id=node,
                                    role="reviewer", mode="readonly", worktree=0)
        self.state.create_attempt(attempt_id="att_A", stage_id="stg_A", agent_id="ag_A")
        self.state.create_attempt(attempt_id="att_B", stage_id="stg_B", agent_id="ag_B")

    def _events(self):
        s = self.store
        s.append("stage.dispatched", run_id="run_A", stage_id="stg_A", attempt_id="att_A",
                 agent_id="ag_A", actor=PLATFORM_ACTOR,
                 payload={"node_id": "n_plan", "role": "reviewer", "mode": "readonly",
                          "harness": "kimi", "provider": "moonshot", "model": "kimi-k2"})
        s.append("stage.dispatched", run_id="run_A", stage_id="stg_B", attempt_id="att_B",
                 agent_id="ag_B", actor=PLATFORM_ACTOR,
                 payload={"node_id": "n_review", "role": "reviewer", "mode": "readonly",
                          "harness": "claude", "provider": "anthropic", "model": "claude-opus"})
        for aid in ("att_A", "att_B"):
            self.state.transition_attempt(aid, "starting")
            self.state.transition_attempt(aid, "active")

        # 门禁四种情形
        s.append("mustfix.gate.passed", run_id="run_A", stage_id="stg_A",
                 attempt_id="att_A", actor=PLATFORM_ACTOR, payload={"ok": True})
        s.append("mustfix.gate.blocked", run_id="run_A", stage_id="stg_B",
                 attempt_id="att_B", actor=PLATFORM_ACTOR,
                 payload={"ok": False, "reason": "还有没闭环的"})
        # stg_C 故意没有门禁事件
        s.append("mustfix.gate.passed", run_id="run_A", stage_id="stg_D",
                 actor=PLATFORM_ACTOR, payload={"ok": True})
        s.append("mustfix.gate.blocked", run_id="run_A", stage_id="stg_D",
                 actor=PLATFORM_ACTOR, payload={"ok": False, "reason": "后一条拦下"})

        # 只读三层
        for _ in range(3):
            s.append("readonly.snapshot.taken", run_id="run_A", stage_id="stg_A",
                     attempt_id="att_A", actor=PLATFORM_ACTOR,
                     payload={"level": "audit-readonly", "mode": "readonly"})
        for _ in range(2):
            s.append("readonly.snapshot.compared", run_id="run_A", stage_id="stg_A",
                     attempt_id="att_A", actor=PLATFORM_ACTOR,
                     payload={"level": "audit-readonly", "changed": []})
        s.append("readonly.mode_lock", run_id="run_A", stage_id="stg_A", attempt_id="att_A",
                 actor=PLATFORM_ACTOR,
                 payload={"mode": "readonly", "enabled": False, "supported": True,
                          "reason": "模式锁没锁上"})
        s.append("readonly.violation", run_id="run_A", stage_id="stg_A", attempt_id="att_A",
                 actor=PLATFORM_ACTOR,
                 payload={"changed": ["a.txt"], "added": [], "removed": []})

        # 失败：一条矩阵内类别，一条矩阵外
        self.fail_event = s.append(
            "failure.classified", run_id="run_A", stage_id="stg_A", attempt_id="att_A",
            actor=PLATFORM_ACTOR,
            payload={"category": "turn_timeout", "action": "cancel_retry",
                     "retryable": True, "terminal": None, "unknown": False,
                     "reason": "一轮超时了"})
        self.unknown_event = s.append(
            "failure.classified", run_id="run_A", stage_id="stg_B", attempt_id="att_B",
            actor=PLATFORM_ACTOR,
            payload={"category": "no_such_category", "action": "stop",
                     "retryable": False, "terminal": "failed", "unknown": True,
                     "reason": "归不了类"})

        # 脱敏样本
        s.append("stage.result.written", run_id="run_A", stage_id="stg_A",
                 attempt_id="att_A", actor=PLATFORM_ACTOR,
                 payload={"api_key": SECRET, "note": "Bearer abcdefghijklmnop",
                          "plain": "没事的字段"})

    def _artifacts(self):
        area = self.artifacts.stage_area("att_A")
        with open(os.path.join(area, "review.txt"), "w", encoding="utf-8") as handle:
            handle.write(TEXT_BODY)
        with open(os.path.join(area, "blob.bin"), "wb") as handle:
            handle.write(BINARY_BODY)
        # 产物正文不经过事件库，天然是原文——用它验"返回值过脱敏"这道闸。
        with open(os.path.join(area, "leak.txt"), "w", encoding="utf-8") as handle:
            handle.write("配置片段：api_key=%s\n请求头：Bearer abcdefghijklmnop\n"
                         % SECRET)
        collected = self.artifacts.collect(
            attempt_id="att_A", stage_id="stg_A",
            declared_outputs=[
                {"name": "review", "kind": "text", "path": "review.txt",
                 "schema": None, "required": True},
                {"name": "blob", "kind": "file", "path": "blob.bin",
                 "schema": None, "required": True},
                {"name": "leak", "kind": "text", "path": "leak.txt",
                 "schema": None, "required": True},
            ],
            upstream=(), schema_root=self.tmp)
        self.text_art = collected[0].artifact_id
        self.bin_art = collected[1].artifact_id
        self.leak_art = collected[2].artifact_id
        # 工作区里放一个同名文件，验证摘录只读产物库
        with open(os.path.join(self.project, "review.txt"), "w", encoding="utf-8") as handle:
            handle.write("这是工作区里的同名文件，不该被读到。\n")

    def _command(self):
        request = {
            "command_id": "cmd_01SPOTCHECKABCDEFGHJKMNPQ",
            "type": "run.start",
            "target": {"kind": "workflow", "id": "review-then-fix"},
            "params": {"flow_pkg": PARAM_MARK, "project": "/tmp/proj"},
            "expected_revision": REVISION,
            "requester": HUMAN,
            "dry_run": False,
            "reason": "跑一次评审",
        }
        outcome = self.commands.propose(request)
        if not outcome.get("ok"):
            raise AssertionError("夹具建命令失败：%r" % outcome)
        self.command = outcome["command"]
        self.approval = self.approvals.request(self.command)["approval"]

    # ---- 快照 ----
    def event_count(self):
        return len(self.store.read(after_seq=0, limit=100000))

    def table_counts(self):
        out = {}
        for table in ("events", "runs", "stages", "attempts", "commands", "approvals"):
            with self.store.transaction() as tx:
                row = tx.execute("SELECT COUNT(*) AS n FROM %s" % table).fetchone()
            out[table] = int(row["n"])
        return out

    def file_listing(self):
        out = []
        for base, _dirs, files in os.walk(self.data):
            for name in files:
                if name.endswith(("-wal", "-shm", "-journal")):
                    continue
                path = os.path.join(base, name)
                out.append((os.path.relpath(path, self.data), os.path.getsize(path)))
        return sorted(out)

    def close(self):
        try:
            self.store.close()
        except Exception:  # noqa: BLE001
            pass


# ---------------------------------------------------------------- MCP
def mcp_call(data_dir, requests, profiles_dir=None):
    """起一次助手服务器，按顺序发请求，收齐响应后退出。"""
    argv = [sys.executable, os.path.join(ROOT, "platform", "mcp", "assistant_server.py"),
            "--data-dir", data_dir]
    if profiles_dir:
        argv += ["--profiles-dir", profiles_dir]
    proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    payload = "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in requests)
    try:
        out, err = proc.communicate(payload, timeout=60)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
        return None, err, -1
    responses = []
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            responses.append(json.loads(line))
        except ValueError:
            pass
    return responses, err, proc.returncode


def by_id(responses, msg_id):
    for item in responses or []:
        if item.get("id") == msg_id:
            return item
    return None


# ---------------------------------------------------------------- 主体
def main():
    tmp = tempfile.mkdtemp(prefix="m6spot-")
    fx = Fixture(tmp)
    try:
        tools = QueryTools(fx.store, fx.data,
                           profiles_dir=os.path.join(ROOT, "platform", "profiles"))

        # ---- A01 十二个方法都在 ------------------------------------
        missing = [name for name in TOOL_NAMES if not callable(getattr(tools, name, None))]
        check("A01 十二个方法都在 QueryTools 上", not missing, "缺 %s" % missing)

        # ---- A02 不许建 platform/__init__.py -----------------------
        check("A02 没有 platform/__init__.py",
              not os.path.exists(os.path.join(ROOT, "platform", "__init__.py")),
              "存在")

        # ---- A03/A04 trust 与 source --------------------------------
        results = {}
        results["list_agents"] = tools.list_agents()
        results["get_agent"] = tools.get_agent("ag_A")
        results["get_agent_events"] = tools.get_agent_events("ag_A")
        results["list_runs"] = tools.list_runs()
        results["get_run"] = tools.get_run("run_A")
        results["get_stage"] = tools.get_stage("stg_A")
        results["get_artifact_metadata"] = tools.get_artifact_metadata(fx.text_art)
        results["read_artifact_excerpt"] = tools.read_artifact_excerpt(fx.text_art)
        results["list_pending_approvals"] = tools.list_pending_approvals()
        results["get_command"] = tools.get_command("cmd_01SPOTCHECKABCDEFGHJKMNPQ")
        results["doctor_flow"] = tools.doctor_flow(
            os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix"))
        results["explain_error"] = tools.explain_error(fx.fail_event.event_id)

        bad_trust = [k for k, v in results.items() if v.get("trust") != "data"]
        check("A03 每个返回值都带 trust=data", not bad_trust, "不合格：%s" % bad_trust)
        bad_src = [k for k, v in results.items() if v.get("source") not in SOURCES]
        check("A04 source 取值都在合法集合里", not bad_src,
              "不合格：%s" % [(k, results[k].get("source")) for k in bad_src])
        check("A04b 十二个方法都真的返回了东西",
              len(results) == 12, "只有 %d 个" % len(results))

        # ---- A05 list_agents ---------------------------------------
        agents = results["list_agents"]["agents"]
        check("A05 list_agents 返回两个 Agent", len(agents) == 2,
              "实际 %d" % len(agents))
        need = {"agent_id", "attempt_id", "stage_id", "run_id", "harness",
                "provider", "model", "state"}
        bad = [a for a in agents if not need.issubset(set(a))]
        check("A05b Agent 字段齐全", not bad, "缺字段：%s" % bad[:1])
        harnesses = sorted(a.get("harness") for a in agents)
        check("A05c 两个 Agent 的 harness 分别是 kimi 与 claude",
              harnesses == ["claude", "kimi"], repr(harnesses))

        # ---- A06/A07 过滤器与上限 ----------------------------------
        ok, detail = raises_precondition(tools.list_agents, {"nope": 1})
        check("A06 不认识的过滤键抛 PRECONDITION_FAILED", ok, detail)
        ok, detail = raises_precondition(tools.list_agents, {"limit": 501})
        check("A07 list_agents 上限超 500 抛错", ok, detail)
        ok, detail = raises_precondition(tools.list_runs, {"limit": 501})
        check("A07b list_runs 上限超 500 抛错", ok, detail)
        ok, detail = raises_precondition(tools.get_agent_events, "ag_A", 0, 201)
        check("A07c get_agent_events 上限超 200 抛错", ok, detail)
        ok, detail = raises_precondition(tools.read_artifact_excerpt, fx.text_art, 0, 16385)
        check("A07d read_artifact_excerpt 上限超 16384 抛错", ok, detail)

        # ---- A08 不存在的 id ---------------------------------------
        for label, fn, args in (
            ("get_agent", tools.get_agent, ("ag_none",)),
            ("get_run", tools.get_run, ("run_none",)),
            ("get_stage", tools.get_stage, ("stg_none",)),
            ("get_artifact_metadata", tools.get_artifact_metadata, ("art_none",)),
            ("read_artifact_excerpt", tools.read_artifact_excerpt, ("art_none",)),
            ("get_command", tools.get_command, ("cmd_none",)),
            ("explain_error", tools.explain_error, ("evt_none",)),
        ):
            ok, detail = raises_precondition(fn, *args)
            check("A08 %s 对不存在的 id 抛 PRECONDITION_FAILED" % label, ok, detail)

        # ---- A09/A10 游标与类型过滤 -------------------------------
        page1 = tools.get_agent_events("ag_A", after=0, limit=3)
        check("A09 第一页最多 3 条", len(page1["events"]) <= 3,
              "实际 %d" % len(page1["events"]))
        if page1["events"]:
            last_seq = page1["events"][-1]["seq"]
            check("A09b next_after 等于本页最后一条的 seq",
                  page1["next_after"] == last_seq,
                  "%r vs %r" % (page1["next_after"], last_seq))
            page2 = tools.get_agent_events("ag_A", after=page1["next_after"], limit=3)
            overlap = {e["seq"] for e in page1["events"]} & {e["seq"] for e in page2["events"]}
            check("A09c 第二页与第一页不重叠", not overlap, "重叠 %s" % sorted(overlap))
        else:
            check("A09b next_after 等于本页最后一条的 seq", False, "第一页为空")
            check("A09c 第二页与第一页不重叠", False, "第一页为空")

        typed = tools.get_agent_events("ag_A", types=["readonly.snapshot.taken"])
        types_seen = {e["type"] for e in typed["events"]}
        check("A10 types 过滤只返回该类型",
              types_seen == {"readonly.snapshot.taken"}, repr(types_seen))
        check("A10b 过滤后条数等于事件库里该类型的条数",
              len(typed["events"]) == 3, "实际 %d" % len(typed["events"]))
        ev_keys = {"seq", "event_id", "ts", "type", "run_id", "stage_id",
                   "attempt_id", "payload"}
        bad = [e for e in typed["events"] if not ev_keys.issubset(set(e))]
        check("A10c 事件视图字段齐全", not bad, "缺：%s" % (bad[:1] if bad else ""))

        # ---- A12 get_run -------------------------------------------
        run = results["get_run"]
        check("A12 get_run 三块齐全",
              all(k in run for k in ("run", "stages", "artifacts")),
              "键 %s" % sorted(run))
        check("A12b get_run 的 run 状态是 running",
              run["run"].get("state") == "running", repr(run["run"].get("state")))

        # ---- A13 门禁三取值 ---------------------------------------
        verdict = {
            "stg_A": tools.get_stage("stg_A")["gate_verdict"],
            "stg_B": tools.get_stage("stg_B")["gate_verdict"],
            "stg_C": tools.get_stage("stg_C")["gate_verdict"],
            "stg_D": tools.get_stage("stg_D")["gate_verdict"],
        }
        check("A13 门禁三取值都对",
              verdict == {"stg_A": "passed", "stg_B": "blocked",
                          "stg_C": "none", "stg_D": "blocked"},
              repr(verdict))

        # ---- A14 只读摘要 ------------------------------------------
        ro = results["get_stage"]["readonly"]
        blob = json.dumps(ro, ensure_ascii=False)
        check("A14 只读摘要里有快照与比对", "快照" in blob or "snapshot" in blob.lower(),
              blob[:200])
        check("A14b 只读摘要里记了违规", "违规" in blob or "violation" in blob.lower(),
              blob[:200])
        check("A14c 只读摘要里记了模式锁", "模式锁" in blob or "mode_lock" in blob.lower()
              or "lock" in blob.lower(), blob[:200])

        # ---- A16–A19 产物摘录 -------------------------------------
        ex = results["read_artifact_excerpt"]
        check("A16 缺省摘录被截断", ex.get("truncated") is True, repr(ex.get("truncated")))
        excerpt_bytes = len((ex.get("excerpt") or "").encode("utf-8"))
        check("A16b 摘录按字节不超过 4096", excerpt_bytes <= 4096,
              "字节数 %d" % excerpt_bytes)
        check("A16c total_bytes 等于产物字节数",
              ex.get("total_bytes") == len(TEXT_BODY.encode("utf-8")),
              "%r vs %d" % (ex.get("total_bytes"), len(TEXT_BODY.encode("utf-8"))))
        # 契约写的是字节上限：摘录必须落在 length 字节以内、且是产物正文的开头。
        small = tools.read_artifact_excerpt(fx.text_art, start=0, length=10)
        small_bytes = len(small["excerpt"].encode("utf-8"))
        check("A16d 指定长度时摘录不超过该字节数", small_bytes <= 10,
              "字节数 %d" % small_bytes)
        check("A16d2 摘录没有比上限短太多（至少用满 9 字节）", small_bytes >= 9,
              "字节数 %d" % small_bytes)
        check("A16e 摘录是产物正文的开头", TEXT_BODY.startswith(small["excerpt"]),
              repr(small["excerpt"]))
        check("A19 摘录读的是产物库不是工作区",
              "工作区里的同名文件" not in (ex.get("excerpt") or ""),
              "读到了工作区文件")

        binary = tools.read_artifact_excerpt(fx.bin_art, start=0, length=64)
        text = binary.get("excerpt")
        check("A18 二进制产物写明不是文本",
              isinstance(text, str) and "不是文本" in text, repr(text)[:160])

        meta = results["get_artifact_metadata"]["artifact"]
        check("A15 产物元数据带 sha256 与 bytes",
              len(str(meta.get("sha256") or "")) == 64 and isinstance(meta.get("bytes"), int),
              json.dumps(meta, ensure_ascii=False)[:200])

        # ---- A20 待批列表不含 params ------------------------------
        approvals = results["list_pending_approvals"]["approvals"]
        check("A20 有一条待批", len(approvals) == 1, "实际 %d" % len(approvals))
        if approvals:
            keys = set(approvals[0])
            want = {"approval_id", "command_id", "type", "risk", "target", "expires_at"}
            check("A20b 待批项只有六个键", keys == want,
                  "多 %s 少 %s" % (sorted(keys - want), sorted(want - keys)))
        dumped = json.dumps(results["list_pending_approvals"], ensure_ascii=False)
        check("A20c 待批列表里没有 params 的值", PARAM_MARK not in dumped,
              "params 值泄漏")

        # ---- A21 命令与历史 ---------------------------------------
        cmd = results["get_command"]
        check("A21 get_command 带 command", isinstance(cmd.get("command"), dict),
              "键 %s" % sorted(cmd))
        history = cmd.get("history")
        if history is None and isinstance(cmd.get("command"), dict):
            history = cmd["command"].get("history")
        check("A21b get_command 带 history", isinstance(history, list),
              "键 %s" % sorted(cmd))
        if isinstance(history, list) and history:
            seqs = [item.get("seq") for item in history if isinstance(item, dict)]
            check("A21c history 按 seq 升序", seqs == sorted(seqs), repr(seqs))

        # ---- A22 doctor_flow --------------------------------------
        doc = results["doctor_flow"]
        check("A22 doctor_flow 四块齐全",
              all(k in doc for k in ("flow_ref", "findings", "preflight", "ok")),
              "键 %s" % sorted(doc))
        check("A22b doctor_flow 的 findings 是列表",
              isinstance(doc.get("findings"), list), repr(type(doc.get("findings"))))

        # ---- A23–A26 explain_error -------------------------------
        exp = results["explain_error"]
        for key in ("id", "kind", "category", "action", "retryable", "terminal",
                    "unknown", "reason", "event_id", "attempt_id", "stage_id",
                    "run_id", "suggestion"):
            check("A23 explain_error 有字段 %s" % key, key in exp, "键 %s" % sorted(exp))
        check("A23b 分类与事件一致", exp.get("category") == "turn_timeout",
              repr(exp.get("category")))
        check("A23c 动作与事件一致", exp.get("action") == "cancel_retry",
              repr(exp.get("action")))
        check("A23d 可重试与事件一致", exp.get("retryable") is True,
              repr(exp.get("retryable")))
        check("A23e suggestion 非空", bool(str(exp.get("suggestion") or "").strip()),
              repr(exp.get("suggestion")))
        check("A23f event_id 指向真实事件",
              exp.get("event_id") == fx.fail_event.event_id,
              "%r vs %r" % (exp.get("event_id"), fx.fail_event.event_id))

        unk = tools.explain_error(fx.unknown_event.event_id)
        check("A24 矩阵外的类别落 unknown", unk.get("unknown") is True,
              repr(unk.get("unknown")))

        att = tools.explain_error("att_A")
        check("A25 按 attempt 也能解释", att.get("kind") == "attempt",
              repr(att.get("kind")))
        check("A25b 按 attempt 给出的分类与事件一致",
              att.get("category") == "turn_timeout", repr(att.get("category")))

        # ---- A27 脱敏 ---------------------------------------------
        dumped = json.dumps(results["get_agent_events"], ensure_ascii=False)
        check("A27 查询结果里没有 sk- 原文", SECRET not in dumped, "密钥原文泄漏")
        # 产物正文这条路径：原文只存在于产物库里，返回值必须脱敏。
        leak = tools.read_artifact_excerpt(fx.leak_art, start=0, length=4096)
        leak_blob = json.dumps(leak, ensure_ascii=False)
        check("A27d 产物正文里的 sk- 原文不外泄", SECRET not in leak_blob,
              "原文泄漏：%s" % leak_blob[:200])
        check("A27e 产物正文里的 Bearer 原文不外泄",
              "abcdefghijklmnop" not in leak_blob, "Bearer 原文泄漏：%s" % leak_blob[:200])
        check("A27f 脱敏后出现 ***", "***" in leak_blob, leak_blob[:200])

        dumped_all = json.dumps(results, ensure_ascii=False)
        check("A27b 全部返回值里没有 sk- 原文", SECRET not in dumped_all, "密钥原文泄漏")
        check("A27c 全部返回值里没有 Bearer 原文",
              "abcdefghijklmnop" not in dumped_all, "Bearer 原文泄漏")

        # ---- A28–A30 只读 -----------------------------------------
        before_events = fx.event_count()
        before_tables = fx.table_counts()
        before_files = fx.file_listing()

        tools.list_agents()
        tools.get_agent("ag_A")
        tools.get_agent_events("ag_A")
        tools.list_runs()
        tools.get_run("run_A")
        tools.get_stage("stg_A")
        tools.get_artifact_metadata(fx.text_art)
        tools.read_artifact_excerpt(fx.text_art)
        tools.read_artifact_excerpt(fx.leak_art)
        tools.list_pending_approvals()
        tools.get_command("cmd_01SPOTCHECKABCDEFGHJKMNPQ")
        tools.doctor_flow(os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix"))
        tools.explain_error(fx.fail_event.event_id)

        check("A28 调用前后事件数不变", fx.event_count() == before_events,
              "%d -> %d" % (before_events, fx.event_count()))
        after_tables = fx.table_counts()
        check("A29 调用前后各表行数不变", after_tables == before_tables,
              "%r -> %r" % (before_tables, after_tables))
        after_files = fx.file_listing()
        before_paths = {p for p, _ in before_files}
        after_paths = {p for p, _ in after_files}
        check("A30 data_dir 没有新增或丢失文件",
              before_paths == after_paths,
              "新增 %s 丢失 %s" % (sorted(after_paths - before_paths),
                                   sorted(before_paths - after_paths)))

        # ---- A31–A35 MCP 服务器 ----------------------------------
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2024-11-05"}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
             "params": {"name": "list_agents", "arguments": {}}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
             "params": {"name": "get_run", "arguments": {"run_id": "run_none"}}},
            {"jsonrpc": "2.0", "id": 5, "method": "tools/list", "params": {}},
        ]
        responses, err, code = mcp_call(fx.data, requests)
        init = by_id(responses, 1)
        check("A31 initialize 有响应", init is not None and "result" in init,
              "响应 %s" % (responses,))
        listed = by_id(responses, 2)
        names = []
        if listed and "result" in listed:
            names = [t.get("name") for t in listed["result"].get("tools") or []]
        check("A31b tools/list 恰好 12 个工具", len(names) == 12, "实际 %d：%s" % (len(names), names))
        check("A31c 工具名与十二个方法一致", sorted(names) == sorted(TOOL_NAMES),
              "差 %s" % sorted(set(names) ^ set(TOOL_NAMES)))
        check("A32 T1 不含 propose_platform_command",
              "propose_platform_command" not in names, "已出现")
        ok_call = by_id(responses, 3)
        check("A33 tools/call 成功", ok_call is not None and "result" in ok_call,
              "响应 %s" % (ok_call,))
        if ok_call and "result" in ok_call:
            blob = json.dumps(ok_call["result"], ensure_ascii=False)
            check("A33b 调用结果里有 Agent 数据", "ag_A" in blob, blob[:200])
        bad_call = by_id(responses, 4)
        check("A34 不存在的 id 返回结构化错误而不是崩溃",
              bad_call is not None and ("error" in bad_call or "result" in bad_call),
              "响应 %s" % (bad_call,))
        if bad_call:
            blob = json.dumps(bad_call, ensure_ascii=False)
            check("A34b 错误里带分类", "precondition_failed" in blob, blob[:300])
        after_bad = by_id(responses, 5)
        check("A34c 出错之后服务器还能答",
              after_bad is not None and "result" in after_bad, "响应 %s" % (after_bad,))
        check("A34d 服务器进程正常退出", code == 0, "退出码 %s" % code)

        # ---- A35 缺库不建库 ---------------------------------------
        empty = os.path.join(tmp, "empty")
        os.makedirs(empty, exist_ok=True)
        argv = [sys.executable,
                os.path.join(ROOT, "platform", "mcp", "assistant_server.py"),
                "--data-dir", empty]
        proc = subprocess.run(argv, input="", capture_output=True, text=True, timeout=60)
        check("A35 缺 platform.db 时退出码 2", proc.returncode == 2,
              "退出码 %s" % proc.returncode)
        check("A35b 缺库时没有建出 platform.db",
              not os.path.exists(os.path.join(empty, "platform.db")), "建出来了")

        print("")
        print("通过 %d 项，失败 %d 项" % (len(PASS), len(FAIL)))
        return 0 if not FAIL else 1
    finally:
        fx.close()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
