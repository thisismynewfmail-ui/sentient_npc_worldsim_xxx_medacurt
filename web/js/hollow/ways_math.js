// The Ways' numbers (docs/hollow-kinds/ways.md; design/transport.md 3.2, 3.3): where a rail runs, how far it has travelled
// and what hangs on its slots - the same formulas, in the same order, as the server's sentient/hollow/ways_path.py, both
// held to tests/ways_vectors.json. Pure and import-free; what a frame asks hands its answers back in typed arrays.
//
// The path. A way's polygon [[x, y, z, rc], ...] with every corner rounded by an arc of radius rc: the arc touches both
// sides t = rc * tan(turn / 2) from the corner; t is at most half the shorter of the two sides (then the radius is
// t / tan(turn / 2)), and 0 for an open way's ends, a corner of less than 1e-6 rad and one that turns straight back.
// Metres run along the polygon. A loop's s = 0 is where the arc of its corner 0 ends (its first straight stretch, from
// corner 0 to corner 1, begins); the last piece is corner 0's arc. An open way's s = 0 is its first point.

export const GAP = 9, EMPTIES = 7;       // one slot in nine carries no rack, one in seven dark vessels, whatever the stock
const MAX_PTS = 256, EPS = 1e-9;
const fin = (v) => typeof v === 'number' && v - v === 0;

// ------------------------------------------------------------------------------------------------- the path
// {n, len, loop, kind (0 straight, 1 arc), s0, l, and per piece: p (start), t (unit tangent at the start), c (centre),
// r (radius), b (unit, from the centre to the start)} or null for a polygon that is none
export function fillet(pts, loop) {
  if (!Array.isArray(pts)) return null;
  const P = [];
  for (let i = 0; i < pts.length && i < MAX_PTS; i++) {
    const q = pts[i];
    if (!Array.isArray(q) || !fin(q[0]) || !fin(q[1]) || !fin(q[2])) return null;
    const l = P[P.length - 1];
    if (l && Math.sqrt((q[0] - l[0]) ** 2 + (q[1] - l[1]) ** 2 + (q[2] - l[2]) ** 2) < 1e-6) continue;
    P.push([q[0], q[1], q[2], fin(q[3]) && q[3] > 0 ? q[3] : 0]);
  }
  loop = !!loop;
  if (loop && P.length > 1) { const a = P[0], l = P[P.length - 1]; if (Math.sqrt((a[0] - l[0]) ** 2 + (a[1] - l[1]) ** 2 + (a[2] - l[2]) ** 2) < 1e-6) P.pop(); }
  const n = P.length;
  if (n < 2 || (loop && n < 3)) return null;
  const sides = loop ? n : n - 1, D = [], L = [];
  for (let i = 0; i < sides; i++) {
    const a = P[i], b = P[(i + 1) % n], x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2], l = Math.sqrt(x * x + y * y + z * z);
    D.push([x / l, y / l, z / l]); L.push(l);
  }
  // each corner's cut t, its turn and its radius
  const T = new Float64Array(n), R = new Float64Array(n), A = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    if (!loop && (i === 0 || i === n - 1)) continue;
    const u = D[(i + sides - 1) % sides], v = D[i % sides];
    const c = Math.min(1, Math.max(-1, u[0] * v[0] + u[1] * v[1] + u[2] * v[2])), a = Math.acos(c);
    if (!(P[i][3] > 0) || a < 1e-6 || a > Math.PI - 1e-6) continue;
    const k = Math.tan(a / 2), t = Math.min(P[i][3] * k, Math.min(L[(i + sides - 1) % sides], L[i % sides]) / 2);
    T[i] = t; R[i] = t / k; A[i] = a;
  }
  const kind = [], s0 = [], l = [], p = [], t = [], c = [], r = [], b = [];
  let s = 0;
  const piece = (k, len, pp, tt, cc, rr, bb) => { if (len <= EPS) return; kind.push(k); s0.push(s); l.push(len); p.push(...pp); t.push(...tt); c.push(...cc); r.push(rr); b.push(...bb); s += len; };
  const arc = (i) => {
    if (!(T[i] > 0)) return;
    const u = D[(i + sides - 1) % sides], v = D[i % sides], q = P[i], rr = R[i], tt = T[i], e = [q[0] - u[0] * tt, q[1] - u[1] * tt, q[2] - u[2] * tt];
    // (toward the centre: v less its part along u)
    const uv = u[0] * v[0] + u[1] * v[1] + u[2] * v[2], w = [v[0] - u[0] * uv, v[1] - u[1] * uv, v[2] - u[2] * uv], m = Math.sqrt(w[0] * w[0] + w[1] * w[1] + w[2] * w[2]);
    const N = [w[0] / m, w[1] / m, w[2] / m];
    piece(1, rr * A[i], e, u, [e[0] + N[0] * rr, e[1] + N[1] * rr, e[2] + N[2] * rr], rr, [-N[0], -N[1], -N[2]]);
  };
  for (let i = 0; i < sides; i++) {
    if (!loop && i > 0) arc(i);
    const a = P[i], d = D[i], j = (i + 1) % n;
    piece(0, L[i] - T[i] - T[j], [a[0] + d[0] * T[i], a[1] + d[1] * T[i], a[2] + d[2] * T[i]], d, [0, 0, 0], 0, [0, 0, 0]);
    if (loop) arc(j);
  }
  if (!kind.length || !(s > 0)) return null;
  const F = (x) => Float64Array.from(x);
  return { n: kind.length, len: s, loop, kind: Uint8Array.from(kind), s0: F(s0), l: F(l), p: F(p), t: F(t), c: F(c), r: F(r), b: F(b) };
}

