#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M3-T1 独立抽查：工作流解析与三层状态机。

不采信子代理自己的测试；每一条都对着 M3 契约第 4、5 节自己验。
运行：python3 tests/probes/flow_state_spotcheck.py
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

import flowpkg  # noqa: E402
import runner.flow as flow_mod  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner.flow import load_flow, unsupported_nodes  # noqa: E402
from runner.state import (  # noqa: E402
    ATTEMPT_STATES,
    END_REASONS,
    RUN_STATES,
    STAGE_STATES,
    StateStore,
)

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


def expect_error(name, fn, category=ErrorCategory.PRECONDITION_FAILED):
    try:
        fn()
    except PlatformError as exc:
        check(name, exc.category == category, '分类是 %s' % exc.category)
        return exc
    except Exception as exc:
        check(name, False, '抛的不是 PlatformError：%r' % (exc,))
        return None
    check(name, False, '没有抛错')
    return None


def stage_node(nid, inputs=(), outputs=()):
    return {
        'id': nid,
        'type': 'agent_stage',
        'title': nid,
        'role': 'writer',
        'prompt': {'template': 'do it', 'variables': []},
        'inputs': list(inputs),
        'outputs': list(outputs),
    }


def in_port(pid, frm):
    return {'id': pid, 'type': 'file', 'label': pid, 'from': frm}


def out_port(pid):
    return {'id': pid, 'type': 'file', 'label': pid, 'path': pid + '.md', 'required': True}


def mini(nodes, fmt='cafe.flow', version='1.0.0'):
    return {
        'format': fmt,
        'format_version': version,
        'identity': {'id': 'spot', 'name': '抽查包', 'version': '0.0.1'},
        'roles': {'writer': {'needs': ['prompt']}},
        'nodes': nodes,
    }


def build_pkg(base, data):
    pkg = os.path.join(base, data['identity']['id'])
    os.makedirs(pkg, exist_ok=True)
    with open(os.path.join(pkg, 'flow.json'), 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(pkg, 'meta.json'), 'w', encoding='utf-8') as fh:
        json.dump({'id': data['identity']['id'], 'name': data['identity']['name'],
                   'version': data['identity']['version']}, fh, ensure_ascii=False)
    flowpkg.write_manifest(pkg)
    return pkg


# ---------------- A 工作流解析 ----------------

print('A 工作流解析')

PKG = os.path.join(ROOT, 'examples', 'flow-packages', 'review-then-fix')
flow = load_flow(PKG)
check('A1 好包能解析', flow is not None)
check('A1 workflow_hash 用 flowpkg 的实现',
      flow.workflow_hash == flowpkg.workflow_hash(PKG), flow.workflow_hash)
ids = [n.id for n in flow.nodes]
check('A1 六个节点都在',
      set(ids) == {'n_plan', 'n_discuss', 'n_review', 'n_fix', 'n_verify', 'n_approve'}, str(ids))
check('A1 节点不重复', len(ids) == len(set(ids)))
unsup = [n.id for n in unsupported_nodes(flow)]
check('A1 认出 discussion_pool 与 human', unsup == ['n_discuss', 'n_approve'], str(unsup))

pos = {n.id: i for i, n in enumerate(flow.nodes)}
bad = []
for n in flow.nodes:
    for p in n.inputs:
        if p.from_ref:
            src = p.from_ref.split('.', 1)[0]
            if src in pos and pos[src] >= pos[n.id]:
                bad.append('%s 依赖 %s' % (n.id, src))
check('A2 拓扑序：上游排在下有之前', not bad, str(bad))

by_id = {n.id: n for n in flow.nodes}
n_plan = by_id['n_plan']
n_review = by_id['n_review']
n_fix = by_id['n_fix']
n_verify = by_id['n_verify']
check('A3 模板取自 prompt.template', 'input.brief' in n_plan.prompt_template, repr(n_plan.prompt_template))
check('A3 变量取自 prompt.variables', n_plan.prompt_variables == ('input.brief',), str(n_plan.prompt_variables))
check('A3 system_file 取自 prompt.system_file',
      n_plan.system_file == 'prompts/planner.system.md', str(n_plan.system_file))
