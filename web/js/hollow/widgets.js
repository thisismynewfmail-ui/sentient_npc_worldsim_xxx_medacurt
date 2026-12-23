// The device panel v2's widgets (CLIENT 9.3; CONTROLS 2.4, 5.1-5.6, 6.3; integration P-3): the 30 widget types of
// CONTROLS' protocol, each built once from its spec and then updated in place by set(value) - never rebuilt under the
// pointer. A widget is make(spec, ctx) -> {el, set(v), busy(), tick(dt, now), dispose()}: el carries [data-w="<id>"];
// set() takes the value the server sends for it (vals[w]: null is "unknown or beyond sight" and shows a dash; a value
// may come wrapped as {v, h: true} - hidden - or {v, t: tone}); busy() says the player has it in hand (a dial dragged,
// a lock being turned, a hold, a query typed) so the panel keeps an echo off it until it is let go; tick() animates
// (waves at most 30 times a second, and only on the visible tab), always under the light rule: no brightness moves by
// more than 0.2 a frame (ctx.ease), pulses are swells of +-22 % at most twice a second, a faltering lamp falters by
// display_pose.js's flickerAt - never a flash. When the player's system asks for less motion (ctx.calm(): the
// prefers-reduced-motion setting) nothing a widget draws moves: traces are drawn still, beads stop, needles and tokens
// are set at once, swells hold steady, and a lock whose clue is a pulse says it in words or numerals instead. Text is
// set with textContent only: nothing a server string says becomes markup. A malformed spec or value never throws: the
// widget shows a dash (and the panel logs it once).
//
// The panel (devpanel.js) hands each widget its ctx: the place in focus, the acts it may send (act, holds, arming),
// previews of a dragged dial, find and Mark, sounds, the server's real time (rt) and the glyph painter.
//
// The look (CONTROLS 5): the hive's instrument read by a human hand - black chitin, bone, ribbing and vertebrae, glossy
// only in its glass; bone text, the hive's green for glyphs and live lines, tones always with a word; gauges are rib
// arcs on a membrane, meters are tendons, keys are bone, schematic nodes are bone discs and edges are veins; the
// six safety classes keep CLIENT 9.3's colours (integration P-3), and a control of any other class is not drawn.
import { h } from '../util.js';
import * as PM from './panel_math.js';
import { GLYPHS, glyphOf, glyphZones, GLYPH_NUM0, HIVE_GLOW } from './anchors.js';
import { flickerAt } from '../display_pose.js';

const SVGNS = 'http://www.w3.org/2000/svg';
export const TONES = [['ok', '#79e07a'], ['warn', '#ffd166'], ['bad', '#ffa94d'], ['critical', '#ff5a48'],
  ['asleep', '#8fb4ff'], ['unheard', '#8c93a0']];     // (4, 5: a place or a find row alone - no worse and no better, only quiet)
export const CLASS_COL = { info: '#8fd3ff', care: '#79e07a', sabotage: '#ffb347', release: '#ff6a5a', loot: '#e8c060', cosmetic: '#b69cff' };
export const CLASSES = Object.freeze(Object.keys(CLASS_COL));
export const VEIN = { haem: '#c0303a', plasma: '#e8c070', silk: '#f0b8a0', ichor: '#7affb0', heat: '#ff8a3a', sap: '#ffc040',
  water: '#7fc8ff', pneuma: '#d8f0ff', optic: '#1e4a32', nerve: '#e8f0ff', power: '#80ffb0', torque: '#d9cfb6', calm: '#c8b8ff' };
const BONE = '#d9cfb6', DIMBONE = '#8f8670', GREEN = HIVE_GLOW;
const VIT = {
  hr: ['Pulse', 'bpm', 0], bp: ['Pressure', 'mmHg', 0], spo2: ['Oxygen', '%', 0], temp: ['Temperature', '\u00b0C', 1],
  pain: ['Pain', '%', -1], stress: ['Stress', '%', -1], con: ['Awareness', '%', -1], fear: ['Fear', '%', -1],
  energy: ['Energy', '%', -1], thirst: ['Thirst', '%', -1], hunger: ['Hunger', '%', -1], blood: ['Blood kept', '%', -1],
};
// small line drawings (24 x 24) for the vitals, the classes and the tabs - bone strokes, no fill
const PICT = {
  hr: 'M3 12h4l2-5 3 10 2-5h7',
  bp: 'M12 3c3 4 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 3-7 6-11z',
  spo2: 'M6 9a4 4 0 0 1 8 0v3a4 4 0 0 1-8 0zM16 12h5M18.5 9.5v5',
  temp: 'M10 4a2 2 0 0 1 4 0v10a4 4 0 1 1-4 0zM12 9v7',
  pain: 'M12 3l2.5 6 6 .5-4.6 4 1.4 6.2L12 16.5 6.7 19.7 8.1 13.5 3.5 9.5l6-.5z',
  stress: 'M3 14l3-5 3 7 3-10 3 9 3-5 3 4',
  con: 'M2 12s4-6 10-6 10 6 10 6-4 6-10 6S2 12 2 12zM12 9.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5z',
  fear: 'M12 3a8 8 0 1 1 0 18 8 8 0 0 1 0-18zM8.5 10h.1M15.5 10h.1M9 16c1-1.2 2-1.8 3-1.8s2 .6 3 1.8',
  energy: 'M13 2L5 14h6l-1 8 8-12h-6z',
  thirst: 'M12 3c3 4.5 5 7.5 5 10.5a5 5 0 0 1-10 0C7 10.5 9 7.5 12 3z',
  hunger: 'M5 11h14a7 7 0 0 1-14 0zM9 7c0-2 1-3 1-4M13 7c0-2 1-3 1-4',
  blood: 'M12 3c3 4 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 3-7 6-11zM9 14a3 3 0 0 0 3 3',
  info: 'M2 12s4-6 10-6 10 6 10 6-4 6-10 6S2 12 2 12zM12 10a2 2 0 1 1 0 4 2 2 0 0 1 0-4z',
  care: 'M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z',
  release: 'M8 11V7a4 4 0 0 1 8 0M5 11h14v9H5zM12 14v3',
  sabotage: 'M14.5 4a5 5 0 0 0-5.3 6.6L3.5 16.3l4.2 4.2 5.7-5.7A5 5 0 0 0 20 9.5l-3 3-3-1-1-3z',
  loot: 'M9 3h6M10 3v4l-4 6v6a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2v-6l-4-6V3M7 14h10',
  cosmetic: 'M4 20c3 0 4-1.5 4-3.5S9.5 13 11 13l9-9-2-2-9 9c-2 0-4 1.5-4 4s-1 3-1 5z',
  body: 'M12 3a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM7 21v-6l-2-1 2-4h10l2 4-2 1v6',
  gears: 'M12 8a4 4 0 1 1 0 8 4 4 0 0 1 0-8zM12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2',
  hive: 'M12 2l8 4.5v9L12 20l-8-4.5v-9zM12 7l4 2.2v4.6L12 16l-4-2.2V9.2z',
  warn: 'M12 3L2 20h20zM12 9v5M12 17h.1',
  appearance: 'M12 3c5 0 9 3.6 9 8 0 2.6-2 4-4 4h-2c-1.2 0-2 .8-2 2 0 .6.3 1 .3 1.6 0 1.4-1 2.4-2.3 2.4C6 21 3 17 3 12c0-5 4-9 9-9zM7.5 11h.1M10.5 7h.1M15 7.5h.1',
  search: 'M10 3a7 7 0 1 1 0 14 7 7 0 0 1 0-14zM15 15l6 6',
  check: 'M4 12l5 5L20 6',
  lock: 'M7 11V8a5 5 0 0 1 10 0v3M5 11h14v10H5z',
  open: 'M7 11V8a5 5 0 0 1 9.6-2M5 11h14v10H5z',
  mark: 'M12 21s-6-5.6-6-11a6 6 0 0 1 12 0c0 5.4-6 11-6 11zM12 8a2 2 0 1 1 0 4 2 2 0 0 1 0-4z',
  chevron: 'M6 9l6 6 6-6',
};
const LOG_ONCE = new Set();
let UID = 0;

// ---------------------------------------------------------------------------------------------------------- helpers
const own = (o, k) => o !== null && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k);
export const fin = (v) => typeof v === 'number' && Number.isFinite(v);
const numOr = (v, d) => (fin(v) ? v : d);
const c01 = (v) => (fin(v) ? (v < 0 ? 0 : v > 1 ? 1 : v) : 0);
const str = (v, max = 160) => (typeof v === 'string' ? v.slice(0, max) : fin(v) ? String(v) : '');
const DASH = '\u2013';
// The server's real time (tick_n x 0.05 s), which a timing lock's phase runs on: known once a panel has been open, kept by
// it after. serverRt() is null before. A kind's own frame draws its timing clue with lockGlow(t0) (t0: st.clue[<lock id>]):
// 0.56 .. 1, dimmest while a press is judged right, null while the time is unknown (draw it steady, 0.78).
let RT_OFF = null;
const realS = () => (typeof performance !== 'undefined' && performance.now ? performance.now() / 1000 : Date.now() / 1000);
export function setServerRt(off) { if (fin(off)) RT_OFF = off; }
export function serverRt() { return RT_OFF === null ? null : realS() + RT_OFF; }
export function lockGlow(t0) { const rt = serverRt(); return rt === null || !fin(t0) ? null : PM.timingGlow(rt, t0); }
export function toneOf(t) { return Number.isInteger(t) && t >= 0 && t < TONES.length ? t : null; }
export function toneCol(t) { const k = toneOf(t); return k === null ? BONE : TONES[k][1]; }
export function toneWord(t) { const k = toneOf(t); return k === null ? '' : TONES[k][0]; }
// a number on its decimals (the server's own rounding), or a dash
export function fmt(v, dec = 2) {
  if (!fin(v)) return DASH;
  const d = Number.isInteger(dec) && dec >= 0 && dec <= 6 ? dec : 2;
  return PM.roundD(v, d).toFixed(d);
}
export function logOnce(what, e) {
  if (LOG_ONCE.has(what) || LOG_ONCE.size > 60) return;
  LOG_ONCE.add(what);
  if (typeof console !== 'undefined') console.warn('hollow panel: ' + what + (e ? ' (' + (e.message || e) + ')' : ''));
}
// a value as the server may wrap it: {v, h: true} (hidden) or {v, t: tone}; anything else is the value itself
export function unwrap(raw) {
  if (raw !== null && typeof raw === 'object' && !Array.isArray(raw) && own(raw, 'v') && (raw.h === true || toneOf(raw.t) !== null)) {
    const keys = Object.keys(raw);
    if (keys.every((k) => k === 'v' || k === 'h' || k === 't')) return { v: raw.v, hidden: raw.h === true, tone: toneOf(raw.t) };
  }
  return { v: raw, hidden: false, tone: null };
}
export function svg(tag, attrs, ...kids) {
  const el = typeof document.createElementNS === 'function' ? document.createElementNS(SVGNS, tag) : document.createElement(tag);
  if (attrs) for (const k in attrs) { const v = attrs[k]; if (v !== null && v !== undefined && v !== false) el.setAttribute(k, String(v)); }
  for (const c of kids.flat(2)) if (c) el.appendChild(c);
  return el;
}
const attr = (el, k, v) => { if (el.getAttribute(k) !== String(v)) el.setAttribute(k, String(v)); };
const text = (el, t) => { const s = t === null || t === undefined ? '' : String(t); if (el.textContent !== s) el.textContent = s; };
const show = (el, on) => { const d = on ? '' : 'none'; if (el.style.display !== d) el.style.display = d; };
const cls = (el, c, on) => { if (el.classList.contains(c) !== !!on) el.classList.toggle(c, !!on); };
// a small line picture (PICT) as an inline SVG, bone strokes
export function pict(name, size = 16, col = null) {
  const d = PICT[name] || PICT.info;
  return svg('svg', { class: 'hv-pict', viewBox: '0 0 24 24', width: size, height: size, 'aria-hidden': 'true' },
    svg('path', { d, fill: 'none', stroke: col || 'currentColor', 'stroke-width': 1.7, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
}
// a glyph line: the tokens drawn with the script's strokes (anchors.js GLYPHS) - hive green, never animated, aria-hidden
// (its translation is always the text beside it)
export function glyphLine(tokens, px = 12, opts = {}) {
  const toks = Array.isArray(tokens) ? tokens.filter((t) => Number.isInteger(t) && t >= 0 && t < 224).slice(0, 40) : [];
  const g = GLYPHS.grid - 1;
  const cell = px, gap = Math.max(2, px * 0.28), sw = opts.sw || Math.max(1.1, px / 9);
  let x = 0;
  const parts = [];
  for (const t of toks) {
    if (t === 222) { x += cell * 0.55; continue; }
    const s = cell / g;
    const ox = x, oy = 0;
    let d = '';
    for (const st of glyphOf(t)) {
      if (Array.isArray(st)) {
        st.forEach(([px_, py], i) => { d += (i ? 'L' : 'M') + (ox + px_ * s).toFixed(2) + ' ' + (oy + py * s).toFixed(2); });
      } else if (st && st.ring) {
        const [cx, cy, r] = st.ring;
        const R = r * s, X = ox + cx * s, Y = oy + cy * s;
        d += 'M' + (X - R).toFixed(2) + ' ' + Y.toFixed(2) + 'a' + R.toFixed(2) + ' ' + R.toFixed(2) + ' 0 1 0 ' + (2 * R).toFixed(2) + ' 0a'
          + R.toFixed(2) + ' ' + R.toFixed(2) + ' 0 1 0 ' + (-2 * R).toFixed(2) + ' 0';
      } else if (st && st.dot) {
        const [cx, cy, r] = st.dot;
        const R = Math.max(0.6, r * s * 0.6), X = ox + cx * s, Y = oy + cy * s;
        d += 'M' + (X - R).toFixed(2) + ' ' + Y.toFixed(2) + 'a' + R.toFixed(2) + ' ' + R.toFixed(2) + ' 0 1 0 ' + (2 * R).toFixed(2) + ' 0a'
          + R.toFixed(2) + ' ' + R.toFixed(2) + ' 0 1 0 ' + (-2 * R).toFixed(2) + ' 0';
      }
    }
    if (d) parts.push(d);
    x += cell + gap;
  }
  const w = Math.max(1, x - gap) + sw * 2, hgt = cell + sw * 2;
  const el = svg('svg', { class: 'hv-glyphs' + (opts.cls ? ' ' + opts.cls : ''), viewBox: (-sw) + ' ' + (-sw) + ' ' + w.toFixed(1) + ' ' + hgt.toFixed(1),
    width: w.toFixed(1), height: hgt.toFixed(1), 'aria-hidden': 'true' },
  svg('path', { d: parts.join('') || 'M0 0', fill: 'none', stroke: opts.col || 'currentColor', 'stroke-width': sw.toFixed(2), 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
  return el;
}
// one glyph (a token) drawn large in a box of px - the lock clues and the rings' tumblers
export function glyphBox(t, px, opts = {}) { return glyphLine([t], px, opts); }

// how a game clock time reads in a log row ("14:20"; a game hour is 50 clock seconds)
export function clockWords(t) {
  if (!fin(t) || t < 0) return DASH;
  const gh = t / PM.GAME_HOUR;
  const hh = Math.floor(gh % 24), mm = Math.floor((gh * 60) % 60);
  return (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm;
}

// the common frame of a widget: its root [data-w], its label (and its glyph word when the spec gives one), its tip
function frame(spec, type, opts = {}) {
  const el = h('div', { class: 'hv-w hv-' + type + (opts.cls ? ' ' + opts.cls : ''), 'data-w': str(spec.w, 40) });
  if (spec.tip) el.setAttribute('title', str(spec.tip, 140));
  let lab = null;
  if (!opts.nolabel) {
    lab = h('div', { class: 'hv-lab' });
    if (Array.isArray(spec.g) && spec.g.length) lab.appendChild(glyphLine(spec.g, 7, { cls: 'hv-lg' }));
    lab.appendChild(h('span', { class: 'hv-ltxt' }, str(spec.label, 40) || ''));
    el.appendChild(lab);
  }
  return { el, lab };
}
const dash = (el) => text(el, DASH);

// ---------------------------------------------------------------------------------------------------------- note, readout, list, lamp
function mkNote(spec, ctx) {
  const { el } = frame(spec, 'note', { nolabel: !spec.label });
  const out = h('div', { class: 'hv-notetxt' });
  el.appendChild(out);
  return {
    el,
    set(raw) {
      const { v, hidden, tone } = unwrap(raw);
      show(el, !hidden);
      if (typeof v === 'string' && v) text(out, v.slice(0, 160));
      else if (fin(v)) text(out, fmt(v, numOr(spec.dec, 2)));
      else dash(out);
      out.style.color = tone !== null ? toneCol(tone) : '';
    },
  };
}

function mkReadout(spec, ctx) {
  const { el } = frame(spec, 'readout');
  const rows = (Array.isArray(spec.rows) ? spec.rows : []).filter((r) => r && typeof r.k === 'string').slice(0, 24);
  const cells = {};
  const grid = h('div', { class: 'hv-kv' });
  for (const r of rows) {
    const v = h('span', { class: 'hv-kvv' }, DASH);
    grid.append(h('span', { class: 'hv-kvk' }, str(r.label, 40) || r.k), v);
    cells[r.k] = v;
  }
  el.appendChild(grid);
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      for (const k in cells) {
        const x = v && typeof v === 'object' ? v[k] : undefined;
        text(cells[k], typeof x === 'string' && x ? x.slice(0, 80) : fin(x) ? fmt(x, numOr(spec.dec, 2)) : DASH);
      }
    },
  };
}

function mkList(spec, ctx) {
  const { el } = frame(spec, 'list');
  const cols = (Array.isArray(spec.cols) ? spec.cols : []).filter((c) => c && typeof c.k === 'string').slice(0, 8);
  const max = Number.isInteger(spec.max) && spec.max > 0 ? Math.min(spec.max, 64) : 12;
  const head = h('div', { class: 'hv-lrow hv-lhead' }, cols.map((c) => h('span', {}, str(c.label, 30) || c.k)));
  head.style.gridTemplateColumns = 'repeat(' + Math.max(1, cols.length) + ', minmax(0, 1fr))';
  const body = h('div', { class: 'hv-lbody' });
  const more = h('div', { class: 'hv-more' });
  const empty = h('div', { class: 'hv-empty' }, 'Nothing listed.');
  el.append(head, body, empty, more);
  const rowsEl = [];
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const list = Array.isArray(v) ? v : [];
      const n = Math.min(list.length, max);
      while (rowsEl.length < n) {
        const cells = cols.map(() => h('span', {}));
        const r = h('div', { class: 'hv-lrow' }, cells);
        r.style.gridTemplateColumns = head.style.gridTemplateColumns;
        body.appendChild(r);
        rowsEl.push({ r, cells });
      }
      rowsEl.forEach((x, i) => {
        show(x.r, i < n);
        if (i >= n) return;
        const row = list[i] && typeof list[i] === 'object' ? list[i] : {};
        cols.forEach((c, j) => { const t = row[c.k]; text(x.cells[j], typeof t === 'string' ? t.slice(0, 60) : fin(t) ? fmt(t, 2) : DASH); });
      });
      show(empty, !list.length && v !== null && v !== undefined);
      if (v === null || v === undefined) { show(empty, true); text(empty, DASH); } else text(empty, 'Nothing listed.');
      show(more, list.length > max);
      text(more, list.length > max ? 'and ' + (list.length - max) + ' more' : '');
    },
  };
}

function mkLamp(spec, ctx) {
  const { el } = frame(spec, 'lamp', { nolabel: true });
  const states = spec.states && typeof spec.states === 'object' ? spec.states : {};
  const dot = h('span', { class: 'hv-lampdot' });
  const word = h('span', { class: 'hv-lampword' }, DASH);
  const lab = h('span', { class: 'hv-lamplab' }, str(spec.label, 40));
  el.append(dot, h('span', { class: 'hv-lampcol' }, lab, word));
  dot.style.opacity = '0.35';
  let tone = null, fault = false;
  const seed = PM.fnv1a32(str(spec.w, 40) || 'lamp') & 0xffff;
  return {
    el,
    set(raw) {
      const { v, hidden, tone: tt } = unwrap(raw);
      show(el, !hidden);
      const st = typeof v === 'string' && own(states, v) && Array.isArray(states[v]) ? states[v] : null;
      if (!st) { dash(word); tone = null; fault = false; ctx.ease(dot, 0.35); dot.style.background = ''; attr(el, 'data-state', ''); return; }
      tone = tt !== null ? tt : toneOf(st[1]);
      text(word, str(st[0], 40));
      word.style.color = toneCol(tone);
      dot.style.background = toneCol(tone);
      attr(el, 'data-state', v);
      fault = v === 'fault' || v === 'broken';
      if (!fault) ctx.ease(dot, tone === null ? 0.5 : 1.0);
    },
    tick(dt, now) {
      // a faltering lamp falters by flickerAt (never a fresh random value), eased like every brightness here; asked for
      // less motion, it holds dim and steady (its word says the fault)
      if (fault) { ctx.ease(dot, ctx.calm && ctx.calm() ? 0.6 : flickerAt(now, seed)); }
    },
  };
}

// ---------------------------------------------------------------------------------------------------------- meter, bars
function bandOf(spec, v) {
  if (typeof spec.words === 'string') { const b = PM.band(spec.words, v); if (b) return b; }
  for (const b of Array.isArray(spec.bands) ? spec.bands : []) {
    if (b && fin(b.lo) && fin(b.hi) && v >= b.lo && v <= b.hi && toneOf(b.tone) !== null) return [b.tone, toneWord(b.tone)];
  }
  return null;
}
function mkMeter(spec, ctx) {
  const { el } = frame(spec, 'meter');
  const lo = numOr(spec.lo, 0), hi = numOr(spec.hi, 1) > lo ? numOr(spec.hi, 1) : lo + 1;
  const fill = h('div', { class: 'hv-fill' });
  const tendon = h('div', { class: 'hv-tendon' }, fill);
  for (const m of Array.isArray(spec.marks) ? spec.marks : []) {
    if (!m || !fin(m.v)) continue;
    const n = h('span', { class: 'hv-notch', title: str(m.label, 40) });
    n.style.left = (c01((m.v - lo) / (hi - lo)) * 100).toFixed(1) + '%';
    n.style.background = toneCol(m.tone);
    tendon.appendChild(n);
  }
  const val = h('span', { class: 'hv-mval' }, DASH);
  const word = h('span', { class: 'hv-mword' });
  el.append(h('div', { class: 'hv-mrow' }, tendon, h('span', { class: 'hv-mout' }, val, word)));
  // (a meter is a meter to assistive tech, as a gauge is: CONTROLS 5.5)
  el.setAttribute('role', 'meter');
  el.setAttribute('aria-label', str(spec.label, 40) || 'Meter');
  el.setAttribute('aria-valuemin', String(lo));
  el.setAttribute('aria-valuemax', String(hi));
  const unit = str(spec.unit, 12);
  return {
    el,
    set(raw) {
      const { v, hidden, tone } = unwrap(raw);
      show(el, !hidden);
      if (!fin(v)) { dash(val); text(word, ''); fill.style.width = '0%'; el.removeAttribute('aria-valuenow'); attr(el, 'aria-valuetext', 'unknown'); return; }
      const b = bandOf(spec, v);
      const t = tone !== null ? tone : b ? b[0] : null;
      fill.style.width = (c01((v - lo) / (hi - lo)) * 100).toFixed(1) + '%';
      fill.style.setProperty ? fill.style.setProperty('--tc', t === null ? GREEN : toneCol(t)) : (fill.style['--tc'] = t === null ? GREEN : toneCol(t));
      text(val, fmt(v, numOr(spec.dec, 2)) + (unit ? ' ' + unit : ''));
      const w = b ? b[1] : t !== null ? toneWord(t) : '';
      text(word, w);
      word.style.color = t === null ? '' : toneCol(t);
      attr(el, 'aria-valuenow', String(Math.min(hi, Math.max(lo, v))));
      attr(el, 'aria-valuetext', fmt(v, numOr(spec.dec, 2)) + (unit ? ' ' + unit : '') + (w ? ', ' + w : ''));
    },
  };
}

function mkBars(spec, ctx) {
  const { el } = frame(spec, 'bars');
  const lo = numOr(spec.lo, 0), hi = numOr(spec.hi, 1) > lo ? numOr(spec.hi, 1) : lo + 1;
  const items = (Array.isArray(spec.items) ? spec.items : []).filter((i) => i && typeof i.k === 'string').slice(0, 12);
  const box = h('div', { class: 'hv-barbox' });
  const parts = items.map((it) => {
    const f = h('div', { class: 'hv-barfill' });
    const v = h('span', { class: 'hv-barv' }, DASH);
    box.appendChild(h('div', { class: 'hv-bar' }, h('div', { class: 'hv-barcol' }, f), h('span', { class: 'hv-barl' }, str(it.label, 16)), v));
    return { k: it.k, f, v };
  });
  el.appendChild(box);
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      for (const p of parts) {
        const x = v && typeof v === 'object' ? v[p.k] : null;
        p.f.style.height = fin(x) ? (c01((x - lo) / (hi - lo)) * 100).toFixed(1) + '%' : '0%';
        text(p.v, fmt(x, numOr(spec.dec, 2)));
      }
    },
  };
}

// ---------------------------------------------------------------------------------------------------------- gauge
// a rib arc of 220 degrees made of 24 ribs; the ribs up to the value lit in its band's tone (each easing toward its
// brightness at most 0.2 a frame); marks as bone knuckles; the value, unit and band word in the hub; a second needle
// thinner; a ghost needle at the previewed value while a dial is dragged (ctx.preview -> ghost(v))
const RIBS = 24, A0 = 160, SWEEP = 220;
function mkGauge(spec, ctx, opts = {}) {
  const big = !!opts.head;
  const { el } = frame(spec, 'gauge', { cls: big ? 'hv-headgauge' : '' });
  const lo = numOr(spec.lo, 0), hi = numOr(spec.hi, 1) > lo ? numOr(spec.hi, 1) : lo + 1;
  const W = 120, H = 80, cx = 60, cy = 48, r1 = 30, r2 = 41;
  const s = svg('svg', { class: 'hv-gsvg', viewBox: '0 0 ' + W + ' ' + H, 'aria-hidden': 'true' });
  const face = svg('circle', { cx, cy, r: 44, class: 'hv-gface' });
  s.appendChild(face);
  const ang = (f) => (A0 + SWEEP * f) * Math.PI / 180;
  const ribs = [];
  for (let i = 0; i < RIBS; i++) {
    const a = ang((i + 0.5) / RIBS);
    const ln = svg('line', { x1: (cx + Math.cos(a) * r1).toFixed(2), y1: (cy + Math.sin(a) * r1).toFixed(2), x2: (cx + Math.cos(a) * r2).toFixed(2),
      y2: (cy + Math.sin(a) * r2).toFixed(2), class: 'hv-rib' });
    ln.style.opacity = '0.16';
    s.appendChild(ln);
    ribs.push({ ln, lit: false });
  }
  const frac = (v) => c01((v - lo) / (hi - lo));
  const markTxt = [];
  for (const m of Array.isArray(spec.marks) ? spec.marks : []) {
    if (!m || !fin(m.v)) continue;
    const a = ang(frac(m.v));
    s.appendChild(svg('circle', { cx: (cx + Math.cos(a) * (r2 + 3.2)).toFixed(2), cy: (cy + Math.sin(a) * (r2 + 3.2)).toFixed(2), r: 2.3, class: 'hv-knuckle',
      stroke: toneCol(m.tone) }));
    markTxt.push(str(m.label, 40) + ' ' + fmt(m.v, numOr(spec.dec, 2)));
  }
  const needle = (w, c) => {
    const g = svg('g', { class: c });
    g.appendChild(svg('line', { x1: cx, y1: cy, x2: cx + r2 - 3, y2: cy, 'stroke-width': w }));
    s.appendChild(g);
    return g;
  };
  // live marks (CONTROLS 2.4: a value {v, m}): knuckles of their own, made as many are needed and kept, moved in place
  const liveG = svg('g', { class: 'hv-livemarks' });
  s.appendChild(liveG);
  const liveK = [];
  let liveKey = '';
  const ghost = needle(1.8, 'hv-ghost');
  ghost.style.display = 'none';
  const gtxt = svg('text', { x: cx, y: cy - 8, class: 'hv-gghost', 'text-anchor': 'middle' });
  const n2 = spec.needles === 2 ? needle(1.0, 'hv-needle2') : null;
  const n1 = needle(2.0, 'hv-needle');
  s.appendChild(svg('circle', { cx, cy, r: 4.2, class: 'hv-hub' }));
  const vtxt = svg('text', { x: cx, y: cy + 17, class: 'hv-gval', 'text-anchor': 'middle' });
  const wtxt = svg('text', { x: cx, y: H - 1.5, class: 'hv-gword', 'text-anchor': 'middle' });
  s.append(vtxt, wtxt, gtxt);
  el.appendChild(s);
  // beside a gauge that stands alone in its row: the value large, its band's word, its marks (CSS shows one or the other)
  const sideV = h('div', { class: 'hv-gbig' }, DASH), sideW = h('div', { class: 'hv-gbword' });
  if (!big) el.appendChild(h('div', { class: 'hv-gside' }, sideV, sideW, markTxt.length ? h('div', { class: 'hv-gmarks' }, markTxt.map((t) => h('div', {}, t))) : null));
  if (markTxt.length && !big) el.appendChild(h('div', { class: 'hv-glegend' }, markTxt.join(' \u00b7 ')));
  el.setAttribute('role', 'meter');
  el.setAttribute('aria-valuemin', String(lo));
  el.setAttribute('aria-valuemax', String(hi));
  const unit = str(spec.unit, 12);
  let cur = null, want = null, cur2 = null, want2 = null, tone = null;
  const rot = (g, v) => { g.setAttribute('transform', 'rotate(' + (A0 + SWEEP * frac(v)).toFixed(2) + ' ' + cx + ' ' + cy + ')'); };
  const liveMarks = (ms) => {
    const list = (Array.isArray(ms) ? ms : []).filter((m) => m && typeof m === 'object' && fin(m.v)).slice(0, 8);
    const key = JSON.stringify(list.map((m) => [m.v, toneOf(m.tone), str(m.label, 40)]));
    if (key === liveKey) return;
    liveKey = key;
    while (liveK.length < list.length) {
      const c = svg('circle', { r: 2.6, class: 'hv-knuckle hv-liveknuckle' });
      const tt = svg('title', {});
      c.appendChild(tt);
      liveG.appendChild(c);
      liveK.push({ c, tt });
    }
    liveK.forEach((k, i) => {
      const m = list[i];
      k.c.style.display = m ? '' : 'none';
      if (!m) return;
      const a = ang(frac(m.v));
      attr(k.c, 'cx', (cx + Math.cos(a) * (r2 + 3.2)).toFixed(2));
      attr(k.c, 'cy', (cy + Math.sin(a) * (r2 + 3.2)).toFixed(2));
      attr(k.c, 'stroke', toneCol(m.tone));
      text(k.tt, (str(m.label, 40) ? str(m.label, 40) + ' ' : '') + fmt(m.v, numOr(spec.dec, 2)) + (unit ? ' ' + unit : ''));
    });
    const words = list.map((m) => (str(m.label, 40) ? str(m.label, 40) + ' ' : '') + fmt(m.v, numOr(spec.dec, 2)));
    attr(el, 'data-live-marks', String(list.length));
    if (words.length) attr(el, 'aria-description', 'marks: ' + words.join(', ')); else el.removeAttribute('aria-description');
  };
  const paint = () => {
    const f = want === null ? -1 : frac(want);
    for (let i = 0; i < RIBS; i++) {
      const lit = (i + 0.5) / RIBS <= f + 1e-9;
      const rb = ribs[i];
      let col = GREEN;
      if (lit) {
        const rv = lo + (hi - lo) * ((i + 0.5) / RIBS);
        const b = bandOf(spec, rv);
        col = b ? toneCol(b[0]) : tone !== null ? toneCol(tone) : GREEN;
      }
      rb.ln.setAttribute('stroke', lit ? col : BONE);
      if (rb.lit !== lit) { rb.lit = lit; ctx.ease(rb.ln, lit ? 1.0 : 0.16); }
    }
  };
  const self = {
    el,
    value: null,
    set(raw) {
      const { v: v0, hidden, tone: tt } = unwrap(raw);
      show(el, !hidden);
      let v = v0, v2 = null, ms = null;
      if (Array.isArray(v0)) { v = v0[0]; v2 = v0[1]; }
      else if (v0 && typeof v0 === 'object') { v = v0.v; ms = v0.m; if (Array.isArray(v)) { v2 = v[1]; v = v[0]; } }
      liveMarks(ms);
      self.value = fin(v) ? v : null;
      if (!fin(v)) { want = null; text(vtxt, DASH); text(wtxt, ''); text(sideV, DASH); text(sideW, ''); paint(); n1.style.display = 'none'; el.removeAttribute('aria-valuenow'); return; }
      n1.style.display = '';
      want = v;
      if (cur === null) { cur = v; rot(n1, v); }
      want2 = fin(v2) ? v2 : null;
      if (n2) { n2.style.display = want2 === null ? 'none' : ''; if (cur2 === null && want2 !== null) { cur2 = want2; rot(n2, want2); } }
      const b = bandOf(spec, v);
      tone = tt !== null ? tt : b ? b[0] : null;
      text(vtxt, fmt(v, numOr(spec.dec, 2)) + (unit ? ' ' + unit : ''));
      text(wtxt, b ? b[1] : tone !== null ? toneWord(tone) : '');
      wtxt.setAttribute('fill', tone === null ? DIMBONE : toneCol(tone));
      text(sideV, fmt(v, numOr(spec.dec, 2)) + (unit ? ' ' + unit : ''));
      text(sideW, b ? b[1] : tone !== null ? toneWord(tone) : '');
      sideW.style.color = tone === null ? '' : toneCol(tone);
      el.setAttribute('aria-valuenow', String(v));
      el.setAttribute('aria-valuetext', fmt(v, numOr(spec.dec, 2)) + (unit ? ' ' + unit : '') + (b ? ', ' + b[1] : ''));
      paint();
    },
    // the previewed value of a dragged dial (null: none)
    ghost(v) {
      if (!fin(v)) { ghost.style.display = 'none'; text(gtxt, ''); return; }
      ghost.style.display = '';
      rot(ghost, v);
      text(gtxt, '\u2192 ' + fmt(v, numOr(spec.dec, 2)));
    },
    tick(dt) {
      // the needle glides toward its value (a movement, not a brightness) - set at once when motion is not wanted
      const k = ctx.calm && ctx.calm() ? 1 : Math.min(1, dt * 9);
      if (want !== null && cur !== null && Math.abs(want - cur) > (hi - lo) * 1e-4) { cur += (want - cur) * k; rot(n1, cur); }
      if (n2 && want2 !== null && cur2 !== null && Math.abs(want2 - cur2) > (hi - lo) * 1e-4) { cur2 += (want2 - cur2) * k; rot(n2, cur2); }
    },
  };
  return self;
}

// ---------------------------------------------------------------------------------------------------------- vitals
// her vitals as a monitor: a grid of readings (a small picture, the label, the value, the band word in its tone from
// panel_math.band - the same bands in both languages) with a "Failing: <vital>" banner when the vital floor has eased her,
// and over it a pulse trace swept from her heart rate (drawn at most at 2 beats a second: a faster pulse is the number)
function mkVitals(spec, ctx) {
  const { el } = frame(spec, 'vitals');
  const rows = (Array.isArray(spec.rows) ? spec.rows : PM.VITALS.slice(0, 7)).filter((r) => own(VIT, r)).slice(0, 12);
  const banner = h('div', { class: 'hv-failing', role: 'status' });
  show(banner, false);
  const trace = svg('polyline', { class: 'hv-trace', points: '' });
  const sweep = svg('line', { class: 'hv-sweep', x1: 0, y1: 2, x2: 0, y2: 26 });
  const mon = svg('svg', { class: 'hv-monitor', viewBox: '0 0 200 28', preserveAspectRatio: 'none', 'aria-hidden': 'true' }, trace, sweep);
  const bpm = h('span', { class: 'hv-bpm' }, DASH);
  const monRow = h('div', { class: 'hv-monrow' }, mon, bpm);
  const beyond = h('div', { class: 'hv-empty' }, 'Beyond your sight.');
  const grid = h('div', { class: 'hv-vgrid' });
  const cells = {};
  for (const r of rows) {
    const [label, unit] = VIT[r];
    const val = h('span', { class: 'hv-vval' }, DASH);
    const word = h('span', { class: 'hv-vword' });
    const cell = h('div', { class: 'hv-vcell', 'data-v': r, title: label }, h('span', { class: 'hv-vpic' }, pict(r, 14)),
      h('span', { class: 'hv-vlab' }, label), val, word);
    cells[r] = { cell, val, word, unit };
    grid.appendChild(cell);
  }
  el.append(banner, monRow, beyond, grid);
  show(beyond, false);
  let hz = 0, failing = false, acc = 1, stillKey = null;
  const N = 100;
  const span = 4;                         // seconds across the strip
  const beat = (p) => {           // one beat's shape over a phase 0..1: a small P, the QRS spike, a rounded T
    if (p < 0.1) return 0.12 * Math.sin(p / 0.1 * Math.PI);
    if (p < 0.16) return 0;
    if (p < 0.19) return -0.18 * ((p - 0.16) / 0.03);
    if (p < 0.23) return -0.18 + 1.18 * ((p - 0.19) / 0.04);
    if (p < 0.27) return 1 - 1.3 * ((p - 0.23) / 0.04);
    if (p < 0.3) return -0.3 + 0.3 * ((p - 0.27) / 0.03);
    if (p < 0.42) return 0;
    if (p < 0.62) return 0.28 * Math.sin((p - 0.42) / 0.2 * Math.PI);
    return 0;
  };
  // the trace at time now: swept (the sweep line at now, a gap erasing round it) or still (the whole strip, no sweep)
  const draw = (now, sweeping) => {
    const sx = ((now % span) / span) * 200;
    let ptsS = '';
    for (let i = 0; i <= N; i++) {
      const x = (i / N) * 200;
      if (sweeping && Math.abs(x - sx) < 6) continue;  // (the gap erasing round the sweep)
      const back = x <= sx ? (sx - x) / 200 * span : (sx - x + 200) / 200 * span;
      const y = 22 - 18 * beat((((now - back) * hz) % 1 + 1) % 1);
      ptsS += (ptsS ? ' ' : '') + x.toFixed(1) + ',' + y.toFixed(1);
    }
    trace.setAttribute('points', ptsS);
    show(sweep, sweeping);
    if (sweeping) { sweep.setAttribute('x1', sx.toFixed(1)); sweep.setAttribute('x2', sx.toFixed(1)); }
  };
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const ok = v && typeof v === 'object';
      show(beyond, !ok);
      show(grid, !!ok);
      show(monRow, !!ok);
      failing = !!(ok && v.failing);
      show(banner, failing);
      if (failing) text(banner, 'Failing: ' + str(v.failing, 40));
      cls(el, 'hv-isfailing', failing);
      for (const r of rows) {
        const c = cells[r];
        const x = ok ? v[r] : null;
        let shown = DASH, b = null;
        if (r === 'bp') {
          const sys = Array.isArray(x) ? x[0] : x, dia = Array.isArray(x) && fin(x[1]) ? x[1] : PM.diaOf(sys);
          if (fin(sys)) { shown = fmt(sys, 0) + '/' + (fin(dia) ? fmt(dia, 0) : DASH); b = PM.band('bp', [sys, dia]); }
        } else if (fin(x)) {
          b = PM.band(r, x);
          shown = VIT[r][2] < 0 ? Math.round(c01(x) * 100) + '%' : fmt(x, VIT[r][2]);
        }
        text(c.val, shown + (shown !== DASH && c.unit && c.unit !== '%' && !(ctx.compact && ctx.compact()) ? ' ' + c.unit : ''));
        text(c.word, b ? b[1] : '');
        c.word.style.color = b ? toneCol(b[0]) : '';
        attr(c.cell, 'data-tone', b ? String(b[0]) : '');
      }
      const hr = ok ? v.hr : null;
      hz = fin(hr) && hr > 0 ? Math.min(hr / 60, 2) : 0;
      attr(mon, 'data-hz', hz.toFixed(2));            // (the beats a second it draws: never above 2; the number says the rest)
      text(bpm, fin(hr) ? fmt(hr, 0) + ' bpm' : DASH);
    },
    tick(dt, now, visible) {
      if (!visible || hz <= 0) return;
      if (ctx.calm && ctx.calm()) {
        // less motion asked for: the same trace, drawn once for her rate and left still (no sweep, no gap)
        const key = hz.toFixed(3);
        if (stillKey !== key) { stillKey = key; draw(span * 0.999, false); }
        return;
      }
      stillKey = null;
      acc += dt;
      if (acc < 1 / 30) return;            // (at most 30 times a second)
      acc = 0;
      draw(now, true);
    },
  };
}

