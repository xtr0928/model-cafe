// 分享 / 导入 / 迁移：三段式向导（① 导出 → ② 选包 → ③ 体检安装）+ 改绑计划。
import { html, acts, listen } from '../core/dom.js';
import { get, post } from '../core/api.js';
import { icon } from '../core/icons.js';
import { state, setState } from '../core/state.js';
import { navigate } from '../core/router.js';
import { registerCommands } from '../core/palette.js';
import { bindKey } from '../core/keys.js';
import { toast, confirmDialog, openModal } from '../core/ui.js';
import {
  emptyState, errorBox, loadingBox, callout, kv, copyable, bindCopy, sectionHead,
} from '../core/parts.js';
import { badge, stateBadge, fmtBytes, fmtRelative, fmtTime, shortId, diffHtml } from '../core/format.js';

const GATE_LABELS = { tool_calls: '工具调用', streaming: '流式', context_params: '上下文参数', min_e2e: '最小端到端' };
const ROLE_STATE = { pass: 'passed', compensated: 'partial', rejected: 'rejected' };
const MAX_UPLOAD = 20 * 1024 * 1024;
const TEN_CHECKS = [
  ['01', '阶段 id 唯一，且与目录名、meta.id 一致'],
  ['02', '输入引用的阶段与端口都存在'],
  ['03', '依赖关系无环'],
  ['04', '节点类型、角色与能力要求'],
  ['05', '门禁引用的产物存在'],
  ['06', '输出声明的 schema 文件存在且可解析'],
  ['07', '提示词变量一致'],
  ['08', 'mustFix 声明闭合'],
  ['09', '清单与实际文件一致'],
  ['10', 'workflow_hash 与 flow.json 一致'],
];
const STEPS = [
  { n: 1, title: '导出分享包', sub: '选工作流，剥离敏感信息并打包' },
  { n: 2, title: '上传或选择包', sub: '拖入 .zip 或挑已上传的包' },
  { n: 3, title: '体检并安装', sub: '校验 / 能力 / 绑定差异，再安装' },
];

const model = {
  step: 1,
  boot: null,
  providers: [],
  loading: true,
  error: null,
  exportWfId: '',
  exportName: '',
  exportGit: false,
  exporting: false,
  exported: null,
  uploading: false,
  upload: null,
  packagePath: '',
  bindingId: '',
  inspecting: false,
  inspectTrial: false,
  inspectError: null,
  report: null,
  installing: false,
  installed: null,
  mig: { bindingId: '', role: '', provider: '', reason: '额度或可用性变化，按能力档案改绑', planning: false, plan: null, planError: null, applying: false, applied: null },
};

let host = null;
let alive = () => true;

// ---------------------------------------------------------------- 工具
function syncDefaults() {
  const boot = model.boot || {};
  const wfs = boot.workflows || [];
  if (!model.exportWfId || !wfs.some((w) => w.id === model.exportWfId)) model.exportWfId = wfs[0] ? wfs[0].id : '';
  const binds = boot.bindings || [];
  if (!model.bindingId || !binds.some((b) => b.id === model.bindingId)) {
    const preferred = binds.find((b) => b.id === 'demo') || binds[0];
    model.bindingId = preferred ? preferred.id : '';
  }
}

function syncMig() {
  const mig = model.mig;
  const binds = model.boot ? model.boot.bindings || [] : [];
  if (!mig.bindingId || !binds.some((b) => b.id === mig.bindingId)) mig.bindingId = binds[0] ? binds[0].id : '';
  const binding = binds.find((b) => b.id === mig.bindingId);
  const roles = binding ? Object.keys(binding.roles || {}) : [];
  if (!mig.role || roles.indexOf(mig.role) < 0) mig.role = roles[0] || '';
  const roleBind = binding && binding.roles ? binding.roles[mig.role] : null;
  const harness = roleBind ? roleBind.harness : '';
  const cands = (model.providers || []).filter((p) => p.harness === harness);
  if (!mig.provider || !cands.some((p) => p.provider === mig.provider)) mig.provider = cands[0] ? cands[0].provider : '';
}

function parseFinding(text) {
  const m = /^(ERROR|WARN|INFO)\s+(\S+)\s+([\s\S]*)$/.exec(String(text || ''));
  if (!m) return { level: 'ERROR', code: 'S', message: String(text || '') };
  return { level: m[1], code: m[2], message: m[3] };
}

function idLine(t) {
  return (t.harness || '—') + ' / ' + (t.provider || '—') + ' / ' + (t.model || '—');
}

async function load() {
  try {
    const [boot, prov] = await Promise.all([
      get('/api/bootstrap'),
      get('/api/providers').catch(() => ({ providers: [] })),
    ]);
    if (!alive()) return;
    model.boot = boot;
    model.providers = prov.providers || boot.providers || [];
    model.loading = false;
    model.error = null;
    syncDefaults();
    setState({ boot }, 'boot:refresh');
  } catch (err) {
    if (!alive()) return;
    model.loading = false;
    if (!model.boot) model.error = err;
    else toast('刷新数据失败：' + err.message, 'bad');
  }
}

async function refresh() {
  await load();
  if (!alive()) return;
  render();
}

// ---------------------------------------------------------------- 动作
async function doExport() {
  if (model.exporting) return;
  const wfId = model.exportWfId;
  if (!wfId) { toast('请先选择要导出的工作流', 'warn'); return; }
  model.exporting = true;
  model.exported = null;
  render();
  try {
    const body = { git: !!model.exportGit };
    const name = (model.exportName || '').trim();
    if (name) body.name = name;
    const res = await post('/api/workflows/' + encodeURIComponent(wfId) + '/export', body, { timeout: 120000 });
    if (!alive()) return;
    model.exporting = false;
    model.exported = res;
    model.step = 2;
    toast('已导出 ' + (res.files || 0) + ' 个文件并打包 zip', 'ok');
    await load();
    if (!alive()) return;
    render();
  } catch (err) {
    if (!alive()) return;
    model.exporting = false;
    render();
    toast(err.message, 'bad', { title: '导出失败' });
  } finally {
    if (model.exporting) {
      model.exporting = false;
      if (alive()) render();
    }
  }
}

function pickFile() {
  const input = host ? host.querySelector('#shareFile') : null;
  if (input) input.click();
}

async function uploadFile(file) {
  if (!file || model.uploading) return;
  if (!/\.zip$/i.test(file.name)) { toast('请选择 .zip 分享包', 'bad'); return; }
  if (file.size > MAX_UPLOAD) { toast('文件超过 20 MiB 上限', 'bad'); return; }
  model.uploading = true;
  model.upload = null;
  render();
  try {
    const dataUrl = await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = () => reject(new Error('读取文件失败'));
      reader.readAsDataURL(file);
    });
    if (!alive()) return;
    const base64 = String(dataUrl).split(',')[1] || '';
    const res = await post('/api/imports/upload', { filename: file.name, data_base64: base64 }, { timeout: 120000 });
    if (!alive()) return;
    model.uploading = false;
    model.upload = res;
    toast('已上传并解包：' + (res.filename || file.name), 'ok');
    model.packagePath = res.path || '';
    model.step = 3;
    model.report = null;
    model.inspectError = null;
    model.installed = null;
    render();
    await load();
    if (!alive()) return;
    render();
    await inspect(false);
  } catch (err) {
    if (!alive()) return;
    model.uploading = false;
    render();
    toast(err.message, 'bad', { title: '上传失败' });
  } finally {
    if (model.uploading) {
      model.uploading = false;
      if (alive()) render();
    }
  }
}

