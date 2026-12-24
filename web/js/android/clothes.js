// Clothes on androids.  A person's clothes are painted on their skin (skin.js); an android has no skin, so a garment here is
// cut to the shell it goes over - sleeves turned a little wider than the arm in them, a bodice over the bodice - from the same
// garments everybody wears (sentient/items/clothing.py: their shape, colour, pattern and how worn they are), and from the
// ones made for androids (shape.nan): the nandroids' uniforms with their puffed sleeves, stiff cuffs, bibs, bows and
// scalloped headbands.
//
// Bell   a skirt: panels of cloth hung from the waist, flat as everything here is flat, that the legs carry forward and back,
//        that lie over a lap, swing after a turn and are held out to the sides in a curtsey.  Apron and lace are cut to the
//        same panels, the lace in texels.
// dress(model, outfit)   everything they have on, joint by joint; a garment's wear is on its own cloth.
import * as THREE from 'three';
import { templ } from '../skin.js';
import { Kit, KIND, PAT, TX, fin, clamp, lerp, packed, shadeHex, mixHex, TAU } from './kit.js';
import { at } from './limbs.js';
import { dense } from './shop.js';
import { bow, strand } from './hair.js';
import { bodice } from './nandroid.js';

const WHITE = '#f2ece4', lit = (f, d) => ({ ...f, sh: (f.sh || 0) + d }), smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const wearOf = (i) => [0, 0, 0.24, 0.5, 0.74, 0.95][clamp(i.q || 1, 1, 5) | 0];
function cloth(inst, hex, o = {}) {
  const c2 = packed(inst.col2 || '#333333'), pat = o.pat === null ? null : o.pat || { stripes: [PAT.bands, 1.1, 0.42, c2], plaid: [PAT.plaid, 2.4, 0, c2], dots: [PAT.dots, 1.3, 0, c2], floral: [PAT.floral, 2.0, 0, c2], knit: [PAT.knit, 0, 0, 0], woven: [PAT.weave, 0, 0, 0], quilt: [PAT.quilt, 0, 0, 0], scale: [PAT.scales, 0, 0, 0], sashiko: [PAT.dots, 1.0, 0, packed('#ece8dc')] }[inst.pat] || null;
  return { ...fin(hex || inst.col || '#777777', { k: o.k ?? KIND.cloth, gloss: o.gloss ?? 0.1, pat }), wear: wearOf(inst) };
}

const V = new THREE.Vector3(), M1 = new THREE.Matrix4();
// ------------------------------------------------------------------------------------------------- the skirt
// p: {top (its waist's height in the hips' frame), r0 [x, z] the waist, len, R [x, z] the hem, bell (how full it is), fin, lace, apron: {fin, w, len, lace},
// gap (an open front: a coat), folds, under (a petticoat's finish)}
export class Bell {
  constructor(m, p) {
    this.m = m; this.p = p; this.grids = []; this.sx = this.sz = this.vx = this.vz = this.fl = this.by = this.bv = 0; this.t = 0;
    // (the corners of the panels are where the bevels of a body are not: a flat one lies square in front)
    const g = p.gap || 0, N = p.seg || 16, G = (nu, nv, fn, f, o = {}) => this.grids.push({ nu, nv, fn, f, ...o }), A = (u) => (g ? lerp(g, TAU - g, u) : -Math.PI + (u * N - 0.5) * TAU / N), pl = (i) => (g ? 0 : i % 2 ? 1 : -1);
    G(N, 5, (u, v, i) => [A(u), v, 0, 0, pl(i)], p.fin, { tone: (i, v) => (i % 2 ? 0.07 : -0.05) + 0.12 * v - (v < 0.12 ? 0.22 : 0) });
    if (p.under) G(N, 2, (u, v, i) => [A(u), v < 0.3 ? 0.6 : v < 0.7 ? 0.8 : 0.985, -0.26, 0, pl(i)], p.under, { tone: () => -0.2 });
    if (p.lace) G(N, 1, (u, v, i) => [A(u), 0.955 + v * 0.03, 0.09, -v * (p.laceD || 0.95), pl(i)], { ...p.lace, pat: [PAT.lace, 5, 2, 0] }, { fine: 64, scallop: 5, tone: (i) => (i % 2 ? 0.08 : -0.02) });
    const a = p.apron;
    if (a) {
      const n = Math.min(N - 2, Math.max(3, Math.round((a.w ?? 1.2) * 2 / (TAU / N)) | 1)), a0 = (N - n) / 2 / N + 0.5 / N, L = a.len ?? 0.93, F = (u) => A(a0 + u * n / N), po = Math.round(a0 * N), rows = [0, 0.2, 0.4, 0.6, 0.8].filter((t) => t < L - 0.05); rows.push(L);
      G(n, rows.length - 1, (u, v, i) => { const t = rows[Math.round(v * (rows.length - 1))]; return [F(u) * lerp(a.top ?? 0.86, 1, Math.min(1, t / L * 2.2)), t, 0.16, 0, pl(i + po)]; }, { ...a.fin, pat: [PAT.round, 6, 2, 0] }, { one: 1, tone: (i, v) => (i % 2 ? 0.05 : -0.03) + 0.1 * v - (v < 0.12 ? 0.2 : 0) });
      if (a.lace) G(n, 1, (u, v, i) => [F(u), L - 0.012, 0.2, -v * 0.8, pl(i + po)], { ...a.lace, pat: [PAT.lace, 5, 2, 0] }, { fine: 64, scallop: 5, tone: () => 0.02 });
    }
    let nq = 0; for (const q of this.grids) { q.base = nq; nq += q.nu * q.nv; q.at = []; q.pt = []; for (let j = 0; j <= q.nv; j++) for (let i = 0; i <= q.nu; i++) { q.at.push(q.fn(i / q.nu, j / q.nv, i)); q.pt.push([0, 0, 0]); } }
    const geo = this.geo = new THREE.BufferGeometry(), F = (n) => new Float32Array(nq * 4 * n); this.pos = F(3); this.nor = F(3); const col = F(3), fx = F(4), pat = F(4), uv = F(2), bt = F(4), idx = new Uint16Array(nq * 6);
    for (let k = 0; k < nq; k++) idx.set([k * 4, k * 4 + 2, k * 4 + 1, k * 4, k * 4 + 3, k * 4 + 2], k * 6);
    const put = (n, k, t) => geo.setAttribute(n, new THREE.BufferAttribute(t, k)); put('position', 3, this.pos); put('normal', 3, this.nor); put('aCol', 3, col); put('aFx', 4, fx); put('aPat', 4, pat); put('uv', 2, uv); put('aPt', 4, bt); geo.setIndex(new THREE.BufferAttribute(idx, 1));
    this.mesh = new THREE.Mesh(geo, m.mat); this.mesh.frustumCulled = false; this.F = []; this.K = []; this.lastYaw = 0;
    this.update({});
    // what is painted on it, in whole texels of each panel as it hangs
    const D = (a2, b) => Math.hypot(a2[0] - b[0], a2[1] - b[1], a2[2] - b[2]);
    for (const q of this.grids) {
      const f = q.f, tx = q.fine ? TX / 2 : TX, R = (v) => Math.max(tx, Math.round(v / tx) * tx), P = (i, j) => q.pt[j * (q.nu + 1) + i], H = R(Array.from({ length: q.nv }, (_, j) => D(P(0, j), P(0, j + 1))).reduce((x, y) => x + y, 0)), W = Array.from({ length: q.nu }, (_, i) => R(q.scallop ? Math.round(D(P(i, q.nv), P(i + 1, q.nv)) / tx / q.scallop) * q.scallop * tx : (D(P(i, q.nv), P(i + 1, q.nv)) + D(P(i, q.nv >> 1), P(i + 1, q.nv >> 1))) / 2)), all = W.reduce((x, y) => x + y, 0); let run = 0;
      for (let i = 0; i < q.nu; i++) {
        for (let j = 0; j < q.nv; j++) {
          const k = (q.base + j * q.nu + i) * 4, w = q.one ? all : W[i], l = q.one ? all / 2 - run - W[i] : -w / 2, r = l + W[i], v0 = j / q.nv * H - H / 2, v1 = (j + 1) / q.nv * H - H / 2;
          uv.set([l, v0, r, v0, r, v1, l, v1], k * 2); for (let c = 0; c < 4; c++) { col.set(f.c, (k + c) * 3); fx.set([f.glow, f.gloss, f.k, 6 + (f.wear || 0)], (k + c) * 4); pat.set(f.pat || [0, 0, 0, 0], (k + c) * 4); bt.set([(f.sh || 0) + q.tone(i, (j + (c > 1 ? 1 : 0)) / q.nv), w, H, ((i * 5 + q.base) % 61 + (q.fine || 0)) * 2 + 0.95], (k + c) * 4); }
        }
        run += W[i];
      }
    }
  }
  dispose() { this.geo.dispose(); }
  // the least it can be at a height (the hips' frame) and still go over what is under it: [to the side, front and back]
  hips(y) {
    const T = this.m.P.torso, h = T && T.prof && T.prof.hips; if (!h || this.p.tight) return [0, 0]; let q = h[h.length - 1]; const w = Math.max(...h.map((r) => r[1])), d = Math.max(...h.map((r) => (r[2] ?? r[1]) + Math.abs(r[4] || 0)));
    if (y > h[h.length - 1][0]) for (let i = 1; i < h.length; i++) if (y >= h[i][0]) { const t = clamp((h[i - 1][0] - y) / Math.max(1e-6, h[i - 1][0] - h[i][0])); q = [y, lerp(h[i - 1][1], h[i][1], t), lerp(h[i - 1][2] ?? h[i - 1][1], h[i][2] ?? h[i][1], t), 0, lerp(h[i - 1][4] || 0, h[i][4] || 0, t)]; break; }
    return y < 0.7 ? [w + 0.42, d + 0.34] : [q[1] + 0.42, (q[2] ?? q[1]) + Math.abs(q[4] || 0) + 0.34];
  }

  // cut close: [to the side, in front, behind] at a height, over her hips as they are - and from where they end drawn in to the legs, u of the way
  hug(y, side, fore, aft) {
    const T = this.m.P.torso, h = T && T.prof && T.prof.hips; if (!h) return [side, fore, aft]; let a = h[h.length - 1], b = a, t = 0; if (y >= h[0][0]) a = b = h[0]; else for (let i = 1; i < h.length; i++) if (y >= h[i][0]) { a = h[i - 1]; b = h[i]; t = clamp((a[0] - y) / Math.max(1e-6, a[0] - b[0])); break; }
    const w = lerp(a[1], b[1], t), d = lerp(a[2] ?? a[1], b[2] ?? b[1], t), o = lerp(a[4] || 0, b[4] || 0, t), wide = Math.max(...h.map((r) => r[1])), deep = Math.max(...h.map((r) => (r[2] ?? r[1]) + (r[4] || 0))), u = smooth(-y / 5), e = 0.24;
    // (once out over the widest of her it hangs from there, and does not go in again under it)
    const at = h.reduce((p, r) => ((r[2] ?? r[1]) + (r[4] || 0) >= deep - 0.01 ? r[0] : p), 0); return [lerp(Math.max(w, y < 1.5 ? wide * 0.98 : 0) + e, side, u), lerp(d - o + e, fore, u), lerp(Math.max(d + o, y < at ? deep * 0.98 : 0) + e, aft, u)];
  }

