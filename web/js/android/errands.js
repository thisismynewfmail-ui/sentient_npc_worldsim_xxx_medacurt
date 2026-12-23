// The errand robots: twenty small machines with one job each, and no two that go about alike - on stilts, on eight cups, on a wet
// foot, on a spring, in a wheel, on a ball, under a balloon.  Each is a torso like any other (torso.js: the one collar, so any
// head fits; most of the heads one meets on them were never meant to be there), with joints of its own under it.
//
// A form is a function (S, R) that fills the kits of its joints and says how it goes:
//
//   R.j(name, on, x, y, z)   a joint of its own, hung on 'hips' (what bobs with it), 'root' (the ground), 'chest' (the post
//                            the head is on) or another of them; gives its kit
//   -> {hipsH: the height of the deck the post stands on, chestH: of the post, post [x, z], sh: where arms are socketed,
//       lift: how much of hipsH is air, go(J, q, m)}
//
// go sets the joints, every frame: q {dt, t, v px/s ahead, gone: px so far, k: 0 standing .. 1 going, on: 0 dark .. 1 awake,
// work: 0..1 at its work, act: what it is doing, turn: rad/s, climb: 0..1 up a wall, sp: whatever else the server says}.
// Legs are planted: a foot that is on the ground stays where it is on the ground while the body goes over it (tread, plant).
//
// All in skin pixels, -z ahead, as everywhere in here.
import { Kit, KIND, PAT, fin, shadeHex, clamp, lerp, smooth, TAU } from './kit.js';
import { logo as LOGO } from './livery.js';
void Kit;

const PNT = (hex, o = {}) => fin(hex, { k: KIND.paint, gloss: 0.32, ...o }), CLO = (hex, o = {}) => fin(hex, { k: KIND.cloth, gloss: 0.08, ...o }), RUB = (hex, o = {}) => fin(hex, { k: KIND.rubber, gloss: 0.2, ...o }), MET = (hex, o = {}) => fin(hex, { k: KIND.chrome, gloss: 0.5, ...o }), GLO = (hex, glow = 1) => fin(hex, { k: KIND.glass, gloss: 0.6, glow }), HAIR = (hex, o = {}) => fin(hex, { k: KIND.hair, gloss: 0.1, pat: [PAT.strand, 3, 0.6, 0], ...o });
const VENT = (f, n = 5, w = 0.6) => ({ ...f, pat: [PAT.vent, n, w, 0] }), HAZ = (f, a = 1.6) => ({ ...f, pat: [PAT.hazard, a, 0, 0] }), RIV = (f, a = 1.4) => ({ ...f, pat: [PAT.rivet, a, 0, 0] }), RIB = (f, a = 0.42) => ({ ...f, pat: [PAT.rib, a, 0.6, 0] });

class Rig {
  constructor(S) { this.S = S; this.list = []; }
  j(name, on = 'hips', x = 0, y = 0, z = 0) { this.list.push({ j: name, on, at: [x, y, z] }); return this.S.J(name); }
}

// ------------------------------------------------------------------------------------------------- how they get about
// where a foot is in its round: [how far behind its place it is, how high].  C: the ground covered in one round of all the legs;
// off: where in the round this one is; duty: for how much of it it is down
export function tread(gone, C, off, duty, lift, k) {
  const u = (((gone / C + off) % 1) + 1) % 1, s = duty * C;
  if (u < duty) return [(-s / 2 + u * C) * k, 0];
  const w = (u - duty) / (1 - duty);
  return [(s / 2 - smooth(w) * s) * k, Math.sin(Math.PI * w) * lift * k];
}
// a leg of two bones (joints n + 'a', 'b', 'c') hung at h, set so that its foot stands at x, y, z in the same frame.  A, B: the bones; out: 1 the
// knee goes up and outward, -1 back; az: which way it is out (none: away from its hip)
const YXZ = 'YXZ';
export function plant(J, n, h, A, B, x, y, z, out = 1, az = null) {
  const dx = x - h[0], dz = z - h[2], dn = h[1] - y, w = az ?? Math.atan2(-dx, -dz), r = -(Math.sin(w) * dx + Math.cos(w) * dz);
  const D = clamp(Math.hypot(r, dn), Math.abs(A - B) + 0.05, A + B - 0.02), f = Math.atan2(r, dn), a = Math.acos(clamp((A * A + D * D - B * B) / (2 * A * D), -1, 1)), g = Math.acos(clamp((A * A + B * B - D * D) / (2 * A * B), -1, 1));
  const th = f + out * a, sh = -out * (Math.PI - g), p = J[n + 'a'], q = J[n + 'b'], c = J[n + 'c'];
  if (p.rotation.order !== YXZ) p.rotation.order = YXZ;
  p.rotation.set(th, w, 0); q.rotation.set(sh, 0, 0); if (c) c.rotation.set(-(th + sh), 0, 0);
}
// the hips have moved: where the ground is now, seen from them
const down = (J, y) => y - J.hips.position.y;
// a hop: [how high, where in it the body really is against where it would be at an even pace, 0..1 squatting, how it is pitched]
function hop(gone, C, h, k, ground = 0.36) {
  const u = (((gone / C) % 1) + 1) % 1;
  if (u < ground) { const w = u / ground, sq = Math.sin(Math.PI * w); return [0, u * C * k, sq * k, lerp(-0.12, 0.2, w) * k, 0]; }
  const w = (u - ground) / (1 - ground); return [4 * h * w * (1 - w) * k, -(w * C - u * C) * k, 0, lerp(0.22, -0.16, w) * k, Math.sin(Math.PI * w) * k];
}
const spinTo = (o, ax, v) => { o.rotation[ax] = v % TAU; };

// ------------------------------------------------------------------------------------------------- bits they share
// a wheel round the x axis, its hub at the origin: a tyre, a rim, spokes
function wheel(K, R, w, q, o = {}) {
  K.push(0, 0, 0, 0, 0, Math.PI / 2);
  K.ring(0, 0, 0, R - w * 0.3, w * 0.42, o.tyre || q.rub, { flat: [1.1, 0.9] }); K.ring(0, 0, 0, R - w * 0.85, w * 0.24, o.rim || q.s2);
  const n = o.n || 8; for (let i = 0; i < n; i++) { const a = i / n * TAU; K.rod([0, 0, 0], [Math.sin(a) * (R - w * 0.8), 0, Math.cos(a) * (R - w * 0.8)], o.sr || 0.16, o.spoke || o.rim || q.s2, { seg: 4 }); }
  K.lathe([[w * 0.7, R * 0.13 + 0.16], [-w * 0.7, R * 0.13 + 0.16]], o.hub || q.brass, { seg: 8, cap: true }); K.pop();
}
function castor(K, r, q) { K.push(0, 0, 0, 0, 0, Math.PI / 2); K.lathe([[0.45, r * 0.8], [0.3, r], [-0.3, r], [-0.45, r * 0.8]], q.rub, { seg: 10, cap: q.bare }); K.pop(); }
// a bone of a leg: down from its joint, a sleeve and a band on it
function bone(K, len, r0, r1, f, o = {}) {
  K.lathe([[0.3, r0 * 0.9], [0, r0], [-len * 0.5, lerp(r0, r1, 0.5)], [-len + 0.3, r1], [-len, r1 * 0.9]], f, { seg: 8, cap: true });
  if (o.knee) { K.push(0, 0, 0, 0, 0, Math.PI / 2); K.lathe([[r0 * 1.25, r0 * 1.05], [-r0 * 1.25, r0 * 1.05]], o.knee, { seg: 8, cap: true }); K.pop(); }
  if (o.band) K.lathe([[-len * 0.3, lerp(r0, r1, 0.3) * 1.18], [-len * 0.3 - (o.bh || 0.7), lerp(r0, r1, 0.35) * 1.18]], o.band, { seg: 8, cap: true });
  if (o.rod) K.rod([r0 * 1.1, -0.4, 0], [r1 * 1.05, -len * 0.62, 0], r0 * 0.24, o.rod, { seg: 4 });
}
// a six-sided lamp with somebody's light in it: its foot at x, y, z
function lantern(K, x, y, z, s, q, g, o = {}) {
  K.push(x, y, z, 0, o.ry || 0, 0, s); K.lathe([[0.35, 1.0], [0, 1.15]], o.f || q.d, { sides: 6, cap: true }); K.lathe([[2.5, 0.86], [0.35, 0.78]], { ...g, glow: o.glow ?? 1 }, { sides: 6 });
  for (let i = 0; i < 6; i++) { const a = (i + 0.5) / 6 * TAU; K.rod([Math.sin(a) * 0.86, 0.3, Math.cos(a) * 0.86], [Math.sin(a) * 0.94, 2.55, Math.cos(a) * 0.94], 0.09, o.f || q.d, { seg: 4 }); }
  K.lathe([[3.5, 0.16], [3.1, 0.4], [2.5, 1.16]], o.f || q.d, { sides: 6, bot: true }); if (o.loop) K.ring(0, 3.7, 0, 0.32, 0.08, o.f || q.d, { r: [Math.PI / 2, 0, 0] }); K.pop();
}
// strips of cloth along an edge, each a little box: a valance, a fringe
function fringe(K, a, b, n, len, f, o = {}) { for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, w = Math.hypot(b[0] - a[0], b[2] - a[2]) / n, y = Math.atan2(b[0] - a[0], b[2] - a[2]); K.box(lerp(a[0], b[0], t), lerp(a[1], b[1], t) - len * (o.wave ? 0.5 + 0.12 * (i % 2) : 0.5), lerp(a[2], b[2], t), o.th || 0.14, len * (o.wave ? 1 + 0.24 * (i % 2) : 1), w * 0.98, typeof f === 'function' ? f(i) : f, { ch: 0, r: [0, y, 0] }); } }
const strap = (K, pts, w, f) => K.chain(pts, [w, 0.16], f, { n: pts.length * 2 });
// the frame and works inside a body whose shell has gone
function guts(S, K, x, y, z, w, h, d) { if (!S.open) return; const q = S.f; K.box(x, y, z, w, h, d, q.d, { ch: 0.14, f: { front: VENT(q.d, 5, 0.6), back: VENT(q.d, 5, 0.6) } }); K.box(x, y + h * 0.1, z, w * 0.6, h * 0.7, d * 1.04, q.bare, { ch: 0.12 }); K.wires(x + w * 0.4, y, z - d * 0.4, 4, 2.0); }