async function usePackage(path, trial) {
  const p = String(path || '').trim();
  if (!p) { toast('请先上传或选择一个分享包', 'warn'); return; }
  model.packagePath = p;
  model.step = 3;
  model.installed = null;
  render();
  await inspect(!!trial);
}

async function inspect(trial) {
  if (model.inspecting) return;
  const path = String(model.packagePath || '').trim();
  if (!path) { toast('请先上传或选择一个分享包', 'warn'); return; }
  if (!model.bindingId) {
    const binds = model.boot ? model.boot.bindings || [] : [];
    if (binds[0]) model.bindingId = binds[0].id;
  }
  model.step = 3;
  model.inspecting = true;
  model.inspectTrial = !!trial;
  model.inspectError = null;
  model.report = null;
  render();
  try {
    const body = { path, trial: !!trial };
    if (model.bindingId) body.binding_id = model.bindingId;
    const res = await post('/api/imports/inspect', body, { timeout: 180000 });
    if (!alive()) return;
    model.inspecting = false;
    model.report = res;
    model.installed = null;
    render();
    toast(trial ? '体检与只读试跑完成' : '导入体检完成', res.report && res.report.ok ? 'ok' : 'warn');
  } catch (err) {
    if (!alive()) return;
    model.inspecting = false;
    model.inspectError = err;
    render();
    toast(err.message, 'bad', { title: '体检失败' });
  } finally {
    if (model.inspecting) {
      model.inspecting = false;
      if (alive()) render();
    }
  }
}

async function installPackage() {
  if (model.installing || !model.report) return;
  const path = model.packagePath;
  const report = model.report.report || {};
  const ok = await confirmDialog({
    title: '安装到工作流库',
    message: '将把这份分享包复制进工作流库并登记为新工作流，之后可以在画布编辑、绑定与运行。不会改写原分享包，也不会改动本机绑定。',
    detail: '来源：' + path + '\n工作流 id：' + (report.workflow_id || '（同名会自动加后缀）'),
    confirmLabel: '确认安装',
  });
  if (!ok || !alive()) return;
  model.installing = true;
  render();
  try {
    const out = await post('/api/imports/install', { path }, { timeout: 120000 });
    if (!alive()) return;
    model.installing = false;
    model.installed = out;
    toast('已安装为工作流：' + out.id, 'ok');
    await load();
    if (!alive()) return;
    render();
    openInstalledModal(out);
  } catch (err) {
    if (!alive()) return;
    model.installing = false;
    render();
    toast(err.message, 'bad', { title: '安装失败' });
  } finally {
    if (model.installing) {
      model.installing = false;
      if (alive()) render();
    }
  }
}

async function applyRecommendedBinding() {
  const res = model.report;
  const report = res ? res.report || {} : {};
  const bd = report.binding_diff || {};
  const bindingId = (res && res.binding_id) || model.bindingId;
  if (!bd.new_text || !bindingId) { toast('没有可应用的绑定候选', 'warn'); return; }
  const changed = (bd.changed_roles || []).join('、') || '推荐角色';
  const ok = await confirmDialog({
    title: '应用推荐绑定（需审批）',
    message: '将生成一条 binding.apply_update 待审批命令，把推荐绑定应用到本机绑定「' + bindingId + '」。批准前不会改写任何文件。',
    detail: '改动角色：' + changed + '\n当前 revision：' + (bd.current_sha256 || '—'),
    confirmLabel: '生成待审批命令',
  });
  if (!ok || !alive()) return;
  try {
    const out = await post('/api/bindings/' + encodeURIComponent(bindingId) + '/apply', {
      new_text: bd.new_text, reason: '采用导入体检推荐绑定',
    });
    if (!alive()) return;
    showProposal(out, '应用推荐绑定（L2 审批）', bindingId);
    load();
  } catch (err) {
    toast(err.message, 'bad', { title: '生成审批命令失败' });
  }
}

async function planSwitch() {
  const mig = model.mig;
  if (mig.planning) return;
  if (!mig.bindingId || !mig.role || !mig.provider) { toast('请选择本机绑定、角色与目标 provider', 'warn'); return; }
  mig.planning = true;
  mig.planError = null;
  mig.plan = null;
  mig.applied = null;
  render();
  try {
    const out = await post('/api/providers/switch', {
      binding_id: mig.bindingId,
      role: mig.role,
      to_provider: mig.provider,
      reason: (mig.reason || '').trim() || 'Workbench 迁移改绑',
    });
    if (!alive()) return;
    mig.planning = false;
    mig.plan = out;
    render();
    const blocked = out.plan && out.plan.blocked;
    toast(blocked ? '改绑计划已生成：目标未过四道闸，已拦截' : '改绑计划已生成', blocked ? 'warn' : 'ok');
  } catch (err) {
    if (!alive()) return;
    mig.planning = false;
    mig.plan = null;
    mig.planError = err;
    render();
    toast(err.message, 'bad', { title: '生成改绑计划失败' });
  } finally {
    if (mig.planning) {
      mig.planning = false;
      if (alive()) render();
    }
  }
}

async function applySwitch() {
  const mig = model.mig;
  const plan = mig.plan && mig.plan.plan;
  if (!plan || plan.blocked || !plan.new_text || mig.applying) return;
  const ok = await confirmDialog({
    title: '发起改绑命令（需审批）',
    message: '将把角色「' + plan.role + '」改绑到 ' + idLine(plan.to || {}) + '。只生成一条待审批的 binding.apply_update 命令，批准并执行后才会写盘。',
    detail: '从：' + idLine(plan.from || {}) + '\n到：' + idLine(plan.to || {}) + '\n原因：' + (plan.reason || mig.reason || '') + '\n当前 revision：' + (plan.current_sha256 || '—'),
    confirmLabel: '生成待审批命令',
  });
  if (!ok || !alive()) return;
  mig.applying = true;
  render();
  try {
    const out = await post('/api/bindings/' + encodeURIComponent(mig.bindingId) + '/apply', {
      new_text: plan.new_text, reason: plan.reason || mig.reason || 'Workbench 迁移改绑',
    });
    if (!alive()) return;
    mig.applying = false;
    mig.applied = out;
    render();
    showProposal(out, '跨 harness 改绑（L2 审批）', mig.bindingId);
    load();
  } catch (err) {
    if (!alive()) return;
    mig.applying = false;
    render();
    toast(err.message, 'bad', { title: '发起改绑失败' });
  } finally {
    if (mig.applying) {
      mig.applying = false;
      if (alive()) render();
    }
  }
}

