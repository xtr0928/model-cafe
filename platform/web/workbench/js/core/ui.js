// 弹层、抽屉、确认框、提示条与全局忙碌指示。
import { html, setHtml } from './dom.js';
import { icon } from './icons.js';
import { esc } from './format.js';

const stack = [];
let toastHost = null;
let busyEl = null;
let busyCount = 0;

export function overlayDepth() {
  return stack.length;
}

export function topOverlay() {
  return stack[stack.length - 1] || null;
}

export function closeTopOverlay() {
  const top = topOverlay();
  if (top && top.dismissable !== false) {
    top.close();
    return true;
  }
  return false;
}

function overlays() {
  return document.getElementById('overlays');
}

// 挂一个弹层到栈里：Esc 关闭最上层，关闭后焦点回到原处。
export function registerOverlay(el, opts = {}) {
  const entry = { el, dismissable: opts.dismissable !== false, closed: false, onClose: opts.onClose || null };
  const prevFocus = document.activeElement;
  entry.close = () => {
    if (entry.closed) return;
    entry.closed = true;
    el.remove();
    const i = stack.indexOf(entry);
    if (i >= 0) stack.splice(i, 1);
    if (entry.onClose) entry.onClose();
    if (prevFocus && prevFocus !== document.body && document.contains(prevFocus)) {
      try {
        prevFocus.focus({ preventScroll: true });
      } catch (_) {
        /* 忽略 */
      }
    }
  };
  overlays().appendChild(el);
  stack.push(entry);
  return entry;
}

export function renderInto(el, content) {
  if (content == null) {
    el.innerHTML = '';
    return el;
  }
  if (content instanceof Node) {
    el.innerHTML = '';
    el.appendChild(content);
    return el;
  }
  if (typeof content === 'function') {
    el.innerHTML = '';
    content(el);
    return el;
  }
  return setHtml(el, content);
}

function actionClass(a) {
  return ['btn', a.kind ? 'btn-' + a.kind : '', a.size ? 'btn-' + a.size : '', a.block ? 'btn-block' : ''].filter(Boolean).join(' ');
}

function openSheet(kind, opts = {}) {
  const cardClass = kind === 'modal' ? 'modal-card' : 'drawer-panel';
  const headClass = kind === 'modal' ? 'modal-head' : 'drawer-head';
  const bodyClass = kind === 'modal' ? 'modal-body' : 'drawer-body';
  const footClass = kind === 'modal' ? 'modal-foot' : 'drawer-foot';
  const sizeClass = opts.size ? ' size-' + opts.size : '';
  const el = document.createElement('div');
  el.className = kind;
  el.setAttribute('role', 'dialog');
  el.setAttribute('aria-modal', 'true');
  el.innerHTML = String(html`
    <div class="scrim" data-x="scrim"></div>
    <section class="${cardClass}${sizeClass}">
      <header class="${headClass}">
        <div class="${kind === 'modal' ? 'modal-head-main' : 'drawer-head-main'}">
          ${opts.kicker ? html`<div class="modal-kicker">${opts.kicker}</div>` : ''}
          <h2 class="${kind === 'modal' ? 'modal-title' : 'modal-title'}">${opts.title || ''}</h2>
          ${opts.subtitle ? html`<div class="modal-sub">${opts.subtitle}</div>` : ''}
        </div>
        ${opts.dismissable === false ? '' : html`<button class="icon-btn" type="button" data-x="close" aria-label="关闭">${icon('x', 16)}</button>`}
      </header>
      <div class="${bodyClass}"></div>
      <footer class="${footClass}"></footer>
    </section>`);

  const card = el.querySelector('.' + cardClass);
  const body = el.querySelector('.' + bodyClass);
  const foot = el.querySelector('.' + footClass);
  const buttons = new Map();

  const api = {
    el,
    card,
    body,
    foot,
    close: () => entry.close(),
    setBody(content) {
      renderInto(body, content);
    },
    setTitle(text) {
      el.querySelector('h2').textContent = text;
    },
    setSubtitle(text) {
      let node = el.querySelector('.modal-sub');
      if (!node) {
        node = document.createElement('div');
        node.className = 'modal-sub';
        el.querySelector('h2').after(node);
      }
      node.textContent = text;
    },
    setActions(list) {
      foot.innerHTML = '';
      buttons.clear();
      for (const a of list || []) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = actionClass(a);
        b.dataset.action = a.id;
        if (a.disabled) b.disabled = true;
        if (a.title) b.title = a.title;
        b.innerHTML = String(html`${a.icon ? icon(a.icon, 14) : ''}<span>${a.label}</span>`);
        foot.appendChild(b);
        buttons.set(a.id, { a, b });
      }
      foot.hidden = !(list && list.length);
    },
    setBusy(flag, activeId) {
      for (const [id, item] of buttons) {
        item.b.disabled = !!flag || !!item.a.disabled;
        const spinner = item.b.querySelector('.spinner');
        if (flag && id === activeId) {
          if (!spinner) item.b.prepend(Object.assign(document.createElement('span'), { className: 'spinner' }));
        } else if (spinner) {
          spinner.remove();
        }
      }
    },
  };

  const entry = registerOverlay(el, { dismissable: opts.dismissable !== false, onClose: opts.onClose });
  renderInto(body, opts.body);
  api.setActions(opts.actions || []);

  foot.addEventListener('click', async (ev) => {
    const b = ev.target.closest('button[data-action]');
    if (!b) return;
    const item = buttons.get(b.dataset.action);
    if (!item || b.disabled) return;
    const { a } = item;
    if (!a.onClick) {
      entry.close();
      return;
    }
    api.setBusy(true, a.id);
    try {
      const result = await a.onClick(api);
      if (result !== false && a.close !== false) entry.close();
    } catch (err) {
      toast(err?.message || String(err), 'bad');
    } finally {
      if (!entry.closed) api.setBusy(false);
    }
  });

  el.addEventListener('click', (ev) => {
    const x = ev.target.closest('[data-x]');
    if (!x) return;
    if (x.dataset.x === 'close' || (x.dataset.x === 'scrim' && opts.dismissable !== false)) entry.close();
  });

  if (opts.onMount) opts.onMount(api);
  const focusTarget =
    body.querySelector('[data-autofocus]') ||
    body.querySelector('input:not([disabled]), textarea:not([disabled]), select:not([disabled])') ||
    foot.querySelector('.btn-primary, .btn-danger');
  if (focusTarget) {
    try {
      focusTarget.focus({ preventScroll: true });
    } catch (_) {
      /* 忽略 */
    }
  }
  return api;
}

