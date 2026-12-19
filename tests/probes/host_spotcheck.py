#!/usr/bin/env python3
"""进程宿主与 JSON-RPC 的独立抽查（不采信子代理自己的测试）。"""
import json
import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from host.jsonrpc import Peer  # noqa: E402
from host.proc import ProcHost  # noqa: E402

HARNESS = os.path.join(ROOT, "tests", "probes", "host_harness.py")
problems = []


def new_host(mode, **kw):
    tmp = tempfile.mkdtemp(prefix="cafe-spot-")
    return ProcHost([sys.executable, HARNESS, mode], cwd=tmp, env=dict(os.environ), **kw)


def wait_for(pred, timeout=6.0):
    end = time.time() + timeout
    while time.time() < end:
        if pred():
            return True
        time.sleep(0.05)
    return False


def check(cond, msg):
    if not cond:
        problems.append(msg)


# A/B/C：正常请求、错误响应、超时
h = new_host("echo")
h.start()
peer = Peer(h, request_timeout=10)
try:
    r = peer.request("ping", {})
    check(isinstance(r, dict) and r.get("method") == "ping", "A: ping 应返回 method=ping，实际 %r" % (r,))
except PlatformError as e:
    problems.append("A: ping 不该失败: %s" % e)
try:
    peer.request("boom", {})
    problems.append("B: boom 应抛 PlatformError")
except PlatformError as e:
    check(e.details.get("code") == -32000, "B: details.code 应为 -32000，实际 %r" % (e.details.get("code"),))
try:
    peer.request("slow", {}, timeout=0.5)
    problems.append("C: slow 应超时")
except PlatformError as e:
    check(e.category == ErrorCategory.TIMEOUT, "C: 类别应为 TIMEOUT，实际 %s" % (e.category,))
peer.close()
h.close()

# D：进程自己退出
h = new_host("die")
h.start()
peer = Peer(h, request_timeout=5)
try:
    peer.request("ping", {})
    problems.append("D: 进程退出应抛 PlatformError")
except PlatformError as e:
    check(e.category == ErrorCategory.PROCESS_LOST, "D: 类别应为 PROCESS_LOST，实际 %s" % (e.category,))
peer.close()
h.close()


def run_reverse(on_request):
    notes = []
    h = new_host("reverse")
    h.start()
    peer = Peer(h, on_notification=lambda m, p: notes.append(p), on_request=on_request, request_timeout=5)
    ok = wait_for(lambda: any(isinstance(n, dict) and "got" in n for n in notes), 6)
    peer.close()
    h.close()
    if not ok:
        return None
    for n in notes:
        if isinstance(n, dict) and "got" in n:
            return n["got"]
    return None


# E：没人接管反向请求
got = run_reverse(None)
check(got is not None and "error" in got and got["error"].get("code") == -32601,
      "E: 无人接管应回 -32601，实际 %s" % json.dumps(got, ensure_ascii=False))


# F：回调抛异常
def boom_handler(method, params, rid):
    raise RuntimeError("handler exploded")


got = run_reverse(boom_handler)
check(got is not None and "error" in got and got["error"].get("code") == -32603,
      "F: 回调抛异常应回 -32603，实际 %s" % json.dumps(got, ensure_ascii=False))


# G：回调返回结果
def ok_handler(method, params, rid):
    return {"outcome": {"outcome": "cancelled"}}


got = run_reverse(ok_handler)
check(got is not None and got.get("result", {}).get("outcome", {}).get("outcome") == "cancelled",
      "G: 回调返回值应回给对端，实际 %s" % json.dumps(got, ensure_ascii=False))

# H：stderr 洪泛 + 非 JSON 行
h = new_host("flood")
h.start()
peer = Peer(h, request_timeout=20)
try:
    r = peer.request("ping", {})
    check(isinstance(r, dict) and r.get("method") == "ping", "H: 洪泛下仍应拿到响应")
except PlatformError as e:
    problems.append("H: 洪泛下请求失败: %s" % e)
check(len(h.protocol_errors) >= 1, "H: 非 JSON 行应进 protocol_errors")
check(len(h.stderr_tail) <= 500, "H: stderr_tail 应限制在 500 行内，实际 %d" % len(h.stderr_tail))
peer.close()
h.close()

# I：进程组终止（含孙进程）与 close 幂等
h = new_host("grandchild")
h.start()
notes = []
peer = Peer(h, on_notification=lambda m, p: notes.append(p), request_timeout=5)
wait_for(lambda: any(isinstance(n, dict) and "grandchild_pid" in n for n in notes), 6)
gpid = None
for n in notes:
    if isinstance(n, dict) and "grandchild_pid" in n:
        gpid = n["grandchild_pid"]
peer.close()
check(gpid is not None, "I: 应报出孙进程 pid")
info = h.terminate(grace=2.0)
check(info.reason in ("terminated", "killed"), "I: reason 应为 terminated/killed，实际 %s" % (info.reason,))
time.sleep(0.5)
alive = True
if gpid is not None:
    try:
        os.kill(gpid, 0)
    except OSError:
        alive = False
check(not alive, "I: 孙进程应随进程组一起被终止")
try:
    h.close()
    h.close()
except Exception as e:
    problems.append("I: close 应幂等，实际抛 %r" % (e,))

print("检查项：A 正常请求 / B 错误响应 / C 超时 / D 进程退出 / E 无人接管 / F 回调异常 / G 回调返回值 / H 洪泛与非 JSON / I 进程组终止")
if problems:
    print("SPOTCHECK FAIL")
    for p in problems:
        print(" - " + p)
    sys.exit(1)
print("SPOTCHECK OK")
