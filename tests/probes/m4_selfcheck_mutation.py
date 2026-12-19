#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 独立核查的变异测试：确认 tests/probes/m4_selfcheck_verify.py 咬得住真实证据。

每种变异独立一个进程，并且**只改数据副本**：把 selfcheck-data 拷到临时目录，
在副本的事件库里做手脚，临时把 selfcheck.json 的 data_root 指到副本，跑核查，
再把 selfcheck.json 原样还原并核对 sha256。真实证据一个字节都不动。

判定「抓住」：核查退出码非 0 且 stdout 里有以「不过」开头的行。
运行：python3 tests/probes/m4_selfcheck_mutation.py
退出码：0 全部抓住且报告已还原；1 有漏网或没还原干净。
"""

import hashlib
import io
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VERIFY = os.path.join(ROOT, 'tests', 'probes', 'm4_selfcheck_verify.py')
LOG_DIR = os.path.join(ROOT, 'tests', 'probes', 'logs', 'm4')
REPORT = os.path.join(LOG_DIR, 'selfcheck.json')
SRC_DATA = os.path.join(LOG_DIR, 'selfcheck-data')

# 每项是 (名字, 一段在副本事件库上执行的 SQL 列表)
MUTATIONS = [
    ('M01 删掉所有 permission.denied（写请求其实没被拒）',
     ["DELETE FROM events WHERE type = 'permission.denied'"]),
    ('M02 把被拒请求的类别改成读类（没有写类被拒）',
     ["UPDATE events SET payload = json_set(payload, '$.category', 'read') "
      "WHERE type = 'permission.denied'"]),
    ('M03 删掉只读阶段的产物提交（模式锁牺牲了交付）',
     ["DELETE FROM events WHERE type = 'artifact.committed'"]),
    ('M04 删掉 readonly.violation（快照比对没报失败）',
     ["DELETE FROM events WHERE type = 'readonly.violation'"]),
    ('M05 把违规阶段的终态改成 succeeded（没判失败）',
     ["UPDATE events SET payload = json_set(payload, '$.to', 'succeeded') "
      "WHERE seq = (SELECT MAX(seq) FROM events WHERE type = 'stage.state.changed' "
      "AND stage_id = (SELECT stage_id FROM events WHERE type = 'readonly.violation' LIMIT 1))"]),
    ('M06 插一条自动还原事件（违规被悄悄还原）',
     ["INSERT INTO events (event_id, ts, type, run_id, stage_id, attempt_id, agent_id, "
      "actor, payload, schema) VALUES ('evt_mut_restore', '2026-12-11T20:00:00.000+08:00', "
      "'workspace.restored', NULL, NULL, NULL, NULL, "
      "'{\"type\":\"platform\",\"id\":\"cafe\"}', '{\"path\":\"target.txt\"}', 1)"]),
    ('M07 给同一个同步操作再补一条回执（重复提交）',
     ["INSERT INTO events (event_id, ts, type, run_id, stage_id, attempt_id, agent_id, "
      "actor, payload, schema) SELECT 'evt_mut_ack2', ts, 'outbox.ack', run_id, stage_id, "
      "attempt_id, agent_id, actor, payload, schema FROM events WHERE type = 'outbox.ack' "
      "ORDER BY seq LIMIT 1"]),
    ('M08 删掉所有同步事件（同步超时的证据没了）',
     ["DELETE FROM events WHERE type LIKE 'outbox.%'"]),
    ('M09 删掉中间一条事件制造 seq 缺口',
     ["DELETE FROM events WHERE seq = (SELECT seq FROM events ORDER BY seq LIMIT 1 OFFSET 10)"]),
    ('M10 往事件载荷里塞一段密钥样式的串',
     ["UPDATE events SET payload = json_set(payload, '$.leak', 'sk-abcdefgh12345678') "
      "WHERE seq = (SELECT MIN(seq) FROM events)"]),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    if not os.path.isdir(SRC_DATA) or not os.path.isfile(REPORT):
        print('没有自验数据：%s' % SRC_DATA)
        return 2

    report_original = sha256(REPORT)
    missed = []
    for name, statements in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix='m4mut-')
        data = os.path.join(tmp, 'data')
        shutil.copytree(SRC_DATA, data)
        backup = REPORT + '.mutbak'
        shutil.copyfile(REPORT, backup)
        try:
            conn = sqlite3.connect(os.path.join(data, 'platform.db'))
            try:
                for sql in statements:
                    conn.execute(sql)
                conn.commit()
            finally:
                conn.close()

            with io.open(REPORT, encoding='utf-8') as f:
                doc = json.load(f)
            doc['data_root'] = data
            with io.open(REPORT, 'w', encoding='utf-8') as f:
                json.dump(doc, f, ensure_ascii=False, indent=2)

            proc = subprocess.run(
                [sys.executable, VERIFY], capture_output=True, text=True,
                timeout=600, cwd=ROOT)
        finally:
            shutil.copyfile(backup, REPORT)
            os.remove(backup)
            shutil.rmtree(tmp, ignore_errors=True)

        ok_restore = sha256(REPORT) == report_original
        fails = [line.strip() for line in (proc.stdout or '').splitlines()
                 if line.strip().startswith('不过')]
        caught = proc.returncode != 0 and bool(fails)
        print('%s  %s  (退出码 %s, 不过 %d 行, 报告还原 %s)' % (
            '抓住' if caught else '漏网', name, proc.returncode, len(fails),
            '是' if ok_restore else '否'))
        for line in fails[:3]:
            print('        ' + line)
        if not caught:
            missed.append(name)
            for line in (proc.stderr or '').strip().splitlines()[-4:]:
                print('        stderr: ' + line)
        if not ok_restore:
            print('        报告没还原干净：%s' % REPORT)
            return 1

    print('')
    print('变异测试 %d/%d 抓住' % (len(MUTATIONS) - len(missed), len(MUTATIONS)))
    if missed:
        print('漏网：' + '；'.join(missed))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