// ---------------------------------------------------------------------------------------------------------- spark, wave, curve
function mkSpark(spec, ctx) {
  const { el } = frame(spec, 'spark');
  const n = Number.isInteger(spec.n) && spec.n > 1 ? Math.min(spec.n, 240) : 60;
  const lo = numOr(spec.lo, 0), hi = numOr(spec.hi, 1) > lo ? numOr(spec.hi, 1) : lo + 1;
  const ring = [];
  const line = svg('polyline', { class: 'hv-sline', points: '' });
  const dot = svg('circle', { class: 'hv-sdot', r: 2.2, cx: -10, cy: -10 });
  const g = svg('svg', { class: 'hv-sglass', viewBox: '0 0 200 40', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
  for (const m of Array.isArray(spec.marks) ? spec.marks : []) {
    if (!m || !fin(m.v)) continue;
    const y = 38 - 36 * c01((m.v - lo) / (hi - lo));
    g.appendChild(svg('line', { x1: 0, x2: 200, y1: y.toFixed(1), y2: y.toFixed(1), class: 'hv-smark', stroke: toneCol(m.tone) }));
  }
  g.append(line, dot);
  // the value under the pointer, as the glass's tooltip (an SVG <title> child: an SVG element's title attribute shows none)
  const tip = svg('title', {});
  g.appendChild(tip);
  const last = h('span', { class: 'hv-slast' }, DASH);
  el.append(h('div', { class: 'hv-srow' }, g, last));
  const draw = () => {
    const pts = [];
    const k = ring.length;
    let lx = -10, ly = -10;
    for (let i = 0; i < k; i++) {
      const v = ring[i];
      if (!fin(v)) continue;
      lx = 200 * (n - k + i) / Math.max(1, n - 1);
      ly = 38 - 36 * c01((v - lo) / (hi - lo));
      pts.push(lx.toFixed(1) + ',' + ly.toFixed(1));
    }
    line.setAttribute('points', pts.join(' '));
    dot.setAttribute('cx', lx.toFixed(1));
    dot.setAttribute('cy', ly.toFixed(1));
    const lv = k ? ring[k - 1] : null;
    text(last, fin(lv) ? fmt(lv, numOr(spec.dec, 2)) : DASH);
  };
  g.addEventListener('mousemove', (e) => {
    try {
      const rc = g.getBoundingClientRect();
      const i = Math.round(((e.clientX - rc.left) / Math.max(1, rc.width)) * (n - 1)) - (n - ring.length);
      const v = ring[i];
      text(tip, fin(v) ? (str(spec.label, 40) ? str(spec.label, 40) + ': ' : '') + fmt(v, numOr(spec.dec, 2)) : '');
    } catch (err) { /* no layout here */ }
  });
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      if (v && Array.isArray(v.all)) { ring.length = 0; for (const x of v.all.slice(-n)) ring.push(fin(x) ? x : null); }
      else if (v && Array.isArray(v.add)) { for (const x of v.add) { ring.push(fin(x) ? x : null); if (ring.length > n) ring.shift(); } }
      else if (fin(v)) { ring.push(v); if (ring.length > n) ring.shift(); }
      draw();
    },
  };
}

// a trace drawn by the browser from its parameters - {hz, amp, ph0}: a rate, a depth and the server real time of phase
// 0 - sweeping left to right with a gap erasing ahead of it, of constant brightness, at most 30 frames a second and only
// while its tab is shown (no samples streamed, no canvas)
const SHAPES = {
  breath: (p) => 0.5 - 0.5 * Math.cos(2 * Math.PI * p),
  beat: (p) => (p < 0.12 ? Math.sin(p / 0.12 * Math.PI) : p < 0.3 ? 0.35 * Math.sin((p - 0.12) / 0.18 * Math.PI) : 0),
  tremor: (p) => 0.5 + 0.35 * Math.sin(2 * Math.PI * p) + 0.1 * Math.sin(2 * Math.PI * p * 7.3) + 0.05 * Math.sin(2 * Math.PI * p * 13.1),
  sine: (p) => 0.5 + 0.5 * Math.sin(2 * Math.PI * p),
};
function mkWave(spec, ctx) {
  const { el } = frame(spec, 'wave');
  const shape = SHAPES[spec.shape] || SHAPES.sine;
  const lo = numOr(spec.lo, 0), hi = numOr(spec.hi, 1) > lo ? numOr(spec.hi, 1) : lo + 1;
  const a = svg('polyline', { class: 'hv-wline', points: '' });
  const b = svg('polyline', { class: 'hv-wline', points: '' });
  const sw = svg('line', { class: 'hv-sweep', x1: 0, x2: 0, y1: 2, y2: 38 });
  const g = svg('svg', { class: 'hv-wglass', viewBox: '0 0 200 40', preserveAspectRatio: 'none', 'aria-hidden': 'true' }, a, b, sw);
  const rate = h('span', { class: 'hv-slast' }, DASH);
  el.append(h('div', { class: 'hv-srow' }, g, rate));
  let hz = 0, amp = 0, ph0 = 0, acc = 1, on = false, stillKey = null;
  const N = 90, A = [], B = [];
  // the trace at server time t: swept (a gap erasing ahead of the sweep line) or still (the whole strip, no sweep)
  const draw = (t, sweeping) => {
    const span = Math.max(3, Math.min(12, 3 / Math.max(hz, 0.05)));
    const sx = sweeping ? ((t % span) / span) * 200 : 200;
    A.length = 0; B.length = 0;
    for (let i = 0; i <= N; i++) {
      const x = (i / N) * 200;
      if (sweeping && x > sx && x < sx + 12) continue;       // (the gap erasing ahead of the sweep)
      const back = x <= sx ? (sx - x) / 200 * span : (sx - x + 200) / 200 * span;
      const p = (((t - back - ph0) * hz) % 1 + 1) % 1;
      const y = 36 - 32 * (0.5 + (shape(p) - 0.5) * (0.25 + 0.75 * amp));
      (x <= sx ? A : B).push(x.toFixed(1) + ',' + y.toFixed(1));
    }
    a.setAttribute('points', A.join(' '));
    b.setAttribute('points', B.join(' '));
    show(sw, sweeping);
    if (sweeping) { sw.setAttribute('x1', sx.toFixed(1)); sw.setAttribute('x2', sx.toFixed(1)); }
  };
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      on = !!(v && fin(v.hz) && v.hz > 0);
      hz = on ? Math.min(v.hz, 2) : 0;
      attr(g, 'data-hz', hz.toFixed(2));              // (the cycles a second it draws: never above 2)
      amp = v && fin(v.amp) ? c01((v.amp - lo) / (hi - lo)) : 0;
      ph0 = v && fin(v.ph0) ? v.ph0 : 0;
      text(rate, on ? (fin(v.hz) ? fmt(v.hz * 60, 0) + ' /min' : DASH) : DASH);
      if (!on) { a.setAttribute('points', ''); b.setAttribute('points', ''); }
      acc = 1;
      stillKey = null;
    },
    tick(dt, now, visible) {
      if (!on || !visible) return;
      if (ctx.calm && ctx.calm()) {
        // less motion asked for: the shape of its rate and depth drawn once and left still
        if (stillKey === null) { stillKey = 1; draw(ph0, false); }
        return;
      }
      stillKey = null;
      acc += dt;
      if (acc < 1 / 30) return;
      acc = 0;
      draw(ctx.rt(), true);
    },
  };
}

function mkCurve(spec, ctx) {
  const { el } = frame(spec, 'curve');
  const xlo = numOr(spec.xlo, 0), xhi = numOr(spec.xhi, 1) > xlo ? numOr(spec.xhi, 1) : xlo + 1;
  const ylo = numOr(spec.ylo, 0), yhi = numOr(spec.yhi, 1) > ylo ? numOr(spec.yhi, 1) : ylo + 1;
  const X = (x) => 14 + 180 * (x - xlo) / (xhi - xlo), Y = (y) => 44 - 38 * c01((y - ylo) / (yhi - ylo));
  const g = svg('svg', { class: 'hv-cglass', viewBox: '0 0 200 56', 'aria-hidden': 'true' });
  g.append(svg('line', { x1: 14, y1: 44, x2: 196, y2: 44, class: 'hv-axis' }), svg('line', { x1: 14, y1: 4, x2: 14, y2: 44, class: 'hv-axis' }));
  for (const m of Array.isArray(spec.marks) ? spec.marks : []) {
    if (!m || !fin(m.v)) continue;
    g.appendChild(svg('line', { x1: 14, x2: 196, y1: Y(m.v).toFixed(1), y2: Y(m.v).toFixed(1), class: 'hv-smark', stroke: toneCol(m.tone) }));
  }
  const line = svg('polyline', { class: 'hv-cline', points: '' });
  const nowl = svg('line', { class: 'hv-cnow', x1: -9, x2: -9, y1: 4, y2: 44 });
  const peak = svg('text', { class: 'hv-cpeak', x: -50, y: -50, 'text-anchor': 'middle' });
  g.setAttribute('preserveAspectRatio', 'xMidYMid meet');
  g.append(line, nowl, peak,
    svg('text', { class: 'hv-cunit', x: 196, y: 54, 'text-anchor': 'end' }), svg('text', { class: 'hv-cunit', x: 2, y: 8 }));
  const units = g.querySelectorAll ? g.querySelectorAll('text.hv-cunit') : [];
  if (units[0]) units[0].textContent = str(spec.xunit, 12);
  if (units[1]) units[1].textContent = str(spec.yunit, 12);
  el.appendChild(g);
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const pts = v && Array.isArray(v.pts) ? v.pts.filter((p) => Array.isArray(p) && fin(p[0]) && fin(p[1])).slice(0, 200) : [];
      line.setAttribute('points', pts.map((p) => X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1)).join(' '));
      if (v && fin(v.now)) { const x = X(Math.min(xhi, Math.max(xlo, v.now))).toFixed(1); nowl.setAttribute('x1', x); nowl.setAttribute('x2', x); }
      else { nowl.setAttribute('x1', -9); nowl.setAttribute('x2', -9); }
      let best = null;
      for (const p of pts) if (!best || p[1] > best[1]) best = p;
      if (best) { peak.setAttribute('x', X(best[0]).toFixed(1)); peak.setAttribute('y', (Y(best[1]) - 3).toFixed(1)); text(peak, fmt(best[1], 2)); }
      else text(peak, '');
    },
  };
}

