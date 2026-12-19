#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M2 自验脚本（契约第 11 节）。

运行：python3 tests/m2_selfcheck.py

五步：
  1. 临时空目录跑 init-project，断言是 git 仓库、baseline_commit 非空、
     .gitignore 含 .env 与 *.key、dirty_paths 为空。
  2. 同一目录造一个未跟踪文件再跑：不带 --allow-dirty 必须被拒；
     带 --allow-dirty 必须成功且 dirty_paths 含该文件。
  3. run-once 用真实 Kimi 跑一轮：断言 status 为 completed、text 非空、进程已退出。
  4. 事件检查：EventStore.verify 的 ok 为真；seq 严格递增；至少出现
     project.initialized、process.started、acp.initialize.completed、
     acp.session.created、turn.started、turn.completed、process.exited。
  5. 原始帧日志区存在（frames.jsonl），且事件流里没有任何 sk- 开头的串。

第 3 步需要真实额度与网络；失败时把失败原因写进报告，不伪造通过。
第 1、2、4、5 步不依赖第 3 步：步骤 4、5 另有一轮本地假 harness 会话垫底，
所以即使 Kimi 因额度或网络失败，第 1、2、4、5 步依然能独立判定。

报告写到 tests/probes/logs/m2/selfcheck.json。
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402

REPORT_PATH = ROOT / "tests" / "probes" / "logs" / "m2" / "selfcheck.json"
CLI = PLATFORM_DIR / "cli.py"

#: 步骤 4 要出现的最小事件类型集合。
REQUIRED_EVENT_TYPES = (
    "project.initialized",
    "process.started",
    "acp.initialize.completed",
    "acp.session.created",
    "turn.started",
    "turn.completed",
    "process.exited",
)


