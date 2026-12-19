#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分享包导出（M8-T1）。

把一个已过 M1 十项校验的工作流包导成"分享包"目录：

- flow.json：每个 node 的 harness 置 null；去掉一切本机绝对路径；provider／model／prompt
  作为参考实现保留。
- README.md：原包有就原样拷；没有就按 flow 生成一份最小说明。
- meta.json：分享包元信息（format=cafe.share、来源工作流 id 与 hash、导出时间、导出器）。
- prompts/、schemas/：原样拷。
- .gitignore：挡住 .env、*.key 以及文件名里带 token／credential／secret 的凭据文件。
- MANIFEST.sha256.json：用 flowpkg.write_manifest 重算。

硬约束：
- 源包校验不过（有 ERROR 级 finding）→ 抛 PlatformError(PRECONDITION_FAILED)，一个文件都不许写。
- 导出后必须再跑一次 flowpkg.validate(out_dir)；不过就报错并删掉刚写的输出目录。
- 导出物里不许出现密钥样式（sk-…、Bearer …、api_key=…、password=… 等）；
  api_key_env 只允许留环境变量名。
- 分享包不含绝对路径。

只用标准库，零依赖。不许改 platform/flowpkg.py（本模块只调用它）。
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# platform/ 自己就是导入根（照 platform/cli.py 的做法）。
_HERE = Path(__file__).resolve().parent.parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import flowpkg  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EXEMPT_LAST_WORDS, SENSITIVE_WORDS, redact  # noqa: E402

__all__ = [
    "export_package",
    "SHARE_FORMAT",
    "SHARE_FORMAT_VERSION",
    "EXPORTER",
    "GITIGNORE_TEXT",
]


#: 分享包 meta.json 的格式标识与版本。
SHARE_FORMAT = "cafe.share"
SHARE_FORMAT_VERSION = "1.0.0"

#: 导出器标识。
EXPORTER = "cafe"

#: 分享包自带的 .gitignore：挡住凭据类文件。
GITIGNORE_TEXT = """# 分享包不收凭据文件
.env
.env.*
*.key
*.pem
*.p12
*token*
*Token*
*TOKEN*
*secret*
*Secret*
*SECRET*
*credential*
*Credential*
*CREDENTIAL*
*凭据*
*密码*
"""

#: 需要检查"是不是包内相对路径"的键。
_PATH_KEYS = ("path", "file", "dir", "schema", "template_file", "system_file")

#: 键名以这些结尾的，也当路径看。
_PATH_KEY_SUFFIXES = ("_path", "_file")

#: 绝对路径样式（本机常见根目录）。
_ABS_PATH_RE = re.compile(
    r"(?<![\w:/])/(?:Users|home|root|opt|var|tmp|etc|usr|private|Volumes|Applications|mnt|srv)(?:/|\b)"
)

#: Windows 盘符路径。
_WIN_ABS_RE = re.compile(r"(?<![\w])[A-Za-z]:[\\/]")

#: 环境变量名的样子：只允许大写字母、数字与下划线。
_ENV_NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")


#: 文本里的密钥样式。
_SECRET_TEXT_RES = (
    re.compile(r"sk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]{8,}"),
    re.compile(r"(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(
        r"(?i)\b(?:api[_-]?key|apikey)(?!_env)\s*[:=]\s*[\"']?[^\s\"',}]{4,}"
    ),
    re.compile(
        r"(?i)\b(?:password|passwd|pwd|secret[_-]?key|secret)(?!_env)\s*[:=]\s*[\"']?[^\s\"',}]{4,}"
    ),
    re.compile(
        r"(?i)\b(?:access[_-]?token|auth[_-]?token|bearer[_-]?token)(?!_env)\s*[:=]\s*[\"']?[^\s\"',}]{4,}"
    ),
)


# --------------------------------------------------------------------------
# 工具
# --------------------------------------------------------------------------
def _split_words(key):
    """把键名切成词：下划线、短横线、点是分隔符，驼峰是边界。"""
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", key)
    spaced = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", spaced)
    return [part.lower() for part in re.split(r"[_\-.\s]+", spaced) if part]


