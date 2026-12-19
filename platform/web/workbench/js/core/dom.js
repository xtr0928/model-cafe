// DOM 工具：安全 HTML 模板、事件委托、常用查询。
import { esc } from './format.js';

export class SafeHtml {
  constructor(value) {
    this.value = String(value);
  }
  toString() {
    return this.value;
  }
}

// 已经是安全 HTML 的片段（不要再转义）。
export function raw(value) {
  return new SafeHtml(value == null ? '' : String(value));
}

function render(value) {
  if (value == null || value === false || value === true) return '';
  if (value instanceof SafeHtml) return value.value;
  if (Array.isArray(value)) return value.map(render).join('');
  return esc(String(value));
}

// 标签模板：插值默认转义，SafeHtml 原样嵌入，数组自动拼接。
export function html(strings, ...values) {
  let out = strings[0];
  for (let i = 0; i < values.length; i += 1) out += render(values[i]) + strings[i + 1];
  return new SafeHtml(out);
}

export function setHtml(el, content) {
  el.innerHTML = String(content == null ? '' : content);
  return el;
}

export function frag(content) {
  const tpl = document.createElement('template');
  tpl.innerHTML = String(content == null ? '' : content);
  return tpl.content;
}

export function node(content) {
  return frag(content).firstElementChild;
}

export const qs = (selector, root = document) => root.querySelector(selector);
export const qsa = (selector, root = document) => Array.from(root.querySelectorAll(selector));

export function on(el, type, handler, options) {
  el.addEventListener(type, handler, options);
  return () => el.removeEventListener(type, handler, options);
}

export function clear(el) {
  while (el.firstChild) el.removeChild(el.firstChild);
  return el;
}

// 事件委托：带 data-act="名字" 的元素触发 handlers[名字](元素, 事件, dataset)。
export function acts(root, handlers, eventType = 'click') {
  const listener = (ev) => {
    const el = ev.target.closest('[data-act]');
    if (!el || !root.contains(el)) return;
    const handler = handlers[el.dataset.act];
    if (!handler) return;
    if (eventType === 'click' && (el.disabled || el.getAttribute('aria-disabled') === 'true')) return;
    handler(el, ev, el.dataset);
  };
  root.addEventListener(eventType, listener);
  return () => root.removeEventListener(eventType, listener);
}

// 给一组元素批量绑事件，返回清理函数。
export function listen(root, eventType, selector, handler, options) {
  const listener = (ev) => {
    const el = ev.target.closest(selector);
    if (el && root.contains(el)) handler(el, ev);
  };
  root.addEventListener(eventType, listener, options);
  return () => root.removeEventListener(eventType, listener, options);
}

export function setBusy(el, busy) {
  if (!el) return;
  el.toggleAttribute('aria-busy', !!busy);
  if (el.tagName === 'BUTTON') el.disabled = !!busy;
}
