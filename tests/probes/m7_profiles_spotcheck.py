#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T1 provider 档案与体检接线的独立抽查（主会话写）。

用法：python3 tests/probes/m7_profiles_spotcheck.py

按 M7 契约第 3、4 节与 tasks/m7/T1-profiles.md 的契约条文断言，
夹具全部自建（临时目录），不复用 tests/test_m7_profiles.py 的判定代码。
"""

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "platform"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from providers import profiles as P  # noqa: E402
from runner import preflight as PF  # noqa: E402

PASS = []
FAIL = []


def check(name, ok, detail=""):
    if ok:
        PASS.append(name)
        print("OK   %s" % name)
    else:
        FAIL.append((name, detail))
        print("FAIL %s :: %s" % (name, detail))


def raises_precondition(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except PlatformError as exc:
        return exc.category == ErrorCategory.PRECONDITION_FAILED, str(exc.category)
    except Exception as exc:  # noqa: BLE001
        return False, "抛了 %s：%s" % (type(exc).__name__, exc)
    return False, "没抛异常"


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    return path


def make_profiles(tmp):
    """一个临时 profiles 目录：默认档案 + 两个 provider 档案。"""
    root = Path(tmp) / "profiles"
    root.mkdir(parents=True, exist_ok=True)
    write_json(root / "kimi.json", {
        "name": "kimi", "version": "2.10.0", "headless": "acp",
        "capability_status": {"prompt": "contract_tested", "forms": "contract_tested"},
        "providers": [{"id": "moonshot", "models": ["kimi-k2"],
                       "verified": {"tool_call": True, "stream": True,
                                    "context": False, "e2e": True}}],
    })
    write_json(root / "providers" / "kimi" / "full.json", {
        "harness": "kimi", "provider": "full", "model": "kimi-k2",
        "verified": {"tool_calls": True, "streaming": True,
                     "context_params": True, "min_e2e": True},
    })
    write_json(root / "providers" / "kimi" / "half.json", {
        "harness": "kimi", "provider": {"id": "half", "label": "半过闸"},
        "model": "kimi-k2",
        "verified": {"tool_calls": True, "streaming": False,
                     "context_params": False, "min_e2e": True},
    })
    write_json(root / "providers" / "kimi" / "legacy.json", {
        "name": "kimi",
        "providers": [{"id": "legacy", "models": ["kimi-k2"],
                       "verified": {"tool_call": True, "stream": True,
                                    "context": True, "e2e": True}}],
    })
    write_json(root / "providers" / "kimi" / "none.json", {
        "harness": "kimi", "provider": "none", "model": "kimi-k2",
    })
    (root / "providers" / "kimi" / "notjson.txt").write_text("x", encoding="utf-8")
    return root


def main():
    tmp = tempfile.mkdtemp(prefix="m7spot-")
    try:
        prof = make_profiles(tmp)

        # ---- A 模块形状 -------------------------------------------
        for name in ("provider_profile_path", "has_provider_profile",
                     "load_provider_profile", "list_providers",
                     "provider_identity", "missing_gates", "is_provider_profile"):
            check("A01 有函数 %s" % name, callable(getattr(P, name, None)), "缺")
        check("A02 GATES 是四道且顺序固定",
              tuple(P.GATES) == ("tool_calls", "streaming", "context_params", "min_e2e"),
              repr(P.GATES))
        check("A03 旧键映射四项齐全",
              P.LEGACY_VERIFIED_KEYS == {"tool_call": "tool_calls", "stream": "streaming",
                                         "context": "context_params", "e2e": "min_e2e"},
              repr(P.LEGACY_VERIFIED_KEYS))

        # ---- B 路径与读取 -----------------------------------------
        want = prof / "providers" / "kimi" / "full.json"
        check("B01 路径形状对",
              Path(P.provider_profile_path("kimi", "full", prof)) == want,
              str(P.provider_profile_path("kimi", "full", prof)))
        check("B02 has_provider_profile 存在为真",
              P.has_provider_profile("kimi", "full", prof) is True, "")
        check("B03 has_provider_profile 不存在为假",
              P.has_provider_profile("kimi", "nope", prof) is False, "")
        check("B04 provider 为空时为假",
              P.has_provider_profile("kimi", None, prof) is False, "")
        try:
            got = P.load_provider_profile("kimi", "nope", prof)
        except PlatformError as exc:
            got = "抛了 %s" % exc.category
        except Exception as exc:  # noqa: BLE001
            got = "抛了 %s：%s" % (type(exc).__name__, exc)
        check("B05 缺文件 load 返回 None 不抛", got is None, repr(got))
        write_json(prof / "providers" / "kimi" / "broken.json", None)
        (prof / "providers" / "kimi" / "broken.json").write_text("{不是 JSON", encoding="utf-8")
        ok, detail = raises_precondition(P.load_provider_profile, "kimi", "broken", prof)
        check("B06 损坏档案抛 PRECONDITION_FAILED", ok, detail)
        (prof / "providers" / "kimi" / "list.json").write_text("[1,2]", encoding="utf-8")
        ok, detail = raises_precondition(P.load_provider_profile, "kimi", "list", prof)
        check("B07 非对象档案抛 PRECONDITION_FAILED", ok, detail)
        try:
            P.load_provider_profile("kimi", "broken", prof)
        except PlatformError as exc:
            check("B08 错误 details 带 path",
                  "path" in (exc.details or {}), repr(exc.details))

        # ---- C list_providers -------------------------------------
        names = P.list_providers("kimi", prof)
        check("C01 升序", names == sorted(names), repr(names))
        check("C02 含四份 json 档案",
              set(names) == {"full", "half", "legacy", "none", "broken", "list"},
              repr(names))
        check("C03 不列非 .json 文件", "notjson" not in names, repr(names))
        check("C04 目录不存在返回空列表",
              P.list_providers("nosuch", prof) == [], repr(P.list_providers("nosuch", prof)))

        # ---- D provider_identity ----------------------------------
        ident = P.provider_identity({"harness": "kimi", "provider": "full", "model": "kimi-k2"})
        check("D01 三个键都在", set(ident) == {"harness", "provider", "model"}, repr(ident))
        check("D02 顶层 provider 字符串",
              ident == {"harness": "kimi", "provider": "full", "model": "kimi-k2"}, repr(ident))
        ident = P.provider_identity({"harness": "kimi", "provider": {"id": "half"}, "model": "m"})
        check("D03 顶层 provider 对象取 id", ident["provider"] == "half", repr(ident))
        ident = P.provider_identity({"name": "kimi",
                                     "providers": [{"id": "legacy", "models": ["kimi-k2"]}]})
        check("D04 只有 providers[0] 时取到",
              ident == {"harness": "kimi", "provider": "legacy", "model": "kimi-k2"},
              repr(ident))
        ident = P.provider_identity({})
        check("D05 都认不出时三项都是 unknown",
              ident == {"harness": "unknown", "provider": "unknown", "model": "unknown"},
              repr(ident))
        ident = P.provider_identity(None)
        check("D06 非 dict 也不抛且三键齐全",
              set(ident) == {"harness", "provider", "model"}, repr(ident))

        # ---- E missing_gates --------------------------------------
        full = P.load_provider_profile("kimi", "full", prof)
        check("E01 四项全真 → 空", P.missing_gates(full) == [], repr(P.missing_gates(full)))
        half = P.load_provider_profile("kimi", "half", prof)
        check("E02 缺两项且按 GATES 顺序",
              P.missing_gates(half) == ["streaming", "context_params"],
              repr(P.missing_gates(half)))
        check("E03 字符串 true 不算过闸",
              P.missing_gates({"verified": {"tool_calls": "true", "streaming": True,
                                            "context_params": True, "min_e2e": True}})
              == ["tool_calls"], "")
        check("E04 数字 1 不算过闸",
              P.missing_gates({"verified": {"tool_calls": 1, "streaming": True,
                                            "context_params": True, "min_e2e": True}})
              == ["tool_calls"], "")
        check("E05 None 不算过闸",
              P.missing_gates({"verified": {"tool_calls": None, "streaming": True,
                                            "context_params": True, "min_e2e": True}})
              == ["tool_calls"], "")
        legacy = P.load_provider_profile("kimi", "legacy", prof)
        check("E06 旧键名能映射", P.missing_gates(legacy) == [], repr(P.missing_gates(legacy)))
        none = P.load_provider_profile("kimi", "none", prof)
        check("E07 没有 verified → 四项全缺",
              P.missing_gates(none) == list(P.GATES), repr(P.missing_gates(none)))
        check("E08 非 dict → 四项全缺不抛",
              P.missing_gates("x") == list(P.GATES), "")
        check("E09 新键优先于旧键",
              P.missing_gates({"verified": {"tool_calls": False, "tool_call": True,
                                            "streaming": True, "context_params": True,
                                            "min_e2e": True}}) == ["tool_calls"], "")
        check("E10 verified 在 providers[0] 里也认",
              P.missing_gates({"providers": [{"verified": {"tool_calls": True,
                                                           "streaming": True,
                                                           "context_params": True,
                                                           "min_e2e": True}}]}) == [], "")

        # ---- F is_provider_profile -------------------------------
        check("F01 顶层 provider 字符串为真",
              P.is_provider_profile({"provider": "x"}) is True, "")
        check("F02 顶层 provider 对象为真",
              P.is_provider_profile({"provider": {"id": "x"}}) is True, "")
        check("F03 没有 provider 字段为假",
              P.is_provider_profile({"name": "kimi"}) is False, "")
        check("F04 非 dict 为假", P.is_provider_profile(None) is False, "")

        # ---- G preflight 接线 ------------------------------------
        default = PF.load_profile("kimi", prof)
        raw = json.loads((prof / "kimi.json").read_text(encoding="utf-8"))
        check("G01 不给 provider 时与默认档案一致", default == raw, "与文件内容不同")
        check("G02 给了 provider 但文件不存在仍走默认",
              PF.load_profile("kimi", prof, provider="nope") == raw, "")
        check("G03 给了 provider 且文件存在走 provider 档案",
              PF.load_profile("kimi", prof, provider="full") == full, "")
        check("G04 损坏的 provider 档案不静默回落",
              raises_precondition(PF.load_profile, "kimi", prof, provider="broken")[0], "")

        # evaluate：缺闸 provider 被拦
        from runner.binding import load_binding  # noqa: E402
        from runner.flow import load_flow  # noqa: E402

        pkg = ROOT / "examples" / "flow-packages" / "plan-review-fix"
        binding_path = ROOT / "examples" / "platform.toml"
        flow = load_flow(str(pkg))
        binding = load_binding(str(binding_path))

        # 把 writer 角色的 provider 改成缺闸的那家（临时绑定）
        text = binding_path.read_text(encoding="utf-8")
        half_binding = Path(tmp) / "platform-half.toml"
        half_binding.write_text(text.replace('provider = "moonshot"', 'provider = "half"', 1),
                                encoding="utf-8")
        b_half = load_binding(str(half_binding))
        rep = PF.evaluate(flow, b_half, profiles_dir=str(prof))
        gate_items = [item for item in rep.blocked if str(item).startswith("gate:")]
        check("G05 缺闸 provider 让体检不通过", rep.ok is False, repr(rep.blocked))
        check("G06 blocked 里有 gate:<role>:<gate>",
              any(str(item).startswith("gate:") for item in rep.blocked),
              repr(rep.blocked))
        check("G07 缺的两道都进了 blocked",
              sum(1 for item in gate_items if item.endswith("streaming")) >= 1
              and sum(1 for item in gate_items if item.endswith("context_params")) >= 1,
              repr(gate_items))
        rep2 = PF.evaluate(flow, b_half, profiles_dir=str(prof), allow_unverified=True)
        check("G08 allow_unverified 不放行闸",
              rep2.ok is False and any(str(i).startswith("gate:") for i in rep2.blocked),
              repr(rep2.blocked))

        full_binding = Path(tmp) / "platform-full.toml"
        full_binding.write_text(text.replace('provider = "moonshot"', 'provider = "full"', 1),
                                encoding="utf-8")
        b_full = load_binding(str(full_binding))
        rep3 = PF.evaluate(flow, b_full, profiles_dir=str(prof))
        check("G09 四闸全过不因闸被拦",
              not any(str(i).startswith("gate:") for i in rep3.blocked),
              repr(rep3.blocked))

        # ---- H 出厂档案与真实绑定没被弄坏 -----------------------
        real_prof = ROOT / "platform" / "profiles"
        check("H01 出厂目录下没有 providers/ 目录",
              not (real_prof / "providers").exists(), "被建出来了")
        rep_real = PF.evaluate(flow, binding, profiles_dir=str(real_prof))
        check("H02 真实绑定＋真实档案体检仍通过", rep_real.ok is True, repr(rep_real.blocked))
        check("H03 真实体检里没有任何 gate: 项",
              not any(str(i).startswith("gate:") for i in rep_real.blocked),
              repr(rep_real.blocked))
        kimi = json.loads((real_prof / "kimi.json").read_text(encoding="utf-8"))
        check("H04 出厂 kimi 档案仍是默认档案（不是 provider 档案）",
              P.is_provider_profile(kimi) is False, "")
        check("H05 出厂档案的 missing_gates 仍认旧键名",
              P.missing_gates(kimi) == ["context_params"],
              repr(P.missing_gates(kimi)))

        print("")
        print("通过 %d 项，失败 %d 项" % (len(PASS), len(FAIL)))
        return 0 if not FAIL else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _guarded():
    try:
        return main()
    except Exception as exc:  # noqa: BLE001 - 崩了也要留下 FAIL 行
        print("FAIL 抽查脚本自身异常 :: %s: %s" % (type(exc).__name__, exc))
        return 1


if __name__ == "__main__":
    sys.exit(_guarded())
