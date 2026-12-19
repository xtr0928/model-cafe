#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5-T1 独立抽查：Command API 的命令核心。

不采信子代理自己的测试。按 M5 契约第 3、4、9 节与第 13 节逐条验：
规范化与两个哈希、三张封闭分类表、状态机、幂等、拒绝留痕、同事务、脱敏。
运行：python3 tests/probes/m5_commands_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import json
import os
import sqlite3
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from core import ids as ids_mod  # noqa: E402
from control import commands as C  # noqa: E402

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


CLOSED_EVENTS = {
    'command.proposed', 'command.approved', 'command.denied', 'command.executing',
    'command.executed', 'command.failed', 'command.expired', 'command.conflict',
    'command.cancelled', 'approval.granted', 'approval.denied',
    'run.cancel_requested', 'run.cancel_not_effective',
}


class FlakyStore(EventStore):
    """可以在落某类事件时故意失败，用来验「状态与事件同事务」。"""

    fail_type = None

    def _insert_event(self, type, **kw):
        if FlakyStore.fail_type and type == FlakyStore.fail_type:
            raise RuntimeError('模拟落事件失败：%s' % type)
        return EventStore._insert_event(self, type, **kw)


def events_of(store, after=0):
    return [(e.type, e.payload) for e in store.read(after_seq=after, limit=1000)]


def types_of(store, after=0):
    return [t for t, _ in events_of(store, after)]


def base_request(**over):
    req = {
        'command_id': 'cmd_spot_1',
        'type': 'run.start',
        'target': {'kind': 'workflow', 'id': 'plan-review-fix'},
        'params': {'flow_pkg': '/tmp/pkg', 'project': '/tmp/proj',
                   'data_dir': '/tmp/data', 'binding_path': '/tmp/platform.toml'},
        'expected_revision': 'sha256:' + 'a' * 64,
        'requester': {'type': 'cli', 'id': 'xu'},
        'dry_run': False,
        'reason': '抽查用',
    }
    req.update(over)
    return req


def as_params(value):
    if isinstance(value, str):
        try:
            return json.loads(value)
        except ValueError:
            return {}
    return value or {}


