// 工作台助手侧栏：只读查询、只提议不批准；对话历史存 localStorage。
import { html, acts, listen } from '../core/dom.js';
import { icon } from '../core/icons.js';
import { get, post } from '../core/api.js';
import { state, setState } from '../core/state.js';
import { registerCommands } from '../core/palette.js';
import { navigate } from '../core/router.js';
import { fmtClock, fmtTime, fmtRelative, shortId, stateLabel, tone, badge } from '../core/format.js';
import { emptyState, callout, kv, copyable, bindCopy } from '../core/parts.js';
import { openModal, toast } from '../core/ui.js';

const STORAGE_KEY = 'modelcafe.assistant.history';
const MAX_HISTORY = 50;

const QUICK_QUESTIONS = ['待审批有哪些？', '最近运行状态', 'Agent 值班情况', '失败的运行', '工作流健康'];

const QUERY_METHODS = [
  ['list_pending_approvals', '待审批列表', '{}'],
  ['list_runs', '运行列表', '{"filter":{"limit":20}}'],
  ['list_agents', 'Agent 列表', '{"filter":{"limit":20}}'],
  ['get_run', '运行详情', '{"run_id":""}'],
  ['get_agent', 'Agent 详情', '{"agent_id":""}'],
  ['get_command', '命令详情（含 history）', '{"command_id":""}'],
  ['get_stage', '阶段详情', '{"stage_id":""}'],
  ['get_agent_events', 'Agent 事件', '{"agent_id":"","limit":20}'],
  ['doctor_flow', '工作流健康体检', '{"flow_ref":""}'],
  ['explain_error', '失败解释', '{"event_or_attempt_id":""}'],
];

const METHOD_HINTS = {
  list_pending_approvals: '不带参数，返回待人工审批的命令（不含 params 值）。',
  list_runs: 'arguments.filter 支持 limit（1–500），可加 state 过滤。',
  list_agents: 'arguments.filter 支持 limit（1–500），可加 run_id / stage_id / harness。',
  get_run: 'arguments.run_id 必填：返回运行投影、阶段、产物与最近事件。',
  get_agent: 'arguments.agent_id 必填：返回 Agent 当前状态与最近事件。',
  get_command: 'arguments.command_id 必填：返回命令记录与状态历史。',
  get_stage: 'arguments.stage_id 必填。',
  get_agent_events: 'arguments.agent_id 必填，可带 after / limit / types。',
  doctor_flow: 'arguments.flow_ref 是本机工作流包目录路径，只体检不落事件。',
  explain_error: 'arguments.event_or_attempt_id 填事件 id 或 attempt id。',
};

function newId() {
  return 'm_' + Date.now().toString(36) + '_' + Math.random().toString(36).slice(2, 7);
}

function normalizeCard(c) {
  if (!c || typeof c !== 'object') return null;
  if (typeof c.title !== 'string' || typeof c.target !== 'string' || !c.target) return null;
  return {
    kind: typeof c.kind === 'string' ? c.kind : '',
    ico: typeof c.ico === 'string' ? c.ico : 'arrow-right',
    title: c.title,
    sub: typeof c.sub === 'string' ? c.sub : '',
    target: c.target,
    badge: c.badge && typeof c.badge === 'object' && typeof c.badge.text === 'string' ? { text: c.badge.text, cls: typeof c.badge.cls === 'string' ? c.badge.cls : '' } : null,
  };
}

function loadHistory() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const arr = JSON.parse(raw);
    if (!Array.isArray(arr)) return [];
    return arr
      .filter((m) => m && typeof m === 'object' && typeof m.text === 'string' && (m.role === 'user' || m.role === 'assistant'))
      .slice(-MAX_HISTORY)
      .map((m) => ({
        id: typeof m.id === 'string' ? m.id : newId(),
        role: m.role,
        text: m.text,
        cards: Array.isArray(m.cards) ? m.cards.map(normalizeCard).filter(Boolean).slice(0, 10) : [],
        trust: typeof m.trust === 'string' ? m.trust : '',
        ts: typeof m.ts === 'number' ? m.ts : Date.now(),
        error: !!m.error,
        retryQuestion: typeof m.retryQuestion === 'string' ? m.retryQuestion : '',
      }));
  } catch (_) {
    return [];
  }
}

