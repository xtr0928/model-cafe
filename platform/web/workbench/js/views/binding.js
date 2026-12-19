// 本机绑定矩阵弹窗：角色 × (harness, provider, model)，本机 harness 检测、模型候选与探测、L2 保存审批。
import { html, setHtml, acts, listen } from '../core/dom.js';
import { get, post, qs } from '../core/api.js';
import { state, setState } from '../core/state.js';
import { icon } from '../core/icons.js';
import { openModal, toast, confirmDialog } from '../core/ui.js';
import { badge, stateBadge } from '../core/format.js';
import { callout, copyable, bindCopy, kv, meter, progress } from '../core/parts.js';

const GATES = [
  { key: 'tool_calls', label: '工具调用' },
  { key: 'streaming', label: '流式输出' },
  { key: 'context_params', label: '上下文参数' },
  { key: 'min_e2e', label: '端到端实测' },
];

function bindingNewId(workflowId) {
  let text = String(workflowId || 'workflow').toLowerCase()
    .replace(/[^a-z0-9._-]+/g, '-').replace(/^-+|-+$/g, '');
  if (!text) text = 'workflow';
  text = (text + '-binding').slice(0, 64).replace(/[-._]+$/g, '');
  return text || 'workflow-binding';
}

// 与后端 _slug 保持同口径，避免前端检查重名时与落盘 ID 不一致。
function normalizeBindingId(raw, workflowId) {
  let text = String(raw || '').trim().toLowerCase()
    .replace(/[^a-z0-9._-]+/g, '-')
    .replace(/^[-._]+|[-._]+$/g, '')
    .replace(/-{2,}/g, '-');
  if (!text) return bindingNewId(workflowId);
  text = text.slice(0, 48).replace(/^[-._]+|[-._]+$/g, '');
  if (!text) return bindingNewId(workflowId);
  if (!/^[a-z0-9]/.test(text)) text = 'wf-' + text;
  return text;
}

async function refreshBootData() {
  try {
    const boot = await get('/api/bootstrap');
    setState({ boot, ready: true }, 'boot:refresh');
    return boot;
  } catch (_) {
    return state.boot;
  }
}

