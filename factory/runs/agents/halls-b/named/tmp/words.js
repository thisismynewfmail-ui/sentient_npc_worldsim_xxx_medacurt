// The dress of the halls (WP-33): the words they are all built from - arches that follow the real vault, pilasters and the reliefs between them, portals,
// lamps, ribs of a dome - and every hall's own room written with them. halls.js calls ROOMS[hall id](B, h): a generator that draws the hall with the
// builder B (halls_core.js) and yields between its steps. The great spaces are halls_great.js's.
//
//   * Frames. A cross piece (an arch) is drawn in the hall's own frame at s = 0: [u across, y up, s along]. A wall's piece is drawn as [k out of the wall,
//     y over the floor, d along it], its middle at d = 0, and laid on any of the four walls (onWall). A dome's piece is drawn at its bearing 0 (+x).
//   * What a body could walk into stays within D (0.27 m) of the wall up to HEAD metres; what reaches out does so above that.
//   * Big forms first (the arches, the keel, the hall's set piece), then the bays' relief, then studs, clamps and cords near the eye.
import * as THREE from 'three';
import { TAU, CLS, HEAD, along, clamp, cross, curve, hang, lerp, mat, rail, ringSec, seeded, hashKey, sketch, smooth } from './halls_core.js';

const X3 = [1, 0, 0], Y3 = [0, 1, 0], Z3 = [0, 0, 1], D = 0.27;
const neg = (v) => [-v[0], -v[1], -v[2]];
const add3 = (p, v, k = 1) => [p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k];
const mid3 = (a, b, t = 0.5) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

// ================================================================================================= sections and lines
// sections, [outward, sideways, how open], in units of their radii
const SEC = {
  rib: [[1, -0.55, 0.4], [0.35, -1, 0.75], [-0.25, -0.8, 0.8], [-0.4, -0.42, 0.45], [-1, -0.2], [-1, 0.2], [-0.4, 0.42, 0.45], [-0.25, 0.8, 0.8], [0.35, 1, 0.75], [1, 0.55, 0.4]],
  beam: [[1, -1, 0.6], [0.66, -1, 0.7], [0.5, -0.3, 0.4], [-0.45, -0.3, 0.4], [-0.62, -1], [-1, -1], [-1, 1], [-0.62, 1], [-0.45, 0.3, 0.4], [0.5, 0.3, 0.4], [0.66, 1, 0.7], [1, 1, 0.6]],
  band: [[1, -0.96, 0.5], [0.1, -1, 0.8], [-0.7, -0.8], [-1, -0.35], [-1, 0.35], [-0.7, 0.8], [0.1, 1, 0.8], [1, 0.96, 0.5]],
  slab: [[1, -1, 0.55], [-0.8, -1, 0.9], [-1, -0.76], [-1, 0.76], [-0.8, 1, 0.9], [1, 1, 0.55]],
  keel: [[1, -1, 0.5], [0.2, -1, 0.8], [-0.5, -0.5, 0.9], [-1, -0.14], [-1, 0.14], [-0.5, 0.5, 0.9], [0.2, 1, 0.8], [1, 1, 0.5]],
  rod4: [[1, 0], [0, 1], [-1, 0], [0, -1]], rod3: [[1, 0], [-0.5, 0.87], [-0.5, -0.87]],
};
// the same line with n + 1 points at even steps
function even(P, n) {
  const s = [0]; for (let i = 1; i < P.length; i++) s.push(s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]));
  const L = s[s.length - 1], o = []; let k = 0;
  for (let i = 0; i <= n; i++) { const d = L * i / n; while (k < P.length - 2 && s[k + 1] < d) k++; o.push(mid3(P[k], P[k + 1], clamp((d - s[k]) / Math.max(1e-6, s[k + 1] - s[k])))); }
  return o;
}
// the line of an arch from wall to wall, springing y metres over the floor, its crown `top` under the ceiling. e: 2 an ellipse, more squarer; c: pointed (0 round,
// 1 a Gothic arch). It is drawn in until it clears the vault's steps. u0, u1: other springing faces than the hall's walls
function archLine(h, o = {}) {
  const { y = 3.3, top = 0.5, side = 0.2, e = 2.6, c = 0, n = 28, clear = 0.3, u0 = h.u0, u1 = h.u1 } = o, um = (u0 + u1) / 2, a = (u1 - u0) / 2 - side, ys = h.feet + y, b = h.ceil(um) - top - ys;
  const k0 = c / (1 + c), g = (x) => { const q = (Math.abs(x) + c) / (1 + c); return Math.sqrt(Math.max(0, 1 - q * q)) / Math.sqrt(1 - k0 * k0); };
  for (let E = e; ; E -= 0.12) {
    const P = []; let ok = true;
    for (let i = 0; i <= 120; i++) {
      const t = i / 120 * Math.PI, cs = Math.cos(t), u = c ? um - a * cs : um - a * Math.sign(cs) * Math.abs(cs) ** (2 / E), yy = ys + b * (c ? g(cs) : Math.sin(t) ** (2 / E));
      if (h.ceil(u) - yy < clear) ok = false;
      P.push([u, yy, 0]);
    }
    if (ok || c || E < 1.5) return even(P, n);
  }
}
// a line's height over a place across (an arch's underside, for what hangs from it)
const heightAt = (L, u) => { let b = L[0], d = 1e9; for (const p of L) { const q = Math.abs(p[0] - u); if (q < d || (q === d && p[1] > b[1])) { d = q; b = p; } } return b[1]; };
// a rail moved out of its line: n outward, b sideways
const beside = (F, n, b = 0) => F.P.map((p, i) => add3(add3(p, F.N[i], n), F.B[i], b));
const part = (P, a, b) => P.slice(Math.round(a * (P.length - 1)), Math.round(b * (P.length - 1)) + 1);
// a tapering blade along points: a flat diamond, half widths w across `side`, k of that thick
const blade = (B, name, pts, side, w, k = 0.4, o = {}) => B.loft(name, rail(pts, side), [[k, 0], [0, 1], [-k, 0], [0, -1]], (t, i) => w[i], o);
// a straight bar with sharp edges from p to q: half thicknesses rn (square to `side`) and rb (along it)
const bar = (B, name, p, q, side, rn, rb, o = {}) => B.loft(name, rail([p, q], side), [[1, -1, 0.8], [1, 1, 0.8], [-1, 1], [-1, -1]], [rn, rb], Object.assign({ hard: () => true }, o));
// half a ring standing out of a wall: rows of [y, radius] round (d, y), its flat side on the wall
const halfRound = (B, name, d, rows, n, o = {}) => B.skin(name, rows.length, n + 1, (i, j) => { const a = -Math.PI / 2 + j / n * Math.PI, r = rows[i][1]; return [Math.max(0.003, Math.cos(a) * r), rows[i][0], d + Math.sin(a) * r, rows[i][2] === undefined ? 1 : rows[i][2]]; }, Object.assign({ flip: true }, o));
// a relief: a skin of heights Yk over places X [d, depth 0..1, openness], Kk of the depth at each height
const relief = (B, name, Yk, X, Kk, o = {}) => B.skin(name, Yk.length, X.length, (i, j) => [Math.max(0.004, X[j][1] * D * Kk[i]), Yk[i], X[j][0] * (o.wide ? o.wide[i] : 1), X[j][2] === undefined ? 1 : X[j][2]], Object.assign({ flip: true }, o));
// a bevelled panel on a wall: its border at depth k0, its face at k1
const panel = (B, name, y0, y1, d0, d1, k0, k1, bv = 0.05, o = {}) => B.skin(name, 4, 4, (i, j) => { const a = i === 0 || i === 3 || j === 0 || j === 3; return [a ? k0 : k1, [y0, y0 + bv, y1 - bv, y1][i], [d0, d0 + bv, d1 - bv, d1][j], a ? 0.45 : 1]; }, Object.assign({ flip: true }, o));