  // where the cloth is at an angle round her (0 in front), t down it, standing off it by `out`; pl: a pleat's corner, in or out
  at(a, t, out, dy, pl, o) {
    const n = 20, x = clamp(t, 0, 1) * n, i = Math.min(n - 1, Math.floor(x)), u = x - i, F = this.F, K = this.K, k = (1 + Math.cos(a)) / 2, s = Math.sin(a), e = 1 / Math.max(0.78, Math.max(Math.abs(s), Math.abs(Math.cos(a))));
    const fy = lerp(F[i][0], F[i + 1][0], u), fz = lerp(F[i][1], F[i + 1][1], u), by = lerp(K[i][0], K[i + 1][0], u), bz = lerp(K[i][1], K[i + 1][1], u), w = lerp(F[i][2], F[i + 1][2], u);
    const fold = (1 + (this.p.folds ?? 0.03) * pl * t * t) * lerp(1, e, lerp(1, 0.4, smooth(t * 1.3))), tt = t * t, sk = this.pull || 0;
    let y = lerp(by, fy, k), z = lerp(bz, fz, k) * fold, X = s * w * fold;
    const nx = s, nz = -Math.cos(a) * 0.9; X += nx * out; z += nz * out;
    X += this.sx * tt; z += this.sz * tt; y += (Math.abs(this.sx * s) + Math.abs(this.sz)) * tt * 0.12 + (this.by || 0) * tt;
    if (sk > 0) { const c = Math.pow(Math.abs(s), 5) * tt; X += s * sk * 2.6 * c; y += sk * 2.3 * c; }
    o[0] = X; o[1] = y + dy; o[2] = z; return o;
  }

  // Her legs just now, in the hips' frame, as a string of balls from the hip to the ankle: [x, y, z, radius].  How much of them the cloth has to mind
  _legs(k) {
    const m = this.m, j = m.j, B = m.B, L = this.L || (this.L = []); this.k = k; if (k < 0.02 || !j || !j.hipL || !j.kneeL) return false;
    let n = 0; const put = (o, y, z, r) => { const q = L[n] || (L[n] = [0, 0, 0, 0]); V.set(0, y, z).applyMatrix4(o); q[0] = V.x; q[1] = V.y; q[2] = V.z; q[3] = r; n++; };
    for (const X of ['L', 'R']) {
      const l = m.P[X === 'L' ? 'l_leg' : 'r_leg']; if (!l) continue; const pr = l.prof, w = (l.w || B.legD) / 2, wide = (t, y) => { if (!t) return [w * 1.1, 0]; let i = 1; while (i < t.length - 1 && t[i][0] > y) i++; const a = t[i - 1], b = t[i], u = clamp((a[0] - y) / Math.max(1e-6, a[0] - b[0])); return [Math.max(lerp(a[1], b[1], u), lerp(a[2] ?? a[1], b[2] ?? b[1], u)), lerp(a[4] || 0, b[4] || 0, u)]; };
      const h = j['hip' + X], kn = j['knee' + X]; h.updateMatrix(); kn.updateMatrix(); M1.multiplyMatrices(h.matrix, kn.matrix);
      for (let i = 1; i <= 8; i++) { const [r, z] = wide(pr && pr.u, -(l.A || B.thighLen) * i / 8); put(h.matrix, -B.thighLen * i / 8, z, r); }
      for (let i = 0; i <= 7; i++) { const [r, z] = wide(pr && pr.f, -(l.B || B.shinLen) * i / 8); put(M1, -B.shinLen * i / 8, z, r); }
      // (and the foot, that comes up behind her at a run and lies under her when she kneels: heel, instep, toe)
      const an = j['ankle' + X]; if (!an) continue; an.updateMatrix(); M1.multiply(an.matrix); const F = this.ft || (this.ft = {}); if (F[X] === undefined) { F[X] = null; const b = new THREE.Box3(), c = new THREE.Box3(); for (const o of an.children) if (o.isMesh && o.geometry.attributes.position) { o.updateMatrix(); if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); b.union(c.copy(o.geometry.boundingBox).applyMatrix4(o.matrix)); } if (!b.isEmpty()) F[X] = [b.min, b.max]; }
      const f = F[X]; if (f) { const y = (f[0].y + f[1].y) / 2, r = Math.max((f[1].x - f[0].x) / 2, Math.min(1.6, (f[1].y - f[0].y) / 2)), z0 = f[0].z + r * 0.8, z1 = f[1].z - r * 0.8, k = Math.max(2, Math.ceil((z1 - z0) / 1.1)); for (let i = 0; i <= k; i++) put(M1, y, lerp(z0, z1, i / k), r); }
    }
    L.length = n; return n > 0;
  }
  // ... and of the hips, that do not move under it: how far out they are, by which way (thirty-two of them) and how high (half a pixel at a time)
  _hipAt(x, z, y) {
    let H = this.hp; if (!H) {
      H = this.hp = {}; const m = this.m, T = m.P.torso, h = T && T.prof && T.prof.hips, far = h ? Math.max(...h.map((r) => Math.max(r[1], (r[2] ?? r[1]) + Math.abs(r[4] || 0)))) + 0.9 : 9;
      for (const o of m.j.hips.children) if (o.isMesh && o.geometry.attributes.position && !(m.skirts || []).some((q) => q.mesh === o) && o !== this.mesh) { o.updateMatrix(); const Q = o.geometry.attributes.position; for (let i = 0; i < Q.count; i++) { V.fromBufferAttribute(Q, i).applyMatrix4(o.matrix); const r = Math.hypot(V.x, V.z); if (r > far || r < 0.5) continue; const a = Math.round((Math.atan2(V.x, -V.z) / TAU + 1) * 32) % 32, b = Math.round(V.y * 2); for (const e of [-1, 0, 1]) { const k = (b + e) * 32 + a; H[k] = Math.max(H[k] || 0, r); } } }
    }
    const a = Math.round((Math.atan2(x, -z) / TAU + 1) * 32), b = Math.round(y * 2) * 32; return Math.max(H[b + a % 32] || 0, (H[b + (a + 1) % 32] || 0) * 0.98, (H[b + (a + 31) % 32] || 0) * 0.98);
  }

  // The cloth goes round them: each corner of a panel out along its own line from the middle of her till no leg is through it (the panels are flat,
  // so what is wanted of one corner is wanted of the next one a little less), and a little above and below as well as where it is
  _clear(q) {
    if (!this.mv) this.mv = [];
    const W = q.nu + 1, L = this.L, need = this.nd || (this.nd = []), g = this.p.gap, step = this.p.len / 11, tight = this.p.tight ? 0.2 : 0.3, side = Math.tan(TAU / (this.p.seg || 16));
    for (let r = 0; r <= q.nv; r++) {
      for (let i = 0; i < W; i++) {
        const v = q.pt[r * W + i], R = Math.hypot(v[0], v[2]) || 1e-6, dx = v[0] / R, dz = v[2] / R; let far = 0;
        for (const b of L) {
          const e = b[3] + tight, dy = Math.max(0, Math.abs(v[1] - b[1]) - step); if (dy >= e) continue; const along = b[0] * dx + b[2] * dz; if (along < 0) continue;
          const off = b[0] * dz - b[2] * dx, h = e * e - dy * dy, c = h - off * off; if (c > 0) far = Math.max(far, along + Math.sqrt(c));
          // (a heel is narrow enough to go out between two corners: the two on either side of it both mind it)
          if (Math.abs(off) < along * side) far = Math.max(far, Math.hypot(along, off) + Math.sqrt(h) * 0.9);
        }
        const hip = r > 0 ? this._hipAt(v[0], v[2], v[1]) : 0; if (hip > 0) far = Math.max(far, hip + 0.06);
        need[i] = [R, far > 0 ? far + (q.at[r * W + i][2] || 0) * 0.6 + 0.12 : 0];
      }
      // (round her it closes: the first corner is the last)
      if (!g && q.nu === (this.p.seg || 16)) { const a = Math.max(need[0][1], need[W - 1][1]); need[0][1] = need[W - 1][1] = a; }
      const round = !g && q.nu === (this.p.seg || 16), go = this.go || (this.go = []);
      // (and it is cloth: what is drawn out in one place draws out what is beside it, twice over)
      for (let n = this.p.tight ? 1 : 0; n < 3; n++) { for (let i = 0; i < W; i++) go[i] = Math.max(need[i][1], Math.max(need[i > 0 ? i - 1 : round ? W - 2 : 0][1], need[i < W - 1 ? i + 1 : round ? 1 : W - 1][1]) * 0.93); for (let i = 0; i < W; i++) need[i][1] = go[i]; }
      for (let i = 0; i < W; i++) {
        const v = q.pt[r * W + i], m = this.mv[r * W + i] || (this.mv[r * W + i] = [0, 0]), k = need[i][1] > need[i][0] ? (need[i][1] / need[i][0] - 1) * this.k : 0; m[0] = v[0] * k; m[1] = v[2] * k; v[0] += m[0]; v[2] += m[1];
      }
    }
  }
  // what lies on the skirt, or under it, goes where the skirt has gone
  _with(q) {
    const G0 = this.grids[0], W = G0.nu + 1, a0 = G0.at[0][0], da = (G0.at[G0.nu][0] - a0) / G0.nu;
    for (let i = 0; i < q.at.length; i++) {
      const r = q.at[i], v = q.pt[i], fi = clamp((r[0] - a0) / da, 0, G0.nu - 1e-6), fj = clamp(r[1] * G0.nv, 0, G0.nv - 1e-6), x = fi | 0, y = fj | 0, u = fi - x, w = fj - y, A = this.mv[y * W + x], B = this.mv[y * W + x + 1], C = this.mv[(y + 1) * W + x], E = this.mv[(y + 1) * W + x + 1];
      if (!A || !E) continue; for (const [n, c] of [[0, 0], [1, 2]]) v[c] += lerp(lerp(A[n], B[n], u), lerp(C[n], E[n], u), w);
    }
  }

  // a: person.js's {fwd, back, spread, shin, lie, floor, lap}: the legs, the floor
  update(a) {
    const p = this.p, m = this.m, B = m.B, dt = clamp(m._fdt || 0.016, 0.001, 0.1), n = 20, F = this.F, K = this.K;
    const fwd = clamp(a.fwd || 0, 0, 2.2), back = clamp(a.back || 0, 0, 1.2), sp = clamp(a.spread || 0, 0, 0.8), lie = clamp(a.lie || 0), rl = B.legD * 0.5 + 0.3, Lt = B.thighLen;
    this.pull = m.andr && m.andr.act === 'curtsey' ? m.andr.skirt || 0 : 0;
    // (a lap wants both knees up: with one of them forward she is stepping, and the cloth goes over that leg and down)
    const j = m.j, both = j && j.hipL ? Math.min(fwd, Math.max(0, Math.min(j.hipL.rotation.x, j.hipR.rotation.x)) + 0.5) : fwd;
    // it swings: after a step, a turn, a stop
    const yv = m.yawV || 0, spd = m._ad && m.gait ? 0 : 0; void spd; const w = m.gait ? Math.sin((m.phase || 0)) * Math.min(1, (m.gait.w || 0)) : 0, ax = -w * 0.5 * (p.full ?? 1) - yv * 0.12, az = 0.0 + (m._spd || 0) * 0.24;
    this.vx += ((ax - this.sx) * 60 - this.vx * 7) * dt; this.vz += ((az - this.sz) * 60 - this.vz * 7) * dt; this.sx += this.vx * dt; this.sz += this.vz * dt; this.sx = clamp(this.sx, -1.6, 1.6); this.sz = clamp(this.sz, -1.4, 1.6); this.fl += (clamp(Math.abs(yv) * 0.05, 0, 0.5) - this.fl) * Math.min(1, dt * 5);
    const lap = a.lap === false ? 0 : smooth((both - 0.72) / 0.45) * (1 - lie), bell = p.bell ?? 1, flare = 1 + this.fl;
    // standing: the bell, pushed by a leg that goes forward, by one that goes back
    const prof = (t) => { const e = Math.pow(Math.sin(Math.min(1, t * 1.02) * Math.PI / 2), lerp(1.25, 0.72, clamp(bell - 0.5))); const h = this.hips(p.top - t * p.len); return [Math.max(h[0], lerp(p.r0[0], p.R[0], e) * lerp(1, flare, t * t)), Math.max(h[1], lerp(p.r0[1], p.R[1], e) * lerp(1, flare, t * t))]; };
    // sitting: over the thighs, round the knees, down
    const pts = [[p.top, -p.r0[1]], [Math.max(-Math.cos(fwd) * 1.2 + rl, p.top * 0.3), -p.r0[1] - rl * 0.5 - Math.sin(fwd) * 0.8], [-Math.cos(fwd) * Lt + rl * 0.92 * Math.sin(fwd), -Math.sin(fwd) * Lt - rl * Math.cos(fwd) * 0.6], [-Math.cos(fwd) * Lt - rl * 0.3, -Math.sin(fwd) * Lt - rl * 1.02]], sg = clamp(a.shin || 0, -1.6, 1.2);
    pts.push([pts[3][0] - 12 * Math.cos(Math.max(0, sg)), pts[3][1] - 12 * Math.sin(Math.max(0, sg)) * 0.7]);
    const seg = []; for (let i = 0; i < pts.length - 1; i++) seg.push(Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]));
    const along = (s) => { let i = 0; while (i < seg.length - 1 && s > seg[i]) { s -= seg[i]; i++; } const u = clamp(s / Math.max(0.001, seg[i])); return [lerp(pts[i][0], pts[i + 1][0], u), lerp(pts[i][1], pts[i + 1][1], u)]; };
    const seat = -rl * 0.86, fl = Number.isFinite(a.floor) ? a.floor + 0.22 : -1e9;
    for (let i = 0; i <= n; i++) {
      const t = i / n, s = t * p.len, y = p.top - s, [rx, rz] = prof(t), under = Math.max(0, -y), f = F[i] || (F[i] = [0, 0, 0]), b = K[i] || (K[i] = [0, 0]);
      const depth = Math.min(under, Lt) , leg = depth * Math.tan(Math.min(fwd, 1.1)) * 0.9 + rl * smooth(under / 2), legB = depth * Math.tan(Math.min(back, 1.0)) * 0.9 + rl * smooth(under / 2);
      let fy = y + (leg > rz ? (leg - rz) * 0.18 : 0), fz = -Math.max(lerp(rz, Math.min(rz, rl + 0.3), lie), leg + 0.15) + (p.z || 0) * (1 - t), by = y, bz = Math.max(lerp(rz, Math.min(rz, rl + 0.2), lie), legB + 0.15) + (p.z || 0);
      let w = rx + sp * under * 0.4;
      if (p.tight) { const q = this.hug(y, Math.max(B.legX + rl + 0.1, w * 0.7), rl + 0.2, rl + 0.2); w = q[0] + sp * under * 0.4; fz = -Math.max(q[1], under > 0.5 ? leg + 0.12 : 0); bz = Math.max(q[2], under > 0.5 ? legB + 0.12 : 0); }
      if (lap > 0) { const q = along(s); fy = lerp(fy, q[0], lap); fz = lerp(fz, q[1], lap); if (by < seat) { bz = lerp(bz, bz + (seat - by) * 0.3, lap); by = lerp(by, seat, lap); } w = lerp(w, Math.max(rx * 0.86, B.legX + rl + 0.5), lap); }
      if (fy < fl) { fz -= (fl - fy) * 0.5; fy = fl; } if (by < fl) { bz += (fl - by) * 0.5; by = fl; }
      f[0] = fy; f[1] = fz; f[2] = w; b[0] = by; b[1] = bz;
    }
    const P = this.pos, N = this.nor, clear = this._legs(1 - lap);
    for (const q of this.grids) {
      const W = q.nu + 1; for (let i = 0; i < q.at.length; i++) { const r = q.at[i]; this.at(r[0], r[1], r[2], r[3], r[4], q.pt[i]); } if (clear) { if (q === this.grids[0]) this._clear(q); else this._with(q); }
      for (let j = 0; j < q.nv; j++) for (let i = 0; i < q.nu; i++) {
        // (angles grow to her right: from outside, the next corner round is on the left)
        const a1 = q.pt[j * W + i + 1], b1 = q.pt[j * W + i], c1 = q.pt[(j + 1) * W + i], d1 = q.pt[(j + 1) * W + i + 1], k = (q.base + j * q.nu + i) * 12, ux = b1[0] - d1[0], uy = b1[1] - d1[1], uz = b1[2] - d1[2], vx = a1[0] - c1[0], vy = a1[1] - c1[1], vz = a1[2] - c1[2];
        let nx = vy * uz - vz * uy, ny = vz * ux - vx * uz, nz = vx * uy - vy * ux; const l = Math.hypot(nx, ny, nz) || 1; nx /= -l; ny /= -l; nz /= -l;
        for (let c = 0; c < 4; c++) { const v = c === 0 ? a1 : c === 1 ? b1 : c === 2 ? c1 : d1, e = k + c * 3; P[e] = v[0]; P[e + 1] = v[1]; P[e + 2] = v[2]; N[e] = nx; N[e + 1] = ny; N[e + 2] = nz; }
      }
    }
    this.geo.attributes.position.needsUpdate = true; this.geo.attributes.normal.needsUpdate = true;
  }
}

