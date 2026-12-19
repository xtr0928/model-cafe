#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T2 探针模块的变异测试：确认 tests/probes/m7_probe_spotcheck.py 咬得住实现。

每种变异独立一个进程：备份 -> 写变异 -> 跑抽查 -> 还原 -> 核对 sha256。
判定「抓住」：抽查退出码非 0 且 stdout 里有以「不过」开头的行。
运行：python3 tests/probes/m7_probe_mutation.py
退出码：0 全部抓住且全部还原；1 有漏网、锚点不唯一或没还原干净。
"""

import hashlib
import io
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPOT = os.path.join(ROOT, 'tests', 'probes', 'm7_probe_spotcheck.py')
PROBE = os.path.join(ROOT, 'platform', 'providers', 'probe.py')

MUTATIONS = [
    ('M01 把档案声明的模型并回清单（重现自证缺陷）', PROBE,
     '    models = sorted(set(_models_from_config_options(config_options)))',
     '    models = sorted(set(_models_from_config_options(config_options)) '
     '| {m for m in (provider_models or []) if isinstance(m, str)})'),
    ('M02 accepted 不看 configOptions', PROBE,
     '    accepted = bool(result.get("sessionId")) and has_config',
     '    accepted = bool(result.get("sessionId"))'),
    ('M03 accepted 恒真', PROBE,
     '    accepted = bool(result.get("sessionId")) and has_config',
     '    accepted = True'),
    ('M04 model_listed 恒真', PROBE,
     '        "model_listed": bool(model) and model != "unknown" and model in models,',
     '        "model_listed": True,'),
    ('M05 清单来源恒写 config_options', PROBE,
     '        "models_source": "config_options" if models else "none",',
     '        "models_source": "config_options",'),
    ('M06 把非模型段也当模型清单', PROBE,
     '        if not any(\n'
     '            isinstance(text, str) and "model" in text.lower() for text in idents\n'
     '        ):',
     '        if False:'),
    ('M07 不看帧方向（把发出去的帧也收进来）', PROBE,
     '        if record.get("dir") not in (None, "in"):',
     '        if False:'),
    ('M08 不看 sessionUpdate（把文字分片也当工具调用）', PROBE,
     '        if update.get("sessionUpdate") != "tool_call":',
     '        if False:'),
    ('M09 分片拼起来与最终文本不一致也算完整', PROBE,
     '        complete = turn_text == text',
     '        complete = True'),
    ('M10 这一轮没跑完也写流式证据', PROBE,
     '    if turn_status is not None and turn_status != "completed":\n'
     '        return {\n'
     '            "status": "unknown",\n'
     '            "reason": "这一轮没有跑完（%s），流式证据不完整" % turn_status,',
     '    if turn_status is not None and turn_status == "never":\n'
     '        return {\n'
     '            "status": "unknown",\n'
     '            "reason": "这一轮没有跑完（%s），流式证据不完整" % turn_status,'),
    ('M11 这一轮没跑完也写端到端证据', PROBE,
     '    if turn_status is not None and turn_status != "completed":\n'
     '        return {\n'
     '            "status": "unknown",\n'
     '            "reason": "这一轮没有跑完（%s），端到端没验成" % turn_status,',
     '    if turn_status is not None and turn_status == "never":\n'
     '        return {\n'
     '            "status": "unknown",\n'
     '            "reason": "这一轮没有跑完（%s），端到端没验成" % turn_status,'),
    ('M12 产物字节数写死 0', PROBE,
     '        "artifact_bytes": len(blob),',
     '        "artifact_bytes": 0,'),
    ('M13 provider 档案底稿不去掉 providers 列表', PROBE,
     '    profile.pop("providers", None)',
     '    pass'),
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

    original = sha256(PROBE)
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