// ================================================================================================= small parts, made once a hall
const KIT = {
  // a vertebra: a spool of a body, two broad fins swept up over the next one's root, a crest on its back. x across, y along the spine, z its back
  vert: ['bone', (q) => vertebraGeo(0.19, 0.52, 0.27, 0.2, q < 0.7 ? 5 : 7)],
  small: ['bone', () => vertebraGeo(0.105, 0.3, 0.14, 0, 5)],
  // a band round a pipe of radius 1, y along it; a claw ring: the same with knuckles
  band: ['metal', (q) => sketch((b, n) => b.loft(n, rail([[0, -0.5, 0], [0, -0.3, 0], [0, 0.3, 0], [0, 0.5, 0]], X3), ringSec(q < 0.7 ? 5 : 8), (t, i) => [1, 1.17, 1.17, 1][i]))],
  claw: ['metal', (q) => sketch((b, n) => {
    b.loft(n, rail([[0, -0.55, 0], [0, -0.33, 0], [0, 0.33, 0], [0, 0.55, 0]], X3), ringSec(q < 0.7 ? 6 : 9), (t, i) => [1, 1.16, 1.16, 1][i]);
    if (q > 0.7) for (let k = 0; k < 5; k++) { const a = k / 5 * TAU, c = Math.cos(a), s = Math.sin(a); blade(b, n, [[c * 1.05, -0.68, s * 1.05], [c * 1.42, 0, s * 1.42], [c * 1.05, 0.68, s * 1.05]], [-s, 0, c], [0.12, 0.22, 0.12], 0.8); }
  })],
  // a bolt's head, a joint's flattened ball: both z out
  stud: ['metal', () => domeGeo(5, [[0.8, 0], [0.72, 0.5], [0, 0.62]])],
  knuckle: ['bone', (q) => domeGeo(q < 0.7 ? 6 : 9, [[0.86, -0.4], [1, -0.12], [0.92, 0.2], [0.55, 0.52], [0, 0.63]])],
};
const domeGeo = (k, R) => sketch((b, n) => b.skin(n, R.length, k, (i, j) => { const a = j / k * TAU; return [Math.cos(a) * R[i][0], Math.sin(a) * R[i][0], R[i][1]]; }, { closed: true }));
function vertebraGeo(r, h, lat, dor, sides) {
  return sketch((b, n) => {
    const H = h / 2;
    b.loft(n, rail([-1, -0.45, 0.45, 1].map((k) => [0, k * H, 0]), X3), ringSec(sides, 1.14), (t, i) => r * [1, 0.68, 0.68, 1][i]);
    const fin = (R, put) => b.skin(n, R.length, 4, (i, j) => { const [x, y, hh, z, th] = R[i]; return put(x, y + [hh, 0, -hh, 0][j], z + [0, th, 0, -th][j]); }, { closed: true });
    if (lat > 0) for (const s of [-1, 1]) { const R = [[r * 0.45, -H * 0.15, H * 0.62, r * 0.12, r * 0.3], [r + lat * 0.5, H * 0.1, H * 0.6, r * 0.34, r * 0.2], [r + lat, H * 0.85, H * 0.3, r * 0.2, r * 0.05]]; if (s > 0) R.reverse(); fin(R, (x, y, z) => [s * x, y, z]); }
    if (dor > 0) fin([[r * 0.5, -H * 0.2, H * 0.6, 0, r * 0.26], [r + dor * 0.55, H * 0.12, H * 0.55, 0, r * 0.17], [r + dor, H * 0.8, H * 0.24, 0, r * 0.05]], (x, y, z) => [z, y, x]);
  });
}
function kits(B, ...keys) { for (const k of keys) B.kit(k, KIT[k][0], () => KIT[k][1](B.q)); }
// vertebrae along a rail. o: pitch, scale (a number or (t) => ), skip (t) =>
function spine(B, key, F, o = {}) {
  const n = Math.max(1, Math.round(F.len / o.pitch)), d = F.len / n;
  for (let i = 0; i < n; i++) {
    const t = (i + 0.5) / n; if (o.skip && o.skip(t, i)) continue;
    const [p, T, N, S] = along(F, (i + 0.5) * d), s = (typeof o.scale === 'function' ? o.scale(t) : o.scale || 1) * (1 + (B.rnd() - 0.5) * 0.07);
    B.put(key, mat(p, [S, T, N], [s, s * d / o.pitch, s]), { n: neg(N), ao: o.ao, gi: o.gi });
  }
}
// bands on a pipe's line at shares ts of its length (r: the pipe's radius, w: a band's width)
function bands(B, P, ts, r, w = r, key = 'band', side = null) { const F = rail(P, side); for (const t of ts) { const [p, T, N, S] = along(F, F.len * t); B.put(key, mat(p, [S, T, N], [r * 1.1, w, r * 1.1]), {}); } }
// a bolt or a knuckle at p, looking along n
function boss(B, key, p, n, r, o = {}) { const a = Math.abs(n[1]) > 0.9 ? X3 : Y3, x = cross(a, n), l = Math.hypot(x[0], x[1], x[2]) || 1, X = [x[0] / l, x[1] / l, x[2] / l]; B.put(key, mat(p, [X, cross(n, X), n], r), Object.assign({ n }, o)); }

// ================================================================================================= where the pieces go
const byS = (s) => mat([0, 0, s]);                   // a cross piece carried along the hall
// the place of a wall's piece: on the wall `side` at a along it, y over the hall's floor
function onWall(h, side, a, y = 0) {
  const f = h.feet + y;
  return side === 'u0' ? mat([h.u0, f, a], [X3, Y3, Z3]) : side === 'u1' ? mat([h.u1, f, a], [neg(X3), Y3, neg(Z3)]) : side === 's0' ? mat([a, f, h.s0], [Z3, Y3, neg(X3)]) : mat([a, f, h.s1], [neg(Z3), Y3, X3]);
}
const HOLD = [[-0.4, 0.8, 0], [-0.4, 1.7, 0], [-0.4, 2.6, 0]];
// the walls' dress: a pilaster on every strip (o.pil), the bays between them turn about (o.bays), on all four walls or o.sides. o.every: 2 where the strips stand
// so close that a bay takes two of them; o.levels: [[side, metres up]] more floors to dress the walls of
function* walls(B, h, o) {
  const ev = o.every || 1, H = o.H || 2.95, pitch = (h.pitch || 3) * ev, K = { h, low: B.low, H, top: H + (o.over === undefined ? 0.55 : o.over), w: pitch / 2 - (o.pw === undefined ? 0.5 : o.pw), pitch };
  const n = o.bays ? o.bays.length : 0, P = [], S = Array.from({ length: n }, () => []), key = o.key || '';
  for (const [side, y] of [...(o.sides || ['u0', 'u1', 's0', 's1']).map((q) => [q, 0]), ...(o.levels || [])]) {
    const st = h.walls[side].strips.filter((a, i) => i % ev === 0);
    st.forEach((a, i) => {
      P.push(onWall(h, side, a, y));
      if (n && i + 1 < st.length && Math.abs(st[i + 1] - a - pitch) < 0.6) S[(i + (side[1] === '1' ? o.turn || 0 : 0)) % n].push(onWall(h, side, (a + st[i + 1]) / 2, y));
    });
  }
  if (o.pil) yield* B.module(key + 'pil', P, function* () { yield* o.pil(B, K); }, { hold: HOLD });
  for (let j = 0; j < n; j++) if (S[j].length) yield* B.module(key + 'bay' + j, S[j], function* () { yield* o.bays[j](B, K); }, { hold: HOLD });
}
// arches on every strip (or those o.pick keeps): fn* draws one at s = 0. A place is kept as long as the walls and the crown are still there
function* arches(B, h, key, L, fn, o = {}) {
  const at = h.bays.filter((b, i) => !o.pick || o.pick(b, i)), m = L[L.length >> 1], a = L[0], z = L[L.length - 1];
  const hold = o.hold || [[a[0] - 0.7, a[1], 0], [a[0] - 0.7, a[1] + 0.8, 0], [z[0] + 0.7, z[1], 0], [z[0] + 0.7, z[1] + 0.8, 0], [m[0], h.ceil(m[0]) + 0.4, 0]];
  return yield* B.module(key, at.map((b) => byS(b.s)), fn, { hold });
}
// the bays between two arches: fn* draws one from s = 0 to s = pitch
const spans = (h, pick) => h.bays.slice(0, -1).filter((b, i) => h.bays[i + 1].s - b.s < h.pitch * 1.4 && (!pick || pick(b, i)));
function* between(B, h, key, fn, o = {}) { return yield* B.module(key, spans(h, o.pick).map((b) => byS(b.s)), fn, { hold: o.hold || [[h.um, h.topMid + 0.4, h.pitch / 2]] }); }
// the hall's ceiling lamps in its own frame: [u, the ceiling's underside, s] (a dome: [x, y, z] from its middle)
function lampsOf(B, h) {
  const b = h.box, o = [], c = h.cells;
  for (let x = b[0]; x <= b[3]; x++) for (let z = b[2]; z <= b[5]; z++) { const y = c.top(x, z, b[4], h.feet + 2); if (y === y && c.at(x, y, z) === CLS.LAMP) o.push(B.own([x + 0.5, y, z + 0.5])); }
  return o;
}
// is a lamp over an arch (its strip within 0.7 m)
const onArch = (h, s) => h.bays.some((b) => Math.abs(b.s - s) < 0.7);

