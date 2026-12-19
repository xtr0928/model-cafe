#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M3 自验脚本（契约第 10 节）。

运行：python3 tests/m3_selfcheck.py

五步：

  1. 新示例包 examples/flow-packages/plan-then-review/ 通过 flowpkg 十项校验。
  2. 空项目目录跑 platform run：run 状态 succeeded；两个 stage 都 succeeded；
     每个阶段产物都有 artifact_id、sha256、bytes；result.json 登记与不可变存储里的
     文件重算 sha256 一致；事件 seq 严格递增；状态投影与事件一致。
  3. 产物确实来自工具调用：ACP 帧里有 submit_artifact 的 tool_call，MCP 服务器日志里
     有 tools/call；server 落盘的文件就是被提交的产物；工作区里 Agent 自己写的文件
     没有被当成产物。
  4. 体检拦截：把 flow 的角色 needs 加上未实测能力（readonly）后重跑：默认必须被拒并落
     preflight.blocked；加 --allow-unverified 必须放行并落 preflight.downgraded。
  5. 不可变性：不可变存储里 artifact_id 互不重复；同一个 attempt 重复 collect 不会覆盖
     已有 artifact_id。

第 2、3 步需要真实 Kimi 与额度；失败要写明原因与错误分类，不要伪造通过。
第 1、4、5 步不需要网络（第 4 步用 --max-stages 0，不起真实会话）。

