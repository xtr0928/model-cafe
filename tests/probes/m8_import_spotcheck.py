#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8-T2 独立抽查（主会话自写）。

事实清单：
  A 报告六块与校验结论
  B 角色三态（通过／补偿／拒绝）——含版本过高、缺 forms、resume 不满足
  C 推荐只来自已过闸的 provider；没有就明说
  D 绑定 diff 只算不写；缺文件不抛；坏文本要抛
  E 单文件 flow.platform.toml 可读；读不动的字段进 notes
  F 事件与密钥卫生
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M8I_SPOT_PLATFORM") or (ROOT / "platform"))
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

problems, count = [], 0


def check(name, cond, detail=""):
    global count
    count += 1
    if cond:
        print("  通过  %s" % name)
    else:
        print("  不过  %s  %s" % (name, detail))
        problems.append("%s %s" % (name, detail))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Env:
    def __init__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="m8i-spot-"))
        from share.export import export_package
        self.pkg = self.tmp / "pkg"
        export_package(ROOT / "examples" / "flow-packages" / "plan-review-fix",
                       self.pkg, git=False)
        self.profiles = self.tmp / "profiles"
        shutil.copytree(PLATFORM_DIR / "profiles", self.profiles)
        # 把机器状态收窄成「只有 kimi 一台」，与 M8 契约的验收场景一致
        for other in self.profiles.glob("*.json"):
            if other.name != "kimi.json":
                other.unlink()

    def edit_kimi(self, fn):
        path = self.profiles / "kimi.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        fn(doc)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_provider(self, name, *, ok=True):
        base = self.profiles / "providers" / "kimi"
        base.mkdir(parents=True, exist_ok=True)
        doc = {"provider": name, "harness": "kimi", "model": "kimi-code/k3.1-pro",
               "verified": {"tool_calls": True, "streaming": True,
                            "context_params": bool(ok), "min_e2e": True}}
        (base / ("%s.json" % name)).write_text(json.dumps(doc), encoding="utf-8")

    def cleanup(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def part_a(env):
    print("== A 报告六块与校验 ==")
    from share.import_report import build_report
    report = build_report(env.pkg, profiles_dir=env.profiles)
    for key in ("validation", "roles", "providers", "recommendations",
                "binding_diff", "notes"):
        check("A01 报告含 %s" % key, key in report)
    check("A02 导出包十项校验通过", report["validation"]["ok"] is True,
          report["validation"])
    check("A03 角色数四个", {e["role"] for e in report["roles"]} ==
          {"writer", "reviewer", "fixer", "verifier"})
    check("A04 每个角色都有 status/detail",
          all(e.get("status") and e.get("detail") for e in report["roles"]))


def part_b(env):
    print("== B 角色三态 ==")
    from share.import_report import build_report

    # 本机满足
    report = build_report(env.pkg, profiles_dir=env.profiles)
    for entry in report["roles"]:
        check("B01 %s 通过或补偿" % entry["role"],
              entry["status"] in ("pass", "compensated"), entry["status"])
        if entry["status"] == "compensated":
            check("B02 %s 补偿档写明了方式" % entry["role"], bool(entry.get("compensation")))

    # 缺 forms
    env2 = Env()
    try:
        env2.edit_kimi(lambda d: d.setdefault("capability_status", {}).update({"forms": "unverified"}))
        rep = build_report(env2.pkg, profiles_dir=env2.profiles)
        entry = {e["role"]: e for e in rep["roles"]}["writer"]
        check("B03 缺 forms 被判 rejected", entry["status"] == "rejected", entry["status"])
        check("B04 拒绝说明里点名 forms", "forms" in entry["detail"], entry["detail"])
        check("B05 有一个角色被拒时总 ok 为假", rep["ok"] is False)
    finally:
        env2.cleanup()

    # min_version 高于本机
    env3 = Env()
    try:
        env3.edit_kimi(lambda d: d.update({"min_version": "99.0.0", "version": "2.10.0"}))
        rep = build_report(env3.pkg, profiles_dir=env3.profiles)
        entry = {e["role"]: e for e in rep["roles"]}["writer"]
        check("B06 min_version 过高被判 rejected（不是漏成 pass）",
              entry["status"] == "rejected", entry["status"])
        check("B07 拒绝说明带版本或升级字样",
              ("版本" in entry["detail"]) or ("升级" in entry["detail"]), entry["detail"])
    finally:
        env3.cleanup()

    # resume 不满足
    env4 = Env()
    try:
        env4.edit_kimi(lambda d: d.update({"resume": False}))
        flow = json.loads((env4.pkg / "flow.json").read_text(encoding="utf-8"))
        flow["requires"] = {"resume": True}
        (env4.pkg / "flow.json").write_text(json.dumps(flow, ensure_ascii=False, indent=2),
                                            encoding="utf-8")
        import flowpkg
        flowpkg.write_manifest(str(env4.pkg))
        rep = build_report(env4.pkg, profiles_dir=env4.profiles)
        entry = {e["role"]: e for e in rep["roles"]}["writer"]
        check("B08 requires.resume 不满足被判 rejected", entry["status"] == "rejected",
              entry["status"])
        check("B09 说明提到 resume", "resume" in entry["detail"].lower(), entry["detail"])
    finally:
        env4.cleanup()

    # 完全没有档案 → 全 rejected，不许假装通过
    empty = env.tmp / "empty-profiles"
    empty.mkdir(exist_ok=True)
    rep = build_report(env.pkg, profiles_dir=empty)
    check("B10 没有任何档案时全部 rejected",
          all(e["status"] == "rejected" for e in rep["roles"]))
    check("B11 notes 写明档案目录问题", any("档案" in n for n in rep["notes"]), rep["notes"])


def part_c(env):
    print("== C 推荐只来自已过闸 ==")
    from share.import_report import build_report

    env2 = Env()
    try:
        env2.add_provider("moonshot", ok=True)
        env2.add_provider("partial", ok=False)
        # 名字排在最前的缺闸 provider：只看「推荐里有谁」抓不住「不看闸」，
        # 必须放一个会抢到第一顺位的缺闸项，才能证明闸真的被看了。
        env2.add_provider("aaa_unpassed", ok=False)
        rep = build_report(env2.pkg, profiles_dir=env2.profiles)
        recs = rep["recommendations"]["by_role"]
        check("C01 每个角色都有推荐", all(recs.get(r) for r in
                                          ("writer", "reviewer", "fixer", "verifier")))
        check("C02 推荐只能是已过闸的 moonshot",
              all((rec or {}).get("provider") == "moonshot" for rec in recs.values()),
              recs)
        check("C03 缺闸的 partial 不出现在推荐里",
              not any((rec or {}).get("provider") == "partial" for rec in recs.values()))
        check("C03b 名字排最前但缺闸的 aaa_unpassed 也不许被推荐",
              not any((rec or {}).get("provider") == "aaa_unpassed" for rec in recs.values()),
              recs)
        listed = {p["provider"]: p for p in rep["providers"]}
        check("C04 providers 列表里 partial 标记缺闸",
              "partial" in listed and listed["partial"]["gates_ok"] is False, listed)
        check("C05 推荐带 model 与 harness",
              all((rec or {}).get("harness") == "kimi" and (rec or {}).get("model")
                  for rec in recs.values()), recs)
    finally:
        env2.cleanup()

    rep = build_report(env.pkg, profiles_dir=env.profiles)
    check("C06 没有可用 provider 时明说",
          rep["recommendations"]["note"] == "本机没有可用 provider",
          rep["recommendations"])
    check("C07 角色上的 recommend_reason 也说明白",
          all(e["recommend_reason"] == "本机没有可用 provider" for e in rep["roles"]))


def part_d(env):
    print("== D 绑定 diff 只算不写 ==")
    env2 = Env()
    try:
        env2.add_provider("moonshot", ok=True)
        binding = env2.tmp / "platform.toml"
        binding.write_text(
            'schema = 1\n\n[defaults]\ntimeout_s = 900\n\n'
            '[bind.writer]\nharness = "kimi"\nprovider = "old"\nmodel = "old"\n',
            encoding="utf-8",
        )
        before, mtime = sha(binding), binding.stat().st_mtime_ns
        from share.import_report import build_report
        rep = build_report(env2.pkg, profiles_dir=env2.profiles, binding_path=str(binding))
        check("D01 导入后绑定文件字节未变", sha(binding) == before)
        check("D02 导入后绑定文件 mtime 未变", binding.stat().st_mtime_ns == mtime)
        bd = rep["binding_diff"]
        check("D03 有 diff 内容", bool(bd.get("diff")), bd)
        check("D04 diff 里写着新 provider", "moonshot" in (bd.get("diff") or ""))
        check("D05 变了的角色里有 writer", "writer" in (bd.get("changed_roles") or []))
        check("D06 diff 里也补了原本没有的角色段（reviewer 等）",
              "[bind.reviewer]" in (bd.get("new_text") or bd.get("diff") or ""))
        # 生成的 new_text 必须能过 load_binding
        from runner.binding import load_binding
        probe = env2.tmp / "probe-bound.toml"
        probe.write_text(bd["new_text"], encoding="utf-8")
        check("D07 新绑定全文能过 load_binding",
              load_binding(str(probe)) is not None)

        rep2 = build_report(env2.pkg, profiles_dir=env2.profiles,
                            binding_path=str(env2.tmp / "nope.toml"))
        check("D08 缺绑定文件时 diff 为 None 且不抛",
              rep2["binding_diff"].get("diff") is None and rep2["binding_diff"].get("reason"))
        check("D09 notes 里写了原因", any("binding" in n for n in rep2["notes"]), rep2["notes"])

        bad = env2.tmp / "bad.toml"
        bad.write_text("this is not toml [", encoding="utf-8")
        from share.binding_diff import diff_binding
        from core.errors import PlatformError
        raised = None
        try:
            diff_binding(str(bad), {"writer": {"harness": "kimi", "provider": "moonshot",
                                                "model": "kimi-code/k3.1-pro"}})
        except PlatformError as exc:
            raised = exc
        check("D10 坏绑定文本抛 PRECONDITION_FAILED", raised is not None)
        check("D11 坏绑定文本在抛出后没被改动", bad.read_text(encoding="utf-8") == "this is not toml [")
    finally:
        env2.cleanup()


def part_e(env):
    print("== E 单文件 flow.platform.toml ==")
    from share.import_report import build_report, render_text
    single = env.tmp / "flow.platform.toml"
    single.write_text(
        'format = "cafe.platform"\n'
        'unknown_thing = 123\n'
        '[roles.writer]\nneeds = ["prompt", "forms"]\n'
        '[roles.reviewer]\nneeds = ["prompt"]\n'
        '[requires]\nresume = true\n',
        encoding="utf-8",
    )
    rep = build_report(single, profiles_dir=env.profiles)
    check("E01 来源标成 flow.platform.toml", rep["source"] == "flow.platform.toml")
    check("E02 读出角色 writer 与 reviewer",
          {e["role"] for e in rep["roles"]} == {"writer", "reviewer"})
    check("E03 读不动的字段进了 notes",
          any("unknown_thing" in n for n in rep["notes"]), rep["notes"])
    check("E04 单文件不走包校验并写明",
          any("单文件" in n for n in rep["notes"]), rep["notes"])
    check("E05 文本版能渲染且非空", len(render_text(rep)) > 50)
    check("E06 单文件报告里也没有密钥样式串",
          "sk-" not in json.dumps(rep, ensure_ascii=False))


def part_f(env):
    print("== F 事件与 CLI ==")
    from core.events import EventStore
    from share.import_report import build_report

    data = env.tmp / "data"
    store = EventStore(str(data))
    try:
        build_report(env.pkg, profiles_dir=env.profiles, events=store)
        events = store.read(after_seq=0, limit=100)
        imported = [e for e in events if e.type == "share.imported"]
        check("F01 落了恰一条 share.imported", len(imported) == 1, len(imported))
        payload = imported[0].payload if imported else {}
        check("F02 载荷带 pkg/workflow_id/ok",
              payload.get("pkg") and payload.get("workflow_id") and isinstance(payload.get("ok"), bool),
              payload)
        check("F03 载荷带 rejected_roles 与 compensated_roles",
              isinstance(payload.get("rejected_roles"), list)
              and isinstance(payload.get("compensated_roles"), list), payload)
        check("F04 事件类型只有 share.imported", {e.type for e in events} == {"share.imported"})
    finally:
        store.close()

    # 有 rejected 角色时，载荷里的名单必须是真名单（不能是空数组占位）
    env3 = Env()
    try:
        env3.edit_kimi(lambda d: d.setdefault("capability_status", {}).update({"forms": "unverified"}))
        data3 = env3.tmp / "data"
        store3 = EventStore(str(data3))
        try:
            rep3 = build_report(env3.pkg, profiles_dir=env3.profiles, events=store3)
            ev3 = [e for e in store3.read(after_seq=0, limit=100) if e.type == "share.imported"]
            payload3 = ev3[0].payload if ev3 else {}
            rejected = [e["role"] for e in rep3["roles"] if e["status"] == "rejected"]
            check("F07 rejected_roles 不是空占位（真的列了被拒角色）",
                  bool(rejected) and payload3.get("rejected_roles") == rejected,
                  (payload3.get("rejected_roles"), rejected))
            check("F08 ok 为假时事件里也写假", payload3.get("ok") is False, payload3.get("ok"))
        finally:
            store3.close()
    finally:
        env3.cleanup()

    env2 = Env()
    try:
        env2.edit_kimi(lambda d: d.setdefault("capability_status", {}).update({"forms": "unverified"}))
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        proc = subprocess.run(
            [sys.executable, str(PLATFORM_DIR / "cli.py"), "import", str(env2.pkg),
             "--json", "--profiles", str(env2.profiles)],
            capture_output=True, text=True, env=env, timeout=180,
        )
        check("F05 有 rejected 角色时退出码非零", proc.returncode != 0, proc.returncode)
        parsed = None
        try:
            parsed = json.loads(proc.stdout)
        except ValueError:
            pass
        check("F06 退出码非零时 stdout 仍是完整 JSON 报告",
              isinstance(parsed, dict) and "roles" in parsed)
    finally:
        env2.cleanup()


def main():
    env = Env()
    try:
        for name, fn in (("A", part_a), ("B", part_b), ("C", part_c),
                         ("D", part_d), ("E", part_e), ("F", part_f)):
            try:
                fn(env)
            except Exception as exc:  # noqa: BLE001 - 异常即失败
                check("%s 段没有抛异常" % name, False, "%s: %s" % (type(exc).__name__, exc))
    finally:
        env.cleanup()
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
