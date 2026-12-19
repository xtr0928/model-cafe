// Model Cafe · Workbench 外壳：导航、顶栏、路由分发、全局命令与快捷键。
import { state, setState, setIntent, harnessList } from './core/state.js';
import { on as onBus, emit } from './core/bus.js';
import { get } from './core/api.js';
import { html, setHtml, acts } from './core/dom.js';
import { icon } from './core/icons.js';
import { comboLabel, bindKey, listBindings, setScope, startKeys } from './core/keys.js';
import { openPalette, registerCommands } from './core/palette.js';
import { errorBox } from './core/parts.js';
import { defineRoute, navigate, startRouter, resolve, getLeaveGuard } from './core/router.js';
import { refreshCounts, startLive } from './core/live.js';
import { registerOverlay, toast } from './core/ui.js';
import { launchHarness, refreshDetect } from './core/harness.js';

import overview from './views/overview.js';
import workflows from './views/workflows.js';
import runs from './views/runs.js';
import agents from './views/agents.js';
import approvals from './views/approvals.js';
import harness from './views/harness.js';
import share from './views/share.js';
import providers from './views/providers.js';
import system from './views/system.js';
import { mountAssistant } from './views/assistant.js';

const NAV = [
  {
    label: '协作',
    items: [
      { route: 'overview', label: '总览', icon: 'home', key: 'g o' },
      { route: 'runs', label: '运行控制台', icon: 'play', key: 'g r' },
      { route: 'agents', label: 'Agent 值班台', icon: 'bot', key: 'g a' },
      { route: 'approvals', label: '审批收件箱', icon: 'shield-check', key: 'g p', badge: 'approvals' },
    ],
  },
  {
    label: '构建',
    items: [
      { route: 'workflows', label: '工作流', icon: 'workflow', key: 'g w' },
      { route: 'harness', label: 'Harness 启动台', icon: 'terminal', key: 'g h' },
    ],
  },
  {
    label: '迁移与系统',
    items: [
      { route: 'share', label: '分享 / 导入', icon: 'share', key: 'g s' },
      { route: 'providers', label: 'Provider 与四道闸', icon: 'plug', key: 'g v' },
      { route: 'system', label: '系统与档案', icon: 'sliders', key: 'g y' },
    ],
  },
];

const app = document.getElementById('app');
const railNav = document.getElementById('railNav');
const railFoot = document.getElementById('railFoot');
const viewEl = document.getElementById('view');
const pageTitle = document.getElementById('pageTitle');
const pageSubtitle = document.getElementById('pageSubtitle');
const liveEl = document.getElementById('live');
const liveText = document.getElementById('liveText');
const dockEl = document.getElementById('dock');

let current = null;
let lastMatch = null;
let assistant = null;

defineRoute('/overview', overview);
defineRoute('/workflows', workflows);
defineRoute('/workflows/:id', workflows);
defineRoute('/runs', runs);
defineRoute('/runs/:id', runs);
defineRoute('/agents', agents);
defineRoute('/approvals', approvals);
defineRoute('/harness', harness);
defineRoute('/share', share);
defineRoute('/providers', providers);
defineRoute('/system', system);

// ---------------------------------------------------------------- 主题
function applyTheme(theme) {
  const value = theme === 'dark' ? 'dark' : 'light';
  state.theme = value;
  document.documentElement.dataset.theme = value;
  try {
    localStorage.setItem('modelcafe.theme', value);
  } catch (_) {
    /* 隐私模式下忽略 */
  }
  const btn = document.getElementById('btnTheme');
  if (btn) btn.innerHTML = String(icon(value === 'dark' ? 'sun' : 'moon', 16));
}

function toggleTheme() {
  applyTheme(state.theme === 'dark' ? 'light' : 'dark');
  toast(state.theme === 'dark' ? '已切换到深色主题' : '已切换到浅色主题');
}

