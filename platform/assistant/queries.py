#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平台助手的只读查询工具（M6 契约第 3 节）。

12 个只读方法，给助手"看平台状态"的那半边能力。规矩逐条对应任务书：

- **全部只读**：不写任何表、不落任何事件。助手自己的会话事件由 M6-T4 的会话层落。
  投影表与命令表用 M5 已验收的 StateStore／CommandStore／ApprovalStore 读；
  这些 store 的构造函数只发一次 CREATE TABLE IF NOT EXISTS，查询本身不写任何行。
- **每个返回值都带 "trust": "data" 与 "source"**，并且整个返回值先过 core.events.redact。
- **不存在的 id 一律抛 PlatformError（PRECONDITION_FAILED）**，不许返回空对象冒充"没有"。
- **上限超了抛错**，不许静默截断。
- read_artifact_excerpt 只读 artifacts/ 里的产物本体，**绝不读工作区文件**。
- list_pending_approvals 不含 params 的值。

只用标准库，零依赖。
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

import flowpkg  # noqa: E402
from control.approvals import ApprovalStore  # noqa: E402
from control.commands import EVENT_BY_STATE, CommandStore  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import redact  # noqa: E402
from runner import failmatrix as failmatrix_mod  # noqa: E402
from runner.artifacts import ArtifactStore  # noqa: E402
from runner.binding import load_binding  # noqa: E402
from runner.flow import load_flow  # noqa: E402
from runner.preflight import preflight as run_preflight  # noqa: E402
from runner.preflight import report_payload  # noqa: E402
from runner.state import StateStore  # noqa: E402

__all__ = ["QueryTools"]


# ------------------------------------------------------------------ 常量

#: 仓库根目录（platform/ 的上一级）。用来定位 examples/platform.toml 与 platform/profiles。
REPO_ROOT = Path(__file__).resolve().parents[2]

#: 能力档案目录的缺省位置。
DEFAULT_PROFILES_DIR = REPO_ROOT / "platform" / "profiles"

#: 找不到同级 platform.toml 时的兜底绑定文件。
FALLBACK_BINDING = REPO_ROOT / "examples" / "platform.toml"

#: 返回值里的固定字段。
TRUST = "data"
SOURCE_EVENTS = "events"
SOURCE_STATE = "state"
SOURCE_ARTIFACTS = "artifacts"
SOURCE_COMMANDS = "commands"
SOURCE_APPROVALS = "approvals"
SOURCE_FLOW = "flow"

#: 上限（任务书第 1 节）。
DEFAULT_AGENT_EVENTS_LIMIT = 50
MAX_AGENT_EVENTS_LIMIT = 200
DEFAULT_EXCERPT_LENGTH = 4096
MAX_EXCERPT_LENGTH = 16384
DEFAULT_LIST_LIMIT = 100
MAX_LIST_LIMIT = 500

#: 门禁结论对应的事件类型（口径与 M5 的 revision 一致）。
GATE_PASSED = "mustfix.gate.passed"
GATE_BLOCKED = "mustfix.gate.blocked"

#: 命令状态事件类型（command.proposed 加上状态机那张表）。
COMMAND_EVENT_TYPES = ("command.proposed",) + tuple(EVENT_BY_STATE.values())

#: 带失败信息的事件类型（explain_error 认这些）。
FAILURE_EVENT_TYPES = (
    "failure.classified",
    "run.rejected",
    "preflight.blocked",
    "artifact.rejected",
    "readonly.violation",
    "permission.denied",
    "mustfix.gate.blocked",
)

#: 事件类型到失败矩阵类别名的对应（矩阵里该类别的 event 字段就是它）。
#: payload 里带了 category 就用 payload 的；没带才落到这张表。
_EVENT_CATEGORY = {
    "preflight.blocked": "preflight_blocked",
    "artifact.rejected": "artifact_schema",
    "readonly.violation": "readonly_violation",
    "permission.denied": "permission_denied",
    "mustfix.gate.blocked": "mustfix_open",
}

#: 失败事件没有写明原因时的兜底说明。
_DEFAULT_REASON = {
    "failure.classified": "失败已归类",
    "run.rejected": "开工前被拒",
    "preflight.blocked": "体检没通过",
    "artifact.rejected": "产物被拒",
    "readonly.violation": "只读阶段检测到工作区改动",
    "permission.denied": "权限请求被拒",
    "mustfix.gate.blocked": "mustFix 门禁没通过",
}