// ================================================================================================= pilasters (on the strips) - generators of (B, K)
// a fluted pilaster on a moulded foot, its capital flat
const pilFlute = (name = 'bone') => function* (B, K) {
  const H = K.H, Yk = [0.02, 0.32, 0.46, 0.62, H * 0.5, H - 0.25, H - 0.05, H + 0.2, K.top], Kk = [1, 1, 0.74, 0.62, 0.55, 0.62, 0.95, 1, 0.7];
  relief(B, name, Yk, [[-0.47, 0], [-0.45, 0.5], [-0.33, 0.78], [-0.24, 0.36, 0.35], [-0.13, 0.98], [0, 0.7, 0.7], [0.13, 0.98], [0.24, 0.36, 0.35], [0.33, 0.78], [0.45, 0.5], [0.47, 0]], Kk);
};
// an iron one: a rolled section with bolts up its flanges
const pilIron = (o = {}) => function* (B, K) {
  const Yk = [0.01, 0.4, 0.44, K.H - 0.1, K.H - 0.02, K.top], Kk = [1, 1, 0.72, 0.72, 1, 1];
  relief(B, o.mat || 'metal', Yk, [[-0.46, 0], [-0.46, 0.55], [-0.3, 0.55, 0.6], [-0.3, 1], [-0.13, 1], [-0.13, 0.5, 0.5], [0.13, 0.5, 0.5], [0.13, 1], [0.3, 1], [0.3, 0.55, 0.6], [0.46, 0.55], [0.46, 0]], Kk, { hard: () => !K.low });
  if (!K.low) for (let y = 0.7; y < K.H - 0.2; y += 0.55) for (const d of [-0.38, 0.38]) boss(B, 'stud', [0.11, y, d], X3, 0.045);
  yield;
};
// a bundle of shafts tied in three places
const pilCluster = (name = 'chitin', tie = 'bone') => function* (B, K) {
  for (const [d, r] of [[-0.3, 0.12], [0, 0.17], [0.3, 0.12]]) halfRound(B, name, d, [[0.02, r * 1.3], [0.3, r * 1.3], [0.42, r], [K.H * 0.5, r * 0.86], [K.H - 0.1, r], [K.top, r * 1.25]], B.n(6, 4), { gi: 0.25 });
  yield;
  for (const y of [0.46, K.H * 0.5, K.H - 0.16]) B.loft(tie, rail([[0.01, y, -0.47], [0.16, y, -0.36], [0.235, y, 0], [0.16, y, 0.36], [0.01, y, 0.47]], Y3), SEC.rod4, [0.03, 0.07], {});
};
// a smooth one, swelling where it carries: cartilage
const pilCart = (w = 0.5) => function* (B, K) {
  const Yk = [0, 0.35, 0.9, K.H * 0.55, K.H - 0.3, K.top], n = B.n(8, 5), X = [];
  for (let j = 0; j <= n; j++) { const a = j / n * Math.PI; X.push([-Math.cos(a) * w, Math.sin(a) ** 0.7]); }
  relief(B, 'cart', Yk, X, [1, 0.8, 0.62, 0.55, 0.7, 1], { wide: [1.1, 0.95, 0.84, 0.8, 0.9, 1.15] });
};
// the skirting under a bay: a fat duct and a thin one
const skirt = (B, K, a = 'chitin', b = 'metal') => { for (const [y, r, name] of [[0.16, 0.15, a], [0.44, 0.07, b]]) if (name) B.loft(name, rail([[r * 0.88, y, -K.w - 0.09], [r * 0.88, y, K.w + 0.09]], X3), ringSec(B.n(8, 5)), r, {}); };

