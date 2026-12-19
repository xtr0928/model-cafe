#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5-T2 独立抽查：审批与 revision。

不采信子代理自己的测试。按 M5 契约第 5、6 节与第 13.3、13.8 节逐条验：
revision 是状态指纹（改产物／加 Attempt／改门禁／改状态／改绑定／改工作流都要变）、
审批的绑定与一次性、过期、身份、自批、失效留痕。
运行：python3 tests/probes/m5_approvals_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import json
import os
import shutil
import sqlite3
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner.state import StateStore  # noqa: E402
from runner.artifacts import ArtifactStore  # noqa: E402
from control import commands as C  # noqa: E402
from control.approvals import ApprovalStore  # noqa: E402
from control.revision import RevisionReader  # noqa: E402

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


def types_of(store, after=0):
    return [e.type for e in store.read(after_seq=after, limit=2000)]


def events_of(store, after=0):
    return [(e.type, e.payload) for e in store.read(after_seq=after, limit=2000)]


def make_fixture(tmp):
    """造一个不跑 harness 的 run：一个 stage、一个 attempt、一个产物、一条门禁事件。"""
    data = os.path.join(tmp, 'data')
    store = EventStore(data)
    state = StateStore(store)
    arts = ArtifactStore(data)
    binding = os.path.join(tmp, 'platform.toml')
    with open(binding, 'w', encoding='utf-8') as f:
        f.write('[roles.reviewer]\nharness = "kimi"\n')

    state.create_run(run_id='run_1', workflow_id='wf', workflow_hash='sha256:' + 'a' * 64,
                     project=tmp, data_dir=data)
    state.transition_run('run_1', 'initialized')
    state.create_stage(stage_id='stg_1', run_id='run_1', node_id='n_review',
                       role='reviewer', mode='readonly', worktree=0)
    state.create_attempt(attempt_id='att_1', stage_id='stg_1', agent_id='agent_1')

    # 真实工头落的是 source_path 与 roles（契约 13.3 已修正）
    store.append('binding.loaded', run_id='run_1',
                 actor={'type': 'platform', 'id': 'cafe'},
                 payload={'source_path': binding, 'roles': {}})
    store.append('mustfix.gate.passed', run_id='run_1', stage_id='stg_1',
                 actor={'type': 'platform', 'id': 'cafe'}, payload={'ok': True})

    area = arts.stage_area('att_1')
    with open(os.path.join(area, 'review.json'), 'w', encoding='utf-8') as f:
        f.write('{"items": []}')
    collected = arts.collect(
        attempt_id='att_1', stage_id='stg_1',
        declared_outputs=[{'name': 'review', 'kind': 'json', 'path': 'review.json',
                           'schema': None, 'required': True}],
        upstream=(), schema_root=tmp)
    return {
        'data': data, 'store': store, 'state': state, 'arts': arts,
        'binding': binding, 'artifacts': list(collected), 'tmp': tmp,
    }


def base_request(**over):
    req = {
        'command_id': 'cmd_a',
        'type': 'run.start',
        'target': {'kind': 'workflow', 'id': 'wf'},
        'params': {'flow_pkg': '/tmp/pkg', 'project': '/tmp/proj',
                   'data_dir': '/tmp/data', 'binding_path': '/tmp/platform.toml'},
        'expected_revision': 'sha256:' + 'b' * 64,
        'requester': {'type': 'cli', 'id': 'xu'},
        'dry_run': False,
        'reason': '抽查用',
    }
    req.update(over)
    return req


