#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4-T2 独立抽查：mustFix 闭环。

不采信子代理自己的测试；每一条都对着 M4 契约第 6 节与第 3 节第 9、10 条自己验。
运行：python3 tests/probes/mustfix_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from runner.mustfix import (  # noqa: E402
    check_responses,
    check_verdicts,
    gate,
    parse_review,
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


STAGE = 'stg_01M9J3HZBQWBSGZS6T0PREM009'
SHORT = STAGE[-6:]


def item(i, **kw):
    base = {'id': i, 'location': 'src/a.py:12', 'problem': '问题', 'requirement': '要求'}
    base.update(kw)
    return base


print('A parse_review')

full = {'mustFix': [item('MF-1'), item('MF-2')]}
r = parse_review(full, stage_id=STAGE)
check('A1 正常评审解析零错误', r['errors'] == [] and len(r['items']) == 2, str(r['errors']))
check('A1 条目字段保留',
      r['items'][0]['location'] == 'src/a.py:12' and r['items'][0]['problem'] == '问题'
      and r['items'][0]['requirement'] == '要求', str(r['items'][0]))
check('A1 没有补编号', r['generated'] == [], str(r['generated']))

r = parse_review({'mustFix': [item('MF-1'), {'location': 'x', 'problem': 'p', 'requirement': 'q'}]},
                 stage_id=STAGE)
check('A2 缺 id 的条目被补编号', len(r['generated']) == 1, str(r['generated']))
check('A2 编号形如 MF-<末6位>-<n>',
      bool(re.fullmatch(r'MF-%s-\d+' % re.escape(SHORT), r['generated'][0])), r['generated'][0])
check('A2 补的编号进了 items', any(x['id'] == r['generated'][0] for x in r['items']),
      str([x['id'] for x in r['items']]))

r = parse_review({'mustFix': [{'id': 'MF-1'}, {'id': 'MF-2'}, {'location': 'y'}]}, stage_id=STAGE)
check('A3 编号从 1 开始按出现顺序', r['generated'] == ['MF-%s-1' % SHORT], str(r['generated']))

r = parse_review({'mustFix': [item('MF-%s-1' % SHORT), {'location': 'z'}]}, stage_id=STAGE)
check('A4 补的编号避开评审已有的编号',
      r['generated'] and r['generated'][0] != 'MF-%s-1' % SHORT, str(r['generated']))

for name, payload in [
    ('A5 空 mustFix 被拒', {'mustFix': []}),
    ('A6 没有 mustFix 字段被拒', {'verdict': 'pass'}),
    ('A7 mustFix 不是数组被拒', {'mustFix': 'none'}),
    ('A8 payload 不是对象被拒', ['not', 'a', 'dict']),
]:
    res = parse_review(payload, stage_id=STAGE)
    check(name, bool(res['errors']), str(res))

r = parse_review({'mustFix': [item('MF-1'), item('MF-1')]}, stage_id=STAGE)
check('A9 重复 id 算错误', bool(r['errors']) and 'MF-1' in ' '.join(r['errors']), str(r['errors']))

print('B check_responses')

items = [item('MF-1'), item('MF-2')]

good = [{'id': 'MF-1', 'status': 'fixed', 'reason': '改了', 'evidence': 'src/a.py:12'},
        {'id': 'MF-2', 'status': 'rejected', 'reason': '不成立', 'evidence': 'tests/t.py:3'}]
r = check_responses(items, good)
check('B1 全部回应且合规', r['ok'] is True and not r['unanswered'] and not r['invalid'], str(r))

r = check_responses(items, good[:1])
check('B2 漏回应一条被点名', r['ok'] is False and 'MF-2' in r['unanswered'], str(r))

r = check_responses(items, [good[0], {'id': 'MF-2', 'status': 'rejected', 'reason': '不成立'}])
check('B3 rejected 缺 evidence 算错', r['ok'] is False and bool(r['invalid'] or r['errors']), str(r))

r = check_responses(items, [good[0], {'id': 'MF-2', 'status': 'rejected', 'evidence': 'x'}])
check('B4 rejected 缺 reason 算错', r['ok'] is False and bool(r['invalid'] or r['errors']), str(r))

r = check_responses(items, good + [{'id': 'MF-9', 'status': 'fixed', 'reason': 'r', 'evidence': 'e'}])
check('B5 回应里出现不存在的 id 算错', r['ok'] is False, str(r))

r = check_responses(items, [good[0], {'id': 'MF-2', 'status': 'maybe', 'reason': 'r', 'evidence': 'e'}])
check('B6 非法 status 算错', r['ok'] is False, str(r))

r = check_responses(items, good + [good[0]])
check('B7 同一 id 回应两次算错', r['ok'] is False, str(r))

print('C check_verdicts')

allc = [{'id': 'MF-1', 'verdict': 'closed'}, {'id': 'MF-2', 'verdict': 'closed'}]
r = check_verdicts(items, allc)
check('C1 全部 closed', r['ok'] is True and not r['open'] and not r['missing'], str(r))

r = check_verdicts(items, [allc[0], {'id': 'MF-2', 'verdict': 'open'}])
check('C2 判 open 被点名', r['ok'] is False and 'MF-2' in r['open'], str(r))

r = check_verdicts(items, allc[:1])
check('C3 漏判定被点名', r['ok'] is False and 'MF-2' in r['missing'], str(r))

r = check_verdicts(items, allc + [{'id': 'MF-9', 'verdict': 'closed'}])
check('C4 判定里出现不存在的 id 算错', r['ok'] is False, str(r))

r = check_verdicts(items, [allc[0], {'id': 'MF-2', 'verdict': 'maybe'}])
check('C5 非法 verdict 算错', r['ok'] is False, str(r))

print('D gate')

r = gate(items, good, allc)
check('D1 全闭环放行', r['ok'] is True and not r['open'] and not r['unanswered'], str(r))

r = gate(items, good[:1], allc)
check('D2 有未回应就拦下', r['ok'] is False and 'MF-2' in r['unanswered'], str(r))
check('D2 原因里带 id', 'MF-2' in r['reason'], r['reason'])

r = gate(items, good, [allc[0], {'id': 'MF-2', 'verdict': 'open'}])
check('D3 有 open 就拦下', r['ok'] is False and 'MF-2' in r['open'], str(r))
check('D3 原因里带 id', 'MF-2' in r['reason'], r['reason'])

r = gate(items, [good[0], {'id': 'MF-2', 'status': 'rejected', 'reason': 'x'}], allc)
check('D4 回应不合规也拦下', r['ok'] is False, str(r))

r = gate([], [], [])
check('D5 没有评审条目时不能放行', r['ok'] is False, str(r))

print('')
print('共 %d 项，不过 %d 项' % (count, len(problems)))
if problems:
    for p in problems:
        print('  不过：%s' % p)
    sys.exit(1)
print('独立抽查全过')
sys.exit(0)
