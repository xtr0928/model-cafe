#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T3 进程宿主与 JSON-RPC 对端验收测试。

运行：python3 tests/test_proc.py

假 harness 一律用 sys.executable 加 -c 加 argv 数组启动，不拼 shell；
所有运行产物都落在临时目录里。
"""

import json
import os
import queue
import sys
import tempfile
import threading
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from host.jsonrpc import ErrorCategory, Peer, PlatformError  # noqa: E402
from host.proc import SENTINEL, ProcExit, ProcHost  # noqa: E402


NL = chr(10)

# --------------------------------------------------------------------- 假 harness

# 狂写 20000 行 stderr 之后才回帧：验证 stdout 与 stderr 并发读，管道写满也不假死。
SCRIPT_STDERR_FLOOD = r"""
import sys, json
for i in range(20000):
    sys.stderr.write("stderr line %d" % i + chr(10))
sys.stderr.flush()
while True:
    line = sys.stdin.readline()
    if not line:
        break
    line = line.strip()
    if not line:
        continue
    msg = json.loads(line)
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg.get("id"),
                                 "result": {"echo": msg.get("params")}}) + chr(10))
    sys.stdout.flush()
"""

# stdout 先写一行非 JSON，再写一帧合法 JSON。
SCRIPT_NON_JSON = r"""
import sys, json
sys.stdout.write("this is not a json frame" + chr(10))
sys.stdout.write(json.dumps({"jsonrpc": "2.0", "method": "hello", "params": {"x": 1}}) + chr(10))
sys.stdout.flush()
sys.exit(0)
"""

# stdout 只写一个超大帧。
SCRIPT_BIG_FRAME = r"""
import sys
sys.stdout.write("x" * 200000 + chr(10))
sys.stdout.flush()
sys.exit(0)
"""

# 父进程 fork 一个孙进程（同一进程组），父子都一直睡。
SCRIPT_PROCESS_GROUP = r"""
import sys, os, json, time
tick = sys.argv[1]
pid = os.fork()
if pid == 0:
    # 孙进程：不断往心跳文件里写，进程组被杀掉就该停写。
    while True:
        with open(tick, "a") as fh:
            fh.write("tick" + chr(10))
        time.sleep(0.1)
else:
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "method": "ready",
                                 "params": {"grandchild": pid}}) + chr(10))
    sys.stdout.flush()
    while True:
        time.sleep(0.2)
"""

# 自己退出，退出码 7。
SCRIPT_EXIT_7 = r"""
import sys
sys.exit(7)
"""

# 什么都不输出就睡着：触发 start_timeout。
SCRIPT_SILENT = r"""
import time
time.sleep(120)
"""

# 只发一条通知就睡着：触发 first_event_timeout（第一帧到握手响应）。
SCRIPT_NOTIFY_ONLY = r"""
import sys, json, time
sys.stdout.write(json.dumps({"jsonrpc": "2.0", "method": "hello", "params": {}}) + chr(10))
sys.stdout.flush()
time.sleep(120)
"""

# JSON-RPC 对端用的 harness。
SCRIPT_PEER = r"""
import sys, json

def send(obj):
    sys.stdout.write(json.dumps(obj) + chr(10))
    sys.stdout.flush()

def read_msg():
    line = sys.stdin.readline()
    if not line:
        return None
    line = line.strip()
    if not line:
        return None
    return json.loads(line)

while True:
    msg = read_msg()
    if msg is None:
        break
    method = msg.get("method")
    params = msg.get("params") or {}
    if method == "echo":
        send({"jsonrpc": "2.0", "id": msg.get("id"), "result": {"echo": params}})
    elif method == "fail":
        send({"jsonrpc": "2.0", "id": msg.get("id"),
              "error": {"code": params.get("code", -32000),
                        "message": params.get("message", "boom")}})
    elif method == "hang":
        pass
    elif method == "notify":
        send({"jsonrpc": "2.0", "method": "harness/notify", "params": {"n": params.get("n", 1)}})
    elif method == "reverse":
        send({"jsonrpc": "2.0", "id": 4242, "method": "platform/ask", "params": {"q": "ping"}})
        resp = read_msg()
        send({"jsonrpc": "2.0", "method": "harness/reverse_result", "params": {"response": resp}})
        send({"jsonrpc": "2.0", "id": msg.get("id"), "result": {"reverse": resp}})
    elif method == "reverse_boom":
        send({"jsonrpc": "2.0", "id": 4343, "method": "platform/boom"})
        resp = read_msg()
        send({"jsonrpc": "2.0", "method": "harness/reverse_result", "params": {"response": resp}})
        send({"jsonrpc": "2.0", "id": msg.get("id"), "result": {"reverse": resp}})
    elif method == "die":
        sys.exit(3)
    else:
        send({"jsonrpc": "2.0", "id": msg.get("id"),
              "error": {"code": -32601, "message": "method not found"}})
