// Provider 与四道闸：按 harness 分组展示档案、四道闸状态、模型探测、本机发现与用量归属。
import { html, acts, listen } from '../core/dom.js';
import { get, post } from '../core/api.js';
import { icon } from '../core/icons.js';
import { state } from '../core/state.js';
import { navigate } from '../core/router.js';
import { registerCommands } from '../core/palette.js';
import { bindKey } from '../core/keys.js';
import { toast, openModal } from '../core/ui.js';
import {
  emptyState, errorBox, loadingBox, callout, kv, copyable, bindCopy, sectionHead, statTile, meter,
} from '../core/parts.js';
import { badge, stateBadge, fmtRelative, fmtNumber, diffHtml } from '../core/format.js';

const GATES = [
  ['tool_calls', '工具调用'],
  ['streaming', '流式'],
  ['context_params', '上下文参数'],
  ['min_e2e', '最小端到端'],
];
const GATE_LABELS = Object.fromEntries(GATES);
const CONFIG_STATUS = {
  simulated: '内置演练', configured: '已配置', login_only: '仅账号登录',
  installed_unconfigured: '已安装未配置', not_installed: '未安装',
};

const model = {
  boot: null,
  providers: [],
  profiles: [],
  usage: [],
  usageError: null,
  loading: true,
  error: null,
  filterFailed: false,
  filterInstalled: false,
  harnesses: [],
  detect: { harness: '', provider: '', base_url: '', api_key_env: '', save: false, running: false, result: null, error: null },
  discover: { running: false, result: null, error: null },
};

let host = null;
let alive = () => true;

// ---------------------------------------------------------------- 工具
function harnessInfo(name) {
  const list = model.harnesses || [];
  return list.find((h) => h.name === name) || { name, installed: false, simulated: false, path: '' };
}

function harnessOptions() {
  const seen = new Map();
  for (const p of model.profiles || []) {
    if (p.name && !seen.has(p.name)) seen.set(p.name, { name: p.name, simulated: !!p.simulated, installed: harnessInfo(p.name).installed });
  }
  for (const h of model.harnesses || []) {
    if (h.name && !seen.has(h.name)) seen.set(h.name, { name: h.name, simulated: !!h.simulated, installed: !!h.installed });
  }
  for (const p of model.providers || []) {
    if (p.harness && !seen.has(p.harness)) seen.set(p.harness, { name: p.harness, simulated: harnessInfo(p.harness).simulated, installed: harnessInfo(p.harness).installed });
  }
  return [...seen.values()];
}

function applyHarnessProfileDefaults(harness) {
  const d = model.detect;
  const p = (model.providers || []).find((x) => x.harness === harness);
  d.provider = p ? p.provider || '' : '';
  d.base_url = p ? p.base_url || '' : '';
  d.api_key_env = p ? p.api_key_env || '' : '';
}

function syncDetectDefaults() {
  const d = model.detect;
  const opts = harnessOptions();
  if (!d.harness || !opts.some((o) => o.name === d.harness)) {
    d.harness = opts[0] ? opts[0].name : '';
    if (d.harness) applyHarnessProfileDefaults(d.harness);
  }
}

function idLine(t) {
  return (t.harness || '—') + ' / ' + (t.provider || '—') + ' / ' + (t.model || '—');
}

async function load() {
  try {
    const [pd, us] = await Promise.all([
      get('/api/providers'),
      get('/api/providers/usage').catch((err) => ({ usage: [], __err: err })),
    ]);
    if (!alive()) return;
    model.providers = pd.providers || [];
    model.profiles = pd.harness_profiles || [];
    model.usage = us.usage || [];
    model.usageError = us.__err || null;
    model.loading = false;
    model.error = null;
    model.boot = state.boot || model.boot;
    model.harnesses = (state.detect && state.detect.harnesses) || (model.boot && model.boot.harnesses) || [];
    syncDetectDefaults();
  } catch (err) {
    if (!alive()) return;
    model.loading = false;
    if (!model.providers.length) model.error = err;
    else toast('刷新失败：' + err.message, 'bad');
  }
}

async function refresh() {
  await load();
  if (!alive()) return;
  render();
}

function focusDetect() {
  const input = host ? host.querySelector('#provDetectBaseUrl') : null;
  if (!input) return;
  input.scrollIntoView({ behavior: 'smooth', block: 'center' });
  input.focus();
}

// ---------------------------------------------------------------- 动作
async function runDetect() {
  const d = model.detect;
  if (d.running) return;
  if (!d.harness) { toast('请先选择 harness', 'warn'); return; }
  const baseUrl = (d.base_url || '').trim();
  if (!baseUrl) { toast('请填写供应商 Base URL', 'warn'); focusDetect(); return; }
  const keyInput = host ? host.querySelector('#provDetectKey') : null;
  const tempKey = keyInput ? keyInput.value.trim() : '';
  d.running = true;
  d.error = null;
  d.result = null;
  render();
  try {
    const body = {
      harness: d.harness,
      provider: (d.provider || '').trim() || 'custom',
      base_url: baseUrl,
      api_key_env: (d.api_key_env || '').trim(),
      save_profile: !!d.save,
    };
    if (tempKey) body.api_key = tempKey;
    const res = await post('/api/providers/detect-models', body, { timeout: 60000 });
    if (!alive()) return;
    d.running = false;
    d.result = res;
    render();
    toast('检测到 ' + (res.count || 0) + ' 个模型' + (res.saved_profile ? '，已写入 Provider 档案' : ''), 'ok');
    if (res.saved_profile) refresh();
  } catch (err) {
    if (!alive()) return;
    d.running = false;
    d.error = err;
    render();
    toast('模型探测失败：' + err.message, 'bad');
  } finally {
    if (d.running) {
      d.running = false;
      if (alive()) render();
    }
  }
}

