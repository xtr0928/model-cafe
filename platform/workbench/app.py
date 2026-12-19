#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Workbench 业务层：工作流编辑/运行/分享/迁移 + 跨 harness 协作投影。

原则：
- 不直接 speak 任何厂商协议；执行仍走 runner.py，命令仍走 ControlPlane。
- 页面看到的一切都来自 platform.db / runs 目录 / 工作流包，不把 UI 内存当事实源。
- 写操作统一经过命令/审批；Workbench 自己只做工作流编辑、导入导出、构建演示绑定。
- 只使用 Python 3.13 标准库，零第三方依赖。
"""

from __future__ import annotations

import base64
import copy
import ipaddress
import json
import os
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

import sys

_PLATFORM_DIR = Path(__file__).resolve().parent.parent
if str(_PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(_PLATFORM_DIR))

import flowpkg  # noqa: E402
import gitops  # noqa: E402
from assistant.propose import load_assistant_config, propose_platform_command  # noqa: E402
from assistant.queries import QueryTools  # noqa: E402
from control.commands import CommandStore  # noqa: E402
from control.revision import RevisionReader  # noqa: E402
from control.service import ControlPlane  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore, redact  # noqa: E402
from core.ids import new_id  # noqa: E402
from providers.profiles import (  # noqa: E402
    list_providers as list_provider_profiles,
    load_provider_profile,
    missing_gates,
    provider_identity,
)
from providers.switch import plan_switch  # noqa: E402
from providers import usage as usage_mod  # noqa: E402
from runner.artifacts import ArtifactStore  # noqa: E402
from runner.binding import load_binding  # noqa: E402
from runner.state import StateStore  # noqa: E402
from share.binding_diff import rewrite_binding_text  # noqa: E402
from share.export import export_package  # noqa: E402
from share.import_report import build_report  # noqa: E402
from share.trial import trial as trial_package  # noqa: E402

__all__ = ["WorkbenchApp", "DEFAULT_HOST", "DEFAULT_PORT", "PRODUCT_NAME", "SAFE_ID_RE"]

DEFAULT_HOST = "127.0.0.1"
PRODUCT_NAME = "Model Cafe · Workbench"


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """禁止自动跟随 HTTP 重定向，防止探测请求被引到意外主机/内网地址。"""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


_NO_REDIRECT_OPENER = urllib.request.build_opener(_NoRedirectHandler())


def _assert_url_network_policy(url: str) -> None:
    """探测 URL 的本地网络边界：拒绝 link-local / unspecified / multicast 目标。"""
    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname
    if not host:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "探测 URL 缺少主机名",
            details={"url": url[:200]},
        )
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "探测 URL 主机无法解析：%s" % host,
            details={"host": host, "reason": str(exc)[:200]},
        ) from exc
    for info in infos:
        addr = info[4][0]
        try:
            ip = ipaddress.ip_address(addr)
        except ValueError:
            continue
        if ip.is_link_local or ip.is_unspecified or ip.is_multicast:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "探测目标地址属于受限网段（link-local/unspecified/multicast），已拒绝",
                details={"host": host, "address": addr},
            )
# Workbench 默认端口 61903（61900 是旧版协作室，61901 是控制面薄壳）。
DEFAULT_PORT = 61903

SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
VAR_RE = re.compile(r"\{\{\s*([A-Za-z0-9_.\-]+)\s*\}\}")
RESERVED_PACKAGE_FILES = ("flow.json", "meta.json", "MANIFEST.sha256.json")

# 演示 profile：明确标注是内置离线演练器，不冒充真实 harness。
_DEMO_PROFILE = {
    "name": "demo",
    "version": "workbench-builtin-1",
    "headless": "acp",
    "command": ["python3", "-c", "pass"],
    "modes": {"plan": "default", "readonly": "default", "edit": "default"},
    "native_readonly": True,
    "permission_channel": "acp_request",
    "question_channel": "acp_toolcall",
    "plan_review": True,
    "resume": True,
    "fork": False,
    "steer": "none",
    "usage": False,
    "mcp": True,
    "skills": False,
    "extensions": {},
    "providers": [
        {
            "id": "demo-local",
            "base_url": None,
            "api": None,
            "api_key_env": None,
            "models": ["demo-local"],
            "verified": {
                "tool_calls": True,
                "streaming": True,
                "context_params": True,
                "min_e2e": True,
            },
        }
    ],
    "probed_at": "builtin",
    "probe_status": "builtin_simulator",
    "simulated": True,
    "capability_status": {
        "prompt": "contract_tested",
        "forms": "contract_tested",
        "usage": "contract_tested",
        "readonly": "contract_tested",
        "edit": "contract_tested",
        "plan": "contract_tested",
        "resume": "contract_tested",
    },
    "capability_evidence": {},
    "readonly_compensation": {
        "supported": True,
        "status": "contract_tested",
        "note": "离线演练器不会修改项目文件；只读快照与权限裁决仍走真实管线。",
    },
    "evidence": "Workbench 内置离线演练器，不调用任何模型。",
    "note": "仅用于离线验证工作流管线；不代表任何真实模型或 harness 的能力。",
}

_DEMO_PROVIDER_PROFILE = {
    **copy.deepcopy(_DEMO_PROFILE),
    "harness": "demo",
    "provider": {
        "id": "demo-local",
        "label": "离线演练器",
        "channel": "builtin",
        "base_url": None,
        "api_key_env": None,
    },
    "model": "demo-local",
    "models": ["demo-local"],
    "verified": {
        "tool_calls": True,
        "streaming": True,
        "context_params": True,
        "min_e2e": True,
    },
    "verified_at": "builtin",
    "verified_by": "workbench-builtin",
    "notes": "Workbench 离线演练专用；不能用于评估真实模型。",
}
_DEMO_PROVIDER_PROFILE.pop("providers", None)

_DEMO_BINDING_TEMPLATE = """# Workbench 离线演练绑定：所有角色都交给内置演示器，不调用模型。
# 要跑真实 harness，请在“分享与迁移 → 本机绑定”里改成 kimi/qoder/mcode/zcode/dsh。
schema = 1

[defaults]
timeout_s = 120
max_steps = 20
worktree_root = "~/.platform/worktrees"

[bind.planner]
harness = "demo"
[bind.reviewer]
harness = "demo"
[bind.writer]
harness = "demo"
[bind.fixer]
harness = "demo"
[bind.verifier]
harness = "demo"
[bind.chair]
harness = "demo"
[bind.worker]
harness = "demo"

