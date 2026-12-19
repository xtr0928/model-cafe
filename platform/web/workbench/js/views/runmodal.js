// 发起运行弹窗：选项目/绑定、外部输入、体检、发起 L2 运行命令并按审批卡批准/拒绝。
import { html, setHtml, acts, listen } from '../core/dom.js';
import { get, post } from '../core/api.js';
import { state, setState } from '../core/state.js';
import { icon } from '../core/icons.js';
import { openModal, toast } from '../core/ui.js';
import { badge, pretty } from '../core/format.js';
import { callout, kv, loadingBox, errorBox } from '../core/parts.js';
import { openBindingMatrix } from './binding.js';

function externalInputs(wf) {
  const out = [];
  const seen = new Set();
  const flow = (wf && wf.flow) || {};
  (flow.nodes || []).forEach((node) => {
    (node.inputs || []).forEach((p) => {
      if (!p.from && p.id && !seen.has(p.id)) {
        seen.add(p.id);
        out.push({ id: p.id, node: node.title || node.id, label: p.label || p.id });
      }
    });
  });
  return out;
}

function chooseWorkflowBinding(wf, bindings) {
  const roles = Object.keys((wf.flow && wf.flow.roles) || {});
  const hasAll = (b) => roles.length > 0 && roles.every((r) => b.roles && b.roles[r]);
  const exact = bindings.find((b) => b.id === wf.id || (wf.id === 'multi-agent-mathematical-modeling' && b.id === 'math-modeling'));
  if (exact && hasAll(exact)) return exact.id;
  const covering = bindings.find(hasAll);
  if (covering) return covering.id;
  if (exact) return exact.id;
  return bindings[0] ? bindings[0].id : null;
}

async function refreshBootData() {
  try {
    const boot = await get('/api/bootstrap');
    setState({ boot, ready: true }, 'boot:refresh');
    return boot;
  } catch (_) {
    return state.boot;
  }
}

function actorId() {
  return state.boot?.actor_id || 'local-human';
}