def row_state(db_path, command_id):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute("SELECT state FROM commands WHERE command_id = ?", (command_id,))
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def main():
    tmp = tempfile.mkdtemp(prefix='m5cmd-spot-')
    store = FlakyStore(os.path.join(tmp, 'data'))
    cs = C.CommandStore(store)
    db_path = os.path.join(tmp, 'data', 'platform.db')

    print('== A 规范化与两个哈希 ==')
    check('A01 键顺序不影响规范化',
          C.canonical_json({'b': 1, 'a': 2}) == C.canonical_json({'a': 2, 'b': 1}))
    check('A02 规范化无空白',
          C.canonical_json({'a': 1, 'b': [1, 2]}) == '{"a":1,"b":[1,2]}',
          C.canonical_json({'a': 1, 'b': [1, 2]}))
    r1 = base_request()
    check('A03 request_hash 形如 sha256:<64hex>',
          r1 and C.request_hash(r1).startswith('sha256:') and len(C.request_hash(r1)) == 71,
          C.request_hash(r1))
    check('A04 request_hash 随 command_id 变',
          C.request_hash(r1) != C.request_hash(base_request(command_id='cmd_other')))
    check('A05 action_hash 不含 command_id',
          C.action_hash(r1) == C.action_hash(base_request(command_id='cmd_other')))
    check('A06 action_hash 不含 requester',
          C.action_hash(r1) == C.action_hash(base_request(requester={'type': 'human', 'id': 'other'})))
    check('A07 action_hash 不含 reason',
          C.action_hash(r1) == C.action_hash(base_request(reason='换一个理由')))
    check('A08 action_hash 随 params 变',
          C.action_hash(r1) != C.action_hash(base_request(params={'flow_pkg': '/tmp/other'})))
    check('A09 action_hash 随 expected_revision 变',
          C.action_hash(r1) != C.action_hash(base_request(expected_revision='sha256:' + 'b' * 64)))
    check('A10 action_hash 随 dry_run 变',
          C.action_hash(r1) != C.action_hash(base_request(dry_run=True)))

    print('== B 三张封闭分类表 ==')
    # M6-T3 起 agent.send_guidance 从「登记但拒绝」移进 L2 可执行命令。
    check('B01 RISK 六项且分级正确',
          C.RISK == {'run.validate': 'L1', 'binding.propose_update': 'L1',
                     'run.start': 'L2', 'run.cancel': 'L2', 'binding.apply_update': 'L2',
                     'agent.send_guidance': 'L2'},
          json.dumps(C.RISK, ensure_ascii=False))
    check('B02 登记但拒绝的剩四项（agent.send_guidance 已移出）',
          set(C.REGISTERED_REFUSED) == {'agent.cancel', 'stage.retry',
                                        'run.pause_dispatch', 'workflow.export'},
          sorted(C.REGISTERED_REFUSED))
    check('B03 登记但拒绝的每项都写了理由',
          all(isinstance(v, str) and len(v) > 4 for v in C.REGISTERED_REFUSED.values()))
    check('B04 FORBIDDEN 含 l3 与 illegal_bypass 两类',
          set(C.FORBIDDEN.values()) == {'l3', 'illegal_bypass'}, sorted(set(C.FORBIDDEN.values())))
    check('B05 目标类型只有四种',
          C.TARGET_KINDS == {'run', 'stage', 'binding', 'workflow'}, sorted(C.TARGET_KINDS))
    check('B06 每个可执行类型都有 params 白名单',
          set(C.ALLOWED_PARAMS) == set(C.RISK), sorted(C.ALLOWED_PARAMS))
    check('B07 每个可执行类型都有目标类型',
          set(C.TARGET_KIND_BY_TYPE) == set(C.RISK), sorted(C.TARGET_KIND_BY_TYPE))

    print('== C 状态机与事件映射 ==')
    check('C01 终态集合正确',
          C.TERMINAL_STATES == frozenset({'executed', 'failed', 'rejected', 'expired',
                                          'conflict', 'cancelled'}),
          sorted(C.TERMINAL_STATES))
    check('C02 终态没有出边',
          all(not C.COMMAND_TRANSITIONS.get(s) for s in C.TERMINAL_STATES))
    check('C03 迁移目标都是已知状态',
          all(t in C.COMMAND_STATES for outs in C.COMMAND_TRANSITIONS.values() for t in outs))
    check('C04 每个非 proposed 状态都有事件映射',
          set(C.EVENT_BY_STATE) == set(C.COMMAND_STATES) - {'proposed'},
          sorted(set(C.COMMAND_STATES) - {'proposed'} - set(C.EVENT_BY_STATE)))
    check('C05 事件映射全在封闭清单内',
          set(C.EVENT_BY_STATE.values()) <= CLOSED_EVENTS,
          sorted(set(C.EVENT_BY_STATE.values()) - CLOSED_EVENTS))
    check('C06 proposed 对应 command.proposed',
          'command.proposed' in CLOSED_EVENTS)

    print('== D 提议与幂等 ==')
    res = cs.propose(base_request())
    check('D01 L2 提议成功', res.get('ok') is True and res.get('code') == 'created', res)
    cid = res['command']['command_id']
    check('D02 记录状态 proposed', res['command']['state'] == 'proposed', res['command'].get('state'))
    check('D03 只落一条 command.proposed',
          types_of(store) == ['command.proposed'], types_of(store))
    payload = events_of(store)[0][1]
    check('D04 proposed 载荷带 risk 与 action_hash',
          payload.get('risk') == 'L2' and str(payload.get('action_hash', '')).startswith('sha256:'),
          payload)
    check('D05 proposed 载荷带 params_keys 不带 params 值',
          payload.get('params_keys') == sorted(payload.get('params_keys') or []) and
          'flow_pkg' in (payload.get('params_keys') or []) and
          '/tmp/pkg' not in json.dumps(payload, ensure_ascii=False),
          payload)
    before = len(types_of(store))
    dup = cs.propose(base_request())
    check('D06 同 id 同体返回 duplicate', dup.get('code') == 'duplicate', dup)
    check('D07 重复提议不落事件', len(types_of(store)) == before)
    check('D08 重复提议状态不变', cs.get(cid)['state'] == 'proposed')
    conf = cs.propose(base_request(params={'flow_pkg': '/tmp/changed'}))
    check('D09 同 id 异体返回 conflict', conf.get('code') == 'conflict', conf)
    check('D10 冲突落一条 command.conflict',
          types_of(store)[before:] == ['command.conflict'], types_of(store)[before:])
    check('D11 冲突不改原记录', cs.get(cid)['state'] == 'proposed' and
          as_params(cs.get(cid).get('params')).get('flow_pkg') == '/tmp/pkg',
          as_params(cs.get(cid).get('params')))

    print('== E 拒绝路径都要留痕 ==')
    cases = [
        ('E01 登记但拒绝', {'type': 'agent.cancel', 'target': {'kind': 'run', 'id': 'run_1'}},
         'not_implemented'),
        ('E02 L3 拒绝', {'type': 'shell.exec'}, 'l3_forbidden'),
        ('E03 非法绕过拒绝', {'type': 'approval.forge'}, 'illegal_bypass'),
        ('E04 未知类型拒绝', {'type': 'no.such.command'}, 'unknown_type'),
        ('E05 参数白名单外拒绝', {'params': {'flow_pkg': '/x', 'project': '/y',
                                            'binding_path': '/b', 'sneaky': 1}}, 'invalid_params'),
        ('E06 params 带密钥键名拒绝', {'params': {'flow_pkg': '/x', 'project': '/y',
                                                 'binding_path': '/b', 'api_key': 'x'}},
         'secret_in_params'),
        ('E07 目标类型不符拒绝', {'target': {'kind': 'run', 'id': 'run_1'}}, None),
        ('E07b 目标类型不符的另一侧', {'target': {'kind': 'binding', 'id': '/tmp/platform.toml'}}, None),
    ]
    for i, (name, over, want_reason) in enumerate(cases, start=1):
        cid2 = 'cmd_rej_%d' % i
        n0 = len(types_of(store))
        r = cs.propose(base_request(command_id=cid2, **over))
        check(name, r.get('code') == 'rejected' and r.get('ok') is False, r)
        rec = cs.get(cid2)
        check(name + '（记录 rejected）', rec is not None and rec.get('state') == 'rejected',
              rec.get('state') if rec else None)
        got = types_of(store)[n0:]
        check(name + '（留痕两条事件）',
              got == ['command.proposed', 'command.denied'], got)
        if want_reason:
            denied = [p for t, p in events_of(store)[n0:] if t == 'command.denied'][0]
            check(name + '（原因=%s）' % want_reason,
                  denied.get('reason') == want_reason, denied.get('reason'))

    n0 = len(types_of(store))
    bad = base_request(command_id='cmd_bad')
    bad.pop('params')
    r = cs.propose(bad)
    check('E09 缺字段返回 invalid_request', r.get('code') == 'invalid_request', r)
    check('E10 缺字段不建记录不落事件',
          cs.get('cmd_bad') is None and len(types_of(store)) == n0)
    n0 = len(types_of(store))
    r = cs.propose(base_request(command_id='cmd_badrev', expected_revision='not-a-revision'))
    check('E11 revision 非法返回 invalid_request', r.get('code') == 'invalid_request', r)
    check('E12 revision 非法不建记录不落事件',
          cs.get('cmd_badrev') is None and len(types_of(store)) == n0)

    print('== F 状态机走通与非法迁移 ==')
    cs.transition(cid, 'approved', reason='人类批准')
    cs.transition(cid, 'executing')
    cs.transition(cid, 'executed', result={'run_id': 'run_1', 'started': True})
    check('F01 三步走通到 executed', cs.get(cid)['state'] == 'executed')
    n1 = len(types_of(store)) - 3
    check('F02 事件顺序正确',
          types_of(store)[n1:] == ['command.approved', 'command.executing', 'command.executed'],
          types_of(store)[n1:])
    try:
        cs.transition(cid, 'executing')
        check('F03 终态不能再迁移', False, '没有抛错')
    except PlatformError:
        check('F03 终态不能再迁移', True)
    cid3 = 'cmd_illegal'
    cs.propose(base_request(command_id=cid3))
    try:
        cs.transition(cid3, 'executed')
        check('F04 proposed 不能直接 executed', False, '没有抛错')
    except PlatformError:
        check('F04 proposed 不能直接 executed', True)

    print('== G 同事务 ==')
    cid4 = 'cmd_tx'
    cs.propose(base_request(command_id=cid4))
    cs.transition(cid4, 'approved')
    n0 = len(types_of(store))
    FlakyStore.fail_type = 'command.executing'
    try:
        cs.transition(cid4, 'executing')
        check('G01 落事件失败时整体抛错', False, '没有抛错')
    except Exception:
        check('G01 落事件失败时整体抛错', True)
    FlakyStore.fail_type = None
    check('G02 状态没被改脏', row_state(db_path, cid4) == 'approved',
          row_state(db_path, cid4))
    check('G03 事件也没落', len(types_of(store)) == n0, types_of(store)[n0:])

    print('== H 脱敏 ==')
    cid5 = 'cmd_redact'
    r = cs.propose(base_request(command_id=cid5, type='run.validate',
                                target={'kind': 'workflow', 'id': 'plan-review-fix'},
                                params={'flow_pkg': 'sk-ABCDEFGH12345678',
                                        'project': '/tmp/proj',
                                        'binding_path': '/tmp/platform.toml'}))
    check('H01 L1 提议成功', r.get('code') == 'created', r)
    stored = as_params(cs.get(cid5).get('params'))
    check('H02 落盘的 params 已脱敏',
          stored.get('flow_pkg') == '***' and stored.get('project') == '/tmp/proj',
          stored)
    cs.transition(cid5, 'approved')
    cs.transition(cid5, 'executing')
    cs.transition(cid5, 'executed', result={'api_key': 'sk-ABCDEFGH12345678', 'ok': True})
    rec5 = cs.get(cid5)
    result = rec5.get('result')
    if isinstance(result, str):
        result = json.loads(result)
    check('H03 result 里的敏感键已脱敏',
          isinstance(result, dict) and result.get('api_key') == '***' and result.get('ok') is True,
          result)

    print('== I 占用键与列表 ==')
    key = cs.uniqueness_key(cs.get(cid))
    check('I01 workflow 目标带 project',
          key == ('workflow', 'plan-review-fix', '/tmp/proj'), key)
    active = cs.active_for(key)
    check('I02 终态命令不算活动',
          all(a.get('command_id') != cid for a in active), [a.get('command_id') for a in active])
    cid6 = 'cmd_active'
    cs.propose(base_request(command_id=cid6))
    active2 = cs.active_for(key)
    check('I03 proposed 命令算活动',
          any(a.get('command_id') == cid6 for a in active2),
          [a.get('command_id') for a in active2])
    check('I04 list_commands 能取到记录',
          any(x.get('command_id') == cid for x in cs.list_commands(limit=200)))

    print('== J 新 ID 前缀 ==')
    check('J01 command 前缀 cmd_', ids_mod.new_id('command').startswith('cmd_'))
    check('J02 approval 前缀 apv_', ids_mod.new_id('approval').startswith('apv_'))
    check('J03 旧前缀没坏',
          ids_mod.new_id('run').startswith('run_') and ids_mod.new_id('event').startswith('evt_'))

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


if __name__ == '__main__':
    sys.exit(main())
