// 画布 v2：滚轮平移、⌘/Ctrl+滚轮缩放、拖空白处平移、Shift+拖框选、端口拖线、撤销重做、
// 复制粘贴、方向键微移、网格吸附、小地图、适应窗口、按依赖自动排布。
// 所有修改都经 editor 提交，因此全部可撤销。
import { html, acts } from '../core/dom.js';
import { icon } from '../core/icons.js';
import { on as onBus } from '../core/bus.js';
import { bindKey } from '../core/keys.js';
import { registerCommands } from '../core/palette.js';
import { openModal, toast } from '../core/ui.js';
import { esc, mentionsId } from '../core/format.js';

const NODE_W = 248;
const GRID = 8;
const MIN_SCALE = 0.25;
const MAX_SCALE = 2;
const NUL = '\u0000';

export const NODE_TYPES = [
  { type: 'agent_stage', label: 'Agent 阶段', cls: 'agent', ico: 'bot', desc: '一个角色跑一个阶段，产出文件或 JSON' },
  { type: 'discussion_pool', label: '讨论池', cls: 'pool', ico: 'message-square', desc: '多个角色轮流发言，产出共识' },
  { type: 'json_validator', label: 'JSON 校验器', cls: 'validator', ico: 'check', desc: '按 Schema 校验上游 JSON，不合格就拦下' },
  { type: 'note', label: '注释 / 条件注入', cls: 'note', ico: 'book', desc: '给某个阶段追加提示词，或只是画布上的说明' },
  { type: 'human', label: '人类拍板', cls: 'human', ico: 'user', desc: '流程停下来，等人类在运行控制台里决定' },
];
const TYPE_MAP = new Map(NODE_TYPES.map((t) => [t.type, t]));
const MODE = { plan: '先出计划', readonly: '只读', edit: '可改文件' };
const NOTE_MODE = { floating: '浮动注释', attach: '附着节点', inject_prompt: '注入提示词' };

const clamp = (value, lo, hi) => Math.max(lo, Math.min(hi, value));
const snapTo = (value) => Math.round(value / GRID) * GRID;
const clone = (value) => JSON.parse(JSON.stringify(value));

function pathD(a, b) {
  const dx = Math.max(36, Math.abs(b.x - a.x) * 0.5);
  return 'M' + a.x + ' ' + a.y + ' C' + (a.x + dx) + ' ' + a.y + ' ' + (b.x - dx) + ' ' + b.y + ' ' + b.x + ' ' + b.y;
}

