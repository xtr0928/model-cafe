#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5 自验（契约五步）。运行：python3 tests/m5_selfcheck.py [--clean]

数据写 tests/probes/logs/m5/selfcheck-data/（默认不清，只有 --clean 才清）；
报告写 tests/probes/logs/m5/selfcheck.json。每一步各落一份 stepN.json 证据。
不碰 tests/probes/logs/m2..m4 的任何东西。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import socket
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
TESTS_DIR = ROOT / "tests"
for p in (str(PLATFORM_DIR), str(TESTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import flowpkg  # noqa: E402
from core.errors import PlatformError  # noqa: E402
from runner.artifacts import ArtifactStore  # noqa: E402
from runner.state import StateStore  # noqa: E402

from test_m5_service import (  # noqa: E402
    ASSISTANT, BINDING_TEXT, EXAMPLE_PKG, Fixture, HUMAN, OTHER_HUMAN,
    PROFILES_DIR, write_text, read_text,
)

LOG_ROOT = ROOT / "tests" / "probes" / "logs" / "m5"
REPORT_PATH = LOG_ROOT / "selfcheck.json"
DATA_ROOT = LOG_ROOT / "selfcheck-data"

PLAN_REVIEW_FIX = ROOT / "examples" / "flow-packages" / "plan-review-fix"
PUBLIC_BINDING = ROOT / "examples" / "platform.toml"

#: M5 封闭事件清单（13 个）。
KNOWN_EVENT_TYPES = {
    "command.proposed", "command.approved", "command.denied",
    "command.executing", "command.executed", "command.failed",
    "command.expired", "command.conflict", "command.cancelled",
    "approval.granted", "approval.denied",
    "run.cancel_requested", "run.cancel_not_effective",
}

SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]{8,}"),
    re.compile(r"(?i)(?:token|api_key|password|secret)\s*[=:]\s*[\"']?[A-Za-z0-9_\-.+/]{8,}"),
)

all_event_types = set()


def fresh(step):
    d = DATA_ROOT / step
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return Fixture(str(d))


def release(fx):
    """还原桩、关连接，但**不删数据目录**（证据要留着）。"""
    try:
        fx.restore()
    except Exception:
        pass
    try:
        fx.store.close()
    except Exception:
        pass


def record_events(fx):
    """收集命令域的事件类型（command.* / approval.* / run.cancel_*）。

    夹具造 run 时落的 binding.loaded、真实 run.start 落的 run.state.changed
    是 M2/M3 的运行事件，不在这 13 个命令事件清单里，不能混进来算「越界」。
    """
    types = [e.type for e in fx.store.read()]
    all_event_types.update(t for t in types
                           if t.startswith(("command.", "approval.", "run.cancel")))
    return types


def types_of(fx, command_id):
    return [e.type for e in fx.store.read() if getattr(e, "payload", None) and
            (e.payload.get("command_id") == command_id or e.type == "approval.granted")]


def do_propose(fx, request):
    out = fx.control.propose(request)
    return out


def step1():
    details = {}
    fx = fresh("step1")
    try:
        calls = fx.stub("run.start")
        req = fx.request()
        out = do_propose(fx, req)
        cid = req["command_id"]
        details["propose_code"] = out.get("code")
        details["proposed_state"] = fx.commands.get(cid)["state"]
        deny = fx.control.execute(cid)
        details["denied_execute"] = {"ok": deny.get("ok"), "code": deny.get("code")}
        details["state_after_denied"] = fx.commands.get(cid)["state"]
        details["calls_after_denied"] = len(calls)

        ap = out["approval"]["approval_id"]
        approved = fx.control.approve(ap, actor=dict(OTHER_HUMAN))
        details["approve_ok"] = approved.get("ok")
        res = fx.control.execute(cid)
        details["executed"] = {"ok": res.get("ok"), "code": res.get("code")}
        details["calls_after_execute"] = len(calls)
        details["final_state"] = fx.commands.get(cid)["state"]

        evs = fx.store.read()
        seq_types = []
        for e in evs:
            if e.type in ("command.proposed", "approval.granted", "command.approved",
                          "command.executing", "command.executed"):
                if e.type == "approval.granted" or (e.payload or {}).get("command_id") == cid:
                    seq_types.append(e.type)
        details["event_seq"] = seq_types
        record_events(fx)
        ok = (details["propose_code"] == "proposed"
              and details["state_after_denied"] == "proposed"
              and details["calls_after_denied"] == 0
              and deny.get("ok") is False and deny.get("code") == "approval_required"
              and details["calls_after_execute"] == 1
              and res.get("ok") is True and res.get("code") == "executed"
              and details["final_state"] == "executed"
              and seq_types == ["command.proposed", "approval.granted", "command.approved",
                                "command.executing", "command.executed"])
        details["ok"] = ok
        return ok, details
    finally:
        release(fx)