// ---------------------------------------------------------------- 侧栏
function renderRail() {
  railNav.innerHTML = String(html`
    ${NAV.map((group) => html`
      <div class="rail-group">
        <div class="rail-group-label">${group.label}</div>
        ${group.items.map((item) => html`
          <a class="rail-item" href="#/${item.route}" data-route="${item.route}" title="${item.label}（${comboLabel(item.key)}）">
            <span class="rail-ico">${icon(item.icon, 17)}</span>
            <span class="rail-label">${item.label}</span>
            ${item.badge ? html`<span class="rail-count zero" data-badge="${item.badge}">0</span>` : ''}
          </a>`)}
      </div>`)}
  `);
}

function renderRailFoot() {
  const b = state.boot || {};
  const list = harnessList();
  railFoot.innerHTML = String(html`
    <div class="ws-card">
      <div class="ws-kicker">本地工作区</div>
      <div class="ws-path" title="${b.workspace || ''}">${b.workspace || '加载中…'}</div>
      <div class="ws-dots">
        ${list.map((h) => html`
          <button type="button" class="ws-dot ${h.installed ? (h.simulated ? 'sim' : 'on') : ''}" data-act="harness" data-name="${h.name}"
            title="${h.name}：${h.simulated ? '内置演练' : h.installed ? h.path || '已安装' : '未安装'}（点开启动台）"><i></i>${h.name}</button>`)}
      </div>
    </div>
    <div class="rail-note">事件是事实源，页面只是投影</div>`);
}

function updateNav() {
  const name = state.route.name;
  for (const el of railNav.querySelectorAll('.rail-item')) {
    const active = el.dataset.route === name;
    el.classList.toggle('active', active);
    if (active) el.setAttribute('aria-current', 'page');
    else el.removeAttribute('aria-current');
  }
}

function updateBadges() {
  const count = state.pendingApprovals || 0;
  for (const el of railNav.querySelectorAll('[data-badge="approvals"]')) {
    el.textContent = String(count);
    el.classList.toggle('zero', count === 0);
  }
  document.title = (count ? '(' + count + ') ' : '') + 'Model Cafe · Agent 协作工作台';
}

function updateLivePill() {
  const connected = state.live.connected;
  liveEl.className = 'live ' + (connected ? 'on' : 'off');
  liveText.textContent = connected ? '实时' : '重连中';
}

// ---------------------------------------------------------------- 路由
function runCleanups() {
  if (!current) return;
  current.controller.abort();
  for (const fn of current.cleanups.splice(0)) {
    try {
      fn();
    } catch (err) {
      console.error('[cleanup]', err);
    }
  }
  current = null;
}

let routing = false;
let queuedMatch = null;

async function handleRoute(match) {
  if (routing) {
    queuedMatch = match;
    return;
  }
  routing = true;
  try {
    let next = match;
    while (next) {
      queuedMatch = null;
      await route(next);
      next = queuedMatch;
    }
  } finally {
    routing = false;
  }
}

async function route(match) {
  const guard = getLeaveGuard();
  if (guard && current && match && match.path !== state.route.path) {
    const ok = await guard(match);
    if (!ok) {
      // 守卫期间如果又来了新的导航，保留它交给外层循环处理，不要吞掉；
      // 没有排队导航时才把地址栏改回当前页。
      if (!queuedMatch) {
        const query = state.route.query && state.route.query.toString();
        history.replaceState(null, '', location.href.split('#')[0] + '#' + state.route.path + (query ? '?' + query : ''));
      }
      return;
    }
    match = resolve(location.hash) || match;
    // 守卫放行后按地址栏最新状态渲染；排队的导航与它相同就不必再跑一次。
    if (queuedMatch && queuedMatch.path === match.path && String(queuedMatch.query) === String(match.query)) queuedMatch = null;
  }
  runCleanups();
  if (!match) {
    toast('页面不存在，已回到总览', 'warn');
    navigate('/overview', { replace: true });
    return;
  }
  lastMatch = match;
  const view = match.view;
  const controller = new AbortController();
  const cleanups = [];
  const ctx = {
    container: viewEl,
    params: match.params,
    query: match.query,
    path: match.path,
    signal: controller.signal,
    cleanup: (fn) => {
      if (typeof fn === 'function') cleanups.push(fn);
    },
    refresh: () => handleRoute(match),
    navigate,
  };
  current = { controller, cleanups };
  state.route = { name: match.name, params: match.params, query: match.query, path: match.path };

  const title = typeof view.title === 'function' ? view.title(match.params, match.query) : view.title;
  const subtitle = typeof view.subtitle === 'function' ? view.subtitle(match.params, match.query) : view.subtitle;
  pageTitle.textContent = title || '';
  pageSubtitle.textContent = subtitle || '';
  viewEl.classList.toggle('flush', !!view.flush);
  setScope(view.scope || 'global');
  updateNav();
  viewEl.scrollTop = 0;

  try {
    await view.render(ctx);
  } catch (err) {
    if (controller.signal.aborted) return;
    console.error('[route]', match.path, err);
    setHtml(viewEl, errorBox(err, { retry: true }));
    // 重试按钮的监听要跟着这次挂载一起清理，否则每次出错都会多留一个监听。
    const offRetry = acts(viewEl, { retry: () => handleRoute(match) });
    if (current && current.cleanups === cleanups) cleanups.push(offRetry);
  }
}

