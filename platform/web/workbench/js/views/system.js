// 系统与档案：工作区信息、运行约束、完整性巡检（事件链 + 项目基线）、harness 能力档案表、事件统计。
import { html, acts, listen } from '../core/dom.js';
import { get, post } from '../core/api.js';
import { icon } from '../core/icons.js';
import { state, setState } from '../core/state.js';
import { navigate } from '../core/router.js';
import { registerCommands } from '../core/palette.js';
import { bindKey } from '../core/keys.js';
import { toast, confirmDialog } from '../core/ui.js';
import {
  emptyState, errorBox, loadingBox, callout, kv, copyable, bindCopy, sectionHead,
} from '../core/parts.js';
import { badge, stateBadge, fmtNumber, fmtClock, shortId } from '../core/format.js';

const RULES = [
  ['事件是事实源', '所有状态变化先落到事件账本（带哈希链），页面只是投影；巡检会只读重算事件哈希链、JSONL 镜像与项目 SHA-256 清单。'],
  ['写操作走命令与审批', '页面不直接写数据库，也不直接启动 harness 进程；安装、改绑、运行、取消等写操作都先生成命令，由人类在审批收件箱批准。'],
  ['批准绑定 action_hash 与 revision', '审批记录绑定命令内容的 action_hash 与目标当前的 revision；内容或目标版本变了就失效，不会误执行。'],
  ['取消只停派发新阶段', '取消运行不会强杀已经在跑的阶段，只停止派发后续阶段与重试。'],
  ['分享包不带密钥', '导出会剥离 harness 与绝对路径并扫描密钥样式串；安装只把包复制进工作流库，不改本机绑定。'],
];

const model = {
  boot: null,
  loading: true,
  error: null,
  stats: null,
  statsError: null,
  eventsVerify: null,
  verifyError: null,
  projects: [],
  projectsError: null,
  verifies: {},
  loadedAt: '',
  busy: '',
  newProjectName: '',
};

let host = null;
let alive = () => true;

// ---------------------------------------------------------------- 数据
async function verifyProjects() {
  const list = model.projects || [];
  const entries = await Promise.all(list.map(async (p) => {
    try {
      const data = await get('/api/projects/' + encodeURIComponent(p.id) + '/verify');
      return [p.id, { ok: true, data }];
    } catch (err) {
      return [p.id, { ok: false, error: err }];
    }
  }));
  if (!alive()) return;
  const next = {};
  for (const [id, value] of entries) next[id] = value;
  model.verifies = next;
}

async function loadAll() {
  const [bootR, statsR, evR, projR] = await Promise.allSettled([
    get('/api/bootstrap'),
    get('/api/events/stats'),
    get('/api/events/verify'),
    get('/api/projects'),
  ]);
  if (!alive()) return;
  if (bootR.status === 'fulfilled') {
    model.boot = bootR.value;
    setState({ boot: bootR.value }, 'boot:refresh');
  } else if (!model.boot && state.boot) {
    model.boot = state.boot;
  } else if (!model.boot) {
    model.loading = false;
    model.error = bootR.reason;
    return;
  }
  model.stats = statsR.status === 'fulfilled' ? statsR.value : null;
  model.statsError = statsR.status === 'fulfilled' ? null : statsR.reason;
  model.eventsVerify = evR.status === 'fulfilled' ? evR.value : null;
  model.verifyError = evR.status === 'fulfilled' ? null : evR.reason;
  model.projects = projR.status === 'fulfilled' ? projR.value.projects || [] : [];
  model.projectsError = projR.status === 'fulfilled' ? null : projR.reason;
  await verifyProjects();
  if (!alive()) return;
  model.loadedAt = new Date().toISOString();
  model.loading = false;
  model.error = null;
}

