#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""项目初始化与版本基线。

契约：M2-架构契约与分工.md 第 6 节（对应 v6 第 5.0 节）。

规则要点：
- 只用 Python 3.13 标准库；所有 git 调用走 subprocess 的 argv 数组，不拼 shell。
- 提交身份只写仓库级配置（git config --local），绝不写全局配置。
- 已在仓库且工作区脏：默认拒绝（PlatformError / PRECONDITION_FAILED），
  显式 allow_dirty=True 才继续，脏路径只登记，不替用户提交。
- 不 rebase、不 amend、不动用户已有仓库的历史。

TODO: platform/core/errors.py 由 T1 提供。本模块优先按包路径导入 core.errors；
      导入不到时回退到同名的本地等价实现，保证本模块可独立运行。
      T1 落地后应走真实实现（分类与接口完全一致）。
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

__all__ = [
    "ErrorCategory",
    "PlatformError",
    "RepoState",
    "Baseline",
    "GITIGNORE_ENTRIES",
    "PROJECT_MANIFEST_NAME",
    "detect",
    "ensure_baseline",
    "verify_project_manifest",
    "scan_project_secrets",
    "rebaseline_project",
    "create_worktree",
    "remove_worktree",
    "freeze_tag",
]


# --------------------------------------------------------------------------
# 错误类型：优先用 T1 的 platform/core/errors.py，导入不到才用等价回退实现
# --------------------------------------------------------------------------
def _load_errors():
    try:
        from core.errors import ErrorCategory, PlatformError  # type: ignore

        return ErrorCategory, PlatformError
    except Exception:
        pass
    try:
        from platform.core.errors import ErrorCategory, PlatformError  # type: ignore

        return ErrorCategory, PlatformError
    except Exception:
        pass
    here = Path(__file__).resolve().parent / "core" / "errors.py"
    if here.is_file():
        spec = importlib.util.spec_from_file_location("platform_core_errors", str(here))
        if spec and spec.loader:
            mod = importlib.util.module_from_spec(spec)
            sys.modules.setdefault("platform_core_errors", mod)
            spec.loader.exec_module(mod)
            # 让后续按包路径导入的调用方拿到同一个类对象
            sys.modules.setdefault("core.errors", mod)
            return mod.ErrorCategory, mod.PlatformError
    return _fallback_errors()


def _fallback_errors():
    class ErrorCategory(str, Enum):
        PRECONDITION_FAILED = "precondition_failed"
        VERSION_INCOMPATIBLE = "version_incompatible"
        AUTH_FAILED = "auth_failed"
        PROTOCOL_ERROR = "protocol_error"
        MODEL_ERROR = "model_error"
        USAGE_LIMIT = "usage_limit"
        PROCESS_LOST = "process_lost"
        TIMEOUT = "timeout"
        CANCELLED = "cancelled"
        PERMISSION_DENIED = "permission_denied"
        IO_ERROR = "io_error"
        INTERNAL = "internal"

    class PlatformError(Exception):
        def __init__(self, category, message, *, retryable=False, details=None):
            super().__init__(message)
            self.category = category
            self.message = message
            self.retryable = retryable
            self.details = dict(details or {})

        def to_dict(self):
            return {
                "category": self.category,
                "message": self.message,
                "retryable": self.retryable,
                "details": self.details,
            }

    return ErrorCategory, PlatformError


ErrorCategory, PlatformError = _load_errors()


# --------------------------------------------------------------------------
# 常量
# --------------------------------------------------------------------------

#: .gitignore 固定条目（契约 6.2）
GITIGNORE_ENTRIES = (
    ".cafe/",
    ".model-cafe/",
    "runs/",
    "snapshots/",
    "data/",
    "node_modules/",
    "__pycache__/",
    "*.pyc",
    ".DS_Store",
    ".env",
    ".env.*",
    "*.key",
    "*.pem",
    "id_rsa",
    "id_rsa.*",
    "*.p12",
)

#: 平台默认提交身份
PLATFORM_DEFAULT_IDENTITY = ("model-cafe", "model-cafe@localhost")

#: 基线提交说明
BASELINE_COMMIT_MESSAGE = "chore: model-cafe baseline"

