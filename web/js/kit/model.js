// The kit's models (docs/kit.md; the table of kinds is sentient/world/kit.py).  A kind is a function that builds one piece out
// of boxes, prisms, slanted boxes, single faces and crossed sheets, in sixteenths of a block, facing north (its front at
// z = 0, its back at z = 16), for a people, a class of house, what stands beside it and whether it is running.  bake() turns
// what it built into flat arrays the mesher copies into a chunk: corners, texture coordinates, colours, contact shading worked
// out from the piece's own boxes, and - for a part that moves - what moves it and about which point (the shader moves it:
// world.js ANIM_GLSL, so a thousand turning gears cost nothing but their triangles).
//
// Pure: no three.js, no DOM - the mesher's worker, the main thread (icons, things in the hand, what the crosshair is on) and
// the tests in Node all use it.
import { T } from '../shapes.js';

export const TEXN = 200;            // a neutral texture's mean: a texel of 200 shows the part's own colour

// how a part moves (world.js ANIM_GLSL).  Turned with the piece: what spins about x facing north spins about z facing east
export const ANIM = {
  none: 0, spinX: 1, spinXr: 2, spinXfast: 3, spinY: 4, spinYr: 5, spinYfast: 6, spinZ: 7, spinZr: 8, spinZfast: 9,
  swingX: 10, swingZ: 11, pistonY: 12, pistonYb: 13, pistonX: 14, pistonZ: 15, breathe: 16, float: 17, shiver: 18, sweepY: 19,
  armX: 20, armZ: 21, press: 22, waveX: 23, waveZ: 24, beat: 25, drift: 26, rockX: 27, rockZ: 28, tick: 29, flicker: 30, bubble: 31, tickX: 32,
  // carried along a belt, a block at a time: whole, coming out of something, going into something; and the belt itself, a
  // quarter of a block at a time.  Facing +x; the same three times over for +z, -x and -z (33..48)
  convey: 33, conveyIn: 34, conveyOut: 35, crawl: 36,
  watch: 49,                        // turns its front to whoever is looking (49..52: the side its front is on)
  reachDown: 53, reachUp: 54,       // what hangs, what stands: leans toward whoever comes close
  blink: 55, gulp: 56, jaw: 57,     // a lid; something going up a hose; a jaw working
  sailX: 58, sailZ: 59, turnY: 63,  // large and slow: a mill, a winding wheel, a lighthouse's lens
  beam: 60,                         // ... and the light that goes round with it, by night only (world.js)
  rideX: 61, rideZ: 62,             // a swing
  hourHand: 64, minHand: 68, secHand: 72,   // a clock's hands show the world's own hour (each code + the side its face is on)
  flap: 76,                         // the leaf of a departures board: now and then it turns over (76..79: whichever way it faces)
};
const TURN_ANIM = (() => {
  const t = new Uint8Array(64);
  for (let i = 0; i < 64; i++) t[i] = i;
  for (const [a, b] of [['spinX', 'spinZ'], ['spinXr', 'spinZr'], ['spinXfast', 'spinZfast'], ['swingX', 'swingZ'], ['pistonX', 'pistonZ'],
    ['armX', 'armZ'], ['waveX', 'waveZ'], ['rockX', 'rockZ'], ['tick', 'tickX'], ['sailX', 'sailZ'], ['rideX', 'rideZ']]) { t[ANIM[a]] = ANIM[b]; t[ANIM[b]] = ANIM[a]; }
  return t;
})();

export const KINDS = new Map();     // kind -> builder function
export function def(names, fn) { for (const n of Array.isArray(names) ? names : [names]) KINDS.set(n, fn); }
export function hasKind(kind) { return KINDS.has(kind); }
export function kinds() { return [...KINDS.keys()]; }

export function hex(h) {
  if (typeof h !== 'string') return h;
  return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
}
export const mixc = (a, b, t) => { a = hex(a); b = hex(b); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; };
export const shade = (c, f) => { c = hex(c); return [Math.min(255, c[0] * f), Math.min(255, c[1] * f), Math.min(255, c[2] * f)]; };

export function rngOf(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export function strHash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; }

// textures whose grain runs up and down the picture: a face longer than it is high takes them turned
const GRAINED = new Set(['m_wood', 'm_wood_rough', 'm_burl', 'm_bamboo', 'm_bark', 'm_straw', 'm_sinew', 'm_cable', 'm_brushed', 'm_pleat', 'm_plank']);