// ================================================================================================= bays (between the pilasters) - generators of (B, K)
// a fan of ribs on a flat spine, dark flesh behind them
const bayRibs = (o = {}) => function* (B, K) {
  skirt(B, K);
  B.loft('bone', rail([0.62, 1.2, 1.9, 2.6, K.H + 0.1, K.top - 0.05].map((y) => [0.1, y, 0]), Z3), [[-1, 0], [-0.5, 0.75, 0.9], [0.6, 1, 0.5], [0.6, -1, 0.5], [-0.5, -0.75, 0.9]], (t, i) => 0.14 + 0.02 * (i % 2), {});
  yield;
  const n = K.low ? 4 : 8, w = K.w;
  for (let i = 0; i < n; i++) {
    const y = lerp(0.95, K.top - 0.1, i / (n - 1)), r = 0.062 - 0.012 * (i % 2);
    for (const e of [-1, 1]) B.loft('bone', rail([[0.12, y + 0.06, e * 0.08], [0.215, y + 0.05, e * w * 0.4], [0.17, y - 0.1, e * w * 0.78], [0.05, y - 0.27, e * w]], Y3), [[0, -1, 0.6], [-1, 0], [0, 1], [1, 0, 0.5]], (t) => [r * (0.75 - 0.3 * t), r * (1.25 - 0.55 * t)], {});
    if (i % 2) yield;
  }
  for (const e of [-1, 1]) halfRound(B, o.back || 'flesh', e * w * 0.55, [[0.56, w * 0.36], [K.top * 0.5, w * 0.4], [K.top - 0.1, w * 0.36]], B.n(6, 4), { ao: 0.75, gi: 0.2 });
};
// a rank of pipes in three clamps
const bayPipes = (o = {}) => function* (B, K) {
  skirt(B, K);
  const w = K.w, R = o.r || [0.075, 0.11, 0.05, 0.12, 0.05, 0.11, 0.075], tot = R.reduce((a, b) => a + 2 * b + 0.02, 0), k = (2 * w + 0.02) / tot; let x = -w;
  for (let i = 0; i < R.length; i++) {
    const r = R[i] * k, d = x + r; x += 2 * r + 0.02 * k;
    if (K.low && i % 2 === 0) continue;
    B.loft((o.mats || ['sinew', 'chitin'])[i % 2], rail([[Math.min(0.13, r), 0.52, d], [Math.min(0.14, r * 1.05), K.H * 0.5, d], [Math.min(0.13, r), K.top - 0.12 * Math.abs(i - 3), d]], Z3), ringSec(B.n(i % 2 ? 8 : 6, 4)), Math.min(r, 0.135), { gi: 0.35, cap: 2 });
    if (i === 3) yield;
  }
  for (const y of [0.9, K.H * 0.55, K.H - 0.1]) B.loft('bone', rail([[0.02, y - 0.05, -w - 0.02], [0.24, y, -w * 0.6], [0.265, y + 0.02, 0], [0.24, y, w * 0.6], [0.02, y - 0.05, w + 0.02]], Y3), SEC.rod4, [0.028, 0.075], {});
};
// a cabinet: a carcass of bone, drawers of dark lacquer, a knob on each, a moulded head
const bayDrawers = (cols = 3, rows = [0.42, 0.36, 0.3, 0.3, 0.24, 0.24, 0.2], o = {}) => function* (B, K) {
  const w = K.w + 0.02, y0 = 0.36, all = rows.reduce((a, b) => a + b, 0), k = (K.H - 0.12 - y0) / all, m = K.low ? Math.max(1, cols - 1) : cols;
  relief(B, 'bone', [0, 0.26, 0.3, 0.36], [[-w, 0], [-w, 1], [w, 1], [w, 0]], [1, 1, 0.86, 0.8]);
  relief(B, 'bone', [K.H - 0.1, K.H, K.H + 0.1, K.H + 0.24, K.top], [[-w, 0], [-w, 1], [0, 1], [w, 1], [w, 0]], [0.75, 0.8, 1, 1, 0.55]);
  for (let c = 0; c <= m; c++) { const d = lerp(-w + 0.04, w - 0.04, c / m); bar(B, 'bone', [0.1, y0, d], [0.1, K.H - 0.08, d], Z3, 0.11, 0.035); }
  yield;
  let y = y0;
  for (let r = 0; r < rows.length; r++) {
    const hh = rows[r] * k; if (r) bar(B, 'bone', [0.09, y, -w + 0.04], [0.09, y, w - 0.04], Y3, 0.09, 0.018);
    for (let c = 0; c < m; c++) {
      const d0 = lerp(-w + 0.04, w - 0.04, c / m) + 0.045, d1 = lerp(-w + 0.04, w - 0.04, (c + 1) / m) - 0.045, out = ((r * 5 + c * 3) % 7) === 0 && !o.flat ? 0.06 : 0;
      panel(B, o.face || 'chitin', y + 0.03, y + hh - 0.03, d0, d1, 0.08, 0.135 + out, 0.04, { gi: 0.15 });
      if (!K.low) boss(B, 'stud', [0.135 + out, y + hh / 2, (d0 + d1) / 2], X3, 0.035);
    }
    y += hh; if (r % 2) yield;
  }
};
// lapped planks of a hull, fast to the frames with trenails
const bayStrakes = (n = 7, o = {}) => function* (B, K) {
  const w = K.w + 0.1, H = K.top, h = H / n, Yk = [], Kk = [];
  for (let i = 0; i < n; i++) { Yk.push(i * h, (i + 1) * h - 0.015); Kk.push(0.9 - 0.16 * (i % 2), 0.45); }
  relief(B, o.mat || 'bone', Yk, [[-w, 0.2], [-w * 0.4, 0.92], [w * 0.4, 0.92], [w, 0.2]], Kk, { gi: 0.1 });
  yield;
  if (!K.low) for (let i = 0; i < n; i++) for (const d of [-w * 0.8, w * 0.8]) boss(B, 'stud', [0.12, (i + 0.35) * h, d], X3, 0.03);
};
// a louvred grille in a frame
const bayVents = (n = 9, o = {}) => function* (B, K) {
  const w = K.w - 0.04, y0 = 0.62, y1 = K.H + 0.1; skirt(B, K);
  for (const d of [-w, w]) bar(B, 'bone', [0.12, y0 - 0.1, d], [0.12, y1 + 0.1, d], Z3, 0.12, 0.05);
  for (const y of [y0 - 0.06, (y0 + y1) / 2, y1 + 0.06]) bar(B, 'bone', [0.13, y, -w - 0.05], [0.13, y, w + 0.05], Y3, 0.13, 0.05);
  yield;
  const m = K.low ? Math.ceil(n / 2) : n;
  for (let i = 0; i < m; i++) { const y = lerp(y0 + 0.12, y1 - 0.12, (i + 0.5) / m); if (Math.abs(y - (y0 + y1) / 2) < 0.07) continue; B.loft(o.mat || 'metal', rail([[0.12, y, -w], [0.12, y, w]], [0.7, -0.714, 0]), [[1, -1], [1, 1], [-1, 1], [-1, -1]], [0.014, 0.1], { hard: () => true, gi: 0.5 }); }
};
// a stack of insulators standing half out of the wall, flat bars crossing it on brackets
const bayStacks = (n = 2, o = {}) => function* (B, K) {
  const w = K.w, step = K.low ? 0.42 : 0.21; skirt(B, K, 'metal', 'metal');
  for (let c = 0; c < n; c++) {
    const d = n === 1 ? 0 : lerp(-w * 0.55, w * 0.55, c / (n - 1)), R = [[0.55, 0.2]], r1 = Math.min(0.265, w * 0.42);
    for (let y = 0.68; y < K.H - 0.2; y += step) R.push([y, r1, 0.75], [y + 0.035, r1], [y + step * 0.42, 0.12, 0.45], [y + step - 0.02, 0.12, 0.45]);
    R.push([K.H - 0.12, 0.22], [K.top, 0.16]);
    halfRound(B, 'cart', d, R, B.n(8, 5), { gi: 0.3 }); yield;
  }
  for (const y of [K.H * 0.34, K.H * 0.66]) { bar(B, 'metal', [0.245, y, -w - 0.3], [0.245, y, w + 0.3], Y3, 0.02, 0.06, { gi: 0.6 }); }
};
// a harp let into the wall: a bent frame, a fan of strings, bobbins on its foot
const bayHarp = (o = {}) => function* (B, K) {
  const w = K.w, n = K.low ? 7 : 15; skirt(B, K);
  const top = [], N = 9; for (let i = 0; i < N; i++) { const t = i / (N - 1); top.push([0.12, lerp(K.top - 0.1, 1.9, t) + 0.28 * Math.sin(t * Math.PI), lerp(-w, w, t)]); }
  B.loft('bone', rail(top, X3), SEC.rod4, [0.07, 0.11], {});
  bar(B, 'bone', [0.12, 0.6, -w], [0.12, K.top - 0.1, -w], X3, 0.06, 0.12); bar(B, 'bone', [0.12, 0.6, w], [0.12, 1.92, w], X3, 0.05, 0.1); bar(B, 'bone', [0.13, 0.62, -w], [0.13, 0.62, w], X3, 0.07, 0.13);
  yield;
  for (let i = 0; i < n; i++) { const t = (i + 0.7) / (n + 0.4), q = top[Math.round(t * (N - 1))], d = lerp(-w, w, t), y = lerp(q[1], q[1], 0); B.loft('sinew', rail([[0.15, 0.66, lerp(-w * 0.92, w * 0.4, t)], [0.15, y, d]], X3), SEC.rod3, 0.011, { gi: 0.6 }); }
  yield;
  if (!K.low) for (let i = 0; i < 5; i++) { const d = lerp(-w * 0.8, w * 0.8, i / 4); B.loft(i % 2 ? 'flesh' : 'resin', rail([0.7, 0.74, 0.9, 1.06, 1.1].map((y) => [0.13, y, d]), Z3), ringSec(6), (t, j) => [0.05, 0.1, 0.075, 0.1, 0.05][j], { gi: 0.4 }); }
};
// a rack: rails with hooks, straps and harness hung on them
const bayPegs = (o = {}) => function* (B, K) {
  const w = K.w; skirt(B, K, 'chitin', null);
  for (const y of [1.0, 1.75, 2.5]) bar(B, 'bone', [0.06, y, -w - 0.05], [0.06, y, w + 0.05], Y3, 0.05, 0.075);
  yield;
  const m = K.low ? 3 : 5;
  for (const [j, y] of [[0, 2.5], [1, 1.75]]) for (let i = 0; i < m; i++) {
    const d = lerp(-w * 0.85, w * 0.85, (i + (j ? 0.5 : 0.25)) / m);
    B.loft('metal', rail([[0.08, y, d], [0.2, y - 0.02, d], [0.25, y + 0.05, d], [0.24, y + 0.14, d]], Z3), SEC.rod4, (t) => 0.026 * (1 - 0.5 * t), {});
    if ((i * 7 + j * 3) % 4 === 0) continue;
    const L = 0.35 + 0.33 * ((i * 5 + j * 2) % 3) / 2, r = 0.09; B.loft('sinew', rail([[0.2, y, d - 0.02], [0.17, y - L * 0.6, d - r], [0.17, y - L, d], [0.17, y - L * 0.6, d + r], [0.2, y, d + 0.02]], X3), SEC.rod4, [0.03, 0.012], {});
  }
  yield;
};
// long bones racked on shelves, their heads outward
const bayBones = (o = {}) => function* (B, K) {
  const w = K.w + 0.02, H = o.H || K.H, S = o.shelves || 4;
  for (const d of [-w, w]) bar(B, 'chitin', [0.11, 0.02, d], [0.11, H, d], Z3, 0.115, 0.04);
  for (let i = 0; i <= S; i++) bar(B, 'chitin', [0.11, lerp(0.1, H, i / S), -w], [0.11, lerp(0.1, H, i / S), w], Y3, 0.12, 0.03, { gi: 0.3 });
  yield;
  for (let i = 0; i < S; i++) {
    const y0 = lerp(0.1, H, i / S) + 0.05, hh = H / S - 0.1, m = K.low ? 2 : 3;
    for (let j = 0; j < m; j++) { const r = 0.052, y = y0 + r + (hh - 2 * r) * j / m, e = (i + j) % 2 ? 0.06 : 0; B.loft('bone', rail([-0.94, -0.86, -0.7, 0, 0.7, 0.86, 0.94].map((t) => [0.11 + (j % 2) * 0.05, y + 0.012 * Math.sin(t * 2 + i), t * (w - 0.08) + e * 0.4]), X3), ringSec(5), (t, k) => r * [0.7, 1.35, 0.75, 0.62, 0.75, 1.35, 0.7][k], {}); }
    if (i % 2) yield;
  }
};
// nested frames of cartilage round a shallow niche
const bayNiche = (o = {}) => function* (B, K) {
  const w = K.w, f = (r, k0, th, name) => { const P = []; for (let i = 0; i <= 12; i++) { const a = i / 12 * Math.PI; P.push([k0, (K.H - 0.95) + (0.75 + 0.35 * r) * Math.sin(a), -Math.cos(a) * w * r]); } P.unshift([k0, 0.05, -w * r]); P.push([k0, 0.05, w * r]); B.loft(name, rail(P, X3), ringSec(B.n(7, 4), 1.1), th, {}); };
  f(0.94, 0.08, 0.085, 'cart'); f(0.72, 0.075, 0.07, 'cart'); if (!K.low) f(0.52, 0.06, 0.055, 'cart');
  yield;
  relief(B, 'flesh', [0.05, 0.8, 1.6, K.H - 0.6, K.H - 0.1], [[-w * 0.5, 0.05], [-w * 0.3, 0.3], [0, 0.42], [w * 0.3, 0.3], [w * 0.5, 0.05]], [0.7, 1, 1, 0.9, 0.2], { ao: 0.8 });
};
// roots creeping up the wall, embers in the cracks behind them
const bayRoots = (o = {}) => function* (B, K) {
  const w = K.w + 0.25, R = seeded(41), n = K.low ? 3 : 6;
  for (let i = 0; i < n; i++) {
    const d0 = lerp(-w, w, (i + R() * 0.6) / n), P = []; let d = d0; const k = 6;
    for (let j = 0; j <= k; j++) { P.push([0.1 + 0.05 * R(), K.top * j / k, d]); d += (R() - 0.5) * 0.5; }
    const r0 = 0.085 + 0.05 * R(), c = curve(P, B.n(12, 7)); B.rope(i % 3 === 2 ? 'sinew' : 'chitin', c, (t) => r0 * (1.15 - 0.45 * t), { radial: B.n(6, 4), side: X3, gi: 0.5 });
    if (!K.low && i % 2 === 0) { const q = c[5], P2 = [q, [0.12, q[1] + 0.5, q[2] + 0.35 * (R() > 0.5 ? 1 : -1)], [0.08, q[1] + 1.1, q[2] + 0.5 * (R() - 0.5)]]; B.rope('sinew', curve(P2, 5), (t) => 0.05 * (1 - 0.5 * t), { radial: 4, side: X3 }); }
    yield;
  }
  for (let i = 0; i < 3; i++) { const P = []; let d = lerp(-w * 0.7, w * 0.7, i / 2); for (let j = 0; j <= 5; j++) { P.push([0.03, 0.4 + j * 0.5, d]); d += (R() - 0.5) * 0.4; } B.loft('glow', rail(P, X3), SEC.rod3, (t) => 0.022 * Math.sin(Math.PI * clamp(t, 0.03, 0.97)), { gi: 0.55, col: o.col || [1, 0.36, 0.06] }); }
};
// raw rock breaking through: big facets, a seam of crystal
const bayRock = (seed = 7) => function* (B, K) {
  const R = seeded(seed), w = K.w + 0.5, ni = K.low ? 4 : 7, nj = K.low ? 4 : 6, G = [];
  for (let i = 0; i < ni; i++) { G.push([]); for (let j = 0; j < nj; j++) { const e = j === 0 || j === nj - 1; G[i].push([e ? 0.02 : D * (0.25 + 0.75 * R()), K.top * i / (ni - 1) + (i && i < ni - 1 ? (R() - 0.5) * 0.35 : 0), lerp(-w, w, j / (nj - 1)) + (e ? 0 : (R() - 0.5) * 0.35)]); } }
  // (each facet its own flat face)
  for (let i = 0; i + 1 < ni; i++) for (let j = 0; j + 1 < nj; j++) { B.skin('chitin', 2, 2, (a, b) => G[i + a][j + b], { flip: true, gi: 0.1 }); if ((i * nj + j) % 8 === 7) yield; }
};
// a toothed rack up the wall, a torque shaft in its bearings beside it
const bayGears = (o = {}) => function* (B, K) {
  const w = K.w, n = K.low ? 6 : 11, d0 = -w * 0.45; skirt(B, K, 'metal', null);
  bar(B, 'metal', [0.05, 0.4, d0], [0.05, K.top, d0], Z3, 0.05, 0.3);
  for (let i = 0; i < n; i++) { const y = lerp(0.6, K.top - 0.2, i / (n - 1)); B.loft('metal', rail([[0.17, y, d0 - 0.26], [0.17, y, d0 + 0.26]], Y3), [[-1, -0.55], [-1, 0.55], [1, 1], [1, -1]], [0.1, 0.085], { hard: () => true, cap: 3 }); if (i % 4 === 3) yield; }
  const d1 = w * 0.55, r = 0.1; B.loft('metal', rail([0.42, 0.9, 1.6, 2.3, K.top].map((y) => [0.135, y, d1]), Z3), ringSec(B.n(8, 5)), r, { gi: 0.3 });
  for (const y of [0.75, K.H * 0.55, K.H - 0.1]) { B.loft('bone', rail([[0.135, y - 0.12, d1], [0.135, y - 0.08, d1], [0.135, y + 0.08, d1], [0.135, y + 0.12, d1]], Z3), ringSec(B.n(8, 5)), (t, i) => [0.1, 0.132, 0.132, 0.1][i], {}); bar(B, 'bone', [0.05, y, d1 - 0.3], [0.05, y, d1 + 0.3], Y3, 0.05, 0.09); if (!K.low) for (const e of [-0.24, 0.24]) boss(B, 'stud', [0.1, y, d1 + e], X3, 0.045); }
};
// panes of dark glass in a black frame, a thread of light behind their edges
const bayGlass = (o = {}) => function* (B, K) {
  const w = K.w, R = 3, C = 2; skirt(B, K, 'metal', null);
  for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) { const y0 = lerp(0.42, K.H + 0.1, r / R), y1 = lerp(0.42, K.H + 0.1, (r + 1) / R), d0 = lerp(-w, w, c / C), d1 = lerp(-w, w, (c + 1) / C), t = 0.05 * (((r + c) % 2) * 2 - 1); B.skin('chitin', 2, 2, (i, j) => [0.1 + t * (j ? 1 : -1) * 0.6, i ? y1 - 0.05 : y0 + 0.05, j ? d1 - 0.05 : d0 + 0.05], { flip: true, gi: 0.1 }); }
  yield;
  for (let c = 0; c <= C; c++) bar(B, 'metal', [0.1, 0.36, lerp(-w, w, c / C)], [0.1, K.H + 0.16, lerp(-w, w, c / C)], Z3, 0.1, 0.035);
  for (let r = 0; r <= R; r++) bar(B, 'metal', [0.1, lerp(0.42, K.H + 0.1, r / R), -w], [0.1, lerp(0.42, K.H + 0.1, r / R), w], Y3, 0.1, 0.03);
  if (o.col) B.loft('glow', rail([[0.02, 0.4, -w - 0.05], [0.02, K.H + 0.2, -w - 0.05]], X3), SEC.rod3, 0.016, { gi: 0.5, col: o.col });
};
// corrugated ducts, half sunk in the wall
const bayDucts = (n = 2, o = {}) => function* (B, K) {
  const w = K.w, r = Math.min(0.265, w / n * 0.92), step = K.low ? 0.44 : 0.22; skirt(B, K, o.mat || 'flesh', 'metal');
  for (let c = 0; c < n; c++) {
    const d = (c - (n - 1) / 2) * r * 2.12, R = []; for (let y = 0.56; y < K.top - 0.05; y += step) R.push([y, r * 0.8, 0.5], [y + step * 0.3, r], [y + step * 0.7, r]); R.push([K.top, r * 0.8]);
    halfRound(B, o.mat || 'flesh', d, R, B.n(8, 5), { gi: 0.4 }); yield;
  }
  for (const y of [1.0, K.H - 0.2]) B.loft('metal', rail([[0.02, y, -w], [0.255, y, -w * 0.5], [0.268, y, 0], [0.255, y, w * 0.5], [0.02, y, w]], Y3), SEC.rod4, [0.014, 0.05], {});
};
// one broad smooth shell, light along its rim
const bayShell = (name = 'cart', o = {}) => function* (B, K) {
  const w = K.w + 0.06, n = B.n(8, 5), X = []; for (let j = 0; j <= n; j++) { const t = j / n * 2 - 1; X.push([t * w, 0.12 + 0.88 * Math.sqrt(Math.max(0, 1 - t * t)) ** 1.4]); }
  relief(B, name, [0.02, 0.2, 0.7, 1.5, K.H - 0.4, K.H, K.top], X, [0.5, 0.9, 1, 0.8, 0.85, 0.6, 0.15], { gi: 0.25 });
  if (o.seam) for (const e of [-1, 1]) B.loft('glow', rail([[0.03, 0.3, e * (w + 0.02)], [0.03, K.H, e * (w + 0.02)]], X3), SEC.rod3, 0.014, { gi: 0.4, col: o.seam });
};