async function runDiscover() {
  const dr = model.discover;
  if (dr.running) return;
  dr.running = true;
  dr.error = null;
  render();
  try {
    const res = await post('/api/harnesses/discover', { fetch_models: true }, { timeout: 180000 });
    if (!alive()) return;
    dr.running = false;
    dr.result = res;
    if (Array.isArray(res.harnesses) && res.harnesses.length) {
      model.harnesses = res.harnesses.map((h) => ({ name: h.name, installed: !!h.installed, simulated: !!h.simulated, path: h.path || '' }));
    }
    render();
    const s = res.summary || {};
    toast('发现完成：' + (s.installed === undefined ? '—' : s.installed) + '/' + (s.total === undefined ? '—' : s.total) + ' 个 harness 已安装，探测 provider ' + (s.probed_providers || 0) + ' 个（成功 ' + (s.probe_ok || 0) + '）', 'ok');
  } catch (err) {
    if (!alive()) return;
    dr.running = false;
    dr.error = err;
    render();
    toast('本机 harness 发现失败：' + err.message, 'bad');
  } finally {
    if (dr.running) {
      dr.running = false;
      if (alive()) render();
    }
  }
}

// ---------------------------------------------------------------- 切换 Provider 弹窗
function openSwitchModal(harness, providerId) {
  const target = (model.providers || []).find((x) => x.harness === harness && x.provider === providerId);
  const bindings = (model.boot && model.boot.bindings) || (state.boot && state.boot.bindings) || [];
  const switches = [];
  for (const b of bindings) {
    const roles = Object.keys(b.roles || {}).filter((r) => b.roles[r] && b.roles[r].harness === harness);
    if (roles.length) switches.push({ id: b.id, roles });
  }
  const ctx = {
    bindingId: switches[0] ? switches[0].id : '',
    role: switches[0] ? switches[0].roles[0] : '',
    reason: '切换 Provider 到 ' + providerId,
    plan: null,
    error: null,
    proposal: null,
    busy: false,
  };

  function roleOptions() {
    const sw = switches.find((s) => s.id === ctx.bindingId);
    return sw ? sw.roles : [];
  }

  function planHtml() {
    const plan = ctx.plan && ctx.plan.plan;
    if (!plan) return '';
    return html`
      <div class="prov-plan">
        <div class="prov-plan-head">
          <span class="chip">${plan.role}</span>
          <span class="badge mono">${idLine(plan.from || {})}</span>
          ${icon('arrow-right', 13)}
          <span class="badge ok mono">${idLine(plan.to || {})}</span>
          ${plan.blocked ? stateBadge('unverified') : stateBadge('verified')}
        </div>
        ${plan.blocked ? callout({
          toneName: 'warn', title: '目标未过四道闸，禁止切换',
          text: '目标缺闸：' + ((plan.gate_missing || []).map((g) => GATE_LABELS[g] || g).join('、') || '未知') + '。先在 Provider 档案里补齐四道闸证据，或改选其他 provider。',
        }) : ''}
        ${plan.diff ? diffHtml(plan.diff) : html`<div class="hint mt-2">当前绑定与目标一致，没有差异。</div>`}
        <div class="hint mt-2">留痕原因：${plan.reason || ctx.reason}；当前 revision <span class="mono">${plan.current_sha256 || '—'}</span></div>
      </div>`;
  }

  function proposalHtml() {
    const out = ctx.proposal || {};
    const p = out.proposal || {};
    const cmd = p.command || {};
    const appr = p.approval || {};
    return html`
      <div class="flex-col gap-3">
        ${callout({ toneName: 'ok', title: '已生成待审批命令', text: '这一步还没有生效：到审批收件箱核对 action_hash 与 revision，由人类批准并执行后才会改写绑定文件。' })}
        ${kv([
          ['本机绑定', ctx.bindingId || '—'],
          ['命令类型', cmd.type ? badge(cmd.type, 'mono') : '—'],
          ['命令 ID', cmd.command_id ? copyable(cmd.command_id) : '—'],
          ['审批 ID', appr.approval_id ? copyable(appr.approval_id) : '—'],
          ['审批状态', appr.state ? stateBadge(appr.state) : '—'],
          ['action_hash', appr.action_hash ? copyable(appr.action_hash) : '—'],
          ['绑定 revision', appr.expected_revision ? copyable(appr.expected_revision) : '—'],
        ])}
      </div>`;
  }

  function bodyHtml() {
    if (ctx.proposal) return proposalHtml();
    const roles = roleOptions();
    return html`
      <div class="flex-col gap-3">
        ${callout({ toneName: 'info', title: '切换走「提议 → 人类审批」', text: '不会直接生效：先看绑定差异，再提交一条 binding.apply_update 待审批命令，由人类在审批收件箱批准。' })}
        <div class="prov-plan-head">
          <span class="badge mono">${harness}</span>
          ${icon('arrow-right', 13)}
          <span class="badge mono">${providerId}</span>
          ${target && target.passed ? stateBadge('verified') : stateBadge('unverified')}
          ${target && target.label ? html`<span class="hint">${target.label}</span>` : ''}
        </div>
        ${switches.length && roles.length ? html`
          <div class="form-grid">
            <label class="field"><span class="label">本机绑定</span>
              <select class="select" data-sw="binding">${switches.map((s) => html`<option value="${s.id}" ${s.id === ctx.bindingId ? 'selected' : ''}>${s.id}</option>`)}</select>
            </label>
            <label class="field"><span class="label">角色（绑定到 ${harness}）</span>
              <select class="select" data-sw="role">${roles.map((r) => html`<option value="${r}" ${r === ctx.role ? 'selected' : ''}>${r}</option>`)}</select>
            </label>
            <label class="field span-2"><span class="label">切换原因（审计留痕）</span>
              <input class="input" data-sw="reason" value="${ctx.reason}" placeholder="例如：额度或可用性变化" maxlength="200" autocomplete="off">
            </label>
          </div>` : callout({
            toneName: 'warn', title: '没有可改绑的角色',
            text: '本机绑定里没有绑定到 harness「' + harness + '」的角色，无法把角色切到 ' + providerId + '。可以先到「工作流」页配置角色绑定。',
          })}
        ${ctx.error ? errorBox(ctx.error, { title: '生成改绑提议失败' }) : ''}
        ${ctx.busy ? loadingBox('正在计算…') : ''}
        ${planHtml()}
      </div>`;
  }

  function actionsFor() {
    if (ctx.proposal) {
      return [
        { id: 'later', label: '留在本页', kind: 'ghost' },
        { id: 'approvals', label: '去审批收件箱', kind: 'primary', icon: 'shield-check', onClick: () => { navigate('/approvals'); } },
      ];
    }
    if (ctx.plan) {
      const blocked = !!(ctx.plan.plan && ctx.plan.plan.blocked);
      return [
        { id: 'close', label: '关闭', kind: 'ghost' },
        { id: 'apply', label: '提交审批', kind: 'primary', icon: 'shield-check', disabled: blocked, title: blocked ? '目标未过四道闸，禁止切换' : '', onClick: async (api) => { await doApply(api); return false; } },
      ];
    }
    return [
      { id: 'cancel', label: '取消', kind: 'ghost' },
      { id: 'plan', label: '生成改绑提议', kind: 'primary', icon: 'git-branch', disabled: !switches.length || !ctx.role, onClick: async (api) => { await doPlan(api); return false; } },
    ];
  }

  async function doPlan(api) {
    if (!ctx.bindingId || !ctx.role) { toast('请选择本机绑定与角色', 'warn'); return; }
    ctx.busy = true;
    ctx.error = null;
    ctx.plan = null;
    api.setBody(bodyHtml());
    api.setBusy(true, 'plan');
    try {
      const out = await post('/api/providers/switch', {
        binding_id: ctx.bindingId,
        role: ctx.role,
        to_provider: providerId,
        reason: (ctx.reason || '').trim() || 'Workbench 切换 Provider',
      });
      ctx.busy = false;
      ctx.plan = out;
      if (modal.el.isConnected) {
        api.setBody(bodyHtml());
        api.setActions(actionsFor());
        const blocked = out.plan && out.plan.blocked;
        toast(blocked ? '目标未过四道闸，已拦截' : '改绑提议已生成', blocked ? 'warn' : 'ok');
      }
    } catch (err) {
      ctx.busy = false;
      ctx.error = err;
      if (modal.el.isConnected) api.setBody(bodyHtml());
      toast(err.message, 'bad', { title: '生成改绑提议失败' });
    }
  }

  async function doApply(api) {
    const plan = ctx.plan && ctx.plan.plan;
    if (!plan || plan.blocked || !plan.new_text) return;
    ctx.busy = true;
    api.setBusy(true, 'apply');
    try {
      const out = await post('/api/bindings/' + encodeURIComponent(ctx.bindingId) + '/apply', {
        new_text: plan.new_text, reason: plan.reason || ctx.reason || 'Workbench 切换 Provider',
      });
      ctx.busy = false;
      ctx.proposal = out;
      if (modal.el.isConnected) {
        api.setBody(bodyHtml());
        api.setActions(actionsFor());
        toast('已提交审批：等待人类批准后才会写盘', 'ok');
      }
    } catch (err) {
      ctx.busy = false;
      ctx.error = err;
      if (modal.el.isConnected) api.setBody(bodyHtml());
      toast(err.message, 'bad', { title: '提交审批失败' });
    }
  }

  const modal = openModal({
    kicker: '切换 Provider',
    title: '改绑到 ' + providerId,
    subtitle: '提议 → 人类审批；批准前不写盘',
    size: 'lg',
    body: bodyHtml(),
    actions: actionsFor(),
    onMount: (api) => {
      bindCopy(api.body);
      listen(api.body, 'change', '[data-sw="binding"]', (el) => {
        ctx.bindingId = el.value;
        ctx.role = roleOptions()[0] || '';
        ctx.plan = null;
        ctx.error = null;
        ctx.proposal = null;
        api.setBody(bodyHtml());
        api.setActions(actionsFor());
      });
      listen(api.body, 'change', '[data-sw="role"]', (el) => {
        ctx.role = el.value;
        ctx.plan = null;
        ctx.error = null;
        ctx.proposal = null;
        api.setBody(bodyHtml());
        api.setActions(actionsFor());
      });
      listen(api.body, 'input', '[data-sw="reason"]', (el) => { ctx.reason = el.value; });
    },
  });
}

