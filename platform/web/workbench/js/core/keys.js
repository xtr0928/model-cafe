// 全局快捷键：单键、组合键（mod = ⌘/Ctrl）与两段式序列（g o）。
// 规则：
// - 文本输入框里只放行显式 allowInInput 的绑定和全局 mod 组合（⌘K / ⌘J / ⌘⇧L / ⌘⇧R / Esc），
//   视图自己的单键与 mod 组合一律不触发、不 preventDefault，避免劫持文本复制粘贴撤销。
// - 焦点在按钮 / 链接 / 复选框等控件上时，Enter、空格、方向键、退格等交给控件自己处理。
import { overlayDepth, closeTopOverlay } from './ui.js';
import { emit } from './bus.js';

const bindings = [];
let scope = 'global';
let pending = null;
let pendingTimer = null;
let pendingStep = 1;

const MODIFIER_KEYS = new Set(['Meta', 'Control', 'Alt', 'Shift']);
// 控件自己要用、不能被视图快捷键抢走的键。
const CONTROL_KEYS = new Set([
  'enter', 'space', 'backspace', 'delete', 'tab', 'home', 'end',
  'pageup', 'pagedown', 'arrowleft', 'arrowright', 'arrowup', 'arrowdown',
]);
const TEXT_INPUT_TYPES = new Set(['text', 'search', 'url', 'tel', 'email', 'password', 'number', 'date', 'time', 'datetime-local', 'month', 'week']);

function normalizeKey(key) {
  if (key === ' ') return 'space';
  return String(key).toLowerCase();
}

function normalizeStep(step) {
  const parts = step.split('+').map((s) => s.trim().toLowerCase()).filter(Boolean);
  const mods = [];
  let key = '';
  for (const part of parts) {
    if (part === 'mod' || part === 'cmd' || part === 'ctrl') mods.push('mod');
    else if (part === 'alt' || part === 'option') mods.push('alt');
    else if (part === 'shift') mods.push('shift');
    else key = part;
  }
  const order = { mod: 0, alt: 1, shift: 2 };
  mods.sort((a, b) => order[a] - order[b]);
  return mods.concat(key ? [key] : []).join('+');
}

function comboOf(ev) {
  if (MODIFIER_KEYS.has(ev.key)) return null;
  const parts = [];
  if (ev.metaKey || ev.ctrlKey) parts.push('mod');
  if (ev.altKey) parts.push('alt');
  if (ev.shiftKey) parts.push('shift');
  parts.push(normalizeKey(ev.key));
  return parts.join('+');
}

// 正在输入文本的元素：这些元素里视图快捷键一律让路。
function isEditable(el) {
  if (!el) return false;
  if (el.isContentEditable) return true;
  const tag = el.tagName;
  if (tag === 'TEXTAREA' || tag === 'SELECT') return true;
  if (tag === 'INPUT') return TEXT_INPUT_TYPES.has((el.type || 'text').toLowerCase());
  return false;
}

// 本身可交互的控件：Enter / 空格 / 方向键 / 退格要留给控件。
function isControl(el) {
  if (!el || isEditable(el)) return false;
  const tag = el.tagName;
  if (tag === 'BUTTON' || tag === 'A' || tag === 'SUMMARY' || tag === 'OPTION') return true;
  if (tag === 'INPUT') return true;
  const role = el.getAttribute && el.getAttribute('role');
  return role === 'button' || role === 'link' || role === 'tab' || role === 'menuitem' || role === 'checkbox' || role === 'radio' || role === 'switch';
}

function active(binding) {
  return binding.scope === 'global' || binding.scope === scope;
}

function clearPending() {
  pending = null;
  if (pendingTimer) {
    clearTimeout(pendingTimer);
    pendingTimer = null;
  }
}

function fire(binding, ev) {
  try {
    const result = binding.handler(ev);
    if (result && typeof result.catch === 'function') result.catch((err) => console.error('[keys]', binding.combo, err));
  } catch (err) {
    console.error('[keys]', binding.combo, err);
  }
}

