#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对 m7_profiles_spotcheck.py 做变异测试：每种变异一个独立进程。

用法：python3 tests/probes/m7_profiles_mutation.py

预期：每种变异都必须让抽查以非零退出。漏掉就说明抽查有洞。
结束时核对两个实现文件的 sha256 与开工前一致。
"""

import hashlib
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROFILES = os.path.join(ROOT, "platform", "providers", "profiles.py")
PREFLIGHT = os.path.join(ROOT, "platform", "runner", "preflight.py")
SPOT = os.path.join(ROOT, "tests", "probes", "m7_profiles_spotcheck.py")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


MUTATIONS = [
    ("GATES 顺序颠倒", PROFILES,
     'GATES = ("tool_calls", "streaming", "context_params", "min_e2e")',
     'GATES = ("min_e2e", "context_params", "streaming", "tool_calls")'),
    ("只认真值改成 bool", PROFILES,
     "        if not (found and value is True):",
     "        if not (found and bool(value)):"),
    ("去掉旧键名映射", PROFILES,
     "            if legacy is not None and legacy in block:",
     "            if False:"),
    ("缺文件改成抛错", PROFILES,
     "    if not path.is_file():\n        return None",
     '    if not path.is_file():\n        raise _fail("档案不存在", path=str(path))'),
    ("list_providers 不排序", PROFILES,
     "    return sorted(names)", "    return names"),
    ("identity 少一个键", PROFILES,
     '        "provider": _provider_id(profile),\n        "model": _model_id(profile),',
     '        "provider": _provider_id(profile),'),
    ("空 provider 也算存在", PROFILES,
     "    if not provider:\n        return False",
     "    if not provider:\n        return True"),
    ("is_provider_profile 恒真", PROFILES,
     '    if "provider" not in profile:\n        return False',
     '    if "provider" not in profile:\n        return True'),
    ("体检不传 provider", PREFLIGHT,
     "profile = load_profile(rb.harness, profiles_dir, provider=rb.provider)",
     "profile = load_profile(rb.harness, profiles_dir)"),
    ("allow_unverified 放行闸", PREFLIGHT,
     "        if provider_profile_used:",
     "        if provider_profile_used and not allow_unverified:"),
]


def main():
    before = {path: sha256(path) for path in (PROFILES, PREFLIGHT)}
    caught = 0
    missed = []
    for name, path, old, new in MUTATIONS:
        original = io.open(path, encoding="utf-8").read()
        if original.count(old) != 1:
            missed.append(name + "（锚点 count=%d）" % original.count(old))
            print("跳过  %-26s 锚点 count=%d" % (name, original.count(old)))
            continue
        try:
            io.open(path, "w", encoding="utf-8").write(original.replace(old, new, 1))
            proc = subprocess.run([sys.executable, SPOT], capture_output=True,
                                  text=True, cwd=ROOT, timeout=300)
            fails = [line for line in proc.stdout.splitlines() if line.startswith("FAIL")]
            if proc.returncode != 0 and fails:
                caught += 1
                print("抓住  %-26s 退出码 %d，抓到 %d 条：%s"
                      % (name, proc.returncode, len(fails), fails[0][:110]))
            else:
                missed.append(name)
                print("漏掉  %-26s 退出码 %d，FAIL 行 %d"
                      % (name, proc.returncode, len(fails)))
        finally:
            io.open(path, "w", encoding="utf-8").write(original)

    print("")
    after = {path: sha256(path) for path in (PROFILES, PREFLIGHT)}
    restored = all(after[p] == before[p] for p in before)
    print("实现文件已还原：%s" % ("是" if restored else "否（出事！）"))
    print("抓住 %d / %d" % (caught, len(MUTATIONS)))
    if missed:
        print("漏掉：%s" % "、".join(missed))
    return 0 if (not missed and restored) else 1


if __name__ == "__main__":
    sys.exit(main())