// ------------------------------------------------------------------------------------------------- everything they have on
export function dress(m, outfit) {
  const P = m.P, T = P.torso, H = P.head, j = m.j, B = m.B, kits = {}; m.wide = 0;
  const J = (n) => kits[n] || (kits[n] = new Kit({ seed: (m.app.seed || 1) % 90 }));
  const done = () => { for (const n in kits) m._add(j[n], kits[n]); };
  const inst = (s) => { const i = outfit[s]; return i && templ(i) ? i : null; }, sh = (i) => (templ(i) || {}).shape || {};
  if (inst('hat')) hat(J('head'), H, inst('hat'), sh(inst('hat')), m);
  if (inst('face')) eyewear(J('head'), H, inst('face'), sh(inst('face')));
  if (!T || T.tracked || !T.prof || T.S.c === 'labor') { done(); return; }
  const pr = T.prof, sq = pr.sq || 0, cc = pr.c, disp = T.disp || null, D = { J, m, T, P, pr, sq, B };
  if (T.S.c === 'nandroid') J('chest').shade = bodice();
  // What stands out from the shell - a row of studs, a vent, a badge - is under the cloth as well: how much more room it wants at a height (up to a third
  // of a pixel; what stands out further than that is meant to be seen).  Looked for in front, behind and at the sides, where a square body is its own width
  const stand = {}, ex = (n, y) => {
    let t = stand[n]; if (!t) {
      t = stand[n] = {}; const rows = dense(pr[n], 24); for (const o of j[n].children) if (o.isMesh && o.geometry.attributes.position && !(m.skirts || []).some((q) => q.mesh === o)) {
        o.updateMatrix(); const Q = o.geometry.attributes.position, step = Q.count > 9000 ? 3 : 1; for (let i = 0; i < Q.count; i += step) {
          V.fromBufferAttribute(Q, i).applyMatrix4(o.matrix); const a = Math.abs(V.x), b = Math.abs(V.z); if (a > b * 0.4 && b > a * 0.4) continue; const r = rows.reduce((u, v) => (Math.abs(v[0] - V.y) < Math.abs(u[0] - V.y) ? v : u)); if (Math.abs(r[0] - V.y) > 0.6) continue;
          const k = n === 'chest' && disp && V.z < 0 ? disp(0, 0, r[0]) : 1, over = a > b ? a - r[1] : V.z < 0 ? -V.z - ((r[2] ?? r[1]) * k - (r[4] || 0)) : V.z - ((r[2] ?? r[1]) + (r[4] || 0)); if (over > 0.02 && over < 0.4) { const g = Math.round(V.y / 0.4); for (const h of [g - 1, g, g + 1]) t[h] = Math.max(t[h] || 0, over); }
        }
      }
    } return t[Math.round(y / 0.4)] || 0;
  };
  // The cloth over a joint: as wide and as deep as the works of it are (and a knee's plate stands out in front only), not a ball round the furthest of them
  const knob = (n, up, least, mat, o = {}) => {
    const b = [-least, least, -least, least, least]; for (const [o0, dy] of [[j[n], 0], ...(up ? [[j[up], j[n].position.y]] : [])]) for (const q of o0.children) if (q.isMesh && q.geometry.attributes.position) { q.updateMatrix(); const Q = q.geometry.attributes.position; for (let i = 0; i < Q.count; i++) { V.fromBufferAttribute(Q, i).applyMatrix4(q.matrix); V.y -= dy; if (V.y < -0.7 || V.y > (o.top ? 3 : 0.7)) continue; b[0] = Math.min(b[0], V.x); b[1] = Math.max(b[1], V.x); b[2] = Math.min(b[2], V.z); b[3] = Math.max(b[3], V.z); b[4] = Math.max(b[4], V.y); } }
    const lim = (v) => clamp(Math.abs(v), least, least + 0.7) + 0.05 + (o.e || 0), x0 = lim(b[0]), x1 = lim(b[1]), z0 = lim(b[2]), z1 = lim(b[3]); J(n).ball((x1 - x0) / 2, o.y || 0, (z1 - z0) / 2, [(x0 + x1) / 2, o.top ? lim(b[4]) : least * 0.95, (z0 + z1) / 2], mat, { seg: 12, n: 6, sq: 0.35, ...(o.p1 ? { p1: o.p1 } : {}) });
  };
  // a layer over the torso from one height to another (heights counted from the hips' floor up), e wide of it
  D.over = (y1, y0, e, f, o = {}) => {
    const lay = [['hips', 0, T.hipsH, pr.hips], ['spine', T.hipsH, T.waistH, pr.spine], ['chest', T.hipsH + T.waistH, T.chestH, pr.chest]];
    for (const [n, base, h, r] of lay) { const hi = Math.min(y1 - base, h + 0.02), lo = Math.max(y0 - base, n === 'hips' ? -0.6 : -0.04); if (hi - lo < 0.05) continue; let s = dense(r, 14).filter((q) => q[0] <= hi && q[0] >= lo); const cut = (y) => { const q = dense(r, 60).reduce((a, b) => (Math.abs(b[0] - y) < Math.abs(a[0] - y) ? b : a)); return [y, ...q.slice(1)]; }; s = [cut(hi), ...s.filter((q) => q[0] < hi - 0.03 && q[0] > lo + 0.03), cut(lo)]; const e2 = (y) => (typeof e === 'function' ? e(base + y) : e) + ex(n, y); J(n).lathe(s.map((q) => [q[0], q[1] + e2(q[0]), (q[2] ?? q[1]) + e2(q[0]), q[3] || 0, q[4] || 0]), f, { seg: 22, sq, c: cc, disp: n === 'chest' ? disp : null, ...o }); }
  };
  // a band round the body: a sash, a belt
  D.band = (y, h, e, f) => D.over(y + h / 2, y - h / 2, e, f, { cap: true });
  D.top = T.hipsH + T.waistH + T.chestH;
  // how far out the front of the body is at a height
  D.front = (y, e = 0) => { const c = y - T.hipsH - T.waistH, n = c >= 0 ? 'chest' : y >= T.hipsH ? 'spine' : 'hips', yy = c >= 0 ? c : y >= T.hipsH ? y - T.hipsH : y, q = dense(pr[n], 40).reduce((a, b) => (Math.abs(b[0] - yy) < Math.abs(a[0] - yy) ? b : a)), k = n === 'chest' && disp ? disp(0, 0, q[0]) : 1; e += ex(n, yy); return { n, y: yy, z: -((q[2] ?? q[1]) + e) * k + (q[4] || 0), w: q[1] + e }; };
  D.tie = (e, y, z, s, f) => {
    const K = new Kit({ seed: 5 }), piv = new THREE.Object3D(), P2 = [[0, 0, 0], [0.16, -1.15, 0.92], [0.42, -2.6, 1.62], [0.72, -4.1, 1.98], [0.9, -5.3, 2.12]].map(([a, b, c]) => [a * e * s, b * s, c * s]), g = (t) => lit(f, 0.06 - 0.16 * t);
    K.chain(P2, (t) => [(1.05 + 0.2 * t) * s, 0.17], f, { n: 4, up: [0, 0.35, 1], lap: 0.6, f: g }); const [a, b] = [P2[3], P2[4]]; K.push(b[0], b[1], b[2], -Math.atan2(b[2] - a[2], a[1] - b[1]), 0, Math.atan2(b[0] - a[0], a[1] - b[1])); for (const q of [-1, 1]) K.box(q * 0.32 * s, -0.22 * s, 0, 0.56 * s, 0.56 * s, 0.16, g(1), { ch: 0, t: [1, 1], b: [0.35, 1] }); K.pop();
    piv.name = 'tie'; piv.position.set(e * 0.22 * s, y, z); j.spine.add(piv); m._add(piv, K); m.ties.push({ piv, e, x: 0, z: 0, vx: 0, vz: 0 });
  };
  // sleeves: down to f of the arm (1 the elbow, 2 the wrist), e wide of it
  D.sleeve = (f, e, mat, o = {}) => { for (const [s, n] of [['l_arm', 'L'], ['r_arm', 'R']]) { const a = P[s]; if (!a || a.S.c === 'labor' || a.S.c === 'tracked') continue; const q = a.prof, g = (o.grow || 0), U = q.u.filter((r) => r[0] > -a.U * Math.min(1, f) - 0.01).map((r, i, l) => [r[0], r[1] + e + g * (i / l.length), (r[2] ?? r[1]) + e + g * (i / l.length), r[3] || 0, r[4] || 0]); if (o.from) U.splice(0, U.length, ...U.filter((r) => r[0] < -o.from)); if (f < 1) U.push([-a.U * f, at(q.u, -a.U * f) + e + g]); else U.push([-a.U, at(q.u, -a.U + 0.3) + e + g]); if (U.length > 1) J('shoulder' + n).lathe(U, mat, { seg: 14, sq: q.sq || 0, c: q.c, cap: o.cap }); if (!o.bare) knob('shoulder' + n, null, (a.w / 2) * 0.98 + e, mat, { top: 1, y: 0.05, p1: 2.1, e: e > 0.2 ? e * 0.5 : 0 }); if (f > 1) { const k = f - 1, F = q.f.filter((r) => r[0] > -a.L * k).map((r) => [r[0], r[1] + e + g, (r[2] ?? r[1]) + e + g, r[3] || 0, r[4] || 0]); F.unshift([0.3, at(q.f, -0.5) + e + g]); F.push([-a.L * k, at(q.f, -a.L * k) + e + g + (o.wide || 0)]); J('elbow' + n).lathe(F, mat, { seg: 14, sq: q.sq || 0, c: q.c, cap: o.cap }); if (!o.bare) knob('elbow' + n, 'shoulder' + n, at(q.f, -0.5) + e + g, mat); } } };
  D.trouser = (f, e, mat, o = {}) => { for (const [s, n] of [['l_leg', 'L'], ['r_leg', 'R']]) { const l = P[s]; if (!l || l.S.c === 'labor') continue; const q = l.prof, U = q.u.filter((r) => r[0] > -l.A * Math.min(1, f)).map((r) => [r[0], r[1] + e, (r[2] ?? r[1]) + e, r[3] || 0, r[4] || 0]); U.push([-l.A * Math.min(1, f), at(q.u, -l.A * Math.min(1, f) + 0.3) + e + (f < 1 ? o.flare || 0 : 0)]); J('hip' + n).lathe(U, mat, { seg: 14, sq: q.sq || 0, c: q.c, cap: o.cap }); if (f > 1) { const k = f - 1, bot = Math.max(-l.B + 1.0, q.f[q.f.length - 1][0] - 0.2), F = [[0.3, at(q.f, -0.6) + e]]; for (const r of q.f) if (r[0] < 0.1 && r[0] > bot * k) F.push([r[0], Math.max(r[1] + e, o.loose ? at(q.f, -1.2) + e * 0.9 : 0) + (o.flare || 0) * smooth(-r[0] / l.B * 1.2 - 0.3), Math.max((r[2] ?? r[1]) + e, o.loose ? at(q.f, -1.2) + e * 0.9 : 0) + (o.flare || 0) * smooth(-r[0] / l.B * 1.2 - 0.3), r[3] || 0, (r[4] || 0) * (o.loose ? 0.4 : 1)]); F.push([bot * k, Math.max(at(q.f, bot * k) + e, o.loose ? at(q.f, -1.2) + e * 0.8 : 0) + (o.flare || 0)]); J('knee' + n).lathe(F, mat, { seg: 14, sq: q.sq || 0, c: q.c, cap: o.cap }); knob('knee' + n, 'hip' + n, at(q.f, -0.5) + e, mat); if (o.cuff) J('knee' + n).ring(0, bot * k + 0.1, 0, Math.max(at(q.f, bot * k) + e, o.loose ? at(q.f, -1.2) + e * 0.8 : 0) + (o.flare || 0), 0.12, mat); } } };
  D.skirt = (o) => { const b = new Bell(m, o); j.hips.add(b.mesh); m.skirts.push(b); m.wide = Math.max(m.wide || 0, o.tight ? 0 : lerp(o.r0[0], o.R[0], 0.72)); return b; };
  D.waist = (e = 0.12) => { const q = dense(pr.spine, 30).reduce((a, b) => (b[1] < a[1] ? b : a)); return { y: T.hipsH + q[0], r: [q[1] + e, (q[2] ?? q[1]) + e] }; };
  const ot = inst('outer_top'), ob = inst('outer_bottom'), jk = inst('jacket'), it = inst('inner_top'), ft = inst('feet_outer'), fi = inst('feet_inner');
  if (fi) hose(D, fi, sh(fi)); if (ft) shoes(D, ft, sh(ft));
  const bib = ob && sh(ob).kind === 'overalls';
  const ib = inst('inner_bottom'); if (ib && !ob && !(ot && covers(sh(ot)))) small(D, ib, sh(ib)); if (it && !ot && ['bra', 'sportsbra', 'wrap'].includes(sh(it).kind)) band(D, it, sh(it));
  if (it && !ot && ['tank', 'tee'].includes(sh(it).kind)) { const f = cloth(it); D.over(D.top - 0.5, T.hipsH * 0.7, 0.07, f); if (sh(it).sleeve) D.sleeve(sh(it).sleeve === 'long' ? 1.95 : 0.5, 0.1, f); }
  if (ob && !bib) bottom(D, ob, sh(ob));
  if (ot) { const s = sh(ot); if (s.nan && NAN[s.nan]) NAN[s.nan](D, ot); else top(D, ot, s, !!ob); }
  if (bib) bottom(D, ob, sh(ob));
  if (jk) { const s = sh(jk); if (s.nan === 'tabard') tabard(D, jk); else jacket(D, jk, s, !!ot); }
  done();
}

