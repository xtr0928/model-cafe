#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7 自验（契约六步）。运行：python3 tests/m7_selfcheck.py [--clean]

数据写 tests/probes/logs/m7/data/（只有 --clean 才清空）；报告写
tests/probes/logs/m7/selfcheck.json。不碰 m2..m6 的证据目录。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
for p in (str(PLATFORM_DIR), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from providers import gates as gates_mod  # noqa: E402
from providers import profiles as profiles_mod  # noqa: E402
from providers import switch as switch_mod  # noqa: E402
from providers import usage as usage_mod  # noqa: E402
from runner import preflight as preflight_mod  # noqa: E402

LOG_ROOT = ROOT / "tests" / "probes" / "logs" / "m7"
REPORT_PATH = LOG_ROOT / "selfcheck.json"
DATA_ROOT = LOG_ROOT / "data"
REAL_PROFILES = PLATFORM_DIR / "profiles"
PUBLIC_BINDING = ROOT / "examples" / "platform.toml"

SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]{8,}"),
    re.compile(r"(?i)api_key\s*[=:]\s*[\"']?[A-Za-z0-9_\-]{8,}"),
)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fresh(step):
    d = DATA_ROOT / step
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def full_evidence():
    return {
        "harness": "kimi", "provider": "moonshot", "model": "kimi-k2",
        "tool_calls": {"status": "succeeded", "tool_call_events": [
            {"toolCallId": "0:tool_1", "title": "Read", "kind": "read", "status": "completed"}]},
        "streaming": {"status": "succeeded", "chunks": 3, "final_text_complete": True,
                      "seq": [1, 2, 3]},
        "context_params": {"status": "succeeded", "accepted": True,
                           "config_options": [{"id": "model", "value": "kimi-k2"}],
                           "model_listed": True},
        "min_e2e": {"status": "succeeded", "artifact_sha256": "a" * 64, "artifact_bytes": 128},
    }


