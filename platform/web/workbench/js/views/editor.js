// 编辑器模型：工作流详情的可编辑状态、撤销重做、保存/校验/导出/复制、角色与文件编辑。
// 画布、属性面板、绑定栏都只通过这里的方法读写 flow，保证一切修改可撤销。
import { post, put, del } from '../core/api.js';
import { html, acts, listen } from '../core/dom.js';
import { icon } from '../core/icons.js';
import { esc, shortId } from '../core/format.js';
import { openModal, openDrawer, confirmDialog, toast, busy } from '../core/ui.js';
import { callout, copyable, kv, bindCopy } from '../core/parts.js';
import { navigate } from '../core/router.js';

const NEEDS = ['prompt', 'forms', 'readonly', 'edit', 'plan', 'resume'];
const TYPE_PREFIX = {
  agent_stage: 'n_stage_', discussion_pool: 'n_pool_', json_validator: 'n_validator_',
  note: 'n_note_', human: 'n_human_',
};

const clone = (value) => {
  try {
    return structuredClone(value);
  } catch (_) {
    return JSON.parse(JSON.stringify(value));
  }
};

export function defaultNodeForType(type, flow, n, id) {
  const roles = Object.keys(flow.roles || {});
  const role = roles[0] || 'worker';
  if (!flow.roles) flow.roles = {};
  if (!flow.roles[role]) flow.roles[role] = { needs: ['prompt', 'forms'] };
  if (type === 'discussion_pool') {
    const parts = roles.slice(0, 3);
    if (!parts.length) parts.push(role);
    return {
      id, type, title: '讨论池 ' + n, participants: parts, chair: parts[0], rounds: 3,
      first_round: 'parallel_independent', sync: 'round_robin', stale_after_seq: 20, stale_after_s: 180,
      budget_tokens_per_turn: 60000, stop: { max_rounds: 3, converge: 'no_new_disagreement' },
      inputs: [],
      outputs: [{ id: 'consensus', type: 'json', label: '共识', path: 'discussion/' + id + '-consensus.json', required: true }],
    };
  }
  if (type === 'json_validator') {
    return {
      id, type, title: 'JSON 输出校验器 ' + n, schema: '', strict: true,
      inputs: [{ id: 'data', type: 'json', label: '待校验 JSON', from: null, required: true }],
      outputs: [
        { id: 'validated', type: 'json', label: '已校验 JSON', path: 'validated/' + id + '.json', required: true },
        { id: 'report', type: 'json', label: '校验报告', path: 'validated/' + id + '.report.json', required: true },
      ],
      data_output: 'validated', report_output: 'report',
    };
  }
  if (type === 'note') {
    const agent = (flow.nodes || []).find((x) => x.type === 'agent_stage');
    return {
      id, type, title: '注释 / 条件注入 ' + n,
      note_mode: agent ? 'inject_prompt' : 'floating', content: '',
      target: agent ? agent.id : '', condition: 'always', inject_position: 'append',
    };
  }
  if (type === 'human') return { id, type, title: '人类拍板 ' + n, inputs: [], outputs: [] };
  return {
    id, type: 'agent_stage', title: '新阶段 ' + n, role, mode: 'readonly', worktree: false,
    prompt: { template: '请基于输入完成本阶段任务：\n\n{{ input.brief }}', variables: ['input.brief'] },
    inputs: [{ id: 'brief', type: 'text', label: '输入', from: null }],
    outputs: [{ id: 'out', type: 'file', label: '产物', path: id + '.md', required: true }],
    timeout_s: 900,
  };
}

