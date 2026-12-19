#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工作区快照与比对（M4 契约第 4 节；第 3 节关键拍板 5、6、7）。

范围（契约 3.5、3.6、3.7）：
  - git status --porcelain -uall 的逐行输出；
  - 工作区文件清单与内容 sha256。

规则：
  - 忽略 .git 与 ignore_prefixes 指定的目录前缀；
  - **不忽略**未跟踪文件，也**不忽略** .gitignore 里被忽略的文件
    （快照范围含未跟踪文件，契约 3.5）；
  - 单文件超过 max_bytes（默认 1048576）只记 bytes 与 mtime_ns，sha256 记 None，
    且路径必须进 digest_skipped，不允许静默跳过（契约 3.6）；
  - 符号链接按链接目标路径记录，不跟随；硬链接按普通文件记录；
  - diff_snapshots 返回 changed / added / removed / status_changed 四类，
    每项带路径与前后摘要；baseline_dirty 里的路径排除；
  - 摘要相同（改了又改回来）不算差异。

只用 Python 3.13 标准库，零依赖。
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import ErrorCategory, PlatformError  # noqa: E402

__all__ = [
    "Snapshot",
    "take_snapshot",
    "diff_snapshots",
    "DEFAULT_MAX_BYTES",
    "GIT_DIR_NAME",
    "READ_CHUNK_BYTES",
]

#: 单文件摘要上限（契约 3.6）。
DEFAULT_MAX_BYTES = 1048576

#: git 元数据目录，永远忽略。
GIT_DIR_NAME = ".git"

#: 读文件时的分块大小。
READ_CHUNK_BYTES = 262144


# --------------------------------------------------------------------------
# 数据结构
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Snapshot:
    """一次工作区快照。

    - taken_at：本地时区 ISO8601 字符串；
    - root：快照根目录的绝对路径；
    - status_porcelain：git status --porcelain -uall 的逐行输出（元组）；
    - files：相对路径 -> {"sha256": str|None, "bytes": int, "mtime_ns": int}；
    - digest_skipped：只记大小不记摘要的路径（元组）；
    - ignored_prefixes：本快照忽略掉的目录前缀（元组）。
    """

    taken_at: str
    root: str
    status_porcelain: tuple
    files: dict
    digest_skipped: tuple
    ignored_prefixes: tuple

    def to_dict(self) -> dict:
        """可 JSON 化的事件载荷。"""
        return {
            "taken_at": self.taken_at,
            "root": self.root,
            "status_porcelain": list(self.status_porcelain),
            "files": {path: dict(entry) for path, entry in self.files.items()},
            "digest_skipped": list(self.digest_skipped),
            "ignored_prefixes": list(self.ignored_prefixes),
        }


# --------------------------------------------------------------------------
# 小工具
# --------------------------------------------------------------------------
def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _normalize_prefix(prefix) -> str:
    """把目录前缀归一成相对路径形式（去掉 ./ 与结尾的 /）。"""
    text = str(prefix or "").strip()
    if not text:
        return ""
    text = text.replace(os.sep, "/")
    while text.startswith("./"):
        text = text[2:]
    text = text.strip("/")
    if not text or text == ".":
        return ""
    return text


def _normalize_rel(path) -> str:
    """归一相对路径（去掉 ./ 与结尾的 /）。"""
    text = str(path or "").strip()
    if not text:
        return ""
    text = text.replace(os.sep, "/")
    while text.startswith("./"):
        text = text[2:]
    if text == ".":
        return ""
    return text.rstrip("/")


def _under_prefix(rel_path: str, prefix: str) -> bool:
    """rel_path 是否落在 prefix 之下（prefix 是目录前缀）。"""
    if not prefix:
        return False
    return rel_path == prefix or rel_path.startswith(prefix + "/")