def step1():
    d = fresh("step1")
    pf = d / "profiles"
    (pf / "providers" / "kimi").mkdir(parents=True)
    shutil.copyfile(REAL_PROFILES / "kimi.json", pf / "kimi.json")
    (pf / "providers" / "kimi" / "partial.json").write_text(json.dumps({
        "provider": "partial", "harness": "kimi", "model": "kimi-code/k3.1-pro",
        "verified": {"tool_calls": True, "streaming": True,
                     "context_params": False},
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    flow = SimpleNamespace(roles={"writer": {"needs": ["readonly"]}}, nodes=[], requires={})
    binding = SimpleNamespace(roles={"writer": SimpleNamespace(
        harness="kimi", provider="partial", model="kimi-code/k3.1-pro")})
    rep = preflight_mod.evaluate(flow, binding, profiles_dir=str(pf))
    rep2 = preflight_mod.evaluate(flow, binding, profiles_dir=str(pf), allow_unverified=True)
    gate_checks = [c for c in rep.checks if c.name.startswith("gate.writer")]
    detail = " ".join(c.detail for c in gate_checks)
    details = {
        "ok": rep.ok, "blocked": list(rep.blocked),
        "gate_detail_mentions": [g for g in ("context_params", "min_e2e") if g in detail],
        "allow_unverified_ok": rep2.ok, "allow_unverified_blocked": list(rep2.blocked),
    }
    ok = (rep.ok is False and "gate:writer:context_params" in rep.blocked
          and "gate:writer:min_e2e" in rep.blocked
          and details["gate_detail_mentions"] == ["context_params", "min_e2e"]
          and rep2.ok is False and any(b.startswith("gate:writer:") for b in rep2.blocked))
    details["ok"] = ok
    return ok, details


def step2():
    ev = full_evidence()
    full = gates_mod.judge(ev)
    details = {"full_missing": full["missing"], "full_passed": full["passed"]}

    ev1 = full_evidence(); ev1["tool_calls"]["tool_call_events"] = []
    v1 = gates_mod.judge(ev1)
    ev2 = full_evidence(); ev2["streaming"]["chunks"] = 1
    v2 = gates_mod.judge(ev2)
    ev3 = full_evidence(); ev3["min_e2e"]["artifact_bytes"] = 0
    v3 = gates_mod.judge(ev3)
    # 证据不全（缺 tool_calls 整段）→ 必须是未验证
    ev4 = full_evidence(); ev4.pop("tool_calls")
    v4 = gates_mod.judge(ev4)
    details.update({
        "missing_tool_calls": v1["missing"], "missing_streaming": v2["missing"],
        "missing_min_e2e": v3["missing"], "missing_section": v4["missing"],
    })
    ok = (full["passed"] is True and full["missing"] == []
          and v1["passed"] is False and "tool_calls" in v1["missing"]
          and v2["passed"] is False and "streaming" in v2["missing"]
          and v3["passed"] is False and "min_e2e" in v3["missing"]
          and v4["passed"] is False and "tool_calls" in v4["missing"])
    details["ok"] = ok
    return ok, details


def step3():
    import test_m4_wiring as wiring
    from runner import runner as runner_mod
    from runner import binding as binding_mod
    REAL_BIND = binding_mod.load_binding

    d = fresh("step3")
    binding = d / "platform.toml"
    shutil.copyfile(PUBLIC_BINDING, binding)
    before = sha256(binding)

    class QuotaTurn:
        status = "failed"; text = ""; usage = None
        error = {"category": "usage_limit", "message": "额度耗尽", "details": {}}

    class Quota(wiring.FakeSession):
        def prompt(self, text):
            return QuotaTurn()

    base = wiring.WiringTestBase("run")
    base.setUp()
    try:
        base._patch(runner_mod, "AcpSession", Quota)
        base._patch(runner_mod.binding_mod, "load_binding", REAL_BIND)
        try:
            base.run_workflow(binding_path=str(binding))
            raised = None
        except PlatformError as exc:
            raised = exc
        events = base.events(base.only_run_id())
        exhausted = [e for e in events if e["type"] == "provider.exhausted"]
        payload = exhausted[0]["payload"] if exhausted else {}
        types = [e["type"] for e in events]
        after = sha256(binding)
        details = {
            "raised": bool(raised),
            "exhausted_events": len(exhausted),
            "payload_keys": sorted(payload.keys()),
            "identity_present": all(payload.get(k) for k in ("run_id", "stage_id", "attempt_id",
                                                            "harness", "provider", "model")),
            "binding_sha_before": before, "binding_sha_after": after,
            "switched_events": types.count("provider.switched"),
        }
        ok = (details["raised"] and len(exhausted) == 1 and details["identity_present"]
              and before == after and details["switched_events"] == 0)
        details["ok"] = ok
        return ok, details
    finally:
        base.tearDown()


def step4():
    from control.revision import RevisionReader
    from control.service import ControlPlane

    d = fresh("step4")
    binding = d / "platform.toml"
    shutil.copyfile(PUBLIC_BINDING, binding)
    data = d / "data"
    store = EventStore(str(data))
    plane = ControlPlane(store, str(data))
    details = {}
    try:
        old_text = binding.read_text(encoding="utf-8")
        new_text = old_text.replace('provider = "moonshot"', 'provider = "bigmodel"', 1)
        new_text = new_text.replace('model = "kimi-code/k3.1-pro"', 'model = "GLM-5.3-Flash"', 1)
        if new_text == old_text:
            new_text = old_text + "\n# switched provider\n"
        rev = RevisionReader(store, str(data)).binding_revision(str(binding))

        req1 = {
            "command_id": "cmd_m7_prop", "type": "binding.propose_update",
            "target": {"kind": "binding", "id": str(binding)},
            "params": {"binding_path": str(binding), "new_text": new_text},
            "expected_revision": rev,
            "requester": {"type": "human", "id": "alice"}, "dry_run": False,
            "reason": "M7 自验：提议切换 provider",
        }
        out1 = plane.propose(req1)
        details["propose_code"] = out1.get("code") or (out1.get("command") or {}).get("state")
        details["after_propose_unchanged"] = (sha256(binding) == sha256(
            binding)) and binding.read_text(encoding="utf-8") == old_text

        req2 = dict(req1, command_id="cmd_m7_apply", type="binding.apply_update",
                    params={"binding_path": str(binding), "new_text": new_text},
                    reason="M7 自验：应用切换")
        out2 = plane.propose(req2)
        details["apply_proposed_state"] = (out2.get("command") or {}).get("state")
        details["unapproved_unchanged"] = binding.read_text(encoding="utf-8") == old_text
        ap = (out2.get("approval") or {}).get("approval_id")
        approved = plane.approve(ap, actor={"type": "human", "id": "bob"}) if ap else {}
        applied = plane.execute("cmd_m7_apply") if ap else {}
        details["approved_ok"] = approved.get("ok")
        details["apply_code"] = applied.get("code")
        details["file_changed"] = binding.read_text(encoding="utf-8") == new_text

        payload = switch_mod.record_switch(
            store, run_id=None, role="writer",
            from_identity={"harness": "kimi", "provider": "moonshot", "model": "kimi-code/k3.1-pro"},
            to_identity={"harness": "kimi", "provider": "bigmodel", "model": "GLM-5.3-Flash"},
            reason="额度耗尽", confirmed=True, impact="none")
        switched = [e for e in store.read() if e.type == "provider.switched"]
        six = {"role", "from", "to", "reason", "confirmed", "impact"}
        details["switched_events"] = len(switched)
        details["six_fields"] = six <= set(switched[0].payload.keys()) if switched else False
        details["confirmed_true"] = bool(switched and switched[0].payload.get("confirmed") is True)
        ok = (details["apply_code"] == "executed" and details["file_changed"]
              and details["unapproved_unchanged"] and details["six_fields"]
              and details["switched_events"] == 1)
        details["ok"] = ok
        return ok, details
    finally:
        try:
            store.close()
        except Exception:
            pass


def step5():
    def E(etype, att, payload):
        return {"type": etype, "attempt_id": att, "payload": payload}

    events = [
        E("stage.dispatched", "a1", {"harness": "kimi", "provider": "moonshot",
                                     "model": "m1", "model_requested": "m1"}),
        E("stage.result.written", "a1", {"status": "succeeded", "model_applied": "m1",
                                         "usage": {"input_tokens": 3, "output_tokens": 4}}),
        E("attempt.state.changed", "a1", {"to": "ended", "end_reason": "completed"}),
        E("stage.dispatched", "a2", {"harness": "kimi", "provider": "moonshot",
                                     "model": "m2", "model_requested": "m2"}),
        E("stage.result.written", "a2", {"status": "succeeded", "model_applied": "m2"}),
        E("attempt.state.changed", "a2", {"to": "ended", "end_reason": "completed"}),
        E("stage.dispatched", "a3", {"harness": "zcode", "provider": "bigmodel",
                                     "model": "m3", "model_requested": "m3"}),
        E("stage.result.written", "a3", {"status": "failed", "model_applied": "m3"}),
    ]
    groups = usage_mod.aggregate(events)
    keyed = {(g["identity"]["harness"], g["identity"]["provider"],
              g["identity"]["model"]): g for g in groups}
    details = {
        "groups": [g["identity"] for g in groups],
        "count": len(groups),
        "missing_usage_is_unknown": keyed.get(("kimi", "moonshot", "m2"), {}).get("usage"),
        "m1_usage": keyed.get(("kimi", "moonshot", "m1"), {}).get("usage"),
    }
    ok = (len(groups) == 3
          and details["missing_usage_is_unknown"] == "unknown"
          and details["m1_usage"] == {"input_tokens": 3, "output_tokens": 4})
    details["ok"] = ok
    return ok, details


def step6():
    hits = []
    for path in ROOT.joinpath("tests", "probes", "logs", "m7").rglob("*"):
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
    # api_key_env 只有变量名（扫描 profiles 里的 api_key_env 取值形状）
    bad_env = []
    for path in list((DATA_ROOT).rglob("*.json")) + [REAL_PROFILES / "kimi.json"]:
        if not path.is_file():
            continue
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(doc, dict):
            for prov in doc.get("providers") or []:
                env = (prov or {}).get("api_key_env")
                if env is not None and not re.fullmatch(r"[A-Z][A-Z0-9_]*", str(env)):
                    bad_env.append(str(path))
    details = {"secret_hits": hits, "bad_api_key_env": bad_env}
    ok = not hits and not bad_env
    details["ok"] = ok
    return ok, details


def main(argv=None):
    parser = argparse.ArgumentParser(description="M7 自验（六步）")
    parser.add_argument("--clean", action="store_true")
    args = parser.parse_args(argv)
    if args.clean and DATA_ROOT.exists():
        shutil.rmtree(DATA_ROOT)
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    LOG_ROOT.mkdir(parents=True, exist_ok=True)

    steps = [(1, "未过闸不可用", step1), (2, "过闸判定", step2), (3, "耗尽留痕", step3),
             (4, "切换留痕与人工确认", step4), (5, "归因与统计", step5), (6, "密钥扫描", step6)]
    results = []
    for number, name, fn in steps:
        started = time.time()
        try:
            ok, details = fn()
        except Exception as exc:  # noqa: BLE001
            ok, details = False, {"error": "%s: %s" % (type(exc).__name__, exc)}
        results.append({"step": number, "name": name, "ok": bool(ok), "details": details,
                        "elapsed_seconds": round(time.time() - started, 2)})
    report = {
        "milestone": "M7",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "ok": all(r["ok"] for r in results),
        "steps": results,
        "known_gaps": "本机没有第二个可用且已过闸的 provider：真实换 provider 后跑一个阶段做不了；"
                      "完成标志 1 只验到机制层（耗尽留痕→提议→批准→改绑）。",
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
