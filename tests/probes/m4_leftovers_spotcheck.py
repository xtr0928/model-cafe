#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 四项遗留的独立抽查（主会话自写，不采信子代理报告与测试文件结论）。

核查对象：工作区里的真实实现。四项：
  1. 权限拒绝实时落盘（不是阶段结束才补）。
  2. 真实 workflow 哈希回填，且只允许替换 sha256:unknown。
  3. 只读档位按阶段 mode 独立上报，不冒充运行锁结果。
  4. edit + worktree 真实隔离、成功保留、失败清理、非 edit 明确拒绝。

运行：python3 tests/probes/m4_leftovers_spotcheck.py
退出码：0 全部事实成立；1 有事实不成立。

只用标准库，零依赖。
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M4_SPOT_PLATFORM") or (ROOT / "platform"))
TESTS_DIR = Path(os.environ.get("M4_SPOT_TESTS") or (ROOT / "tests"))
for path in (str(PLATFORM_DIR), str(TESTS_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

problems = []
count = 0


def check(name, cond, detail=""):
    global count
    count += 1
    if cond:
        print("  通过  %s" % name)
    else:
        print("  不过  %s  %s" % (name, detail))
        problems.append("%s %s" % (name, detail))


def read_source(rel):
    path = PLATFORM_DIR / rel
    return path.read_text(encoding="utf-8") if path.is_file() else ""


# ---------------------------------------------------------------- A 结构不变量
def part_a():
    print("== A 结构不变量 ==")
    acp = read_source("host/acp.py")
    runner = read_source("runner/runner.py")
    state = read_source("runner/state.py")
    preflight = read_source("runner/preflight.py")

    check("A01 _drain 里调用 on_drain 钩子", "on_drain" in acp and "getattr(self, \"on_drain\"" in acp)
    check("A02 on_drain 在 finally 里执行（异常也不丢留痕）",
          re.search(r"finally:\s*\n\s*on_drain = getattr", acp) is not None)
    check("A03 工头给会话装 on_drain", "session.on_drain = lambda" in runner)
    check("A04 阶段结束仍有 _flush_denied 兜底", "_flush_denied(" in runner and "collector.drain()" in runner)
    check("A05 collector.drain 会清空（同一拒绝不重复写）",
          "self._items = []" in runner and "def drain(self)" in runner)

    check("A06 回填只接受真实哈希，拒绝 unknown",
          'workflow_hash == "sha256:unknown"' in state and "回填的 workflow_hash 不是真实哈希" in state)
    check("A07 已有真实哈希时不许覆盖",
          "run 已有真实 workflow_hash，不许覆盖" in state)
    check("A08 回填不伪造状态迁移（只 UPDATE runs 元数据）",
          "UPDATE runs SET workflow_id = ?, workflow_hash = ?, updated_at = ?" in state)

    check("A09 体检报告有独立 readonly_tiers 字段",
          "readonly_tiers: tuple = ()" in preflight)
    check("A10 档位按节点 mode 收集，不依赖 needs.readonly",
          'mode in ("plan", "readonly")' in preflight)
    check("A11 档位注明来源是能力档案，不冒充运行锁",
          '"source": "capability_profile"' in preflight)

    check("A12 worktree 只在 edit 阶段启用",
          'if mode != "edit":' in runner and "worktree 只用于 edit 阶段" in runner)
    check("A13 失败与取消走清理，成功保留",
          '_worktree_cleanup(info)' in runner and 'info["status"] = "preserved"' in runner)


# ---------------------------------------------------------------- B 拒绝实时落盘
def part_b():
    print("== B 权限拒绝实时落盘（真实假 ACP 进程） ==")
    import test_acp as acp_fixture
    from runner import runner as runner_mod

    case = acp_fixture.AcpTestBase("run")
    case.setUp()
    try:
        collector = runner_mod._DeniedCollector()
        policy = runner_mod._permission_guard(
            lambda params: None,
            collector=collector,
            node_id="n_probe",
            mode="readonly",
            root=case.workdir,
        )
        session = case.make_session(permission_policy=policy)
        session.on_drain = lambda: runner_mod._flush_denied(
            case.store, collector,
            run_id="run_test_0001", stage_id="stg_test_0001",
            attempt_id="att_test_0001",
        )
        session.start()
        turn = session.prompt("请写文件")
        events = case.events()
        denied = [e for e in events if e.type == "permission.denied"]
        completed = [e for e in events if e.type == "turn.completed"]

        check("B01 轮次正常完成", turn.status == "completed", turn.status)
        check("B02 恰好一条 permission.denied", len(denied) == 1, len(denied))
        check("B03 拒绝事件落在轮次结束之前",
              bool(denied and completed) and denied[0].seq < completed[0].seq,
              (denied[0].seq if denied else None, completed[0].seq if completed else None))
        check("B04 载荷带节点与类别",
              bool(denied) and denied[0].payload.get("node_id") == "n_probe"
              and denied[0].payload.get("category") in
              ("write", "delete", "command", "credential", "push_publish", "unknown"),
              denied[0].payload.get("category") if denied else None)
        session.close()
        session.close()
        again = [e for e in case.events() if e.type == "permission.denied"]
        check("B05 重复 close 不产生第二条拒绝", len(again) == 1, len(again))
    finally:
        case.tearDown()


# ---------------------------------------------------------------- C 哈希回填
def part_c():
    print("== C 哈希回填 ==")
    from core.errors import PlatformError
    from core.events import EventStore
    from runner.state import StateStore
    import test_m4_wiring as wiring
    from runner import runner as runner_mod

    tmp = tempfile.mkdtemp(prefix="m4spot-state-")
    try:
        store = EventStore(tmp)
        state = StateStore(store)
        state.create_run(run_id="run_s", workflow_id="unknown",
                         workflow_hash="sha256:unknown", project=tmp, data_dir=tmp)
        check("C01 占位可以回填", state.backfill_run_workflow(
            run_id="run_s", workflow_id="real-flow",
            workflow_hash="sha256:" + "a" * 64) is True)
        check("C02 同一真实值再次回填不重复改", state.backfill_run_workflow(
            run_id="run_s", workflow_id="real-flow",
            workflow_hash="sha256:" + "a" * 64) is False)
        try:
            state.backfill_run_workflow(run_id="run_s", workflow_id="evil",
                                        workflow_hash="sha256:" + "b" * 64)
            refused = False
        except PlatformError:
            refused = True
        check("C03 真实哈希不许被覆盖", refused)
        row = state.get_run("run_s")
        check("C04 回填后行里是真实身份",
              row["workflow_hash"] == "sha256:" + "a" * 64 and row["workflow_id"] == "real-flow",
              (row["workflow_id"], row["workflow_hash"][:20]))
        store.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    base = wiring.WiringTestBase("run")
    base.setUp()
    try:
        base._patch(runner_mod, "_minimal_flow_meta",
                    lambda pkg: (None, None, OSError("首次读取失败")))
        result = base.run_workflow()
        run_id = base.only_run_id()
        row = base.run_row(run_id)
        events = base.events(run_id)
        loaded = base.first(events, "flow.loaded")
        check("C05 成功运行后 run 行是真实哈希",
              row["workflow_hash"] == "sha256:fake", row["workflow_hash"])
        check("C06 flow.loaded 记录发生过回填",
              bool(loaded) and loaded["payload"].get("hash_backfilled") is True)
        check("C07 回填后不再声称还在占位",
              bool(loaded) and loaded["payload"].get("hash_placeholder") is False)
        check("C08 阶段照常跑完", result["status"] == "succeeded", result["status"])
    finally:
        base.tearDown()


# ---------------------------------------------------------------- D 只读档位
def part_d():
    print("== D 只读档位独立上报 ==")
    from runner import preflight as preflight_mod

    def evaluate(profile, nodes, roles=None):
        flow = SimpleNamespace(
            roles=roles if roles is not None else {"reader": {"needs": []}},
            nodes=nodes,
            requires={},
        )
        binding = SimpleNamespace(roles={"reader": SimpleNamespace(
            harness="fake", provider=None, model=None)})
        with mock.patch.object(preflight_mod, "load_profile", return_value=profile), \
                mock.patch.object(preflight_mod, "_check_profile", lambda *a: None):
            report = preflight_mod.evaluate(flow, binding, profiles_dir="/unused")
        return preflight_mod.report_payload(report)["readonly_tiers"]

    compensation = {"native_readonly": False,
                   "capability_status": {"readonly": "unverified"},
                   "readonly_compensation": {"supported": True, "status": "contract_tested"}}
    native = {"native_readonly": True,
              "capability_status": {"readonly": "contract_tested"},
              "readonly_compensation": {"supported": False}}
    none = {"native_readonly": False,
            "capability_status": {"readonly": "unverified"},
            "readonly_compensation": {"supported": False}}

    ro_node = [SimpleNamespace(role="reader", mode="readonly")]
    tiers = evaluate(compensation, ro_node)
    check("D01 补偿档上报 compensation",
          len(tiers) == 1 and tiers[0]["tier"] == "compensation", tiers)
    check("D02 档位带 audit-readonly 与限制说明",
          bool(tiers) and tiers[0]["level"] == "audit-readonly"
          and "不是安全边界" in tiers[0]["limitation"])
    check("D03 档位注明来源，避免冒充运行锁",
          bool(tiers) and tiers[0]["source"] == "capability_profile")
    check("D04 角色没写 needs.readonly 也会上报",
          bool(tiers) and tiers[0]["role"] == "reader")

    tiers_native = evaluate(native, ro_node)
    check("D05 原生档上报 native",
          len(tiers_native) == 1 and tiers_native[0]["tier"] == "native", tiers_native)

    tiers_none = evaluate(none, ro_node)
    check("D06 两档都达不到时上报 unavailable",
          len(tiers_none) == 1 and tiers_none[0]["tier"] == "unavailable", tiers_none)

    tiers_edit = evaluate(compensation, [SimpleNamespace(role="reader", mode="edit")])
    check("D07 没有只读阶段就不上报档位", tiers_edit == [], tiers_edit)

    tiers_plan = evaluate(compensation, [SimpleNamespace(role="reader", mode="plan")])
    check("D08 plan 阶段也算只读档位",
          len(tiers_plan) == 1 and tiers_plan[0]["modes"] == ["plan"], tiers_plan)


# ---------------------------------------------------------------- E worktree
def part_e():
    print("== E edit worktree 隔离与清理（真实 git） ==")
    import test_m4_wiring as wiring
    from runner import runner as runner_mod
    from core.errors import PlatformError

    real_ensure = runner_mod.gitops.ensure_baseline

    class Writer(wiring.FakeSession):
        def prompt(self, text):
            target = Path(self.kwargs["cwd"]) / "agent-change.txt"
            target.write_text("inside\n", encoding="utf-8")
            return wiring._Turn()

    class Boom(wiring.FakeSession):
        def prompt(self, text):
            (Path(self.kwargs["cwd"]) / "agent-change.txt").write_text("boom\n", encoding="utf-8")
            raise PlatformError(ErrorCategory.INTERNAL, "假失败", details={})

    from core.errors import ErrorCategory  # noqa: F401  (供上方类使用)

    def configure(base, session_cls, mode="edit", worktree=True):
        base._patch(runner_mod.gitops, "ensure_baseline", real_ensure)
        bind = wiring._Bind()
        bind.defaults["worktree_root"] = str(base.tmp / "wt")
        base._patch(runner_mod.binding_mod, "load_binding", lambda path: bind)
        node = wiring._Node(mode=mode)
        node.worktree = worktree
        base._patch(runner_mod.flow_mod, "load_flow", lambda pkg: wiring._Flow([node]))
        base._patch(runner_mod, "AcpSession", session_cls)

    base = wiring.WiringTestBase("run")
    base.setUp()
    try:
        configure(base, Writer)
        result = base.run_workflow()
        stage = result["stages"][0]
        info = stage["worktree_info"]
        wt = Path(info["path"])
        check("E01 成功阶段 worktree 保留", info["status"] == "preserved" and wt.is_dir(),
              info["status"])
        check("E02 会话确实在 worktree 里跑",
              wiring.FakeSession.instances[0].kwargs["cwd"] == str(wt))
        check("E03 快照根就是 worktree",
              base.first(base.events(base.only_run_id()),
                         "readonly.snapshot.taken")["payload"]["root"] == str(wt))
        check("E04 主项目没被写脏", not (base.project / "agent-change.txt").exists())
        check("E05 worktree 里有改动文件", (wt / "agent-change.txt").is_file())
        check("E06 派发事件带 worktree 路径",
              base.first(base.events(base.only_run_id()),
                         "stage.dispatched")["payload"]["worktree_info"]["path"] == str(wt))
        doc = json.loads(Path(stage["result_json"]).read_text(encoding="utf-8"))
        check("E07 result.json 落 worktree 生命周期",
              doc.get("worktree_info", {}).get("status") == "preserved")
        check("E08 生命周期写明不是安全边界",
              "不是安全边界" in str(doc.get("worktree_info", {}).get("limitation", "")))
    finally:
        base.tearDown()

    base2 = wiring.WiringTestBase("run")
    base2.setUp()
    try:
        configure(base2, Boom)
        try:
            base2.run_workflow()
            failed = False
        except PlatformError:
            failed = True
        events = base2.events(base2.only_run_id())
        dispatched = base2.first(events, "stage.dispatched")
        path = dispatched["payload"]["worktree_info"]["path"] if dispatched else None
        check("E09 失败运行确实失败", failed)
        check("E10 失败 Attempt 的 worktree 已清理", path is not None and not Path(path).exists(), path)
        check("E11 主项目仍干净", not (base2.project / "agent-change.txt").exists())
        infos = []
        for event in events:
            if event["type"] != "failure.classified":
                continue
            info = (event["payload"].get("error") or {}).get("details", {}).get("worktree_info")
            if info:
                infos.append(info)
        check("E12 失败事件留痕清理结局",
              bool(infos) and infos[-1]["status"] == "cleaned", infos[-1] if infos else None)
        check("E13 清理后不标记为保留",
              bool(infos) and infos[-1]["preserved"] is False)
    finally:
        base2.tearDown()

    base3 = wiring.WiringTestBase("run")
    base3.setUp()
    try:
        configure(base3, wiring.FakeSession, mode="readonly")
        try:
            base3.run_workflow()
            rejected = None
        except PlatformError as exc:
            rejected = exc
        check("E14 非 edit 阶段声明 worktree 被明确拒绝",
              rejected is not None and rejected.details.get("failure") == "flow_invalid",
              getattr(rejected, "details", None))
        check("E15 被拒时不启会话", len(wiring.FakeSession.instances) == 0)
    finally:
        base3.tearDown()

    base4 = wiring.WiringTestBase("run")
    base4.setUp()
    try:
        configure(base4, Writer, worktree=False)
        # 同一临时项目只跑一次：第一次运行会建立基线并留下运行痕迹，
        # 再跑一次会被「工作区有未提交改动」正常拦下（那是另一条既定行为）。
        info = base4.run_workflow()["stages"][0]["worktree_info"]
        check("E16 没声明 worktree 时不开目录",
              info["status"] == "not_requested" and info["path"] is None, info)
    finally:
        base4.tearDown()


# ---------------------------------------------------------------- F 轮次失败归类
def part_f():
    print("== F 轮次失败的原始类别不被吞掉 ==")
    from core.errors import ErrorCategory, PlatformError
    import test_m4_wiring as wiring
    from runner import runner as runner_mod

    class QuotaTurn:
        status = "failed"
        text = ""
        usage = None
        error = {"category": "usage_limit", "message": "quota", "details": {}}

    class Quota(wiring.FakeSession):
        def prompt(self, text):
            return QuotaTurn()

    class Weird(wiring.FakeSession):
        def prompt(self, text):
            turn = QuotaTurn()
            turn.error = {"category": "not_a_real_category", "message": "?"}
            return turn

    base = wiring.WiringTestBase("run")
    base.setUp()
    try:
        base._patch(runner_mod, "AcpSession", Quota)
        try:
            base.run_workflow()
            raised = None
        except PlatformError as exc:
            raised = exc
        check("F01 额度类轮次失败归为 usage_limit",
              raised is not None and raised.category == ErrorCategory.USAGE_LIMIT,
              getattr(raised, "category", None))
        events = base.events(base.only_run_id())
        classified = base.first(events, "failure.classified")
        check("F02 失败分类事件也是 usage_limit",
              bool(classified) and classified["payload"]["category"] == "usage_limit")
        check("F03 额度耗尽留痕真的落了",
              base.first(events, "provider.exhausted") is not None)
        check("F04 载荷记下驱动给的原始类别",
              bool(classified) and (classified["payload"].get("error") or {})
              .get("details", {}).get("turn_error_category") == "usage_limit")
    finally:
        base.tearDown()

    base2 = wiring.WiringTestBase("run")
    base2.setUp()
    try:
        base2._patch(runner_mod, "AcpSession", Weird)
        try:
            base2.run_workflow()
            raised2 = None
        except PlatformError as exc:
            raised2 = exc
        check("F05 认不出的类别不冒充额度错误（退回 internal）",
              raised2 is not None and raised2.category == ErrorCategory.INTERNAL,
              getattr(raised2, "category", None))
        events2 = base2.events(base2.only_run_id())
        check("F06 认不出的类别不误落 provider.exhausted",
              base2.first(events2, "provider.exhausted") is None)
    finally:
        base2.tearDown()


def main():
    part_a()
    part_b()
    part_c()
    part_d()
    part_e()
    part_f()
    print("")
    print("独立抽查 %d 项" % count)
    if problems:
        print("不过 %d 项：" % len(problems))
        for item in problems:
            print("  - %s" % item)
        return 1
    print("独立抽查全过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