export function openModal(opts = {}) {
  return openSheet('modal', opts);
}

export function openDrawer(opts = {}) {
  return openSheet('drawer', opts);
}

export function confirmDialog(opts = {}) {
  return new Promise((resolve) => {
    let settled = false;
    const done = (value) => {
      if (settled) return;
      settled = true;
      resolve(value);
    };
    openModal({
      title: opts.title || '确认操作',
      body: html`
        <div class="flex-col gap-3">
          <div>${opts.message || ''}</div>
          ${opts.detail ? html`<pre class="pre">${opts.detail}</pre>` : ''}
          ${opts.note ? html`<div class="hint">${opts.note}</div>` : ''}
        </div>`,
      actions: [
        { id: 'cancel', label: opts.cancelLabel || '取消', kind: 'ghost', onClick: () => done(false) },
        { id: 'ok', label: opts.confirmLabel || '确认', kind: opts.danger ? 'danger' : 'primary', onClick: () => done(true) },
      ],
      onClose: () => done(false),
    });
  });
}

export function toast(message, kind = '', opts = {}) {
  if (!toastHost) {
    toastHost = document.createElement('div');
    toastHost.className = 'toasts';
    toastHost.setAttribute('role', 'status');
    toastHost.setAttribute('aria-live', 'polite');
    document.body.appendChild(toastHost);
  }
  const el = document.createElement('div');
  el.className = 'toast ' + kind;
  const ico = kind === 'ok' ? 'check' : kind === 'bad' || kind === 'warn' ? 'alert' : 'info';
  el.innerHTML = String(html`
    <span class="toast-ico">${icon(ico, 15)}</span>
    <div class="toast-body">
      ${opts.title ? html`<div class="strong">${opts.title}</div>` : ''}
      <div>${message}</div>
    </div>
    <button class="toast-x" type="button" aria-label="关闭">${icon('x', 13)}</button>`);
  const remove = () => {
    if (el.dataset.gone) return;
    el.dataset.gone = '1';
    el.classList.add('leaving');
    setTimeout(() => el.remove(), 220);
  };
  el.querySelector('.toast-x').addEventListener('click', remove);
  toastHost.appendChild(el);
  setTimeout(remove, opts.timeout ?? (kind === 'bad' ? 6500 : 3600));
  return remove;
}

export function busy(delta) {
  busyCount = Math.max(0, busyCount + delta);
  if (!busyEl) {
    busyEl = document.createElement('div');
    busyEl.className = 'busy-bar';
    document.body.appendChild(busyEl);
  }
  busyEl.classList.toggle('on', busyCount > 0);
}

export async function withBusy(promise) {
  busy(1);
  try {
    return await promise;
  } finally {
    busy(-1);
  }
}

export { esc };
