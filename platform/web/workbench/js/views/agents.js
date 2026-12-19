// Agent 值班台：从事件流重建 Agent Attempt 卡片（活跃 / 等待人类 / 已结束），live:batch 到达时局部更新。
import { html, setHtml, node, listen, acts } from '../core/dom.js';
import { get, qs } from '../core/api.js';
import { state, setIntent } from '../core/state.js';
import { on as onBus } from '../core/bus.js';
import { navigate } from '../core/router.js';
import { icon } from '../core/icons.js';
import { openDrawer, toast } from '../core/ui.js';
import { bindKey } from '../core/keys.js';
import { registerCommands } from '../core/palette.js';
import {
  emptyState, loadingBox, errorBox, kv, copyable, bindCopy, avatar, statTile,
} from '../core/parts.js';
import { shortId, fmtRelative, badge } from '../core/format.js';
import {
  eventRow, eventInfo, zh, zhBadge, zhEnd, bindEventToggles, openArtifactDrawer, stageCard,
} from './runs.js';

const TAIL_EVENTS = 1200; // 首次载入时回扫的事件窗口：用来补全最近动作、阶段身份与阶段状态
const RELOAD_DELAY = 700;
const AGO_TICK = 20000;

// ------------------------------------------------------------------ 事件 → 卡片叠加信息（纯函数，便于自检）

export function overlayApply(overlay, ev) {
  if (!ev || !ev.type) return null;
  const p = ev.payload || {};
  let key = ev.attempt_id || null;
  if (!key && ev.stage_id) key = 'stage:' + ev.stage_id;
  if (!key) return null;
  let ex = overlay.get(key);
  if (!ex) {
    ex = { attemptId: ev.attempt_id || '', stageId: ev.stage_id || '', agentId: ev.agent_id || '', runId: ev.run_id || '' };
    overlay.set(key, ex);
  }
  if (ev.stage_id) ex.stageId = ev.stage_id;
  if (ev.agent_id) ex.agentId = ev.agent_id;
  if (ev.run_id) ex.runId = ev.run_id;
  const info = eventInfo(ev);
  ex.lastType = ev.type;
  ex.lastTs = ev.ts || ex.lastTs || '';
  ex.lastText = info.text;
  ex.lastLabel = info.label;
  ex.lastKind = info.kind;
  ex.lastIco = info.ico;
  if (ev.type === 'stage.dispatched') {
    if (p.node_id) ex.nodeId = p.node_id;
    if (p.role) ex.role = p.role;
    if (p.mode) ex.mode = p.mode;
    if (p.harness) ex.harness = p.harness;
    if (p.provider !== undefined && p.provider !== null) ex.provider = p.provider;
    if (p.model || p.model_applied || p.model_requested) ex.model = p.model || p.model_applied || p.model_requested;
    if (p.attempt_no !== undefined) ex.attemptNo = p.attempt_no;
  } else if (ev.type === 'stage.state.changed') {
    if (p.to) ex.stageState = p.to;
  } else if (ev.type === 'attempt.state.changed') {
    if (p.to) ex.attemptState = p.to;
    if (p.to === 'ended') ex.endReason = p.end_reason || '';
    else if (p.from === 'ended') ex.endReason = '';
  } else if (ev.type === 'stage.result.written') {
    if (p.status) ex.resultStatus = p.status;
  }
  return key;
}

function timeOf(ts) {
  const t = new Date(ts || 0).getTime();
  return Number.isNaN(t) ? 0 : t;
}

// 把「阶段级」与「尝试级」两份叠加信息合起来；最近动作取时间更新的那一条。
export function extraFor(model, agent) {
  if (!model || !model.overlay || !agent) return null;
  const s = agent.stage_id ? model.overlay.get('stage:' + agent.stage_id) : null;
  const a = agent.attempt_id ? model.overlay.get(agent.attempt_id) : null;
  if (!s && !a) return null;
  const ex = { ...(s || {}) };
  if (a) {
    const older = ex.lastTs && a.lastTs && timeOf(a.lastTs) < timeOf(ex.lastTs);
    const keepLast = older ? { lastType: ex.lastType, lastTs: ex.lastTs, lastText: ex.lastText, lastLabel: ex.lastLabel, lastKind: ex.lastKind, lastIco: ex.lastIco } : null;
    Object.assign(ex, a);
    if (keepLast) Object.assign(ex, keepLast);
  }
  if (!ex.stageState && s && s.stageState) ex.stageState = s.stageState;
  return ex;
}

export function deriveStatus(agent, ex) {
  const aState = String((ex && ex.attemptState) || (agent && agent.state) || '').toLowerCase();
  const stageState = String((ex && ex.stageState) || '').toLowerCase();
  if (aState === 'ended') {
    const endReason = (ex && ex.endReason) || '';
    const bad = endReason && !['completed', 'cancelled'].includes(endReason);
    return { key: 'ended', label: '已结束', badgeCls: bad ? 'bad' : '', endReason, stageState };
  }
  if (['waiting_human', 'waiting_question', 'waiting_permission'].includes(stageState)) {
    return { key: 'waiting', label: '等待人类', badgeCls: 'warn', endReason: '', stageState };
  }
  if (aState === 'active') {
    const fresh = ex && ex.lastTs && (Date.now() - timeOf(ex.lastTs)) < 180000;
    if (fresh) return { key: 'reasoning', label: '推理中', badgeCls: 'brand', endReason: '', stageState };
    return { key: 'online', label: '在线', badgeCls: 'info', endReason: '', stageState };
  }
  if (aState === 'cancelling') return { key: 'online', label: '在线', badgeCls: 'warn', endReason: '', stageState };
  return { key: 'online', label: '在线', badgeCls: 'info', endReason: '', stageState };
}