// ================================================================================================= arches: one at s = 0, along a line L from the low wall to the high one
const crown = (L) => rail(L, Z3);
// a single rib of any section, thicker toward its feet; in parts, so a pipe on its way takes only the stretch it needs
const aRib = (B, L, name, sec, rn, rb, o = {}) => B.loft(name, crown(L), sec, (t, i) => { const f = Math.abs(2 * t - 1), k = 1 + (o.foot === undefined ? 0.35 : o.foot) * f * f, u = o.knob && i % o.knob === 0 ? 1.18 : 1; return [rn * k * u, rb * (1 + (o.flare || 0) * f * f) * u]; }, Object.assign({ split: 8 }, o));
// two slim ribs side by side, tied by bars
function aTwin(B, L, name, r, gap, o = {}) {
  const F = crown(L); for (const e of [-1, 1]) B.loft(name, rail(beside(F, 0, e * gap), Z3), o.sec || SEC.keel, (t) => [r * 1.5 * (1 + 0.4 * (2 * t - 1) ** 2), r], { split: 8, gi: o.gi });
  const n = o.ties || 9; for (let i = 0; i < n; i++) { const [p, T, N] = along(F, F.len * (i + 0.5) / n); B.loft(o.tie || name, rail([add3(add3(p, Z3, -gap), N, 0.02), add3(add3(p, Z3, gap), N, 0.02)], N), SEC.rod4, [r * 0.6, r * 0.9], {}); }
}
// a lattice girder: two chords, a zigzag between them
function aTruss(B, L, name, r, deep, o = {}) {
  const F = crown(L), up = beside(F, deep), Fu = rail(up, Z3), n = o.n || 14;
  B.loft(name, F, SEC.beam, [r * 1.2, r * 1.6], { split: 8 }); B.loft(name, Fu, SEC.rod4, r * 0.95, { split: 8 });
  for (let i = 0; i < n; i++) { const a = along(F, F.len * i / n)[0], b = along(Fu, Fu.len * (i + 0.5) / n)[0], c = along(F, F.len * (i + 1) / n)[0]; B.loft(name, rail([a, b], Z3), SEC.rod3, r * 0.55, {}); B.loft(name, rail([b, c], Z3), SEC.rod3, r * 0.55, {}); }
}
// struts from an arch's back up to the vault over its haunches: at places ts of its length
function spandrel(B, h, L, name, r, ts, o = {}) {
  const F = crown(L);
  for (const t of ts) { const [p, , N] = along(F, F.len * t), q = add3(p, N, 0.1), y = h.ceil(q[0]); if (y - q[1] < 0.35) continue; B.loft(name, rail([q, [q[0], lerp(q[1], y, 0.5), 0], [q[0] + (o.lean || 0) * Math.sign(q[0] - h.um), y + 0.02, 0]], Z3), o.sec || SEC.rod4, (s) => r * (1.35 - 0.7 * Math.sin(Math.PI * s)), {}); }
}
// the corbel an arch stands on: a bracket out of the wall under its foot (drawn with the arch, for both feet)
function corbels(B, L, name, r, len, o = {}) {
  for (const e of [0, 1]) { const p = e ? L[L.length - 1] : L[0], w = e ? 1 : -1; B.loft(name, rail([[p[0] + w * 0.1, p[1] - len, 0], [p[0] + w * 0.06, p[1] - len * 0.55, 0], [p[0], p[1] - 0.06, 0], [p[0], p[1] + 0.12, 0]], Z3), o.sec || SEC.band, (t) => [r * (0.3 + 0.85 * t), r * (0.6 + 0.6 * t)], { cap: 2 }); }
}
// a skin between two arches along the vault: from a to b of the line's length, n strips; out: how far over the arch's middle line; bulge: how far each strip sags in
function strips(B, L, pitch, name, cuts, o = {}) {
  const F = crown(L), nz = o.nz || (B.low ? 2 : 4), e = o.edge === undefined ? 0.28 : o.edge, up = o.up === undefined ? 0.3 : o.up, m = o.m || (B.low ? 2 : 3);
  for (const [ta, tb, sag, mt] of cuts) B.skin(mt || name, nz, m + 3, (i, j) => {
    const z = i / (nz - 1), rim = j === 0 || j === m + 2, v = clamp((j - 1) / m), [p, , N] = along(F, F.len * lerp(ta, tb, v)), k = up + (rim ? 0.1 : -sag * Math.sqrt(Math.max(0, 1 - (2 * v - 1) ** 2)) * (0.65 + 0.35 * Math.sin(z * Math.PI)));
    return [p[0] + N[0] * k, p[1] + N[1] * k, e + (pitch - 2 * e) * z, rim ? 0.3 : 0.55 + 0.45 * Math.sin(v * Math.PI)];
  }, { gi: o.gi === undefined ? 0.25 : o.gi });
}
// purlins: lines from arch to arch at shares ts of the line, r thick, hung n below it
function purlins(B, L, pitch, name, ts, r, o = {}) { const F = crown(L); for (const t of ts) { const [p, , N] = along(F, F.len * t), q = add3(p, N, -(o.in || 0)); if (o.sag) B.rope(name, hang([q[0], q[1], 0], [q[0], q[1], pitch], o.sag, B.n(6, 3)), r, { radial: 5 }); else B.loft(name, rail([[q[0], q[1], 0], [q[0], q[1], pitch]], N), o.sec || SEC.rod4, r, {}); } }