// ---------------------------------------------------------------- 渲染
function render() {
  if (!host) return;
  if (model.loading) { host.innerHTML = String(loadingBox('正在加载 Provider 档案与用量…')); return; }
  if (model.error) { host.innerHTML = String(errorBox(model.error, { title: '加载失败', retry: true })); return; }
  const all = model.providers || [];
  const unpassed = all.filter((p) => !p.passed).length;
  const visible = all.filter((p) => {
    if (model.filterFailed && p.passed) return false;
    if (model.filterInstalled && !harnessInfo(p.harness).installed) return false;
    return true;
  });
  const groups = [];
  const byName = new Map();
  for (const p of visible) {
    let g = byName.get(p.harness);
    if (!g) {
      g = { name: p.harness, info: harnessInfo(p.harness), items: [] };
      byName.set(p.harness, g);
      groups.push(g);
    }
    g.items.push(p);
  }
  const installedCount = (model.harnesses || []).filter((h) => h.installed).length;

  host.innerHTML = String(html`
    <div class="prov-page">
      ${callout({
        toneName: 'info', ico: 'plug', title: '四道闸：全过才算「已验证」',
        text: '工具调用 / 流式 / 上下文参数 / 最小端到端四道闸全部取证通过才标「已验证」；缺一项就标「未验证」，不静默放行。api_key_env 只显示环境变量名，页面从不读取或显示密钥值。',
      })}
      <div class="prov-stats mt-4">
        ${statTile({ label: 'Provider 档案', value: all.length, sub: groups.length + ' 个 harness 可见', ico: 'plug' })}
        ${statTile({ label: '已验证', value: all.length - unpassed, toneName: 'ok', sub: '四道闸全过', ico: 'shield-check' })}
        ${statTile({ label: '未验证', value: unpassed, toneName: unpassed ? 'warn' : '', sub: '缺一项就标未验证', ico: 'alert' })}
        ${statTile({ label: '已安装 harness', value: installedCount, sub: '共 ' + (model.harnesses || []).length + ' 个 harness', ico: 'terminal' })}
      </div>
      <div class="toolbar mt-4">
        <div class="chip-row">
          <button type="button" class="chip chip-btn${model.filterFailed ? ' active' : ''}" data-act="toggle-failed" aria-pressed="${model.filterFailed ? 'true' : 'false'}">${icon('alert', 12)}只看未通过四道闸的 <b>${unpassed}</b></button>
          <button type="button" class="chip chip-btn${model.filterInstalled ? ' active' : ''}" data-act="toggle-installed" aria-pressed="${model.filterInstalled ? 'true' : 'false'}">${icon('terminal', 12)}只看已安装 harness 的</button>
          ${(model.filterFailed || model.filterInstalled) ? html`<button type="button" class="btn btn-xs btn-ghost" data-act="clear-filters">${icon('x', 12)}清除筛选</button>` : ''}
        </div>
        <span class="spacer"></span>
        <span class="hint">筛选后 ${visible.length} / ${all.length} 个档案</span>
        <button type="button" class="btn btn-sm" data-act="refresh">${icon('refresh', 13)}刷新</button>
      </div>
      <section class="section mt-4">
        ${sectionHead('Provider 档案与四道闸', html`<span class="hint">按 harness 分组</span>`)}
        ${groups.length ? html`
          <div class="prov-groups">${groups.map((g) => groupHtml(g))}</div>` : emptyState({
            ico: 'plug',
            title: all.length ? '筛选后没有符合条件的 Provider' : '还没有 Provider 档案',
            sub: all.length ? '放松筛选条件，或到下方探测模型并保存档案。' : '在下方「探测供应商可用模型」里填 Base URL 并勾选保存档案，或先「发现本机 harness」读取原厂配置。',
            actions: all.length
              ? html`<button type="button" class="btn btn-sm" data-act="clear-filters">${icon('x', 13)}清除筛选</button>`
              : html`<button type="button" class="btn btn-sm btn-primary" data-act="focus-detect">${icon('search', 13)}去探测模型</button><button type="button" class="btn btn-sm" data-act="discover">${icon('terminal', 13)}发现本机 harness</button>`,
          })}
      </section>
      <div class="split cols-2 mt-6 prov-ops">
        ${detectCard()}
        ${discoverCard()}
      </div>
      ${usageSection()}
    </div>`);
}