#: 项目级 SHA-256 完整性清单（随基线提交进项目自己的 git 仓库）
PROJECT_MANIFEST_NAME = "PROJECT.sha256.json"
PROJECT_MANIFEST_SCHEMA = 1


@dataclass(frozen=True)
class RepoState:
    is_repo: bool
    head: str | None
    branch: str | None
    clean: bool
    dirty_paths: list[str]
    git_version: str


@dataclass(frozen=True)
class Baseline:
    created_repo: bool
    baseline_commit: str | None
    branch: str | None
    dirty_paths: list[str]
    identity: dict
    gitignore_written: bool
    gitignore_appended: list[str]
    gitignore_missing: list[str]   # 已是仓库时缺失的 .gitignore 条目；平台不替用户写，只登记
    # 项目级 SHA-256 清单：新初始化仓库时生成并随基线提交；已有用户仓库不写入。
    manifest_path: str | None = None
    manifest_sha256: str | None = None
    manifest_files: int = 0


# --------------------------------------------------------------------------
# git 调用helper
# --------------------------------------------------------------------------
def _git(args, cwd, *, check=True):
    """执行 git 命令。argv 数组形式，不经 shell。"""
    argv = ["git"] + [str(a) for a in args]
    try:
        proc = subprocess.run(
            argv,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError as exc:
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "找不到 git 可执行文件",
            details={"argv": argv},
        ) from exc
    except OSError as exc:
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            f"无法执行 git: {exc}",
            details={"argv": argv},
        ) from exc
    if check and proc.returncode != 0:
        raise PlatformError(
            ErrorCategory.INTERNAL,
            "git 命令失败: git " + " ".join(argv[1:]),
            details={
                "argv": argv,
                "returncode": proc.returncode,
                "stderr": (proc.stderr or "").strip()[:2000],
            },
        )
    return proc


def _abs_dir(path) -> Path:
    """把入参转成绝对目录路径；不存在则报 IO_ERROR。"""
    p = Path(path).expanduser()
    if not p.is_absolute():
        p = Path.cwd() / p
    p = Path(os.path.normpath(str(p)))
    if not p.is_dir():
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            f"路径不存在或不是目录: {p}",
            details={"path": str(p)},
        )
    return p


def _abs_path(path) -> Path:
    p = Path(path).expanduser()
    if not p.is_absolute():
        p = Path.cwd() / p
    return Path(os.path.normpath(str(p)))


def _git_version() -> str:
    proc = _git(["--version"], cwd=Path.cwd(), check=False)
    return (proc.stdout or "").strip()


def _unquote_path(value: str) -> str:
    """git 对含特殊字符的路径会加引号与转义，这里做还原。"""
    if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
        inner = value[1:-1]
        out = []
        i = 0
        while i < len(inner):
            ch = inner[i]
            if ch != "\\":
                out.append(ch)
                i += 1
                continue
            i += 1
            if i >= len(inner):
                out.append("\\")
                break
            nxt = inner[i]
            if nxt == "n":
                out.append("\n")
                i += 1
            elif nxt == "t":
                out.append("\t")
                i += 1
            elif nxt == "r":
                out.append("\r")
                i += 1
            elif nxt == '"':
                out.append('"')
                i += 1
            elif nxt == "\\":
                out.append("\\")
                i += 1
            elif nxt in "01234567":
                oct_digits = ""
                while i < len(inner) and len(oct_digits) < 3 and inner[i] in "01234567":
                    oct_digits += inner[i]
                    i += 1
                out.append(chr(int(oct_digits, 8)))
            else:
                out.append(nxt)
                i += 1
        return "".join(out)
    return value


def _status_paths(repo_dir) -> list[str]:
    """git status --porcelain 的路径列表（含未跟踪文件，仓库相对路径）。"""
    proc = _git(["status", "--porcelain"], cwd=repo_dir, check=False)
    if proc.returncode != 0:
        return []
    paths = []
    for line in (proc.stdout or "").splitlines():
        if not line.strip():
            continue
        rest = line[3:] if len(line) > 3 else ""
        if " -> " in rest:
            # 重命名/复制条目取新路径
            rest = rest.split(" -> ", 1)[1]
        paths.append(_unquote_path(rest.strip()))
    return paths


