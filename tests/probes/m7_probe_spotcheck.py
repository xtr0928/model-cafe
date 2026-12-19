#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T2 探针模块的独立抽查：只验纯函数（不起会话、不碰真实档案）。

不采信子代理自己的测试，也不采信实跑打印出来的结论。按契约第 4 节的口径验：
模型清单只能来自握手拿到的 configOptions；证不出来就判缺，不许用档案自证。
运行：python3 tests/probes/m7_probe_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import hashlib
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from providers import probe as PR  # noqa: E402
from providers import gates as G  # noqa: E402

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


def section(title):
    print('== %s ==' % title)


CONFIG_OPTIONS = [
    {'type': 'select', 'id': 'model', 'name': 'Model', 'category': 'model',
     'currentValue': 'kimi-code/k3.1-pro',
     'options': [{'value': 'kimi-code/kimi-for-coding', 'name': 'A'},
                 {'value': 'kimi-code/k3-256k', 'name': 'B'},
                 {'value': 'kimi-code/k3.1-pro', 'name': 'C'}]},
    {'type': 'select', 'id': 'thinking', 'name': 'Thinking',
     'currentValue': 'high', 'options': [{'value': 'low'}, {'value': 'high'}]},
    {'type': 'select', 'id': 'mode', 'name': 'Mode',
     'currentValue': 'default', 'options': [{'value': 'default'}, {'value': 'plan'}]},
]
CONFIG_MODELS = sorted({'kimi-code/kimi-for-coding', 'kimi-code/k3-256k',
                        'kimi-code/k3.1-pro'})


def frame(method, params, direction='in'):
    return {'dir': direction, 'frame': {'method': method, 'params': params}}


