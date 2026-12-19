#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4-T5d 独立核查：不看自验脚本自己的结论，只从真实事件库里复核 M4 的完成标志。

核查对象：tests/probes/logs/m4/selfcheck-data/ 里的事件库（真实 Kimi 跑出来的）。
运行：python3 tests/probes/m4_selfcheck_verify.py
退出码：0 全部事实成立；1 有事实不成立；2 没有自验数据（不算通过）。
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from core.events import EventStore  # noqa: E402

LOG_DIR = os.path.join(ROOT, 'tests', 'probes', 'logs', 'm4')
REPORT = os.path.join(LOG_DIR, 'selfcheck.json')
DEFAULT_DATA = os.path.join(LOG_DIR, 'selfcheck-data')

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


def known_event_types():
    """从查看器的 TYPE_LABELS 与失败矩阵里取已知事件类型，作为封闭清单。"""
    known = set()
    viewer = os.path.join(ROOT, 'platform', 'web', 'event-viewer.html')
    if os.path.isfile(viewer):
        with open(viewer, encoding='utf-8') as f:
            text = f.read()
        for m in re.finditer(r'"([a-z0-9_.]+)"\s*:\s*"[^"]*"', text):
            name = m.group(1)
            if '.' in name and name.split('.')[0] in (
                    'project', 'process', 'acp', 'turn', 'agent', 'tool', 'permission',
                    'run', 'stage', 'attempt', 'flow', 'binding', 'preflight', 'prompt',
                    'artifact', 'readonly', 'mustfix', 'failure', 'outbox', 'mirror',
                    'command', 'approval'):
                known.add(name)
    try:
        from runner import failmatrix
        known |= set(failmatrix.EVENT_TYPES)
    except Exception:
        pass
    known |= {'run.state.changed', 'stage.state.changed', 'attempt.state.changed',
              'failure.classified', 'run.rejected', 'preflight.blocked',
              'outbox.enqueued', 'outbox.sent', 'outbox.ack', 'outbox.sync_unknown',
              'outbox.failed', 'mirror.failed'}
    return known


