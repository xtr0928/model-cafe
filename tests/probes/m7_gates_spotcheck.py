#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T2 独立抽查：四道闸判定（gates.judge）与档案写回（apply_to_profile）。

不采信子代理自己的测试。按 M7 契约第 4 节的判定表与「保守原则」逐条验：
四项证据齐全才 passed；字段缺失、类型不对、写成"未跑"一律判缺；
判定不抛异常；apply_to_profile 不改传入对象、不写密钥值；
与 T1 的 missing_gates 对同一份证据得出同样的缺项集合。
运行：python3 tests/probes/m7_gates_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import copy
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from providers import gates as G  # noqa: E402
from providers import profiles as P  # noqa: E402

problems = []
count = 0

REMOVE = object()
FOUR = ('tool_calls', 'streaming', 'context_params', 'min_e2e')


def check(name, cond, detail=''):
    global count
    count += 1
    if cond:
        print('  通过  %s' % name)
    else:
        print('  不过  %s  %s' % (name, detail))
        problems.append('%s %s' % (name, detail))


def full_evidence(**over):
    """一份四项齐全的证据；over 里给 REMOVE 就是把那一段删掉。"""
    ev = {
        'tool_calls': {
            'status': 'ok',
            'tool_call_events': [{'toolCallId': 'tc_1', 'title': 'read file'}],
        },
        'streaming': {
            'status': 'ok',
            'chunks': 3,
            'final_text_complete': True,
            'seq': [1, 2, 3],
        },
        'context_params': {
            'status': 'ok',
            'accepted': True,
            'config_options': [{'id': 'opt_1'}],
            'model_listed': True,
        },
        'min_e2e': {
            'status': 'succeeded',
            'artifact_sha256': 'a' * 64,
            'artifact_bytes': 12,
        },
    }
    for key, value in over.items():
        if value is REMOVE:
            ev.pop(key, None)
        else:
            ev[key] = value
    return ev


def expect(name, evidence, want_missing, want_passed):
    """判定一份证据：不该抛异常，missing 与 passed 都要对。"""
    try:
        verdict = G.judge(evidence)
    except Exception as exc:  # noqa: BLE001 - 判定不许抛异常
        check(name + ' 判定不抛异常', False, repr(exc))
        return None
    check(name + ' passed', verdict.get('passed') is want_passed, verdict.get('passed'))
    check(name + ' missing', verdict.get('missing') == list(want_missing), verdict.get('missing'))
    gates = verdict.get('gates')
    ok_shape = (
        isinstance(gates, dict)
        and tuple(gates.keys()) == FOUR
        and all(
            isinstance(gates[n], dict)
            and isinstance(gates[n].get('ok'), bool)
            and isinstance(gates[n].get('reason'), str)
            and gates[n].get('reason') != ''
            for n in FOUR
        )
    )
    check(name + ' gates 形状', ok_shape, gates)
    return verdict


def section(title):
    print('== %s ==' % title)


