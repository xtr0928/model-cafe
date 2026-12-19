#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4-T1 独立抽查：工作区快照与只读裁决。

不采信子代理自己的测试；每一条都对着 M4 契约第 4、5 节与第 3 节第 2 到 8 条自己验。
运行：python3 tests/probes/snapshot_readonly_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from runner import readonly as ro  # noqa: E402
from runner.snapshot import diff_snapshots, take_snapshot  # noqa: E402

problems = []
count = 0


def check(name, cond, detail=''):
    global count
    count += 1
    if cond:
        print('  通过  %s' % name)
    else:
        print('  不过  %s  %s' % (name, detail))
        problems.append('%s %s' % (name, detail))


def git(args, cwd):
    subprocess.run(['git'] + args, cwd=cwd, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, check=False)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


tmp = tempfile.mkdtemp(prefix='cafe-m4-t1-')
try:
    repo = os.path.join(tmp, 'repo')
    os.makedirs(repo)
    git(['init', '-q'], repo)
    git(['config', 'user.email', 'spot@example.invalid'], repo)
    git(['config', 'user.name', 'spot'], repo)
    write(os.path.join(repo, 'a.txt'), '原始内容\n')
    write(os.path.join(repo, 'sub', 'b.txt'), '子目录\n')
    write(os.path.join(repo, '.gitignore'), 'ignored.log\n')
    write(os.path.join(repo, 'ignored.log'), '被忽略的文件\n')
    git(['add', '-A'], repo)
    git(['commit', '-q', '-m', 'base'], repo)
    write(os.path.join(repo, 'untracked.txt'), '未跟踪\n')

    print('A 快照')

    s1 = take_snapshot(repo)
    check('A1 .git 不进快照', not any(p.startswith('.git/') or p == '.git' for p in s1.files),
          str(sorted(s1.files)[:8]))
    check('A2 已跟踪文件在快照里', 'a.txt' in s1.files and 'sub/b.txt' in s1.files,
          str(sorted(s1.files)))
    check('A2 未跟踪文件也在快照里', 'untracked.txt' in s1.files, str(sorted(s1.files)))
    check('A2 gitignore 忽略的文件也在快照里', 'ignored.log' in s1.files, str(sorted(s1.files)))
    check('A3 摘要与重算一致',
          s1.files['a.txt']['sha256'] == hashlib.sha256('原始内容\n'.encode('utf-8')).hexdigest(),
          str(s1.files['a.txt']))
    check('A3 记了字节数', s1.files['a.txt']['bytes'] == len('原始内容\n'.encode('utf-8')))
    check('A4 status_porcelain 非空', len(s1.status_porcelain) > 0, str(s1.status_porcelain))

    s_ign = take_snapshot(repo, ignore_prefixes=('sub',))
    check('A5 ignore_prefixes 生效', 'sub/b.txt' not in s_ign.files, str(sorted(s_ign.files)))

    big = os.path.join(repo, 'big.bin')
    with open(big, 'wb') as fh:
        fh.write(b'x' * 2048)
    s_big = take_snapshot(repo, max_bytes=1024)
    check('A6 大文件进 digest_skipped', 'big.bin' in s_big.digest_skipped, str(s_big.digest_skipped))
    check('A6 大文件 sha256 记 None 但记了大小',
          s_big.files['big.bin']['sha256'] is None and s_big.files['big.bin']['bytes'] == 2048,
          str(s_big.files.get('big.bin')))
    os.remove(big)

    os.symlink('a.txt', os.path.join(repo, 'link.txt'))
    s_link = take_snapshot(repo)
    link_digest = s_link.files.get('link.txt', {}).get('sha256')
    real_digest = s_link.files['a.txt']['sha256']
    check('A7 符号链接不跟随（摘要不等于目标文件）', link_digest != real_digest,
          '%s 对 %s' % (link_digest, real_digest))
    os.remove(os.path.join(repo, 'link.txt'))

    print('B 比对')

    write(os.path.join(repo, 'a.txt'), '改过的内容\n')
    write(os.path.join(repo, 'new.txt'), '新文件\n')
    os.remove(os.path.join(repo, 'sub', 'b.txt'))
    s2 = take_snapshot(repo)
    d = diff_snapshots(s1, s2)
    check('B1 改动的文件被报出来', any(x.get('path') == 'a.txt' for x in d['changed']), str(d['changed']))
    check('B2 新增的文件被报出来', any(x.get('path') == 'new.txt' for x in d['added']), str(d['added']))
    check('B3 删除的文件被报出来', any(x.get('path') == 'sub/b.txt' for x in d['removed']), str(d['removed']))
    check('B4 没动过的文件不报', not any(x.get('path') == 'untracked.txt' for x in d['changed'] + d['added']),
          str(d))

    s3 = take_snapshot(repo)
    d_same = diff_snapshots(s2, s3)
    check('B5 两次相同快照零差异',
          not d_same['changed'] and not d_same['added'] and not d_same['removed'], str(d_same))

    write(os.path.join(repo, 'a.txt'), '原始内容\n')
    s4 = take_snapshot(repo)
    d_rev = diff_snapshots(s1, s4)
    check('B6 改了又改回来不算差异（按内容判）',
          not any(x.get('path') == 'a.txt' for x in d_rev['changed']), str(d_rev['changed']))

    write(os.path.join(repo, 'untracked.txt'), '未跟踪被改了\n')
    s5 = take_snapshot(repo)
    d_dirty = diff_snapshots(s1, s5, baseline_dirty=('untracked.txt',))
    check('B7 基线脏文件被排除',
          not any(x.get('path') == 'untracked.txt' for x in d_dirty['changed']), str(d_dirty['changed']))
    d_nodirty = diff_snapshots(s1, s5)
    check('B7 不排除时照样报出来',
          any(x.get('path') == 'untracked.txt' for x in d_nodirty['changed']), str(d_nodirty['changed']))

    print('C 只读裁决')

    check('C1 等级与限制说明',
          ro.READONLY_LEVEL == 'audit-readonly' and '不是安全边界' in ro.READONLY_LIMITATION,
          '%s / %s' % (ro.READONLY_LEVEL, ro.READONLY_LIMITATION))
    check('C2 提交工具名精确',
          ro.SUBMIT_TITLE == 'mcp__cafe-submit__submit_artifact', ro.SUBMIT_TITLE)
    check('C3 精确匹配放行', ro.is_platform_submit('mcp__cafe-submit__submit_artifact') is True)
    for bad in ['mcp__evil__submit_artifact', 'mcp__cafe-submit__submit_artifact_x',
                'submit_artifact', 'mcp__cafe-submit__write_file', 'cafe-submit submit_artifact',
                ' mcp__cafe-submit__submit_artifact', 'mcp__cafe-submit__submit_artifact ',
                'MCP__CAFE-SUBMIT__SUBMIT_ARTIFACT', 'mcp__cafe-submit__submit_artifact\n']:
        check('C4 拒绝 %r' % bad, ro.is_platform_submit(bad) is False)
    check('C4 非字符串不炸', ro.is_platform_submit(None) is False and ro.is_platform_submit(123) is False)

    opts = [{'optionId': 'approve_once', 'name': 'Approve once', 'kind': 'allow_once'},
            {'optionId': 'reject', 'name': 'Reject', 'kind': 'reject_once'}]

    def req(title, raw=None):
        call = {'toolCallId': '0:tool_x', 'title': title}
        if raw is not None:
            call['rawInput'] = raw
        return {'sessionId': 's', 'options': opts, 'toolCall': call}

    allow = ro.readonly_policy(req('mcp__cafe-submit__submit_artifact'))
    check('C5 只读阶段放行平台提交工具',
          allow is not None and allow.get('outcome', {}).get('outcome') == 'selected', str(allow))
    for title in ['write file', 'fs/write_text_file', 'run command', 'delete file', 'git push',
                  'mcp__evil__submit_artifact', 'read file']:
        check('C6 只读阶段拒绝 %r' % title, ro.readonly_policy(req(title)) is None)
    check('C7 参数不是字典时不表态',
          ro.readonly_policy('x') is None and ro.readonly_policy(None) is None)
    check('C8 没有可选项时不放行',
          ro.readonly_policy({'toolCall': {'title': 'mcp__cafe-submit__submit_artifact'}, 'options': []}) is None)

    print('D edit 裁决')

    root = repo
    inside = os.path.join(repo, 'a.txt')
    outside = os.path.join(tmp, 'outside.txt')
    write(outside, '外面\n')

    r_write = ro.edit_policy(req('write file', {'path': inside}), root=root)
    check('D1 工作区内写文件在 edit 阶段放行',
          r_write is not None and r_write.get('outcome', {}).get('outcome') == 'selected', str(r_write))
    r_out = ro.edit_policy(req('write file', {'path': outside}), root=root)
    check('D2 工作区外写文件不放行', r_out is None or r_out.get('outcome', {}).get('outcome') == 'cancelled',
          str(r_out))
    for title, raw in [('delete file', {'path': inside}), ('git push', {}),
                       ('publish package', {}), ('read credential', {'path': '~/.ssh/id_rsa'})]:
        res = ro.edit_policy(req(title, raw), root=root)
        ok = res is None or res.get('outcome', {}).get('outcome') == 'cancelled'
        check('D3 edit 阶段拒绝 %r' % title, ok, str(res))
    r_read = ro.edit_policy(req('read file', {'path': inside}), root=root)
    check('D4 edit 阶段放行读文件',
          r_read is not None and r_read.get('outcome', {}).get('outcome') == 'selected', str(r_read))
    r_auto = ro.edit_policy(req('write file', {'path': inside}), root=root, mode='auto')
    check('D5 auto 模式一律拒绝',
          r_auto is None or r_auto.get('outcome', {}).get('outcome') == 'cancelled', str(r_auto))

    print('E 模式锁')

    class FakeSession(object):
        def __init__(self, fail=False):
            self.fail = fail
            self.called = None

        def set_mode(self, mode):
            self.called = mode
            if self.fail:
                raise RuntimeError('Unknown modeId: %s' % mode)
            return None

    ok_lock = ro.mode_lock(FakeSession(), 'plan')
    check('E1 锁成功时 supported 为真', ok_lock['supported'] is True and ok_lock['reason'], str(ok_lock))
    bad_lock = ro.mode_lock(FakeSession(fail=True), 'plan')
    check('E2 锁失败时 supported 为假且带原因',
          bad_lock['supported'] is False and 'Unknown modeId' in bad_lock['reason'], str(bad_lock))
    none_lock = ro.mode_lock(None, 'plan')
    check('E3 没有会话时 supported 为假', none_lock['supported'] is False, str(none_lock))

    class NoSetter(object):
        pass

    check('E4 会话没有 set_mode 时 supported 为假',
          ro.mode_lock(NoSetter(), 'plan')['supported'] is False)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('')
print('共 %d 项，不过 %d 项' % (count, len(problems)))
if problems:
    for p in problems:
        print('  不过：%s' % p)
    sys.exit(1)
print('独立抽查全过')
sys.exit(0)
