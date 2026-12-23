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
  lean: [[1, -0.5, 0.5], [0.1, -1, 0.8], [-1, -0.32], [-1, 0.32], [0.1, 1, 0.8], [1, 0.5, 0.5]],
  rod4: [[1, 0], [0, 1], [-1, 0], [0, -1]], rod3: [[1, 0], [-0.5, 0.87], [-0.5, -0.87]],
};
// the same line with n + 1 points at even steps
function even(P, n) {
  const s = [0]; for (let i = 1; i < P.length; i++) s.push(s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]));
  const L = s[s.length - 1], o = []; let k = 0;
  for (let i = 0; i <= n; i++) { const d = L * i / n; while (k < P.length - 2 && s[k + 1] < d) k++; o.push(mid3(P[k], P[k + 1], clamp((d - s[k]) / Math.max(1e-6, s[k + 1] - s[k])))); }
  return o;
}
// the height an arch springs at: y metres over the floor, or higher where racks run along the walls (h.lift), as long as it can still rise a metre
const springing = (h, y, crownY) => Math.max(h.feet + y, Math.min(h.feet + (h.lift || 0), crownY - 1.0));
// the line of an arch from wall to wall, springing y metres over the floor, its crown `top` under the ceiling. e: 2 an ellipse, more squarer; c: pointed (0 round,
// 1 a Gothic arch). It is drawn in until it clears the vault's steps. u0, u1: other springing faces than the hall's walls
function archLine(h, o = {}) {
  const { y = 3.3, top = 0.5, side = 0.2, e = 2.6, c = 0, n = 22, clear = 0.3, u0 = h.u0, u1 = h.u1 } = o, um = (u0 + u1) / 2, a = (u1 - u0) / 2 - side, ys = springing(h, y, h.ceil(um) - top), b = h.ceil(um) - top - ys;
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
  // the same for an arch overhead: broader, its back (to the vault) plain
  arch: ['bone', (q) => vertebraGeo(0.24, 0.72, 0.36, 0, q < 0.7 ? 5 : 6), { far: true }],
  // a band round a pipe of radius 1, y along it; a claw ring: the same with knuckles
  band: ['metal', (q) => sketch((b, n) => b.loft(n, rail([[0, -0.5, 0], [0, 0, 0], [0, 0.5, 0]], X3), ringSec(q < 0.7 ? 5 : 7), (t, i) => [1, 1.2, 1][i]))],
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
function kits(B, ...keys) { for (const k of keys) B.kit(k, KIT[k][0], () => KIT[k][1](B.q), KIT[k][2]); }
// vertebrae along a rail, each standing on the next (stretched to fit). o: pitch, scale (a number or (t) => ), skip (t) =>
const TALL = { vert: 0.52, small: 0.3, arch: 0.72 };
function spine(B, key, F, o = {}) {
  const n = Math.max(1, Math.round(F.len / o.pitch)), d = F.len / n, sy = d / (TALL[key] || o.pitch) * 1.03;
  for (let i = 0; i < n; i++) {
    const t = (i + 0.5) / n; if (o.skip && o.skip(t, i)) continue;
    const [p, T, N, S] = along(F, (i + 0.5) * d), s = (typeof o.scale === 'function' ? o.scale(t) : o.scale || 1) * (1 + (B.rnd() - 0.5) * 0.07);
    B.put(key, mat(p, [S, T, N], [s, sy, s]), { n: neg(N), ao: o.ao, gi: o.gi });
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
  // (o.share: the ways of one kind share their pieces where their walls are alike)
  const share = (q) => (o.share ? [o.share, q, K.H, K.top, K.w].map((v) => (typeof v === 'number' ? v.toFixed(2) : v)).join('|') : undefined);
  if (o.pil) yield* B.module(key + 'pil', P, function* () { yield* o.pil(B, K); }, { hold: HOLD, most: 0.3, share: share('pil') });
  for (let j = 0; j < n; j++) if (S[j].length) yield* B.module(key + 'bay' + j, S[j], function* () { yield* o.bays[j](B, K); }, { hold: HOLD, most: 0.3, share: share('bay' + j) });
}
// arches on every strip (or those o.pick keeps): fn* draws one at s = 0. A place is kept as long as the crown and one wall are still there. Where the wall under
// a foot is open (a wide doorway, an alcove) the arch ends over the opening's head, in a sleeve out of the wall. o.foot: [material, half depth, half width] of it.
// o.rel: fn draws from the floor up and from the hall's middle across (so that ways of one size can share it: o.share)
function* arches(B, h, key, L, fn, o = {}) {
  const at = h.bays.filter((b, i) => !o.pick || o.pick(b, i)), m = L[L.length >> 1], a = L[0], z = L[L.length - 1], S = [], um = (a[0] + z[0]) / 2, top = m[1] - 0.9;
  const P = at.map((b) => {
    const M = o.rel ? mat([um, h.feet, b.s]) : byS(b.s), cut = [-1e9, -1e9, o.rel ? 0 : um]; let any = false;
    for (const e of [0, 1]) {
      const u = e ? h.u1 + 0.5 : h.u0 - 0.5, y0 = (e ? z : a)[1], on = (y) => B.solid([u, y, b.s]);
      if (on(y0 + 0.15) && on(y0 + 0.95)) continue;
      let y = Math.floor(y0); while (y < top && !(on(y + 0.5) && on(y + 1.4))) y++;
      cut[e] = y + 0.04 - (o.rel ? h.feet : 0); any = true; if (y < top) S.push([e, y + 0.04, b.s, M]);
    }
    if (any) M.cut = cut; if (h.ways && h.ways.length) M.hoops = hoops(B, h, (o.foot || ['bone'])[0], L, byS(b.s), crossings(B, h, b.s)); return M;
  });
  const kept = yield* B.module(key, P, fn, { share: o.share, hold: o.hold || [o.rel ? [0, h.ceil(m[0]) + 0.4 - h.feet, 0] : [m[0], h.ceil(m[0]) + 0.4, 0]] }), [name, rn, rb] = o.foot || ['bone', 0.24, 0.27];
  yield* holders(B, h, at.filter((b, i) => !P[i].lost).map((b) => ({ s: b.s, y: (u) => heightAt(L, u) })), name);
  for (const [e, y, s, M] of S) {
    if (M.lost && M.lost[e]) continue;
    const Q = e ? L.slice().reverse() : L, u = e ? h.u1 : h.u0, w = e ? -1 : 1, p = (yy) => { const q = Q.find((v) => v[1] >= yy) || Q[Q.length >> 1]; return [q[0], Math.max(q[1], yy - 0.3), s]; }, a1 = p(y + 0.62), a2 = p(y + 1.25), a3 = p(y + 1.75);
    const C = curve([[u - w * 0.03, y + 0.05, s], [u + w * 0.07, y + 0.2, s], [lerp(u, a1[0], 0.7), y + 0.42, s], a1, a2, a3], B.n(12, 7)), k = (t) => 0.35 + 0.65 * smooth(0, 0.4, t);
    B.loft(name, rail(e ? C.reverse() : C, Z3), SEC.band, (t) => { const v = e ? 1 - t : t; return [rn * k(v), rb * k(v)]; }, { cap: 3 }); yield;
  }
  return kept;
}
// where the goods' ways cross the plane of an arch at s (or of a dome's rib at bearing a): [{ u (or r), y (the rail), k (how it climbs), w }]
function crossings(B, h, s, a) {
  const o = [], C = Math.cos(a || 0), S = Math.sin(a || 0);
  for (const w of h.ways || []) for (const [p0, q0] of w.at) {
    if (w.m !== 'rack' && w.m !== 'litter') continue; const p = B.own(p0), q = B.own(q0), f = a === undefined ? (v) => v[2] - s : (v) => v[2] * C - v[0] * S, v0 = f(p), v1 = f(q), run = Math.hypot(q[0] - p[0], q[2] - p[2]);
    if (v0 * v1 > 0 || v0 === v1 || v1 === 0 || Math.abs(v1 - v0) < run * 0.6) continue; const t = v0 / (v0 - v1), c = [0, 1, 2].map((i) => lerp(p[i], q[i], t)), u = a === undefined ? c[0] : c[0] * C + c[2] * S;
    if (a === undefined || u > 0) o.push({ u, y: c[1], k: Math.abs(q[1] - p[1]) / (run || 1), c: Math.abs(v1 - v0) / (run || 1), w });
  }
  return o;
}
// a hoop: where a rack's way runs through a rib, the rib opens into a straight-sided frame of its own bone, and carries the rail on its lintel. at: the matrix of the
// rib's plane (its x across, its y up). It is told to the mask's mender (_reach) by what is returned: { c, u (across), x, y0, y1 } in the hive's metres, or null
function hoop(B, name, m, x) {
  const [a, dn, up] = x.w.r, X = a / x.c + 0.2 * Math.sqrt(Math.max(0, 1 - x.c * x.c)) / x.c + 0.075, y0 = -dn - 0.07 - 0.75 * x.k, y1 = up + 0.07 + 0.75 * x.k, key = 'hoop:' + name, b = 0.2;
  B.kit(key, name, () => sketch((q, n) => { const P = [[0, 0], [1 - b, 0], [1, b * 0.45], [1, 0.5], [1, 1 - b * 0.45], [1 - b, 1], [0, 1], [b - 1, 1], [-1, 1 - b * 0.45], [-1, 0.5], [-1, b * 0.45], [b - 1, 0], [0, 0]]; q.loft(n, rail(P.map(([u, v]) => [u * 0.655, lerp(-2.31, 0.61, v), 0]), Z3), SEC.slab, [0.085, 0.19], { hard: () => true }); }));
  const M = m.clone().multiply(mat([x.u, (y0 + y1) / 2, 0], null, [(X + 0.08) / 0.655, (y1 - y0 + 0.17) / 2.92, 1]).multiply(mat([0, 0.85, 0]))); if (!B.put(key, M, {})) return null;
  const at = (q) => B.pt(q), e = m.elements, c = at([e[0] * x.u + e[12], e[1] * x.u + e[13], e[2] * x.u + e[14]]), d = at([e[0] * (x.u + 1) + e[12], e[1] * (x.u + 1) + e[13], e[2] * (x.u + 1) + e[14]]);
  return { c, u: [d[0] - c[0], 0, d[2] - c[2]], x: X, y0, y1, p: [x.u, e[13]] };
}
// the hoops of an arch along L whose plane is m's; none where it passes over or under the way
function hoops(B, h, name, L, m, X) {
  const o = [];
  for (const x of X) { const [a, dn, up] = x.w.r; if (!L.some((p, i) => { const q = L[Math.min(L.length - 1, i + 1)]; for (let k = 0; k < 4; k++) { const u = lerp(p[0], q[0], k / 4), y = lerp(p[1], q[1], k / 4); if (Math.abs(u - x.u) < a + 0.3 && y > x.y - dn - 0.3 && y < x.y + up + 0.3) return true; } return false; })) continue;
    const q = hoop(B, name, m.clone().multiply(mat([0, x.y, 0])), x); if (q) o.push(q); }
  return o;
}
// what is left of a line [u, y, ...] outside its hoops: [[points, first share, last share], ...], each stretch up to a hoop's side
function clip(L, H) {
  const o = [], n = 40, lean = (P) => { let l = 0; for (let i = 1; i < P.length; i++) l += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); return even(P, Math.max(3, Math.round(l / 0.8))); }; let P = null, a = 0; const inside = (p) => H.some((q) => Math.abs(p[0] - q.p[0]) < q.x + 0.1 && p[1] > q.p[1] + q.y0 - 0.1 && p[1] < q.p[1] + q.y1 + 0.1), E = even(L, n);
  E.forEach((p, i) => { if (inside(p)) { if (P && P.length > 2) o.push([lean(P), a, i / n]); P = null; } else { if (!P) { P = []; a = i / n; } P.push(p); } }); if (P && P.length > 2) o.push([lean(P), a, 1]);
  return o;
}
// the place across nearest to u where a piece r wide, from y0 to y1 high, keeps clear of the ways that run along the hall (at s, or all along it)
function asideOf(B, h, u, y0, y1, r, s) {
  const no = (v) => (h.ways || []).some((w) => w.at.some(([p0, q0]) => { const p = B.own(p0), q = B.own(q0); if (s !== undefined ? Math.min(p[2], q[2]) > s + 0.6 || Math.max(p[2], q[2]) < s - 0.6 : Math.abs(q[2] - p[2]) < Math.abs(q[0] - p[0])) return false;
    return Math.min(p[0], q[0]) - w.r[0] - r < v && Math.max(p[0], q[0]) + w.r[0] + r > v && Math.min(p[1], q[1]) - w.r[1] < y1 && Math.max(p[1], q[1]) + w.r[2] > y0; }));
  for (let k = 0; k <= 16; k++) for (const e of [1, -1]) if (!no(u + e * k * 0.25)) return u + e * k * 0.25; return u;
}
// where a way's rail passes under an arch or a dome's rib: a tapering bone from it down to an iron saddle just over the rail. at: [{ s | a (the arch's place along the
// hall, or the rib's bearing), y(u | r): its underside there }]
function* holders(B, h, at, name = 'bone') {
  if (!h.ways || !h.ways.length || !at.length) return;
  B.kit('hold', name === 'metal' ? 'metal' : 'bone', () => sketch((b, n) => b.loft(n, rail([[0, 0, 0], [0, 0.14, 0], [0, 0.62, 0], [0, 1, 0]], X3), SEC.rod4, (t, i) => [[0.09, 0.05], [0.12, 0.055], [0.075, 0.05], [0.2, 0.13]][i], {})));
  B.kit('saddle', 'metal', () => sketch((b, n) => { b.loft(n, rail([[0, 0.02, -0.3], [0, 0.05, -0.2], [0, 0.05, 0.2], [0, 0.02, 0.3]], X3), [[1, -1], [1, 1], [-1, 1], [-1, -1]], (t, i) => [0.035, i === 0 || i === 3 ? 0.05 : 0.09], { hard: () => true, cap: 3 }); }));
  for (const w of h.ways) for (const [p, q] of w.at) {
    if (w.m !== 'rack' && w.m !== 'litter' && w.m !== 'rope') continue; const a = B.own(p), b = B.own(q);
    for (const c of at) {
      let v0, v1; if (c.a === undefined) { v0 = a[2] - c.s; v1 = b[2] - c.s; } else { const C = Math.cos(c.a), S = Math.sin(c.a); v0 = a[2] * C - a[0] * S; v1 = b[2] * C - b[0] * S; if (a[0] * C + a[2] * S < 0) continue; }
      if (v0 * v1 > 0 || v0 === v1 || (v1 === 0)) continue; const t = v0 / (v0 - v1), P = [0, 1, 2].map((i) => lerp(a[i], b[i], t)), r = c.a === undefined ? P[0] : Math.hypot(P[0], P[2]), y0 = P[1] + w.r[2] + 0.02, len = c.y(r) - y0, yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      if (!(len > 0.25) || len > 5) continue; if (!B.put('hold', mat([P[0], y0 + 0.05, P[2]], [0, yaw, 0], [1, len + 0.02, 1]), {})) continue; B.put('saddle', mat([P[0], y0, P[2]], [0, yaw, 0]), {});
    }
    yield;
  }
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
// the head of a pilaster: a flat capital, and off it three thin shafts that climb on up the strip and sink into the wall, each to its own height
const head = (B, K, name, w = 0.46, o = {}) => {
  const y = K.top - 0.04, n = o.shafts === undefined ? 3 : o.shafts, len = o.len || 1.5;
  B.loft(name, rail([[0.012, y, 0], [0.012, y + 0.05, 0], [0.012, y + 0.11, 0], [0.012, y + 0.17, 0], [0.012, y + 0.18, 0]], Z3), [[0, -1, 0.7], [-0.86, -1, 0.9], [-1, -0.8], [-1, 0.8], [-0.86, 1, 0.9], [0, 1, 0.7]], (t, i) => [[0.2, w * 0.86], [0.265, w], [0.275, w * 1.04], [0.275, w * 1.04], [0.05, w * 0.4]][i], { cap: 1 });
  for (let k = 0; k < n; k++) { const e = n > 1 ? k / (n - 1) * 2 - 1 : 0, d = e * w * 0.56, h1 = len * (e ? 0.72 : 1), r = e ? 0.07 : 0.1; halfRound(B, o.shaft || name, d, [[y + 0.16, r * 1.4, 0.6], [y + 0.28, r], [y + 0.16 + h1 * 0.6, r * 0.8], [y + 0.16 + h1, 0.012]], B.n(5, 3), { gi: 0.2 }); }
};
// a fluted pilaster on a moulded foot, its capital flat
const pilFlute = (name = 'bone') => function* (B, K) {
  const H = K.H, Yk = [0.02, 0.32, 0.46, 0.62, H * 0.5, H - 0.25, H - 0.05, H + 0.2, K.top], Kk = [1, 1, 0.74, 0.62, 0.55, 0.62, 0.95, 1, 0.7];
  const X = [[-0.47, 0], [-0.45, 0.5], [-0.33, 0.78], [-0.24, 0.36, 0.35], [-0.13, 0.98], [0, 0.7, 0.7], [0.13, 0.98], [0.24, 0.36, 0.35], [0.33, 0.78], [0.45, 0.5], [0.47, 0]];
  relief(B, name, Yk, X, Kk); head(B, K, name);
};
// an iron one: a rolled section with bolts up its flanges
const pilIron = (o = {}) => function* (B, K) {
  const Yk = [0.01, 0.4, 0.44, K.H - 0.1, K.H - 0.02, K.top], Kk = [1, 1, 0.72, 0.72, 1, 1];
  relief(B, o.mat || 'metal', Yk, [[-0.46, 0], [-0.46, 0.55], [-0.3, 0.55, 0.6], [-0.3, 1], [-0.13, 1], [-0.13, 0.5, 0.5], [0.13, 0.5, 0.5], [0.13, 1], [0.3, 1], [0.3, 0.55, 0.6], [0.46, 0.55], [0.46, 0]], Kk, { hard: () => !K.low });
  if (!K.low) for (let y = 0.8; y < K.H - 0.2; y += 0.8) for (const d of [-0.38, 0.38]) boss(B, 'stud', [0.11, y, d], X3, 0.055);
  // its cap plate, and a pair of gussets over it
  bar(B, o.mat || 'metal', [0.13, K.top + 0.02, -0.5], [0.13, K.top + 0.02, 0.5], Y3, 0.14, 0.05); head(B, K, o.mat || 'metal', 0.2, { shafts: 1, len: 1.7 });
  for (const d of [-0.3, 0.3]) B.skin(o.mat || 'metal', 2, 4, (i, j) => { const e = d + (i ? 0.03 : -0.03), q = [[0.012, 0.06], [0.24, 0.06], [0.1, 0.4], [0.012, 0.75]][j]; return [q[0], K.top + q[1], e]; }, { flip: true });
  yield;
};
// a bundle of shafts tied in three places
const pilCluster = (name = 'chitin', tie = 'bone') => function* (B, K) {
  for (const [d, r] of [[-0.3, 0.12], [0, 0.17], [0.3, 0.12]]) halfRound(B, name, d, [[0.02, r * 1.3], [0.3, r * 1.3], [0.42, r], [K.H * 0.5, r * 0.86], [K.H - 0.1, r], [K.top, r * 1.25]], B.n(6, 4), { gi: 0.25 });
  yield;
  for (const y of [0.46, K.H * 0.5, K.H - 0.16]) B.loft(tie, rail([[0.01, y, -0.47], [0.16, y, -0.36], [0.235, y, 0], [0.16, y, 0.36], [0.01, y, 0.47]], Y3), SEC.rod4, [0.03, 0.07], {});
};
// a broad flat shaft of cartilage: three soft flutes, hoops of bone across it, a flat capital
const pilCart = (w = 0.42) => function* (B, K) {
  const n = B.n(12, 6), X = [[-w, 0]]; for (let j = 0; j <= n; j++) { const t = j / n * 2 - 1; X.push([t * w * 0.97, 0.62 + 0.38 * Math.abs(Math.cos(t * Math.PI * 1.5)), 0.6 + 0.4 * Math.abs(Math.cos(t * Math.PI * 1.5))]); } X.push([w, 0]);
  relief(B, 'cart', [0, 0.24, 0.34, K.H * 0.5, K.H - 0.2, K.top], X, [1, 1, 0.78, 0.68, 0.74, 0.9], { wide: [1.14, 1.12, 1, 0.93, 0.95, 1.02] });
  if (!K.low) for (const y of [0.92, K.H * 0.52, K.H - 0.5]) B.loft('bone', rail([[0.01, y, -w * 0.99], [0.19, y, -w * 0.86], [0.215, y, 0], [0.19, y, w * 0.86], [0.01, y, w * 0.99]], Y3), SEC.rod4, [0.025, 0.045], {});
  head(B, K, 'cart', w * 1.04, { len: 1.6 });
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
  const m = K.low ? 4 : 9, X = Array.from({ length: m + 1 }, (_, j) => { const t = j / m * 2 - 1; return [0, Math.sqrt(Math.max(0, 1 - t * t)) * (j % 2 ? 0.92 : 0.66), 0.45 + 0.4 * (j % 2), t]; });
  for (const e of [-1, 1]) relief(B, o.back || 'flesh', [0.56, K.top * 0.3, K.top * 0.62, K.top - 0.1], X.map((q) => [e * w * 0.53 + q[3] * w * 0.43, q[1], q[2]]), [0.5, 0.78, 0.7, 0.4], { gi: 0.2 });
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
  const w = K.w, step = K.low ? 0.5 : 0.3; skirt(B, K, 'metal', 'metal');
  for (let c = 0; c < n; c++) {
    const d = n === 1 ? 0 : lerp(-w * 0.55, w * 0.55, c / (n - 1)), R = [[0.55, 0.2]], r1 = Math.min(0.265, w * 0.42);
    for (let y = 0.68; y < K.H - 0.2; y += step) R.push([y, r1, 0.75], [y + 0.05, r1], [y + step * 0.42, 0.12, 0.45], [y + step - 0.03, 0.12, 0.45]);
    R.push([K.H - 0.12, 0.22], [K.top, 0.16]);
    halfRound(B, 'cart', d, R, B.n(7, 4), { gi: 0.3 }); yield;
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
  const w = K.w * 0.94, y1 = K.H - 0.75, m = B.n(6, 3), f = (r, k0, rn, rb, name) => { const P = [[k0, 0.05, -w * r], [k0, y1 * 0.5, -w * r], [k0, y1, -w * r]]; for (let i = 1; i < 2 * m; i++) { const t = i / m - 1, a = Math.abs(t); P.push([k0, y1 + (0.62 + 0.5 * r) * (1 - a ** 1.7), t * w * r]); } P.push([k0, y1, w * r], [k0, y1 * 0.5, w * r], [k0, 0.05, w * r]); B.loft(name, rail(P, X3), SEC.slab, [rb, rn], { hard: () => !K.low }); };
  f(0.95, 0.1, 0.1, 0.07, 'bone'); f(0.74, 0.07, 0.06, 0.055, o.rim || 'cart'); yield;
  // (its back, a shelf, a small lamp on it)
  B.skin('chitin', 2, 6, (i, j) => { const t = j / 5 * 2 - 1; return [0.02, i ? y1 + 0.85 * (1 - Math.abs(t) ** 1.7) : 0.05, t * w * 0.7]; }, { flip: true, gi: 0.12 }); bar(B, 'bone', [0.12, 1.02, -w * 0.7], [0.12, 1.02, w * 0.7], Y3, 0.12, 0.035); yield;
  if (o.lamp !== false) { B.loft('metal', rail([1.05, 1.09, 1.11].map((y) => [0.14, y, 0]), X3), ringSec(B.n(7, 5)), (t, i) => [0.085, 0.085, 0.05][i], {}); B.loft('resin', rail([1.1, 1.14, 1.27, 1.33].map((y) => [0.14, y, 0]), X3), SEC.rod4, (t, i) => [0.045, 0.06, 0.055, 0.02][i], { cap: 2, gi: 0.95, col: o.col || [1, 0.72, 0.36] }); B.disc([0.2, 1.22, 0], Z3, Y3, 0.5, 0.5, o.col || [1, 0.72, 0.36], 0.4); }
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
// linenfold: a cloth of cartilage hung in soft upright pleats between two rails, its hem falling in points
const bayLinen = (o = {}) => function* (B, K) {
  const w = K.w + 0.02, n = K.low ? 3 : 5, m = K.low ? 3 : 6, X = [[-w, 0]], N = n * m; for (let j = 0; j <= N; j++) { const v = j / m * TAU, c = 0.5 + 0.5 * Math.cos(v); X.push([(j / N * 2 - 1) * w * 0.98, 0.24 + 0.62 * c ** 0.8, 0.4 + 0.6 * c]); } X.push([w, 0]);
  relief(B, o.mat || 'cart', [0.42, 0.56, 1.2, K.H * 0.62, K.H - 0.32, K.H - 0.12], X, [0.35, 1, 0.92, 0.8, 0.86, 0.4], { gi: 0.15 }); yield;
  skirt(B, K, o.rail || 'cart', null); for (const [y, r] of [[0.42, 0.045], [K.H - 0.12, 0.06], [K.H + 0.08, 0.1]]) B.loft(o.rail || 'cart', rail([[0.12, y, -w - 0.06], [0.12, y, w + 0.06]], Y3), [[-1, -0.6], [-1, 0.6], [-0.3, 1], [1, 1], [1, -1], [-0.3, -1]], [0.115 + r * 0.4, r], {});
};
// one broad smooth shell, light along its rim
const bayShell = (name = 'cart', o = {}) => function* (B, K) {
  const w = K.w + 0.06, n = B.n(8, 5), X = []; for (let j = 0; j <= n; j++) { const t = j / n * 2 - 1; X.push([t * w, 0.12 + 0.88 * Math.sqrt(Math.max(0, 1 - t * t)) ** 1.4]); }
  relief(B, name, [0.02, 0.2, 0.7, 1.5, K.H - 0.4, K.H, K.top], X, [0.5, 0.9, 1, 0.8, 0.85, 0.6, 0.15], { gi: 0.25 });
  if (o.seam) for (const e of [-1, 1]) B.loft('glow', rail([[0.03, 0.3, e * (w + 0.02)], [0.03, K.H, e * (w + 0.02)]], X3), SEC.rod3, 0.014, { gi: 0.4, col: o.seam });
};

// ================================================================================================= arches: one at s = 0, along a line L from the low wall to the high one
const crown = (L) => rail(L, Z3), shell = (L) => rail(L, neg(Z3));      // (an arch from the low wall up; a dome's rib from its wall up: outward is n either way)
// a single rib of any section, thicker toward its feet; in parts, so a pipe on its way takes only the stretch it needs
const aRib = (B, L, name, sec, rn, rb, o = {}) => B.loft(name, crown(L), sec, (t, i) => { const f = Math.abs(2 * t - 1), k = 1 + (o.foot === undefined ? 0.35 : o.foot) * f * f, u = o.knob && i % o.knob === 0 ? 1.18 : 1; return [rn * k * u, rb * (1 + (o.flare || 0) * f * f) * u]; }, Object.assign({ split: 8 }, o));
// two slim ribs side by side, tied by bars
function aTwin(B, L, name, r, gap, o = {}) {
  const F = crown(L); for (const e of [-1, 1]) B.loft(name, rail(beside(F, 0, e * gap), Z3), o.sec || SEC.keel, (t) => [r * 1.5 * (1 + 0.4 * (2 * t - 1) ** 2), r], { split: 8, gi: o.gi });
  const n = o.ties || 9; for (let i = 0; i < n; i++) { const [p, T, N] = along(F, F.len * (i + 0.5) / n); B.loft(o.tie || name, rail([add3(add3(p, Z3, -gap), N, 0.02), add3(add3(p, Z3, gap), N, 0.02)], N), SEC.rod4, [r * 0.6, r * 0.9], {}); }
}
// a lattice girder: two chords, a zigzag between them
function aTruss(B, L, name, r, deep, o = {}) {
  const F = o.F || crown(L), up = beside(F, deep), Fu = rail(up, F.B[0]), n = o.n || 14;
  B.loft(name, F, SEC.beam, [r * 1.2, r * 1.6], { split: 8 }); B.loft(name, Fu, SEC.rod4, r * 0.95, { split: 8 });
  for (let i = 0; i < n; i++) { const a = along(F, F.len * i / n)[0], b = along(Fu, Fu.len * (i + 0.5) / n)[0], c = along(F, F.len * (i + 1) / n)[0]; B.loft(name, rail([a, b], Z3), SEC.rod3, r * 0.55, {}); B.loft(name, rail([b, c], Z3), SEC.rod3, r * 0.55, {}); }
}
// struts from an arch's back up to the vault over its haunches: at places ts of its length
function spandrel(B, h, L, name, r, ts, o = {}) {
  const F = crown(L);
  for (const t of ts) { const [p, , N] = along(F, F.len * t), q = add3(p, N, 0.1), y = h.ceil(q[0]); if (y - q[1] < 0.35) continue; B.loft(name, rail([q, [q[0], lerp(q[1], y, 0.5), 0], [q[0] + (o.lean || 0) * Math.sign(q[0] - h.um), y + 0.02, 0]], Z3), o.sec || SEC.rod4, (s) => r * (1.35 - 0.7 * Math.sin(Math.PI * s)), {}); }
}
// the corbel an arch stands on: a bracket out of the wall under its foot (drawn with the arch, for both feet) - within the wall's skin up to a head's
// height, then swelling out to carry the foot
function corbels(B, L, name, r, len, o = {}) {
  const h = o.h || B.h, y3 = h.feet + HEAD + 0.03;
  for (const e of [0, 1]) {
    const p = e ? L[L.length - 1] : L[0], w = e ? -1 : 1, f = e ? h.u1 : h.u0, k = Math.abs(p[0] - f), y0 = Math.min(p[1] - len, y3 - 0.4), y4 = Math.max(p[1], y3 + 0.08);
    const tall = y4 - y3 > 1.9 ? [[lerp(y3, y4 - 1.1, 0.5), 0.12, 0.13, 0.86 * r], [y4 - 1.1, 0.12, 0.13, 0.86 * r], [y4 - 1.02, 0.13, 0.16, 1.05 * r], [y4 - 0.9, 0.12, 0.13, 0.9 * r]] : [];       // (a shaft up the wall, a ring on it)
    const R = [[y0, 0.03, 0.04, 0.5 * r], [lerp(y0, y3, 0.55), 0.09, 0.11, 0.82 * r], [y3, 0.13, 0.145, r], ...tall, [y4, k, r, 1.15 * r], [y4 + 0.15, k, 1.08 * r, 1.2 * r], [y4 + 0.24, k, 0.8 * r, r]];
    B.loft(name, rail(R.map((q) => [f + w * q[1], q[0], 0]), Z3), o.sec || SEC.band, (t, i) => [R[i][2], R[i][3]], { cap: 2 });
  }
}
// where an arch ends over a way: a pendant of cut plates stepping in to a flat iron cap with a lamp's lens in it. p: the arch's last point, hw, hd: the top
// plate's half width across and along, len: how far it reaches down
function pendant(B, p, hw, hd, len, col, name = 'bone') {
  const R = [[0, 0.8], [0.05, 1], [0.26, 1], [0.3, 0.74], [0.42, 0.7], [0.46, 0.86], [0.64, 0.86], [0.68, 0.6], [0.8, 0.56], [0.83, 0.7], [0.93, 0.7]];
  B.loft(name, rail(R.map((q) => [p[0], p[1] - q[0] * len, p[2]]), Z3), [[1, -1, 0.8], [1, 1, 0.8], [-1, 1, 0.8], [-1, -1, 0.8]], (t, i) => [hw * R[i][1], hd * R[i][1]], { hard: () => !B.low });
  const y = p[1] - len * 0.93; B.loft('metal', rail([[p[0], y, p[2]], [p[0], y - 0.03, p[2]], [p[0], y - 0.07, p[2]]], Z3), ringSec(B.n(8, 5), 1, TAU / 16), (t, i) => [0.5, 0.5, 0.42][i] * Math.min(hw, hd), { cap: 2 });
  if (col) B.disc([p[0], y - 0.085, p[2]], X3, Z3, hw * 0.55, hw * 0.55, col, 0.8);
}
// a winding round an arch's core from a to b of its line (shares): turns of lacquered wire between two flanges
function winding(B, F, a, b, r, n, o = {}) {
  const P = [], q = (t) => along(F, F.len * t)[0], e = (b - a) * 0.03; for (let i = 0; i <= n * 2; i++) P.push(q(lerp(a, b, i / (n * 2))));
  B.loft(o.mat || 'resin', rail(P, Z3), ringSec(B.n(o.sides || 10, 6)), (t, i) => (i % 2 ? r : r * 0.86), { gi: o.gi === undefined ? 0.4 : o.gi, ao: (i) => (i % 2 ? 1 : 0.5) });
  for (const [t, s] of [[a, -1], [b, 1]]) B.loft(o.rim || 'cart', rail([q(t - s * e), q(t), q(t + s * e * 2.2), q(t + s * e * 3)], Z3), ringSec(B.n(o.sides || 10, 6)), (u, i) => r * [1.05, 1.32, 1.32, 0.7][i], {});
}
// ================================================================================================= the end walls: what a long view runs into
// a set piece on both end walls (or those of o.ends): fn* draws it as [across from the hall's middle, y the hall's height, out of the wall]
function* gables(B, h, key, fn, o = {}) {
  const P = []; for (const e of o.ends || [0, 1]) for (const du of o.us || [0]) { const s = e ? h.s1 : h.s0, w = e ? -1 : 1, u = h.um + du; if (B.solid([u, (o.y || h.feet + 4), s - w * 0.5])) P.push(mat([u, 0, s], [[w, 0, 0], Y3, [0, 0, w]])); }
  if (P.length) yield* B.module(key, P, fn, { hold: [[0, o.y || h.feet + 4, -0.5]] });
}
// a ring lying on the wall round [x, y], z out; a disc's rim cut into teeth; blades from one radius to another
const wallRing = (B, name, x, y, z, R, r, n, o = {}) => B.loft(name, rail(Array.from({ length: n + 1 }, (_, i) => { const a = (o.a0 || 0) + (o.a1 === undefined ? TAU : o.a1 - (o.a0 || 0)) * i / n; return [x + Math.cos(a) * R, y + Math.sin(a) * R, z]; }), Z3), o.sec || ringSec(B.n(o.sides || 6, 4)), o.wob ? (t, i) => (Array.isArray(r) ? r.map((q) => q * (i % 2 ? 1 : o.wob)) : r * (i % 2 ? 1 : o.wob)) : r, Object.assign({}, o));
function gearOn(B, name, x, y, z, R, teeth, th, o = {}) {
  const k = B.low ? 1 : 1, P = []; for (let i = 0; i < teeth; i++) for (const [f, r] of [[0.06, R], [0.34, R * 1.1], [0.62, R * 1.1], [0.9, R]]) { const a = (i + f) / teeth * TAU + (o.turn || 0); P.push([Math.cos(a) * r, Math.sin(a) * r]); }
  const ri = R * (o.hole || 0.74), n = P.length;
  B.skin(name, 4, n, (i, j) => { const [a, b] = P[j], q = Math.hypot(a, b), f = i === 0 || i === 3 ? ri / q : 1; return [x + a * f, y + b * f, z + (i < 2 ? th : -th) * k, i === 0 || i === 3 ? 0.55 : 1]; }, { closed: true, hard: () => !B.low, gi: 0.25 });
}
const spokesOn = (B, name, x, y, z, R0, R1, n, w, o = {}) => { for (let i = 0; i < n; i++) { const a = lerp(o.a0 || 0, o.a1 === undefined ? TAU * (n - 1) / n : o.a1, n > 1 ? i / (n - 1) : 0), c = Math.cos(a), s = Math.sin(a), g = o.len ? o.len(i, n) : 1; blade(B, name, [[x + c * R0, y + s * R0, z], [x + c * lerp(R0, R1, 0.45 * g), y + s * lerp(R0, R1, 0.45 * g), z + (o.lift || 0)], [x + c * lerp(R0, R1, g), y + s * lerp(R0, R1, g), z]], [-s, c, 0], [w * 0.8, w, w * (o.tip === undefined ? 0.5 : o.tip)], o.k || 0.5); } };

// a stern light: panes of light behind a rose of ribs in a heavy frame
function* sternLight(B, x, y, R, col, o = {}) {
  const n = B.n(28, 14), k = o.ribs || 8; wallRing(B, o.frame || 'bone', x, y, 0.2, R * 1.12, [R * 0.13, 0.24], n, { sec: SEC.slab }); wallRing(B, 'metal', x, y, 0.3, R * 0.95, 0.07, n, {}); yield;
  spokesOn(B, o.frame || 'bone', x, y, 0.3, R * 0.2, R * 1.04, k, 0.09, { a0: Math.PI / k, a1: Math.PI / k + TAU * (k - 1) / k, tip: 1.3, k: 0.9, lift: 0.1 }); wallRing(B, 'metal', x, y, 0.36, R * 0.26, 0.09, B.n(14, 8), {}); wallRing(B, 'metal', x, y, 0.26, R * 0.62, 0.045, n, {}); yield;
  B.loft('glow', rail([[x, y, 0.1], [x, y, 0.14]], X3), ringSec(B.n(16, 9)), R * 0.94, { cap: 2, gi: o.k || 0.34, col }); B.disc([x, y, 0.5], X3, Y3, R * 2.1, R * 2.1, col, 0.3); if (!B.low) for (const t of [-0.5, 0, 0.5]) B.disc([x + t * R, y, 0.5], X3, [0, -0.36, 0.93], R * 0.5, 5.5, col, 0.13, 0.5, 1);
}
// a great wheel on the wall, a pinion at either side of it, light behind their spokes
function* wheelwork(B, x, y, R, col, o = {}) {
  const T = B.low ? 14 : 24, r = R * 0.42, t2 = Math.round(T * 0.42); B.disc([x, y, 0.06], X3, Y3, R * 1.15, R * 1.15, col, 0.62);
  gearOn(B, 'metal', x, y, 0.42, R, T, 0.13, { hole: 0.76 }); spokesOn(B, 'metal', x, y, 0.42, R * 0.12, R * 0.8, 6, R * 0.09, { tip: 1.25, k: 0.8 }); yield;
  B.loft('bone', rail([[x, y, 0.05], [x, y, 0.5], [x, y, 0.56], [x, y, 0.72], [x, y, 0.74]], X3), ringSec(B.n(12, 7)), (t, i) => [0.3, 0.3, 0.24, 0.22, 0.1][i] * R * 0.75, { cap: 2 });
  for (const e of o.sides || [-1, 1]) { const a = o.lean === undefined ? -0.35 : o.lean, u = x + e * Math.cos(a) * (R + r) * 1.06, v = y + Math.sin(a) * (R + r) * 1.06; gearOn(B, 'metal', u, v, 0.42, r, t2, 0.13, { hole: 0.5, turn: 0.2 }); spokesOn(B, 'metal', u, v, 0.42, r * 0.1, r * 0.55, 4, r * 0.16, { tip: 1 }); B.loft('bone', rail([[u, v, 0.02], [u, v, 0.56], [u, v, 0.62]], X3), ringSec(B.n(9, 6)), (t, i) => [0.32, 0.3, 0.14][i] * r, { cap: 2 }); yield; }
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
  let n = 0; if (style === 'bone') kits(B, 'small');
  for (const g of G.values()) {
    const L = [], put = { rnd: B.rnd, put: (k, m, o) => L.push([k, m, o]) }; yield* B.module('door' + n++, g.at, function* () { yield* portal(B, g.w, g.H, g.room, style, col, put); });
    for (const M of g.at) { const e = M.elements; for (const [k, m, o] of L) { const v = o.n; B.put(k, M.clone().multiply(m), Object.assign({}, o, { n: [e[0] * v[0] + e[4] * v[1] + e[8] * v[2], e[1] * v[0] + e[5] * v[1] + e[9] * v[2], e[2] * v[0] + e[6] * v[1] + e[10] * v[2]] })); } yield; }
  }
}
// (bones: who takes its vertebrae - the builder, or a list of them)
function* portal(B, w, H, room, style, col, bones = B) {
  const low = B.low, j = w + 0.36, bone = style === 'bone', rise = clamp(Math.min(room - 0.75, w * 0.75 + 0.5), 0, 2.6), yA = H + 0.42, big = w > 1.8 ? 1.28 : 1.08, step = low ? 0.58 : w > 2.8 ? 0.5 : w > 1.8 ? 0.42 : 0.35;        // (a wider door: bigger bones, fewer)
  const name = style === 'iron' ? 'metal' : style === 'cart' ? 'cart' : 'bone';
  for (const e of [-1, 1]) {
    if (bone) {
      spine(bones, 'small', rail([[0.09, 0.34, e * j], [0.09, H * 0.5, e * j], [0.09, H + 0.16, e * j]], Z3), { pitch: step, scale: Math.min(big, 1.2) });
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
        spine(bones, 'small', rail(F[e], e ? neg(X3) : X3), { pitch: step, scale: (t) => (1.16 - 0.2 * t) * big });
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

// ================================================================================================= round halls: frame [x, y, z] from the middle, pieces drawn at bearing 0 (+x)
// the bearings its ribs stand at: its own bone strips, or n of them evenly where the shell has none to follow
function bearings(h, n) { const a = h.bays.map((b) => b.a); return a.length >= 6 && a.length <= 20 ? a : Array.from({ length: n }, (_, i) => (i + 0.5) / n * TAU); }
const turned = (a) => mat([0, 0, 0], [0, -a, 0]);
// the line of a dome's rib at bearing 0, from its foot on the wall (y metres over the floor) to the ring at radius r1 under the crown; clear of the shell's steps at every
// bearing of `at`. Out: points [x, y, 0], x the radius
function domeLine(B, h, at, o = {}) {
  const { y = 3.3, r1 = 1.2, top = 0.55, side = 0.35, e = 2.4, n = 20, clear = 0.25 } = o, c = h.cells, T = h.topMid !== undefined && h.round ? topOver(h, 0, 0) : h.top, y0 = springing(h, y, T - top);
  const wall = Math.min(...at.map((a) => { let r = 2; while (r < h.r + 3 && !c.solid(Math.floor(h.c[0] + Math.cos(a) * r), h.feet + 4, Math.floor(h.c[1] + Math.sin(a) * r))) r += 0.1; return r < h.r + 2.9 ? r : h.r; }));
  const R = Math.max(r1 + 1, wall - side), yT = T - top;
  for (let E = e; ; E -= 0.12) {
    const P = []; let ok = true;
    for (let i = 0; i <= 60; i++) {
      const t = i / 60 * Math.PI / 2, x = r1 + (R - r1) * Math.cos(t) ** (2 / E), yy = y0 + (yT - y0) * Math.sin(t) ** (2 / E); P.push([x, yy, 0]);
      for (const a of at) { const q = topOver(h, Math.cos(a) * x, Math.sin(a) * x); if (q === q && q - yy < clear) { ok = false; break; } }
    }
    if (ok || E < 1.4) return even(P, n);
  }
}
// (over a place where nothing is open: d)
const lid = (h, x, z, d) => { const q = topOver(h, x, z); return q === q ? q : d; };
const topOver = (h, x, z) => h.cells.top(Math.floor(h.c[0] + x), Math.floor(h.c[1] + z), h.box[4], h.feet + 2);
// the wall's faces round a hall (or any room), one a cell: their places for pieces one metre wide drawn as a wall's
function faces(B, h, o = {}) {
  const c = h.cells, b = h.box, P = [], y = h.feet;
  for (let x = b[0]; x <= b[3]; x++) for (let z = b[2]; z <= b[5]; z++) {
    if (!c.open(x, y, z) || !c.open(x, y + 1, z)) continue;
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      if (![0, 1, 2].every((k) => c.solid(x + dx, y + k, z + dz))) continue;
      const q = B.own([x + 0.5 + dx * 0.5, y, z + 0.5 + dz * 0.5]), n = [-dx, 0, -dz], N = h.round ? n : [n[0] * h.V[0] + n[2] * h.V[2], 0, n[0] * h.S[0] + n[2] * h.S[2]];
      P.push(mat(q, [N, Y3, cross(N, Y3)]));
    }
  }
  return P;
}
// how each rib of a dome meets its wall: [bearing, the height it begins at (over a doorway: over its head), the wall's radius there, one a head lower] or none
function landings(B, h, at, L) {
  const xAt = (y) => { const q = L.find((p) => p[1] >= y); return q ? q[0] : L[L.length - 1][0]; }, y0 = L[0][1], top = L[L.length - 1][1] - 0.5;
  const wall = (a, y) => { const c = Math.cos(a), s = Math.sin(a), x = xAt(y); for (let r = x - 0.2; r < x + 1.9; r += 0.1) if (B.solid([c * r, y, s * r])) return r; return NaN; };
  return at.map((a) => { for (let y = y0; y < top; y += 0.5) { const r = wall(a, y + 0.1); if (r === r && wall(a, y + 0.7) === wall(a, y + 0.7)) return { a, y, r, r0: wall(a, y - 0.55) || r, x: xAt(y) }; } return { a, y: NaN }; });
}
// a dome's ribs: fn* draws one at bearing 0 along L; o.foot: [material, half depth, half width] of the bracket under each
function* ribs(B, h, key, at, L, fn, o = {}) {
  const A = landings(B, h, at, L), [name, rn, rb, sec] = o.foot || ['bone', 0.2, 0.3];
  yield* B.module(key, A.filter((q) => q.y === q.y).map((q) => { const m = q.m = turned(q.a); if (q.y > L[0][1] + 0.1) m.cut = [-1e9, q.y - 0.05, -1e9]; if (h.ways && h.ways.length) m.hoops = hoops(B, h, name, L, m, crossings(B, h, 0, q.a)); return m; }), fn);
  yield* holders(B, h, A.filter((q) => q.y === q.y && !q.m.lost).map((q) => ({ a: q.a, y: (r) => heightAt(L, r) })), name);
  for (const q of A) {
    if (q.y !== q.y || (q.m.lost && q.m.lost[0])) continue; const c = Math.cos(q.a), s = Math.sin(q.a), yl = Math.max(q.y - 0.5, h.feet + HEAD + 0.03 + rn * 0.5), w = Math.max(q.r, q.x) + 0.06, R = [[w, yl, 0.5, 0.6], [lerp(w, q.x, 0.45), yl + 0.04, 0.7, 0.8], [q.x + 0.05, lerp(yl, q.y, 0.7) + 0.06, 1.1, 1.05], [q.x, q.y + 0.2, 1.2, 1.15], [q.x - 0.03, q.y + 0.36, 0.9, 1.0]];
    B.loft(name, rail(R.map((p) => [c * p[0], p[1], s * p[0]]), [-s, 0, c]), sec || SEC.band, (t, i) => [R[i][2] * rn, R[i][3] * rb], { cap: 3 }); yield;
  }
  return A;
}
// a ring about the middle: radius r, height y
const ringLine = (r, y, n) => Array.from({ length: n + 1 }, (_, i) => [Math.cos(i / n * TAU) * r, y, Math.sin(i / n * TAU) * r]);
const ring = (B, name, r, y, sec, rad, o = {}) => B.loft(name, rail(ringLine(r, y, o.n || B.n(36, 16)), Y3), sec, rad, Object.assign({ split: 8 }, o));
// the wall of a round hall, face by face: fn* draws a piece one metre wide
function* drum(B, h, key, fn, o = {}) { const F = faces(B, h).filter((m, i) => !o.pick || o.pick(m, i)), n = Array.isArray(fn) ? fn : [fn]; for (let j = 0; j < n.length; j++) yield* B.module(key + j, F.filter((m, i) => i % n.length === j), n[j], { hold: HOLD }); }
// ---- the Root Hall: a crown of roots breaks through the vault and climbs down every rib to the floor
function* rootHall(B, h) {
  const C = [1, 0.34, 0.05], at = bearings(h, 12), L = domeLine(B, h, at, { y: 3.1, r1: 0.9, top: 0.7, e: 2.5 }), F = crown(L); kits(B, 'knuckle', 'stud', 'band');
  B.lamp([0, topOver(h, 0, 0) - 1.6, 0], 5, 0.7); yield;
  yield* ribs(B, h, 'rib', at, L, function* () { B.loft('chitin', F, SEC.rib, (t, i) => [0.17 * (1.3 - 0.5 * t) * (i % 3 ? 1 : 1.2), 0.24 * (1.25 - 0.5 * t)], { split: 5 }); yield; for (let k = 0; k < (B.low ? 1 : 3); k++) { wound(B, F, k === 1 ? 'sinew' : 'chitin', 0.25, 0.13 - 0.03 * k, 1.6 + 0.5 * k, k * 2.2, [0, 1], { split: 5 }); yield; } wound(B, F, 'glow', 0.23, 0.02, 1.6, 1.1, [0.02, 0.9], { gi: 0.6, col: C, split: 5 }); yield; });
  // the crown: great limbs from one knot, each forking toward two ribs
  const yT = topOver(h, 0, 0), R = seeded(5), n = B.low ? 7 : 11;
  for (let i = 0; i < n; i++) {
    const a = (i + R() * 0.5) / n * TAU, c = Math.cos(a), s = Math.sin(a), r = 2.6 + R() * 2.2, y1 = Math.min(lid(h, c * r, s * r, yT - 1) - 0.35, yT - 1.1), P = curve([[c * 0.1, yT - 0.05, s * 0.1], [c * 0.55, yT - 0.75 - R() * 0.3, s * 0.55], [c * r * 0.55, lerp(yT - 0.9, y1, 0.5) - 0.25, s * r * 0.55], [c * r, y1, s * r], [Math.cos(a + 0.12) * (r + 1.1), lid(h, c * (r + 1.1), s * (r + 1.1), y1 + 0.3) - 0.12, Math.sin(a + 0.12) * (r + 1.1)]], B.n(16, 9));
    B.rope(i % 4 === 3 ? 'sinew' : 'chitin', P, (t, k) => 0.3 * (1 - 0.72 * t) * (1 + 0.13 * Math.sin(k * 2.1 + i)), { radial: B.n(8, 5), gi: 0.5, split: 4 });
    if (!B.low) for (const e of [-1, 1]) { const p = P[7], q = [Math.cos(a + e * 0.5) * (r + 0.6), 0, Math.sin(a + e * 0.5) * (r + 0.6)]; q[1] = topOver(h, q[0], q[2]) - 0.15; if (q[1] === q[1]) B.rope('chitin', curve([p, mid3(p, q, 0.5).map((v, j) => (j === 1 ? v + 0.18 : v)), q], 6), (t) => 0.13 * (1 - 0.6 * t), { radial: 5, gi: 0.6 }); }
    B.loft('glow', rail(part(P, 0, 0.75).map((q) => [q[0], q[1] - 0.02, q[2]])), SEC.rod3, (t) => 0.32 * (1 - 0.6 * t) * 0.9 * (0.1 + 0.02 * Math.sin(t * 20)), { gi: 0.5, col: C });
    yield;
  }
  boss(B, 'knuckle', [0, yT - 1.0, 0], neg(Y3), 0.55); B.halo([0, yT - 1.5, 0], 2.4, C, 0.3); B.halo([0, yT - 1.1, 0], 1.0, C, 0.35);
  yield* drum(B, h, 'wall', [function* () { yield* bayRoots({ col: C })(B, { h, low: B.low, H: 2.95, top: 3.4, w: 0.32, pitch: 1 }); }, function* () { halfRound(B, 'flesh', 0, [[0, 0.24], [0.4, 0.26], [1.6, 0.2], [2.8, 0.25], [3.3, 0.16]], B.n(6, 4), { gi: 0.3 }); for (const e of [-1, 1]) halfRound(B, 'chitin', e * 0.36, [[0, 0.13], [1.5, 0.1], [3.3, 0.13]], 4, { gi: 0.4 }); yield; }]);
  yield* roundPortals(B, h, 'bone', C);
}
// ---- the Cognition Vault: the inside of a great instrument - thin sounding ribs, ranks of pipes round the wall, chimes under the boss
function* cognitionVault(B, h) {
  const C = [0.62, 0.36, 1], at = Array.from({ length: 16 }, (_, i) => (i + 0.5) / 16 * TAU), L = domeLine(B, h, at, { y: 3.2, r1: 1.05, top: 0.6, e: 2.3 }), F = crown(L), yT = topOver(h, 0, 0); kits(B, 'knuckle', 'stud', 'band');
  B.lamp([0, yT - 2.2, 0], 4.5, 0.8); yield;
  yield* ribs(B, h, 'rib', at, L, function* () { B.loft('bone', F, SEC.slab, (t) => [0.3 * (0.5 + 0.7 * Math.sin(Math.PI * clamp(t + 0.12))), 0.05], { split: 4 }); B.loft('metal', rail(beside(F, 0.2), Z3), SEC.rod4, 0.05, { split: 4, gi: 0.6 }); yield; });
  ring(B, 'bone', 1.15, yT - 0.72, SEC.rib, [0.2, 0.16]); ring(B, 'metal', 1.42, yT - 0.62, ringSec(6), 0.07, { gi: 0.6 }); ring(B, 'bone', 3.1, heightAt(L, 3.1) - 0.02, SEC.rod4, [0.07, 0.1]); yield;
  // the chimes: tubes of every length hung from the boss, none lower than a tall man's reach
  const m = B.low ? 6 : 13; for (let i = 0; i < m; i++) { const a = i * 2.399, r = 0.16 + 0.8 * Math.sqrt(i / m), x = Math.cos(a) * r, z = Math.sin(a) * r, l = Math.min(yT - h.feet - 3.5, 2.6 - 1.7 * (r / 1.0) + 0.3 * ((i * 7) % 4) / 3); B.loft('metal', rail([[x, yT - 0.35, z], [x, yT - 0.7, z], [x, yT - 0.75, z], [x, yT - 0.4 - l, z]], X3), ringSec(B.n(8, 5)), (t, k) => [0.012, 0.012, 0.062, 0.062][k], { gi: 0.4 }); if (i % 3 === 0) B.loft('glow', rail([[x, yT - 0.4 - l, z], [x, yT - 0.43 - l, z]], X3), ringSec(5), 0.05, { cap: 2, gi: 0.6, col: C }); if (i % 3 === 2) yield; }
  B.loft('bone', rail([[0, yT + 0.02, 0], [0, yT - 0.22, 0], [0, yT - 0.4, 0], [0, yT - 0.46, 0]], X3), ringSec(B.n(16, 9)), (t, i) => [1.25, 1.1, 0.7, 0.2][i], { cap: 2 }); B.halo([0, yT - 1.6, 0], 1.7, C, 0.3); yield;
  // the wall: ranks of pipes, stepped like an organ's front, up to the springing of the ribs
  const rank = (lift) => function* () { const n = B.low ? 3 : 5; relief(B, 'bone', [0, 0.42, 0.5, 0.56], [[-0.5, 0.5], [-0.5, 1], [0.5, 1], [0.5, 0.5]], [1, 1, 0.8, 0.5]); for (let i = 0; i < n; i++) { const d = (i - (n - 1) / 2) / n * 0.98, r = 0.44 / n * (1 + 0.2 * ((i + lift) % 2)), y1 = 2.55 + 0.9 * Math.abs(Math.sin((i + lift * 1.7) * 1.1)) + 0.4 * lift; B.loft('metal', rail([[0.13, 0.5, d], [0.13, 0.74, d], [0.13, 0.86, d], [0.13, y1, d], [0.13, y1 + 0.06, d]], Z3), ringSec(B.n(8, 5)), (t, k) => [r * 0.35, r * 0.6, r, r, r * 1.12][k], { gi: 0.35 }); } yield; bar(B, 'bone', [0.24, 1.9, -0.5], [0.24, 1.9, 0.5], Y3, 0.02, 0.07); };
  yield* drum(B, h, 'pipes', [rank(0), rank(1), rank(2)]);
  yield* roundPortals(B, h, 'bone', C);
}
// a round hall's doorways (its walls' own faces, square to the way through)
function* roundPortals(B, h, style, col) {
  let i = 0; for (const d of h.doors) {
    const n = neg(d.O), q = B.own([d.at[0], h.feet, d.at[2]]), M = mat(q, [n, Y3, cross(n, Y3)]), up = B.above([q[0] + n[0] * 0.5, h.feet + 1, q[2] + n[2] * 0.5]) - h.feet, H = Math.min(d.y1 - h.feet, up - 0.62);
    if (H >= 2 && d.w < 7) yield* B.module('door' + i++, [M], function* () { yield* portal(B, d.w / 2, H, up - H, style, col); });
  }
}

// ================================================================================================= deck 1
// ---- the Flight Works: an airship's shed - radial girders to a hoist ring, chains and hooks, hull ribs up the wall
function* flightWorks(B, h) {
  const C = [0.62, 0.86, 1], n = 12, at = Array.from({ length: n }, (_, i) => (i + 0.5) / n * TAU), L = domeLine(B, h, at, { y: 3.4, r1: 2.6, top: 1.0, e: 2.5, clear: 0.75 }), F = shell(L); kits(B, 'stud', 'band', 'knuckle');
  for (let i = 0; i < n; i += 2) { const a = at[i], r = L[Math.round(L.length * 0.55)]; B.lamp([Math.cos(a) * r[0], r[1] - 0.6, Math.sin(a) * r[0]], 4, 0.6); } yield;
  yield* ribs(B, h, 'girder', at, L, function* () { const m = 9, U = beside(F, 0.5); aTruss(B, L, 'metal', 0.105, 0.5, { n: m, F }); yield; if (!B.low) for (let i = 0; i <= m; i++) { const [p, , N] = along(F, F.len * i / m); for (const e of [-1, 1]) boss(B, 'stud', add3(add3(p, N, 0.04), Z3, e * 0.17), [0, 0, e], 0.13); } yield; }, { foot: ['metal', 0.22, 0.2, SEC.beam] });
  const y1 = L[L.length - 1][1]; ring(B, 'metal', 2.6, y1, SEC.beam, [0.2, 0.24]); ring(B, 'metal', 2.6, y1 + 0.5, SEC.rod4, 0.09); const rh = L[Math.round(L.length * 0.42)]; ring(B, 'metal', rh[0], rh[1] - 0.24, SEC.beam, [0.12, 0.13]); yield;
  // rods crossed between the girders
  for (let i = 0; i < n; i++) { const a = at[i], b = at[(i + 1) % n], p = (k, t, q = 0.3) => { const [v, , N] = along(F, F.len * t); return [Math.cos(k) * (v[0] + N[0] * q), v[1] + N[1] * q, Math.sin(k) * (v[0] + N[0] * q)]; }; for (const [t0, t1] of B.low ? [[0.42, 0.86]] : [[0.08, 0.44], [0.44, 0.9]]) for (const [x, y] of [[a, b], [b, a]]) B.loft('metal', rail(hang(p(x, t0), p(y, t1), -0.06, 3)), SEC.rod3, 0.022, { gi: 0.4 }); yield; }
  // the hoists: trolleys on the inner rail, chains and hooks of different lengths
  B.kit('hook', 'metal', () => sketch((b, k) => { b.loft(k, rail([[0, 0, 0], [0, -0.1, 0], [0, -0.24, 0], [0, -0.3, 0]], X3), ringSec(7), (t, i) => [0.05, 0.13, 0.13, 0.05][i]); b.loft(k, rail(curve([[0, -0.28, 0], [0.02, -0.42, 0], [0.16, -0.56, 0], [0.13, -0.76, 0], [-0.05, -0.8, 0], [-0.16, -0.64, 0]], 9), Z3), SEC.rod4, (t) => 0.055 * (1 - 0.6 * t)); }));
  for (let i = 0; i < (B.low ? 4 : 9); i++) {
    const a = at[i % n] + TAU / n / 2 + (i > 5 ? 0.3 : 0), x = Math.cos(a) * rh[0], z = Math.sin(a) * rh[0], y0 = rh[1] - 0.3, l = Math.min(y0 - h.feet - 4.0, 0.6 + 1.7 * B.rnd()); if (l < 0.3) continue;
    B.loft('metal', rail([[x - 0.16, y0 - 0.05, z], [x + 0.16, y0 - 0.05, z]], Y3), SEC.slab, [0.1, 0.12], { cap: 3 });
    B.loft('metal', rail(Array.from({ length: 2 * Math.round(l / 0.12) + 1 }, (_, k, q) => [x, y0 - 0.1 - l * k / (2 * Math.round(l / 0.12)), z]), X3), (k) => (k % 4 < 2 ? [[1, 0], [0, 0.35], [-1, 0], [0, -0.35]] : [[0.35, 0], [0, 1], [-0.35, 0], [0, -1]]), 0.045, {}); B.put('hook', mat([x, y0 - 0.1 - l, z], [0, i * 1.3, 0]), {}); yield;
  }
  // cold floods under the ring
  for (let i = 0; i < n; i += 2) { const a = at[i], r = L[Math.round(L.length * 0.55)], p = [Math.cos(a) * r[0], r[1] - 0.12, Math.sin(a) * r[0]]; B.loft('metal', rail([[p[0], p[1], p[2]], [p[0], p[1] - 0.14, p[2]], [p[0], p[1] - 0.34, p[2]]], X3), ringSec(B.n(8, 5)), (t, k) => [0.08, 0.14, 0.26][k], {}); B.loft('glow', rail([[p[0], p[1] - 0.31, p[2]], [p[0], p[1] - 0.33, p[2]]], X3), ringSec(7), 0.22, { cap: 2, gi: 0.8, col: C }); B.halo([p[0], p[1] - 0.4, p[2]], 1.1, C, 0.3); if (!B.low) B.shaft([p[0], p[1] - 0.4, p[2]], 1.6, 4.4, C, 0.1); yield; }
  yield* drum(B, h, 'hull', [function* () { yield* plate1(B); }, function* () { yield* plate1(B, 1); }]);
  yield* roundPortals(B, h, 'iron', C);
}
// a riveted plate one metre wide with a hull rib on it
function* plate1(B, alt = 0) { relief(B, 'metal', [0, 0.28, 0.32, 1.5, 1.54, 2.86, 2.92], [[-0.5, 0.2], [-0.48, 0.5], [0.48, 0.5], [0.5, 0.2]], [1, 1, 0.55, 0.55, 0.9, 0.55, 1.1], { hard: () => !B.low, gi: 0.15 }); B.loft('metal', rail([[0.13, 0.02, 0], [0.13, 1.6, 0], [0.13, 2.95, 0]], Z3), SEC.beam, [0.13, 0.1], {}); if (!B.low) for (const y of alt ? [0.5, 1.1, 1.75, 2.3] : [0.7, 1.3, 2.0, 2.6]) for (const d of [-0.36, 0.36]) boss(B, 'stud', [0.08, y, d], X3, 0.04); yield; }

// ---- the Atelier: a cabinet-maker's hall in bone - squared, moulded ribs, a coffered vault with a rosette in every field, walls of drawers
function* atelier(B, h) {
  const L = archLine(h, { y: 3.7, top: 0.5, e: 3.4 }), C = [1, 0.78, 0.4], F = crown(L), lp = lampLight(B, h, { kind: 'shade', drop: 1.7, reach: 4.4, k: 0.9 }); kits(B, 'stud', 'knuckle', 'band');
  yield* arches(B, h, 'arch', L, function* () { aRib(B, L, 'bone', SEC.slab, 0.2, 0.26, { foot: 0.15, hard: () => !B.low }); B.loft('bone', rail(beside(F, -0.22), Z3), SEC.rod4, [0.07, 0.12], { split: 8 }); corbels(B, L, 'bone', 0.26, 0.85, { sec: SEC.slab }); yield; }, { foot: ['bone', 0.24, 0.3] });
  const ts = [0.1, 0.23, 0.36, 0.5, 0.64, 0.77, 0.9];
  yield* between(B, h, 'coffer', function* () {
    for (const t of ts) { const [p, , N] = along(F, F.len * t); B.loft('bone', rail([[p[0], p[1], 0.2], [p[0], p[1], h.pitch - 0.2]], N), SEC.slab, [0.13, 0.13], { hard: () => !B.low }); } yield;
    for (let i = 0; i + 1 < ts.length; i++) {
      const [p, , N] = along(F, F.len * (ts[i] + ts[i + 1]) / 2), [q0] = along(F, F.len * ts[i]), [q1] = along(F, F.len * ts[i + 1]), z0 = 0.26, z1 = h.pitch - 0.26;
      for (const [za, zb] of B.low ? [[z0, z1]] : [[z0, h.pitch / 2 - 0.07], [h.pitch / 2 + 0.07, z1]]) { B.skin('chitin', 4, 4, (a, b) => { const v = [0.06, 0.2, 0.8, 0.94][b], z = lerp(za, zb, [0, 0.12, 0.88, 1][a]), e = a === 0 || a === 3 || b === 0 || b === 3, k = e ? 0.12 : 0.3, m = mid3(q0, q1, v); return [m[0] + N[0] * k, m[1] + N[1] * k, z, e ? 1 : 0.6]; }, { gi: 0.35 }); if (!B.low) boss(B, 'knuckle', [p[0] + N[0] * 0.24, p[1] + N[1] * 0.24, (za + zb) / 2], neg(N), 0.15); }
      if (!B.low) B.loft('bone', rail([add3([q0[0], q0[1], h.pitch / 2], N, 0.04), add3([q1[0], q1[1], h.pitch / 2], N, 0.04)], N), SEC.slab, [0.08, 0.08], {});
      yield;
    }
  });
  yield* hangLamps(B, h, lp, { kind: 'shade', col: C, metal: 'bone', shaft: 3.6, beam: 0.08 }); yield* portals(B, h, 'wood', C); yield* corners(B, h, 'bone'); yield* walls(B, h, { pil: pilFlute(), bays: [bayDrawers(4), bayDrawers(3, [0.6, 0.5, 0.5, 0.36, 0.36])], turn: 1 });
}
// ---- the Vault Hall: an ossuary's shelves of long bones (never a skull); it is so low that everything lies in the wall's own skin
function* vaultHall(B, h) { kits(B, 'stud', 'knuckle'); yield* walls(B, h, { H: 1.95, over: 0.02, every: 1, bays: [bayBones({ H: 1.95, shelves: 3 })], pil: function* (b, K) { relief(b, 'bone', [0, 0.2, 0.26, 1.7, 1.76, 1.97], [[-0.45, 0], [-0.4, 0.8], [0.4, 0.8], [0.45, 0]], [1, 1, 0.6, 0.6, 1, 1]); yield; } }); }

// ---- the Intake: the inside of a windpipe - rings of cartilage from floor to floor, dark membrane between, the capsule line hung from them
function* intake(B, h) {
  const C = [0.86, 1, 0.3], f = h.feet, top = archLine(h, { y: 3.4, top: 0.42, side: 0.16, e: 2.4, n: 21 }), L = [[h.u0 + 0.15, f + 0.02, 0], [h.u0 + 0.15, f + 1, 0], [h.u0 + 0.15, f + 2, 0], [h.u0 + 0.15, f + 2.95, 0], ...top, [h.u1 - 0.15, f + 2.95, 0], [h.u1 - 0.15, f + 2, 0], [h.u1 - 0.15, f + 1, 0], [h.u1 - 0.15, f + 0.02, 0]], F = crown(L), lp = lampLight(B, h, { kind: 'drum', drop: 0.7, reach: 4 }); kits(B, 'knuckle', 'band', 'stud');
  // three rings a bay, their edges rolled, each a little different
  const n = Math.round(h.len / 1.34), at = Array.from({ length: n }, (_, i) => byS(h.s0 + (i + 0.5) * h.len / n)), g = h.len / n;
  const one = (w, k) => function* () { B.loft('cart', F, SEC.band, (t, i) => { const up = smooth(f + 2.8, f + 4.2, L[i][1]); return [0.13 + 0.09 * up, (w + 0.04 * Math.sin(i * k)) * (1 + 0.15 * up)]; }, { split: 9 }); yield; for (const e of [-1, 1]) B.loft('cart', rail(beside(F, -0.05, e * w * 0.86), Z3), SEC.rod4, (t, i) => 0.065 + 0.03 * smooth(f + 2.8, f + 4.2, L[i][1]), { split: 9 }); yield; };
  yield* B.module('ringa', at.filter((m, i) => i % 2 === 0), one(0.4, 0.9)); yield* B.module('ringb', at.filter((m, i) => i % 2 === 1), one(0.34, 1.7));
  yield* B.module('skin', at.slice(0, -1).map((m) => m.clone()), function* () { B.skin('flesh', 3, L.length, (i, j) => { const z = 0.25 + (g - 0.5) * i / 2, up = smooth(f + 2.8, f + 4.2, L[j][1]), k = 0.1 + 0.14 * up + (i === 1 ? -0.05 : 0.06); return [L[j][0] + F.N[j][0] * k, L[j][1] + F.N[j][1] * k, z, i === 1 ? 0.8 : 0.35]; }, { gi: 0.35 }); yield; });
  // the capsule line's hangers: from the nearest ring's crown down to a saddle over the line
  for (const run of h.runs.filter((r) => r.type === 'trachea')) for (let i = 2; i < run.p.length - 2; i += 4) { const q = B.own(run.p[i]); if (q[0] < h.u0 + 1 || q[0] > h.u1 - 1 || q[2] < h.s0 + 0.5 || q[2] > h.s1 - 0.5) continue; const y = heightAt(top, q[0]) + 0.1, y0 = q[1] + 1.42; if (y - y0 < 0.25) continue; for (const e of [-1, 1]) B.loft('metal', rail([[q[0] + e * 0.55, y, q[2]], [q[0] + e * 0.4, lerp(y, y0, 0.6), q[2]], [q[0], y0 + 0.02, q[2]]], Z3), SEC.rod4, [0.05, 0.08], {}); yield; }
  yield* hangLamps(B, h, lp, { kind: 'drum', col: C }); yield* portals(B, h, 'cart', C);
  yield* walls(B, h, { sides: ['s0', 's1'], pil: pilCart(0.42), bays: [bayDucts(3), bayVents(9)] });
}

// ---- the Lavage Lane: the bath path's colonnade carries on in the vault - slim ribs leap from pillar to pillar and out to the walls; warm air through louvres
function* lavageLane(B, h) {
  const C = [1, 0.8, 0.56], f = h.feet, T = h.topMid, lp = lampLight(B, h, { kind: 'shade', drop: 0.5, reach: 3 }); kits(B, 'knuckle', 'band', 'stud');
  // the pillars that are there: columns of bone standing free in the hall
  const P = []; for (let s = h.s0; s < h.s1; s++) for (const u of [h.u0 + 1, h.u1 - 2]) if (h.cell(u, f + 1, s) === CLS.BONE && h.cell(u, f + 2, s) === CLS.BONE && h.isOpen(u, f + 1, s - 1) !== h.isSolid(u, f + 1, s - 1)) { let y = f + 1; while (h.isSolid(u, y, s) && y < h.top) y++; P.push([u + 0.5, y, s + 0.5]); }
  const side = (u) => P.filter((p) => Math.abs(p[0] - u) < 0.6).sort((a, b) => a[2] - b[2]);
  yield* B.module('cap', P.map((p) => mat([p[0], 0, p[2]])), function* () { const y = f + 3.02; B.loft('bone', rail([y, y + 0.1, y + 0.24, y + 0.34, y + 0.46].map((k) => [0, k, 0]), X3), ringSec(4, 1, TAU / 8), (t, i) => [0.74, 0.86, 0.8, 0.92, 0.74][i], { hard: () => true }); yield; });
  for (const u of [h.u0 + 1.5, h.u1 - 1.5]) {
    const S = side(u); for (let i = 0; i < S.length; i++) {
      const p = S[i], q = S[i + 1], y0 = f + 3.45, e = u < h.um ? 1 : -1;
      if (q && q[2] - p[2] < 3.2) { const m = (p[2] + q[2]) / 2, a = (q[2] - p[2]) / 2 - 0.42, A = Array.from({ length: 11 }, (_, k) => { const t = k / 10 * Math.PI; return [u - e * 0.1, y0 + Math.min(1.35, T - y0 - 0.5) * Math.sin(t) ** 0.8, m - a * Math.cos(t)]; }); B.loft('bone', rail(A, neg(X3)), SEC.keel, [0.12, 0.1], {}); }
      yield;
    }
  }
  const row = side(h.u0 + 1.5).map((p) => p[2]);
  yield* B.module('leap', row.map(byS), function* () {
    // over the path, pointed; out to the walls, half arches; a boss at the crown
    const A = archLine(h, { y: 3.5, top: 0.4, u0: h.u0 + 1.5, u1: h.u1 - 1.5, side: 0.3, c: 0.7, n: 16 }); B.loft('bone', crown(A), SEC.keel, (t) => [0.16 + 0.06 * Math.abs(2 * t - 1), 0.1 + 0.05 * Math.abs(2 * t - 1)], { split: 4 }); boss(B, 'knuckle', [h.um, A[8][1] - 0.18, 0], neg(Y3), 0.2);
    for (const e of [-1, 1]) { const u = e < 0 ? h.u0 : h.u1; B.loft('bone', rail(curve([[u - e * 1.6, f + 3.5, 0], [u - e * 1.25, f + 4.3, 0], [u - e * 0.5, f + 4.75, 0], [u + e * 0.02, h.ceil(u - e * 0.1) - 0.35, 0]], 8), Z3), SEC.keel, [0.11, 0.08], {}); } yield;
  });
  yield* between(B, h, 'louvre', function* () { for (let i = 0; i < (B.low ? 3 : 6); i++) { const z = 0.35 + (h.pitch - 0.7) * i / (B.low ? 2 : 5); B.loft('metal', rail([[h.um - 0.75, T - 0.16, z], [h.um + 0.75, T - 0.16, z]], [0, 0.7, 0.714]), [[1, -1], [1, 1], [-1, 1], [-1, -1]], [0.015, 0.16], { hard: () => true, gi: 0.6 }); } for (const e of [-1, 1]) bar(B, 'bone', [h.um + e * 0.78, T - 0.14, 0.1], [h.um + e * 0.78, T - 0.14, h.pitch - 0.1], Y3, 0.16, 0.06); yield; });
  yield* hangLamps(B, h, lp, { kind: 'shade', metal: 'bone', col: C, shaft: 2.6 }); yield* portals(B, h, 'bone', C); yield* walls(B, h, { pil: pilCluster('bone'), bays: [bayVents(10), bayPipes({ mats: ['cart', 'bone'] })], turn: 1 });
}

// ---- the Hub: spines climb from every side to a great ring over the carousel, a wheel of small counting lights in it
function* hub(B, h) {
  const C = [0.3, 1, 0.5], n = 14, at = Array.from({ length: n }, (_, i) => (i + 0.5) / n * TAU), L = domeLine(B, h, at, { y: 3.55, r1: 4.95, top: 0.9, e: 2.6, clear: 0.55, n: 18 }), F = shell(L), y1 = L[L.length - 1][1]; kits(B, 'vert', 'knuckle', 'stud', 'band');
  B.lamp([5.4, y1 - 1.2, 0], 3.5, 0.4); B.lamp([-5.4, y1 - 1.2, 0], 3.5, 0.4); B.lamp([0, y1 - 1.2, 5.4], 3.5, 0.4); B.lamp([0, y1 - 1.2, -5.4], 3.5, 0.4); yield;
  yield* ribs(B, h, 'spine', at, L, function* () {
    B.loft('chitin', rail(beside(F, 0.3), F.B[0]), SEC.band, [0.08, 0.44], { split: 6, gi: 0.4 }); for (const e of [-1, 1]) B.loft('bone', rail(beside(F, 0.2, e * 0.42), F.B[0]), SEC.rod4, [0.07, 0.05], { split: 6 }); yield;
    spine(B, 'vert', F, { pitch: B.low ? 0.95 : 0.62, scale: (t) => (B.low ? 1.6 : 1.25) * (1.12 - 0.3 * t) }); yield;
  }, { foot: ['bone', 0.24, 0.42] });
  ring(B, 'bone', 4.85, y1 - 0.05, SEC.rib, (t, i) => [0.26 * (i % 2 ? 1 : 1.1), 0.24], { n: B.n(56, 24) }); ring(B, 'metal', 5.2, y1 + 0.26, ringSec(6), 0.12, { gi: 0.5 }); ring(B, 'chitin', 4.7, y1 + 0.32, SEC.band, [0.12, 0.3], { gi: 0.4 }); yield;
  const m = B.low ? 24 : 60; for (let i = 0; i < m; i++) { const a = i / m * TAU, c = Math.cos(a), s = Math.sin(a), big = i % 5 === 0; B.loft('glow', rail([[c * 5.13, y1 - 0.14, s * 5.13], [c * 5.13, y1 - 0.14 - (big ? 0.2 : 0.09), s * 5.13]], [c, 0, s]), SEC.rod4, [0.012, 0.035], { gi: big ? 0.9 : 0.45, col: C }); if (i % 10 === 9) yield; }
  for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; B.halo([Math.cos(a) * 5, y1 - 0.4, Math.sin(a) * 5], 1.1, C, 0.12); }
  yield* drum(B, h, 'wall', [function* () { halfRound(B, 'bone', 0, [[0, 0.26], [0.3, 0.26], [0.42, 0.17], [1.5, 0.15], [2.6, 0.17], [2.75, 0.25], [2.95, 0.26]], B.n(7, 4)); for (const e of [-1, 1]) halfRound(B, 'chitin', e * 0.37, [[0, 0.12], [2.9, 0.12]], 4, { gi: 0.35 }); yield; }, function* () { for (const [d, r] of [[-0.36, 0.13], [-0.12, 0.1], [0.11, 0.12], [0.36, 0.13]]) halfRound(B, 'chitin', d, [[0, r], [1.4, r * 0.85], [2.95, r]], B.n(5, 3), { gi: 0.35 }); bar(B, 'bone', [0.1, 1.9, -0.5], [0.1, 1.9, 0.5], Y3, 0.05, 0.07); yield; }]);
  yield* roundPortals(B, h, 'bone', C);
}
// ---- the count-room: an abacus as high as the shaft, its beads pushed to a sum nobody wrote down
function* tallyRoom(B, h) {
  const C = [0.25, 1, 0.45], y0 = 3.15, y1 = h.topSide - h.feet - 0.35; kits(B, 'stud', 'knuckle');
  B.kit('bead', 'resin', () => sketch((b, n) => b.loft(n, rail([[0, -0.075, 0], [0, -0.045, 0], [0, 0.045, 0], [0, 0.075, 0]], X3), ringSec(B.low ? 5 : 8), (t, i) => [0.05, 0.105, 0.105, 0.05][i]))); B.kit('beadb', 'bone', () => B.kits.get('bead').fn());
  const R = seeded(77); for (const side of ['u0', 'u1', 's0', 's1']) {
    const w = h.walls[side], m = (w.lo + w.hi) / 2, hw = (w.hi - w.lo) / 2 - 0.35, M = onWall(h, side, m), to = (k, y, d) => { const v = new THREE.Vector3(k, y, d).applyMatrix4(M); return [v.x, v.y, v.z]; }, A = [M.elements[8], M.elements[9], M.elements[10]], N = [M.elements[0], 0, M.elements[2]];
    for (const d of [-hw, hw]) B.loft('bone', rail([to(0.2, y0 - 0.1, d), to(0.2, y1, d)], A), SEC.slab, [0.14, 0.1], { cap: 3 }); for (const y of [y0 - 0.1, y1]) B.loft('bone', rail([to(0.2, y, -hw - 0.1), to(0.2, y, hw + 0.1)], Y3), SEC.slab, [0.12, 0.16], { cap: 3 }); yield;
    const n = B.low ? 5 : 9; for (let i = 0; i < n; i++) { const y = lerp(y0 + 0.3, y1 - 0.35, i / (n - 1)); B.loft('metal', rail([to(0.24, y, -hw), to(0.24, y, hw)], Y3), SEC.rod3, 0.022, { gi: 0.6 }); const k = 7, on = Math.floor(R() * (k + 1)); for (let j = 0; j < k; j++) { const d = j < on ? -hw + 0.2 + j * 0.17 : hw - 0.2 - (k - 1 - j) * 0.17; B.put(i % 3 === 1 ? 'beadb' : 'bead', mat(to(0.24, y, d), [N, A, neg(Y3)]), { n: N, gi: 0.35 }); } yield; }
  }
  B.disc([h.um, h.topMid - 0.3, h.sm], X3, Z3, 2.6, 2.6, C, 0.25); B.shaft([h.um, h.topMid - 0.3, h.sm], 1.5, 5, C, 0.12); yield* portals(B, h, 'bone', C); yield* corners(B, h, 'chitin', { top: y1 }); yield* walls(B, h, { pil: pilFlute(), bays: [bayPegs()] });
  if (!h.walls.u0.spans.length) yield* drum(B, h, 'wall', function* () { yield* bayPegs()(B, { h, low: B.low, H: 2.7, top: 2.95, w: 0.42, pitch: 1 }); });
}

// ---- the low halls: racks, pens, the Keepers' Hall - heavy keels close overhead, hooks and harness, little light
function* lowKeels(B, h, o) {
  const T = h.topMid, C = o.col || [0.45, 0.8, 0.4], f = h.feet, deep = Math.min(o.deep || 0.9, T - f - 3.12), step = o.step || 3; kits(B, 'stud', 'knuckle', 'band'); const lp = o.lamp && T - f > 4.6 ? lampLight(B, h, { kind: o.lamp, drop: Math.max(0.1, T - f - 4.25), reach: 3, k: 0.5 }) : [];
  const K = []; for (const k of o.keels || [0.5]) K.push(lerp(h.u0, h.u1, k)), yield;
  for (const u of K) { B.loft('bone', rail(Array.from({ length: Math.round(h.len / 1.5) + 1 }, (_, i, q) => [u, T - deep * 0.45, lerp(h.s0 - 0.05, h.s1 + 0.05, i / Math.round(h.len / 1.5))]), X3), SEC.keel, (t, i) => [deep * 0.52 * (i % 2 ? 1 : 0.86), (o.wide || 0.34) * (i % 2 ? 1 : 0.9)], { split: Math.round(h.len / 1.5) }); yield; }
  const n = Math.max(1, Math.round(h.len / step)), at = Array.from({ length: n }, (_, i) => byS(h.s0 + (i + 0.5) * h.len / n));
  yield* B.module('cross', at, function* () {
    B.loft('chitin', rail(Array.from({ length: 13 }, (_, i) => { const t = i / 12; return [lerp(h.u0 + 0.05, h.u1 - 0.05, t), T - 0.16 - 0.1 * Math.abs(Math.sin(t * Math.PI * (K.length + 1))), 0]; }), Z3), SEC.beam, [0.16, 0.2], { split: 6 }); yield;
    for (const u of K) { B.loft('metal', rail([[u - (o.wide || 0.34) - 0.08, T, 0], [u - (o.wide || 0.34) - 0.05, T - deep * 0.6, 0], [u - 0.1, T - deep - 0.02, 0], [u + 0.1, T - deep - 0.02, 0], [u + (o.wide || 0.34) + 0.05, T - deep * 0.6, 0], [u + (o.wide || 0.34) + 0.08, T, 0]], Z3), SEC.rod4, [0.035, 0.13], {}); if (!B.low) for (const e of [-1, 1]) boss(B, 'stud', [u + e * ((o.wide || 0.34) + 0.05), T - deep * 0.3, 0], [e, 0, 0], 0.06); }
    yield;
  });
  if (T - f > 4.4) yield* B.module('knee', ['u0', 'u1'].flatMap((q) => at.map((m) => onWall(h, q, m.elements[14]))), function* () {
    const t = T - f; B.loft('bone', rail(curve([[0.02, 2.55, 0], [0.12, 3.0, 0], [0.36, 3.45, 0], [0.8, t - 0.45, 0], [1.45, t - 0.1, 0]], B.n(9, 5)), Z3), SEC.band, (k) => [0.08 + 0.09 * Math.sin(Math.PI * clamp(k * 0.8 + 0.1)), 0.13 + 0.1 * Math.sin(Math.PI * clamp(k * 0.75 + 0.12))], { cap: 1 });
    B.loft('metal', rail([[0.02, 3.35, 0], [0.75, t - 0.5, 0]], Z3), SEC.rod4, 0.035, {}); boss(B, 'stud', [0.24, 3.1, 0], X3, 0.09); yield;
  }, { hold: [[-0.4, 2.8, 0], [-0.4, 3.5, 0], [-0.4, 4.1, 0]], whole: true });
  if (o.hooks && T - f > 4.2) { B.kit('hook', 'metal', () => sketch((b, k) => { b.loft(k, rail([[0, 0.02, 0], [0, -0.3, 0]], X3), SEC.rod4, 0.022); b.loft(k, rail(curve([[0, -0.28, 0], [0.01, -0.4, 0], [0.12, -0.5, 0], [0.09, -0.64, 0], [-0.05, -0.66, 0], [-0.12, -0.54, 0]], 8), Z3), SEC.rod4, (t) => 0.036 * (1 - 0.6 * t)); })); for (const u of K) for (let s = h.s0 + 1; s < h.s1 - 0.5; s += B.low ? 2.4 : 1.1) { const y = T - deep; if (y - 0.7 < f + 3.02) continue; B.put('hook', mat([u + (B.rnd() - 0.5) * 0.2, y + 0.05, s + B.rnd() * 0.4], [0, B.rnd() * 6, 0]), {}); } yield; }
  if (lp.length) yield* hangLamps(B, h, lp, { kind: o.lamp, col: C, gi: 0.55, glow: 0.2 });
  yield* portals(B, h, o.portal || 'iron', C); yield* walls(B, h, { H: Math.min(2.95, T - f - 0.6), over: Math.min(0.55, T - f - 3.05), pil: o.pil || pilFlute(), bays: o.bays, turn: 1, every: o.every });
}
const racks = (B, h) => lowKeels(B, h, { keels: [0.24, 0.5, 0.76], deep: 1.15, step: 3, hooks: true, lamp: 'drum', wide: 0.42, bays: [bayPegs(), bayPegs(), bayRibs()], pil: pilIron() });
const pens = (B, h) => lowKeels(B, h, { keels: [0.3, 0.7], deep: 0.6, step: 2, wide: 0.26, bays: [bayPegs(), bayVents(8)], pil: pilIron() });
const keepers = (B, h) => lowKeels(B, h, { keels: [0.5], deep: 1.1, step: 3, hooks: true, lamp: 'cage', wide: 0.4, col: [0.8, 0.85, 0.4], bays: [bayPegs(), bayDrawers(3), bayPegs()], pil: pilCluster('chitin') });

// ================================================================================================= deck 2
// ---- the Sanguine Hall: a nave beside a gallery. Every strip is a flying arch of vertebrae from the gallery's edge to the east wall; between them the vault is a net of
// ribs over fat ducts; along its crown runs a glass main, red and amber, its limbs swinging down to a header over the frames and to the gallery's columns,
// throwing twigs over the vault as they go: one great tree of vessels
function* sanguine(B, h) {
  const T = h.top, low = B.low, bays = h.bays, AMB = [1, 0.5, 0.13], g = gallery(h), pitch = h.pitch;
  const W = g ? g.u + 1 : h.u0, E = h.u1, um = (W + E) / 2, a = (E - W) / 2, yS = T - a - 0.5, RI = a - 0.24;        // (the nave's faces, its middle, its springing line, its arches' radius)
  const on = (R, t, s) => [um - R * Math.cos(t), yS + R * Math.sin(t), s];                                           // (a place round the vault: t 0 the gallery's side, PI the east wall's)
  // ---- light: the ceiling's lamps hang as lanterns from every second arch
  const lan = lampsOf(B, h).filter((q) => q[0] > W + 1 && onArch(h, q[2])).map(([u0, , s]) => [asideOf(B, h, u0, yS + RI - 2.3, yS + RI + 0.1, 0.42, s), 0, s]).map(([u, , s]) => ({ p: [u, yS + Math.sqrt(Math.max(0, RI * RI - (u - um) ** 2)) - 0.5, s], hook: yS + Math.sqrt(Math.max(0, RI * RI - (u - um) ** 2)) }));
  for (const { p } of lan) B.lamp([p[0], p[1] - 0.52, p[2]], 4, 0.85);
  if (g) for (const b of bays) if (b.i % 2) B.lamp([h.u0 + 1.2, g.y + 2.9, b.s], 2.2, 0.35);
  yield;
  kits(B, 'arch', 'vert', 'small', 'band', 'claw', 'knuckle', 'stud');
  // ---- the arches
  const nA = B.n(26, 14), line = (s) => [[W + 0.22, yS - 0.42, s], ...Array.from({ length: nA + 1 }, (_, i) => on(RI, lerp(0.02, Math.PI - 0.02, i / nA), s)), [E - 0.2, yS - 0.5, s], [E - 0.15, yS - 0.95, s]];
  const stand = [];
  for (const b of bays) { const F = rail(line(b.s), Z3); let hit = 0; for (let i = 0; i <= 24; i++) { const [p, , N] = along(F, i / 24 * F.len), q = B.pt(add3(p, N, -0.2)), w = B.mask.hit(q[0], q[1], q[2]); if (w && w !== 4 && w !== 13) hit++; } if (hit <= 3 && B.held([0.8, 1.6, 2.3].map((t) => { const u = on(RI, t, 0)[0]; return B.pt([u, h.ceil(u) + 0.4, b.s]); }))) stand.push(b); }
  yield;
  // (where the racks' way goes through an arch, a hoop of bone stands in it and carries the rail; the vertebrae climb up to its sides)
  const hoop1 = new Map(); for (const b of stand) { const H = hoops(B, h, 'bone', line(b.s), byS(b.s), crossings(B, h, b.s)); if (H.length) hoop1.set(b, H); yield; }
  const run = (b) => (hoop1.has(b) ? clip(line(b.s), hoop1.get(b)).map(([P, t0, t1]) => [P.map((p) => [p[0], p[1], b.s]), t0, t1]) : [[line(b.s), 0, 1]]);
  for (const b of stand) { for (const [P, t0, t1] of run(b)) spine(B, 'arch', rail(P, Z3), { pitch: low ? 1.1 : 0.76, scale: (t) => (low ? 1.45 : 1.06) * (0.88 + 0.36 * Math.abs(2 * lerp(t0, t1, t) - 1) ** 1.6) }); yield; }
  yield* B.module('foot', stand.map((b) => byS(b.s)), function* () {        // (each arch's foot: a pendant at the gallery, held by its bracket; a corbel at the wall)
    if (g) pendant(B, [W + 0.25, yS - 0.24, 0], 0.36, 0.48, 0.66, AMB);
    B.loft('bone', rail([[E - 0.04, yS - 1.75, 0], [E - 0.1, yS - 1.3, 0], [E - 0.2, yS - 0.98, 0], [E - 0.22, yS - 0.86, 0]], Z3), SEC.band, (t) => [0.08 + 0.16 * t, 0.16 + 0.2 * t], { cap: 2 });
    yield;
  });
  // a dark plate behind each spine, cables along its flanks, by arcs of the same circle: a pipe on its way through takes one out, not the arch
  const R = a + 0.28, tW = g ? Math.asin(clamp((g.y + 3.35 - yS) / R)) : 0.1, tE = Math.PI - Math.acos(clamp((a - 0.05) / R)), nS = low ? 6 : 9, dT = Math.PI / nS;
  const seg = (fn) => () => sketch((b, n) => fn(b, n, (r, z, k) => { const t = -dT / 2 + dT * k; return [r * Math.sin(t), r * Math.cos(t), z]; }), B.q);
  B.kit('plate', 'chitin', seg((b, n, at) => { const X = [[0.1, -1], [-0.35, -0.8], [-0.05, -0.55], [-0.5, -0.3], [-0.5, 0.3], [-0.05, 0.55], [-0.35, 0.8], [0.1, 1]]; b.skin(n, 4, X.length, (i, j) => at(RI + 0.24 + X[j][0] * 0.2, X[j][1] * 0.62, i / 3), { flip: true }); }));
  B.kit('flank', 'sinew', seg((b, n, at) => { for (const d of [-0.4, 0.4]) b.loft(n, rail([0, 0.5, 1].map((k) => at(RI + 0.04, d * 1.15, k)), Z3), ringSec(low ? 4 : 5), 0.085); }));
  for (const b of stand) {
    if (hoop1.has(b)) { for (const [P] of run(b)) { const F = rail(P, Z3); B.loft('chitin', rail(beside(F, 0.26), Z3), [[0.02, 0.62, 0.5], [0.1, 0.34], [0.03, 0.18, 0.6], [0.03, -0.18, 0.6], [0.1, -0.34], [0.02, -0.62, 0.5], [-0.1, -0.5], [-0.1, 0.5]], 1, { gi: 0.35, cap: 3 }); for (const d of [-0.46, 0.46]) B.loft('sinew', rail(beside(F, 0.04, d), Z3), ringSec(low ? 4 : 5), 0.085, { gi: 0.35, cap: 3 }); } yield; continue; }
    for (let k = 0; k < nS; k++) { const t = Math.PI / 2 - (k + 0.5) * dT, m = mat([um, yS, b.s], [[Math.cos(t), -Math.sin(t), 0], [Math.sin(t), Math.cos(t), 0], Z3]), o = { n: [-Math.sin(t), -Math.cos(t), 0], gi: 0.35 }; if (Math.PI / 2 - t > tW - dT * 0.7) B.put('plate', m, o); B.put('flank', m, o); }
    yield;
  }
  // ---- the vault between: ducts along the nave, swelling between the arches, amber in their seams; a net of ribs under them
  const duct = []; { let t = tW, k = 0; while (t < tE - 0.05) { const w = [1.12, 0.5][k % 2] / R; duct.push([t, Math.min(tE, t + w), k % 2]); t += w; k++; } }
  const nz = low ? 3 : 4, PR = low ? [0, 0.5, 1] : [0, 0.14, 0.5, 0.86, 1];
  yield* B.module('shell', spans(h).map((b) => byS(b.s)), function* () {
    for (let k = 0; k < duct.length; k++) {
      const [ta, tb, small] = duct[k];
      B.skin(small ? 'chitin' : 'flesh', nz, PR.length + 2, (i, j) => {
        const z = i / (nz - 1), sw = 0.72 + 0.28 * Math.sin(z * Math.PI), e = j === 0 || j === PR.length + 1, v = e ? (j ? 1 : 0) : PR[j - 1] * 0.94 + 0.03, t = lerp(ta, tb, v), up = Math.sqrt(Math.max(0, 1 - (2 * v - 1) ** 2));
        const r = R + 0.12 - (e ? 0 : (small ? 0.18 : 0.42) * up * sw), q = on(r, t, 0.3 + (pitch - 0.6) * z); return [Math.min(q[0], E + 0.05), q[1], q[2], e ? 0.25 : 0.6 + 0.4 * up];
      }, { gi: small ? 0.6 : 0.3 });
      if (k % 3 === 2) yield;
    }
  });
  // ---- purlins: looms slung from arch to arch, the long lines of the nave
  yield* B.module('loom', stand.slice(0, -1).filter((b, i) => stand[i + 1].s - b.s < pitch * 1.5).map((b) => byS(b.s)), function* () {
    for (const t of [0.62, Math.PI - 0.62]) for (let k = 0; k < (low ? 1 : 3); k++) { const q = on(RI - 0.34 - 0.05 * k, t + (k - 1) * 0.04, 0); B.rope('sinew', hang(q, [q[0], q[1], pitch], 0.09 + 0.06 * k, B.n(6, 3)), [0.055, 0.035, 0.045][k], { radial: 5 }); }
    yield;
  });
  // ---- the main under the crown, hung in claws from every arch, a manifold block of iron at its middle
  const yM = yS + RI - 0.76, uM = asideOf(B, h, um, yM - 0.6, yM + 0.34, 0.6), z0 = h.s0 + 0.1, z1 = h.s1 - 0.1, across = [];        // (between the racks' ways; under one that crosses the hall it dips)
  for (const w of h.ways || []) for (const [p0, q0] of w.at) { const p = B.own(p0), q = B.own(q0); if (Math.abs(q[2] - p[2]) < Math.abs(q[0] - p[0]) && Math.min(p[0], q[0]) < uM && Math.max(p[0], q[0]) >= uM && !across.some((c) => Math.abs(c[0] - p[2]) < 1)) across.push([(p[2] + q[2]) / 2, yM - (Math.min(p[1], q[1]) - w.r[1] - 0.44)]); }
  const dip = (s) => across.reduce((d, [c, k]) => Math.max(d, k * smooth(2.9, 0.95, Math.abs(s - c))), 0), main = []; for (let s = z0; s < z1 - 0.2; s += dip(s) > 0.01 || dip(s + 1.4) > 0.01 ? 0.5 : 1.4) main.push([uM, yM - dip(s), s]); main.push([uM, yM - dip(z1), z1]);
  B.rope('fluid:red', main, 0.19, { radial: B.n(8, 5) }); yield;
  B.rope('glass', main, 0.29, { radial: B.n(10, 6) }); yield;
  for (const d of [-0.44, 0.44]) { B.rope('fluid:amber', main.map((p) => [p[0] + d, p[1] + 0.2, p[2]]), 0.075, { radial: B.n(6, 4) }); yield; }
  const yA = (u) => yS + Math.sqrt(Math.max(0, RI * RI - (u - um) ** 2));
  yield* B.module('claw', stand.filter((b) => dip(b.s) < 0.05).map((b) => byS(b.s)), function* () {
    B.put('claw', mat([uM, yM, 0], [X3, Z3, neg(Y3)], 0.3)); B.put('claw', mat([uM, yM, pitch / 2], [X3, Z3, neg(Y3)], [0.3, 0.22, 0.3]));
    for (const d of [-0.44, 0.44]) B.put('band', mat([uM + d, yM + 0.2, 0], [X3, Z3, neg(Y3)], [0.1, 0.24, 0.1]));
    for (const d of [-1, 1]) B.rope('bone', [[uM + d * 0.72, yA(uM + d * 0.72) - 0.1, 0], [uM + d * 0.6, yM + 0.24, 0], [uM + d * 0.33, yM - 0.08, 0], [uM + d * 0.06, yM - 0.38, 0]], (t) => 0.085 * (1 - 0.5 * t), { radial: 5, side: Z3 });
    boss(B, 'knuckle', [uM, yM - 0.4, 0], neg(Y3), 0.13); yield;
  });
  const mb = stand.reduce((q, b) => (Math.abs(b.s + pitch / 2 - h.sm) < Math.abs(q - h.sm) ? b.s + pitch / 2 : q), h.sm);
  B.loft('metal', rail([-1, -0.94, -0.82, -0.78, 0.78, 0.82, 0.94, 1].map((k) => [uM, yM - 0.04, mb + k * 0.8]), X3), ringSec(B.n(12, 8)), (t, i) => [0.4, 0.56, 0.56, 0.44, 0.44, 0.56, 0.56, 0.4][i], { cap: 3 });
  if (!low) for (const e of [-0.72, 0.72]) for (let k = 0; k < 8; k++) { const c = Math.cos(k / 8 * TAU), s = Math.sin(k / 8 * TAU); boss(B, 'stud', [uM + c * 0.5, yM - 0.04 + s * 0.5, mb + e * 1.02], [0, 0, Math.sign(e)], 0.05); }
  yield;
  // ---- the limbs: to a header over the frames, and to the gallery's piers; twigs over the vault from each
  const frames = B.devs('frame').map((d) => { const q = B.own([d[0] + 0.5, d[1] + 4.06, d[2] + 0.5]); return q; });
  const limb = (c, name, r) => { if (!B.rope(name, c, (t) => r * (1 - 0.3 * t + 0.5 * Math.exp(-t * 22)), { radial: B.n(6, 4), side: Z3 })) return; bands(B, c, [0.07, 0.4, 0.72], r * 1.05, 0.12); };
  const twig = (c, t, ds, dt) => { const p = c[Math.round(t * (c.length - 1))], t0 = Math.atan2(p[1] - yS, um - p[0]), P = []; for (let i = 0; i <= 6; i++) { const v = i / 6; P.push(mid3(p, on(RI + 0.24 - 0.1 * Math.sin(v * 7), t0 + dt * v, p[2] + ds * v), Math.min(1, v * 3))); } if (B.rope('flesh', P, (v) => 0.06 * (1 - 0.72 * v), { radial: 4, gi: 0.6 })) boss(B, 'knuckle', P[6], [Math.cos(t0), -Math.sin(t0), 0], 0.07); };
  let n = 0;
  if (frames.length) {
    const u = frames[0][0], yT = frames[0][1], ss = frames.map((q) => q[2]).sort((p, q) => p - q), yH = yT + 0.42, lo = ss[0] - 1.1, hi = ss[ss.length - 1] + 1.1, P = []; for (let s = lo; s < hi + 0.1; s += (hi - lo) / Math.max(1, Math.round((hi - lo) / 1.5))) P.push([u, yH, s]);
    B.loft('metal', rail(P, X3), ringSec(B.n(8, 5)), 0.15, { cap: 3, split: P.length - 1, gi: 0.4 }); yield;
    B.loft('sinew', rail(P.map((q) => [q[0] + 0.26, q[1] + 0.05, q[2]]), X3), ringSec(5), 0.055, { split: P.length - 1 }); yield;
    // (its arms: one from the foot of every arch)
    yield* B.module('arm', stand.filter((b) => b.s > lo - 0.3 && b.s < hi + 0.3).map((b) => byS(b.s)), function* () { const x = um + Math.sqrt(Math.max(0, RI * RI - (yH + 0.5 - yS) ** 2)); B.loft('bone', rail(curve([[x + 0.1, yH + 0.62, 0], [x - 0.55, yH + 0.5, 0], [u + 0.3, yH + 0.3, 0], [u - 0.02, yH + 0.22, 0], [u - 0.26, yH + 0.02, 0], [u - 0.12, yH - 0.22, 0]], B.n(10, 6)), Z3), SEC.rod4, (t) => [0.12 * (1 - 0.55 * t), 0.1 * (1 - 0.45 * t)], {}); yield; });
    for (const [fu, , s] of frames) {
      B.loft('metal', rail([0.4, 0.3, 0.2, 0.08, 0.02].map((y) => [fu, yT + y, s]), X3), ringSec(B.n(8, 5)), (t, i) => [0.1, 0.12, 0.2, 0.22, 0.12][i], {});
      // (a limb whose way crosses the racks' goes under them)
      const under = (u0, u1) => { const e = Math.sign(u1 - u0), X = crossings(B, h, s).filter((x) => (x.u - u0) * e > 0.5 && (u1 - x.u) * e > 0.3).sort((p, q) => (p.u - q.u) * e); return X.flatMap((x) => { const y = x.y - x.w.r[1] - 0.34 - 1.1 * x.k; return [[x.u - e * 0.75, y + 0.12, s], [x.u + e * 0.5, y, s]]; }); };
      const W1 = under(uM, u), c = curve(W1.length ? [[uM + 0.1, yM, s - 0.75], [uM + 0.45, yM - 0.12, s - 0.4], ...W1, [u - 0.05, Math.min(yH + 0.85, W1[W1.length - 1][1] - 0.2), s], [u, yH + 0.1, s]] : [[uM + 0.1, yM, s - 0.75], [uM + 0.6, yM - 0.06, s - 0.45], [uM + 1.8, yM - 0.66, s - 0.14], [lerp(uM, u, 0.86), lerp(yM, yH, 0.46), s], [u - 0.05, yH + 0.85, s], [u, yH + 0.1, s]], B.n(13, 8));
      if (!W1.length || W1[W1.length - 1][1] > yH + 0.3) limb(c, n % 3 === 2 ? 'fluid:amber' : 'fluid:red', 0.115); if (!low) { twig(c, 0.36, 1.25, 0.12); twig(c, 0.56, -1.2, 0.16); }
      yield;
      if (g) {
        const W2 = under(uM, W + 0.3), c2 = curve(W2.length ? [[uM - 0.1, yM, s - 0.75], [uM - 0.45, yM - 0.12, s - 0.4], ...W2, [W + 0.36, Math.min(g.y + 1.1, W2[W2.length - 1][1] - 0.2), s + 0.62], [W + 0.24, g.y - 0.3, s + 0.7]] : [[uM - 0.1, yM, s - 0.75], [uM - 0.6, yM - 0.06, s - 0.45], [uM - 2, yM - 0.62, s], [W + 1.15, lerp(yM, g.y, 0.42), s + 0.3], [W + 0.36, g.y + 1.1, s + 0.62], [W + 0.24, g.y - 0.3, s + 0.7]], B.n(13, 8));
        limb(c2, n % 3 === 1 ? 'fluid:red' : 'fluid:amber', 0.095); if (!low) twig(c2, 0.4, -1.25, -0.14);
        B.loft('metal', rail([[W + 0.24, g.y - 0.12, s + 0.7], [W + 0.24, g.y - 0.3, s + 0.7], [W + 0.24, g.y - 0.5, s + 0.7], [W + 0.2, g.y - 0.62, s + 0.7]], X3), ringSec(6), (t, i) => [0.09, 0.15, 0.16, 0.05][i], {});
      }
      n++; yield;
    }
  }
  yield* hangLamps(B, h, lan, { kind: 'cage', col: AMB, shaft: 5.2 });
  // ---- the gallery, the end walls' organ of vessels, the doors, the walls
  if (g) yield* arcade(B, h, g, W, T);
  for (const e of [0, 1]) yield* rose(B, h, e, uM, yM - dip(e ? z1 : z0));
  yield* portals(B, h, 'bone', AMB);
  yield* walls(B, h, { pil: pilFlute(), bays: [bayRibs(), bayPipes()], turn: 1, sides: ['u0', 'u1'], levels: g ? [['u0', g.y - h.feet]] : [] });
}
// a gallery along the hall: the longest line of rail cells at one height: { u (the rail's cell), y (its floor) } or null
function gallery(h) {
  let best = null, m = 0;
  for (let u = h.u0 + 2; u < h.u1 - 2; u++) for (let y = h.feet + 3; y < h.top - 2; y++) { let n = 0; for (let s = h.s0; s < h.s1; s++) if (h.cell(u, y, s) === CLS.BARS && h.isSolid(u, y - 1, s)) n++; if (n > m) { m = n; best = { u, y }; } }
  return m > h.len * 0.5 ? best : null;
}
function* arcade(B, h, g, W) {
  const Y = g.y, c = g.u + 0.52, pitch = h.pitch, yC = Y + 2.45, T1 = h.ceil(g.u - 1), bays = h.bays, low = B.low;
  for (const b of bays) { spine(B, 'vert', rail([[c, Y + 0.2, b.s], [c, Y + 0.9, b.s], [c, Y + 1.7, b.s], [c, yC, b.s]], Z3), { pitch: low ? 0.62 : 0.44, scale: (t) => 0.82 + 0.22 * Math.abs(2 * t - 1) }); yield; }
  yield* B.module('pier', bays.map((b) => byS(b.s)), function* () {
    // the foot on the floor's edge, the flat capital, the rib over the gallery, the bracket under its floor
    B.loft('bone', rail([[c, Y + 0.01, 0], [c, Y + 0.16, 0], [c, Y + 0.24, 0], [c, Y + 0.42, 0]], Z3), ringSec(8, 1.15, TAU / 16), (t, i) => [0.36, 0.34, 0.24, 0.18][i], { cap: 2 });
    B.loft('bone', rail([[c, yC - 0.36, 0], [c, yC - 0.14, 0], [c, yC - 0.02, 0], [c, yC + 0.12, 0], [c, yC + 0.13, 0]], Z3), ringSec(8, 1.3, TAU / 16), (t, i) => [0.17, 0.26, 0.4, 0.44, 0.1][i], { cap: 1 });
    yield;
    const u0 = h.u0, r = rail(curve([[u0 + 0.12, Y + 2, 0], [u0 + 0.12, Y + 2.6, 0], [u0 + 0.13, Y + 3.06, 0], [u0 + 0.72, Y + 3.74, 0], [u0 + 1.9, T1 - 0.46, 0], [lerp(u0, c, 0.66), T1 - 0.36, 0], [c - 0.35, T1 - 0.62, 0], [c, yC + 0.2, 0]], B.n(12, 8)), Z3);
    B.loft('bone', r, SEC.band, (t, i) => { const k = 0.55 + 0.45 * smooth(0.19, 0.36, t), u = i % 2 ? 1 : 0.9; return [0.19 * k * u, (0.24 + 0.12 * Math.abs(2 * t - 1)) * u]; }, { split: 4 });
    yield;
    B.loft('bone', rail(curve([[u0 + 0.12, Y - 2.9, 0], [u0 + 0.12, Y - 2.4, 0], [u0 + 0.13, Y - 1.95, 0], [u0 + 0.6, Y - 1.5, 0], [u0 + 1.6, Y - 1.36, 0], [lerp(u0, W, 0.72), Y - 1.32, 0], [W - 0.25, Y - 1.2, 0], [W + 0.14, Y - 0.86, 0], [W + 0.2, Y - 0.5, 0]], B.n(13, 9)), Z3), SEC.band, (t, i) => { const q = 0.55 + 0.45 * smooth(0.2, 0.36, t) - 0.2 * smooth(0.7, 1, t), u = i % 2 ? 1 : 0.88; return [0.2 * q * u, 0.3 * q * u]; }, { split: 5 });
    yield;
  });
  // under the gallery's floor: ducts of rings, gripped where the brackets cross them
  yield* B.module('soffit', spans(h).map((b) => byS(b.s)), function* () {
    const m = low ? 3 : 5, hn = B.n(7, 5), half = Array.from({ length: hn }, (_, i) => { const a = Math.PI * (0.02 + 0.96 * i / (hn - 1)); return [Math.cos(a), -Math.sin(a), 0.5 + 0.5 * Math.sin(a)]; });
    for (const [k, r, name] of [[1.3, 0.2, 'flesh'], [1.85, 0.09, 'metal'], [2.7, 0.23, 'flesh'], [3.3, 0.1, 'metal'], [4.05, 0.17, 'flesh']]) { const P = Array.from({ length: m * 2 + 1 }, (_, i) => [h.u0 + k, Y - 1.03 - r * 0.7, pitch * i / (m * 2)]); B.skin(name, name === 'metal' ? 2 : P.length, half.length, (i, j) => { const q = P[name === 'metal' ? i * m * 2 : i], k = name === 'metal' ? r : r * (i % 2 ? 1 : 0.8); return [q[0] + half[j][0] * k, q[1] + half[j][1] * k, q[2], half[j][2] * (i % 2 || name === 'metal' ? 1 : 0.7)]; }, { gi: 0.35, flip: true }); }
    yield;
  });
  // the arches between the columns, a beam over them, the spine along the floor's edge, the hand rail
  yield* B.module('arcade', spans(h).map((b) => byS(b.s)), function* () {
    const n = B.n(12, 6), A = []; for (let i = 0; i <= n; i++) { const t = i / n, x = 2 * t - 1; A.push([c, yC + 0.1 + 0.62 * Math.pow(1 - Math.pow(Math.abs(x), 1.9), 0.6), 0.12 + (pitch - 0.24) * t]); }
    B.loft('bone', rail(A, neg(X3)), [[1, 0, 0.6], [0.2, 0.9], [-0.9, 0.35], [-0.9, -0.35], [0.2, -0.9]], (t) => 0.14 + 0.06 * Math.abs(2 * t - 1), {}); yield;
    B.loft('chitin', rail([0, 1, 2, 3, 4].map((i) => [W + 0.12, Y + 3.36, pitch * i / 4]), X3), ringSec(B.n(9, 6)), (t) => 0.27 + 0.05 * Math.cos(t * TAU), { gi: 0.4 });
    B.rope('sinew', hang([W + 0.34, Y + 3.02, 0], [W + 0.34, Y + 3.02, pitch], 0.12, B.n(6, 3)), 0.05, { radial: 5 }); yield;
    B.loft('bone', rail([[c, Y + 2.06, 0], [c, Y + 2.12, pitch * 0.5], [c, Y + 2.06, pitch]], X3), ringSec(B.n(7, 5), 0.8), (t) => 0.075 + 0.03 * Math.abs(2 * t - 1), {}); yield;
  });
  B.loft('chitin', rail(Array.from({ length: 13 }, (_, i) => [W + 0.02, Y - 0.45, lerp(h.s0 + 0.05, h.s1 - 0.05, i / 12)]), X3), ringSec(8), 0.36, { gi: 0.3, split: 12 }); yield;
  spine(B, 'arch', rail([[W + 0.14, Y - 0.42, h.s0 + 0.2], [W + 0.14, Y - 0.42, h.s1 - 0.2]], neg(X3)), { pitch: low ? 1.2 : 0.75, scale: 0.8 });
  yield;
}
// where a hall's main meets an end wall: a ring boss, and from it pipes falling to either side in ranks, like an organ's
function* rose(B, h, end, u, y) {
  const e = end ? -1 : 1, sW = end ? h.s1 : h.s0, low = B.low, at = (du, yy, k) => [u + du, yy, sW + e * k], f = h.feet, O = [0, 0, e], n = low ? 5 : 9;
  if (!B.solid(at(0, y, -0.5))) return;
  for (const [r, t, k, name] of [[0.62, 0.13, 0.22, 'bone'], [0.98, 0.09, 0.14, 'chitin'], [1.34, 0.12, 0.12, 'bone']]) { const c = []; for (let i = 0; i <= 20; i++) { const a = i / 20 * TAU; c.push(at(Math.cos(a) * r, y + Math.sin(a) * r, k)); } B.loft(name, rail(c, O), ringSec(B.n(5, 4)), (q, i) => t * (1 + 0.16 * Math.cos(i * Math.PI)), { gi: 0.4 }); yield; }
  const over = (du) => { let yy = f + 0.55; for (const d of h.doors) { const m = Math.abs(u + du - (d.a0 + d.a1) / 2); if (d.side === (end ? 's1' : 's0') && m < d.w / 2 + 0.95) yy = Math.max(yy, d.y1 + 0.5 + (m < d.w / 2 ? 1.4 : 0.8)); } return yy; };
  for (const s of [-1, 1]) for (let i = 0; i < n; i++) {
    const w = 0.85 + i * 0.52, a = -0.9 + i * 0.24, du = s * w; if (u + du < h.u0 + 0.35 || u + du > h.u1 - 0.35) continue;
    const y1 = Math.max(over(du), B.floorAt(at(du, y - 1, 0.6)) + 0.55), yb = Math.min(y - 0.2 + Math.sin(a) * 1.1, h.ceil(u + du) - 0.45), k = 0.13 + 0.05 * (i % 2);
    if (yb - y1 < 0.8) continue;
    const c = curve([at(s * Math.cos(a) * 1.27, y + Math.sin(a) * 1.27, k), at(s * (Math.cos(a) * 1.34 + w) * 0.5, lerp(y + Math.sin(a) * 1.34, yb, 0.75) + 0.12, k + 0.05), at(du * 0.97, yb - 0.35, k), at(du, yb - 1.1, k), at(du, y1, k)], B.n(9, 7));
    const r = [0.085, 0.115, 0.055][i % 3]; B.rope(['fluid:red', 'chitin', 'fluid:amber'][i % 3], c, r, { radial: B.n(5, 4), side: O, gi: 0.35 });
    for (const t of [0.02, 0.4, 0.72]) { const y2 = lerp(y1, yb, t); if (y2 < yb - 0.9) B.put('band', mat(at(du, y2, k), [X3, Y3, Z3], [r * 1.12, r * 1.2, r * 1.12]), { n: O }); }
    if (i % 2) yield;
  }
}

// ---- the Mill Gallery: the line shaft of a mill along the crown, a flywheel over every machine, straps running down to them
function* millGallery(B, h) {
  const L = archLine(h, { y: 3.2, top: 0.24, e: 3.2 }), C = [1, 0.8, 0.36], y = h.topMid - 0.86, lp = lampLight(B, h, { kind: 'drum', L, drop: 0.3 });
  kits(B, 'stud', 'band', 'knuckle'); wheelKit(B, 'wheel', 0.62);
  yield* arches(B, h, 'arch', L, function* () { aTwin(B, L, 'bone', 0.075, 0.24, { ties: 9 }); corbels(B, L, 'bone', 0.2, 0.7); yield; hanger(B, h, y, 0.13); yield; }, { foot: ['bone', 0.17, 0.33] });
  B.rope('metal', [[h.um, y, h.s0 - 0.05], [h.um, y, h.sm], [h.um, y, h.s1 + 0.05]], 0.1, { radial: B.n(9, 6), gi: 0.3 }); yield;
  for (const d of B.devs('spinneret')) {
    const q = B.own([d[0] + 0.5, d[1] + 4, d[2] + 0.5]), e = Math.sign(q[0] - h.um), u = q[0] - e * 0.1;
    B.put('wheel', mat([h.um, y, q[2]]), {}); B.put('band', mat([h.um, y, q[2]], [X3, Z3, neg(Y3)], [0.17, 0.4, 0.17]));
    for (const [r, k] of [[0.62, 0.2], [-0.62, -0.16]]) { const a = [h.um + e * 0.1, y + r * 0.98, q[2]], b = [u, q[1] + 0.32 + k * 0.6, q[2]]; B.loft('sinew', rail([a, [lerp(a[0], b[0], 0.5), lerp(a[1], b[1], 0.5) - 0.05, q[2]], b], Z3), SEC.rod4, [0.012, 0.075], { gi: 0.3 }); }
    B.loft('metal', rail([[u, q[1] + 0.3, q[2] - 0.12], [u, q[1] + 0.3, q[2] + 0.12]], Y3), ringSec(B.n(9, 6)), 0.2, { cap: 3 }); B.loft('metal', rail([[u, q[1] + 0.3, q[2]], [u, q[1] + 0.02, q[2]]], Z3), SEC.rod4, 0.09, {});
    yield;
  }
  yield* between(B, h, 'pur', function* () { purlins(B, L, h.pitch, 'bone', [0.2, 0.36, 0.64, 0.8], [0.05, 0.08]); strips(B, L, h.pitch, 'chitin', [[0.1, 0.3, 0.12], [0.3, 0.7, 0.05], [0.7, 0.9, 0.12]], { up: 0.2, gi: 0.35 }); yield; });
  yield* hangLamps(B, h, lp, { kind: 'drum', col: C }); yield* portals(B, h, 'iron', C); yield* walls(B, h, { pil: pilFlute(), bays: [bayPegs(), bayGears()], turn: 1 });
}
// a spoked wheel standing across the hall (its axle along s)
function wheelKit(B, key, R, o = {}) {
  B.kit(key, o.mat || 'metal', () => sketch((b, n) => {
    const k = B.low ? 12 : 24, c = Array.from({ length: k + 1 }, (_, i) => [Math.cos(i / k * TAU) * R, Math.sin(i / k * TAU) * R, 0]); b.loft(n, rail(c, Z3), [[1, -1], [1, 1], [-1, 0.6], [-1, -0.6]], [R * 0.08, R * 0.16]);
    const s = o.spokes || 6; for (let i = 0; i < s; i++) { const a = i / s * TAU, x = Math.cos(a), y = Math.sin(a); b.loft(n, rail([[x * R * 0.14, y * R * 0.14, 0], [x * R * 0.55, y * R * 0.55, 0.02], [x * R * 0.94, y * R * 0.94, 0]], Z3), SEC.rod4, (t) => [R * (0.09 - 0.04 * t), R * (0.12 - 0.04 * t)]); }
    b.loft(n, rail([[0, 0, -R * 0.24], [0, 0, R * 0.24]], X3), ringSec(8), R * 0.2, { cap: 3 });
    if (o.teeth) for (let i = 0; i < o.teeth; i++) { const a = i / o.teeth * TAU, x = Math.cos(a), y = Math.sin(a); b.loft(n, rail([[x * R * 1.04, y * R * 1.04, 0], [x * R * 1.2, y * R * 1.2, 0]], Z3), [[1, -1], [1, 1], [-1, 1], [-1, -1]], (t) => [R * 0.075 * (1 - 0.45 * t), R * 0.17], { hard: () => true, cap: 2 }); }
  }));
}
// a shaft's hanger: two arms from the ceiling to a bearing round it
function hanger(B, h, y, r) { const T = h.topMid; for (const e of [-1, 1]) B.loft('bone', rail([[h.um + e * 0.62, T + 0.04, 0], [h.um + e * 0.46, lerp(T, y, 0.5), 0], [h.um + e * 0.2, y + 0.04, 0], [h.um + e * 0.04, y - 0.26, 0]], Z3), SEC.rod4, (t) => [0.1 - 0.03 * t, 0.13 - 0.04 * t], {}); B.loft('metal', rail([[h.um, y, -0.2], [h.um, y, -0.13], [h.um, y, 0.13], [h.um, y, 0.2]], X3), ringSec(B.n(9, 6)), (t, i) => r * [1.4, 1.9, 1.9, 1.4][i], {}); }

// ---- the Lower Ward: two fat bellows of duct along the haunches, a hose looping down to every bed's head
function* lowerWard(B, h) {
  const L = archLine(h, { y: 3.1, top: 0.22, e: 2.9 }), C = [0.55, 1, 0.86], lp = lampLight(B, h, { kind: 'moon', L, drop: 0.2, reach: 4 }), yD = h.feet + 4.25;
  kits(B, 'band', 'knuckle', 'stud');
  yield* arches(B, h, 'arch', L, function* () { aRib(B, L, 'cart', SEC.band, 0.1, 0.2, { foot: 0.6 }); corbels(B, L, 'cart', 0.18, 0.6); yield; for (const e of [-1, 1]) B.loft('metal', rail(Array.from({ length: 9 }, (_, i) => { const a = -0.3 + i / 8 * Math.PI * 1.35, u = e < 0 ? h.u0 + 1.02 : h.u1 - 1.02; return [u - e * Math.cos(a) * 0.5, yD - Math.sin(a) * 0.5 + 0.02, 0]; }), Z3), SEC.rod4, [0.03, 0.09], {}); yield; }, { foot: ['cart', 0.17, 0.25] });
  const m = B.low ? 5 : 9; yield* between(B, h, 'duct', function* () {
    for (const u of [h.u0 + 1.02, h.u1 - 1.02]) B.loft('flesh', rail(Array.from({ length: 2 * m + 1 }, (_, i) => [u, yD, h.pitch * i / (2 * m)]), X3), ringSec(B.n(10, 6)), (t, i) => (i % 2 ? 0.46 : 0.36), { gi: 0.45, ao: (i) => (i % 2 ? 1 : 0.6) });
    yield; strips(B, L, h.pitch, 'chitin', [[0.26, 0.42, 0.1], [0.42, 0.58, 0.16], [0.58, 0.74, 0.1]], { up: 0.2, gi: 0.4, edge: 0.2 });
  });
  // the hoses: one between every two strips on both sides, ending in a regulator's bell over the bed
  yield* B.module('hose', spans(h, (b, i) => true).map((b) => byS(b.s + h.pitch / 2)), function* () {
    for (const e of [-1, 1]) { const u = e < 0 ? h.u0 + 1.02 : h.u1 - 1.02, c = curve([[u - e * 0.1, yD - 0.4, 0], [u - e * 0.35, yD - 0.86, 0.06], [u - e * 0.95, yD - 0.8, 0.02], [u - e * 1.3, yD - 0.52, 0], [u - e * 1.55, yD - 0.62, 0], [u - e * 1.6, h.feet + 3.42, 0]], B.n(18, 9)); B.loft('sinew', rail(c, Z3), ringSec(B.n(6, 4)), (t, i) => (i % 2 ? 0.075 : 0.058), { gi: 0.4 }); B.loft('metal', rail([3.46, 3.38, 3.3, 3.14, 3.08].map((y) => [u - e * 1.6, h.feet + y, 0]), Z3), ringSec(B.n(9, 6)), (t, i) => [0.06, 0.1, 0.1, 0.22, 0.2][i], { cap: 2 }); B.loft('glow', rail([[u - e * 1.6, h.feet + 3.085, 0], [u - e * 1.6, h.feet + 3.07, 0]], Z3), ringSec(6), 0.12, { cap: 2, gi: 0.5, col: C }); }
    yield;
  });
  yield* hangLamps(B, h, lp, { kind: 'moon', metal: 'cart', col: C }); yield* portals(B, h, 'cart', C); yield* walls(B, h, { every: 2, pil: pilCart(0.42), bays: [bayVents(9), bayDucts(3)], turn: 1 });
}

// ---- the Mending Hall: great long bones laid across it from wall to wall, slings between them, niches framed in cartilage
function* mendingHall(B, h) {
  const C = [1, 0.76, 0.42], y = h.topMid - 0.52, lp = lampLight(B, h, { kind: 'shade', drop: 0.75, reach: 3.6 }); kits(B, 'band', 'knuckle', 'stud');
  yield* B.module('beam', h.bays.map((b) => byS(b.s)), function* () { longBeam(B, h, y, 0.17); yield; }, { hold: [[h.um, h.topMid + 0.4, 0], [h.u0 - 0.4, y, 0], [h.u1 + 0.4, y, 0]] });
  yield* between(B, h, 'sling', function* () {
    for (const k of [0.18, 0.34, 0.5, 0.66, 0.82]) { const u = lerp(h.u0, h.u1, k); B.rope('sinew', hang([u, y + 0.02, 0], [u, y + 0.02, h.pitch], 0.16 + 0.1 * ((k * 50) % 3) / 2, B.n(8, 4)), 0.045, { radial: 5 }); }
    yield; for (const k of [0.26, 0.42, 0.58, 0.74]) B.loft('cart', rail([0, 0.25, 0.5, 0.75, 1].map((t) => [lerp(h.u0, h.u1, k), h.topMid - 0.12 - 0.16 * Math.sin(t * Math.PI), 0.25 + (h.pitch - 0.5) * t]), X3), [[0.6, -1], [-0.5, -0.5], [-0.8, 0], [-0.5, 0.5], [0.6, 1]], [0.14, 0.62], { open: true, flip: true, gi: 0.2 });
  });
  yield* hangLamps(B, h, lp, { kind: 'shade', col: C, metal: 'bone' }); yield* portals(B, h, 'cart', C); yield* walls(B, h, { pil: pilCart(0.4), bays: [bayNiche(), bayNiche(), bayPegs()], turn: 1 });
}
// a long bone as a beam from wall to wall at height y: a shaft, two double heads, braces under them
function longBeam(B, h, y, r, o = {}) {
  const u0 = h.u0 + 0.1, u1 = h.u1 - 0.1, W = u1 - u0, K = [[0, 1.5], [0.5 / W, 1.95], [1 / W, 1.55], [2 / W, 1.05], [0.5, 0.92], [1 - 2 / W, 1.05], [1 - 1 / W, 1.55], [1 - 0.5 / W, 1.95], [1, 1.5]];
  B.loft(o.mat || 'bone', rail(K.map(([t]) => [lerp(u0, u1, t), y + 0.1 * Math.sin(t * Math.PI), 0]), Z3), ringSec(B.n(9, 6), 1.1), (t, i) => r * K[i][1], { split: 4 });
  for (const [a, e] of [[u0, 1], [u1, -1]]) { B.loft(o.mat || 'bone', rail(curve([[a + e * 0.05, h.feet + 3.05, 0], [a + e * 0.14, h.feet + 3.5, 0], [a + e * 0.55, y - 0.32, 0], [a + e * 1.15, y - 0.06, 0]], B.n(7, 4)), Z3), SEC.band, (t) => [0.12, 0.2 - 0.08 * t], {}); if (!B.low) for (const z of [-0.17, 0.17]) boss(B, 'knuckle', [a + e * 0.5, y - 0.02, z * 1.35], [0, 0, Math.sign(z)], 0.2); }
}

// ---- the Recovery Wing: broad ribs of cartilage, soft canopies between them, lamps like small moons
function* recovery(B, h) {
  const L = archLine(h, { y: 3.15, top: 0.3, e: 2.5, n: 30 }), C = [1, 0.74, 0.5], lp = lampLight(B, h, { kind: 'moon', L, drop: 0.55, reach: 4.6, k: 0.6 }); kits(B, 'band', 'knuckle');
  yield* arches(B, h, 'arch', L, function* () { aRib(B, L, 'cart', SEC.band, 0.17, 0.5, { foot: 0.35, flare: 0.35 }); yield; const F = crown(L); for (const e of [-1, 1]) B.loft('cart', rail(beside(F, -0.13, e * 0.27), Z3), ringSec(B.n(6, 4)), (t) => 0.05 + 0.03 * Math.abs(2 * t - 1), { split: 8 }); corbels(B, L, 'cart', 0.24, 0.8); yield; }, { foot: ['cart', 0.2, 0.52] });
  yield* between(B, h, 'canopy', function* () { strips(B, L, h.pitch, 'cart', [[0.03, 0.2, 0.18, 'flesh'], [0.2, 0.4, 0.34], [0.4, 0.6, 0.42], [0.6, 0.8, 0.34], [0.8, 0.97, 0.18, 'flesh']], { up: 0.26, edge: 0.46, nz: B.n(6, 3), m: B.n(5, 3), gi: 0.2 }); yield; });
  B.rope('cart', Array.from({ length: 24 }, (_, i) => [h.um, h.topMid - 0.36, lerp(h.s0 + 0.05, h.s1 - 0.05, i / 23)]), 0.14, { radial: B.n(8, 5), split: 23 }); yield;
  yield* hangLamps(B, h, lp, { kind: 'moon', metal: 'cart', col: C, shaft: 4.6, beam: 0.05, wide: 2.2 }); yield* portals(B, h, 'cart', C); yield* walls(B, h, { pil: pilCart(0.46), bays: [bayLinen({ seam: C }), bayNiche()], turn: 1 });
}

// ---- the Warm Gallery: roots have taken the ribs - a trunk along the crown, its limbs wound round every arch, embers in their cracks
function* warmGallery(B, h) {
  const L = archLine(h, { y: 3.2, top: 0.6, e: 2.4 }), C = [1, 0.38, 0.07], lp = lampLight(B, h, { kind: 'drum', L, drop: 0.35, under: 0.4 }); kits(B, 'knuckle', 'band', 'stud');
  const F = crown(L), y = h.topMid - 0.75;
  yield* arches(B, h, 'arch', L, function* () { aRib(B, L, 'chitin', SEC.rib, 0.2, 0.26, { foot: 0.5, knob: 4 }); yield; for (let k = 0; k < (B.low ? 1 : 3); k++) { wound(B, F, k % 2 ? 'sinew' : 'chitin', 0.26 + 0.02 * k, 0.1 - 0.016 * k, 3.4 + k, k * 2.1, [0, 0.96]); yield; } corbels(B, L, 'chitin', 0.26, 0.9); wound(B, F, 'glow', 0.24, 0.018, 3.4, 0.9, [0.05, 0.9], { gi: 0.6, col: C }); yield; }, { foot: ['chitin', 0.28, 0.32] });
  const R = seeded(11), T = Array.from({ length: 17 }, (_, i) => [h.um + (R() - 0.5) * 0.5, y + (R() - 0.5) * 0.3, lerp(h.s0 - 0.05, h.s1 + 0.05, i / 16)]);
  B.rope('chitin', curve(T, B.n(34, 18)), (t, i) => 0.34 + 0.07 * Math.sin(i * 2.4), { radial: B.n(9, 6), split: 16, gi: 0.4 }); yield;
  for (let k = 0; k < (B.low ? 1 : 3); k++) { const G = rail(curve(T, B.n(34, 18)), null); wound(B, G, 'sinew', 0.36, 0.085, 5 + k, k * 2, [0, 1]); yield; }
  yield* between(B, h, 'limb', function* () {
    // from the trunk to the haunches: limbs forking over the vault, rootlets from them
    for (const e of [0, 1]) for (const f of [0, 1]) { const q = along(F, F.len * (e ? 0.7 : 0.3))[0], c = curve([[h.um, y, h.pitch * 0.5], [lerp(h.um, q[0], 0.35), h.ceil(h.um) - 0.3, h.pitch * (0.5 + 0.14 * (f ? 1 : -1))], [lerp(h.um, q[0], 0.75), q[1] + 0.55, h.pitch * (0.5 + 0.3 * (f ? 1 : -1))], [q[0], q[1] + 0.2, f ? h.pitch - 0.3 : 0.3]], B.n(10, 6)); B.rope('chitin', c, (t) => 0.17 * (1 - 0.55 * t), { radial: B.n(6, 4), gi: 0.5 }); if (!B.low) { const p = c[4]; B.rope('sinew', curve([p, [p[0] + (e ? 0.7 : -0.7), p[1] + 0.12, p[2] + (f ? -0.5 : 0.5)], [p[0] + (e ? 1.5 : -1.5), p[1] - 0.1, h.pitch * 0.5]], 5), (t) => 0.06 * (1 - 0.7 * t), { radial: 4 }); } yield; }
    strips(B, L, h.pitch, 'flesh', [[0.04, 0.24, 0.1], [0.24, 0.5, 0.05], [0.5, 0.76, 0.05], [0.76, 0.96, 0.1]], { up: 0.42, gi: 0.8, edge: 0.1 }); yield;
  });
  yield* hangLamps(B, h, lp, { kind: 'drum', col: C }); yield* portals(B, h, 'bone', C); yield* walls(B, h, { pil: pilRoot(C), bays: [bayRoots({ col: C }), bayRoots({ col: C }), bayDucts(2)], turn: 1 });
}
// a strand wound round a rail: R from its line, r thick, `turns` turns over it, from phase p0, between shares t0 and t1
function wound(B, F, name, R, r, turns, p0, [t0, t1], o = {}) { const n = B.n(Math.max(16, turns * 9), 10), P = []; for (let i = 0; i <= n; i++) { const t = lerp(t0, t1, i / n), [p, , N, S] = along(F, F.len * t), a = p0 + t * turns * TAU; P.push(add3(add3(p, N, Math.cos(a) * R), S, Math.sin(a) * R)); } return B.loft(name, rail(P), ringSec(name === 'glow' ? 3 : B.n(6, 4)), (t) => r * (1 - 0.3 * t), Object.assign({ split: 10, gi: 0.4 }, o)); }
const pilRoot = (col) => function* (B, K) { for (let k = 0; k < (K.low ? 2 : 4); k++) { const P = []; for (let i = 0; i <= 8; i++) { const a = i / 8 * 4.4 + k * 1.6; P.push([0.12 + 0.05 * Math.cos(a), K.top * i / 8, 0.3 * Math.sin(a) * (1 - 0.3 * i / 8)]); } B.rope(k % 2 ? 'sinew' : 'chitin', P, (t) => 0.1 * (1.2 - 0.35 * t), { radial: B.n(6, 4), side: X3, gi: 0.4 }); yield; } if (col) B.loft('glow', rail([[0.04, 0.5, 0.04], [0.04, 1.4, -0.05], [0.04, 2.4, 0.05], [0.04, 3, 0]], X3), SEC.rod3, 0.02, { gi: 0.6, col }); };

// ================================================================================================= deck 3
// where a kind of device stands in the hall (its own frame), or the places its layout keeps for it while the kind is not built yet
const stands = (B, kind, dflt) => { const d = B.devs(kind).map((q) => B.own([q[0] + 0.5, q[1], q[2] + 0.5])); return d.length ? d : dflt; };

// ---- the Coil Hall: a power house - every arch is an iron core wound twice with copper, bars of current run down its crown and both its sides on stacks of
// insulators, a wound ring hangs over each dynamo, a flat coil as wide as a house looks out of either end wall
function* coilHall(B, h) {
  const C = [0.22, 0.84, 1], low = B.low, L = archLine(h, { y: 3.55, top: 0.8, e: 2.5, n: 26, clear: 0.55 }), F = crown(L), yB = h.topSide - 2.5, yC = h.topMid - 2.05; kits(B, 'stud', 'band', 'knuckle');
  const D = stands(B, 'dynamo', [[h.um, 0, h.s0 + h.len * 0.25], [h.um, 0, h.s0 + h.len * 0.75]]), yR = h.topMid - 2.25, R = Math.min(3.3, h.wide * 0.2), clearOf = (s) => D.every((d) => Math.abs(d[2] - s) > R + 0.9);
  for (const d of D) B.lamp([d[0], yR - 0.4, d[2]], 5.5, 0.8); for (const b of h.bays) if (b.i % 2) for (const u of [h.u0 + 3, h.u1 - 3]) B.lamp([u, yB + 0.4, b.s], 3.2, 0.5); yield;
  // a stack of porcelain sheds, a metre and a quarter from cap to cap
  B.kit('string', 'cart', () => sketch((b, n) => { const Y = [0.05, -0.08], Q = [0.07, 0.07], k = low ? 3 : 5; for (let i = 0; i < k; i++) { const y = -0.1 - i * 1.05 / k, s = 1.05 / k; Y.push(y, y - s * 0.34, y - s * 0.44, y - s * 0.95); Q.push(0.09, 0.3, 0.28, 0.09); } Y.push(-1.2, -1.24); Q.push(0.1, 0.05); b.loft(n, rail(Y.map((y) => [0, y, 0]), X3), ringSec(low ? 6 : 9), (t, i) => Q[i]); }));
  yield* arches(B, h, 'arch', L, function* () {
    B.loft('metal', F, SEC.beam, (t) => { const f = Math.abs(2 * t - 1); return [0.26 + 0.1 * f * f, 0.32 + 0.08 * f * f]; }, { split: 10 }); yield;
    for (const [a, b] of [[0.16, 0.33], [0.67, 0.84]]) { winding(B, F, a, b, 0.52, low ? 5 : 9); yield; }
    corbels(B, L, 'metal', 0.3, 0.95, { sec: SEC.beam }); yield;
  }, { foot: ['metal', 0.36, 0.4] });
  // the bars: three deep along either side and over the nave, each on its insulators
  const line = (u, y) => rail(Array.from({ length: 9 }, (_, i) => [u, y, lerp(h.s0 + 0.05, h.s1 - 0.05, i / 8)]), X3);
  for (const e of [-1, 1]) for (let k = 0; k < 3; k++) { const u = (e < 0 ? h.u0 : h.u1) - e * (1.75 + k * 0.42); B.loft('metal', line(u, yB), SEC.slab, [0.17, 0.045], { split: 8, gi: 0.5 }); yield; }
  yield* B.module('hang', h.bays.filter((b) => b.i % 2 === 1).map((b) => byS(b.s)), function* () {
    for (const e of [-1, 1]) { const u = (e < 0 ? h.u0 : h.u1) - e * 2.17; B.put('string', mat([u, yB + 1.52, 0])); B.rope('metal', [[u, yB + 1.45, 0], [u, h.ceil(u) + 0.05, 0]], 0.06, { radial: 4 }); B.loft('metal', rail([[u - 0.62, yB + 0.24, 0], [u + 0.62, yB + 0.24, 0]], Y3), SEC.slab, [0.08, 0.13], { cap: 3 }); for (const k of [-0.42, 0, 0.42]) B.loft('cart', rail([[u + k, yB + 0.24, 0], [u + k, yB - 0.24, 0]], X3), SEC.rod4, 0.09, { cap: 2 }); }
    yield;
  });
  // the crown's trunk: a pair of deep bars slung in a V of insulators from every second arch, broken where a ring hangs
  const mid = h.bays.filter((b) => b.i % 2 === 0 && clearOf(b.s));
  yield* B.module('vee', mid.map((b) => byS(b.s)), function* () {
    for (const e of [-1, 1]) { B.put('string', mat([h.um + e * 1.32, yC + 1.5, 0], [[Math.cos(0.72), e * Math.sin(0.72), 0], [-e * Math.sin(0.72), Math.cos(0.72), 0], Z3])); B.loft('metal', rail([[h.um + e * 0.42, yC + 0.52, 0], [h.um + e * 0.42, yC - 0.26, 0]], Z3), SEC.slab, [0.05, 0.13], { cap: 3 }); }
    B.loft('metal', rail([[h.um - 0.72, yC + 0.5, 0], [h.um + 0.72, yC + 0.5, 0]], Y3), SEC.slab, [0.1, 0.16], { cap: 3 }); yield;
  });
  yield* B.module('trunk', mid.filter((b, i) => mid.some((q) => Math.abs(q.s - b.s - 2 * h.pitch) < 0.5)).map((b) => byS(b.s)), function* () { for (const e of [-1, 1]) for (const y of [0.18, -0.12]) B.loft('metal', rail([[h.um + e * 0.42, yC + y, 0], [h.um + e * 0.42, yC + y, 2 * h.pitch]], X3), SEC.slab, [0.12, 0.12], { gi: 0.6, cap: 3 }); B.loft('glow', rail([[h.um, yC, 0.4], [h.um, yC, 2 * h.pitch - 0.4]], X3), SEC.rod4, 0.045, { gi: 0.55, col: C }); yield; });
  // the wound rings, four strings each, a thread of light inside the windings
  const nW = low ? 40 : 80; yield* B.module('ring', D.map((d) => mat([d[0], 0, d[2]])), function* () {
    B.loft('resin', rail(ringLine(R, yR, nW), Y3), ringSec(B.n(9, 6), 0.86), (t, i) => (i % 2 ? 0.52 : 0.44), { gi: 0.55, ao: (i) => (i % 2 ? 1 : 0.55) }); yield;
    for (let i = 0; i < 8; i++) { const a = (i + 0.5) / 8 * TAU, c = Math.cos(a), s = Math.sin(a), P = Array.from({ length: 9 }, (_, k) => { const q = k / 8 * TAU; return [c * (R + Math.cos(q) * 0.58), yR + Math.sin(q) * 0.55, s * (R + Math.cos(q) * 0.58)]; }); B.loft('metal', rail(P, [-s, 0, c]), SEC.rod4, [0.05, 0.16], {}); }
    yield;
    for (let i = 0; i < 4; i++) { const a = (i + 0.5) / 4 * TAU, x = Math.cos(a) * R, z = Math.sin(a) * R; B.put('string', mat([x, yR + 1.66, z])); B.rope('metal', [[x, yR + 1.6, z], [x * 0.96, yR + 2.6, z * 0.96]], 0.055, { radial: 4 }); }
    for (const r of [R - 0.62, R + 0.6]) B.loft('glow', rail(ringLine(r, yR - 0.08, B.n(40, 20)), Y3), SEC.rod3, 0.03, { gi: 0.7, col: C }); B.disc([0, yR - 0.5, 0], X3, Z3, R * 1.7, R * 1.7, C, 0.2); B.disc([0, yR + 0.4, 0], X3, Z3, R * 1.3, R * 1.3, C, 0.12); yield;
  }, { hold: [[0, h.topMid + 0.4, 0], [R, h.ceil(h.um + R) + 0.4, 0]] });
  // feeders swinging down from the rings to the side bars
  for (const d of D) for (const e of [-1, 1]) for (const f of [-0.5, 0.5]) B.rope('sinew', curve([[d[0] + e * (R + 0.4), yR + 0.2, d[2] + f], [d[0] + e * (R + 1.4), yR + 0.9, d[2] + f * 1.6], [lerp(d[0], e < 0 ? h.u0 : h.u1, 0.62), yR + 0.6, d[2] + f * 2.4], [(e < 0 ? h.u0 : h.u1) - e * 2.6, yB + 0.32, d[2] + f * 3]], B.n(14, 8)), 0.085, { radial: B.n(6, 4), gi: 0.5 }); yield;
  // the flat coils: turn within turn of copper in a cross of iron, light in their eye
  const yG = h.feet + 3.5 + (h.topMid - h.feet - 3.5) * 0.5, RG = Math.min(3.1, (h.topMid - h.feet - 3.5) * 0.5 - 0.1, h.wide * 0.3);
  yield* gables(B, h, 'gable', function* () {
    const k = low ? 4 : 7, n = B.n(36, 18); for (let i = 0; i < k; i++) { wallRing(B, 'resin', 0, yG, 0.26, lerp(RG * 0.34, RG * 0.93, i / (k - 1)), RG * 0.6 / k * 0.46, n, { gi: 0.45, sides: 6 }); if (i % 2) yield; }
    spokesOn(B, 'metal', 0, yG, 0.5, RG * 0.2, RG * 1.02, 6, 0.17, { a0: Math.PI / 6, a1: Math.PI / 6 + TAU * 5 / 6, tip: 1.1, k: 0.6 }); yield;
    wallRing(B, 'metal', 0, yG, 0.2, RG * 1.06, [0.2, 0.17], n, { sec: SEC.beam }); wallRing(B, 'cart', 0, yG, 0.34, RG * 0.22, 0.13, B.n(18, 10), { wob: 0.86 }); B.loft('glow', rail([[0, yG, 0.2], [0, yG, 0.34]], X3), ringSec(10), RG * 0.17, { cap: 2, gi: 0.8, col: C }); B.disc([0, yG, 0.7], X3, Y3, RG * 0.9, RG * 0.9, C, 0.3);
    for (const e of [-1, 1]) for (const t of [0.4, 0.75]) B.rope('metal', curve([[e * RG * 1.05 * Math.cos(t), yG + RG * 1.05 * Math.sin(t), 0.2], [e * (RG * 1.25 + 0.3), yG + RG * Math.sin(t) + 0.5, 0.3], [e * (RG * 1.7 + 0.4), Math.min(h.ceil(h.um + RG * 1.7 + 0.4) + 0.1, yG + RG * 1.5), 0.3]], B.n(8, 5)), 0.12, { radial: B.n(6, 4), gi: 0.4 }); yield;
  }, { y: yG });
  yield* between(B, h, 'pan', function* () { strips(B, L, h.pitch, 'chitin', [[0.08, 0.2, 0.05], [0.2, 0.36, 0.03], [0.36, 0.47, 0.03], [0.53, 0.64, 0.03], [0.64, 0.8, 0.03], [0.8, 0.92, 0.05]], { up: 0.42, gi: 0.45, edge: 0.36 }); purlins(B, L, h.pitch, 'metal', [0.12, 0.37, 0.63, 0.88], [0.06, 0.1]); yield; });
  yield* portals(B, h, 'iron', C); yield* walls(B, h, { pil: pilIron(), bays: [bayStacks(2), bayPipes({ mats: ['metal', 'chitin'] })], turn: 1 });
}

// ---- the Loom Hall: strung from end to end like one great harp - sheets of thread twist from the haunches to the crown, a giant bobbin at every springing
function* loomHall(B, h) {
  const C = [0.7, 0.55, 1], L = archLine(h, { y: 3.4, top: 0.42, c: 0.45, n: 28 }), F = crown(L), low = B.low, yA = h.feet + 4.7, yC = h.topMid - 0.72, lp = lampLight(B, h, { kind: 'shade', drop: 1.5, reach: 4.2, k: 0.85 }); kits(B, 'knuckle', 'stud', 'band');
  yield* arches(B, h, 'arch', L, function* () {
    B.loft('bone', F, SEC.keel, (t) => [0.2 * (1 + 0.3 * (2 * t - 1) ** 2), 0.13 * (1 + 0.5 * (2 * t - 1) ** 2)], { split: 8 }); B.loft('bone', rail(beside(F, 0.26), Z3), SEC.rod4, [0.06, 0.2], { split: 8 }); yield;
    // the bobbins: a flanged spool wound with thread, its axle through the arch's foot
    for (const e of [-1, 1]) { const u = (e < 0 ? h.u0 : h.u1) - e * 0.78, y = h.feet + 3.98; B.loft('bone', rail([-0.62, -0.58, -0.5, -0.47, 0.47, 0.5, 0.58, 0.62].map((z) => [u, y, z]), X3), ringSec(B.n(12, 7)), (t, i) => [0.3, 0.56, 0.56, 0.24, 0.24, 0.56, 0.56, 0.3][i], { cap: 3 }); const m = low ? 5 : 11; B.loft('resin', rail(Array.from({ length: m }, (_, i) => [u, y, -0.46 + 0.92 * i / (m - 1)]), X3), ringSec(B.n(12, 7)), (t, i) => 0.43 + 0.035 * (i % 2) - 0.1 * (2 * t - 1) ** 4, { gi: 0.35 }); B.loft('metal', rail([[u, y, -0.8], [u, y, 0.8]], X3), SEC.rod4, 0.07, { cap: 3 }); }
    yield; corbels(B, L, 'bone', 0.22, 0.7); yield;
  });
  // the beams the threads run between
  for (const [u, y, r, name] of [[h.u0 + 1.15, yA, 0.1, 'metal'], [h.u1 - 1.15, yA, 0.1, 'metal'], [h.um - 0.42, yC, 0.12, 'bone'], [h.um + 0.42, yC, 0.12, 'bone']]) { B.loft(name, rail(Array.from({ length: 15 }, (_, i) => [u, y, lerp(h.s0 + 0.05, h.s1 - 0.05, i / 14)]), X3), ringSec(B.n(7, 5)), r, { split: 14, gi: 0.3 }); yield; }
  yield* between(B, h, 'harp', function* () {
    const n = low ? 11 : 26; for (const e of [-1, 1]) { const u = (e < 0 ? h.u0 : h.u1) - e * 1.15; for (let i = 0; i < n; i++) { const t = (i + 0.5) / n; B.loft('sinew', rail([[u, yA, h.pitch * t], [h.um + e * 0.42, yC, h.pitch * (1 - t)]], Z3), SEC.rod3, 0.014, { gi: 0.8 }); } yield; }
    // rakes between the crown's beams, shuttles riding the threads
    for (const z of [0.2, 0.5, 0.8]) B.loft('bone', rail([[h.um - 0.42, yC, h.pitch * z], [h.um, yC - 0.13, h.pitch * z], [h.um + 0.42, yC, h.pitch * z]], Y3), SEC.rod4, [0.05, 0.08], {});
    for (const e of [-1, 1]) { const u = (e < 0 ? h.u0 : h.u1) - e * 1.15, t = e < 0 ? 0.36 : 0.62, p = mid3([u, yA, h.pitch * 0.5], [h.um + e * 0.42, yC, h.pitch * 0.5], t); blade(B, 'bone', [[p[0], p[1] + 0.05, h.pitch * 0.5 - 0.45], [p[0], p[1] + 0.05, h.pitch * 0.5 - 0.15], [p[0], p[1] + 0.05, h.pitch * 0.5 + 0.15], [p[0], p[1] + 0.05, h.pitch * 0.5 + 0.45]], X3, [0.02, 0.13, 0.13, 0.02], 0.6); }
    yield;
  }, { foot: ['bone', 0.27, 0.2] });
  yield* gables(B, h, 'fan', function* () {
    const y = h.feet + 4.05, R = h.topMid - y - 0.35, n = low ? 13 : 29, at = (t, r) => { const a = lerp(0.1, Math.PI - 0.1, t); return [Math.cos(a) * r * 1.35, y + Math.sin(a) * r, 0]; }; const rim = Array.from({ length: B.n(22, 11) + 1 }, (_, i, q) => i / B.n(22, 11)).map((t) => { const p = at(t, R); return [p[0], Math.min(p[1], h.ceil(h.um + p[0]) - 0.2), 0.2]; });
    B.loft('bone', rail(rim, Z3), SEC.keel, [0.15, 0.2], {}); B.loft('bone', rail(rim.map((p) => [p[0] * 0.66, y + (p[1] - y) * 0.66, 0.26]), Z3), SEC.rod4, [0.05, 0.12], {}); yield;
    for (let i = 0; i < n; i++) { const p = rim[Math.round((i + 0.5) / n * (rim.length - 1))], a = at((i + 0.5) / n, 0.5); B.loft('sinew', rail([[a[0], a[1], 0.42], [p[0], p[1], 0.24]], Z3), SEC.rod3, 0.017, { gi: 0.85 }); if (i % 8 === 7) yield; }
    B.loft('bone', rail([0.04, 0.08, 0.16, 0.18, 0.5, 0.52, 0.62, 0.66].map((z) => [0, y, z]), X3), ringSec(B.n(14, 8)), (t, i) => [0.5, 0.82, 0.82, 0.5, 0.5, 0.74, 0.74, 0.5][i], { cap: 2 }); B.loft('resin', rail([0.19, 0.26, 0.34, 0.42, 0.49].map((z) => [0, y, z]), X3), ringSec(B.n(14, 8)), (t, i) => [0.58, 0.66, 0.69, 0.66, 0.58][i], { gi: 0.35 }); B.disc([0, y + 0.3, 0.8], X3, Y3, 2.2, 2.2, C, 0.18); yield;
  });
  yield* hangLamps(B, h, lp, { kind: 'shade', col: C, shaft: 3.4, beam: 0.07 }); yield* portals(B, h, 'bone', C); yield* walls(B, h, { pil: pilFlute(), bays: [bayHarp(), bayGlass({ col: C }), bayHarp()], turn: 1 });
}
// an arm of a work lamp hung from the ceiling at p: two bones, three joints, a shade; a: its bearing, r: its reach, drop: how far down
function lampArm(B, p, a, r, drop, col) {
  const c = Math.cos(a), s = Math.sin(a), K = [p, [p[0] - c * r * 0.35, p[1] - drop * 0.5, p[2] - s * r * 0.35], [p[0] + c * r * 0.4, p[1] - drop * 0.62, p[2] + s * r * 0.4], [p[0] + c * r * 0.7, p[1] - drop, p[2] + s * r * 0.7]], S = [-s, 0, c];
  B.loft('metal', rail([add3(K[0], Y3, 0.03), add3(K[0], Y3, -0.05), add3(K[0], Y3, -0.13)], X3), ringSec(7), (t) => 0.15 - 0.08 * t, {});
  for (let i = 0; i < 2; i++) for (const e of [-0.05, 0.05]) B.loft('bone', rail([add3(K[i], S, e), add3(mid3(K[i], K[i + 1]), S, e), add3(K[i + 1], S, e)], S), SEC.rod4, (t) => 0.032 * (1.3 - 0.6 * Math.sin(Math.PI * t)), {});
  for (const q of [K[1], K[2]]) boss(B, 'knuckle', q, S, 0.075); B.loft('metal', rail([K[2], K[3]], S), SEC.rod4, 0.028, {});
  B.loft('metal', rail([0.04, -0.03, -0.1, -0.22].map((y) => add3(K[3], Y3, y)), X3), ringSec(B.n(9, 6)), (t, i) => [0.05, 0.09, 0.15, 0.27][i], {}); B.loft('glow', rail([add3(K[3], Y3, -0.185), add3(K[3], Y3, -0.2)], X3), ringSec(8), 0.22, { cap: 2, gi: 0.85, col }); B.halo(add3(K[3], Y3, -0.24), 0.75, col, 0.34); if (!B.low) B.shaft(add3(K[3], Y3, -0.22), 0.85, 2.3, col, 0.12);
  return add3(K[3], Y3, -0.3);
}
// ---- the Atelier of Hands and the Wrights' Studio: workshops - lamps on jointed arms, instruments, dark glass
const studio = (o) => function* (B, h) {
  const C = o.col, T = h.topMid, f = h.feet, drop = Math.min(1.5, T - f - 3.35), n = Math.max(2, Math.round(h.len / 3)), P = Array.from({ length: n }, (_, i) => [h.um + (i % 2 ? 0.5 : -0.5) * Math.min(1.6, h.wide * 0.22), T, h.s0 + (i + 0.5) * h.len / n]); kits(B, 'knuckle', 'stud', 'band');
  P.forEach((p, i) => B.lamp([p[0], T - drop - 0.3, p[2]], 2.4, 0.9)); yield;
  const L = archLine(h, { y: Math.min(3.25, T - f - 1.2), top: 0.24, e: 3.4 }); if (T - f > 4.3) yield* arches(B, h, 'arch', L, function* () { aRib(B, L, o.rib || 'bone', SEC.slab, 0.1, 0.13, { foot: 0.3 }); yield; }, { foot: [o.rib || 'bone', 0.15, 0.19] });
  for (const [k, r, name] of [[0.2, 0.09, 'metal'], [0.29, 0.05, 'sinew'], [0.8, 0.09, 'metal']]) { const u = lerp(h.u0, h.u1, k); B.loft(name, rail([[u, h.ceil(u) - 0.2, h.s0 - 0.05], [u, h.ceil(u) - 0.2, h.sm], [u, h.ceil(u) - 0.2, h.s1 + 0.05]], X3), ringSec(B.n(7, 5)), r, { gi: 0.4 }); } yield;
  if (drop > 0.35) for (let i = 0; i < n; i++) { lampArm(B, P[i], (i % 2 ? Math.PI : 0) + (B.rnd() - 0.5) * 1.6, Math.min(1.1, h.wide * 0.2), drop, C); yield; }
  yield* portals(B, h, o.portal || 'wood', C); yield* walls(B, h, { every: h.pitch < 2.5 ? 2 : 1, pil: o.pil || pilIron(), bays: o.bays, turn: 1 });
};
const atelierHands = studio({ col: [0.86, 0.76, 1], bays: [bayGlass({ col: [0.6, 0.45, 1] }), bayHarp(), bayPegs()] });
const wrightStudio = studio({ col: [0.92, 0.82, 1], rib: 'chitin', bays: [bayGlass({ col: [0.6, 0.45, 1] }), bayDrawers(3), bayGlass({ col: [0.6, 0.45, 1] })] });

// ---- the Galley Hall: a ship's hull upside down - a deep keel along the crown, a frame on every strip, lapped strakes between, beams across
function* galleyHall(B, h) {
  const C = [1, 0.62, 0.18], f = h.feet, L = archLine(h, { y: 3.15, top: 0.95, c: 0.5, n: 32 }), F = crown(L), low = B.low, p = h.pitch, lp = lampLight(B, h, { kind: 'cage', L, drop: 1.0, under: 0.3, reach: 4.6, k: 0.85 }); kits(B, 'arch', 'stud', 'knuckle', 'band');
  const Lb = h.feet + 6.1, half = (yy) => { let a = h.u0; for (const q of L) if (q[1] <= yy && q[0] < h.um) a = q[0]; return a; };
  yield* arches(B, h, 'frame', L, function* () { B.loft('bone', F, SEC.slab, (t) => [0.21 * (1 + 0.35 * (2 * t - 1) ** 2), 0.12], { split: 10, hard: () => !low }); yield; corbels(B, L, 'bone', 0.24, 0.95, { sec: SEC.slab }); if (!low) for (const t of [0.06, 0.12, 0.2, 0.8, 0.88, 0.94]) { const [q, , N] = along(F, F.len * t); boss(B, 'stud', add3(q, N, -0.2), neg(N), 0.05); } yield; }, { foot: ['bone', 0.26, 0.16] });
  // the strakes: planks lapped like a clinker's, from the plate up to the keel
  const n = low ? 6 : 11; yield* between(B, h, 'strake', function* () {
    for (let i = 0; i < n; i++) for (const e of [0, 1]) { const a = 0.012 + 0.462 * i / n, b = a + 0.462 / n + 0.008; B.skin(i % 4 === 1 ? 'bone' : i % 4 === 3 ? 'flesh' : 'chitin', 2, 4, (r, j) => { const v = [0, 0.04, 0.96, 1][j], t = lerp(a, b, v), [q, , N] = along(F, F.len * (e ? 1 - t : t)), k = (j === 0 ? 0.3 : 0.17 + 0.1 * v) + 0.02 * ((i * 7) % 3); return [q[0] + N[0] * k, q[1] + N[1] * k, 0.02 + (p - 0.04) * r, j === 0 ? 0.3 : 0.55 + 0.45 * (1 - v)]; }, { flip: !!e, gi: 0.06 }); if (i % 4 === 3 && e) yield; }
  }, { hold: [[h.um, h.topMid + 0.4, p / 2]] });
  // the keel: a deep beam, a keelson under it, bolted through at every frame
  const yK = L[L.length >> 1][1]; for (const [name, sec, y, rn, rb] of [['chitin', SEC.slab, yK + 0.12, 0.42, 0.3], ['bone', SEC.slab, yK - 0.34, 0.1, 0.42]]) { B.loft(name, rail(Array.from({ length: 12 }, (_, i) => [h.um, y, lerp(h.s0 - 0.05, h.s1 + 0.05, i / 11)]), X3), sec, [rn, rb], { split: 11, hard: () => !low }); yield; }
  spine(B, 'arch', rail([[h.um, yK - 0.62, h.s0 + 0.05], [h.um, yK - 0.62, h.sm], [h.um, yK - 0.62, h.s1 - 0.05]], X3), { pitch: low ? 1.5 : 1.0, scale: 1.25 }); yield;
  // the deck beams: on every third frame, with hanging knees, and the lines slung along them
  const ux = half(Lb); yield* B.module('beam', h.bays.filter((b) => b.i % 3 === 1).map((b) => byS(b.s)), function* () {
    B.loft('bone', rail(Array.from({ length: 9 }, (_, i) => { const t = i / 8; return [lerp(ux - 0.1, 2 * h.um - ux + 0.1, t), Lb + 0.28 * Math.sin(t * Math.PI), 0]; }), Z3), SEC.slab, [0.15, 0.12], { split: 8, hard: () => !low }); yield;
    for (const e of [-1, 1]) { const u = e < 0 ? ux : 2 * h.um - ux; B.loft('bone', rail(curve([[u - e * -0.02, Lb - 1.35, 0], [u - e * 0.28, Lb - 0.62, 0], [u - e * 0.75, Lb - 0.16, 0], [u - e * 1.5, Lb + 0.02, 0]], 8), Z3), SEC.slab, (t) => [0.13 * (1 - 0.35 * t), 0.1], {}); B.loft('bone', rail([[u - e * 3.2, Lb + 0.2, 0], [u - e * 2.6, lerp(Lb, yK, 0.5), 0], [h.um - e * -1 * 0.3, yK - 0.3, 0]], Z3), SEC.rod4, [0.07, 0.1], {}); }
    yield;
  }, { hold: [[ux - 1.2, Lb, 0], [2 * h.um - ux + 1.2, Lb, 0], [h.um, h.topMid + 0.4, 0]] });
  yield* B.module('line', h.bays.filter((b) => b.i % 3 === 1).slice(0, -1).map((b) => byS(b.s)), function* () { for (const [k, r] of [[0.2, 0.05], [0.26, 0.035], [0.74, 0.05], [0.8, 0.035]]) { const u = lerp(ux, 2 * h.um - ux, k), y = Lb + 0.28 * Math.sin(k * Math.PI) - 0.2; B.rope('sinew', hang([u, y, 0], [u, y, 3 * p], 0.32, B.n(10, 5)), r, { radial: 5 }); } yield; });
  yield* gables(B, h, 'stern', function* () { yield* sternLight(B, 0, f + 5.35, Math.min(1.35, (h.topMid - f) * 0.17), C, { ribs: 8 }); for (const e of [-1, 1]) for (let i = 0; i < 4; i++) { const t = 0.5 + i * 0.32, a = Math.PI / 2 - e * t; B.loft('bone', rail(curve([[Math.cos(a) * 1.7, f + 5.35 + Math.sin(a) * 1.7, 0.16], [Math.cos(a) * 2.7, f + 5.5 + Math.sin(a) * 2.2, 0.26], [e * (3.1 + i * 0.95), Math.min(h.ceil(h.um + e * (3.1 + i * 0.95)) + 0.1, f + 8 - i * 0.75), 0.12]], B.n(8, 4)), Z3), SEC.slab, (q) => [0.14, 0.13 * (1 - 0.3 * q)], {}); } yield; });
  yield* hangLamps(B, h, lp, { kind: 'cage', col: C }); yield* portals(B, h, 'wood', C); yield* walls(B, h, { every: 2, pil: function* (b, K) { const X = [[-0.34, 0], [-0.32, 0.9], [-0.1, 1], [0.1, 1], [0.32, 0.9], [0.34, 0]]; relief(b, 'bone', [0, 0.35, 0.4, K.H - 0.2, K.top], X, [1, 1, 0.82, 0.82, 1], { hard: () => !K.low }); head(b, K, 'bone', 0.36, { shafts: 2, len: 1.3 }); if (!K.low) for (let y = 0.6; y < K.H; y += 0.45) boss(b, 'stud', [0.225, y, 0], X3, 0.055); yield; }, pw: 0.36, bays: [bayStrakes(7, { mat: 'chitin' }), bayBones({ shelves: 4 })], turn: 1 });
}

// ---- the Well Hall: a cistern - pendants of stone-grey bone hang where its columns would have stood, iron hoops round them, arches leaping between, water-light above
function* wellHall(B, h) {
  const C = [0.16, 1, 0.86], f = h.feet, low = B.low, yP = f + 5.0, us = [h.um - h.wide * 0.17, h.um + h.wide * 0.17], every = Math.max(1, Math.round(4 / h.pitch)), S = h.bays.filter((b) => b.i % every === 1 % every), dS = every * h.pitch, crownY = (u) => h.ceil(u) - 0.45; kits(B, 'stud', 'knuckle', 'band');
  for (const b of S) for (const u of us) B.lamp([u, yP - 0.5, b.s], 3.2, 0.7); yield;
  const arcTo = (a, b, y0, y1, yc, k = 12) => Array.from({ length: k + 1 }, (_, i) => { const t = i / k, w = Math.sin(t * Math.PI); return [t, lerp(a, b, 0.5 - 0.5 * Math.cos(t * Math.PI)), lerp(y0, y1, t) + (yc - lerp(y0, y1, t)) * w ** 0.8]; });
  yield* B.module('groin', S.map((b) => byS(b.s)), function* () {
    // across: from the wall's corbel to the first pendant, over the middle, and down again
    const Q = [[h.u0 + 0.2, us[0] - 0.12, f + 3.5, yP + 0.55], [us[0] + 0.12, us[1] - 0.12, yP + 0.55, yP + 0.55], [us[1] + 0.12, h.u1 - 0.2, yP + 0.55, f + 3.5]];
    for (const [a, b, y0, y1] of Q) { const P = arcTo(a, b, y0, y1, crownY((a + b) / 2) - 0.1, B.n(14, 9)).map((q) => [q[1], Math.min(q[2], h.ceil(q[1]) - 0.3), 0]); B.loft('bone', rail(P, Z3), SEC.keel, (t) => [0.2, 0.2 + 0.07 * (2 * t - 1) ** 2], { split: 4 }); yield; }
    for (const [u, w] of [[h.u0, 1], [h.u1, -1]]) B.loft('bone', rail([[u - w * 0.05, f + 2.95, 0], [u + w * 0.08, f + 3.15, 0], [u + w * 0.2, f + 3.4, 0], [u + w * 0.24, f + 3.62, 0]], Z3), SEC.slab, (t) => [0.1 + 0.18 * t, 0.2 + 0.16 * t], { cap: 3 });
    // the pendants: a turned drop of bone, two iron hoops with their bolts, a ring of light under the lowest
    for (const u of us) {
      const yT = h.ceil(u) + 0.02; B.loft('bone', rail([yT, yT - 0.35, yT - 0.9, yP + 0.75, yP + 0.5, yP + 0.42, yP + 0.1, yP + 0.02, yP - 0.12].map((y) => [u, y, 0]), X3), ringSec(8, 1, TAU / 16), (t, i) => [1.0, 0.66, 0.44, 0.4, 0.56, 0.44, 0.42, 0.52, 0.3][i], { cap: 2 }); yield;
      for (const y of [yP + 0.26, (yT + yP) / 2 + 0.1]) { B.loft('metal', rail([y - 0.09, y - 0.09, y + 0.09, y + 0.09].map((q, i) => [u, q + (i === 0 ? 0.01 : i === 3 ? -0.01 : 0), 0]), X3), ringSec(B.n(12, 8)), (t, i) => [0.4, 0.5, 0.5, 0.4][i], {}); if (!low) for (let k = 0; k < 8; k++) { const a = (k + 0.5) / 8 * TAU; boss(B, 'stud', [u + Math.cos(a) * 0.49, y, Math.sin(a) * 0.49], [Math.cos(a), 0, Math.sin(a)], 0.055); } }
      B.loft('glow', rail(Array.from({ length: 13 }, (_, k) => [u + Math.cos(k / 12 * TAU) * 0.36, yP - 0.13, Math.sin(k / 12 * TAU) * 0.36]), Y3), SEC.rod3, 0.03, { gi: 0.75, col: C }); B.halo([u, yP - 0.3, 0], 1.15, C, 0.26); yield;
    }
  }, { hold: [[h.u0 - 0.6, f + 3.4, 0], [h.u1 + 0.6, f + 3.4, 0], [h.um, h.topMid + 0.4, 0]] });
  // along: from pendant to pendant, with the wall's own line of arches
  yield* B.module('aisle', S.slice(0, -1).map((b) => byS(b.s)), function* () {
    for (const u of us) { const P = arcTo(0.1, dS - 0.1, yP + 0.6, yP + 0.6, crownY(u) - 0.05, B.n(12, 8)).map((q) => [u, q[2], q[1]]); B.loft('bone', rail(P, neg(X3)), SEC.keel, [0.17, 0.17], { split: 4 }); }
    yield; for (const [u, w] of [[h.u0 + 0.42, 1], [h.u1 - 0.42, -1]]) { const P = arcTo(0.1, dS - 0.1, f + 3.6, f + 3.6, f + 5.0, B.n(12, 8)).map((q) => [u, q[2], q[1]]); B.loft('bone', rail(P, neg(X3)), SEC.keel, [0.13, 0.16], { split: 4 }); } yield;
    // the water's light on the vault: slow bright lines, crossing
    if (!low) { const R = seeded(23); for (let i = 0; i < 9; i++) { const u0 = lerp(h.u0 + 2, h.u1 - 2, R()), P = []; for (let k = 0; k <= 7; k++) { const t = k / 7, u = clamp(u0 + 0.9 * Math.sin(t * 5 + i * 1.7) + (t - 0.5) * 1.6, h.u0 + 0.6, h.u1 - 0.6); P.push([u, h.ceil(u) - 0.03, dS * t]); } B.loft('glow', rail(P, Y3), [[0, 1], [0, -1]], (t) => 0.05 + 0.035 * Math.sin(t * 9 + i), { open: true, gi: 0.22, col: C }); } }
    yield;
  }, { hold: [[h.um, h.topMid + 0.4, dS / 2]] });
  // the mains along both haunches: iron pipe in flanges, a wheel on every length
  wheelKit(B, 'valve', 0.34, { spokes: 5 }); for (const [u, w] of [[h.u0 + 0.62, 1], [h.u1 - 0.62, -1]]) { const m = Math.round(h.len / 0.5), y = f + 3.42; B.loft('metal', rail(Array.from({ length: m + 1 }, (_, i) => [u, y, lerp(h.s0 - 0.05, h.s1 + 0.05, i / m)]), X3), ringSec(B.n(9, 6)), (t, i) => (i % 4 < 1 ? 0.27 : 0.19), { split: Math.round(m / 3), gi: 0.4 }); yield; for (const b of S) B.put('valve', mat([u + w * 0.3, y + 0.3, b.s + dS / 2], [Z3, Y3, neg(X3)]), {}); yield; }
  // the outfalls: a mouth of iron in either end wall, its shutter's blades turned nearly shut on the light behind them
  const RO = Math.min(1.5, (h.topMid - f - 3.6) * 0.36); yield* gables(B, h, 'fall', function* () {
    const y = f + 3.55 + RO * 1.3, n = B.n(30, 14); wallRing(B, 'metal', 0, y, 0.24, RO * 1.16, [0.17, 0.26], n, { sec: SEC.beam }); wallRing(B, 'bone', 0, y, 0.18, RO * 1.42, [0.12, 0.2], n, { sec: SEC.slab }); if (!low) for (let k = 0; k < 12; k++) { const a = (k + 0.5) / 12 * TAU; boss(B, 'stud', [Math.cos(a) * RO * 1.16, y + Math.sin(a) * RO * 1.16, 0.48], Z3, 0.07); } yield;
    for (let k = 0; k < 6; k++) { const v = lerp(-0.78, 0.78, k / 5), w = Math.sqrt(1 - v * v) * RO; bar(B, 'metal', [-w, y + v * RO, 0.2], [w, y + v * RO, 0.2], [0, 0.82, 0.57], RO * 0.14, 0.03); } B.loft('glow', rail([[0, y, 0.04], [0, y, 0.07]], X3), ringSec(B.n(16, 9)), RO, { cap: 2, gi: 0.42, col: C }); B.disc([0, y, 0.6], X3, Y3, RO * 2, RO * 2, C, 0.26); yield;
    for (const e of [-1, 1]) { B.loft('metal', rail(curve([[e * RO * 1.3, y + RO * 0.55, 0.2], [e * RO * 2.1, y + RO * 0.75, 0.34], [e * RO * 2.5, y + RO * 1.5, 0.34], [e * RO * 2.55, h.ceil(h.um + e * RO * 2.55) + 0.05, 0.34]], B.n(12, 6)), Z3), ringSec(B.n(9, 6)), (t, i) => (i % 5 === 1 ? 0.3 : 0.22), { gi: 0.35 }); } yield;
  });
  yield* portals(B, h, 'iron', C); yield* walls(B, h, { every, pil: pilIron(), bays: [bayPipes({ mats: ['metal', 'bone'], r: [0.12, 0.07, 0.13, 0.07, 0.12] }), bayVents(8)], turn: 1 });
}

// ---- the Night Ward: ribs that spring low and soft, curtains of cord between them, a few small lights like stars
function* nightWard(B, h) {
  const C = [0.3, 0.45, 1], L = archLine(h, { y: 3.32, top: 1.1, e: 2.05, n: 26 }), F = crown(L), f = h.feet, low = B.low; kits(B, 'knuckle', 'band', 'stud'); B.lamp([h.um, h.topMid - 2.2, h.s0 + h.len * 0.3], 7, 0.3); B.lamp([h.um, h.topMid - 2.2, h.s0 + h.len * 0.75], 7, 0.3); yield;
  yield* arches(B, h, 'rib', L, function* () { aRib(B, L, 'cart', SEC.rib, 0.2, 0.27, { foot: 0.45, knob: 3 }); yield; spandrel(B, h, L, 'cart', 0.09, [0.2, 0.32, 0.5, 0.68, 0.8]); corbels(B, L, 'cart', 0.24, 0.8); yield; }, { foot: ['cart', 0.27, 0.36] });
  // the curtains: three lines of cords along the ward, each cord its own length
  const m = low ? 8 : 22, us = [0.2, 0.39, 0.61, 0.8]; yield* between(B, h, 'cord', function* () {
    for (let c = 0; c < us.length; c++) { const u = lerp(h.u0, h.u1, us[c]); for (let i = 0; i < m; i++) { const s = h.pitch * (i + 0.5) / m, w = 0.13 * Math.sin(i * 1.3 + c), y1 = Math.max(f + 3.2, heightAt(L, u) - 0.2 - 1.15 * Math.abs(Math.sin((i / m + 0.5 * (c % 2)) * Math.PI)) - 0.35 * ((i * 5 + c) % 4) / 3), y0 = h.ceil(u) + 0.02; B.loft(i % 5 === 2 ? 'bone' : 'sinew', rail([[u + w, y0, s], [u + w * 1.2, lerp(y0, y1, 0.6), s], [u + w, y1, s]], X3), SEC.rod3, (t) => (i % 5 === 2 ? 0.026 : 0.017) * (1 + 0.8 * smooth(0.9, 1, t)), { gi: 0.6 }); } yield; }
  });
  yield* between(B, h, 'fold', function* () { strips(B, L, h.pitch, 'flesh', [[0.04, 0.2, 0.16], [0.2, 0.36, 0.2], [0.36, 0.5, 0.22], [0.5, 0.64, 0.22], [0.64, 0.8, 0.2], [0.8, 0.96, 0.16]], { up: 0.75, edge: 0.05, gi: 0.35 }); yield; });
  const R = seeded(91); for (let i = 0; i < (low ? 14 : 46); i++) { const u = lerp(h.u0 + 1.5, h.u1 - 1.5, R()), s = lerp(h.s0 + 0.8, h.s1 - 0.8, R()), y = Math.min(h.ceil(u) - 0.12, heightAt(L, u) + 0.3), k = R(); if (!B.free([u, y, s])) continue; B.disc([u, y, s], X3, Z3, 0.05 + 0.05 * k, 0.05 + 0.05 * k, [0.7, 0.8, 1], 0.9); if (k > 0.6) B.halo([u, y - 0.05, s], 0.45, C, 0.18); }
  { const m2 = Math.round(h.len / (low ? 0.9 : 0.45)), y = L[L.length >> 1][1] - 0.02; B.loft('cart', rail(Array.from({ length: m2 + 1 }, (_, i) => [h.um, y, lerp(h.s0 - 0.04, h.s1 + 0.04, i / m2)]), X3), ringSec(B.n(9, 6)), (t, i) => (i % 2 ? 0.34 : 0.24), { split: Math.round(m2 / 4), gi: 0.3 }); yield; }
  yield* gables(B, h, 'moon', function* () { const y = f + 5.0, R = 1.25, n = B.n(30, 14); for (const [r, k] of [[R * 1.5, 0.16], [R * 1.24, 0.2], [R * 1.0, 0.16]]) wallRing(B, 'cart', 0, y, 0.12, r, [k, k * 0.95], n, { sides: 7 }); yield; B.loft('glow', rail([[0, y, 0.05], [0, y, 0.08]], X3), ringSec(B.n(18, 9)), R * 0.94, { cap: 2, gi: 0.24, col: C }); B.disc([0, y, 0.4], X3, Y3, R * 2.6, R * 2.6, C, 0.24); for (let i = 0; i < (low ? 5 : 11); i++) { const x = lerp(-R * 0.9, R * 0.9, i / (low ? 4 : 10)); B.rope('sinew', [[x * 1.25, y + R * 2.1, 0.3], [x, y + 0.4, 0.34], [x, y - R * (0.6 + 0.5 * ((i * 3) % 5) / 5), 0.3]], 0.018, { radial: 3 }); } yield; });
  yield* portals(B, h, 'cart', C); yield* walls(B, h, { pil: pilCart(0.42), bays: [bayRibs({ back: 'chitin' }), bayNiche()], turn: 1 });
}

// ---- the Deep Rock: here the carapace ends - its last ribs stand by the door, beyond them raw rock, held up by pit props, with crystal in its seams
function* deepRock(B, h) {
  const C = [0.62, 0.82, 1], f = h.feet, low = B.low, R = seeded(h.seed), d = h.doors.find((q) => q.side === 's0' || q.side === 's1'), away = d && d.side === 's1' ? -1 : 1, sD = away < 0 ? h.s1 : h.s0, lp = lampLight(B, h, { kind: 'cage', drop: 1.0, reach: 4.2, k: 0.8 }); kits(B, 'stud', 'knuckle', 'band');
  const far = (s) => Math.abs(s - sD) / h.len, L = archLine(h, { y: 3.2, top: 0.45, e: 2.5 }), F = crown(L);
  // the last of the carapace: ribs, the farthest one broken off
  const near = h.bays.filter((b) => far(b.s) < 0.36); yield* B.module('rib', near.map((b) => byS(b.s)), function* () { aRib(B, L, 'chitin', SEC.rib, 0.18, 0.24, { foot: 0.4, knob: 3 }); corbels(B, L, 'chitin', 0.24, 0.8); yield; });
  const end = h.bays.filter((b) => far(b.s) >= 0.36).sort((a, b) => far(a.s) - far(b.s))[0];
  if (end) for (const [a, b] of [[0, 0.24], [0.86, 1]]) { const P = part(L, a, b).map((p) => [p[0], p[1], end.s]); if (P.length > 2) B.loft('chitin', rail(P, Z3), SEC.rib, (t) => { const k = a ? t : 1 - t; return [0.05 + 0.17 * k, 0.07 + 0.22 * k]; }, {}); }
  yield;
  // the rock: great facets hanging under the vault, none like the next, flat-faced
  const nu = low ? 9 : 14, ns = low ? 9 : 15, G = []; for (let i = 0; i <= ns; i++) { G.push([]); for (let j = 0; j <= nu; j++) { const u = lerp(h.u0 - 0.05, h.u1 + 0.05, clamp((j + (j && j < nu ? (R() - 0.5) * 0.7 : 0)) / nu)), s = lerp(h.s0 - 0.05, h.s1 + 0.05, clamp((i + (i && i < ns ? (R() - 0.5) * 0.7 : 0)) / ns)), k = smooth(0.24, 0.5, far(s)), dr = 0.1 + k * (0.15 + 1.25 * R() ** 2.2); G[i].push([u, Math.max(f + 3.3, h.ceil(u) - (j === 0 || j === nu ? 0.4 : dr) - (j === 0 || j === nu ? k * 1.2 * R() : 0)), s]); } }
  for (let i = 0; i < ns; i++) { for (let j = 0; j < nu; j++) { const a = G[i][j], b = G[i][j + 1], c = G[i + 1][j], e = G[i + 1][j + 1], v = (i * 3 + j) % 2; for (const T of v ? [[a, b, c], [b, e, c]] : [[a, b, e], [a, e, c]]) B.skin('chitin', 2, 2, (p, q) => (p === 0 ? (q ? T[1] : T[0]) : T[2]), { gi: 0.05 }); } yield; }
  // the props: a post in the wall's face under each end of a heavy beam, wedges over it
  const y = h.topSide - 0.75, B1 = h.bays.filter((b) => far(b.s) > 0.38 && b.i % 2 === 0); yield* B.module('prop', B1.map((b) => byS(b.s)), function* () { B.loft('bone', rail(Array.from({ length: 9 }, (_, i) => [lerp(h.u0 - 0.05, h.u1 + 0.05, i / 8), y + 0.06 * Math.sin(i * 2.1), 0]), Z3), ringSec(B.n(8, 5), 1.05), (t, i) => 0.25 + 0.03 * Math.sin(i * 3.7), { split: 8 }); yield; for (const e of [-1, 1]) { const u = e < 0 ? h.u0 : h.u1; B.loft('bone', rail([[u - e * 0.05, f + 3.1, 0], [u - e * 0.35, f + 3.5, 0], [u - e * 1.9, y - 0.1, 0]], Z3), ringSec(B.n(7, 5)), 0.17, { cap: 3 }); for (const k of [0.32, 0.5, 0.68]) bar(B, 'bone', [lerp(h.u0, h.u1, k) + e * 0.12, y + 0.2, 0], [lerp(h.u0, h.u1, k) + e * 0.12, y + 0.95, 0], Z3, 0.09, 0.2); B.loft('metal', rail([[u - e * 0.62, y - 0.3, 0], [u - e * 0.62, y + 0.02, 0.3], [u - e * 0.62, y + 0.3, 0], [u - e * 0.62, y + 0.02, -0.3], [u - e * 0.62, y - 0.3, 0]], X3), SEC.rod4, [0.03, 0.1], {}); } yield; }, { hold: [[h.u0 - 0.6, y, 0], [h.u1 + 0.6, y, 0], [h.um, h.topMid + 0.4, 0]] });
  // the crystal: sheaves of cut prisms from the vault and the wall's head
  const prism = (p, v, l, r) => { const F1 = rail([p, add3(p, v, l * 0.74), add3(p, v, l)]); B.loft('resin', F1, ringSec(5, 0.8), (t, i) => r * [0.75, 1, 0.04][i], { hard: () => true, gi: 0.9, col: C }); };
  for (let i = 0; i < (low ? 4 : 11); i++) { const s = sD + away * h.len * lerp(0.42, 0.97, R()), e = R() < 0.5 ? -1 : 1, wall = i % 3 !== 0, u = wall ? (e < 0 ? h.u0 + 0.1 : h.u1 - 0.1) : lerp(h.u0 + 3, h.u1 - 3, R()), yy = wall ? f + 3.6 + R() * 2 : h.ceil(u) - 0.35, k = low ? 3 : 7; for (let j = 0; j < k; j++) { const a = R() * TAU, w = 0.25 + 0.5 * R(), v = wall ? [-e, 0.55 * (R() - 0.35), w * Math.cos(a)] : [w * Math.cos(a), -1, w * Math.sin(a)], l = Math.hypot(...v); prism([u + (wall ? 0 : 0.2 * Math.cos(a)), yy + (wall ? 0.35 * (R() - 0.5) : 0.2), s + 0.3 * Math.sin(a)], v.map((q) => q / l), (0.45 + 0.75 * R()) * (j ? 1 : 1.35), 0.07 + 0.07 * R()); } B.halo([u - (wall ? e * 0.5 : 0), yy - (wall ? 0 : 0.5), s], 0.95, C, 0.14); yield; }
  yield* hangLamps(B, h, lp, { kind: 'cage', col: [1, 0.86, 0.62], glow: 0.26 }); yield* portals(B, h, 'iron', C); yield* walls(B, h, { pil: function* (b, K) { halfRound(b, 'bone', 0, [[0, 0.265], [0.2, 0.25], [1.4, 0.21], [2.6, 0.24], [K.top, 0.26]], b.n(8, 5)); if (!K.low) for (const y1 of [0.5, 2.5]) b.loft('metal', rail([[0.01, y1, -0.29], [0.2, y1, -0.2], [0.268, y1, 0], [0.2, y1, 0.2], [0.01, y1, 0.29]], Y3), SEC.rod4, [0.012, 0.06], {}); yield; }, bays: [bayRock(7), bayRock(19), bayRock(31)], turn: 1 });
}

// ---- the Mill Hall: the race of a mill - an axle for a keel in bearings of bone, cogs on it, corbels like the teeth of a rack; hard low light from the sides
function* millHall(B, h) {
  const C = [1, 0.74, 0.26], f = h.feet, low = B.low, y = h.topMid - 1.12, L = archLine(h, { y: 3.95, top: 0.22, e: 3.6 }), ev = h.pitch < 2.5 ? 2 : 1, W0 = f + 3.42; kits(B, 'stud', 'band', 'knuckle');
  const side = []; for (const e of [-1, 1]) for (const b of h.bays) if (b.i % ev === 1 % ev) side.push([e < 0 ? h.u0 + 0.55 : h.u1 - 0.55, W0 + 0.45, b.s + h.pitch * 0.5 * ev, e]); for (const q of side) B.lamp([q[0], q[1], q[2]], 3.4, 0.95); for (const k of [0.3, 0.72]) B.lamp([h.um, y - 1.1, lerp(h.s0, h.s1, k)], 3.2, 0.55); yield;
  yield* arches(B, h, 'arch', L, function* () { aRib(B, L, 'metal', SEC.beam, 0.13, 0.15, { foot: 0.2, hard: () => !low }); yield; for (const e of [-1, 1]) B.loft('bone', rail([[h.um + e * 1.05, h.topMid + 0.03, 0], [h.um + e * 0.86, y + 0.42, 0], [h.um + e * 0.42, y - 0.12, 0], [h.um + e * 0.02, y - 0.46, 0]], Z3), SEC.band, (t) => [0.15, 0.2 - 0.05 * t], {}); B.loft('metal', rail([-0.24, -0.2, -0.13, 0.13, 0.2, 0.24].map((s) => [h.um, y, s]), X3), ringSec(B.n(14, 8)), (t, i) => [0.36, 0.5, 0.5, 0.5, 0.5, 0.36][i], {}); if (!low) for (let k = 0; k < 6; k++) { const a = (k + 0.5) / 6 * TAU; for (const s of [-1, 1]) boss(B, 'stud', [h.um + Math.cos(a) * 0.42, y + Math.sin(a) * 0.42, s * 0.22], [0, 0, s], 0.055); } yield; }, { pick: (b) => b.i % ev === 1 % ev, foot: ['metal', 0.18, 0.2] });
  B.loft('metal', rail(Array.from({ length: 9 }, (_, i) => [h.um, y, lerp(h.s0 - 0.05, h.s1 + 0.05, i / 8)]), X3), ringSec(B.n(12, 7)), 0.3, { split: 8, gi: 0.25 }); yield;
  // the cogs: a great one on the axle, two small ones it drives, their shafts out to the walls
  wheelKit(B, 'cog', 1.0, { teeth: low ? 12 : 20, spokes: 6, mat: 'metal' }); const big = Math.min(0.98, (h.topMid - 0.2 - y) / 1.05, 1.1); for (const k of [0.3, 0.72]) { const s = lerp(h.s0, h.s1, k); B.put('cog', mat([h.um, y, s], null, [big, big, 1.3]), {}); for (const e of [-1, 1]) { const r = big * 0.55, u = h.um + e * (big + r) * 1.08; B.put('cog', mat([u, y - 0.12, s], [0, 0, 0.16], [r, r, 1.1]), {}); B.loft('metal', rail([[u, y - 0.12, s - 0.45], [u, y - 0.12, s + 0.45]], X3), ringSec(7), 0.09, { cap: 3 }); for (const q of [-0.38, 0.38]) B.loft('bone', rail([[u, y - 0.32, s + q], [u + e * 0.05, y + 0.3, s + q], [u + e * 0.1, h.ceil(u) + 0.03, s + q]], Z3), SEC.rod4, [0.1, 0.07], {}); } yield; }
  // the corbels: a rack of teeth along both walls, and a shaft in it
  const nT = low ? 2 : 4; yield* B.module('teeth', spans(h).flatMap((b) => [mat([h.u0, 0, b.s]), mat([h.u1, 0, b.s + h.pitch], [neg(X3), Y3, neg(Z3)])]), function* () { B.loft('metal', rail([[0.1, W0 + 0.02, 0], [0.1, W0 + 0.02, h.pitch]], Y3), SEC.slab, [0.17, 0.12], {}); for (let i = 0; i < nT; i++) { const s = h.pitch * (i + 0.5) / nT; B.loft('bone', rail([[-0.02, W0 - 0.02, s], [0.24, W0, s], [0.56, W0 + 0.06, s]], Y3), [[-1, -1], [-1, 1], [1, 1], [1, -1]], (t) => [0.2 - 0.07 * t, 0.17 - 0.06 * t], { hard: () => true, cap: 2 }); } B.loft('metal', rail([[0.2, W0 - 0.27, 0], [0.2, W0 - 0.27, h.pitch]], X3), ringSec(B.n(8, 5)), 0.08, { gi: 0.35 }); yield; }, { hold: [[-0.4, W0, h.pitch / 2]] });
  // the light: slots of brass-bright glow low on the walls, their sheets of dusty air leaning across the race
  yield* B.module('slot', side.map(([, , s, e]) => (e < 0 ? mat([h.u0, 0, s]) : mat([h.u1, 0, s], [neg(X3), Y3, neg(Z3)]))), function* () { const y1 = W0 + 0.5; B.loft('metal', rail([[0.14, y1 + 0.02, -0.5], [0.14, y1 + 0.02, 0.5]], Y3), [[1, -1], [1, 1], [-0.7, 1], [-0.7, 0.2], [0.5, 0.2], [0.5, -1]], [0.16, 0.2], { hard: () => true }); B.loft('glow', rail([[0.17, y1 - 0.02, -0.44], [0.17, y1 - 0.02, 0.44]], Y3), SEC.rod4, [0.06, 0.05], { gi: 0.95, col: C }); B.disc([0.25, y1 - 0.02, 0], Z3, Y3, 0.95, 0.6, C, 0.4); if (!low) for (const [a, k] of [[-0.42, 0.16], [-0.7, 0.13]]) for (const t of [-0.35, 0, 0.35]) B.disc([0.2, y1, t], [0, Math.cos(a) * 0.12, 1], [Math.cos(a), Math.sin(a), 0], 0.7, 4.8, C, k * 0.6, 0.5, 1); yield; });
  { const yG = Math.max(W0 + 1.15, (W0 + 0.5 + h.topMid) / 2), RG = Math.min(1.35, h.topMid - yG - 0.25, yG - W0 - 0.1); yield* gables(B, h, 'wheels', function* () { yield* wheelwork(B, 0, yG, RG, C, { lean: -0.12 }); }, { y: yG, us: h.wide > 9 ? [-h.wide * 0.27, h.wide * 0.27] : [0] }); }
  yield* portals(B, h, 'iron', C); yield* walls(B, h, { every: ev, pil: pilIron(), bays: [bayGears(), bayPipes({ mats: ['metal', 'chitin'], r: [0.12, 0.06, 0.12, 0.06, 0.12] })], turn: 1 });
}

// ---- the gut annex: one corrugated duct wound back and forth across the ceiling
function* gutAnnex(B, h) {
  const C = [1, 0.7, 0.36], f = h.feet, low = B.low, lp = lampLight(B, h, { kind: 'drum', drop: Math.max(0.5, h.topMid - f - 4.6), reach: 3.4 }); kits(B, 'band', 'stud', 'knuckle'); for (const k of [0.25, 0.75]) B.lamp([h.um, h.topMid - 2.1, lerp(h.s0, h.s1, k)], 3.4, 0.5);
  const n = Math.max(2, Math.round(h.len / 1.7)), P = [], y = (u) => h.ceil(u) - 0.62; for (let i = 0; i < n; i++) { const s = h.s0 + 0.7 + (h.len - 1.4) * i / (n - 1), e = i % 2 ? -1 : 1; for (const k of [-0.36, -0.18, 0, 0.18, 0.36]) { const u = h.um + e * k * h.wide; P.push([u, y(u), s]); } }
  const c = curve(P, low ? 110 : 330); B.rope('flesh', c, (t, i) => (i % 2 ? 0.4 : 0.31), { radial: B.n(9, 6), split: 24, gi: 0.35, side: null }); yield;
  B.rope('sinew', curve(P.map((q) => [q[0], q[1] - 0.44, q[2]]), low ? 50 : 120), 0.045, { radial: 4, split: 24 }); yield;
  yield* arches(B, h, 'tie', archLine(h, { y: 3.4, top: 0.1, e: 3.4 }), function* () { for (const k of [0.16, 0.5, 0.84]) { const u = lerp(h.u0, h.u1, k), yy = y(u); B.loft('bone', rail([[u - 0.6, h.ceil(u) + 0.02, 0], [u - 0.5, yy, 0], [u - 0.3, yy - 0.44, 0], [u + 0.3, yy - 0.44, 0], [u + 0.5, yy, 0], [u + 0.6, h.ceil(u) + 0.02, 0]], Z3), SEC.rod4, [0.045, 0.12], {}); } for (const e of [-1, 1]) { const u = e < 0 ? h.u0 : h.u1; B.loft('bone', rail(curve([[u - e * 0.02, f + 3.1, 0], [u - e * 0.2, f + 4.1, 0], [u - e * 0.7, h.ceil(u - e * 0.8) - 0.2, 0]], 6), Z3), SEC.band, [0.12, 0.2], {}); } yield; });
  yield* hangLamps(B, h, lp, { kind: 'drum', col: C }); yield* portals(B, h, 'cart', C); yield* walls(B, h, { pil: pilCart(0.42), bays: [bayDucts(3), bayRibs()], turn: 1 });
}
const quarters = (B, h) => lowKeels(B, h, { keels: [0.5], deep: 0.85, step: 3, wide: 0.3, lamp: 'cage', col: [1, 0.8, 0.5], portal: 'bone', bays: [bayPegs(), bayNiche(), bayDrawers(3)], pil: pilCluster('bone') });

// ================================================================================================= a room of a name nobody knows
// ribs on its strips (or round its dome), looms along the haunches, pipes and ribs on its walls, its lamps in cages; a very high one bound by ring beams
const anyHall = (o = {}) => function* (B, h) {
  const C = o.col || B.glow, bone = o.rib || 'bone', dark = o.dark || 'chitin', R = (h.round ? topOver(h, 0, 0) : h.topMid) - h.feet, low = B.low; kits(B, 'stud', 'knuckle', 'band'); if (!(R > 2.2)) return;
  if (h.round) {
    const at = bearings(h, 12), L = domeLine(B, h, at, { y: 3.4, r1: Math.min(2.2, h.r * 0.3), top: 0.7, e: 2.4 }), F = shell(L), y1 = L[L.length - 1][1]; B.lamp([0, y1 - 1, 0], h.r, 0.6);
    if (R > 4.4) { yield* ribs(B, h, 'rib', at, L, function* () { B.loft(bone, F, SEC.rib, (t, i) => [0.2 * (1.25 - 0.4 * t) * (i % 3 ? 1 : 1.15), 0.25 * (1.2 - 0.4 * t)], { split: 5 }); B.loft('metal', rail(beside(F, 0.26), F.B[0]), ringSec(5), 0.07, { split: 5, gi: 0.5 }); yield; }, { foot: [bone, 0.2, 0.26] }); ring(B, bone, Math.min(2.2, h.r * 0.3), y1, SEC.rib, [0.26, 0.24]); B.halo([0, y1 - 0.5, 0], 1.8, C, 0.25); }
    yield* drum(B, h, 'wall', [function* () { halfRound(B, bone, 0, [[0, 0.26], [0.3, 0.26], [0.42, 0.16], [2.6, 0.16], [2.75, 0.25], [2.95, 0.26]], B.n(7, 4)); for (const e of [-1, 1]) halfRound(B, dark, e * 0.37, [[0, 0.12], [2.9, 0.12]], 4, { gi: 0.35 }); yield; }, function* () { for (const [d, r] of [[-0.34, 0.14], [0, 0.18], [0.34, 0.14]]) halfRound(B, dark, d, [[0, r], [1.4, r * 0.85], [2.95, r]], B.n(5, 3), { gi: 0.35 }); yield; }]);
    yield* roundPortals(B, h, 'bone', C); return;
  }
  const lp = lampLight(B, h, { kind: 'cage', drop: clamp(R - 4.4, 0.1, 2.2), reach: 4, k: 0.7 });
  if (R > 4.2 && h.wide > 3) {
    const L = archLine(h, { y: R > 12 ? R - 6 : 3.3, top: R > 6 ? 0.6 : 0.3, e: 2.7 }), F = crown(L), big = h.wide > 9, k = big ? 1.25 : 1;
    yield* arches(B, h, 'arch', L, function* () { aRib(B, L, bone, SEC.rib, 0.19 * k, 0.24 * k, { foot: 0.4, knob: 4 }); corbels(B, L, bone, 0.25 * k, 0.9); yield; if (big) spandrel(B, h, L, bone, 0.09, [0.16, 0.28, 0.72, 0.84]); yield; }, { foot: [bone, 0.24 * k, 0.28 * k] });
    yield* between(B, h, 'loom', function* () { for (const [t, r, name] of [[0.2, 0.15, dark], [0.27, 0.07, 'metal'], [0.73, 0.07, 'metal'], [0.8, 0.15, dark]]) { const [p, , N] = along(F, F.len * t); B.rope(name, hang([p[0] + N[0] * (0.2 * k + r), p[1] + N[1] * (0.2 * k + r), -0.02], [p[0] + N[0] * (0.2 * k + r), p[1] + N[1] * (0.2 * k + r), h.pitch + 0.02], 0.06, B.n(5, 2)), r, { radial: B.n(7, 5), gi: 0.4 }); } yield; });
    if (big && h.topMid - L[L.length >> 1][1] > 0.3) B.loft(bone, rail(Array.from({ length: Math.max(2, Math.round(h.len / 1.5)) + 1 }, (_, i) => [h.um, L[L.length >> 1][1] + 0.05, lerp(h.s0 - 0.04, h.s1 + 0.04, i / Math.max(2, Math.round(h.len / 1.5)))]), X3), SEC.keel, (t, i) => [0.34 * (i % 2 ? 1 : 0.88), 0.26], { split: Math.max(2, Math.round(h.len / 3)) });
    // a very high room: ring beams of iron round its walls, a floor's height apart
    if (R > 9) for (let y = h.feet + 5.5; y < L[0][1] - 1; y += 5.5) for (const q of ['u0', 'u1', 's0', 's1']) { const w = h.walls[q], M = onWall(h, q, (w.lo + w.hi) / 2), hw = (w.hi - w.lo) / 2, to = (k, d) => { const v = new THREE.Vector3(k, y - h.feet, d).applyMatrix4(M); return [v.x, v.y, v.z]; }, n = Math.max(2, Math.round(hw)); B.loft('metal', rail(Array.from({ length: n + 1 }, (_, i) => to(0.12, lerp(-hw, hw, i / n))), Y3), SEC.beam, [0.12, 0.17], { split: n }); yield; }
  }
  yield* hangLamps(B, h, lp, { kind: 'cage', col: C }); yield* portals(B, h, o.portal || 'bone', C); yield* corners(B, h, dark, { top: Math.min(6, R - 0.2) });
  yield* walls(B, h, { H: Math.min(2.95, R - 0.3), over: clamp(R - 3.05, 0.02, 0.55), every: h.pitch < 2.5 ? 2 : 1, pil: o.pil || pilFlute(bone), bays: o.bays || [bayRibs(), bayPipes(), bayDucts(2)], turn: 1 });
};
// ================================================================================================= the ways between the rooms, the alcoves
// a passage takes the look of the room it leads to: slim ribs over the headroom, a pair of pipes along the haunches, that room's own walls
let WAYS = 0;                                        // (each kind's own number, by which its rooms share their pieces)
const way = (o = {}) => Object.assign(function* (B, h) {
  if (h.round) { yield* anyHall({ rib: o.rib, col: o.col })(B, h); return; }
  const f = h.feet, T = h.topMid, C = o.col || B.glow, room = T - f, big = h.len > 3.5, id = o.id || (o.id = 'w' + ++WAYS); kits(B, 'stud', 'knuckle', 'band');
  if (room > 3.75 && h.wide > 2.5) {
    const L = archLine(h, { y: 3.12, top: 0.16, side: 0.14, e: 3, n: 12 }), R = L.map((p) => [p[0] - h.um, p[1] - f, 0]), n = o.rib || 'bone'; if (big) B.lamp([h.um, T - 0.7, h.sm], 3, 0.35);
    yield* arches(B, h, 'rib', L, function* () { B.loft(n, crown(R), SEC.lean, (t, i) => { const k = (1 + 0.5 * (2 * t - 1) ** 2) * (i % 2 ? 1 : 0.88); return [0.12 * k, 0.18 * k]; }, { split: 4 }); corbels(B, R, n, 0.13, 0.45, { h: { feet: 0, u0: h.u0 - h.um, u1: h.u1 - h.um }, sec: SEC.slab }); yield; },
      { rel: true, share: id + '|rib|' + R.map((p) => p[0].toFixed(2) + ',' + p[1].toFixed(2)).join(), foot: [n, 0.17, 0.25] });
    if (big) { for (const [k, r, name, sides] of [[0.34, 0.15, o.duct || 'chitin', 6], [0.62, 0.07, 'metal', 5], [0.8, 0.05, 'sinew', 4]]) for (const e of o.one ? [-1] : [-1, 1]) { const u = (e < 0 ? h.u0 : h.u1) - e * k; if (h.ceil(u) - f < 3.6) continue; const m = Math.max(2, Math.round(h.len / 3)); B.loft(name, rail(Array.from({ length: m + 1 }, (_, i) => [u, h.ceil(u) - r - 0.08, lerp(h.s0 + 0.03, h.s1 - 0.03, i / m)]), X3), ringSec(B.n(sides, 4)), r, { split: m, gi: 0.4 }); } yield; }
  }
  if (o.portal && !B.low) yield* portals(B, h, o.portal, C);
  yield* walls(B, h, { share: id, H: Math.min(2.95, room - 0.25), over: clamp(room - 3.3, 0.02, 0.3), every: h.pitch < 2.5 ? 2 : 1, pil: o.pil || pilFlute(), bays: o.bays || [bayPipes(), bayRibs()], turn: 1 });
}, { col: o.col || null });
const WAY = {
  red: way({ col: [1, 0.36, 0.12] }), green: way({ col: [0.35, 1, 0.5], pil: pilCluster() }), wood: way({ col: [1, 0.78, 0.4], bays: [bayDrawers(3), bayPipes()] }), cold: way({ col: [0.62, 0.86, 1], rib: 'metal', sec: 'beam', pil: pilIron(), bays: [bayPipes({ mats: ['metal', 'chitin'] }), bayDucts(3)] }),
  cart: way({ col: [1, 0.76, 0.5], rib: 'cart', sec: 'band', duct: 'cart', pil: pilCart(), bays: [bayLinen(), bayNiche()] }), root: way({ col: [1, 0.36, 0.06], rib: 'chitin', pil: pilRoot([1, 0.36, 0.06]), bays: [bayRoots(), bayDucts(2)] }), organ: way({ col: [0.62, 0.36, 1], bays: [bayPipes({ mats: ['metal', 'metal'] })] }),
  coil: way({ col: [0.25, 0.85, 1], rib: 'metal', sec: 'beam', pil: pilIron(), bays: [bayStacks(2), bayPipes({ mats: ['metal', 'chitin'] })] }), thread: way({ col: [0.7, 0.55, 1], bays: [bayHarp(), bayGlass()] }), hull: way({ col: [1, 0.62, 0.18], sec: 'slab', bays: [bayStrakes()] }), water: way({ col: [0.16, 1, 0.86], pil: pilIron(), bays: [bayPipes({ mats: ['metal', 'bone'] })] }),
  night: way({ col: [0.3, 0.45, 1], rib: 'cart', sec: 'band', pil: pilCart(), bays: [bayShell('flesh')] }), rock: way({ col: [0.62, 0.82, 1], rib: 'chitin', bays: [bayRock(5), bayRock(9)] }), mill: way({ col: [1, 0.74, 0.26], rib: 'metal', sec: 'beam', pil: pilIron(), bays: [bayGears()] }), low: way({ col: [0.45, 0.8, 0.4], pil: pilIron(), bays: [bayPegs(), bayVents(8)] }),
};

// ================================================================================================= the table: hall id (or a beginning of it with *) -> how it is dressed, its glow, the vertices it may keep
// (a dress is written for a straight room or for a dome (dome: true): where a plan gives that name to the other, the plain dress takes its place)
const room = (dress, glow, vmax = 8000, way = false, dome = false) => Object.assign((B, h) => (way || dome === null || !!h.round === dome ? dress : anyHall())(B, h), { glow, vmax, way, own: true });
export const ROOMS = {
  flight_works: room(flightWorks, [0.62, 0.86, 1], 9000, false, true), atelier: room(atelier, [1, 0.78, 0.4], 9000), vault_hall: room(vaultHall, [1, 0.72, 0.36], 3500), intake: room(intake, [0.86, 1, 0.3], 9000), lavage_lane: room(lavageLane, [1, 0.8, 0.56], 8000),
  hub: room(hub, [0.3, 1, 0.5], 9000, false, true), tally_room: room(tallyRoom, [0.25, 1, 0.45], 4000), racks: room(racks, [0.45, 0.8, 0.4], 7000), pens_d1: room(pens, [0.45, 0.8, 0.4], 5000), keepers_hall: room(keepers, [0.8, 0.85, 0.4], 7000),
  sanguine: room(sanguine, [1, 0.24, 0.1], 20000), mill_gallery: room(millGallery, [1, 0.8, 0.36], 7000), lower_ward: room(lowerWard, [0.55, 1, 0.86], 8000), mending_hall: room(mendingHall, [1, 0.76, 0.42], 7000), recovery: room(recovery, [1, 0.74, 0.5], 9000),
  warm_gallery: room(warmGallery, [1, 0.38, 0.07], 10000), root_hall: room(rootHall, [1, 0.34, 0.05], 9000, false, true), cognition_vault: room(cognitionVault, [0.62, 0.36, 1], 7000, false, true),
  coil_hall: room(coilHall, [0.22, 0.84, 1], 14000), loom_hall: room(loomHall, [0.7, 0.55, 1], 10000), atelier_hands: room(atelierHands, [0.86, 0.76, 1], 4500), wright_studio: room(wrightStudio, [0.86, 0.76, 1], 5500), galley_hall: room(galleyHall, [1, 0.62, 0.18], 10000), well_hall: room(wellHall, [0.16, 1, 0.86], 10000),
  night_ward: room(nightWard, [0.3, 0.45, 1], 9000), deep_rock: room(deepRock, [0.62, 0.82, 1], 9000), mill_hall: room(millHall, [1, 0.74, 0.26], 9000), gut_annex: room(gutAnnex, [1, 0.7, 0.36], 7000), quarters_d3: room(quarters, [1, 0.8, 0.5], 6000),
};
const LINKS = {
  'atelier_hands_*': 'thread', 'atelier_*': 'wood', 'mimic_*': 'wood', 'cognition_*': 'organ', 'crown_link': 'organ', 'coil_*': 'coil', 'corr1_*': 'low', 'racks_*': 'low', 'pens_*': 'low', 'keepers_*': 'low', 'galley_well_link': 'water', 'galley_*': 'hull', 'well_*': 'water', 'gut_*': 'cart', 'hub_*': 'green', 'tally_*': 'green',
  'intake_*': 'cold', 'loom_*': 'thread', 'wright_*': 'thread', 'lower_ward_*': 'cart', 'mending_*': 'cart', 'mill_gallery_*': 'mill', 'mill_*': 'mill', 'night_*': 'night', 'ward_rock_*': 'rock', 'rock_*': 'rock', 'quarters_*': 'low', 'recovery_*': 'cart', 'arbour_*': 'cart', 'root_*': 'root', 'warm_*': 'root', 'sanguine_*': 'red', 'se_*': 'red', 'w_strip': 'low', 'vine_*': 'cart', 'ring_alcove_*': 'red', 'relay_*': 'green', 'd1_alcove*': 'green', 'd2_alcove*': 'red', 'd3_alcove*': 'coil', 'flight_*': 'cold',
};
for (const k in LINKS) ROOMS[k] = room(WAY[LINKS[k]], WAY[LINKS[k]].col, 0, true);
// (and a room no table knows)
export const ANY = { hall: room(anyHall(), [0.55, 0.9, 0.7], 8000, false, null), way: room(WAY.low, WAY.low.col, 0, true) };
