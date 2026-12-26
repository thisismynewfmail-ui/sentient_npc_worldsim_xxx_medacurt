// Shared helpers: deterministic RNG, colours, DOM building, maths.

export function strHash(s) {
  // FNV-1a 32-bit
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

export function rng(seed) {
  // mulberry32
  let a = (typeof seed === 'string' ? strHash(seed) : seed) >>> 0;
  const r = () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  r.int = (lo, hi) => lo + Math.floor(r() * (hi - lo + 1));
  r.pick = (arr) => arr[Math.floor(r() * arr.length)];
  r.range = (lo, hi) => lo + r() * (hi - lo);
  return r;
}

export function hash3(x, y, z, s = 0) {
  let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(z | 0, 2147483647) + Math.imul(s | 0, 1274126177)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

export const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (t) => t * t * (3 - 2 * t);
export function angleDiff(a, b) {
  let d = (b - a) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2;
  if (d < -Math.PI) d += Math.PI * 2;
  return d;
}
export function lerpAngle(a, b, t) { return a + angleDiff(a, b) * t; }

export function hexToRgb(hex) {
  if (Array.isArray(hex)) return hex;
  if (!hex || hex[0] !== '#') return [128, 128, 128];
  const v = parseInt(hex.slice(1, 7), 16);
  return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
}
export function rgbToHex(r, g, b) {
  const c = (x) => Math.max(0, Math.min(255, Math.round(x))).toString(16).padStart(2, '0');
  return '#' + c(r) + c(g) + c(b);
}
export function shade(rgb, f) { return [rgb[0] * f, rgb[1] * f, rgb[2] * f]; }
export function mix(a, b, t) { return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)]; }
export function css(rgb, a = 1) {
  return a >= 1 ? `rgb(${rgb[0] | 0},${rgb[1] | 0},${rgb[2] | 0})` : `rgba(${rgb[0] | 0},${rgb[1] | 0},${rgb[2] | 0},${a})`;
}
export function hsv(h, s, v) {
  const i = Math.floor(h * 6), f = h * 6 - i, p = v * (1 - s), q = v * (1 - f * s), t = v * (1 - (1 - f) * s);
  const m = [[v, t, p], [q, v, p], [p, v, t], [p, q, v], [t, p, v], [v, p, q]][((i % 6) + 6) % 6];
  return [m[0] * 255, m[1] * 255, m[2] * 255];
}

