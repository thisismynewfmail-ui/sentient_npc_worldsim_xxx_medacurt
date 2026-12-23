// Somebody on fire (the snapshot's fi: how much of them, 0..1 - sim/struck.py burning), and what comes of it.
//
//   flames        tongues of small cubes on whatever of them burns - yellow at the skin, orange, red at the tip - leaning
//                 back as they run, and sparks off them left behind; they start where it caught and climb with it, with a
//                 black smoke over them, the light of it on the body, and its crackle
//   put out       in water, a gout of steam and a hiss; rolled out on the ground, a last smoke
//
// All the fires there are share one instanced mesh. Nobody burning: nothing here runs.
import * as THREE from 'three';

const MAX = 1100;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const rnd = (a = 0, b = 1) => a + Math.random() * (b - a);
const RAMP = [[0, 0xfff2b0], [0.22, 0xffc040], [0.5, 0xff7a1c], [0.78, 0xc8340c], [1, 0x4a1408]].map(([t, c]) => [t, new THREE.Color(c)]);
const HOT = new THREE.Color(0xffe684), MID = new THREE.Color(0xff9622), TIP = new THREE.Color(0xd8400c);
const _p = new THREE.Vector3(), _n = new THREE.Vector3(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _c = new THREE.Color(), _e = new THREE.Euler(), _e2 = new THREE.Vector3();

// which way it climbs from where it caught: everything above it first
const ORDER = ['l_shin', 'r_shin', 'l_thigh', 'r_thigh', 'pelvis', 'abdomen', 'l_forearm', 'r_forearm', 'chest', 'back', 'l_upper_arm', 'r_upper_arm', 'head'];
function spread(from) {
  const i = Math.max(0, ORDER.indexOf(from)), side = from && from[1] === '_' ? from.slice(0, 2) : '';
  return ORDER.slice().sort((a, b) => cost(a) - cost(b));
  function cost(p) { const k = ORDER.indexOf(p); return (k >= i ? k - i : (i - k) * 1.6) + (side && p[1] === '_' && !p.startsWith(side) ? 3 : 0); }
}

export class Ablaze {
  constructor(ars) {
    this.ars = ars; this.on = new Map(); this.mesh = null; this.n = 0; this.t = 0;
    this.P = new Float32Array(MAX * 3); this.V = new Float32Array(MAX * 3); this.A = new Float32Array(MAX); this.D = new Float32Array(MAX); this.S = new Float32Array(MAX); this.F = new Float32Array(MAX);
  }

  // this frame they burn (entities.js): how much, how far away
  burn(id, M, k, d) {
    let b = this.on.get(id);
    if (!b) {
      const last = M.fall && M.fall.last;
      b = { M, k: 0, parts: spread(last ? last.part : 'l_thigh'), acc: 0, smoke: 0, snd: 0, seen: 0, tongues: [], at: null, vx: 0, vz: 0 };
      this.on.set(id, b);
      this.ars.sound('ignite', d);
    }
    b.M = M; b.k += (clamp(k) - b.k) * 0.15; b.d = d; b.seen = this.t;
  }

  // the light of it on them: a flutter between so much and so much
  glow(k, t = this.t) { return clamp(k) * (0.62 + 0.2 * Math.sin(t * 11) + 0.12 * Math.sin(t * 17.3 + 1)); }

  _mesh() {
    const g = new THREE.BoxGeometry(1, 1, 1);
    g.userData.shared = true;
    const m = this.mesh = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.92, depthWrite: false }), MAX);
    m.frustumCulled = false; m.count = 0; m.renderOrder = 4;
    for (let i = 0; i < MAX; i++) m.setColorAt(i, _c.set(0xffffff));
    this.ars.group.add(m);
  }

  _one(p, n, k) {
    const i = this.n < MAX ? this.n++ : Math.floor(Math.random() * MAX), a = i * 3;
    this.P[a] = p.x + n.x * 0.015; this.P[a + 1] = p.y + n.y * 0.015; this.P[a + 2] = p.z + n.z * 0.015;
    this.V[a] = n.x * 0.22 + rnd(-0.12, 0.12); this.V[a + 1] = rnd(0.35, 0.95) + Math.max(0, n.y) * 0.2; this.V[a + 2] = n.z * 0.22 + rnd(-0.12, 0.12);
    this.A[i] = 0; this.D[i] = rnd(0.28, 0.62) * (0.75 + k * 0.5); this.S[i] = rnd(0.045, 0.1) * (0.7 + k * 0.6); this.F[i] = Math.random() * 6.28;
  }

  // the tongues on them, three cubes each: at the skin, over it, the tip (i: where in the mesh to go on from)
  _tongues(b, dt, near, lit, i) {
    const G = b.M.group;
    if (!G) return i;
    // (which way they are being carried: the flames lean back from it)
    G.getWorldPosition(_p);
    if (b.at) { const q = 1 - Math.exp(-dt * 10); b.vx += ((_p.x - b.at.x) / dt - b.vx) * q; b.vz += ((_p.z - b.at.z) / dt - b.vz) * q; b.at.copy(_p); } else b.at = _p.clone();
    const v = Math.hypot(b.vx, b.vz), lx = v > 9 ? 0 : -b.vx * 0.026, lz = v > 9 ? 0 : -b.vz * 0.026;
    const want = Math.round((9 + 30 * b.k) * (near > 0.6 ? 1 : near));
    while (b.tongues.length < want) b.tongues.push({ t: 1, d: 0 });
    if (b.tongues.length > want) b.tongues.length = want;
    for (const g of b.tongues) {
      g.t += dt;
      if (g.t >= g.d) {
        const part = b.parts[Math.floor(Math.random() * lit)];
        g.t = 0; g.d = rnd(0.22, 0.5); g.s = rnd(0.055, 0.1) * (0.75 + 0.5 * b.k); g.ph = Math.random() * 6.28;
        g.q = { part, f: part === 'back' ? 1 : Math.floor(Math.random() * 4), u: rnd(0.05, 0.95), v: rnd(0, 0.85) };
      }
      if (!b.M.skinPoint(g.q, _p, _n) || i + 3 > MAX) continue;
      const f = g.t / g.d, h = Math.sin(Math.PI * Math.min(1, f * 1.15)), s = g.s * (0.45 + 0.75 * h);
      let x = _p.x + _n.x * 0.012, y = _p.y + _n.y * 0.012, z = _p.z + _n.z * 0.012;
      for (let c = 0; c < 3; c++) {
        const w = s * (1 - c * 0.27), sw = Math.sin(this.t * 13 + g.ph + c) * 0.014 * c;
        _m.compose(_e2.set(x + sw, y, z - sw), _q.setFromEuler(_e.set(0, g.ph + c * 0.6, 0)), _s.set(w, w * (1.2 + c * 0.15), w));
        this.mesh.setMatrixAt(i, _m);
        this.mesh.setColorAt(i++, _c.copy(c === 0 ? HOT : c === 1 ? MID : TIP).lerp(MID, c === 1 ? 0 : 0.25 * f));
        y += w * (0.75 + h * 0.5); x += lx * (c + 1) * 0.8 + _n.x * 0.01; z += lz * (c + 1) * 0.8 + _n.z * 0.01;
      }
    }
    return i;
  }

  step(dt) {
    this.t += dt;
    if (!this.on.size && !this.n) return;
    if (!this.mesh) this._mesh();
    dt = Math.min(Math.max(dt, 1e-3), 0.1);
    const ars = this.ars;
    let at = 0;
    for (const [id, b] of this.on) {
      if (this.t - b.seen > 0.4) {
        this.on.delete(id);
        for (let i = 0; i < 7; i++) if (b.M.skinPoint({ part: b.parts[i], f: i % 4, u: rnd(0.2, 0.8), v: rnd(0.2, 0.8) }, _p, _n)) ars.smoke(_p.toArray(), { n: 1, size: 0.12, life: 0.9, grow: 2, color: 0x4a4642 });
        continue;
      }
      // from the first place outward, as much of them as burns
      const lit = Math.max(1, Math.round(b.parts.length * Math.min(1, b.k * 1.25))), near = b.d < 18 ? 1 : b.d < 40 ? 0.5 : 0.2;
      at = this._tongues(b, dt, near, lit, at);
      b.acc += dt * (8 + 34 * b.k) * near;
      while (b.acc >= 1) {
        b.acc -= 1;
        const part = b.parts[Math.floor(Math.random() * lit)];
        if (b.M.skinPoint({ part, f: part === 'back' ? 1 : Math.floor(Math.random() * 4), u: rnd(0.05, 0.95), v: rnd(0, 0.9) }, _p, _n)) this._one(_p, _n, b.k);
      }
      b.smoke -= dt * near;
      if (b.smoke <= 0) { b.smoke = 0.24 - 0.12 * b.k; if (b.M.skinPoint({ part: lit > 8 ? 'head' : b.parts[lit - 1], f: Math.floor(Math.random() * 4), u: rnd(), v: 0 }, _p, _n)) ars.smoke([_p.x, _p.y + 0.18, _p.z], { n: 1, size: 0.09 + 0.12 * b.k, life: 0.8, grow: 2.2, color: 0x35302c, rise: 0.95 }); }
      b.snd -= dt;
      if (b.snd <= 0 && b.d < 26) { b.snd = 0.34; ars.sound('crackle', b.d, { k: b.k }); }
    }
    const M = this.mesh, P = this.P, V = this.V, A = this.A;
    for (let i = this.n - 1; i >= 0; i--) {
      A[i] += dt;
      if (A[i] >= this.D[i]) {                                     // (the last one takes its place)
        const l = --this.n;
        if (l !== i) { for (let c = 0; c < 3; c++) { P[i * 3 + c] = P[l * 3 + c]; V[i * 3 + c] = V[l * 3 + c]; } A[i] = A[l]; this.D[i] = this.D[l]; this.S[i] = this.S[l]; this.F[i] = this.F[l]; }
      }
    }
    if (this.n > MAX - at) this.n = MAX - at;
    for (let i = 0; i < this.n; i++) {
      const a = i * 3, f = A[i] / this.D[i], ph = this.F[i];
      V[a + 1] += 1.9 * dt; V[a] *= 1 - dt * 2.5; V[a + 2] *= 1 - dt * 2.5;
      P[a] += (V[a] + Math.sin(this.t * 9 + ph) * 0.16 * f) * dt; P[a + 1] += V[a + 1] * dt; P[a + 2] += (V[a + 2] + Math.cos(this.t * 8 + ph) * 0.16 * f) * dt;
      const s = this.S[i] * 0.55 * Math.min(1, f * 7 + 0.3) * Math.pow(1 - f, 0.65);
      _m.compose(_p.set(P[a], P[a + 1], P[a + 2]), _q.setFromEuler(_e.set(0, ph + f * 2, 0)), _s.set(s, s * (1.25 - f * 0.3), s));
      M.setMatrixAt(at + i, _m);
      let k = 0;
      while (k < RAMP.length - 2 && f > RAMP[k + 1][0]) k++;
      M.setColorAt(at + i, _c.copy(RAMP[k][1]).lerp(RAMP[k + 1][1], clamp((f - RAMP[k][0]) / (RAMP[k + 1][0] - RAMP[k][0]))));
    }
    M.count = at + this.n;
    M.instanceMatrix.needsUpdate = true; if (M.instanceColor) M.instanceColor.needsUpdate = true;
  }

  // into the water with them: steam off every bit of it
  douse(id, M, d) {
    this.on.delete(id);
    this.ars.sound('hiss', d);
    for (let i = 0; i < 16; i++) if (M.skinPoint({ part: ORDER[i % ORDER.length], f: Math.floor(Math.random() * 4), u: rnd(), v: rnd(0, 0.6) }, _p, _n)) this.ars.smoke(_p.toArray(), { n: 1, size: rnd(0.14, 0.26), life: rnd(0.5, 1), grow: 2.4, color: 0xe8eef0, rise: 1.1 });
  }

  dispose() { if (this.mesh) { if (this.mesh.parent) this.mesh.parent.remove(this.mesh); this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh = null; } this.on.clear(); this.n = 0; }
}
