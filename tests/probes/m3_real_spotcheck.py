#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M3 真实运行的独立复核（主会话写，不复用 tests/m3_selfcheck.py 的任何判定代码）。

用法：python3 tests/probes/m3_real_spotcheck.py [数据根]

数据根默认 tests/probes/logs/m3/data/data。
它只读：事件库、事件流、不可变存储、帧日志、MCP 日志、工作区。
任何一项对不上就打印 FAIL 行并以非零退出；全过打印 OK 行并退出 0。
"""

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_DATA = ROOT / "tests" / "probes" / "logs" / "m3" / "data" / "data"

PASS = []
FAIL = []


def check(name, ok, detail=""):
    if ok:
        PASS.append(name)
        print("OK   %s" % name)
    else:
        FAIL.append((name, detail))
        print("FAIL %s :: %s" % (name, detail))


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_events_db(db_path):
    conn = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        events = [dict(r) for r in conn.execute(
            "SELECT seq, type, run_id, stage_id, attempt_id, actor, payload"
            " FROM events ORDER BY seq ASC")]
        runs = [dict(r) for r in conn.execute("SELECT * FROM runs")]
        stages = [dict(r) for r in conn.execute("SELECT * FROM stages")]
        attempts = [dict(r) for r in conn.execute("SELECT * FROM attempts")]
    finally:
        conn.close()
    return events, runs, stages, attempts


def load_events_jsonl(path):
    out = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def replay(events, event_type, key):
    """按事件重放某类对象的状态序列：[(对象 id, to)]。"""
    out = []
    for event in events:
        if event["type"] != event_type:
            continue
        if event.get(key) is None:
            continue
        payload = event["payload"]
        if isinstance(payload, str):
            payload = json.loads(payload)
        out.append((event[key], payload.get("to")))
    return out


def main(argv):
    data_root = Path(argv[1]) if len(argv) > 1 else DEFAULT_DATA
    if not data_root.is_dir():
        print("FAIL 没有数据目录：%s" % data_root)
        return 2

    db_path = data_root / "platform.db"
    check("C01 事件库存在", db_path.is_file(), str(db_path))
    if not db_path.is_file():
        return 1

    events, runs, stages, attempts = load_events_db(db_path)
    check("C02 事件库里有事件", len(events) > 0, "事件数 %d" % len(events))

    # ---- 事件流与事件库一致 -------------------------------------------
    run_dirs = sorted((data_root / "runs").iterdir()) if (data_root / "runs").is_dir() else []
    check("C03 只有一个 run 目录", len(run_dirs) == 1,
          "run 目录 %s" % [p.name for p in run_dirs])
    if not run_dirs:
        return 1
    run_dir = run_dirs[0]
    stream = load_events_jsonl(run_dir / "events.jsonl")
    check("C04 磁盘事件流条数等于库内条数", len(stream) == len(events),
          "磁盘 %d vs 库 %d" % (len(stream), len(events)))
    db_seqs = [int(e["seq"]) for e in events]
    disk_seqs = [int(e["seq"]) for e in stream]
    check("C05 磁盘与库的 seq 序列逐项相同", db_seqs == disk_seqs,
          "首个不同处：%s" % next((i for i, (a, b) in enumerate(zip(db_seqs, disk_seqs))
                                 if a != b), "长度不同"))
    check("C06 seq 严格递增", all(b > a for a, b in zip(db_seqs, db_seqs[1:])),
          "存在非递增处")
    check("C07 seq 从 1 开始且连续", db_seqs[0] == 1 and db_seqs == list(range(1, len(db_seqs) + 1)),
          "首 %d 末 %d 期望末 %d" % (db_seqs[0], db_seqs[-1], len(db_seqs)))

    # ---- 状态投影与事件重放一致 ---------------------------------------
    check("C08 只有一条 run 记录", len(runs) == 1, "run 记录 %d" % len(runs))
    run = runs[0]
    run_seq = [to for _, to in replay(events, "run.state.changed", "run_id")]
    check("C09 run 投影等于事件重放的终态", run_seq and run_seq[-1] == run["state"],
          "投影 %r 重放 %r" % (run["state"], run_seq[-1] if run_seq else None))
    check("C10 run 终态是 succeeded", run["state"] == "succeeded", run["state"])
    check("C11 run 事件 id 与目录名一致", run["run_id"] == run_dir.name,
          "%s vs %s" % (run["run_id"], run_dir.name))

    stage_replay = {}
    for sid, to in replay(events, "stage.state.changed", "stage_id"):
        stage_replay.setdefault(sid, []).append(to)
    check("C12 有两个阶段", len(stages) == 2, "阶段 %d" % len(stages))
    for row in stages:
        sid = row["stage_id"]
        seq = stage_replay.get(sid) or []
        check("C13 阶段 %s 投影等于重放终态" % sid, bool(seq) and seq[-1] == row["state"],
              "投影 %r 重放 %r" % (row["state"], seq[-1] if seq else None))
        check("C14 阶段 %s 终态 succeeded" % sid, row["state"] == "succeeded", row["state"])
        check("C15 阶段 %s 经过 gating 才 succeeded" % sid,
              len(seq) >= 2 and seq[-2:] == ["gating", "succeeded"], repr(seq))

    attempt_replay = {}
    for aid, to in replay(events, "attempt.state.changed", "attempt_id"):
        attempt_replay.setdefault(aid, []).append(to)
    check("C16 有两个 attempt", len(attempts) == 2, "attempt %d" % len(attempts))
    for row in attempts:
        aid = row["attempt_id"]
        seq = attempt_replay.get(aid) or []
        check("C17 attempt %s 投影等于重放终态" % aid,
              bool(seq) and seq[-1] == row["state"],
              "投影 %r 重放 %r" % (row["state"], seq[-1] if seq else None))
        check("C18 attempt %s 终态 ended" % aid, row["state"] == "ended", row["state"])

    # ---- 产物：不可变存储、登记、重算 ---------------------------------
    artifacts_root = data_root / "artifacts"
    metas = []
    for entry in sorted(artifacts_root.iterdir()) if artifacts_root.is_dir() else []:
        meta_path = entry / "artifact.json"
        if meta_path.is_file():
            metas.append((entry, json.loads(meta_path.read_text(encoding="utf-8"))))
    check("C19 不可变存储里至少两个产物", len(metas) >= 2, "产物 %d" % len(metas))
    ids = [meta["artifact_id"] for _, meta in metas]
    check("C20 artifact_id 互不重复", len(ids) == len(set(ids)), repr(ids))
    for entry, meta in metas:
        aid = meta["artifact_id"]
        check("C21 目录名等于 artifact_id（%s）" % aid, entry.name == aid,
              "%s vs %s" % (entry.name, aid))
        body = data_root / meta["path"]
        check("C22 产物本体存在（%s）" % aid, body.is_file(), str(body))
        if body.is_file():
            digest = sha256_file(body)
            check("C23 产物重算 sha256 与登记一致（%s）" % aid, digest == meta["sha256"],
                  "%s vs %s" % (digest, meta["sha256"]))
            check("C24 产物字节数与登记一致（%s）" % aid,
                  body.stat().st_size == meta["bytes"],
                  "%d vs %s" % (body.stat().st_size, meta["bytes"]))
        check("C25 产物落在不可变存储内（%s）" % aid,
              str(body.resolve()).startswith(str(artifacts_root.resolve())), str(body))

    # ---- 运行期真正提交的产物（以 artifact.committed 事件为准）--------
    committed_by_stage = {}
    committed_shas = set()
    committed_ids = set()
    for event in events:
        if event["type"] != "artifact.committed":
            continue
        payload = event["payload"]
        if isinstance(payload, str):
            payload = json.loads(payload)
        for item in (payload.get("artifacts") or []):
            aid = item.get("artifact_id")
            if not aid:
                continue
            committed_ids.add(aid)
            committed_shas.add(item.get("sha256"))
            committed_by_stage.setdefault(event["stage_id"], []).append(item)

    # 存储里没有提交事件的产物，必须是内容与已提交产物完全相同的重复采集，
    # 不许是凭空多出来的东西。
    for entry, meta in metas:
        if meta["artifact_id"] in committed_ids:
            continue
        check("C27b 无提交事件的产物是同内容重采集（%s）" % meta["artifact_id"],
              meta.get("sha256") in committed_shas,
              "sha256 %s 不在已提交集合里" % meta.get("sha256"))

    # ---- 每个阶段的 result.json 与产物登记一致 -------------------------
    for row in stages:
        sid = row["stage_id"]
        stage_dir = run_dir / "stages" / sid
        result_path = stage_dir / "result.json"
        check("C26 阶段 %s 有 result.json" % sid, result_path.is_file(), str(result_path))
        if not result_path.is_file():
            continue
        result = json.loads(result_path.read_text(encoding="utf-8"))
        check("C27 result.json 的 stage_id 对得上（%s）" % sid,
              result.get("stage_id") == sid, repr(result.get("stage_id")))
        check("C28 result.json 的 status 是 succeeded（%s）" % sid,
              result.get("status") == "succeeded", repr(result.get("status")))
        registered = {item["artifact_id"]: item for item in (result.get("artifacts") or [])}
        mine = committed_by_stage.get(sid) or []
        check("C29 阶段 %s 提交过的产物都登记进 result.json" % sid,
              bool(mine) and all(item["artifact_id"] in registered for item in mine),
              "阶段提交 %s 登记 %s" % ([m["artifact_id"] for m in mine], sorted(registered)))
        for meta in mine:
            got = registered.get(meta["artifact_id"])
            if got is None:
                continue
            check("C30 登记的 sha256 与存储一致（%s）" % meta["artifact_id"],
                  got.get("sha256") == meta["sha256"], repr(got.get("sha256")))
            check("C31 登记的 bytes 与存储一致（%s）" % meta["artifact_id"],
                  got.get("bytes") == meta["bytes"], repr(got.get("bytes")))
        model = result.get("model") or {}
        check("C32 result.json 记录了模型身份（%s）" % sid,
              model.get("harness") == "kimi" and bool(model.get("model")),
              repr(model))

    # ---- 产物确实来自工具调用 -----------------------------------------
    for row in stages:
        sid = row["stage_id"]
        stage_dir = run_dir / "stages" / sid
        attempt_id = None
        for item in attempts:
            if item["stage_id"] == sid:
                attempt_id = item["attempt_id"]
        check("C33 阶段 %s 有 attempt" % sid, attempt_id is not None, "")
        if attempt_id is None:
            continue
        frames_path = run_dir / "attempts" / attempt_id / "frames.jsonl"
        check("C34 阶段 %s 有帧日志" % sid, frames_path.is_file(), str(frames_path))
        if frames_path.is_file():
            titles = []
            for line in frames_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                frame = record.get("frame") or {}
                if frame.get("method") != "session/update":
                    continue
                update = (frame.get("params") or {}).get("update") or {}
                if update.get("sessionUpdate") != "tool_call":
                    continue
                titles.append(str(update.get("title") or update.get("name") or ""))
            hits = [t for t in titles if "submit_artifact" in t]
            check("C35 帧里有 submit_artifact 的工具调用（%s）" % sid, bool(hits),
                  "工具调用标题 %s" % sorted(set(titles))[:8])

        mcp_log = stage_dir / "mcp-logs" / "mcp-server.log"
        check("C36 阶段 %s 有 MCP 服务器日志" % sid, mcp_log.is_file(), str(mcp_log))
        if mcp_log.is_file():
            called = []
            for line in mcp_log.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                msg = record.get("msg") or {}
                if isinstance(msg, dict) and msg.get("method") == "tools/call":
                    called.append((msg.get("params") or {}).get("name"))
            check("C37 MCP 日志里有 tools/call（%s）" % sid, bool(called), repr(called))
            check("C38 MCP 调用的正是 submit_artifact（%s）" % sid,
                  bool(called) and all(name == "submit_artifact" for name in called),
                  repr(called))

        # server 落盘的临时文件与不可变存储里的产物字节相同
        staging = data_root / "staging" / attempt_id
        mine = committed_by_stage.get(sid) or []
        for meta in mine:
            staged = staging / Path(meta["path"]).name
            check("C39 临时区里有 server 落盘的文件（%s）" % meta["artifact_id"],
                  staged.is_file(), str(staged))
            if staged.is_file():
                check("C40 临时区字节与产物一致（%s）" % meta["artifact_id"],
                      sha256_file(staged) == meta["sha256"], "")

    # ---- 工作区里 Agent 自己写的文件不是产物 ---------------------------
    project = data_root.parent / "project"
    if project.is_dir():
        names = {meta.get("name") for _, meta in metas}
        side = project / "agent-side-effect.md"
        check("C41 工作区里的旁路文件没被当成产物",
              side.name not in names or not side.is_file(),
              "产物名 %s" % sorted(n for n in names if n))

    # ---- 只读阶段确实做了快照比对 --------------------------------------
    snap_taken = [e for e in events if e["type"] == "readonly.snapshot.taken"]
    snap_cmp = [e for e in events if e["type"] == "readonly.snapshot.compared"]
    check("C42 只读阶段前后各拍了一次快照", len(snap_taken) >= 2,
          "taken %d" % len(snap_taken))
    check("C43 快照比对落了两条", len(snap_cmp) >= 2, "compared %d" % len(snap_cmp))
    for event in snap_cmp:
        payload = event["payload"]
        if isinstance(payload, str):
            payload = json.loads(payload)
        clean = (payload.get("has_changes") is False
                 and not payload.get("changed")
                 and not payload.get("added")
                 and not payload.get("removed")
                 and not payload.get("status_changed"))
        check("C44 快照比对结论是无差异（seq %s）" % event["seq"], clean,
              json.dumps(payload, ensure_ascii=False)[:300])

    # ---- 没有违反只读 --------------------------------------------------
    violations = [e for e in events if e["type"] == "readonly.violation"]
    check("C45 这次运行没有只读违规", not violations,
          "违规 %d 条" % len(violations))

    # ---- 事件类型没有跑出清单外 ----------------------------------------
    known = {
        "flow.loaded", "flow.validated", "binding.loaded", "preflight.completed",
        "preflight.blocked", "preflight.downgraded", "run.state.changed",
        "stage.state.changed", "attempt.state.changed", "stage.dispatched",
        "prompt.rendered", "process.started", "process.exited",
        "acp.initialize.completed", "acp.session.created", "acp.session.update",
        "turn.started", "turn.completed", "agent.thought", "agent.text",
        "tool.call.started", "tool.call.completed", "permission.requested",
        "permission.resolved", "permission.denied", "readonly.mode_lock",
        "readonly.snapshot.taken", "readonly.snapshot.compared", "readonly.violation",
        "artifact.submitted", "artifact.validated", "artifact.committed",
        "stage.result.written", "mustfix.gate.passed", "mustfix.gate.blocked",
        "sync.enqueued", "sync.sent", "sync.acked", "sync.failed",
        "command.proposed", "command.approved", "command.denied", "command.executed",
        "command.cancelled", "run.cancel_requested", "run.cancel_not_effective",
        "guidance.queued", "guidance.delivered",
    }
    seen = {e["type"] for e in events}
    extra = sorted(seen - known)
    check("C46 事件类型没有跑出已知清单", not extra, "清单外：%s" % extra)

    print("")
    print("通过 %d 项，失败 %d 项" % (len(PASS), len(FAIL)))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
