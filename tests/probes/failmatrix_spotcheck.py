#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4-T3 独立抽查：失败矩阵。

不采信子代理自己的测试；每一条都对着 M4 契约第 7 节自己验。
运行：python3 tests/probes/failmatrix_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from runner import failmatrix as fm  # noqa: E402
from runner.failmatrix import FAILURE_MATRIX, classify, describe, validate  # noqa: E402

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


CONTRACT_KEYS = [
    'baseline_not_a_repo', 'workspace_dirty', 'flow_invalid', 'binding_missing_role',
    'harness_missing', 'preflight_blocked', 'handshake_timeout', 'turn_timeout',
    'usage_limit', 'permission_denied', 'readonly_violation', 'artifact_schema',
    'mustfix_open', 'sync_unknown', 'human_not_decided',
]
ALLOWED_TERMINAL = {'failed', 'blocked', 'waiting_human', None}

print('A 表本身')

check('A1 契约里的 15 个键一个不少',
      all(k in FAILURE_MATRIX for k in CONTRACT_KEYS),
      str([k for k in CONTRACT_KEYS if k not in FAILURE_MATRIX]))
check('A2 表里没有契约之外的键',
      set(FAILURE_MATRIX.keys()) == set(CONTRACT_KEYS),
      str(sorted(set(FAILURE_MATRIX.keys()) - set(CONTRACT_KEYS))))

for key in CONTRACT_KEYS:
    row = FAILURE_MATRIX[key]
    check('A3 %s 四个字段齐' % key,
          all(f in row for f in ('action', 'retryable', 'event', 'terminal')), str(dict(row)))
    check('A3 %s 的终态合法' % key, row['terminal'] in ALLOWED_TERMINAL, str(row['terminal']))
    check('A3 %s 有事件类型' % key, bool(row['event']) and '.' in str(row['event']), str(row['event']))
    check('A3 %s 的 retryable 是布尔' % key, isinstance(row['retryable'], bool), str(row['retryable']))

for key in ('handshake_timeout', 'turn_timeout', 'artifact_schema'):
    check('A4 重试类的 %s 有次数上限' % key,
          isinstance(FAILURE_MATRIX[key].get('max_retries'), int)
          and FAILURE_MATRIX[key]['max_retries'] >= 1,
          str(FAILURE_MATRIX[key].get('max_retries')))

check('A5 validate 通过', validate().get('ok') is True, str(validate()))

print('B classify')

for key in CONTRACT_KEYS:
    row = classify(key)
    check('B1 %s 原样命中' % key, row.get('category') == key or row.get('key') == key, str(row)[:160])

unknown = classify('完全没见过的失败')
check('B2 映射不到落到 unknown',
      unknown.get('category') == 'unknown' or unknown.get('key') == 'unknown', str(unknown)[:200])
check('B2 unknown 带标记', unknown.get('unknown') is True, str(unknown)[:200])
check('B2 unknown 的动作是 stop', unknown.get('action') == 'stop', str(unknown.get('action')))
check('B2 unknown 的终态是 failed', unknown.get('terminal') == 'failed', str(unknown.get('terminal')))
check('B2 unknown 不可重试', unknown.get('retryable') is False, str(unknown.get('retryable')))
check('B2 unknown 有事件类型', bool(unknown.get('event')), str(unknown.get('event')))

check('B3 空分类也落到 unknown', classify(None).get('unknown') is True, str(classify(None))[:160])
check('B3 数字分类也落到 unknown', classify(123).get('unknown') is True, str(classify(123))[:160])

exc = PlatformError(ErrorCategory.PRECONDITION_FAILED, '抽查错误')
row_exc = classify(exc)
check('B4 传 PlatformError 不炸且有结果', isinstance(row_exc, dict) and 'action' in row_exc, str(row_exc)[:200])
check('B4 结果的终态合法', row_exc.get('terminal') in ALLOWED_TERMINAL, str(row_exc.get('terminal')))

row_timeout = classify(ErrorCategory.TIMEOUT)
check('B5 超时分类不会落到 unknown 之外的无解状态',
      row_timeout.get('terminal') in ALLOWED_TERMINAL, str(row_timeout)[:200])

print('C describe')

for key in CONTRACT_KEYS:
    d = describe(FAILURE_MATRIX[key], category=key)
    check('C1 %s 的 describe 字段齐' % key,
          all(f in d for f in ('category', 'action', 'retryable', 'terminal', 'event')), str(d)[:160])

d_unknown = describe(unknown, category='unknown')
check('C2 unknown 的 describe 带标记', d_unknown.get('unknown') is True, str(d_unknown)[:200])

print('D 不许卡住不动')

for key in CONTRACT_KEYS:
    row = FAILURE_MATRIX[key]
    if row['terminal'] is None:
        check('D1 %s 终态为空时必须写明下一步动作' % key,
              bool(row.get('action')) and row['action'] != 'stop', str(dict(row)))
    else:
        check('D1 %s 有终态' % key, row['terminal'] in ALLOWED_TERMINAL, str(row['terminal']))

print('')
print('共 %d 项，不过 %d 项' % (count, len(problems)))
if problems:
    for p in problems:
        print('  不过：%s' % p)
    sys.exit(1)
print('独立抽查全过')
sys.exit(0)