// ---------------------------------------------------------------- 数据
async function refreshBoot() {
  const data = await get('/api/bootstrap');
  setState({ boot: data, ready: true }, 'boot:refresh');
  renderRailFoot();
  if (data.approvals && typeof data.approvals.count === 'number') {
    setState({ pendingApprovals: data.approvals.count }, 'approvals:count');
  }
  return data;
}

async function refreshAll() {
  // 刷新会重挂视图，等于离开当前页面：有未保存修改时必须先过离开守卫。
  const guard = getLeaveGuard();
  if (guard && current) {
    let ok = false;
    try {
      ok = await guard({ path: state.route.path, refresh: true });
    } catch (err) {
      console.error('[refresh guard]', err);
    }
    if (!ok) {
      toast('已取消刷新，未保存的修改还在', 'warn');
      return;
    }
  }
  const results = await Promise.allSettled([refreshBoot(), refreshDetect(), refreshCounts()]);
  const failed = results.find((r) => r.status === 'rejected');
  if (failed) toast('刷新失败：' + (failed.reason?.message || failed.reason), 'bad');
  renderRailFoot();
  if (lastMatch) handleRoute(lastMatch);
}

// ---------------------------------------------------------------- 命令与快捷键
function registerGlobalCommands() {
  registerCommands(() => {
    const cmds = [];
    for (const group of NAV) {
      for (const item of group.items) {
        cmds.push({
          id: 'go:' + item.route,
          title: '前往 ' + item.label,
          group: '导航',
          icon: item.icon,
          keys: comboLabel(item.key),
          keywords: [item.route, 'go', '打开'],
          priority: 5,
          run: () => navigate('/' + item.route),
        });
      }
    }

    for (const wf of state.boot?.workflows || []) {
      cmds.push({
        id: 'wf:' + wf.id,
        title: '打开工作流：' + (wf.name || wf.id),
        hint: (wf.id || '') + ' · ' + (wf.node_count || 0) + ' 节点',
        group: '工作流',
        icon: 'workflow',
        keywords: ['workflow', wf.id, wf.name],
        run: () => navigate('/workflows/' + encodeURIComponent(wf.id)),
      });
      cmds.push({
        id: 'wfrun:' + wf.id,
        title: '运行工作流：' + (wf.name || wf.id),
        hint: '打开运行面板并预填这个工作流',
        group: '工作流',
        icon: 'play',
        keywords: ['run', '运行', wf.id],
        run: () => {
          setIntent({ type: 'run', workflowId: wf.id });
          navigate('/workflows/' + encodeURIComponent(wf.id));
        },
      });
    }
    cmds.push({
      id: 'wf:new',
      title: '新建工作流',
      group: '工作流',
      icon: 'plus',
      keywords: ['new', '创建'],
      priority: 3,
      run: () => {
        setIntent({ type: 'new-workflow' });
        navigate('/workflows');
      },
    });

    for (const run of state.boot?.runs || []) {
      cmds.push({
        id: 'run:' + run.run_id,
        title: '打开运行：' + (run.workflow_name || run.workflow_id || run.run_id),
        hint: run.run_id + ' · ' + (run.state || ''),
        group: '运行',
        icon: 'play',
        keywords: ['run', run.run_id],
        run: () => navigate('/runs/' + encodeURIComponent(run.run_id)),
      });
    }

    if (state.pendingApprovals > 0) {
      cmds.push({
        id: 'approvals:pending',
        title: '处理 ' + state.pendingApprovals + ' 条待审批',
        group: '审批',
        icon: 'shield-check',
        priority: 8,
        run: () => navigate('/approvals'),
      });
    }

    for (const h of state.detect?.harnesses || []) {
      if (!h.launchable) continue;
      cmds.push({
        id: 'harness:' + h.name,
        title: '在终端打开 ' + (h.label || h.name),
        hint: h.interactive_command || h.command,
        group: 'Harness',
        icon: 'terminal',
        keywords: ['harness', 'cli', h.name],
        run: async () => {
          const res = await launchHarness(h.name);
          toast('已在终端打开 ' + h.name + '（' + res.command + '）', 'ok');
        },
      });
    }
    cmds.push({
      id: 'harness:detect',
      title: '重新探测本机 harness',
      group: 'Harness',
      icon: 'refresh',
      keywords: ['detect', '探测'],
      run: async () => {
        await refreshDetect();
        renderRailFoot();
        toast('已重新探测', 'ok');
      },
    });

    cmds.push(
      { id: 'assistant', title: state.dockOpen ? '关闭工作台助手' : '打开工作台助手', group: '通用', icon: 'sparkles', keys: comboLabel('mod+j'), run: () => toggleDock() },
      { id: 'theme', title: '切换明暗主题', group: '通用', icon: 'sun', keys: comboLabel('mod+shift+l'), run: () => toggleTheme() },
      { id: 'refresh', title: '刷新全部数据', group: '通用', icon: 'refresh', keys: comboLabel('mod+shift+r'), run: () => refreshAll() },
      { id: 'keys', title: '查看键盘快捷键', group: '通用', icon: 'keyboard', keys: '?', run: () => openKeysHelp() },
      { id: 'rail', title: state.railCollapsed ? '展开侧栏' : '折叠侧栏', group: '通用', icon: 'panel-left', keys: '[', run: () => toggleRail() }
    );
    return cmds;
  });
}