# --------------------------------------------------------------------------
# 检测
# --------------------------------------------------------------------------
def detect(path, *, own_root=False) -> RepoState:
    """检测目录是否在 git 仓库里；已在仓库则记录 HEAD、分支与脏文件。

    own_root=True 时要求该目录本身就是仓库根（目录下有自己的 .git），
    用于项目级基线：避免把外层仓库误当成项目自己的版本控制。
    """
    repo_dir = _abs_dir(path)
    version = _git_version()
    if own_root:
        top = _git(["rev-parse", "--show-toplevel"], cwd=repo_dir, check=False)
        if top.returncode != 0 or not (top.stdout or "").strip():
            return RepoState(False, None, None, False, [], version)
        if os.path.realpath(top.stdout.strip()) != os.path.realpath(str(repo_dir)):
            return RepoState(False, None, None, False, [], version)
    probe = _git(["rev-parse", "--is-inside-work-tree"], cwd=repo_dir, check=False)
    if probe.returncode != 0 or (probe.stdout or "").strip() != "true":
        return RepoState(
            is_repo=False,
            head=None,
            branch=None,
            clean=False,
            dirty_paths=[],
            git_version=version,
        )
    head_proc = _git(["rev-parse", "HEAD"], cwd=repo_dir, check=False)
    head = head_proc.stdout.strip() if head_proc.returncode == 0 else None
    branch_proc = _git(["symbolic-ref", "--quiet", "--short", "HEAD"], cwd=repo_dir, check=False)
    branch = branch_proc.stdout.strip() if branch_proc.returncode == 0 else None
    dirty = _status_paths(repo_dir)
    return RepoState(
        is_repo=True,
        head=head,
        branch=branch,
        clean=not dirty,
        dirty_paths=dirty,
        git_version=version,
    )


# --------------------------------------------------------------------------
# .gitignore
# --------------------------------------------------------------------------
def _missing_gitignore_entries(repo_dir) -> list[str]:
    """只读地算出 .gitignore 里缺失的固定条目；文件不存在则全部缺失。"""
    gi = repo_dir / ".gitignore"
    if not gi.exists():
        return list(GITIGNORE_ENTRIES)
    text = gi.read_text(encoding="utf-8", errors="replace")
    present = {line.strip() for line in text.splitlines()}
    return [entry for entry in GITIGNORE_ENTRIES if entry not in present]


def _write_gitignore(repo_dir) -> tuple[bool, list[str]]:
    """只对平台自己初始化的仓库调用：返回 (是否整份写入, 追加的条目)。

    文件不存在则整份写入；已存在则不覆盖用户内容，只追加缺失条目。
    """
    gi = repo_dir / ".gitignore"
    if not gi.exists():
        gi.write_text("\n".join(GITIGNORE_ENTRIES) + "\n", encoding="utf-8")
        return True, []
    text = gi.read_text(encoding="utf-8", errors="replace")
    present = {line.strip() for line in text.splitlines()}
    missing = [entry for entry in GITIGNORE_ENTRIES if entry not in present]
    if missing:
        prefix = "" if (not text or text.endswith("\n")) else "\n"
        with gi.open("a", encoding="utf-8") as fh:
            fh.write(prefix + "\n".join(missing) + "\n")
    return False, missing


# --------------------------------------------------------------------------
# 提交身份（只写仓库级配置）
# --------------------------------------------------------------------------
def _ensure_identity(repo_dir, name, email) -> dict:
    local_name = _git(["config", "--local", "user.name"], cwd=repo_dir, check=False)
    local_email = _git(["config", "--local", "user.email"], cwd=repo_dir, check=False)
    have_name = local_name.returncode == 0 and bool(local_name.stdout.strip())
    have_email = local_email.returncode == 0 and bool(local_email.stdout.strip())
    if have_name and have_email:
        return {
            "name": local_name.stdout.strip(),
            "email": local_email.stdout.strip(),
            "source": "repo_config",
        }
    final_name = local_name.stdout.strip() if have_name else name
    final_email = local_email.stdout.strip() if have_email else email
    _git(["config", "--local", "user.name", final_name], cwd=repo_dir)
    _git(["config", "--local", "user.email", final_email], cwd=repo_dir)
    return {"name": final_name, "email": final_email, "source": "platform_default"}


