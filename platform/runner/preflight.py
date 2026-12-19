#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""体检（契约第 7 节）：把工作流的能力要求与本机能力档案逐条比对。

判定规则（契约第 7 节第 3 条）：

- prompt：headless 不是 none，且 capability_status.prompt 是 contract_tested。
- forms：question_channel 是 acp_form 或 acp_toolcall，或 mcp 为真，
  且 capability_status.forms 是 contract_tested。
- readonly：分两档（契约第 3 节第 17 条）。
  原生档：native_readonly 为真且 capability_status.readonly 是 contract_tested。
  补偿档：档案里 readonly_compensation 为真（模式锁锁不上，靠权限拒写加快照比对）；
  补偿档记 warning 级降级并落 preflight.downgraded。
  两档都达不到才 blocked。
- edit：capability_status.edit 是 contract_tested，否则 blocked。
- plan：plan_review 为真且 capability_status.plan 是 contract_tested，否则 blocked。
- requires.resume：resume 为真且 capability_status.resume 是 contract_tested。

只有 capability_status 为 contract_tested 才算支持。不满足默认 blocked（抛
PlatformError，PRECONDITION_FAILED）；显式 allow_unverified 才降级放行，
降级项记进 downgrades 并留痕（不静默）。

事件：契约要求落 preflight.completed / preflight.blocked / preflight.downgraded。
本模块的契约签名里没有事件中心，所以由调用方（工头）落事件；传 events 进来时
本模块自己落。载荷用 report_payload() 拼。

只用标准库，零依赖。
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from core.errors import ErrorCategory, PlatformError
from runner.binding import Binding
from providers.profiles import (
    has_provider_profile,
    load_provider_profile,
    missing_gates,
)

#: 契约里"算支持"的唯一状态值。
CONTRACT_TESTED = "contract_tested"

#: 只读能力的两档（契约第 3 节第 17 条）。
#: 原生档：模式锁生效（session/set_mode 被接受且生效）。
#: 补偿档：模式锁锁不上，靠权限拒写 + 阶段前后快照比对，必须记 warning 级降级。
READONLY_TIER_NATIVE = "native"
READONLY_TIER_COMPENSATION = "compensation"

LEVEL_ERROR = "error"
LEVEL_WARNING = "warning"
LEVEL_INFO = "info"

#: needs 项 -> 能力键（契约第 7 节第 3 条）。
#: TODO: 表以外的 needs 项平台尚未定义判定方式，先按"不满足"处理。
NEED_CAPABILITY = {
    "prompt": "prompt",
    "forms": "forms",
    "readonly": "readonly",
    "edit": "edit",
    "plan": "plan",
    "requires.resume": "resume",
    "resume": "resume",
}

_VERSION_RE = re.compile(r"(\d+(?:\.\d+)*)")


@dataclass(frozen=True)
class Check:
    """一条体检结论。level 取 error / warning / info；error 且 ok 为假即拦住。"""

    name: str
    ok: bool
    level: str
    detail: str


@dataclass(frozen=True)
class PreflightReport:
    """体检报告。

    ok：没有拦住项时为真。
    checks：逐条结论，每条都有 name、ok、level、detail。
    blocked：拦住项标识（needs 项名，或 role:角色 / profile:harness / version:harness）。
    downgrades：显式放行的降级项标识（needs 项名）。
    """

    ok: bool
    checks: tuple
    blocked: tuple
    downgrades: tuple
    #: 每个有 plan/readonly 阶段的角色的只读档位；元素是 dict。
    #: 这是能力档案判定的档位，不冒充运行时模式锁的实测结果。
    readonly_tiers: tuple = ()


# ------------------------------------------------------------------ 能力档案


def load_profile(harness, profiles_dir, provider=None) -> dict:
    """读能力档案。

    给了 provider 且 <profiles_dir>/providers/<harness>/<provider>.json 存在时读它；
    否则完全走原来的逻辑，读 profiles_dir/<harness>.json。

    文件不存在或解析失败抛 PlatformError（PRECONDITION_FAILED）。
    """
    if provider and has_provider_profile(harness, provider, profiles_dir):
        provider_profile = load_provider_profile(harness, provider, profiles_dir)
        if provider_profile is not None:
            return provider_profile
    path = Path(profiles_dir).expanduser() / ("%s.json" % harness)
    if not path.is_file():
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "能力档案不存在：%s" % path,
            details={"harness": harness, "path": str(path)},
        )
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "能力档案读不了：%s（%s）" % (path, exc),
            details={"harness": harness, "path": str(path), "error": str(exc)},
        ) from exc
    if not isinstance(data, dict):
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "能力档案必须是对象：%s" % path,
            details={"harness": harness, "path": str(path)},
        )
    return data


