#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe outbox（契约第 8 节）。

三条硬规则：

1. **与事件同库同事务**：写表走 `events.transaction()` 的 `tx.execute`，
   落事件走 `tx.append`，不另开连接。表与事件在同一个 SQLite 事务里提交。
2. **幂等线索**：Model Cafe 服务端没有幂等键。贡献内容里必须带
   `content.platform_op = {op_id, run_id, stage_id, attempt_id}`，
   read-back（POST /api/tasks/get）就靠它找。
3. **超时不等于未提交**：发送超时或连接错误后先 read-back；查到就 ack；
   查不到且 read-back 成功才重发一次；read-back 也失败就 sync_unknown，绝不重发。

4. **读回形状要解包**：真实服务端把贡献与产物列表放在
   `response["task"]` 里（server.py 的 _task_full），旧 stub 放在响应顶层；
   两种都认。
5. **回执认整数**：真实服务端的 contribution_id 与 artifact.id 都是整数，
   统一转成字符串存进 receipt。
6. **产物按内容特征读回**：服务端不保存 platform_op，产物条目也没有 content，
   所以按 (name, sha256, size) 三项全等匹配。
7. **列表缺失 ≠ 查不到**：读回响应里没有那个列表时，无法证明这条没提交，
   一律 sync_unknown，绝不重发（防重复提交的最后一道闸）。

**连续超时重发的总上限**（T5 接线时补）：同一条操作累计超时发送达到
`max_timeout_attempts`（默认 3）次后，读回仍查不到就转 `sync_unknown` 并落
`outbox.sync_unknown` 事件，不再停在 `pending` 等下一次 flush。超时次数记在
内存里（`_timeout_counts`），不新增表列——契约 8.1 节的表结构不动。