def _is_sensitive_key(key):
    """敏感键判定（照 core.events 的口径），但"末词是 env"要放过。

    api_key_env 这类键的值是环境变量名，不是密钥值，允许原样保留。
    """
    if not isinstance(key, str):
        return False
    words = _split_words(key)
    if not words:
        return False
    if words[-1] in EXEMPT_LAST_WORDS:
        return False
    if words[-1] == "env":
        return False
    return any(word in SENSITIVE_WORDS for word in words)


def _is_env_name_key(key):
    """键是不是"环境变量名"型（api_key_env、token_env …）。"""
    words = _split_words(key) if isinstance(key, str) else []
    if not words or words[-1] != "env":
        return False
    return any(word in SENSITIVE_WORDS for word in words)


def _is_path_key(key):
    if not isinstance(key, str):
        return False
    if key in _PATH_KEYS:
        return True
    return key.endswith(_PATH_KEY_SUFFIXES)


def _check_relative_path(value, where):
    """路径字段必须是包内相对路径；绝对路径或含 .. 就抛错。"""
    if not isinstance(value, str) or not value.strip():
        return
    normalized = value.replace("\\", "/")
    if normalized.startswith("/") or normalized.startswith("~") or _WIN_ABS_RE.search(value):
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "分享包不许带绝对路径：%s = %r" % (where, value),
            details={"where": where, "value": value},
        )
    if ".." in normalized.split("/"):
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "分享包不许带越界路径：%s = %r" % (where, value),
            details={"where": where, "value": value},
        )


def _walk_strings(obj):
    """遍历所有字符串值（含字典的键）。"""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for key, value in obj.items():
            yield key
            for item in _walk_strings(value):
                yield item
    elif isinstance(obj, (list, tuple)):
        for value in obj:
            for item in _walk_strings(value):
                yield item


def _walk_json(obj, path=""):
    """遍历所有 (键路径, 键, 值)。"""
    if isinstance(obj, dict):
        for key, value in obj.items():
            here = "%s.%s" % (path, key) if path else str(key)
            yield here, key, value
            for item in _walk_json(value, here):
                yield item
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            here = "%s[%d]" % (path, index)
            yield here, None, value
            for item in _walk_json(value, here):
                yield item


def _clean_output(out_dir, created):
    """导出失败时的清理：自己建的就整个删，本来就有（空目录）的就清空。"""
    try:
        if created:
            shutil.rmtree(str(out_dir), ignore_errors=True)
        elif out_dir.is_dir():
            for entry in list(out_dir.iterdir()):
                if entry.is_dir() and not entry.is_symlink():
                    shutil.rmtree(str(entry), ignore_errors=True)
                else:
                    try:
                        entry.unlink()
                    except OSError:
                        pass
    except OSError:
        pass



# --------------------------------------------------------------------------
# flow.json 的改写
# --------------------------------------------------------------------------
def _sanitize_flow(flow, src_dir):
    """把 flow 改成可分享的形状：harness 置 null，路径必须是包内相对路径。"""
    if not isinstance(flow, dict):
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED, "flow.json 顶层必须是对象"
        )
    nodes = flow.get("nodes")
    if not isinstance(nodes, list):
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "flow.json 的 nodes 必须是数组",
        )
    for index, node in enumerate(nodes):
        if not isinstance(node, dict):
            continue
        node_id = node.get("id")
        # 绑定交给对方本机：harness 一律置 null。
        node["harness"] = None
        for where, key, value in _walk_json(node):
            if key is None or not _is_path_key(key):
                continue
            _check_relative_path(value, "%s.%s" % (node_id or index, where))
    # 任何字符串里都不许出现源包的绝对路径。
    src_text = str(src_dir)
    for text in _walk_strings(flow):
        if src_text and src_text in text:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "flow.json 里出现了本机绝对路径，不许导出：%r" % text,
                details={"value": text},
            )
    return flow


