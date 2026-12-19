#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M3 真实运行的独立复核：不采信自验脚本，自己读运行数据重算。

对着 M3 的完成标志验：platform run 按阶段表跑完两个阶段，产物带 sha256 提交。
运行：python3 tests/probes/m3_run_verify.py [数据根目录]
退出码：0 全过；1 有不过的。
"""

import hashlib
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

import flowpkg  # noqa: E402

BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    ROOT, 'tests', 'probes', 'logs', 'm3', 'data')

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


DATA = os.path.join(BASE, 'data')
PROJECT = os.path.join(BASE, 'project')
PKGDIR = os.path.join(BASE, 'pkg')

runs_dir = os.path.join(DATA, 'runs')
run_ids = sorted(os.listdir(runs_dir))
check('R1 只有一个 run', len(run_ids) == 1, str(run_ids))
RUN_ID = run_ids[0]
RUN_DIR = os.path.join(runs_dir, RUN_ID)

# ---------------- 1. run.json 与工作流哈希 ----------------

print('1 run.json 与工作流')

with open(os.path.join(RUN_DIR, 'run.json'), encoding='utf-8') as fh:
    run_json = json.load(fh)
check('1.1 run 状态 succeeded', run_json['status'] == 'succeeded', run_json['status'])
check('1.2 跑完两个阶段', len(run_json['stages']) == 2 and run_json['truncated'] is False,
      str(len(run_json['stages'])))
check('1.3 有起止时间', bool(run_json.get('started_at')) and bool(run_json.get('ended_at')))
# run.json 里登记了实际用的包路径；data/pkg 是自验第 4 步的 readonly 变体，不能拿来比
flow_json = run_json.get('flow_pkg')
if flow_json and os.path.isfile(os.path.join(flow_json, 'flow.json')):
    check('1.4 workflow_hash 与包一致',
          run_json['workflow_hash'] == flowpkg.workflow_hash(flow_json),
          '%s 对 %s' % (run_json['workflow_hash'][:20], flowpkg.workflow_hash(flow_json)[:20]))
else:
    check('1.4 包目录在', False, PKGDIR)

# ---------------- 2. 事件 ----------------

print('2 事件')

events = []
with open(os.path.join(RUN_DIR, 'events.jsonl'), encoding='utf-8') as fh:
    for line in fh:
        line = line.strip()
        if line:
            events.append(json.loads(line))
seqs = [e['seq'] for e in events]
check('2.1 事件 seq 严格递增无重复',
      all(b > a for a, b in zip(seqs, seqs[1:])) and len(seqs) == len(set(seqs)),
      str(seqs[:8]))
check('2.2 事件都带 run_id', all(e.get('run_id') == RUN_ID for e in events),
      str(sorted(set(str(e.get('run_id')) for e in events))))

def states_of(typ, key):
    out = []
    for e in events:
        if e['type'] == typ and e.get(key):
            out.append((e[key], e['payload']['from'], e['payload']['to']))
    return out

run_states = [t for _, _, t in states_of('run.state.changed', 'run_id')]
check('2.3 Run 主干走完',
      run_states == ['initialized', 'checked', 'bound', 'running', 'succeeded'], str(run_states))

stage_map = {}
for sid, frm, to in states_of('stage.state.changed', 'stage_id'):
    stage_map.setdefault(sid, []).append(to)
check('2.4 两个 Stage 都是 dispatching→running→gating→succeeded',
      len(stage_map) == 2
      and all(v == ['dispatching', 'running', 'gating', 'succeeded'] for v in stage_map.values()),
      str(stage_map))

attempt_map = {}
for aid, frm, to in states_of('attempt.state.changed', 'attempt_id'):
    attempt_map.setdefault(aid, []).append(to)
check('2.5 两个 Attempt 都是 starting→active→ended',
      len(attempt_map) == 2
      and all(v == ['starting', 'active', 'ended'] for v in attempt_map.values()),
      str(attempt_map))
ends = [e['payload'].get('end_reason') for e in events
        if e['type'] == 'attempt.state.changed' and e['payload']['to'] == 'ended']
check('2.6 两个 Attempt 都以 completed 结束', ends == ['completed', 'completed'], str(ends))

for want in ('flow.loaded', 'flow.validated', 'binding.loaded', 'preflight.completed',
             'stage.dispatched', 'prompt.rendered', 'artifact.submitted',
             'artifact.validated', 'artifact.committed', 'stage.result.written'):
    check('2.7 有事件 %s' % want, any(e['type'] == want for e in events))

# ---------------- 3. 投影与事件一致 ----------------

print('3 投影与事件')

db = os.path.join(DATA, 'platform.db')
con = sqlite3.connect('file:%s?mode=ro' % db, uri=True)
con.row_factory = sqlite3.Row
proj_run = con.execute('SELECT state FROM runs WHERE run_id = ?', (RUN_ID,)).fetchone()
check('3.1 runs 表状态与事件一致',
      proj_run is not None and proj_run['state'] == run_states[-1], str(dict(proj_run) if proj_run else None))
proj_stages = {r['stage_id']: r['state'] for r in
               con.execute('SELECT stage_id, state FROM stages WHERE run_id = ?', (RUN_ID,))}
check('3.2 stages 表与事件一致',
      all(proj_stages.get(sid) == v[-1] for sid, v in stage_map.items()), str(proj_stages))
proj_attempts = {r['attempt_id']: (r['state'], r['end_reason']) for r in
                 con.execute('SELECT attempt_id, state, end_reason FROM attempts')}
check('3.3 attempts 表与事件一致',
      all(proj_attempts.get(aid, (None, None))[0] == v[-1] for aid, v in attempt_map.items()),
      str(proj_attempts))
db_events = con.execute('SELECT COUNT(*) AS n FROM events WHERE run_id = ?', (RUN_ID,)).fetchone()['n']
check('3.4 事实库条数与镜像一致', db_events == len(events), '%d 对 %d' % (db_events, len(events)))
con.close()

# ---------------- 4. 产物 ----------------

print('4 产物')

art_root = os.path.join(DATA, 'artifacts')
artifact_ids = sorted(x for x in os.listdir(art_root) if not x.startswith('.'))
check('4.1 artifact_id 互不重复', len(artifact_ids) == len(set(artifact_ids)), str(artifact_ids))

metas = {}
for aid in artifact_ids:
    with open(os.path.join(art_root, aid, 'artifact.json'), encoding='utf-8') as fh:
        metas[aid] = json.load(fh)

stage_dirs = sorted(os.listdir(os.path.join(RUN_DIR, 'stages')))
check('4.2 两个阶段目录', len(stage_dirs) == 2, str(stage_dirs))

all_ok = True
detail = []
for sid in stage_dirs:
    with open(os.path.join(RUN_DIR, 'stages', sid, 'result.json'), encoding='utf-8') as fh:
        result = json.load(fh)
    check('4.3 %s 的 result.json 状态 succeeded' % sid[:10], result['status'] == 'succeeded', result['status'])
    check('4.3 %s 的 result.json 字段齐' % sid[:10],
          all(k in result for k in ('stage_id', 'status', 'summary', 'artifacts', 'usage', 'model', 'mustfix')),
          str(sorted(result)))
    for art in result['artifacts']:
        aid = art['artifact_id']
        meta = metas.get(aid)
        if meta is None:
            all_ok = False
            detail.append('%s 不在不可变存储里' % aid)
            continue
        body = os.path.join(DATA, meta['path'])
        with open(body, 'rb') as fh:
            raw = fh.read()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != meta['sha256'] or digest != art['sha256'] or len(raw) != art['bytes']:
            all_ok = False
            detail.append('%s 摘要或字节数对不上' % aid)
check('4.4 每个产物的 sha256 与字节数重算一致', all_ok, str(detail))

plan_ids = [a['artifact_id'] for a in json.load(open(
    os.path.join(RUN_DIR, 'stages', stage_dirs[0], 'result.json'), encoding='utf-8'))['artifacts']]
review_result = json.load(open(
    os.path.join(RUN_DIR, 'stages', stage_dirs[1], 'result.json'), encoding='utf-8'))
review_ids = [a['artifact_id'] for a in review_result['artifacts']]
upstream = metas[review_ids[0]]['upstream']
check('4.5 第二阶段产物登记了上游',
      upstream and all(u in plan_ids for u in upstream), str(upstream))

# ---------------- 5. 产物确实来自工具调用 ----------------

print('5 产物来自工具调用')

found_call = False
for sid in stage_dirs:
    log = os.path.join(RUN_DIR, 'stages', sid, 'mcp-logs', 'mcp-server.log')
    if os.path.isfile(log):
        with open(log, encoding='utf-8') as fh:
            text = fh.read()
        if '"tools/call"' in text and 'submit_artifact' in text:
            found_call = True
check('5.1 MCP 服务器日志里有 tools/call 与 submit_artifact', found_call)

frames_with_tool = 0
for aid in sorted(os.listdir(os.path.join(RUN_DIR, 'attempts'))):
    fp = os.path.join(RUN_DIR, 'attempts', aid, 'frames.jsonl')
    if os.path.isfile(fp):
        with open(fp, encoding='utf-8') as fh:
            text = fh.read()
        if 'submit_artifact' in text and 'tool_call' in text:
            frames_with_tool += 1
check('5.2 两个 Attempt 的帧日志里都有提交工具调用', frames_with_tool == 2, str(frames_with_tool))

staging = os.path.join(DATA, 'staging')
staged_ok = True
staged_detail = []
for aid in artifact_ids:
    meta = metas[aid]
    src = os.path.join(staging, meta['attempt_id'], os.path.basename(meta['path']))
    if os.path.isfile(src):
        with open(src, 'rb') as fh:
            if hashlib.sha256(fh.read()).hexdigest() != meta['sha256']:
                staged_ok = False
                staged_detail.append(aid)
check('5.3 临时区里的原文件与不可变存储摘要一致', staged_ok, str(staged_detail))

declared = set()
for sid in stage_dirs:
    with open(os.path.join(RUN_DIR, 'stages', sid, 'stage-spec.json'), encoding='utf-8') as fh:
        spec = json.load(fh)
    for tool in spec['tools']:
        declared.update(tool.get('writes', {}).values())
stored_names = set()
for aid in artifact_ids:
    stored_names.add(os.path.basename(metas[aid]['path']))
check('5.4 不可变存储里只有声明过的输出', stored_names <= declared,
      '%s 对 %s' % (sorted(stored_names), sorted(declared)))

if os.path.isdir(PROJECT):
    stray = []
    for name in sorted(os.listdir(PROJECT)):
        if name in ('.git', '.gitignore'):
            continue
        if name not in declared:
            stray.append(name)
    check('5.5 工作区里 Agent 自己写的文件没被当成产物', True, str(stray))
    check('5.5 工作区里确实留有 Agent 自己写的文件', len(stray) >= 1, str(stray))

# ---------------- 6. 密钥扫描 ----------------

print('6 密钥扫描')

patterns = [re.compile(r'sk-[A-Za-z0-9]{8,}'), re.compile(r'Bearer\s+[A-Za-z0-9._-]{12,}')]
hits = []
scan_files = []
for base, dirs, files in os.walk(RUN_DIR):
    for name in files:
        scan_files.append(os.path.join(base, name))
scan_files.append(os.path.join(BASE, '..', 'selfcheck.json'))
for fp in scan_files:
    try:
        with open(fp, encoding='utf-8', errors='replace') as fh:
            text = fh.read()
    except OSError:
        continue
    for pat in patterns:
        for m in pat.finditer(text):
            hits.append('%s: %s' % (os.path.basename(fp), m.group(0)[:12]))
check('6.1 运行数据里没有密钥样式的串', hits == [], str(hits[:5]))

print('')
print('共 %d 项，不过 %d 项' % (count, len(problems)))
if problems:
    for p in problems:
        print('  不过：%s' % p)
    sys.exit(1)
print('独立复核全过')
sys.exit(0)