export function mountCanvas(container, editor, opts = {}) {
  const scope = opts.scope || 'workflows';
  const cleanups = [];
  const track = (fn) => {
    if (typeof fn === 'function') cleanups.push(fn);
    return fn;
  };

  container.innerHTML = String(html`
    <div class="cv">
      <div class="cv-viewport" tabindex="0" aria-label="工作流画布">
        <div class="cv-world">
          <svg class="cv-edges" width="2" height="2" aria-hidden="true">
            <defs>
              <marker id="cvArrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                <path class="cv-arrow" d="M0 0 10 5 0 10z"></path>
              </marker>
              <marker id="cvArrowSel" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                <path class="cv-arrow sel" d="M0 0 10 5 0 10z"></path>
              </marker>
            </defs>
            <g class="cv-edge-list"></g>
            <path class="cv-edge tmp" style="display:none"></path>
          </svg>
          <div class="cv-nodes"></div>
        </div>
        <div class="cv-band" hidden></div>
        <div class="cv-tools" role="toolbar" aria-label="画布工具">
          <button type="button" class="icon-btn" data-act="add" title="添加节点（n）" aria-label="添加节点">${icon('plus', 15)}</button>
          <span class="v-divider"></span>
          <button type="button" class="icon-btn" data-act="zoom-out" title="缩小（-）" aria-label="缩小">${icon('zoom-out', 15)}</button>
          <button type="button" class="cv-zoom" data-act="zoom-reset" title="回到 100%（1）">100%</button>
          <button type="button" class="icon-btn" data-act="zoom-in" title="放大（=）" aria-label="放大">${icon('zoom-in', 15)}</button>
          <span class="v-divider"></span>
          <button type="button" class="icon-btn" data-act="fit" title="适应窗口（0）" aria-label="适应窗口">${icon('maximize', 15)}</button>
          <button type="button" class="icon-btn" data-act="layout" title="按依赖自动排布" aria-label="自动排布">${icon('layout', 15)}</button>
          <button type="button" class="icon-btn active" data-act="snap" title="网格吸附" aria-label="网格吸附">${icon('target', 15)}</button>
          <button type="button" class="icon-btn active" data-act="mini" title="小地图" aria-label="小地图">${icon('layers', 15)}</button>
        </div>
        <div class="cv-mini" hidden title="小地图：点击或拖动定位">
          <div class="cv-mini-world"></div>
          <div class="cv-mini-view"></div>
        </div>
        <div class="cv-empty" hidden>
          <div class="empty">
            <div class="empty-ico">${icon('workflow', 20)}</div>
            <div class="empty-title">画布还是空的</div>
            <div class="empty-sub">先加一个 Agent 阶段，再把它的输出端口拖到下一个节点的输入端口上。</div>
            <div class="empty-actions"><button type="button" class="btn btn-primary btn-sm" data-act="add-first">${icon('plus', 13)}添加第一个节点</button></div>
          </div>
        </div>
        <div class="cv-hint">滚轮平移 · ⌘/Ctrl+滚轮缩放 · 拖空白处平移 · Shift+拖框选 · 拖端口连线 · 双击空白添加节点</div>
      </div>
    </div>`);

  const viewport = container.querySelector('.cv-viewport');
  const world = container.querySelector('.cv-world');
  const nodesEl = container.querySelector('.cv-nodes');
  const edgeList = container.querySelector('.cv-edge-list');
  const tmpPath = container.querySelector('.cv-edge.tmp');
  const bandEl = container.querySelector('.cv-band');
  const miniEl = container.querySelector('.cv-mini');
  const miniWorld = container.querySelector('.cv-mini-world');
  const miniView = container.querySelector('.cv-mini-view');
  const emptyEl = container.querySelector('.cv-empty');
  const zoomBtn = container.querySelector('.cv-zoom');
  const snapBtn = container.querySelector('[data-act="snap"]');
  const miniBtn = container.querySelector('[data-act="mini"]');

  const view = { x: 48, y: 48, scale: 1 };
  const selection = new Set();
  const nodeEls = new Map();
  const nodeSizes = new Map();
  const portEls = new Map();
  let selectedEdge = null;
  let clipboard = [];
  let pasteCount = 0;
  let snap = true;
  let miniOn = true;
  let miniState = null;
  let gesture = null;
  let spaceDown = false;
  let muteSelect = false;
  let worldRect = null;

  const selectFromCanvas = (id) => {
    muteSelect = true;
    try {
      editor.select(id);
    } finally {
      muteSelect = false;
    }
  };

  // ------------------------------------------------------------ 渲染
  function issueMap() {
    const map = new Map();
    const findings = (editor.detail && editor.detail.validation && editor.detail.validation.findings) || [];
    const ids = editor.nodes().map((n) => n.id);
    for (const finding of findings) {
      const level = String(finding.level || '').toUpperCase();
      if (level !== 'ERROR' && level !== 'WARNING') continue;
      const message = String(finding.message || '');
      for (const id of ids) {
        if (!mentionsId(message, id)) continue;
        if (level === 'ERROR' || !map.has(id)) map.set(id, level === 'ERROR' ? 'bad' : 'warn');
      }
    }
    return map;
  }

  function nodeTags(node) {
    const tags = [];
    if (node.type === 'agent_stage') {
      if (node.role) tags.push({ text: node.role, cls: 'role' });
      if (node.mode) tags.push({ text: MODE[node.mode] || node.mode });
      const bound = editor.roleBinding ? editor.roleBinding(node.role) : null;
      if (bound && bound.harness) tags.push({ text: bound.harness + (bound.model ? ' · ' + bound.model : ''), cls: 'bind' });
      if (node.worktree) tags.push({ text: '独立工作树' });
      if (node.must_fix) tags.push({ text: 'mustFix', cls: 'warn' });
    } else if (node.type === 'discussion_pool') {
      tags.push({ text: ((node.participants || []).length || 0) + ' 位参与者' });
      if (node.rounds) tags.push({ text: node.rounds + ' 轮' });
      if (node.chair) tags.push({ text: '主持 ' + node.chair, cls: 'role' });
    } else if (node.type === 'json_validator') {
      tags.push({ text: node.strict ? '严格模式' : '宽松模式' });
      tags.push(node.schema || node.schema_inline ? { text: '有 Schema' } : { text: '缺 Schema', cls: 'warn' });
    } else if (node.type === 'note') {
      tags.push({ text: NOTE_MODE[node.note_mode] || node.note_mode || '浮动注释' });
      if (node.condition && node.condition !== 'always') tags.push({ text: '条件注入' });
    } else if (node.type === 'human') {
      tags.push({ text: '等待人类拍板', cls: 'human' });
    }
    return tags;
  }

  function portHtml(node, dir, port, linkedOut) {
    const linked = dir === 'in' ? !!port.from : linkedOut.has(node.id + '.' + port.id);
    const type = port.type || '';
    const title = (dir === 'in' ? '输入端口 ' : '输出端口 ') + port.id + (type ? '（' + type + '）' : '') +
      (dir === 'in' && port.from ? ' · 来自 ' + port.from : '') + (dir === 'in' && port.required ? ' · 必需' : '');
    const dot = html`<i class="cv-dot"></i>`;
    return html`
      <div class="cv-port ${dir}${type ? ' t-' + type : ''}${linked ? ' linked' : ''}" data-node="${node.id}" data-dir="${dir}" data-port="${port.id}" title="${title}">
        ${dir === 'in' ? dot : ''}
        <span class="cv-port-id">${port.id}</span>
        ${type ? html`<span class="cv-port-type">${type}</span>` : ''}
        ${dir === 'out' ? dot : ''}
      </div>`;
  }

  function nodeHtml(node, linkedOut, issue) {
    const pos = editor.positions[node.id] || { x: 0, y: 0 };
    const meta = TYPE_MAP.get(node.type) || NODE_TYPES[0];
    const tags = nodeTags(node);
    const inputs = node.inputs || [];
    const outputs = node.outputs || [];
    const hasPorts = inputs.length || outputs.length;
    return html`
      <article class="cv-node cv-${meta.cls}${selection.has(node.id) ? ' selected' : ''}${issue ? ' has-' + issue : ''}" data-id="${node.id}" style="left:${pos.x}px;top:${pos.y}px">
        <header class="cv-node-head">
          <span class="cv-node-ico">${icon(meta.ico, 14)}</span>
          <span class="cv-node-titles">
            <span class="cv-node-title" title="${node.title || node.id}">${node.title || node.id}</span>
            <span class="cv-node-sub">${meta.label}</span>
          </span>
        </header>
        ${tags.length ? html`<div class="cv-node-tags">${tags.map((t) => html`<span class="cv-tag${t.cls ? ' ' + t.cls : ''}">${t.text}</span>`)}</div>` : ''}
        ${node.type === 'note' && node.content ? html`<div class="cv-node-text">${node.content}</div>` : ''}
        ${node.type === 'human' ? html`<div class="cv-node-text">运行到这里会暂停，等你在运行控制台里拍板。</div>` : ''}
        ${hasPorts
          ? html`
              <div class="cv-ports">
                <div class="cv-col in">${inputs.map((port) => portHtml(node, 'in', port, linkedOut))}</div>
                <div class="cv-col out">${outputs.map((port) => portHtml(node, 'out', port, linkedOut))}</div>
              </div>`
          : ''}
        <footer class="cv-node-foot">
          <span class="mono truncate">${node.id}</span>
          ${issue ? html`<span class="cv-issue ${issue}">${issue === 'bad' ? '校验错误' : '有警告'}</span>` : ''}
        </footer>
      </article>`;
  }

  function edgeItems() {
    const out = [];
    for (const node of editor.nodes()) {
      for (const port of node.inputs || []) {
        if (!port.from) continue;
        const from = String(port.from);
        out.push({ key: from + '|' + node.id + '.' + port.id, from, toNode: node.id, toPort: port.id });
      }
    }
    return out;
  }

  function refItems() {
    const out = [];
    for (const node of editor.nodes()) {
      const target = node.type === 'note' ? node.target || node.attached_to : '';
      if (target && editor.nodeById(target)) out.push({ fromNode: node.id, toNode: target, label: '注入' });
      for (const ref of node.responds_to || []) {
        const id = String(ref).split('.')[0];
        if (editor.nodeById(id)) out.push({ fromNode: node.id, toNode: id, label: '回应' });
      }
      for (const ref of node.verifies || []) {
        const id = String(ref).split('.')[0];
        if (editor.nodeById(id)) out.push({ fromNode: node.id, toNode: id, label: '验证' });
      }
    }
    return out;
  }

  function renderNodes() {
    const nodes = editor.nodes();
    const ids = new Set(nodes.map((n) => n.id));
    for (const id of [...selection]) if (!ids.has(id)) selection.delete(id);
    if (selectedEdge && !edgeItems().some((e) => e.key === selectedEdge.key)) selectedEdge = null;
    const linkedOut = new Set();
    for (const node of nodes) for (const port of node.inputs || []) if (port.from) linkedOut.add(String(port.from));
    const issues = issueMap();
    nodesEl.innerHTML = String(html`${nodes.map((node) => nodeHtml(node, linkedOut, issues.get(node.id)))}`);
    nodeEls.clear();
    portEls.clear();
    nodeSizes.clear();
    for (const el of nodesEl.querySelectorAll('.cv-node')) {
      nodeEls.set(el.dataset.id, el);
      nodeSizes.set(el.dataset.id, { w: el.offsetWidth || NODE_W, h: el.offsetHeight || 140 });
    }
    for (const dot of nodesEl.querySelectorAll('.cv-port .cv-dot')) {
      const port = dot.parentElement;
      portEls.set(port.dataset.node + NUL + port.dataset.dir + NUL + port.dataset.port, dot);
    }
    emptyEl.hidden = nodes.length > 0;
    drawEdges();
    updateMini();
  }

  function portPoint(nodeId, dir, portId) {
    const dot = portEls.get(nodeId + NUL + dir + NUL + portId);
    if (!dot || !worldRect) return null;
    const r = dot.getBoundingClientRect();
    return { x: (r.left + r.width / 2 - worldRect.left) / view.scale, y: (r.top + r.height / 2 - worldRect.top) / view.scale };
  }

  function nodeBox(id) {
    const p = editor.positions[id] || { x: 0, y: 0 };
    const s = nodeSizes.get(id) || { w: NODE_W, h: 140 };
    return { x: p.x, y: p.y, w: s.w, h: s.h };
  }

  function drawEdges() {
    worldRect = world.getBoundingClientRect();
    let out = '';
    for (const edge of edgeItems()) {
      const cut = edge.from.lastIndexOf('.');
      const srcNode = edge.from.slice(0, cut);
      const srcPort = edge.from.slice(cut + 1);
      const a = portPoint(srcNode, 'out', srcPort);
      const b = portPoint(edge.toNode, 'in', edge.toPort);
      if (!a || !b) continue;
      const selected = !!selectedEdge && selectedEdge.key === edge.key;
      const d = pathD(a, b);
      out +=
        '<g class="cv-edge-g' + (selected ? ' selected' : '') + '" data-edge="' + esc(edge.key) + '">' +
        '<path class="cv-edge-hit" d="' + d + '"></path>' +
        '<path class="cv-edge" d="' + d + '" marker-end="url(#' + (selected ? 'cvArrowSel' : 'cvArrow') + ')"></path></g>';
    }
    for (const ref of refItems()) {
      const from = nodeBox(ref.fromNode);
      const to = nodeBox(ref.toNode);
      const forward = to.x >= from.x;
      const a = { x: forward ? from.x + from.w : from.x, y: from.y + Math.min(40, from.h / 2) };
      const b = { x: forward ? to.x : to.x + to.w, y: to.y + Math.min(40, to.h / 2) };
      out += '<path class="cv-ref" d="' + pathD(a, b) + '"><title>' + esc(ref.label + '：' + ref.fromNode + ' → ' + ref.toNode) + '</title></path>';
    }
    edgeList.innerHTML = out;
  }

  function syncSelection() {
    for (const el of nodesEl.querySelectorAll('.cv-node')) el.classList.toggle('selected', selection.has(el.dataset.id));
    for (const g of edgeList.querySelectorAll('.cv-edge-g')) {
      g.classList.toggle('selected', !!selectedEdge && g.dataset.edge === selectedEdge.key);
    }
    updateMini();
  }

  // ------------------------------------------------------------ 视图变换
  function applyView() {
    world.style.transform = 'translate(' + view.x + 'px,' + view.y + 'px) scale(' + view.scale + ')';
    // 端口坐标靠 worldRect 换算，平移缩放后必须立刻刷新，否则拖线起点会错位。
    worldRect = world.getBoundingClientRect();
    const cell = GRID * 4 * view.scale;
    viewport.style.backgroundSize = cell + 'px ' + cell + 'px';
    viewport.style.backgroundPosition = view.x + 'px ' + view.y + 'px';
    zoomBtn.textContent = Math.round(view.scale * 100) + '%';
    updateMiniViewport();
  }

  function zoomAt(clientX, clientY, next) {
    const scale = clamp(next, MIN_SCALE, MAX_SCALE);
    const r = viewport.getBoundingClientRect();
    const px = clientX - r.left;
    const py = clientY - r.top;
    const wx = (px - view.x) / view.scale;
    const wy = (py - view.y) / view.scale;
    view.scale = scale;
    view.x = px - wx * scale;
    view.y = py - wy * scale;
    applyView();
  }

  function zoomBy(factor) {
    const r = viewport.getBoundingClientRect();
    zoomAt(r.left + r.width / 2, r.top + r.height / 2, view.scale * factor);
  }

  function bounds() {
    const nodes = editor.nodes();
    if (!nodes.length) return null;
    let x0 = Infinity;
    let y0 = Infinity;
    let x1 = -Infinity;
    let y1 = -Infinity;
    for (const node of nodes) {
      const b = nodeBox(node.id);
      x0 = Math.min(x0, b.x);
      y0 = Math.min(y0, b.y);
      x1 = Math.max(x1, b.x + b.w);
      y1 = Math.max(y1, b.y + b.h);
    }
    return { x: x0, y: y0, w: Math.max(1, x1 - x0), h: Math.max(1, y1 - y0) };
  }

  function fitView(pad = 56) {
    const r = viewport.getBoundingClientRect();
    if (r.width < 40 || r.height < 40) return;
    const b = bounds();
    if (!b) {
      view.x = 48;
      view.y = 48;
      view.scale = 1;
      applyView();
      return;
    }
    const scale = clamp(Math.min((r.width - pad * 2) / b.w, (r.height - pad * 2) / b.h), MIN_SCALE, 1.15);
    view.scale = scale;
    view.x = (r.width - b.w * scale) / 2 - b.x * scale;
    view.y = (r.height - b.h * scale) / 2 - b.y * scale;
    applyView();
  }

  function focusNode(id) {
    if (!editor.positions[id]) return;
    const r = viewport.getBoundingClientRect();
    if (r.width < 40) return;
    const b = nodeBox(id);
    const left = view.x + b.x * view.scale;
    const top = view.y + b.y * view.scale;
    const right = left + b.w * view.scale;
    const bottom = top + b.h * view.scale;
    const margin = 56;
    let dx = 0;
    let dy = 0;
    if (left < margin) dx = margin - left;
    else if (right > r.width - margin) dx = r.width - margin - right;
    if (top < margin) dy = margin - top;
    else if (bottom > r.height - margin) dy = r.height - margin - bottom;
    if (dx || dy) {
      view.x += dx;
      view.y += dy;
      applyView();
    }
  }

  // ------------------------------------------------------------ 小地图
  function updateMini() {
    if (!miniOn) return;
    const b = bounds() || { x: 0, y: 0, w: 600, h: 400 };
    const pad = 140;
    const bw = b.w + pad * 2;
    const bh = b.h + pad * 2;
    const k = Math.min(168 / bw, 100 / bh);
    miniState = { k, ox: b.x - pad, oy: b.y - pad };
    miniWorld.style.width = Math.round(bw * k) + 'px';
    miniWorld.style.height = Math.round(bh * k) + 'px';
    let out = '';
    for (const node of editor.nodes()) {
      const box = nodeBox(node.id);
      const meta = TYPE_MAP.get(node.type) || NODE_TYPES[0];
      out +=
        '<i class="cv-mini-node cv-' + meta.cls + (selection.has(node.id) ? ' selected' : '') + '" style="left:' +
        Math.round((box.x - miniState.ox) * k) + 'px;top:' + Math.round((box.y - miniState.oy) * k) + 'px;width:' +
        Math.max(4, Math.round(box.w * k)) + 'px;height:' + Math.max(3, Math.round(box.h * k)) + 'px"></i>';
    }
    miniWorld.innerHTML = out;
    updateMiniViewport();
  }

  function updateMiniViewport() {
    if (!miniOn || !miniState) return;
    const r = viewport.getBoundingClientRect();
    const vx = -view.x / view.scale;
    const vy = -view.y / view.scale;
    const vw = r.width / view.scale;
    const vh = r.height / view.scale;
    miniView.style.left = Math.round((vx - miniState.ox) * miniState.k) + 'px';
    miniView.style.top = Math.round((vy - miniState.oy) * miniState.k) + 'px';
    miniView.style.width = Math.round(vw * miniState.k) + 'px';
    miniView.style.height = Math.round(vh * miniState.k) + 'px';
  }

  function miniJump(ev) {
    if (!miniState) return;
    const r = miniEl.getBoundingClientRect();
    const wx = (ev.clientX - r.left) / miniState.k + miniState.ox;
    const wy = (ev.clientY - r.top) / miniState.k + miniState.oy;
    const vr = viewport.getBoundingClientRect();
    view.x = vr.width / 2 - wx * view.scale;
    view.y = vr.height / 2 - wy * view.scale;
    applyView();
  }

  // ------------------------------------------------------------ 编辑动作
  function addNode(type, worldPos) {
    const r = viewport.getBoundingClientRect();
    const pos = worldPos || {
      x: (r.width / 2 - view.x) / view.scale - NODE_W / 2,
      y: (r.height / 2 - view.y) / view.scale - 80,
    };
    const id = editor.addNode(type, { x: snapTo(pos.x), y: snapTo(pos.y) });
    selection.clear();
    selection.add(id);
    syncSelection();
    focusNode(id);
    return id;
  }

  function openAddMenu(worldPos) {
    openModal({
      kicker: '添加节点',
      title: '添加节点',
      body: html`
        <div class="cv-add-list">
          ${NODE_TYPES.map((t) => html`
            <button type="button" class="cv-add-item" data-act="add" data-type="${t.type}">
              <span class="cv-add-ico cv-${t.cls}">${icon(t.ico, 15)}</span>
              <span class="cv-add-main">
                <span class="cv-add-title">${t.label}</span>
                <span class="cv-add-desc">${t.desc}</span>
              </span>
            </button>`)}
        </div>`,
      onMount: (api) => {
        acts(api.body, {
          add: (el) => {
            api.close();
            addNode(el.dataset.type, worldPos);
          },
        });
      },
    });
  }

  function deleteSelection() {
    if (selectedEdge) {
      const edge = selectedEdge;
      selectedEdge = null;
      editor.connect(edge.toNode, edge.toPort, null);
      drawEdges();
      return;
    }
    if (!selection.size) return;
    const ids = [...selection];
    selection.clear();
    editor.deleteNodes(ids);
    toast(ids.length > 1 ? '已删除 ' + ids.length + ' 个节点，按 ⌘Z 可撤销' : '已删除节点，按 ⌘Z 可撤销');
  }

  function duplicateSelection() {
    const ids = [...selection];
    if (!ids.length) return;
    const created = editor.duplicateNodes(ids);
    selection.clear();
    for (const id of created) selection.add(id);
    syncSelection();
  }

  function copySelection() {
    const ids = [...selection];
    if (!ids.length) return;
    clipboard = ids
      .map((id) => ({ node: editor.nodeById(id), pos: editor.positions[id] }))
      .filter((item) => item.node)
      .map((item) => ({ node: clone(item.node), pos: { x: item.pos.x, y: item.pos.y } }));
    pasteCount = 0;
    toast('已复制 ' + clipboard.length + ' 个节点');
  }

  function pasteClipboard() {
    if (!clipboard.length) return;
    pasteCount += 1;
    const offset = 28 * pasteCount;
    const created = [];
    editor.commit((flow, positions) => {
      const existing = new Set(flow.nodes.map((n) => n.id));
      const idMap = new Map();
      const copies = [];
      for (const item of clipboard) {
        let n = 1;
        let newId = item.node.id + '_copy' + n;
        while (existing.has(newId)) {
          n += 1;
          newId = item.node.id + '_copy' + n;
        }
        existing.add(newId);
        idMap.set(item.node.id, newId);
        const copy = clone(item.node);
        copy.id = newId;
        copy.title = (copy.title || newId) + ' 副本';
        (copy.outputs || []).forEach((port) => {
          if (port.path) port.path = String(port.path).replace(item.node.id, newId);
        });
        // 注入关系两端必须一致：复制出来的目标节点先清空，下面按本次粘贴集合重新登记。
        if (Array.isArray(copy.injected_notes)) copy.injected_notes = [];
        copies.push(copy);
        created.push(newId);
      }
      for (const copy of copies) {
        flow.nodes.push(copy);
        const item = clipboard.find((x) => idMap.get(x.node.id) === copy.id);
        const pos = item ? item.pos : { x: 60, y: 60 };
        positions[copy.id] = { x: snapTo(pos.x + offset), y: snapTo(pos.y + offset) };
      }
      // 注释指向的目标若也在本次粘贴里，就改指向新副本；否则沿用原目标并登记进它的 injected_notes。
      for (const copy of copies) {
        if (copy.type !== 'note') continue;
        if (copy.target) {
          const targetId = idMap.get(copy.target) || copy.target;
          copy.target = targetId;
          if (copy.note_mode === 'inject_prompt') {
            const target = flow.nodes.find((x) => x.id === targetId);
            if (target) {
              target.injected_notes = target.injected_notes || [];
              if (!target.injected_notes.includes(copy.id)) target.injected_notes.push(copy.id);
            }
          }
        }
        if (copy.attached_to) copy.attached_to = idMap.get(copy.attached_to) || copy.attached_to;
      }
      const alive = new Set(flow.nodes.map((n) => n.id));
      for (const node of flow.nodes) {
        (node.inputs || []).forEach((port) => {
          if (port.from && !alive.has(String(port.from).split('.')[0])) port.from = null;
        });
      }
    }, '粘贴节点');
    selection.clear();
    for (const id of created) selection.add(id);
    if (created.length) selectFromCanvas(created[0]);
    syncSelection();
  }

  function nudge(dx, dy) {
    if (!selection.size) return;
    // 拖动还没收尾时先收尾，否则新的手势快照会覆盖旧快照，撤销栈丢一步。
    if (gesture) onPointerUp();
    if (!selection.size) return;
    editor.beginGesture();
    for (const id of selection) {
      const p = editor.positions[id] || { x: 0, y: 0 };
      const x = p.x + dx * GRID;
      const y = p.y + dy * GRID;
      editor.setNodePosition(id, x, y);
      const el = nodeEls.get(id);
      if (el) {
        el.style.left = x + 'px';
        el.style.top = y + 'px';
      }
    }
    drawEdges();
    updateMini();
    editor.endGesture('微移节点');
  }

  function cycle(step) {
    const nodes = editor.nodes();
    if (!nodes.length) return;
    const index = nodes.findIndex((n) => n.id === editor.selectedId);
    // 没有选中节点时，j 取第一个、k 取最后一个，而不是落到倒数第二个。
    const next = index < 0
      ? nodes[step > 0 ? 0 : nodes.length - 1]
      : nodes[(index + step + nodes.length) % nodes.length];
    selection.clear();
    selection.add(next.id);
    selectFromCanvas(next.id);
    syncSelection();
    focusNode(next.id);
  }

  function autoLayout() {
    const nodes = editor.nodes();
    if (!nodes.length) return;
    const byId = new Map(nodes.map((n) => [n.id, n]));
    const depth = new Map();
    const visiting = new Set();
    const depthOf = (id) => {
      if (depth.has(id)) return depth.get(id);
      if (visiting.has(id)) return 0;
      visiting.add(id);
      let value = 0;
      const node = byId.get(id);
      for (const port of (node && node.inputs) || []) {
        if (!port.from) continue;
        const src = String(port.from).split('.')[0];
        if (byId.has(src)) value = Math.max(value, depthOf(src) + 1);
      }
      visiting.delete(id);
      depth.set(id, value);
      return value;
    };
    nodes.forEach((n) => depthOf(n.id));
    const columns = new Map();
    for (const node of nodes) {
      const d = depth.get(node.id) || 0;
      if (!columns.has(d)) columns.set(d, []);
      columns.get(d).push(node);
    }
    const order = [...columns.keys()].sort((a, b) => a - b);
    editor.commit((flow, positions) => {
      order.forEach((d, columnIndex) => {
        let y = 60;
        for (const node of columns.get(d)) {
          const h = (nodeSizes.get(node.id) || { h: 150 }).h;
          positions[node.id] = { x: 60 + columnIndex * (NODE_W + 72), y: Math.round(y) };
          y += h + 32;
        }
      });
    }, '自动排布');
    fitView();
  }

  // ------------------------------------------------------------ 指针交互
  function setHover(el) {
    if (gesture && gesture.hover === el) return;
    if (gesture && gesture.hover) gesture.hover.classList.remove('drop');
    if (gesture) gesture.hover = el;
    if (el) el.classList.add('drop');
  }

  function compatible(from, portEl) {
    if (!portEl) return false;
    const dir = portEl.dataset.dir;
    if (dir === from.dir) return false;
    if (portEl.dataset.node === from.node) return false;
    return true;
  }

  function onPointerDown(ev) {
    if (ev.button !== 0 && ev.button !== 1) return;
    if (ev.target.closest('.cv-tools, .cv-mini, .cv-empty')) return;
    ev.preventDefault();
    viewport.focus({ preventScroll: true });
    const portEl = ev.target.closest('.cv-port');
    const edgeEl = ev.target.closest('.cv-edge-g');
    const nodeEl = ev.target.closest('.cv-node');

    if (ev.button === 1 || spaceDown) {
      gesture = { kind: 'pan', x0: ev.clientX, y0: ev.clientY, vx: view.x, vy: view.y, moved: false };
      viewport.classList.add('panning');
      return;
    }
    if (portEl) {
      const from = { node: portEl.dataset.node, dir: portEl.dataset.dir, port: portEl.dataset.port };
      const start = portPoint(from.node, from.dir, from.port);
      if (!start) return;
      gesture = { kind: 'connect', from, start, hover: null };
      tmpPath.style.display = '';
      tmpPath.setAttribute('d', pathD(start, start));
      return;
    }
    if (edgeEl) {
      const key = edgeEl.dataset.edge;
      const item = edgeItems().find((e) => e.key === key) || null;
      selectedEdge = item;
      drawEdges();
      return;
    }
    if (nodeEl) {
      const id = nodeEl.dataset.id;
      const additive = ev.shiftKey || ev.metaKey || ev.ctrlKey;
      if (additive) {
        if (selection.has(id)) {
          selection.delete(id);
          selectFromCanvas([...selection][0] || null);
          syncSelection();
          return;
        }
        selection.add(id);
        selectFromCanvas(id);
        syncSelection();
      } else if (!selection.has(id)) {
        selection.clear();
        selection.add(id);
        selectFromCanvas(id);
        syncSelection();
      } else {
        selectFromCanvas(id);
      }
      const orig = {};
      for (const sid of selection) orig[sid] = { x: (editor.positions[sid] || { x: 0 }).x, y: (editor.positions[sid] || { y: 0 }).y };
      editor.beginGesture();
      gesture = { kind: 'drag', x0: ev.clientX, y0: ev.clientY, orig, moved: false };
      for (const el of nodesEl.querySelectorAll('.cv-node')) el.classList.toggle('dragging', selection.has(el.dataset.id));
      return;
    }
    if (ev.shiftKey) {
      const r = viewport.getBoundingClientRect();
      gesture = { kind: 'band', x0: ev.clientX - r.left, y0: ev.clientY - r.top, x1: ev.clientX - r.left, y1: ev.clientY - r.top };
      bandEl.hidden = false;
      bandEl.style.left = gesture.x0 + 'px';
      bandEl.style.top = gesture.y0 + 'px';
      bandEl.style.width = '0px';
      bandEl.style.height = '0px';
      return;
    }
    gesture = { kind: 'pan', x0: ev.clientX, y0: ev.clientY, vx: view.x, vy: view.y, moved: false };
    viewport.classList.add('panning');
  }

  function onPointerMove(ev) {
    const g = gesture;
    if (!g) return;
    if (g.kind === 'pan') {
      const dx = ev.clientX - g.x0;
      const dy = ev.clientY - g.y0;
      if (!g.moved && Math.hypot(dx, dy) < 3) return;
      g.moved = true;
      view.x = g.vx + dx;
      view.y = g.vy + dy;
      applyView();
    } else if (g.kind === 'drag') {
      if (!g.moved && Math.hypot(ev.clientX - g.x0, ev.clientY - g.y0) < 3) return;
      g.moved = true;
      const dx = (ev.clientX - g.x0) / view.scale;
      const dy = (ev.clientY - g.y0) / view.scale;
      for (const id of Object.keys(g.orig)) {
        const o = g.orig[id];
        const x = snap ? snapTo(o.x + dx) : Math.round(o.x + dx);
        const y = snap ? snapTo(o.y + dy) : Math.round(o.y + dy);
        editor.setNodePosition(id, x, y);
        const el = nodeEls.get(id);
        if (el) {
          el.style.left = x + 'px';
          el.style.top = y + 'px';
        }
      }
      drawEdges();
      updateMini();
    } else if (g.kind === 'connect') {
      const r = world.getBoundingClientRect();
      const point = { x: (ev.clientX - r.left) / view.scale, y: (ev.clientY - r.top) / view.scale };
      tmpPath.setAttribute('d', pathD(g.start, point));
      const portEl = ev.target && ev.target.closest ? ev.target.closest('.cv-port') : null;
      setHover(compatible(g.from, portEl) ? portEl : null);
    } else if (g.kind === 'band') {
      const r = viewport.getBoundingClientRect();
      g.x1 = ev.clientX - r.left;
      g.y1 = ev.clientY - r.top;
      const x0 = Math.min(g.x0, g.x1);
      const y0 = Math.min(g.y0, g.y1);
      const x1 = Math.max(g.x0, g.x1);
      const y1 = Math.max(g.y0, g.y1);
      bandEl.style.left = x0 + 'px';
      bandEl.style.top = y0 + 'px';
      bandEl.style.width = x1 - x0 + 'px';
      bandEl.style.height = y1 - y0 + 'px';
      for (const node of editor.nodes()) {
        const b = nodeBox(node.id);
        const left = view.x + b.x * view.scale;
        const top = view.y + b.y * view.scale;
        const hit = left + b.w * view.scale >= x0 && left <= x1 && top + b.h * view.scale >= y0 && top <= y1;
        const el = nodeEls.get(node.id);
        if (el) el.classList.toggle('selected', hit);
      }
    }
  }

  function finishConnect(from, targetEl) {
    const to = { node: targetEl.dataset.node, dir: targetEl.dataset.dir, port: targetEl.dataset.port };
    const out = from.dir === 'out' ? from : to;
    const inp = from.dir === 'in' ? from : to;
    if (out.node === inp.node) {
      toast('不能把节点连到自己', 'warn');
      return;
    }
    const src = editor.nodeById(out.node);
    const dst = editor.nodeById(inp.node);
    const outPort = ((src && src.outputs) || []).find((p) => p.id === out.port);
    const inPort = ((dst && dst.inputs) || []).find((p) => p.id === inp.port);
    if (!outPort || !inPort) return;
    if (outPort.type && inPort.type && outPort.type !== inPort.type) {
      toast('端口类型不同：' + outPort.type + ' → ' + inPort.type + '，请确认上游产物格式对得上', 'warn');
    }
    editor.connect(inp.node, inp.port, out.node + '.' + out.port);
  }

  function onPointerUp() {
    const g = gesture;
    gesture = null;
    if (!g) return;
    if (g.kind === 'pan') {
      viewport.classList.remove('panning');
      if (!g.moved) {
        selection.clear();
        selectedEdge = null;
        selectFromCanvas(null);
        syncSelection();
        drawEdges();
      }
    } else if (g.kind === 'drag') {
      for (const el of nodesEl.querySelectorAll('.cv-node.dragging')) el.classList.remove('dragging');
      editor.endGesture('移动节点');
    } else if (g.kind === 'connect') {
      tmpPath.style.display = 'none';
      const hover = g.hover;
      if (hover) hover.classList.remove('drop');
      if (hover) finishConnect(g.from, hover);
    } else if (g.kind === 'band') {
      bandEl.hidden = true;
      const x0 = Math.min(g.x0, g.x1);
      const y0 = Math.min(g.y0, g.y1);
      const x1 = Math.max(g.x0, g.x1);
      const y1 = Math.max(g.y0, g.y1);
      const ids = [];
      for (const node of editor.nodes()) {
        const b = nodeBox(node.id);
        const left = view.x + b.x * view.scale;
        const top = view.y + b.y * view.scale;
        if (left + b.w * view.scale >= x0 && left <= x1 && top + b.h * view.scale >= y0 && top <= y1) ids.push(node.id);
      }
      selection.clear();
      for (const id of ids) selection.add(id);
      selectFromCanvas(ids[0] || null);
      syncSelection();
    }
  }

  function cancelGesture() {
    const g = gesture;
    gesture = null;
    if (!g) return false;
    if (g.kind === 'pan') viewport.classList.remove('panning');
    else if (g.kind === 'connect') {
      tmpPath.style.display = 'none';
      if (g.hover) g.hover.classList.remove('drop');
    } else if (g.kind === 'band') {
      bandEl.hidden = true;
      syncSelection();
    } else if (g.kind === 'drag') {
      for (const id of Object.keys(g.orig)) {
        editor.setNodePosition(id, g.orig[id].x, g.orig[id].y);
        const el = nodeEls.get(id);
        if (el) {
          el.style.left = g.orig[id].x + 'px';
          el.style.top = g.orig[id].y + 'px';
        }
      }
      for (const el of nodesEl.querySelectorAll('.cv-node.dragging')) el.classList.remove('dragging');
      drawEdges();
      editor.endGesture();
    }
    return true;
  }

  function onWheel(ev) {
    ev.preventDefault();
    if (ev.ctrlKey || ev.metaKey) {
      zoomAt(ev.clientX, ev.clientY, view.scale * Math.exp(-ev.deltaY * 0.0025));
    } else {
      view.x -= ev.deltaX;
      view.y -= ev.deltaY;
      applyView();
    }
  }

  // ------------------------------------------------------------ 绑定
  // 指针被系统打断（pointercancel）或窗口失焦时收尾手势，否则拖动会卡在半路。
  function onPointerCancel() {
    cancelGesture();
  }
  function onWindowBlur() {
    spaceDown = false;
    miniDrag = false;
    cancelGesture();
  }
  const onKeyUp = (ev) => {
    if (ev.key === ' ') spaceDown = false;
  };
  const onMiniMove = (ev) => {
    if (miniDrag) miniJump(ev);
  };
  const onMiniUp = () => {
    miniDrag = false;
  };

  viewport.addEventListener('pointerdown', onPointerDown);
  window.addEventListener('pointermove', onPointerMove);
  window.addEventListener('pointerup', onPointerUp);
  window.addEventListener('pointercancel', onPointerCancel);
  window.addEventListener('blur', onWindowBlur);
  viewport.addEventListener('wheel', onWheel, { passive: false });
  viewport.addEventListener('dblclick', (ev) => {
    if (ev.target.closest('.cv-node, .cv-tools, .cv-mini, .cv-empty')) return;
    const r = world.getBoundingClientRect();
    openAddMenu({ x: (ev.clientX - r.left) / view.scale - NODE_W / 2, y: (ev.clientY - r.top) / view.scale - 20 });
  });
  window.addEventListener('keyup', onKeyUp);

  let miniDrag = false;
  miniEl.addEventListener('pointerdown', (ev) => {
    miniDrag = true;
    miniJump(ev);
  });
  window.addEventListener('pointermove', onMiniMove);
  window.addEventListener('pointerup', onMiniUp);

  // 画布卸载时把挂在 window 上的监听全部摘掉，避免旧画布继续响应。
  track(() => {
    window.removeEventListener('pointermove', onPointerMove);
    window.removeEventListener('pointerup', onPointerUp);
    window.removeEventListener('pointercancel', onPointerCancel);
    window.removeEventListener('blur', onWindowBlur);
    window.removeEventListener('keyup', onKeyUp);
    window.removeEventListener('pointermove', onMiniMove);
    window.removeEventListener('pointerup', onMiniUp);
  });

  track(acts(viewport, {
    add: () => openAddMenu(),
    'add-first': () => openAddMenu(),
    'zoom-in': () => zoomBy(1.2),
    'zoom-out': () => zoomBy(1 / 1.2),
    'zoom-reset': () => {
      const r = viewport.getBoundingClientRect();
      zoomAt(r.left + r.width / 2, r.top + r.height / 2, 1);
    },
    fit: () => fitView(),
    layout: autoLayout,
    snap: () => {
      snap = !snap;
      snapBtn.classList.toggle('active', snap);
      toast(snap ? '网格吸附已开启' : '网格吸附已关闭');
    },
    mini: () => {
      miniOn = !miniOn;
      miniEl.hidden = !miniOn;
      miniBtn.classList.toggle('active', miniOn);
      if (miniOn) updateMini();
    },
  }));

  const key = (combo, handler, description) => track(bindKey(combo, handler, { scope, description, group: '画布' }));
  key('delete', deleteSelection, '删除选中的节点或连线');
  key('backspace', deleteSelection, '');
  key('mod+z', () => {
    const label = editor.undo();
    if (label) toast('已撤销：' + label);
  }, '撤销');
  key('mod+shift+z', () => {
    const label = editor.redo();
    if (label) toast('已重做：' + label);
  }, '重做');
  key('mod+y', () => editor.redo(), '');
  key('mod+d', duplicateSelection, '复制选中节点');
  key('mod+c', copySelection, '复制');
  key('mod+v', pasteClipboard, '粘贴');
  key('mod+a', () => {
    selection.clear();
    for (const node of editor.nodes()) selection.add(node.id);
    syncSelection();
  }, '全选节点');
  key('arrowleft', () => nudge(-1, 0), '微移选中节点');
  key('arrowright', () => nudge(1, 0), '');
  key('arrowup', () => nudge(0, -1), '');
  key('arrowdown', () => nudge(0, 1), '');
  key('shift+arrowleft', () => nudge(-5, 0), '大步微移（Shift+方向键）');
  key('shift+arrowright', () => nudge(5, 0), '');
  key('shift+arrowup', () => nudge(0, -5), '');
  key('shift+arrowdown', () => nudge(0, 5), '');
  key('=', () => zoomBy(1.2), '放大画布');
  key('-', () => zoomBy(1 / 1.2), '缩小画布');
  key('0', () => fitView(), '适应窗口');
  key('1', () => {
    const r = viewport.getBoundingClientRect();
    zoomAt(r.left + r.width / 2, r.top + r.height / 2, 1);
  }, '');
  key('n', () => openAddMenu(), '添加节点');
  key('j', () => cycle(1), '选中下一个节点');
  key('k', () => cycle(-1), '选中上一个节点');
  key('space', () => {
    spaceDown = true;
  }, '按住空格拖动画布');

  track(onBus('keys:escape', () => {
    if (cancelGesture()) return;
    if (selection.size || selectedEdge) {
      selection.clear();
      selectedEdge = null;
      selectFromCanvas(null);
      syncSelection();
      drawEdges();
    }
  }));

  track(registerCommands(() => {
    const cmds = NODE_TYPES.map((t) => ({
      id: 'canvas:add:' + t.type,
      title: '画布：添加' + t.label,
      hint: t.desc,
      group: '画布',
      icon: t.ico,
      keywords: ['add', 'node', t.type, '添加', '节点'],
      run: () => addNode(t.type),
    }));
    cmds.push(
      { id: 'canvas:layout', title: '画布：按依赖自动排布', group: '画布', icon: 'layout', keywords: ['layout', '排布', '整理'], run: autoLayout },
      { id: 'canvas:fit', title: '画布：适应窗口', group: '画布', icon: 'maximize', keys: '0', keywords: ['fit', '适应'], run: () => fitView() },
      { id: 'canvas:undo', title: '画布：撤销', group: '画布', icon: 'undo', keywords: ['undo', '撤销'], when: () => editor.canUndo(), run: () => editor.undo() },
      { id: 'canvas:redo', title: '画布：重做', group: '画布', icon: 'redo', keywords: ['redo', '重做'], when: () => editor.canRedo(), run: () => editor.redo() }
    );
    for (const node of editor.nodes()) {
      cmds.push({
        id: 'canvas:node:' + node.id,
        title: '画布：选中节点「' + (node.title || node.id) + '」',
        hint: node.id,
        group: '画布节点',
        icon: 'circle-dot',
        keywords: [node.id, node.type],
        run: () => {
          selection.clear();
          selection.add(node.id);
          selectFromCanvas(node.id);
          syncSelection();
          focusNode(node.id);
        },
      });
    }
    return cmds;
  }));

  track(editor.on('change', renderNodes));
  track(editor.on('saved', renderNodes));
  track(editor.on('binding', renderNodes));
  track(editor.on('select', (id) => {
    if (muteSelect) return;
    selection.clear();
    if (id) selection.add(id);
    syncSelection();
    if (id) focusNode(id);
  }));

  if (typeof ResizeObserver === 'function') {
    const ro = new ResizeObserver(() => updateMiniViewport());
    ro.observe(viewport);
    track(() => ro.disconnect());
  }

  miniEl.hidden = !miniOn;
  renderNodes();
  applyView();
  const firstFrame = requestAnimationFrame(() => {
    renderNodes();
    fitView();
    // 图很大时不适合缩到看不清：停在可读的缩放上，并把镜头对准当前选中的节点。
    if (view.scale < 0.45) {
      const r = viewport.getBoundingClientRect();
      zoomAt(r.left + r.width / 2, r.top + r.height / 2, 0.85);
      if (editor.selectedId) focusNode(editor.selectedId);
    }
  });
  track(() => cancelAnimationFrame(firstFrame));

  return () => {
    for (const fn of cleanups.splice(0)) {
      try {
        fn();
      } catch (err) {
        console.error('[canvas cleanup]', err);
      }
    }
  };
}
