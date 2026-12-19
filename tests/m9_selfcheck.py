#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 自验（契约六步）。运行：python3 tests/m9_selfcheck.py [--clean]

数据写 tests/probes/logs/m9/data/（只有 --clean 才清空）；报告写
tests/probes/logs/m9/selfcheck.json。不碰 m2..m8 的证据目录。
跑不了的真实 harness 步骤如实写「未验证」+ 原因，步骤算失败、自验非零退出。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

LOG_ROOT = ROOT / "tests" / "probes" / "logs" / "m9"
REPORT_PATH = LOG_ROOT / "selfcheck.json"
DATA_ROOT = LOG_ROOT / "data"

SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]{8,}"),
    re.compile(r"(?i)api_key\s*[=:]\s*[\"']?[A-Za-z0-9_\-]{8,}"),
)


def sha256(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fresh(step):
    d = DATA_ROOT / step
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def step1_zcode():
    """ZCode：用有额度的 GLM-5.3-Flash 真跑一轮（切模型 → 提示 → 提交产物）。"""
    evidence = LOG_ROOT / "zcode-model-round.json"
    before = sha256(evidence) if evidence.is_file() else None
    script = ROOT / "tests" / "probes" / "m9_zcode_model_round.py"
    proc = subprocess.run([sys.executable, str(script)], cwd=str(ROOT),
                          capture_output=True, text=True, timeout=280)
    details = {"returncode": proc.returncode,
               "stdout_tail": proc.stdout[-500:], "stderr_tail": proc.stderr[-300:],
               "evidence_changed": (sha256(evidence) != before) if evidence.is_file() else False}
    if not evidence.is_file():
        details["verdict"] = "未验证：没有证据文件"
        return False, details
    doc = json.loads(evidence.read_text(encoding="utf-8"))
    states = doc.get("turn_states") or []
    completed = any(isinstance(s, str) and s.startswith("completed") for s in states)
    artifact = doc.get("artifact") or {}
    details.update({
        "harness": doc.get("harness"),
        "model_target": doc.get("target_model") or doc.get("model_target"),
        "switch_applied": doc.get("switch_applied"),
        "turn_completed": completed,
        "artifact_sha256": artifact.get("sha256"),
        "artifact_bytes": artifact.get("bytes"),
        "mcp_tools_call": (doc.get("mcp_log") or {}).get("tools_call_count"),
    })
    ok = (proc.returncode == 0 and completed and doc.get("switch_applied") is True
          and bool(artifact.get("sha256")) and details["mcp_tools_call"] == 1)
    details["verdict"] = "实测通过" if ok else "实测未通过"
    return ok, details


def _expected_probe_sha():
    """探针输入的 sha256 集合：原样正文，或去掉末尾换行后的正文。

    模型提交时可能省掉末尾换行（2026-12-14 实测 Qoder 两次分别交了 57 与 56 字节），
    两种都算原文提交成功；正文内容仍按完整文本比对，不是只看长度。
    """
    import hashlib
    from providers.probe import PROBE_INPUT_TEXT
    return {
        hashlib.sha256(PROBE_INPUT_TEXT.encode("utf-8")).hexdigest(),
        hashlib.sha256(PROBE_INPUT_TEXT.rstrip("\n").encode("utf-8")).hexdigest(),
    }


def _run_acp_probe(harness, env=None, timeout=300):
    script = ROOT / "tests" / "probes" / "m9_acp_round.py"
    run_env = dict(os.environ)
    run_env.update(env or {})
    proc = subprocess.run([sys.executable, str(script), harness], cwd=str(ROOT),
                          capture_output=True, text=True, timeout=timeout, env=run_env)
    path = LOG_ROOT / ("%s-round.json" % harness)
    doc = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return proc, doc


def step2_qoder():
    """Qoder CN：AcpSession 真实一轮（权限裁决 + 产物提交 + 未登录提示）。"""
    proc, doc = _run_acp_probe("qoder")
    if proc.returncode != 0 or not doc:
        return False, {"returncode": proc.returncode, "stderr_tail": proc.stderr[-300:],
                       "verdict": "实测未通过：探针没跑完"}
    turn = doc.get("turn") or {}
    artifact = doc.get("artifact") or {}
    mcp = doc.get("mcp_log") or {}
    perms = [p for p in (doc.get("permissions") or []) if isinstance(p, dict)]
    resolved = [p.get("payload") or {} for p in perms if p.get("type") == "permission.resolved"]
    denied = [r for r in resolved if r.get("outcome") == "cancelled"]
    allowed = [r for r in resolved if r.get("outcome") == "selected"]
    hint = doc.get("unauthenticated_hint") or {}
    expected_sha = _expected_probe_sha()
    checks = {
        "turn_completed": turn.get("status") == "completed",
        "artifact_sha_matches": artifact.get("exists") is True
                                and artifact.get("sha256") in expected_sha,
        "mcp_tools_call_one": mcp.get("tools_call_count") == 1,
        "permission_resolved": bool(resolved),
        "permission_allowed_submit": any(
            (r.get("tool_call") or {}).get("title") == "Allow MCP tool cafe-submit/submit_artifact?"
            for r in allowed),
        "unauthenticated_hint": hint.get("raised") is True
                                and hint.get("next_step") == "qoderclicn login",
    }
    ok = all(checks.values())
    details = {
        "binary": doc.get("binary"), "turn_status": turn.get("status"),
        "stop_reason": turn.get("stop_reason"),
        "artifact_sha256": artifact.get("sha256"), "artifact_bytes": artifact.get("bytes"),
        "mcp_tools_call": mcp.get("tools_call_count"),
        "permission_resolved": len(resolved),
        "permission_outcomes": [r.get("outcome") for r in resolved],
        "allowed_titles": [(r.get("tool_call") or {}).get("title") for r in allowed],
        "denied_requests": len(denied),
        "note": "权限请求是否出现「被拒」取决于模型这一轮要不要调命令类工具，"
                 "所以只硬性要求出现裁决且提交工具被 policy 放行；本轮被拒请求数见 denied_requests。",
        "unauthenticated_hint": hint, "checks": checks,
        "verdict": "实测通过" if ok else "实测未通过",
        "evidence": "tests/probes/logs/m9/qoder-round.json",
    }
    return ok, details


def step3_mcode():
    """MCode：ACP 真实一轮 + permissionMode 由驱动显式下发（session/set_config_option）。"""
    model = (os.environ.get("M9_MCODE_MODEL") or "custom_provider:deepseek/deepseek-flash").strip()
    proc, doc = _run_acp_probe("mcode", env={"M9_MCODE_MODEL": model})
    if proc.returncode != 0 or not doc:
        return False, {"returncode": proc.returncode, "stderr_tail": proc.stderr[-300:],
                       "verdict": "实测未通过：探针没跑完"}
    turn = doc.get("turn") or {}
    artifact = doc.get("artifact") or {}
    mcp = doc.get("mcp_log") or {}
    expected_sha = _expected_probe_sha()
    checks = {
        "turn_completed": turn.get("status") == "completed",
        "artifact_sha_matches": artifact.get("exists") is True
                                and artifact.get("sha256") in expected_sha,
        "mcp_tools_call_one": mcp.get("tools_call_count") == 1,
        "initial_permission_was_bypass": doc.get("permission_mode_initial") == "bypassPermissions",
        "driver_set_permission_default": doc.get("permission_mode_after_start") == "default",
    }
    unverified_parts = [
        "问卷表单（elicitation/create）真实触发未验证：acp.py 目前不接管这个方法（固定回 -32601），本轮也未触发",
        "mcode exec 一次性只读阶段真实跑未验证：exec 只读+快照比对门禁只有单元测试",
    ]
    ok = all(checks.values())
    details = {
        "binary": doc.get("binary"), "model": model,
        "turn_status": turn.get("status"), "stop_reason": turn.get("stop_reason"),
        "artifact_sha256": artifact.get("sha256"), "artifact_bytes": artifact.get("bytes"),
        "mcp_tools_call": mcp.get("tools_call_count"),
        "permission_mode_initial": doc.get("permission_mode_initial"),
        "permission_mode_after_start": doc.get("permission_mode_after_start"),
        "checks": checks, "unverified_parts": unverified_parts,
        "verdict": ("实测通过：ACP 一轮＋permissionMode 生效（部分项未验证，见 unverified_parts）"
                    if ok else "实测未通过"),
        "evidence": "tests/probes/logs/m9/mcode-round.json",
    }
    return ok, details


def step4_dsh():
    from core.secrets import resolve_secret
    secret_value, secret_source = resolve_secret("DEEPSEEK_API_KEY")
    key_set = bool(secret_value)
    details = {"key_present": key_set, "key_source": secret_source}
    # 头一半：未设密钥时必须明确报错并点名 DEEPSEEK_API_KEY（不依赖密钥）
    keyless_error = None
    try:
        from host.dsh import DshSession
        env = {k: v for k, v in os.environ.items() if k != "DEEPSEEK_API_KEY"}
        session = DshSession(
            harness="dsh", argv=["dsh"], cwd=str(ROOT), env=env, events=None,
            run_id="m9-selfcheck-dsh-keyless", stage_id=None, attempt_id="att_m9_dsh_keyless",
            agent_id=None, mcp_servers=[], mode="readonly", timeouts={"prompt": 5.0},
        )
        try:
            session.start()
            keyless_error = {"raised": False}
        finally:
            try:
                session.close()
            except Exception:
                pass
    except Exception as exc:  # noqa: BLE001
        keyless_error = {"raised": True, "type": type(exc).__name__,
                         "message": str(exc)[:240]}
    details["keyless_explicit_error"] = keyless_error
    if key_set:
        script = ROOT / "tests" / "probes" / "m9_dsh_round.py"
        run_env = dict(os.environ)
        run_env["DEEPSEEK_API_KEY"] = str(os.environ.get("DEEPSEEK_API_KEY") or "").strip()
        proc = subprocess.run([sys.executable, str(script)], cwd=str(ROOT),
                              capture_output=True, text=True, timeout=240, env=run_env)
        evidence = LOG_ROOT / "dsh-round.json"
        doc = json.loads(evidence.read_text(encoding="utf-8")) if evidence.is_file() else {}
        turn = doc.get("turn") or {}
        artifact = doc.get("artifact") or {}
        mcp = doc.get("mcp_log") or {}
        expected_sha = _expected_probe_sha()
        checks = {
            "turn_completed": turn.get("status") == "completed",
            "artifact_sha_matches": artifact.get("exists") is True
                                    and artifact.get("sha256") in expected_sha,
            "mcp_tools_call_one": mcp.get("tools_call_count") == 1,
            "keyless_explicit_error": bool(keyless_error and keyless_error.get("raised")),
        }
        ok = proc.returncode == 0 and all(checks.values())
        details.update({
            "returncode": proc.returncode, "turn_status": turn.get("status"),
            "artifact_sha256": artifact.get("sha256"),
            "artifact_bytes": artifact.get("bytes"),
            "mcp_tools_call": mcp.get("tools_call_count"),
            "checks": checks,
            "evidence": "tests/probes/logs/m9/dsh-round.json",
            "verdict": "实测通过（headless 只读一轮 ＋ --patch MCP 提交）" if ok else "实测未通过",
        })
        return ok, details
    evidence = LOG_ROOT / "dsh-real-smoke.json"
    historic_ok = None
    if evidence.is_file():
        try:
            historic_ok = json.loads(evidence.read_text(encoding="utf-8")).get("ok")
        except ValueError:
            historic_ok = None
    details.update({
        "historic_evidence_ok": historic_ok,
        "verdict": "未验证：环境变量、专用密钥文件与 MiniMax Code 配置里都没有 DEEPSEEK_API_KEY；"
                   "未设密钥时的明确报错已验；历史真实一轮证据 ok=%r" % (historic_ok,),
    })
    return False, details


def step5_matrix():
    """矩阵每项有证据路径；未验证能力不能静默放行。"""
    from types import SimpleNamespace
    from runner import preflight as preflight_mod
    matrix = ROOT / "reference" / "notes" / "M9-能力矩阵.md"
    text = matrix.read_text(encoding="utf-8")
    paths = re.findall(r"(tests/probes/logs/[A-Za-z0-9_./\-]+)", text)
    missing = [p for p in paths if not (ROOT / p).is_file()]
    bad_values = []
    for line in text.splitlines():
        if not line.strip().startswith("|") or "---" in line:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells and cells[0] in ("能力",):
            continue
        for cell in cells[1:]:
            if not (cell.startswith("实测通过") or cell.startswith("实测不通过")
                    or cell.startswith("未验证")):
                bad_values.append(cell)
    # qoder 的 prompt 现在是 contract_tested（2026-12-14 真实一轮）；用仍未验证的 edit 测「不许静默放行」
    flow = SimpleNamespace(roles={"writer": {"needs": ["edit"]}}, nodes=[], requires={})
    binding = SimpleNamespace(roles={"writer": SimpleNamespace(
        harness="qoder", provider=None, model=None)})
    rep = preflight_mod.evaluate(flow, binding, profiles_dir=str(PLATFORM_DIR / "profiles"))
    blocked = rep.ok is False and bool(rep.blocked or rep.downgrades)
    details = {"evidence_paths": len(paths), "missing_paths": missing,
               "bad_values": bad_values[:5], "unverified_not_silently_allowed": blocked}
    ok = not missing and not bad_values and blocked
    details["verdict"] = "实测通过" if ok else "实测未通过"
    return ok, details


def step6_regression():
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        [sys.executable, "-c",
         "import glob, subprocess, sys; "
         "files=sorted(glob.glob('tests/test_*.py')); "
         "bad=[]; "
         "for f in files: \\n"
         "  r=subprocess.run([sys.executable,f],capture_output=True,text=True);\\n"
         "  bad.append(f) if r.returncode!=0 else None\\n",
         ],
        cwd=str(ROOT), capture_output=True, text=True, env=env, timeout=20)
    # 上面内联太绕：直接循环（在本进程里跑子进程更稳）
    files = sorted(glob.glob(str(ROOT / "tests" / "test_*.py")))
    failed = []
    for f in files:
        r = subprocess.run([sys.executable, f], cwd=str(ROOT), capture_output=True,
                           text=True, env=env, timeout=240)
        if r.returncode != 0:
            failed.append(os.path.basename(f))
    details = {"test_files": len(files), "failed": failed,
               "verdict": "实测通过" if not failed else "实测未通过"}
    return (not failed), details