function groupHtml(g) {
  const info = g.info || {};
  return html`
    <div class="prov-group">
      <div class="prov-group-head">
        <span class="prov-group-title">
          ${icon('terminal', 15)}<span class="mono">${g.name}</span>
          ${info.simulated ? badge('内置演练', 'warn') : info.installed ? stateBadge('installed') : badge('未安装', '')}
        </span>
        <span class="hint">${g.items.length} 个 provider</span>
      </div>
      <div class="prov-grid">${g.items.map((p) => providerCard(p))}</div>
    </div>`;
}

function providerCard(p) {
  const missing = p.missing_gates || [];
  const passedCount = GATES.length - GATES.filter(([key]) => missing.indexOf(key) >= 0).length;
  const models = Array.isArray(p.models) ? p.models : [];
  return html`
    <article class="card prov-card${p.passed ? '' : ' is-unverified'}">
      <header class="card-head">
        <div class="card-head-main">
          <div class="card-title">
            <span class="truncate">${p.label || p.provider}</span>
            <span class="badge mono">${p.provider}</span>
          </div>
          <div class="card-sub prov-card-tags">
            <span class="badge mono">${p.harness}</span>
            ${p.channel ? html`<span class="badge">通道 ${p.channel}</span>` : ''}
            ${p.verified_by ? html`<span class="hint">取证 ${p.verified_by}</span>` : ''}
          </div>
        </div>
        ${p.passed ? stateBadge('verified') : stateBadge('unverified')}
      </header>
      <div class="card-body flex-col gap-3">
        <div class="prov-gates" role="list" aria-label="四道闸">
          ${GATES.map(([key, label]) => {
            const ok = missing.indexOf(key) < 0;
            return html`
              <div class="prov-gate ${ok ? 'is-ok' : 'is-miss'}" role="listitem" title="${label}：${ok ? '已过闸' : '未验证'}">
                <span class="prov-gate-label">${icon(ok ? 'check' : 'alert', 12)}<span>${label}</span></span>
                ${ok ? stateBadge('passed') : stateBadge('unverified')}
              </div>`;
          })}
        </div>
        <div class="prov-gate-note">
          ${meter(passedCount, GATES.length, p.passed ? 'ok' : 'warn')}
          <span>${passedCount} / ${GATES.length} 已取证；缺一项就标未验证，不静默放行</span>
        </div>
        ${kv([
          ['Base URL', p.base_url ? copyable(p.base_url) : html`<span class="faint">未配置</span>`],
          ['API Key 环境变量', p.api_key_env ? html`<span class="copyable"><span class="mono">${p.api_key_env}</span><button type="button" data-copy="${p.api_key_env}" title="复制变量名" aria-label="复制变量名">${icon('copy', 12)}</button></span><span class="hint"> 仅变量名，不显示值</span>` : html`<span class="faint">未引用密钥</span>`],
          ['当前模型', p.model ? html`<span class="mono">${p.model}</span>` : '—'],
          ['模型清单', models.length ? html`<span class="chip-row">${models.slice(0, 8).map((m) => html`<span class="chip mono prov-model-chip" title="${m}">${m}</span>`)}${models.length > 8 ? html`<span class="hint">+${models.length - 8}</span>` : ''}</span>` : html`<span class="faint">未登记</span>`],
          ['四道闸取证', p.verified_at ? html`<span title="${p.verified_at}">${fmtRelative(p.verified_at)}</span>` : html`<span class="faint">未记录</span>`],
          p.notes ? ['备注', p.notes] : null,
        ])}
      </div>
      <footer class="card-foot">
        <button type="button" class="btn btn-sm" data-act="use-detect" data-harness="${p.harness}" data-provider="${p.provider}">${icon('search', 13)}用它探测模型</button>
        <span class="spacer"></span>
        <button type="button" class="btn btn-sm btn-primary" data-act="open-switch" data-harness="${p.harness}" data-provider="${p.provider}">${icon('shuffle', 13)}切换 Provider…</button>
      </footer>
    </article>`;
}

