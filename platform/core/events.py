#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""事件中心：平台的事实源（契约第 3 节）。

- 全局单调 seq：SQLite 自增主键，跨阶段、跨 Agent、跨运行共用一套。
- 事实源：data_dir/platform.db（sqlite3，WAL，synchronous=FULL）。
- 镜像：data_dir/runs/<run_id>/events.jsonl；run_id 为空写到 runs/_platform/。
- 先持久化再对外可见：事务提交之后才追加镜像并 fsync。
- 限大小：单条事件序列化超过 MAX_EVENT_BYTES 时替换 payload 为截断标记。
- 脱敏：写盘前按契约 3.4 递归脱敏。

只用标准库，零依赖。
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import sqlite3
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path

from .ids import new_id

SCHEMA_VERSION = 1
MAX_EVENT_BYTES = 32768
EVENT_FIELDS = (
    "event_id",
    "seq",
    "ts",
    "type",
    "run_id",
    "stage_id",
    "attempt_id",
    "agent_id",
    "actor",
    "payload",
    "schema",
)

# run_id 为空时镜像落在 runs/_platform/ 下。
PLATFORM_RUN_ID = "_platform"

DEFAULT_ACTOR = {"type": "platform", "id": "cafe"}

#: 事件防篡改哈希链的起始值。
GENESIS_HASH = "sha256:" + "0" * 64

#: 离线/外部链头锚点默认文件名（位于 data_dir 下）。
EVENT_CHAIN_ANCHOR_NAME = "event_chain_anchor.json"


def _event_content_hash(*, seq, event_id, ts, type, run_id, stage_id,
                        attempt_id, agent_id, actor_text, payload_text, schema):
    """单条事件的规范化内容哈希（覆盖除链字段外的全部事实字段）。"""
    body = {
        "seq": int(seq),
        "event_id": event_id,
        "ts": ts,
        "type": type,
        "run_id": run_id,
        "stage_id": stage_id,
        "attempt_id": attempt_id,
        "agent_id": agent_id,
        "actor": actor_text,
        "payload": payload_text,
        "schema": int(schema),
    }
    raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()

# 3.4 脱敏：键名切词后整词命中才替换整值。
SENSITIVE_WORDS = frozenset(
    {
        "key",
        "token",
        "secret",
        "password",
        "credential",
        "authorization",
    }
)

# 末词属于这些集合的键名不脱敏：用量与计数不是密钥。
EXEMPT_LAST_WORDS = frozenset(
    {
        "count",
        "usage",
        "limit",
        "budget",
        "total",
        "tokens",
        "length",
        "size",
        "quota",
        "rate",
    }
)

REDACTED = "***"

_SK_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")
_BEARER_RE = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]+=*")
_UNSAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._\-]")


@dataclass(frozen=True)
class Event:
    """一条事件。字段与顺序固定为 EVENT_FIELDS。"""

    event_id: str
    seq: int
    ts: str
    type: str
    run_id: str | None
    stage_id: str | None
    attempt_id: str | None
    agent_id: str | None
    actor: dict
    payload: dict
    schema: int

    def to_dict(self) -> dict:
        """键顺序严格等于 EVENT_FIELDS。"""
        return {
            "event_id": self.event_id,
            "seq": self.seq,
            "ts": self.ts,
            "type": self.type,
            "run_id": self.run_id,
            "stage_id": self.stage_id,
            "attempt_id": self.attempt_id,
            "agent_id": self.agent_id,
            "actor": self.actor,
            "payload": self.payload,
            "schema": self.schema,
        }


def _dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), default=str)


def _now_iso() -> str:
    """ISO 8601 带时区，毫秒精度。"""
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _split_words(key: str) -> list:
    """把键名切成词：下划线、短横线、点是分隔符，驼峰是边界。"""
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", key)
    spaced = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", spaced)
    return [part.lower() for part in re.split(r"[_\-.\s]+", spaced) if part]


def _is_sensitive_key(key) -> bool:
    """整词命中敏感词才算敏感键；末词是计数/用量类的一律不脱敏。"""
    if not isinstance(key, str):
        return False
    words = _split_words(key)
    if not words:
        return False
    if words[-1] in EXEMPT_LAST_WORDS:
        return False
    return any(word in SENSITIVE_WORDS for word in words)