def _build_readme(flow, exported_id, source_id, source_hash):
    """原包没有 README 时，按 flow 生成一份最小说明。"""
    identity = flow.get("identity") if isinstance(flow.get("identity"), dict) else {}
    roles = flow.get("roles") if isinstance(flow.get("roles"), dict) else {}
    about = flow.get("about") if isinstance(flow.get("about"), dict) else {}
    lines = []
    lines.append("# %s" % (identity.get("name") or exported_id))
    lines.append("")
    lines.append("Model Cafe 分享包：由工作流 %s 导出。" % source_id)
    lines.append("")
    lines.append("- 工作流 id：%s" % exported_id)
    lines.append("- 名称：%s" % (identity.get("name") or exported_id))
    lines.append("- 版本：%s" % (identity.get("version") or "（未声明）"))
    lines.append("- 来源工作流：%s" % source_id)
    lines.append("- 来源 workflow_hash：%s" % source_hash)
    lines.append("")
    if about.get("summary"):
        lines.append("## 概要")
        lines.append("")
        lines.append(str(about["summary"]))
        lines.append("")
    lines.append("## 角色")
    lines.append("")
    if roles:
        for name in sorted(roles):
            role = roles.get(name)
            needs = role.get("needs") if isinstance(role, dict) else None
            needs_text = (
                "、".join(str(x) for x in needs) if isinstance(needs, list) else "（未声明）"
            )
            lines.append("- %s：needs = %s" % (name, needs_text))
    else:
        lines.append("- （本包没有声明角色）")
    lines.append("")
    lines.append("## 节点顺序")
    lines.append("")
    for index, node in enumerate(flow.get("nodes") or [], start=1):
        if not isinstance(node, dict):
            continue
        outputs = []
        for port in node.get("outputs") or []:
            if isinstance(port, dict) and port.get("path"):
                outputs.append(str(port.get("path")))
        lines.append(
            "%d. %s（%s，角色 %s，模式 %s）→ %s"
            % (
                index,
                node.get("id"),
                node.get("title") or node.get("id"),
                node.get("role") or "（无）",
                node.get("mode") or "（无）",
                "、".join(outputs) if outputs else "（无产物）",
            )
        )
    lines.append("")
    lines.append("## 产物")
    lines.append("")
    produces = about.get("produces")
    if isinstance(produces, list) and produces:
        for item in produces:
            lines.append("- %s" % item)
    else:
        seen = []
        for node in flow.get("nodes") or []:
            if not isinstance(node, dict):
                continue
            for port in node.get("outputs") or []:
                if isinstance(port, dict) and port.get("path"):
                    path = str(port.get("path"))
                    if path not in seen:
                        seen.append(path)
        for item in seen:
            lines.append("- %s" % item)
    lines.append("")
    lines.append("## 说明")
    lines.append("")
    lines.append(
        "本包是分享件：不含本机绑定、密钥值与绝对路径。角色的 harness 绑定由对方本机决定；"
        "provider／model／prompt 只是参考实现。"
    )
    lines.append("")
    return "\n".join(lines)



# --------------------------------------------------------------------------
# 密钥扫描
# --------------------------------------------------------------------------
def _scan_text_for_secrets(text):
    """文本里的密钥样式。返回第一条命中（没有就返回 None）。"""
    if redact(text) != text:
        return "文本里有 sk- / Bearer 样式的串"
    for index, pattern in enumerate(_SECRET_TEXT_RES, start=1):
        if pattern.search(text):
            # 不回显命中的字符串，避免错误信息/事件载荷泄露密钥。
            return "文本里有密钥样式（规则 #%d）" % index
    match = _ABS_PATH_RE.search(text)
    if match:
        return "文本里有绝对路径：%r" % match.group(0)[:60]
    match = _WIN_ABS_RE.search(text)
    if match:
        return "文本里有绝对路径：%r" % match.group(0)[:60]
    return None


