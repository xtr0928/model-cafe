#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""人工审批（M5 契约第 5、9、13.2、13.8 节）。

规矩：

- 审批表 approvals 建在 EventStore 的同一个 platform.db 里，用
  events.transaction()；状态变化与事件同事务（照 runner/state.py 与
  control/commands.py 的规矩）。
- **只有人类能批准**：actor.type 必须是 human，否则拒绝并落一条
  command.denied；批准人 id 与命令 requester id 相同且 requester.type 是
  human 时不许自批。
- 批准只对绑定的 action_hash 与 expected_revision 生效；命令体变了必须
  重新批准（action_hash_mismatch 时审批保持 pending，不许消耗）。
- **一次性**：mark_used 之后不能再用（approval_already_used）。
- **过期**：now 超过 expires_at → 审批与命令一起置 expired。
- request（建 pending 行）与 mark_used **不落事件**：封闭清单里没有对应
  的事件类型，command.proposed 与 command.approved 已经留痕。

只用标准库，零依赖。
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timedelta

_PLATFORM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from control.commands import (  # noqa: E402
    COMMAND_TRANSITIONS,
    EVENT_BY_STATE,
    RISK,
    TERMINAL_STATES,
    CommandStore,
    action_hash as action_hash_of,
)
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import redact  # noqa: E402
from core.ids import new_id  # noqa: E402

__all__ = [
    "APPROVAL_STATES",
    "DEFAULT_TTL_SECONDS",
    "MAX_TTL_SECONDS",
    "MIN_TTL_SECONDS",
    "ApprovalStore",
]

# 审批状态集合（封闭）。
APPROVAL_STATES = ("pending", "granted", "denied", "used", "expired")

# ttl 上下限（契约 13.8：缺省 1800，上限 86400）。
DEFAULT_TTL_SECONDS = 1800
MIN_TTL_SECONDS = 1
MAX_TTL_SECONDS = 86400

DEFAULT_ACTOR = {"type": "platform", "id": "cafe"}


# ---------- 内部工具 ----------


def _fail(message, **details):
    """统一抛 PlatformError（PRECONDITION_FAILED）。"""
    return PlatformError(
        ErrorCategory.PRECONDITION_FAILED, message, details=details
    )


def _dumps(obj) -> str:
    """落库用的 JSON 文本。"""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _now_iso(moment: datetime) -> str:
    """ISO 8601 带时区，毫秒精度（与事件时间戳同口径）。"""
    return moment.astimezone().isoformat(timespec="milliseconds")


def _resolve_now(now) -> datetime:
    """把调用方给的 now 统一成带时区的 datetime。

    None → 本机当前时间；字符串 → ISO 8601；datetime → 原样（不带时区的
    按本机时区补上）。
    """
    if now is None:
        return datetime.now().astimezone()
    if isinstance(now, datetime):
        return now if now.tzinfo is not None else now.astimezone()
    if isinstance(now, str):
        try:
            parsed = datetime.fromisoformat(now)
        except ValueError as exc:
            raise _fail(
                "now 必须是 ISO 8601 字符串或 datetime：%r" % (now,), now=now
            ) from exc
        return parsed if parsed.tzinfo is not None else parsed.astimezone()
    raise _fail("now 必须是 ISO 8601 字符串或 datetime：%r" % (now,), now=now)


def _parse_iso(text) -> datetime:
    """解析落盘的 ISO 时间。"""
    return datetime.fromisoformat(text)


def _actor_type(actor) -> str:
    """事件 payload 里的 actor_type。"""
    if isinstance(actor, dict) and isinstance(actor.get("type"), str):
        return actor["type"]
    return "unknown"


def _is_human(actor) -> bool:
    """actor 必须是 {"type","id"} 且 type == "human"。"""
    if not isinstance(actor, dict):
        return False
    if actor.get("type") != "human":
        return False
    ident = actor.get("id")
    return isinstance(ident, str) and ident != ""


def _safe_approver(actor) -> dict:
    """落盘的批准人：只留 type 与 id，并过 redact。"""
    if not isinstance(actor, dict):
        return {"type": "unknown", "id": "unknown"}
    return redact({"type": actor.get("type"), "id": actor.get("id")})