// a box face's corners, counter-clockwise from outside: which end of x, y, z each corner takes
const FC = [
  [[0, 0, 1], [0, 0, 0], [1, 0, 0], [1, 0, 1]], [[0, 1, 0], [0, 1, 1], [1, 1, 1], [1, 1, 0]],
  [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]], [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]],
  [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]], [[1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]],
];
const FN = [[0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0]];
export const FACES = { d: 0, u: 1, n: 2, s: 3, w: 4, e: 5 };

// ================================================================================================ building
export class Kit {
  constructor(kind, variant, conn, on, sink, palette) {
    this.kind = kind; this.v = variant; this.on = on; this.sink = sink;
    this.L = !!(conn & 1); this.R = !!(conn & 2); this.F = !!(conn & 4); this.B = !!(conn & 8); this.U = !!(conn & 16); this.D = !!(conn & 32);
    this.conn = conn;
    this.P = palette;
    this.s = palette.style; this.c = palette.cls;             // the people (name, or 'plain') and the class of house (0..4)
    this.quads = [];
    this.solids = [];                                          // boxes that shade what is close to them
    this.rand = rngOf(strHash(kind) ^ Math.imul(variant + 1, 2654435761));
    this.anim = 0; this.pivot = null;                          // set by move(): every part built meanwhile
    this.xf = null;                                            // set by turned(): a slant for every part built meanwhile
    this.shift = [0, 0, 0];
  }

  // the material a name stands for: one of the palette's, or a [texture, colour, options] of its own
  mat(m, col) {
    let r = Array.isArray(m) && typeof m[0] === 'string' ? m : this.P.m[m];
    if (!r) r = this.P.m.wood;
    if (col !== undefined) r = [r[0], col, r[2]];
    return r;
  }

  // parts built inside fn move together: how (ANIM) and about which point
  move(how, pivot, fn) {
    const a = this.anim, p = this.pivot, w = this.pivotAt;
    this.anim = this.on || how === 'waveX' || how === 'waveZ' || how === 'swingX' || how === 'swingZ' || how === 'drift' || how === 'flicker' ? ANIM[how] : 0;
    this.pivot = pivot; this.pivotAt = pivot ? this._tf(pivot) : null;        // (as it lies now: what is turned inside goes round the same point)
    try { fn(this); } finally { this.anim = a; this.pivot = p; this.pivotAt = w; }
    return this;
  }
  // ... and always, running or not (a pendulum, fish, a breathing thing)
  alive(how, pivot, fn) { const on = this.on; this.on = true; try { this.move(how, pivot, () => { this.on = on; fn(this); }); } finally { this.on = on; } return this; }
  // parts built inside fn are turned by deg about an axis ('x', 'y', 'z') through a point
  turned(axis, deg, at, fn) {
    const prev = this.xf, r = (deg * Math.PI) / 180;
    const one = { ax: axis, c: Math.cos(r), s: Math.sin(r), at };
    this.xf = prev ? [...prev, one] : [one];
    try { fn(this); } finally { this.xf = prev; }
    return this;
  }
  at(dx, dy, dz, fn) { const s = this.shift; this.shift = [s[0] + dx, s[1] + dy, s[2] + dz]; try { fn(this); } finally { this.shift = s; } return this; }

  _tf(p, dir = false) {
    let [x, y, z] = p;
    const s = this.shift;
    if (!dir) { x += s[0]; y += s[1]; z += s[2]; }
    if (this.xf) for (let i = this.xf.length - 1; i >= 0; i--) {
      const t = this.xf[i], ox = dir ? 0 : t.at[0] + s[0], oy = dir ? 0 : t.at[1] + s[1], oz = dir ? 0 : t.at[2] + s[2];
      const a = x - ox, b = y - oy, c = z - oz;
      if (t.ax === 'x') { y = b * t.c - c * t.s + oy; z = b * t.s + c * t.c + oz; }
      else if (t.ax === 'y') { x = a * t.c + c * t.s + ox; z = -a * t.s + c * t.c + oz; }
      else { x = a * t.c - b * t.s + ox; y = a * t.s + b * t.c + oy; }
    }
    return [x, y, z];
  }