"""


def child_env():
    """给子进程的显式 env。"""
    return {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": os.environ.get("HOME", "/tmp"),
        "PYTHONUNBUFFERED": "1",
        "PYTHONIOENCODING": "utf-8",
    }


def make_argv(script, *args):
    """参数数组启动，不拼 shell。"""
    return [sys.executable, "-c", script, *[str(a) for a in args]]


def drain(host, limit=200, timeout=10.0):
    """把 frames 队列里的东西取出来，遇到哨兵就停。"""
    out = []
    while len(out) < limit:
        try:
            frame = host.frames.get(timeout=timeout)
        except queue.Empty:
            break
        out.append(frame)
        if frame is SENTINEL:
            break
    return out


class HostTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="cafe-host-")
        self.cwd = self.tmp.name
        self.hosts = []

    def tearDown(self):
        for host in self.hosts:
            try:
                host.close()
            except Exception:
                pass
        self.tmp.cleanup()

    def make_host(self, script, *args, **kwargs):
        kwargs.setdefault("cwd", self.cwd)
        kwargs.setdefault("env", child_env())
        host = ProcHost(make_argv(script, *args), **kwargs)
        self.hosts.append(host)
        return host


class ProcHostTest(HostTestCase):
    def test_start_send_and_frame_while_stderr_floods(self):
        """1. 启动、send、收到帧；狂写 stderr 不假死。"""
        host = self.make_host(SCRIPT_STDERR_FLOOD)
        host.start()
        host.send({"jsonrpc": "2.0", "id": 1, "method": "echo", "params": {"a": 1}})

        try:
            frame = host.frames.get(timeout=60)
        except queue.Empty:
            self.fail("60 秒内没收到帧，疑似管道写满造成假死")
        self.assertIsInstance(frame, dict)
        self.assertEqual(frame["id"], 1)
        self.assertEqual(frame["result"], {"echo": {"a": 1}})
        # stderr 被并发读掉了，尾部留了最近 500 行。
        self.assertEqual(len(host.stderr_tail), 500)
        self.assertEqual(host.stderr_tail[-1], "stderr line 19999")
        self.assertEqual(host.protocol_errors, [])

    def test_non_json_line_goes_to_protocol_errors(self):
        """2. stdout 上的非 JSON 行进 protocol_errors，不进 frames。"""
        host = self.make_host(SCRIPT_NON_JSON)
        host.start()

        frames = drain(host)
        dicts = [f for f in frames if isinstance(f, dict)]
        self.assertEqual(len(dicts), 1)
        self.assertEqual(dicts[0]["method"], "hello")
        self.assertIn(SENTINEL, frames)
        self.assertTrue(host.protocol_errors)
        self.assertIn("this is not a json frame", host.protocol_errors[0])
        self.assertLessEqual(len(host.protocol_errors[0]), 2000)

    def test_oversized_frame_is_protocol_error(self):
        """3. 超过 max_frame_bytes 的帧算协议错误，不解析、不进 frames。"""
        host = self.make_host(SCRIPT_BIG_FRAME, max_frame_bytes=1024)
        host.start()

        frames = drain(host)
        self.assertEqual([f for f in frames if isinstance(f, dict)], [])
        self.assertIn(SENTINEL, frames)
        self.assertEqual(len(host.protocol_errors), 1)
        self.assertIn("frame too large", host.protocol_errors[0])
        self.assertLessEqual(len(host.protocol_errors[0]), 2000)

    def test_terminate_kills_whole_process_group(self):
        """4. terminate 终止整个进程组（含孙进程），close 幂等。"""
        tick = os.path.join(self.cwd, "tick.log")
        host = self.make_host(SCRIPT_PROCESS_GROUP, tick)
        host.start()

        frame = host.frames.get(timeout=30)
        self.assertEqual(frame["method"], "ready")
        grandchild = frame["params"]["grandchild"]

        # 先确认心跳在写。
        time.sleep(0.5)
        size_before = os.path.getsize(tick)
        self.assertGreater(size_before, 0)

        exit_info = host.terminate(grace=5.0)
        self.assertIsInstance(exit_info, ProcExit)
        self.assertIn(exit_info.reason, ("terminated", "killed"))
        self.assertTrue(host.exited)

        # 孙进程也得没了：心跳停写。
        deadline = time.monotonic() + 10.0
        stable = False
        while time.monotonic() < deadline:
            time.sleep(0.4)
            size_now = os.path.getsize(tick)
            if size_now == size_before:
                stable = True
                break
            size_before = size_now
        self.assertTrue(stable, "孙进程还在写心跳，进程组没被整体终止")

        # 孙进程的 pid 最终消失（可能先成僵尸，再被 init 收走）。
        gone = False
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            try:
                os.kill(grandchild, 0)
            except ProcessLookupError:
                gone = True
                break
            time.sleep(0.2)
        self.assertTrue(gone, "孙进程 pid %s 还活着" % grandchild)

        # close 幂等，第二次调用不抛。
        again = host.close()
        self.assertIsInstance(again, ProcExit)
        third = host.close()
        self.assertIsInstance(third, ProcExit)
        self.assertEqual(again.reason, third.reason)

    def test_exit_code_and_sentinel(self):
        """5. 进程自己退出后 frames 里有哨兵，wait_exit 返回退出码。"""
        host = self.make_host(SCRIPT_EXIT_7)
        host.start()

        exit_info = host.wait_exit(timeout=30)
        self.assertEqual(exit_info.code, 7)
        self.assertIsNone(exit_info.signal)
        self.assertEqual(exit_info.reason, "exited")
        self.assertTrue(host.exited)

        frames = drain(host)
        self.assertIn(SENTINEL, frames)

    def test_four_timeouts_are_measured(self):
        """四类超时分别计时：start / first_event / idle。"""
        # 建连超时：进程起来但一直没有帧。
        host = self.make_host(SCRIPT_SILENT, start_timeout=0.5, first_event_timeout=None,
                              idle_timeout=None, total_timeout=None)
        host.start()
        deadline = time.monotonic() + 15.0
        while host.timeout_kind is None and time.monotonic() < deadline:
            time.sleep(0.1)
        self.assertEqual(host.timeout_kind, "start_timeout")
        host.wait_exit(timeout=15)

        # 首轮事件超时：第一帧到了，但一直没等到握手响应。
        host2 = self.make_host(SCRIPT_NOTIFY_ONLY, start_timeout=30.0, first_event_timeout=0.5,
                               idle_timeout=None, total_timeout=None)
        host2.start()
        deadline = time.monotonic() + 15.0
        while host2.timeout_kind is None and time.monotonic() < deadline:
            time.sleep(0.1)
        self.assertEqual(host2.timeout_kind, "first_event_timeout")
        host2.wait_exit(timeout=15)

        # 无事件超时：第一帧之后一直没新帧。
        host3 = self.make_host(SCRIPT_NOTIFY_ONLY, start_timeout=30.0, first_event_timeout=None,
                               idle_timeout=0.5, total_timeout=None)
        host3.start()
        deadline = time.monotonic() + 15.0
        while host3.timeout_kind is None and time.monotonic() < deadline:
            time.sleep(0.1)
        self.assertEqual(host3.timeout_kind, "idle_timeout")
        host3.wait_exit(timeout=15)


class PeerTest(HostTestCase):
    def setUp(self):
        super().setUp()
        self.notifications = []
        self.notification_event = threading.Event()
        self.reverse_result = []
        self.reverse_event = threading.Event()

    def on_notification(self, method, params, frame=None):
        self.notifications.append((method, params))
        if method == "harness/reverse_result":
            self.reverse_result.append(params)
            self.reverse_event.set()
        self.notification_event.set()

    def make_peer(self, **kwargs):
        host = self.make_host(SCRIPT_PEER, start_timeout=30.0, first_event_timeout=30.0,
                              idle_timeout=60.0, total_timeout=300.0)
        host.start()
        peer = Peer(host, on_notification=self.on_notification, **kwargs)
        self.addCleanup(peer.close)
        return host, peer

    def test_request_returns_result(self):
        """6. 正常请求返回 result。"""
        host, peer = self.make_peer()
        result = peer.request("echo", {"a": 1}, timeout=30)
        self.assertEqual(result, {"echo": {"a": 1}})

    def test_response_error_raises_platform_error_with_code(self):
        """6. 响应带 error 时抛 PlatformError，details 里有 code。"""
        host, peer = self.make_peer()

        with self.assertRaises(PlatformError) as ctx:
            peer.request("fail", {"code": -32000, "message": "invalid api key"}, timeout=30)
        err = ctx.exception
        self.assertEqual(err.details["code"], -32000)
        self.assertEqual(err.details["message"], "invalid api key")
        self.assertEqual(err.category, ErrorCategory.AUTH_FAILED)

        with self.assertRaises(PlatformError) as ctx:
            peer.request("fail", {"code": -32601, "message": "method not found"}, timeout=30)
        self.assertEqual(ctx.exception.category, ErrorCategory.PROTOCOL_ERROR)
        self.assertEqual(ctx.exception.details["code"], -32601)

        with self.assertRaises(PlatformError) as ctx:
            peer.request("fail", {"code": -32000, "message": "quota exceeded"}, timeout=30)
        self.assertEqual(ctx.exception.category, ErrorCategory.USAGE_LIMIT)

        with self.assertRaises(PlatformError) as ctx:
            peer.request("fail", {"code": -32000, "message": "something odd"}, timeout=30)
        self.assertEqual(ctx.exception.category, ErrorCategory.MODEL_ERROR)

    def test_request_timeout_raises_timeout(self):
        """6. 请求超时抛 TIMEOUT。"""
        host, peer = self.make_peer()
        started = time.monotonic()
        with self.assertRaises(PlatformError) as ctx:
            peer.request("hang", None, timeout=1.0)
        self.assertEqual(ctx.exception.category, ErrorCategory.TIMEOUT)
        self.assertLess(time.monotonic() - started, 20.0)

    def test_process_exit_raises_process_lost(self):
        """6. 进程退出后抛 PROCESS_LOST。"""
        host, peer = self.make_peer()
        peer.notify("die", None)
        deadline = time.monotonic() + 15.0
        while not host.exited and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertTrue(host.exited)

        with self.assertRaises(PlatformError) as ctx:
            peer.request("echo", {"a": 1}, timeout=5)
        self.assertEqual(ctx.exception.category, ErrorCategory.PROCESS_LOST)

    def test_pending_request_raises_process_lost_when_process_dies(self):
        """进程死掉时，在途请求也要失败成 PROCESS_LOST。"""
        host, peer = self.make_peer()
        box = {}

        def worker():
            try:
                peer.request("hang", None, timeout=30)
            except PlatformError as exc:
                box["error"] = exc

        th = threading.Thread(target=worker, daemon=True)
        th.start()
        time.sleep(0.5)
        peer.notify("die", None)
        th.join(timeout=15)
        self.assertIn("error", box)
        self.assertEqual(box["error"].category, ErrorCategory.PROCESS_LOST)

    def test_notification_goes_to_callback(self):
        """通知交给 on_notification。"""
        host, peer = self.make_peer()
        peer.notify("notify", {"n": 7})
        self.assertTrue(self.notification_event.wait(timeout=15))
        self.assertIn(("harness/notify", {"n": 7}), self.notifications)

    def test_reverse_request_handled_and_answered(self):
        """6. 反向请求交给 on_request，由它 respond。"""
        seen = {}

        def on_request(method, params, rid):
            seen["method"] = method
            seen["params"] = params
            peer.respond(rid, result={"ok": True})

        host = self.make_host(SCRIPT_PEER)
        host.start()
        peer = Peer(host, on_notification=self.on_notification, on_request=on_request)
        self.addCleanup(peer.close)

        peer.request("reverse", None, timeout=30)
        self.assertTrue(self.reverse_event.wait(timeout=15))
        response = self.reverse_result[0]["response"]
        self.assertEqual(seen["method"], "platform/ask")
        self.assertEqual(response["id"], 4242)
        self.assertEqual(response["result"], {"ok": True})

    def test_reverse_request_exception_answers_internal_error(self):
        """6. on_request 抛异常时对端收到 code 为 -32603 的 error。"""

        def on_request(method, params, rid):
            raise RuntimeError("boom")

        host = self.make_host(SCRIPT_PEER)
        host.start()
        peer = Peer(host, on_notification=self.on_notification, on_request=on_request)
        self.addCleanup(peer.close)

        peer.request("reverse_boom", None, timeout=30)
        self.assertTrue(self.reverse_event.wait(timeout=15))
        response = self.reverse_result[0]["response"]
        self.assertEqual(response["id"], 4343)
        self.assertEqual(response["error"]["code"], -32603)

    def test_reverse_request_without_handler_answers_method_not_found(self):
        """没人接管反向请求时回 -32601，不能让对端挂住。"""
        host = self.make_host(SCRIPT_PEER)
        host.start()
        peer = Peer(host, on_notification=self.on_notification)
        self.addCleanup(peer.close)

        peer.request("reverse_boom", None, timeout=30)
        self.assertTrue(self.reverse_event.wait(timeout=15))
        response = self.reverse_result[0]["response"]
        self.assertEqual(response["error"]["code"], -32601)


if __name__ == "__main__":
    unittest.main(verbosity=2)