// ================================================================================================= the uniforms
const legs = (D) => D.B.thighLen;
// what every nandroid's dress has: bodice, puffs, sleeves, a skirt that stands out
function gown(D, i, o) {
  const { T, J, P } = D, f = o.f || cloth(i), wh = { ...fin(o.white || WHITE, { k: KIND.cloth, gloss: 0.12 }), wear: f.wear }, w = D.waist(0.14), top = D.top, fem = T.S.c !== 'nandroid', len = T.hipsH + legs(D) * (o.len ?? 0.93), sf = o.sleeve || f, arms = [['l_arm', 'L', -1], ['r_arm', 'R', 1]].map(([s, n, sx]) => [P[s], n, sx]).filter(([a]) => a && a.S.c !== 'labor' && a.S.c !== 'tracked');
  D.over(top - (o.neck ?? 0.24), w.y - 0.1, 0.09, o.bodice || f, { top: true });
  // sleeves: a block of cloth gathered at the shoulder, a long tight sleeve, a stiff cuff wide at the elbow's end with a stud in it
  for (const [a, n, sx] of arms) {
    const R = (a.w * 0.5 + 0.82) * (o.puff ?? 1), S = J('shoulder' + n), x = sx * 0.16, g = (u, v) => lit(sf, (Math.floor(u * 8) % 2 ? 0.06 : -0.04) + 0.16 - v * 0.42);
    S.lathe([[R * 0.98, R * 0.42, R * 0.46, x], [R * 0.78, R * 0.82, R * 0.88, x], [R * 0.2, R * 1.02, R * 1.1, x], [-R * 0.42, R, R * 1.08, x], [-R * 0.82, R * 0.74, R * 0.8, x * 0.6], [-R * 0.98, a.w * 0.5 + 0.16, a.w * 0.55 + 0.16, 0]], g, { c: 0.36, top: true, bot: lit(sf, -0.5) });
    if (o.short) { const y = -R * 1.02, r = at(a.prof.u, y); S.lathe([[y + 0.26, r + 0.3, r + 0.34], [y - 0.26, r + 0.26, r + 0.3]], wh, { c: 0.32, cap: true }); }
  }
  if (!o.short) { D.sleeve(1.92, 0.1, sf, { from: 0.7, bare: 1 }); for (const [a, n] of arms) { const r = at(a.prof.f, -a.L * 0.9), K = J('elbow' + n), L = a.L; if (o.cuff !== 0) { K.lathe([[-L * 0.42, r + 0.62, r + 0.68], [-L * 0.5, r + 0.6, r + 0.66], [-L * 0.95, r + 0.2, r + 0.24]], (u, v) => lit(wh, v < 0.5 ? 0.16 : 0), { c: 0.32, top: lit(wh, -0.5), bot: lit(wh, -0.4) }); K.box(0, -L * 0.84, -(r + 0.4), 0.22, 0.22, 0.12, BRASS, { ch: 0 }); } } }
  // the skirt
  const R = o.R || (fem ? [5.7, 5.3] : [6.1, 5.7]);
  D.skirt({ top: w.y, r0: w.r, len: len - (T.hipsH - w.y), R, bell: 1.12, fin: f, lace: o.lace === 0 ? null : o.lace || lit(wh, 0.08), laceD: o.laceD, under: o.lace === 0 ? null : wh, apron: o.apron ? { fin: wh, w: o.apronW, len: o.apronL, lace: o.apronLace ? lit(wh, 0.08) : null } : null, folds: 0.035, z: 0.1 });
  // the waistband
  D.band(w.y, o.apron ? 0.95 : 0.6, 0.19, o.sash || (o.apron ? lit(wh, 0.04) : lit(f, -0.12)));
  return { f, wh, w };
}
// a collar standing round the neck and its points lying on the bodice (or rounded, or a sailor's)
function collar(D, f, kind = 'point') {
  const K = D.J('chest'), y = D.T.chestH, r = (D.T.neckR || 0.42) + 0.14, z = -r - 0.12, up = lit(f, 0.12);
  K.lathe([[y + D.T.neckH * 0.62, r, r], [y - 0.06, r + 0.1, r + 0.1]], f, { c: 0.32 });
  const pts = kind === 'peter' ? [[0.06, 0.16], [1.28, 0.02], [1.42, -0.42], [0.9, -0.86], [0.14, -0.6]] : [[0.05, 0.2], [1.2, 0.02], [1.12, -0.5], [0.66, -1.16], [0.1, -0.34]], zz = (x2, dy) => (dy > 0 ? z : D.front(D.top + dy, 0.17).z - 0.2 + Math.max(0, x2 - 0.7) * 0.28);
  for (const s of [-1, 1]) { const q = pts.map(([a, b]) => [s * a, y + b, zz(a, b)]), T = (a, b, c) => (s > 0 ? K.quad(q[b], q[a], q[c], q[c], up, [0, 0, 1, 0, 1, 1, 1, 1]) : K.quad(q[a], q[b], q[c], q[c], up, [0, 0, 1, 0, 1, 1, 1, 1])); T(0, 1, 2); T(0, 2, 3); T(0, 3, 4); const e = q.slice(1), dn = lit(f, -0.4); for (let i2 = 0; i2 < e.length - 1; i2++) { const a = e[i2], b = e[i2 + 1], m = (p) => [p[0], p[1] - 0.1, p[2] + 0.12]; if (s > 0) K.quad(a, b, m(b), m(a), dn); else K.quad(b, a, m(a), m(b), dn); } }
}
// a ruffle: tabs of cloth in steps down each side of a bib, or round a neckline from angle a0 to a1
function petals(D, f, y, a0, a1, n, s, e = 0.2) { const c = D.front(y, e), K = D.J(c.n); for (let i = 0; i < n; i++) { const a = lerp(a0, a1, n > 1 ? i / (n - 1) : 0.5), x = Math.sin(a) * c.w * 0.96, z = lerp(c.z, -c.z * 0.9, (1 - Math.cos(a)) / 2); K.push(x, c.y - Math.abs(Math.sin(a)) * -0.3, z, -0.24, -a, 0); K.box(0, -s * 0.36, 0, s * 0.94, s * 0.72, 0.16, lit(f, i % 2 ? 0.08 : -0.04), { ch: 0 }); K.box(0, -s * 0.82, 0, s * 0.56, s * 0.26, 0.15, lit(f, i % 2 ? 0 : -0.1), { ch: 0 }); K.pop(); } }
function buttons(D, y, n, step, f, e = 0.2, r = 0.13) { for (let i = 0; i < n; i++) { const c = D.front(y - i * step, e); D.J(c.n).box(0, c.y, c.z, r * 2.1, r * 2.1, 0.14, f, { ch: 0.05 }); } }
// a bib: the apron's front from the waist to the breast, its straps over the shoulders, tabs of ruffle standing out along them
function bibOf(D, f, w, y1 = 0.9, span = 0.64) {
  D.over(D.top - y1, w.y - 0.05, 0.17, lit(f, 0.04), { a0: -span, a1: span, top: true });
  for (const s of [-1, 1]) { const a = D.front(D.top - y1 - 0.1, 0.24), b = D.T.chestH, K = D.J('chest'), x = s * Math.sin(span) * a.w * 0.92; strand(K, [[x, a.y - 0.3, a.z + 0.02], [x * 1.02, b - 0.72, -1.75], [x * 0.98, b - 0.16, -0.7], [x * 0.94, b - 0.12, 0.6], [x * 0.8, b - 1.0, 1.95], [x * 0.3, 0.3, 1.75]], () => [0.7, 0.18], f, { up: [0, 0.5, -0.5], end: -1 }); for (let k = 0; k < 3; k++) { const yy = a.y + 0.95 - k * 0.72, q = D.front(D.top - b + yy, 0.3); K.push(s * (Math.abs(x) - 0.06 + k * 0.05), yy, q.z * 0.97 - 0.05 + k * 0.03, 0.12, -s * 0.42, s * (0.62 - k * 0.1)); K.box(s * 0.34, 0, 0, 0.9, 0.62, 0.18, lit(f, 0.1 - k * 0.05), { ch: 0.06 }); K.box(s * 0.88, 0, 0, 0.24, 0.4, 0.16, lit(f, -0.04 - k * 0.05), { ch: 0.04 }); K.box(s * 0.3, -0.33, 0.02, 0.8, 0.08, 0.16, lit(f, -0.42), { ch: 0 }); K.pop(); } }
}
// the bow of an apron, behind: its two tails lie down over the skirt, each on a thread of its own (model.js _swing)
function back(D, f, w, s = 1) { const y = w.y - D.T.hipsH + 0.15, z = w.r[1] + 0.5; bow(D.J('spine'), 0, y, z, 1.45 * s, f, { r: [0, Math.PI, 0], tails: 0 }); for (const e of [-1, 1]) D.tie(e, y - 0.35 * s, z + 0.12, s, f); }
const INK = fin('#141216', { k: KIND.poly, gloss: 0.8 }), BRASS = fin('#c9a24a', { k: KIND.chrome, gloss: 0.75 });