def main():
    tmp = tempfile.mkdtemp(prefix='m5apv-spot-')
    fx = make_fixture(tmp)
    store = fx['store']
    state = fx['state']
    arts = fx['arts']
    rev = RevisionReader(store, fx['data'])
    cs = C.CommandStore(store)
    ap = ApprovalStore(store)

    print('== A revision 是状态指纹 ==')
    r0 = rev.run_revision('run_1')
    check('A01 形如 sha256:<64hex>', r0.startswith('sha256:') and len(r0) == 71, r0)
    check('A02 连算两次不变', rev.run_revision('run_1') == r0)
    n0 = len(types_of(store))
    rev.run_revision('run_1')
    rev.stage_revision('stg_1')
    rev.binding_revision(fx['binding'])
    check('A03 只读不落事件', len(types_of(store)) == n0)

    art = fx['artifacts'][0]
    art_dir = os.path.join(fx['data'], 'artifacts', art.artifact_id)
    meta_path = os.path.join(art_dir, 'artifact.json')
    with open(meta_path, encoding='utf-8') as f:
        meta = json.load(f)
    body_path = os.path.join(fx['data'], meta['path'])
    with open(body_path, 'w', encoding='utf-8') as f:
        f.write('{"items": [{"id": "MF-1"}]}')
    meta['sha256'] = 'f' * 64
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, sort_keys=True)
    check('A04 改产物 sha256 → 指纹变', rev.run_revision('run_1') != r0)

    r1 = rev.run_revision('run_1')
    state.transition_attempt('att_1', 'starting')
    state.transition_attempt('att_1', 'active')
    state.transition_attempt('att_1', 'ended', end_reason='completed')
    r1b = rev.run_revision('run_1')
    check('A05a 结束 Attempt 不改指纹（口径：只认 attempt 编号，不认状态）', r1b == r1,
          '%s / %s' % (r1, r1b))
    state.create_attempt(attempt_id='att_2', stage_id='stg_1', agent_id='agent_2')
    check('A05 加一个 Attempt → 指纹变', rev.run_revision('run_1') != r1b)

    r2 = rev.run_revision('run_1')
    store.append('mustfix.gate.blocked', run_id='run_1', stage_id='stg_1',
                 actor={'type': 'platform', 'id': 'cafe'},
                 payload={'open': ['MF-1'], 'unanswered': []})
    check('A06 门禁结论变化 → 指纹变', rev.run_revision('run_1') != r2)

    r3 = rev.run_revision('run_1')
    state.transition_run('run_1', 'checked')
    check('A07 run 状态变化 → 指纹变', rev.run_revision('run_1') != r3)

    r4 = rev.run_revision('run_1')
    with open(fx['binding'], 'a', encoding='utf-8') as f:
        f.write('\n# 改了一行\n')
    check('A08 绑定文件变化 → 指纹变', rev.run_revision('run_1') != r4)

    r5 = rev.run_revision('run_1')
    with open(fx['binding'], 'a', encoding='utf-8') as f:
        f.write('\n# 又改了一行\n')
    check('A09 绑定再改 → 指纹又变', rev.run_revision('run_1') != r5)

    print('== B revision 的边界 ==')
    try:
        rev.run_revision('run_nope')
        check('B01 run 不存在要抛错', False, '没有抛错')
    except PlatformError:
        check('B01 run 不存在要抛错', True)
    try:
        rev.stage_revision('stg_nope')
        check('B02 stage 不存在要抛错', False, '没有抛错')
    except PlatformError:
        check('B02 stage 不存在要抛错', True)
    try:
        rev.binding_revision(os.path.join(tmp, 'nope.toml'))
        check('B03 绑定文件不存在要抛错', False, '没有抛错')
    except PlatformError:
        check('B03 绑定文件不存在要抛错', True)
    check('B04 binding_revision 等于文件字节的 sha256',
          rev.binding_revision(fx['binding']) ==
          'sha256:' + __import__('hashlib').sha256(open(fx['binding'], 'rb').read()).hexdigest())
    check('B05 stage_revision 与 run_revision 不同',
          rev.stage_revision('stg_1') != rev.run_revision('run_1'))

    # 没有 binding.loaded 的 run → sha256:unknown；路径不存在 → sha256:missing
    state.create_run(run_id='run_2', workflow_id='wf2', workflow_hash='sha256:' + 'c' * 64,
                     project=tmp, data_dir=fx['data'])
    v_unknown = rev.run_revision('run_2')
    store.append('binding.loaded', run_id='run_2', actor={'type': 'platform', 'id': 'cafe'},
                 payload={'source_path': os.path.join(tmp, 'gone.toml')})
    v_missing = rev.run_revision('run_2')
    check('B06 没有 binding.loaded 与路径不存在是两个不同结论', v_unknown != v_missing,
          '%s / %s' % (v_unknown, v_missing))
    # 早期写法的 binding 键也要认（兼容），并且真的去读了那个文件
    state.create_run(run_id='run_3', workflow_id='wf3', workflow_hash='sha256:' + 'd' * 64,
                     project=tmp, data_dir=fx['data'])
    store.append('binding.loaded', run_id='run_3', actor={'type': 'platform', 'id': 'cafe'},
                 payload={'binding': fx['binding']})
    v_legacy = rev.run_revision('run_3')
    with open(fx['binding'], 'a', encoding='utf-8') as f:
        f.write('\n# 兼容键再改一行\n')
    check('B07 兼容键 binding 也被读到（改文件后指纹变）',
          rev.run_revision('run_3') != v_legacy)

    print('== C workflow revision ==')
    pkg_src = os.path.join(ROOT, 'examples', 'flow-packages', 'plan-review-fix')
    pkg = os.path.join(tmp, 'pkg')
    shutil.copytree(pkg_src, pkg)
    import flowpkg
    w0 = rev.workflow_revision(pkg, fx['binding'])
    check('C01 workflow revision 形如 sha256', w0.startswith('sha256:') and len(w0) == 71, w0)
    flow_path = os.path.join(pkg, 'flow.json')
    with open(flow_path, encoding='utf-8') as f:
        flow_doc = json.load(f)
    flow_doc['name'] = str(flow_doc.get('name') or 'flow') + '（抽查改过）'
    with open(flow_path, 'w', encoding='utf-8') as f:
        json.dump(flow_doc, f, ensure_ascii=False, indent=2, sort_keys=True)
    flowpkg.write_manifest(pkg)
    w1 = rev.workflow_revision(pkg, fx['binding'])
    check('C02 改工作流包 → workflow revision 变', w1 != w0)
    check('C03 current() 按 kind 分派',
          rev.current({'kind': 'run', 'id': 'run_1'}) == rev.run_revision('run_1') and
          rev.current({'kind': 'stage', 'id': 'stg_1'}) == rev.stage_revision('stg_1') and
          rev.current({'kind': 'binding', 'id': fx['binding']}) == rev.binding_revision(fx['binding']) and
          rev.current({'kind': 'workflow', 'id': 'wf'},
                      params={'flow_pkg': pkg, 'binding_path': fx['binding']}) == w1)

    print('== D 审批：提议、身份、自批 ==')
    cmd = cs.propose(base_request())
    cid = cmd['command']['command_id']
    record = cs.get(cid)
    n0 = len(types_of(store))
    a1 = ap.request(record)
    check('D01 L2 提议后建 pending 审批', a1.get('ok') is True and
          a1['approval']['state'] == 'pending', a1)
    check('D02 建 pending 不落事件', len(types_of(store)) == n0)
    aid = a1['approval']['approval_id']
    again = ap.request(record)
    check('D03 同一个命令重复 request 幂等',
          again['approval']['approval_id'] == aid, again)
    try:
        ap.request(record, ttl_seconds=0)
        check('D04 ttl=0 要抛错', False, '没有抛错')
    except PlatformError:
        check('D04 ttl=0 要抛错', True)
    try:
        ap.request(record, ttl_seconds=86401)
        check('D05 ttl 超上限要抛错', False, '没有抛错')
    except PlatformError:
        check('D05 ttl 超上限要抛错', True)

    n0 = len(types_of(store))
    r = ap.approve(aid, actor={'type': 'assistant', 'id': 'assistant:helper'})
    check('D06 助手身份批准被拒', r.get('ok') is False and r.get('code') == 'actor_not_human', r)
    check('D07 助手批准落 command.denied', types_of(store)[n0:] == ['command.denied'],
          types_of(store)[n0:])
    check('D08 助手批准不改状态',
          ap.get(aid)['state'] == 'pending' and cs.get(cid)['state'] == 'proposed')

    cmd_self = cs.propose(base_request(command_id='cmd_self',
                                       requester={'type': 'human', 'id': 'xu'}))
    a_self = ap.request(cs.get('cmd_self'))
    r = ap.approve(a_self['approval']['approval_id'], actor={'type': 'human', 'id': 'xu'})
    check('D09 自批被拒', r.get('ok') is False and r.get('code') == 'self_approval', r)

    r = ap.approve(aid, actor={'type': 'human', 'id': 'xu'})
    check('D10 人类批准成功', r.get('ok') is True and r.get('code') == 'granted', r)
    check('D11 批准后审批 granted、命令 approved',
          ap.get(aid)['state'] == 'granted' and cs.get(cid)['state'] == 'approved')
    check('D12 批准落两条事件',
          types_of(store)[-2:] == ['approval.granted', 'command.approved'],
          types_of(store)[-2:])
    r = ap.approve(aid, actor={'type': 'human', 'id': 'xu'})
    check('D13 重复批准 already_decided', r.get('code') == 'already_decided', r)

    print('== E 审批：绑定、一次性、过期 ==')
    ok = ap.check(cs.get(cid))
    check('E01 已批准且未用 → ok', ok.get('ok') is True, ok)
    r = ap.check(cs.get('cmd_self'))
    check('E02 没有审批 → no_approval', r.get('ok') is False and r.get('reason') == 'no_approval', r)
    r = ap.check(cs.get(cid), now='2999-01-01T00:00:00.000+08:00')
    check('E03 过期后 check 报 approval_expired',
          r.get('ok') is False and r.get('reason') == 'approval_expired', r)
    r = ap.check(base_request())
    check('E04 别人的审批 → command_mismatch 或 no_approval',
          r.get('ok') is False and r.get('reason') in ('command_mismatch', 'no_approval'), r)

    # 篡改 action_hash：审批行绑定的与命令当前的不一致 → 不许消耗审批
    conn = sqlite3.connect(os.path.join(fx['data'], 'platform.db'))
    conn.execute("UPDATE commands SET action_hash = ? WHERE command_id = ?",
                 ('sha256:' + '0' * 64, 'cmd_self'))
    conn.commit()
    conn.close()
    r = ap.approve(a_self['approval']['approval_id'], actor={'type': 'human', 'id': 'another_human'})
    check('E05 action_hash 不一致被拒',
          r.get('ok') is False and r.get('code') == 'action_hash_mismatch', r)
    check('E06 不一致时审批保持 pending',
          ap.get(a_self['approval']['approval_id'])['state'] == 'pending')

    ap.mark_used(aid)
    check('E07 mark_used 后 used_at 有值', bool(ap.get(aid).get('used_at')))
    r = ap.check(cs.get(cid))
    check('E08 用过的审批 → approval_already_used',
          r.get('ok') is False and r.get('reason') == 'approval_already_used', r)
    try:
        ap.mark_used(aid)
        check('E09 重复 mark_used 要抛错', False, '没有抛错')
    except PlatformError:
        check('E09 重复 mark_used 要抛错', True)

    print('== F 过期与拒绝 ==')
    cmd_x = cs.propose(base_request(command_id='cmd_x'))
    a_x = ap.request(cs.get('cmd_x'), ttl_seconds=1)
    aid_x = a_x['approval']['approval_id']
    n0 = len(types_of(store))
    expired = ap.expire_due(now='2999-01-01T00:00:00.000+08:00')
    check('F01 expire_due 找到过期的审批', aid_x in expired, expired)
    check('F02 过期后审批 expired、命令 expired',
          ap.get(aid_x)['state'] == 'expired' and cs.get('cmd_x')['state'] == 'expired')
    new_events = events_of(store)[n0:]
    expired_for_x = [p for t, p in new_events
                     if t == 'command.expired' and str((p or {}).get('command_id')) == 'cmd_x']
    check('F03 过期落 command.expired（cmd_x 恰好一条）', len(expired_for_x) == 1,
          [t for t, _ in new_events])
    r = ap.approve(aid_x, actor={'type': 'human', 'id': 'xu'})
    check('F04 过期后再批准报 expired', r.get('code') == 'expired', r)

    cmd_r = cs.propose(base_request(command_id='cmd_r'))
    a_r = ap.request(cs.get('cmd_r'))
    aid_r = a_r['approval']['approval_id']
    n0 = len(types_of(store))
    r = ap.reject(aid_r, actor={'type': 'assistant', 'id': 'assistant:helper'})
    check('F05 助手拒绝被拒', r.get('code') == 'actor_not_human', r)
    r = ap.reject(aid_r, actor={'type': 'human', 'id': 'xu'})
    check('F06 人类拒绝成功', r.get('ok') is True and r.get('code') == 'rejected', r)
    check('F07 拒绝后审批 denied、命令 rejected',
          ap.get(aid_r)['state'] == 'denied' and cs.get('cmd_r')['state'] == 'rejected')
    check('F08 拒绝落两条事件',
          types_of(store)[n0 + 1:] == ['approval.denied', 'command.denied'],
          types_of(store)[n0:])

    print('== G L1 与脱敏 ==')
    cmd_l1 = cs.propose(base_request(command_id='cmd_l1', type='run.validate',
                                     target={'kind': 'workflow', 'id': 'wf'}))
    try:
        ap.request(cs.get('cmd_l1'))
        check('G01 L1 命令不许建审批', False, '没有抛错')
    except PlatformError:
        check('G01 L1 命令不许建审批', True)
    cmd_s = cs.propose(base_request(command_id='cmd_s'))
    a_s = ap.request(cs.get('cmd_s'))
    ap.approve(a_s['approval']['approval_id'],
               actor={'type': 'human', 'id': 'sk-ABCDEFGH12345678'})
    stored = ap.get(a_s['approval']['approval_id']).get('approver')
    if isinstance(stored, str):
        stored = json.loads(stored)
    check('G02 落盘的批准人已脱敏',
          isinstance(stored, dict) and stored.get('id') == '***', stored)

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
