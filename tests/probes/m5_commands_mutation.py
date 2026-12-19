#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对 m5_commands_spotcheck.py 做变异测试。

每种变异在**独立进程**里跑（避免前一种变异污染后一种），必须让抽查退出码非 0。
用法：python3 tests/probes/m5_commands_mutation.py
"""
import json
import os
import runpy
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))
SPOT = os.path.join(ROOT, 'tests', 'probes', 'm5_commands_spotcheck.py')

MUTATIONS = {
    'risk': '风险表改档（run.start 变 L1）',
    'transition': '状态机放行（proposed 可直接 executed）',
    'canonical': '规范化不排序键',
    'redact': '关掉落盘脱敏',
    'idempotent': '幂等失效（同 id 同体也当新命令）',
}


def apply(name):
    from control import commands as C
    if name == 'risk':
        C.RISK['run.start'] = 'L1'
    elif name == 'transition':
        C.COMMAND_TRANSITIONS['proposed'].add('executed')
    elif name == 'canonical':
        C.canonical_json = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    elif name == 'redact':
        if hasattr(C, 'redact'):
            C.redact = lambda v: v
        else:
            import core.events as ev
            ev.redact = lambda v: v
    elif name == 'idempotent':
        # 让 request_hash 每次都不同：同 id 同体也会被判成冲突（幂等失效）
        C.request_hash = lambda req: 'sha256:' + os.urandom(32).hex()
    else:
        raise SystemExit('未知变异：%s' % name)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--only':
        apply(sys.argv[2])
        try:
            runpy.run_path(SPOT, run_name='__main__')
            return 0
        except SystemExit as exc:
            return exc.code if isinstance(exc.code, int) else 1

    bad = []
    for name, label in MUTATIONS.items():
        proc = subprocess.run(
            [sys.executable, os.path.abspath(__file__), '--only', name],
            capture_output=True, text=True)
        code = proc.returncode
        tail = [l for l in (proc.stdout or '').splitlines() if l.startswith('  - ')]
        print('变异「%s」→ 退出码 %s，抓住 %d 条' % (label, code, len(tail)))
        for line in tail[:3]:
            print('    ' + line.strip())
        if code == 0:
            bad.append(label)
    if bad:
        print('变异测试失败：这些变异没被抽查抓住：%s' % '、'.join(bad))
        return 1
    print('变异测试通过：%d 种变异各自独立进程，全部被独立抽查抓住' % len(MUTATIONS))
    return 0


if __name__ == '__main__':
    sys.exit(main())