const NAN = {
  maid(D, i) { const g = gown(D, i, { apron: 1, apronW: 1.3, apronL: 0.95 }); bibOf(D, g.wh, g.w, 1.65); collar(D, g.wh); buttons(D, D.top - 0.72, 2, 0.56, INK, 0.14, 0.15); back(D, g.wh, g.w); },
  black(D, i) { const g = gown(D, i, { apron: 1, apronW: 1.0, apronL: 0.84, apronLace: 1, laceD: 0.6, puff: 0.94 }); collar(D, g.wh); petals(D, g.wh, D.top - 0.7, -1.4, 1.4, 7, 0.9, 0.24); buttons(D, D.top - 0.5, 1, 0.5, INK, 0.3, 0.16); back(D, g.wh, g.w); },
  nurse(D, i) { const f = cloth(i, i.col, { pat: null }), blue = { ...fin('#9fc3dc', { k: KIND.cloth, gloss: 0.1 }), wear: f.wear }, g = gown(D, i, { f, apron: 1, apronW: 1.1, apronL: 0.9, white: '#fbfbf8', lace: 0, puff: 0.9, sash: blue, short: 0 }); bibOf(D, g.wh, g.w, 0.7, 0.55); collar(D, blue, 'peter'); const c = D.front(D.top - 1.5, 0.28); D.J(c.n).bits(['.##.', '####', '####', '.##.'], 0, c.y, c.z, 0.2, { '#': fin('#c22a2a', { k: KIND.cloth }) }); back(D, g.wh, g.w, 0.7); },
  cafe(D, i) { const g = gown(D, i, { apron: 1, apronW: 0.86, apronL: 0.56, short: 1, lace: 0, puff: 0.92 }); collar(D, g.wh, 'peter'); D.sleeve(0, 0, g.wh, { bare: 1 }); buttons(D, D.top - 0.8, 3, 0.6, g.wh, 0.18, 0.15); back(D, g.wh, g.w, 0.85); const c = D.front(D.top - 1.3, 0.2), K = D.J(c.n); K.box(0.95, c.y, c.z * 0.9, 0.85, 0.34, 0.08, BRASS, { ch: 0.03, r: [0, -0.4, 0] }); },
  librarian(D, i) { const f = cloth(i), cream = { ...fin('#efe6d2', { k: KIND.cloth, gloss: 0.1 }), wear: f.wear }, g = gown(D, i, { f, bodice: f, sleeve: cream, lace: 0, cuff: 1, white: '#efe6d2', puff: 0.86, len: 1.06, R: [4.3, 4.0] }); D.over(D.top - 0.3, D.top - 1.5, 0.15, cream, { a0: -0.5, a1: 0.5, seg: 8 }); collar(D, cream, 'peter'); const c = D.front(D.top - 0.5, 0.3); D.J(c.n).ball(0, c.y, c.z, [0.24, 0.3, 0.1], fin('#a8322e', { k: KIND.glass, gloss: 0.9 }), { seg: 9, n: 5 }); D.J(c.n).ring(0, c.y, c.z, 0.28, 0.06, BRASS, { r: [Math.PI / 2, 0, 0], n: 12 }); void g; },
  clerk(D, i) { const g = gown(D, i, { lace: 0, puff: 0.76, R: [3.9, 3.7], len: 1.0 }); collar(D, g.wh); buttons(D, D.top - 0.9, 4, 0.62, BRASS, 0.17); const c = D.front(D.top - 1.5, 0.22), K = D.J(c.n); K.box(-0.95, c.y, c.z * 0.92, 1.0, 0.42, 0.08, g.wh, { ch: 0.03, r: [0, 0.4, 0] }); K.text('DESK', -0.96, c.y, c.z * 0.92 - 0.06, 0.05, INK, { r: [0, 0.4, 0] }); },
  school(D, i) { const g = gown(D, i, { lace: 0, puff: 0.8, len: 1.08, R: [4.2, 4.0] }); collar(D, g.wh, 'peter'); const c = D.front(D.top - 0.55, 0.34); bow(D.J(c.n), 0, c.y, c.z, 0.5, { ...fin('#8a2a34', { k: KIND.cloth, gloss: 0.3 }), wear: g.f.wear }, { tails: 1.4 }); },
  day(D, i) { const g = gown(D, i, { short: 1, lace: 0, puff: 0.88, len: 0.98, R: [4.4, 4.1] }); collar(D, g.wh, 'peter'); buttons(D, D.top - 0.9, 3, 0.7, g.wh, 0.18, 0.14); },
  hostess(D, i) { const f = cloth(i, i.col, { gloss: 0.3 }), t = { ...fin(mixHex(i.col, '#ffffff', 0.72), { k: KIND.cloth, gloss: 0.3 }), wear: f.wear }, w = D.waist(0.12); D.over(D.top - 0.3, -0.2, 0.1, f); D.sleeve(1.9, 0.1, f); D.skirt({ top: D.T.hipsH * 0.95, r0: [D.front(D.T.hipsH * 0.95, 0.12).w, -D.front(D.T.hipsH * 0.95, 0.12).z], len: D.T.hipsH + legs(D) * 0.94, R: [3.4, 2.6], tight: 1, fin: f, folds: 0, z: 0.2 }); for (const s of [-1, 1]) D.over(D.top - 0.3, w.y + 0.4, 0.14, t, { a0: s > 0 ? 0.02 : -0.2, a1: s > 0 ? 0.2 : -0.02, seg: 3 }); collar(D, t, 'point'); D.band(w.y, 0.55, 0.02 + 0.05, t); const c = D.front(D.top - 1.3, 0.24); D.J(c.n).bits(['#..#', '.##.', '#..#'], -1.25, c.y, c.z * 0.86, 0.17, { '#': BRASS }, { r: [0, 0.42, 0] }); for (const n of ['L', 'R']) { const a = D.P[n === 'L' ? 'l_arm' : 'r_arm']; if (a && a.prof) D.J('elbow' + n).ring(0, -a.L * 0.9, 0, at(a.prof.f, -a.L * 0.9) + 0.14, 0.11, t); } },
  stage(D, i) { const f = cloth(i, i.col, { gloss: 0.75, pat: [PAT.dots, 0.55, 0, packed(mixHex(i.col, '#ffffff', 0.5))] }), w = D.waist(0.1); D.over(D.top - 1.0, -0.2, 0.09, f, {}); D.skirt({ top: D.T.hipsH * 0.95, r0: [D.front(D.T.hipsH * 0.95, 0.12).w, -D.front(D.T.hipsH * 0.95, 0.12).z], len: D.T.hipsH + legs(D) * 1.05, R: [3.6, 2.8], tight: 1, fin: f, folds: 0, z: 0.2 }); D.band(w.y, 0.55, 0.02 + 0.05, BRASS); const c = D.front(D.top - 1.05, 0.14); void c; D.J('chest').ring(0, D.T.chestH + 0.1, 0, (D.T.neckR || 0.5) + 0.2, 0.09, BRASS, { n: 18 }); },
  coverall(D, i) { const f = cloth(i, i.col, { pat: [PAT.denim, 0, 0, 0] }), d = { ...fin(shadeHex(i.col, 0.68), { k: KIND.cloth }), wear: f.wear }, w = D.waist(0.2); D.over(D.top - 0.2, -0.4, 0.2, f); D.sleeve(1.8, 0.2, f); D.trouser(1.95, 0.22, f, { loose: 1, cuff: 1 }); D.band(w.y, 0.55, 0.02 + 0.02, d); for (let k = 0; k < 5; k++) { const c = D.front(D.top - 0.8 - k * 0.95, 0.24); D.J(c.n).disc(0, c.y, c.z, 0.11, BRASS, { n: 7, th: 0.08 }); } const c = D.front(D.top - 1.7, 0.3); for (const s of [-1, 1]) D.J(c.n).box(s * 1.2, c.y, c.z * 0.86, 1.1, 1.0, 0.1, d, { ch: 0.05, r: [0, -s * 0.36, 0] }); D.J('chest').text(String(100 + (D.m.app.seed || 1) % 900), 0, D.T.chestH * 0.62, -D.front(D.top - 1.7, 0.26).z, 0.24, { ...fin('#e8e0c8', { k: KIND.cloth }), wear: f.wear }, { r: [0, Math.PI, 0] }); collar(D, f, 'point'); },
  porter(D, i) { const f = cloth(i, i.col, { gloss: 0.2 }), w = D.waist(0.2); D.over(D.top - 0.1, D.T.hipsH * 0.55, 0.18, f); D.sleeve(1.92, 0.16, f); for (const s of [-1, 1]) for (let k = 0; k < 4; k++) { const c = D.front(D.top - 0.9 - k * 1.05, 0.26); D.J(c.n).ball(s * (1.0 - k * 0.1), c.y, c.z * 0.92, 0.17, BRASS, { seg: 7, n: 4 }); } const K = D.J('chest'), y = D.T.chestH, r = (D.T.neckR || 0.6) + 0.16; K.lathe([[y + D.T.neckH * 0.8, r], [y - 0.1, r + 0.2]], f, { seg: 16 }); K.ring(0, y + D.T.neckH * 0.8, 0, r, 0.09, BRASS, { n: 16 }); for (const [s, n] of [['l_arm', 'L'], ['r_arm', 'R']]) { const a = D.P[s]; if (a && a.prof && a.S.c !== 'labor') { D.J('elbow' + n).ring(0, -a.L * 0.86, 0, at(a.prof.f, -a.L * 0.86) + 0.2, 0.1, BRASS); D.J('shoulder' + n).box(0, a.w * 0.5 + 0.1, 0, a.w * 0.9, 0.24, a.w * 0.8, BRASS, { ch: 0.06 }); } } D.band(w.y, 0.55, 0.02 + 0.02, { ...fin('#1c1a1c', { k: KIND.cloth, gloss: 0.4 }), wear: f.wear }); },
};
function tabard(D, i) { const f = cloth(i, i.col, { pat: null }), s = { ...fin('#e8ecea', { k: KIND.cloth, gloss: 0.9 }), wear: f.wear }, y0 = D.T.hipsH * 0.7; D.over(D.top - 0.4, y0, 0.32, f, { a0: -1.15, a1: 1.15, seg: 14 }); D.over(D.top - 0.4, y0, 0.32, f, { a0: Math.PI - 1.15, a1: Math.PI + 1.15, seg: 14 }); for (const y of [0.44, 0.7]) { const h = D.top * y; for (const a of [0, Math.PI]) D.over(h + 0.26, h - 0.26, 0.36, s, { a0: a - 1.15, a1: a + 1.15, seg: 14 }); } const c = D.front(D.top * 0.58, 0.42); D.J(c.n).text('CIVIC', 0, D.top * 0.58 - D.T.hipsH - D.T.waistH, -c.z, 0.17, INK, { r: [0, Math.PI, 0] }); }

