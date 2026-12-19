// 格式化与展示工具。
import { raw } from './dom.js';

export function esc(value) {
  return String(value == null ? '' : value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

export function pretty(value, space = 2) {
  try {
    return JSON.stringify(value, null, space);
  } catch (_) {
    return String(value);
  }
}

export function shortId(id, n = 10) {
  const text = String(id || '');
  if (text.length <= n + 6) return text;
  return text.slice(0, n) + '…' + text.slice(-4);
}

function pad(n) {
  return String(n).padStart(2, '0');
}

export function fmtTime(value, withSeconds = true) {
  if (!value) return '—';
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return String(value);
  const base = d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes());
  return withSeconds ? base + ':' + pad(d.getSeconds()) : base;
}

export function fmtClock(value) {
  if (!value) return '—';
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return String(value);
  return pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds());
}

export function fmtRelative(value) {
  if (!value) return '—';
  const t = new Date(value).getTime();
  if (Number.isNaN(t)) return String(value);
  const diff = (Date.now() - t) / 1000;
  if (diff < 0) return '刚刚';
  if (diff < 10) return '刚刚';
  if (diff < 60) return Math.floor(diff) + ' 秒前';
  if (diff < 3600) return Math.floor(diff / 60) + ' 分钟前';
  if (diff < 86400) return Math.floor(diff / 3600) + ' 小时前';
  if (diff < 86400 * 7) return Math.floor(diff / 86400) + ' 天前';
  return fmtTime(value, false);
}

export function fmtDuration(ms) {
  const n = Number(ms || 0);
  if (!n) return '—';
  if (n < 1000) return Math.round(n) + ' ms';
  if (n < 60000) return (n / 1000).toFixed(1) + ' s';
  // 先归一成总秒数再拆分，避免 119600ms 这类边界值显示成「1 分 60 秒」。
  const total = Math.round(n / 1000);
  const m = Math.floor(total / 60);
  const s = total % 60;
  if (m < 60) return m + ' 分 ' + s + ' 秒';
  return Math.floor(m / 60) + ' 小时 ' + (m % 60) + ' 分';
}

export function fmtBytes(n) {
  const v = Number(n || 0);
  if (v < 1024) return v + ' B';
  if (v < 1048576) return (v / 1024).toFixed(1) + ' KiB';
  if (v < 1073741824) return (v / 1048576).toFixed(1) + ' MiB';
  return (v / 1073741824).toFixed(2) + ' GiB';
}

export function fmtNumber(n) {
  return Number(n || 0).toLocaleString('zh-CN');
}

const TONE_OK = new Set(['succeeded', 'success', 'executed', 'granted', 'passed', 'ok', 'approved', 'completed', 'online', 'verified', 'installed', 'done', 'ready', 'valid']);
const TONE_BAD = new Set(['failed', 'failure', 'blocked', 'rejected', 'conflict', 'denied', 'cancelled', 'canceled', 'error', 'timeout', 'missing', 'offline', 'invalid', 'broken', 'expired', 'aborted']);
const TONE_WARN = new Set(['running', 'executing', 'active', 'starting', 'dispatching', 'gating', 'proposed', 'pending', 'waiting_human', 'waiting_permission', 'retry_wait', 'cancelling', 'canceling', 'queued', 'unverified', 'partial', 'in_progress', 'review', 'busy']);
const TONE_INFO = new Set(['created', 'initialized', 'checked', 'bound', 'info', 'draft', 'archived', 'idle', 'skipped', 'not_run']);

export function tone(value) {
  const key = String(value || '').toLowerCase();
  if (TONE_OK.has(key)) return 'ok';
  if (TONE_BAD.has(key)) return 'bad';
  if (TONE_WARN.has(key)) return 'warn';
  if (TONE_INFO.has(key)) return 'info';
  return '';
}