const FORMS = {
  // ================================================================= the lamplighter: a tank of oil on two iron stilts, over everybody's heads
  stork(S, R) {
    const q = S.f, g = S.g, w = S.q > 1, I = S.J('hips'), C = S.J('chest'), Y = 46, A = 22, B = 21.4, stripe = PNT('#e9e2d0'), red = PNT('#b8402c');
    guts(S, I, 0, Y, 0, 4, 4, 9);
    I.push(0, Y, 0.6, Math.PI / 2, 0, 0); S.shell(I, [[6.2, 1.0], [5.6, 2.7], [4.4, 3.4], [-4.0, 3.4], [-5.4, 2.6], [-6.0, 1.2]], q.s, { seg: 12, bone: 0, salt: 1 }); for (const y of [4.2, 0.2, -3.8]) I.ring(0, y, 0, 3.5, 0.2, q.brass); I.pop();
    I.box(0, Y + 3.2, 0.6, 1.2, 0.5, 9.4, q.a, { ch: 0.08 }); I.lathe([[Y + 5.0, 0.5], [Y + 4.8, 0.95], [Y + 3.2, 0.95]].map((r) => [r[0], r[1], r[1], 0, 3.6]), q.brass, { seg: 10, top: true });
    if (w) { for (const s of [-1, 1]) { I.push(s * 3.42, Y + 0.2, 1.0, 0, -s * Math.PI / 2, 0); I.text('GAS', 0, 0.4, 0, 0.34, stripe); I.text('AND COKE CO', 0, -1.2, 0, 0.12, stripe); I.pop(); } }
    // spare globes in a rack behind, a quiver of wicks
    for (const s of [-1, 1]) { I.rod([s * 1.7, Y + 1.0, 6.0], [s * 1.7, Y - 0.4, 8.6], 0.16, q.d, { seg: 4 }); I.ball(s * 1.7, Y + 0.7, 8.0, 1.05, GLO('#fff2cf', 0.3), { seg: 8, n: 5 }); }
    I.push(2.9, Y + 1.8, 4.2, -0.35, 0, -0.2); I.lathe([[3.4, 0.95], [-1.4, 0.8]], fin('#6a4428', { k: KIND.rubber, gloss: 0.3, pat: [PAT.leather, 0, 0, 0] }), { seg: 8, bot: true }); for (let i = 0; i < 5; i++) I.rod([(i - 2) * 0.28, 1, (i % 2) * 0.4 - 0.2], [(i - 2) * 0.36, 5.4 + (i % 3) * 0.5, (i % 2) * 0.5 - 0.2], 0.12, i % 2 ? stripe : q.wood, { seg: 4 }); I.pop();
    const L = R.j('hang', 'hips', 0, Y - 3.4, 1.6); L.rod([0, 0, 0], [0, -1.6, 0], 0.08, q.d, { seg: 4 }); lantern(L, 0, -5.2, 0, 1.05, q, q.g, { loop: 1 });
    // the pole: longer than it is, with a brass hook and a flame
    const P = R.j('pole', 'hips', -4.4, Y + 1.0, -1.0); P.rod([0, -11, 0], [0, 15, 0], 0.26, q.wood, { seg: 6 }); for (const y of [-6, 2, 9]) P.lathe([[y + 0.4, 0.36], [y - 0.4, 0.36]], q.brass, { seg: 6, cap: true }); P.tube([[0, 15, 0], [0, 16.2, -0.3], [0.1, 16.8, -1.2], [0, 16.1, -1.9]], 0.2, q.brass, { seg: 4 }); P.lathe([[17.0, 0.1], [16.2, 0.34], [15.2, 0.4]], q.brass, { seg: 6, cap: true }); P.lathe([[18.4, 0.04], [17.6, 0.34], [17.0, 0.2]], GLO('#ffcf6a', 1), { seg: 6 });
    for (const y of [-2.4, 3.0]) I.rod([-3.2, Y + y * 0.4, -1.0], [-4.3, Y + 1.0 + y, -1.0], 0.2, q.d, { seg: 4 });
    const hip = {};
    for (const [n, s] of [['L', -1], ['R', 1]]) {
      hip[n] = [s * 2.5, Y - 1.6, 0.4]; const a = R.j(n + 'a', 'hips', ...hip[n]), b = R.j(n + 'b', n + 'a', 0, -A, 0), c = R.j(n + 'c', n + 'b', 0, -B, 0);
      a.push(0, 0, 0, 0, 0, Math.PI / 2); a.lathe([[1.0, 1.35], [-1.0, 1.35]], q.a, { seg: 10, cap: q.bare }); a.pop();
      for (const x of [-0.6, 0.6]) a.rod([x, 0, 0], [x * 0.8, -A, 0], 0.27, q.d, { seg: 4 }); for (let i = 0; i < 8; i++) { if (S.lost(30 + i)) continue; a.rod([-0.6, -1.6 - i * 2.5, 0], [0.56, -3.4 - i * 2.5, 0], 0.13, q.d, { seg: 4 }); }
      b.push(0, 0, 0, 0, 0, Math.PI / 2); b.lathe([[0.95, 1.05], [-0.95, 1.05]], q.brass, { seg: 10, cap: q.d }); b.pop();
      for (let i = 0; i < 6; i++) b.lathe([[-0.6 - i * 3.3, 0.62 - i * 0.045], [-3.9 - i * 3.3, 0.58 - i * 0.045]], i % 2 ? red : stripe, { seg: 8, cap: true });
      c.lathe([[0.6, 0.5], [-0.4, 0.62]], q.d, { seg: 8, cap: true }); for (const e of [-0.5, 0, 0.5]) c.chain([[0, -0.1, 0], [Math.sin(e) * 1.5, 0.1, -Math.cos(e) * 1.6], [Math.sin(e) * 2.8, -0.9, -Math.cos(e) * 3.0]], (t) => [0.5 - t * 0.14, 0.42], q.d, { n: 3 }); c.chain([[0, 0, 0], [0, -0.9, 1.9]], [0.46, 0.4], q.d, { n: 2 });
    }
    C.tube([[0, -1.6, 1.4], [0, 0.6, 1.0], [0, 2.4, 0.2], [0, 4.2, 0]], 0.62, RIB(q.d), { seg: 6 });
    return { hipsH: Y + 2, chestH: 4.6, post: [0, -4.6], sh: [2.6, 1, 0], view: [0, 66],
      go(J, z) {
        const sink = (1 - z.on) * 27, C1 = 62; J.hips.position.set(Math.sin(z.gone / C1 * TAU) * 0.5 * z.k, -0.9 - sink + Math.cos(z.gone / C1 * TAU * 2) * 0.55 * z.k, 0); J.hips.rotation.set(0.03 * z.k + 0.1 * (1 - z.on), 0, Math.sin(z.gone / C1 * TAU) * 0.018 * z.k);
        for (const [n, s, o] of [['L', -1, 0], ['R', 1, 0.5]]) { const [d, u] = tread(z.gone, C1, o, 0.6, 9, z.k); plant(J, n, hip[n], A, B, hip[n][0] + s * 0.4, down(J, 0.95 + u), hip[n][2] + d, -1, 0); }
        const up = z.work, th = z.t * 2.4; J.pole.rotation.set(0.12 + up * (0.55 + 0.1 * Math.sin(th)), 0, 0.03 + up * 0.12 * Math.sin(th * 0.7)); J.pole.position.y = 47 + up * 5; J.hang.rotation.set(clamp(-z.v * 0.004, -0.4, 0.4) + Math.sin(z.t * 1.9) * 0.05, 0, Math.sin(z.gone / C1 * TAU) * 0.12 * z.k);
      } };
  },

  // ================================================================= the pane crab: eight cups, a squeegee, a sponge, and a bucket of suds on its back
  crab(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), Y = 6.4, foam = fin('#f4f8fb', { k: KIND.rubber, gloss: 0.3 }), blue = GLO('#5fb8e8', 0.12);
    guts(S, I, 0, Y, 0.4, 8, 2.2, 5);
    S.plate(I, 1, 0, Y + 0.3, 0.2, 13.2, 3.2, 9.2, q.s, { ch: 1.1, t: [0.82, 0.78] }); I.box(0, Y - 1.0, 0.2, 11.6, 1.2, 8.0, q.s2, { ch: 0.5 }); I.box(0, Y + 0.05, 0.2, 13.5, 0.5, 9.5, q.a, { ch: 0.24 });
    if (w) { for (const s of [-1, 1]) for (let i = 0; i < 3; i++) I.box(s * (2.1 + i * 1.5), Y + 2.0, 0.8 + i * 0.3, 0.9, 0.3, 4.6 - i * 0.9, q.s2, { ch: 0.1 }); I.text('PANES', 0, Y + 0.7, -4.4, 0.3, q.lite); I.text(String(10 + S.seed % 89), 0, Y + 0.6, 4.75, 0.34, q.lite, { r: [0, Math.PI, 0] }); }
    // the bucket, the suds in it, a bottle each side of it
    I.lathe([[Y + 5.6, 2.9], [Y + 1.6, 2.2]].map((r) => [r[0], r[1], r[1], 0, 2.4]), MET('#a9b4bb'), { seg: 14, bot: true }); I.ring(0, Y + 5.6, 2.4, 2.9, 0.2, q.bare); for (let i = 0; i < 9; i++) { const n = S.n2; I.ball((n(i, 1, 1) - 0.5) * 4.2, Y + 5.6 + n(i, 2, 2) * 0.8, 2.4 + (n(i, 3, 3) - 0.5) * 4.2, 0.6 + n(i, 4, 4) * 0.6, foam, { seg: 6, n: 4 }); }
    for (const s of [-1, 1]) { I.lathe([[Y + 5.2, 0.3], [Y + 4.6, 0.34], [Y + 4.2, 0.72], [Y + 1.7, 0.72]].map((r) => [r[0], r[1], r[1], s * 4.3, 1.4]), blue, { seg: 8, cap: true }); I.box(s * 4.3, Y + 5.5, 1.2, 0.7, 0.4, 1.2, q.a, { ch: 0.08 }); }
    I.box(3.0, Y + 2.1, -2.0, 2.2, 0.6, 1.6, CLO('#e8d24a'), { ch: 0.1, r: [0, 0.3, 0] });
    // the tools in front: a squeegee on one arm, a sponge on the other
    const Q = R.j('sq', 'hips', -4.6, Y + 0.4, -4.0), P = R.j('sp', 'hips', 4.6, Y + 0.4, -4.0);
    for (const K of [Q, P]) { K.ball(0, 0, 0, 0.95, q.d, { seg: 8, n: 5 }); K.chain([[0, 0, 0], [0, 2.4, -1.6], [0, 2.8, -4.4]], [0.9, 0.9], q.s2, { n: 4 }); K.ball(0, 2.4, -1.7, 0.75, q.d, { seg: 6, n: 4 }); }
    Q.box(0, 2.8, -5.0, 6.6, 0.7, 0.8, q.brass, { ch: 0.12 }); Q.box(0, 2.8, -5.7, 6.4, 0.24, 0.9, q.rub, { ch: 0 }); P.box(0, 2.8, -5.3, 3.4, 2.4, 1.7, fin('#e8c23a', { k: KIND.cloth, gloss: 0.05, pat: [PAT.dots, 0.7, 0, 0] }), { ch: 0.3 }); for (let i = 0; i < 4; i++) P.ball((i - 1.5) * 0.9, 1.7 + (i % 2) * 0.3, -6.0, 0.4, foam, { seg: 5, n: 3 });
    const hip = {}, foot = {}, A = 6.6, B = 6.6;
    for (const [m, s] of [['L', -1], ['R', 1]]) for (let i = 0; i < 4; i++) {
      const n = m + i, z = -3.2 + i * 2.3; hip[n] = [s * 5.4, Y - 0.2, z]; foot[n] = [s * (11.6 + (i === 1 || i === 2 ? 1.2 : 0)), 1.0, z * 2.3 + (i - 1.5) * 0.4];
      const a = R.j(n + 'a', 'hips', ...hip[n]), b = R.j(n + 'b', n + 'a', 0, -A, 0), c = R.j(n + 'c', n + 'b', 0, -B, 0);
      bone(a, A, 0.72, 0.5, q.s, { knee: q.d }); bone(b, B, 0.52, 0.3, q.s2, { knee: q.brass }); c.lathe([[0.7, 0.34], [0.2, 0.5], [-0.5, 1.2], [-0.8, 1.3]], RUB('#b5533a'), { seg: 10 }); c.lathe([[0.9, 0.26], [0.4, 0.42]], q.bare, { seg: 6, cap: true });
    }
    return { hipsH: Y + 2.0, chestH: 1.6, post: [0, -2.4], sh: [3.6, 0.2, 0], view: [-9, 25],
      go(J, z, m) {
        const C1 = 15, c = z.climb; m.root.rotation.x = c * Math.PI / 2; m.root.position.z = -c * 8.6 * m.s; m.root.position.y = c * 3 * m.s;
        const b = Math.sin(z.gone / C1 * TAU * 2) * 0.35 * z.k; J.hips.position.set(0, b - (1 - z.on) * 4.4, 0); J.hips.rotation.set(0, 0, Math.sin(z.gone / C1 * TAU) * 0.03 * z.k);
        for (const [g, s] of [['L', -1], ['R', 1]]) for (let i = 0; i < 4; i++) { const n = g + i, [d, u] = tread(z.gone, C1, (i % 2 ? 0.5 : 0) + (s > 0 ? 0.5 : 0) + i * 0.06, 0.56, 3.0, z.k); plant(J, n, hip[n], A, B, foot[n][0], down(J, foot[n][1] + u), foot[n][2] + d, 1); }
        const k = z.work, r = z.t * 3.6; J.sq.rotation.set(-0.1 + 0.12 * Math.sin(r * 0.5) - k * 0.2, k * Math.sin(r) * 0.75, 0); J.sp.rotation.set(-0.1 - k * 0.15 + k * 0.3 * Math.cos(r * 1.7), -k * Math.sin(r * 1.7) * 0.4, 0);
      } };
  },

  // ================================================================= the mop snail: a bucket coiled up on a wet foot
  snail(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), skin = RUB('#b79fae', { gloss: 0.8 }), skin2 = RUB('#9c8496', { gloss: 0.7 }), cy = 9.6, cz = 3.2;
    // the foot, in five that ripple
    for (let i = 0; i < 6; i++) { const z = -8.6 + i * 4.0, wd = [6.4, 8.4, 8.8, 8.0, 5.6, 2.6][i]; const K = R.j('f' + i, 'root', 0, 0, z); K.box(0, 1.15, 0, wd, 2.3, 4.2, skin, { ch: 0.7, t: [0.74, 1] }); K.box(0, 0.32, 0, wd + 1.4, 0.64, 4.1, skin2, { ch: 0.26 }); for (const s of [-1, 1]) K.ball(s * wd * 0.28, 1.9, 0, 0.5, skin2, { seg: 5, n: 3 }); }
    // the shell: a hose of enamelled tin wound on itself, a drum in the middle of it
    guts(S, I, 0, cy, cz, 3.2, 6, 6);
    const N = 34, turns = 2.15; let k = 0;
    for (let i = 0; i < N; i++) {
      if (S.lost(40 + i)) continue; const t0 = i / N, a = -0.9 - t0 * turns * TAU, r = lerp(6.4, 0.7, Math.pow(t0, 0.86)), th = lerp(2.9, 1.1, t0), y = cy + Math.sin(a) * r * 1.0, z = cz + Math.cos(a) * r;
      I.push(0, y, z, -a, 0, 0); I.box(0, 0, 0, th * 2.3 + 0.5 * (i % 2), th * (i % 2 ? 1.04 : 0.98), TAU * r * turns / N * 1.26 + 0.7, i % 6 === 5 ? q.a : i % 2 ? q.s : q.s2, { ch: 0.4 }); I.pop(); k++;
    }
    void k; for (const s of [-1, 1]) { I.push(s * 1.9, cy, cz, 0, 0, Math.PI / 2); I.lathe([[0.5, 1.5], [-0.5, 1.5]], q.brass, { seg: 10, cap: true }); I.pop(); }
    I.box(0, 3.0, cz, 5.4, 1.6, 9.0, skin, { ch: 0.6 });
    // the wringer on top, and the sign it carries for the rest of us
    const W = R.j('crank', 'hips', 2.6, cy + 8.0, cz); W.push(0, 0, 0, 0, 0, Math.PI / 2); W.lathe([[0.4, 0.6], [-1.0, 0.6]], q.bare, { seg: 8, cap: true }); W.pop(); W.rod([1.2, 0, 0], [1.2, 2.6, 0], 0.2, q.bare, { seg: 4 }); W.rod([1.1, 2.6, 0], [2.8, 2.6, 0], 0.34, q.wood, { seg: 6 });
    for (const e of [-0.8, 0.8]) { I.push(0, cy + 8.0 + e * 0.55, cz + e, 0, 0, Math.PI / 2); I.lathe([[2.4, 0.62], [-2.4, 0.62]], q.lite, { seg: 8, cap: true }); I.pop(); }
    I.push(0, cy + 1.0, cz + 8.9, -0.22, Math.PI, 0); I.box(0, 0, 0, 5.4, 7.0, 0.3, PNT('#f0c81e'), { ch: 0.1, t: [0.72, 1] }); if (w) { I.text('WET', 0, 0.2, -0.18, 0.34, PNT('#1d1a14')); I.text('FLOOR', 0, -1.9, -0.18, 0.24, PNT('#1d1a14')); I.bits(['..#..', '..#..', '..#..', '.....', '..#..'], 0, 2.2, -0.18, 0.34, { '#': PNT('#1d1a14') }); } I.pop();
    // the neck of it, and the strings of the mop under its chin
    const N2 = R.j('neck', 'hips', 0, 2.2, -7.6); N2.chain([[0, -0.4, 1.8], [0, 2.4, 0.4], [0, 5.4, -0.9], [0, 7.6, -1.0]], (t) => [5.2 - t * 2.6, 4.4 - t * 2.0], skin, { n: 6 });
    const M = R.j('mop', 'root', 0, 3.0, -10.4); M.box(0, 0, 0, 7.4, 0.9, 1.1, q.wood, { ch: 0.16 }); for (let i = 0; i < 15; i++) { const x = (i - 7) * 0.52, n = S.n2(i, 3, 3); M.chain([[x, -0.3, 0], [x * 1.04, -1.5, -0.7 - n * 0.4], [x * 1.12, -2.86, -1.2 - n * 0.9]], [0.46, 0.4], HAIR(i % 3 ? '#d6d2c6' : '#b9b5aa'), { n: 3 }); }
    return { hipsH: 9.6, chestH: 1.4, post: [0, -8.6], sh: [2.8, 0, 0], view: [-4, 28],
      go(J, z) {
        for (let i = 0; i < 6; i++) { const f = J['f' + i], a = Math.sin(z.gone * 0.62 - i * 1.15) * z.k + Math.sin(z.t * 1.1 - i) * 0.12; f.scale.y = 1 + a * 0.2; f.position.y = Math.max(0, a) * 0.22; }
        J.hips.rotation.set(0, Math.sin(z.t * 0.7) * 0.02, Math.sin(z.gone * 0.31) * 0.05 * z.k); J.hips.position.set(0, -1.4 * (1 - z.on), 0); J.mop.rotation.y = Math.sin(z.t * 3.4) * 0.34 * z.work + Math.sin(z.gone * 0.2) * 0.08; J.mop.position.x = Math.sin(z.t * 3.4) * 2.4 * z.work; J.crank.rotation.x -= z.dt * 5 * z.work; J.neck.rotation.x = (1 - z.on) * 0.3;
      } };
  },

  // ================================================================= the samovar: four litres, always hot, and twelve glasses
  samovar(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), C = S.J('chest'), br = MET('#c99a45', { gloss: 0.75 }), br2 = MET('#a87a34', { gloss: 0.6 }), red = CLO('#a3322c', { pat: [PAT.knit, 0, 0, 0] });
    guts(S, I, 0, 14, 0, 6, 9, 6);
    // the cart it is on: a round tray with a gallery, two pram wheels and a small one ahead
    I.lathe([[7.2, 9.4], [6.4, 9.6]], q.s, { seg: 16, cap: true }); I.ring(0, 8.7, 0, 9.3, 0.16, br); for (let i = 0; i < 14; i++) { const a = i / 14 * TAU; I.rod([Math.sin(a) * 9.3, 7.2, Math.cos(a) * 9.3], [Math.sin(a) * 9.3, 8.7, Math.cos(a) * 9.3], 0.1, br, { seg: 4 }); }
    for (const s of [-1, 1]) { I.tube([[s * 5.5, 6.4, 5.6], [s * 7.0, 5.0, 4.6], [s * 7.6, 4.9, 2.2]], 0.3, q.d, { seg: 4 }); const K = R.j(s < 0 ? 'wl' : 'wr', 'root', s * 8.4, 5.0, 2.4); wheel(K, 5.0, 1.0, q, { n: 10, rim: q.a, spoke: q.a, hub: br }); }
    I.rod([0, 6.4, -6.6], [0, 2.6, -7.2], 0.36, q.d, { seg: 6 }); { const K = R.j('wf', 'root', 0, 1.7, -7.2); castor(K, 1.7, q); }
    // the urn
    S.shell(I, [[25.0, 3.4], [24.4, 4.6], [23.2, 4.8], [22.6, 4.0], [20.6, 5.2], [17.6, 6.1], [14.0, 5.6], [11.6, 3.8], [10.6, 2.9], [9.6, 3.5], [8.6, 4.5], [7.2, 4.6]], br, { seg: 14, bone: 0, salt: 1, fu: 7, fv: 5 });
    for (const y of [22.4, 19.4, 11.2]) I.ring(0, y, 0, y === 19.4 ? 5.7 : y === 22.4 ? 4.2 : 3.6, 0.22, br2);
    for (const s of [-1, 1]) { I.tube([[s * 5.0, 20.4, 0], [s * 7.6, 21.2, 0], [s * 8.2, 18.6, 0], [s * 5.8, 16.4, 0]], 0.28, br2, { seg: 5 }); I.rod([s * 7.8, 20.6, 0], [s * 8.0, 19.0, 0], 0.5, q.wood, { seg: 6 }); }
    if (w) { for (let i = -1; i <= 1; i++) I.disc(i * 2.4, 17.8 - Math.abs(i) * 0.2, -5.85 + Math.abs(i) * 0.7, 0.86, br2, { r: [0, -i * 0.4, 0], th: 0.2 }); I.text('1898', 0, 15.3, -5.95, 0.2, q.ink); }
    I.box(0, 8.9, -4.2, 3.2, 1.8, 0.7, q.d, { ch: 0.1 }); for (let i = 0; i < 4; i++) I.box((i - 1.5) * 0.72, 8.9, -4.62, 0.34, 1.2, 0.1, GLO('#ff8a3a', 1), { ch: 0 });
    I.rod([2.4, 23.6, 2.4], [2.6, 29.0, 2.8], 0.8, br2, { seg: 8 }); { const K = R.j('lid', 'hips', 2.6, 29.2, 2.8); K.lathe([[1.1, 0.12], [0.8, 0.4], [0.1, 1.2]], br, { seg: 8, bot: true }); }
    // the tap: a brass bird with a wooden key
    const T = R.j('tap', 'hips', 0, 12.6, -5.2); I.rod([0, 12.6, -4.4], [0, 12.6, -8.0], 0.42, br2, { seg: 6 }); I.rod([0, 12.8, -7.8], [0, 10.9, -8.2], 0.36, br2, { seg: 6, r2: 0.28 }); T.push(0, 0.5, -1.4); T.lathe([[1.5, 0.24], [0, 0.34]], br, { seg: 6, cap: true }); T.box(0, 1.7, 0, 2.2, 0.5, 0.5, q.wood, { ch: 0.12 }); T.pop();
    // the glasses, each in its holder
    const G = R.j('cups', 'hips', 0, 7.2, 0); for (let i = 0; i < 9; i++) { const a = (i + 0.5) / 9 * TAU * 0.86 + 0.44, x = Math.sin(a) * 7.4, z = -Math.cos(a) * 7.4; if (S.lost(60 + i)) continue; G.lathe([[2.5, 0.78], [0.2, 0.66]].map((r) => [r[0], r[1], r[1], x, z]), GLO(i % 3 ? '#b8651f' : '#e9eef0', 0.06), { seg: 8, cap: true }); G.lathe([[1.4, 0.86], [0.0, 0.8]].map((r) => [r[0], r[1], r[1], x, z]), MET('#c9ced3'), { seg: 8, cap: true }); G.ring(x + Math.sin(a) * 1.0, 0.9, z - Math.cos(a) * 1.0, 0.44, 0.1, MET('#c9ced3'), { r: [Math.PI / 2, -a, 0] }); }
    // a cosy round the neck
    C.lathe([[1.5, 1.5], [0.9, 2.5], [-0.2, 2.8]], red, { seg: 12 }); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU; C.ball(Math.sin(a) * 2.5, 0.0, Math.cos(a) * 2.5, 0.5, i % 2 ? CLO('#f0e4c4') : red, { seg: 5, n: 3 }); }
    return { hipsH: 25.0, chestH: 1.8, post: [0, 0], sh: [5.0, -2, 0], view: [-1, 36],
      go(J, z) {
        spinTo(J.wl, 'x', -z.gone / 5.0); spinTo(J.wr, 'x', -z.gone / 5.0); spinTo(J.wf, 'x', -z.gone / 1.7); const r = Math.sin(z.gone * 0.9) * 0.012 * z.k; J.hips.rotation.set(r, 0, Math.sin(z.gone * 0.31) * 0.02 * z.k); J.hips.position.set(0, Math.abs(Math.sin(z.gone * 0.45)) * 0.22 * z.k, 0);
        J.cups.rotation.y = Math.sin(z.t * 31) * 0.006 * z.k; J.lid.position.y = 29.2 + (z.on > 0.3 ? Math.max(0, Math.sin(z.t * 7.3) * Math.sin(z.t * 2.9)) * 0.7 : 0); J.lid.rotation.z = Math.sin(z.t * 11) * 0.14 * z.on; J.tap.rotation.y = z.work * 1.35;
      } };
  },

  // ================================================================= the pillar box: cast iron, at a waddle
  pillar(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), C = S.J('chest'), blk = PNT('#1d1b1e', { gloss: 0.5 }), gold = MET('#d2a645', { gloss: 0.7 });
    guts(S, I, 0, 12, 0, 6, 12, 6);
    for (const [n, s] of [['fl', -1], ['fr', 1]]) { const K = R.j(n, 'root', s * 3.1, 0, 0); K.box(0, 1.3, 0, 5.9, 2.6, 11.6, blk, { ch: 1.3, t: [0.94, 0.94] }); K.box(0, 0.24, 0, 6.2, 0.5, 11.9, q.rub, { ch: 0.2 }); K.lathe([[3.4, 1.0], [2.4, 1.3]], q.d, { seg: 8, cap: true }); }
    S.shell(I, [[22.2, 6.0], [21.6, 6.1], [4.4, 6.1], [3.4, 6.5], [2.9, 6.5]], q.s, { seg: 14, bone: 0, salt: 1, fu: 7, fv: 6, bot: q.d }); I.ring(0, 4.0, 0, 6.4, 0.26, blk);
    // the cap: a fluted lid that overhangs
    I.lathe([[25.0, 2.2], [24.4, 5.4], [23.2, 7.1], [22.6, 7.2], [22.1, 6.4]], q.s, { seg: 14, top: true }); for (let i = 0; i < 16; i++) { const a = i / 16 * TAU; I.box(Math.sin(a) * 6.95, 22.9, -Math.cos(a) * 6.95, 0.8, 0.9, 0.5, q.s2, { ch: 0.1, r: [0, -a, 0] }); }
    // the slot, under its hood; the door; when they come for it
    I.box(0, 18.8, -5.95, 6.2, 0.7, 0.9, q.s, { ch: 0.2 }); I.box(0, 17.7, -5.95, 5.4, 1.1, 0.5, blk, { ch: 0.05 }); { const K = R.j('flap', 'hips', 0, 18.2, -6.24); K.box(0, -0.5, 0, 5.2, 1.0, 0.16, gold, { ch: 0.05 }); }
    I.box(0, 10.4, -5.98, 6.6, 10.4, 0.34, q.s, { ch: 0.12 }); I.box(0, 10.4, -6.1, 6.0, 9.8, 0.24, q.s2, { ch: 0.1 }); I.disc(-2.3, 10.4, -6.3, 0.42, gold, { th: 0.16 }); I.box(-2.3, 10.2, -6.4, 0.14, 0.5, 0.05, blk, { ch: 0 });
    if (w) { I.box(0.7, 13.0, -6.26, 3.7, 3.0, 0.1, PNT('#f3efe2'), { ch: 0.03 }); I.text('POST', 0.7, 13.9, -6.34, 0.18, PNT('#1c2a55')); I.text('NEXT 5', 0.7, 12.6, -6.34, 0.13, q.red); I.bits(['#.#.#', '#####', '.###.', '#...#', '.###.'], 0.4, 8.4, -6.26, 0.62, { '#': gold }); }
    // the bag on its hip, and what will not go in it; the bell
    const L = fin('#7a4c2a', { k: KIND.rubber, gloss: 0.35, pat: [PAT.leather, 0, 0, 0] }); I.push(6.6, 9.0, 0.4, 0, 0, 0.06); I.box(0, 0, 0, 2.2, 5.4, 6.2, L, { ch: 0.4 }); I.box(1.0, 1.0, 0, 0.5, 3.6, 6.4, fin('#6a4022', { k: KIND.rubber, gloss: 0.35 }), { ch: 0.16 }); I.box(1.34, -0.4, 0, 0.16, 0.7, 0.8, gold, { ch: 0.03 }); for (let i = 0; i < 4; i++) I.box(-0.1 + (i % 2) * 0.5, 3.1 + (i % 3) * 0.3, (i - 1.5) * 1.3, 0.16, 2.0, 1.9, PNT(i % 2 ? '#efe6cf' : '#e4ecf4'), { ch: 0, r: [0.1 * (i - 1), 0, 0.06] }); I.pop();
    strap(I, [[6.2, 11.6, -2.6], [3.4, 16.4, -5.4], [-2.6, 20.6, -5.2], [-5.6, 21.6, -1.0]], 0.9, L); I.lathe([[21.6, 0.2], [21.4, 0.7], [20.8, 0.9]].map((r) => [r[0], r[1], r[1], -6.4, -2.2]), gold, { seg: 8 });
    C.lathe([[0.9, 1.6], [-0.2, 2.1]], blk, { seg: 10 });
    return { hipsH: 25.0, chestH: 1.4, post: [0, 0], sh: [6.2, -3.4, 0], view: [-1, 37],
      go(J, z) {
        const p = z.gone / 15 * TAU, a = Math.sin(p) * z.k; J.hips.rotation.set(0.02 * z.k - (1 - z.on) * 0.05, -a * 0.2, a * 0.15); J.hips.position.set(-a * 0.5, Math.abs(a) * 0.5, 0);
        for (const [n, s] of [['fl', -1], ['fr', 1]]) { const f = J[n], up = Math.max(0, -s * Math.sin(p)) * z.k; f.position.y = up * 2.2; f.position.z = s * Math.cos(p) * 1.8 * z.k; f.rotation.z = -s * up * 0.05; }
        const t = z.talk > 0.05 ? z.talk * 0.8 : 0; J.flap.rotation.x = -Math.max(t, z.work * (0.6 + 0.5 * Math.sin(z.t * 5)));
      } };
  },

  // ================================================================= the bin toad: squats, waits, has it before it lands
  toad(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), tin = MET('#8f979c', { gloss: 0.4 });
    guts(S, I, 0, 7, 1, 9, 5, 7);
    // the belly is a dustbin: ribbed tin with a mouth right across it
    S.shell(I, [[10.6, 8.1, 7.0], [9.8, 8.4, 7.4], [6.0, 8.2, 7.2], [3.0, 6.6, 6.0], [2.2, 5.2, 4.8]], RIB(q.s, 1.1), { seg: 14, bone: 0, salt: 1, fu: 7, fv: 4, bot: q.d }); I.ring(0, 10.4, 0, 8.4, 0.32, tin, { Rz: 7.4 });
    I.box(0, 7.3, -6.7, 13.0, 3.0, 1.6, q.dk, { ch: 0.2 }); for (let i = 0; i < 7; i++) { const n = S.n2; I.box((n(i, 1, 1) - 0.5) * 9, 6.4 + n(i, 2, 2) * 1.0, -6.9, 1.6, 1.2, 0.9, [PNT('#e8e0c8'), PNT('#b8402c'), tin, PNT('#3a6fb0'), PNT('#d8c23a')][i % 5], { ch: 0.1, r: [n(i, 3, 3), n(i, 4, 4), n(i, 5, 5)] }); }
    const Jw = R.j('jaw', 'hips', 0, 6.0, -5.6); Jw.box(0, 0.6, -1.9, 13.4, 3.4, 1.4, q.s, { ch: 0.5, t: [1.04, 1] }); Jw.box(0, 2.3, -2.0, 13.6, 0.5, 1.6, q.s2, { ch: 0.16 }); if (w) Jw.text('THANK YOU', 0, 0.5, -2.66, 0.24, q.lite);
    // the lid: two lamps for eyes, where a toad has them
    I.lathe([[13.4, 3.0, 2.8], [12.8, 6.4, 5.6], [11.4, 8.4, 7.4], [10.8, 8.6, 7.5]], tin, { seg: 14, top: true }); for (const s of [-1, 1]) { I.ball(s * 5.4, 12.6, -3.8, [2.0, 1.9, 2.0], q.s, { seg: 10, n: 6 }); I.disc(s * 5.5, 12.9, -5.7, 1.25, q.bare, { th: 0.4 }); I.disc(s * 5.5, 12.9, -5.95, 0.95, q.g, { th: 0.1 }); I.box(s * 5.5, 12.9, -6.03, 0.32, 1.3, 0.05, q.dk, { ch: 0 }); }
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) I.ball(s * (3.6 + (i % 2) * 2.4), 12.7 - (i % 2) * 0.7, 1.0 + i * 1.3, 0.55 + (i % 3) * 0.16, q.s2, { seg: 5, n: 3 });
    if (w) { I.push(0, 6.8, 7.34, 0, Math.PI, 0); I.text('KEEP IT', 0, 1.1, 0, 0.32, q.lite); I.text('TIDY', 0, -1.0, 0, 0.32, q.lite); I.pop(); }
    // the tongue: rolled up behind the lip till it is wanted
    const T = R.j('tongue', 'hips', 0, 6.8, -6.0); T.box(0, 0, -0.5, 2.2, 0.36, 1.0, RUB('#c2484c', { gloss: 0.8 }), { ch: 0 }); const P = R.j('pad', 'hips', 0, 6.8, -6.0); P.ball(0, 0, 0, [1.7, 0.8, 1.5], RUB('#d65a5c', { gloss: 0.9 }), { seg: 8, n: 5 });
    const hip = {}, A = 9.4, B = 9.4;
    for (const [n, s] of [['L', -1], ['R', 1]]) {
      hip[n] = [s * 6.8, 6.2, 4.4]; const a = R.j(n + 'a', 'hips', ...hip[n]), b = R.j(n + 'b', n + 'a', 0, -A, 0), c = R.j(n + 'c', n + 'b', 0, -B, 0);
      bone(a, A, 1.75, 1.15, q.s, { knee: q.d, rod: q.bare }); bone(b, B, 1.05, 0.62, q.s2, { knee: tin }); c.box(0, 0.1, -1.8, 3.4, 0.6, 5.2, q.rub, { ch: 0.24, b: [1, 1] }); for (const e of [-1.2, 0, 1.2]) c.box(e, 0.25, -4.6, 0.8, 0.5, 1.6, q.s2, { ch: 0.14 });
      const f = R.j(n + 'f', 'hips', s * 5.6, 4.4, -4.2); bone(f, 3.9, 0.95, 0.7, q.s, { knee: q.d }); f.box(0, -4.0, -0.9, 2.2, 0.5, 2.8, q.rub, { ch: 0.2 });
    }
    return { hipsH: 13.0, chestH: 1.5, post: [0, 0.6], sh: [6.4, -2, 0], view: [-6, 26],
      go(J, z) {
        const [h, dz, sq, pit, air] = hop(z.gone, 38, 10, z.k), rest = 1 - z.on; J.hips.position.set(0, h - sq * 2.2 - rest * 1.8 + Math.sin(z.t * 1.6) * 0.18 * z.on, dz); J.hips.rotation.set(pit, 0, 0);
        for (const [n, s] of [['L', -1], ['R', 1]]) { const y = down(J, lerp(0.6, h - 3.5, air)), zz = lerp(0.6, 13.5, air) - dz * (1 - air) * 0; plant(J, n, hip[n], A, B, hip[n][0] + s * lerp(4.6, 1.2, air), y, zz, 1); J[n + 'f'].rotation.set(lerp(0.12, -0.9, air) + sq * 0.3, 0, s * 0.14); J[n + 'f'].position.y = 4.4 + sq * 1.4; }
        const lick = z.act === 'lick' ? clamp(Math.sin(clamp(z.at / 0.55) * Math.PI)) : 0, open = Math.max(lick > 0.01 ? 1 : 0, z.work * (0.5 + 0.5 * Math.sin(z.t * 6)) * 0.6, z.talk * 0.7); J.jaw.rotation.x = lerp(J.jaw.rotation.x, open * 0.6, 0.35);
        J.tongue.scale.z = 1 + lick * 34; J.tongue.visible = J.pad.visible = lick > 0.02; J.pad.position.z = -6.4 - lick * 34; J.pad.position.y = J.tongue.position.y;
      } };
  },

  // ================================================================= the night moth: canvas, fur, and a searchlight
  moth(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), up = 43, fur = fin(S.shellHex, { k: KIND.hair, gloss: 0.05, pat: [PAT.fur, 0, 0, 0] }), fur2 = fin(shadeHex(S.shellHex, 1.22), { k: KIND.hair, gloss: 0.05, pat: [PAT.fur, 0, 0, 0] }), canvas = CLO(S.P.s2 || '#b9a27c', { pat: [PAT.weave, 0, 0, 0] }), dark = CLO(shadeHex(S.P.s2 || '#b9a27c', 0.62)), ochre = CLO(S.P.a || '#c98a2e');
    guts(S, I, 0, up, 0, 3, 3, 6);
    I.push(0, up, 0, Math.PI / 2, 0, 0); S.shell(I, [[4.6, 1.8], [3.6, 3.2], [1.0, 3.6], [-2.2, 3.1], [-3.4, 2.0]], fur, { seg: 10, bone: 0, salt: 1 }); for (let i = 0; i < 5; i++) I.lathe([[-3.3 - i * 1.9, 2.4 - i * 0.32], [-5.0 - i * 1.9, 2.3 - i * 0.32]], i % 2 ? fur2 : VENT(q.d, 6, 0.6), { seg: 8, cap: true }); I.lathe([[-12.6, 0.8], [-13.6, 0.3]], q.brass, { seg: 6, cap: true }); I.pop();
    I.ball(0, up + 1.6, -3.6, [3.5, 2.5, 2.2], fur2, { seg: 10, n: 5 }); if (w) { I.push(0, up + 3.64, 0.4, -Math.PI / 2, 0, 0); LOGO(I, S, 'eye', 0, 0, 0, 2.6); I.pop(); }
    // the lamp under its chin
    const L = R.j('lamp', 'hips', 0, up - 3.4, -3.4); L.rod([0, 1.4, 0], [0, 0, 0], 0.3, q.d, { seg: 6 }); L.push(0, -1.2, -0.4, Math.PI / 2 - 0.35, 0, 0); L.lathe([[1.8, 0.9], [0.8, 1.5], [-1.6, 2.3]], q.d, { seg: 12, top: true }); L.lathe([[-1.2, 2.0], [-1.5, 0.02]], GLO('#fff6d8', 1), { seg: 12 }); L.pop();
    // the wings: canvas on ribs, and an eye on each that has nothing behind it
    const wing = (n, s, z, len, wd, spot) => {
      const K = R.j(n, 'hips', s * 2.2, up + 1.8, z); K.ball(0, 0, 0, 0.8, q.brass, { seg: 6, n: 4 });
      const pts = [[0, 0], [len * 0.55, -wd * 0.5], [len, -wd * 0.42], [len * 0.94, wd * 0.28], [len * 0.5, wd * 0.62], [0, wd * 0.3]];
      for (let i = 0; i < 5; i++) { if (S.lost(20 + i + (z > 0 ? 6 : 0))) continue; const a = pts[i], b = pts[i + 1], f = i % 2 ? dark : canvas, y = 0.06; for (const e of [1, -1]) { const A = [0.4 * s, e * y, 0], B = [s * a[0], e * y, a[1]], C = [s * b[0], e * y, b[1]]; if (e * s > 0) K.tri3 ? K.quad(A, C, B, B, f, [0, 0, 3, 0, 0, 3, 0, 3], [4, 4]) : 0; else K.quad(A, B, C, C, f, [0, 0, 3, 0, 0, 3, 0, 3], [4, 4]); } }
      for (const p of pts.slice(1, 5)) K.chain([[0, 0.1, 0], [s * p[0], 0.1, p[1]]], [0.3, 0.3], q.wood, { n: 3 }); for (let i = 1; i < 4; i++) K.chain([[s * pts[i][0], 0.1, pts[i][1]], [s * pts[i + 1][0], 0.1, pts[i + 1][1]]], [0.22, 0.22], q.d, { n: 2 });
      if (spot) for (const e of [1, -1]) for (const [r, f, d] of [[2.7, dark, 0.14], [2.2, ochre, 0.18], [1.4, CLO('#17141a'), 0.22], [0.5, GLO('#fff4d0', 0.5), 0.26]]) K.disc(s * len * 0.62, e * d, wd * 0.02 - 0.2, r, f, { r: [e * Math.PI / 2, 0, 0], th: 0.05 });
    };
    for (const s of [-1, 1]) { wing(s < 0 ? 'wl' : 'wr', s, -1.6, 21, 11, 1); wing(s < 0 ? 'hl' : 'hr', s, 1.8, 14, 10, 0); }
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) I.tube([[s * 1.8, up - 2.6, -2 + i * 1.8], [s * 3.6, up - 4.4, -2.4 + i * 2.0], [s * 3.0, up - 7.0, -1.8 + i * 2.1]], 0.2, q.d, { seg: 4 });
    return { hipsH: up + 2.6, chestH: 1.2, post: [0, -4.8], lift: up - 7, sh: [2.6, -1, 1], view: [up - 23, up + 23],
      go(J, z) {
        const a = z.on, y = -(1 - a) * (up - 7.4) + Math.sin(z.t * 1.7) * 1.4 * a + Math.sin(z.t * 0.63) * 0.9 * a; J.hips.position.set(Math.sin(z.t * 0.9) * 1.2 * a, y, 0); J.hips.rotation.set(-0.08 * a - z.k * 0.16, 0, clamp(-z.turn * 0.25, -0.4, 0.4) + Math.sin(z.t * 1.1) * 0.05 * a);
        const f = Math.sin(z.t * 30) * 0.7 * a, f2 = Math.sin(z.t * 30 - 0.7) * 0.6 * a, fold = 1 - a; for (const [n, s, b] of [['wl', -1, f], ['wr', 1, f], ['hl', -1, f2], ['hr', 1, f2]]) J[n].rotation.set(0, s * fold * 1.05, s * (0.22 + b - fold * 0.42));
        J.lamp.rotation.set(0.1 + Math.sin(z.t * 0.7) * 0.2 * a, Math.sin(z.t * 0.52) * 0.8 * a, 0);
      } };
  },

  // ================================================================= the town crier: a balloon with a basket under it and somebody in the basket
  gasbag(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), up = 60, wick = CLO('#b98a4c', { pat: [PAT.weave, 0, 0, 0] }), rope = HAIR('#cbb58a'), A = CLO(S.shellHex, { gloss: 0.2 }), B = CLO(S.P.s2 || '#f0e6cc', { gloss: 0.2 }), gold = MET('#cf9f44', { gloss: 0.7 });
    S.plate(I, 1, 0, up + 3.4, 0, 9.4, 6.8, 9.4, wick, { ch: 0.7, b: [0.86, 0.86] }); I.box(0, up + 7.0, 0, 10.2, 0.9, 10.2, fin('#7a4c2a', { k: KIND.rubber, gloss: 0.3, pat: [PAT.leather, 0, 0, 0] }), { ch: 0.4 }); I.box(0, up + 7.3, 0, 8.4, 0.5, 8.4, q.dk, { ch: 0.2 }); I.box(0, up + 0.2, 0, 7.6, 0.7, 7.6, q.wood, { ch: 0.2 });
    for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + 0.3, x = Math.sin(a) * 5.6, z = Math.cos(a) * 5.6; if (S.lost(20 + i)) continue; I.rod([x * 0.9, up + 6.6, z * 0.9], [x, up + 4.6, z], 0.1, rope, { seg: 4 }); I.lathe([[4.8, 0.3], [4.4, 0.8], [2.4, 1.0], [2.0, 0.6]].map((r) => [up + r[0], r[1], r[1], x, z]), CLO('#c9b48c'), { seg: 6, cap: true }); }
    if (w) { I.box(0, up + 3.6, -4.9, 6.4, 3.2, 0.14, PNT('#f2ead4'), { ch: 0.03 }); I.text('HEAR YE', 0, up + 4.2, -5.0, 0.21, q.red); I.text('NEWS DAILY', 0, up + 2.8, -5.0, 0.13, PNT('#1c1a20')); }
    // the horn, on a bracket over the rim
    const H = R.j('horn', 'hips', 0, up + 6.6, -4.6); H.push(0, 0, 0, Math.PI / 2 + 0.3, 0, 0); H.lathe([[1.2, 0.4], [-2.4, 0.7], [-5.0, 1.5], [-6.6, 2.9], [-6.9, 3.2]], gold, { seg: 12 }); H.lathe([[-6.8, 3.0], [-4.9, 1.3], [-2.4, 0.6]], q.dk, { seg: 12, inv: true }); H.pop(); H.rod([0, -1.8, 0.4], [0, 0, -0.6], 0.24, q.d, { seg: 4 });
    // the envelope: gores in two colours, a patch or two, a net, bunting
    const E = R.j('bag', 'hips', 0, up + 7.4, 0), y0 = 25.0, rings = []; for (let i = 0; i <= 9; i++) { const p = i / 9 * Math.PI, s = Math.sin(p); rings.push([y0 + Math.cos(p) * 13.2, Math.max(0.3, s * 12.6 * (p > 1.7 ? 1 - (p - 1.7) * 0.16 : 1))]); }
    E.lathe(rings, (u) => (Math.floor(u * 16) % 2 ? A : B), { sides: 16, hole: S.hole(8, 5, 6) }); E.lathe([[12.0, 1.9], [10.2, 1.6]], q.brass, { seg: 8 }); for (let i = 0; i < 8; i++) { const a = (i + 0.5) / 8 * TAU, x = Math.sin(a), z = Math.cos(a); E.tube([[x * 5.0, -0.4, z * 5.0], [x * 6.4, 8, z * 6.4], [x * 11.6, 19.5, z * 11.6], [x * 12.8, 25, z * 12.8]], 0.1, rope, { seg: 4 }); }
    E.ring(0, 25, 0, 12.8, 0.16, rope); if (w) { E.push(0, 25.4, -12.9); LOGO(E, S, 'mask', 0, 0, 0, 4.4); E.pop(); E.box(7.6, 21, -9.2, 3.0, 2.6, 0.2, CLO('#6a7f9a', { pat: [PAT.plaid, 0, 0, 0] }), { ch: 0, r: [0.2, -0.75, 0.2] }); }
    E.lathe([[40.6, 0.2], [39.8, 0.5], [38.2, 0.7]], gold, { seg: 6 }); E.box(2.0, 40.0, 0, 3.4, 1.6, 0.1, q.red, { ch: 0, t: [1, 1] });
    const F = R.j('flags', 'hips', 0, up + 6.4, 0); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, x = Math.sin(a) * 5.6, z = Math.cos(a) * 5.6; F.box(x, -1.0, z, 1.5, 1.7, 0.06, [CLO('#d0453a'), CLO('#e8c23a'), CLO('#3f7fb8'), CLO('#4f9a55')][i % 4], { ch: 0, b: [0.1, 1], r: [0, a, 0] }); }
    I.rod([0, up + 2.6, 4.6], [0, up + 2.6, 7.4], 0.4, q.d, { seg: 6 }); { const P = R.j('prop', 'hips', 0, up + 2.6, 7.6); for (const s of [-1, 1]) P.box(s * 2.3, 0, 0, 4.2, 1.0, 0.3, q.wood, { ch: 0.1, r: [s * 0.5, 0, 0] }); P.ball(0, 0, 0, 0.6, gold, { seg: 6, n: 4 }); }
    { const K = R.j('rope', 'hips', 0, up, 1.0); const p = []; for (let i = 0; i <= 8; i++) p.push([Math.sin(i * 0.9) * 0.5, -i * 5.4, Math.cos(i * 0.9) * 0.4]); K.tube(p, 0.16, rope, { seg: 4 }); K.tube([[0, -43, 0], [0, -46.6, 0]], 0.3, q.d, { seg: 5 }); for (const s of [-1, 1]) K.tube([[0, -46.4, 0], [s * 1.6, -45.8, 0], [s * 2.0, -44.4, 0]], 0.24, q.d, { seg: 4 }); }
    return { hipsH: up + 7.6, chestH: 1.4, post: [0, 0], lift: up - 4, sh: [4.6, -0.2, 0], view: [up - 9, up + 50], high: up + 49,
      go(J, z) {
        const a = z.on; J.hips.position.set(Math.sin(z.t * 0.6) * 1.8 * a, -(1 - a) * (up - 0.6) + Math.sin(z.t * 0.9) * 1.8 * a, 0); J.hips.rotation.set(z.k * 0.06, 0, Math.sin(z.t * 0.7) * 0.05 * a); J.bag.rotation.set(-z.k * 0.1, 0, Math.sin(z.t * 0.7 - 0.8) * 0.05 * a);
        J.bag.scale.set(1 + (1 - a) * 0.18, lerp(0.34, 1, a), 1 + (1 - a) * 0.18); J.prop.rotation.z += z.dt * (2 + z.k * 26) * a; J.rope.rotation.set(-z.k * 0.3 + Math.sin(z.t * 0.8) * 0.05, 0, Math.sin(z.t * 0.6 + 1) * 0.06); J.rope.scale.y = lerp(0.04, 1, a); J.flags.rotation.y = Math.sin(z.t * 1.4) * 0.03; J.horn.rotation.x = -z.talk * 0.12 - z.work * 0.1 * Math.sin(z.t * 6);
      } };
  },

  // ================================================================= the pallbearer: four long legs under black crape
  bier(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), C = S.J('chest'), Y = 19, blk = PNT('#16151a', { gloss: 0.75 }), crape = CLO('#1a181e'), sil = MET('#c3c7cc', { gloss: 0.8 }), wax = fin('#efe6cf', { k: KIND.rubber, gloss: 0.3 });
    guts(S, I, 0, Y - 1.4, 0, 6, 1.6, 20);
    S.plate(I, 1, 0, Y, 0.6, 10.4, 1.8, 30, blk, { ch: 0.5 }); I.box(0, Y + 1.0, 0.6, 9.0, 0.5, 28, fin('#4a1a2a', { k: KIND.cloth, gloss: 0.2, pat: [PAT.quilt, 2.0, 0, 0] }), { ch: 0.2 }); for (const s of [-1, 1]) { I.rod([s * 5.3, Y + 1.3, -13], [s * 5.3, Y + 1.3, 14.6], 0.24, sil, { seg: 6 }); for (let i = 0; i < 4; i++) { const z = -9 + i * 6.4; I.box(s * 5.35, Y, z, 0.3, 0.9, 1.6, sil, { ch: 0.08 }); I.tube([[s * 5.5, Y + 0.1, z - 1.0], [s * 6.1, Y - 1.0, z - 0.8], [s * 6.1, Y - 1.0, z + 0.8], [s * 5.5, Y + 0.1, z + 1.0]], 0.16, sil, { seg: 4 }); } }
    // the crape: hung all the way round, and never quite still
    for (const [n, s] of [['cl', -1], ['cr', 1]]) { const K = R.j(n, 'hips', s * 5.0, Y - 0.8, 0.6); fringe(K, [0, 0, -14.6], [0, 0, 14.6], 16, 5.4, (i) => (i % 2 ? crape : CLO('#26232b')), { wave: 1 }); } for (const e of [-1, 1]) fringe(I, [-5, Y - 0.8, 0.6 + e * 14.8], [5, Y - 0.8, 0.6 + e * 14.8], 6, 4.8, (i) => (i % 2 ? crape : CLO('#26232b')), { wave: 1 });
    for (const s of [-1, 1]) for (const z of [-11.4, 14.0]) { I.rod([s * 4.7, Y + 0.6, z], [s * 4.7, Y + 5.4, z], 0.22, sil, { seg: 4 }); lantern(I, s * 4.7, Y + 5.4, z, 0.92, q, q.g, { f: sil, glow: 0.8 }); I.box(s * 4.7, Y + 4.6, z, 1.6, 0.5, 0.5, crape, { ch: 0.1 }); }
    // the one it is carrying (only while it is)
    const L = R.j('load', 'hips', 0, Y + 1.2, 2.2); const sheet = CLO('#d9d6cc'); L.box(0, 1.5, 0, 6.4, 2.6, 19, sheet, { ch: 0.9, t: [0.72, 0.96] }); L.ball(0, 1.8, -8.8, [2.4, 2.0, 2.4], sheet, { seg: 8, n: 5 }); L.box(0, 2.4, 8.8, 4.0, 2.8, 2.2, sheet, { ch: 0.8 }); for (const z of [-4.4, 1, 6]) strap(L, [[-3.6, 0.2, z], [-3.0, 2.8, z], [0, 3.1, z], [3.0, 2.8, z], [3.6, 0.2, z]], 0.7, crape); L.box(0.6, 3.2, -2.0, 2.0, 0.2, 0.2, PNT('#5d7a4a'), { ch: 0, r: [0, 0.6, 0] }); for (let i = 0; i < 3; i++) L.ball(1.2 + i * 0.4, 3.4, -2.6 + i * 0.4, 0.42, wax, { seg: 5, n: 3 });
    // a wreath at the foot of it
    I.push(0, Y + 3.4, 15.4, -0.12, Math.PI, 0); I.ring(0, 0, 0, 2.3, 0.7, fin('#39543a', { k: KIND.hair, pat: [PAT.fur, 0, 0, 0] }), { r: [Math.PI / 2, 0, 0] }); for (let i = 0; i < 7; i++) { const a = i / 7 * TAU; I.ball(Math.sin(a) * 2.3, Math.cos(a) * 2.3, -0.6, 0.52, i % 3 ? wax : CLO('#7a2a48'), { seg: 5, n: 3 }); } if (w) { I.box(0, -2.6, -0.8, 4.0, 1.1, 0.1, wax, { ch: 0 }); I.text('AT LAST', 0, -2.6, -0.88, 0.13, q.dk); } I.pop();
    C.lathe([[2.8, 1.3], [-0.6, 1.0]], blk, { seg: 8 }); for (let i = 0; i < 10; i++) { const a = i / 10 * TAU; C.box(Math.sin(a) * 1.9, 2.2 + (i % 2) * 0.3, Math.cos(a) * 1.9, 1.4, 0.9, 1.0, i % 2 ? crape : CLO('#2b2730'), { ch: 0.2, r: [0, a, 0] }); } for (const s of [-1, 1]) C.chain([[s * 0.6, 1.8, 1.8], [s * 1.6, 0.2, 2.6], [s * 1.9, -3.4, 2.9]], [1.3, 0.16], crape, { n: 4 });
    const hip = {}, foot = {}, A = 11.4, B = 11.6, legs = [['FL', -1, -11.6, 0.25], ['FR', 1, -11.6, 0.75], ['BL', -1, 12.6, 0], ['BR', 1, 12.6, 0.5]];
    for (const [n, s, z] of legs) { hip[n] = [s * 4.2, Y - 1.0, z]; foot[n] = [s * 8.6, 0.6, z + (z < 0 ? -1.6 : 1.6)]; const a = R.j(n + 'a', 'hips', ...hip[n]), b = R.j(n + 'b', n + 'a', 0, -A, 0), c = R.j(n + 'c', n + 'b', 0, -B, 0); bone(a, A, 0.86, 0.6, blk, { knee: sil }); bone(b, B, 0.6, 0.34, blk, { knee: sil, band: sil, bh: 0.5 }); c.lathe([[0.8, 0.4], [0.1, 0.8], [-0.5, 1.15]], sil, { seg: 8, cap: true }); c.lathe([[-0.4, 1.05], [-0.6, 1.0]], q.rub, { seg: 8, cap: true }); }
    return { hipsH: Y + 1.6, chestH: 3.2, post: [0, -13.4], sh: [3.6, 1.0, 1], view: [-3, 39],
      go(J, z) {
        const C1 = 24, p = z.gone / C1 * TAU; J.hips.position.set(Math.sin(p) * 0.35 * z.k, -(1 - z.on) * 10 + Math.cos(p * 2) * 0.3 * z.k, 0); J.hips.rotation.set(0, 0, Math.sin(p) * 0.025 * z.k + (1 - z.on) * 0.06);
        for (const [n, , , o] of legs) { const [d, u] = tread(z.gone, C1, o, 0.76, 4.6, z.k); plant(J, n, hip[n], A, B, foot[n][0], down(J, foot[n][1] + u), foot[n][2] + d, 1); }
        const s = Math.sin(z.t * 1.2) * 0.05; J.cl.rotation.z = -0.03 + s + Math.sin(p) * 0.08 * z.k; J.cr.rotation.z = 0.03 + s + Math.sin(p) * 0.08 * z.k; J.load.visible = !!z.sp.ld;
      } };
  },

  // ================================================================= the walking ladder: eleven rungs, going one side at a time
  ladder(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), Y = 37, wood = S.f.wood, H = 38, drip = ['#d0453a', '#3f7fb8', '#efe9da', '#e0b03a', '#4f8a4a'];
    const FA = R.j('fa', 'hips', 0, Y, -0.6), FB = R.j('fb', 'hips', 0, Y, 0.6);
    for (const [K, bk] of [[FA, 0], [FB, 1]]) {
      for (const s of [-1, 1]) { K.box(s * 5.0, -H / 2, 0, 1.1, H, 1.5, bk ? q.s2 : q.s, { ch: 0.14, t: [1, 1], r: [0, 0, s * 0.036] }); K.box(s * 5.7, -H + 0.7, 0, 1.6, 1.5, 2.1, q.rub, { ch: 0.24 }); K.box(s * 4.5, -0.8, 0, 1.5, 2.0, 1.9, q.bare, { ch: 0.16 }); }
      const n = bk ? 3 : 10; for (let i = 0; i < n; i++) { const y = bk ? -7 - i * 12 : -3.0 - i * 3.5, x = 4.6 + -y * 0.036; if (S.lost(20 + i + bk * 12)) continue; if (bk) K.rod([-x, y, 0], [x, y, 0], 0.34, q.bare, { seg: 6 }); else { K.box(0, y, -0.1, x * 2, 0.7, 2.0, wood, { ch: 0.12 }); const c = PNT(drip[i % 5]); if (w && i % 2) { K.box((i % 3 - 1) * 2.4, y + 0.38, -0.4, 1.4, 0.1, 1.0, c, { ch: 0 }); K.box((i % 3 - 1) * 2.4 + 0.3, y - 0.5, -1.13, 0.3, 1.3, 0.05, c, { ch: 0 }); } } }
      if (bk) for (const s of [-1, 1]) K.rod([s * 4.8, -7, 0], [-s * 5.4, -19, 0], 0.18, q.bare, { seg: 4 });
    }
    if (w) for (const s of [-1, 1]) { FA.push(s * 5.62, -14, 0, 0, -s * Math.PI / 2, Math.PI / 2); FA.text('NO. 11  MIND YOUR HEAD', 0, 0, 0, 0.17, q.ink); FA.pop(); }
    // the shelf on top: pots, a tin of nails, a rag
    S.plate(I, 1, 0, Y + 0.7, 0, 11.4, 1.4, 7.4, q.a, { ch: 0.24 }); I.box(0, Y + 1.5, 3.5, 11.4, 0.6, 0.4, q.a, { ch: 0.08 });
    for (const [x, z, c] of [[-4.0, 1.6, drip[0]], [-4.0, -1.8, drip[1]], [4.1, 1.7, drip[3]]]) { I.lathe([[Y + 3.4, 1.15], [Y + 1.4, 1.05]].map((r) => [r[0], r[1], r[1], x, z]), q.bare, { seg: 10 }); I.lathe([[Y + 3.3, 1.02], [Y + 3.2, 1.02]].map((r) => [r[0], r[1], r[1], x, z]), PNT(c, { gloss: 0.7 }), { seg: 10, cap: true }); I.box(x - 0.4, Y + 2.6, z - 1.14, 0.4, 1.5, 0.06, PNT(c, { gloss: 0.7 }), { ch: 0 }); }
    I.box(4.2, Y + 1.8, -1.8, 1.8, 0.8, 1.8, CLO('#c9b48c'), { ch: 0.3 }); for (let i = 0; i < 5; i++) I.rod([4.2 + (i - 2) * 0.24, Y + 2.1, -1.8], [4.2 + (i - 2) * 0.4, Y + 3.0, -1.9 + (i % 2) * 0.3], 0.07, q.bare, { seg: 4 });
    const P = R.j('pail', 'hips', -6.0, Y - 1.0, 1.0); P.tube([[-1.2, -3.0, 0], [-0.8, -0.6, 0], [0, 0, 0], [0.8, -0.6, 0], [1.2, -3.0, 0]], 0.1, q.d, { seg: 4 }); P.lathe([[-2.9, 1.5], [-5.6, 1.15]], MET('#9aa2a8'), { seg: 10, bot: true }); P.lathe([[-3.2, 1.36], [-3.3, 1.36]], PNT('#efe9da', { gloss: 0.6 }), { seg: 10, cap: true }); P.rod([0.5, -3.2, 0.2], [1.6, -0.8, 0.7], 0.2, wood, { seg: 4 });
    const M = R.j('ham', 'hips', 6.1, Y - 1.2, -0.4); M.rod([0, 0.6, 0], [0, -4.4, 0], 0.26, wood, { seg: 6 }); M.box(0, 0.8, 0, 0.9, 0.9, 2.6, q.bare, { ch: 0.14 });
    return { hipsH: Y + 1.4, chestH: 1.5, post: [0, -0.4], sh: [4.4, -1.4, -2.6], view: [-1, 49],
      go(J, z) {
        const p = z.gone / 26 * TAU, k = z.k, s = Math.sin(p), a = 0.21 + 0.05 * (1 - z.on), sw = 0.17 * k * Math.sin(p + 0.6), lift = Math.abs(Math.cos(p + 0.6)) * 1.3 * k;
        J.fa.rotation.x = a + sw; J.fb.rotation.x = -a + sw * 0.9; J.hips.position.set(s * 0.8 * k, (Math.cos(a) - 1) * H + 0.9 + lift * 0.5, 0); J.hips.rotation.set(0, s * 0.1 * k, s * 0.07 * k + Math.sin(z.t * 0.8) * 0.004); J.pail.rotation.set(-z.v * 0.006, 0, Math.sin(z.t * 2.6) * 0.06 - s * 0.24 * k); J.ham.rotation.z = -s * 0.2 * k; J.ham.visible = z.work < 0.5;
      } };
  },

  // ================================================================= the drain eel: four metres of pipe that likes the dark
  eel(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), n = 12, gait = RUB('#3a2a24', { pat: [PAT.rib, 0.5, 0.6, 0] }), L = 4.3;
    let on = 'hips';
    for (let i = 0; i < n; i++) {
      const r = lerp(2.5, 0.95, Math.pow(i / (n - 1), 1.3)), K = R.j('s' + i, on, 0, i ? 0 : 2.8, i ? L : -7.4); on = 's' + i;
      K.push(0, 0, 0, -Math.PI / 2, 0, 0);                                    // (its own length runs along +z: y is back from here)
      K.lathe([[-0.4, r * 0.86], [1.0, r * 0.84]].map((e) => [-e[0], e[1]]), gait, { seg: 8 }); if (!S.lost(20 + i)) K.lathe([[-0.9, r], [-1.3, r * 1.06], [-3.6, r * 1.04], [-4.0, r * 0.98]].map((e) => [e[0], e[1]]), i % 3 === 1 ? q.s2 : q.s, { seg: 10 }); else K.lathe([[-0.9, r * 0.7], [-4.0, r * 0.7]], q.bare, { seg: 8 });
      K.ring(0, -1.2, 0, r * 1.06, 0.16, q.brass); K.ring(0, -3.8, 0, r * 1.02, 0.14, q.brass); K.pop();
      if (i < 9) K.chain([[0, r * 0.95, 0.8], [0, r + 1.3 - i * 0.07, 2.3], [0, r * 0.95, 3.9]], [0.24, 1.0], RUB('#6d7f5a', { gloss: 0.6 }), { n: 3 });
      if (w && i === 3) for (const s of [-1, 1]) { K.push(s * (r * 1.08), 0, 2.4, 0, -s * Math.PI / 2, 0); K.text('DRAIN', 0, 0, 0, 0.24, q.lite); K.pop(); }
      if (i === n - 1) { for (let e = 0; e < 14; e++) { const a = e / 14 * TAU; K.rod([0, 0, 4.0 + (e % 3) * 0.7], [Math.sin(a) * 1.9, Math.cos(a) * 1.9, 4.9 + (e % 3) * 0.7], 0.09, HAIR(e % 2 ? '#2a2420' : '#5a4a38'), { seg: 4 }); } K.rod([0, 0, 4], [0, 0, 7.4], 0.26, q.bare, { seg: 4 }); }
    }
    // the front of it, held up; the trap it bites with
    const N = R.j('neck', 'hips', 0, 2.8, -7.4); N.chain([[0, 0, 1.2], [0, 0.6, -1.6], [0, 3.0, -4.0], [0, 6.4, -4.8]], (t) => [4.4 - t * 1.4, 4.2 - t * 1.4], gait, { n: 7 }); for (const [y, z, r] of [[0.5, -1.4, 2.4], [2.5, -3.6, 2.2], [5.0, -4.7, 1.95]]) N.ring(0, y, z, r, 0.24, q.brass, { r: [0.9 + (y > 4 ? -0.8 : 0), 0, 0] });
    const J1 = R.j('jaw', 'neck', 0, 3.4, -6.2), J2 = R.j('jaw2', 'neck', 0, 3.4, -6.2), tooth = (K, e) => { K.tube([[-1.9, 0, 0.8], [-2.1, 0, -1.6], [0, 0, -3.4], [2.1, 0, -1.6], [1.9, 0, 0.8]], 0.28, q.bare, { seg: 5 }); for (let i = 0; i < 7; i++) { const a = (i / 6 - 0.5) * 2.4; K.lathe([[0, 0.26], [e * 0.95, 0.03]], q.lite, { seg: 5 }); K.push(Math.sin(a) * 2.1, e * 0.1, -1.4 - Math.cos(a) * 1.9 + 0.2); K.lathe([[0, 0.3], [e * 1.0, 0.04]], q.bare, { seg: 5 }); K.pop(); } }; tooth(J1, 1); tooth(J2, -1);
    I.box(0, 2.6, -7.0, 0.4, 0.4, 0.4, q.d, { ch: 0.1 });
    return { hipsH: 9.2, chestH: 1.3, post: [0, -12.0], sh: [2.6, -0.4, 0.4], view: [-12, 30],
      go(J, z) {
        const a = z.on; for (let i = 0; i < n; i++) { const g = Math.sin(z.gone * 0.23 - i * 0.82) * 0.44 * z.k * Math.min(1, 0.35 + i * 0.12), idle = (Math.sin(i * 0.9 + 0.6) * 0.42 + Math.sin(z.t * 0.6 - i * 0.6) * 0.07) * (1 - z.k); J['s' + i].rotation.y = g + idle; J['s' + i].position.y = i ? 0 : 2.8; } J.s0.rotation.x = 0.012;
        J.neck.rotation.set(-0.02 + (1 - a) * 0.5 + Math.sin(z.t * 1.3) * 0.02, Math.sin(z.gone * 0.23 + 0.8) * 0.12 * z.k, 0); const o = z.act === 'bite' ? 0.9 * Math.abs(Math.sin(z.at * 9)) : 0.14 + z.work * 0.4 * Math.abs(Math.sin(z.t * 4)) + z.talk * 0.4; J.jaw.rotation.x = -o * 0.5; J.jaw2.rotation.x = o * 0.5; J.hips.position.set(0, -(1 - a) * 0.6, 0);
      } };
  },

  // ================================================================= the hedge barber: six legs, two pairs of shears, a pole
  spider(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), leaf = fin('#4c7a34', { k: KIND.hair, gloss: 0.05, pat: [PAT.fur, 0, 0, 0] }), leaf2 = fin('#638f3e', { k: KIND.hair, gloss: 0.05, pat: [PAT.fur, 0, 0, 0] }), Y = 6.4;
    guts(S, I, 0, Y, -1, 5, 2.4, 7);
    // the works in front, a striped tub behind, and a box hedge in the tub, clipped to a hair
    S.plate(I, 1, 0, Y + 0.4, -4.0, 7.6, 3.8, 5.4, q.s, { ch: 0.7, t: [0.86, 0.86] }); I.box(0, Y - 1.4, -1.0, 6.4, 1.0, 11, q.d, { ch: 0.3 });
    for (let i = 0; i < 12; i++) { const a = (i + 0.5) / 12 * TAU, x = Math.sin(a) * 5.2, z = 4.0 + Math.cos(a) * 5.2; I.box(x, Y + 1.0, z, 2.8, 4.4, 0.5, i % 2 ? q.lite : q.s2, { ch: 0.06, r: [0, a, 0], t: [1.08, 1] }); } I.lathe([[Y + 3.4, 5.5], [Y + 2.8, 5.7]].map((r) => [r[0], r[1], r[1], 0, 4.0]), q.brass, { seg: 14, cap: true }); I.lathe([[Y - 1.0, 4.6], [Y - 1.4, 4.4]].map((r) => [r[0], r[1], r[1], 0, 4.0]), q.d, { seg: 12, cap: true });
    if (!S.lost(3)) { I.ball(0, Y + 7.4, 4.0, [5.4, 5.0, 5.4], leaf, { seg: 12, n: 7 }); for (let i = 0; i < 26; i++) { const n = S.n2, a = n(i, 1, 1) * TAU * 1.6, e = n(i, 2, 2) * 1.9 - 0.7, c = Math.cos(e); I.box(Math.sin(a) * c * 5.3, Y + 7.4 + Math.sin(e) * 4.9, 4.0 + Math.cos(a) * c * 5.3, 1.3, 1.1, 1.3, i % 3 ? leaf2 : leaf, { ch: 0.2, r: [n(i, 3, 3), a, 0] }); } for (let i = 0; i < 7; i++) { const n = S.n2, a = n(i, 6, 4) * TAU * 1.7, e = n(i, 7, 5) * 1.3; I.ball(Math.sin(a) * Math.cos(e) * 5.7, Y + 7.4 + Math.sin(e) * 5.2, 4.0 + Math.cos(a) * Math.cos(e) * 5.7, 0.5, i % 2 ? PNT('#f4efe4') : PNT('#d86a80'), { seg: 5, n: 3 }); } }
    // the pole: red, white and blue, going round for ever
    const P = R.j('pole', 'hips', 0, Y + 12.0, 4.0); P.lathe([[-1.0, 0.95], [0.2, 0.95]], q.brass, { seg: 8, cap: true }); for (let i = 0; i < 14; i++) for (let e = 0; e < 6; e++) { const a = (e / 6 + i * 0.075) * TAU; P.box(Math.sin(a) * 0.72, 0.5 + i * 0.62, Math.cos(a) * 0.72, 0.8, 0.62, 0.2, [PNT('#c8352e'), PNT('#f4f0e6'), PNT('#2c4f9a'), PNT('#f4f0e6'), PNT('#c8352e'), PNT('#f4f0e6')][e], { ch: 0, r: [0, a, 0] }); } P.lathe([[9.0, 0.95], [9.5, 0.95]], q.brass, { seg: 8, cap: true }); P.ball(0, 10.5, 0, 1.0, q.brass, { seg: 8, n: 5 });
    // the shears
    for (const [n, s] of [['l', -1], ['r', 1]]) { const K = R.j('a' + n, 'hips', s * 3.6, Y + 1.0, -5.6), b = R.j('b' + n, 'a' + n, 0, 2.6, -4.6); K.ball(0, 0, 0, 1.0, q.d, { seg: 8, n: 5 }); K.chain([[0, 0, 0], [s * 0.6, 2.8, -1.4], [0, 2.6, -4.6]], [0.95, 0.95], q.s2, { n: 4 }); K.push(0, 2.6, -4.6, 0, 0.16, 0); K.box(0, 0.14, -3.6, 0.9, 0.16, 6.6, q.bare, { ch: 0.03, t: [1, 1] }); K.pop(); K.disc(0, 2.9, -4.6, 0.6, q.brass, { r: [Math.PI / 2, 0, 0], th: 0.4 }); b.box(0, -0.06, -3.6, 0.9, 0.16, 6.6, MET('#b9c0c6', { gloss: 0.8 }), { ch: 0.03 }); b.box(0, 0, 1.0, 0.7, 0.4, 2.0, q.red, { ch: 0.1 }); }
    if (w) { I.text('SHORT BACK AND SIDES', 0, Y + 0.6, -6.75, 0.1, q.lite); } lantern(I, 0, Y + 2.4, -4.8, 0.001, q, q.g);
    const hip = {}, foot = {}, A = 7.0, B = 7.6;
    for (const [m, s] of [['L', -1], ['R', 1]]) for (let i = 0; i < 3; i++) { const n = m + i, z = -4.6 + i * 4.0; hip[n] = [s * 3.8, Y - 0.6, z]; foot[n] = [s * (11.4 + (i === 1 ? 1.4 : 0)), 0.5, z * 2.0 - 0.6]; const a = R.j(n + 'a', 'hips', ...hip[n]), b = R.j(n + 'b', n + 'a', 0, -A, 0), c = R.j(n + 'c', n + 'b', 0, -B, 0); bone(a, A, 0.85, 0.6, q.s, { knee: q.brass }); bone(b, B, 0.55, 0.28, q.d, { knee: q.s2 }); c.lathe([[0.6, 0.3], [-0.4, 0.7]], q.rub, { seg: 6, cap: true }); }
    return { hipsH: Y + 2.4, chestH: 2.4, post: [0, -4.4], sh: [3.4, 0.4, 0], view: [-4, 32], high: 30,
      go(J, z) {
        const C1 = 17; J.hips.position.set(0, Math.sin(z.gone / C1 * TAU * 2) * 0.4 * z.k - (1 - z.on) * 4.2, 0); J.hips.rotation.set(0, Math.sin(z.gone / C1 * TAU) * 0.05 * z.k, 0);
        for (const [g, s] of [['L', -1], ['R', 1]]) for (let i = 0; i < 3; i++) { const n = g + i, [d, u] = tread(z.gone, C1, ((i + (s > 0 ? 1 : 0)) % 2) * 0.5, 0.54, 3.6, z.k); plant(J, n, hip[n], A, B, foot[n][0], down(J, foot[n][1] + u), foot[n][2] + d, 1); }
        J.pole.rotation.y += z.dt * 1.5 * z.on; const sn = (f) => 0.16 + 0.34 * Math.abs(Math.sin(z.t * f)) * z.work + 0.05 * Math.max(0, Math.sin(z.t * 0.9)); J.bl.rotation.y = -sn(7.3); J.br.rotation.y = -sn(6.1); J.al.rotation.set(-0.12 + z.work * 0.18 * Math.sin(z.t * 1.9), 0.18 + z.work * 0.4 * Math.sin(z.t * 1.3), 0); J.ar.rotation.set(-0.12 + z.work * 0.18 * Math.cos(z.t * 1.6), -0.18 + z.work * 0.4 * Math.sin(z.t * 1.1 + 2), 0);
      } };
  },

  // ================================================================= the rocking horse: dappled by hand, worn through in the middle
  horse(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), C = S.J('chest'), Rr = 30, dap = { ...q.s, pat: [PAT.dots, 1.5, 0, 0] }, wood = S.f.s2, mane = HAIR(S.P.a || '#5a4030'), red = fin('#a8322e', { k: KIND.rubber, gloss: 0.4, pat: [PAT.leather, 0, 0, 0] });
    // the bows it stands on
    for (const s of [-1, 1]) { const p = []; for (let i = 0; i <= 12; i++) { const a = lerp(-0.6, 0.6, i / 12); p.push([s * 4.4, Rr - Math.cos(a) * (Rr - 0.6), Math.sin(a) * Rr]); } p[0][1] += 0.9; I.chain(p, [1.2, 1.3], wood, { n: 14, up: [0, 1, 0] }); I.ball(p[0][0], p[0][1] + 0.3, p[0][2], 0.9, q.brass, { seg: 6, n: 4 }); I.ball(p[12][0], p[12][1] + 0.3, p[12][2], 0.8, q.brass, { seg: 6, n: 4 }); }
    for (const z of [-10, 0, 10]) I.box(0, Rr - Math.sqrt(Rr * Rr - z * z) + 1.5, z, 9.4, 0.6, 1.4, wood, { ch: 0.12 });
    // legs turned on a lathe, a barrel, a chest
    for (const s of [-1, 1]) for (const e of [-1, 1]) { const zt = e * 5.2, zb = e * 10.4, yb = Rr - Math.sqrt(Rr * Rr - zb * zb) + 1.8; I.chain([[s * 2.8, 12.6, zt], [s * 3.6, 8.0, lerp(zt, zb, 0.5) + e * 0.6], [s * 4.2, yb, zb]], (t) => [2.4 - t * 1.1, 2.6 - t * 1.2], q.s, { n: 4 }); I.box(s * 4.2, yb + 0.2, zb, 1.7, 1.3, 2.0, q.dk, { ch: 0.2 }); }
    guts(S, I, 0, 14, 0, 4, 4, 9); I.push(0, 14.4, 0.4, Math.PI / 2, 0, 0); S.shell(I, [[8.6, 1.6], [7.4, 3.6], [4.4, 4.2], [0, 3.7], [-4.2, 4.0], [-7.0, 3.6], [-8.4, 1.9]], dap, { seg: 12, bone: 0, salt: 1 }); I.pop();
    // saddle: the leather gone through to the straw in the middle
    I.push(0, 18.2, 0.8); I.box(0, 0, 0, 6.8, 1.0, 7.4, red, { ch: 0.4 }); I.box(0, 0.9, 3.4, 5.4, 1.4, 1.0, red, { ch: 0.36 }); I.box(0, 0.7, -3.3, 2.0, 1.4, 1.0, red, { ch: 0.36 }); if (w) { I.box(0.2, 0.55, 0.2, 2.6, 0.1, 2.8, HAIR('#d8b860'), { ch: 0 }); } I.pop(); strap(I, [[3.6, 18.0, 0.8], [4.4, 14.4, 0.8], [2.6, 10.8, 0.8], [0, 10.0, 0.8], [-2.6, 10.8, 0.8], [-4.4, 14.4, 0.8], [-3.6, 18.0, 0.8]], 1.0, red); for (const s of [-1, 1]) { I.rod([s * 4.2, 17.4, 0], [s * 4.6, 11.8, -0.4], 0.12, red, { seg: 4 }); I.ring(s * 4.6, 11.0, -0.4, 0.95, 0.18, q.brass, { r: [Math.PI / 2, 0, 0] }); }
    // the neck, arched; the mane, wool; a bar to hold on to
    I.chain([[0, 15.4, -5.6], [0, 18.0, -8.0], [0, 21.4, -9.6]], (t) => [4.6 - t * 1.6, 5.8 - t * 2.4], dap, { n: 5 }); for (let i = 0; i < 9; i++) { const t = i / 8; I.chain([[0, 17.0 + t * 5.6, -4.0 - t * 4.2], [(i % 2 ? 1 : -1) * 1.3, 16.2 + t * 5.4, -3.2 - t * 4.0], [(i % 2 ? 1 : -1) * 2.3, 13.6 + t * 5.4, -4.2 - t * 4.2]], [1.2, 0.8], mane, { n: 3 }); }
    I.rod([-4.4, 20.4, -8.6], [4.4, 20.4, -8.6], 0.46, S.f.wood, { seg: 6 }); for (const s of [-1, 1]) I.ball(s * 4.4, 20.4, -8.6, 0.7, q.red, { seg: 6, n: 4 });
    const T = R.j('tail', 'hips', 0, 16.4, 8.6); for (let i = 0; i < 6; i++) T.chain([[(i - 2.5) * 0.3, 0, 0], [(i - 2.5) * 0.5, -1.2, 2.2], [(i - 2.5) * 0.7, -6.4 - (i % 3), 3.0]], [0.8, 0.8], mane, { n: 4 });
    C.lathe([[0.8, 1.6], [-1.4, 1.9]], dap, { seg: 8 }); strap(C, [[-1.9, -0.8, 0], [0, -1.0, -1.9], [1.9, -0.8, 0]], 0.6, red); C.ball(0, -1.0, -2.2, 0.6, q.brass, { seg: 6, n: 4 });
    return { hipsH: 22.4, chestH: 1.8, post: [0, -10.0], sh: [2.6, -1.6, 0], view: [-2, 36],
      go(J, z) {
        const p = z.gone / 22 * TAU, a = (0.13 * z.k + 0.15 * z.work) * Math.sin(z.k > 0.1 ? p : z.t * 2.6) + Math.sin(z.t * 0.9) * 0.012 * z.on - (1 - z.on) * 0.1; J.hips.rotation.set(a, z.k * Math.sin(p * 0.5) * 0.07, 0); J.hips.position.set(0, Rr - Rr * Math.cos(a), -Rr * Math.sin(a) + Rr * a + Math.cos(p) * 1.6 * z.k); J.tail.rotation.set(-a * 1.6 - z.k * 0.2, 0, Math.sin(z.t * 2.3) * 0.12);
      } };
  },

  // ================================================================= the gamp: an umbrella stand on a spring
  gamp(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), black = CLO('#24222b', { gloss: 0.16 }), lin = CLO('#8a2f3a'), Y = 11;
    const F = R.j('foot', 'root', 0, 0, 0); F.lathe([[1.6, 0.9], [1.2, 2.2], [0.2, 2.6], [0, 2.5]], q.rub, { seg: 12, cap: true }); F.lathe([[9.6, 0.62], [1.4, 0.7]], q.bare, { seg: 8, cap: true }); F.ring(0, 1.6, 0, 1.4, 0.2, q.brass);
    const G = R.j('coil', 'root', 0, 1.8, 0); { const p = []; for (let i = 0; i <= 44; i++) { const a = i / 44 * TAU * 5.4; p.push([Math.sin(a) * 1.75, i / 44 * 8.8, Math.cos(a) * 1.75]); } G.tube(p, 0.32, MET('#a8322e', { gloss: 0.6 }), { seg: 5 }); }
    // the stand: a length of drainpipe with a rim of brass, and what people left in it
    guts(S, I, 0, Y + 6, 0, 4, 8, 4); S.shell(I, [[Y + 13.0, 4.5], [Y + 12.4, 4.7], [Y + 1.2, 4.0], [Y + 0.4, 4.6], [Y - 0.4, 4.6]], q.s, { seg: 12, bone: 0, salt: 1, fu: 6, fv: 5, bot: q.d }); for (const y of [Y + 12.6, Y + 6.8, Y + 0.2]) I.ring(0, y, 0, y > Y + 10 ? 4.7 : y > Y + 4 ? 4.4 : 4.7, 0.28, q.brass); I.box(0, Y + 12.4, 1.2, 7.4, 0.4, 5.6, q.dk, { ch: 0.2 });
    if (w) { I.text('LOST', 0, Y + 9.6, -4.62, 0.3, q.a); I.bits(['.#.#.', '#o#o#', '#####', '.###.', '..#..'], 0, Y + 4.0, -4.4, 0.62, { '#': q.brass, o: q.red }); }
    for (const [x, z, c, h, kind] of [[2.4, 2.4, '#3a5a8a', 9, 0], [-2.2, 2.8, '#7a5a3a', 11, 1], [0.6, 3.4, '#4a7a4a', 7.4, 2]]) { const y0 = Y + 11, lean = [x * 0.24, h, z * 0.3]; if (S.lost(30 + kind)) continue; if (kind === 1) I.rod([x, y0, z], [x + lean[0], y0 + h, z + lean[2]], 0.3, q.wood, { seg: 6 }); else I.rod([x, y0, z], [x + lean[0], y0 + h * 0.8, z + lean[2]], 0.85, CLO(c, { pat: [PAT.stripe, 1.0, 0, 0] }), { seg: 6, r2: 0.6 }); const hx = x + lean[0], hy = y0 + h, hz = z + lean[2]; if (kind === 0) I.tube([[hx, hy - 2, hz], [hx, hy + 0.8, hz], [hx + 0.8, hy + 1.8, hz], [hx + 1.7, hy + 1.2, hz], [hx + 1.7, hy + 0.2, hz]], 0.3, q.wood, { seg: 5 }); else if (kind === 1) { I.ball(hx, hy + 0.4, hz, 0.8, q.brass, { seg: 6, n: 4 }); } else { I.ball(hx, hy + 0.2, hz, 0.8, q.wood, { seg: 6, n: 4 }); I.box(hx, hy + 0.2, hz - 1.1, 0.7, 0.4, 1.2, q.a, { ch: 0.1 }); } }
    // its own: a pole up the back, and eight ribs of black
    I.rod([0, Y + 4, 4.9], [0, Y + 14, 5.0], 0.5, q.brass, { seg: 6 }); I.tube([[0, Y + 14, 5.0], [0, Y + 24, 4.4], [0, Y + 31, 1.6], [0, Y + 37, 0.6]], 0.34, q.bare, { seg: 5 });
    const T = R.j('can', 'hips', 0, Y + 37, 0.6), N = 8, r = 25; for (let i = 0; i < N; i++) { const a = i / N * TAU, b = (i + 1) / N * TAU, m = (a + b) / 2, P = (x, d, y) => [Math.sin(x) * d, y, Math.cos(x) * d]; const g = [[0, 3.4], [r * 0.4, 1.9], [r * 0.76, -2.4], [r, -7.6]]; if (S.lost(40 + i)) continue; for (let k = 0; k < 3; k++) { const A = P(a, g[k][0], g[k][1]), B = P(b, g[k][0], g[k][1]), C = P(b, g[k + 1][0], g[k + 1][1]), D = P(a, g[k + 1][0], g[k + 1][1]), f = i % 2 ? black : { ...black, sh: 0.12 }; { const u = (p) => [p[0] * 0.985, p[1] - 0.24, p[2] * 0.985]; T.quad(u(A), u(D), u(C), u(B), lin, [0, 0, 0, 4, 4, 4, 4, 0], [6, 6]); } T.quad(B, C, D, A, f, [0, 0, 0, 4, 4, 4, 4, 0], [6, 6]); } T.tube([P(a, 0, 3.2), P(a, r * 0.42, 1.5), P(a, r * 0.78, -2.9), P(a, r, -8.2)], 0.14, q.bare, { seg: 4 }); T.ball(...P(a, r + 0.2, -8.0), 0.34, q.brass, { seg: 5, n: 3 }); T.rod(P(a, 0.4, -7), P(a, r * 0.46, 0.8), 0.1, q.bare, { seg: 4 }); void m; } T.lathe([[7.4, 0.1], [6.2, 0.36], [3.2, 0.5]], q.brass, { seg: 6 });
    return { hipsH: Y + 13.2, chestH: 1.6, post: [0, -1.4], sh: [4.4, -2.0, 0], view: [-1, 57], high: 54,
      go(J, z, m) {
        const [h, dz, sq, pit] = hop(z.gone, 25, 8.5, z.k, 0.34), idle = Math.max(0, Math.sin(z.t * 2.2)) * 0.5 * (1 - z.k) * z.on, press = sq * 4.4 + (1 - z.on) * 3.0 + idle; J.hips.position.set(0, h - press, dz); J.hips.rotation.set(pit * 0.6, 0, Math.sin(z.t * 1.3) * 0.02 + (1 - z.on) * 0.12);
        J.foot.position.set(0, Math.max(0, h - 0.6), dz); J.foot.rotation.x = pit * 0.6; J.coil.position.set(0, 1.8 + Math.max(0, h - 0.6), dz); J.coil.rotation.x = pit * 0.6; J.coil.scale.y = Math.max(0.3, 1 - press / 9 + (h > 0.6 ? 0.06 : 0));
        const want = z.sp.um || z.act === 'shelter' ? 1 : 0; m._um = (m._um || 0) + (want - (m._um || 0)) * Math.min(1, z.dt * 5); const o = m._um; J.can.scale.set(lerp(0.1, 1, o), lerp(1.9, 1, o), lerp(0.1, 1, o)); J.can.position.y = Y + 37 + (1 - o) * 1.5;
      } };
  },

  // ================================================================= the dumb waiter: a hatch, a bell, somebody in the serving window
  lift(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), C = S.J('chest'), W = 12.4, D = 10.4, sil = MET('#cfd3d8', { gloss: 0.85 }), red = CLO('#9a2f35'), gold = MET('#cf9f44', { gloss: 0.7 });
    for (const [n, x, z] of [['c0', -1, -1], ['c1', 1, -1], ['c2', -1, 1], ['c3', 1, 1]]) { const K = R.j(n, 'root', x * 4.6, 1.1, z * 3.8); castor(K, 1.1, q); I.box(x * 4.6, 2.0, z * 3.8, 1.6, 1.0, 1.8, q.d, { ch: 0.2 }); }
    guts(S, I, 0, 10, 1.6, 8, 10, 5);
    // the cabinet, open in front; the shelf in it, and what is on the shelf
    I.box(0, 3.0, 0, W, 1.2, D, q.s2, { ch: 0.24 }); for (const s of [-1, 1]) S.plate(I, 1 + s, s * (W / 2 - 0.5), 10.4, 0, 1.0, 13.8, D, q.s, { ch: 0.16 }); S.plate(I, 5, 0, 10.4, D / 2 - 0.5, W - 1, 13.8, 0.9, q.s, { ch: 0.12 }); I.box(0, 17.4, 0, W, 0.9, D, q.s2, { ch: 0.2 }); I.box(0, 10, 1.4, W - 2, 12.6, 6.8, q.dk, { ch: 0 });
    const K = R.j('car', 'hips', 0, 4.4, -2.0); K.box(0, 0, 0, W - 2.4, 0.5, 5.2, q.wood, { ch: 0.06 }); K.lathe([[4.2, 0.14], [3.8, 0.6], [2.6, 2.4], [0.9, 2.9], [0.5, 3.1]], sil, { seg: 12 }); K.ball(0, 4.5, 0, 0.42, gold, { seg: 6, n: 4 }); K.lathe([[0.6, 3.6], [0.3, 3.4]], PNT('#f2efe6', { gloss: 0.7 }), { seg: 12, cap: true }); K.lathe([[2.6, 0.7], [0.3, 0.6]].map((r) => [r[0], r[1], r[1], 4.0, -1.4]), GLO('#c98a3a', 0.05), { seg: 8, cap: true });
    const H = R.j('hatch', 'hips', 0, 10.6, -D / 2 + 0.2); H.box(0, 0, 0, W - 1.8, 12.4, 0.5, q.s, { ch: 0.1 }); for (const y of [-3.2, 3.2]) H.box(0, y, -0.3, W - 4, 5.0, 0.16, q.s2, { ch: 0.1 }); H.box(0, -5.0, -0.5, 3.0, 0.5, 0.5, gold, { ch: 0.1 }); if (w) { H.text('SERVICE', 0, 3.2, -0.42, 0.26, q.lite); }
    // the window over it: a roof on four thin posts, curtains, a pulley, a bell
    for (const s of [-1, 1]) for (const e of [-1, 1]) I.box(s * (W / 2 - 0.6), 25.4, e * (D / 2 - 0.6), 0.9, 15.4, 0.9, e < 0 ? gold : q.s2, { ch: 0.16 }); I.box(0, 33.6, 0, W + 1.2, 1.4, D + 1.2, q.s, { ch: 0.3 }); I.box(0, 34.6, 0, W - 1, 0.8, D - 1, q.s2, { ch: 0.24 }); fringe(I, [-W / 2, 33.0, -D / 2 - 0.4], [W / 2, 33.0, -D / 2 - 0.4], 10, 1.7, (i) => (i % 2 ? red : gold), { wave: 1 }); if (w) I.text('TODAY  SOUP', 0, 33.7, -D / 2 - 0.66, 0.16, q.lite);
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) I.chain([[s * (W / 2 - 0.9), 32.6, -D / 2 + 1.0 + i * 2.0], [s * (W / 2 - 1.1 - (i ? 0 : 0.3)), 24, -D / 2 + 1.1 + i * 2.0], [s * (W / 2 - 0.9), 18.4, -D / 2 + 1.0 + i * 2.0]], [i ? 1.9 : 1.2, 0.4], i % 2 ? red : CLO('#83262c'), { n: 5 }); I.box(0, 25.2, D / 2 - 0.5, W - 1.6, 14.6, 0.4, q.s2, { ch: 0.06 });
    const P = R.j('pul', 'hips', 3.8, 36.4, 1.6); P.push(0, 0, 0, 0, 0, Math.PI / 2); P.ring(0, 0, 0, 1.6, 0.3, gold); P.lathe([[0.3, 0.5], [-0.3, 0.5]], q.d, { seg: 8, cap: true }); P.pop(); for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; P.rod([0, 0, 0], [0, Math.sin(a) * 1.6, Math.cos(a) * 1.6], 0.14, gold, { seg: 4 }); } for (const s of [-1, 1]) I.box(3.8 + s * 0.7, 35.9, 1.6, 0.3, 2.4, 0.9, q.d, { ch: 0.06 }); I.tube([[3.8, 36.4, 3.2], [3.8, 20, 4.4], [3.8, 5, 4.6]], 0.14, HAIR('#cbb58a'), { seg: 4 });
    const B = R.j('bell', 'hips', -3.6, 36.6, -2.0); B.lathe([[0.4, 0.2], [0, 0.6], [-1.3, 1.2], [-1.5, 1.35]], gold, { seg: 10 }); B.ball(0, -1.5, 0, 0.3, q.d, { seg: 5, n: 3 }); I.tube([[-3.6, 35.0, 0], [-3.6, 37.2, -0.6], [-3.6, 37.2, -2.0]], 0.2, q.d, { seg: 4 });
    C.lathe([[2.9, 1.3], [1.6, 1.9], [-0.2, 3.2]], q.lite, { seg: 10 }); for (const s of [-1, 1]) C.box(s * 1.0, 2.6, -1.6, 1.6, 0.9, 0.4, q.dk, { ch: 0.16, r: [0, 0, s * 0.3] });
    return { hipsH: 17.9, chestH: 3.4, post: [0, -1.8], sh: [6.0, 0.6, -0.4], view: [-1, 41], high: 38,
      go(J, z) {
        for (const n of ['c0', 'c1', 'c2', 'c3']) spinTo(J[n], 'x', -z.gone / 1.1); J.hips.position.set(0, Math.abs(Math.sin(z.gone * 0.8)) * 0.14 * z.k, 0); J.hips.rotation.set(-0.012 * z.k, 0, Math.sin(z.gone * 0.42) * 0.014 * z.k);
        const o = clamp(z.work * 1.2 - 0.1), c = 0.5 - 0.5 * Math.cos(z.t * 1.3); J.hatch.position.y = 10.6 + o * 5.5; J.hatch.scale.y = lerp(1, 0.12, o); J.car.position.y = 4.4 + o * c * 5.4; J.pul.rotation.x += z.dt * 4 * z.work; J.bell.rotation.z = Math.sin(z.t * 14) * 0.5 * Math.max(z.work * 0.5, z.act === 'ring' ? 1 : 0);
      } };
  },

  // ================================================================= the crow wheel: somebody in a cage that rolls, in a dead man's coat
  mono(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), Rr = 15.6, coat = CLO(S.P.a || '#3c3a34', { pat: [PAT.weave, 0, 0, 0] }), coat2 = CLO(shadeHex(S.P.a || '#3c3a34', 0.7)), sack = CLO('#b99a68', { pat: [PAT.weave, 0, 0, 0] }), straw = HAIR('#d9b454'), tin = MET('#a9b0b4');
    const K = R.j('wheel', 'root', 0, Rr, 0); for (const s of [-1, 1]) { K.push(s * 6.6, 0, 0, 0, 0, Math.PI / 2); K.ring(0, 0, 0, Rr - 0.7, 0.72, q.s, { flat: [1.0, 0.9] }); K.ring(0, 0, 0, Rr - 1.9, 0.2, q.bare); K.pop(); } for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, y = Math.cos(a) * (Rr - 0.7), z = Math.sin(a) * (Rr - 0.7); if (S.lost(20 + i)) continue; K.rod([-6.6, y, z], [6.6, y, z], 0.3, i % 3 ? q.wood : q.a, { seg: 6 }); if (i % 3 === 0) K.box(0, y * 1.0, z * 1.0, 1.4, 1.4, 1.4, tin, { ch: 0.3, r: [a, 0, 0] }); }
    // the yoke that hangs in it on rollers, the stuffed sack it calls a body, the coat
    for (const s of [-1, 1]) { I.tube([[s * 5.4, 3.0, -4.6], [s * 5.2, 6.4, -2.0], [s * 4.4, 7.4, 0], [s * 5.2, 6.4, 2.0], [s * 5.4, 3.0, 4.6]], 0.34, q.d, { seg: 5 }); for (const z of [-4.6, 4.6]) { I.push(s * 5.8, 2.9, z, 0, 0, Math.PI / 2); I.lathe([[0.7, 0.9], [-0.7, 0.9]], q.rub, { seg: 8, cap: q.bare }); I.pop(); } }
    guts(S, I, 0, 8.6, 0, 3.4, 4, 3); S.plate(I, 1, 0, 9.0, 0, 6.8, 6.6, 5.2, sack, { ch: 1.2, t: [0.86, 0.9] }); I.box(0, 9.0, 0.5, 7.4, 6.8, 5.0, coat, { ch: 0.8, skip: ['front'], t: [0.9, 0.9] }); for (const s of [-1, 1]) { I.box(s * 2.7, 9.0, -2.5, 1.9, 6.8, 0.5, coat, { ch: 0.16, r: [0, 0, -s * 0.08] }); I.box(s * 1.9, 11.4, -2.9, 1.4, 2.2, 0.3, coat2, { ch: 0.1, r: [0, 0, -s * 0.5] }); } for (let i = 0; i < 3; i++) I.disc(-1.4, 10.4 - i * 1.7, -2.86, 0.3, q.brass, { th: 0.12 }); for (let i = 0; i < 9; i++) I.rod([(i - 4) * 0.7, 12.2, -1.6], [(i - 4) * 0.95, 13.2 + (i % 3) * 0.4, -2.5], 0.09, straw, { seg: 4 }); I.box(2.2, 7.6, -2.8, 1.6, 1.4, 0.14, CLO('#8a3a34', { pat: [PAT.plaid, 0, 0, 0] }), { ch: 0, r: [0, 0, 0.1] });
    // the arms, out through the sides of the cage: sleeves of straw, a clapper at the end of each
    for (const [n, s] of [['al', -1], ['ar', 1]]) { const A = R.j(n, 'hips', s * 3.4, 11.0, 0); A.chain([[0, 0, 0], [s * 5, 0.6, 0], [s * 10.4, 0.2, 0]], (t) => [2.6 + t * 0.5, 2.4 + t * 0.4], coat, { n: 5 }); for (let i = 0; i < 7; i++) A.rod([s * 10.0, 0.2 + (i % 3 - 1) * 0.7, (i - 3) * 0.32], [s * (12.6 + (i % 2)), (i % 3 - 1) * 1.4, (i - 3) * 0.6], 0.12, straw, { seg: 4 }); for (let i = 0; i < 4; i++) A.box(s * (3.2 + i * 2.0), -1.9 - (i % 2) * 0.5, 0, 1.8, 2.0, 0.12, i % 2 ? coat : coat2, { ch: 0, b: [0.6, 1] }); A.box(s * 12.6, 0.9, 0, 3.6, 0.3, 2.4, q.wood, { ch: 0.06 }); const B = R.j(n + 'c', n, s * 11.2, 0.5, 0); B.box(s * 1.6, -0.5, 0, 3.6, 0.3, 2.4, q.a, { ch: 0.06 }); A.tube([[s * 7, -1.2, 0], [s * 7, -3.4, 0.3]], 0.06, q.d, { seg: 4 }); A.lathe([[-3.3, 0.8], [-5.2, 0.8]].map((r) => [r[0], r[1], r[1], s * 7, 0.3]), tin, { seg: 8, cap: true }); if (w) A.box(s * 7, -4.2, -0.52, 1.2, 1.0, 0.08, q.red, { ch: 0 }); }
    const T = R.j('tail', 'hips', 0, 5.0, 3.6); for (let i = 0; i < 6; i++) { T.box(0, 0.1 * i, 13 + i * 2.4, 0.1, 0.1, 2.4, q.d, { ch: 0 }); T.box((i % 2 ? 0.8 : -0.8), 0.1 * i, 14 + i * 2.4, 1.6, 0.1, 0.8, [CLO('#c8352e'), CLO('#e8c23a'), CLO('#f4f0e6')][i % 3], { ch: 0 }); }
    return { hipsH: 12.4, chestH: 1.5, post: [0, 0], sh: [3.4, -1, 0], view: [-3, 36], high: 32,
      go(J, z) {
        J.wheel.rotation.x = -(z.gone / Rr) % TAU; J.wheel.rotation.z = clamp(-z.turn * 0.04, -0.12, 0.12); const s = Math.sin(z.gone * 0.2) * 0.14 * z.k + Math.sin(z.t * 1.4) * 0.03; J.hips.rotation.set(0, 0, clamp(-z.turn * 0.05, -0.15, 0.15)); J.hips.position.set(0, 0, 0); J.chest.rotation.x += 0; J.spine.rotation.x = s * 0.6;
        const fl = Math.max(z.work, z.k * 0.35), f = Math.sin(z.t * 9.4); J.al.rotation.set(0, 0, 0.12 + f * 0.5 * fl + s); J.ar.rotation.set(0, 0, -0.12 - Math.sin(z.t * 9.4 + 0.7) * 0.5 * fl + s); J.alc.rotation.z = Math.max(0, Math.sin(z.t * 18)) * 0.7 * fl; J.arc.rotation.z = -Math.max(0, Math.sin(z.t * 18 + 1)) * 0.7 * fl; J.tail.rotation.set(Math.sin(z.t * 5) * 0.1 * z.k - 0.06, Math.sin(z.t * 3.1) * 0.16, 0);
      } };
  },

  // ================================================================= the flue brush: a ball of bristles with somebody balanced on it
  ball(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), C = S.J('chest'), r = 7.6, soot = HAIR('#1f1d1f'), soot2 = HAIR('#35302e'), K = R.j('ball', 'root', 0, r + 1.1, 0);
    K.ball(0, 0, 0, r - 1.2, soot2, { seg: 12, n: 7 }); const N = 150; for (let i = 0; i < N; i++) { const y = 1 - 2 * (i + 0.5) / N, a = i * 2.39996, c = Math.sqrt(1 - y * y), d = [Math.sin(a) * c, y, Math.cos(a) * c], l = r + 0.7 + S.n2(i, 2, 2) * 0.7; if (Math.abs(d[0]) > 0.9 || S.lost(i % 70 + 100)) continue; K.rod([d[0] * (r - 1.6), d[1] * (r - 1.6), d[2] * (r - 1.6)], [d[0] * l, d[1] * l, d[2] * l], 0.42, i % 4 ? soot : i % 8 ? soot2 : HAIR('#6a5440'), { seg: 4, r2: 0.18 }); }
    // the fork it rides in, hub to hub; a scraper; a roll of rods
    for (const s of [-1, 1]) { I.push(s * (r + 1.5), r + 1.1, 0, 0, 0, Math.PI / 2); I.lathe([[0.7, 1.7], [-0.7, 1.7]], q.brass, { seg: 10, cap: true }); I.lathe([[s * 1.0, 0.6], [s * -0.9, 0.6]], q.d, { seg: 6, cap: true }); I.pop(); I.chain([[s * (r + 1.7), r + 1.1, 0], [s * (r + 1.5), r + 6.6, 0], [s * 4.6, r + 10.0, 0], [s * 1.4, r + 11.0, 0]], [1.7, 0.7], q.s, { n: 8, up: [s, 0, 0] }); }
    guts(S, I, 0, r + 11.4, 0, 3, 1.6, 3); S.plate(I, 1, 0, r + 11.6, 0, 7.0, 2.6, 5.4, q.s, { ch: 0.6 }); I.box(0, r + 11.6, -2.8, 5.0, 1.2, 0.2, HAZ(q.a), { ch: 0 }); if (w) I.text('FLUES', 0, r + 12.5, -2.76, 0.16, q.lite);
    I.push(0, r + 12.4, 3.6, 0.2, 0, 0); for (let i = 0; i < 6; i++) { const x = (i - 2.5) * 0.9; I.rod([x, -2.6, 0], [x * 1.3, 8.4 + (i % 3) * 1.6, 0.6], 0.24, q.wood, { seg: 4 }); if (i % 2 === 0) { const y = 8.6 + (i % 3) * 1.6; for (let e = 0; e < 8; e++) { const a = e / 8 * TAU; I.rod([x * 1.3, y, 0.6], [x * 1.3 + Math.sin(a) * 1.9, y + 0.3, 0.6 + Math.cos(a) * 1.9], 0.12, soot, { seg: 4 }); } } } I.box(0, 0.4, 0.2, 6.6, 1.3, 1.6, fin('#6a4428', { k: KIND.rubber, gloss: 0.3, pat: [PAT.leather, 0, 0, 0] }), { ch: 0.3 }); I.pop();
    I.box(3.0, r + 9.6, -2.2, 2.0, 2.6, 1.6, CLO('#4a443c'), { ch: 0.5 }); C.chain([[-1.9, 0.6, 0.4], [0, 0.2, -1.7], [1.9, 0.6, 0.4], [0, 0.9, 1.6], [-1.9, 0.6, 0.4]], [0.9, 0.5], CLO('#b8402c', { pat: [PAT.dots, 0.8, 0, 0] }), { n: 9 }); C.chain([[-0.6, 0.2, -1.7], [-0.9, -1.6, -2.4]], [1.2, 0.2], CLO('#b8402c', { pat: [PAT.dots, 0.8, 0, 0] }), { n: 2 });
    return { hipsH: r + 12.9, chestH: 1.4, post: [0, 0], sh: [4.2, -1.8, 0], view: [-1, 42],
      go(J, z) {
        J.ball.rotation.x = -(z.gone / (r + 1)) % TAU; J.ball.rotation.y += z.turn * z.dt * 0.4; const s = Math.sin(z.t * 1.9) * 0.05 * z.on; J.hips.rotation.set(-0.1 * z.k + Math.sin(z.t * 1.4) * 0.03 * z.on + (1 - z.on) * 0.24, 0, s + clamp(-z.turn * 0.1, -0.2, 0.2)); J.hips.position.set(-Math.sin(s) * -9, 0, Math.sin(J.hips.rotation.x) * -9);
      } };
  },

  // ================================================================= the street organ: pipes, cards, and a tin monkey
  organ(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), C = S.J('chest'), cream = PNT('#f0e4c4', { gloss: 0.5 }), gold = MET('#d2a645', { gloss: 0.75 }), blue = PNT('#2f5a8a', { gloss: 0.5 }), W = 15.4, D = 9.6;
    for (const [n, s] of [['wl', -1], ['wr', 1]]) { const K = R.j(n, 'root', s * 9.0, 6.8, 2.2); wheel(K, 6.8, 1.1, q, { n: 12, rim: gold, spoke: q.a, tyre: q.d }); } I.rod([-9.4, 6.8, 2.2], [9.4, 6.8, 2.2], 0.5, q.d, { seg: 6 }); I.rod([0, 6.4, -4.0], [0, 2.4, -5.2], 0.4, q.d, { seg: 6 }); { const K = R.j('wf', 'root', 0, 1.8, -5.2); castor(K, 1.8, q); }
    guts(S, I, 0, 14, 0, 10, 9, 5); S.plate(I, 1, 0, 13.4, 0, W, 13.6, D, q.s, { ch: 0.4 }); I.box(0, 6.6, 0, W + 1.4, 1.0, D + 1.4, gold, { ch: 0.24 }); I.box(0, 20.4, 0, W + 1.4, 0.9, D + 1.4, gold, { ch: 0.24 });
    // the painted front: a panel, a flourish, two dancers that have not met yet
    I.box(0, 10.6, -D / 2 - 0.1, 13.0, 6.0, 0.3, cream, { ch: 0.1 }); I.box(0, 10.6, -D / 2 - 0.24, 12.0, 5.0, 0.1, blue, { ch: 0.04 }); if (w) { I.bits(['#...###...#', '.#.#...#.#.', '..#..o..#..', '.#.#...#.#.', '#...###...#'], 0, 10.6, -D / 2 - 0.32, 0.86, { '#': gold, o: q.red }); for (const s of [-1, 1]) { I.push(s * (W / 2 + 0.04), 13.4, 0, 0, -s * Math.PI / 2, 0); I.box(0, 0, 0, 7.4, 9.6, 0.1, cream, { ch: 0 }); LOGO(I, S, 'note', 0, 0.6, -0.1, 4.6); I.text('WALTZ', 0, -3.4, -0.1, 0.24, q.red); I.pop(); } }
    // the pipes: brass outside, wood in the middle, the longest at the ends
    for (let i = 0; i < 11; i++) { const x = (i - 5) * 1.34, h = 5.6 + Math.abs(i - 5) * 1.25, r = 0.58; if (S.lost(20 + i)) continue; I.lathe([[14.4 + h, r], [14.4, r], [13.6, 0.24]].map((e) => [e[0], e[1], e[1], x, -D / 2 - 0.7]), i % 5 === 0 ? q.wood : gold, { seg: 8 }); I.box(x, 15.7, -D / 2 - 1.26, 0.7, 0.6, 0.12, q.dk, { ch: 0 }); I.lathe([[14.5 + h, r * 0.7], [14.4 + h, r * 0.7]].map((e) => [e[0], e[1], e[1], x, -D / 2 - 0.7]), q.dk, { seg: 8, cap: true }); }
    // the crank, the cards going through it, the drum
    const K = R.j('crank', 'hips', W / 2 + 0.6, 14.0, 0.6); K.push(0, 0, 0, 0, 0, Math.PI / 2); K.lathe([[0.6, 0.9], [-0.9, 0.9]], q.d, { seg: 8, cap: true }); K.pop(); K.rod([0.8, 0, 0], [0.8, 3.4, 0], 0.26, q.bare, { seg: 4 }); K.rod([0.6, 3.4, 0], [3.0, 3.4, 0], 0.46, q.red, { seg: 6 });
    const B = R.j('book', 'hips', -W / 2 - 0.4, 17.4, 1.0); for (let i = 0; i < 7; i++) B.box(-1.3 - (i % 2) * 0.4, -0.7 - i * 1.0, (i % 2 ? 0.5 : -0.5), 2.6, 0.12, 3.4, PNT(i % 2 ? '#d9cba4' : '#e6dab6', { pat: [PAT.perf, 0.8, 0, 0] }), { ch: 0, r: [0, 0, i % 2 ? 0.32 : -0.32] });
    I.push(W / 2 - 2.4, 22.9, 2.2); I.lathe([[1.9, 1.9], [-1.7, 1.9]], q.red, { seg: 12, cap: cream }); I.ring(0, 1.9, 0, 1.95, 0.2, gold); I.ring(0, -1.7, 0, 1.95, 0.2, gold); I.pop();
    // the monkey: tin, a red jacket, cymbals; it does not blink
    const M = R.j('mon', 'hips', -W / 2 + 2.6, 20.9, 0.4), fur = PNT('#6a4a30'); M.box(0, 1.8, 0, 2.6, 3.0, 2.0, q.red, { ch: 0.4 }); M.box(0, 1.9, -1.04, 0.3, 2.6, 0.1, gold, { ch: 0 }); M.ball(0, 4.5, 0, [1.5, 1.4, 1.4], fur, { seg: 8, n: 5 }); M.ball(0, 4.1, -1.0, [0.9, 0.8, 0.6], PNT('#e0bf96'), { seg: 6, n: 4 }); for (const s of [-1, 1]) { M.disc(s * 0.5, 4.9, -1.36, 0.36, PNT('#ffffff'), { th: 0.1 }); M.disc(s * 0.5, 4.9, -1.44, 0.16, q.dk, { th: 0.06 }); M.disc(s * 1.55, 4.6, 0.1, 0.6, PNT('#e0bf96'), { r: [0, -s * 0.6, 0], th: 0.3 }); M.box(s * 0.8, 0.2, -1.1, 0.9, 0.7, 2.2, fur, { ch: 0.2 }); } M.box(0, 6.0, 0.1, 1.9, 0.9, 1.9, q.red, { ch: 0.3 }); M.box(0, 3.55, -1.62, 0.9, 0.14, 0.06, q.dk, { ch: 0 });
    for (const [n, s] of [['ma', -1], ['mb', 1]]) { const A = R.j(n, 'mon', s * 1.3, 2.8, 0); A.chain([[0, 0, 0], [s * 0.5, -0.5, -1.2], [0, -0.3, -2.3]], [0.7, 0.7], q.red, { n: 3 }); A.disc(s * -0.1, -0.3, -2.6, 1.25, gold, { r: [0, s * Math.PI / 2, 0], th: 0.16 }); }
    I.tube([[2.2, 20.6, -D / 2 - 0.4], [2.2, 19.0, -D / 2 - 1.8]], 0.08, gold, { seg: 4 }); I.lathe([[19.0, 0.95], [17.4, 0.75]].map((e) => [e[0], e[1], e[1], 2.2, -D / 2 - 2.0]), MET('#a9b0b4'), { seg: 8, bot: true });
    C.lathe([[1.0, 1.4], [-0.2, 3.0]], gold, { seg: 10 }); C.lathe([[5.6, 1.5], [3.4, 2.6], [1.0, 3.4]], q.red, { seg: 10 }); for (let i = 0; i < 3; i++) C.disc(0, 4.8 - i * 1.3, -1.9 - i * 0.62, 0.3, gold, { th: 0.2 }); for (const s of [-1, 1]) { C.box(s * 1.2, 5.6, -1.6, 1.8, 1.2, 0.4, q.lite, { ch: 0.2, r: [0, 0, s * 0.35] }); C.box(s * 3.0, 3.2, 0, 1.4, 0.4, 2.0, gold, { ch: 0.1 }); }
    return { hipsH: 21.0, chestH: 6.4, post: [0, 0.4], sh: [6.0, -3.0, -1], view: [-1, 40],
      go(J, z) {
        spinTo(J.wl, 'x', -z.gone / 6.8); spinTo(J.wr, 'x', -z.gone / 6.8); spinTo(J.wf, 'x', -z.gone / 1.8); const wk = z.work, b = Math.sin(z.t * 6.0) * 0.012 * wk; J.hips.rotation.set(-0.02 * z.k, 0, b + Math.sin(z.gone * 0.3) * 0.012 * z.k); J.hips.position.set(0, Math.abs(Math.sin(z.t * 6.0)) * 0.24 * wk, 0); J.crank.rotation.x -= z.dt * 6.2 * wk; J.book.position.y = 17.4 + ((z.t * 0.8 * wk) % 1) * 0.9;
        const cl = Math.pow(Math.max(0, Math.sin(z.t * 6.0)), 3) * wk; J.ma.rotation.y = -0.75 * (1 - cl); J.mb.rotation.y = 0.75 * (1 - cl); J.mon.rotation.y = Math.sin(z.t * 0.4) * 0.5 * z.on; J.mon.position.y = 20.9 + cl * 0.3;
      } };
  },

  // ================================================================= the paving beetle: carries its own street in its back
  beetle(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), Y = 6.6, sett = (i) => PNT(['#8d8f92', '#777a7e', '#9a968c', '#6c6f74'][i % 4], { gloss: 0.1 });
    guts(S, I, 0, Y, 1, 8, 2.4, 10); I.box(0, Y, 0, 11.6, 4.4, 17.4, q.s2, { ch: 1.0 }); I.box(0, Y - 2.2, 0, 9.4, 0.8, 15, q.d, { ch: 0.3 });
    // the load: setts, stacked as setts are
    for (let k = 0; k < 2; k++) for (let i = 0; i < 4; i++) for (let j = 0; j < 5; j++) { const n = i + j * 4 + k * 20; if (k && S.n2(n, 2, 2) < 0.35) continue; I.box((i - 1.5) * 2.4, Y + 2.9 + k * 1.7, -3.2 + j * 2.5, 2.2, 1.6, 2.3, sett(n + (n >> 2)), { ch: 0.22, r: [0, (S.n2(n, 3, 3) - 0.5) * 0.16, 0] }); }
    for (const [n, s] of [['el', -1], ['er', 1]]) { const K = R.j(n, 'hips', s * 5.9, Y + 1.2, 0); S.plate(K, 2 + s, -s * 2.9, 3.3, 1.6, 6.2, 3.8, 15.6, q.s, { ch: 1.3, t: [0.6, 0.86], tx: -s * 1.0 }); K.box(-s * 2.5, 5.3, 1.6, 0.7, 0.4, 12.4, q.a, { ch: 0.1 }); if (w) { for (let i = 0; i < 4; i++) K.disc(-s * 1.6, 5.0, -3.4 + i * 3.4, 0.36, q.bare, { r: [Math.PI / 2, 0, 0], th: 0.3 }); K.push(s * 0.26, 3.0, 1.6, 0, -s * Math.PI / 2, 0); K.box(0, -0.6, 0, 11.6, 1.2, 0.1, HAZ(q.a), { ch: 0 }); K.pop(); } }
    S.plate(I, 6, 0, Y + 2.2, -8.0, 10.8, 5.0, 4.4, q.s, { ch: 1.1, t: [0.74, 0.8] }); if (w) I.text('ROADS', 0, Y + 1.9, -10.24, 0.28, q.lite); for (const s of [-1, 1]) { I.disc(s * 3.9, Y + 0.2, -10.2, 0.85, q.bare, { th: 0.4 }); I.disc(s * 3.9, Y + 0.2, -10.44, 0.62, q.g, { th: 0.06 }); I.tube([[s * 2.6, Y - 1.4, -9.6], [s * 4.2, Y - 2.8, -12.4], [s * 1.6, Y - 3.6, -13.8]], (t) => 0.8 - t * 0.4, q.bare, { seg: 5 }); }
    // the ram: up, and down on it
    const K = R.j('ram', 'hips', 0, Y - 0.6, -12.0); K.rod([0, 0, 0], [0, 5.0, 0], 0.55, q.bare, { seg: 8 }); K.box(0, -0.7, 0, 3.6, 1.5, 3.2, q.d, { ch: 0.24 }); K.box(0, -1.6, 0, 3.8, 0.5, 3.4, HAZ(q.a), { ch: 0.08 }); I.rod([0, Y + 1.4, -10.0], [0, Y + 1.4, -12.0], 0.9, q.d, { seg: 8 }); I.lathe([[Y + 4.0, 0.95], [Y - 0.2, 0.95]].map((r) => [r[0], r[1], r[1], 0, -12.0]), q.s2, { seg: 8, cap: true });
    const G = R.j('drum', 'root', 0, 2.6, 9.6); G.push(0, 0, 0, 0, 0, Math.PI / 2); G.lathe([[4.8, 2.4], [4.6, 2.6], [-4.6, 2.6], [-4.8, 2.4]], sett(1), { seg: 14, cap: q.d }); G.pop(); G.box(0, 2.62, 0, 9.0, 0.12, 0.5, q.d, { ch: 0 }); for (const s of [-1, 1]) I.chain([[s * 5.4, Y, 6.4], [s * 5.5, 4.6, 9.2], [s * 5.4, 2.6, 9.6]], [0.9, 0.7], q.a, { n: 3 });
    const hip = {}, foot = {}, A = 4.8, B = 5.6;
    for (const [m, s] of [['L', -1], ['R', 1]]) for (let i = 0; i < 3; i++) { const n = m + i, z = -5.6 + i * 5.0; hip[n] = [s * 5.0, Y - 1.0, z]; foot[n] = [s * 10.2, 0.6, z * 1.25]; const a = R.j(n + 'a', 'hips', ...hip[n]), b = R.j(n + 'b', n + 'a', 0, -A, 0), c = R.j(n + 'c', n + 'b', 0, -B, 0); bone(a, A, 1.25, 1.0, q.s, { knee: q.d }); bone(b, B, 1.0, 0.8, q.s2, { knee: q.bare }); c.box(0, 0, -0.2, 2.4, 1.2, 2.8, q.rub, { ch: 0.3 }); }
    return { hipsH: Y + 4.4, chestH: 1.6, post: [0, -8.0], sh: [4.8, -0.6, 1], view: [-6, 26],
      go(J, z) {
        const C1 = 11, wk = z.work; J.hips.position.set(0, Math.sin(z.gone / C1 * TAU * 2) * 0.18 * z.k - (1 - z.on) * 3.2, 0); J.hips.rotation.set(0, 0, Math.sin(z.gone / C1 * TAU) * 0.02 * z.k);
        for (const [g, s] of [['L', -1], ['R', 1]]) for (let i = 0; i < 3; i++) { const n = g + i, [d, u] = tread(z.gone, C1, ((i + (s > 0 ? 1 : 0)) % 2) * 0.5, 0.62, 2.0, z.k); plant(J, n, hip[n], A, B, foot[n][0], down(J, foot[n][1] + u), foot[n][2] + d, 1); }
        spinTo(J.drum, 'x', -z.gone / 2.6); J.el.rotation.z = lerp(J.el.rotation.z, wk * 0.85, 0.12); J.er.rotation.z = lerp(J.er.rotation.z, -wk * 0.85, 0.12); const c = (z.t * 1.9) % 1, up = c < 0.6 ? smooth(c / 0.6) : 1 - Math.pow((c - 0.6) / 0.14, 2) * (c < 0.74 ? 1 : 0) - (c >= 0.74 ? 1 : 0); J.ram.position.y = Y - 0.6 + wk * (up * 4.2 - 3.4);
      } };
  },

  // ================================================================= the lantern hound: a flame in a cage of ribs, and nowhere it would rather be
  hound(S, R) {
    const q = S.f, w = S.q > 1, I = S.J('hips'), C = S.J('chest'), Y = 15.6, fire = GLO('#ffb648', 0.9), hoop = S.f.s;
    // a spine, a cage of ribs, and the light in it
    I.push(0, Y, 0, Math.PI / 2, 0, 0); I.lathe([[7.0, 0.4, 0.5], [5.6, 1.9, 2.2], [1.4, 2.0, 2.5], [-2.6, 1.0, 1.4], [-3.6, 0.2, 0.3]].map((r) => [r[0], r[1], r[2], 0, 0.5]), fire, { seg: 10 }); I.pop();
    for (let i = 0; i < 7; i++) { const z = -7.0 + i * 1.75, k = [0.74, 1, 1.04, 1, 0.9, 0.76, 0.6][i]; if (S.lost(20 + i)) continue; I.ring(0, Y - 0.4 * k, z, 3.0 * k, 0.26, hoop, { r: [Math.PI / 2, 0, 0], Rz: 3.8 * k }); }
    for (const s of [-1, 1]) I.chain([[s * 1.2, Y - 3.7, -6.6], [s * 1.3, Y - 3.9, -2], [s * 0.7, Y - 1.8, 4.2]], [0.5, 0.4], hoop, { n: 4 });
    for (let i = 0; i < 11; i++) I.box(0, Y + 3.4 - Math.max(0, i - 6) * 0.12, -8.0 + i * 1.6, 1.3 - i * 0.03, 1.0, 1.2, i % 2 ? q.s2 : q.d, { ch: 0.24, t: [0.6, 0.8] }); I.rod([0, Y + 2.8, -8.6], [0, Y + 2.4, 8.4], 0.36, q.d, { seg: 6 });
    S.plate(I, 1, 0, Y + 1.2, -7.4, 6.2, 5.0, 3.4, q.s, { ch: 1.0, t: [0.76, 0.8] }); S.plate(I, 2, 0, Y + 1.0, 7.0, 5.8, 5.0, 4.0, q.s, { ch: 1.1, t: [0.7, 0.8] }); if (w) for (const s of [-1, 1]) { I.push(s * 2.86, Y + 0.6, 7.0, 0, -s * Math.PI / 2, 0); LOGO(I, S, 'paw', 0, 0, 0, 2.6); I.pop(); }
    // the neck, long; the collar, and the bell-lamp on it
    I.chain([[0, Y + 1.8, -7.6], [0, Y + 3.8, -9.6], [0, Y + 5.6, -10.8]], (t) => [3.2 - t * 0.9, 3.4 - t * 1.1], RUB('#2b2a2e', { pat: [PAT.rib, 0.42, 0.6, 0] }), { n: 5 }); C.lathe([[0.4, 1.7], [-0.6, 1.8]], q.a, { seg: 10 }); { const K = R.j('tag', 'chest', 0, -0.6, -1.6); lantern(K, 0, -3.3, -0.2, 0.84, q, q.g, { f: q.brass, loop: 1 }); }
    const T = R.j('tail', 'hips', 0, Y + 2.6, 8.8); T.chain([[0, 0, 0], [0, 1.0, 3.4], [0, 3.6, 6.4], [0, 6.6, 7.4]], (t) => [0.7 - t * 0.36, 0.7 - t * 0.36], q.d, { n: 7 }); T.lathe([[9.0, 0.03], [7.8, 0.44], [6.6, 0.26]].map((r) => [r[0], r[1], r[1], 0, 7.5]), fire, { seg: 6 });
    const hip = {}, A = 7.6, B = 8.2, legs = [['FL', -1, -7.2, -1], ['FR', 1, -7.2, -1], ['BL', -1, 7.2, 1], ['BR', 1, 7.2, 1]];
    for (const [n, s, z] of legs) { hip[n] = [s * 2.7, Y - 0.4, z]; const a = R.j(n + 'a', 'hips', ...hip[n]), b = R.j(n + 'b', n + 'a', 0, -A, 0), c = R.j(n + 'c', n + 'b', 0, -B, 0); bone(a, A, z > 0 ? 1.5 : 1.15, 0.66, q.s, { knee: q.brass, rod: q.bare }); bone(b, B, 0.62, 0.44, q.d, { knee: q.brass }); c.box(0, 0.05, -0.7, 1.7, 0.9, 2.7, q.rub, { ch: 0.3 }); for (const e of [-0.5, 0.5]) c.box(e, 0.1, -2.1, 0.6, 0.6, 0.7, q.d, { ch: 0.14 }); }
    return { hipsH: Y + 5.4, chestH: 1.4, post: [0, -10.8], sh: [2.6, -4.6, 3], view: [-3, 34],
      go(J, z) {
        const run = clamp((z.v - 48) / 40), C1 = lerp(26, 52, run), p = z.gone / C1 * TAU, off = run > 0.4 ? { FL: 0, FR: 0.12, BL: 0.52, BR: 0.64 } : { FL: 0, FR: 0.5, BL: 0.5, BR: 0 }, rest = 1 - z.on;
        J.hips.position.set(0, Math.sin(p * (run > 0.4 ? 1 : 2) + 0.6) * lerp(0.4, 1.6, run) * z.k - rest * 11 - 0.5, 0); J.hips.rotation.set(Math.sin(p) * 0.09 * run * z.k, 0, Math.sin(p) * 0.02 * z.k * (1 - run));
        for (const [n, s, zz, out] of legs) { const [d, u] = tread(z.gone, C1, off[n], lerp(0.55, 0.36, run), lerp(3.2, 5.4, run), z.k); plant(J, n, hip[n], A, B, hip[n][0] + s * 0.4, down(J, 0.6 + u), zz + d * (run > 0.4 ? 1.1 : 1) + (rest > 0.5 ? (zz < 0 ? -5 : 1) * rest : 0), out, 0); }
        const wag = z.sp.hp ? 1 : 0.35; J.tail.rotation.set(-0.1 + z.k * 0.1, Math.sin(z.t * (z.sp.hp ? 13 : 3.2)) * 0.5 * wag * z.on, 0); J.tag.rotation.x = Math.sin(p * 2) * 0.3 * z.k; J.spine.rotation.x = -z.work * (0.62 + 0.08 * Math.sin(z.t * 9));
      } };
  },
};
export const FORM_KEYS = Object.keys(FORMS);