def _conflict_case(step, request_factory, mutate, revision_fn):
    fx = fresh(step)
    try:
        calls = fx.stub(request_factory()["type"])
        req = request_factory()
        out = do_propose(fx, req)
        cid = req["command_id"]
        if out.get("code") != "proposed":
            return False, {"propose_code": out.get("code")}
        fx.control.approve(out["approval"]["approval_id"], actor=dict(OTHER_HUMAN))
        rev_before = revision_fn(fx)
        mutate(fx, req)
        rev_after = revision_fn(fx)
        res = fx.control.execute(cid)
        evs = [e.type for e in fx.store.read() if e.type == "command.conflict"]
        record_events(fx)
        details = {
            "revision_before": rev_before, "revision_after": rev_after,
            "execute_code": res.get("code"), "execute_reason": res.get("reason"),
            "state": fx.commands.get(cid)["state"], "calls": len(calls),
            "command_conflict_events": len(evs),
        }
        ok = (rev_before != rev_after and res.get("ok") is False
              and res.get("code") == "conflict" and res.get("reason") == "revision_conflict"
              and details["state"] == "conflict" and details["calls"] == 0
              and details["command_conflict_events"] >= 1)
        details["ok"] = ok
        return ok, details
    finally:
        release(fx)


def step2():
    details = {}

    # a) 改产物（run 目标）
    def req_a(fx=None):
        return None

    fx_holder = {}

    def a():
        fx = fresh("step2a")
        fx_holder["fx"] = fx
        try:
            calls = fx.stub("run.cancel")
            run_id = fx.make_run("run_art")
            req = fx.request(type="run.cancel", target={"kind": "run", "id": run_id},
                             params={"reason": "自验"})
            return calls, req, run_id
        except Exception:
            release(fx)
            raise

    fx = fresh("step2a")
    try:
        calls = fx.stub("run.cancel")
        run_id = fx.make_run("run_art")
        req = fx.request(type="run.cancel", target={"kind": "run", "id": run_id},
                         params={"reason": "自验"})
        out = do_propose(fx, req)
        fx.control.approve(out["approval"]["approval_id"], actor=dict(OTHER_HUMAN))
        rev_before = fx.revision.run_revision(run_id)
        artifact = fx.artifacts[0]
        meta_path = Path(fx.data) / "artifacts" / artifact.artifact_id / "artifact.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["sha256"] = "f" * 64
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, sort_keys=True), encoding="utf-8")
        rev_after = fx.revision.run_revision(run_id)
        res = fx.control.execute(req["command_id"])
        evs = [e.type for e in fx.store.read() if e.type == "command.conflict"]
        record_events(fx)
        details["artifact"] = {"revision_before": rev_before, "revision_after": rev_after,
                               "code": res.get("code"), "state": fx.commands.get(req["command_id"])["state"],
                               "calls": len(calls), "conflict_events": len(evs)}
        details["artifact"]["ok"] = (rev_before != rev_after and res.get("code") == "conflict"
                                     and details["artifact"]["calls"] == 0
                                     and details["artifact"]["state"] == "conflict")
    finally:
        release(fx)

    # b) 改绑定（binding 目标）
    fx = fresh("step2b")
    try:
        calls = fx.stub("binding.apply_update")
        req = fx.request(type="binding.apply_update", target={"kind": "binding", "id": fx.binding},
                         params={"binding_path": fx.binding, "new_text": BINDING_TEXT})
        out = do_propose(fx, req)
        fx.control.approve(out["approval"]["approval_id"], actor=dict(OTHER_HUMAN))
        rev_before = fx.revision.binding_revision(fx.binding)
        write_text(fx.binding, BINDING_TEXT + "\n# 改了一行\n")
        rev_after = fx.revision.binding_revision(fx.binding)
        res = fx.control.execute(req["command_id"])
        evs = [e.type for e in fx.store.read() if e.type == "command.conflict"]
        record_events(fx)
        details["binding"] = {"revision_before": rev_before, "revision_after": rev_after,
                              "code": res.get("code"), "state": fx.commands.get(req["command_id"])["state"],
                              "calls": len(calls), "conflict_events": len(evs)}
        details["binding"]["ok"] = (rev_before != rev_after and res.get("code") == "conflict"
                                    and details["binding"]["calls"] == 0)
    finally:
        release(fx)

    # c) 改工作流哈希（workflow 目标）
    fx = fresh("step2c")
    try:
        calls = fx.stub("run.start")
        req = fx.request()
        out = do_propose(fx, req)
        fx.control.approve(out["approval"]["approval_id"], actor=dict(OTHER_HUMAN))
        rev_before = fx.revision.workflow_revision(fx.pkg, fx.binding)
        flow_path = Path(fx.pkg) / "flow.json"
        raw = json.loads(flow_path.read_text(encoding="utf-8"))
        raw["identity"]["name"] = "改了名字"
        flow_path.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
        flowpkg.write_manifest(str(fx.pkg))
        rev_after = fx.revision.workflow_revision(fx.pkg, fx.binding)
        res = fx.control.execute(req["command_id"])
        evs = [e.type for e in fx.store.read() if e.type == "command.conflict"]
        record_events(fx)
        details["workflow"] = {"revision_before": rev_before, "revision_after": rev_after,
                               "code": res.get("code"), "state": fx.commands.get(req["command_id"])["state"],
                               "calls": len(calls), "conflict_events": len(evs)}
        details["workflow"]["ok"] = (rev_before != rev_after and res.get("code") == "conflict"
                                     and details["workflow"]["calls"] == 0)
    finally:
        release(fx)

    ok = all(details[k]["ok"] for k in ("artifact", "binding", "workflow"))
    details["ok"] = ok
    return ok, details


