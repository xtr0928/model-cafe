// 运行控制台：顶部运行概览 + 左侧运行列表 · 中间实时事件流 · 右侧检视器（阶段 / 产物 / 命令 / 指导）。
// 事件流是事实源：首次进页面拉一次 /api/runs/{id}，之后靠 live:batch 增量追加、按需刷新检视器。
import { html, setHtml, node, on, listen, acts } from '../core/dom.js';
import { get, post, qs } from '../core/api.js';
import { state, setIntent } from '../core/state.js';
import { on as onBus } from '../core/bus.js';
import { navigate } from '../core/router.js';
import { icon } from '../core/icons.js';
import { openModal, openDrawer, confirmDialog, toast } from '../core/ui.js';
import { bindKey } from '../core/keys.js';
import { registerCommands } from '../core/palette.js';
import {
  emptyState, loadingBox, errorBox, kv, copyable, bindCopy, tabs, callout, progress,
} from '../core/parts.js';
import {
  pretty, shortId, fmtTime, fmtClock, fmtRelative, fmtDuration, fmtBytes, fmtNumber,
  tone, stateLabel, badge, stateBadge, copyText,
} from '../core/format.js';

// ------------------------------------------------------------------ 常量

// 仍在推进（含等待人类）的运行：用于实时标记与耗时计时。
const ACTIVE_RUN_STATES = new Set(['created', 'initialized', 'checked', 'bound', 'running', 'waiting_human', 'cancelling']);
// 还能发起取消请求的运行（cancelling 已在取消中，不再重复）。
const CANCELLABLE_RUN_STATES = new Set(['created', 'initialized', 'checked', 'bound', 'running', 'waiting_human']);
// 「进行中」筛选用：不含等待人类（它单独一档）。
const PROGRESS_RUN_STATES = new Set(['created', 'initialized', 'checked', 'bound', 'running', 'cancelling']);
const RUN_FILTERS = [
  { id: 'all', label: '全部', match: () => true },
  { id: 'active', label: '进行中', match: (r) => PROGRESS_RUN_STATES.has(r.state) },
  { id: 'waiting', label: '等待人类', match: (r) => r.state === 'waiting_human' },
  { id: 'failed', label: '失败', match: (r) => ['failed', 'blocked', 'cancelled'].includes(r.state) },
  { id: 'ok', label: '成功', match: (r) => r.state === 'succeeded' },
];
const EVENT_CATS = [
  { id: 'all', label: '全部事件' },
  { id: 'stage', label: '阶段与流程' },
  { id: 'agent', label: 'Agent 与工具' },
  { id: 'artifact', label: '产物' },
  { id: 'guard', label: '只读与门禁' },
  { id: 'command', label: '命令与审批' },
  { id: 'err', label: '失败与错误' },
];
const STREAM_LIMIT_STEP = 300;
const STREAM_MAX_ROWS = 600;
const DETAIL_DEBOUNCE = 500;
const LIST_REFRESH_DELAY = 1200;
const ART_CHUNK = 16384; // 服务端 read_artifact_excerpt 的单次上限
const DETAIL_EVENT_RE = /^(stage\.|attempt\.|artifact\.|run\.state|run\.cancel|command\.|approval\.|mustfix\.|agent\.guidance|failure\.|permission\.)/;
const LIST_EVENT_RE = /^(run\.state\.changed|stage\.dispatched|attempt\.state\.changed)$/;

const ACTOR_LABELS = { platform: '平台', human: '人类', harness: 'Harness', agent: 'Agent', workbench: '工作台', system: '系统' };

// 共享的 stateLabel 补丁：state.js 的 LABELS 里没有的词，在这里翻成中文。
const EXTRA_LABELS = {
  waiting_question: '等待提问',
  executing: '执行中',
  cancelled: '已取消',
  'in-progress': '执行中',
  ok: '通过',
  completed: '正常完成',
  ended: '已结束',
};
const END_REASON_LABELS = {
  completed: '正常完成', error: '出错', timeout: '超时', cancelled: '已取消',
  usage_limit: '额度用尽', protocol_error: '协议错误', process_lost: '进程丢失',
};
const GATE_LABELS = { passed: '门禁通过', blocked: '门禁阻塞', none: '未裁决' };

export function zhEnd(reason) {
  if (!reason) return '';
  const key = String(reason).toLowerCase();
  return END_REASON_LABELS[key] || stateLabel(reason) || String(reason);
}

export function zh(value) {
  if (value === null || value === undefined || value === '') return '—';
  const key = String(value).toLowerCase();
  if (EXTRA_LABELS[key]) return EXTRA_LABELS[key];
  return stateLabel(value);
}

export function zhBadge(value, opts) {
  const key = String(value ?? 'unknown').toLowerCase();
  if (EXTRA_LABELS[key]) return badge(EXTRA_LABELS[key], tone(key));
  return stateBadge(value, opts);
}

// ------------------------------------------------------------------ 事件 → 中文摘要

export function actorText(actor) {
  if (!actor) return '平台';
  const type = String(actor.type || '');
  const label = ACTOR_LABELS[type] || type || '平台';
  return actor.id ? label + ' · ' + actor.id : label;
}

export function actorShort(actor) {
  if (!actor) return '';
  const type = String(actor.type || '');
  const label = ACTOR_LABELS[type] || type || '平台';
  return actor.id ? label + ':' + actor.id : label;
}

const TYPE_LABELS = {
  'run.state.changed': ['运行状态', 'flag'], 'run.rejected': ['运行被拒', 'ban'],
  'run.cancel_requested': ['请求取消', 'stop'], 'run.cancel_not_effective': ['取消未生效', 'alert'],
  'stage.state.changed': ['阶段状态', 'layers'], 'stage.dispatched': ['派发阶段', 'send'],
  'stage.result.written': ['阶段结果', 'save'], 'attempt.state.changed': ['尝试状态', 'circle-dot'],
  'prompt.rendered': ['渲染提示词', 'file'], 'agent.text': ['Agent 发言', 'message-square'],
  'agent.thought': ['Agent 思考', 'sparkles'], 'tool.call.started': ['调用工具', 'terminal'],
  'tool.call.completed': ['工具完成', 'check'], 'artifact.submitted': ['提交产物', 'inbox'],
  'artifact.validated': ['校验产物', 'list-checks'], 'artifact.committed': ['产物入库', 'save'],
  'artifact.rejected': ['产物被拒', 'ban'], 'acp.session.created': ['ACP 会话', 'plug'],
  'acp.initialize.completed': ['ACP 握手', 'plug'], 'process.started': ['启动进程', 'cpu'],
  'process.exited': ['进程退出', 'cpu'], 'turn.started': ['开始一轮', 'activity'],
  'turn.completed': ['本轮结束', 'check'], 'readonly.mode_lock': ['模式锁', 'lock'],
  'readonly.snapshot.taken': ['只读快照', 'eye'], 'readonly.snapshot.compared': ['只读比对', 'eye'],
  'readonly.violation': ['只读违规', 'alert'], 'failure.classified': ['失败归类', 'alert'],
  'agent.guidance.queued': ['指导入队', 'send'], 'agent.guidance.injected': ['指导注入', 'send'],
  'agent.guidance.rejected': ['指导被拒', 'ban'], 'permission.requested': ['请求权限', 'lock'],
  'permission.denied': ['权限被拒', 'lock'], 'permission.resolved': ['权限结论', 'lock'],
  'approval.granted': ['审批通过', 'shield-check'], 'approval.denied': ['审批拒绝', 'shield-check'],
  'command.proposed': ['命令提议', 'command'], 'command.approved': ['命令批准', 'command'],
  'command.denied': ['命令拒绝', 'command'], 'command.executing': ['命令执行中', 'command'],
  'command.executed': ['命令已执行', 'command'], 'command.failed': ['命令失败', 'command'],
  'command.cancelled': ['命令取消', 'command'], 'command.conflict': ['命令冲突', 'command'],
  'command.expired': ['命令过期', 'command'], 'flow.loaded': ['加载流程', 'workflow'],
  'flow.validated': ['校验流程', 'workflow'], 'binding.loaded': ['载入绑定', 'link'],
  'preflight.completed': ['预检完成', 'list-checks'], 'preflight.blocked': ['预检阻塞', 'ban'],
  'preflight.downgraded': ['预检降级', 'alert'], 'mustfix.gate.passed': ['门禁通过', 'shield-check'],
  'mustfix.gate.blocked': ['门禁阻塞', 'shield-check'], 'mustfix.parsed': ['门禁解析', 'shield-check'],
  'mustfix.responded': ['门禁回应', 'shield-check'], 'mustfix.verified': ['门禁复核', 'shield-check'],
  'mustfix.ids_generated': ['门禁编号', 'shield-check'],
};

function kindOf(type, cats) {
  const t = String(type || '');
  if (t === 'agent.text') return 'chat';
  if (t === 'permission.denied' || t === 'permission.requested' || t === 'permission.resolved') return cats.includes('err') ? 'err' : 'perm';
  if (/^approval\./.test(t) || /^command\./.test(t)) return cats.includes('err') ? 'err' : 'cmd';
  if (/^mustfix\./.test(t)) return t === 'mustfix.gate.blocked' ? 'err' : 'ok';
  if (cats.includes('err')) return 'err';
  if (/^readonly\./.test(t)) return 'ro';
  if (/^artifact\./.test(t)) return 'artifact';
  if (/^tool\./.test(t)) return 'tool';
  if (/^run\.state/.test(t) || /^flow\.|^binding\.|^preflight\./.test(t)) return 'run';
  if (/^stage\.|^attempt\.|^turn\.|^process\.|^acp\.|^prompt\./.test(t)) return 'stage';
  if (/^agent\./.test(t) || /^failure\./.test(t)) return 'agent';
  if (cats.includes('ok')) return 'ok';
  return 'info';
}

// 事件所属筛选类别（可多选）。
export function eventCats(type) {
  const t = String(type || '');
  const cats = [];
  if (/^stage\.|^attempt\.|^run\.|^flow\.|^binding\.|^preflight\./.test(t)) cats.push('stage');
  if (/^agent\.|^prompt\.|^turn\.|^acp\.|^process\.|^tool\.|^failure\./.test(t)) cats.push('agent');
  if (/^artifact\./.test(t)) cats.push('artifact');
  if (/^readonly\.|^mustfix\./.test(t)) cats.push('guard');
  if (/^command\.|^approval\.|^permission\./.test(t)) cats.push('command');
  if (/failed|error|rejected|denied|violation|blocked|conflict|cancel_not_effective|.denied/.test(t)) cats.push('err');
  if (/^run\.state\.changed/.test(t)) cats.push('ok');
  return cats;
}

function listNames(list, key) {
  if (!Array.isArray(list)) return '';
  return list.map((x) => {
    if (x === null || x === undefined) return '';
    if (typeof x === 'string' || typeof x === 'number') return String(x);
    const name = x.name || x.port || x.port_id || x.artifact_id || x.id || '';
    if (!name) return '';
    if (key === 'bytes' && x.bytes !== undefined) return name + ' · ' + fmtBytes(x.bytes);
    return name;
  }).filter(Boolean).join('、');
}

