// What hangs from a person: ponytails, braids, long hair, the ends of a sash, a cape. A chain is a few points in the world on
// a string, hung from a place on a joint: they have weight and are late, so hair lifts behind somebody who runs, swings round
// when they turn, falls past the face of whoever bends down, and settles. Each point is kept outside the head, the back and
// the legs of the one who wears it; the bones (ctx.js chain) are then turned to run from point to point.
//
// In world metres, so it answers to everything that moves the body - a step, a blow, a device, a fall - without being told.
// Substeps of a sixtieth of a second whatever the frame's own length; far away (o.far) nothing is reckoned at all.
import * as THREE from 'three';
import { clamp, lerp } from '../util.js';

const G = 9.81, _a = new THREE.Vector3(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _qi = new THREE.Quaternion(), _d = new THREE.Vector3(), _r = new THREE.Vector3(), _s = new THREE.Vector3(), _u = new THREE.Quaternion();

export class Chains {
  constructor(m, list) {
    this.m = m; this.list = list.map((c) => {
      const n = c.segs.length, dirs = c.segs.map((_, i) => new THREE.Vector3(...((c.o.dirs && c.o.dirs[i]) || c.o.dir || [0, -1, 0])).normalize());
      return { ...c, n, dirs, P: new Float64Array((n + 1) * 3), Q: new Float64Array((n + 1) * 3), on: false, keep: null, ax: 0, ay: 0, az: 0, still: 0, at3: new THREE.Vector3(...c.at) };
    });
    this.t = 0; this.wind = 0;
  }

  // the boxes a chain stays out of: [joint, centre, half size] (skin pixels), by the word it was made with
  _keep(c) {
    const B = this.m.B, out = [], K = c.o.keep || [];
    for (const k of K) {
      if (k === 'head') out.push(['head', [0, 4, 0], [4.25, 4.1, 4.25]]);
      if (k === 'back') { out.push(['chest', [0, B.chestH * 0.45, 0], [B.chestW / 2 + 0.2, B.chestH * 0.6, B.chestD / 2 + 0.2]]); out.push(['hips', [0, B.hipsH * 0.6, B.hipsZ], [B.hipsW / 2, B.hipsH * 0.9, B.hipsD / 2 + B.rear * 0.7 + 0.2]]); }
      if (k === 'arms') for (const s of ['L', 'R']) out.push(['shoulder' + s, [0, 1.2 - B.upperArm / 2, 0], [B.armW / 2 + 0.15, B.upperArm / 2, B.armD / 2 + 0.15]]);
      if (k === 'legs') { out.push(['hips', [0, B.hipsH * 0.4, B.hipsZ], [B.hipsW / 2 + 0.2, B.hipsH * 0.7, B.hipsD / 2 + 0.4 + B.rear * 0.4]]); for (const s of ['L', 'R']) { out.push(['hip' + s, [0, -B.thighLen / 2, 0], [B.legW / 2 + 0.25, B.thighLen / 2 + 0.6, B.legD / 2 + 0.35]]); out.push(['knee' + s, [0, -B.shinLen / 2, 0], [B.shinW / 2 + 0.25, B.shinLen / 2, B.shinD / 2 + 0.4]]); } }
    }
    return out.map(([j, a, h]) => ({ j: this.m.j[j], c: a, h, M: new THREE.Matrix4(), I: new THREE.Matrix4() }));
  }

  // (somebody set down somewhere else, or drawn again after a while: hung afresh)
  reset() { for (const c of this.list) c.on = false; }

  step(dt, s, ctx) {
    if (!this.list.length) return;
    const far = ctx.far || (ctx.dist ?? 0) > 22; this.t += dt;
    if (far) { for (const c of this.list) if (c.on) { c.on = false; for (const b of c.bones) b.quaternion.identity(); c.bones[0].updateWorldMatrix(false, true); } return; }
    const S = this.m.s, wind = ctx.wind || 0;
    for (const c of this.list) {
      const host = this.m.C.bones.get(c.parent).o; _a.copy(c.at3).applyMatrix4(host.matrixWorld); host.matrixWorld.decompose(_p, _q, _s);
      const { P, Q, n, segs, dirs, o } = c;
      const jump = !c.on || Math.hypot(_a.x - c.ax, _a.y - c.ay, _a.z - c.az) > 1.2;
      if (jump) {
        P[0] = Q[0] = _a.x; P[1] = Q[1] = _a.y; P[2] = Q[2] = _a.z;
        for (let i = 0; i < n; i++) { _d.copy(dirs[i]).applyQuaternion(_q); const L = segs[i] * S; for (let k = 0; k < 3; k++) P[i * 3 + 3 + k] = Q[i * 3 + 3 + k] = P[i * 3 + k] + _d.getComponent(k) * L; }
        c.on = true; c.ax = _a.x; c.ay = _a.y; c.az = _a.z;
      }
      if (!c.keep) c.keep = this._keep(c);
      for (const k of c.keep) { k.M.copy(k.j.matrixWorld); k.I.copy(k.M).invert(); }
      const T = Math.min(dt, 0.12), N = Math.max(1, Math.min(7, Math.ceil(T * 60 - 0.01))), h = T / N, dr = Math.pow(1 - clamp(o.drag, 0, 0.9), h * 60 * 0.5), st = 1 - Math.pow(1 - clamp(o.stiff, 0, 0.98), h * 60);
      const ox = c.ax, oy = c.ay, oz = c.az, r = (o.r ?? 0.35) * S;
      for (let k = 1; k <= N && T > 0; k++) {
        const f = k / N;
        P[0] = lerp(ox, _a.x, f); P[1] = lerp(oy, _a.y, f); P[2] = lerp(oz, _a.z, f);
        for (let i = 1; i <= n; i++) {
          const a = i * 3, x = P[a], y = P[a + 1], z = P[a + 2], L = segs[i - 1] * S;
          let nx = x + (x - Q[a]) * dr, ny = y + (y - Q[a + 1]) * dr - G * o.weight * h * h, nz = z + (z - Q[a + 2]) * dr;
          if (wind) { const w = wind * h * h * (2.4 + 1.6 * Math.sin(this.t * 2.1 + i + c.at[0])); nx += w * (ctx.wx ?? 0.7); nz += w * (ctx.wz ?? 0.7); }
          // towards the shape it is worn in, turned as its joint is
          if (st > 0) { _d.copy(dirs[i - 1]).applyQuaternion(_q); const g = i === 1 && o.root ? Math.max(st, 1 - Math.pow(1 - o.root, h * 60)) : st * (1 - (i - 1) / n * 0.55); nx += (P[a - 3] + _d.x * L - nx) * g; ny += (P[a - 2] + _d.y * L - ny) * g; nz += (P[a - 1] + _d.z * L - nz) * g; }
          Q[a] = x; Q[a + 1] = y; Q[a + 2] = z;
          for (let it = 0; it < 2; it++) {
            // out of the body, by the shortest way (skin pixels, in the box's own frame)
            for (const b of c.keep) {
              _r.set(nx, ny, nz).applyMatrix4(b.I); const dx = _r.x - b.c[0], dy = _r.y - b.c[1], dz = _r.z - b.c[2], e = (o.r ?? 0.35), hx = b.h[0] + e - Math.abs(dx), hy = b.h[1] + e - Math.abs(dy), hz = b.h[2] + e - Math.abs(dz);
              if (hx <= 0 || hy <= 0 || hz <= 0) continue;
              if (hz <= hx || o.side === 0) _r.z += hz * (o.back && dz > -b.h[2] ? 1 : Math.sign(dz) || 1); else _r.x += hx * (Math.sign(dx) || 1);
              _r.applyMatrix4(b.M); nx = _r.x; ny = _r.y; nz = _r.z;
            }
            const vx = nx - P[a - 3], vy = ny - P[a - 2], vz = nz - P[a - 1], l = Math.hypot(vx, vy, vz) || 1e-6; nx = P[a - 3] + vx / l * L; ny = P[a - 2] + vy / l * L; nz = P[a - 1] + vz / l * L;
          }
          // (nor through the floor they stand on)
          if (ctx.floorY !== undefined && ny < ctx.floorY + r * 0.6) ny = ctx.floorY + r * 0.6;
          P[a] = nx; P[a + 1] = ny; P[a + 2] = nz;
        }
      }
      c.ax = _a.x; c.ay = _a.y; c.az = _a.z;
      // the bones along it
      _u.copy(_q);
      for (let i = 0; i < n; i++) {
        _d.set(P[i * 3 + 3] - P[i * 3], P[i * 3 + 4] - P[i * 3 + 1], P[i * 3 + 5] - P[i * 3 + 2]).normalize(); _qi.copy(_u).invert(); _d.applyQuaternion(_qi);
        const b = c.bones[i]; b.quaternion.setFromUnitVectors(dirs[i], _d); _u.multiply(b.quaternion);
      }
      c.bones[0].updateWorldMatrix(false, true);
    }
  }
}