function collectCards(data) {
  if (!data || typeof data !== 'object') return [];
  const cards = [];
  const seen = new Set();
  const add = (card) => {
    const c = normalizeCard(card);
    if (!c) return;
    const key = c.kind + '|' + c.target + '|' + c.title;
    if (seen.has(key)) return;
    seen.add(key);
    cards.push(c);
  };
  const fromApproval = (item) => {
    if (!item || typeof item !== 'object') return;
    const cmd = item.command && typeof item.command === 'object' ? item.command : {};
    const cid = item.command_id || cmd.command_id || item.approval_id || '';
    if (!cid) return;
    const target = item.target || cmd.target || {};
    const exp = item.expires_at || item.expiresAt || '';
    add({
      kind: '审批',
      ico: 'shield-check',
      title: (item.type || cmd.type || 'L2 命令') + ' · ' + shortId(cid, 16),
      sub: '目标 ' + (target.kind || '—') + ' / ' + (target.id || '—') + (exp ? ' · 到期 ' + fmtTime(exp, false) : ''),
      target: '/approvals?focus=' + encodeURIComponent(cid),
      badge: { text: item.risk || cmd.risk || 'L2', cls: 'warn' },
    });
  };
  const fromRun = (run, kind) => {
    if (!run || typeof run !== 'object' || !run.run_id) return;
    add({
      kind: kind || '运行',
      ico: 'play',
      title: run.workflow_name || run.workflow_id || run.run_id,
      sub: shortId(run.run_id, 22) + (run.reason ? ' · ' + String(run.reason).slice(0, 60) : '') + (run.updated_at ? ' · ' + fmtRelative(run.updated_at) : ''),
      target: '/runs/' + encodeURIComponent(run.run_id),
      badge: run.state ? { text: stateLabel(run.state), cls: tone(run.state) } : null,
    });
  };
  const fromAgent = (agent) => {
    if (!agent || typeof agent !== 'object') return;
    const id = agent.agent_id || agent.attempt_id || '';
    if (!id) return;
    const spec = [agent.harness, agent.provider, agent.model].filter(Boolean).join(' · ');
    add({
      kind: 'Agent',
      ico: 'bot',
      title: agent.agent_id || agent.attempt_id || 'Agent',
      sub: spec + (agent.stage_id ? ' · ' + shortId(agent.stage_id, 14) : ''),
      target: '/agents?focus=' + encodeURIComponent(id),
      badge: agent.state ? { text: stateLabel(agent.state), cls: tone(agent.state) } : null,
    });
  };
  const fromWorkflow = (wf) => {
    if (!wf || typeof wf !== 'object' || !wf.id) return;
    const ok = !!((wf.validation || {}).ok);
    add({
      kind: '工作流',
      ico: 'workflow',
      title: wf.name || wf.id,
      sub: wf.id + ' · ' + (wf.node_count || 0) + ' 节点 · 校验' + (ok ? '通过' : '有错'),
      target: '/workflows/' + encodeURIComponent(wf.id),
      badge: { text: ok ? '校验通过' : '有错', cls: ok ? 'ok' : 'bad' },
    });
  };
  if (Array.isArray(data.approvals)) data.approvals.forEach(fromApproval);
  if (Array.isArray(data.bad_runs)) data.bad_runs.forEach((r) => fromRun(r, '失败运行'));
  if (Array.isArray(data.runs)) data.runs.forEach((r) => fromRun(r));
  if (Array.isArray(data.agents)) data.agents.forEach(fromAgent);
  if (Array.isArray(data.workflows)) data.workflows.forEach(fromWorkflow);
  if (data.command && typeof data.command === 'object') fromApproval(data.command);
  if (data.approval && typeof data.approval === 'object') fromApproval(data.approval);
  if (data.run && typeof data.run === 'object') fromRun(data.run);
  if (data.agent && typeof data.agent === 'object') fromAgent(data.agent);
  if (data.stage && typeof data.stage === 'object' && data.stage.run_id) {
    fromRun({ run_id: data.stage.run_id, state: data.stage.state, reason: '阶段 ' + (data.stage.node_id || data.stage.stage_id || '') }, '阶段');
  }
  return cards.slice(0, 10);
}

function describeQueryResult(method, res) {
  const bits = [];
  if (res && typeof res === 'object') {
    if (typeof res.count === 'number') bits.push('返回 ' + res.count + ' 条');
    if (Array.isArray(res.runs)) bits.push('runs ' + res.runs.length);
    if (Array.isArray(res.agents)) bits.push('agents ' + res.agents.length);
    if (Array.isArray(res.approvals)) bits.push('approvals ' + res.approvals.length);
    if (res.command && typeof res.command === 'object') bits.push('命令 ' + (res.command.type || '') + ' · ' + stateLabel(res.command.state));
    if (res.run && typeof res.run === 'object' && res.run.run_id) bits.push('运行 ' + res.run.run_id + ' · ' + stateLabel(res.run.state));
    if (res.agent && typeof res.agent === 'object') bits.push('Agent ' + (res.agent.agent_id || res.agent.attempt_id || '') + ' · ' + stateLabel(res.agent.state));
    if (res.stage && typeof res.stage === 'object') bits.push('阶段 ' + (res.stage.node_id || res.stage.stage_id || '') + ' · ' + stateLabel(res.stage.state));
    if (res.flow_ref) bits.push('工作流体检：' + (res.ok ? '通过' : '未通过'));
    if (Array.isArray(res.events)) bits.push('events ' + res.events.length);
  }
  return '已执行只读查询 ' + method + (bits.length ? '：' + bits.join('；') : '。') + ' 数据来自事件/状态投影，只读不会修改任何内容。';
}

