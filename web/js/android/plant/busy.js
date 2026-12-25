// What machines have in common, and what in them never stands still: a hand on a dial, an engine with its rod and its wheel and its governor, rakes that
// keep what floats on a bath to the side of it - and push under what comes up again -, rods of carbon let down into it, weights on chains.
// (st_line.js for what a station is.)  Each is made once, in the machine's own measure, and told every frame how things are:
//
//   const d = new Dial(S, 'base', [x, y, z], r);              d.step(0.7, dt, S.t)            a hand that goes there as if it were on a spring
//   const e = new Engine(S, 'base', [x, y, z], {k, ry});      e.step(angle, how fast 0..1)    [x, y, z]: where its crank is
//   const q = new Rake(S, a, rim, y, i);                      q.idle(dt, t, level)   q.to(reach, y, yaw, dt, how quickly)
//   const c = new Carbon(S, a, r, y);                         c.step(dt, t, level, 0..1)      an arc under the end of it, when there is one
import * as THREE from 'three';
import { G, M, HOTC, lerp, clamp, smooth, TAU, PAT, fin, withPat } from './rig.js';
import * as FX from './fx.js';

const PI = Math.PI, CARBON = fin('#232024', { gloss: 0.35 }), PAPER = fin('#d8cfb4', { paint: 0.4 });

export class Dial {
  constructor(S, on, at, r = 3, o = {}) {
    const b = S.R.node(null, on, at, (K) => { K.disc(0, 0, 0.3, r * 1.2, M.brass, { th: 0.8 }); K.disc(0, 0, -0.2, r, PAPER, { th: 0.3 }); for (let i = 0; i < 9; i++) { const a = -2.2 + i * 0.55; K.box(-Math.sin(a) * r * 0.78, Math.cos(a) * r * 0.78, -0.42, 0.24, r * 0.2, 0.08, i > 6 ? M.red : M.black, { ch: 0, r: [0, 0, a] }); } }, o.r ? { r: o.r } : {});
    this.h = S.R.node(null, b, [0, 0, -0.62], (K) => { K.box(0, r * 0.3, 0, r * 0.13, r * 0.9, 0.12, M.red, { ch: 0, t: [0.3, 1] }); K.box(0, -r * 0.22, 0, r * 0.22, r * 0.26, 0.12, M.black, { ch: 0 }); K.disc(0, 0, -0.1, r * 0.15, M.black, { th: 0.2, n: 6 }); }); this.v = 0.2; this.w = 0; this.s = Math.abs(at[0] * 7.3 + at[1] * 3.1) % 6;
  }
  step(v, dt, t = 0) { const h = Math.min(dt, 0.04); this.w += ((clamp(v, -0.03, 1.07) - this.v) * 70 - this.w * 6.5) * h; this.v += this.w * h; this.h.rotation.z = -2.2 + 4.4 * this.v + 0.035 * Math.sin(t * 23 + this.s) * (0.25 + Math.max(0, v)); }
}