function openInstalledModal(out) {
  openModal({
    kicker: '已安装到工作流库',
    title: (out.identity && out.identity.name) || out.id,
    subtitle: '工作流已通过十项校验并写入工作流库，可以继续编辑、绑定或运行',
    size: 'lg',
    body: html`
      <div class="flex-col gap-3">
        ${callout({ toneName: 'ok', title: '安装完成', text: '分享包已复制到工作流库并登记为新工作流；原分享包与本机绑定都没有被改动。' })}
        ${kv([
          ['工作流 id', html`<span class="mono">${out.id}</span>`],
          ['名称', (out.identity && out.identity.name) || '—'],
          ['版本', (out.identity && out.identity.version) || '—'],
          ['节点数', out.node_count !== undefined ? String(out.node_count) : '—'],
          ['路径', html`<span class="mono">${out.path || '—'}</span>`],
        ])}
      </div>`,
    actions: [
      { id: 'later', label: '留在本页', kind: 'ghost' },
      { id: 'open', label: '打开工作流画布', kind: 'primary', icon: 'workflow', onClick: () => { navigate('/workflows/' + encodeURIComponent(out.id)); } },
    ],
    onMount: (api) => { bindCopy(api.body); },
  });
}

function showProposal(out, title, bindingId) {
  const p = (out && out.proposal) || {};
  const cmd = p.command || {};
  const appr = p.approval || {};
  openModal({
    kicker: '待人类审批',
    title,
    subtitle: '命令已进入审批收件箱，批准并执行后才会写盘',
    size: 'lg',
    body: html`
      <div class="flex-col gap-3">
        ${callout({ toneName: 'info', title: '这一步还没有生效', text: '平台只生成了「提议 → 审批」记录，不会直接改写本机绑定。请到审批收件箱核对 action_hash 与 revision 后由人类批准。' })}
        ${kv([
          ['本机绑定', bindingId || (out && out.binding_id) || '—'],
          ['命令类型', cmd.type ? badge(cmd.type, 'mono') : '—'],
          ['命令 ID', cmd.command_id ? copyable(cmd.command_id) : '—'],
          ['审批 ID', appr.approval_id ? copyable(appr.approval_id) : '—'],
          ['审批状态', appr.state ? stateBadge(appr.state) : '—'],
          ['action_hash', appr.action_hash ? copyable(appr.action_hash) : '—'],
          ['绑定 revision', appr.expected_revision ? copyable(appr.expected_revision) : '—'],
          ['原因', p.reason || '—'],
        ])}
      </div>`,
    actions: [
      { id: 'later', label: '留在本页', kind: 'ghost' },
      { id: 'approvals', label: '去审批收件箱', kind: 'primary', icon: 'shield-check', onClick: () => { navigate('/approvals'); } },
    ],
    onMount: (api) => { bindCopy(api.body); },
  });
}

// ---------------------------------------------------------------- 渲染
function render() {
  if (!host) return;
  if (model.loading) { host.innerHTML = String(loadingBox('正在加载分享与导入数据…')); return; }
  if (model.error && !model.boot) { host.innerHTML = String(errorBox(model.error, { title: '加载失败', retry: true })); return; }
  syncDefaults();
  syncMig();
  host.innerHTML = String(html`
    <div class="share-page">
      ${callout({
        toneName: 'info', ico: 'lock', title: '安全边界',
        text: '分享包不含密钥与绝对路径：导出时剥离 harness 与路径、扫描密钥样式串并复核十项校验。安装会把包复制进工作流库；应用推荐绑定与改绑只生成待审批命令，全程留痕，批准前不写盘。',
      })}
      <ol class="share-steps" aria-label="分享向导步骤">
        ${STEPS.map((s) => stepButton(s))}
      </ol>
      ${model.error ? html`<div class="mt-3">${callout({ toneName: 'warn', title: '列表刷新失败', text: model.error.message || String(model.error) })}</div>` : ''}
      ${exportBanner() ? html`<div class="mt-3">${exportBanner()}</div>` : ''}
      <section class="share-stage card">
        <div class="share-stage-body">
          ${model.step === 1 ? stepExport() : model.step === 2 ? stepPackage() : stepInspect()}
        </div>
      </section>
      <section class="section mt-6">${migrationHtml()}</section>
    </div>`);
}

function stepButton(s) {
  const current = model.step === s.n;
  const done = (s.n === 1 && (model.exported || model.step > 1)) || (s.n === 2 && !!model.packagePath && model.step > 2);
  const locked = s.n === 3 && !model.packagePath;
  return html`
    <li class="share-step-item">
      <button type="button" class="share-step${current ? ' is-current' : ''}${done ? ' is-done' : ''}" data-act="step" data-step="${s.n}"
        ${locked ? 'disabled' : ''} aria-current="${current ? 'step' : 'false'}" title="${locked ? '先上传或选择一个分享包' : s.sub}">
        <span class="share-step-num">${done && !current ? icon('check', 13) : s.n}</span>
        <span class="share-step-main">
          <span class="share-step-title">${s.title}</span>
          <span class="share-step-sub">${s.sub}</span>
        </span>
      </button>
    </li>`;
}

function exportBanner() {
  const ex = model.exported;
  if (!ex || model.step === 1) return '';
  return callout({
    toneName: 'ok',
    title: '已导出分享包：' + (ex.workflow_id || '') + ' · ' + (ex.files || 0) + ' 个文件（zip 内 ' + (ex.zip_files === undefined ? '—' : ex.zip_files) + ' 个）',
    text: html`<span class="mono">${shortId(ex.workflow_hash || '', 28)}</span>`,
    actions: html`
      ${ex.download_url ? html`<a class="btn btn-primary btn-sm" href="${ex.download_url}" download>${icon('download', 13)}下载 zip</a>` : ''}
      <button type="button" class="btn btn-sm" data-act="inspect-export" data-path="${ex.export_dir || ex.out || ''}">${icon('shield-check', 13)}体检这个导出包</button>
      <button type="button" class="btn btn-sm btn-ghost" data-act="step" data-step="1">${icon('chevron-left', 13)}回到导出</button>`,
  });
}

function stepExport() {
  const wfs = (model.boot && model.boot.workflows) || [];
  const exportsList = (model.boot && model.boot.exports) || [];
  return html`
    <div class="share-grid">
      <div class="share-col">
        ${sectionHead('① 选择要导出的工作流', html`<span class="hint">${wfs.length} 个工作流</span>`)}
        ${wfs.length ? html`
          <div class="share-wf-grid" role="radiogroup" aria-label="选择要导出的工作流">
            ${wfs.map((w) => workflowCard(w))}
          </div>
          <div class="card card-body share-export-form mt-4">
            <div class="form-grid">
              <label class="field">
                <span class="label">备注 / 导出目录名（可选）</span>
                <input class="input mono" id="shareExportName" value="${model.exportName}" placeholder="自动生成，如 plan-share" maxlength="52" spellcheck="false" autocomplete="off">
              </label>
              <div class="field">
                <span class="label">导出说明</span>
                <div class="hint share-export-tip">导出会剥离 harness 与绝对路径、扫描密钥样式串，复核十项校验后打包 zip。</div>
              </div>
            </div>
            <div class="toolbar mt-3">
              <label class="check"><input type="checkbox" id="shareExportGit" ${model.exportGit ? 'checked' : ''}><span>在分享包里 git init + tag（需要 identity.version）</span></label>
              <span class="spacer"></span>
              <button type="button" class="btn btn-primary" data-act="export" ${model.exporting ? 'disabled' : ''}>
                ${model.exporting ? html`<span class="spinner"></span>正在打包…` : html`${icon('download', 14)}导出并打包 zip`}
              </button>
            </div>
          </div>` : emptyState({
            ico: 'workflow',
            title: '还没有可导出的工作流',
            sub: '可以到工作流页新建，或直接到第 ② 步导入一个分享包。',
            small: true,
            actions: html`<button type="button" class="btn btn-sm" data-act="goto-workflows">${icon('workflow', 13)}打开工作流</button><button type="button" class="btn btn-sm" data-act="step" data-step="2">${icon('upload', 13)}去导入分享包</button>`,
          })}
        ${model.exported ? html`<div class="mt-4">${exportResultHtml(model.exported)}</div>` : ''}
      </div>
      <aside class="share-col share-side">
        ${sectionHead('已导出', exportsList.length + ' 个')}
        ${exportsList.length ? html`
          <div class="list share-export-list">
            ${exportsList.map((e) => exportRow(e))}
          </div>` : emptyState({ ico: 'download', title: '还没有导出包', sub: '选一个工作流导出后，分享包会出现在这里。', small: true })}
      </aside>
    </div>`;
}