// a chassis of its own kind, as torso.js wants a torso
export function errandTorso(S) {
  const R = new Rig(S), o = (FORMS[S.d.form] || FORMS.ball)(S, R), C = S.J('chest'), y = o.chestH;
  // (the post the collar is on: down into whatever it stands on)
  C.lathe([[y + 0.2, 0.78], [-0.7, 0.9]], RIB(S.f.d, 0.5), { seg: 10 }); C.lathe([[-0.1, 1.25], [-0.6, 1.35]], S.f.j, { seg: 10, cap: true });
  return { tracked: true, errand: true, rig: R.list, go: o.go, lift: o.lift || 0, frame: o.view, high: o.high || 0, hipsH: o.hipsH, waistH: 0, chestH: o.chestH, neckH: 0.5, collar: 0.95, neckR: 0.8, chestW: 4, chestD: 3, waistW: 4, waistD: 3, hipsW: 6, hipsD: 6, hipsZ: 0, bust: 0,
    sh: o.sh || [2.5, 0, 0], hip: [1.5, 0], post: o.post || [0, 0], spin: [], prof: null };
}

// ================================================================================================= the heads they came with
// each looks out of a pane like every other machine's (face.js: 'o_eyes'), and round the pane is whatever the job suggested
export function errandHead(S, H) {
  const K = S.J('head'), g = S.g, q = S.f, d = S.d, k = 1 + g.head * 0.05, w = S.q > 1, scr = { ...q.glass, pat: [PAT.face, 0, 0, 0] };
  let W = 5.2, h = 5.0, hz = 2.4, hatR = null, hatY = null;
  const box = (y, ww, hh, dd, f, o = {}) => K.box((o.x || 0) * k, y * k, (o.z || 0) * k, ww * k, hh * k, dd * k, f, { ch: 0.3, ...o }), plate = (i, y, ww, hh, dd, f, o = {}) => S.plate(K, i, (o.x || 0) * k, y * k, (o.z || 0) * k, ww * k, hh * k, dd * k, f, { ch: 0.24, ...o }), turn = (R, f, o = {}) => K.lathe(R.map((r) => [r[0] * k, r[1] * k, (r[2] ?? r[1]) * k, (r[3] || 0) * k, (r[4] || 0) * k]), f, { seg: 12, ...o });
  const pane = (y, ww, hh, z) => { const a = ww / 2 * k, b = hh / 2 * k; K.push(0, y * k, z * k); K.quad([a, b, 0], [-a, b, 0], [-a, -b, 0], [a, -b, 0], scr, [0, 0, 1, 0, 1, 1, 0, 1]); K.pop(); };
  const frame = (y, ww, hh, z, f, t = 0.4) => { for (const s of [-1, 1]) { box(y + s * (hh / 2 + t / 2), ww + t * 2, t, 0.5, f, { z, ch: 0.08 }); K.box(s * (ww / 2 + t / 2) * k, y * k, z * k, t * k, hh * k, 0.5 * k, f, { ch: 0.08 }); } };
  turn([[1.4, 0.65], [0.1, 0.75]], q.d);
  const inside = (y, a, b, c) => { if (S.open) box(y, a, b, c, q.d, { ch: 0.1 }); };
  switch (d.head) {
    case 'lamp': { h = 7.2; W = 5.4; inside(3.8, 3, 3, 3); turn([[1.8, 2.7], [1.2, 2.2]], q.d, { sides: 6, cap: true }); turn([[6.2, 2.8], [1.8, 2.5]], q.s, { sides: 6, hole: S.hole(6, 2, 1) }); turn([[8.6, 0.2], [8.0, 0.7], [7.4, 1.4], [6.2, 3.3], [6.0, 3.3]], q.s, { sides: 6, bot: true }); frame(4.0, 4.2, 3.7, -2.62, q.brass, 0.34); pane(4.0, 4.2, 3.7, -2.72); K.ring(0, 9.0 * k, 0, 0.6 * k, 0.12, q.brass, { r: [Math.PI / 2, 0, 0] }); hatY = 7.4; hatR = 1.8; break; }
    case 'goggle': { h = 5.0; W = 6.8; inside(2.9, 4, 2, 2.6); plate(1, 3.0, 6.8, 4.2, 4.4, q.s, { ch: 0.9 }); box(3.0, 7.2, 1.2, 3.4, q.rub, { z: 0.6 }); frame(3.0, 5.4, 2.9, -2.3, q.rub, 0.5); pane(3.0, 5.4, 2.9, -2.44); if (w) { K.rod([2.8 * k, 3.4 * k, 0.8 * k], [3.4 * k, 7.6 * k, 1.0 * k], 0.34 * k, q.a, { seg: 6 }); box(7.4, 0.9, 1.0, 0.9, q.red, { x: 3.4, z: 1.0 }); } break; }
    case 'bulb': { const sk = RUB('#b79fae', { gloss: 0.8 }); h = 5.2; W = 5.0; hz = 2.3; inside(2.8, 3, 2, 2.6); turn([[5.2, 1.2], [4.8, 2.2], [3.0, 2.6], [1.4, 2.1], [0.8, 1.2]], sk, { hole: S.hole(5, 3, 1), top: true }); frame(3.0, 3.7, 2.7, -2.5, q.a, 0.34); pane(3.0, 3.7, 2.7, -2.62); for (const s of [-1, 1]) { K.tube([[s * 1.3 * k, 4.8 * k, -0.4], [s * 1.8 * k, 6.8 * k, -1.0], [s * 2.2 * k, 8.4 * k, -1.5]], (t) => (0.42 - t * 0.12) * k, sk, { seg: 6 }); K.ball(s * 2.2 * k, 8.8 * k, -1.6 * k, 0.72 * k, q.g, { seg: 8, n: 5 }); } hatY = 5.1; hatR = 1.6; break; }
    case 'kettle': { const br = MET('#c99a45', { gloss: 0.75 }); h = 5.6; W = 5.4; hz = 2.7; inside(3, 3, 3, 3); turn([[5.0, 1.8], [4.6, 2.4], [2.8, 2.8], [1.2, 2.3], [0.8, 1.4]], br, { hole: S.hole(6, 3, 1), top: true }); turn([[6.0, 0.3], [5.7, 0.9], [5.0, 1.9]], br, { bot: true }); K.ball(0, 6.4 * k, 0, 0.5 * k, q.wood, { seg: 6, n: 4 }); K.tube([[2.5 * k, 2.4 * k, -0.6 * k], [3.8 * k, 3.0 * k, -0.9 * k], [4.4 * k, 4.6 * k, -1.2 * k]], (t) => (0.62 - t * 0.26) * k, br, { seg: 6 }); K.tube([[-2.4 * k, 4.4 * k, 0], [-4.2 * k, 4.6 * k, 0], [-4.4 * k, 2.4 * k, 0], [-2.7 * k, 1.8 * k, 0]], 0.3 * k, q.wood, { seg: 6 }); frame(3.0, 4.0, 2.9, -2.72, br, 0.34); pane(3.0, 4.0, 2.9, -2.84); break; }
    case 'cap': { h = 6.4; W = 5.4; inside(3, 3.4, 3, 3); plate(1, 3.2, 5.2, 4.6, 4.6, q.s, { ch: 0.6 }); frame(3.0, 4.0, 3.1, -2.36, q.a, 0.36); pane(3.0, 4.0, 3.1, -2.5); const c = CLO(S.P.s2 || '#1f2a52'); turn([[7.2, 2.5, 2.4, 0, -0.2], [6.5, 3.4, 3.2, 0, -0.2], [5.8, 2.9, 2.7]], c, { top: true }); turn([[5.9, 2.95, 2.75], [5.1, 2.85, 2.65]], q.dk); K.box(0, 5.0 * k, -3.3 * k, 4.6 * k, 0.24 * k, 1.7 * k, q.dk, { ch: 0.08, r: [0.28, 0, 0], t: [1, 1] }); if (w) K.bits(['.#.', '###', '#.#'], 0, 6.2 * k, -3.32 * k, 0.34 * k, { '#': q.brass }); if (w) K.chain([[-2.0 * k, 1.6 * k, -2.5 * k], [0, 1.2 * k, -2.8 * k], [2.0 * k, 1.6 * k, -2.5 * k]], [0.7 * k, 0.4], HAIR('#6a5a48'), { n: 5 }); hatY = 7.0; break; }
    case 'froglid': { h = 4.4; W = 7.4; hz = 2.9; inside(2.6, 5, 1.6, 3); turn([[4.4, 1.4, 1.2], [4.0, 3.0, 2.4], [2.6, 3.7, 2.9], [1.0, 3.2, 2.5], [0.8, 2.0, 1.6]], q.s, { hole: S.hole(6, 3, 1), top: true }); frame(2.8, 5.0, 2.0, -2.84, q.a, 0.3); pane(2.8, 5.0, 2.0, -2.96); for (const s of [-1, 1]) { K.ball(s * 2.3 * k, 4.4 * k, -0.6 * k, 1.1 * k, q.s, { seg: 8, n: 5 }); K.disc(s * 2.35 * k, 4.7 * k, -1.62 * k, 0.62 * k, q.g, { th: 0.1 }); } if (w) K.ring(0, 5.1 * k, 0.8 * k, 1.1 * k, 0.16, q.bare, { r: [Math.PI / 2, 0, 0] }); break; }
    case 'muffle': { const fur = fin(shadeHex(S.shellHex, 1.2), { k: KIND.hair, gloss: 0.05, pat: [PAT.fur, 0, 0, 0] }); h = 5.4; W = 5.8; hz = 2.6; inside(3, 3, 2, 3); K.ball(0, 3.0 * k, 0.2 * k, [2.9 * k, 2.5 * k, 2.6 * k], fur, { seg: 10, n: 6, hole: S.hole(5, 3, 1) }); frame(3.1, 4.6, 2.6, -2.5, q.brass, 0.34); pane(3.1, 4.6, 2.6, -2.62); for (const s of [-1, 1]) { const p = [[s * 0.9 * k, 5.0 * k, -0.8 * k], [s * 2.0 * k, 7.4 * k, -1.8 * k], [s * 3.6 * k, 8.8 * k, -2.0 * k]]; K.tube(p, 0.16 * k, q.d, { seg: 4 }); for (let i = 1; i < 7; i++) { const t = i / 7, x = lerp(p[0][0], p[2][0], t) + s * Math.sin(t * 3.1) * -0.3 * k, y = lerp(p[0][1], p[2][1], t) + Math.sin(t * 3.1) * 0.55 * k, z = lerp(p[0][2], p[2][2], t); for (const e of [-1, 1]) K.rod([x, y, z], [x + e * 0.9 * k * (1 - t * 0.4), y + 0.6 * k, z], 0.08 * k, fur, { seg: 4 }); } } break; }
    case 'horn': { const gold = MET('#cf9f44', { gloss: 0.7 }); h = 6.2; W = 5.0; inside(3, 3, 3, 3); plate(1, 3.2, 4.8, 4.4, 4.2, q.s, { ch: 0.4 }); frame(3.2, 3.6, 3.0, -2.16, gold, 0.34); pane(3.2, 3.6, 3.0, -2.3); for (const s of [-1, 1]) { K.push(s * 2.5 * k, 3.4 * k, 0.2 * k, 0, 0, -s * Math.PI / 2 + s * 0.4); K.lathe([[2.8 * k, 1.6 * k], [1.8 * k, 0.8 * k], [0, 0.4 * k]], gold, { seg: 10 }); K.pop(); } const c = CLO('#b8402c'); turn([[8.0, 1.0, 1.4], [7.0, 1.9, 2.6], [5.6, 2.2, 2.4]], c, { top: true }); K.box(-2.1 * k, 7.0 * k, 0.6 * k, 0.3 * k, 3.2 * k, 1.2 * k, CLO('#f0e6cc'), { ch: 0, r: [0.4, 0, 0.2] }); hatY = 7.6; break; }
    case 'veil': { const blk = PNT('#17151a', { gloss: 0.7 }), cr = CLO('#1e1b22'); h = 5.6; W = 5.0; inside(3, 3, 3, 3); plate(1, 3.0, 4.6, 4.8, 4.4, q.s, { ch: 0.9 }); frame(3.0, 3.6, 3.1, -2.26, blk, 0.34); pane(3.0, 3.6, 3.1, -2.4); turn([[5.6, 3.9, 3.7], [5.2, 4.0, 3.8]], cr, { cap: true }); turn([[10.4, 2.3], [9.8, 2.5], [5.6, 2.35]], cr, { top: true }); turn([[6.7, 2.46], [5.7, 2.44]], CLO('#3a3440', { gloss: 0.3 })); for (const s of [-1, 1]) K.chain([[s * 0.5 * k, 6.0 * k, 2.4 * k], [s * 0.9 * k, 3.4 * k, 3.4 * k], [s * 1.3 * k, 0.2 * k, 3.7 * k]], [1.3 * k, 0.14], cr, { n: 4 }); hatY = 10.2; hatR = 2.4; break; }
    case 'block': { h = 6.0; W = 5.6; inside(3, 3, 3, 3); plate(1, 3.2, 5.2, 4.8, 4.8, q.wood, { ch: 0.24 }); for (const y of [1.2, 5.2]) box(y, 5.4, 0.5, 5.0, q.s, { ch: 0.08 }); frame(3.2, 4.0, 3.0, -2.44, q.s2, 0.34); pane(3.2, 4.0, 3.0, -2.58); const pap = PNT('#e8e0c8'); K.hexa([[-2.9, 5.6, -2.2], [2.9, 5.6, -2.2], [-2.9, 8.2, -0.3], [2.9, 8.2, -0.3], [-2.9, 5.6, 2.2], [2.9, 5.6, 2.2], [-2.9, 8.2, 0.3], [2.9, 8.2, 0.3]].map((p) => p.map((v) => v * k)), pap, { ch: 0.05 }); if (w) K.text('WANTED', 0, 6.7 * k, -1.75 * k, 0.15 * k, q.ink, { r: [0.63, 0, 0] }); if (w) K.rod([2.7 * k, 5.0 * k, -2.0 * k], [2.8 * k, 5.2 * k, 2.4 * k], 0.24 * k, PNT('#e0b03a'), { seg: 6 }); hatY = 7.8; break; }
    case 'nozzle': { h = 4.8; W = 4.6; hz = 2.6; inside(2.6, 2.6, 2, 2.6); K.push(0, 2.6 * k, 0, Math.PI / 2, 0, 0); K.lathe([[2.4 * k, 1.5 * k], [1.6 * k, 2.2 * k], [-1.4 * k, 2.4 * k], [-2.4 * k, 2.1 * k]], q.s, { seg: 10, hole: S.hole(5, 3, 1), top: true }); K.ring(0, -2.3 * k, 0, 2.3 * k, 0.36 * k, q.brass); K.ring(0, 0.8 * k, 0, 2.36 * k, 0.2 * k, q.brass); K.pop(); pane(2.6, 3.4, 3.4, -2.52); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; K.lathe([[0.2, 0.2], [-0.1, 0.2]].map((r) => [(2.6 + Math.cos(a) * 2.3) * k + r[0], r[1], r[1], Math.sin(a) * 2.3 * k, -2.7 * k]), q.bare, { seg: 5, cap: true }); } K.chain([[0, 4.8 * k, -1.2 * k], [0, 6.0 * k, 0.6 * k], [0, 4.6 * k, 2.2 * k]], [0.24, 1.2 * k], RUB('#6d7f5a', { gloss: 0.6 }), { n: 4 }); hatY = 4.8; break; }
    case 'bush': { const lf = (i) => fin(i % 3 ? '#4c7a34' : '#638f3e', { k: KIND.hair, gloss: 0.05, pat: [PAT.fur, 0, 0, 0] }); h = 6.2; W = 6.0; hz = 2.8; inside(3, 3, 3, 3); if (!S.lost(1)) K.box(0, 3.4 * k, 0.1, 5.8 * k, 5.4 * k, 5.4 * k, lf(1), { ch: 0.7 }); for (let i = 0; i < 16; i++) { const n = S.n2, x = (n(i, 1, 1) - 0.5) * 5.6, y = 1.4 + n(i, 2, 2) * 4.8, s = i % 2 ? 1 : -1; if (i % 4 === 0) K.box(x * k, 6.0 * k, (n(i, 3, 3) - 0.5) * 4 * k, 1.3 * k, 0.8 * k, 1.3 * k, lf(i), { ch: 0.2 }); else K.box(s * 2.8 * k, y * k, (n(i, 4, 4) - 0.4) * 4 * k, 0.7 * k, 1.2 * k, 1.3 * k, lf(i), { ch: 0.16 }); } frame(3.2, 4.0, 2.8, -2.7, q.s, 0.4); pane(3.2, 4.0, 2.8, -2.84); K.ball(1.9 * k, 6.4 * k, -1.2 * k, 0.6 * k, PNT('#d86a80'), { seg: 6, n: 4 }); hatY = 6.2; break; }
    case 'horse': { const dap = { ...q.s, pat: [PAT.dots, 1.5, 0, 0] }, mane = HAIR(S.P.a || '#5a4030'); h = 6.4; W = 4.4; hz = 2.6; inside(3.4, 2.6, 2.6, 3); if (!S.lost(1)) K.box(0, 3.6 * k, 0.4 * k, 4.4 * k, 4.6 * k, 4.8 * k, dap, { ch: 0.8 }); K.box(0, 2.4 * k, -3.4 * k, 3.4 * k, 3.0 * k, 4.4 * k, dap, { ch: 0.7, r: [0.24, 0, 0], t: [0.86, 1] }); K.box(0, 1.6 * k, -5.5 * k, 3.3 * k, 1.9 * k, 1.0 * k, RUB('#5a4640'), { ch: 0.4 }); for (const s of [-1, 1]) { K.disc(s * 0.8 * k, 2.0 * k, -6.02 * k, 0.32 * k, q.dk, { th: 0.1 }); K.hexa([[-0.7, 0, -0.3], [0.7, 0, -0.3], [-0.2, 2.4, 0], [0.2, 2.4, 0], [-0.7, 0, 0.4], [0.7, 0, 0.4], [-0.2, 2.4, 0.2], [0.2, 2.4, 0.2]].map((p) => [(p[0] + s * 1.3) * k, (p[1] + 5.6) * k, (p[2] + 1.2) * k]), q.s, { ch: 0.08 }); } frame(4.9, 3.0, 1.9, -2.18, q.a, 0.26); pane(4.9, 3.0, 1.9, -2.3); for (let i = 0; i < 4; i++) K.chain([[(i - 1.5) * 0.6 * k, 6.2 * k, 0.6 * k], [(i - 1.5) * 0.8 * k, 6.8 * k, -1.2 * k], [(i - 1.5) * 0.9 * k, 5.9 * k, -2.5 * k]], [0.7 * k, 0.5 * k], mane, { n: 3 }); if (w) { const red = q.red; K.box(0, 2.6 * k, -4.2 * k, 3.9 * k, 0.5 * k, 0.5 * k, red, { ch: 0.06 }); for (const s of [-1, 1]) { K.disc(s * 1.95 * k, 2.6 * k, -4.2 * k, 0.5 * k, q.brass, { r: [0, -s * Math.PI / 2, 0], th: 0.2 }); K.box(s * 2.1 * k, 3.6 * k, -2.0 * k, 0.2 * k, 0.4 * k, 4.4 * k, red, { ch: 0, r: [-0.35, 0, 0] }); } } hatY = 6.2; break; }
    case 'duck': { h = 5.8; W = 4.8; hz = 2.5; inside(3, 2.6, 2.4, 3); K.ball(0, 3.4 * k, 0, [2.4 * k, 2.5 * k, 2.5 * k], q.wood, { seg: 10, n: 6, hole: S.hole(5, 3, 1) }); frame(3.8, 3.4, 2.3, -2.3, q.brass, 0.3); pane(3.8, 3.4, 2.3, -2.44); K.box(0, 1.9 * k, -3.5 * k, 2.6 * k, 0.6 * k, 2.8 * k, q.a, { ch: 0.24, t: [0.9, 0.9] }); K.box(0, 1.4 * k, -3.2 * k, 2.3 * k, 0.4 * k, 2.2 * k, fin('#a8702c', { k: KIND.paint, gloss: 0.4 }), { ch: 0.16 }); turn([[1.6, 1.5], [0.9, 1.6]], q.brass); hatY = 5.8; hatR = 1.8; break; }
    case 'cloche': { const sil = MET('#cfd3d8', { gloss: 0.85 }); h = 6.2; W = 6.0; hz = 3; inside(3, 3.4, 3, 3); turn([[6.0, 0.6], [5.6, 1.8], [4.4, 2.8], [2.4, 3.1], [1.2, 3.1]], sil, { hole: S.hole(6, 3, 1), top: true }); turn([[1.3, 3.5], [0.9, 3.6], [0.8, 3.2]], sil, { cap: true }); K.ball(0, 6.7 * k, 0, 0.62 * k, q.brass, { seg: 6, n: 4 }); frame(3.2, 3.9, 2.9, -2.98, q.brass, 0.32); pane(3.2, 3.9, 2.9, -3.12); if (w) K.chain([[-1.8 * k, 1.5 * k, -3.3 * k], [0, 1.9 * k, -3.5 * k], [1.8 * k, 1.5 * k, -3.3 * k]], [0.4 * k, 0.24], HAIR('#2a2226'), { n: 4 }); hatY = 6.1; hatR = 1.4; break; }
    case 'sack': { const sk = CLO('#c2a26c', { pat: [PAT.weave, 0, 0, 0] }), st = HAIR('#d9b454'); h = 6.4; W = 5.6; hz = 2.7; inside(3.2, 3, 3, 3); turn([[6.4, 1.6], [5.8, 2.5], [3.4, 2.8], [1.6, 2.4], [0.8, 1.3]], sk, { hole: S.hole(5, 3, 1), top: true }); turn([[1.1, 1.5], [0.6, 1.5]], HAIR('#8a6a3c')); frame(3.6, 4.0, 2.7, -2.62, CLO('#7a5a34'), 0.3); pane(3.6, 4.0, 2.7, -2.76); if (w) for (let i = 0; i < 7; i++) K.box((i - 3) * 0.55 * k, 1.75 * k + Math.abs(i - 3) * 0.1, -2.56 * k, 0.12 * k, 0.7 * k, 0.1, q.dk, { ch: 0 }); if (w) K.box(0, 1.75 * k, -2.54 * k, 3.6 * k, 0.12 * k, 0.1, q.dk, { ch: 0 }); turn([[6.5, 4.6, 4.4], [6.1, 4.8, 4.6]], st, { cap: true }); turn([[9.0, 1.5], [8.0, 2.3], [6.5, 2.6]], st, { top: true }); turn([[7.2, 2.62], [6.6, 2.7]], CLO('#8a3a34')); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU + 0.2; K.rod([Math.sin(a) * 1.4 * k, 0.9 * k, Math.cos(a) * 1.4 * k], [Math.sin(a) * 2.3 * k, 0.1 * k, Math.cos(a) * 2.3 * k], 0.1 * k, st, { seg: 4 }); } hatY = 8.8; hatR = 1.8; break; }
    case 'sweep': { const soot = PNT('#2a2624', { gloss: 0.12 }); h = 5.6; W = 5.2; hz = 2.5; inside(3, 3, 2.6, 3); turn([[5.4, 1.4], [4.8, 2.3], [3.0, 2.6], [1.4, 2.2], [0.9, 1.3]], q.s, { hole: S.hole(5, 3, 1), top: true }); frame(3.0, 3.8, 2.7, -2.5, q.brass, 0.32); pane(3.0, 3.8, 2.7, -2.64); K.box(-1.7 * k, 1.5 * k, -2.2 * k, 1.3 * k, 0.8 * k, 0.16, soot, { ch: 0 }); const hat = CLO('#221f22'); turn([[5.2, 3.4, 3.2], [4.8, 3.5, 3.3]], hat, { cap: true }); K.push(0, 5.0 * k, 0, 0.06, 0, 0.1); K.lathe([[4.8 * k, 2.2 * k], [3.0 * k, 2.0 * k], [0, 2.2 * k]], hat, { seg: 10, top: true }); K.lathe([[1.1 * k, 2.26 * k], [0.1 * k, 2.3 * k]], CLO('#6a2a28'), { seg: 10 }); K.pop(); hatY = 9.6; hatR = 2.1; break; }
    case 'puppet': { const fl = PNT('#eec9a0', { gloss: 0.6 }), hr = HAIR('#2a2024'); h = 6.4; W = 5.2; inside(3, 3, 3, 3); plate(1, 3.4, 4.8, 5.0, 4.6, fl, { ch: 0.7 }); frame(3.8, 3.6, 2.4, -2.34, q.brass, 0.3); pane(3.8, 3.6, 2.4, -2.48); K.box(0, 1.2 * k, -0.2 * k, 3.6 * k, 0.9 * k, 4.2 * k, fl, { ch: 0.24 }); for (const s of [-1, 1]) { K.chain([[0, 2.2 * k, -2.6 * k], [s * 1.3 * k, 2.1 * k, -2.8 * k], [s * 2.6 * k, 2.8 * k, -2.5 * k]], [0.6 * k, 0.5 * k], hr, { n: 4 }); K.box(s * 2.4 * k, 3.6 * k, 0.4 * k, 0.6 * k, 3.2 * k, 3.4 * k, hr, { ch: 0.2 }); K.disc(s * 1.8 * k, 1.9 * k, -2.36 * k, 0.6 * k, PNT('#e08a80'), { th: 0.08 }); } const c = PNT('#a8322e', { gloss: 0.4 }); turn([[7.6, 2.7, 2.5], [5.8, 2.7, 2.5]], c, { top: true }); turn([[6.3, 2.78, 2.58], [5.7, 2.8, 2.6]], q.brass); K.box(0, 5.7 * k, -3.2 * k, 4.2 * k, 0.2 * k, 1.4 * k, q.dk, { ch: 0.06, r: [0.2, 0, 0] }); K.lathe([[9.8 * k, 0.2 * k], [8.6 * k, 0.6 * k], [7.4 * k, 0.4 * k]].map((r) => [r[0], r[1], r[1], 0, -2.3 * k]), CLO('#f0e6cc'), { seg: 6 }); hatY = 7.5; break; }
    case 'stone': { const gr = PNT('#8a8c90', { gloss: 0.08 }); h = 5.0; W = 6.2; inside(2.8, 4, 2.4, 3); plate(1, 2.9, 6.0, 4.2, 4.8, gr, { ch: 0.6 }); frame(2.9, 4.4, 2.5, -2.42, q.a, 0.4); pane(2.9, 4.4, 2.5, -2.58); turn([[6.8, 1.4], [6.3, 2.6], [5.0, 3.2]], q.a, { top: true }); turn([[5.1, 3.9, 3.8], [4.7, 3.9, 3.8]], q.a, { cap: true }); K.box(0, 6.4 * k, 0, 0.8 * k, 0.9 * k, 5.2 * k, q.a, { ch: 0.2 }); K.disc(0, 5.6 * k, -3.2 * k, 0.8 * k, q.bare, { th: 0.5 }); K.disc(0, 5.6 * k, -3.5 * k, 0.6 * k, q.g, { th: 0.08 }); hatY = 6.6; break; }
    case 'dog': default: { h = 5.8; W = 4.8; hz = 2.5; inside(3, 2.6, 2.4, 3); plate(1, 3.4, 4.6, 4.2, 4.4, q.s, { ch: 0.8 }); K.box(0, 2.4 * k, -3.6 * k, 2.8 * k, 2.0 * k, 3.4 * k, q.s2, { ch: 0.5, t: [0.86, 1] }); K.box(0, 1.2 * k, -3.2 * k, 2.4 * k, 0.6 * k, 2.8 * k, q.d, { ch: 0.2 }); K.ball(0, 3.2 * k, -5.3 * k, 0.6 * k, q.dk, { seg: 6, n: 4 }); frame(4.2, 3.4, 1.8, -2.2, q.brass, 0.26); pane(4.2, 3.4, 1.8, -2.32); for (const s of [-1, 1]) K.chain([[s * 1.9 * k, 5.2 * k, 0.4 * k], [s * 3.0 * k, 5.6 * k, 0.6 * k], [s * 3.4 * k, 3.4 * k, 0.2 * k], [s * 3.1 * k, 1.8 * k, 0]], (t) => [1.7 * k - t * 0.4, 0.4 * k], RUB('#3a3034'), { n: 5, up: [s, 0, 0] }); hatY = 5.6; hatR = 2.0; break; }
  }
  Object.assign(H, { h: h * k, w: W / 2 * k, k, top: h * k, line: (h - 1) * k, ear: h * 0.55 * k, hat: { y: (hatY ?? h) * k, r: (hatR ?? W * 0.46) * k, flat: 1 }, neck: 0.8 * k, r: () => [W / 2 * k, hz * k] });
}