export async function openRunModal({ workflow, bindingId, onStarted, save } = {}) {
  const wfId = (workflow && workflow.id) || '';
  if (!workflow || !wfId) {
    toast('缺少工作流信息，无法发起运行', 'bad');
    return;
  }
  let boot = state.boot;
  if (!boot) {
    try {
      boot = await get('/api/bootstrap');
      setState({ boot, ready: true }, 'boot:refresh');
    } catch (err) {
      toast(err.message || String(err), 'bad', { title: '读取工作台数据失败' });
      return;
    }
  }

  const ext = externalInputs(workflow);
  const defaultInput = (id) => (id === 'brief' ? '请完成这个任务，并给出可执行、可验证的交付方案。' : '');
  const model = {
    mode: 'demo',
    projects: (boot.projects || []).slice(),
    projectId: '',
    bindings: (boot.bindings || []).slice(),
    bindingId: '',
    maxStages: '',
    maxStagesBad: false,
    allowUnverified: false,
    allowDirty: false,
    reason: '从 Workbench 发起运行',
    inputs: {},
    newProjectOpen: false,
    newProjectName: '',
    preflight: { busy: false, result: null, error: null },
    proposal: null,
    startError: null,
    actionBusy: false,
  };
  model.projectId = model.projects.some((p) => p.id === 'default')
    ? 'default'
    : ((model.projects[0] && model.projects[0].id) || 'default');
  const picked = bindingId || chooseWorkflowBinding(workflow, model.bindings);
  model.bindingId = picked || (model.bindings[0] ? model.bindings[0].id : 'demo');
  if (model.bindingId && !model.bindings.some((b) => b.id === model.bindingId)) {
    model.bindings.push({ id: model.bindingId, roles: {}, validation: { ok: true } });
  }
  ext.forEach((inp) => {
    if (model.inputs[inp.id] === undefined) model.inputs[inp.id] = defaultInput(inp.id);
  });

  let modalApi = null;
  let offs = [];

  function parseMaxStagesInput() {
    const message = '最多阶段数必须是 ≥ 1 的整数；留空表示全部阶段';
    if (model.maxStagesBad) return { ok: false, message };
    const raw = String(model.maxStages ?? '').trim();
    if (raw === '') return { ok: true, value: null };
    if (!/^\d+$/.test(raw)) return { ok: false, message };
    const n = Number(raw);
    if (!Number.isInteger(n) || n < 1) return { ok: false, message };
    return { ok: true, value: n };
  }

  function focusMaxStages() {
    const input = modalApi && modalApi.body ? modalApi.body.querySelector('#runMaxStages') : null;
    if (input && typeof input.focus === 'function') {
      try {
        input.focus();
      } catch (_) {
        /* 忽略 */
      }
    }
  }

  function collectPayload() {
    const inputs = {};
    ext.forEach((inp) => {
      inputs[inp.id] = String(model.inputs[inp.id] ?? '');
    });
    const ms = parseMaxStagesInput();
    const maxStages = ms.ok ? ms.value : null;
    return {
      workflow_id: wfId,
      project_id: model.projectId || 'default',
      mode: model.mode,
      binding_id: model.mode === 'demo' ? 'demo' : model.bindingId,
      allow_unverified: !!model.allowUnverified,
      allow_dirty: !!model.allowDirty,
      max_stages: maxStages,
      inputs,
      reason: (model.reason || '').trim() || '从 Workbench 发起运行',
    };
  }

  function bindingSummaryHtml() {
    if (model.mode === 'demo') {
      return html`<span class="muted">离线演练：运行前会自动把所有角色绑定到内置 <b>demo</b> 演练器（不调用任何模型）。</span>`;
    }
    const roles = Object.keys((workflow.flow && workflow.flow.roles) || {});
    const b = model.bindings.find((x) => x.id === model.bindingId);
    if (!roles.length) return html`<span class="muted">工作流没有声明角色。</span>`;
    if (!b) return html`<span class="muted">还没有选择本机绑定。</span>`;
    return html`
      <div class="hint mb-2">当前绑定：角色 → Harness / Provider / Model</div>
      <div class="chip-row">
        ${roles.map((role) => {
          const rb = b.roles && b.roles[role];
          if (!rb) return html`<span class="badge bad" title="未绑定角色会在体检时被拦下">${role} → 未绑定</span>`;
          const modelText = rb.model ? ' / ' + rb.model : ' / 默认模型';
          const provText = rb.provider ? ' / ' + rb.provider : '';
          return html`<span class="badge ok" title="${rb.harness + provText + modelText}">${role} → ${rb.harness}${provText}${modelText}</span>`;
        })}
      </div>`;
  }

  function bodyHtml() {
    const projects = model.projects;
    const bindings = model.bindings;
    return html`
      <div class="runm">
        ${callout({
          toneName: 'info',
          title: '发起运行是 L2 命令，需要人类批准',
          text: '发起后先创建运行命令并停在审批卡；点「批准并执行」才会真正启动并跳到运行控制台。',
        })}
        ${typeof save !== 'function'
          ? html`<div class="mt-2">${callout({
              toneName: 'warn',
              title: '发起前请确保已保存工作流',
              text: '本弹窗不会自动保存画布修改；如果编辑器里有未保存改动，请先点画布上方「保存」再发起运行，否则跑的是磁盘上的版本。',
            })}</div>`
          : ''}
        <section class="runm-block">
          <div class="form-grid">
            <div class="field">
              <label class="label" for="runMode">运行方式</label>
              <select class="select" id="runMode" data-run-field="mode">
                <option value="demo"${model.mode === 'demo' ? ' selected' : ''}>离线演练（内置 demo harness，不调用模型，确保全链路可跑）</option>
                <option value="real"${model.mode === 'real' ? ' selected' : ''}>真实 harness（使用本机绑定，需要账号/额度）</option>
              </select>
            </div>
            <div class="field">
              <label class="label" for="runProject">项目</label>
              <div class="runm-inline">
                <select class="select" id="runProject" data-run-field="project">
                  ${projects.length
                    ? projects.map((p) => html`<option value="${p.id}"${p.id === model.projectId ? ' selected' : ''}>${p.id}${p.is_git ? '' : '（首次运行自动建 git 基线）'}</option>`)
                    : html`<option value="default"${model.projectId === 'default' ? ' selected' : ''}>default</option>`}
                </select>
                <button type="button" class="btn btn-sm" data-act="toggle-new-project">${icon('plus', 13)}新建项目</button>
              </div>
              ${model.newProjectOpen ? html`
                <div class="runm-inline mt-2">
                  <input class="input" data-run-field="newProjectName" value="${model.newProjectName}" placeholder="新项目名称（英文 / 数字 / 短横线）" spellcheck="false">
                  <button type="button" class="btn btn-sm btn-primary" data-act="create-project">创建</button>
                  <button type="button" class="btn btn-sm btn-ghost" data-act="toggle-new-project">取消</button>
                </div>` : ''}
            </div>
            <div class="field${model.mode === 'demo' ? ' runm-dim' : ''}" id="runBindingField">
              <label class="label" for="runBinding">本机绑定
                <button type="button" class="btn btn-xs btn-ghost" data-act="config-binding">${icon('plug', 12)}配置 Harness / 模型</button>
              </label>
              <select class="select" id="runBinding" data-run-field="binding"${model.mode === 'demo' ? ' disabled' : ''}>
                ${bindings.length
                  ? bindings.map((b) => html`<option value="${b.id}"${b.id === model.bindingId ? ' selected' : ''}>${b.id} · ${Object.keys(b.roles || {}).length} 角色${b.validation && b.validation.ok === false ? ' · 解析有误' : ''}</option>`)
                  : html`<option value="demo"${model.bindingId === 'demo' ? ' selected' : ''}>demo</option>`}
              </select>
            </div>
            <div class="field">
              <label class="label" for="runMaxStages">最多阶段数（可选）</label>
              <input class="input" id="runMaxStages" data-run-field="maxStages" type="number" min="1" value="${model.maxStages}" placeholder="全部">
            </div>
          </div>
          <div class="runm-summary mt-2" id="runBindingSummary">${bindingSummaryHtml()}</div>
          <div class="chip-row mt-3">
            <label class="check"><input type="checkbox" id="runAllowUnverified" data-run-field="allowUnverified"${model.allowUnverified ? ' checked' : ''}> allow_unverified（未实测能力降级放行并留痕）</label>
            <label class="check"><input type="checkbox" id="runAllowDirty" data-run-field="allowDirty"${model.allowDirty ? ' checked' : ''}> allow_dirty（工作区已有改动也继续）</label>
          </div>
          <div class="field mt-3">
            <label class="label" for="runReason">运行理由（写入命令审计）</label>
            <input class="input" id="runReason" data-run-field="reason" value="${model.reason}">
          </div>
        </section>
        ${ext.length ? html`
          <section class="runm-block">
            <div class="section-title">外部输入</div>
            <div class="hint mb-2">以下输入端口没有上游来源（from 为空），会作为外部输入传给运行。</div>
            ${ext.map((inp) => html`
              <div class="field mb-2">
                <label class="label">${inp.node} / ${inp.label}（<span class="mono">${inp.id}</span>）</label>
                <textarea class="textarea" rows="3" data-run-input="${inp.id}" placeholder="填写这个输入端口的内容">${model.inputs[inp.id] ?? ''}</textarea>
              </div>`)}
          </section>` : ''}
        <section class="runm-block">
          <div id="runResultArea"></div>
          <div id="runApprovalArea" class="mt-3"></div>
        </section>
      </div>`;
  }

  function fixHints(res) {
    const out = [];
    const pf = res.preflight || {};
    const blocked = pf.blocked || [];
    const unsupported = res.unsupported_nodes || [];
    const gateBlocked = blocked.filter((x) => String(x).startsWith('gate:'));
    if (res.error) {
      out.push('按错误信息修复工作流包或绑定文件，保存后再体检：' + (res.error.message || res.error.category || '未知错误'));
    }
    if (gateBlocked.length) {
      out.push(model.allowUnverified
        ? '仍有 provider 未通过四道闸：到「配置 Harness / 模型」换用已验证的 provider/model，或排查对应 provider 档案后重新体检。'
        : '绑定里有 provider 缺未通过的四道闸：到「配置 Harness / 模型」换用已验证的 provider/model，或勾选 allow_unverified 降级放行（会留痕）。');
    }
    if (blocked.includes('binding_invalid')) {
      out.push('绑定文件解析失败或缺少角色：点「配置 Harness / 模型」修正并保存（已有绑定需人类批准后生效）。');
    }
    if (blocked.includes('flow_invalid')) {
      out.push('flow.json 无法解析：回编辑器按校验结果修复并保存。');
    }
    const other = blocked.filter((x) => !String(x).startsWith('gate:') && x !== 'binding_invalid' && x !== 'flow_invalid');
    if (other.length) {
      out.push('其他被拦项：' + other.join('、') + '。检查绑定是否覆盖全部角色、harness 能力是否满足角色 needs；未实测能力可勾选 allow_unverified 降级放行。');
    }
    const valErrors = (res.validation && res.validation.errors) || 0;
    if (!res.error && !blocked.length && valErrors) {
      out.push('十项校验有 ' + valErrors + ' 项错误：回编辑器按校验结果逐条修复并保存。');
    }
    if (unsupported.length) {
      out.push('Runner 当前不执行：' + unsupported.map((n) => n.id + '(' + n.type + ')').join('、') + '；删除这些节点或替换为 agent_stage 后再运行。');
    }
    if (!out.length) out.push('展开下方检查明细查看失败原因，修复后重新体检。');
    return out;
  }

  function renderResult() {
    const pfState = model.preflight;
    if (pfState.busy) return loadingBox('正在体检…');
    if (pfState.error) return html`<div>${errorBox(pfState.error, { title: '体检请求失败' })}</div>`;
    const res = pfState.result;
    if (!res) {
      return callout({
        toneName: 'info',
        text: '点「仅体检」先看十项校验与能力体检；正式运行是 L2 命令，需要人类批准后才会执行。',
      });
    }
    const pf = res.preflight || {};
    const checks = pf.checks || [];
    const blocked = pf.blocked || [];
    const downgrades = pf.downgrades || [];
    const unsupported = res.unsupported_nodes || [];
    const runnable = !!res.runnable;
    const failed = checks.filter((c) => !c.ok);
    const errorMsg = (res.error && res.error.message) || '';
    const gateBlocked = blocked.filter((x) => String(x).startsWith('gate:'));
    let grade;
    if (runnable && !downgrades.length) {
      grade = callout({
        toneName: 'ok',
        title: '体检通过，可以运行',
        text: model.mode === 'demo'
          ? '当前是离线演练模式，不调用任何模型；批准后即可启动。'
          : '真实 harness 将在批准后启动；当前绑定与能力检查均通过。',
      });
    } else if (runnable && downgrades.length) {
      grade = callout({
        toneName: 'warn',
        title: '体检通过（有 ' + downgrades.length + ' 项降级放行）',
        text: 'allow_unverified 已放行未实测能力，降级项会写入审计留痕。',
      });
    } else {
      const reason = errorMsg
        || (blocked.length
          ? '被拦下：' + blocked.join('、')
          : (res.validation && !res.validation.ok ? '十项校验有 ' + (res.validation.errors || 0) + ' 项错误' : '体检未通过'));
      grade = callout({
        toneName: 'bad',
        title: '体检未通过，暂不能运行',
        text: reason,
        actions: gateBlocked.length && !model.allowUnverified
          ? html`<button type="button" class="btn btn-sm btn-soft" data-act="allow-unverified">${icon('check', 13)}勾选 allow_unverified 并重新体检</button>`
          : '',
      });
    }
    const hints = runnable ? [] : fixHints(res);
    const checksHtml = checks.length ? html`
      <details class="runm-checks"${failed.length ? ' open' : ''}>
        <summary>检查明细（${checks.length} 项${failed.length ? '，' + failed.length + ' 项未通过' : '，全部通过'}）</summary>
        <div class="runm-check-list">
          ${checks.map((c) => {
            const level = String(c.level || '').toLowerCase();
            const badgeCls = c.ok ? (level === 'warn' ? 'warn' : 'ok') : (level === 'error' ? 'bad' : 'warn');
            const badgeText = c.ok ? (level === 'info' ? '通过' : (level || 'ok')) : (level === 'error' ? '拦下' : '警告');
            return html`
              <div class="runm-check${c.ok ? '' : ' is-bad'}">
                <span class="badge ${badgeCls}">${badgeText}</span>
                <span class="mono runm-check-name">${c.name || 'check'}</span>
                <span class="runm-check-detail break">${c.detail || ''}</span>
              </div>`;
          })}
        </div>
      </details>` : '';
    const downgradeText = Array.isArray(downgrades)
      ? downgrades.map((d) => (typeof d === 'string' ? d : JSON.stringify(d))).join('；')
      : String(downgrades);
    return html`
      ${grade}
      ${unsupported.length
        ? html`<div class="mt-2">${callout({
            toneName: 'warn',
            title: '包含当前 runner 不执行的节点',
            text: unsupported.map((n) => n.id + '（' + n.type + '）').join('、') + '；M3 工头只执行 agent_stage。',
          })}</div>`
        : ''}
      ${downgrades.length
        ? html`<div class="mt-2">${callout({ toneName: 'warn', title: '降级放行', text: downgradeText })}</div>`
        : ''}
      ${hints.length ? html`
        <div class="runm-fix mt-2">
          <div class="section-title">怎么修</div>
          <ol class="runm-fix-list">
            ${hints.map((h) => html`<li>${h}</li>`)}
          </ol>
        </div>` : ''}
      ${checksHtml}
      ${(pf.readonly_tiers || []).length ? html`
        <details class="runm-checks mt-2">
          <summary>只读档位（${(pf.readonly_tiers || []).length} 条）</summary>
          <div class="runm-check-list">
            ${(pf.readonly_tiers || []).map((t) => html`
              <div class="runm-check">
                <span class="badge">${t.tier || '—'}</span>
                <span class="mono runm-check-name">${t.role || '—'} · ${(t.modes || []).join('/') || '—'}</span>
                <span class="runm-check-detail break">${t.level || ''}${t.limitation ? ' · ' + t.limitation : ''}</span>
              </div>`)}
          </div>
        </details>` : ''}`;
  }

  function renderApproval() {
    if (model.startError) {
      const err = model.startError;
      return html`
        <div class="runm-approval">
          ${callout({ toneName: 'bad', title: '发起运行失败', text: err.message || String(err) })}
          ${err.detail ? html`<pre class="pre mt-2">${pretty(err.detail)}</pre>` : ''}
        </div>`;
    }
    const p = model.proposal;
    if (!p) return '';
    const command = p.command || {};
    const reason = command.request_reason || command.reason || model.reason || '—';
    const modeText = p.mode === 'demo'
      ? 'demo · 离线演练'
      : 'real · 真实 harness（' + ((p.payload && p.payload.binding_id) || model.bindingId) + '）';
    return html`
      <div class="runm-approval">
        ${callout({
          toneName: 'warn',
          title: 'L2 运行命令已提议，等待人类批准',
          text: '批准绑定 action_hash 与 expected_revision；目标状态变化后旧批准自动失效。',
        })}
        <div class="runm-approval-card">
          ${kv([
            ['command_id', command.command_id || p.commandId || '—'],
            ['approval_id', p.approvalId],
            ['模式', modeText],
            ['状态', command.state || 'proposed'],
            ['项目', (p.payload && p.payload.project_id) || model.projectId],
            ['运行理由', reason],
          ])}
          <div class="runm-approval-actions mt-3">
            <button type="button" class="btn btn-sm btn-soft" data-act="approval" data-kind="approve"${model.actionBusy ? ' disabled' : ''}>${icon('check', 13)}批准</button>
            <button type="button" class="btn btn-primary btn-sm" data-act="approval" data-kind="go"${model.actionBusy ? ' disabled' : ''}>${icon('play', 13)}批准并执行</button>
            <button type="button" class="btn btn-sm btn-danger" data-act="approval" data-kind="reject"${model.actionBusy ? ' disabled' : ''}>${icon('ban', 13)}拒绝</button>
            ${model.actionBusy ? html`<span class="hint">正在提交…</span>` : ''}
          </div>
        </div>
      </div>`;
  }

  function updateResultArea() {
    const root = modalApi && modalApi.body && modalApi.body.querySelector('#runResultArea');
    if (root) setHtml(root, renderResult());
  }

  function updateApprovalArea() {
    const root = modalApi && modalApi.body && modalApi.body.querySelector('#runApprovalArea');
    if (root) setHtml(root, renderApproval());
  }

  function updateBindingUi() {
    const root = modalApi && modalApi.body;
    if (!root) return;
    const sel = root.querySelector('#runBinding');
    if (sel) sel.disabled = model.mode === 'demo';
    const field = root.querySelector('#runBindingField');
    if (field) field.classList.toggle('runm-dim', model.mode === 'demo');
    const box = root.querySelector('#runBindingSummary');
    if (box) setHtml(box, bindingSummaryHtml());
  }

  function renderAllBody() {
    if (!modalApi) return;
    modalApi.setBody(bodyHtml());
    updateBindingUi();
    updateResultArea();
    updateApprovalArea();
  }

  function footerActions() {
    return [
      { id: 'cancel', label: '取消', kind: 'ghost' },
      {
        id: 'preflight',
        label: '仅体检',
        kind: 'soft',
        icon: 'shield-check',
        close: false,
        onClick: async () => {
          await doPreflight();
          return false;
        },
      },
      {
        id: 'start',
        label: '发起运行（需审批）',
        kind: 'primary',
        icon: 'play',
        close: false,
        onClick: async (api) => {
          await doStart(api);
          return false;
        },
      },
    ];
  }

  // 任何运行参数变化后清掉旧 proposal（旧命令不能代表新参数），底部按钮恢复为「发起运行」。
  function invalidateProposal() {
    const hadProposal = !!model.proposal;
    model.proposal = null;
    model.startError = null;
    if (hadProposal && modalApi && typeof modalApi.setActions === 'function') {
      modalApi.setActions(footerActions());
    }
    updateApprovalArea();
  }

  function invalidatePreflight() {
    invalidateProposal();
    if (model.preflight.busy) return;
    if (model.preflight.result || model.preflight.error) {
      model.preflight = { busy: false, result: null, error: null };
      updateResultArea();
    }
  }

  async function doPreflight() {
    const ms = parseMaxStagesInput();
    if (!ms.ok) {
      toast(ms.message, 'bad', { title: '最多阶段数不合法' });
      focusMaxStages();
      return;
    }
    const payload = collectPayload();
    model.preflight = { busy: true, result: null, error: null };
    updateResultArea();
    try {
      const res = await post('/api/workflows/' + encodeURIComponent(wfId) + '/preflight', {
        binding_id: payload.mode === 'demo' ? 'demo' : payload.binding_id,
        allow_unverified: !!payload.allow_unverified,
      });
      model.preflight = { busy: false, result: res, error: null };
    } catch (err) {
      model.preflight = { busy: false, result: null, error: err };
    }
    updateResultArea();
  }

  async function doStart(api) {
    const ms = parseMaxStagesInput();
    if (!ms.ok) {
      toast(ms.message, 'bad', { title: '最多阶段数不合法' });
      focusMaxStages();
      return;
    }
    if (typeof save === 'function') {
      try {
        await save();
      } catch (err) {
        model.preflight = { busy: false, result: null, error: err };
        updateResultArea();
        toast('保存失败，未发起运行：' + (err.message || err), 'bad');
        return;
      }
    }
    const payload = collectPayload();
    model.startError = null;
    model.actionBusy = true;
    updateApprovalArea();
    try {
      const res = await post('/api/runs/start', payload);
      if (!res.ok) {
        const outcome = res.proposal || {};
        const msg = (res.error && res.error.message)
          || (outcome.error && outcome.error.message)
          || outcome.reason
          || (Array.isArray(outcome.blocked) && outcome.blocked.length ? '被拦下：' + outcome.blocked.join('、') : '运行命令被拒绝');
        const err = new Error(msg);
        err.detail = res;
        model.startError = err;
        return;
      }
      const proposal = res.proposal || {};
      const approval = res.approval || proposal.approval || null;
      const command = res.command || proposal.command || null;
      const approvalId = approval && approval.approval_id;
      if (!approvalId) {
        const err = new Error('运行命令没有返回审批项（approval_id 缺失）');
        err.detail = res;
        model.startError = err;
        return;
      }
      model.proposal = {
        approvalId,
        commandId: (command && command.command_id) || '',
        command: command || {},
        approval,
        mode: res.mode || payload.mode,
        payload,
      };
      if (api && typeof api.setActions === 'function') {
        api.setActions([{ id: 'close', label: '关闭', kind: 'ghost' }]);
      }
    } catch (err) {
      model.startError = err;
    } finally {
      model.actionBusy = false;
      updateApprovalArea();
    }
  }

  async function handleApproval(kind) {
    const p = model.proposal;
    if (!p || model.actionBusy) return;
    model.actionBusy = true;
    updateApprovalArea();
    const id = encodeURIComponent(p.approvalId);
    try {
      if (kind === 'reject') {
        const out = await post('/api/approvals/' + id + '/reject', { actor_id: actorId() });
        if (!out.ok) {
          toast(out.reason || out.code || '拒绝失败', 'bad');
          model.actionBusy = false;
          updateApprovalArea();
          return;
        }
        toast('已拒绝该运行命令', 'ok');
        await refreshBootData();
        model.actionBusy = false;
        if (modalApi) modalApi.close();
        return;
      }
      const execute = kind === 'go';
      const out = await post('/api/approvals/' + id + '/approve', { execute, actor_id: actorId() });
      if (!out.ok) {
        toast(out.reason || out.code || '审批失败', 'bad');
        model.actionBusy = false;
        updateApprovalArea();
        return;
      }
      if (!execute) {
        toast('已批准，命令停在 approved，等待执行', 'ok');
        await refreshBootData();
        model.actionBusy = false;
        if (modalApi) modalApi.close();
        return;
      }
      if (out.execution && out.execution.ok === false) {
        toast(out.execution.reason || out.execution.code || '执行失败', 'bad', { title: '批准并执行失败' });
        model.actionBusy = false;
        updateApprovalArea();
        return;
      }
      const result = (out.execution && out.execution.result) || out.result || {};
      const runId = result.run_id || null;
      toast(runId ? '已批准并启动运行' : '已批准并执行', 'ok');
      await refreshBootData();
      model.actionBusy = false;
      if (modalApi) modalApi.close();
      if (typeof onStarted === 'function') {
        try {
          onStarted({
            ...result,
            run_id: runId,
            mode: p.mode,
            approval_id: p.approvalId,
            command_id: p.commandId,
            approval: out,
            execution: out.execution || null,
            raw: out,
          });
        } catch (err) {
          console.error('[runmodal] onStarted', err);
        }
      }
    } catch (err) {
      toast(err.message || String(err), 'bad');
      model.actionBusy = false;
      updateApprovalArea();
    }
  }

  async function createProject() {
    const name = (model.newProjectName || '').trim();
    if (!name) {
      toast('请填写新项目名称', 'bad');
      return;
    }
    try {
      const res = await post('/api/projects', { name });
      const proj = res.project || res;
      const id = proj.id || proj.project_id || name;
      model.projects.push({ is_git: true, ...proj, id });
      model.projectId = id;
      model.newProjectOpen = false;
      model.newProjectName = '';
      model.preflight = { busy: false, result: null, error: null };
      invalidateProposal();
      renderAllBody();
      toast('项目已创建并初始化 git 基线', 'ok');
      refreshBootData();
    } catch (err) {
      toast(err.message || String(err), 'bad', { title: '新建项目失败' });
    }
  }

  function openConfigBinding() {
    openBindingMatrix({
      workflowId: wfId,
      bindingId: model.bindingId,
      onDone: async ({ bindingId: newId } = {}) => {
        await refreshBootData();
        const nextBoot = state.boot || {};
        if (Array.isArray(nextBoot.bindings)) {
          model.bindings = nextBoot.bindings.slice();
          const chosen = newId || model.bindingId;
          if (chosen && !model.bindings.some((b) => b.id === chosen)) {
            model.bindings.push({ id: chosen, roles: {}, validation: { ok: true } });
          }
          if (chosen) model.bindingId = chosen;
        }
        const curVal = modalApi && modalApi.body ? (modalApi.body.querySelector('#runBinding') || {}).value : '';
        if (curVal && !model.bindings.some((b) => b.id === curVal)) {
          model.bindings.push({ id: curVal, roles: {}, validation: { ok: true } });
        }
        invalidateProposal();
        renderAllBody();
        toast('绑定已更新，请重新体检 / 发起运行', 'ok');
      },
    });
  }

  function bindEvents(api) {
    const body = api.body;
    offs.push(acts(body, {
      'toggle-new-project': () => {
        model.newProjectOpen = !model.newProjectOpen;
        renderAllBody();
      },
      'create-project': () => createProject(),
      'config-binding': () => openConfigBinding(),
      'allow-unverified': () => {
        model.allowUnverified = true;
        const cb = body.querySelector('#runAllowUnverified');
        if (cb) cb.checked = true;
        invalidateProposal();
        doPreflight();
      },
      approval: (el) => handleApproval(el.dataset.kind || 'go'),
    }));
    offs.push(listen(body, 'input', '[data-run-field], [data-run-input]', (el) => {
      if (el.dataset.runInput) {
        model.inputs[el.dataset.runInput] = el.value;
        invalidatePreflight();
        return;
      }
      const f = el.dataset.runField;
      if (f === 'maxStages') {
        model.maxStages = el.value;
        model.maxStagesBad = !!(el.validity && el.validity.badInput);
        invalidatePreflight();
      } else if (f === 'reason') {
        model.reason = el.value;
        invalidateProposal();
      } else if (f === 'newProjectName') {
        model.newProjectName = el.value;
      }
    }));
    offs.push(listen(body, 'change', '[data-run-field]', (el) => {
      const f = el.dataset.runField;
      if (f === 'mode') {
        model.mode = el.value;
        invalidatePreflight();
        updateBindingUi();
      } else if (f === 'project') {
        model.projectId = el.value;
        invalidatePreflight();
      } else if (f === 'binding') {
        model.bindingId = el.value;
        invalidatePreflight();
        updateBindingUi();
      } else if (f === 'allowUnverified' || f === 'allowDirty') {
        model[f] = !!el.checked;
        if (f === 'allowUnverified') invalidatePreflight();
        else invalidateProposal();
      }
    }));
  }

  openModal({
    kicker: '运行命令与审批',
    title: '运行工作流',
    subtitle: (workflow.identity && workflow.identity.name) || wfId,
    size: 'xl',
    body: bodyHtml(),
    actions: footerActions(),
    onMount: (api) => {
      modalApi = api;
      bindEvents(api);
      updateBindingUi();
      updateResultArea();
      updateApprovalArea();
    },
    onClose: () => {
      offs.forEach((off) => {
        try {
          if (typeof off === 'function') off();
        } catch (_) {
          /* 忽略 */
        }
      });
      offs = [];
      modalApi = null;
    },
  });
}

export default openRunModal;