function workflowCard(w) {
  const selected = model.exportWfId === w.id;
  return html`
    <button type="button" role="radio" aria-checked="${selected ? 'true' : 'false'}" class="card click share-wf-card${selected ? ' selected' : ''}" data-act="pick-workflow" data-id="${w.id}">
      <span class="share-wf-radio">${icon('circle-dot', 15)}</span>
      <span class="share-wf-main">
        <span class="share-wf-title">${w.name || w.id}</span>
        <span class="share-wf-id mono">${w.id}</span>
        <span class="share-wf-sub">${w.node_count !== undefined ? w.node_count + ' 个节点' : ''}${w.identity && w.identity.version ? ' · v' + w.identity.version : ''}</span>
      </span>
    </button>`;
}

function exportResultHtml(ex) {
  return html`
    <div class="card share-export-result">
      <header class="card-head">
        <div class="card-head-main">
          <div class="card-kicker">导出完成</div>
          <div class="card-title">${icon('check', 15)}${ex.workflow_id || '分享包'} ${badge((ex.files || 0) + ' 个文件', 'ok')}</div>
          <div class="card-sub mono truncate" title="${ex.export_dir || ex.out || ''}">${ex.export_dir || ex.out || ''}</div>
        </div>
      </header>
      <div class="card-body">
        ${kv([
          ['workflow_hash', ex.workflow_hash ? copyable(ex.workflow_hash, shortId(ex.workflow_hash, 30)) : '—'],
          ['zip 内文件', (ex.zip_files === undefined ? '—' : String(ex.zip_files)) + ' 个'],
          ['git tag', ex.git ? badge('已初始化', 'ok') : badge('未启用', '')],
        ])}
      </div>
      <footer class="card-foot">
        ${ex.download_url ? html`<a class="btn btn-primary btn-sm" href="${ex.download_url}" download>${icon('download', 13)}下载 zip</a>` : html`<span class="hint">服务端没有返回下载地址</span>`}
        <button type="button" class="btn btn-sm" data-act="inspect-export" data-path="${ex.export_dir || ex.out || ''}">${icon('shield-check', 13)}体检这个导出包</button>
        <span class="spacer"></span>
        <button type="button" class="btn btn-sm" data-act="step" data-step="2">${icon('arrow-right', 13)}下一步：上传或选择包</button>
      </footer>
    </div>`;
}

function exportRow(e) {
  return html`
    <div class="list-item share-export-row">
      <div class="list-item-main">
        <div class="list-title">${e.name}</div>
        <div class="list-sub" title="${fmtTime(e.exported_at)}">${e.workflow_id || '—'} · ${fmtRelative(e.exported_at)} · ${fmtBytes(e.size_bytes)}${e.format ? ' · ' + e.format : ''}</div>
      </div>
      <div class="right">
        ${e.download_url ? html`<a class="btn btn-xs" href="${e.download_url}" download title="下载 zip">${icon('download', 12)}下载</a>` : ''}
        <button type="button" class="btn btn-xs" data-act="inspect-export" data-path="${e.path}" title="用这个导出包直接体检">${icon('shield-check', 12)}体检</button>
      </div>
    </div>`;
}

function stepPackage() {
  const importsList = (model.boot && model.boot.imports) || [];
  return html`
    <div class="share-grid">
      <div class="share-col">
        ${sectionHead('② 上传或选择分享包', html`<span class="hint">.zip，最大 20 MiB</span>`)}
        <div class="share-drop" id="shareDrop" role="button" tabindex="0" data-act="pick-file" aria-label="拖入或点击选择 .zip 分享包">
          <div class="share-drop-ico">${icon('upload', 22)}</div>
          <div class="share-drop-title">${model.uploading ? '正在上传并解包…' : '把 .zip 分享包拖到这里，或点击选择文件'}</div>
          <div class="hint">上传后在服务端解包并拒绝路径穿越；只上传，不会自动安装</div>
        </div>
        <input type="file" id="shareFile" class="hidden" accept=".zip,application/zip">
        ${model.uploading ? html`<div class="mt-3">${loadingBox('正在上传并解包分享包…')}</div>` : ''}
        ${model.upload ? html`<div class="mt-3">${callout({
          toneName: 'ok', title: '已上传并解包：' + (model.upload.filename || ''),
          text: html`<span class="mono break">${model.upload.path}</span>`,
        })}</div>` : ''}
        <div class="card card-body mt-4">
          <div class="label">或者使用已有路径</div>
          <div class="share-path-row mt-2">
            <input class="input mono grow" id="sharePathInput" value="${model.packagePath}" placeholder="上传后的目录，或本机分享包目录路径" spellcheck="false" autocomplete="off">
            <button type="button" class="btn btn-primary" data-act="use-path">${icon('arrow-right', 14)}下一步：体检</button>
          </div>
          <div class="hint mt-2">也可以回到第 ① 步，在「已导出」里直接点「体检」用刚导出的包。</div>
        </div>
      </div>
      <aside class="share-col share-side">
        ${sectionHead('已上传 / 历史导入', importsList.length + ' 个')}
        ${importsList.length ? html`
          <div class="list share-import-list">
            ${importsList.map((im) => html`
              <div class="list-item share-import-row">
                <div class="list-item-main">
                  <div class="list-title">${im.name || im.id}</div>
                  <div class="list-sub" title="${im.path || ''}">${im.id} · ${fmtRelative(im.modified_at)}</div>
                </div>
                <div class="right">
                  <button type="button" class="btn btn-xs" data-act="pick-import" data-id="${im.id}">${icon('check', 12)}体检这个</button>
                </div>
              </div>`)}
          </div>` : emptyState({ ico: 'inbox', title: '还没有上传过分享包', sub: '把同事发来的 .zip 拖到左边，或填一个本机路径。', small: true })}
      </aside>
    </div>`;
}

