#!/usr/bin/env python3
"""在 MCode 数据目录里找 8341 通道与模型标识；任何密钥样的值一律打码，不打印。"""
import os
import re

BASE = os.path.expanduser('~/.minimax')
SKIP = {'sessions', 'logs', 'cache', 'background-tasks', 'auth', 'snapshots', 'reports', 'tool-outputs'}
WANT = re.compile(r'(?i)(8341|flash|1017|provider|baseurl|base_url|model)')
MASK = [
    (re.compile(r'(?i)((?:api[_-]?key|token|secret|password|authorization)\s*[:=]\s*["\']?)([^"\'\s,}\]]+)'), r'\1***'),
    (re.compile(r'sk-[A-Za-z0-9_\-]{6,}'), '***'),
    (re.compile(r'\b[A-Za-z0-9_\-]{32,}\b'), '***'),
]

def mask(line):
    for pat, rep in MASK:
        line = pat.sub(rep, line)
    return line

hits = 0
for root, dirs, files in os.walk(BASE):
    dirs[:] = [d for d in dirs if d not in SKIP]
    for name in files:
        if not name.endswith(('.yaml', '.yml', '.json', '.jsonc', '.toml', '.ini', '.conf')):
            continue
        path = os.path.join(root, name)
        try:
            if os.path.getsize(path) > 500000:
                continue
            text = open(path, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if WANT.search(line):
                hits += 1
                if hits > 200:
                    continue
                print(os.path.relpath(path, BASE) + ':' + str(i) + ': ' + mask(line.strip())[:220])
print('--- total matching lines:', hits)
