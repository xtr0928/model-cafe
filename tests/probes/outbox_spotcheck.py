#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4-T4 独立抽查：Model Cafe outbox。

不采信子代理自己的测试；用我自己起的 stub 服务器验 M4 的第三条完成标志：
**同步超时不重复提交**。
运行：python3 tests/probes/outbox_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import json
import os
import shutil
import sqlite3
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from core.events import EventStore  # noqa: E402
from sync.outbox import Outbox  # noqa: E402
from sync.transport import HttpTransport  # noqa: E402

problems = []
count = 0


def check(name, cond, detail=''):
    global count
    count += 1
    if cond:
        print('  通过  %s' % name)
    else:
        print('  不过  %s  %s' % (name, detail))
        problems.append('%s %s' % (name, detail))


TOKEN = 'tok_spotcheck_secret_value'


class Stub(BaseHTTPRequestHandler):
    mode = 'ok'
    delay = 2.0
    writes = []
    gets = []
    store = []

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, obj):
        raw = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        try:
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        except Exception:
            pass

    def do_POST(self):
        length = int(self.headers.get('Content-Length') or 0)
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode('utf-8'))
        except Exception:
            data = {}
        if self.path.endswith('/api/tasks/get'):
            Stub.gets.append(data)
            if Stub.mode == 'readback_fails':
                self._send(500, {'error': 'boom'})
                return
            self._send(200, {'id': data.get('task_id'), 'contributions': list(Stub.store)})
            return

        Stub.writes.append(data)
        n = len(Stub.writes)
        if Stub.mode == 'ok':
            Stub.store.append({'content': data.get('content')})
            self._send(200, {'id': 'c-%d' % n, 'contribution_id': 'c-%d' % n,
                             'contributionId': 'c-%d' % n})
            return
        if Stub.mode == '4xx':
            self._send(400, {'error': 'bad_request'})
            return
        if Stub.mode == '429':
            self._send(429, {'error': 'rate_limited'})
            return
        if Stub.mode == 'timeout_once_then_ok':
            # 第一次写入故意不回响应（客户端超时），也不落库；第二次正常
            if n == 1:
                time.sleep(Stub.delay)
                self._send(200, {'id': 'c-%d' % n, 'contribution_id': 'c-%d' % n,
                                 'contributionId': 'c-%d' % n})
                return
            Stub.store.append({'content': data.get('content')})
            self._send(200, {'id': 'c-%d' % n, 'contribution_id': 'c-%d' % n,
                             'contributionId': 'c-%d' % n})
            return
        if Stub.mode in ('timeout_then_hit', 'timeout_then_miss'):
            if Stub.mode == 'timeout_then_hit':
                Stub.store.append({'content': data.get('content')})
            time.sleep(Stub.delay)
            self._send(200, {'id': 'c-%d' % n, 'contribution_id': 'c-%d' % n,
                             'contributionId': 'c-%d' % n})
            return
        self._send(500, {'error': 'unknown mode'})


def reset(mode, delay=2.0):
    Stub.mode = mode
    Stub.delay = delay
    Stub.writes = []
    Stub.gets = []
    Stub.store = []


server = ThreadingHTTPServer(('127.0.0.1', 0), Stub)
port = server.server_address[1]
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
BASE = 'http://127.0.0.1:%d' % port