// It lies along x: the crank at one end, the cylinder at the other.  o: {k: how large, wheel: how large its wheel (0: it turns somebody else's), ry, gov: false for none, legs: how high}
export class Engine {
  constructor(S, on, at, o = {}) {
    const { R } = S, k = this.k = o.k || 1, r = this.r = 4.4 * k, l = this.l = 15 * k, W = (o.wheel ?? 12) * k, x0 = -(l + r) - 2.4 * k, cl = 2 * r + 4 * k, wz = 7.4 * k;
    const b = R.node(null, on, at, (K) => {
      K.push(x0 - cl / 2, 0, 0, 0, 0, PI / 2); K.lathe([[cl / 2, 4.4 * k], [cl / 2 - k, 5 * k], [-cl / 2 + k, 5 * k], [-cl / 2, 4.4 * k]], withPat(M.rust, [PAT.rib, 1.7 * k, 0.45, 0]), { cap: true, sides: 12 }); K.lathe([[cl / 2 + 1.4 * k, 1.7 * k], [cl / 2, 2.2 * k]], M.brass, { cap: true }); K.pop(); K.box(x0 - cl / 2, 5.4 * k, 0, cl * 0.62, 3 * k, 4 * k, M.iron, { ch: 0.4 });
      for (const s of [-1, 1]) K.box(-l, s * 2.7 * k, 0, 2 * r + 5 * k, 0.8 * k, 2.6 * k, M.steel, { ch: 0.1 }); K.box((x0 - cl) / 2 + 2 * k, -7.2 * k, 0, cl - x0 + 5 * k, 4 * k, 8 * k, M.iron, { ch: 0.8 }); K.box(x0 - cl / 2, -5 * k, 0, cl * 0.7, 3 * k, 7 * k, M.iron, { ch: 0.3 }); if (o.wheel !== 0) K.box(0, -4.4 * k, 3.6 * k, 5 * k, 9 * k, 2.2 * k, M.old, { ch: 0.5 }); if (o.legs) for (const q of [x0 - cl * 0.8, x0 + 1 * k]) K.box(q, -9 * k - o.legs / 2, 0, 3 * k, o.legs, 7 * k, M.rust2, { ch: 0.5 });
    }, o.ry ? { r: [0, o.ry, 0] } : {}); this.b = b;
    this.cr = R.node(null, b, [0, 0, 0], (K) => { K.push(0, 0, 0, PI / 2, 0, 0); K.lathe([[1.6 * k, 6 * k], [0, 6 * k]], M.dull, { cap: true, sides: 14 }); K.lathe([[wz + 3 * k, 1.3 * k], [0, 1.3 * k]], M.chrome, { cap: true }); K.pop(); K.box(-3.4 * k, 0, 0.6 * k, 4 * k, 7 * k, 1.8 * k, M.iron, { ch: 0.6 }); K.rod([r, 0, 0.4 * k], [r, 0, -3 * k], 0.95 * k, M.brass); if (!W) return; K.push(0, 0, wz, PI / 2, 0, 0); G.hoop(K, -1.5 * k, 1.5 * k, W, W - 2.4 * k, o.f || M.iron, 20); K.lathe([[2 * k, 2.3 * k], [-2 * k, 2.3 * k]], M.iron, { cap: true }); K.pop(); for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; K.box(Math.sin(a) * W * 0.5, Math.cos(a) * W * 0.5, wz, 1.4 * k, W * 0.96, 1.1 * k, M.rust, { ch: 0.2, r: [0, 0, -a] }); } });
    this.rd = R.node(null, b, [r, 0, -2 * k], (K) => { K.rod([0, 0, 0], [-l, 0, 0], 0.8 * k, M.steel); K.push(0, 0, 0, PI / 2, 0, 0); K.lathe([[0.9 * k, 1.9 * k], [-0.9 * k, 1.9 * k]], M.brass, { cap: true }); K.pop(); K.ball(-l, 0, 0, 1.5 * k, M.brass); });
    this.xh = R.node(null, b, [-l, 0, 0], (K) => { K.box(0, 0, 0, 3.6 * k, 4.4 * k, 3.4 * k, M.brass, { ch: 0.4 }); K.rod([0, 0, 0], [-(2 * r + 5 * k), 0, 0], 0.85 * k, M.chrome); });
    if (o.gov !== false) { const g = this.gv = R.node(null, b, [x0 - cl / 2, 7 * k, 0], (K) => { K.rod([0, 0, 0], [0, 9 * k, 0], 0.6 * k, M.steel); K.lathe([[9.8 * k, 0.6 * k], [8.6 * k, 1.5 * k]], M.brass, { cap: true }); }); this.ga = [-1, 1].map((s) => R.node(null, g, [s * 0.5 * k, 8.8 * k, 0], (K) => { K.rod([0, 0, 0], [0, -5 * k, 0], 0.32 * k, M.steel); K.ball(0, -5.6 * k, 0, 1.5 * k, M.brass); })); }
  }
  // (a: how far its crank has gone round;  v: how fast that is, for the governor)
  step(a, v = 0.5) {
    const r = this.r, l = this.l, px = Math.cos(a) * r, py = Math.sin(a) * r, q = Math.asin(py / l); this.cr.rotation.z = a; this.rd.position.x = px; this.rd.position.y = py; this.rd.rotation.z = q; this.xh.position.x = px - Math.cos(q) * l;
    if (this.gv) { this.gv.rotation.y = a * 1.7; this.ga[0].rotation.z = -0.3 - 0.95 * clamp(v); this.ga[1].rotation.z = 0.3 + 0.95 * clamp(v); }
  }
}