function eventText(ev) {
  const p = ev.payload || {};
  switch (ev.type) {
    case 'run.state.changed':
    case 'stage.state.changed':
      return zh(p.from) + ' → ' + zh(p.to) + (p.reason ? ' · ' + p.reason : '');
    case 'attempt.state.changed':
      return zh(p.from) + ' → ' + zh(p.to) + (p.end_reason ? ' · ' + zhEnd(p.end_reason) : '');
    case 'stage.dispatched': {
      const who = [p.harness, p.provider, p.model || p.model_requested || p.model_applied].filter(Boolean).join(' / ') || '默认绑定';
      return (p.node_id || '阶段') + (p.role ? '（' + p.role + '）' : '') + ' → ' + who
        + (p.attempt_no && Number(p.attempt_no) > 1 ? ' · 第 ' + p.attempt_no + ' 次尝试' : '');
    }
    case 'stage.result.written': {
      const ids = Array.isArray(p.artifact_ids) ? p.artifact_ids.length : 0;
      return '阶段结果已写入 · ' + zh(p.status) + (ids ? ' · 产物 ' + ids + ' 个' : '')
        + (p.model_declared_mismatch ? ' · 模型声明不一致' : '');
    }
    case 'prompt.rendered': {
      const len = (typeof p.rendered === 'string' ? p.rendered.length : 0) || (typeof p.user === 'string' ? p.user.length : 0);
      const guide = Array.isArray(p.guidance_ids) && p.guidance_ids.length ? ' · 注入指导 ' + p.guidance_ids.length + ' 条' : '';
      const notes = Array.isArray(p.injected_notes) && p.injected_notes.length ? ' · 附注 ' + p.injected_notes.length + ' 条' : '';
      return '提示词已渲染（' + len + ' 字）' + guide + notes;
    }
    case 'agent.text':
      return p.text || '（空文本）';
    case 'agent.thought':
      return '[思考] ' + (p.text || '');
    case 'tool.call.started':
      return '调用 ' + (p.tool_name || '工具') + (p.tool_call_id ? ' · ' + p.tool_call_id : '');
    case 'tool.call.completed':
      return '工具调用 ' + (p.tool_call_id || '') + ' · ' + (zh(p.status) || '完成');
    case 'artifact.submitted':
      return '产物已提交：' + (listNames(p.artifacts) || p.name || p.port_id || '—') + (p.node_id ? ' · ' + p.node_id : '');
    case 'artifact.validated':
      return '产物已校验：' + (listNames(p.artifacts) || '—') + (p.node_id ? ' · ' + p.node_id : '');
    case 'artifact.committed':
      return '产物入库：' + (listNames(p.artifacts, 'bytes') || p.name || p.artifact_id || '—') + (p.node_id ? ' · ' + p.node_id : '');
    case 'artifact.rejected':
      return '产物被拒：' + (listNames(p.artifacts) || p.reason || '—');
    case 'acp.session.created': {
      const model = p.model_applied || p.model_requested;
      return '会话已建立' + (p.session_id ? ' · ' + p.session_id : '') + (model ? ' · 模型 ' + model : '');
    }
    case 'acp.initialize.completed': {
      const info = p.agentInfo || {};
      const name = info.name || p.agent || p.agent_name || '';
      return 'ACP 握手完成' + (name ? ' · ' + name + (info.version ? ' ' + info.version : '') : '');
    }
    case 'process.started':
      return '进程已启动' + (p.pid ? ' · pid ' + p.pid : '') + (Array.isArray(p.argv) && p.argv.length ? ' · ' + p.argv[0] : '');
    case 'process.exited':
      return '进程退出' + (p.code !== null && p.code !== undefined ? ' · code ' + p.code : '')
        + (p.signal ? ' · ' + p.signal : '') + (p.reason ? ' · ' + p.reason : '');
    case 'turn.started':
      return '开始一轮对话' + (p.chars ? ' · 输入 ' + p.chars + ' 字' : '');
    case 'turn.completed': {
      const usage = p.usage && p.usage.used !== undefined ? ' · 用量 ' + p.usage.used + (p.usage.size ? '/' + p.usage.size : '') : '';
      return '本轮结束' + (p.stopReason ? ' · ' + p.stopReason : '') + usage;
    }
    case 'readonly.snapshot.taken':
      return '快照 ' + (p.file_count || 0) + ' 个文件' + (p.level ? ' · ' + p.level : '') + (p.mode ? ' · 模式 ' + p.mode : '');
    case 'readonly.snapshot.compared': {
      if (!p.has_changes) return '快照比对无差异';
      const names = [...(Array.isArray(p.changed) ? p.changed : []), ...(Array.isArray(p.added) ? p.added : []), ...(Array.isArray(p.removed) ? p.removed : [])];
      return '快照发现改动：' + (names.join('、') || '有差异');
    }
    case 'readonly.violation': {
      const names = [...(Array.isArray(p.changed) ? p.changed : []), ...(Array.isArray(p.added) ? p.added : [])];
      return '只读违规：' + (names.join('、') || p.reason || '检测到改动');
    }
    case 'readonly.mode_lock':
      return '模式锁' + (p.enabled ? '已启用' : '未启用') + ' · 模式 ' + (p.mode || p.node_mode || '—') + (p.reason ? ' · ' + p.reason : '');
    case 'failure.classified':
      return (p.category || '失败') + (p.terminal ? ' → ' + p.terminal : '') + (p.action ? ' · ' + p.action : '');
    case 'run.rejected':
      return (p.error && p.error.message) || p.reason || '运行被拒绝';
    case 'agent.guidance.queued':
      return '指导已排队' + (p.text_length ? '（' + p.text_length + ' 字）' : '') + (p.stage_id ? ' · 目标阶段 ' + shortId(p.stage_id, 12) : '');
    case 'agent.guidance.injected':
      return '指导已注入下一阶段提示词' + (p.guidance_id ? ' · ' + shortId(p.guidance_id, 12) : '');
    case 'agent.guidance.rejected':
      return '指导被拒绝' + (p.reason ? ' · ' + p.reason : '');
    case 'permission.denied':
      return '权限被拒：' + (p.title || p.tool_name || p.tool_call_id || '') + (p.reason ? ' · ' + p.reason : '');
    case 'permission.requested':
      return '请求权限：' + (p.title || p.tool_name || p.tool_call_id || '');
    case 'permission.resolved':
      return '权限结论：' + (p.decision || p.outcome || zh(p.status) || '—');
    case 'approval.granted':
      return '审批通过' + (p.command_id ? ' · ' + shortId(p.command_id, 16) : '') + (p.approver ? ' · ' + actorText(p.approver) : '');
    case 'approval.denied':
      return '审批被拒' + (p.command_id ? ' · ' + shortId(p.command_id, 16) : '') + (p.reason ? ' · ' + p.reason : '');
    case 'command.proposed': {
      const target = p.target && p.target.kind ? p.target.kind + ':' + (p.target.id || '') : '';
      return '提议 ' + (p.type || '命令') + (p.risk ? '（' + p.risk + '）' : '') + (target ? ' · 目标 ' + target : '') + (p.reason ? ' · ' + p.reason : '');
    }
    case 'command.approved':
      return (p.type || '命令') + ' 已批准' + (p.command_id ? ' · ' + shortId(p.command_id, 16) : '');
    case 'command.denied':
      return (p.type || '命令') + ' 被拒绝' + (p.reason ? ' · ' + p.reason : '');
    case 'command.executing':
      return (p.type || '命令') + ' 执行中' + (p.command_id ? ' · ' + shortId(p.command_id, 16) : '');
    case 'command.executed': {
      const runId = (p.result && p.result.run_id) || p.run_id || '';
      return (p.type || '命令') + ' 已执行' + (runId ? ' · 运行 ' + shortId(runId, 16) : '');
    }
    case 'command.failed':
      return '命令执行失败' + (p.error && p.error.message ? ' · ' + p.error.message : (p.reason ? ' · ' + p.reason : ''));
    case 'command.cancelled':
    case 'command.conflict':
    case 'command.expired':
      return (p.type || '命令') + ' ' + zh(p.to_state || ev.type.split('.')[1]) + (p.reason ? ' · ' + p.reason : '');
    case 'mustfix.gate.passed':
      return '门禁通过' + (p.summary ? ' · ' + p.summary : '') + (p.reason ? ' · ' + p.reason : '');
    case 'mustfix.gate.blocked':
      return '门禁阻塞' + (p.summary || p.reason ? ' · ' + (p.summary || p.reason) : '');
    case 'flow.loaded':
      return '流程 ' + (p.workflow_name || p.workflow_id || '') + (p.node_count !== undefined ? ' · ' + p.node_count + ' 个节点' : '');
    case 'flow.validated':
      return '流程校验完成' + (Array.isArray(p.findings) && p.findings.length ? ' · ' + p.findings.length + ' 条发现' : ' · 无发现');
    case 'binding.loaded':
      return '绑定已载入 · ' + Object.keys(p.roles || {}).length + ' 个角色' + (p.source_path ? ' · ' + p.source_path : '');
    case 'preflight.completed':
      return '预检' + (p.ok === false ? '未通过' : '通过')
        + (Array.isArray(p.checks) && p.checks.length ? ' · ' + p.checks.length + ' 项检查' : '')
        + (Array.isArray(p.blocked) && p.blocked.length ? ' · 阻塞 ' + p.blocked.length : '');
    case 'preflight.blocked':
      return '预检阻塞' + (Array.isArray(p.blocked) && p.blocked.length ? ' · ' + p.blocked.join('、') : '');
    case 'preflight.downgraded':
      return '预检降级' + (Array.isArray(p.downgrades) && p.downgrades.length ? ' · ' + p.downgrades.length + ' 项' : '');
    case 'run.cancel_requested':
      return '已请求取消' + (p.reason ? ' · ' + p.reason : '');
    case 'run.cancel_not_effective':
      return '取消未生效' + (p.reason ? ' · ' + p.reason : '');
    default: {
      if (p.message) return String(p.message);
      if (p.reason) return String(p.reason);
      if (p.summary) return String(p.summary);
      if (/^mustfix\./.test(ev.type)) return '门禁检查：' + ev.type.split('.').slice(1).join('.');
      return shortId(JSON.stringify(p), 140);
    }
  }
}

// 给一条事件生成中文视图信息：{ kind, cats, ico, label, text }。
export function eventInfo(ev) {
  const type = String(ev && ev.type ? ev.type : '');
  const cats = eventCats(type);
  const def = TYPE_LABELS[type] || [type || '事件', 'info'];
  const label = def[0];
  let ico = def[1];
  if (cats.includes('err') && !/^approval\.|^command\./.test(type)) ico = 'alert';
  if (type === 'command.proposed' && cats.includes('err')) ico = 'ban';
  const text = ev && ev.payload && type ? eventText(ev) : '';
  return { kind: kindOf(type, cats), cats, ico, label, text };
}

// ------------------------------------------------------------------ 纯渲染函数（也供 Node 渲染自检与 Agent 详情复用）

export function eventRow(ev) {
  const info = eventInfo(ev);
  const who = ev && ev.actor ? actorShort(ev.actor) : '';
  return html`<div class="rev k-${info.kind}" data-seq="${ev.seq}" data-act="toggle-ev" role="button" tabindex="0" aria-expanded="false" title="点击展开 payload">
    <span class="rev-ico">${icon(info.ico, 14)}</span>
    <div class="rev-body">
      <div class="rev-head">
        <span class="rev-label">${info.label}</span>
        <span class="rev-type">${ev.type}</span>
        ${who ? html`<span class="rev-who" title="${actorText(ev.actor)}">${who}</span>` : ''}
        <span class="rev-time mono">${fmtClock(ev.ts)}</span>
        <span class="rev-seq mono">#${ev.seq}</span>
      </div>
      <div class="rev-text">${info.text}</div>
      <div class="rev-detail" hidden></div>
    </div>
  </div>`;
}