function detectCard() {
  const d = model.detect;
  const opts = harnessOptions();
  const res = d.result;
  return html`
    <section class="card prov-detect" id="provDetectCard">
      <header class="card-head">
        <div class="card-head-main">
          <div class="card-kicker">Model discovery</div>
          <div class="card-title">${icon('search', 15)}探测供应商可用模型</div>
          <div class="card-sub">兼容 OpenAI <code>/v1/models</code>；密钥只读环境变量或临时用于本次请求，不落盘、不写日志、不回显。</div>
        </div>
      </header>
      <div class="card-body flex-col gap-3">
        <div class="form-grid">
          <label class="field">
            <span class="label">Harness</span>
            <select class="select" id="provDetectHarness">
              ${opts.length ? opts.map((h) => html`<option value="${h.name}" ${h.name === d.harness ? 'selected' : ''}>${h.name}${h.simulated ? '（内置演练）' : h.installed === false ? '（未安装）' : ''}</option>`) : html`<option value="">没有 harness 档案</option>`}
            </select>
          </label>
          <label class="field">
            <span class="label">Provider ID</span>
            <input class="input mono" id="provDetectProvider" value="${d.provider}" placeholder="例如 moonshot / deepseek / relay" spellcheck="false" autocomplete="off">
          </label>
          <label class="field span-2">
            <span class="label">供应商 Base URL</span>
            <input class="input mono" id="provDetectBaseUrl" value="${d.base_url}" placeholder="https://api.moonshot.cn/v1 或 http://127.0.0.1:11434/v1" spellcheck="false" autocomplete="off">
          </label>
          <label class="field">
            <span class="label">API Key 环境变量名</span>
            <input class="input mono" id="provDetectKeyEnv" value="${d.api_key_env}" placeholder="MOONSHOT_API_KEY" spellcheck="false" autocomplete="off">
          </label>
          <label class="field">
            <span class="label">临时 API Key（可选，不保存）</span>
            <input class="input mono" id="provDetectKey" type="password" value="" placeholder="留空则读环境变量或匿名请求" autocomplete="new-password" spellcheck="false">
          </label>
        </div>
        <div class="toolbar">
          <label class="check"><input type="checkbox" id="provDetectSave" ${d.save ? 'checked' : ''}><span>保存到 Provider 档案（只写 URL / 模型清单 / 环境变量名）</span></label>
          <span class="spacer"></span>
          <button type="button" class="btn btn-primary" data-act="detect" ${d.running ? 'disabled' : ''}>
            ${d.running ? html`<span class="spinner"></span>正在探测…` : html`${icon('search', 14)}探测模型`}
          </button>
        </div>
        ${d.error ? html`<div>${errorBox(d.error, { title: '模型探测失败' })}${attemptsHtml(d.error)}</div>` : ''}
        ${res ? detectResultHtml(res) : ''}
      </div>
    </section>`;
}