// ================================================================================================= everybody's clothes, on these bodies
function top(D, i, s, tucked) {
  const f = cloth(i, i.col, { gloss: s.mat === 'metal' ? 0.6 : 0.1, k: s.mat === 'metal' || s.kind === 'mail' ? KIND.chrome : KIND.cloth }), d = { ...fin(shadeHex(i.col, 0.7), { k: KIND.cloth }), wear: f.wear }, T = D.T, w = D.waist(0.14), loose = ['sweater', 'robe', 'tunic', 'wrap'].includes(s.kind) ? 0.3 : s.fit === 'tight' || s.kind === 'corset' ? 0.08 : 0.17;
  const neck = { scoop: 1.0, v: 0.9, off_shoulder: 1.25, crew: 0.3, turtle: -0.2, high: 0, collar: 0.25, stand: 0.1, hood: 0.3, fur: 0.2, torn: 0.9 }[s.neck] ?? 0.35, long = { knee: 1, shin: 1.5, ankle: 1.85, floor: 1.95, thigh: 0.55 }[s.length], y0 = s.length === 'crop' ? w.y + 0.2 : s.length === 'waist' || tucked ? T.hipsH * 0.72 : T.hipsH * 0.3;
  D.over(D.top - neck, s.kind === 'corset' ? T.hipsH * 0.6 : long ? w.y - 0.2 : y0, loose, f);
  if (s.sleeve && s.sleeve !== 'none') { if (s.sleeve === 'puff') for (const [a, n] of [['l_arm', 'L'], ['r_arm', 'R']]) if (D.P[a] && D.P[a].S.c !== 'labor') D.J('shoulder' + n).ball(0, 0, 0, D.P[a].w * 0.5 + 0.6, f, { seg: 14, n: 8 }); D.sleeve(s.sleeve === 'long' ? (s.rolled ? 1.45 : 1.94) : s.sleeve === 'wide' ? 1.9 : 0.62, loose + 0.02, f, { wide: s.sleeve === 'wide' ? 1.1 : 0, grow: s.sleeve === 'short' ? 0.08 : 0 }); } else if (s.sleeve === undefined && ['shirt', 'sweater'].includes(s.kind)) D.sleeve(1.94, loose, f);
  if (long) { const len = T.hipsH + D.B.thighLen + (long > 1 ? (long - 1) * D.B.shinLen : -(1 - long) * D.B.thighLen), full = s.skirt === 'full' || s.skirt === 'flared' ? 1.5 : s.skirt === 'tight' ? 0 : 0.8; D.skirt({ top: w.y, r0: w.r, len: len - (T.hipsH - w.y), R: [D.front(1, 0.3).w + full, -D.front(1, 0.3).z + full], bell: full > 1 ? 1.1 : 0.6, fin: f, tight: s.skirt === 'tight', folds: full > 1 ? 0.035 : 0.015, z: 0.1, apron: s.apron ? { fin: { ...fin(WHITE, { k: KIND.cloth }), wear: f.wear }, w: 0.9, len: 0.8 } : null }); }
  if (s.neck === 'collar' || s.neck === 'sailor') collar(D, s.neck === 'sailor' ? d : f); if (['turtle', 'stand', 'high'].includes(s.neck)) D.J('chest').lathe([[T.chestH + T.neckH * 0.8, (T.neckR || 0.6) + 0.18], [T.chestH - 0.3, (T.neckR || 0.6) + 0.46]], f, { seg: 16 });
  if (s.neck === 'hood' || s.hood) { const K = D.J('chest'); K.push(0, T.chestH + 0.1, 0.9, 0.5, 0, 0); K.ring(0, 0, 0, 1.6, 0.6, f, { Rz: 1.3, n: 18 }); K.pop(); }
  if (s.buttons) buttons(D, D.top - 0.8, 5, 0.9, { ...fin(i.col2 || '#e8e0d0', { k: KIND.poly }), wear: 0 }, loose + 0.06, 0.12); if (s.belt || s.sash || s.obi) D.band(w.y, (s.obi ? 1.6 : 0.7), loose + 0.05, s.belt ? { ...fin('#4a3424', { k: KIND.cloth, gloss: 0.4, pat: [PAT.leather, 0, 0, 0] }), wear: f.wear } : { ...fin(i.col2 || '#8a2a3a', { k: KIND.cloth }), wear: f.wear });
  if (s.tie) { const c = D.front(D.top - 0.6, loose + 0.1); D.J(c.n).box(0, c.y - 1.0, c.z - 0.06, 0.5, 2.2, 0.1, { ...fin(i.col2 || '#8a2a3a', { k: KIND.cloth }), wear: f.wear }, { ch: 0.03, t: [0.5, 1] }); }
}
// what goes on first, when there is nothing over it: a plain band round the chest, plain shorts.  (Under a dress, under trousers: nobody sees it, and it is not drawn)
const covers = (s) => !!(s.nan && s.nan !== 'tabard' && s.nan !== 'porter' || ['knee', 'shin', 'ankle', 'floor', 'thigh'].includes(s.length) || ['dress', 'robe'].includes(s.kind));
function band(D, i, s) {
  const f = cloth(i, i.col, { gloss: 0.08 }), T = D.T, y1 = D.top - (s.kind === 'sportsbra' ? 1.1 : 1.7), y0 = Math.max(T.hipsH + T.waistH * 0.9, D.top - T.chestH * (s.kind === 'wrap' ? 0.98 : 0.86)), e = 0.1, hem = lit(f, -0.16);
  D.over(y1, y0, e, f, { top: true }); D.over(y0 + 0.42, y0, e + 0.05, hem); if (s.kind === 'wrap') { for (let k = 1; k < 4; k++) { const y = lerp(y0, y1, k / 4); D.over(y + 0.1, y - 0.1, e + 0.04, hem); } return; }
  for (const a of [-0.62, 0.62, Math.PI - 0.62, Math.PI + 0.62]) D.over(D.top - 0.2, y1 - 0.1, e + 0.02, hem, { a0: a - 0.13, a1: a + 0.13, seg: 2 });
}
function small(D, i, s) {
  const f = cloth(i, i.col, { gloss: 0.08 }), T = D.T, e = 0.1, y1 = T.hipsH * (s.kind === 'boxers' ? 0.86 : 0.7), hem = lit(f, -0.16);
  D.over(y1, -0.6, e, f); D.over(y1 + 0.02, y1 - 0.5, e + 0.05, hem); if (s.kind === 'boxers') D.trouser(s.long ? 0.62 : 0.36, 0.2, f, { loose: 1, cap: true }); else D.trouser(0.1, 0.12, f, {});
  if (s.kind === 'loincloth') for (const a of [0, Math.PI]) { const c = D.front(y1 - 0.4, 0.28), z = a ? -c.z : c.z; D.J('hips').box(0, y1 - 2.4, z, 2.4, 4.0, 0.14, f, { ch: 0.03, t: [1, 1], b: [0.86, 1] }); }
}
function bottom(D, i, s) {
  const f = cloth(i, i.col, { pat: s.seams ? [PAT.denim, 0, 0, 0] : undefined, gloss: s.mat === 'leather' ? 0.5 : 0.08 }), T = D.T, y1 = T.hipsH * 0.94, e = { skin: 0.07, slim: 0.12, tight: 0.09, regular: 0.18, loose: 0.3, wide: 0.42, full: 0.4 }[s.fit] ?? 0.18, c = D.front(y1, 0.12);
  if (s.kind === 'skirt') { const k = { mini: 0.5, hot: 0.4, short: 0.62, knee: 1, ankle: 1.8, full: 1.9 }[s.length] ?? 1, len = T.hipsH + (k <= 1 ? k * D.B.thighLen : D.B.thighLen + (k - 1) * D.B.shinLen), fl = s.fit === 'tight' ? 0 : s.fit === 'full' || s.fit === 'pleated' ? 1.4 : 0.8; D.skirt({ top: y1, r0: [c.w, -c.z], len, R: [D.front(1, 0.3).w + fl, -D.front(1, 0.3).z + fl], fin: s.fit === 'pleated' ? { ...f, pat: f.pat || [PAT.bands, 0.8, 0.12, packed(shadeHex(i.col, 0.6))] } : f, tight: s.fit === 'tight', folds: s.fit === 'pleated' ? 0.05 : 0.025, bell: 0.8, z: 0.15 }); }
  else { const k = { hot: 0.4, short: 0.75, knee: 1.05, capri: 1.55, ankle: 1.96, full: 1.98 }[s.length] ?? 1.96; D.over(y1, -0.5, e * 0.8 + 0.04, f); D.trouser(k, e, f, { loose: e > 0.25, flare: s.flare ? 0.7 : 0, cuff: 0 }); if (s.kind === 'overalls') { D.over(D.top * 0.8, y1, 0.24, f, { a0: -0.72, a1: 0.72, seg: 10 }); for (const x of [-1, 1]) { const a = D.front(D.top * 0.8, 0.3); D.J('chest').tube([[x * a.w * 0.5, a.y, a.z * 0.92], [x * a.w * 0.56, T.chestH - 0.2, -0.5], [x * a.w * 0.5, T.chestH * 0.8, 1.4], [x * a.w * 0.3, 0.4, -a.z * 0.9]], 0.2, f, { seg: 5, flat: [1.4, 0.4] }); D.J(a.n).ball(x * a.w * 0.5, a.y, a.z * 0.96, 0.16, BRASS, { seg: 6, n: 4 }); } } }
  D.J(c.n).ring(0, c.y, 0, c.w + e * 0.5, 0.16, { ...f, pat: null, c: f.c.map((v) => v * 0.7) }, { Rz: -c.z + e * 0.5, n: 22, flat: [0.6, 1.3] });
}
function jacket(D, i, s, under) {
  const e = under ? 0.38 : 0.26, lea = s.mat === 'leather', f = cloth(i, i.col, { gloss: lea ? 0.45 : 0.08, pat: lea ? [PAT.leather, 0, 0, 0] : s.quilted ? [PAT.quilt, 0, 0, 0] : undefined }), d = { ...fin(shadeHex(i.col, 0.68), { k: KIND.cloth }), wear: f.wear }, T = D.T, gap = s.kind === 'cloak' ? 1.1 : 0.34, long = { knee: 1, shin: 1.5, thigh: 0.6 }[s.length] || (s.kind === 'coat' ? 1 : 0), w = D.waist(e);
  if (s.kind === 'apron') { D.over(D.top - 1.2, T.hipsH, e, f, { a0: -0.75, a1: 0.75, seg: 10 }); D.skirt({ top: T.hipsH, r0: [D.front(T.hipsH, e).w, -D.front(T.hipsH, e).z], len: T.hipsH + D.B.thighLen * 0.8, R: [D.front(1, 0.5).w + 0.5, -D.front(1, 0.5).z + 0.5], fin: f, gap: 0, folds: 0.01 }); return; }
  if (s.kind === 'sash') { const a = D.front(D.top - 0.4, 0.3); D.J('chest').tube([[a.w * 0.9, a.y, -0.4], [0.6, T.chestH * 0.5, D.front(D.top - T.chestH * 0.5, 0.3).z], [-a.w * 0.8, 0.0, -0.9]], 0.5, f, { seg: 6, flat: [1.6, 0.3] }); return; }
  D.over(D.top - 0.15, long ? w.y : T.hipsH * 0.4, e, f, { a0: gap, a1: TAU - gap, seg: 20 });
  if (!s.sleeveless && !['vest', 'tabard', 'cloak'].includes(s.kind)) D.sleeve(1.95, e, f, { wide: s.sleeve === 'wide' ? 0.9 : 0 });
  if (s.lapels || s.buttons || s.zip) for (const x of [-1, 1]) D.over(D.top - 0.4, D.top * 0.55, e + 0.06, d, { a0: x > 0 ? gap : -gap - 0.24, a1: x > 0 ? gap + 0.24 : -gap, seg: 3 });
  if (long) D.skirt({ top: w.y, r0: w.r, len: T.hipsH + D.B.thighLen + (long - 1) * D.B.shinLen - (T.hipsH - w.y), R: [D.front(1, 0.6).w + (s.kind === 'cloak' ? 1.6 : 0.7), -D.front(1, 0.6).z + (s.kind === 'cloak' ? 1.6 : 0.7)], fin: f, gap, folds: 0.02, bell: 0.7, seg: 31 });
  if (s.fur) D.J('chest').ring(0, T.chestH - 0.1, 0, (T.neckR || 0.6) + 0.9, 0.42, { ...fin(mixHex(i.col2 || '#c8b89a', '#ffffff', 0.3), { k: KIND.cloth, pat: [PAT.fur, 0, 0, 0] }), wear: f.wear }, { n: 18 }); else D.J('chest').lathe([[T.chestH + T.neckH * 0.6, (T.neckR || 0.6) + 0.34], [T.chestH - 0.3, (T.neckR || 0.6) + 0.7]], f, { seg: 16, a0: 0.4, a1: TAU - 0.4 });
}
function hose(D, i, s) {
  const f = cloth(i, i.col, { gloss: 0.18 }), k = { ankle: 0.3, calf: 0.55, knee: 0.85, thigh: 1.5 }[s.height] ?? 0.85;
  for (const [n, X] of [['l_leg', 'L'], ['r_leg', 'R']]) { const l = D.P[n]; if (!l || !l.prof || l.S.c === 'labor' || l.S.c === 'basic') continue; const q = l.prof, r = dense(q.f, 10).filter((e) => e[0] < -l.B * (1 - Math.min(1, k)) + 0.01).map((e) => [e[0], e[1] + 0.05, (e[2] ?? e[1]) + 0.05, e[3] || 0, e[4] || 0]); if (r.length > 1) D.J('knee' + X).lathe(r, f, { seg: 16, sq: q.sq || 0, c: q.c }); if (k > 1) { const u = dense(q.u, 10).filter((e) => e[0] < -l.A * (1 - (k - 1)) + 0.01).map((e) => [e[0], e[1] + 0.05, (e[2] ?? e[1]) + 0.05, e[3] || 0, e[4] || 0]); if (u.length > 1) D.J('hip' + X).lathe(u, f, { seg: 16, c: q.c }); } }
}
function shoes(D, i, s) {
  const f = cloth(i, i.col, { gloss: 0.6, k: KIND.poly, pat: null });
  for (const [n, X] of [['l_leg', 'L'], ['r_leg', 'R']]) {
    const l = D.P[n]; if (!l || !l.prof || l.S.c === 'labor') continue;
    if (l.reshoe) { l.reshoe(D.J('knee' + X), D.J('ankle' + X), f); continue; }
    if (s.kind === 'boots') { const h = { ankle: 0.2, mid: 0.36, calf: 0.5, knee: 0.8 }[s.height] ?? 0.4, r = dense(l.prof.f, 12).filter((e) => e[0] < -l.B * (1 - h)).map((e) => [e[0], e[1] + 0.14, (e[2] ?? e[1]) + 0.14, 0, e[4] || 0]); if (r.length > 1) D.J('knee' + X).lathe(r, f, { seg: 14, sq: l.prof.sq || 0, c: l.prof.c }); }
  }
}

