// Hair that was moulded, stamped or spun, never grown: every nandroid's own (designs.js hair) and the fembots'.  It is built as
// the best block figures wear theirs: a shell round the head in columns a pixel wide, each ending at its own height, and over
// it thick flat locks - slabs - that lean out from the parting, cross one another and are cut off in steps; curls are blocks
// with a square curl standing on them, ringlets and plaits blocks in a row.  What hangs, swings.
//
// H: the head it goes on: {r(y) -> [half width, half depth], top, line (the hairline's height in front), ear, h, k (its scale)}.
// Pieces that swing go in kits of their own: H.swing gets {j, at, sway, side, on (the piece it hangs from)}.
import * as THREE from 'three';
import { KIND, PAT, fin, shadeHex, mixHex, tintHex, clamp, lerp, TAU } from './shop.js';

const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, lit = (f, d) => ({ ...f, sh: (f.sh || 0) + d }), snap = (v, q = 0.25) => Math.round(v / q) * q;

// ------------------------------------------------------------------------------------------------- the pieces
// a block between two corners (x0 < x1, y0 < y1, z0 < z1; z0 is the side that shows), painted as part of a lock W wide and L long whose
// upper end is at y = 0.  skip: a string of the faces not wanted: f b r l t u
function piece(K, x0, x1, y0, y1, z0, z1, f, W, L, skip = '', bev = 0) {
  const v1 = -y1 - L / 2, v0 = -y0 - L / 2, T = z1 - z0, t = Math.max(0.25, Math.round(T * 4) / 4) / 2, side = lit(f, -0.2), w = [W, L], e = [t * 2, L], no = (c) => skip.includes(c), b = Math.min(bev, (x1 - x0) * 0.3, T * 0.4), a0 = x0 + b, a1 = x1 - b, zb = z0 + b;
  if (!no('f')) {
    K.quad([a1, y1, z0], [a0, y1, z0], [a0, y0, z0], [a1, y0, z0], f, [-a1, v1, -a0, v1, -a0, v0, -a1, v0], w);
    // (its long edges broken: one takes the light, one loses it)
    if (b) { K.quad([x1, y1, zb], [a1, y1, z0], [a1, y0, z0], [x1, y0, zb], lit(f, 0.16), [-x1, v1, -a1, v1, -a1, v0, -x1, v0], w); K.quad([a0, y1, z0], [x0, y1, zb], [x0, y0, zb], [a0, y0, z0], lit(f, -0.12), [-a0, v1, -x0, v1, -x0, v0, -a0, v0], w); }
  }
  if (!no('b')) K.quad([x0, y1, z1], [x1, y1, z1], [x1, y0, z1], [x0, y0, z1], f, [x0, v1, x1, v1, x1, v0, x0, v0], w);
  if (!no('r')) K.quad([x1, y1, z1], [x1, y1, zb], [x1, y0, zb], [x1, y0, z1], side, [-t, v1, t, v1, t, v0, -t, v0], e);
  if (!no('l')) K.quad([x0, y1, zb], [x0, y1, z1], [x0, y0, z1], [x0, y0, zb], side, [-t, v1, t, v1, t, v0, -t, v0], e);
  if (!no('t')) K.quad([x1, y1, z1], [x0, y1, z1], [a0, y1, z0], [a1, y1, z0], lit(f, 0.3), [-x1, -t, -x0, -t, -x0, t, -x1, t]);
  if (!no('u')) K.quad([a1, y0, z0], [a0, y0, z0], [x0, y0, z1], [x1, y0, z1], lit(f, -0.5), [-x1, -t, -x0, -t, -x0, t, -x1, t]);
}
// how a lock is cut off: columns across it, each so much shorter
const ENDS = [[[0, 1, 0]], [[0, 0.34, 1], [0.34, 0.7, 0.5], [0.7, 1, 0]], [[0, 0.3, 0], [0.3, 0.66, 0.5], [0.66, 1, 1]], [[0, 0.28, 0.75], [0.28, 0.72, 0], [0.72, 1, 0.5]], [[0, 0.4, 0], [0.4, 0.62, 0.75], [0.62, 1, 0.25]]];
// a thick flat lock hung by the middle of its upper end: at [x, y, z], [across, long, thick]; o: {r: how it is turned, end: 0..4}
export function slab(K, at, [w, l, t], f, o = {}) {
  K.push(at[0], at[1], at[2], ...(o.r || [0, 0, 0])); const id = K.qid; if (id === null) K.qid = K.qn % 61;
  const E = ENDS[o.end ?? 1], s = Math.max(...E.map((c) => c[2])), q = -(l - s);
  const bv = Math.min(0.2, t * 0.26); piece(K, -w / 2, w / 2, q, 0, -t / 2, t / 2, f, w, l, '', bv);
  if (s) for (const [a, b, c] of E) if (c < s) piece(K, snap(lerp(-w / 2, w / 2, a), 0.05), snap(lerp(-w / 2, w / 2, b), 0.05), -(l - c), q, -t / 2, t / 2, f, w, l, 't', bv);
  K.qid = id; K.pop();
}
// a point of the head's outside at an angle (0 in front, growing to the unit's right) and a height, standing off it by e
export const on = (H, a, y, e = 0) => { const r = H.r(clamp(y, 0.1, H.top - 0.05)), s = Math.sin(a), c = Math.cos(a), k = Math.min(1 / Math.max(1e-6, Math.abs(s)), 1 / Math.max(1e-6, Math.abs(c)), 1.84 / (Math.abs(s) + Math.abs(c))); return [s * k * (r[0] + e), y, -c * k * (r[1] + e)]; };

