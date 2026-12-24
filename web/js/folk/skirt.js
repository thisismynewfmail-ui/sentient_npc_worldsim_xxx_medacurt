// Skirts, dresses, the tails of coats, aprons, tabards: cloth that hangs round the legs (or before, or behind them), in folds.
//
// Where it goes is worked out as rings, waist to hem, as person.js's Skirt did (which this takes over from): pushed forward by
// the leg that is forward and back by the one behind, a lap over the thighs of whoever sits and a fall from their knees, lying
// flat under whoever lies, resting on the floor and never through it. What is new is the cloth: each ring a rounded shape of
// many corners instead of four, in as many folds as the garment has (pleats, gathers, a plain fall), and late - it swings after
// the hips when they turn, flares in a spin, and beats a little time of its own with each step.
//
// p: {top: the waist (the hips' frame), len, w0, d0, w1, d1 (waist and hem, full), z, folds, deep (how deep they are), rect: [u, v,
//     w, h] on the atlas, strip: [side, front] widths on it, cut: the part of the round it has ('all' | 'front' | 'back' | 'open': all
//     but a gap before), gap, tight}
import * as THREE from 'three';
import { AU } from '../skin.js';
import { folkMaterial } from './material.js';
import { clamp, lerp } from '../util.js';

const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); }, TAU = Math.PI * 2, E = 0.02;

export class Drape {
  constructor(p, B) {
    this.p = p; p.topY = p.top; this.B = B; this.a = {}; this.segs = p.len - p.top > B.thighLen + 0.6 ? 3 : 1;
    const N = this.N = p.cols || clamp(Math.round((p.folds || 0) * 2) || 12, 12, 28), M = this.M = clamp(Math.ceil(p.len / 2.4), 2, 6);
    // the columns: where each is round the body (0..1 of the strip right | front | left | back), and its fold in or out
    const [sd, sw] = p.strip, all = 2 * (sd + sw), from = p.cut === 'front' ? sd / all : p.cut === 'back' ? (2 * sd + sw) / all : p.cut === 'open' ? (sd + sw / 2 + p.gap) / all : 0, span = p.cut === 'front' || p.cut === 'back' ? sw / all : p.cut === 'open' ? 1 - (2 * p.gap) / all : 1;
    this.u = []; for (let i = 0; i <= N; i++) this.u.push(from + (span * i) / N);
    this.closed = !p.cut || p.cut === 'all';
    this.f = this.u.map((_, i) => (p.folds ? (i % 2 ? -1 : 1) : 0) * (this.closed && i === N ? 1 : 1)); if (this.closed && N % 2) this.f[N] = this.f[0];
    const q = N * M, pos = (this.pos = new Float32Array(q * 12)), nor = (this.nor = new Float32Array(q * 12)), uv = new Float32Array(q * 8), sh = new Float32Array(q * 4), ix = [];
    this.P = new Float32Array((N + 1) * (M + 1) * 3);
    let k = 0; const [X, Y, W, H] = p.rect;
    for (let r = 0; r < M; r++) for (let c = 0; c < N; c++, k++) {
      const ua = this.u[c] % 1.0000001, ub = this.u[c + 1] > 1.0000001 ? this.u[c + 1] - 1 : this.u[c + 1], a = (X + ua * W + E) / AU, b = (X + (ub <= ua ? ua + span / N : ub) * W - E) / AU, t = 1 - (Y + (r / M) * H + E) / AU, d = 1 - (Y + ((r + 1) / M) * H - E) / AU;
      uv.set([a, t, b, t, b, d, a, d], k * 8); const v = k * 4; ix.push(v + 3, v + 2, v + 1, v + 3, v + 1, v);
      const f = p.folds ? 0.94 : 1; sh.set([r ? 1 : 0.92, r ? 1 : 0.92, this.f[c + 1] < 0 ? f - 0.05 : f + 0.05, this.f[c] < 0 ? f - 0.05 : f + 0.05], v);
    }
    const g = (this.geo = new THREE.BufferGeometry());
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('aSh', new THREE.BufferAttribute(sh, 1)); g.setIndex(ix);
    this.mesh = null; this.sx = 0; this.sz = 0; this.vx = 0; this.vz = 0; this.tw = 0; this.tv = 0; this.fl = 0; this.last = null; this.t = 0;
  }
  attach(mat) { this.mat = folkMaterial({ map: mat.map, side: THREE.DoubleSide }); this.mat.userData.uLight = mat.userData.uLight; this.mesh = new THREE.Mesh(this.geo, this.mat); this.mesh.frustumCulled = false; this.share(mat); }
  // (lit as the body is: one set of uniforms for both)
  share(mat) { const o = this.mat.onBeforeCompile; this.mat.onBeforeCompile = (sh, r) => { o(sh, r); for (const k of ['uLight', 'uTorch', 'uRot']) sh.uniforms[k] = mat.userData[k]; }; }
  update(a) { this.a = a; }
  dispose() { this.geo.dispose(); if (this.mat) this.mat.dispose(); if (this.mesh && this.mesh.parent) this.mesh.parent.remove(this.mesh); }

