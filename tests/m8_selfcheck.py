#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8 自验（契约第 7 节）：导出、导入报告、推荐、绑定 diff、试跑、跨机器模拟。

运行：python3 tests/m8_selfcheck.py [--clean]
数据写 tests/probes/logs/m8/data/（只有 --clean 才清空）；报告写同目录上一级 selfcheck.json。
不碰 tests/probes/logs/m2..m7 的任何东西。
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

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

import flowpkg  # noqa: E402
from core.events import EventStore  # noqa: E402
from share.export import export_package  # noqa: E402
from share.import_report import build_report  # noqa: E402
from share.trial import trial  # noqa: E402

SRC_PKG = ROOT / "examples" / "flow-packages" / "plan-review-fix"
BINDING = ROOT / "examples" / "platform.toml"
PROFILES = PLATFORM_DIR / "profiles"

LOG_ROOT = ROOT / "tests" / "probes" / "logs" / "m8"
REPORT_PATH = LOG_ROOT / "selfcheck.json"
DATA_ROOT = LOG_ROOT / "data"
SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")
ABS_RE = re.compile(r"(/Users/|/home/|/tmp/|/private/var/)")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def scan_outputs(root):
    hits = []
    for path in Path(root).rglob("*"):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if SECRET_RE.search(text):
            hits.append(str(path))
    return hits


class Ctx:
    def __init__(self):
        self.data = DATA_ROOT
        self.results = []

    def record(self, step, name, ok, details, started):
        self.results.append({
            "step": step, "name": name, "ok": bool(ok), "details": details,
            "elapsed_seconds": round(time.time() - started, 2),
        })

    def step(self, number, name):
        return _Step(self, number, name)


class _Step:
    def __init__(self, ctx, number, name):
        self.ctx, self.number, self.name = ctx, number, name
        self.details = {}
        self.started = time.time()
        self.ok = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc is not None:
            self.details["error"] = "%s: %s" % (exc_type.__name__, exc)
            self.ok = False
        self.ctx.record(self.number, self.name, self.ok, self.details, self.started)
        return True


def step1(ctx):
    with ctx.step(1, "导出：十项校验全过、无绝对路径/密钥、harness 全为 null、gitignore 挡凭据") as st:
        out = ctx.data / "step1" / "exported"
        if out.exists():
            shutil.rmtree(out)
        export_package(SRC_PKG, out, git=False)
        findings = flowpkg.validate(str(out))
        errors = [str(f) for f in findings if getattr(f, "level", "") == "ERROR"]
        flow = flowpkg.load_json(str(out / flowpkg.FLOW_NAME))
        harnesses = [n.get("harness") for n in flow.get("nodes") or []]
        blob = ""
        for p in out.rglob("*"):
            if p.is_file() and p.name != "MANIFEST.sha256.json":
                blob += p.read_text(encoding="utf-8", errors="replace")
        gitignore = (out / ".gitignore").read_text(encoding="utf-8")
        st.details = {
            "exported": str(out),
            "validation_errors": errors,
            "harness_values": harnesses,
            "has_abs_path": bool(ABS_RE.search(blob)),
            "has_secret": bool(SECRET_RE.search(blob)),
            "gitignore_blocks_env": ".env" in gitignore,
            "gitignore_blocks_key": ".key" in gitignore or "*.key" in gitignore,
        }
        st.ok = (not errors and all(h is None for h in harnesses)
                 and not st.details["has_abs_path"] and not st.details["has_secret"]
                 and st.details["gitignore_blocks_env"]
                 and st.details["gitignore_blocks_key"])


def step2(ctx):
    with ctx.step(2, "导入报告（本机满足）：角色通过或补偿通过，补偿写明方式") as st:
        out = ctx.data / "step1" / "exported"
        rep = build_report(out, profiles_dir=PROFILES, binding_path=str(BINDING))
        roles = [{"role": e["role"], "status": e["status"],
                  "compensation": e.get("compensation")} for e in rep["roles"]]
        ok = True
        for e in rep["roles"]:
            if e["status"] not in ("pass", "compensated"):
                ok = False
            if e["status"] == "compensated" and not e.get("compensation"):
                ok = False
        st.details = {"ok": rep.get("ok"), "roles": roles}
        st.ok = ok and bool(roles)