def _event_actor(actor) -> dict:
    """事件 actor。"""
    if isinstance(actor, dict):
        return redact(dict(actor))
    return dict(DEFAULT_ACTOR)


def _row_to_dict(row) -> dict:
    """approvals 行转字典。"""
    return {
        "approval_id": row["approval_id"],
        "command_id": row["command_id"],
        "action_hash": row["action_hash"],
        "expected_revision": row["expected_revision"],
        "approver": json.loads(row["approver"]) if row["approver"] else None,
        "state": row["state"],
        "created_at": row["created_at"],
        "expires_at": row["expires_at"],
        "used_at": row["used_at"],
        "denied_reason": row["denied_reason"],
    }


class ApprovalStore:
    """人工审批记录与审批决策。

    events 是 core.events.EventStore；approvals 表建在它的 platform.db 里。
    """

    def __init__(self, events):
        self._events = events
        self._ensure_tables()

    # ---------- 建表 ----------

    def _ensure_tables(self) -> None:
        with self._events.transaction() as tx:
            tx.execute(
                """
                CREATE TABLE IF NOT EXISTS approvals (
                    approval_id       TEXT PRIMARY KEY,
                    command_id        TEXT NOT NULL,
                    action_hash       TEXT NOT NULL,
                    expected_revision TEXT NOT NULL,
                    approver          TEXT,
                    state             TEXT NOT NULL,
                    created_at        TEXT NOT NULL,
                    expires_at        TEXT NOT NULL,
                    used_at           TEXT,
                    denied_reason     TEXT
                )
                """
            )
            tx.execute(
                "CREATE INDEX IF NOT EXISTS idx_approvals_command "
                "ON approvals(command_id)"
            )
            tx.execute(
                "CREATE INDEX IF NOT EXISTS idx_approvals_state ON approvals(state)"
            )

    # ---------- 读取 ----------

    def get(self, approval_id) -> dict | None:
        """读一条审批。不存在返回 None。"""
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
        if row is None:
            return None
        return _row_to_dict(row)

    # ---------- 申请 ----------

    def request(self, command: dict, *, ttl_seconds=DEFAULT_TTL_SECONDS, now=None) -> dict:
        """申请审批：为一条 L2 的 proposed 命令建 pending 行。

        同一个 command_id 已有 pending 行 → 幂等返回那一行。
        **不落事件**（契约 13.8：command.proposed 已经留痕）。
        """
        ttl = _check_ttl(ttl_seconds)
        moment = _resolve_now(now)

        if not isinstance(command, dict):
            raise _fail("命令必须是对象")
        ctype = command.get("type")
        if RISK.get(ctype) != "L2":
            raise _fail(
                "只有 L2 命令需要人工审批：%r" % (ctype,),
                type=ctype,
                risk=RISK.get(ctype),
            )
        if command.get("state") != "proposed":
            raise _fail(
                "只有 proposed 状态的命令可以申请审批",
                command_id=command.get("command_id"),
                state=command.get("state"),
            )
        command_id = command.get("command_id")
        if not isinstance(command_id, str) or not command_id:
            raise _fail("命令缺少 command_id")

        act = command.get("action_hash")
        if not isinstance(act, str) or not act:
            act = action_hash_of(command)
        revision = command.get("expected_revision")
        if not isinstance(revision, str) or not revision:
            raise _fail(
                "命令缺少 expected_revision", command_id=command_id
            )

        with self._events.transaction() as tx:
            cmd_row = tx.execute(
                "SELECT * FROM commands WHERE command_id = ?", (command_id,)
            ).fetchone()
            if cmd_row is None:
                raise _fail("命令不存在：%s" % command_id, command_id=command_id)

            existing = tx.execute(
                """
                SELECT * FROM approvals
                WHERE command_id = ? AND state = 'pending'
                ORDER BY created_at ASC, approval_id ASC
                LIMIT 1
                """,
                (command_id,),
            ).fetchone()
            if existing is not None:
                # 幂等：同一命令只留一条 pending 行，不落事件。
                return {"ok": True, "approval": _row_to_dict(existing)}

            approval_id = new_id("approval")
            tx.execute(
                """
                INSERT INTO approvals
                    (approval_id, command_id, action_hash, expected_revision,
                     approver, state, created_at, expires_at, used_at,
                     denied_reason)
                VALUES (?, ?, ?, ?, NULL, 'pending', ?, ?, NULL, NULL)
                """,
                (
                    approval_id,
                    command_id,
                    act,
                    revision,
                    _now_iso(moment),
                    _now_iso(moment + timedelta(seconds=ttl)),
                ),
            )
            row = tx.execute(
                "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
        return {"ok": True, "approval": _row_to_dict(row)}

    # ---------- 批准 ----------

    def approve(self, approval_id, *, actor: dict, now=None) -> dict:
        """人类批准。返回 {ok, code, approval, reason}。

        code：not_found／actor_not_human／self_approval／already_decided／
        expired／action_hash_mismatch／granted。
        """
        moment = _resolve_now(now)
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
            if row is None:
                return {
                    "ok": False,
                    "code": "not_found",
                    "approval": None,
                    "reason": "审批不存在：%s" % approval_id,
                }
            approval = _row_to_dict(row)
            command = self._load_command(tx, approval["command_id"])

            if not _is_human(actor):
                self._deny_command(
                    tx,
                    command,
                    reason="actor_not_human",
                    actor=actor,
                    extra={"actor_type": _actor_type(actor)},
                )
                return {
                    "ok": False,
                    "code": "actor_not_human",
                    "approval": approval,
                    "reason": "只有人类可以批准命令",
                }

            requester = command.get("requester") or {}
            if (
                requester.get("type") == "human"
                and requester.get("id") == actor.get("id")
            ):
                self._deny_command(
                    tx,
                    command,
                    reason="self_approval",
                    actor=actor,
                    extra={"actor_type": _actor_type(actor)},
                )
                return {
                    "ok": False,
                    "code": "self_approval",
                    "approval": approval,
                    "reason": "批准人与命令请求人相同，不许自批",
                }

            if approval["state"] != "pending":
                code = "expired" if approval["state"] == "expired" else "already_decided"
                return {
                    "ok": False,
                    "code": code,
                    "approval": approval,
                    "reason": "审批已是 %s 状态" % approval["state"],
                }

            if moment > _parse_iso(approval["expires_at"]):
                self._expire(tx, approval, command)
                return {
                    "ok": False,
                    "code": "expired",
                    "approval": self._load_approval(tx, approval_id),
                    "reason": "审批已过期",
                }

            if (
                command["action_hash"] != approval["action_hash"]
                or command["expected_revision"] != approval["expected_revision"]
            ):
                # 命令体变了：批准不再绑定，但审批不许被消耗（保持 pending）。
                self._deny_command(
                    tx,
                    command,
                    reason="action_hash_mismatch",
                    actor=actor,
                    extra={"actor_type": _actor_type(actor)},
                )
                return {
                    "ok": False,
                    "code": "action_hash_mismatch",
                    "approval": approval,
                    "reason": "命令已变，批准不再绑定原动作",
                }

            if command["state"] != "proposed":
                # 命令已经不在 proposed（被取消、被拒、被执行过）：不能再批准。
                return {
                    "ok": False,
                    "code": "already_decided",
                    "approval": approval,
                    "reason": "命令已是 %s 状态，不能再批准" % command["state"],
                }

            approver = _safe_approver(actor)
            tx.execute(
                """
                UPDATE approvals
                SET state = 'granted', approver = ?, denied_reason = NULL
                WHERE approval_id = ?
                """,
                (_dumps(approver), approval_id),
            )
            # 事件顺序：先 approval.granted，再 command.approved。
            tx.append(
                "approval.granted",
                run_id=command.get("run_id"),
                actor=approver,
                payload={
                    "command_id": command["command_id"],
                    "approval_id": approval_id,
                    "action_hash": approval["action_hash"],
                    "expected_revision": approval["expected_revision"],
                    "approver": approver,
                    "reason": None,
                },
            )
            self._transition_command(
                tx, command, "approved", reason="approval_granted", actor=actor
            )
            return {
                "ok": True,
                "code": "granted",
                "approval": self._load_approval(tx, approval_id),
                "reason": None,
            }

    # ---------- 拒绝 ----------

    def reject(self, approval_id, *, actor: dict, now=None) -> dict:
        """人类拒绝。返回 {ok, code, approval, reason}。"""
        moment = _resolve_now(now)
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
            if row is None:
                return {
                    "ok": False,
                    "code": "not_found",
                    "approval": None,
                    "reason": "审批不存在：%s" % approval_id,
                }
            approval = _row_to_dict(row)
            command = self._load_command(tx, approval["command_id"])

            if not _is_human(actor):
                self._deny_command(
                    tx,
                    command,
                    reason="actor_not_human",
                    actor=actor,
                    extra={"actor_type": _actor_type(actor)},
                )
                return {
                    "ok": False,
                    "code": "actor_not_human",
                    "approval": approval,
                    "reason": "只有人类可以拒绝命令",
                }

            if approval["state"] != "pending":
                code = "expired" if approval["state"] == "expired" else "already_decided"
                return {
                    "ok": False,
                    "code": code,
                    "approval": approval,
                    "reason": "审批已是 %s 状态" % approval["state"],
                }

            if moment > _parse_iso(approval["expires_at"]):
                self._expire(tx, approval, command)
                return {
                    "ok": False,
                    "code": "expired",
                    "approval": self._load_approval(tx, approval_id),
                    "reason": "审批已过期",
                }

            if command["state"] != "proposed":
                # 命令已经不在 proposed：不能再拒绝。
                return {
                    "ok": False,
                    "code": "already_decided",
                    "approval": approval,
                    "reason": "命令已是 %s 状态，不能再拒绝" % command["state"],
                }

            approver = _safe_approver(actor)
            tx.execute(
                """
                UPDATE approvals
                SET state = 'denied', approver = ?, denied_reason = ?
                WHERE approval_id = ?
                """,
                (_dumps(approver), "rejected", approval_id),
            )
            # 事件顺序：先 approval.denied，再 command.denied。
            tx.append(
                "approval.denied",
                run_id=command.get("run_id"),
                actor=approver,
                payload={
                    "command_id": command["command_id"],
                    "approval_id": approval_id,
                    "action_hash": approval["action_hash"],
                    "expected_revision": approval["expected_revision"],
                    "approver": approver,
                    "reason": "rejected",
                },
            )
            self._transition_command(
                tx, command, "rejected", reason="approval_rejected", actor=actor
            )
            return {
                "ok": True,
                "code": "rejected",
                "approval": self._load_approval(tx, approval_id),
                "reason": "rejected",
            }

    # ---------- 检查 ----------

    def check(self, command: dict, *, now=None) -> dict:
        """检查这条命令现在能不能凭审批执行。**不改状态、不落事件**。

        返回 {"ok": True, "approval": 行} 或 {"ok": False, "reason": 原因}。
        reason 取值：no_approval／approval_not_granted／approval_expired／
        approval_already_used／action_hash_mismatch／approver_not_human／
        command_mismatch。
        """
        moment = _resolve_now(now)
        if not isinstance(command, dict):
            return {"ok": False, "reason": "no_approval"}
        command_id = command.get("command_id")
        if not isinstance(command_id, str) or not command_id:
            return {"ok": False, "reason": "no_approval"}

        with self._events.transaction() as tx:
            rows = tx.execute(
                """
                SELECT * FROM approvals
                WHERE command_id = ?
                ORDER BY created_at ASC, approval_id ASC
                """,
                (command_id,),
            ).fetchall()
            others = tx.execute(
                """
                SELECT * FROM approvals
                WHERE command_id <> ?
                ORDER BY created_at ASC, approval_id ASC
                """,
                (command_id,),
            ).fetchall()

        mine = [_row_to_dict(row) for row in rows]
        # pending 行还不是审批；只有已决策的行才拿来判。
        decided = [item for item in mine if item["state"] != "pending"]
        if not decided:
            if mine:
                # 这条命令只有还没决策的 pending 行：等于没有审批。
                return {"ok": False, "reason": "no_approval"}
            # 这条命令一条审批都没有，但别的命令有绑着同一个动作的审批
            # → 拿的是别人的审批。
            for row in others:
                other = _row_to_dict(row)
                if other["state"] == "pending":
                    continue
                if (
                    other["action_hash"] == command.get("action_hash")
                    and other["expected_revision"] == command.get("expected_revision")
                ):
                    return {"ok": False, "reason": "command_mismatch"}
            return {"ok": False, "reason": "no_approval"}

        approval = _pick(decided)

        command_action = command.get("action_hash")
        command_revision = command.get("expected_revision")
        if not isinstance(command_action, str) or not isinstance(command_revision, str):
            # 这不是命令记录（命令记录一定带 action_hash 与 expected_revision），
            # 没法确认是同一个命令。
            return {"ok": False, "reason": "command_mismatch"}
        if (
            approval["action_hash"] != command_action
            or approval["expected_revision"] != command_revision
        ):
            return {"ok": False, "reason": "action_hash_mismatch"}

        if approval["state"] == "used" or approval["used_at"]:
            return {"ok": False, "reason": "approval_already_used"}
        if approval["state"] == "expired":
            return {"ok": False, "reason": "approval_expired"}
        if moment > _parse_iso(approval["expires_at"]):
            return {"ok": False, "reason": "approval_expired"}
        if approval["state"] != "granted":
            return {"ok": False, "reason": "approval_not_granted"}
        approver = approval["approver"] or {}
        if not isinstance(approver, dict) or approver.get("type") != "human":
            return {"ok": False, "reason": "approver_not_human"}
        return {"ok": True, "approval": approval}

    # ---------- 一次性 ----------

    def mark_used(self, approval_id, *, now=None) -> dict:
        """把 granted 的审批置为 used（一次性）。

        只有 granted 且未过期的行能置 used；否则抛 PlatformError。
        **不落事件**（封闭清单里没有"审批被用掉"的事件类型）。
        """
        moment = _resolve_now(now)
        with self._events.transaction() as tx:
            row = tx.execute(
                "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
            if row is None:
                raise _fail("审批不存在：%s" % approval_id, approval_id=approval_id)
            approval = _row_to_dict(row)
            if approval["state"] != "granted":
                raise _fail(
                    "只有 granted 的审批可以置为已用：%s" % approval_id,
                    approval_id=approval_id,
                    state=approval["state"],
                )
            if moment > _parse_iso(approval["expires_at"]):
                raise _fail(
                    "审批已过期：%s" % approval_id,
                    approval_id=approval_id,
                    expires_at=approval["expires_at"],
                )
            tx.execute(
                "UPDATE approvals SET state = 'used', used_at = ? WHERE approval_id = ?",
                (_now_iso(moment), approval_id),
            )
            row = tx.execute(
                "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
        return _row_to_dict(row)

    # ---------- 过期 ----------

    def expire_due(self, *, now=None) -> list:
        """把所有到期（pending 或 granted 且 expires_at < now）的审批置 expired。

        对应命令还没进终态的，命令一并置 expired；同事务落 command.expired。
        返回被过期的 approval_id 列表。
        """
        moment = _resolve_now(now)
        expired = []
        with self._events.transaction() as tx:
            rows = tx.execute(
                """
                SELECT * FROM approvals
                WHERE state IN ('pending', 'granted')
                ORDER BY created_at ASC, approval_id ASC
                """
            ).fetchall()
            for row in rows:
                approval = _row_to_dict(row)
                if moment <= _parse_iso(approval["expires_at"]):
                    continue
                cmd_row = tx.execute(
                    "SELECT * FROM commands WHERE command_id = ?",
                    (approval["command_id"],),
                ).fetchone()
                tx.execute(
                    """
                    UPDATE approvals
                    SET state = 'expired', denied_reason = ?
                    WHERE approval_id = ?
                    """,
                    ("expired", approval["approval_id"]),
                )
                if cmd_row is not None:
                    command = CommandStore._row_to_dict(cmd_row)
                    if command["state"] not in TERMINAL_STATES:
                        self._transition_command(
                            tx,
                            command,
                            "expired",
                            reason="approval_expired",
                            actor=None,
                        )
                expired.append(approval["approval_id"])
        return expired

    # ---------- 内部工具 ----------

    def _load_command(self, tx, command_id) -> dict:
        """读命令投影。命令不存在抛 PlatformError（数据不一致）。"""
        row = tx.execute(
            "SELECT * FROM commands WHERE command_id = ?", (command_id,)
        ).fetchone()
        if row is None:
            raise _fail(
                "审批对应的命令不存在：%s" % command_id, command_id=command_id
            )
        return CommandStore._row_to_dict(row)

    def _load_approval(self, tx, approval_id) -> dict | None:
        row = tx.execute(
            "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
        ).fetchone()
        if row is None:
            return None
        return _row_to_dict(row)

    def _deny_command(self, tx, command, *, reason, actor, extra=None) -> None:
        """落一条 command.denied，但**不改命令状态**。

        to_state 是命令当前的状态（例如仍是 proposed）——查看器靠它判断命令
        停在哪儿，不许写成 denied。
        """
        payload = {
            "command_id": command["command_id"],
            "to_state": command["state"],
            "from": command["state"],
            "reason": reason,
        }
        if extra:
            payload.update(extra)
        tx.append(
            "command.denied",
            run_id=command.get("run_id"),
            actor=_event_actor(actor),
            payload=payload,
        )

    def _transition_command(self, tx, command, to_state, *, reason, actor) -> dict:
        """命令换状态：同事务里更新投影并追加对应事件。

        迁移合法性照 control.commands.COMMAND_TRANSITIONS；事件类型照
        EVENT_BY_STATE。payload 一定带 command_id 与 to_state。
        """
        from_state = command["state"]
        allowed = COMMAND_TRANSITIONS.get(from_state, set())
        if to_state not in allowed:
            raise _fail(
                "非法命令迁移：%s -> %s" % (from_state, to_state),
                command_id=command["command_id"],
                **{"from": from_state, "to": to_state},
            )
        payload = {
            "command_id": command["command_id"],
            "to_state": to_state,
            "from": from_state,
        }
        if reason is not None:
            payload["reason"] = reason
        tx.execute(
            """
            UPDATE commands
            SET state = ?, reason = ?, updated_at = ?
            WHERE command_id = ?
            """,
            (to_state, reason, _now_iso(datetime.now().astimezone()), command["command_id"]),
        )
        tx.append(
            EVENT_BY_STATE[to_state],
            run_id=command.get("run_id"),
            actor=_event_actor(actor),
            payload=payload,
        )
        return payload

    def _expire(self, tx, approval, command) -> None:
        """审批与命令一起置 expired（同事务，落 command.expired）。"""
        tx.execute(
            """
            UPDATE approvals
            SET state = 'expired', denied_reason = ?
            WHERE approval_id = ?
            """,
            ("expired", approval["approval_id"]),
        )
        if command["state"] in TERMINAL_STATES:
            return
        self._transition_command(
            tx, command, "expired", reason="approval_expired", actor=None
        )


def _check_ttl(ttl_seconds) -> int:
    """ttl_seconds 必须是 1..86400 的整数。"""
    if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, int):
        raise _fail(
            "ttl_seconds 必须是 %d..%d 的整数" % (MIN_TTL_SECONDS, MAX_TTL_SECONDS),
            ttl_seconds=ttl_seconds,
        )
    if ttl_seconds < MIN_TTL_SECONDS or ttl_seconds > MAX_TTL_SECONDS:
        raise _fail(
            "ttl_seconds 必须是 %d..%d 的整数" % (MIN_TTL_SECONDS, MAX_TTL_SECONDS),
            ttl_seconds=ttl_seconds,
        )
    return ttl_seconds


def _pick(rows):
    """多条已决策的审批里挑一条：能授权的（granted/used）优先。"""
    order = {"granted": 0, "used": 0, "denied": 1, "expired": 2}
    return sorted(rows, key=lambda item: order.get(item["state"], 3))[0]