  // one face: four corners (counter-clockwise seen from its front), texture coordinates in sixteenths, its normal
  face(c, uv, n, m, o = {}) {
    const mt = this.mat(m, o.col), op = mt[2] || {};
    const cs = c.map((p) => this._tf(p));
    let nn = this._tf(n, true);
    const l = Math.hypot(nn[0], nn[1], nn[2]) || 1;
    nn = [nn[0] / l, nn[1] / l, nn[2] / l];
    this.quads.push({ c: cs, uv, n: nn, tex: mt[0], col: hex(mt[1] || '#ffffff'), e: o.e ?? op.e ?? 0, g: o.g ?? op.g ?? 0,
      blend: (o.blend ?? op.blend) ? 1 : 0, two: o.two ?? op.two ?? 0, anim: this.anim, pivot: this.anim ? this.pivotAt || this._tf(this.pivot) : null,
      ao: o.ao === undefined ? 1 : o.ao, flat: !!this.xf, far: o.far ? 1 : 0 });
    return this;
  }

  // a face given in any order round its edge: turned about if it would look the wrong way
  quad(c, uv, n, m, o = {}) {
    let d = 0;                                           // (Newell's normal: a corner may fall on another, a wedge's tip)
    for (let i = 0; i < 4; i++) { const p = c[i], q = c[(i + 1) & 3]; d += (p[1] - q[1]) * (p[2] + q[2]) * n[0] + (p[2] - q[2]) * (p[0] + q[0]) * n[1] + (p[0] - q[0]) * (p[1] + q[1]) * n[2]; }
    return d >= 0 ? this.face(c, uv, n, m, o) : this.face(c.slice().reverse(), uv.slice().reverse(), n, m, o);
  }

  // an upright box.  o: { skip: 'dun..' faces left out, only: faces kept, tex: { u: material } other materials for some faces,
  // uv: 'fit' the whole picture on every face | { n: [u0, v0, u1, v1] }, col, e, g, ghost: casts no contact shade }
  box(x0, y0, z0, x1, y1, z1, m, o = {}) {
    if (x1 <= x0 || y1 <= y0 || z1 <= z0) return this;
    const a = [x0, y0, z0], b = [x1, y1, z1], dim = [x1 - x0, y1 - y0, z1 - z0];
    const jit = (Math.imul((x0 * 8 + 3) | 0, 73856093) ^ Math.imul((y0 * 8 + 7) | 0, 19349663) ^ Math.imul((z0 * 8 + 1) | 0, 83492791)) >>> 0;
    const ou = (jit % 13), ov = ((jit >> 8) % 11);
    for (const name in FACES) {
      const f = FACES[name];
      if (o.skip && o.skip.includes(name)) continue;
      if (o.only && !o.only.includes(name)) continue;
      const mm = (o.tex && o.tex[name]) || m;
      const spec = this.mat(mm, o.tex && o.tex[name] ? undefined : o.col);
      const du = f < 2 ? dim[0] : f < 4 ? dim[0] : dim[2], dv = f < 2 ? dim[2] : dim[1];
      const c = FC[f].map((q) => [q[0] ? b[0] : a[0], q[1] ? b[1] : a[1], q[2] ? b[2] : a[2]]);
      // which way u and v run across the face: u to the right and v down, seen from outside
      const loc = FC[f].map((q) => (f === 0 ? [q[0], 1 - q[2]] : f === 1 ? [q[0], q[2]] : f === 2 ? [1 - q[0], 1 - q[1]] : f === 3 ? [q[0], 1 - q[1]] : f === 4 ? [q[2], 1 - q[1]] : [1 - q[2], 1 - q[1]]));
      let uv;
      const want = o.uv === 'fit' ? [0, 0, 16, 16] : o.uv && o.uv[name];
      if (want) uv = loc.map(([u, v]) => [want[0] + (want[2] - want[0]) * u, want[1] + (want[3] - want[1]) * v]);
      else {
        const turn = GRAINED.has(spec[0]) && (o.across ? du <= dv : du > dv) && !o.nograin;
        const lu = turn ? dv : du, lv = turn ? du : dv;
        const bu = lu > 15.9 ? 0 : ou % Math.max(1, Math.floor(31 - lu)), bv = lv > 15.9 ? 0 : ov % Math.max(1, Math.floor(31 - lv));
        uv = loc.map(([u, v]) => (turn ? [bu + v * dv, bv + u * du] : [bu + u * du, bv + v * dv]));
      }
      this.face(c, uv, FN[f], spec, { ...o, col: undefined });
    }
    if (!o.ghost && !this.anim) this._solid(x0, y0, z0, x1, y1, z1);
    return this;
  }
  _solid(x0, y0, z0, x1, y1, z1) {
    const s = this.shift;
    if (!this.xf) { this.solids.push([x0 + s[0], y0 + s[1], z0 + s[2], x1 + s[0], y1 + s[1], z1 + s[2]]); return; }
    // (a slanted box shades a little: a box about its middle, two thirds its size)
    const m = this._tf([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]), r = 0.33;
    const hx = (x1 - x0) * r, hy = (y1 - y0) * r, hz = (z1 - z0) * r;
    this.solids.push([m[0] - hx, m[1] - hy, m[2] - hz, m[0] + hx, m[1] + hy, m[2] + hz]);
  }