# --------------------------------------------------------------------------
# 初始化与基线
# --------------------------------------------------------------------------
def _init_repo(repo_dir) -> None:
    proc = _git(["init", "-b", "main"], cwd=repo_dir, check=False)
    if proc.returncode != 0:
        # 老版本 git 不支持 -b：退回 git init 再把 HEAD 指向 main
        _git(["init"], cwd=repo_dir)
        _git(["symbolic-ref", "HEAD", "refs/heads/main"], cwd=repo_dir, check=False)


def _tracked_paths(repo_dir) -> list[str]:
    """git 索引里的文件路径（已 git add 的内容），按字典序稳定排序。"""
    proc = _git(["ls-files", "-z"], cwd=repo_dir)
    return sorted(p for p in (proc.stdout or "").split("\0") if p)


def _file_sha256(path: Path) -> tuple[int, str]:
    """计算单个项目文件的 (bytes, sha256)。符号链接按链接目标文本计算。"""
    if path.is_symlink():
        data = os.readlink(path).encode("utf-8")
        return len(data), hashlib.sha256(data).hexdigest()
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(262144)
            if not chunk:
                break
            size += len(chunk)
            h.update(chunk)
    return size, h.hexdigest()


#: 项目基线前的轻量密钥扫描规则（只返回命中的规则名，不回显密钥值）。
_SECRET_SCAN_RULES = (
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("sk_style_key", re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}\b")),
    ("bearer_token", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]{16,}")),
    (
        "assigned_secret",
        re.compile(
            r"(?i)\b(?:api[_-]?key|apikey|secret[_-]?key|password|passwd|"
            r"access[_-]?token|auth[_-]?token)\s*[:=]\s*[\"']?[^\s\"',}]{8,}"
        ),
    ),
)

_BINARY_SCAN_SUFFIXES = frozenset({
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz",
    ".tar", ".tgz", ".db", ".sqlite", ".sqlite3", ".pyc", ".woff", ".woff2",
})


def scan_project_secrets(path, tracked_paths=None) -> list[dict]:
    """扫描项目文件中的疑似密钥；返回 [{path, rules}]，绝不把密钥值写进结果。"""
    repo_dir = _abs_dir(path)
    if tracked_paths is None:
        paths = []
        for item in sorted(repo_dir.rglob("*")):
            if not item.is_file() or ".git" in item.parts:
                continue
            rel = item.relative_to(repo_dir).as_posix()
            if rel == PROJECT_MANIFEST_NAME:
                continue
            paths.append(rel)
    else:
        paths = [p for p in tracked_paths if p != PROJECT_MANIFEST_NAME]
    findings = []
    for rel in paths:
        full = repo_dir / rel
        if not full.is_file() or full.is_symlink():
            continue
        if full.suffix.lower() in _BINARY_SCAN_SUFFIXES:
            continue
        try:
            if full.stat().st_size > 2 * 1024 * 1024:
                continue
            text = full.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        hits = [name for name, pattern in _SECRET_SCAN_RULES if pattern.search(text)]
        if hits:
            findings.append({"path": rel, "rules": hits})
    return findings