export function groupOfKey(st) {
  if (st.key === 'ended') return 'ended';
  if (st.key === 'waiting') return 'waiting';
  return 'active';
}

function roleTitle(agent, ex) {
  if (ex && (ex.nodeId || ex.role)) return (ex.role ? ex.role + ' · ' : '') + (ex.nodeId || '');
  return (agent.harness || 'Agent') + ' · ' + shortId(agent.attempt_id || agent.agent_id || '', 12);
}

export function agentCard(agent, ex, runMeta, opts = {}) {
  const st = deriveStatus(agent, ex);
  const role = (ex && ex.role) || '';
  const nodeId = (ex && ex.nodeId) || '';
  const harness = (ex && ex.harness) || agent.harness || '';
  const provider = (ex && ex.provider) || agent.provider || '';
  const modelName = (ex && ex.model) || agent.model || '';
  const mode = (ex && ex.mode) || '';
  const title = roleTitle(agent, ex);
  const runName = (runMeta && (runMeta.workflow_name || runMeta.workflow_id)) || '';
  const runState = runMeta && runMeta.state;
  const lastText = ex && ex.lastText
    ? ex.lastText
    : (st.key === 'ended' ? '最近动作早于本次载入的事件窗口，打开详情可看全部事件。' : '等待下一个事件…');
  const lastTs = (ex && ex.lastTs) || '';
  const lastIco = (ex && ex.lastIco) || 'clock';
  return html`<article class="card agent-card is-${st.key}${opts.cursor ? ' cursor' : ''}" data-act="open-agent" data-agent-id="${agent.agent_id || ''}" data-attempt="${agent.attempt_id || ''}" aria-label="${title}：${st.label}">
    <div class="agent-top">
      <span class="avatar agent lg agent-ava">${icon('bot', 16)}</span>
      <div class="agent-id-main">
        <div class="agent-name"><span class="truncate" title="${title}">${title}</span></div>
        <div class="agent-sub truncate" title="agent_id：${agent.agent_id || agent.attempt_id || ''}">${agent.agent_id || shortId(agent.attempt_id || '', 20)}</div>
      </div>
      ${badge(st.label, st.badgeCls)}
    </div>
    <div class="agent-ident">
      ${harness ? badge(harness, 'mono') : ''}
      ${provider ? badge(provider, '') : ''}
      ${modelName ? badge(modelName, 'info') : ''}
      ${mode ? badge(mode, mode === 'edit' ? 'warn' : '') : ''}
      ${st.endReason ? html`<span class="agent-end-reason">${icon('flag', 11)} ${zhEnd(st.endReason)}</span>` : ''}
    </div>
    <dl class="agent-kvline">
      <dt>运行</dt>
      <dd>${runName ? html`<span class="truncate" title="${runName}">${runName}</span>` : html`<span class="mono">${shortId(agent.run_id || '—', 18)}</span>`}${runState ? zhBadge(runState) : ''}</dd>
      <dt>阶段</dt>
      <dd>${nodeId ? html`<span class="mono">${nodeId}</span>${role ? html`<span class="muted">· ${role}</span>` : ''}` : html`<span class="mono">${shortId(agent.stage_id || '—', 18)}</span>`}</dd>
    </dl>
    <div class="agent-last" title="${lastText}">
      <span class="agent-last-ico">${icon(lastIco, 13)}</span>
      <span class="agent-last-text">${ex && ex.lastLabel ? html`<b>${ex.lastLabel}</b> ` : ''}${lastText}</span>
      <span class="agent-last-time"${lastTs ? html` data-ago="${lastTs}"` : ''}>${lastTs ? fmtRelative(lastTs) : '—'}</span>
    </div>
    <div class="agent-foot">
      <span class="badge mono" title="attempt_id">${icon('hash', 10)}${shortId(agent.attempt_id || '—', 14)}</span>
      ${agent.run_id ? html`<button type="button" class="btn btn-xs btn-ghost" data-act="open-run" data-run-id="${agent.run_id}" title="在运行控制台打开所属运行">${icon('play', 11)}运行控制台</button>` : ''}
    </div>
  </article>`;
}

// ------------------------------------------------------------------ 视图