[assistant]
enabled = true
name = "workbench-helper"
allow_commands = ["run.validate", "binding.propose_update", "run.start", "run.cancel", "binding.apply_update", "agent.send_guidance"]
"""


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# harness 快速探测与 Terminal 启动（零依赖，复用能力档案）
# ---------------------------------------------------------------------------
_HARNESS_LABELS = {
    "kimi": "Kimi",
    "qoder": "Qoder CN",
    "mcode": "MCode",
    "zcode": "ZCode",
    "dsh": "DSH",
    "demo": "离线演练器（内置模拟器）",
}

# 平台已知但尚未登记能力档案的 dialect 骨架：只参与本机探测展示，不允许启动。
_KNOWN_DIALECT_HARNESSES = (
    {"name": "claude", "label": "Claude Code", "command": ["claude"]},
    {"name": "codex", "label": "Codex", "command": ["codex"]},
)

_VERSION_TOKEN_RE = re.compile(r"\d+\.\d+(?:\.\d+)?(?:[-+][0-9A-Za-z][0-9A-Za-z.-]*)?")


def _shell_quote(value) -> str:
    """POSIX shell 单引号转义，避免路径或参数注入。"""
    return "'" + str(value).replace("'", "'\\''") + "'"


def _applescript_quote(value) -> str:
    """把任意文本安全嵌进 AppleScript 字符串字面量。"""
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def _first_version_token(text: str) -> str:
    """从 --version 输出里取第一个版本号形状的 token；没有返回空串。"""
    match = _VERSION_TOKEN_RE.search(str(text or ""))
    return match.group(0) if match else ""


def _probe_binary_version(path: str, timeout: float = 0.8) -> str:
    """快速跑一次 <exe> --version；超时或失败返回空串，不阻塞、不联网。"""
    if not path:
        return ""
    try:
        proc = subprocess.run(
            [path, "--version"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return _first_version_token("%s\n%s" % (proc.stdout or "", proc.stderr or ""))


def _dumps(obj, **kwargs) -> str:
    return json.dumps(obj, ensure_ascii=False, default=str, **kwargs)


def _fail(message: str, **details) -> PlatformError:
    return PlatformError(ErrorCategory.PRECONDITION_FAILED, message, details=details)


def _safe_id(value: str, what: str = "id") -> str:
    if not isinstance(value, str) or not SAFE_ID_RE.match(value):
        raise _fail(
            "%s 只能是字母、数字、点、下划线与短横线，且长度 1..64：%r" % (what, value),
            value=value,
        )
    return value


def _safe_rel(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise _fail("相对路径不能为空")
    normalized = value.replace("\\", "/")
    if normalized.startswith("/") or normalized.startswith("~"):
        raise _fail("不允许绝对路径：%r" % value)
    if re.match(r"^[A-Za-z]:/", normalized):
        raise _fail("不允许盘符路径：%r" % value)
    parts = normalized.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise _fail("不允许越界或空路径段：%r" % value)
    if parts[0] in (".git", ".cafe"):
        raise _fail("不允许写保留目录：%r" % value)
    return normalized


def _safe_package_target(pkg: Path, rel: str) -> tuple[Path, str, Path]:
    """把工作流包内相对路径解析成安全落盘目标：拒绝越界与任何符号链接组件。"""
    safe = _safe_rel(rel)
    base = Path(pkg).resolve()
    current = base
    for part in Path(safe).parts:
        current = current / part
        if current.is_symlink():
            raise _fail("工作流包路径包含符号链接，拒绝读写：%s" % safe)
    target = base / safe
    try:
        target.resolve().relative_to(base)
    except ValueError as exc:
        raise _fail("工作流包路径越界：%s" % safe) from exc
    return base, safe, target


def _slug(value: str, fallback: str) -> str:
    text = re.sub(r"[^A-Za-z0-9._-]+", "-", str(value or "")).strip("-._").lower()
    text = re.sub(r"-{2,}", "-", text)
    if not text:
        text = fallback
    text = text[:48].strip("-._") or fallback
    if not re.match(r"^[A-Za-z0-9]", text):
        text = "wf-" + text
    return text


_BIND_SECTION_RE = re.compile(r"^\s*\[bind\.([A-Za-z0-9_-]+)\]\s*$")
_BIND_KEY_RE = re.compile(r"^(\s*)(harness|provider|model)(\s*=\s*)(.*)$")
_ANY_SECTION_RE = re.compile(r"^\s*\[([^\]]+)\]\s*$")


def _toml_quote(value: str) -> str:
    return '"%s"' % str(value).replace("\\", "\\\\").replace('"', '\\"')


def _clean_assignment_value(value, field: str) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise _fail("%s 必须是字符串" % field, field=field, value=value)
    text = value.strip()
    if "\n" in text or "\r" in text:
        raise _fail("%s 不能包含换行" % field, field=field)
    if len(text) > 160:
        raise _fail("%s 太长（最多 160 字符）" % field, field=field)
    if text and re.search(r"(?i)sk-[A-Za-z0-9_\-]{8,}|Bearer\s+[A-Za-z0-9\-._~+/]{8,}", text):
        raise _fail("%s 里不能放密钥值" % field, field=field)
    if text and not re.match(r"^[A-Za-z0-9._:/@+\- ]+$", text):
        raise _fail(
            "%s 只能包含字母、数字、空格与 . _ : / @ + -：%r" % (field, text),
            field=field, value=text,
        )
    return text


def _normalize_assignments(raw: dict) -> dict:
    if not isinstance(raw, dict):
        raise _fail("assignments 必须是对象")
    out = {}
    for role, values in raw.items():
        if not isinstance(role, str) or not re.match(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$", role):
            raise _fail("角色名不合法：%r" % (role,), role=role)
        if not isinstance(values, dict):
            raise _fail("角色 %s 的绑定必须是对象" % role, role=role)
        harness = _clean_assignment_value(values.get("harness"), "harness")
        provider = _clean_assignment_value(values.get("provider"), "provider")
        model = _clean_assignment_value(values.get("model"), "model")
        if not harness:
            raise _fail("角色 %s 没有选择 harness" % role, role=role)
        out[role] = {"harness": harness, "provider": provider, "model": model}
    return out


def _rewrite_binding_assignments(current_text: str, assignments: dict) -> str:
    """按角色改写 platform.toml 的 [bind.<role>]；保留注释与其他段。

    与 share.binding_diff.rewrite_binding_text 的区别：空 provider/model 会删除
    旧行，而不是保留旧值，这样 UI 里可以明确切回「harness 默认」。
    """
    lines = current_text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] = lines[-1] + "\n"
    for role in sorted(assignments):
        values = assignments[role]
        harness = values.get("harness") or ""
        provider = values.get("provider") or ""
        model = values.get("model") or ""
        start = None
        for idx, line in enumerate(lines):
            m = _BIND_SECTION_RE.match(line)
            if m and m.group(1) == role:
                start = idx
                break
        if start is None:
            insert_at = len(lines)
            for idx, line in enumerate(lines):
                m = _ANY_SECTION_RE.match(line)
                if m and not m.group(1).startswith("bind."):
                    insert_at = idx
                    break
            block = ["[bind.%s]\n" % role, "harness = %s\n" % _toml_quote(harness)]
            if provider:
                block.append("provider = %s\n" % _toml_quote(provider))
            if model:
                block.append("model = %s\n" % _toml_quote(model))
            block.append("\n")
            lines[insert_at:insert_at] = block
            continue
        end = len(lines)
        for idx in range(start + 1, len(lines)):
            if re.match(r"^\s*\[", lines[idx]):
                end = idx
                break
        wanted = {"harness": harness, "provider": provider, "model": model}
        seen = set()
        body = []
        for idx in range(start + 1, end):
            m = _BIND_KEY_RE.match(lines[idx])
            if m:
                key = m.group(2)
                seen.add(key)
                value = wanted.get(key) or ""
                if value:
                    body.append("%s%s%s%s\n" % (m.group(1), key, m.group(3), _toml_quote(value)))
                # 空值：删掉这一行（切回默认）
            else:
                body.append(lines[idx])
        # 把缺失字段补在段首，保证 harness 永远存在
        prefix = []
        for key in ("harness", "provider", "model"):
            if key not in seen and wanted[key]:
                prefix.append("%s = %s\n" % (key, _toml_quote(wanted[key])))
        lines[start + 1:end] = prefix + body
    return "".join(lines)


def _build_binding_text(assignments: dict, *, worktree_root: str) -> str:
    lines = [
        "# Workbench 生成的本机绑定：角色 -> harness / provider / model。",
        "# 只写模型与 provider id，不写任何密钥值；密钥由对应 harness/环境变量管理。",
        "schema = 1",
        "",
        "[defaults]",
        "timeout_s = 1200",
        "max_steps = 80",
        "worktree_root = %s" % _toml_quote(worktree_root),
        "",
    ]
    for role in sorted(assignments):
        vals = assignments[role]
        lines += [
            "[bind.%s]" % role,
            "harness = %s" % _toml_quote(vals["harness"]),
        ]
        if vals.get("provider"):
            lines.append("provider = %s" % _toml_quote(vals["provider"]))
        if vals.get("model"):
            lines.append("model = %s" % _toml_quote(vals["model"]))
        lines.append("")
    lines += [
        "[assistant]",
        "enabled = true",
        'name = "workbench-helper"',
        'allow_commands = ["run.validate", "binding.propose_update", "run.start", "run.cancel", "binding.apply_update", "agent.send_guidance"]',
        "",
    ]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# 本机 harness / 原厂配置扫描（零依赖窄解析；密钥只留在内存，绝不外传）
# --------------------------------------------------------------------------
_FAMILY_KEYWORDS = (
    ("qwen", ("qwen", "qoder", "tongyi", "dashscope")),
    ("deepseek", ("deepseek",)),
    ("glm", ("glm", "zhipu", "bigmodel")),
    ("kimi", ("kimi", "moonshot")),
    ("minimax", ("minimax", "mcode")),
)
_VENDOR_HARNESS_BY_FAMILY = {
    "deepseek": "dsh",
    "glm": "zcode",
    "kimi": "kimi",
    "qwen": "qoder",
    "minimax": "mcode",
}
_HARNESS_FAMILY = {
    "dsh": "deepseek",
    "zcode": "glm",
    "kimi": "kimi",
    "qoder": "qwen",
    "mcode": "minimax",
}


def _unquote_scalar(raw):
    text = str(raw or "").strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        return text[1:-1]
    if text in ("true", "True"):
        return True
    if text in ("false", "False"):
        return False
    if text in ("null", "Null", "~"):
        return None
    if text and text[0] == "&":
        return None
    # 只剥掉「空白 + #」开头的行尾注释，避免破坏 URL 里的 #。
    if " #" in text:
        text = text.split(" #", 1)[0].rstrip()
    return text


def _parse_simple_yaml(text):
    """解析常见缩进 YAML（映射/列表/标量），用于读 DSH 与 MiniMax 本机配置。

    不依赖 PyYAML；只覆盖这两类配置实际用到的形状，解析失败时返回 {}。
    """
    raw = []
    for line in str(text or "").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.strip() in ("---", "..."):
            continue
        indent = len(line) - len(line.lstrip(" "))
        raw.append((indent, line.strip()))

    def parse_block(i, indent):
        if i >= len(raw):
            return {}, i
        if raw[i][1].startswith("- "):
            items = []
            while i < len(raw) and raw[i][0] == indent and raw[i][1].startswith("- "):
                rest = raw[i][1][2:].strip()
                i += 1
                child = []
                while i < len(raw) and raw[i][0] > indent:
                    child.append(raw[i])
                    i += 1
                if re.match(r"^[A-Za-z0-9_.\"'\- ]+:(?:\s|$)", rest):
                    key, _, val = rest.partition(":")
                    item = {key.strip().strip("\"'"): _unquote_scalar(val)}
                    if child:
                        sub, _ = parse_block_from_lines(child, min(x[0] for x in child))
                        if isinstance(sub, dict):
                            item.update(sub)
                    items.append(item)
                else:
                    items.append(_unquote_scalar(rest))
            return items, i
        out = {}
        while i < len(raw) and raw[i][0] == indent and not raw[i][1].startswith("- "):
            line = raw[i][1]
            m = re.match(r"^([^:#][^:]*?):(?:\s+(.*))?$", line)
            if not m:
                i += 1
                continue
            key = m.group(1).strip().strip("\"'")
            valraw = (m.group(2) or "").strip()
            i += 1
            if i < len(raw) and raw[i][0] > indent:
                child_indent = raw[i][0]
                val, i = parse_block(i, child_indent)
                out[key] = val
            elif valraw and valraw[0] not in ("&",):
                out[key] = _unquote_scalar(valraw)
            else:
                out[key] = _unquote_scalar(valraw)
        return out, i

    def parse_block_from_lines(lines, indent):
        nonlocal raw
        saved = raw
        raw = list(lines)
        try:
            return parse_block(0, indent)
        finally:
            raw = saved

    try:
        parsed, _ = parse_block(0, raw[0][0] if raw else 0)
        return parsed
    except Exception:  # noqa: BLE001
        return {}


def _display_local_path(path: Path) -> str:
    try:
        home = str(Path.home())
        text = str(path)
        if text == home or text.startswith(home + "/"):
            return "~" + text[len(home):]
    except Exception:  # noqa: BLE001
        pass
    return str(path)


def _merge_local_providers(providers) -> list:
    """同一 harness 下重复 provider id（如多个 DSH profile）合并模型清单。"""
    out = []
    by_id = {}
    for prov in providers or []:
        if not isinstance(prov, dict) or not prov.get("id"):
            continue
        pid = str(prov["id"])
        cur = by_id.get(pid)
        if cur is None:
            cur = copy.deepcopy(prov)
            by_id[pid] = cur
            out.append(cur)
            continue
        cur["models"] = _unique_strs(list(cur.get("models") or []) + list(prov.get("models") or []))
        names = dict(cur.get("model_names") or {})
        for k, v in (prov.get("model_names") or {}).items():
            names.setdefault(k, v)
        cur["model_names"] = names
        if not cur.get("base_url") and prov.get("base_url"):
            cur["base_url"] = prov["base_url"]
        if not cur.get("api_key_env") and prov.get("api_key_env"):
            cur["api_key_env"] = prov["api_key_env"]
        cur["enabled"] = bool(cur.get("enabled", True) or prov.get("enabled", True))
        if not cur.get("_api_key") and prov.get("_api_key"):
            cur["_api_key"] = prov["_api_key"]
        sources = [x for x in (cur.get("source"), prov.get("source")) if x]
        if sources:
            cur["source"] = " + ".join(_unique_strs(sources))
    return out


def _sanitize_local_base_url(url):
    """本机配置里的 base_url 回传/探测前去掉 userinfo、query、fragment，避免带出密钥。"""
    if not isinstance(url, str) or not url.strip():
        return None
    raw = url.strip()
    try:
        parsed = urllib.parse.urlparse(raw)
    except Exception:  # noqa: BLE001
        return None
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return None
    netloc = parsed.hostname
    if parsed.port:
        netloc += ":%d" % parsed.port
    return urllib.parse.urlunparse((parsed.scheme, netloc, parsed.path or "", "", "", ""))


def _unique_strs(values) -> list:
    out = []
    seen = set()
    for value in values or []:
        if not isinstance(value, str):
            continue
        text = value.strip()
        if text and text not in seen:
            seen.add(text)
            out.append(text)
    return out


def _finding_views(findings) -> list:
    return [
        {"code": getattr(item, "code", ""), "level": getattr(item, "level", ""),
         "message": getattr(item, "message", str(item))}
        for item in (findings or [])
    ]


def _validation_from_findings(findings) -> dict:
    errors = [f for f in findings if getattr(f, "level", "") == "ERROR"]
    return {
        "ok": not errors,
        "errors": len(errors),
        "warnings": sum(1 for f in findings if getattr(f, "level", "") == "WARNING"),
        "findings": _finding_views(findings),
    }


def _json_schema_example(schema, key: str = "value"):
    """给一份受支持的 JSON Schema 造一个能通过校验的最小实例（演练用）。

    工作流包可以在 schema 里写 `x-cafe-demo`（JSON Schema 扩展关键字，
    校验器会忽略），显式给出离线演练器应提交的示例值。它不影响真实校验
    语义，只让演示运行也能穿过 schema 与 mustFix 门禁。
    """
    if not isinstance(schema, dict):
        return "离线演练占位内容"
    if "x-cafe-demo" in schema:
        return copy.deepcopy(schema["x-cafe-demo"])
    if "enum" in schema and isinstance(schema["enum"], list) and schema["enum"]:
        return copy.deepcopy(schema["enum"][0])
    kind = schema.get("type")
    if isinstance(kind, list):
        kind = kind[0] if kind else None
    if kind == "object" or (kind is None and isinstance(schema.get("properties"), dict)):
        out = {}
        required = schema.get("required") or []
        props = schema.get("properties") if isinstance(schema.get("properties"), dict) else {}
        for name in required:
            if name in props:
                out[name] = _json_schema_example(props[name], name)
            else:
                out[name] = "离线演练占位内容"
        return out
    if kind == "array":
        return []
    if kind == "integer":
        return int(schema.get("minimum", 1))
    if kind == "number":
        return float(schema.get("minimum", 1))
    if kind == "boolean":
        return True
    # string 或未知类型：给一个可读占位，尽量满足 minLength
    text = "离线演练占位内容"
    if isinstance(schema.get("minLength"), int):
        while len(text) < int(schema["minLength"]):
            text += "（占位）"
    if schema.get("pattern"):
        # 平台支持的最小校验器只有 pattern；通用占位不一定匹配，给出显眼提示。
        text = "demo-0001"
    return text


def _demo_outputs_for_package(pkg: Path) -> dict:
    """为离线演练器预生成每个输出端口的合法占位值，按落盘相对路径索引。"""
    flow_path = pkg / flowpkg.FLOW_NAME
    try:
        flow = json.loads(flow_path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}
    outputs = {}
    for node in flow.get("nodes") or []:
        if not isinstance(node, dict):
            continue
        for port in node.get("outputs") or []:
            if not isinstance(port, dict):
                continue
            port_id = port.get("id")
            if not port_id:
                continue
            rel_path = port.get("path") or port_id
            port_type = port.get("type") or "file"
            value = None
            schema_rel = port.get("schema")
            if port_type == "json" and isinstance(schema_rel, str) and schema_rel:
                schema_file = pkg / _safe_rel(schema_rel)
                try:
                    schema = json.loads(schema_file.read_text(encoding="utf-8"))
                    value = _json_schema_example(schema, port_id)
                except Exception:  # noqa: BLE001
                    value = {"demo": True, "note": "离线演练占位对象"}
            elif port_type == "json":
                value = {"demo": True, "note": "离线演练占位对象"}
            else:
                title = node.get("title") or node.get("id") or "阶段"
                value = (
                    "# 离线演练产物\n\n"
                    "- 工作流：%s\n- 阶段：%s（%s）\n- 端口：%s\n\n"
                    "这是 Workbench 内置离线演练器生成的占位内容。它用于验证"
                    "状态机、只读快照、MCP 提交、不可变产物与门禁链路，"
                    "不代表真实模型的结论。\n"
                ) % (flow.get("identity", {}).get("name") or "未命名", title,
                     node.get("id") or "-", port_id)
            outputs[str(rel_path)] = value
            outputs[str(port_id)] = value
    return outputs


class WorkbenchApp:
    """Workbench 的全部业务逻辑；HTTP 服务只是薄壳。"""

    def __init__(self, *, workspace=None, data_dir=None, profiles_dir=None,
                 repo_root=None, actor_id="local-human"):
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[2]).resolve()
        self.workspace = Path(workspace or (self.repo_root / "workbench_data")).expanduser().resolve()
        self.data_dir = Path(data_dir or (self.workspace / "data")).expanduser().resolve()
        self.profiles_dir = Path(
            profiles_dir or (self.workspace / "profiles")
        ).expanduser().resolve()
        self.actor_id = actor_id
        self.workflows_dir = self.workspace / "workflows"
        self.projects_dir = self.workspace / "projects"
        self.bindings_dir = self.workspace / "bindings"
        self.exports_dir = self.workspace / "exports"
        self.imports_dir = self.workspace / "imports"
        self.archive_dir = self.workspace / "archive"
        self._generate_dir = self.data_dir / "generated-bindings"
        self._lock = threading.RLock()
        self.shutdown_event = threading.Event()
        self.web_dir = self.repo_root / "platform" / "web" / "workbench"
        self._ensure_workspace()
        self._register_demo_harness()

    # ------------------------------------------------------------------
    # 初始化与路径
    # ------------------------------------------------------------------
    def _ensure_workspace(self) -> None:
        for directory in (
            self.workspace, self.data_dir, self.profiles_dir, self.workflows_dir,
            self.projects_dir, self.bindings_dir, self.exports_dir, self.imports_dir,
            self.archive_dir, self._generate_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)

        self._seed_profiles()
        self._seed_providers()
        self._seed_workflows()
        self._seed_bindings()
        self._seed_math_binding()
        self._seed_projects()

    def _seed_profiles(self) -> None:
        source = self.repo_root / "platform" / "profiles"
        if source.is_dir():
            for item in source.glob("*.json"):
                target = self.profiles_dir / item.name
                if not target.exists():
                    shutil.copyfile(item, target)
        demo_profile = self.profiles_dir / "demo.json"
        if not demo_profile.exists() and self.profiles_dir.resolve() != source.resolve():
            demo_profile.write_text(_dumps(_DEMO_PROFILE, indent=2) + "\n", encoding="utf-8")

    def _seed_providers(self) -> None:
        demo_path = self.profiles_dir / "providers" / "demo" / "demo-local.json"
        demo_path.parent.mkdir(parents=True, exist_ok=True)
        if not demo_path.exists():
            demo_path.write_text(_dumps(_DEMO_PROVIDER_PROFILE, indent=2) + "\n", encoding="utf-8")
        # 从 harness 档案里补出 provider 档案（只在文件不存在时写，不覆盖人工修改）。
        if not self.profiles_dir.is_dir():
            return
        for item in sorted(self.profiles_dir.glob("*.json")):
            try:
                doc = json.loads(item.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                continue
            if not isinstance(doc, dict):
                continue
            harness = doc.get("name") or item.stem
            for prov in doc.get("providers") or []:
                if not isinstance(prov, dict) or not prov.get("id"):
                    continue
                pid = str(prov["id"])
                if not SAFE_ID_RE.match(pid):
                    continue
                target = self.profiles_dir / "providers" / harness / ("%s.json" % pid)
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists():
                    continue
                models = prov.get("models") if isinstance(prov.get("models"), list) else []
                # provider 档案是完整能力档案（preflight 用它替换 harness 档案），
                # 所以必须继承 harness 的 headless/capability_status/readonly 等字段。
                payload = copy.deepcopy(doc)
                payload.pop("providers", None)
                payload.update({
                    "harness": harness,
                    "name": harness,
                    "version": doc.get("version"),
                    "provider": {
                        "id": pid,
                        "label": prov.get("label") or pid,
                        "channel": prov.get("channel") or "builtin",
                        "base_url": prov.get("base_url"),
                        "api_key_env": prov.get("api_key_env"),
                    },
                    "model": models[0] if models else None,
                    "models": list(models),
                    "verified": copy.deepcopy(prov.get("verified") or {}),
                    "verified_at": doc.get("probed_at"),
                    "verified_by": "seeded-from-harness-profile",
                    "notes": "从 harness 档案的 providers 字段补出；缺失闸门的证据尚未补齐。",
                })
                target.write_text(_dumps(payload, indent=2) + "\n", encoding="utf-8")

    def _seed_workflows(self) -> None:
        """按工作区记录补齐内置工作流包；不覆盖用户已有或已归档的包。"""
        source_root = self.repo_root / "examples" / "flow-packages"
        builtins = (
            "multi-agent-mathematical-modeling",
            "plan-then-review",
            "review-then-fix",
        )
        marker = self.workspace / ".seeded-workflows.json"
        seeded = []
        if marker.is_file():
            try:
                data = json.loads(marker.read_text(encoding="utf-8"))
                seeded = list(data.get("seeded") or [])
            except Exception:  # noqa: BLE001
                seeded = []
        changed = False
        for name in builtins:
            src = source_root / name
            dst = self.workflows_dir / name
            # 新内置包：只要工作区还没记录过，就补进工作流库；
            # 已记录过的（用户可能手动归档）不再自动回填。
            if name not in seeded and not dst.exists() and src.is_dir():
                shutil.copytree(
                    src, dst,
                    ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
                )
                changed = True
            if name not in seeded:
                seeded.append(name)
                changed = True
        if changed:
            try:
                marker.write_text(_dumps({"seeded": seeded}, indent=2) + "\n", encoding="utf-8")
            except OSError:
                pass

    def _seed_bindings(self) -> None:
        if any(self.bindings_dir.glob("*.toml")):
            return
        demo = self.bindings_dir / "demo.toml"
        demo.write_text(_DEMO_BINDING_TEMPLATE, encoding="utf-8")
        src = self.repo_root / "examples" / "platform.toml"
        if src.is_file():
            text = src.read_text(encoding="utf-8")
            if "[assistant]" not in text:
                text += (
                    "\n[assistant]\n"
                    "enabled = true\n"
                    "name = \"workbench-helper\"\n"
                    "allow_commands = [\"run.validate\", \"binding.propose_update\", "
                    "\"run.start\", \"run.cancel\", \"binding.apply_update\", "
                    "\"agent.send_guidance\"]\n"
                )
            (self.bindings_dir / "kimi.toml").write_text(text, encoding="utf-8")

    def _seed_math_binding(self) -> None:
        """数学建模 V6.1 工作流的全角色绑定（已存在时不覆盖人工修改）。

        新建时先检测本机 harness：有已安装的原厂 harness 就按节点模型家族优先映射，
        并读取其本地配置里的 provider / model；没有本地配置时保留模板里的原厂建议。
        """
        target = self.bindings_dir / "math-modeling.toml"
        if target.exists():
            return
        src = self.repo_root / "examples" / "math-modeling.platform.toml"
        if not src.is_file():
            return
        text = src.read_text(encoding="utf-8")
        # 工作台里把 worktree 根目录落到工作区 data 下，避免写到用户主目录。
        text = text.replace(
            'worktree_root = "./workbench_data/worktrees"',
            'worktree_root = "%s"' % (self.data_dir / "worktrees"),
        )
        # 仅当本机确实检测到原厂 harness 及其配置时，才用推荐结果补 provider/model；
        # 未安装 harness 的环境里保持模板稳定，不把角色悄悄改成 demo。
        try:
            pkg = self.workflows_dir / "multi-agent-mathematical-modeling"
            flow_file = pkg / "flow.json"
            if flow_file.is_file():
                flow = json.loads(flow_file.read_text(encoding="utf-8"))
                local = self._discover_local_harnesses(probe_network=False)
                by_name = {h["name"]: h for h in local.get("harnesses") or []}
                recs = self._recommend_assignments(flow, local)
                assignments = {}
                for role, rec in recs.items():
                    h = by_name.get(rec["harness"]) or {}
                    if not h.get("installed") or rec["harness"] == "demo":
                        continue
                    assignments[role] = {
                        "harness": rec["harness"],
                        "provider": rec.get("provider") or "",
                        "model": rec.get("model") or "",
                    }
                if assignments:
                    text = _rewrite_binding_assignments(text, assignments)
        except Exception:  # noqa: BLE001
            pass
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def _seed_projects(self) -> None:
        """补齐默认项目；每个 Workbench 项目从创建时就拥有独立 Git 基线与 SHA-256 清单。"""
        default = self.projects_dir / "default"
        if not default.is_dir():
            default.mkdir(parents=True, exist_ok=True)
            (default / "README.md").write_text(
                "# 默认项目\n\n这是 Workbench 的默认工作项目。"
                "项目创建时会初始化独立 Git 仓库、基线提交与 PROJECT.sha256.json 完整性清单。\n",
                encoding="utf-8",
            )
        # 已有旧工作区的 default 项目也补齐 git 基线；失败不阻断启动。
        if default.is_dir() and not (default / ".git").exists():
            try:
                base = gitops.ensure_baseline(
                    str(default), allow_dirty=False, project_id="default",
                    own_repo_only=True, scan_secrets=True,
                )
                self._write_project_anchor(
                    "default", base.baseline_commit, base.manifest_sha256
                )
            except PlatformError as exc:
                # 不静默：启动不因 git 不可用而崩，但必须留下可见警告与审计事件。
                self._audit("workbench.project.baseline_failed", {
                    "project_id": "default", "error": exc.to_dict(),
                })
                try:
                    sys.stderr.write(
                        "[workbench] 默认项目 Git 基线初始化失败：%s\n" % exc.message
                    )
                except Exception:  # noqa: BLE001
                    pass
        # 旧工作区已有 git 但无仓库外锚点时，按当前基线补写锚点。
        if (default / ".git").exists() and self._read_project_anchor("default") is None:
            try:
                manifest = json.loads(
                    (default / gitops.PROJECT_MANIFEST_NAME).read_text(encoding="utf-8")
                )
                state = gitops.detect(default, own_root=True)
                self._write_project_anchor(
                    "default", state.head, manifest.get("manifest_sha256")
                )
            except (OSError, ValueError):
                pass

    def _register_demo_harness(self) -> None:
        """只在 Workbench 进程内注册离线演练 harness，不改动厂商适配器的含义。"""
        try:
            from host.dialects.kimi import KimiDialect
            from runner import runner as runner_mod
            demo_script = str(Path(__file__).with_name("demo_harness.py"))
            runner_mod.HARNESSES["demo"] = {
                "argv": ["python3", demo_script],
                "dialect": KimiDialect,
            }
        except Exception:  # noqa: BLE001 - 演示器注册失败不应阻止服务启动
            pass

    @contextmanager
    def _store(self):
        store = EventStore(self.data_dir)
        try:
            store._conn.execute("PRAGMA busy_timeout = 5000")
        except Exception:  # noqa: BLE001 - 忙等待是增强，不是必须
            pass
        try:
            yield store
        finally:
            try:
                store.close()
            except Exception:  # noqa: BLE001
                pass

    def _audit(self, event_type: str, payload: dict) -> None:
        try:
            with self._store() as store:
                store.append(
                    event_type,
                    actor={"type": "workbench", "id": "workbench"},
                    payload=payload,
                )
        except Exception:  # noqa: BLE001 - 审计失败不打断编辑操作
            pass

    def _binding_path(self, binding_id: str) -> Path:
        _safe_id(binding_id, "binding_id")
        path = self.bindings_dir / ("%s.toml" % binding_id)
        if not path.is_file():
            raise _fail("本机绑定不存在：%s" % binding_id, binding_id=binding_id)
        return path

    def _workflow_pkg(self, workflow_id: str) -> Path:
        _safe_id(workflow_id, "workflow_id")
        pkg = self.workflows_dir / workflow_id
        if not pkg.is_dir():
            raise _fail("工作流不存在：%s" % workflow_id, workflow_id=workflow_id)
        return pkg

    def _project_dir(self, project_id: str) -> Path:
        _safe_id(project_id, "project_id")
        path = self.projects_dir / project_id
        if not path.is_dir():
            raise _fail("项目不存在：%s" % project_id, project_id=project_id)
        return path

    # ------------------------------------------------------------------
    # 启动信息与总览
    # ------------------------------------------------------------------
    @staticmethod
    def _resolve_harness_binary(binary: str) -> str:
        """解析 harness 可执行文件：先看 PATH，再看 ~/.local/bin。"""
        found = shutil.which(binary)
        if found:
            return found
        extra = Path.home() / ".local" / "bin" / binary
        if extra.is_file():
            return str(extra)
        return ""

    def _harness_availability(self) -> list:
        result = []
        for profile in self.list_harness_profiles():
            name = profile.get("name")
            command = profile.get("command") or []
            binary = command[0] if isinstance(command, list) and command else name
            if name == "demo":
                installed = True
                path = "(builtin)"
            else:
                found = self._resolve_harness_binary(binary)
                installed = bool(found)
                path = found
            result.append({
                "name": name,
                "installed": installed,
                "binary": binary,
                "path": path,
                "simulated": bool(profile.get("simulated")),
                "headless": profile.get("headless"),
                "probe_status": profile.get("probe_status"),
            })
        return result

    def _harness_profile_docs(self) -> list:
        """读取 profiles_dir 下的 harness 能力档案原文（按文件名排序）。"""
        out = []
        if not self.profiles_dir.is_dir():
            return out
        for item in sorted(self.profiles_dir.glob("*.json")):
            try:
                doc = json.loads(item.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                continue
            if not isinstance(doc, dict):
                continue
            out.append((doc.get("name") or item.stem, doc))
        return out

    def list_harness_profiles(self) -> list:
        out = []
        for name, doc in self._harness_profile_docs():
            out.append({
                "name": name,
                "version": doc.get("version"),
                "headless": doc.get("headless"),
                "command": doc.get("command"),
                "modes": doc.get("modes") or {},
                "permission_channel": doc.get("permission_channel"),
                "question_channel": doc.get("question_channel"),
                "native_readonly": bool(doc.get("native_readonly")),
                "plan_review": bool(doc.get("plan_review")),
                "resume": bool(doc.get("resume")),
                "mcp": bool(doc.get("mcp")),
                "usage": bool(doc.get("usage")),
                "probe_status": doc.get("probe_status"),
                "simulated": bool(doc.get("simulated")),
                "capability_status": doc.get("capability_status") or {},
                "capability_evidence": doc.get("capability_evidence") or {},
                "readonly_compensation": doc.get("readonly_compensation"),
                "providers": doc.get("providers") or [],
                "note": doc.get("note"),
            })
        return out

    def detect_harnesses(self) -> dict:
        """快速探测本机 harness：只看可执行文件与 --version，不联网、不读厂商配置。"""
        entries = []
        seen = set()
        for name, doc in self._harness_profile_docs():
            if name in seen:
                continue
            seen.add(name)
            command = doc.get("command")
            argv = [part for part in command if isinstance(part, str) and part] if isinstance(command, list) else []
            entries.append({
                "name": name,
                "label": doc.get("label") or _HARNESS_LABELS.get(name) or name,
                "argv": argv,
                "simulated": bool(doc.get("simulated")),
                "profiled": True,
                "builtin_version": str(doc.get("version") or ""),
            })
        if "demo" not in seen:
            demo_argv = [part for part in _DEMO_PROFILE["command"] if isinstance(part, str)]
            entries.insert(0, {
                "name": "demo",
                "label": _HARNESS_LABELS["demo"],
                "argv": demo_argv,
                "simulated": True,
                "profiled": True,
                "builtin_version": str(_DEMO_PROFILE.get("version") or ""),
            })
            seen.add("demo")
        for item in _KNOWN_DIALECT_HARNESSES:
            if item["name"] in seen:
                continue
            seen.add(item["name"])
            entries.append({
                "name": item["name"],
                "label": item["label"],
                "argv": list(item["command"]),
                "simulated": False,
                "profiled": False,
                "builtin_version": "",
            })

        # 并行探测，总耗时受单个 --version 超时（0.8s）约束，不发起网络请求。
        from concurrent.futures import ThreadPoolExecutor, as_completed

        def probe(entry):
            if entry["simulated"]:
                return entry["name"], "(builtin)", entry["builtin_version"]
            argv = entry["argv"]
            binary = argv[0] if argv else entry["name"]
            path = self._resolve_harness_binary(binary)
            version = _probe_binary_version(path) if path else ""
            return entry["name"], path, version

        probed = {}
        if entries:
            with ThreadPoolExecutor(max_workers=min(8, len(entries))) as pool:
                futures = [pool.submit(probe, entry) for entry in entries]
                for future in as_completed(futures):
                    try:
                        name, path, version = future.result()
                    except Exception:  # noqa: BLE001 - 单个探测失败不影响整体
                        continue
                    probed[name] = (path, version)

        harnesses = []
        for entry in entries:
            path, version = probed.get(entry["name"], ("", ""))
            if entry["simulated"]:
                installed = True
                path = path or "(builtin)"
            else:
                installed = bool(path)
            argv = list(entry["argv"])
            harnesses.append({
                "name": entry["name"],
                "label": entry["label"],
                "command": argv[0] if argv else "",
                "argv": argv,
                "interactive_command": argv[0] if argv else "",
                "acp_argv": argv,
                "installed": installed,
                "path": path,
                "version": version,
                "simulated": bool(entry["simulated"]),
                "launchable": bool(entry["profiled"]) and not entry["simulated"] and installed and bool(argv),
            })
        return {"ok": True, "detected_at": _now_iso(), "harnesses": harnesses}

    def launch_harness(self, payload) -> dict:
        """在 macOS Terminal.app 新窗口启动档案登记的 harness CLI。

        只接受能力档案里已知的 harness 名字，命令与参数全部来自档案，
        绝不执行请求体里传来的任意命令。
        """
        if not isinstance(payload, dict):
            raise PlatformError(ErrorCategory.PRECONDITION_FAILED, "请求体必须是对象")
        name = payload.get("harness")
        if not isinstance(name, str) or not name.strip():
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "缺少 harness 参数",
                details={"field": "harness"},
            )
        name = name.strip()
        docs = dict(self._harness_profile_docs())
        doc = docs.get(name)
        if doc is None:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "未知 harness：%s（不在能力档案里）" % name,
                details={"harness": name, "known": sorted(docs)},
            )
        if doc.get("simulated") or name == "demo":
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "%s 是内置模拟器（simulated），不能启动 CLI" % name,
                details={"harness": name, "simulated": True},
            )
        command = doc.get("command")
        argv = [part for part in command if isinstance(part, str) and part] if isinstance(command, list) else []
        if not argv:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "能力档案里的 %s 没有可启动的 command" % name,
                details={"harness": name},
            )
        # interactive（默认）：只跑可执行文件本身，进入用户自己用的交互式 CLI；
        # acp：跑档案登记的协议命令（平台驱动用，调试时才需要）。
        mode = str(payload.get("mode") or "interactive").strip().lower()
        if mode not in ("interactive", "acp"):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "mode 只能是 interactive 或 acp",
                details={"harness": name, "mode": mode},
            )
        if mode == "interactive":
            argv = argv[:1]
        raw_cwd = payload.get("cwd")
        if raw_cwd is None or (isinstance(raw_cwd, str) and not raw_cwd.strip()):
            cwd_path = self.workspace
        elif isinstance(raw_cwd, str):
            if "\x00" in raw_cwd:
                raise PlatformError(
                    ErrorCategory.PRECONDITION_FAILED,
                    "cwd 含有非法字符",
                    details={"harness": name},
                )
            cwd_path = Path(raw_cwd).expanduser()
        else:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "cwd 必须是字符串路径",
                details={"harness": name},
            )
        if not cwd_path.is_dir():
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "cwd 不是已存在的目录：%s" % raw_cwd,
                details={"harness": name, "cwd": str(raw_cwd)[:300]},
            )
        cwd = str(cwd_path.resolve())
        binary = self._resolve_harness_binary(argv[0])
        if not binary:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "harness 未安装：PATH 与 ~/.local/bin 里都没有可执行文件 %s" % argv[0],
                details={"harness": name, "binary": argv[0]},
            )
        if sys.platform != "darwin":
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "启动 Terminal.app 只支持 macOS（当前平台：%s）" % sys.platform,
                details={"harness": name, "platform": sys.platform},
            )
        osascript = shutil.which("osascript") or "/usr/bin/osascript"
        if not os.path.isfile(osascript):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "找不到 osascript，无法驱动 Terminal.app",
                details={"harness": name},
            )
        shell_cmd = "cd -- %s && exec %s" % (
            _shell_quote(cwd),
            " ".join(_shell_quote(part) for part in [binary] + argv[1:]),
        )
        script = "\n".join([
            'tell application "Terminal"',
            "    activate",
            "    do script %s" % _applescript_quote(shell_cmd),
            "end tell",
        ])
        try:
            proc = subprocess.run(
                [osascript, "-e", script],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=15,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise PlatformError(
                ErrorCategory.IO_ERROR,
                "调用 osascript 失败：%s" % exc,
                details={"harness": name},
            ) from exc
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "").strip()[:300]
            raise PlatformError(
                ErrorCategory.IO_ERROR,
                "启动 Terminal.app 失败：%s" % (detail or "osascript 返回 %d" % proc.returncode),
                details={"harness": name, "returncode": proc.returncode},
            )
        return {
            "ok": True,
            "harness": name,
            "mode": mode,
            "command": " ".join(argv),
            "cwd": cwd,
            "terminal": "Terminal.app",
        }

    def list_providers(self) -> list:
        out = []
        root = self.profiles_dir / "providers"
        if not root.is_dir():
            return out
        for harness_dir in sorted(root.iterdir()):
            if not harness_dir.is_dir():
                continue
            harness = harness_dir.name
            for provider in list_provider_profiles(harness, self.profiles_dir):
                try:
                    profile = load_provider_profile(harness, provider, self.profiles_dir)
                except PlatformError:
                    continue
                if not isinstance(profile, dict):
                    continue
                identity = provider_identity(profile)
                missing = missing_gates(profile)
                block = profile.get("provider") if isinstance(profile.get("provider"), dict) else {}
                out.append({
                    "harness": harness,
                    "provider": identity.get("provider") or provider,
                    "model": identity.get("model"),
                    "label": block.get("label") or identity.get("provider") or provider,
                    "channel": block.get("channel"),
                    "base_url": block.get("base_url"),
                    "api_key_env": block.get("api_key_env"),
                    "models": profile.get("models") or [],
                    "verified": profile.get("verified") or {},
                    "missing_gates": missing,
                    "passed": not missing,
                    "verified_at": profile.get("verified_at"),
                    "verified_by": profile.get("verified_by"),
                    "notes": profile.get("notes"),
                })
        return out

    def get_bootstrap(self) -> dict:
        profiles = self.list_harness_profiles()
        return {
            "ok": True,
            "service": "model-cafe-workbench",
            "version": "1.0.0",
            "generated_at": _now_iso(),
            "workspace": str(self.workspace),
            "data_dir": str(self.data_dir),
            "profiles_dir": str(self.profiles_dir),
            "repo_root": str(self.repo_root),
            "actor_id": self.actor_id,
            "harnesses": self._harness_availability(),
            "harness_profiles": profiles,
            "providers": self.list_providers(),
            "workflows": self.list_workflows(),
            "runs": self.list_runs(limit=30),
            "agents": self.list_agents(),
            "approvals": self.list_approvals(),
            "projects": self.list_projects(),
            "bindings": self.list_bindings(),
            "exports": self.list_exports(),
            "imports": self.list_imports(),
            "assistant": self._assistant_status(),
            "catalog": self.get_catalog(),
        }

    def _assistant_status(self) -> dict:
        statuses = []
        for binding in self.list_bindings():
            assistant = binding.get("assistant") or {}
            statuses.append({
                "binding_id": binding.get("id"),
                "enabled": bool(assistant.get("enabled")),
                "name": assistant.get("name"),
                "allow_commands": assistant.get("allow_commands") or [],
            })
        return {"bindings": statuses, "any_enabled": any(item["enabled"] for item in statuses)}

    # ------------------------------------------------------------------
    # 工作流编辑
    # ------------------------------------------------------------------
    def _package_text_files(self, pkg: Path) -> dict:
        files = {}
        base = pkg.resolve()
        for path in sorted(pkg.rglob("*")):
            if path.is_symlink() or not path.is_file():
                continue
            try:
                path.resolve().relative_to(base)
            except ValueError:
                continue
            rel = path.relative_to(pkg).as_posix()
            if rel in RESERVED_PACKAGE_FILES or rel.startswith(".git/") or rel.startswith("__pycache__/"):
                continue
            try:
                if path.stat().st_size > 512 * 1024:
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            files[rel] = text
        return files

    def _workflow_detail(self, workflow_id: str) -> dict:
        pkg = self._workflow_pkg(workflow_id)
        flow_path = pkg / flowpkg.FLOW_NAME
        try:
            flow = json.loads(flow_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            raise _fail("flow.json 读不出来：%s" % exc, workflow_id=workflow_id) from exc
        meta = {}
        meta_path = pkg / flowpkg.META_NAME
        if meta_path.is_file():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                meta = {}
        findings = flowpkg.validate(str(pkg))
        validation = _validation_from_findings(findings)
        try:
            wf_hash = flowpkg.workflow_hash(str(pkg))
        except Exception:  # noqa: BLE001
            wf_hash = None
        manifest = {}
        manifest_path = pkg / flowpkg.MANIFEST_NAME
        if manifest_path.is_file():
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                manifest = {}
        identity = flow.get("identity") if isinstance(flow.get("identity"), dict) else {}
        nodes = flow.get("nodes") if isinstance(flow.get("nodes"), list) else []
        roles = flow.get("roles") if isinstance(flow.get("roles"), dict) else {}
        return {
            "ok": True,
            "id": workflow_id,
            "path": str(pkg),
            "flow": flow,
            "meta": meta,
            "files": self._package_text_files(pkg),
            "identity": {
                "id": identity.get("id"),
                "name": identity.get("name") or workflow_id,
                "version": identity.get("version"),
                "author": identity.get("author"),
                "created": identity.get("created"),
            },
            "summary": (flow.get("about") or {}).get("summary") if isinstance(flow.get("about"), dict) else "",
            "node_count": len(nodes),
            "role_count": len(roles),
            "workflow_hash": wf_hash,
            "manifest": {
                "generated_at": manifest.get("generated_at"),
                "workflow_hash": manifest.get("workflow_hash"),
                "file_count": len(manifest.get("files") or []),
            },
            "validation": validation,
            "modified_at": datetime.fromtimestamp(pkg.stat().st_mtime).astimezone().isoformat(timespec="seconds"),
        }

    def list_workflows(self) -> list:
        out = []
        if not self.workflows_dir.is_dir():
            return out
        for pkg in sorted(self.workflows_dir.iterdir()):
            if not pkg.is_dir() or not (pkg / flowpkg.FLOW_NAME).is_file():
                continue
            try:
                detail = self._workflow_detail(pkg.name)
            except PlatformError as exc:
                out.append({
                    "id": pkg.name,
                    "name": pkg.name,
                    "summary": "",
                    "node_count": 0,
                    "role_count": 0,
                    "validation": {"ok": False, "errors": 1, "warnings": 0,
                                   "findings": [{"code": "S", "level": "ERROR",
                                                 "message": exc.message}]},
                    "meta": {},
                    "workflow_hash": None,
                })
                continue
            out.append({
                "id": detail["id"],
                "name": detail["identity"]["name"],
                "version": detail["identity"]["version"],
                "summary": detail["summary"],
                "node_count": detail["node_count"],
                "role_count": detail["role_count"],
                "validation": {
                    "ok": detail["validation"]["ok"],
                    "errors": detail["validation"]["errors"],
                    "warnings": detail["validation"]["warnings"],
                },
                "workflow_hash": detail["workflow_hash"],
                "meta": detail["meta"],
                "modified_at": detail["modified_at"],
            })
        return out

    def read_workflow(self, workflow_id: str) -> dict:
        return self._workflow_detail(workflow_id)

    def _sync_flow_shape(self, flow: dict, wf_id: str) -> dict:
        flow = copy.deepcopy(flow)
        flow["format"] = "cafe.flow"
        flow["format_version"] = flow.get("format_version") or "1.0.0"
        identity = flow.get("identity") if isinstance(flow.get("identity"), dict) else {}
        identity["id"] = wf_id
        if not isinstance(identity.get("name"), str) or not identity["name"].strip():
            identity["name"] = wf_id
        identity.setdefault("version", "1.0.0")
        flow["identity"] = identity
        roles = flow.get("roles") if isinstance(flow.get("roles"), dict) else {}
        nodes = flow.get("nodes") if isinstance(flow.get("nodes"), list) else []
        for node in nodes:
            if not isinstance(node, dict):
                continue
            node.setdefault("type", "agent_stage")
            prompt = node.get("prompt")
            if not isinstance(prompt, dict):
                prompt = {}
            template = prompt.get("template")
            if isinstance(template, str):
                prompt["variables"] = sorted(set(VAR_RE.findall(template)))
            elif "variables" not in prompt:
                prompt["variables"] = []
            node["prompt"] = prompt
            if node.get("type") == "agent_stage":
                role = node.get("role")
                if isinstance(role, str) and role and role not in roles:
                    roles[role] = {"needs": ["prompt", "forms"]}
                mode = node.get("mode")
                if mode not in ("plan", "readonly", "edit"):
                    node["mode"] = "readonly"
        flow["roles"] = roles
        return flow

    def save_workflow(self, workflow_id: str, payload: dict) -> dict:
        pkg = self._workflow_pkg(workflow_id)
        flow_in = payload.get("flow")
        if not isinstance(flow_in, dict):
            raise _fail("payload.flow 必须是对象", workflow_id=workflow_id)
        flow = self._sync_flow_shape(flow_in, workflow_id)
        meta = payload.get("meta")
        meta = copy.deepcopy(meta) if isinstance(meta, dict) else {}
        meta["id"] = workflow_id
        meta["updated_at"] = _now_iso()
        files = payload.get("files") if isinstance(payload.get("files"), dict) else {}
        deleted = payload.get("deleted_files") if isinstance(payload.get("deleted_files"), list) else []
        with self._lock:
            # 1) 删除请求的文件（只允许包内路径，拒绝符号链接逃逸）
            for rel in deleted:
                _base, safe, target = _safe_package_target(pkg, str(rel))
                if safe in RESERVED_PACKAGE_FILES:
                    continue
                if target.is_file():
                    target.unlink()
            # 2) 写 prompt/schema 等文本文件
            for rel, content in files.items():
                _base, safe, target = _safe_package_target(pkg, str(rel))
                if safe in RESERVED_PACKAGE_FILES:
                    continue
                if not isinstance(content, str):
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
            # 3) flow.json / meta.json
            (pkg / flowpkg.FLOW_NAME).write_text(_dumps(flow, indent=2) + "\n", encoding="utf-8")
            (pkg / flowpkg.META_NAME).write_text(_dumps(meta, indent=2) + "\n", encoding="utf-8")
            # 4) 重算清单，否则十项校验的 09/10 必然报错
            flowpkg.write_manifest(str(pkg))
            findings = flowpkg.validate(str(pkg))
            validation = _validation_from_findings(findings)
        self._audit("workbench.workflow.saved", {
            "workflow_id": workflow_id,
            "workflow_hash": flowpkg.workflow_hash(str(pkg)),
            "validation_ok": validation["ok"],
            "errors": validation["errors"],
        })
        detail = self._workflow_detail(workflow_id)
        detail["saved"] = True
        detail["validation"] = validation
        return detail

    def _blank_flow(self, wf_id: str, name: str) -> tuple:
        flow = {
            "format": "cafe.flow",
            "format_version": "1.0.0",
            "identity": {
                "id": wf_id,
                "name": name,
                "version": "0.1.0",
                "author": "workbench",
                "created": datetime.now().strftime("%Y-%m-%d"),
                "based_on": None,
            },
            "about": {
                "summary": "在工作台上新建的最小可运行工作流，可直接编辑节点、提示词与端口。",
                "requires": ["项目由工头自动初始化 git 基线", "本机绑定包含 worker 角色"],
                "produces": ["result.md"],
            },
            "globals": {
                "settings": {"hash_algo": "sha256", "output_dir": "runs"},
                "prompts": [
                    {"id": "gp_no_fabricate", "label": "不许编造", "as": "system",
                     "text": "禁止编造任何数字、文献或结论；没有依据就写未知。"},
                ],
                "apply_to": "all",
            },
            "runtime": {"timeout_s": 900, "max_steps": 60},
            "roles": {"worker": {"needs": ["prompt", "forms"]}},
            "nodes": [
                {
                    "id": "n_execute",
                    "type": "agent_stage",
                    "title": "执行任务",
                    "role": "worker",
                    "mode": "readonly",
                    "worktree": False,
                    "harness": None,
                    "prompt": {
                        "template": "请完成下面的任务，并把交付物通过平台提交工具提交：\n\n{{ input.brief }}",
                        "variables": ["input.brief"],
                        "system_file": "prompts/worker.system.md",
                    },
                    "inputs": [
                        {"id": "brief", "type": "text", "label": "任务输入", "from": None},
                    ],
                    "outputs": [
                        {"id": "result", "type": "file", "label": "交付物",
                         "path": "result.md", "required": True},
                    ],
                    "timeout_s": 900,
                    "budget_tokens": 200000,
                }
            ],
        }
        meta = {
            "id": wf_id,
            "category": "自定义",
            "tags": ["工作台新建"],
            "status": "draft",
            "order": 100,
            "featured": False,
            "ui": {"positions": {"n_execute": {"x": 120, "y": 120}}},
        }
        files = {
            "prompts/worker.system.md": (
                "你是工作流里的执行角色。严格按输入完成任务；\n"
                "不要编造没有依据的数据或结论，没有依据就写未知。\n"
                "产物必须调用 submit_artifact 工具提交，纯文字回答不算交付。\n"
            ),
        }
        return flow, meta, files

    def create_workflow(self, payload: dict) -> dict:
        name = str(payload.get("name") or payload.get("id") or "").strip()
        raw_id = payload.get("id") or _slug(name, "workflow-%d" % int(time.time()))
        wf_id = _safe_id(_slug(str(raw_id), "workflow"), "workflow_id")
        template = payload.get("template") or "blank"
        if template not in ("blank", "plan-review", "discussion"):
            raise _fail("未知工作流模板：%r" % (template,), template=template)
        with self._lock:
            target = self.workflows_dir / wf_id
            if target.exists():
                raise _fail("工作流已存在：%s" % wf_id, workflow_id=wf_id)
            if template in ("plan-review", "discussion"):
                src_name = "plan-then-review" if template == "plan-review" else "review-then-fix"
                src = self.repo_root / "examples" / "flow-packages" / src_name
                if src.is_dir():
                    shutil.copytree(
                        src, target,
                        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
                    )
                    flow = json.loads((target / "flow.json").read_text(encoding="utf-8"))
                    flow.setdefault("identity", {})["id"] = wf_id
                    if name:
                        flow["identity"]["name"] = name
                    meta = {}
                    if (target / "meta.json").is_file():
                        try:
                            meta = json.loads((target / "meta.json").read_text(encoding="utf-8"))
                        except Exception:  # noqa: BLE001
                            meta = {}
                    meta["id"] = wf_id
                    if name and not meta.get("name"):
                        meta["name"] = name
                    (target / "flow.json").write_text(_dumps(flow, indent=2) + "\n", encoding="utf-8")
                    (target / "meta.json").write_text(_dumps(meta, indent=2) + "\n", encoding="utf-8")
                    flowpkg.write_manifest(str(target))
                else:
                    template = "blank"
            if template == "blank":
                target.mkdir(parents=True, exist_ok=True)
                flow, meta, files = self._blank_flow(wf_id, name or "未命名工作流")
                (target / "flow.json").write_text(_dumps(flow, indent=2) + "\n", encoding="utf-8")
                (target / "meta.json").write_text(_dumps(meta, indent=2) + "\n", encoding="utf-8")
                for rel, content in files.items():
                    path = target / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(content, encoding="utf-8")
                flowpkg.write_manifest(str(target))
        self._audit("workbench.workflow.created", {"workflow_id": wf_id, "template": template})
        return self._workflow_detail(wf_id)

    def duplicate_workflow(self, workflow_id: str, payload: dict) -> dict:
        src = self._workflow_pkg(workflow_id)
        requested = payload.get("id") or (workflow_id + "-copy")
        new_id = _safe_id(_slug(str(requested), workflow_id + "-copy"), "workflow_id")
        with self._lock:
            if (self.workflows_dir / new_id).exists():
                for i in range(2, 100):
                    candidate = "%s-%d" % (new_id[:56], i)
                    if not (self.workflows_dir / candidate).exists():
                        new_id = candidate
                        break
                else:
                    raise _fail("找不到可用的新工作流 id：%s" % requested)
            target = self.workflows_dir / new_id
            shutil.copytree(
                src, target,
                ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
            )
            flow = json.loads((target / "flow.json").read_text(encoding="utf-8"))
            identity = flow.get("identity") if isinstance(flow.get("identity"), dict) else {}
            identity["id"] = new_id
            if payload.get("name"):
                identity["name"] = str(payload["name"])
            else:
                identity["name"] = "%s（副本）" % (identity.get("name") or workflow_id)
            flow["identity"] = identity
            (target / "flow.json").write_text(_dumps(flow, indent=2) + "\n", encoding="utf-8")
            meta = {}
            if (target / "meta.json").is_file():
                try:
                    meta = json.loads((target / "meta.json").read_text(encoding="utf-8"))
                except Exception:  # noqa: BLE001
                    meta = {}
            meta["id"] = new_id
            meta["name"] = identity["name"]
            (target / "meta.json").write_text(_dumps(meta, indent=2) + "\n", encoding="utf-8")
            flowpkg.write_manifest(str(target))
        self._audit("workbench.workflow.duplicated", {
            "source": workflow_id, "workflow_id": new_id,
        })
        return self._workflow_detail(new_id)

    def delete_workflow(self, workflow_id: str) -> dict:
        pkg = self._workflow_pkg(workflow_id)
        with self._lock:
            target = self.archive_dir / ("%s-%s" % (workflow_id, int(time.time())))
            shutil.move(str(pkg), str(target))
        self._audit("workbench.workflow.archived", {
            "workflow_id": workflow_id, "archive_path": str(target),
        })
        return {"ok": True, "workflow_id": workflow_id, "archived_to": str(target)}

    def validate_workflow(self, workflow_id: str, payload: dict | None = None) -> dict:
        _ = payload or {}
        detail = self._workflow_detail(workflow_id)
        return {
            "ok": detail["validation"]["ok"],
            "workflow_id": workflow_id,
            "validation": detail["validation"],
            "workflow_hash": detail["workflow_hash"],
        }

    def workflow_preflight(self, workflow_id: str, binding_id: str | None = None,
                           allow_unverified: bool = False) -> dict:
        """对工作流做十项校验 + 能力体检（只读，不建 run、不落事件）。"""
        pkg = self._workflow_pkg(workflow_id)
        binding_id = binding_id or "demo"
        if str(binding_id) == "demo":
            binding_path = self._demo_binding_for_workflow(workflow_id)
        else:
            binding_path = self._binding_path(str(binding_id))
        detail = self._workflow_detail(workflow_id)
        from runner import flow as flow_mod
        from runner import preflight as preflight_mod

        unsupported = []
        load_stage = "flow"
        try:
            flow = flow_mod.load_flow(str(pkg))
            unsupported = [
                {"id": node.id, "type": node.type}
                for node in flow_mod.unsupported_nodes(flow)
            ]
            load_stage = "binding"
            bind = load_binding(str(binding_path))
            # 体检是只读操作：用 evaluate 直接拿完整报告，不用会抛异常的 preflight()，
            # 否则能力/闸门拦截会被误标成 flow_invalid，丢失真实 blocked 列表与 checks。
            report = preflight_mod.evaluate(
                flow, bind, profiles_dir=str(self.profiles_dir),
                allow_unverified=bool(allow_unverified),
            )
            payload = preflight_mod.report_payload(report)
            return {
                "ok": bool(payload.get("ok")) and not unsupported,
                "workflow_id": workflow_id,
                "binding_id": binding_id,
                "validation": detail["validation"],
                "preflight": payload,
                "unsupported_nodes": unsupported,
                "runnable": bool(payload.get("ok")) and not unsupported,
                "trust": "data",
            }
        except PlatformError as exc:
            blocked_key = "flow_invalid" if load_stage == "flow" else "binding_invalid"
            return {
                "ok": False,
                "workflow_id": workflow_id,
                "binding_id": binding_id,
                "validation": detail["validation"],
                "preflight": {
                    "ok": False,
                    "blocked": [blocked_key],
                    "checks": [],
                    "downgrades": [],
                    "readonly_tiers": [],
                },
                "unsupported_nodes": unsupported,
                "runnable": False,
                "error": exc.to_dict(),
                "trust": "data",
            }

    # ------------------------------------------------------------------
    # 项目
    # ------------------------------------------------------------------
    def list_projects(self) -> list:
        out = []
        if not self.projects_dir.is_dir():
            return out
        for item in sorted(self.projects_dir.iterdir()):
            if not item.is_dir():
                continue
            state = gitops.detect(item, own_root=True)
            manifest_file = item / gitops.PROJECT_MANIFEST_NAME
            manifest_sha = None
            if manifest_file.is_file():
                try:
                    manifest_doc = json.loads(manifest_file.read_text(encoding="utf-8"))
                    manifest_sha = manifest_doc.get("manifest_sha256")
                except (OSError, ValueError):
                    manifest_sha = None
            out.append({
                "id": item.name,
                "path": str(item),
                "is_git": bool(state.is_repo),
                "clean": bool(state.clean) if state.is_repo else None,
                "head": state.head,
                "branch": state.branch,
                "dirty_paths": list(state.dirty_paths or []),
                "manifest_present": manifest_file.is_file(),
                "manifest_path": gitops.PROJECT_MANIFEST_NAME if manifest_file.is_file() else None,
                "manifest_sha256": manifest_sha,
                "modified_at": datetime.fromtimestamp(item.stat().st_mtime).astimezone().isoformat(timespec="seconds"),
            })
        return out

    def create_project(self, payload: dict) -> dict:
        name = str(payload.get("name") or payload.get("id") or "").strip()
        project_id = _safe_id(_slug(name, "project-%d" % int(time.time())), "project_id")
        target = self.projects_dir / project_id
        if target.exists():
            raise _fail("项目已存在：%s" % project_id, project_id=project_id)
        target.mkdir(parents=True)
        (target / "README.md").write_text(
            "# %s\n\n由 Workbench 创建的项目目录。\n" % (name or project_id),
            encoding="utf-8",
        )
        try:
            baseline = gitops.ensure_baseline(
                str(target), allow_dirty=False, project_id=project_id,
                own_repo_only=True, scan_secrets=True,
            )
            info = {
                "baseline_commit": baseline.baseline_commit,
                "branch": baseline.branch,
                "created_repo": baseline.created_repo,
                "manifest_path": baseline.manifest_path,
                "manifest_sha256": baseline.manifest_sha256,
                "manifest_files": baseline.manifest_files,
            }
        except PlatformError as exc:
            # 项目创建必须 fail-closed：没有 Git 基线 + SHA-256 清单就不算创建成功。
            self._audit("workbench.project.baseline_failed", {
                "project_id": project_id, "error": exc.to_dict(),
            })
            shutil.rmtree(target, ignore_errors=True)
            raise _fail(
                "项目初始化 Git 基线失败：%s" % exc.message,
                project_id=project_id,
                error=exc.to_dict(),
            ) from exc
        self._write_project_anchor(
            project_id, info.get("baseline_commit"), info.get("manifest_sha256")
        )
        self._audit("workbench.project.created", {
            "project_id": project_id,
            "baseline_commit": info.get("baseline_commit"),
            "manifest_sha256": info.get("manifest_sha256"),
            "manifest_files": info.get("manifest_files"),
        })
        return {"ok": True, "project": {
            "id": project_id, "path": str(target), **info,
        }}

    def _project_anchor_path(self, project_id: str) -> Path:
        return self.data_dir / "project_anchors" / ("%s.json" % project_id)

    def _write_project_anchor(self, project_id: str, baseline_commit, manifest_sha256) -> None:
        """把项目基线锚点写到项目仓库之外，防止项目内清单被整体替换。"""
        if not project_id or not baseline_commit or not manifest_sha256:
            return
        anchor = {
            "schema": 1,
            "kind": "model-cafe-project-anchor",
            "project_id": project_id,
            "baseline_commit": baseline_commit,
            "manifest_sha256": manifest_sha256,
            "recorded_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        path = self._project_anchor_path(project_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(_dumps(anchor, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, path)

    def _read_project_anchor(self, project_id: str):
        path = self._project_anchor_path(project_id)
        if not path.is_file():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {"corrupt": True}

    def verify_project(self, project_id: str) -> dict:
        """只读校验项目 Git 基线、PROJECT.sha256.json 与仓库外锚点。"""
        project_dir = self._project_dir(project_id)
        result = gitops.verify_project_manifest(str(project_dir))
        anchor = self._read_project_anchor(project_id)
        anchor_ok = None
        if anchor is not None:
            if anchor.get("corrupt"):
                anchor_ok = False
                result.setdefault("errors", []).append("项目外部锚点文件损坏")
            else:
                anchor_ok = bool(
                    anchor.get("manifest_sha256")
                    and anchor.get("manifest_sha256") == result.get("manifest_sha256")
                )
                if not anchor_ok:
                    result.setdefault("errors", []).append("项目清单与外部锚点不一致")
        result.update({
            "ok": bool(result.get("ok")) and (anchor_ok is not False),
            "project_id": project_id,
            "path": str(project_dir),
            "anchor_ok": anchor_ok,
            "anchor_manifest_sha256": (anchor or {}).get("manifest_sha256") if anchor and not anchor.get("corrupt") else None,
            "anchor_baseline_commit": (anchor or {}).get("baseline_commit") if anchor and not anchor.get("corrupt") else None,
        })
        return result

    def rebaseline_project(self, project_id: str, payload: dict | None = None) -> dict:
        """人类确认后重新基线化项目并刷新外部锚点。需要显式 confirm=true。"""
        payload = payload or {}
        if payload.get("confirm") is not True:
            raise _fail("重新基线化会接受当前工作区差异，必须显式传 confirm=true")
        project_dir = self._project_dir(project_id)
        result = gitops.rebaseline_project(
            str(project_dir),
            project_id=project_id,
            scan_secrets=not bool(payload.get("allow_secrets")),
            allow_secrets=bool(payload.get("allow_secrets")),
        )
        self._write_project_anchor(
            project_id, result.get("baseline_commit"), result.get("manifest_sha256")
        )
        self._audit("workbench.project.rebaselined", {
            "project_id": project_id,
            "baseline_commit": result.get("baseline_commit"),
            "manifest_sha256": result.get("manifest_sha256"),
            "reason": str(payload.get("reason") or "")[:500],
        })
        return result

    def verify_events(self) -> dict:
        """只读核对事件事实库与 JSONL 镜像的一致性。"""
        with self._store() as store:
            result = store.verify()
        result["ok"] = bool(result.get("ok"))
        return result

    # ------------------------------------------------------------------
    # 本机绑定
    # ------------------------------------------------------------------
    def _validate_binding_text(self, text: str) -> dict:
        fd, tmp_name = tempfile.mkstemp(prefix="cafe-wb-bind-", suffix=".toml")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(text)
            try:
                binding = load_binding(tmp_name)
            except PlatformError as exc:
                return {"ok": False, "error": exc.to_dict(), "roles": {}, "assistant": None}
            try:
                assistant = load_assistant_config(tmp_name)
            except PlatformError as exc:
                return {"ok": False, "error": exc.to_dict(), "roles": {}, "assistant": None}
            return {
                "ok": True,
                "roles": {
                    role: {
                        "harness": item.harness,
                        "provider": item.provider,
                        "model": item.model,
                    }
                    for role, item in sorted(binding.roles.items())
                },
                "defaults": binding.defaults,
                "env": binding.env,
                "assistant": assistant,
            }
        finally:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass

    def list_bindings(self) -> list:
        out = []
        if not self.bindings_dir.is_dir():
            return out
        for path in sorted(self.bindings_dir.glob("*.toml")):
            binding_id = path.stem
            if not SAFE_ID_RE.match(binding_id):
                continue
            text = ""
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                pass
            validation = self._validate_binding_text(text) if text else {
                "ok": False, "error": {"message": "空文件"}, "roles": {}, "assistant": None
            }
            out.append({
                "id": binding_id,
                "path": str(path),
                "text": text,
                "validation": {
                    "ok": bool(validation.get("ok")),
                    "error": validation.get("error"),
                },
                "roles": validation.get("roles") or {},
                "assistant": validation.get("assistant"),
                "modified_at": datetime.fromtimestamp(path.stat().st_mtime).astimezone().isoformat(timespec="seconds"),
            })
        return out

    def read_binding(self, binding_id: str) -> dict:
        path = self._binding_path(binding_id)
        text = path.read_text(encoding="utf-8")
        validation = self._validate_binding_text(text)
        return {
            "ok": True,
            "id": binding_id,
            "path": str(path),
            "text": text,
            "validation": validation,
            "modified_at": datetime.fromtimestamp(path.stat().st_mtime).astimezone().isoformat(timespec="seconds"),
        }

    def validate_binding(self, binding_id: str, payload: dict) -> dict:
        _ = self._binding_path(binding_id)
        text = payload.get("text")
        if not isinstance(text, str):
            raise _fail("payload.text 必须是字符串")
        result = self._validate_binding_text(text)
        result["binding_id"] = binding_id
        return result

    def _propose_human_command(self, ctype: str, target: dict, params: dict,
                               expected_revision: str, reason: str,
                               requester_type: str = "workbench",
                               assistant_config=None) -> dict:
        request = {
            "command_id": new_id("command"),
            "type": ctype,
            "target": target,
            "params": params,
            "expected_revision": expected_revision,
            "requester": {"type": requester_type, "id": "human-ui"},
            "dry_run": False,
            "reason": reason if isinstance(reason, str) and reason else "从 Workbench 发起",
        }
        while True:
            with self._store() as store:
                control = ControlPlane(store, self.data_dir, assistant_config=assistant_config)
                try:
                    return control.propose(request)
                finally:
                    control.close_thread_resources()

    def apply_binding(self, binding_id: str, payload: dict) -> dict:
        path = self._binding_path(binding_id)
        new_text = payload.get("new_text")
        if not isinstance(new_text, str):
            raise _fail("payload.new_text 必须是字符串")
        validation = self._validate_binding_text(new_text)
        if not validation.get("ok"):
            raise _fail(
                "新绑定内容解析不了，未生成命令：%s"
                % ((validation.get("error") or {}).get("message") or "未知错误"),
                validation=validation,
            )
        with self._store() as store:
            reader = RevisionReader(store, self.data_dir)
            revision = reader.binding_revision(str(path))
        outcome = self._propose_human_command(
            "binding.apply_update",
            {"kind": "binding", "id": str(path)},
            {"binding_path": str(path), "new_text": new_text},
            revision,
            payload.get("reason") or "Workbench 编辑本机绑定",
        )
        return {"ok": True, "proposal": outcome, "binding_id": binding_id}

    # ------------------------------------------------------------------
    # 运行与命令
    # ------------------------------------------------------------------
    def _query_tools(self, store) -> QueryTools:
        return QueryTools(store, self.data_dir, self.profiles_dir)

    def list_runs(self, limit: int = 100) -> list:
        limit = max(1, min(int(limit or 100), 500))
        with self._store() as store:
            q = self._query_tools(store)
            try:
                rows = q.list_runs({"limit": limit}).get("runs") or []
            except PlatformError:
                return []
            agents = q.list_agents({"limit": 500}).get("agents") or []
        workflows = {w["id"]: w for w in self.list_workflows()}
        active_by_run = {}
        for agent in agents:
            run_id = agent.get("run_id")
            if not run_id:
                continue
            state = agent.get("state")
            if state not in ("ended",):
                active_by_run[run_id] = active_by_run.get(run_id, 0) + 1
        out = []
        for row in rows:
            item = dict(row)
            item["workflow_name"] = (workflows.get(row.get("workflow_id")) or {}).get("name") or row.get("workflow_id")
            item["project_name"] = Path(row.get("project") or "").name
            item["active_agents"] = active_by_run.get(row.get("run_id"), 0)
            out.append(item)
        out.reverse()
        return out

    def get_run(self, run_id: str) -> dict:
        run_id = str(run_id or "").strip()
        if not run_id:
            raise _fail("run_id 不能为空")
        with self._store() as store:
            q = self._query_tools(store)
            base = q.get_run(run_id)
            agents = q.list_agents({"run_id": run_id, "limit": 500}).get("agents") or []
            stage_details = []
            for stage in base.get("stages") or []:
                try:
                    stage_details.append(q.get_stage(stage["stage_id"]))
                except PlatformError:
                    stage_details.append({"stage": stage, "attempts": [], "artifacts": [],
                                          "gate_verdict": "none", "readonly": {}})
            events = [event.to_dict() for event in store.read_run(run_id)]
            commands = CommandStore(store).list_commands(limit=500)
        run_dir = self.data_dir / "runs" / run_id
        run_json = None
        run_json_path = run_dir / "run.json"
        if run_json_path.is_file():
            try:
                run_json = json.loads(run_json_path.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                run_json = None
        related_commands = []
        for command in commands:
            params = command.get("params") or {}
            result = command.get("result") or {}
            target = command.get("target") or {}
            if (
                target.get("id") == run_id
                or params.get("run_id") == run_id
                or (isinstance(result, dict) and result.get("run_id") == run_id)
            ):
                related_commands.append(command)
        base.update({
            "ok": True,
            "run_id": run_id,
            "run_dir": str(run_dir),
            "run_json": run_json,
            "items": stage_details,
            "agents": agents,
            "events": events,
            "event_count": len(events),
            "related_commands": related_commands[-30:],
        })
        return base

    def read_events(self, *, after: int = 0, run_id: str | None = None,
                    types: list | None = None, limit: int = 500) -> dict:
        try:
            after = max(0, int(after or 0))
        except (TypeError, ValueError):
            after = 0
        limit = max(1, min(int(limit or 500), 2000))
        wanted = set(types or []) if types else None
        with self._store() as store:
            if run_id:
                rows = store.read_run(run_id, after_seq=after)
            else:
                rows = store.read(after_seq=after, limit=limit * 4)
        events = []
        high = after
        for event in rows:
            if event.seq > high:
                high = event.seq
            if wanted and event.type not in wanted:
                continue
            events.append(event.to_dict())
            if len(events) >= limit:
                break
        return {
            "ok": True,
            "events": events,
            "count": len(events),
            "next_after": events[-1]["seq"] if events else high,
            "last_seq": high,
        }

    def event_stats(self) -> dict:
        with self._store() as store:
            last = store.last_seq()
            events = store.read(0, limit=min(max(last, 1), 5000))
        counts = {}
        actor_counts = {}
        for event in events:
            counts[event.type] = counts.get(event.type, 0) + 1
            actor = (event.actor or {}).get("type") or "unknown"
            actor_counts[actor] = actor_counts.get(actor, 0) + 1
        return {
            "ok": True,
            "total_events": last,
            "sampled": len(events),
            "types": dict(sorted(counts.items(), key=lambda item: (-item[1], item[0]))),
            "actors": actor_counts,
        }

    def list_agents(self) -> list:
        with self._store() as store:
            q = self._query_tools(store)
            try:
                agents = q.list_agents({"limit": 500}).get("agents") or []
            except PlatformError:
                return []
        agents.reverse()
        return agents

    def get_agent(self, agent_id: str) -> dict:
        with self._store() as store:
            q = self._query_tools(store)
            return q.get_agent(agent_id)

    def get_stage(self, stage_id: str) -> dict:
        with self._store() as store:
            q = self._query_tools(store)
            return q.get_stage(stage_id)

    def get_artifact_content(self, artifact_id: str, payload: dict | None = None) -> dict:
        payload = payload or {}
        raw_start = payload.get("start", 0)
        raw_length = payload.get("length", 16384)

        def _int_arg(name, default, value):
            if value is None or value == "":
                return default
            if isinstance(value, bool):
                raise _fail("%s 必须是整数" % name, **{name: value})
            try:
                return int(value)
            except (TypeError, ValueError) as exc:
                raise _fail("%s 必须是整数" % name, **{name: value}) from exc

        start = _int_arg("start", 0, raw_start)
        length = _int_arg("length", 16384, raw_length)
        with self._store() as store:
            q = self._query_tools(store)
            meta = q.get_artifact_metadata(artifact_id)
            excerpt = q.read_artifact_excerpt(
                artifact_id,
                start=start,
                length=length,
            )
        return {"ok": True, "meta": meta, "excerpt": excerpt}

    def _write_demo_binding(self, target: Path, roles) -> Path:
        lines = [
            "# Workbench 自动生成的离线演练绑定（所有角色 -> demo）。",
            "schema = 1",
            "",
            "[defaults]",
            "timeout_s = 120",
            "max_steps = 20",
            'worktree_root = "%s"' % (self.data_dir / "worktrees"),
            "",
        ]
        for role in sorted(roles or {}):
            if not isinstance(role, str) or not re.match(r"^[A-Za-z0-9_-]+$", role):
                continue
            lines += ["[bind.%s]" % role, 'harness = "demo"', ""]
        lines += [
            "[assistant]",
            "enabled = true",
            'name = "workbench-helper"',
            'allow_commands = ["run.validate", "binding.propose_update", "run.start", "run.cancel", "binding.apply_update", "agent.send_guidance"]',
            "",
        ]
        target = Path(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(lines), encoding="utf-8")
        return target

    def _demo_binding_for_workflow(self, workflow_id: str) -> Path:
        pkg = self._workflow_pkg(workflow_id)
        flow = json.loads((pkg / "flow.json").read_text(encoding="utf-8"))
        roles = flow.get("roles") if isinstance(flow.get("roles"), dict) else {}
        return self._write_demo_binding(
            self._generate_dir / ("%s-demo.toml" % workflow_id), roles
        )

    def _demo_trial(self, pkg: Path) -> dict:
        """离线演练模式下的只读试跑：复用 trial.py 的裁剪逻辑，但注入演练产物。"""
        from share import trial as trial_mod
        from runner.runner import run_workflow

        flow_doc = trial_mod._load_flow_doc(pkg)
        node = trial_mod._pick_readonly_node(flow_doc)
        if node is None:
            raise _fail(
                "包里没有 mode 为 readonly 的节点，试跑只跑只读阶段、不会改成跑写阶段",
                pkg=str(pkg),
            )
        scratch = Path(tempfile.mkdtemp(prefix="wb-demo-trial-", dir=str(self.imports_dir)))
        project = scratch / "project"
        data = scratch / "data"
        project.mkdir(parents=True, exist_ok=True)
        data.mkdir(parents=True, exist_ok=True)
        trimmed = trial_mod._build_trimmed_package(pkg, node, scratch / "pkg")
        roles = flow_doc.get("roles") if isinstance(flow_doc.get("roles"), dict) else {}
        binding_path = self._write_demo_binding(scratch / "demo.toml", roles)
        inputs = {}
        for port in node.get("inputs") or []:
            if isinstance(port, dict) and port.get("id"):
                inputs[str(port["id"])] = "（试跑占位输入）"
        harness_env = {"CAFE_DEMO_OUTPUTS": _dumps(_demo_outputs_for_package(trimmed))}
        failure = None
        failure_message = None
        next_step = None
        ok = False
        stage_id = None
        artifact_ids = []
        try:
            result = run_workflow(
                flow_pkg=str(trimmed), project=str(project), data_dir=str(data),
                binding_path=str(binding_path), profiles_dir=str(self.profiles_dir),
                inputs=inputs, max_stages=1, harness_env=harness_env,
            )
            ok = not (isinstance(result, dict) and result.get("ok") is False)
            stages = result.get("stages") or []
            if stages:
                stage_id = stages[0].get("stage_id")
                artifact_ids = [a.get("artifact_id") for a in (stages[0].get("artifacts") or [])]
        except PlatformError as exc:
            failure = exc.category.value
            failure_message = exc.message
            next_step = "看失败分类，由人决定是否修正后重试"
        except Exception as exc:  # noqa: BLE001
            failure = "unknown"
            failure_message = "%s: %s" % (type(exc).__name__, exc)
            next_step = "stop"
        return {
            "ok": bool(ok),
            "stage_id": stage_id,
            "artifact_ids": list(artifact_ids),
            "failure": failure,
            "next_step": next_step,
            "failure_message": failure_message,
            "work_root": str(scratch),
            "report": {
                "ok": True,
                "roles": [{"role": node.get("role"), "status": "pass"}],
            },
            "simulated": True,
        }

    def _prepare_run_params(self, payload: dict) -> dict:
        workflow_id = payload.get("workflow_id")
        if not workflow_id:
            raise _fail("缺少 workflow_id")
        pkg = self._workflow_pkg(str(workflow_id))
        project_id = payload.get("project_id") or "default"
        project_dir = self._project_dir(str(project_id))
        mode = str(payload.get("mode") or "real").lower()
        if mode == "demo":
            binding_path = self._demo_binding_for_workflow(str(workflow_id))
        else:
            binding_id = payload.get("binding_id")
            if not binding_id:
                raise _fail("真实运行需要选择本机绑定 binding_id")
            binding_path = self._binding_path(str(binding_id))
        inputs = payload.get("inputs") if isinstance(payload.get("inputs"), dict) else {}
        clean_inputs = {str(k): str(v) for k, v in inputs.items()}
        harness_env = {}
        if mode == "demo":
            harness_env = {
                "CAFE_DEMO_OUTPUTS": _dumps(_demo_outputs_for_package(pkg)),
                "CAFE_DEMO_MODE": "1",
            }
        params = {
            "flow_pkg": str(pkg),
            "project": str(project_dir),
            "data_dir": str(self.data_dir),
            "binding_path": str(binding_path),
            "profiles_dir": str(self.profiles_dir),
            "allow_dirty": bool(payload.get("allow_dirty", False)),
            "allow_unverified": bool(payload.get("allow_unverified", False)),
            "inputs": clean_inputs,
        }
        max_stages = payload.get("max_stages")
        if max_stages not in (None, ""):
            params["max_stages"] = int(max_stages)
        if harness_env:
            params["harness_env"] = harness_env
        return {
            "workflow_id": str(workflow_id),
            "pkg": pkg,
            "binding_path": binding_path,
            "params": params,
            "mode": mode,
            "project_id": str(project_id),
        }

    def run_validate(self, payload: dict) -> dict:
        prepared = self._prepare_run_params(payload)
        with self._store() as store:
            reader = RevisionReader(store, self.data_dir)
            revision = reader.workflow_revision(str(prepared["pkg"]), str(prepared["binding_path"]))
        # run.validate 的参数白名单只有四项：不能把 run.start 的 data_dir /
        # harness_env 等塞进来，否则 CommandStore 会按 invalid_params 拒绝。
        validate_params = {
            key: prepared["params"][key]
            for key in ("flow_pkg", "project", "binding_path", "profiles_dir")
            if key in prepared["params"]
        }
        outcome = self._propose_human_command(
            "run.validate",
            {"kind": "workflow", "id": prepared["workflow_id"]},
            validate_params,
            revision,
            payload.get("reason") or "Workbench 运行前体检",
        )
        command = outcome.get("command") or {}
        result = command.get("result") if isinstance(command, dict) else None
        error = command.get("error") if isinstance(command, dict) else None
        return {
            "ok": bool(outcome.get("ok")) and command.get("state") == "executed",
            "outcome": outcome,
            "command": command,
            "result": result,
            "error": error,
            "workflow_id": prepared["workflow_id"],
            "mode": prepared["mode"],
        }

    def start_run(self, payload: dict) -> dict:
        prepared = self._prepare_run_params(payload)
        with self._store() as store:
            reader = RevisionReader(store, self.data_dir)
            revision = reader.workflow_revision(str(prepared["pkg"]), str(prepared["binding_path"]))
        outcome = self._propose_human_command(
            "run.start",
            {"kind": "workflow", "id": prepared["workflow_id"]},
            prepared["params"],
            revision,
            payload.get("reason") or "从 Workbench 发起运行",
        )
        return {
            "ok": bool(outcome.get("ok")),
            "mode": prepared["mode"],
            "workflow_id": prepared["workflow_id"],
            "project_id": prepared["project_id"],
            "proposal": outcome,
            "command": outcome.get("command"),
            "approval": outcome.get("approval"),
        }

    def list_approvals(self) -> dict:
        with self._store() as store:
            q = self._query_tools(store)
            pending = q.list_pending_approvals().get("approvals") or []
            enriched = []
            for item in pending:
                command_id = item.get("command_id")
                command = None
                history = []
                if command_id:
                    try:
                        view = q.get_command(command_id)
                        command = view.get("command")
                        history = view.get("history") or []
                    except PlatformError:
                        pass
                enriched.append({
                    **item,
                    "command": command,
                    "history": history,
                })
            approved_commands = [
                cmd for cmd in CommandStore(store).list_commands(states=["approved"], limit=200)
            ]
        return {
            "ok": True,
            "approvals": enriched,
            "approved_commands": approved_commands,
            "count": len(enriched),
        }

    def list_commands(self, limit: int = 100) -> dict:
        with self._store() as store:
            commands = CommandStore(store).list_commands(limit=max(1, min(int(limit or 100), 500)))
        commands.reverse()
        return {"ok": True, "commands": commands, "count": len(commands)}

    def get_command(self, command_id: str) -> dict:
        with self._store() as store:
            q = self._query_tools(store)
            return q.get_command(command_id)

    def approve(self, approval_id: str, payload: dict) -> dict:
        execute = bool(payload.get("execute", False))
        actor = {"type": "human", "id": str(payload.get("actor_id") or self.actor_id)}
        with self._store() as store:
            control = ControlPlane(store, self.data_dir)
            try:
                result = control.approve(approval_id, actor=actor)
                execution = None
                if result.get("ok") and execute:
                    command = result.get("command") or {}
                    command_id = command.get("command_id")
                    if command_id:
                        execution = control.execute(command_id)
                if execution is not None:
                    result = dict(result)
                    result["execution"] = execution
                return result
            finally:
                control.close_thread_resources()

    def reject(self, approval_id: str, payload: dict) -> dict:
        actor = {"type": "human", "id": str(payload.get("actor_id") or self.actor_id)}
        with self._store() as store:
            control = ControlPlane(store, self.data_dir)
            try:
                return control.reject(approval_id, actor=actor)
            finally:
                control.close_thread_resources()

    def execute_command(self, command_id: str) -> dict:
        with self._store() as store:
            control = ControlPlane(store, self.data_dir)
            try:
                return control.execute(command_id)
            finally:
                control.close_thread_resources()

    def cancel_command(self, command_id: str, payload: dict) -> dict:
        actor = {"type": "human", "id": str(payload.get("actor_id") or self.actor_id)}
        with self._store() as store:
            control = ControlPlane(store, self.data_dir)
            try:
                return control.cancel_command(command_id, actor=actor)
            finally:
                control.close_thread_resources()

    def cancel_run(self, run_id: str, payload: dict) -> dict:
        with self._store() as store:
            reader = RevisionReader(store, self.data_dir)
            revision = reader.run_revision(run_id)
        outcome = self._propose_human_command(
            "run.cancel",
            {"kind": "run", "id": run_id},
            {"reason": str(payload.get("reason") or "从 Workbench 请求取消")},
            revision,
            payload.get("reason") or "请求取消运行",
        )
        return {"ok": True, "proposal": outcome, "command": outcome.get("command"),
                "approval": outcome.get("approval")}

    def send_guidance(self, run_id: str, payload: dict) -> dict:
        text = str(payload.get("text") or "").strip()
        if not text:
            raise _fail("指导文本不能为空")
        with self._store() as store:
            reader = RevisionReader(store, self.data_dir)
            revision = reader.run_revision(run_id)
        params = {"run_id": run_id, "text": text}
        if payload.get("stage_id"):
            params["stage_id"] = str(payload["stage_id"])
        outcome = self._propose_human_command(
            "agent.send_guidance",
            {"kind": "run", "id": run_id},
            params,
            revision,
            payload.get("reason") or "人类向工作流发送指导",
        )
        return {"ok": True, "proposal": outcome, "command": outcome.get("command"),
                "approval": outcome.get("approval")}

    # ------------------------------------------------------------------
    # 分享包：导出 / 导入体检 / 安装
    # ------------------------------------------------------------------
    def _make_zip(self, folder: Path, zip_path: Path) -> int:
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        count = 0
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED,
                             compresslevel=6) as zf:
            for path in sorted(folder.rglob("*")):
                if not path.is_file():
                    continue
                arc = str(Path(folder.name) / path.relative_to(folder))
                zf.write(path, arc)
                count += 1
        return count

    def export_workflow(self, payload: dict) -> dict:
        workflow_id = _safe_id(str(payload.get("workflow_id") or ""), "workflow_id")
        pkg = self._workflow_pkg(workflow_id)
        raw_name = payload.get("name") or ("%s-share" % workflow_id)
        name = _safe_id(_slug(str(raw_name), "%s-share" % workflow_id), "导出目录名")
        out = self.exports_dir / name
        if out.exists():
            name = "%s-%s" % (name[:52], time.strftime("%H%M%S"))
            out = self.exports_dir / name
        with self._store() as store:
            result = export_package(
                str(pkg), str(out), events=store, git=bool(payload.get("git", False))
            )
        zip_path = self.exports_dir / "_downloads" / (name + ".zip")
        file_count = self._make_zip(out, zip_path)
        result = dict(result)
        result["ok"] = True
        result["zip_path"] = str(zip_path)
        result["zip_files"] = file_count
        result["download_url"] = "/api/exports/%s/download" % name
        result["export_dir"] = str(out)
        return result

    def list_exports(self) -> list:
        out = []
        if not self.exports_dir.is_dir():
            return out
        for item in sorted(self.exports_dir.iterdir()):
            if not item.is_dir() or item.name.startswith("_"):
                continue
            meta_path = item / "meta.json"
            if not meta_path.is_file():
                continue
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                meta = {}
            zip_path = self.exports_dir / "_downloads" / (item.name + ".zip")
            out.append({
                "name": item.name,
                "path": str(item),
                "workflow_id": meta.get("source_workflow_id") or meta.get("id"),
                "exported_at": meta.get("exported_at"),
                "format": meta.get("format"),
                "format_version": meta.get("format_version"),
                "has_zip": zip_path.is_file(),
                "download_url": "/api/exports/%s/download" % item.name if zip_path.is_file() else None,
                "size_bytes": sum(p.stat().st_size for p in item.rglob("*") if p.is_file()),
            })
        return out

    def export_zip_path(self, name: str) -> Path:
        name = _safe_id(name, "导出名")
        folder = self.exports_dir / name
        if not folder.is_dir():
            raise _fail("导出包不存在：%s" % name, export=name)
        zip_path = self.exports_dir / "_downloads" / (name + ".zip")
        if not zip_path.is_file():
            self._make_zip(folder, zip_path)
        return zip_path

    def _resolve_import_path(self, raw_path: str) -> Path:
        path = Path(str(raw_path)).expanduser()
        if not path.is_absolute():
            path = self.imports_dir / path
        path = path.resolve()
        if not path.exists():
            raise _fail("导入对象不存在：%s" % path, path=str(path))
        return path

    def upload_import(self, payload: dict) -> dict:
        filename = str(payload.get("filename") or "import.zip")
        raw = payload.get("data_base64")
        if not isinstance(raw, str) or not raw:
            raise _fail("缺少 data_base64")
        try:
            data = base64.b64decode(raw)
        except Exception as exc:  # noqa: BLE001
            raise _fail("上传内容不是合法 base64：%s" % exc) from exc
        if len(data) > 20 * 1024 * 1024:
            raise _fail("上传包超过 20 MiB 上限", size=len(data))
        safe_stem = _slug(Path(filename).stem, "import-%d" % int(time.time()))
        stamp = time.strftime("%Y%m%d-%H%M%S")
        target_root = self.imports_dir / ("%s-%s" % (safe_stem, stamp))
        target_root.mkdir(parents=True, exist_ok=False)
        lower = filename.lower()
        if lower.endswith(".zip"):
            try:
                extracted_total = 0
                actual_total = 0
                limit = 80 * 1024 * 1024
                with zipfile.ZipFile(io_bytes(data)) as zf:
                    for info in zf.infolist():
                        name = info.filename.replace("\\", "/")
                        if name.startswith("/") or ".." in Path(name).parts or (
                            len(name) > 1 and name[1] == ":"
                        ):
                            raise _fail("压缩包里有越界路径：%r" % info.filename)
                        if info.is_dir():
                            continue
                        # 先按目录声明做快速估算，再按实际解压字节硬限制（防伪造 file_size）。
                        extracted_total += int(info.file_size or 0)
                        if extracted_total > limit:
                            raise _fail("解包后超过 80 MiB 上限，已拒绝", size=extracted_total)
                        dest = target_root / name
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        with zf.open(info) as src, open(dest, "wb") as dst:
                            while True:
                                chunk = src.read(1024 * 256)
                                if not chunk:
                                    break
                                actual_total += len(chunk)
                                if actual_total > limit:
                                    raise _fail(
                                        "解包实际字节超过 80 MiB 上限，已拒绝",
                                        size=actual_total,
                                    )
                                dst.write(chunk)
            except zipfile.BadZipFile as exc:
                shutil.rmtree(target_root, ignore_errors=True)
                raise _fail("上传的不是合法 zip 包：%s" % exc) from exc
            except Exception:
                shutil.rmtree(target_root, ignore_errors=True)
                raise
        else:
            shutil.rmtree(target_root, ignore_errors=True)
            raise _fail("目前只支持上传 .zip 分享包；也可以在右侧输入服务器本地路径")
        # 若 zip 只有一个顶层目录且其中有 flow.json，认出真正的包根。
        package = target_root
        children = [p for p in target_root.iterdir() if not p.name.startswith("__MACOSX")]
        if len(children) == 1 and children[0].is_dir():
            if (children[0] / flowpkg.FLOW_NAME).is_file() or (children[0] / "flow.platform.toml").is_file():
                package = children[0]
        return {
            "ok": True,
            "filename": filename,
            "path": str(package),
            "upload_root": str(target_root),
        }

    def list_imports(self) -> list:
        out = []
        if not self.imports_dir.is_dir():
            return out
        for item in sorted(self.imports_dir.iterdir()):
            if not item.is_dir() or item.name.startswith("."):
                continue
            pkg = item
            flow_path = item / flowpkg.FLOW_NAME
            if not flow_path.is_file():
                # 单顶层目录
                kids = [p for p in item.iterdir() if p.is_dir()]
                if len(kids) == 1 and (kids[0] / flowpkg.FLOW_NAME).is_file():
                    pkg = kids[0]
                    flow_path = pkg / flowpkg.FLOW_NAME
            if not flow_path.is_file():
                continue
            name = pkg.name
            try:
                flow = json.loads(flow_path.read_text(encoding="utf-8"))
                name = (flow.get("identity") or {}).get("name") or pkg.name
            except Exception:  # noqa: BLE001
                pass
            out.append({
                "id": item.name,
                "name": name,
                "path": str(pkg),
                "modified_at": datetime.fromtimestamp(pkg.stat().st_mtime).astimezone().isoformat(timespec="seconds"),
            })
        return out

    def import_inspect(self, payload: dict) -> dict:
        raw_path = payload.get("path")
        if not raw_path:
            raise _fail("缺少导入对象 path")
        pkg = self._resolve_import_path(str(raw_path))
        binding_id = payload.get("binding_id")
        binding_path = None
        if binding_id:
            binding_path = str(self._binding_path(str(binding_id)))
        with self._store() as store:
            report = build_report(
                pkg, profiles_dir=self.profiles_dir,
                binding_path=binding_path, events=store,
            )
        trial_result = None
        if payload.get("trial"):
            if not binding_id:
                binding_id = "demo"
            if str(binding_id) == "demo":
                try:
                    trial_result = self._demo_trial(pkg)
                except PlatformError as exc:
                    trial_result = {
                        "ok": False,
                        "failure": exc.category.value,
                        "failure_message": exc.message,
                        "next_step": "先修正体检或绑定，再试跑",
                        "details": exc.details,
                    }
            else:
                binding_path = str(self._binding_path(str(binding_id)))
                try:
                    trial_result = trial_package(
                        pkg, binding_path=binding_path,
                        profiles_dir=str(self.profiles_dir),
                    )
                except PlatformError as exc:
                    trial_result = {
                        "ok": False,
                        "failure": exc.category.value,
                        "failure_message": exc.message,
                        "next_step": "先修正体检或绑定，再试跑",
                        "details": exc.details,
                    }
        return {
            "ok": bool(report.get("ok")),
            "path": str(pkg),
            "binding_id": binding_id,
            "report": report,
            "trial": trial_result,
            "trust": "data",
        }

    def import_install(self, payload: dict) -> dict:
        raw_path = payload.get("path")
        if not raw_path:
            raise _fail("缺少导入对象 path")
        src = self._resolve_import_path(str(raw_path))
        if src.is_file():
            raise _fail("安装需要目录形态的工作流包（zip 上传会自动解包）")
        findings = flowpkg.validate(str(src))
        errors = [f for f in findings if f.level == "ERROR"]
        if errors:
            raise _fail(
                "工作流包未通过十项校验，不能安装：%s"
                % "；".join(str(item) for item in errors[:5]),
                findings=_finding_views(findings),
            )
        flow = json.loads((src / flowpkg.FLOW_NAME).read_text(encoding="utf-8"))
        identity = flow.get("identity") if isinstance(flow.get("identity"), dict) else {}
        desired = payload.get("name") or identity.get("id") or src.name
        new_id = _safe_id(_slug(str(desired), src.name), "workflow_id")
        with self._lock:
            target = self.workflows_dir / new_id
            if target.exists():
                for i in range(2, 100):
                    candidate = "%s-%d" % (new_id[:56], i)
                    if not (self.workflows_dir / candidate).exists():
                        new_id = candidate
                        target = self.workflows_dir / new_id
                        break
                else:
                    raise _fail("工作流 id 冲突，找不到可用名：%s" % new_id)
            shutil.copytree(
                src, target,
                ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
            )
            identity["id"] = new_id
            flow["identity"] = identity
            (target / flowpkg.FLOW_NAME).write_text(_dumps(flow, indent=2) + "\n", encoding="utf-8")
            meta = {}
            meta_path = target / flowpkg.META_NAME
            if meta_path.is_file():
                try:
                    meta = json.loads(meta_path.read_text(encoding="utf-8"))
                except Exception:  # noqa: BLE001
                    meta = {}
            meta["id"] = new_id
            meta_path.write_text(_dumps(meta, indent=2) + "\n", encoding="utf-8")
            flowpkg.write_manifest(str(target))
        self._audit("share.installed", {
            "source": str(src), "workflow_id": new_id,
        })
        detail = self._workflow_detail(new_id)
        detail["installed"] = True
        return detail

    # ------------------------------------------------------------------
    # Harness / 模型目录与角色绑定配置
    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # 本机 harness 优先探测：原厂配置读取 + 模型自动获取
    # ------------------------------------------------------------------
    @staticmethod
    def _local_provider(pid, label=None, *, base_url=None, models=None,
                        model_names=None, auth="none", api_key_env=None,
                        source=None, enabled=True, api_key=None, notes=None,
                        auth_header="bearer"):
        return {
            "id": str(pid),
            "label": label or str(pid),
            "base_url": _sanitize_local_base_url(base_url),
            "models": _unique_strs(models or []),
            "model_names": dict(model_names or {}),
            "auth": auth or "none",
            "auth_header": auth_header,
            "api_key_env": api_key_env or None,
            "source": source,
            "enabled": bool(enabled),
            "notes": list(notes or []),
            # 只在进程内存里用于可选的模型探测，_public 时会剔除。
            "_api_key": api_key if isinstance(api_key, str) and api_key.strip() else None,
        }

    def _discover_kimi_local_internal(self):
        home = Path.home()
        explicit = os.environ.get("CAFE_KIMI_CONFIG")
        # Kimi Code 2.10.0+ 的数据目录是 KIMI_CODE_HOME 或 ~/.kimi-code；
        # 旧版目录 ~/.kimi 继续兼容。显式 CAFE_KIMI_CONFIG 优先级最高。
        kimi_code_home = Path(
            os.environ.get("KIMI_CODE_HOME") or (home / ".kimi-code")
        ).expanduser()
        candidate_paths = []
        if explicit:
            candidate_paths.append(Path(explicit).expanduser())
        else:
            for candidate in (
                kimi_code_home / "config.toml",
                home / ".kimi-code" / "config.toml",
                home / ".kimi" / "config.toml",
            ):
                if candidate not in candidate_paths:
                    candidate_paths.append(candidate)
        path = next((p for p in candidate_paths if p.is_file()), candidate_paths[0])
        sources = []
        providers = []
        all_models = []
        default_model = None
        data = {}
        if path.is_file():
            sources.append(_display_local_path(path))
            try:
                data = tomllib.loads(path.read_text(encoding="utf-8", errors="replace"))
            except Exception:  # noqa: BLE001
                data = {}
        models_table = data.get("models") if isinstance(data.get("models"), dict) else {}
        prov_table = data.get("providers") if isinstance(data.get("providers"), dict) else {}
        default_model = data.get("default_model") if isinstance(data.get("default_model"), str) else None
        all_models.extend(str(k) for k in models_table.keys())
        for pid, pconf in prov_table.items():
            if not isinstance(pconf, dict):
                continue
            pmodels, pnames = [], {}
            for mid, spec in models_table.items():
                if not isinstance(spec, dict):
                    continue
                sprov = str(spec.get("provider") or "")
                if sprov == str(pid) or (not sprov and len(prov_table) == 1):
                    pmodels.append(str(mid))
                    pnames[str(mid)] = str(spec.get("model") or mid)
            if len(prov_table) == 1 and not pmodels:
                pmodels = [str(m) for m in models_table.keys()]
            api_key = pconf.get("api_key") if isinstance(pconf.get("api_key"), str) else None
            oauth = isinstance(pconf.get("oauth"), dict)
            auth = "oauth" if oauth else ("config_file" if api_key else "none")
            base_url = pconf.get("base_url") if isinstance(pconf.get("base_url"), str) else None
            providers.append(self._local_provider(
                pid, pid, base_url=base_url, models=pmodels, model_names=pnames,
                auth=auth, source=sources[-1] if sources else None, api_key=api_key,
            ))
        cred_candidates = (
            kimi_code_home / "credentials" / "kimi-code.json",
            home / ".kimi-code" / "credentials" / "kimi-code.json",
            home / ".kimi" / "credentials" / "kimi-code.json",
        )
        cred = next((p for p in cred_candidates if p.is_file()), cred_candidates[0])
        if cred.is_file() and not sources:
            sources.append(_display_local_path(cred))
        if not providers and all_models:
            providers.append(self._local_provider(
                "kimi-code", "kimi-code", models=all_models, auth="file_auth",
                source=sources[0] if sources else None,
            ))
        return {
            "configured": bool(providers or all_models or cred.is_file()),
            "sources": sources,
            "providers": providers,
            "models": _unique_strs(all_models),
            "default_model": default_model,
            "preferred_for": ["kimi"],
            "notes": [] if providers else (["发现 Kimi 凭据，但未找到可读的模型配置"] if cred.is_file() else []),
        }

    def _discover_zcode_local_internal(self):
        home = Path.home()
        path = Path(os.environ.get("CAFE_ZCODE_PROVIDER_CONFIG")
                    or (home / ".zcode" / "v2" / "provider_config.json")).expanduser()
        sources = []
        providers = []
        all_models = []
        default_model = None
        if not path.is_file():
            return {"configured": False, "sources": [], "providers": [], "models": [],
                    "default_model": None, "preferred_for": ["glm"], "notes": []}
        sources.append(_display_local_path(path))
        try:
            data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        except Exception:  # noqa: BLE001
            data = {}
        cfg = data.get("config") if isinstance(data.get("config"), dict) else {}
        rules = ((cfg.get("providerConfigRules") or {}).get("providerRules")
                 if isinstance(cfg.get("providerConfigRules"), dict) else None) or []
        model_rules = ((cfg.get("modelConfigRules") or {}).get("providerModelRules")
                       if isinstance(cfg.get("modelConfigRules"), dict) else None) or []
        for rule in rules:
            if not isinstance(rule, dict):
                continue
            pid = str(rule.get("providerId") or "").strip()
            if not pid:
                continue
            pconf = rule.get("config") if isinstance(rule.get("config"), dict) else {}
            access = pconf.get("access") if isinstance(pconf.get("access"), dict) else {}
            api_key = access.get("apiKey") if isinstance(access.get("apiKey"), str) else None
            models = []
            for key in ("modelOrder", "personalModelIds"):
                val = pconf.get(key)
                if isinstance(val, list):
                    models.extend(str(x) for x in val if isinstance(x, str))
            for mr in model_rules:
                if not isinstance(mr, dict):
                    continue
                if str(mr.get("providerId") or "") == pid:
                    mr_cfg = mr.get("config") if isinstance(mr.get("config"), dict) else {}
                    if mr_cfg.get("enabled") is False:
                        continue
                    if isinstance(mr.get("modelId"), str):
                        models.append(mr["modelId"])
            models = _unique_strs(models)
            all_models.extend(models)
            base_url = pconf.get("baseUrl") or pconf.get("base_url")
            if not base_url and isinstance(pconf.get("api"), dict):
                base_url = pconf["api"].get("baseUrl") or pconf["api"].get("base_url")
            enabled = rule.get("enabled") is not False
            providers.append(self._local_provider(
                pid, rule.get("providerName") or pid, base_url=base_url,
                models=models, auth=("config_file" if api_key else "none"),
                source=sources[0], enabled=enabled, api_key=api_key,
            ))
            if pid == "bigmodel-api-3" and not default_model:
                default_model = None  # 由模型清单与角色版本匹配决定
        all_models = _unique_strs(all_models)
        return {
            "configured": bool(providers),
            "sources": sources,
            "providers": providers,
            "models": all_models,
            "default_model": default_model,
            "preferred_for": ["glm"],
            "notes": [],
        }

    @staticmethod
    def _dsh_official_catalog():
        """DSH 内置的官方模型目录（deepseek-account / deepseek-official 共用）。"""
        return [
            ("deepseek-flash", "DeepSeek-V4.1-Flash"),
            ("deepseek-v4-pro", "DeepSeek-V4-Pro"),
        ]

    def _discover_dsh_local_internal(self):
        home = Path.home()
        root = Path(os.environ.get("CAFE_DSH_PROFILES_DIR")
                    or (home / ".dsh" / "profiles")).expanduser()
        sources = []
        providers = []
        all_models = []
        default_model = None
        default_provider = None
        if root.is_dir():
            for profile_dir in sorted(p for p in root.iterdir() if p.is_dir()):
                for fname in ("cordis.patch.yml", "cordis.yml"):
                    path = profile_dir / fname
                    if not path.is_file():
                        continue
                    try:
                        parsed = _parse_simple_yaml(path.read_text(encoding="utf-8", errors="replace"))
                    except Exception:  # noqa: BLE001
                        continue
                    items = parsed if isinstance(parsed, list) else []
                    for item in items:
                        if not isinstance(item, dict):
                            continue
                        if item.get("id") == "llm-pi-ai":
                            cfg = item.get("config") if isinstance(item.get("config"), dict) else {}
                            provs = cfg.get("providers") if isinstance(cfg.get("providers"), dict) else {}
                            if provs:
                                sources.append(_display_local_path(path))
                            for pid, pconf in provs.items():
                                if not isinstance(pconf, dict):
                                    continue
                                models, names = [], {}
                                raw_models = pconf.get("models") if isinstance(pconf.get("models"), list) else []
                                for m in raw_models:
                                    if isinstance(m, dict):
                                        mid = m.get("id") or m.get("name")
                                        if isinstance(mid, str):
                                            models.append(mid)
                                            if isinstance(m.get("name"), str):
                                                names[mid] = m["name"]
                                    elif isinstance(m, str):
                                        models.append(m)
                                key_env = pconf.get("apiKeyEnv") or pconf.get("api_key_env")
                                api_key = None
                                if isinstance(key_env, str) and key_env.strip():
                                    try:
                                        from core.secrets import resolve_secret
                                        api_key = resolve_secret(key_env.strip())[0]
                                    except Exception:  # noqa: BLE001
                                        api_key = None
                                all_models.extend(models)
                                providers.append(self._local_provider(
                                    pid, pconf.get("displayName") or pid,
                                    base_url=pconf.get("baseURL") or pconf.get("baseUrl"),
                                    models=models, model_names=names,
                                    auth=("env:" + key_env) if key_env else "dsh_auth",
                                    api_key_env=key_env if isinstance(key_env, str) else None,
                                    source=_display_local_path(path), enabled=True, api_key=api_key,
                                ))
                        elif item.get("id") == "agent-default-model":
                            cfg = item.get("config") if isinstance(item.get("config"), dict) else {}
                            if isinstance(cfg.get("provider"), str) and not default_provider:
                                default_provider = cfg["provider"]
                            if isinstance(cfg.get("model"), str) and not default_model:
                                default_model = cfg["model"]
        cred = home / ".dsh" / ".credentials.yaml"
        # DSH 自带官方路由：deepseek-official（DEEPSEEK_API_KEY，official /models 用 x-api-key）
        # 与 deepseek-account（账号登录，内置目录）。之前只扫了 llm-pi-ai 的第三方 provider，
        # 会把官方模型漏掉；这里优先补上官方路由。
        dsh_bin = shutil.which("dsh") or (home / ".local" / "bin" / "dsh").is_file()
        official_models = self._dsh_official_catalog()
        official_ids = [mid for mid, _ in official_models]
        official_names = {mid: name for mid, name in official_models}
        official_providers = []
        deepseek_key = None
        deepseek_key_source = None
        try:
            from core.secrets import resolve_secret
            deepseek_key, deepseek_key_source = resolve_secret("DEEPSEEK_API_KEY")
        except Exception:  # noqa: BLE001
            deepseek_key, deepseek_key_source = None, None
        account_cred = False
        if cred.is_file():
            try:
                cred_text = cred.read_text(encoding="utf-8", errors="replace")
                account_cred = "deepseek-account" in cred_text
            except OSError:
                account_cred = False
        official_base = (os.environ.get("CAFE_DSH_OFFICIAL_BASE_URL")
                         or "https://api.deepseek.com").strip().rstrip("/")
        if dsh_bin or root.is_dir():
            official_providers.append(self._local_provider(
                "deepseek-official", "DeepSeek 官方 API Key（DEEPSEEK_API_KEY）",
                base_url=official_base,
                models=official_ids, model_names=official_names,
                auth=("env:DEEPSEEK_API_KEY" if deepseek_key else "none"),
                api_key_env="DEEPSEEK_API_KEY",
                auth_header="x-api-key",
                source="DSH 内置官方路由 / GET api.deepseek.com/models",
                enabled=bool(deepseek_key), api_key=deepseek_key,
                notes=["DSH 官方 API Key 路由；/models 使用 x-api-key 请求头。"],
            ))
            official_providers.append(self._local_provider(
                "deepseek-account", "DeepSeek 官方账号（DSH 内置）",
                base_url=None,
                models=official_ids, model_names=official_names,
                auth=("dsh_account" if account_cred else "none"),
                source="DSH 内置官方账号路由 / ~/.dsh/.credentials.yaml",
                enabled=account_cred,
                notes=["账号模型目录由 DSH 运行时刷新，这里列出内置官方目录。"],
            ))
            all_models.extend(official_ids)
        if cred.is_file():
            sources.append(_display_local_path(cred))
            sources.append("DSH 内置官方路由 deepseek-official / deepseek-account")
        providers = official_providers + providers
        configured = bool(providers or cred.is_file())
        if deepseek_key:
            preferred_provider = "deepseek-official"
        elif account_cred:
            preferred_provider = "deepseek-account"
        elif default_provider:
            preferred_provider = default_provider
        else:
            preferred_provider = providers[0]["id"] if providers else None
        if not default_model:
            default_model = "deepseek-flash" if official_ids else None
        return {
            "configured": configured,
            "sources": _unique_strs(sources),
            "providers": providers,
            "models": _unique_strs(all_models),
            "default_model": default_model,
            "preferred_provider": preferred_provider,
            "official_models": official_ids,
            "preferred_for": ["deepseek"],
            "notes": ["DSH 官方模型：%s" % "、".join(official_ids)],
        }

    def _discover_mcode_local_internal(self):
        home = Path.home()
        candidates = [
            Path(os.environ.get("CAFE_MINIMAX_CONFIG") or (home / ".minimax" / "config.yaml")).expanduser(),
            home / ".mcode" / "config.yaml",
            home / ".mcode" / "config.json",
        ]
        path = next((p for p in candidates if p.is_file()), None)
        if path is None:
            return {"configured": False, "sources": [], "providers": [], "models": [],
                    "default_model": None, "preferred_for": ["minimax"], "notes": []}
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            data = json.loads(text) if path.suffix == ".json" else _parse_simple_yaml(text)
        except Exception:  # noqa: BLE001
            data = {}
        if not isinstance(data, dict):
            data = {}
        providers, all_models = [], []
        source = _display_local_path(path)
        for pid, pconf in (data.get("provider") or {}).items():
            if not isinstance(pconf, dict):
                continue
            options = pconf.get("options") if isinstance(pconf.get("options"), dict) else {}
            models, names = [], {}
            raw_models = pconf.get("models")
            if isinstance(raw_models, dict):
                for mid, mconf in raw_models.items():
                    models.append(str(mid))
                    if isinstance(mconf, dict) and isinstance(mconf.get("name"), str):
                        names[str(mid)] = mconf["name"]
            elif isinstance(raw_models, list):
                for m in raw_models:
                    if isinstance(m, str):
                        models.append(m)
            api_key = options.get("apiKey") if isinstance(options.get("apiKey"), str) else None
            base_url = options.get("baseURL") or options.get("baseUrl") or options.get("base_url")
            all_models.extend(models)
            providers.append(self._local_provider(
                pid, pconf.get("name") or pid, base_url=base_url, models=models,
                model_names=names, auth=("config_file" if api_key else "none"),
                source=source, api_key=api_key,
            ))
        custom = data.get("custom_provider") if isinstance(data.get("custom_provider"), dict) else {}
        for pid, pconf in custom.items():
            if not isinstance(pconf, dict):
                continue
            options = pconf.get("options") if isinstance(pconf.get("options"), dict) else {}
            models, names = [], {}
            raw_models = pconf.get("models")
            if isinstance(raw_models, dict):
                for mid, mconf in raw_models.items():
                    models.append(str(mid))
                    if isinstance(mconf, dict) and isinstance(mconf.get("name"), str):
                        names[str(mid)] = mconf["name"]
            elif isinstance(raw_models, list):
                for m in raw_models:
                    if isinstance(m, str):
                        models.append(m)
            api_key = options.get("apiKey") if isinstance(options.get("apiKey"), str) else None
            base_url = options.get("baseURL") or options.get("baseUrl") or options.get("base_url")
            all_models.extend(models)
            providers.append(self._local_provider(
                pid, pconf.get("name") or pid, base_url=base_url, models=models,
                model_names=names, auth=("config_file" if api_key else "none"),
                source=source, enabled=(pconf.get("enabled") is not False), api_key=api_key,
            ))
        default_model = data.get("defaultModel") if isinstance(data.get("defaultModel"), str) else None
        return {
            "configured": bool(providers),
            "sources": [source],
            "providers": providers,
            "models": _unique_strs(all_models),
            "default_model": default_model,
            "preferred_for": ["minimax"],
            "notes": [],
        }

    def _discover_qoder_local_internal(self):
        home = Path.home()
        root = Path(os.environ.get("CAFE_QODER_CONFIG_DIR") or (home / ".qoder-cn")).expanduser()
        sources = []
        logged_in = False
        if root.is_dir():
            status = root / ".qoder-app-status.json"
            if status.is_file():
                sources.append(_display_local_path(status))
                try:
                    doc = json.loads(status.read_text(encoding="utf-8", errors="replace"))
                    logged_in = bool(doc.get("logged_in"))
                except Exception:  # noqa: BLE001
                    logged_in = False
            if (root / ".auth").is_dir():
                logged_in = logged_in or True
        # Qoder CN 的模型清单来自 ACP session/new 握手；本机仓库若有历史握手证据则只读复用。
        models, names = [], {}
        probe_paths = [
            self.repo_root / "tests" / "probes" / "logs" / "qoder" / "probe.json",
            self.repo_root / "tests" / "probes" / "logs" / "m9" / "qoder-round.json",
        ]
        evidence_source = None
        for probe_path in probe_paths:
            if not probe_path.is_file():
                continue
            try:
                doc = json.loads(probe_path.read_text(encoding="utf-8", errors="replace"))
            except Exception:  # noqa: BLE001
                continue
            available = None
            if isinstance(doc, dict):
                if isinstance(doc.get("sessionNew"), dict):
                    available = ((doc["sessionNew"].get("result") or {}).get("models") or {}).get("availableModels")
                if not available and isinstance(doc.get("session_new"), dict):
                    available = ((doc["session_new"].get("result") or {}).get("models") or {}).get("availableModels")
            if isinstance(available, list):
                for item in available:
                    if not isinstance(item, dict):
                        continue
                    mid = item.get("modelId") or item.get("id")
                    if isinstance(mid, str) and mid:
                        models.append(mid)
                        if isinstance(item.get("name"), str):
                            names[mid] = item["name"]
                if models:
                    evidence_source = _display_local_path(probe_path)
                    break
        models = _unique_strs(models)
        providers = []
        if models:
            providers.append(self._local_provider(
                "qoder-cn", "Qoder CN", models=models, model_names=names,
                auth="oauth" if logged_in else "none", source=evidence_source,
            ))
        if root.is_dir() and not sources:
            sources.append(_display_local_path(root))
        return {
            "configured": bool(logged_in or providers),
            "sources": _unique_strs(sources + ([evidence_source] if evidence_source else [])),
            "providers": providers,
            "models": models,
            "default_model": "qmodel_latest" if "qmodel_latest" in models else (models[0] if models else None),
            "preferred_for": ["qwen"],
            "notes": [] if models else ["Qoder CN 已登录，但模型清单需在 session/new 握手时读取；可先用一次性模型探测"],
            "login_only": bool(logged_in and not models),
        }

    def _discover_demo_local_internal(self):
        return {
            "configured": True,
            "sources": ["(builtin)"],
            "providers": [self._local_provider(
                "demo-local", "内置离线演练器", models=["demo-local"], auth="none",
                source="(builtin)",
            )],
            "models": ["demo-local"],
            "default_model": "demo-local",
            "preferred_for": [],
            "notes": ["demo harness 不调用真实模型，只用于离线演练。"],
        }

    def _fetch_provider_model_ids(self, base_url, secret="", timeout=3.0, auth_header="bearer"):
        """供本机配置探测复用：GET /models，返回 (ids, endpoint, error)。"""
        if not base_url:
            return [], None, "未配置 base_url"
        try:
            candidates = self._candidate_model_urls(base_url)
        except PlatformError as exc:
            return [], None, exc.message
        headers = {"Accept": "application/json", "User-Agent": "ModelCafeWorkbench/1.0"}
        if secret:
            if str(auth_header or "bearer").lower() == "x-api-key":
                headers["x-api-key"] = secret
            else:
                headers["Authorization"] = "Bearer " + secret
        last_error = None
        for url in candidates:
            try:
                _assert_url_network_policy(url)
            except PlatformError as exc:
                last_error = exc.message
                continue
            req = urllib.request.Request(url, headers=headers, method="GET")
            try:
                with _NO_REDIRECT_OPENER.open(req, timeout=timeout) as resp:
                    raw = resp.read(1024 * 1024)
                parsed = json.loads(raw.decode("utf-8"))
                extracted = self._extract_models_from_response(parsed)
                if extracted:
                    return [item["id"] for item in extracted], url, None
                last_error = "响应里没有模型 id"
            except urllib.error.HTTPError as exc:
                code = int(getattr(exc, "code", 0) or 0)
                if code in (401, 403):
                    return [], None, "认证失败（HTTP %d）" % code
                if 300 <= code < 400:
                    last_error = "服务端返回重定向（HTTP %d），出于安全不自动跟随" % code
                else:
                    last_error = "HTTP %d" % code
            except urllib.error.URLError as exc:
                last_error = "连接失败：%s" % redact(str(getattr(exc, "reason", exc)))[:120]
            except Exception as exc:  # noqa: BLE001
                last_error = redact(str(exc))[:120]
        return [], None, last_error or "未探测到模型"

    def _public_local_provider(self, provider):
        return {k: v for k, v in provider.items() if not k.startswith("_")}

    def _discover_local_harnesses(self, probe_network=False, harness_filter=None,
                                  provider_filter=None):
        """先检测本机 harness：二进制 + 原厂配置 + 可选自动获取模型。

        probe_network 时可用 harness_filter / provider_filter 只探测指定目标。
        返回结构里的 providers 绝不包含密钥值（内部 `_api_key` 已剔除）。
        """
        availability = {item["name"]: item for item in self._harness_availability()}
        profile_names = []
        for profile in self.list_harness_profiles():
            name = profile.get("name")
            if name and name not in profile_names:
                profile_names.append(name)
        if "demo" not in profile_names:
            profile_names.insert(0, "demo")

        raw_harnesses = []
        for name in profile_names:
            if name == "demo":
                local = self._discover_demo_local_internal()
            elif name == "kimi":
                local = self._discover_kimi_local_internal()
            elif name == "zcode":
                local = self._discover_zcode_local_internal()
            elif name == "dsh":
                local = self._discover_dsh_local_internal()
            elif name == "mcode":
                local = self._discover_mcode_local_internal()
            elif name == "qoder":
                local = self._discover_qoder_local_internal()
            else:
                local = {"configured": False, "sources": [], "providers": [],
                         "models": [], "default_model": None, "preferred_for": [], "notes": []}
            avail = availability.get(name) or {}
            installed = bool(avail.get("installed"))
            providers = list(local.get("providers") or [])
            harness = {
                "name": name,
                "installed": installed,
                "path": avail.get("path") or "",
                "simulated": bool(avail.get("simulated")),
                "configured": bool(local.get("configured")),
                "config_sources": list(local.get("sources") or []),
                "vendor_family": _HARNESS_FAMILY.get(name),
                "preferred_for": list(local.get("preferred_for") or []),
                "providers": providers,
                "models": _unique_strs(local.get("models") or []),
                "default_model": local.get("default_model"),
                "preferred_provider": local.get("preferred_provider"),
                "official_models": list(local.get("official_models") or []),
                "notes": list(local.get("notes") or []),
                "login_only": bool(local.get("login_only")),
            }
            if harness["simulated"]:
                harness["config_status"] = "simulated"
            elif harness["configured"]:
                harness["config_status"] = "login_only" if harness["login_only"] else "configured"
            elif installed:
                harness["config_status"] = "installed_unconfigured"
            else:
                harness["config_status"] = "not_installed"
            harness["providers"] = _merge_local_providers(harness.get("providers") or [])
            raw_harnesses.append(harness)

        probe_reports = []
        if probe_network:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            tasks = {}
            for harness in raw_harnesses:
                if harness["simulated"]:
                    continue
                if harness_filter and harness["name"] != harness_filter:
                    continue
                for prov in harness["providers"]:
                    if provider_filter and prov.get("id") != provider_filter:
                        continue
                    if prov.get("enabled") is False:
                        continue
                    base_url = prov.get("base_url")
                    if not base_url:
                        continue
                    secret = prov.get("_api_key") or ""
                    if not secret and prov.get("api_key_env"):
                        try:
                            from core.secrets import resolve_secret
                            secret = resolve_secret(str(prov["api_key_env"]))[0] or ""
                        except Exception:  # noqa: BLE001
                            secret = ""
                    auth_header = str(prov.get("auth_header") or "bearer")
                    key = (str(base_url), str(secret), auth_header)
                    tasks.setdefault(key, []).append((harness, prov))
            if tasks:
                results = {}
                with ThreadPoolExecutor(max_workers=min(6, len(tasks))) as pool:
                    future_map = {
                        pool.submit(self._fetch_provider_model_ids, base_url, secret, 3.0, auth_header): key
                        for (base_url, secret, auth_header) in tasks
                    }
                    for future in as_completed(future_map):
                        key = future_map[future]
                        try:
                            results[key] = future.result(timeout=5.0)
                        except Exception as exc:  # noqa: BLE001
                            results[key] = ([], None, redact(str(exc))[:120])
                for key, pairs in tasks.items():
                    ids, endpoint, error = results.get(key, ([], None, "探测超时"))
                    for harness, prov in pairs:
                        if ids:
                            prov["models"] = _unique_strs(list(prov.get("models") or []) + ids)
                            harness["models"] = _unique_strs(list(harness.get("models") or []) + ids)
                            prov["probe"] = {"ok": True, "endpoint": endpoint, "count": len(ids)}
                        else:
                            prov["probe"] = {"ok": False, "error": error or "未探测到模型"}
                        probe_reports.append({
                            "harness": harness["name"], "provider": prov["id"],
                            "ok": bool(ids), "count": len(ids),
                            "endpoint": endpoint, "error": None if ids else (error or "未探测到模型"),
                        })

        public_harnesses = []
        for harness in raw_harnesses:
            public = copy.deepcopy(harness)
            public["providers"] = [self._public_local_provider(p) for p in harness.get("providers") or []]
            public["providers"] = [p for p in public["providers"] if not p.get("notes") or True]
            public_harnesses.append(public)
        summary = {
            "total": len(public_harnesses),
            "installed": sum(1 for h in public_harnesses if h["installed"]),
            "configured": sum(1 for h in public_harnesses if h["configured"]),
            "probed_providers": len(probe_reports),
            "probe_ok": sum(1 for r in probe_reports if r["ok"]),
        }
        return {
            "harnesses": public_harnesses,
            "model_family_harness": dict(_VENDOR_HARNESS_BY_FAMILY),
            "summary": summary,
            "probe_reports": probe_reports,
        }

    def _model_family_for_text(self, text: str):
        low = str(text or "").lower()
        for family, keywords in _FAMILY_KEYWORDS:
            if any(k in low for k in keywords):
                return family
        return None

    @staticmethod
    def _model_version_tokens(text: str) -> set:
        return set(re.findall(r"\d+(?:\.\d+)?", str(text or "").lower()))

    def _model_name_for(self, model_id, harness, provider_id=None):
        for prov in harness.get("providers") or []:
            if provider_id and prov.get("id") != provider_id:
                continue
            names = prov.get("model_names") or {}
            if isinstance(names, dict) and names.get(model_id):
                return str(names[model_id])
        return ""

    def _all_harness_model_candidates(self, harness, provider_id=None):
        out = []
        seen = set()
        providers = harness.get("providers") or []
        if provider_id:
            providers = [p for p in providers if p.get("id") == provider_id]
        for prov in providers:
            names = prov.get("model_names") if isinstance(prov.get("model_names"), dict) else {}
            for mid in prov.get("models") or []:
                if isinstance(mid, str) and mid not in seen:
                    seen.add(mid)
                    out.append((mid, str(names.get(mid) or "")))
        # provider 明确有模型清单时不再混入其他 provider 的模型；
        # provider 没有清单（如 ZCode 的 bigmodel-api-3）才回退 harness 级模型。
        if not out:
            for mid in harness.get("models") or []:
                if isinstance(mid, str) and mid not in seen:
                    seen.add(mid)
                    out.append((mid, self._model_name_for(mid, harness, provider_id)))
        return out

    def _pick_model_for_family(self, harness, family, role_text, provider_id=None):
        candidates = self._all_harness_model_candidates(harness, provider_id)
        if not candidates:
            return ""
        kws = dict(_FAMILY_KEYWORDS).get(family, ())
        matching = [
            (mid, name) for mid, name in candidates
            if not family or any(k in (mid + " " + name).lower() for k in kws)
        ]
        if not matching:
            matching = candidates
        role_low = str(role_text or "").lower()
        role_versions = self._model_version_tokens(role_text)
        want_tokens = [t for t in ("pro", "max", "flash", "coder", "highspeed", "turbo") if t in role_low]
        default_model = harness.get("default_model")
        best = None
        best_score = -999
        for idx, (mid, name) in enumerate(matching):
            hay = (mid + " " + name).lower()
            score = 0
            if family and any(k in hay for k in kws):
                score += 2
            if default_model and mid == default_model:
                score += 4
            cand_versions = self._model_version_tokens(hay)
            if role_versions and cand_versions & role_versions:
                score += 5
            for token in want_tokens:
                if token in hay:
                    score += 3
            if "flash" in hay and "flash" not in role_low:
                score -= 1
            # 稳定排序：同分取配置顺序靠前的模型。
            score -= idx * 0.001
            if score > best_score:
                best_score = score
                best = mid
        return best or ""

    def _pick_default_local_harness(self, by_name, exclude_demo=True):
        order = ["dsh", "kimi", "zcode", "qoder", "mcode"]
        for name in order:
            h = by_name.get(name)
            if h and h.get("installed") and h.get("configured"):
                return h
        for name in order:
            h = by_name.get(name)
            if h and h.get("installed"):
                return h
        if not exclude_demo:
            return by_name.get("demo")
        return None

    def _recommend_assignments(self, flow, local=None, current_roles=None):
        """按优先级给每个角色推荐绑定：

        1. 节点模型家族对应的原厂 harness；
        2. 原厂不可用时，回退到本机已安装、模型匹配的其他 harness；
        3. 无模型家族时保留现有绑定，或使用本机已配置 harness；
        4. 优先读取本地配置里的 provider / model，没有模型时留空由探测补。
        """
        local = local or self._discover_local_harnesses(probe_network=False)
        by_name = {h["name"]: h for h in local.get("harnesses") or []}
        current_roles = current_roles or {}
        role_family = {}
        for node in flow.get("nodes") or []:
            if not isinstance(node, dict):
                continue
            role = node.get("role")
            if isinstance(role, str) and role and node.get("model_family") and role not in role_family:
                role_family[role] = node["model_family"]
        flow_roles = flow.get("roles") if isinstance(flow.get("roles"), dict) else {}
        recommendations = {}
        for role in sorted(flow_roles):
            mf = str(role_family.get(role) or "")
            text = role + " " + mf
            family = self._model_family_for_text(text)
            preferred = _VENDOR_HARNESS_BY_FAMILY.get(family) if family else None
            chosen = None
            original = False
            reason = ""
            if family and preferred:
                pref_h = by_name.get(preferred)
                if pref_h and pref_h.get("installed"):
                    chosen = pref_h
                    original = True
                    reason = "原厂 harness 优先：%s → %s" % (family, preferred)
                else:
                    # 原厂未安装时，找本机已安装且配置里带同家族模型的 harness
                    for h in local.get("harnesses") or []:
                        if not h.get("installed") or h.get("simulated"):
                            continue
                        kws = dict(_FAMILY_KEYWORDS).get(family, ())
                        hay = " ".join(
                            [str(m) for m in h.get("models") or []] +
                            [str(m) for p in h.get("providers") or [] for m in p.get("models") or []]
                        ).lower()
                        if any(k in hay for k in kws):
                            chosen = h
                            reason = "原厂 %s 不可用，回退到本机模型匹配 harness：%s" % (preferred, h["name"])
                            break
            cur = current_roles.get(role) if isinstance(current_roles.get(role), dict) else None
            if chosen is None and cur:
                h = by_name.get(cur.get("harness"))
                if h and h.get("installed"):
                    chosen = h
                    reason = "保留当前绑定（无明确模型家族或原厂不可用）"
            if chosen is None:
                chosen = self._pick_default_local_harness(by_name)
                if chosen:
                    reason = reason or "未指定模型家族，使用本机已配置 harness：%s" % chosen["name"]
                else:
                    chosen = by_name.get("demo")
                    reason = "本机未检测到可用的真实 harness，回退 demo 离线演练器"
            hname = chosen["name"] if chosen else "demo"
            provider_id = ""
            model_id = ""
            if hname == "demo":
                provider_id, model_id = "demo-local", "demo-local"
            else:
                providers = [p for p in (chosen.get("providers") or []) if isinstance(p, dict)]
                kws = dict(_FAMILY_KEYWORDS).get(family, ()) if family else ()
                cur_provider = cur.get("provider") if cur else ""
                cur_model = cur.get("model") if cur else ""
                preferred_pid = chosen.get("preferred_provider")
                preferred_prov = next((p for p in providers if p.get("id") == preferred_pid), None)
                if preferred_prov and preferred_prov.get("enabled") is not False:
                    provider_id = str(preferred_prov.get("id") or "")
                elif cur_provider and any(p.get("id") == cur_provider for p in providers):
                    provider_id = cur_provider
                else:
                    def provider_match(p):
                        if not family:
                            return True
                        hay = " ".join([str(p.get("id") or ""), str(p.get("label") or "")] +
                                       [str(m) for m in p.get("models") or []] +
                                       [str(v) for v in (p.get("model_names") or {}).values()]).lower()
                        return any(k in hay for k in kws)
                    enabled = [p for p in providers if p.get("enabled") is not False]
                    pick = next((p for p in enabled if provider_match(p)), None)
                    if pick is None:
                        pick = next((p for p in enabled), None)
                    if pick is None:
                        pick = next((p for p in providers if provider_match(p)), None)
                    if pick is None and providers:
                        pick = providers[0]
                    if pick:
                        provider_id = str(pick.get("id") or "")
                model_id = self._pick_model_for_family(chosen, family, text, provider_id or None)
                if not model_id and cur_model and cur and cur.get("provider") == provider_id:
                    model_id = cur_model
                if not model_id:
                    model_id = chosen.get("default_model") or ""
            recommendations[role] = {
                "harness": hname,
                "provider": provider_id or "",
                "model": model_id or "",
                "preferred_harness": preferred or "",
                "vendor_family": family or "",
                "original_harness": bool(original),
                "reason": reason,
            }
        return recommendations

    def discover_local_harnesses(self, payload=None):
        """API：先检测本机 harness，读取原厂配置；可选自动请求各 provider 的 /models。"""
        payload = payload if isinstance(payload, dict) else {}
        probe = bool(payload.get("fetch_models", True))
        harness_filter = payload.get("harness")
        provider_filter = payload.get("provider")
        harness_filter = str(harness_filter).strip() if harness_filter else None
        provider_filter = str(provider_filter).strip() if provider_filter else None
        local = self._discover_local_harnesses(
            probe_network=probe,
            harness_filter=harness_filter,
            provider_filter=provider_filter,
        )
        result = {
            "ok": True,
            "generated_at": _now_iso(),
            "harnesses": local["harnesses"],
            "model_family_harness": local["model_family_harness"],
            "summary": local["summary"],
            "probe_reports": local["probe_reports"],
            "trust": "data",
        }
        workflow_id = payload.get("workflow_id")
        if workflow_id:
            pkg = self._workflow_pkg(str(workflow_id))
            flow = json.loads((pkg / "flow.json").read_text(encoding="utf-8"))
            result["workflow_id"] = str(workflow_id)
            result["recommendations"] = self._recommend_assignments(flow, local)
        result["catalog"] = self.get_catalog(_local=local)
        return result

    def get_catalog(self, _local=None) -> dict:
        """返回可配置的 harness / provider / model 目录（只读）。"""
        availability = {item["name"]: item for item in self._harness_availability()}
        provider_profiles = self.list_providers()
        local = _local if isinstance(_local, dict) else self._discover_local_harnesses(probe_network=False)
        local_by_name = {h["name"]: h for h in local.get("harnesses") or []}
        harnesses = []
        for profile in self.list_harness_profiles():
            name = profile.get("name")
            prov_map = {}
            for prov in profile.get("providers") or []:
                if not isinstance(prov, dict) or not prov.get("id"):
                    continue
                pid = str(prov["id"])
                models = [str(m) for m in (prov.get("models") or []) if isinstance(m, str)]
                prov_map[pid] = {
                    "id": pid,
                    "label": prov.get("label") or pid,
                    "channel": prov.get("channel") or "builtin",
                    "models": models,
                    "source": "harness_profile",
                }
            for pp in provider_profiles:
                if pp.get("harness") != name:
                    continue
                pid = str(pp.get("provider") or "")
                if not pid:
                    continue
                existing = prov_map.get(pid) or {}
                models = list(pp.get("models") or [])
                if pp.get("model") and pp["model"] not in models:
                    models.insert(0, pp["model"])
                prov_map[pid] = {
                    "id": pid,
                    "label": pp.get("label") or existing.get("label") or pid,
                    "channel": pp.get("channel") or existing.get("channel") or "builtin",
                    "models": models,
                    "missing_gates": list(pp.get("missing_gates") or []),
                    "passed": bool(pp.get("passed")),
                    "api_key_env": pp.get("api_key_env"),
                    "source": "provider_profile",
                }
            local_h = local_by_name.get(name) or {}
            for lp in local_h.get("providers") or []:
                pid = str(lp.get("id") or "").strip()
                if not pid:
                    continue
                existing = prov_map.get(pid) or {
                    "id": pid,
                    "label": lp.get("label") or pid,
                    "channel": "local_config",
                    "models": [],
                    "source": "local_harness_config",
                }
                existing["models"] = _unique_strs(list(existing.get("models") or []) + list(lp.get("models") or []))
                existing["base_url"] = existing.get("base_url") or lp.get("base_url")
                existing["api_key_env"] = existing.get("api_key_env") or lp.get("api_key_env")
                existing["auth"] = lp.get("auth")
                existing["auth_header"] = lp.get("auth_header")
                existing["local_config"] = True
                existing["local_source"] = lp.get("source")
                existing["enabled"] = lp.get("enabled", True)
                if lp.get("label") and not existing.get("label"):
                    existing["label"] = lp["label"]
                prov_map[pid] = existing
            avail = availability.get(name) or {}
            harnesses.append({
                "name": name,
                "installed": bool(avail.get("installed")),
                "path": avail.get("path"),
                "simulated": bool(profile.get("simulated")),
                "headless": profile.get("headless"),
                "probe_status": profile.get("probe_status"),
                "capability_status": profile.get("capability_status") or {},
                "native_readonly": bool(profile.get("native_readonly")),
                "configured": bool(local_h.get("configured")),
                "config_status": local_h.get("config_status") or ("simulated" if profile.get("simulated") else ""),
                "config_sources": local_h.get("config_sources") or [],
                "vendor_family": local_h.get("vendor_family"),
                "preferred_for": local_h.get("preferred_for") or [],
                "local_models": local_h.get("models") or [],
                "default_model": local_h.get("default_model"),
                "providers": list(prov_map.values()),
            })
        return {
            "ok": True,
            "harnesses": harnesses,
            "providers": provider_profiles,
            "model_family_harness": local.get("model_family_harness") or dict(_VENDOR_HARNESS_BY_FAMILY),
            "local_harnesses": local.get("harnesses") or [],
            "summary": local.get("summary") or {},
        }

    def _binding_roles_map(self, binding_id: str | None) -> dict:
        if not binding_id:
            return {}
        path = self.bindings_dir / ("%s.toml" % binding_id)
        if not path.is_file():
            return {}
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            return {}
        validation = self._validate_binding_text(text)
        return validation.get("roles") or {}

    def workflow_binding_config(self, workflow_id: str, binding_id: str | None = None,
                                fallback_binding_id: str | None = None) -> dict:
        """给工作流画布/运行弹窗返回角色 → Harness/模型配置矩阵。"""
        pkg = self._workflow_pkg(workflow_id)
        flow = json.loads((pkg / "flow.json").read_text(encoding="utf-8"))
        flow_roles = flow.get("roles") if isinstance(flow.get("roles"), dict) else {}
        bindings = self.list_bindings()
        binding_ids = [item["id"] for item in bindings]
        if not binding_id:
            if workflow_id in binding_ids:
                binding_id = workflow_id
            elif "math-modeling" in binding_ids and workflow_id == "multi-agent-mathematical-modeling":
                binding_id = "math-modeling"
            elif binding_ids:
                binding_id = binding_ids[0]
            else:
                binding_id = workflow_id + "-binding"
        binding_id = _safe_id(str(binding_id), "binding_id")
        target_exists = (self.bindings_dir / ("%s.toml" % binding_id)).is_file()
        current_roles = self._binding_roles_map(binding_id)
        if not target_exists and fallback_binding_id:
            try:
                current_roles = self._binding_roles_map(str(fallback_binding_id))
            except Exception:  # noqa: BLE001
                current_roles = {}

        # 先扫本机 harness / 原厂配置；新建绑定时自动按「原厂 harness 优先」预填。
        local = self._discover_local_harnesses(probe_network=False)
        recommendations = self._recommend_assignments(flow, local, current_roles=current_roles)
        if not target_exists and not current_roles:
            current_roles = {
                role: {
                    "harness": rec["harness"],
                    "provider": rec.get("provider") or "",
                    "model": rec.get("model") or "",
                }
                for role, rec in recommendations.items()
            }

        # role -> node titles / model_family
        role_nodes = {}
        role_family = {}
        for node in flow.get("nodes") or []:
            if not isinstance(node, dict):
                continue
            role = node.get("role")
            if not isinstance(role, str) or not role:
                continue
            role_nodes.setdefault(role, []).append({
                "id": node.get("id"), "title": node.get("title") or node.get("id"),
            })
            if node.get("model_family") and role not in role_family:
                role_family[role] = node.get("model_family")
        rows = []
        for role in sorted(flow_roles):
            spec = flow_roles.get(role) if isinstance(flow_roles.get(role), dict) else {}
            current = current_roles.get(role) or {}
            rec = recommendations.get(role) or {}
            rows.append({
                "role": role,
                "needs": list(spec.get("needs") or []),
                "nodes": role_nodes.get(role, []),
                "model_family": role_family.get(role),
                "preferred_harness": rec.get("preferred_harness") or "",
                "vendor_family": rec.get("vendor_family") or "",
                "recommendation": rec,
                "current": {
                    "harness": current.get("harness") or "",
                    "provider": current.get("provider") or "",
                    "model": current.get("model") or "",
                },
            })
        catalog = self.get_catalog(_local=local)
        return {
            "ok": True,
            "workflow_id": workflow_id,
            "binding_id": binding_id,
            "binding_exists": target_exists,
            "bindings": [
                {
                    "id": item["id"], "path": item["path"],
                    "validation": item.get("validation"),
                    "assistant": item.get("assistant"),
                }
                for item in bindings
            ],
            "catalog": catalog,
            "local_harnesses": local.get("harnesses") or [],
            "local_summary": local.get("summary") or {},
            "model_family_harness": local.get("model_family_harness") or dict(_VENDOR_HARNESS_BY_FAMILY),
            "recommendations": recommendations,
            "roles": rows,
            "trust": "data",
        }

    def configure_workflow_binding(self, workflow_id: str, payload: dict) -> dict:
        """把工作流转成一份可执行的本机绑定（角色 → harness/provider/model）。

        - 目标绑定不存在：校验后新建绑定文件并落审计事件（与新建工作流同口径）。
        - 目标绑定已存在：生成 binding.apply_update L2 命令，由人类批准后写盘。
        """
        pkg = self._workflow_pkg(workflow_id)
        flow = json.loads((pkg / "flow.json").read_text(encoding="utf-8"))
        flow_roles = flow.get("roles") if isinstance(flow.get("roles"), dict) else {}
        raw_assignments = payload.get("assignments")
        assignments = _normalize_assignments(raw_assignments)
        binding_id_raw = payload.get("binding_id") or ("%s-binding" % workflow_id)
        binding_id = _safe_id(_slug(str(binding_id_raw), workflow_id + "-binding"), "binding_id")
        target = self.bindings_dir / ("%s.toml" % binding_id)
        reason = str(payload.get("reason") or "Workbench 配置角色 Harness/模型")

        if target.is_file():
            current_text = target.read_text(encoding="utf-8")
            new_text = _rewrite_binding_assignments(current_text, assignments)
            validation = self._validate_binding_text(new_text)
            if not validation.get("ok"):
                raise _fail(
                    "绑定内容解析失败：%s" % ((validation.get("error") or {}).get("message") or "未知"),
                    validation=validation,
                )
            if new_text == current_text:
                return {
                    "ok": True, "created": False, "changed": False,
                    "binding_id": binding_id, "path": str(target),
                    "message": "绑定内容没有变化",
                }
            outcome = self.apply_binding(binding_id, {"new_text": new_text, "reason": reason})
            return {
                "ok": True, "created": False, "changed": True,
                "binding_id": binding_id, "path": str(target),
                "proposal": outcome.get("proposal"),
                "new_text": new_text,
            }

        # 新绑定：必须覆盖工作流所有角色，避免一运行就缺角色。
        missing = [role for role in sorted(flow_roles) if role not in assignments]
        if missing:
            raise _fail(
                "新建绑定缺少这些角色的配置：%s" % "、".join(missing),
                missing_roles=missing,
            )
        text = _build_binding_text(
            {role: assignments[role] for role in sorted(flow_roles)},
            worktree_root=str(self.data_dir / "worktrees"),
        )
        validation = self._validate_binding_text(text)
        if not validation.get("ok"):
            raise _fail(
                "生成的绑定解析失败：%s" % ((validation.get("error") or {}).get("message") or "未知"),
                validation=validation,
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self._audit("workbench.binding.created", {
            "binding_id": binding_id,
            "workflow_id": workflow_id,
            "roles": sorted(flow_roles),
            "path": str(target),
        })
        return {
            "ok": True, "created": True, "changed": True,
            "binding_id": binding_id, "path": str(target),
            "validation": validation,
            "message": "已创建绑定：%s" % binding_id,
        }

    # ------------------------------------------------------------------
    # 供应商 URL 一键探测模型
    # ------------------------------------------------------------------
    @staticmethod
    def _candidate_model_urls(base_url: str) -> list:
        raw = str(base_url or "").strip().rstrip("/")
        if not raw:
            return []
        parsed = urllib.parse.urlparse(raw)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise _fail("供应商网址必须是 http:// 或 https:// 开头的合法 URL", base_url=raw)
        if parsed.username or parsed.password:
            raise _fail("供应商网址不应包含用户名或密码；请把密钥放到环境变量或临时 Key 输入框")
        if parsed.query or parsed.fragment:
            raise _fail("供应商 Base URL 不应包含查询参数或 fragment；请只填到 /v1 或 /v4 这类前缀")
        if len(raw) > 2048:
            raise _fail("供应商网址太长（最多 2048 字符）")
        if raw.endswith("/models"):
            return [raw]
        if re.search(r"/v\d+(?:[a-zA-Z0-9._-]*)?$", raw):
            return [raw + "/models"]
        return [raw + "/models", raw + "/v1/models"]

    @staticmethod
    def _extract_models_from_response(obj) -> list:
        """兼容 OpenAI / 常见网关的 models 响应，返回 [{id, owned_by?}]。"""
        items = None
        if isinstance(obj, list):
            items = obj
        elif isinstance(obj, dict):
            for key in ("data", "models", "result", "items"):
                value = obj.get(key)
                if isinstance(value, list):
                    items = value
                    break
        out = []
        seen = set()
        for item in items or []:
            model_id = None
            owned_by = None
            created = None
            if isinstance(item, str):
                model_id = item.strip()
            elif isinstance(item, dict):
                for key in ("id", "model", "name"):
                    value = item.get(key)
                    if isinstance(value, str) and value.strip():
                        model_id = value.strip()
                        break
                owned_by = item.get("owned_by") if isinstance(item.get("owned_by"), str) else None
                created = item.get("created") if isinstance(item.get("created"), (int, float)) else None
            if not model_id or model_id in seen:
                continue
            seen.add(model_id)
            entry = {"id": model_id}
            if owned_by:
                entry["owned_by"] = owned_by
            if created is not None:
                entry["created"] = created
            out.append(entry)
        out.sort(key=lambda x: x["id"].lower())
        return out

    def _save_detected_provider_profile(self, *, harness: str, provider: str,
                                        base_url: str, api_key_env: str,
                                        models: list, model_details: list) -> dict:
        """把探测到的模型写入 provider 档案（不含任何密钥值）。"""
        harness = _safe_id(harness, "harness")
        provider = _safe_id(provider, "provider")
        target = self.profiles_dir / "providers" / harness / ("%s.json" % provider)
        target.parent.mkdir(parents=True, exist_ok=True)
        existing = None
        if target.is_file():
            try:
                existing = json.loads(target.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                existing = None
        if isinstance(existing, dict):
            profile = copy.deepcopy(existing)
        else:
            harness_profile = self.profiles_dir / ("%s.json" % harness)
            if harness_profile.is_file():
                try:
                    profile = json.loads(harness_profile.read_text(encoding="utf-8"))
                except Exception:  # noqa: BLE001
                    profile = {}
            else:
                profile = {"name": harness, "version": "model-detected", "headless": "acp",
                           "command": [harness], "mcp": True, "capability_status": {}}
            profile.pop("providers", None)
            profile["harness"] = harness
            profile["name"] = profile.get("name") or harness
            profile.setdefault("verified", {})
        provider_block = profile.get("provider") if isinstance(profile.get("provider"), dict) else {}
        provider_block = dict(provider_block)
        provider_block.update({
            "id": provider,
            "label": provider_block.get("label") or provider,
            "channel": provider_block.get("channel") or "custom",
            "base_url": base_url,
            "api_key_env": api_key_env or provider_block.get("api_key_env"),
        })
        profile["provider"] = provider_block
        profile["model"] = models[0] if models else profile.get("model")
        profile["models"] = list(models)
        profile["detected_models"] = model_details[:200]
        profile["models_detected_at"] = _now_iso()
        profile["models_detected_from"] = base_url
        profile["verified_by"] = profile.get("verified_by") or "workbench-model-detect"
        if not isinstance(profile.get("verified"), dict):
            profile["verified"] = {}
        target.write_text(_dumps(profile, indent=2) + "\n", encoding="utf-8")
        return {
            "path": str(target),
            "harness": harness,
            "provider": provider,
            "model_count": len(models),
        }

    def detect_provider_models(self, payload: dict) -> dict:
        """给定 harness + 供应商 Base URL，一键探测可用模型（默认 OpenAI /models）。"""
        harness = str(payload.get("harness") or "").strip()
        provider = str(payload.get("provider") or "").strip()
        base_url = str(payload.get("base_url") or "").strip()
        api_key_env = str(payload.get("api_key_env") or "").strip()
        api_key_value = payload.get("api_key")
        if not harness:
            raise _fail("请先选择 harness")
        _safe_id(harness, "harness")
        if not provider:
            provider = "custom"
        provider = _safe_id(provider, "provider")
        if api_key_env and not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", api_key_env):
            raise _fail("API Key 环境变量名不合法：%r" % api_key_env)
        # 如果没填 URL，尝试从已有 provider 档案读取 base_url/api_key_env。
        if not base_url:
            existing = self.profiles_dir / "providers" / harness / ("%s.json" % provider)
            if existing.is_file():
                try:
                    prof = json.loads(existing.read_text(encoding="utf-8"))
                    block = prof.get("provider") if isinstance(prof.get("provider"), dict) else {}
                    base_url = str(block.get("base_url") or "")
                    if not api_key_env:
                        api_key_env = str(block.get("api_key_env") or "")
                except Exception:  # noqa: BLE001
                    pass
        if not base_url:
            raise _fail("请填写供应商 Base URL，例如 https://api.openai.com/v1")
        candidates = self._candidate_model_urls(base_url)
        secret = ""
        if isinstance(api_key_value, str) and api_key_value.strip():
            # 只用于本次 HTTP 请求，不落盘、不记日志、不回显。
            secret = api_key_value.strip()
        elif api_key_env:
            secret = str(os.environ.get(api_key_env) or "").strip()
        headers = {
            "Accept": "application/json",
            "User-Agent": "ModelCafeWorkbench/1.0",
        }
        if secret:
            headers["Authorization"] = "Bearer " + secret

        attempts = []
        last_error = None
        models = []
        endpoint_used = None
        for url in candidates:
            try:
                _assert_url_network_policy(url)
            except PlatformError as exc:
                attempts.append({"url": url, "status": 0, "error": exc.message})
                last_error = exc.message
                continue
            req = urllib.request.Request(url, headers=headers, method="GET")
            try:
                with _NO_REDIRECT_OPENER.open(req, timeout=10.0) as resp:
                    raw = resp.read(2 * 1024 * 1024)
                    status = int(getattr(resp, "status", 200) or 200)
                    ctype = resp.headers.get("Content-Type", "")
                try:
                    parsed = json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, ValueError):
                    attempts.append({"url": url, "status": status, "error": "响应不是合法 JSON"})
                    last_error = "响应不是合法 JSON"
                    continue
                extracted = self._extract_models_from_response(parsed)
                if not extracted:
                    attempts.append({"url": url, "status": status, "error": "响应里没有模型 id"})
                    last_error = "响应里没有可识别的模型 id"
                    continue
                attempts.append({"url": url, "status": status, "count": len(extracted)})
                models = extracted
                endpoint_used = url
                break
            except urllib.error.HTTPError as exc:
                body = b""
                try:
                    body = exc.read(2048)
                except Exception:  # noqa: BLE001
                    pass
                status = int(getattr(exc, "code", 0) or 0)
                if status in (401, 403):
                    last_error = "认证失败（HTTP %d）：请检查 API Key 或环境变量 %s" % (
                        status, api_key_env or "（未指定）")
                elif status == 404:
                    last_error = "端点不存在（HTTP 404）"
                elif 300 <= status < 400:
                    last_error = "服务端返回重定向（HTTP %d），出于安全不自动跟随" % status
                else:
                    snippet = body.decode("utf-8", "replace")[:160]
                    last_error = "供应商返回 HTTP %d：%s" % (status, snippet)
                attempts.append({"url": url, "status": status, "error": last_error})
            except urllib.error.URLError as exc:
                reason = getattr(exc, "reason", exc)
                last_error = "连接失败：%s" % reason
                attempts.append({"url": url, "status": 0, "error": last_error})
            except Exception as exc:  # noqa: BLE001
                last_error = "探测失败：%s" % exc
                attempts.append({"url": url, "status": 0, "error": last_error})
        if not models:
            raise _fail(
                last_error or "没有探测到任何模型",
                harness=harness,
                provider=provider,
                base_url=base_url,
                attempts=attempts,
            )
        model_ids = [item["id"] for item in models]
        saved = None
        if payload.get("save_profile"):
            saved = self._save_detected_provider_profile(
                harness=harness, provider=provider, base_url=base_url,
                api_key_env=api_key_env, models=model_ids, model_details=models,
            )
        self._audit("workbench.provider.models_detected", {
            "harness": harness,
            "provider": provider,
            "base_url": base_url,
            "endpoint_used": endpoint_used,
            "model_count": len(model_ids),
            "saved_profile": bool(saved),
            "api_key_env": api_key_env or None,
        })
        return {
            "ok": True,
            "harness": harness,
            "provider": provider,
            "base_url": base_url,
            "endpoint_used": endpoint_used,
            "models": model_ids,
            "model_details": models,
            "count": len(model_ids),
            "auth_used": bool(secret),
            "api_key_env": api_key_env or None,
            "saved_profile": saved,
            "attempts": attempts,
            "trust": "data",
        }

    # ------------------------------------------------------------------
    # Provider 与迁移
    # ------------------------------------------------------------------
    def plan_provider_switch(self, payload: dict) -> dict:
        binding_id = str(payload.get("binding_id") or "")
        if not binding_id:
            raise _fail("缺少 binding_id")
        path = self._binding_path(binding_id)
        role = str(payload.get("role") or "")
        to_provider = str(payload.get("to_provider") or "")
        if not role or not to_provider:
            raise _fail("缺少 role 或 to_provider")
        plan = plan_switch(
            str(path), role=role, to_provider=to_provider,
            profiles_dir=str(self.profiles_dir),
            reason=str(payload.get("reason") or "Workbench 迁移改绑"),
        )
        return {"ok": not bool(plan.get("blocked")), "binding_id": binding_id,
                "plan": plan, "trust": "data"}

    def provider_usage(self) -> dict:
        with self._store() as store:
            events = store.read(0, limit=5000)
        return {
            "ok": True,
            "usage": usage_mod.aggregate(events),
            "trust": "data",
        }

    # ------------------------------------------------------------------
    # 助手（只读查询 + 只提议不批准）
    # ------------------------------------------------------------------
    def assistant_query(self, payload: dict) -> dict:
        method = str(payload.get("method") or "")
        arguments = payload.get("arguments") if isinstance(payload.get("arguments"), dict) else {}
        handlers = {
            "list_agents": lambda q: q.list_agents(arguments.get("filter")),
            "get_agent": lambda q: q.get_agent(arguments.get("agent_id")),
            "get_agent_events": lambda q: q.get_agent_events(
                arguments.get("agent_id"), arguments.get("after", 0),
                arguments.get("limit", 50), arguments.get("types")),
            "list_runs": lambda q: q.list_runs(arguments.get("filter")),
            "get_run": lambda q: q.get_run(arguments.get("run_id")),
            "get_stage": lambda q: q.get_stage(arguments.get("stage_id")),
            "get_artifact_metadata": lambda q: q.get_artifact_metadata(arguments.get("artifact_id")),
            "read_artifact_excerpt": lambda q: q.read_artifact_excerpt(
                arguments.get("artifact_id"), arguments.get("start", 0),
                arguments.get("length", 4096)),
            "list_pending_approvals": lambda q: q.list_pending_approvals(),
            "get_command": lambda q: q.get_command(arguments.get("command_id")),
            "doctor_flow": lambda q: q.doctor_flow(arguments.get("flow_ref")),
            "explain_error": lambda q: q.explain_error(arguments.get("event_or_attempt_id")),
        }
        handler = handlers.get(method)
        if handler is None:
            raise _fail("助手不提供这个查询工具：%s" % method, method=method)
        with self._store() as store:
            q = self._query_tools(store)
            return handler(q)

    def assistant_ask(self, question: str) -> dict:
        qtext = str(question or "").strip()
        if not qtext:
            raise _fail("问题不能为空")
        lower = qtext.lower()
        with self._store() as store:
            q = self._query_tools(store)
            if any(word in qtext for word in ("审批", "待批", "approval")):
                data = q.list_pending_approvals()
                count = data.get("count", 0)
                lines = ["当前有 %d 条待人工审批的命令。" % count]
                for item in data.get("approvals") or []:
                    lines.append("- %s：%s（%s），到期 %s" % (
                        item.get("approval_id"), item.get("type"),
                        item.get("command_id"), item.get("expires_at")))
                if not count:
                    lines.append("没有待审批项；L2 命令会停在这里等人类批准。")
                return {"ok": True, "answer": "\n".join(lines), "data": data, "trust": "data"}
            if any(word in qtext for word in ("agent", "代理", "值班", "成员")):
                data = q.list_agents({"limit": 100})
                agents = data.get("agents") or []
                lines = ["当前可重建出 %d 个 Agent Attempt。" % len(agents)]
                for item in agents[:12]:
                    lines.append("- %s · %s · %s/%s/%s · %s" % (
                        item.get("agent_id"), item.get("state"), item.get("harness"),
                        item.get("provider"), item.get("model"), item.get("stage_id")))
                return {"ok": True, "answer": "\n".join(lines), "data": data, "trust": "data"}
            if any(word in qtext for word in ("失败", "错误", "error", "blocked")):
                data = q.list_runs({"limit": 50})
                bad = [r for r in (data.get("runs") or []) if r.get("state") in ("failed", "blocked", "cancelled")]
                lines = ["最近 %d 条运行里有 %d 条处于失败/阻塞/取消。" % (
                    len(data.get("runs") or []), len(bad))]
                for run in bad[-8:]:
                    lines.append("- %s：%s（%s）" % (
                        run.get("run_id"), run.get("state"), run.get("reason") or "未写原因"))
                return {"ok": True, "answer": "\n".join(lines), "data": {"bad_runs": bad},
                        "trust": "data"}
            if any(word in qtext for word in ("运行", "run", "进度")):
                data = q.list_runs({"limit": 50})
                runs = data.get("runs") or []
                lines = ["最近 %d 条运行。" % len(runs)]
                for run in runs[-10:]:
                    lines.append("- %s · %s · %s" % (
                        run.get("run_id"), run.get("state"), run.get("workflow_id")))
                return {"ok": True, "answer": "\n".join(lines), "data": data, "trust": "data"}
            if any(word in qtext for word in ("工作流", "workflow", "流程")):
                workflows = self.list_workflows()
                lines = ["工作流库里有 %d 个包。" % len(workflows)]
                for item in workflows:
                    lines.append("- %s：%s（%d 节点，校验%s）" % (
                        item.get("id"), item.get("name"), item.get("node_count", 0),
                        "通过" if (item.get("validation") or {}).get("ok") else "有错"))
                return {"ok": True, "answer": "\n".join(lines),
                        "data": {"workflows": workflows}, "trust": "data"}
        return {
            "ok": True,
            "answer": (
                "我是工作台助手的只读查询层：可以问我“待审批”“运行状态”"
                "“Agent 值班”“失败原因”“工作流健康”。\n"
                "我不能批准任何命令；需要写操作时，只能通过提议通道生成 L2 命令，"
                "再由人类在审批台确认。"
            ),
            "data": {},
            "trust": "data",
        }

    def assistant_propose(self, payload: dict) -> dict:
        binding_id = str(payload.get("binding_id") or "demo")
        path = self._binding_path(binding_id)
        config = load_assistant_config(path)
        ctype = payload.get("type")
        target = payload.get("target")
        params = payload.get("params") if isinstance(payload.get("params"), dict) else {}
        reason = str(payload.get("reason") or "助手提议")
        if not ctype or not isinstance(target, dict):
            raise _fail("助手提议需要 type 与 target")
        expected = payload.get("expected_revision")
        if not expected:
            with self._store() as store:
                expected = RevisionReader(store, self.data_dir).current(target, params=params)
        with self._store() as store:
            control = ControlPlane(store, self.data_dir, assistant_config=config)
            try:
                return propose_platform_command(
                    control,
                    type=ctype, target=target, parameters=params,
                    expected_revision=expected, reason=reason,
                    assistant_name=(config or {}).get("name"),
                )
            finally:
                control.close_thread_resources()


def io_bytes(data: bytes):
    """小包装：把 bytes 变成 BytesIO（延迟导入，保持标准库零依赖）。"""
    import io
    return io.BytesIO(data)