function attemptsHtml(err) {
  const attempts = err && err.details ? err.details.attempts : null;
  if (!Array.isArray(attempts) || !attempts.length) return '';
  return html`
    <div class="prov-attempts mt-2">
      <div class="hint">探测尝试：</div>
      ${attempts.map((a) => html`<div class="mono prov-attempt">${a.url || '—'} → HTTP ${a.status === undefined || a.status === null ? '—' : a.status}${a.error ? ' · ' + a.error : ' · OK'}</div>`)}
    </div>`;
}

function detectResultHtml(res) {
  const models = res.models || [];
  const attempts = res.attempts || [];
  const failed = attempts.filter((a) => a.error);
  return html`
    <div class="prov-result">
      ${callout({
        toneName: 'ok', title: '探测到 ' + (res.count === undefined ? models.length : res.count) + ' 个模型',
        text: html`端点 <span class="mono">${res.endpoint_used || res.base_url || '—'}</span> · ${res.auth_used ? '已带鉴权' : '匿名请求'}${res.api_key_env ? '（环境变量 ' + res.api_key_env + '）' : ''}${res.saved_profile ? ' · 已保存到 Provider 档案' : ''}`,
      })}
      ${models.length ? html`<div class="chip-row mt-3">${models.slice(0, 60).map((m) => html`<span class="chip mono prov-model-chip" title="${m}">${m}</span>`)}${models.length > 60 ? html`<span class="hint">还有 ${models.length - 60} 个未列出</span>` : ''}</div>` : ''}
      ${res.saved_profile ? html`
        <div class="toolbar mt-3">
          <span class="hint">档案已写入：<span class="mono">${res.saved_profile.path || (res.harness + '/' + res.provider)}</span>（四道闸仍需补齐）</span>
          <span class="spacer"></span>
          <button type="button" class="btn btn-sm" data-act="refresh">${icon('refresh', 13)}刷新档案列表</button>
        </div>` : html`<div class="hint mt-2">未保存档案：勾选「保存到 Provider 档案」可把 URL 与模型清单写入档案（仍需补齐四道闸）。</div>`}
      ${failed.length ? html`
        <details class="mt-2">
          <summary class="hint">探测尝试记录（${failed.length} 次失败 / 共 ${attempts.length} 次）</summary>
          <div class="code mt-2">${attempts.map((a) => html`<div>${a.url || '—'} → HTTP ${a.status === undefined || a.status === null ? '—' : a.status}${a.error ? ' · ' + a.error : ' · OK'}${a.count !== undefined ? ' · ' + a.count + ' 个模型' : ''}</div>`)}</div>
        </details>` : ''}
    </div>`;
}

function discoverCard() {
  const dr = model.discover;
  const res = dr.result;
  return html`
    <section class="card prov-discover">
      <header class="card-head">
        <div class="card-head-main">
          <div class="card-kicker">Local harness first</div>
          <div class="card-title">${icon('terminal', 15)}发现本机 harness</div>
          <div class="card-sub">先检测本机装了什么 CLI、有没有原厂配置，再尝试拉取各 provider 的模型清单；密钥只在内存里用于探测，不写入档案或日志。</div>
        </div>
        <button type="button" class="btn btn-primary btn-sm" data-act="discover" ${dr.running ? 'disabled' : ''}>
          ${dr.running ? html`<span class="spinner"></span>正在发现…` : html`${icon('refresh', 13)}发现本机 harness`}
        </button>
      </header>
      <div class="card-body">
        ${dr.error ? errorBox(dr.error, { title: '发现本机 harness 失败' }) : ''}
        ${dr.running ? loadingBox('正在检测本机 harness 并尝试获取模型…') : ''}
        ${res ? discoverResultHtml(res) : html`<div class="hint">还没有执行发现：点右上角按钮会请求 <code>POST /api/harnesses/discover</code>（fetch_models=true），不会自动写入 Provider 档案。</div>`}
      </div>
    </section>`;
}

