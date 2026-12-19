#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M3-T4 独立抽查：工头接线、阶段规格、提示词渲染、体检拦截与降级。

不采信子代理自己的自验；每一条都对着 M3 契约第 9 节自己验。
不发起真实会话（不消耗额度）：只跑不需要 harness 的路径。
运行：python3 tests/probes/runner_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

import flowpkg  # noqa: E402
import runner.flow as flow_mod  # noqa: E402
import runner.runner as runner_mod  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from host.dialects.kimi import KimiDialect  # noqa: E402
from runner.flow import load_flow  # noqa: E402
from runner.runner import build_stage_spec, render_prompt, run_workflow  # noqa: E402

PKG = os.path.join(ROOT, 'examples', 'flow-packages', 'plan-then-review')
BINDING = os.path.join(ROOT, 'examples', 'platform.toml')
PROFILES = os.path.join(ROOT, 'platform', 'profiles')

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


# ---------------- A 示例包 ----------------

print('A 示例包')

findings = flowpkg.validate(PKG)
errors = [str(f) for f in findings if f.level == 'ERROR']
check('A1 示例包十项校验全过', errors == [], str(errors))
flow = load_flow(PKG)
ids = [n.id for n in flow.nodes]
check('A2 两个阶段', ids == ['n_plan', 'n_review'], str(ids))
check('A2 没有 discussion_pool 与 human',
      runner_mod.flow_mod.unsupported_nodes(flow) == (), str(ids))
check('A3 角色 needs 只用 prompt 与 forms',
      set(flow.roles) == {'writer', 'reviewer'}
      and all(set(v) <= {'prompt', 'forms'} for v in flow.roles.values()), str(flow.roles))
n_plan = flow.nodes[0]
n_review = flow.nodes[1]
check('A4 n_review 吃 n_plan.plan', n_review.inputs[0].from_ref == 'n_plan.plan',
      str([p.from_ref for p in n_review.inputs]))
check('A4 n_review 输出是 json 且带 schema',
      n_review.outputs[0].type == 'json' and n_review.outputs[0].schema, str(n_review.outputs[0]))
check('A5 绑定文件里没有密钥值',
      'api_key' not in open(BINDING, encoding='utf-8').read().lower()
      and 'sk-' not in open(BINDING, encoding='utf-8').read(), BINDING)

# ---------------- B 阶段规格 ----------------

print('B 阶段规格')

spec = build_stage_spec(n_plan)
tool = spec['tools'][0]
check('B1 工具名固定', tool['name'] == 'submit_artifact', tool['name'])
check('B1 说明固定一句', tool['description'] == runner_mod.SUBMIT_TOOL_DESCRIPTION)
check('B2 inputSchema 是 draft-07',
      tool['inputSchema']['$schema'] == 'http://json-schema.org/draft-07/schema#')
check('B2 file 端口是 string',
      tool['inputSchema']['properties']['plan'] == {'type': 'string'},
      str(tool['inputSchema']['properties']))
check('B2 additionalProperties 为 false',
      tool['inputSchema']['additionalProperties'] is False)
check('B3 required 只含 required 为真的输出',
      tool['inputSchema']['required'] == ['plan'], str(tool['inputSchema']['required']))
check('B4 writes 指向端口路径', tool['writes'] == {'plan': 'plan.md'}, str(tool['writes']))
check('B5 包内 schema 没被嵌进工具 schema',
      'schema' not in json.dumps(tool['inputSchema']).lower()
      or 'mustfix' not in json.dumps(tool['inputSchema']).lower(), json.dumps(tool['inputSchema']))

spec2 = build_stage_spec(n_review)
check('B6 json 端口是 object',
      spec2['tools'][0]['inputSchema']['properties']['review'] == {'type': 'object'},
      str(spec2['tools'][0]['inputSchema']['properties']))

bad = flow_mod._node({'id': 'x', 'type': 'agent_stage', 'role': 'writer',
                      'prompt': {'template': 't', 'variables': []},
                      'outputs': [{'id': 'o', 'type': 'file', 'label': 'o'}]})
