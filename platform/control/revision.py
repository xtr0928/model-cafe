#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""目标 revision 读取器（M5 契约第 6 节与第 13.3 节）。

revision 是**对目标当前状态取的指纹**，不是自增计数器：任何状态变化
（改产物、加 Attempt、改门禁结论、改 run 状态、改绑定、改工作流包）
都会自然让旧批准失效。

口径（照契约 13.3 定死，一个字都不许自行改）：

- run_revision = fingerprint({workflow_hash, binding_sha256, status, stages})
- stage_revision = fingerprint({workflow_hash, binding_sha256, node_id,
                                attempt_ids, artifact_sha256s, gate_verdict, state})
- binding_revision = "sha256:" + sha256(文件字节)
- workflow_revision = fingerprint({workflow_hash, binding_sha256})

其中：

- workflow_hash：runs 表的 workflow_hash（StateStore.get_run 读）。
- binding_sha256：该 run 的事件里**最后一条** `binding.loaded` 的 payload 里的
  绑定路径，对该文件的**字节**算 sha256（格式 "sha256:"+hex）；
  没有这条事件 → "sha256:unknown"；路径不存在或读不出来 → "sha256:missing"。
- status：runs 表的 state。
- stages：按 (node_id, stage_id) 升序，每个元素是
  {node_id, attempt_ids, artifact_sha256s, gate_verdict}：
  - attempt_ids：StateStore.list_attempts(stage_id) 的 attempt_id 列表，升序；
  - artifact_sha256s：ArtifactStore(data_dir).list_stage(stage_id) 的条目，
    取 {artifact_id, name, sha256, bytes}，按 artifact_id 升序；
  - gate_verdict：该 stage 的事件里最后一条 mustfix.gate.passed → "passed"，
    最后一条 mustfix.gate.blocked → "blocked"，都没有 → "none"；
    两条都有时取 seq 更大的那条。
- attempt_ids 升序；stages 升序；键顺序由规范化 JSON 保证（键排序）。

run_id 或 stage_id 不存在 → 抛 PlatformError（PRECONDITION_FAILED），
**不许返回占位值**（占位只用于 binding_sha256 那一项）。

本模块**只读**：不写任何表、不落任何事件。

