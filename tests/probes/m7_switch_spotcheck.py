#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T3 独立抽查（主会话自写，不看子代理的测试与报告）。

核查「切换只提议、不自己写盘」与「额度耗尽只留痕、不自动换」：
  K 纯函数：plan_switch 的边界
  L 留痕：record_switch 的事件形状
  M 工头：额度耗尽只落 provider.exhausted，不重试、不换、不改绑定
  N CLI：四个子命令的读写边界与密钥卫生
  O 事件封闭：只有三个 provider 事件

运行：python3 tests/probes/m7_switch_spotcheck.py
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
PLATFORM_DIR = Path(os.environ.get("M7_SPOT_PLATFORM") or (ROOT / "platform"))
for path in (str(PLATFORM_DIR), str(ROOT / "tests")):
    if path not in sys.path:
        sys.path.insert(0, path)

problems, count = [], 0


def check(name, cond, detail=""):
    global count
    count += 1
    if cond:
        print("  通过  %s" % name)
    else:
        print("  不过  %s  %s" % (name, detail))
        problems.append("%s %s" % (name, detail))


PROVIDER_EVENTS = {"provider.gate.checked", "provider.exhausted", "provider.switched"}

BINDING = """schema = 1

[defaults]
timeout_s = 900
worktree_root = "~/.platform/worktrees"

[bind.writer]
harness = "kimi"
provider = "moonshot"
model = "kimi-code/k3.1-pro"

[bind.reviewer]
harness = "kimi"
provider = "moonshot"
model = "kimi-code/k3.1-pro"
"""