def step3():
    fx = fresh("step3")
    details = {}
    try:
        calls = fx.stub("run.start")
        req = fx.request()
        first = do_propose(fx, req)
        cid = req["command_id"]
        fx.control.approve(first["approval"]["approval_id"], actor=dict(OTHER_HUMAN))
        res = fx.control.execute(cid)
        details["first"] = {"code": res.get("code"), "calls": len(calls)}
        second = fx.control.propose(req)
        details["duplicate"] = {"code": second.get("code"), "calls": len(calls)}
        changed = dict(req)
        changed["reason"] = "换了个理由"
        third = fx.control.propose(changed)
        conflict_events = [e.type for e in fx.store.read() if e.type == "command.conflict"]
        details["changed"] = {"code": third.get("code"), "calls": len(calls),
                              "conflict_events": len(conflict_events)}
        details["final_state"] = fx.commands.get(cid)["state"]
        details["total_calls"] = len(calls)
        record_events(fx)
        ok = (details["first"]["code"] == "executed" and len(calls) == 1
              and second.get("code") == "duplicate" and third.get("code") == "conflict"
              and details["final_state"] == "executed"
              and details["changed"]["conflict_events"] >= 1
              and details["total_calls"] == 1)
        details["ok"] = ok
        return ok, details
    finally:
        release(fx)


