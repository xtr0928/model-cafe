#!/usr/bin/env python3
"""独立抽查脱敏：密钥类键名要打码，用量/计数类键名要保留。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from core.events import redact  # noqa: E402

sample = {
    "api_key": "abcdef123456",
    "access_token": "tok-xyz",
    "Authorization": "Basic Zm9v",
    "password": "hunter2",
    "input_tokens": 1234,
    "output_tokens": 56,
    "token_count": 7,
    "monkey": "banana",
    "note": "key is sk-abcdefgh12345678 and Bearer abc.def.ghi",
}
out = redact(sample)
print(out)

problems = []
for k in ('api_key', 'access_token', 'Authorization', 'password'):
    if out[k] != "***":
        problems.append(k + " 应被打码，实际 " + repr(out[k]))
for k, v in (('input_tokens', 1234), ('output_tokens', 56), ('token_count', 7), ('monkey', 'banana')):
    if out[k] != v:
        problems.append(k + ' 应原样保留，实际 ' + repr(out[k]))
if "sk-" in out["note"] or "abc.def.ghi" in out["note"]:
    problems.append("字符串里的 sk- 与 Bearer 之后未打码: " + out["note"])
if sample['api_key'] != 'abcdef123456':
    problems.append("入参被修改了")

if problems:
    print("SPOTCHECK FAIL")
    for p in problems:
        print(" - " + p)
    sys.exit(1)
print("SPOTCHECK OK")
