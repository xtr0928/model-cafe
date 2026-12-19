// 实时事件流（SSE）：事件是事实源，页面只是投影。
import { emit } from './bus.js';
import { state, setState } from './state.js';
import { get } from './api.js';

let source = null;
let pending = [];
let flushTimer = null;
let countsTimer = null;

function setConnected(connected) {
  if (state.live.connected === connected) return;
  state.live.connected = connected;
  emit('live:status', state.live);
}

function scheduleFlush() {
  if (flushTimer) return;
  flushTimer = setTimeout(() => {
    flushTimer = null;
    const batch = pending;
    pending = [];
    emit('live:batch', batch);
    scheduleCounts();
  }, 160);
}

function scheduleCounts() {
  if (countsTimer) return;
  countsTimer = setTimeout(() => {
    countsTimer = null;
    refreshCounts();
  }, 1200);
}

export async function refreshCounts() {
  try {
    const data = await get('/api/approvals');
    const count = data.count ?? (data.approvals || []).length;
    if (count !== state.pendingApprovals) {
      setState({ pendingApprovals: count }, 'approvals:count');
    }
  } catch (_) {
    /* 计数失败不影响主流程 */
  }
}

export function connect() {
  if (source) source.close();
  const url = '/api/events/stream?after=' + (state.live.lastSeq || 0);
  source = new EventSource(url);
  source.onopen = () => setConnected(true);
  source.onerror = () => setConnected(false);
  source.onmessage = (msg) => {
    let ev;
    try {
      ev = JSON.parse(msg.data);
    } catch (_) {
      return;
    }
    // 按 seq 去重：断线重连时服务端可能从旧位置重放，已经处理过的事件一律丢弃，
    // 否则每次重连都会把整本事件账本重新广播一遍，触发各视图整页重载。
    if (typeof ev.seq === 'number') {
      if (ev.seq <= (state.live.lastSeq || 0)) return;
      state.live.lastSeq = ev.seq;
    }
    pending.push(ev);
    emit('live:event', ev);
    scheduleFlush();
  };
}

export function startLive() {
  connect();
  refreshCounts();
  setInterval(refreshCounts, 10000);
}