def _manifest_digest(files: list[dict]) -> str:
    canonical = json.dumps(
        files, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(canonical).hexdigest()


def _write_project_manifest(repo_dir, project_id=None) -> dict:
    """为已暂存的项目文件生成 PROJECT.sha256.json（不含清单自身）。"""
    files = []
    for rel in _tracked_paths(repo_dir):
        if rel == PROJECT_MANIFEST_NAME:
            continue
        full = repo_dir / rel
        if not full.exists() and not full.is_symlink():
            continue
        size, digest = _file_sha256(full)
        files.append({"path": rel, "bytes": size, "sha256": digest})
    manifest_sha = _manifest_digest(files)
    manifest = {
        "schema": PROJECT_MANIFEST_SCHEMA,
        "kind": "model-cafe-project-manifest",
        "tool": "model-cafe",
        "project_id": project_id,
        "manifest_sha256": manifest_sha,
        "file_count": len(files),
        "total_bytes": sum(item["bytes"] for item in files),
        "files": files,
    }
    target = repo_dir / PROJECT_MANIFEST_NAME
    target.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def _commit_baseline(repo_dir, *, project_id=None, scan_secrets=False) -> tuple[str, dict]:
    _git(["add", "-A"], cwd=repo_dir)
    if scan_secrets:
        findings = scan_project_secrets(repo_dir, _tracked_paths(repo_dir))
        if findings:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "检测到疑似密钥，拒绝建立项目基线",
                details={"findings": findings},
            )
    manifest = _write_project_manifest(repo_dir, project_id=project_id)
    _git(["add", PROJECT_MANIFEST_NAME], cwd=repo_dir)
    proc = _git(
        ["commit", "-m", BASELINE_COMMIT_MESSAGE, "--no-gpg-sign"],
        cwd=repo_dir,
        check=False,
    )
    if proc.returncode != 0:
        raise PlatformError(
            ErrorCategory.INTERNAL,
            "基线提交失败",
            details={"stderr": (proc.stderr or "").strip()[:2000]},
        )
    head = _git(["rev-parse", "HEAD"], cwd=repo_dir).stdout.strip()
    return head, manifest


def verify_project_manifest(path) -> dict:
    """校验项目级 Git 基线与 PROJECT.sha256.json。只读，不改工作区。

    检查：清单自身聚合哈希、每个登记文件的大小与 sha256、Git 已跟踪/未忽略文件
    是否与清单完全一致（发现篡改、缺失、未登记文件都返回 ok=False）。
    """
    repo_dir = _abs_dir(path)
    manifest_path = repo_dir / PROJECT_MANIFEST_NAME
    out = {
        "ok": False,
        "manifest_path": str(manifest_path),
        "manifest_sha256": None,
        "file_count": 0,
        "checked_files": 0,
        "git": None,
        "errors": [],
    }
    if not manifest_path.is_file():
        out["errors"].append("缺少项目清单：%s" % PROJECT_MANIFEST_NAME)
        return out
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        out["errors"].append("项目清单解析失败：%s" % exc)
        return out
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), list):
        out["errors"].append("项目清单格式非法")
        return out
    entries = []
    for item in manifest.get("files"):
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            out["errors"].append("项目清单存在非法条目")
            continue
        rel = item["path"].replace("\\", "/")
        if rel.startswith("/") or rel.startswith("~") or ".." in rel.split("/"):
            out["errors"].append("项目清单路径越界：%s" % item["path"])
            continue
        entries.append(item)
    out["manifest_sha256"] = manifest.get("manifest_sha256")
    out["file_count"] = len(entries)
    expected_sha = _manifest_digest(
        [{"path": e["path"], "bytes": e.get("bytes"), "sha256": e.get("sha256")} for e in entries]
    )
    if manifest.get("manifest_sha256") != expected_sha:
        out["errors"].append("项目清单聚合 sha256 不一致")
    declared = set()
    for item in entries:
        rel = item["path"]
        declared.add(rel)
        full = repo_dir / rel
        if not full.exists() and not full.is_symlink():
            out["errors"].append("登记文件缺失：%s" % rel)
            continue
        try:
            size, digest = _file_sha256(full)
        except OSError as exc:
            out["errors"].append("登记文件读不了：%s（%s）" % (rel, exc))
            continue
        out["checked_files"] += 1
        if size != item.get("bytes"):
            out["errors"].append("文件大小变化：%s" % rel)
        if digest != item.get("sha256"):
            out["errors"].append("文件 sha256 不符：%s" % rel)
    # Git 层面核对：已跟踪文件 + 未忽略的新文件必须与清单一致。
    state = detect(repo_dir, own_root=True)
    out["git"] = {
        "is_repo": bool(state.is_repo),
        "head": state.head,
        "branch": state.branch,
        "clean": bool(state.clean) if state.is_repo else None,
        "dirty_paths": list(state.dirty_paths or []),
    }
    if state.is_repo:
        tracked = [p for p in _tracked_paths(repo_dir) if p != PROJECT_MANIFEST_NAME]
        untracked_proc = _git(["ls-files", "--others", "--exclude-standard", "-z"], cwd=repo_dir, check=False)
        untracked = [p for p in (untracked_proc.stdout or "").split("\0") if p and p != PROJECT_MANIFEST_NAME]
        current = set(tracked) | set(untracked)
        for rel in sorted(current - declared):
            out["errors"].append("存在未登记文件：%s" % rel)
        for rel in sorted(declared - current):
            out["errors"].append("登记文件未被 Git 跟踪：%s" % rel)
    out["ok"] = not out["errors"]
    return out