// ---------------------------------------------------------------- 动作
async function recheck() {
  if (model.busy) return;
  model.busy = 'recheck';
  render();
  try {
    await loadAll();
    if (!alive()) return;
    model.busy = '';
    render();
    if (model.eventsVerify) toast(model.eventsVerify.ok ? '完整性巡检通过' : '完整性巡检发现异常', model.eventsVerify.ok ? 'ok' : 'warn');
  } finally {
    if (model.busy) {
      model.busy = '';
      if (alive()) render();
    }
  }
}

async function verifyOne(id) {
  if (!id || model.busy) return;
  model.busy = 'verify:' + id;
  render();
  try {
    const data = await get('/api/projects/' + encodeURIComponent(id) + '/verify');
    if (!alive()) return;
    model.verifies = { ...model.verifies, [id]: { ok: true, data } };
    toast(data.ok ? '项目 ' + id + ' 基线完整' : '项目 ' + id + ' 基线校验未通过', data.ok ? 'ok' : 'warn');
  } catch (err) {
    if (!alive()) return;
    model.verifies = { ...model.verifies, [id]: { ok: false, error: err } };
    toast(err.message, 'bad', { title: '校验失败' });
  } finally {
    if (model.busy) {
      model.busy = '';
      if (alive()) render();
    }
  }
}

async function rebaseline(id) {
  if (!id || model.busy) return;
  const p = (model.projects || []).find((x) => x.id === id);
  const ok = await confirmDialog({
    title: '重新基线化项目',
    message: '重新基线化会把当前工作区内容当作新基线：接受现有改动、重写项目 SHA-256 清单并刷新仓库外锚点。此前未登记的改动或篡改之后将不再被巡检发现。',
    detail: '项目：' + id + '\n路径：' + (p ? p.path : '—') + '\n当前 head：' + (p && p.head ? p.head : '—'),
    confirmLabel: '重新基线化',
    danger: true,
  });
  if (!ok || !alive()) return;
  model.busy = 'rebaseline:' + id;
  render();
  try {
    const out = await post('/api/projects/' + encodeURIComponent(id) + '/rebaseline', { confirm: true, reason: 'Workbench 人工确认重新基线化' });
    if (!alive()) return;
    const okAfter = !(out.verify && out.verify.ok === false);
    toast('已重新基线化：' + (out.baseline_commit ? String(out.baseline_commit).slice(0, 10) : id) + '，清单 ' + (out.manifest_files === undefined ? '—' : out.manifest_files) + ' 个文件', okAfter ? 'ok' : 'warn');
    model.busy = '';
    render();
    await loadAll();
    if (!alive()) return;
    render();
  } catch (err) {
    if (!alive()) return;
    model.busy = '';
    render();
    toast(err.message, 'bad', { title: '重新基线化失败' });
  } finally {
    if (model.busy) {
      model.busy = '';
      if (alive()) render();
    }
  }
}

async function createProject() {
  if (model.busy) return;
  const input = host ? host.querySelector('#sysNewProject') : null;
  const name = input ? input.value.trim() : '';
  if (!name) { toast('请先填写项目名', 'warn'); if (input) input.focus(); return; }
  const ok = await confirmDialog({
    title: '新建项目',
    message: '将创建项目目录并立即初始化 Git 基线、写入 SHA-256 清单与仓库外锚点；之后该目录的未登记改动会被完整性巡检发现。',
    detail: '项目名：' + name,
    confirmLabel: '创建项目',
  });
  if (!ok || !alive()) return;
  model.busy = 'create';
  render();
  try {
    const out = await post('/api/projects', { name });
    if (!alive()) return;
    const proj = out.project || {};
    model.busy = '';
    model.newProjectName = '';
    toast('已创建项目 ' + (proj.id || name) + '（基线 ' + (proj.baseline_commit ? String(proj.baseline_commit).slice(0, 10) : '—') + '，清单 ' + (proj.manifest_files === undefined ? '—' : proj.manifest_files) + ' 个文件）', 'ok');
    render();
    await loadAll();
    if (!alive()) return;
    render();
  } catch (err) {
    if (!alive()) return;
    model.busy = '';
    render();
    toast(err.message, 'bad', { title: '新建项目失败' });
  } finally {
    if (model.busy) {
      model.busy = '';
      if (alive()) render();
    }
  }
}

