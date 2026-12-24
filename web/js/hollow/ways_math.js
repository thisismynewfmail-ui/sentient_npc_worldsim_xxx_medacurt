// The Ways' numbers (docs/hollow-kinds/ways.md; design/transport.md 3.2, 3.3): where a rail runs, how far it has travelled
// and what hangs on its slots - the same formulas, in the same order, as the server's sentient/hollow/ways_path.py, both
// held to tests/ways_vectors.json. Pure and import-free; what a frame asks hands its answers back in typed arrays.
//
// The path. A way's polygon [[x, y, z, rc], ...] with its corners rounded by arcs. At a corner that turns by a the arc wants
// w = rc * tan(a / 2) off each of its two sides (0: a sharp corner, an open way's end, a turn within 1e-6 of none or of straight
// back). Two arcs that want more of a side than it has share it in proportion, f(side) = min(1, side / (w + w')); the corner takes
// t = w * min(f(one side), f(the other)) and its radius is t / tan(a / 2); a t under 1e-9 leaves it sharp.
// Metres run along the polygon. A loop's s = 0 is where the arc of its corner 0 ends (its first straight stretch, from
// corner 0 to corner 1, begins); the last piece is corner 0's arc. An open way's s = 0 is its first point.

export const GAP = 9, EMPTIES = 7;       // one slot in nine carries no rack, one in seven dark vessels, whatever the stock
const MAX_PTS = 1024, EPS_LEN = 1e-9, EPS_TURN = 1e-6;
const fin = (v) => typeof v === 'number' && v - v === 0;

// ------------------------------------------------------------------------------------------------- the path
// {n, len, loop, kind (0 straight, 1 arc), s0, l, and per piece: p (start), t (unit tangent at the start), c (centre),
// r (radius), b (unit, from the centre to the start)} or null for a polygon that is none
export function fillet(pts, loop) {
  if (!Array.isArray(pts) || pts.length > MAX_PTS) return null;
  for (const q of pts) if (!Array.isArray(q) || !fin(q[0]) || !fin(q[1]) || !fin(q[2])) return null;
  loop = !!loop;
  const n = pts.length, m = loop ? n : n - 1, D = [], L = [];                      // (sides: i -> i + 1)
  if (n < 2 || (loop && n < 3)) return null;
  for (let i = 0; i < m; i++) {
    const a = pts[i], b = pts[(i + 1) % n], x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2], l = Math.sqrt(x * x + y * y + z * z);
    L.push(l); D.push(l > EPS_LEN ? [x / l, y / l, z / l] : [0, 0, 0]);
  }
  // what each corner's arc wants off its two sides, how much of that a side can give, what the corner takes
  const want = new Float64Array(n), turn = new Array(n).fill(null), give = new Float64Array(m), cut = new Float64Array(n), arc = new Array(n).fill(null);
  for (let i = 0; i < n; i++) {
    const rc = fin(pts[i][3]) ? pts[i][3] : 0;
    if ((!loop && (i === 0 || i === n - 1)) || rc <= 0) continue;
    const u = D[(i + m - 1) % m], v = D[i % m], c = Math.max(-1, Math.min(1, u[0] * v[0] + u[1] * v[1] + u[2] * v[2])), th = Math.acos(c);
    if (th < EPS_TURN || Math.PI - th < EPS_TURN) continue;
    const k = Math.tan(th / 2);
    turn[i] = [u, v, c, th, k]; want[i] = rc * k;
  }
  for (let i = 0; i < m; i++) { const w = want[i] + want[(i + 1) % n]; give[i] = w > L[i] ? L[i] / w : 1; }
  for (let i = 0; i < n; i++) {
    if (!turn[i]) continue;
    const [u, v, c, th, k] = turn[i], t = want[i] * Math.min(give[(i + m - 1) % m], give[i % m]), q = pts[i];
    if (t < EPS_LEN) continue;
    const r = t / k, sn = Math.sin(th), e = [q[0] - u[0] * t, q[1] - u[1] * t, q[2] - u[2] * t], w = [(v[0] - u[0] * c) / sn, (v[1] - u[1] * c) / sn, (v[2] - u[2] * c) / sn];     // (w: toward the arc's centre)
    cut[i] = t; arc[i] = [r * th, e, u, [e[0] + w[0] * r, e[1] + w[1] * r, e[2] + w[2] * r], r, [-w[0], -w[1], -w[2]]];
  }
  const kind = [], s0 = [], l = [], p = [], t = [], c = [], r = [], b = [], none = [0, 0, 0];
  let s = 0;
  const piece = (k, len, pp, tt, cc, rr, bb) => { kind.push(k); s0.push(s); l.push(len); p.push(...pp); t.push(...tt); c.push(...cc); r.push(rr); b.push(...bb); s += len; };
  for (let i = 0; i < m; i++) {
    const j = (i + 1) % n, ln = L[i] - cut[i] - cut[j], a = pts[i], d = D[i];
    if (ln > EPS_LEN) piece(0, ln, [a[0] + d[0] * cut[i], a[1] + d[1] * cut[i], a[2] + d[2] * cut[i]], d, none, 0, none);
    if (arc[j]) piece(1, ...arc[j]);
  }
  if (!kind.length || !(s > 0)) return null;
  const F = (x) => Float64Array.from(x);
  return { n: kind.length, len: s, loop, kind: Uint8Array.from(kind), s0: F(s0), l: F(l), p: F(p), t: F(t), c: F(c), r: F(r), b: F(b) };
}

