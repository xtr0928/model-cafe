// 审批收件箱：L2 命令的人类审批、已批准待执行与命令账本。
import { html, acts, listen } from '../core/dom.js';
import { icon } from '../core/icons.js';
import { get, post } from '../core/api.js';
import { state, setState } from '../core/state.js';
import { on } from '../core/bus.js';
import { bindKey } from '../core/keys.js';
import { registerCommands } from '../core/palette.js';
import { navigate } from '../core/router.js';
import { fmtTime, fmtRelative, fmtDuration, shortId, pretty, stateBadge, stateLabel, badge, tone, diffHtml } from '../core/format.js';
import { callout, errorBox, loadingBox, emptyState, kv, copyable, jsonBlock, bindCopy } from '../core/parts.js';
import { confirmDialog, toast, openModal, overlayDepth } from '../core/ui.js';

const SCOPE = 'approvals';

let model = null;

function newModel() {
  return {
    loading: true,
    error: null,
    pending: [],
    approved: [],
    commands: [],
    runs: [],
    selectedId: null,
    expanded: new Set(),
    acting: new Set(),
    conflicts: new Map(),
    diffs: new Map(),
    diffLoading: new Set(),
    guideRunId: '',
    guideText: '',
    ledgerFilter: 'all',
    focusKey: '',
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
  const cls = r === 'L3' ? 'bad' : r === 'L1' ? 'info' : 'warn';
  return badge(r + (r === 'L2' ? ' · 人类批准' : ''), cls);
}

function requesterText(cmd) {
  const r = (cmd && cmd.requester) || {};
  return (r.type || '—') + ' : ' + (r.id || '—');
}

function bindingRolesFromText(text) {
  const roles = [];
  const re = /^\[roles\.([^\]\s]+)\]/gm;
  let m;
  while ((m = re.exec(String(text || '')))) {
    if (!roles.includes(m[1])) roles.push(m[1]);
  }
  return roles;
}

function expiryInfo(expiresAt) {
  const t = new Date(expiresAt || '').getTime();
  if (!expiresAt || Number.isNaN(t)) return { expired: false, text: '有效期未知', full: '有效期未知' };
  const diff = t - Date.now();
  if (diff <= 0) return { expired: true, text: '已过期', full: '已过期（' + fmtTime(expiresAt) + '）' };
  return { expired: false, text: fmtDuration(diff) + '后过期', full: '剩余 ' + fmtDuration(diff) };
}

function humanMode(params) {
  const env = params && params.harness_env && typeof params.harness_env === 'object' ? params.harness_env : {};
  const binding = String((params && params.binding_path) || '');
  const demo = String(env.CAFE_DEMO_MODE || '') === '1' || /(^|[-_/])demo\.toml$/.test(binding);
  return demo ? '离线演练（demo，不调用模型）' : '真实 harness（会调用本机 CLI / 模型）';
}

function summarizeImpact(item) {
  const cmd = item.command || {};
  const params = cmd.params || {};
  const type = item.type || cmd.type || '';
  const target = item.target || cmd.target || {};
  const wf = target.id || baseName(params.flow_pkg) || '—';
  if (type === 'run.start') {
    const parts = ['启动工作流「' + wf + '」', humanMode(params)];
    if (params.project) parts.push('项目 ' + baseName(params.project));
    if (params.binding_path) parts.push('绑定 ' + baseName(params.binding_path));
    if (params.max_stages) parts.push('最多 ' + params.max_stages + ' 阶段');
    const inputs = params.inputs && typeof params.inputs === 'object' ? Object.keys(params.inputs) : [];
    if (inputs.length) parts.push('外部输入：' + inputs.join('、'));
    if (params.allow_unverified) parts.push('允许未验证能力降级放行');
    if (params.allow_dirty) parts.push('允许脏工作区继续');
    return parts.join('；');
  }
  if (type === 'run.validate') return '对工作流「' + wf + '」做运行前体检（只体检，不启动运行）';
  if (type === 'run.cancel') {
    return '请求取消运行 ' + (params.run_id || target.id || '—') + (params.reason ? '（' + trim(params.reason, 60) + '）' : '');
  }
  if (type === 'agent.send_guidance') {
    const text = String(params.text || '');
    const runId = params.run_id || target.id || '—';
    return '向运行 ' + runId + ' 发送人类指导（' + text.length + ' 字）：' + (text ? trim(text, 80) : '（空）') + (params.stage_id ? '；目标阶段 ' + params.stage_id : '');
  }
  if (type === 'binding.apply_update' || type === 'binding.propose_update') {
    const id = target.id || baseName(params.binding_path).replace(/\.toml$/, '') || '—';
    const newText = String(params.new_text || '');
    const newRoles = bindingRolesFromText(newText);
    const old = (state.boot?.bindings || []).find((b) => b.id === id);
    const oldRoles = old && typeof old.text === 'string' ? bindingRolesFromText(old.text) : [];
    const added = newRoles.filter((r) => !oldRoles.includes(r));
    const removed = oldRoles.filter((r) => !newRoles.includes(r));
    const bits = [];
    if (added.length) bits.push('新增角色 ' + added.slice(0, 6).join('、') + (added.length > 6 ? ' 等 ' + added.length + ' 个' : ''));
    if (removed.length) bits.push('移除角色 ' + removed.slice(0, 6).join('、') + (removed.length > 6 ? ' 等 ' + removed.length + ' 个' : ''));
    const roleCount = newRoles.length ? '（新配置含 ' + newRoles.length + ' 个角色）' : '';
    if (type === 'binding.propose_update') {
      return '预览本机绑定 ' + id + ' 的变更' + roleCount + (bits.length ? '：' + bits.join('，') : '') + '；只算 diff，不落盘';
    }
    return '更新本机绑定 ' + id + ' 的配置' + roleCount + (bits.length ? '：' + bits.join('，') : '') + '；执行前备份原文件并重算文件 revision';
  }
  const pairs = [];
  for (const [k, v] of Object.entries(params)) {
    if (pairs.length >= 4) break;
    if (v == null || typeof v === 'object') continue;
    let text = String(v);
    if (text.length > 60) text = text.slice(0, 60) + '…';
    pairs.push(k + '=' + text);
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
    approval_already_used: '审批已被使用过，一次批准只对一条命令生效。',
    approval_not_granted: '还没有有效的批准，不能执行。',
    self_approval: '批准人与命令请求人相同，不允许自批。',
    actor_not_human: '只有人类可以批准或拒绝命令。',
    revision_conflict: '目标 revision 已变化（expected_revision 与当前不一致），旧计划被拒绝；需要重新提议。',
    conflict: '目标 revision 已变化或目标正被占用，旧计划被拒绝；需要重新提议。',
    target_busy: '同一个目标上还有别的活动命令，稍后重试或等它结束。',
    not_cancellable: '命令正在执行中，不能取消。',
    not_found: '审批或命令不存在，可能已被处理，请刷新列表。',
    assistant_disabled: '当前绑定没有启用助手。',
    invalid_params: '参数不合法，服务端拒绝了这次操作。',
    failed: '操作失败，详见命令账本中的命令记录。',
  };
  if (map[key]) return map[key];
  if (reason) return String(reason);
  return key ? '操作未通过（' + key + '）' : '操作未通过';
}