function focusNewProject() {
  const el = host ? host.querySelector('#sysNewProject') : null;
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    el.focus();
  }
}

// ---------------------------------------------------------------- 渲染
function render() {
  if (!host) return;
  if (model.loading) { host.innerHTML = String(loadingBox('正在巡检工作区与事件账本…')); return; }
  if (model.error) { host.innerHTML = String(errorBox(model.error, { title: '加载失败', retry: true })); return; }
  const boot = model.boot || {};
  host.innerHTML = String(html`
    <div class="sys-page">
      <div class="toolbar">
        <span class="hint">${model.loadedAt ? '上次巡检 ' + fmtClock(model.loadedAt) : '尚未巡检'}</span>
        <span class="spacer"></span>
        <button type="button" class="btn btn-sm" data-act="recheck" ${model.busy === 'recheck' ? 'disabled' : ''}>
          ${model.busy === 'recheck' ? html`<span class="spinner"></span>巡检中…` : html`${icon('refresh', 13)}重新巡检`}
        </button>
      </div>
      <div class="split cols-2 mt-3">
        ${workspaceCard(boot)}
        ${rulesCard()}
      </div>
      <section class="section mt-5">${integritySection()}</section>
      <section class="section mt-5">${profilesSection(boot)}</section>
      <section class="section mt-5">${statsSection()}</section>
    </div>`);
}

function workspaceCard(boot) {
  return html`
    <section class="card">
      <header class="card-head">
        <div class="card-head-main">
          <div class="card-kicker">Workspace</div>
          <div class="card-title">${icon('folder', 15)}工作区信息</div>
          <div class="card-sub">本地目录与当前操作者；点右侧图标可复制</div>
        </div>
        ${badge(boot.actor_id || '—', 'mono')}
      </header>
      <div class="card-body">
        ${kv([
          ['workspace', copyable(boot.workspace || '—')],
          ['data_dir', copyable(boot.data_dir || '—')],
          ['profiles_dir', copyable(boot.profiles_dir || '—')],
          ['repo_root', copyable(boot.repo_root || '—')],
          ['actor_id', copyable(boot.actor_id || '—')],
        ])}
        <div class="hint mt-3">页面上所有写操作都经过命令与人类审批；界面不直接写数据库，也不直接启动 harness 进程。</div>
      </div>
    </section>`;
}

function rulesCard() {
  return html`
    <section class="card">
      <header class="card-head">
        <div class="card-head-main">
          <div class="card-kicker">Operating constraints</div>
          <div class="card-title">${icon('shield-check', 15)}运行约束</div>
          <div class="card-sub">平台的关键拍板，用平实中文列在这里</div>
        </div>
      </header>
      <div class="card-body">
        <ol class="sys-rules">
          ${RULES.map(([title, text], i) => html`
            <li class="sys-rule">
              <span class="sys-rule-num">${i + 1}</span>
              <div class="sys-rule-main">
                <div class="sys-rule-title">${title}</div>
                <div class="sys-rule-text">${text}</div>
              </div>
            </li>`)}
        </ol>
      </div>
    </section>`;
}

function integritySection() {
  const projs = model.projects || [];
  return html`
    <div class="sys-integrity">
      ${sectionHead('完整性巡检', html`<span class="hint">事件哈希链 + JSONL 镜像 + 项目 Git 基线 / SHA-256 清单 / 仓库外锚点，全部只读重算</span>`)}
      ${model.verifyError ? errorBox(model.verifyError, { title: '事件账本校验失败' }) : eventsBlock(model.eventsVerify)}
      ${projectBlock(projs)}
      ${newProjectRow()}
    </div>`;
}