// a: where on the rim it stands;  rim: how far out;  y: how high the rim is.  Its arm draws out and in; its head has teeth
export class Rake {
  constructor(S, a, rim, y, i = 0, o = {}) {
    const { R } = S, k = this.k = o.k || 1; this.y = y + 11 * k; this.s = i; this.b = R.node(null, '', [Math.sin(a) * rim, y, Math.cos(a) * rim], (K) => { K.box(0, 3 * k, 0, 9 * k, 6 * k, 9 * k, M.iron, { ch: 1 }); K.lathe([[9 * k, 3 * k], [6 * k, 3.6 * k]], M.brass, { cap: true }); }, { r: [0, a, 0] });
    this.t = R.node(null, this.b, [0, 11 * k, 0], (K) => { for (const s of [-1, 1]) K.box(s * 3 * k, 0, 0, 1.4 * k, 7 * k, 6 * k, M.rust, { ch: 0.5 }); K.rod([-4.4 * k, 0, 0], [4.4 * k, 0, 0], 1.3 * k, M.dull); });
    this.p = R.node(null, this.t, [0, 0, 0], (K) => { K.rod([0, 0, 13 * k], [0, 0, -26 * k], 1.9 * k, M.old, { sides: 8 }); K.box(0, 0, 13 * k, 7 * k, 7 * k, 8 * k, M.iron, { ch: 1 }); K.lathe([[0.1, 0.1], [0, 0.1]], M.iron); K.box(0, 0, -25 * k, 5 * k, 5 * k, 3 * k, M.iron, { ch: 0.5 }); });
    this.h = R.node(null, this.p, [0, 0, -40 * k], (K) => { K.rod([0, 0, 30 * k], [0, 0, 0], 1.1 * k, M.chrome, { sides: 6 }); K.box(0, 0, 0, 13 * k, 2 * k, 2.4 * k, M.rust, { ch: 0.4 }); for (let j = 0; j < 5; j++) K.box((j - 2) * 2.8 * k, -4 * k, -0.6 * k, 1.1 * k, 7.6 * k, 1.1 * k, j % 2 ? M.dull : M.bone, { ch: 0.2, b: [0.3, 0.3] }); });
    this.d = 28 * k; this.q = this.y + 14 * k; this.w = 0; this.c = 3 + i * 2.7; this.yaw = 0; this.go = 0; this.set();
  }
  // its head: so far in from its foot, so high, so far to the side
  set() { const h = this.q - this.y, L = clamp(Math.hypot(this.d, h), 27 * this.k, 74 * this.k); this.t.rotation.y = this.w; this.p.rotation.x = Math.asin(clamp(h / L, -0.99, 0.99)); this.h.position.z = -L; }
  to(d, y, yaw, dt, v = 3) { const e = 1 - Math.exp(-dt * v); this.d += (d - this.d) * e; this.q += (y - this.q) * e; this.w += (yaw - this.w) * e; this.set(); }
  // out over it, down, and back to the rim with what was there; and a knock, to get it off.  true: its teeth are in it
  idle(dt, t, lv, far = 40) {
    this.c -= dt; const k = this.k; if (this.c < 0) { this.c = 9 + (this.s * 3.7 + t) % 6; this.go = 5.4; this.yaw = 0.42 * Math.sin(t * 1.7 + this.s * 2); } const u = this.go > 0 ? 5.4 - (this.go -= dt) : -1;
    if (u < 0) this.to(27 * k, this.y + (13 + 1.4 * Math.sin(t * 0.8 + this.s)) * k, 0.12 * Math.sin(t * 0.5 + this.s), dt, 2); else if (u < 1.2) this.to(far * k, lv + 12, this.yaw, dt, 4); else if (u < 1.7) this.to(far * k, lv + 3, this.yaw, dt, 7); else if (u < 3.6) this.to(lerp(far, 17, smooth((u - 1.7) / 1.9)) * k, lv + 3, this.yaw * (1 - (u - 1.7) / 1.9), dt, 9); else this.to(20 * k, this.y + (u > 4.3 && u < 4.9 ? 4 * Math.abs(Math.sin(u * 14)) : 8) * k, 0, dt, 8); return u > 1.6 && u < 3.7;
  }
}

