#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5-T3 变异测试：确认 tests/probes/m5_service_spotcheck.py 咬得住实现。

每种变异独立一个进程：备份 -> 写变异 -> 跑抽查 -> 还原 -> 核对 sha256。
判定「抓住」：抽查退出码非 0 且 stdout 里有「不过」行（未捕获异常直接崩掉不算）。
运行：python3 tests/probes/m5_service_mutation.py
退出码：0 全部抓住且全部还原；1 有漏网、锚点不唯一或没还原干净。
"""

import hashlib
import io
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPOT = os.path.join(ROOT, 'tests', 'probes', 'm5_service_spotcheck.py')

SVC = os.path.join(ROOT, 'platform', 'control', 'service.py')
EXE = os.path.join(ROOT, 'platform', 'control', 'executors.py')
RUN = os.path.join(ROOT, 'platform', 'runner', 'runner.py')

MUTATIONS = [
    ('M01 关掉 L2 审批检查', SVC,
     '        if not dry_run and risk == "L2":',
     '        if False:'),
    ('M02 关掉 revision 比对', SVC,
     '        if current != command.get("expected_revision"):',
     '        if False:'),
    ('M03 关掉目标占用检查', SVC,
     '        if busy:',
     '        if False:'),
    ('M04 dry_run 也真执行', SVC,
     '        if dry_run:',
     '        if False:'),
    ('M05 未批准时不落 command.denied', SVC,
     '''                self._deny(command, reason="approval_required", extra={
                    "approval_reason": reason,
                })''',
     '                pass'),
    ('M06 执行器抛错后改成 conflict（停在错的终态）', SVC,
     '            return self._fail_command(command_id, exc)',
     '            return self._conflict_command(command_id, exc)'),
    ('M07 L2 执行后不用掉审批（一次性失效）', SVC,
     '                    self.approvals.mark_used(approval_id)',
     '                    pass'),
    ('M08 控制面默认绑 0.0.0.0', SVC,
     'DEFAULT_HOST = "127.0.0.1"',
     'DEFAULT_HOST = "0.0.0.0"'),
    ('M09 重复登记取消也重复落事件', EXE,
     '        first = row is None or not int(row["cancel_requested"] or 0)',
     '        first = True'),
    ('M10 取消标志写不进去', EXE,
     '''            VALUES (?, 1, ?, ?)
            ON CONFLICT(run_id) DO UPDATE SET
                cancel_requested = 1,''',
     '''            VALUES (?, 0, ?, ?)
            ON CONFLICT(run_id) DO UPDATE SET
                cancel_requested = 0,'''),
    ('M11 取消请求不落事件', EXE,
     '        if first:',
     '        if False:'),
    ('M12 工头读不到取消请求', RUN,
     '    return (bool(row[0]), row[1])',
     '    return (False, None)'),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    for name, path, old, _new in MUTATIONS:
        src = io.open(path, encoding='utf-8').read()
        n = src.count(old)
        if n != 1:
            print('锚点不唯一：%s（出现 %d 次）%s' % (name, n, path))
            return 1
    print('锚点检查通过：%d 种变异' % len(MUTATIONS))

    originals = {}
    for _name, path, _old, _new in MUTATIONS:
        originals.setdefault(path, sha256(path))

    missed = []
    for name, path, old, new in MUTATIONS:
        src = io.open(path, encoding='utf-8').read()
        backup = path + '.mutbak'
        shutil.copyfile(path, backup)
        try:
            io.open(path, 'w', encoding='utf-8').write(src.replace(old, new, 1))
            proc = subprocess.run(
                [sys.executable, SPOT], capture_output=True, text=True,
                timeout=600, cwd=ROOT)
        finally:
            shutil.copyfile(backup, path)
            os.remove(backup)
        ok_restore = sha256(path) == originals[path]
        fails = [line.strip() for line in (proc.stdout or '').splitlines()
                 if line.strip().startswith('不过')]
        caught = proc.returncode != 0 and bool(fails)
        print('%s  %s  (退出码 %s, 不过 %d 行, 还原 %s)' % (
            '抓住' if caught else '漏网', name, proc.returncode, len(fails),
            '是' if ok_restore else '否'))
        for line in fails[:3]:
            print('        ' + line)
        if not caught:
            missed.append(name)
            for line in (proc.stderr or '').strip().splitlines()[-4:]:
                print('        stderr: ' + line)
        if not ok_restore:
            print('        还原失败：%s' % path)
            return 1

    print('')
    print('变异测试 %d/%d 抓住' % (len(MUTATIONS) - len(missed), len(MUTATIONS)))
    if missed:
        print('漏网：' + '；'.join(missed))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
