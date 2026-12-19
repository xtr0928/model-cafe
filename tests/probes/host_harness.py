#!/usr/bin/env python3
"""M2 进程宿主独立抽查用的假 harness，六种模式。只用标准库。"""
import json
import subprocess
import sys
import time

MODE = sys.argv[1] if len(sys.argv) > 1 else "echo"


def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


def read_lines():
    for line in sys.stdin:
        line = line.strip()
        if line:
            yield line


def handle_requests(special=None):
    for raw in read_lines():
        try:
            msg = json.loads(raw)
        except Exception:
            continue
        if "id" in msg and "method" in msg:
            method = msg["method"]
            if special and method in special:
                special[method](msg)
                continue
            send({"jsonrpc": "2.0", "id": msg["id"], "result": {"method": method}})
        elif "id" in msg:
            # 这是对端回给我们反向请求的响应，原样报出来
            send({"jsonrpc": "2.0", "method": "note", "params": {"got": msg}})


if MODE == "echo":
    def slow(msg):
        time.sleep(5)
        send({"jsonrpc": "2.0", "id": msg["id"], "result": {"method": "slow"}})

    def boom(msg):
        send({"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32000, "message": "boom"}})

    handle_requests({"slow": slow, "boom": boom})

elif MODE == "flood":
    for i in range(20000):
        sys.stderr.write("flood line %d\n" % i)
    sys.stderr.flush()
    sys.stdout.write("this is not json\n")
    sys.stdout.flush()
    handle_requests()

elif MODE == "grandchild":
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)"])
    send({"jsonrpc": "2.0", "method": "note", "params": {"grandchild_pid": child.pid}})
    while True:
        time.sleep(1)

elif MODE == "reverse":
    send({"jsonrpc": "2.0", "id": 9001, "method": "session/request_permission", "params": {"options": []}})
    handle_requests()

elif MODE == "die":
    for _ in read_lines():
        sys.exit(3)

elif MODE == "mute":
    for _ in read_lines():
        pass

else:
    sys.stderr.write("unknown mode\n")
    sys.exit(2)
