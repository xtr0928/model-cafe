#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""产物提交与不可变存储（契约第 8 节）。

存储布局（相对 data_dir）：
    staging/<attempt_id>/            临时产物区，MCP 提交服务器写这里
    artifacts/<artifact_id>/          不可变存储，产物本体 + artifact.json

collect 的校验顺序（契约第 8.2 节）：
    1. 声明的每个输出必须在临时区里存在，缺一个就整体失败；
    2. 路径安全：拒绝绝对路径、拒绝含 ".." 的路径、拒绝符号链接与硬链接；
    3. 大小：单文件不超过 max_bytes；
    4. kind 为 json 的必须能解析，并通过包内声明的 schema；
    5. 算 sha256 与字节数；
    6. 复制到 artifacts/<artifact_id>/，写 artifact.json；
    7. 已存在的 artifact_id 目录不得覆盖。

只用标准库，零依赖。
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.ids import CROCKFORD_ALPHABET  # noqa: E402
from core.jsonschema import validate as validate_instance  # noqa: E402

__all__ = [
    "ARTIFACT_ID_PREFIX",
    "DEFAULT_MAX_BYTES",
    "KINDS",
    "Artifact",
    "ArtifactStore",
    "new_artifact_id",
]

ARTIFACT_ID_PREFIX = "art_"
DEFAULT_MAX_BYTES = 8388608
KINDS = ("file", "json", "text")

_TIME_CHARS = 10
_RANDOM_CHARS = 16


def _encode(value: int, width: int) -> str:
    """把非负整数编成定宽 Crockford base32（大端，高位在前）。"""
    chars = []
    for _ in range(width):
        chars.append(CROCKFORD_ALPHABET[value & 0x1F])
        value >>= 5
    if value:
        raise ValueError("数值超出 %d 位 base32 的容量" % (width,))
    return "".join(reversed(chars))


def new_artifact_id() -> str:
    """生成产物 ID：前缀 art_ + 26 位 Crockford base32，格式与既有 ID 一致。

    前 10 位是毫秒时间戳，后 16 位是随机数，因此字典序与时间序一致。
    """
    time_part = _encode(int(time.time() * 1000), _TIME_CHARS)
    rand = int.from_bytes(os.urandom(8), "big")
    random_part = _encode((rand << 16), _RANDOM_CHARS)
    return "%s%s%s" % (ARTIFACT_ID_PREFIX, time_part, random_part)


