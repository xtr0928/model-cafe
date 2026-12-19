#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""试跑（M8-T3）：在临时目录里跑一个只读阶段，确认分享包在本机能通。

规矩（M8 契约第 5 节）：
- 临时目录：work_root/<随机>/project（git 基线由 gitops.ensure_baseline 建）与
  work_root/<随机>/data（平台数据目录）。**不许碰对方工作区、不许写对方的 data_dir。**
- 只选 mode 为 readonly 的节点（没有就 PRECONDITION_FAILED，不许改成跑写阶段）。
- 先看 T2 报告：有 rejected 角色 → 不许试跑（PRECONDITION_FAILED 并带报告）。
- 落一条 share.trial_finished；失败按 failmatrix 给 failure 与 next_step。
- 零依赖，只用标准库。
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import uuid
from pathlib import Path

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

import flowpkg  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner import failmatrix as failmatrix_mod  # noqa: E402

__all__ = ["trial", "READONLY_MODE"]

READONLY_MODE = "readonly"


def _load_flow_doc(pkg: Path):
    path = pkg / flowpkg.FLOW_NAME
    if not path.is_file():
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "试跑需要包目录里的 %s：%s" % (flowpkg.FLOW_NAME, pkg),
            details={"pkg": str(pkg)},
        )
    try:
        return flowpkg.load_json(str(path))
    except Exception as exc:  # noqa: BLE001
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "flow.json 读不动：%s" % exc,
            details={"pkg": str(pkg)},
        ) from exc


def _pick_readonly_node(flow_doc):
    nodes = flow_doc.get("nodes") if isinstance(flow_doc, dict) else None
    for node in nodes or []:
        if isinstance(node, dict) and str(node.get("mode") or "").strip().lower() == READONLY_MODE:
            return node
    return None


