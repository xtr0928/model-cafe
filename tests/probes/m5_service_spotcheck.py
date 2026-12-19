#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5-T3 独立抽查：控制面、五个执行器与工头取消。

不采信子代理自己的测试。按 M5 契约第 0、7、8 节与第 13 节逐条验：
三条完成标志（未经批准不能执行 L2／目标变了旧批准失效／重复命令不产生第二次执行）、
检查顺序、一次性与过期、助手身份、dry_run、L1 自动放行、撤销命令、不停在中间态、
run.cancel 只登记请求、工头取消与老数据目录兼容、控制面只监听 127.0.0.1。
运行：python3 tests/probes/m5_service_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import inspect
import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from control import commands as C  # noqa: E402
from control import executors as X  # noqa: E402
from control.service import ControlPlane  # noqa: E402
from runner import runner as R  # noqa: E402

problems = []
count = 0
current_section = ''


def section(title):
    """打段落标题，并记下当前段落（抽查崩了要能说出崩在哪一段）。"""
    global current_section
    current_section = title
    print(title)


def check(name, cond, detail=''):
    global count
    count += 1
    if cond:
        print('  通过  %s' % name)
    else:
        print('  不过  %s  %s' % (name, detail))
        problems.append('%s %s' % (name, detail))


def types_of(store, after=0):
    return [e.type for e in store.read(after_seq=after, limit=5000)]


def events_of(store, after=0):
    return [(e.type, e.payload) for e in store.read(after_seq=after, limit=5000)]


def pending_approval_id(db_path, command_id):
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute(
            "SELECT approval_id FROM approvals WHERE command_id = ? ORDER BY created_at DESC LIMIT 1",
            (command_id,)).fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def count_approvals(db_path, command_id):
    conn = sqlite3.connect(db_path)
    try:
        return conn.execute("SELECT COUNT(*) FROM approvals WHERE command_id = ?",
                            (command_id,)).fetchone()[0]
    finally:
        conn.close()


def run_control_row(db_path, run_id):
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute(
            "SELECT cancel_requested, reason FROM run_control WHERE run_id = ?",
            (run_id,)).fetchone()
        return row
    finally:
        conn.close()


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port


class Counter:
    def __init__(self):
        self.calls = 0

    def __call__(self, command, context=None):
        self.calls += 1
        return {'run_id': 'run_stub', 'started': True}


def make_pkg(tmp):
    src = os.path.join(ROOT, 'examples', 'flow-packages', 'plan-review-fix')
    pkg = os.path.join(tmp, 'pkg')
    shutil.copytree(src, pkg)
    return pkg


def base_request(pkg, binding, **over):
    req = {
        'command_id': 'cmd_1',
        'type': 'run.start',
        'target': {'kind': 'workflow', 'id': 'plan-review-fix'},
        'params': {'flow_pkg': pkg, 'project': os.path.join(ROOT, 'examples'),
                   'data_dir': None, 'binding_path': binding},
        'expected_revision': None,
        'requester': {'type': 'cli', 'id': 'xu'},
        'dry_run': False,
        'reason': '抽查用',
    }
    req.update(over)
    return req