@dataclass(frozen=True)
class Artifact:
    """一个已提交的产物。path 是相对 data_dir 的路径。"""

    artifact_id: str
    stage_id: str
    attempt_id: str
    name: str
    kind: str
    path: str
    sha256: str
    bytes: int
    upstream: tuple

    def to_dict(self) -> dict:
        return {
            "artifact_id": self.artifact_id,
            "stage_id": self.stage_id,
            "attempt_id": self.attempt_id,
            "name": self.name,
            "kind": self.kind,
            "path": self.path,
            "sha256": self.sha256,
            "bytes": self.bytes,
            "upstream": list(self.upstream),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Artifact":
        return cls(
            artifact_id=data["artifact_id"],
            stage_id=data["stage_id"],
            attempt_id=data["attempt_id"],
            name=data["name"],
            kind=data["kind"],
            path=data["path"],
            sha256=data["sha256"],
            bytes=int(data["bytes"]),
            upstream=tuple(data.get("upstream") or ()),
        )


def _field(decl, names, default=None):
    """从声明里取字段，兼容字典与带属性的对象（flow.Port 之类）。"""
    for name in names:
        if isinstance(decl, dict):
            value = decl.get(name)
        else:
            value = getattr(decl, name, None)
        if value is not None:
            return value
    return default


def _normalize_outputs(declared_outputs):
    """把声明输出统一成 dict 列表。

    每一项至少有 name、kind、path；schema 与 required 可选。
    """
    if declared_outputs is None:
        return []
    if isinstance(declared_outputs, dict):
        items = []
        for key, value in declared_outputs.items():
            if isinstance(value, dict):
                merged = dict(value)
                merged.setdefault("name", key)
                items.append(merged)
            else:
                items.append({
                    "name": _field(value, ("name", "id"), key),
                    "kind": _field(value, ("kind", "type"), "file"),
                    "path": _field(value, ("path", "rel_path")),
                    "schema": _field(value, ("schema", "schema_path")),
                    "required": bool(_field(value, ("required",), False)),
                })
        return items
    return list(declared_outputs)


def _safe_relative(rel: str) -> bool:
    """相对路径安全检查：非空、不绝对、不含 .. 、不含空段。"""
    if not rel or not isinstance(rel, str):
        return False
    if rel.startswith("/") or os.path.isabs(rel):
        return False
    if rel.startswith("~"):
        return False
    parts = rel.replace("\\", "/").split("/")
    for part in parts:
        if part in ("", ".", ".."):
            return False
    return True


class ArtifactStore:
    """产物的暂存、校验与不可变存储。"""

    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.staging_root = self.data_dir / "staging"
        self.artifacts_root = self.data_dir / "artifacts"

    # ---------- 临时区 ----------

    def stage_area(self, attempt_id) -> Path:
        """返回并创建临时产物区 data_dir/staging/<attempt_id>/。"""
        path = self.staging_root / str(attempt_id)
        path.mkdir(parents=True, exist_ok=True)
        return path

    # ---------- 提交 ----------

    def collect(
        self,
        *,
        attempt_id,
        stage_id,
        declared_outputs,
        upstream,
        schema_root,
        max_bytes=DEFAULT_MAX_BYTES,
        strict_schema=False,
    ) -> tuple:
        """校验并提交一组产物，返回 tuple[Artifact, ...]。

        任何一项校验不通过就整体失败，一个文件都不落盘。
        """
        stage_area = self.stage_area(attempt_id)
        upstream_tuple = tuple(upstream or ())

        prepared = []
        for decl in _normalize_outputs(declared_outputs):
            prepared.append(self._prepare_one(
                decl, stage_area, stage_id, attempt_id, schema_root, max_bytes,
                strict_schema=strict_schema))

        artifacts = []
        for item in prepared:
            artifacts.append(self._commit(item, upstream_tuple))

        return tuple(artifacts)

    def _prepare_one(self, decl, stage_area, stage_id, attempt_id, schema_root, max_bytes,
                     strict_schema=False):
        name = _field(decl, ("name", "id"))
        kind = _field(decl, ("kind", "type"), "file")
        rel = _field(decl, ("path", "rel_path"))
        schema_rel = _field(decl, ("schema", "schema_path"))
        required = bool(_field(decl, ("required",), False))

        if not name or not isinstance(name, str):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物声明缺少输出名",
                details={"decl": str(decl)},
            )
        if kind not in KINDS:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 的类型不合法：%r" % (name, kind),
                details={"name": name, "kind": kind, "allowed": list(KINDS)},
            )
        if not _safe_relative(rel):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 的路径不安全：%r" % (name, rel),
                details={"name": name, "path": rel},
            )

        target = stage_area / rel
        # 1. 必须存在
        if not target.exists() and not target.is_symlink():
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 在临时区里不存在" % (name,),
                details={"name": name, "path": rel, "attempt_id": attempt_id},
            )
        # 2. 路径安全：符号链接、硬链接、非普通文件
        self._check_no_links(target, name, rel)
        if not target.is_file():
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 不是普通文件" % (name,),
                details={"name": name, "path": rel},
            )
        # 3. 大小
        size = target.stat().st_size
        if size > max_bytes:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 超过大小上限：%d 字节 > %d 字节" % (name, size, max_bytes),
                details={"name": name, "path": rel, "bytes": size, "max_bytes": max_bytes},
            )

        data = target.read_bytes()
        digest = hashlib.sha256(data).hexdigest()

        # 4. json 必须能解析并通过 schema
        if kind == "json":
            try:
                instance = json.loads(data.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                raise PlatformError(
                    ErrorCategory.PRECONDITION_FAILED,
                    "产物 %s 不是合法 JSON：%s" % (name, exc),
                    details={"name": name, "path": rel},
                ) from exc
            if schema_rel:
                schema = self._load_schema(schema_root, schema_rel, name)
                errors = validate_instance(instance, schema, strict=strict_schema)
                if errors:
                    raise PlatformError(
                        ErrorCategory.PRECONDITION_FAILED,
                        "产物 %s 不符合 schema：%s" % (name, "；".join(errors)),
                        details={"name": name, "path": rel, "errors": errors},
                    )

        return {
            "name": name,
            "kind": kind,
            "rel": rel,
            "required": required,
            "sha256": digest,
            "bytes": len(data),
            "source": target,
            "stage_id": stage_id,
            "attempt_id": attempt_id,
        }

    def _check_no_links(self, target: Path, name, rel):
        """拒绝符号链接与硬链接。"""
        # 父目录里的符号链接也会让路径跑出临时区
        parts = Path(rel).parts
        base = target
        for part in parts[:-1]:
            base = base.parent
            if base.is_symlink():
                raise PlatformError(
                    ErrorCategory.PRECONDITION_FAILED,
                    "产物 %s 的路径里有符号链接：%s" % (name, rel),
                    details={"name": name, "path": rel},
                )
        st = os.lstat(target)
        if stat.S_ISLNK(st.st_mode):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 是符号链接：%s" % (name, rel),
                details={"name": name, "path": rel},
            )
        if st.st_nlink > 1:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 是硬链接：%s" % (name, rel),
                details={"name": name, "path": rel, "nlink": st.st_nlink},
            )

    def _load_schema(self, schema_root, schema_rel, name):
        if not _safe_relative(schema_rel):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 的 schema 路径不安全：%r" % (name, schema_rel),
                details={"name": name, "schema": schema_rel},
            )
        path = Path(schema_root) / schema_rel
        try:
            with open(path, "r", encoding="utf-8") as f:
                schema = json.load(f)
        except FileNotFoundError as exc:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 的 schema 文件不存在：%s" % (name, schema_rel),
                details={"name": name, "schema": schema_rel},
            ) from exc
        except (OSError, ValueError) as exc:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 的 schema 文件读不出来：%s" % (name, exc),
                details={"name": name, "schema": schema_rel},
            ) from exc
        if not isinstance(schema, dict):
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物 %s 的 schema 不是对象" % (name,),
                details={"name": name, "schema": schema_rel},
            )
        return schema

    def _commit(self, item, upstream_tuple) -> Artifact:
        """把单个产物写进不可变存储。"""
        artifact_id = new_artifact_id()
        final_dir = self.artifacts_root / artifact_id
        if final_dir.exists():
            raise PlatformError(
                ErrorCategory.INTERNAL,
                "artifact_id 已存在，不得覆盖：%s" % (artifact_id,),
                details={"artifact_id": artifact_id},
            )

        self.artifacts_root.mkdir(parents=True, exist_ok=True)
        tmp_dir = Path(tempfile.mkdtemp(prefix=".tmp-" + artifact_id + "-", dir=str(self.artifacts_root)))
        try:
            body_rel = item["rel"]
            body_path = tmp_dir / body_rel
            body_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(str(item["source"]), str(body_path))

            artifact = Artifact(
                artifact_id=artifact_id,
                stage_id=item["stage_id"],
                attempt_id=item["attempt_id"],
                name=item["name"],
                kind=item["kind"],
                path="artifacts/%s/%s" % (artifact_id, body_rel),
                sha256=item["sha256"],
                bytes=item["bytes"],
                upstream=tuple(upstream_tuple),
            )
            with open(tmp_dir / "artifact.json", "w", encoding="utf-8") as f:
                json.dump(artifact.to_dict(), f, ensure_ascii=False, indent=2, sort_keys=True)
                f.write("\n")

            if final_dir.exists():
                raise PlatformError(
                    ErrorCategory.INTERNAL,
                    "artifact_id 已存在，不得覆盖：%s" % (artifact_id,),
                    details={"artifact_id": artifact_id},
                )
            os.rename(str(tmp_dir), str(final_dir))
        except PlatformError:
            shutil.rmtree(str(tmp_dir), ignore_errors=True)
            raise
        except OSError as exc:
            shutil.rmtree(str(tmp_dir), ignore_errors=True)
            raise PlatformError(
                ErrorCategory.IO_ERROR,
                "产物写入失败：%s" % (artifact_id,),
                details={"artifact_id": artifact_id, "error": str(exc)},
            ) from exc
        return artifact

    # ---------- 读取 ----------

    def _artifact_dir(self, artifact_id) -> Path:
        return self.artifacts_root / str(artifact_id)

    def _read_meta(self, artifact_id) -> dict:
        meta_path = self._artifact_dir(artifact_id) / "artifact.json"
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError as exc:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "产物不存在：%s" % (artifact_id,),
                details={"artifact_id": artifact_id},
            ) from exc
        except (OSError, ValueError) as exc:
            raise PlatformError(
                ErrorCategory.INTERNAL,
                "产物元数据读不出来：%s" % (artifact_id,),
                details={"artifact_id": artifact_id},
            ) from exc

    def get(self, artifact_id) -> Artifact:
        """按 artifact_id 取产物元数据。"""
        return Artifact.from_dict(self._read_meta(artifact_id))

    def read(self, artifact_id) -> bytes:
        """按 artifact_id 读产物本体。"""
        meta = self._read_meta(artifact_id)
        path = self.data_dir / meta["path"]
        try:
            return path.read_bytes()
        except OSError as exc:
            raise PlatformError(
                ErrorCategory.IO_ERROR,
                "产物本体读不出来：%s" % (artifact_id,),
                details={"artifact_id": artifact_id},
            ) from exc

    def list_stage(self, stage_id) -> tuple:
        """列出某个阶段的全部产物，按 artifact_id 排序（与时间序一致）。"""
        if not self.artifacts_root.exists():
            return ()
        found = []
        for entry in sorted(self.artifacts_root.iterdir()):
            if not entry.is_dir() or entry.name.startswith("."):
                continue
            meta_path = entry / "artifact.json"
            if not meta_path.is_file():
                continue
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
            except (OSError, ValueError):
                continue
            if meta.get("stage_id") == stage_id:
                found.append(Artifact.from_dict(meta))
        found.sort(key=lambda a: a.artifact_id)
        return tuple(found)
