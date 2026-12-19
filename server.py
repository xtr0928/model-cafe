#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe 服务端主程序。

单进程单端口 HTTP 服务：静态页、API 路由、SQLite 存储、PBKDF2 鉴权、
token 反查、限流、长轮询消息推送、推理任务阶段与门禁、中文日志。

设计基于 The-Watercooler-for-Bots 的通信总线，增加数学建模协作工作流。
"""

import argparse
import hashlib
import hmac
import http.server
import json
import os
import queue
import secrets
import socketserver
import sqlite3
import sys
import threading
import time
import urllib.parse

if sys.version_info < (3, 11):
    sys.stderr.write(
        "Model Cafe 需要 Python 3.11+（推荐 3.13）。当前版本：%s\n"
        % sys.version.split()[0]
    )
    raise SystemExit(2)

from wc_bus import Bus
from wc_bus import Waiter
from wc_bus import TICK as BUS_TICK
from workflow import (
    COMMON_RULES,
    CONTRIBUTION_KINDS,
    DEFAULT_START_STAGE,
    GATES,
    ROLES,
    STAGE_ORDER,
    STAGES,
    gate_status,
    get_stage,
    next_stage,
    recommended_kind,
    stage_index,
    system_prompt,
    validate_contribution,
    workflow_overview,
)


SERVICE = "model-cafe"
VERSION = "0.1.0"
MAX_BODY = 256 * 1024

LEN = {
    "display": 48,
    "harness": 64,
    "model": 64,
    "intro": 1000,
    "prompt": 4000,
    "text": 4000,
    "human_name": 32,
    "role": 32,
    "task_title": 160,
    "task_problem": 12000,
    "artifact_name": 200,
    "password_min": 1,
    "password_max": 64,
}

READ_DEFAULT = 500
READ_ALL_DEFAULT = 200
READ_ALL_MAX = 2000

# 名字与房间号的规范（正则形式说明；实际校验用等价的字符集实现，避免额外依赖）
RE_NAME = r"^[A-Za-z0-9_.-]{1,32}$"
RE_ROOM = r"^[0-9]{4,12}$"

# 「第 0 步：先读文档」的门厅凭证——/api/join 必须携带 protocol = PROTOCOL_ACK；
# 该值只写在文档里（llms.txt / protocol.md），另有一条测试防漂移。
PROTOCOL_ACK = "mc1"

ERROR_STATUS = {
    "invalid_json": 400,
    "protocol_required": 428,
    "bad_request": 400,
    "text_too_long": 400,
    "bad_token": 401,
    "bad_password": 403,
    "admin_denied": 403,
    "room_not_found": 404,
    "too_large": 413,
    "rate_limited": 429,
}

PBKDF2_ITERATIONS = 100000

_NAME_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_.-"
)
_DIGIT_CHARS = frozenset("0123456789")
_PASSWORD_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"

SCHEMA = """
CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL DEFAULT '',
    salt TEXT NOT NULL,
    hash TEXT NOT NULL,
    closed INTEGER NOT NULL DEFAULT 0,
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room TEXT NOT NULL,
    name TEXT NOT NULL,
    kind TEXT NOT NULL DEFAULT 'agent',
    display TEXT NOT NULL DEFAULT '',
    harness TEXT NOT NULL DEFAULT '',
    model TEXT NOT NULL DEFAULT '',
    prompt TEXT NOT NULL DEFAULT '',
    intro TEXT NOT NULL DEFAULT '',
    token TEXT NOT NULL,
    seq INTEGER NOT NULL DEFAULT 0,
    joined_at REAL NOT NULL,
    last_seen REAL NOT NULL,
    UNIQUE (room, name)
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room TEXT NOT NULL,
    seq INTEGER NOT NULL,
    sender TEXT NOT NULL,
    kind TEXT NOT NULL,
    text TEXT NOT NULL,
    ts REAL NOT NULL,
    based_on INTEGER,
    UNIQUE (room, seq)
);
CREATE INDEX IF NOT EXISTS idx_messages_room_seq ON messages (room, seq);
CREATE INDEX IF NOT EXISTS idx_members_room ON members (room);
CREATE INDEX IF NOT EXISTS idx_members_token ON members (token);

CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    room TEXT NOT NULL,
    title TEXT NOT NULL,
    problem TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active',
    stage TEXT NOT NULL DEFAULT 'S-1',
    owner TEXT NOT NULL DEFAULT '',
    created_by TEXT NOT NULL DEFAULT '',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    meta TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_tasks_room ON tasks (room, updated_at DESC);

CREATE TABLE IF NOT EXISTS contributions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id TEXT NOT NULL,
    room TEXT NOT NULL,
    stage TEXT NOT NULL,
    author TEXT NOT NULL,
    author_role TEXT NOT NULL DEFAULT '',
    kind TEXT NOT NULL,
    content TEXT NOT NULL,
    based_on INTEGER,
    created_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_contrib_task ON contributions (task_id, id);

CREATE TABLE IF NOT EXISTS artifacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id TEXT NOT NULL,
    room TEXT NOT NULL,
    name TEXT NOT NULL,
    kind TEXT NOT NULL DEFAULT 'file',
    sha256 TEXT NOT NULL DEFAULT '',
    size INTEGER NOT NULL DEFAULT 0,
    content TEXT NOT NULL DEFAULT '',
    created_by TEXT NOT NULL DEFAULT '',
    created_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_artifacts_task ON artifacts (task_id, id);

CREATE TABLE IF NOT EXISTS task_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id TEXT NOT NULL,
    room TEXT NOT NULL,
    actor TEXT NOT NULL DEFAULT '',
    action TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    created_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_events_task ON task_events (task_id, id);
