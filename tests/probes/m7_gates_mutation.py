#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T2 变异测试：确认 tests/probes/m7_gates_spotcheck.py 咬得住实现。

每种变异独立一个进程：备份 -> 写变异 -> 跑抽查 -> 还原 -> 核对 sha256。
判定「抓住」：抽查退出码非 0 且 stdout 里有以「不过」开头的行
（未捕获异常直接崩掉不算）。
运行：python3 tests/probes/m7_gates_mutation.py
退出码：0 全部抓住且全部还原；1 有漏网、锚点不唯一或没还原干净。
"""

import hashlib
import io
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPOT = os.path.join(ROOT, 'tests', 'probes', 'm7_gates_spotcheck.py')
GATES = os.path.join(ROOT, 'platform', 'providers', 'gates.py')

MUTATIONS = [
    ('M01 工具调用事件为空也放行', GATES,
     '    if not events:',
     '    if False:'),
    ('M02 不查工具调用的 title', GATES,
     '        if not _present(item.get("title")):',
     '        if False:'),
    ('M03 只有一块分片也当流式', GATES,
     '    if chunks <= 1:',
     '    if False:'),
    ('M04 不要求 final_text_complete 是真值', GATES,
     '    if section.get("final_text_complete") is not True:',
     '    if False:'),
    ('M05 不查 seq 递增', GATES,
     '            if previous is not None and value <= previous:',
     '            if False:'),
    ('M06 不要求握手接受参数', GATES,
     '    if section.get("accepted") is not True:',
     '    if False:'),
    ('M07 不要求模型在清单里', GATES,
     '    if section.get("model_listed") is not True:',
     '    if False:'),
    ('M08 sha256 不校验长度与十六进制', GATES,
     '_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")',
     '_SHA256_RE = re.compile(r"^[0-9a-zA-Z]{1,}$")'),
    ('M09 产物字节数为 0 也放行', GATES,
     '    if size <= 0:',
     '    if False:'),
    ('M10 有缺项也报 passed', GATES,
     '    return {"passed": not missing, "gates": gates, "missing": missing}',
     '    return {"passed": True, "gates": gates, "missing": missing}'),
    ('M11 证据段写了 status 也不判缺', GATES,
     '    return True, "未跑（status=%r）" % (value,)',
     '    return False, ""'),
    ('M12 原地改传入的档案对象', GATES,
     '    base = deepcopy(profile) if isinstance(profile, dict) else {}',
     '    base = profile if isinstance(profile, dict) else {}'),
    ('M13 过闸只看真值不要求 is True', GATES,
     '                ok = item.get("ok") is True',
     '                ok = bool(item.get("ok"))'),
    ('M14 写回档案前不过脱敏', GATES,
     '    return _scrub_secrets(base)',
     '    return base'),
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

    original = sha256(GATES)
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
        ok_restore = sha256(path) == original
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