// a rod of carbon in its clamp, on a mast at the edge of a bath; it goes down as it burns away, and there is an arc under the end of it
export class Carbon {
  constructor(S, a, r, y, o = {}) {
    const { R } = S, k = o.k || 1, out = o.out ?? 26; this.S = S; this.k = k; this.s = a; this.at = [Math.sin(a) * (r - out), 0, Math.cos(a) * (r - out)]; R.node(null, '', [Math.sin(a) * r, y, Math.cos(a) * r], (K) => { K.box(0, 34 * k, 0, 6 * k, 68 * k, 6 * k, M.rust2, { ch: 0.6 }); K.box(0, 3 * k, 0, 11 * k, 6 * k, 11 * k, M.iron, { ch: 1 }); for (let i = 0; i < 6; i++) K.box(0, (12 + i * 10) * k, -3.2 * k, 7 * k, 1.4 * k, 1 * k, M.dull, { ch: 0.1 }); }, { r: [0, a, 0] });
    this.c = R.node(null, '', [Math.sin(a) * r, y + 50 * k, Math.cos(a) * r], (K) => { K.box(0, 0, 0, 9 * k, 8 * k, 9 * k, M.old, { ch: 1 }); K.box(0, 0, -out / 2, 4 * k, 5 * k, out, M.copper, { ch: 0.6 }); K.lathe([[4 * k, 5.6 * k, 5.6 * k, 0, -out], [-4 * k, 5.6 * k, 5.6 * k, 0, -out]], M.brass, { cap: true }); K.rod([3 * k, 4 * k, 0], [3 * k, 14 * k, 6 * k], 0.9 * k, M.black); }, { r: [0, a, 0] });
    this.r = R.node(null, this.c, [0, 0, -out], (K) => { K.lathe([[34 * k, 3.4 * k], [-40 * k, 3.4 * k], [-46 * k, 1.8 * k]], CARBON, { cap: true, sides: 8 }); }); R.lamp('cb' + Math.round(a * 100), this.r, [0, -43 * k, 0], (L) => { L.lathe([[4 * k, 3.6 * k], [-2 * k, 2.6 * k], [-3.6 * k, 1 * k]], M.glow('#ffd8a0'), { cap: true, sides: 8 }); }, { k: 0 }); this.n = 'cb' + Math.round(a * 100); this.y = y + 50 * k; this.h = 1; this.w = 0; this.z = S.add(FX.sparks(40, { color: 0xcfe4ff, speed: 2.6, spread: 2.0, life: 0.35, size: 0.06 })); this.l = S.add(FX.halo(2.0, 0xbfd8ff, 0));
  }
  step(dt, t, lv, on) {
    // (down until it strikes; then it is drawn up a little, and it burns; and when nothing is wanted of it, out of the way)
    const k = this.k, tip = 46 * k, down = lv + 2 + tip; this.w += (on - this.w) * Math.min(1, dt * 1.4); const y = lerp(this.y + 34 * k, down + 1.4 * Math.sin(t * 2.3 + this.s) + (this.w > 0.8 ? 2 : 0), smooth(this.w)); this.c.position.y = y; this.r.position.y = 1.2 * Math.sin(t * 31 + this.s) * this.w; const z = this.w > 0.85 ? 0.55 + 0.45 * Math.sin(t * 61 + this.s * 5) * Math.sin(t * 17) : 0; this.S.R.lit(this.n, clamp(this.w * 0.5 + z * 0.6)); const p = this.S.world([this.at[0], y - tip, this.at[2]]); this.z.k = Math.max(0, z) * 0.8; this.z.at(p, this.S.dir([0, 1, 0])); this.l.position.copy(p); this.l.set(Math.max(0, z) * 0.45); return Math.max(0, z);
  }
}

// something heavy that goes up when what it is on a chain with goes down: a stack of plates in a frame
export const weight = (K, w, h, d, n = 6) => { for (let i = 0; i < n; i++) K.box((i % 2 - 0.5) * 0.4, -h / 2 + (i + 0.5) * h / n, 0, w, h / n * 0.9, d, i % 3 ? M.iron : M.rust, { ch: 0.4 }); for (const s of [-1, 1]) K.rod([s * w * 0.3, -h / 2 - 1, 0], [s * w * 0.3, h / 2 + 3, 0], 0.5, M.steel); K.ring(0, h / 2 + 4, 0, w * 0.32, 0.5, M.steel, { r: [PI / 2, 0, 0], seg: 5 }); };
void THREE; void HOTC;