function stepInspect() {
  const bindings = (model.boot && model.boot.bindings) || [];
  const res = model.report;
  return html`
    <div class="share-inspect">
      <div class="card card-body share-pkg-bar">
        <div class="share-pkg-main">
          <div class="label">当前分享包</div>
          <div class="mt-1">${copyable(model.packagePath, shortId(model.packagePath, 30))}</div>
        </div>
        <label class="field share-bind-field">
          <span class="label">体检用本机绑定</span>
          <select class="select" id="shareBinding" ${bindings.length ? '' : 'disabled'}>
            ${bindings.length ? bindings.map((b) => html`<option value="${b.id}" ${b.id === model.bindingId ? 'selected' : ''}>${b.id}</option>`) : html`<option value="">没有本机绑定</option>`}
          </select>
        </label>
        <div class="toolbar">
          <button type="button" class="btn" data-act="inspect" ${model.inspecting ? 'disabled' : ''}>${icon('shield-check', 14)}${res ? '重新体检' : '开始体检'}</button>
          <button type="button" class="btn btn-primary" data-act="trial" ${model.inspecting ? 'disabled' : ''}>${icon('play', 14)}体检 + 只读试跑</button>
        </div>
      </div>
      ${model.inspecting ? html`<div class="mt-4">${loadingBox('正在体检分享包' + (model.inspectTrial ? '并只读试跑…' : '…'))}</div>` : ''}
      ${model.inspectError ? html`<div class="mt-4">${errorBox(model.inspectError, { title: '体检失败', retry: true })}</div>` : ''}
      ${!model.inspecting && !model.inspectError && !res ? html`<div class="mt-4">${emptyState({
        ico: 'shield-check',
        title: '还没有体检报告',
        sub: '「开始体检」会核对十项校验、本机能力三态与推荐绑定差异；「体检 + 只读试跑」会额外在隔离目录只读跑通第一个阶段。',
        actions: html`<button type="button" class="btn btn-primary btn-sm" data-act="inspect">${icon('shield-check', 14)}开始体检</button><button type="button" class="btn btn-sm" data-act="step" data-step="2">${icon('chevron-left', 14)}回到第 ② 步</button>`,
      })}</div>` : ''}
      ${res && !model.inspecting ? html`<div class="mt-4">${reportHtml(res)}</div>` : ''}
      ${model.installed ? html`<div class="mt-4">${installedHtml(model.installed)}</div>` : ''}
    </div>`;
}

function validationBlock(validation) {
  if (validation.source !== 'flowpkg.validate') {
    return html`
      <section class="share-rep-sec">
        ${sectionHead('十项校验')}
        ${callout({ toneName: 'info', title: '这个导入对象没有走十项校验', text: '只有带 flow.json 的包目录才跑十项校验；单文件 flow.platform.toml 只做能力体检。' })}
      </section>`;
  }
  const findings = (validation.findings || []).map(parseFinding);
  const byCode = new Map();
  for (const f of findings) {
    if (!byCode.has(f.code)) byCode.set(f.code, []);
    byCode.get(f.code).push(f);
  }
  let failedCount = 0;
  const rows = TEN_CHECKS.map(([code, title]) => {
    const items = byCode.get(code) || [];
    const errors = items.filter((f) => f.level !== 'WARN');
    const failed = errors.length > 0;
    if (failed) failedCount += 1;
    return checkRow(code, title, items, failed);
  });
  const extras = [...byCode.keys()].filter((code) => !TEN_CHECKS.some(([c]) => c === code)).map((code) => {
    const items = byCode.get(code) || [];
    const failed = items.some((f) => f.level !== 'WARN');
    if (failed) failedCount += 1;
    return checkRow(code, code === 'S' ? '包结构（flow.json / meta.json / 不允许符号链接）' : '其他校验项 ' + code, items, failed);
  });
  const passed = Math.max(0, TEN_CHECKS.length - failedCount);
  return html`
    <section class="share-rep-sec">
      ${sectionHead('十项校验', html`${failedCount ? badge(failedCount + ' 项未通过', 'bad') : badge(passed + ' / ' + TEN_CHECKS.length + ' 项通过', 'ok')}`)}
      <ol class="share-checks">
        ${rows}
        ${extras}
      </ol>
      ${validation.ok === false ? callout({ toneName: 'bad', title: '包校验未通过', text: '有 ERROR 级别校验项未通过，导入安装会被后端拒绝；请先修正分享包再体检。' }) : ''}
    </section>`;
}

function checkRow(code, title, items, failed) {
  const warns = items.filter((f) => f.level === 'WARN');
  return html`
    <li class="share-check ${failed ? 'is-bad' : 'is-ok'}">
      <span class="share-check-code mono">${code}</span>
      <span class="share-check-ico">${icon(failed ? 'x' : 'check', 13)}</span>
      <div class="share-check-main">
        <div class="share-check-title">
          <span>${title}</span>
          ${failed ? stateBadge('failed') : warns.length ? stateBadge('partial') : stateBadge('passed')}
        </div>
        ${items.length ? html`<ul class="share-check-msgs">${items.map((f) => html`<li class="${f.level === 'WARN' ? 'warn' : ''}">${f.message}</li>`)}</ul>` : ''}
      </div>
    </li>`;
}

function rolesBlock(roles) {
  if (!roles.length) {
    return html`<section class="share-rep-sec">${sectionHead('角色能力体检')}${callout({ toneName: 'info', title: '包里没有可体检的角色', text: 'flow.json 的 roles 为空或读不动；请检查分享包内容。' })}</section>`;
  }
  return html`
    <section class="share-rep-sec">
      ${sectionHead('角色能力体检', html`<span class="hint">${roles.length} 个角色 · pass / compensated / rejected 三态</span>`)}
      <div class="share-role-list">
        ${roles.map((r) => {
          const rec = r.recommended;
          const needs = r.needs || [];
          return html`
            <div class="share-role ${r.status === 'rejected' ? 'is-bad' : r.status === 'compensated' ? 'is-warn' : 'is-ok'}">
              <div class="share-role-head">
                <span class="mono strong">${r.role}</span>
                <span class="chip-row">${needs.length ? needs.map((n) => html`<span class="chip share-need">${n}</span>`) : html`<span class="hint">无能力需求</span>`}</span>
                <span class="right">${stateBadge(ROLE_STATE[r.status] || r.status || 'unknown')}</span>
              </div>
              ${r.detail ? html`<div class="share-role-detail">${r.detail}</div>` : ''}
              ${r.compensation ? html`<div class="hint">补偿方式：${r.compensation}</div>` : ''}
              <div class="share-role-rec">
                <span class="hint">本机推荐：</span>
                ${rec ? html`<span class="badge mono">${rec.harness}</span><span class="badge mono">${rec.provider}</span><span class="badge mono">${rec.model || '默认模型'}</span>` : html`<span class="hint">${r.recommend_reason || '本机没有可用 provider'}</span>`}
              </div>
            </div>`;
        })}
      </div>
    </section>`;
}

