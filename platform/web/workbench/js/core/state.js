// 全局共享状态：只放跨视图都要用的东西，视图私有状态留在各自模块里。
import { emit } from './bus.js';

export const state = {
  ready: false,
  boot: null, // /api/bootstrap
  detect: null, // /api/harnesses/detect
  route: { name: 'overview', params: {}, query: new URLSearchParams(), path: '/overview' },
  live: { connected: false, lastSeq: 0 },
  pendingApprovals: 0,
  theme: 'light',
  railCollapsed: false,
  dockOpen: false,
};

export function setState(patch, topic = 'state') {
  Object.assign(state, patch);
  emit(topic, state);
}

export function boot() {
  return state.boot || {};
}

export function workflows() {
  return boot().workflows || [];
}

export function runs() {
  return boot().runs || [];
}

export function agents() {
  return boot().agents || [];
}

// 意图：命令面板或快捷键发起、但要等目标页面挂载后才能执行的动作。
let intent = null;
export function setIntent(value) {
  intent = value || null;
  // 已经停在目标页时 navigate() 不会触发路由，所以同时广播一次，
  // 让当前已挂载的视图能立刻消费意图（不适用就留给 takeIntent）。
  if (intent) emit('intent:set', intent);
}
export function takeIntent() {
  const value = intent;
  intent = null;
  return value;
}

export function harnessList() {
  return state.detect?.harnesses || boot().harnesses || [];
}