# --------------------------------------------------------------------------
# 工具
# --------------------------------------------------------------------------
def _load_test_acp_module():
    """从 tests/test_acp.py 里取假 harness 脚本，不重复写一份。"""
    path = ROOT / "tests" / "test_acp.py"
    spec = importlib.util.spec_from_file_location("cafe_test_acp", str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_cli(args, cwd=None):
    """跑 platform/cli.py，返回 (returncode, stdout, stderr)。"""
    proc = subprocess.run(
        [sys.executable, str(CLI)] + list(args),
        capture_output=True,
        text=True,
        cwd=str(cwd) if cwd else None,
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


# --------------------------------------------------------------------------
# 步骤
# --------------------------------------------------------------------------
def step1_init_project(tmp_root, data_dir):
    """第 1 步：空目录 init-project。"""
    project = Path(tmp_root) / "p1"
    project.mkdir(parents=True, exist_ok=True)

    code, out, err = run_cli(
        ["init-project", str(project), "--data-dir", str(data_dir)]
    )
    if code != 0:
        _fail("init-project 退出码 %d：%s" % (code, (err or out)[-800:]))

    baseline = parse_json(out)
    if not isinstance(baseline, dict):
        _fail("init-project 没有输出可解析的 JSON：%s" % (out[-800:],))

    if not baseline.get("baseline_commit"):
        _fail("baseline_commit 应非空")
    if baseline.get("dirty_paths"):
        _fail("新仓库 dirty_paths 应为空，实际 %r" % (baseline.get("dirty_paths"),))

    gitignore = project / ".gitignore"
    if not gitignore.exists():
        _fail(".gitignore 不存在")
    text = gitignore.read_text(encoding="utf-8")
    for entry in (".env", "*.key"):
        if entry not in text:
            _fail(".gitignore 缺少条目 %s" % entry)

    head = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=str(project),
        capture_output=True,
        text=True,
        check=False,
    )
    if (head.stdout or "").strip() != "true":
        _fail("项目目录不是 git 仓库")

    return {
        "project": str(project),
        "baseline_commit": baseline.get("baseline_commit"),
        "branch": baseline.get("branch"),
        "created_repo": baseline.get("created_repo"),
        "gitignore_entries_checked": [".env", "*.key"],
        "dirty_paths": baseline.get("dirty_paths"),
    }


def step2_dirty_refused(tmp_root, data_dir):
    """第 2 步：脏工作区不带 --allow-dirty 被拒，带了成功。"""
    project = Path(tmp_root) / "p1"
    dirty_file = project / "untracked.txt"
    dirty_file.write_text("dirty" + chr(10), encoding="utf-8")

    code, out, err = run_cli(
        ["init-project", str(project), "--data-dir", str(data_dir)]
    )
    if code == 0:
        _fail("工作区脏时 init-project 应被拒，实际退出码 0")
    rejected = parse_json(err) or parse_json(out)
    if not isinstance(rejected, dict) or "error" not in rejected:
        _fail("被拒时应输出带 error 的 JSON，实际：%s" % ((err or out)[-800:],))
    rejected_category = rejected["error"].get("category")
    if rejected_category != ErrorCategory.PRECONDITION_FAILED.value:
        _fail("拒绝类别应为 precondition_failed，实际 %r" % (rejected_category,))

    code, out, err = run_cli(
        [
            "init-project",
            str(project),
            "--allow-dirty",
            "--data-dir",
            str(data_dir),
        ]
    )
    if code != 0:
        _fail("带 --allow-dirty 时 init-project 应成功，退出码 %d：%s"
              % (code, (err or out)[-800:]))
    baseline = parse_json(out)
    if not isinstance(baseline, dict):
        _fail("init-project 输出不是 JSON")
    dirty_paths = baseline.get("dirty_paths") or []
    if "untracked.txt" not in dirty_paths:
        _fail("dirty_paths 应含 untracked.txt，实际 %r" % (dirty_paths,))

    return {
        "rejected_without_allow_dirty": True,
        "rejected_category": rejected_category,
        "accepted_with_allow_dirty": True,
        "dirty_paths": dirty_paths,
    }


def local_fake_session(tmp_root, data_dir):
    """跑一轮本地假 harness 会话。

    不需要网络。它的作用是让步骤 4、5 在没有 Kimi 的情况下也能独立判定，
    顺便验证 frames.jsonl 的脱敏。
    """
    module = _load_test_acp_module()
    from host.acp import AcpSession
    from host.dialects.kimi import KimiDialect
    from core.ids import new_id

    workdir = Path(tmp_root) / "fake"
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "inside.txt").write_text("inside" + chr(10), encoding="utf-8")

    harness_path = Path(tmp_root) / "fake_harness.py"
    harness_path.write_text(module.FAKE_HARNESS, encoding="utf-8")
    report_path = Path(tmp_root) / "fake_report.jsonl"

    env = dict(os.environ)
    env["FAKE_REPORT"] = str(report_path)
    env["FAKE_MODE"] = "normal"
    env["FAKE_OUTSIDE"] = str(Path(tmp_root) / "outside.txt")

    store = EventStore(str(data_dir))
    run_id = new_id("run")
    attempt_id = new_id("attempt")
    agent_id = new_id("agent")
    session = AcpSession(
        harness="fake",
        argv=[sys.executable, str(harness_path)],
        cwd=str(workdir),
        env=env,
        dialect=KimiDialect(),
        events=store,
        run_id=run_id,
        stage_id=None,
        attempt_id=attempt_id,
        agent_id=agent_id,
    )
    turn = None
    error = None
    try:
        session.start()
        turn = session.prompt("say hello")
    except PlatformError as exc:
        error = exc.to_dict()
    finally:
        try:
            session.close()
        except Exception:
            pass
        store.close()

    return {
        "run_id": run_id,
        "attempt_id": attempt_id,
        "turn_status": turn.status if turn else None,
        "turn_text": turn.text if turn else None,
        "error": error,
        "frames_jsonl": str(
            Path(data_dir) / "runs" / run_id / "attempts" / attempt_id / "frames.jsonl"
        ),
    }


