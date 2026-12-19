#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对 m5_approvals_spotcheck.py 做变异测试：每种变异独立进程，必须让抽查非 0 退出。"""
import os
import runpy
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))
SPOT = os.path.join(ROOT, 'tests', 'probes', 'm5_approvals_spotcheck.py')

MUTATIONS = {
    'artifacts': 'revision 不看产物',
    'gate': 'revision 不看门禁事件',
    'binding': 'revision 不读绑定文件',
    'single_use': '审批不作一次性',
    'check': 'check 永远说通过',
    'expire': 'expire_due 不干活',
}


def apply(name):
    from core.events import EventStore
    from runner.artifacts import ArtifactStore
    from control.approvals import ApprovalStore
    from control.revision import RevisionReader
    if name == 'artifacts':
        ArtifactStore.list_stage = lambda self, stage_id: ()
    elif name == 'gate':
        EventStore.read_run = lambda self, run_id, after_seq=0: []
    elif name == 'binding':
        RevisionReader.binding_revision = lambda self, path: 'sha256:' + '0' * 64
    elif name == 'single_use':
        ApprovalStore.mark_used = lambda self, approval_id, now=None: {'ok': True}
    elif name == 'check':
        ApprovalStore.check = lambda self, command, now=None: {'ok': True, 'approval': {}}
    elif name == 'expire':
        ApprovalStore.expire_due = lambda self, now=None: []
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
        proc = subprocess.run([sys.executable, os.path.abspath(__file__), '--only', name],
                              capture_output=True, text=True)
        tail = [l for l in (proc.stdout or '').splitlines() if l.startswith('  - ')]
        print('变异「%s」→ 退出码 %s，抓住 %d 条' % (label, proc.returncode, len(tail)))
        for line in tail[:3]:
            print('    ' + line.strip()[:150])
        if proc.returncode == 0:
            bad.append(label)
    if bad:
        print('变异测试失败：没被抓住：%s' % '、'.join(bad))
        return 1
    print('变异测试通过：%d 种变异各自独立进程，全部被独立抽查抓住' % len(MUTATIONS))
    return 0


if __name__ == '__main__':
    sys.exit(main())