// 点击事件行展开 / 收起 payload（首次展开时才生成 JSON）。
export function toggleEventRow(el, lookup) {
  if (!el) return;
  const detail = el.querySelector('.rev-detail');
  if (!detail) return;
  const open = !el.classList.contains('open');
  if (open) {
    if (!detail.dataset.filled) {
      const seq = Number(el.dataset.seq);
      let ev = null;
      if (typeof lookup === 'function') ev = lookup(seq);
      else if (lookup && typeof lookup.get === 'function') ev = lookup.get(seq);
      detail.innerHTML = String(html`<pre class="pre rev-json">${pretty(ev && ev.payload !== undefined ? ev.payload : {})}</pre>`);
      detail.dataset.filled = '1';
    }
    detail.hidden = false;
    el.classList.add('open');
    el.setAttribute('aria-expanded', 'true');
  } else {
    detail.hidden = true;
    el.classList.remove('open');
    el.setAttribute('aria-expanded', 'false');
  }
}

// 给一个独立容器（如抽屉）绑定事件行展开与键盘操作；lookup 可以是函数或 Map(seq → ev)。
export function bindEventToggles(root, lookup) {
  const offAct = acts(root, { 'toggle-ev': (el) => toggleEventRow(el, lookup) });
  const offKey = listen(root, 'keydown', '.rev[data-act="toggle-ev"]', (el, ev) => {
    if (ev.key === 'Enter' || ev.key === ' ') {
      ev.preventDefault();
      toggleEventRow(el, lookup);
    }
  });
  return () => {
    offAct();
    offKey();
  };
}

export function runItem(r, opts = {}) {
  const active = !!opts.active;
  const cursor = !!opts.cursor;
  return html`<button type="button" class="run-item${active ? ' active' : ''}${cursor ? ' cursor' : ''}" data-act="open-run" data-run-id="${r.run_id}" aria-current="${active ? 'true' : 'false'}" title="${r.run_id}">
    <div class="run-item-top"><span class="run-item-name truncate" title="${r.workflow_name || r.workflow_id || r.run_id}">${r.workflow_name || r.workflow_id || '运行'}</span>${zhBadge(r.state || 'unknown')}</div>
    <div class="run-item-sub">
      <span class="mono">${shortId(r.run_id, 16)}</span>
      ${r.active_agents ? html`<span title="活跃 Agent 数">${icon('cpu', 11)}${r.active_agents}</span>` : ''}
      ${r.project_name ? html`<span class="truncate" title="项目">${r.project_name}</span>` : ''}
    </div>
    <div class="run-item-sub"><span>${fmtRelative(r.updated_at || r.created_at)}</span><span class="mono">${fmtClock(r.created_at)}</span></div>
  </button>`;
}

function basename(path) {
  const parts = String(path || '').split(/[\\/]/).filter(Boolean);
  return parts.length ? parts[parts.length - 1] : '';
}

export function elapsedText(run, isActive) {
  const created = new Date(run.created_at || 0).getTime();
  const end = isActive ? Date.now() : new Date(run.updated_at || run.created_at || 0).getTime();
  const ms = Math.max(0, end - created);
  return (isActive ? '已运行 ' : '耗时 ') + (ms > 0 ? fmtDuration(ms) : '—');
}

export function overviewBar({ run, wfName, items, agents }) {
  const list = items || [];
  const total = list.length;
  const states = list.map((it) => (it.stage && it.stage.state) || '');
  const done = states.filter((s) => s === 'succeeded').length;
  const failed = states.filter((s) => ['failed', 'blocked', 'cancelled'].includes(s)).length;
  const waiting = states.filter((s) => ['waiting_human', 'waiting_question', 'waiting_permission'].includes(s)).length;
  const running = states.filter((s) => ['dispatching', 'running', 'gating', 'retry_wait'].includes(s)).length;
  const activeAgents = (agents || []).filter((a) => a && a.state !== 'ended').length;
  const state = run.state || 'unknown';
  const isActive = ACTIVE_RUN_STATES.has(state);
  const cancellable = CANCELLABLE_RUN_STATES.has(state);
  const pct = total ? Math.round((done / total) * 100) : 0;
  const toneName = failed ? 'bad' : waiting ? 'warn' : (total && done === total ? 'ok' : '');
  const project = run.project_name || basename(run.project) || '—';
  return html`<header class="run-head">
    <div class="run-head-main">
      <div class="run-head-title">
        <span class="run-head-kicker">${icon('play', 12)}运行</span>
        <h2 class="run-wf-name truncate" title="${wfName || run.workflow_id || run.run_id}">${wfName || run.workflow_id || run.run_id}</h2>
        ${zhBadge(state)}
        ${isActive ? html`<span class="run-live-pill" title="事件通过 SSE 实时推送"><i class="dot warn"></i>实时</span>` : ''}
      </div>
      <div class="run-head-meta">
        <span title="run_id（可复制）">${icon('hash', 12)}${copyable(run.run_id)}</span>
        <span title="项目">${icon('folder', 12)}${project}</span>
        <span title="创建时间">${icon('clock', 12)}${fmtTime(run.created_at)}</span>
        <span data-run-elapsed="${run.created_at || ''}" data-run-ended="${isActive ? '' : (run.updated_at || '')}" title="${isActive ? '已运行时长' : '总耗时'}">${icon('activity', 12)}<span class="run-elapsed-text">${elapsedText(run, isActive)}</span></span>
        <span title="未结束的 Agent Attempt 数">${icon('bot', 12)}活跃 Agent ${activeAgents}</span>
      </div>
      <div class="run-progress-row" title="阶段进度：已完成 ${done} / 共 ${total}">
        <span class="run-progress-label">阶段 <b>${done}</b>/${total}</span>
        ${progress(pct, toneName)}
        <span class="run-progress-note">完成 ${done}${running ? ' · 进行 ' + running : ''}${waiting ? ' · 等待 ' + waiting : ''}${failed ? ' · 失败 ' + failed : ''}</span>
      </div>
    </div>
    <div class="run-head-actions">
      <button type="button" class="btn btn-sm btn-ghost" data-act="refresh-run" title="重新拉取运行详情">${icon('refresh', 13)}刷新</button>
      <button type="button" class="btn btn-sm" data-act="guidance" title="在右侧「指导」里发送人类指导">${icon('send', 13)}发送指导</button>
      <button type="button" class="btn btn-sm btn-danger" data-act="cancel-run"${cancellable ? '' : ' disabled'} title="${cancellable ? '生成 run.cancel 请求（L2，需人类批准）' : (isActive ? '正在取消中' : '运行已结束，无需取消')}">${icon('stop', 13)}取消运行</button>
    </div>
  </header>`;
}

export function artifactRow(a, opts = {}) {
  const stageLabel = opts.stageLabel || '';
  return html`<div class="run-art">
    <span class="run-art-ico">${icon('file', 14)}</span>
    <div class="run-art-main">
      <div class="run-art-name"><span class="truncate" title="${a.name || a.artifact_id}">${a.name || a.artifact_id}</span>${opts.compact ? '' : html`<span class="badge">${a.kind || 'file'}</span>`}</div>
      <div class="run-art-sub truncate" title="sha256 ${a.sha256 || '—'}">${fmtBytes(a.bytes || 0)}${a.sha256 ? ' · ' + shortId(a.sha256, 12) : ''}${stageLabel ? ' · ' + stageLabel : ''}</div>
    </div>
    <button type="button" class="btn btn-xs" data-act="open-artifact" data-artifact-id="${a.artifact_id}" data-artifact-name="${a.name || ''}" data-artifact-bytes="${Number(a.bytes || 0)}" title="在抽屉里查看产物内容">${icon('eye', 12)}查看</button>
  </div>`;
}

export function stageCard(item) {
  const stage = (item && item.stage) || {};
  const attempts = (item && item.attempts) || [];
  const artifacts = (item && item.artifacts) || [];
  const ro = (item && item.readonly) || {};
  const gate = (item && item.gate_verdict) || 'none';
  const modeLock = ro.mode_lock || null;
  return html`<article class="card run-stage">
    <div class="run-stage-head">
      <span class="run-stage-node">${stage.node_id || '阶段'}</span>
      ${zhBadge(stage.state || 'unknown')}
      <span class="run-stage-id" title="stage_id：${stage.stage_id || ''}">${copyable(stage.stage_id || '—', shortId(stage.stage_id || '—', 14))}</span>
    </div>
    <div class="run-stage-tags">
      ${stage.role ? badge(stage.role, '') : ''}
      ${stage.mode ? badge(stage.mode, stage.mode === 'edit' ? 'warn' : 'info') : ''}
      ${gate !== 'none' ? badge(GATE_LABELS[gate] || zh(gate), tone(gate)) : html`<span class="badge" title="还没有门禁裁决事件">${GATE_LABELS.none}</span>`}
      ${stage.worktree ? html`<span class="badge info" title="在独立 git worktree 里执行">${icon('git-branch', 11)}worktree</span>` : ''}
    </div>
    ${stage.reason ? html`<div class="run-stage-reason">${icon('info', 12)}<span>${stage.reason}</span></div>` : ''}
    <div class="run-attempts">
      ${attempts.length
        ? attempts.map((a) => html`<div class="run-attempt" title="attempt_id：${a.attempt_id || ''}">
            <span class="run-attempt-no">${icon('bot', 13)}${shortId(a.attempt_id || '—', 14)}</span>
            ${zhBadge(a.state || 'unknown')}
            ${a.end_reason ? html`<span class="run-attempt-end">${icon('flag', 11)}${zhEnd(a.end_reason)}</span>` : ''}
            ${a.agent_id ? html`<a class="run-attempt-agent" href="#/agents" title="到 Agent 值班台查看 ${a.agent_id}">${shortId(a.agent_id, 14)}</a>` : ''}
            <span class="run-attempt-time">${fmtClock(a.updated_at || a.created_at)}</span>
          </div>`)
        : html`<div class="run-muted-line">没有 Attempt 记录</div>`}
    </div>
    <div class="run-stage-facts">
      <span class="run-fact">${icon('eye', 12)}快照 ${ro.snapshots || 0}</span>
      <span class="run-fact">${icon('target', 12)}比对 ${ro.comparisons || 0}</span>
      <span class="run-fact${ro.violations ? ' bad' : ''}">${icon('alert', 12)}违规 ${ro.violations || 0}</span>
      <span class="run-fact">${icon('shield-check', 12)}门禁 ${gate === 'none' ? GATE_LABELS.none : zh(gate)}</span>
      ${modeLock ? html`<span class="run-fact${modeLock.enabled ? ' ok' : ''}" title="${modeLock.reason || '模式锁结论'}">${icon('lock', 12)}模式锁 ${modeLock.enabled ? '已启用' : '未启用'}${modeLock.mode ? '（' + modeLock.mode + '）' : ''}</span>` : ''}
    </div>
    ${artifacts.length ? html`<div class="run-stage-arts">${artifacts.map((a) => artifactRow(a, { compact: true }))}</div>` : ''}
  </article>`;
}