def _scan_json_for_secrets(obj):
    """JSON 里的密钥：敏感键的值、以及环境变量名键的值必须是变量名。"""
    for where, key, value in _walk_json(obj):
        if key is None:
            continue
        if _is_env_name_key(key):
            if not isinstance(value, str) or not value.strip():
                continue
            if not _ENV_NAME_RE.match(value.strip()):
                return "%s：%s 只允许留环境变量名（当前值格式不合法，已隐去）" % (
                    where,
                    key,
                )
            continue
        if not _is_sensitive_key(key):
            continue
        if value is None or value == "" or value == "***":
            continue
        return "%s：%s 的值像是密钥，导出物不许带" % (where, key)
    return None


def _scan_output(out_dir):
    """扫一遍输出目录。返回第一条问题（没有就返回 None）。"""
    for root, dirs, files in os.walk(str(out_dir)):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted(files):
            full = os.path.join(root, name)
            rel = os.path.relpath(full, str(out_dir)).replace(os.sep, "/")
            if rel == flowpkg.MANIFEST_NAME:
                continue
            try:
                with open(full, "r", encoding="utf-8") as handle:
                    text = handle.read()
            except (OSError, UnicodeDecodeError):
                continue
            problem = _scan_text_for_secrets(text)
            if problem:
                return "%s：%s" % (rel, problem)
            if name.endswith(".json"):
                try:
                    obj = json.loads(text)
                except ValueError:
                    continue
                problem = _scan_json_for_secrets(obj)
                if problem:
                    return "%s：%s" % (rel, problem)
    return None


# --------------------------------------------------------------------------
# git
# --------------------------------------------------------------------------
def _git_init(out_dir, version):
    """在输出目录里 git init 并首次提交，打 tag v<version>。"""
    git = shutil.which("git")
    if not git:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "git 不可用，不许静默跳过建仓：%s" % out_dir,
            details={"out": str(out_dir)},
        )
    env = dict(os.environ)
    env.update(
        {
            "GIT_AUTHOR_NAME": EXPORTER,
            "GIT_AUTHOR_EMAIL": "%s@localhost" % EXPORTER,
            "GIT_COMMITTER_NAME": EXPORTER,
            "GIT_COMMITTER_EMAIL": "%s@localhost" % EXPORTER,
        }
    )

    def run(argv, message):
        try:
            proc = subprocess.run(
                [git] + list(argv),
                cwd=str(out_dir),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as exc:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "git %s 失败：%s" % (message, exc),
                details={"out": str(out_dir)},
            ) from exc
        if proc.returncode != 0:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "git %s 失败：%s"
                % (message, (proc.stderr or proc.stdout or "").strip()[:400]),
                details={"out": str(out_dir), "returncode": proc.returncode},
            )

    run(["init", "-q"], "init")
    run(["add", "-A"], "add")
    run(["commit", "-q", "-m", "导出分享包"], "commit")
    if version:
        run(["tag", "v%s" % version], "tag")