// ---------------------------------------------------------------------------------------------------------- log
// telemetry rows: the game time, the glyph line, the translation under it, a tone vein on the left; new rows enter at
// the top and old ones drop off, existing rows are never rebuilt; six shown (a click shows all sixteen)
function mkLog(spec, ctx) {
  const { el } = frame(spec, 'log');
  const max = Number.isInteger(spec.max) && spec.max > 0 ? Math.min(spec.max, 16) : 16;
  const list = h('div', { class: 'hv-logrows' });
  const empty = h('div', { class: 'hv-empty' }, 'Nothing logged yet.');
  const moreBtn = h('button', { class: 'hv-linkbtn', type: 'button' }, 'Show all');
  el.append(list, empty, moreBtn);
  const rows = [];                       // newest first: {n, el}
  let all = false;
  const fit = () => {
    const lim = all ? max : ctx.compact && ctx.compact() ? 3 : 6;
    rows.forEach((r, i) => show(r.el, i < lim));
    show(moreBtn, rows.length > lim || all);
    text(moreBtn, all ? 'Show fewer' : 'Show all ' + rows.length);
    show(empty, !rows.length);
  };
  moreBtn.addEventListener('click', () => { all = !all; fit(); });
  const keyOf = (e) => (Number.isInteger(e.n) ? 'n' + e.n : 't' + e.t + '|' + str(e.text, 140));
  const add = (e) => {
    if (!e || typeof e !== 'object') return;
    const key = keyOf(e);
    if (rows.some((r) => r.n === key)) return;
    const tone = toneOf(e.tone);
    const row = h('div', { class: 'hv-logrow', 'data-tone': tone === null ? '0' : String(tone) },
      h('span', { class: 'hv-logt' }, clockWords(e.t)),
      h('div', { class: 'hv-logbody' }, Array.isArray(e.g) && e.g.length ? glyphLine(e.g, 8, { cls: 'hv-logg' }) : null,
        h('div', { class: 'hv-logtxt' }, str(e.text, 140) || DASH)));
    row.style.setProperty ? row.style.setProperty('--tc', tone === null ? DIMBONE : toneCol(tone)) : null;
    if (list.firstChild) list.insertBefore ? list.insertBefore(row, list.firstChild) : list.appendChild(row);
    else list.appendChild(row);
    rows.unshift({ n: key, el: row });
    while (rows.length > max) { const r = rows.pop(); r.el.remove(); }
  };
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      if (v && Array.isArray(v.all)) {
        const keep = v.all.slice(-max).filter((e) => e && typeof e === 'object');
        const known = new Set(keep.map(keyOf));
        for (let i = rows.length - 1; i >= 0; i--) if (!known.has(rows[i].n)) { rows[i].el.remove(); rows.splice(i, 1); }
        for (const e of keep) add(e);
      } else if (v && Array.isArray(v.add)) for (const e of v.add) add(e);
      fit();
    },
    refit: fit,
  };
}

// ---------------------------------------------------------------------------------------------------------- section
// a foldable group: the glyph line above its title, its icon, its label; the fold state is the browser's (per kind)
function mkSection(spec, ctx) {
  const el = h('div', { class: 'hv-w hv-section', 'data-w': str(spec.w, 40) });
  const chev = h('span', { class: 'hv-chev' }, pict('chevron', 12));
  const title = h('button', { class: 'hv-sechead', type: 'button', 'aria-expanded': 'true' },
    Array.isArray(spec.g) && spec.g.length ? glyphLine(spec.g, 8, { cls: 'hv-secg' }) : null,
    h('span', { class: 'hv-secrow' }, spec.icon && PICT[spec.icon] ? pict(spec.icon, 14) : null, h('span', { class: 'hv-sectxt' }, str(spec.label, 40)), chev));
  const kids = h('div', { class: 'hv-seckids' });
  el.append(title, kids);
  const key = 'fold.' + str(spec.w, 40);
  let open = spec.open !== false;
  const saved = ctx.store ? ctx.store.get(key, null) : null;
  if (saved === true || saved === false) open = saved;
  const apply = () => { cls(el, 'hv-folded', !open); show(kids, open); title.setAttribute('aria-expanded', open ? 'true' : 'false'); };
  title.addEventListener('click', () => { open = !open; if (ctx.store) ctx.store.set(key, open); apply(); ctx.sound && ctx.sound('click'); });
  apply();
  return {
    el,
    kids,
    set(raw) {
      const { v } = unwrap(raw);
      show(el, !(v && v.h === true));
    },
  };
}

// ---------------------------------------------------------------------------------------------------------- slot map
// every place in its layout, each with her name, a tone dot and the kind's key numbers (empty places dim); a click or
// 1-9/0 focuses a place (hdev_focus); a filter box (name, town, kin) when there are ten or more
const LAYOUT_COLS = { ring6: 3, row3: 3, row4: 4, row6: 6, strip4: 4, tier10: 5, series8: 4, rows2x4: 4, pair: 2 };
function mkSlotmap(spec, ctx) {
  const { el } = frame(spec, 'slotmap');
  const n = Number.isInteger(spec.n) && spec.n > 0 ? Math.min(spec.n, 32) : 1;
  const layout = own(LAYOUT_COLS, spec.layout) ? spec.layout : 'row6';
  const fields = (Array.isArray(spec.fields) ? spec.fields : []).filter((f) => f && typeof f.k === 'string').slice(0, 2);
  const names = Array.isArray(spec.names) ? spec.names : null;
  const box = h('div', { class: 'hv-places hv-lay-' + layout, role: 'listbox', 'aria-label': str(spec.label, 40) || 'Places' });
  box.style.gridTemplateColumns = 'repeat(' + Math.min(n, LAYOUT_COLS[layout]) + ', minmax(0, 1fr))';
  let filter = null, q = '';
  if (n >= 10) {
    filter = h('input', { type: 'text', class: 'hv-filter', placeholder: 'Filter: a name, a town, kin', maxlength: 32, 'data-k': 'slotfilter' });
    filter.addEventListener('input', () => { q = filter.value.trim().toLowerCase(); paintFilter(); });
    filter.addEventListener('keydown', (e) => { if (e.key !== 'Escape') e.stopPropagation && e.stopPropagation(); });
    el.appendChild(filter);
  }
  el.appendChild(box);
  const places = [];
  for (let i = 0; i < n; i++) {
    const label = names && typeof names[i] === 'string' ? str(names[i], 16) : '';
    const says = new RegExp('(^|\\D)' + (i + 1) + '$').test(label);       // (its name has the number: "Couch 2" is not "2 Couch 2")
    const num = h('span', { class: 'hv-pnum' }, glyphLine([GLYPH_NUM0 + ((i + 1) % 6)], 9, { cls: 'hv-pnumg' }), says ? '' : String(i + 1));
    const dot = h('span', { class: 'hv-pdot' });
    const tw = h('span', { class: 'hv-ptone' });          // (her tone in a word too: colour never carries it alone)
    const nm = h('span', { class: 'hv-pname' }, 'empty');
    const fs = fields.map(() => h('span', { class: 'hv-pf' }));
    const fl = h('span', { class: 'hv-pfail' });
    const b = h('button', { class: 'hv-place hv-pempty', type: 'button', 'data-slot': String(i), role: 'option', 'aria-selected': 'false' },
      h('span', { class: 'hv-ptop' }, num, label ? h('span', { class: 'hv-plabel' }, label) : null, dot),
      nm, h('span', { class: 'hv-pfs' }, fs, tw), fl);
    b.addEventListener('click', () => ctx.focusPlace(i));
    box.appendChild(b);
    places.push({ b, dot, tw, nm, fs, fl, rec: null });
  }
  const paintFilter = () => {
    for (const p of places) {
      const r = p.rec;
      const hay = r ? [r.name, r.town].concat(Array.isArray(r.kin) ? r.kin : []).filter((x) => typeof x === 'string').join(' ').toLowerCase() : '';
      cls(p.b, 'hv-pdim', !!q && !hay.includes(q));
    }
  };
  const self = {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const list = Array.isArray(v) ? v : [];
      places.forEach((p, i) => {
        const r = list[i] && typeof list[i] === 'object' ? list[i] : null;
        p.rec = r;
        cls(p.b, 'hv-pempty', !r);
        text(p.nm, r ? str(r.name, 40).split(' ')[0] || 'Someone' : 'empty');
        const t = r ? toneOf(r.tone) : null;
        const tword = r ? toneWord(t === null ? 0 : t) : '';
        const who = r ? str(r.name, 60) + (r.town ? ' of ' + str(r.town, 40) : '') + ' - ' + tword + (r.fail ? ', failing: ' + str(r.fail, 24) : '') : 'Place ' + (i + 1) + ': empty';
        attr(p.b, 'title', who);
        attr(p.b, 'aria-label', 'Place ' + (i + 1) + ': ' + (r ? who : 'empty'));
        p.dot.style.background = r ? toneCol(t === null ? 0 : t) : 'transparent';
        attr(p.dot, 'title', tword);
        // the quiet default (ok) needs no word on the tile; warn, bad and critical say theirs beside the dot
        text(p.tw, r && t !== null && t > 0 ? tword : '');
        p.tw.style.color = r && t !== null && t > 0 ? toneCol(t) : '';
        attr(p.b, 'data-tone', t === null ? '' : String(t));
        fields.forEach((f, j) => {
          const x = r && r.f && typeof r.f === 'object' ? r.f[f.k] : null;
          text(p.fs[j], r ? (fin(x) ? fmt(x, Math.abs(x) >= 10 ? 0 : 2) + (f.fmt ? ' ' + str(f.fmt, 6) : '') : typeof x === 'string' ? x.slice(0, 12) : x === true ? str(f.label, 12) : '') : '');
        });
        text(p.fl, r && r.fail ? 'failing: ' + str(r.fail, 24) : '');
        show(p.fl, !!(r && r.fail));
      });
      if (filter) paintFilter();
      self.select(ctx.focus());
    },
    select(i) {
      places.forEach((p, j) => { cls(p.b, 'on', j === i); p.b.setAttribute('aria-selected', j === i ? 'true' : 'false'); });
    },
  };
  return self;
}

export const READONLY = { note: mkNote, readout: mkReadout, list: mkList, lamp: mkLamp, meter: mkMeter, bars: mkBars, gauge: mkGauge,
  vitals: mkVitals, spark: mkSpark, wave: mkWave, curve: mkCurve, log: mkLog, section: mkSection, slotmap: mkSlotmap };

// ---------------------------------------------------------------------------------------------------------- the controls
// A control sends its verb through the panel (ctx.act: hdev_act with a fresh rid; the control greys until hdev_result,
// at most 2 s); a hold-to-confirm key sends ph 'down' on press and 'up' on release - an early release too, which the
// server answers "You let go too soon." - and Escape cancels (ctx.holdDown / holdUp / holdCancel: the panel times the
// ring round the key, .hv-hold[data-prog]); an 'arm' key asks again for 3 s ("Open the bands?") and acts on a second
// press (ctx.arm: kept across a refresh while the key is still there). A control of a class that is not one of the six
// is never drawn (defence in depth behind the server's guard).
const clsOk = (c) => CLASSES.includes(c);
const slotFor = (spec, ctx) => (spec.scope === 'slot' ? ctx.focus() : null);
function keyOf(spec, a, ctx) { const s = slotFor(spec, ctx); return str(a, 40) + '|' + (s === null || s === undefined ? '-' : s); }
function holdRing() { const r = h('span', { class: 'hv-hold', 'data-prog': '0', 'aria-hidden': 'true' }); return r; }
// a bone key: its class's picture and rim, its label; holds and arming wired; returns {btn, txt, ring, why}
function boneKey(spec, ctx, o) {
  const c = clsOk(o.cls) ? o.cls : 'info';
  const txt = h('span', { class: 'hv-keytxt' }, str(o.label, 40) || str(o.a, 40));
  const ring = holdRing();
  const btn = h('button', { class: 'hv-key hv-c-' + c + (o.small ? ' hv-small' : ''), type: 'button', 'data-a': str(o.a, 40) },
    ring, h('span', { class: 'hv-keypic' }, pict(c, o.small ? 12 : 14)), txt);
  btn.style.setProperty ? btn.style.setProperty('--cc', CLASS_COL[c]) : (btn.style['--cc'] = CLASS_COL[c]);
  const hold = numOr(o.hold, 0) > 0 ? numOr(o.hold, 0) : 0;
  const arm = o.confirm === 'arm';
  let down = false;
  const start = () => {
    if (btn.disabled || down) return;
    down = true;
    ctx.sound('click');
    ctx.holdDown({ key: o.key(), w: spec.w, a: o.a, slot: o.slot(), arg: o.arg === undefined ? null : o.arg, need: hold, ring, btn,
      done: () => { down = false; } });
  };
  const stop = (cancel) => {
    if (!down) return;
    down = false;
    if (cancel) ctx.holdCancel(o.key()); else ctx.holdUp(o.key());
  };
  if (hold > 0) {
    btn.setAttribute('data-hold', String(hold));          // (every held key says so, a chain's too: the review finds it by this)
    btn.setAttribute('aria-label', (str(o.label, 40) || o.a) + ' (hold ' + hold + ' s)');
    btn.addEventListener('pointerdown', (e) => { if (e && e.button !== undefined && e.button !== 0) return; start(); });
    btn.addEventListener('pointerup', () => stop(false));
    btn.addEventListener('pointerleave', () => stop(false));
    btn.addEventListener('pointercancel', () => stop(true));
    btn.addEventListener('keydown', (e) => {
      if (e.key === ' ' || e.key === 'Enter') { if (e.preventDefault) e.preventDefault(); if (!e.repeat) start(); }
      else if (e.key === 'Escape' && down) { stop(true); if (e.stopPropagation) e.stopPropagation(); }
    });
    btn.addEventListener('keyup', (e) => { if (e.key === ' ' || e.key === 'Enter') { if (e.preventDefault) e.preventDefault(); stop(false); } });
    btn.addEventListener('blur', () => stop(false));
  } else {
    btn.addEventListener('click', () => {
      if (btn.disabled) return;
      if (ctx.pending && ctx.pending(spec.w)) return;          // (greyed until its answer: a second press sends nothing)
      if (arm) {
        const k = o.key();
        if (!ctx.armed(k)) { ctx.arm(k); paintArm(); ctx.sound('click'); return; }
        ctx.disarm(k);
        paintArm();
      }
      if (ctx.act(spec.w, o.a, o.slot(), o.arg === undefined ? null : o.arg) !== null) ctx.sound('click');
    });
  }
  const label = str(o.label, 40) || str(o.a, 40);
  const paintArm = () => {
    const on = arm && ctx.armed(o.key());
    text(txt, on ? label.replace(/[.?!]*$/, '') + '?' : label);
    cls(btn, 'armed', on);
  };
  return { btn, txt, ring, paintArm, isDown: () => down, release: () => { down = false; } };
}
// the why under a disabled control, and a cooldown in seconds counted down here
function whyLine() { return h('div', { class: 'hv-why' }); }

function mkButton(spec, ctx) {
  if (!clsOk(spec.cls)) { logOnce('a control of an unknown class (' + str(spec.cls, 20) + ') is not drawn'); return null; }
  const { el } = frame(spec, 'button', { nolabel: true });
  const slot = () => slotFor(spec, ctx);
  const key = () => keyOf(spec, spec.a, ctx);
  const k = boneKey(spec, ctx, { a: spec.a, cls: spec.cls, label: spec.label, hold: spec.confirm === 'hold' ? spec.hold : 0, confirm: spec.confirm,
    arg: spec.arg, slot, key });
  if (spec.scope === 'slot') k.btn.setAttribute('data-slot', String(ctx.focus() === null ? '' : ctx.focus()));
  const why = whyLine();
  const cd = h('span', { class: 'hv-cd' });
  el.append(h('div', { class: 'hv-keyrow' }, k.btn, cd), why);
  let cdLeft = 0;
  const self = {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const en = !!(v && v.en === true);
      k.btn.disabled = !en;
      cls(el, 'hv-off', !en);
      text(why, !en && v && v.why ? str(v.why, 140) : !v ? DASH : '');
      show(why, !en);
      cdLeft = v && fin(v.cd) && v.cd > 0 ? v.cd : 0;
      text(cd, cdLeft > 0 ? Math.ceil(cdLeft) + ' s' : '');
      if (spec.scope === 'slot') attr(k.btn, 'data-slot', ctx.focus() === null ? '' : String(ctx.focus()));
      // an arm lasts only while the key is offered (CONTROLS 6.3): taken away, the question is forgotten - offered again,
      // it asks again before it acts
      if (!en && spec.confirm === 'arm') ctx.disarm(key());
      k.paintArm();
    },
    busy() { return k.isDown(); },
    tick(dt) {
      if (cdLeft > 0) { cdLeft = Math.max(0, cdLeft - dt); text(cd, cdLeft > 0 ? Math.ceil(cdLeft) + ' s' : ''); }
      if (spec.confirm === 'arm') k.paintArm();
    },
    key,
    holdKey: key,
    released() { k.release(); },
  };
  return self;
}

// a row of choices for a verb whose argument the player picks (ArgSpec.pick, num, keys, a food): v.c is
// [[value, label, on?], ...], at most twelve, each a small bone key that sends the verb with its value; lit when it is so
// now, all dim with the hive's why while the verb is not offered. A pair (spec.two) shows two rows: the first is chosen
// (and stays chosen while it is there), the second sends [first, second].
const CHIPS_MAX = 12;
function mkChips(spec, ctx) {
  if (!clsOk(spec.cls)) { logOnce('a control of an unknown class (' + str(spec.cls, 20) + ') is not drawn'); return null; }
  const { el } = frame(spec, 'chips');
  const two = Array.isArray(spec.two) ? spec.two : null;
  const slot = () => slotFor(spec, ctx);
  const idOf = (x) => (typeof x === 'string' ? 's:' : 'n:') + x;
  const good = (x) => typeof x === 'string' || fin(x);
  let en = false, first = null, cdLeft = 0;
  const cd = h('span', { class: 'hv-cd' });
  const why = whyLine();
  const rowOf = (name, i) => h('div', { class: 'hv-chiprow', role: 'group', 'aria-label': name, 'data-part': String(i) });
  const rows = two ? [rowOf(str(two[0], 40), 0), rowOf(str(two[1], 40), 1)] : [rowOf(str(spec.label, 40), 0)];
  if (two) el.append(h('div', { class: 'hv-chiplab' }, str(two[0], 40)), rows[0], h('div', { class: 'hv-chiplab' }, str(two[1], 40)), rows[1]);
  else el.append(rows[0]);
  el.append(h('div', { class: 'hv-chipfoot' }, cd, why));
  const chips = rows.map(() => new Map());
  const paint = () => {
    chips.forEach((m, part) => {
      const chooser = two && part === 0;
      for (const x of m.values()) {
        x.btn.disabled = !en || (!!two && part === 1 && first === null);
        const on = chooser ? x.v === first : x.on;
        cls(x.btn, 'on', on);
        x.btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        if (x.k) { if (!en && spec.confirm === 'arm') ctx.disarm(x.key()); x.k.paintArm(); }
      }
    });
  };
  const make = (v, label, part) => {
    if (two && part === 0) {
      const btn = h('button', { class: 'hv-chip', type: 'button', 'data-v': String(v), 'aria-pressed': 'false' }, label);
      btn.addEventListener('click', () => { if (btn.disabled) return; first = v; ctx.sound('click'); paint(); });
      return { v, label, btn };
    }
    const key = () => keyOf(spec, spec.a, ctx) + '|' + idOf(v) + (two ? '|' + idOf(first) : '');
    const k = boneKey(spec, ctx, { a: spec.a, cls: spec.cls, label, small: true, hold: numOr(spec.hold, 0), confirm: spec.confirm, slot, key,
      get arg() { return two ? [first, v] : v; } });
    k.btn.setAttribute('data-v', String(v));
    k.btn.classList.add('hv-chipkey');
    return { v, label, btn: k.btn, k, key };
  };
  const fill = (list, part) => {
    const m = chips[part], seen = new Set();
    for (const r of (Array.isArray(list) ? list : []).slice(0, CHIPS_MAX)) {
      if (!Array.isArray(r) || !good(r[0]) || seen.has(idOf(r[0]))) continue;
      const id = idOf(r[0]), label = str(r[1], 40) || String(r[0]);
      seen.add(id);
      let x = m.get(id);
      if (x && x.label !== label) { x.btn.remove(); m.delete(id); x = null; }     // (the same value under another name: a new key)
      if (!x) { x = make(r[0], label, part); m.set(id, x); }
      x.on = !!r[2];
      if (rows[part].children[seen.size - 1] !== x.btn) rows[part].insertBefore(x.btn, rows[part].children[seen.size - 1] || null);
    }
    for (const [id, x] of m) if (!seen.has(id)) { x.btn.remove(); m.delete(id); }
  };
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      en = !!(v && v.en === true);
      fill(v && v.c, 0);
      if (two) {
        fill(v && v.c2, 1);
        if (first !== null && !chips[0].has(idOf(first))) first = null;
        if (first === null && chips[0].size === 1) first = chips[0].values().next().value.v;      // (one to choose: chosen)
      }
      cls(el, 'hv-off', !en);
      text(why, !en && v && v.why ? str(v.why, 140) : !v ? DASH : '');
      show(why, !en);
      cdLeft = v && fin(v.cd) && v.cd > 0 ? v.cd : 0;
      text(cd, cdLeft > 0 ? Math.ceil(cdLeft) + ' s' : '');
      paint();
    },
    busy() { return chips.some((m) => [...m.values()].some((x) => x.k && x.k.isDown())); },
    tick(dt) {
      if (cdLeft > 0) { cdLeft = Math.max(0, cdLeft - dt); text(cd, cdLeft > 0 ? Math.ceil(cdLeft) + ' s' : ''); }
      if (spec.confirm === 'arm') for (const m of chips) for (const x of m.values()) if (x.k) x.k.paintArm();
    },
    released() { for (const m of chips) for (const x of m.values()) if (x.k) x.k.release(); },
  };
}

// a latch: a bone lever that drops into its catch; once set it stays down, dim, with the hive's why ("The hive must
// reset it.")
function mkToggle(spec, ctx) {
  if (!clsOk(spec.cls)) { logOnce('a control of an unknown class (' + str(spec.cls, 20) + ') is not drawn'); return null; }
  const { el } = frame(spec, 'toggle');
  const lever = h('span', { class: 'hv-lever' }, h('span', { class: 'hv-leverarm' }));
  const word = h('span', { class: 'hv-togword' }, str(spec.off, 20) || 'Off');
  const btn = h('button', { class: 'hv-latch hv-c-' + spec.cls, type: 'button', 'data-a': str(spec.a, 40), role: 'switch', 'aria-checked': 'false' }, lever, word);
  const why = whyLine();
  el.append(btn, why);
  let on = false;
  btn.addEventListener('click', () => {
    if (btn.disabled) return;
    if (ctx.act(spec.w, spec.a, slotFor(spec, ctx), null) !== null) ctx.sound('click');
  });
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      on = !!(v && v.on);
      const en = !!(v && v.en === true);
      btn.disabled = !en;
      cls(btn, 'on', on);
      btn.setAttribute('aria-checked', on ? 'true' : 'false');
      text(word, on ? str(spec.on, 20) || 'On' : str(spec.off, 20) || 'Off');
      text(why, !en && v && v.why ? str(v.why, 140) : !v ? DASH : '');
      show(why, !en);
    },
  };
}

// a row of fixed phrases (CONTROLS 2.14: never free text), with a cooldown ring while they rest
function mkPhrases(spec, ctx) {
  if (!clsOk(spec.cls)) { logOnce('a control of an unknown class (' + str(spec.cls, 20) + ') is not drawn'); return null; }
  const { el } = frame(spec, 'phrases');
  const items = (Array.isArray(spec.items) ? spec.items : []).filter((i) => i && typeof i.k === 'string').slice(0, 8);
  const row = h('div', { class: 'hv-phrow' });
  const btns = items.map((it) => {
    const b = h('button', { class: 'hv-phrase hv-c-' + spec.cls, type: 'button', 'data-a': str(spec.a, 40), 'data-k': it.k },
      h('span', { class: 'hv-q' }, '\u201c'), h('span', {}, str(it.label, 60) || it.k), h('span', { class: 'hv-q' }, '\u201d'));
    b.addEventListener('click', () => {
      if (b.disabled) return;
      if (ctx.act(spec.w, spec.a, slotFor(spec, ctx), it.k) !== null) ctx.sound('click');
    });
    row.appendChild(b);
    return b;
  });
  const ringc = svg('circle', { cx: 9, cy: 9, r: 7, class: 'hv-cdring', 'stroke-dasharray': '44 44', 'stroke-dashoffset': '0' });
  const cdl = h('span', { class: 'hv-cdl' }, svg('svg', { viewBox: '0 0 18 18', width: 18, height: 18, 'aria-hidden': 'true' },
    svg('circle', { cx: 9, cy: 9, r: 7, class: 'hv-cdbase' }), ringc), h('span', { class: 'hv-cdtxt' }));
  const why = whyLine();
  el.append(row, h('div', { class: 'hv-phfoot' }, cdl, why));
  let cdLeft = 0, cd0 = 0;
  const paintCd = () => {
    show(cdl, cdLeft > 0);
    const f = cd0 > 0 ? cdLeft / cd0 : 0;
    ringc.setAttribute('stroke-dashoffset', (44 * (1 - f)).toFixed(1));
    text(cdl.lastChild, cdLeft > 0 ? Math.ceil(cdLeft) + ' s' : '');
  };
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const en = !!(v && v.en === true);
      for (const b of btns) b.disabled = !en;
      const c = v && fin(v.cd) && v.cd > 0 ? v.cd : 0;
      if (c > cdLeft + 0.5) cd0 = c;
      cdLeft = c;
      paintCd();
      text(why, !en && v && v.why ? str(v.why, 140) : !v ? DASH : '');
      show(why, !en && !(cdLeft > 0));
    },
    tick(dt) { if (cdLeft > 0) { cdLeft = Math.max(0, cdLeft - dt); paintCd(); } },
  };
}

