// The people's geometry: one skinned mesh a person (a draw call for the body and all that is on it, one for the face).
//
//   Profile   a part of the body as a few rings by texture row - how wide, how far forward and back. at(r), span(a, b) give the ring
//             at any row, and those between two: a sleeve or a stocking begins and ends where it likes, on any body
//   loft      what everybody is made of: blocks drawn through the rings, four flat sides to each length, every edge an edge. A curve
//             is in the outline - block after tapering block - and never in the surface; each facet has one light on it
//   tube      the same rings with a round skin over them, for the few things that are round (a barrel, a boiler, a pearl)
//   box       a plain block, tapered or turned: hair, buckles, soles
//
// Every vertex is written where it stands with the joints unturned (skin pixels, the root's frame) and follows up to four bones:
// the rings about an elbow, a knee, the waist and the neck pass from one bone to the next over a little way, so limbs bend.
//
// aSh: how much light gets to a place (a crease, under the chin, between the thighs): multiplied into the colour.
import * as THREE from 'three';
import { AU } from '../skin.js';

const EPS = 0.02;             // (skin pixels: keeps nearest sampling off the neighbouring texel)
export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
const smooth = (t) => t * t * (3 - 2 * t);

// ------------------------------------------------------------------------------------------------- a part's profile
// rings: {r, y, w, f, b, x, n, bf, bb, W, sh}: r the texture row, y in the frame of the joint the part hangs on, w the width, f the front's z
// (minus is forward), b the back's, n how square, bf, bb soft shapes on its front and back, W the bones [[name, weight], ...]
const KEYS = ['y', 'w', 'f', 'b', 'x', 'n', 'bf', 'bb', 'sh'], DEF = { x: 0, n: 2.7, bf: 0, bb: 0, sh: 1 };
export class Profile {
  // (step 0: straight from ring to ring; else a smooth curve through them, sampled that close)
  constructor(rings, step = 0) {
    this.rings = rings.map((q) => ({ ...DEF, ...q })); this.step = step;
    // the slope at each ring, by each measure (Fritsch-Carlson: none where it turns, never steeper than its neighbours allow)
    const R = this.rings, m = (this.m = {});
    for (const k of KEYS) { const d = [], s = []; for (let i = 0; i + 1 < R.length; i++) d.push((R[i + 1][k] - R[i][k]) / Math.max(1e-6, R[i + 1].r - R[i].r)); for (let i = 0; i < R.length; i++) { const a = d[Math.max(0, i - 1)], b = d[Math.min(d.length - 1, i)]; s.push(a * b <= 0 ? 0 : (2 * a * b) / (a + b)); } if (k !== 'y') { s[0] = d[0]; s[R.length - 1] = d[d.length - 1]; } m[k] = s; }
  }
  at(r) {
    const R = this.rings, N = R.length - 1;
    if (r <= R[0].r) return { ...R[0], r };
    for (let i = 1; i <= N; i++) if (r <= R[i].r) {
      const a = R[i - 1], b = R[i], h = Math.max(1e-6, b.r - a.r), t = (r - a.r) / h, t2 = t * t, t3 = t2 * t, o = { r };
      if (!this.step) { for (const k of KEYS) o[k] = a[k] + (b[k] - a[k]) * t; o.W = blend(a.W, b.W, t); return o; }
      for (const k of KEYS) { const s = this.m[k]; o[k] = (2 * t3 - 3 * t2 + 1) * a[k] + (t3 - 2 * t2 + t) * h * s[i - 1] + (-2 * t3 + 3 * t2) * b[k] + (t3 - t2) * h * s[i]; }
      o.W = blend(a.W, b.W, smooth(t)); return o;
    }
    return { ...R[N], r };
  }
  // the rings from row a to row b, close enough together for the curve to be one
  span(a, b, step = this.step) { if (!step) return [this.at(a), ...this.rings.filter((q) => q.r > a + 0.05 && q.r < b - 0.05), this.at(b)]; const n = Math.max(1, Math.ceil((b - a) / step)), out = []; for (let i = 0; i <= n; i++) out.push(this.at(a + ((b - a) * i) / n)); return out; }
  all(step) { return this.span(this.rings[0].r, this.rings[this.rings.length - 1].r, step); }
}
export function blend(A, B, t) {
  if (A === B) return A;
  const m = new Map();
  for (const [n, w] of A) m.set(n, (m.get(n) || 0) + w * (1 - t));
  for (const [n, w] of B) m.set(n, (m.get(n) || 0) + w * t);
  return [...m].filter((e) => e[1] > 0.004).sort((p, q) => q[1] - p[1]).slice(0, 4);
}
// a pair of soft shapes side by side, u -1..1 across: full a little out from the middle, less between, nothing at the edge
const pair = (u) => { const m = Math.abs(u), q = (m - 0.45) / 0.6; return Math.max(0, 1 - q * q) * (0.72 + 0.28 * Math.min(1, m / 0.4)); };