export default {
  title: 'Agent 值班台',
  subtitle: '从事件流重建的 Agent Attempt：状态、身份、当前阶段与最近动作，实时更新',
  scope: 'agents',

  async render(ctx) {
    const { container, cleanup, signal } = ctx;
    const $ = (sel) => container.querySelector(sel);

    const model = {
      loading: true,
      error: null,
      agents: [],
      runs: new Map(),
      overlay: new Map(),
      groupByAttempt: new Map(),
      filter: 'all',
      q: '',
      cursorKey: '',
      flat: [],
      liveTick: false,
    };

    // ---------- 数据 ----------
    function rebuildGroupIndex() {
      model.groupByAttempt = new Map();
      for (const a of model.agents) {
        model.groupByAttempt.set(a.attempt_id, groupOfKey(deriveStatus(a, extraFor(model, a))));
      }
    }

    async function loadAll(sig) {
      const [agRes, runRes] = await Promise.all([
        get('/api/agents', { signal: sig }),
        get('/api/runs' + qs({ limit: 100 }), { signal: sig }).catch((err) => {
          if (err && err.aborted) throw err;
          return { runs: [] };
        }),
      ]);
      if (sig.aborted) return;
      model.agents = agRes.agents || [];
      model.runs = new Map((runRes.runs || []).map((r) => [r.run_id, r]));
      try {
        const stats = await get('/api/events/stats', { signal: sig });
        if (sig.aborted) return;
        const total = Number(stats.total_events || 0);
        if (total > 0) {
          const after = Math.max(0, total - TAIL_EVENTS);
          const tail = await get('/api/events' + qs({ after, limit: TAIL_EVENTS }), { signal: sig });
          if (sig.aborted) return;
          for (const ev of tail.events || []) overlayApply(model.overlay, ev);
        }
      } catch (err) {
        if (err && err.aborted) throw err;
        /* 事件窗口只用于补全最近动作与阶段身份；失败不阻塞值班台 */
      }
      rebuildGroupIndex();
    }

    // ---------- 分组与计数 ----------
    function groupsData() {
      const tokens = String(model.q || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
      const buckets = { active: [], waiting: [], ended: [] };
      const counts = { all: 0, active: 0, waiting: 0, ended: 0, reasoning: 0, online: 0, endedBad: 0, harnessCount: 0, runCount: 0 };
      const runIds = new Set();
      const harnesses = new Set();
      for (const agent of model.agents) {
        const ex = extraFor(model, agent);
        const st = deriveStatus(agent, ex);
        const runMeta = model.runs.get(agent.run_id) || null;
        counts.all += 1;
        if (agent.run_id) runIds.add(agent.run_id);
        if (agent.harness) harnesses.add(agent.harness);
        const grp = groupOfKey(st);
        if (grp === 'active') {
          counts.active += 1;
          if (st.key === 'reasoning') counts.reasoning += 1;
          else counts.online += 1;
        } else if (grp === 'waiting') {
          counts.waiting += 1;
        } else {
          counts.ended += 1;
          if (st.endReason && !['completed', 'cancelled'].includes(st.endReason)) counts.endedBad += 1;
        }
        if (tokens.length) {
          const hay = [
            agent.agent_id, agent.attempt_id, agent.stage_id, agent.run_id,
            agent.harness, agent.provider, agent.model,
            ex && ex.nodeId, ex && ex.role, ex && ex.mode, ex && ex.harness, ex && ex.provider, ex && ex.model,
            ex && ex.lastLabel, ex && ex.lastText, st.label,
            runMeta && (runMeta.workflow_name || runMeta.workflow_id), runMeta && runMeta.state,
          ].filter(Boolean).join(' ').toLowerCase();
          if (!tokens.every((t) => hay.includes(t))) continue;
        }
        buckets[grp].push({ agent, ex, st, runMeta, sortKey: timeOf(ex && ex.lastTs) });
      }
      counts.harnessCount = harnesses.size;
      counts.runCount = runIds.size;
      const sortItems = (arr) => arr.sort((a, b) => (b.sortKey - a.sortKey) || String(a.agent.attempt_id || '').localeCompare(String(b.agent.attempt_id || '')));
      const groups = [
        { id: 'active', title: '活跃', sub: '在线 / 推理中', tone: 'ok', items: sortItems(buckets.active) },
        { id: 'waiting', title: '等待人类', sub: '阶段或权限等待人类处理', tone: 'warn', items: sortItems(buckets.waiting) },
        { id: 'ended', title: '已结束', sub: 'Attempt 已结束，事件仍可追溯', tone: 'muted', items: sortItems(buckets.ended) },
      ];
      return { groups, counts };
    }

    function visibleGroups(groups) {
      return model.filter === 'all' ? groups : groups.filter((g) => g.id === model.filter);
    }

    function refreshFlat(groups) {
      const flat = [];
      for (const g of groups) for (const it of g.items) flat.push(it.agent.attempt_id);
      model.flat = flat;
      if (!flat.length) model.cursorKey = '';
      else if (!flat.includes(model.cursorKey)) model.cursorKey = flat[0];
      return flat;
    }

    function statsHtml(counts) {
      return html`
        ${statTile({ label: 'Agent Attempt 总数', value: counts.all, sub: counts.harnessCount + ' 种 harness · ' + counts.runCount + ' 次运行', ico: 'bot', act: 'filter', data: 'data-group="all"' })}
        ${statTile({ label: '活跃', value: counts.active, sub: counts.reasoning + ' 推理中 · ' + counts.online + ' 在线', ico: 'activity', toneName: counts.active ? 'ok' : '', act: 'filter', data: 'data-group="active"' })}
        ${statTile({ label: '等待人类', value: counts.waiting, sub: counts.waiting ? '阶段在等人处理' : '没有等待项', ico: 'user', toneName: counts.waiting ? 'warn' : '', act: 'filter', data: 'data-group="waiting"' })}
        ${statTile({ label: '已结束', value: counts.ended, sub: counts.endedBad ? counts.endedBad + ' 个异常结束' : (counts.ended ? '全部正常结束' : '还没有结束的'), ico: 'flag', toneName: counts.endedBad ? 'bad' : '', act: 'filter', data: 'data-group="ended"' })}
      `;
    }

    function segHtml(counts) {
      const defs = [['all', '全部', counts.all], ['active', '活跃', counts.active], ['waiting', '等待人类', counts.waiting], ['ended', '已结束', counts.ended]];
      return html`${defs.map(([id, label, n]) => html`<button type="button" class="seg-btn${model.filter === id ? ' active' : ''}" data-act="filter" data-group="${id}" aria-pressed="${model.filter === id ? 'true' : 'false'}">${label}<span class="agent-seg-n">${n}</span></button>`)}`;
    }

    function groupHtml(g) {
      if (!g.items.length) return '';
      return html`<section class="agent-group" data-group="${g.id}">
        <div class="agent-group-head">
          <span class="agent-group-dot ${g.tone}"></span>
          <span class="agent-group-title">${g.title}</span>
          <span class="agent-group-count" data-gcount>${g.items.length}</span>
          <span class="agent-group-sub">${g.sub}</span>
        </div>
        <div class="agent-grid" data-grid="${g.id}">
          ${g.items.map((it) => agentCard(it.agent, it.ex, it.runMeta, { cursor: it.agent.attempt_id === model.cursorKey }))}
        </div>
      </section>`;
    }

    function resultsHtml(groups) {
      const searching = !!(String(model.q || '').trim());
      const anyShown = groups.some((g) => g.items.length);
      if (!model.agents.length) {
        return emptyState({
          ico: 'bot',
          title: '还没有 Agent Attempt',
          sub: '运行一个工作流后，这里会从事件流重建每个尝试的状态、身份、最近动作与相对时间。内置 demo 演练可以离线跑通。',
          actions: html`<button type="button" class="btn btn-primary" data-act="new-run">${icon('plus', 14)}发起新运行</button><button type="button" class="btn" data-act="go-runs">${icon('play', 14)}打开运行控制台</button>`,
        });
      }
      if (!anyShown) {
        return emptyState({
          ico: 'search',
          title: '没有匹配的 Agent',
          sub: searching ? '换个关键词试试，或清除搜索与筛选。' : '这个分组里暂时没有 Agent。',
          actions: html`<button type="button" class="btn btn-sm" data-act="clear-filters">${icon('filter', 13)}清除筛选</button>`,
          small: true,
        });
      }
      return html`${groups.map(groupHtml)}`;
    }

    function pageHtml() {
      const data = groupsData();
      const groups = visibleGroups(data.groups);
      refreshFlat(groups);
      const bodyHtml = resultsHtml(groups);
      return html`<div class="agent-page" id="agentPage">
        <div class="agent-stats">${statsHtml(data.counts)}</div>
        <div class="agent-toolbar toolbar">
          <div class="segmented agent-seg" role="group" aria-label="按状态筛选">${segHtml(data.counts)}</div>
          <div class="agent-search">${icon('search', 13)}<input class="input input-sm" id="agentSearch" type="search" placeholder="搜索 Agent、角色、harness、模型、运行…" value="${model.q}" spellcheck="false" autocomplete="off" aria-label="搜索 Agent"></div>
          <span class="spacer"></span>
          <span class="hint">${icon('activity', 12)} 从事件流重建${model.liveTick ? ' · 实时更新中' : ''}</span>
          <button type="button" class="btn btn-sm" data-act="refresh">${icon('refresh', 13)}刷新</button>
        </div>
        <div class="agent-results" id="agentResults">${bodyHtml}</div>
      </div>`;
    }

    // 搜索只重绘结果区与计数，不重建输入框，避免中文输入法与光标被打断。
    function renderResults() {
      const host = $('#agentResults');
      if (!host) {
        fullRender();
        return;
      }
      const data = groupsData();
      const groups = visibleGroups(data.groups);
      refreshFlat(groups);
      host.innerHTML = String(resultsHtml(groups));
      updateStatsBar();
    }

    function fullRender() {
      const active = document.activeElement;
      const keepId = active && container.contains(active) && active.id ? active.id : '';
      let pos = null;
      if (keepId) {
        try {
          if (typeof active.selectionStart === 'number') pos = active.selectionStart;
        } catch (_) {
          pos = null;
        }
      }
      setHtml(container, pageHtml());
      if (keepId) {
        const el = container.querySelector('#' + keepId);
        if (el && el.focus) {
          el.focus({ preventScroll: true });
          if (pos !== null && typeof el.setSelectionRange === 'function') {
            try {
              el.setSelectionRange(pos, pos);
            } catch (_) {
              /* 忽略 */
            }
          }
        }
      }
    }

    function updateStatsBar() {
      const data = groupsData();
      const statsEl = $('.agent-stats');
      if (statsEl) setHtml(statsEl, statsHtml(data.counts));
      const segEl = $('.agent-seg');
      if (segEl) setHtml(segEl, segHtml(data.counts));
    }

    function refreshGroupCounts() {
      for (const sec of container.querySelectorAll('.agent-group[data-group]')) {
        const grid = sec.querySelector('.agent-grid');
        const cnt = sec.querySelector('[data-gcount]');
        if (grid && cnt) cnt.textContent = String(grid.children.length);
      }
    }

    function reorderGrids() {
      const data = groupsData();
      for (const g of data.groups) {
        const grid = container.querySelector('.agent-grid[data-grid="' + g.id + '"]');
        if (!grid) continue;
        const cards = new Map();
        for (const c of Array.from(grid.children)) cards.set(c.dataset.attempt, c);
        for (const it of g.items) {
          const c = cards.get(it.agent.attempt_id);
          if (c) {
            grid.appendChild(c);
            cards.delete(it.agent.attempt_id);
          }
        }
        for (const c of cards.values()) grid.appendChild(c);
      }
      const visible = visibleGroups(data.groups);
      refreshFlat(visible);
      for (const c of container.querySelectorAll('.agent-card')) {
        c.classList.toggle('cursor', c.dataset.attempt === model.cursorKey);
      }
    }

    // 局部更新：只替换受影响的那几张卡片；分组变化时退回整页重绘。
    function applyCardUpdates(touched) {
      const existing = new Map();
      for (const c of container.querySelectorAll('.agent-card')) existing.set(c.dataset.attempt, c);
      for (const attemptId of touched) {
        const agent = model.agents.find((a) => a.attempt_id === attemptId);
        if (!agent) continue; // 新 Attempt 由 handleLive 的 needReload 分支整页重载
        const ex = extraFor(model, agent);
        const st = deriveStatus(agent, ex);
        const nextGroup = groupOfKey(st);
        const prevGroup = model.groupByAttempt.get(attemptId);
        if (prevGroup !== nextGroup) {
          rebuildGroupIndex();
          fullRender();
          return;
        }
        if (model.filter !== 'all' && model.filter !== nextGroup) {
          fullRender();
          return;
        }
        const el = existing.get(attemptId);
        if (!el) {
          rebuildGroupIndex();
          fullRender();
          return;
        }
        const fresh = node(agentCard(agent, ex, model.runs.get(agent.run_id) || null, { cursor: attemptId === model.cursorKey }));
        fresh.classList.add('flash');
        el.replaceWith(fresh);
      }
      reorderGrids();
      updateStatsBar();
      refreshGroupCounts();
    }

    // ---------- 实时 ----------
    let reloadTimer = null;

    function scheduleReload(delay) {
      if (reloadTimer) return;
      reloadTimer = setTimeout(async () => {
        reloadTimer = null;
        if (signal.aborted) return;
        try {
          await loadAll(signal);
          if (signal.aborted) return;
          fullRender();
        } catch (err) {
          if (!(err && err.aborted) && !signal.aborted) {
            /* 保留下次事件或手动刷新再试 */
          }
        }
      }, delay === undefined ? RELOAD_DELAY : delay);
    }

    function handleLive(batch) {
      if (!Array.isArray(batch) || !batch.length || signal.aborted) return;
      const touched = new Set();
      let needReload = false;
      for (const ev of batch) {
        if (!ev || !ev.type) continue;
        const key = overlayApply(model.overlay, ev);
        if (key && key.indexOf('stage:') !== 0 && model.agents.some((a) => a.attempt_id === key)) touched.add(key);
        if (ev.type === 'attempt.state.changed' && ev.attempt_id) {
          const agent = model.agents.find((a) => a.attempt_id === ev.attempt_id);
          if (agent) {
            const to = ev.payload && ev.payload.to;
            if (to && agent.state !== to) {
              agent.state = to;
              touched.add(ev.attempt_id);
            }
            if (ev.agent_id && agent.agent_id !== ev.agent_id) {
              agent.agent_id = ev.agent_id;
              touched.add(ev.attempt_id);
            }
          } else {
            needReload = true;
          }
        } else if (ev.type === 'stage.dispatched' || ev.type === 'acp.session.created') {
          if (ev.attempt_id && !model.agents.some((a) => a.attempt_id === ev.attempt_id)) needReload = true;
        }
        if (ev.stage_id && (ev.type === 'stage.state.changed' || ev.type === 'stage.dispatched')) {
          for (const a of model.agents) if (a.stage_id === ev.stage_id) touched.add(a.attempt_id);
        }
        if (ev.run_id && !model.runs.has(ev.run_id)) needReload = true;
      }
      if (needReload) {
        scheduleReload();
        return;
      }
      if (!touched.size) return;
      model.liveTick = true;
      applyCardUpdates(touched);
    }

    // ---------- 键盘与筛选 ----------
    function moveCursor(delta) {
      refreshFlat(visibleGroups(groupsData().groups));
      const flat = model.flat;
      if (!flat.length) return;
      let idx = flat.indexOf(model.cursorKey);
      idx = idx < 0 ? 0 : (idx + delta + flat.length) % flat.length;
      model.cursorKey = flat[idx];
      let target = null;
      for (const c of container.querySelectorAll('.agent-card')) {
        const on = c.dataset.attempt === model.cursorKey;
        c.classList.toggle('cursor', on);
        if (on) target = c;
      }
      if (target && target.scrollIntoView) target.scrollIntoView({ block: 'nearest' });
    }

    function openCursor() {
      refreshFlat(visibleGroups(groupsData().groups));
      const key = model.cursorKey || model.flat[0];
      if (!key) return;
      const agent = model.agents.find((a) => a.attempt_id === key);
      if (agent) openAgentDrawer(agent);
    }

    function setFilter(group) {
      model.filter = group || 'all';
      model.cursorKey = '';
      fullRender();
    }

    function startNewRun() {
      const wfs = (state.boot && state.boot.workflows) || [];
      if (wfs.length === 1 && wfs[0].id) setIntent({ type: 'run', workflowId: wfs[0].id });
      else setIntent({ type: 'run' });
      navigate('/workflows');
    }

    async function reloadFromServer(quiet) {
      try {
        await loadAll(signal);
        if (signal.aborted) return;
        fullRender();
        if (!quiet) toast('值班台已刷新', 'ok');
      } catch (err) {
        if (!(err && err.aborted) && !signal.aborted) toast(err.message || String(err), 'bad', { title: '刷新失败' });
      }
    }

    // ---------- 详情抽屉 ----------
    async function openAgentDrawer(initialAgent) {
      const cur = model.agents.find((a) => a.attempt_id === initialAgent.attempt_id) || initialAgent;
      const ex0 = extraFor(model, cur);
      const runMeta0 = model.runs.get(cur.run_id) || null;
      const title = roleTitle(cur, ex0);
      const subParts = [];
      if (runMeta0) subParts.push(runMeta0.workflow_name || runMeta0.workflow_id || '');
      if (cur.run_id) subParts.push(shortId(cur.run_id, 18));
      const evMap = new Map();
      let detail = null;
      let stageDetail = null;
      let err = null;
      let offLive = null;
      let offToggle = null;
      let offCopy = null;
      let offActs = null;

      const drawer = openDrawer({
        kicker: 'Agent Attempt · 从事件流重建',
        title,
        subtitle: subParts.filter(Boolean).join(' · '),
        size: 'lg',
        body: loadingBox('正在读取 Agent 事件…'),
        actions: [
          { id: 'close', label: '关闭', kind: 'ghost' },
          cur.run_id ? {
            id: 'run',
            label: '打开所属运行',
            kind: 'primary',
            icon: 'play',
            onClick: () => {
              navigate('/runs/' + encodeURIComponent(cur.run_id));
            },
          } : null,
        ].filter(Boolean),
        onClose: () => {
          if (offLive) offLive();
          if (offToggle) offToggle();
          if (offCopy) offCopy();
          if (offActs) offActs();
        },
      });
      offCopy = bindCopy(drawer.el);
      offActs = acts(drawer.el, {
        'open-artifact': (el, ev, ds) => {
          if (ds.artifactId) openArtifactDrawer(ds.artifactId, { name: ds.artifactName || '', bytes: Number(ds.artifactBytes || 0) });
        },
      });
      offToggle = bindEventToggles(drawer.el, (seq) => evMap.get(seq));

      try {
        const [agRes, stRes] = await Promise.all([
          cur.agent_id
            ? get('/api/agents/' + encodeURIComponent(cur.agent_id))
            : Promise.resolve(null),
          cur.stage_id
            ? get('/api/stages/' + encodeURIComponent(cur.stage_id)).catch((e) => {
                if (e && e.aborted) throw e;
                return null;
              })
            : Promise.resolve(null),
        ]);
        detail = agRes;
        stageDetail = stRes;
      } catch (e) {
        err = e;
      }
      if (!document.contains(drawer.el)) return;

      function identityBadges(ex, fresh) {
        const items = [ex && ex.harness || fresh.harness, ex && ex.provider || fresh.provider, ex && ex.model || fresh.model].filter(Boolean);
        return items.length ? html`${items.map((x) => badge(x, ''))}` : html`<span class="muted">未绑定（按默认）</span>`;
      }

      function paint() {
        const fresh = model.agents.find((a) => a.attempt_id === cur.attempt_id) || cur;
        const ex = extraFor(model, fresh) || ex0;
        const runMeta = model.runs.get(fresh.run_id) || runMeta0;
        const st = deriveStatus(fresh, ex);
        const events = (detail && detail.recent_events) || [];
        evMap.clear();
        for (const ev of events) if (ev && ev.seq !== undefined) evMap.set(ev.seq, ev);
        const stageState = (ex && ex.stageState) || '';
        const statusLine = html`<span>${badge(st.label, st.badgeCls)}${st.endReason ? html` <span class="muted">· ${zhEnd(st.endReason)}</span>` : ''}${stageState ? html` <span class="muted">· 阶段 ${zh(stageState)}</span>` : ''}</span>`;
        const stageLine = ex && (ex.nodeId || ex.role)
          ? html`<span>${ex.nodeId ? html`<span class="mono">${ex.nodeId}</span>` : ''}${ex.role ? html`<span class="muted"> · ${ex.role}</span>` : ''}${ex.mode ? html`<span class="muted"> · ${ex.mode}</span>` : ''}</span>`
          : html`<span class="mono">${shortId(fresh.stage_id || '—', 24)}</span>`;
        const runLine = fresh.run_id
          ? html`<span><a href="#/runs/${encodeURIComponent(fresh.run_id)}" title="打开运行控制台">${runMeta ? (runMeta.workflow_name || runMeta.workflow_id || '运行') + ' · ' : ''}${shortId(fresh.run_id, 22)}</a>${runMeta ? html` ${zhBadge(runMeta.state || 'unknown')}` : ''}</span>`
          : '—';
        drawer.setBody(html`<div class="agent-detail">
          <div class="agent-detail-head">
            ${avatar('agent', (ex && ex.role) || fresh.harness || 'A', true)}
            <div class="grow">
              <div class="agent-name"><span class="truncate">${title}</span></div>
              <div class="agent-detail-note">Attempt ${shortId(fresh.attempt_id || '—', 22)} · 状态随事件实时更新</div>
            </div>
            ${badge(st.label, st.badgeCls)}
          </div>
          <div class="agent-detail-section agent-detail-kv">
            ${kv([
              ['状态', statusLine],
              ['agent_id', fresh.agent_id ? copyable(fresh.agent_id) : '—'],
              ['attempt_id', copyable(fresh.attempt_id || '—')],
              ['身份', identityBadges(ex, fresh)],
              ['阶段', stageLine],
              ['所属运行', runLine],
              ['最近动作', ex && ex.lastText ? html`<span>${ex.lastLabel ? html`<b>${ex.lastLabel}</b> ` : ''}${ex.lastText}</span>` : '—'],
            ])}
          </div>
          ${stageDetail ? html`<div class="agent-detail-section">
            <div class="section-head"><span class="section-title">所属阶段</span></div>
            <div class="agent-detail-stage">${stageCard(stageDetail)}</div>
          </div>` : ''}
          <div class="agent-detail-section">
            <div class="section-head"><span class="section-title">事件时间线</span><span class="hint">${icon('activity', 12)} 最近 ${events.length} 条 · 实时追加</span></div>
            <div class="agent-tl" id="agentTl">
              ${events.length
                ? events.map((ev) => eventRow(ev))
                : html`<div class="agent-tl-empty">${emptyState({ ico: 'list-checks', title: '这个 Attempt 还没有事件', sub: '事件到达时会实时追加在这里。', small: true })}</div>`}
            </div>
            <div class="agent-detail-note">${err
              ? '详情接口读取失败：' + (err.message || String(err)) + '（以上只显示值班台已缓存的信息）'
              : '点任意事件可展开 payload；按 Esc 或点右上角关闭抽屉。'}</div>
          </div>
        </div>`);
        const tlEl = drawer.el.querySelector('#agentTl');
        if (tlEl) tlEl.scrollTop = tlEl.scrollHeight;
      }
      paint();

      offLive = onBus('live:event', (ev) => {
        if (!ev || !ev.type) return;
        const hit = (ev.attempt_id && ev.attempt_id === cur.attempt_id) || (cur.agent_id && ev.agent_id === cur.agent_id);
        if (!hit) return;
        if (ev.seq !== undefined && evMap.has(ev.seq)) return;
        if (ev.seq !== undefined) evMap.set(ev.seq, ev);
        const tlEl = drawer.el.querySelector('#agentTl');
        if (!tlEl) return;
        for (const empty of Array.from(tlEl.querySelectorAll('.agent-tl-empty, .empty'))) empty.remove();
        const row = node(eventRow(ev));
        row.classList.add('enter');
        tlEl.appendChild(row);
        const hint = drawer.el.querySelector('.agent-detail-section .section-head .hint');
        if (hint) hint.innerHTML = String(html`${icon('activity', 12)} 最近 ${evMap.size} 条 · 实时追加`);
        tlEl.scrollTop = tlEl.scrollHeight;
      });
    }

    // ---------- 事件委托 ----------
    cleanup(acts(container, {
      'open-agent': (el, ev, ds) => {
        const agent = model.agents.find((a) => a.attempt_id === ds.attempt)
          || (ds.agentId ? model.agents.find((a) => a.agent_id === ds.agentId) : null);
        if (!agent) return;
        model.cursorKey = agent.attempt_id;
        for (const c of container.querySelectorAll('.agent-card')) c.classList.toggle('cursor', c.dataset.attempt === model.cursorKey);
        openAgentDrawer(agent);
      },
      'open-run': (el, ev, ds) => {
        if (ds.runId) navigate('/runs/' + encodeURIComponent(ds.runId));
      },
      filter: (el, ev, ds) => setFilter(ds.group),
      'clear-filters': () => {
        model.filter = 'all';
        model.q = '';
        const qEl = $('#agentSearch');
        if (qEl) qEl.value = '';
        fullRender();
      },
      refresh: () => reloadFromServer(false),
      retry: () => ctx.refresh(),
      'new-run': () => startNewRun(),
      'go-runs': () => navigate('/runs'),
    }));

    function applySearchValue(el) {
      const next = el.value;
      if (model.q === next) return;
      model.q = next;
      model.cursorKey = '';
      renderResults();
    }

    cleanup(listen(container, 'input', '#agentSearch', (el, ev) => {
      if (ev && ev.isComposing) return; // 输入法组合中先不重绘，等 compositionend
      applySearchValue(el);
    }));
    cleanup(listen(container, 'compositionend', '#agentSearch', (el) => {
      applySearchValue(el);
    }));

    cleanup(bindCopy(container));
    cleanup(onBus('live:batch', handleLive));

    cleanup(bindKey('j', () => moveCursor(1), { scope: 'agents', description: '选择下一个 Agent', group: 'Agent 值班台' }));
    cleanup(bindKey('ArrowDown', () => moveCursor(1), { scope: 'agents', description: '选择下一个 Agent（方向键）', group: 'Agent 值班台' }));
    cleanup(bindKey('k', () => moveCursor(-1), { scope: 'agents', description: '选择上一个 Agent', group: 'Agent 值班台' }));
    cleanup(bindKey('ArrowUp', () => moveCursor(-1), { scope: 'agents', description: '选择上一个 Agent（方向键）', group: 'Agent 值班台' }));
    cleanup(bindKey('Enter', () => openCursor(), { scope: 'agents', description: '打开选中 Agent 的详情', group: 'Agent 值班台' }));
    cleanup(bindKey('/', () => {
      const qEl = $('#agentSearch');
      if (qEl && qEl.focus) {
        qEl.focus();
        if (qEl.select) qEl.select();
      }
    }, { scope: 'agents', description: '搜索 Agent', group: 'Agent 值班台' }));

    cleanup(registerCommands(() => {
      const cmds = [
        {
          id: 'agents:refresh',
          title: '刷新 Agent 值班台',
          hint: '重新读取事件投影',
          group: 'Agent',
          icon: 'refresh',
          keywords: ['agents', 'refresh', '刷新'],
          priority: 2,
          run: () => reloadFromServer(false),
        },
        { id: 'agents:filter:all', title: 'Agent 值班台：查看全部', group: 'Agent', icon: 'bot', keywords: ['agents', 'all', '全部'], run: () => setFilter('all') },
        { id: 'agents:filter:active', title: 'Agent 值班台：只看活跃', group: 'Agent', icon: 'activity', keywords: ['agents', 'active', '活跃'], run: () => setFilter('active') },
        { id: 'agents:filter:waiting', title: 'Agent 值班台：只看等待人类', group: 'Agent', icon: 'user', keywords: ['agents', 'waiting', '等待人类'], run: () => setFilter('waiting') },
        { id: 'agents:filter:ended', title: 'Agent 值班台：只看已结束', group: 'Agent', icon: 'flag', keywords: ['agents', 'ended', '已结束'], run: () => setFilter('ended') },
        { id: 'agents:runs', title: '打开运行控制台', group: '运行', icon: 'play', keywords: ['runs', 'run', '运行'], priority: 3, run: () => navigate('/runs') },
        { id: 'agents:new-run', title: '发起新运行', hint: '跳到工作流页并打开运行面板', group: '运行', icon: 'plus', keywords: ['run', 'new', '新运行'], run: () => startNewRun() },
      ];
      for (const agent of model.agents.slice(0, 30)) {
        const ex = extraFor(model, agent);
        const st = deriveStatus(agent, ex);
        const title = roleTitle(agent, ex);
        cmds.push({
          id: 'agents:open:' + (agent.attempt_id || agent.agent_id),
          title: '查看 Agent：' + title,
          hint: st.label + ' · ' + (agent.harness || 'agent') + ' · ' + shortId(agent.attempt_id || agent.agent_id || '', 14),
          group: 'Agent',
          icon: 'bot',
          keywords: ['agent', agent.agent_id || '', agent.attempt_id || '', agent.run_id || '', agent.stage_id || '', ex && ex.role, ex && ex.nodeId, agent.harness || '', agent.model || ''].filter(Boolean),
          run: () => openAgentDrawer(agent),
        });
      }
      return cmds;
    }));

    const agoTimer = setInterval(() => {
      if (signal.aborted) return;
      for (const el of container.querySelectorAll('[data-ago]')) el.textContent = fmtRelative(el.dataset.ago);
    }, AGO_TICK);
    cleanup(() => clearInterval(agoTimer));
    cleanup(() => {
      if (reloadTimer) clearTimeout(reloadTimer);
    });

    // ---------- 首次加载 ----------
    setHtml(container, html`<div class="loading">${loadingBox('正在读取 Agent 事件投影…')}</div>`);
    try {
      await loadAll(signal);
    } catch (err) {
      if (signal.aborted || (err && err.aborted)) return;
      setHtml(container, errorBox(err, { retry: true, title: '读取 Agent 值班台失败' }));
      return;
    }
    if (signal.aborted) return;
    fullRender();
  },
};