  // an upright prism of n sides: a post, a pot, a cone.  r0, r1: its radius below and above (to the middle of a side)
  prism(cx, y0, cz, r0, r1, h, m, o = {}) {
    if (h < 0.01) return this;
    const n = o.n || 8, off = o.off ?? 0.5, k = 1 / Math.cos(Math.PI / n), y1 = y0 + h;
    const ring = (r, y) => { const out = []; for (let i = 0; i < n; i++) { const a = ((i + off) / n) * Math.PI * 2; out.push([cx + Math.sin(a) * r * k, y, cz - Math.cos(a) * r * k]); } return out; };
    const lo = ring(r0, y0), hi = ring(r1, y1);
    const side = 2 * Math.max(r0, r1) * Math.tan(Math.PI / n);
    const spec = this.mat(m, o.col), turn = GRAINED.has(spec[0]) && side > h;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n, a = ((i + off + 0.5) / n) * Math.PI * 2;
      const nn = [Math.sin(a), (r0 - r1) / h, -Math.cos(a)];
      const u0 = o.wrap ? (i / n) * 16 : (i * side) % 15, u1 = o.wrap ? ((i + 1) / n) * 16 : u0 + side, v0 = 0, v1 = o.wrap ? 16 : Math.min(31, h);
      const uv = turn ? [[v1, u0], [v1, u1], [v0, u1], [v0, u0]] : [[u0, v1], [u1, v1], [u1, v0], [u0, v0]];
      // seen from outside the ring runs from right to left
      if (r1 > 0.01) this.face([lo[j], lo[i], hi[i], hi[j]], [uv[0], uv[1], uv[2], uv[3]], nn, spec, o);
      else this.face([lo[j], lo[i], hi[i], hi[i]], [uv[0], uv[1], uv[2], uv[2]], nn, spec, o);
    }
    const cap = (r, y, up, mm) => {
      if (r <= 0.01) return;
      const p = ring(r, y), t = this.mat(mm || m, mm ? undefined : o.col);
      const uvc = (q) => (o.capfit ? [((q[0] - cx) / (2 * r * k) + 0.5) * 16, ((q[2] - cz) / (2 * r * k) + 0.5) * 16] : [q[0] - cx + 8, q[2] - cz + 8]);
      for (let i = 1; i + 1 < n; i += 2) {
        const q = [p[0], p[i], p[i + 1], p[Math.min(i + 2, n - 1)]];
        const c = up ? [q[3], q[2], q[1], q[0]] : q;
        this.face(c, c.map(uvc), [0, up ? 1 : -1, 0], t, { ...o, col: undefined });
      }
    };
    if (!o.open) cap(r1, y1, true, o.top);
    if (!o.nobase) cap(r0, y0, false, null);
    if (!o.ghost && !this.anim) { const r = Math.max(r0, r1) * 0.86; this._solid(cx - r, y0, cz - r, cx + r, y1, cz + r); }
    return this;
  }
  // a prism lying along x or z: a wheel, a barrel, a roller, a lens.  From a0 to a1 along the axis
  roll(axis, a0, a1, cy, cc, r, m, o = {}) {
    const n = o.n || 8, off = o.off ?? 0.5, k = 1 / Math.cos(Math.PI / n), r1 = o.r1 ?? r;
    const P = (a, rr, i) => { const t = ((i + off) / n) * Math.PI * 2, u = Math.sin(t) * rr * k, v = Math.cos(t) * rr * k; return axis === 'x' ? [a, cy + v, cc - u] : [cc + u, cy + v, a]; };
    const spec = this.mat(m, o.col), side = 2 * Math.max(r, r1) * Math.tan(Math.PI / n), len = a1 - a0;
    for (let i = 0; i < n; i++) {
      const j = i + 1, t = ((i + off + 0.5) / n) * Math.PI * 2, u = Math.sin(t), v = Math.cos(t), sl = (r - r1) / len;
      const nn = axis === 'x' ? [sl, v, -u] : [u, v, sl];
      const s0 = (i * side) % 15, uv = GRAINED.has(spec[0]) ? [[s0, 0], [s0, len], [s0 + side, len], [s0 + side, 0]] : [[0, s0], [len, s0], [len, s0 + side], [0, s0 + side]];
      const q = [P(a0, r, i), P(a1, r1, i), P(a1, r1, j), P(a0, r, j)];
      this.face(q, uv, nn, spec, o);
    }
    for (const end of [0, 1]) {
      const rr = end ? r1 : r, a = end ? a1 : a0;
      if (rr <= 0.01 || (o.open && end === (o.open === 'far' ? 1 : 0))) continue;
      const capm = (end ? o.far : o.near) || o.cap, tt = this.mat(capm || m, capm ? undefined : o.col);
      const p = []; for (let i = 0; i < n; i++) p.push(P(a, rr, i));
      const uvc = (q) => { const u = axis === 'x' ? (end ? cc - q[2] : q[2] - cc) : (end ? q[0] - cc : cc - q[0]); return [(u / (2 * rr * k) + 0.5) * 16, (0.5 - (q[1] - cy) / (2 * rr * k)) * 16]; };
      for (let i = 1; i + 1 < n; i += 2) {
        const q = [p[0], p[i], p[i + 1], p[Math.min(i + 2, n - 1)]], c = end ? [q[3], q[2], q[1], q[0]] : q;
        this.face(c, c.map(uvc), axis === 'x' ? [end ? 1 : -1, 0, 0] : [0, 0, end ? 1 : -1], tt, { ...o, col: undefined });
      }
    }
    if (!o.ghost && !this.anim) { const q = Math.max(r, r1) * 0.86; if (axis === 'x') this._solid(a0, cy - q, cc - q, a1, cy + q, cc + q); else this._solid(cc - q, cy - q, a0, cc + q, cy + q, a1); }
    return this;
  }
  // a single face looking north (the piece's front), south, up or down, west, east - a picture, a label, a dial.  uv in sixteenths
  front(x0, y0, x1, y1, z, m, uv = [0, 0, 16, 16], o = {}) { return this.face([[x1, y0, z], [x0, y0, z], [x0, y1, z], [x1, y1, z]], [[uv[0], uv[3]], [uv[2], uv[3]], [uv[2], uv[1]], [uv[0], uv[1]]], [0, 0, -1], m, { ao: 0, ...o }); }
  back(x0, y0, x1, y1, z, m, uv = [0, 0, 16, 16], o = {}) { return this.face([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], [[uv[0], uv[3]], [uv[2], uv[3]], [uv[2], uv[1]], [uv[0], uv[1]]], [0, 0, 1], m, { ao: 0, ...o }); }
  over(x0, z0, x1, z1, y, m, uv = [0, 0, 16, 16], o = {}) { return this.face([[x0, y, z0], [x0, y, z1], [x1, y, z1], [x1, y, z0]], [[uv[2], uv[3]], [uv[2], uv[1]], [uv[0], uv[1]], [uv[0], uv[3]]], [0, 1, 0], m, { ao: 0, ...o }); }
  under(x0, z0, x1, z1, y, m, uv = [0, 0, 16, 16], o = {}) { return this.face([[x0, y, z1], [x0, y, z0], [x1, y, z0], [x1, y, z1]], [[uv[0], uv[3]], [uv[0], uv[1]], [uv[2], uv[1]], [uv[2], uv[3]]], [0, -1, 0], m, { ao: 0, ...o }); }
  left(z0, y0, z1, y1, x, m, uv = [0, 0, 16, 16], o = {}) { return this.face([[x, y0, z0], [x, y0, z1], [x, y1, z1], [x, y1, z0]], [[uv[0], uv[3]], [uv[2], uv[3]], [uv[2], uv[1]], [uv[0], uv[1]]], [-1, 0, 0], m, { ao: 0, ...o }); }
  right(z0, y0, z1, y1, x, m, uv = [0, 0, 16, 16], o = {}) { return this.face([[x, y0, z1], [x, y0, z0], [x, y1, z0], [x, y1, z1]], [[uv[0], uv[3]], [uv[2], uv[3]], [uv[2], uv[1]], [uv[0], uv[1]]], [1, 0, 0], m, { ao: 0, ...o }); }
  // two crossed sheets, seen from both sides: leaves, flames, flowers
  cross(cx, cz, w, y0, y1, m, uv = [0, 0, 16, 16], o = {}) {
    const h = w / 2 * 0.7071;
    for (const [ax, az] of [[h, h], [h, -h]]) {
      this.face([[cx - ax, y0, cz - az], [cx + ax, y0, cz + az], [cx + ax, y1, cz + az], [cx - ax, y1, cz - az]],
        [[uv[0], uv[3]], [uv[2], uv[3]], [uv[2], uv[1]], [uv[0], uv[1]]], [0.35 * Math.sign(az || 1), 0.9, -0.35 * Math.sign(ax || 1)], m, { ao: 0, two: 1, ...o });
    }
    return this;
  }
  // a slanted square rod between two points
  rod(a, b, w, m, o = {}) {
    const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], len = Math.hypot(...d) || 0.001, dir = d.map((v) => v / len);
    const up = Math.abs(dir[1]) > 0.95 ? [1, 0, 0] : [0, 1, 0];
    let s = [dir[1] * up[2] - dir[2] * up[1], dir[2] * up[0] - dir[0] * up[2], dir[0] * up[1] - dir[1] * up[0]];
    const sl = Math.hypot(...s); s = s.map((v) => v / sl);
    const t = [s[1] * dir[2] - s[2] * dir[1], s[2] * dir[0] - s[0] * dir[2], s[0] * dir[1] - s[1] * dir[0]];
    const h = w / 2, C = (p, i, j) => [p[0] + s[0] * h * i + t[0] * h * j, p[1] + s[1] * h * i + t[1] * h * j, p[2] + s[2] * h * i + t[2] * h * j];
    const L = Math.min(31, len), sides = [[[-1, -1], [1, -1], t.map((v) => -v)], [[1, -1], [1, 1], s], [[1, 1], [-1, 1], t], [[-1, 1], [-1, -1], s.map((v) => -v)]];
    for (const [p, q, n] of sides) this.face([C(a, ...p), C(a, ...q), C(b, ...q), C(b, ...p)].reverse(), [[0, 0], [w, 0], [w, L], [0, L]].reverse(), n, m, { ao: 0.6, ...o });
    this.face([C(a, -1, -1), C(a, -1, 1), C(a, 1, 1), C(a, 1, -1)].reverse(), [[0, 0], [0, w], [w, w], [w, 0]], dir.map((v) => -v), m, { ao: 0, ...o });
    this.face([C(b, -1, -1), C(b, -1, 1), C(b, 1, 1), C(b, 1, -1)], [[0, 0], [0, w], [w, w], [w, 0]], dir, m, { ao: 0, ...o });
    return this;
  }
}

