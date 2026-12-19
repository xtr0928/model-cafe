#!/usr/bin/env python3
"""按行打印 MCode 配置文件片段，凭据值一律打码。"""
import os
import re
import sys

MASK = [
    (re.compile(r'(?i)((?:api[_-]?key|token|secret|password|authorization)\s*[:=]\s*["\']?)([^"\'\s,}\]]+)'), r'\1***'),
    (re.compile(r'sk-[A-Za-z0-9_\-]{6,}'), '***'),
    (re.compile(r'\b[A-Za-z0-9_\-]{32,}\b'), '***'),
]

def mask(line):
    for pat, rep in MASK:
        line = pat.sub(rep, line)
    return line

path = os.path.expanduser(sys.argv[1])
start = int(sys.argv[2])
end = int(sys.argv[3])
lines = open(path, encoding='utf-8', errors='replace').read().splitlines()
for i in range(start - 1, min(end, len(lines))):
    print(str(i + 1) + ': ' + mask(lines[i]))