// metres brought onto a way: round a loop, held at an open way's ends
export function wrap(s, len, loop) {
  if (!(len > 0) || !fin(s)) return 0;
  if (!loop) return s < 0 ? 0 : s > len ? len : s;
  s %= len;
  if (s < 0) s += len;
  return s >= len ? 0 : s;
}

// the point and the unit tangent at sArr[k] metres: out[o .. o + 5] = x, y, z, tx, ty, tz (the frame's way: every number in
// an array). Returns the piece it lies on
export function atI(F, sArr, k, out, o) {
  const len = F.len, s0 = sArr[k], s1 = s0 - s0 === 0 ? s0 : 0.0, s2 = F.loop ? s1 - Math.floor(s1 / len) * len : s1, s = s2 < 0 ? 0.0 : s2 > len ? len : s2;
  let lo = 0, hi = F.n - 1;
  const S = F.s0;
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (S[m] <= s) lo = m; else hi = m - 1; }
  const u = s - S[lo], j = lo * 3, p = F.p, t = F.t;
  if (F.kind[lo] === 0) {
    out[o] = p[j] + t[j] * u; out[o + 1] = p[j + 1] + t[j + 1] * u; out[o + 2] = p[j + 2] + t[j + 2] * u;
    out[o + 3] = t[j]; out[o + 4] = t[j + 1]; out[o + 5] = t[j + 2];
  } else {
    const r = F.r[lo], a = u / r, ca = Math.cos(a), sa = Math.sin(a), c = F.c, b = F.b;
    out[o] = c[j] + (b[j] * ca + t[j] * sa) * r; out[o + 1] = c[j + 1] + (b[j + 1] * ca + t[j + 1] * sa) * r; out[o + 2] = c[j + 2] + (b[j + 2] * ca + t[j + 2] * sa) * r;
    out[o + 3] = t[j] * ca - b[j] * sa; out[o + 4] = t[j + 1] * ca - b[j + 1] * sa; out[o + 5] = t[j + 2] * ca - b[j + 2] * sa;
  }
  return lo;
}
const _s = new Float64Array(1), _o = new Float64Array(6);          // (typed arrays only: one plain array handed to atI, and every later call boxes its numbers)
// the same for tools and tests: [x, y, z, tx, ty, tz]
export function at(F, s) { if (!F) return [0, 0, 0, 0, 0, 0]; _s[0] = s; atI(F, _s, 0, _o, 0); return Array.from(_o); }

// ------------------------------------------------------------------------------------------------- the motion
// dt seconds after a target was set: the speed, and the metres travelled (S0 at dt = 0). A closed form: a frame or a year
export function speed(v0, v1, tau, dt) { return dt > 0 ? (tau > 0 ? v1 + (v0 - v1) * Math.exp(-dt / tau) : v1) : v0; }
export function metres(S0, v0, v1, tau, dt) { return dt > 0 ? S0 + v1 * dt + (tau > 0 ? (v0 - v1) * tau * (1 - Math.exp(-dt / tau)) : 0) : S0; }

// ------------------------------------------------------------------------------------------------- the slots
// way i, slot k -> 32 bits (murmur3's finisher over the two, multiplied apart)
export function mix32(i, k) {
  let h = (Math.imul(i | 0, 0x9e3779b1) ^ Math.imul(k | 0, 0x85ebca77)) >>> 0;
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16;
  return h >>> 0;
}
// how a slot is used: -1 a gap (no rack), -2 a rack of empties, else the index in the way's mix ([[res, weight], ...])
export function slotRes(h, mix) {
  if (h % GAP === 0) return -1;
  if (Math.floor(h / GAP) % EMPTIES === 0) return -2;
  let w = 0;
  for (let j = 0; j < mix.length; j++) w += mix[j][1];
  if (!(w > 0)) return -2;
  let x = (h & 0xffff) % w;
  for (let j = 0; j < mix.length; j++) { x -= mix[j][1]; if (x < 0) return j; }
  return mix.length - 1;
}
// the slot's threshold 0..1, and the vessels of N it shows at a stock of q (0..1: stock / cap in twentieths)
export const slotU = (h) => (h >>> 16) / 65536;
export function shown(N, q, u) {
  const v = (q * 1.15 - u) * 3 + 0.5;
  return Math.floor(N * (v < 0 ? 0 : v > 1 ? 1 : v) + 0.5);
}
// the design's slot(i, k, mix, q): {gap, empty, res, u, f (0..1 of the rack's vessels)}
export function slot(i, k, mix, q = {}) {
  const h = mix32(i, k), j = slotRes(h, mix || []), u = slotU(h);
  if (j < 0) return { gap: j === -1, empty: j === -2, res: null, u, f: 0 };
  const res = mix[j][0], v = ((fin(q[res]) ? q[res] : 0) * 1.15 - u) * 3 + 0.5;
  return { gap: false, empty: false, res, u, f: v < 0 ? 0 : v > 1 ? 1 : v };
}
