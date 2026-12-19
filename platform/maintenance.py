#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Workbench 维护工具：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。

用法（标准库 platform 模块会遮蔽同名包，所以用脚本路径）：

    python3 platform/maintenance.py usage
    python3 platform/maintenance.py verify
    python3 platform/maintenance.py gc --apply
    python3 platform/maintenance.py backup --out /tmp/cafe-backup.zip
    python3 platform/maintenance.py restore --archive /tmp/cafe-backup.zip --workspace /tmp/restore-ws
    python3 platform/maintenance.py rebaseline --project-id default --confirm

所有写操作默认 dry-run（gc）或要求显式确认（restore / rebaseline），不写密钥。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = Path(__file__).resolve().parent
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

import gitops  # noqa: E402
from core.events import EventStore  # noqa: E402

if sys.version_info < (3, 11):
    sys.stderr.write("Model Cafe maintenance 需要 Python 3.11+（推荐 3.13）。\n")
    raise SystemExit(2)

DEFAULT_WORKSPACE = ROOT / "workbench_data"
BACKUP_FORMAT = "cafe.backup"
BACKUP_SCHEMA = 1
MAX_RESTORE_BYTES = 2 * 1024 * 1024 * 1024  # 2 GiB 安全上限

__all__ = [
    "default_workspace",
    "disk_usage",
    "verify_workspace",
    "write_chain_anchor",
    "gc_workspace",
    "backup_workspace",
    "restore_backup",
    "rebaseline_project",
]


def default_workspace() -> Path:
    return DEFAULT_WORKSPACE