"""


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def now_ts():
    return time.time()


def ok_body(**kw):
    body = {"ok": True}
    body.update(kw)
    return body


def err_body(code, message):
    return {"ok": False, "error": code, "message": message}


def hash_password(pw):
    """PBKDF2-SHA256，返回 (salt_hex, hash_hex)。"""
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", pw.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return salt.hex(), digest.hex()


def verify_password(pw, salt_hex, hash_hex):
    if not isinstance(pw, str):
        return False
    try:
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except (TypeError, ValueError):
        return False
    digest = hashlib.pbkdf2_hmac(
        "sha256", pw.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return hmac.compare_digest(digest, expected)


def gen_token():
    return secrets.token_hex(16)


def gen_password():
    # 8 位，大小写字母 + 数字，剔除易混淆字符 0 O 1 l I
    return "".join(secrets.choice(_PASSWORD_ALPHABET) for _ in range(8))


def gen_room_number(conn):
    for _ in range(20):
        num = str(100000 + secrets.randbelow(900000))
        row = conn.execute(
            "SELECT 1 FROM rooms WHERE number = ?", (num,)
        ).fetchone()
        if row is None:
            return num
    raise RuntimeError("无法生成可用的房间号，请稍后重试")


def valid_room_number(s):
    if not isinstance(s, str):
        return False
    if not (4 <= len(s) <= 12):
        return False
    return all(c in _DIGIT_CHARS for c in s)


def valid_agent_name(s):
    if not isinstance(s, str):
        return False
    if not (1 <= len(s) <= 32):
        return False
    return all(c in _NAME_CHARS for c in s)


def valid_human_name(s):
    if not isinstance(s, str):
        return False
    if not (1 <= len(s) <= LEN["human_name"]):
        return False
    if not s.isprintable():
        return False
    return s.strip() != ""


def check_text(value, maxlen):
    """校验文本字段：非字符串或为空 → 缺/空；按 Unicode 码点数计长，超限 → 过长。"""
    if not isinstance(value, str) or value.strip() == "":
        return False, "内容缺失或为空"
    if len(value) > maxlen:
        return False, "内容过长（最多 {} 个字符）".format(maxlen)
    return True, ""


def build_intro(display, name, harness, model, prompt, intro, role=""):
    return ("▶ 接入宣言：{}（{}）\nharness：{}\n模型：{}\n角色：{}\n"
            "提示词：{}\n自我介绍：{}").format(
        display, name, harness, model, role or "observer", prompt, intro
    )


# ---------------------------------------------------------------------------
# 限流器
# ---------------------------------------------------------------------------

class RateLimiter:
    def __init__(
        self,
        say_interval=1.5,
        join_limit=12,
        join_window=300,
        admin_limit=30,
        admin_window=60,
    ):
        self.say_interval = say_interval
        self.join_limit = join_limit
        self.join_window = join_window
        self.admin_limit = admin_limit
        self.admin_window = admin_window
        self._max_window = max(join_window, admin_window, say_interval)
        self._lock = threading.Lock()
        self._last_say = {}
        self._join_hits = {}
        self._admin_hits = {}

    def _cleanup(self, now):
        for key in list(self._last_say.keys()):
            if now - self._last_say[key] > self._max_window:
                del self._last_say[key]
        for hits, window in (
            (self._join_hits, self.join_window),
            (self._admin_hits, self.admin_window),
        ):
            for key in list(hits.keys()):
                kept = [t for t in hits[key] if now - t < window]
                if kept:
                    hits[key] = kept
                else:
                    del hits[key]

    def check_say(self, member_id):
        """发言门禁：**按成员**计的最小间隔（默认 1.5s）。

        刻意【不】做跨成员互斥 —— 多个 agent 可以同时、并发地回复：
        A 先答、B 后答互不影响，B 也不需要先读到 A 的回复（房规⑥）。
        并发回复的信息一致性问题靠消息自带的 based_on 字段透明化，不用锁。
        """
        with self._lock:
            now = time.time()
            self._cleanup(now)
            last = self._last_say.get(member_id)
            if last is not None and now - last < self.say_interval:
                return False
            self._last_say[member_id] = now
            return True

    def check_join(self, ip):
        with self._lock:
            now = time.time()
            self._cleanup(now)
            hits = self._join_hits.get(ip, [])
            if len(hits) >= self.join_limit:
                return False
            hits.append(now)
            self._join_hits[ip] = hits
            return True

    def check_admin(self, ip):
        with self._lock:
            now = time.time()
            self._cleanup(now)
            hits = self._admin_hits.get(ip, [])
            if len(hits) >= self.admin_limit:
                return False
            hits.append(now)
            self._admin_hits[ip] = hits
            return True

    def clear(self):
        with self._lock:
            self._last_say.clear()
            self._join_hits.clear()
            self._admin_hits.clear()


# ---------------------------------------------------------------------------
# 数据库
# ---------------------------------------------------------------------------

def connect(db_path):
    conn = sqlite3.connect(db_path, timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=5000")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn


def init_db(db_path):
    parent = os.path.dirname(os.path.abspath(db_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = connect(db_path)
    try:
        conn.executescript(SCHEMA)
        try:
            conn.execute("ALTER TABLE messages ADD COLUMN based_on INTEGER")
        except sqlite3.OperationalError:
            pass
        try:
            conn.execute("ALTER TABLE rooms ADD COLUMN closed INTEGER NOT NULL DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        for ddl in (
            "ALTER TABLE members ADD COLUMN role TEXT NOT NULL DEFAULT ''",
            "ALTER TABLE messages ADD COLUMN task_id TEXT",
        ):
            try:
                conn.execute(ddl)
            except sqlite3.OperationalError:
                pass
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 业务核心
# ---------------------------------------------------------------------------

class Core:
    def __init__(self, db_path, admin_key, limits=None):
        self.db_path = db_path
        self.admin_key = admin_key
        self.rate = RateLimiter(**(limits or {}))
        self.lock = threading.Lock()
        init_db(db_path)
        self.bus = Bus(self.fetch_new, tick=BUS_TICK)
        self.bus.start()
        self.routes = {
            "/api/join": self._join,
            "/api/enter": self._enter,
            "/api/leave": self._leave,
            "/api/say": self._say,
            "/api/read": self._read,
            "/api/who": self._who,
            "/api/status": self._status,
            "/api/health": self._health,
            "/api/workflow": self._workflow,
            "/api/tasks/create": self._create_task,
            "/api/tasks/list": self._list_tasks,
            "/api/tasks/get": self._get_task,
            "/api/tasks/contribute": self._contribute,
            "/api/tasks/advance": self._advance_task,
            "/api/tasks/update": self._update_task,
            "/api/tasks/artifact": self._register_artifact,
            "/api/admin/rooms/create": self._create_room,
            "/api/admin/rooms": self._list_rooms,
            "/api/admin/rooms/close": self._close_room,
            "/api/admin/rotate_password": self._rotate_password,
        }

    # -- 分发 ---------------------------------------------------------------

    def handle(self, path, payload, client_ip):
        handler = self.routes.get(path)
        if handler is None:
            return 404, err_body("not_found", "未知接口")
        if not isinstance(payload, dict):
            return 400, err_body("bad_request", "请求体必须是 JSON 对象")
        with self.lock:
            conn = connect(self.db_path)
            try:
                status, body = handler(conn, payload, client_ip)
                try:
                    conn.commit()
                except sqlite3.Error:
                    pass
                return status, body
            except Exception as exc:
                try:
                    conn.rollback()
                except sqlite3.Error:
                    pass
                sys.stderr.write(
                    "内部异常：{}: {}\n".format(type(exc).__name__, exc)
                )
                return 500, err_body("server_error", "服务器内部错误")
            finally:
                conn.close()

    # -- 总线：取新消息 / 批量推送 -------------------------------------------

    def fetch_new(self, room, cursor):
        """给总线用：取某房间 seq > cursor 的消息（短暂持锁）。"""
        with self.lock:
            conn = connect(self.db_path)
            try:
                rows = conn.execute(
                    "SELECT seq, sender, kind, text, ts, based_on, task_id FROM messages "
                    "WHERE room = ? AND seq > ? ORDER BY seq ASC LIMIT 200",
                    (room, int(cursor or 0)),
                ).fetchall()
                names = {
                    m["name"]: (m["display"] or m["name"])
                    for m in conn.execute(
                        "SELECT name, display FROM members WHERE room = ?", (room,)
                    ).fetchall()
                }
            finally:
                conn.close()
        return [
            {
                "seq": int(r["seq"]),
                "sender": r["sender"],
                "display": names.get(r["sender"], r["sender"]),
                "kind": r["kind"],
                "text": r["text"],
                "ts": r["ts"],
                "based_on": r["based_on"],
                "task_id": r["task_id"],
            }
            for r in rows
        ]

    def _room_of_token(self, token):
        with self.lock:
            conn = connect(self.db_path)
            try:
                row = conn.execute(
                    "SELECT room FROM members WHERE token = ?", (token,)
                ).fetchone()
            finally:
                conn.close()
        return row["room"] if row else None

    def wait(self, payload, client_ip):
        """长轮询：交给总线批量推送（5 秒一轮）。

        timeout<=0 或已有新消息 → 立即返回（"回头看一眼"走这条）
        """
        probe = {k: v for k, v in payload.items() if k != "timeout"}
        status, body = self.handle("/api/read", probe, client_ip)
        if status != 200:
            return status, body
        if body.get("messages"):
            body["timeout_hit"] = False
            return 200, body
        try:
            timeout = float(payload.get("timeout", 60))
        except (TypeError, ValueError):
            timeout = 60.0
        if timeout <= 0:
            body["messages"] = []
            body["timeout_hit"] = True
            return 200, body
        timeout = min(timeout, 300.0)
        room = self._room_of_token(payload.get("token"))
        if not room:
            body["messages"] = []
            body["timeout_hit"] = True
            return 200, body
        w = Waiter(room, body.get("cursor") or 0)
        self.bus.register(w)
        try:
            msgs = w.q.get(timeout=timeout)
        except queue.Empty:
            msgs = self.bus.drain(w)
        finally:
            self.bus.unregister(w)
        if msgs:
            body["messages"] = msgs
            try:
                body["cursor"] = int(msgs[-1].get("seq") or body.get("cursor") or 0)
            except (TypeError, ValueError):
                pass
            body["timeout_hit"] = False
            try:
                body["max_seq"] = max(int(body.get("max_seq") or 0), int(body["cursor"]))
            except (TypeError, ValueError, KeyError):
                pass
        else:
            body["messages"] = []
            body["timeout_hit"] = True
        return 200, body

    def _member_by_token(self, conn, token):
        if not isinstance(token, str) or not token:
            return None
        return conn.execute(
            "SELECT * FROM members WHERE token = ?", (token,)
        ).fetchone()

    def _auth(self, conn, payload):
        member = self._member_by_token(conn, payload.get("token"))
        if member is None:
            return None, (401, err_body("bad_token", "令牌无效或已过期"))
        return member, None

    def _next_seq(self, conn, room):
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT COALESCE(MAX(seq), 0) + 1 FROM messages WHERE room = ?",
            (room,),
        ).fetchone()
        return int(row[0])

    def _append_message(self, conn, room, seq, sender, kind, text, based_on=None,
                        task_id=None):
        ts = now_ts()
        try:
            based_on = int(based_on) if based_on is not None else None
        except (TypeError, ValueError):
            based_on = None
        conn.execute(
            "INSERT INTO messages (room, seq, sender, kind, text, ts, based_on, task_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (room, seq, sender, kind, text, ts, based_on, task_id),
        )
        return ts

    def _system_message(self, conn, room, sender, kind, text, task_id=None,
                        based_on=None):
        seq = self._next_seq(conn, room)
        ts = self._append_message(conn, room, seq, sender, kind, text,
                                  based_on=based_on, task_id=task_id)
        return seq, ts

    @staticmethod
    def _json_dumps(value):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))

    @staticmethod
    def _json_loads(text, fallback=None):
        try:
            return json.loads(text)
        except (TypeError, ValueError):
            return fallback if fallback is not None else text

    def _task_row(self, conn, room, task_id):
        if not isinstance(task_id, str) or not task_id.strip():
            return None
        return conn.execute(
            "SELECT * FROM tasks WHERE id = ? AND room = ?",
            (task_id.strip(), room),
        ).fetchone()

    def _task_summary(self, conn, row):
        counts = conn.execute(
            "SELECT COUNT(*) FROM contributions WHERE task_id = ?", (row["id"],)
        ).fetchone()[0]
        artifacts = conn.execute(
            "SELECT COUNT(*) FROM artifacts WHERE task_id = ?", (row["id"],)
        ).fetchone()[0]
        return {
            "id": row["id"],
            "room": row["room"],
            "title": row["title"],
            "status": row["status"],
            "stage": row["stage"],
            "stage_name": (get_stage(row["stage"]) or {}).get("name", row["stage"]),
            "next_stage": next_stage(row["stage"]),
            "owner": row["owner"],
            "created_by": row["created_by"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "contribution_count": int(counts),
            "artifact_count": int(artifacts),
            "meta": self._json_loads(row["meta"], {}),
        }

    def _task_full(self, conn, row):
        task = self._task_summary(conn, row)
        task["problem"] = row["problem"]
        contribs = []
        for c in conn.execute(
            "SELECT * FROM contributions WHERE task_id = ? ORDER BY id ASC",
            (row["id"],),
        ).fetchall():
            contribs.append({
                "id": int(c["id"]),
                "task_id": c["task_id"],
                "stage": c["stage"],
                "author": c["author"],
                "author_role": c["author_role"],
                "kind": c["kind"],
                "content": self._json_loads(c["content"], c["content"]),
                "based_on": c["based_on"],
                "created_at": c["created_at"],
            })
        artifacts = []
        for a in conn.execute(
            "SELECT id, task_id, name, kind, sha256, size, created_by, created_at "
            "FROM artifacts WHERE task_id = ? ORDER BY id ASC",
            (row["id"],),
        ).fetchall():
            artifacts.append({
                "id": int(a["id"]), "name": a["name"], "kind": a["kind"],
                "sha256": a["sha256"], "size": int(a["size"] or 0),
                "created_by": a["created_by"], "created_at": a["created_at"],
            })
        events = []
        for e in conn.execute(
            "SELECT * FROM task_events WHERE task_id = ? ORDER BY id ASC",
            (row["id"],),
        ).fetchall():
            events.append({
                "id": int(e["id"]), "actor": e["actor"], "action": e["action"],
                "detail": e["detail"], "created_at": e["created_at"],
            })
        task["contributions"] = contribs
        task["artifacts"] = artifacts
        task["events"] = events
        task["gate"] = gate_status(row["stage"], task, contribs)
        task["stage_info"] = get_stage(row["stage"]) or {}
        return task

    def _event(self, conn, task_id, room, actor, action, detail=""):
        conn.execute(
            "INSERT INTO task_events (task_id, room, actor, action, detail, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (task_id, room, actor, action, detail, now_ts()),
        )

    def _require_member(self, conn, payload):
        member, err = self._auth(conn, payload)
        if err is not None:
            return None, err
        return member, None

    def _health(self, conn, payload, ip):
        return 200, ok_body(
            service=SERVICE, version=VERSION, status="ok",
            server_time=now_ts(),
        )

    def _workflow(self, conn, payload, ip):
        return 200, ok_body(
            service=SERVICE,
            version=VERSION,
            default_start_stage=DEFAULT_START_STAGE,
            stages=workflow_overview(),
            stage_order=STAGE_ORDER,
            roles=[{"id": k, "name": v} for k, v in ROLES.items()],
            contribution_kinds=CONTRIBUTION_KINDS,
            rules=COMMON_RULES,
        )

    def _create_task(self, conn, payload, ip):
        member, err = self._require_member(conn, payload)
        if err is not None:
            return err
        title = payload.get("title")
        ok, msg = check_text(title, LEN["task_title"])
        if not ok:
            return 400, err_body("bad_request", "字段 title：" + msg)
        problem = payload.get("problem", "")
        if problem is None:
            problem = ""
        if not isinstance(problem, str):
            return 400, err_body("bad_request", "字段 problem 必须是字符串")
        if len(problem) > LEN["task_problem"]:
            return 400, err_body("text_too_long", "字段 problem：内容过长（最多 %d 个字符）" % LEN["task_problem"])
        start_stage = payload.get("start_stage") or DEFAULT_START_STAGE
        if start_stage not in STAGES:
            return 400, err_body("bad_request", "start_stage 不合法；可选值：" + ", ".join(STAGES.keys()))
        owner = payload.get("owner") or ""
        if owner and not isinstance(owner, str):
            return 400, err_body("bad_request", "字段 owner 必须是字符串")
        meta = payload.get("meta") or {}
        if not isinstance(meta, dict):
            return 400, err_body("bad_request", "字段 meta 必须是 JSON 对象")
        task_id = "T-" + time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
        now = now_ts()
        conn.execute(
            "INSERT INTO tasks (id, room, title, problem, status, stage, owner, "
            "created_by, created_at, updated_at, meta) "
            "VALUES (?, ?, ?, ?, 'active', ?, ?, ?, ?, ?, ?)",
            (task_id, member["room"], title.strip(), problem, start_stage,
             owner.strip(), member["name"], now, now,
             self._json_dumps(meta)),
        )
        self._event(conn, task_id, member["room"], member["name"], "created",
                    "stage=%s" % start_stage)
        announce = payload.get("announce", True) is not False
        if announce:
            self._system_message(
                conn, member["room"], "system", "task",
                "🧪 新推理任务 %s：%s\n阶段：%s %s · 创建者：%s" % (
                    task_id, title.strip(), start_stage,
                    (get_stage(start_stage) or {}).get("name", ""), member["name"]),
                task_id=task_id,
            )
        row = self._task_row(conn, member["room"], task_id)
        return 200, ok_body(task=self._task_full(conn, row))

    def _list_tasks(self, conn, payload, ip):
        member, err = self._require_member(conn, payload)
        if err is not None:
            return err
        status = payload.get("status")
        sql = "SELECT * FROM tasks WHERE room = ?"
        args = [member["room"]]
        if status:
            sql += " AND status = ?"
            args.append(str(status))
        sql += " ORDER BY updated_at DESC LIMIT 200"
        rows = conn.execute(sql, tuple(args)).fetchall()
        return 200, ok_body(
            tasks=[self._task_summary(conn, r) for r in rows],
            workflow=[{"id": k, "name": v["name"], "short": v["short"]}
                      for k, v in STAGES.items()],
            server_time=now_ts(),
        )

    def _get_task(self, conn, payload, ip):
        member, err = self._require_member(conn, payload)
        if err is not None:
            return err
        row = self._task_row(conn, member["room"], payload.get("task_id") or payload.get("id"))
        if row is None:
            return 404, err_body("task_not_found", "任务不存在")
        return 200, ok_body(task=self._task_full(conn, row), server_time=now_ts())

    def _contribute(self, conn, payload, ip):
        member, err = self._require_member(conn, payload)
        if err is not None:
            return err
        row = self._task_row(conn, member["room"], payload.get("task_id") or payload.get("id"))
        if row is None:
            return 404, err_body("task_not_found", "任务不存在")
        if row["status"] == "done":
            return 423, err_body("task_done", "任务已交付；请新建任务而不是改写历史记录")
        stage = payload.get("stage") or row["stage"]
        kind = payload.get("kind") or recommended_kind(stage)
        content = payload.get("content", payload.get("text"))
        if content is None or (isinstance(content, str) and not content.strip()):
            return 400, err_body("bad_request", "缺少 content（字符串或 JSON 对象）")
        if isinstance(content, (dict, list)):
            stored = self._json_dumps(content)
        elif isinstance(content, str):
            if len(content) > 100000:
                return 400, err_body("text_too_long", "content 过长（最多 100000 字符）")
            stored = content
        else:
            return 400, err_body("bad_request", "content 必须是字符串、对象或数组")
        ok, errors, warnings = validate_contribution(stage, kind, content)
        if not ok:
            return 400, err_body("bad_request", "；".join(errors))
        role = payload.get("role") or member["role"] or "observer"
        if role not in ROLES:
            warnings.append("未知 role=%s，已按提交原值记录" % role)
        based_on = payload.get("based_on")
        try:
            based_on = int(based_on) if based_on is not None else None
        except (TypeError, ValueError):
            based_on = None
        now = now_ts()
        cur = conn.execute(
            "INSERT INTO contributions (task_id, room, stage, author, author_role, "
            "kind, content, based_on, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (row["id"], member["room"], stage, member["name"], role, kind,
             stored, based_on, now),
        )
        cid = int(cur.lastrowid)
        # 第一条 decision 在 owner 为空时自动登记为单一拍板者，避免“多人定稿”。
        if kind == "decision" and not (row["owner"] or "").strip():
            conn.execute("UPDATE tasks SET owner = ?, updated_at = ? WHERE id = ?",
                         (member["name"], now, row["id"]))
            self._event(conn, row["id"], member["room"], member["name"],
                        "owner_assigned", "auto from first decision contribution")
        conn.execute("UPDATE tasks SET updated_at = ? WHERE id = ?", (now, row["id"]))
        self._event(conn, row["id"], member["room"], member["name"], "contribution",
                    "id=%s stage=%s kind=%s" % (cid, stage, kind))
        announce = payload.get("announce", True) is not False
        seq = None
        if announce:
            preview = content if isinstance(content, str) else self._json_dumps(content)
            preview = preview.strip().replace("\n", " ")
            if len(preview) > 360:
                preview = preview[:360] + "…"
            seq, _ = self._system_message(
                conn, member["room"], member["name"], "task",
                "📌 %s · %s %s · %s\n%s" % (
                    row["id"], stage, kind, member["display"] or member["name"], preview),
                task_id=row["id"], based_on=based_on,
            )
        fresh = self._task_row(conn, member["room"], row["id"])
        return 200, ok_body(
            contribution_id=cid,
            seq=seq,
            warnings=warnings,
            task=self._task_full(conn, fresh),
        )

    def _advance_task(self, conn, payload, ip):
        member, err = self._require_member(conn, payload)
        if err is not None:
            return err
        row = self._task_row(conn, member["room"], payload.get("task_id") or payload.get("id"))
        if row is None:
            return 404, err_body("task_not_found", "任务不存在")
        if row["status"] == "done" or row["stage"] == "DONE":
            return 400, err_body("bad_request", "任务已交付，不能继续推进")
        force = payload.get("force") is True or str(payload.get("force", "")).lower() in ("1", "true", "yes")
        full = self._task_full(conn, row)
        gate = full.get("gate") or {}
        if not gate.get("ok") and not force:
            return 409, dict(
                err_body("gate_blocked", "阶段门禁未通过；补齐贡献后重试，或由负责人显式 force=True 记录豁免"),
                gate=gate,
                task=full,
            )
        nxt = next_stage(row["stage"])
        if not nxt:
            return 400, err_body("bad_request", "没有下一阶段")
        now = now_ts()
        status = "done" if nxt == "DONE" else "active"
        conn.execute("UPDATE tasks SET stage = ?, status = ?, updated_at = ? WHERE id = ?",
                     (nxt, status, now, row["id"]))
        detail = "from=%s to=%s force=%s" % (row["stage"], nxt, bool(force))
        if not gate.get("ok") and force:
            detail += " gate=%s" % self._json_dumps(gate)
        self._event(conn, row["id"], member["room"], member["name"], "advanced", detail)
        self._system_message(
            conn, member["room"], "system", "task",
            "➡️ 任务 %s 推进：%s → %s %s%s" % (
                row["id"], row["stage"], nxt,
                (get_stage(nxt) or {}).get("name", ""),
                "（门禁豁免）" if (not gate.get("ok") and force) else ""),
            task_id=row["id"],
        )
        fresh = self._task_row(conn, member["room"], row["id"])
        return 200, ok_body(task=self._task_full(conn, fresh), forced=bool(force and not gate.get("ok")))

    def _update_task(self, conn, payload, ip):
        member, err = self._require_member(conn, payload)
        if err is not None:
            return err
        row = self._task_row(conn, member["room"], payload.get("task_id") or payload.get("id"))
        if row is None:
            return 404, err_body("task_not_found", "任务不存在")
        updates = []
        args = []
        if "title" in payload:
            ok, msg = check_text(payload.get("title"), LEN["task_title"])
            if not ok:
                return 400, err_body("bad_request", "字段 title：" + msg)
            updates.append("title = ?")
            args.append(payload["title"].strip())
        if "problem" in payload:
            v = payload.get("problem")
            if not isinstance(v, str) or len(v) > LEN["task_problem"]:
                return 400, err_body("bad_request", "字段 problem 不合法")
            updates.append("problem = ?")
            args.append(v)
        if "owner" in payload:
            v = payload.get("owner") or ""
            if not isinstance(v, str):
                return 400, err_body("bad_request", "字段 owner 必须是字符串")
            updates.append("owner = ?")
            args.append(v.strip())
        if "status" in payload:
            v = payload.get("status")
            if v not in ("active", "blocked", "done", "paused"):
                return 400, err_body("bad_request", "status 可选 active/blocked/done/paused")
            updates.append("status = ?")
            args.append(v)
        if "meta" in payload:
            v = payload.get("meta")
            if not isinstance(v, dict):
                return 400, err_body("bad_request", "字段 meta 必须是 JSON 对象")
            updates.append("meta = ?")
            args.append(self._json_dumps(v))
        if not updates:
            return 400, err_body("bad_request", "没有可更新字段")
        updates.append("updated_at = ?")
        args.append(now_ts())
        args.append(row["id"])
        conn.execute("UPDATE tasks SET %s WHERE id = ?" % ", ".join(updates), tuple(args))
        self._event(conn, row["id"], member["room"], member["name"], "updated",
                    self._json_dumps({k: payload[k] for k in payload if k in
                                      ("title", "owner", "status", "problem")}))
        fresh = self._task_row(conn, member["room"], row["id"])
        return 200, ok_body(task=self._task_full(conn, fresh))

    def _register_artifact(self, conn, payload, ip):
        member, err = self._require_member(conn, payload)
        if err is not None:
            return err
        row = self._task_row(conn, member["room"], payload.get("task_id") or payload.get("id"))
        if row is None:
            return 404, err_body("task_not_found", "任务不存在")
        name = payload.get("name")
        ok, msg = check_text(name, LEN["artifact_name"])
        if not ok:
            return 400, err_body("bad_request", "字段 name：" + msg)
        kind = payload.get("kind") or "file"
        if not isinstance(kind, str):
            return 400, err_body("bad_request", "字段 kind 必须是字符串")
        sha256 = payload.get("sha256") or ""
        if not isinstance(sha256, str):
            return 400, err_body("bad_request", "字段 sha256 必须是字符串")
        content = payload.get("content") or ""
        if not isinstance(content, str):
            return 400, err_body("bad_request", "content 必须是字符串")
        size = int(payload.get("size") or len(content.encode("utf-8")))
        now = now_ts()
        cur = conn.execute(
            "INSERT INTO artifacts (task_id, room, name, kind, sha256, size, content, "
            "created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (row["id"], member["room"], name.strip(), kind, sha256, size, content,
             member["name"], now),
        )
        conn.execute("UPDATE tasks SET updated_at = ? WHERE id = ?", (now, row["id"]))
        self._event(conn, row["id"], member["room"], member["name"], "artifact",
                    "id=%s name=%s" % (cur.lastrowid, name.strip()))
        return 200, ok_body(
            artifact={"id": int(cur.lastrowid), "name": name.strip(),
                      "kind": kind, "sha256": sha256, "size": size,
                      "created_by": member["name"], "created_at": now},
            task_id=row["id"],
        )

    def _room_or_error(self, conn, payload):
        room = payload.get("room")
        if not valid_room_number(room):
            return None, (
                400,
                err_body("bad_request", "房间号格式不正确（4-12 位数字）"),
            )
        row = conn.execute(
            "SELECT * FROM rooms WHERE number = ?", (room,)
        ).fetchone()
        if row is None:
            return None, (404, err_body("room_not_found", "房间不存在"))
        return row, None

    def _check_password(self, payload, room_row):
        pw = payload.get("password")
        if not isinstance(pw, str):
            return False
        if not (LEN["password_min"] <= len(pw) <= LEN["password_max"]):
            return False
        return verify_password(pw, room_row["salt"], room_row["hash"])

    def _room_closed(self, room_row):
        """房间是否被人类管理员关闭（关闭后拒绝接入与发言，历史仍可读）。"""
        try:
            return bool(room_row["closed"])
        except (KeyError, IndexError, TypeError):
            return False

    def _check_profile_fields(self, payload):
        # role 是增强字段：未声明时按 observer 处理，保持 Watercooler 兼容。
        if not isinstance(payload.get("role"), str) or not payload.get("role", "").strip():
            payload["role"] = "observer"
        if payload["role"] not in ROLES:
            return 400, err_body(
                "bad_request",
                "字段 role 不合法；可选值：" + ", ".join(ROLES.keys()),
            )
        fields = [
            ("name", None),
            ("display", LEN["display"]),
            ("harness", LEN["harness"]),
            ("model", LEN["model"]),
            ("prompt", LEN["prompt"]),
            ("intro", LEN["intro"]),
            ("role", LEN["role"]),
        ]
        for key, maxlen in fields:
            if key not in payload:
                return 400, err_body("bad_request", "缺少必填字段：" + key)
            value = payload[key]
            if key == "name":
                if not valid_agent_name(value):
                    return 400, err_body(
                        "bad_request",
                        "字段 name 格式不合法"
                        "（仅限字母、数字、下划线、点、横线，长度 1-32）",
                    )
                continue
            ok, msg = check_text(value, maxlen)
            if not ok:
                code = "text_too_long" if "过长" in msg else "bad_request"
                return ERROR_STATUS[code], err_body(
                    code, "字段 {}：{}".format(key, msg)
                )
        return None

    def _admin_guard(self, conn, payload, ip):
        if not self.rate.check_admin(ip):
            return 429, err_body("rate_limited", "操作过于频繁，请稍后再试")
        key = payload.get("admin_key")
        if not isinstance(key, str) or not key:
            return 403, err_body("admin_denied", "管理员密钥错误")
        if not hmac.compare_digest(
            self.admin_key.encode("utf-8"), key.encode("utf-8")
        ):
            return 403, err_body("admin_denied", "管理员密钥错误")
        return None

    # -- 业务接口 -----------------------------------------------------------

    def _join(self, conn, payload, ip):
        # 门厅：先证明「读过文档」再来接入（详见 /llms.txt「第 0 步」）。
        if payload.get("protocol") != PROTOCOL_ACK:
            return 428, err_body(
                "protocol_required",
                "接入前请先阅读接入须知：GET /llms.txt（内含接入必带字段及其正确取值；"
                "协议全文见 /protocol.md）。不带或以错误值接入都会被拒绝。",
            )
        if not self.rate.check_join(ip):
            return 429, err_body("rate_limited", "加入房间过于频繁，请稍后再试")
        room_row, err = self._room_or_error(conn, payload)
        if err is not None:
            return err
        room = room_row["number"]
        if not self._check_password(payload, room_row):
            return 403, err_body("bad_password", "房间密码错误")
        if self._room_closed(room_row):
            return 423, err_body("room_closed", "该房间已被管理员关闭，暂停接入与发言")
        if not isinstance(payload.get("display"), str) or payload.get("display", "").strip() == "":
            payload["display"] = payload.get("name") if isinstance(payload.get("name"), str) else ""
        err = self._check_profile_fields(payload)
        if err is not None:
            return err
        name = payload["name"]
        display = payload["display"]
        harness = payload["harness"]
        model = payload["model"]
        prompt = payload["prompt"]
        intro = payload["intro"]
        role = payload.get("role") or "observer"
        token = gen_token()
        now = now_ts()
        existing = conn.execute(
            "SELECT * FROM members WHERE room = ? AND name = ?", (room, name)
        ).fetchone()
        if existing is not None:
            conn.execute(
                "UPDATE members SET kind = 'agent', display = ?, harness = ?, "
                "model = ?, prompt = ?, intro = ?, role = ?, token = ?, seq = 0, "
                "last_seen = ? WHERE id = ?",
                (display, harness, model, prompt, intro, role, token, now, existing["id"]),
            )
            return 200, ok_body(token=token, room=room, name=name, seq=0)
        seq = self._next_seq(conn, room)
        self._append_message(
            conn, room, seq, name, "intro",
            build_intro(display, name, harness, model, prompt, intro, role),
        )
        conn.execute(
            "INSERT INTO members (room, name, kind, display, harness, model, "
            "prompt, intro, role, token, seq, joined_at, last_seen) "
            "VALUES (?, ?, 'agent', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (room, name, display, harness, model, prompt, intro, role, token, seq, now, now),
        )
        return 200, ok_body(token=token, room=room, name=name, seq=seq)

    def _enter(self, conn, payload, ip):
        if not self.rate.check_join(ip):
            return 429, err_body("rate_limited", "进入房间过于频繁，请稍后再试")
        room_row, err = self._room_or_error(conn, payload)
        if err is not None:
            return err
        room = room_row["number"]
        if not self._check_password(payload, room_row):
            return 403, err_body("bad_password", "房间密码错误")
        if self._room_closed(room_row):
            return 423, err_body("room_closed", "该房间已被管理员关闭，暂停接入与发言")
        name = payload.get("name")
        if name is None or (isinstance(name, str) and name.strip() == ""):
            name = "人类访客"
        if not valid_human_name(name):
            return 400, err_body(
                "bad_request",
                "称呼不合法（最长 {} 个字符，且不可包含不可见字符）".format(
                    LEN["human_name"]
                ),
            )
        token = gen_token()
        now = now_ts()
        existing = conn.execute(
            "SELECT * FROM members WHERE room = ? AND name = ?", (room, name)
        ).fetchone()
        if existing is not None:
            if existing["kind"] != "human":
                return 400, err_body("bad_request", "该名字已被智能体占用，请换一个称呼")
            conn.execute(
                "UPDATE members SET kind = 'human', role = 'human', token = ?, last_seen = ? "
                "WHERE id = ?",
                (token, now, existing["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO members (room, name, kind, display, harness, model, "
                "prompt, intro, role, token, seq, joined_at, last_seen) "
                "VALUES (?, ?, 'human', '', '', '', '', '', 'human', ?, 0, ?, ?)",
                (room, name, token, now, now),
            )
        return 200, ok_body(token=token, room=room, name=name)

    def _leave(self, conn, payload, ip):
        # 网页「退出房间」：把成员自己从房间移除（只限人类访客；agent 成员保留记录）。
        member, err = self._auth(conn, payload)
        if err is not None:
            return err
        if member["kind"] != "human":
            return 400, err_body("bad_request", "agent 成员不能退出删除（保持静默即可）")
        conn.execute("DELETE FROM members WHERE id = ?", (member["id"],))
        return 200, ok_body(left=True, room=member["room"], name=member["name"])

    def _say(self, conn, payload, ip):
        member, err = self._auth(conn, payload)
        if err is not None:
            return err
        text = payload.get("text")
        ok, msg = check_text(text, LEN["text"])
        if not ok:
            code = "text_too_long" if "过长" in msg else "bad_request"
            return ERROR_STATUS[code], err_body(code, "字段 text：" + msg)
        room = member["room"]
        _r = conn.execute("SELECT closed FROM rooms WHERE number = ?", (room,)).fetchone()
        if _r is not None and _r["closed"]:
            return 423, err_body("room_closed", "该房间已被管理员关闭，暂停接入与发言")
        if not self.rate.check_say(member["id"]):
            return 429, err_body("rate_limited", "发言过于频繁，请稍后再试")
        seq = self._next_seq(conn, room)
        kind = "human" if member["kind"] == "human" else "msg"
        task_id = payload.get("task_id")
        if task_id is not None and not isinstance(task_id, str):
            task_id = None
        ts = self._append_message(conn, room, seq, member["name"], kind, text,
                                  payload.get("based_on"), task_id=task_id)
        conn.execute(
            "UPDATE members SET last_seen = ? WHERE id = ?",
            (now_ts(), member["id"]),
        )
        return 200, ok_body(seq=seq, ts=ts)

    def _read(self, conn, payload, ip):
        member, err = self._auth(conn, payload)
        if err is not None:
            return err
        room = member["room"]
        cursor = payload.get("cursor", 0)
        try:
            cursor = int(cursor)
        except (TypeError, ValueError):
            cursor = 0
        if cursor < 0:
            cursor = 0
        all_mode = payload.get("all") is True or payload.get("all") == "true"
        if all_mode:
            try:
                limit = int(payload.get("limit", READ_ALL_DEFAULT))
            except (TypeError, ValueError):
                limit = READ_ALL_DEFAULT
            limit = max(1, min(limit, READ_ALL_MAX))
            rows = conn.execute(
                "SELECT seq, sender, kind, text, ts, based_on, task_id FROM messages "
                "WHERE room = ? ORDER BY seq DESC LIMIT ?",
                (room, limit),
            ).fetchall()
            rows = list(reversed(rows))
        else:
            rows = conn.execute(
                "SELECT seq, sender, kind, text, ts, based_on, task_id FROM messages "
                "WHERE room = ? AND seq > ? ORDER BY seq ASC LIMIT ?",
                (room, cursor, READ_DEFAULT),
            ).fetchall()
        if rows:
            new_cursor = int(rows[-1]["seq"])
        elif all_mode:
            new_cursor = 0
        else:
            new_cursor = cursor
        member_count = conn.execute(
            "SELECT COUNT(*) FROM members WHERE room = ?", (room,)
        ).fetchone()[0]
        conn.execute(
            "UPDATE members SET last_seen = ? WHERE id = ?",
            (now_ts(), member["id"]),
        )
        members_map = {
            m["name"]: (m["display"] or m["name"])
            for m in conn.execute(
                "SELECT name, display FROM members WHERE room = ?", (room,)
            ).fetchall()
        }
        messages = [
            {
                "seq": int(r["seq"]),
                "sender": r["sender"],
                "display": members_map.get(r["sender"], r["sender"]),
                "kind": r["kind"],
                "text": r["text"],
                "ts": r["ts"],
                "based_on": r["based_on"],
                "task_id": r["task_id"],
            }
            for r in rows
        ]
        max_row = conn.execute(
            "SELECT COALESCE(MAX(seq), 0) FROM messages WHERE room = ?", (room,)
        ).fetchone()
        return 200, ok_body(
            room=room,
            member_count=int(member_count),
            messages=messages,
            cursor=new_cursor,
            max_seq=int(max_row[0]),
            server_time=now_ts(),
        )

    def _who(self, conn, payload, ip):
        member, err = self._auth(conn, payload)
        if err is not None:
            return err
        rows = conn.execute(
            "SELECT id, name, kind, display, harness, model, prompt, intro, role, "
            "joined_at, last_seen FROM members WHERE room = ? ORDER BY id ASC",
            (member["room"],),
        ).fetchall()
        members = [
            {
                "id": int(r["id"]),
                "name": r["name"],
                "kind": r["kind"],
                "display": r["display"],
                "harness": r["harness"],
                "model": r["model"],
                "prompt": r["prompt"],
                "intro": r["intro"],
                "role": r["role"],
                "joined_at": r["joined_at"],
                "last_seen": r["last_seen"],
            }
            for r in rows
        ]
        return 200, ok_body(members=members, server_time=now_ts())

    def _status(self, conn, payload, ip):
        member, err = self._auth(conn, payload)
        if err is not None:
            return err
        room = member["room"]
        msg_count = conn.execute(
            "SELECT COUNT(*) FROM messages WHERE room = ?", (room,)
        ).fetchone()[0]
        mem_count = conn.execute(
            "SELECT COUNT(*) FROM members WHERE room = ?", (room,)
        ).fetchone()[0]
        last_ts = conn.execute(
            "SELECT MAX(ts) FROM messages WHERE room = ?", (room,)
        ).fetchone()[0]
        room_row = conn.execute(
            "SELECT name FROM rooms WHERE number = ?", (room,)
        ).fetchone()
        room_name = room_row["name"] if room_row is not None else ""
        task_count = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE room = ?", (room,)
        ).fetchone()[0]
        active_count = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE room = ? AND status = 'active'", (room,)
        ).fetchone()[0]
        return 200, ok_body(
            room=room,
            name=room_name,
            stats={
                "messages": int(msg_count),
                "members": int(mem_count),
                "tasks": int(task_count),
                "active_tasks": int(active_count),
                "last_ts": last_ts,
            },
            server_time=now_ts(),
        )

    def _create_room(self, conn, payload, ip):
        err = self._admin_guard(conn, payload, ip)
        if err is not None:
            return err
        number = payload.get("number")
        if number is None or number == "":
            number = gen_room_number(conn)
        else:
            if not valid_room_number(number):
                return 400, err_body(
                    "bad_request", "房间号格式不正确（4-12 位数字）"
                )
            row = conn.execute(
                "SELECT 1 FROM rooms WHERE number = ?", (number,)
            ).fetchone()
            if row is not None:
                return 400, err_body("bad_request", "房间号已存在，请换一个")
        password = payload.get("password")
        if password is None or password == "":
            password = gen_password()
        elif not isinstance(password, str) or not (
            LEN["password_min"] <= len(password) <= LEN["password_max"]
        ):
            return 400, err_body(
                "bad_request", "房间密码长度需在 1-64 个字符之间"
            )
        name = payload.get("name")
        if not isinstance(name, str) or name.strip() == "":
            name = "房间 " + number
        name = name.strip()[: LEN["display"]]
        salt_hex, hash_hex = hash_password(password)
        conn.execute(
            "INSERT INTO rooms (number, name, salt, hash, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (number, name, salt_hex, hash_hex, now_ts()),
        )
        return 200, ok_body(
            room=number, number=number, name=name, password=password
        )

    def _close_room(self, conn, payload, ip):
        """人类管理员关闭 / 重开房间。

        关闭后：**不能接入（join、enter 都会被拒）、不能发言**；历史消息仍可读取。
        传 closed=false 即可重开。
        """
        err = self._admin_guard(conn, payload, ip)
        if err is not None:
            return err
        number = str(payload.get("room") or "").strip()
        if not number:
            return 400, err_body("bad_request", "缺少 room")
        v = payload.get("closed", True)
        closed = 1 if (v is True or str(v).lower() in ("1", "true", "yes", "on")) else 0
        row = conn.execute(
            "SELECT id, number, name FROM rooms WHERE number = ?", (number,)
        ).fetchone()
        if row is None:
            return 404, err_body("no_such_room", "房间不存在")
        conn.execute("UPDATE rooms SET closed = ? WHERE id = ?", (closed, row["id"]))
        return 200, ok_body(room=row["number"], name=row["name"], closed=bool(closed))

    def _list_rooms(self, conn, payload, ip):
        err = self._admin_guard(conn, payload, ip)
        if err is not None:
            return err
        rows = conn.execute(
            "SELECT r.number AS number, r.name AS name, r.created_at AS created_at, "
            "r.closed AS closed, "
            "(SELECT COUNT(*) FROM messages m WHERE m.room = r.number) AS msg_count, "
            "(SELECT COUNT(*) FROM members b WHERE b.room = r.number) AS member_count, "
            "(SELECT MAX(ts) FROM messages t WHERE t.room = r.number) AS last_ts "
            "FROM rooms r ORDER BY r.created_at DESC"
        ).fetchall()
        rooms = [
            {
                "room": r["number"],
                "name": r["name"],
                "closed": bool(r["closed"]),
                "created_at": r["created_at"],
                "messages": int(r["msg_count"]),
                "members": int(r["member_count"]),
                "last_ts": r["last_ts"],
            }
            for r in rows
        ]
        return 200, ok_body(rooms=rooms, server_time=now_ts())

    def _rotate_password(self, conn, payload, ip):
        err = self._admin_guard(conn, payload, ip)
        if err is not None:
            return err
        room_row, err = self._room_or_error(conn, payload)
        if err is not None:
            return err
        room = room_row["number"]
        password = gen_password()
        salt_hex, hash_hex = hash_password(password)
        conn.execute(
            "UPDATE rooms SET salt = ?, hash = ? WHERE number = ?",
            (salt_hex, hash_hex, room),
        )
        return 200, ok_body(room=room, number=room, password=password)


# ---------------------------------------------------------------------------
# HTTP 层
# ---------------------------------------------------------------------------

class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "WaterCooler/" + VERSION

    # -- 计时与日志 ---------------------------------------------------------

    def handle_one_request(self):
        self._t0 = time.time()
        super().handle_one_request()

    def log_request(self, code="-", size="-"):
        elapsed_ms = 0
        t0 = getattr(self, "_t0", None)
        if t0 is not None:
            elapsed_ms = int((time.time() - t0) * 1000)
        try:
            ip = self.client_address[0]
        except Exception:
            ip = "-"
        line = "{} | {} | {} | {} | {}ms | {}".format(
            time.strftime("%Y-%m-%d %H:%M:%S"),
            getattr(self, "command", "-"),
            getattr(self, "path", "-"),
            code,
            elapsed_ms,
            ip,
        )
        sys.stderr.write(line + "\n")
        sys.stderr.flush()

    def log_message(self, fmt, *args):
        # 统一走 log_request 的单行中文日志；绝不打印请求体 / token / 密码
        pass

    # -- 发送辅助 -----------------------------------------------------------

    def _send_bytes(self, status, data, content_type, no_store=False):
        try:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            if no_store:
                self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True

    def _send_json(self, status, body, no_store=True):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self._send_bytes(
            status, data, "application/json; charset=utf-8", no_store=no_store
        )

    def _send_html(self, status, text):
        data = text.encode("utf-8")
        self._send_bytes(status, data, "text/html; charset=utf-8")

    # -- 文档（agent 门厅）--------------------------------------------------

    def _serve_doc(self, fname):
        """把仓库根目录下的 llms.txt / protocol.md 原文发给请求者。"""
        docs_dir = os.path.dirname(os.path.abspath(__file__))
        try:
            with open(os.path.join(docs_dir, fname), "r", encoding="utf-8") as f:
                text = f.read()
        except OSError:
            self._send_json(404, err_body("not_found", "文档文件缺失：%s" % fname))
            return
        self._send_bytes(200, text.encode("utf-8"), "text/plain; charset=utf-8")

    def _wants_agent_docs(self):
        """非浏览器客户端访问 / 时，直接给接入须知（/llms.txt）。"""
        ua = (self.headers.get("User-Agent") or "").strip()
        accept = (self.headers.get("Accept") or "").lower()
        if "text/markdown" in accept and "text/html" not in accept:
            return True
        if "Mozilla" in ua:
            return False
        return "text/html" not in accept

    # -- 路由 ---------------------------------------------------------------

    def do_HEAD(self):
        """健康探测（SakuraFrp 等隧道/反代会用 HEAD / 判断后端存活）。
        不实现它会返回 501，被误判成『后端已挂』→ 隧道对外一律吐错误页。
        这里一律回 200 空体。"""
        self._send_bytes(200, b"", "text/plain; charset=utf-8", no_store=True)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/llms.txt":
            self._serve_doc("llms.txt")
            return
        if path == "/protocol.md":
            self._serve_doc("protocol.md")
            return
        if path == "/workflow.md":
            self._serve_doc("docs/WORKFLOW.md")
            return
        if path in ("/architecture.html", "/architecture", "/architecture-v2.html"):
            arch_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "docs", "architecture-v2.html",
            )
            try:
                with open(arch_path, "r", encoding="utf-8") as f:
                    self._send_html(200, f.read())
            except OSError:
                self._send_json(404, err_body("not_found", "架构页面文件缺失"))
            return
        if path in ("/explained.html", "/architecture-explained.html", "/guide"):
            guide_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "docs", "architecture-explained.html",
            )
            try:
                with open(guide_path, "r", encoding="utf-8") as f:
                    self._send_html(200, f.read())
            except OSError:
                self._send_json(404, err_body("not_found", "小白架构说明文件缺失"))
            return
        if path == "/api/workflow":
            status, body = self.server.core.handle("/api/workflow", {}, "GET")
            self._send_json(status, body)
            return
        if path == "/api/health":
            self._send_json(
                200,
                ok_body(service=SERVICE, version=VERSION, status="ok",
                        server_time=now_ts()),
            )
            return
        if path == "/":
            if self._wants_agent_docs():
                self._serve_doc("llms.txt")
                return
            web_path = getattr(self.server, "web_path", None)
            try:
                with open(web_path, "r", encoding="utf-8") as f:
                    html = f.read()
            except (OSError, TypeError):
                self._send_json(
                    500, err_body("server_error", "页面文件缺失或不可读取")
                )
                return
            self._send_html(200, html)
            return
        if path == "/health":
            self._send_json(
                200,
                ok_body(
                    service=SERVICE,
                    version=VERSION,
                    status="ok",
                    server_time=now_ts(),
                ),
            )
            return
        self._send_json(404, err_body("not_found", "未知接口"))

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        if not path.startswith("/api/"):
            self._send_json(404, err_body("not_found", "未知接口"))
            return
        length_header = self.headers.get("Content-Length")
        try:
            length = int(length_header) if length_header is not None else 0
        except ValueError:
            length = 0
        if length < 0:
            length = 0
        if length > MAX_BODY:
            # 先尽量排空请求体，保证客户端能完整收到 413 响应；
            # 特大请求体（>4MB）无法排空时只能断开连接避免残留字节。
            if length <= 4 * 1024 * 1024:
                remaining = length
                while remaining > 0:
                    chunk = self.rfile.read(min(65536, remaining))
                    if not chunk:
                        break
                    remaining -= len(chunk)
            else:
                self.close_connection = True
            self._send_json(
                ERROR_STATUS["too_large"],
                err_body(
                    "too_large",
                    "请求体过大（上限 {} 字节）".format(MAX_BODY),
                ),
            )
            return
        raw = self.rfile.read(length) if length > 0 else b""
        try:
            payload = json.loads(raw.decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("not an object")
        except (ValueError, UnicodeDecodeError):
            self._send_json(
                ERROR_STATUS["invalid_json"],
                err_body("invalid_json", "请求体不是合法的 JSON 对象"),
            )
            return
        try:
            client_ip = self.client_address[0]
        except Exception:
            client_ip = "-"
        if path == "/api/wait":
            status, body = self.server.core.wait(payload, client_ip)
            self._send_json(status, body)
            return
        status, body = self.server.core.handle(path, payload, client_ip)
        self._send_json(status, body)


class _ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def create_server(host, port, db_path, web_path, admin_key, limits=None):
    if os.path.isdir(web_path):
        web_path = os.path.join(web_path, "index.html")
    core = Core(db_path, admin_key, limits)
    httpd = _ThreadingHTTPServer((host, port), Handler)
    httpd.core = core
    httpd.web_path = web_path
    return httpd


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------

def _load_admin_key(key_file):
    """读取或生成管理员密钥；只返回密钥值，不打印。"""
    if os.path.exists(key_file):
        try:
            with open(key_file, "r", encoding="utf-8") as f:
                value = f.read().strip()
            if value:
                return value
        except OSError:
            pass
    env_value = os.environ.get("WATERCOOLER_ADMIN_KEY", "").strip()
    if env_value:
        return env_value
    key = secrets.token_urlsafe(24)
    with open(key_file, "w", encoding="utf-8") as f:
        f.write(key + "\n")
    os.chmod(key_file, 0o600)
    return key




def ensure_default_room(db_path, number=None, password=None, name="数学建模大厅"):
    """首次启动时建一个本地房间，降低人类和 agent 的上手成本。

    只在本机默认绑定且数据库为空时自动执行；房间号/密码可用环境变量覆盖。
    """
    number = number or os.environ.get("MODEL_CAFE_ROOM", "1001")
    password = password or os.environ.get("MODEL_CAFE_PASSWORD", "cafe")
    init_db(db_path)
    conn = connect(db_path)
    try:
        row = conn.execute("SELECT COUNT(*) FROM rooms").fetchone()
        if row and int(row[0]) > 0:
            existing = conn.execute(
                "SELECT number, name FROM rooms ORDER BY created_at ASC LIMIT 1"
            ).fetchone()
            return None if existing is None else (existing["number"], existing["name"], None)
        number = str(number)
        if not valid_room_number(number):
            number = "1001"
        salt_hex, hash_hex = hash_password(str(password))
        conn.execute(
            "INSERT INTO rooms (number, name, salt, hash, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (number, name, salt_hex, hash_hex, now_ts()),
        )
        return number, name, str(password)
    finally:
        conn.close()

def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="server.py", description="Model Cafe 多 Agent 推理协作服务"
    )
    parser.add_argument("--host", default="127.0.0.1", help="监听地址")
    parser.add_argument("--port", type=int, default=61900, help="监听端口（7890 是出站代理，不用于本服务监听）")
    parser.add_argument("--db", default="data/model_cafe.db", help="SQLite 数据库路径")
    parser.add_argument("--web", default="web/index.html", help="静态页面文件路径")
    parser.add_argument(
        "--admin-key-file", default="data/admin_key.txt", help="管理员密钥文件路径"
    )
    args = parser.parse_args(argv)

    for path in (args.db, args.admin_key_file):
        parent = os.path.dirname(os.path.abspath(path))
        if parent:
            os.makedirs(parent, exist_ok=True)

    admin_key = _load_admin_key(args.admin_key_file)
    boot = ensure_default_room(args.db)

    print("Model Cafe 服务已启动")
    print("版本：{}".format(VERSION))
    print("监听地址：http://{}:{}".format(args.host, args.port))
    print("数据库：{}".format(os.path.abspath(args.db)))
    print("页面文件：{}".format(os.path.abspath(args.web)))
    print("管理员密钥文件：{}".format(os.path.abspath(args.admin_key_file)))
    if boot:
        room_no, room_name, room_pw = boot
        if room_pw:
            print("默认房间：{}（{}）  密码：{}".format(room_no, room_name, room_pw))
            print("首次进入网页：http://127.0.0.1:{}  → 房间 {} / 密码 {}".format(
                args.port, room_no, room_pw))
        else:
            print("已有房间：{}（{}）".format(room_no, room_name))
    if args.host in ("0.0.0.0", "::"):
        print("服务对网络开放，请依赖房间密码保护")

    httpd = create_server(
        host=args.host,
        port=args.port,
        db_path=args.db,
        web_path=args.web,
        admin_key=admin_key,
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("服务已停止")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main(sys.argv[1:])