// ---------------------------------------------------------------------------------------------------------- the one-way dial
// A vertical spine with a vertebra slider: the safe sweep (from the current value to the limit) lit, the rest hatched; a
// notch at the hive's own setting; the floor (or cap) a red (amber) pin; the value and unit beside it. It moves only in
// its safe direction: a drag the other way stops at the current value with a visible clunk (the slider bumps) and the tip
// "It turns only down."; arrows step, PageDown/PageUp five steps, Home to the limit - all previewed (the toll, the header
// gauge's ghost needle and a note, through panel_math) before anything is sent; it sends once, on release (or Enter, or
// leaving it): hdev_act {a: 'dial', slot, arg: [p, value]}.
function mkDial(spec, ctx) {
  const { el } = frame(spec, 'dial');
  const lo = numOr(spec.lo, 0), hi = numOr(spec.hi, 1) > lo ? numOr(spec.hi, 1) : lo + 1;
  const dir = spec.dir === 1 ? 1 : -1;
  const step = numOr(spec.step, 0) > 0 ? spec.step : (hi - lo) / 20;
  const dec = Number.isInteger(spec.dec) ? spec.dec : 2;
  const unit = str(spec.unit, 12);
  const H = 110;
  const ypos = (v) => (1 - c01((v - lo) / (hi - lo))) * 100;
  const sweep = h('span', { class: 'hv-dsweep' });
  const hatch = h('span', { class: 'hv-dhatch' });
  const notch = h('span', { class: 'hv-dnotch', title: 'The hive\'s own setting' });
  const pin = h('span', { class: 'hv-dpin ' + (dir < 0 ? 'floor' : 'cap'), title: dir < 0 ? 'Its floor' : 'Its cap' });
  const knob = h('span', { class: 'hv-dknob' }, h('span', { class: 'hv-dknobwing' }));
  const ticks = h('span', { class: 'hv-dticks' });
  const track = h('div', { class: 'hv-dtrack', role: 'slider', tabindex: '0', 'data-a': 'dial', 'data-p': str(spec.p, 24),
    'aria-label': str(spec.label, 40), 'aria-valuemin': String(lo), 'aria-valuemax': String(hi), 'aria-orientation': 'vertical' },
  ticks, hatch, sweep, notch, pin, knob);
  track.style.height = H + 'px';
  if (fin(spec.hive)) notch.style.top = ypos(spec.hive).toFixed(1) + '%';
  if (fin(spec.lim)) pin.style.top = ypos(spec.lim).toFixed(1) + '%';
  const val = h('div', { class: 'hv-dval' }, DASH);
  const way = h('div', { class: 'hv-dway' }, dir < 0 ? 'It turns only down.' : 'It turns only up.');
  const lim = h('div', { class: 'hv-dlim' });
  const prev = h('div', { class: 'hv-dprev' });
  const why = whyLine();
  if (fin(spec.lim)) text(lim, (dir < 0 ? 'floor ' : 'cap ') + fmt(spec.lim, dec) + (unit ? ' ' + unit : '') + (fin(spec.hive) ? ' \u00b7 the hive sets ' + fmt(spec.hive, dec) : ''));
  const ends = h('div', { class: 'hv-dends' }, h('span', {}, fmt(hi, dec)), h('span', {}, fmt(lo, dec)));
  el.append(h('div', { class: 'hv-drow' }, h('div', { class: 'hv-dspine' }, track, ends), h('div', { class: 'hv-dinfo' }, val, way, lim, prev, why)));
  let cur = null, range = null, en = false, shown = null, drag = false, keyed = false, bumpT = 0, sentV = null;
  const paint = () => {
    const v = shown !== null ? shown : cur;
    if (v === null) { knob.style.display = 'none'; dash(val); return; }
    knob.style.display = '';
    knob.style.top = ypos(v).toFixed(1) + '%';
    text(val, fmt(v, dec) + (unit ? ' ' + unit : ''));
    if (range) {
      const a = ypos(range[1]), b = ypos(range[0]);
      sweep.style.top = a.toFixed(1) + '%';
      sweep.style.height = Math.max(0, b - a).toFixed(1) + '%';
      if (dir < 0) { hatch.style.top = '0%'; hatch.style.height = a.toFixed(1) + '%'; } else { hatch.style.top = b.toFixed(1) + '%'; hatch.style.height = (100 - b).toFixed(1) + '%'; }
    }
    track.setAttribute('aria-valuenow', String(v));
    track.setAttribute('aria-valuetext', fmt(v, dec) + (unit ? ' ' + unit : '') + ', turns only ' + (dir < 0 ? 'down' : 'up'));
  };
  const take = (want) => {
    if (cur === null || !range) return null;
    const t = PM.dialTake(want, cur, spec.lim, dir, step, dec);
    return fin(t) ? t : null;
  };
  const bump = () => {
    if (bumpT > 0) return;
    bumpT = 0.3;
    cls(knob, 'bump', true);
    cls(way, 'hv-warnnote', true);
    ctx.sound('clunk');
  };
  const preview = () => { if (shown !== null && shown !== cur) { ctx.preview(spec.p, shown, self); text(prev, ctx.previewNote ? ctx.previewNote(spec.p, shown) : ''); } else { ctx.preview(spec.p, null, self); text(prev, ''); } };
  const toward = (v) => {
    // v: the value asked for (from a drag or a key); past the current value the unsafe way: the clunk
    if (cur === null) return;
    if ((dir < 0 && v > cur + 1e-9) || (dir > 0 && v < cur - 1e-9)) bump();
    const t = take(v);
    if (t !== null) shown = t;
    paint();
    preview();
  };
  const fromY = (clientY) => {
    let r = null;
    try { r = track.getBoundingClientRect(); } catch (e) { r = null; }
    if (!r || !(r.height > 0)) return null;
    const f = 1 - (clientY - r.top) / r.height;
    return lo + (hi - lo) * c01(f);
  };
  // sent once, on release: the knob then stays where it was let go (the dial is busy while its act waits, so an echo
  // of the old setting is held back) until the answer - a done one drops that stale echo and the server's own value
  // follows; any other answer puts the knob back on the server's setting
  const send = () => {
    keyed = false;
    if (shown === null || cur === null || shown === cur || !en) { shown = null; paint(); preview(); return; }
    const v = shown;
    if (ctx.act(spec.w, 'dial', slotFor(spec, ctx), [spec.p, v]) === null) { shown = null; paint(); preview(); return; }
    sentV = v;
    ctx.sound('click');
    preview();
  };
  const waiting = () => !!(ctx.pending && ctx.pending(spec.w));
  track.addEventListener('pointerdown', (e) => {
    if (!en || waiting()) return;
    drag = true;
    try { if (track.setPointerCapture && e.pointerId !== undefined) track.setPointerCapture(e.pointerId); } catch (err) { /* fine */ }
    const v = fromY(e.clientY);
    if (v !== null) toward(v);
  });
  track.addEventListener('pointermove', (e) => { if (!drag) return; const v = fromY(e.clientY); if (v !== null) toward(v); });
  const up = () => { if (!drag) return; drag = false; send(); };
  track.addEventListener('pointerup', up);
  track.addEventListener('pointercancel', up);
  track.addEventListener('lostpointercapture', up);
  track.addEventListener('keydown', (e) => {
    if (!en || cur === null) return;
    if (waiting()) { if (/^(Arrow|Page|Home|End|Enter)/.test(e.key || '')) { if (e.preventDefault) e.preventDefault(); if (e.stopPropagation) e.stopPropagation(); } return; }
    const base = shown !== null ? shown : cur;
    const k = e.key;
    let used = true;
    const safe = dir < 0 ? (k === 'ArrowLeft' || k === 'ArrowDown') : (k === 'ArrowRight' || k === 'ArrowUp');
    const unsafe = dir < 0 ? (k === 'ArrowRight' || k === 'ArrowUp') : (k === 'ArrowLeft' || k === 'ArrowDown');
    if (safe) { keyed = true; toward(base + dir * step); }
    else if (unsafe) { bump(); }
    else if ((dir < 0 && k === 'PageDown') || (dir > 0 && k === 'PageUp')) { keyed = true; toward(base + dir * step * 5); }
    else if (k === 'PageDown' || k === 'PageUp') bump();
    else if (k === 'Home' || k === 'End') { keyed = true; toward(numOr(spec.lim, base)); }
    else if (k === 'Enter') send();
    else used = false;
    if (used) { if (e.preventDefault) e.preventDefault(); if (e.stopPropagation) e.stopPropagation(); }
  });
  track.addEventListener('blur', () => { if (keyed) send(); });
  const self = {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const ok = v && typeof v === 'object' && fin(v.cur);
      cur = ok ? v.cur : null;
      range = ok && Array.isArray(v.range) && fin(v.range[0]) && fin(v.range[1]) ? [Math.min(v.range[0], v.range[1]), Math.max(v.range[0], v.range[1])] : (ok ? [cur, cur] : null);
      en = !!(ok && v.en === true);
      cls(el, 'hv-off', !en);
      track.setAttribute('aria-disabled', en ? 'false' : 'true');
      text(why, !en ? (v && v.why ? str(v.why, 140) : DASH) : '');
      show(why, !en);
      const had = shown !== null;
      if (!drag && !keyed) shown = null;
      else if (shown !== null && range) { const t = take(shown); shown = t; }
      paint();
      if (had && shown === null) preview();        // (the server's setting now shown: the ghost needles and the note go)
    },
    busy() { return drag || keyed || waiting(); },
    tick(dt) {
      if (bumpT > 0) { bumpT -= dt; if (bumpT <= 0) { cls(knob, 'bump', false); cls(way, 'hv-warnnote', false); } }
    },
    // the answer to its own act (the panel hands it over): done - the echo held back while it waited is stale, and the
    // server's new setting follows in the live update; anything else - back to the server's setting
    onResult(m) {
      const sent = sentV;
      sentV = null;
      if (m && m.ok === true) {
        // (a value held back that already carries the new setting - the live update came first - is kept; an older one
        // is dropped)
        const q = ctx.peekQueued ? ctx.peekQueued(spec.w) : undefined;
        const qv = q !== undefined ? unwrap(q).v : null;
        const qcur = qv && typeof qv === 'object' && fin(qv.cur) ? qv.cur : null;
        const fresh = qcur !== null && sent !== null && Math.abs(qcur - sent) <= step / 2 + 1e-9;
        if (q !== undefined && !fresh && ctx.dropQueued) ctx.dropQueued(spec.w);
        return;
      }
      if (!drag && !keyed) { shown = null; paint(); preview(); }
    },
    // for tests and the panel: the value it shows (the dragged one while held)
    shown() { return shown !== null ? shown : cur; },
    dragTo(v) { drag = true; toward(v); },
    release() { up(); },
  };
  return self;
}

// ---------------------------------------------------------------------------------------------------------- sequences
// a chain of vertebrae joined by a spine: each step its numeral, its label and its state - locked: dim, with why; ready:
// lit green, with its key; run: amber, a gauge of its progress (a gentle swell, never a flash); done: bone, a check. Only
// ready steps respond (the guard offers only them). A step's key holds when the step's verb holds.
function mkSeq(spec, ctx) {
  if (!clsOk(spec.cls)) { logOnce('a sequence of an unknown class (' + str(spec.cls, 20) + ') is not drawn'); return null; }
  const { el } = frame(spec, 'seq', { cls: 'hv-c-' + spec.cls });
  const steps = (Array.isArray(spec.steps) ? spec.steps : []).filter((s) => s && typeof s === 'object').slice(0, 12);
  const chain = h('div', { class: 'hv-chain' });
  el.appendChild(chain);
  const sid = str(spec.s, 24) || str(spec.w, 24);
  const rows = steps.map((st, i) => {
    const node = h('span', { class: 'hv-vnode' }, glyphLine(PM.glyphNum(i + 1), 9, { cls: 'hv-vnum' }), h('span', { class: 'hv-vdig' }, String(i + 1)));
    node.style.opacity = '0.55';
    const lab = h('div', { class: 'hv-slab' }, str(st.label, 60) || str(st.a, 40) || 'Wait');
    const state = h('div', { class: 'hv-sstate' });
    const bar = h('div', { class: 'hv-sbar' }, h('div', { class: 'hv-sbarfill' }));
    show(bar, false);
    const body = h('div', { class: 'hv-sbody' }, lab, state, bar);
    const row = h('div', { class: 'hv-step', 'data-step': sid + '.' + i, 'data-state': 'locked' }, node, body);
    let key = null;
    if (!st.auto && typeof st.a === 'string' && st.a) {
      key = boneKey(spec, ctx, { a: st.a, cls: spec.cls, label: numOr(st.hold, 0) > 0 ? 'Hold ' + fmt(st.hold, st.hold % 1 ? 1 : 0) + ' s' : 'Do it', hold: st.hold, confirm: numOr(st.hold, 0) > 0 ? 'hold' : 'none',
        slot: () => slotFor(spec, ctx), key: () => keyOf(spec, st.a, ctx), small: true });
      key.btn.disabled = true;
      row.appendChild(h('div', { class: 'hv-skey' }, key.btn));
    }
    chain.appendChild(row);
    return { row, node, state, bar, fill: bar.firstChild, key, st: 'locked', want: 0.55 };
  });
  let t = 0;
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const sts = v && Array.isArray(v.st) ? v.st : [];
      rows.forEach((r, i) => {
        const s = Array.isArray(sts[i]) ? sts[i] : ['locked', null, 0];
        const st = ['done', 'run', 'ready', 'locked'].includes(s[0]) ? s[0] : 'locked';
        if (st === 'done' && r.st !== 'done' && r.st !== 'locked') ctx.sound('thrum');
        r.st = st;
        attr(r.row, 'data-state', st);
        const why = typeof s[1] === 'string' ? s[1].slice(0, 140) : '';
        const prog = fin(s[2]) ? c01(s[2]) : 0;
        text(r.state, st === 'done' ? 'Done' : st === 'run' ? 'Under way ' + Math.round(prog * 100) + '%' : st === 'ready' ? (numOr(steps[i].hold, 0) > 0 ? 'Ready: hold ' + steps[i].hold + ' s' : 'Ready') : why || 'Not yet');
        show(r.bar, st === 'run');
        r.fill.style.width = (prog * 100).toFixed(1) + '%';
        if (r.key) {
          r.key.btn.disabled = st !== 'ready';
          show(r.key.btn, st !== 'done');
        }
        r.want = st === 'locked' ? 0.55 : 1.0;
      });
    },
    busy() { return rows.some((r) => r.key && r.key.isDown()); },
    tick(dt, now) {
      t = now;
      const k = Math.min(0.2, 0.2 * dt * 60);
      const calm = !!(ctx.calm && ctx.calm());
      for (const r of rows) {
        // a running step swells gently (0.8 Hz, +-22 %) - steady when less motion is asked for: its amber, its words
        // ("Under way N%") and its bar say it runs
        const want = r.st === 'run' && !calm ? 0.78 + 0.22 * Math.sin(2 * Math.PI * 0.8 * t) : r.want;
        const cur = Number(r.node.style.opacity);
        const c = fin(cur) ? cur : want;
        const nx = Math.abs(want - c) <= k ? want : c + Math.sign(want - c) * k;
        if (Math.abs(nx - c) > 1e-4 || r.node.style.opacity === '') r.node.style.opacity = nx.toFixed(3);
      }
    },
  };
}

