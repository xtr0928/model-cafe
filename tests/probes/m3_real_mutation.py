#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对 m3_real_spotcheck.py 做变异测试：每种变异一个独立进程，跑在数据副本上。

用法：python3 tests/probes/m3_real_mutation.py
预期：每种变异都必须让复核脚本以非零退出。变异没被抓住就是复核有洞。
"""

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SRC_DATA = ROOT / "tests" / "probes" / "logs" / "m3" / "data" / "data"
CHECKER = ROOT / "tests" / "probes" / "m3_real_spotcheck.py"


def m_artifact_bytes(data):
    """改一个产物本体的字节。"""
    meta_dir = sorted((data / "artifacts").iterdir())[0]
    body = data / json.loads((meta_dir / "artifact.json").read_text(encoding="utf-8"))["path"]
    body.write_bytes(body.read_bytes() + b"X")


def m_orphan_artifact(data):
    """塞一个没有提交事件、内容也不同的产物。"""
    target = sorted((data / "artifacts").iterdir())[0]
    meta = json.loads((target / "artifact.json").read_text(encoding="utf-8"))
    new_id = "art_01MUTATIONORPHAN0000000000"
    new_dir = data / "artifacts" / new_id
    new_dir.mkdir(parents=True, exist_ok=True)
    body = new_dir / "plan.md"
    body.write_text("凭空多出来的产物\n", encoding="utf-8")
    meta["artifact_id"] = new_id
    meta["path"] = "artifacts/%s/plan.md" % new_id
    meta["sha256"] = "0" * 64
    meta["bytes"] = body.stat().st_size
    (new_dir / "artifact.json").write_text(
        json.dumps(meta, ensure_ascii=False), encoding="utf-8")


def m_orphan_artifact_consistent(data):
    """塞一个 sha256 与字节数都自洽、但内容与已提交产物不同的无事件产物。

    这条变异专门考 C27b：C23/C24 会放行，只有 C27b 该抓。
    """
    import hashlib
    target = sorted((data / "artifacts").iterdir())[0]
    meta = json.loads((target / "artifact.json").read_text(encoding="utf-8"))
    new_id = "art_01MUTATIONORPHAN0000000001"
    new_dir = data / "artifacts" / new_id
    new_dir.mkdir(parents=True, exist_ok=True)
    body = new_dir / "plan.md"
    raw = "凭空多出来的产物，内容与已提交的不同\n".encode("utf-8")
    body.write_bytes(raw)
    meta["artifact_id"] = new_id
    meta["path"] = "artifacts/%s/plan.md" % new_id
    meta["sha256"] = hashlib.sha256(raw).hexdigest()
    meta["bytes"] = len(raw)
    (new_dir / "artifact.json").write_text(
        json.dumps(meta, ensure_ascii=False), encoding="utf-8")


def m_result_missing_artifact(data):
    """从某个阶段的 result.json 里删掉一条产物登记。"""
    run_dir = sorted((data / "runs").iterdir())[0]
    stage_dir = sorted((run_dir / "stages").iterdir())[0]
    path = stage_dir / "result.json"
    result = json.loads(path.read_text(encoding="utf-8"))
    result["artifacts"] = result["artifacts"][:0]
    path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")


def m_stage_state(data):
    """把事件库里的阶段终态改掉。"""
    conn = sqlite3.connect(str(data / "platform.db"))
    try:
        conn.execute("UPDATE stages SET state = 'failed' WHERE rowid = 1")
        conn.commit()
    finally:
        conn.close()


def m_stream_seq(data):
    """只改磁盘事件流里的一条 seq。"""
    run_dir = sorted((data / "runs").iterdir())[0]
    path = run_dir / "events.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[10])
    record["seq"] = int(record["seq"]) + 100000
    lines[10] = json.dumps(record, ensure_ascii=False)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def m_snapshot_dirty(data):
    """把快照比对结论改成有差异。"""
    conn = sqlite3.connect(str(data / "platform.db"))
    try:
        rows = conn.execute(
            "SELECT seq, payload FROM events WHERE type = 'readonly.snapshot.compared'"
        ).fetchall()
        seq, payload = rows[0]
        obj = json.loads(payload)
        obj["has_changes"] = True
        obj["changed"] = ["plan.md"]
        conn.execute("UPDATE events SET payload = ? WHERE seq = ?",
                     (json.dumps(obj, ensure_ascii=False), seq))
        conn.commit()
    finally:
        conn.close()


def m_mcp_log_wrong_tool(data):
    """把 MCP 日志里的 tools/call 改成别的工具名。"""
    run_dir = sorted((data / "runs").iterdir())[0]
    stage_dir = sorted((run_dir / "stages").iterdir())[0]
    path = stage_dir / "mcp-logs" / "mcp-server.log"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace('"submit_artifact"', '"write_file"'), encoding="utf-8")


MUTATIONS = [
    ("改产物本体字节", m_artifact_bytes),
    ("塞一个无提交事件的异物", m_orphan_artifact),
    ("塞一个自洽的无事件异物", m_orphan_artifact_consistent),
    ("result.json 少登记产物", m_result_missing_artifact),
    ("改库里的阶段终态", m_stage_state),
    ("只改磁盘事件流的 seq", m_stream_seq),
    ("把快照比对改成有差异", m_snapshot_dirty),
    ("MCP 日志里的工具名改掉", m_mcp_log_wrong_tool),
]


def main():
    if not SRC_DATA.is_dir():
        print("没有真实数据：%s" % SRC_DATA)
        return 2
    caught = 0
    missed = []
    for name, fn in MUTATIONS:
        work = Path(tempfile.mkdtemp(prefix="m3mut-"))
        try:
            data = work / "data"
            shutil.copytree(str(SRC_DATA), str(data))
            fn(data)
            proc = subprocess.run(
                [sys.executable, str(CHECKER), str(data)],
                capture_output=True, text=True, check=False)
            fails = [line for line in proc.stdout.splitlines() if line.startswith("FAIL")]
            if proc.returncode != 0 and fails:
                caught += 1
                print("抓住  %-28s 退出码 %d，抓到 %d 条：%s"
                      % (name, proc.returncode, len(fails), fails[0][:110]))
            else:
                missed.append(name)
                print("漏掉  %-28s 退出码 %d，FAIL 行 %d" % (name, proc.returncode, len(fails)))
        finally:
            shutil.rmtree(str(work), ignore_errors=True)
    print("")
    print("抓住 %d / %d" % (caught, len(MUTATIONS)))
    if missed:
        print("漏掉：%s" % "、".join(missed))
    return 0 if not missed else 1


if __name__ == "__main__":
    sys.exit(main())
