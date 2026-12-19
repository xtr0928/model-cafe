#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T2 探针实跑（主会话安排；M4 的真实自验收官后执行）。

用 platform/profiles 下的 harness 档案起一次真实 Kimi 会话，收集四道闸证据，
落到 tests/probes/logs/m7/。**不写 platform/profiles/providers/**
（write_profile 保持默认的 False），所以不会影响任何已验收的体检行为。

运行：python3 tests/probes/m7_probe_run.py
退出码：0 跑完（不论过没过闸）；1 探针本身抛错。
"""

import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from providers.probe import probe  # noqa: E402

SECRET_RE = re.compile(r'sk-[A-Za-z0-9_\-]{8,}')


def safe(text):
    """打印前把密钥样式换成 ***。"""
    return SECRET_RE.sub('***', str(text))


def main():
    data = tempfile.mkdtemp(prefix='m7-probe-data-')
    out = os.path.join(ROOT, 'tests', 'probes', 'logs', 'm7')
    try:
        result = probe(
            'kimi', 'moonshot',
            profiles_dir=os.path.join(ROOT, 'platform', 'profiles'),
            data_dir=data,
            out_dir=out,
            timeout_s=600,
        )
    except Exception as exc:  # noqa: BLE001
        print('探针抛错：%s: %s' % (type(exc).__name__, safe(exc)))
        return 1

    print('passed=%s' % result.get('passed'))
    print('missing=%r' % (result.get('missing'),))
    print('model=%s' % safe(result.get('model')))
    print('evidence_path=%s' % result.get('evidence_path'))
    print('profile_written=%s' % result.get('profile_written'))

    print('各闸判定：')
    for name, item in ((result.get('verdict') or {}).get('gates') or {}).items():
        print('  %s ok=%s  %s' % (name, item.get('ok'), safe(item.get('reason'))))

    print('各闸证据：')
    for name, section in (result.get('evidence') or {}).items():
        print('  %s: %s' % (name, safe(json.dumps(section, ensure_ascii=False))[:600]))

    return 0


if __name__ == '__main__':
    sys.exit(main())