function isPendingCommand(cmd) {
  const state = String((cmd && cmd.state) || '').toLowerCase();
  return state === 'proposed' || state === 'pending' || state === 'approved' || state === 'executing';
}

export function commandCard(cmd) {
  if (!cmd) return '';
  const state = String(cmd.state || 'unknown').toLowerCase();
  const payload = {
    params: cmd.params || {},
    expected_revision: cmd.expected_revision,
    result: cmd.result !== undefined ? cmd.result : null,
    error: cmd.error !== undefined ? cmd.error : null,
  };
  return html`<article class="card run-cmd${isPendingCommand(cmd) ? ' is-pending' : ''}">
    <div class="run-cmd-head">
      <span class="run-cmd-type">${icon('command', 13)}${cmd.type || '命令'}</span>
      ${zhBadge(state)}
      ${cmd.risk ? badge(cmd.risk, cmd.risk === 'L2' ? 'warn' : '') : ''}
      ${isPendingCommand(cmd) ? html`<span class="badge info" title="L2 命令需要人类逐次批准">${icon('shield-check', 11)}待审批流</span>` : ''}
      <span class="run-cmd-time">${fmtRelative(cmd.updated_at || cmd.created_at)}</span>
    </div>
    <div class="run-cmd-reason">${cmd.request_reason || cmd.reason || '—'}</div>
    <div class="run-cmd-id">${shortId(cmd.command_id || '—', 22)}${cmd.target_kind ? ' · ' + cmd.target_kind + ':' + (cmd.target_id || '') : ''}</div>
    <details class="run-cmd-details"><summary>参数与结果</summary><pre class="pre">${pretty(payload)}</pre></details>
    <div class="run-cmd-actions">
      ${isPendingCommand(cmd) ? html`<button type="button" class="btn btn-xs btn-soft" data-act="go-approvals">${icon('shield-check', 12)}去审批收件箱</button>` : ''}
      ${cmd.error ? html`<span class="hint bad">${cmd.error.message || cmd.error.code || '执行出错'}</span>` : ''}
    </div>
  </article>`;
}

export function collectArtifacts(d) {
  if (!d) return [];
  const out = [];
  const seen = new Set();
  for (const it of d.items || []) {
    const node = it && it.stage ? it.stage.node_id : '';
    for (const a of (it && it.artifacts) || []) {
      if (a && a.artifact_id && !seen.has(a.artifact_id)) {
        seen.add(a.artifact_id);
        out.push({ ...a, _node: node });
      }
    }
  }
  if (!out.length) {
    for (const a of d.artifacts || []) {
      if (a && a.artifact_id && !seen.has(a.artifact_id)) {
        seen.add(a.artifact_id);
        out.push(a);
      }
    }
  }
  return out;
}

export function inspectorStages(d) {
  const items = (d && d.items) || [];
  if (!items.length) {
    return html`<div class="run-inspect-empty">${emptyState({ ico: 'layers', title: '还没有阶段记录', sub: '工头派发第一个阶段后，这里会出现阶段卡片、Attempt、门禁裁决与只读结论。', small: true })}</div>`;
  }
  return html`${items.map(stageCard)}`;
}

export function inspectorArtifacts(d) {
  const arts = collectArtifacts(d);
  if (!arts.length) {
    return html`<div class="run-inspect-empty">${emptyState({ ico: 'inbox', title: '还没有产物入库', sub: 'Agent 通过 submit_artifact 提交并通过校验后，会以不可变产物入库；点「查看」可读正文。', small: true })}</div>`;
  }
  return html`<div class="run-tab-intro">${icon('info', 13)}<span>产物不可变、按 sha256 寻址；点「查看」打开预览抽屉，文本内容按 16 KiB 分段加载。</span></div>${arts.map((a) => artifactRow(a, { stageLabel: a._node || '' }))}`;
}

export function inspectorCommands(d) {
  const cmds = ((d && d.related_commands) || []).slice().reverse();
  const pending = cmds.some(isPendingCommand);
  return html`<div class="run-tab-intro">${icon('shield-check', 13)}<span>写操作全部记为 L2 命令，需人类在审批收件箱批准后才会执行。${pending ? ' 当前有命令在等待审批。' : ''}</span><button type="button" class="btn btn-xs btn-soft" data-act="go-approvals">${icon('external', 12)}审批收件箱</button></div>${cmds.length ? cmds.map(commandCard) : html`<div class="run-inspect-empty">${emptyState({ ico: 'command', title: '没有关联命令', sub: '发起这次运行的 run.start、取消请求与指导命令都会出现在这里。', small: true })}</div>`}`;
}

function artifactDrawerBody(st) {
  const a = st.meta || {};
  const ex = st.excerpt || {};
  return html`<div class="run-art-drawer">
    ${kv([
      ['artifact_id', copyable(a.artifact_id || st.id)],
      ['名称 / 类型', html`<span>${a.name || ex.name || '—'} <span class="badge">${a.kind || ex.kind || '—'}</span></span>`],
      ['大小', html`<span>${fmtBytes(a.bytes !== undefined ? a.bytes : (ex.total_bytes || 0))}${st.text ? html` <span class="run-muted">（已加载 ${fmtNumber(st.text.length)} 字）</span>` : ''}</span>`],
      ['sha256', copyable(a.sha256 || '—')],
      a.stage_id ? ['stage_id', html`<span class="mono break">${a.stage_id}</span>`] : null,
      a.attempt_id ? ['attempt_id', html`<span class="mono break">${a.attempt_id}</span>`] : null,
      a.path ? ['存储路径', html`<span class="mono break">${a.path}</span>`] : null,
    ])}
    <div class="run-art-content-head"><span class="section-title">内容</span><span class="hint">${st.truncated ? '还有更多内容未加载' : '已加载全部内容'}</span></div>
    <pre class="pre run-art-pre">${st.text || '（空）'}</pre>
    ${st.truncated ? html`<div class="run-art-more"><button type="button" class="btn btn-sm" data-act="art-more">${icon('arrow-down', 13)}加载后续 16 KiB</button><span class="hint">按字节分段读取；内容来自不可变产物存储。</span></div>` : ''}
  </div>`;
}

// 产物预览抽屉：文本类分段加载（GET /api/artifacts/{id}/content?start=&length=）。
export function openArtifactDrawer(artifactId, hint = {}) {
  const st = {
    id: artifactId,
    meta: hint || {},
    excerpt: null,
    text: '',
    next: 0,
    total: Number(hint.bytes || 0),
    truncated: false,
    loading: false,
    error: null,
  };
  let offCopy = null;
  const sheet = openDrawer({
    kicker: '不可变产物',
    title: hint.name || '产物',
    size: 'lg',
    body: loadingBox('正在读取产物…'),
    actions: [
      { id: 'close', label: '关闭', kind: 'ghost' },
      {
        id: 'copy',
        label: '复制已加载内容',
        icon: 'copy',
        onClick: () => {
          if (!st.text) {
            toast('还没有可复制的内容', 'warn');
            return false;
          }
          copyText(st.text).then(() => toast('已复制 ' + fmtNumber(st.text.length) + ' 字', 'ok'), () => toast('复制失败', 'bad'));
          return false;
        },
      },
    ],
    onClose: () => {
      if (offCopy) offCopy();
    },
  });
  offCopy = bindCopy(sheet.el);

  function bindBodyEvents() {
    const more = sheet.body.querySelector('[data-act="art-more"]');
    if (more) on(more, 'click', () => loadChunk(false));
    const retry = sheet.body.querySelector('[data-act="retry"]');
    if (retry) on(retry, 'click', () => loadChunk(true));
  }

  function paint() {
    if (st.error) {
      sheet.setBody(errorBox(st.error, { title: '读取产物失败', retry: true }));
      bindBodyEvents();
      return;
    }
    if (!st.excerpt) {
      sheet.setBody(loadingBox('正在读取产物…'));
      return;
    }
    sheet.setTitle((st.meta && st.meta.name) || st.id);
    sheet.setBody(artifactDrawerBody(st));
    bindBodyEvents();
  }

  async function loadChunk(reset) {
    if (st.loading) return;
    if (reset) {
      st.error = null;
      st.excerpt = null;
      st.text = '';
      st.next = 0;
      st.truncated = false;
    }
    st.loading = true;
    if (reset) paint();
    else {
      const btn = sheet.body.querySelector('[data-act="art-more"]');
      if (btn) {
        btn.disabled = true;
        btn.setAttribute('aria-busy', 'true');
      }
    }
    try {
      const res = await get('/api/artifacts/' + encodeURIComponent(st.id) + '/content' + qs({ start: st.next, length: ART_CHUNK }), { timeout: 30000 });
      const art = (res.meta && res.meta.artifact) || st.meta || {};
      st.meta = { ...st.meta, ...art };
      const ex = res.excerpt || {};
      st.excerpt = ex;
      st.text += typeof ex.excerpt === 'string' ? ex.excerpt : '';
      st.next = Number(ex.start || 0) + ART_CHUNK;
      st.total = ex.total_bytes !== undefined ? ex.total_bytes : st.total;
      st.truncated = !!ex.truncated;
      st.error = null;
    } catch (err) {
      st.error = err;
    } finally {
      st.loading = false;
    }
    if (document.contains(sheet.el)) paint();
  }

  loadChunk(true);
}

function showProposalResult(res, what) {
  const proposal = (res && res.proposal) || {};
  const approval = (res && res.approval) || proposal.approval || null;
  const command = (res && res.command) || proposal.command || null;
  const approvalId = approval && approval.approval_id ? approval.approval_id : '';
  if (!approvalId) {
    toast(what + '已提交' + (command && command.command_id ? '：' + command.command_id : ''), 'ok');
    return;
  }
  openModal({
    kicker: 'L2 审批',
    title: what + '已生成，等待人类批准',
    body: html`<div class="flex-col gap-3 run-proposal-kv">
      ${callout({ toneName: 'warn', title: 'L2 命令不会自动执行', text: '到审批收件箱里点「批准并执行」后才会真正生效；目标状态变化后旧批准会自动失效。' })}
      ${kv([
        ['命令类型', html`<span class="mono">${(command && command.type) || '—'}</span>`],
        ['命令 ID', html`<span class="mono break">${(command && command.command_id) || '—'}</span>`],
        ['审批 ID', html`<span class="mono break">${approvalId}</span>`],
        ['当前状态', zhBadge((command && command.state) || 'proposed')],
      ])}
    </div>`,
    actions: [
      { id: 'later', label: '稍后处理', kind: 'ghost' },
      {
        id: 'go',
        label: '打开审批收件箱',
        kind: 'primary',
        icon: 'shield-check',
        onClick: () => {
          navigate('/approvals');
        },
      },
    ],
  });
}

// ------------------------------------------------------------------ 视图