# ------------------------------------------------------------------ 版本比较


def _parse_version(text):
    """从一段文本里抠出版本号，返回整数元组；抠不出返回 None。"""
    match = _VERSION_RE.search(text or "")
    if match is None:
        return None
    return tuple(int(part) for part in match.group(1).split("."))


def _version_tuple(value):
    """把档案里的版本字段变成整数元组；认不出来返回 None。"""
    if value is None:
        return None
    if isinstance(value, (list, tuple)):
        parts = []
        for item in value:
            try:
                parts.append(int(item))
            except (TypeError, ValueError):
                return None
        return tuple(parts)
    return _parse_version(str(value))


def _version_lt(left, right):
    """left < right（短的一边补 0）。"""
    width = max(len(left), len(right))
    left = left + (0,) * (width - len(left))
    right = right + (0,) * (width - len(right))
    return left < right


def _cli_version(executable):
    """跑一次 <exe> --version。返回 (版本元组或 None, 出错说明或 None)。"""
    try:
        proc = subprocess.run(
            [executable, "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return None, "执行 %s --version 失败：%s" % (executable, exc)
    output = "%s %s" % (proc.stdout or "", proc.stderr or "")
    version = _parse_version(output)
    if version is None:
        return None, "%s --version 的输出里解析不出版本号" % executable
    return version, None


# ------------------------------------------------------------------ 判定


def _capability_result(profile, capability):
    """能力是否满足。返回 (满足与否, 失败原因列表)。

    只有 capability_status 为 contract_tested 才算支持。
    """
    status_map = profile.get("capability_status")
    if not isinstance(status_map, dict):
        status_map = {}
    reasons = []
    status = status_map.get(capability)
    if status != CONTRACT_TESTED:
        reasons.append(
            "capability_status.%s 是 %r，不是 %s" % (capability, status, CONTRACT_TESTED)
        )
    if capability == "prompt":
        headless = profile.get("headless")
        if not isinstance(headless, str) or not headless or headless == "none":
            reasons.append("headless 是 %r，没有无头入口" % (headless,))
    elif capability == "forms":
        question = profile.get("question_channel")
        if question not in ("acp_form", "acp_toolcall") and not profile.get("mcp"):
            reasons.append(
                "question_channel 是 %r 且 mcp 不为真，没有提问通道" % (question,)
            )
    elif capability == "readonly":
        # 只读走两档判定（_readonly_tier）。这里只认原生档：补偿档带降级，
        # 由 _check_readonly_need 单独处理，不算"能力满足"。
        tier, tier_reasons = _readonly_tier(profile)
        if tier != READONLY_TIER_NATIVE:
            reasons.extend(tier_reasons)
    elif capability == "plan":
        if not profile.get("plan_review"):
            reasons.append("plan_review 不为真，没有计划评审通道")
    elif capability == "resume":
        if not profile.get("resume"):
            reasons.append("resume 不为真")
    return (not reasons), reasons


def _readonly_compensation(profile):
    """能力档案里"只读补偿档"的结论。

    返回 (是否支持, 说明)。档案里 readonly_compensation 可以写成：

    - 布尔值：True 表示补偿档可用；
    - 字符串：只有 contract_tested 算支持（其余按不支持）；
    - 对象：{"supported": bool, "status": ..., "note": ...}，
      supported 为布尔值时按它算，否则按 status 是否为 contract_tested 算。

    没写这个条目一律按不支持（契约第 3 节第 18 条：没有证据就写 unverified）。
    """
    raw = profile.get("readonly_compensation")
    if raw is None:
        return False, "能力档案没有 readonly_compensation 条目"
    if isinstance(raw, bool):
        return raw, "readonly_compensation 写的是布尔值 %s" % (raw,)
    if isinstance(raw, str):
        return raw == CONTRACT_TESTED, "readonly_compensation 是 %r" % (raw,)
    if isinstance(raw, dict):
        supported = raw.get("supported")
        if not isinstance(supported, bool):
            supported = raw.get("status") == CONTRACT_TESTED
        note = raw.get("note") or raw.get("status") or ""
        return bool(supported), "readonly_compensation 记为%s%s" % (
            "支持" if supported else "不支持",
            ("（%s）" % note) if note else "",
        )
    return False, "readonly_compensation 的写法不认识：%r" % (raw,)


def _readonly_tier(profile):
    """只读能力分两档判定（契约第 3 节第 17 条）。

    返回 (档位, 原因列表)：
    - READONLY_TIER_NATIVE：原生档（模式锁生效）；
    - READONLY_TIER_COMPENSATION：补偿档（模式锁锁不上，靠权限拒写 + 快照比对）；
    - None：两档都达不到。

    补偿档必须记 warning 级降级并落 preflight.downgraded，不许静默放行。
    """
    status_map = profile.get("capability_status")
    if not isinstance(status_map, dict):
        status_map = {}
    status = status_map.get("readonly")
    if profile.get("native_readonly") and status == CONTRACT_TESTED:
        return READONLY_TIER_NATIVE, []

    reasons = []
    if status != CONTRACT_TESTED:
        reasons.append(
            "capability_status.readonly 是 %r，不是 %s" % (status, CONTRACT_TESTED)
        )
    if not profile.get("native_readonly"):
        reasons.append("native_readonly 不为真（模式锁原生档不可用）")
    compensation_ok, compensation_note = _readonly_compensation(profile)
    if compensation_ok:
        return READONLY_TIER_COMPENSATION, reasons
    reasons.append("readonly_compensation 不为真（%s）" % compensation_note)
    return None, reasons


def _role_needs(value):
    """角色的 needs 统一成字符串元组。

    兼容两种形状：直接给 needs 元组，或给 {"needs": [...]}。
    """
    if value is None:
        return ()
    if isinstance(value, dict):
        value = value.get("needs")
    if value is None:
        return ()
    if isinstance(value, str):
        return (value,)
    if isinstance(value, (list, tuple)):
        return tuple(item for item in value if isinstance(item, str))
    return ()


def _flow_requires_resume(flow) -> bool:
    """工作流级 requires.resume。

    TODO: 契约第 4 节的 Flow 定义里没有 requires 字段，这里做防御性读取，
    等主会话确认字段位置后收紧。
    """
    requires = getattr(flow, "requires", None)
    if isinstance(requires, dict):
        return bool(requires.get("resume"))
    return False


def _unique(items):
    out = []
    for item in items:
        if item not in out:
            out.append(item)
    return out


def _check_profile(add, blocked, rb, profile):
    """命令行与版本两项检查。"""
    harness = rb.harness
    command = profile.get("command")
    if (
        not isinstance(command, list)
        or not command
        or not all(isinstance(item, str) for item in command)
    ):
        add(
            "profile.%s.command" % harness,
            False,
            LEVEL_WARNING,
            "能力档案里的 command 不是字符串数组，跳过命令行检查",
        )
        command = []
    else:
        found = shutil.which(command[0])
        if found:
            add(
                "profile.%s.command" % harness,
                True,
                LEVEL_INFO,
                "命令 %s 在 PATH 里（%s）" % (command[0], found),
            )
        else:
            add(
                "profile.%s.command" % harness,
                False,
                LEVEL_WARNING,
                "命令 %s 不在 PATH 里，核对不了本机版本" % command[0],
            )

    min_version = profile.get("min_version")
    min_tuple = _version_tuple(min_version)
    local = None
    source = ""
    if command:
        executable = shutil.which(command[0])
        if executable:
            local, reason = _cli_version(executable)
            if local is not None:
                source = "%s --version" % command[0]
            else:
                add(
                    "profile.%s.version.parse" % harness,
                    False,
                    LEVEL_WARNING,
                    "%s；版本解析失败不拦" % reason,
                )
    if local is None:
        local = _version_tuple(profile.get("version"))
        if local is not None:
            source = "能力档案里的 version"

    if min_tuple is None:
        add(
            "profile.%s.version" % harness,
            True,
            LEVEL_INFO,
            "能力档案没写 min_version，跳过版本比对",
        )
        return
    if local is None:
        add(
            "profile.%s.version" % harness,
            False,
            LEVEL_WARNING,
            "解析不出本机版本，比不了 min_version %s（版本解析失败不拦）" % (min_version,),
        )
        return
    local_text = ".".join(str(part) for part in local)
    if _version_lt(local, min_tuple):
        add(
            "profile.%s.version" % harness,
            False,
            LEVEL_ERROR,
            "本机版本 %s 低于能力档案 min_version %s（来源：%s），请升级后重试"
            % (local_text, min_version, source),
        )
        blocked.append("version:%s" % harness)
        return
    add(
        "profile.%s.version" % harness,
        True,
        LEVEL_INFO,
        "本机版本 %s 不低于 min_version %s（来源：%s）" % (local_text, min_version, source),
    )


def _check_readonly_need(add, blocked, downgrades, role, need, profile, allow_unverified):
    """readonly 这一条 need 的判定：分原生档与补偿档（契约第 3 节第 17 条）。

    - 原生档：模式锁生效（native_readonly 且 capability_status.readonly 是 contract_tested），
      按 info 放行，不记降级；
    - 补偿档：档案里 readonly_compensation 为真（模式锁锁不上，靠权限拒写 + 快照比对），
      按 warning 放行，记进 downgrades，事件落 preflight.downgraded，
      载荷写明「只读靠补偿手段，模式锁缺失」；
    - 两档都达不到：默认 blocked；显式 allow_unverified 才降级放行。
    """
    name = "capability.%s.%s" % (role, need)
    tier, reasons = _readonly_tier(profile)
    if tier == READONLY_TIER_NATIVE:
        add(
            name,
            True,
            LEVEL_INFO,
            "角色 %s 的 need %s 满足（原生档：模式锁生效）" % (role, need),
        )
        return
    if tier == READONLY_TIER_COMPENSATION:
        add(
            name,
            True,
            LEVEL_WARNING,
            "角色 %s 的 need %s 走补偿档：只读靠补偿手段，模式锁缺失；"
            "权限拒写加阶段前后快照比对，只读等级仍是 audit-readonly，"
            "尽力阻止、事后检测，不是安全边界（原因：%s）"
            % (role, need, "；".join(reasons)),
        )
        downgrades.append(need)
        return
    detail = "角色 %s 的 need %s 不满足：%s" % (role, need, "；".join(reasons))
    if allow_unverified:
        add(
            name,
            True,
            LEVEL_WARNING,
            detail + "；allow_unverified 显式放行，记为降级",
        )
        downgrades.append(need)
        return
    add(name, False, LEVEL_ERROR, detail)
    blocked.append(need)


def _check_need(add, blocked, downgrades, role, need, profile, allow_unverified):
    """一条 need 的判定。"""
    name = "capability.%s.%s" % (role, need)
    capability = NEED_CAPABILITY.get(need)
    if capability == "readonly":
        # 只读分两档判定，单独走一条路（契约第 3 节第 17 条）。
        _check_readonly_need(add, blocked, downgrades, role, need, profile, allow_unverified)
        return
    if capability is None:
        satisfied = False
        reasons = [
            "needs 项 %r 没有对应的能力档案条目，平台判不了（TODO：平台尚未定义该 need 的判定方式）"
            % (need,)
        ]
    else:
        satisfied, reasons = _capability_result(profile, capability)
    if satisfied:
        add(
            name,
            True,
            LEVEL_INFO,
            "角色 %s 的 need %s 满足（能力 %s 已实测）" % (role, need, capability),
        )
        return
    detail = "角色 %s 的 need %s 不满足：%s" % (role, need, "；".join(reasons))
    if allow_unverified:
        add(
            name,
            True,
            LEVEL_WARNING,
            detail + "；allow_unverified 显式放行，记为降级",
        )
        downgrades.append(need)
        return
    add(name, False, LEVEL_ERROR, detail)
    blocked.append(need)


# ------------------------------------------------------------------ 体检


def evaluate(flow, binding: Binding, *, profiles_dir, allow_unverified=False) -> PreflightReport:
    """体检的判断部分，不抛异常。

    返回 PreflightReport：ok 为假表示有拦住项。
    """
    checks = []
    blocked = []
    downgrades = []
    readonly_tiers = []

    def add(name, ok, level, detail):
        checks.append(Check(name=name, ok=bool(ok), level=level, detail=detail))

    roles = getattr(flow, "roles", None)
    if not isinstance(roles, dict):
        add("flow.roles", False, LEVEL_ERROR, "工作流的 roles 不是表")
        roles = {}
    if not roles:
        add("flow.roles", False, LEVEL_ERROR, "工作流没有定义任何角色")
        blocked.append("flow.roles")
    else:
        add(
            "flow.roles",
            True,
            LEVEL_INFO,
            "工作流定义 %d 个角色：%s" % (len(roles), "、".join(sorted(roles))),
        )

    # 只读档位按实际阶段 mode 上报，不能只在角色显式写了 needs.readonly
    # 时才出现。它描述能力档案的判定；运行时是否真锁上仍看 readonly.mode_lock。
    readonly_modes = {}
    for node in getattr(flow, "nodes", None) or []:
        role = getattr(node, "role", None)
        mode = str(getattr(node, "mode", None) or "").strip().lower()
        if role and mode in ("plan", "readonly"):
            readonly_modes.setdefault(role, set()).add(mode)

    flow_needs_resume = _flow_requires_resume(flow)
    bound_roles = getattr(binding, "roles", None) or {}

    for role in sorted(roles):
        needs = list(_role_needs(roles[role]))
        if flow_needs_resume and "requires.resume" not in needs:
            needs.append("requires.resume")
        rb = bound_roles.get(role)
        if rb is None:
            add(
                "role.%s" % role,
                False,
                LEVEL_ERROR,
                "本机绑定里没有角色 %s" % role,
            )
            blocked.append("role:%s" % role)
            continue
        add(
            "role.%s" % role,
            True,
            LEVEL_INFO,
            "角色 %s 绑定 harness %s（provider %s，model %s）"
            % (role, rb.harness, rb.provider or "默认", rb.model or "默认"),
        )
        provider_profile_used = bool(rb.provider) and has_provider_profile(
            rb.harness, rb.provider, profiles_dir
        )
        try:
            profile = load_profile(rb.harness, profiles_dir, provider=rb.provider)
        except PlatformError as exc:
            add(
                "profile.%s" % rb.harness,
                False,
                LEVEL_ERROR,
                "角色 %s 绑定的 harness %s 没有可用的能力档案：%s"
                % (role, rb.harness, exc.message),
            )
            blocked.append("profile:%s" % rb.harness)
            if role in readonly_modes:
                readonly_tiers.append({
                    "role": role,
                    "modes": sorted(readonly_modes[role]),
                    "tier": "unknown",
                    "level": "audit-readonly",
                    "limitation": "尽力阻止、事后检测；不是安全边界",
                    "source": "capability_profile",
                    "reasons": [exc.message],
                })
            continue
        _check_profile(add, blocked, rb, profile)
        if role in readonly_modes:
            tier, tier_reasons = _readonly_tier(profile)
            readonly_tiers.append({
                "role": role,
                "modes": sorted(readonly_modes[role]),
                "tier": tier or "unavailable",
                "level": "audit-readonly",
                "limitation": "尽力阻止、事后检测；不是安全边界",
                "source": "capability_profile",
                "reasons": list(tier_reasons),
            })
        if provider_profile_used:
            # 四道闸（M7 契约第 4 节）：用的是 provider 档案才查。
            # 缺项一律 error，不许 allow_unverified 放行（硬约束 30）。
            missing = missing_gates(profile)
            if missing:
                add(
                    "gate.%s" % role,
                    False,
                    LEVEL_ERROR,
                    "角色 %s 绑定的 provider %s/%s 缺这几道闸：%s"
                    % (role, rb.harness, rb.provider, "、".join(missing)),
                )
                for gate in missing:
                    blocked.append("gate:%s:%s" % (role, gate))
        for need in needs:
            _check_need(add, blocked, downgrades, role, need, profile, allow_unverified)

    return PreflightReport(
        ok=not blocked,
        checks=tuple(checks),
        blocked=tuple(_unique(blocked)),
        downgrades=tuple(_unique(downgrades)),
        readonly_tiers=tuple(readonly_tiers),
    )


def report_payload(report) -> dict:
    """体检结果的载荷，给事件用。"""
    return {
        "ok": bool(report.ok),
        "checks": [
            {
                "name": check.name,
                "ok": bool(check.ok),
                "level": check.level,
                "detail": check.detail,
            }
            for check in report.checks
        ],
        "blocked": list(report.blocked),
        "downgrades": list(report.downgrades),
        "readonly_tiers": [dict(item) for item in getattr(report, "readonly_tiers", ())],
    }


def preflight(
    flow,
    binding: Binding,
    *,
    profiles_dir,
    allow_unverified=False,
    events=None,
    run_id=None,
) -> PreflightReport:
    """体检。

    有拦住项就抛 PlatformError（PRECONDITION_FAILED），拦住原因放进 details。
    显式 allow_unverified 时未实测的能力降级放行，降级项记进 downgrades（留痕）。

    events 给了事件中心就落 preflight.completed / preflight.blocked /
    preflight.downgraded；不传就由调用方落。
    """
    report = evaluate(
        flow, binding, profiles_dir=profiles_dir, allow_unverified=allow_unverified
    )
    payload = report_payload(report)
    if not report.ok:
        if events is not None:
            events.append("preflight.blocked", run_id=run_id, payload=payload)
        details = [
            check.detail for check in report.checks
            if check.level == LEVEL_ERROR and not check.ok
        ]
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "体检未通过：%s" % "；".join(details),
            details={
                "blocked": list(report.blocked),
                "downgrades": list(report.downgrades),
                "checks": payload["checks"],
                "allow_unverified": bool(allow_unverified),
            },
        )
    if events is not None:
        if report.downgrades:
            events.append("preflight.downgraded", run_id=run_id, payload=payload)
        else:
            events.append("preflight.completed", run_id=run_id, payload=payload)
    return report