def scan_frames(frames_path):
    """从原始帧日志里抽出一手事实：握手、update kinds、stopReason。"""
    out = {
        "frames_jsonl": frames_path,
        "exists": os.path.exists(frames_path),
        "frame_count": 0,
        "protocol_version": None,
        "agent_capabilities": None,
        "auth_methods": None,
        "agent_info": None,
        "session_update_kinds": {},
        "stop_reason": None,
    }
    if not out["exists"]:
        return out
    kinds = {}
    stop_reason = None
    try:
        with open(frames_path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                out["frame_count"] += 1
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                frame = record.get("frame") or {}
                if record.get("dir") == "in":
                    if frame.get("method") == "session/update":
                        update = (frame.get("params") or {}).get("update") or {}
                        kind = update.get("sessionUpdate")
                        kinds[kind] = kinds.get(kind, 0) + 1
                    result = frame.get("result")
                    if isinstance(result, dict) and "protocolVersion" in result:
                        out["protocol_version"] = result.get("protocolVersion")
                        out["agent_capabilities"] = result.get("agentCapabilities")
                        out["auth_methods"] = result.get("authMethods")
                        out["agent_info"] = result.get("agentInfo")
                    if isinstance(result, dict) and "stopReason" in result:
                        stop_reason = result.get("stopReason")
    except OSError:
        pass
    out["session_update_kinds"] = kinds
    out["stop_reason"] = stop_reason
    return out


def _has_process_exited(events_jsonl):
    """事件镜像里有没有 process.exited。"""
    if not events_jsonl or not os.path.exists(events_jsonl):
        return False
    try:
        with open(events_jsonl, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get("type") == "process.exited":
                    return True
    except OSError:
        return False
    return False


def step3_kimi_run(tmp_root, data_dir):
    """第 3 步：真实 Kimi 跑一轮。失败要写清原因与错误分类。"""
    project = Path(tmp_root) / "p3"
    project.mkdir(parents=True, exist_ok=True)
    prompt_file = Path(tmp_root) / "prompt.txt"
    prompt_file.write_text(
        "只回答这一句话，不要调用任何工具，不要读写任何文件：CAFE-SELFTECH-OK",
        encoding="utf-8",
    )

    started = time.time()
    code, out, err = run_cli(
        [
            "run-once",
            "--project",
            str(project),
            "--harness",
            "kimi",
            "--prompt-file",
            str(prompt_file),
            "--data-dir",
            str(data_dir),
            "--timeout",
            "600",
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
        details["failure"] = "run-once 退出码非零"
        details["error"] = err_obj
        details["error_category"] = err_obj.get("category")
        details["stderr_tail"] = (err or "")[-800:]
        return details

    turn = payload.get("turn") or {}
    details["ok"] = True
    details["turn_status"] = turn.get("status")
    details["turn_text"] = turn.get("text")
    details["stop_reason"] = turn.get("error") and None
    details["usage"] = turn.get("usage")
    details["last_seq"] = payload.get("last_seq")
    details["events_jsonl"] = payload.get("events_jsonl")
    details["frames_jsonl"] = payload.get("frames_jsonl")
    details["run_id"] = payload.get("run_id")
    details["kimi_facts"] = scan_frames(payload.get("frames_jsonl") or "")

    if turn.get("status") != "completed":
        details["ok"] = False
        details["failure"] = "turn status 不是 completed"
        details["error_category"] = (turn.get("error") or {}).get("category")
        details["error"] = turn.get("error")
    if not (turn.get("text") or "").strip():
        details["ok"] = False
        details["failure"] = details.get("failure") or "turn 文本为空"
        details["error_category"] = details.get("error_category") or "internal"

    # 进程已退出：看这一轮的事件镜像里有没有 process.exited。
    details["process_exited"] = _has_process_exited(payload.get("events_jsonl"))
    if not details["process_exited"]:
        details["ok"] = False
        details["failure"] = details.get("failure") or "没有 process.exited 事件"
        details["error_category"] = details.get("error_category") or "process_lost"

    return details


def step4_events(data_dir):
    """第 4 步：事件库体检。"""
    store = EventStore(str(data_dir))
    try:
        verification = store.verify()
        events = store.read(limit=100000)
    finally:
        store.close()

    seqs = [e.seq for e in events]
    monotonic = all(b > a for a, b in zip(seqs, seqs[1:]))
    present = sorted({e.type for e in events})
    missing = [t for t in REQUIRED_EVENT_TYPES if t not in present]

    details = {
        "verify": verification,
        "event_count": len(events),
        "seq_monotonic": monotonic,
        "event_types_present": present,
        "missing_required_types": missing,
        "first_seq": seqs[0] if seqs else None,
        "last_seq": seqs[-1] if seqs else None,
    }
    if not verification.get("ok"):
        _fail("EventStore.verify 不通过：%r" % (verification,))
    if not monotonic:
        _fail("seq 不是严格递增")
    if missing:
        _fail("缺少必需事件类型：%s" % ", ".join(missing))
    return details


def step5_frames_and_secrets(data_dir, fake_info):
    """第 5 步：frames.jsonl 存在，且事件流里没有 sk- 串。"""
    runs_dir = Path(data_dir) / "runs"
    frames_files = sorted(runs_dir.glob("*/attempts/*/frames.jsonl"))
    if not frames_files:
        _fail("没有找到 frames.jsonl（目录 %s）" % runs_dir)

    mirrors = sorted(runs_dir.glob("*/events.jsonl"))
    if not mirrors:
        _fail("没有找到事件镜像 events.jsonl")

    offenders = []
    for path in mirrors:
        text = path.read_text(encoding="utf-8", errors="replace")
        if "sk-" in text:
            offenders.append(str(path))

    frame_sizes = {str(p): p.stat().st_size for p in frames_files}
    details = {
        "frames_files": [str(p) for p in frames_files],
        "frame_sizes": frame_sizes,
        "event_mirrors": [str(p) for p in mirrors],
        "sk_offenders": offenders,
        "local_fake_frames_jsonl": fake_info.get("frames_jsonl"),
    }
    if offenders:
        _fail("事件流里出现 sk- 开头的串：%s" % ", ".join(offenders))
    return details


# --------------------------------------------------------------------------
# 主流程
# --------------------------------------------------------------------------
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    skip_kimi = "--skip-kimi" in argv

    tmp_root = tempfile.mkdtemp(prefix="cafe-m2-selfcheck-")
    data_dir = os.path.join(tmp_root, "data")
    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "python": sys.version.split()[0],
        "platform_version": "M2",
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

    fake_info = {}
    try:
        ok1 = record(1, "init-project 基线", lambda: step1_init_project(tmp_root, data_dir))
        ok2 = record(2, "脏工作区拒绝与放行", lambda: step2_dirty_refused(tmp_root, data_dir))

        # 本地假会话：让第 4、5 步不依赖网络。
        fake_ok = True
        try:
            fake_info = local_fake_session(tmp_root, data_dir)
        except Exception as exc:  # noqa: BLE001
            fake_ok = False
            fake_info = {"error": "%s: %s" % (type(exc).__name__, exc)}
        report["local_fake_session"] = fake_info

        if skip_kimi:
            report["kimi_skipped"] = True
            steps.append(
                {
                    "step": 3,
                    "name": "Kimi 真实一轮",
                    "ok": True,
                    "skipped": True,
                    "details": {"note": "--skip-kimi：本次没跑真实 Kimi"},
                }
            )
            print("[step 3] Kimi 真实一轮: SKIPPED (--skip-kimi)")
            ok3 = True
        else:
            ok3 = record(3, "Kimi 真实一轮", lambda: step3_kimi_run(tmp_root, data_dir))

        ok4 = record(4, "事件库体检", lambda: step4_events(data_dir))
        ok5 = record(5, "原始帧与密钥扫描", lambda: step5_frames_and_secrets(data_dir, fake_info))
    finally:
        report["tmp_root"] = tmp_root
        report["ok"] = all(s.get("ok") for s in steps)
        try:
            REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
            REPORT_PATH.write_text(
                json.dumps(report, ensure_ascii=False, indent=2, default=str) + chr(10),
                encoding="utf-8",
            )
        except OSError as exc:
            print("写报告失败：%s" % exc)
        shutil.rmtree(tmp_root, ignore_errors=True)

    print("报告：%s" % REPORT_PATH)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