function openKeysHelp() {
  const groups = new Map();
  for (const b of listBindings()) {
    if (!groups.has(b.group)) groups.set(b.group, []);
    groups.get(b.group).push(b);
  }
  const el = document.createElement('div');
  el.className = 'modal';
  el.innerHTML = String(html`
    <div class="scrim" data-x="scrim"></div>
    <div class="keys-card" role="dialog" aria-label="键盘快捷键">
      <h2>键盘快捷键</h2>
      <p class="muted">在输入框里，单键快捷键不会触发；带 ⌘ / Ctrl 的组合键始终可用。</p>
      <div class="keys-grid">
        ${[...groups].map(([name, list]) => html`
          <div class="keys-section">${name}</div>
          ${list.map((b) => html`
            <div class="keys-row">
              <span>${b.description}</span>
              <span class="keys-combo">${comboLabel(b.combo).split(' ').map((k) => html`<kbd>${k}</kbd>`)}</span>
            </div>`)}
        `)}
      </div>
    </div>`);
  const entry = registerOverlay(el);
  el.addEventListener('click', (ev) => {
    if (ev.target.closest('[data-x="scrim"]')) entry.close();
  });
}

function toggleRail() {
  state.railCollapsed = !state.railCollapsed;
  app.classList.toggle('rail-collapsed', state.railCollapsed);
  try {
    localStorage.setItem('modelcafe.rail', state.railCollapsed ? '1' : '0');
  } catch (_) {
    /* 忽略 */
  }
}

