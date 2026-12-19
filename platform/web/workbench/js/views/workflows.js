// 工作流：库（卡片网格、搜索、排序、新建 / 复制 / 删除）与编辑器外壳
// （顶栏、本机绑定条、画布、属性面板、校验面板、离开守卫）。
import { get, post, del } from '../core/api.js';
import { html, acts, listen } from '../core/dom.js';
import { icon } from '../core/icons.js';
import { state, takeIntent, setIntent } from '../core/state.js';
import { on as onBus } from '../core/bus.js';
import { bindKey } from '../core/keys.js';
import { registerCommands } from '../core/palette.js';
import { navigate, setLeaveGuard } from '../core/router.js';
import { openModal, confirmDialog, toast } from '../core/ui.js';
import { callout, emptyState, errorBox, loadingBox, bindCopy } from '../core/parts.js';
import { shortId, fmtRelative, pretty, badge, mentionsId } from '../core/format.js';
import { createEditor } from './editor.js';
import { mountCanvas } from './canvas.js';

const TEMPLATES = [
  { id: 'blank', label: '空白：单阶段可运行模板', desc: '一个 Agent 阶段加一个必需输入，最快跑通' },
  { id: 'plan-review', label: '计划 → 评审', desc: 'plan-then-review 的副本：先出计划，再评审' },
  { id: 'discussion', label: '讨论池 → 评审 → 修复 → 验证', desc: 'review-then-fix 的副本：多角色讨论后收敛' },
];

function validationBadge(v) {
  if (!v) return badge('未校验', '');
  if (v.ok) return badge('十项校验通过', 'ok');
  return badge((v.errors || 0) + ' 项错误', 'bad');
}

function openCreateModal() {
  openModal({
    kicker: '新建工作流包',
    title: '新建工作流',
    body: html`
      <div class="form-grid">
        <div class="field">
          <label class="label">名称</label>
          <input class="input" id="wfNewName" placeholder="例如：方案评审修复" data-autofocus>
        </div>
        <div class="field">
          <label class="label">工作流 ID（目录名，可留空）</label>
          <input class="input mono" id="wfNewId" placeholder="my-flow" spellcheck="false">
        </div>
        <div class="field span-2">
          <label class="label">模板</label>
          <select class="select" id="wfNewTemplate">
            ${TEMPLATES.map((t) => html`<option value="${t.id}">${t.label} —— ${t.desc}</option>`)}
          </select>
        </div>
      </div>
      <div class="hint mt-3">工作流包 = flow.json + meta.json + prompts/ + schemas/ + MANIFEST.sha256.json。创建后直接进画布。</div>`,
    actions: [
      { id: 'cancel', label: '取消', kind: 'ghost' },
      {
        id: 'create',
        label: '创建并打开画布',
        kind: 'primary',
        icon: 'plus',
        onClick: async (api) => {
          const name = api.el.querySelector('#wfNewName').value.trim();
          const id = api.el.querySelector('#wfNewId').value.trim();
          const template = api.el.querySelector('#wfNewTemplate').value;
          if (!name && !id) {
            toast('请填写名称或 ID', 'warn');
            return false;
          }
          const detail = await post('/api/workflows', { name: name || id, id: id || undefined, template });
          toast('工作流已创建', 'ok');
          navigate('/workflows/' + encodeURIComponent(detail.id));
        },
      },
    ],
  });
}