def _sha256_file(path: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(1024 * 256)
            if not chunk:
                break
            size += len(chunk)
            h.update(chunk)
    return size, h.hexdigest()


def _canonical_digest(obj) -> str:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _safe_arcname(name: str) -> str:
    norm = str(name).replace("\\", "/")
    parts = PurePosixPath(norm).parts
    if not norm or norm.startswith("/") or any(part in ("", ".", "..") for part in parts):
        raise ValueError("不安全的归档路径：%r" % name)
    if len(norm) > 1 and norm[1] == ":":
        raise ValueError("不安全的归档路径：%r" % name)
    return "/".join(parts)


def _within(base: Path, target: Path) -> bool:
    try:
        return os.path.commonpath([str(base.resolve()), str(target.resolve())]) == str(base.resolve())
    except (OSError, ValueError):
        return False


def _looks_like_workspace(workspace: Path) -> bool:
    return any((workspace / name).exists() for name in ("data", "projects", "bindings", "workflows"))


# --------------------------------------------------------------------------
# 用量
# --------------------------------------------------------------------------
def disk_usage(workspace=None) -> dict:
    ws = Path(workspace or default_workspace()).expanduser().resolve()
    areas = {
        "platform.db": ws / "data" / "platform.db",
        "runs": ws / "data" / "runs",
        "artifacts": ws / "data" / "artifacts",
        "worktrees": ws / "data" / "worktrees",
        "projects": ws / "projects",
        "workflows": ws / "workflows",
        "bindings": ws / "bindings",
        "profiles": ws / "profiles",
        "imports": ws / "imports",
        "exports": ws / "exports",
    }
    report = {"workspace": str(ws), "exists": ws.is_dir(), "areas": {}}
    for name, path in areas.items():
        files = 0
        byte_count = 0
        if path.is_file():
            files = 1
            byte_count = path.stat().st_size
        elif path.is_dir():
            for item in path.rglob("*"):
                if item.is_file() and not item.is_symlink():
                    files += 1
                    try:
                        byte_count += item.stat().st_size
                    except OSError:
                        pass
        report["areas"][name] = {
            "path": str(path),
            "exists": path.exists(),
            "files": files,
            "bytes": byte_count,
        }
    report["total_bytes"] = sum(item["bytes"] for item in report["areas"].values())
    return report


# --------------------------------------------------------------------------
# 完整性巡检
# --------------------------------------------------------------------------
def verify_workspace(workspace=None, anchor_path=None) -> dict:
    ws = Path(workspace or default_workspace()).expanduser().resolve()
    data_dir = ws / "data"
    events = None
    try:
        store = EventStore(data_dir)
        try:
            events = store.verify(anchor_path=anchor_path)
        finally:
            store.close()
    except Exception as exc:  # noqa: BLE001
        events = {"ok": False, "error": str(exc)[:300]}

    projects = []
    projects_dir = ws / "projects"
    anchors_dir = data_dir / "project_anchors"
    if projects_dir.is_dir():
        for item in sorted(projects_dir.iterdir()):
            if not item.is_dir():
                continue
            verified = gitops.verify_project_manifest(str(item))
            anchor_path = anchors_dir / ("%s.json" % item.name)
            anchor_ok = None
            if anchor_path.is_file():
                try:
                    anchor = json.loads(anchor_path.read_text(encoding="utf-8"))
                    anchor_ok = bool(
                        anchor.get("manifest_sha256")
                        and anchor.get("manifest_sha256") == verified.get("manifest_sha256")
                    )
                except (OSError, ValueError):
                    anchor_ok = False
            verified.update({"project_id": item.name, "anchor_ok": anchor_ok})
            if anchor_ok is False:
                verified["ok"] = False
                verified.setdefault("errors", []).append("项目清单与外部锚点不一致")
            projects.append(verified)

    ok = bool((events or {}).get("ok")) and all(p.get("ok") for p in projects)
    return {
        "ok": ok,
        "workspace": str(ws),
        "events": events,
        "projects": projects,
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def write_chain_anchor(workspace=None, out_path=None) -> dict:
    """导出事件哈希链链头锚点；默认写到 data/event_chain_anchor.json。"""
    ws = Path(workspace or default_workspace()).expanduser().resolve()
    data_dir = ws / "data"
    store = EventStore(data_dir)
    try:
        anchor = store.write_chain_anchor(out_path)
    finally:
        store.close()
    target = Path(out_path).expanduser().resolve() if out_path else (data_dir / "event_chain_anchor.json")
    return {"ok": True, "anchor_path": str(target), "anchor": anchor}


# --------------------------------------------------------------------------
# 安全 GC
# --------------------------------------------------------------------------
def _candidate_size(path: Path) -> int:
    if path.is_file():
        return path.stat().st_size
    total = 0
    for item in path.rglob("*"):
        if item.is_file() and not item.is_symlink():
            try:
                total += item.stat().st_size
            except OSError:
                pass
    return total


def gc_workspace(workspace=None, *, keep_import_days=7, keep_export_days=30,
                 keep_run_days=None, stale_temp_hours=24, apply=False) -> dict:
    """只清理明确的缓存/过期导入导出/孤儿临时目录；不删事实库与已登记产物。"""
    ws = Path(workspace or default_workspace()).expanduser().resolve()
    now = time.time()
    targets = []

    def consider(path: Path, reason: str):
        if not path.exists() or not _within(ws, path):
            return
        try:
            age_seconds = now - path.stat().st_mtime
        except OSError:
            return
        targets.append({
            "path": str(path),
            "reason": reason,
            "bytes": _candidate_size(path),
            "age_hours": round(age_seconds / 3600.0, 2),
        })

    if keep_import_days is not None and (ws / "imports").is_dir():
        cutoff = now - keep_import_days * 86400
        for item in sorted((ws / "imports").iterdir()):
            try:
                if item.stat().st_mtime < cutoff:
                    consider(item, "expired_import")
            except OSError:
                pass

    if keep_export_days is not None and (ws / "exports").is_dir():
        cutoff = now - keep_export_days * 86400
        downloads = ws / "exports" / "_downloads"
        for item in sorted((ws / "exports").iterdir()):
            try:
                if item.name == "_downloads":
                    for zf in sorted(item.iterdir()):
                        if zf.stat().st_mtime < cutoff:
                            consider(zf, "expired_export_zip")
                elif item.is_dir() and item.stat().st_mtime < cutoff:
                    consider(item, "expired_export_dir")
            except OSError:
                pass

    if keep_run_days is not None and (ws / "data" / "runs").is_dir():
        cutoff = now - keep_run_days * 86400
        for item in sorted((ws / "data" / "runs").iterdir()):
            try:
                if item.name != "_platform" and item.is_dir() and item.stat().st_mtime < cutoff:
                    consider(item, "expired_run_dir")
            except OSError:
                pass

    stale_cutoff = now - stale_temp_hours * 3600
    for base in (ws / "data" / "artifacts", ws / "data" / "worktrees", ws / "imports"):
        if not base.is_dir():
            continue
        for item in sorted(base.rglob(".tmp-*")):
            try:
                if item.stat().st_mtime < stale_cutoff:
                    consider(item, "stale_temp")
            except OSError:
                pass

    # 同路径去重（父目录已选中则不再重复列出子项）
    deduped = []
    for item in sorted(targets, key=lambda x: x["path"]):
        if any(item["path"] != parent["path"] and item["path"].startswith(parent["path"] + os.sep)
               for parent in deduped):
            continue
        deduped.append(item)

    reclaimed = 0
    if apply:
        for item in deduped:
            path = Path(item["path"])
            if not _within(ws, path) or path == ws:
                continue
            try:
                if path.is_dir() and not path.is_symlink():
                    shutil.rmtree(path)
                else:
                    path.unlink()
                reclaimed += int(item["bytes"])
            except OSError as exc:
                item["error"] = str(exc)[:200]
    return {
        "workspace": str(ws),
        "dry_run": not apply,
        "targets": deduped,
        "target_count": len(deduped),
        "candidate_bytes": sum(int(item["bytes"]) for item in deduped),
        "reclaimed_bytes": reclaimed,
    }


# --------------------------------------------------------------------------
# 备份 / 恢复
# --------------------------------------------------------------------------
def _snapshot_sqlite(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    source = sqlite3.connect(str(src))
    try:
        target = sqlite3.connect(str(dst))
        try:
            source.backup(target)
        finally:
            target.close()
    finally:
        source.close()


def _collect_backup_files(ws: Path, *, include_runs=False, include_artifacts=False):
    """返回 [(arcname, Path)]；platform.db 单独用 SQLite backup 生成快照。"""
    items = []
    include_roots = [
        ws / "bindings",
        ws / "profiles",
        ws / "workflows",
        ws / "projects",
        ws / "data" / "project_anchors",
    ]
    if include_runs:
        include_roots.append(ws / "data" / "runs")
    if include_artifacts:
        include_roots.append(ws / "data" / "artifacts")
    for base in include_roots:
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.is_symlink():
                continue
            rel = path.relative_to(ws).as_posix()
            items.append((rel, path))
    return items


def backup_workspace(workspace=None, out_path=None, *, include_runs=False,
                     include_artifacts=False) -> dict:
    ws = Path(workspace or default_workspace()).expanduser().resolve()
    if not ws.is_dir():
        raise FileNotFoundError("工作区不存在：%s" % ws)
    if not out_path:
        raise ValueError("必须指定 --out 备份文件路径")
    out = Path(out_path).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="cafe-backup-"))
    try:
        entries = []
        # 事实库使用 SQLite backup API 做一致性快照，避免直接复制 WAL 中的半状态。
        db_path = ws / "data" / "platform.db"
        if db_path.is_file():
            snap = tmp_dir / "platform.db"
            _snapshot_sqlite(db_path, snap)
            entries.append(("data/platform.db", snap))
        entries.extend(_collect_backup_files(
            ws, include_runs=include_runs, include_artifacts=include_artifacts
        ))
        files_manifest = []
        for arcname, path in entries:
            safe = _safe_arcname(arcname)
            size, digest = _sha256_file(path)
            files_manifest.append({"path": safe, "bytes": size, "sha256": digest})
        files_manifest.sort(key=lambda item: item["path"])
        manifest = {
            "schema": BACKUP_SCHEMA,
            "kind": BACKUP_FORMAT,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "workspace": str(ws),
            "include_runs": bool(include_runs),
            "include_artifacts": bool(include_artifacts),
            "file_count": len(files_manifest),
            "total_bytes": sum(item["bytes"] for item in files_manifest),
            "files": files_manifest,
            "manifest_sha256": _canonical_digest(files_manifest),
        }
        tmp_zip = out.with_suffix(out.suffix + ".tmp")
        with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for arcname, path in entries:
                zf.write(path, _safe_arcname(arcname))
            zf.writestr(
                "BACKUP.json",
                json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            )
        os.replace(tmp_zip, out)
        return {
            "ok": True,
            "archive": str(out),
            "bytes": out.stat().st_size,
            "file_count": manifest["file_count"],
            "total_bytes": manifest["total_bytes"],
            "manifest_sha256": manifest["manifest_sha256"],
            "include_runs": bool(include_runs),
            "include_artifacts": bool(include_artifacts),
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def restore_backup(archive, workspace=None, *, force=False) -> dict:
    src = Path(archive).expanduser().resolve()
    ws = Path(workspace or default_workspace()).expanduser().resolve()
    if not src.is_file():
        raise FileNotFoundError("备份文件不存在：%s" % src)
    if ws.exists() and any(ws.iterdir()) and not force:
        raise ValueError("目标工作区非空；确认覆盖请显式加 --force")

    tmp_dir = Path(tempfile.mkdtemp(prefix="cafe-restore-"))
    try:
        with zipfile.ZipFile(src) as zf:
            names = zf.namelist()
            if "BACKUP.json" not in names:
                raise ValueError("备份缺少 BACKUP.json")
            manifest = json.loads(zf.read("BACKUP.json").decode("utf-8"))
            if manifest.get("kind") != BACKUP_FORMAT:
                raise ValueError("备份格式不支持：%r" % manifest.get("kind"))
            files = manifest.get("files")
            if not isinstance(files, list):
                raise ValueError("备份清单格式非法")
            if manifest.get("manifest_sha256") != _canonical_digest(files):
                raise ValueError("备份清单聚合 sha256 不一致")
            expected = {}
            total = 0
            for item in files:
                rel = _safe_arcname(item["path"])
                expected[rel] = item
                total += int(item.get("bytes") or 0)
                if total > MAX_RESTORE_BYTES:
                    raise ValueError("备份解压总量超过 2 GiB 上限")
            if len(names) > len(expected) + 1:
                raise ValueError("备份里存在清单外文件，已拒绝")
            for arcname in names:
                if arcname == "BACKUP.json":
                    continue
                safe = _safe_arcname(arcname)
                if safe not in expected:
                    raise ValueError("备份里存在清单外文件：%s" % arcname)
                dest = tmp_dir / safe
                dest.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(arcname) as reader, open(dest, "wb") as writer:
                    shutil.copyfileobj(reader, writer, 1024 * 256)
        # 先验证全部哈希，再落目标工作区。
        for rel, item in expected.items():
            path = tmp_dir / rel
            if not path.is_file():
                raise ValueError("备份条目缺失：%s" % rel)
            size, digest = _sha256_file(path)
            if size != int(item.get("bytes")) or digest != item.get("sha256"):
                raise ValueError("备份条目校验失败：%s" % rel)
        if ws.exists() and any(ws.iterdir()):
            backup_old = ws.with_name(ws.name + ".pre-restore-%d" % int(time.time()))
            ws.rename(backup_old)
            try:
                shutil.copytree(tmp_dir, ws)
            except BaseException:
                shutil.rmtree(ws, ignore_errors=True)
                backup_old.rename(ws)
                raise
        else:
            if ws.exists():
                shutil.rmtree(ws)
            shutil.copytree(tmp_dir, ws)
        return {
            "ok": True,
            "archive": str(src),
            "workspace": str(ws),
            "restored_files": len(expected),
            "total_bytes": total,
            "manifest_sha256": manifest.get("manifest_sha256"),
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# --------------------------------------------------------------------------
# 重新基线化
# --------------------------------------------------------------------------
def rebaseline_project(workspace=None, project_id="default", *, confirm=False,
                       allow_secrets=False, message="chore: model-cafe rebaseline") -> dict:
    if not confirm:
        raise ValueError("重新基线化会接受当前工作区差异，必须显式传 --confirm")
    ws = Path(workspace or default_workspace()).expanduser().resolve()
    project_dir = ws / "projects" / project_id
    if not project_dir.is_dir():
        raise FileNotFoundError("项目不存在：%s" % project_dir)
    result = gitops.rebaseline_project(
        str(project_dir), project_id=project_id,
        message=message, scan_secrets=not allow_secrets, allow_secrets=allow_secrets,
    )
    # 同步更新 Workbench 仓库外锚点。
    anchor = {
        "schema": 1,
        "kind": "model-cafe-project-anchor",
        "project_id": project_id,
        "baseline_commit": result.get("baseline_commit"),
        "manifest_sha256": result.get("manifest_sha256"),
        "recorded_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    anchor_path = ws / "data" / "project_anchors" / ("%s.json" % project_id)
    anchor_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = anchor_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(anchor, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    os.replace(tmp, anchor_path)
    result["anchor_path"] = str(anchor_path)
    return result


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def _build_parser():
    parser = argparse.ArgumentParser(description="Model Cafe Workbench 维护工具")
    parser.add_argument("--workspace", default=str(default_workspace()),
                        help="工作区目录，默认 workbench_data")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("usage", help="统计工作区磁盘用量")

    verify = sub.add_parser("verify", help="巡检事件哈希链与项目 Git/SHA-256 基线")
    verify.add_argument("--anchor", default=None, help="可选：外部事件链头锚点文件路径")
    anchor = sub.add_parser("anchor", help="导出事件哈希链链头离线锚点")
    anchor.add_argument("--out", default=None, help="锚点输出路径（默认 data/event_chain_anchor.json）")

    gc = sub.add_parser("gc", help="清理过期导入导出与孤儿临时目录")
    gc.add_argument("--keep-import-days", type=int, default=7)
    gc.add_argument("--keep-export-days", type=int, default=30)
    gc.add_argument("--keep-run-days", type=int, default=None)
    gc.add_argument("--stale-temp-hours", type=int, default=24)
    gc.add_argument("--apply", action="store_true", help="真正删除；默认只 dry-run")

    backup = sub.add_parser("backup", help="打包工作区一致性备份")
    backup.add_argument("--out", required=True)
    backup.add_argument("--include-runs", action="store_true")
    backup.add_argument("--include-artifacts", action="store_true")

    restore = sub.add_parser("restore", help="校验并恢复备份")
    restore.add_argument("--archive", required=True)
    restore.add_argument("--force", action="store_true")

    rebase = sub.add_parser("rebaseline", help="人工确认后重新基线化项目")
    rebase.add_argument("--project-id", default="default")
    rebase.add_argument("--confirm", action="store_true")
    rebase.add_argument("--allow-secrets", action="store_true")
    rebase.add_argument("--message", default="chore: model-cafe rebaseline")
    return parser


def main(argv=None) -> int:
    args = _build_parser().parse_args(argv)
    ws = args.workspace
    try:
        if args.command == "usage":
            result = disk_usage(ws)
        elif args.command == "verify":
            result = verify_workspace(ws, anchor_path=args.anchor)
        elif args.command == "anchor":
            result = write_chain_anchor(ws, args.out)
        elif args.command == "gc":
            result = gc_workspace(
                ws, keep_import_days=args.keep_import_days,
                keep_export_days=args.keep_export_days,
                keep_run_days=args.keep_run_days,
                stale_temp_hours=args.stale_temp_hours, apply=args.apply,
            )
        elif args.command == "backup":
            result = backup_workspace(
                ws, args.out, include_runs=args.include_runs,
                include_artifacts=args.include_artifacts,
            )
        elif args.command == "restore":
            result = restore_backup(args.archive, ws, force=args.force)
        elif args.command == "rebaseline":
            result = rebaseline_project(
                ws, args.project_id, confirm=args.confirm,
                allow_secrets=args.allow_secrets, message=args.message,
            )
        else:
            raise ValueError("未知命令")
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0 if result.get("ok", True) is not False else 1


if __name__ == "__main__":
    raise SystemExit(main())