function renderAnswer(text) {
  const lines = String(text || '').split(/\r?\n/);
  const out = [];
  for (const line of lines) {
    const t = line.trim();
    if (!t) {
      out.push(html`<div class="asst-gap"></div>`);
      continue;
    }
    if (/^[-*•]\s+/.test(t)) {
      out.push(html`<div class="asst-line asst-bullet">${icon('circle-dot', 11)}<span>${t.replace(/^[-*•]\s+/, '')}</span></div>`);
    } else {
      out.push(html`<div class="asst-line">${t}</div>`);
    }
  }
  return out;
}

function renderCards(cards) {
  if (!cards || !cards.length) return '';
  return html`
    <div class="asst-cards">
      ${cards.map((c) => html`
        <a class="asst-card" href="#${c.target}" title="点击打开：${c.title}">
          <span class="asst-card-ico">${icon(c.ico || 'arrow-right', 14)}</span>
          <span class="asst-card-main">
            <span class="asst-card-top">
              <span class="asst-card-kind">${c.kind || ''}</span>
              ${c.badge ? badge(c.badge.text, c.badge.cls || '') : ''}
            </span>
            <span class="asst-card-title truncate">${c.title}</span>
            <span class="asst-card-sub truncate">${c.sub || ''}</span>
          </span>
          <span class="asst-card-go">${icon('chevron-right', 14)}</span>
        </a>`)}
    </div>`;
}

function renderMessage(m) {
  if (m.role === 'user') {
    return html`
      <div class="asst-msg user" data-msg-id="${m.id}">
        <div class="asst-bubble user">${renderAnswer(m.text)}</div>
        <div class="asst-meta"><span class="faint">${fmtClock(m.ts)}</span></div>
      </div>`;
  }
  return html`
    <div class="asst-msg bot${m.error ? ' is-error' : ''}" data-msg-id="${m.id}">
      <div class="asst-avatar">${icon(m.error ? 'alert' : 'bot', 14)}</div>
      <div class="asst-msg-main">
        <div class="asst-bubble bot${m.error ? ' error' : ''}">${renderAnswer(m.text)}</div>
        ${m.error && m.retryQuestion ? html`<div class="asst-retry"><button type="button" class="btn btn-xs" data-act="retry-ask" data-id="${m.id}">${icon('refresh', 12)}重试</button></div>` : ''}
        ${renderCards(m.cards)}
        <div class="asst-meta">
          ${m.error ? badge('查询失败', 'bad') : html`<span class="badge" title="数据来源：${m.trust || 'data'}">trust: ${m.trust || 'data'}</span>`}
          <span class="faint">${fmtClock(m.ts)}</span>
        </div>
      </div>
    </div>`;
}

function typingBubble() {
  return html`
    <div class="asst-msg bot typing" aria-label="助手正在查询">
      <div class="asst-avatar">${icon('bot', 14)}</div>
      <div class="asst-bubble bot">
        <span class="asst-typing"><i></i><i></i><i></i></span>
        <span class="muted">正在查询…</span>
      </div>
    </div>`;
}

function emptyAssistant() {
  return emptyState({
    ico: 'sparkles',
    title: '有什么可以帮你查？',
    sub: '只读查询平台状态：待审批、运行、Agent 值班、失败原因、工作流健康。只提议不批准——任何写操作都要由人类在审批收件箱确认。',
    small: true,
    actions: html`
      <button type="button" class="btn btn-sm btn-soft" data-act="propose">${icon('plus', 13)}提议 L2 命令</button>
      <button type="button" class="btn btn-sm" data-act="tool-query">${icon('search', 13)}只读查询工具</button>`,
  });
}