function eventsBlock(ev) {
  if (!ev) return '';
  const chainErrors = ev.chain_errors || [];
  const mirrorMismatch = ev.mirror_mismatch || [];
  const dup = ev.duplicate_ids || [];
  return html`
    <div class="card sys-events">
      <header class="card-head">
        <div class="card-head-main">
          <div class="card-kicker">Event ledger</div>
          <div class="card-title">
            ${icon('layers', 15)}<span>事件账本</span>
            ${ev.ok ? stateBadge('passed') : stateBadge('failed')}
            ${ev.chain_ok ? badge('哈希链通过', 'ok') : badge('哈希链断裂', 'bad')}
            ${ev.seq_monotonic ? badge('序号单调', 'ok') : badge('序号乱序', 'bad')}
          </div>
        </div>
        <div class="sys-event-badges">
          ${dup.length ? badge('重复 id ' + dup.length, 'bad') : badge('无重复 id', 'ok')}
          ${mirrorMismatch.length ? badge('镜像不一致 ' + mirrorMismatch.length, 'bad') : badge('JSONL 镜像一致', 'ok')}
          ${ev.anchor_checked ? (ev.anchor_ok ? badge('链头锚点一致', 'ok') : badge('链头锚点不一致', 'bad')) : badge('未设外部锚点', '')}
        </div>
      </header>
      <div class="card-body">
        ${kv([
          ['事件数', html`<span class="mono">${fmtNumber(ev.count)}</span>`],
          ['JSONL 镜像', html`<span class="mono">${fmtNumber(ev.mirror_count)}</span> 条`],
          ['链头', ev.chain_head ? copyable(ev.chain_head, shortId(ev.chain_head, 30)) : '—'],
          ev.anchor_checked ? ['外部锚点', html`seq ${ev.anchor_seq === undefined || ev.anchor_seq === null ? '—' : ev.anchor_seq} · ${ev.anchor_ok ? '一致' : '不一致'}${ev.anchor_error ? ' · ' + ev.anchor_error : ''}`] : null,
          ['重复 id', dup.length ? html`<span class="mono">${dup.slice(0, 6).join('、')}${dup.length > 6 ? ' 等 ' + dup.length + ' 个' : ''}</span>` : '无'],
        ])}
        ${chainErrors.length ? html`<div class="mt-3">${callout({
          toneName: 'bad', title: '哈希链错误 ' + chainErrors.length + ' 条',
          text: chainErrors.slice(0, 5).map((e) => 'seq ' + (e.seq === undefined ? '—' : e.seq) + ' · ' + (e.reason || '未知')).join('；') + (chainErrors.length > 5 ? ' …' : ''),
        })}</div>` : ''}
        ${mirrorMismatch.length ? html`<div class="mt-3">${callout({
          toneName: 'bad', title: 'JSONL 镜像不一致 ' + mirrorMismatch.length + ' 条',
          text: mirrorMismatch.slice(0, 5).map((e) => (e.seq !== undefined && e.seq !== null ? 'seq ' + e.seq : '—') + ' · ' + (e.reason || '不一致')).join('；') + (mirrorMismatch.length > 5 ? ' …' : ''),
        })}</div>` : ''}
      </div>
    </div>`;
}

function projectBlock(projs) {
  return html`
    <div class="sys-proj">
      ${sectionHead('项目基线', html`<span class="hint">${projs.length} 个项目；基线校验只读重算，不修改工作区</span>`)}
      ${model.projectsError ? errorBox(model.projectsError, { title: '项目列表加载失败' }) : projs.length ? html`
        <div class="list sys-proj-list">
          ${projs.map((p) => projectRow(p))}
        </div>` : emptyState({ ico: 'git-branch', title: '还没有项目', sub: '用下方「新建项目」创建第一个带 Git 基线与 SHA-256 清单的项目目录。', small: true })}
    </div>`;
}