check('A3 外部输入 from_ref 为 None', n_plan.inputs[0].from_ref is None)
check('A3 输出端口带 path 与 required',
      n_plan.outputs[0].path == 'plan.md' and n_plan.outputs[0].required is True)
check('A3 输出端口没有 from_ref', all(p.from_ref is None for n in flow.nodes for p in n.outputs))
check('A3 json 输出带 schema',
      n_review.outputs[0].schema == 'schemas/mustfix-review.v1.json', str(n_review.outputs[0].schema))
check('A3 上游输入 from_ref 保留',
      n_review.inputs[0].from_ref == 'n_discuss.consensus', str(n_review.inputs[0].from_ref))
check('A3 must_fix 读到了', n_review.must_fix is True and n_plan.must_fix is False)
check('A3 worktree 读到了', n_fix.worktree is True and n_plan.worktree is False)
check('A3 gate 读到了',
      isinstance(n_verify.gate, dict) and n_verify.gate.get('kind') == 'all-mustfix-closed',
      str(n_verify.gate))
check('A3 mode 与 role 读到了', n_fix.mode == 'edit' and n_fix.role == 'fixer')
check('A3 timeout 与 budget 读到了',
      n_plan.timeout_s == 900 and n_plan.budget_tokens == 200000)

check('A4 角色 needs 变成元组',
      flow.roles.get('planner') == ('plan',) and flow.roles.get('reviewer') == ('readonly', 'forms'),
      str(flow.roles.get('reviewer')))
check('A4 runtime 读到了',
      flow.runtime.get('timeout_s') == 900 and flow.runtime.get('max_steps') == 60, str(flow.runtime))
check('A4 全局提示词带 apply_to',
      len(flow.globals_prompts) == 1
      and flow.globals_prompts[0].get('apply_to') == 'all'
      and flow.globals_prompts[0].get('id') == 'gp_no_fabricate',
      str(flow.globals_prompts))
check('A4 身份读到了', flow.id == 'review-then-fix' and flow.version == '1.0.0')

try:
    flow.id = 'x'
    check('A5 Flow 不可变', False, '居然能改')
except Exception:
    check('A5 Flow 不可变', True)

BAD = os.path.join(ROOT, 'examples', 'flow-packages', 'broken-sample')
exc = expect_error('A6 坏包被拒（PRECONDITION_FAILED）', lambda: load_flow(BAD))
if exc is not None:
    check('A6 details 带校验结论',
          bool(exc.details.get('findings')) and bool(exc.details.get('codes')),
          json.dumps(exc.details, ensure_ascii=False)[:160])