#: 产物不是文本时的说明。
NOT_TEXT = "产物不是文本（不是合法的 UTF-8 字节），不提供文本摘录。"


def _fail(message, **details):
    """统一抛 PlatformError（PRECONDITION_FAILED）。"""
    return PlatformError(
        ErrorCategory.PRECONDITION_FAILED, message, details=details
    )


def _checked_int(value, default, maximum, name, minimum=0):
    """整数参数：缺省用 default，超上限抛错，不静默截断。"""
    if value is None:
        value = default
    if isinstance(value, bool) or not isinstance(value, int):
        raise _fail("%s 必须是整数" % name, **{name: value})
    if value < minimum:
        raise _fail("%s 不能小于 %d" % (name, minimum), **{name: value})
    if value > maximum:
        raise _fail(
            "%s 超过上限 %d" % (name, maximum),
            **{name: value, "max": maximum},
        )
    return value


class QueryTools(object):
    """助手的只读查询工具集。

    events 是 core.events.EventStore；data_dir 是事件库所在的数据目录；
    profiles_dir 是能力档案目录，缺省用 platform/profiles。
    """

    #: list_agents 的 filter 允许的键。
    AGENT_FILTER_KEYS = ("run_id", "stage_id", "harness", "limit")

    #: list_runs 的 filter 允许的键。
    RUN_FILTER_KEYS = ("run_id", "state", "limit")

    def __init__(self, events, data_dir, profiles_dir=None):
        self._events = events
        self._data_dir = Path(data_dir)
        self._profiles_dir = Path(profiles_dir) if profiles_dir else DEFAULT_PROFILES_DIR
        self._state_store = None
        self._command_store = None
        self._approval_store = None
        self._artifact_store = None

    # ---------- 内部：store（懒构造，用到才建） ----------

    @property
    def _state(self):
        if self._state_store is None:
            self._state_store = StateStore(self._events)
        return self._state_store

    @property
    def _commands(self):
        if self._command_store is None:
            self._command_store = CommandStore(self._events)
        return self._command_store

    @property
    def _approvals(self):
        if self._approval_store is None:
            self._approval_store = ApprovalStore(self._events)
        return self._approval_store

    @property
    def _artifacts(self):
        if self._artifact_store is None:
            self._artifact_store = ArtifactStore(self._data_dir)
        return self._artifact_store

    # ---------- 内部：读 ----------

    def _all_events(self):
        """按 seq 升序读全部事件（只读）。"""
        last = self._events.last_seq()
        if last <= 0:
            return []
        return self._events.read(0, limit=last)

    def _has_table(self, name):
        """表在不在（只读查 sqlite_master）。"""
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?",
                (name,),
            ).fetchone()
        return row is not None

    def _select_rows(self, sql, params=()):
        """跑一条只读 SELECT，返回 list[dict]。"""
        with self._events.transaction() as tx:
            rows = tx.execute(sql, params).fetchall()
        return [{key: row[key] for key in row.keys()} for row in rows]

    @staticmethod
    def _event_view(event):
        """事件对外的形状。"""
        return {
            "seq": event.seq,
            "event_id": event.event_id,
            "ts": event.ts,
            "type": event.type,
            "run_id": event.run_id,
            "stage_id": event.stage_id,
            "attempt_id": event.attempt_id,
            "payload": event.payload or {},
        }

    @staticmethod
    def _agent_view(item):
        """agent 对外的形状（字段与任务书一致，不多不少）。"""
        return {
            "agent_id": item.get("agent_id"),
            "attempt_id": item.get("attempt_id"),
            "stage_id": item.get("stage_id"),
            "run_id": item.get("run_id"),
            "harness": item.get("harness"),
            "provider": item.get("provider"),
            "model": item.get("model"),
            "state": item.get("state"),
        }

    def _rebuild_agents(self):
        """从事件里重建 agent 列表。

        attempt.state.changed 给 agent_id／attempt_id／stage_id 与状态；
        stage.dispatched 给 node_id／role／mode／harness／provider／model。
        两种事件的先后不固定（派发在第一次状态变化之前），所以两路都收。
        """
        agents = {}
        order = []
        for event in self._all_events():
            if event.type not in ("attempt.state.changed", "stage.dispatched"):
                continue
            attempt_id = event.attempt_id
            if not attempt_id:
                continue
            item = agents.get(attempt_id)
            if item is None:
                item = {
                    "agent_id": None,
                    "attempt_id": attempt_id,
                    "stage_id": event.stage_id,
                    "run_id": event.run_id,
                    "harness": None,
                    "provider": None,
                    "model": None,
                    "state": None,
                    "_seq": event.seq,
                }
                agents[attempt_id] = item
                order.append(attempt_id)
            if event.agent_id:
                item["agent_id"] = event.agent_id
            if event.stage_id:
                item["stage_id"] = event.stage_id
            if event.run_id:
                item["run_id"] = event.run_id
            payload = event.payload or {}
            if event.type == "attempt.state.changed":
                if payload.get("to"):
                    item["state"] = payload.get("to")
            else:
                for key in ("harness", "provider", "model"):
                    if payload.get(key) is not None:
                        item[key] = payload.get(key)
        result = [agents[key] for key in order]
        self._fill_attempt_state(result)
        return result

    def _fill_attempt_state(self, agents):
        """事件里没给状态时，用 attempts 投影表补（只读）。"""
        missing = [item for item in agents if not item.get("state")]
        if not missing or not self._has_table("attempts"):
            return
        for item in missing:
            rows = self._select_rows(
                "SELECT state FROM attempts WHERE attempt_id = ?",
                (item["attempt_id"],),
            )
            if rows and rows[0].get("state"):
                item["state"] = rows[0]["state"]

    def _agent_items(self, agent_id):
        """某个 agent 的全部 attempt 记录（按事件顺序）。"""
        items = [item for item in self._rebuild_agents() if item.get("agent_id") == agent_id]
        if not items:
            raise _fail("agent 不存在：%s" % agent_id, agent_id=agent_id)
        return items

    def _agent_event_rows(self, items, after=0, types=None):
        """属于某个 agent 的事件（agent_id 或 attempt_id 命中）。"""
        attempt_ids = {item["attempt_id"] for item in items}
        rows = []
        for event in self._all_events():
            if event.seq <= after:
                continue
            if event.agent_id and any(
                event.agent_id == item.get("agent_id") for item in items
            ):
                rows.append(event)
                continue
            if event.attempt_id and event.attempt_id in attempt_ids:
                rows.append(event)
                continue
        if types:
            rows = [event for event in rows if event.type in types]
        return rows

    # ---------- 内部：返回打包 ----------

    def _pack(self, payload, source):
        """统一打包：加 trust 与 source，整个返回值过脱敏。"""
        result = dict(payload)
        result["trust"] = TRUST
        result["source"] = source
        return redact(result)

    @staticmethod
    def _normalize_filter(value, allowed, name):
        """filter 只认白名单里的键，不认识的键抛错。"""
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise _fail("%s 的 filter 必须是对象" % name, filter=value)
        unknown = sorted(key for key in value if key not in allowed)
        if unknown:
            raise _fail(
                "%s 的 filter 有不认识的键：%s（只认 %s）"
                % (name, "、".join(unknown), "、".join(allowed)),
                unknown=unknown,
                allowed=list(allowed),
            )
        return dict(value)

    # ------------------------------------------------------------------ 工具

    def list_agents(self, filter=None):
        """列出平台上的 Agent（从事件里重建）。

        filter 可按 run_id／stage_id／harness 过滤，可带 limit（缺省 100，上限 500）。
        """
        filters = self._normalize_filter(filter, self.AGENT_FILTER_KEYS, "list_agents")
        limit = _checked_int(
            filters.get("limit"), DEFAULT_LIST_LIMIT, MAX_LIST_LIMIT, "limit"
        )
        out = []
        for item in self._rebuild_agents():
            if filters.get("run_id") and item.get("run_id") != filters["run_id"]:
                continue
            if filters.get("stage_id") and item.get("stage_id") != filters["stage_id"]:
                continue
            if filters.get("harness") and item.get("harness") != filters["harness"]:
                continue
            out.append(self._agent_view(item))
            if len(out) >= limit:
                break
        return self._pack({"agents": out, "count": len(out)}, SOURCE_EVENTS)

    def get_agent(self, agent_id):
        """一个 Agent 的当前状态与最近的事件。"""
        items = self._agent_items(agent_id)
        latest = items[-1]
        rows = self._agent_event_rows(items)
        recent = [self._event_view(event) for event in rows[-DEFAULT_AGENT_EVENTS_LIMIT:]]
        return self._pack(
            {"agent": self._agent_view(latest), "recent_events": recent},
            SOURCE_EVENTS,
        )

    def get_agent_events(self, agent_id, after=0, limit=50, types=None):
        """按 seq 游标翻页读某个 Agent 的事件。

        after 是 seq 游标（取 seq > after 的）；next_after 是这一页最后一条的 seq。
        types 给了就按事件类型过滤。
        """
        limit = _checked_int(
            limit, DEFAULT_AGENT_EVENTS_LIMIT, MAX_AGENT_EVENTS_LIMIT, "limit"
        )
        after = _checked_int(after, 0, 2 ** 62, "after")
        wanted = None
        if types is not None:
            if isinstance(types, str):
                types = [types]
            if not isinstance(types, (list, tuple)):
                raise _fail("types 必须是字符串数组", types=types)
            wanted = set(str(item) for item in types)
        items = self._agent_items(agent_id)
        rows = self._agent_event_rows(items, after=after, types=wanted)
        page = rows[:limit]
        next_after = page[-1].seq if page else after
        return self._pack(
            {
                "events": [self._event_view(event) for event in page],
                "count": len(page),
                "next_after": next_after,
            },
            SOURCE_EVENTS,
        )

    def list_runs(self, filter=None):
        """列出 Run。filter 可按 run_id／state 过滤，可带 limit（缺省 100，上限 500）。"""
        filters = self._normalize_filter(filter, self.RUN_FILTER_KEYS, "list_runs")
        limit = _checked_int(
            filters.get("limit"), DEFAULT_LIST_LIMIT, MAX_LIST_LIMIT, "limit"
        )
        out = []
        for row in self._runs_rows():
            if filters.get("run_id") and row.get("run_id") != filters["run_id"]:
                continue
            if filters.get("state") and row.get("state") != filters["state"]:
                continue
            out.append(row)
            if len(out) >= limit:
                break
        return self._pack({"runs": out, "count": len(out)}, SOURCE_STATE)

    def _runs_rows(self):
        """Run 列表：优先读 runs 投影表，表还没有就从事件里重建。"""
        if self._has_table("runs"):
            return self._select_rows(
                "SELECT * FROM runs ORDER BY created_at ASC, run_id ASC"
            )
        rebuilt = {}
        for event in self._all_events():
            if event.type != "run.state.changed" or not event.run_id:
                continue
            row = rebuilt.setdefault(
                event.run_id,
                {"run_id": event.run_id, "state": None, "reason": None},
            )
            payload = event.payload or {}
            if payload.get("to"):
                row["state"] = payload.get("to")
            if payload.get("reason") is not None:
                row["reason"] = payload.get("reason")
        return [rebuilt[key] for key in sorted(rebuilt)]

    def get_run(self, run_id):
        """一个 Run 的投影、它的阶段与这些阶段的产物。"""
        if not self._has_table("runs"):
            # 表都还没有，就不必为了回答"没有"去建表。
            raise _fail("run 不存在：%s" % run_id, run_id=run_id)
        run = self._state.get_run(run_id)
        stages = self._state.list_stages(run_id)
        artifacts = []
        for stage in stages:
            for artifact in self._artifacts.list_stage(stage["stage_id"]):
                artifacts.append(artifact.to_dict())
        return self._pack(
            {"run": run, "stages": stages, "artifacts": artifacts},
            SOURCE_STATE,
        )

    def get_stage(self, stage_id):
        """一个 Stage 的投影、它的尝试、产物、门禁结论与只读结论。"""
        if not self._has_table("stages"):
            raise _fail("stage 不存在：%s" % stage_id, stage_id=stage_id)
        stage = self._state.get_stage(stage_id)
        attempts = self._state.list_attempts(stage_id)
        artifacts = [item.to_dict() for item in self._artifacts.list_stage(stage_id)]
        gate_verdict = self._gate_verdict(stage_id)
        readonly = self._readonly_summary(stage_id)
        return self._pack(
            {
                "stage": stage,
                "attempts": attempts,
                "artifacts": artifacts,
                "gate_verdict": gate_verdict,
                "readonly": readonly,
            },
            SOURCE_STATE,
        )

    def _gate_verdict(self, stage_id):
        """门禁结论：最后一条 mustfix.gate.passed → passed；blocked → blocked；都没有 → none。"""
        verdict = "none"
        last_seq = -1
        for event in self._all_events():
            if event.stage_id != stage_id:
                continue
            if event.type not in (GATE_PASSED, GATE_BLOCKED):
                continue
            if event.seq < last_seq:
                continue
            last_seq = event.seq
            verdict = "passed" if event.type == GATE_PASSED else "blocked"
        return verdict

    def _readonly_summary(self, stage_id):
        """只读结论：快照次数、比对次数、模式锁结论与违规条数。"""
        snapshots = 0
        comparisons = 0
        violations = 0
        mode_lock = None
        for event in self._all_events():
            if event.stage_id != stage_id:
                continue
            payload = event.payload or {}
            if event.type == "readonly.snapshot.taken":
                snapshots += 1
            elif event.type == "readonly.snapshot.compared":
                comparisons += 1
            elif event.type == "readonly.violation":
                violations += 1
            elif event.type == "readonly.mode_lock":
                mode_lock = {
                    "mode": payload.get("mode"),
                    "enabled": payload.get("enabled"),
                    "supported": payload.get("supported"),
                    "reason": payload.get("reason"),
                }
        return {
            "snapshots": snapshots,
            "comparisons": comparisons,
            "mode_lock": mode_lock,
            "violations": violations,
        }

    def get_artifact_metadata(self, artifact_id):
        """一个产物的元数据（不含正文）。"""
        artifact = self._artifacts.get(artifact_id)
        return self._pack({"artifact": artifact.to_dict()}, SOURCE_ARTIFACTS)

    def read_artifact_excerpt(self, artifact_id, start=0, length=4096):
        """读产物本体的一段。

        只读 artifacts/ 里的产物本体，**不读工作区文件**。
        start 与 length 都是字节口径；length 缺省 4096，上限 16384。
        """
        length = _checked_int(length, DEFAULT_EXCERPT_LENGTH, MAX_EXCERPT_LENGTH, "length")
        start = _checked_int(start, 0, 2 ** 62, "start")
        artifact = self._artifacts.get(artifact_id)
        data = self._artifacts.read(artifact_id)
        total = len(data)
        if start > total:
            raise _fail(
                "start 超出产物长度：%d > %d" % (start, total),
                artifact_id=artifact_id,
                start=start,
                total_bytes=total,
            )
        chunk = data[start:start + length]
        try:
            data.decode("utf-8")
            is_text = True
        except UnicodeDecodeError:
            is_text = False
        if is_text:
            # 切片可能把一个多字节字符切成两半：丢掉那半个残字，不算"不是文本"。
            excerpt = chunk.decode("utf-8", errors="ignore")
        else:
            excerpt = NOT_TEXT
        return self._pack(
            {
                "artifact_id": artifact.artifact_id,
                "name": artifact.name,
                "kind": artifact.kind,
                "total_bytes": total,
                "start": start,
                "excerpt": excerpt,
                "truncated": bool(start + length < total),
            },
            SOURCE_ARTIFACTS,
        )

    def list_pending_approvals(self):
        """待人工批准的审批。

        每个元素只有 approval_id／command_id／type／risk／target／expires_at，
        **不含 params 的值**。
        """
        out = []
        for approval_id in self._pending_approval_ids():
            row = self._approvals.get(approval_id)
            if row is None or row.get("state") != "pending":
                continue
            command = self._commands.get(row.get("command_id"))
            out.append(
                {
                    "approval_id": row.get("approval_id"),
                    "command_id": row.get("command_id"),
                    "type": command.get("type") if command else None,
                    "risk": command.get("risk") if command else None,
                    "target": command.get("target") if command else None,
                    "expires_at": row.get("expires_at"),
                }
            )
        return self._pack({"approvals": out, "count": len(out)}, SOURCE_APPROVALS)

    def _pending_approval_ids(self):
        """pending 审批的 id 列表（只读）。"""
        if not self._has_table("approvals"):
            return []
        rows = self._select_rows(
            "SELECT approval_id FROM approvals WHERE state = 'pending' "
            "ORDER BY created_at ASC, approval_id ASC"
        )
        return [row["approval_id"] for row in rows]

    def get_command(self, command_id):
        """一条命令的记录与它的状态历史。"""
        if not self._has_table("commands"):
            raise _fail("command 不存在：%s" % command_id, command_id=command_id)
        command = self._commands.get(command_id)
        if command is None:
            raise _fail("command 不存在：%s" % command_id, command_id=command_id)
        history = []
        for event in self._all_events():
            if event.type not in COMMAND_EVENT_TYPES:
                continue
            payload = event.payload or {}
            if payload.get("command_id") != command_id:
                continue
            history.append(
                {
                    "seq": event.seq,
                    "type": event.type,
                    "to_state": payload.get("to_state"),
                    "reason": payload.get("reason"),
                }
            )
        history.sort(key=lambda item: item["seq"])
        return self._pack({"command": command, "history": history}, SOURCE_COMMANDS)

    def doctor_flow(self, flow_ref):
        """给一个工作流包做体检：十项校验 + 能力体检。

        **不建 run、不落事件**：只是体检。
        """
        if not isinstance(flow_ref, str) or not flow_ref.strip():
            raise _fail("flow_ref 必须是非空字符串", flow_ref=flow_ref)
        pkg = Path(flow_ref).expanduser()
        if not pkg.is_dir():
            raise _fail("工作流包目录不存在：%s" % pkg, flow_ref=str(pkg))
        findings = flowpkg.validate(str(pkg))
        finding_views = [
            {"code": item.code, "level": item.level, "message": item.message}
            for item in findings
        ]
        errors = [item for item in findings if item.level == "ERROR"]
        if errors:
            preflight_view = {
                "ok": False,
                "checks": [
                    {
                        "name": "flow.validate",
                        "ok": False,
                        "level": "error",
                        "detail": "工作流包没通过十项校验，体检没有跑：%s"
                        % "；".join(str(item) for item in errors),
                    }
                ],
                "blocked": ["flow_invalid"],
                "downgrades": [],
            }
            ok = False
        else:
            preflight_view = self._preflight_for(pkg)
            ok = bool(preflight_view.get("ok"))
        return self._pack(
            {
                "flow_ref": str(pkg),
                "findings": finding_views,
                "preflight": preflight_view,
                "ok": ok,
            },
            SOURCE_FLOW,
        )

    def _preflight_for(self, pkg):
        """能力体检。拦下了就把结论原样带回，不抛给调用方。"""
        binding_path = self._binding_path_for(pkg)
        try:
            flow = load_flow(str(pkg))
            binding = load_binding(str(binding_path))
            report = run_preflight(
                flow, binding, profiles_dir=str(self._profiles_dir)
            )
        except PlatformError as exc:
            details = exc.details if isinstance(exc.details, dict) else {}
            return {
                "ok": False,
                "checks": list(details.get("checks") or []),
                "blocked": list(details.get("blocked") or []),
                "downgrades": list(details.get("downgrades") or []),
            }
        return report_payload(report)

    def _binding_path_for(self, pkg):
        """绑定文件：flow_ref 同级的 platform.toml；没有就用 examples/platform.toml。"""
        candidates = [
            pkg.parent / "platform.toml",
            pkg / "platform.toml",
            FALLBACK_BINDING,
        ]
        for candidate in candidates:
            if candidate.is_file():
                return candidate
        raise _fail(
            "找不到本机绑定文件 platform.toml（试过：%s）"
            % "、".join(str(item) for item in candidates),
            flow_ref=str(pkg),
        )

    def explain_error(self, event_or_attempt_id):
        """解释一个失败：给分类、动作、可否重试、终态与下一步建议。

        给的是**建议**，不替人决定。
        """
        if not isinstance(event_or_attempt_id, str) or not event_or_attempt_id.strip():
            raise _fail("id 必须是非空字符串", id=event_or_attempt_id)
        ident = event_or_attempt_id.strip()
        events = self._all_events()
        matched = [event for event in events if event.event_id == ident]
        if matched:
            kind = "event"
            failure = self._failure_for_event(matched[0], events)
        else:
            attempt = self._attempt_row(ident)
            if attempt is None:
                raise _fail(
                    "事件或 attempt 不存在：%s" % ident, id=ident
                )
            kind = "attempt"
            failure = self._failure_for_attempt(attempt, events)
            if failure is None:
                raise _fail("该 attempt 没有失败事件：%s" % ident, id=ident)
        return self._pack(self._explain(failure, ident, kind), SOURCE_EVENTS)

    def _attempt_row(self, attempt_id):
        """attempt 投影行；没有这张表或没有这一行就返回 None。"""
        if not self._has_table("attempts"):
            return None
        rows = self._select_rows(
            "SELECT * FROM attempts WHERE attempt_id = ?", (attempt_id,)
        )
        return rows[0] if rows else None

    def _failure_for_event(self, event, events):
        """给定一个事件，找出对应的失败事件。"""
        if event.type in FAILURE_EVENT_TYPES:
            return event
        for candidate in reversed(events):
            if candidate.type not in FAILURE_EVENT_TYPES:
                continue
            if event.attempt_id and candidate.attempt_id == event.attempt_id:
                return candidate
            if (
                not event.attempt_id
                and candidate.stage_id
                and candidate.stage_id == event.stage_id
            ):
                return candidate
        raise _fail(
            "这个事件没有对应的失败信息：%s" % event.event_id,
            event_id=event.event_id,
            event_type=event.type,
        )

    def _failure_for_attempt(self, attempt, events):
        """给定一个 attempt，找出它最后一条失败事件。"""
        attempt_id = attempt.get("attempt_id")
        stage_id = attempt.get("stage_id")
        for candidate in reversed(events):
            if candidate.type not in FAILURE_EVENT_TYPES:
                continue
            if attempt_id and candidate.attempt_id == attempt_id:
                return candidate
            if (
                not candidate.attempt_id
                and stage_id
                and candidate.stage_id == stage_id
            ):
                return candidate
        return None

    def _explain(self, failure, ident, kind):
        """把一条失败事件翻译成失败矩阵里的分类与建议。"""
        payload = failure.payload or {}
        raw_category = payload.get("category")
        if not isinstance(raw_category, str) or not raw_category.strip():
            raw_category = _EVENT_CATEGORY.get(failure.type)
        row = failmatrix_mod.classify(raw_category if raw_category else "")
        if payload.get("unknown") is True:
            row = dict(row)
            row["unknown"] = True
        category = row.get("category")
        reason = self._reason_for(failure)
        if raw_category and raw_category != category:
            reason = "%s（原始分类 %s）" % (reason, raw_category)
        return {
            "id": ident,
            "kind": kind,
            "category": category,
            "action": row.get("action"),
            "retryable": bool(row.get("retryable")),
            "terminal": row.get("terminal"),
            "unknown": bool(row.get("unknown")),
            "reason": reason,
            "event_id": failure.event_id,
            "attempt_id": failure.attempt_id,
            "stage_id": failure.stage_id,
            "run_id": failure.run_id,
            "suggestion": self._suggestion(row),
        }

    @staticmethod
    def _reason_for(failure):
        """失败原因：优先取 payload 里的 reason／message／error。"""
        payload = failure.payload or {}
        for key in ("reason", "message", "error", "detail"):
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value
            if isinstance(value, dict):
                message = value.get("message")
                if isinstance(message, str) and message.strip():
                    return message
        gate = payload.get("gate")
        if isinstance(gate, dict):
            for key in ("reason", "message"):
                value = gate.get(key)
                if isinstance(value, str) and value.strip():
                    return value
        return _DEFAULT_REASON.get(failure.type, "这条事件没有写明原因")

    @staticmethod
    def _suggestion(row):
        """下一步可以做什么——只是建议，不替人决定。"""
        category = row.get("category")
        action = row.get("action")
        next_action = failmatrix_mod.NEXT_ACTION.get(category)
        if next_action:
            return next_action
        if row.get("unknown"):
            return (
                "这条失败没有归到失败矩阵里的类别（动作 %s）："
                "建议看原始事件与错误信息，由人判断怎么处理。" % action
            )
        if row.get("retryable"):
            limit = row.get("max_retries")
            suffix = "（上限 %d 次）" % limit if limit else ""
            return "可以按动作 %s 重试%s；要不要重试由人决定。" % (action, suffix)
        terminal = row.get("terminal")
        if terminal == "waiting_human":
            return "等人类决定后继续（动作 %s）；助手不替人拍板。" % action
        if terminal == "blocked":
            return (
                "需要人处理阻塞项之后重新派发（动作 %s）；助手只报告，不自行放行。"
                % action
            )
        if terminal == "failed":
            return (
                "这个失败已经是终态（动作 %s）：需要重新发起一次运行，"
                "由人决定。" % action
            )
        return "按动作 %s 处理；助手只给建议，不替人执行。" % action