def main():
    section('A 基础形状')
    check('A01 GATE_NAMES 就是四道闸且顺序固定',
          tuple(G.GATE_NAMES) == FOUR, G.GATE_NAMES)
    check('A02 与 T1 的 GATES 一致', tuple(P.GATES) == tuple(G.GATE_NAMES),
          (P.GATES, G.GATE_NAMES))

    section('B 四项齐全')
    v_full = expect('B01 四项齐全', full_evidence(), [], True)
    if v_full is not None:
        check('B02 四项齐全时每闸 ok 都是真',
              all(v_full['gates'][n]['ok'] is True for n in FOUR), v_full['gates'])

    section('C tool_calls 的缺法')
    expect('C01 整段缺失', full_evidence(tool_calls=REMOVE), ['tool_calls'], False)
    expect('C02 事件列表为空（只有文字说"我会调用"）',
           full_evidence(tool_calls={'status': 'ok', 'tool_call_events': [],
                                     'text': '我会调用工具'}),
           ['tool_calls'], False)
    expect('C03 事件不是列表',
           full_evidence(tool_calls={'status': 'ok', 'tool_call_events': 'tc_1'}),
           ['tool_calls'], False)
    expect('C04 某条缺 toolCallId',
           full_evidence(tool_calls={'status': 'ok',
                                     'tool_call_events': [{'title': 'read file'}]}),
           ['tool_calls'], False)
    expect('C05 某条缺 title',
           full_evidence(tool_calls={'status': 'ok',
                                     'tool_call_events': [{'toolCallId': 'tc_1'}]}),
           ['tool_calls'], False)
    expect('C06 toolCallId 是空串',
           full_evidence(tool_calls={'status': 'ok',
                                     'tool_call_events': [{'toolCallId': '  ', 'title': 'x'}]}),
           ['tool_calls'], False)
    expect('C07 某条不是对象',
           full_evidence(tool_calls={'status': 'ok', 'tool_call_events': ['tc_1']}),
           ['tool_calls'], False)
    expect('C08 status 写 unknown',
           full_evidence(tool_calls={'status': 'unknown',
                                     'tool_call_events': [{'toolCallId': 'tc_1', 'title': 'x'}]}),
           ['tool_calls'], False)
    expect('C09 status 写 skipped',
           full_evidence(tool_calls={'status': 'skipped',
                                     'tool_call_events': [{'toolCallId': 'tc_1', 'title': 'x'}]}),
           ['tool_calls'], False)
    expect('C10 status 是 None',
           full_evidence(tool_calls={'status': None,
                                     'tool_call_events': [{'toolCallId': 'tc_1', 'title': 'x'}]}),
           ['tool_calls'], False)
    expect('C11 第二条缺字段（第一条齐全不算过）',
           full_evidence(tool_calls={'status': 'ok',
                                     'tool_call_events': [{'toolCallId': 'tc_1', 'title': 'x'},
                                                           {'toolCallId': 'tc_2'}]}),
           ['tool_calls'], False)

    section('D streaming 的缺法')
    expect('D01 整段缺失', full_evidence(streaming=REMOVE), ['streaming'], False)
    expect('D02 只有一块分片',
           full_evidence(streaming={'status': 'ok', 'chunks': 1,
                                    'final_text_complete': True, 'seq': [1]}),
           ['streaming'], False)
    expect('D03 零块分片',
           full_evidence(streaming={'status': 'ok', 'chunks': 0,
                                    'final_text_complete': True, 'seq': [1]}),
           ['streaming'], False)
    expect('D04 chunks 是字符串',
           full_evidence(streaming={'status': 'ok', 'chunks': '3',
                                    'final_text_complete': True, 'seq': [1, 2, 3]}),
           ['streaming'], False)
    expect('D05 chunks 是布尔',
           full_evidence(streaming={'status': 'ok', 'chunks': True,
                                    'final_text_complete': True, 'seq': [1, 2]}),
           ['streaming'], False)
    expect('D06 final_text_complete 是字符串 "true"',
           full_evidence(streaming={'status': 'ok', 'chunks': 3,
                                    'final_text_complete': 'true', 'seq': [1, 2, 3]}),
           ['streaming'], False)
    expect('D07 final_text_complete 是 1',
           full_evidence(streaming={'status': 'ok', 'chunks': 3,
                                    'final_text_complete': 1, 'seq': [1, 2, 3]}),
           ['streaming'], False)
    expect('D08 seq 乱序',
           full_evidence(streaming={'status': 'ok', 'chunks': 3,
                                    'final_text_complete': True, 'seq': [1, 3, 2]}),
           ['streaming'], False)
    expect('D09 seq 相等（不是递增）',
           full_evidence(streaming={'status': 'ok', 'chunks': 3,
                                    'final_text_complete': True, 'seq': [1, 1, 2]}),
           ['streaming'], False)
    expect('D10 seq 是空列表',
           full_evidence(streaming={'status': 'ok', 'chunks': 3,
                                    'final_text_complete': True, 'seq': []}),
           ['streaming'], False)
    expect('D11 seq 里有非整数',
           full_evidence(streaming={'status': 'ok', 'chunks': 3,
                                    'final_text_complete': True, 'seq': [1, '2', 3]}),
           ['streaming'], False)
    expect('D12 没有 seq 列表也没有 seq_monotonic',
           full_evidence(streaming={'status': 'ok', 'chunks': 3,
                                    'final_text_complete': True}),
           ['streaming'], False)
    expect('D13 没有 seq 列表但 seq_monotonic 是字符串',
           full_evidence(streaming={'status': 'ok', 'chunks': 3,
                                    'final_text_complete': True, 'seq_monotonic': 'true'}),
           ['streaming'], False)
    expect('D14 没有 seq 列表但 seq_monotonic 是显式 True',
           full_evidence(streaming={'status': 'ok', 'chunks': 3,
                                    'final_text_complete': True, 'seq_monotonic': True}),
           [], True)
    expect('D15 status 写 unknown',
           full_evidence(streaming={'status': 'unknown', 'chunks': 3,
                                    'final_text_complete': True, 'seq': [1, 2, 3]}),
           ['streaming'], False)

    section('E context_params 的缺法')
    expect('E01 整段缺失', full_evidence(context_params=REMOVE), ['context_params'], False)
    expect('E02 accepted 是字符串',
           full_evidence(context_params={'status': 'ok', 'accepted': 'true',
                                         'config_options': [{'id': 'x'}],
                                         'model_listed': True}),
           ['context_params'], False)
    expect('E03 config_options 是空列表',
           full_evidence(context_params={'status': 'ok', 'accepted': True,
                                         'config_options': [], 'model_listed': True}),
           ['context_params'], False)
    expect('E04 config_options 缺失',
           full_evidence(context_params={'status': 'ok', 'accepted': True,
                                         'model_listed': True}),
           ['context_params'], False)
    expect('E05 model_listed 是假',
           full_evidence(context_params={'status': 'ok', 'accepted': True,
                                         'config_options': [{'id': 'x'}],
                                         'model_listed': False}),
           ['context_params'], False)
    expect('E06 model_listed 是字符串',
           full_evidence(context_params={'status': 'ok', 'accepted': True,
                                         'config_options': [{'id': 'x'}],
                                         'model_listed': 'true'}),
           ['context_params'], False)

    section('F min_e2e 的缺法')
    expect('F01 整段缺失', full_evidence(min_e2e=REMOVE), ['min_e2e'], False)
    expect('F02 sha256 只有 63 位',
           full_evidence(min_e2e={'status': 'succeeded', 'artifact_sha256': 'a' * 63,
                                  'artifact_bytes': 12}),
           ['min_e2e'], False)
    expect('F03 sha256 有 65 位',
           full_evidence(min_e2e={'status': 'succeeded', 'artifact_sha256': 'a' * 65,
                                  'artifact_bytes': 12}),
           ['min_e2e'], False)
    expect('F04 sha256 含非十六进制',
           full_evidence(min_e2e={'status': 'succeeded', 'artifact_sha256': 'z' * 64,
                                  'artifact_bytes': 12}),
           ['min_e2e'], False)
    expect('F05 sha256 不是字符串',
           full_evidence(min_e2e={'status': 'succeeded', 'artifact_sha256': 123,
                                  'artifact_bytes': 12}),
           ['min_e2e'], False)
    expect('F06 字节数是 0',
           full_evidence(min_e2e={'status': 'succeeded', 'artifact_sha256': 'a' * 64,
                                  'artifact_bytes': 0}),
           ['min_e2e'], False)
    expect('F07 字节数是负数',
           full_evidence(min_e2e={'status': 'succeeded', 'artifact_sha256': 'a' * 64,
                                  'artifact_bytes': -1}),
           ['min_e2e'], False)
    expect('F08 字节数是字符串',
           full_evidence(min_e2e={'status': 'succeeded', 'artifact_sha256': 'a' * 64,
                                  'artifact_bytes': '12'}),
           ['min_e2e'], False)
    expect('F09 这一轮没跑完',
           full_evidence(min_e2e={'status': 'failed', 'artifact_sha256': 'a' * 64,
                                  'artifact_bytes': 12}),
           ['min_e2e'], False)
    expect('F10 status 写 unknown',
           full_evidence(min_e2e={'status': 'unknown', 'artifact_sha256': 'a' * 64,
                                  'artifact_bytes': 12}),
           ['min_e2e'], False)
    expect('F11 大写十六进制也算合法 sha256',
           full_evidence(min_e2e={'status': 'succeeded', 'artifact_sha256': 'A' * 64,
                                  'artifact_bytes': 1}),
           [], True)

    section('G 多项同时缺与顺序')
    expect('G01 四项全缺', {}, FOUR, False)
    expect('G02 缺两项，顺序按 GATE_NAMES',
           full_evidence(streaming=REMOVE, min_e2e=REMOVE),
           ['streaming', 'min_e2e'], False)
    expect('G03 缺首尾两项',
           full_evidence(tool_calls=REMOVE, min_e2e=REMOVE),
           ['tool_calls', 'min_e2e'], False)

    section('H 证据不是字典')
    for label, bad in (('H01 None', None), ('H02 列表', [1, 2]),
                       ('H03 字符串', 'ok'), ('H04 整数', 7)):
        expect(label, bad, FOUR, False)

    section('I apply_to_profile')
    profile = {
        'harness': 'kimi',
        'provider': 'moonshot',
        'api_key_env': 'MOONSHOT_API_KEY',
        'note': '抽样档案',
        'nested': {'list': [1, 2, 3], 'flag': True},
    }
    before = copy.deepcopy(profile)
    verdict = G.judge(full_evidence())
    try:
        out = G.apply_to_profile(profile, verdict, verified_by='probe', now='2026-12-11T20:00:00+08:00')
    except Exception as exc:  # noqa: BLE001
        check('I01 apply_to_profile 不抛异常', False, repr(exc))
        out = None
    if out is not None:
        check('I01 传入对象没被改', profile == before, profile)
        check('I02 返回的是新对象', out is not profile)
        check('I03 verified 四键齐全且都是布尔',
              isinstance(out.get('verified'), dict)
              and tuple(out['verified'].keys()) == FOUR
              and all(isinstance(out['verified'][n], bool) for n in FOUR),
              out.get('verified'))
        check('I04 四项齐全时 verified 全真',
              all(out['verified'][n] is True for n in FOUR), out.get('verified'))
        check('I05 verified_at 与 verified_by 写对',
              out.get('verified_at') == '2026-12-11T20:00:00+08:00'
              and out.get('verified_by') == 'probe',
              (out.get('verified_at'), out.get('verified_by')))
        check('I06 其余字段原样保留',
              out.get('harness') == 'kimi' and out.get('provider') == 'moonshot'
              and out.get('api_key_env') == 'MOONSHOT_API_KEY'
              and out.get('note') == '抽样档案'
              and out.get('nested') == {'list': [1, 2, 3], 'flag': True},
              out)
        blob = repr(out)
        check('I07 档案里扫不出密钥样式的串',
              not re.search(r'sk-[A-Za-z0-9_\-]{8,}', blob)
              and not re.search(r'(?i)\bBearer\s+[A-Za-z0-9\-._~+/]+=*', blob),
              blob[:200])

    section('J 保守原则：只有显式真值才算过闸')
    try:
        out2 = G.apply_to_profile(
            {'harness': 'kimi'},
            {'gates': {'tool_calls': {'ok': 'true'}, 'streaming': {'ok': 1},
                       'context_params': {'ok': True}, 'min_e2e': {'ok': True}}},
            verified_by='probe', now='now')
        check('J01 ok 是字符串或 1 时不算过闸',
              out2['verified']['tool_calls'] is False
              and out2['verified']['streaming'] is False
              and out2['verified']['context_params'] is True
              and out2['verified']['min_e2e'] is True,
              out2.get('verified'))
    except Exception as exc:  # noqa: BLE001
        check('J01 apply_to_profile 不抛异常', False, repr(exc))

    try:
        out3 = G.apply_to_profile({'harness': 'kimi'},
                                  {'gates': {'tool_calls': {'ok': True}}},
                                  verified_by='probe', now='now')
        check('J02 verdict 缺项一律记假',
              out3['verified']['tool_calls'] is True
              and out3['verified']['streaming'] is False
              and out3['verified']['context_params'] is False
              and out3['verified']['min_e2e'] is False,
              out3.get('verified'))
    except Exception as exc:  # noqa: BLE001
        check('J02 apply_to_profile 不抛异常', False, repr(exc))

    for label, bad_verdict in (('J03 verdict 不是字典', None),
                               ('J04 verdict 是列表', [1]),
                               ('J05 verdict 缺 gates', {'passed': True})):
        try:
            out4 = G.apply_to_profile({'harness': 'kimi'}, bad_verdict,
                                      verified_by='probe', now='now')
            check(label + ' 时四项全假',
                  all(out4['verified'][n] is False for n in FOUR), out4.get('verified'))
        except Exception as exc:  # noqa: BLE001
            check(label + ' 不抛异常', False, repr(exc))

    try:
        out5 = G.apply_to_profile(None, verdict, verified_by='probe', now='now')
        check('J06 档案不是字典时也返回带 verified 的字典',
              isinstance(out5, dict) and tuple(out5['verified'].keys()) == FOUR, out5)
    except Exception as exc:  # noqa: BLE001
        check('J06 档案不是字典时不抛异常', False, repr(exc))

    try:
        dirty = {'harness': 'kimi', 'token': 'sk-abcdefgh12345678',
                 'header': 'Bearer abcdefgh12345678',
                 'api_key_env': 'MOONSHOT_API_KEY'}
        out6 = G.apply_to_profile(dirty, verdict, verified_by='probe', now='now')
        blob6 = repr(out6)
        check('J07 档案里的密钥样式被换成 ***',
              'sk-abcdefgh12345678' not in blob6
              and 'abcdefgh12345678' not in blob6
              and '***' in blob6
              and out6.get('api_key_env') == 'MOONSHOT_API_KEY',
              blob6[:200])
    except Exception as exc:  # noqa: BLE001
        check('J07 脱敏不抛异常', False, repr(exc))

    section('K 与 T1 的 missing_gates 口径一致')
    cases = [
        ('K01 四项齐全', full_evidence()),
        ('K02 缺 tool_calls', full_evidence(tool_calls=REMOVE)),
        ('K03 缺 streaming 与 min_e2e', full_evidence(streaming=REMOVE, min_e2e=REMOVE)),
        ('K04 四项全缺', {}),
        ('K05 只有文字说会调用',
         full_evidence(tool_calls={'status': 'ok', 'tool_call_events': [],
                                   'text': '我会调用工具'})),
    ]
    for label, evidence in cases:
        vd = G.judge(evidence)
        prof = G.apply_to_profile({'harness': 'kimi', 'provider': 'moonshot'},
                                  vd, verified_by='probe', now='now')
        try:
            got = P.missing_gates(prof)
        except Exception as exc:  # noqa: BLE001
            check(label + ' T1 missing_gates 不抛异常', False, repr(exc))
            continue
        check(label + ' 两边缺项集合一致', got == vd['missing'], (got, vd['missing']))

    print('')
    print('独立抽查 %d 项' % count)
    if problems:
        print('独立抽查不过 %d 项：' % len(problems))
        for item in problems:
            print('  - ' + item)
        return 1
    print('独立抽查全过')
    return 0


if __name__ == '__main__':
    sys.exit(main())
