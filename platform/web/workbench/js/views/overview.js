// 总览：回答「现在需要你处理什么」——先行动清单，再快速开始、本机就绪度与最近活动。
import { html, acts, listen } from '../core/dom.js';
import { icon } from '../core/icons.js';
import { get, post } from '../core/api.js';
import { state, setState, setIntent, harnessList } from '../core/state.js';
import { on } from '../core/bus.js';
import { bindKey } from '../core/keys.js';
import { registerCommands } from '../core/palette.js';
import { navigate } from '../core/router.js';
import { fmtTime, fmtRelative, fmtDuration, fmtNumber, shortId, stateBadge, stateLabel, badge, tone } from '../core/format.js';
import { progress, callout, errorBox, loadingBox, emptyState } from '../core/parts.js';
import { confirmDialog, toast, overlayDepth } from '../core/ui.js';

const SCOPE = 'overview';

let model = null;

function newModel() {
  return {
    loading: true,
    error: null,
    boot: null,
    stats: null,
    wfRoles: {},
    bindingChoice: {},
    quickWfId: '',
    selectedTodo: null,
    inlineConflicts: new Map(),
    acting: new Set(),
  };
}

function actorId() {
  return state.boot?.actor_id || 'local-human';
}

function baseName(p) {
  const parts = String(p || '').split('/').filter(Boolean);
  return parts.length ? parts[parts.length - 1] : '';
}

function trim(text, n) {
  const s = String(text || '');
  return s.length > n ? s.slice(0, n) + '…' : s;
}

function isTyping(target) {
  return !!(target && target.closest && target.closest('input, textarea, select, [contenteditable="true"]'));
}

function riskBadge(risk) {
  const r = String(risk || 'L2').toUpperCase();
  return badge(r, r === 'L3' ? 'bad' : r === 'L1' ? 'info' : 'warn');
}

function requesterText(cmd) {
  const r = (cmd && cmd.requester) || {};
  return (r.type || '—') + ' : ' + (r.id || '—');
}

function expiryInfo(expiresAt) {
  const t = new Date(expiresAt || '').getTime();
  if (!expiresAt || Number.isNaN(t)) return { expired: false, text: '有效期未知' };
  const diff = t - Date.now();
  if (diff <= 0) return { expired: true, text: '已过期' };
  return { expired: false, text: fmtDuration(diff) + '后过期' };
}

