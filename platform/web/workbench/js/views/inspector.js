// 节点属性面板：工作流级信息 + 五种节点类型的字段编辑。
// 所有修改都走 editor.commit（可撤销、可标脏）；文本输入按编辑会话防抖提交（一次会话一次 commit），
// 失焦 / 换节点 / ⌘S / ⌘Enter / cleanup 时立即 flush；只有结构变化 / 外部变更才重渲染，并在重渲染前后保留焦点与光标。
import { html, setHtml, acts, listen, raw } from '../core/dom.js';
import { get, post } from '../core/api.js';
import { state, setState } from '../core/state.js';
import { icon } from '../core/icons.js';
import { toast, confirmDialog, openModal } from '../core/ui.js';
import { callout, copyable, bindCopy, emptyState, statTile, tabs, kv, meter } from '../core/parts.js';
import { esc, shortId, fmtRelative, stateBadge, badge } from '../core/format.js';
import { navigate } from '../core/router.js';
import { openBindingMatrix } from './binding.js';

const NODE_TYPES = [
  { value: 'agent_stage', label: 'agent_stage · Agent 阶段' },
  { value: 'discussion_pool', label: 'discussion_pool · 讨论池' },
  { value: 'json_validator', label: 'json_validator · JSON 输出校验器' },
  { value: 'note', label: 'note · 注释 / 条件注入提示词' },
  { value: 'human', label: 'human · 人类拍板' },
];
const TYPE_LABEL = {
  agent_stage: 'Agent 阶段',
  discussion_pool: '讨论池',
  json_validator: 'JSON 校验器',
  note: '注释 / 注入',
  human: '人类拍板',
};
const MODES = ['plan', 'readonly', 'edit'];
const PORT_TYPES_IN = ['text', 'file', 'json'];
const PORT_TYPES_OUT = ['file', 'text', 'json'];
const FIRST_ROUNDS = ['parallel_independent', 'round_robin', 'sequential'];
const POOL_SYNCS = ['round_robin', 'parallel', 'sequential', 'all'];

export function computedVars(template) {
  const out = new Set();
  String(template || '').replace(/\{\{\s*([A-Za-z0-9_.\-]+)\s*\}\}/g, (_, v) => {
    out.add(v);
    return '';
  });
  return Array.from(out).sort();
}

function varsHtml(vars) {
  if (!vars.length) return html`<span class="faint">无模板变量</span>`;
  return vars.map((v) => html`<span class="chip mono insp-var-chip">${v}</span>`);
}

function ensureNodeTypeDefaults(node, flow) {
  const type = node.type || 'agent_stage';
  if (type === 'discussion_pool') {
    if (!Array.isArray(node.participants) || !node.participants.length) {
      const roles = Object.keys(flow.roles || {});
      node.participants = roles.slice(0, 3);
      if (!node.participants.length) node.participants = ['worker'];
    }
    if (!node.chair) node.chair = node.participants[0];
    if (node.rounds == null) node.rounds = 3;
    if (!node.first_round) node.first_round = 'parallel_independent';
    if (!node.sync) node.sync = 'round_robin';
    if (!node.stop) node.stop = { max_rounds: 3, converge: 'no_new_disagreement' };
    if (!Array.isArray(node.inputs)) node.inputs = [];
    if (!Array.isArray(node.outputs)) node.outputs = [];
  } else if (type === 'json_validator') {
    node.strict = true;
    if (!Array.isArray(node.inputs)) node.inputs = [];
    if (!node.inputs.length) {
      node.inputs = [{ id: 'data', type: 'json', label: '待校验 JSON', from: null, required: true }];
    }
    if (!Array.isArray(node.outputs)) node.outputs = [];
    if (!node.outputs.length) {
      node.outputs = [
        { id: 'validated', type: 'json', label: '已校验 JSON', path: `validated/${node.id}.json`, required: true },
        { id: 'report', type: 'json', label: '校验报告', path: `validated/${node.id}.report.json`, required: true },
      ];
    }
    if (!node.data_output && node.outputs[0]) node.data_output = node.outputs[0].id;
    if (!node.report_output && node.outputs.some((o) => o.id === 'report')) node.report_output = 'report';
  } else if (type === 'note') {
    if (!node.note_mode) node.note_mode = 'floating';
    if (node.content == null) node.content = node.text || '';
    if (!node.inject_position) node.inject_position = 'append';
    if (node.condition == null) node.condition = 'always';
  } else if (type === 'agent_stage') {
    const roles = Object.keys(flow.roles || {});
    if (!node.role) node.role = roles[0] || 'worker';
    if (!node.mode) node.mode = 'readonly';
    if (!node.prompt) node.prompt = { template: '', variables: [] };
    if (!Array.isArray(node.inputs)) node.inputs = [];
    if (!Array.isArray(node.outputs)) node.outputs = [];
  }
}

function unlinkNoteNode(note, flow) {
  (flow.nodes || []).forEach((n) => {
    if (Array.isArray(n.injected_notes)) {
      n.injected_notes = n.injected_notes.filter((x) => x !== note.id);
    }
  });
}

function syncNoteTargetLink(note, flow, oldTarget) {
  const oldId = oldTarget || '';
  if (oldId) {
    const oldNode = (flow.nodes || []).find((n) => n.id === oldId);
    if (oldNode && Array.isArray(oldNode.injected_notes)) {
      oldNode.injected_notes = oldNode.injected_notes.filter((x) => x !== note.id);
    }
  }
  if (note.note_mode === 'inject_prompt' && note.target) {
    const target = (flow.nodes || []).find((n) => n.id === note.target);
    if (target && (target.type || 'agent_stage') === 'agent_stage') {
      target.injected_notes = target.injected_notes || [];
      if (!target.injected_notes.includes(note.id)) target.injected_notes.push(note.id);
    }
  }
}

const REF_KEYS = ['responds_to', 'verifies'];

// 清掉指向某个节点端口（portId 为空表示整个节点）的悬空引用。
function clearPortRefs(flow, nodeId, portId) {
  const refPrefix = portId ? nodeId + '.' + portId : nodeId + '.';
  (flow.nodes || []).forEach((n) => {
    (n.inputs || []).forEach((p) => {
      if (typeof p.from === 'string' && p.from.startsWith(refPrefix)) p.from = null;
    });
    REF_KEYS.forEach((key) => {
      if (Array.isArray(n[key])) n[key] = n[key].filter((r) => !String(r).startsWith(refPrefix));
    });
    if (n.gate && Array.isArray(n.gate.inputs)) {
      n.gate.inputs = n.gate.inputs.filter((r) => !String(r).startsWith(refPrefix));
    }
    if (n.condition && typeof n.condition === 'object' && typeof n.condition.from === 'string'
      && n.condition.from.startsWith(refPrefix)) {
      n.condition = 'always';
    }
  });
}

function renamePortRefs(flow, nodeId, oldPortId, newPortId) {
  const oldRef = nodeId + '.' + oldPortId;
  const newRef = nodeId + '.' + newPortId;
  // 引用格式是两段「节点ID.端口ID」，也可能带更深后缀；精确匹配与带点前缀都要替换。
  const swap = (r) => {
    if (typeof r !== 'string') return r;
    if (r === oldRef) return newRef;
    if (r.startsWith(oldRef + '.')) return newRef + r.slice(oldRef.length);
    return r;
  };
  (flow.nodes || []).forEach((n) => {
    (n.inputs || []).forEach((p) => {
      if (typeof p.from === 'string') p.from = swap(p.from);
    });
    REF_KEYS.forEach((key) => {
      if (Array.isArray(n[key])) n[key] = n[key].map(swap);
    });
    if (n.gate && Array.isArray(n.gate.inputs)) n.gate.inputs = n.gate.inputs.map(swap);
    if (n.condition && typeof n.condition === 'object' && typeof n.condition.from === 'string') {
      n.condition.from = swap(n.condition.from);
    }
  });
}

function findNodeIdInText(flow, text) {
  const msg = String(text || '');
  const ids = (flow.nodes || []).map((n) => String(n.id || '')).filter(Boolean);
  ids.sort((a, b) => b.length - a.length);
  return ids.find((id) => msg.includes(id)) || '';
}

function condKindOf(node) {
  if (node.condition == null || node.condition === '' || node.condition === 'always') return 'always';
  if (node.condition === 'never') return 'never';
  return 'structured';
}

