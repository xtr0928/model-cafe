#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主会话独立抽查：体检的只读两档、出厂 kimi 档案、plan-review-fix 示例包。

不采信子代理自己的测试。全部只用标准库。
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from runner.binding import load_binding  # noqa: E402
from runner.preflight import (  # noqa: E402
    CONTRACT_TESTED,
    LEVEL_INFO,
    LEVEL_WARNING,
    READONLY_TIER_COMPENSATION,
    READONLY_TIER_NATIVE,
    _readonly_tier,
    evaluate,
    preflight,
    report_payload,
)
import flowpkg  # noqa: E402
from runner.flow import load_flow  # noqa: E402

PROFILES = os.path.join(ROOT, "platform", "profiles")
PKG_NEW = os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix")
PKG_M3 = os.path.join(ROOT, "examples", "flow-packages", "plan-then-review")

problems = []
total = 0


def check(cond, msg):
    global total
    total += 1
    if not cond:
        problems.append(msg)


class FakeFlow(object):
    def __init__(self, roles):
        self.roles = roles


class Recorder(object):
    def __init__(self):
        self.events = []

    def append(self, type_, run_id=None, payload=None):
        self.events.append((type_, run_id, payload))

    def types(self):
        return [item[0] for item in self.events]


def write_binding(dirpath, roles):
    lines = [
        "schema = 1",
        "",
        "[defaults]",
        "timeout_s = 900",
        "max_steps = 60",
        'worktree_root = "~/.platform/worktrees"',
        "",
    ]
    for role, harness in roles.items():
        lines += [
            "[bind.%s]" % role,
            'harness = "%s"' % harness,
            'provider = "p"',
            'model = "m"',
            "",
        ]
    lines += ["[env.fakeh]", 'X_DATA_DIR = "~/.platform/accounts/x"']
    path = os.path.join(dirpath, "platform.toml")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    return path


def base_profile(**over):
    prof = {
        "name": "fakeh",
        "version": "1.0.0",
        "headless": "acp",
        "command": ["cafe-no-such-command"],
        "native_readonly": False,
        "question_channel": "acp_toolcall",
        "mcp": True,
        "resume": True,
        "plan_review": False,
        "capability_status": {
            "prompt": CONTRACT_TESTED,
            "forms": CONTRACT_TESTED,
            "readonly": "unverified",
            "edit": "unverified",
            "plan": "unverified",
            "resume": "unverified",
        },
        "readonly_compensation": {"supported": False, "status": "unverified"},
    }
    prof.update(over)
    return prof


def status_of(profile, capability):
    return dict(profile.get("capability_status") or {}).get(capability)


def with_status(profile, capability, value):
    out = dict(profile)
    out["capability_status"] = dict(profile.get("capability_status") or {})
    out["capability_status"][capability] = value
    return out


TMP = tempfile.mkdtemp(prefix="cafe-tier-spot-")
FAKE_PROFILES = os.path.join(TMP, "profiles")
os.makedirs(FAKE_PROFILES, exist_ok=True)
BINDING = load_binding(write_binding(TMP, {"writer": "fakeh"}))