import glob  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description="M9 自验（六步）")
    parser.add_argument("--clean", action="store_true")
    args = parser.parse_args(argv)
    if args.clean and DATA_ROOT.exists():
        shutil.rmtree(DATA_ROOT)
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    LOG_ROOT.mkdir(parents=True, exist_ok=True)

    steps = [
        (1, "ZCode：真实一轮（GLM-5.3-Flash）", step1_zcode),
        (2, "Qoder CN 真实一轮（权限裁决＋提交＋未登录提示）", step2_qoder),
        (3, "MCode 真实一轮（permissionMode 显式下发）", step3_mcode),
        (4, "DSH headless 一轮＋--patch MCP 提交", step4_dsh),
        (5, "矩阵与降级：未验证不许静默放行", step5_matrix),
        (6, "回归：全部 tests/test_*.py 全过", step6_regression),
    ]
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
        "milestone": "M9",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "ok": all(r["ok"] for r in results),
        "steps": results,
        "needs_from_user": [
            "Qoder CN：真实一轮已接进自验（tests/probes/m9_acp_round.py qoder）。",
            "MCode：真实一轮已接进自验（model 默认取环境 M9_MCODE_MODEL 或 "
            "custom_provider:deepseek/deepseek-flash；MiniMax 官方 Token Plan 额度 429）。"
            "问卷表单 elicitation 与 mcode exec 真实跑仍未验证。",
            "DSH：真实一轮（headless 只读 ＋ --patch MCP 提交）已接进自验 "
            "tests/probes/m9_dsh_round.py；密钥由 core.secrets 解析（进程环境 → 专用密钥文件 "
            "~/.config/model-cafe/secrets.env → MiniMax Code 配置 custom_provider.deepseek.options.apiKey）。",
        ],
        "data_root": str(DATA_ROOT),
    }
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str) + "\n",
                           encoding="utf-8")
    for r in results:
        print("[step %d] %s: %s" % (r["step"], r["name"], "OK" if r["ok"] else "FAIL"))
        if not r["ok"]:
            print("    " + json.dumps(r["details"], ensure_ascii=False, default=str)[:300])
    print("报告：%s" % REPORT_PATH)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