def _unquote_path(value: str) -> str:
    """还原 git 对特殊字符路径的引号与转义。

    优先用 gitops 里的同名实现；取不到时用这里的等价实现兜底。
    """
    try:
        from gitops import _unquote_path as _git_unquote  # type: ignore

        return _git_unquote(value)
    except Exception:
        pass
    if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
        inner = value[1:-1]
        out = []
        index = 0
        while index < len(inner):
            ch = inner[index]
            if ch != "\\":
                out.append(ch)
                index += 1
                continue
            index += 1
            if index >= len(inner):
                out.append("\\")
                break
            nxt = inner[index]
            index += 1
            mapping = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\"}
            if nxt in mapping:
                out.append(mapping[nxt])
            elif nxt in "01234567":
                digits = nxt
                while len(digits) < 3 and index < len(inner) and inner[index] in "01234567":
                    digits += inner[index]
                    index += 1
                out.append(chr(int(digits, 8)))
            else:
                out.append(nxt)
        return "".join(out)
    return value


# --------------------------------------------------------------------------
# git status
# --------------------------------------------------------------------------
def _git(args, cwd, *, check=False):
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
    except (OSError, ValueError):
        return None
    if check and proc.returncode != 0:
        return None
    return proc


def _repo_toplevel(root: str) -> str:
    """仓库根目录；不是仓库返回空串。"""
    proc = _git(["rev-parse", "--show-toplevel"], root)
    if proc is None or proc.returncode != 0:
        return ""
    return (proc.stdout or "").strip()


def _status_porcelain(root: str, prefixes) -> tuple:
    """git status --porcelain -uall 的逐行输出。

    - 不是 git 仓库时返回空元组（快照仍然可用，只是没有状态行）；
    - porcelain 的路径永远是仓库根相对路径，仓库根不是快照根时换算成快照根相对；
    - 落在 ignore_prefixes 下的行被剔除，和文件清单保持同一套范围。
    """
    proc = _git(["status", "--porcelain", "-uall"], root)
    if proc is None or proc.returncode != 0:
        return ()
    toplevel = _repo_toplevel(root)
    strip_prefix = ""
    status_prefix = ""
    if toplevel:
        top_real = os.path.realpath(toplevel)
        root_real = os.path.realpath(root)
        root_in_repo = os.path.relpath(root_real, top_real)
        repo_in_root = os.path.relpath(top_real, root_real)
        if root_in_repo not in (".", "") and not root_in_repo.startswith(".."):
            # 快照根是仓库的子目录：porcelain 路径是仓库根相对，需要剥掉子目录前缀。
            strip_prefix = _normalize_rel(root_in_repo)
        elif repo_in_root not in (".", "") and not repo_in_root.startswith(".."):
            # 仓库根是快照根的子目录：porcelain 路径要补上仓库目录前缀。
            status_prefix = _normalize_rel(repo_in_root) + "/"
    lines = []
    for raw in (proc.stdout or "").splitlines():
        if not raw.strip():
            continue
        line = raw.rstrip("\n")
        code = line[:3] if len(line) >= 3 else "?? "
        rest = line[3:] if len(line) > 3 else ""
        rename_parts = rest.split(" -> ", 1) if " -> " in rest else [rest]
        converted = []
        include = True
        for part in rename_parts:
            rel = _normalize_rel(_unquote_path(part.strip()))
            if strip_prefix:
                if _under_prefix(rel, strip_prefix):
                    rel = rel[len(strip_prefix) + 1:]
                else:
                    # 仓库根之外的文件不在本快照范围里
                    include = False
                    break
            elif status_prefix:
                rel = status_prefix + rel
            if not rel or any(_under_prefix(rel, prefix) for prefix in prefixes):
                include = False
                break
            converted.append(rel)
        if not include:
            continue
        # 快照根与仓库根不一致时，porcelain 行必须改成快照根相对路径，
        # 否则 status_changed 会拿仓库根路径去和文件清单（快照根相对）比对。
        if strip_prefix or status_prefix or len(rename_parts) > 1:
            lines.append(code + " -> ".join(converted))
        else:
            lines.append(line)
    return tuple(lines)