只用标准库，零依赖。
"""

from __future__ import annotations

import copy
import json
import time
from datetime import datetime

from core import ids

from .transport import HttpTransport, TransportError, TransportTimeout

# 契约 8.1 节的建表语句，表名 outbox。
TABLE_SQL = """
CREATE TABLE IF NOT EXISTS outbox (
    op_id        TEXT PRIMARY KEY,
    run_id       TEXT,
    stage_id     TEXT,
    attempt_id   TEXT,
    kind         TEXT NOT NULL,      -- contribute | advance | artifact
    payload      TEXT NOT NULL,
    state        TEXT NOT NULL,      -- pending | sent | ack | sync_unknown | failed
    attempts     INTEGER NOT NULL DEFAULT 0,
    receipt      TEXT,
    last_error   TEXT,
    created_at   TEXT NOT NULL,
    updated_at   TEXT
)
"""

# outbox 的 kind 到 Model Cafe 端点的映射。
# 注意区分：outbox 的 kind 是「操作类型」，请求体里的 kind 是「贡献类型」
#（proposal / decision / ... 之类），两者不是一回事，不要互相覆盖。
ENDPOINTS = {
    "contribute": "/api/tasks/contribute",
    "advance": "/api/tasks/advance",
    "artifact": "/api/tasks/artifact",
}

READBACK_PATH = "/api/tasks/get"

PENDING_STATES = ("pending", "sent")

_UNSET = object()


def _now_iso() -> str:
    """ISO 8601 带时区，毫秒精度（与 core.events 同一口径）。"""
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _new_op_id() -> str:
    """生成 outbox 的 op_id。

    任务书要求用 `core.ids.new_id("op")`，但 core/ids.py 的 PREFIXES 目前
    没有 "op"，而 core/ids.py 不在本任务可改动的文件里。所以先按契约调用
    new_id("op")；不认识 "op" 时退回用同一个生成器造 "op_" 前缀，
    格式与其它 ID 一致（op_ + 26 位 Crockford base32）。

    TODO: core/ids.py 的所有者把 "op" 补进 PREFIXES 后，这里可以简化成
    直接 new_id("op")。
    """
    try:
        return ids.new_id("op")
    except KeyError:
        return "op_" + ids.new_id("event").split("_", 1)[1]


def _receipt_value(value):
    """回执值：字符串与整数都认，统一转成字符串（布尔不算）。"""
    if isinstance(value, bool):
        return None
    if isinstance(value, str):
        return value if value else None
    if isinstance(value, int):
        return str(value)
    return None


def _extract_receipt(response) -> str | None:
    """从服务端响应里找贡献 id。

    真实服务端回的是**整数**（contribution_id、artifact.id），旧 stub 回的是字符串；
    两种都认，统一转成字符串存进 receipt。

    响应形状没有在 protocol.md 里写死，所以按几种常见形状找：顶层
    id / contribution_id，或 contribution / result / data / receipt / artifact 里的 id。
    找不到返回 None——这不算失败，标记成未确认（sent），下一轮 flush 先 read-back。
    """
    if not isinstance(response, dict):
        return None
    for key in ("contribution_id", "contrib_id", "id"):
        value = _receipt_value(response.get(key))
        if value:
            return value
    for key in ("contribution", "result", "data", "receipt", "artifact"):
        sub = response.get(key)
        if isinstance(sub, dict):
            for sub_key in ("id", "contribution_id", "contrib_id"):
                value = _receipt_value(sub.get(sub_key))
                if value:
                    return value
    return None


def _receipt_from(entry):
    """从一条服务端记录里取它的 id（整数或字符串都行，统一成字符串）。"""
    if not isinstance(entry, dict):
        return None
    for key in ("id", "contribution_id", "contrib_id"):
        value = _receipt_value(entry.get(key))
        if value:
            return value
    return None


def _op_id_of(contribution) -> str | None:
    """从一条贡献里取 content.platform_op.op_id。

    content 可能是对象，也可能是服务端存下来的 JSON 字符串，两种都认。
    """
    if not isinstance(contribution, dict):
        return None
    content = contribution.get("content")
    if isinstance(content, str):
        try:
            content = json.loads(content)
        except ValueError:
            content = None
    if isinstance(content, dict):
        clue = content.get("platform_op")
        if isinstance(clue, dict):
            op_id = clue.get("op_id")
            if isinstance(op_id, str) and op_id:
                return op_id
    clue = contribution.get("platform_op")
    if isinstance(clue, dict):
        op_id = clue.get("op_id")
        if isinstance(op_id, str) and op_id:
            return op_id
    return None


def _task_lists(response):
    """从读回响应里取贡献列表与产物列表。

    真实服务端把列表放在 response["task"] 里（server.py 的 _task_full：
    task.contributions 与 task.artifacts）；旧 stub 放在响应顶层。两种都认。

    返回 (contributions, artifacts)；取不到就是 None。

    **列表缺失不等于查不到**：列表缺失时无法证明这条操作没提交，
    只能 sync_unknown，绝不重发（防止重复提交的最后一道闸）。
    """
    contributions = None
    artifacts = None
    if not isinstance(response, dict):
        return None, None

    task = response.get("task")
    if isinstance(task, dict):
        value = task.get("contributions")
        if isinstance(value, list):
            contributions = value
        value = task.get("artifacts")
        if isinstance(value, list):
            artifacts = value

    if contributions is None:
        value = response.get("contributions")
        if isinstance(value, list):
            contributions = value
    if artifacts is None:
        value = response.get("artifacts")
        if isinstance(value, list):
            artifacts = value
    return contributions, artifacts


def _contributions_listed(response) -> bool:
    """读回响应里有没有带贡献列表。"""
    contributions, _artifacts = _task_lists(response)
    return isinstance(contributions, list)


def _find_contribution(response, op_id):
    """在 read-back 的响应里找 op_id 对应的那条贡献。找不到返回 None。"""
    contributions, _artifacts = _task_lists(response)
    if not isinstance(contributions, list):
        return None
    for item in contributions:
        if _op_id_of(item) == op_id:
            return item
    return None


def _find_artifact(response, body):
    """按 (name, sha256, size) 三项全等在产物列表里找这条操作。

    服务端不保存请求体里的多余字段（platform_op 会被丢掉），产物条目里也没有
    content，所以只能按这三项内容特征匹配（都取自该 op 的请求体）。

    返回 (found, listed)：found 是匹配到的那条（没有则 None）；
    listed 表示产物列表本身在不在（不在就不能证明缺席）。
    """
    _contributions, artifacts = _task_lists(response)
    if not isinstance(artifacts, list):
        return None, False
    name = str(body.get("name") or "")
    sha256 = str(body.get("sha256") or "")
    size = body.get("size")
    for item in artifacts:
        if not isinstance(item, dict):
            continue
        if str(item.get("name") or "") != name:
            continue
        if str(item.get("sha256") or "") != sha256:
            continue
        if str(item.get("size")) != str(size):
            continue
        return item, True
    return None, True


class Outbox:
    """Model Cafe 写请求的本地 outbox。

    events：core.events.EventStore，表与事件同库同事务。
    base_url / token：Model Cafe 服务地址与成员 token。
    transport：可注入的传输对象，默认 HttpTransport；注入时由它负责带 token。
    """

    def __init__(
        self,
        events,
        *,
        base_url,
        token,
        transport=None,
        backoff_base=0.5,
        max_rate_limit_attempts=3,
        max_timeout_attempts=3,
        sleeper=None,
    ):
        self.events = events
        self.base_url = base_url
        self._token = token
        self.transport = (
            transport if transport is not None else HttpTransport(base_url, token)
        )
        self.backoff_base = float(backoff_base)
        self.max_rate_limit_attempts = int(max_rate_limit_attempts)
        # 连续超时重发的总上限：超过就转 sync_unknown（不再停在 pending）。
        self.max_timeout_attempts = int(max_timeout_attempts)
        # op_id -> 累计超时发送次数。只在内存里，不动契约 8.1 节的表结构。
        self._timeout_counts = {}
        self._sleep = sleeper if sleeper is not None else time.sleep
        self._ensure_table()

    # ---------- 表 ----------

    def _ensure_table(self) -> None:
        """建表。走 events 的同一条连接，不另开连接。"""
        with self.events.transaction() as tx:
            tx.execute(TABLE_SQL)

    def get(self, op_id):
        """读一行 outbox，返回 dict；没有就返回 None。"""
        with self.events.transaction() as tx:
            cursor = tx.execute("SELECT * FROM outbox WHERE op_id = ?", (op_id,))
            row = cursor.fetchone()
        return dict(row) if row is not None else None

    def list_ops(self, state=None):
        """列出 outbox 行，可按 state 过滤。"""
        sql = "SELECT * FROM outbox"
        params = ()
        if state is not None:
            sql += " WHERE state = ?"
            params = (state,)
        sql += " ORDER BY created_at ASC, rowid ASC"
        with self.events.transaction() as tx:
            cursor = tx.execute(sql, params)
            rows = cursor.fetchall()
        return [dict(row) for row in rows]

    # ---------- 入队 ----------

    def enqueue(self, kind, payload, *, run_id, stage_id=None, attempt_id=None) -> str:
        """记一条待发送的写请求，返回 op_id。

        payload 是请求体（不含 token）。幂等线索会被注入：
        - kind == "contribute"：写进 payload["content"]["platform_op"]；
          content 必须是对象，缺了就建一个空的。
        - kind == "advance"/"artifact"：content 是对象时同样注入，
          否则放到 payload["platform_op"]（服务端会忽略多余字段）。

        写表与落 outbox.enqueued 事件在同一个事务里。
        """
        if kind not in ENDPOINTS:
            raise ValueError("未知的 outbox kind：%r" % (kind,))
        if not isinstance(payload, dict):
            raise TypeError("payload 必须是 dict")

        op_id = _new_op_id()
        clue = {
            "op_id": op_id,
            "run_id": run_id,
            "stage_id": stage_id,
            "attempt_id": attempt_id,
        }
        body = copy.deepcopy(payload)
        content = body.get("content")
        if kind == "contribute":
            if content is None:
                content = {}
            if not isinstance(content, dict):
                raise ValueError(
                    "contribute 的 content 必须是对象，幂等线索要放在 content.platform_op"
                )
            content["platform_op"] = clue
            body["content"] = content
        elif isinstance(content, dict):
            content["platform_op"] = clue
        else:
            body["platform_op"] = clue

        now = _now_iso()
        with self.events.transaction() as tx:
            tx.execute(
                """
                INSERT INTO outbox
                    (op_id, run_id, stage_id, attempt_id, kind, payload, state,
                     attempts, receipt, last_error, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    op_id,
                    run_id,
                    stage_id,
                    attempt_id,
                    kind,
                    json.dumps(body, ensure_ascii=False),
                    "pending",
                    0,
                    None,
                    None,
                    now,
                    now,
                ),
            )
            tx.append(
                "outbox.enqueued",
                run_id=run_id,
                stage_id=stage_id,
                attempt_id=attempt_id,
                payload={"op_id": op_id, "kind": kind, "state": "pending"},
            )
        return op_id

    # ---------- 发送 ----------

    def flush(self, limit=50) -> dict:
        """处理 pending 与 sent 未确认的条目。

        返回统计：processed、ack、failed、sync_unknown、sent、pending、errors。
        """
        limit = max(0, int(limit))
        rows = self._load_pending(limit)
        summary = {
            "processed": 0,
            "ack": 0,
            "failed": 0,
            "sync_unknown": 0,
            "sent": 0,
            "pending": 0,
            "errors": [],
        }
        for row in rows:
            op_id = row["op_id"]
            try:
                outcome = self._process(row)
            except Exception as exc:  # 内部错误也要留痕，不许卡住不动
                summary["errors"].append(
                    {"op_id": op_id, "error": "%s: %s" % (type(exc).__name__, exc)}
                )
                outcome = "failed"
            summary["processed"] += 1
            summary[outcome] = summary.get(outcome, 0) + 1
        return summary

    def _load_pending(self, limit):
        with self.events.transaction() as tx:
            cursor = tx.execute(
                """
                SELECT * FROM outbox
                WHERE state IN ('pending', 'sent')
                ORDER BY created_at ASC, rowid ASC
                LIMIT ?
                """,
                (limit,),
            )
            rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def _process(self, row):
        """处理一行：发送 →（不确定时）read-back → 必要时重发一次。

        连续超时重发的总上限是 max_timeout_attempts（默认 3）：同一条操作
        累计超时发送达到上限后，读回仍查不到就转 sync_unknown，不再停在
        pending 等下一次 flush（每次重发前都先 read-back，不会重复提交）。
        """
        op_id = row["op_id"]

        # 上一轮发出去了但没拿到回执：先 read-back，避免重复提交。
        if row["state"] == "sent":
            state = self.reconcile(op_id)
            if state in ("ack", "sync_unknown"):
                return state

        outcome = self._send(row)
        if outcome["kind"] in ("ack", "failed", "sent"):
            return outcome["kind"]

        # 不确定：超时、连接错误、5xx。先 read-back。
        timeouts = self._count_timeout(op_id, outcome)
        state = self.reconcile(op_id)
        if state in ("ack", "sync_unknown"):
            return state

        # 连续超时重发用尽：转 sync_unknown，不留 pending 干等。
        if timeouts >= self.max_timeout_attempts:
            self._apply(
                op_id,
                state="sync_unknown",
                error="连续超时重发次数用尽（上限 %d 次）" % self.max_timeout_attempts,
                event_type="outbox.sync_unknown",
                event_payload={
                    "op_id": op_id,
                    "kind": row["kind"],
                    "reason": "timeout_retries_exhausted",
                    "timeout_attempts": timeouts,
                    "limit": self.max_timeout_attempts,
                },
                meta=row,
            )
            return "sync_unknown"

        # read-back 成功但没查到这条 → 说明上一次没提交上去，可以重发一次。
        outcome = self._send(row)
        if outcome["kind"] in ("ack", "failed", "sent"):
            return outcome["kind"]

        # 重发后仍不确定：再 read-back 一次。
        timeouts = self._count_timeout(op_id, outcome)
        state = self.reconcile(op_id)
        if state in ("ack", "sync_unknown"):
            return state

        # read-back 成功且查不到 → 确实没提交，留 pending 下一轮再试
        # （除非超时次数已达上限，那上面已经转 sync_unknown 了）。
        self._apply(
            op_id,
            state="pending",
            error="重发后仍无回执；read-back 成功且未查到，留待下一轮 flush",
            meta=row,
        )
        return "pending"

    def _count_timeout(self, op_id, outcome) -> int:
        """记一次超时发送，返回这条 op 累计的超时次数。"""
        if not outcome.get("timeout"):
            return self._timeout_counts.get(op_id, 0)
        count = self._timeout_counts.get(op_id, 0) + 1
        self._timeout_counts[op_id] = count
        return count

    def _send(self, row):
        """发一次。返回 {"kind": ack|failed|sent|uncertain, ...}。"""
        op_id = row["op_id"]
        kind = row["kind"]
        path = ENDPOINTS.get(kind)
        if path is None:
            self._apply(
                op_id,
                state="failed",
                error="未知的 outbox kind：%s" % kind,
                event_type="outbox.failed",
                event_payload={"op_id": op_id, "kind": kind, "error": "unknown_kind"},
                meta=row,
            )
            return {"kind": "failed", "error": "unknown_kind"}

        body = json.loads(row["payload"])
        attempts = int(row["attempts"])
        while True:
            attempts += 1
            self._apply(op_id, attempts=attempts, meta=row)
            try:
                response = self.transport.post(path, body)
            except TransportTimeout as exc:
                # 超时：不知道提交没提交，不能直接重发。
                return {"kind": "uncertain", "error": str(exc), "timeout": True}
            except TransportError as exc:
                status = exc.status
                if status == 429:
                    if attempts >= self.max_rate_limit_attempts:
                        self._apply(
                            op_id,
                            state="failed",
                            error="HTTP 429 限流：重试次数用尽",
                            event_type="outbox.failed",
                            event_payload={
                                "op_id": op_id,
                                "kind": kind,
                                "error": "rate_limited",
                                "attempts": attempts,
                            },
                            meta=row,
                        )
                        return {"kind": "failed", "error": "rate_limited"}
                    self._sleep_backoff(attempts)
                    continue
                if status is not None and 400 <= status < 500:
                    # 4xx（除 429）：服务端明确拒绝，不重试。
                    self._apply(
                        op_id,
                        state="failed",
                        error="HTTP %d" % status,
                        event_type="outbox.failed",
                        event_payload={
                            "op_id": op_id,
                            "kind": kind,
                            "error": "http_%d" % status,
                        },
                        meta=row,
                    )
                    return {"kind": "failed", "error": "http_%d" % status}
                # 5xx 或纯网络错误：同样是不确定，先 read-back。
                return {"kind": "uncertain", "error": str(exc), "timeout": False}

            self._apply(
                op_id,
                event_type="outbox.sent",
                event_payload={"op_id": op_id, "kind": kind},
                meta=row,
            )
            receipt = _extract_receipt(response)
            if receipt:
                self._apply(
                    op_id,
                    state="ack",
                    receipt=receipt,
                    error=None,
                    event_type="outbox.ack",
                    event_payload={"op_id": op_id, "kind": kind, "receipt": receipt},
                    meta=row,
                )
                return {"kind": "ack", "receipt": receipt}
            # 响应回来了但拿不到贡献 id：算未确认，下一轮 flush 先 read-back。
            self._apply(
                op_id,
                state="sent",
                error="响应里没有可用的贡献 id",
                meta=row,
            )
            return {"kind": "sent"}

    def _sleep_backoff(self, attempts):
        """429 的退避：base * 2^(attempts-1)。"""
        delay = self.backoff_base * (2 ** max(0, attempts - 1))
        if delay > 0:
            self._sleep(delay)

    # ---------- read-back ----------

    def reconcile(self, op_id) -> str:
        """read-back 核对一条操作。

        返回：ack（查到并已标记）、pending（read-back 成功且**确实没有**这条）、
        sync_unknown（read-back 失败，或读回响应里没有那个列表、无法证明缺席）、
        missing（没有这条操作）。

        贡献按 content.platform_op.op_id 匹配；产物按 (name, sha256, size)
        三项内容特征匹配（服务端不保存 platform_op，产物条目也没有 content）。
        """
        row = self.get(op_id)
        if row is None:
            return "missing"

        body = json.loads(row["payload"])
        task_id = body.get("task_id")
        if not task_id:
            # 没有 task_id 就没法 read-back，只能进 sync_unknown。
            self._apply(
                op_id,
                state="sync_unknown",
                error="payload 里没有 task_id，无法 read-back",
                event_type="outbox.sync_unknown",
                event_payload={
                    "op_id": op_id,
                    "kind": row["kind"],
                    "reason": "no_task_id",
                },
                meta=row,
            )
            return "sync_unknown"

        try:
            response = self.transport.post(READBACK_PATH, {"task_id": task_id})
        except (TransportTimeout, TransportError) as exc:
            self._apply(
                op_id,
                state="sync_unknown",
                error="read-back 失败：%s" % type(exc).__name__,
                event_type="outbox.sync_unknown",
                event_payload={
                    "op_id": op_id,
                    "kind": row["kind"],
                    "reason": "readback_failed",
                },
                meta=row,
            )
            return "sync_unknown"

        if row["kind"] == "artifact":
            found, listed = _find_artifact(response, body)
            list_name = "artifacts"
        else:
            found = _find_contribution(response, op_id)
            listed = _contributions_listed(response)
            list_name = "contributions"

        if found is None and not listed:
            # 列表缺失：证明不了这条没提交 → sync_unknown，绝不重发。
            # 这是防重复提交的最后一道闸：宁可挂起，也不盲目重发。
            self._apply(
                op_id,
                state="sync_unknown",
                error="读回响应里没有 %s 列表，无法证明这条没提交" % list_name,
                event_type="outbox.sync_unknown",
                event_payload={
                    "op_id": op_id,
                    "kind": row["kind"],
                    "reason": "readback_list_missing",
                },
                meta=row,
            )
            return "sync_unknown"

        if found is None:
            # 列表在、确实没有这条 → 允许重发一次。
            return "pending"

        receipt = _receipt_from(found) or op_id
        self._apply(
            op_id,
            state="ack",
            receipt=receipt,
            error=None,
            event_type="outbox.ack",
            event_payload={
                "op_id": op_id,
                "kind": row["kind"],
                "receipt": receipt,
                "via": "readback",
            },
            meta=row,
        )
        return "ack"

    # ---------- 写入 ----------

    def _apply(
        self,
        op_id,
        *,
        state=_UNSET,
        attempts=_UNSET,
        receipt=_UNSET,
        error=_UNSET,
        event_type=None,
        event_payload=None,
        meta=None,
    ):
        """改一行 outbox；带 event_type 时同事务落一条事件。"""
        sets = []
        params = []
        if state is not _UNSET:
            sets.append("state = ?")
            params.append(state)
        if attempts is not _UNSET:
            sets.append("attempts = ?")
            params.append(int(attempts))
        if receipt is not _UNSET:
            sets.append("receipt = ?")
            params.append(receipt)
        if error is not _UNSET:
            sets.append("last_error = ?")
            params.append(error)
        sets.append("updated_at = ?")
        params.append(_now_iso())
        params.append(op_id)
        sql = "UPDATE outbox SET %s WHERE op_id = ?" % ", ".join(sets)

        if state is not _UNSET and state in ("ack", "failed"):
            # 这一条已经有结论了：超时计数清零。
            self._timeout_counts.pop(op_id, None)

        with self.events.transaction() as tx:
            tx.execute(sql, tuple(params))
            if event_type:
                info = meta or {}
                tx.append(
                    event_type,
                    run_id=info.get("run_id"),
                    stage_id=info.get("stage_id"),
                    attempt_id=info.get("attempt_id"),
                    payload=event_payload or {},
                )