def rebaseline_project(path, *, project_id=None,
                       message="chore: model-cafe rebaseline",
                       scan_secrets=True, allow_secrets=False) -> dict:
    """人工确认后重新基线化项目：重算 PROJECT.sha256.json 并提交新 commit。

    注意：这是对当前工作区差异的显式接受；不会 amend 或改写历史。
    """
    repo_dir = _abs_dir(path)
    state = detect(repo_dir, own_root=True)
    if not state.is_repo:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "不是项目自己的 Git 仓库，无法重新基线化",
            details={"path": str(repo_dir)},
        )
    _git(["add", "-A"], cwd=repo_dir)
    tracked = _tracked_paths(repo_dir)
    if scan_secrets and not allow_secrets:
        findings = scan_project_secrets(repo_dir, tracked)
        if findings:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "检测到疑似密钥，拒绝重新基线化；确认是测试夹具后可用 allow_secrets=True",
                details={"findings": findings},
            )
    manifest = _write_project_manifest(repo_dir, project_id=project_id)
    _git(["add", PROJECT_MANIFEST_NAME], cwd=repo_dir)
    proc = _git(
        ["commit", "-m", message, "--no-gpg-sign"],
        cwd=repo_dir,
        check=False,
    )
    combined = ((proc.stdout or "") + "\n" + (proc.stderr or "")).lower()
    if proc.returncode != 0 and "nothing to commit" not in combined:
        raise PlatformError(
            ErrorCategory.INTERNAL,
            "重新基线化提交失败",
            details={"stderr": (proc.stderr or "").strip()[:2000]},
        )
    head = _git(["rev-parse", "HEAD"], cwd=repo_dir).stdout.strip()
    branch_proc = _git(["symbolic-ref", "--quiet", "--short", "HEAD"], cwd=repo_dir, check=False)
    verify = verify_project_manifest(str(repo_dir))
    return {
        "ok": bool(verify.get("ok")),
        "project_id": project_id,
        "baseline_commit": head,
        "branch": branch_proc.stdout.strip() if branch_proc.returncode == 0 else None,
        "committed": proc.returncode == 0,
        "manifest_path": PROJECT_MANIFEST_NAME,
        "manifest_sha256": manifest.get("manifest_sha256"),
        "manifest_files": len(manifest.get("files") or []),
        "verify": verify,
    }