// ------------------------------------------------------------------ 工作流库
async function renderLibrary(ctx) {
  const { container, cleanup, signal } = ctx;
  const model = { items: [], loading: true, error: null, q: '', sort: 'recent' };

  function visible() {
    const q = model.q.trim().toLowerCase();
    const list = model.items.filter((wf) => {
      if (!q) return true;
      return [wf.name, wf.id, wf.summary].some((text) => String(text || '').toLowerCase().includes(q));
    });
    if (model.sort === 'name') return [...list].sort((a, b) => String(a.name || a.id).localeCompare(String(b.name || b.id), 'zh-CN'));
    if (model.sort === 'nodes') return [...list].sort((a, b) => (b.node_count || 0) - (a.node_count || 0));
    return [...list].sort((a, b) => String(b.modified_at || '').localeCompare(String(a.modified_at || '')));
  }

  function card(wf) {
    return html`
      <article class="card hover wf-card" data-open="${wf.id}">
        <header class="card-head">
          <div class="card-head-main">
            <div class="card-title">${icon('workflow', 15)}<span class="truncate">${wf.name || wf.id}</span></div>
            <div class="card-sub">${wf.id}${wf.version ? ' · v' + wf.version : ''}</div>
          </div>
          ${validationBadge(wf.validation)}
        </header>
        <div class="card-body">
          <p class="wf-card-summary">${wf.summary || '还没有填写工作流摘要。'}</p>
          <div class="chip-row">
            <span class="badge">${wf.node_count || 0} 节点</span>
            <span class="badge">${wf.role_count || 0} 角色</span>
            ${wf.workflow_hash ? html`<span class="badge mono" title="${wf.workflow_hash}">${shortId(wf.workflow_hash, 8)}</span>` : ''}
          </div>
        </div>
        <footer class="card-foot">
          <span class="hint">${fmtRelative(wf.modified_at)}</span>
          <span class="spacer"></span>
          <button type="button" class="btn btn-xs btn-ghost" data-act="run" data-id="${wf.id}" title="发起运行">${icon('play', 12)}运行</button>
          <button type="button" class="btn btn-xs btn-ghost" data-act="dup" data-id="${wf.id}" title="复制一份">${icon('copy', 12)}复制</button>
          <button type="button" class="btn btn-xs btn-ghost" data-act="del" data-id="${wf.id}" title="删除">${icon('trash', 12)}删除</button>
          <button type="button" class="btn btn-xs btn-soft" data-act="open" data-id="${wf.id}">打开画布</button>
        </footer>
      </article>`;
  }

  function renderGrid() {
    const grid = container.querySelector('#wfGrid');
    if (!grid) return;
    const list = visible();
    grid.innerHTML = String(
      list.length
        ? html`${list.map(card)}`
        : emptyState({ ico: 'search', title: model.items.length ? '没有匹配的工作流' : '工作流库是空的', sub: model.items.length ? '换个关键词，或者新建一个。' : '新建一个，或者去分享页导入别人的包。', small: true })
    );
    const count = container.querySelector('#wfCount');
    if (count) count.textContent = model.items.length ? list.length + ' / ' + model.items.length : '';
  }

  function render() {
    if (model.loading) {
      container.innerHTML = String(loadingBox('正在读取工作流库…'));
      return;
    }
    if (model.error) {
      container.innerHTML = String(errorBox(model.error, { retry: true, title: '读取工作流失败' }));
      return;
    }
    container.innerHTML = String(html`
      <div class="wf-page">
        <div class="toolbar">
          <label class="field row">
            <span class="label">搜索</span>
            <input class="input input-sm" id="wfSearch" value="${model.q}" placeholder="名称、ID 或摘要" spellcheck="false">
          </label>
          <label class="field row">
            <span class="label">排序</span>
            <select class="select select-sm" id="wfSort">
              <option value="recent"${model.sort === 'recent' ? ' selected' : ''}>最近修改</option>
              <option value="name"${model.sort === 'name' ? ' selected' : ''}>名称</option>
              <option value="nodes"${model.sort === 'nodes' ? ' selected' : ''}>节点数</option>
            </select>
          </label>
          <span class="hint" id="wfCount"></span>
          <span class="spacer"></span>
          <button type="button" class="btn btn-sm" data-act="import">${icon('upload', 13)}导入分享包</button>
          <button type="button" class="btn btn-primary btn-sm" data-act="new">${icon('plus', 13)}新建工作流</button>
        </div>
        <div class="wf-grid" id="wfGrid"></div>
      </div>`);
    renderGrid();
  }

  async function load() {
    model.loading = true;
    model.error = null;
    render();
    try {
      const data = await get('/api/workflows', { signal });
      model.items = data.workflows || [];
    } catch (err) {
      if (signal.aborted) return;
      model.error = err;
    }
    model.loading = false;
    if (!signal.aborted) render();
  }

  async function duplicate(id) {
    try {
      const res = await post('/api/workflows/' + encodeURIComponent(id) + '/duplicate', {});
      toast('已复制工作流', 'ok');
      navigate('/workflows/' + encodeURIComponent(res.id));
    } catch (err) {
      toast(err.message, 'bad', { title: '复制失败' });
    }
  }

  async function remove(id) {
    const ok = await confirmDialog({
      title: '删除工作流 ' + id,
      message: '会删掉整个工作流包目录（flow.json、提示词、Schema 与清单），无法撤销。',
      confirmLabel: '删除工作流',
      danger: true,
    });
    if (!ok) return;
    try {
      await del('/api/workflows/' + encodeURIComponent(id));
      toast('工作流已删除', 'ok');
      await load();
    } catch (err) {
      toast(err.message, 'bad', { title: '删除失败' });
    }
  }

  cleanup(acts(container, {
    new: () => openCreateModal(),
    import: () => navigate('/share'),
    retry: () => load(),
    open: (el) => navigate('/workflows/' + encodeURIComponent(el.dataset.id)),
    run: (el) => {
      setIntent({ type: 'run', workflowId: el.dataset.id });
      navigate('/workflows/' + encodeURIComponent(el.dataset.id));
    },
    dup: (el) => duplicate(el.dataset.id),
    del: (el) => remove(el.dataset.id),
  }));
  cleanup(listen(container, 'click', '[data-open]', (el, ev) => {
    if (ev.target.closest('[data-act]')) return;
    navigate('/workflows/' + encodeURIComponent(el.dataset.open));
  }));
  cleanup(listen(container, 'input', '#wfSearch', (el) => {
    model.q = el.value;
    renderGrid();
  }));
  cleanup(listen(container, 'change', '#wfSort', (el) => {
    model.sort = el.value;
    renderGrid();
  }));
  cleanup(registerCommands(() => [
    { id: 'wf:new', title: '新建工作流', group: '工作流', icon: 'plus', keywords: ['new', '创建'], priority: 3, run: () => openCreateModal() },
    ...model.items.map((wf) => ({
      id: 'wf:open:' + wf.id,
      title: '打开工作流：' + (wf.name || wf.id),
      hint: wf.id + ' · ' + (wf.node_count || 0) + ' 节点',
      group: '工作流',
      icon: 'workflow',
      keywords: [wf.id, wf.name],
      run: () => navigate('/workflows/' + encodeURIComponent(wf.id)),
    })),
  ]));

  const intent = takeIntent();
  if (intent && intent.type === 'run' && intent.workflowId) {
    // 交给目标编辑器：此时本页还没有订阅意图广播，不会被自己误消费。
    setIntent(intent);
    navigate('/workflows/' + encodeURIComponent(intent.workflowId));
    return;
  }
  // 已经停在库页面时 navigate() 不触发路由，意图改由总线广播过来。
  cleanup(onBus('intent:set', (next) => {
    if (!next || signal.aborted) return;
    if (next.type === 'new-workflow') {
      takeIntent();
      openCreateModal();
    } else if (next.type === 'run' && next.workflowId) {
      takeIntent();
      navigate('/workflows/' + encodeURIComponent(next.workflowId));
    }
  }));
  await load();
  if (intent && intent.type === 'new-workflow' && !signal.aborted) openCreateModal();
}