export default {
  title: '运行控制台',
  subtitle: (params) => (params && params.id ? '实时事件流 · 阶段 · 产物 · 命令 · 指导' : '选择一次运行查看实时事件流，或发起新运行'),
  scope: 'runs',
  flush: true,

  async render(ctx) {
    const { container, cleanup, signal } = ctx;
    const $ = (sel) => container.querySelector(sel);

    const model = {
      runId: ctx.params && ctx.params.id ? String(ctx.params.id) : '',
      runs: [],
      wfName: '',
      projectName: '',
      list: { filter: 'all', q: '', cursorId: '' },
      detail: null,
      detailError: null,
      events: [],
      evBySeq: new Map(),
      hayBySeq: new Map(),
      stageById: new Map(),
      agentOpts: [],
      agentByAttempt: new Map(),
      stream: { q: '', cat: 'all', stage: '', agent: '', follow: true, unread: 0, limit: STREAM_LIMIT_STEP },
      qTokens: [],
      inspector: 'stages',
      guide: { text: '', stageId: '', reason: '', last: null },
      visibleCount: 0,
      shownCount: 0,
    };

    // ---------- 工具函数 ----------
    function startNewRun() {
      const wfs = (state.boot && state.boot.workflows) || [];
      if (wfs.length === 1 && wfs[0].id) setIntent({ type: 'run', workflowId: wfs[0].id });
      else setIntent({ type: 'run' });
      navigate('/workflows');
    }

    function filteredRuns() {
      const f = RUN_FILTERS.find((x) => x.id === model.list.filter) || RUN_FILTERS[0];
      const tokens = String(model.list.q || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
      return model.runs.filter((r) => {
        if (!f.match(r)) return false;
        if (!tokens.length) return true;
        const hay = [r.run_id, r.workflow_id, r.workflow_name, r.project_name, r.project, r.state, zh(r.state)].filter(Boolean).join(' ').toLowerCase();
        return tokens.every((t) => hay.includes(t));
      });
    }

    function syncCursorClass(scroll) {
      const listEl = $('#runSideList');
      if (!listEl) return;
      let target = null;
      for (const el of listEl.querySelectorAll('.run-item')) {
        const on = el.dataset.runId === model.list.cursorId;
        el.classList.toggle('cursor', on);
        if (on) target = el;
      }
      if (scroll && target && target.scrollIntoView) target.scrollIntoView({ block: 'nearest' });
    }

    function moveCursor(delta) {
      const items = filteredRuns();
      if (!items.length) return;
      let idx = items.findIndex((r) => r.run_id === model.list.cursorId);
      idx = idx < 0 ? 0 : (idx + delta + items.length) % items.length;
      model.list.cursorId = items[idx].run_id;
      syncCursorClass(true);
    }

    function updateSide() {
      const side = $('#runSide');
      if (!side) return;
      const countEl = side.querySelector('.run-side-count');
      if (countEl) countEl.textContent = String(model.runs.length);
      for (const chip of side.querySelectorAll('[data-act="filter"]')) {
        const id = chip.dataset.filter;
        const f = RUN_FILTERS.find((x) => x.id === id);
        const n = f ? model.runs.filter(f.match).length : 0;
        const active = id === model.list.filter;
        chip.classList.toggle('active', active);
        chip.setAttribute('aria-pressed', active ? 'true' : 'false');
        const cnt = chip.querySelector('.run-chip-n');
        if (cnt) cnt.textContent = String(n);
      }
      const listEl = $('#runSideList');
      if (!listEl) return;
      const items = filteredRuns();
      if (!model.runs.length) {
        setHtml(listEl, html`<div class="run-side-empty">${emptyState({ ico: 'play', title: '还没有运行', sub: '点下方「发起新运行」，或在命令面板里运行一个工作流。', small: true })}</div>`);
        return;
      }
      if (!items.length) {
        setHtml(listEl, html`<div class="run-side-empty">${emptyState({ ico: 'search', title: '没有匹配的运行', sub: '换个关键词或筛选条件再试。', actions: html`<button type="button" class="btn btn-xs" data-act="clear-list-filters">${icon('filter', 12)}清除筛选</button>`, small: true })}</div>`);
        return;
      }
      if (!items.some((r) => r.run_id === model.list.cursorId)) model.list.cursorId = items[0].run_id;
      setHtml(listEl, html`${items.map((r) => runItem(r, { active: r.run_id === model.runId, cursor: r.run_id === model.list.cursorId }))}`);
    }

    function mergeEvent(ev) {
      if (!ev || ev.seq === undefined || ev.seq === null || model.evBySeq.has(ev.seq)) return false;
      model.evBySeq.set(ev.seq, ev);
      model.events.push(ev);
      return true;
    }

    function hayOf(ev) {
      let hay = model.hayBySeq.get(ev.seq);
      if (hay === undefined) {
        const info = eventInfo(ev);
        let payloadText = '';
        try {
          payloadText = JSON.stringify(ev.payload || {}).slice(0, 4000);
        } catch (_) {
          payloadText = '';
        }
        hay = [ev.type, info.label, info.text, actorShort(ev.actor), ev.stage_id || '', ev.attempt_id || '', ev.agent_id || '', payloadText]
          .join(' ').toLowerCase();
        model.hayBySeq.set(ev.seq, hay);
      }
      return hay;
    }

    function streamFiltersActive() {
      const f = model.stream;
      return !!(f.cat !== 'all' || f.stage || f.agent || String(f.q || '').trim());
    }

    function streamMatches(ev, f) {
      if (f.cat !== 'all' && !eventCats(ev.type).includes(f.cat)) return false;
      if (f.stage && ev.stage_id !== f.stage) return false;
      if (f.agent) {
        const opt = model.agentByAttempt.get(f.agent);
        if (!opt) return false;
        const hit = (ev.attempt_id && ev.attempt_id === opt.attempt_id) || (opt.agent_id && ev.agent_id === opt.agent_id);
        if (!hit) return false;
      }
      if (model.qTokens.length) {
        const hay = hayOf(ev);
        for (const t of model.qTokens) if (!hay.includes(t)) return false;
      }
      return true;
    }

    function computeVisible() {
      const f = model.stream;
      const out = [];
      for (const ev of model.events) if (streamMatches(ev, f)) out.push(ev);
      return out;
    }

    function groupEvents(list) {
      const groups = [];
      const map = new Map();
      for (const ev of list) {
        const key = ev.stage_id || '__run__';
        let g = map.get(key);
        if (!g) {
          g = { key, stage_id: ev.stage_id || '', events: [] };
          map.set(key, g);
          groups.push(g);
        }
        g.events.push(ev);
      }
      return groups;
    }

    function groupHead(g, count) {
      if (!g.stage_id) {
        return html`<div class="rev-group-head static"><span class="rev-group-ico">${icon('flag', 13)}</span><span class="rev-group-name">运行级</span><span class="rev-group-sub">运行状态、流程、命令与审批</span><span class="rev-group-count" data-gcount>${count} 条</span></div>`;
      }
      const stage = model.stageById.get(g.stage_id);
      return html`<button type="button" class="rev-group-head" data-act="filter-stage" data-stage="${g.stage_id}" title="只看这个阶段的事件：${g.stage_id}">
        <span class="rev-group-ico">${icon('layers', 13)}</span>
        <span class="rev-group-name">${(stage && stage.node_id) || '阶段'}</span>
        ${stage && stage.role ? badge(stage.role, '') : ''}
        ${stage ? zhBadge(stage.state || 'unknown') : html`<span class="badge mono">${shortId(g.stage_id, 12)}</span>`}
        ${stage ? html`<span class="rev-group-sub mono">${shortId(g.stage_id, 12)}</span>` : ''}
        <span class="rev-group-count" data-gcount>${count} 条</span>
        <span class="rev-group-ico">${icon('filter', 11)}</span>
      </button>`;
    }

    function groupHtml(g) {
      return html`<section class="rev-group" data-group="${g.key}">${groupHead(g, g.events.length)}<div class="rev-group-body">${g.events.map(eventRow)}</div></section>`;
    }

    function scrollToBottomNow() {
      const el = $('#runStream');
      if (el) el.scrollTop = el.scrollHeight;
    }

    function updateFollowButton() {
      const btn = $('#runFollowBtn');
      if (!btn) return;
      const show = !model.stream.follow;
      btn.hidden = !show;
      const label = btn.querySelector('span');
      if (label) label.textContent = model.stream.unread ? '回到最新（' + model.stream.unread + ' 条新事件）' : '回到最新';
    }

    function updateStreamCount(visible, shown) {
      const el = $('#runStreamCount');
      if (!el) return;
      const total = model.events.length;
      const v = visible === undefined ? model.visibleCount : visible;
      const s = shown === undefined ? model.shownCount : shown;
      let text = streamFiltersActive() ? '显示 ' + v + ' / 共 ' + total + ' 条' : total + ' 条';
      if (s !== undefined && s !== null && s < v) text += ' · 已渲染最近 ' + s + ' 条';
      el.textContent = text;
    }

    function renderStreamAll(opts) {
      const streamEl = $('#runStream');
      if (!streamEl) return;
      const keepTop = opts && opts.keepScroll ? streamEl.scrollTop : null;
      const visible = computeVisible();
      const limit = Math.max(STREAM_LIMIT_STEP, model.stream.limit);
      const shown = visible.length > limit ? visible.slice(-limit) : visible;
      model.visibleCount = visible.length;
      model.shownCount = shown.length;
      updateStreamCount(visible.length, shown.length);
      if (!model.events.length) {
        setHtml(streamEl, html`<div class="run-stream-state">${emptyState({ ico: 'activity', title: '还没有事件', sub: '运行刚起步。新事件到达时会实时出现在这里；点任意一条可以展开它的 payload。', small: true })}</div>`);
        updateFollowButton();
        return;
      }
      if (!visible.length) {
        setHtml(streamEl, html`<div class="run-stream-state">${emptyState({ ico: 'filter', title: '没有符合条件的事件', sub: '换个关键词，或清除筛选后再看。', actions: html`<button type="button" class="btn btn-sm" data-act="clear-stream-filters">${icon('filter', 13)}清除筛选</button>`, small: true })}</div>`);
        updateFollowButton();
        return;
      }
      const groups = groupEvents(shown);
      setHtml(streamEl, html`${visible.length > shown.length
        ? html`<div class="run-stream-more"><button type="button" class="btn btn-xs" data-act="stream-more">${icon('chevron-down', 12)}加载更早的 ${Math.min(STREAM_LIMIT_STEP, visible.length - shown.length)} 条（已显示最近 ${shown.length} / ${visible.length}）</button></div>`
        : ''}${groups.map(groupHtml)}`);
      if (keepTop !== null) streamEl.scrollTop = keepTop;
      if (model.stream.follow) scrollToBottomNow();
      updateFollowButton();
    }

    // 事件流增量追加：SSE 新事件只插一行，不整栏重绘。
    function appendEventLive(ev) {
      const streamEl = $('#runStream');
      if (!streamEl) return;
      if (!streamMatches(ev, model.stream)) {
        updateStreamCount();
        return;
      }
      const placeholder = streamEl.querySelector('.run-stream-state');
      if (placeholder) placeholder.remove();
      const key = ev.stage_id || '__run__';
      // 按 data-group 找到已有分组再追加，口径与全量 groupEvents() 一致（同阶段事件归入同一组）。
      let groupEl = null;
      for (const g of streamEl.querySelectorAll('.rev-group')) {
        if (g.dataset.group === key) {
          groupEl = g;
          break;
        }
      }
      if (!groupEl) {
        groupEl = node(groupHtml({ key, stage_id: ev.stage_id || '', events: [] }));
        streamEl.appendChild(groupEl);
      }
      const body = groupEl.querySelector('.rev-group-body');
      if (!body) return;
      const row = node(eventRow(ev));
      row.classList.add('enter');
      body.appendChild(row);
      const gcount = groupEl.querySelector('[data-gcount]');
      if (gcount) gcount.textContent = body.children.length + ' 条';
      model.shownCount = (model.shownCount || 0) + 1;
      model.visibleCount = (model.visibleCount || 0) + 1;
      // 阈值随「加载更早」后的 limit 一起放宽；超限时只裁剪最旧的行，不再整栏重绘。
      const maxRows = Math.max(STREAM_MAX_ROWS, model.stream.limit);
      if (streamEl.querySelectorAll('.rev').length > maxRows) {
        const prevH = streamEl.scrollHeight;
        const prevTop = streamEl.scrollTop;
        while (streamEl.querySelectorAll('.rev').length > maxRows) {
          const first = streamEl.querySelector('.rev');
          if (!first) break;
          const firstGroup = first.closest('.rev-group');
          first.remove();
          if (model.shownCount > 0) model.shownCount -= 1;
          if (firstGroup) {
            const firstBody = firstGroup.querySelector('.rev-group-body');
            const left = firstBody ? firstBody.children.length : 0;
            if (!left) firstGroup.remove();
            else {
              const firstCount = firstGroup.querySelector('[data-gcount]');
              if (firstCount) firstCount.textContent = left + ' 条';
            }
          }
        }
        if (!model.stream.follow) streamEl.scrollTop = Math.max(0, prevTop - (prevH - streamEl.scrollHeight));
      }
      updateStreamCount();
      if (model.stream.follow) {
        model.stream.unread = 0;
        scrollToBottomNow();
      } else {
        model.stream.unread += 1;
      }
      updateFollowButton();
    }

    function onStreamScroll() {
      const streamEl = $('#runStream');
      if (!streamEl) return;
      const nearBottom = streamEl.scrollHeight - streamEl.scrollTop - streamEl.clientHeight < 28;
      if (nearBottom) {
        model.stream.follow = true;
        model.stream.unread = 0;
      } else if (model.events.length) {
        model.stream.follow = false;
      }
      updateFollowButton();
    }

    function toggleFollow(force) {
      model.stream.follow = force === true ? true : !model.stream.follow;
      model.stream.unread = 0;
      if (model.stream.follow) scrollToBottomNow();
      updateFollowButton();
    }

    function loadEarlier() {
      const streamEl = $('#runStream');
      if (!streamEl) return;
      const wasFollow = model.stream.follow;
      const prevH = streamEl.scrollHeight;
      const prevTop = streamEl.scrollTop;
      model.stream.limit += STREAM_LIMIT_STEP;
      model.stream.follow = false;
      renderStreamAll();
      if (!wasFollow) streamEl.scrollTop = prevTop + (streamEl.scrollHeight - prevH);
      model.stream.follow = wasFollow;
      updateFollowButton();
    }

    function syncStreamControls() {
      const s = model.stream;
      const qEl = $('#evSearch');
      if (qEl && qEl.value !== s.q) qEl.value = s.q;
      const catEl = $('#evCat');
      if (catEl) catEl.value = s.cat;
      const stEl = $('#evStage');
      if (stEl) stEl.value = s.stage;
      const agEl = $('#evAgent');
      if (agEl) agEl.value = s.agent;
    }

    function setStreamFilter(patch) {
      Object.assign(model.stream, patch);
      model.stream.limit = STREAM_LIMIT_STEP;
      model.stream.follow = true;
      model.stream.unread = 0;
      if ('q' in patch) model.qTokens = String(patch.q || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
      syncStreamControls();
      renderStreamAll();
      scrollToBottomNow();
    }

    function rebuildStreamOptions() {
      const d = model.detail;
      const stages = (d && d.stages) || ((d && d.items) || []).map((it) => it.stage).filter(Boolean);
      const stageSel = $('#evStage');
      if (stageSel) {
        if (model.stream.stage && !stages.some((s) => s.stage_id === model.stream.stage)) model.stream.stage = '';
        const sig = stages.map((s) => s.stage_id + ':' + s.state + ':' + s.node_id).join('|');
        if (stageSel.dataset.sig !== sig) {
          stageSel.dataset.sig = sig;
          stageSel.innerHTML = String(html`<option value="">全部阶段</option>${stages.map((s) => html`<option value="${s.stage_id}"${s.stage_id === model.stream.stage ? ' selected' : ''}>${s.node_id}${s.role ? ' · ' + s.role : ''}（${shortId(s.stage_id, 10)}）</option>`)}`);
          stageSel.value = model.stream.stage;
        }
      }
      const agents = (d && d.agents) || [];
      model.agentOpts = agents.map((a) => {
        const st = model.stageById.get(a.stage_id);
        const label = ((st && st.node_id) || shortId(a.stage_id || '', 10) || '阶段') + ' · ' + (a.harness || 'agent') + '（' + shortId(a.attempt_id || a.agent_id || '', 8) + '）';
        return { attempt_id: a.attempt_id || '', agent_id: a.agent_id || '', label };
      }).filter((o) => o.attempt_id);
      model.agentByAttempt = new Map(model.agentOpts.map((o) => [o.attempt_id, o]));
      const agentSel = $('#evAgent');
      if (agentSel) {
        if (model.stream.agent && !model.agentByAttempt.has(model.stream.agent)) model.stream.agent = '';
        const sig = model.agentOpts.map((o) => o.attempt_id + ':' + o.label).join('|');
        if (agentSel.dataset.sig !== sig) {
          agentSel.dataset.sig = sig;
          agentSel.innerHTML = String(html`<option value="">全部 Agent</option>${model.agentOpts.map((o) => html`<option value="${o.attempt_id}"${o.attempt_id === model.stream.agent ? ' selected' : ''}>${o.label}</option>`)}`);
          agentSel.value = model.stream.agent;
        }
      }
    }

    function syncGuideFromDom() {
      const ta = $('#guideText');
      if (ta) model.guide.text = ta.value;
      const st = $('#guideStage');
      if (st) model.guide.stageId = st.value;
      const rs = $('#guideReason');
      if (rs) model.guide.reason = rs.value;
    }

    function renderHeader() {
      const headEl = $('#runHead');
      if (!headEl) return;
      const d = model.detail;
      if (!d || !d.run) {
        setHtml(headEl, html`<header class="run-head"><div class="run-head-main"><div class="run-head-title"><h2 class="run-wf-name truncate">${model.runId}</h2>${badge('读取中', 'warn')}</div><div class="run-head-meta"><span class="mono">${icon('hash', 12)}${model.runId}</span></div></div></header>`);
        return;
      }
      const wfName = model.wfName || d.run.workflow_id || d.run.run_id;
      setHtml(headEl, overviewBar({
        run: { ...d.run, project_name: model.projectName || d.run.project_name || '' },
        wfName,
        items: d.items || [],
        agents: d.agents || [],
      }));
    }

    function inspectorGuidance(d) {
      const stages = (d && d.stages) || [];
      const g = model.guide;
      return html`<div class="run-guide">
        ${callout({ toneName: 'warn', title: 'queue 档：不打断当前轮', text: '指导会进入 queue，等下一个阶段开始、渲染提示词时注入；它作为数据附在提示词末尾，不是系统指令，也不会被当成命令直接执行。' })}
        <div class="run-guide-form">
          <label class="field"><span class="label">目标阶段</span>
            <select class="select" id="guideStage">
              <option value="">下一个阶段开始前（run 级 pending 指导）</option>
              ${stages.map((s) => html`<option value="${s.stage_id}"${s.stage_id === g.stageId ? ' selected' : ''}>${s.node_id}${s.role ? ' · ' + s.role : ''} · ${zh(s.state)}（${shortId(s.stage_id, 12)}）</option>`)}
            </select>
          </label>
          <label class="field"><span class="label">指导文本</span>
            <textarea class="textarea" id="guideText" rows="6" placeholder="例如：先补 holdout 验证，再给最终结论。">${g.text}</textarea>
            <span class="hint">越具体、越可验证越好；指导以人类身份入队，并标为数据注入。</span>
          </label>
          <label class="field"><span class="label">理由（写入命令审计）</span>
            <input class="input" id="guideReason" value="${g.reason}" placeholder="人类向工作流发送指导" spellcheck="false">
          </label>
          <div class="run-guide-actions">
            <button type="button" class="btn btn-primary btn-sm" data-act="send-guidance">${icon('send', 13)}生成指导命令（需审批）</button>
          </div>
          <div class="hint">提交后会生成一条 agent.send_guidance 的 L2 命令；到「审批收件箱」批准后才会真正入队。</div>
        </div>
        ${g.last ? html`<div class="run-guide-result">${callout({
          toneName: 'warn',
          title: '指导命令已生成，等待人类批准',
          text: '命令 ' + shortId(g.last.command_id || '—', 24) + (g.last.approval_id ? ' · 审批 ' + shortId(g.last.approval_id, 24) : '') + ' 已进入审批收件箱；批准后才真正入队。',
          actions: html`<button type="button" class="btn btn-sm btn-soft" data-act="go-approvals">${icon('shield-check', 13)}打开审批收件箱</button>`,
        })}</div>` : ''}
      </div>`;
    }

    function updateGuideOptions() {
      const sel = $('#guideStage');
      if (!sel) {
        // 详情加载期间切到「指导」tab 时正文可能还停在占位状态，找不到表单就整块重绘检视器。
        if (model.inspector === 'guidance') renderInspector();
        return;
      }
      const stages = (model.detail && model.detail.stages) || [];
      const cur = sel.value || model.guide.stageId || '';
      sel.innerHTML = String(html`<option value="">下一个阶段开始前（run 级 pending 指导）</option>${stages.map((s) => html`<option value="${s.stage_id}"${s.stage_id === cur ? ' selected' : ''}>${s.node_id}${s.role ? ' · ' + s.role : ''} · ${zh(s.state)}（${shortId(s.stage_id, 12)}）</option>`)}`);
    }

    function renderInspector() {
      const tabsWrap = $('#runInspectTabs');
      const bodyEl = $('#runInspectBody');
      if (!bodyEl) return;
      const d = model.detail;
      const items = (d && d.items) || [];
      const arts = collectArtifacts(d);
      const cmds = (d && d.related_commands) || [];
      if (tabsWrap) {
        setHtml(tabsWrap, tabs({
          items: [
            { id: 'stages', label: '阶段', icon: 'layers', count: items.length },
            { id: 'artifacts', label: '产物', icon: 'inbox', count: arts.length },
            { id: 'commands', label: '命令', icon: 'command', count: cmds.length },
            { id: 'guidance', label: '指导', icon: 'send' },
          ],
          active: model.inspector,
          act: 'inspect-tab',
        }));
      }
      if (!d) {
        setHtml(bodyEl, model.detailError
          ? errorBox(model.detailError, { title: '读取运行详情失败' })
          : loadingBox('正在载入检视器…'));
        return;
      }
      if (model.inspector === 'stages') setHtml(bodyEl, inspectorStages(d));
      else if (model.inspector === 'artifacts') setHtml(bodyEl, inspectorArtifacts(d));
      else if (model.inspector === 'commands') setHtml(bodyEl, inspectorCommands(d));
      else setHtml(bodyEl, inspectorGuidance(d));
    }

    function openGuidanceTab() {
      syncGuideFromDom();
      model.inspector = 'guidance';
      renderInspector();
      const ta = $('#guideText');
      if (ta && ta.focus) ta.focus({ preventScroll: true });
    }

    function applyDetail(detail) {
      if (!detail || !detail.run) return;
      model.detail = detail;
      model.detailError = null;
      const lastSeq = model.events.length ? model.events[model.events.length - 1].seq : -1;
      let needSort = false;
      for (const ev of detail.events || []) {
        if (mergeEvent(ev) && ev.seq < lastSeq) needSort = true;
      }
      if (needSort) model.events.sort((a, b) => a.seq - b.seq);
      model.stageById = new Map();
      for (const st of detail.stages || []) if (st && st.stage_id) model.stageById.set(st.stage_id, st);
      for (const it of detail.items || []) {
        if (it && it.stage && it.stage.stage_id && !model.stageById.has(it.stage.stage_id)) model.stageById.set(it.stage.stage_id, it.stage);
      }
      const idx = model.runs.findIndex((r) => r.run_id === detail.run.run_id);
      if (idx >= 0) {
        const r = model.runs[idx];
        r.state = detail.run.state;
        r.updated_at = detail.run.updated_at || r.updated_at;
      }
      if (!model.wfName) {
        const li = model.runs.find((r) => r.run_id === detail.run.run_id);
        model.wfName = (li && li.workflow_name) || detail.run.workflow_id || detail.run.run_id;
        model.projectName = (li && li.project_name) || '';
      }
      renderHeader();
      rebuildStreamOptions();
      updateSide();
      if (model.inspector === 'guidance') {
        const tabsWrap = $('#runInspectTabs');
        if (tabsWrap) renderInspectorTabsOnly();
        updateGuideOptions();
      } else {
        renderInspector();
      }
      // 用户上滚暂停跟随时，刷新数据不打断阅读位置
      renderStreamAll({ keepScroll: !model.stream.follow });
      if (model.stream.follow) {
        model.stream.unread = 0;
        scrollToBottomNow();
      }
      updateFollowButton();
    }

    function renderInspectorTabsOnly() {
      const tabsWrap = $('#runInspectTabs');
      if (!tabsWrap) return;
      const d = model.detail;
      setHtml(tabsWrap, tabs({
        items: [
          { id: 'stages', label: '阶段', icon: 'layers', count: ((d && d.items) || []).length },
          { id: 'artifacts', label: '产物', icon: 'inbox', count: collectArtifacts(d).length },
          { id: 'commands', label: '命令', icon: 'command', count: ((d && d.related_commands) || []).length },
          { id: 'guidance', label: '指导', icon: 'send' },
        ],
        active: 'guidance',
        act: 'inspect-tab',
      }));
    }

    function renderDetailError(err) {
      model.detailError = err;
      const headEl = $('#runHead');
      if (headEl) {
        setHtml(headEl, html`<header class="run-head">
          <div class="run-head-main">
            <div class="run-head-title"><h2 class="run-wf-name truncate">${model.runId}</h2>${badge('加载失败', 'bad')}</div>
            <div class="run-head-meta"><span class="mono">${icon('hash', 12)}${model.runId}</span></div>
          </div>
          <div class="run-head-actions"><button type="button" class="btn btn-sm" data-act="retry">${icon('refresh', 13)}重试</button></div>
        </header>`);
      }
      const streamEl = $('#runStream');
      if (streamEl) {
        setHtml(streamEl, html`<div class="run-stream-state">${errorBox(err, { title: '读取运行详情失败', retry: true })}<div class="hint center mt-2">若运行刚创建，投影可能还没落库，稍后点「重试」即可。</div></div>`);
      }
      renderInspector();
    }

    // ---------- 数据刷新 ----------
    let detailTimer = null;
    let detailInflight = false;
    let detailAgain = false;
    let listTimer = null;

    async function refreshDetail() {
      if (!model.runId) return;
      if (detailInflight) {
        detailAgain = true;
        return;
      }
      detailInflight = true;
      try {
        const detail = await get('/api/runs/' + encodeURIComponent(model.runId), { signal });
        if (signal.aborted) return;
        applyDetail(detail);
      } catch (err) {
        if (signal.aborted || (err && err.aborted)) return;
        if (!model.detail) renderDetailError(err);
      } finally {
        detailInflight = false;
        if (detailAgain) {
          detailAgain = false;
          scheduleDetailRefresh(150);
        }
      }
    }

    function scheduleDetailRefresh(delay) {
      if (detailTimer) return;
      detailTimer = setTimeout(() => {
        detailTimer = null;
        if (!signal.aborted) refreshDetail();
      }, delay === undefined ? DETAIL_DEBOUNCE : delay);
    }

    function scheduleListRefresh(delay) {
      if (listTimer) return;
      listTimer = setTimeout(async () => {
        listTimer = null;
        if (signal.aborted) return;
        try {
          const data = await get('/api/runs' + qs({ limit: 200 }), { signal });
          if (signal.aborted) return;
          model.runs = data.runs || [];
          updateSide();
        } catch (_) {
          /* 列表刷新失败不打扰阅读 */
        }
      }, delay === undefined ? LIST_REFRESH_DELAY : delay);
    }

    async function sendGuidance() {
      if (!model.detail || !model.detail.run) return;
      syncGuideFromDom();
      const g = model.guide;
      const text = String(g.text || '').trim();
      const stageId = g.stageId || '';
      const reason = String(g.reason || '').trim() || '人类向工作流发送指导';
      if (!text) {
        toast('请先填写指导文本', 'bad');
        const ta = $('#guideText');
        if (ta && ta.focus) ta.focus();
        return;
      }
      const btn = $('[data-act="send-guidance"]');
      if (btn) {
        btn.disabled = true;
        btn.setAttribute('aria-busy', 'true');
      }
      try {
        const body = { text, reason };
        if (stageId) body.stage_id = stageId;
        const res = await post('/api/runs/' + encodeURIComponent(model.runId) + '/guidance', body, { signal });
        if (signal.aborted) return;
        const proposal = (res && res.proposal) || {};
        const approval = (res && res.approval) || proposal.approval || null;
        const command = (res && res.command) || proposal.command || null;
        g.text = '';
        g.reason = '';
        g.stageId = '';
        g.last = {
          command_id: (command && command.command_id) || '',
          approval_id: (approval && approval.approval_id) || '',
          state: (command && command.state) || '',
        };
        toast((approval && approval.approval_id) ? '指导命令已生成，等待人类批准' : '指导已提交', 'ok');
        renderInspector();
        scheduleDetailRefresh(300);
      } catch (err) {
        if (!(err && err.aborted) && !signal.aborted) toast(err.message || String(err), 'bad', { title: '发送指导失败' });
      } finally {
        if (btn && document.contains(btn)) {
          btn.disabled = false;
          btn.removeAttribute('aria-busy');
        }
      }
    }

    async function cancelCurrentRun() {
      const run = model.detail && model.detail.run;
      if (!run) return;
      if (!CANCELLABLE_RUN_STATES.has(run.state)) {
        toast(ACTIVE_RUN_STATES.has(run.state) ? '运行正在取消中' : '运行已结束，无需取消', 'warn');
        return;
      }
      const yes = await confirmDialog({
        title: '取消这次运行？',
        message: '取消运行是 L2 命令：会先生成 run.cancel 请求，需要人类在审批收件箱批准后才会执行。',
        detail: 'run_id: ' + run.run_id,
        confirmLabel: '生成取消请求',
        danger: true,
      });
      if (!yes || signal.aborted) return;
      try {
        const res = await post('/api/runs/' + encodeURIComponent(run.run_id) + '/cancel', { reason: '从 Workbench 请求取消运行' }, { signal });
        if (signal.aborted) return;
        showProposalResult(res, '取消运行请求');
        scheduleDetailRefresh(300);
      } catch (err) {
        if (!(err && err.aborted) && !signal.aborted) toast(err.message || String(err), 'bad', { title: '取消运行失败' });
      }
    }

    // ---------- 实时事件 ----------
    function handleLive(batch) {
      if (!Array.isArray(batch) || !batch.length || signal.aborted) return;
      for (const ev of batch) {
        if (!ev || !ev.type) continue;
        if (!model.runId) continue;
        const isCurrent = ev.run_id === model.runId;
        if (isCurrent) {
          const detailReady = !!(model.detail && model.detail.run);
          if (ev.type === 'run.state.changed' && ev.payload && ev.payload.to) {
            if (detailReady) {
              model.detail.run.state = ev.payload.to;
              model.detail.run.updated_at = ev.ts || model.detail.run.updated_at;
            }
            const lr = model.runs.find((r) => r.run_id === model.runId);
            if (lr) {
              lr.state = ev.payload.to;
              lr.updated_at = ev.ts || lr.updated_at;
            }
            if (detailReady) renderHeader();
          }
          // 详情未就绪时也先安全合入事件，避免初始加载窗口内的事件被静默丢弃。
          const fresh = mergeEvent(ev);
          if (fresh && detailReady) appendEventLive(ev);
          // 详情未就绪时任何事件都触发一次详情刷新，由 applyDetail 统一回放已合入的事件。
          if (!detailReady || DETAIL_EVENT_RE.test(ev.type) || ev.type === 'run.state.changed') scheduleDetailRefresh();
        }
        if (LIST_EVENT_RE.test(ev.type) || ev.run_id !== model.runId) {
          if (ev.run_id === model.runId || ev.type === 'run.state.changed') scheduleListRefresh();
        }
      }
    }

    // ---------- 骨架 ----------
    function pageSkeleton() {
      return html`<div class="run-page">
        <div id="runHead" class="run-head-slot"></div>
        <aside class="run-side" id="runSide" aria-label="运行列表">
          <div class="run-side-head">
            <div class="run-side-title">${icon('play', 14)}<span>运行列表</span><span class="run-side-count mono">${model.runs.length}</span></div>
            <div class="run-filter-row" role="group" aria-label="按状态筛选">
              ${RUN_FILTERS.map((f) => html`<button type="button" class="chip run-chip" data-act="filter" data-filter="${f.id}" aria-pressed="false">${f.label}<span class="run-chip-n">0</span></button>`)}
            </div>
            <div class="run-search">${icon('search', 13)}<input class="input input-sm" id="runSearch" type="search" placeholder="搜索运行、工作流、项目… ( / )" spellcheck="false" autocomplete="off" aria-label="搜索运行"></div>
          </div>
          <div class="run-side-list" id="runSideList"></div>
          <div class="run-side-foot">
            <button type="button" class="btn btn-primary btn-sm btn-block" data-act="new-run" title="跳到工作流页并发起一次新运行">${icon('plus', 13)}<span>发起新运行</span><kbd>n</kbd></button>
          </div>
        </aside>
        <section class="run-mid" aria-label="实时事件流">
          <div class="run-stream-bar">
            <div class="run-stream-title">${icon('activity', 14)}<span>实时事件流</span><span class="run-stream-count" id="runStreamCount"></span></div>
            <div class="run-stream-filters">
              <div class="run-search run-stream-search">${icon('search', 13)}<input class="input input-sm" id="evSearch" type="search" placeholder="搜索事件类型、摘要、工具名…" spellcheck="false" autocomplete="off" aria-label="搜索事件"></div>
              <select class="select select-sm" id="evCat" aria-label="按事件类别筛选">${EVENT_CATS.map((c) => html`<option value="${c.id}">${c.label}</option>`)}</select>
              <select class="select select-sm" id="evStage" aria-label="按阶段筛选"><option value="">全部阶段</option></select>
              <select class="select select-sm" id="evAgent" aria-label="按 Agent 筛选"><option value="">全部 Agent</option></select>
              <button type="button" class="btn btn-xs btn-ghost" data-act="clear-stream-filters" title="清除事件筛选">${icon('filter', 12)}清除</button>
            </div>
          </div>
          <div class="run-stream-wrap">
            <div class="run-stream" id="runStream" tabindex="0" aria-label="事件流"></div>
            <button type="button" class="btn btn-sm btn-primary run-follow-btn" id="runFollowBtn" data-act="follow" hidden>${icon('arrow-down', 13)}<span>回到最新</span></button>
          </div>
        </section>
        <aside class="run-inspect" aria-label="检视器">
          <div class="run-inspect-tabs" id="runInspectTabs"></div>
          <div class="run-inspect-body" id="runInspectBody"></div>
        </aside>
      </div>`;
    }

    function renderNoRuns() {
      setHtml(container, html`<div class="run-page-empty">
        <div class="run-empty-card">${emptyState({
          ico: 'play',
          title: '还没有运行记录',
          sub: '到工作流页选择工作流发起第一次运行。内置 demo 演练不需要账号与额度，可以离线跑通「运行 → 阶段 → Attempt → 产物 → 命令」全链路；运行开始后，这里会实时出现事件流。',
          actions: html`<button type="button" class="btn btn-primary" data-act="new-run">${icon('plus', 14)}发起新运行</button><button type="button" class="btn" data-act="go-workflows">${icon('workflow', 14)}打开工作流</button>`,
        })}</div>
      </div>`);
    }

    // ---------- 事件与键盘 ----------
    cleanup(acts(container, {
      'open-run': (el, ev, ds) => {
        if (!ds.runId) return;
        model.list.cursorId = ds.runId;
        if (ds.runId === model.runId) return;
        navigate('/runs/' + encodeURIComponent(ds.runId));
      },
      filter: (el, ev, ds) => {
        model.list.filter = ds.filter || 'all';
        updateSide();
      },
      'clear-list-filters': () => {
        model.list.filter = 'all';
        model.list.q = '';
        const qEl = $('#runSearch');
        if (qEl) qEl.value = '';
        updateSide();
      },
      'new-run': () => startNewRun(),
      'go-workflows': () => navigate('/workflows'),
      'refresh-run': () => {
        if (model.runId) refreshDetail();
      },
      guidance: () => openGuidanceTab(),
      'cancel-run': () => cancelCurrentRun(),
      'inspect-tab': (el, ev, ds) => {
        if (!ds.id) return;
        syncGuideFromDom();
        model.inspector = ds.id;
        renderInspector();
        if (ds.id === 'guidance') {
          const ta = $('#guideText');
          if (ta && ta.focus) ta.focus({ preventScroll: true });
        }
      },
      'open-artifact': (el, ev, ds) => {
        if (ds.artifactId) openArtifactDrawer(ds.artifactId, { name: ds.artifactName || '', bytes: Number(ds.artifactBytes || 0) });
      },
      'filter-stage': (el, ev, ds) => {
        if (ds.stage) setStreamFilter({ stage: ds.stage });
      },
      'clear-stream-filters': () => {
        model.stream.q = '';
        model.stream.cat = 'all';
        model.stream.stage = '';
        model.stream.agent = '';
        model.qTokens = [];
        setStreamFilter({});
      },
      'stream-more': () => loadEarlier(),
      follow: () => toggleFollow(true),
      'send-guidance': () => sendGuidance(),
      'go-approvals': () => navigate('/approvals'),
      'toggle-ev': (el) => toggleEventRow(el, (seq) => model.evBySeq.get(seq)),
      retry: () => ctx.refresh(),
    }));

    cleanup(listen(container, 'keydown', '.rev[data-act="toggle-ev"]', (el, ev) => {
      if (ev.key === 'Enter' || ev.key === ' ') {
        ev.preventDefault();
        toggleEventRow(el, (seq) => model.evBySeq.get(seq));
      }
    }));

    cleanup(listen(container, 'input', 'input, textarea', (el) => {
      if (el.id === 'runSearch') {
        model.list.q = el.value;
        updateSide();
      } else if (el.id === 'evSearch') {
        setStreamFilter({ q: el.value });
      } else if (el.id === 'guideText') {
        model.guide.text = el.value;
      } else if (el.id === 'guideReason') {
        model.guide.reason = el.value;
      }
    }));

    cleanup(listen(container, 'change', 'select', (el) => {
      if (el.id === 'evCat') setStreamFilter({ cat: el.value });
      else if (el.id === 'evStage') setStreamFilter({ stage: el.value });
      else if (el.id === 'evAgent') setStreamFilter({ agent: el.value });
      else if (el.id === 'guideStage') model.guide.stageId = el.value;
    }));

    cleanup(bindCopy(container));

    cleanup(onBus('live:batch', handleLive));
    cleanup(onBus('keys:escape', () => {
      if (ctx.params && ctx.params.id) navigate('/runs');
    }));

    cleanup(bindKey('j', () => moveCursor(1), { scope: 'runs', description: '选择下一个运行', group: '运行控制台' }));
    cleanup(bindKey('ArrowDown', () => moveCursor(1), { scope: 'runs', description: '选择下一个运行（方向键）', group: '运行控制台' }));
    cleanup(bindKey('k', () => moveCursor(-1), { scope: 'runs', description: '选择上一个运行', group: '运行控制台' }));
    cleanup(bindKey('ArrowUp', () => moveCursor(-1), { scope: 'runs', description: '选择上一个运行（方向键）', group: '运行控制台' }));
    cleanup(bindKey('Enter', () => {
      const id = model.list.cursorId;
      if (id && id !== model.runId) navigate('/runs/' + encodeURIComponent(id));
    }, { scope: 'runs', description: '打开选中的运行', group: '运行控制台' }));
    cleanup(bindKey('n', () => startNewRun(), { scope: 'runs', description: '发起新运行（跳到工作流页）', group: '运行控制台' }));
    cleanup(bindKey('f', () => toggleFollow(), { scope: 'runs', description: '暂停 / 恢复跟随最新事件', group: '运行控制台' }));
    cleanup(bindKey('/', () => {
      const qEl = $('#runSearch');
      if (qEl && qEl.focus) {
        qEl.focus();
        if (qEl.select) qEl.select();
      }
    }, { scope: 'runs', description: '搜索运行', group: '运行控制台' }));

    cleanup(registerCommands(() => {
      const cmds = [
        {
          id: 'runs:refresh',
          title: '刷新运行控制台',
          hint: model.runId ? '重新拉取运行详情与事件' : '重新读取运行列表',
          group: '运行',
          icon: 'refresh',
          keywords: ['runs', 'refresh', '刷新'],
          priority: 2,
          run: () => ctx.refresh(),
        },
        {
          id: 'runs:new',
          title: '发起新运行',
          hint: '跳到工作流页并打开运行面板',
          group: '运行',
          icon: 'plus',
          keys: 'n',
          keywords: ['run', 'new', '新运行'],
          priority: 4,
          run: () => startNewRun(),
        },
      ];
      for (const r of model.runs.slice(0, 40)) {
        cmds.push({
          id: 'runs:open:' + r.run_id,
          title: '打开运行：' + (r.workflow_name || r.workflow_id || r.run_id),
          hint: r.run_id + ' · ' + zh(r.state),
          group: '运行',
          icon: 'play',
          keywords: ['run', r.run_id, r.workflow_id || '', r.project_name || ''],
          run: () => navigate('/runs/' + encodeURIComponent(r.run_id)),
        });
      }
      if (model.detail && model.detail.run) {
        cmds.push({
          id: 'runs:follow',
          title: model.stream.follow ? '暂停跟随最新事件' : '恢复跟随最新事件',
          group: '运行',
          icon: 'arrow-down',
          keys: 'f',
          keywords: ['follow', '跟随', '回到最新'],
          run: () => toggleFollow(),
        });
        cmds.push({
          id: 'runs:guidance',
          title: '向当前运行发送人类指导',
          hint: 'queue 档：下一个阶段渲染提示词时注入',
          group: '运行',
          icon: 'send',
          keywords: ['guidance', '指导'],
          run: () => openGuidanceTab(),
        });
        if (CANCELLABLE_RUN_STATES.has(model.detail.run.state)) {
          cmds.push({
            id: 'runs:cancel',
            title: '取消当前运行（L2 审批）',
            group: '运行',
            icon: 'stop',
            keywords: ['cancel', '取消'],
            run: () => cancelCurrentRun(),
          });
        }
      }
      cmds.push({
        id: 'runs:approvals',
        title: '打开审批收件箱',
        group: '审批',
        icon: 'shield-check',
        keywords: ['approval', '审批'],
        run: () => navigate('/approvals'),
      });
      return cmds;
    }));

    const elapsedTimer = setInterval(() => {
      if (signal.aborted) return;
      for (const el of container.querySelectorAll('[data-run-elapsed]')) {
        const created = el.dataset.runElapsed;
        if (!created) continue;
        const ended = el.dataset.runEnded;
        const target = el.querySelector('.run-elapsed-text');
        if (target) target.textContent = elapsedText({ created_at: created, updated_at: ended || created }, !ended);
      }
    }, 1000);
    cleanup(() => clearInterval(elapsedTimer));

    const agoTimer = setInterval(() => {
      if (signal.aborted) return;
      for (const el of container.querySelectorAll('[data-ago]')) el.textContent = fmtRelative(el.dataset.ago);
    }, 20000);
    cleanup(() => clearInterval(agoTimer));

    cleanup(() => {
      if (detailTimer) clearTimeout(detailTimer);
      if (listTimer) clearTimeout(listTimer);
    });

    // ---------- 首次加载 ----------
    setHtml(container, html`<div class="run-page"><div class="run-page-loading">${loadingBox('正在载入运行…')}</div></div>`);

    let runs = [];
    try {
      const data = await get('/api/runs' + qs({ limit: 200 }), { signal });
      runs = data.runs || [];
    } catch (err) {
      if (signal.aborted || (err && err.aborted)) return;
      setHtml(container, html`<div class="run-page-empty"><div class="run-empty-card">${errorBox(err, { retry: true, title: '读取运行列表失败' })}</div></div>`);
      return;
    }
    if (signal.aborted) return;
    model.runs = runs;

    if (!runs.length && !model.runId) {
      renderNoRuns();
      return;
    }
    if (!model.runId) {
      const first = runs[0].run_id;
      navigate('/runs/' + encodeURIComponent(first), { replace: true });
      return;
    }

    const listItem = runs.find((r) => r.run_id === model.runId);
    model.wfName = (listItem && (listItem.workflow_name || listItem.workflow_id)) || '';
    model.projectName = (listItem && listItem.project_name) || '';
    model.list.cursorId = model.runId;

    setHtml(container, pageSkeleton());
    renderHeader();
    updateSide();
    renderInspector();
    renderStreamAll();

    const streamEl = $('#runStream');
    if (streamEl) cleanup(on(streamEl, 'scroll', onStreamScroll));

    try {
      const detail = await get('/api/runs/' + encodeURIComponent(model.runId), { signal });
      if (signal.aborted) return;
      applyDetail(detail);
    } catch (err) {
      if (signal.aborted || (err && err.aborted)) return;
      renderDetailError(err);
    }
  },
};
