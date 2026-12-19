#!/usr/bin/env python3
"""本机绑定与体检的独立抽查（不采信子代理自己的测试）。"""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from runner.binding import load_binding, resolve_role  # noqa: E402
from runner.preflight import preflight  # noqa: E402

PROFILES = os.path.join(ROOT, 'platform', 'profiles')
problems = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


class FakeFlow:
    def __init__(self, roles):
        self.roles = roles


def write_binding(dirpath, extra_env=None, roles=None):
    lines = ['schema = 1', '', '[defaults]', 'timeout_s = 900', 'max_steps = 60', 'worktree_root = "~/.platform/worktrees"', '']
    for role, harness in (roles or {'writer': 'kimi', 'reviewer': 'kimi'}).items():
        lines += ['[bind.%s]' % role, 'harness = "%s"' % harness, 'provider = "moonshot"', 'model = "kimi-k2"', '']
    lines += ['[env.kimi]', 'KIMI_DATA_DIR = "~/.platform/accounts/kimi"']
    if extra_env:
        lines += extra_env
    path = os.path.join(dirpath, 'platform.toml')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    return path


tmp = tempfile.mkdtemp(prefix='cafe-preflight-')
bpath = write_binding(tmp)
binding = load_binding(bpath)

# 1. 只有 prompt 与 forms：放行
flow_ok = FakeFlow({'writer': ('prompt',), 'reviewer': ('prompt', 'forms')})
rep = preflight(flow_ok, binding, profiles_dir=PROFILES)
check(rep.ok is True, "1: prompt+forms 应放行，实际 blocked=%r" % (rep.blocked,))
check(not rep.blocked, "1: blocked 应为空")
check(not rep.downgrades, "1: downgrades 应为空")

# 2. 需要 readonly：用「补偿档关掉」的临时档案验拦截路径。
#    出厂 kimi 档案现在补偿档 supported=true（M4-T5d 起），所以直接拿出厂档案
#    测的是「补偿档放行」；拦截路径必须用 strict 档案才测得到——规则没放宽。
def strict_profiles():
    import shutil
    d = tempfile.mkdtemp(prefix='cafe-strict-profiles-')
    shutil.copytree(PROFILES, os.path.join(d, 'p'))
    path = os.path.join(d, 'p', 'kimi.json')
    doc = json.load(open(path, encoding='utf-8'))
    doc['readonly_compensation'] = dict(doc.get('readonly_compensation') or {})
    doc['readonly_compensation'].update({'supported': False, 'status': 'unverified'})
    doc['native_readonly'] = False
    doc.setdefault('capability_status', {})['readonly'] = 'unverified'
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    return os.path.join(d, 'p')


STRICT = strict_profiles()
flow_ro = FakeFlow({'writer': ('prompt',), 'reviewer': ('prompt', 'forms', 'readonly')})
raised = None
try:
    preflight(flow_ro, binding, profiles_dir=STRICT)
except PlatformError as exc:
    raised = exc
check(raised is not None, "2: 补偿档不支持时 readonly 必须被拦下")
if raised is not None:
    check(raised.category == ErrorCategory.PRECONDITION_FAILED, "2: 类别应为 precondition_failed，实际 %s" % (raised.category,))

# 3. 显式降级放行并留痕（strict 档案下 allow_unverified 才走降级）
rep3 = preflight(flow_ro, binding, profiles_dir=STRICT, allow_unverified=True)
check(rep3.ok is True, "3: allow_unverified 应放行")
check(any("readonly" in d for d in rep3.downgrades), "3: downgrades 应列出 readonly，实际 %r" % (rep3.downgrades,))

# 3b. 出厂档案下 readonly 走补偿档：放行、记降级、warning 写明不是安全边界
rep3c = preflight(flow_ro, binding, profiles_dir=PROFILES)
check(rep3c.ok is True, "3b: 出厂档案下 readonly 应走补偿档放行")
check(any("readonly" in d for d in rep3c.downgrades), "3b: 补偿档必须记降级")
check(any("不是安全边界" in c.detail for c in rep3c.checks if c.level == 'warning'),
      "3b: 补偿档 warning 必须写明不是安全边界")

# 4. edit 与 plan 一律拦
for need in ('edit', 'plan'):
    flow_x = FakeFlow({'writer': ('prompt', need), 'reviewer': ('prompt', 'forms')})
    hit = None
    try:
        preflight(flow_x, binding, profiles_dir=PROFILES)
    except PlatformError as exc:
        hit = exc
    check(hit is not None, "4: %s 应被拦下" % need)

# 5. 角色没绑定
flow_unbound = FakeFlow({'writer': ('prompt',), 'ghost': ('prompt',)})
hit = None
try:
    preflight(flow_unbound, binding, profiles_dir=PROFILES)
except PlatformError as exc:
    hit = exc
check(hit is not None, "5: 未绑定的角色应被拦下")

# 6. 档案不存在
bpath6 = write_binding(tmp, roles={'writer': 'nosuchharness'})
b6 = load_binding(bpath6)
hit = None
try:
    preflight(FakeFlow({'writer': ('prompt',)}), b6, profiles_dir=PROFILES)
except PlatformError as exc:
    hit = exc
check(hit is not None, "6: 没有档案的 harness 应被拦下")

# 7. min_version 高于本机
fake_profiles = os.path.join(tmp, 'profiles')
os.makedirs(fake_profiles, exist_ok=True)
with open(os.path.join(PROFILES, 'kimi.json'), encoding='utf-8') as fh:
    prof = json.load(fh)
prof['min_version'] = '99.0.0'
with open(os.path.join(fake_profiles, 'kimi.json'), 'w', encoding='utf-8') as fh:
    json.dump(prof, fh, ensure_ascii=False)
hit = None
try:
    preflight(flow_ok, binding, profiles_dir=fake_profiles)
except PlatformError as exc:
    hit = exc
check(hit is not None, "7: min_version 高于本机应被拦下")

# 8. 绑定里出现疑似密钥值要拒绝
bpath8 = write_binding(tmp, extra_env=['KIMI_API_KEY = "sk-abcdef1234567890"'])
hit = None
try:
    load_binding(bpath8)
except PlatformError as exc:
    hit = exc
check(hit is not None, "8: 绑定里写疑似密钥值应被拒绝")

# 9. 档案内容与契约一致（关键字段）
with open(os.path.join(PROFILES, 'kimi.json'), encoding='utf-8') as fh:
    real = json.load(fh)
expected_caps = {"prompt": "contract_tested", "forms": "contract_tested", "usage": "contract_tested",
                  "readonly": "unverified", "edit": "unverified", "plan": "unverified", "resume": "unverified"}
check(real.get("capability_status") == expected_caps, "9: capability_status 与契约不一致：%r" % (real.get("capability_status"),))
check(real.get("native_readonly") is False, "9: native_readonly 应为 false")
check(real.get("probe_status") == "contract_tested", "9: probe_status 应为 contract_tested")
check(real.get("command") == ["kimi", "acp"], "9: command 应为 kimi acp")

# 10. 没有 platform/__init__.py
check(not os.path.exists(os.path.join(ROOT, "platform", "__init__.py")), "10: 不该存在 platform/__init__.py")

print("检查项：1 放行 / 2 readonly 拦 / 3 降级留痕 / 4 edit 与 plan 拦 / 5 未绑定拦 / 6 缺档案拦 / 7 版本拦 / 8 拒绝密钥值 / 9 档案与契约一致 / 10 无 platform 包")
if problems:
    print("SPOTCHECK FAIL")
    for p in problems:
        print(" - " + p)
    sys.exit(1)
print("SPOTCHECK OK")