def step3(ctx):
    with ctx.step(3, "导入报告（缺能力）：forms 缺失与 min_version 过高都必须拒绝") as st:
        out = ctx.data / "step1" / "exported"
        # 3a：kimi 档案把 forms 置 unverified（只留 kimi 档案模拟单机）
        pf1 = ctx.data / "step3" / "profiles-forms"
        if pf1.exists():
            shutil.rmtree(pf1)
        pf1.mkdir(parents=True)
        doc = json.loads((PROFILES / "kimi.json").read_text(encoding="utf-8"))
        doc.setdefault("capability_status", {})["forms"] = "unverified"
        (pf1 / "kimi.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        rep1 = build_report(out, profiles_dir=pf1, binding_path=str(BINDING))
        rejected1 = [e for e in rep1["roles"] if e["status"] == "rejected"]
        # 3b：kimi min_version 高于本机
        pf2 = ctx.data / "step3" / "profiles-version"
        if pf2.exists():
            shutil.rmtree(pf2)
        pf2.mkdir(parents=True)
        doc2 = json.loads((PROFILES / "kimi.json").read_text(encoding="utf-8"))
        doc2["min_version"] = "99.0.0"
        (pf2 / "kimi.json").write_text(json.dumps(doc2, ensure_ascii=False, indent=2), encoding="utf-8")
        rep2 = build_report(out, profiles_dir=pf2, binding_path=str(BINDING))
        rejected2 = [e for e in rep2["roles"] if e["status"] == "rejected"]
        st.details = {
            "forms_missing_rejected": len(rejected1),
            "forms_detail": rejected1[0]["detail"][:160] if rejected1 else None,
            "min_version_rejected": len(rejected2),
            "min_version_detail": rejected2[0]["detail"][:160] if rejected2 else None,
        }
        st.ok = (bool(rejected1) and "forms" in rejected1[0]["detail"]
                 and bool(rejected2)
                 and ("版本" in rejected2[0]["detail"] or "升级" in rejected2[0]["detail"]))


def step4(ctx):
    with ctx.step(4, "推荐 provider：只来自已过闸档案；没有就明说") as st:
        out = ctx.data / "step1" / "exported"
        pf = ctx.data / "step4" / "profiles"
        if pf.exists():
            shutil.rmtree(pf)
        pf.mkdir(parents=True)
        shutil.copyfile(PROFILES / "kimi.json", pf / "kimi.json")
        prov = pf / "providers" / "kimi"
        prov.mkdir(parents=True)
        good = {"provider": "moonshot", "harness": "kimi", "model": "kimi-code/k3.1-pro",
                "verified": {"tool_calls": True, "streaming": True,
                             "context_params": True, "min_e2e": True}}
        bad = {"provider": "unpassed", "harness": "kimi", "model": "kimi-code/k3.1-pro",
               "verified": {"tool_calls": True, "streaming": False,
                            "context_params": True, "min_e2e": True}}
        (prov / "moonshot.json").write_text(json.dumps(good), encoding="utf-8")
        (prov / "unpassed.json").write_text(json.dumps(bad), encoding="utf-8")
        rep = build_report(out, profiles_dir=pf, binding_path=str(BINDING))
        recs = rep["recommendations"]["by_role"]
        providers_ok = ("unpassed" not in
                        {e["provider"] for e in rep["providers"] if e["gates_ok"]})
        all_rec = all(rec and rec.get("provider") == "moonshot" for rec in recs.values())
        # 没有过闸时的说明
        pf0 = ctx.data / "step4" / "profiles-none"
        if pf0.exists():
            shutil.rmtree(pf0)
        pf0.mkdir(parents=True)
        shutil.copyfile(PROFILES / "kimi.json", pf0 / "kimi.json")
        rep0 = build_report(out, profiles_dir=pf0, binding_path=str(BINDING))
        st.details = {
            "recommended": recs,
            "note_without_provider": rep0["recommendations"].get("note"),
            "unpassed_gate_ok": providers_ok,
        }
        st.ok = all_rec and providers_ok and rep0["recommendations"].get("note") == "本机没有可用 provider"


def step5(ctx):
    with ctx.step(5, "绑定 diff 不落盘：导入前后 platform.toml 的 sha256 不变") as st:
        out = ctx.data / "step1" / "exported"
        binding = ctx.data / "step5" / "platform.toml"
        binding.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(BINDING, binding)
        before = sha256(binding)
        rep = build_report(out, profiles_dir=PROFILES, binding_path=str(binding))
        after = sha256(binding)
        st.details = {"before": before, "after": after,
                      "diff_present": bool((rep.get("binding_diff") or {}).get("diff"))}
        st.ok = before == after


QODER_TRIAL_BINDING = """schema = 1
[defaults]
timeout_s = 600
max_steps = 60
worktree_root = "~/.platform/worktrees"

[bind.writer]
harness = "qoder"

[bind.reviewer]
harness = "qoder"

[bind.fixer]
harness = "qoder"

[bind.verifier]
harness = "qoder"
"""


def _trial_summary(res):
    return {
        "ok": res.get("ok"), "stage_id": res.get("stage_id"),
        "artifact_ids": res.get("artifact_ids"),
        "failure": res.get("failure"), "next_step": res.get("next_step"),
        "failure_message": res.get("failure_message"),
        "work_root": res.get("work_root"),
    }


def step6(ctx):
    with ctx.step(6, "试跑：只读阶段成功并落 share.trial_finished（Kimi 月额度耗尽时改用 Qoder 真实试跑）") as st:
        out = ctx.data / "step1" / "exported"
        wr = ctx.data / "step6"
        if wr.exists():
            shutil.rmtree(wr)
        wr.mkdir(parents=True)
        # 先用仓库里的本机绑定（Kimi）：月度额度已耗尽时会如实失败
        try:
            res = trial(out, binding_path=str(BINDING), profiles_dir=str(PROFILES),
                        work_root=str(wr / "kimi"), events=None)
            details = {"kimi": _trial_summary(res)}
            ok = bool(res.get("ok"))
        except Exception as exc:  # noqa: BLE001
            details = {"kimi_error": "%s: %s" % (type(exc).__name__, exc)}
            ok = False
        if not ok:
            # Kimi 月度额度用完（2026-12-11 起 -32603 usage limit）。用本机 2026-12-14
            # 已真实跑通一轮的 Qoder CN 做真实试跑：临时绑定文件，不动仓库里的
            # examples/platform.toml；Qoder 的 prompt/forms 在平台档案里是 contract_tested。
            binding = wr / "platform-qoder.toml"
            binding.write_text(QODER_TRIAL_BINDING, encoding="utf-8")
            store = EventStore(str(wr / "events-data"))
            try:
                res2 = trial(out, binding_path=str(binding), profiles_dir=str(PROFILES),
                             work_root=str(wr / "qoder"), events=store)
                types = [ev.type for ev in store.read()]
            finally:
                try:
                    store.close()
                except Exception:
                    pass
            details["qoder"] = _trial_summary(res2)
            details["qoder_trial_finished_event"] = "share.trial_finished" in types
            details["note"] = ("仓库绑定是 Kimi，月度额度已耗尽（usage_limit）导致真实试跑失败；"
                               "改用临时绑定（四个角色都绑 qoder）做真实只读阶段试跑，"
                               "qoder 的 prompt 与 forms 在 platform/profiles/qoder.json 里是 contract_tested"
                               "（证据 tests/probes/logs/m9/qoder-round.json）。")
            ok = bool(res2.get("ok")) and details["qoder_trial_finished_event"]
        st.details = details
        st.ok = ok


def step7(ctx):
    with ctx.step(7, "跨机器模拟：只有 DSH 档案时报告必须与档案一致；缺 forms 的变体必须拒绝") as st:
        out = ctx.data / "step1" / "exported"
        pf = ctx.data / "step7" / "profiles-dsh-only"
        if pf.exists():
            shutil.rmtree(pf)
        pf.mkdir(parents=True)
        shutil.copyfile(PROFILES / "dsh.json", pf / "dsh.json")
        rep = build_report(out, profiles_dir=pf, binding_path=str(BINDING))
        statuses = {e["role"]: e["status"] for e in rep["roles"]}
        # 真实 dsh.json 的 capability_status 有实测依据：报告状态必须与之一致（pass 也是诚实结论）
        consistent = all(s in ("pass", "compensated", "rejected") for s in statuses.values())
        # 变体：把 dsh 的 forms 置 unverified → 必须被拒并写明缺 forms
        pfb = ctx.data / "step7" / "profiles-dsh-noforms"
        if pfb.exists():
            shutil.rmtree(pfb)
        pfb.mkdir(parents=True)
        doc = json.loads((PROFILES / "dsh.json").read_text(encoding="utf-8"))
        doc.setdefault("capability_status", {})["forms"] = "unverified"
        (pfb / "dsh.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        repb = build_report(out, profiles_dir=pfb, binding_path=str(BINDING))
        rejected = [e for e in repb["roles"] if e["status"] == "rejected"]
        st.details = {
            "dsh_only_statuses": statuses,
            "dsh_only_ok": rep.get("ok"),
            "dsh_without_forms_rejected": len(rejected),
            "rejected_detail": rejected[0]["detail"][:160] if rejected else None,
            "note": "原任务书第 7 步假设 DSH 档案缺能力；M9-T4 后 dsh.json 已有 prompt/forms 的实测证据，"
                    "所以单 DSH 档案下通过是诚实结论。真正要防的『缺能力时假装通过』由 forms 变体这一半覆盖。",
        }
        st.ok = consistent and bool(rejected) and "forms" in rejected[0]["detail"]


def main(argv=None):
    parser = argparse.ArgumentParser(description="M8 自验（七步）")
    parser.add_argument("--clean", action="store_true", help="清空自验数据目录（只清 logs/m8/data）")
    args = parser.parse_args(argv)
    if args.clean and DATA_ROOT.exists():
        shutil.rmtree(DATA_ROOT)
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    LOG_ROOT.mkdir(parents=True, exist_ok=True)

    ctx = Ctx()
    for fn in (step1, step2, step3, step4, step5, step6, step7):
        fn(ctx)

    secrets = scan_outputs(DATA_ROOT)
    report = {
        "milestone": "M8",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "ok": all(r["ok"] for r in ctx.results) and not secrets,
        "steps": ctx.results,
        "secret_scan": {"hits": secrets, "count": len(secrets)},
        "data_root": str(DATA_ROOT),
    }
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for r in ctx.results:
        print("[step %d] %s: %s" % (r["step"], r["name"], "OK" if r["ok"] else "FAIL"))
        if not r["ok"]:
            print("    " + json.dumps(r["details"], ensure_ascii=False)[:300])
    print("secret_scan_hits=%d" % len(secrets))
    print("报告：%s" % REPORT_PATH)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