// Where on an open line somebody stands who travels it to and fro and has gone S metres: out for one length, back for the next. Within
// TURN metres of an end it slows, stands and comes back (a parabola: no jump of its place or its speed), so it turns TURN / 2 short of the end.
// S and S + len are the same place on the way out and on the way back: the server sends S modulo len, whoever draws it keeps the direction it had
export const TURN = 0.8;
export function fro(S, len) {
  const a = Math.min(TURN, len / 4); let u = S % (2 * len); if (u < 0) u += 2 * len; if (u > len) u = 2 * len - u;
  if (u < a) return (u * u + a * a) / (2 * a);
  if (len - u < a) { u = len - u; return len - (u * u + a * a) / (2 * a); }
  return u;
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

// the speed the hive wants of a way, metres a clock second (the server's; for tools and tests)
export function target(k, torque, rhythm = 1, slowed = false) { return !(torque >= 0.3) ? 0 : k * (0.35 + 0.9 * torque) * (0.9 + 0.1 * rhythm) * (slowed ? 0.4 : 1); }

// ------------------------------------------------------------------------------------------------- the slots
// how many racks hang on a way of this length, and their exact spacing
export function slots(len, pitch) { const n = Math.max(1, Math.floor(len / pitch + 1e-9)); return [n, len / n]; }
// way i, slot k -> 32 bits (murmur3's finisher over the two, multiplied apart)
export function mix32(i, k) {
  let h = (Math.imul((i + 1) | 0, 0x9e3779b1) ^ Math.imul((k + 1) | 0, 0x85ebca77)) >>> 0;
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16;
  return h >>> 0;
}
// how a slot is used: -1 a gap (no rack), -2 a rack of empties, else the index in the way's mix ([[res, weight], ...])
export function slotRes(h, mix) {
  if (h % GAP === 0) return -1;
  let w = 0;
  for (let j = 0; j < mix.length; j++) w += mix[j][1];
  if (!(w > 0) || (h >>> 8) % EMPTIES === 0) return -2;
  let x = Math.floor((h & 0xfff) * w / 4096);
  for (let j = 0; j < mix.length; j++) { x -= mix[j][1]; if (x < 0) return j; }
  return mix.length - 1;
}
// the slot's threshold 0..1, and the vessels of N it shows at a stock of q (stock / cap in twentieths: 0..20)
export const slotU = (h) => (h >>> 16) / 65536;
export function shown(N, q, u) {
  const v = (q / 20 * 1.15 - u) * 3 + 0.5;
  return Math.floor(N * (v < 0 ? 0 : v > 1 ? 1 : v) + 0.5);
}
// the server's slot(i, k, mix, q, N): {gap, empties, res, u, n}; q and N a number, or {res: number}
export function slot(i, k, mix, q, N) {
  const h = mix32(i, k), j = slotRes(h, mix || []), u = slotU(h), of = (v, res) => (typeof v === 'number' ? v : v && fin(v[res]) ? v[res] : 0);
  if (j < 0) return { gap: j === -1, empties: j === -2, res: null, u, n: 0 };
  return { gap: false, empties: false, res: mix[j][0], u, n: shown(of(N, mix[j][0]), of(q, mix[j][0]), u) };
}