  // person.js Skirt's rings: {y: [front, back], zf, zb, w (half)}
  _rings(a) {
    const p = this.p, B = this.B, fwd = clamp(a.fwd || 0, 0, 1.6), back = clamp(a.back || 0, 0, 1.2), spread = clamp(a.spread || 0, 0, 0.8), total = p.len, below = total - p.top, thigh = Math.min(below, B.thighLen);
    const fl = (k) => [lerp(p.w0, p.w1, Math.pow(k, 0.86)) / 2, lerp(p.d0, p.d1, Math.pow(k, 0.86)) / 2], [w0, d0] = fl(0), R0 = { y: [p.top, p.top], zf: -d0 + p.z * 0.4, zb: d0 + p.z * 0.6, w: w0 };
    const k1 = this.segs === 3 ? (p.top + thigh) / total : 1, [w1, d1] = fl(k1), half = B.legD / 2 + 0.42, flat = clamp(a.lie || 0);
    const fz = -Math.max(d1 - p.z, (thigh + (thigh < below + 0.01 && thigh >= B.thighLen ? half * 0.8 : 0)) * Math.sin(fwd) + half * Math.cos(fwd) + 0.2) + p.z, fy = -thigh * Math.cos(fwd);
    const bz = lerp(Math.max(d1 + p.z, thigh * Math.sin(back) + half + 0.2 + p.z), Math.max(d0, half + 0.2) + p.z, flat); let by = -thigh * Math.cos(back);
    if (fwd > 1.0) by = lerp(by, -half * 0.6, clamp((fwd - 1.0) / 0.4));
    const K = { y: [fy - (fwd > 0.9 ? half * 0.8 : 0), by], zf: fz, zb: bz, w: w1 + spread * thigh * 0.6 };
    // the hips themselves: the cloth lies over them on its way down
    const mix = (A, C, k) => ({ y: [lerp(A.y[0], C.y[0], k), lerp(A.y[1], C.y[1], k)], zf: lerp(A.zf, C.zf, k), zb: lerp(A.zb, C.zb, k), w: lerp(A.w, C.w, k) });
    const hipK = clamp((p.top - 0.9) / Math.max(0.5, p.top + thigh), 0.02, 0.9), Hp = mix(R0, K, hipK); Hp.w = Math.max(Hp.w, (B.hipsW / 2 + 0.3) * 1.08); Hp.zb = Math.max(Hp.zb, (B.hipsD / 2 + B.rear + 0.36) * 1.12); Hp.zf = Math.min(Hp.zf, -(Math.max(B.hipsD, B.legD) / 2 + 0.34) * 1.09 - B.belly * 0.3); K.w = Math.max(K.w, Hp.w * 0.98, (B.legX + B.legW / 2 + 0.3) * 1.08 + spread * thigh * 0.5);      // (its corners are rounded off: so much more, for what is under them)
    const out = p.top > 1.6 ? [R0, Hp] : [R0];
    if (this.segs === 1) { out.push(K); return out; }
    const rest = below - thigh, [w2, d2] = fl(1), sf = clamp(a.shin || 0, -1.6, 1.6), H = { y: [K.y[0] - rest * Math.cos(sf * 0.5), by - rest], zf: Math.min(fz - (d2 - d1), fz - rest * Math.sin(Math.max(0, sf)) * 0.6), zb: bz + (d2 - d1) * (1 - flat), w: w2 + spread * below * 0.5 };
    const th = clamp(a.fwd || 0, 0, 2.5), bent = a.lap ? smooth((th - 0.7) / 0.45) * (1 - flat) : 0, kr = Math.min(0.5, rest / 2), over = mix(R0, K, 1 - kr / (p.top + thigh)), under = mix(K, H, kr / Math.max(kr, rest));
    if (bent > 0) {
      const sg = clamp(a.shin || 0, -2.2, 1.2), sT = Math.sin(th), cT = Math.cos(th), sS = Math.sin(sg), cS = Math.cos(sg), g = half + 0.15, ay = -(thigh + g * 0.8) * cT + g * sT, az = -(thigh + g * 0.8) * sT - g * cT, cy = -thigh * cT + g * sS + g * 0.4 * cS, cz = -thigh * sT - g * cS + g * 0.4 * sS;
      R0.y = [lerp(R0.y[0], Math.max(R0.y[0], g * sT - cT * (-g * cT - R0.zf) / sT + 0.1), bent), R0.y[1]];
      const left = clamp(total - Math.hypot(ay - R0.y[0], az - R0.zf) - Math.hypot(cy - ay, cz - az), 0.6, rest + 3), o2 = Math.max(0, sg);
      over.y[0] = lerp(over.y[0], ay, bent); over.zf = lerp(over.zf, az, bent); under.y[0] = lerp(under.y[0], cy, bent); under.zf = lerp(under.zf, cz, bent); H.y[0] = lerp(H.y[0], cy - left * Math.cos(o2), bent); H.zf = lerp(H.zf, cz - left * Math.sin(o2), bent);
      if (out.length > 1) { out[1].y[0] = lerp(out[1].y[0], lerp(R0.y[0], ay, 0.3), bent); out[1].zf = lerp(out[1].zf, lerp(R0.zf, az, 0.3), bent); }
    }
    out.push(over, under, H); return out;
  }

