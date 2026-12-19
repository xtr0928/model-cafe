// 哈希路由：#/runs/run_x?tab=timeline。支持 :param 占位。
const routes = [];

export function defineRoute(pattern, view) {
  const keys = [];
  const regexText = pattern.replace(/:([A-Za-z_]+)/g, (_, key) => {
    keys.push(key);
    return '([^/]+)';
  });
  routes.push({
    pattern,
    name: pattern.split('/').filter(Boolean)[0] || 'overview',
    regex: new RegExp('^' + regexText + '$'),
    keys,
    view,
  });
}

export function parseHash(hash) {
  const text = String(hash || '').replace(/^#/, '') || '/overview';
  const [pathPart, queryPart] = text.split('?');
  const path = pathPart.startsWith('/') ? pathPart : '/' + pathPart;
  return { path, query: new URLSearchParams(queryPart || '') };
}

export function resolve(hash) {
  const { path, query } = parseHash(hash);
  for (const route of routes) {
    const m = route.regex.exec(path);
    if (!m) continue;
    const params = {};
    try {
      route.keys.forEach((key, i) => {
        params[key] = decodeURIComponent(m[i + 1]);
      });
    } catch (_) {
      // 畸形百分号编码（#/runs/%）：当作「页面不存在」，不要让路由更新中断。
      return null;
    }
    return { name: route.name, pattern: route.pattern, path, params, query, view: route.view };
  }
  return null;
}

export function navigate(path, opts = {}) {
  const target = path.startsWith('#') ? path : '#' + (path.startsWith('/') ? path : '/' + path);
  if (location.hash === target) return;
  if (opts.replace) {
    const url = location.href.split('#')[0] + target;
    history.replaceState(null, '', url);
    window.dispatchEvent(new HashChangeEvent('hashchange'));
  } else {
    location.hash = target;
  }
}

export function startRouter(onRoute) {
  window.addEventListener('hashchange', () => onRoute(resolve(location.hash)));
  onRoute(resolve(location.hash));
}

export function routesList() {
  return routes;
}

// 离开守卫：编辑器有未保存修改时，路由切换前先问一句；返回 false 就留在原地。
let leaveGuard = null;
export function setLeaveGuard(fn) {
  leaveGuard = typeof fn === 'function' ? fn : null;
}
export function getLeaveGuard() {
  return leaveGuard;
}