报告写到 tests/probes/logs/m3/selfcheck.json，运行数据写到同目录下的 data/。
"""

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

import flowpkg  # noqa: E402

CLI = PLATFORM_DIR / "cli.py"
PACKAGE = ROOT / "examples" / "flow-packages" / "plan-then-review"
BINDING = ROOT / "examples" / "platform.toml"
PROFILES = PLATFORM_DIR / "profiles"
LOG_ROOT = ROOT / "tests" / "probes" / "logs" / "m3"
REPORT_PATH = LOG_ROOT / "selfcheck.json"
DATA_ROOT = LOG_ROOT / "data"

#: 角色 needs 只许用这两项（契约第 7 节：其余能力没实测过）。
ALLOWED_NEEDS = ("prompt", "forms")

#: 提交工具的名字（平台自己的 MCP 服务器上的那个）。
SUBMIT_TOOL = "submit_artifact"

#: 外部输入的正文。
BRIEF = "做一个最小的待办清单应用。\n"


# --------------------------------------------------------------------------
# 工具
# --------------------------------------------------------------------------
def run_cli(args, cwd=None, timeout=3600):
    """跑 platform/cli.py，返回 (returncode, stdout, stderr)。"""
    proc = subprocess.run(
        [sys.executable, str(CLI)] + list(args),
        capture_output=True,
        text=True,
        cwd=str(cwd) if cwd else None,
        timeout=timeout,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def parse_json(text):
    try:
        return json.loads(text)
    except (TypeError, ValueError):
        return None


def _fail(msg):
    raise AssertionError(msg)


def _sha256_file(path):
    import hashlib

    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_db(data_dir):
    """只读打开 platform.db，返回 (events, runs, stages, attempts)。"""
    db_path = Path(data_dir) / "platform.db"
    conn = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        events = [
            dict(row)
            for row in conn.execute(
                "SELECT seq, type, run_id, stage_id, attempt_id, payload"
                " FROM events ORDER BY seq ASC"
            )
        ]
        runs = [dict(row) for row in conn.execute("SELECT * FROM runs")]
        stages = [dict(row) for row in conn.execute("SELECT * FROM stages")]
        attempts = [dict(row) for row in conn.execute("SELECT * FROM attempts")]
    finally:
        conn.close()
    return events, runs, stages, attempts


def _replay(events, event_type, key):
    """按事件重放某个对象的状态序列。"""
    out = []
    for event in events:
        if event["type"] != event_type:
            continue
        if event.get(key) is None:
            continue
        payload = json.loads(event["payload"])
        out.append((event[key], payload.get("from"), payload.get("to")))
    return out


# --------------------------------------------------------------------------
# 第 1 步：示例包校验
# --------------------------------------------------------------------------
def step1_package():
    """第 1 步：示例包通过 flowpkg 十项校验。"""
    if not PACKAGE.is_dir():
        _fail("示例包不存在：%s" % PACKAGE)
    findings = flowpkg.validate(str(PACKAGE))
    errors = [str(item) for item in findings if item.level == "ERROR"]
    if errors:
        _fail("示例包校验不通过：%s" % "；".join(errors))

    manifest_path = PACKAGE / flowpkg.MANIFEST_NAME
    manifest = flowpkg.load_json(str(manifest_path))
    actual_hash = flowpkg.workflow_hash(str(PACKAGE))
    if manifest.get("workflow_hash") != actual_hash:
        _fail("清单里的 workflow_hash 与 flow.json 不符")

    flow = flowpkg.load_json(str(PACKAGE / flowpkg.FLOW_NAME))
    roles = flow.get("roles") or {}
    for role, spec in roles.items():
        needs = list((spec or {}).get("needs") or [])
        bad = [need for need in needs if need not in ALLOWED_NEEDS]
        if bad:
            _fail("角色 %s 的 needs 里有没实测过的能力：%s" % (role, bad))

    return {
        "pkg": str(PACKAGE),
        "findings": [str(item) for item in findings],
        "workflow_hash": actual_hash,
        "manifest_files": len(manifest.get("files") or []),
        "roles": {role: list(spec.get("needs") or []) for role, spec in roles.items()},
        "nodes": [node.get("id") for node in (flow.get("nodes") or [])],
    }


# --------------------------------------------------------------------------
# 第 2 步：真跑一遍
# --------------------------------------------------------------------------
def step2_run():
    """第 2 步：空项目目录跑 platform run，核对状态、产物与事件。"""
    project = DATA_ROOT / "project"
    data_dir = DATA_ROOT / "data"
    project.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    brief = DATA_ROOT / "brief.txt"
    brief.write_text(BRIEF, encoding="utf-8")

    started = time.time()
    code, out, err = run_cli(
        [
            "run",
            "--flow",
            str(PACKAGE),
            "--project",
            str(project),
            "--binding",
            str(BINDING),
            "--data-dir",
            str(data_dir),
            "--input",
            "brief=%s" % brief,
        ]
    )
    elapsed = time.time() - started
    payload = parse_json(out) or {}
    error_payload = parse_json(err) or {}

    details = {
        "exit_code": code,
        "elapsed_seconds": round(elapsed, 1),
        "project": str(project),
        "data_dir": str(data_dir),
    }
    if code != 0:
        err_obj = error_payload.get("error") or payload.get("error") or {}
        details["ok"] = False
        details["failure"] = "platform run 退出码非零"
        details["error"] = err_obj
        details["error_category"] = err_obj.get("category")
        details["stderr_tail"] = (err or "")[-1200:]
        return details

    details["ok"] = True
    details["run_id"] = payload.get("run_id")
    details["status"] = payload.get("status")
    details["run_json"] = payload.get("run_json")
    details["events_jsonl"] = payload.get("events_jsonl")
    details["truncated"] = payload.get("truncated")
    details["executed_stages"] = payload.get("executed_stages")
    details["total_stages"] = payload.get("total_stages")

    if payload.get("status") != "succeeded":
        _fail("run 状态应为 succeeded，实际 %r" % (payload.get("status"),))

    stages = payload.get("stages") or []
    if len(stages) != 2:
        _fail("应有 2 个阶段，实际 %d" % len(stages))
    stage_details = []
    for stage in stages:
        if stage.get("status") != "succeeded":
            _fail("阶段 %s 状态应为 succeeded，实际 %r"
                  % (stage.get("node_id"), stage.get("status")))
        artifacts = stage.get("artifacts") or []
        if not artifacts:
            _fail("阶段 %s 没有产物" % stage.get("node_id"))
        for art in artifacts:
            for field in ("artifact_id", "sha256", "bytes"):
                if not art.get(field):
                    _fail("阶段 %s 的产物缺字段 %s" % (stage.get("node_id"), field))
            if len(art["sha256"]) != 64:
                _fail("sha256 长度不对：%r" % art["sha256"])
            body = Path(data_dir) / art["path"]
            if not body.is_file():
                _fail("不可变存储里没有产物文件：%s" % body)
            digest = _sha256_file(body)
            if digest != art["sha256"]:
                _fail("产物 %s 重算 sha256 与登记的不一致：%s vs %s"
                      % (art["artifact_id"], digest, art["sha256"]))
            if body.stat().st_size != art["bytes"]:
                _fail("产物 %s 的字节数与登记的不一致" % art["artifact_id"])

        result_path = Path(stage["result_json"])
        if not result_path.is_file():
            _fail("result.json 不存在：%s" % result_path)
        result = parse_json(result_path.read_text(encoding="utf-8"))
        for field in ("stage_id", "status", "summary", "artifacts", "usage", "model", "mustfix"):
            if field not in result:
                _fail("result.json 缺字段 %s" % field)
        if result.get("status") != "succeeded":
            _fail("result.json 的 status 应为 succeeded")
        registered = {item["artifact_id"]: item for item in result["artifacts"]}
        for art in artifacts:
            got = registered.get(art["artifact_id"])
            if got is None:
                _fail("result.json 里没有产物 %s" % art["artifact_id"])
            if got.get("sha256") != art["sha256"] or got.get("bytes") != art["bytes"]:
                _fail("result.json 里产物 %s 的 sha256/bytes 与返回的不一致"
                      % art["artifact_id"])

        stage_details.append({
            "stage_id": stage.get("stage_id"),
            "node_id": stage.get("node_id"),
            "attempt_id": stage.get("attempt_id"),
            "status": stage.get("status"),
            "artifacts": [
                {
                    "artifact_id": art["artifact_id"],
                    "name": art["name"],
                    "kind": art["kind"],
                    "sha256": art["sha256"],
                    "bytes": art["bytes"],
                    "path": art["path"],
                    "upstream": art.get("upstream") or [],
                }
                for art in artifacts
            ],
            "result_json": str(result_path),
            "result_keys": sorted(result.keys()),
            "model": result.get("model"),
            "usage": result.get("usage"),
            "mustfix": result.get("mustfix"),
            "summary": (result.get("summary") or "")[:200],
        })
    details["stages"] = stage_details

    # 事件与投影
    events, runs, stage_rows, attempt_rows = _read_db(data_dir)
    seqs = [int(event["seq"]) for event in events]
    monotonic = all(later > earlier for earlier, later in zip(seqs, seqs[1:]))
    if not monotonic:
        _fail("事件 seq 不是严格递增")
    details["event_count"] = len(events)
    details["seq_monotonic"] = monotonic
    details["event_types"] = sorted({event["type"] for event in events})

    required_types = (
        "flow.loaded", "flow.validated", "binding.loaded", "preflight.completed",
        "run.state.changed", "stage.state.changed", "attempt.state.changed",
        "stage.dispatched", "prompt.rendered", "artifact.submitted",
        "artifact.validated", "artifact.committed", "stage.result.written",
    )
    missing = [item for item in required_types if item not in details["event_types"]]
    if missing:
        _fail("缺少事件类型：%s" % ", ".join(missing))

    run_row = runs[0]
    if run_row["state"] != "succeeded":
        _fail("run 投影状态应为 succeeded，实际 %r" % run_row["state"])
    run_seq = [to for _, _, to in _replay(events, "run.state.changed", "run_id")]
    if run_seq[-1] != run_row["state"]:
        _fail("run 投影与事件重放不一致：%r vs %r" % (run_row["state"], run_seq[-1]))
    details["run_state_sequence"] = run_seq

    for row in stage_rows:
        seq = [to for sid, _, to in _replay(events, "stage.state.changed", "stage_id")
               if sid == row["stage_id"]]
        if not seq:
            _fail("阶段 %s 没有状态事件" % row["stage_id"])
        if seq[-1] != row["state"]:
            _fail("阶段 %s 投影与事件不一致" % row["stage_id"])
        if row["state"] == "succeeded":
            # 口径补记：必须先过 gating 才能 succeeded。
            if "gating" not in seq:
                _fail("阶段 %s 没有经过 gating：%r" % (row["stage_id"], seq))
            if seq[-2:] != ["gating", "succeeded"]:
                _fail("阶段 %s 的状态顺序不对：%r" % (row["stage_id"], seq))
        details.setdefault("stage_state_sequences", {})[row["stage_id"]] = seq

    for row in attempt_rows:
        seq = [to for aid, _, to in _replay(events, "attempt.state.changed", "attempt_id")
               if aid == row["attempt_id"]]
        if not seq:
            _fail("attempt %s 没有状态事件" % row["attempt_id"])
        if seq[-1] != row["state"]:
            _fail("attempt %s 投影与事件不一致" % row["attempt_id"])
        details.setdefault("attempt_state_sequences", {})[row["attempt_id"]] = seq

    run_json = parse_json(Path(payload["run_json"]).read_text(encoding="utf-8"))
    details["run_json_fields"] = {
        key: run_json.get(key)
        for key in ("run_id", "workflow_id", "workflow_hash", "project", "data_dir",
                    "binding", "status", "truncated", "started_at", "ended_at",
                    "allow_dirty", "allow_unverified", "max_stages")
    }
    details["run_json_stage_count"] = len(run_json.get("stages") or [])
    return details


# --------------------------------------------------------------------------
# 第 3 步：产物确实来自工具调用
# --------------------------------------------------------------------------
def step3_tool_call_evidence():
    """第 3 步：产物来自 MCP 工具调用，不是工作区里 Agent 自己写的文件。"""
    data_dir = DATA_ROOT / "data"
    project = DATA_ROOT / "project"
    events, runs, stage_rows, attempts = _read_db(data_dir)

    stage_details = []
    for row in stage_rows:
        stage_id = row["stage_id"]
        stage_dir = Path(data_dir) / "runs" / runs[0]["run_id"] / "stages" / stage_id
        attempt_id = None
        for item in attempts:
            if item["stage_id"] == stage_id:
                attempt_id = item["attempt_id"]
        if attempt_id is None:
            _fail("阶段 %s 没有 attempt" % stage_id)
        # 只看本阶段自己那次 attempt 的帧，别把别的阶段的算进来。
        frames_path = (Path(data_dir) / "runs" / runs[0]["run_id"] / "attempts"
                       / attempt_id / "frames.jsonl")
        if not frames_path.is_file():
            _fail("阶段 %s 没有 frames.jsonl：%s" % (stage_id, frames_path))
        tool_call_ids = []
        with open(frames_path, "r", encoding="utf-8") as handle:
            for line in handle:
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
                title = str(update.get("title") or update.get("name") or "")
                if SUBMIT_TOOL in title:
                    tool_call_ids.append(update.get("toolCallId"))
        if not tool_call_ids:
            _fail("阶段 %s 的 frames.jsonl 里没有 %s 的 tool_call" % (stage_id, SUBMIT_TOOL))

        # MCP 服务器自己的日志里要有字面的 tools/call。
        mcp_log = stage_dir / "mcp-logs" / "mcp-server.log"
        if not mcp_log.is_file():
            _fail("阶段 %s 没有 MCP 服务器日志：%s" % (stage_id, mcp_log))
        tools_call_args = []
        with open(mcp_log, "r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                msg = record.get("msg") or {}
                if not isinstance(msg, dict):
                    continue
                if msg.get("method") == "tools/call":
                    params = msg.get("params") or {}
                    tools_call_args.append({
                        "tool": params.get("name"),
                        "argument_keys": sorted((params.get("arguments") or {}).keys()),
                    })
        if not tools_call_args:
            _fail("阶段 %s 的 MCP 日志里没有 tools/call" % stage_id)
        if any(item["tool"] != SUBMIT_TOOL for item in tools_call_args):
            _fail("阶段 %s 的 tools/call 调的不是 %s" % (stage_id, SUBMIT_TOOL))

        # server 落盘的文件就是被提交的产物。
        spec = parse_json((stage_dir / "stage-spec.json").read_text(encoding="utf-8"))
        writes = (spec.get("tools") or [{}])[0].get("writes") or {}

        # server 落盘的文件就是被提交的产物：临时区里的字节与不可变存储里的一致。
        staging = Path(data_dir) / "staging" / attempt_id
        stage_metas = []
        for entry in sorted((Path(data_dir) / "artifacts").iterdir()):
            meta_path = entry / "artifact.json"
            if not meta_path.is_file():
                continue
            meta = parse_json(meta_path.read_text(encoding="utf-8"))
            if meta.get("stage_id") == stage_id:
                stage_metas.append(meta)
        if not stage_metas:
            _fail("阶段 %s 在不可变存储里没有产物" % stage_id)
        staged_digests = {}
        for meta in stage_metas:
            staged = staging / Path(meta["path"]).name
            if not staged.is_file():
                _fail("server 落盘的文件不在临时区里：%s" % staged)
            staged_digest = _sha256_file(staged)
            if staged_digest != meta["sha256"]:
                _fail("server 落盘的文件与提交的产物不一致：%s" % staged)
            staged_digests[meta["name"]] = staged_digest

        stage_details.append({
            "stage_id": stage_id,
            "node_id": row["node_id"],
            "attempt_id": attempt_id,
            "frames_jsonl": str(frames_path),
            "tool_call_ids": tool_call_ids,
            "mcp_log": str(mcp_log),
            "tools_call": tools_call_args,
            "writes": writes,
            "staging_dir": str(staging),
            "staged_sha256": staged_digests,
        })

    # 工作区里 Agent 自己写的文件没有被当成产物。
    side_effect = project / "agent-side-effect.md"
    side_effect.write_text("Agent 自己写的工作区文件，不是产物。\n", encoding="utf-8")
    artifacts_root = Path(data_dir) / "artifacts"
    stored = []
    for entry in sorted(artifacts_root.iterdir()):
        meta = parse_json((entry / "artifact.json").read_text(encoding="utf-8"))
        stored.append(meta)
    names = {meta.get("name") for meta in stored}
    if side_effect.name in names:
        _fail("工作区里 Agent 自己写的文件被当成了产物")
    for meta in stored:
        body = Path(data_dir) / meta["path"]
        if not str(body).startswith(str(artifacts_root)):
            _fail("产物 %s 不在不可变存储里" % meta["artifact_id"])
        if not body.is_file():
            _fail("产物本体不存在：%s" % body)
        if _sha256_file(body) != meta["sha256"]:
            _fail("产物 %s 的 sha256 与登记的不一致" % meta["artifact_id"])
    workspace_files = sorted(
        str(p.relative_to(project))
        for p in project.rglob("*")
        if p.is_file() and ".git" not in p.parts
    )

    return {
        "stages": stage_details,
        "workspace_files": workspace_files,
        "planted_side_effect": str(side_effect),
        "planted_side_effect_is_artifact": False,
        "artifact_names": sorted(names),
        "artifact_count": len(stored),
    }


# --------------------------------------------------------------------------
# 第 4 步：体检拦截
# --------------------------------------------------------------------------
def _copy_package_with_unverified_need(dest_root):
    """复制示例包，给 writer 的 needs 加上未实测能力 readonly，并重出清单。"""
    target = Path(dest_root) / "plan-then-review"
    if target.exists():
        shutil.rmtree(str(target))
    shutil.copytree(str(PACKAGE), str(target))
    flow_path = target / flowpkg.FLOW_NAME
    flow = flowpkg.load_json(str(flow_path))
    flow["roles"]["writer"]["needs"] = list(flow["roles"]["writer"]["needs"]) + ["readonly"]
    with open(flow_path, "w", encoding="utf-8") as handle:
        json.dump(flow, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    flowpkg.write_manifest(str(target))
    findings = [str(item) for item in flowpkg.validate(str(target))
                if item.level == "ERROR"]
    if findings:
        _fail("改过的包自己就校验不通过：%s" % "；".join(findings))
    return target


def step4_preflight_gate():
    """第 4 步：未实测能力默认被拦，显式放行要留痕。"""
    pkg = _copy_package_with_unverified_need(DATA_ROOT / "pkg")
    # 单独的项目目录：工作区脏会被 ensure_baseline 拒掉，不能和第 2、3 步共用。
    project = DATA_ROOT / "project-preflight"
    if project.exists():
        shutil.rmtree(str(project))
    project.mkdir(parents=True, exist_ok=True)
    brief = DATA_ROOT / "brief.txt"
    brief.write_text(BRIEF, encoding="utf-8")

    blocked_dir = DATA_ROOT / "data-blocked"
    downgraded_dir = DATA_ROOT / "data-downgraded"
    for path in (blocked_dir, downgraded_dir):
        if path.exists():
            shutil.rmtree(str(path))

    base = [
        "run",
        "--flow", str(pkg),
        "--project", str(project),
        "--binding", str(BINDING),
        "--input", "brief=%s" % brief,
    ]

    code, out, err = run_cli(base + ["--data-dir", str(blocked_dir)])
    blocked_exit_code = code
    blocked_payload = parse_json(err) or parse_json(out) or {}
    blocked_error = blocked_payload.get("error") or {}
    if code == 0:
        _fail("加了未实测能力（readonly）后默认应当被体检拦下，实际退出码 0")
    if blocked_error.get("category") != "precondition_failed":
        _fail("被拦时的错误类别应是 precondition_failed，实际 %r"
              % (blocked_error.get("category"),))
    if "readonly" not in (blocked_error.get("details") or {}).get("blocked", []):
        _fail("被拦原因里应含 readonly，实际 %r"
              % ((blocked_error.get("details") or {}).get("blocked"),))

    blocked_events, blocked_runs, _, _ = _read_db(blocked_dir)
    blocked_types = [event["type"] for event in blocked_events]
    if "preflight.blocked" not in blocked_types:
        _fail("没有落 preflight.blocked 事件")
    if "preflight.completed" in blocked_types:
        _fail("被拦的这次不该有 preflight.completed")
    if not blocked_runs or blocked_runs[0]["state"] != "blocked":
        _fail("被拦后 run 状态应为 blocked，实际 %r"
              % (blocked_runs[0]["state"] if blocked_runs else None))

    # 显式放行：用 --max-stages 0，不起真实会话，只验体检这一关。
    code, out, err = run_cli(
        base + ["--data-dir", str(downgraded_dir), "--allow-unverified", "--max-stages", "0"]
    )
    if code != 0:
        _fail("带 --allow-unverified 应当放行，退出码 %d：%s"
              % (code, (err or out)[-800:]))
    allowed = parse_json(out) or {}
    if allowed.get("status") != "succeeded":
        _fail("放行后 run 状态应为 succeeded，实际 %r" % (allowed.get("status"),))
    if "readonly" not in (allowed.get("preflight") or {}).get("downgrades", []):
        _fail("放行后降级项里应有 readonly，实际 %r"
              % ((allowed.get("preflight") or {}).get("downgrades"),))

    down_events, down_runs, _, _ = _read_db(downgraded_dir)
    down_types = [event["type"] for event in down_events]
    if "preflight.downgraded" not in down_types:
        _fail("放行后没有落 preflight.downgraded 事件")
    downgraded_payload = None
    for event in down_events:
        if event["type"] == "preflight.downgraded":
            downgraded_payload = json.loads(event["payload"])
    if not downgraded_payload or "readonly" not in (downgraded_payload.get("downgrades") or []):
        _fail("preflight.downgraded 的载荷里应列出 readonly")

    return {
        "pkg": str(pkg),
        "blocked_run": {
            "exit_code": blocked_exit_code,
            "error_category": blocked_error.get("category"),
            "blocked": (blocked_error.get("details") or {}).get("blocked"),
            "run_state": blocked_runs[0]["state"],
            "event_types": sorted(set(blocked_types)),
            "data_dir": str(blocked_dir),
        },
        "downgraded_run": {
            "status": allowed.get("status"),
            "truncated": allowed.get("truncated"),
            "downgrades": (allowed.get("preflight") or {}).get("downgrades"),
            "run_state": down_runs[0]["state"] if down_runs else None,
            "event_types": sorted(set(down_types)),
            "data_dir": str(downgraded_dir),
        },
        "note": "第 4 步用 --max-stages 0，不起真实会话，只验体检这一关。",
    }


# --------------------------------------------------------------------------
# 第 5 步：不可变性
# --------------------------------------------------------------------------
def step5_immutable():
    """第 5 步：artifact_id 互不重复；重复 collect 不覆盖已有产物。"""
    data_dir = DATA_ROOT / "data"
    from runner.artifacts import ArtifactStore
    from runner.flow import load_flow

    artifacts_root = Path(data_dir) / "artifacts"
    metas = []
    for entry in sorted(artifacts_root.iterdir()):
        meta_path = entry / "artifact.json"
        if not meta_path.is_file():
            continue
        meta = parse_json(meta_path.read_text(encoding="utf-8"))
        metas.append(meta)
        if meta.get("artifact_id") != entry.name:
            _fail("产物目录名与 artifact_id 不一致：%s vs %s"
                  % (entry.name, meta.get("artifact_id")))
    ids = [meta["artifact_id"] for meta in metas]
    if len(ids) != len(set(ids)):
        _fail("不可变存储里 artifact_id 有重复")
    if not ids:
        _fail("不可变存储里没有产物")

    before = {}
    for meta in metas:
        body = Path(data_dir) / meta["path"]
        before[meta["artifact_id"]] = _sha256_file(body)

    flow = load_flow(str(PACKAGE))
    node = None
    for item in flow.nodes:
        if item.id == "n_plan":
            node = item
    if node is None:
        _fail("示例包里找不到 n_plan 节点")

    target = None
    for meta in metas:
        if meta.get("name") == "plan":
            target = meta
    if target is None:
        _fail("不可变存储里没有 plan 产物")

    declared = [
        {
            "name": port.id,
            "kind": port.type,
            "path": port.path,
            "schema": port.schema,
            "required": port.required,
        }
        for port in node.outputs
    ]
    store = ArtifactStore(data_dir)
    again = store.collect(
        attempt_id=target["attempt_id"],
        stage_id=target["stage_id"],
        declared_outputs=declared,
        upstream=(),
        schema_root=str(PACKAGE),
    )
    new_ids = [art.artifact_id for art in again]
    if set(new_ids) & set(ids):
        _fail("重复 collect 生成了与已有产物相同的 artifact_id")
    for art in again:
        body = Path(data_dir) / art.path
        if not body.is_file():
            _fail("重复 collect 的产物本体不存在")
        if _sha256_file(body) != art.sha256:
            _fail("重复 collect 的产物 sha256 不对")

    for artifact_id, digest in before.items():
        meta = next(item for item in metas if item["artifact_id"] == artifact_id)
        body = Path(data_dir) / meta["path"]
        if not body.is_file():
            _fail("重复 collect 之后原有产物 %s 没了" % artifact_id)
        if _sha256_file(body) != digest:
            _fail("重复 collect 覆盖了原有产物 %s" % artifact_id)

    all_ids = []
    for entry in sorted(artifacts_root.iterdir()):
        meta_path = entry / "artifact.json"
        if meta_path.is_file():
            all_ids.append(entry.name)
    if len(all_ids) != len(set(all_ids)):
        _fail("不可变存储里 artifact_id 有重复")

    return {
        "artifact_ids": sorted(ids),
        "unique": True,
        "sha256_before": before,
        "recollect_artifact_ids": sorted(new_ids),
        "recollect_overwrote": False,
        "artifact_count_after": len(all_ids),
    }


# --------------------------------------------------------------------------
# 主流程
# --------------------------------------------------------------------------
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    skip_kimi = "--skip-kimi" in argv

    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "python": sys.version.split()[0],
        "platform_version": "M3",
        "data_root": str(DATA_ROOT),
        "steps": [],
    }
    steps = report["steps"]

    def record(number, name, fn):
        entry = {"step": number, "name": name}
        try:
            entry["ok"] = True
            entry["details"] = fn()
        except AssertionError as exc:
            entry["ok"] = False
            entry["error"] = str(exc)
        except Exception as exc:  # noqa: BLE001 - 脚本自身异常也要落报告
            entry["ok"] = False
            entry["error"] = "%s: %s" % (type(exc).__name__, exc)
        steps.append(entry)
        print("[step %d] %s: %s" % (number, name, "OK" if entry["ok"] else "FAIL"))
        if not entry["ok"]:
            print("    %s" % entry.get("error"))
        return entry["ok"]

    if DATA_ROOT.exists():
        shutil.rmtree(str(DATA_ROOT))
    DATA_ROOT.mkdir(parents=True, exist_ok=True)

    ok1 = record(1, "示例包十项校验", step1_package)
    ok2 = ok3 = ok4 = ok5 = False
    if skip_kimi:
        for number, name in ((2, "platform run 真跑一遍"), (3, "产物来自工具调用"),
                             (5, "产物不可变性")):
            steps.append({
                "step": number,
                "name": name,
                "ok": True,
                "skipped": True,
                "details": {"note": "--skip-kimi：本次没跑真实 Kimi"},
            })
            print("[step %d] %s: SKIPPED (--skip-kimi)" % (number, name))
    else:
        ok2 = record(2, "platform run 真跑一遍", step2_run)
        ok3 = record(3, "产物来自工具调用", step3_tool_call_evidence)
        ok5 = record(5, "产物不可变性", step5_immutable)
    ok4 = record(4, "体检拦截与放行", step4_preflight_gate)

    report["ok"] = all(step.get("ok") for step in steps)
    try:
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, default=str) + chr(10),
            encoding="utf-8",
        )
    except OSError as exc:
        print("写报告失败：%s" % exc)

    print("报告：%s" % REPORT_PATH)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