function providersBlock(list) {
  return html`
    <section class="share-rep-sec">
      ${sectionHead('本机 Provider 候选', html`<span class="hint">只有四道闸全过的 provider 会进入推荐</span>`)}
      ${list.length ? html`
        <div class="share-cand-list">
          ${list.map((p) => {
            const missing = p.missing_gates || [];
            const ident = p.identity || {};
            return html`
              <div class="share-cand">
                <span class="share-cand-id"><span class="mono strong">${p.harness}</span> / <span class="mono">${p.provider}</span>${ident.model ? html`<span class="hint"> · ${ident.model}</span>` : ''}</span>
                <span class="right">
                  ${p.gates_ok ? stateBadge('verified') : stateBadge('unverified')}
                  ${missing.length ? html`<span class="hint">缺：${missing.map((g) => GATE_LABELS[g] || g).join('、')}</span>` : ''}
                </span>
              </div>`;
          })}
        </div>` : callout({ toneName: 'info', title: '本机没有 provider 档案', text: '可以到「Provider 与四道闸」页探测模型并保存档案。' })}
    </section>`;
}

function bindingDiffBlock(bd, res) {
  if (!bd || bd.diff == null) {
    return html`
      <section class="share-rep-sec">
        ${sectionHead('推荐绑定差异')}
        ${callout({ toneName: 'info', ico: 'git-branch', title: '没有可展示的绑定差异', text: (bd && bd.reason) || '体检没有给出推荐绑定。' })}
      </section>`;
  }
  const changed = bd.changed_roles || [];
  const canApply = !!(bd.new_text && res.binding_id);
  return html`
    <section class="share-rep-sec">
      ${sectionHead('推荐绑定差异（只展示，不落盘）', html`<span class="hint">${changed.length ? '改动角色：' + changed.join('、') : '与当前绑定一致'}</span>`)}
      ${diffHtml(bd.diff)}
      ${bd.current_sha256 ? html`<div class="hint mt-2">当前绑定 revision：<span class="mono">${bd.current_sha256}</span></div>` : ''}
      <div class="toolbar mt-3">
        <button type="button" class="btn btn-sm" data-act="apply-binding" ${canApply ? '' : 'disabled'}>${icon('shield-check', 13)}应用推荐绑定（需审批）</button>
        <span class="hint">${canApply ? '只会生成一条待审批命令，不会立刻写盘；由人类在审批收件箱批准后才改写本机绑定。' : '没有可应用的绑定候选（未选绑定或内容无变化）。'}</span>
      </div>
    </section>`;
}

function trialBlock(trial) {
  if (!trial) return '';
  if (trial.ok) {
    const arts = trial.artifact_ids || [];
    return html`
      <section class="share-rep-sec">
        ${sectionHead('只读试跑')}
        ${callout({
          toneName: 'ok', title: '只读试跑通过',
          text: html`
            只读跑通了第一个阶段，不会安装包，也不会改写工作流库。
            <div class="mt-1 hint">${trial.stage_id ? '阶段 ' + trial.stage_id : ''}${trial.simulated ? ' · 内置演练器模拟，不代表真实模型能力' : ''}${arts.length ? ' · 产出 ' + arts.length + ' 个产物' : ''}</div>`,
        })}
      </section>`;
  }
  return html`
    <section class="share-rep-sec">
      ${sectionHead('只读试跑')}
      ${callout({
        toneName: 'bad', title: '只读试跑失败',
        text: html`
          ${trial.failure ? html`<div>失败分类：${badge(trial.failure, 'mono')} ${trial.failure_message || ''}</div>` : ''}
          ${trial.next_step ? html`<div class="mt-1">下一步：${trial.next_step}</div>` : ''}`,
      })}
    </section>`;
}

function reportHtml(res) {
  const report = res.report || {};
  const validation = report.validation || {};
  const roles = report.roles || [];
  const notes = report.notes || [];
  const canInstall = validation.ok !== false;
  const rejected = roles.filter((r) => r.status === 'rejected');
  return html`
    <div class="share-report">
      <div class="card">
        <header class="card-head">
          <div class="card-head-main">
            <div class="card-kicker">导入体检报告</div>
            <div class="card-title">
              <span>${report.workflow_id || '导入包'}</span>
              ${report.ok ? stateBadge('passed') : stateBadge('failed')}
              ${validation.ok === true ? badge('十项校验通过', 'ok') : validation.ok === false ? badge('十项校验未通过', 'bad') : badge('未做包校验', '')}
            </div>
            <div class="card-sub mono truncate" title="${res.path || report.pkg || ''}">${res.path || report.pkg || ''}</div>
          </div>
          <div class="share-rep-bind">
            <span class="hint">体检绑定</span>
            <span class="badge mono">${res.binding_id || '—'}</span>
          </div>
        </header>
        <div class="card-body flex-col gap-4">
          ${validationBlock(validation)}
          ${rolesBlock(roles)}
          ${providersBlock(report.providers || [])}
          ${bindingDiffBlock(report.binding_diff || {}, res)}
          ${trialBlock(res.trial)}
          ${notes.length ? callout({ toneName: 'info', title: '体检说明', text: html`<ul class="share-note-list">${notes.map((n) => html`<li>${n}</li>`)}</ul>` }) : ''}
        </div>
        <footer class="card-foot share-report-foot">
          <div class="share-install-note">
            ${canInstall
              ? html`${icon('info', 13)}<span>安装会把分享包复制进工作流库并登记为新工作流（同名自动加后缀）；不会改本机绑定，也不会覆盖原分享包。</span>`
              : html`${icon('alert', 13)}<span>十项校验有未通过项，安装会被拒绝；先修正分享包再体检。</span>`}
            ${rejected.length ? html`<span class="share-install-warn">有 ${rejected.length} 个角色被判 rejected，安装后仍需补齐本机能力或改绑。</span>` : ''}
          </div>
          <span class="spacer"></span>
          <button type="button" class="btn btn-primary" data-act="install" ${model.installing || !canInstall ? 'disabled' : ''}>
            ${model.installing ? html`<span class="spinner"></span>正在安装…` : html`${icon('download', 14)}安装到工作流库`}
          </button>
        </footer>
      </div>
    </div>`;
}

function installedHtml(out) {
  return callout({
    toneName: 'ok',
    title: '已安装到工作流库：' + out.id,
    text: html`工作流「${(out.identity && out.identity.name) || out.id}」已写入工作流库（${out.node_count === undefined ? '—' : out.node_count} 个节点），可以到画布继续编辑、绑定或运行。`,
    actions: html`
      <button type="button" class="btn btn-primary btn-sm" data-act="open-installed" data-id="${out.id}">${icon('workflow', 13)}打开工作流画布</button>
      <button type="button" class="btn btn-sm" data-act="step" data-step="2">${icon('upload', 13)}再导一个包</button>`,
  });
}