tmp = tempfile.mkdtemp(prefix='cafe-m4-outbox-')
try:
    def fresh(tag):
        data_dir = os.path.join(tmp, 'data-' + tag)
        store = EventStore(data_dir)
        ob = Outbox(store, base_url=BASE, token=TOKEN,
                    transport=HttpTransport(BASE, TOKEN, timeout=0.6))
        return data_dir, store, ob

    def payload():
        return {'task_id': 'T-spot-1', 'stage': 'S1', 'kind': 'proposal', 'role': 'advisor',
                'content': {'title': '抽查方案', 'approach': 'x'}}

    print('A 入队与同事务')

    data_dir, store, ob = fresh('a')
    op_id = ob.enqueue('contribute', payload(), run_id='run_spot', stage_id='stg_spot',
                       attempt_id='att_spot')
    check('A1 enqueue 返回 op_id', isinstance(op_id, str) and op_id, str(op_id))
    con = sqlite3.connect(os.path.join(data_dir, 'platform.db'))
    rows = con.execute('SELECT op_id, kind, state, run_id, stage_id, attempt_id FROM outbox').fetchall()
    con.close()
    check('A2 outbox 表建在 platform.db 里', len(rows) == 1, str(rows))
    check('A3 表里登记了 run/stage/attempt',
          rows and rows[0][3] == 'run_spot' and rows[0][4] == 'stg_spot' and rows[0][5] == 'att_spot',
          str(rows))
    check('A4 初始状态是 pending', rows and rows[0][2] == 'pending', str(rows))
    events = [json.loads(x) for x in open(store.mirror_path('run_spot'), encoding='utf-8') if x.strip()]
    check('A5 落了 outbox.enqueued 事件',
          any(e['type'] == 'outbox.enqueued' for e in events), str([e['type'] for e in events]))
    store.close()

    print('B 超时不重复提交（M4 完成标志）')

    reset('timeout_then_hit')
    data_dir, store, ob = fresh('b')
    op_id = ob.enqueue('contribute', payload(), run_id='run_b')
    ob.flush()
    check('B1 超时后 read-back 命中 → ack',
          len(Stub.writes) == 1 and len(Stub.gets) == 1, '写 %d 次，读 %d 次' % (len(Stub.writes), len(Stub.gets)))
    con = sqlite3.connect(os.path.join(data_dir, 'platform.db'))
    state = con.execute('SELECT state FROM outbox WHERE op_id = ?', (op_id,)).fetchone()[0]
    con.close()
    check('B2 状态是 ack', state == 'ack', state)
    check('B3 没有重复提交（写入次数恰好 1）', len(Stub.writes) == 1, str(len(Stub.writes)))
    store.close()

    reset('timeout_once_then_ok')
    data_dir, store, ob = fresh('c')
    op_id = ob.enqueue('contribute', payload(), run_id='run_c')
    ob.flush()
    check('C1 read-back 没命中才重发一次', len(Stub.writes) == 2, str(len(Stub.writes)))
    check('C1 重发前确实查过回执', len(Stub.gets) >= 1, str(len(Stub.gets)))
    con = sqlite3.connect(os.path.join(data_dir, 'platform.db'))
    state = con.execute('SELECT state FROM outbox WHERE op_id = ?', (op_id,)).fetchone()[0]
    con.close()
    check('C2 重发后 ack', state == 'ack', state)
    store.close()

    reset('readback_fails')
    data_dir, store, ob = fresh('d')
    op_id = ob.enqueue('contribute', payload(), run_id='run_d')
    ob.flush()
    con = sqlite3.connect(os.path.join(data_dir, 'platform.db'))
    state = con.execute('SELECT state FROM outbox WHERE op_id = ?', (op_id,)).fetchone()[0]
    con.close()
    check('D1 read-back 也失败 → sync_unknown', state == 'sync_unknown', state)
    check('D2 绝不重发（写入次数恰好 1）', len(Stub.writes) == 1, str(len(Stub.writes)))
    events = [json.loads(x) for x in open(store.mirror_path('run_d'), encoding='utf-8') if x.strip()]
    check('D3 落了 outbox.sync_unknown 事件',
          any(e['type'] == 'outbox.sync_unknown' for e in events), str([e['type'] for e in events]))
    store.close()

    print('E 幂等线索与密钥')

    reset('ok')
    data_dir, store, ob = fresh('e')
    op_id = ob.enqueue('contribute', payload(), run_id='run_e', stage_id='stg_e', attempt_id='att_e')
    ob.flush()
    check('E1 正常一次成功', len(Stub.writes) == 1, str(len(Stub.writes)))
    body = Stub.writes[0] if Stub.writes else {}
    clue = (body.get('content') or {}).get('platform_op') or {}
    check('E2 请求体里带幂等线索',
          clue.get('op_id') == op_id and clue.get('run_id') == 'run_e'
          and clue.get('stage_id') == 'stg_e' and clue.get('attempt_id') == 'att_e', str(clue))
    events_text = open(store.mirror_path('run_e'), encoding='utf-8').read()
    check('E3 事件里没有 token', TOKEN not in events_text)
    store.close()

    print('F 明确拒绝与限流')

    reset('4xx')
    data_dir, store, ob = fresh('f')
    op_id = ob.enqueue('contribute', payload(), run_id='run_f')
    ob.flush()
    con = sqlite3.connect(os.path.join(data_dir, 'platform.db'))
    state = con.execute('SELECT state FROM outbox WHERE op_id = ?', (op_id,)).fetchone()[0]
    con.close()
    check('F1 4xx 不重试直接 failed', state == 'failed' and len(Stub.writes) == 1,
          '%s 写 %d 次' % (state, len(Stub.writes)))
    store.close()

    reset('429')
    data_dir, store, ob = fresh('g')
    op_id = ob.enqueue('contribute', payload(), run_id='run_g')
    started = time.time()
    ob.flush()
    elapsed = time.time() - started
    con = sqlite3.connect(os.path.join(data_dir, 'platform.db'))
    state = con.execute('SELECT state FROM outbox WHERE op_id = ?', (op_id,)).fetchone()[0]
    con.close()
    check('F2 429 重试有上限后 failed', state == 'failed' and len(Stub.writes) <= 4,
          '%s 写 %d 次' % (state, len(Stub.writes)))
    print('    （429 退避耗时 %.1f 秒）' % elapsed)
    store.close()
finally:
    server.shutdown()
    shutil.rmtree(tmp, ignore_errors=True)

print('')
print('共 %d 项，不过 %d 项' % (count, len(problems)))
if problems:
    for p in problems:
        print('  不过：%s' % p)
    sys.exit(1)
print('独立抽查全过')
sys.exit(0)
