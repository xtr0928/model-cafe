#!/usr/bin/env python3
"""扫描 ~/.dsh 下与凭据相关的字段名，只报告字段名、是否非空、长度，绝不打印值。"""
import os
import re

BASE = os.path.expanduser('~/.dsh')
SKIP_DIRS = {'cache', 'sessions', 'storages', 'attachments', 'dsh-runtimes'}
PAT = re.compile(r'(?im)^([A-Za-z0-9_.-]*(?:key|token|secret|credential|authorization)[A-Za-z0-9_.-]*)\s*[:=]\s*(.*)$')
EMPTY = {'""', "''", 'null', '~', ''}

hits = set()
for root, dirs, files in os.walk(BASE):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for name in files:
        path = os.path.join(root, name)
        try:
            if os.path.getsize(path) > 200000:
                continue
            text = open(path, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        for m in PAT.finditer(text):
            field = m.group(1)
            val = m.group(2).strip()
            state = 'empty' if val in EMPTY else 'non-empty'
            hits.add((os.path.relpath(path, BASE), field, state, len(val)))

for rel, field, state, length in sorted(hits)[:60]:
    print(rel, '|', field, '|', state, '| len=', length)
if not hits:
    print('no credential-like fields found')