// ---------------------------------------------------------------------------------------------------------- glyph locks
// CONTROLS 2.10's five types, each its own control; the input is turned here without a message and sent once, on
// submit; three wrong answers and it will not turn again for 30 s. The clue is the server's (the value's clue: the device
// in the world shows the same one, from its tile's st.clue).
//   match  three rings of the six glyphs of a band (upper, middle, lower) round the composite cut into the device
//   order  toggles marked with glyphs under a strip that lights their glyphs in the order to press them
//   timing a ring breathing on the server's time, dimmest where a press is judged right; a Catch key
//   pins   the drum's pins, toggled freely over the hive's call pattern
//   align  two rings to line up with their glowing marks; how true, in a word
// an order lock's toggle i is marked with a composite of its own (the numerals if two would look alike)
export function orderGlyphs(lockId, n) {
  const out = [];
  for (let i = 0; i < n; i++) out.push(PM.glyphWord('order:' + lockId + ':' + i)[0]);
  return new Set(out).size === out.length ? out : out.map((x, i) => GLYPH_NUM0 + ((i + 1) % 6));
}
const LOCK_KEY = { match: 'Try the rings', order: 'Press them in turn', timing: 'Catch it', pins: 'Set the pins', align: 'Set it true' };
const LOCK_TRIES = 3;         // (of a spec that says nothing: a lock's own count is spec.tries)
const BAND_NAMES = ['upper', 'middle', 'lower'];
// one zone glyph alone (the strokes of a band's glyph) in a box of px, as an SVG group
function zoneGlyph(strokes, px) {
  const s = px / 4;
  let d = '';
  for (const st of strokes || []) {
    if (Array.isArray(st)) st.forEach(([x, y], i) => { d += (i ? 'L' : 'M') + (x * s).toFixed(2) + ' ' + (y * s).toFixed(2); });
    else if (st && st.ring) {
      const [cx, cy, r] = st.ring, R = r * s, X = cx * s, Y = cy * s;
      d += 'M' + (X - R).toFixed(2) + ' ' + Y.toFixed(2) + 'a' + R.toFixed(2) + ' ' + R.toFixed(2) + ' 0 1 0 ' + (2 * R).toFixed(2) + ' 0a'
        + R.toFixed(2) + ' ' + R.toFixed(2) + ' 0 1 0 ' + (-2 * R).toFixed(2) + ' 0';
    }
  }
  return svg('g', {}, svg('path', { d: d || 'M0 0', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.5, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
}
const ease02 = (el, want, k = 0.2) => {
  const cur = Number(el.style.opacity);
  const c = el.style.opacity === '' || !fin(cur) ? want : cur;
  const nx = Math.abs(want - c) <= k ? want : c + Math.sign(want - c) * k;
  if (el.style.opacity === '' || Math.abs(nx - c) > 1e-4) el.style.opacity = nx.toFixed(3);
};
function mkLock(spec, ctx) {
  const ltype = ['match', 'order', 'timing', 'pins', 'align'].includes(spec.ltype) ? spec.ltype : null;
  if (!ltype) { logOnce('a lock of an unknown type (' + str(spec.ltype, 20) + ') is drawn as a dash'); return undefined; }
  const { el } = frame(spec, 'lock', { cls: 'hv-lock-' + ltype });
  const lid = str(spec.l, 24) || 'lock';
  const n = Number.isInteger(spec.n) && spec.n > 0 ? Math.min(spec.n, ltype === 'match' ? 3 : 6) : (ltype === 'align' ? 2 : 3);
  const kk = Number.isInteger(spec.k) && spec.k > 1 ? Math.min(spec.k, 6) : 6;
  const status = h('div', { class: 'hv-lstatus' });
  const body = h('div', { class: 'hv-lbody' });
  const hint = h('div', { class: 'hv-lhint' });
  const keyTxt = h('span', { class: 'hv-keytxt' }, LOCK_KEY[ltype]);
  const keyBtn = h('button', { class: 'hv-key hv-small hv-c-sabotage hv-lsubmit', type: 'button', 'data-a': str(spec.a, 40) }, h('span', { class: 'hv-keypic' }, pict(ltype === 'timing' ? 'warn' : 'lock', 12)), keyTxt);
  el.append(status, body, h('div', { class: 'hv-lfoot' }, keyBtn, hint));
  el.setAttribute('tabindex', '0');
  let st = 'shut', tries = 0, until = 0, clue, t0 = null, shake = 0, why = '';
  // the type's own parts: answer() (null: not complete), keys(e), paint(), reset() (a new clue), tick(now)
  const T = { answer: () => null, keys: () => false, paint: () => {}, reset: () => {}, tick: () => {} };
  if (ltype === 'match') {
    const S = 172, C = S / 2;
    const g = svg('svg', { class: 'hv-lsvg', viewBox: '0 0 ' + S + ' ' + S, width: S, height: S, 'aria-hidden': 'true' });
    g.appendChild(svg('circle', { cx: C, cy: C, r: 27, class: 'hv-lcore' }));
    const clueG = svg('g', { class: 'hv-lclue' });
    g.appendChild(clueG);
    const zones = [GLYPHS.top, GLYPHS.mid, GLYPHS.bot];
    const sel = new Array(n).fill(0);
    const rings = [];
    for (let j = 0; j < n; j++) {
      const R = 40 + j * 20;
      const ringG = svg('g', { class: 'hv-lring', 'data-ring': String(j) });
      ringG.appendChild(svg('circle', { cx: C, cy: C, r: R, class: 'hv-lringline' }));
      for (let q = 0; q < kk; q++) {
        const a = -Math.PI / 2 + q * 2 * Math.PI / kk;
        const gz = zoneGlyph(zones[j][q], 13);
        gz.setAttribute('transform', 'translate(' + (C + Math.cos(a) * R - 6.5).toFixed(1) + ' ' + (C + Math.sin(a) * R - 6.5).toFixed(1) + ')');
        gz.setAttribute('class', 'hv-lz');
        ringG.appendChild(gz);
      }
      g.appendChild(ringG);
      rings.push(ringG);
    }
    g.appendChild(svg('path', { d: 'M' + (C - 5) + ' 1 L' + (C + 5) + ' 1 L' + C + ' 8 Z', class: 'hv-lpointer' }));
    const mine = h('span', { class: 'hv-lmine' });
    let mineT = -1;
    const cut = h('span', { class: 'hv-lcut' });
    const pick = h('div', { class: 'hv-lpick' });
    let fr = 0;
    const turn = (j, d) => { if (st !== 'shut') return; sel[j] = ((sel[j] + d) % kk + kk) % kk; ctx.sound('tick'); T.paint(); };
    const cells = sel.map((_, j) => {
      const l = h('button', { class: 'hv-lturn', type: 'button', 'aria-label': 'Turn the ' + BAND_NAMES[j] + ' ring back' }, '\u2039');
      const r = h('button', { class: 'hv-lturn', type: 'button', 'aria-label': 'Turn the ' + BAND_NAMES[j] + ' ring on' }, '\u203a');
      l.addEventListener('click', () => { fr = j; turn(j, -1); });
      r.addEventListener('click', () => { fr = j; turn(j, 1); });
      const c = h('span', { class: 'hv-lpcell', 'data-ring': String(j) }, l, h('span', { class: 'hv-lzname' }, BAND_NAMES[j]), r);
      pick.appendChild(c);
      return c;
    });
    rings.forEach((rg, j) => rg.addEventListener('click', () => { fr = j; turn(j, 1); }));
    body.append(h('div', { class: 'hv-lmatch' }, g, h('div', { class: 'hv-lside' },
      h('div', { class: 'hv-lcap' }, 'Cut into it'), cut, h('div', { class: 'hv-lcap' }, 'Your rings make'), mine)), pick);
    T.paint = () => {
      rings.forEach((rg, j) => rg.setAttribute('transform', 'rotate(' + (-(sel[j] * 360) / kk).toFixed(1) + ' ' + C + ' ' + C + ')'));
      cells.forEach((c, j) => cls(c, 'on', j === fr));
      const t = (sel[0] || 0) * 36 + (sel[1] || 0) * 6 + (sel[2] || 0);
      if (t !== mineT) {                                   // (drawn again only when a ring turned)
        mineT = t;
        while (mine.firstChild) mine.removeChild(mine.firstChild);
        mine.appendChild(glyphBox(t, 30, { cls: 'hv-lmineg' }));
      }
    };
    T.reset = () => {
      while (cut.firstChild) cut.removeChild(cut.firstChild);
      while (clueG.firstChild) clueG.removeChild(clueG.firstChild);
      const ok = Array.isArray(clue) && clue.length >= 3 && clue.slice(0, 3).every((x) => Number.isInteger(x) && x >= 0 && x < 6);
      if (ok) {
        const t = clue[0] * 36 + clue[1] * 6 + clue[2];
        cut.appendChild(glyphBox(t, 30, { cls: 'hv-lcutg' }));
        const big = glyphBox(t, 30, { cls: 'hv-lclueg' });
        big.setAttribute('x', String(C - 17)); big.setAttribute('y', String(C - 17));
        clueG.appendChild(big);
      }
    };
    T.keys = (e) => {
      if (e.key === 'ArrowLeft') { fr = (fr + n - 1) % n; T.paint(); return true; }
      if (e.key === 'ArrowRight') { fr = (fr + 1) % n; T.paint(); return true; }
      if (e.key === 'ArrowUp') { turn(fr, 1); return true; }
      if (e.key === 'ArrowDown') { turn(fr, -1); return true; }
      return false;
    };
    T.answer = () => sel.slice();
  } else if (ltype === 'order') {
    const marks = orderGlyphs(lid, n);
    const strip = h('div', { class: 'hv-lstrip', 'aria-hidden': 'true' });
    // (each strip glyph carries its place in the order as a numeral, shown only when less motion is asked for: the clue
    // then reads still instead of lighting in turn)
    const ranks = [];
    const lit = marks.map((t) => {
      const rk = h('span', { class: 'hv-lsrank' });
      const c = h('span', { class: 'hv-lscell' }, glyphBox(t, 20), rk);
      c.style.opacity = '0.56';
      strip.appendChild(c);
      ranks.push(rk);
      return c;
    });
    const stillNote = h('div', { class: 'hv-lcap hv-lstill' });
    const tog = h('div', { class: 'hv-ltoggles' });
    const pressed = [];
    const press = (i) => { if (st !== 'shut' || pressed.includes(i) || pressed.length >= n) return; pressed.push(i); ctx.sound('tick'); T.paint(); };
    const btns = marks.map((t, i) => {
      const b = h('button', { class: 'hv-ltog', type: 'button', 'data-i': String(i), 'aria-pressed': 'false', 'aria-label': 'Toggle ' + (i + 1) },
        glyphBox(t, 22), h('span', { class: 'hv-ltogn' }));
      b.addEventListener('click', () => press(i));
      tog.appendChild(b);
      return b;
    });
    const clr = h('button', { class: 'hv-linkbtn', type: 'button' }, 'Clear');
    clr.addEventListener('click', () => { pressed.length = 0; T.paint(); });
    body.append(h('div', { class: 'hv-lcap' }, 'The device lights them in turn: press them in that order'), strip, stillNote, h('div', { class: 'hv-lrow2' }, tog, clr));
    show(stillNote, false);
    T.paint = () => btns.forEach((b, i) => {
      const k = pressed.indexOf(i);
      cls(b, 'on', k >= 0);
      b.setAttribute('aria-pressed', k >= 0 ? 'true' : 'false');
      text(b.lastChild, k >= 0 ? String(k + 1) : '');
    });
    T.reset = () => { pressed.length = 0; T.paint(); };
    T.keys = (e) => { const d = Number(e.key); if (Number.isInteger(d) && d >= 1 && d <= n) { press(d - 1); return true; } return false; };
    T.answer = () => (pressed.length === n ? pressed.slice() : null);
    let rankKey = null;
    T.tick = (now) => {
      // each glyph lit 0.8 s in the clue's order, then 1.6 s with none lit: 0.78 +- 0.22, eased (never a flash); asked
      // for less motion, every glyph holds at 0.78 and its numeral says when to press it
      const ord = Array.isArray(clue) ? clue.filter((x) => Number.isInteger(x) && x >= 0 && x < n) : [];
      const calm = !!(ctx.calm && ctx.calm());
      const key = calm ? ord.join(',') : '';
      if (key !== rankKey) {
        rankKey = key;
        ranks.forEach((rk, i) => text(rk, calm && ord.includes(i) ? String(ord.indexOf(i) + 1) : ''));
        show(stillNote, calm && ord.length > 0);
        text(stillNote, calm && ord.length ? 'Read still: press the glyph marked 1, then 2' + (ord.length > 2 ? ', then 3' : '') + (ord.length > 3 ? ' and on' : '') + '.' : '');
      }
      if (calm) { lit.forEach((c) => ease02(c, 0.78, 0.12)); return; }
      const cyc = ord.length * 0.8 + 1.6;
      const p = ord.length ? ((now % cyc) + cyc) % cyc : cyc;
      const k = p < ord.length * 0.8 ? ord[Math.floor(p / 0.8)] : -1;
      lit.forEach((c, i) => ease02(c, i === k ? 1.0 : 0.56, 0.12));
    };
  } else if (ltype === 'timing') {
    const S = 100, C = 50;
    const ring = svg('circle', { cx: C, cy: C, r: 34, class: 'hv-ltring' });
    ring.style.opacity = '0.78';
    const g = svg('svg', { class: 'hv-lsvg', viewBox: '0 0 ' + S + ' ' + S, width: S, height: S, 'aria-hidden': 'true' },
      svg('circle', { cx: C, cy: C, r: 43, class: 'hv-lringline' }), ring, svg('circle', { cx: C, cy: C, r: 22, class: 'hv-lcore' }));
    // asked for less motion, the ring holds still and a line says when it is at its faintest ("Now - catch it.")
    const nowLine = h('div', { class: 'hv-ltnow', 'aria-live': 'off' });
    show(nowLine, false);
    body.append(h('div', { class: 'hv-ltiming' }, g, h('div', { class: 'hv-lside' }, h('div', { class: 'hv-lcap' }, 'It breathes slowly. Catch it as the ring dims to its faintest.'), nowLine)));
    T.answer = () => null;
    let nowKey = null;
    T.tick = () => {
      if (!fin(t0)) return;
      const calm = !!(ctx.calm && ctx.calm());
      const key = calm ? (PM.timingOk(ctx.rt(), t0) ? 'now' : 'wait') : '';
      if (key !== nowKey) {
        nowKey = key;
        show(nowLine, calm);
        text(nowLine, key === 'now' ? 'Now - catch it.' : key === 'wait' ? 'Not yet: wait for it...' : '');
        cls(nowLine, 'on', key === 'now');
      }
      ease02(ring, calm ? 0.78 : PM.timingGlow(ctx.rt(), t0), 0.2);
    };
  } else if (ltype === 'pins') {
    const R = Number.isInteger(spec.rows) && spec.rows > 0 ? Math.min(spec.rows, 6) : 3;
    const Cc = Number.isInteger(spec.cols) && spec.cols > 0 ? Math.min(spec.cols, 12) : 6;
    const grid = [], pins = [], notes = [];
    const box = h('div', { class: 'hv-lpins' });
    box.style.gridTemplateColumns = 'repeat(' + Cc + ', 22px) auto';
    for (let r = 0; r < R; r++) {
      grid.push(new Array(Cc).fill(false));
      pins.push([]);
      for (let c = 0; c < Cc; c++) {
        const b = h('button', { class: 'hv-lpin', type: 'button', 'aria-pressed': 'false', 'data-r': String(r), 'data-c': String(c), 'aria-label': 'Pin ' + (r + 1) + '.' + (c + 1) });
        b.addEventListener('click', () => { if (st !== 'shut') return; grid[r][c] = !grid[r][c]; ctx.sound('tick'); T.paint(); });
        box.appendChild(b);
        pins[r].push(b);
      }
      const nt = h('span', { class: 'hv-lpnote' });
      box.appendChild(nt);
      notes.push(nt);
    }
    body.append(h('div', { class: 'hv-lcap' }, 'Each row must differ from the hive\'s call by two pins or more, keep two pins, and no two rows may be alike. The ringed pins are the call.'), box);
    T.paint = () => {
      const orig = Array.isArray(clue) ? clue : null;
      for (let r = 0; r < R; r++) {
        let diff = 0, on = 0;
        for (let c = 0; c < Cc; c++) {
          const o = !!(orig && Array.isArray(orig[r]) && orig[r][c] === true);
          cls(pins[r][c], 'on', grid[r][c]);
          cls(pins[r][c], 'orig', o);
          pins[r][c].setAttribute('aria-pressed', grid[r][c] ? 'true' : 'false');
          if (grid[r][c] !== o) diff++;
          if (grid[r][c]) on++;
        }
        const good = diff >= 2 && on >= 2;
        text(notes[r], good ? '\u2713' : diff < 2 ? 'change ' + (2 - diff) + ' more' : 'keep ' + (2 - on) + ' more');
        cls(notes[r], 'good', good);
      }
      const ok = orig ? PM.pinsOk(orig, grid) : false;
      text(hint, st === 'shut' ? (ok ? 'The drum will take it.' : 'Not yet a pattern the drum will take.') : '');
    };
    T.reset = () => {
      for (let r = 0; r < R; r++) for (let c = 0; c < Cc; c++) grid[r][c] = !!(Array.isArray(clue) && Array.isArray(clue[r]) && clue[r][c] === true);
      T.paint();
    };
    T.answer = () => grid.map((r) => r.slice());
  } else {
    const S = 150, C = 75;
    const m = Math.min(n, 3);
    const vals = new Array(m).fill(0.5);
    const g = svg('svg', { class: 'hv-lsvg', viewBox: '0 0 ' + S + ' ' + S, width: S, height: S, 'aria-hidden': 'true' });
    const arcs = [];
    for (let j = 0; j < m; j++) {
      const R = 34 + j * 20;
      const target = svg('line', { class: 'hv-ltarget', x1: C, y1: C - R - 7, x2: C, y2: C - R + 7 });
      const hand = svg('g', { class: 'hv-lhand' }, svg('circle', { cx: C, cy: C - R, r: 5 }));
      g.append(svg('circle', { cx: C, cy: C, r: R, class: 'hv-lringline' }), target, hand);
      arcs.push({ target, hand });
    }
    let fa = 0;
    const turn = (j, d) => { if (st !== 'shut') return; vals[j] = Math.max(0, Math.min(1, PM.roundD(vals[j] + d, 2))); ctx.sound('tick'); T.paint(); };
    const pick = h('div', { class: 'hv-lpick' });
    const cells = arcs.map((_, j) => {
      const l = h('button', { class: 'hv-lturn', type: 'button', 'aria-label': 'Turn ring ' + (j + 1) + ' back' }, '\u2039');
      const r = h('button', { class: 'hv-lturn', type: 'button', 'aria-label': 'Turn ring ' + (j + 1) + ' on' }, '\u203a');
      l.addEventListener('click', () => { fa = j; turn(j, -0.02); });
      r.addEventListener('click', () => { fa = j; turn(j, 0.02); });
      const c = h('span', { class: 'hv-lpcell' }, l, h('span', { class: 'hv-lzname' }, 'ring ' + (j + 1)), r);
      pick.appendChild(c);
      return c;
    });
    body.append(h('div', { class: 'hv-lmatch' }, g, h('div', { class: 'hv-lside' }, h('div', { class: 'hv-lcap' }, 'Turn each ring until its bead sits on its glowing mark.'))), pick);
    T.paint = () => {
      arcs.forEach((a, j) => {
        a.hand.setAttribute('transform', 'rotate(' + (vals[j] * 360).toFixed(1) + ' ' + C + ' ' + C + ')');
        const tv = Array.isArray(clue) && fin(clue[j]) ? clue[j] : null;
        a.target.setAttribute('transform', 'rotate(' + (tv === null ? 0 : tv * 360).toFixed(1) + ' ' + C + ' ' + C + ')');
        show(a.target, tv !== null);
      });
      cells.forEach((c, j) => cls(c, 'on', j === fa));
      const q = Array.isArray(clue) ? PM.alignQuality(clue, vals) : 0;
      text(hint, st === 'shut' ? 'It sits ' + (q >= 0.8 ? 'true' : q >= 0.4 ? 'close' : q > 0 ? 'rough' : 'wide of it') + ' (' + Math.round(q * 100) + '%)' : '');
    };
    T.keys = (e) => {
      if (e.key === 'ArrowUp') { fa = (fa + m - 1) % m; T.paint(); return true; }
      if (e.key === 'ArrowDown') { fa = (fa + 1) % m; T.paint(); return true; }
      if (e.key === 'ArrowLeft') { turn(fa, -0.01); return true; }
      if (e.key === 'ArrowRight') { turn(fa, 0.01); return true; }
      return false;
    };
    T.answer = () => vals.slice();
  }
  const most = Number.isInteger(spec.tries) && spec.tries > 0 ? spec.tries : LOCK_TRIES;
  const paintStatus = () => {
    const left = Math.max(0, most - tries);
    text(status, st === 'open' ? 'Open' : st === 'out' ? 'It will not turn again yet (' + Math.ceil(until) + ' s)' : st === 'none' ? why || DASH : ltype === 'align' ? 'Set it as true as you can' : 'Shut \u00b7 ' + left + (left === 1 ? ' try' : ' tries') + ' before it seizes');
    attr(status, 'data-tone', st === 'open' ? '0' : st === 'out' ? '2' : tries ? '1' : '');
  };
  const submit = () => {
    if (keyBtn.disabled || st !== 'shut') return false;
    const arg = ltype === 'timing' ? null : T.answer();
    if (ltype !== 'timing' && arg === null) { text(hint, 'Press every one first.'); return false; }
    if (ctx.act(spec.w, spec.a, slotFor(spec, ctx), arg) === null) return false;     // (its last answer is still awaited)
    ctx.sound('click');
    return true;
  };
  keyBtn.addEventListener('click', submit);
  el.addEventListener('keydown', (e) => {
    if (e.target !== el && e.target && e.target.tagName === 'INPUT') return;
    if (e.key === 'Enter' && e.target === el) { submit(); if (e.preventDefault) e.preventDefault(); if (e.stopPropagation) e.stopPropagation(); return; }
    if (T.keys(e)) { if (e.preventDefault) e.preventDefault(); if (e.stopPropagation) e.stopPropagation(); }
  });
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const ok = !!(v && typeof v === 'object');
      const st2 = ok && ['shut', 'open', 'out', 'none'].includes(v.st) ? v.st : 'shut';
      if (st2 === 'open' && st !== 'open' && ok) ctx.sound('thrum');
      st = st2;
      why = ok ? str(v.why, 90) : '';
      tries = ok && Number.isInteger(v.tries) ? v.tries : 0;
      until = ok && fin(v.until) ? v.until : 0;
      const nc = ok ? v.clue : undefined;
      if (JSON.stringify(nc === undefined ? null : nc) !== JSON.stringify(clue === undefined ? null : clue)) { clue = nc; T.reset(); }
      t0 = ok && fin(v.t0) ? v.t0 : ltype === 'timing' && fin(nc) ? nc : null;
      attr(el, 'data-state', ok ? st : '');
      keyBtn.disabled = st !== 'shut' || !ok;
      cls(el, 'hv-off', st !== 'shut' || !ok);
      if (!ok) text(status, DASH); else paintStatus();
      T.paint();
    },
    tick(dt, now) {
      if (until > 0) { until = Math.max(0, until - dt); paintStatus(); }
      if (shake > 0) { shake -= dt; if (shake <= 0) cls(el, 'hv-shake', false); }
      T.tick(now);
    },
    onResult(m) {
      if (m.code === 'wrong') { tries = Math.min(most, tries + 1); shake = 0.3; cls(el, 'hv-shake', true); ctx.sound('clack'); paintStatus(); }
      else if (m.code === 'locked_out') { st = 'out'; until = fin(m.need) ? m.need : 30; shake = 0.3; cls(el, 'hv-shake', true); ctx.sound('clack'); paintStatus(); }
    },
    keys: (e) => T.keys(e),
    submit,
    answer: () => T.answer(),
  };
}

// ---------------------------------------------------------------------------------------------------------- tray
// what the device holds that can be taken: each row its item's picture, its name and count, and a Take key
function mkTray(spec, ctx) {
  if (!clsOk(spec.cls)) { logOnce('a tray of an unknown class (' + str(spec.cls, 20) + ') is not drawn'); return null; }
  const { el } = frame(spec, 'tray');
  const list = h('div', { class: 'hv-trows' });
  const empty = h('div', { class: 'hv-empty' }, 'Empty.');
  el.append(list, empty);
  const rows = new Map();
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const rs = (Array.isArray(v) ? v : []).filter((r) => r && typeof r === 'object' && (Number.isInteger(r.i) || typeof r.i === 'string')).slice(0, 12);
      const seen = new Set();
      for (const r of rs) {
        const key = String(r.i);
        seen.add(key);
        let x = rows.get(key);
        if (!x) {
          const pic = h('span', { class: 'hv-tpic' });
          const url = ctx.itemIcon ? ctx.itemIcon(r.k) : null;
          if (url) pic.style.backgroundImage = 'url(' + url + ')';
          else pic.appendChild(pict('loot', 16));
          const nm = h('span', { class: 'hv-tname' });
          const ct = h('span', { class: 'hv-tn' });
          const nt = h('span', { class: 'hv-tnote' });
          const take = h('button', { class: 'hv-key hv-small hv-c-' + spec.cls, type: 'button', 'data-a': str(spec.a, 40), 'data-i': key },
            h('span', { class: 'hv-keypic' }, pict(spec.cls, 12)), h('span', { class: 'hv-keytxt' }, 'Take'));
          take.addEventListener('click', () => { if (take.disabled) return; if (ctx.act(spec.w, spec.a, slotFor(spec, ctx), r.i) !== null) ctx.sound('click'); });
          const row = h('div', { class: 'hv-trow', 'data-row': key }, pic, h('span', { class: 'hv-tmain' }, nm, nt), ct, take);
          list.appendChild(row);
          x = { row, nm, ct, nt, take };
          rows.set(key, x);
        }
        text(x.nm, str(r.label, 40) || str(r.k, 40) || 'Something');
        text(x.ct, fin(r.n) ? '\u00d7 ' + fmt(r.n, 0) : '');
        text(x.nt, typeof r.note === 'string' ? r.note.slice(0, 80) : '');
        // CONTROLS 2.4's row is {i, k, label, n, note}: a row can be taken unless it says otherwise (WP-11 adds en, and
        // en false with its why in the note)
        x.take.disabled = r.en === false;
      }
      for (const [k, x] of rows) if (!seen.has(k)) { x.row.remove(); rows.delete(k); }
      show(empty, !rows.size);
      text(empty, v === null || v === undefined ? DASH : 'Empty.');
    },
  };
}

// ---------------------------------------------------------------------------------------------------------- find
// the census search (CONTROLS 2.11): an engraved slot for the query, a three-way switch (Name, Town, Kin of), rows with a
// tone dot, the place and "seen N ago", and each row's keys: Mark (the map's own marker at her last place) and the
// verbs the server offers for that row. Enter searches (or 300 ms after typing stops; at most four a second); Up/Down
// move through the rows; M marks.
const MODE_WORDS = { name: 'Name', town: 'Town', kin: 'Kin of' };
const VERB_WORDS = { dim: 'Dim her vial', silence: 'Silence her vial' };     // (CONTROLS 4.1.2's labels)
function mkFind(spec, ctx) {
  const { el } = frame(spec, 'find');
  const modes = (Array.isArray(spec.modes) ? spec.modes : ['name']).filter((m) => own(MODE_WORDS, m));
  if (!modes.length) modes.push('name');
  const acts = (Array.isArray(spec.acts) ? spec.acts : []).filter((a) => typeof a === 'string' && /^[a-z][a-z0-9_]*$/.test(a));
  const input = h('input', { type: 'text', class: 'hv-fq', 'data-k': 'find', maxlength: 32, placeholder: 'A name, a town...', autocomplete: 'off', spellcheck: 'false' });
  const go = h('button', { class: 'hv-key hv-small hv-c-info', type: 'button' }, h('span', { class: 'hv-keypic' }, pict('search', 12)), h('span', { class: 'hv-keytxt' }, 'Search'));
  const sw = h('div', { class: 'hv-fmodes', role: 'radiogroup' });
  let by = modes[0];
  const mbtn = modes.map((m) => {
    const b = h('button', { class: 'hv-fmode', type: 'button', 'data-mode': m, role: 'radio', 'aria-checked': 'false' }, MODE_WORDS[m]);
    b.addEventListener('click', () => { by = m; paintModes(); schedule(0); });
    sw.appendChild(b);
    return b;
  });
  const stat = h('div', { class: 'hv-fstatus', 'aria-live': 'polite' });
  const list = h('div', { class: 'hv-frows' });
  const prev = h('button', { class: 'hv-linkbtn', type: 'button' }, '\u2039 earlier');
  const next = h('button', { class: 'hv-linkbtn', type: 'button' }, 'later \u203a');
  const pg = h('span', { class: 'hv-fpage' });
  const pager = h('div', { class: 'hv-fpager' }, prev, pg, next);
  el.append(h('div', { class: 'hv-fslot' }, input, go), sw, stat, list, pager);
  show(pager, false);
  let q = '', page = 0, pages = 1, rid = null, rows = [], sel = -1, timer = null, focused = false;
  const sent = [];
  const paintModes = () => mbtn.forEach((b) => { cls(b, 'on', b.getAttribute('data-mode') === by); b.setAttribute('aria-checked', b.getAttribute('data-mode') === by ? 'true' : 'false'); });
  paintModes();
  const send = (pg2) => {
    q = input.value.trim().slice(0, 32);
    if (by !== 'kin' && q.length < 2) { text(stat, 'Type at least two letters.'); return; }
    if (!q.length) { text(stat, 'Type a name.'); return; }
    const now = ctx.now();
    while (sent.length && sent[0] <= now - 1) sent.shift();
    if (sent.length >= 4) { schedule(300); return; }
    sent.push(now);
    page = Number.isInteger(pg2) && pg2 >= 0 ? pg2 : 0;
    rid = ctx.find(q, by, page);
    text(stat, 'Asking the census...');
  };
  const schedule = (ms) => { clearTimeout(timer); timer = setTimeout(() => { timer = null; send(0); }, ms); };
  go.addEventListener('click', () => send(0));
  input.addEventListener('input', () => schedule(300));
  input.addEventListener('focus', () => { focused = true; });
  input.addEventListener('blur', () => { focused = false; });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { clearTimeout(timer); send(0); }
    else if (e.key === 'ArrowDown' && rows.length) { sel = 0; paintSel(); if (rows[0] && rows[0].el.focus) rows[0].el.focus(); }
    if (e.key !== 'Escape' && e.stopPropagation) e.stopPropagation();
  });
  prev.addEventListener('click', () => { if (page > 0) send(page - 1); });
  next.addEventListener('click', () => { if (page < pages - 1) send(page + 1); });
  const paintSel = () => rows.forEach((r, i) => cls(r.el, 'on', i === sel));
  const mark = (r) => { if (r && Array.isArray(r.pos) && fin(r.pos[0]) && fin(r.pos[1])) { ctx.mark(r); ctx.sound('click'); } };
  const self = {
    el,
    set() {},
    busy() { return focused; },
    focusQuery() { try { input.focus(); } catch (e) { /* fine */ } },
    onFound(m) {
      if (rid !== null && Number.isInteger(m.rid) && m.rid !== rid) return;      // (an older search's answer)
      while (list.firstChild) list.removeChild(list.firstChild);
      rows = [];
      page = Number.isInteger(m.page) ? m.page : 0;
      pages = Number.isInteger(m.pages) && m.pages > 0 ? m.pages : 1;
      for (const r of (Array.isArray(m.rows) ? m.rows : []).slice(0, 10)) {
        if (!r || typeof r !== 'object' || typeof r.band !== 'string') continue;
        const tone = toneOf(r.tone);
        const keys = h('span', { class: 'hv-fkeys' });
        const el2 = h('div', { class: 'hv-frow', 'data-row': r.band, tabindex: '-1', 'data-tone': tone === null ? '0' : String(tone) },
          h('span', { class: 'hv-fdot' }),
          h('span', { class: 'hv-fmain' }, h('span', { class: 'hv-fname' }, str(r.name, 60) || 'Someone'),
            h('span', { class: 'hv-fsub' }, [tone ? toneWord(tone) : '', str(r.town, 40), r.place ? str(r.place, 40) + (fin(r.deck) ? ', deck ' + r.deck : '') : fin(r.deck) ? 'deck ' + r.deck : '',
              str(r.ago, 40)].filter(Boolean).join(' \u00b7 ')),
            r.note ? h('span', { class: 'hv-fnote' }, str(r.note, 60)) : null),
          keys);
        el2.querySelector && (el2.querySelector('.hv-fdot').style.background = toneCol(tone === null ? 0 : tone));
        // (her vial's tone in a word as well as the dot's colour)
        const fdot = el2.querySelector ? el2.querySelector('.hv-fdot') : null;
        if (fdot) fdot.setAttribute('title', toneWord(tone === null ? 0 : tone));
        el2.setAttribute('aria-label', (str(r.name, 60) || 'Someone') + ', ' + toneWord(tone === null ? 0 : tone) + (r.town ? ', ' + str(r.town, 40) : '') + (r.ago ? ', ' + str(r.ago, 40) : ''));
        const rec = { el: el2, r };
        if (Array.isArray(r.pos) && fin(r.pos[0]) && fin(r.pos[1])) {
          const mk = h('button', { class: 'hv-key hv-small hv-c-info', type: 'button', 'data-mark': r.band }, h('span', { class: 'hv-keypic' }, pict('mark', 12)), h('span', { class: 'hv-keytxt' }, 'Mark'));
          mk.addEventListener('click', () => mark(r));
          keys.appendChild(mk);
        }
        for (const a of (Array.isArray(r.acts) ? r.acts : [])) {
          if (!acts.includes(a)) continue;
          const b = h('button', { class: 'hv-key hv-small hv-c-sabotage', type: 'button', 'data-a': a, 'data-band': r.band },
            h('span', { class: 'hv-keypic' }, pict('sabotage', 12)), h('span', { class: 'hv-keytxt' }, VERB_WORDS[a] || a.charAt(0).toUpperCase() + a.slice(1).replace(/_/g, ' ')));
          // (a row verb is the device's, slot null: CONTROLS 2.1 "slot int or null" and 3.3's verb_slot, which maps null to
          // place 0 where 2.11 keys the offer (verb, 0); WP-11 keys it (verb, None) - both take null)
          b.addEventListener('click', () => { if (b.disabled) return; if (ctx.act(spec.w, a, null, r.band) !== null) ctx.sound('click'); });
          keys.appendChild(b);
        }
        el2.addEventListener('keydown', (e) => {
          const i = rows.indexOf(rec);
          if (e.key === 'ArrowDown' && i < rows.length - 1) { sel = i + 1; paintSel(); if (rows[sel].el.focus) rows[sel].el.focus(); }
          else if (e.key === 'ArrowUp') { if (i > 0) { sel = i - 1; paintSel(); if (rows[sel].el.focus) rows[sel].el.focus(); } else input.focus(); }
          else if (e.key === 'm' || e.key === 'M') mark(r);
          else return;
          if (e.preventDefault) e.preventDefault();
          if (e.stopPropagation) e.stopPropagation();
        });
        el2.addEventListener('click', () => { sel = rows.indexOf(rec); paintSel(); });
        list.appendChild(el2);
        rows.push(rec);
      }
      sel = rows.length ? 0 : -1;
      paintSel();
      show(pager, pages > 1);
      text(pg, 'page ' + (page + 1) + ' of ' + pages + (fin(m.total) ? ' \u00b7 ' + m.total + ' in all' : ''));
      prev.disabled = page <= 0;
      next.disabled = page >= pages - 1;
      if (rows.length) ctx.sound('found');
      if (!rows.length) text(stat, 'Nobody answers to that.');
    },
    onResult(m) { if (m.a === 'find' && typeof m.text === 'string') text(stat, m.text.slice(0, 140)); },
    markSelected() { if (sel >= 0 && rows[sel]) mark(rows[sel].r); },
    move(d) { if (!rows.length) return; sel = Math.max(0, Math.min(rows.length - 1, sel + d)); paintSel(); },
    dispose() { clearTimeout(timer); },
  };
  return self;
}

