#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M3-T3 独立抽查：JSON Schema 校验器、产物不可变存储、提交通道泛化。

不采信子代理自己的测试；每一条都对着 M3 契约第 8 节自己验。
运行：python3 tests/probes/artifacts_spotcheck.py
退出码：0 全过；1 有不过的。
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

import runner.artifacts as art_mod  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.jsonschema import SUPPORTED_KEYWORDS, validate  # noqa: E402
from runner.artifacts import ArtifactStore, new_artifact_id  # noqa: E402

SERVER = os.path.join(ROOT, 'platform', 'mcp', 'submit_server.py')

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


def expect_error(name, fn, category=ErrorCategory.PRECONDITION_FAILED):
    try:
        fn()
    except PlatformError as exc:
        check(name, exc.category == category, '分类是 %s' % exc.category)
        return exc
    except Exception as exc:
        check(name, False, '抛的不是 PlatformError：%r' % (exc,))
        return None
    check(name, False, '没有抛错')
    return None


# ---------------- C JSON Schema 校验器 ----------------

print('C JSON Schema 校验器')

want_kw = ("type", "required", "properties", "items", "enum", "additionalProperties",
           "minimum", "maximum", "minLength", "maxLength", "pattern")
check('C1 支持的关键字与契约一致', tuple(SUPPORTED_KEYWORDS) == want_kw, str(SUPPORTED_KEYWORDS))

SCHEMA = {
    "type": "object",
    "required": ["verdict", "summary"],
    "properties": {
        "verdict": {"type": "string", "enum": ["pass", "fail"]},
        "summary": {"type": "string", "minLength": 1, "maxLength": 20},
        "score": {"type": "integer", "minimum": 0, "maximum": 100},
        "tag": {"type": "string", "pattern": "^[a-z]+$"},
        "items": {"type": "array", "items": {"type": "object", "required": ["id"],
                                             "properties": {"id": {"type": "string"}}}},
    },
    "additionalProperties": False,
}
good = {"verdict": "pass", "summary": "ok", "score": 60, "tag": "abc",
        "items": [{"id": "a"}, {"id": "b"}]}
check('C2 合规实例零错误', validate(good, SCHEMA) == [], str(validate(good, SCHEMA)))
check('C3 缺必填字段报错', any('缺少必填字段' in e for e in validate({"verdict": "pass"}, SCHEMA)))
check('C4 类型不符报错', any('应为 string' in e for e in validate(dict(good, summary=1), SCHEMA)))
check('C5 enum 不符报错', any('只能取' in e for e in validate(dict(good, verdict="maybe"), SCHEMA)))
check('C6 多余字段报错', any('额外字段' in e for e in validate(dict(good, extra=1), SCHEMA)))
check('C7 数组元素错误带下标',
      any('items[1]' in e for e in validate(dict(good, items=[{"id": "a"}, {}]), SCHEMA)))
check('C8 数值越界报错', any('不能小于' in e for e in validate(dict(good, score=-1), SCHEMA))
      and any('不能大于' in e for e in validate(dict(good, score=101), SCHEMA)))
check('C8 字符串长度报错',
      any('长度至少' in e for e in validate(dict(good, summary=""), SCHEMA))
      and any('长度最多' in e for e in validate(dict(good, summary="x" * 30), SCHEMA)))
check('C8 正则不符报错', any('不匹配模式' in e for e in validate(dict(good, tag="AB1"), SCHEMA)))
check('C9 字段路径带层级',
      any(e.startswith('$.score') for e in validate(dict(good, score="x"), SCHEMA)))
check('C10 布尔不算整数', validate({"n": True}, {"type": "object", "properties": {"n": {"type": "integer"}}}) != [])
check('C11 未知关键字被忽略',
      validate({"a": 1}, {"$schema": "https://json-schema.org/draft/2020-12/schema",
                          "type": "object", "allOf": [{"type": "object"}],
                          "$defs": {"x": {"type": "string"}},
                          "properties": {"a": {"type": "integer", "format": "int32"}}}) == [],
      str(validate({"a": 1}, {"type": "object", "properties": {"a": {"type": "integer", "format": "int32"}}})))
check('C12 2020-12 的 prefixItems 不报错',
      validate([1, 2], {"type": "array", "prefixItems": [{"type": "string"}]}) == [])