tmp = tempfile.mkdtemp(prefix='cafe-t1-spot-')
try:
    nodes = [
        stage_node('n_c', inputs=[in_port('x', 'n_b.o')], outputs=[out_port('o')]),
        stage_node('n_b', inputs=[in_port('y', 'n_a.o')], outputs=[out_port('o')]),
        stage_node('n_a', outputs=[out_port('o')]),
    ]
    pkg = build_pkg(tmp, mini(nodes))
    f2 = load_flow(pkg)
    order = [n.id for n in f2.nodes]
    check('A7 声明顺序反着也能排出拓扑序', order == ['n_a', 'n_b', 'n_c'], str(order))

    one = [stage_node('n_a', outputs=[out_port('o')])]
    pkg2 = build_pkg(os.path.join(tmp, 'v2'), mini(one, version='2.0.0'))
    expect_error('A8 format_version 主版本 2 被拒', lambda: load_flow(pkg2))
    pkg3 = build_pkg(os.path.join(tmp, 'fmt'), mini(one, fmt='other.flow'))
    expect_error('A9 format 不是 cafe.flow 被拒', lambda: load_flow(pkg3))

    cyc_a = flow_mod._node(stage_node('a', inputs=[in_port('x', 'b.o')], outputs=[out_port('o')]))
    cyc_b = flow_mod._node(stage_node('b', inputs=[in_port('y', 'a.o')], outputs=[out_port('o')]))
    expect_error('A10 环由 _topo_sort 兜住', lambda: flow_mod._topo_sort([cyc_a, cyc_b]))

    expect_error('A11 不存在的包目录被拒',
                 lambda: load_flow(os.path.join(tmp, 'no-such-pkg')))

    # ---------------- B 三层状态机 ----------------

    print('B 三层状态机')

    data_dir = os.path.join(tmp, 'data')
    store = EventStore(data_dir)
    st = StateStore(store)

    def evs(run_id=None, typ=None, attempt_id=None):
        out = []
        for e in store.read(0, 100000):
            d = e.to_dict()
            if run_id is not None and d.get('run_id') != run_id:
                continue
            if typ is not None and d.get('type') != typ:
                continue
            if attempt_id is not None and d.get('attempt_id') != attempt_id:
                continue
            out.append(d)
        return out

    need_run = {'created', 'initialized', 'checked', 'bound', 'running', 'waiting_human',
                'succeeded', 'blocked', 'failed', 'cancelling', 'cancelled'}
    need_stage = {'pending', 'dispatching', 'running', 'gating', 'succeeded',
                  'waiting_permission', 'waiting_question', 'waiting_human', 'retry_wait',
                  'blocked', 'failed', 'cancelled'}
    need_att = {'created', 'starting', 'active', 'cancelling', 'ended'}
    need_end = {'completed', 'error', 'timeout', 'cancelled', 'usage_limit',
                'protocol_error', 'process_lost'}
    check('B1 Run 状态集合齐', need_run <= set(RUN_STATES), str(sorted(need_run - set(RUN_STATES))))
    check('B1 Stage 状态集合齐', need_stage <= set(STAGE_STATES), str(sorted(need_stage - set(STAGE_STATES))))
    check('B1 Attempt 状态集合齐', need_att <= set(ATTEMPT_STATES), str(sorted(need_att - set(ATTEMPT_STATES))))
    check('B1 结束原因集合齐', need_end <= set(END_REASONS), str(sorted(need_end - set(END_REASONS))))

    RID = 'run_spot'
    HASH = 'sha256:' + '0' * 64
    st.create_run(run_id=RID, workflow_id='w', workflow_hash=HASH, project=tmp, data_dir=data_dir)
    check('B2 新建 Run 是 created', st.get_run(RID)['state'] == 'created')
    for s in ('initialized', 'checked', 'bound', 'running', 'succeeded'):
        st.transition_run(RID, s)
    check('B2 Run 主干走通', st.get_run(RID)['state'] == 'succeeded')
    run_evs = evs(run_id=RID, typ='run.state.changed')
    check('B2 每次迁移一条事件', len(run_evs) == 5, str(len(run_evs)))
    check('B2 事件 from 与 to 首尾相接',
          run_evs[0]['payload']['from'] == 'created'
          and all(run_evs[i]['payload']['to'] == run_evs[i + 1]['payload']['from']
                  for i in range(len(run_evs) - 1)),
          str([e['payload'] for e in run_evs]))
    check('B2 最后一条事件与投影一致',
          run_evs[-1]['payload']['to'] == st.get_run(RID)['state'])

    RID2 = 'run_bad'
    st.create_run(run_id=RID2, workflow_id='w', workflow_hash=HASH, project=tmp, data_dir=data_dir)
    before = len(evs(run_id=RID2))
    expect_error('B3 非法迁移 created 到 succeeded 被拒', lambda: st.transition_run(RID2, 'succeeded'))
    check('B3 被拒后投影没变', st.get_run(RID2)['state'] == 'created')
    check('B3 被拒后没留事件', len(evs(run_id=RID2)) == before, str(len(evs(run_id=RID2))))

    expect_error('B4 终态不能再迁移', lambda: st.transition_run(RID, 'running'))
    expect_error('B5 未知状态被拒', lambda: st.transition_run(RID2, 'no_such_state'))

    SID = 'stg_spot'
    st.create_stage(stage_id=SID, run_id=RID2, node_id='n_a', role='writer', mode='edit', worktree=True)
    check('B6 新建 Stage 是 pending', st.get_stage(SID)['state'] == 'pending')
    check('B6 worktree 落库', st.get_stage(SID)['worktree'] == 1)
    for s in ('dispatching', 'running', 'gating', 'succeeded'):
        st.transition_stage(SID, s)
    check('B6 Stage 主干走通', st.get_stage(SID)['state'] == 'succeeded')

    SID2 = 'stg_direct'
    st.create_stage(stage_id=SID2, run_id=RID2, node_id='n_b', role='writer', mode=None, worktree=False)
    st.transition_stage(SID2, 'dispatching')
    st.transition_stage(SID2, 'running')
    expect_error('B6 running 不能直接到 succeeded（必须过 gating）',
                 lambda: st.transition_stage(SID2, 'succeeded'))

    AID = 'att_spot'
    st.create_attempt(attempt_id=AID, stage_id=SID, agent_id='agent_1')
    check('B7 新建 Attempt 是 created', st.get_attempt(AID)['state'] == 'created')
    expect_error('B7 非 ended 不许带 end_reason',
                 lambda: st.transition_attempt(AID, 'starting', end_reason='completed'))
    st.transition_attempt(AID, 'starting')
    st.transition_attempt(AID, 'active')
    expect_error('B7 ended 必须带 end_reason', lambda: st.transition_attempt(AID, 'ended'))
    expect_error('B7 未知 end_reason 被拒',
                 lambda: st.transition_attempt(AID, 'ended', end_reason='nope'))
    st.transition_attempt(AID, 'ended', end_reason='completed')
    check('B7 end_reason 落库', st.get_attempt(AID)['end_reason'] == 'completed')
    att_evs = evs(attempt_id=AID, typ='attempt.state.changed')
    check('B7 事件带 end_reason', att_evs[-1]['payload']['end_reason'] == 'completed')
    check('B7 事件带 run_id 与 stage_id',
          att_evs[-1]['run_id'] == RID2 and att_evs[-1]['stage_id'] == SID)
    snap_att = [(e['seq'], json.dumps(e['payload'], sort_keys=True)) for e in evs(attempt_id=AID)]

    def replay(typ, key_field, ident):
        out = []
        for e in store.read(0, 100000):
            d = e.to_dict()
            if d.get('type') == typ and d.get(key_field) == ident:
                out.append(d['payload']['to'])
        return out

    check('B8 事件重放与 Run 投影一致',
          replay('run.state.changed', 'run_id', RID)[-1] == st.get_run(RID)['state'])
    check('B8 事件重放与 Stage 投影一致',
          replay('stage.state.changed', 'stage_id', SID)[-1] == st.get_stage(SID)['state'])
    check('B8 事件重放与 Attempt 投影一致',
          replay('attempt.state.changed', 'attempt_id', AID)[-1] == st.get_attempt(AID)['state'])

    RID3 = 'run_tx'
    st.create_run(run_id=RID3, workflow_id='w', workflow_hash=HASH, project=tmp, data_dir=data_dir)
    n_before = len(evs(run_id=RID3))
    orig = store._insert_event

    def boom(*a, **k):
        raise RuntimeError('抽查：事件写入故意失败')

    store._insert_event = boom
    try:
        st.transition_run(RID3, 'initialized')
        check('B9 事件写失败时迁移必须失败', False, '居然成功了')
    except Exception:
        check('B9 事件写失败时迁移失败', True)
    finally:
        store._insert_event = orig
    check('B9 回滚后投影没变', st.get_run(RID3)['state'] == 'created')
    check('B9 回滚后没留事件', len(evs(run_id=RID3)) == n_before, str(len(evs(run_id=RID3))))

    st.transition_run(RID3, 'initialized', reason='抽查理由')
    check('B16 reason 落进事件',
          evs(run_id=RID3, typ='run.state.changed')[-1]['payload'].get('reason') == '抽查理由')
    check('B16 reason 落进投影', st.get_run(RID3)['reason'] == '抽查理由')

    AID2 = 'att_two'
    st.create_attempt(attempt_id=AID2, stage_id=SID, agent_id='agent_1')
    SID3 = 'stg_agent'
    st.create_stage(stage_id=SID3, run_id=RID2, node_id='n_c', role='writer', mode=None, worktree=False)
    expect_error('B10 同一 Agent 跨阶段也不能有两个活动 Attempt',
                 lambda: st.create_attempt(attempt_id='att_three', stage_id=SID3, agent_id='agent_1'))
    st.transition_attempt(AID2, 'starting')
    st.transition_attempt(AID2, 'active')
    st.transition_attempt(AID2, 'ended', end_reason='error')
    st.create_attempt(attempt_id='att_three', stage_id=SID3, agent_id='agent_1')
    check('B10 旧 Attempt 结束后可以重试', st.get_attempt('att_three')['state'] == 'created')
    expect_error('B10 同一 Stage 不能有两个活动 Attempt',
                 lambda: st.create_attempt(attempt_id='att_four', stage_id=SID3, agent_id='agent_2'))

    expect_error('B11 run_id 重复被拒',
                 lambda: st.create_run(run_id=RID2, workflow_id='w', workflow_hash=HASH,
                                       project=tmp, data_dir=data_dir))
    expect_error('B11 stage_id 重复被拒',
                 lambda: st.create_stage(stage_id=SID, run_id=RID2, node_id='x', role='r',
                                         mode=None, worktree=False))
    expect_error('B11 attempt_id 重复被拒',
                 lambda: st.create_attempt(attempt_id=AID, stage_id=SID, agent_id='agent_9'))

    expect_error('B12 给不存在的 Run 建 Stage 被拒',
                 lambda: st.create_stage(stage_id='stg_orphan', run_id='run_nope', node_id='x',
                                         role='r', mode=None, worktree=False))
    expect_error('B12 给不存在的 Stage 建 Attempt 被拒',
                 lambda: st.create_attempt(attempt_id='att_orphan', stage_id='stg_nope',
                                           agent_id='agent_9'))
    expect_error('B12 迁移不存在的 Run 被拒', lambda: st.transition_run('run_nope', 'initialized'))

    con = sqlite3.connect(os.path.join(data_dir, 'platform.db'))
    tables = set(r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'"))
    con.close()
    check('B13 投影表与事件表同库',
          {'events', 'runs', 'stages', 'attempts'} <= tables, str(sorted(tables)))

    allseq = [e.to_dict()['seq'] for e in store.read(0, 100000)]
    check('B14 事件 seq 严格递增',
          all(b > a for a, b in zip(allseq, allseq[1:])) and len(allseq) == len(set(allseq)),
          str(allseq[:6]))

    check('B15 重试没有改写旧 Attempt 的事件',
          [(e['seq'], json.dumps(e['payload'], sort_keys=True)) for e in evs(attempt_id=AID)] == snap_att)

    mirror = os.path.join(data_dir, 'runs', RID, 'events.jsonl')
    lines = []
    if os.path.isfile(mirror):
        with open(mirror, encoding='utf-8') as fh:
            lines = [json.loads(x) for x in fh if x.strip()]
    check('B17 镜像文件与事实库条数一致',
          len(lines) == len(evs(run_id=RID)), '%d 对 %d' % (len(lines), len(evs(run_id=RID))))

    store.close()
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('')
print('共 %d 项，不过 %d 项' % (count, len(problems)))
if problems:
    for p in problems:
        print('  不过：%s' % p)
    sys.exit(1)
print('独立抽查全过')
sys.exit(0)