function projectRow(p) {
  const entry = model.verifies ? model.verifies[p.id] : null;
  const v = entry && entry.ok ? entry.data : null;
  const vErr = entry && !entry.ok ? entry.error : null;
  const anchor = v ? (v.anchor_ok === true ? badge('锚点一致', 'ok') : v.anchor_ok === false ? badge('锚点不一致', 'bad') : badge('无外部锚点', '')) : '';
  const git = (v && v.git) || { is_repo: p.is_git, clean: p.clean, head: p.head, branch: p.branch };
  const busy = model.busy === 'verify:' + p.id || model.busy === 'rebaseline:' + p.id;
  const head = git.head || p.head || '';
  const manifestSha = (v && v.manifest_sha256) || p.manifest_sha256 || '';
  const errors = v && Array.isArray(v.errors) ? v.errors : [];
  const manifestFull = v && v.manifest_path ? v.manifest_path : '';
  const manifestLabel = manifestFull ? manifestFull.split('/').pop() : p.manifest_present ? (p.manifest_path || 'PROJECT.sha256.json') : '缺失';
  return html`
    <div class="list-item sys-proj-item${v && !v.ok ? ' is-bad' : ''}">
      <div class="sys-proj-head">
        <span class="mono strong">${p.id}</span>
        ${v ? (v.ok ? stateBadge('passed') : stateBadge('failed')) : vErr ? stateBadge('error') : stateBadge('unknown')}
        ${anchor}
        ${git.is_repo ? (git.clean === false ? badge('工作区有改动', 'warn') : badge('Git 干净', 'ok')) : badge('非 Git', 'warn')}
        ${p.branch || git.branch ? html`<span class="hint mono">${p.branch || git.branch}@${head ? head.slice(0, 8) : '—'}</span>` : ''}
        <span class="spacer"></span>
        <button type="button" class="btn btn-xs" data-act="verify-project" data-id="${p.id}" ${busy ? 'disabled' : ''}>${icon('shield-check', 12)}复核</button>
        <button type="button" class="btn btn-xs btn-danger" data-act="rebaseline" data-id="${p.id}" ${busy ? 'disabled' : ''}>${icon('refresh', 12)}重新基线化</button>
      </div>
      <div class="sys-proj-body">
        <div class="hint">路径 <span class="mono">${p.path || '—'}</span></div>
        <div class="hint">
          清单 <span class="mono" title="${manifestFull}">${manifestLabel}</span>
          ${v && v.file_count !== undefined ? html` · 文件 ${v.checked_files === undefined ? v.file_count : v.checked_files} / ${v.file_count}` : ''}
          ${manifestSha ? html` · sha256 ${copyable(manifestSha, shortId(manifestSha, 22))}` : ''}
        </div>
        ${vErr ? html`<div class="mt-2">${callout({ toneName: 'bad', title: '校验请求失败', text: vErr.message || String(vErr) })}</div>` : ''}
        ${errors.length ? html`<div class="mt-2">${callout({
          toneName: 'bad', title: '基线校验错误 ' + errors.length + ' 条',
          text: errors.slice(0, 6).join('；') + (errors.length > 6 ? ' …' : ''),
        })}</div>` : ''}
        ${git.dirty_paths && git.dirty_paths.length ? html`<div class="hint mt-1">未提交路径：<span class="mono">${git.dirty_paths.slice(0, 6).join('、')}${git.dirty_paths.length > 6 ? ' 等 ' + git.dirty_paths.length + ' 个' : ''}</span></div>` : ''}
      </div>
    </div>`;
}

function newProjectRow() {
  const busy = model.busy === 'create';
  return html`
    <div class="card card-body sys-newproj">
      <label class="field grow">
        <span class="label">新建项目</span>
        <input class="input" id="sysNewProject" value="${model.newProjectName}" placeholder="项目名，例如 demo-project" maxlength="48" autocomplete="off" spellcheck="false">
      </label>
      <button type="button" class="btn btn-primary" data-act="create-project" ${busy ? 'disabled' : ''}>
        ${busy ? html`<span class="spinner"></span>正在创建…` : html`${icon('plus', 14)}新建项目`}
      </button>
      <div class="hint sys-newproj-hint">新建会创建项目目录、初始化 Git 基线、写 SHA-256 清单与仓库外锚点；需要人类确认。</div>
    </div>`;
}