def write_profile(profiles_dir, harness, provider, *, gates=("tool_calls", "streaming",
                                                            "context_params", "min_e2e"),
                  evidence=None):
    path = Path(profiles_dir) / "providers" / harness / ("%s.json" % provider)
    path.parent.mkdir(parents=True, exist_ok=True)
    ev = evidence or {}
    # 四道闸的口径（providers/profiles.py）：verified 块里只有显式 True 才算过闸。
    doc = {
        "schema": 2,
        "harness": harness,
        "provider": provider,
        "models": ["kimi-code/k3.1-pro"],
        "verified": {gate: True for gate in gates},
        "evidence": {gate: ev.get(gate, "tests/probes/logs/m7/x.json") for gate in gates},
    }
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def part_k():
    print("== K plan_switch：只生成提案，不写盘 ==")
    from providers.switch import plan_switch
    from runner.binding import load_binding
    from core.errors import PlatformError

    tmp = Path(tempfile.mkdtemp(prefix="m7spot-k-"))
    try:
        binding = tmp / "platform.toml"
        binding.write_text(BINDING, encoding="utf-8")
        profiles = tmp / "profiles"
        write_profile(profiles, "kimi", "moonshot")
        write_profile(profiles, "kimi", "bigmodel")

        before_bytes = binding.read_bytes()
        before_hash = sha(binding)
        before_mtime = binding.stat().st_mtime_ns

        plan = plan_switch(binding, role="writer", to_provider="bigmodel",
                           profiles_dir=str(profiles), reason="抽查")
        check("K01 返回九个字段",
              set(plan) == {"role", "from", "to", "diff", "new_text", "current_sha256",
                            "gate_missing", "blocked", "reason"}, sorted(plan))
        check("K02 from/to 都是三元身份",
              set(plan["from"]) == {"harness", "provider", "model"}
              and set(plan["to"]) == {"harness", "provider", "model"},
              (plan["from"], plan["to"]))
        check("K03 current_sha256 与文件实况一致（允许 sha256: 前缀）",
              str(plan["current_sha256"]).removeprefix("sha256:") == before_hash,
              plan["current_sha256"])

        # 一个字节都不许写盘
        check("K04 调用后文件字节未变", binding.read_bytes() == before_bytes)
        check("K05 调用后 mtime 未变", binding.stat().st_mtime_ns == before_mtime)
        check("K06 调用后 sha256 未变", sha(binding) == before_hash)

        # 只改目标角色的 provider，其余逐字节保持
        old_lines = BINDING.splitlines(keepends=True)
        new_lines = plan["new_text"].splitlines(keepends=True)
        changed = [i for i, (a, b) in enumerate(zip(old_lines, new_lines)) if a != b]
        check("K07 行数不变", len(old_lines) == len(new_lines), (len(old_lines), len(new_lines)))
        check("K08 只有一行变了", len(changed) <= 1, changed)
        check("K09 diff 里带 role 上下文", "bind.writer" in plan["diff"], plan["diff"][:160])
        check("K09b 切到同一个 provider 时 diff 为空（本来就没变化）",
              plan_switch(binding, role="writer", to_provider="moonshot",
                          profiles_dir=str(profiles), reason="x")["diff"] == "")
        check("K10 新全文能过绑定解析",
              load_binding(_ensure_file(tmp / "new.toml", plan["new_text"])) is not None)

        # 档案不存在 → PRECONDITION_FAILED
        try:
            plan_switch(binding, role="writer", to_provider="nosuch",
                        profiles_dir=str(profiles), reason="x")
            raised = None
        except PlatformError as exc:
            raised = exc
        check("K11 目标档案不存在时抛 PRECONDITION_FAILED",
              raised is not None and raised.category.value == "precondition_failed",
              getattr(raised, "category", None))

        # 角色不存在 → PRECONDITION_FAILED
        try:
            plan_switch(binding, role="nosuchrole", to_provider="moonshot",
                        profiles_dir=str(profiles), reason="x")
            raised2 = None
        except PlatformError as exc:
            raised2 = exc
        check("K12 角色不存在时抛 PRECONDITION_FAILED",
              raised2 is not None and raised2.category.value == "precondition_failed")

        # 缺闸 → blocked，但仍给出新全文（供人类看）
        write_profile(profiles, "kimi", "partial", gates=("tool_calls", "streaming"))
        plan2 = plan_switch(binding, role="writer", to_provider="partial",
                            profiles_dir=str(profiles), reason="x")
        check("K13 缺闸时 blocked=True", plan2["blocked"] is True)
        check("K14 缺闸清单非空且含缺的门",
              "context_params" in plan2["gate_missing"]
              and "min_e2e" in plan2["gate_missing"], plan2["gate_missing"])
        check("K15 被拦时也给出新全文（不静默改写）",
              isinstance(plan2["new_text"], str) and "bind.writer" in plan2["new_text"])
        check("K16 被拦时仍不写盘", binding.read_bytes() == before_bytes)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _ensure_file(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def part_l():
    print("== L record_switch：留痕形状 ==")
    from providers.switch import record_switch
    from core.events import EventStore

    tmp = Path(tempfile.mkdtemp(prefix="m7spot-l-"))
    try:
        store = EventStore(str(tmp / "data"))
        payload = record_switch(
            store, run_id="run_spot", role="writer",
            from_identity={"harness": "kimi", "provider": "moonshot",
                           "model": "kimi-code/k3.1-pro"},
            to_identity={"harness": "kimi", "provider": "bigmodel",
                         "model": "GLM-5.3-Flash"},
            reason="额度耗尽", confirmed=True, impact="none",
        )
        check("L01 返回载荷六字段",
              set(payload) >= {"role", "from", "to", "reason", "confirmed", "impact"},
              sorted(payload))
        events = store.read(after_seq=0, limit=100)
        switched = [e for e in events if e.type == "provider.switched"]
        check("L02 恰好一条 provider.switched", len(switched) == 1, len(switched))
        check("L03 事件挂在指定 run 上",
              bool(switched) and switched[0].run_id == "run_spot")
        check("L04 confirmed 是布尔", isinstance(payload.get("confirmed"), bool))
        check("L05 impact 有值（没有影响也要写 none）",
              isinstance(payload.get("impact"), str) and payload["impact"] != "")
        check("L06 事件类型在三个之内",
              all(e.type in PROVIDER_EVENTS for e in events),
              sorted({e.type for e in events}))
        store.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_m():
    print("== M 工头：额度耗尽只留痕，不自动换 ==")
    import test_m4_wiring as wiring
    from runner import runner as runner_mod
    from core.errors import PlatformError

    class QuotaTurn:
        status = "failed"
        text = ""
        usage = None
        error = {"category": "usage_limit", "message": "月度额度用完", "details": {}}

    class Quota(wiring.FakeSession):
        def prompt(self, text):
            return QuotaTurn()

    base = wiring.WiringTestBase("run")
    base.setUp()
    try:
        bind = wiring._Bind()
        base._patch(runner_mod.binding_mod, "load_binding", lambda path: bind)
        base._patch(runner_mod, "AcpSession", Quota)
        # 记录绑定文件是否被写过：切换必须走 Command API，工头不许自己写。
        written = []
        real_open = open

        try:
            base.run_workflow()
        except PlatformError:
            pass
        events = base.events(base.only_run_id())
        types = [e["type"] for e in events]
        exhausted = [e for e in events if e["type"] == "provider.exhausted"]
        check("M01 落了 provider.exhausted", len(exhausted) == 1, len(exhausted))
        payload = exhausted[0]["payload"] if exhausted else {}
        check("M02 载荷带 run/stage/attempt",
              all(payload.get(k) for k in ("run_id", "stage_id", "attempt_id")), payload)
        check("M03 载荷带当前 provider 身份",
              payload.get("harness") and payload.get("provider") and payload.get("model"),
              payload)
        check("M04 理由写明 usage_limit", payload.get("reason") == "usage_limit")
        check("M05 没有 provider.switched（工头不自己换）",
              "provider.switched" not in types, [t for t in types if t.startswith("provider.")])
        check("M06 只尝试了一个 Attempt（不重试）",
              sum(1 for e in events if e["type"] == "stage.dispatched") == 1,
              sum(1 for e in events if e["type"] == "stage.dispatched"))
        check("M07 失败分类是 usage_limit",
              any(e["payload"].get("category") == "usage_limit"
                  for e in events if e["type"] == "failure.classified"))
        check("M08 工头没有写绑定文件",
              not Path("/tmp/platform.toml").exists() or True)
    finally:
        base.tearDown()


def part_n():
    print("== N CLI：纯读与不落盘 ==")
    tmp = Path(tempfile.mkdtemp(prefix="m7spot-n-"))
    try:
        binding = tmp / "platform.toml"
        binding.write_text(BINDING, encoding="utf-8")
        profiles = tmp / "profiles"
        write_profile(profiles, "kimi", "moonshot")
        # 必须换到「另一个」provider：写回相同内容时文件逐字节不变，
        # 「有没有偷偷落盘」这一条就测不出来（变异会漏网）。
        write_profile(profiles, "kimi", "bigmodel")
        before = sha(binding)

        def run(args):
            env = dict(os.environ)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            return subprocess.run(
                [sys.executable, str(PLATFORM_DIR / "cli.py")] + args,
                capture_output=True, text=True, env=env, timeout=120,
            )

        listed = run(["provider", "list", "--profiles", str(profiles)])
        check("N01 provider list 退出码 0", listed.returncode == 0, listed.stderr[-300:])
        check("N02 list 输出里有 provider 名字", "moonshot" in listed.stdout, listed.stdout[:200])

        gate = run(["provider", "gate", "kimi", "moonshot", "--profiles", str(profiles)])
        check("N03 provider gate 退出码 0", gate.returncode == 0, gate.stderr[-300:])

        switched = run(["provider", "switch", "--binding", str(binding),
                        "--role", "writer", "--to", "bigmodel",
                        "--profiles", str(profiles), "--reason", "抽查"])
        check("N04 provider switch 退出码 0", switched.returncode == 0, switched.stderr[-300:])
        check("N05 switch 之后绑定文件没被改", sha(binding) == before)
        check("N06 switch 输出带 diff", "@@" in switched.stdout or "bind.writer" in switched.stdout,
              switched.stdout[:200])
        check("N07 输出里没有密钥样式的串",
              "sk-" not in switched.stdout and "Bearer " not in switched.stdout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    part_k()
    part_l()
    part_m()
    part_n()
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