function toggleDock(force) {
  state.dockOpen = typeof force === 'boolean' ? force : !state.dockOpen;
  dockEl.hidden = !state.dockOpen;
  document.getElementById('btnAssistant').classList.toggle('active', state.dockOpen);
  if (assistant) {
    if (state.dockOpen && assistant.open) assistant.open();
    if (!state.dockOpen && assistant.close) assistant.close();
  }
  if (state.dockOpen && assistant && assistant.focus) assistant.focus();
}

function registerGlobalKeys() {
  bindKey('mod+k', () => openPalette(), { description: '命令面板', group: '通用' });
  bindKey('mod+j', () => toggleDock(), { description: '打开 / 关闭助手', group: '通用' });
  bindKey('mod+shift+l', () => toggleTheme(), { description: '切换明暗主题', group: '通用' });
  bindKey('mod+shift+r', () => refreshAll(), { description: '刷新全部数据', group: '通用' });
  bindKey('?', () => openKeysHelp(), { description: '快捷键帮助', group: '通用' });
  bindKey('[', () => toggleRail(), { description: '折叠 / 展开侧栏', group: '通用' });
  bindKey('r', () => refreshAll(), { description: '刷新当前数据', group: '通用' });
  for (const group of NAV) {
    for (const item of group.items) {
      bindKey(item.key, () => navigate('/' + item.route), { description: '前往' + item.label, group: '导航' });
    }
  }
}

function bindTopbar() {
  document.getElementById('omniIcon').innerHTML = String(icon('search', 15));
  document.getElementById('btnHarness').innerHTML = String(icon('terminal', 16));
  document.getElementById('btnKeys').innerHTML = String(icon('keyboard', 16));
  document.getElementById('btnRefresh').innerHTML = String(icon('refresh', 16));
  document.getElementById('railToggle').innerHTML = String(icon('panel-left', 15));

  document.getElementById('omni').addEventListener('click', () => openPalette());
  document.getElementById('btnHarness').addEventListener('click', () => navigate('/harness'));
  document.getElementById('btnTheme').addEventListener('click', () => toggleTheme());
  document.getElementById('btnKeys').addEventListener('click', () => openKeysHelp());
  document.getElementById('btnRefresh').addEventListener('click', () => refreshAll());
  document.getElementById('btnAssistant').addEventListener('click', () => toggleDock());
  document.getElementById('railToggle').addEventListener('click', () => toggleRail());
  acts(railFoot, { harness: () => navigate('/harness') });

  window.addEventListener('error', (ev) => {
    console.error('[window]', ev.error || ev.message);
  });
  window.addEventListener('unhandledrejection', (ev) => {
    console.error('[promise]', ev.reason);
    const message = ev.reason?.message || String(ev.reason || '');
    if (message && !ev.reason?.aborted) toast('操作失败：' + message, 'bad');
  });
}

// ---------------------------------------------------------------- 启动
async function init() {
  let saved = 'light';
  try {
    saved = localStorage.getItem('modelcafe.theme') || 'light';
    if (localStorage.getItem('modelcafe.rail') === '1') state.railCollapsed = true;
  } catch (_) {
    /* 忽略 */
  }
  applyTheme(saved);
  app.classList.toggle('rail-collapsed', state.railCollapsed);
  renderRail();
  renderRailFoot();
  bindTopbar();
  startKeys();
  registerGlobalCommands();
  registerGlobalKeys();
  assistant = mountAssistant(dockEl);
  updateBadges();
  updateLivePill();

  onBus('live:status', updateLivePill);
  onBus('approvals:count', updateBadges);
  onBus('boot:refresh', () => {
    renderRailFoot();
  });
  onBus('detect:refresh', renderRailFoot);

  startLive();

  // 先把工作台信息拿到再开路由：视图首屏就要用 boot（绑定、目录、Agent 列表），
  // 否则编辑器会在空 boot 上选绑定，刷新一次才恢复正常。
  try {
    await refreshBoot();
  } catch (err) {
    toast('加载工作台信息失败：' + err.message, 'bad');
  }
  try {
    await refreshDetect();
  } catch (_) {
    /* 探测端点不可用时退回 bootstrap 里的 harness 列表 */
  }
  renderRailFoot();
  startRouter(handleRoute);
}

init();