def _redact_text(text: str) -> str:
    text = _SK_RE.sub(REDACTED, text)
    text = _BEARER_RE.sub("Bearer " + REDACTED, text)
    return text


def redact(value):
    """递归脱敏。

    键名整词命中敏感词的，整值换成 ***；末词是计数/用量类的键名原样保留；
    字符串里的 sk- 长串与 Bearer 之后的串换成 ***。
    返回新对象，不修改入参。
    """
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if _is_sensitive_key(key):
                out[key] = REDACTED
            else:
                out[key] = redact(item)
        return out
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, tuple):
        return tuple(redact(item) for item in value)
    if isinstance(value, str):
        return _redact_text(value)
    return value


def _truncate_payload(payload: dict) -> dict:
    """把超限 payload 换成截断标记对象。"""
    raw = _dumps(payload)
    blob = raw.encode("utf-8")
    return {
        "__truncated__": True,
        "bytes": len(blob),
        "sha256": hashlib.sha256(blob).hexdigest(),
        "head": raw[:2000],
    }


def _safe_name(name: str | None) -> str:
    """把 run_id 变成安全的单层目录名。"""
    if name is None or name == "":
        return PLATFORM_RUN_ID
    safe = _UNSAFE_NAME_RE.sub("_", str(name))
    if safe in ("", ".", ".."):
        return PLATFORM_RUN_ID
    return safe