// --------------------------------------------------------------------------- DOM
export function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  if (attrs) {
    for (const k in attrs) {
      const v = attrs[k];
      if (v === undefined || v === null || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
      else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2), v);
      else if (k === 'html') el.innerHTML = v;
      else if (k === 'text') el.textContent = v;
      else if (k in el && k !== 'list' && typeof v !== 'string') el[k] = v;
      else el.setAttribute(k, v === true ? '' : v);
    }
  }
  for (const k of kids.flat(3)) {
    if (k === null || k === undefined || k === false) continue;
    el.appendChild(k instanceof Node ? k : document.createTextNode(String(k)));
  }
  return el;
}
export function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); return el; }
export function esc(s) { return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
export const $ = (sel, root = document) => root.querySelector(sel);

// a window: a black screen in a gunmetal chassis (style.css .panel). Up its right side runs the spine: the key that folds the
// window away, its icon, its name stamped upwards; under the spine the keys that turn the page - up, up a page, down a page,
// down - lit while there is more of it to read, for the body or whatever large part of it scrolls. opts.tab: the small kind
// instead (a notice, a letter, a small form), a thin rim with its name on a tab over its corner. Also: icon (one of
// icons.js), id, cls, style, scroll (the whole body scrolls), extra (an element beside the name), noclose
export function panel(title, opts = {}) {
  const x = h('span', { class: 'x', title: 'Close (Esc)' }, h('i', { class: 'ri ri-close' }));
  const body = h('div', { class: 'pbody' + (opts.scroll ? ' scroll' : '') });
  const head = h('div', { class: 'ptitle' }, opts.noclose || opts.tab ? null : x, opts.icon ? h('i', { class: 'ri ti ri-' + opts.icon }) : null, h('span', { class: 'ttl', title: opts.tab ? null : title }, title), opts.extra || null);
  const el = h('div', { class: 'panel' + (opts.tab ? ' tabbed' : '') + (opts.noclose ? ' noclose' : '') + (opts.cls ? ' ' + opts.cls : ''), id: opts.id || null, style: opts.style || null },
    head, opts.tab && !opts.noclose ? x : null, body, opts.tab ? null : pageKeys(body));
  el.body = body;
  el.closeBtn = x;
  el.setTitle = (t) => { const q = el.querySelector('.ttl'); q.textContent = t; if (!opts.tab) q.title = t; };
  return el;
}

// the keys that turn the page: they work whatever in the body scrolls the most just now (the body itself, a list in it)
function pageKeys(body) {
  const keys = [['up', -1, 'Up'], ['pgup', -8, 'A page up'], ['pgdn', 8, 'A page down'], ['dn', 1, 'Down']].map(([c, n, t]) => {
    const k = h('i', { class: c + (Math.abs(n) > 1 ? ' pg' : ''), title: t });
    let iv = 0;
    const go = () => { const el = pick(); if (el) el.scrollBy({ top: Math.abs(n) > 1 ? Math.sign(n) * el.clientHeight * 0.86 : n * 54, behavior: 'smooth' }); };
    const off = () => { clearInterval(iv); window.removeEventListener('mouseup', off); };
    k.addEventListener('mousedown', (e) => { e.preventDefault(); e.stopPropagation(); if (e.button) return; go(); clearInterval(iv); iv = setInterval(go, 240); window.addEventListener('mouseup', off); });
    return k;
  });
  const rack = h('div', { class: 'prack' }, keys);
  // the largest part of the body with more in it than it shows
  const pick = () => {
    let best = null, size = 0;
    for (const el of [body, ...body.querySelectorAll('.scroll, .hv-scroll')]) {
      if (el.scrollHeight - el.clientHeight < 6 || el.clientHeight < 90) continue;
      const s = el.clientWidth * el.clientHeight;
      if (s > size && getComputedStyle(el).overflowY !== 'visible') { size = s; best = el; }
    }
    return best;
  };
  const look = () => {
    const pan = rack.parentNode, el = pan && pan.isConnected ? pick() : null;
    if (!pan) return;
    pan.classList.toggle('more', !!el);
    if (!el) return;
    const top = el.scrollTop < 3, end = el.scrollTop + el.clientHeight > el.scrollHeight - 3;
    keys.forEach((k, i) => k.classList.toggle('end', i < 2 ? top : end));
  };
  body.addEventListener('scroll', look, true);
  // (what is in the body changes as the window is used: looked at again whenever it does, and when its size does)
  let due = 0;
  const later = () => { if (!due) due = requestAnimationFrame(() => { due = 0; look(); }); };
  if (typeof MutationObserver !== 'undefined') new MutationObserver(later).observe(body, { childList: true, subtree: true });
  if (typeof ResizeObserver !== 'undefined') new ResizeObserver(later).observe(body);
  return rack;
}

export function fmtMoney(v) { return (v < 0 ? '-' : '') + '¤' + Math.abs(v).toFixed(2); }
export function fmtPct(v) { return Math.round(v * 100) + '%'; }
export function titleCase(s) { return String(s || '').replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()); }
export function timeAgo(ts) {
  if (!ts) return 'never';
  const d = (Date.now() / 1000 - ts);
  if (d < 60) return 'just now';
  if (d < 3600) return Math.floor(d / 60) + ' min ago';
  if (d < 86400) return Math.floor(d / 3600) + ' h ago';
  return Math.floor(d / 86400) + ' days ago';
}

export class Emitter {
  constructor() { this._h = {}; }
  on(ev, fn) { (this._h[ev] = this._h[ev] || []).push(fn); return () => this.off(ev, fn); }
  off(ev, fn) { const a = this._h[ev]; if (a) { const i = a.indexOf(fn); if (i >= 0) a.splice(i, 1); } }
  emit(ev, ...args) { const a = this._h[ev]; if (a) for (const fn of a.slice()) { try { fn(...args); } catch (e) { console.error(e); } } }
}