// the shell: columns round the head, each from the crown down to hem(angle), standing off it by out(angle, t, y); a relief in blocks
export function cap(K, H, f, hem, out, o = {}) {
  const top = o.top ?? H.top, [hw, hd] = H.r(top * 0.52), A0 = o.a0 ?? -4, A1 = o.a1 ?? 4, L = Math.max(4, top * 1.02), id = K.qid, step = o.step || 1, rows = Math.ceil((top + 1) / step);
  // each side as its beholder sees it: where its upper left corner is, which way is right, which way is out
  const S4 = [[[hw, -hd], [-1, 0], [0, -1], 2 * hw], [[-hw, -hd], [0, 1], [-1, 0], 2 * hd], [[-hw, hd], [1, 0], [0, 1], 2 * hw], [[hw, hd], [0, -1], [1, 0], 2 * hd]], cols = [];
  S4.forEach(([O, U, N, len], s) => { const n = Math.max(3, Math.round(len / step)), w = len / n; for (let i = 0; i < n; i++) { const u = (i + 0.5) * w, x = O[0] + U[0] * u, z = O[1] + U[1] * u, a = Math.atan2(x, -z); cols.push({ s, i, n, w, u0: i * w, u1: (i + 1) * w, a, O, U, N }); } });
  for (const c of cols) {
    c.on = c.a >= A0 && c.a <= A1 && !(o.hole && o.hole((c.a + Math.PI) / TAU, 0.3)); c.y = snap(hem(c.a), 0.5); c.E = [];
    for (let j = 0; j < rows; j++) { const y = top - j * step - step / 2; c.E.push(!c.on || y < c.y - 0.01 || (o.hole && o.hole((c.a + Math.PI) / TAU, clamp((top - y) / top) * 0.98)) ? 0 : Math.max(0.12, snap(out(c.a, clamp((top - y) / Math.max(0.5, top - c.y)), y), 0.25))); }
  }
  const G = (c, d) => { const n = cols.length, i = cols.indexOf(c); return cols[(i + d + n) % n]; };
  for (const c of cols) {
    if (!c.on) continue; const l = G(c, -1), r = G(c, 1); K.qid = (cols.indexOf(c) * 7 + (o.id || 0)) % 61;
    const P = (u, y, e) => [c.O[0] + c.U[0] * u + c.N[0] * e, y, c.O[1] + c.U[1] * u + c.N[1] * e], q = (o.tone ? o.tone(c.a, c) : 0);
    for (let j = 0; j < rows;) {
      const e = c.E[j]; let k = j + 1; if (!e) { j++; continue; } while (k < rows && c.E[k] === e) k++;
      const y1 = top - j * step + (j ? 0 : 0), y0 = Math.max(k >= rows || !c.E[k] ? c.y : -99, top - k * step), W = c.w, v1 = (top - y1) - L / 2, v0 = (top - y0) - L / 2;
      // (the corners of the box belong to its front and back)
      const own = c.s % 2 === 0, a = c.u0 - (own && c.i === 0 ? e : 0), b = c.u1 + (own && c.i === c.n - 1 ? e : 0), g = lit(f, q), sd = lit(f, q - 0.22), W2 = snap(b - a, 0.5) || W;
      K.quad(P(a, y1, e), P(b, y1, e), P(b, y0, e), P(a, y0, e), g, [-W2 / 2, v1, W2 / 2, v1, W2 / 2, v0, -W2 / 2, v0], [W2, L]);
      const wall = (n) => { if (!n) return true; for (let i = j; i < k; i++) if ((n.s === c.s ? n.E[i] : 0) < e - 0.01) return true; return false; }, T = Math.max(0.5, snap(e, 0.5));
      if (wall(l)) K.quad(P(a, y1, 0), P(a, y1, e), P(a, y0, e), P(a, y0, 0), sd, [-T / 2, v1, T / 2, v1, T / 2, v0, -T / 2, v0], [T, L]);
      if (wall(r)) K.quad(P(b, y1, e), P(b, y1, 0), P(b, y0, 0), P(b, y0, e), sd, [-T / 2, v1, T / 2, v1, T / 2, v0, -T / 2, v0], [T, L]);
      if (j > 0 && c.E[j - 1] < e) K.quad(P(a, y1, 0), P(b, y1, 0), P(b, y1, e), P(a, y1, e), lit(f, q + 0.25), [-W / 2, -T / 2, W / 2, -T / 2, W / 2, T / 2, -W / 2, T / 2]);
      if ((c.E[k] || 0) < e) K.quad(P(a, y0, e), P(b, y0, e), P(b, y0, 0), P(a, y0, 0), lit(f, q - 0.5), [-W / 2, -T / 2, W / 2, -T / 2, W / 2, T / 2, -W / 2, T / 2]);
      j = k;
    }
  }
  // the crown
  K.qid = 5 + (o.id || 0); const e = snap(out(0, 0, top), 0.25) || 0.25;
  if (o.crown !== 0) K.box(0, top + e / 2, 0, hw * 2 + e * 2, e, hd * 2 + e * 2, lit(f, 0.12), { ch: 0, skip: ['bottom'], f: { front: lit(f, 0.24), back: lit(f, 0.2), left: lit(f, 0.1), right: lit(f, 0.1) } });
  K.qid = id;
}
// a thick flat lock along a path, mitred where it bends, its outer edges broken, its end cut in steps.  size: (t) -> [across, thick];
// o: {up: which way is out, f: (t) -> finish, end: how it is cut (ENDS; -1 square), cut: by how much}
export function strand(K, pts, size, f, o = {}) {
  const P = pts.map((p) => new THREE.Vector3(...p)), n = P.length, up = new THREE.Vector3(...(o.up || [0, 0, -1])), L = [0]; for (let i = 1; i < n; i++) L.push(L[i - 1] + P[i].distanceTo(P[i - 1]));
  const E = ENDS[o.end ?? 1] || null, cut = E ? o.cut ?? 0.9 : 0, all = L[n - 1] + cut, H = Math.max(0.5, Math.round(all * 4) / 4), id = K.qid, dir = (i) => P[Math.min(n - 1, i + 1)].clone().sub(P[Math.max(0, i - 1)]).normalize(), R = [];
  if (id === null) K.qid = K.qn % 61; let W0 = 0; for (let i = 0; i < n; i++) W0 = Math.max(W0, size(i / (n - 1), i)[0]); const W = Math.max(0.5, Math.round(W0 * 4) / 4);
  let N0 = up;
  for (let i = 0; i < n; i++) {
    // (which way is out is carried along from the last bend, so a lock that turns right over does not twist)
    const d = dir(i); let N = N0.clone().addScaledVector(d, -N0.dot(d)); if (N.lengthSq() < 1e-5) N = new THREE.Vector3(1, 0, 0).addScaledVector(d, -d.x); N.normalize(); N0 = N; const X = d.clone().cross(N), [a, b] = size(i / (n - 1), i), hw = a / 2, ht = b / 2, bv = Math.min(0.22, ht * 0.5, hw * 0.4);
    // (opened out at a bend, so the lock keeps its thickness through it)
    let m = 1; if (i && i < n - 1) { const c = P[i].clone().sub(P[i - 1]).normalize().dot(P[i + 1].clone().sub(P[i]).normalize()); m = Math.min(1.35, 1 / Math.sqrt(Math.max(0.3, (1 + c) / 2))); }
    const q = { d, N, X, hw, ht, bv, m, k: [1, 1] }; q.at = (r, t) => { t *= m * q.k[t < 0 ? 0 : 1]; return [P[i].x + X.x * r + N.x * t, P[i].y + X.y * r + N.y * t, P[i].z + X.z * r + N.z * t]; };
    R.push(Object.assign(q, { poly: [[hw - bv, ht], [-hw + bv, ht], [-hw, ht - bv], [-hw, -ht], [hw, -ht], [hw, ht - bv]], v: L[i] / all * H - H / 2 }));
  }
  // (round a sharp bend a thick lock is thinner on the inside: two of its sections may meet there, never cross)
  for (let i = 0; i < n - 1; i++) for (const s of [0, 1]) {
    const A = R[i], B = R[i + 1], g = P[i + 1].clone().sub(P[i]), t = s ? 1 : -1, over = () => { const a = A.at(0, t * A.ht), b = B.at(0, t * B.ht); return (b[0] - a[0]) * g.x + (b[1] - a[1]) * g.y + (b[2] - a[2]) * g.z < g.lengthSq() * 0.06; };
    for (let j = 0; j < 18 && over(); j++) { A.k[s] *= 0.88; B.k[s] *= 0.88; }
  }
  const T = [0, 1, 2, 3, 2, 1];
  for (let i = 0; i < n - 1; i++) {
    const A = R[i], B = R[i + 1], g = o.f ? o.f((i + 0.5) / (n - 1), i) : f;
    for (let e = 0; e < 6; e++) {
      const p = A.poly[e], q = A.poly[(e + 1) % 6], r = B.poly[(e + 1) % 6], s2 = B.poly[e], a = A.at(...p), b = A.at(...q), c = B.at(...r), d = B.at(...s2), side = T[e] === 2 && e !== 1 && e !== 5;
      const kind = e === 0 ? 0 : e === 1 || e === 5 ? 1 : e === 3 ? 3 : 2, ny = (a[1] + d[1] - b[1] - c[1]), tone = kind === 0 ? 0 : kind === 1 ? (ny < 0 ? 0.16 : ny > 0 ? -0.12 : 0.05) : kind === 2 ? -0.2 : -0.3; void side;
      const u = (v2) => (kind === 2 ? v2[1] : -v2[0]), w = kind === 2 ? Math.max(0.25, Math.round(A.ht * 8) / 4) : W; K.quad(a, b, c, d, lit(g, tone), [u(p), A.v, u(q), A.v, u(r), B.v, u(s2), B.v], [w, H]);
    }
  }
  const A = R[0], Z = R[n - 1], fan = (r, up2, g) => { const p = r.poly.map((x) => r.at(...x)), q = up2 ? [[0, 5, 2, 1], [5, 4, 3, 2]] : [[5, 0, 1, 2], [4, 5, 2, 3]]; for (const c of q) K.quad(p[c[0]], p[c[1]], p[c[2]], p[c[3]], g); };
  fan(A, true, lit(o.f ? o.f(0, 0) : f, 0.12)); const lf = o.f ? o.f(1, n - 2) : f; fan(Z, false, lit(lf, -0.4));
  if (E) for (const [a, b, c] of E) { const l = cut * (1 - c); if (l < 0.05) continue; const x1 = Z.hw - a * 2 * Z.hw, x0 = Z.hw - b * 2 * Z.hw, q = (r, t, y) => { const p = Z.at(r, t); return [p[0] + Z.d.x * y, p[1] + Z.d.y * y, p[2] + Z.d.z * y]; }, h = Z.ht * 0.96, v1 = Z.v + l / all * H, ds = [[-x1, -x0, h, h], [0, 0, 0, 0]]; void ds;
    K.quad(q(x1, h, 0), q(x0, h, 0), q(x0, h, l), q(x1, h, l), lf, [-x1, Z.v, -x0, Z.v, -x0, v1, -x1, v1], [W, H]); K.quad(q(x0, -h, 0), q(x1, -h, 0), q(x1, -h, l), q(x0, -h, l), lit(lf, -0.3), [x0, Z.v, x1, Z.v, x1, v1, x0, v1], [W, H]);
    K.quad(q(x0, h, 0), q(x0, -h, 0), q(x0, -h, l), q(x0, h, l), lit(lf, -0.2), [-h, Z.v, h, Z.v, h, v1, -h, v1], [h * 2, H]); K.quad(q(x1, -h, 0), q(x1, h, 0), q(x1, h, l), q(x1, -h, l), lit(lf, -0.2), [-h, Z.v, h, Z.v, h, v1, -h, v1], [h * 2, H]); K.quad(q(x1, h, l), q(x0, h, l), q(x0, -h, l), q(x1, -h, l), lit(lf, -0.45)); }
  K.qid = id;
}
// a lock along a path, block after block
export const lock = (K, pts, w, t, f, o = {}) => K.chain(pts, typeof w === 'function' ? w : (u) => [w * (o.tip && u > 0.8 ? o.tip : 1), t], f, { ...o, n: o.n || pts.length - 1 });
// a block of hair with a square curl standing on its face (the -z one)
export function curl(K, x, y, z, s, f, lt, dk, r = [0, 0, 0], flip = 1) {
  K.push(x, y, z, ...r); const id = K.qid; K.qid = K.qn % 61; const a = s * 0.5, h = s * 0.24, p = -a * 0.92;
  K.box(0, 0, 0, s, s * 0.92, s * 0.9, f, { ch: s * 0.14 });
  for (const [cx, cy, w, l, g] of [[0, a * 0.72, s * 0.86, h, lt], [flip * a * 0.72, 0.02 * s, h, s * 0.62, f], [flip * a * 0.1, -a * 0.68, s * 0.62, h, dk], [-flip * a * 0.5, -a * 0.16, h, s * 0.42, f], [flip * a * 0.02, a * 0.14, s * 0.34, h, lt]]) K.box(cx, cy, p, w, l, s * 0.2, g, { ch: 0 });
  K.qid = id; K.pop();
}
// a corkscrew: blocks in a row, each turned on from the last
function ringlet(K, p, len, f, lt, o = {}) { const w = o.w || 1.25, n = Math.max(3, Math.round(len / (w * 0.86))), d = o.dir || 1; for (let i = 0; i < n; i++) { const a = i * 1.1 * d + (o.a || 0), k = i === n - 1 ? 0.7 : 1, y = p[1] - (i + 0.5) * len / n; K.box(p[0] + Math.sin(a) * 0.28 + (o.dx || 0) * i / n, y, p[2] - Math.cos(a) * 0.28 + (o.dz || 0) * i / n, w * k, len / n * 1.12, w * k, i % 2 ? lt : f, { ch: 0.12, r: [0, a * 0.5, d * 0.2] }); } }
// a plait: blocks that lean one way and the other
function plait(K, path, w, f, lt, n) { for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, p = along(path, t), k = t > 0.84 ? 0.74 : 1, s = i % 2 ? 1 : -1; K.box(p[0] + s * 0.16, p[1], p[2], w * k, w * 0.74 * k, w * 0.9 * k, i % 2 ? lt : f, { ch: 0.14, r: [0, 0, s * 0.36] }); } }
function along(path, t) { const m = path.length - 1, x = clamp(t) * m, i = Math.min(m - 1, Math.floor(x)), u = x - i; return [0, 1, 2].map((k) => lerp(path[i][k], path[i + 1][k], u)); }
// a roll of hair lying along x or z ('x' 'z'): a long block with the turn of it showing at both ends
function roll(K, x, y, z, R, len, f, lt, dk, ax = 'z', r = [0, 0, 0]) {
  K.push(x, y, z, ...r); if (ax === 'x') K.push(0, 0, 0, 0, Math.PI / 2, 0); K.box(0, 0, 0, R * 2, R * 1.9, len, f, { ch: R * 0.36 });
  for (const s of [-1, 1]) for (const [cx, cy, w, h, g] of [[0, R * 0.74, R * 1.5, R * 0.36, lt], [R * 0.72, 0, R * 0.36, R * 1.16, f], [0.1 * R, -R * 0.66, R * 1.1, R * 0.36, dk], [-R * 0.5, -R * 0.16, R * 0.36, R * 0.8, f], [0.04 * R, R * 0.14, R * 0.7, R * 0.36, lt]]) K.box(cx, cy, s * (len / 2 + 0.02), w, h, 0.24, g, { ch: 0 });
  if (ax === 'x') K.pop(); K.pop();
}
// a bow, folded out of flat cloth: two loops that open outward, the knot, two tails
export function bow(K, x, y, z, s, f, o = {}) {
  K.push(x, y, z, ...(o.r || [0, 0, 0])); const lt = lit(f, 0.14), dk = lit(f, -0.3);
  for (const e of [-1, 1]) {
    K.push(e * 0.3 * s, 0, 0, 0, -e * 0.24, e * 0.1);
    const Q = [[0, -0.3, -0.22], [1.5, -0.86, -0.34], [0, 0.3, -0.22], [1.5, 0.86, -0.34], [0, -0.3, 0.22], [1.5, -0.86, 0.34], [0, 0.3, 0.22], [1.5, 0.86, 0.34]].map((p) => [p[0] * e * s, p[1] * s, p[2] * s]), M = e > 0 ? Q : [1, 0, 3, 2, 5, 4, 7, 6].map((i) => Q[i]);
    K.hexa(M, f, { ch: 0, f: { top: lt, bottom: dk, [e > 0 ? 'right' : 'left']: dk } }); K.pop();
    if (o.tails !== 0) { const T = o.tails || 1.6; K.push(e * 0.18 * s, -0.2 * s, 0.05 * s, 0.08 + (o.lean || 0), 0, e * 0.26); piece(K, -0.42 * s, 0.42 * s, -T * s, 0, -0.1 * s, 0.1 * s, f, 0.84 * s, T * s); piece(K, e > 0 ? -0.42 * s : 0, e > 0 ? 0 : 0.42 * s, -(T + 0.36) * s, -T * s, -0.1 * s, 0.1 * s, f, 0.84 * s, T * s); K.pop(); }
  }
  K.box(0, 0, 0, 0.7 * s, 0.76 * s, 0.66 * s, lt, { ch: 0.08 * s });
  return K.pop();
}