def _build_trimmed_package(pkg: Path, node: dict, dest: Path) -> Path:
    """在临时目录里造一份「只含这个只读节点」的小包。

    上游输入（from_ref）改成外部输入，由调用方用占位文本喂进去；
    这样不需要真跑前面的阶段。
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    doc = _load_flow_doc(pkg)
    trimmed = json.loads(json.dumps(doc))
    picked = None
    for item in trimmed.get("nodes") or []:
        if isinstance(item, dict) and item.get("id") == node.get("id"):
            picked = json.loads(json.dumps(item))
            break
    if picked is None:
        raise PlatformError(ErrorCategory.PRECONDITION_FAILED, "找不到只读节点")
    for port in picked.get("inputs") or []:
        if isinstance(port, dict) and port.get("from"):
            port["from"] = None
    # 其它阶段都被裁掉了：跨阶段的声明（必须回应、回应谁、验证谁、门禁）也一并去掉，
    # 否则十项校验（如 08：声明 must_fix 却没有 responds_to 回应）会失败。
    for key in ("must_fix", "responds_to", "verifies", "gate"):
        picked.pop(key, None)
    trimmed["nodes"] = [picked]
    roles = trimmed.get("roles") or {}
    role = picked.get("role")
    if isinstance(roles, dict) and role in roles:
        trimmed["roles"] = {role: roles[role]}
    trimmed.pop("requires", None)
    # 目录名必须等于 identity.id（flowpkg 第 01 项）
    ident = trimmed.get("identity") if isinstance(trimmed.get("identity"), dict) else {}
    ident_id = str(ident.get("id") or dest.name)
    trimmed["identity"] = dict(ident, id=ident_id)
    out_pkg = dest / ident_id
    out_pkg.mkdir(parents=True, exist_ok=True)
    # 复制提示词/schema 等子目录，以及 meta.json／README.md 这类顶层文件
    for entry in pkg.iterdir():
        if entry.is_dir() and entry.name != ".git":
            shutil.copytree(str(entry), str(out_pkg / entry.name), dirs_exist_ok=True)
        elif entry.is_file() and entry.name in ("meta.json", "README.md"):
            shutil.copyfile(str(entry), str(out_pkg / entry.name))
    with open(out_pkg / flowpkg.FLOW_NAME, "w", encoding="utf-8") as fh:
        json.dump(trimmed, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    flowpkg.write_manifest(str(out_pkg))
    return out_pkg


def trial(pkg_dir, *, binding_path, profiles_dir, work_root=None, events=None) -> dict:
    """在临时目录里跑一个只读阶段。返回结论 dict；不写对方工作区。"""
    from share.import_report import build_report

    pkg = Path(str(pkg_dir)).expanduser().resolve()
    if not pkg.is_dir():
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "试跑的包目录不存在：%s" % pkg,
            details={"pkg": str(pkg)},
        )

    # 1) T2 报告：有 rejected 角色不许试跑
    report = build_report(pkg, profiles_dir=profiles_dir, binding_path=binding_path)
    rejected = [e.get("role") for e in report.get("roles") or []
                if e.get("status") == "rejected"]
    if rejected:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "导入体检有被拒的角色（%s），不许试跑" % "、".join(str(r) for r in rejected),
            details={"rejected_roles": rejected, "report": report},
        )

    # 2) 必须有只读节点
    flow_doc = _load_flow_doc(pkg)
    node = _pick_readonly_node(flow_doc)
    if node is None:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "包里没有 mode 为 readonly 的节点，试跑只跑只读阶段、不会改成跑写阶段",
            details={"pkg": str(pkg)},
        )

    # 3) 临时目录（绝不碰对方工作区与 data_dir）
    root_base = Path(str(work_root)).expanduser().resolve() if work_root else None
    if root_base is not None:
        root_base.mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix="m8-trial-", dir=str(root_base) if root_base else None))
    project = scratch / "project"
    data = scratch / "data"
    project.mkdir()
    data.mkdir()
    trimmed_pkg = _build_trimmed_package(pkg, node, scratch / "pkg")

    # 外部输入：给上游输入端口喂占位文本
    inputs = {}
    for port in node.get("inputs") or []:
        if isinstance(port, dict) and port.get("id"):
            inputs[str(port["id"])] = "（试跑占位输入）"

    own_store = None
    store = events
    if store is None:
        own_store = EventStore(str(data))
        store = own_store

    from runner.runner import run_workflow

    failure = None
    next_step = None
    failure_message = None
    ok = False
    stage_id = None
    artifact_ids = []
    workflow_id = None
    if isinstance(flow_doc, dict):
        ident = flow_doc.get("identity")
        if isinstance(ident, dict):
            workflow_id = ident.get("id")
    try:
        result = run_workflow(
            flow_pkg=str(trimmed_pkg), project=str(project), data_dir=str(data),
            binding_path=str(binding_path), profiles_dir=str(profiles_dir),
            inputs=inputs, max_stages=1,
        )
        ok = True
        stages = result.get("stages") or []
        if stages:
            stage_id = stages[0].get("stage_id")
            artifact_ids = [a.get("artifact_id") for a in (stages[0].get("artifacts") or [])]
        if isinstance(result, dict) and result.get("ok") is False:
            ok = False
    except PlatformError as exc:
        row = failmatrix_mod.classify(exc)
        failure = row.get("category") or "unknown"
        next_step = row.get("next_action") or row.get("action") or "stop"
        failure_message = str(exc)
    except Exception as exc:  # noqa: BLE001 - 未归类的失败也要有分类与下一步
        row = failmatrix_mod.classify(exc)
        failure = row.get("category") or "unknown"
        next_step = row.get("next_action") or row.get("action") or "stop"
        failure_message = "%s: %s" % (type(exc).__name__, exc)

    payload = {
        "pkg": str(pkg), "workflow_id": workflow_id, "ok": bool(ok),
        "stage_id": stage_id, "artifact_ids": list(artifact_ids),
        "failure": failure, "next_step": next_step,
    }
    try:
        store.append("share.trial_finished", payload=payload)
    except Exception:  # noqa: BLE001 - 事件落不下不抹掉试跑结论
        pass
    if own_store is not None:
        try:
            own_store.close()
        except Exception:  # noqa: BLE001
            pass

    return {
        "ok": bool(ok),
        "stage_id": stage_id,
        "artifact_ids": list(artifact_ids),
        "failure": failure,
        "next_step": next_step,
        "failure_message": failure_message,
        "work_root": str(scratch),
        "report": {
            "ok": report.get("ok"),
            "roles": [{"role": e.get("role"), "status": e.get("status")}
                      for e in report.get("roles") or []],
        },
    }
