// 内联 SVG 图标集（24x24 线性图标，颜色跟随 currentColor）。
import { SafeHtml } from './dom.js';

const P = {
  home: 'M3 10.5 12 3l9 7.5M5.5 9v10.5h13V9',
  workflow: 'M5 6a2 2 0 1 0 .01 0M19 12a2 2 0 1 0 .01 0M5 18a2 2 0 1 0 .01 0M7 6h4a3 3 0 0 1 3 3v1M7 18h4a3 3 0 0 0 3-3v-1',
  play: 'M7 4.5v15l12-7.5z',
  stop: 'M6.5 6.5h11v11h-11z',
  bot: 'M7 9h10a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-6a2 2 0 0 1 2-2zM12 4v5M9 13v1.5M15 13v1.5M3 12v3M21 12v3',
  'shield-check': 'M12 3l7 3v5.5c0 4.2-2.9 7.6-7 9.5-4.1-1.9-7-5.3-7-9.5V6zM8.8 12.2l2.3 2.3 4.2-4.4',
  share: 'M8 12l8-4.5M8 12l8 4.5M18 5a2.2 2.2 0 1 1 0 4.4 2.2 2.2 0 0 1 0-4.4zM6 9.8a2.2 2.2 0 1 1 0 4.4 2.2 2.2 0 0 1 0-4.4zM18 14.6a2.2 2.2 0 1 1 0 4.4 2.2 2.2 0 0 1 0-4.4z',
  plug: 'M9 3v5M15 3v5M6.5 8h11v3.5a5.5 5.5 0 0 1-11 0zM12 17v4',
  sliders: 'M4 7h9M17 7h3M4 17h3M11 17h9M15 5.2a1.8 1.8 0 1 0 0 3.6 1.8 1.8 0 0 0 0-3.6zM9 15.2a1.8 1.8 0 1 0 0 3.6 1.8 1.8 0 0 0 0-3.6z',
  terminal: 'M4 5h16v14H4zM7.5 9.5l3 2.5-3 2.5M13 15h4',
  search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM16.2 16.2 21 21',
  plus: 'M12 5v14M5 12h14',
  refresh: 'M20 12a8 8 0 1 1-2.6-5.9M20 4v4.5h-4.5',
  sun: 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4',
  moon: 'M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z',
  sparkles: 'M12 3l1.6 4.4L18 9l-4.4 1.6L12 15l-1.6-4.4L6 9l4.4-1.6zM19 15l.8 2.2 2.2.8-2.2.8L19 21l-.8-2.2-2.2-.8 2.2-.8z',
  x: 'M6 6l12 12M18 6 6 18',
  'chevron-right': 'M9 6l6 6-6 6',
  'chevron-down': 'M6 9l6 6 6-6',
  'chevron-left': 'M15 6l-6 6 6 6',
  'arrow-right': 'M5 12h14M13 6l6 6-6 6',
  'arrow-up-right': 'M7 17 17 7M8 7h9v9',
  trash: 'M4.5 7h15M9.5 7V4.5h5V7M6.5 7l.9 12.5h9.2L17.5 7M10 11v5M14 11v5',
  copy: 'M9 9h10.5v10.5H9zM6 15H4.5V4.5H15V6',
  save: 'M5 4h11l3 3v13H5zM8 4v5h7V4M8 20v-6h8v6',
  download: 'M12 4v11M7 10.5l5 5 5-5M5 20h14',
  upload: 'M12 15V4M7 8.5l5-5 5 5M5 20h14',
  undo: 'M9 7 4 12l5 5M4 12h10a5 5 0 0 1 0 10h-3',
  redo: 'M15 7l5 5-5 5M20 12H10a5 5 0 0 0 0 10h3',
  'zoom-in': 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM16.2 16.2 21 21M11 8v6M8 11h6',
  'zoom-out': 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM16.2 16.2 21 21M8 11h6',
  maximize: 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5',
  minimize: 'M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5',
  layout: 'M4 5h6v6H4zM14 5h6v6h-6zM4 15h6v4H4zM14 15h6v4h-6z',
  link: 'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1',
  filter: 'M4 5h16l-6.5 7.5V19l-3 1.5v-8z',
  clock: 'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 8v4.5l3 2',
  alert: 'M12 4l9 16H3zM12 10v4.5M12 17.5v.5',
  info: 'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 11v5.5M12 7.8v.4',
  check: 'M5 12.5l4.5 4.5L19 7.5',
  more: 'M6 12h.01M12 12h.01M18 12h.01',
  external: 'M14 5h5v5M19 5l-8 8M18 13.5V19H5V6h5.5',
  folder: 'M4 6.5h5.5l2 2.5H20v10H4z',
  file: 'M6.5 3.5h7l4 4v13h-11zM13.5 3.5v4h4',
  'git-branch': 'M7 4.5a2 2 0 1 0 .01 0M7 19.5a2 2 0 1 0 .01 0M17 8.5a2 2 0 1 0 .01 0M7 6.5v11M17 10.5v1a4 4 0 0 1-4 4H7',
  lock: 'M6.5 11h11v9h-11zM9 11V8a3 3 0 0 1 6 0v3',
  eye: 'M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z',
  send: 'M4 4l16 8-16 8 3-8zM7 12h13',
  key: 'M15.5 4a4.5 4.5 0 1 0 .01 0M13 12.5 4.5 21M8.5 17 6 19.5M11 14.5l2.5 2.5',
  command: 'M9 9h6v6H9zM9 9V6.5a2.5 2.5 0 1 0-2.5 2.5zM15 9V6.5a2.5 2.5 0 1 1 2.5 2.5zM9 15v2.5a2.5 2.5 0 1 1-2.5-2.5zM15 15v2.5a2.5 2.5 0 1 0 2.5-2.5z',
  layers: 'M12 3.5l8.5 4.5-8.5 4.5L3.5 8zM3.5 12.5 12 17l8.5-4.5M3.5 16.5 12 21l8.5-4.5',
  activity: 'M3 12h4l2.5-6 5 12 2.5-6H21',
  bell: 'M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 2h-15zM10 20.5a2 2 0 0 0 4 0',
  'panel-right': 'M4 5h16v14H4zM15 5v14',
  keyboard: 'M3 7h18v10H3zM7 10.5h.01M11 10.5h.01M15 10.5h.01M7.5 14h9',
  inbox: 'M4 13l2-8h12l2 8v6H4zM4 13h5a3 3 0 0 0 6 0h5',
  book: 'M5 4.5h11a3 3 0 0 1 3 3V20H8a3 3 0 0 1-3-3zM5 17a3 3 0 0 1 3-3h11',
  'panel-left': 'M4 5h16v14H4zM9 5v14',
  hash: 'M5 9h14M5 15h14M10 4 8 20M16 4l-2 16',
  user: 'M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM4.5 20a7.5 7.5 0 0 1 15 0',
  cpu: 'M7 7h10v10H7zM9 3v4M15 3v4M9 17v4M15 17v4M3 9h4M3 15h4M17 9h4M17 15h4',
  flag: 'M5 21V4M5 4h11l-2 4 2 4H5',
  target: 'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM12 12h.01',
  shuffle: 'M4 6h3l10 12h3M4 18h3l3-3.6M14.5 9.5 17 6h3M18 3l3 3-3 3M18 15l3 3-3 3',
  edit: 'M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4',
  'list-checks': 'M4 6h.01M4 12h.01M4 18h.01M8 6h12M8 12h12M8 18h12',
  'message-square': 'M5 5h14v11H10l-5 4z',
  'arrow-down': 'M12 5v14M6 13l6 6 6-6',
  'arrow-up': 'M12 19V5M6 11l6-6 6 6',
  'circle-dot': 'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 11a1 1 0 1 0 0 2 1 1 0 0 0 0-2z',
  ban: 'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM6 6l12 12',
};

const cache = new Map();

export function icon(name, size = 16) {
  const key = name + '@' + size;
  let value = cache.get(key);
  if (!value) {
    const d = P[name] || P.info;
    value = new SafeHtml(
      '<svg class="ico" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" ' +
      'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" ' +
      'aria-hidden="true" focusable="false"><path d="' + d + '"/></svg>'
    );
    cache.set(key, value);
  }
  return value;
}

export function hasIcon(name) {
  return Object.prototype.hasOwnProperty.call(P, name);
}
