// 极简事件总线：视图之间只通过主题通信，不互相引用。
const topics = new Map();

export function on(topic, handler) {
  let set = topics.get(topic);
  if (!set) topics.set(topic, (set = new Set()));
  set.add(handler);
  return () => set.delete(handler);
}

export function once(topic, handler) {
  const off = on(topic, (payload) => {
    off();
    handler(payload);
  });
  return off;
}

export function emit(topic, payload) {
  const set = topics.get(topic);
  if (!set) return;
  for (const handler of [...set]) {
    try {
      handler(payload);
    } catch (err) {
      console.error('[bus]', topic, err);
    }
  }
}