function discoverResultHtml(res) {
  const s = res.summary || {};
  const hs = res.harnesses || [];
  return html`
    <div class="prov-summary">
      ${statTile({ label: '本机 harness', value: s.total === undefined ? hs.length : s.total, sub: '已安装 ' + (s.installed || 0) + ' · 已配置 ' + (s.configured || 0), ico: 'terminal' })}
      ${statTile({ label: '探测 provider', value: s.probed_providers || 0, sub: '成功 ' + (s.probe_ok || 0) + ' 个', toneName: (s.probe_ok || 0) > 0 ? 'ok' : '', ico: 'plug' })}
    </div>
    ${hs.length ? html`
      <div class="list prov-local-list mt-3">
        ${hs.map((h) => html`
          <div class="list-item prov-local-item">
            <div class="list-item-main">
              <div class="prov-local-title">
                <span class="mono strong">${h.name}</span>
                ${h.simulated ? badge('内置演练', 'warn') : h.installed ? stateBadge('installed') : badge('未安装', '')}
                ${h.configured ? badge('已配置', 'info') : badge('未配置', '')}
                ${h.config_status ? html`<span class="chip">${CONFIG_STATUS[h.config_status] || h.config_status}</span>` : ''}
                ${h.vendor_family ? html`<span class="chip">家族 ${h.vendor_family}</span>` : ''}
                ${h.login_only ? badge('仅登录', 'warn') : ''}
              </div>
              <div class="list-sub" title="${h.path || ''}">${h.path || '—'}${h.default_model ? ' · 默认模型 ' + h.default_model : ''}${h.preferred_provider ? ' · 首选 ' + h.preferred_provider : ''}${(h.models || []).length ? ' · ' + h.models.length + ' 个模型' : ''}</div>
              ${(h.providers || []).length ? html`
                <div class="chip-row mt-2">
                  ${(h.providers || []).slice(0, 6).map((p) => html`<span class="chip mono" title="${p.label || p.id}${p.base_url ? ' · ' + p.base_url : ''}">${p.id}${p.api_key_env ? ' · ' + p.api_key_env : ''}${p.enabled === false ? '（停用）' : ''}</span>`)}
                  ${(h.providers || []).length > 6 ? html`<span class="hint">+${h.providers.length - 6}</span>` : ''}
                </div>` : ''}
            </div>
          </div>`)}
      </div>` : emptyState({ ico: 'terminal', title: '没有发现任何 harness 档案', sub: '检查工作区 profiles 目录里有没有 harness 档案。', small: true })}
    <div class="hint mt-2">探测于 ${fmtRelative(res.generated_at)}；结果只用于展示，不会自动写入 Provider 档案。</div>`;
}

function usageSection() {
  const rows = model.usage || [];
  return html`
    <section class="section mt-6" id="provUsage">
      ${sectionHead('用量归属（按 harness / provider / model）', html`<span class="hint">来自事件里的 Attempt；用量只认厂商返回值，拿不到写 unknown，不估算</span>`)}
      ${model.usageError ? errorBox(model.usageError, { title: '用量统计加载失败', retry: true }) : rows.length ? html`
        <div class="table-wrap">
          <table class="table">
            <thead><tr><th>harness</th><th>provider</th><th>model</th><th class="num">attempts</th><th class="num">成功</th><th class="num">失败</th><th>用量</th><th>备注</th></tr></thead>
            <tbody>
              ${rows.map((u) => {
                const ident = u.identity || {};
                const usage = u.usage;
                const unknown = !usage || usage === 'unknown' || typeof usage !== 'object';
                return html`
                  <tr>
                    <td class="mono">${ident.harness || '—'}</td>
                    <td class="mono">${ident.provider || '—'}</td>
                    <td class="mono cell-main">${ident.model || '—'}</td>
                    <td class="num">${fmtNumber(u.attempts)}</td>
                    <td class="num">${fmtNumber(u.succeeded)}</td>
                    <td class="num">${fmtNumber(u.failed)}</td>
                    <td>${unknown ? html`<span class="faint mono">${usage === 'unknown' ? 'unknown' : '—'}</span>` : html`<span class="chip-row">${usage.total_tokens !== undefined ? html`<span class="chip">总 ${fmtNumber(usage.total_tokens)}</span>` : ''}${usage.input_tokens !== undefined ? html`<span class="chip">入 ${fmtNumber(usage.input_tokens)}</span>` : ''}${usage.output_tokens !== undefined ? html`<span class="chip">出 ${fmtNumber(usage.output_tokens)}</span>` : ''}</span>`}</td>
                    <td>${u.usage_partial ? badge('部分缺失', 'warn') : ''}${u.model_declared_mismatch ? html`<span class="badge warn" title="声明模型与实际生效模型不一致">口径不一致 ${u.model_declared_mismatch}</span>` : ''}${!u.usage_partial && !u.model_declared_mismatch ? html`<span class="faint">—</span>` : ''}</td>
                  </tr>`;
              })}
            </tbody>
          </table>
        </div>` : emptyState({
          ico: 'activity',
          title: '还没有用量事件',
          sub: '跑过一次运行后，Attempt 里的厂商用量会按 (harness, provider, model) 归到这里；拿不到就写 unknown，不估算。',
          small: true,
          actions: html`<button type="button" class="btn btn-sm" data-act="goto-runs">${icon('play', 13)}去运行控制台</button>`,
        })}
    </section>`;
}

