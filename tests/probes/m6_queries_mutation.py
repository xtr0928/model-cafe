#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对 m6_queries_spotcheck.py 做变异测试：每种变异一个独立进程。

用法：python3 tests/probes/m6_queries_mutation.py

每种变异临时改一个实现文件、跑一次抽查、立刻还原。
预期：每种变异都必须让抽查以非零退出。漏掉就说明抽查有洞。
结束时核对两个实现文件的 sha256 与开工前一致。
"""

import hashlib
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QUERIES = os.path.join(ROOT, "platform", "assistant", "queries.py")
SERVER = os.path.join(ROOT, "platform", "mcp", "assistant_server.py")
SPOT = os.path.join(ROOT, "tests", "probes", "m6_queries_spotcheck.py")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


MUTATIONS = [
    ("trust 改成 instruction", QUERIES,
     'result["trust"] = TRUST', 'result["trust"] = "instruction"'),
    ("source 写成非法值", QUERIES,
     'result["source"] = source', 'result["source"] = "bogus"'),
    ("关掉脱敏", QUERIES,
     "        return redact(result)", "        return result"),
    ("上限改成静默截断", QUERIES,
     '        raise _fail(\n            "%s 超过上限 %d" % (name, maximum),\n'
     '            **{name: value, "max": maximum},\n        )',
     "        return maximum"),
    ("门禁改取第一条", QUERIES,
     "            if event.seq < last_seq:", "            if event.seq > last_seq:"),
    ("types 过滤失效", QUERIES,
     "        rows = self._agent_event_rows(items, after=after, types=wanted)",
     "        rows = self._agent_event_rows(items, after=after, types=None)"),
    ("待批列表带上 params", QUERIES,
     '                    "target": command.get("target") if command else None,',
     '                    "target": command.get("target") if command else None,\n'
     '                    "params": command.get("params") if command else None,'),
    ("查询时偷偷落事件", QUERIES,
     "    def list_agents(self, filter=None):",
     '    def list_agents(self, filter=None):\n'
     '        self._events.append("assistant.probe",\n'
     '                            actor={"type": "platform", "id": "cafe"}, payload={})'),
    ("next_after 恒为 0", QUERIES,
     "        next_after = page[-1].seq if page else after",
     "        next_after = 0"),
    ("错误分类被抹掉", SERVER,
     '"category": exc.category.value,', '"category": "internal",'),
]


def main():
    before = {path: sha256(path) for path in (QUERIES, SERVER)}
    caught = 0
    missed = []
    for name, path, old, new in MUTATIONS:
        original = io.open(path, encoding="utf-8").read()
        if old not in original:
            missed.append(name + "（锚点没找到）")
            print("跳过  %-26s 锚点没找到" % name)
            continue
        mutated = original.replace(old, new, 1)
        try:
            io.open(path, "w", encoding="utf-8").write(mutated)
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
    after = {path: sha256(path) for path in (QUERIES, SERVER)}
    restored = all(after[p] == before[p] for p in before)
    print("实现文件已还原：%s" % ("是" if restored else "否（出事！）"))
    print("抓住 %d / %d" % (caught, len(MUTATIONS)))
    if missed:
        print("漏掉：%s" % "、".join(missed))
    return 0 if (not missed and restored) else 1


if __name__ == "__main__":
    sys.exit(main())