export async function openBindingMatrix({ workflowId, bindingId, fallbackBindingId, focusRole, onDone } = {}) {
  if (!workflowId) {
    toast('请先打开一个工作流', 'bad');
    return;
  }
  let config;
  try {
    const q = qs({
      binding_id: bindingId || undefined,
      fallback_binding_id: !bindingId && fallbackBindingId ? fallbackBindingId : undefined,
    });
    config = await get('/api/workflows/' + encodeURIComponent(workflowId) + '/binding' + q);
  } catch (err) {
    toast(err.message || String(err), 'bad', { title: '读取绑定配置失败' });
    return;
  }

  const m = {
    workflowId,
    focusRole: focusRole || null,
    onDone,
    fallbackId: bindingId || config.binding_id || '',
    config: null,
    localHarnesses: [],
    localSummary: {},
    recommendations: {},
    catalog: {},
    selectedHarness: '',
    selectedProvider: '',
    selectedModel: '',
    editingRole: null,
    targetValue: config.binding_id || bindingId || '',
    newBindingId: bindingNewId(workflowId),
    loadedSnapshot: '',
    localConfigNotice: '',
    discovering: false,
    detection: null,
    probe: { provider: '', base_url: '', api_key_env: '', api_key: '', save_profile: false, busy: false, result: null, error: null },
    pendingScrollRole: focusRole || null,
  };
  let modalApi = null;
  let offs = [];

  // ------------------------------------------------------------ 数据辅助
  const recs = () => (m.recommendations && Object.keys(m.recommendations).length ? m.recommendations : (m.config?.recommendations || {}));

  function actorId() {
    return state.boot?.actor_id || 'local-human';
  }

  // 只比较会被保存的绑定内容（角色 -> harness/provider/model），忽略 catalog 等只读元数据。
  function snapshotConfig() {
    const cfg = m.config || {};
    return JSON.stringify({ binding_id: cfg.binding_id || '', roles: cfg.roles || [] });
  }

  function hasUnsavedChanges() {
    return snapshotConfig() !== m.loadedSnapshot;
  }

  function sortedHarnesses() {
    const list = (m.localHarnesses || []).slice();
    return list.sort((a, b) => {
      if (a.name === 'demo' && b.name !== 'demo') return 1;
      if (b.name === 'demo' && a.name !== 'demo') return -1;
      return String(a.name).localeCompare(String(b.name));
    });
  }

  function harnessByName(name) {
    if (!name) return null;
    return (m.localHarnesses || []).find((h) => h.name === name)
      || (m.catalog?.harnesses || []).find((h) => h.name === name)
      || null;
  }

  function providersOf(h) {
    if (!h) return [];
    if (Array.isArray(h.providers) && h.providers.length) return h.providers;
    const cat = (m.catalog?.harnesses || []).find((x) => x.name === h.name);
    return (cat && cat.providers) || [];
  }

  function providerOf(h, pid) {
    if (!h || !pid) return null;
    return providersOf(h).find((p) => p.id === pid) || null;
  }

  function defaultHarness() {
    const list = sortedHarnesses();
    if (!list.length) return '';
    if (m.focusRole) {
      const rec = recs()[m.focusRole];
      if (rec && rec.harness && list.some((h) => h.name === rec.harness)) return rec.harness;
    }
    const real = list.find((h) => h.name !== 'demo' && h.installed && h.configured)
      || list.find((h) => h.name !== 'demo' && h.installed && !h.simulated)
      || list.find((h) => h.name !== 'demo' && h.installed)
      || list[0];
    return real ? real.name : '';
  }

  function defaultProviderFor(h) {
    if (!h) return '';
    const provs = providersOf(h);
    if (!provs.length) return '';
    if (h.preferred_provider) {
      const pref = provs.find((p) => p.id === h.preferred_provider && p.enabled !== false);
      if (pref) return pref.id;
    }
    const enabled = provs.find((p) => p.enabled !== false) || provs[0];
    return enabled ? enabled.id : '';
  }

  function defaultModelFor(h, pid) {
    if (!h) return '';
    const prov = providerOf(h, pid);
    if (prov && Array.isArray(prov.models) && prov.models.length) {
      const def = h.default_model || '';
      if (def && prov.models.includes(def)) return def;
      return prov.models[0];
    }
    if (h.default_model) return h.default_model;
    const models = modelsFor(h.name, pid);
    return models[0] || '';
  }

  function modelsFor(harnessName, providerId) {
    const h = harnessByName(harnessName);
    const out = [];
    const seen = new Set();
    const add = (list) => (list || []).forEach((x) => {
      if (x && !seen.has(x)) {
        seen.add(x);
        out.push(x);
      }
    });
    const provs = providersOf(h);
    const picked = provs.filter((p) => !providerId || p.id === providerId);
    if (picked.length) picked.forEach((p) => add(p.models));
    if (!providerId) add(h && (h.models || h.local_models));
    if (m.detection && m.detection.harness === harnessName && (!providerId || m.detection.provider === providerId)) {
      add(m.detection.models);
    }
    return out;
  }

  function modelNamesFor(harnessName, providerId) {
    const h = harnessByName(harnessName);
    const names = {};
    providersOf(h).forEach((p) => {
      if (providerId && p.id !== providerId) return;
      Object.assign(names, p.model_names || {});
    });
    return names;
  }

  function gatesInfo(harnessName, providerId) {
    const profiles = m.catalog?.providers || state.boot?.catalog?.providers || [];
    const prof = profiles.find((p) => p.harness === harnessName && p.provider === providerId) || null;
    const missing = prof ? (prof.missing_gates || []) : GATES.map((g) => g.key);
    const gates = GATES.map((g) => ({ key: g.key, label: g.label, ok: !missing.includes(g.key) }));
    const passed = gates.filter((g) => g.ok).length;
    return { prof, gates, passed, missing, known: !!prof };
  }

  function gatesHtml(harnessName, providerId, labelPrefix = '') {
    const info = gatesInfo(harnessName, providerId);
    const toneName = info.passed === 4 ? 'ok' : info.passed > 0 ? 'warn' : 'bad';
    return html`
      <div class="bind-gates">
        <div class="bind-gates-head">
          ${meter(info.passed, 4, toneName)}
          <b>${info.passed}/4 道闸</b>
          <span class="faint">${labelPrefix}${harnessName}${providerId ? ' / ' + providerId : ' / 默认 provider'}</span>
          ${info.known ? stateBadge(info.prof.passed ? 'passed' : 'unverified') : badge('尚无闸门记录', '')}
        </div>
        <div class="chip-row mt-1">
          ${info.gates.map((g) => html`<span class="chip bind-gate ${g.ok ? 'bind-gate-ok' : 'bind-gate-miss'}">${icon(g.ok ? 'check' : 'x', 11)}${g.label}</span>`)}
        </div>
      </div>`;
  }

  function syncSelectionDefaults() {
    const h = harnessByName(m.selectedHarness);
    const rec = m.focusRole ? (recs()[m.focusRole] || {}) : {};
    const recMatches = h && rec.harness === h.name;
    let pid = recMatches ? (rec.provider || '') : '';
    if (!pid) pid = defaultProviderFor(h);
    m.selectedProvider = pid || '';
    m.selectedModel = recMatches && rec.model ? rec.model : defaultModelFor(h, m.selectedProvider);
  }

  function fillProbeFromProvider() {
    const h = harnessByName(m.selectedHarness);
    const prov = providerOf(h, m.selectedProvider);
    m.probe.provider = m.selectedProvider || '';
    m.probe.base_url = (prov && prov.base_url) || '';
    m.probe.api_key_env = (prov && prov.api_key_env) || '';
    // 切换 harness / provider 后旧临时密钥必须作废，避免被发往新 provider。
    m.probe.api_key = '';
  }

  function adoptConfig(cfg) {
    m.config = cfg || {};
    m.localHarnesses = m.config.local_harnesses || m.localHarnesses || [];
    m.localSummary = m.config.local_summary || {};
    m.recommendations = m.config.recommendations || {};
    m.catalog = m.config.catalog || m.catalog || {};
    m.detection = null;
    m.localConfigNotice = '';
    m.probe = { provider: '', base_url: '', api_key_env: '', api_key: '', save_profile: false, busy: false, result: null, error: null };
    if (!m.selectedHarness || !harnessByName(m.selectedHarness)) {
      m.selectedHarness = defaultHarness();
      syncSelectionDefaults();
    }
    fillProbeFromProvider();
  }

  function resetEditingRole() {
    const rows = m.config?.roles || [];
    if (m.focusRole && rows.some((r) => r.role === m.focusRole)) {
      m.editingRole = m.focusRole;
      return;
    }
    if (m.editingRole && rows.some((r) => r.role === m.editingRole)) return;
    const firstUnbound = rows.find((r) => !(r.current && r.current.harness));
    m.editingRole = (firstUnbound || rows[0] || {}).role || null;
  }

  function applyLocalToRow(idx) {
    const row = m.config?.roles?.[idx];
    if (!row) return false;
    row.current = {
      harness: m.selectedHarness || '',
      provider: m.selectedProvider || '',
      model: m.selectedModel || '',
    };
    return true;
  }

  // ------------------------------------------------------------ 渲染
  function renderTargetOptions() {
    const list = m.config?.bindings || [];
    const curId = m.config?.binding_id || '';
    const exists = !!m.config?.binding_exists;
    const opts = list.map((b) => html`<option value="${b.id}"${m.targetValue === b.id ? ' selected' : ''}>${b.id}${b.validation && b.validation.ok === false ? '（解析有误）' : ''}</option>`);
    if (curId && !list.some((b) => b.id === curId)) {
      opts.push(html`<option value="${curId}"${m.targetValue === curId ? ' selected' : ''}>${curId}（新建）</option>`);
    }
    opts.push(html`<option value="__new__"${m.targetValue === '__new__' ? ' selected' : ''}>＋ ${exists ? '新建另一份绑定…' : '新建绑定…'}</option>`);
    return opts;
  }

  function harnessOptions(list, selected) {
    if (!list.length) return html`<option value="">先检测本机 Harness</option>`;
    return list.map((h) => {
      const tags = [
        h.simulated ? '演练' : (h.installed ? '已安装' : '未安装'),
        h.configured ? '已配置' : '未配置',
        `${(h.models || h.local_models || []).length} 模型`,
      ].join(' · ');
      return html`<option value="${h.name}"${h.name === selected ? ' selected' : ''}>${h.name} · ${tags}</option>`;
    });
  }

  function harnessNote(name) {
    if (!name) return '还没有检测到可选 harness';
    const h = harnessByName(name);
    if (!h) return '未找到该 harness';
    const parts = [];
    if (h.simulated) parts.push('内置离线演练器');
    else if (!h.installed) parts.push('未安装');
    if (h.vendor_family) parts.push('原厂映射：' + h.vendor_family);
    if ((h.providers || []).length) parts.push('provider ' + h.providers.length + ' 个');
    parts.push('模型 ' + (h.models || h.local_models || []).length + ' 个');
    if ((h.config_sources || [])[0]) parts.push(h.config_sources[0]);
    return parts.join(' · ');
  }

  function coverageHtml(rows, bound, unbound) {
    const total = rows.length;
    if (!total) {
      return callout({ toneName: 'warn', title: '工作流没有角色', text: '先在编辑器的「角色管理」里添加角色，再回来配置本机绑定。' });
    }
    const pct = Math.round((bound.length * 100) / total);
    return html`
      <div class="bind-coverage">
        <div class="bind-coverage-head">
          <span class="section-title">角色覆盖率</span>
          <b>${bound.length}/${total}</b>
          ${badge(bound.length === total ? '全部角色已绑定' : `还有 ${unbound.length} 个角色未绑定`, bound.length === total ? 'ok' : 'warn')}
        </div>
        ${progress(pct, bound.length === total ? 'ok' : 'warn')}
        ${unbound.length ? html`
          <div class="chip-row mt-2">
            <span class="hint">未绑定角色：</span>
            ${unbound.map((r) => html`<button type="button" class="chip bind-unbound-chip" data-act="edit-row" data-role="${r.role}" title="编辑该角色的绑定">${r.role}${icon('edit', 11)}</button>`)}
          </div>` : ''}
      </div>`;
  }

  function localHarnessSection() {
    const all = sortedHarnesses();
    const list = all.filter((h) => h.name !== 'demo');
    const sm = m.localSummary || {};
    const mappings = Object.entries(m.config?.model_family_harness || m.catalog?.model_family_harness || {});
    return html`
      <section class="bind-block">
        <div class="bind-block-head">
          <div>
            <div class="card-kicker">Step 1 · Local harness detection</div>
            <h4>本机 Harness 状态</h4>
          </div>
          <div class="chip-row">
            <span class="badge ok">已安装 ${sm.installed ?? list.filter((h) => h.installed).length}/${sm.total ?? list.length}</span>
            <span class="badge info">已配置 ${sm.configured ?? list.filter((h) => h.configured).length}</span>
            ${sm.probed_providers ? html`<span class="badge ${sm.probe_ok ? 'ok' : 'warn'}">自动获取模型 ${sm.probe_ok || 0}/${sm.probed_providers}</span>` : ''}
          </div>
        </div>
        <div class="hint">先扫描本机 harness 是否安装、是否已有原厂配置；检测完成后在下方选择 Harness 读取本地配置并探测模型。</div>
        <div class="bind-harness-grid">
          ${list.length ? list.map((h) => {
            const providers = (h.providers || []).map((p) => `${p.id}(${(p.models || []).length})`).join(' / ');
            const source = (h.config_sources || [])[0] || '';
            const models = h.models || h.local_models || [];
            const note = providers || (h.notes || [])[0] || h.config_status || '—';
            return html`
              <div class="bind-harness-item${h.name === m.selectedHarness ? ' is-selected' : ''}">
                <div class="flex between">
                  <b class="mono">${h.name}</b>
                  <span class="flex gap-1">
                    ${h.installed ? badge('已安装', 'ok') : badge('未安装', 'bad')}
                    ${h.configured ? badge('已配置', 'ok') : badge('未配置', '')}
                  </span>
                </div>
                <div class="faint truncate" title="${note}">${note}</div>
                <div class="bind-mono">模型 ${models.length} 个${source ? ' · ' + source : ''}</div>
                ${h.vendor_family ? html`<div class="bind-mono">原厂映射：${(h.preferred_for || []).join(' / ') || h.vendor_family}</div>` : ''}
              </div>`;
          }) : html`<div class="insp-empty-inline">还没有检测到本机 harness，点上方「检测本机 Harness」。</div>`}
        </div>
        ${mappings.length ? html`<div class="chip-row mt-2">${mappings.map(([family, name]) => html`<span class="badge">${family} → ${name}</span>`)}</div>` : ''}
        <div class="form-grid mt-3">
          <div class="field">
            <label class="label">选择检测到的 Harness</label>
            <select class="select" data-fkey="bind-harness" data-bind-change="harness">${harnessOptions(all, m.selectedHarness)}</select>
          </div>
          <div class="field">
            <label class="label">当前选择</label>
            <div class="bind-note">${harnessNote(m.selectedHarness)}</div>
          </div>
        </div>
      </section>`;
  }

  function probeHtml(h, prov) {
    const p = m.probe;
    const res = p.result;
    const err = p.error;
    return html`
      <div class="bind-probe mt-3">
        <div class="section-title">探测模型（POST /api/providers/detect-models）</div>
        <div class="form-grid mt-2">
          <div class="field">
            <label class="label">Provider ID</label>
            <input class="input mono" data-probe="provider" value="${p.provider || ''}" placeholder="custom" spellcheck="false">
          </div>
          <div class="field">
            <label class="label">Base URL</label>
            <input class="input mono" data-probe="base_url" value="${p.base_url || ''}" placeholder="https://api.openai.com/v1" spellcheck="false">
          </div>
          <div class="field">
            <label class="label">API Key 环境变量名</label>
            <input class="input mono" data-probe="api_key_env" value="${p.api_key_env || ''}" placeholder="OPENAI_API_KEY" spellcheck="false">
          </div>
          <div class="field">
            <label class="label">临时 API Key（不落盘、不回显）</label>
            <input class="input mono" type="password" data-probe="api_key" value="" placeholder="只用于本次探测（不回显）" autocomplete="off" spellcheck="false">
          </div>
        </div>
        <div class="flex gap-2 flex-wrap mt-2">
          <button type="button" class="btn btn-sm btn-soft" data-act="probe"${p.busy ? ' disabled' : ''}>${icon('activity', 13)}${p.busy ? '探测中…' : '探测模型'}</button>
          <label class="check"><input type="checkbox" data-probe="save_profile"${p.save_profile ? ' checked' : ''}> 探测成功后保存为 Provider 档案</label>
        </div>
        ${err ? html`<div class="mt-2">${callout({ toneName: 'bad', title: '探测失败', text: err.message || String(err) })}</div>` : ''}
        ${res ? html`
          <div class="mt-2">
            ${callout({
              toneName: 'ok',
              title: `探测到 ${(res.models || []).length} 个模型`,
              text: `endpoint：${res.endpoint_used || '—'}${res.saved_profile ? ' · 已写入档案：' + (res.saved_profile.path || '') : ''}`,
            })}
          </div>
          <div class="mt-2">${gatesHtml(res.harness || h.name, res.provider || p.provider)}</div>
          <div class="chip-row mt-2">
            ${(res.models || []).slice(0, 32).map((mn) => html`<button type="button" class="chip bind-model-chip${mn === m.selectedModel ? ' active' : ''}" data-act="pick-model" data-model="${mn}">${mn}</button>`)}
            ${(res.models || []).length > 32 ? html`<span class="faint">还有 ${(res.models || []).length - 32} 个模型</span>` : ''}
          </div>` : ''}
      </div>`;
  }

  function localConfigSection() {
    const h = harnessByName(m.selectedHarness);
    if (!h) {
      return html`
        <section class="bind-block">
          <div class="bind-block-head">
            <div>
              <div class="card-kicker">Step 2 · Local config</div>
              <h4>获取本地配置</h4>
            </div>
          </div>
          <div class="insp-empty-inline mt-2">还没有可用的本机 harness。先点上方「检测本机 Harness」，再在这里选择 Harness 读取本地配置。</div>
        </section>`;
    }
    const providers = providersOf(h);
    const prov = providers.find((p) => p.id === m.selectedProvider) || null;
    const models = modelsFor(h.name, m.selectedProvider);
    const modelIds = models.slice();
    if (m.selectedModel && !modelIds.includes(m.selectedModel)) modelIds.unshift(m.selectedModel);
    const modelNames = modelNamesFor(h.name, m.selectedProvider);
    const sourceText = (h.config_sources || []).join(' · ');
    const modelChips = modelIds.slice(0, 24).map((mn) => html`<button type="button" class="chip bind-model-chip${mn === m.selectedModel ? ' active' : ''}" data-act="pick-model" data-model="${mn}">${mn}${modelNames[mn] ? ' · ' + modelNames[mn] : ''}</button>`);
    const providerOptions = [
      html`<option value="">harness 默认（不指定 provider）</option>`,
      ...providers.map((p) => {
        const flags = [
          p.label && p.label !== p.id ? p.label : '',
          `${(p.models || []).length} 模型`,
          p.base_url || '内置端点/登录态',
          p.enabled === false ? '已禁用' : '',
        ].filter(Boolean).join(' · ');
        return html`<option value="${p.id}"${p.id === m.selectedProvider ? ' selected' : ''}>${p.id} · ${flags}</option>`;
      }),
    ];
    const roleRows = m.config?.roles || [];
    const applyRole = m.focusRole || m.editingRole;
    const roleOptions = roleRows.map((r) => html`<option value="${r.role}"${r.role === applyRole ? ' selected' : ''}>${r.role}${r.preferred_harness ? ' · 原厂 ' + r.preferred_harness : ''}</option>`);
    const provMeta = prov
      ? kv([
          ['base_url', prov.base_url || '（使用 harness 内置端点 / 登录态）'],
          ['认证方式', prov.api_key_env ? '环境变量 ' + prov.api_key_env : (prov.auth || 'none')],
          ['配置来源', prov.source || prov.local_source || '—'],
          ['四道闸', gatesHtml(h.name, prov.id)],
        ])
      : gatesHtml(h.name, m.selectedProvider);
    return html`
      <section class="bind-block">
        <div class="bind-block-head">
          <div>
            <div class="card-kicker">Step 2 · Local config</div>
            <h4>获取本地配置与探测模型</h4>
          </div>
          <div class="chip-row">
            <span class="badge mono">${h.name}</span>
            ${h.simulated ? badge('离线演练', 'warn') : h.installed ? badge('已安装', 'ok') : badge('未安装', 'bad')}
            ${h.configured ? badge('已有原厂配置', 'ok') : badge('未读到原厂配置', '')}
          </div>
        </div>
        <div class="hint">${sourceText ? '配置来源：' + sourceText : '无配置文件'}</div>
        ${providers.length || models.length ? '' : html`<div class="mt-2">${callout({ toneName: 'warn', text: '这个 harness 目前没有读到本地 provider / model 配置；请先在原厂 harness 配置或登录，再重新检测。' })}</div>`}
        <div class="form-grid mt-3">
          <div class="field">
            <label class="label">该 Harness 的本地 Provider 配置</label>
            <select class="select" data-fkey="bind-provider" data-bind-change="provider">${providerOptions}</select>
          </div>
          <div class="field">
            <label class="label">Model（来自本地配置 / 自动获取）</label>
            <select class="select" data-fkey="bind-model" data-bind-change="model">
              <option value="">默认模型（不指定）</option>
              ${modelIds.map((mn) => html`<option value="${mn}"${mn === m.selectedModel ? ' selected' : ''}>${mn}${modelNames[mn] ? ' · ' + modelNames[mn] : ''}</option>`)}
            </select>
          </div>
        </div>
        <div class="bind-prov-meta mt-2">${provMeta}</div>
        <div class="flex gap-2 flex-wrap mt-3">
          <button type="button" class="btn btn-sm btn-primary" data-act="fetch-models"${m.discovering ? ' disabled' : ''}>${icon('refresh', 13)}${m.discovering ? '读取中…' : '拉取本机模型'}</button>
          <span class="hint">按已选 harness / provider 的本地配置请求 /models；失败时保留配置里的静态模型清单。</span>
        </div>
        ${m.localConfigNotice ? html`<div class="mt-2">${callout({ toneName: 'info', text: m.localConfigNotice })}</div>` : ''}
        ${modelChips.length ? html`
          <div class="chip-row mt-3 bind-model-chips" title="点击快速选择模型">
            ${modelChips}
            ${modelIds.length > 24 ? html`<span class="faint">还有 ${modelIds.length - 24} 个模型见上方下拉</span>` : ''}
          </div>` : ''}
        ${probeHtml(h, prov)}
        <div class="form-grid mt-3">
          <div class="field">
            <label class="label">把当前 Harness / Provider / Model 填入角色</label>
            <select class="select" data-local-role>${roleOptions.length ? roleOptions : html`<option value="">没有角色</option>`}</select>
          </div>
          <div class="field">
            <label class="label">应用</label>
            <div class="flex gap-2 flex-wrap">
              <button type="button" class="btn btn-sm" data-act="apply-local-one">${icon('user', 13)}填入所选角色</button>
              <button type="button" class="btn btn-sm" data-act="apply-local-family">${icon('layers', 13)}填入同原厂 / 同 harness 角色</button>
            </div>
          </div>
        </div>
      </section>`;
  }

  function editRowHtml(row, idx, harnesses) {
    const cur = row.current || { harness: '', provider: '', model: '' };
    const h = harnessByName(cur.harness);
    const providers = providersOf(h);
    const cands = modelsFor(cur.harness, cur.provider);
    const modelNames = modelNamesFor(cur.harness, cur.provider);
    const candList = cands.slice();
    if (cur.model && !candList.includes(cur.model)) candList.unshift(cur.model);
    const harnessOpts = [html`<option value="">未绑定</option>`].concat(harnesses.map((x) => html`<option value="${x.name}"${cur.harness === x.name ? ' selected' : ''}>${x.name}${x.simulated ? '（演练）' : (x.installed ? '' : '（未安装）')}</option>`));
    return html`
      <tr class="bind-edit-row">
        <td colspan="5">
          <div class="bind-edit-panel">
            <div class="bind-edit-head">
              <div><b class="mono">${row.role}</b><span class="faint"> · 逐行编辑 Harness / Provider / Model</span></div>
              <button type="button" class="btn btn-xs btn-ghost" data-act="close-edit">${icon('x', 12)}收起</button>
            </div>
            <div class="form-grid mt-2">
              <div class="field">
                <label class="label">Harness</label>
                <select class="select" data-fkey="row-${idx}-harness" data-row-harness data-row-idx="${idx}">${harnessOpts}</select>
              </div>
              <div class="field">
                <label class="label">Provider</label>
                <input class="input mono" data-row-provider data-row-idx="${idx}" data-fkey="row-${idx}-provider" list="bindProv-${idx}" value="${cur.provider || ''}" placeholder="harness 默认" spellcheck="false">
                <datalist id="bindProv-${idx}">${providers.map((p) => html`<option value="${p.id}"></option>`)}</datalist>
              </div>
              <div class="field span-2">
                <label class="label">Model</label>
                <input class="input mono" data-row-model data-row-idx="${idx}" data-fkey="row-${idx}-model" list="bindModel-${idx}" value="${cur.model || ''}" placeholder="模型 id 或留空默认" spellcheck="false">
                <datalist id="bindModel-${idx}">${candList.map((mn) => html`<option value="${mn}"></option>`)}</datalist>
              </div>
            </div>
            ${candList.length ? html`
              <div class="chip-row mt-2 bind-model-chips">
                ${candList.slice(0, 20).map((mn) => html`<button type="button" class="chip bind-model-chip${mn === cur.model ? ' active' : ''}" data-act="pick-row-model" data-row-idx="${idx}" data-model="${mn}">${mn}${modelNames[mn] ? ' · ' + modelNames[mn] : ''}</button>`)}
                ${candList.length > 20 ? html`<span class="faint">还有 ${candList.length - 20} 个模型</span>` : ''}
              </div>` : ''}
            <div class="bind-edit-foot mt-2">
              ${cur.harness ? html`<div class="bind-edit-gates">${gatesHtml(cur.harness, cur.provider)}</div>` : html`<span class="hint">选择 harness 后会自动带出该 harness 的默认 provider / model。</span>`}
              <button type="button" class="btn btn-xs btn-ghost" data-act="clear-row" data-row-idx="${idx}">${icon('ban', 12)}清空此角色</button>
            </div>
          </div>
        </td>
      </tr>`;
  }

  function matrixSection(rows) {
    const harnesses = sortedHarnesses();
    const ordered = rows.map((row, idx) => ({ row, idx })).sort((a, b) => {
      const ua = a.row.current && a.row.current.harness ? 1 : 0;
      const ub = b.row.current && b.row.current.harness ? 1 : 0;
      if (ua !== ub) return ua - ub;
      return a.idx - b.idx;
    });
    const recMap = recs();
    const trs = [];
    ordered.forEach(({ row, idx }) => {
      const cur = row.current || { harness: '', provider: '', model: '' };
      const rec = recMap[row.role] || row.recommendation || null;
      const editing = m.editingRole === row.role;
      trs.push(html`
        <tr data-row-role="${row.role}" data-bind-row="${idx}" class="bind-row${cur.harness ? '' : ' bind-row-unbound'}${m.focusRole === row.role ? ' bind-row-focus' : ''}${editing ? ' bind-row-editing' : ''}">
          <td>
            <b class="mono">${row.role}</b>
            <div class="faint cell-sub">${(row.nodes || []).map((n) => n.title || n.id).join('、') || '—'}</div>
          </td>
          <td class="bind-needs">${(row.needs || []).length ? (row.needs || []).map((n) => html`<span class="badge">${n}</span>`) : '—'}</td>
          <td>
            ${cur.harness
              ? html`<div class="bind-cur"><span class="badge ok mono">${cur.harness}</span><span class="faint">${cur.provider || '默认 provider'} / ${cur.model || '默认模型'}</span></div>`
              : html`<span class="badge bad">未绑定</span>`}
          </td>
          <td class="bind-rec">
            ${rec ? html`
              <div class="bind-mono">${rec.harness || '—'}${rec.provider ? ' / ' + rec.provider : ''}${rec.model ? ' / ' + rec.model : ''}</div>
              <div class="faint cell-sub">${rec.original_harness ? '原厂优先' : (rec.reason || '推荐')}</div>` : '—'}
            ${row.model_family ? html`<div class="bind-mono">家族：${row.model_family}</div>` : ''}
          </td>
          <td class="bind-row-actions">
            <button type="button" class="btn btn-xs${editing ? ' btn-soft' : ''}" data-act="edit-row" data-role="${row.role}">${icon('edit', 12)}${editing ? '收起' : '编辑'}</button>
          </td>
        </tr>`);
      if (editing) trs.push(editRowHtml(row, idx, harnesses));
    });
    return html`
      <section class="bind-block bind-matrix-block">
        <div class="bind-block-head">
          <div>
            <div class="card-kicker">Role matrix</div>
            <h4>角色 → Harness / Provider / Model</h4>
          </div>
          <span class="hint">未绑定角色排在最前；点「编辑」逐行配置。</span>
        </div>
        <div class="table-wrap bind-matrix-wrap">
          <table class="table bind-matrix-table">
            <thead>
              <tr>
                <th>角色 / 节点</th>
                <th>needs</th>
                <th>当前绑定</th>
                <th>推荐</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              ${trs.length ? trs : html`<tr><td colspan="5" class="muted">工作流没有角色</td></tr>`}
            </tbody>
          </table>
        </div>
      </section>`;
  }

  function bodyHtml() {
    const cfg = m.config || {};
    const rows = cfg.roles || [];
    const bound = rows.filter((r) => r.current && r.current.harness);
    const unbound = rows.filter((r) => !(r.current && r.current.harness));
    const exists = !!cfg.binding_exists && m.targetValue !== '__new__';
    const targetBinding = cfg.bindings || [];
    const currentMeta = targetBinding.find((b) => b.id === cfg.binding_id);
    const invalid = currentMeta && currentMeta.validation && currentMeta.validation.ok === false;
    return html`
      <div class="bind-modal">
        <div class="bind-top">
          <div class="field bind-target-field">
            <label class="label">目标本机绑定</label>
            <select class="select" data-fkey="bind-target" data-bind-change="target">${renderTargetOptions()}</select>
            ${m.targetValue === '__new__' ? html`
              <div class="mt-2">
                <label class="label" for="bindNewId">新绑定 ID</label>
                <input class="input mono" id="bindNewId" data-fkey="bind-new-id" data-bind-input="new-id" value="${m.newBindingId || bindingNewId(workflowId)}" placeholder="${bindingNewId(workflowId)}" spellcheck="false">
                <span class="hint">默认 ${bindingNewId(workflowId)}；保存前会检查是否与已有绑定重名，重名会阻止创建。</span>
              </div>` : ''}
            <span class="hint">${exists ? '已有绑定：保存会生成 L2 绑定更新命令，需人类批准后写盘。' : '新建绑定：保存时校验全部角色齐全后写入工作区。'}</span>
          </div>
          <div class="bind-top-actions">
            <span class="flex gap-2 flex-wrap">
              ${exists ? badge('已有绑定 · 保存走 L2 审批', 'ok') : badge('新建绑定 · 校验后写入', 'info')}
              ${invalid ? badge('当前绑定解析有误', 'bad') : ''}
            </span>
            <div class="flex gap-2 flex-wrap">
              <button type="button" class="btn btn-sm btn-primary" data-act="discover"${m.discovering ? ' disabled' : ''}>${icon('refresh', 13)}${m.discovering ? '检测中…' : '检测本机 Harness'}</button>
              <button type="button" class="btn btn-sm" data-act="apply-rec">${icon('sparkles', 13)}一键套用推荐绑定</button>
              <button type="button" class="btn btn-sm" data-act="fill-demo">全部设为 demo 演练</button>
            </div>
          </div>
        </div>
        ${coverageHtml(rows, bound, unbound)}
        ${localHarnessSection()}
        ${localConfigSection()}
        ${matrixSection(rows)}
        <div class="mt-3">${callout({ toneName: 'info', text: '工作流包只写“要什么”；本机绑定决定“用谁”。改绑定不会污染可分享的 flow.json。保存绑定需 L2 审批，密钥值只在内存中用于探测，绝不落盘或写日志。' })}</div>
      </div>`;
  }

  function captureFocus(root) {
    const el = document.activeElement;
    if (!el || !root.contains(el)) return null;
    const key = el.dataset && el.dataset.fkey;
    if (!key) return null;
    const out = { key, start: null, end: null };
    try {
      if (typeof el.selectionStart === 'number' && el.type !== 'checkbox' && el.tagName !== 'SELECT') {
        out.start = el.selectionStart;
        out.end = el.selectionEnd;
      }
    } catch (_) {
      /* 忽略 */
    }
    return out;
  }

  function restoreFocus(root, snap) {
    if (!snap) return;
    const el = root.querySelector('[data-fkey="' + snap.key + '"]');
    if (!el) return;
    try {
      el.focus({ preventScroll: true });
      if (snap.start != null && typeof el.setSelectionRange === 'function') {
        el.setSelectionRange(snap.start, snap.end == null ? snap.start : snap.end);
      }
    } catch (_) {
      /* 忽略 */
    }
  }

  function render(opts = {}) {
    if (!modalApi) return;
    const root = modalApi.body;
    const snap = captureFocus(root);
    const scrollTop = opts.keepScroll === false ? 0 : root.scrollTop;
    setHtml(root, bodyHtml());
    root.scrollTop = scrollTop;
    restoreFocus(root, snap);
    updateFooter();
    if (m.pendingScrollRole) {
      const role = m.pendingScrollRole;
      m.pendingScrollRole = null;
      const tr = root.querySelector('tr[data-row-role="' + role + '"]');
      if (tr && typeof tr.scrollIntoView === 'function') {
        try {
          tr.scrollIntoView({ block: 'center' });
        } catch (_) {
          /* 忽略 */
        }
      }
    }
  }

  function updateFooter() {
    if (!modalApi) return;
    const exists = !!m.config?.binding_exists && m.targetValue !== '__new__';
    const label = exists ? '保存绑定（需 L2 审批）' : '创建绑定';
    modalApi.setActions([
      { id: 'cancel', label: '取消', kind: 'ghost' },
      {
        id: 'reload',
        label: '重新读取',
        kind: 'soft',
        icon: 'refresh',
        close: false,
        onClick: async () => {
          await reloadTarget(m.targetValue || m.config?.binding_id);
          return false;
        },
      },
      {
        id: 'save',
        label,
        kind: 'primary',
        icon: 'save',
        close: false,
        onClick: async (api) => {
          await saveBinding(api);
          return false;
        },
      },
    ]);
  }

  // ------------------------------------------------------------ 动作
  function applyRec() {
    const recMap = recs();
    let filled = 0;
    let original = 0;
    (m.config?.roles || []).forEach((row) => {
      const rec = recMap[row.role] || row.recommendation;
      if (!rec || !rec.harness) return;
      row.current = { harness: rec.harness, provider: rec.provider || '', model: rec.model || '' };
      filled += 1;
      if (rec.original_harness) original += 1;
    });
    if (!filled) {
      toast('没有可套用的推荐绑定', 'warn');
      return;
    }
    toast(`已按推荐填充 ${filled} 个角色（其中原厂映射 ${original} 个）；保存前可继续微调`, 'ok');
    render({ keepScroll: true });
  }

  function fillDemo() {
    (m.config?.roles || []).forEach((row) => {
      row.current = { harness: 'demo', provider: 'demo-local', model: 'demo-local' };
    });
    toast('已将所有角色填为 demo 离线演练器（尚未保存）');
    render({ keepScroll: true });
  }

  async function discoverHarnesses(fetchModels) {
    if (m.discovering) return;
    if (fetchModels && !m.selectedHarness) {
      toast('请先选择 harness', 'bad');
      return;
    }
    m.discovering = true;
    render({ keepScroll: true });
    try {
      const payload = fetchModels
        ? { fetch_models: true, harness: m.selectedHarness, ...(m.selectedProvider ? { provider: m.selectedProvider } : {}) }
        : { workflow_id: m.workflowId, fetch_models: false };
      const res = await post('/api/harnesses/discover', payload);
      if (Array.isArray(res.harnesses)) m.localHarnesses = res.harnesses;
      if (res.summary) m.localSummary = res.summary;
      if (res.recommendations) m.recommendations = res.recommendations;
      if (res.catalog) {
        m.catalog = res.catalog;
        if (m.config) m.config.catalog = res.catalog;
      }
      if (fetchModels) {
        const reports = res.probe_reports || [];
        const okCount = reports.filter((r) => r.ok).length;
        const h = harnessByName(m.selectedHarness);
        const models = h ? (h.models || h.local_models || []) : [];
        m.localConfigNotice = `已重新读取 ${m.selectedHarness} 本地配置：当前 ${models.length} 个模型；自动探测 ${reports.length} 个 provider，成功 ${okCount} 个。`;
        if (m.selectedProvider) m.selectedModel = defaultModelFor(h, m.selectedProvider);
        toast(okCount ? `已自动获取该 Harness 的模型（成功 ${okCount} 个 provider）` : '已完成本地配置读取；模型探测未成功，保留静态清单', okCount ? 'ok' : '');
      } else {
        if (!m.selectedHarness || !harnessByName(m.selectedHarness)) {
          m.selectedHarness = defaultHarness();
          syncSelectionDefaults();
          fillProbeFromProvider();
        }
        m.localConfigNotice = '';
        toast('本机 Harness 检测完成：请选择 Harness，再拉取本地模型', 'ok');
      }
    } catch (err) {
      m.localConfigNotice = '';
      toast((fetchModels ? '获取模型失败：' : '本机 harness 检测失败：') + (err.message || err), 'bad');
    } finally {
      m.discovering = false;
      render({ keepScroll: true });
    }
  }

  async function probeModels() {
    if (m.probe.busy) return;
    const h = m.selectedHarness;
    if (!h) {
      toast('请先选择 harness', 'bad');
      return;
    }
    const payload = {
      harness: h,
      provider: (m.probe.provider || '').trim() || 'custom',
      base_url: (m.probe.base_url || '').trim(),
      api_key_env: (m.probe.api_key_env || '').trim(),
      save_profile: !!m.probe.save_profile,
    };
    if (m.probe.api_key) payload.api_key = m.probe.api_key;
    m.probe.busy = true;
    m.probe.result = null;
    m.probe.error = null;
    render({ keepScroll: true });
    try {
      const res = await post('/api/providers/detect-models', payload);
      m.probe.result = res;
      m.detection = { harness: res.harness || h, provider: res.provider || payload.provider, models: res.models || [] };
      toast(`探测到 ${(res.models || []).length} 个模型`, 'ok');
    } catch (err) {
      m.probe.error = err;
      m.probe.result = null;
      toast('探测模型失败：' + (err.message || err), 'bad');
    } finally {
      m.probe.busy = false;
      render({ keepScroll: true });
    }
  }

  async function reloadTarget(value) {
    if (hasUnsavedChanges()) {
      const ok = await confirmDialog({
        title: '放弃未保存的绑定修改？',
        message: '当前绑定矩阵有未保存的改动，切换目标绑定或重新读取会覆盖这些修改。',
        confirmLabel: '放弃修改并继续',
        cancelLabel: '继续编辑',
        danger: true,
      });
      if (!ok) {
        render({ keepScroll: true });
        return;
      }
    }
    const prevTarget = m.targetValue;
    const url = '/api/workflows/' + encodeURIComponent(m.workflowId) + '/binding';
    try {
      let cfg;
      if (value === '__new__') {
        cfg = await get(url + qs({ binding_id: bindingNewId(m.workflowId), fallback_binding_id: m.fallbackId || m.config?.binding_id || '' }));
      } else {
        cfg = await get(url + qs({ binding_id: value }));
      }
      m.targetValue = value === '__new__' ? '__new__' : (cfg.binding_id || value);
      if (value === '__new__') m.newBindingId = bindingNewId(m.workflowId);
      m.selectedHarness = '';
      m.probe.api_key = '';
      adoptConfig(cfg);
      resetEditingRole();
      m.loadedSnapshot = snapshotConfig();
      render({ keepScroll: false });
    } catch (err) {
      toast(err.message || String(err), 'bad', { title: '读取绑定配置失败' });
      m.targetValue = prevTarget || m.config?.binding_id || '';
      render({ keepScroll: true });
    }
  }

  function notifyDone(bindingId) {
    if (typeof m.onDone === 'function') {
      try {
        m.onDone({ bindingId });
      } catch (err) {
        console.error('[binding] onDone', err);
      }
    }
  }

  function showBindingApproval({ approval, command, bindingId }) {
    const approvalId = approval && approval.approval_id;
    if (!approvalId) {
      toast('已生成绑定更新命令：' + ((command && command.command_id) || '已提交'), 'ok');
      return;
    }
    openModal({
      kicker: '需要人类批准',
      title: '保存角色 Harness / 模型绑定（L2 审批）',
      size: 'lg',
      body: html`
        <div class="flex-col gap-3">
          ${kv([
            ['command_id', command && command.command_id ? command.command_id : '—'],
            ['approval_id', approvalId],
            ['绑定', bindingId],
            ['类型', (command && command.type) || 'binding.apply_update'],
            ['风险', 'L2 · 人类逐次批准'],
            ['reason', (command && (command.request_reason || command.reason)) || '—'],
          ])}
          ${callout({ toneName: 'info', text: '批准绑定 action_hash 与 expected_revision；目标状态变化后旧批准自动失效。' })}
        </div>`,
      actions: [
        { id: 'later', label: '稍后处理', kind: 'ghost' },
        {
          id: 'reject',
          label: '拒绝',
          kind: 'danger',
          onClick: async () => {
            const out = await post('/api/approvals/' + encodeURIComponent(approvalId) + '/reject', { actor_id: actorId() });
            if (!out.ok) {
              toast(out.reason || out.code || '拒绝失败', 'bad');
              return false;
            }
            toast('已拒绝该绑定更新命令', 'ok');
            await refreshBootData();
          },
        },
        {
          id: 'approve',
          label: '批准并执行',
          kind: 'primary',
          icon: 'check',
          onClick: async () => {
            const out = await post('/api/approvals/' + encodeURIComponent(approvalId) + '/approve', { execute: true, actor_id: actorId() });
            if (!out.ok) {
              toast(out.reason || out.code || '审批失败', 'bad');
              return false;
            }
            const exec = out.execution;
            if (exec && exec.ok === false) {
              toast(exec.reason || exec.code || '执行失败', 'bad', { title: '批准后执行失败' });
              return false;
            }
            toast('已批准并应用绑定：' + bindingId, 'ok');
            await refreshBootData();
            notifyDone(bindingId);
          },
        },
      ],
      onMount: (api) => {
        bindCopy(api.body);
      },
    });
  }

  async function saveBinding(api) {
    const rows = m.config?.roles || [];
    if (!rows.length) {
      toast('工作流没有角色，无法保存绑定', 'bad');
      return;
    }
    const assignments = {};
    const missing = [];
    for (const row of rows) {
      const h = String(row.current?.harness || '').trim();
      if (!h) {
        missing.push(row.role);
        continue;
      }
      assignments[row.role] = {
        harness: h,
        provider: String(row.current?.provider || '').trim(),
        model: String(row.current?.model || '').trim(),
      };
    }
    if (missing.length) {
      toast('这些角色还没有选择 harness：' + missing.slice(0, 8).join('、') + (missing.length > 8 ? '…' : ''), 'bad');
      return;
    }
    const selectVal = m.targetValue;
    let targetBinding = m.config?.binding_id || '';
    if (selectVal === '__new__') {
      targetBinding = normalizeBindingId(m.newBindingId, m.workflowId);
      let existing = [];
      try {
        const data = await get('/api/bindings');
        if (Array.isArray(data)) existing = data;
        else if (data && Array.isArray(data.bindings)) existing = data.bindings;
        else throw new Error('绑定列表返回格式异常');
      } catch (err) {
        toast('无法检查已有绑定 ID：' + (err.message || err), 'bad', { title: '保存绑定失败' });
        return;
      }
      const known = existing.concat(m.config?.bindings || []);
      if (known.some((b) => b && (b.id || b.binding_id) === targetBinding)) {
        toast('绑定 ID「' + targetBinding + '」已存在，请换一个 ID，或在「目标本机绑定」里选择已有绑定进行更新', 'bad', { title: '绑定 ID 已存在' });
        return;
      }
      m.newBindingId = targetBinding;
    } else if (selectVal) {
      targetBinding = selectVal;
    }
    api.setBusy(true, 'save');
    try {
      const res = await post('/api/workflows/' + encodeURIComponent(m.workflowId) + '/binding', {
        binding_id: targetBinding,
        assignments,
        reason: '在 Workbench 画布中配置角色 Harness / 模型',
      });
      if (res.created) {
        await refreshBootData();
        const doneId = res.binding_id || targetBinding;
        api.close();
        toast('已创建绑定：' + doneId, 'ok');
        notifyDone(doneId);
        return;
      }
      if (res.changed === false) {
        api.close();
        toast(res.message || '绑定内容没有变化');
        return;
      }
      const proposal = res.proposal || {};
      const approval = proposal.approval || res.approval || null;
      const command = proposal.command || res.command || null;
      api.close();
      showBindingApproval({ approval, command, bindingId: res.binding_id || targetBinding });
    } catch (err) {
      toast(err.message || String(err), 'bad', { title: '保存绑定失败' });
    } finally {
      if (api && typeof api.setBusy === 'function') {
        try {
          api.setBusy(false);
        } catch (_) {
          /* 已关闭 */
        }
      }
    }
  }

  // ------------------------------------------------------------ 交互事件
  function bindEvents(api) {
    const body = api.body;
    offs.push(acts(body, {
      discover: () => discoverHarnesses(false),
      'fetch-models': () => discoverHarnesses(true),
      'apply-rec': () => applyRec(),
      'fill-demo': () => fillDemo(),
      probe: () => probeModels(),
      'pick-model': (el) => {
        m.selectedModel = el.dataset.model || '';
        render({ keepScroll: true });
      },
      'pick-row-model': (el) => {
        const idx = Number(el.dataset.rowIdx);
        const row = m.config?.roles?.[idx];
        if (!row) return;
        row.current = { harness: row.current?.harness || '', provider: row.current?.provider || '', model: el.dataset.model || '' };
        render({ keepScroll: true });
      },
      'edit-row': (el) => {
        const role = el.dataset.role || '';
        if (!role) return;
        m.editingRole = m.editingRole === role ? null : role;
        m.pendingScrollRole = role;
        render({ keepScroll: true });
      },
      'close-edit': () => {
        m.editingRole = null;
        render({ keepScroll: true });
      },
      'clear-row': (el) => {
        const idx = Number(el.dataset.rowIdx);
        const row = m.config?.roles?.[idx];
        if (!row) return;
        row.current = { harness: '', provider: '', model: '' };
        render({ keepScroll: true });
      },
      'apply-local-one': () => {
        const sel = body.querySelector('[data-local-role]');
        const role = sel ? sel.value : '';
        const idx = (m.config?.roles || []).findIndex((r) => r.role === role);
        if (idx < 0) {
          toast('没有可应用的角色', 'bad');
          return;
        }
        applyLocalToRow(idx);
        toast(`已把 ${m.selectedHarness} / ${m.selectedProvider || '默认 provider'} / ${m.selectedModel || '默认模型'} 填入角色 ${role}`, 'ok');
        render({ keepScroll: true });
      },
      'apply-local-family': () => {
        const recMap = recs();
        let count = 0;
        (m.config?.roles || []).forEach((row, idx) => {
          const rec = recMap[row.role] || row.recommendation || {};
          const sameOriginal = rec.preferred_harness && rec.preferred_harness === m.selectedHarness;
          const sameCurrent = row.current && row.current.harness === m.selectedHarness;
          if (sameOriginal || sameCurrent) {
            applyLocalToRow(idx);
            count += 1;
          }
        });
        if (!count) {
          toast('没有同原厂 / 同 harness 的角色；可用「填入所选角色」逐个设置', '');
          return;
        }
        toast(`已把 ${m.selectedHarness} / ${m.selectedProvider || '默认 provider'} / ${m.selectedModel || '默认模型'} 填入 ${count} 个同原厂/同 harness 角色`, 'ok');
        render({ keepScroll: true });
      },
    }));

    offs.push(listen(body, 'input', '[data-bind-input="new-id"]', (el) => {
      m.newBindingId = el.value;
    }));

    offs.push(listen(body, 'change', '[data-bind-change]', (el) => {
      const what = el.dataset.bindChange;
      if (what === 'target') {
        reloadTarget(el.value);
        return;
      }
      if (what === 'harness') {
        m.selectedHarness = el.value;
        syncSelectionDefaults();
        fillProbeFromProvider();
        m.detection = null;
        m.probe.result = null;
        m.probe.error = null;
        m.localConfigNotice = '';
        render({ keepScroll: true });
        return;
      }
      if (what === 'provider') {
        m.selectedProvider = el.value;
        m.selectedModel = defaultModelFor(harnessByName(m.selectedHarness), m.selectedProvider);
        fillProbeFromProvider();
        m.detection = null;
        m.probe.result = null;
        m.probe.error = null;
        render({ keepScroll: true });
        return;
      }
      if (what === 'model') {
        m.selectedModel = el.value;
        render({ keepScroll: true });
      }
    }));

    offs.push(listen(body, 'change', '[data-row-harness]', (el) => {
      const idx = Number(el.dataset.rowIdx);
      const row = m.config?.roles?.[idx];
      if (!row) return;
      const hname = el.value;
      if (!hname) {
        row.current = { harness: '', provider: '', model: '' };
        render({ keepScroll: true });
        return;
      }
      const h = harnessByName(hname);
      const rec = recs()[row.role] || {};
      let pid = defaultProviderFor(h);
      let model = defaultModelFor(h, pid);
      if (rec && rec.harness === hname) {
        if (rec.provider) pid = rec.provider;
        if (rec.model) model = rec.model;
      }
      row.current = { harness: hname, provider: pid || '', model: model || '' };
      render({ keepScroll: true });
    }));

    offs.push(listen(body, 'change', '[data-row-provider]', (el) => {
      const idx = Number(el.dataset.rowIdx);
      const row = m.config?.roles?.[idx];
      if (!row) return;
      const h = harnessByName(row.current?.harness);
      const pid = el.value.trim();
      const model = defaultModelFor(h, pid) || row.current?.model || '';
      row.current = { harness: row.current?.harness || '', provider: pid, model };
      render({ keepScroll: true });
    }));

    offs.push(listen(body, 'input', '[data-row-model]', (el) => {
      const idx = Number(el.dataset.rowIdx);
      const row = m.config?.roles?.[idx];
      if (!row) return;
      row.current = {
        harness: row.current?.harness || '',
        provider: row.current?.provider || '',
        model: el.value.trim(),
      };
    }));

    offs.push(listen(body, 'input', '[data-probe]', (el) => {
      const key = el.dataset.probe;
      if (!key || key === 'save_profile') return;
      m.probe[key] = el.value;
    }));

    offs.push(listen(body, 'change', '[data-probe="save_profile"]', (el) => {
      m.probe.save_profile = !!el.checked;
    }));
  }

  adoptConfig(config);
  resetEditingRole();
  m.loadedSnapshot = snapshotConfig();
  if (m.focusRole && (config.roles || []).some((r) => r.role === m.focusRole)) {
    m.editingRole = m.focusRole;
  }

  openModal({
    kicker: 'Harness / Provider / 模型 · 角色绑定矩阵',
    title: '配置 Harness 与模型',
    subtitle: workflowId + (m.focusRole ? ' · 聚焦角色 ' + m.focusRole : ''),
    size: 'xl',
    body: '',
    actions: [],
    onMount: (api) => {
      modalApi = api;
      updateFooter();
      bindEvents(api);
      render({ keepScroll: false });
    },
    onClose: () => {
      offs.forEach((off) => {
        try {
          if (typeof off === 'function') off();
        } catch (_) {
          /* 忽略 */
        }
      });
      offs = [];
      modalApi = null;
    },
  });
}

export default openBindingMatrix;