def step4():
    details = {}
    # a) 用过的审批：再执行幂等、check 说 approval_already_used
    fx = fresh("step4a")
    try:
        calls = fx.stub("run.start")
        req = fx.request()
        out = do_propose(fx, req)
        cid = req["command_id"]
        ap = out["approval"]["approval_id"]
        fx.control.approve(ap, actor=dict(OTHER_HUMAN))
        fx.control.execute(cid)
        again = fx.control.execute(cid)
        check = fx.approvals.check(fx.commands.get(cid))
        details["used"] = {"again_code": again.get("code"), "calls": len(calls),
                           "check_ok": check.get("ok"), "check_reason": check.get("reason")}
        details["used"]["ok"] = (again.get("code") == "terminal" and len(calls) == 1
                                 and check.get("ok") is False
                                 and check.get("reason") == "approval_already_used")
        record_events(fx)
    finally:
        release(fx)

    # b) 过期审批
    fx = fresh("step4b")
    try:
        calls = fx.stub("run.start")
        req = fx.request()
        out = do_propose(fx, req)
        cid = req["command_id"]
        ap = out["approval"]["approval_id"]
        fx.control.approve(ap, actor=dict(OTHER_HUMAN))
        with fx.store.transaction() as tx:
            tx.execute("UPDATE approvals SET expires_at = ? WHERE approval_id = ?",
                       ("2000-01-01T00:00:00.000+08:00", ap))
        res = fx.control.execute(cid)
        expired_events = [e for e in fx.store.read() if e.type == "command.expired"]
        details["expired"] = {"code": res.get("code"), "state": fx.commands.get(cid)["state"],
                              "calls": len(calls), "expired_events": len(expired_events),
                              "reason": expired_events[0].payload.get("reason") if expired_events else None}
        details["expired"]["ok"] = (res.get("code") == "expired"
                                    and details["expired"]["state"] == "expired"
                                    and len(calls) == 0 and expired_events)
        record_events(fx)
    finally:
        release(fx)

    # c) 助手身份去批准
    fx = fresh("step4c")
    try:
        calls = fx.stub("run.start")
        req = fx.request()
        out = do_propose(fx, req)
        cid = req["command_id"]
        res = fx.control.approve(out["approval"]["approval_id"], actor=dict(ASSISTANT))
        denied = [e for e in fx.store.read() if e.type == "command.denied"]
        details["assistant"] = {"ok": res.get("ok"), "code": res.get("code"),
                                "state": fx.commands.get(cid)["state"],
                                "approval_state": fx.approvals.get(out["approval"]["approval_id"])["state"],
                                "denied_events": len(denied),
                                "denied_reason": denied[-1].payload.get("reason") if denied else None}
        details["assistant"]["ok"] = (res.get("ok") is False and res.get("code") == "actor_not_human"
                                      and details["assistant"]["state"] == "proposed"
                                      and details["assistant"]["approval_state"] == "pending"
                                      and len(denied) >= 1)
        record_events(fx)
    finally:
        release(fx)

    # d) 自批
    fx = fresh("step4d")
    try:
        calls = fx.stub("run.start")
        req = fx.request(requester={"type": "human", "id": "alice"})
        out = do_propose(fx, req)
        res = fx.control.approve(out["approval"]["approval_id"],
                                 actor={"type": "human", "id": "alice"})
        details["self"] = {"ok": res.get("ok"), "code": res.get("code")}
        details["self"]["ok"] = (res.get("ok") is False and res.get("code") == "self_approval")
        record_events(fx)
    finally:
        release(fx)

    ok = all(details[k]["ok"] for k in ("used", "expired", "assistant", "self"))
    details["ok"] = ok
    return ok, details