// ================================================================================================ baking
const inBox = (b, x, y, z) => x > b[0] && x < b[3] && y > b[1] && y < b[4] && z > b[2] && z < b[5];

function occlusion(solids, p, n, u, w, wallBack, floor) {
  // how much of the space round a corner, on the side its face looks to, is taken up: 1 open .. 0 closed in
  let hit = 0;
  for (const [k, wt] of [[1.1, 0.5], [2.6, 0.5]]) {
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1], [0, 0]]) {
      const x = p[0] + n[0] * k + (u[0] * a + w[0] * b) * k * 0.9, y = p[1] + n[1] * k + (u[1] * a + w[1] * b) * k * 0.9, z = p[2] + n[2] * k + (u[2] * a + w[2] * b) * k * 0.9;
      let h = (floor && y < 0) || (wallBack && z > 16);
      if (!h) for (const s of solids) if (inBox(s, x, y, z)) { h = true; break; }
      if (h) hit += wt / 5;
    }
  }
  return 1 - Math.min(1, hit * 1.05);
}

function bakeModel(k, facing, mount) {
  const quads = k.quads, n = quads.length;
  const out = { n, pos: new Float32Array(n * 12), nor: new Float32Array(n * 3), uv: new Float32Array(n * 8), tex: new Array(n), col: new Uint8Array(n * 3), e: new Uint8Array(n),
    g: new Uint8Array(n), ao: new Uint8Array(n * 4), blend: new Uint8Array(n), two: new Uint8Array(n), anim: new Uint8Array(n), piv: new Float32Array(n * 3), edge: new Int8Array(n), far: null, box: null };
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  const f = facing & 3;
  const R = (p, c = 8) => (f === 0 ? [p[0], p[1], p[2]] : f === 1 ? [2 * c - p[2], p[1], p[0]] : f === 2 ? [2 * c - p[0], p[1], 2 * c - p[2]] : [p[2], p[1], 2 * c - p[0]]);
  const dy = mount === 'top' ? -k.sink : 0;
  for (let i = 0; i < n; i++) {
    const q = quads[i];
    const e1 = [q.c[1][0] - q.c[0][0], q.c[1][1] - q.c[0][1], q.c[1][2] - q.c[0][2]], e2 = [q.c[3][0] - q.c[0][0], q.c[3][1] - q.c[0][1], q.c[3][2] - q.c[0][2]];
    const l1 = Math.hypot(...e1) || 1, l2 = Math.hypot(...e2) || 1, u = e1.map((v) => v / l1), w = e2.map((v) => v / l2);
    for (let j = 0; j < 4; j++) {
      const p = q.c[j];
      let a = 1;
      if (q.ao) a = 1 - (1 - occlusion(k.solids, p, q.n, u, w, mount === 'wall', mount === 'floor' || mount === 'top')) * q.ao;
      out.ao[i * 4 + j] = Math.round(255 * (0.34 + 0.66 * a));
      const r = R(p);
      r[1] += dy;
      for (let c = 0; c < 3; c++) { out.pos[i * 12 + j * 3 + c] = r[c]; if (r[c] < lo[c]) lo[c] = r[c]; if (r[c] > hi[c]) hi[c] = r[c]; }
      out.uv[i * 8 + j * 2] = q.uv[j][0]; out.uv[i * 8 + j * 2 + 1] = q.uv[j][1];
    }
    const nn = R(q.n, 0);
    out.nor[i * 3] = nn[0]; out.nor[i * 3 + 1] = nn[1]; out.nor[i * 3 + 2] = nn[2];
    out.tex[i] = q.tex;
    out.col[i * 3] = q.col[0]; out.col[i * 3 + 1] = q.col[1]; out.col[i * 3 + 2] = q.col[2];
    out.e[i] = Math.round(Math.max(0, Math.min(1, q.e)) * 255); out.g[i] = Math.round(Math.max(0, Math.min(1, q.g)) * 100);
    out.blend[i] = q.blend; out.two[i] = q.two;
    if (q.far) (out.far || (out.far = new Uint8Array(n)))[i] = 1;           // (drawn only from afar, in place of what is seen through near)
    out.anim[i] = q.anim >= 33 && q.anim <= 36 ? q.anim + f * 4 : q.anim === 49 || q.anim >= 64 ? q.anim + f : f & 1 ? TURN_ANIM[q.anim] : q.anim;
    if (q.pivot) { const p = R(q.pivot); out.piv[i * 3] = p[0]; out.piv[i * 3 + 1] = p[1] + dy; out.piv[i * 3 + 2] = p[2]; }
    // a face lying in a side of the cell: hidden when that neighbour is solid
    let edge = -1;
    for (const [side, c, at] of [[0, 1, 0], [1, 1, 16], [2, 2, 0], [3, 2, 16], [4, 0, 0], [5, 0, 16]]) {
      let all = Math.abs(nn[c]) > 0.99 && (nn[c] > 0) === (at === 16);
      for (let j = 0; j < 4 && all; j++) if (Math.abs(out.pos[i * 12 + j * 3 + c] - at) > 0.01) all = false;
      if (all) { edge = side; break; }
    }
    out.edge[i] = q.anim ? -1 : edge;
  }
  out.box = n ? [lo[0] / 16, lo[1] / 16, lo[2] / 16, hi[0] / 16, hi[1] / 16, hi[2] / 16] : [0, 0, 0, 1, 1, 1];
  return out;
}

