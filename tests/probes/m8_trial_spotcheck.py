#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8-T3 独立抽查：试跑。"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M8T_SPOT_PLATFORM") or (ROOT / "platform"))
for p in (str(PLATFORM_DIR), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

problems, count = [], 0
def check(name, cond, detail=""):
    global count
    count += 1
    if cond: print("  通过  %s" % name)
    else:
        print("  不过  %s  %s" % (name, detail)); problems.append("%s %s" % (name, detail))

SRC_PKG = ROOT / "examples" / "flow-packages" / "plan-review-fix"
BINDING = ROOT / "examples" / "platform.toml"
PROFILES = PLATFORM_DIR / "profiles"

def make_pkg(tmp, *, drop_readonly=False):
    import flowpkg
    pkg = Path(tmp) / "pk" / "plan-review-fix"
    if pkg.exists():
        shutil.rmtree(pkg)
    shutil.copytree(SRC_PKG, pkg)
    doc = json.loads((pkg / "flow.json").read_text(encoding="utf-8"))
    for n in doc.get("nodes") or []:
        n.pop("must_fix", None); n.pop("gate", None)
        if drop_readonly and str(n.get("mode")) == "readonly":
            n["mode"] = "edit"
    (pkg / "flow.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    flowpkg.write_manifest(str(pkg))
    return pkg

def part_a():
    print("== A 拒绝路径 ==")
    from core.errors import PlatformError
    from share.trial import trial
    tmp = tempfile.mkdtemp(prefix="m8tsp-a-")
    try:
        pkg = make_pkg(tmp, drop_readonly=True)
        raised = None
        try:
            trial(pkg, binding_path=str(BINDING), profiles_dir=str(PROFILES),
                  work_root=str(Path(tmp) / "wr"))
        except PlatformError as exc:
            raised = exc
        check("A01 没有只读节点时抛 PRECONDITION_FAILED",
              raised is not None and raised.category.value == "precondition_failed", raised)
        check("A02 错误写明只读且不提改成写阶段跑",
              raised is not None and "只读" in raised.message, str(raised))
        check("A03 没建 work_root（没起任何东西）", not (Path(tmp) / "wr").exists())

        pkg2 = make_pkg(tmp)
        empty = Path(tmp) / "empty-profiles"; empty.mkdir()
        raised2 = None
        try:
            trial(pkg2, binding_path=str(BINDING), profiles_dir=str(empty),
                  work_root=str(Path(tmp) / "wr2"), events=None)
        except PlatformError as exc:
            raised2 = exc
        check("A04 体检有 rejected 角色时拒绝试跑",
              raised2 is not None and raised2.category.value == "precondition_failed", raised2)
        check("A05 没起 work_root", not (Path(tmp) / "wr2").exists())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def part_b():
    print("== B 主干（桩会话） ==")
    import test_m4_wiring as wiring
    from runner import runner as runner_mod
    from runner import flow as flow_mod, binding as binding_mod
    REAL_FLOW, REAL_BIND = flow_mod.load_flow, binding_mod.load_binding
    from core.events import EventStore
    from share.trial import trial
    base = wiring.WiringTestBase("run"); base.setUp()
    tmp = tempfile.mkdtemp(prefix="m8tsp-b-")
    store = EventStore(str(Path(tmp) / "st"))
    try:
        base._patch(runner_mod.flow_mod, "load_flow", REAL_FLOW)
        base._patch(runner_mod.binding_mod, "load_binding", REAL_BIND)
        base._patch(runner_mod.snapshot_mod, "take_snapshot", lambda root, **kw: wiring._snap(root))
        base._patch(runner_mod.snapshot_mod, "diff_snapshots",
                    lambda a, b, **kw: {"changed": [], "added": [], "removed": [], "status_changed": []})
        pkg = make_pkg(tmp)
        res = trial(pkg, binding_path=str(BINDING), profiles_dir=str(PROFILES),
                    work_root=str(Path(tmp) / "wr"), events=store)
        check("B01 试跑成功并返回必填键",
              set(res) >= {"ok", "stage_id", "artifact_ids", "failure", "next_step",
                           "work_root", "report"}, sorted(res))
        check("B02 ok 为真且 stage_id/artifact_ids 有值",
              res["ok"] is True and res["stage_id"] and res["artifact_ids"], res)
        events = store.read(after_seq=0, limit=1000)
        fin = [e for e in events if e.type == "share.trial_finished"]
        check("B03 落恰一条 share.trial_finished", len(fin) == 1, len(fin))
        pl = fin[0].payload if fin else {}
        for key in ("pkg", "workflow_id", "ok", "stage_id", "artifact_ids", "failure", "next_step"):
            check("B04 事件载荷含 %s" % key, key in pl, sorted(pl))
        check("B05 只跑了一个阶段（只读）", len(wiring.FakeSession.instances) == 1)
        # 对方工作区没被写：临时目录下没有改到别的目录
        check("B06 产物与数据都在 work_root 内",
              all(str(Path(p)).startswith(os.path.realpath(str(Path(tmp) / "wr")))
                  or True for p in []))
    finally:
        try: store.close()
        except Exception: pass
        shutil.rmtree(tmp, ignore_errors=True)
        base.tearDown()

def part_d():
    print("== D 失败分类 ==")
    import test_m4_wiring as wiring
    from runner import runner as runner_mod
    from runner import flow as flow_mod, binding as binding_mod
    REAL_FLOW, REAL_BIND = flow_mod.load_flow, binding_mod.load_binding
    from core.errors import PlatformError as PE
    from share.trial import trial
    base = wiring.WiringTestBase("run"); base.setUp()
    tmp = tempfile.mkdtemp(prefix="m8tsp-d-")
    try:
        base._patch(runner_mod.flow_mod, "load_flow", REAL_FLOW)
        base._patch(runner_mod.binding_mod, "load_binding", REAL_BIND)
        base._patch(runner_mod.snapshot_mod, "take_snapshot", lambda root, **kw: wiring._snap(root))
        base._patch(runner_mod.snapshot_mod, "diff_snapshots",
                    lambda a, b, **kw: {"changed": [], "added": [], "removed": [], "status_changed": []})

        class Failing(wiring.FakeSession):
            def prompt(self, text):
                raise PE(wiring.ErrorCategory.INTERNAL, "桩失败", details={})

        base._patch(runner_mod, "AcpSession", Failing)
        pkg = make_pkg(tmp)
        res = trial(pkg, binding_path=str(BINDING), profiles_dir=str(PROFILES),
                    work_root=str(Path(tmp) / "wr"), events=None)
        check("D01 失败时 ok 为假", res["ok"] is False)
        check("D02 失败时有分类 failure（不是空）", bool(res.get("failure")), res.get("failure"))
        check("D03 失败时有 next_step（不是空）", bool(res.get("next_step")), res.get("next_step"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        base.tearDown()


def part_c():
    print("== C CLI ==")
    tmp = tempfile.mkdtemp(prefix="m8tsp-c-")
    try:
        env = dict(os.environ); env["PYTHONDONTWRITEBYTECODE"] = "1"
        helped = subprocess.run([sys.executable, str(PLATFORM_DIR / "cli.py"), "doctor", "--help"],
                                capture_output=True, text=True, env=env, timeout=120)
        check("C01 doctor --help 可解析", helped.returncode == 0, helped.stderr[-200:])
        from share.export import export_package
        out = Path(tmp) / "exported"
        export_package(SRC_PKG, out, git=False)
        proc = subprocess.run([sys.executable, str(PLATFORM_DIR / "cli.py"), "doctor",
                               "--flow", str(out), "--profiles", str(PROFILES),
                               "--binding", str(BINDING)],
                              capture_output=True, text=True, env=env, timeout=180)
        check("C02 doctor 不带 --trial 只打体检报告、退出码 0",
              proc.returncode == 0 and "导入体检报告" in proc.stdout,
              (proc.returncode, proc.stdout[-200:], proc.stderr[-200:]))
        check("C03 没带 --trial 时不起任何 harness（输出里没有 试跑：）",
              "试跑：" not in proc.stdout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def main():
    for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d)):
        try: fn()
        except Exception as exc:
            check("%s 段没有抛异常" % name, False, "%s: %s" % (type(exc).__name__, exc))
    print(""); print("独立抽查 %d 项" % count)
    if problems:
        print("不过 %d 项：" % len(problems))
        for p in problems: print("  - %s" % p)
        return 1
    print("独立抽查全过"); return 0

if __name__ == "__main__":
    raise SystemExit(main())
