#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 outbox 验收测试（契约第 8.5 节）。

运行：python3 tests/test_m4_outbox.py

用一个标准库 http.server 起的 stub 当 Model Cafe：
- 第一次 contribute 请求把内容落进内存后**故意不回响应**（让客户端超时）；
- 第二次起正常回。

覆盖：超时后 read-back 查到并 ack 且写入次数恰好是 1、正常一次成功、
4xx 不重试、read-back 也失败进 sync_unknown 且不重发。

所有产物落在临时目录，不往工作区里写运行产物。
"""

import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.events import EventStore  # noqa: E402
from sync.outbox import Outbox  # noqa: E402
from sync.transport import (  # noqa: E402
    HttpTransport,
    TransportError,
    TransportTimeout,
)

TOKEN = "test-token-not-a-secret"

# 客户端超时：stub 会睡 2 秒不回响应，客户端 0.5 秒就放弃。
CLIENT_TIMEOUT = 0.5
HANG_SECONDS = 2.0


class StubState:
    """stub 的记忆：收到的写请求与贡献。"""

    def __init__(self):
        self.contributions = []
        self.write_count = 0
        self.get_count = 0
        self.advance_count = 0
        self.artifact_count = 0
        self.drop_first_write = False
        self.always_hang = False
        self.get_empty = False
        self.get_status = 200
        self.contribute_status = 200
        self.hang_seconds = HANG_SECONDS
        self.requests = []


class StubHandler(BaseHTTPRequestHandler):
    """Model Cafe 的最小 stub。"""

    protocol_version = "HTTP/1.1"

    def log_message(self, *args, **kwargs):  # 静音
        pass

    # ---------- 内部 ----------

    def _read_body(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        try:
            return json.loads(raw.decode("utf-8"))
        except ValueError:
            return {}

    def _respond(self, status, obj):
        data = json.dumps(obj).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError, OSError):
            # 客户端超时后已经断开，写不回去就算了。
            pass

    def do_POST(self):
        stub = self.server.stub
        body = self._read_body()
        stub.requests.append({"path": self.path, "body": body})

        if self.path == "/api/tasks/contribute":
            stub.write_count += 1
            contribution = {
                "id": "c-%d" % stub.write_count,
                "content": body.get("content"),
            }
            stub.contributions.append(contribution)
            if stub.always_hang or (stub.drop_first_write and stub.write_count == 1):
                # 落库了但故意不回响应：客户端只能超时。
                time.sleep(stub.hang_seconds)
                return
            self._respond(
                stub.contribute_status,
                {"ok": True, "contribution": contribution},
            )
            return

        if self.path == "/api/tasks/get":
            stub.get_count += 1
            if stub.get_status != 200:
                self._respond(stub.get_status, {"ok": False, "error": "stub_error"})
                return
            self._respond(
                200,
                {
                    "ok": True,
                    "task": {"id": body.get("task_id")},
                    "contributions": [] if stub.get_empty else stub.contributions,
                },
            )
            return

        if self.path == "/api/tasks/advance":
            stub.advance_count += 1
            self._respond(200, {"ok": True, "stage": "S1.5"})
            return

        if self.path == "/api/tasks/artifact":
            stub.artifact_count += 1
            self._respond(200, {"ok": True, "artifact": {"id": "a-%d" % stub.artifact_count}})
            return

        self._respond(404, {"ok": False, "error": "not_found"})


class StubServer:
    """起一个本地 stub。"""

    def __init__(self, **kwargs):
        self.stub = StubState()
        for key, value in kwargs.items():
            setattr(self.stub, key, value)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), StubHandler)
        self.httpd.stub = self.stub
        self.httpd.daemon_threads = True
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    @property
    def base_url(self):
        host, port = self.httpd.server_address[0], self.httpd.server_address[1]
        return "http://%s:%d" % (host, port)

    def stop(self):
        self.httpd.shutdown()
        self.httpd.server_close()


class OutboxCase(unittest.TestCase):
    """每个用例一个临时 data_dir 与一个 stub。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m4-outbox-")
        self.data_dir = os.path.join(self.tmp, "data")
        self.store = EventStore(self.data_dir)
        self.server = StubServer()
        self.outbox = Outbox(
            self.store,
            base_url=self.server.base_url,
            token=TOKEN,
            transport=HttpTransport(self.server.base_url, TOKEN, timeout=CLIENT_TIMEOUT),
            backoff_base=0.01,
        )

    def tearDown(self):
        try:
            self.server.stop()
        except Exception:
            pass
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---------- 工具 ----------

    def enqueue_contribute(self, run_id="run-1", stage_id="S1", attempt_id="att-1"):
        return self.outbox.enqueue(
            "contribute",
            {
                "task_id": "T-STUB-1",
                "stage": "S1",
                "kind": "proposal",
                "role": "advisor",
                "content": {"title": "稀疏分层 + 稳健优化", "approach": "候选方案"},
            },
            run_id=run_id,
            stage_id=stage_id,
            attempt_id=attempt_id,
        )

    def report(self, label, op_id):
        """把 stub 的计数与 outbox 状态原样打出来，方便验收时核对。"""
        row = self.outbox.get(op_id)
        print(
            "[stub] %s: write_count=%d get_count=%d state=%s receipt=%s"
            % (
                label,
                self.server.stub.write_count,
                self.server.stub.get_count,
                row["state"] if row else None,
                row["receipt"] if row else None,
            )
        )

    def event_types(self):
        return [event.type for event in self.store.read()]

    # ---------- 契约 8.5：超时后不重复提交 ----------

    def test_timeout_then_readback_acks_with_single_write(self):
        """第一次落库后不回响应（客户端超时）→ read-back 查到 → ack，写入次数恰好 1。"""
        self.server.stub.drop_first_write = True
        op_id = self.enqueue_contribute()

        summary = self.outbox.flush()
        row = self.outbox.get(op_id)

        self.assertEqual(row["state"], "ack", "超时后 read-back 查到，应该 ack")
        self.assertEqual(row["receipt"], "c-1")
        self.assertEqual(summary["ack"], 1)

        # 关键断言：stub 收到的写入次数恰好是 1。
        self.assertEqual(
            self.server.stub.write_count,
            1,
            "stub 收到的写入次数不是 1：%d" % self.server.stub.write_count,
        )
        self.report("超时→read-back→ack", op_id)

        # read-back 确实被调用过。
        self.assertGreaterEqual(self.server.stub.get_count, 1, "read-back 没被调用")
        get_paths = [r["path"] for r in self.server.stub.requests]
        self.assertIn("/api/tasks/get", get_paths)

        # 幂等线索进了贡献内容。
        content = self.server.stub.contributions[0]["content"]
        self.assertEqual(content["platform_op"]["op_id"], op_id)
        self.assertEqual(content["platform_op"]["run_id"], "run-1")
        self.assertEqual(content["platform_op"]["stage_id"], "S1")
        self.assertEqual(content["platform_op"]["attempt_id"], "att-1")

        # 事件齐了。
        types = self.event_types()
        self.assertIn("outbox.enqueued", types)
        self.assertIn("outbox.ack", types)

    # ---------- 正常一次成功 ----------

    def test_normal_single_send_acks(self):
        op_id = self.enqueue_contribute()
        summary = self.outbox.flush()
        row = self.outbox.get(op_id)

        self.assertEqual(row["state"], "ack")
        self.assertEqual(row["receipt"], "c-1")
        self.assertEqual(summary["ack"], 1)
        self.assertEqual(self.server.stub.write_count, 1)
        self.report("正常一次成功", op_id)

    # ---------- 4xx 不重试 ----------

    def test_4xx_fails_without_retry(self):
        self.server.stub.contribute_status = 400
        op_id = self.enqueue_contribute()
        summary = self.outbox.flush()
        row = self.outbox.get(op_id)

        self.assertEqual(row["state"], "failed")
        self.assertIn("400", row["last_error"])
        self.assertEqual(summary["failed"], 1)

        # 再 flush 一次也不能重发。
        self.outbox.flush()
        self.assertEqual(
            self.server.stub.write_count,
            1,
            "4xx 之后不该重发，写入次数是 %d" % self.server.stub.write_count,
        )
        self.assertEqual(self.server.stub.get_count, 0, "4xx 不该触发 read-back")
        self.report("4xx 不重试", op_id)
        self.assertIn("outbox.failed", self.event_types())

    # ---------- read-back 也失败 → sync_unknown，不重发 ----------

    def test_readback_failure_goes_sync_unknown_without_resend(self):
        self.server.stub.drop_first_write = True
        self.server.stub.get_status = 500
        op_id = self.enqueue_contribute()

        summary = self.outbox.flush()
        row = self.outbox.get(op_id)

        self.assertEqual(row["state"], "sync_unknown")
        self.assertEqual(summary["sync_unknown"], 1)
        self.assertGreaterEqual(self.server.stub.get_count, 1, "read-back 没过")

        # 不重发。
        self.assertEqual(
            self.server.stub.write_count,
            1,
            "read-back 也失败时不该重发，写入次数是 %d" % self.server.stub.write_count,
        )
        # 下一轮 flush 也不该动它。
        self.outbox.flush()
        self.assertEqual(self.server.stub.write_count, 1)
        self.assertEqual(self.outbox.get(op_id)["state"], "sync_unknown")
        self.report("read-back 失败 → sync_unknown", op_id)
        self.assertIn("outbox.sync_unknown", self.event_types())

    # ---------- read-back 成功但没查到 → 重发一次 ----------

    def test_readback_miss_resends_once(self):
        self.server.stub.drop_first_write = True
        self.server.stub.get_empty = True
        op_id = self.enqueue_contribute()

        summary = self.outbox.flush()
        row = self.outbox.get(op_id)

        self.assertEqual(row["state"], "ack")
        self.assertEqual(row["receipt"], "c-2")
        self.assertEqual(summary["ack"], 1)
        self.assertEqual(self.server.stub.write_count, 2, "应该只重发一次")
        self.report("read-back 未命中 → 重发一次", op_id)

    # ---------- 429 退避重试，上限 3 ----------

    def test_429_retries_up_to_three_times_then_fails(self):
        self.server.stub.contribute_status = 429
        op_id = self.enqueue_contribute()
        summary = self.outbox.flush()
        row = self.outbox.get(op_id)

        self.assertEqual(row["state"], "failed")
        self.assertEqual(self.server.stub.write_count, 3, "429 最多试 3 次")
        self.assertEqual(summary["failed"], 1)
        self.report("429 退避重试", op_id)

    # ---------- 连续超时重发的总上限（T5 接线时补）----------

    def test_consecutive_timeouts_go_sync_unknown_after_limit(self):
        """连续超时重发超过上限（3 次）就转 sync_unknown，不再停在 pending。"""
        # 每次写请求都落库但不回响应（客户端超时），read-back 又查不到。
        self.server.stub.always_hang = True
        self.server.stub.get_empty = True
        op_id = self.enqueue_contribute()

        first = self.outbox.flush()
        row = self.outbox.get(op_id)
        self.assertEqual(row["state"], "pending", "超时次数还没到上限")
        self.assertEqual(first["pending"], 1)
        self.assertEqual(self.server.stub.write_count, 2, "一轮 flush 最多两次超时发送")

        second = self.outbox.flush()
        row = self.outbox.get(op_id)
        self.assertEqual(row["state"], "sync_unknown", "超过上限要转 sync_unknown")
        self.assertEqual(second["sync_unknown"], 1)
        self.assertEqual(
            self.server.stub.write_count,
            3,
            "累计超时发送 3 次后不再重发，实际是 %d 次" % self.server.stub.write_count,
        )
        self.assertIn("outbox.sync_unknown", self.event_types())

        # 终态不再被动。
        self.outbox.flush()
        self.assertEqual(self.outbox.get(op_id)["state"], "sync_unknown")
        self.assertEqual(self.server.stub.write_count, 3)
        self.report("连续超时 → sync_unknown", op_id)
    # ---------- 入队：同库同事务 + 幂等线索 ----------

    def test_enqueue_writes_row_and_event_in_one_store(self):
        op_id = self.enqueue_contribute()
        row = self.outbox.get(op_id)

        self.assertEqual(row["state"], "pending")
        self.assertEqual(row["kind"], "contribute")
        self.assertEqual(row["run_id"], "run-1")
        self.assertEqual(row["attempts"], 0)

        # 表与事件在同一个库里。
        db_path = os.path.join(self.data_dir, "platform.db")
        self.assertTrue(os.path.exists(db_path))

        events = [e for e in self.store.read() if e.type == "outbox.enqueued"]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].payload["op_id"], op_id)
        self.assertEqual(events[0].run_id, "run-1")

        # payload 里带了幂等线索（不落 token）。
        body = json.loads(row["payload"])
        self.assertEqual(body["content"]["platform_op"]["op_id"], op_id)
        self.assertNotIn("token", body)

    def test_enqueue_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            self.outbox.enqueue("nope", {"task_id": "T-1"}, run_id="run-1")