def main():
    section('A collect_updates')
    frames = [
        frame('session/update', {'update': {'sessionUpdate': 'agent_message_chunk',
                                            'content': {'text': '甲'}}}),
        frame('session/update', {'update': {'sessionUpdate': 'tool_call',
                                            'toolCallId': 'tc_1', 'title': 'Read'}},
              direction='out'),
        frame('session/update', {'update': {'sessionUpdate': 'tool_call',
                                            'toolCallId': 'tc_2', 'title': 'Bash'}}),
        frame('other/method', {'update': {'sessionUpdate': 'tool_call'}}),
        {'dir': 'in', 'frame': {'method': 'session/update', 'params': 'not-a-dict'}},
        'not-a-dict',
        frame('session/update', {'update': 'not-a-dict'}),
    ]
    updates = PR.collect_updates(frames)
    check('A01 只收 dir 为 in/None 的 session/update 且 update 是对象',
          len(updates) == 2, [u.get('sessionUpdate') for u in updates])
    check('A02 顺序按到达顺序', updates[0].get('sessionUpdate') == 'agent_message_chunk'
          and updates[1].get('toolCallId') == 'tc_2', updates)
    check('A03 空帧不崩', PR.collect_updates([]) == [] and PR.collect_updates(None) == [])

    section('B tool_calls_evidence')
    none_ev = PR.tool_calls_evidence([
        {'sessionUpdate': 'agent_message_chunk', 'content': {'text': '我会调用工具'}}
    ])
    check('B01 只有文字说会调用 → 没有工具调用证据',
          none_ev.get('status') == 'unknown' and 'tool_call_events' not in none_ev, none_ev)
    tc = PR.tool_calls_evidence([
        {'sessionUpdate': 'tool_call', 'toolCallId': 'tc_1', 'title': 'Read',
         'kind': 'read', 'status': 'pending'},
        {'sessionUpdate': 'agent_message_chunk', 'content': {'text': 'x'}},
        {'sessionUpdate': 'tool_call', 'toolCallId': 'tc_2', 'title': 'Bash',
         'kind': 'execute', 'status': 'pending'},
    ])
    check('B02 有工具调用 → succeeded 且事件齐全',
          tc.get('status') == 'succeeded' and len(tc.get('tool_call_events') or []) == 2, tc)
    check('B03 事件的 toolCallId 与 title 原样带出',
          tc['tool_call_events'][0]['toolCallId'] == 'tc_1'
          and tc['tool_call_events'][1]['title'] == 'Bash', tc)
    bad = PR.tool_calls_evidence([{'sessionUpdate': 'tool_call', 'title': 'Read'}])
    check('B04 缺 toolCallId 的事件也照实记下（由判定层判缺）',
          bad.get('status') == 'succeeded'
          and bad['tool_call_events'][0]['toolCallId'] is None, bad)
    check('B05 缺 toolCallId 的证据必须被 gates.judge 判缺',
          'tool_calls' in G.judge({'tool_calls': bad})['missing'],
          G.judge({'tool_calls': bad}))

    section('C streaming_evidence')
    chunks = [
        {'sessionUpdate': 'agent_message_chunk', 'content': {'text': '甲'}, 'seq': 1},
        {'sessionUpdate': 'agent_message_chunk', 'content': {'text': '乙'}, 'seq': 2},
    ]
    st = PR.streaming_evidence(chunks, turn_status='completed', turn_text='甲乙')
    check('C01 两块分片、seq 来自 harness、文本完整',
          st.get('status') == 'succeeded' and st.get('chunks') == 2
          and st.get('seq') == [1, 2] and st.get('seq_source') == 'harness'
          and st.get('final_text_complete') is True, st)
    st2 = PR.streaming_evidence(chunks, turn_status='completed', turn_text='甲乙丙')
    check('C02 最终文本与拼起来的分片不一致 → 不算完整',
          st2.get('final_text_complete') is False, st2)
    st3 = PR.streaming_evidence(chunks, turn_status='failed', turn_text='甲乙')
    check('C03 这一轮没跑完 → 证据写 unknown，不编数字',
          st3.get('status') == 'unknown' and st3.get('final_text_complete') is False, st3)
    no_seq = [{'sessionUpdate': 'agent_message_chunk', 'content': {'text': '甲'}},
              {'sessionUpdate': 'agent_message_chunk', 'content': {'text': '乙'}}]
    st4 = PR.streaming_evidence(no_seq, turn_status='completed', turn_text='甲乙')
    check('C04 harness 没给 seq → 用到达顺序并标明来源',
          st4.get('seq') == [1, 2] and st4.get('seq_source') == 'arrival', st4)
    partial = [{'sessionUpdate': 'agent_message_chunk', 'content': {'text': '甲'}, 'seq': 1},
               {'sessionUpdate': 'agent_message_chunk', 'content': {'text': '乙'}}]
    st5 = PR.streaming_evidence(partial, turn_status='completed', turn_text='甲乙')
    check('C05 seq 只给了一部分 → 整组退回到达顺序',
          st5.get('seq_source') == 'arrival' and st5.get('seq') == [1, 2], st5)
    one = [{'sessionUpdate': 'agent_message_chunk', 'content': {'text': '甲'}, 'seq': 1}]
    st6 = PR.streaming_evidence(one, turn_status='completed', turn_text='甲')
    check('C06 只有一块分片 → 必须被判定层判缺',
          'streaming' in G.judge({'streaming': st6})['missing'], st6)

    section('D context_params_evidence（模型清单只能来自 configOptions）')
    ev = PR.context_params_evidence(
        {'sessionId': 'sess_1', 'configOptions': CONFIG_OPTIONS},
        model='kimi-k2', provider_models=['kimi-k2'])
    check('D01 档案模型不在 configOptions 清单里 → model_listed 必须是 False',
          ev.get('model_listed') is False, ev)
    check('D02 模型清单不许混入档案声明的模型',
          ev.get('models') == CONFIG_MODELS, ev.get('models'))
    check('D03 清单来源写 config_options', ev.get('models_source') == 'config_options',
          ev.get('models_source'))
    check('D04 档案声明的模型要原样记进证据，便于下游比对',
          ev.get('model') == 'kimi-k2', ev.get('model'))

    ev2 = PR.context_params_evidence(
        {'sessionId': 'sess_1', 'configOptions': CONFIG_OPTIONS},
        model='kimi-code/k3-256k', provider_models=None)
    check('D05 档案模型在 configOptions 清单里 → model_listed 为 True',
          ev2.get('model_listed') is True, ev2)

    no_model_section = [
        {'type': 'select', 'id': 'thinking', 'name': 'Thinking',
         'currentValue': 'high', 'options': [{'value': 'low'}]}
    ]
    ev3 = PR.context_params_evidence(
        {'sessionId': 'sess_1', 'configOptions': no_model_section},
        model='kimi-k2', provider_models=['kimi-k2'])
    check('D06 configOptions 里没有模型段 → model_listed 必须 False（不许档案自证）',
          ev3.get('model_listed') is False, ev3)
    check('D07 清单里不许出现档案声明的模型',
          'kimi-k2' not in (ev3.get('models') or []), ev3.get('models'))
    check('D08 没有模型清单时来源不许写 config_options',
          ev3.get('models_source') != 'config_options', ev3.get('models_source'))
    check('D09 证不出来就必须被判定层判缺',
          'context_params' in G.judge({'context_params': ev3})['missing'],
          G.judge({'context_params': ev3}))

    ev4 = PR.context_params_evidence({'sessionId': 'sess_1'}, model='kimi-k2')
    check('D10 没有 configOptions → accepted 必须 False', ev4.get('accepted') is False, ev4)
    ev5 = PR.context_params_evidence({'sessionId': 'sess_1', 'configOptions': []},
                                     model='kimi-k2')
    check('D11 configOptions 是空列表 → accepted 必须 False', ev5.get('accepted') is False, ev5)
    ev6 = PR.context_params_evidence({'configOptions': CONFIG_OPTIONS}, model='kimi-k2')
    check('D12 没有 sessionId → accepted 必须 False', ev6.get('accepted') is False, ev6)
    ev7 = PR.context_params_evidence({'sessionId': 's', 'configOptions': CONFIG_OPTIONS},
                                     model='unknown')
    check('D13 model 是 unknown → model_listed 必须 False',
          ev7.get('model_listed') is False, ev7)
    ev8 = PR.context_params_evidence({'sessionId': 's', 'configOptions': CONFIG_OPTIONS},
                                     model='')
    check('D14 model 是空串 → model_listed 必须 False', ev8.get('model_listed') is False, ev8)
    check('D15 非字典的握手结果不崩',
          isinstance(PR.context_params_evidence(None, model='x'), dict))

    section('E min_e2e_evidence')
    tmp = tempfile.mkdtemp(prefix='m7probe-spot-')
    path = os.path.join(tmp, 'artifact.json')
    blob = '探针产物正文\n'.encode('utf-8')
    with open(path, 'wb') as f:
        f.write(blob)
    me = PR.min_e2e_evidence(path, turn_status='completed')
    check('E01 sha256 与字节数必须与真实文件一致',
          me.get('artifact_sha256') == hashlib.sha256(blob).hexdigest()
          and me.get('artifact_bytes') == len(blob), me)
    me2 = PR.min_e2e_evidence(path, turn_status='cancelled')
    check('E02 这一轮没跑完 → unknown，不编数字',
          me2.get('status') == 'unknown' and 'artifact_sha256' not in me2, me2)
    me3 = PR.min_e2e_evidence(os.path.join(tmp, 'nope.json'), turn_status='completed')
    check('E03 产物文件不存在 → unknown 并写原因',
          me3.get('status') == 'unknown' and bool(me3.get('reason')), me3)
    me4 = PR.min_e2e_evidence(None, turn_status='completed')
    check('E04 路径是 None → unknown', me4.get('status') == 'unknown', me4)

    section('F build_provider_profile')
    harness_profile = {'name': 'kimi', 'version': '2.10.0',
                       'providers': [{'id': 'moonshot', 'models': ['kimi-k2']}]}
    before = dict(harness_profile)
    out = PR.build_provider_profile(harness_profile, {'id': 'moonshot',
                                                      'api_key_env': 'MOONSHOT_API_KEY'},
                                    'kimi-k2')
    check('F01 传入档案没被改', harness_profile == before, harness_profile)
    check('F02 输出里不许再带 providers 列表', 'providers' not in out, out)
    check('F03 provider 块的身份字段齐全',
          out.get('provider', {}).get('id') == 'moonshot'
          and out.get('provider', {}).get('api_key_env') == 'MOONSHOT_API_KEY', out)
    check('F04 model 写进去', out.get('model') == 'kimi-k2', out)
    out2 = PR.build_provider_profile(harness_profile, {'id': 'x'}, 'm')
    check('F05 没给 api_key_env → 写 unknown 而不是编一个',
          out2.get('provider', {}).get('api_key_env') == 'unknown', out2)
    dirty_entry = {'id': 'x', 'api_key_env': 'sk-abcdefgh12345678'}
    draft = PR.build_provider_profile(harness_profile, dirty_entry, 'm')
    written = G.apply_to_profile(draft, G.judge({'tool_calls': {'status': 'unknown'}}),
                                 verified_by='spot', now='now')
    check('F06 底稿经 apply_to_profile 写回后不许留密钥值',
          'sk-abcdefgh12345678' not in repr(written) and '***' in repr(written), written)
    check('F07 底稿本身原样带出 api_key_env（脱敏是写回那一层的事）',
          draft.get('provider', {}).get('api_key_env') == 'sk-abcdefgh12345678', draft)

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