export function mountInspector(container, editor) {
  const view = { tab: 'basic', lastNodeId: null, skipChange: false };

  function captureFocus() {
    const el = document.activeElement;
    if (!el || !container.contains(el)) return null;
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

  function restoreFocus(snap) {
    if (!snap) return;
    const el = container.querySelector('[data-fkey="' + snap.key + '"]');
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

  function render() {
    const snap = captureFocus();
    const node = editor.node();
    if (!node) {
      const prev = document.activeElement;
      const prevKey = prev && container.contains(prev) && prev.dataset ? prev.dataset.fkey : '';
      setHtml(container, html`<div class="insp insp-wf">${workflowHtml()}</div>`);
      if (prevKey) {
        const el = container.querySelector('[data-fkey="' + prevKey + '"]');
        if (el) {
          try {
            el.focus({ preventScroll: true });
          } catch (_) {
            /* 忽略 */
          }
        }
      }
      return;
    }
    setHtml(container, html`<div class="insp">${nodeHtml(node)}</div>`);
    restoreFocus(snap);
  }

  // 只重绘节点区（不整个替换），用于稳定的局部更新。
  function updateInPlace(selector, content) {
    const el = container.querySelector(selector);
    if (el) setHtml(el, content);
  }

  function mutate(label, mutator, opts = {}) {
    view.skipChange = true;
    try {
      editor.commit(mutator, label);
    } catch (err) {
      view.skipChange = false;
      toast(err.message || String(err), 'bad');
      if (opts.rerender !== false) render();
      return false;
    }
    view.skipChange = false;
    if (opts.rerender) render();
    return true;
  }

  function updateTitleDom(node) {
    const titleEl = container.querySelector('.insp-title');
    if (titleEl) titleEl.textContent = node.title || node.id;
  }

  // ------------------------------------------------------------ 工作流级信息
  function workflowHtml() {
    const detail = editor.detail || {};
    const flow = editor.flow || detail.flow || {};
    const identity = detail.identity || flow.identity || {};
    const validation = detail.validation || { ok: true, errors: 0, warnings: 0, findings: [] };
    const nodes = flow.nodes || [];
    const roleEntries = Object.entries(flow.roles || {});
    const hash = detail.workflow_hash || '';
    const name = identity.name || detail.id || editor.id;
    const version = identity.version || flow.format_version || '—';
    const findings = validation.findings || [];
    const counts = {};
    nodes.forEach((n) => {
      const t = n.type || 'agent_stage';
      counts[t] = (counts[t] || 0) + 1;
    });
    const unsupported = nodes.filter((n) => ['discussion_pool', 'human'].includes(n.type || 'agent_stage'));
    const hasAgentSelect = nodes.some((n) => (n.type || 'agent_stage') === 'agent_stage');

    const findingRow = (f) => {
      const level = String(f.level || '').toUpperCase();
      const isErr = level === 'ERROR';
      const nodeId = findNodeIdInText(flow, (f.message || '') + ' ' + (f.code || ''));
      const inner = html`
        <span class="badge ${isErr ? 'bad' : 'warn'}">${isErr ? '错误' : '警告'}</span>
        <span class="mono insp-finding-code">${f.code || '—'}</span>
        <span class="insp-finding-msg break">${f.message || ''}</span>
        ${nodeId ? html`<span class="insp-finding-go">${icon('chevron-right', 12)}定位 ${nodeId}</span>` : ''}`;
      return nodeId
        ? html`<button type="button" class="btn-ghost insp-finding click" data-act="loc-node" data-node-id="${nodeId}" title="在画布上选中该节点">${inner}</button>`
        : html`<div class="insp-finding">${inner}</div>`;
    };

    return html`
      <div class="insp-head">
        <div class="insp-head-main">
          <div class="card-kicker">Workflow inspector</div>
          <h3 class="insp-title">${name}</h3>
          <div class="insp-head-sub">
            <span class="badge mono">${editor.id || detail.id || ''}</span>
            ${stateBadge(validation.ok ? 'passed' : 'failed')}
            <span class="faint">更新于 ${fmtRelative(detail.modified_at)}</span>
          </div>
        </div>
      </div>

      <section class="insp-section">
        <div class="section-title">基本信息</div>
        ${kv([
          ['名称', name],
          ['工作流 ID', copyable(editor.id || detail.id || '—')],
          ['版本', version],
          ['workflow_hash', hash ? copyable(hash, shortId(hash, 22)) : '—'],
          ['作者', identity.author || '—'],
          ['工作流摘要', detail.summary || (flow.about && flow.about.summary) || '—'],
        ])}
      </section>

      <section class="insp-section">
        <div class="insp-section-head">
          <span class="section-title">校验结果</span>
          <button type="button" class="btn btn-xs btn-ghost" data-act="wf-validate">${icon('shield-check', 12)}重新校验</button>
        </div>
        ${validation.ok
          ? callout({
              toneName: validation.warnings ? 'warn' : 'ok',
              title: validation.warnings ? '十项校验通过，但有警告' : '十项校验通过',
              text: `${validation.errors || 0} 项错误 · ${validation.warnings || 0} 项警告`,
            })
          : callout({
              toneName: 'bad',
              title: '校验未通过',
              text: `${validation.errors || 0} 项错误 · ${validation.warnings || 0} 项警告；点下面任意一条可定位到相关节点。`,
            })}
        ${findings.length
          ? html`<div class="insp-findings">${findings.map(findingRow)}</div>`
          : ''}
      </section>

      <section class="insp-section">
        <div class="insp-stats">
          ${statTile({ label: '节点', value: nodes.length, ico: 'workflow' })}
          ${statTile({ label: '角色', value: roleEntries.length, ico: 'user' })}
          ${statTile({ label: '校验错误', value: validation.errors || 0, toneName: validation.errors ? 'bad' : 'ok', ico: 'alert' })}
          ${statTile({ label: '校验警告', value: validation.warnings || 0, toneName: validation.warnings ? 'warn' : '', ico: 'info' })}
        </div>
        <div class="chip-row mt-3">
          ${Object.entries(counts).map(([t, c]) => html`<span class="chip">${TYPE_LABEL[t] || t} · ${c}</span>`)}
        </div>
        ${unsupported.length
          ? html`<div class="mt-3">${callout({
              toneName: 'warn',
              title: '包含当前 runner 不执行的节点',
              text: `${unsupported.map((n) => `${n.id}（${n.type}）`).join('、')} 可以编辑并通过校验，但运行前体检会拦下（只执行 agent_stage）。`,
            })}</div>`
          : ''}
      </section>

      <section class="insp-section">
        <div class="insp-section-head">
          <span class="section-title">角色与本机绑定</span>
          <span class="flex gap-1">
            <span class="badge mono">${editor.bindingId || '无绑定'}</span>
            <button type="button" class="btn btn-xs btn-ghost" data-act="wf-bind">${icon('plug', 12)}配置绑定</button>
          </span>
        </div>
        ${roleEntries.length
          ? html`<div class="flex-col gap-2">
              ${roleEntries.map(([role, spec]) => {
                const rb = editor.roleBinding ? editor.roleBinding(role) : null;
                const needs = (spec && spec.needs) || [];
                return html`
                  <div class="insp-role-row">
                    <div class="insp-role-main">
                      <b class="mono">${role}</b>
                      <div class="chip-row mt-1">${needs.map((n) => html`<span class="badge">${n}</span>`)}</div>
                    </div>
                    <div class="insp-role-bind">
                      ${rb && rb.harness
                        ? html`<span class="badge ok">${rb.harness}${rb.provider ? ' / ' + rb.provider : ''}${rb.model ? ' / ' + rb.model : ''}</span>`
                        : html`<span class="badge bad" title="未绑定角色会在运行前体检被拦下">未绑定</span>`}
                    </div>
                  </div>`;
              })}
            </div>`
          : html`<div class="insp-empty-inline">工作流还没有声明角色。</div>`}
      </section>

      <section class="insp-section">
        <div class="section-title">快捷操作</div>
        <div class="insp-quick">
          <button type="button" class="btn btn-sm" data-act="wf-roles">${icon('user', 13)}角色管理</button>
          <button type="button" class="btn btn-sm" data-act="wf-save">${icon('save', 13)}保存</button>
          <button type="button" class="btn btn-sm" data-act="wf-validate">${icon('shield-check', 13)}校验</button>
          <button type="button" class="btn btn-sm" data-act="wf-export">${icon('download', 13)}导出分享包</button>
          <button type="button" class="btn btn-sm" data-act="wf-duplicate">${icon('copy', 13)}复制工作流</button>
        </div>
        <div class="hint mt-2">
          ${hasAgentSelect || nodes.length
            ? '在画布上选中一个节点即可编辑它的属性；节点属性页底部可把节点从工作流删除（删除可撤销）。'
            : '画布上还没有节点，先新增一个阶段节点。'}
        </div>
      </section>`;
  }

  // ------------------------------------------------------------ 节点属性
  function tabsFor(node) {
    const type = node.type || 'agent_stage';
    const list = [{ id: 'basic', label: '基本', icon: 'sliders' }];
    if (type === 'agent_stage') {
      list.push({ id: 'prompt', label: '提示词', icon: 'message-square' });
      list.push({ id: 'ports', label: '端口', icon: 'plug' });
      list.push({ id: 'relations', label: '关系', icon: 'shield-check' });
    } else if (type === 'discussion_pool') {
      list.push({ id: 'params', label: '参数', icon: 'activity' });
      list.push({ id: 'ports', label: '端口', icon: 'plug' });
    } else if (type === 'json_validator') {
      list.push({ id: 'schema', label: 'Schema', icon: 'file' });
      list.push({ id: 'ports', label: '端口', icon: 'plug' });
    } else if (type === 'note') {
      list.push({ id: 'cond', label: '注入与条件', icon: 'target' });
    }
    return list;
  }

  function nodeHtml(node) {
    const type = node.type || 'agent_stage';
    const tabList = tabsFor(node);
    if (!tabList.some((t) => t.id === view.tab)) view.tab = 'basic';
    return html`
      <div class="insp-head">
        <div class="insp-head-main">
          <div class="card-kicker">节点属性 · ${TYPE_LABEL[type] || type}</div>
          <h3 class="insp-title">${node.title || node.id}</h3>
          <div class="insp-head-sub">
            <span class="badge mono">${node.id}</span>
            <span class="chip">${TYPE_LABEL[type] || type}</span>
          </div>
        </div>
        <button type="button" class="icon-btn" data-act="deselect" title="取消选中，查看工作流信息" aria-label="取消选中">${icon('panel-right', 15)}</button>
      </div>
      <div class="insp-tabs">${tabs({ items: tabList, active: view.tab, act: 'tab' })}</div>
      <div class="insp-tab-body">${tabBody(node, type)}</div>`;
  }

  function tabBody(node, type) {
    if (view.tab === 'basic') return basicTab(node, type);
    if (view.tab === 'prompt' && type === 'agent_stage') return promptTab(node);
    if (view.tab === 'ports' && type !== 'note' && type !== 'human') return portsTab(node);
    if (view.tab === 'relations' && type === 'agent_stage') return relationsTab(node);
    if (view.tab === 'params' && type === 'discussion_pool') return poolParamsTab(node);
    if (view.tab === 'schema' && type === 'json_validator') return validatorSchemaTab(node);
    if (view.tab === 'cond' && type === 'note') return noteCondTab(node);
    return basicTab(node, type);
  }

  function deletePanel(node) {
    return html`
      <div class="insp-danger">
        <button type="button" class="btn btn-danger btn-sm btn-block" data-act="delete-node">${icon('trash', 13)}从工作流删除这个节点</button>
        <div class="hint mt-2">删除会清理指向它的连线与注释引用，并可点画布上方「撤销」恢复。</div>
      </div>`;
  }

  function basicTab(node, type) {
    const flow = editor.flow;
    const roles = Object.keys(flow.roles || {});
    const isAgent = type === 'agent_stage';
    const isPool = type === 'discussion_pool';
    const isValidator = type === 'json_validator';
    const isNote = type === 'note';
    const isHuman = type === 'human';
    const poolParts = Array.isArray(node.participants) ? node.participants : [];

    return html`
      <div class="insp-section">
        <div class="form-grid">
          <div class="field">
            <label class="label" for="inspNodeId">节点 ID</label>
            <input class="input mono" id="inspNodeId" data-fkey="nodeId" data-change-only="1" value="${node.id}" spellcheck="false">
            <span class="hint">改 ID 会同步所有引用，回车或失焦生效。</span>
          </div>
          <div class="field">
            <label class="label" for="inspNodeType">类型</label>
            <select class="select" id="inspNodeType" data-fkey="nodeType" data-change-only="1">
              ${NODE_TYPES.map((t) => html`<option value="${t.value}"${(node.type || 'agent_stage') === t.value ? ' selected' : ''}>${t.label}</option>`)}
            </select>
          </div>
          <div class="field span-2">
            <label class="label" for="inspNodeTitle">标题</label>
            <input class="input" id="inspNodeTitle" data-fkey="nodeTitle" value="${node.title || ''}" placeholder="节点显示标题">
          </div>
        </div>
      </div>

      ${isAgent ? html`
      <div class="insp-section">
        <div class="section-title">阶段配置</div>
        <div class="form-grid">
          <div class="field">
            <label class="label" for="inspRole">角色</label>
            <input class="input" id="inspRole" data-fkey="role" list="inspRoleList" value="${node.role || ''}" spellcheck="false" placeholder="例如 writer">
            <datalist id="inspRoleList">${roles.map((r) => html`<option value="${r}"></option>`)}</datalist>
          </div>
          <div class="field">
            <label class="label" for="inspMode">模式</label>
            <select class="select" id="inspMode" data-fkey="mode" data-change-only="1">
              ${MODES.map((m) => html`<option value="${m}"${node.mode === m ? ' selected' : ''}>${({ plan: '先出计划（plan）', readonly: '只读（readonly）', edit: '可改文件（edit）' })[m] || m}</option>`)}
            </select>
          </div>
        </div>
        <div class="chip-row mt-3">
          <label class="check"><input type="checkbox" data-fkey="worktree" data-change-only="1"${node.worktree ? ' checked' : ''}> worktree 隔离</label>
          <label class="check"><input type="checkbox" data-fkey="mustFix" data-change-only="1"${node.must_fix ? ' checked' : ''}> must_fix 评审</label>
        </div>
        ${(node.injected_notes || []).length
          ? html`<div class="insp-injected mt-2">
              <span class="faint">注入注释：</span>
              ${(node.injected_notes || []).map((x) => html`<span class="badge">${x}</span>`)}
            </div>`
          : ''}
      </div>

      <div class="insp-section">
        <div class="insp-section-head">
          <span class="section-title">Harness / 模型（本机绑定）</span>
          <button type="button" class="btn btn-xs btn-ghost" data-act="open-binding">${icon('plug', 12)}配置角色 Harness / 模型</button>
        </div>
        ${(() => {
          const rb = (editor.roleBinding && editor.roleBinding(node.role)) || {};
          return html`
            <div class="insp-binding-card">
              <div class="flex between mb-2">
                <span class="badge mono">${editor.bindingId || '无绑定'}</span>
                ${rb.harness ? badge('已绑定', 'ok') : badge('未绑定', 'bad')}
              </div>
              ${kv([
                ['harness', rb.harness || '未绑定'],
                ['provider', rb.provider || 'harness 默认'],
                ['model', rb.model || '默认模型'],
                node.model_family ? ['推荐模型家族', node.model_family] : null,
              ])}
              <div class="hint mt-2">工作流声明角色与能力；harness / provider / model 由本机绑定决定，切换后不改动可分享的 flow.json。</div>
            </div>`;
        })()}
      </div>` : ''}

      ${isPool ? html`
      <div class="insp-section">
        ${callout({
          toneName: 'warn',
          text: '讨论池可编辑、可通过十项校验；当前工头仍按 M3 契约明确拒绝执行讨论池，运行前体检会提示 unsupported。',
        })}
        <div class="form-grid mt-3">
          <div class="field span-2">
            <label class="label" for="inspPoolParticipants">participants（逗号分隔的角色名）</label>
            <input class="input mono" id="inspPoolParticipants" data-fkey="poolParticipants" data-change-refresh="1" list="inspRoleListPool" value="${poolParts.join(', ')}" spellcheck="false">
            <datalist id="inspRoleListPool">${roles.map((r) => html`<option value="${r}"></option>`)}</datalist>
          </div>
          <div class="field">
            <label class="label" for="inspPoolChair">chair</label>
            <select class="select" id="inspPoolChair" data-fkey="poolChair" data-change-only="1">
              <option value="">未指定</option>
              ${poolParts.map((r) => html`<option value="${r}"${node.chair === r ? ' selected' : ''}>${r}</option>`)}
              ${roles.filter((r) => !poolParts.includes(r)).map((r) => html`<option value="${r}"${node.chair === r ? ' selected' : ''}>${r}（未参与）</option>`)}
            </select>
          </div>
          <div class="field">
            <label class="label" for="inspPoolRounds">rounds</label>
            <input class="input" id="inspPoolRounds" data-fkey="poolRounds" type="number" min="1" max="20" value="${node.rounds ?? ''}">
          </div>
          <div class="field">
            <label class="label" for="inspPoolFirstRound">first_round</label>
            <select class="select" id="inspPoolFirstRound" data-fkey="poolFirstRound" data-change-only="1">
              ${FIRST_ROUNDS.map((x) => html`<option value="${x}"${(node.first_round || 'parallel_independent') === x ? ' selected' : ''}>${x}</option>`)}
            </select>
          </div>
          <div class="field">
            <label class="label" for="inspPoolSync">sync</label>
            <select class="select" id="inspPoolSync" data-fkey="poolSync" data-change-only="1">
              ${POOL_SYNCS.map((x) => html`<option value="${x}"${(node.sync || 'round_robin') === x ? ' selected' : ''}>${x}</option>`)}
            </select>
          </div>
        </div>
      </div>` : ''}

      ${isValidator ? html`
      <div class="insp-section">
        ${callout({
          toneName: 'info',
          text: '确定性 JSON 输出校验器：0 LLM，解析输入 JSON 并按 schema 校验；不合法即阻断（fail-closed）。',
        })}
        <div class="field mt-3">
          <label class="label" for="inspValidatorSchema">schema 路径（包内相对路径）</label>
          <input class="input mono" id="inspValidatorSchema" data-fkey="validatorSchema" value="${node.schema || ''}" placeholder="schemas/output.v1.json" spellcheck="false">
        </div>
        <div class="field mt-3">
          <label class="label" for="inspValidatorInline">schema_inline（可选；JSON Schema 对象）</label>
          <textarea class="textarea mono" id="inspValidatorInline" rows="5" data-fkey="validatorInline" data-json="validatorInline" spellcheck="false" placeholder='{"type":"object","required":["value"]}'>${node.schema_inline ? JSON.stringify(node.schema_inline, null, 2) : ''}</textarea>
          <span class="hint" id="inspInlineHint">${node.schema_inline ? '当前已内联 Schema（失焦 / 修改后按合法 JSON 写入）。' : '填写 JSON 对象后失焦生效；非法 JSON 不会写入。'}</span>
        </div>
        <div class="form-grid mt-3">
          <div class="field">
            <label class="label" for="inspValidatorDataOut">data_output（通过校验的 JSON 输出端口）</label>
            <select class="select" id="inspValidatorDataOut" data-fkey="validatorDataOut" data-change-only="1">
              <option value="">自动（第一个非 report 输出）</option>
              ${(node.outputs || []).map((o) => html`<option value="${o.id}"${node.data_output === o.id ? ' selected' : ''}>${o.id}</option>`)}
            </select>
          </div>
          <div class="field">
            <label class="label" for="inspValidatorReportOut">report_output（校验报告输出端口）</label>
            <select class="select" id="inspValidatorReportOut" data-fkey="validatorReportOut" data-change-only="1">
              <option value="">自动（存在 report 端口时使用）</option>
              ${(node.outputs || []).map((o) => html`<option value="${o.id}"${node.report_output === o.id ? ' selected' : ''}>${o.id}</option>`)}
            </select>
          </div>
        </div>
        <div class="chip-row mt-3">
          <label class="check"><input type="checkbox" checked disabled> strict / fail-closed（强制）</label>
        </div>
      </div>` : ''}

      ${isNote ? html`
      <div class="insp-section">
        <div class="form-grid">
          <div class="field">
            <label class="label" for="inspNoteMode">note_mode</label>
            <select class="select" id="inspNoteMode" data-fkey="noteMode" data-change-only="1">
              <option value="floating"${noteModeOf(node) === 'floating' ? ' selected' : ''}>floating · 漂浮注释</option>
              <option value="attach"${noteModeOf(node) === 'attach' ? ' selected' : ''}>attach · 挂靠节点</option>
              <option value="inject_prompt"${noteModeOf(node) === 'inject_prompt' ? ' selected' : ''}>inject_prompt · 条件注入提示词</option>
            </select>
          </div>
          <div class="field">
            <label class="label" for="inspNotePosition">inject_position</label>
            <select class="select" id="inspNotePosition" data-fkey="notePosition" data-change-only="1">
              <option value="append"${(node.inject_position || 'append') === 'append' ? ' selected' : ''}>append · 追加到任务后</option>
              <option value="prepend"${node.inject_position === 'prepend' ? ' selected' : ''}>prepend · 放在任务前</option>
            </select>
          </div>
        </div>
        <div class="field mt-3">
          <label class="label" for="inspNoteContent">content（注释正文 / 注入文本）</label>
          <textarea class="textarea" id="inspNoteContent" rows="5" data-fkey="noteContent" placeholder="写注释正文或要注入到目标阶段提示词里的文本">${node.content ?? node.text ?? ''}</textarea>
        </div>
        ${noteModeOf(node) === 'attach' ? html`
        <div class="field mt-3">
          <label class="label" for="inspNoteAttached">attached_to</label>
          <select class="select" id="inspNoteAttached" data-fkey="noteAttached" data-change-only="1">
            <option value="">不挂靠</option>
            ${(editor.flow.nodes || []).filter((n) => n.id !== node.id).map((n) => html`<option value="${n.id}"${node.attached_to === n.id ? ' selected' : ''}>${n.id} · ${n.title || n.id}</option>`)}
          </select>
        </div>` : ''}
        ${noteModeOf(node) === 'inject_prompt' ? html`
        <div class="mt-3">${callout({ toneName: 'info', text: '当前为条件注入模式：在「注入与条件」页选择目标 Agent 阶段和注入条件。' })}</div>` : ''}
      </div>` : ''}

      ${isHuman ? html`
      <div class="insp-section">
        ${callout({
          toneName: 'info',
          title: '人类拍板节点',
          text: '人类拍板节点：当前工头不执行（M3 契约），但可在画布中编辑并通过十项校验。',
        })}
        ${(node.approval_binds || []).length
          ? html`<div class="mt-3">
              <div class="section-title">approval_binds</div>
              <div class="chip-row mt-1">${(node.approval_binds || []).map((x) => html`<span class="badge mono">${x}</span>`)}</div>
            </div>`
          : ''}
      </div>` : ''}

      ${deletePanel(node)}`;
  }

  function noteModeOf(node) {
    return node.note_mode || (node.target ? 'inject_prompt' : (node.attached_to ? 'attach' : 'floating'));
  }

  function promptTab(node) {
    const prompt = node.prompt || { template: '', variables: [] };
    const vars = computedVars(prompt.template || '');
    return html`
      <div class="insp-section">
        <div class="field">
          <label class="label" for="inspPrompt">模板（{{ input.xxx }} 会自动同步到 variables）</label>
          <textarea class="textarea mono" id="inspPrompt" rows="11" data-fkey="promptTemplate" spellcheck="false" placeholder="请基于输入完成本阶段任务：&#10;&#10;{{ input.brief }}">${prompt.template || ''}</textarea>
        </div>
        <div class="insp-vars">
          <span class="faint">模板变量</span>
          <div class="chip-row" id="inspVarChips">${varsHtml(vars)}</div>
        </div>
        <div class="field mt-3">
          <label class="label" for="inspSystemFile">系统提示文件</label>
          <div class="insp-inline-row">
            <input class="input mono" id="inspSystemFile" data-fkey="systemFile" value="${prompt.system_file || ''}" placeholder="prompts/xxx.system.md" spellcheck="false">
            <button type="button" class="btn btn-sm" data-act="edit-system">${icon('edit', 13)}编辑</button>
          </div>
          <span class="hint">留空则阶段不带系统提示；点「编辑」会自动补默认路径与初始内容。</span>
        </div>
      </div>
      <div class="insp-section">
        <div class="section-title">运行限额</div>
        <div class="form-grid">
          <div class="field">
            <label class="label" for="inspTimeout">超时（秒）</label>
            <input class="input" id="inspTimeout" data-fkey="timeout" type="number" min="0" value="${node.timeout_s ?? ''}" placeholder="默认">
          </div>
          <div class="field">
            <label class="label" for="inspBudget">预算 tokens</label>
            <input class="input" id="inspBudget" data-fkey="budget" type="number" min="0" value="${node.budget_tokens ?? ''}" placeholder="默认">
          </div>
        </div>
      </div>`;
  }

  function relationsTab(node) {
    return html`
      <div class="insp-section">
        <div class="field">
          <label class="label" for="inspResponds">responds_to（逗号分隔，如 n_review.review）</label>
          <input class="input mono" id="inspResponds" data-fkey="responds" value="${(node.responds_to || []).join(', ')}" spellcheck="false">
          <span class="hint">must_fix 评审阶段要处理的评审输入来源。</span>
        </div>
        <div class="field mt-3">
          <label class="label" for="inspVerifies">verifies（逗号分隔）</label>
          <input class="input mono" id="inspVerifies" data-fkey="verifies" value="${(node.verifies || []).join(', ')}" spellcheck="false">
          <span class="hint">本阶段验证哪些上游交付物。</span>
        </div>
        <div class="field mt-3">
          <label class="label" for="inspGateKind">gate kind</label>
          <input class="input mono" id="inspGateKind" data-fkey="gateKind" value="${(node.gate || {}).kind || ''}" placeholder="all-mustfix-closed" spellcheck="false">
          <span class="hint">留空表示不设门禁；设置后门禁输入默认取 verifies。</span>
        </div>
        ${(node.gate && node.gate.kind)
          ? html`<div class="mt-3">${kv([['gate.inputs', (node.gate.inputs || []).join(', ') || '—']])}</div>`
          : ''}
      </div>
      ${deletePanel(node)}`;
  }

  function poolParamsTab(node) {
    const stop = node.stop || {};
    return html`
      <div class="insp-section">
        <div class="form-grid">
          <div class="field">
            <label class="label" for="inspPoolStaleS">stale_after_s</label>
            <input class="input" id="inspPoolStaleS" data-fkey="poolStaleS" type="number" min="0" value="${node.stale_after_s ?? ''}">
          </div>
          <div class="field">
            <label class="label" for="inspPoolStaleSeq">stale_after_seq</label>
            <input class="input" id="inspPoolStaleSeq" data-fkey="poolStaleSeq" type="number" min="0" value="${node.stale_after_seq ?? ''}">
          </div>
          <div class="field">
            <label class="label" for="inspPoolBudget">budget_tokens_per_turn</label>
            <input class="input" id="inspPoolBudget" data-fkey="poolBudget" type="number" min="0" value="${node.budget_tokens_per_turn ?? ''}">
          </div>
          <div class="field">
            <label class="label" for="inspPoolStopMax">stop.max_rounds</label>
            <input class="input" id="inspPoolStopMax" data-fkey="poolStopMax" type="number" min="1" max="20" value="${stop.max_rounds ?? ''}">
          </div>
          <div class="field span-2">
            <label class="label" for="inspPoolStopConverge">stop.converge</label>
            <input class="input mono" id="inspPoolStopConverge" data-fkey="poolStopConverge" value="${stop.converge || ''}" placeholder="no_new_disagreement" spellcheck="false">
          </div>
        </div>
      </div>
      ${deletePanel(node)}`;
  }

  function validatorSchemaTab(node) {
    const outIds = (node.outputs || []).map((o) => o.id).filter(Boolean);
    return html`
      <div class="insp-section">
        ${callout({
          toneName: 'info',
          title: '确定性 JSON 输出校验器',
          text: '0 LLM：解析输入 JSON 并按 schema 校验；不合法即阻断（fail-closed）。',
        })}
        <div class="field mt-3">
          <label class="label" for="inspValidatorSchema2">schema 路径（包内相对路径）</label>
          <input class="input mono" id="inspValidatorSchema2" data-fkey="validatorSchema" value="${node.schema || ''}" placeholder="schemas/output.v1.json" spellcheck="false">
        </div>
        <div class="field mt-3">
          <label class="label" for="inspValidatorInline2">schema_inline（可选；JSON Schema 对象）</label>
          <textarea class="textarea mono" id="inspValidatorInline2" rows="8" data-fkey="validatorInline" data-json="validatorInline" spellcheck="false" placeholder='{"type":"object","required":["value"]}'>${node.schema_inline ? JSON.stringify(node.schema_inline, null, 2) : ''}</textarea>
          <span class="hint" id="inspInlineHint">填写 JSON 对象后失焦生效；非法 JSON 不会写入。</span>
        </div>
        <div class="form-grid mt-3">
          <div class="field">
            <label class="label" for="inspValidatorDataOut2">data_output（通过校验的 JSON 输出端口）</label>
            <select class="select" id="inspValidatorDataOut2" data-fkey="validatorDataOut" data-change-only="1">
              <option value="">自动（第一个非 report 输出）</option>
              ${outIds.map((x) => html`<option value="${x}"${node.data_output === x ? ' selected' : ''}>${x}</option>`)}
            </select>
          </div>
          <div class="field">
            <label class="label" for="inspValidatorReportOut2">report_output（校验报告输出端口）</label>
            <select class="select" id="inspValidatorReportOut2" data-fkey="validatorReportOut" data-change-only="1">
              <option value="">自动（存在 report 端口时使用）</option>
              ${outIds.map((x) => html`<option value="${x}"${node.report_output === x ? ' selected' : ''}>${x}</option>`)}
            </select>
          </div>
        </div>
        <div class="chip-row mt-3">
          <label class="check"><input type="checkbox" checked disabled> strict / fail-closed（强制）</label>
        </div>
      </div>
      ${deletePanel(node)}`;
  }

  function noteCondTab(node) {
    const mode = noteModeOf(node);
    const kind = condKindOf(node);
    const agentIds = (editor.flow.nodes || []).filter((n) => n.id !== node.id && (n.type || 'agent_stage') === 'agent_stage');
    const condJson = kind === 'structured' ? JSON.stringify(node.condition, null, 2) : '';
    return html`
      <div class="insp-section">
        ${mode !== 'inject_prompt'
          ? callout({ toneName: 'info', text: '只有 note_mode = inject_prompt 时才会条件注入提示词；在「基本」页切换模式。' })
          : html`
            <div class="field">
              <label class="label" for="inspNoteTarget">target（只能注入 agent_stage）</label>
              <select class="select" id="inspNoteTarget" data-fkey="noteTarget" data-change-only="1">
                <option value="">请选择目标 Agent 阶段</option>
                ${agentIds.map((n) => html`<option value="${n.id}"${node.target === n.id ? ' selected' : ''}>${n.id} · ${n.title || n.id}</option>`)}
              </select>
            </div>
            <div class="field mt-3">
              <label class="label" for="inspNoteConditionKind">condition</label>
              <select class="select" id="inspNoteConditionKind" data-fkey="noteConditionKind" data-change-only="1">
                <option value="always"${kind === 'always' ? ' selected' : ''}>always · 始终注入</option>
                <option value="never"${kind === 'never' ? ' selected' : ''}>never · 不注入</option>
                <option value="structured"${kind === 'structured' ? ' selected' : ''}>structured · 条件对象</option>
              </select>
            </div>
            ${kind === 'structured' ? html`
            <div class="field mt-3">
              <label class="label" for="inspNoteConditionJson">condition JSON（支持 from / input / path / op / value）</label>
              <textarea class="textarea mono" id="inspNoteConditionJson" rows="5" data-fkey="noteConditionJson" data-json="noteCondition" spellcheck="false" placeholder='{"from":"n_gate.report","path":"passed","op":"eq","value":false}'>${condJson}</textarea>
              <span class="hint" id="inspCondHint">条件只做数据比较（eq/ne/gt/gte/lt/lte/in/contains/exists/truthy/empty），不执行任意代码；合法 JSON 失焦后写入。</span>
            </div>` : ''}
            <div class="flex gap-2 mt-3">
              <button type="button" class="btn btn-xs" data-act="sample-condition">${icon('sparkles', 12)}填入示例条件</button>
            </div>`}
        ${mode === 'inject_prompt' && (node.injected_notes || []).length
          ? html`<div class="hint mt-3">当前节点自身 is note；目标节点的 injected_notes 会随目标切换自动维护。</div>`
          : ''}
      </div>
      ${deletePanel(node)}`;
  }

  // ------------------------------------------------------------ 端口编辑
  function outputRefs(flow, node) {
    const refs = [];
    (flow.nodes || []).forEach((n) => {
      if (n.id === node.id) return;
      (n.outputs || []).forEach((o) => {
        if (o.id) refs.push({ value: n.id + '.' + o.id, label: (n.id + '.' + o.id) + (o.label ? ' · ' + o.label : ''), nodeId: n.id });
      });
    });
    return refs;
  }

  function portsTab(node) {
    const flow = editor.flow;
    const inputs = Array.isArray(node.inputs) ? node.inputs : [];
    const outputs = Array.isArray(node.outputs) ? node.outputs : [];
    const refs = outputRefs(flow, node);
    const refValues = new Set(refs.map((r) => r.value));

    return html`
      <div class="insp-section">
        <div class="insp-section-head">
          <span class="section-title">输入端口</span>
          <span class="flex gap-1">
            ${inputs.length ? html`<button type="button" class="btn btn-xs btn-ghost" data-act="clear-inputs">${icon('trash', 12)}清空</button>` : ''}
            <button type="button" class="btn btn-xs btn-soft" data-act="add-input">${icon('plus', 12)}输入</button>
          </span>
        </div>
        ${inputs.length
          ? html`<div class="insp-ports">
              ${inputs.map((p, i) => {
                const cur = p.from || '';
                const missing = cur && !refValues.has(cur);
                return html`
                <div class="insp-port" data-port-row="in" data-idx="${i}">
                  <div class="insp-port-head">
                    <span class="badge">输入 #${i + 1}</span>
                    <button type="button" class="icon-btn insp-port-del" data-act="del-input" data-idx="${i}" title="删除输入端口" aria-label="删除输入端口">${icon('x', 13)}</button>
                  </div>
                  <div class="form-grid">
                    <div class="field">
                      <label class="label">端口 ID</label>
                      <input class="input mono" data-fkey="in-${i}-id" data-port="in" data-idx="${i}" data-k="id" data-change-only="1" value="${p.id || ''}" placeholder="port id" spellcheck="false">
                    </div>
                    <div class="field">
                      <label class="label">类型</label>
                      <select class="select" data-port="in" data-idx="${i}" data-k="type" data-change-only="1">
                        ${PORT_TYPES_IN.map((t) => html`<option value="${t}"${(p.type || 'text') === t ? ' selected' : ''}>${t}</option>`)}
                      </select>
                    </div>
                    <div class="field span-2">
                      <label class="label">来源（from）</label>
                      <select class="select" data-fkey="in-${i}-from" data-port="in" data-idx="${i}" data-k="from" data-change-only="1">
                        <option value="">无来源（外部输入 / 运行前填写）</option>
                        ${missing ? html`<option value="${cur}" selected>⚠ ${cur}（当前引用不可用）</option>` : ''}
                        ${refs.map((r) => html`<option value="${r.value}"${cur === r.value ? ' selected' : ''}>${r.label}</option>`)}
                      </select>
                    </div>
                    <div class="field span-2">
                      <label class="label">标签</label>
                      <div class="insp-port-inline">
                        <input class="input" data-fkey="in-${i}-label" data-port="in" data-idx="${i}" data-k="label" value="${p.label || ''}" placeholder="标签">
                        <label class="check"><input type="checkbox" data-port="in" data-idx="${i}" data-k="required" data-change-only="1"${p.required ? ' checked' : ''}> 必填</label>
                      </div>
                    </div>
                  </div>
                </div>`;
              })}
            </div>`
          : html`<div class="insp-empty-inline">没有输入端口；外部输入可以在运行时填写。</div>`}
      </div>

      <div class="insp-section">
        <div class="insp-section-head">
          <span class="section-title">输出端口</span>
          <span class="flex gap-1">
            ${outputs.length ? html`<button type="button" class="btn btn-xs btn-ghost" data-act="clear-outputs">${icon('trash', 12)}清空</button>` : ''}
            <button type="button" class="btn btn-xs btn-soft" data-act="add-output">${icon('plus', 12)}输出</button>
          </span>
        </div>
        ${outputs.length
          ? html`<div class="insp-ports">
              ${outputs.map((p, i) => html`
                <div class="insp-port" data-port-row="out" data-idx="${i}">
                  <div class="insp-port-head">
                    <span class="badge">输出 #${i + 1}</span>
                    <button type="button" class="icon-btn insp-port-del" data-act="del-output" data-idx="${i}" title="删除输出端口" aria-label="删除输出端口">${icon('x', 13)}</button>
                  </div>
                  <div class="form-grid">
                    <div class="field">
                      <label class="label">端口 ID</label>
                      <input class="input mono" data-fkey="out-${i}-id" data-port="out" data-idx="${i}" data-k="id" data-change-only="1" value="${p.id || ''}" placeholder="port id" spellcheck="false">
                    </div>
                    <div class="field">
                      <label class="label">类型</label>
                      <select class="select" data-port="out" data-idx="${i}" data-k="type" data-change-only="1">
                        ${PORT_TYPES_OUT.map((t) => html`<option value="${t}"${(p.type || 'file') === t ? ' selected' : ''}>${t}</option>`)}
                      </select>
                    </div>
                    <div class="field">
                      <label class="label">标签</label>
                      <input class="input" data-fkey="out-${i}-label" data-port="out" data-idx="${i}" data-k="label" value="${p.label || ''}" placeholder="标签">
                    </div>
                    <div class="field">
                      <label class="label">落盘路径（path）</label>
                      <input class="input mono" data-fkey="out-${i}-path" data-port="out" data-idx="${i}" data-k="path" value="${p.path || ''}" placeholder="相对落盘路径" spellcheck="false">
                    </div>
                    <div class="field span-2">
                      <label class="label">Schema 路径（json 用，可选）</label>
                      <div class="insp-port-inline">
                        <input class="input mono" data-fkey="out-${i}-schema" data-port="out" data-idx="${i}" data-k="schema" data-change-only="1" value="${p.schema || ''}" placeholder="schemas/output.v1.json" spellcheck="false">
                        <label class="check"><input type="checkbox" data-port="out" data-idx="${i}" data-k="required" data-change-only="1"${p.required ? ' checked' : ''}> 必填</label>
                        <button type="button" class="btn btn-xs" data-act="edit-schema" data-idx="${i}">${icon('edit', 12)}Schema</button>
                      </div>
                    </div>
                  </div>
                </div>`)}
            </div>`
          : html`<div class="insp-empty-inline">没有输出端口；没有输出端口会让阶段无法交付。</div>`}
      </div>
      ${deletePanel(node)}`;
  }

  // ------------------------------------------------------------ 事件处理
  // 校验整数输入：非法时 toast 并把输入框恢复为当前 flow 里的值，不提交。
  function readIntInput(el, { min, max, allowEmpty, fallback, label }) {
    const restore = () => {
      el.value = fallback == null ? '' : String(fallback);
    };
    if (el.validity && el.validity.badInput) {
      toast(label + ' 必须是整数，已恢复为当前值', 'bad');
      restore();
      return { ok: false };
    }
    const rawText = String(el.value ?? '').trim();
    if (rawText === '') {
      if (allowEmpty) return { ok: true, value: null };
      toast(label + ' 不能为空，必须是整数', 'bad');
      restore();
      return { ok: false };
    }
    const n = Number(rawText);
    if (!Number.isFinite(n) || !Number.isInteger(n) || n < min || (max != null && n > max)) {
      const range = max != null ? min + '–' + max : '≥ ' + min;
      toast(label + ' 必须是 ' + range + ' 的整数，已恢复为当前值', 'bad');
      restore();
      return { ok: false };
    }
    return { ok: true, value: n };
  }

  async function refreshBindings(bindingId) {
    try {
      const data = await get('/api/bindings');
      let list = null;
      if (Array.isArray(data)) list = data;
      else if (data && Array.isArray(data.bindings)) list = data.bindings;
      if (!list) throw new Error('绑定列表返回格式异常');
      editor.bindings = list;
    } catch (err) {
      toast('刷新绑定列表失败，保留旧列表：' + (err.message || err), 'bad');
    }
    if (bindingId && typeof editor.setBindingId === 'function') {
      try {
        editor.setBindingId(bindingId);
      } catch (err) {
        console.error(err);
      }
    }
  }

  function setJsonHint(selector, text, ok) {
    updateInPlace(selector, html`<span class="hint${ok === false ? ' insp-hint-bad' : ok === true ? ' insp-hint-ok' : ''}">${text}</span>`);
  }

  const clickHandlers = {
    deselect: () => editor.select(null),
    tab: (el) => {
      view.tab = el.dataset.id || 'basic';
      render();
    },
    'loc-node': (el) => {
      const id = el.dataset.nodeId;
      if (id && editor.nodeById(id)) editor.select(id);
    },
    goto: (el) => {
      const id = el.dataset.nodeId;
      if (id && editor.nodeById(id)) editor.select(id);
    },
    'open-binding': () => {
      const node = editor.node();
      const role = node && node.role ? node.role : null;
      openBindingMatrix({
        workflowId: editor.id,
        bindingId: editor.bindingId,
        focusRole: role || undefined,
        onDone: async ({ bindingId } = {}) => {
          await refreshBindings(bindingId);
        },
      });
    },
    'wf-bind': () => {
      openBindingMatrix({
        workflowId: editor.id,
        bindingId: editor.bindingId,
        onDone: async ({ bindingId } = {}) => {
          await refreshBindings(bindingId);
        },
      });
    },
    'edit-system': () => {
      const node = editor.node();
      if (!node) return;
      let path = (node.prompt && node.prompt.system_file) || '';
      if (!path) {
        path = 'prompts/' + node.id + '.system.md';
        const ok = mutate('关联系统提示文件', (f, p, files) => {
          const t = nodeOf(node.id);
          if (!t) return;
          t.prompt = t.prompt || { template: '', variables: [] };
          t.prompt.system_file = path;
          if (files[path] == null) {
            files[path] = '你是这个阶段的执行角色。不要编造没有依据的内容；产物必须通过 submit_artifact 提交。\n';
          }
        }, {});
        if (!ok) return;
        const input = container.querySelector('#inspSystemFile');
        if (input) input.value = path;
      }
      if (typeof editor.openFileEditor === 'function') editor.openFileEditor(path, '系统提示文件');
    },
    'edit-schema': (el) => {
      const node = editor.node();
      if (!node) return;
      const idx = Number(el.dataset.idx);
      const port = (node.outputs || [])[idx];
      if (!port) return;
      let path = port.schema || '';
      if (!path) {
        path = 'schemas/' + (port.id || 'output') + '.v1.json';
        mutate('关联输出 Schema', (f, p, files) => {
          const t = (f.nodes || []).find((x) => x.id === node.id);
          const tp = t && (t.outputs || [])[idx];
          if (!tp) return;
          tp.schema = path;
          if (files[path] == null) {
            files[path] = JSON.stringify({
              $schema: 'http://json-schema.org/draft-07/schema#',
              title: `${editor.id}/${tp.id || 'output'} v1`,
              type: 'object',
              properties: {},
              additionalProperties: true,
            }, null, 2) + '\n';
          }
        }, { rerender: true });
      }
      if (typeof editor.openFileEditor === 'function') editor.openFileEditor(path, '输出 Schema');
    },
    'add-input': () => {
      const node = editor.node();
      if (!node) return;
      mutate('添加输入端口', (f) => {
        const t = (f.nodes || []).find((x) => x.id === node.id);
        if (!t) return;
        t.inputs = Array.isArray(t.inputs) ? t.inputs : [];
        const used = new Set(t.inputs.map((p) => p.id));
        let n = t.inputs.length + 1;
        while (used.has('in_' + n)) n += 1;
        t.inputs.push({ id: 'in_' + n, type: 'text', label: '输入 ' + n, from: null, required: false });
      }, { rerender: true });
    },
    'add-output': () => {
      const node = editor.node();
      if (!node) return;
      mutate('添加输出端口', (f) => {
        const t = (f.nodes || []).find((x) => x.id === node.id);
        if (!t) return;
        t.outputs = Array.isArray(t.outputs) ? t.outputs : [];
        const used = new Set(t.outputs.map((p) => p.id));
        let n = t.outputs.length + 1;
        while (used.has('out_' + n)) n += 1;
        t.outputs.push({ id: 'out_' + n, type: 'file', label: '产物 ' + n, path: `output-${n}.md`, required: true });
      }, { rerender: true });
    },
    'del-input': (el) => {
      const node = editor.node();
      if (!node) return;
      const idx = Number(el.dataset.idx);
      mutate('删除输入端口', (f) => {
        const t = (f.nodes || []).find((x) => x.id === node.id);
        if (!t || !Array.isArray(t.inputs)) return;
        // 引用只会指向输出端口，删除输入端口不需要清理其他节点的引用。
        t.inputs.splice(idx, 1);
      }, { rerender: true });
    },
    'del-output': (el) => {
      const node = editor.node();
      if (!node) return;
      const idx = Number(el.dataset.idx);
      mutate('删除输出端口', (f) => {
        const t = (f.nodes || []).find((x) => x.id === node.id);
        if (!t || !Array.isArray(t.outputs)) return;
        const port = t.outputs[idx];
        t.outputs.splice(idx, 1);
        if (port && port.id) clearPortRefs(f, node.id, port.id);
        if (t.type === 'json_validator') {
          if (t.data_output === (port && port.id)) t.data_output = (t.outputs[0] || {}).id || null;
          if (t.report_output === (port && port.id)) t.report_output = null;
        }
      }, { rerender: true });
    },
    'clear-inputs': async () => {
      const node = editor.node();
      if (!node) return;
      const ok = await confirmDialog({
        title: '清空输入端口',
        message: `确定清空节点「${node.title || node.id}」的全部输入端口？`,
        note: '只会清空该节点自身的输入端口，不会改动其他节点对上游输出端口的连线引用；可以撤销。',
        confirmLabel: '清空输入端口',
        danger: true,
      });
      if (!ok) return;
      mutate('清空输入端口', (f) => {
        const t = (f.nodes || []).find((x) => x.id === node.id);
        if (!t) return;
        t.inputs = [];
      }, { rerender: true });
    },
    'clear-outputs': async () => {
      const node = editor.node();
      if (!node) return;
      const ok = await confirmDialog({
        title: '清空输出端口',
        message: `确定清空节点「${node.title || node.id}」的全部输出端口？`,
        note: '引用这些端口的连线会断开；可以撤销。',
        confirmLabel: '清空输出端口',
        danger: true,
      });
      if (!ok) return;
      mutate('清空输出端口', (f) => {
        const t = (f.nodes || []).find((x) => x.id === node.id);
        if (!t) return;
        t.outputs = [];
        clearPortRefs(f, node.id, '');
        if (t.type === 'json_validator') {
          t.data_output = null;
          t.report_output = null;
        }
      }, { rerender: true });
    },
    'sample-condition': () => {
      const node = editor.node();
      if (!node) return;
      const refs = [];
      (editor.flow.nodes || []).forEach((n) => (n.outputs || []).forEach((o) => {
        if (n.id && o.id) refs.push(n.id + '.' + o.id);
      }));
      const sample = refs.length ? { from: refs[0], path: 'passed', op: 'eq', value: false } : { input: 'brief', op: 'exists' };
      mutate('填入示例条件', (f) => {
        const t = (f.nodes || []).find((x) => x.id === node.id);
        if (t) t.condition = sample;
      }, {});
      // 条件种类切换为 structured 后重渲染，让 JSON 编辑框出现并显示示例。
      render();
      const ta = container.querySelector('#inspNoteConditionJson');
      if (ta) ta.value = JSON.stringify(sample, null, 2);
      setJsonHint('#inspCondHint', '已填入示例条件。', true);
    },
    'delete-node': async () => {
      const node = editor.node();
      if (!node) return;
      const ok = await confirmDialog({
        title: '删除节点 ' + node.id,
        message: `确定从工作流删除节点「${node.title || node.id}」？`,
        note: '指向它的连线与注释引用会一并清理；删除后仍可点画布上方「撤销」恢复。',
        confirmLabel: '删除节点',
        danger: true,
      });
      if (!ok) return;
      editor.deleteNode(node.id);
    },
    'wf-roles': () => {
      if (typeof editor.openRolesModal === 'function') editor.openRolesModal();
    },
    'wf-save': async (el) => {
      el.disabled = true;
      try {
        await editor.save();
      } catch (_) {
        /* editor.save 已 toast */
      } finally {
        if (el.isConnected) el.disabled = false;
      }
    },
    'wf-validate': async (el) => {
      el.disabled = true;
      try {
        await editor.validate();
      } catch (err) {
        toast(err.message || String(err), 'bad', { title: '校验失败' });
      } finally {
        if (el.isConnected) el.disabled = false;
      }
    },
    'wf-export': async (el) => {
      el.disabled = true;
      try {
        await editor.save();
        const res = await post('/api/workflows/' + encodeURIComponent(editor.id) + '/export', {});
        const modal = openModal({
          kicker: '导出分享包',
          title: '分享包已生成',
          body: html`
            <div class="flex-col gap-3">
              ${kv([
                ['workflow_id', editor.id],
                ['workflow_hash', copyable(res.workflow_hash || '—', shortId(res.workflow_hash || '', 20))],
                ['文件数 / zip 文件数', (res.files ?? res.file_count ?? '—') + ' / ' + (res.zip_files ?? '—')],
                ['导出目录', res.export_dir || '—'],
              ])}
              ${callout({ toneName: 'ok', text: '导出包已剥离 harness、绝对路径与密钥样式串，只保留工作流定义、提示词、Schema 与说明。' })}
              <div class="flex gap-2">
                <a class="btn btn-primary btn-sm" href="${res.download_url || '#'}" download>${icon('download', 13)}下载 zip</a>
              </div>
            </div>`,
          actions: [{ id: 'close', label: '关闭', kind: 'ghost' }],
          onMount: (api) => {
            bindCopy(api.body);
          },
        });
        return modal;
      } catch (err) {
        toast(err.message || String(err), 'bad', { title: '导出失败' });
      } finally {
        if (el.isConnected) el.disabled = false;
      }
    },
    'wf-duplicate': async () => {
      const ok = await confirmDialog({
        title: '复制工作流',
        message: '会先保存当前修改，再复制出一个新的工作流包。',
        confirmLabel: '复制',
      });
      if (!ok) return;
      try {
        await editor.save();
        const res = await post('/api/workflows/' + encodeURIComponent(editor.id) + '/duplicate', {});
        toast('已复制为 ' + (res.id || '新工作流'), 'ok');
        if (res.id) navigate('/workflows/' + encodeURIComponent(res.id));
      } catch (err) {
        toast(err.message || String(err), 'bad', { title: '复制失败' });
      }
    },
  };

  function nodeOf(id) {
    return (editor.flow.nodes || []).find((x) => x.id === id) || null;
  }

  const inputHandlers = {
    nodeTitle(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const val = el.value;
      mutate('修改节点标题', (f) => {
        const t = nodeOf(node.id);
        if (t) t.title = val;
      }, {});
      if (editor.selectedId === node.id) updateTitleDom({ title: val, id: node.id });
    },
    role(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const val = el.value.trim();
      mutate('修改节点角色', (f) => {
        const t = nodeOf(node.id);
        if (t) t.role = val;
      }, {});
    },
    promptTemplate(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const val = el.value;
      const vars = computedVars(val);
      mutate('修改提示词模板', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        t.prompt = t.prompt || { template: '', variables: [] };
        t.prompt.template = val;
        t.prompt.variables = vars;
      }, {});
      if (editor.selectedId === node.id) updateInPlace('#inspVarChips', varsHtml(vars));
    },
    systemFile(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const val = el.value.trim();
      mutate('修改系统提示文件', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        t.prompt = t.prompt || { template: '', variables: [] };
        t.prompt.system_file = val;
      }, {});
    },
    timeout(el) {
      const node = editor.node();
      if (!node) return;
      const cur = node.timeout_s;
      const r = readIntInput(el, { min: 1, max: 86400, allowEmpty: true, fallback: cur, label: '超时 timeout_s' });
      if (!r.ok || (cur ?? null) === r.value) return;
      mutate('修改超时', (f) => {
        const t = nodeOf(node.id);
        if (t) t.timeout_s = r.value;
      }, {});
    },
    budget(el) {
      const node = editor.node();
      if (!node) return;
      const cur = node.budget_tokens;
      const r = readIntInput(el, { min: 1, max: 100000000, allowEmpty: true, fallback: cur, label: '预算 budget_tokens' });
      if (!r.ok || (cur ?? null) === r.value) return;
      mutate('修改预算 tokens', (f) => {
        const t = nodeOf(node.id);
        if (t) t.budget_tokens = r.value;
      }, {});
    },
    poolParticipants(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const parts = Array.from(new Set(el.value.split(',').map((x) => x.trim()).filter(Boolean)));
      mutate('修改讨论池参与者', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        t.participants = parts;
        if (!t.chair || !parts.includes(t.chair)) t.chair = parts[0] || '';
      }, {});
    },
    poolRounds(el) {
      const node = editor.node();
      if (!node) return;
      const cur = node.rounds;
      const r = readIntInput(el, { min: 1, max: 20, allowEmpty: false, fallback: cur, label: '讨论池轮次 rounds' });
      if (!r.ok || (cur ?? null) === r.value) return;
      mutate('修改讨论池轮次', (f) => {
        const t = nodeOf(node.id);
        if (t) t.rounds = r.value;
      }, {});
    },
    poolStaleS(el) {
      const node = editor.node();
      if (!node) return;
      const cur = node.stale_after_s;
      const r = readIntInput(el, { min: 1, max: 86400, allowEmpty: true, fallback: cur, label: 'stale_after_s' });
      if (!r.ok || (cur ?? null) === r.value) return;
      mutate('修改 stale_after_s', (f) => {
        const t = nodeOf(node.id);
        if (t) t.stale_after_s = r.value;
      }, {});
    },
    poolStaleSeq(el) {
      const node = editor.node();
      if (!node) return;
      const cur = node.stale_after_seq;
      const r = readIntInput(el, { min: 1, max: 1000000, allowEmpty: true, fallback: cur, label: 'stale_after_seq' });
      if (!r.ok || (cur ?? null) === r.value) return;
      mutate('修改 stale_after_seq', (f) => {
        const t = nodeOf(node.id);
        if (t) t.stale_after_seq = r.value;
      }, {});
    },
    poolBudget(el) {
      const node = editor.node();
      if (!node) return;
      const cur = node.budget_tokens_per_turn;
      const r = readIntInput(el, { min: 1, max: 100000000, allowEmpty: true, fallback: cur, label: '预算 tokens / 轮' });
      if (!r.ok || (cur ?? null) === r.value) return;
      mutate('修改预算 tokens / 轮', (f) => {
        const t = nodeOf(node.id);
        if (t) t.budget_tokens_per_turn = r.value;
      }, {});
    },
    poolStopMax(el) {
      const node = editor.node();
      if (!node) return;
      const cur = (node.stop || {}).max_rounds;
      const r = readIntInput(el, { min: 1, max: 20, allowEmpty: true, fallback: cur, label: 'stop.max_rounds' });
      if (!r.ok || (cur ?? null) === r.value) return;
      mutate('修改 stop.max_rounds', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        t.stop = t.stop || {};
        t.stop.max_rounds = r.value;
      }, {});
    },
    poolStopConverge(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const val = el.value.trim();
      mutate('修改 stop.converge', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        t.stop = t.stop || {};
        t.stop.converge = val;
      }, {});
    },
    validatorSchema(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const val = el.value.trim();
      mutate('修改 schema 路径', (f) => {
        const t = nodeOf(node.id);
        if (t) t.schema = val;
      }, {});
    },
    noteContent(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const val = el.value;
      mutate('修改注释内容', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        t.content = val;
        delete t.text;
      }, {});
    },
    responds(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const list = el.value.split(',').map((x) => x.trim()).filter(Boolean);
      mutate('修改 responds_to', (f) => {
        const t = nodeOf(node.id);
        if (t) t.responds_to = list;
      }, {});
    },
    verifies(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const list = el.value.split(',').map((x) => x.trim()).filter(Boolean);
      mutate('修改 verifies', (f) => {
        const t = nodeOf(node.id);
        if (t) t.verifies = list;
      }, {});
    },
    gateKind(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const kind = el.value.trim();
      mutate('修改门禁', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        if (kind) t.gate = { kind, inputs: (t.gate && t.gate.inputs) || t.verifies || [] };
        else delete t.gate;
      }, {});
    },
  };

  function handlePortInput(el, nodeId) {
    const node = nodeId ? nodeOf(nodeId) : editor.node();
    if (!node) return;
    const kind = el.dataset.port;
    const idx = Number(el.dataset.idx);
    const k = el.dataset.k;
    if (!kind || Number.isNaN(idx) || !k || k === 'id') return;
    const val = el.value;
    mutate('修改端口', (f) => {
      const t = nodeOf(node.id);
      const list = t && (kind === 'in' ? t.inputs : t.outputs);
      const p = list && list[idx];
      if (p) p[k] = val;
    }, {});
  }

  const changeHandlers = {
    nodeId(el) {
      const node = editor.node();
      if (!node) return;
      const oldId = node.id;
      const newId = el.value.trim();
      if (!newId || newId === oldId) {
        el.value = oldId;
        return;
      }
      if ((editor.flow.nodes || []).some((n) => n.id === newId)) {
        toast('节点 ID 已存在：' + newId, 'bad');
        el.value = oldId;
        return;
      }
      try {
        editor.renameNodeId(oldId, newId);
      } catch (err) {
        toast(err.message || String(err), 'bad');
        el.value = oldId;
      }
    },
    nodeType(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value;
      const ok = mutate('修改节点类型', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        const oldType = t.type || 'agent_stage';
        const oldTarget = t.target;
        if (oldType === 'note') unlinkNoteNode(t, f);
        t.type = val;
        ensureNodeTypeDefaults(t, f);
        if (t.type === 'note' && t.note_mode === 'inject_prompt') syncNoteTargetLink(t, f, oldTarget);
      }, {});
      if (ok) {
        view.tab = 'basic';
        render();
      }
    },
    mode(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value;
      mutate('修改节点模式', (f) => {
        const t = nodeOf(node.id);
        if (t) t.mode = val;
      }, {});
    },
    worktree(el) {
      const node = editor.node();
      if (!node) return;
      const val = !!el.checked;
      mutate('修改 worktree 隔离', (f) => {
        const t = nodeOf(node.id);
        if (t) t.worktree = val;
      }, {});
    },
    mustFix(el) {
      const node = editor.node();
      if (!node) return;
      const val = !!el.checked;
      mutate('修改 must_fix 评审', (f) => {
        const t = nodeOf(node.id);
        if (t) t.must_fix = val;
      }, {});
    },
    poolParticipants() {
      render();
    },
    poolChair(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value;
      mutate('修改讨论池 chair', (f) => {
        const t = nodeOf(node.id);
        if (t) t.chair = val;
      }, {});
    },
    poolFirstRound(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value;
      mutate('修改 first_round', (f) => {
        const t = nodeOf(node.id);
        if (t) t.first_round = val;
      }, {});
    },
    poolSync(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value;
      mutate('修改 sync', (f) => {
        const t = nodeOf(node.id);
        if (t) t.sync = val;
      }, {});
    },
    validatorInline(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const rawText = el.value.trim();
      if (!rawText) {
        mutate('清空 schema_inline', (f) => {
          const t = nodeOf(node.id);
          if (t) delete t.schema_inline;
        }, {});
        setJsonHint('#inspInlineHint', '已清空 schema_inline。', true);
        return;
      }
      try {
        const parsed = JSON.parse(rawText);
        if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
          mutate('修改 schema_inline', (f) => {
            const t = nodeOf(node.id);
            if (t) t.schema_inline = parsed;
          }, {});
          setJsonHint('#inspInlineHint', '已解析并写入 schema_inline。', true);
        } else {
          setJsonHint('#inspInlineHint', 'schema_inline 必须是 JSON 对象（不能是数组或标量），未写入。', false);
        }
      } catch (err) {
        setJsonHint('#inspInlineHint', 'JSON 非法，未写入：' + err.message, false);
      }
    },
    validatorDataOut(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value || null;
      mutate('修改 data_output', (f) => {
        const t = nodeOf(node.id);
        if (t) t.data_output = val;
      }, {});
    },
    validatorReportOut(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value || null;
      mutate('修改 report_output', (f) => {
        const t = nodeOf(node.id);
        if (t) t.report_output = val;
      }, {});
    },
    noteMode(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value;
      mutate('修改注释模式', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        const oldTarget = t.target;
        t.note_mode = val;
        if (t.note_mode !== 'inject_prompt') syncNoteTargetLink(t, f, oldTarget);
        else if (t.target) syncNoteTargetLink(t, f, oldTarget);
      }, {});
      render();
    },
    notePosition(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value;
      mutate('修改注入位置', (f) => {
        const t = nodeOf(node.id);
        if (t) t.inject_position = val;
      }, {});
    },
    noteAttached(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value || null;
      mutate('修改挂靠节点', (f) => {
        const t = nodeOf(node.id);
        if (t) t.attached_to = val;
      }, {});
    },
    noteTarget(el) {
      const node = editor.node();
      if (!node) return;
      const val = el.value;
      mutate('修改注入目标', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        const oldTarget = t.target;
        t.target = val;
        syncNoteTargetLink(t, f, oldTarget);
      }, {});
    },
    noteConditionKind(el) {
      const node = editor.node();
      if (!node) return;
      const kind = el.value;
      mutate('修改注入条件', (f) => {
        const t = nodeOf(node.id);
        if (!t) return;
        if (kind === 'always' || kind === 'never') t.condition = kind;
        else t.condition = { from: '', path: '', op: 'eq', value: null };
      }, {});
      render();
    },
    noteConditionJson(el, nodeId) {
      const node = nodeId ? nodeOf(nodeId) : editor.node();
      if (!node) return;
      const rawText = el.value.trim();
      if (!rawText) {
        setJsonHint('#inspCondHint', '条件 JSON 为空，保持原条件不变。', false);
        return;
      }
      try {
        const parsed = JSON.parse(rawText);
        if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
          mutate('修改注入条件', (f) => {
            const t = nodeOf(node.id);
            if (t) t.condition = parsed;
          }, {});
          setJsonHint('#inspCondHint', '已解析并写入条件。', true);
        } else {
          setJsonHint('#inspCondHint', '条件必须是 JSON 对象，未写入。', false);
        }
      } catch (err) {
        setJsonHint('#inspCondHint', 'JSON 非法，未写入：' + err.message, false);
      }
    },
  };

  // ------------------------------------------------------------ 文本编辑会话
  // 文本类输入按编辑会话提交：首次输入启动 400ms 防抖，后续输入只更新待提交值；
  // 失焦/change、切换节点、⌘S / ⌘Enter（window 捕获先于保存/运行快捷键）与 cleanup 时立即 flush。
  const TEXT_DEBOUNCE_MS = 400;
  const TEXT_FKEYS = new Set([
    'nodeTitle', 'role', 'promptTemplate', 'systemFile', 'poolParticipants',
    'poolStopConverge', 'validatorSchema', 'noteContent', 'responds', 'verifies', 'gateKind',
  ]);
  let textSession = null;

  function previewTextField(el) {
    const fkey = el.dataset.fkey;
    if (fkey === 'nodeTitle') {
      const node = editor.node();
      if (node) updateTitleDom({ title: el.value, id: node.id });
    } else if (fkey === 'promptTemplate') {
      updateInPlace('#inspVarChips', varsHtml(computedVars(el.value)));
    }
  }

  function fieldCurrentValue(el, node) {
    if (el.dataset.port) {
      const idx = Number(el.dataset.idx);
      const list = el.dataset.port === 'in' ? (node.inputs || []) : (node.outputs || []);
      const p = list[idx];
      return p && p[el.dataset.k] != null ? String(p[el.dataset.k]) : '';
    }
    switch (el.dataset.fkey) {
      case 'nodeTitle': return node.title || '';
      case 'role': return node.role || '';
      case 'promptTemplate': return (node.prompt && node.prompt.template) || '';
      case 'systemFile': return (node.prompt && node.prompt.system_file) || '';
      case 'poolParticipants': return (node.participants || []).join(', ');
      case 'poolStopConverge': return (node.stop && node.stop.converge) || '';
      case 'validatorSchema': return node.schema || '';
      case 'noteContent': return node.content ?? node.text ?? '';
      case 'responds': return (node.responds_to || []).join(', ');
      case 'verifies': return (node.verifies || []).join(', ');
      case 'gateKind': return (node.gate && node.gate.kind) || '';
      default: return '';
    }
  }

  const TRIMMED_TEXT_FKEYS = new Set(['role', 'systemFile', 'validatorSchema', 'poolStopConverge', 'gateKind']);

  function scheduleTextSession(el) {
    const node = editor.node();
    if (!node) return;
    if (textSession && (textSession.el !== el || textSession.nodeId !== node.id)) flushTextSession();
    if (!textSession) {
      textSession = {
        el,
        nodeId: node.id,
        timer: null,
        autoFlush: !el.dataset.json,
      };
    } else {
      textSession.el = el;
    }
    if (textSession.autoFlush) {
      if (textSession.timer) clearTimeout(textSession.timer);
      textSession.timer = setTimeout(() => flushTextSession(), TEXT_DEBOUNCE_MS);
    }
  }

  function cancelTextSession() {
    if (!textSession) return;
    if (textSession.timer) clearTimeout(textSession.timer);
    textSession = null;
  }

  function flushTextSession() {
    if (!textSession) return;
    const s = textSession;
    textSession = null;
    if (s.timer) {
      clearTimeout(s.timer);
      s.timer = null;
    }
    const el = s.el;
    if (!el) return;
    if (!el.dataset.json) {
      const node = nodeOf(s.nodeId);
      if (!node) return;
      const cur = fieldCurrentValue(el, node);
      const next = TRIMMED_TEXT_FKEYS.has(el.dataset.fkey || '') ? el.value.trim() : el.value;
      if (next === cur) return;
    }
    if (el.dataset.port) {
      handlePortInput(el, s.nodeId);
      return;
    }
    if (el.dataset.json) {
      const fn = changeHandlers[el.dataset.fkey];
      if (fn) fn(el, s.nodeId);
      return;
    }
    const fn = inputHandlers[el.dataset.fkey];
    if (fn) fn(el, s.nodeId);
  }

  function onWindowKeyDown(ev) {
    if (!(ev.metaKey || ev.ctrlKey)) return;
    const key = String(ev.key || '').toLowerCase();
    if (key === 's' || key === 'enter') flushTextSession();
  }

  // listen() 的回调约定是 (el, ev)：这里直接拿元素，不要再去 ev.target 上找。
  function onInput(el) {
    if (!el || !container.contains(el)) return;
    if (el.tagName === 'SELECT' || el.type === 'checkbox') return;
    if (el.dataset.port) {
      if (el.dataset.changeOnly) return;
      scheduleTextSession(el);
      return;
    }
    if (el.dataset.changeOnly) return;
    if (el.dataset.json) {
      scheduleTextSession(el);
      // JSON 块只在失焦 / flush 时写入；这里只做即时提示。
      if (el.dataset.json === 'validatorInline') {
        const rawText = el.value.trim();
        if (!rawText) {
          setJsonHint('#inspInlineHint', '将清空 schema_inline（失焦生效）。', null);
          return;
        }
        try {
          const parsed = JSON.parse(rawText);
          const ok = parsed && typeof parsed === 'object' && !Array.isArray(parsed);
          setJsonHint('#inspInlineHint', ok ? 'JSON 合法，失焦后写入。' : 'schema_inline 必须是 JSON 对象。', ok);
        } catch (err) {
          setJsonHint('#inspInlineHint', 'JSON 非法：' + err.message, false);
        }
      } else if (el.dataset.json === 'noteCondition') {
        const rawText = el.value.trim();
        if (!rawText) {
          setJsonHint('#inspCondHint', '条件 JSON 为空。', null);
          return;
        }
        try {
          const parsed = JSON.parse(rawText);
          const ok = parsed && typeof parsed === 'object' && !Array.isArray(parsed);
          setJsonHint('#inspCondHint', ok ? 'JSON 合法，失焦后写入。' : '条件必须是 JSON 对象。', ok);
        } catch (err) {
          setJsonHint('#inspCondHint', 'JSON 非法：' + err.message, false);
        }
      }
      return;
    }
    const fkey = el.dataset.fkey;
    if (TEXT_FKEYS.has(fkey)) {
      previewTextField(el);
      scheduleTextSession(el);
      return;
    }
    const fn = inputHandlers[fkey];
    if (fn) fn(el);
  }

  function onChange(el) {
    if (!el || !container.contains(el)) return;
    if (textSession && textSession.el === el) {
      const fkey = el.dataset.fkey;
      flushTextSession();
      if (fkey === 'poolParticipants') render();
      return;
    }
    if (textSession) flushTextSession();
    if (el.dataset.port) {
      const node = editor.node();
      if (!node) return;
      const kind = el.dataset.port;
      const idx = Number(el.dataset.idx);
      const k = el.dataset.k;
      if (kind === 'in' && k === 'from') {
        const val = el.value || null;
        mutate('修改输入来源', (f) => {
          const t = nodeOf(node.id);
          const p = t && t.inputs && t.inputs[idx];
          if (p) p.from = val;
        }, {});
        return;
      }
      if (k === 'type') {
        const val = el.value;
        mutate('修改端口类型', (f) => {
          const t = nodeOf(node.id);
          const list = t && (kind === 'in' ? t.inputs : t.outputs);
          const p = list && list[idx];
          if (p) p.type = val;
        }, {});
        return;
      }
      if (k === 'required') {
        const val = !!el.checked;
        mutate('修改端口必填', (f) => {
          const t = nodeOf(node.id);
          const list = t && (kind === 'in' ? t.inputs : t.outputs);
          const p = list && list[idx];
          if (p) p.required = val;
        }, {});
        return;
      }
      if (k === 'id') {
        const oldId = (kind === 'in' ? (node.inputs || []) : (node.outputs || []))[idx]?.id || '';
        const newId = el.value.trim();
        if (!newId || newId === oldId) {
          el.value = oldId;
          return;
        }
        const siblings = kind === 'in' ? (node.inputs || []) : (node.outputs || []);
        if (siblings.some((p, i) => i !== idx && p.id === newId)) {
          toast('端口 ID 已存在：' + newId, 'bad');
          el.value = oldId;
          return;
        }
        const ok = mutate('重命名端口', (f) => {
          const t = nodeOf(node.id);
          const list = t && (kind === 'in' ? t.inputs : t.outputs);
          const p = list && list[idx];
          if (!p) return;
          p.id = newId;
          if (kind === 'out' && oldId) renamePortRefs(f, node.id, oldId, newId);
          if (t.type === 'json_validator') {
            if (kind === 'out') {
              if (t.data_output === oldId) t.data_output = newId;
              if (t.report_output === oldId) t.report_output = newId;
            }
          }
        }, {});
        if (ok) render();
        return;
      }
      if (k === 'schema') {
        const val = el.value.trim();
        mutate('修改 Schema 路径', (f) => {
          const t = nodeOf(node.id);
          const p = t && t.outputs && t.outputs[idx];
          if (p) p.schema = val;
        }, {});
        return;
      }
    }
    if (el.tagName === 'SELECT' || el.type === 'checkbox' || el.dataset.changeOnly || el.dataset.json) {
      // 让 dispatch 统一处理
    }
    const fn = changeHandlers[el.dataset.fkey];
    if (fn) fn(el);
  }

  function onEditorChange(payload) {
    if (view.skipChange) return;
    cancelTextSession();
    if (payload && payload.saved) return; // saved 单独处理，避免重复重绘
    render();
  }

  function onEditorSelect() {
    flushTextSession();
    const cur = editor.selectedId;
    if (cur !== view.lastNodeId) {
      view.lastNodeId = cur;
      view.tab = 'basic';
    }
    render();
  }

  function onEditorSaved() {
    render();
  }

  function onEditorBinding() {
    render();
  }

  window.addEventListener('keydown', onWindowKeyDown, true);

  const offs = [
    acts(container, clickHandlers, 'click'),
    listen(container, 'input', '[data-port], [data-fkey]', onInput),
    listen(container, 'change', '[data-port], [data-fkey]', onChange),
    bindCopy(container),
    editor.on('select', onEditorSelect),
    editor.on('change', onEditorChange),
    editor.on('saved', onEditorSaved),
    editor.on('binding', onEditorBinding),
  ];

  view.lastNodeId = editor.selectedId;
  render();

  return function unmountInspector() {
    window.removeEventListener('keydown', onWindowKeyDown, true);
    flushTextSession();
    offs.forEach((off) => {
      try {
        if (typeof off === 'function') off();
      } catch (_) {
        /* 忽略 */
      }
    });
    container.innerHTML = '';
  };
}

export default mountInspector;
