// API 客户端：统一错误、超时、取消与 GET 去重。
const inflight = new Map();

export class ApiError extends Error {
  constructor(message, info = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = info.status ?? 0;
    this.category = info.category || '';
    this.details = info.details || null;
    this.path = info.path || '';
    this.payload = info.payload || null;
    this.aborted = !!info.aborted;
  }
}

async function request(path, options = {}) {
  const method = options.method || 'GET';
  // 只有不带 signal 的调用才做去重：带 signal 的调用方要能独立取消，
  // 复用别人的请求会让取消信号互相污染（一个视图 abort 掉别人的请求）。
  const key = method === 'GET' && options.dedupe !== false && !options.signal ? path : null;
  if (key && inflight.has(key)) return inflight.get(key);

  const controller = new AbortController();
  const timeout = options.timeout ?? 30000;
  const timer = setTimeout(() => controller.abort(new Error('timeout')), timeout);
  let offSignal = null;
  if (options.signal) {
    if (options.signal.aborted) {
      controller.abort(options.signal.reason);
    } else {
      const onAbort = () => controller.abort(options.signal.reason);
      options.signal.addEventListener('abort', onAbort, { once: true });
      offSignal = () => options.signal.removeEventListener('abort', onAbort);
    }
  }

  const init = { method, headers: { Accept: 'application/json' }, signal: controller.signal };
  if (options.body !== undefined) {
    init.headers['Content-Type'] = 'application/json';
    init.body = JSON.stringify(options.body);
  }

  const promise = (async () => {
    let res;
    try {
      res = await fetch(path, init);
    } catch (err) {
      if (options.signal?.aborted) throw new ApiError('请求已取消', { aborted: true, path });
      if (controller.signal.aborted) throw new ApiError('请求超时（' + timeout + ' ms）', { status: 0, category: 'timeout', path });
      throw new ApiError('无法连接本地服务：' + (err?.message || err), { status: 0, category: 'network', path });
    } finally {
      clearTimeout(timer);
      if (offSignal) offSignal();
    }
    const text = await res.text();
    let data = null;
    try {
      data = text ? JSON.parse(text) : null;
    } catch (_) {
      data = null;
    }
    if (!res.ok) {
      const info = (data && data.error) || {};
      throw new ApiError(info.message || '请求失败（HTTP ' + res.status + '）', {
        status: res.status,
        category: info.category,
        details: info.details,
        payload: data,
        path,
      });
    }
    return data ?? {};
  })();

  if (key) {
    inflight.set(key, promise);
    const done = () => inflight.delete(key);
    promise.then(done, done);
  }
  return promise;
}

export const api = request;
export const get = (path, options) => request(path, { ...options, method: 'GET' });
export const post = (path, body, options) => request(path, { ...options, method: 'POST', body: body ?? {} });
export const put = (path, body, options) => request(path, { ...options, method: 'PUT', body: body ?? {} });
export const del = (path, options) => request(path, { ...options, method: 'DELETE' });

export function qs(params) {
  const sp = new URLSearchParams();
  for (const [key, value] of Object.entries(params || {})) {
    if (value === undefined || value === null || value === '') continue;
    sp.set(key, String(value));
  }
  const text = sp.toString();
  return text ? '?' + text : '';
}