function unifiedDiff(oldText, newText, label) {
  const a = String(oldText == null ? '' : oldText).split('\n');
  const b = String(newText == null ? '' : newText).split('\n');
  const n = a.length;
  const m = b.length;
  const dp = Array.from({ length: n + 1 }, () => new Int32Array(m + 1));
  for (let i = n - 1; i >= 0; i -= 1) {
    for (let j = m - 1; j >= 0; j -= 1) {
      dp[i][j] = a[i] === b[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    }
  }
  const lines = [];
  let i = 0;
  let j = 0;
  while (i < n && j < m) {
    if (a[i] === b[j]) {
      lines.push(' ' + a[i]);
      i += 1;
      j += 1;
    } else if (dp[i + 1][j] >= dp[i][j + 1]) {
      lines.push('-' + a[i]);
      i += 1;
    } else {
      lines.push('+' + b[j]);
      j += 1;
    }
  }
  while (i < n) { lines.push('-' + a[i]); i += 1; }
  while (j < m) { lines.push('+' + b[j]); j += 1; }
  if (!lines.some((line) => line[0] !== ' ')) return '';
  return ['--- a/' + label, '+++ b/' + label, '@@ -1,' + n + ' +1,' + m + ' @@'].concat(lines).join('\n');
}

function bindingIdOf(item) {
  const cmd = item.command || {};
  const target = item.target || cmd.target || {};
  const params = cmd.params || {};
  return target.id || baseName(params.binding_path).replace(/\.toml$/, '');
}

async function diffFor(item, signal) {
  const cmd = item.command || {};
  const params = cmd.params || {};
  if (typeof params.diff === 'string' && params.diff) return { text: params.diff };
  if (typeof params.new_text !== 'string') return { error: '命令参数里没有 new_text，无法计算绑定变更 diff。' };
  const id = bindingIdOf(item);
  let oldText = null;
  const bootBinding = (state.boot?.bindings || []).find((b) => b.id === id);
  if (bootBinding && typeof bootBinding.text === 'string') oldText = bootBinding.text;
  if (oldText == null && id) {
    try {
      const data = await get('/api/bindings/' + encodeURIComponent(id), { signal });
      if (typeof data.text === 'string') oldText = data.text;
    } catch (_) {
      oldText = null;
    }
  }
  if (oldText == null) {
    return { error: '读不到当前绑定 ' + (id || '（未知 id）') + ' 的文本，无法生成 diff；可展开命令参数 JSON 查看 new_text。' };
  }
  const text = unifiedDiff(oldText, params.new_text, (id || 'binding') + '.toml');
  if (!text) return { text: '', same: true };
  return { text };
}

function historyHtml(history) {
  const list = history || [];
  if (!list.length) return html`<div class="hint">没有状态历史记录。</div>`;
  return html`
    <div class="timeline">
      ${list.map((h) => {
        const cls = h.to_state ? tone(h.to_state) : (/proposed/.test(h.type || '') ? 'warn' : /denied|rejected/.test(h.type || '') ? 'bad' : /granted|executed/.test(h.type || '') ? 'ok' : 'info');
        return html`
          <div class="tl-item ${cls}">
            <div class="tl-rail"><span class="tl-dot"></span></div>
            <div class="tl-body">
              <div class="tl-head">
                <span class="tl-title mono">${h.type || '—'}</span>
                ${h.to_state ? stateBadge(h.to_state) : ''}
                <span class="tl-time">#${h.seq ?? '—'}</span>
              </div>
              <div class="tl-desc">${h.reason || '—'}</div>
            </div>
          </div>`;
      })}
    </div>`;
}

export default {
  title: '审批收件箱',
  subtitle: 'L2 命令停在这里：逐条核对目标、风险、action_hash 与影响后再批准或拒绝',
  scope: SCOPE,

  async render(ctx) {
    const { container } = ctx;
    model = newModel();
    model.focusKey = ctx.query?.get('focus') || '';

    const findItem = (id) => model.pending.find((x) => x.approval_id === id) || null;

    function conflictOf(item) {
      const cmd = item.command;
      const prev = model.conflicts.get(item.approval_id);
      const exp = expiryInfo(item.expires_at);
      if (prev) {
        const blocksReject = ['expired', 'approval_expired', 'already_decided', 'approval_already_used', 'approval_not_granted', 'not_found'].includes(prev.code);
        return { tone: 'bad', title: '上次操作未通过', text: explainCode(prev.code, prev.reason), allowApprove: false, allowReject: !blocksReject };
      }
      if (!cmd) {
        return { tone: 'bad', title: '命令记录缺失', text: '找不到这条审批关联的命令记录，无法核对 action_hash 与 expected_revision；请刷新或拒绝。', allowApprove: false, allowReject: true };
      }
      if (exp.expired) {
        return { tone: 'warn', title: '审批已过期', text: '该审批在 ' + fmtTime(item.expires_at) + ' 已过期，批准会被服务端拒绝；已过期，拒绝即可清理（会将其标记为过期并移出待审批列表）。', allowApprove: false, allowReject: true };
      }
      if (cmd.state && cmd.state !== 'proposed') {
        return { tone: 'bad', title: '命令状态已变化', text: '命令当前状态为「' + stateLabel(cmd.state) + '」，不再是 proposed，不能批准或拒绝；可稍后刷新，或等审批过期后由发起方重新提议。', allowApprove: false, allowReject: false };
      }
      return null;
    }

    function detailHtml(item) {
      const cmd = item.command || {};
      const params = cmd.params || {};
      const cid = item.command_id || cmd.command_id || '';
      const isBinding = String(item.type || cmd.type || '').includes('binding.') && typeof params.new_text === 'string';
      const diff = model.diffs.get(item.approval_id);
      let diffBlock = '';
      if (isBinding) {
        let body = loadingBox('正在计算绑定 diff…');
        if (diff) {
          if (diff.error) body = callout({ toneName: 'warn', text: diff.error });
          else if (diff.same) body = html`<div class="hint">新旧绑定文本完全一致，没有差异。</div>`;
          else body = diffHtml(diff.text);
        }
        diffBlock = html`
          <div class="appr-diff-block">
            <h4>绑定变更 diff</h4>
            ${body}
          </div>`;
      }
      return html`
        <div class="appr-detail">
          <div class="appr-detail-grid">
            <div class="appr-detail-block">
              <h4>命令参数（JSON）</h4>
              ${jsonBlock(params)}
            </div>
            <div class="appr-detail-block">
              <h4>状态历史（history）</h4>
              ${historyHtml(item.history || [])}
              ${diffBlock}
            </div>
          </div>
          <div class="appr-detail-foot">
            ${kv([
              ['approval_id', copyable(item.approval_id)],
              ['command_id', cid ? copyable(cid) : '—'],
              ['risk', cmd.risk || item.risk || '—'],
              ['created_at', fmtTime(cmd.created_at)],
              ['updated_at', fmtTime(cmd.updated_at)],
              cmd.run_id ? ['run_id', copyable(cmd.run_id, shortId(cmd.run_id, 24))] : null,
              cmd.error ? ['error', pretty(cmd.error)] : null,
            ])}
          </div>
        </div>`;
    }

    function cardHtml(item, index) {
      const cmd = item.command || null;
      const c = cmd || {};
      const type = item.type || c.type || 'command';
      const risk = item.risk || c.risk || 'L2';
      const target = item.target || c.target || {};
      const actionHash = item.action_hash || c.action_hash || '';
      const expectedRev = item.expected_revision || c.expected_revision || '';
      const cmdId = item.command_id || c.command_id || '';
      const history = item.history || [];
      const conflict = conflictOf(item);
      const selected = model.selectedId === item.approval_id;
      const expanded = model.expanded.has(item.approval_id);
      const busy = model.acting.has(item.approval_id);
      const exp = expiryInfo(item.expires_at);
      const canApprove = !conflict;
      const canReject = !conflict || conflict.allowReject;
      const lastHist = history.length ? history[history.length - 1] : null;
      const cls = 'card appr-card' + (selected ? ' selected' : '') + (expanded ? ' expanded' : '') + (conflict ? ' conflict' : '');
      return html`
        <article class="${cls}" data-approval-id="${item.approval_id}" data-index="${index}" tabindex="-1" aria-selected="${selected}">
          <header class="appr-card-head">
            <div class="appr-card-tags">
              <span class="badge mono appr-type">${icon('terminal', 12)}${type}</span>
              ${riskBadge(risk)}
              ${stateBadge(c.state || 'proposed')}
              ${conflict && !conflict.allowApprove ? badge('不可批准', 'bad') : badge('等待人类确认', 'warn')}
            </div>
            <span class="appr-expire${exp.expired ? ' bad' : ''}">${icon('clock', 13)}${exp.text}</span>
          </header>
          <div class="appr-impact">
            <span class="appr-impact-ico">${icon('info', 14)}</span>
            <span class="break">${summarizeImpact(item)}</span>
          </div>
          <dl class="appr-meta">
            <div><dt>目标</dt><dd><span class="badge mono">${target.kind || '—'}</span> <span class="mono break">${target.id || '—'}</span></dd></div>
            <div><dt>发起者</dt><dd class="mono break">${requesterText(c)}</dd></div>
            <div><dt>action_hash</dt><dd>${actionHash ? copyable(actionHash, shortId(actionHash, 18)) : '—'}</dd></div>
            <div><dt>expected_revision</dt><dd>${expectedRev ? copyable(expectedRev, shortId(expectedRev, 18)) : '—'}</dd></div>
            <div><dt>到期</dt><dd>${fmtTime(item.expires_at)} <span class="faint">（${exp.full}）</span></dd></div>
            <div><dt>发起理由</dt><dd class="break">${c.request_reason || c.reason || '—'}</dd></div>
          </dl>
          ${conflict ? html`<div class="appr-conflict">${callout({ toneName: conflict.tone, title: conflict.title, text: conflict.text })}</div>` : ''}
          <div class="appr-actions">
            <button type="button" class="btn btn-primary btn-sm" data-act="approve-exec" data-id="${item.approval_id}" ${!canApprove || busy ? 'disabled' : ''} title="批准并立即执行（e）">${icon('play', 13)}批准并执行</button>
            <button type="button" class="btn btn-soft btn-sm" data-act="approve" data-id="${item.approval_id}" ${!canApprove || busy ? 'disabled' : ''} title="仅批准，停在已批准待执行（a）">${icon('check', 13)}仅批准</button>
            <button type="button" class="btn btn-danger btn-sm" data-act="reject" data-id="${item.approval_id}" ${!canReject || busy ? 'disabled' : ''} title="${exp.expired ? '拒绝即可清理过期审批（x）' : '拒绝（x）'}">${icon('ban', 13)}${exp.expired ? '拒绝/作废' : '拒绝'}</button>
            <button type="button" class="btn btn-ghost btn-sm right" data-act="toggle" data-id="${item.approval_id}" aria-expanded="${expanded}">${icon(expanded ? 'chevron-down' : 'chevron-right', 13)}${expanded ? '收起详情' : '展开详情'} <kbd>↵</kbd></button>
          </div>
          ${expanded ? detailHtml(item) : (lastHist ? html`
            <div class="appr-last-hist">
              <span class="faint">最近历史</span>
              <span class="badge mono">${lastHist.type || '—'}</span>
              ${lastHist.to_state ? stateBadge(lastHist.to_state) : ''}
              <span class="faint">#${lastHist.seq ?? '—'}</span>
              <span class="truncate">${lastHist.reason || '—'}</span>
            </div>` : '')}
        </article>`;
    }

    function renderPending() {
      const host = container.querySelector('#apprPending');
      if (!host) return;
      const countEl = container.querySelector('#apprPendingCount');
      if (countEl) {
        countEl.textContent = String(model.pending.length);
        countEl.className = 'badge ' + (model.pending.length ? 'warn' : 'ok');
      }
      if (!model.pending.length) {
        host.innerHTML = String(emptyState({
          ico: 'shield-check',
          title: '没有待审批命令',
          sub: 'L2 命令（run.start / binding.apply_update / agent.send_guidance / run.cancel）会停在这里，等你逐条确认目标、风险与影响后才会执行。',
          actions: html`
            <button type="button" class="btn btn-primary btn-sm" data-act="go-workflows">${icon('workflow', 13)}去工作流发起一次运行</button>
            <button type="button" class="btn btn-sm" data-act="refresh">${icon('refresh', 13)}刷新</button>`,
        }));
        return;
      }
      host.innerHTML = String(html`<div class="appr-list">${model.pending.map((item, index) => cardHtml(item, index))}</div>`);
    }

    function renderApproved() {
      const host = container.querySelector('#apprApproved');
      if (!host) return;
      const countEl = container.querySelector('#apprApprovedCount');
      if (countEl) countEl.textContent = String(model.approved.length);
      if (!model.approved.length) {
        host.innerHTML = String(html`<div class="appr-approved-empty hint">${icon('check', 13)} 没有已批准待执行的命令。</div>`);
        return;
      }
      host.innerHTML = String(html`
        <div class="appr-approved-list">
          ${model.approved.map((cmd) => {
            const target = cmd.target || {};
            const busy = model.acting.has(cmd.command_id);
            return html`
              <article class="card appr-approved-item">
                <div class="appr-approved-main">
                  <div class="appr-card-tags">
                    <span class="badge mono appr-type">${icon('terminal', 12)}${cmd.type}</span>
                    ${riskBadge(cmd.risk)}
                    ${stateBadge(cmd.state || 'approved')}
                  </div>
                  <div class="appr-approved-sub"><span class="mono">${target.kind || '—'} / ${target.id || '—'}</span> · <span class="hint">${summarizeImpact({ command: cmd, type: cmd.type, target })}</span></div>
                  <div class="appr-approved-meta meta-row">
                    <span>command_id <b class="mono">${shortId(cmd.command_id, 20)}</b></span>
                    <span>更新于 <b>${fmtRelative(cmd.updated_at || cmd.created_at)}</b></span>
                  </div>
                </div>
                <div class="appr-approved-actions">
                  <button type="button" class="btn btn-primary btn-sm" data-act="exec-command" data-id="${cmd.command_id}" ${busy ? 'disabled' : ''}>${icon('play', 13)}执行</button>
                  <button type="button" class="btn btn-danger btn-sm" data-act="cancel-command" data-id="${cmd.command_id}" ${busy ? 'disabled' : ''}>${icon('ban', 13)}取消</button>
                </div>
              </article>`;
          })}
        </div>`);
    }

    function renderLedger() {
      const host = container.querySelector('#apprLedger');
      if (!host) return;
      const filter = model.ledgerFilter || 'all';
      const list = model.commands.filter((cmd) => filter === 'all' || cmd.state === filter);
      const countEl = container.querySelector('#apprLedgerCount');
      if (countEl) countEl.textContent = String(list.length);
      if (!list.length) {
        host.innerHTML = String(emptyState({
          ico: 'list-checks',
          title: model.commands.length ? '当前筛选下没有命令' : '还没有命令记录',
          sub: model.commands.length ? '换一个状态筛选看看。' : '所有写操作都会记入命令账本；L2 命令先停在 proposed 等人类批准，同 command_id 幂等，目标 revision 变化会拒绝旧计划。',
          small: true,
        }));
        return;
      }
      host.innerHTML = String(html`
        <div class="table-wrap appr-ledger-wrap">
          <table class="table appr-ledger-table">
            <thead>
              <tr>
                <th>状态</th>
                <th>类型</th>
                <th>风险</th>
                <th>目标</th>
                <th>幂等键（command_id）</th>
                <th>时间</th>
                <th class="num">操作</th>
              </tr>
            </thead>
            <tbody>
              ${list.map((cmd) => {
                const target = cmd.target || {};
                const cancellable = cmd.state === 'proposed' || cmd.state === 'approved';
                const executable = cmd.state === 'approved';
                return html`
                  <tr data-id="${cmd.command_id}">
                    <td>${stateBadge(cmd.state)}</td>
                    <td>
                      <span class="mono cell-main">${cmd.type}</span>
                      ${cmd.reason ? html`<div class="cell-sub truncate" title="${cmd.reason}">${cmd.reason}</div>` : ''}
                    </td>
                    <td>${riskBadge(cmd.risk)}</td>
                    <td>
                      <span class="cell-main mono">${target.id || '—'}</span>
                      <div class="cell-sub">${target.kind || '—'}</div>
                    </td>
                    <td>${copyable(cmd.command_id, shortId(cmd.command_id, 14))}</td>
                    <td class="nowrap" title="${fmtTime(cmd.created_at)}">
                      ${fmtRelative(cmd.created_at)}
                      <div class="cell-sub">${fmtTime(cmd.created_at, false)}</div>
                    </td>
                    <td class="num appr-ledger-ops">
                      <button type="button" class="btn btn-xs" data-act="cmd-detail" data-id="${cmd.command_id}">详情</button>
                      ${executable ? html`<button type="button" class="btn btn-primary btn-xs" data-act="exec-command" data-id="${cmd.command_id}">执行</button>` : ''}
                      ${cancellable ? html`<button type="button" class="btn btn-danger btn-xs" data-act="cancel-command" data-id="${cmd.command_id}">取消</button>` : ''}
                    </td>
                  </tr>`;
              })}
            </tbody>
          </table>
        </div>`);
    }

    function renderGuideRuns() {
      const sel = container.querySelector('#apprGuideRun');
      if (!sel) return;
      const runs = model.runs || [];
      if (!model.guideRunId || !runs.some((r) => r.run_id === model.guideRunId)) {
        model.guideRunId = runs.length ? runs[0].run_id : '';
      }
      if (!runs.length) {
        sel.innerHTML = String(html`<option value="">还没有运行，可先到工作流发起一次</option>`);
        sel.value = '';
        return;
      }
      sel.innerHTML = String(html`${runs.map((r) => html`<option value="${r.run_id}" ${r.run_id === model.guideRunId ? 'selected' : ''}>${(r.workflow_name || r.workflow_id || '运行') + ' · ' + shortId(r.run_id, 14) + ' · ' + stateLabel(r.state)}</option>`)}`);
      sel.value = model.guideRunId;
    }

    function renderData() {
      renderPending();
      renderApproved();
      renderLedger();
      renderGuideRuns();
    }

    function renderShell() {
      if (model.loading) {
        container.innerHTML = String(loadingBox('正在加载审批收件箱…'));
        return;
      }
      if (model.error) {
        container.innerHTML = String(html`<div class="appr-page">${errorBox(model.error, { retry: true, title: '加载审批数据失败' })}</div>`);
        return;
      }
      const filters = [
        ['all', '全部'],
        ['proposed', '待批准'],
        ['approved', '已批准'],
        ['executing', '执行中'],
        ['executed', '已执行'],
        ['failed', '失败'],
        ['rejected', '已拒绝'],
        ['conflict', '冲突'],
        ['cancelled', '已取消'],
        ['expired', '已过期'],
      ];
      container.innerHTML = String(html`
        <div class="appr-page">
          <div class="appr-top">
            <div class="appr-main">
              <section class="section" id="apprPendingSec">
                <div class="appr-sec-head">
                  <div class="appr-sec-title">
                    ${icon('shield-check', 16)}
                    <h2>待审批</h2>
                    <span class="badge warn" id="apprPendingCount">0</span>
                    <span class="appr-keys"><kbd>j</kbd><kbd>k</kbd> 移动 <kbd>↵</kbd> 详情 <kbd>a</kbd> 批准 <kbd>x</kbd> 拒绝 <kbd>e</kbd> 批准并执行</span>
                  </div>
                  <div class="appr-sec-actions">
                    <span class="hint">L2 必须人类逐次批准</span>
                    <button type="button" class="btn btn-sm" data-act="refresh">${icon('refresh', 13)}刷新</button>
                  </div>
                </div>
                <div id="apprPending"></div>
              </section>

              <section class="section" id="apprApprovedSec">
                <div class="appr-sec-head">
                  <div class="appr-sec-title"><h2>已批准待执行</h2><span class="badge" id="apprApprovedCount">0</span></div>
                  <span class="hint">批准后命令停在 approved，再点「执行」才会真正运行</span>
                </div>
                <div id="apprApproved"></div>
              </section>

              <section class="section" id="apprLedgerSec">
                <div class="appr-sec-head">
                  <div class="appr-sec-title"><h2>命令账本</h2><span class="badge" id="apprLedgerCount">0</span></div>
                  <div class="appr-sec-actions">
                    <label class="field row appr-filter">
                      <span class="label">状态</span>
                      <select class="select select-sm" id="apprLedgerFilter">
                        ${filters.map(([id, label]) => html`<option value="${id}" ${id === model.ledgerFilter ? 'selected' : ''}>${label}</option>`)}
                      </select>
                    </label>
                  </div>
                </div>
                <div id="apprLedger"></div>
              </section>
            </div>

            <aside class="appr-side">
              <section class="card appr-guide-card">
                <header class="card-head">
                  <div class="card-head-main">
                    <div class="card-kicker">Human guidance</div>
                    <div class="card-title">${icon('message-square', 15)}<span>向运行发送人类指导</span></div>
                  </div>
                </header>
                <div class="card-body">
                  <div class="field">
                    <label class="label" for="apprGuideRun">目标运行</label>
                    <select class="select" id="apprGuideRun"></select>
                  </div>
                  <div class="field mt-3">
                    <label class="label" for="apprGuideText">指导文本 <span class="hint">≤ 4000 字</span></label>
                    <textarea class="textarea" id="apprGuideText" rows="4" maxlength="4000" placeholder="写清希望下一阶段注意什么；作为数据注入，不要包含密钥。">${model.guideText}</textarea>
                  </div>
                  <div class="mt-3 flex between gap-2">
                    <span class="hint">queue 档：不打断当前轮，下一阶段渲染提示词时注入。</span>
                  </div>
                  <div class="mt-2 flex between gap-2">
                    <button type="button" class="btn btn-primary btn-sm" data-act="send-guidance">${icon('send', 13)}生成指导命令</button>
                    <span class="hint">生成 L2 提议，仍需人类在左侧批准</span>
                  </div>
                </div>
              </section>

              <section class="card appr-gov-card">
                <header class="card-head">
                  <div class="card-head-main">
                    <div class="card-kicker">Governance</div>
                    <div class="card-title">${icon('lock', 15)}<span>人与助手的边界</span></div>
                  </div>
                </header>
                <div class="card-body flex-col gap-2">
                  ${callout({ toneName: 'info', text: '助手只能读取和提议，不能批准、不能执行 L2、不能改策略。' })}
                  ${callout({ toneName: 'warn', text: '批准绑定 action_hash 与 expected_revision；工作流、绑定、产物或重试一变，旧批准自动失效。' })}
                  ${callout({ text: '取消运行只停派发新阶段；当前轮是否响应取消由 harness 能力决定，不假装无损暂停。' })}
                </div>
              </section>
            </aside>
          </div>
        </div>`);
      renderData();
    }

    function applySelection(scroll) {
      for (const el of container.querySelectorAll('.appr-card')) {
        const onSel = el.dataset.approvalId === model.selectedId;
        el.classList.toggle('selected', onSel);
        el.setAttribute('aria-selected', onSel ? 'true' : 'false');
        if (onSel && scroll) el.scrollIntoView({ block: 'nearest' });
      }
    }

    function selectCard(id, scroll) {
      if (!id) return;
      model.selectedId = id;
      applySelection(!!scroll);
    }

    function move(delta) {
      if (!model.pending.length) return;
      let idx = model.pending.findIndex((x) => x.approval_id === model.selectedId);
      if (idx < 0) idx = delta > 0 ? 0 : model.pending.length - 1;
      else idx = (idx + delta + model.pending.length) % model.pending.length;
      model.selectedId = model.pending[idx].approval_id;
      applySelection(true);
    }

    async function ensureDiff(item) {
      const key = item.approval_id;
      if (model.diffs.has(key) || model.diffLoading.has(key)) return;
      model.diffLoading.add(key);
      try {
        const res = await diffFor(item, ctx.signal);
        if (!ctx.signal.aborted) model.diffs.set(key, res);
      } catch (err) {
        if (!ctx.signal.aborted) model.diffs.set(key, { error: err?.message || String(err) });
      } finally {
        model.diffLoading.delete(key);
      }
      if (!ctx.signal.aborted && model.expanded.has(key)) renderPending();
    }

    function toggleExpand(id) {
      if (!id) return;
      const item = findItem(id);
      if (!item) return;
      model.selectedId = id;
      if (model.expanded.has(id)) {
        model.expanded.delete(id);
      } else {
        model.expanded.add(id);
        const cmd = item.command || {};
        const params = cmd.params || {};
        if (String(item.type || cmd.type || '').includes('binding.') && typeof params.new_text === 'string') ensureDiff(item);
      }
      renderPending();
    }

    function applyFocus() {
      const key = model.focusKey;
      if (!key) return;
      const hit = model.pending.find((x) => x.approval_id === key || x.command_id === key);
      if (hit) {
        model.selectedId = hit.approval_id;
        model.expanded.add(hit.approval_id);
        const cmd = hit.command || {};
        const params = cmd.params || {};
        if (String(hit.type || cmd.type || '').includes('binding.') && typeof params.new_text === 'string') ensureDiff(hit);
      }
    }

    function applyData(ap, cm, runsData) {
      const prevSel = model.selectedId;
      const prevIdx = model.pending.findIndex((x) => x.approval_id === prevSel);
      model.pending = (ap && ap.approvals) || [];
      model.approved = (ap && ap.approved_commands) || [];
      model.commands = (cm && cm.commands) || [];
      model.runs = (runsData && runsData.runs) || [];
      if (!model.pending.some((x) => x.approval_id === prevSel)) {
        const nextIdx = Math.min(Math.max(prevIdx, 0), model.pending.length - 1);
        model.selectedId = model.pending[nextIdx]?.approval_id || null;
      }
      for (const key of [...model.expanded]) if (!model.pending.some((x) => x.approval_id === key)) model.expanded.delete(key);
      for (const key of [...model.conflicts.keys()]) if (!model.pending.some((x) => x.approval_id === key)) model.conflicts.delete(key);
      for (const key of [...model.diffs.keys()]) if (!model.pending.some((x) => x.approval_id === key)) model.diffs.delete(key);
      setState({ pendingApprovals: model.pending.length }, 'approvals:count');
    }

    function refreshBoot() {
      return get('/api/bootstrap', { signal: ctx.signal }).then((boot) => {
        if (ctx.signal.aborted) return;
        setState({ boot, ready: true }, 'boot:refresh');
      }).catch(() => {});
    }

    async function reload(opts = {}) {
      try {
        const [ap, cm, runsData] = await Promise.all([
          get('/api/approvals', { signal: ctx.signal }),
          get('/api/commands?limit=120', { signal: ctx.signal }),
          get('/api/runs?limit=100', { signal: ctx.signal }).catch(() => ({ runs: [] })),
        ]);
        if (ctx.signal.aborted) return;
        applyData(ap, cm, runsData);
        if (!container.querySelector('#apprPending')) {
          model.error = null;
          model.loading = false;
          renderShell();
        } else {
          renderData();
        }
        refreshBoot();
      } catch (err) {
        if (ctx.signal?.aborted || err?.aborted) return;
        if (!opts.silent) toast(err?.message || String(err), 'bad', { title: '刷新审批数据失败' });
      }
    }

    async function initialLoad() {
      model.loading = true;
      model.error = null;
      renderShell();
      try {
        const [ap, cm, runsData] = await Promise.all([
          get('/api/approvals', { signal: ctx.signal }),
          get('/api/commands?limit=120', { signal: ctx.signal }),
          get('/api/runs?limit=100', { signal: ctx.signal }).catch(() => ({ runs: [] })),
        ]);
        if (ctx.signal.aborted) return;
        model.loading = false;
        applyData(ap, cm, runsData);
        applyFocus();
        renderShell();
        const sel = container.querySelector('.appr-card.selected');
        if (sel) sel.scrollIntoView({ block: 'start' });
        refreshBoot();
      } catch (err) {
        if (ctx.signal.aborted || err?.aborted) return;
        model.loading = false;
        model.error = err;
        renderShell();
      }
    }

    async function doApprove(id, mode) {
      const item = findItem(id);
      if (!item) return;
      const conflict = conflictOf(item);
      if (conflict && (mode === 'reject' ? !conflict.allowReject : !conflict.allowApprove)) {
        toast(conflict.title + '：' + conflict.text, 'warn');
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
        '影响：' + summarizeImpact(item),
        'action_hash：' + shortId(item.action_hash || cmd.action_hash || '—', 26),
        'expected_revision：' + shortId(item.expected_revision || cmd.expected_revision || '—', 26),
      ];
      let title;
      let message;
      let confirmLabel;
      let danger = false;
      let body;
      if (mode === 'reject') {
        const exp = expiryInfo(item.expires_at);
        title = exp.expired ? '拒绝并清理过期审批' : '拒绝 L2 命令';
        message = exp.expired
          ? '确认拒绝这条已过期的 L2 命令？拒绝后审批会被标记为过期并从待审批列表清理，命令不会执行。'
          : '确认拒绝这条 L2 命令？拒绝后命令不会执行，审批会记为已拒绝。';
        confirmLabel = exp.expired ? '确认拒绝并清理' : '确认拒绝';
        danger = true;
        body = { actor_id: actorId() };
      } else if (mode === 'approve') {
        title = '仅批准（不立即执行）';
        message = '确认仅批准这条 L2 命令？批准后命令停在「已批准待执行」，不会立即运行，需要在列表中再点「执行」。';
        confirmLabel = '确认批准';
        body = { execute: false, actor_id: actorId() };
      } else {
        title = '批准并立即执行';
        message = '确认批准并立即执行这条 L2 命令？执行后会真正改动目标并写入事件账本。';
        confirmLabel = '批准并执行';
        body = { execute: true, actor_id: actorId() };
      }
      const ok = await confirmDialog({ title, message, detail: lines.join('\n'), confirmLabel, danger });
      if (!ok || ctx.signal.aborted) return;
      model.acting.add(id);
      model.conflicts.delete(id);
      renderPending();
      try {
        const url = '/api/approvals/' + encodeURIComponent(id) + (mode === 'reject' ? '/reject' : '/approve');
        const res = await post(url, body);
        if (!res.ok) {
          const code = res.code || res.reason || 'failed';
          model.conflicts.set(id, { code, reason: res.reason || res.message || '', action: mode });
          toast(explainCode(code, res.reason || res.message), 'bad', { title: mode === 'reject' ? '拒绝未通过' : '批准未通过' });
        } else if (mode === 'reject') {
          toast('已拒绝该命令：' + type, 'ok');
        } else if (mode === 'approve') {
          toast('已批准，命令停在「已批准待执行」：' + type, 'ok');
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
        if (!ctx.signal.aborted) await reload();
      }
    }

    function cmdBrief(cmd) {
      const target = cmd.target || {};
      return [
        '类型：' + (cmd.type || '—'),
        '目标：' + (target.kind || '—') + ' / ' + (target.id || '—'),
        '风险：' + (cmd.risk || 'L2'),
        'command_id：' + shortId(cmd.command_id || '—', 26),
        '影响：' + summarizeImpact({ command: cmd, type: cmd.type, target }),
      ].join('\n');
    }

    async function executeCommand(cmdId) {
      const cmd = model.approved.find((c) => c.command_id === cmdId) || model.commands.find((c) => c.command_id === cmdId);
      if (!cmd) return;
      const ok = await confirmDialog({
        title: '执行已批准命令',
        message: '确认执行这条已批准的 L2 命令？执行会真正改动目标并写入事件账本。',
        detail: cmdBrief(cmd),
        confirmLabel: '确认执行',
      });
      if (!ok || ctx.signal.aborted) return;
      model.acting.add(cmdId);
      try {
        const res = await post('/api/commands/' + encodeURIComponent(cmdId) + '/execute', {});
        if (res.ok) {
          if (res.code === 'terminal') {
            toast('命令已处于终态，未重复执行', 'warn');
          } else {
            const runId = res.result?.run_id || res.command?.run_id || '';
            toast('命令已执行' + (runId ? '（运行 ' + runId + '）' : ''), 'ok');
          }
        } else {
          toast(explainCode(res.code || res.reason, res.reason), 'bad', { title: '执行未通过' });
        }
      } catch (err) {
        if (!ctx.signal.aborted) toast(err?.message || String(err), 'bad', { title: '执行请求失败' });
      } finally {
        model.acting.delete(cmdId);
        if (!ctx.signal.aborted) await reload();
      }
    }

    async function cancelCommand(cmdId) {
      const cmd = model.approved.find((c) => c.command_id === cmdId) || model.commands.find((c) => c.command_id === cmdId);
      if (!cmd) return;
      const ok = await confirmDialog({
        title: '取消命令',
        message: '确认取消这条命令？取消后不会执行，状态记为已取消。',
        detail: cmdBrief(cmd),
        confirmLabel: '确认取消',
        danger: true,
      });
      if (!ok || ctx.signal.aborted) return;
      model.acting.add(cmdId);
      try {
        const res = await post('/api/commands/' + encodeURIComponent(cmdId) + '/cancel', { actor_id: actorId() });
        if (res.ok) {
          toast(res.code === 'terminal' ? '命令已处于终态，无需取消' : '命令已取消', res.code === 'terminal' ? 'warn' : 'ok');
        } else {
          toast(explainCode(res.code || res.reason, res.reason), 'bad', { title: '取消未通过' });
        }
      } catch (err) {
        if (!ctx.signal.aborted) toast(err?.message || String(err), 'bad', { title: '取消请求失败' });
      } finally {
        model.acting.delete(cmdId);
        if (!ctx.signal.aborted) await reload();
      }
    }

    async function showCommandDetail(cmdId) {
      try {
        const data = await get('/api/commands/' + encodeURIComponent(cmdId), { signal: ctx.signal });
        if (ctx.signal.aborted) return;
        const cmd = data.command || {};
        const target = cmd.target || {};
        openModal({
          title: '命令详情',
          kicker: cmd.type || 'command',
          subtitle: shortId(cmd.command_id || '', 30),
          size: 'lg',
          body: html`
            <div class="flex-col gap-3">
              <div class="flex gap-2 flex-wrap">
                ${stateBadge(cmd.state)}
                ${riskBadge(cmd.risk)}
                <span class="badge mono">${target.kind || '—'} / ${target.id || '—'}</span>
              </div>
              ${kv([
                ['command_id', copyable(cmd.command_id || '—')],
                ['action_hash', cmd.action_hash ? copyable(cmd.action_hash) : '—'],
                ['expected_revision', cmd.expected_revision ? copyable(cmd.expected_revision) : '—'],
                ['requester', requesterText(cmd)],
                ['request_reason', cmd.request_reason || '—'],
                ['reason', cmd.reason || '—'],
                ['created_at', fmtTime(cmd.created_at)],
                ['updated_at', fmtTime(cmd.updated_at)],
                cmd.run_id ? ['run_id', copyable(cmd.run_id, shortId(cmd.run_id, 24))] : null,
              ])}
              <div>
                <h4 class="appr-detail-h">影响摘要</h4>
                <div class="hint">${summarizeImpact({ command: cmd, type: cmd.type, target })}</div>
              </div>
              <div>
                <h4 class="appr-detail-h">命令参数（JSON）</h4>
                ${jsonBlock(cmd.params || {})}
              </div>
              <div>
                <h4 class="appr-detail-h">状态历史（history）</h4>
                ${historyHtml(data.history || [])}
              </div>
              ${cmd.error ? html`<div><h4 class="appr-detail-h">错误</h4>${jsonBlock(cmd.error)}</div>` : ''}
            </div>`,
          actions: [{ id: 'close', label: '关闭', kind: 'ghost' }],
          onMount(api) {
            bindCopy(api.el);
          },
        });
      } catch (err) {
        if (!ctx.signal.aborted) toast(err?.message || String(err), 'bad', { title: '读取命令详情失败' });
      }
    }

    function openProposalModal(proposal, title) {
      const approval = (proposal && proposal.approval) || {};
      const command = (proposal && proposal.command) || {};
      const aid = approval.approval_id || '';
      const cid = command.command_id || approval.command_id || '';
      openModal({
        kicker: '需要人类批准',
        title: title || 'L2 命令等待人类批准',
        body: html`
          <div class="flex-col gap-3">
            ${callout({ toneName: 'warn', title: '已生成 L2 命令，等待人类批准', text: '这只是一条提议，不会自动执行；批准绑定 action_hash 与 expected_revision，目标变化后旧批准失效。' })}
            ${kv([
              ['command_id', cid ? copyable(cid, shortId(cid, 22)) : '—'],
              ['审批 id', aid ? copyable(aid, shortId(aid, 22)) : '—'],
              ['类型', command.type || '—'],
              ['风险', command.risk || 'L2'],
              ['目标', (command.target?.kind || '—') + ' / ' + (command.target?.id || '—')],
              ['理由', command.request_reason || command.reason || '—'],
            ])}
          </div>`,
        actions: [
          { id: 'later', label: '稍后处理', kind: 'ghost' },
          {
            id: 'go',
            label: '去审批',
            kind: 'primary',
            icon: 'shield-check',
            onClick: () => {
              const key = cid || aid;
              navigate(key ? '/approvals?focus=' + encodeURIComponent(key) : '/approvals');
            },
          },
        ],
        onMount(api) {
          bindCopy(api.el);
        },
      });
    }

    async function sendGuidance() {
      const sel = container.querySelector('#apprGuideRun');
      const ta = container.querySelector('#apprGuideText');
      const runId = (sel && sel.value) || model.guideRunId || '';
      const text = ((ta && ta.value) || model.guideText || '').trim();
      if (!runId) {
        toast('请选择目标运行；还没有运行时可先到工作流发起一次', 'warn');
        return;
      }
      if (!text) {
        toast('请填写指导文本', 'warn');
        return;
      }
      if (text.length > 4000) {
        toast('指导文本不能超过 4000 字', 'warn');
        return;
      }
      const btn = container.querySelector('[data-act="send-guidance"]');
      if (btn) btn.disabled = true;
      try {
        const res = await post('/api/runs/' + encodeURIComponent(runId) + '/guidance', { text, reason: '审批台发送人类指导' });
        if (res.ok === false) {
          toast(res.reason || '生成指导命令失败', 'bad');
          return;
        }
        model.guideText = '';
        if (ta) ta.value = '';
        const approval = res.approval || {};
        if (approval.approval_id) openProposalModal(res, '发送人类指导（L2 审批）');
        else toast('已生成命令：' + ((res.command && res.command.command_id) || '已提交'), 'ok');
        await reload();
        refreshBoot();
      } catch (err) {
        if (!ctx.signal.aborted) toast(err?.message || String(err), 'bad', { title: '发送指导失败' });
      } finally {
        const b = container.querySelector('[data-act="send-guidance"]');
        if (b) b.disabled = false;
      }
    }

    function keyAction(mode) {
      if (model.acting.size) return;
      const item = findItem(model.selectedId);
      if (!item) {
        toast('没有选中的待审批命令（用 j/k 选择）', 'warn');
        return;
      }
      doApprove(item.approval_id, mode);
    }

    // ---------------- 事件绑定 ----------------
    ctx.cleanup(acts(container, {
      refresh: () => reload(),
      retry: () => initialLoad(),
      'go-workflows': () => navigate('/workflows'),
      approve: (el) => doApprove(el.dataset.id, 'approve'),
      'approve-exec': (el) => doApprove(el.dataset.id, 'approve_exec'),
      reject: (el) => doApprove(el.dataset.id, 'reject'),
      toggle: (el) => toggleExpand(el.dataset.id),
      'exec-command': (el) => executeCommand(el.dataset.id),
      'cancel-command': (el) => cancelCommand(el.dataset.id),
      'cmd-detail': (el) => showCommandDetail(el.dataset.id),
      'send-guidance': () => sendGuidance(),
    }));
    ctx.cleanup(bindCopy(container));
    ctx.cleanup(listen(container, 'click', '.appr-card', (card, ev) => {
      if (ev.target.closest('button, a, input, select, textarea, summary')) return;
      selectCard(card.dataset.approvalId, false);
    }));
    ctx.cleanup(listen(container, 'input', '#apprGuideText', (el) => { model.guideText = el.value; }));
    ctx.cleanup(listen(container, 'change', '#apprGuideRun', (el) => { model.guideRunId = el.value; }));
    ctx.cleanup(listen(container, 'change', '#apprLedgerFilter', (el) => { model.ledgerFilter = el.value; renderLedger(); }));

    ctx.cleanup(bindKey('j', () => move(1), { scope: SCOPE, description: '下一条待审批', group: '审批收件箱' }));
    ctx.cleanup(bindKey('k', () => move(-1), { scope: SCOPE, description: '上一条待审批', group: '审批收件箱' }));
    ctx.cleanup(bindKey('a', () => keyAction('approve'), { scope: SCOPE, description: '批准选中的命令', group: '审批收件箱' }));
    ctx.cleanup(bindKey('x', () => keyAction('reject'), { scope: SCOPE, description: '拒绝选中的命令', group: '审批收件箱' }));
    ctx.cleanup(bindKey('e', () => keyAction('approve_exec'), { scope: SCOPE, description: '批准并执行选中的命令', group: '审批收件箱' }));

    // keys.js 的 comboOf 对 Enter/Escape 等长键名未统一小写，这里用直接监听兜底。
    ctx.cleanup(on(document, 'keydown', (ev) => {
      if (overlayDepth() > 0) return;
      if (isTyping(ev.target)) return;
      if (ev.key === 'Enter' && !ev.metaKey && !ev.ctrlKey && !ev.altKey && !ev.shiftKey) {
        if (!model.selectedId) return;
        ev.preventDefault();
        toggleExpand(model.selectedId);
      } else if (ev.key === 'Escape' && !ev.metaKey && !ev.ctrlKey) {
        if (model.expanded.size) {
          ev.preventDefault();
          model.expanded.clear();
          renderPending();
        }
      }
    }));

    ctx.cleanup(registerCommands(() => [
      { id: 'appr:refresh', title: '刷新审批收件箱', group: '审批', icon: 'refresh', keywords: ['approvals', '审批'], run: () => reload() },
      {
        id: 'appr:first',
        title: '跳到第一条待审批',
        group: '审批',
        icon: 'shield-check',
        when: () => model.pending.length > 0,
        run: () => {
          model.selectedId = model.pending[0].approval_id;
          applySelection(true);
        },
      },
      {
        id: 'appr:guide',
        title: '向运行发送人类指导（聚焦输入）',
        group: '审批',
        icon: 'send',
        run: () => {
          const ta = container.querySelector('#apprGuideText');
          if (ta) {
            ta.scrollIntoView({ block: 'center' });
            ta.focus();
          }
        },
      },
    ]));

    let liveTimer = null;
    const scheduleLive = () => {
      if (liveTimer) return;
      liveTimer = setTimeout(() => {
        liveTimer = null;
        if (!model.loading && !model.error && !model.acting.size) reload({ silent: true });
      }, 220);
    };
    ctx.cleanup(on('live:event', (ev) => {
      if (/^(approval|command)\./.test(ev?.type || '')) scheduleLive();
    }));
    ctx.cleanup(on('live:batch', (list) => {
      if ((list || []).some((ev) => /^(approval|command)\./.test(ev?.type || ''))) scheduleLive();
    }));
    ctx.cleanup(on('approvals:count', (payload) => {
      const count = payload && payload.pendingApprovals;
      if (typeof count === 'number' && count !== model.pending.length && !model.loading) scheduleLive();
    }));
    ctx.cleanup(() => { if (liveTimer) clearTimeout(liveTimer); });

    await initialLoad();
  },
};