// ------------------------------------------------------------------ 编辑器
function renderInspectorFallback(el, editor) {
  const node = editor.node();
  el.innerHTML = String(html`
    <div class="wf-inspector-fallback">
      ${callout({ toneName: 'info', title: '属性面板还没装上', text: '节点属性面板模块缺失，这里先显示节点的原始数据。' })}
      ${node
        ? html`
            <div class="card pad">
              <div class="card-title">${node.title || node.id}</div>
              <div class="card-sub">${node.type} · ${node.id}</div>
              <pre class="pre mt-2">${pretty(node)}</pre>
            </div>`
        : html`<div class="hint">点画布上的节点查看它的属性；不选节点时显示工作流级信息。</div>`}
    </div>`);
}

async function renderEditor(ctx) {
  const { container, cleanup, signal, params } = ctx;
  const id = params.id;
  container.innerHTML = String(loadingBox('正在打开工作流…'));

  let detail;
  try {
    detail = await get('/api/workflows/' + encodeURIComponent(id), { signal });
  } catch (err) {
    if (signal.aborted) return;
    container.innerHTML = String(html`
      <div class="wf-page">
        ${errorBox(err, { title: '打不开这个工作流' })}
        <div><button type="button" class="btn btn-sm" data-act="back">${icon('chevron-left', 13)}回到工作流库</button></div>
      </div>`);
    acts(container, { back: () => navigate('/workflows') });
    return;
  }
  if (signal.aborted) return;

  const editor = createEditor(detail, state.boot || {});
  const identity = detail.identity || {};
  let findingsOpen = true;

  container.innerHTML = String(html`
    <div class="wf-editor">
      <header class="wf-bar">
        <div class="wf-bar-title">
          <a class="icon-btn" href="#/workflows" title="回到工作流库" aria-label="回到工作流库">${icon('chevron-left', 16)}</a>
          <span class="wf-bar-name" title="${identity.name || id}">${identity.name || id}</span>
          <span class="wf-bar-id">${id}${identity.version ? ' · v' + identity.version : ''}</span>
        </div>
        <span id="wfDirty" class="wf-dirty" hidden>未保存</span>
        <span id="wfValid"></span>
        <span class="spacer"></span>
        <button type="button" class="btn btn-sm btn-icon" data-act="undo" title="撤销（⌘Z）" aria-label="撤销">${icon('undo', 14)}</button>
        <button type="button" class="btn btn-sm btn-icon" data-act="redo" title="重做（⇧⌘Z）" aria-label="重做">${icon('redo', 14)}</button>
        <span class="v-divider"></span>
        <button type="button" class="btn btn-sm" data-act="roles">${icon('user', 13)}角色</button>
        <button type="button" class="btn btn-sm" data-act="save" title="保存（⌘S）">${icon('save', 13)}保存</button>
        <button type="button" class="btn btn-sm" data-act="validate">${icon('list-checks', 13)}校验</button>
        <button type="button" class="btn btn-sm" data-act="export" title="导出分享包（⌘E）">${icon('share', 13)}导出</button>
        <button type="button" class="btn btn-sm" data-act="dup">${icon('copy', 13)}复制</button>
        <button type="button" class="btn btn-sm btn-icon btn-ghost" data-act="delete" title="删除这个工作流" aria-label="删除这个工作流">${icon('trash', 14)}</button>
        <button type="button" class="btn btn-primary btn-sm" data-act="run" title="发起运行（⌘↵）">${icon('play', 13)}运行</button>
      </header>
      <div class="wf-bind" id="wfBind"></div>
      <div class="wf-main">
        <div class="wf-canvas" id="wfCanvas"></div>
        <aside class="wf-inspector" id="wfInspector"></aside>
      </div>
      <section class="wf-findings" id="wfFindings"></section>
    </div>`);

  const canvasEl = container.querySelector('#wfCanvas');
  const inspectorEl = container.querySelector('#wfInspector');
  const bindEl = container.querySelector('#wfBind');
  const findingsEl = container.querySelector('#wfFindings');

  cleanup(mountCanvas(canvasEl, editor, { scope: 'workflows' }));

  const inspectorMod = await import('./inspector.js').catch(() => null);
  if (signal.aborted) return;
  if (inspectorMod && typeof inspectorMod.mountInspector === 'function') {
    const destroy = inspectorMod.mountInspector(inspectorEl, editor);
    if (typeof destroy === 'function') cleanup(destroy);
  } else {
    renderInspectorFallback(inspectorEl, editor);
    cleanup(editor.on('select', () => renderInspectorFallback(inspectorEl, editor)));
    cleanup(editor.on('change', () => renderInspectorFallback(inspectorEl, editor)));
  }

  function renderBind() {
    const roles = Object.keys(editor.flow.roles || {});
    const binding = editor.bindings.find((b) => b.id === editor.bindingId) || null;
    const covered = roles.filter((role) => binding && binding.roles && binding.roles[role]);
    bindEl.innerHTML = String(html`
      <span class="label">${icon('link', 13)}本机绑定</span>
      <select class="select select-sm" id="wfBinding" aria-label="选择本机绑定">
        ${editor.bindings.length
          ? editor.bindings.map((b) => html`<option value="${b.id}"${b.id === editor.bindingId ? ' selected' : ''}>${b.name || b.id}</option>`)
          : html`<option value="">还没有绑定</option>`}
      </select>
      ${roles.length
        ? html`<span class="badge ${covered.length === roles.length ? 'ok' : 'warn'}">${covered.length + '/' + roles.length} 个角色已配置</span>`
        : ''}
      ${binding && binding.description ? html`<span class="hint truncate">${binding.description}</span>` : ''}
      <span class="spacer"></span>
      <button type="button" class="btn btn-sm" data-act="matrix">${icon('sliders', 13)}配置 Harness / 模型</button>`);
  }

  function renderFindings() {
    const v = editor.detail.validation || { ok: true, errors: 0, warnings: 0, findings: [] };
    const findings = v.findings || [];
    const ids = editor.nodes().map((n) => n.id);
    findingsEl.innerHTML = String(html`
      <div class="wf-findings-head">
        <span class="section-title">十项校验</span>
        ${v.ok ? badge('全部通过', 'ok') : badge((v.errors || 0) + ' 项错误 · ' + (v.warnings || 0) + ' 项警告', 'bad')}
        <span class="hint">${findings.length ? '点一条定位到相关节点' : '保存时会自动重跑'}</span>
        <span class="spacer"></span>
        ${findings.length ? html`<button type="button" class="btn btn-xs btn-ghost" data-act="toggle-findings">${findingsOpen ? '收起' : '展开'}</button>` : ''}
      </div>
      ${findingsOpen && findings.length
        ? html`
            <div class="wf-findings-list">
              ${findings.map((f) => {
                const level = String(f.level || '').toUpperCase();
                const message = String(f.message || '');
                const hit = ids.find((nodeId) => mentionsId(message, nodeId)) || '';
                const cls = level === 'ERROR' ? 'bad' : level === 'WARNING' ? 'warn' : '';
                const tag = level === 'ERROR' ? '错误' : level === 'WARNING' ? '警告' : '提示';
                return html`
                  <button type="button" class="wf-finding${hit ? ' click' : ''}" data-act="finding" data-node="${hit}">
                    <span class="lv ${cls}">${tag}</span>
                    <span class="code">${f.code || ''}</span>
                    <span class="msg">${message}</span>
                  </button>`;
              })}
            </div>`
        : ''}`);
  }

  function renderStatus() {
    const dirtyEl = container.querySelector('#wfDirty');
    if (dirtyEl) dirtyEl.hidden = !editor.isDirty();
    const undoBtn = container.querySelector('[data-act="undo"]');
    if (undoBtn) undoBtn.disabled = !editor.canUndo();
    const redoBtn = container.querySelector('[data-act="redo"]');
    if (redoBtn) redoBtn.disabled = !editor.canRedo();
    const validEl = container.querySelector('#wfValid');
    if (validEl) validEl.innerHTML = String(validationBadge(editor.detail.validation));
  }

  async function openRun() {
    const mod = await import('./runmodal.js').catch(() => null);
    if (!mod || typeof mod.openRunModal !== 'function') {
      toast('运行弹窗模块还没装上', 'warn');
      return;
    }
    if (editor.isDirty()) {
      try {
        await editor.save({ silent: true });
      } catch (_) {
        return;
      }
    }
    await mod.openRunModal({
      workflow: editor.detail,
      bindingId: editor.bindingId,
      onStarted: (result) => {
        const runId =
          (result && result.run_id) ||
          (result && result.execution && result.execution.result && result.execution.result.run_id) ||
          (result && result.run && result.run.run_id);
        navigate(runId ? '/runs/' + encodeURIComponent(runId) : '/runs');
      },
    });
  }

  async function openMatrix() {
    const mod = await import('./binding.js').catch(() => null);
    if (!mod || typeof mod.openBindingMatrix !== 'function') {
      toast('绑定矩阵模块还没装上', 'warn');
      return;
    }
    const node = editor.node();
    await mod.openBindingMatrix({
      workflowId: id,
      bindingId: editor.bindingId,
      focusRole: node && node.role ? node.role : '',
      onDone: async (res) => {
        try {
          const data = await get('/api/bindings');
          editor.bindings = data.bindings || data || [];
        } catch (_) {
          /* 保留旧列表 */
        }
        if (res && res.bindingId) editor.setBindingId(res.bindingId);
        renderBind();
        toast('绑定已更新', 'ok');
      },
    });
  }

  async function removeWorkflow() {
    const ok = await confirmDialog({
      title: '删除工作流 ' + id,
      message: '会删掉整个工作流包目录（flow.json、提示词、Schema 与清单），无法撤销。',
      confirmLabel: '删除工作流',
      danger: true,
    });
    if (!ok) return;
    try {
      await editor.remove();
    } catch (err) {
      toast(err.message, 'bad', { title: '删除失败' });
      return;
    }
    setLeaveGuard(null);
    toast('工作流已删除', 'ok');
    navigate('/workflows');
  }

  cleanup(acts(container, {
    undo: () => {
      const label = editor.undo();
      if (label) toast('已撤销：' + label);
    },
    redo: () => {
      const label = editor.redo();
      if (label) toast('已重做：' + label);
    },
    roles: () => editor.openRolesModal(),
    save: () => editor.save().catch(() => {}),
    validate: () => editor.validate().catch((err) => toast(err.message, 'bad', { title: '校验失败' })),
    export: () => editor.exportPkg().catch((err) => toast(err.message, 'bad', { title: '导出失败' })),
    dup: async () => {
      let res;
      try {
        res = await editor.duplicate();
      } catch (err) {
        toast(err.message, 'bad', { title: '复制失败' });
        return;
      }
      setLeaveGuard(null);
      navigate('/workflows/' + encodeURIComponent(res.id));
    },
    delete: () => removeWorkflow(),
    run: () => openRun(),
    matrix: () => openMatrix(),
    finding: (el) => {
      if (el.dataset.node) editor.select(el.dataset.node);
    },
    'toggle-findings': () => {
      findingsOpen = !findingsOpen;
      renderFindings();
    },
  }));
  cleanup(listen(container, 'change', '#wfBinding', (el) => editor.setBindingId(el.value)));
  cleanup(bindCopy(container));

  cleanup(editor.on('history', renderStatus));
  cleanup(editor.on('change', renderStatus));
  cleanup(editor.on('binding', renderBind));
  cleanup(editor.on('saved', () => {
    renderStatus();
    renderFindings();
  }));

  // ⌘S / ⌘Enter 在属性面板输入框里也要生效：属性面板已在 window 捕获阶段先 flush 待提交编辑。
  const key = (combo, handler, description, allowInInput = false) =>
    cleanup(bindKey(combo, handler, { scope: 'workflows', description, group: '编辑器', allowInInput }));
  key('mod+s', () => {
    editor.save().catch(() => {});
  }, '保存工作流', true);
  key('mod+enter', () => openRun(), '发起运行', true);
  key('mod+e', () => editor.exportPkg().catch((err) => toast(err.message, 'bad', { title: '导出失败' })), '导出分享包');

  cleanup(registerCommands(() => [
    { id: 'wf:save', title: '工作流：保存', group: '编辑器', icon: 'save', keys: '⌘S', keywords: ['save', '保存'], run: () => editor.save().catch(() => {}) },
    { id: 'wf:validate', title: '工作流：跑十项校验', group: '编辑器', icon: 'list-checks', keywords: ['validate', '校验'], run: () => editor.validate().catch(() => {}) },
    { id: 'wf:roles', title: '工作流：角色与能力需求', group: '编辑器', icon: 'user', keywords: ['roles', '角色'], run: () => editor.openRolesModal() },
    { id: 'wf:export', title: '工作流：导出分享包', group: '编辑器', icon: 'share', keywords: ['export', '导出'], run: () => editor.exportPkg() },
    { id: 'wf:run', title: '工作流：发起运行', group: '编辑器', icon: 'play', keywords: ['run', '运行'], priority: 4, run: () => openRun() },
    { id: 'wf:matrix', title: '工作流：配置 Harness / 模型绑定', group: '编辑器', icon: 'sliders', keywords: ['binding', '绑定', 'harness'], run: () => openMatrix() },
    { id: 'wf:delete', title: '工作流：删除这个工作流', group: '编辑器', icon: 'trash', keywords: ['delete', '删除'], run: () => removeWorkflow() },
  ]));

  setLeaveGuard(async () => {
    if (!editor.isDirty()) return true;
    return confirmDialog({
      title: '离开编辑器？',
      message: '这个工作流有未保存的修改，离开后会丢失。',
      confirmLabel: '放弃修改并离开',
      cancelLabel: '留在这里',
      danger: true,
    });
  });
  cleanup(() => setLeaveGuard(null));
  cleanup(() => editor.destroy());

  renderBind();
  renderFindings();
  renderStatus();

  // 已经停在这个工作流时 navigate() 不会触发路由，所以意图通过总线广播过来：
  // 适用就立刻消费（并清掉全局意图），不适用就留给 takeIntent 交给别的页面。
  const consumeIntent = (intent) => {
    if (!intent || intent.type !== 'run' || intent.workflowId !== id) return false;
    takeIntent();
    openRun();
    return true;
  };
  cleanup(onBus('intent:set', (intent) => { consumeIntent(intent); }));
  consumeIntent(takeIntent());
}

export default {
  title: (params) => (params.id ? '工作流编辑器' : '工作流'),
  subtitle: (params) =>
    params.id ? '画布、角色、提示词与端口；所有改动都进撤销栈' : '工作流包 = flow.json + meta.json + prompts/ + schemas/ + MANIFEST.sha256.json',
  scope: 'workflows',
  get flush() {
    return !!state.route.params.id;
  },
  async render(ctx) {
    if (ctx.params.id) return renderEditor(ctx);
    return renderLibrary(ctx);
  },
};
