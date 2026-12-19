// 共享展示部件：各视图用它们拼页面，保证视觉与交互一致。
import { html } from './dom.js';
import { icon } from './icons.js';
import { pretty, copyText } from './format.js';
import { listen, raw } from './dom.js';
import { toast } from './ui.js';

export function emptyState({ ico = 'inbox', title, sub = '', actions = '', small = false } = {}) {
  return html`
    <div class="empty${small ? ' pad-sm' : ''}">
      <div class="empty-ico">${icon(ico, 20)}</div>
      <div class="empty-title">${title}</div>
      ${sub ? html`<div class="empty-sub">${sub}</div>` : ''}
      ${actions ? html`<div class="empty-actions">${actions}</div>` : ''}
    </div>`;
}

export function loadingBox(text = '加载中…') {
  return html`<div class="loading"><span class="spinner"></span>${text}</div>`;
}

export function errorBox(err, opts = {}) {
  const message = err?.message || String(err || '未知错误');
  const detail = err?.details ? pretty(err.details) : '';
  return html`
    <div class="error-box">
      <div class="error-box-title">${icon('alert', 15)}${opts.title || '出错了'}</div>
      <div class="mt-1 break">${message}</div>
      ${detail ? html`<pre class="pre">${detail}</pre>` : ''}
      ${opts.retry ? html`<div class="mt-3"><button type="button" class="btn btn-sm" data-act="retry">${icon('refresh', 13)}重试</button></div>` : ''}
    </div>`;
}

export function statTile({ label, value, sub = '', toneName = '', ico = '', act = '', data = '' } = {}) {
  const tag = act ? 'button' : 'div';
  return html`
    <${tag} class="stat${toneName ? ' tone-' + toneName : ''}${act ? ' click' : ''}"${act ? raw(' data-act="' + act + '"') : ''}${data ? raw(' ' + data) : ''}${act ? ' type="button"' : ''}>
      <span class="stat-label">${ico ? icon(ico, 13) : ''}${label}</span>
      <span class="stat-value">${value}</span>
      ${sub ? html`<span class="stat-sub">${sub}</span>` : ''}
    </${tag}>`;
}

export function kv(rows) {
  return html`<dl class="kv">${rows.filter(Boolean).map(([k, v]) => html`<dt>${k}</dt><dd>${v}</dd>`)}</dl>`;
}

export function copyable(text, label) {
  return html`<span class="copyable"><span>${label ?? text}</span><button type="button" data-copy="${text}" title="复制" aria-label="复制">${icon('copy', 12)}</button></span>`;
}

export function sectionHead(title, right = '') {
  return html`<div class="section-head"><span class="section-title">${title}</span>${right ? html`<span class="right flex gap-2">${right}</span>` : ''}</div>`;
}

export function jsonBlock(value) {
  return html`<pre class="pre">${pretty(value)}</pre>`;
}

export function tabs({ items, active, act = 'tab', extra = '' } = {}) {
  return html`
    <div class="tabs" role="tablist">
      ${items.map((t) =>
        html`<button type="button" role="tab" class="tab${t.id === active ? ' active' : ''}" aria-selected="${t.id === active}" data-act="${act}" data-id="${t.id}"${t.disabled ? ' disabled' : ''}>
          ${t.icon ? icon(t.icon, 14) : ''}<span>${t.label}</span>${t.count !== undefined ? html`<span class="count">${t.count}</span>` : ''}
        </button>`
      )}
      ${extra}
    </div>`;
}

export function pane({ title = '', ico = '', actions = '', body, foot = '', cls = '', bodyCls = '', id = '' } = {}) {
  return html`
    <section class="pane ${cls}"${id ? raw(' id="' + id + '"') : ''}>
      ${title || actions ? html`
        <header class="pane-head">
          <span class="pane-title">${ico ? icon(ico, 15) : ''}<span class="truncate">${title}</span></span>
          ${actions ? html`<span class="right">${actions}</span>` : ''}
        </header>` : ''}
      <div class="pane-body ${bodyCls}">${body}</div>
      ${foot ? html`<footer class="pane-foot">${foot}</footer>` : ''}
    </section>`;
}

export function callout({ toneName = '', title = '', text = '', ico = '', actions = '' } = {}) {
  const iconName = ico || (toneName === 'ok' ? 'check' : toneName === 'bad' || toneName === 'warn' ? 'alert' : 'info');
  return html`
    <div class="callout ${toneName}">
      ${icon(iconName, 16)}
      <div class="callout-main">
        ${title ? html`<div class="callout-title">${title}</div>` : ''}
        ${text ? html`<div>${text}</div>` : ''}
        ${actions ? html`<div class="mt-2 flex gap-2">${actions}</div>` : ''}
      </div>
    </div>`;
}

export function avatar(kind, text, large = false) {
  return html`<span class="avatar ${kind}${large ? ' lg' : ''}">${String(text || '?').slice(0, 2).toUpperCase()}</span>`;
}

export function progress(pct, toneName = '') {
  const value = Math.max(0, Math.min(100, Number(pct || 0)));
  return html`<div class="progress"><div class="progress-bar ${toneName}" style="width:${value}%"></div></div>`;
}

export function meter(value, max, toneName = '') {
  const n = Math.max(0, Math.min(Number(max || 0), Number(value || 0)));
  const segs = [];
  for (let i = 0; i < Number(max || 0); i += 1) segs.push(html`<i class="${i < n ? 'on ' + toneName : ''}"></i>`);
  return html`<span class="meter" title="${n}/${max}">${segs}</span>`;
}

export function bindCopy(root) {
  return listen(root, 'click', '[data-copy]', (el) => {
    copyText(el.dataset.copy).then(
      () => toast('已复制到剪贴板', 'ok'),
      () => toast('复制失败', 'bad')
    );
  });
}