function boolCell(v) {
  return v ? badge('支持', 'ok') : badge('不支持', '');
}

function probeBadge(status) {
  if (!status) return badge('未探测', '');
  if (status === 'contract_tested') return badge('契约实测', 'ok');
  if (status === 'builtin_simulator') return badge('内置演练器', 'warn');
  return badge(status, '');
}

function profilesSection(boot) {
  const profiles = (boot && boot.harness_profiles) || [];
  const avail = new Map(((boot && boot.harnesses) || []).map((h) => [h.name, h]));
  return html`
    <div class="sys-profiles">
      ${sectionHead('Harness 能力档案', html`<span class="hint">${profiles.length} 份档案；档案只写实测过的东西，simulated 表示内置离线演练器</span>`)}
      ${profiles.length ? html`
        <div class="table-wrap">
          <table class="table sys-profile-table">
            <thead>
              <tr><th>harness</th><th>版本</th><th>headless</th><th>权限通道</th><th>原生只读</th><th>plan_review</th><th>resume</th><th>mcp</th><th>usage</th><th>探测状态</th></tr>
            </thead>
            <tbody>
              ${profiles.map((p) => {
                const a = avail.get(p.name) || {};
                return html`
                  <tr>
                    <td>
                      <div class="cell-main mono">${p.name}</div>
                      <div class="cell-sub">${p.simulated ? badge('离线演练', 'warn') : a.installed === false ? badge('未安装', '') : stateBadge('installed')}</div>
                    </td>
                    <td class="mono">${p.version || '—'}</td>
                    <td class="mono">${p.headless || '—'}</td>
                    <td class="mono">${p.permission_channel || '—'}</td>
                    <td>${p.native_readonly ? badge('原生只读', 'ok') : badge('需补偿', 'warn')}</td>
                    <td>${boolCell(p.plan_review)}</td>
                    <td>${boolCell(p.resume)}</td>
                    <td>${boolCell(p.mcp)}</td>
                    <td>${boolCell(p.usage)}</td>
                    <td>${probeBadge(p.probe_status)}</td>
                  </tr>`;
              })}
            </tbody>
          </table>
        </div>` : emptyState({ ico: 'terminal', title: '还没有 harness 能力档案', sub: '工作区 profiles 目录里没有 harness 档案。', small: true })}
    </div>`;
}

function barPanel({ title, ico, entries, emptyTitle, emptySub, act, actLabel }) {
  const rows = entries.slice(0, 30);
  const max = Math.max(1, ...rows.map(([, n]) => Number(n) || 0));
  const sum = entries.reduce((acc, [, n]) => acc + (Number(n) || 0), 0);
  return html`
    <section class="card sys-bars">
      <header class="card-head">
        <div class="card-head-main">
          <div class="card-title">${icon(ico, 15)}${title}</div>
          <div class="card-sub">${entries.length} 种${sum ? ' · 合计 ' + fmtNumber(sum) + ' 条' : ''}</div>
        </div>
      </header>
      <div class="card-body">
        ${rows.length ? html`
          <div class="sys-bar-list">
            ${rows.map(([name, count]) => {
              const n = Number(count) || 0;
              const pct = Math.max(2, Math.round((n / max) * 100));
              const share = sum ? Math.round((n / sum) * 1000) / 10 : 0;
              return html`
                <div class="sys-bar-row" title="${name}：${n} 条（${share}%）">
                  <span class="sys-bar-label mono">${name}</span>
                  <span class="sys-bar-track"><span class="sys-bar-fill" style="width:${pct}%"></span></span>
                  <span class="sys-bar-count mono">${fmtNumber(n)}</span>
                </div>`;
            })}
          </div>
          ${entries.length > 30 ? html`<div class="hint mt-2">只显示前 30 种，另有 ${entries.length - 30} 种未列出。</div>` : ''}` : emptyState({
            ico: 'activity', title: emptyTitle, sub: emptySub, small: true,
            actions: html`<button type="button" class="btn btn-sm" data-act="${act}">${icon('share', 13)}${actLabel}</button>`,
          })}
      </div>
    </section>`;
}