export function createEditor(detail, boot = {}) {
  const id = detail.id;
  const flow = detail.flow || { nodes: [], roles: {} };
  const meta = detail.meta || {};
  const files = detail.files || {};
  meta.ui = meta.ui || {};
  const positions = meta.ui.positions || (meta.ui.positions = {});
  const topics = new Map();
  const history = { undo: [], redo: [] };
  let selectedId = (flow.nodes[0] || {}).id || null;
  // 内容状态用「状态号」标识：每次修改产生新状态号，撤销/重做回到旧状态号。
  // 未保存状态由「当前状态号 !== 已保存状态号」推导，撤销回保存点不再误报。
  let stateId = 0;
  let stateSeq = 0;
  let savedStateId = 0;
  let saveSeq = 0;
  let saveChain = Promise.resolve();
  const isDirty = () => stateId !== savedStateId;
  let gestureSnap = null;
  let bindings = boot.bindings || [];
  let catalog = boot.catalog || { harnesses: [], providers: [] };

  const snapshot = () => ({ flow: clone(flow), positions: clone(positions), files: clone(files) });
  function restore(snap) {
    for (const key of Object.keys(flow)) delete flow[key];
    Object.assign(flow, snap.flow);
    for (const key of Object.keys(positions)) delete positions[key];
    Object.assign(positions, snap.positions);
    for (const key of Object.keys(files)) delete files[key];
    Object.assign(files, snap.files);
  }
  function fire(topic, payload) {
    const set = topics.get(topic);
    if (!set) return;
    for (const fn of [...set]) {
      try {
        fn(payload);
      } catch (err) {
        console.error('[editor]', topic, err);
      }
    }
  }
  function on(topic, fn) {
    if (!topics.has(topic)) topics.set(topic, new Set());
    topics.get(topic).add(fn);
    return () => topics.get(topic)?.delete(fn);
  }
  function ensurePositions() {
    (flow.nodes || []).forEach((node, index) => {
      if (!positions[node.id]) {
        positions[node.id] = { x: 60 + (index % 3) * 300, y: 60 + Math.floor(index / 3) * 210 };
      }
    });
  }
  function fixSelection() {
    if (selectedId && !(flow.nodes || []).some((n) => n.id === selectedId)) {
      selectedId = (flow.nodes[0] || {}).id || null;
    }
  }

  // ------------------------------------------------------------ 修改入口
  function commit(mutator, label = '修改') {
    const before = snapshot();
    try {
      mutator(flow, positions, files);
    } catch (err) {
      restore(before);
      throw err;
    }
    history.undo.push({ snap: before, label, prev: stateId });
    if (history.undo.length > 120) history.undo.shift();
    history.redo.length = 0;
    stateId = ++stateSeq;
    ensurePositions();
    fixSelection();
    fire('change', { label });
    fire('history');
  }
  function undo() {
    const item = history.undo.pop();
    if (!item) return null;
    history.redo.push({ snap: snapshot(), label: item.label, prev: item.prev, next: stateId });
    restore(item.snap);
    stateId = item.prev;
    fixSelection();
    fire('change', { label: '撤销：' + item.label, undo: true });
    fire('select', selectedId);
    fire('history');
    return item.label;
  }
  function redo() {
    const item = history.redo.pop();
    if (!item) return null;
    history.undo.push({ snap: snapshot(), label: item.label, prev: stateId });
    restore(item.snap);
    stateId = item.next;
    fixSelection();
    fire('change', { label: '重做：' + item.label, redo: true });
    fire('select', selectedId);
    fire('history');
    return item.label;
  }

  // 连续手势（拖动、键盘微移）：beginGesture 记快照，endGesture 收尾入撤销栈。
  function beginGesture() {
    gestureSnap = snapshot();
  }
  function endGesture(label = '移动节点') {
    if (!gestureSnap) return false;
    const before = gestureSnap;
    gestureSnap = null;
    if (JSON.stringify(before.positions) === JSON.stringify(positions)) return false;
    history.undo.push({ snap: before, label, prev: stateId });
    if (history.undo.length > 120) history.undo.shift();
    history.redo.length = 0;
    stateId = ++stateSeq;
    fire('change', { label });
    fire('history');
    return true;
  }

  // ------------------------------------------------------------ 节点操作
  function nodeById(nodeId) {
    return (flow.nodes || []).find((n) => n.id === nodeId) || null;
  }
  function select(nodeId) {
    const next = nodeId && nodeById(nodeId) ? nodeId : null;
    if (next === selectedId) return;
    selectedId = next;
    fire('select', selectedId);
  }
  function uniqueId(prefix) {
    const existing = new Set((flow.nodes || []).map((n) => n.id));
    let n = 1;
    while (existing.has(prefix + n)) n += 1;
    return prefix + n;
  }
  function addNode(type = 'agent_stage', pos = null) {
    const nodeId = uniqueId(TYPE_PREFIX[type] || 'n_node_');
    commit((f, p) => {
      f.nodes = f.nodes || [];
      const n = f.nodes.filter((x) => String(x.id).startsWith(TYPE_PREFIX[type] || 'n_node_')).length + 1;
      const node = defaultNodeForType(type, f, n, nodeId);
      f.nodes.push(node);
      if (type === 'note' && node.note_mode === 'inject_prompt' && node.target) {
        const target = f.nodes.find((x) => x.id === node.target);
        if (target) {
          target.injected_notes = target.injected_notes || [];
          if (!target.injected_notes.includes(nodeId)) target.injected_notes.push(nodeId);
        }
      }
      const index = f.nodes.length - 1;
      p[nodeId] = pos || { x: 60 + (index % 3) * 300, y: 60 + Math.floor(index / 3) * 210 };
    }, '添加节点');
    selectedId = nodeId;
    fire('select', selectedId);
    return nodeId;
  }
  function deleteNodes(ids) {
    const targets = new Set(ids);
    if (!targets.size) return;
    commit((f, p) => {
      f.nodes = (f.nodes || []).filter((n) => !targets.has(n.id));
      const prefix = (nodeId) => nodeId + '.';
      for (const node of f.nodes) {
        (node.inputs || []).forEach((port) => {
          if (typeof port.from === 'string' && targets.has(port.from.split('.')[0])) port.from = null;
        });
        ['responds_to', 'verifies'].forEach((key) => {
          if (Array.isArray(node[key])) node[key] = node[key].filter((ref) => !targets.has(String(ref).split('.')[0]));
        });
        if (node.gate && Array.isArray(node.gate.inputs)) {
          node.gate.inputs = node.gate.inputs.filter((ref) => !targets.has(String(ref).split('.')[0]));
        }
        if (targets.has(node.target)) {
          node.target = '';
          if (node.type === 'note' && node.note_mode === 'inject_prompt') node.note_mode = 'floating';
        }
        if (targets.has(node.attached_to)) node.attached_to = '';
        if (node.condition && typeof node.condition === 'object' && typeof node.condition.from === 'string') {
          if (targets.has(node.condition.from.split('.')[0])) node.condition = 'always';
        }
        if (Array.isArray(node.injected_notes)) {
          node.injected_notes = node.injected_notes.filter((x) => !targets.has(x));
        }
      }
      for (const nodeId of targets) delete p[nodeId];
    }, targets.size > 1 ? '删除 ' + targets.size + ' 个节点' : '删除节点');
    fixSelection();
    fire('select', selectedId);
  }
  function duplicateNodes(ids) {
    const created = [];
    commit((f, p) => {
      const existing = new Set(f.nodes.map((n) => n.id));
      const idMap = new Map();
      const copies = [];
      for (const nodeId of ids) {
        const source = f.nodes.find((n) => n.id === nodeId);
        if (!source) continue;
        let n = 1;
        while (existing.has(source.id + '_copy' + n)) n += 1;
        const newId = source.id + '_copy' + n;
        existing.add(newId);
        idMap.set(source.id, newId);
        const copy = clone(source);
        copy.id = newId;
        copy.title = (source.title || source.id) + ' 副本';
        (copy.outputs || []).forEach((port) => {
          if (port.path) port.path = String(port.path).replace(source.id, newId);
        });
        // 注入关系两端必须一致：复制出来的目标节点先清空，下面按本次复制集合重新登记。
        if (Array.isArray(copy.injected_notes)) copy.injected_notes = [];
        copies.push(copy);
        f.nodes.push(copy);
        const base = p[source.id] || { x: 60, y: 60 };
        p[newId] = { x: base.x + 36, y: base.y + 36 };
        created.push(newId);
      }
      // 注释指向的目标若也在本次复制里，就改指向新副本；否则沿用原目标并登记进它的 injected_notes。
      for (const copy of copies) {
        if (copy.type !== 'note') continue;
        if (copy.target) {
          const targetId = idMap.get(copy.target) || copy.target;
          copy.target = targetId;
          if (copy.note_mode === 'inject_prompt') {
            const target = f.nodes.find((x) => x.id === targetId);
            if (target) {
              target.injected_notes = target.injected_notes || [];
              if (!target.injected_notes.includes(copy.id)) target.injected_notes.push(copy.id);
            }
          }
        }
        if (copy.attached_to) copy.attached_to = idMap.get(copy.attached_to) || copy.attached_to;
      }
    }, '复制节点');
    if (created.length) {
      selectedId = created[0];
      fire('select', selectedId);
    }
    return created;
  }
  function renameNodeId(oldId, newId) {
    newId = String(newId || '').trim();
    if (!newId || newId === oldId) return false;
    if (nodeById(newId)) throw new Error('节点 ID 已存在：' + newId);
    const oldRef = oldId + '.';
    const newRef = newId + '.';
    commit((f, p) => {
      for (const node of f.nodes) {
        if (node.id === oldId) node.id = newId;
        (node.inputs || []).forEach((port) => {
          if (typeof port.from === 'string' && port.from.startsWith(oldRef)) port.from = newRef + port.from.slice(oldRef.length);
        });
        ['responds_to', 'verifies'].forEach((key) => {
          if (Array.isArray(node[key])) {
            node[key] = node[key].map((ref) => (String(ref).startsWith(oldRef) ? newRef + String(ref).slice(oldRef.length) : ref));
          }
        });
        if (node.gate && Array.isArray(node.gate.inputs)) {
          node.gate.inputs = node.gate.inputs.map((ref) => (String(ref).startsWith(oldRef) ? newRef + String(ref).slice(oldRef.length) : ref));
        }
        if (node.target === oldId) node.target = newId;
        if (node.attached_to === oldId) node.attached_to = newId;
        if (node.condition && typeof node.condition === 'object' && typeof node.condition.from === 'string' && node.condition.from.startsWith(oldRef)) {
          node.condition.from = newRef + node.condition.from.slice(oldRef.length);
        }
        if (Array.isArray(node.injected_notes)) {
          node.injected_notes = node.injected_notes.map((x) => (x === oldId ? newId : x));
        }
      }
      if (p[oldId]) {
        p[newId] = p[oldId];
        delete p[oldId];
      }
    }, '重命名节点');
    selectedId = newId;
    fire('select', selectedId);
    return true;
  }
  function connect(inputNodeId, inputPortId, sourceRef) {
    const target = nodeById(inputNodeId);
    const port = (target?.inputs || []).find((x) => x.id === inputPortId);
    if (!port) return false;
    commit((f) => {
      const t = f.nodes.find((n) => n.id === inputNodeId);
      const p = (t.inputs || []).find((x) => x.id === inputPortId);
      p.from = sourceRef || null;
    }, sourceRef ? '连接端口' : '断开端口');
    return true;
  }

  // ------------------------------------------------------------ 落盘
  // 采纳服务端详情。flow / files / meta / positions 一律保持对象身份（外部持有引用），
  // 响应缺少某一段时保留本地内容，避免一次不完整的响应把画布清空。
  function adopt(res) {
    if (!res || typeof res !== 'object') return false;
    for (const key of Object.keys(detail)) delete detail[key];
    Object.assign(detail, res);
    if (res.flow && typeof res.flow === 'object') {
      for (const key of Object.keys(flow)) delete flow[key];
      Object.assign(flow, res.flow);
    }
    if (res.files && typeof res.files === 'object') {
      for (const key of Object.keys(files)) delete files[key];
      Object.assign(files, res.files);
    }
    if (res.meta && typeof res.meta === 'object') {
      const incomingPositions = ((res.meta.ui || {}).positions) || {};
      for (const key of Object.keys(meta)) delete meta[key];
      Object.assign(meta, res.meta);
      for (const key of Object.keys(positions)) delete positions[key];
      Object.assign(positions, incomingPositions);
    }
    meta.ui = meta.ui || {};
    meta.ui.positions = positions;
    detail.meta = meta;
    ensurePositions();
    fixSelection();
    return true;
  }
  // 保存串行化：并发保存按顺序落盘，后一次总是携带最新内容。
  function save(opts = {}) {
    const run = saveChain.then(() => doSave(opts), () => doSave(opts));
    saveChain = run.then(() => {}, () => {});
    return run;
  }
  async function doSave(opts) {
    meta.ui = meta.ui || {};
    meta.ui.positions = positions;
    const revAtStart = stateId;
    const seq = ++saveSeq;
    const payload = { flow: clone(flow), meta: clone(meta), files: clone(files) };
    busy(1);
    try {
      const res = await put('/api/workflows/' + encodeURIComponent(id), payload);
      // 只有「最新一次保存」且「保存期间没有新的本地修改」才采纳服务端结果；
      // 否则保留本地编辑并继续标记未保存，避免保存竞态把刚做的修改冲掉。
      if (seq === saveSeq && stateId === revAtStart) {
        adopt(res);
        savedStateId = stateId;
        fire('change', { label: '保存', saved: true });
        fire('saved', res);
        fire('history');
        if (!opts.silent) {
          const ok = res.validation && res.validation.ok;
          toast(ok ? '已保存，十项校验通过' : '已保存，但有 ' + ((res.validation && res.validation.errors) || 0) + ' 项校验错误', ok ? 'ok' : 'warn');
        }
      } else {
        fire('history');
        if (!opts.silent) toast('已保存，但本地还有新的修改未落盘，请再保存一次', 'warn');
      }
      return res;
    } catch (err) {
      toast(err.message, 'bad', { title: '保存失败' });
      throw err;
    } finally {
      busy(-1);
    }
  }
  async function validate() {
    if (isDirty()) await save({ silent: true });
    const res = await post('/api/workflows/' + encodeURIComponent(id) + '/validate', {});
    detail.validation = res.validation;
    detail.workflow_hash = res.workflow_hash;
    fire('saved', detail);
    toast(res.ok ? '十项校验通过' : '校验失败：' + ((res.validation && res.validation.errors) || 0) + ' 项错误', res.ok ? 'ok' : 'bad');
    return res;
  }
  function exportPkg() {
    return new Promise((resolve) => {
      openModal({
        kicker: '导出分享包',
        title: '导出分享包',
        body: html`
          <div class="form-grid">
            <div class="field span-2">
              <label class="label">导出目录名（可选）</label>
              <input class="input" id="edExportName" placeholder="${id}-share">
            </div>
            <div class="field span-2">
              <label class="check"><input type="checkbox" id="edExportGit">在导出目录里 git init 并打 tag</label>
            </div>
          </div>
          <div class="mt-3">${callout({ toneName: 'info', text: '导出包会剥离 harness、绝对路径与密钥样式串，只保留工作流定义、提示词、Schema 与说明。' })}</div>`,
        actions: [
          { id: 'cancel', label: '取消', kind: 'ghost' },
          {
            id: 'go',
            label: '导出并打包 zip',
            kind: 'primary',
            icon: 'download',
            onClick: async (api) => {
              const name = api.el.querySelector('#edExportName').value.trim();
              const git = api.el.querySelector('#edExportGit').checked;
              if (isDirty()) await save({ silent: true });
              const res = await post('/api/workflows/' + encodeURIComponent(id) + '/export', { name: name || undefined, git });
              toast('分享包已导出', 'ok');
              openDrawer({
                kicker: '已生成分享包',
                title: res.workflow_id || id,
                body: html`
                  ${kv([
                    ['workflow_hash', copyable(res.workflow_hash || '—', shortId(res.workflow_hash || '', 18))],
                    ['文件数 / zip 文件数', (res.files || 0) + ' / ' + (res.zip_files || 0)],
                    ['导出目录', res.export_dir || '—'],
                  ])}
                  <div class="mt-3">${callout({ toneName: 'ok', text: '分享包已通过导出后复核与密钥扫描。' })}</div>
                  <div class="flex gap-2 mt-4">
                    <a class="btn btn-primary btn-sm" href="${res.download_url}" download>${icon('download', 13)}下载 zip</a>
                    <button type="button" class="btn btn-sm" data-act="go-share">到分享页体检</button>
                  </div>`,
                onMount: (api) => {
                  acts(api.body, { 'go-share': () => { api.close(); navigate('/share'); } });
                },
              });
              resolve(res);
            },
          },
        ],
        onClose: () => resolve(null),
      });
    });
  }
  async function duplicate() {
    if (isDirty()) await save({ silent: true });
    const res = await post('/api/workflows/' + encodeURIComponent(id) + '/duplicate', {});
    toast('已复制工作流', 'ok');
    return res;
  }
  async function remove() {
    await del('/api/workflows/' + encodeURIComponent(id));
    savedStateId = stateId;
  }

  // ------------------------------------------------------------ 角色
  function openRolesModal() {
    const body = document.createElement('div');
    const render = () => {
      const roles = Object.entries(flow.roles || {});
      body.innerHTML = String(html`
        <div class="mb-3">${callout({ toneName: 'info', text: '角色的 needs 会与本机能力档案逐项比对。没有实测证据的能力默认被体检拦下，只有显式 allow_unverified 才降级放行。' })}</div>
        <div class="flex-col gap-2">
          ${roles.length
            ? roles.map(([role, spec]) => html`
                <div class="card pad">
                  <div class="flex between">
                    <b class="mono">${role}</b>
                    <button type="button" class="btn btn-xs btn-ghost" data-act="del-role" data-role="${role}">${icon('trash', 12)}删除</button>
                  </div>
                  <div class="chip-row mt-2">
                    ${NEEDS.map((need) => html`
                      <label class="check"><input type="checkbox" data-act="need" data-role="${role}" value="${need}"${((spec && spec.needs) || []).includes(need) ? ' checked' : ''}>${need}</label>`)}
                  </div>
                </div>`)
            : html`<div class="empty pad-sm"><div class="empty-title">还没有角色</div></div>`}
        </div>
        <div class="form-row mt-3">
          <div class="field"><input class="input" id="edNewRole" placeholder="新角色名，例如 analyst"></div>
          <button type="button" class="btn btn-sm" data-act="add-role">${icon('plus', 13)}添加角色</button>
        </div>`);
    };
    render();
    const off = acts(body, {
      'add-role': () => {
        const input = body.querySelector('#edNewRole');
        const name = input.value.trim();
        if (!name) return;
        if (flow.roles && flow.roles[name]) {
          toast('角色已存在：' + name, 'warn');
          return;
        }
        commit((f) => {
          f.roles = f.roles || {};
          f.roles[name] = { needs: ['prompt', 'forms'] };
        }, '添加角色 ' + name);
        render();
      },
      'del-role': async (el) => {
        const role = el.dataset.role;
        const used = (flow.nodes || []).some((n) => n.role === role);
        if (used && !(await confirmDialog({ title: '删除角色 ' + role, message: '仍有节点在使用这个角色，删除后校验会报错。', confirmLabel: '仍然删除', danger: true }))) return;
        commit((f) => {
          delete f.roles[role];
        }, '删除角色 ' + role);
        render();
      },
    });
    const offChange = listen(body, 'change', 'input[data-act="need"]', (el) => {
      const role = el.dataset.role;
      const list = Array.from(body.querySelectorAll('input[data-act="need"][data-role="' + CSS.escape(role) + '"]'))
        .filter((x) => x.checked)
        .map((x) => x.value);
      commit((f) => {
        f.roles[role] = { ...(f.roles[role] || {}), needs: list };
      }, '修改角色能力需求');
    });
    openModal({
      kicker: '角色与能力需求',
      title: '角色与能力需求',
      size: 'lg',
      body,
      actions: [{ id: 'done', label: '完成', kind: 'primary' }],
      onClose: () => {
        off();
        offChange();
      },
    });
  }

  // ------------------------------------------------------------ 包内文件
  function openFileEditor(path, label) {
    const text = files[path] || '';
    openModal({
      kicker: '包内文件',
      title: (label || '文件') + ' · ' + path,
      size: 'lg',
      body: html`
        <div class="field">
          <label class="label">${path}</label>
          <textarea class="textarea mono" id="edFileText" rows="20" spellcheck="false">${text}</textarea>
          <span class="hint">写入后尚未落盘，点画布上方「保存」时一并重算 MANIFEST.sha256.json 并跑十项校验。</span>
        </div>`,
      actions: [
        { id: 'cancel', label: '取消', kind: 'ghost' },
        {
          id: 'save',
          label: '写入文件',
          kind: 'primary',
          icon: 'save',
          onClick: (api) => {
            const value = api.el.querySelector('#edFileText').value;
            if (value === (files[path] || '')) return;
            commit((f, p, fs) => {
              fs[path] = value;
            }, '修改 ' + path);
            toast('文件内容已更新（尚未落盘，点保存生效）');
          },
        },
      ],
    });
  }

  // ------------------------------------------------------------ 绑定
  function chooseBinding() {
    const roles = Object.keys(flow.roles || {});
    const hasAll = (b) => roles.length > 0 && roles.every((r) => b.roles && b.roles[r]);
    const exact = bindings.find((b) => b.id === id || (id === 'multi-agent-mathematical-modeling' && b.id === 'math-modeling'));
    if (exact && hasAll(exact)) return exact.id;
    const covering = bindings.find(hasAll);
    if (covering) return covering.id;
    if (exact) return exact.id;
    return bindings[0] ? bindings[0].id : null;
  }
  let bindingId = chooseBinding();

  ensurePositions();

  return {
    id,
    detail,
    flow,
    meta,
    files,
    positions,
    get selectedId() {
      return selectedId;
    },
    get dirty() {
      return isDirty();
    },
    isDirty,
    get bindingId() {
      return bindingId;
    },
    get bindings() {
      return bindings;
    },
    set bindings(value) {
      bindings = value || [];
      if (!bindings.some((b) => b.id === bindingId)) bindingId = chooseBinding();
      fire('binding');
    },
    get catalog() {
      return catalog;
    },
    set catalog(value) {
      catalog = value || { harnesses: [], providers: [] };
    },
    node: () => (selectedId ? nodeById(selectedId) : null),
    nodeById,
    nodes: () => flow.nodes || [],
    select,
    commit,
    on,
    undo,
    redo,
    canUndo: () => history.undo.length > 0,
    canRedo: () => history.redo.length > 0,
    historyLabel: () => (history.undo.length ? history.undo[history.undo.length - 1].label : ''),
    beginGesture,
    endGesture,
    addNode,
    deleteNode: (nodeId) => deleteNodes([nodeId]),
    deleteNodes,
    duplicateNode: (nodeId) => duplicateNodes([nodeId])[0] || null,
    duplicateNodes,
    renameNodeId,
    connect,
    setNodePosition(nodeId, x, y) {
      positions[nodeId] = { x: Math.round(x), y: Math.round(y) };
    },
    save,
    validate,
    exportPkg,
    duplicate,
    remove,
    openRolesModal,
    openFileEditor,
    setBindingId(value) {
      bindingId = value;
      fire('binding');
    },
    roleBinding(role) {
      const binding = bindings.find((b) => b.id === bindingId);
      return (binding && binding.roles && binding.roles[role]) || null;
    },
    refreshDetail: adopt,
    destroy() {
      topics.clear();
    },
  };
}