// ---------------------------------------------------------------------------------------------------------- schematics
// flow: bone discs and vein edges; an edge's thickness and brightness follow its value (eased, never flashing), small
// soft beads travel along it as fast as it flows (at most two passing a point a second)
function layoutNodes(nodes, W, H, pad) {
  const xs = nodes.map((n) => n.x), ys = nodes.map((n) => n.y);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const sx = x1 > x0 ? (W - 2 * pad) / (x1 - x0) : 0, sy = y1 > y0 ? (H - 2 * pad) / (y1 - y0) : 0;
  const out = {};
  for (const n of nodes) out[n.id] = [x1 > x0 ? pad + (n.x - x0) * sx : W / 2, y1 > y0 ? pad + (n.y - y0) * sy : H / 2];
  return out;
}
function bez(p0, c, p1, t) { const u = 1 - t; return [u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0], u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1]]; }
function mkFlow(spec, ctx, opts = {}) {
  const isMap = !!opts.map;
  const { el } = frame(spec, isMap ? 'map' : 'flow');
  // (a map's nodes come from the plan, whose places are x and z: a node without y is placed by its z)
  const nodes = (Array.isArray(spec.nodes) ? spec.nodes : [])
    .map((n) => (n && typeof n === 'object' && !fin(n.y) && isMap && fin(n.z) ? Object.assign({}, n, { y: n.z }) : n))
    .filter((n) => n && typeof n.id === 'string' && fin(n.x) && fin(n.y)).slice(0, 48);
  const edges = (Array.isArray(spec.edges) ? spec.edges : []).filter((e) => e && typeof e.id === 'string').slice(0, 64);
  const W = 300, H = Math.max(90, Math.min(170, 40 + 30 * Math.ceil(Math.sqrt(nodes.length || 1))));
  const g = svg('svg', { class: 'hv-fsvg', viewBox: '0 0 ' + W + ' ' + H, 'aria-hidden': 'true' });
  const pos = nodes.length ? layoutNodes(nodes, W, H, 24) : {};
  const ed = {};
  const beads = [];
  for (const e of edges) {
    const a = pos[e.a], b = pos[e.b];
    if (!a || !b) continue;
    const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1;
    const c = [mx - dy / L * L * 0.12, my + dx / L * L * 0.12];
    const col = isMap ? '#5f6b58' : VEIN[e.res] || BONE;
    const base = svg('path', { d: 'M' + a[0].toFixed(1) + ' ' + a[1].toFixed(1) + ' Q' + c[0].toFixed(1) + ' ' + c[1].toFixed(1) + ' ' + b[0].toFixed(1) + ' ' + b[1].toFixed(1),
      class: 'hv-vein', stroke: col, 'stroke-width': 1.6, fill: 'none' });
    base.style.opacity = '0.35';
    g.appendChild(base);
    ed[e.id] = { path: base, a, b, c, col, f: 0 };
    if (!isMap) for (let k = 0; k < 2; k++) { const bd = svg('circle', { r: 2.1, class: 'hv-bead', fill: col }); bd.style.opacity = '0'; g.appendChild(bd); beads.push({ el: bd, e: ed[e.id], off: k / 2 }); }
  }
  const nd = {};
  for (const n of nodes) {
    const p = pos[n.id];
    const disc = svg('circle', { cx: p[0].toFixed(1), cy: p[1].toFixed(1), r: isMap ? 5 : 8, class: 'hv-bonedisc' });
    const lab = svg('text', { x: p[0].toFixed(1), y: (p[1] + (isMap ? 13 : 18)).toFixed(1), class: 'hv-flab', 'text-anchor': 'middle' });
    lab.textContent = str(n.label, 18);
    g.append(disc, lab);
    nd[n.id] = disc;
  }
  const toks = new Map();
  const tokLayer = svg('g', { class: 'hv-toks' });
  g.appendChild(tokLayer);
  el.appendChild(g);
  if (!nodes.length) { show(g, false); el.appendChild(h('div', { class: 'hv-empty' }, isMap ? 'Nothing of the hive is mapped here.' : 'Nothing flows here.')); }
  let t = 0;
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const ev = v && v.e && typeof v.e === 'object' ? v.e : {};
      for (const id in ed) {
        const f = fin(ev[id]) ? c01(ev[id]) : 0;
        ed[id].f = f;
        ed[id].path.setAttribute('stroke-width', (1.2 + 4.2 * f).toFixed(2));
        ctx.ease(ed[id].path, 0.3 + 0.7 * f);
      }
      const nv = v && v.n && typeof v.n === 'object' ? v.n : {};
      for (const id in nd) { const tn = toneOf(nv[id]); nd[id].setAttribute('stroke', tn === null ? BONE : toneCol(tn)); }
      if (isMap) {
        const seen = new Set();
        for (const tk of (v && Array.isArray(v.tok) ? v.tok : []).slice(0, 32)) {
          if (!tk || typeof tk.id !== 'string' || !ed[tk.e]) continue;
          seen.add(tk.id);
          let x = toks.get(tk.id);
          if (!x) {
            const c = svg('circle', { r: 3.6, class: 'hv-token' });
            const tt = svg('title', {});              // (its label on hover: an SVG <title> child)
            c.appendChild(tt);
            tokLayer.appendChild(c);
            x = { c, tt, e: tk.e, t: c01(tk.t), want: c01(tk.t) };
            toks.set(tk.id, x);
          }
          if (x.e !== tk.e) { x.e = tk.e; x.t = c01(tk.t); }
          x.want = c01(tk.t);
          const tn = toneOf(tk.tone);
          x.c.setAttribute('fill', tn === null ? GREEN : toneCol(tn));
          text(x.tt, str(tk.label, 40) + (tn !== null ? ' (' + toneWord(tn) + ')' : ''));
        }
        for (const [k, x] of toks) if (!seen.has(k)) { x.c.remove(); toks.delete(k); }
      }
    },
    tick(dt, now, visible) {
      if (!visible) return;
      t = now;
      // asked for less motion: no beads travel (they fade out; the vein's width and glow still say how much flows) and
      // tokens stand where they are, moved at once
      const calm = !!(ctx.calm && ctx.calm());
      for (const b of beads) {
        const f = b.e.f;
        if (!calm) {
          const p = bez(b.e.a, b.e.c, b.e.b, (((t * 0.45 * f) + b.off) % 1 + 1) % 1);
          b.el.setAttribute('cx', p[0].toFixed(1));
          b.el.setAttribute('cy', p[1].toFixed(1));
        }
        ease02(b.el, f > 0.02 && !calm ? 0.85 : 0, 0.1);
      }
      for (const x of toks.values()) {
        x.t = calm ? x.want : x.t + (x.want - x.t) * Math.min(1, dt * 3);
        const e = ed[x.e];
        const p = bez(e.a, e.c, e.b, x.t);
        x.c.setAttribute('cx', p[0].toFixed(1));
        x.c.setAttribute('cy', p[1].toFixed(1));
      }
    },
  };
}
const mkMap = (spec, ctx) => mkFlow(spec, ctx, { map: true });

// face: a stylised face diagram (the Mimic Glass): brow, eyes and mouth lit by their activity, line drawings on glass
function mkFace(spec, ctx) {
  const { el } = frame(spec, 'face');
  const regions = (Array.isArray(spec.regions) ? spec.regions : ['brow', 'eyes', 'mouth']).filter((r) => ['brow', 'eyes', 'mouth'].includes(r));
  const parts = {
    brow: 'M30 34 q10 -7 20 -2 M70 32 q10 -5 20 2',
    eyes: 'M31 46 q9 -7 18 0 q-9 7 -18 0z M71 46 q9 -7 18 0 q-9 7 -18 0z',
    mouth: 'M44 84 q16 8 32 0',
  };
  const g = svg('svg', { class: 'hv-facesvg', viewBox: '0 0 120 110', 'aria-hidden': 'true' },
    svg('path', { d: 'M60 8 C30 8 22 36 24 58 C26 84 42 102 60 102 C78 102 94 84 96 58 C98 36 90 8 60 8z', class: 'hv-faceoval' }),
    svg('path', { d: 'M60 52 v14 l-4 4', class: 'hv-faceline' }));
  const pe = {};
  for (const r of regions) { const p = svg('path', { d: parts[r], class: 'hv-faceregion' }); p.style.opacity = '0.25'; g.appendChild(p); pe[r] = p; }
  const words = h('div', { class: 'hv-facewords' });
  el.append(g, words);
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const out = [];
      for (const r of regions) {
        const a = v && fin(v[r]) ? c01(v[r]) : null;
        ctx.ease(pe[r], a === null ? 0.15 : 0.25 + 0.75 * a);
        if (a !== null) out.push(r + ' ' + Math.round(a * 100) + '%');
      }
      text(words, out.length ? out.join(' \u00b7 ') : DASH);
    },
  };
}

// bones: the bone lantern (the Mending Arbour) - the limb bones and the skull only, never an outline, never a torso
// (the server's allow-list, panel.BONE_PARTS: a part not here is not drawn); breaks bright with their knitting, wounds
// dark. Each bone [x, y, angle] in a 120 x 140 box (a whole limb drawn longer than its parts).
const BONE_AT = {
  skull: [60, 15, 0, 0], head: [60, 15, 0, 0],
  l_upper_arm: [40, 44, 72, 20], r_upper_arm: [80, 44, 108, 20], l_arm: [37, 54, 76, 36], r_arm: [83, 54, 104, 36],
  l_forearm: [35, 66, 84, 20], r_forearm: [85, 66, 96, 20], l_hand: [34, 84, 88, 10], r_hand: [86, 84, 92, 10],
  l_thigh: [50, 84, 94, 22], r_thigh: [70, 84, 86, 22], l_leg: [49, 96, 93, 40], r_leg: [71, 96, 87, 40],
  l_shin: [48, 108, 92, 22], r_shin: [72, 108, 88, 22], l_foot: [45, 128, 160, 10], r_foot: [75, 128, 20, 10],
};
function mkBones(spec, ctx) {
  const { el } = frame(spec, 'bones');
  const parts = (Array.isArray(spec.parts) ? spec.parts : []).filter((p) => typeof p === 'string' && own(BONE_AT, p)).slice(0, 18);
  const g = svg('svg', { class: 'hv-bonesvg', viewBox: '0 0 120 140', 'aria-hidden': 'true' });
  const pe = {};
  for (const p of parts) {
    const [x, y, a, L] = BONE_AT[p];
    let shape;
    if (!L) shape = svg('g', {}, svg('path', { d: 'M' + (x - 9) + ' ' + (y + 4) + ' a9 10 0 1 1 18 0 v4 h-4 v3 h-10 v-3 h-4z', class: 'hv-bone' }),
      svg('line', { x1: x - 6, y1: y + 12, x2: x - 6, y2: y + 12, class: 'hv-knit' }));
    else {
      shape = svg('g', { transform: 'translate(' + x + ' ' + y + ') rotate(' + (a - 90) + ')' },
        svg('path', { d: 'M' + (-L / 2) + ' 0 H' + (L / 2) + ' M' + (-L / 2 - 2) + ' -2.5 a2.5 2.5 0 1 0 0 5 M' + (L / 2 + 2) + ' -2.5 a2.5 2.5 0 1 1 0 5', class: 'hv-bone' }),
        svg('line', { x1: -L / 2, y1: 0, x2: -L / 2, y2: 0, class: 'hv-knit' }));
    }
    shape.setAttribute('data-part', p);
    g.appendChild(shape);
    pe[p] = { el: shape, L: L || 12, x0: L ? -L / 2 : x - 6 };
  }
  const words = h('div', { class: 'hv-facewords' });
  el.append(g, words);
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const out = [];
      for (const p of parts) {
        const r = v && v[p] && typeof v[p] === 'object' ? v[p] : {};
        const frac = r.frac === true || (fin(r.frac) && r.frac > 0);
        const knit = fin(r.knit) ? c01(r.knit) : null;
        const b = pe[p];
        cls(b.el, 'hv-frac', frac);
        cls(b.el, 'hv-wound', r.wound === true || (fin(r.wound) && r.wound > 0));
        cls(b.el, 'hv-infect', r.infect === true || (fin(r.infect) && r.infect > 0));
        const kl = b.el.querySelector ? b.el.querySelector('line.hv-knit') : null;
        if (kl) kl.setAttribute('x2', knit === null ? String(b.x0) : (b.x0 + b.L * knit).toFixed(1));
        if (knit !== null) out.push(p.replace(/_/g, ' ').replace(/^l /, 'left ').replace(/^r /, 'right ') + ' knit ' + Math.round(knit * 100) + '%');
      }
      text(words, out.length ? out.join(' \u00b7 ') : DASH);
    },
  };
}

// pins: a read-only pin grid (the Carillon's drum)
function mkPins(spec, ctx) {
  const { el } = frame(spec, 'pins');
  const R = Number.isInteger(spec.rows) && spec.rows > 0 ? Math.min(spec.rows, 8) : 3, C = Number.isInteger(spec.cols) && spec.cols > 0 ? Math.min(spec.cols, 16) : 6;
  const labels = Array.isArray(spec.labels) ? spec.labels : [];
  const box = h('div', { class: 'hv-pinsro' });
  box.style.gridTemplateColumns = 'auto repeat(' + C + ', 14px)';
  const dots = [];
  for (let r = 0; r < R; r++) {
    box.appendChild(h('span', { class: 'hv-pinlab' }, str(labels[r], 16)));
    dots.push([]);
    for (let c = 0; c < C; c++) { const d = h('span', { class: 'hv-pindot' }); box.appendChild(d); dots[r].push(d); }
  }
  el.appendChild(box);
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) cls(dots[r][c], 'on', !!(Array.isArray(v) && Array.isArray(v[r]) && v[r][c] === true));
      cls(el, 'hv-unknown', !Array.isArray(v));
    },
  };
}

// strip, series, ring: small diagrams - a row of cells, a chain of cells in series (with its voltage and current), and
// stations round a ring with a pointer at its angle
function cellsOf(v) { return Array.isArray(v) ? v : v && Array.isArray(v.cells) ? v.cells : []; }
function paintCell(c, x) {
  if (fin(x)) { c.style.setProperty ? c.style.setProperty('--f', String(c01(x))) : (c.style['--f'] = String(c01(x))); text(c.lastChild, Math.round(c01(x) * 100) + '%'); cls(c, 'hv-cempty', false); }
  else if (x && typeof x === 'object' && fin(x.v)) { paintCell(c, x.v); c.style.borderColor = toneOf(x.t) === null ? '' : toneCol(x.t); }
  else if (typeof x === 'string') { text(c.lastChild, x.slice(0, 8)); cls(c, 'hv-cempty', false); }
  else { text(c.lastChild, ''); cls(c, 'hv-cempty', true); }
}
function mkCells(spec, ctx, kind) {
  const { el } = frame(spec, kind);
  const n = Number.isInteger(spec.n) && spec.n > 0 ? Math.min(spec.n, 32) : 1;
  const labels = Array.isArray(spec.labels) ? spec.labels : [];
  const box = h('div', { class: 'hv-cells hv-cells-' + kind });
  const cells = [];
  let needle = null, vi = null;
  if (kind === 'ring') {
    const R = 50, C = 62;
    const g = svg('svg', { class: 'hv-ringsvg', viewBox: '0 0 124 124', 'aria-hidden': 'true' }, svg('circle', { cx: C, cy: C, r: R, class: 'hv-lringline' }));
    for (let i = 0; i < n; i++) {
      const a = -Math.PI / 2 + i * 2 * Math.PI / n;
      const c = svg('circle', { cx: (C + Math.cos(a) * R).toFixed(1), cy: (C + Math.sin(a) * R).toFixed(1), r: 7, class: 'hv-station' });
      g.appendChild(c);
      cells.push(c);
    }
    needle = svg('line', { x1: C, y1: C, x2: C, y2: C - R + 12, class: 'hv-needle' });
    g.append(needle, svg('circle', { cx: C, cy: C, r: 4, class: 'hv-hub' }));
    box.appendChild(g);
  } else {
    for (let i = 0; i < n; i++) {
      const c = h('span', { class: 'hv-cell', title: str(labels[i], 30) }, h('span', { class: 'hv-cellfill' }), h('span', { class: 'hv-celltxt' }));
      box.appendChild(c);
      if (kind === 'series' && i < n - 1) box.appendChild(h('span', { class: 'hv-link' }));
      cells.push(c);
    }
    if (kind === 'series') vi = h('div', { class: 'hv-vi' });
  }
  el.appendChild(box);
  if (vi) el.appendChild(vi);
  return {
    el,
    set(raw) {
      const { v, hidden } = unwrap(raw);
      show(el, !hidden);
      const cv = cellsOf(v);
      if (kind === 'ring') {
        cells.forEach((c, i) => { const x = cv[i]; c.setAttribute('class', 'hv-station' + (fin(x) && x > 0 ? ' on' : x === null || x === undefined ? ' empty' : '')); });
        const a = v && fin(v.angle) ? v.angle : null;
        needle.style.display = a === null ? 'none' : '';
        if (a !== null) needle.setAttribute('transform', 'rotate(' + (a * 180 / Math.PI).toFixed(1) + ' 62 62)');
      } else cells.forEach((c, i) => paintCell(c, cv[i]));
      if (vi) text(vi, v && (fin(v.V) || fin(v.I)) ? (fin(v.V) ? fmt(v.V, 1) + ' V' : DASH) + ' \u00b7 ' + (fin(v.I) ? fmt(v.I, 2) + ' A' : DASH) : DASH);
    },
  };
}
const mkStrip = (s, c) => mkCells(s, c, 'strip');
const mkSeries = (s, c) => mkCells(s, c, 'series');
const mkRing = (s, c) => mkCells(s, c, 'ring');

// ---------------------------------------------------------------------------------------------------------- the registry
export const MAKERS = Object.freeze(Object.assign({}, READONLY, {
  button: mkButton, chips: mkChips, toggle: mkToggle, phrases: mkPhrases, dial: mkDial, seq: mkSeq, lock: mkLock, tray: mkTray, find: mkFind,
  flow: mkFlow, map: mkMap, face: mkFace, bones: mkBones, pins: mkPins, strip: mkStrip, series: mkSeries, ring: mkRing,
}));
export const TYPES = Object.freeze(Object.keys(MAKERS));
const ID_RE = /^[a-z][a-z0-9_.]*$/;
// a widget that cannot be drawn: a muted dash under its label (never a throw)
function mkBad(spec, why) {
  const w = spec && typeof spec.w === 'string' ? spec.w.slice(0, 24) : '';
  const el = h('div', { class: 'hv-w hv-bad', 'data-w': w }, h('div', { class: 'hv-lab' }, h('span', { class: 'hv-ltxt' }, spec && typeof spec.label === 'string' ? spec.label.slice(0, 40) : '')),
    h('div', { class: 'hv-notetxt' }, DASH));
  el.setAttribute('title', why || '');
  return { el, bad: true, set() {}, busy: () => false, tick() {}, dispose() {} };
}
// make(spec, ctx): the widget, a dash for a malformed or unknown one, or null for a control of a class not drawn
export function makeWidget(spec, ctx, opts) {
  if (!spec || typeof spec !== 'object' || typeof spec.type !== 'string' || typeof spec.w !== 'string' || !ID_RE.test(spec.w) || spec.w.length > 24) {
    logOnce('a malformed widget is drawn as a dash');
    return mkBad(spec, 'malformed');
  }
  const f = own(MAKERS, spec.type) ? MAKERS[spec.type] : null;
  if (!f) { logOnce('a widget of an unknown type (' + spec.type.slice(0, 20) + ') is drawn as a dash'); return mkBad(spec, 'unknown type'); }
  try {
    const w = f(spec, ctx, opts);
    if (w === null) return null;
    if (!w || !w.el) return mkBad(spec, 'not drawn');
    w.type = spec.type;
    w.spec = spec;
    if (!w.busy) w.busy = () => false;
    if (!w.tick) w.tick = () => {};
    if (!w.dispose) w.dispose = () => {};
    return w;
  } catch (e) {
    logOnce('a ' + spec.type + ' widget could not be built', e);
    return mkBad(spec, 'failed');
  }
}

// ---------------------------------------------------------------------------------------------------------- the look
// The panel v2's stylesheet, added to the page once (#hdev-panel.hv2; CONTROLS 5.1-5.3): black chitin with a green-black
// depth, a column of ribs down each edge, vertebral knuckles at the corners, the title band a spine; bone text, glyphs in
// the hive's green; every animation a movement or a slow swell. The light rule holds in the stylesheet too: every element
// whose state rules change its opacity or filter carries a transition on it (0.2 s: under 0.15 a frame), and a state
// that changes a background's brightness eases it (a background-color, or an overlay's opacity). Under
// prefers-reduced-motion no movement is left (no animation, no moving transition; the widgets read ctx.calm() for what
// they draw themselves), while the brightness transitions stay.
export const STYLE_ID = 'hdev-panel-style-v2';
const VERTEBRA = 'data:image/svg+xml,' + encodeURIComponent("<svg xmlns='http://www.w3.org/2000/svg' width='38' height='24' viewBox='0 0 38 24'>"
  + "<g fill='none' stroke='#d9cfb6' stroke-opacity='.17' stroke-width='1.2' stroke-linecap='round'>"
  + "<path d='M13 8.5c0-2.2 2.7-3.4 6-3.4s6 1.2 6 3.4v7c0 2.2-2.7 3.4-6 3.4s-6-1.2-6-3.4z'/>"
  + "<path d='M13 10.5 4.5 7.5M25 10.5l8.5-3M13 14l-7 4M25 14l7 4M19 5.1V1.5M19 18.9v3.6'/></g></svg>");
