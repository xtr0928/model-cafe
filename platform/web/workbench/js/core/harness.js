// harness 探测与启动：启动台页面、侧栏与命令面板共用。
import { get, post } from './api.js';
import { setState } from './state.js';

export async function refreshDetect() {
  const data = await get('/api/harnesses/detect');
  setState({ detect: data }, 'detect:refresh');
  return data;
}

export async function launchHarness(name, opts = {}) {
  const body = { harness: name, mode: opts.mode || 'interactive' };
  if (opts.cwd) body.cwd = opts.cwd;
  return post('/api/harnesses/launch', body);
}