def scenario(profile, needs=("prompt", "forms", "readonly"), allow_unverified=False):
    """写一份合成档案，跑 evaluate 与 preflight。返回 (report, events, raised)。"""
    path = os.path.join(FAKE_PROFILES, "fakeh.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(profile, handle, ensure_ascii=False)
    flow = FakeFlow({"writer": tuple(needs)})
    report = evaluate(flow, BINDING, profiles_dir=FAKE_PROFILES, allow_unverified=allow_unverified)
    rec = Recorder()
    raised = None
    try:
        preflight(
            flow,
            BINDING,
            profiles_dir=FAKE_PROFILES,
            allow_unverified=allow_unverified,
            events=rec,
            run_id="run_spot",
        )
    except PlatformError as exc:
        raised = exc
    return report, rec, raised


def ro_check(report):
    for item in report.checks:
        if item.name == "capability.writer.readonly":
            return item
    return None


# ------------------------------------------------------------------ A 两档判定

native = with_status(base_profile(native_readonly=True), "readonly", CONTRACT_TESTED)
rep, rec, raised = scenario(native)
item = ro_check(rep)
check(rep.ok is True, "A01 原生档应放行，实际 blocked=%r" % (rep.blocked,))
check(not rep.downgrades, "A01 原生档不应记降级，实际 %r" % (rep.downgrades,))
check(item is not None and item.level == LEVEL_INFO, "A01 原生档的 readonly 检查应是 info 级")
check(item is not None and "原生档" in item.detail, "A01 原生档的说明里应写明原生档")
check(raised is None, "A01 原生档不应抛异常")
check(rec.types() == ["preflight.completed"], "A01 原生档应落 preflight.completed，实际 %r" % (rec.types(),))

half1 = with_status(base_profile(native_readonly=True), "readonly", "unverified")
rep, rec, raised = scenario(half1)
check(rep.ok is False, "A02 native_readonly 真但状态未实测，不算原生档，应被拦")
check("readonly" in rep.blocked, "A02 blocked 里应有 readonly，实际 %r" % (rep.blocked,))

half2 = with_status(base_profile(native_readonly=False), "readonly", CONTRACT_TESTED)
rep, rec, raised = scenario(half2)
check(rep.ok is False, "A03 状态实测但 native_readonly 假，不算原生档，应被拦")

comp = with_status(base_profile(), "readonly", "unverified")
comp["readonly_compensation"] = {"supported": True, "status": "unverified"}
rep, rec, raised = scenario(comp)
item = ro_check(rep)
check(rep.ok is True, "A04 补偿档应放行，实际 blocked=%r" % (rep.blocked,))
check("readonly" in rep.downgrades, "A04 补偿档必须记降级，实际 %r" % (rep.downgrades,))
check(item is not None and item.level == LEVEL_WARNING, "A04 补偿档必须是 warning 级")
check(item is not None and "补偿" in item.detail and "模式锁缺失" in item.detail,
      "A04 补偿档说明必须写明靠补偿手段且模式锁缺失")
check(raised is None, "A04 补偿档不应抛异常")
check(rec.types() == ["preflight.downgraded"], "A04 补偿档应落 preflight.downgraded，实际 %r" % (rec.types(),))
check("preflight.completed" not in rec.types(), "A04 补偿档不许同时落 preflight.completed（不许静默降级）")

bool_comp = base_profile()
bool_comp["readonly_compensation"] = True
rep, _, _ = scenario(bool_comp)
check(rep.ok is True and "readonly" in rep.downgrades, "A05 布尔写法的补偿档应放行并记降级")

str_ok = base_profile()
str_ok["readonly_compensation"] = CONTRACT_TESTED
rep, _, _ = scenario(str_ok)
check(rep.ok is True and "readonly" in rep.downgrades, "A06 字符串 contract_tested 应算补偿档可用")

str_bad = base_profile()
str_bad["readonly_compensation"] = "unverified"
rep, _, _ = scenario(str_bad)
check(rep.ok is False, "A06 字符串 unverified 不算补偿档，应被拦")

dict_status = base_profile()
dict_status["readonly_compensation"] = {"status": CONTRACT_TESTED}
rep, _, _ = scenario(dict_status)
check(rep.ok is True and "readonly" in rep.downgrades, "A07 没写 supported 但 status 是 contract_tested 应算可用")

dict_false = base_profile()
dict_false["readonly_compensation"] = {"supported": False, "status": CONTRACT_TESTED}
rep, _, _ = scenario(dict_false)
check(rep.ok is False, "A08 显式 supported 为假必须压过 status，实际应被拦")

missing = base_profile()
del missing["readonly_compensation"]
rep, _, _ = scenario(missing)
check(rep.ok is False, "A09 没有 readonly_compensation 条目应按不支持处理")

weird = base_profile()
weird["readonly_compensation"] = ["yes"]
rep, _, _ = scenario(weird)
item = ro_check(rep)
check(rep.ok is False, "A10 不认识的写法应按不支持处理")
check(item is not None and "不认识" in item.detail, "A10 不认识的写法必须在说明里写明")

rep, rec, raised = scenario(base_profile())
check(rep.ok is False and "readonly" in rep.blocked, "A11 两档都不满足必须 blocked")
check(raised is not None and raised.category == ErrorCategory.PRECONDITION_FAILED,
      "A11 两档都不满足必须抛 PRECONDITION_FAILED")
check("preflight.blocked" in rec.types(), "A11 必须落 preflight.blocked，实际 %r" % (rec.types(),))

rep, rec, raised = scenario(base_profile(), allow_unverified=True)
item = ro_check(rep)
check(rep.ok is True and raised is None, "A12 allow_unverified 应放行")
check("readonly" in rep.downgrades, "A12 allow_unverified 放行必须记降级")
check(item is not None and item.level == LEVEL_WARNING, "A12 allow_unverified 放行必须是 warning 级")

rep, _, _ = scenario(base_profile(), needs=("prompt", "forms"))
check(rep.ok is True and not rep.downgrades, "A15 不声明 readonly 时不应受影响")
check(ro_check(rep) is None, "A15 不声明 readonly 时不该出现 readonly 检查项")

edit_ok = with_status(base_profile(), "edit", CONTRACT_TESTED)
rep, _, _ = scenario(edit_ok, needs=("prompt", "edit"))
check(rep.ok is True, "A16 edit 已实测时 edit 需求应放行，不受只读两档影响")

# A18 不许静默降级：对一组合成档案逐个核对不变量
matrix = []
for native_flag in (True, False):
    for st in (CONTRACT_TESTED, "unverified"):
        for comp_value in ({"supported": True}, {"supported": False}, True, False,
                           CONTRACT_TESTED, "unverified", None, ["x"]):
            prof = with_status(base_profile(native_readonly=native_flag), "readonly", st)
            if comp_value is None:
                prof.pop("readonly_compensation", None)
            else:
                prof["readonly_compensation"] = comp_value
            matrix.append(prof)
silent = 0
for prof in matrix:
    rep, _, _ = scenario(prof)
    item = ro_check(rep)
    if item is None or not item.ok:
        continue
    if item.level == LEVEL_INFO:
        continue
    if item.level == LEVEL_WARNING and "readonly" in rep.downgrades:
        continue
    silent += 1
check(silent == 0, "A18 出现静默降级：%d 个组合里 readonly 放行却既不是 info 也没记降级" % silent)

bad_native = 0
for prof in matrix:
    tier, _ = _readonly_tier(prof)
    if tier == READONLY_TIER_NATIVE and not prof.get("native_readonly"):
        bad_native += 1
check(bad_native == 0, "A19 native_readonly 为假时绝不能判成原生档")

from runner.preflight import _readonly_compensation  # noqa: E402

bad_comp = 0
for prof in matrix:
    tier, _ = _readonly_tier(prof)
    if tier == READONLY_TIER_COMPENSATION:
        ok, _note = _readonly_compensation(prof)
        if not ok:
            bad_comp += 1
check(bad_comp == 0, "A20 判成补偿档的档案必须真的写了补偿档支持")

# A17 每条检查四字段
rep, _, _ = scenario(comp)
payload = report_payload(rep)
shape_ok = all(
    set(entry.keys()) == {"name", "ok", "level", "detail"} for entry in payload["checks"]
)
check(shape_ok, "A17 report_payload 的每条检查必须正好四个字段")
check(payload["downgrades"] == list(rep.downgrades), "A17 载荷里的 downgrades 必须与报告一致")

# ------------------------------------------------------------------ B 出厂 kimi 档案

kimi_path = os.path.join(PROFILES, "kimi.json")
with open(kimi_path, "r", encoding="utf-8") as handle:
    kimi_text = handle.read()
kimi = json.loads(kimi_text)

check(isinstance(kimi, dict), "B01 kimi.json 必须是对象")
check(status_of(kimi, "readonly") == "unverified", "B02 出厂档案的 readonly 必须是 unverified（没有真实实测）")
comp_block = kimi.get("readonly_compensation")
check(isinstance(comp_block, dict), "B03 readonly_compensation 必须是对象")
if isinstance(comp_block, dict):
    check(comp_block.get("supported") is True,
          "B03 补偿档 supported 必须为 true（M4 自验第 2、3 步已在真实 Kimi 上实测）")
    check(comp_block.get("status") == CONTRACT_TESTED,
          "B03 补偿档 status 必须是 contract_tested")
    check(bool(comp_block.get("evidence")), "B03 补偿档必须带证据路径")
check(kimi.get("native_readonly") is False,
      "B03 原生只读必须仍是 false（不许把补偿档说成原生档）")

missing_paths = []
for key, paths in (kimi.get("capability_evidence") or {}).items():
    for rel in paths or []:
        if not os.path.isfile(os.path.join(ROOT, rel)):
            missing_paths.append("%s -> %s" % (key, rel))
for rel in (comp_block or {}).get("evidence") or []:
    if not os.path.isfile(os.path.join(ROOT, rel)):
        missing_paths.append("readonly_compensation -> %s" % rel)
check(not missing_paths, "B04 档案里指向的证据文件必须都真实存在，缺：%r" % (missing_paths,))

allowed = {CONTRACT_TESTED, "unverified"}
bad_values = [
    "%s=%r" % (key, value)
    for key, value in (kimi.get("capability_status") or {}).items()
    if value not in allowed
]
check(not bad_values, "B06 capability_status 只许 contract_tested 或 unverified，越界：%r" % (bad_values,))

no_evidence = [
    key
    for key, value in (kimi.get("capability_status") or {}).items()
    if value == CONTRACT_TESTED and not (kimi.get("capability_evidence") or {}).get(key)
]
check(not no_evidence, "B07 标成 contract_tested 的能力必须带证据路径，缺：%r" % (no_evidence,))

secret_hits = []
for pattern in (r"sk-[A-Za-z0-9]{8,}", r"Bearer\s+[A-Za-z0-9._-]{8,}", r"(?i)api[_-]?key\"?\s*[:=]\s*\"[^\"]{8,}\""):
    if re.search(pattern, kimi_text):
        secret_hits.append(pattern)
check(not secret_hits, "B08 档案里不得出现密钥样式的串，命中：%r" % (secret_hits,))

kimi_binding = load_binding(write_binding(TMP, {"writer": "kimi"}))
flow_ro = FakeFlow({"writer": ("prompt", "forms", "readonly")})
rep_k = evaluate(flow_ro, kimi_binding, profiles_dir=PROFILES)
check(rep_k.ok is True and "readonly" in rep_k.downgrades,
      "B09 出厂档案下声明 readonly 现在走补偿档放行并记降级")
warn_k = [c for c in rep_k.checks if getattr(c, "level", "") == "warning"]
detail_k = " ".join(getattr(c, "detail", "") for c in warn_k)
check("补偿档" in detail_k and "不是安全边界" in detail_k,
      "B09 补偿档的 warning 必须写明补偿方式与不是安全边界")

alt_profiles = os.path.join(TMP, "profiles-no-comp")
os.makedirs(alt_profiles, exist_ok=True)
alt_kimi = json.loads(kimi_text)
alt_kimi["readonly_compensation"]["supported"] = False
alt_kimi["readonly_compensation"]["status"] = "unverified"
with open(os.path.join(alt_profiles, "kimi.json"), "w", encoding="utf-8") as handle:
    json.dump(alt_kimi, handle, ensure_ascii=False)
rep_alt = evaluate(flow_ro, kimi_binding, profiles_dir=alt_profiles)
check(rep_alt.ok is False and "readonly" in rep_alt.blocked,
      "B09b 补偿档不支持时 readonly 必须仍被拦（规则没被放宽）")
rep_k2 = evaluate(flow_ro, kimi_binding, profiles_dir=PROFILES, allow_unverified=True)
check(rep_k2.ok is True and "readonly" in rep_k2.downgrades, "B10 显式放行时必须记降级")
rep_k3 = evaluate(FakeFlow({"writer": ("prompt", "forms")}), kimi_binding, profiles_dir=PROFILES)
check(rep_k3.ok is True and not rep_k3.downgrades, "B11 只声明 prompt 与 forms 时必须照旧放行（M3 行为不变）")

# ------------------------------------------------------------------ C 新示例包

findings = flowpkg.validate(PKG_NEW)
errors = [f for f in findings if getattr(f, "level", "") == "ERROR"]
check(not errors, "C01 新包十项校验必须无 ERROR，实际：%r" % ([str(f) for f in errors],))

manifest_path = os.path.join(PKG_NEW, "MANIFEST.sha256.json")
check(os.path.isfile(manifest_path), "C02 清单文件必须存在")
with open(manifest_path, "r", encoding="utf-8") as handle:
    manifest = json.load(handle)
check(manifest.get("workflow_hash") == flowpkg.workflow_hash(PKG_NEW),
      "C02 清单里的 workflow_hash 必须与现算一致")

flow = load_flow(PKG_NEW)
order = [node.id for node in flow.nodes]
check(order == ["n_plan", "n_review", "n_fix", "n_verify"], "C03 拓扑序必须是四个阶段，实际 %r" % (order,))

with open(os.path.join(PKG_NEW, "flow.json"), "r", encoding="utf-8") as handle:
    raw = json.load(handle)
nodes = {node["id"]: node for node in raw["nodes"]}
check(nodes["n_plan"]["role"] == "writer" and nodes["n_plan"]["mode"] == "plan", "C04 n_plan 必须是 writer + plan")
check(nodes["n_review"]["role"] == "reviewer" and nodes["n_review"]["mode"] == "readonly",
      "C04 n_review 必须是 reviewer + readonly")
check(nodes["n_review"].get("must_fix") is True, "C04 n_review 必须声明 must_fix")
check(nodes["n_fix"]["role"] == "fixer" and nodes["n_fix"]["mode"] == "edit", "C04 n_fix 必须是 fixer + edit")
check(nodes["n_fix"].get("responds_to") == ["n_review.review"], "C04 n_fix 必须 responds_to n_review.review")
check(nodes["n_verify"]["role"] == "verifier" and nodes["n_verify"]["mode"] == "readonly",
      "C04 n_verify 必须是 verifier + readonly")
check(nodes["n_verify"].get("verifies") == ["n_review.review", "n_fix.report"],
      "C04 n_verify 必须 verifies 评审与修复两份产物")
check((nodes["n_verify"].get("gate") or {}).get("kind") == "mustfix", "C04 n_verify 必须带 mustfix 门禁")

modes = sorted({node.get("mode") for node in raw["nodes"]})
check(set(modes) <= {"plan", "readonly", "edit"}, "C05 模式只许 plan/readonly/edit，实际 %r" % (modes,))

node_by_id = {node.id: node for node in flow.nodes}
check(node_by_id["n_review"].must_fix is True, "C06 解析后的 n_review.must_fix 必须为真")
check(isinstance(node_by_id["n_verify"].gate, dict), "C07 解析后的 n_verify.gate 必须是对象")

out_paths = {}
for node in raw["nodes"]:
    for port in node.get("outputs") or []:
        out_paths[node["id"]] = (port.get("path"), port.get("schema"))
check(out_paths.get("n_plan") == ("plan.md", None), "C08 n_plan 输出必须是 plan.md")
check(out_paths.get("n_review", ("", ""))[0] == "review.json", "C08 n_review 输出必须是 review.json")
check(out_paths.get("n_fix", ("", ""))[0] == "fix-report.json", "C08 n_fix 输出必须是 fix-report.json")
check(out_paths.get("n_verify", ("", ""))[0] == "verify-report.json", "C08 n_verify 输出必须是 verify-report.json")

missing_refs = []
for node in raw["nodes"]:
    schema = (out_paths.get(node["id"]) or (None, None))[1]
    if schema and not os.path.isfile(os.path.join(PKG_NEW, schema)):
        missing_refs.append(schema)
    system_file = (node.get("prompt") or {}).get("system_file")
    if system_file and not os.path.isfile(os.path.join(PKG_NEW, system_file)):
        missing_refs.append(system_file)
check(not missing_refs, "C08 包内引用的 schema 与提示词文件必须都存在，缺：%r" % (missing_refs,))

wiring = {node["id"]: [p.get("from") for p in (node.get("inputs") or [])] for node in raw["nodes"]}
check(wiring.get("n_review") == ["n_plan.plan"], "C09 n_review 的输入必须来自 n_plan.plan")
check(wiring.get("n_fix") == ["n_review.review"], "C09 n_fix 的输入必须来自 n_review.review")
check(wiring.get("n_verify") == ["n_review.review", "n_fix.report"], "C09 n_verify 的输入必须来自评审与修复")

tamper_src = os.path.join(PKG_NEW, "prompts", "writer.system.md")
before = hashlib.sha256(open(tamper_src, "rb").read()).hexdigest()
tamper_dir = os.path.join(TMP, "tampered")
shutil.copytree(PKG_NEW, tamper_dir)
with open(os.path.join(tamper_dir, "prompts", "writer.system.md"), "a", encoding="utf-8") as handle:
    handle.write("\n偷偷改一行\n")
tampered = flowpkg.validate(tamper_dir)
check(any(getattr(f, "level", "") == "ERROR" for f in tampered),
      "C10 改动包内文件后校验必须报错（清单对不上）")
after = hashlib.sha256(open(tamper_src, "rb").read()).hexdigest()
check(before == after, "C10 抽查不得改动原包")

with open(os.path.join(ROOT, "examples", "platform.toml"), "r", encoding="utf-8") as handle:
    toml_text = handle.read()
for role in ("writer", "reviewer", "fixer", "verifier"):
    block = re.search(r"\[bind\.%s\](.*?)(?=\n\[|\Z)" % role, toml_text, re.S)
    ok = block is not None and 'harness = "kimi"' in block.group(1)
    check(ok, "C11 platform.toml 必须把 %s 绑到 kimi" % role)
check(not re.search(r"sk-[A-Za-z0-9]{8,}", toml_text), "C11 platform.toml 里不得有密钥样式的串")

m3_findings = flowpkg.validate(PKG_M3)
check(not [f for f in m3_findings if getattr(f, "level", "") == "ERROR"],
      "C12 M3 的 plan-then-review 包必须仍然校验通过")

# ------------------------------------------------------------------ D 回归

for script in ("tests/test_m3_preflight.py", "tests/test_flowpkg.py"):
    proc = subprocess.run([sys.executable, os.path.join(ROOT, script)], cwd=ROOT,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    check(proc.returncode == 0, "D %s 必须仍全过，退出码 %d" % (script, proc.returncode))

# ------------------------------------------------------------------ 收尾

shutil.rmtree(TMP, ignore_errors=True)
print("共 %d 项，不过 %d 项" % (total, len(problems)))
for item in problems:
    print("  不过：%s" % item)
if problems:
    sys.exit(1)
print("独立抽查全过")