// ================================================================================================= the styles
export function buildHair(S, H, style) {
  const K = S.J('head'), g = S.g, k = H.k || 1, sh = (g.hair[1] - 1) * 0.045, F = g.hair[0] % 2 ? -1 : 1, more = (g.hair[0] - 2.5) * 0.1;
  const metal = S.p.d.face === 'chrome' || style === 'helm' || style === 'stamped', hex = tintHex(S.P.h || '#6a4a30', g.hue * 0.012, 0, sh), hk = metal ? { k: KIND.chrome, gloss: style === 'helm' ? 0.62 : 0.8, paint: 0.6 } : { k: KIND.hair, gloss: 0.34, pat: [PAT.strand, 1.5, 0.34, 0] };
  const f = fin(hex, hk), dk = lit(fin(shadeHex(hex, 0.86), hk), -0.12), lt = lit(fin(mixHex(hex, '#fff0c8', 0.12), hk), 0.14), q = S.f, w = S.q > 1;
  H.swing = H.swing || []; H.hairF = f;
  const T = H.top, L = H.line, E = H.ear, [W, D] = H.r(T * 0.5), nan = S.c === 'nandroid', cloth = (hx, o = {}) => fin(hx, { k: KIND.cloth, gloss: 0.3, ...o });
  // (what is left of it when the head has had a life: whole locks gone)
  const gone = (i) => S.q <= 2 && S.n2(i * 1.37, 7.7, 11) < [0.62, 0.55, 0.26][S.q], hole = S.hole(6, 4, 12);
  // ---- the shell: how low it comes in front, at the temples, at the sides, behind
  const hemOf = (front, side, back, o = {}) => (a) => { const m = Math.abs(a), t = m < 0.72 ? front + (o.peak ? Math.abs(a) * -o.peak + o.peak * 0.36 : 0) + (o.slant ? -F * a * o.slant : 0) : m < 1.05 ? lerp(front, side, o.temple ?? 0.55) : m < 2.2 ? side : back; return t + (o.rag ?? 0.5) * ((Math.round(a * 5.1 + 40) * 7) % 3 - 1) * (m < 0.72 ? 0.5 : 1); };
  const shell = (hem, o = {}) => cap(K, H, o.f || f, (a) => hem(a) * k, typeof o.e === 'function' ? o.e : (a, t) => ((o.e ?? 0.5) + (o.vol || 0) * smooth((t - 0.1) * 1.3) * (Math.abs(a) > 0.78 ? 1 : 0.2)) * k, { hole, step: 0.8, ...o });
  // ---- locks.  Everything below is in the head's own pixels (a cube of eight): V puts it at this head's size
  const V = (p) => p.map((v) => v.map((x) => x * k)), sized = (wd, th, o = {}) => (t) => [wd * k * (t > 0.99 ? o.tip ?? 0.9 : 1), th * k * lerp(1, o.thin ?? 0.75, t)], tone = (f0, a = 0.06, b = 0.16) => (t) => lit(f0, a - b * t);
  // over the crown from the parting at x0, over its front edge, and across the brow through the points given [x, y]; z: how many deep
  const sweep = (i, x0, pts, wd, o = {}) => { if (gone(i)) return; const z = 5.0 + (o.z || 0), f0 = o.f || f; strand(K, V([[x0 * 0.8, 8.55 + (o.up || 0), -0.4], [x0, 9.05 + (o.up || 0), -3.3], ...pts.map(([x, y], n) => [x, y, -(z - (n === 0 ? 0.35 : 0))])]), sized(wd, o.t || 0.95, o), f0, { up: [0, 0.6, -0.8], end: o.end ?? (pts[pts.length - 1][0] > x0 ? 2 : 1), cut: (o.cut ?? 0.9) * k, f: tone(f0, 0.1, 0.2) }); };
  // down the side s at z (or down the back at x), through [how far out, y] ...
  const side = (i, s, z, pts, wd, o = {}) => { if (gone(i)) return; const f0 = o.f || f; strand(o.K || K, V(pts.map(([e, y, dz]) => [s * (4 + e), y, z + (dz || 0)])), sized(wd, o.t || 1.0, o), f0, { up: [s, 0.001, 0], end: o.end ?? 1 + (((i % 4) + 4) % 4), cut: (o.cut ?? 0.9) * k, f: tone(f0) }); };
  const rear = (i, x, pts, wd, o = {}) => { if (gone(i)) return; const f0 = o.f || f; strand(o.K || K, V(pts.map(([e, y, dx]) => [x + (dx || 0), y, 4 + e])), sized(wd, o.t || 1.0, o), f0, { up: [0, 0.001, 1], end: o.end ?? 1 + (((i % 4) + 4) % 4), cut: (o.cut ?? 0.9) * k, f: tone(f0) }); };
  const swing = (name, at, sway, side2, parent) => { const n = S.J(name); if (!H.swing.find((h) => h.j === name)) { n.push(-at[0], -at[1], -at[2]); H.swing.push({ j: name, at, sway, side: side2, on: parent }); } return n; };
  const Cu = (i, x, y, z, s, r, fl = 1, K2 = K) => { if (!gone(i)) curl(K2, x * k, y * k, z * k, s * k, i % 3 === 1 ? lt : i % 3 === 2 ? dk : f, lt, dk, r, fl); };
  const one = (i) => [f, lt, f, dk][((i % 4) + 4) % 4];
  switch (style) {
    case 'none': return;
    // ------------------------------------------------------------------------------------- nandroids
    case 'wavybob': case 'longwaves': {
      // waves to the jaw (or well below it): wide locks that go out and in and out again, a lock thrown across the brow from the parting
      const long = style === 'longwaves', end = long ? -4.2 : 0.2; shell(hemOf(L / k + 0.4, long ? 0.8 : 1.4, long ? 0.4 : 1.0), { e: 0.5, vol: 0.1 });
      const wave = (y0, y1, a, ph) => { const p = [], n = long ? 9 : 6; for (let i = 0; i <= n; i++) { const t = i / n; p.push([0.5 + 0.35 * t + (a + more * 0.5) * (0.5 - 0.5 * Math.cos((t * (long ? 3.1 : 2.1) + ph) * TAU / 1.0 * 0.98)), lerp(y0, y1, t), 0.22 * Math.sin((t * 2 + ph) * TAU)]); } p[0][0] = 0.45; return p; };
      for (const s of [-1, 1]) for (const [i, z, dy, ph] of [[0, -3.2, 0.3, 0], [1, -0.75, 0, 0.12], [2, 1.7, 0.4, 0.05], [3, 3.6, 0.1, 0.16]]) { const n = 'hair' + (s > 0 ? 'R' : 'L') + i, at = V([[s * 4.6, 5.4, z]])[0]; side(i + (s > 0 ? 5 : 0), s, z, wave(8.1, end + dy, 0.95, ph), i === 3 ? 1.9 : 2.5, { f: one(i + (s > 0 ? 1 : 0)), t: 1.1, K: long ? swing(n, at, 0.45, s) : K, end: 1 + (i + (s > 0 ? 1 : 0)) % 4 }); }
      for (const [i, x] of [[0, -2.6], [1, 0], [2, 2.6]]) { const at = V([[x, 5.4, 4.6]])[0]; rear(20 + i, x, wave(8.2, end - 0.1 + (i % 2) * 0.4, 0.8, i * 0.1), 2.6, { f: one(i + 1), t: 1.1, K: long ? swing('hairB' + i, at, 0.45, 0) : K }); }
      sweep(31, F * 1.1, [[-F * 0.4, 8.2], [-F * 2.4, 7.2], [-F * 4.3, 5.6]], 2.1, { f: dk, z: 0 }); sweep(30, F * 1.3, [[-F * 0.2, 8.95], [-F * 2.3, 8.25], [-F * 4.4, 6.9], [-F * 5.1, 5.5]], 2.7, { f: lt, z: 0.55, up: 0.45 });
      sweep(33, F * 1.7, [[F * 2.5, 8.1], [F * 3.7, 6.7], [F * 4.5, 5.0]], 2.0, { f: dk, z: 0 }); sweep(32, F * 1.8, [[F * 3.0, 8.7], [F * 4.6, 7.1]], 2.3, { z: 0.5, up: 0.3 }); sweep(34, F * 1.3, [[F * 0.9, 7.9], [F * 0.5, 7.1]], 1.0, { f: lt, z: 0, t: 0.6, end: 3, tip: 0.6 });
      break;
    }
    case 'curls': {
      // a cloud of big ones: over the brow, at each ear, all down the back
      shell(hemOf(L / k + 0.5, 1.4, 1.0), { e: 0.5 });
      Cu(1, F * 0.3, 8.9, -4.0, 3.3, [-0.3, 0, F * 0.1], F); Cu(2, F * 3.2, 8.2, -3.9, 2.5, [-0.2, -F * 0.3, 0.2], -1); Cu(3, -F * 2.8, 8.4, -4.0, 2.6, [-0.2, F * 0.2, -0.2], 1);
      for (const s of [-1, 1]) { const o = s > 0 ? 10 : 20, y = -s * Math.PI / 2; for (const [i, X, Y, Z, c, a] of [[0, 4.8, 7.7, -1.0, 2.7, 0.2], [1, 5.3, 5.2, -2.1, 2.9, -0.1], [2, 5.0, 2.5, -2.3, 2.7, 0.24], [3, 5.5, 3.8, 0.8, 2.9, 0], [4, 4.9, 1.0, 0.4, 2.6, -0.2], [5, 5.0, 6.6, 2.1, 2.7, 0.12], [6, 4.7, 2.0, 3.0, 2.6, 0.3]]) Cu(o + i, s * X, Y, Z, c, [0, y + (i < 3 ? s * 0.55 : 0), a], i % 2 ? 1 : -1); }
      for (const [i, X, Y, Z, c] of [[0, 0, 9.0, 0.6, 3.0], [1, 2.4, 8.7, 2.6, 2.7], [2, -2.4, 8.6, 2.6, 2.8], [3, 0, 6.8, 4.9, 3.0], [4, 2.8, 5.4, 4.9, 2.8], [5, -2.8, 5.0, 4.9, 2.8], [6, 0, 3.7, 5.1, 2.9], [7, 2.6, 2.3, 4.9, 2.7], [8, -2.6, 2.0, 4.9, 2.7], [9, 0, 0.9, 4.8, 2.6]]) Cu(30 + i, X, Y, Z, c, [i < 3 ? 1.0 : 0, Math.PI, (i % 3 - 1) * 0.16], i % 2 ? 1 : -1);
      break;
    }
    case 'coils': {
      // tight ones, dozens, and a ribbon to hold them
      shell(hemOf(L / k + 0.7, 2.4, 1.8), { e: 0.5, f: dk }); let i = 0;
      for (const [y, n, e, c] of [[7.7, 13, 0.85, 1.7], [6.2, 13, 1.2, 1.8], [4.6, 11, 1.3, 1.75], [3.0, 10, 1.05, 1.7]]) for (let j = 0; j < n; j++) { const a = -Math.PI + (j + (i++ % 2) * 0.5) * TAU / n, m = Math.abs(((a + Math.PI) % TAU + TAU) % TAU - Math.PI); if (gone(i) || (m < 0.92 && y < 7)) continue; const p = on({ ...H, r: () => [4 * k, 4 * k] }, a, y * k, e * k); K.box(p[0], p[1] + (S.n2(i, 2, 3) - 0.5) * 0.5, p[2], c * k, c * k, c * k, i % 3 === 0 ? lt : i % 3 === 1 ? f : dk, { ch: 0.28 * k, r: [S.n2(i, 1, 1) * 0.9, a + S.n2(i, 1, 2), S.n2(i, 1, 4) * 0.8] }); }
      for (let x = -2; x <= 2; x++) for (let z = -1; z <= 2; z++) if (!gone(80 + x + z * 5)) K.box(x * 1.7 * k, (9.0 + 0.4 * S.n2(x + 3, z + 3, 2)) * k, z * 1.7 * k, 1.75 * k, 1.75 * k, 1.75 * k, (x + z) % 2 ? f : lt, { ch: 0.28 * k, r: [0.3 * x, 0.4 * z, 0.2] });
      if (w) { const rb = cloth(S.P.a, { gloss: 0.35 }), p = []; for (let q2 = 0; q2 <= 8; q2++) { const a = lerp(-1.5, 1.5, q2 / 8); p.push([Math.sin(a) * 5.7, 4.6 + Math.cos(a) * 5.4, -1.8]); } strand(K, V(p), () => [1.5 * k, 0.5 * k], rb, { up: [0, 1, 0], end: -1 }); bow(K, F * 2.0 * k, 10.7 * k, -2.0 * k, 1.35 * k, rb, { r: [0.1, 0, -F * 0.3], tails: 0 }); }
      break;
    }
    case 'flip': {
      // smooth to the jaw, and there it turns out and up
      shell(hemOf(L / k + 0.6, 1.8, 1.6, { rag: 0 }), { e: 0.5, vol: 0.1 });
      const fl = (d) => [[0.45, 8.2], [0.85, 6.6], [0.95, 4.6], [0.7, 2.7], [0.95, 1.3 + d], [1.8, 0.7 + d], [2.7, 1.2 + d]];
      for (const s of [-1, 1]) for (const [i, z] of [[0, -2.95], [1, -0.1], [2, 2.75]]) side(i + (s > 0 ? 5 : 0), s, z, fl((i % 2) * 0.12), 2.8, { f: one(i), t: 1.05, thin: 0.6, end: -1, tip: 0.72 });
      for (const [i, x] of [[0, -2.8], [1, 0], [2, 2.8]]) rear(12 + i, x, fl((i % 2) * 0.12), 2.75, { f: one(i + 1), t: 1.05, thin: 0.6, end: -1, tip: 0.72 });
      sweep(31, F * 0.9, [[-F * 0.8, 8.1], [-F * 2.7, 7.0], [-F * 4.4, 5.0]], 2.1, { f: dk }); sweep(30, F * 1.0, [[-F * 0.6, 8.85], [-F * 2.6, 8.0], [-F * 4.4, 6.5], [-F * 5.1, 4.9]], 2.7, { f: lt, z: 0.55, up: 0.4 });
      sweep(33, F * 1.2, [[F * 2.3, 8.0], [F * 3.6, 6.8], [F * 4.5, 5.0]], 2.0, { f: dk }); sweep(32, F * 1.2, [[F * 2.6, 8.75], [F * 4.1, 7.4], [F * 5.0, 5.6]], 2.6, { z: 0.55, up: 0.4 });
      break;
    }
    case 'updo': {
      // swept up off the neck: a quiff across the brow that ends in a curl, and what was left tied on top, standing like a flame
      shell(hemOf(L / k + 0.7, 5.1, 2.6, { rag: 0.4, temple: 0.5 }), { e: 0.38 });
      if (!gone(1)) strand(K, V([[-F * 4.7, 6.3, -3.9], [-F * 3.9, 7.7, -5.0], [-F * 1.8, 8.5, -5.5], [F * 0.8, 8.5, -5.7], [F * 3.0, 8.4, -5.5], [F * 4.8, 9.2, -5.2], [F * 4.9, 10.6, -5.0], [F * 3.9, 11.2, -4.9]]), (t, i) => [[1.4, 1.0], [2.3, 1.7], [2.9, 2.2], [3.1, 2.4], [2.8, 2.2], [2.2, 1.9], [1.4, 1.4], [0.6, 0.7]][i].map((v) => v * k), f, { up: [0, 0.35, -1], end: -1, f: (t) => lit(t > 0.6 ? lt : f, t > 0.7 ? 0.12 : 0) });
      sweep(2, -F * 1.6, [[F * 0.4, 8.75], [F * 2.6, 8.1]], 2.0, { f: dk, up: 0.2, end: -1 });
      for (const s of [-1, 1]) { side(4 + s, s, -1.9, [[0.4, 5.3], [0.75, 6.6], [0.7, 8.0], [0.1, 9.0]], 3.4, { f: dk, t: 0.7, end: -1 }); side(7 + s, s, 1.7, [[0.4, 4.2], [0.75, 6.0], [0.7, 7.8], [0.1, 9.0]], 3.4, { t: 0.7, end: -1 }); }
      for (const [i, x] of [[0, -2.2], [1, 2.2]]) rear(14 + i, x, [[0.3, 2.4], [0.75, 4.8], [0.8, 7.2], [-0.2, 9.0]], 3.9, { f: one(i), t: 0.75, end: -1 });
      if (!gone(3)) { const Q = swing('hairB', V([[-F * 0.6, 8.6, 1.8]])[0], 0.35, 0); Q.box(-F * 0.7 * k, 9.0 * k, 1.9 * k, 2.8 * k, 0.8 * k, 2.8 * k, cloth(S.P.a, { gloss: 0.4 }), { ch: 0.1 }); strand(Q, V([[-F * 0.7, 9.0, 1.9], [-F * 1.2, 10.4, 2.4], [-F * 2.1, 12.0, 2.6], [-F * 2.4, 13.6, 2.3], [-F * 1.7, 15.0, 2.0], [-F * 2.4, 16.2, 2.5]]), (t, i) => [[2.3, 2.2], [3.3, 3.1], [3.7, 3.4], [2.9, 2.6], [1.6, 1.5], [0.4, 0.5]][i].map((v) => v * k), f, { up: [0, 0, -1], end: -1, f: (t) => lit(f, t * 0.22) }); strand(Q, V([[F * 0.3, 9.2, 2.8], [F * 0.7, 10.8, 3.5], [F * 0.3, 12.4, 3.6], [-F * 0.7, 13.6, 3.3]]), (t, i) => [[1.7, 1.6], [2.0, 1.8], [1.4, 1.3], [0.4, 0.4]][i].map((v) => v * k), lt, { up: [0, 0, 1], end: -1 }); }
      break;
    }
    case 'highpony': {
      // a fringe cut straight, in three; the rest drawn up through a band, and over, and down to the nape
      shell(hemOf(L / k + 1.0, 2.0, 1.6, { rag: 0.3 }), { e: 0.4 });
      for (let i = 0; i < 3; i++) if (!gone(4 + i)) strand(K, V([[(i - 1) * 2.5, 8.5, -0.8], [(i - 1) * 2.8, 9.0, -3.4], [(i - 1) * 2.98, 8.4, -4.95], [(i - 1) * 3.02, 7.2, -5.2], [(i - 1) * 3.02, 6.55 - Math.abs(i - 1) * 0.2, -5.05]]), () => [2.84 * k, 0.95 * k], i === 1 ? lt : f, { up: [0, 0.6, -0.8], end: [2, 3, 1][i], cut: 0.42 * k, f: tone(i === 1 ? lt : f, 0.08, 0.12) });
      for (const s of [-1, 1]) { side(8 + s, s, -3.7, [[0.4, 8.0], [0.75, 6.2], [0.8, 3.8], [0.7, 1.9]], 1.5, { t: 0.85, f: lt }); side(11 + s, s, -0.6, [[0.35, 4.6], [0.7, 6.0], [0.7, 7.8], [0, 9.0]], 4.2, { t: 0.7, f, end: -1 }); side(14 + s, s, 2.8, [[0.3, 3.2], [0.7, 5.4], [0.7, 7.6], [0, 9.0]], 2.6, { t: 0.7, f: dk, end: -1 }); }
      for (const [i, x] of [[0, -2.2], [1, 2.2]]) rear(17 + i, x, [[0.3, 2.0], [0.7, 4.8], [0.75, 7.4], [-0.4, 9.0]], 3.9, { f: one(i), t: 0.7, end: -1 });
      if (!gone(10)) {
        const A = V([[0, 8.8, 1.8]])[0], B = V([[0, 9.8, 7.2]])[0], C = V([[0, 4.6, 7.8]])[0], a = swing('hairB', A, 0.4, 0); a.box(0, 9.2 * k, 2.0 * k, 3.4 * k, 1.0 * k, 3.2 * k, cloth(S.P.a, { gloss: 0.4 }), { ch: 0.12, r: [-0.4, 0, 0] });
        strand(a, V([[0, 9.0, 1.9], [0, 10.8, 2.8], [0, 12.7, 4.0], [0, 13.0, 5.9], [0, 11.6, 7.2], [0, 9.6, 7.7]]), (t, i) => [[3.0, 2.8], [4.3, 3.8], [5.3, 4.4], [5.6, 4.4], [5.3, 4.2], [4.9, 3.9]][i].map((v) => v * k), f, { up: [0, 0.5, 1], end: -1, f: (t) => lit(f, 0.12 * Math.sin(t * 3.1)) }); strand(a, V([[-1.1, 10.4, 1.9], [-1.3, 12.8, 2.9], [-1.1, 14.6, 4.6], [-0.9, 14.6, 6.6]]), () => [1.7 * k, 0.7 * k], lt, { up: [0, 0.8, -0.6], end: 3 }); strand(a, V([[1.2, 10.4, 1.9], [1.4, 12.6, 2.9], [1.3, 14.5, 4.7]]), () => [1.5 * k, 0.6 * k], dk, { up: [0, 0.8, -0.6], end: 3 });
        // (a knot at each bend, so there is hair there whichever way it swings)
        const b = swing('hairB2', B, 0.55, 0, 'hairB'); b.ball(B[0], B[1], B[2] + 0.2 * k, [2.55 * k, 2.35 * k, 2.1 * k], lit(f, -0.03)); strand(b, V([[0, 10.0, 7.65], [0, 8.2, 8.0], [0, 6.2, 8.0], [0, 4.3, 7.8]]), (t, i) => [[4.9, 3.8], [4.6, 3.5], [4.0, 3.1], [3.4, 2.7]][i].map((v) => v * k), f, { up: [0, 0, 1], end: -1, f: (t) => lit(f, -0.04 - 0.08 * t) }); strand(b, V([[-1.2, 9.6, 9.6], [-1.3, 7.4, 9.9], [-1.1, 5.2, 9.5]]), () => [1.6 * k, 0.6 * k], lt, { up: [0, 0, 1], end: 1 });
        const c = swing('hairB3', C, 0.7, 0, 'hairB2'); c.ball(C[0], C[1], C[2], [1.8 * k, 1.6 * k, 1.5 * k], lit(f, -0.1)); strand(c, V([[0, 4.7, 7.85], [0, 2.8, 7.4], [0, 1.2, 7.2], [0, 0.3, 7.9], [0, 0.5, 9.0]]), (t, i) => [[3.4, 2.7], [2.7, 2.2], [1.9, 1.7], [1.3, 1.2], [0.4, 0.5]][i].map((v) => v * k), f, { up: [0, 0, 1], end: -1, f: (t) => lit(f, -0.12 + t * 0.2) });
      }
      break;
    }
    case 'fingerwave': case 'stamped': {
      // set in waves with a comb and a finger: ridge, trough, ridge, all the way round
      const st = style === 'stamped'; shell(hemOf(L / k + 0.5, st ? 1.0 : 1.8, st ? 0.8 : 1.8, { slant: 0.7, rag: 0 }), { e: (a, t, y) => 0.42 + ((((Math.floor(y / k * 0.62 + Math.sin(a * 2 + 0.6) * 0.6 + 8)) % 2) + 2) % 2) * 0.42 + (st ? 0.3 * t : 0) });
      const wv = (pts) => pts; void wv; sweep(30, F * 2.1, [[F * 0.3, 8.7], [-F * 1.5, 8.0], [-F * 3.2, 7.9], [-F * 4.6, 6.7], [-F * 4.9, 5.2]], 2.3, { f: lt, z: 0.3, up: 0.3 }); sweep(31, F * 2.2, [[F * 0.6, 7.9], [-F * 1.3, 7.3], [-F * 3.0, 7.1], [-F * 4.4, 5.6]], 1.6, { f: dk }); sweep(32, F * 2.5, [[F * 3.4, 8.1], [F * 4.3, 6.8], [F * 4.6, 5.1]], 2.3, { z: 0.2 });
      for (const s of [-1, 1]) Cu(5 + s, s * 4.6, 3.1, -4.1, 1.9, [0, s * -0.4, 0], s);
      if (st) for (let i = 0; i < 9; i++) { const a = -2.4 + i * 0.6; if (Math.abs(a) < 0.9 || gone(20 + i)) continue; const p = on(H, a, 1.1 * k, 1.1 * k); curl(K, p[0], p[1], p[2], 1.9 * k, i % 2 ? lt : f, lt, dk, [0, -a, 0], i % 2 ? 1 : -1); }
      break;
    }
    case 'knot': case 'lowbun': case 'parted': case 'twist': {
      const tight = style === 'knot', low = style === 'lowbun', neat = style === 'parted';
      shell(hemOf(L / k + 0.9, neat ? 3.0 : 4.6, 2.2, { peak: 1.4, rag: 0.2 }), { e: 0.38, vol: neat ? 0.2 : 0 });
      // the parting, and a wing of hair to each side of it, drawn back over the ear
      for (const s of [-1, 1]) {
        sweep(6 + s, s * 0.95, [[s * 1.7, 8.3], [s * 3.4, 7.1], [s * 4.6, 5.6]], neat ? 2.0 : 1.9, { f: s === F ? lt : f, end: -1 });
        side(9 + s, s, 0, neat ? [[0.7, 7.0, -3.7], [0.85, 5.4, -2.2], [0.8, 4.0, 0.4], [0.5, 2.9, 3.2]] : [[0.6, 7.4, -3.6], [0.8, 6.6, -1.6], [0.8, 6.0, 1.0], [0.4, 5.4, 3.4]], neat ? 3.6 : 2.6, { f: s === F ? f : lt, t: 0.75, end: -1 });
        if (low || style === 'twist') side(12 + s, s, -4.2, [[0.3, 6.4], [0.7, 4.8], [0.45, 3.2], [0.8, 1.6]], 0.7, { f: lt, t: 0.55, end: 3, tip: 0.6 });
      }
      for (const [i, x] of [[0, -2.2], [1, 2.2]]) rear(17 + i, x, tight ? [[0.3, 2.6], [0.7, 5.0], [0.75, 7.4], [-0.6, 9.0]] : [[-0.6, 9.0], [0.75, 7.4], [0.75, 5.0], [0.7, 3.0]], 3.9, { f: one(i), t: 0.7, end: -1 });
      if (gone(12)) break;
      if (style === 'twist') { strand(K, V([[0.3, 1.4, 4.7], [0.1, 3.4, 5.4], [0, 5.6, 5.6], [-0.1, 7.6, 5.0], [-0.2, 9.2, 3.4]]), (t, i) => [[1.6, 1.4], [2.8, 2.0], [3.3, 2.4], [2.7, 2.0], [1.2, 1.2]][i].map((v) => v * k), f, { up: [0, 0, 1], end: -1 }); K.box(0, 5.4 * k, 6.6 * k, 4.6 * k, 0.25, 0.25, q.brass, { ch: 0, r: [0, 0, 0.4] }); break; }
      const p = tight ? [0, 10.0, 1.6, 3.6, -0.5] : low ? [0, 2.3, 5.8, 3.4, 0] : [0, 2.2, 5.5, 2.9, 0];
      curl(K, p[0], p[1] * k, p[2] * k, p[3] * k, f, lt, dk, [p[4], Math.PI, 0], F); if (tight) curl(K, 0, 10.0 * k, 1.2 * k, 3.4 * k, f, lt, dk, [0.3, 0, 0], -F); K.box(0, (p[1] - (tight ? 1.8 : 0)) * k, (p[2] - (tight ? 0.2 : 1.4)) * k, p[3] * 0.96 * k, tight ? 0.7 * k : p[3] * 0.86 * k, tight ? p[3] * 0.94 * k : 0.6, tight ? cloth(S.P.a, { gloss: 0.5 }) : dk, { ch: 0.1 });
      break;
    }
    case 'pageboy': case 'sleekbob': case 'plainbob': case 'bob': case 'cap': case 'asym': {
      // smooth as a helmet: what differs is where it was cut
      const o = { pageboy: { l: 0.7, r: 0.7, vol: 0.55, in: 0.5, fr: 3 }, sleekbob: { l: 0.4, r: 2.4, vol: 0.2, fr: 1 }, plainbob: { l: 1.2, r: 1.2, vol: 0.34, in: 0.3, fr: 2 }, bob: { l: 0.6, r: 0.6, vol: 0.5, in: 0.2, fr: 2 }, cap: { l: 2.6, r: 2.6, vol: 0.2, fr: 3 }, asym: { l: -0.6, r: 3.4, vol: 0.4, fr: 1 } }[style];
      const lo = (a) => (a * F > 0 ? o.r : o.l), cutE = ['sleekbob', 'asym'].includes(style) ? -1 : null; shell((a) => { const m = Math.abs(a); return m < 0.72 ? L / k + 0.7 : lo(a) + 0.5; }, { e: 0.45 });
      const drop = (y1) => [[0.45, 8.2], [0.75 + o.vol * 0.5, 6.6], [0.75 + o.vol, 4.4], [0.75 + o.vol * 0.9, 2.4], [0.7 + o.vol * 0.5 - (o.in || 0), y1]];
      for (const s of [-1, 1]) for (const [i, z] of [[0, -3.1], [1, -0.4], [2, 2.5]]) side(i + (s > 0 ? 5 : 0), s, z, drop(lo(s) + (cutE ? 0 : 0.7)), 2.75, { f: one(i + (s > 0 ? 1 : 0)), end: cutE ?? (o.in ? -1 : null) ?? undefined, cut: 0.6 });
      for (const [i, x] of [[0, -2.8], [1, 0], [2, 2.8]]) rear(12 + i, x, drop(lerp(o.l, o.r, clamp(0.5 + x * F / 7)) + (cutE ? 0 : 0.7)), 2.75, { f: one(i + 2), end: cutE ?? (o.in ? -1 : null) ?? undefined, cut: 0.6 });
      if (o.fr === 3) for (let i = 0; i < 4; i++) { if (!gone(30 + i)) strand(K, V([[(i - 1.5) * 1.9, 8.5, -0.6], [(i - 1.5) * 2.1, 9.05, -3.4], [(i - 1.5) * 2.24, 8.4, -4.95], [(i - 1.5) * 2.26, 7.3, -5.2], [(i - 1.5) * 2.24, 6.6 + (i % 2) * 0.2, -5.0]]), () => [2.14 * k, 0.9 * k], i % 2 ? lt : f, { up: [0, 0.6, -0.8], end: [2, 0, 0, 1][i] || 3, cut: 0.4 * k, f: tone(i % 2 ? lt : f, 0.08, 0.12) }); }
      else { sweep(31, F * 1.8, [[F * 0.2, 8.0], [-F * 2.0, 7.2], [-F * 4.2, 5.4]], 2.0, { f: dk }); sweep(30, F * 2.0, [[F * 0.2, 8.8], [-F * 2.0, 8.1], [-F * 4.2, 6.7], [-F * 5.0, 5.0]], o.fr === 1 ? 3.1 : 2.7, { f: lt, z: 0.5, up: 0.4, end: cutE ?? undefined }); sweep(32, F * 2.4, [[F * 3.4, 8.2], [F * 4.5, 6.6], [F * 4.9, 5.0]], 2.3, { z: 0.2, end: cutE ?? undefined }); }
      if (S.d.clip && w) K.box(-F * 3.1 * k, 7.6 * k, -6.1 * k, 2.0 * k, 0.55 * k, 0.3 * k, q.brass, { ch: 0.06, r: [0, 0, -F * -0.58] });
      if (style === 'asym' && w) side(14, -F, -3.0, [[1.4, 7.6], [1.75, 5.0], [1.8, 2.0], [1.6, -0.8]], 0.8, { t: 0.4, f: { ...q.g, k: KIND.hair, glow: 0.35 }, end: -1 });
      break;
    }
    case 'ringlets': case 'long': {
      const rl = style === 'ringlets'; shell(hemOf(L / k + 0.8, 3.0, 2.8, { peak: 1.2, rag: 0.3 }), { e: 0.5, vol: 0.2 });
      for (const s of [-1, 1]) {
        sweep(9 + s, s * 0.9, [[s * 2.0, 8.0], [s * 3.5, 6.6], [s * 4.6, 4.8]], 1.9, { f: dk }); sweep(6 + s, s * 1.0, [[s * 2.5, 8.7], [s * 4.2, 7.3], [s * 5.1, 5.4]], 2.4, { f: s === F ? lt : f, z: 0.5, up: 0.35 });
        for (const [i, z] of [[0, -3.5], [1, -1.2], [2, 1.1], [3, 3.3]]) { if (gone(20 + i + s * 5)) continue; const at = V([[s * 4.8, 4.8, z]])[0], Q = swing('hair' + (s > 0 ? 'R' : 'L') + i, at, rl ? 0.75 : 0.5, s); if (rl) ringlet(Q, [at[0], at[1] + 0.5 * k, at[2]], (8.0 - i * 0.3) * k, i % 2 ? lt : f, i % 2 ? f : dk, { dir: s, a: i, w: 1.35 * k }); else side(50 + i + s * 5, s, z, [[0.6, 7.0], [0.95, 4.8], [1.1, 2.0], [0.9, -1.0], [1.1, -3.8 + i * 0.3]], 2.2, { K: Q, f: one(i) }); }
      }
      for (const [i, x] of [[0, -2.3], [1, 0], [2, 2.3]]) { if (gone(40 + i)) continue; const at = V([[x, 4.6, 4.8]])[0], Q = swing('hairB' + i, at, rl ? 0.7 : 0.5, 0); if (rl) ringlet(Q, [at[0], at[1] + 0.5 * k, at[2]], 7.6 * k, i % 2 ? lt : f, dk, { a: i, w: 1.45 * k }); else rear(60 + i, x, [[0.6, 7.2], [0.95, 4.8], [1.1, 1.6], [0.95, -1.8], [1.2, -4.8]], 2.4, { K: Q, f: one(i) }); }
      break;
    }
    case 'plaits': case 'crownbraid': {
      const cr = style === 'crownbraid'; shell(hemOf(L / k + 0.7, cr ? 3.8 : 2.6, 2.0, { peak: 1.0, rag: 0.3 }), { e: 0.42 });
      for (const s of [-1, 1]) { sweep(6 + s, s * 0.9, [[s * 2.0, 8.3], [s * 3.6, 7.2], [s * 4.7, 5.4]], 2.2, { f: s === F ? lt : f }); sweep(9 + s, s * 1.0, [[s * 1.1, 7.9], [s * 1.6, 7.0]], 0.9, { f: lt, t: 0.55, end: 3, tip: 0.6 }); side(14 + s, s, 0, [[0.5, 7.6, -3.6], [0.75, 6.0, -1.8], [0.75, 4.2, 0.2]], 3.2, { t: 0.7, end: -1, f: s === F ? f : lt }); }
      for (const [i, x] of [[0, -2.2], [1, 2.2]]) rear(17 + i, x, [[-0.4, 9.0], [0.75, 7.4], [0.75, 5.0], [0.6, 2.4]], 3.9, { f: one(i), t: 0.7, end: cr ? -1 : 1 });
      if (cr) { const n = 13; for (let i = 0; i < n; i++) { if (gone(30 + (i >> 1))) continue; const a = lerp(-1.62, 1.62, i / (n - 1)); K.box(Math.sin(a) * 5.0 * k, (4.4 + Math.cos(a) * 5.4) * k, (-1.9 + (i % 2) * 0.3) * k, 1.8 * k, 1.45 * k, 2.0 * k, i % 2 ? lt : f, { ch: 0.24 * k, r: [i % 2 ? 0.35 : -0.35, 0, -a] }); } if (w) for (const [x, c] of [[-2.6, '#7fa0d8'], [0, '#f4f0e4'], [2.6, '#7fa0d8']]) { const y = (10.1 - Math.abs(x) * 0.34) * k, z = -3.1 * k; for (const [a, b] of [[1.4, 0.46], [0.46, 1.4]]) K.box(x * k, y, z, a * k, b * k, 0.4 * k, fin(c, { gloss: 0.4 }), { ch: 0 }); K.box(x * k, y, z - 0.2 * k, 0.46 * k, 0.46 * k, 0.3 * k, q.brass, { ch: 0 }); } }
      else for (const s of [-1, 1]) { if (gone(40 + s)) continue; const n = s > 0 ? 'hairR' : 'hairL', b = V([[s * 4.7, 3.0, 0.6]])[0], Q = swing(n, b, 0.6, s), m = V([[s * 5.2, -1.4, -0.7]])[0], Z = swing(n + '2', m, 0.7, s, n); plait(Q, [b, m], 1.9 * k, f, lt, 5); plait(Z, [m, [m[0] + s * 0.1, m[1] - 4.2 * k, m[2] - 0.3]], 1.75 * k, f, lt, 5); const cb = cloth(S.P.a === '#eef1ef' ? '#8fb8d8' : S.P.a); Z.box(m[0] + s * 0.1, m[1] - 4.4 * k, m[2] - 0.3, 1.5 * k, 0.6 * k, 1.5 * k, cb, { ch: 0.06 }); bow(Z, m[0] + s * 0.1, m[1] - 4.4 * k, m[2] - 1.2 * k, 0.85 * k, cb, { tails: 1 }); slab(Z, [m[0] + s * 0.1, m[1] - 4.5 * k, m[2] - 0.3], [1.4 * k, 1.9 * k, 1.2 * k], lt, { end: 3 }); }
      break;
    }
    case 'rolls': case 'victory': {
      shell(hemOf(L / k + 0.8, 3.0, 2.8, { rag: 0.2 }), { e: 0.42 });
      for (const s of [-1, 1]) { if (!gone(3 + s)) roll(K, s * 2.3 * k, 9.4 * k, -2.0 * k, 1.7 * k, 4.8 * k, s === F ? lt : f, lt, dk, 'z', [-0.12, s * 0.18, -s * 0.12]); side(6 + s, s, 0, [[0.5, 7.4, -3.6], [0.85, 5.8, -2.0], [0.8, 4.2, 0.4], [0.6, 3.0, 3.2]], 3.6, { t: 0.8, end: -1, f: s === F ? f : lt }); }
      for (const [i, x] of [[0, -2.2], [1, 2.2]]) rear(17 + i, x, [[-0.6, 9.0], [0.75, 7.6], [0.8, 5.0], [0.8, 3.0]], 3.9, { f: one(i), t: 0.7, end: -1 });
      if (!gone(12)) roll(K, 0, 1.9 * k, 5.2 * k, 1.3 * k, 9.2 * k, f, lt, dk, 'x');
      if (nan && w) for (let i = 0; i < 3; i++) K.box((i - 1) * 2.2 * k, 8.8 * k, 2.4 * k, 0.5 * k, 0.5 * k, 0.5 * k, q.brass, { ch: 0 });
      break;
    }
    case 'kerchief': {
      // cropped, and a cloth over it knotted in front
      const cl = cloth(S.P.a, { gloss: 0.14, pat: [PAT.dots, 2, 0, 0xf4ecdc] }); cap(K, H, cl, (a) => { const m = Math.abs(a); return (m < 0.72 ? L / k + 1.0 : m < 2.3 ? 5.2 : 2.8) * k; }, () => 0.75, { hole, id: 9 }); shell(hemOf(L / k + 0.2, 3.2, 1.6), { e: 0.4, crown: 0 });
      for (let i = 0; i < 6; i++) Cu(i, (i - 2.5) * 1.6, 7.0 + (i % 2) * 0.35, -4.95, 1.65, [0, 0, (i % 3 - 1) * 0.3], i % 2 ? 1 : -1); for (const s of [-1, 1]) for (let i = 0; i < 2; i++) Cu(10 + i + s, s * 4.6, 4.5 - i * 1.6, -2.6 + i * 1.4, 1.6, [0, -s * Math.PI / 2, 0.2], s);
      if (w) { const kn = lit(cl, 0.1); for (const s of [-1, 1]) strand(K, V([[s * 0.3, 9.1, -4.0], [s * 1.3, 10.2, -4.2], [s * 2.1, 11.2, -3.8]]), (t, i) => [[1.2, 0.8], [1.6, 0.9], [0.8, 0.5]][i].map((v) => v * k), kn, { up: [0, 0.2, -1], end: -1 }); K.box(0, 9.1 * k, -4.2 * k, 1.5 * k, 1.3 * k, 1.2 * k, kn, { ch: 0.14 * k }); }
      break;
    }
    case 'tower': case 'pompadour': {
      const tall = style === 'tower'; shell(hemOf(L / k + 0.7, 3.6, 2.4, { rag: 0.2 }), { e: 0.5 });
      // drawn up off the brow over a frame, in locks, tier on tier
      for (let i = 0; i < 4; i++) if (!gone(30 + i)) strand(K, V([[(i - 1.5) * 2.1, 6.9, -4.5], [(i - 1.5) * 2.3, 8.6, -5.5], [(i - 1.5) * 2.2, 10.4, -5.2], [(i - 1.5) * 1.8, tall ? 12.0 : 11.4, -3.4], [(i - 1.5) * 1.4, tall ? 12.2 : 11.6, -0.6]]), () => [2.2 * k, 1.1 * k], i % 2 ? lt : f, { up: [0, 0.4, -1], end: -1, f: (t) => lit(i % 2 ? lt : f, -0.06 + 0.16 * t) });
      if (!gone(2)) { for (const [y, wd, h, d, z] of tall ? [[10.0, 8.2, 3.6, 6.8, 0.4], [13.0, 6.8, 2.6, 6.0, 0.6], [15.3, 5.2, 2.2, 4.8, 0.8], [17.0, 3.4, 1.4, 3.2, 1.0]] : [[9.7, 8.0, 2.8, 6.4, 0.0], [11.4, 6.2, 1.4, 5.0, 0.2]]) K.box(0, y * k, z * k, wd * k, h * k, d * k, y > 12 ? lt : f, { ch: 0.34 * k, t: [0.9, 0.9] }); if (tall) { Cu(3, -F * 1.8, 13.2, -2.9, 2.7, [-0.1, 0, F * 0.14], F); Cu(4, F * 1.6, 14.0, -2.7, 2.4, [-0.1, 0, -F * 0.2], -F); Cu(5, -F * 0.6, 16.0, -1.9, 2.1, [-0.1, 0, 0.1], F); } }
      for (const s of [-1, 1]) { for (let i = 0; i < (tall ? 3 : 2); i++) if (!gone(5 + i + s * 3)) roll(K, s * 4.9 * k, (7.8 - i * 2.05) * k, 0.2 * k, 1.0 * k, 5.6 * k, i % 2 ? lt : f, lt, dk, 'z', [0.14, 0, 0]); if (!gone(15 + s)) { const b = V([[s * 4.8, 2.4, 1.8]])[0], Q = swing('hair' + (s > 0 ? 'R' : 'L'), b, 0.75, s); ringlet(Q, [b[0], b[1] + 0.3, b[2]], 6.2 * k, f, lt, { dir: s, w: 1.4 * k }); } }
      if (w) for (let i = 0; i < (tall ? 7 : 4); i++) K.box(((i % 2 ? 2.4 : -2.2) + (S.n2(i, 1, 5) - 0.5) * 2) * k, ((tall ? 9.4 : 9.2) + i * (tall ? 0.95 : 0.5)) * k, (tall ? -6.0 + i * 0.55 : -5.9) * k, 0.55 * k, 0.55 * k, 0.5 * k, fin('#f4eef0', { k: KIND.porc, gloss: 0.9 }), { ch: 0.1 });
      break;
    }
    // ------------------------------------------------------------------------------------- fembots
    case 'crest': {
      // no hair: a cap of plates with three fins laid back over it
      shell(hemOf(L / k + 0.9, 4.6, 2.6, { rag: 0 }), { e: 0.3, f: q.s2, step: 2 });
      for (let i = 0; i < 3; i++) { if (gone(i)) continue; const x = (i - 1) * 2.3, m = i === 1 ? 1 : 0; strand(K, V([[x, 7.2, -4.6], [x, 9.1 + m * 0.4, -3.8], [x * 1.05, 9.7 + m * 1.0, -0.4], [x * 1.1, 9.2 + m * 1.3, 3.0], [x * 1.15, 8.0 + m * 1.4, 5.6]]), (t) => [0.8 * k * (1 - t * 0.4), (0.7 + m * 0.5) * k], m ? { ...q.a, glow: 0.25 } : q.s, { up: [0, 1, -0.3], end: -1 }); }
      break;
    }
    case 'wave': {
      // set for the evening: one deep wave over the brow, two at the cheek, a roll at the nape
      shell(hemOf(L / k + 0.6, 1.8, 1.6, { slant: 0.4 }), { e: 0.45, vol: 0.2 });
      sweep(31, F * 1.8, [[F * 0.2, 8.0], [-F * 2.0, 7.3], [-F * 4.0, 5.6]], 1.9, { f: dk }); sweep(30, F * 2.0, [[F * 0.4, 8.9], [-F * 1.8, 8.4], [-F * 3.9, 7.0], [-F * 4.9, 5.2], [-F * 4.6, 3.5]], 2.8, { f: lt, z: 0.5, up: 0.5, end: -1, tip: 0.6 }); sweep(32, F * 2.2, [[F * 3.3, 8.3], [F * 4.4, 6.8], [F * 4.7, 5.0]], 2.2, { z: 0.25 });
      for (const s of [-1, 1]) for (const [i, z] of [[0, -2.7], [1, 0], [2, 2.7]]) side(i + (s > 0 ? 5 : 0), s, z, [[0.45, 8.2], [0.95, 6.4], [0.6, 4.6], [1.15, 2.9], [0.8, 1.3]], 2.7, { f: one(i + (s > 0 ? 1 : 0)), end: -1, tip: 0.8 });
      for (const [i, x] of [[0, -2.7], [1, 0], [2, 2.7]]) rear(12 + i, x, [[0.45, 8.2], [0.9, 6.2], [0.7, 4.2], [0.9, 2.8]], 2.7, { f: one(i), end: -1 }); if (!gone(3)) roll(K, 0, 1.6 * k, 5.1 * k, 1.15 * k, 8.4 * k, f, lt, dk, 'x');
      break;
    }
    case 'swept': case 'wet': {
      // straight back off the forehead, in ridges a comb left
      const wet = style === 'wet'; shell(hemOf(L / k + 0.7, 3.2, wet ? 1.0 : 2.2, { rag: 0.2 }), { e: 0.4 });
      for (let i = 0; i < 5; i++) { if (gone(i)) continue; const x = (i - 2) * 1.62; strand(K, V([[x * 0.95, 6.9, -4.3], [x, 8.4, -4.7], [x * 1.02, 9.2 - Math.abs(i - 2) * 0.14, -2.6], [x * 1.02, 9.1 - Math.abs(i - 2) * 0.14, 1.6], [x * 1.04, 7.8, 4.7], [x, wet ? 3.6 : 4.6, 5.3], [x * (wet ? 0.8 : 1.0), wet ? 0.4 : 2.6, wet ? 4.9 : 5.9]]), (t) => [1.66 * k * (t > 0.95 && wet ? 0.7 : 1), 0.8 * k], i % 2 ? lt : f, { up: [0, 1, 0.1], end: wet ? 3 : -1, f: tone(i % 2 ? lt : f, 0.1, 0.24) }); }
      for (const s of [-1, 1]) side(20 + s, s, 0, [[0.4, 7.2, -3.6], [0.8, 6.0, -1.4], [0.8, 4.8, 1.4], [0.6, 3.8, 3.8]], 3.4, { t: 0.7, end: -1, f: s === F ? f : lt });
      if (wet) for (const s of [-1, 1]) K.hexa([[0, -1.4, -0.7], [0.3, -1.4, -0.7], [0, 1.2, -0.5], [0.3, 1.2, -0.5], [0.8, -1.0, 1.2], [1.1, -1.0, 1.2], [0.8, 2.0, 2.2], [1.1, 2.0, 2.2]].map((p) => [s * (4.8 + p[0]) * k, (4.0 + p[1]) * k, p[2] * k]).reduce((a, p, n) => { a[s > 0 ? n : n ^ 1] = p; return a; }, []), q.a, { ch: 0 });
      break;
    }
    case 'short': case 'crop': {
      // cut close at the sides, longer on top and pushed to one side in thick pieces
      const cr = style === 'crop'; shell(hemOf(L / k + 0.6, 3.6, 2.4), { e: 0.4 });
      for (let i = 0; i < 4; i++) { const x = (i - 1.5) * 1.9; sweep(30 + i, x, [[x - F * 0.5, 8.4], [x - F * 1.1, 7.5], [x - F * 1.6, 6.6 + (i % 2) * 0.4]], 2.05, { f: one(i), z: (i % 2) * 0.35, up: 0.2 + (i % 2) * 0.3, cut: 0.6, end: 1 + (i % 4) }); }
      for (let i = 0; i < 3; i++) if (!gone(10 + i)) strand(K, V([[(i - 1) * 2.4, 8.9, -1.6], [(i - 1) * 2.5, 9.7 + (cr ? 0.5 : 0), 0.4], [(i - 1) * 2.5, 9.2, 2.6], [(i - 1) * 2.4, 7.6, 4.7]]), () => [2.5 * k, 0.9 * k], one(i + 1), { up: [0, 1, 0.2], end: 1 + i });
      for (const s of [-1, 1]) for (const [i, z] of [[0, -2.7], [1, 0], [2, 2.7]]) side(14 + i + (s > 0 ? 5 : 0), s, z, [[0.45, 8.2], [0.8, 6.8], [0.75, 5.4 - (cr ? 0 : 0.5)]], 2.6, { f: one(i), t: 0.8, cut: 0.7 });
      for (const [i, x] of [[0, -2.6], [1, 0], [2, 2.6]]) rear(24 + i, x, [[0.45, 8.0], [0.8, 6.0], [0.7, 3.6]], 2.6, { f: one(i + 1), t: 0.8, cut: 0.8 });
      break;
    }
    case 'helm': {
      // beaten to look like hair: a helmet with wings
      shell(hemOf(L / k + 0.5, 1.2, 1.2, { rag: 0 }), { e: (a, t) => 0.5 + 0.22 * (Math.round(a * 5) % 2 ? 1 : 0) + 0.3 * t }); strand(K, V([[0, 7.0, -4.9], [0, 9.0, -4.4], [0, 9.6, -1.0], [0, 9.2, 2.6], [0, 6.8, 5.4]]), () => [1.3 * k, 0.9 * k], lt, { up: [0, 1, -0.2], end: -1 }); sweep(6, 0, [[-1.6, 8.2], [-3.4, 7.2], [-4.6, 5.0]], 1.8, { end: -1 }); sweep(7, 0, [[1.6, 8.2], [3.4, 7.2], [4.6, 5.0]], 1.8, { end: -1 });
      break;
    }
    case 'fiber': case 'veil': {
      // spun glass: lit from the root, flat bands of it
      const v = style === 'veil', gf = (t) => ({ ...f, k: KIND.glass, gloss: 0.6, glow: (v ? 0.14 : 0.24) + 0.5 * t * t, pat: null, paint: 0.4 }), lo = v ? -3.6 : 0.8; shell(hemOf(L / k + 0.7, 3.2, 2.8), { e: 0.25, f: { ...dk } });
      const band2 = (pts, wd, up, i) => { if (!gone(i)) strand(K, V(pts), () => [wd * k, 0.4 * k], f, { up, end: 1 + i % 4, f: gf }); };
      for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const z = -2.9 + i * 1.95; band2([[s * 3.2, 8.5, z * 0.8], [s * 4.5, 8.0, z], [s * 4.75, 5.4, z], [s * (4.7 + (i % 2) * 0.3), 2.8, z], [s * (4.9 + (i % 2) * 0.3), lo + (i % 2) * 0.7, z]], 1.8, [s, 0.2, 0], 40 + i + s * 5); }
      for (let i = 0; i < 4; i++) { const x = (i - 1.5) * 2.0; band2([[x * 0.8, 8.5, 3.0], [x, 7.9, 4.5], [x, 5.2, 4.75], [x, 2.4, 4.7], [x * 1.05, lo + (i % 2) * 0.6, 4.95]], 1.85, [0, 0.2, 1], 52 + i); }
      for (let i = 0; i < 4; i++) { const x = (i - 1.5) * 1.95; band2([[x * 0.8, 8.55, -1.0], [x, 8.8, -3.4], [x * 1.05, 8.2, -4.9], [x * 1.1, 6.9 - Math.abs(i - 1.5) * 0.7, -5.05]], 1.8, [0, 0.6, -0.8], 60 + i); }
      break;
    }
    default: shell(hemOf(L / k + 0.4, 2.0, 1.4), { e: 0.5 }); break;
  }
}
export { piece, lit };