def _main_body():
    tmp = tempfile.mkdtemp(prefix='m5svc-spot-')
    data = os.path.join(tmp, 'data')
    store = EventStore(data)
    db_path = os.path.join(data, 'platform.db')
    plane = ControlPlane(store, data)
    pkg = make_pkg(tmp)
    binding = os.path.join(tmp, 'platform.toml')
    shutil.copyfile(os.path.join(ROOT, 'examples', 'platform.toml'), binding)

    from control.revision import RevisionReader
    rev = RevisionReader(store, data)

    stub = Counter()
    X.register('run.start', stub)

    def new_request(cid, **over):
        req = base_request(pkg, binding, command_id=cid, **over)
        req['params'] = dict(req['params'])
        req['params']['data_dir'] = data
        req['expected_revision'] = rev.workflow_revision(pkg, binding)
        return req

    human = {'type': 'human', 'id': 'xu'}
    other_human = {'type': 'human', 'id': 'another'}

    section('== A 完成标志一：未经批准不能执行 L2 ==')
    res = plane.propose(new_request('cmd_a'))
    check('A01 L2 提议成功并停在 proposed',
          res.get('command', {}).get('state') == 'proposed', res)
    aid = pending_approval_id(db_path, 'cmd_a')
    check('A02 提议后建了 pending 审批', bool(aid), aid)
    n0 = len(types_of(store))
    try:
        r = plane.execute('cmd_a')
    except Exception as exc:  # noqa: BLE001 - 未批准时 execute 就不该抛错
        r = {'ok': False, 'code': 'raised', 'error': repr(exc)}
        check('A03a 未批准时 execute 不抛异常', False, repr(exc))
    check('A03 未批准时 execute 不执行', stub.calls == 0, stub.calls)
    check('A04 未批准时命令留在 proposed',
          plane.status('cmd_a').get('command', plane.status('cmd_a')).get('state') == 'proposed'
          if isinstance(plane.status('cmd_a'), dict) and 'command' in plane.status('cmd_a')
          else plane.status('cmd_a').get('state') == 'proposed',
          plane.status('cmd_a'))
    denied = [p for t, p in events_of(store)[n0:] if t == 'command.denied']
    check('A05 未批准落 command.denied（approval_required）',
          any(str((p or {}).get('reason')) == 'approval_required' for p in denied), denied)
    r = plane.approve(aid, actor={'type': 'assistant', 'id': 'assistant:helper'})
    check('A06 助手身份批准被拒', r.get('ok') is False, r)
    check('A07 助手批准后仍不执行', stub.calls == 0, stub.calls)
    r = plane.approve(aid, actor=human)
    check('A08 人类批准成功', r.get('ok') is True, r)
    r = plane.execute('cmd_a')
    check('A09 批准后恰好执行一次', stub.calls == 1, stub.calls)
    check('A10 命令 executed', plane.status('cmd_a').get('command', plane.status('cmd_a')).get('state') == 'executed'
          if isinstance(plane.status('cmd_a'), dict) and 'command' in plane.status('cmd_a')
          else plane.status('cmd_a').get('state') == 'executed', plane.status('cmd_a'))
    executed = [p for t, p in events_of(store) if t == 'command.executed']
    check('A11 command.executed 事件带 run_id 与 result',
          executed and 'run_id' in (executed[-1] or {}) and 'result' in (executed[-1] or {}),
          executed[-1] if executed else None)

    conn_a = sqlite3.connect(db_path)
    try:
        st_a = conn_a.execute(
            "SELECT state, used_at FROM approvals WHERE approval_id = ?", (aid,)).fetchone()
    finally:
        conn_a.close()
    check('A12 L2 执行成功后审批被用掉（used，一次性）',
          st_a is not None and st_a[0] == 'used' and bool(st_a[1]), st_a)

    section('== B 完成标志三：重复命令不产生第二次执行 ==')
    dup = plane.propose(new_request('cmd_a'))
    check('B01 同 id 同体返回 duplicate', dup.get('code') == 'duplicate', dup.get('code'))
    check('B02 重复提议不产生第二次执行', stub.calls == 1, stub.calls)
    conf = plane.propose(new_request('cmd_a', reason='换一个理由算异体吗'))
    check('B03 同 id 异体返回 conflict', conf.get('code') == 'conflict', conf.get('code'))
    check('B04 冲突也不执行', stub.calls == 1, stub.calls)
    r = plane.execute('cmd_a')
    check('B05 终态命令再 execute 不重复执行', stub.calls == 1, stub.calls)

    section('== C 完成标志二：目标变了旧批准失效 ==')
    for label, mutate in (
        ('C01 改绑定文件', lambda: open(binding, 'a', encoding='utf-8').write('\n# 改一行\n')),
        ('C02 改工作流包', lambda: _mutate_pkg(pkg)),
    ):
        cid = 'cmd_' + label.split()[0].lower()
        plane.propose(new_request(cid))
        aid2 = pending_approval_id(db_path, cid)
        plane.approve(aid2, actor=human)
        before = stub.calls
        mutate()
        r = plane.execute(cid)
        check(label + ' → conflict', str(r.get('code') or '') == 'conflict'
              or plane.status(cid).get('command', plane.status(cid)).get('state') == 'conflict',
              r)
        check(label + ' → 不执行', stub.calls == before, stub.calls)
        conflicts = [p for t, p in events_of(store) if t == 'command.conflict'
                     and str((p or {}).get('command_id')) == cid]
        check(label + ' → 落 command.conflict（revision_conflict）',
              any(str((p or {}).get('reason')) == 'revision_conflict' for p in conflicts), conflicts)

    section('== D 检查顺序：审批不过时不许走到 revision ==')
    cid = 'cmd_order'
    req = new_request(cid)
    plane.propose(req)
    with open(binding, 'a', encoding='utf-8') as f:
        f.write('\n# 又改一行\n')
    r = plane.execute(cid)
    check('D01 审批与 revision 都不对时返回 approval_required',
          str(r.get('code') or '') == 'approval_required', r)

    # 契约 13.7 ③：同一 uniqueness key 已有**非终态**命令 → conflict(target_busy)。
    # cmd_order 此刻还停在 proposed，所以同目标的新命令必须被占用挡住。
    busy = 'cmd_busy'
    plane.propose(new_request(busy))
    aid_b = pending_approval_id(db_path, busy)
    plane.approve(aid_b, actor=human)
    before_busy = stub.calls
    r = plane.execute(busy)
    st_b = plane.status(busy)
    state_b = st_b.get('command', st_b).get('state') if isinstance(st_b, dict) else None
    check('D02 目标被非终态命令占用时 conflict', state_b == 'conflict', st_b)
    conflicts_b = [p for t, p in events_of(store) if t == 'command.conflict'
                   and str((p or {}).get('command_id')) == busy]
    check('D03 占用原因是 target_busy',
          any(str((p or {}).get('reason')) == 'target_busy' for p in conflicts_b),
          conflicts_b)
    check('D04 被占用的命令不执行', stub.calls == before_busy, stub.calls)

    # 用完就撤销，别让这条 proposed 命令一直占着目标影响后面的用例。
    r = plane.cancel_command(cid, actor=human)
    check('D05 检查顺序用例用完就撤销',
          r.get('ok') is True or str(r.get('code')) == 'cancelled', r)

    section('== E 一次性、过期、身份 ==')
    cid = 'cmd_once'
    plane.propose(new_request(cid))
    aid3 = pending_approval_id(db_path, cid)
    plane.approve(aid3, actor=human)
    plane.execute(cid)
    before = stub.calls
    r = plane.execute(cid)
    check('E01 执行过再执行不重复', stub.calls == before, stub.calls)

    cid = 'cmd_exp'
    req = new_request(cid)
    req['approval_ttl_seconds'] = 1
    plane.propose(req)
    aid4 = pending_approval_id(db_path, cid)
    time.sleep(1.2)
    r = plane.execute(cid)
    check('E02 过期的批准让命令 expired',
          str(r.get('code') or '') == 'expired'
          or plane.status(cid).get('command', plane.status(cid)).get('state') == 'expired', r)

    section('== F dry_run、L1、撤销、不停在中间态 ==')
    cid = 'cmd_dry'
    req = new_request(cid, dry_run=True)
    before = stub.calls
    try:
        r = plane.propose(req)
    except Exception as exc:  # noqa: BLE001 - dry_run 就不该抛错
        r = {'ok': False, 'code': 'raised', 'error': repr(exc)}
        check('F01a dry_run 提议不抛异常', False, repr(exc))
    check('F01 dry_run 不执行', stub.calls == before, stub.calls)
    check('F02 dry_run 不需要批准', count_approvals(db_path, cid) == 0,
          count_approvals(db_path, cid))
    st = plane.status(cid)
    state = st.get('command', st).get('state') if isinstance(st, dict) else None
    check('F03 dry_run 状态 executed', state == 'executed', st)
    result = st.get('command', st).get('result') if isinstance(st, dict) else None
    if isinstance(result, str):
        result = json.loads(result)
    check('F04 dry_run 结果带 dry_run=true', isinstance(result, dict) and result.get('dry_run') is True,
          result)

    cid = 'cmd_l1'
    req = new_request(cid, type='run.validate')
    r = plane.propose(req)
    check('F05 L1 自动放行并执行', r.get('ok') is True or plane.status(cid) is not None, r)
    check('F06 L1 不写 approvals 表', count_approvals(db_path, cid) == 0,
          count_approvals(db_path, cid))

    cid = 'cmd_cancel'
    plane.propose(new_request(cid))
    r = plane.cancel_command(cid, actor=human)
    check('F07 proposed 可撤销', r.get('ok') is True or str(r.get('code')) == 'cancelled', r)
    check('F08 撤销落 command.cancelled', 'command.cancelled' in types_of(store))

    def boom(command, context=None):
        raise PlatformError('precondition_failed', '抽查故意失败')

    X.register('run.start', boom)
    cid = 'cmd_boom'
    plane.propose(new_request(cid))
    aid5 = pending_approval_id(db_path, cid)
    plane.approve(aid5, actor=human)
    r = plane.execute(cid)
    st = plane.status(cid)
    state = st.get('command', st).get('state') if isinstance(st, dict) else None
    check('F09 执行器抛错 → 命令 failed', state == 'failed', st)
    check('F10 落 command.failed', 'command.failed' in types_of(store))
    X.register('run.start', stub)

    section('== G run.cancel 只登记请求 ==')
    # 契约 13.7 ②：run 目标的 revision 必须能重算，所以这里建一个真实 run，
    # 并用 RevisionReader 取它**当前**的指纹（编造 revision 会在 ② 就被拦下）。
    from runner.state import StateStore
    StateStore(store).create_run(
        run_id='run_target', workflow_id='wf_spot',
        workflow_hash='sha256:' + 'a' * 64, project=tmp, data_dir=data)
    cid = 'cmd_rc'
    req = {
        'command_id': cid, 'type': 'run.cancel',
        'target': {'kind': 'run', 'id': 'run_target'},
        'params': {'reason': '不要了'},
        'expected_revision': rev.run_revision('run_target'),
        'requester': {'type': 'cli', 'id': 'xu'},
        'dry_run': False, 'reason': '取消',
    }
    plane.propose(req)
    aid6 = pending_approval_id(db_path, cid)
    plane.approve(aid6, actor=human)
    r = plane.execute(cid)
    row = run_control_row(db_path, 'run_target')
    check('G01 run_control 里 cancel_requested=1', row is not None and int(row[0]) == 1, row)
    check('G02 落 run.cancel_requested', 'run.cancel_requested' in types_of(store))

    n_cancel_1 = len([1 for t, _ in events_of(store) if t == 'run.cancel_requested'])
    X.request_cancel(store, 'run_target', reason='再登记一次')
    n_cancel_2 = len([1 for t, _ in events_of(store) if t == 'run.cancel_requested'])
    check('G03 重复登记取消不重复落事件（幂等）',
          n_cancel_1 == 1 and n_cancel_2 == 1, (n_cancel_1, n_cancel_2))

    section('== H 工头取消与老数据目录 ==')
    sig = inspect.signature(R.run_workflow)
    check('H01 run_workflow 有可选 run_id 参数',
          'run_id' in sig.parameters and sig.parameters['run_id'].default is None,
          list(sig.parameters))
    fn = getattr(R, '_cancel_requested', None)
    check('H02 工头有 _cancel_requested', callable(fn))
    if callable(fn):
        X.request_cancel(store, 'run_target', reason='抽查')
        got = fn(store, 'run_target')
        check('H03 读到取消请求', bool(got) and (got[0] is True), got)
        fresh = EventStore(os.path.join(tmp, 'old-data'))
        got2 = fn(fresh, 'run_nope')
        check('H04 老数据目录没有 run_control 表也不抛错',
              got2 is not None and got2[0] is False, got2)
        fresh.close()

    section('== I 控制面只监听 127.0.0.1 ==')
    port = free_port()
    proc = subprocess.Popen(
        [sys.executable, os.path.join(ROOT, 'platform', 'cli.py'), 'command', 'serve',
         '--data-dir', os.path.join(tmp, 'serve-data'), '--port', str(port)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        ok = False
        for _ in range(40):
            try:
                s = socket.create_connection(('127.0.0.1', port), timeout=0.5)
                s.close()
                ok = True
                break
            except OSError:
                time.sleep(0.15)
        check('I01 serve 能在 127.0.0.1 连上', ok)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    bad = subprocess.run(
        [sys.executable, os.path.join(ROOT, 'platform', 'cli.py'), 'command', 'serve',
         '--data-dir', os.path.join(tmp, 'serve-data2'), '--host', '0.0.0.0', '--port', str(free_port())],
        capture_output=True, text=True, timeout=60)
    check('I02 拒绝绑定 0.0.0.0', bad.returncode != 0, bad.returncode)

    store.close()
    print('')
    print('独立抽查 %d 项' % count)
    if problems:
        print('独立抽查不过 %d 项：' % len(problems))
        for p in problems:
            print('  - ' + p)
        return 1
    print('独立抽查全过')
    return 0


def _mutate_pkg(pkg):
    import flowpkg
    flow_path = os.path.join(pkg, 'flow.json')
    with open(flow_path, encoding='utf-8') as f:
        doc = json.load(f)
    doc['name'] = str(doc.get('name') or 'flow') + '（抽查改过）'
    with open(flow_path, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
    flowpkg.write_manifest(pkg)


def main():
    """跑抽查；自己崩了也要报成「不过」，不能只留一个非零退出码。"""
    try:
        return _main_body()
    except Exception as exc:  # noqa: BLE001
        print('  不过  抽查在 %s 崩了：%s: %s'
              % (current_section or '未知段落', type(exc).__name__, exc))
        problems.append('抽查崩溃 %s' % current_section)
        print('')
        print('独立抽查 %d 项' % count)
        print('独立抽查不过 %d 项：' % len(problems))
        for item in problems:
            print('  - ' + item)
        return 1


if __name__ == '__main__':
    sys.exit(main())