只用标准库，零依赖。
"""

from __future__ import annotations

import hashlib
import os
import sys
from datetime import datetime
from pathlib import Path

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

import flowpkg  # noqa: E402
from control.commands import canonical_json  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from runner.artifacts import ArtifactStore  # noqa: E402
from runner.state import StateStore  # noqa: E402

__all__ = [
    "REVISION_MISSING",
    "REVISION_UNKNOWN",
    "RevisionReader",
]

# binding_sha256 的两个占位值（只用于这一项，别处不许用占位）。
REVISION_UNKNOWN = "sha256:unknown"
REVISION_MISSING = "sha256:missing"

# binding.loaded 事件 payload 里绑定路径的键名。
# 契约 13.3 与抽查脚本用 "binding"；M3 工头落的那条事件（M3 已验收模块，
# 不好改）用 "source_path"。两个都认，先 "binding" 后 "source_path"。
_BINDING_PATH_KEYS = ("binding", "source_path")

# 门禁结论对应的事件类型。
_GATE_PASSED = "mustfix.gate.passed"
_GATE_BLOCKED = "mustfix.gate.blocked"


def _fail(message, **details):
    """统一抛 PlatformError（PRECONDITION_FAILED）。"""
    return PlatformError(
        ErrorCategory.PRECONDITION_FAILED, message, details=details
    )


def _fingerprint(obj) -> str:
    """规范化 JSON 后取 sha256，返回 "sha256:" + 64 位小写十六进制。"""
    digest = hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()
    return "sha256:" + digest


def _sha256_of_file(path) -> str:
    """文件字节的 sha256，格式 "sha256:"+hex。读不出来抛 OSError。"""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def _binding_path(payload) -> str | None:
    """从 binding.loaded 的 payload 里取绑定路径；取不到返回 None。"""
    if not isinstance(payload, dict):
        return None
    for key in _BINDING_PATH_KEYS:
        value = payload.get(key)
        if isinstance(value, str) and value:
            return value
    return None


class RevisionReader:
    """按目标当前状态算指纹。**只读**：不写表、不落事件。

    events 是 core.events.EventStore；data_dir 是产物与投影所在的根目录。
    """

    def __init__(self, events, data_dir):
        self._events = events
        self._data_dir = Path(data_dir)
        self._state = None
        self._artifacts = None

    # ---------- 只读依赖（延迟建，避免构造时就有副作用） ----------

    @property
    def _states(self) -> StateStore:
        """StateStore。表建在 EventStore 的同一个库里，缺失时补建是它的固有行为。"""
        if self._state is None:
            self._state = StateStore(self._events)
        return self._state

    @property
    def _artifact_store(self) -> ArtifactStore:
        if self._artifacts is None:
            self._artifacts = ArtifactStore(self._data_dir)
        return self._artifacts

    # ---------- 公共接口 ----------

    def run_revision(self, run_id) -> str:
        """run 目标的指纹。run 不存在抛 PlatformError。"""
        run = self._states.get_run(run_id)
        events = self._events.read_run(run_id)
        stages = []
        for stage in self._states.list_stages(run_id):
            stage_id = stage["stage_id"]
            stages.append(
                (
                    stage["node_id"],
                    stage_id,
                    {
                        "node_id": stage["node_id"],
                        "attempt_ids": self._attempt_ids(stage_id),
                        "artifact_sha256s": self._artifact_sha256s(stage_id),
                        "gate_verdict": self._gate_verdict(events, stage_id),
                    },
                )
            )
        stages.sort(key=lambda item: (item[0], item[1]))
        return _fingerprint(
            {
                "workflow_hash": run["workflow_hash"],
                "binding_sha256": self._run_binding_sha256(events),
                "status": run["state"],
                "stages": [item[2] for item in stages],
            }
        )

    def stage_revision(self, stage_id) -> str:
        """stage 目标的指纹。stage 不存在抛 PlatformError。"""
        stage = self._states.get_stage(stage_id)
        run_id = stage["run_id"]
        run = self._states.get_run(run_id)
        events = self._events.read_run(run_id)
        return _fingerprint(
            {
                "workflow_hash": run["workflow_hash"],
                "binding_sha256": self._run_binding_sha256(events),
                "node_id": stage["node_id"],
                "attempt_ids": self._attempt_ids(stage_id),
                "artifact_sha256s": self._artifact_sha256s(stage_id),
                "gate_verdict": self._gate_verdict(events, stage_id),
                "state": stage["state"],
            }
        )

    def binding_revision(self, binding_path) -> str:
        """binding 目标的指纹：绑定文件字节的 sha256。

        文件不存在或读不出来 → 抛 PlatformError（PRECONDITION_FAILED）。
        """
        path = str(binding_path)
        if not path:
            raise _fail("绑定路径不能为空", binding_path=path)
        try:
            return _sha256_of_file(path)
        except OSError as exc:
            raise _fail(
                "绑定文件读不出来：%s" % path,
                binding_path=path,
                error=str(exc),
            ) from exc

    def workflow_revision(self, flow_pkg, binding_path) -> str:
        """workflow 目标的指纹：工作流包哈希与绑定文件哈希。"""
        try:
            workflow_hash = flowpkg.workflow_hash(str(flow_pkg))
        except (OSError, ValueError) as exc:
            raise _fail(
                "工作流包读不出来：%s" % flow_pkg,
                flow_pkg=str(flow_pkg),
                error=str(exc),
            ) from exc
        return _fingerprint(
            {
                "workflow_hash": workflow_hash,
                "binding_sha256": self.binding_revision(binding_path),
            }
        )

    def current(self, target: dict, *, params: dict | None = None) -> str:
        """按 target["kind"] 分派。"""
        if not isinstance(target, dict):
            raise _fail("target 必须是对象")
        kind = target.get("kind")
        target_id = target.get("id")
        if kind == "run":
            return self.run_revision(target_id)
        if kind == "stage":
            return self.stage_revision(target_id)
        if kind == "binding":
            return self.binding_revision(target_id)
        if kind == "workflow":
            values = params or {}
            flow_pkg_path = values.get("flow_pkg")
            binding_path = values.get("binding_path")
            if not flow_pkg_path or not binding_path:
                raise _fail(
                    "workflow 目标需要 params 里的 flow_pkg 与 binding_path",
                    flow_pkg=flow_pkg_path,
                    binding_path=binding_path,
                )
            return self.workflow_revision(flow_pkg_path, binding_path)
        raise _fail("未知的 target kind：%r" % (kind,), kind=kind)

    # ---------- 内部口径 ----------

    def _run_binding_sha256(self, events) -> str:
        """该 run 的 binding_sha256：最后一条 binding.loaded 事件的绑定路径。"""
        last = None
        for event in events:
            if event.type == "binding.loaded":
                last = event
        if last is None:
            return REVISION_UNKNOWN
        path = _binding_path(last.payload)
        if path is None:
            return REVISION_MISSING
        try:
            return _sha256_of_file(path)
        except OSError:
            return REVISION_MISSING

    def _attempt_ids(self, stage_id) -> list:
        """该 stage 的 attempt_id 列表，升序。"""
        attempts = self._states.list_attempts(stage_id)
        return sorted(item["attempt_id"] for item in attempts)

    def _artifact_sha256s(self, stage_id) -> list:
        """该 stage 的产物摘要列表，按 artifact_id 升序。"""
        artifacts = self._artifact_store.list_stage(stage_id)
        return [
            {
                "artifact_id": item.artifact_id,
                "name": item.name,
                "sha256": item.sha256,
                "bytes": item.bytes,
            }
            for item in sorted(artifacts, key=lambda item: item.artifact_id)
        ]

    def _gate_verdict(self, events, stage_id) -> str:
        """该 stage 的门禁结论；两条都有时取 seq 更大的那条。"""
        verdict = "none"
        best_seq = None
        for event in events:
            if event.stage_id != stage_id:
                continue
            if event.type == _GATE_PASSED:
                current = "passed"
            elif event.type == _GATE_BLOCKED:
                current = "blocked"
            else:
                continue
            if best_seq is None or event.seq > best_seq:
                best_seq = event.seq
                verdict = current
        return verdict