// ================================================================================================= on the head
export function hat(K, H, i, s, m) {
  const f = cloth(i, i.col, { gloss: 0.12 }), w = { ...fin('#f8f3ec', { k: KIND.cloth, gloss: 0.14, paint: 0.7 }), wear: f.wear }, c = H.S.c, k = H.k || 1, y = H.hat.y, r = H.hat.r, hair = H.swing.length || ['nandroid', 'fembot'].includes(c) ? 0.55 * k : 0.05, R = r + hair, T = H.top || H.h;
  const g = { ...f, wear: f.wear }, d = { ...fin(shadeHex(i.col, 0.65), { k: KIND.cloth }), wear: f.wear };
  void m;
  switch (s.nan) {
    case 'headband': {
      // five petals, the middle one the tallest, standing up behind the fringe: cut from stiff cloth
      const e = H.square ? 5.1 * k : H.w + hair * 0.9, cy = T * 0.52, top = T - cy + (H.square ? 1.25 * k : hair * 0.8), z = (H.square ? -1.9 : -1.2) * k, P = []; for (let q = 0; q <= 10; q++) { const a = lerp(-1.62, 1.62, q / 10); P.push([Math.sin(a) * e, cy + Math.cos(a) * top, z]); }
      strand(K, P, () => [0.95 * k, 0.3 * k], lit(w, -0.06), { up: [0, 1, 0], end: -1 });
      for (let q = 0; q < 5; q++) {
        const n = Math.abs(q - 2), a = (q - 2) * 0.56, h = [4.3, 3.5, 2.5][n] * k, wd = [2.9, 2.6, 2.1][n] * k, x = Math.sin(a) * e * 1.02, y = cy + Math.cos(a) * top - 0.1 * k; K.push(x, y, z - (0.1 - n * 0.12) * k, -0.12, 0, -a * 0.72);
        K.lathe([[1, 0.3], [0.9, 0.62], [0.72, 0.88], [0.46, 1], [0.2, 0.92], [0, 0.66]].map(([t, r]) => [t * h, r * wd / 2, 0.3 * k * (0.7 + 0.3 * r)]), (u, v) => lit(w, 0.2 - v * 0.34), { c: 0.24, top: lit(w, 0.24) });
        K.pop();
      } return;
    }
    case 'nurse': K.push(0, T + hair * 0.6, -0.4, -0.16, 0, 0); K.hexa([[-1.7, 0, -1.6], [1.7, 0, -1.6], [-2.0, 1.7, -1.3], [2.0, 1.7, -1.3], [-1.9, 0, 1.0], [1.9, 0, 1.0], [-2.1, 1.3, 1.2], [2.1, 1.3, 1.2]].map((e) => e.map((v) => v * k)), w, { ch: 0.16 }); K.bits(['.#.', '###', '.#.'], 0, 0.95 * k, -1.62 * k, 0.32 * k, { '#': fin('#c22a2a', { k: KIND.cloth }) }); K.pop(); return;
    case 'soda': K.push(0, T + hair * 0.5, -0.2, -0.1, 0, 0.12); K.hexa([[-1.5, 0, -2.4], [1.5, 0, -2.4], [-0.3, 1.7, -2.2], [0.3, 1.7, -2.2], [-1.5, 0, 2.4], [1.5, 0, 2.4], [-0.3, 1.7, 2.2], [0.3, 1.7, 2.2]].map((e) => e.map((v) => v * k)), w, { ch: 0.1 }); K.box(0, 0.2 * k, 0, 3.2 * k, 0.4 * k, 4.9 * k, { ...fin(i.col2 && i.col2 !== '#ffffff' ? '#c8302c' : '#c8302c', { k: KIND.cloth }), wear: f.wear }, { ch: 0.08 }); K.pop(); return;
    case 'ribbon': { const p = []; for (let q = 0; q <= 16; q++) { const a = lerp(-1.5, 1.5, q / 16); p.push([Math.sin(a) * (H.w + hair), T * 0.52 + Math.cos(a) * (T * 0.48 + 0.5 * k), -0.3 * k]); } K.tube(p, 0.16, g, { seg: 5, flat: [1.9, 0.5], up: [0, 1, 0] }); bow(K, 1.5 * k, T + 0.75 * k, -0.6 * k, 0.95 * k, g, { r: [0.1, 0, -0.36], tails: 0.9 }); return; }
    case 'pillbox': K.push(0.3 * k, y + hair * 0.4, 0, 0, 0, -0.12); K.lathe([[1.9 * k, r * 0.68], [1.8 * k, r * 0.76], [0, r * 0.82]], g, { seg: 20, top: true }); K.ring(0, 0.3 * k, 0, r * 0.84, 0.14 * k, BRASS, { n: 20 }); K.tube([[-r * 0.8, 0, -0.3], [-r * 0.95, -y * 0.6, -r * 0.5], [0, -y * 0.86, -r * 0.7], [r * 0.95, -y * 0.6, -r * 0.5], [r * 0.8, 0, -0.3]], 0.07, INK, { seg: 4 }); K.pop(); return;
    default: break;
  }
  const st = s.style || 'cap', crown = (h, R1, ff, o = {}) => K.lathe([[y + h, 0.05], [y + h * 0.94, R1 * 0.6], [y + h * 0.66, R1 * 0.92], [y + h * 0.2, R1], [y, R1 * (o.b || 1)]], ff, { seg: 20 }), brim = (R1, ff, dy = 0, z = 0) => { K.lathe([[y + 0.16, r * 0.9, r * 0.9, 0, z], [y + dy + 0.12, R1, R1, 0, z], [y + dy, R1, R1, 0, z], [y, r * 0.9, r * 0.9, 0, z]], ff, { seg: 24 }); };
  switch (st) {
    case 'straw': case 'wide': case 'boater': case 'bucket': { const sf = st === 'bucket' ? g : { ...g, pat: [PAT.weave, 0, 0, 0] }; if (st === 'boater') { K.lathe([[y + 1.6 * k, 0.05], [y + 1.6 * k, R * 0.94], [y, R * 0.96]], sf, { seg: 22 }); brim(R * 1.6, sf); } else { crown(2.2 * k, R, sf); brim(R * (st === 'bucket' ? 1.36 : 1.9), sf, st === 'bucket' ? -0.8 * k : -0.3 * k); } K.ring(0, y + 0.35 * k, 0, R * 1.0, 0.2, d, { n: 22, flat: [0.5, 1.6] }); break; }
    case 'top': K.lathe([[y + 4.0 * k, 0.05], [y + 4.0 * k, R * 0.92], [y, R * 0.86]], { ...g, gloss: 0.4 }, { seg: 22 }); brim(R * 1.4, { ...g, gloss: 0.4 }); K.ring(0, y + 0.4 * k, 0, R * 0.88, 0.24, d, { n: 22, flat: [0.5, 1.6] }); break;
    case 'helmet': case 'hardhat': { const hf = { ...g, k: st === 'helmet' ? KIND.chrome : KIND.poly, gloss: 0.6 }; crown(2.5 * k, R * 1.06, hf); K.box(0, y + 0.1, -R * 0.96, R * 1.4, 0.2, 1.2 * k, hf, { ch: 0.06 }); if (st === 'hardhat') K.box(0, y + 2.2 * k, 0, 0.6 * k, 0.6 * k, R * 1.6, hf, { ch: 0.14 }); break; }
    case 'beanie': case 'toque': crown((st === 'toque' ? 4.2 : 2.4) * k, R * (st === 'toque' ? 1.16 : 1.02), { ...g, pat: g.pat || [PAT.knit, 0, 0, 0] }); K.ring(0, y + 0.2 * k, 0, R * 1.0, 0.36 * k, d, { n: 20, flat: [0.6, 1.5] }); break;
    case 'fur': case 'animal_hood': crown(2.4 * k, R * 1.12, { ...g, pat: [PAT.fur, 0, 0, 0] }); K.ring(0, y + 0.3 * k, 0, R * 1.12, 0.6 * k, { ...d, pat: [PAT.fur, 0, 0, 0] }, { n: 20 }); if (st === 'animal_hood') for (const x of [-1, 1]) K.ball(x * r * 0.7, y + 2.5 * k, 0, 0.7 * k, g, { seg: 8, n: 5 }); break;
    case 'circlet': case 'diadem': case 'headband': case 'kanzashi': K.ring(0, y - 0.4 * k, 0, R * 1.0, 0.13 * k, st === 'headband' ? g : BRASS, { n: 26, r: [0.12, 0, 0] }); if (st !== 'headband') K.ball(0, y - 0.2 * k, -R, 0.3 * k, { ...fin(i.col2 || '#3a8a6a', { k: KIND.glass, gloss: 0.95 }), wear: 0 }, { seg: 8, n: 5 }); break;
    case 'scarf': case 'hood': K.lathe([[y + 2.0 * k, 0.05], [y + 1.7 * k, R * 0.8], [y, R * 1.08], [y * 0.4, R * 1.12], [0.2, R * 0.9]], g, { seg: 22, a0: 0.85, a1: TAU - 0.85 }); break;
    default: crown(1.9 * k, R * 1.02, g); K.push(0, y + 0.1, -R * 0.9, 0.12, 0, 0); K.lathe([[0.14, R * 0.8, 1.7 * k, 0, 0], [0, R * 0.84, 1.8 * k, 0, 0]], st === 'peaked' ? { ...INK } : g, { seg: 14, a0: -1.5, a1: 1.5, cap: true }); K.pop(); if (s.badge || st === 'peaked') K.disc(0, y + 1.1 * k, -R * 0.92, 0.42 * k, BRASS, { n: 8 }); break;
  }
}
function eyewear(K, H, i, s) {
  const f = { ...fin(i.col, { k: KIND.poly, gloss: 0.7 }), wear: wearOf(i) }, k = H.k || 1, c = H.S.c, y = (c === 'nandroid' ? 4.05 : c === 'fembot' ? 4.0 : H.ear) * k, x = (c === 'nandroid' ? 1.88 : 1.3) * k, z = -(H.r(y)[1] + (c === 'nandroid' ? 0.86 : 0.32) * k), R = (c === 'nandroid' ? 1.72 : 0.95) * k;
  if (s.kind === 'glasses' || s.kind === 'goggles') { const sh = s.frame === 'shades' || s.kind === 'goggles'; for (const e of [-1, 1]) { const q = s.frame === 'square' ? 0.6 : 0; K.push(e * x, y, z, Math.PI / 2, 0, e * 0.34); if (q) K.lathe([[0.1, R, R * 0.8, 0, 0, 0.7], [-0.1, R, R * 0.8, 0, 0, 0.7]], f, { seg: 16 }); else K.ring(0, 0, 0, R, 0.1 * (s.kind === 'goggles' ? 2.4 : 1), f, { n: 20 }); if (sh) K.lathe([[0.04, R * 0.98, R * (q ? 0.78 : 0.98), 0, 0, q], [-0.04, R * 0.98, R * (q ? 0.78 : 0.98), 0, 0, q]], fin('#101318', { k: KIND.glass, gloss: 0.95 }), { seg: 16, cap: true }); K.pop(); K.tube([[e * (x + R * 0.9), y + 0.2, z + 0.4], [e * (H.w + 0.2), y + 0.3, -1.2 * k], [e * (H.w + 0.15), y + 0.1, 0.4]], 0.08, f, { seg: 4 }); } K.rod([-x + R * 0.9, y + 0.1, z - 0.1], [x - R * 0.9, y + 0.1, z - 0.1], 0.09, f, { seg: 5 }); }
  else if (s.kind === 'monocle') { K.ring(x, y, z, R * 0.92, 0.09, BRASS, { r: [Math.PI / 2, 0, 0.34], n: 20 }); K.tube([[x + R * 0.8, y - 0.4, z], [x + R, y - 2.4 * k, z + 0.6], [x * 1.2, 0.2, z + 1.4]], 0.04, BRASS, { seg: 3 }); }
  else if (s.kind === 'eyepatch') { K.push(x, y, z - 0.05, 0, -0.34, 0); K.ball(0, 0, 0, [R * 1.02, R * 0.96, 0.14], f, { seg: 12, n: 6 }); K.pop(); K.tube([[x + R, y + 0.6, z + 0.4], [H.w + 0.3, y + 1.4, 0], [0, y + 2.0, H.w], [-H.w - 0.2, y + 2.0, 0], [x - R, y + 1.0, z]], 0.08, f, { seg: 4 }); }
  else { const m = { ...cloth(i), wear: wearOf(i) }, q = H.r(1.8 * k); K.lathe([[2.9 * k, H.r(2.9 * k)[0] + 0.12, H.r(2.9 * k)[1] + 0.2], [1.6 * k, q[0] + 0.2, q[1] + 0.34], [0.5 * k, H.r(0.5 * k)[0] + 0.3, H.r(0.5 * k)[1] + 0.3]], m, { seg: 14, a0: s.kind === 'scarf' ? -Math.PI : -1.1, a1: s.kind === 'scarf' ? Math.PI : 1.1 }); }
}
