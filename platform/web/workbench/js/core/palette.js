// 命令面板（⌘K）：所有页面、对象与动作都能在这里搜到并执行。
import { html, raw, listen } from './dom.js';
import { icon } from './icons.js';
import { esc } from './format.js';
import { registerOverlay, toast } from './ui.js';

const providers = new Set();
let openState = null;

export function registerCommands(provider) {
  providers.add(provider);
  return () => providers.delete(provider);
}

function collect() {
  const all = [];
  for (const provider of providers) {
    try {
      for (const cmd of provider() || []) {
        if (cmd && cmd.id && typeof cmd.run === 'function') all.push(cmd);
      }
    } catch (err) {
      console.error('[palette]', err);
    }
  }
  return all;
}

function match(cmd, q) {
  const title = String(cmd.title || '').toLowerCase();
  if (!q) return { score: (cmd.priority || 0) + 1, positions: [] };
  const direct = title.indexOf(q);
  if (direct >= 0) {
    const positions = [];
    for (let i = direct; i < direct + q.length; i += 1) positions.push(i);
    return { score: 100 - direct, positions };
  }
  let qi = 0;
  const positions = [];
  for (let i = 0; i < title.length && qi < q.length; i += 1) {
    if (title[i] === q[qi]) {
      positions.push(i);
      qi += 1;
    }
  }
  if (qi === q.length) {
    const spread = positions[positions.length - 1] - positions[0] - q.length + 1;
    return { score: 60 - spread, positions };
  }
  const hay = [cmd.group, cmd.hint, ...(cmd.keywords || [])].join(' ').toLowerCase();
  if (hay.includes(q)) return { score: 20, positions: [] };
  return null;
}

function highlight(text, positions) {
  if (!positions.length) return esc(text);
  let out = '';
  let last = 0;
  for (const p of positions) {
    out += esc(text.slice(last, p)) + '<mark>' + esc(text[p]) + '</mark>';
    last = p + 1;
  }
  return out + esc(text.slice(last));
}

export function isPaletteOpen() {
  return !!openState;
}

export function openPalette(initial = '') {
  if (openState) {
    openState.input.focus();
    return;
  }
  const el = document.createElement('div');
  el.className = 'palette';
  el.innerHTML = String(html`
    <div class="scrim" data-x="scrim"></div>
    <div class="palette-card" role="dialog" aria-label="命令面板">
      <div class="palette-input-row">
        ${icon('search', 17)}
        <input class="palette-input" type="text" placeholder="搜索页面、工作流、运行、Agent，或输入命令…" autocomplete="off" spellcheck="false" aria-label="命令面板输入">
        <kbd>esc</kbd>
      </div>
      <div class="palette-list" role="listbox"></div>
      <div class="palette-foot">
        <span><kbd>↑</kbd><kbd>↓</kbd> 选择</span>
        <span><kbd>↵</kbd> 执行</span>
        <span><kbd>esc</kbd> 关闭</span>
      </div>
    </div>`);

  const input = el.querySelector('.palette-input');
  const list = el.querySelector('.palette-list');
  const ctx = { items: [], active: 0, query: '' };

  function render() {
    const q = ctx.query;
    const scored = [];
    for (const cmd of collect()) {
      if (cmd.when && !cmd.when()) continue;
      const m = match(cmd, q);
      if (m) scored.push({ cmd, score: m.score, positions: m.positions });
    }
    scored.sort((a, b) => b.score - a.score || String(a.cmd.title).localeCompare(String(b.cmd.title), 'zh-CN'));
    // 按分组聚合：同组连续，分组顺序按最高分项首次出现的顺序，
    // 否则分数交错时同一个分组会被拆成多个同名分组头。
    const buckets = new Map();
    for (const item of scored.slice(0, 80)) {
      const key = item.cmd.group || '';
      if (!buckets.has(key)) buckets.set(key, []);
      buckets.get(key).push(item);
    }
    ctx.items = [...buckets.values()].flat();
    if (ctx.active >= ctx.items.length) ctx.active = 0;
    if (!ctx.items.length) {
      list.innerHTML = '<div class="palette-empty">没有匹配的命令</div>';
      return;
    }
    let out = '';
    let group = '';
    ctx.items.forEach((item, index) => {
      const cmd = item.cmd;
      if (cmd.group !== group) {
        group = cmd.group;
        out += '<div class="palette-group">' + esc(group || '其他') + '</div>';
      }
      out +=
        '<button type="button" role="option" class="palette-item' + (index === ctx.active ? ' active' : '') + '" data-index="' + index + '">' +
        icon(cmd.icon || 'arrow-right', 15).value +
        '<span class="palette-item-main"><div class="palette-item-title">' + highlight(String(cmd.title || ''), item.positions) + '</div>' +
        (cmd.hint ? '<div class="palette-item-hint">' + esc(cmd.hint) + '</div>' : '') +
        '</span>' +
        (cmd.keys ? '<span class="palette-item-keys">' + cmd.keys.split(' ').map((k) => '<kbd>' + esc(k) + '</kbd>').join('') + '</span>' : '') +
        '</button>';
    });
    list.innerHTML = out;
    const activeEl = list.querySelector('.palette-item.active');
    if (activeEl) activeEl.scrollIntoView({ block: 'nearest' });
  }

  function move(delta) {
    if (!ctx.items.length) return;
    ctx.active = (ctx.active + delta + ctx.items.length) % ctx.items.length;
    render();
  }

  async function run(index) {
    const item = ctx.items[index];
    if (!item) return;
    const cmd = item.cmd;
    if (!cmd.keepOpen) entry.close();
    try {
      await cmd.run();
    } catch (err) {
      toast(err?.message || String(err), 'bad');
    }
    if (cmd.keepOpen && openState) render();
  }

  const entry = registerOverlay(el, {
    onClose: () => {
      openState = null;
    },
  });
  openState = { el, input, ctx, render, close: entry.close };

  input.value = initial;
  ctx.query = initial.trim().toLowerCase();
  input.addEventListener('input', () => {
    ctx.query = input.value.trim().toLowerCase();
    ctx.active = 0;
    render();
  });
  input.addEventListener('keydown', (ev) => {
    if (ev.key === 'ArrowDown' || (ev.ctrlKey && ev.key === 'n')) {
      ev.preventDefault();
      move(1);
    } else if (ev.key === 'ArrowUp' || (ev.ctrlKey && ev.key === 'p')) {
      ev.preventDefault();
      move(-1);
    } else if (ev.key === 'PageDown') {
      ev.preventDefault();
      move(6);
    } else if (ev.key === 'PageUp') {
      ev.preventDefault();
      move(-6);
    } else if (ev.key === 'Enter') {
      ev.preventDefault();
      run(ctx.active);
    } else if (ev.key === 'Escape') {
      ev.preventDefault();
      entry.close();
    }
  });
  listen(el, 'click', '.palette-item', (item) => run(Number(item.dataset.index)));
  listen(el, 'mousemove', '.palette-item', (item) => {
    const index = Number(item.dataset.index);
    if (index !== ctx.active) {
      ctx.active = index;
      for (const node of list.querySelectorAll('.palette-item')) node.classList.toggle('active', node === item);
    }
  });
  el.querySelector('[data-x="scrim"]').addEventListener('click', () => entry.close());

  render();
  input.focus();
  input.select();
}

export { raw };