function migrationHtml() {
  const mig = model.mig;
  const binds = (model.boot && model.boot.bindings) || [];
  const binding = binds.find((b) => b.id === mig.bindingId) || binds[0];
  const roles = binding ? Object.keys(binding.roles || {}) : [];
  const roleBind = binding && binding.roles ? binding.roles[mig.role] : null;
  const harness = roleBind ? roleBind.harness || '' : '';
  const cands = (model.providers || []).filter((p) => p.harness === harness);
  const reportRoles = (model.report && model.report.report && model.report.report.roles) || [];
  const suggestions = reportRoles.filter((r) => r.recommended && r.recommended.provider);
  const planWrap = mig.plan && mig.plan.plan;

  return html`
    <div class="share-mig">
      ${sectionHead('迁移与改绑', html`<span class="hint">先看差异，再走「提议 → 人类审批」</span>`)}
      ${binds.length ? html`
        <div class="card card-body">
          <div class="form-grid share-mig-form">
            <label class="field">
              <span class="label">本机绑定</span>
              <select class="select" id="migBinding">
                ${binds.map((b) => html`<option value="${b.id}" ${b.id === mig.bindingId ? 'selected' : ''}>${b.id}</option>`)}
              </select>
            </label>
            <label class="field">
              <span class="label">角色</span>
              <select class="select" id="migRole">
                ${roles.length ? roles.map((r) => html`<option value="${r}" ${r === mig.role ? 'selected' : ''}>${r}${binding.roles[r] && binding.roles[r].harness ? '（' + binding.roles[r].harness + '）' : ''}</option>`) : html`<option value="">这个绑定没有角色</option>`}
              </select>
            </label>
            <label class="field">
              <span class="label">目标 Provider 档案（harness ${harness || '—'}）</span>
              <select class="select" id="migProvider" ${cands.length ? '' : 'disabled'}>
                ${cands.length ? cands.map((p) => html`<option value="${p.provider}" ${p.provider === mig.provider ? 'selected' : ''}>${p.provider} · ${p.passed ? '四道闸通过' : '未验证（缺 ' + (p.missing_gates || []).length + ' 项）'}</option>`) : html`<option value="">这个 harness 没有 provider 档案</option>`}
              </select>
            </label>
            <label class="field">
              <span class="label">迁移原因（审计留痕）</span>
              <input class="input" id="migReason" value="${mig.reason}" placeholder="额度或可用性变化，按能力档案改绑" maxlength="200" autocomplete="off">
            </label>
          </div>
          ${suggestions.length ? html`
            <div class="share-mig-suggest mt-3">
              <span class="hint">带入体检推荐：</span>
              <span class="chip-row">
                ${suggestions.map((r) => html`<button type="button" class="chip chip-btn" data-act="mig-suggest" data-role="${r.role}" data-provider="${r.recommended.provider}" title="接入体检推荐：${r.role} → ${r.recommended.harness} / ${r.recommended.provider}">${r.role} → ${r.recommended.provider}</button>`)}
              </span>
            </div>` : ''}
          <div class="toolbar mt-3">
            <button type="button" class="btn btn-primary btn-sm" data-act="mig-plan" ${mig.planning || !roles.length || !cands.length ? 'disabled' : ''}>
              ${mig.planning ? html`<span class="spinner"></span>正在计算差异…` : html`${icon('git-branch', 13)}生成改绑计划`}
            </button>
            <span class="hint">计划只算 diff 与 L2 改绑命令，不直接写盘；目标只能选当前角色 harness（${harness || '—'}）下的 provider 档案。</span>
          </div>
          ${mig.planError ? html`<div class="mt-3">${errorBox(mig.planError, { title: '生成改绑计划失败' })}</div>` : ''}
          ${planWrap ? html`
            <div class="share-plan mt-4">
              <div class="share-plan-head">
                <span class="badge mono">${mig.bindingId}</span>
                <span class="chip">${planWrap.role}</span>
                <span class="badge mono">${idLine(planWrap.from || {})}</span>
                ${icon('arrow-right', 13)}
                <span class="badge ok mono">${idLine(planWrap.to || {})}</span>
                ${planWrap.blocked ? stateBadge('unverified') : stateBadge('verified')}
              </div>
              ${planWrap.blocked ? html`<div class="mt-3">${callout({
                toneName: 'warn', title: '目标未过四道闸，禁止切换',
                text: '目标缺闸：' + ((planWrap.gate_missing || []).map((g) => GATE_LABELS[g] || g).join('、') || '未知') + '。请先在 Provider 档案里补齐证据，或改选其他 provider。',
                actions: html`<button type="button" class="btn btn-sm" data-act="goto-providers">${icon('plug', 13)}去 Provider 与四道闸</button>`,
              })}</div>` : ''}
              ${planWrap.diff ? diffHtml(planWrap.diff) : html`<div class="mt-3">${callout({ toneName: 'info', title: '当前绑定与目标一致，没有差异' })}</div>`}
              <div class="hint mt-2">留痕：原因「${planWrap.reason || mig.reason}」会随审批命令记录；当前绑定 revision <span class="mono">${planWrap.current_sha256 || '—'}</span></div>
              <div class="toolbar mt-3">
                ${!planWrap.blocked ? html`<button type="button" class="btn btn-primary btn-sm" data-act="mig-apply" ${mig.applying ? 'disabled' : ''}>${mig.applying ? html`<span class="spinner"></span>正在生成…` : html`${icon('shield-check', 13)}发起改绑命令（需审批）`}</button>` : ''}
                <span class="hint">改绑不会直接生效：先生成待审批命令，人类在审批收件箱批准后才写盘。</span>
              </div>
              ${mig.applied ? html`<div class="mt-3">${callout({
                toneName: 'ok', title: '已生成待审批命令' + (mig.applied.proposal && mig.applied.proposal.approval ? '：' + (mig.applied.proposal.approval.approval_id || '') : ''),
                text: '批准前不会改写绑定文件；到审批收件箱核对 action_hash 与 revision 后批准。',
                actions: html`<button type="button" class="btn btn-sm btn-primary" data-act="goto-approvals">${icon('shield-check', 13)}去审批收件箱</button>`,
              })}</div>` : ''}
            </div>` : ''}
        </div>` : html`
        <div class="card card-body">${emptyState({ ico: 'git-branch', title: '本机还没有绑定文件', sub: '改绑计划需要一个本机绑定（platform.toml）。可以先到工作流页为工作流创建绑定。', small: true, actions: html`<button type="button" class="btn btn-sm" data-act="goto-workflows">${icon('workflow', 13)}去工作流页</button>` })}</div>`}
    </div>`;
}