expect_error('B7 输出端口没写落盘路径被拒', lambda: build_stage_spec(bad))
bad2 = flow_mod._node({'id': 'x', 'type': 'agent_stage', 'role': 'writer',
                       'prompt': {'template': 't', 'variables': []},
                       'outputs': [{'id': 'o', 'type': 'binary', 'label': 'o', 'path': 'o.bin'}]})
expect_error('B8 不认识的端口类型被拒', lambda: build_stage_spec(bad2))

# ---------------- C 提示词渲染 ----------------

print('C 提示词渲染')

r = render_prompt(n_plan, flow, {'brief': '需求原文'}, {}, PKG)
check('C1 外部输入被替换', '需求原文' in r['user'] and '{{' not in r['user'], r['user'][:80])
check('C2 系统提示拼在前面',
      r['text'].startswith('[系统提示]') and '[任务]' in r['text'], r['text'][:60])
check('C2 全局提示词生效', '禁止编造' in r['system'], r['system'][:60])

expect_error('C3 缺外部输入就报错，不用空串糊过去',
             lambda: render_prompt(n_plan, flow, {}, {}, PKG))
expect_error('C4 上游产物没到就报错',
             lambda: render_prompt(n_review, flow, {}, {}, PKG))
produced = {('n_plan', 'plan'): {'text': '上游方案正文', 'artifact': None}}
r2 = render_prompt(n_review, flow, {}, produced, PKG)
check('C5 上游产物内容进提示词', '上游方案正文' in r2['user'], r2['user'][:80])

weird = flow_mod._node({'id': 'w', 'type': 'agent_stage', 'role': 'writer',
                        'prompt': {'template': '{{ other.x }}', 'variables': ['other.x']},
                        'inputs': [], 'outputs': []})
expect_error('C6 不认识的变量命名空间被拒',
             lambda: render_prompt(weird, flow, {}, {}, PKG))

# ---------------- D 权限策略 ----------------

print('D 权限策略')

policy = runner_mod._permission_policy(KimiDialect())
allow_opts = [{'optionId': 'allow', 'name': 'Allow', 'kind': 'allow_once'},
              {'optionId': 'reject', 'name': 'Reject', 'kind': 'reject_once'}]
ok = policy({'toolCall': {'title': 'mcp__cafe-submit__submit_artifact'}, 'options': allow_opts})
check('D1 平台自己的提交工具被放行（精确匹配）', ok is not None and ok['outcome']['outcome'] == 'selected', str(ok))
check('D1 旧的子串写法不再放行',
      policy({'toolCall': {'title': 'cafe-submit: submit_artifact'}, 'options': allow_opts}) is None)
check('D2 别的工具一律不放行',
      policy({'toolCall': {'title': 'write file'}, 'options': allow_opts}) is None)
check('D2 别家服务器上的同名工具也不放行',
      policy({'toolCall': {'title': 'evil-server: submit_artifact'}, 'options': allow_opts}) is None)
check('D3 参数不是字典时不放行', policy('x') is None and policy(None) is None)

# ---------------- E 工头（不起真实会话） ----------------

print('E 工头')