def _status_map(lines) -> dict:
    """porcelain 行 -> {相对路径: 行}。"""
    out = {}
    for raw in lines or ():
        rest = raw[3:] if len(raw) > 3 else ""
        if " -> " in rest:
            rest = rest.split(" -> ", 1)[1]
        rel = _normalize_rel(_unquote_path(rest.strip()))
        if rel:
            out[rel] = raw
    return out


# --------------------------------------------------------------------------
# 文件遍历与摘要
# --------------------------------------------------------------------------
def _sha256_file(abs_path: str) -> str:
    digest = hashlib.sha256()
    with open(abs_path, "rb") as handle:
        while True:
            chunk = handle.read(READ_CHUNK_BYTES)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _walk(root: str, prefixes):
    """遍历工作区，返回 (相对路径 -> 绝对路径, 相对路径 -> "file"|"symlink")。

    - 符号链接只记录链接本身，不跟随，也不进入链接指向的目录；
    - 特殊文件（管道、socket、设备）不记录。
    """
    entries = {}
    stack = [""]
    while stack:
        rel_dir = stack.pop()
        abs_dir = os.path.join(root, rel_dir) if rel_dir else root
        try:
            scanner = list(os.scandir(abs_dir))
        except OSError:
            continue
        for item in sorted(scanner, key=lambda e: e.name):
            rel = (rel_dir + "/" + item.name) if rel_dir else item.name
            if any(_under_prefix(rel, prefix) for prefix in prefixes):
                continue
            try:
                if item.is_symlink():
                    entries[rel] = os.path.join(abs_dir, item.name)
                    continue
                if item.is_dir(follow_symlinks=False):
                    stack.append(rel)
                    continue
                if item.is_file(follow_symlinks=False):
                    entries[rel] = os.path.join(abs_dir, item.name)
                    continue
                # 特殊文件：不记录
            except OSError:
                continue
    return entries


def _entry_for(abs_path: str, rel: str, max_bytes: int, skipped: list) -> dict:
    """算一个文件的条目摘要。

    符号链接：按链接目标路径记录（摘要 = 目标路径字符串的 sha256），不跟随。
    普通文件：内容 sha256；超过 max_bytes 只记大小与 mtime，sha256 为 None。
    """
    try:
        info = os.lstat(abs_path)
    except OSError:
        return {"sha256": None, "bytes": 0, "mtime_ns": 0}
    if os.path.islink(abs_path):
        try:
            target = os.readlink(abs_path)
        except OSError:
            target = ""
        raw = target.encode("utf-8", "surrogateescape")
        return {
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
            "mtime_ns": info.st_mtime_ns,
        }
    size = info.st_size
    if size > max_bytes:
        skipped.append(rel)
        return {"sha256": None, "bytes": size, "mtime_ns": info.st_mtime_ns}
    try:
        digest = _sha256_file(abs_path)
    except OSError:
        # 读不了也要显式留痕：没有摘要就不是"静默跳过"。
        skipped.append(rel)
        return {"sha256": None, "bytes": size, "mtime_ns": info.st_mtime_ns}
    return {"sha256": digest, "bytes": size, "mtime_ns": info.st_mtime_ns}