# --------------------------------------------------------------------------
# 主流程
# --------------------------------------------------------------------------
def export_package(src_dir, out_dir, *, events=None, git=False):
    """把工作流包导成分享包。

    返回 {"out", "workflow_id", "workflow_hash", "files", "git"}。
    """
    src = Path(src_dir).expanduser().resolve()
    out = Path(out_dir).expanduser().resolve()

    if not src.is_dir():
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "工作流包目录不存在：%s" % src,
            details={"src": str(src)},
        )
    if out == src or src in out.parents or out in src.parents:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "输出目录不许与源包互相包含：src=%s out=%s" % (src, out),
            details={"src": str(src), "out": str(out)},
        )

    # ---- 前置校验：有 ERROR 一个文件都不许写 ----
    findings = flowpkg.validate(str(src))
    errors = [f for f in findings if f.level == "ERROR"]
    if errors:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "源包未通过十项校验，不许导出：%s" % "；".join(str(f) for f in errors[:5]),
            details={
                "src": str(src),
                "findings": [str(f) for f in findings],
                "errors": [str(f) for f in errors],
            },
        )

    flow = flowpkg.load_json(os.path.join(str(src), flowpkg.FLOW_NAME))
    identity = flow.get("identity") if isinstance(flow.get("identity"), dict) else {}
    source_id = identity.get("id")
    source_hash = flowpkg.workflow_hash(str(src))

    if out.exists():
        if not out.is_dir():
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "输出路径不是目录：%s" % out,
                details={"out": str(out)},
            )
        if any(out.iterdir()):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "输出目录已存在且非空，不许覆盖：%s" % out,
                details={"out": str(out)},
            )

    exported = _sanitize_flow(json.loads(json.dumps(flow)), src)
    exported_identity = exported.get("identity")
    if not isinstance(exported_identity, dict):
        exported_identity = {}
        exported["identity"] = exported_identity
    # flowpkg 的第 01 项要求 identity.id 与目录名一致：分享目录叫什么，工作流 id 就是什么。
    exported_id = out.name
    exported_identity["id"] = exported_id
    version = exported_identity.get("version")

    created = not out.exists()
    out.mkdir(parents=True, exist_ok=True)
    try:
        # flow.json
        with open(out / flowpkg.FLOW_NAME, "w", encoding="utf-8") as handle:
            json.dump(exported, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
        # README.md：原包有就原样拷，没有就按 flow 生成
        readme_src = src / "README.md"
        if readme_src.is_file():
            shutil.copyfile(str(readme_src), str(out / "README.md"))
        else:
            (out / "README.md").write_text(
                _build_readme(exported, exported_id, source_id, source_hash),
                encoding="utf-8",
            )
        # prompts/、schemas/ 等子目录原样拷
        for entry in sorted(src.iterdir()):
            if not entry.is_dir() or entry.name == ".git":
                continue
            shutil.copytree(str(entry), str(out / entry.name))
        # meta.json
        meta = {
            "id": exported_id,
            "format": SHARE_FORMAT,
            "format_version": SHARE_FORMAT_VERSION,
            "source_workflow_id": source_id,
            "source_workflow_hash": source_hash,
            "exported_at": datetime.now(timezone.utc)
            .astimezone()
            .isoformat(timespec="seconds"),
            "exporter": EXPORTER,
        }
        with open(out / flowpkg.META_NAME, "w", encoding="utf-8") as handle:
            json.dump(meta, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
        # .gitignore
        (out / ".gitignore").write_text(GITIGNORE_TEXT, encoding="utf-8")
        # 清单：用 flowpkg 重算
        manifest = flowpkg.write_manifest(str(out))

        # ---- 导出后复核 ----
        after = flowpkg.validate(str(out))
        after_errors = [f for f in after if f.level == "ERROR"]
        if after_errors:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "导出物没过十项校验，已删掉输出目录：%s"
                % "；".join(str(f) for f in after_errors[:5]),
                details={"out": str(out), "findings": [str(f) for f in after]},
            )
        problem = _scan_output(out)
        if problem:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "导出物里有密钥或绝对路径，已删掉输出目录：%s" % problem,
                details={"out": str(out), "problem": problem},
            )
        if git:
            if not version:
                raise PlatformError(
                    ErrorCategory.PRECONDITION_FAILED,
                    "flow.json 的 identity.version 缺失，打不了 tag",
                    details={"out": str(out)},
                )
            _git_init(out, version)
    except BaseException:
        _clean_output(out, created)
        raise

    workflow_hash = flowpkg.workflow_hash(str(out))
    file_count = len(manifest.get("files") or [])

    if events is not None:
        events.append(
            "share.exported",
            payload={
                "source": str(src),
                "out": str(out),
                "workflow_id": exported_id,
                "workflow_hash": workflow_hash,
                "file_count": file_count,
            },
        )

    return {
        "out": str(out),
        "workflow_id": exported_id,
        "workflow_hash": workflow_hash,
        "files": file_count,
        "git": bool(git),
    }