tmp = tempfile.mkdtemp(prefix='cafe-t4-spot-')
try:
    def fresh(tag):
        project = os.path.join(tmp, 'proj-' + tag)
        data = os.path.join(tmp, 'data-' + tag)
        os.makedirs(project, exist_ok=True)
        return project, data

    def events_of(data, run_id=None):
        path = os.path.join(data, 'runs')
        out = []
        for name in sorted(os.listdir(path)) if os.path.isdir(path) else []:
            if run_id is not None and name != run_id:
                continue
            fp = os.path.join(path, name, 'events.jsonl')
            if os.path.isfile(fp):
                with open(fp, encoding='utf-8') as fh:
                    for line in fh:
                        line = line.strip()
                        if line:
                            out.append(json.loads(line))
        return out

    # E1 max_stages=0：不跑阶段，但基线、解析、绑定、体检都要走完
    project, data = fresh('zero')
    res = run_workflow(flow_pkg=PKG, project=project, data_dir=data, binding_path=BINDING,
                       profiles_dir=PROFILES, max_stages=0, inputs={'brief': '抽查需求'})
    check('E1 max_stages=0 时 run 成功', res['ok'] is True and res['status'] == 'succeeded', str(res)[:160])
    check('E1 标了 truncated', res['truncated'] is True and res['executed_stages'] == 0, str(res['truncated']))
    run_json = json.load(open(res['run_json'], encoding='utf-8'))
    check('E1 run.json 落盘', run_json['status'] == 'succeeded' and run_json['ended_at'], str(run_json)[:160])
    evs = events_of(data)
    types = [e['type'] for e in evs]
    for want in ('flow.loaded', 'flow.validated', 'binding.loaded', 'preflight.completed',
                 'run.state.changed'):
        check('E2 事件里有 %s' % want, want in types, str(sorted(set(types))))
    seqs = [e['seq'] for e in evs]
    check('E3 事件 seq 严格递增',
          all(b > a for a, b in zip(seqs, seqs[1:])) and len(seqs) == len(set(seqs)), str(seqs[:6]))
    run_states = [e['payload']['to'] for e in evs if e['type'] == 'run.state.changed']
    check('E4 Run 主干状态顺序',
          run_states == ['initialized', 'checked', 'bound', 'running', 'succeeded'], str(run_states))
    check('E5 项目被初始化成 git 仓库', os.path.isdir(os.path.join(project, '.git')))

    # E6 体检拦截：临时包的角色 needs 加上未实测的 readonly
    # 目录名必须等于 identity.id，否则十项校验第 01 项先拦下，测不到体检
    os.makedirs(os.path.join(tmp, 'readonly-pkg'), exist_ok=True)
    pkg2 = os.path.join(tmp, 'readonly-pkg', 'plan-then-review')
    shutil.copytree(PKG, pkg2)
    fpath = os.path.join(pkg2, 'flow.json')
    data_obj = json.load(open(fpath, encoding='utf-8'))
    for role in data_obj['roles'].values():
        if 'readonly' not in role['needs']:
            role['needs'].append('readonly')
    with open(fpath, 'w', encoding='utf-8') as fh:
        json.dump(data_obj, fh, ensure_ascii=False, indent=2)
    flowpkg.write_manifest(pkg2)

    # 出厂 kimi 档案的补偿档现在 supported=true（M4-T5d 起），直接拿它测的是
    # 「补偿档放行」。拦截路径用「补偿档关掉」的临时档案测，规则没放宽。
    import tempfile as _tf
    strict_root = _tf.mkdtemp(prefix='cafe-runner-strict-')
    strict_profiles = os.path.join(strict_root, 'profiles')
    shutil.copytree(PROFILES, strict_profiles)
    _kp = os.path.join(strict_profiles, 'kimi.json')
    _doc = json.load(open(_kp, encoding='utf-8'))
    _doc['readonly_compensation'] = dict(_doc.get('readonly_compensation') or {})
    _doc['readonly_compensation'].update({'supported': False, 'status': 'unverified'})
    _doc['native_readonly'] = False
    _doc.setdefault('capability_status', {})['readonly'] = 'unverified'
    with open(_kp, 'w', encoding='utf-8') as fh:
        json.dump(_doc, fh, ensure_ascii=False, indent=2)

    project, data = fresh('blocked')
    exc = expect_error('E6 补偿档不支持时被体检拦住',
                       lambda: run_workflow(flow_pkg=pkg2, project=project, data_dir=data,
                                            binding_path=BINDING, profiles_dir=strict_profiles,
                                            max_stages=0, inputs={'brief': 'x'}))
    evs = events_of(data)
    types = [e['type'] for e in evs]
    check('E6 落了 preflight.blocked', 'preflight.blocked' in types, str(sorted(set(types))))
    blocked_ev = [e for e in evs if e['type'] == 'preflight.blocked']
    check('E6 blocked 事件里写了原因',
          blocked_ev and 'readonly' in json.dumps(blocked_ev[0]['payload'], ensure_ascii=False),
          json.dumps(blocked_ev[0]['payload'], ensure_ascii=False)[:160] if blocked_ev else '无')
    run_states = [e['payload']['to'] for e in evs if e['type'] == 'run.state.changed']
    check('E6 run 停在 blocked', bool(run_states) and run_states[-1] == 'blocked', str(run_states))

    project, data = fresh('downgraded')
    res = run_workflow(flow_pkg=pkg2, project=project, data_dir=data, binding_path=BINDING,
                       profiles_dir=strict_profiles, allow_unverified=True, max_stages=0,
                       inputs={'brief': 'x'})
    evs = events_of(data)
    types = [e['type'] for e in evs]
    check('E7 降级放行并留痕', res['ok'] is True and 'preflight.downgraded' in types,
          str(sorted(set(types))))
    down = [e for e in evs if e['type'] == 'preflight.downgraded']
    check('E7 降级项写进事件',
          down and 'readonly' in json.dumps(down[0]['payload'], ensure_ascii=False),
          json.dumps(down[0]['payload'], ensure_ascii=False)[:160] if down else '无')
    check('E7 降级不是静默的', 'preflight.completed' not in types, str(sorted(set(types))))

    # E8 遇到 discussion_pool 必须明确拒绝
    pkg3 = os.path.join(tmp, 'discuss-pkg', 'spot-discuss')
    os.makedirs(pkg3, exist_ok=True)
    discuss = {
        'format': 'cafe.flow', 'format_version': '1.0.0',
        'identity': {'id': 'spot-discuss', 'name': '抽查', 'version': '0.0.1'},
        'roles': {'writer': {'needs': ['prompt']}},
        # 讨论池放在最前面（没有上游依赖），保证工头在起任何会话之前就走到它
        'nodes': [
            {'id': 'n_d', 'type': 'discussion_pool', 'title': 'd',
             'participants': ['writer'], 'chair': 'writer',
             'inputs': [],
             'outputs': [{'id': 'c', 'type': 'json', 'label': 'c',
                          'path': 'c.json', 'required': True}]},
            {'id': 'n_a', 'type': 'agent_stage', 'title': 'a', 'role': 'writer',
             'prompt': {'template': 'do it', 'variables': []},
             'inputs': [{'id': 'x', 'type': 'json', 'label': 'x', 'from': 'n_d.c'}],
             'outputs': [{'id': 'o', 'type': 'file', 'label': 'o',
                          'path': 'o.md', 'required': True}]},
        ],
    }
    with open(os.path.join(pkg3, 'flow.json'), 'w', encoding='utf-8') as fh:
        json.dump(discuss, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(pkg3, 'meta.json'), 'w', encoding='utf-8') as fh:
        json.dump({'id': 'spot-discuss', 'name': '抽查', 'version': '0.0.1'}, fh, ensure_ascii=False)
    flowpkg.write_manifest(pkg3)
    project, data = fresh('discuss')
    expect_error('E8 遇到 discussion_pool 明确拒绝',
                 lambda: run_workflow(flow_pkg=pkg3, project=project, data_dir=data,
                                      binding_path=BINDING, profiles_dir=PROFILES,
                                      inputs={}))
    evs = events_of(data)
    run_states = [e['payload']['to'] for e in evs if e['type'] == 'run.state.changed']
    check('E8 run 置 failed', run_states and run_states[-1] == 'failed', str(run_states))

    # E9 绑定里没有的角色
    bind2 = os.path.join(tmp, 'platform-norole.toml')
    with open(BINDING, encoding='utf-8') as fh:
        text = fh.read()
    with open(bind2, 'w', encoding='utf-8') as fh:
        fh.write(text.replace('[bind.reviewer]', '[bind.nobody]'))
    project, data = fresh('norole')
    expect_error('E9 绑定缺角色被拒',
                 lambda: run_workflow(flow_pkg=PKG, project=project, data_dir=data,
                                      binding_path=bind2, profiles_dir=PROFILES,
                                      max_stages=0, inputs={'brief': 'x'}))

    # E10 项目目录不存在
    expect_error('E10 项目目录不存在被拒',
                 lambda: run_workflow(flow_pkg=PKG, project=os.path.join(tmp, 'nope'),
                                      data_dir=os.path.join(tmp, 'd10'), binding_path=BINDING,
                                      profiles_dir=PROFILES, max_stages=0, inputs={'brief': 'x'}),
                 category=ErrorCategory.IO_ERROR)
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