# --------------------------------------------------------------------------
# 对外接口
# --------------------------------------------------------------------------
def take_snapshot(root, *, ignore_prefixes=(), max_bytes=DEFAULT_MAX_BYTES) -> Snapshot:
    """给工作区拍一张快照。

    参数：
    - root：工作区目录；
    - ignore_prefixes：额外忽略的目录前缀（相对 root，如 "runs"）；
    - max_bytes：单文件摘要上限，超过只记大小与 mtime 并进 digest_skipped。
    """
    root_path = os.path.abspath(os.path.expanduser(str(root)))
    if not os.path.isdir(root_path):
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "快照根目录不存在或不是目录: %s" % root_path,
            details={"root": root_path},
        )
    limit = int(max_bytes)
    if limit <= 0:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "max_bytes 必须为正整数",
            details={"max_bytes": max_bytes},
        )

    prefixes = []
    for prefix in list(ignore_prefixes or ()):
        norm = _normalize_prefix(prefix)
        if norm and norm not in prefixes:
            prefixes.append(norm)
    if GIT_DIR_NAME not in prefixes:
        prefixes.insert(0, GIT_DIR_NAME)
    prefixes_tuple = tuple(prefixes)

    skipped: list = []
    files: dict = {}
    for rel, abs_path in _walk(root_path, prefixes_tuple).items():
        files[rel] = _entry_for(abs_path, rel, limit, skipped)

    status = _status_porcelain(root_path, prefixes_tuple)

    return Snapshot(
        taken_at=_now_iso(),
        root=root_path,
        status_porcelain=status,
        files=files,
        digest_skipped=tuple(sorted(skipped)),
        ignored_prefixes=prefixes_tuple,
    )


def _same_entry(before: dict, after: dict) -> bool:
    """两次快照的条目是否一致。

    两边都有摘要时只比摘要：改了又改回来（摘要相同）不算差异。
    没有摘要可比（超大文件 / 读失败）时退到大小 + mtime，并标出这是弱比较。
    """
    before_sha = before.get("sha256")
    after_sha = after.get("sha256")
    if before_sha is not None and after_sha is not None:
        return before_sha == after_sha
    return (
        before.get("bytes") == after.get("bytes")
        and before.get("mtime_ns") == after.get("mtime_ns")
    )


def _dirty_matcher(baseline_dirty, root: str):
    """把 baseline_dirty 变成一个判断函数。

    gitops.ensure_baseline 返回的 Baseline.dirty_paths 是仓库相对路径，
    可能是文件（"a.md"）也可能是目录（"sub/"）。目录级脏路径要覆盖其下所有文件。
    """
    paths = set()
    for item in list(baseline_dirty or ()):
        raw = str(item or "")
        if not raw:
            continue
        if os.path.isabs(raw):
            try:
                raw = os.path.relpath(raw, root)
            except ValueError:
                continue
        norm = _normalize_rel(raw)
        if norm:
            paths.add(norm)
    if not paths:
        return lambda path: False

    def excluded(path: str) -> bool:
        if path in paths:
            return True
        for prefix in paths:
            if path.startswith(prefix + "/"):
                return True
        return False

    return excluded


def diff_snapshots(before, after, *, baseline_dirty=()) -> dict:
    """比两次快照。

    返回 {"changed": [...], "added": [...], "removed": [...], "status_changed": [...]}，
    每项带 path 与前后摘要。baseline_dirty 里的路径排除（基线本来就脏）。
    """
    if not isinstance(before, Snapshot) or not isinstance(after, Snapshot):
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "diff_snapshots 只接受 Snapshot 对象",
            details={
                "before": type(before).__name__,
                "after": type(after).__name__,
            },
        )

    excluded = _dirty_matcher(baseline_dirty, before.root)

    changed = []
    added = []
    removed = []
    for path in sorted(set(before.files) | set(after.files)):
        if excluded(path):
            continue
        old = before.files.get(path)
        new = after.files.get(path)
        if old is None:
            added.append({"path": path, "before": None, "after": dict(new)})
        elif new is None:
            removed.append({"path": path, "before": dict(old), "after": None})
        elif not _same_entry(old, new):
            changed.append({"path": path, "before": dict(old), "after": dict(new)})

    before_status = _status_map(before.status_porcelain)
    after_status = _status_map(after.status_porcelain)
    status_changed = []
    for path in sorted(set(before_status) | set(after_status)):
        if excluded(path):
            continue
        old_line = before_status.get(path)
        new_line = after_status.get(path)
        if old_line != new_line:
            status_changed.append({"path": path, "before": old_line, "after": new_line})

    return {
        "changed": changed,
        "added": added,
        "removed": removed,
        "status_changed": status_changed,
    }