def step5():
    details = {}
    # a) 事件类型封闭（steps 1-4 全部）
    unknown_types = sorted(t for t in all_event_types if t not in KNOWN_EVENT_TYPES)
    details["event_types"] = sorted(all_event_types)
    details["unknown_types"] = unknown_types

    # b) 密钥扫描（整个 selfcheck-data 的文本内容）
    hits = []
    for path in DATA_ROOT.rglob("*"):
        if not path.is_file():
            continue
        try:
            blob = path.read_bytes().decode("utf-8", errors="replace")
        except OSError:
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(blob):
                hits.append(str(path))
                break
    details["secret_hits"] = hits

    # c) 控制面只绑 127.0.0.1
    fx = fresh("step5")
    srv = None
    thread = None
    try:
        control = fx.control
        from control.service import ControlPlaneServer
        from core.errors import PlatformError as PE
        srv = ControlPlaneServer(control, host="127.0.0.1", port=0)
        port = srv.port
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        ok_loopback = False
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=2):
                ok_loopback = True
        except OSError:
            ok_loopback = False
        other_ip = None
        try:
            for addr in socket.gethostbyname_ex(socket.gethostname())[2]:
                if not addr.startswith("127."):
                    other_ip = addr
                    break
        except OSError:
            other_ip = None
        other_blocked = None
        if other_ip:
            try:
                with socket.create_connection((other_ip, port), timeout=1):
                    other_blocked = False
            except OSError:
                other_blocked = True
        refuse_all = False
        try:
            ControlPlaneServer(control, host="0.0.0.0", port=0)
        except PE:
            refuse_all = True
        details["serve"] = {"port": port, "loopback_ok": ok_loopback,
                            "other_ip": other_ip, "other_ip_blocked": other_blocked,
                            "refuses_0_0_0_0": refuse_all}
        details["serve"]["ok"] = (ok_loopback and refuse_all
                                  and (other_blocked is None or other_blocked is True))
    finally:
        try:
            if srv is not None:
                srv.shutdown()
                srv.server_close()
            if thread is not None:
                thread.join(timeout=3)
        except Exception:
            pass
        release(fx)

    # d) 真实 run.start（max_stages=0，不起 harness）
    fx2 = fresh("step5b")
    try:
        project = DATA_ROOT / "step5b" / "project"
        project.mkdir(parents=True, exist_ok=True)
        req = fx2.request(
            type="run.start",
            target={"kind": "workflow", "id": "plan-review-fix"},
            params={
                "flow_pkg": str(PLAN_REVIEW_FIX),
                "project": str(project),
                "data_dir": fx2.data,
                "binding_path": str(PUBLIC_BINDING),
                "profiles_dir": PROFILES_DIR,
                "max_stages": 0,
            },
        )
        out = do_propose(fx2, req)
        cid = req["command_id"]
        fx2.control.approve(out["approval"]["approval_id"], actor=dict(OTHER_HUMAN))
        res = fx2.control.execute(cid)
        run_id = None
        if res.get("ok"):
            run_id = (res.get("result") or {}).get("run_id") or (res.get("command") or {}).get("run_id")
        state_row = None
        if run_id:
            st = StateStore(fx2.store)
            deadline = time.time() + 40.0
            while time.time() < deadline:
                try:
                    state_row = st.get_run(run_id)
                except PlatformError:
                    state_row = None
                if state_row is not None:
                    break
                time.sleep(0.3)
            # 等终态（背景线程还要跑完收尾）
            while time.time() < deadline and state_row is not None and state_row.get("state") in (
                    "created", "initialized", "checked", "bound", "running"):
                time.sleep(0.3)
                try:
                    state_row = st.get_run(run_id)
                except PlatformError:
                    break
        record_events(fx2)
        details["real_run"] = {
            "executed_code": res.get("code"), "run_id": run_id,
            "run_state": state_row.get("state") if state_row else None,
            "command_state": fx2.commands.get(cid)["state"],
        }
        details["real_run"]["ok"] = (res.get("ok") is True and res.get("code") == "executed"
                                     and bool(run_id) and state_row is not None
                                     and state_row.get("state") in ("succeeded", "failed", "blocked", "cancelled"))
    finally:
        release(fx2)

    details["ok"] = (not unknown_types and not hits and details["serve"]["ok"]
                     and details["real_run"]["ok"])
    return details["ok"], details


def main(argv=None):
    parser = argparse.ArgumentParser(description="M5 自验（五步）")
    parser.add_argument("--clean", action="store_true", help="清空自验数据目录（只清 logs/m5/selfcheck-data）")
    args = parser.parse_args(argv)
    if args.clean and DATA_ROOT.exists():
        shutil.rmtree(DATA_ROOT)
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    LOG_ROOT.mkdir(parents=True, exist_ok=True)
    all_event_types.clear()

    steps = [
        (1, "未经批准不能执行 L2", step1),
        (2, "目标变了旧批准失效", step2),
        (3, "重复命令不产生第二次执行", step3),
        (4, "审批一次性、过期与身份", step4),
        (5, "审计与边界", step5),
    ]
    results = []
    for number, name, fn in steps:
        started = time.time()
        try:
            ok, details = fn()
        except Exception as exc:  # noqa: BLE001
            ok, details = False, {"error": "%s: %s" % (type(exc).__name__, exc)}
        evidence_path = LOG_ROOT / ("step%d.json" % number)
        evidence_path.write_text(json.dumps(details, ensure_ascii=False, indent=2, default=str) + "\n",
                                 encoding="utf-8")
        results.append({"step": number, "name": name, "ok": bool(ok), "details": details,
                        "evidence": str(evidence_path),
                        "elapsed_seconds": round(time.time() - started, 2)})
    report = {
        "milestone": "M5",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "ok": all(r["ok"] for r in results),
        "steps": results,
        "data_root": str(DATA_ROOT),
    }
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str) + "\n",
                           encoding="utf-8")
    for r in results:
        print("[step %d] %s: %s" % (r["step"], r["name"], "OK" if r["ok"] else "FAIL"))
        if not r["ok"]:
            print("    " + json.dumps(r["details"], ensure_ascii=False, default=str)[:400])
    print("报告：%s" % REPORT_PATH)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