// ---------------------------------------------------------------- 事件
const handlers = {
  refresh: () => { refresh(); },
  retry: () => { refresh(); },
  'toggle-failed': () => { model.filterFailed = !model.filterFailed; render(); },
  'toggle-installed': () => { model.filterInstalled = !model.filterInstalled; render(); },
  'clear-filters': () => { model.filterFailed = false; model.filterInstalled = false; render(); },
  detect: () => { runDetect(); },
  discover: () => { runDiscover(); },
  'focus-detect': () => { focusDetect(); },
  'use-detect': (el) => {
    const d = model.detect;
    const harness = el.dataset.harness || '';
    const providerId = el.dataset.provider || '';
    const prof = (model.providers || []).find((x) => x.harness === harness && x.provider === providerId);
    d.harness = harness;
    d.provider = providerId;
    d.base_url = prof ? prof.base_url || '' : '';
    d.api_key_env = prof ? prof.api_key_env || '' : '';
    d.result = null;
    d.error = null;
    render();
    const input = host ? host.querySelector('#provDetectBaseUrl') : null;
    if (input) {
      input.scrollIntoView({ behavior: 'smooth', block: 'center' });
      if (!d.base_url) input.focus();
    }
    if (!d.base_url) toast('这个档案还没有 Base URL，请先填写再探测', 'warn');
  },
  'open-switch': (el) => { openSwitchModal(el.dataset.harness || '', el.dataset.provider || ''); },
  'goto-runs': () => navigate('/runs'),
  'goto-share': () => navigate('/share'),
};

export default {
  title: 'Provider 与四道闸',
  subtitle: '按 harness 分组查看 Provider 档案与四道闸证据；缺一项就标未验证，切换走提议 → 人类审批',
  scope: 'providers',

  async render(ctx) {
    const { container, cleanup } = ctx;
    host = container;
    alive = () => !ctx.signal.aborted;
    model.detect.running = false;
    model.discover.running = false;

    model.boot = state.boot || model.boot;
    if (!model.providers.length && model.boot) {
      model.providers = model.boot.providers || [];
      model.profiles = model.boot.harness_profiles || [];
      model.harnesses = (state.detect && state.detect.harnesses) || model.boot.harnesses || [];
      syncDetectDefaults();
    }
    model.loading = !model.providers.length && !model.boot;
    model.error = null;
    if (!model.loading) render();

    cleanup(acts(container, handlers));
    cleanup(bindCopy(container));

    cleanup(listen(container, 'change', '#provDetectHarness', (el) => {
      const d = model.detect;
      d.harness = el.value;
      applyHarnessProfileDefaults(d.harness);
      d.result = null;
      d.error = null;
      render();
    }));
    cleanup(listen(container, 'input', '#provDetectProvider', (el) => { model.detect.provider = el.value; }));
    cleanup(listen(container, 'input', '#provDetectBaseUrl', (el) => { model.detect.base_url = el.value; }));
    cleanup(listen(container, 'input', '#provDetectKeyEnv', (el) => { model.detect.api_key_env = el.value; }));
    cleanup(listen(container, 'change', '#provDetectSave', (el) => { model.detect.save = el.checked; }));

    cleanup(registerCommands(() => [
      { id: 'prov:refresh', title: 'Provider：刷新档案与用量', group: '分享与迁移', icon: 'refresh', keywords: ['provider', '刷新'], run: () => refresh() },
      { id: 'prov:discover', title: 'Provider：发现本机 harness 并获取模型', group: '分享与迁移', icon: 'terminal', keywords: ['discover', 'harness', '发现'], run: () => runDiscover() },
      { id: 'prov:detect', title: 'Provider：去探测供应商模型', group: '分享与迁移', icon: 'search', keywords: ['detect', 'models', '探测'], run: () => { focusDetect(); } },
      { id: 'prov:filter-failed', title: 'Provider：只看未通过四道闸的', group: '分享与迁移', icon: 'alert', keywords: ['filter', '未验证', '缺闸'], run: () => { model.filterFailed = !model.filterFailed; render(); } },
      { id: 'prov:filter-installed', title: 'Provider：只看已安装 harness 的', group: '分享与迁移', icon: 'terminal', keywords: ['filter', '已安装'], run: () => { model.filterInstalled = !model.filterInstalled; render(); } },
      { id: 'prov:share', title: '前往 分享 · 迁移与改绑', group: '分享与迁移', icon: 'share', keywords: ['share', '迁移', '改绑'], run: () => navigate('/share') },
    ]));

    cleanup(bindKey('d', () => { runDiscover(); }, { scope: 'providers', description: 'Provider：发现本机 harness', group: '分享与迁移' }));
    cleanup(bindKey('f', () => { model.filterFailed = !model.filterFailed; render(); }, { scope: 'providers', description: 'Provider：切换「只看未通过四道闸的」', group: '分享与迁移' }));
    cleanup(bindKey('i', () => { model.filterInstalled = !model.filterInstalled; render(); }, { scope: 'providers', description: 'Provider：切换「只看已安装 harness 的」', group: '分享与迁移' }));

    await load();
    if (!alive()) return;
    render();
  },
};