// ================================================================================================= portals, lamps
// a doorway seen from inside the hall, on the wall at its foot: jambs in the wall's skin beside the opening, a lintel over it, and above that, where there is room, the
// style's head: 'bone' a pointed arch of vertebrae and a fan; 'iron' a bolted girder; 'cart' a smooth hood; 'wood' a cabinet-maker's pediment. A lens of the hall's light
function* portals(B, h, style = 'bone', col = B.glow) {
  const G = new Map();
  for (const d of h.doors) {
    if (d.side === 'o') continue;
    const a = (d.a0 + d.a1) / 2, m = onWall(h, d.side, a), up = (q) => { const p = new THREE.Vector3(...q).applyMatrix4(m); return [p.x, p.y, p.z]; };
    const under = B.above(up([0.5, 1, 0])) - h.feet, H = Math.min(d.y1 - h.feet, under - 0.62), w = d.w / 2, j = w + 0.36;
    if (H < 2 || [-1, 1].some((e) => !B.solid(up([-0.4, 1.2, e * j])) || !B.free(up([0.1, 1.2, e * j])))) continue;       // (no wall beside it for a jamb to stand on)
    const k = [w, H, Math.min(9, Math.floor(under - H))].join(); if (!G.has(k)) G.set(k, { w, H, room: under - H, at: [] }); G.get(k).at.push(m);
  }
  let n = 0; for (const g of G.values()) yield* B.module('door' + n++, g.at, function* () { yield* portal(B, g.w, g.H, g.room, style, col); });
}
function* portal(B, w, H, room, style, col) {
  const low = B.low, j = w + 0.36, bone = style === 'bone', rise = clamp(Math.min(room - 0.75, w * 0.75 + 0.5), 0, 2.6), yA = H + 0.42;
  const name = style === 'iron' ? 'metal' : style === 'cart' ? 'cart' : 'bone';
  for (const e of [-1, 1]) {
    if (bone) {
      spine(B, 'small', rail([[0.09, 0.34, e * j], [0.09, H * 0.5, e * j], [0.09, H + 0.16, e * j]], Z3), { pitch: low ? 0.58 : 0.3 });
      B.loft('bone', rail([0.01, 0.18, 0.24, 0.36].map((y) => [0.1, y, e * j]), Z3), ringSec(8, 1.5), (t, i) => [0.17, 0.165, 0.12, 0.1][i], { cap: 2 });
      B.loft('sinew', rail([[0.06, 0.02, e * (j + 0.36)], [0.06, H, e * (j + 0.36)], [0.12, H + 0.3, e * (j + 0.3)]], Z3), ringSec(B.n(6, 4)), 0.06, {});
    } else if (style === 'cart') B.loft('cart', rail([[0.02, 0, e * (j + 0.06)], [0.04, 0.5, e * (j + 0.02)], [0.05, H * 0.6, e * j], [0.08, H + 0.1, e * j]], Z3), ringSec(B.n(9, 5), 1.5), (t) => 0.19 + 0.05 * Math.abs(2 * t - 1), {});
    else {
      bar(B, name, [0.1, 0, e * (j + 0.02)], [0.1, H + 0.12, e * (j + 0.02)], Z3, 0.13, 0.2); bar(B, name, [0.18, 0, e * (j - 0.02)], [0.18, H + 0.1, e * (j - 0.02)], Z3, 0.09, 0.09);
      if (!low) for (let y = 0.5; y < H; y += 0.6) boss(B, 'stud', [0.23, y, e * (j + 0.14)], X3, 0.045);
    }
    yield;
  }
  if (style === 'cart') {
    for (const [r, k, t] of [[0, 0.16, 0.24], [0.4, 0.1, 0.15]]) { if (r && rise < 0.6) break; const P = []; for (let i = 0; i <= 12; i++) { const a = i / 12 * Math.PI; P.push([k + 0.12 * Math.sin(a), H + 0.12 + (Math.min(rise, 1.1) + r) * 0.8 * Math.sin(a), -Math.cos(a) * (j + r * 0.6)]); } B.loft('cart', rail(P, X3), ringSec(B.n(9, 5), 1.3), t, {}); }
    if (rise > 0.6) relief(B, 'flesh', [H + 0.1, H + 0.5, H + 0.12 + Math.min(rise, 1.1) * 0.76], [[-w * 0.95, 0.1], [0, 0.6], [w * 0.95, 0.1]], [1, 0.9, 0.5], { ao: 0.7 });
  } else {
    // the lintel: a keeled beam, its ends curling down on the jambs; or a girder with its plate
    if (bone) B.loft('bone', rail([[0.1, H + 0.04, -j - 0.3], [0.18, H + 0.2, -j], [0.27, H + 0.25, -w * 0.5], [0.32, H + 0.28, 0], [0.27, H + 0.25, w * 0.5], [0.18, H + 0.2, j], [0.1, H + 0.04, j + 0.3]], Y3), [[0, -1, 0.7], [0.8, -0.8, 0.5], [1, 0.8, 0.5], [0, 1], [-0.75, 0.75], [-0.5, 0.35, 0.5], [-1, 0.1], [-0.8, -0.5]], (t) => { const k = Math.sin(Math.PI * clamp(t, 0.04, 0.96)); return [0.13 + 0.09 * k, 0.12 + 0.08 * k]; }, {});
    else {
      B.loft(name, rail([[0.18, H + 0.3, -j - 0.34], [0.18, H + 0.3, j + 0.34]], Y3), SEC.beam, [0.2, 0.2], { hard: () => true, cap: 3 });
      if (style === 'wood' && rise > 0.7) { relief(B, 'bone', [H + 0.5, H + 0.62, H + 0.72, H + 0.6 + rise * 0.55], [[-j - 0.3, 0], [-j - 0.28, 1], [0, 1], [j + 0.28, 1], [j + 0.3, 0]], [1, 1, 0.6, 0.5], { wide: [1, 1.05, 0.92, 0.12] }); }
      if (style === 'iron' && !low) for (let i = 0; i < 7; i++) boss(B, 'stud', [0.4, H + 0.3, lerp(-j, j, i / 6)], X3, 0.05);
    }
    yield;
    if (bone && rise > 0.5) {
      const F = [-1, 1].map((e) => { const p = []; for (let i = 0; i <= 8; i++) { const t = i / 8, a = t * Math.PI / 2; p.push([0.14 + 0.14 * t, yA + rise * (0.55 * Math.sin(a) + 0.45 * t), e * (j - 0.02) * (1 - Math.sin(a) * 0.35 - 0.65 * t)]); } return p; });
      for (const e of [0, 1]) {
        spine(B, 'small', rail(F[e], e ? neg(X3) : X3), { pitch: low ? 0.56 : 0.3, scale: (t) => 1.12 - 0.2 * t });
        B.loft('chitin', rail(F[e].map((p) => [p[0] - 0.12, p[1] + 0.16, p[2]]), X3), ringSec(B.n(6, 4), 1.5), 0.1, { gi: 0.4 }); yield;
      }
      const m = low ? 5 : 9; for (let i = 0; i < m; i++) { const t = (i + 0.5) / m, q = F[t < 0.5 ? 0 : 1], p = q[Math.round((t < 0.5 ? t * 2 : (1 - t) * 2) * 8)], K0 = [0.1, H + 0.42, 0]; B.loft(i % 2 ? 'flesh' : 'chitin', rail([K0, add3(mid3(K0, p, 0.55), X3, 0.04), add3(p, X3, -0.1)], X3), ringSec(5, 1.2), (u) => 0.03 + 0.1 * u, { gi: 0.3 }); }
      boss(B, 'knuckle', [0.34, yA + rise + 0.02, 0], X3, 0.24);
    }
  }
  yield;
  const L = style === 'cart' ? [0.42, H + 0.12 + Math.min(rise, 1.1) * 0.8, 0] : [bone ? 0.56 : 0.44, H + 0.3, 0];
  if (bone) boss(B, 'knuckle', add3(L, X3, -0.14), X3, 0.22);
  B.loft('glow', rail([add3(L, X3, -0.03), add3(L, X3, 0.05)], Y3), ringSec(6), (t) => 0.1 - 0.04 * t, { cap: 2, gi: 0.7, col });
  B.halo(L, 0.5, col, 0.24);
}
// the lamps' bodies, hung at the origin, y down: [metal part, resin part (or none), how far down the light sits, its halo's radius]
const LAMPS = {
  cage: { drop: 0.52, r: 1.15, k: 0.32, geo: (q) => sketch((b, n) => {
    b.loft(n, rail([[0, 0.04, 0], [0, -0.06, 0], [0, -0.16, 0], [0, -0.22, 0]], X3), ringSec(8), (t, i) => [0.05, 0.13, 0.25, 0.2][i]);
    const k = q < 0.7 ? 4 : 6; for (let j = 0; j < k; j++) { const a = (j + 0.5) / k * TAU, c = Math.cos(a), s = Math.sin(a), P = (r, y) => [c * r, y, s * r]; blade(b, n, [P(0.2, -0.18), P(0.31, -0.42), P(0.27, -0.7), P(0.07, -0.93)], [-s, 0, c], [0.035, 0.05, 0.036, 0.012], 0.9); }
    b.loft(n, rail([[0, -0.84, 0], [0, -0.93, 0], [0, -1.12, 0]], X3), ringSec(6), (t, i) => [0.06, 0.085, 0.008][i]);
  }), body: [[-0.24, 0.13], [-0.4, 0.19], [-0.66, 0.18], [-0.82, 0.09]] },
  // a wide shade over a bright bowl
  shade: { drop: 0.3, r: 1.3, k: 0.34, geo: (q) => sketch((b, n) => { b.loft(n, rail([[0, 0.05, 0], [0, -0.05, 0], [0, -0.12, 0], [0, -0.3, 0], [0, -0.33, 0], [0, -0.28, 0], [0, -0.14, 0]], X3), ringSec(q < 0.7 ? 7 : 12), (t, i) => [0.05, 0.1, 0.16, 0.48, 0.5, 0.45, 0.14][i]); }), body: [[-0.16, 0.12], [-0.27, 0.2], [-0.36, 0.13], [-0.4, 0.03]] },
  // a pale disc, like a small moon
  moon: { drop: 0.16, r: 1.9, k: 0.3, geo: (q) => sketch((b, n) => { b.loft(n, rail([[0, 0.05, 0], [0, -0.02, 0], [0, -0.12, 0], [0, -0.16, 0], [0, -0.1, 0]], X3), ringSec(q < 0.7 ? 9 : 16), (t, i) => [0.1, 0.5, 0.62, 0.58, 0.5][i]); }), body: [[-0.11, 0.5], [-0.14, 0.48], [-0.17, 0.3], [-0.18, 0.02]], mat: 'cart' },
  // a drum of iron with a slit of light round it
  drum: { drop: 0.26, r: 1.1, k: 0.3, geo: (q) => sketch((b, n) => { for (const [a, c] of [[0.04, -0.2], [-0.32, -0.5]]) b.loft(n, rail([[0, a, 0], [0, a - 0.02, 0], [0, c + 0.02, 0], [0, c, 0]], X3), ringSec(q < 0.7 ? 6 : 10), (t, i) => [0.2, 0.27, 0.27, 0.2][i], { cap: 3 }); }), body: [[-0.18, 0.22], [-0.26, 0.23], [-0.34, 0.22]] },
};
// hang the hall's lamps under its ceiling lamps: from the arch where one passes, else from the ceiling. o: kind, col, drop (how far under its hold), L (the arches' line),
// under (how thick the arch is), shaft (a fall of light, its length), k (how strong its light on what stands round it). Call lampLight first: light before parts
function lampPlaces(B, h, o) { return lampsOf(B, h).map(([u, y, s]) => { const a = o.L && onArch(h, s) ? heightAt(o.L, u) - (o.under || 0.2) : y; return { p: [u, a - (o.drop || 0.3), s], hook: a }; }).filter((q, i) => !o.pick || o.pick(q, i)); }
function lampLight(B, h, o) { const P = lampPlaces(B, h, o), K = LAMPS[o.kind]; for (const { p } of P) B.lamp([p[0], p[1] - K.drop, p[2]], o.reach || 3.6, o.k || 0.75); return P; }
function* hangLamps(B, h, P, o) {
  const K = LAMPS[o.kind], col = o.col || B.glow; B.kit('lamp', o.metal || 'metal', () => K.geo(B.q));
  for (const { p, hook } of P) {
    if (!B.put('lamp', mat(p), { ao: 1 })) continue;
    if (hook - p[1] > 0.06) B.rope(o.metal || 'metal', [[p[0], hook + 0.1, p[2]], p], 0.035, { radial: 5 });
    const L = rail(K.body.map(([y]) => [p[0], p[1] + y, p[2]]), X3), R = (t, i) => K.body[i][1];
    B.loft(K.mat || 'resin', L, ringSec(B.low ? 5 : 7), R, { cap: 3 }); B.loft('glow', L, ringSec(B.low ? 5 : 7), (t, i) => K.body[i][1] + 0.006, { cap: 3, gi: o.gi || 0.75, col });
    B.halo([p[0], p[1] - K.drop, p[2]], K.r, col, o.glow || K.k);
    if (o.shaft && !B.low) B.shaft([p[0], p[1] - K.drop - 0.15, p[2]], o.wide || 1.5, o.shaft, col, o.beam || 0.09);
    yield;
  }
}
// bundles of shafts in the hall's four corners
function* corners(B, h, name = 'chitin', o = {}) {
  const P = []; for (const [u, x] of [[h.u0, 1], [h.u1, -1]]) for (const [s, z] of [[h.s0, 1], [h.s1, -1]]) P.push(x * z > 0 ? mat([u, h.feet, s], [[x, 0, 0], Y3, [0, 0, z]]) : mat([u, h.feet, s], [[0, 0, z], Y3, [x, 0, 0]]));
  const T = (o.top || Math.max(3.2, h.topSide - h.feet - 0.2));
  yield* B.module('corner', P, function* () { for (const [k, d, r] of [[0.14, 0.14, 0.13], [0.09, 0.4, 0.08], [0.4, 0.09, 0.08]]) B.loft(name, rail([[k, 0.01, d], [k, 0.3, d], [k, 0.42, d], [k, T * 0.5, d], [k, T, d]], Z3), ringSec(B.n(7, 5)), (t, i) => r * [1, 1, 0.86, 0.8, 1][i], { gi: 0.2 }); yield; });
}