function onKeyDown(ev) {
  if (ev.isComposing) return;
  const combo = comboOf(ev);
  if (!combo) return;
  const key = normalizeKey(ev.key);
  // Shift 只影响符号键（? / + / _）：只有符号键才允许退到去掉 shift 的组合，
  // Shift+字母 不能当成普通字母触发（否则 Shift+R 会触发全局刷新）。
  const bare = ev.shiftKey && key.length === 1 && !/[a-z0-9]/i.test(key)
    ? combo.split('+').filter((part) => part !== 'shift').join('+')
    : null;

  if (overlayDepth() > 0) {
    if (combo === 'escape' && !ev.shiftKey) {
      ev.preventDefault();
      closeTopOverlay();
    }
    return;
  }

  const target = ev.target;
  const editable = isEditable(target);
  const control = !editable && isControl(target);

  if (pending) {
    const binding = pending;
    const step = binding.steps[pendingStep];
    if (combo === 'escape') {
      clearPending();
      ev.preventDefault();
      return;
    }
    // 序列的第二键在输入框里不触发导航，也不吞字。
    if ((combo === step || bare === step) && !editable) {
      clearPending();
      ev.preventDefault();
      fire(binding, ev);
      return;
    }
    clearPending();
  }

  let candidates = bindings.filter((b) => active(b) && b.steps[0] === combo);
  if (!candidates.length && bare) candidates = bindings.filter((b) => active(b) && b.steps[0] === bare);
  if (!candidates.length) return;

  let allowed;
  if (editable) {
    allowed = candidates.filter((b) => b.allowInInput || (b.scope === 'global' && combo.includes('mod')));
  } else if (control && CONTROL_KEYS.has(key)) {
    allowed = candidates.filter((b) => b.allowInInput);
  } else {
    allowed = candidates;
  }
  if (!allowed.length) return;

  ev.preventDefault();
  const seq = allowed.find((b) => b.steps.length > 1);
  if (seq) {
    pending = seq;
    pendingStep = 1;
    pendingTimer = setTimeout(clearPending, 1200);
    return;
  }
  fire(allowed[0], ev);
}

export function bindKey(combo, handler, opts = {}) {
  const steps = combo.trim().split(/\s+/).map(normalizeStep);
  const binding = {
    combo,
    steps,
    handler,
    scope: opts.scope || 'global',
    description: opts.description || '',
    group: opts.group || '通用',
    allowInInput: !!opts.allowInInput,
  };
  bindings.push(binding);
  return () => {
    const i = bindings.indexOf(binding);
    if (i >= 0) bindings.splice(i, 1);
  };
}

export function setScope(name) {
  scope = name || 'global';
}

export function currentScope() {
  return scope;
}

export function listBindings() {
  return bindings.filter(active).filter((b) => b.description);
}

export function startKeys() {
  document.addEventListener('keydown', onKeyDown, true);
  // 焦点或指针一动就取消待命序列，避免点进输入框后第二键误触发导航。
  window.addEventListener('pointerdown', clearPending, true);
  window.addEventListener('focusin', clearPending, true);
  bindKey('Escape', () => emit('keys:escape'), { description: '关闭弹层 / 取消选择', allowInInput: true });
}

export function comboLabel(combo) {
  const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent || '');
  return combo
    .trim()
    .split(/\s+/)
    .map((step) =>
      step
        .split('+')
        .map((part) => {
          const p = part.toLowerCase();
          if (p === 'mod') return isMac ? '⌘' : 'Ctrl';
          if (p === 'alt') return isMac ? '⌥' : 'Alt';
          if (p === 'shift') return isMac ? '⇧' : 'Shift';
          if (p === 'escape') return 'esc';
          if (p === 'enter') return '↵';
          if (p === 'space') return '空格';
          if (p === 'arrowup') return '↑';
          if (p === 'arrowdown') return '↓';
          if (p === 'arrowleft') return '←';
          if (p === 'arrowright') return '→';
          if (p === 'delete' || p === 'backspace') return p === 'delete' ? 'Del' : '⌫';
          return p.length === 1 ? p.toUpperCase() : part;
        })
        .join('')
    )
    .join(' ');
}
