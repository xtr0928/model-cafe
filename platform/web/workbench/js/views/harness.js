// Harness 启动台：每次打开自动探测本机 CLI，一键在终端里拉起。
import { html, acts, listen } from '../core/dom.js';
import { icon } from '../core/icons.js';
import { state } from '../core/state.js';
import { on } from '../core/bus.js';
import { fmtRelative, badge } from '../core/format.js';
import { callout, copyable, emptyState, errorBox, loadingBox, kv, sectionHead, bindCopy } from '../core/parts.js';
import { toast } from '../core/ui.js';
import { launchHarness, refreshDetect } from '../core/harness.js';

const TITLES = {
  demo: '内置演练', kimi: 'Kimi Code', mcode: 'MiniMax Code', qoder: 'Qoder CLI',
  zcode: 'ZCode', dsh: 'DSH', claude: 'Claude Code', codex: 'Codex',
};

export default {
  title: 'Harness 启动台',
  subtitle: '每次打开自动探测本机 CLI；点一下就在终端里拉起对应的 harness',
  scope: 'harness',

  async render(ctx) {
    const { container, cleanup } = ctx;
    const model = { list: [], detectedAt: '', loading: true, error: null, cwd: state.boot?.workspace || '' };

    function statusBadge(h) {
      if (h.simulated) return badge('内置演练', 'warn');
      return h.installed ? badge('已安装', 'ok') : badge('未安装', '');
    }

    function card(h) {
      const interactive = h.interactive_command || h.command || '';
      const acp = (h.acp_argv || h.argv || []).join(' ');
      const can = !!h.launchable;
      return html`
        <article class="card harness-card${can ? '' : ' is-off'}">
          <header class="card-head">
            <div class="card-head-main">
              <div class="card-title">${icon('terminal', 15)}<span>${h.label || TITLES[h.name] || h.name}</span><span class="badge mono">${h.name}</span></div>
              <div class="card-sub truncate" title="${h.path || ''}">${h.version ? 'v' + h.version + ' · ' : ''}${h.path || (h.installed ? '已就绪' : 'PATH 与 ~/.local/bin 里都没有')}</div>
            </div>
            ${statusBadge(h)}
          </header>
          <div class="card-body">
            ${h.simulated ? '' : kv([
              interactive ? ['交互命令', copyable(interactive)] : null,
              acp && acp !== interactive ? ['ACP 命令', copyable(acp)] : null,
            ])}
          </div>
          <footer class="card-foot">
            ${can
              ? html`
                  <button type="button" class="btn btn-primary btn-sm" data-act="launch" data-name="${h.name}" title="在 Terminal 新窗口运行 ${interactive}">${icon('external', 13)}在终端打开</button>
                  ${acp && acp !== interactive
                    ? html`<button type="button" class="btn btn-sm" data-act="launch-acp" data-name="${h.name}" title="运行协议模式：${acp}">ACP 模式</button>`
                    : ''}
                `
              : h.simulated
                ? html`<span class="hint">内置模拟器，没有可启动的 CLI</span>`
                : html`<span class="hint">安装后点「重新探测」</span>`}
          </footer>
        </article>`;
    }

    function render() {
      if (model.loading) {
        container.innerHTML = String(loadingBox('正在探测本机 harness…'));
        return;
      }
      if (model.error) {
        container.innerHTML = String(errorBox(model.error, { retry: true, title: '探测失败' }));
        return;
      }
      const ready = model.list.filter((h) => h.installed && !h.simulated);
      const off = model.list.filter((h) => !h.installed && !h.simulated);
      const sim = model.list.filter((h) => h.simulated);
      const dirs = [state.boot?.workspace, state.boot?.repo_root].filter(Boolean);
      container.innerHTML = String(html`
        <div class="harness-page">
          ${callout({
            toneName: 'info',
            title: '不用敲命令',
            text: '工作台启动时会探测 PATH 与 ~/.local/bin 里的 CLI。「在终端打开」会在 Terminal.app 新窗口里进入该 harness 的交互式界面；ACP 模式是平台自己驱动它时用的协议入口，排查问题时才需要。',
          })}
          <div class="toolbar mt-4">
            <label class="field row harness-cwd">
              <span class="label">工作目录</span>
              <input class="input input-sm mono" id="harnessCwd" list="harnessCwdList" value="${model.cwd}" placeholder="默认：工作台工作区" spellcheck="false">
              <datalist id="harnessCwdList">${dirs.map((d) => html`<option value="${d}"></option>`)}</datalist>
            </label>
            <span class="spacer"></span>
            <span class="hint">探测于 ${fmtRelative(model.detectedAt)}</span>
            <button type="button" class="btn btn-sm" data-act="detect">${icon('refresh', 13)}重新探测</button>
          </div>
          <section class="section mt-4">
            ${sectionHead('可直接启动', ready.length + ' 个')}
            ${ready.length
              ? html`<div class="harness-grid">${ready.map(card)}</div>`
              : emptyState({ ico: 'terminal', title: '没有探测到可启动的 CLI', sub: '安装任意一家 harness 后点「重新探测」。', small: true })}
          </section>
          ${off.length ? html`<section class="section">${sectionHead('未安装', off.length + ' 个')}<div class="harness-grid">${off.map(card)}</div></section>` : ''}
          ${sim.length ? html`<section class="section">${sectionHead('内置演练')}<div class="harness-grid">${sim.map(card)}</div></section>` : ''}
        </div>`);
    }

    async function load() {
      model.loading = true;
      model.error = null;
      render();
      try {
        const data = await refreshDetect();
        model.list = data.harnesses || [];
        model.detectedAt = data.detected_at;
      } catch (err) {
        model.error = err;
      }
      model.loading = false;
      render();
    }

    async function launch(name, mode) {
      const selector = '[data-act="' + (mode === 'acp' ? 'launch-acp' : 'launch') + '"][data-name="' + name + '"]';
      const btn = container.querySelector(selector);
      if (btn) btn.disabled = true;
      try {
        const res = await launchHarness(name, { mode, cwd: model.cwd });
        toast('已在终端打开 ' + name + '：' + res.command, 'ok', { title: res.cwd });
      } catch (err) {
        toast(err.message, 'bad', { title: '启动失败' });
      } finally {
        if (btn) btn.disabled = false;
      }
    }

    cleanup(acts(container, {
      detect: () => load(),
      retry: () => load(),
      launch: (el) => launch(el.dataset.name, 'interactive'),
      'launch-acp': (el) => launch(el.dataset.name, 'acp'),
    }));
    cleanup(bindCopy(container));
    cleanup(listen(container, 'input', '#harnessCwd', (el) => {
      model.cwd = el.value.trim();
    }));
    cleanup(on('detect:refresh', () => {
      if (model.loading) return;
      const detect = state.detect || {};
      model.list = detect.harnesses || [];
      model.detectedAt = detect.detected_at || '';
      render();
    }));

    if (state.detect) {
      model.list = state.detect.harnesses || [];
      model.detectedAt = state.detect.detected_at || '';
      model.loading = false;
      render();
    } else {
      await load();
    }
  },
};
