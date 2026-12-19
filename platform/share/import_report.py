#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""导入体检报告（M8-T2）。

build_report(pkg_dir, *, profiles_dir, binding_path=None, events=None) -> dict
render_text(report) -> str

报告六块（M8 契约第 4 节）：validation / roles / providers / recommendations /
binding_diff / notes。三态（pass／compensated／rejected）直接复用
runner.preflight.evaluate 的判定，**不另造一套口径**。

规矩：
- 导入器一个字节都不许写对方的 platform.toml（硬约束 34）：只出 diff。
- 推荐 provider 只能从**四道闸全过**的档案里选；一个都没有就写「本机没有可用 provider」。
- 读不动的字段写进 notes，不许静默丢。
- 零依赖，只用标准库。
"""

from __future__ import annotations

import json
import os
import sys
import tomllib
from pathlib import Path
from types import SimpleNamespace

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

import flowpkg  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from providers.profiles import (  # noqa: E402
    load_provider_profile,
    missing_gates,
    provider_identity,
)
from runner import preflight as preflight_mod  # noqa: E402
from share.binding_diff import diff_binding  # noqa: E402

__all__ = ["build_report", "render_text"]

_NO_PROVIDER = "本机没有可用 provider"


# --------------------------------------------------------------------------
# 读包 / 读单文件
# --------------------------------------------------------------------------
def _load_flow_file(pkg_dir: Path, notes: list) -> tuple:
    """返回 (flow_doc 或 None, 来源描述)。读不动就写 notes。"""
    if pkg_dir.is_file():
        try:
            raw = tomllib.loads(pkg_dir.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "单文件 flow.platform.toml 读不了：%s" % exc,
                details={"path": str(pkg_dir), "error": str(exc)},
            ) from exc
        return _single_file_to_flow(raw, notes), "flow.platform.toml"

    flow_path = pkg_dir / flowpkg.FLOW_NAME
    if not flow_path.is_file():
        # 没有 flow.json：再看看是不是包目录里放了一份单文件
        alt = pkg_dir / "flow.platform.toml"
        if alt.is_file():
            return _load_flow_file(alt, notes)
        notes.append("包里找不到 %s，也没找到 flow.platform.toml" % flowpkg.FLOW_NAME)
        return None, None
    try:
        return flowpkg.load_json(str(flow_path)), "flow.json"
    except Exception as exc:  # noqa: BLE001 - 读不动就记 notes，不静默丢
        notes.append("flow.json 读不动：%s" % exc)
        return None, None


def _single_file_to_flow(raw, notes: list) -> dict:
    """把单文件 flow.platform.toml 尽量翻成 flow.json 的形状。

    读不动的字段写 notes，不静默丢。
    """
    flow = {"roles": {}, "nodes": [], "requires": {}}
    if not isinstance(raw, dict):
        notes.append("flow.platform.toml 顶层不是表，读不动")
        return flow
    handled = set()

    # 角色能力需求：支持 [roles.<name>] needs = [...] 或 roles = {name = [...]}
    roles_raw = raw.get("roles")
    if isinstance(roles_raw, dict):
        handled.add("roles")
        for role, spec in roles_raw.items():
            if isinstance(spec, dict):
                needs = spec.get("needs")
                if isinstance(needs, list):
                    flow["roles"][role] = [str(n) for n in needs if isinstance(n, str)]
                else:
                    flow["roles"][role] = []
                    notes.append("单文件里角色 %s 的 needs 读不动，按空需求处理" % role)
            elif isinstance(spec, list):
                flow["roles"][role] = [str(n) for n in spec if isinstance(n, str)]
            else:
                flow["roles"][role] = []
                notes.append("单文件里角色 %s 的写法读不动，按空需求处理" % role)

    # requires：resume 之类
    requires_raw = raw.get("requires")
    if isinstance(requires_raw, dict):
        handled.add("requires")
        flow["requires"] = dict(requires_raw)
    elif requires_raw is not None:
        notes.append("单文件里的 requires 读不动（只认表），已忽略")

    for key in ("identity", "workflow", "about", "format", "format_version"):
        if key in raw:
            handled.add(key)
    for key in ("stages", "nodes"):
        if key in raw:
            handled.add(key)
            notes.append(
                "单文件里的 %s 段平台导入报告暂不解析（只用于体检角色能力），已原样保留在源文件里" % key
            )

    unknown = [key for key in raw if key not in handled]
    if unknown:
        notes.append("单文件里这些字段读不动：%s" % "、".join(sorted(unknown)))
    return flow


# --------------------------------------------------------------------------
# 本机 provider 扫描
# --------------------------------------------------------------------------
def _harness_profiles(profiles_dir) -> list:
    """profiles_dir 下有哪些 harness 档案（不含 providers 子目录）。"""
    base = Path(profiles_dir).expanduser()
    if not base.is_dir():
        return []
    names = []
    for item in sorted(base.glob("*.json")):
        names.append(item.stem)
    return names


def scan_providers(profiles_dir) -> list:
    """扫本机每个 harness 下的 provider 及其四道闸状态。"""
    base = Path(profiles_dir).expanduser() / "providers"
    out = []
    if not base.is_dir():
        return out
    for harness_dir in sorted(base.iterdir()):
        if not harness_dir.is_dir():
            continue
        harness = harness_dir.name
        for item in sorted(harness_dir.glob("*.json")):
            provider = item.stem
            try:
                profile = load_provider_profile(harness, provider, profiles_dir)
            except PlatformError as exc:
                out.append({
                    "harness": harness,
                    "provider": provider,
                    "identity": None,
                    "missing_gates": list(("tool_calls", "streaming", "context_params", "min_e2e")),
                    "error": exc.message,
                })
                continue
            if profile is None:
                continue
            identity = provider_identity(profile)
            out.append({
                "harness": harness,
                "provider": provider,
                "identity": identity,
                "missing_gates": list(missing_gates(profile)),
            })
    return out


# --------------------------------------------------------------------------
# 推荐
# --------------------------------------------------------------------------
def _reference_identity(flow_doc, role):
    """从包里节点找回参考实现：节点里可能留着 model（导出不清 model）。"""
    nodes = (flow_doc or {}).get("nodes") or []
    for node in nodes:
        if not isinstance(node, dict):
            continue
        if node.get("role") == role:
            return {
                "harness": node.get("harness"),
                "provider": node.get("provider"),
                "model": node.get("model"),
            }
    return {"harness": None, "provider": None, "model": None}


def recommend_for_role(role, reference, passed_providers):
    """从已过闸的 provider 里挑最接近参考实现的一个。没有返回 None。"""
    if not passed_providers:
        return None, _NO_PROVIDER
    scored = []
    for item in passed_providers:
        identity = item.get("identity") or {}
        score = 0
        if reference.get("model") and identity.get("model") == reference.get("model"):
            score += 3
        if reference.get("harness") and item.get("harness") == reference.get("harness"):
            score += 2
        if reference.get("provider") and item.get("provider") == reference.get("provider"):
            score += 2
        scored.append((-score, item.get("harness") or "", item.get("provider") or "", item))
    scored.sort(key=lambda row: (row[0], row[1], row[2]))
    best = scored[0][3]
    identity = dict(best.get("identity") or {})
    recommended = {
        "harness": best.get("harness"),
        "provider": best.get("provider"),
        "model": identity.get("model") if identity.get("model") not in (None, "unknown") else None,
    }
    reason = "本机已过闸的 provider 里最接近参考实现（%s/%s，model=%s）" % (
        recommended["harness"], recommended["provider"], recommended["model"] or "默认",
    )
    return recommended, reason


# --------------------------------------------------------------------------
# 角色三态判定：复用 preflight.evaluate
# --------------------------------------------------------------------------
def _evaluate_roles(roles_needs, requires, profiles_dir, recommend_by_role, notes):
    """返回 {role: {"status", "detail", "compensation"}}。

    口径与 preflight.evaluate 一致；没有推荐 provider 时，逐个本机 harness 评估，
    取最好的三态（pass > compensated > rejected）——不能因为字典序选了某个
    harness 就误判整台机器。
    """
    harnesses = _harness_profiles(profiles_dir)
    if not harnesses:
        notes.append("本机能力档案目录里一份 harness 档案都没有：%s" % profiles_dir)

    def evaluate_one(role, harness, rec):
        flow_obj = SimpleNamespace(
            roles={role: {"needs": list(roles_needs[role])}},
            nodes=[],
            requires=dict(requires or {}),
        )
        binding_obj = SimpleNamespace(roles={role: SimpleNamespace(
            harness=harness, provider=(rec or {}).get("provider"),
            model=(rec or {}).get("model"))})
        report = preflight_mod.evaluate(
            flow_obj, binding_obj, profiles_dir=profiles_dir, allow_unverified=False)
        prefix = "capability.%s." % role
        role_checks = [c for c in report.checks
                       if c.name == prefix.rstrip(".") or c.name.startswith(prefix)]
        errors = [c for c in role_checks if c.level == "error" and not c.ok]
        warnings = [c for c in role_checks if c.level == "warning" and c.ok]
        for check in report.checks:
            if check.level != "error" or check.ok:
                continue
            if check.name.startswith("profile.%s." % harness) or check.name == "profile.%s" % harness or check.name == "role.%s" % role:
                errors.append(check)
            elif check.name == "gate.%s" % role:
                errors.append(check)
        if errors:
            return {"status": "rejected", "detail": "；".join(c.detail for c in errors)}
        if warnings:
            detail = "；".join(c.detail for c in warnings)
            return {"status": "compensated", "detail": detail, "compensation": detail}
        return {"status": "pass", "detail": "能力需求全部满足"}

    rank = {"pass": 2, "compensated": 1, "rejected": 0}
    out = {}
    for role in roles_needs:
        rec = recommend_by_role.get(role)
        if rec and rec.get("harness"):
            out[role] = evaluate_one(role, rec["harness"], rec)
            continue
        if not harnesses:
            out[role] = {"status": "rejected",
                         "detail": "本机没有任何能力档案可评估这个角色（%s）" % profiles_dir}
            continue
        best = None
        for harness in harnesses:
            info = evaluate_one(role, harness, None)
            if best is None or rank[info["status"]] > rank[best["status"]]:
                best = info
            if info["status"] == "pass":
                break
        out[role] = best
    return out


# --------------------------------------------------------------------------
# 入口
# --------------------------------------------------------------------------
def build_report(pkg_dir, *, profiles_dir, binding_path=None, events=None) -> dict:
    """对一份分享包（或单文件 flow.platform.toml）出导入体检报告。**不写盘。**"""
    pkg = Path(pkg_dir).expanduser()
    notes = []

    if not pkg.exists():
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "导入对象不存在：%s" % pkg,
            details={"pkg": str(pkg)},
        )

    # 1. 十项校验（只对包目录；单文件不走包校验）
    validation = {"ok": None, "findings": [], "source": None}
    if pkg.is_dir() and (pkg / flowpkg.FLOW_NAME).is_file():
        findings = flowpkg.validate(str(pkg))
        validation = {
            "ok": not any(getattr(f, "level", "") == "ERROR" for f in findings),
            "findings": [str(f) for f in findings],
            "source": "flowpkg.validate",
        }
    else:
        validation["source"] = "flow.platform.toml"
        notes.append("单文件 flow.platform.toml 不走包十项校验（只出能力体检）")

    flow_doc, flow_source = _load_flow_file(pkg, notes)

    # 2. 角色需求
    roles_needs = {}
    if isinstance(flow_doc, dict):
        raw_roles = flow_doc.get("roles")
        if isinstance(raw_roles, dict):
            for role, spec in raw_roles.items():
                if isinstance(spec, dict):
                    needs = [str(n) for n in (spec.get("needs") or []) if isinstance(n, str)]
                elif isinstance(spec, list):
                    needs = [str(n) for n in spec if isinstance(n, str)]
                else:
                    needs = []
                roles_needs[role] = needs
        requires = flow_doc.get("requires") if isinstance(flow_doc.get("requires"), dict) else {}
    else:
        requires = {}
    if isinstance(flow_doc, dict):
        flow_requires = flow_doc.get("requires")
        if isinstance(flow_requires, dict):
            for need_key in flow_requires:
                if need_key == "resume" and flow_requires.get("resume"):
                    notes.append("包声明了 requires.resume：不支持 resume 的 harness 会被判拒绝或要求改成一次性")

    # 3. providers 扫描与推荐
    providers = scan_providers(profiles_dir)
    passed = [item for item in providers if not item.get("missing_gates") and item.get("identity")]
    recommendations = {"by_role": {}, "note": None}
    recommend_by_role = {}
    roles_report = []
    for role in sorted(roles_needs):
        reference = _reference_identity(flow_doc, role)
        rec, reason = recommend_for_role(role, reference, passed)
        recommend_by_role[role] = rec
        recommendations["by_role"][role] = rec
        if rec is None and recommendations["note"] is None:
            recommendations["note"] = _NO_PROVIDER
        roles_report.append({
            "role": role,
            "needs": list(roles_needs[role]),
            "recommended": rec,
            "recommend_reason": reason,
        })
    if not recommendations["by_role"]:
        recommendations["note"] = "包里没有可体检的角色"

    # 4. 三态判定
    statuses = _evaluate_roles(roles_needs, requires, profiles_dir, recommend_by_role, notes)
    for entry in roles_report:
        info = statuses.get(entry["role"]) or {"status": "rejected", "detail": "判定不出"}
        entry["status"] = info["status"]
        entry["detail"] = info.get("detail", "")
        if info["status"] == "compensated":
            entry["compensation"] = info.get("compensation") or info.get("detail") or "补偿档"
        entry["recommended"] = recommend_by_role.get(entry["role"])

    # 5. 绑定 diff（只展示不落盘）
    if binding_path:
        rec_map = {
            role: rec for role, rec in recommend_by_role.items() if rec is not None
        }
        binding_diff = diff_binding(binding_path, rec_map) if rec_map else {
            "diff": None, "reason": _NO_PROVIDER,
        }
        if binding_diff.get("diff") is None:
            notes.append("binding_diff 没有内容：%s" % (binding_diff.get("reason") or "无需改动"))
    else:
        binding_diff = {"diff": None, "reason": "没有传 binding_path：只出 diff 需要本机绑定文件路径"}
        notes.append("没有传 binding_path，binding_diff 为空")

    rejected_roles = [e["role"] for e in roles_report if e.get("status") == "rejected"]
    compensated_roles = [e["role"] for e in roles_report if e.get("status") == "compensated"]
    workflow_id = None
    if isinstance(flow_doc, dict):
        identity = flow_doc.get("identity")
        if isinstance(identity, dict):
            workflow_id = identity.get("id")
        elif flow_source == "flow.platform.toml":
            workflow_id = flow_doc.get("id") or flow_doc.get("workflow_id")
    report = {
        "pkg": str(pkg),
        "source": flow_source,
        "workflow_id": workflow_id,
        "ok": validation.get("ok") is not False and not rejected_roles,
        "validation": validation,
        "roles": roles_report,
        "providers": [
            {
                "harness": item.get("harness"),
                "provider": item.get("provider"),
                "identity": item.get("identity"),
                "missing_gates": list(item.get("missing_gates") or []),
                "gates_ok": not item.get("missing_gates"),
            }
            for item in providers
        ],
        "recommendations": recommendations,
        "binding_diff": binding_diff,
        "notes": notes,
    }

    if events is not None and hasattr(events, "append"):
        events.append(
            "share.imported",
            payload={
                "pkg": str(pkg),
                "workflow_id": workflow_id,
                "ok": bool(report["ok"]),
                "rejected_roles": rejected_roles,
                "compensated_roles": compensated_roles,
            },
        )
    return report


def render_text(report) -> str:
    """给人看的文本版报告（纯文本，不用 emoji）。"""
    lines = []
    lines.append("导入体检报告：%s" % report.get("pkg"))
    lines.append("来源：%s" % (report.get("source") or "未知"))
    if report.get("workflow_id"):
        lines.append("工作流 id：%s" % report.get("workflow_id"))
    lines.append("总体：%s" % ("通过" if report.get("ok") else "未通过"))
    lines.append("")

    validation = report.get("validation") or {}
    lines.append("一、校验")
    if validation.get("source") == "flowpkg.validate":
        lines.append("  十项校验：%s" % ("通过" if validation.get("ok") else "未通过"))
        for finding in validation.get("findings") or []:
            lines.append("  - %s" % finding)
    else:
        lines.append("  %s" % (validation.get("source") or "未做包校验"))
    lines.append("")

    lines.append("二、角色能力")
    for entry in report.get("roles") or []:
        lines.append("  [%s] %s" % (entry.get("role"), entry.get("status")))
        lines.append("    需求：%s" % ("、".join(entry.get("needs") or []) or "（无）"))
        if entry.get("detail"):
            lines.append("    说明：%s" % entry["detail"])
        if entry.get("compensation"):
            lines.append("    补偿方式：%s" % entry["compensation"])
        rec = entry.get("recommended")
        if rec:
            lines.append("    推荐：%s / %s / %s" % (
                rec.get("harness"), rec.get("provider"), rec.get("model") or "默认"))
        else:
            lines.append("    推荐：%s" % (entry.get("recommend_reason") or _NO_PROVIDER))
    lines.append("")

    lines.append("三、本机 provider 与四道闸")
    providers = report.get("providers") or []
    if not providers:
        lines.append("  （没有扫到任何 provider 档案）")
    for item in providers:
        missing = item.get("missing_gates") or []
        state = "四道闸全过" if not missing else "缺：" + "、".join(missing)
        lines.append("  %s / %s：%s" % (item.get("harness"), item.get("provider"), state))
    lines.append("")

    lines.append("四、推荐")
    recs = (report.get("recommendations") or {}).get("by_role") or {}
    if not recs:
        lines.append("  %s" % _NO_PROVIDER)
    for role, rec in recs.items():
        if rec:
            lines.append("  %s -> %s / %s / %s" % (
                role, rec.get("harness"), rec.get("provider"), rec.get("model") or "默认"))
        else:
            lines.append("  %s -> %s" % (role, _NO_PROVIDER))
    if (report.get("recommendations") or {}).get("note"):
        lines.append("  说明：%s" % report["recommendations"]["note"])
    lines.append("")

    lines.append("五、绑定差异（只展示，不落盘）")
    bd = report.get("binding_diff") or {}
    if bd.get("diff"):
        lines.append(bd["diff"].rstrip())
    else:
        lines.append("  （无差异或未生成：%s）" % (bd.get("reason") or "无"))
    lines.append("")

    lines.append("六、备注")
    notes = report.get("notes") or []
    if not notes:
        lines.append("  （无）")
    for note in notes:
        lines.append("  - %s" % note)
    return "\n".join(lines)