class EventStore:
    """事件事实源。append 先落事实库，事务提交后再写 JSONL 镜像。"""

    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.runs_dir = self.data_dir / "runs"
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.data_dir / "platform.db"
        self.mirror_failures: list = []

        self._conn = sqlite3.connect(str(self.db_path), isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=FULL")
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                seq        INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id   TEXT NOT NULL,
                ts         TEXT NOT NULL,
                type       TEXT NOT NULL,
                run_id     TEXT,
                stage_id   TEXT,
                attempt_id TEXT,
                agent_id   TEXT,
                actor      TEXT NOT NULL,
                payload    TEXT NOT NULL,
                schema     INTEGER NOT NULL
            )
            """
        )
        # 具名唯一索引：既能保证 event_id 唯一，也方便校验流程模拟外部损坏。
        self._conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_events_event_id ON events(event_id)"
        )
        # 防篡改哈希链：独立表保存 (seq, event_id, prev_hash, content_hash)，
        # 不改变 EVENT_FIELDS 与 JSONL 镜像的既有契约。
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS event_chain (
                seq          INTEGER PRIMARY KEY,
                event_id     TEXT NOT NULL,
                prev_hash    TEXT NOT NULL,
                content_hash TEXT NOT NULL
            )
            """
        )
        self._backfill_event_chain()

    # ---------- 防篡改哈希链 ----------

    def _last_chain_hash(self) -> str:
        row = self._conn.execute(
            "SELECT content_hash FROM event_chain ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        return str(row["content_hash"]) if row else GENESIS_HASH

    def _backfill_event_chain(self) -> None:
        """旧库升级：首次见到无链事件时，按现有顺序补建哈希链基线。"""
        try:
            chain_count = int(self._conn.execute(
                "SELECT COUNT(*) AS n FROM event_chain"
            ).fetchone()["n"])
            event_count = int(self._conn.execute(
                "SELECT COUNT(*) AS n FROM events"
            ).fetchone()["n"])
        except sqlite3.Error:
            return
        if chain_count != 0 or event_count == 0:
            return
        prev = GENESIS_HASH
        rows = self._conn.execute(
            "SELECT seq, event_id, ts, type, run_id, stage_id, attempt_id, "
            "agent_id, actor, payload, schema FROM events ORDER BY seq ASC"
        ).fetchall()
        self._conn.execute("BEGIN IMMEDIATE")
        try:
            for row in rows:
                digest = _event_content_hash(
                    seq=row["seq"], event_id=row["event_id"], ts=row["ts"],
                    type=row["type"], run_id=row["run_id"], stage_id=row["stage_id"],
                    attempt_id=row["attempt_id"], agent_id=row["agent_id"],
                    actor_text=row["actor"], payload_text=row["payload"],
                    schema=row["schema"],
                )
                self._conn.execute(
                    "INSERT OR IGNORE INTO event_chain(seq, event_id, prev_hash, content_hash) "
                    "VALUES (?, ?, ?, ?)",
                    (int(row["seq"]), row["event_id"], prev, digest),
                )
                prev = digest
            self._conn.execute("COMMIT")
        except BaseException:
            try:
                self._conn.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise

    # ---------- 路径 ----------

    def mirror_path(self, run_id) -> Path:
        """某个 run 的镜像文件路径；run_id 为空时落在 _platform 下。"""
        return self.runs_dir / _safe_name(run_id) / "events.jsonl"

    # ---------- 写入 ----------

    def append(
        self,
        type,
        *,
        run_id=None,
        stage_id=None,
        attempt_id=None,
        agent_id=None,
        actor=None,
        payload=None,
    ) -> Event:
        """追加一条事件，返回带 seq 的 Event。

        第一个参数名就叫 type（遮蔽内建类型是故意的）。
        """
        self._conn.execute("BEGIN IMMEDIATE")
        try:
            event = self._insert_event(
                type,
                run_id=run_id,
                stage_id=stage_id,
                attempt_id=attempt_id,
                agent_id=agent_id,
                actor=actor,
                payload=payload,
            )
            self._conn.execute("COMMIT")
        except BaseException:
            try:
                self._conn.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise

        # 镜像在事实库提交之后追加；失败不回滚事实库，只标记。
        self._write_mirror(run_id, event)
        return event

    def _insert_event(
        self,
        type,
        *,
        run_id=None,
        stage_id=None,
        attempt_id=None,
        agent_id=None,
        actor=None,
        payload=None,
    ) -> Event:
        """把一条事件写进事实库：不开事务也不提交，事务边界由调用方决定。

        append 与 _Tx.append 共用这一段，保证两条路径写出的事件完全一样。
        """
        actor_obj = dict(actor) if actor is not None else dict(DEFAULT_ACTOR)
        payload_obj = payload if payload is not None else {}

        safe_actor = redact(actor_obj)
        safe_payload = redact(payload_obj)

        event_id = new_id("event")
        ts = _now_iso()
        actor_text = _dumps(safe_actor)
        payload_text = _dumps(safe_payload)

        cursor = self._conn.execute(
            """
            INSERT INTO events
                (event_id, ts, type, run_id, stage_id, attempt_id, agent_id,
                 actor, payload, schema)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event_id,
                ts,
                type,
                run_id,
                stage_id,
                attempt_id,
                agent_id,
                actor_text,
                payload_text,
                SCHEMA_VERSION,
            ),
        )
        seq = int(cursor.lastrowid)
        event = Event(
            event_id=event_id,
            seq=seq,
            ts=ts,
            type=type,
            run_id=run_id,
            stage_id=stage_id,
            attempt_id=attempt_id,
            agent_id=agent_id,
            actor=safe_actor,
            payload=safe_payload,
            schema=SCHEMA_VERSION,
        )
        # 先做超限截断，再算哈希链：链哈希必须覆盖最终真正落盘的 payload，
        # 否则大事件会永久报 content_hash_mismatch。
        if len(_dumps(event.to_dict()).encode("utf-8")) > MAX_EVENT_BYTES:
            truncated = _truncate_payload(safe_payload)
            payload_text = _dumps(truncated)
            self._conn.execute(
                "UPDATE events SET payload = ? WHERE seq = ?",
                (payload_text, seq),
            )
            event = replace(event, payload=truncated)
        digest = _event_content_hash(
            seq=seq, event_id=event_id, ts=ts, type=type, run_id=run_id,
            stage_id=stage_id, attempt_id=attempt_id, agent_id=agent_id,
            actor_text=actor_text, payload_text=payload_text,
            schema=SCHEMA_VERSION,
        )
        self._conn.execute(
            "INSERT INTO event_chain(seq, event_id, prev_hash, content_hash) "
            "VALUES (?, ?, ?, ?)",
            (seq, event_id, self._last_chain_hash(), digest),
        )
        return event

    def _write_mirror(self, run_id, event: Event) -> None:
        path = self.mirror_path(run_id)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as handle:
                handle.write(_dumps(event.to_dict()) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
        except OSError as exc:
            self.mirror_failures.append(
                {"run_id": run_id, "seq": event.seq, "error": str(exc)}
            )
            self._record_mirror_failure(run_id, exc)

    def _record_mirror_failure(self, run_id, exc) -> None:
        """镜像写失败：只往事实库记一条 mirror.failed，不再镜像（避免递归）。

        仍通过 `_insert_event` 写入，保证 event_chain 与事实库同步。
        """
        try:
            self._conn.execute("BEGIN IMMEDIATE")
            self._insert_event(
                "mirror.failed",
                run_id=run_id,
                actor=dict(DEFAULT_ACTOR),
                payload=redact(
                    {
                        "run_id": run_id,
                        "mirror_path": str(self.mirror_path(run_id)),
                        "error": str(exc),
                    }
                ),
            )
            self._conn.execute("COMMIT")
        except BaseException:
            try:
                self._conn.execute("ROLLBACK")
            except sqlite3.Error:
                pass

    # ---------- 事务 ----------

    @contextlib.contextmanager
    def transaction(self):
        """同事务上下文：投影表更新与事件写入放进同一个块里。

        用法：
            with store.transaction() as tx:
                tx.execute("UPDATE runs SET state = ? WHERE run_id = ?", ("running", rid))
                tx.append("run.state.changed", run_id=rid, payload={"from": ..., "to": "running"})

        块内正常走完就提交，块内抛异常就整体回滚：投影与事件都不落盘。
        镜像在提交之后才追加，顺序与事件一致。
        """
        self._conn.execute("BEGIN IMMEDIATE")
        tx = _Tx(self)
        try:
            yield tx
        except BaseException:
            try:
                self._conn.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise
        self._conn.execute("COMMIT")
        for run_id, event in tx.pending_mirrors():
            self._write_mirror(run_id, event)

    # ---------- 读取 ----------

    def last_seq(self) -> int:
        row = self._conn.execute("SELECT MAX(seq) AS m FROM events").fetchone()
        if row is None or row["m"] is None:
            return 0
        return int(row["m"])

    def read(self, after_seq=0, limit=1000) -> list:
        """按 seq 升序读事件。"""
        rows = self._conn.execute(
            """
            SELECT * FROM events WHERE seq > ? ORDER BY seq ASC LIMIT ?
            """,
            (int(after_seq), int(limit)),
        ).fetchall()
        return [self._row_to_event(row) for row in rows]

    def read_run(self, run_id, after_seq=0) -> list:
        """读某个 run 的事件，按 seq 升序。"""
        rows = self._conn.execute(
            """
            SELECT * FROM events
            WHERE run_id IS ? AND seq > ?
            ORDER BY seq ASC
            """,
            (run_id, int(after_seq)),
        ).fetchall()
        return [self._row_to_event(row) for row in rows]

    @staticmethod
    def _row_to_event(row) -> Event:
        return Event(
            event_id=row["event_id"],
            seq=int(row["seq"]),
            ts=row["ts"],
            type=row["type"],
            run_id=row["run_id"],
            stage_id=row["stage_id"],
            attempt_id=row["attempt_id"],
            agent_id=row["agent_id"],
            actor=json.loads(row["actor"]),
            payload=json.loads(row["payload"]),
            schema=int(row["schema"]),
        )

    # ---------- 链头锚点 ----------

    def write_chain_anchor(self, path=None) -> dict:
        """把当前事件哈希链链头写成离线/外部可保存的锚点文件。

        锚点记录 last_seq 与 chain_head；之后继续追加事件不会让锚点失效，
        因为 verify 只核对锚点覆盖的前缀。把该文件复制到远程/不可变存储，
        即可检测“整条本地链被重算篡改”的情况。
        """
        target = Path(path) if path else (self.data_dir / EVENT_CHAIN_ANCHOR_NAME)
        target.parent.mkdir(parents=True, exist_ok=True)
        tail = self._conn.execute(
            "SELECT seq, content_hash FROM event_chain ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        count = int(self._conn.execute(
            "SELECT COUNT(*) AS n FROM event_chain"
        ).fetchone()["n"])
        anchor = {
            "schema": 1,
            "kind": "model-cafe-event-chain-anchor",
            "last_seq": int(tail["seq"]) if tail is not None else 0,
            "chain_head": str(tail["content_hash"]) if tail is not None else GENESIS_HASH,
            "event_count": count,
            "recorded_at": _now_iso(),
        }
        tmp = target.with_name(target.name + ".tmp")
        tmp.write_text(
            json.dumps(anchor, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        os.replace(tmp, target)
        return anchor

    # ---------- 校验 ----------

    def verify(self, anchor_path=None) -> dict:
        """核对事实库与镜像。

        返回键：ok、count、seq_monotonic、duplicate_ids、mirror_count、mirror_mismatch。
        """
        rows = self._conn.execute(
            "SELECT seq, event_id, run_id FROM events ORDER BY seq ASC"
        ).fetchall()
        count = len(rows)
        seqs = [int(row["seq"]) for row in rows]
        seq_monotonic = all(
            later > earlier for earlier, later in zip(seqs, seqs[1:])
        )

        duplicate_ids = [
            row[0]
            for row in self._conn.execute(
                """
                SELECT event_id FROM events
                GROUP BY event_id HAVING COUNT(*) > 1
                ORDER BY event_id ASC
                """
            ).fetchall()
        ]

        mirror_index = {}
        mirror_count = 0
        for path in sorted(self.runs_dir.glob("*/events.jsonl")):
            try:
                with open(path, "r", encoding="utf-8") as handle:
                    for line in handle:
                        line = line.strip()
                        if not line:
                            continue
                        mirror_count += 1
                        try:
                            obj = json.loads(line)
                        except json.JSONDecodeError:
                            mirror_index[(str(path), None)] = "BROKEN"
                            continue
                        mirror_index[(str(path), obj.get("seq"))] = obj.get("event_id")
            except OSError:
                continue

        mismatch = []
        known = set()
        for row in rows:
            seq = int(row["seq"])
            event_id = row["event_id"]
            run_id = row["run_id"]
            key = (str(self.mirror_path(run_id)), seq)
            known.add(key)
            if key not in mirror_index:
                mismatch.append({"seq": seq, "run_id": run_id, "reason": "missing_in_mirror"})
            elif mirror_index[key] != event_id:
                mismatch.append({"seq": seq, "run_id": run_id, "reason": "event_id_mismatch"})
        for (path_str, seq), event_id in mirror_index.items():
            if (path_str, seq) not in known:
                mismatch.append(
                    {"seq": seq, "run_id": None, "reason": "extra_in_mirror", "path": path_str}
                )

        # 防篡改哈希链：重算每条事件内容哈希，并核对 prev_hash 前后相连。
        chain_errors = []
        chain_rows = {
            int(row["seq"]): row
            for row in self._conn.execute(
                "SELECT seq, event_id, prev_hash, content_hash FROM event_chain ORDER BY seq ASC"
            ).fetchall()
        }
        event_rows = self._conn.execute(
            "SELECT seq, event_id, ts, type, run_id, stage_id, attempt_id, "
            "agent_id, actor, payload, schema FROM events ORDER BY seq ASC"
        ).fetchall()
        expected_prev = GENESIS_HASH
        chain_head = GENESIS_HASH
        for row in event_rows:
            seq = int(row["seq"])
            chain = chain_rows.get(seq)
            if chain is None:
                chain_errors.append({"seq": seq, "reason": "missing_chain_row"})
                continue
            computed = _event_content_hash(
                seq=seq, event_id=row["event_id"], ts=row["ts"], type=row["type"],
                run_id=row["run_id"], stage_id=row["stage_id"],
                attempt_id=row["attempt_id"], agent_id=row["agent_id"],
                actor_text=row["actor"], payload_text=row["payload"],
                schema=row["schema"],
            )
            if chain["event_id"] != row["event_id"]:
                chain_errors.append({"seq": seq, "reason": "chain_event_id_mismatch"})
            if chain["content_hash"] != computed:
                chain_errors.append({"seq": seq, "reason": "content_hash_mismatch"})
            if chain["prev_hash"] != expected_prev:
                chain_errors.append({"seq": seq, "reason": "prev_hash_mismatch"})
            expected_prev = str(chain["content_hash"])
            chain_head = expected_prev
        known_seqs = {int(row["seq"]) for row in event_rows}
        for seq in sorted(set(chain_rows) - known_seqs):
            chain_errors.append({"seq": seq, "reason": "orphan_chain_row"})
        chain_ok = not chain_errors

        # 离线/外部链头锚点：若存在，核对锚点覆盖前缀的链头是否一致。
        anchor_ok = None
        anchor_checked = False
        anchor_seq = None
        anchor_error = None
        anchor_file = (
            Path(anchor_path) if anchor_path else (self.data_dir / EVENT_CHAIN_ANCHOR_NAME)
        )
        if anchor_file.is_file():
            anchor_checked = True
            try:
                anchor = json.loads(anchor_file.read_text(encoding="utf-8"))
                if not isinstance(anchor, dict) or anchor.get("kind") != "model-cafe-event-chain-anchor":
                    raise ValueError("锚点格式非法")
                anchor_seq = int(anchor.get("last_seq"))
                expected_head = anchor.get("chain_head")
                if anchor_seq == 0:
                    anchor_ok = bool(chain_head == GENESIS_HASH and expected_head == GENESIS_HASH)
                else:
                    chain_row = self._conn.execute(
                        "SELECT content_hash FROM event_chain WHERE seq = ?",
                        (anchor_seq,),
                    ).fetchone()
                    anchor_ok = bool(
                        chain_row is not None
                        and chain_row["content_hash"] == expected_head
                    )
                if not anchor_ok:
                    anchor_error = "锚点链头与当前哈希链不一致"
            except (OSError, ValueError, TypeError) as exc:
                anchor_ok = False
                anchor_error = "锚点读不出来或格式非法：%s" % exc

        ok = bool(
            seq_monotonic and not duplicate_ids and not mismatch
            and chain_ok and (anchor_ok is not False)
        )
        return {
            "ok": ok,
            "count": count,
            "seq_monotonic": seq_monotonic,
            "duplicate_ids": duplicate_ids,
            "mirror_count": mirror_count,
            "mirror_mismatch": mismatch,
            "chain_ok": chain_ok,
            "chain_head": chain_head,
            "chain_errors": chain_errors,
            "anchor_checked": anchor_checked,
            "anchor_ok": anchor_ok,
            "anchor_seq": anchor_seq,
            "anchor_error": anchor_error,
        }

    # ---------- 关闭 ----------

    def close(self) -> None:
        """关闭连接。幂等。"""
        if getattr(self, "_conn", None) is None:
            return
        try:
            self._conn.close()
        finally:
            self._conn = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False


class _Tx:
    """一个 SQLite 事务的句柄。

    append 与 execute 走 EventStore 的同一条连接，所以投影表的更新与
    事件写入落在同一个事务里：要么都成功，要么都不落盘。

    append 的参数与 EventStore.append 完全一致。
    """

    def __init__(self, store):
        self._store = store
        self._mirrors = []

    def append(
        self,
        type,
        *,
        run_id=None,
        stage_id=None,
        attempt_id=None,
        agent_id=None,
        actor=None,
        payload=None,
    ) -> Event:
        """在事务里追加一条事件，返回带 seq 的 Event。

        镜像不在这里写：等事务提交之后由 EventStore.transaction 统一追加。
        """
        event = self._store._insert_event(
            type,
            run_id=run_id,
            stage_id=stage_id,
            attempt_id=attempt_id,
            agent_id=agent_id,
            actor=actor,
            payload=payload,
        )
        self._mirrors.append((run_id, event))
        return event

    def execute(self, sql, params=()):
        """在事务里执行一条 SQL，返回 sqlite3.Cursor。"""
        return self._store._conn.execute(sql, params)

    def pending_mirrors(self):
        """本事务里追加过的事件 [(run_id, Event), ...]，提交后照此顺序写镜像。"""
        return list(self._mirrors)