# ---------------- D 产物不可变存储 ----------------

print('D 产物不可变存储')

tmp = tempfile.mkdtemp(prefix='cafe-t3-spot-')
try:
    data_dir = os.path.join(tmp, 'data')
    store = ArtifactStore(data_dir)
    schema_root = os.path.join(tmp, 'pkg')
    os.makedirs(schema_root, exist_ok=True)
    with open(os.path.join(schema_root, 'review.v1.json'), 'w', encoding='utf-8') as fh:
        json.dump({"type": "object", "required": ["verdict"],
                   "properties": {"verdict": {"type": "string", "enum": ["pass", "fail"]}},
                   "additionalProperties": False}, fh, ensure_ascii=False)

    def write_stage(attempt_id, files):
        area = store.stage_area(attempt_id)
        for rel, content in files.items():
            full = os.path.join(area, rel)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            mode = 'wb' if isinstance(content, bytes) else 'w'
            with open(full, mode, **({} if isinstance(content, bytes) else {'encoding': 'utf-8'})) as fh:
                fh.write(content)
        return area

    decl_two = [
        {"name": "plan", "kind": "file", "path": "plan.md", "required": True},
        {"name": "review", "kind": "json", "path": "review.json",
         "schema": "review.v1.json", "required": True},
    ]

    write_stage('att_ok', {"plan.md": "方案正文\n", "review.json": json.dumps({"verdict": "pass"})} if False else
                {"plan.md": "方案正文\n", "review.json": json.dumps({"verdict": "pass"}, ensure_ascii=False)})
    got = store.collect(attempt_id='att_ok', stage_id='stg_ok', declared_outputs=decl_two,
                        upstream=(), schema_root=schema_root)
    check('D1 正常提交返回两个产物', len(got) == 2, str(len(got)))
    a0, a1 = got
    check('D2 artifact_id 形如 art_ 加 26 位',
          a0.artifact_id.startswith('art_') and len(a0.artifact_id) == 30, a0.artifact_id)
    body = store.read(a0.artifact_id)
    check('D2 读回来的字节与提交一致', body == "方案正文\n".encode('utf-8'), repr(body[:20]))
    import hashlib
    check('D2 sha256 与重算一致',
          hashlib.sha256(body).hexdigest() == a0.sha256 and a0.bytes == len(body))
    meta_path = os.path.join(data_dir, 'artifacts', a0.artifact_id, 'artifact.json')
    with open(meta_path, encoding='utf-8') as fh:
        meta = json.load(fh)
    check('D2 artifact.json 字段与 Artifact 一致',
          meta['artifact_id'] == a0.artifact_id and meta['sha256'] == a0.sha256
          and meta['bytes'] == a0.bytes and meta['kind'] == 'file' and meta['name'] == 'plan'
          and meta['stage_id'] == 'stg_ok' and meta['attempt_id'] == 'att_ok', str(meta))
    check('D2 path 相对 data_dir', a0.path == 'artifacts/%s/plan.md' % a0.artifact_id, a0.path)
    check('D2 upstream 记录', a0.upstream == () and a1.upstream == ())
    check('D2 json 产物 kind 为 json', a1.kind == 'json')
    check('D3 两个 artifact_id 互不相同', a0.artifact_id != a1.artifact_id)

    before = sorted(os.listdir(os.path.join(data_dir, 'artifacts')))
    write_stage('att_missing', {"plan.md": "只有方案\n"})
    expect_error('D4 缺一个声明输出就整体失败',
                 lambda: store.collect(attempt_id='att_missing', stage_id='stg_m',
                                       declared_outputs=decl_two, upstream=(),
                                       schema_root=schema_root))
    after = sorted(os.listdir(os.path.join(data_dir, 'artifacts')))
    check('D4 失败时一个产物都不落盘', before == after, '%s 对 %s' % (before, after))

    write_stage('att_abs', {"plan.md": "x"})
    expect_error('D5 绝对路径被拒',
                 lambda: store.collect(attempt_id='att_abs', stage_id='s',
                                       declared_outputs=[{"name": "plan", "kind": "file",
                                                          "path": "/etc/passwd"}],
                                       upstream=(), schema_root=schema_root))
    expect_error('D6 含 .. 的路径被拒',
                 lambda: store.collect(attempt_id='att_abs', stage_id='s',
                                       declared_outputs=[{"name": "plan", "kind": "file",
                                                          "path": "../plan.md"}],
                                       upstream=(), schema_root=schema_root))

    area = store.stage_area('att_link')
    with open(os.path.join(tmp, 'outside.md'), 'w', encoding='utf-8') as fh:
        fh.write('外面的文件')
    os.symlink(os.path.join(tmp, 'outside.md'), os.path.join(area, 'link.md'))
    expect_error('D7 符号链接被拒',
                 lambda: store.collect(attempt_id='att_link', stage_id='s',
                                       declared_outputs=[{"name": "plan", "kind": "file",
                                                          "path": "link.md"}],
                                       upstream=(), schema_root=schema_root))

    area = store.stage_area('att_hard')
    with open(os.path.join(area, 'real.md'), 'w', encoding='utf-8') as fh:
        fh.write('真实文件')
    os.link(os.path.join(area, 'real.md'), os.path.join(area, 'hard.md'))
    expect_error('D8 硬链接被拒',
                 lambda: store.collect(attempt_id='att_hard', stage_id='s',
                                       declared_outputs=[{"name": "plan", "kind": "file",
                                                          "path": "hard.md"}],
                                       upstream=(), schema_root=schema_root))

    write_stage('att_big', {"plan.md": "x" * 100})
    expect_error('D9 超过大小上限被拒',
                 lambda: store.collect(attempt_id='att_big', stage_id='s',
                                       declared_outputs=[{"name": "plan", "kind": "file",
                                                          "path": "plan.md"}],
                                       upstream=(), schema_root=schema_root, max_bytes=10))

    write_stage('att_badjson', {"review.json": "{不是 json"})
    expect_error('D10 json 解析失败被拒',
                 lambda: store.collect(attempt_id='att_badjson', stage_id='s',
                                       declared_outputs=[{"name": "review", "kind": "json",
                                                          "path": "review.json",
                                                          "schema": "review.v1.json"}],
                                       upstream=(), schema_root=schema_root))

    write_stage('att_badschema', {"review.json": json.dumps({"verdict": "unknown"})})
    exc = expect_error('D11 json 不合 schema 被拒',
                       lambda: store.collect(attempt_id='att_badschema', stage_id='s',
                                             declared_outputs=[{"name": "review", "kind": "json",
                                                                "path": "review.json",
                                                                "schema": "review.v1.json"}],
                                             upstream=(), schema_root=schema_root))
    if exc is not None:
        check('D11 错误里带字段信息', 'verdict' in json.dumps(exc.details, ensure_ascii=False),
              json.dumps(exc.details, ensure_ascii=False)[:120])

    write_stage('att_kind', {"plan.md": "x"})
    expect_error('D12 未知 kind 被拒',
                 lambda: store.collect(attempt_id='att_kind', stage_id='s',
                                       declared_outputs=[{"name": "plan", "kind": "binary",
                                                          "path": "plan.md"}],
                                       upstream=(), schema_root=schema_root))
    expect_error('D13 缺输出名被拒',
                 lambda: store.collect(attempt_id='att_kind', stage_id='s',
                                       declared_outputs=[{"kind": "file", "path": "plan.md"}],
                                       upstream=(), schema_root=schema_root))
    expect_error('D13 缺路径被拒',
                 lambda: store.collect(attempt_id='att_kind', stage_id='s',
                                       declared_outputs=[{"name": "plan", "kind": "file"}],
                                       upstream=(), schema_root=schema_root))
    expect_error('D14 schema 文件不存在被拒',
                 lambda: store.collect(attempt_id='att_kind', stage_id='s',
                                       declared_outputs=[{"name": "r", "kind": "json",
                                                          "path": "plan.md",
                                                          "schema": "nope.json"}],
                                       upstream=(), schema_root=schema_root))

    orig_new = art_mod.new_artifact_id
    art_mod.new_artifact_id = lambda: a0.artifact_id
    try:
        expect_error('D15 已存在的 artifact_id 不得覆盖',
                     lambda: store.collect(attempt_id='att_kind', stage_id='s',
                                           declared_outputs=[{"name": "plan", "kind": "file",
                                                              "path": "plan.md"}],
                                           upstream=(), schema_root=schema_root),
                     category=ErrorCategory.INTERNAL)
    finally:
        art_mod.new_artifact_id = orig_new
    check('D15 原产物没被改写',
          store.read(a0.artifact_id) == "方案正文\n".encode('utf-8'))
    leftovers = [x for x in os.listdir(os.path.join(data_dir, 'artifacts')) if x.startswith('.tmp-')]
    check('D15 失败后不留临时目录', leftovers == [], str(leftovers))

    write_stage('att_nested', {"discussion/consensus.json": json.dumps({"verdict": "pass"}),
                               "plan.md": "嵌套路径\n"})
    nested = store.collect(attempt_id='att_nested', stage_id='stg_ok',
                           declared_outputs=[{"name": "consensus", "kind": "json",
                                              "path": "discussion/consensus.json",
                                              "schema": "review.v1.json"},
                                             {"name": "plan", "kind": "file", "path": "plan.md"}],
                           upstream=(a0.artifact_id,), schema_root=schema_root)
    check('D16 嵌套相对路径可用', len(nested) == 2 and nested[0].upstream == (a0.artifact_id,))
    check('D16 产物本体落在不可变区',
          os.path.isfile(os.path.join(data_dir, nested[0].path)))

    write_stage('att_again', {"plan.md": "改过的临时区\n"})
    again = store.collect(attempt_id='att_again', stage_id='stg_ok',
                          declared_outputs=[{"name": "plan", "kind": "file", "path": "plan.md"}],
                          upstream=(), schema_root=schema_root)
    check('D17 重试产生新 artifact_id，旧产物不变',
          again[0].artifact_id != a0.artifact_id
          and store.read(a0.artifact_id) == "方案正文\n".encode('utf-8'))

    staged = store.list_stage('stg_ok')
    # stg_ok 阶段共 5 个产物：att_ok 两个、att_nested 两个、att_again 一个
    check('D18 list_stage 只列本阶段', all(x.stage_id == 'stg_ok' for x in staged) and len(staged) == 5,
          str([(x.artifact_id, x.stage_id) for x in staged]))
    every = []
    for entry in sorted(os.listdir(os.path.join(data_dir, 'artifacts'))):
        mp = os.path.join(data_dir, 'artifacts', entry, 'artifact.json')
        if os.path.isfile(mp):
            with open(mp, encoding='utf-8') as fh:
                every.append(json.load(fh)['stage_id'])
    check('D18 此刻存储区里只有 stg_ok 的产物', every == ['stg_ok'] * 5, str(every))
    expect_error('D19 取不存在的产物被拒', lambda: store.get('art_nope'))
    check('D20 新 ID 与旧 ID 同格式',
          len(new_artifact_id()) == 30 and new_artifact_id().startswith('art_'))

    class FakePort(object):
        def __init__(self, pid, kind, path, required=True, schema=None):
            self.id = pid
            self.type = kind
            self.path = path
            self.required = required
            self.schema = schema

    write_stage('att_port', {"plan.md": "端口对象\n"})
    ported = store.collect(attempt_id='att_port', stage_id='stg_port',
                           declared_outputs=[FakePort('plan', 'file', 'plan.md')],
                           upstream=(), schema_root=schema_root)
    check('D21 直接吃 flow.Port 形状的声明', len(ported) == 1 and ported[0].name == 'plan')

    # ---------------- E 提交通道 ----------------

    print('E 提交通道')

    logdir = os.path.join(tmp, 'log')
    outdir = os.path.join(tmp, 'out')
    os.makedirs(logdir, exist_ok=True)
    os.makedirs(outdir, exist_ok=True)

    def run_server(msgs, spec_path=None, out_dir=outdir):
        env = dict(os.environ)
        env['CAFE_MCP_LOG_DIR'] = logdir
        env.pop('CAFE_MCP_STAGE_SPEC', None)
        env.pop('CAFE_MCP_OUT_DIR', None)
        if spec_path is not None:
            env['CAFE_MCP_STAGE_SPEC'] = spec_path
            if out_dir is not None:
                env['CAFE_MCP_OUT_DIR'] = out_dir
        payload = ''.join(json.dumps(m, ensure_ascii=False) + '\n' for m in msgs)
        proc = subprocess.run([sys.executable, SERVER], input=payload.encode('utf-8'),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=60)
        replies = []
        for line in proc.stdout.decode('utf-8').splitlines():
            line = line.strip()
            if line:
                replies.append(json.loads(line))
        return proc.returncode, replies, proc.stderr.decode('utf-8', 'replace')

    def by_id(replies, mid):
        for r in replies:
            if r.get('id') == mid:
                return r
        return None

    legacy_init = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                   "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                              "clientInfo": {"name": "spot", "version": "0"}}}
    legacy_list = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
    code, replies, err = run_server([legacy_init, legacy_list])
    check('E1 M1 legacy 握手与工具列表', code == 0 and by_id(replies, 1) is not None
          and [t['name'] for t in by_id(replies, 2)['result']['tools']] == ['submit_review'],
          str(replies)[:200])

    modern_discover = {"jsonrpc": "2.0", "id": 3, "method": "server/discover", "params": {
        "_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}}}
    modern_list = {"jsonrpc": "2.0", "id": 4, "method": "tools/list", "params": {
        "_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}}}
    code, replies, err = run_server([modern_discover, modern_list])
    disc = by_id(replies, 3)
    lst = by_id(replies, 4)
    check('E2 M1 modern 发现与缓存字段',
          disc is not None and disc['result']['supportedVersions'] == ['2026-07-28']
          and lst['result'].get('ttlMs') == 0 and lst['result'].get('cacheScope') == 'private',
          str(replies)[:200])

    bad_call = {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                "params": {"name": "submit_review", "arguments": {"verdict": "nope"}}}
    code, replies, err = run_server([bad_call])
    r5 = by_id(replies, 5)
    check('E3 M1 不合规参数回 isError',
          r5 is not None and r5.get('result', {}).get('isError') is True, str(r5)[:200])
    check('E3 M1 不合规时不写文件',
          not os.path.exists(os.path.join(logdir, 'submitted-review.json')))

    good_call = {"jsonrpc": "2.0", "id": 6, "method": "tools/call",
                 "params": {"name": "submit_review",
                            "arguments": {"verdict": "pass", "summary": "抽查", "must_fix": []}}}
    code, replies, err = run_server([good_call])
    r6 = by_id(replies, 6)
    stored = os.path.join(logdir, 'submitted-review.json')
    check('E4 M1 合规参数落盘',
          r6 is not None and r6.get('result', {}).get('structuredContent', {}).get('accepted') is True
          and os.path.isfile(stored), str(r6)[:200])
    if os.path.isfile(stored):
        with open(stored, encoding='utf-8') as fh:
            saved = json.load(fh)
        check('E4 落盘内容与参数一致',
              saved == {"verdict": "pass", "summary": "抽查", "must_fix": []}, str(saved))

    spec = {
        "server_name": "cafe-submit",
        "tools": [{
            "name": "submit_artifact",
            "description": "把本阶段的产物提交给平台。只有调用这个工具才算交付。",
            "inputSchema": {
                "$schema": "http://json-schema.org/draft-07/schema#",
                "type": "object",
                "required": ["plan"],
                "properties": {"plan": {"type": "string"}, "notes": {"type": "object"}},
                "additionalProperties": False,
            },
            "writes": {"plan": "plan.md", "notes": "notes.json"},
        }],
    }
    spec_path = os.path.join(tmp, 'spec.json')
    with open(spec_path, 'w', encoding='utf-8') as fh:
        json.dump(spec, fh, ensure_ascii=False)

    code, replies, err = run_server([modern_discover, modern_list], spec_path=spec_path)
    lst = by_id(replies, 4)
    tools = lst['result']['tools'] if lst else []
    check('E5 spec 模式只暴露 spec 里的工具',
          [t['name'] for t in tools] == ['submit_artifact'], str(tools)[:200])
    check('E5 spec 模式不暴露 writes',
          all('writes' not in t for t in tools), str(tools)[:200])
    check('E5 spec 模式仍带缓存字段',
          lst['result'].get('ttlMs') == 0 and lst['result'].get('cacheScope') == 'private')
    check('E5 spec 模式仍支持 modern 发现',
          by_id(replies, 3)['result']['supportedVersions'] == ['2026-07-28'])

    code, replies, err = run_server([legacy_init, legacy_list], spec_path=spec_path)
    check('E5 spec 模式仍支持 legacy 握手',
          by_id(replies, 1) is not None
          and [t['name'] for t in by_id(replies, 2)['result']['tools']] == ['submit_artifact'],
          str(replies)[:200])

    def call(mid, name, args):
        return {"jsonrpc": "2.0", "id": mid, "method": "tools/call",
                "params": {"name": name, "arguments": args}}

    before_files = sorted(os.listdir(outdir))
    code, replies, err = run_server([
        call(10, 'submit_review', {"verdict": "pass", "summary": "x", "must_fix": []}),
        call(11, 'submit_artifact', {"plan": 123}),
        call(12, 'submit_artifact', {}),
        call(13, 'submit_artifact', {"plan": "x", "extra": 1}),
    ], spec_path=spec_path)
    check('E6 spec 模式下 submit_review 不存在',
          by_id(replies, 10).get('error', {}).get('code') == -32602, str(by_id(replies, 10))[:160])
    check('E7 类型不符回 JSON-RPC error',
          'error' in by_id(replies, 11) and 'plan' in by_id(replies, 11)['error']['message'],
          str(by_id(replies, 11))[:200])
    check('E7 缺必填回 JSON-RPC error',
          'error' in by_id(replies, 12) and '缺少必填字段' in by_id(replies, 12)['error']['message'],
          str(by_id(replies, 12))[:200])
    check('E7 多余字段回 JSON-RPC error',
          'error' in by_id(replies, 13) and '额外字段' in by_id(replies, 13)['error']['message'],
          str(by_id(replies, 13))[:200])
    check('E7 不合规时一个文件都不写', sorted(os.listdir(outdir)) == before_files,
          str(sorted(os.listdir(outdir))))

    code, replies, err = run_server([call(20, 'submit_artifact',
                                          {"plan": "方案正文\n", "notes": {"b": 2, "a": 1}})],
                                    spec_path=spec_path)
    r20 = by_id(replies, 20)
    check('E8 合规提交被接受',
          r20.get('result', {}).get('structuredContent', {}).get('accepted') is True, str(r20)[:200])
    p_plan = os.path.join(outdir, 'plan.md')
    p_notes = os.path.join(outdir, 'notes.json')
    check('E8 text 端口原样落盘',
          os.path.isfile(p_plan) and open(p_plan, 'rb').read() == "方案正文\n".encode('utf-8'))
    if os.path.isfile(p_notes):
        raw = open(p_notes, encoding='utf-8').read()
        check('E8 json 端口写成规范化 JSON',
              raw == json.dumps({"a": 1, "b": 2}, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
              repr(raw[:60]))
    else:
        check('E8 json 端口写成规范化 JSON', False, 'notes.json 没落盘')

    evil_spec = json.loads(json.dumps(spec))
    evil_spec['tools'][0]['writes'] = {"plan": "../evil.md"}
    evil_path = os.path.join(tmp, 'evil.json')
    with open(evil_path, 'w', encoding='utf-8') as fh:
        json.dump(evil_spec, fh, ensure_ascii=False)
    code, replies, err = run_server([call(30, 'submit_artifact', {"plan": "x"})], spec_path=evil_path)
    check('E9 writes 里的越界路径被拒',
          'error' in by_id(replies, 30) and '不安全' in by_id(replies, 30)['error']['message'],
          str(by_id(replies, 30))[:200])
    check('E9 越界时没有写出文件', not os.path.exists(os.path.join(tmp, 'evil.md')))

    code, replies, err = run_server([modern_discover], spec_path=os.path.join(tmp, 'nope.json'))
    check('E10 spec 读不出来时启动失败而不是退回 M1', code == 2 and replies == [], '%s %s' % (code, replies))

    code, replies, err = run_server([call(40, 'submit_artifact', {"plan": "无落盘目录"})],
                                    spec_path=spec_path, out_dir=None)
    wrote_log = os.path.exists(os.path.join(logdir, 'plan.md'))
    check('E11 给了 spec 却没给 OUT_DIR 时不得把产物写进日志目录', not wrote_log,
          'plan.md 出现在 %s' % logdir)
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