def main():
    data_root = DEFAULT_DATA
    report = None
    if os.path.isfile(REPORT):
        try:
            with open(REPORT, encoding='utf-8') as f:
                report = json.load(f)
            data_root = report.get('data_root') or DEFAULT_DATA
        except ValueError:
            report = None

    if not os.path.isdir(data_root) or not os.path.isfile(os.path.join(data_root, 'platform.db')):
        print('没有自验数据：%s' % data_root)
        return 2

    store = EventStore(data_root)
    events = store.read(after_seq=0, limit=200000)
    store.close()

    print('== V 事件库本身 ==')
    check('V01 事件库非空', len(events) > 0, len(events))
    seqs = [e.seq for e in events]
    check('V02 seq 严格递增无重复无缺口',
          seqs == sorted(seqs) and len(set(seqs)) == len(seqs) and
          (not seqs or seqs[-1] - seqs[0] == len(seqs) - 1),
          '范围 %s..%s，共 %d 条' % (seqs[0] if seqs else None, seqs[-1] if seqs else None, len(seqs)))
    known = known_event_types()
    types = sorted({e.type for e in events})
    unknown = [t for t in types if t not in known]
    check('V03 事件类型都在已知清单内', not unknown, unknown)

    blob = '\n'.join(json.dumps(e.to_dict(), ensure_ascii=False) for e in events)
    check('V04 事件里没有密钥样式的串',
          not re.search(r'sk-[A-Za-z0-9_\-]{8,}', blob) and
          not re.search(r'(?i)\bBearer\s+[A-Za-z0-9\-._~+/]+=*', blob))

    print('== W 完成标志一：只读阶段写请求被拒 ==')
    ro_stages = set()
    for e in events:
        if e.type == 'stage.dispatched' and str((e.payload or {}).get('mode') or '') in ('readonly', 'plan'):
            ro_stages.add(e.stage_id)
    check('W01 存在只读阶段', bool(ro_stages), sorted(x for x in ro_stages if x))
    denied_ro = [e for e in events
                 if e.type == 'permission.denied' and e.stage_id in ro_stages]
    check('W02 只读阶段有权限请求被拒', bool(denied_ro), len(denied_ro))
    write_cats = {'write', 'delete', 'command', 'credential', 'push_publish', 'unknown'}
    write_denied = [e for e in denied_ro
                    if str((e.payload or {}).get('category') or '') in write_cats]
    check('W03 被拒的里有写类请求', bool(write_denied),
          [str((e.payload or {}).get('category')) for e in denied_ro])
    submitted = [e for e in events
                 if e.type == 'artifact.committed' and e.stage_id in ro_stages]
    check('W04 只读阶段的产物成功提交（模式锁没牺牲交付）', bool(submitted), len(submitted))
    locks = [e for e in events if e.type == 'readonly.mode_lock']
    check('W05 模式锁结论有落盘', bool(locks), len(locks))

    print('== X 完成标志二：人为改文件后快照比对报失败 ==')
    violations = [e for e in events if e.type == 'readonly.violation']
    check('X01 存在 readonly.violation', bool(violations), len(violations))
    if violations:
        v = violations[0]
        text = json.dumps(v.payload or {}, ensure_ascii=False)
        check('X02 违规载荷里带差异路径',
              ('"changed"' in text or '"added"' in text or '"removed"' in text or '"diff"' in text),
              text[:200])
        stage_states = [str((e.payload or {}).get('to') or '')
                       for e in events
                       if e.type == 'stage.state.changed' and e.stage_id == v.stage_id]
        check('X03 违规的阶段终态是 failed', stage_states and stage_states[-1] == 'failed',
              stage_states[-3:])
        restore = [e for e in events if 'restore' in e.type or 'revert' in e.type]
        check('X04 没有自动还原', not restore, [e.type for e in restore])

    print('== Y 完成标志三：同步超时不重复提交 ==')
    ops = {}
    for e in events:
        if e.type.startswith('outbox.'):
            op_id = str((e.payload or {}).get('op_id') or '')
            if not op_id:
                continue
            rec = ops.setdefault(op_id, {'sent': 0, 'ack': 0, 'unknown': 0, 'failed': 0,
                                         'last': ''})
            kind = e.type.split('.', 1)[1]
            rec['last'] = kind
            if kind == 'sent':
                rec['sent'] += 1
            elif kind == 'ack':
                rec['ack'] += 1
            elif kind == 'sync_unknown':
                rec['unknown'] += 1
            elif kind == 'failed':
                rec['failed'] += 1
    check('Y01 事件库里有同步操作', bool(ops), len(ops))
    if ops:
        dup_ack = [k for k, v in ops.items() if v['ack'] > 1]
        check('Y02 没有同一个操作收到两次回执', not dup_ack, dup_ack)
        resend_after_ack = [k for k, v in ops.items() if v['ack'] >= 1 and v['sent'] > 1]
        check('Y03 没有回执之后再重发', not resend_after_ack, resend_after_ack)
        unknown_ops = [k for k, v in ops.items() if v['unknown'] > 0]
        if unknown_ops:
            over = [k for k in unknown_ops if ops[k]['sent'] > 3]
            check('Y04 状态不明的操作重发不超过 3 次', not over, over)

    print('== Z 报告完整性（只作提示，不作为通过依据） ==')
    if report is not None:
        steps = report.get('steps') or []
        check('Z01 报告里有五步', len(steps) == 5, len(steps))
        not_ok = [s.get('name') for s in steps if not s.get('ok')]
        check('Z02 报告里每步都自称通过', not not_ok, not_ok)
    else:
        print('  （没有 selfcheck.json，跳过 Z 组）')

    print('')
    print('独立核查 %d 项' % count)
    if problems:
        print('独立核查不过 %d 项：' % len(problems))
        for p in problems:
            print('  - ' + p)
        return 1
    print('独立核查全过')
    return 0


if __name__ == '__main__':
    sys.exit(main())