def ensure_baseline(path, *, allow_dirty=False, identity=PLATFORM_DEFAULT_IDENTITY,
                    project_id=None, own_repo_only=False,
                    scan_secrets=False) -> Baseline:
    """确保项目目录有 git 基线。

    不是仓库：git init（默认分支 main）→ 写 .gitignore → 仓库级身份 → 基线提交。
    已是仓库：不重新初始化，只记录 HEAD；不写也不追加 .gitignore，只把缺失条目登记进
    gitignore_missing；工作区脏时默认拒绝，allow_dirty=True 才继续，
    脏文件只登记（dirty_paths），不替用户提交。
    """
    repo_dir = _abs_dir(path)
    name, email = identity
    state = detect(repo_dir, own_root=own_repo_only)
    created_repo = not state.is_repo

    if state.is_repo and state.dirty_paths and not allow_dirty:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "工作区存在未提交改动，默认拒绝建立基线；确认后可显式 allow_dirty=True",
            details={"dirty_paths": list(state.dirty_paths), "head": state.head},
        )

    manifest_path = None
    manifest_sha = None
    manifest_files = 0
    if created_repo:
        _init_repo(repo_dir)
        written, appended = _write_gitignore(repo_dir)
        ident = _ensure_identity(repo_dir, name, email)
        head, manifest = _commit_baseline(
            repo_dir, project_id=project_id, scan_secrets=scan_secrets
        )
        manifest_path = PROJECT_MANIFEST_NAME
        manifest_sha = manifest.get("manifest_sha256")
        manifest_files = len(manifest.get("files") or [])
        branch_proc = _git(["symbolic-ref", "--quiet", "--short", "HEAD"], cwd=repo_dir, check=False)
        branch = branch_proc.stdout.strip() if branch_proc.returncode == 0 else None
        dirty: list[str] = []
        missing_entries: list[str] = []
    else:
        ident = _ensure_identity(repo_dir, name, email)
        # 已是用户仓库：一律不写、不追加 .gitignore，只登记缺失条目
        written, appended = False, []
        missing_entries = _missing_gitignore_entries(repo_dir)
        head = state.head
        branch = state.branch
        dirty = list(state.dirty_paths)
        # 已有清单只读返回元信息，不修改用户仓库。
        existing_manifest = repo_dir / PROJECT_MANIFEST_NAME
        if existing_manifest.is_file():
            try:
                m = json.loads(existing_manifest.read_text(encoding="utf-8"))
                manifest_path = PROJECT_MANIFEST_NAME
                manifest_sha = m.get("manifest_sha256")
                manifest_files = len(m.get("files") or [])
            except (OSError, ValueError):
                pass

    return Baseline(
        created_repo=created_repo,
        baseline_commit=head,
        branch=branch,
        dirty_paths=dirty,
        identity=ident,
        gitignore_written=written,
        gitignore_appended=appended,
        gitignore_missing=missing_entries,
        manifest_path=manifest_path,
        manifest_sha256=manifest_sha,
        manifest_files=manifest_files,
    )


# --------------------------------------------------------------------------
# worktree
# --------------------------------------------------------------------------
def create_worktree(repo, baseline_commit, worktree_path, branch) -> str:
    """从 baseline_commit 开一个独立 worktree，返回 worktree 绝对路径。"""
    repo_dir = _abs_dir(repo)
    target = _abs_path(worktree_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    proc = _git(
        ["worktree", "add", "-b", branch, str(target), str(baseline_commit)],
        cwd=repo_dir,
        check=False,
    )
    if proc.returncode != 0:
        # 分支已存在（同一阶段重试）时改为检出既有分支
        proc = _git(
            ["worktree", "add", str(target), str(branch)],
            cwd=repo_dir,
            check=False,
        )
    if proc.returncode != 0:
        raise PlatformError(
            ErrorCategory.INTERNAL,
            "创建 worktree 失败",
            details={
                "branch": str(branch),
                "worktree_path": str(target),
                "stderr": (proc.stderr or "").strip()[:2000],
            },
        )
    return str(target)


def remove_worktree(repo, worktree_path) -> None:
    """先隔离再清理：把 worktree 目录移开，再摘掉 git 元数据并删除隔离目录。"""
    repo_dir = _abs_dir(repo)
    target = _abs_path(worktree_path)
    quarantine = None
    if target.exists():
        quarantine = target.parent / (
            f".model-cafe-removed-{target.name}-{os.getpid()}-{int(time.time())}"
        )
        try:
            os.rename(target, quarantine)
        except OSError:
            quarantine = None
    _git(["worktree", "remove", "--force", str(target)], cwd=repo_dir, check=False)
    _git(["worktree", "prune"], cwd=repo_dir, check=False)
    if quarantine is not None and quarantine.exists():
        shutil.rmtree(quarantine, ignore_errors=True)
    if target.exists():
        shutil.rmtree(target, ignore_errors=True)


# --------------------------------------------------------------------------
# 冻结点
# --------------------------------------------------------------------------
def freeze_tag(repo, stage_id, n) -> str:
    """给当前 HEAD 打冻结标签 freeze/<stage_id>/v<n>，返回标签名。"""
    repo_dir = _abs_dir(repo)
    tag = f"freeze/{stage_id}/v{n}"
    _git(["tag", tag], cwd=repo_dir)
    return tag