// ---------------------------------------------------------------- 事件
const handlers = {
  step: (el) => {
    const step = Number(el.dataset.step);
    if (step === 3 && !model.packagePath) { toast('先上传或选择一个分享包', 'warn'); return; }
    model.step = step;
    render();
  },
  'pick-workflow': (el) => { model.exportWfId = el.dataset.id || ''; render(); },
  export: () => { doExport(); },
  'inspect-export': (el) => { usePackage(el.dataset.path || '', false); },
  'pick-file': () => { pickFile(); },
  'pick-import': (el) => {
    const im = ((model.boot && model.boot.imports) || []).find((x) => x.id === el.dataset.id);
    if (!im) { toast('找不到这个导入记录，可能已被清理', 'bad'); return; }
    usePackage(im.path, false);
  },
  'use-path': () => {
    const input = host ? host.querySelector('#sharePathInput') : null;
    const value = input ? input.value.trim() : '';
    if (!value) { toast('请先填写分享包路径', 'warn'); return; }
    usePackage(value, false);
  },
  inspect: () => { inspect(false); },
  trial: () => { inspect(true); },
  retry: () => {
    if (model.inspectError) inspect(model.inspectTrial);
    else refresh();
  },
  install: () => { installPackage(); },
  'apply-binding': () => { applyRecommendedBinding(); },
  'open-installed': (el) => { if (el.dataset.id) navigate('/workflows/' + encodeURIComponent(el.dataset.id)); },
  'goto-workflows': () => navigate('/workflows'),
  'goto-providers': () => navigate('/providers'),
  'goto-approvals': () => navigate('/approvals'),
  'mig-plan': () => { planSwitch(); },
  'mig-apply': () => { applySwitch(); },
  'mig-suggest': (el) => {
    const mig = model.mig;
    const role = el.dataset.role || '';
    const providerId = el.dataset.provider || '';
    const binds = (model.boot && model.boot.bindings) || [];
    const binding = binds.find((b) => b.id === mig.bindingId);
    const roleBind = binding && binding.roles ? binding.roles[role] : null;
    if (!roleBind) { toast('当前绑定「' + mig.bindingId + '」里没有角色 ' + role + '，请换一个绑定', 'warn'); return; }
    const cands = (model.providers || []).filter((p) => p.harness === roleBind.harness);
    if (!cands.some((p) => p.provider === providerId)) { toast('体检推荐的 ' + providerId + ' 不在 harness ' + (roleBind.harness || '—') + ' 的 provider 档案里', 'warn'); return; }
    mig.role = role;
    mig.provider = providerId;
    mig.plan = null;
    mig.planError = null;
    mig.applied = null;
    render();
  },
};

export default {
  title: '分享 / 导入 / 迁移',
  subtitle: '导出分享包 → 上传或选择包 → 体检并安装；改绑只生成待审批命令，全程留痕',
  scope: 'share',

  async render(ctx) {
    const { container, cleanup } = ctx;
    host = container;
    alive = () => !ctx.signal.aborted;
    model.exporting = false;
    model.uploading = false;
    model.inspecting = false;
    model.installing = false;
    model.mig.planning = false;
    model.mig.applying = false;

    model.boot = state.boot || model.boot;
    model.providers = (state.boot && state.boot.providers) || model.providers;
    model.loading = !model.boot;
    model.error = null;
    if (model.boot) { syncDefaults(); syncMig(); }
    render();

    cleanup(acts(container, handlers));
    cleanup(bindCopy(container));

    cleanup(listen(container, 'input', '#shareExportName', (el) => { model.exportName = el.value; }));
    cleanup(listen(container, 'change', '#shareExportGit', (el) => { model.exportGit = el.checked; }));
    cleanup(listen(container, 'input', '#sharePathInput', (el) => { model.packagePath = el.value.trim(); }));
    cleanup(listen(container, 'input', '#migReason', (el) => { model.mig.reason = el.value; }));
    cleanup(listen(container, 'change', '#shareFile', (el) => {
      const file = el.files && el.files[0];
      if (file) uploadFile(file);
      el.value = '';
    }));
    cleanup(listen(container, 'change', '#shareBinding', (el) => {
      model.bindingId = el.value;
      if (model.report) inspect(model.inspectTrial);
    }));
    cleanup(listen(container, 'change', '#migBinding', (el) => {
      const mig = model.mig;
      mig.bindingId = el.value;
      mig.role = '';
      mig.provider = '';
      mig.plan = null;
      mig.planError = null;
      mig.applied = null;
      render();
    }));
    cleanup(listen(container, 'change', '#migRole', (el) => {
      const mig = model.mig;
      mig.role = el.value;
      mig.provider = '';
      mig.plan = null;
      mig.planError = null;
      mig.applied = null;
      render();
    }));
    cleanup(listen(container, 'change', '#migProvider', (el) => {
      const mig = model.mig;
      mig.provider = el.value;
      mig.plan = null;
      mig.planError = null;
      mig.applied = null;
      render();
    }));

    // 拖拽上传
    cleanup(listen(container, 'dragover', '#shareDrop', (el, ev) => { ev.preventDefault(); el.classList.add('over'); }));
    cleanup(listen(container, 'dragleave', '#shareDrop', (el) => { el.classList.remove('over'); }));
    cleanup(listen(container, 'drop', '#shareDrop', (el, ev) => {
      ev.preventDefault();
      el.classList.remove('over');
      const file = ev.dataTransfer && ev.dataTransfer.files ? ev.dataTransfer.files[0] : null;
      if (file) uploadFile(file);
    }));
    cleanup(listen(container, 'keydown', '#shareDrop', (el, ev) => {
      if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); pickFile(); }
    }));

    // 命令面板
    cleanup(registerCommands(() => [
      { id: 'share:step1', title: '分享：回到 ① 导出分享包', group: '分享与迁移', icon: 'download', keywords: ['export', '导出', 'share'], run: () => { model.step = 1; render(); } },
      { id: 'share:step2', title: '分享：到 ② 上传或选择分享包', group: '分享与迁移', icon: 'upload', keywords: ['import', '上传', 'zip'], run: () => { model.step = 2; render(); } },
      { id: 'share:step3', title: '分享：到 ③ 体检并安装', group: '分享与迁移', icon: 'shield-check', keywords: ['inspect', 'install', '体检'], when: () => !!model.packagePath, run: () => { model.step = 3; render(); } },
      { id: 'share:inspect', title: '体检当前分享包', hint: model.packagePath || '', group: '分享与迁移', icon: 'shield-check', keywords: ['inspect', '体检'], when: () => !!model.packagePath, run: () => usePackage(model.packagePath, false) },
      { id: 'share:trial', title: '体检并只读试跑当前分享包', group: '分享与迁移', icon: 'play', keywords: ['trial', '试跑'], when: () => !!model.packagePath, run: () => usePackage(model.packagePath, true) },
      { id: 'share:refresh', title: '刷新分享与导入数据', group: '分享与迁移', icon: 'refresh', keywords: ['refresh', '刷新'], run: () => refresh() },
    ]));

    // 本页快捷键
    cleanup(bindKey('1', () => { model.step = 1; render(); }, { scope: 'share', description: '分享：回到 ① 导出分享包', group: '分享与迁移' }));
    cleanup(bindKey('2', () => { model.step = 2; render(); }, { scope: 'share', description: '分享：到 ② 上传或选择分享包', group: '分享与迁移' }));
    cleanup(bindKey('3', () => { if (model.packagePath) { model.step = 3; render(); } }, { scope: 'share', description: '分享：到 ③ 体检并安装', group: '分享与迁移' }));
    cleanup(bindKey('e', () => { if (model.step === 1) doExport(); }, { scope: 'share', description: '分享：导出所选工作流', group: '分享与迁移' }));
    cleanup(bindKey('i', () => { if (model.packagePath) usePackage(model.packagePath, false); }, { scope: 'share', description: '分享：体检当前分享包', group: '分享与迁移' }));
    cleanup(bindKey('t', () => { if (model.packagePath) usePackage(model.packagePath, true); }, { scope: 'share', description: '分享：体检并只读试跑', group: '分享与迁移' }));

    await load();
    if (!alive()) return;
    syncDefaults();
    syncMig();
    render();
  },
};
