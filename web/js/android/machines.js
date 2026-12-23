// The machines that want somebody in them (sentient/androids/machines.py), and what else an android's world is furnished with:
// the recycler's bins, rails and heaps with the very parts that are in them, the dock they charge on, the pod they are sold out
// of, and what stands on the three stations.  Here is only what each looks like; where they are is fixtures.js's.
//
// Made with the same kit as the androids (kit.js), in sixteenths of a block: so a texel on them is a texel of the blocks round
// them.  The frame: x to the machine's own right, y up from its floor, -z out of its front; the neck of whoever is in it is at
// machines.py KINDS[kind].at.  A machine is told whether there is somebody in it: straps hang open round nobody.
//
//   build(kind, {seed, occ, cls: the letter of whose head it is, look, name, items, brand}) -> {geos: {base, lit, a, b, glass}, moves: [{geo, at, ax, v, ...}], h}
//       lit: what is lit while it runs; a, b: lights that take turns; glass: what one sees through; moves: what turns (v), swings (swing:
//       how far, how fast), goes up and down (bob), turns into the wind (wind), or moves when it is made to work (dy, round);  every
//       geometry but the glass is for mat.js's material
// The second lot of them (device_table.py) is in devices.js.
//   bake(group) -> one geometry of everything in it: a bin of nine arms is one thing to draw
import * as THREE from 'three';
import { KIND, PAT, Kit, fin, withPat, clamp, lerp, seeded, strSeed, shadeHex, packed, TAU, LOOK_PX } from './kit.js';
import { logo, warning } from './livery.js';
import { androidMaterial } from './mat.js';
import { loose } from './model.js';
import { devices } from './devices.js';
import { dark as darker } from './dark.js';

export const U = 1 / 16;                       // metres to a unit
export const PX = LOOK_PX / U;                 // an android's pixel, in units

const paint = (h, o = {}) => fin(h, { k: KIND.paint, gloss: 0.28, ...o }), metal = (h = '#8e959d', o = {}) => fin(h, { k: KIND.chrome, gloss: 0.42, ...o }), rubber = (h = '#1d1f23', o = {}) => fin(h, { k: KIND.rubber, gloss: 0.15, ...o });
const wood = (h = '#6b4428', o = {}) => fin(h, { k: KIND.wood, gloss: 0.25, pat: [PAT.grain, 0, 0, 0], ...o }), cloth = (h, o = {}) => fin(h, { k: KIND.cloth, gloss: 0.08, ...o }), leather = (h = '#5a3420', o = {}) => cloth(h, { gloss: 0.24, pat: [PAT.leather, 0, 0, 0], ...o });
const glow = (h, g = 1) => fin(h, { glow: g, paint: 0, gloss: 0.2 }), glass = (h = '#141c20') => fin(h, { k: KIND.glass, gloss: 0.9 }), haz = (h = '#e0a81e', w = 2.2) => paint(h, { pat: [PAT.hazard, w, 0, 0] }), brass = metal('#c39a4c', { gloss: 0.6 }), dark = paint('#2a2d32');
const WIRE = ['#b83a2e', '#2f5fae', '#d9b43a', '#3a8a4a', '#d8d4c8', '#7a3f9a'], DAY = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];

// how worn they are where they stand: a showroom is swept, a yard is not
const WEAR = { android_pod: [0.01, 0.05], charge_dock: [0.06, 0.2], head_plinth: [0.03, 0.14], head_jukebox: [0.08, 0.24], head_intercom: [0.1, 0.36], android_desk: [0.04, 0.16], assembly_cradle: [0.08, 0.24], cortex_terminal: [0.08, 0.26], cortex_server: [0.06, 0.24],
  limb_bin: [0.42, 0.7], limb_heap: [0.5, 0.8], body_stand: [0.2, 0.5], recycler_press: [0.35, 0.6], head_harness: [0.3, 0.6], head_scarecrow: [0.3, 0.55] };

// ------------------------------------------------------------------------------------------------- the bench it is made on
class Job {
  constructor(kind, o) {
    this.kind = kind; this.o = o; this.seed = o.seed || 1; this.r = seeded(this.seed * 31 + strSeed(kind)); this.occ = !!o.occ; this.cls = o.cls || ''; this.top = { n: 7.8, f: 7.0, b: 6.6, l: 6.0, t: 5.0 }[this.cls] || 7.2; this.face = this.cls === 'n' || this.cls === 'f'; const [w0, w1] = WEAR[kind] || [0.1, 0.34], wear = o.wear ?? w0 + this.r() * (w1 - w0);
    this.K = new Kit({ wear, seed: this.seed }); this.L = new Kit({ seed: 2 }); this.A = new Kit({ seed: 2 }); this.B = new Kit({ seed: 2 }); this.G = new Kit({ seed: 2 }); this.wear = wear; this.moves = []; this.h = 16;
    this.S = { shellHex: '#8a8f96', P: { a: '#c8452e' }, n2: (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7 + this.seed) * 43758.5453; return v - Math.floor(v); } };
  }
  pick(list) { return list[Math.floor(this.r() * list.length) % list.length]; }
  push(...t) { for (const k of [this.K, this.L, this.A, this.B, this.G]) k.push(...t); return this; }
  pop() { for (const k of [this.K, this.L, this.A, this.B, this.G]) k.pop(); return this; }
  turn(at, ax, v, fn) { const k = new Kit({ wear: this.wear * 0.6, seed: this.seed }); fn(k); this.moves.push({ k, at, ax, v }); }
  swing(at, ax, far, fast, fn) { const k = new Kit({ wear: this.wear * 0.6, seed: this.seed }); fn(k); this.moves.push({ k, at, ax, v: 0, swing: [far, fast] }); }
  bob(at, far, fast, fn, clear = false) { const k = new Kit({ wear: this.wear * 0.6, seed: this.seed }); fn(k); this.moves.push({ k, at, ax: null, v: 0, bob: [far, fast], clear }); }
  wind(at, fn) { const k = new Kit({ wear: this.wear, seed: this.seed }); fn(k); this.moves.push({ k, at, ax: 'y', v: 0, wind: 1 }); }
  // what stands as far as the machine has got (its tile's "lv", 0..1: a plate, a needle, what is in a glass), and what breathes
  slide(at, dy, fn) { const k = new Kit({ wear: this.wear, seed: this.seed }); fn(k); this.moves.push({ k, at, ax: null, v: 0, slide: dy }); }
  needle(at, ax, far, fn) { const k = new Kit({ wear: 0, seed: this.seed }); fn(k); this.moves.push({ k, at, ax, v: 0, needle: far }); }
  grow(at, fn, o = {}) { const k = new Kit({ wear: 0, seed: this.seed }); fn(k); this.moves.push({ k, at, ax: null, v: 0, grow: o.least ?? 0.04, lit: !!o.lit }); }
  pump(at, far, fast, fn, o = {}) { const k = new Kit({ wear: this.wear * 0.6, seed: this.seed }); fn(k); this.moves.push({ k, at, ax: null, v: 0, pump: [far, fast, o.phase || 0] }); }
  // what moves when it is made to work: down by dy and up again, or so far round
  ram(at, dy, round, fn) { const k = new Kit({ wear: this.wear, seed: this.seed }); fn(k); this.moves.push({ k, at, ax: round ? 'y' : null, v: 0, dy, round }); }
  cable(pts, r = 0.32, hex = '#1d1f23') { this.K.tube(pts, r, rubber(hex), { seg: 6 }); return this; }
  // a picture or a word on a face of it
  mark(name, x, y, z, w, on, o = {}) { this.S.shellHex = on; this.S.P.a = o.ink2 || '#c8452e'; logo(this.K, this.S, name, x, y, z, w, o); return this; }
  say(str, x, y, z, w, hex, o = {}) { const n = Math.max(1, String(str).length * 4 - 1); (o.lit ? this.L : this.K).text(str, x, y, z, Math.min(o.px || 0.42, w / n), o.lit ? glow(hex) : paint(hex, { paint: 0.4 }), o); return this; }
  screws(x, y, z, w, h, f = metal('#6f757c')) { for (const a of [-1, 1]) for (const b of [-1, 1]) this.K.disc(x + a * w / 2, y + b * h / 2, z, 0.3, f, { n: 6 }); return this; }
}

// what holds a neck: a collar on its stub, two jaws with their screws, contacts round it that light when somebody is on them
function collar(J, x, y, z, o = {}) {
  const r = o.r || 2.15, h = o.h ?? 2.2, s = metal(o.hex || '#a2a9b1', { gloss: 0.5 }), { K, L } = J; J.push(x, y, z, 0, o.ry || 0, 0);
  K.lathe([[-0.12, r * 0.84], [-0.5, r], [-h * 0.55, r], [-h, r * (o.flare || 1.3)]], s, { top: rubber() }); K.ring(0, -0.42, 0, r * 1.0, 0.24, dark);
  for (const q of [-1, 1]) { K.box(q * (r + 0.45), -0.55, 0, 1.25, 1.35, 1.7, paint(o.jaw || '#c8a032'), { ch: 0.16 }); K.rod([q * (r + 1.0), -0.55, 0], [q * (r + 1.95), -0.55, 0], 0.27, s); K.box(q * (r + 2.05), -0.55, 0, 0.32, 1.15, 0.5, s, { ch: 0.08 }); }
  for (let i = 0; i < 6; i++) { const a = (i + 0.5) / 6 * TAU; if (Math.abs(Math.sin(a)) < 0.9) L.box(Math.sin(a) * r * 1.06, -h * 0.5, -Math.cos(a) * r * 1.06, 0.34, 0.34, 0.2, glow(o.led || '#8dffb8'), { ch: 0, r: [0, -a, 0] }); }
  J.pop();
}
// the leads that go into the back of whoever it is: from a point to under the collar, sagging
function loom(J, from, to, n, o = {}) {
  for (let i = 0; i < n; i++) { const a = J.r() * 2 - 1, b = J.r() * 2 - 1, m = [(from[0] + to[0]) / 2 + a * (o.w || 1.6), Math.min(from[1], to[1]) + (o.sag ?? -0.4) + b * 0.8, (from[2] + to[2]) / 2 + b * (o.w || 1.6) * 0.6]; const q = i / Math.max(1, n - 1) - 0.5; J.cable([[from[0] + q * (o.sx || 0), from[1] + q * (o.sy || 0), from[2]], [lerp(from[0], m[0], 0.5) + q * (o.sx || 0) * 0.6, lerp(from[1], m[1], 0.7), lerp(from[2], m[2], 0.5)], m, [lerp(to[0], m[0], 0.35), lerp(to[1], m[1], 0.3), lerp(to[2], m[2], 0.35)], [to[0] + q * 1.1, to[1], to[2]]], o.r || 0.2 + J.r() * 0.13, o.hex || WIRE[(i + J.seed) % WIRE.length]); }
}
// a tube screen with something on it: rows of it, as text looks from where nobody can read it
function screen(J, x, y, z, w, h, o = {}) {
  const { K, L } = J, c = o.hex || '#74ffa8', f = glow(c), dim = glow(shadeHex(c, 0.42), 0.8); K.box(x, y, z + 0.12, w, h, 0.3, glass(o.back || '#0b1613'), { ch: 0.12 });
  if (!J.occ && !o.any) { J.say('NO', x, y + h * 0.13, z - 0.08, w * 0.4, shadeHex(c, 0.55), { lit: true, px: h * 0.05 }); J.say('SIGNAL', x, y - h * 0.16, z - 0.08, w * 0.72, shadeHex(c, 0.55), { lit: true, px: h * 0.05 }); return; }
  const n = Math.floor(h / 0.62), top = y + h / 2 - 0.55, left = x + w / 2 - 0.45;
  for (let i = 0; i < n; i++) { let u = J.r() < 0.18 ? w * 0.14 : 0, end = w * (0.35 + J.r() * 0.5); if (i === 1 || J.r() < 0.12) continue; while (u < end) { const l = Math.min(end - u, 0.3 + J.r() * 1.3); (J.r() < 0.12 ? J.A : L).box(left - u - l / 2, top - i * 0.6, z - 0.06, l, 0.26, 0.04, i === 0 || J.r() < 0.2 ? f : dim, { ch: 0 }); u += l + 0.26; } }
  J.B.box(left - w * 0.1, y - h / 2 + 0.55, z - 0.07, 0.42, 0.34, 0.04, f, { ch: 0 });
}
const keys = (K, x, y, z, nx, nz, dx, dz, f, alt, rx = 0) => { K.push(x, y, z, rx, 0, 0); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) K.box((i - (nx - 1) / 2) * dx, 0.2, (j - (nz - 1) / 2) * dz, dx * 0.78, 0.36, dz * 0.76, alt(i, j) || f, { ch: 0.06 }); K.pop(); };
// a tag on a string: which day
function tag(J, x, y, z, len, word, hex = '#a83226') { const { K } = J; K.rod([x, y, z], [x + 0.15, y - len, z - 0.12], 0.05, cloth('#d8cdb0')); K.push(x + 0.15, y - len - 0.85, z - 0.16, 0.06, 0, (J.r() - 0.5) * 0.3); K.box(0, 0, 0, 2.7, 1.75, 0.1, cloth('#e6d9b8', { paint: 0.5 }), { ch: 0.02 }); K.disc(0, 0.62, -0.06, 0.16, dark, { n: 6, th: 0.05 }); K.text(word, 0, -0.16, -0.08, 0.2, paint(hex, { paint: 0 })); K.pop(); }