function statsSection() {
  const s = model.stats;
  const headRight = s ? html`<span class="hint">共 ${fmtNumber(s.total_events)} 条${s.sampled !== undefined && s.sampled < s.total_events ? '，本次采样 ' + fmtNumber(s.sampled) + ' 条' : ''}` : '';
  return html`
    <div class="sys-stats">
      ${sectionHead('事件统计', headRight)}
      ${model.statsError ? errorBox(model.statsError, { title: '事件统计加载失败' }) : html`
        <div class="split cols-2 sys-stats-grid">
          ${barPanel({
            title: '事件类型分布', ico: 'layers',
            entries: Object.entries((s && s.types) || {}),
            emptyTitle: '还没有事件',
            emptySub: '导出、导入、运行或审批之后，事件会按类型统计在这里。',
            act: 'goto-share', actLabel: '去分享与导入',
          })}
          ${barPanel({
            title: 'Actor 分布', ico: 'user',
            entries: Object.entries((s && s.actors) || {}),
            emptyTitle: '还没有事件',
            emptySub: '产生事件后，这里按 actor 类型统计（human / agent / workbench / platform 等）。',
            act: 'goto-share', actLabel: '去分享与导入',
          })}
        </div>`}
    </div>`;
}

// ---------------------------------------------------------------- 事件
const handlers = {
  recheck: () => { recheck(); },
  retry: () => { recheck(); },
  'verify-project': (el) => { verifyOne(el.dataset.id || ''); },
  rebaseline: (el) => { rebaseline(el.dataset.id || ''); },
  'create-project': () => { createProject(); },
  'goto-share': () => navigate('/share'),
  'goto-providers': () => navigate('/providers'),
};

export default {
  title: '系统与档案',
  subtitle: '工作区信息、运行约束、事件链与项目基线巡检、harness 能力档案与事件统计',
  scope: 'system',

  async render(ctx) {
    const { container, cleanup } = ctx;
    host = container;
    alive = () => !ctx.signal.aborted;
    model.busy = '';

    model.boot = state.boot || model.boot;
    model.loading = !model.boot && !model.stats;
    model.error = null;
    if (!model.loading) render();

    cleanup(acts(container, handlers));
    cleanup(bindCopy(container));
    cleanup(listen(container, 'input', '#sysNewProject', (el) => { model.newProjectName = el.value; }));

    cleanup(registerCommands(() => [
      { id: 'sys:recheck', title: '系统：重新巡检完整性（事件链 + 项目基线）', group: '分享与迁移', icon: 'shield-check', keywords: ['integrity', 'verify', '巡检', '完整性'], run: () => recheck() },
      { id: 'sys:new-project', title: '系统：新建项目', group: '分享与迁移', icon: 'plus', keywords: ['project', '项目', '新建'], run: () => { focusNewProject(); } },
      { id: 'sys:providers', title: '前往 Provider 与四道闸', group: '分享与迁移', icon: 'plug', keywords: ['provider', '四道闸'], run: () => navigate('/providers') },
      { id: 'sys:share', title: '前往 分享 / 导入 / 迁移', group: '分享与迁移', icon: 'share', keywords: ['share', '分享', '导入'], run: () => navigate('/share') },
    ]));

    cleanup(bindKey('i', () => { recheck(); }, { scope: 'system', description: '系统：重新巡检完整性', group: '分享与迁移' }));
    cleanup(bindKey('n', () => { focusNewProject(); }, { scope: 'system', description: '系统：聚焦新建项目输入框', group: '分享与迁移' }));

    await loadAll();
    if (!alive()) return;
    render();
  },
};