const CACHE = new Map();
let paletteOf = null;               // palette.js sets it: (vt, variant, kind) -> { style, cls, m }
export function setPalettes(fn) { paletteOf = fn; CACHE.clear(); }

// the baked model of block id with this meta: conn = which neighbours it joins (bits L R F B U D), sink = how far below its cell's
// floor it stands (a cup on a table lower than a block), in sixteenths
export function modelOf(id, meta, conn = 0, sink = 0) {
  const key = id * 1048576 + (meta & 255) * 4096 + (conn & 63) * 64 + (sink & 63);
  let m = CACHE.get(key);
  if (m) return m;
  let kind = T.kit[id], on = true;
  if (!kind) {                         // a bed's half, a trade's bench: blocks older than the kit (old.js)
    if (!modelled(id)) return null;
    m = T.shape[id] === 'bed' ? bakeModel(bedOf(id, meta), meta & 3, 'floor') : bakeModel(buildKit(T.model[id], meta >> 2, 0, true, 0, 'style'), meta & 3, 'floor');
    CACHE.set(key, m);
    return m;
  }
  if (kind.endsWith('_off')) { kind = kind.slice(0, -4); on = false; }
  const k = buildKit(kind, meta >> 2, conn, on, sink, T.vt ? T.vt[id] : 'style');
  m = bakeModel(k, meta & 3, T.mount[id]);
  if (CACHE.size > 6000) CACHE.clear();
  CACHE.set(key, m);
  return m;
}
// is this older block drawn by a model?
export function modelled(id) { const n = T.model && T.model[id]; return !!n && KINDS.has(n === 'bed' ? 'bed_head' : n); }
let bedCloth = null;
export function setBed(o) { bedCloth = o; }
function bedOf(id, meta) {             // meta: facing toward the head, +4 the head's half, above them 1 + people * 2 + rich (0: anybody's)
  const q = meta >> 3, c = T.bedCol[id] || [138, 42, 50];
  Object.assign(bedCloth, { blanket: '#' + c.map((v) => Math.min(255, v | 0).toString(16).padStart(2, '0')).join(''), straw: T.name[id] === 'bed_straw', roll: T.name[id] === 'bedroll' });
  return buildKit(meta & 4 ? 'bed_head' : 'bed_foot', q ? 1 + ((q - 1) >> 1) * 5 + ((q - 1) & 1 ? 3 : 1) : 0, 0, true, 0, 'style');
}
export function buildKit(kind, variant, conn, on, sink, vt) {
  const k = new Kit(kind, variant, conn, on, sink, paletteOf(vt, variant, kind));
  const fn = KINDS.get(kind);
  if (!fn) { k.box(1, 0, 1, 15, 14, 15, ['m_wood', '#c040c0']); return k; }
  try { fn(k); } catch (err) { console.warn('kit model', kind, variant, err); k.box(3, 0, 3, 13, 10, 13, ['m_wood', '#c04040']); }
  return k;
}
export function bakeKit(k, facing, mount) { return bakeModel(k, facing, mount); }