// ------------------------------------------------------------------------------------------------- the sculptor
const FACES = ['right', 'front', 'left', 'back'];
export class Sculpt {
  // bones: Map name -> {i, at: [x, y, z] (where the joint stands unturned, in the root's frame)}
  constructor(bones) {
    this.bones = bones;
    this.p = []; this.n = []; this.uv = []; this.si = []; this.sw = []; this.sh = []; this.ix = [[], []];
  }
  _w(W) {
    let i = 0, s = 0;
    const I = [0, 0, 0, 0], Q = [0, 0, 0, 0];
    for (const [n, w] of W) { const b = this.bones.get(n); if (!b || i > 3) continue; I[i] = b.i; Q[i] = w; s += w; i++; }
    if (!s) { Q[0] = 1; s = 1; }
    this.si.push(I[0], I[1], I[2], I[3]); this.sw.push(Q[0] / s, Q[1] / s, Q[2] / s, Q[3] / s);
  }
  _v(x, y, z, nx, ny, nz, u, v, W, sh) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.uv.push(u, v); this._w(W); this.sh.push(sh); return this.p.length / 3 - 1; }

  // corners in the root's frame; rect [u, v, w, h] in skin pixels; Ws the corners' bones
  quad(TL, TR, BR, BL, rect, Ws, sh = [1, 1, 1, 1], group = 0, two = false, uv = null) {
    const ax = BL[0] - TL[0], ay = BL[1] - TL[1], az = BL[2] - TL[2], dx = BR[0] - TR[0], dy = BR[1] - TR[1], dz = BR[2] - TR[2];
    let bx = TR[0] - TL[0], by = TR[1] - TL[1], bz = TR[2] - TL[2];
    if (bx * bx + by * by + bz * bz < 1e-8) { bx = BR[0] - BL[0]; by = BR[1] - BL[1]; bz = BR[2] - BL[2]; }
    const sx = ax + dx, sy = ay + dy, sz = az + dz;
    let nx = sy * bz - sz * by, ny = sz * bx - sx * bz, nz = sx * by - sy * bx;
    const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
    let u0, v0, u1, v1; if (uv) [u0, v0, u1, v1] = uv; else { const e = Math.min(EPS, Math.abs(rect[2]) / 4) * Math.sign(rect[2] || 1), f = Math.min(EPS, Math.abs(rect[3]) / 4) * Math.sign(rect[3] || 1); u0 = (rect[0] + e) / AU; u1 = (rect[0] + rect[2] - e) / AU; v0 = 1 - (rect[1] + f) / AU; v1 = 1 - (rect[1] + rect[3] - f) / AU; }
    const many = Array.isArray(Ws[0][0]), C = [TL, TR, BR, BL], UV = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], b = this.p.length / 3;
    for (let i = 0; i < 4; i++) this._v(C[i][0], C[i][1], C[i][2], nx, ny, nz, UV[i][0], UV[i][1], many ? Ws[i] : Ws, sh[i]);
    this.ix[group].push(b + 3, b + 2, b + 1, b + 3, b + 1, b);
    if (two) { for (let i = 0; i < 4; i++) this._v(C[i][0], C[i][1], C[i][2], -nx, -ny, -nz, UV[i][0], UV[i][1], many ? Ws[i] : Ws, sh[i] * 0.66); this.ix[group].push(b + 4, b + 5, b + 7, b + 5, b + 6, b + 7); }
  }

  // Blocks through rings. o: {j: the joint whose frame they are in, rings, part: {base, over: [u, v], w, h, d} and layer - or faces: {front, back, left,
  // right: [u, v, w, h] over all the rows, top, bottom} -, grow(q, t) -> how much further out it lies: a number or [sideways, forward, back, up], top,
  // bottom: capped, skip: sides left open, two: seen from inside, sh, ao(face, q) -> shade by place, front: {group, uv(r0, r1) -> [u0, v0, u1, v1]}}
  loft(o) {
    const at = this.bones.get(o.j).at, R = o.rings, P = o.part, M = R.length;
    const C = R.map((q, i) => {
      const g = o.grow ? o.grow(q, i / Math.max(1, M - 1)) : 0, A = Array.isArray(g), gx = A ? g[0] : g, gf = A ? g[1] : g, gb = A ? g[2] : g, gy = A ? g[3] || 0 : 0, w = q.w / 2 + gx, wb = (q.wb || q.w) / 2 + gx, x = at[0] + (q.x || 0), y = at[1] + q.y + gy, f = at[2] + q.f - gf, b = at[2] + q.b + gb;
      return { FR: [x + w, y, f], FL: [x - w, y, f], BL: [x - wb, y, b], BR: [x + wb, y, b], W: q.W || o.W, sh: (q.sh ?? 1) * (o.sh ?? 1), r: q.r, q };
    });
    let F; if (o.faces) F = (face, r0, r1) => { const f = o.faces[face], a = R[0].r, k = f[3] / Math.max(1e-6, R[M - 1].r - a); return [f[0], f[1] + (r0 - a) * k, f[2], (r1 - r0) * k]; }; else { const [u, v] = P[o.layer || 'base'], d = P.d, w = P.w, U = { right: [u, d], front: [u + d, w], left: [u + d + w, d], back: [u + 2 * d + w, w] }; F = (face, r0, r1) => [U[face][0], v + d + r0, U[face][1], r1 - r0]; }
    const skip = o.skip || [], SIDE = [['right', 'BR', 'FR'], ['front', 'FR', 'FL'], ['left', 'FL', 'BL'], ['back', 'BL', 'BR']];
    for (let i = 0; i + 1 < M; i++) for (const [face, a, b] of SIDE) {
      if (skip.includes(face) || (o.faces && !o.faces[face])) continue; const A = C[i], B = C[i + 1], s0 = A.sh * (o.ao ? o.ao(face, A.q) : 1), s1 = B.sh * (o.ao ? o.ao(face, B.q) : 1), fr = face === 'front' ? o.front : null;
      this.quad(A[a], A[b], B[b], B[a], fr ? null : F(face, A.r, B.r), [A.W, A.W, B.W, B.W], [s0, s0, s1, s1], fr ? fr.group || 0 : 0, o.two, fr ? fr.uv(A.r, B.r) : null);
    }
    const cap = (c, top) => { let r; if (o.faces) { r = o.faces[top ? 'top' : 'bottom']; if (!r) return; } else { const [u, v] = P[o.layer || 'base']; r = top ? [u + P.d, v, P.w, P.d] : [u + P.d + P.w, v, P.w, P.d]; } const s = [c.sh, c.sh, c.sh, c.sh]; if (top) this.quad(c.BR, c.BL, c.FL, c.FR, r, c.W, s, 0, o.two); else this.quad(c.FR, c.FL, c.BL, c.BR, r, c.W, s, 0, o.two); };
    if (o.top) cap(C[0], true); if (o.bottom) cap(C[M - 1], false);
  }

  // A round skin over rings. o: {j: the joint whose frame they are in, rings, part: {base, over: [u, v], w, h, d} and layer - or faces: {front, back, left, right:
  // [u, v, w, h] over all the rows, top, bottom} -, grow(q) -> how much further out it lies: a number or [sideways, forward, back, up], cols:
  // [side, front] how many faces to each side, skip: sides left open, top, bottom: capped, n: how square (over the rings' own), two: seen
  // from inside, sh, ao(q, x, z) -> 0..1 shade by place, map(p) -> the point moved (and flip: if that turns it inside out), flat: facets,
  // front: {group, uv(x, y) -> [u, v]}: the front on another material (the face), bump: how much of the body's soft shapes it shows}
  tube(o) {
    const at = this.bones.get(o.j).at, R = o.rings, [cs, cf] = o.cols || [2, 3], K = 2 * (cs + cf), M = R.length, P = new Float32Array(K * M * 3), N = new Float32Array(K * M * 3), cnt = [cs, cf, cs, cf], bk = o.bump ?? 1;
    for (let i = 0; i < M; i++) {
      const q = R[i], g = o.grow ? o.grow(q, i / Math.max(1, M - 1)) : 0, gs = Array.isArray(g) ? g[0] : g, gf = Array.isArray(g) ? g[1] : g, gb = Array.isArray(g) ? g[2] : g, gy = Array.isArray(g) ? g[3] || 0 : 0, n = o.n || q.n || 2.7;
      const a = q.w / 2 + gs, f = q.f - gf, b = q.b + gb, zc = (f + b) / 2, hz = (b - f) / 2; let k = 0;
      for (let s = 0; s < 4; s++) for (let c = 0; c < cnt[s]; c++, k++) {
        const t = c / cnt[s]; let bx, bz; if (s === 0) { bx = 1; bz = 1 - 2 * t; } else if (s === 1) { bx = 1 - 2 * t; bz = -1; } else if (s === 2) { bx = -1; bz = -1 + 2 * t; } else { bx = -1 + 2 * t; bz = 1; }
        const e = Math.pow(Math.pow(Math.abs(bx), n) + Math.pow(Math.abs(bz), n), -1 / n); bx *= e; bz *= e;
        let x = bx * a, z = zc + bz * hz; if (q.bf && bz < 0) z -= q.bf * bk * pair(bx) * smooth(Math.min(1, -bz * 1.15)); if (q.bb && bz > 0) z += q.bb * bk * pair(bx) * smooth(Math.min(1, bz * 1.15));
        let p = [x + (q.x || 0), q.y + gy, z]; if (o.map) p = o.map(p, q); const w = (i * K + k) * 3; P[w] = p[0] + at[0]; P[w + 1] = p[1] + at[1]; P[w + 2] = p[2] + at[2];
      }
    }
    // the light runs smoothly round and along
    const fl = o.flip ? -1 : 1;
    for (let i = 0; i < M; i++) for (let k = 0; k < K; k++) {
      const u = (Math.max(0, i - 1) * K + k) * 3, d = (Math.min(M - 1, i + 1) * K + k) * 3, l = (i * K + ((k + K - 1) % K)) * 3, r = (i * K + ((k + 1) % K)) * 3, ax = P[d] - P[u], ay = P[d + 1] - P[u + 1], az = P[d + 2] - P[u + 2], bx = P[r] - P[l], by = P[r + 1] - P[l + 1], bz = P[r + 2] - P[l + 2];
      const x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, m = (fl / (Math.hypot(x, y, z) || 1)), w = (i * K + k) * 3; N[w] = x * m; N[w + 1] = y * m; N[w + 2] = z * m;
    }
    const F = o.part ? o.part[o.layer || 'base'] : null, D = o.part ? o.part.d : 0, Wd = o.part ? o.part.w : 0, r0 = R[0].r, rn = R[M - 1].r, off = [0, D, D + Wd, 2 * D + Wd], wid = [D, Wd, D, Wd], skip = o.skip || []; let k0 = 0;
    for (let s = 0; s < 4; s++) {
      const nm = FACES[s], c = cnt[s], fr = s === 1 && o.front ? o.front : null, grp = fr ? fr.group || 0 : 0, base = this.p.length / 3; if (skip.includes(nm) || (o.faces && !o.faces[nm])) { k0 += c; continue; }
      for (let i = 0; i < M; i++) for (let j = 0; j <= c; j++) {
        const w = (i * K + ((k0 + j) % K)) * 3, q = R[i], t = clamp(j / c, 0.004, 0.996); let u, v;
        if (fr) [u, v] = fr.uv(P[w] - at[0], P[w + 1] - at[1]); else if (o.faces) { const f = o.faces[nm]; u = (f[0] + t * f[2]) / AU; v = 1 - (f[1] + clamp((q.r - r0) / Math.max(1e-6, rn - r0), 0.004, 0.996) * f[3]) / AU; } else { u = (F[0] + off[s] + t * wid[s]) / AU; v = 1 - (F[1] + D + clamp(q.r, r0 + 0.02, rn - 0.02)) / AU; }
        this._v(P[w], P[w + 1], P[w + 2], N[w], N[w + 1], N[w + 2], u, v, q.W || o.W, (q.sh ?? 1) * (o.sh ?? 1) * (o.ao ? o.ao(q, N[w], N[w + 2]) : 1));
      }
      const I = this.ix[grp], w1 = c + 1;
      for (let i = 0; i + 1 < M; i++) for (let j = 0; j < c; j++) { const a = base + i * w1 + j, b = a + 1, d = a + w1, e = d + 1; if (o.flip) I.push(d, b, e, d, a, b); else I.push(d, e, b, d, b, a); }
      if (o.two) { const n2 = this.p.length / 3; for (let q = base; q < n2; q++) { const a = q * 3, uv = q * 2, w = q * 4; this.p.push(this.p[a], this.p[a + 1], this.p[a + 2]); this.n.push(-this.n[a], -this.n[a + 1], -this.n[a + 2]); this.uv.push(this.uv[uv], this.uv[uv + 1]); for (let e = 0; e < 4; e++) { this.si.push(this.si[w + e]); this.sw.push(this.sw[w + e]); } this.sh.push(this.sh[q] * 0.62); } const dn = n2 - base; for (let i = 0; i + 1 < M; i++) for (let j = 0; j < c; j++) { const a = base + dn + i * w1 + j, b = a + 1, d = a + w1, e = d + 1; if (o.flip) I.push(d, e, b, d, b, a); else I.push(d, b, e, d, a, b); } }
      k0 += c;
    }
    const cap = (i, up) => {
      const q = R[i], c = [0, 0, 0]; for (let k = 0; k < K; k++) for (let e = 0; e < 3; e++) c[e] += P[(i * K + k) * 3 + e] / K;
      let rect; if (o.faces) { rect = o.faces[up ? 'top' : 'bottom']; if (!rect) return; } else rect = up ? [F[0] + D, F[1], Wd, D] : [F[0] + D + Wd, F[1], Wd, D];
      let hx = 0.01, hz = 0.01; for (let k = 0; k < K; k++) { const w = (i * K + k) * 3; hx = Math.max(hx, Math.abs(P[w] - c[0])); hz = Math.max(hz, Math.abs(P[w + 2] - c[2]) + Math.abs(P[w + 1] - c[1])); }
      const uv = (x, z) => [(rect[0] + rect[2] * clamp(0.5 - ((x - c[0]) / hx) * 0.49, 0.01, 0.99)) / AU, 1 - (rect[1] + rect[3] * clamp(0.5 + ((z - c[2]) / hz) * (up ? -0.49 : 0.49) * (up ? -1 : 1), 0.01, 0.99)) / AU], ny = (up ? 1 : -1), W = q.W || o.W, sh = (q.sh ?? 1) * (o.sh ?? 1), I = this.ix[0];
      const nn = o.map ? null : [0, ny, 0]; let nx = 0, nY = ny, nz = 0; if (!nn) { const a = P.subarray(i * K * 3), k1 = Math.floor(K / 3) * 3, k2 = Math.floor((2 * K) / 3) * 3, u = [a[k1] - a[0], a[k1 + 1] - a[1], a[k1 + 2] - a[2]], v = [a[k2] - a[0], a[k2 + 1] - a[1], a[k2 + 2] - a[2]], s = (up ? 1 : -1) * fl, m = Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) || 1; nx = (s * (u[1] * v[2] - u[2] * v[1])) / m; nY = (s * (u[2] * v[0] - u[0] * v[2])) / m; nz = (s * (u[0] * v[1] - u[1] * v[0])) / m; }
      const [cu, cv] = uv(c[0], c[2]), m = this._v(c[0], c[1], c[2], nx, nY, nz, cu, cv, W, sh), b = m + 1;
      for (let k = 0; k <= K; k++) { const w = (i * K + (k % K)) * 3, [u, v] = uv(P[w], P[w + 2]); this._v(P[w], P[w + 1], P[w + 2], nx, nY, nz, u, v, W, sh); }
      for (let k = 0; k < K; k++) if (up !== !!o.flip) I.push(m, b + k, b + k + 1); else I.push(m, b + k + 1, b + k);
    };
    if (o.top) cap(0, true); if (o.bottom) cap(M - 1, false);
  }

  // a box: c its middle, s its size, F its faces' rects; o: {rot: [x, y, z] about its middle, W or the joint's name, taper: [x, z] how
  // wide and deep its lower end is of its upper, shear: [x, z] how far the lower end is moved, skip, sh, two, piv: turned about there}
  box(j, c, s, F, o = {}) {
    const at = this.bones.get(j).at, hw = s[0] / 2, hh = s[1] / 2, hd = s[2] / 2, tx = o.taper ? o.taper[0] : 1, tz = o.taper ? o.taper[1] : 1, kx = o.shear ? o.shear[0] : 0, kz = o.shear ? o.shear[1] : 0;
    let e = null;
    if (o.rot) { _e.set(o.rot[0], o.rot[1], o.rot[2], o.order || 'XYZ'); e = _m.makeRotationFromEuler(_e).elements; }
    const pv = o.piv || c, V = (x, y, z) => {
      let X = x + c[0] - pv[0], Y = y + c[1] - pv[1], Z = z + c[2] - pv[2];
      if (e) { const a = e[0] * X + e[4] * Y + e[8] * Z, b = e[1] * X + e[5] * Y + e[9] * Z, d = e[2] * X + e[6] * Y + e[10] * Z; X = a; Y = b; Z = d; }
      return [X + pv[0] + at[0], Y + pv[1] + at[1], Z + pv[2] + at[2]];
    };
    const T = (sx, sz) => V(sx * hw, hh, sz * hd), L = (sx, sz) => V(sx * hw * tx + kx, -hh, sz * hd * tz + kz);
    const q = { FR: T(1, -1), FL: T(-1, -1), BL: T(-1, 1), BR: T(1, 1), fr: L(1, -1), fl: L(-1, -1), bl: L(-1, 1), br: L(1, 1) };
    const Q = { front: [q.FR, q.FL, q.fl, q.fr], back: [q.BL, q.BR, q.br, q.bl], right: [q.BR, q.FR, q.fr, q.br], left: [q.FL, q.BL, q.bl, q.fl], top: [q.BR, q.BL, q.FL, q.FR], bottom: [q.fr, q.fl, q.bl, q.br] };
    const W = o.W || [[o.bone || j, 1]], sh = o.sh ?? 1, lo = o.shLow ?? sh, S = { front: [sh, sh, lo, lo], back: [sh, sh, lo, lo], right: [sh, sh, lo, lo], left: [sh, sh, lo, lo], top: [sh, sh, sh, sh], bottom: [lo, lo, lo, lo] };
    const Wl = o.Wlow, ww = Wl ? { side: [W, W, Wl, Wl], top: W, bottom: Wl } : null;
    for (const f of ['front', 'back', 'right', 'left', 'top', 'bottom']) {
      if (!F[f] || (o.skip && o.skip.includes(f))) continue;
      this.quad(Q[f][0], Q[f][1], Q[f][2], Q[f][3], F[f], ww ? (f === 'top' ? ww.top : f === 'bottom' ? ww.bottom : ww.side) : W, S[f], 0, o.two);
    }
  }

  empty() { return !this.p.length; }
  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(this.si, 4));
    g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(this.sw, 4));
    g.setAttribute('aSh', new THREE.Float32BufferAttribute(this.sh, 1));
    g.setIndex(this.ix[0].concat(this.ix[1]));
    g.addGroup(0, this.ix[0].length, 0);
    if (this.ix[1].length) g.addGroup(this.ix[0].length, this.ix[1].length, 1);
    return g;
  }
}
const _e = new THREE.Euler(), _m = new THREE.Matrix4();