const LABELS = {
  succeeded: '成功', success: '成功', executed: '已执行', granted: '已放行', passed: '通过', ok: '正常',
  approved: '已批准', completed: '完成', online: '在线', verified: '已验证', installed: '已安装', done: '完成', ready: '就绪', valid: '有效',
  failed: '失败', failure: '失败', blocked: '阻塞', rejected: '已拒绝', conflict: '冲突', denied: '已拒绝',
  cancelled: '已取消', canceled: '已取消', error: '错误', timeout: '超时', missing: '缺失', offline: '离线', invalid: '无效', broken: '损坏', expired: '已失效', aborted: '已中止',
  running: '运行中', executing: '执行中', active: '活跃', starting: '启动中', dispatching: '派发中', gating: '门禁中',
  proposed: '待批准', pending: '待处理', waiting_human: '等待人类', waiting_permission: '等待授权', retry_wait: '等待重试',
  cancelling: '取消中', canceling: '取消中', queued: '排队中', unverified: '未验证', partial: '部分', in_progress: '进行中', review: '评审中', busy: '忙碌',
  created: '已创建', initialized: '已初始化', checked: '已检查', bound: '已绑定', info: '信息', draft: '草稿', archived: '已归档', idle: '空闲', skipped: '跳过', not_run: '未运行',
  ended: '已结束', unknown: '未知', none: '无', simulated: '内置演练',
};

export function stateLabel(value) {
  const key = String(value || '').toLowerCase();
  return LABELS[key] || String(value || '—');
}

export function badge(text, cls = '') {
  return raw('<span class="badge ' + esc(cls) + '">' + esc(text || '—') + '</span>');
}

export function stateBadge(value, opts = {}) {
  const key = String(value || 'unknown');
  const cls = tone(key);
  const label = opts.raw ? key : stateLabel(key);
  return raw(
    '<span class="badge ' + esc(cls) + '" title="' + esc(key) + '">' +
    (opts.dot === false ? '' : '<i class="dot ' + esc(cls) + '"></i>') +
    esc(label) + '</span>'
  );
}

export function copyText(text) {
  const value = String(text ?? '');
  if (navigator.clipboard?.writeText) return navigator.clipboard.writeText(value);
  const ta = document.createElement('textarea');
  ta.value = value;
  ta.style.position = 'fixed';
  ta.style.opacity = '0';
  document.body.appendChild(ta);
  ta.select();
  try {
    document.execCommand('copy');
    return Promise.resolve();
  } catch (err) {
    return Promise.reject(err);
  } finally {
    ta.remove();
  }
}

// 统一的 unified diff 渲染（输入是 git 风格的 diff 文本）。
export function diffHtml(text) {
  const lines = String(text || '').split('\n');
  const rows = [];
  let oldNo = 0;
  let newNo = 0;
  for (const line of lines) {
    let cls = '';
    let no = '';
    let body = line;
    const m = /^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@/.exec(line);
    if (m) {
      cls = 'hunk';
      oldNo = Number(m[1]);
      newNo = Number(m[2]);
    } else if (line.startsWith('+') && !line.startsWith('+++')) {
      cls = 'add';
      no = String(newNo++);
    } else if (line.startsWith('-') && !line.startsWith('---')) {
      cls = 'del';
      no = String(oldNo++);
    } else if (line.startsWith('---') || line.startsWith('+++') || line.startsWith('diff ') || line.startsWith('index ')) {
      cls = 'hunk';
    } else {
      oldNo += 1;
      newNo += 1;
      no = String(newNo - 1);
    }
    rows.push('<div class="diff-line ' + cls + '"><span class="n">' + esc(no) + '</span><span class="t">' + esc(body) + '</span></div>');
  }

  return raw('<div class="diff">' + rows.join('') + '</div>');
}

// 校验文案里按「整词」找节点 id：n_stage_1 不会被 n_stage_10 命中，
// 但 n_stage_1.out 这种「节点.端口」引用要能命中。
const idMatchers = new Map();
export function mentionsId(message, id) {
  const key = String(id || '');
  if (!key) return false;
  let re = idMatchers.get(key);
  if (!re) {
    if (idMatchers.size > 500) idMatchers.clear();
    const escaped = key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    re = new RegExp('(^|[^\\w-])' + escaped + '(?![\\w-])');
    idMatchers.set(key, re);
  }
  return re.test(String(message || ''));
}