export function mountAssistant(el) {
  if (!el) return { open() {}, close() {}, toggle() {}, focus() {} };
  if (el.dataset && el.dataset.asstMounted === '1' && el.__asstApi) return el.__asstApi;

  let history = loadHistory();
  let sending = false;
  let requestToken = 0; // 会话/请求代际：清空或新请求后，旧响应落地前 token 不匹配即丢弃

  el.innerHTML = String(html`
    <div class="asst-root">
      <header class="asst-head">
        <div class="asst-head-main">
          <div class="asst-title">${icon('sparkles', 16)}<span>工作台助手</span><span class="badge brand">只读 · 只提议</span></div>
          <div class="asst-sub">只读查询、只提议不批准；L2 命令必须由人类在审批收件箱确认。</div>
        </div>
        <div class="asst-head-actions">
          <button type="button" class="icon-btn" data-act="tool-query" title="只读查询工具（/api/assistant/query）" aria-label="只读查询工具">${icon('search', 15)}</button>
          <button type="button" class="icon-btn" data-act="propose" title="提议 L2 命令（/api/assistant/propose）" aria-label="提议 L2 命令">${icon('plus', 15)}</button>
          <button type="button" class="icon-btn" data-act="clear" title="清空对话记录" aria-label="清空对话记录">${icon('trash', 15)}</button>
        </div>
      </header>
      <div class="asst-msgs" id="asstMsgs" role="log" aria-live="polite"></div>
      <div class="asst-quick">
        <span class="asst-quick-label">快捷提问</span>
        <div class="chip-row">
          ${QUICK_QUESTIONS.map((q) => html`<button type="button" class="chip asst-chip" data-act="quick" data-q="${q}">${q}</button>`)}
        </div>
      </div>
      <footer class="asst-compose">
        <div class="asst-input-wrap">
          <textarea id="asstInput" class="textarea asst-input" rows="2" placeholder="问点什么…（Enter 发送，Shift+Enter 换行）" aria-label="向助手提问"></textarea>
          <button type="button" class="btn btn-dark btn-sm asst-send" data-act="send" title="发送（Enter）">${icon('send', 14)}<span>发送</span></button>
        </div>
        <div class="asst-foot-hint">${icon('lock', 12)} 助手只能读取和提议，不能批准、不能执行 L2；提议的命令会进入审批收件箱。</div>
      </footer>
    </div>`);

  const msgsEl = () => el.querySelector('#asstMsgs');

  function persist() {
    if (history.length > MAX_HISTORY) history = history.slice(-MAX_HISTORY);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
    } catch (_) {
      /* 隐私模式或配额满时忽略持久化失败 */
    }
  }

  function updateSendState() {
    const btn = el.querySelector('[data-act="send"]');
    if (!btn) return;
    btn.disabled = sending;
    const label = btn.querySelector('span');
    if (label) label.textContent = sending ? '查询中' : '发送';
  }

  function renderMessages() {
    const box = msgsEl();
    if (!box) return;
    if (!history.length && !sending) {
      box.innerHTML = String(emptyAssistant());
      return;
    }
    box.innerHTML = String(html`
      ${history.map(renderMessage)}
      ${sending ? typingBubble() : ''}`);
    box.scrollTop = box.scrollHeight;
  }

  function pushAssistant(msg) {
    history.push({
      id: newId(),
      role: 'assistant',
      text: String(msg.text || ''),
      cards: Array.isArray(msg.cards) ? msg.cards.map(normalizeCard).filter(Boolean).slice(0, 10) : [],
      trust: msg.trust || 'data',
      ts: msg.ts || Date.now(),
      error: !!msg.error,
      retryQuestion: msg.retryQuestion || '',
    });
    if (history.length > MAX_HISTORY) history = history.slice(-MAX_HISTORY);
    persist();
  }

  function ask(question, opts = {}) {
    const q = String(question || '').trim();
    if (!q) {
      toast('请输入问题', 'warn');
      return false;
    }
    if (sending) return false;
    if (opts.addUser !== false) {
      history.push({ id: newId(), role: 'user', text: q, cards: [], trust: '', ts: Date.now(), error: false, retryQuestion: '' });
      persist();
    }
    sending = true;
    const token = ++requestToken;
    renderMessages();
    updateSendState();
    post('/api/assistant/ask', { question: q }).then((res) => {
      if (token !== requestToken) return; // 旧会话/旧请求的响应：静默丢弃，不改动当前历史与 sending
      sending = false;
      pushAssistant({
        text: res.answer || '（没有回答）',
        cards: collectCards(res.data),
        trust: res.trust || 'data',
      });
      renderMessages();
      updateSendState();
    }).catch((err) => {
      if (token !== requestToken) return; // 旧会话/旧请求的失败响应同样丢弃
      sending = false;
      pushAssistant({
        text: '查询失败：' + (err?.message || String(err)),
        cards: [],
        trust: 'error',
        error: true,
        retryQuestion: q,
      });
      renderMessages();
      updateSendState();
    });
    return true;
  }

  function clearHistory() {
    requestToken += 1; // 让清空之前发出的请求响应全部失效
    history = [];
    sending = false;
    persist();
    renderMessages();
    updateSendState();
    toast('对话记录已清空', 'ok');
  }

  function retryMessage(id) {
    const idx = history.findIndex((m) => m.id === id);
    const msg = idx >= 0 ? history[idx] : null;
    if (!msg || !msg.retryQuestion) return;
    if (sending) {
      toast('上一条查询还在进行中，请稍后再重试', 'warn');
      return;
    }
    const q = msg.retryQuestion;
    history.splice(idx, 1);
    persist();
    if (!ask(q, { addUser: false })) {
      // ask 未真正开始：回滚失败消息，避免问题文本永久丢失
      history.splice(Math.min(idx, history.length), 0, msg);
      persist();
      renderMessages();
      toast('重试未开始，已恢复失败消息', 'warn');
    }
  }

  function openQueryModal() {
    const options = QUERY_METHODS.map(([id, label]) => html`<option value="${id}">${label}（${id}）</option>`);
    openModal({
      title: '只读查询工具',
      kicker: '助手查询',
      subtitle: '直接调用 /api/assistant/query；只读，不产生任何写入',
      size: 'lg',
      body: html`
        <div class="flex-col gap-3">
          <div class="field">
            <label class="label" for="asstQueryMethod">查询方法</label>
            <select class="select" id="asstQueryMethod">${options}</select>
          </div>
          <div class="field">
            <label class="label" for="asstQueryArgs">arguments（JSON 对象）</label>
            <textarea class="textarea mono" id="asstQueryArgs" rows="6" spellcheck="false"></textarea>
            <div class="hint" id="asstQueryHint">只读工具不会修改任何状态；结果会渲染成可点击卡片。</div>
          </div>
        </div>`,
      actions: [
        { id: 'cancel', label: '取消', kind: 'ghost' },
        {
          id: 'run',
          label: '执行查询',
          kind: 'primary',
          icon: 'search',
          onClick: async (api) => {
            const mEl = api.body.querySelector('#asstQueryMethod');
            const aEl = api.body.querySelector('#asstQueryArgs');
            const method = mEl ? mEl.value : '';
            let args = {};
            const text = (aEl?.value || '').trim();
            if (text) {
              try {
                args = JSON.parse(text);
              } catch (err) {
                toast('arguments 不是合法 JSON：' + err.message, 'bad');
                return false;
              }
              if (!args || typeof args !== 'object' || Array.isArray(args)) {
                toast('arguments 必须是 JSON 对象', 'bad');
                return false;
              }
            }
            try {
              const res = await post('/api/assistant/query', { method, arguments: args });
              pushAssistant({
                text: describeQueryResult(method, res),
                cards: collectCards(res),
                trust: res?.trust || 'data',
              });
              renderMessages();
              return true;
            } catch (err) {
              pushAssistant({
                text: '只读查询 ' + method + ' 失败：' + (err?.message || String(err)),
                cards: [],
                trust: 'error',
                error: true,
              });
              renderMessages();
              toast(err?.message || String(err), 'bad', { title: '查询失败' });
              return true;
            }
          },
        },
      ],
      onMount(api) {
        const sel = api.body.querySelector('#asstQueryMethod');
        const args = api.body.querySelector('#asstQueryArgs');
        const hint = api.body.querySelector('#asstQueryHint');
        const sync = () => {
          const rec = QUERY_METHODS.find((x) => x[0] === sel.value);
          if (rec) args.value = rec[2];
          hint.textContent = (METHOD_HINTS[sel.value] || '') + ' 结果会渲染成可点击卡片。';
        };
        sel.addEventListener('change', sync);
        sync();
      },
    });
  }

  function proposeContext() {
    const boot = state.boot || {};
    const enabled = (boot.assistant?.bindings || []).filter((b) => b && b.enabled);
    const options = enabled.length
      ? enabled.map((b) => ({ id: b.binding_id, allow: Array.isArray(b.allow_commands) ? b.allow_commands : [], label: (b.name ? b.name + ' · ' : '') + b.binding_id }))
      : (boot.bindings || []).map((b) => ({ id: b.id, allow: Array.isArray(b.assistant?.allow_commands) ? b.assistant.allow_commands : [], label: b.id + (b.assistant?.enabled ? '' : '（未启用助手）') }));
    return options.length ? options : [{ id: 'demo', allow: ['run.validate', 'binding.propose_update', 'run.start', 'run.cancel', 'binding.apply_update', 'agent.send_guidance'], label: 'demo' }];
  }

  function proposeTemplate(type, bindingId) {
    const b = state.boot || {};
    const wfs = b.workflows || [];
    const runs = b.runs || [];
    const binds = b.bindings || [];
    const wf = wfs[0] || {};
    const run = runs[0] || {};
    // 按当前所选绑定生成模板；未传 bindingId 时保持旧的 demo 兜底。
    const bind = bindingId
      ? (binds.find((x) => x.id === bindingId) || binds[0] || {})
      : (binds.find((x) => x.id === 'demo') || binds[0] || {});
    const kindByType = { 'run.start': 'workflow', 'run.validate': 'workflow', 'run.cancel': 'run', 'agent.send_guidance': 'run', 'binding.apply_update': 'binding', 'binding.propose_update': 'binding' };
    const kind = kindByType[type] || 'workflow';
    let id = '';
    if (kind === 'workflow') id = wf.id || '';
    else if (kind === 'run') id = run.run_id || '';
    else if (kind === 'binding') id = bind.id || bindingId || '';
    let params = {};
    if (type === 'run.start' || type === 'run.validate') {
      params = {
        flow_pkg: (b.workspace || '') + '/workflows/' + (wf.id || ''),
        project: (b.projects && b.projects[0] && b.projects[0].path) || ((b.workspace || '') + '/projects/default'),
        binding_path: bind.path || ((b.workspace || '') + '/bindings/' + (bind.id || 'demo') + '.toml'),
        profiles_dir: b.profiles_dir || '',
      };
      if (type === 'run.start') {
        params.data_dir = b.data_dir || '';
        params.allow_dirty = false;
        params.allow_unverified = false;
      }
    } else if (type === 'run.cancel') {
      params = { reason: '从助手提议取消' };
    } else if (type === 'agent.send_guidance') {
      params = { run_id: run.run_id || '', text: '请说明希望下一阶段注意的重点。' };
    } else if (type === 'binding.apply_update' || type === 'binding.propose_update') {
      params = { binding_path: bind.path || '', new_text: typeof bind.text === 'string' ? bind.text : '' };
    }
    return { kind, id, params };
  }

  function openApprovalResultModal(info) {
    const api = openModal({
      kicker: '需要人类批准',
      title: 'L2 命令等待人类批准',
      body: html`
        <div class="flex-col gap-3">
          ${callout({ toneName: 'warn', title: '已生成 L2 提议，助手不会替你批准', text: info.explanation || '请到审批收件箱核对目标、风险与 action_hash 后再批准或拒绝。' })}
          ${kv([
            ['command_id', info.commandId ? copyable(info.commandId, shortId(info.commandId, 24)) : '—'],
            ['审批 id', info.approvalId ? copyable(info.approvalId, shortId(info.approvalId, 24)) : '待审批列表中确认'],
            ['类型', info.type || '—'],
            ['风险', (info.risk || 'L2') + ' · 人类逐次批准'],
            ['目标', (info.target?.kind || '—') + ' / ' + (info.target?.id || '—')],
          ])}
          <div class="hint">批准绑定 action_hash 与 expected_revision；目标 revision 变化会拒绝旧计划。</div>
        </div>`,
      actions: [
        { id: 'later', label: '稍后处理', kind: 'ghost' },
        {
          id: 'go',
          label: '去审批',
          kind: 'primary',
          icon: 'shield-check',
          onClick: () => {
            const key = info.commandId || info.approvalId;
            navigate(key ? '/approvals?focus=' + encodeURIComponent(key) : '/approvals');
          },
        },
      ],
    });
    bindCopy(api.el);
  }

  function openProposeModal() {
    const bindings = proposeContext();
    const first = bindings.find((b) => b.allow.length) || bindings[0];
    const allow = first.allow.length ? first.allow : ['run.start', 'run.cancel', 'agent.send_guidance', 'run.validate'];
    const defaultType = allow.find((t) => ['run.start', 'run.cancel', 'binding.apply_update', 'agent.send_guidance'].includes(t)) || allow[0];
    const tpl = proposeTemplate(defaultType, first.id);
    openModal({
      title: '提议 L2 命令',
      kicker: '助手提议',
      subtitle: '助手只能提议，不能批准也不能执行；提议成功后请到审批收件箱由人类确认',
      size: 'lg',
      body: html`
        <div class="flex-col gap-3">
          ${callout({ toneName: 'info', title: '只提议，不批准', text: '这里生成的是 L2 提议：白名单外的类型会被拒绝并留痕，成功会返回 command_id 并进入审批收件箱。' })}
          <div class="form-grid">
            <div class="field">
              <label class="label" for="asstPropBinding">绑定（assistant 配置来源）</label>
              <select class="select" id="asstPropBinding">
                ${bindings.map((b) => html`<option value="${b.id}" ${b.id === first.id ? 'selected' : ''}>${b.label}</option>`)}
              </select>
            </div>
            <div class="field">
              <label class="label" for="asstPropType">命令类型</label>
              <select class="select" id="asstPropType">
                ${allow.map((t) => html`<option value="${t}" ${t === defaultType ? 'selected' : ''}>${t}</option>`)}
              </select>
            </div>
            <div class="field">
              <label class="label" for="asstPropKind">target.kind</label>
              <select class="select" id="asstPropKind">
                ${['workflow', 'run', 'binding', 'stage'].map((k) => html`<option value="${k}" ${k === tpl.kind ? 'selected' : ''}>${k}</option>`)}
              </select>
            </div>
            <div class="field">
              <label class="label" for="asstPropTarget">target.id</label>
              <input class="input mono" id="asstPropTarget" value="${tpl.id}" spellcheck="false" placeholder="工作流 id / run_id / 绑定 id">
            </div>
          </div>
          <div class="field">
            <label class="label" for="asstPropParams">params（JSON 对象）</label>
            <textarea class="textarea mono" id="asstPropParams" rows="8" spellcheck="false"></textarea>
            <div class="hint" id="asstPropHint">切换命令类型会自动填入示例参数，请按实际目标修改；params 里绝对不能放密钥。</div>
          </div>
          <div class="field">
            <label class="label" for="asstPropReason">提议理由（写入命令审计）</label>
            <input class="input" id="asstPropReason" value="助手提议" spellcheck="false">
          </div>
        </div>`,
      actions: [
        { id: 'cancel', label: '取消', kind: 'ghost' },
        {
          id: 'submit',
          label: '发起提议',
          kind: 'primary',
          icon: 'send',
          onClick: async (api) => {
            const bindEl = api.body.querySelector('#asstPropBinding');
            const typeEl = api.body.querySelector('#asstPropType');
            const kindEl = api.body.querySelector('#asstPropKind');
            const idEl = api.body.querySelector('#asstPropTarget');
            const paramsEl = api.body.querySelector('#asstPropParams');
            const reasonEl = api.body.querySelector('#asstPropReason');
            const ctype = typeEl ? typeEl.value : '';
            const target = { kind: kindEl ? kindEl.value : 'workflow', id: (idEl?.value || '').trim() };
            if (!ctype) {
              toast('请选择命令类型', 'bad');
              return false;
            }
            if (!target.id) {
              toast('请填写 target.id', 'bad');
              return false;
            }
            let params = {};
            const pt = (paramsEl?.value || '').trim();
            if (pt) {
              try {
                params = JSON.parse(pt);
              } catch (err) {
                toast('params 不是合法 JSON：' + err.message, 'bad');
                return false;
              }
              if (!params || typeof params !== 'object' || Array.isArray(params)) {
                toast('params 必须是 JSON 对象', 'bad');
                return false;
              }
            }
            const reason = (reasonEl?.value || '').trim() || '助手提议';
            const bindingId = bindEl?.value || undefined;
            try {
              const res = await post('/api/assistant/propose', { type: ctype, target, params, reason, binding_id: bindingId });
              const refused = res.ok === false || res.next_step === 'refused';
              if (refused) {
                const why = res.code === 'assistant_disabled'
                  ? '当前绑定没有启用助手，无法提议命令；请到绑定配置里启用 [assistant] 段。'
                  : (res.explanation || res.reason || res.code || '未知原因');
                const text = '提议未通过：' + why;
                pushAssistant({ text, cards: [], trust: res.trust || 'data', error: true });
                renderMessages();
                toast(text, 'bad', { title: '助手提议被拒绝' });
                return false;
              }
              if (res.next_step === 'awaiting_human_approval') {
                let approvalId = '';
                let pendingCount = null;
                try {
                  const ap = await get('/api/approvals');
                  pendingCount = typeof ap.count === 'number' ? ap.count : null;
                  const hit = (ap.approvals || []).find((x) => x.command_id === res.command_id);
                  if (hit) approvalId = hit.approval_id || '';
                } catch (_) {
                  /* 找不到 approval_id 时仍显示 command_id 与去审批按钮 */
                }
                if (pendingCount !== null) setState({ pendingApprovals: pendingCount }, 'approvals:count');
                const text = res.explanation || 'L2 命令已提议，停在 proposed：需要人类在审批收件箱批准后才会执行；助手不能批准任何命令。';
                pushAssistant({
                  text: text + '\ncommand_id：' + (res.command_id || '—') + (approvalId ? '\n审批 id：' + approvalId : ''),
                  cards: [{
                    kind: '审批',
                    ico: 'shield-check',
                    title: ctype + ' · ' + shortId(res.command_id || '', 16),
                    sub: 'command_id ' + (res.command_id || '—') + (approvalId ? ' · 审批 id ' + approvalId : ' · 请到审批收件箱查看'),
                    target: '/approvals?focus=' + encodeURIComponent(res.command_id || ''),
                    badge: { text: res.risk || 'L2', cls: 'warn' },
                  }],
                  trust: res.trust || 'data',
                });
                renderMessages();
                api.close();
                openApprovalResultModal({ commandId: res.command_id || '', approvalId, type: ctype, risk: res.risk || 'L2', target, explanation: res.explanation || text });
                return false;
              }
              const text = res.explanation || ('命令已处理：' + stateLabel(res.state || 'executed'));
              pushAssistant({
                text,
                cards: res.command_id ? [{
                  kind: '命令',
                  ico: 'terminal',
                  title: ctype + ' · ' + shortId(res.command_id, 16),
                  sub: '状态 ' + stateLabel(res.state) + (res.action_hash ? ' · ' + shortId(res.action_hash, 18) : ''),
                  target: '/approvals?focus=' + encodeURIComponent(res.command_id),
                  badge: { text: res.risk || '', cls: 'warn' },
                }] : [],
                trust: res.trust || 'data',
              });
              renderMessages();
              toast(text, 'ok', { title: '命令已提议' });
              return true;
            } catch (err) {
              toast(err?.message || String(err), 'bad', { title: '提议失败' });
              return false;
            }
          },
        },
      ],
      onMount(api) {
        const bindEl = api.body.querySelector('#asstPropBinding');
        const typeEl = api.body.querySelector('#asstPropType');
        const kindEl = api.body.querySelector('#asstPropKind');
        const idEl = api.body.querySelector('#asstPropTarget');
        const paramsEl = api.body.querySelector('#asstPropParams');
        const hintEl = api.body.querySelector('#asstPropHint');
        let touchedParams = false;
        let touchedTarget = false;
        const fillTemplate = () => {
          const tpl = proposeTemplate(typeEl.value, bindEl.value);
          kindEl.value = tpl.kind;
          idEl.value = tpl.id;
          paramsEl.value = JSON.stringify(tpl.params, null, 2);
          touchedParams = false;
          touchedTarget = false;
          hintEl.textContent = '已填入 ' + typeEl.value + ' 的示例目标与参数，请按实际目标修改；params 里绝对不能放密钥。';
        };
        const syncTypes = () => {
          const ctx = proposeContext();
          const picked = ctx.find((b) => b.id === bindEl.value) || ctx[0];
          const list = picked && picked.allow.length ? picked.allow : ['run.start', 'run.cancel', 'agent.send_guidance', 'run.validate'];
          const prev = typeEl.value;
          typeEl.innerHTML = String(html`${list.map((t) => html`<option value="${t}">${t}</option>`)}`);
          typeEl.value = list.includes(prev) ? prev : list[0];
          fillTemplate();
        };
        bindEl.addEventListener('change', syncTypes);
        typeEl.addEventListener('change', fillTemplate);
        paramsEl.addEventListener('input', () => { touchedParams = true; });
        idEl.addEventListener('input', () => { touchedTarget = true; });
        fillTemplate();
        // 首次打开时确保参数已填入
        if (!paramsEl.value) fillTemplate();
        void touchedParams;
        void touchedTarget;
      },
    });
  }

  function sendQuestion(q) {
    const text = String(q || '').trim();
    if (!text) return false;
    if (sending) {
      toast('上一条查询还在进行中', 'warn');
      return false;
    }
    ask(text);
    return true;
  }

  acts(el, {
    quick: (btn) => sendQuestion(btn.dataset.q),
    send: () => {
      const ta = el.querySelector('#asstInput');
      if (!ta) return;
      const val = ta.value;
      if (!String(val || '').trim()) {
        toast('请输入问题', 'warn');
        return;
      }
      if (sendQuestion(val)) ta.value = '';
    },
    clear: () => clearHistory(),
    'tool-query': () => openQueryModal(),
    propose: () => openProposeModal(),
    'retry-ask': (btn) => retryMessage(btn.dataset.id),
  });

  listen(el, 'keydown', '#asstInput', (ta, ev) => {
    if (ev.key === 'Enter' && !ev.shiftKey && !ev.isComposing && ev.keyCode !== 229) {
      ev.preventDefault();
      const val = ta.value;
      if (!String(val || '').trim()) {
        toast('请输入问题', 'warn');
        return;
      }
      if (sendQuestion(val)) ta.value = '';
    }
  });

  registerCommands(() => [
    {
      id: 'asst:open',
      title: '工作台助手：打开并聚焦',
      group: '助手',
      icon: 'sparkles',
      keywords: ['assistant', '助手'],
      run: () => {
        if (el.hidden) document.getElementById('btnAssistant')?.click();
        setTimeout(() => api.focus(), 30);
      },
    },
    {
      id: 'asst:ask-approvals',
      title: '助手：查询待审批',
      group: '助手',
      icon: 'shield-check',
      keywords: ['assistant', '审批'],
      run: () => {
        if (el.hidden) document.getElementById('btnAssistant')?.click();
        sendQuestion('待审批有哪些？');
      },
    },
    {
      id: 'asst:query',
      title: '助手：只读查询工具',
      group: '助手',
      icon: 'search',
      keywords: ['assistant', 'query'],
      run: () => {
        if (el.hidden) document.getElementById('btnAssistant')?.click();
        openQueryModal();
      },
    },
    {
      id: 'asst:propose',
      title: '助手：提议 L2 命令',
      group: '助手',
      icon: 'plus',
      keywords: ['assistant', 'propose', '提议'],
      run: () => {
        if (el.hidden) document.getElementById('btnAssistant')?.click();
        openProposeModal();
      },
    },
    {
      id: 'asst:clear',
      title: '助手：清空对话记录',
      group: '助手',
      icon: 'trash',
      keywords: ['assistant', 'clear', '清空'],
      run: () => clearHistory(),
    },
  ]);

  const api = {
    open() {
      renderMessages();
      const box = msgsEl();
      if (box) box.scrollTop = box.scrollHeight;
      updateSendState();
    },
    close() {
      const active = document.activeElement;
      if (active && el.contains(active) && typeof active.blur === 'function') active.blur();
    },
    toggle() {
      el.hidden = !el.hidden;
      if (el.hidden) api.close();
      else api.open();
    },
    focus() {
      const ta = el.querySelector('#asstInput');
      if (!ta) return;
      try {
        ta.focus({ preventScroll: true });
      } catch (_) {
        ta.focus();
      }
    },
  };
  el.dataset.asstMounted = '1';
  el.__asstApi = api;
  renderMessages();
  updateSendState();
  return api;
}

export default { mountAssistant };