# --------------------------------------------------------------------------
# 读回形状：真实服务端与旧 stub 的差异（T5c 修复）
# --------------------------------------------------------------------------
class _ShapeTransport:
    """按预设形状回应的假传输层。

    write_response：写请求的响应；readbacks：读回响应依次取出。
    元素是异常实例时直接抛出。
    """

    def __init__(self, write_response=None, readbacks=()):
        self.write_response = write_response
        self.readbacks = list(readbacks)
        self.writes = 0
        self.gets = 0

    def post(self, path, body):
        if path == "/api/tasks/get":
            self.gets += 1
            item = self.readbacks.pop(0) if self.readbacks else {}
            if isinstance(item, Exception):
                raise item
            return item
        self.writes += 1
        if isinstance(self.write_response, Exception):
            raise self.write_response
        return self.write_response


class ReadbackShapeCase(unittest.TestCase):
    """读回要解包 task、回执要认整数、产物按内容特征匹配、列表缺失即挂起。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m4-shape-")
        self.data_dir = os.path.join(self.tmp, "data")
        self.store = EventStore(self.data_dir)
        self.transport = None

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_outbox(self, transport):
        self.transport = transport
        return Outbox(
            self.store,
            base_url="http://127.0.0.1:61900",
            token=TOKEN,
            transport=transport,
            sleeper=lambda _s: None,
        )

    def enqueue_contribute(self, box, op_content=None):
        return box.enqueue(
            "contribute",
            {
                "task_id": "T-STUB-1",
                "stage": "S1",
                "kind": "note",
                "role": "advisor",
                "content": op_content or {"title": "候选方案"},
            },
            run_id="run-shape",
            stage_id="stg_shape",
            attempt_id="att_shape",
        )

    def enqueue_artifact(self, box):
        return box.enqueue(
            "artifact",
            {
                "task_id": "T-STUB-1",
                "name": "plan.md",
                "kind": "file",
                "sha256": "a" * 64,
                "size": 12,
                "content": "抽查产物",
            },
            run_id="run-shape",
            stage_id="stg_shape",
            attempt_id="att_shape",
        )

    def event_types(self):
        return [event.type for event in self.store.read()]

    # ---- 整数回执 ----

    def test_int_contribution_id_becomes_receipt(self):
        """真实服务端回的是整数 contribution_id：照样要 ack。"""
        transport = _ShapeTransport(write_response={"ok": True, "contribution_id": 42})
        box = self.make_outbox(transport)
        op_id = self.enqueue_contribute(box)

        box.flush()
        row = box.get(op_id)
        self.assertEqual(row["state"], "ack")
        self.assertEqual(row["receipt"], "42")
        self.assertEqual(transport.writes, 1)

    def test_int_artifact_id_becomes_receipt(self):
        """产物端点回的是整数 artifact.id：照样要 ack。"""
        transport = _ShapeTransport(write_response={"ok": True, "artifact": {"id": 7}})
        box = self.make_outbox(transport)
        op_id = self.enqueue_artifact(box)

        box.flush()
        row = box.get(op_id)
        self.assertEqual(row["state"], "ack")
        self.assertEqual(row["receipt"], "7")

    # ---- 读回解包 task ----

    def test_readback_unwraps_task_contributions(self):
        """贡献列表在 response["task"]["contributions"] 里也能读回。"""
        transport = _ShapeTransport(write_response={"ok": True})
        box = self.make_outbox(transport)
        op_id = self.enqueue_contribute(box)
        box.flush()
        self.assertEqual(box.get(op_id)["state"], "sent")

        op = box.get(op_id)
        clue = json.loads(op["payload"])["content"]["platform_op"]
        transport.readbacks.append(
            {
                "ok": True,
                "task": {
                    "contributions": [
                        {"id": 9, "content": {"platform_op": clue}},
                    ],
                },
            }
        )
        self.assertEqual(box.reconcile(op_id), "ack")
        row = box.get(op_id)
        self.assertEqual(row["state"], "ack")
        self.assertEqual(row["receipt"], "9")

    def test_artifact_readback_matches_by_name_sha256_size(self):
        """产物按 (name, sha256, size) 三项全等读回。"""
        transport = _ShapeTransport(write_response={"ok": True})
        box = self.make_outbox(transport)
        op_id = self.enqueue_artifact(box)
        box.flush()

        transport.readbacks.append(
            {
                "ok": True,
                "task": {
                    "artifacts": [
                        {"id": 5, "name": "plan.md", "sha256": "a" * 64, "size": 12},
                    ],
                },
            }
        )
        self.assertEqual(box.reconcile(op_id), "ack")
        row = box.get(op_id)
        self.assertEqual(row["state"], "ack")
        self.assertEqual(row["receipt"], "5")

    def test_artifact_not_matching_is_pending(self):
        """三项不全等就是没提交：列表在，允许重发（返回 pending）。"""
        transport = _ShapeTransport(write_response={"ok": True})
        box = self.make_outbox(transport)
        op_id = self.enqueue_artifact(box)
        box.flush()

        transport.readbacks.append(
            {
                "ok": True,
                "task": {
                    "artifacts": [
                        {"id": 5, "name": "plan.md", "sha256": "b" * 64, "size": 12},
                    ],
                },
            }
        )
        self.assertEqual(box.reconcile(op_id), "pending")
        self.assertEqual(box.get(op_id)["state"], "sent")

    # ---- 列表缺失即 sync_unknown ----

    def test_missing_contribution_list_goes_sync_unknown_without_resend(self):
        """读回响应里没有贡献列表：证明不了缺席 → sync_unknown，绝不重发。"""
        transport = _ShapeTransport(
            write_response=TransportTimeout("模拟：请求没发出去"),
            readbacks=[{"ok": True, "task": {"id": "T-STUB-1"}}],
        )
        box = self.make_outbox(transport)
        op_id = self.enqueue_contribute(box)

        summary = box.flush()
        row = box.get(op_id)
        self.assertEqual(row["state"], "sync_unknown")
        self.assertEqual(summary["sync_unknown"], 1)
        self.assertEqual(transport.writes, 1, "列表缺失时绝不重发")
        self.assertIn("readback_list_missing", row["last_error"] + json.dumps(
            [e.payload for e in self.store.read() if e.type == "outbox.sync_unknown"]
        ))
        self.assertIn("outbox.sync_unknown", self.event_types())

    def test_missing_artifact_list_goes_sync_unknown_without_resend(self):
        """读回响应里没有产物列表：同样 sync_unknown，不重发。"""
        transport = _ShapeTransport(
            write_response=TransportTimeout("模拟：请求没发出去"),
            readbacks=[{"ok": True, "task": {"id": "T-STUB-1"}}],
        )
        box = self.make_outbox(transport)
        op_id = self.enqueue_artifact(box)

        box.flush()
        row = box.get(op_id)
        self.assertEqual(row["state"], "sync_unknown")
        self.assertEqual(transport.writes, 1, "列表缺失时绝不重发")

    def test_empty_list_counts_as_proven_absent(self):
        """列表在但为空 → 证明确实没提交，允许重发（不是 sync_unknown）。"""
        transport = _ShapeTransport(
            write_response=TransportTimeout("模拟：请求没发出去"),
            readbacks=[
                {"ok": True, "task": {"contributions": [], "artifacts": []}},
                {"ok": True, "task": {"contributions": [], "artifacts": []}},
            ],
        )
        box = self.make_outbox(transport)
        op_id = self.enqueue_contribute(box)

        box.flush()
        row = box.get(op_id)
        self.assertEqual(row["state"], "pending")
        self.assertEqual(transport.writes, 2, "列表在且为空 → 允许重发一次")


class TransportCase(unittest.TestCase):
    """传输层的错误分类。"""

    def test_http_error_carries_status_and_body(self):
        server = StubServer()
        try:
            transport = HttpTransport(server.base_url, TOKEN, timeout=2.0)
            with self.assertRaises(TransportError) as ctx:
                transport.post("/api/unknown", {"task_id": "T-1"})
            self.assertEqual(ctx.exception.status, 404)
            self.assertIn("not_found", ctx.exception.body)
            self.assertNotIn(TOKEN, str(ctx.exception))
            self.assertNotIn(TOKEN, ctx.exception.body)
        finally:
            server.stop()

    def test_timeout_is_distinguishable(self):
        server = StubServer(drop_first_write=True)
        try:
            transport = HttpTransport(server.base_url, TOKEN, timeout=CLIENT_TIMEOUT)
            with self.assertRaises(TransportTimeout) as ctx:
                transport.post("/api/tasks/contribute", {"task_id": "T-1"})
            self.assertNotIn(TOKEN, str(ctx.exception))
        finally:
            server.stop()

    def test_urlerror_with_timeout_reason_is_timeout(self):
        import socket
        from sync import transport as transport_mod

        class BoomOpener:
            def open(self, request, timeout=None):
                raise urllib.error.URLError(socket.timeout("timed out"))

        original = transport_mod._OPENER
        transport_mod._OPENER = BoomOpener()
        try:
            transport = HttpTransport("http://127.0.0.1:1", TOKEN, timeout=1.0)
            with self.assertRaises(TransportTimeout):
                transport.post("/api/tasks/get", {"task_id": "T-1"})
        finally:
            transport_mod._OPENER = original

    def test_connection_error_is_plain_transport_error(self):
        # 找一个没人监听的端口：连接被拒，不是超时。
        import socket

        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()

        transport = HttpTransport("http://127.0.0.1:%d" % port, TOKEN, timeout=1.0)
        with self.assertRaises(TransportError) as ctx:
            transport.post("/api/tasks/get", {"task_id": "T-1"})
        self.assertNotIsInstance(ctx.exception, TransportTimeout)
        self.assertIsNone(ctx.exception.status)


if __name__ == "__main__":
    unittest.main(verbosity=2)