const M = {
  // ---------------------------------------------------------------- a steel shelf: a day of the week, and a view of the others
  android_rack(J) {
    const { K, L } = J, p = paint(J.pick(['#5a646e', '#62665a', '#6a5a4e'])), d = dark;
    K.box(0, 0.55, 0.3, 15.4, 1.1, 14.4, d, { ch: 0.14 }); K.box(0, 1.65, 0.3, 14.8, 1.2, 13.8, p, { ch: 0.18 }); K.box(0, 1.65, -6.72, 13.6, 0.78, 0.2, haz(), { ch: 0.03 }); K.box(0, 2.32, 0.2, 11.6, 0.2, 10.6, metal('#4d5258', { pat: [PAT.plate, 0, 0, 0] }), { ch: 0.02 });
    for (const a of [-1, 1]) for (const b of [-1, 1]) { K.box(a * 6.95, 9.1, 0.3 + b * 6.25, 1.1, 13.8, 1.1, p, { ch: 0.14 }); for (let i = 0; i < 5; i++) K.disc(a * 6.95, 4 + i * 2.5, 0.3 + b * 6.25 - 0.58, 0.2, d, { n: 6, th: 0.06 }); }
    K.box(0, 9.1, 6.7, 12.9, 13.4, 0.4, withPat(p, [PAT.perf, 20, 1.5, 0]), { ch: 0.05 }); K.box(0, 13.4, 6.4, 12.9, 0.7, 0.5, p); K.box(0, 5.6, 6.4, 12.9, 0.7, 0.5, p);
    K.box(0, 15.55, 0.3, 15, 0.9, 13.9, p, { ch: 0.14 }); K.box(0, 14.95, -5.5, 9.4, 0.5, 1.3, metal('#c9ced4')); L.box(0, 14.62, -5.5, 8.6, 0.22, 0.8, glow('#dfeeff'), { ch: 0.03 });
    for (const a of [-1, 1]) { K.rod([a * 6.95, 3, -5.6], [a * 6.95, 14.6, 6], 0.24, metal('#747a82')); K.rod([a * 6.95, 14.6, -5.6], [a * 6.95, 3, 6], 0.24, metal('#747a82')); }
    K.box(0, 2.85, 0, 6, 1.1, 6, p, { ch: 0.3 }); collar(J, 0, 5.12, 0, { h: 1.9, r: 2.05 });
    J.cable([[5.4, 14.9, 6], [5.5, 10, 5.9], [5.1, 6.2, 5.6], [3.6, 3.6, 4.4], [1.4, 3.9, 2.4]], 0.42); loom(J, [-4.6, 6, 6.2], [-0.7, 4.3, 2.1], 3, { sy: 2 });
    K.box(-4.7, 1.72, -6.86, 2.8, 0.86, 0.1, paint('#e8e2d0'), { ch: 0.02 }); J.say('R-' + (10 + J.seed % 89), -4.7, 1.72, -6.95, 2.5, '#2a2c30', { px: 0.14 });
    if (J.occ) tag(J, 3.6, 4.6, -2.4, 1.0, DAY[J.seed % 7]);
  },

  // ---------------------------------------------------------------- a computer: the box, the tube, and what does its thinking
  cortex_terminal(J) {
    const { K, L } = J, hue = J.pick(['#c9bf9f', '#7f9b9c', '#a7adb2', '#8b7f6a']), b = paint(hue), d = paint(shadeHex(hue, 0.62)), k = dark;
    K.box(0, 0.5, 0.5, 14.2, 1, 12.8, k); K.box(0, 4.75, 0.5, 15.2, 7.6, 13.4, b, { ch: 0.24 }); K.box(0, 4.9, -6.2, 13.6, 6.4, 0.5, d, { ch: 0.08 });
    for (let i = 0; i < 2; i++) { K.box(-3.6, 6.7 - i * 1.7, -6.5, 5.2, 1.25, 0.3, k, { ch: 0.05 }); K.box(-3.6, 6.7 - i * 1.7, -6.68, 4.2, 0.26, 0.1, paint('#0c0d0f')); K.box(-1.6, 6.25 - i * 1.7, -6.7, 0.7, 0.3, 0.12, b); (i ? J.B : J.A).box(-5.7, 6.25 - i * 1.7, -6.7, 0.36, 0.24, 0.1, glow('#ff5a3c'), { ch: 0 }); }
    K.box(-3.6, 2.9, -6.5, 5.2, 1.4, 0.2, withPat(d, [PAT.vent, 4, 0.86, 5.2 * 16 * 4096 + 1.4 * 16]), { ch: 0.03 });
    K.box(3.6, 4.9, -6.5, 4.8, 5.4, 0.2, withPat(k, [PAT.perf, 3.4, 0.62, 0]), { ch: 0.05 }); J.mark(J.pick(['atom', 'waves', 'null', 'eye']), 3.6, 5, -6.68, 2.6, '#2a2d32', { ink: hue, ink2: '#e8743a' });
    K.box(0, 8.95, -0.1, 15.8, 0.8, 14.8, k, { ch: 0.14 });
    // the tube
    J.push(-3.75, 0, 1.2, 0, 0.12, 0); K.box(0, 9.8, 0, 5, 0.9, 5, d); K.box(0, 13.1, 0, 7.3, 6.2, 6.4, b, { ch: 0.3 }); K.box(0, 13.1, 3.8, 5.4, 4.6, 2, d, { ch: 0.3 }); K.box(0, 13.35, -3.3, 6.5, 5.0, 0.36, d, { ch: 0.12 }); screen(J, 0, 13.45, -3.52, 5.7, 4.3);
    for (let i = 0; i < 3; i++) K.disc(-2.3 + i * 0.8, 10.45, -3.36, 0.24, k, { n: 6 }); L.box(2.6, 10.45, -3.4, 0.4, 0.26, 0.1, glow('#74ffa8'), { ch: 0 }); J.pop();
    keys(K, -3.5, 9.45, -5.1, 11, 4, 0.7, 0.74, paint('#efe8d4'), (i, j) => (j === 3 && i > 2 && i < 8 ? paint('#d8cfb6') : i === 10 || i === 0 ? paint(shadeHex(hue, 0.8)) : i === 9 && j === 0 ? paint('#c8452e') : null), 0.1); K.box(-3.5, 9.42, -5.1, 8.5, 0.5, 3.7, d, { r: [0.1, 0, 0], ch: 0.12 });
    // what does the thinking
    K.box(4.32, 9.55, -0.3, 6.2, 0.7, 6.2, metal('#6f767e'), { ch: 0.2 }); collar(J, 4.32, 10.56, -0.32, { r: 1.95, h: 1.0, flare: 1.15, jaw: '#b8bec6', led: '#74ffa8' });
    loom(J, [0.2, 11.4, 4.4], [3.9, 10, 1.7], 5, { sy: 1.6, w: 1 }); loom(J, [7.2, 9.4, 5.6], [4.9, 10, 1.7], 3, { w: 0.8 }); for (let i = 0; i < 5; i++) J.cable([[7.62, 8.4, 3 - i * 0.7], [8.1, 5.4, 3 - i * 0.7], [7.6, 2.2, 3.4 - i * 0.7]], 0.2, WIRE[i]);
  },

  // ---------------------------------------------------------------- a rack that is rented by the hour
  cortex_server(J) {
    const { K, L, A, B } = J, c = J.pick(['#5ad8ff', '#b98cff', '#7dff9a', '#ff9a4a']), p = paint('#33373e'), k = paint('#1b1d21');
    K.box(0, 0.45, 0, 15.4, 0.9, 14.8, k); for (const a of [-1, 1]) { K.box(a * 6.9, 8.3, 0, 1.5, 14.9, 14.4, p, { ch: 0.16 }); K.box(a * 7.62, 8.3, 0, 0.12, 12, 11, withPat(p, [PAT.perf, 20, 1.1, 0])); K.box(a * 6.9, 8.3, -7.28, 0.9, 14, 0.16, metal('#5d636b'), { ch: 0.02 }); for (let i = 0; i < 9; i++) K.disc(a * 6.9, 1.8 + i * 1.62, -7.4, 0.17, k, { n: 6, th: 0.05 }); }
    K.box(0, 15.6, 0, 15.4, 0.9, 14.6, p, { ch: 0.14 }); K.box(0, 8.3, 6.6, 12.4, 14.6, 0.7, k);
    // above: the fans
    K.box(0, 13.95, -0.4, 12.2, 2.5, 13, paint('#23262b'), { ch: 0.1 }); for (const a of [-1, 1]) { K.disc(a * 3.1, 13.95, -6.98, 1.16, paint('#0b0c0e'), { n: 12, th: 0.1 }); K.ring(a * 3.1, 13.95, -7.05, 1.2, 0.14, metal(), { r: [Math.PI / 2, 0, 0] }); J.turn([a * 3.1, 13.95, -7.02], 'z', a * 9, (q) => { for (let i = 0; i < 5; i++) { q.push(0, 0, 0, 0, 0, i * TAU / 5); q.box(0, 0.56, 0, 0.5, 0.95, 0.08, metal('#878e96'), { ch: 0.02 }); q.pop(); } q.disc(0, 0, -0.06, 0.32, dark, { n: 8 }); }); }
    J.say('CTX', 0, 13.95, -7.0, 1.3, c, { lit: true, px: 0.13 });
    // below: the trays
    for (let i = 0; i < 2; i++) { const y = 1.75 + i * 1.55; K.box(0, y, -0.5, 12.2, 1.36, 12.9, paint('#2b2e34'), { ch: 0.07 }); K.box(-2.2, y, -7.0, 6.2, 0.9, 0.12, withPat(paint('#15171a'), [PAT.vent, 3, 0.94, 6.2 * 16 * 4096 + 0.9 * 16]), { ch: 0 }); for (const a of [2.2, 5.3]) K.box(a, y, -7.1, 0.3, 0.9, 0.4, metal()); for (let q = 0; q < 6; q++) (J.r() < 0.4 ? A : J.r() < 0.5 ? B : L).box(2.8 + (q % 3) * 0.72, y + (q < 3 ? 0.24 : -0.24), -7.02, 0.32, 0.2, 0.1, glow(J.r() < 0.2 ? '#ffb03a' : c), { ch: 0 }); }
    // the sides: lights that count
    for (const a of [-1, 1]) { K.box(a * 5.9, 8.4, 0.4, 0.6, 7.8, 11.6, paint('#23262b')); for (let y = 0; y < 11; y++) for (let z = 0; z < 3; z++) { const v = J.r(); if (v < 0.78) (v < 0.24 ? A : v < 0.48 ? B : L).box(a * 5.55, 5.1 + y * 0.66, -4.9 + z * 0.9, 0.1, 0.3, 0.5, glow(v < 0.07 ? '#ff5a3c' : c), { ch: 0 }); } }
    K.box(0, 4.2, 0, 11.4, 0.4, 12, metal('#4d5258', { pat: [PAT.plate, 0, 0, 0] }), { ch: 0.03 }); collar(J, 0, 4.8, -0.8, { r: 1.9, h: 0.6, flare: 1.1, jaw: '#3b4047', led: c });
    for (const a of [-1, 1]) loom(J, [a * 5.4, 9.4, 3.6], [a * 1.0, 4.9, 1.2], 6, { sy: 5, w: 1.4, sag: 0.4 }); J.cable([[0, 12.6, 5], [0.4, 10, 5.4], [0, 7.6, 4.4], [0, 5.2, 1.6]], 0.6);
    J.mark('null', -5.0, 13.95, -6.98, 1.3, '#23262b', { ink: c });
  },

  // ---------------------------------------------------------------- the lamp at the top of a post
  head_lamp(J) {
    const { K, L } = J, i = paint(J.pick(['#26302c', '#2b2d31', '#3a2c24']), { gloss: 0.4 }), w = glow('#ffd99a'); J.h = 20;
    K.lathe([[0, 1.5], [0.7, 1.9], [1.3, 1.5], [2.4, 1.3], [3.2, 2.2], [4.0, 4.2], [4.6, 5.0], [5.0, 5.0]].reverse(), i, { cap: true }); K.ring(0, 1.0, 0, 1.75, 0.24, brass); K.ring(0, 4.7, 0, 5.0, 0.2, brass);
    collar(J, 0, 5.44, 0, { r: 2.1, h: 0.9, flare: 1.4, jaw: '#4a4e52', led: '#ffd99a' });
    for (const a of [-1, 1]) for (const b of [-1, 1]) { K.rod([a * 3.5, 5, b * 3.5], [a * 4.3, 15.6, b * 4.3], 0.3, i, { seg: 4 }); K.ball(a * 4.3, 15.9, b * 4.3, 0.45, brass); }
    for (const [a, b] of [[0, 1], [1, 0], [-1, 0]]) K.rod([a * 4.25 - b * 4.2, 11.4, b * 4.2 - a * 4.2], [a * 4.25 + b * 4.2, 11.4, b * 4.2 + a * 4.2], 0.14, i, { seg: 4 });
    K.lathe([[21, 0.2], [20.4, 0.5], [19.4, 0.5], [19, 1.6], [17.4, 3.9], [16.1, 5.9], [15.5, 6.0]], i, { bot: metal('#d8d2c0'), seg: 8 }); K.ball(0, 21.2, 0, 0.55, brass); K.ring(0, 15.75, 0, 5.95, 0.2, brass);
    L.lathe([[15.5, 4.2], [15.1, 3.9]], w, { cap: true }); for (const a of [-1, 1]) { K.box(a * 3.4, 14.7, 3.4, 0.9, 0.9, 0.9, brass); L.rod([a * 3.4, 14.4, 3.4], [a * 3.4, 9.6, 3.4], 0.42, w); }
    J.cable([[0, 15.2, 4.2], [0.3, 12, 4.7], [0, 7.4, 4.1], [0, 5.2, 2]], 0.24);
  },

  // ---------------------------------------------------------------- straps on a wall
  head_harness(J) {
    const { K } = J, p = paint(J.pick(['#6b4a34', '#565b60', '#5c3a34'])), s = metal('#7d838a'), l = leather(J.pick(['#5a3420', '#3a2620', '#6e4526'])); K.box(0, 8.6, 7.55, 12.4, 14.6, 0.8, withPat(p, [PAT.rivet, 1.9, 0, 0]), { ch: 0.12 });
    K.box(0, 8.6, 7.05, 8.6, 10.4, 0.3, leather('#3b2a22', { pat: [PAT.quilt, 0, 0, 0] }), { ch: 0.1 }); for (const a of [-1, 1]) for (const b of [-1, 1]) K.disc(a * 5.3, 8.6 + b * 6.4, 7.05, 0.75, s, { n: 6, th: 0.4 });
    // the frame: a hoop on four struts
    const z = 3.4; for (const a of [-1, 1]) { K.box(a * 5.1, 8.7, z, 0.8, 9.8, 0.9, s, { ch: 0.12 }); for (const y of [4.4, 13]) K.rod([a * 5.1, y, z], [a * 4.8, y + (y < 8 ? -0.6 : 0.6), 7.2], 0.3, s); K.box(a * 5.1, 8.7, z - 0.55, 0.5, 2.2, 0.3, p); } K.box(0, 13.7, z, 10.9, 0.8, 0.9, s, { ch: 0.12 }); K.box(0, 3.9, z + 0.4, 10.9, 0.9, 1.3, s, { ch: 0.12 });
    collar(J, 0, 4.8, 3.84, { r: 1.85, h: 0.7, flare: 1.1, jaw: '#5d636b', led: '#ff6a4a' });
    const up = [0, 0, -1], w = [1.25, 0.3], buckle = (x, y, zz, r = 0) => { K.push(x, y, zz, 0, 0, r); K.box(0, 0.62, 0, 1.4, 0.2, 0.2, brass, { ch: 0.03 }); K.box(0, -0.62, 0, 1.4, 0.2, 0.2, brass, { ch: 0.03 }); for (const a of [-0.62, 0.62]) K.box(a, 0, 0, 0.2, 1.4, 0.2, brass, { ch: 0.03 }); K.box(-0.2, 0, -0.06, 0.8, 0.14, 0.14, brass, { ch: 0.02 }); K.pop(); };
    if (J.occ) {
      K.chain([[-5.1, 12.2, z], [-4.5, 12.1, 0.9], [-3.9, 12.0, -0.4], [3.9, 12.0, -0.4], [4.5, 12.1, 0.9], [5.1, 12.2, z]], w, l, { n: 9, up }); buckle(3.0, 12.0, -0.68);
      K.chain([[-5.1, 6.6, z], [-4.4, 5.4, 1.2], [-3.2, 4.75, 0.1], [3.2, 4.75, 0.1], [4.4, 5.4, 1.2], [5.1, 6.6, z]], w, l, { n: 9, up }); buckle(-2.6, 4.75, -0.2);
    } else for (const [x, y, a] of [[-5.1, 12.2, -0.2], [5.1, 12.2, 0.16], [-5.1, 6.6, -0.1], [5.1, 6.6, 0.22]]) { K.chain([[x, y, z - 0.4], [x + a * 2, y - 0.9, z - 1.6], [x + a * 4, y - 3.2, z - 1.7], [x + a * 5, y - 5, z - 1.5]], w, l, { n: 4, up }); if (x > 0) buckle(x + a * 5, y - 5, z - 1.7); }
    warning(K, J.S, 0, 2.0, 7.08, 1.6); J.cable([[3.8, 15.6, 7], [4.1, 11, 6.6], [3, 7, 6.2], [0.9, 5, 5.4]], 0.28);
  },

  // ---------------------------------------------------------------- an exhibit
  head_plinth(J) {
    const { K, L } = J, m = fin(J.pick(['#e4ded2', '#cfc9c2', '#3c3f45']), { k: KIND.porc, gloss: 0.5 }), v = cloth(J.pick(['#6e1f2c', '#1f3a5e', '#2a4a36']), { pat: [PAT.quilt, 0, 0, 0] });
    for (const [y, h, w] of [[0.6, 1.2, 13.4], [1.7, 1.0, 12.2], [2.5, 0.6, 11], [7.4, 9.4, 9.8], [12.35, 0.7, 11], [13.1, 0.8, 12.4]]) K.box(0, y, 0, w, h, w, m, { ch: 0.18 });
    for (const a of [-1, 1]) K.box(a * 3.7, 7.4, -4.98, 0.5, 8.6, 0.12, brass, { ch: 0.02 }); K.box(0, 13.85, 0, 8.4, 0.8, 8.4, v, { ch: 0.34 }); for (const a of [-1, 1]) for (const b of [-1, 1]) K.ball(a * 4.2, 13.9, b * 4.2, 0.4, brass);
    collar(J, 0, 14.72, 0, { r: 1.9, h: 0.6, flare: 1.2, hex: '#d8b45c', jaw: '#c39a4c', led: '#fff0c8' });
    // the card: the model, not the name
    K.push(0, 9.2, -5.1, -0.06, 0, 0); K.box(0, 0, 0, 6.2, 3.7, 0.24, brass, { ch: 0.1 }); K.box(0, 0, -0.14, 5.6, 3.1, 0.06, paint('#f2ead6', { paint: 0.5 }), { ch: 0 }); const nm = String(J.o.model || 'EXHIBIT').toUpperCase().slice(0, 10); J.K.text(nm, 0, 0.75, -0.19, Math.min(0.2, 5 / (nm.length * 4)), paint('#2a2620', { paint: 0 })); for (let i = 0; i < 4; i++) K.box((5 - 2.6 - J.r() * 2) * 0.12, 0.05 - i * 0.36, -0.18, 3 + J.r() * 1.7, 0.13, 0.02, paint('#6a6354', { paint: 0 }), { ch: 0 }); K.pop();
    K.box(0, 1.9, -6.6, 2.4, 0.9, 0.9, dark); L.box(0, 2.42, -6.6, 1.9, 0.14, 0.6, glow('#fff0c8'), { ch: 0 }); J.say('NO. ' + (100 + J.seed % 800), 0, 5.2, -5.0, 3.4, '#8a7a5a', { px: 0.2 });
  },

  // ---------------------------------------------------------------- a board that talks
  head_sign(J) {
    const { K, L, A, B } = J, [bg, ink, br] = J.pick([['#c8452e', '#fff3d6', 'burger'], ['#2f6f9a', '#fff3d6', 'fish'], ['#2f7a4a', '#fff0b8', 'leaf'], ['#d9a02a', '#3a2418', 'bread'], ['#7a3f8a', '#ffe9ff', 'ticket'], ['#1f4a5a', '#c8fff4', 'cup']]), f = paint(bg), word = J.pick([['OPEN', 'ALL', 'NIGHT'], ['COME', 'ON', 'IN'], ['HALF', 'PRICE', 'TODAY'], ['ASK', 'ME', 'ANYTHING'], ['HOT', 'FOOD', 'HERE'], ['WE', 'BUY', 'PARTS']]);
    for (const a of [-1, 1]) { K.box(a * 4.8, 0.5, 0, 2.2, 1, 11, dark, { ch: 0.2 }); K.box(a * 4.8, 2.6, 0, 1.2, 4, 1.4, metal('#6f757c')); } K.rod([-4.8, 2.2, 0], [4.8, 2.2, 0], 0.4, metal('#6f757c'));
    K.box(0, 8.7, 0, 14, 10.6, 1.9, paint(shadeHex(bg, 0.6)), { ch: 0.2 }); for (const q of [-1, 1]) { K.box(0, 8.7, q * 0.98, 12, 8.6, 0.2, f, { ch: 0.05 }); }
    // bulbs round the edge, chasing
    let n = 0; const bulb = (x, y) => { for (const q of [-1, 1]) (n % 2 ? A : B).box(x, y, q * 1.02, 0.5, 0.5, 0.36, glow('#ffe7a0'), { ch: 0.12 }); n++; }; for (let i = 0; i <= 10; i++) bulb(-6.5 + i * 1.3, 13.5); for (let i = 1; i <= 7; i++) bulb(6.5, 13.5 - i * 1.2); for (let i = 0; i <= 10; i++) bulb(6.5 - i * 1.3, 3.9); for (let i = 1; i <= 7; i++) bulb(-6.5, 3.9 + i * 1.2);
    for (const q of [0, Math.PI]) { K.push(0, 0, 0, 0, q, 0); J.S.shellHex = bg; J.S.P.a = '#f0b83a'; logo(K, J.S, br, 3.7, 9.4, -1.12, 3.4, { ink }); word.forEach((w, i) => K.text(w, -2.0, 11.2 - i * 2.1, -1.12, Math.min(0.32, 6.2 / (w.length * 4)), paint(ink, { paint: 0.3 }))); K.box(0, 5.2, -1.1, 9, 0.5, 0.06, paint(ink, { paint: 0.3 }), { ch: 0 }); K.pop(); }
    K.box(0, 14.3, 0, 6.6, 0.9, 3.4, metal('#8e959d')); collar(J, 0, 15.36, -0.32, { r: 1.95, h: 0.9, jaw: bg, led: '#ffe7a0' }); J.cable([[0, 14.8, 1.6], [1.6, 14, 2], [3.4, 12, 1.6], [3.4, 6, 1.4], [4.6, 1.2, 1.6]], 0.22); void L; void br;
  },

  // ---------------------------------------------------------------- it remembers who went by
  head_turnstile(J) {
    const { K, L } = J, p = paint(J.pick(['#5a636c', '#3f5a6a', '#6a6f64'])), s = metal('#aab0b7', { gloss: 0.6 }); K.box(0, 0.4, 0, 9.6, 0.8, 9.6, dark, { ch: 0.2 }); for (const a of [-1, 1]) for (const b of [-1, 1]) K.disc(a * 4.1, 0.86, b * 4.1, 0.36, metal(), { r: [-Math.PI / 2, 0, 0], n: 6 });
    K.lathe([[14.0, 3.0], [13.2, 3.5], [12.6, 3.5], [3.4, 3.5], [2.6, 4.1], [0.8, 4.4]], p, { sq: 0.6, top: dark }); K.lathe([[4.9, 3.66], [3.6, 3.66]], haz('#e0a81e', 1.8), { sq: 0.6 }); K.lathe([[13.0, 3.62], [12.3, 3.62]], s, { sq: 0.6 });
    // the reader: a slot, an arrow
    K.push(0, 9.6, -3.5, -0.16, 0, 0); K.box(0, 0, -0.3, 4.6, 5.0, 0.8, dark, { ch: 0.18 }); K.box(0, -1.5, -0.74, 3.2, 0.36, 0.1, paint('#08090a')); K.box(0, -1.05, -0.74, 3.4, 0.14, 0.12, s, { ch: 0 }); K.box(0, 0.9, -0.72, 3.5, 2.1, 0.1, glass()); K.pop();
    J.push(0, 9.6, -3.5, -0.16, 0, 0); L.bits(J.occ ? ['...#....', '...##...', '#######.', '########', '#######.', '...##...', '...#....'] : ['#.....#', '.#...#.', '..#.#..', '...#...', '..#.#..', '.#...#.', '#.....#'], 0, 0.9, -0.8, 0.22, { '#': glow(J.occ ? '#6dff9a' : '#ff5a3c') }); J.pop();
    // three arms on its side
    J.ram([3.4, 11.2, 0], 0, TAU / 3, (q) => { q.lathe([[1.8, 1.2], [1.2, 1.9], [0, 2.1]], s, { cap: true }); for (let i = 0; i < 3; i++) { q.push(0, 1.0, 0, 0, i * TAU / 3 + 0.4, 0); q.rod([0, 0, -1], [0, 1.4, -8.4], 0.42, s); q.ball(0, 1.45, -8.6, 0.52, rubber()); q.pop(); } }); J.moves[J.moves.length - 1].tilt = -Math.PI / 2 + 0.35;
    K.box(0, 14.2, 0, 5.4, 0.7, 5.4, s, { ch: 0.2 }); collar(J, 0, 15.68, 0, { r: 1.95, h: 1.2, jaw: '#4a5058' }); for (const a of [-1, 1]) { K.box(a * 2.9, 6.4, -3.3, 0.7, 1.2, 0.5, dark); L.box(a * 2.9, 6.4, -3.6, 0.42, 0.8, 0.12, glow(a < 0 ? '#ff5a3c' : '#6dff9a', J.occ === a > 0 ? 1 : 0.2), { ch: 0 }); }
    J.say('GATE', 0, 2.0, -4.5, 3.2, '#e8e2d0', { px: 0.22 });
  },

  // ---------------------------------------------------------------- a vending machine that has to be polite
  head_vendor(J) {
    const { K, L } = J, [c, t, word] = J.pick([['#a8242e', '#f4ead2', 'COLA'], ['#2a5f8e', '#f4ead2', 'SODA'], ['#2f7a52', '#fff0b8', 'LIME'], ['#c8702a', '#fff3d6', 'SNACK']]), p = paint(c), d = paint(shadeHex(c, 0.6)), cr = paint(t);
    K.box(0, 0.4, 0.3, 13.6, 0.8, 12.2, dark); K.box(0, 7.4, 0.3, 14.8, 13.4, 13, p, { ch: 0.32 }); K.box(0, 7.4, 6.9, 13, 12, 0.3, d); for (const a of [-1, 1]) { K.box(a * 7.44, 8, 0.3, 0.12, 2.2, 13, cr, { ch: 0 }); K.box(a * 7.44, 6.2, 0.3, 0.12, 0.7, 13, cr, { ch: 0 }); }
    // the window: four rows of what it sells
    K.box(2.2, 8.3, -6.3, 9, 9.2, 0.3, dark, { ch: 0.06 }); K.box(2.2, 8.3, -6.36, 8.4, 8.6, 0.3, paint('#14100e')); L.box(2.2, 12.3, -6.6, 8, 0.24, 0.2, glow('#fff1d0'), { ch: 0 });
    const cans = ['#d8362e', '#f0b52c', '#2f86c8', '#58a845', '#e8743a', '#efe6d2', '#7a3f9a', '#4ac8c0']; for (let j = 0; j < 4; j++) { K.box(2.2, 4.35 + j * 2.05, -6.7, 8.4, 0.18, 0.7, metal()); for (let i = 0; i < 6; i++) { if (J.r() < 0.12) continue; const h = cans[(i * 3 + j * 5 + J.seed) % cans.length], x = 5.6 - i * 1.36; K.lathe([[1.42, 0.34], [1.3, 0.44], [0.12, 0.44], [0, 0.36]].map(([y, r]) => [4.46 + j * 2.05 + y, r, r, x, -6.84]), paint(h), { top: metal(), c: 0.5 }); K.box(x, 5.1 + j * 2.05, -7.3, 0.7, 0.34, 0.05, cr, { ch: 0 }); } }
    // the side: coins, buttons, what it costs
    K.box(-5.0, 8.6, -6.4, 3.8, 8.6, 0.3, d, { ch: 0.06 }); K.box(-5.0, 11.7, -6.64, 2.8, 1.5, 0.16, glass()); J.say('3.00', -5.0, 11.7, -6.78, 2.3, '#ffb03a', { lit: true, px: 0.15 }); for (let i = 0; i < 8; i++) (i === J.seed % 8 ? J.A : L).box(-4.3 - (i % 2) * 1.4, 9.9 - Math.floor(i / 2) * 0.9, -6.7, 0.95, 0.52, 0.3, glow(cans[i], 0.75), { ch: 0.08 }); K.box(-5.0, 5.9, -6.64, 1.5, 0.9, 0.2, brass, { ch: 0.05 }); K.box(-5.0, 5.9, -6.78, 0.2, 0.62, 0.08, paint('#08090a'), { ch: 0 }); K.disc(-5.0, 4.85, -6.6, 0.42, metal(), { n: 8 });
    K.box(1.2, 2.2, -6.3, 7.6, 2.0, 0.5, dark, { ch: 0.1 }); K.box(1.2, 2.3, -6.62, 6.4, 1.3, 0.2, rubber('#0f1012'), { ch: 0.04, r: [0.12, 0, 0] });
    // what it is called, and who says so
    K.box(0, 13.6, -6.4, 14, 1.5, 0.7, cr, { ch: 0.14 }); J.say(word, 0, 13.6, -6.8, 5.4, c, { px: 0.26 }); for (const a of [-1, 1]) (a < 0 ? J.A : J.B).box(a * 5.4, 13.6, -6.82, 1.4, 0.5, 0.16, glow('#ffe7a0'), { ch: 0.05 });
    K.box(0, 14.5, 0, 8.2, 0.8, 8.2, metal('#c9ced4'), { ch: 0.2 }); collar(J, 0, 15.68, -0.64, { r: 1.95, h: 0.9, jaw: c, led: '#ffe7a0' });
  },

  // ---------------------------------------------------------------- a songbox: it is the voice they are paying for
  head_jukebox(J) {
    const { K, L, A, B } = J, wd = wood(J.pick(['#6a3a20', '#4a2a1c', '#7a4a24'])), g = brass, tube = J.pick([['#ff7a2a', '#ffd23a', '#ff3a6a'], ['#3ad0ff', '#8a6aff', '#ff5ac8'], ['#6dff9a', '#ffe13a', '#ff6a2a']]);
    K.box(0, 0.5, 0.4, 13.4, 1, 11.4, dark); K.box(0, 6.3, 0.6, 14.4, 10.6, 11.6, wd, { ch: 0.4 }); K.box(0, 12.5, 0.9, 12.6, 2.2, 10.6, wd, { ch: 0.6 }); K.box(0, 13.8, 0.9, 9.4, 0.8, 8.6, wd, { ch: 0.4 });
    // an arch of lit tubes up each side and over
    const arch = (R, h, y0, z) => { const P = []; P.push([-R, y0, z], [-R, y0 + 3, z], [-R, h - R * 0.62, z]); for (let i = 1; i < 8; i++) { const a = Math.PI - i / 8 * Math.PI; P.push([Math.cos(a) * R, h - R * 0.62 + Math.sin(a) * R * 0.62, z]); } P.push([R, h - R * 0.62, z], [R, y0 + 3, z], [R, y0, z]); return P; };
    [[6.5, 13.6, 0], [5.4, 12.7, 1]].forEach(([R, h, i]) => { const P = arch(R, h, 1.4, -5.6 - i * 0.15), q = i ? A : L; q.tube(P, 0.46, (t) => glow(tube[Math.floor(Math.abs(t - 0.5) * 5.9 + i) % 3]), { seg: 8 }); K.tube(arch(R + 0.55, h + 0.5, 1.2, -5.5), 0.16, g, { seg: 4 }); });
    // the window: the record, the arm; the cards; the keys; the grille
    K.disc(0, 9.6, -5.36, 3.9, paint('#1a1210'), { n: 14, th: 0.3 }); J.turn([0, 9.7, -5.6], 'z', 1.6, (q) => { q.disc(0, 0, 0, 2.9, paint('#0c0c0e', { gloss: 0.8, pat: [PAT.rib, 0.5, 0.3, 0] }), { n: 16, th: 0.16 }); q.disc(0, 0, -0.12, 1.05, paint(tube[2]), { n: 12, th: 0.06 }); q.box(0.4, 0.4, -0.17, 0.7, 0.2, 0.03, paint('#f4ead2'), { ch: 0 }); q.disc(0, 0, -0.18, 0.16, metal(), { n: 6, th: 0.06 }); }); K.rod([3.3, 12, -5.9], [1.5, 9.4, -6.0], 0.16, g); K.ball(3.3, 12, -5.9, 0.4, g);
    for (let i = 0; i < 10; i++) K.box(3.4 - (i % 5) * 1.7, 6.3 - Math.floor(i / 5) * 0.72, -5.5, 1.5, 0.52, 0.12, paint(i % 3 ? '#f4ead2' : '#f2c9b0'), { ch: 0 }); for (let i = 0; i < 9; i++) (i === J.seed % 9 ? B : L).box(3.6 - i * 0.9, 4.85, -5.62, 0.62, 0.42, 0.3, glow(i % 2 ? '#ffe9c0' : '#ff9a6a', 0.8), { ch: 0.06 });
    K.box(0, 2.7, -5.45, 8.4, 2.9, 0.3, paint('#2a1a14')); for (let i = 0; i < 9; i++) K.box(3.8 - i * 0.95, 2.7, -5.68, 0.26, 2.9 - Math.abs(i - 4) * 0.28, 0.24, g, { ch: 0.05 }); K.ball(0, 2.7, -5.9, 0.9, metal('#c03a34')); K.box(-5.9, 6.8, -5.6, 0.9, 1.3, 0.3, g); K.box(-5.9, 6.8, -5.78, 0.16, 0.7, 0.06, paint('#08090a'), { ch: 0 });
    collar(J, 0, 15.04, -0.32, { r: 1.95, h: 0.8, hex: '#d8b45c', jaw: '#6a3a20', led: tube[1] }); J.mark('note', 5.6, 3.0, -5.3, 1.3, '#6a3a20', { ink: '#e8c878' });
  },

  // ---------------------------------------------------------------- the crows worked it out in a week
  head_scarecrow(J) {
    const { K } = J, w = wood('#7a6248', { gloss: 0.1 }), [c, c2] = J.pick([['#5a4a6a', '#a89a6a'], ['#6a3a2e', '#c8a86a'], ['#3f5a4a', '#b8b08a'], ['#4a5a78', '#c8b89a']]), ct = cloth(c, { pat: [PAT.plaid, 3, 0, packed(c2)] }), st = fin('#c8a24a', { k: KIND.hair, gloss: 0.08, pat: [PAT.strand, 3, 0.6, 0] }); J.h = 17;
    const straw = (x, y, z, dx, dy, dz, n = 7, l = 2) => { for (let i = 0; i < n; i++) { const a = J.r() - 0.5, b = J.r() - 0.5, e = J.r() - 0.5, q = l * (0.6 + J.r() * 0.6); K.rod([x + a * 0.9, y + b * 0.9, z + e * 0.9], [x + a * 1.4 + (dx + a * 0.8) * q, y + b * 1.4 + (dy + b * 0.8) * q, z + e * 1.4 + (dz + e * 0.8) * q], 0.12, st, { seg: 4 }); } };
    K.rod([0, 0, 0.6], [0, 15.6, 0.6], 0.8, w); K.rod([-11.5, 12.7, 0.6], [11.5, 12.9, 0.6], 0.55, w); for (let i = 0; i < 4; i++) K.box((J.r() - 0.5) * 3, 0.35, (J.r() - 0.5) * 3, 2.2, 0.8, 2, paint('#5a4632', { paint: 1 }), { r: [0, J.r() * 3, 0] });
    K.lathe([[14.2, 2.4, 1.9], [13.4, 4.4, 2.3], [11, 4.3, 2.5], [8.4, 3.9, 2.4], [6.4, 4.4, 2.8], [3.4, 5.4, 3.4]], ct, { sq: 0.5, hole: (u, v, i, j) => v > 0.72 && ((i * 7 + j * 3 + J.seed) % 5 === 0) }); K.lathe([[7.9, 4.15, 2.6], [7.1, 4.3, 2.7]], cloth('#8a7448', { pat: [PAT.weave, 0, 0, 0] }), { sq: 0.5 });
    for (const a of [-1, 1]) { K.push(a * 4, 12.7, 0.6, 0, 0, a * 1.5); K.lathe([[0.8, 2.2, 1.9], [-3.2, 1.9, 1.7], [-5.6, 2.1, 1.8]], ct, { sq: 0.4 }); K.pop(); straw(a * 9.4, 12.6, 0.6, a, -0.25, 0, 9, 1.8); K.box(a * 9.1, 12.6, 0.6, 0.7, 2.4, 2.2, cloth('#8a7448'), { ch: 0.1 }); }
    straw(0, 14.2, 0.2, 0, 0.35, -0.7, 9, 1.6); for (let i = 0; i < 6; i++) straw(Math.sin(i) * 4, 3.6, Math.cos(i * 1.7) * 2.4, 0, -1, 0, 3, 1.6); for (let i = 0; i < 3; i++) K.disc(0, 12.2 - i * 1.9, -2.42, 0.34, paint(c2), { n: 6 }); K.box(2.1, 10.2, -2.6, 1.9, 1.7, 0.1, cloth(c2, { pat: [PAT.dots, 1, 0, packed('#8a3a2e')] }), { ch: 0.02 }); K.box(-1.9, 6.0, -2.9, 1.7, 1.5, 0.1, cloth('#7a6a8a'), { ch: 0.02, r: [0.1, 0, 0.1] });
    collar(J, 0, 16.32, 0, { r: 1.7, h: 1.4, flare: 1.1, hex: '#8a7a5a', jaw: '#6a5238', led: '#ffb03a' }); K.ring(0, 15.0, 0.1, 2.0, 0.3, cloth('#c8b888')); K.ring(0, 14.6, 0.1, 2.1, 0.3, cloth('#b8a878'));
    if (J.seed % 3 !== 0) { const a = J.seed % 2 ? 1 : -1, b = paint('#17171c', { gloss: 0.3 }); K.push(a * 7.2, 14.7, 0.4, 0, a * 0.7 + 0.3, 0); K.ball(0, 0.9, 0, [0.9, 0.85, 1.4], b); K.ball(0, 1.95, -1.1, [0.62, 0.6, 0.66], b); K.box(0, 1.85, -1.95, 0.26, 0.3, 0.8, paint('#3a3630'), { t: [0.4, 1] }); K.box(0, 0.75, 1.9, 0.8, 0.24, 1.6, b, { r: [-0.25, 0, 0] }); for (const q of [-1, 1]) { K.box(q * 0.5, 2.06, -1.55, 0.14, 0.18, 0.14, paint('#e8c86a'), { ch: 0 }); K.rod([q * 0.3, 0.2, 0], [q * 0.3, -0.5, 0], 0.08, paint('#4a4238')); } K.pop(); }
  },

  // ---------------------------------------------------------------- it says who it is
  head_intercom(J) {
    const { K, L } = J, s = metal(J.pick(['#9aa1a8', '#b59a6a', '#6f767e']), { gloss: 0.5, pat: [PAT.brush, 1, 0, 0] }), d = dark; K.box(0, 8, 7.5, 13.4, 15.6, 0.9, s, { ch: 0.16 }); J.screws(0, 8, 6.98, 12, 14.2); K.box(0, 9.4, 7.0, 9.6, 10, 0.3, paint('#17181b'), { ch: 0.2 });
    for (const a of [-1, 1]) K.box(a * 5.05, 9.4, 6.4, 0.6, 10.2, 1.5, s, { ch: 0.1 }); K.box(0, 14.6, 6.0, 10.7, 0.7, 2.3, s, { ch: 0.14 }); K.box(0, 4.5, 5.6, 10.7, 0.8, 3, s, { ch: 0.14 }); L.box(0, 14.18, 5.6, 7, 0.16, 0.7, glow('#fff1d0'), { ch: 0 });
    collar(J, 0, 5.12, 3.84, { r: 1.75, h: 0.5, flare: 1.1, jaw: '#5d636b' }); K.box(0, 2.35, 6.9, 5.4, 2.7, 0.2, withPat(d, [PAT.perf, 3, 0.62, 0]), { ch: 0.05 });
    for (let i = 0; i < 3; i++) { K.box(-4.7, 3.3 - i * 0.95, 6.92, 2.6, 0.7, 0.14, paint('#f0e8d2', { paint: 0.4 }), { ch: 0 }); K.box(-4.9, 3.3 - i * 0.95, 6.82, 1.5, 0.16, 0.04, paint('#5a5448', { paint: 0 }), { ch: 0 }); K.disc(-3.1 + 0.1, 3.3 - i * 0.95, 6.8, 0.26, brass, { n: 6 }); } K.disc(4.6, 2.4, 6.8, 0.95, d, { n: 10 }); (J.occ ? L : J.A).box(4.6, 2.4, 6.62, 0.8, 0.8, 0.2, glow(J.occ ? '#7dffb0' : '#ff6a4a'), { ch: 0.2 });
    loom(J, [2.6, 10, 6.8], [0.7, 5.2, 5.4], 2, { w: 0.6 }); loom(J, [-2.6, 11, 6.8], [-0.7, 5.2, 5.4], 2, { w: 0.6 }); K.rod([5.6, 16, 7.4], [5.6, 14, 7.4], 0.4, metal());
  },

  // ---------------------------------------------------------------- where they stand to be full again
  charge_dock(J) {
    const { K, L } = J, p = paint('#4a5560'), c = '#6fe0ff'; K.box(0, 0.35, 0, 15.4, 0.7, 15.4, dark, { ch: 0.2 }); K.box(0, 0.72, -0.4, 13.4, 0.3, 12.6, rubber('#26282d', { pat: [PAT.plate, 0, 0, 0] }), { ch: 0.05 });
    for (const [x, z, w, d] of [[0, -7.0, 14, 0.8], [0, 7.0, 14, 0.8], [-7.0, 0, 0.8, 13.2], [7.0, 0, 0.8, 13.2]]) K.box(x, 0.74, z, w, 0.12, d, haz('#e0a81e', 1.6), { ch: 0.02 });
    for (const a of [-1, 1]) { const f = [['.###.', '#####', '#####', '#####', '.###.', '.###.', '.###.', '#####', '#####', '.###.']][0]; L.push(a * 2.6, 0.92, -0.4, Math.PI / 2, 0, 0); L.bits(f.map((r) => r.replace(/#/g, (q, i) => q)), 0, 0, 0, 0.62, { '#': glow(c, 0.55) }); L.pop(); K.box(a * 2.6, 0.86, -1.8, 1.5, 0.12, 1.5, metal('#c39a4c'), { ch: 0.03 }); K.box(a * 2.6, 0.86, 1.6, 1.3, 0.12, 1.3, metal('#c39a4c'), { ch: 0.03 }); }
    // the post behind them: a strip that fills, a lead on its hook
    K.box(0, 9.4, 7.0, 4.2, 17.4, 1.6, p, { ch: 0.3 }); K.box(0, 9.6, 6.14, 2.6, 15, 0.2, dark, { ch: 0.05 }); for (let i = 0; i < 9; i++) (i < 6 ? L : J.A).box(0, 3.4 + i * 1.5, 6.0, 1.5, 0.95, 0.12, glow(c, i < 6 ? 1 : 0.7), { ch: 0.04 }); K.box(0, 18.4, 6.6, 5.4, 1.6, 2.6, p, { ch: 0.4 }); J.mark('bolt', 0, 18.4, 5.26, 1.0, '#4a5560', { ink: '#ffe13a' });
    J.cable([[-2.4, 14.6, 6.6], [-3.6, 13, 6], [-4.1, 9.4, 5.9], [-3.2, 7.4, 5.9], [-2.5, 9.2, 5.8], [-2.6, 11.4, 5.7]], 0.3, '#e0702a'); K.box(-2.7, 12.2, 5.7, 1.0, 1.9, 1.0, rubber()); for (const a of [-1, 1]) K.rod([-2.7 + a * 0.25, 13.1, 5.7], [-2.7 + a * 0.25, 13.8, 5.7], 0.1, brass); J.h = 19;
  },

  // ---------------------------------------------------------------- how they are sold: a doll's box with somebody in it
  android_pod(J) {
    const { K, L, A } = J, o = J.o, [c, c2, br, word] = J.pick([['#8fb8c8', '#f4f0e6', 'heart', 'YOURS'], ['#d9a0ae', '#fff6ee', 'flower', 'AT HOME'], ['#c9c0a0', '#3a3f46', 'gear', 'WORKS'], ['#9a94c0', '#fff6ee', 'star', 'NEW'], ['#a8c8a0', '#fdf8ea', 'house', 'FOR LIFE']]), p = fin('#eef0f0', { k: KIND.porc, gloss: 0.6 }); J.h = 36; void o;
    K.lathe([[0.95, 7.2], [0.7, 7.6], [0, 7.7]], p, { top: metal('#c9ced4', { pat: [PAT.plate, 0, 0, 0] }), sides: 16 }); L.ring(0, 0.9, 0, 6.6, 0.24, glow('#fff4dc'));
    K.box(0, 17.6, 7.2, 13.6, 33.4, 0.6, fin(c, { k: KIND.paint, gloss: 0.4, pat: [PAT.bands, 2.2, 0.5, packed(shadeHex(c, 1.12))] }), { ch: 0.1 }); for (const a of [-1, 1]) { K.box(a * 7.0, 17.6, 6.4, 0.9, 33.8, 2.2, p, { ch: 0.24 }); L.box(a * 6.4, 17.6, 5.9, 0.36, 30, 0.36, glow('#fff4dc'), { ch: 0.05 }); }
    K.box(0, 34.4, 4.6, 15, 2.8, 6, p, { ch: 0.4 }); K.box(0, 34.4, 1.52, 12.8, 1.9, 0.14, paint(c), { ch: 0.05 }); J.say(word, 0, 34.4, 1.38, 9, c2, { px: 0.3 }); L.box(0, 32.92, 3.6, 10, 0.14, 2.4, glow('#fff4dc'), { ch: 0 }); J.mark(br, 5.5, 34.4, 1.4, 1.2, c, { ink: c2, ink2: c2 }); J.mark(br, -5.5, 34.4, 1.4, 1.2, c, { ink: c2, ink2: c2 });
    for (let i = 0; i < 7; i++) for (let j = 0; j < 3; j++) if ((i + j) % 2) J.mark(br, -4.4 + j * 4.4, 4.6 + i * 4.2, 6.84, 1.9, c, { ink: shadeHex(c, 0.86), ink2: shadeHex(c, 0.92) }); K.box(4.6, 2.4, -7.0, 2.8, 1.8, 0.14, paint('#fdf8ea', { paint: 0.4 }), { r: [-0.5, 0, 0], ch: 0.02 }); void A;
  },

  // ---------------------------------------------------------------- arms, by weight
  limb_bin(J) {
    const { K } = J, c = J.pick(['#7a5238', '#5d6a58', '#4f6270', '#8a6a2a']), p = paint(c, { pat: [PAT.rib, 2.4, 0.18, 0] }), f = paint(shadeHex(c, 0.72)), word = kindOf(J.o.items) || 'MIXED';
    K.box(0, 0.75, 0, 12.4, 0.8, 12.4, f); for (const a of [-1, 1]) K.box(a * 4.4, 0.4, 0, 2.4, 0.8, 13, dark); K.box(0, 1.5, 0, 12.8, 0.7, 12.8, metal('#5b5f64'));
    // four walls, wider at the mouth, and their rim
    for (const [ry, w] of [[0, 14.2], [Math.PI / 2, 14.2], [Math.PI, 14.2], [-Math.PI / 2, 14.2]]) { K.push(0, 0, 0, 0, ry, 0); K.box(0, 5.4, -6.75, w - 1, 7.6, 0.5, p, { r: [0.07, 0, 0], ch: 0.05 }); K.box(0, 9.4, -7.05, w + 0.7, 0.9, 1.0, f, { ch: 0.16 }); for (const a of [-1, 1]) K.box(a * 6.7, 5.3, -6.7, 0.9, 8.6, 0.9, f, { ch: 0.12, r: [0.07, 0, 0] }); K.pop(); }
    K.push(0, 6.1, -7.12, 0.07, 0, 0); K.box(0, 0, 0, 8.2, 2.7, 0.1, paint('#e6dcc2', { paint: 0.8 }), { ch: 0.02 }); K.text(word, 0, 0.1, -0.08, Math.min(0.44, 7.2 / (word.length * 4)), paint('#8a2a22', { paint: 0.5 })); K.pop(); K.box(0, 2.6, -6.7, 12.6, 0.9, 0.3, haz('#c89a24', 2), { ch: 0.03 });
    K.box(0, 2.2, 0, 11.6, 0.8, 11.6, paint('#241f1b', { paint: 1 })); bundle(J, 2.5, 3.1, 4.9, 9.4, 10);
  },

  // ---------------------------------------------------------------- a body on a rail
  body_stand(J) {
    const { K } = J, s = metal('#7f868d'), y = paint('#d0a02a'); K.box(0, 0.5, 0, 2.4, 1, 13.6, dark, { ch: 0.2 }); K.box(0, 0.5, 0, 12.6, 1, 2.4, dark, { ch: 0.2 }); for (const [a, b] of [[6, 0], [-6, 0], [0, 6.4], [0, -6.4]]) { K.disc(a, 0.4, b, 0.7, rubber(), { r: [0, a ? 0 : Math.PI / 2, 0], th: 0.7, n: 8 }); }
    // (hung so that whatever is still on it clears the floor)
    const it = (J.o.items || [])[0], g = it ? place(it) : null; let lift = 7.4, top = 20;
    if (g) { g.group.scale.setScalar(1 / U); g.group.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(g.group); lift = Math.max(7.4, 2.6 - b.min.y); top = Math.max(20, lift + g.size[1] / U + 2.2); g.group.position.set(0, lift, 0.2 - Math.max(0, b.max.z - 3.6)); J.add(g); }
    J.h = top + 1; const n = top - 1.6;
    K.rod([0, 1, 5.4], [0, top, 5.4], 0.62, s); K.lathe([[top + 0.6, 0.5], [top - 0.4, 1.0], [top - 1.2, 1.0]].map(([a, r]) => [a, r, r, 0, 5.4]), y, { cap: true }); K.rod([0, top - 0.8, 5.4], [0, top - 0.8, 0.4], 0.42, s); K.ring(0, 3.2, 5.4, 0.9, 0.3, y); K.ring(0, top * 0.6, 5.4, 0.9, 0.3, y);
    // the hook in its neck, the rest under its hips, a card
    K.tube([[0, top - 0.8, 0.4], [0, n, 0.7], [0, n - 0.6, 0.1], [0, n - 0.2, -0.6]], 0.26, s, { seg: 4 }); if (g) { K.rod([0, lift + 1.2, 5.4], [0, lift + 1.2, 2.6], 0.4, s); tag(J, 3.4, lift + 2, -3.4, 0.5, String(10 + J.seed % 89), '#2a2c30'); }
  },

  // ---------------------------------------------------------------- what was left when they had finished
  limb_heap(J) {
    const { K } = J, o = paint('#1c1a18', { gloss: 0.7, paint: 0.6 }); K.disc(0.6, 0.07, 0.4, [7.6, 6.6], o, { r: [-Math.PI / 2, 0, 0], n: 12, th: 0.1 }); const sc = ['#6a5a4c', '#8a8f94', '#5a4030', '#4d5660'];
    for (let i = 0; i < 12; i++) { const a = J.r() * TAU, d = 1.5 + J.r() * 5.6, x = Math.sin(a) * d, z = Math.cos(a) * d, v = J.r(), f = v < 0.5 ? paint(J.pick(sc)) : metal(J.pick(['#7a6a58', '#8a8f94'])); if (v < 0.35) K.box(x, 0.5 + J.r() * 1.4, z, 1.4 + J.r() * 3, 0.2 + J.r() * 0.5, 1 + J.r() * 2.2, f, { r: [J.r() - 0.5, J.r() * 6, J.r() - 0.5], ch: 0.05 }); else if (v < 0.6) K.lathe([[0.3, 0.9 + J.r()], [-0.3, 0.9 + J.r()]].map(([y, r]) => [y + 0.5, r, r, x, z]), f, { cap: true, sides: 10 }); else if (v < 0.8) K.rod([x, 0.4, z], [x + J.r() * 4 - 2, 0.5 + J.r() * 2.4, z + J.r() * 4 - 2], 0.22, f); else K.wires(x, 1.4, z, 3, 2); }
    heap(J, 0, 0.6, 0, 5.4, 4.6, 7, true); for (let i = 0; i < 5; i++) { const a = J.r() * TAU, d = 3 + J.r() * 4; K.box(Math.sin(a) * d, 0.2, Math.cos(a) * d, 0.4 + J.r() * 0.6, 0.3, 0.4 + J.r() * 0.6, metal(), { r: [0, J.r() * 3, 0], ch: 0.06 }); }
  },

  // ---------------------------------------------------------------- on the stations (their boxes are blocks: textures.js): over the
  // cradle two arms and a ring of light; on the desk a little one that turns, a bell, the list; over the press what comes down
  assembly_cradle(J) {
    const { K, L, A } = J, p = paint('#c98a2a'), s = metal('#a8afb6'), d = dark; J.h = 32; J.push(0, 16, 0);
    K.box(0, 0.3, 0, 14.4, 0.6, 14.4, metal('#5d656d', { pat: [PAT.plate, 0, 0, 0] }), { ch: 0.05 }); K.lathe([[1.6, 4.4], [0.6, 5.2]], s, { top: rubber(), sides: 12 }); L.ring(0, 1.7, 0, 4.3, 0.18, glow('#8fe8ff'));
    for (const a of [-1, 1]) { K.lathe([[2.2, 1.1], [1.6, 1.6], [0.6, 1.8]].map(([y, r]) => [y, r, r, a * 5.8, 5.0]), p, { cap: true }); K.rod([a * 5.8, 2, 5], [a * 6.3, 8.4, 4.4], 0.62, p); K.ball(a * 6.3, 8.6, 4.4, 0.95, d); K.rod([a * 6.3, 8.6, 4.4], [a * 3.6, 12, 0.6], 0.5, p); K.ball(a * 3.6, 12, 0.6, 0.75, d); K.rod([a * 3.6, 12, 0.6], [a * 2.2, 9, -0.6], 0.34, s); if (a > 0) { K.rod([2.2, 9, -0.6], [1.8, 7.7, -0.9], 0.2, brass); A.ball(1.74, 7.5, -0.95, 0.24, glow('#dff4ff')); } else for (const q of [-1, 1]) K.box(-2.1 + q * 0.42, 8.2, -0.8, 0.24, 1.8, 0.5, s, { r: [0, 0, q * 0.2] }); J.cable([[a * 6.6, 1, 5.6], [a * 7.4, 5, 5.8], [a * 6.9, 8.4, 5.2], [a * 5.2, 11.2, 2.6], [a * 3.7, 12.6, 1]], 0.26, a > 0 ? '#e0702a' : '#1d1f23'); }
    K.rod([0, 0.6, 7], [0, 15.4, 7], 0.55, s); K.box(0, 15.2, 3.4, 1.4, 0.9, 8, p); K.ring(0, 14.2, 0, 3.4, 0.5, p); L.ring(0, 13.8, 0, 3.4, 0.26, glow('#f4fbff')); J.pop();
  },
  android_desk(J) {
    const { K, L } = J, w = wood('#5a3a26'); J.push(0, 16, 0); K.box(0, 0.12, 0, 13, 0.24, 10, cloth('#2f4a3c'), { ch: 0.02 }); K.box(-4.2, 0.9, 0.4, 4.4, 1.3, 5.6, paint('#7a2f34'), { ch: 0.1 }); K.box(-4.2, 0.9, 0.2, 4.2, 1.0, 5.6, paint('#f0e8d4', { pat: [PAT.rib, 0.3, 0.2, 0] })); J.say('UNITS', -4.2, 1.58, 0.4, 3.4, '#f0e0b0', { px: 0.16, r: [Math.PI / 2, 0, 0] });
    K.lathe([[1.0, 1.7], [0.4, 2.0], [0.2, 2.0]].map(([y, r]) => [y, r, r, 3.6, 1.6]), w, { cap: true }); J.turn([3.6, 17.0, 1.6], 'y', 0.7, (q) => { const c = J.pick(['#d8d4c6', '#c98a2a', '#5a8aa8']), f = paint(c), g = paint(shadeHex(c, 0.6)); q.box(0, 0.9, 0, 0.5, 1.6, 0.6, g); q.box(0.42, 0.8, 0, 0.5, 1.5, 0.6, f); q.box(-0.42, 0.8, 0, 0.5, 1.5, 0.6, f); q.box(0, 2.4, 0, 1.7, 1.7, 1.0, f, { ch: 0.16 }); for (const a of [-1, 1]) q.box(a * 1.15, 2.3, 0, 0.5, 1.9, 0.6, f, { r: [0, 0, a * 0.12] }); q.box(0, 4.0, 0, 1.4, 1.3, 1.3, f, { ch: 0.2 }); q.box(0, 4.05, -0.66, 1.0, 0.7, 0.06, paint('#14181a'), { ch: 0 }); q.box(0.24, 4.1, -0.7, 0.2, 0.2, 0.04, glow('#8fe8ff'), { ch: 0 }); q.box(-0.24, 4.1, -0.7, 0.2, 0.2, 0.04, glow('#8fe8ff'), { ch: 0 }); });
    K.lathe([[1.1, 0.24], [0.9, 0.9], [0.3, 1.2], [0.2, 1.3]].map(([y, r]) => [y, r, r, 0.6, -3.4]), brass, { cap: true }); K.rod([-6, 0.2, 4], [-6, 5.4, 4], 0.24, brass); K.box(-6, 5.6, 2.6, 1.8, 0.9, 3.6, paint('#2f5a48'), { ch: 0.2 }); L.box(-6, 5.08, 2.6, 1.3, 0.12, 2.8, glow('#ffe7a8'), { ch: 0 }); K.box(4.4, 0.3, -3.4, 3, 0.1, 2.2, paint('#f4ead2', { paint: 0.4 }), { ch: 0, r: [0, 0.2, 0] }); J.pop(); J.h = 23;
  },
  recycler_press(J) {
    const { K, L, A } = J, p = paint('#8a4a28'), s = metal('#9aa1a8'), d = dark; J.h = 32; J.push(0, 16, 0); K.box(0, 0.3, 0, 14.6, 0.6, 14.6, metal('#4d5258', { pat: [PAT.plate, 0, 0, 0] }), { ch: 0.05 }); K.box(0, 1.1, 0, 9, 1.2, 9, metal('#5d5048'), { ch: 0.2 });
    for (const a of [-1, 1]) { K.box(a * 6.2, 7.6, 2.4, 1.8, 15, 3.4, p, { ch: 0.2 }); K.box(a * 6.2, 7.6, 0.62, 1.2, 12, 0.14, haz('#e0a81e', 2), { ch: 0.02 }); K.rod([a * 4.2, 1.6, 2.4], [a * 4.2, 14, 2.4], 0.5, s); } K.box(0, 14.8, 2.2, 14.4, 2.6, 4.4, p, { ch: 0.3 }); J.mark('recycle', 0, 14.9, -0.06, 2.1, '#8a4a28', { ink: '#f0d8a0' }); K.lathe([[17.6, 1.6], [16, 2.1]].map(([y, r]) => [y, r, r, 0, 2.4]), d, { cap: true });
    J.ram([0, 24, 0.8], -5.4, 0, (q) => { q.rod([0, 9, 1.2], [0, 0.8, 0.8], 1.3, s); q.box(0, 0, 0, 8.4, 1.8, 8, metal('#6b635c'), { ch: 0.24 }); for (let i = 0; i < 4; i++) q.box(-3 + i * 2, -1.1, 0, 1.2, 0.7, 7, metal('#4d4640')); }); for (const a of [-1, 1]) J.cable([[a * 1.4, 16.6, 3.4], [a * 3.4, 17.6, 3.6], [a * 5.8, 16.6, 4], [a * 7.3, 12, 4.4], [a * 7.3, 3, 4.4]], 0.4, a > 0 ? '#1d1f23' : '#7a2a22');
    K.box(6.6, 5.4, -3.4, 1.8, 3.6, 1.6, paint('#c8b02a'), { ch: 0.2 }); K.rod([6.6, 0.6, -3.4], [6.6, 4, -3.4], 0.4, s); A.ball(6.6, 6.2, -4.3, 0.5, glow('#ff4a30')); L.ball(6.6, 4.7, -4.3, 0.42, glow('#6dff9a')); for (let i = 0; i < 5; i++) K.box((J.r() - 0.5) * 7, 1.9, (J.r() - 0.5) * 6, 1 + J.r() * 1.6, 0.5, 0.8 + J.r(), metal(J.pick(['#8a8f94', '#7a5a40'])), { r: [J.r() * 0.4, J.r() * 6, 0], ch: 0.06 }); J.pop();
  },
};

// ------------------------------------------------------------------------------------------------- the parts that lie in them
const place = (look) => { try { return loose(look, null, { bend: 0.5 }); } catch (e) { console.error('part:', e); return null; } };
const kindOf = (items) => { const c = {}; for (const l of items || []) { const s = String(l).split('+')[0].split('.')[2]; const k = s === 'la' || s === 'ra' ? 'ARMS' : s === 'll' || s === 'rl' ? 'LEGS' : 'BODIES'; c[k] = (c[k] || 0) + 1; } const e = Object.entries(c).sort((a, b) => b[1] - a[1]); return e.length && e[0][1] >= (items.length * 0.7) ? e[0][0] : null; };
Job.prototype.add = function (g) { (this.things = this.things || []).push(g); };
// so many of what is in it, stood in it as they were thrown in: a foot on its floor (y) within R of the middle, leaning no further than
// its rim lets them (Q from the middle, at height top) - hands up, most of them
const F1 = new THREE.Quaternion(), F2 = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0);
function bundle(J, y, R, Q, top, max) {
  const L = (J.o.items || []).slice(-max), n = L.length;
  L.forEach((look, i) => {
    const g = place(look); if (!g) return; const body = look.split('.')[2] === 't', len = g.size[1] / U, a = (i / Math.max(1, n) + J.r() * 0.16) * TAU, r0 = R * (0.35 + J.r() * 0.65), x = Math.sin(a) * r0, z = Math.cos(a) * r0, q = g.group; q.scale.setScalar(1 / U);
    // (where it crosses the rim: a little further out than where it stands)
    const r1 = Math.min(Q, r0 + J.r() * 2.4), b = a + (J.r() - 0.5) * 0.7, y0 = y + 0.6 + (i / Math.max(1, n)) * 2.4, dir = V.set(Math.sin(b) * r1 - x, top - y0, Math.cos(b) * r1 - z).normalize().clone(), hand = !body && J.r() < 0.72;
    F1.setFromUnitVectors(UP, dir); F2.setFromAxisAngle(UP, J.r() * TAU); q.quaternion.copy(F1).multiply(F2); if (hand) q.quaternion.multiply(F1.setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI));
    const o = hand || body ? 0 : len; q.position.set(x + dir.x * o, y0 + dir.y * o, z + dir.z * o); J.add(g);
  });
}
// so many of what is in it, piled within R of its middle and H high: the first ones lie, the last stick out of the top
function heap(J, x, y, z, R, H, max, flat = false) {
  const L = (J.o.items || []).slice(0, max), n = L.length;
  L.forEach((look, i) => {
    const g = place(look); if (!g) return; const t = n > 1 ? i / (n - 1) : 0, body = look.split('.')[2] === 't', len = g.size[1] / U, a = J.r() * TAU, d = R * Math.sqrt(J.r()) * (flat ? 1 : 0.7), lie = flat || body || J.r() < 0.45, q = g.group;
    q.scale.setScalar(1 / U); q.rotation.order = 'YXZ'; const up = lie ? Math.PI / 2 + (J.r() - 0.5) * 0.7 : Math.PI + (J.r() - 0.5) * 1.3;            // (a limb hangs down from its own middle: over on its side, or hand up)
    q.rotation.set(body ? -Math.PI / 2 + (J.r() - 0.5) * 0.5 : up, J.r() * TAU, body ? (J.r() - 0.5) * 0.6 : 0); q.updateMatrixWorld(true);
    const m = new THREE.Vector3(0, g.mid, 0).applyMatrix4(q.matrixWorld), lift = lie ? y + 0.9 + t * H * 0.72 : Math.max(y + len * 0.36, y + t * H * 0.7);
    q.position.set(x + Math.sin(a) * d - m.x, lift - m.y, z + Math.cos(a) * d - m.z); J.add(g);
  });
}

// everything in a group, as one geometry in the group's own frame
const V = new THREE.Vector3(), N3 = new THREE.Matrix3();
const ATTR = [['position', 3], ['normal', 3], ['uv', 2], ['aCol', 3], ['aFx', 4], ['aPat', 4], ['aPt', 4]];
export function bake(objs) {
  const list = []; let nv = 0, ni = 0; for (const o of objs) { o.updateMatrixWorld(true); o.traverseVisible((m) => { const g = m.isMesh && m.geometry; if (!g || !g.attributes.aCol || !g.index) return; list.push([g, m.matrixWorld]); nv += g.attributes.position.count; ni += g.index.count; }); }
  if (!list.length) return null;
  const out = {}; for (const [k, n] of ATTR) out[k] = new Float32Array(nv * n); const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v0 = 0, i0 = 0;
  for (const [g, m] of list) {
    N3.getNormalMatrix(m); const c = g.attributes.position.count;
    for (const [k, n] of ATTR) out[k].set(g.attributes[k].array.subarray(0, c * n), v0 * n);
    for (let i = 0; i < c; i++) { const j = (v0 + i) * 3; V.fromArray(out.position, j).applyMatrix4(m).toArray(out.position, j); V.fromArray(out.normal, j).applyMatrix3(N3).normalize().toArray(out.normal, j); }
    const a = g.index.array; for (let i = 0; i < a.length; i++) idx[i0 + i] = a[i] + v0; v0 += c; i0 += a.length;
  }
  const g = new THREE.BufferGeometry(); for (const [k, n] of ATTR) g.setAttribute(k, new THREE.BufferAttribute(out[k], n)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}

const BENCH = { KIND, PAT, fin, withPat, clamp, lerp, shadeHex, packed, TAU, paint, metal, rubber, wood, cloth, leather, glow, glass, haz, brass, dark, collar, loom, screen, keys, tag, logo, warning, WEAR };
Object.assign(M, devices(BENCH), darker(BENCH));
export const KINDS = Object.keys(M);
export function build(kind, o = {}) {
  const fn = M[kind]; if (!fn) return null; const J = new Job(kind, o); fn(J);
  const geos = { base: J.K.build(), lit: J.L.build(), a: J.A.build(), b: J.B.build(), glass: J.G.build() }, parts = J.things ? bake(J.things.map((t) => t.group)) : null; if (parts) geos.parts = parts;
  for (const t of J.things || []) t.dispose();
  return { geos, moves: J.moves.map(({ k, ...m }) => ({ ...m, geo: k.build() })), h: J.h };
}

const GLASS = new THREE.Color(0xbfe4ea);
// one of them, standing: {group (metres), step(dt, {light, torch, on}), dispose()}.  o.built: made already (shared: not freed here)
export function stand(kind, o = {}) {
  const b = o.built || build(kind, o); if (!b) return null;
  const g = new THREE.Group(), base = androidMaterial(), mats = [base], lit = {}; g.scale.setScalar(U);
  const put = (geo, mat, par = g) => { if (!geo) return null; const m = new THREE.Mesh(geo, mat); par.add(m); return m; };
  put(b.geos.base, base); put(b.geos.parts, base); for (const k of ['lit', 'a', 'b']) if (b.geos[k]) { const m = lit[k] = androidMaterial(); mats.push(m); put(b.geos[k], m); }
  const gm = b.geos.glass || b.moves.some((v) => v.clear) ? new THREE.MeshBasicMaterial({ color: 0xbfe4ea, transparent: true, opacity: 0.17, depthWrite: false, side: THREE.DoubleSide }) : null; if (b.geos.glass) put(b.geos.glass, gm).renderOrder = 3;
  const spin = b.moves.map((v) => { const up = new THREE.Object3D(), q = new THREE.Object3D(); up.position.set(...v.at); if (v.tilt) up.rotation.z = v.tilt; g.add(up); up.add(q); const me = put(v.geo, v.clear ? gm : v.lit && lit.lit ? lit.lit : base, q); if (v.clear) me.renderOrder = 4; return Object.assign([q, v.ax, v.v, v.dy || 0, v.round || 0], { swing: v.swing, bob: v.bob, wind: v.wind, slide: v.slide, needle: v.needle, grow: v.grow, pump: v.pump }); });
  let t = (o.seed || 1) % 7, on = o.on === false ? 0 : 1, work = -1, been = 0, blow = null, lv = null;
  // work(): it does what it does, once (the press comes down; the gate lets one by)
  return { group: g, h: b.h * U, mats, spin: spin.map((q) => q[0]), work() { if (work < 0) work = 0; }, step(dt, s = {}) {
    t += dt; on += ((s.on ?? 1) - on) * (1 - Math.exp(-dt * 4)); const w = kind === 'cortex_server' || kind === 'cortex_terminal' ? 0.5 + 0.5 * Math.sin(t * 2.3) * Math.sin(t * 5.1 + 1) : 0.5 + 0.5 * clamp(Math.sin(t * 4.2) * 3, -1, 1);          // (nothing flashes: they come and go)
    for (const m of mats) { m.userData.uLight.value = s.light ?? 1; m.userData.uTorch.value = s.torch || 0; }
    if (lit.lit) lit.lit.userData.uPower.value = on; if (lit.a) lit.a.userData.uPower.value = on * (0.12 + 0.88 * w); if (lit.b) lit.b.userData.uPower.value = on * (1 - 0.88 * w);
    if (gm) gm.color.setScalar(0.25 + 0.75 * clamp(s.light ?? 1)).multiply(GLASS);
    { const want = s.level || 0; lv = lv === null ? want : lv + (want - lv) * (1 - Math.exp(-dt * 3.2)); }
    for (const e of spin) { const [q, ax, v] = e; if (e.slide !== undefined) q.position.y = e.slide * lv; else if (e.needle !== undefined) q.rotation[ax] = e.needle * lv; else if (e.grow !== undefined) q.scale.y = e.grow + (1 - e.grow) * lv; else if (e.pump) { const k = 1 + (on > 0.3 ? e.pump[0] * Math.sin(t * e.pump[1] + e.pump[2]) : 0); q.scale.set(1 + (k - 1) * 0.7, k, 1 + (k - 1) * 0.7); } else if (v) { if (on > 0.05) q.rotation[ax] += v * on * dt; } else if (e.swing) q.rotation[ax] = Math.sin(t * e.swing[1]) * e.swing[0]; else if (e.bob) q.position.y = on > 0.3 ? Math.sin(t * e.bob[1]) * e.bob[0] : 0; else if (e.wind) { const w = s.wind ?? Math.sin(t * 0.4) * 0.5; blow = blow === null ? w : blow + (((w - blow + Math.PI) % TAU + TAU) % TAU - Math.PI) * (1 - Math.exp(-dt * 6)); q.rotation.y = blow; } }
    if (work >= 0) { work += dt; const k = clamp(work / 1.9), dn = k < 0.36 ? (k / 0.36) ** 2 : k < 0.52 ? 1 : 1 - (k - 0.52) / 0.48; for (const [q, ax, , dy, round] of spin) { if (dy) q.position.y = dy * dn; if (round) q.rotation[ax] = been + round * clamp(k * 1.6); } if (k >= 1) { work = -1; for (const w of spin) if (w[4]) been += w[4]; } }
  }, dispose() { for (const m of mats) m.dispose(); if (gm) gm.dispose(); if (!o.built) free(b); if (g.parent) g.parent.remove(g); } };
}
export function free(b) { for (const k in b.geos) if (b.geos[k]) b.geos[k].dispose(); for (const m of b.moves) if (m.geo) m.geo.dispose(); }