function summarizeApproval(item) {
  const cmd = item.command || {};
  const params = cmd.params || {};
  const type = item.type || cmd.type || '';
  const target = item.target || cmd.target || {};
  const wf = target.id || baseName(params.flow_pkg) || '—';
  if (type === 'run.start') {
    const env = params.harness_env && typeof params.harness_env === 'object' ? params.harness_env : {};
    const binding = String(params.binding_path || '');
    const demo = String(env.CAFE_DEMO_MODE || '') === '1' || /(^|[-_/])demo\.toml$/.test(binding);
    const parts = ['启动工作流「' + wf + '」', demo ? '离线演练（demo）' : '真实 harness'];
    if (params.project) parts.push('项目 ' + baseName(params.project));
    if (params.binding_path) parts.push('绑定 ' + baseName(params.binding_path));
    if (params.max_stages) parts.push('最多 ' + params.max_stages + ' 阶段');
    const inputs = params.inputs && typeof params.inputs === 'object' ? Object.keys(params.inputs) : [];
    if (inputs.length) parts.push('外部输入：' + inputs.join('、'));
    return parts.join('；');
  }
  if (type === 'run.validate') return '对工作流「' + wf + '」做运行前体检（不启动运行）';
  if (type === 'run.cancel') return '请求取消运行 ' + (params.run_id || target.id || '—') + (params.reason ? '（' + trim(params.reason, 50) + '）' : '');
  if (type === 'agent.send_guidance') {
    const text = String(params.text || '');
    return '向运行 ' + (params.run_id || target.id || '—') + ' 发送人类指导（' + text.length + ' 字）：' + (text ? trim(text, 60) : '（空）');
  }
  if (type === 'binding.apply_update' || type === 'binding.propose_update') {
    const id = target.id || baseName(params.binding_path).replace(/\.toml$/, '') || '—';
    const newText = String(params.new_text || '');
    const count = (newText.match(/^\[roles\./gm) || []).length;
    return (type === 'binding.propose_update' ? '预览绑定 ' : '更新绑定 ') + id + ' 配置' + (count ? '（含 ' + count + ' 个角色）' : '') + '；目标变更后旧批准失效';
  }
  const pairs = [];
  for (const [k, v] of Object.entries(params)) {
    if (pairs.length >= 3) break;
    if (v == null || typeof v === 'object') continue;
    pairs.push(k + '=' + trim(v, 40));
  }
  if (pairs.length) return pairs.join('；');
  return cmd.request_reason || cmd.reason || '没有可摘要的参数';
}

function explainCode(code, reason) {
  const key = String(code || '');
  const map = {
    expired: '审批已过期，服务端拒绝了这次操作；请让发起方重新提议。',
    approval_expired: '审批已过期，命令没有执行；请让发起方重新提议。',
    action_hash_mismatch: '命令内容已变化（action_hash 不一致），旧批准不再绑定原动作；请刷新并让发起方重新提议。',
    already_decided: '审批已被处理，或命令已不在 proposed 状态。',
    self_approval: '批准人与命令请求人相同，不允许自批。',
    actor_not_human: '只有人类可以批准或拒绝命令。',
    revision_conflict: '目标 revision 已变化（expected_revision 与当前不一致），旧计划被拒绝。',
    conflict: '目标 revision 已变化或目标正被占用，旧计划被拒绝。',
    target_busy: '同一个目标上还有别的活动命令。',
    not_found: '审批或命令不存在，可能已被处理，请刷新。',
    failed: '操作失败，详见审批收件箱的命令账本。',
  };
  if (map[key]) return map[key];
  if (reason) return String(reason);
  return key ? '操作未通过（' + key + '）' : '操作未通过';
}

function checkConflict(item) {
  const cmd = item.command || null;
  const exp = expiryInfo(item.expires_at);
  if (!cmd) return { code: 'not_found', reason: '命令记录缺失，请到审批收件箱查看或拒绝。' };
  if (exp.expired) return { code: 'expired', reason: '审批已过期，需让发起方重新提议。' };
  if (cmd.state && cmd.state !== 'proposed') return { code: 'already_decided', reason: '命令状态已变为「' + stateLabel(cmd.state) + '」，请刷新。' };
  return null;
}

function runProgress(run) {
  const s = String(run.state || '').toLowerCase();
  if (typeof run.progress === 'number') return { pct: Math.max(0, Math.min(100, run.progress)), tone: tone(s) || '' };
  if (s === 'succeeded') return { pct: 100, tone: 'ok' };
  if (['failed', 'blocked', 'cancelled', 'aborted'].includes(s)) return { pct: 100, tone: 'bad' };
  if (['waiting_human', 'waiting_permission'].includes(s)) return { pct: 60, tone: 'warn' };
  if (['running', 'executing', 'gating', 'dispatching', 'starting', 'cancelling'].includes(s)) return { pct: 45, tone: 'warn' };
  if (['queued', 'created', 'initialized', 'pending'].includes(s)) return { pct: 15, tone: 'warn' };
  return { pct: 0, tone: '' };
}

function riskTone(risk) {
  const r = String(risk || 'L2').toUpperCase();
  return r === 'L3' ? 'bad' : r === 'L1' ? 'info' : 'warn';
}

export default {
  title: '总览',
  subtitle: '现在需要你处理什么：先看待审批与需要介入的运行，再看快速开始、本机就绪度与最近活动',
  scope: SCOPE,

  async render(ctx) {
    const { container } = ctx;
    model = newModel();

    const pendingList = () => (model.boot?.approvals?.approvals) || [];
    const approvedList = () => (model.boot?.approvals?.approved_commands) || [];
    const runsList = () => model.boot?.runs || [];
    const workflowsList = () => model.boot?.workflows || [];
    const bindingsList = () => model.boot?.bindings || [];
    const statsData = () => model.stats || null;

    function todoApprovalHtml(item) {
      const cmd = item.command || {};
      const type = item.type || cmd.type || 'command';
      const risk = item.risk || cmd.risk || 'L2';
      const target = item.target || cmd.target || {};
      const exp = expiryInfo(item.expires_at);
      const conflict = model.inlineConflicts.get(item.approval_id) || null;
      const baseConflict = conflict || checkConflict(item);
      const blocked = !!baseConflict;
      const busy = model.acting.has(item.approval_id);
      const todoId = 'approval:' + item.approval_id;
      const active = model.selectedTodo === todoId;
      const focusKey = item.command_id || item.approval_id || '';
      const conflictText = baseConflict ? explainCode(baseConflict.code, baseConflict.reason) : '';
      const cls = 'ov-todo-item ov-todo-approval' + (active ? ' active' : '') + (blocked ? ' blocked' : '');
      return html`
        <div class="${cls}" data-todo-id="${todoId}" tabindex="-1">
          <div class="ov-todo-main">
            <div class="ov-todo-title">
              <span class="badge mono">${icon('terminal', 12)}${type}</span>
              ${riskBadge(risk)}
              <span class="badge">${(target.kind || '—') + ' / ' + (target.id || '—')}</span>
              <span class="ov-expire${exp.expired ? ' bad' : ''}">${icon('clock', 12)}${exp.text}</span>
            </div>
            <div class="ov-todo-sub break">${summarizeApproval(item)}</div>
            ${blocked ? html`<div class="ov-todo-conflict">${icon('alert', 13)}<span>${conflictText}</span></div>` : ''}
            <div class="ov-todo-meta meta-row">
              <span>command <b class="mono">${shortId(item.command_id || cmd.command_id || '', 18)}</b></span>
              <span>action_hash <b class="mono">${shortId(item.action_hash || cmd.action_hash || '', 16)}</b></span>
              <span>发起者 <b>${requesterText(cmd)}</b></span>
              <span>到期 <b>${fmtTime(item.expires_at, false)}</b></span>
            </div>
          </div>
          <div class="ov-todo-actions">
            <a class="btn btn-sm" href="#/approvals?focus=${encodeURIComponent(focusKey)}">去审批</a>
            <button type="button" class="btn btn-primary btn-sm" data-act="inline-approve" data-id="${item.approval_id}" ${blocked || busy ? 'disabled' : ''}>${icon('shield-check', 13)}就地批准并执行</button>
          </div>
        </div>`;
    }

    function todoRunHtml(run, label, kind) {
      const todoId = 'run:' + run.run_id;
      const active = model.selectedTodo === todoId;
      const cls = 'ov-todo-item ov-todo-' + kind + (active ? ' active' : '');
      const meta = ['活跃 Agent ' + (run.active_agents ?? 0), '更新于 ' + fmtRelative(run.updated_at || run.created_at)];
      return html`
        <div class="${cls}" data-todo-id="${todoId}" tabindex="-1">
          <div class="ov-todo-main">
            <div class="ov-todo-title">
              <span class="ov-run-name strong truncate">${run.workflow_name || run.workflow_id || '运行'}</span>
              ${stateBadge(run.state)}
              <span class="mono faint">${shortId(run.run_id, 18)}</span>
            </div>
            <div class="ov-todo-sub break">${run.reason || (kind === 'waiting' ? '等待人类介入或授权后继续' : '运行失败或阻塞，需要查看原因')}</div>
            <div class="ov-todo-meta meta-row">${meta.map((m) => html`<span>${m}</span>`)}</div>
          </div>
          <div class="ov-todo-actions">
            <a class="btn ${kind === 'bad' ? 'btn-soft' : 'btn-primary'} btn-sm" href="#/runs/${encodeURIComponent(run.run_id)}">${icon('arrow-right', 13)}${label}</a>
          </div>
        </div>`;
    }

    function bindingCoverage(wf) {
      const bindings = bindingsList();
      const roles = Array.isArray(model.wfRoles[wf.id]) ? model.wfRoles[wf.id] : null;
      let chosen = model.bindingChoice[wf.id];
      if (!chosen || !bindings.some((b) => b.id === chosen)) {
        if (bindings.length) {
          let best = null;
          let bestScore = -1;
          for (const b of bindings) {
            const br = Object.keys(b.roles || {});
            const hits = roles ? roles.filter((r) => br.includes(r)).length : 0;
            const score = hits * 2 + (b.id === wf.id ? 1 : 0);
            if (score > bestScore) {
              bestScore = score;
              best = b;
            }
          }
          chosen = best ? best.id : bindings[0].id;
          model.bindingChoice[wf.id] = chosen;
        } else {
          chosen = '';
        }
      }
      const binding = bindings.find((b) => b.id === chosen) || null;
      const boundRoles = binding ? Object.keys(binding.roles || {}) : [];
      const unbound = roles ? roles.filter((r) => !boundRoles.includes(r)) : [];
      const covered = roles ? roles.length - unbound.length : 0;
      return { chosen, binding, roles, unbound, covered };
    }

    function bindingUnboundInner(cov) {
      if (cov.roles == null) return html`<span class="hint">读不到这个工作流的角色声明，无法核对绑定覆盖率。</span>`;
      if (cov.unbound.length) {
        return html`
          <span class="hint">未绑定角色：</span>
          ${cov.unbound.slice(0, 10).map((r) => html`<span class="badge warn mono">${r}</span>`)}
          ${cov.unbound.length > 10 ? html`<span class="badge">+${cov.unbound.length - 10}</span>` : ''}`;
      }
      return html`<span class="badge ok">${icon('check', 11)}全部角色已绑定</span>`;
    }

    function wfBindingRow(wf, cov) {
      const bindings = bindingsList();
      const hasUnbound = !!(cov.roles && cov.unbound.length);
      return html`
        <div class="ov-binding-row" data-wf-id="${wf.id}">
          <div class="ov-binding-main">
            <div class="ov-binding-title">
              <span class="strong truncate">${wf.name || wf.id}</span>
              <span class="badge mono">${wf.id}</span>
              ${wf.validation && wf.validation.ok === false ? badge((wf.validation.errors || 0) + ' 项校验错误', 'bad') : ''}
            </div>
            <div class="ov-binding-sub">
              ${bindings.length
                ? html`
                    <span class="hint">绑定</span>
                    <select class="select select-sm ov-binding-select" data-ov-binding="${wf.id}" aria-label="选择 ${wf.id} 的对照绑定">
                      ${bindings.map((b) => html`<option value="${b.id}" ${b.id === cov.chosen ? 'selected' : ''}>${b.id}（${Object.keys(b.roles || {}).length} 角色）</option>`)}
                    </select>`
                : html`<span class="badge warn">没有本机绑定</span>`}
              <span data-ov-cov>${cov.roles == null
                ? badge('角色列表读取失败', 'warn')
                : html`<span class="badge ${hasUnbound ? 'warn' : 'ok'}">覆盖 ${cov.covered} / ${cov.roles.length} 角色</span>`}</span>
            </div>
            <div class="ov-unbound" data-ov-unbound>${bindingUnboundInner(cov)}</div>
          </div>
          <a class="btn btn-sm${hasUnbound || cov.roles == null ? ' btn-soft' : ''}" data-ov-action href="#/workflows/${encodeURIComponent(wf.id)}">${hasUnbound || cov.roles == null ? '去配置绑定' : '打开工作流'}</a>
        </div>`;
    }

    // 切换对照绑定后只更新这一行的覆盖率徽章、未绑定角色与按钮文案，不整页重绘，保留下拉焦点与滚动位置。
    function updateBindingRow(wfId) {
      const wf = workflowsList().find((w) => w.id === wfId);
      const row = Array.from(container.querySelectorAll('.ov-binding-row')).find((el) => el.dataset.wfId === wfId);
      if (!wf || !row) {
        render();
        return;
      }
      const cov = bindingCoverage(wf);
      const hasUnbound = !!(cov.roles && cov.unbound.length);
      const covEl = row.querySelector('[data-ov-cov]');
      if (covEl) {
        covEl.innerHTML = String(cov.roles == null
          ? badge('角色列表读取失败', 'warn')
          : html`<span class="badge ${hasUnbound ? 'warn' : 'ok'}">覆盖 ${cov.covered} / ${cov.roles.length} 角色</span>`);
      }
      const unboundEl = row.querySelector('[data-ov-unbound]');
      if (unboundEl) unboundEl.innerHTML = String(bindingUnboundInner(cov));
      const actEl = row.querySelector('[data-ov-action]');
      if (actEl) {
        const needConfig = hasUnbound || cov.roles == null;
        actEl.className = 'btn btn-sm' + (needConfig ? ' btn-soft' : '');
        actEl.textContent = needConfig ? '去配置绑定' : '打开工作流';
      }
    }

    function runRowHtml(run) {
      const prog = runProgress(run);
      const active = Number(run.active_agents || 0);
      return html`
        <a class="ov-run-row" href="#/runs/${encodeURIComponent(run.run_id)}">
          <div class="ov-run-row-main">
            <div class="ov-run-row-title">
              <span class="strong truncate">${run.workflow_name || run.workflow_id || '运行'}</span>
              ${stateBadge(run.state)}
            </div>
            <div class="ov-run-row-meta">
              <span class="mono faint">${shortId(run.run_id, 18)}</span>
              <span>${fmtRelative(run.updated_at || run.created_at)}</span>
              <span class="ov-active-agents"><i class="dot ${active ? 'info' : ''}"></i>${active} 个活跃 Agent</span>
            </div>
            <div class="ov-run-progress" title="按运行状态估算的进度：约 ${prog.pct}%">${progress(prog.pct, prog.tone)}</div>
          </div>
          <span class="ov-run-row-go">${icon('chevron-right', 15)}</span>
        </a>`;
    }

    function eventStatsHtml() {
      const stats = statsData();
      if (!stats) return html`<div class="hint">事件统计暂不可用（/api/events/stats 请求失败）。</div>`;
      const entries = Object.entries(stats.types || {});
      if (!entries.length) {
        return html`<div class="hint">还没有事件。发起一次运行后，这里会显示事件类型计数；事件是事实源，页面只是投影。</div>`;
      }
      const max = Math.max(...entries.map(([, c]) => Number(c) || 0), 1);
      const top = entries.slice(0, 7);
      const actors = Object.entries(stats.actors || {});
      const sampledNote = typeof stats.sampled === 'number' && stats.sampled < (stats.total_events || 0)
        ? '统计抽样自 ' + fmtNumber(stats.sampled) + ' / ' + fmtNumber(stats.total_events) + ' 条事件。'
        : '';
      return html`
        <div class="ov-event-list">
          ${top.map(([type, count]) => html`
            <div class="ov-event-row">
              <div class="ov-event-head">
                <span class="mono truncate" title="${type}">${type}</span>
                <span class="ov-event-count">${fmtNumber(count)}</span>
              </div>
              ${progress((Number(count) || 0) / max * 100, '')}
            </div>`)}
        </div>
        ${entries.length > top.length ? html`<div class="hint mt-2">还有 ${entries.length - top.length} 类事件未列出。</div>` : ''}
        ${sampledNote ? html`<div class="hint mt-1">${sampledNote}</div>` : ''}
        ${actors.length ? html`
          <div class="ov-actor-row">
            <span class="hint">按角色：</span>
            ${actors.map(([a, c]) => html`<span class="badge">${a} <b>${fmtNumber(c)}</b></span>`)}
          </div>` : ''}`;
    }

    function render() {
      if (model.loading) {
        container.innerHTML = String(loadingBox('正在汇总待办与本机就绪度…'));
        return;
      }
      if (model.error) {
        container.innerHTML = String(html`<div class="ov-page">${errorBox(model.error, { retry: true, title: '加载总览失败' })}</div>`);
        return;
      }
      const boot = model.boot || {};
      const pending = pendingList();
      const runs = runsList();
      const workflows = workflowsList();
      const bindings = bindingsList();
      const waitingRuns = runs.filter((r) => ['waiting_human', 'waiting_permission'].includes(r.state));
      const badRuns = runs.filter((r) => ['failed', 'blocked'].includes(r.state));
      const totalTodos = pending.length + waitingRuns.length + badRuns.length;
      const harnesses = state.detect?.harnesses || boot.harnesses || harnessList() || [];
      const installedHarnesses = harnesses.filter((h) => h.installed).length;
      const providers = boot.providers || [];
      const passedProviders = providers.filter((p) => p.passed).length;
      const covMap = new Map(workflows.map((wf) => [wf.id, bindingCoverage(wf)]));
      const unboundWorkflows = workflows.filter((wf) => {
        const c = covMap.get(wf.id);
        return !!(c && c.roles && c.unbound.length);
      }).length;
      const unknownRoleWorkflows = workflows.filter((wf) => {
        const c = covMap.get(wf.id);
        return !!(c && c.roles == null);
      }).length;
      const defaultQuickWf = model.quickWfId && workflows.some((wf) => wf.id === model.quickWfId)
        ? model.quickWfId
        : (workflows[0]?.id || '');
      model.quickWfId = defaultQuickWf;
      const recentRuns = runs.slice(0, 8);
      const stats = statsData();
      const realHarnesses = harnesses.filter((h) => h.installed && !h.simulated).length;
      const readyBadge = !workflows.length
        ? badge('暂无工作流', '')
        : unboundWorkflows
          ? badge(unboundWorkflows + ' 个工作流有未绑定角色', 'warn')
          : unknownRoleWorkflows
            ? badge('部分角色列表读取失败', 'warn')
            : badge('全部角色已覆盖', 'ok');

      container.innerHTML = String(html`
        <div class="ov-page">
          <div class="ov-hintbar">
            <span class="ov-hint-main">${icon('target', 14)}<span>先处理需要你介入的待办；页面只是事件与状态的事实投影。</span></span>
            <span class="ov-hint-keys"><kbd>1</kbd>–<kbd>4</kbd> 跳区块 <kbd>j</kbd><kbd>k</kbd> 待办 <kbd>↵</kbd> 进入</span>
            <button type="button" class="btn btn-sm" data-act="refresh">${icon('refresh', 13)}刷新</button>
          </div>

          <section class="ov-section" id="ov-todo">
            <header class="ov-sec-head">
              <div class="ov-sec-title">
                <kbd>1</kbd>
                <h2>需要你处理</h2>
                ${totalTodos ? badge(totalTodos + ' 项待办', 'warn') : badge('一切正常', 'ok')}
              </div>
              <div class="ov-sec-actions">
                <span class="hint">${pending.length} 待审批 · ${waitingRuns.length} 等待人类 · ${badRuns.length} 失败/阻塞</span>
              </div>
            </header>
            ${totalTodos
              ? html`
                  <div class="ov-todo-groups">
                    ${pending.length ? html`
                      <div class="ov-group">
                        <div class="ov-group-head">
                          <span class="ov-group-title">${icon('shield-check', 14)}待审批 <span class="badge warn">${pending.length}</span></span>
                          <a class="btn btn-ghost btn-xs" href="#/approvals">全部待审批 ${icon('arrow-right', 12)}</a>
                        </div>
                        <div class="ov-todo-list">
                          ${pending.slice(0, 4).map((item) => todoApprovalHtml(item))}
                        </div>
                        ${pending.length > 4 ? html`<div class="hint mt-2">还有 ${pending.length - 4} 条待审批，请到审批收件箱逐条处理。</div>` : ''}
                      </div>` : ''}
                    ${waitingRuns.length ? html`
                      <div class="ov-group">
                        <div class="ov-group-head">
                          <span class="ov-group-title">${icon('clock', 14)}等待人类的运行 <span class="badge warn">${waitingRuns.length}</span></span>
                          <a class="btn btn-ghost btn-xs" href="#/runs">全部运行 ${icon('arrow-right', 12)}</a>
                        </div>
                        <div class="ov-todo-list">
                          ${waitingRuns.slice(0, 5).map((run) => todoRunHtml(run, '处理运行', 'waiting'))}
                        </div>
                        ${waitingRuns.length > 5 ? html`<div class="hint mt-2">还有 ${waitingRuns.length - 5} 条等待人类的运行。</div>` : ''}
                      </div>` : ''}
                    ${badRuns.length ? html`
                      <div class="ov-group">
                        <div class="ov-group-head">
                          <span class="ov-group-title">${icon('alert', 14)}失败 / 阻塞的运行 <span class="badge bad">${badRuns.length}</span></span>
                          <a class="btn btn-ghost btn-xs" href="#/runs">全部运行 ${icon('arrow-right', 12)}</a>
                        </div>
                        <div class="ov-todo-list">
                          ${badRuns.slice(0, 5).map((run) => todoRunHtml(run, '查看运行', 'bad'))}
                        </div>
                        ${badRuns.length > 5 ? html`<div class="hint mt-2">还有 ${badRuns.length - 5} 条失败/阻塞的运行。</div>` : ''}
                      </div>` : ''}
                  </div>`
              : callout({
                  toneName: 'ok',
                  ico: 'check',
                  title: '一切正常',
                  text: '没有待审批命令，也没有等待人类或失败/阻塞的运行。可以从快速开始发起一次新的运行，或打开 Harness 启动台。',
                  actions: html`
                    <button type="button" class="btn btn-soft btn-sm" data-act="jump-quick">${icon('play', 13)}去快速开始</button>
                    <button type="button" class="btn btn-sm" data-act="quick-harness">${icon('terminal', 13)}打开 Harness 启动台</button>`,
                })}
          </section>

          <section class="ov-section" id="ov-quick">
            <header class="ov-sec-head">
              <div class="ov-sec-title"><kbd>2</kbd><h2>快速开始</h2></div>
              <div class="ov-sec-actions"><span class="hint">写操作都会走命令：L2 需要人类批准</span></div>
            </header>
            <div class="ov-quick-grid">
              <div class="card ov-quick-card">
                <div class="ov-quick-ico">${icon('play', 16)}</div>
                <div class="ov-quick-main">
                  <div class="ov-quick-title">运行一个工作流</div>
                  <div class="ov-quick-sub">选一个工作流，跳到画布并预填运行面板；正式运行是 L2 命令，需要你批准。</div>
                  <div class="ov-quick-row">
                    <select class="select select-sm" id="ovQuickWf" aria-label="选择要运行的工作流" ${workflows.length ? '' : 'disabled'}>
                      ${workflows.length
                        ? workflows.map((wf) => html`<option value="${wf.id}" ${wf.id === defaultQuickWf ? 'selected' : ''}>${(wf.name || wf.id) + '（' + (wf.node_count || 0) + ' 节点）'}</option>`)
                        : html`<option value="">还没有工作流</option>`}
                    </select>
                    <button type="button" class="btn btn-primary btn-sm" data-act="quick-run" ${workflows.length ? '' : 'disabled'}>${icon('play', 13)}运行</button>
                  </div>
                </div>
              </div>
              <div class="card ov-quick-card">
                <div class="ov-quick-ico">${icon('plus', 16)}</div>
                <div class="ov-quick-main">
                  <div class="ov-quick-title">新建工作流</div>
                  <div class="ov-quick-sub">从空白模板开始，或在工作流页导入分享包。</div>
                  <div class="ov-quick-row">
                    <button type="button" class="btn btn-sm" data-act="quick-new">${icon('plus', 13)}新建工作流</button>
                  </div>
                </div>
              </div>
              <div class="card ov-quick-card">
                <div class="ov-quick-ico">${icon('terminal', 16)}</div>
                <div class="ov-quick-main">
                  <div class="ov-quick-title">Harness 启动台</div>
                  <div class="ov-quick-sub">探测本机 CLI，在终端里拉起 Kimi / Codex / Claude Code 等。</div>
                  <div class="ov-quick-row">
                    <button type="button" class="btn btn-sm" data-act="quick-harness">${icon('terminal', 13)}打开启动台</button>
                  </div>
                </div>
              </div>
              <div class="card ov-quick-card">
                <div class="ov-quick-ico">${icon('share', 16)}</div>
                <div class="ov-quick-main">
                  <div class="ov-quick-title">导入分享包</div>
                  <div class="ov-quick-sub">分享包不带走密钥与绝对路径；导入前先体检。</div>
                  <div class="ov-quick-row">
                    <button type="button" class="btn btn-sm" data-act="quick-share">${icon('share', 13)}去分享 / 导入</button>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <section class="ov-section" id="ov-ready">
            <header class="ov-sec-head">
              <div class="ov-sec-title"><kbd>3</kbd><h2>本机就绪度</h2></div>
              <div class="ov-sec-actions"><a class="btn btn-sm" href="#/providers">${icon('plug', 13)}Provider 与四道闸</a></div>
            </header>
            <div class="ov-ready-grid">
              <div class="card ov-ready-card">
                <header class="ov-ready-head">
                  <span class="ov-ready-title">${icon('terminal', 14)}Harness</span>
                  ${badge(installedHarnesses + ' / ' + harnesses.length + ' 已安装', installedHarnesses ? 'ok' : 'warn')}
                </header>
                <div class="ov-ready-body">
                  ${harnesses.length
                    ? html`
                        <div class="chip-row">
                          ${harnesses.map((h) => html`
                            <span class="chip ov-harness-chip ${h.installed ? (h.simulated ? 'sim' : 'on') : 'off'}" title="${h.path || ''}">
                              <i class="dot ${h.simulated ? 'warn' : h.installed ? 'ok' : ''}"></i>${h.name}<span class="faint">${h.simulated ? '内置演练' : h.installed ? '已安装' : '未安装'}</span>
                            </span>`)}
                        </div>
                        <div class="hint mt-2">真实可启动 CLI ${realHarnesses} 个（不含内置演练）。</div>`
                    : html`<div class="hint">还没有探测结果，去启动台点「重新探测」。</div>`}
                  <div class="ov-ready-foot">
                    <button type="button" class="btn btn-sm" data-act="quick-harness">${icon('terminal', 13)}打开 Harness 启动台</button>
                  </div>
                </div>
              </div>

              <div class="card ov-ready-card">
                <header class="ov-ready-head">
                  <span class="ov-ready-title">${icon('plug', 14)}Provider 四道闸</span>
                  ${badge(passedProviders + ' / ' + providers.length + ' 通过', providers.length && passedProviders === providers.length ? 'ok' : 'warn')}
                </header>
                <div class="ov-ready-body">
                  ${providers.length
                    ? html`
                        <div class="ov-prov-list">
                          ${providers.slice(0, 6).map((p) => html`
                            <div class="ov-prov-row">
                              <div class="ov-prov-main">
                                <span class="strong truncate">${p.label || p.provider}</span>
                                <span class="mono faint truncate" title="${p.harness + ':' + p.provider + (p.model ? '/' + p.model : '')}">${p.harness}:${p.provider}${p.model ? '/' + p.model : ''}</span>
                              </div>
                              <div class="ov-prov-gates">
                                ${p.passed
                                  ? badge('四道闸通过', 'ok')
                                  : html`
                                      <span class="badge warn">缺 ${(p.missing_gates || []).length} 道闸</span>
                                      ${(p.missing_gates || []).map((g) => html`<span class="badge bad mono">${g}</span>`)}`}
                              </div>
                            </div>`)}
                        </div>
                        ${providers.length > 6 ? html`<div class="hint mt-2">还有 ${providers.length - 6} 个 Provider，详见「Provider 与四道闸」。</div>` : ''}`
                    : html`<div class="hint">还没有 Provider 档案。</div>`}
                  <div class="ov-ready-foot">
                    <a class="btn btn-sm" href="#/providers">${icon('plug', 13)}查看四道闸</a>
                  </div>
                </div>
              </div>

              <div class="card ov-ready-card ov-ready-wide">
                <header class="ov-ready-head">
                  <span class="ov-ready-title">${icon('workflow', 14)}工作流绑定覆盖率</span>
                  ${readyBadge}
                </header>
                <div class="ov-ready-body">
                  ${workflows.length
                    ? html`<div class="ov-binding-list">${workflows.map((wf) => wfBindingRow(wf, covMap.get(wf.id)))}</div>`
                    : emptyState({
                        ico: 'workflow',
                        title: '还没有工作流',
                        sub: '新建一个工作流或导入分享包；绑定覆盖率会在这里逐角色核对。',
                        small: true,
                        actions: html`<button type="button" class="btn btn-sm btn-primary" data-act="quick-new">${icon('plus', 13)}新建工作流</button>`,
                      })}
                  ${bindings.length ? '' : html`<div class="mt-2">${callout({ toneName: 'warn', text: '本机还没有任何绑定文件；工作流运行前需要在工作流页配置绑定。' })}</div>`}
                </div>
              </div>
            </div>
          </section>

          <section class="ov-section" id="ov-recent">
            <header class="ov-sec-head">
              <div class="ov-sec-title"><kbd>4</kbd><h2>最近活动</h2></div>
              <div class="ov-sec-actions">
                <span class="hint">最近 ${runs.length} 条运行 · 事件总数 ${fmtNumber(stats?.total_events || 0)}</span>
                <a class="btn btn-sm" href="#/runs">${icon('play', 13)}全部运行</a>
              </div>
            </header>
            <div class="ov-recent-grid">
              <div class="card ov-recent-card">
                <header class="ov-recent-head">
                  <span class="ov-ready-title">${icon('play', 14)}最近运行</span>
                  <span class="hint">状态 · 进度 · 活跃 Agent · 相对时间</span>
                </header>
                <div class="ov-recent-body">
                  ${recentRuns.length
                    ? html`<div class="ov-run-list">${recentRuns.map(runRowHtml)}</div>`
                    : emptyState({
                        ico: 'play',
                        title: '还没有运行',
                        sub: '从快速开始选一个工作流发起首次运行；运行前需要预检，L2 运行命令会停在审批收件箱等你确认。',
                        small: true,
                        actions: html`<button type="button" class="btn btn-sm btn-primary" data-act="jump-quick">去快速开始</button>`,
                      })}
                </div>
              </div>
              <div class="card ov-recent-card">
                <header class="ov-recent-head">
                  <span class="ov-ready-title">${icon('activity', 14)}事件流摘要</span>
                  <span class="hint">${icon('hash', 12)} 前几类事件计数</span>
                </header>
                <div class="ov-recent-body">${eventStatsHtml()}</div>
              </div>
            </div>
          </section>
        </div>`);
    }

    async function fetchAll(signal) {
      const [boot, stats] = await Promise.all([
        get('/api/bootstrap', { signal }),
        get('/api/events/stats', { signal }).catch(() => null),
      ]);
      if (signal?.aborted) return null;
      const wfs = boot.workflows || [];
      const pairs = await Promise.all(wfs.map(async (wf) => {
        try {
          const d = await get('/api/workflows/' + encodeURIComponent(wf.id), { signal });
          const roles = d.flow && d.flow.roles && typeof d.flow.roles === 'object' ? Object.keys(d.flow.roles) : [];
          return [wf.id, roles];
        } catch (_) {
          return [wf.id, model.wfRoles[wf.id] || null];
        }
      }));
      if (signal?.aborted) return null;
      return { boot, stats, wfRoles: Object.fromEntries(pairs) };
    }

    function applyFetched(data) {
      model.boot = data.boot;
      model.stats = data.stats;
      model.wfRoles = data.wfRoles;
      model.loading = false;
      model.error = null;
      const pending = pendingList();
      for (const key of [...model.inlineConflicts.keys()]) {
        if (!pending.some((x) => x.approval_id === key)) model.inlineConflicts.delete(key);
      }
      setState({ boot: data.boot, ready: true }, 'boot:refresh');
      const cnt = typeof data.boot.approvals?.count === 'number' ? data.boot.approvals.count : pending.length;
      setState({ pendingApprovals: cnt }, 'approvals:count');
    }

    async function initialLoad() {
      model.loading = true;
      model.error = null;
      render();
      try {
        const data = await fetchAll(ctx.signal);
        if (!data || ctx.signal.aborted) return;
        applyFetched(data);
        render();
      } catch (err) {
        if (ctx.signal.aborted || err?.aborted) return;
        model.loading = false;
        model.error = err;
        render();
      }
    }

    async function loadSilent(opts = {}) {
      try {
        const data = await fetchAll(ctx.signal);
        if (!data || ctx.signal.aborted) return;
        applyFetched(data);
        render();
        if (opts.toast) toast('总览已刷新', 'ok');
      } catch (err) {
        if (ctx.signal.aborted || err?.aborted) return;
        if (opts.toast) toast(err?.message || String(err), 'bad', { title: '刷新失败' });
      }
    }

    function selectTodo(id) {
      model.selectedTodo = id;
      for (const el of container.querySelectorAll('.ov-todo-item')) {
        el.classList.toggle('active', el.dataset.todoId === id);
      }
    }

    function moveTodo(delta) {
      const items = Array.from(container.querySelectorAll('.ov-todo-item'));
      if (!items.length) return;
      let idx = items.findIndex((el) => el.dataset.todoId === model.selectedTodo);
      if (idx < 0) idx = delta > 0 ? 0 : items.length - 1;
      else idx = (idx + delta + items.length) % items.length;
      model.selectedTodo = items[idx].dataset.todoId;
      items.forEach((el, i) => el.classList.toggle('active', i === idx));
      items[idx].scrollIntoView({ block: 'nearest' });
    }

    function openTodo(id) {
      if (!id) return;
      if (id.startsWith('approval:')) navigate('/approvals?focus=' + encodeURIComponent(id.slice('approval:'.length)));
      else if (id.startsWith('run:')) navigate('/runs/' + encodeURIComponent(id.slice('run:'.length)));
    }

    function focusEl(el) {
      if (!el || !el.focus) return;
      try {
        el.focus({ preventScroll: true });
      } catch (_) {
        el.focus();
      }
    }

    function jumpSection(key) {
      const ids = { '1': 'ov-todo', '2': 'ov-quick', '3': 'ov-ready', '4': 'ov-recent' };
      const sec = container.querySelector('#' + (ids[key] || 'ov-todo'));
      if (!sec) return;
      sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
      if (key === '1') {
        const first = sec.querySelector('.ov-todo-item');
        if (first) {
          selectTodo(first.dataset.todoId);
          focusEl(first);
          return;
        }
        focusEl(sec.querySelector('button, a'));
        return;
      }
      if (key === '2') {
        focusEl(sec.querySelector('button:not([disabled]), select:not([disabled])'));
        return;
      }
      if (key === '3') {
        const issue = sec.querySelector('.ov-binding-row .btn-soft');
        focusEl(issue || sec.querySelector('.ov-ready-card [data-jump], .ov-ready-card a, .ov-ready-card button'));
        return;
      }
      focusEl(sec.querySelector('.ov-run-row') || sec.querySelector('.ov-sec-actions a, button, a'));
    }

    async function inlineApprove(id) {
      const item = pendingList().find((x) => x.approval_id === id);
      if (!item) return;
      const conflict = model.inlineConflicts.get(id) || checkConflict(item);
      if (conflict) {
        toast(explainCode(conflict.code, conflict.reason), 'warn');
        return;
      }
      const cmd = item.command || {};
      const type = item.type || cmd.type || 'command';
      const target = item.target || cmd.target || {};
      const risk = item.risk || cmd.risk || 'L2';
      const lines = [
        '类型：' + type,
        '目标：' + (target.kind || '—') + ' / ' + (target.id || '—'),
        '风险：' + risk + (risk === 'L2' ? ' · 人类逐次批准' : ''),
        '发起者：' + requesterText(cmd),
        '影响：' + summarizeApproval(item),
        'action_hash：' + shortId(item.action_hash || cmd.action_hash || '—', 26),
        'expected_revision：' + shortId(item.expected_revision || cmd.expected_revision || '—', 26),
      ];
      const ok = await confirmDialog({
        title: '就地批准并执行 L2 命令',
        message: '确认批准并立即执行这条 L2 命令？执行后会真正改动目标并写入事件账本。',
        detail: lines.join('\n'),
        confirmLabel: '批准并执行',
      });
      if (!ok || ctx.signal.aborted) return;
      model.acting.add(id);
      render();
      try {
        const res = await post('/api/approvals/' + encodeURIComponent(id) + '/approve', { execute: true, actor_id: actorId() });
        if (!res.ok) {
          const code = res.code || res.reason || 'failed';
          model.inlineConflicts.set(id, { code, reason: res.reason || res.message || '' });
          toast(explainCode(code, res.reason || res.message), 'bad', { title: '批准未通过' });
        } else {
          const ex = res.execution || null;
          if (ex && ex.ok === false) {
            toast('已批准，但执行失败：' + explainCode(ex.code || ex.reason, ex.reason), 'bad', { title: '执行未成功' });
          } else {
            const runId = ex?.result?.run_id || res.command?.run_id || '';
            toast('已批准并执行：' + type + (runId ? '（运行 ' + runId + '）' : ''), 'ok');
          }
        }
      } catch (err) {
        if (!ctx.signal.aborted) toast(err?.message || String(err), 'bad', { title: '审批请求失败' });
      } finally {
        model.acting.delete(id);
        if (!ctx.signal.aborted) await loadSilent();
      }
    }

    function quickRun() {
      const wfId = model.quickWfId || workflowsList()[0]?.id || '';
      if (!wfId) {
        toast('还没有工作流，先新建一个或导入分享包', 'warn');
        navigate('/workflows');
        return;
      }
      setIntent({ type: 'run', workflowId: wfId });
      navigate('/workflows/' + encodeURIComponent(wfId));
    }

    function quickNew() {
      setIntent({ type: 'new-workflow' });
      navigate('/workflows');
    }

    function quickHarness() {
      navigate('/harness');
    }

    function quickShare() {
      navigate('/share');
    }

    function jumpQuick() {
      const sec = container.querySelector('#ov-quick');
      if (!sec) return;
      sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
      focusEl(sec.querySelector('button:not([disabled]), select:not([disabled])'));
    }

    // ---------------- 事件绑定 ----------------
    ctx.cleanup(acts(container, {
      refresh: () => loadSilent({ toast: true }),
      retry: () => initialLoad(),
      'inline-approve': (el) => inlineApprove(el.dataset.id),
      'quick-run': () => quickRun(),
      'quick-new': () => quickNew(),
      'quick-harness': () => quickHarness(),
      'quick-share': () => quickShare(),
      'jump-quick': () => jumpQuick(),
    }));
    ctx.cleanup(listen(container, 'click', '.ov-todo-item', (el, ev) => {
      if (ev.target.closest('button, a, select, input, textarea')) return;
      selectTodo(el.dataset.todoId);
    }));
    ctx.cleanup(listen(container, 'change', '#ovQuickWf', (el) => { model.quickWfId = el.value; }));
    ctx.cleanup(listen(container, 'change', '[data-ov-binding]', (el) => {
      const wfId = el.dataset.ovBinding;
      if (!wfId) return;
      model.bindingChoice[wfId] = el.value;
      updateBindingRow(wfId);
    }));

    ctx.cleanup(bindKey('1', () => jumpSection('1'), { scope: SCOPE, description: '跳到「需要你处理」', group: '总览' }));
    ctx.cleanup(bindKey('2', () => jumpSection('2'), { scope: SCOPE, description: '跳到「快速开始」', group: '总览' }));
    ctx.cleanup(bindKey('3', () => jumpSection('3'), { scope: SCOPE, description: '跳到「本机就绪度」', group: '总览' }));
    ctx.cleanup(bindKey('4', () => jumpSection('4'), { scope: SCOPE, description: '跳到「最近活动」', group: '总览' }));
    ctx.cleanup(bindKey('j', () => moveTodo(1), { scope: SCOPE, description: '下一个待办', group: '总览' }));
    ctx.cleanup(bindKey('k', () => moveTodo(-1), { scope: SCOPE, description: '上一个待办', group: '总览' }));

    // keys.js 的 comboOf 对 Enter 等长键名未统一小写，这里直接监听兜底。
    ctx.cleanup(on(document, 'keydown', (ev) => {
      if (overlayDepth() > 0) return;
      if (ev.key !== 'Enter' || ev.metaKey || ev.ctrlKey || ev.altKey || ev.shiftKey) return;
      if (isTyping(ev.target)) return;
      if (ev.target && ev.target.closest && ev.target.closest('button, a')) return;
      if (!model.selectedTodo) return;
      ev.preventDefault();
      openTodo(model.selectedTodo);
    }));

    ctx.cleanup(registerCommands(() => {
      const cmds = [
        { id: 'ov:refresh', title: '刷新总览数据', group: '总览', icon: 'refresh', keywords: ['overview', '总览', '刷新'], run: () => loadSilent({ toast: true }) },
        { id: 'ov:todo', title: '跳到需要你处理', group: '总览', icon: 'target', keywords: ['todo', '待办'], run: () => jumpSection('1') },
        { id: 'ov:approvals', title: '打开审批收件箱', group: '总览', icon: 'shield-check', keywords: ['approval', '审批'], run: () => navigate('/approvals') },
        { id: 'ov:quick', title: '跳到快速开始', group: '总览', icon: 'play', keywords: ['quick', '开始'], run: () => jumpSection('2') },
        { id: 'ov:new', title: '新建工作流', group: '总览', icon: 'plus', keywords: ['new', '新建'], run: () => quickNew() },
        { id: 'ov:harness', title: '打开 Harness 启动台', group: '总览', icon: 'terminal', keywords: ['harness'], run: () => quickHarness() },
      ];
      for (const wf of workflowsList()) {
        cmds.push({
          id: 'ov:run:' + wf.id,
          title: '运行工作流：' + (wf.name || wf.id),
          group: '总览',
          icon: 'play',
          keywords: ['run', wf.id],
          run: () => {
            setIntent({ type: 'run', workflowId: wf.id });
            navigate('/workflows/' + encodeURIComponent(wf.id));
          },
        });
      }
      return cmds;
    }));

    let liveTimer = null;
    const scheduleLive = () => {
      if (liveTimer) return;
      liveTimer = setTimeout(() => {
        liveTimer = null;
        if (!model.loading && model.boot && !model.error) loadSilent();
      }, 350);
    };
    ctx.cleanup(on('live:event', (ev) => {
      if (/^(run|approval|command|stage|attempt|artifact|binding|agent\.guidance)\./.test(ev?.type || '')) scheduleLive();
    }));
    ctx.cleanup(on('live:batch', (list) => {
      if ((list || []).some((ev) => /^(run|approval|command|stage|attempt|artifact|binding|agent\.guidance)\./.test(ev?.type || ''))) scheduleLive();
    }));
    ctx.cleanup(on('approvals:count', (payload) => {
      const count = payload && payload.pendingApprovals;
      const cur = pendingList().length;
      if (typeof count === 'number' && count !== cur && !model.loading && model.boot) scheduleLive();
    }));
    ctx.cleanup(on('detect:refresh', () => {
      if (!model.loading && model.boot && !model.error) render();
    }));
    ctx.cleanup(() => { if (liveTimer) clearTimeout(liveTimer); });

    await initialLoad();
  },
};