  step(dt, s, m, ctx) {
    const a = this.a, p = this.p, B = this.B, far = ctx.far || (ctx.dist ?? 0) > 30; if (!this.mesh) return; this.t += dt;
    const R = this._rings(a), n = R.length - 1;
    // late: the hem lags behind the hips' own movement and swings back past them
    const g = m.group, w = g.parent ? g.parent.position : g.position, yaw = (Number.isFinite(s.yaw) ? s.yaw : 0) + (m.spinA || 0), S = m.s;
    if (this.last && dt > 1e-4 && !far) {
      const vx = (w.x - this.last[0]) / dt, vz = (w.z - this.last[1]) / dt, sp = Math.hypot(vx, vz), ok = sp < 9, cy = Math.cos(yaw), sy = Math.sin(yaw), f = ok ? -(vx * sy + vz * cy) : 0, r = ok ? vx * cy - vz * sy : 0;
      let dy = (yaw - this.last[2]) % TAU; if (dy > Math.PI) dy -= TAU; if (dy < -Math.PI) dy += TAU; const wv = clamp(dy / dt, -9, 9), h = Math.min(dt, 0.05), k = 62, c = 7.5;
      const hz = clamp(f * 0.42, -1.5, 1.7), hx = clamp(-r * 0.42, -1.4, 1.4);
      this.vx += ((hx - this.sx) * k - this.vx * c) * h; this.vz += ((hz - this.sz) * k - this.vz * c) * h; this.tv += ((clamp(-wv * 0.11, -0.8, 0.8) - this.tw) * k - this.tv * c * 0.8) * h; this.sx += this.vx * h; this.sz += this.vz * h; this.tw += this.tv * h; this.fl += (clamp(Math.abs(wv) * 0.13, 0, 1) - this.fl) * (1 - Math.exp(-h * 6));
    }
    this.last = [w.x, w.z, yaw];
    const still = clamp(a.lie || 0) > 0.4 ? 0 : 1, lap = smooth(((a.fwd || 0) - 0.7) / 0.45), free = still * (1 - lap * 0.7) * (p.tight ? 0.35 : 1), len = p.len, N = this.N, M = this.M, P = this.P, wob = Math.sin(this.t * 2.1) * 0.05 * free, [sd, sw] = p.strip, all = 2 * (sd + sw);
    for (let r = 0; r <= M; r++) {
      const t = r / M, q = t * n, i = Math.min(n - 1, Math.floor(q)), k = q - i, A = R[i], C = R[i + 1], yf = lerp(A.y[0], C.y[0], k), yb = lerp(A.y[1], C.y[1], k), zf = lerp(A.zf, C.zf, k), zb = lerp(A.zb, C.zb, k), wd = lerp(A.w, C.w, k), t2 = t * t, open = p.tight ? 0.2 : 1;
      const rnd = 0.18 + 0.6 * Math.min(1, t * 1.8) * (p.square ? 0.25 : 1), deep = (p.deep || 0) * (0.25 + 0.75 * t), tw = this.tw * t2 * free * open, ct = Math.cos(tw), st = Math.sin(tw), up = 1 + this.fl * t2 * 0.42 * free * open, lift = this.fl * t2 * len * 0.16 * free * open;
      for (let c = 0; c <= N; c++) {
        // round the body: along its four sides, and as an oval; how much of each
        let u = this.u[c] % 1; if (this.closed && c === N) u = 0; const e = u * all; let bx, bz;
        if (e < sd) { bx = 1; bz = 1 - 2 * (e / sd); } else if (e < sd + sw) { bx = 1 - 2 * ((e - sd) / sw); bz = -1; } else if (e < 2 * sd + sw) { bx = -1; bz = -1 + 2 * ((e - sd - sw) / sd); } else { bx = -1 + 2 * ((e - 2 * sd - sw) / sw); bz = 1; }
        const l = Math.hypot(bx, bz) || 1, ox = bx / l * 1.06, oz = bz / l * 1.06; bx = lerp(bx, ox, rnd); bz = lerp(bz, oz, rnd);
        const fd = 1 + this.f[c] * deep, fr = (1 - bz) / 2, z0 = (zf + zb) / 2, hz = (zb - zf) / 2;
        let x = bx * wd * fd * up, z = bz * hz * fd * up; const x1 = x * ct - z * st, z1 = x * st + z * ct; x = x1 + (this.sx * t2 + wob * t) * free; z = z1 + z0 + this.sz * t2 * free * (bz > 0 || this.sz < 0 ? 1 : 0.35);
        let y = lerp(yb, yf, clamp(fr)) + lift - (p.dip ? p.dip * t * (this.f[c] > 0 ? 1 : 0.4) : 0);
        if (Number.isFinite(a.floor)) { const fl = a.floor + 0.25; if (y < fl) { const ov = fl - y; z += (bz < 0 ? -1 : 1) * ov * Math.abs(bz); x += bx * ov * 0.6; y = fl + (c % 2) * 0.03; } }
        const o = (r * (N + 1) + c) * 3; P[o] = x; P[o + 1] = y; P[o + 2] = z;
      }
    }
    const V = this.pos, O = this.nor; let b = 0;
    for (let r = 0; r < M; r++) for (let c = 0; c < N; c++, b += 12) {
      const i = (r * (N + 1) + c) * 3, j = i + (N + 1) * 3, ax = P[j] - P[i], ay = P[j + 1] - P[i + 1], az = P[j + 2] - P[i + 2], bx = P[i + 3] - P[i], by = P[i + 4] - P[i + 1], bz = P[i + 5] - P[i + 2];
      let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      V[b] = P[i]; V[b + 1] = P[i + 1]; V[b + 2] = P[i + 2]; V[b + 3] = P[i + 3]; V[b + 4] = P[i + 4]; V[b + 5] = P[i + 5]; V[b + 6] = P[j + 3]; V[b + 7] = P[j + 4]; V[b + 8] = P[j + 5]; V[b + 9] = P[j]; V[b + 10] = P[j + 1]; V[b + 11] = P[j + 2];
      for (let q = 0; q < 12; q += 3) { O[b + q] = nx; O[b + q + 1] = ny; O[b + q + 2] = nz; }
    }
    this.geo.attributes.position.needsUpdate = true; this.geo.attributes.normal.needsUpdate = true;
  }
}