export function ensureStyle() {
  if (typeof document === 'undefined' || !document.getElementById || document.getElementById(STYLE_ID)) return;
  const st = document.createElement('style');
  st.id = STYLE_ID;
  st.textContent = CSS.replace('%VERTEBRA%', VERTEBRA);
  if (document.head) document.head.appendChild(st);
}
const CSS = `
#hdev-panel.hv2 { --hv-bone: #d9cfb6; --hv-bone2: #efe6cf; --hv-dim: #8f8670; --hv-green: #5dff8a; --hv-dgreen: #2b7a46; --hv-amber: #ffb347;
  --hv-red: #ff5a48; --hv-lav: #b388ff; --hv-ink: #030605; --hv-ok: #79e07a; --hv-warn: #ffd166; --hv-bad: #ffa94d; --hv-crit: #ff5a48;
  position: fixed; left: auto; right: 16px; top: 72px; transform: none; width: 420px; min-width: 360px; max-width: 720px; max-height: calc(100vh - 96px);
  display: flex; flex-direction: column; color: var(--hv-bone); border: 2px solid transparent; border-radius: 18px 18px 24px 24px;
  background:
    linear-gradient(90deg, rgba(0,0,0,.65), rgba(0,0,0,0) 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.65)) left 2px top 40px / 9px calc(100% - 80px) no-repeat padding-box,
    repeating-linear-gradient(180deg, #2a3a31 0 1px, #1a2620 1px 4px, #0b100d 4px 9px) left 2px top 40px / 9px calc(100% - 80px) no-repeat padding-box,
    linear-gradient(90deg, rgba(0,0,0,.65), rgba(0,0,0,0) 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.65)) right 2px top 40px / 9px calc(100% - 80px) no-repeat padding-box,
    repeating-linear-gradient(180deg, #2a3a31 0 1px, #1a2620 1px 4px, #0b100d 4px 9px) right 2px top 40px / 9px calc(100% - 80px) no-repeat padding-box,
    radial-gradient(ellipse 90% 40% at 30% 0%, rgba(60,140,90,.16), transparent 70%) padding-box,
    radial-gradient(ellipse 70% 35% at 85% 100%, rgba(93,255,138,.07), transparent 70%) padding-box,
    linear-gradient(180deg, #0e1511, #070a08 45%, #050806) padding-box,
    linear-gradient(180deg, #8a8068 0%, #3b3a2e 18%, #1a1e18 55%, #2c2b22 85%, #6d6450 100%) border-box;
  box-shadow: 0 0 0 1px #000, 0 18px 54px rgba(0,0,0,.82), 0 0 34px rgba(40,110,70,.10), inset 0 1px 0 rgba(217,207,182,.14), inset 0 0 44px rgba(0,0,0,.55);
  animation: adm-right .45s cubic-bezier(.25, 1.35, .5, 1); }
#hdev-panel.hv2::after { border-radius: 16px 16px 22px 22px; background: radial-gradient(ellipse at 50% 0%, rgba(93,255,138,.05), transparent 55%); }
#hdev-panel.hv2 .rivet { width: 13px; height: 11px; border-radius: 48% 48% 40% 40%; z-index: 3;
  background: radial-gradient(ellipse at 40% 30%, #fffaf0 0%, #e8dfc8 26%, #b9ad8e 56%, #6a6150 84%, #2b271f 100%);
  box-shadow: 0 0 0 1px #000, 0 2px 3px rgba(0,0,0,.7), 0 0 6px rgba(217,207,182,.12); }
#hdev-panel.hv2 .rivet::after { left: 3px; right: 3px; top: 6px; height: 1px; transform: none; background: rgba(60,50,35,.75); }
#hdev-panel.hv2 .rivet::before { content: ""; position: absolute; left: 5px; top: -3px; width: 3px; height: 4px; border-radius: 2px 2px 0 0; background: #b9ad8e; box-shadow: 0 0 0 1px #000; }
#hdev-panel.hv2 .rivet.tl { left: 5px; top: 5px; } #hdev-panel.hv2 .rivet.tr { right: 5px; top: 5px; }
#hdev-panel.hv2 .rivet.bl { left: 5px; bottom: 6px; } #hdev-panel.hv2 .rivet.br { right: 5px; bottom: 6px; }
#hdev-panel.hv2 .ptitle { font: 600 14px var(--head); color: var(--hv-bone2); letter-spacing: 3px; padding: 8px 12px 7px 26px; gap: 8px; border-radius: 16px 16px 0 0;
  background: url("%VERTEBRA%") repeat-x 0 50% / 38px 24px, linear-gradient(180deg, rgba(217,207,182,.11), rgba(217,207,182,.02) 90%);
  text-shadow: 0 1px 0 #000, 0 0 12px rgba(93,255,138,.22); flex: none; }
#hdev-panel.hv2 .ptitle::after { left: 14px; right: 14px; height: 1.5px; background: linear-gradient(90deg, transparent, rgba(217,207,182,.45) 12%, rgba(93,255,138,.6) 50%, rgba(217,207,182,.45) 88%, transparent); }
#hdev-panel.hv2 .ptitle .ti { display: none; }
#hdev-panel.hv2 .ptitle .x { width: 24px; height: 24px; background: radial-gradient(circle at 40% 32%, #f6efdc, #c8bc9c 45%, #6d6450 85%) padding-box, linear-gradient(#000, #000) border-box; border-width: 1px; }
#hdev-panel.hv2 .ptitle .x .ri { filter: grayscale(1) brightness(.25); width: 13px; height: 13px; }
#hdev-panel.hv2 .ptitle .x:hover { transform: rotate(90deg); filter: none; background: radial-gradient(circle at 40% 32%, #ffd8c8, #d08070 45%, #6a2a1c 85%) padding-box, linear-gradient(#000, #000) border-box; }
#hdev-panel.hv2 .hv-titleg { color: var(--hv-green); opacity: .8; filter: drop-shadow(0 0 3px rgba(93,255,138,.4)); }
#hdev-panel.hv2 .pbody { padding: 0; display: flex; flex-direction: column; flex: 1; min-height: 0; overflow: hidden; }
#hdev-panel.hv2 button { font-family: var(--font); }
#hdev-panel.hv2 :focus-visible { outline: 2px solid rgba(93,255,138,.65); outline-offset: 1px; }
.hv-grip { position: absolute; left: -5px; top: 30%; bottom: 30%; width: 10px; cursor: ew-resize; z-index: 4; border-radius: 5px; }
.hv-grip::after { content: ""; position: absolute; left: 3px; top: 50%; height: 34px; margin-top: -17px; width: 4px; border-radius: 2px;
  background: repeating-linear-gradient(180deg, rgba(217,207,182,.55) 0 2px, transparent 2px 5px); opacity: .6; }
/* ---- the header */
.hv-head { flex: none; padding: 7px 16px 7px 18px; border-bottom: 1px solid rgba(217,207,182,.10); background: linear-gradient(180deg, rgba(0,0,0,.18), rgba(0,0,0,0)); }
.hv-alien { display: flex; align-items: center; gap: 7px; min-height: 14px; color: var(--hv-dim); font: italic 11px var(--head); letter-spacing: .6px; }
.hv-alien .hv-glyphs { color: var(--hv-green); opacity: .78; }
.hv-alien b { font: 600 11px var(--head); font-style: normal; color: var(--hv-bone); letter-spacing: 1.2px; }
.hv-hivename { margin-left: auto; font: 10px var(--font); text-transform: uppercase; letter-spacing: 1.4px; color: #6c6555; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 40%; }
.hv-lamps { display: flex; gap: 14px; margin: 5px 0 0; flex-wrap: wrap; }
.hv-headrow { display: grid; grid-template-columns: auto 1fr; gap: 12px; align-items: center; margin-top: 3px; }
.hv-headside { min-width: 0; display: flex; flex-direction: column; }
.hv-headside > .hv-lamps { padding-top: 5px; border-top: 1px solid rgba(217,207,182,.08); }
.hv-who:empty + .hv-lamps { border-top: 0; padding-top: 0; }
.hv-headgauges { display: flex; gap: 2px; }
.hv-headgauges:empty { display: none; }
.hv-who { min-width: 0; }
.hv-whoname { font: 600 15.5px var(--head); color: var(--hv-bone2); letter-spacing: .4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-shadow: 0 1px 0 #000; }
.hv-whofor { font: 10.5px var(--mono); color: var(--hv-dim); }
.hv-whodoing { font: italic 12px var(--head); color: #cfc6ad; line-height: 1.25; margin-top: 1px; }
.hv-whoempty { font: italic 12.5px var(--head); color: var(--hv-dim); }
.hv-who .hv-failing { margin: 4px 0 0; }
.hv-desc { font: 11.5px/1.36 var(--head); color: #a39a82; margin-top: 3px; cursor: pointer; display: -webkit-box; -webkit-line-clamp: 1; -webkit-box-orient: vertical; overflow: hidden; }
.hv-desc.open { -webkit-line-clamp: unset; display: block; }
/* ---- the tabs: vertebrae */
.hv-tabs { flex: none; display: flex; gap: 3px; padding: 7px 14px 0 16px; }
.hv-tab { flex: 1; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 1px; padding: 5px 2px 6px; cursor: pointer; position: relative;
  font: 700 9px var(--font); letter-spacing: 1.2px; text-transform: uppercase; color: var(--hv-dim);
  border: 1px solid rgba(217,207,182,.14); border-bottom: none; border-radius: 11px 11px 3px 3px;
  background: linear-gradient(180deg, rgba(217,207,182,.08), rgba(0,0,0,.25)); transition: color .2s, background .2s; }
.hv-tab::before, .hv-tab::after { content: ""; position: absolute; top: 9px; width: 4px; height: 7px; border: 1px solid rgba(217,207,182,.18); border-radius: 3px; background: #0b100d; }
.hv-tab::before { left: -3px; } .hv-tab::after { right: -3px; }
.hv-tab:hover { color: var(--hv-bone); }
.hv-tab.on { color: #f6efdc; background: linear-gradient(180deg, rgba(217,207,182,.22), rgba(93,255,138,.07)); border-color: rgba(217,207,182,.38);
  box-shadow: inset 0 -2px 0 var(--hv-green), 0 -2px 14px rgba(93,255,138,.12); }
.hv-tab .hv-pict { opacity: .85; }
.hv-tab.on .hv-pict { color: var(--hv-green); }
.hv-tab .hv-tabn { font: 700 8px var(--mono); color: #6c6555; position: absolute; top: 2px; right: 6px; }
.hv-tabbar-rule { flex: none; height: 2px; margin: 0 14px 0 16px; background: linear-gradient(90deg, rgba(217,207,182,.05), rgba(217,207,182,.3), rgba(217,207,182,.05)); }
.hv-scroll { flex: 1; min-height: 0; overflow-y: auto; padding: 10px 18px 14px 20px; scrollbar-color: #8f8670 rgba(0,0,0,.35);
  -webkit-mask-image: linear-gradient(180deg, transparent 0, #000 8px, #000 calc(100% - 16px), transparent); mask-image: linear-gradient(180deg, transparent 0, #000 8px, #000 calc(100% - 16px), transparent);
  background: radial-gradient(circle at 20% 30%, rgba(93,255,138,.025) 0 1.5px, transparent 2px) 0 0 / 23px 19px, radial-gradient(circle at 70% 60%, rgba(217,207,182,.02) 0 1px, transparent 1.5px) 0 0 / 17px 29px; }
.hv-scroll::-webkit-scrollbar { width: 9px; }
.hv-scroll::-webkit-scrollbar-thumb { border-radius: 5px; background: linear-gradient(90deg, #d9cfb6, #8f8670); border: 2px solid transparent; background-clip: padding-box; }
.hv-pane[hidden] { display: none; }
.hv-pane, .hv-seckids { display: flex; flex-wrap: wrap; gap: 0 12px; align-content: flex-start; align-items: flex-start; }
.hv-pane > .hv-w, .hv-seckids > .hv-w, .hv-pane > .hv-cosgroup, .hv-pane > .hv-paneempty { flex: 1 1 100%; }
.hv-pane > .hv-gauge, .hv-seckids > .hv-gauge { flex: 1 1 40%; }
.hv-pane > .hv-button, .hv-seckids > .hv-button { flex: 0 1 auto; max-width: 100%; }
.hv-pane > .hv-button .hv-why, .hv-seckids > .hv-button .hv-why { max-width: 260px; }
.hv-pane.hv-wide { display: block; column-count: 2; column-gap: 18px; }
.hv-pane.hv-wide > .hv-w { break-inside: avoid; }
.hv-pane.hv-wide > .hv-gauge { display: inline-flex; width: calc(50% - 6px); vertical-align: top; }
.hv-pane.hv-wide > .hv-button { display: inline-block; margin-right: 8px; }
.hv-paneempty { font: italic 12px var(--head); color: var(--hv-dim); padding: 10px 0; }
.hv-result { flex: none; min-height: 18px; padding: 4px 18px 3px 20px; font: italic 12px var(--head); color: var(--hv-bone); border-top: 1px solid rgba(217,207,182,.08); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hv-result.ok { color: #a8f0b0; } .hv-result.no { color: #ffcf8a; }
.hv-foot { flex: none; display: flex; gap: 8px; align-items: center; padding: 6px 16px 11px 18px; }
.hv-foot .grow { flex: 1; }
.hv-footbtn { display: inline-flex; align-items: center; gap: 5px; padding: 4px 11px; border-radius: 9px; cursor: pointer; font: 700 10px var(--font); letter-spacing: 1px; text-transform: uppercase;
  color: var(--hv-bone); background: rgba(217,207,182,.06); border: 1px solid rgba(217,207,182,.22); }
.hv-footbtn:hover { background: rgba(217,207,182,.12); }
.hv-footbtn.on { color: var(--hv-green); border-color: rgba(93,255,138,.45); }
/* ---- widgets */
.hv-w { margin: 0 0 11px; min-width: 0; }
.hv-lab { display: flex; align-items: center; gap: 6px; font: 600 10.5px var(--head); letter-spacing: 1.5px; text-transform: uppercase; color: var(--hv-dim); margin-bottom: 4px; }
.hv-lab:empty { display: none; }
.hv-glyphs { color: var(--hv-green); flex: none; }
.hv-lg { opacity: .7; }
.hv-empty { font: italic 11.5px var(--head); color: var(--hv-dim); }
.hv-why { font: italic 11px var(--head); color: #9d947c; margin-top: 3px; }
.hv-linkbtn { background: none; border: 0; color: #9fd8ae; font: 600 10.5px var(--font); letter-spacing: .5px; cursor: pointer; padding: 2px 4px; text-decoration: underline dotted; }
.hv-linkbtn:disabled { color: #555; cursor: default; }
.hv-notetxt { font: italic 12px var(--head); color: #d4cbb2; }
.hv-section { border: 1px solid rgba(217,207,182,.10); border-radius: 12px 12px 14px 14px; padding: 5px 10px 1px; margin-bottom: 12px;
  background: linear-gradient(180deg, rgba(14,21,17,.75), rgba(5,8,6,.45)); box-shadow: inset 0 1px 0 rgba(217,207,182,.05); }
.hv-sechead { display: block; width: 100%; text-align: left; background: none; border: 0; padding: 2px 0 4px; cursor: pointer; color: var(--hv-bone);
  border-bottom: 1px solid transparent; border-image: linear-gradient(90deg, rgba(93,255,138,.55), rgba(93,255,138,0) 70%) 1; margin-bottom: 7px; }
.hv-secg { display: block; opacity: .7; margin-bottom: 2px; }
.hv-secrow { display: flex; align-items: center; gap: 6px; font: 600 11px var(--head); letter-spacing: 1.8px; text-transform: uppercase; }
.hv-chev { margin-left: auto; color: var(--hv-dim); transition: transform .2s; display: inline-flex; }
.hv-folded .hv-chev { transform: rotate(-90deg); }
.hv-kv { display: grid; grid-template-columns: auto 1fr; gap: 3px 12px; }
.hv-kvk { font: 600 9.5px var(--font); text-transform: uppercase; letter-spacing: 1.1px; color: var(--hv-dim); align-self: center; }
.hv-kvv { font: 12px var(--mono); color: var(--hv-bone2); text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hv-lrow { display: grid; gap: 6px; font: 11.5px var(--mono); color: #e2d9c0; padding: 3px 6px; border-bottom: 1px solid rgba(217,207,182,.06); }
.hv-lrow span { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hv-lhead { font: 700 9px var(--font); text-transform: uppercase; letter-spacing: 1.1px; color: var(--hv-dim); border-bottom-color: rgba(217,207,182,.14); }
.hv-more { font: italic 10.5px var(--head); color: var(--hv-dim); padding: 2px 6px; }
.hv-lamp { display: inline-flex; align-items: center; gap: 8px; margin: 0; }
.hv-lampdot { width: 10px; height: 10px; border-radius: 50%; flex: none; box-shadow: 0 0 0 1px #000, 0 0 9px 1px rgba(93,255,138,.25), inset 0 -2px 3px rgba(0,0,0,.4); background: #333; transition: background-color .2s; }
.hv-lampcol { display: flex; flex-direction: column; line-height: 1.05; }
.hv-lamplab { font: 600 8.5px var(--font); text-transform: uppercase; letter-spacing: 1.2px; color: #6c6555; }
.hv-lampword { font: 700 10.5px var(--font); text-transform: uppercase; letter-spacing: 1.2px; }
.hv-mrow { display: grid; grid-template-columns: 1fr auto; gap: 9px; align-items: center; }
.hv-tendon { position: relative; height: 10px; border-radius: 6px; background: linear-gradient(180deg, #040705, #0f1712); box-shadow: inset 0 1px 3px #000, 0 0 0 1px rgba(217,207,182,.13); }
.hv-fill { position: absolute; left: 0; top: 1px; bottom: 1px; border-radius: 5px; transition: width .35s ease-out; opacity: .92;
  background: repeating-linear-gradient(118deg, rgba(0,0,0,.28) 0 1px, transparent 1px 4px), linear-gradient(180deg, rgba(255,255,255,.25), rgba(0,0,0,.25)), var(--tc, #5dff8a);
  box-shadow: 0 0 7px -1px var(--tc, #5dff8a); }
.hv-notch { position: absolute; top: -2px; bottom: -2px; width: 2px; margin-left: -1px; border-radius: 1px; box-shadow: 0 0 0 1px rgba(0,0,0,.6); }
.hv-mout { white-space: nowrap; }
.hv-mval { font: 11.5px var(--mono); color: var(--hv-bone2); }
.hv-mword { font: 700 9px var(--font); letter-spacing: 1px; text-transform: uppercase; margin-left: 6px; }
.hv-barbox { display: flex; gap: 8px; align-items: flex-end; }
.hv-bar { display: flex; flex-direction: column; align-items: center; gap: 2px; width: 34px; }
.hv-barcol { position: relative; width: 12px; height: 46px; border-radius: 6px; background: linear-gradient(90deg, #040705, #101812); box-shadow: inset 0 1px 3px #000, 0 0 0 1px rgba(217,207,182,.12); overflow: hidden; }
.hv-barfill { position: absolute; left: 1px; right: 1px; bottom: 1px; border-radius: 5px; background: repeating-linear-gradient(30deg, rgba(0,0,0,.25) 0 1px, transparent 1px 4px), linear-gradient(90deg, #5dff8a, #2b7a46); transition: height .35s; }
.hv-barl { font: 600 9px var(--font); text-transform: uppercase; letter-spacing: .8px; color: var(--hv-dim); }
.hv-barv { font: 10px var(--mono); color: var(--hv-bone2); }
.hv-gauge { display: flex; flex-direction: column; align-items: center; }
.hv-gauge .hv-lab { align-self: stretch; }
.hv-gsvg { width: 132px; height: 88px; overflow: visible; background: radial-gradient(ellipse 52% 60% at 50% 60%, rgba(93,255,138,.10), rgba(20,44,30,.32) 52%, rgba(0,0,0,0) 72%); border-radius: 50%; }
.hv-headgauge { margin: 0; }
.hv-headgauge .hv-lab { justify-content: center; margin-bottom: 0; font-size: 9px; }
.hv-headgauge .hv-gsvg { width: 118px; height: 78px; }
.hv-gface { fill: none; stroke: rgba(217,207,182,.10); }
.hv-rib { stroke-width: 3.6; stroke-linecap: round; }
.hv-knuckle { fill: #e8dfc8; stroke-width: 1.4; }
.hv-liveknuckle { fill: #0b100d; stroke-width: 1.8; }
.hv-needle line { stroke: #f6efdc; stroke-linecap: round; }
.hv-needle2 line { stroke: #a99f84; stroke-linecap: round; }
.hv-ghost line { stroke: #9fe8b0; stroke-dasharray: 3 2; stroke-linecap: round; filter: drop-shadow(0 0 2px rgba(93,255,138,.8)); }
.hv-gghost { font: 600 8px var(--mono); fill: #9fe8b0; }
.hv-hub { fill: #d9cfb6; stroke: #000; stroke-width: 1; }
.hv-gval { font: 600 11px var(--mono); fill: #f3ecd9; }
.hv-gword { font: 700 7.5px var(--font); letter-spacing: 1px; text-transform: uppercase; }
.hv-glegend { font: 10px var(--font); color: var(--hv-dim); text-align: center; margin-top: -2px; }
.hv-gside { display: none; }
.hv-gauge.hv-solo { display: grid; grid-template-columns: auto 1fr; column-gap: 14px; align-items: center; }
.hv-gauge.hv-solo > .hv-lab { grid-column: 1 / 3; }
.hv-gauge.hv-solo > .hv-glegend { display: none; }
.hv-gauge.hv-solo .hv-gval, .hv-gauge.hv-solo .hv-gword { display: none; }
.hv-gauge.hv-solo > .hv-gside { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.hv-gbig { font: 600 20px var(--mono); color: var(--hv-bone2); letter-spacing: .5px; text-shadow: 0 0 10px rgba(93,255,138,.15); }
.hv-gbword { font: 700 10px var(--font); letter-spacing: 1.4px; text-transform: uppercase; color: var(--hv-dim); }
.hv-gmarks { font: italic 10.5px var(--head); color: #8a8270; margin-top: 3px; }
/* vitals: the monitor */
.hv-monrow { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.hv-monitor { flex: 1; height: 30px; border-radius: 7px; border: 1px solid rgba(93,255,138,.14);
  background: repeating-linear-gradient(90deg, rgba(93,255,138,.06) 0 1px, transparent 1px 16px), repeating-linear-gradient(180deg, rgba(93,255,138,.05) 0 1px, transparent 1px 8px), linear-gradient(180deg, #030a06, #071209); }
.hv-trace { fill: none; stroke: #5dff8a; stroke-width: 1.5; stroke-linejoin: round; filter: drop-shadow(0 0 2px rgba(93,255,138,.55)); transition: stroke .2s, filter .2s; }
.hv-isfailing .hv-trace { stroke: #ffb347; filter: drop-shadow(0 0 2px rgba(255,179,71,.55)); }
.hv-sweep { stroke: rgba(93,255,138,.35); stroke-width: 1; }
.hv-bpm { font: 600 12px var(--mono); color: var(--hv-green); min-width: 60px; text-align: right; }
.hv-vgrid { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 8px; }
.hv-vcell { position: relative; display: grid; grid-template-columns: 16px 1fr auto; column-gap: 6px; padding: 4px 7px 4px 6px; border-radius: 8px; background: linear-gradient(90deg, rgba(0,0,0,.3), rgba(0,0,0,.1)); border-left: 2px solid rgba(217,207,182,.18); transition: border-color .2s; }
.hv-vcell::before { content: ""; position: absolute; inset: 0; border-radius: 8px; pointer-events: none; background: linear-gradient(90deg, rgba(255,90,72,.16), rgba(0,0,0,0)); opacity: 0; transition: opacity .25s linear; }
.hv-vcell[data-tone="0"] { border-left-color: var(--hv-ok); } .hv-vcell[data-tone="1"] { border-left-color: var(--hv-warn); }
.hv-vcell[data-tone="2"] { border-left-color: var(--hv-bad); } .hv-vcell[data-tone="3"] { border-left-color: var(--hv-crit); } .hv-vcell[data-tone="3"]::before { opacity: 1; }
.hv-vpic { grid-row: 1 / 3; color: #a39a82; align-self: center; display: flex; }
.hv-vlab { font: 600 8.5px var(--font); text-transform: uppercase; letter-spacing: 1.1px; color: var(--hv-dim); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hv-vval { grid-column: 2; font: 600 13px var(--mono); color: var(--hv-bone2); white-space: nowrap; }
.hv-vword { grid-column: 3; grid-row: 1 / 3; align-self: center; font: 700 8.5px var(--font); text-transform: uppercase; letter-spacing: .8px; text-align: right; max-width: 76px; }
.hv-failing { background: linear-gradient(90deg, rgba(255,179,71,.24), rgba(255,179,71,.04)); border: 1px solid rgba(255,179,71,.55); color: #ffd39a; font: 600 11px var(--head);
  letter-spacing: .8px; padding: 3px 9px; border-radius: 7px; margin-bottom: 6px; }
/* sparks, waves, curves */
.hv-srow { display: flex; align-items: center; gap: 8px; }
.hv-sglass, .hv-wglass, .hv-cglass { flex: 1; height: 40px; border-radius: 7px; border: 1px solid rgba(217,207,182,.1);
  background: repeating-linear-gradient(180deg, rgba(93,255,138,.045) 0 1px, transparent 1px 6px), linear-gradient(180deg, #040a06, #08120b); }
.hv-cglass { height: auto; width: 100%; }
.hv-sline, .hv-wline, .hv-cline { fill: none; stroke: #5dff8a; stroke-width: 1.4; stroke-linejoin: round; }
.hv-sdot { fill: #d9ffe4; }
.hv-smark { stroke-dasharray: 3 3; stroke-width: .8; opacity: .7; }
.hv-slast { font: 600 11px var(--mono); color: var(--hv-bone2); min-width: 52px; text-align: right; }
.hv-axis { stroke: rgba(217,207,182,.3); stroke-width: .8; }
.hv-cnow { stroke: #d9cfb6; stroke-width: 1; stroke-dasharray: 2 2; }
.hv-cpeak, .hv-cunit { font: 5px var(--mono); fill: #a39a82; }
/* the log */
.hv-logrow { display: grid; grid-template-columns: 38px 1fr; gap: 6px; padding: 3px 6px 4px 8px; border-left: 2px solid var(--tc, #8f8670); margin-bottom: 3px; border-radius: 0 7px 7px 0;
  background: linear-gradient(90deg, rgba(0,0,0,.32), rgba(0,0,0,0)); }
.hv-logt { font: 10px var(--mono); color: var(--hv-dim); padding-top: 1px; }
.hv-logg { display: block; opacity: .75; margin-bottom: 1px; }
.hv-logtxt { font: 11.5px/1.3 var(--head); color: #e2d9c0; }
/* keys of bone */
.hv-keyrow { display: flex; align-items: center; gap: 8px; }
.hv-key { position: relative; display: inline-flex; align-items: center; gap: 6px; padding: 6px 13px 6px 10px; border-radius: 10px 10px 12px 12px; cursor: pointer;
  font: 700 11px var(--font); letter-spacing: .5px; text-transform: uppercase; color: #1b1711; border: 1px solid #000;
  background: linear-gradient(180deg, #f6efdc 0%, #ddd3ba 38%, #b8ac8e 80%, #8d8268 100%);
  box-shadow: inset 0 1px 0 rgba(255,255,255,.75), inset 0 -2px 3px rgba(60,50,35,.5), inset 3px 0 0 var(--cc, #8f8670), 0 1px 0 rgba(0,0,0,.6), 0 3px 9px rgba(0,0,0,.5);
  transition: filter .2s, transform .08s, box-shadow .2s; text-shadow: 0 1px 0 rgba(255,255,255,.35); }
.hv-key:hover { filter: brightness(1.05) saturate(1.05); }
.hv-key:active { transform: translateY(1px); }
.hv-key:disabled { filter: grayscale(.75) brightness(.58); cursor: default; transform: none; }
.hv-key.armed { box-shadow: inset 0 1px 0 rgba(255,255,255,.75), inset 0 -2px 3px rgba(60,50,35,.5), inset 3px 0 0 var(--cc), 0 0 0 2px var(--cc), 0 0 16px var(--cc); }
.hv-keypic { color: #3a3226; display: inline-flex; }
.hv-key.hv-small { padding: 4px 9px 4px 7px; font-size: 9.5px; gap: 5px; }
.hv-hold { position: absolute; inset: -4px; border-radius: 14px; pointer-events: none; padding: 2px; opacity: 0; transition: opacity .25s linear;
  background: conic-gradient(from -90deg, #5dff8a calc(var(--p, 0) * 1turn), rgba(93,255,138,.12) 0);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor; mask-composite: exclude; }
.hv-holding .hv-hold { opacity: 1; }
.hv-w { transition: filter .2s, opacity .2s; }
.hv-pending { filter: grayscale(.6); cursor: progress; }
.hv-cd { font: 600 10.5px var(--mono); color: var(--hv-dim); }
.hv-off > .hv-keyrow .hv-key { filter: grayscale(.75) brightness(.58); }
/* chips: small keys in rows; the one that is so now is lit, the first of a pair stays pressed */
.hv-chiprow { display: flex; flex-wrap: wrap; gap: 6px; margin: 2px 0 4px; }
.hv-chiplab { font: 600 10px var(--font); letter-spacing: .6px; text-transform: uppercase; color: var(--hv-dim); margin-top: 3px; }
.hv-chipfoot { display: flex; align-items: center; gap: 8px; }
.hv-chip { font: 600 11px var(--font); color: var(--hv-bone2); cursor: pointer; padding: 5px 10px; border-radius: 9px; background: linear-gradient(180deg, #0a0f0c, #16201a);
  border: 1px solid rgba(217,207,182,.3); transition: border-color .2s, box-shadow .2s, color .2s; }
.hv-chip:hover { border-color: rgba(217,207,182,.6); }
.hv-chip.on { color: #f6efdc; border-color: #ffb347; box-shadow: inset 0 0 10px rgba(255,179,71,.28), 0 0 0 1px rgba(255,179,71,.4); }
.hv-chip:disabled { color: #7d7663; border-color: rgba(217,207,182,.12); box-shadow: none; cursor: default; }
.hv-chipkey.on { box-shadow: inset 0 1px 0 rgba(255,255,255,.75), inset 0 -2px 3px rgba(60,50,35,.5), inset 3px 0 0 var(--cc, #8f8670), 0 0 0 2px rgba(255,179,71,.75); }
/* latch, phrases */
.hv-latch { display: inline-flex; align-items: center; gap: 9px; background: none; border: 0; color: var(--hv-bone); cursor: pointer; padding: 2px 0; font: 700 10.5px var(--font); text-transform: uppercase; letter-spacing: 1px; transition: opacity .2s; }
.hv-latch:disabled { cursor: default; opacity: .6; }
.hv-lever { position: relative; width: 38px; height: 18px; border-radius: 9px; background: linear-gradient(180deg, #030504, #111a14); box-shadow: inset 0 1px 3px #000, 0 0 0 1px rgba(217,207,182,.28); transition: box-shadow .2s; }
.hv-leverarm { position: absolute; top: 2px; left: 2px; width: 16px; height: 14px; border-radius: 7px 7px 6px 6px; background: linear-gradient(180deg, #f6efdc, #b8ac8e); box-shadow: 0 1px 2px rgba(0,0,0,.7); transition: left .22s cubic-bezier(.3,1.6,.6,1); }
.hv-latch.on .hv-leverarm { left: 20px; } .hv-latch.on .hv-lever { box-shadow: inset 0 1px 3px #000, 0 0 0 1px rgba(255,179,71,.6); }
.hv-phrow { display: flex; flex-direction: column; gap: 4px; }
.hv-phrase { text-align: left; font: italic 12.5px var(--head); color: var(--hv-bone2); cursor: pointer; padding: 5px 11px; border-radius: 11px;
  background: linear-gradient(90deg, rgba(121,224,122,.10), rgba(121,224,122,.02)); border: 1px solid rgba(121,224,122,.3); transition: border-color .2s, background .2s, color .2s; }
.hv-phrase:hover { border-color: rgba(121,224,122,.6); }
.hv-phrase:disabled { color: #7d7663; border-color: rgba(217,207,182,.12); cursor: default; background: none; }
.hv-q { color: #79e07a; opacity: .7; }
.hv-phfoot { display: flex; align-items: center; gap: 8px; margin-top: 3px; }
.hv-cdl { display: inline-flex; align-items: center; gap: 4px; font: 10px var(--mono); color: var(--hv-dim); }
.hv-cdbase { fill: none; stroke: rgba(217,207,182,.18); stroke-width: 2.4; }
.hv-cdring { fill: none; stroke: #79e07a; stroke-width: 2.4; transform: rotate(-90deg); transform-origin: 9px 9px; }
/* the one-way dial: a spine */
.hv-drow { display: grid; grid-template-columns: 72px 1fr; gap: 10px; align-items: center; }
.hv-dspine { position: relative; display: flex; align-items: stretch; gap: 19px; padding-left: 12px; }
.hv-dends { display: flex; flex-direction: column; justify-content: space-between; padding: 6px 0; font: 9px var(--mono); color: #7d7663; }
.hv-dtrack { position: relative; width: 18px; margin: 6px 0; border-radius: 9px; cursor: ns-resize; outline: none; touch-action: none;
  background: linear-gradient(90deg, rgba(0,0,0,.55), rgba(0,0,0,0) 35%, rgba(255,250,235,.05) 50%, rgba(0,0,0,0) 65%, rgba(0,0,0,.55)),
    repeating-linear-gradient(180deg, #4a4738 0 1px, #2e2d24 1px 5px, #13150f 5px 7px, #24231b 7px 8px);
  box-shadow: 0 0 0 1px #000, inset 0 0 6px rgba(0,0,0,.6), 0 0 10px rgba(0,0,0,.5); }
.hv-off .hv-dtrack { cursor: default; }
.hv-dsweep { position: absolute; left: 2px; right: 2px; border-radius: 6px; background: linear-gradient(180deg, rgba(93,255,138,.75), rgba(43,122,70,.7)); box-shadow: 0 0 9px rgba(93,255,138,.4); }
.hv-dhatch { position: absolute; left: 2px; right: 2px; border-radius: 6px; background: repeating-linear-gradient(45deg, rgba(217,207,182,.22) 0 2px, transparent 2px 5px); }
.hv-dnotch { position: absolute; left: -9px; width: 7px; height: 2px; margin-top: -1px; background: var(--hv-bone); box-shadow: 0 0 0 1px #000; }
.hv-dpin { position: absolute; right: -11px; width: 7px; height: 7px; margin-top: -3.5px; border-radius: 50%; box-shadow: 0 0 0 1px #000, 0 0 6px currentColor; }
.hv-dpin.floor { background: #ff5a48; color: #ff5a48; } .hv-dpin.cap { background: #ffb347; color: #ffb347; }
.hv-dknob { position: absolute; left: 50%; width: 36px; height: 15px; margin: -7.5px 0 0 -18px; border-radius: 7px 7px 8px 8px; transition: top .12s;
  background: radial-gradient(ellipse at 50% 30%, #fffaf0, #e2d8bf 40%, #a99f84 85%); border: 1px solid #000; box-shadow: 0 2px 5px rgba(0,0,0,.7), inset 0 -2px 2px rgba(60,50,35,.4); }
.hv-dknob::before, .hv-dknob::after { content: ""; position: absolute; top: 4px; width: 8px; height: 5px; border-radius: 3px; background: #b8ac8e; border: 1px solid #000; }
.hv-dknob::before { left: -8px; } .hv-dknob::after { right: -8px; }
.hv-dknob.bump { animation: hv-bump .3s ease-out; }
@keyframes hv-bump { 0%, 100% { transform: translateY(0); } 30% { transform: translateY(-3px); } 65% { transform: translateY(2px); } }
.hv-dval { font: 600 19px var(--mono); color: var(--hv-bone2); line-height: 1.1; }
.hv-dway { font: italic 11px var(--head); color: var(--hv-dim); transition: color .2s; }
.hv-warnnote { color: var(--hv-warn); }
.hv-dlim { font: 10px var(--mono); color: #7d7663; margin-top: 1px; }
.hv-dprev { font: italic 11.5px var(--head); color: #9fe8b0; min-height: 15px; margin-top: 2px; }
/* sequences: a spine of vertebrae */
.hv-chain { position: relative; }
.hv-chain::before { content: ""; position: absolute; left: 14px; top: 12px; bottom: 12px; width: 3px; border-radius: 2px; background: linear-gradient(180deg, rgba(217,207,182,.4), rgba(217,207,182,.12)); }
.hv-step { position: relative; display: grid; grid-template-columns: 31px 1fr auto; gap: 9px; align-items: center; padding: 4px 0; }
.hv-vnode { position: relative; z-index: 1; width: 31px; height: 23px; display: flex; align-items: center; justify-content: center; gap: 2px; border-radius: 10px 10px 12px 12px;
  background-color: #23241c; background-image: linear-gradient(180deg, rgba(255,250,235,.10), rgba(0,0,0,.32)); border: 1px solid rgba(217,207,182,.3); color: var(--hv-dim);
  box-shadow: 0 0 10px rgba(0,0,0,0); transition: background-color .2s, border-color .2s, color .2s, box-shadow .2s; }
.hv-vdig { font: 700 9px var(--mono); }
.hv-vnum { opacity: .8; }
.hv-step[data-state="ready"] .hv-vnode { background-color: #164a2a; border-color: rgba(93,255,138,.75); color: #d9ffe4; box-shadow: 0 0 10px rgba(93,255,138,.35); }
.hv-step[data-state="run"] .hv-vnode { background-color: #523810; border-color: rgba(255,179,71,.8); color: #ffe2b0; box-shadow: 0 0 10px rgba(255,179,71,.35); }
.hv-step[data-state="done"] .hv-vnode { background-color: #d9cfb6; border-color: #000; color: #2a241a; }
.hv-slab { font: 600 12.5px var(--head); color: var(--hv-bone2); }
.hv-step[data-state="locked"] .hv-slab { color: #8a8270; }
.hv-step[data-state="done"] .hv-slab { color: #b8ae96; text-decoration: line-through rgba(217,207,182,.35); }
.hv-sstate { font: italic 10.5px var(--head); color: #8a8270; }
.hv-step[data-state="ready"] .hv-sstate { color: #9fe8b0; } .hv-step[data-state="run"] .hv-sstate { color: #ffcf8a; }
.hv-sbar { height: 4px; border-radius: 2px; background: rgba(0,0,0,.5); margin-top: 3px; overflow: hidden; }
.hv-sbarfill { height: 100%; background: linear-gradient(90deg, #ffb347, #ffd166); transition: width .4s; }
.hv-seq > .hv-lab { color: var(--hv-bone); }
/* locks */
.hv-lock { border: 1px solid rgba(217,207,182,.12); border-radius: 12px; padding: 7px 10px 8px; background: linear-gradient(180deg, rgba(0,0,0,.32), rgba(0,0,0,.12)); outline: none; }
.hv-lstatus { font: 700 9.5px var(--font); letter-spacing: 1.1px; text-transform: uppercase; color: var(--hv-dim); margin-bottom: 4px; }
.hv-lstatus[data-tone="0"] { color: var(--hv-ok); } .hv-lstatus[data-tone="1"] { color: var(--hv-warn); } .hv-lstatus[data-tone="2"] { color: var(--hv-bad); }
.hv-lmatch { display: flex; gap: 12px; align-items: center; }
.hv-lsvg { flex: none; overflow: visible; }
.hv-lringline { fill: none; stroke: rgba(217,207,182,.08); stroke-width: 15; }
.hv-lring { cursor: pointer; color: #d9cfb6; transition: transform .28s cubic-bezier(.3,1.4,.6,1); }
.hv-lring:hover { color: #fffaf0; }
.hv-lz { color: inherit; }
.hv-lcore { fill: #030805; stroke: rgba(93,255,138,.28); stroke-width: 1; }
.hv-lclueg, .hv-lcutg { color: #5dff8a; filter: drop-shadow(0 0 4px rgba(93,255,138,.55)); }
.hv-lmineg { color: #efe6cf; }
.hv-lpointer { fill: #5dff8a; }
.hv-lside { display: flex; flex-direction: column; gap: 4px; align-items: flex-start; }
.hv-lcap { font: italic 11px var(--head); color: var(--hv-dim); }
.hv-lpick { display: flex; gap: 5px; margin-top: 6px; }
.hv-lpcell { flex: 1; display: flex; align-items: center; justify-content: space-between; gap: 2px; border: 1px solid rgba(217,207,182,.15); border-radius: 9px; padding: 2px; transition: border-color .2s, box-shadow .2s; }
.hv-lpcell.on { border-color: rgba(93,255,138,.6); box-shadow: 0 0 8px rgba(93,255,138,.15); }
.hv-lzname { font: 700 8.5px var(--font); text-transform: uppercase; letter-spacing: 1px; color: var(--hv-dim); }
.hv-lturn { width: 22px; height: 20px; border-radius: 7px; cursor: pointer; font: 700 14px/1 var(--head); color: #1b1711; border: 1px solid #000;
  background: linear-gradient(180deg, #efe6cf, #b8ac8e); box-shadow: inset 0 1px 0 rgba(255,255,255,.6); }
.hv-lfoot { display: flex; align-items: center; gap: 9px; margin-top: 7px; flex-wrap: wrap; }
.hv-lhint { font: italic 11px var(--head); color: #9fe8b0; }
.hv-lstrip { display: flex; gap: 10px; justify-content: center; padding: 6px 8px; background: linear-gradient(180deg, #030805, #07110a); border: 1px solid rgba(93,255,138,.14); border-radius: 9px; margin: 4px 0 6px; }
.hv-lscell { color: #5dff8a; display: inline-flex; flex-direction: column; align-items: center; gap: 1px; }
.hv-lsrank { font: 700 9px var(--mono); color: var(--hv-bone2); }
.hv-lsrank:empty { display: none; }
.hv-ltnow { font: 700 10.5px var(--font); letter-spacing: 1px; text-transform: uppercase; color: var(--hv-dim); margin-top: 4px; transition: color .2s; }
.hv-ltnow.on { color: var(--hv-green); }
.hv-lrow2 { display: flex; align-items: center; gap: 8px; }
.hv-ltoggles { display: flex; gap: 8px; }
.hv-ltog { position: relative; width: 44px; height: 40px; border-radius: 11px 11px 13px 13px; cursor: pointer; color: #2a241a; border: 1px solid #000;
  background: linear-gradient(180deg, #f6efdc, #b8ac8e); box-shadow: inset 0 1px 0 rgba(255,255,255,.7), 0 3px 6px rgba(0,0,0,.5); display: flex; align-items: center; justify-content: center;
  transition: transform .12s, filter .2s, box-shadow .2s; }
.hv-ltog.on { transform: translateY(2px); filter: brightness(.8); box-shadow: inset 0 2px 4px rgba(0,0,0,.45), 0 0 0 2px rgba(93,255,138,.6); }
.hv-ltogn { position: absolute; top: -6px; right: -6px; min-width: 15px; height: 15px; border-radius: 8px; font: 700 9px/15px var(--mono); color: #04150a; background: #5dff8a; text-align: center; }
.hv-ltogn:empty { display: none; }
.hv-ltiming { display: flex; align-items: center; gap: 12px; }
.hv-ltring { fill: none; stroke: #5dff8a; stroke-width: 7; filter: drop-shadow(0 0 5px rgba(93,255,138,.6)); }
.hv-lpins { display: grid; gap: 4px; align-items: center; margin-top: 4px; }
.hv-lpin { position: relative; width: 20px; height: 20px; border-radius: 50%; cursor: pointer; border: 1px solid rgba(217,207,182,.35); background: radial-gradient(circle at 40% 35%, #1a1f1a, #050806);
  transition: border-color .2s, box-shadow .2s; }
.hv-lpin::after { content: ""; position: absolute; inset: 0; border-radius: 50%; pointer-events: none; background: radial-gradient(circle at 40% 35%, #fffaf0, #d9cfb6 45%, #8d8268); opacity: 0; transition: opacity .25s linear; }
.hv-lpin.orig { box-shadow: 0 0 0 2px rgba(93,255,138,.35); }
.hv-lpin.on { border-color: #000; } .hv-lpin.on::after { opacity: 1; }
.hv-lpnote { font: 10px var(--mono); color: #ffcf8a; padding-left: 6px; white-space: nowrap; }
.hv-lpnote.good { color: #79e07a; }
.hv-ltarget { stroke: #5dff8a; stroke-width: 2.5; stroke-linecap: round; filter: drop-shadow(0 0 4px rgba(93,255,138,.8)); }
.hv-lhand circle { fill: #efe6cf; stroke: #000; }
.hv-lbody { transition: opacity .2s; }
.hv-lock[data-state="open"] .hv-lbody { opacity: .45; }
.hv-shake { animation: hv-shake .3s; }
@keyframes hv-shake { 0%, 100% { transform: translateX(0); } 20% { transform: translateX(-3px); } 40% { transform: translateX(3px); } 60% { transform: translateX(-2px); } 80% { transform: translateX(2px); } }
/* the places */
.hv-places { display: grid; gap: 5px; }
.hv-filter { width: 100%; box-sizing: border-box; margin-bottom: 5px; padding: 4px 9px !important; font-size: 12px !important; }
.hv-place { position: relative; display: flex; flex-direction: column; align-items: flex-start; gap: 1px; padding: 4px 7px 5px; min-height: 42px; max-height: 72px; min-width: 0; text-align: left; cursor: pointer;
  border-radius: 10px 10px 13px 13px; border: 1px solid rgba(217,207,182,.2); color: var(--hv-bone2); font: 11px var(--font);
  background: linear-gradient(180deg, rgba(217,207,182,.12), rgba(0,0,0,.3)); transition: box-shadow .2s, border-color .2s, filter .2s, opacity .2s, color .2s; overflow: hidden; }
.hv-place.on { border-color: rgba(93,255,138,.85); box-shadow: 0 0 0 1px rgba(93,255,138,.45), 0 0 14px rgba(93,255,138,.22); }
.hv-place.hv-pempty { color: #6c6555; background: rgba(0,0,0,.2); border-style: dashed; }
.hv-place.hv-pdim { filter: brightness(.45); }
.hv-place[data-tone="1"] { border-color: rgba(255,209,102,.55); } .hv-place[data-tone="2"] { border-color: rgba(255,169,77,.65); } .hv-place[data-tone="3"] { border-color: rgba(255,90,72,.8); }
.hv-place[data-tone="4"] { border-color: rgba(143,180,255,.45); } .hv-place[data-tone="5"] { border-color: rgba(140,147,160,.45); }
.hv-ptop { display: flex; gap: 4px; align-items: center; width: 100%; }
.hv-pnum { display: inline-flex; align-items: center; gap: 2px; font: 700 9.5px var(--mono); color: var(--hv-dim); }
.hv-pnumg { opacity: .7; }
.hv-pdot { width: 7px; height: 7px; border-radius: 50%; margin-left: auto; box-shadow: 0 0 5px currentColor; transition: background-color .2s; }
.hv-plabel { font: 8.5px var(--font); color: var(--hv-dim); text-transform: uppercase; }
.hv-ptone { margin-left: auto; font: 700 7.5px var(--font); letter-spacing: .5px; text-transform: uppercase; white-space: nowrap; }
.hv-ptone:empty { display: none; }
.hv-pname { font: 600 11.5px var(--head); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
.hv-pfs { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 6px; width: 100%; font: 9.5px var(--mono); color: #a39a82; }
.hv-pfail { font: 9px var(--font); color: #ffb347; white-space: nowrap; }
/* tray, find */
.hv-trow { display: grid; grid-template-columns: 26px 1fr auto auto; gap: 8px; align-items: center; padding: 4px 0; border-bottom: 1px solid rgba(217,207,182,.06); }
.hv-tpic { width: 24px; height: 24px; background: center / contain no-repeat; image-rendering: pixelated; display: flex; align-items: center; justify-content: center; color: #e8c060; }
.hv-tmain { display: flex; flex-direction: column; min-width: 0; }
.hv-tname { font: 600 12px var(--head); color: var(--hv-bone2); }
.hv-tnote { font: italic 10.5px var(--head); color: var(--hv-dim); }
.hv-tn { font: 11px var(--mono); color: var(--hv-bone); }
.hv-fslot { display: flex; gap: 7px; align-items: center; }
#hdev-panel.hv2 .hv-fq { flex: 1; min-width: 0; font: 13px var(--mono); color: var(--hv-bone2); border-radius: 9px; padding: 6px 10px; border: 1px solid rgba(217,207,182,.25);
  background: linear-gradient(180deg, #020403, #0a100c); box-shadow: inset 0 2px 5px #000, inset 0 0 0 1px rgba(0,0,0,.6); }
#hdev-panel.hv2 .hv-fq:focus { border-color: rgba(93,255,138,.6); box-shadow: inset 0 2px 5px #000, 0 0 0 3px rgba(93,255,138,.16); }
.hv-fmodes { display: flex; margin: 7px 0 5px; border: 1px solid rgba(217,207,182,.2); border-radius: 9px; overflow: hidden; }
.hv-fmode { flex: 1; background: transparent; color: var(--hv-dim); border: 0; border-right: 1px solid rgba(217,207,182,.12); font: 700 9.5px var(--font); text-transform: uppercase; letter-spacing: 1.1px; padding: 5px; cursor: pointer; }
.hv-fmode:last-child { border-right: 0; }
.hv-fmode.on { background: linear-gradient(180deg, rgba(93,255,138,.2), rgba(93,255,138,.06)); color: var(--hv-bone2); }
.hv-fstatus { font: italic 11px var(--head); color: var(--hv-dim); min-height: 15px; margin-bottom: 3px; }
.hv-frow { display: grid; grid-template-columns: 10px 1fr auto; gap: 8px; align-items: center; padding: 5px 7px; border-radius: 9px; outline: none; cursor: default; }
.hv-frow.on { background: rgba(93,255,138,.07); box-shadow: inset 0 0 0 1px rgba(93,255,138,.28); }
.hv-fdot { width: 8px; height: 8px; border-radius: 50%; }
.hv-fmain { display: flex; flex-direction: column; min-width: 0; }
.hv-fname { font: 600 12.5px var(--head); color: var(--hv-bone2); }
.hv-fsub { font: 10.5px var(--font); color: var(--hv-dim); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hv-fnote { font: italic 10.5px var(--head); color: #9fe8b0; }
.hv-fkeys { display: flex; gap: 4px; flex-wrap: wrap; justify-content: flex-end; }
.hv-fpager { display: flex; align-items: center; justify-content: space-between; margin-top: 4px; }
.hv-fpage { font: 10px var(--mono); color: var(--hv-dim); }
/* schematics */
.hv-fsvg { width: 100%; height: auto; display: block; border-radius: 10px; border: 1px solid rgba(217,207,182,.1);
  background: radial-gradient(ellipse at 50% 40%, rgba(40,90,60,.18), transparent 70%), linear-gradient(180deg, #040805, #070d09); }
.hv-vein { stroke-linecap: round; filter: drop-shadow(0 0 2px rgba(0,0,0,.9)); }
.hv-bead { filter: blur(.4px); }
.hv-bonedisc { fill: #d9cfb6; stroke-width: 1.6; filter: drop-shadow(0 1px 1px #000); }
.hv-flab { font: 7.5px var(--font); fill: #a39a82; letter-spacing: .5px; }
.hv-token { stroke: #000; stroke-width: .8; filter: drop-shadow(0 0 3px rgba(93,255,138,.8)); }
.hv-facesvg, .hv-bonesvg { width: 132px; height: auto; display: block; margin: 0 auto; border-radius: 12px; border: 1px solid rgba(93,255,138,.12);
  background: radial-gradient(ellipse at 50% 45%, rgba(93,255,138,.08), rgba(0,0,0,0) 65%), linear-gradient(180deg, #030805, #06100a); }
.hv-faceoval { fill: none; stroke: rgba(93,255,138,.2); stroke-width: 1; }
.hv-faceline { fill: none; stroke: rgba(93,255,138,.2); stroke-width: 1; }
.hv-faceregion { fill: none; stroke: #5dff8a; stroke-width: 2; stroke-linecap: round; filter: drop-shadow(0 0 2px rgba(93,255,138,.6)); }
.hv-facewords { font: 10px var(--mono); color: var(--hv-dim); text-align: center; margin-top: 3px; }
.hv-bone { fill: none; stroke: #d9cfb6; stroke-width: 2.6; stroke-linecap: round; transition: stroke .2s, filter .2s; }
.hv-frac .hv-bone, path.hv-bone.hv-frac { stroke: #ffb347; filter: drop-shadow(0 0 3px rgba(255,179,71,.6)); }
.hv-wound .hv-bone, path.hv-bone.hv-wound { stroke: #7a2c28; }
.hv-infect .hv-bone { stroke: #c8d870; }
.hv-knit { stroke: #5dff8a; stroke-width: 3.2; stroke-linecap: round; }
.hv-pinsro { display: grid; gap: 3px; align-items: center; justify-content: start; }
.hv-pinlab { font: 9px var(--font); color: var(--hv-dim); padding-right: 6px; text-transform: uppercase; }
.hv-pindot { position: relative; width: 11px; height: 11px; border-radius: 50%; border: 1px solid rgba(217,207,182,.3); background: #050806; transition: border-color .2s; }
.hv-pindot::after { content: ""; position: absolute; inset: 0; border-radius: 50%; background: radial-gradient(circle at 40% 35%, #fffaf0, #d9cfb6 50%, #8d8268); opacity: 0; transition: opacity .25s linear; }
.hv-pindot.on { border-color: #000; } .hv-pindot.on::after { opacity: 1; }
.hv-cells { display: flex; gap: 4px; align-items: center; }
.hv-cell { position: relative; flex: 1; height: 26px; border-radius: 7px; border: 1px solid rgba(217,207,182,.22); background: rgba(0,0,0,.35); overflow: hidden; min-width: 0; transition: opacity .2s, border-color .2s; }
.hv-cellfill { position: absolute; left: 0; right: 0; bottom: 0; height: calc(var(--f, 0) * 100%); background: linear-gradient(180deg, rgba(93,255,138,.7), rgba(43,122,70,.55)); transition: height .35s; }
.hv-celltxt { position: relative; display: block; text-align: center; font: 9.5px/26px var(--mono); color: var(--hv-bone2); }
.hv-cempty { opacity: .45; }
.hv-link { flex: none; width: 8px; height: 2px; background: rgba(217,207,182,.45); }
.hv-vi { font: 11px var(--mono); color: var(--hv-bone2); margin-top: 3px; }
.hv-ringsvg { width: 124px; height: 124px; display: block; margin: 0 auto; }
.hv-station { fill: #15170f; stroke: rgba(217,207,182,.4); stroke-width: 1.2; transition: opacity .2s, fill .2s; }
.hv-station.on { fill: #d9cfb6; } .hv-station.empty { opacity: .4; }
.hv-bad .hv-notetxt { color: #6c6555; }
/* the looks: like the Display Stand's Field section */
.hv-cosgroup { margin-bottom: 12px; }
.hv-cosrow { display: grid; grid-template-columns: 126px 1fr 60px; gap: 8px; align-items: center; min-height: 28px; }
.hv-cosl { font: 12px var(--head); color: var(--hv-bone2); line-height: 1.15; }
.hv-cosl small { display: block; font: italic 10px var(--head); color: #7d7663; }
.hv-cosv { font: 11px var(--mono); color: #9fe8b0; text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hv-cosctl { display: flex; align-items: center; gap: 6px; min-width: 0; }
#hdev-panel.hv2 input[type=range] { width: 100%; min-width: 0; height: 20px; }
#hdev-panel.hv2 input[type=range]::-webkit-slider-runnable-track { height: 7px; border-radius: 4px; border: 1px solid #000;
  background: repeating-linear-gradient(118deg, rgba(0,0,0,.3) 0 1px, transparent 1px 4px), linear-gradient(90deg, #1d5a34, #5dff8a); box-shadow: inset 0 1px 2px rgba(0,0,0,.8), 0 0 0 1px rgba(217,207,182,.12); }
#hdev-panel.hv2 input[type=range]::-webkit-slider-thumb { width: 16px; height: 14px; margin-top: -4.5px; border-radius: 6px 6px 7px 7px; border: 1px solid #000;
  background: radial-gradient(ellipse at 45% 30%, #fffaf0, #e2d8bf 40%, #a99f84 85%); box-shadow: 0 2px 4px rgba(0,0,0,.7); }
#hdev-panel.hv2 input[type=color] { width: 40px; height: 24px; border: 1px solid #000; border-radius: 7px; background: none; padding: 0; cursor: pointer; box-shadow: 0 0 0 1px rgba(217,207,182,.25); }
#hdev-panel.hv2 input[type=checkbox] { background: linear-gradient(180deg, #030504, #111a14) padding-box, linear-gradient(180deg, #d9cfb6, #6d6450) border-box; }
#hdev-panel.hv2 input[type=checkbox]:checked { background: linear-gradient(180deg, #5dff8a, #1d5a34) padding-box, linear-gradient(180deg, #e2ffe8, #1e5a24) border-box; }
#hdev-panel.hv2 select, #hdev-panel.hv2 input[type=text] { border-color: rgba(217,207,182,.28); color: var(--hv-bone2); background-color: #070b08; }
.hv-swatches { display: flex; gap: 5px; flex-wrap: wrap; grid-column: 2 / 4; margin: -2px 0 4px; }
.hv-swatch { width: 17px; height: 17px; border-radius: 50%; border: 1px solid #000; padding: 0; cursor: pointer; box-shadow: 0 0 0 1px rgba(217,207,182,.45), inset 0 2px 3px rgba(255,255,255,.3); transition: transform .12s, box-shadow .2s; }
.hv-swatch:hover, .hv-swatch.on { transform: scale(1.18); box-shadow: 0 0 0 2px #5dff8a; }
.hv-enum { display: flex; border: 1px solid rgba(217,207,182,.22); border-radius: 8px; overflow: hidden; }
.hv-enum button { flex: 1; background: none; border: 0; border-right: 1px solid rgba(217,207,182,.12); color: var(--hv-dim); font: 700 9.5px var(--font); text-transform: uppercase; letter-spacing: 1px; padding: 4px; cursor: pointer; }
.hv-enum button:last-child { border-right: 0; }
.hv-enum button.on { background: rgba(93,255,138,.16); color: var(--hv-bone2); }
.hv-prow { display: flex; gap: 6px; align-items: center; margin-top: 6px; }
.hv-prow select, .hv-prow input[type=text] { flex: 1; min-width: 0; padding: 4px 8px !important; font-size: 12px !important; }
.hv-tip { font: italic 10px var(--head); color: #7d7663; margin: -3px 0 4px 134px; }
/* compact */
.hv-compact .hv-gsvg { width: 86px; height: 58px; }
.hv-compact .hv-headgauge .hv-gsvg { width: 84px; height: 56px; }
.hv-compact .hv-tendon { height: 6px; }
.hv-compact .hv-vgrid { grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 3px; }
.hv-compact .hv-vcell { grid-template-columns: 1fr; padding: 3px 4px; }
.hv-compact .hv-vpic, .hv-compact .hv-vlab { display: none; }
.hv-compact .hv-vval { grid-column: 1; font-size: 10.5px; white-space: nowrap; overflow: hidden; text-overflow: clip; }
.hv-compact .hv-vword { grid-column: 1; grid-row: auto; text-align: left; font-size: 7.5px; }
.hv-compact .hv-desc { display: none; }
/* asked for less motion: nothing moves, slides, shakes or bumps - but a brightness still eases (the light rule): every
   state change of opacity, filter or colour takes its 0.2 s, never a step */
@media (prefers-reduced-motion: reduce) {
  #hdev-panel.hv2, #hdev-panel.hv2 *, #hdev-panel.hv2 *::before, #hdev-panel.hv2 *::after { animation: none !important;
    transition-property: opacity, filter, background-color, border-color, color, fill, stroke !important; transition-duration: .25s !important; transition-delay: 0s !important;
    transition-timing-function: linear !important; }
}
`;