// which neighbours of its own kind a piece at a cell joins (bits L R F B U D, in its own frame).  get(dx, dy, dz) -> [id, meta]
const LX = [[-1, 0], [0, -1], [1, 0], [0, 1]];           // the way to a piece's left (its x = 0), by facing
const FREE = new Set(['table', 'cloth_table', 'rug', 'rope_post', 'vat', 'cable_run', 'pipework', 'lattice']);   // these join whichever way they face
export function connOf(id, meta, get) {
  const how = T.conn[id];
  if (!how) return 0;
  const f = meta & 3, free = FREE.has(T.kit[id]);
  const joins = (dx, dy, dz) => {
    const [ni, nm] = get(dx, dy, dz);
    return (ni === id || (ni && T.pair[id] === ni)) && (nm >> 2) === (meta >> 2) && (free || (nm & 3) === f);
  };
  let c = 0;
  const [lx, lz] = LX[f], fx = -lz, fz = lx;              // left, and front: facing north the left is west and the front north
  if (how.includes('x')) { if (joins(lx, 0, lz)) c |= 1; if (joins(-lx, 0, -lz)) c |= 2; }
  if (how.includes('z')) { if (joins(fx, 0, fz)) c |= 4; if (joins(-fx, 0, -fz)) c |= 8; }
  if (how.includes('y')) { if (joins(0, 1, 0)) c |= 16; if (joins(0, -1, 0)) c |= 32; }
  return c;
}
