// Somebody who is only being made: their own model - the frame, the body, the head they will go about with - in its pieces, each of which comes from
// where such things hang, waits a hand's breadth off, and is pushed home.  Nothing here is a stand-in: when the last of it is on and the light comes, it
// is the same figure that then steps off the plate (st2_room.js: the recruiting bench;  stations2.py Recruit).
//
//   Making(S, look, seed)   S: the station;  look: [head, body]  -  built a piece at a time, a few milliseconds of each frame
//      .plan(L)             when: [[from, till], ...] for what it stands on, what is up the middle, this side, that side, what it does it with, the head
//      .at(p, base)         where it stands (the station's own px), how high the plate is
//      .step(dt, t)         puts every piece where it is at t:  .now[batch] = the piece on its way there, as a place for a hand to be (px), or null
//      .live(dt, st)        its light is on: from here on it moves as they do
//      .free()
import * as THREE from 'three';
import { HumanModel } from '../../person.js';
import { U, clamp, smooth, seeded, lerp } from './rig.js';

const V = new THREE.Vector3(), W = new THREE.Vector3(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), S1 = new THREE.Vector3(), SPH = new THREE.Sphere(), E = new THREE.Euler();
export const FLY = 1.0;
export class Making {
  constructor(S, look, seed = 1) {
    this.S = S; this.seed = seed; this.r = seeded(seed * 13 + 5); this.now = [null, null, null, null, null, null]; this.hits = []; this.L = null; this.W = null; this.g = new THREE.Group(); this.g.rotation.y = S.yaw; S.group.add(this.g);
    this.app = { android: 1, head: look[0], body: look[1], outfit: {}, seed, dirt: 0.25, sex: 'f' }; this.b = HumanModel.begin(this.app); this.m = this.b && this.b.model; this.wp = new THREE.Vector3(); this.q = { ad: { f: 'whole', l: 'walk', c: 0, dk: 1 }, anim: 'idle', expr: ['neutral', 0] };
  }
  get ready() { return !!this.L; }
  // the rest of it, for as long as there is room in this frame
  build(ms = 7) {
    if (this.L || !this.b) return; const t0 = performance.now(); let q; do { try { q = this.b.gen.next(); } catch (e) { console.error('somebody on the bench:', e); this.b = null; return; } } while (!q.done && q.value !== 'long' && performance.now() - t0 < ms); if (q.done) { this.b = null; this._pieces(); }
  }
  _pieces() {
    const m = this.m, s = m.dims.H; this.g.add(m.group); m.power = 0; for (let i = 0; i < 8; i++) m.update(0.12, this.q, { worldPos: this.wp }); if (this.light) m.setLight(...this.light); this.g.updateMatrixWorld(true); const L = this.L = [], hd = m.j.head; let wide = 0.1;
    const of = (o, a) => { for (let q = o; q; q = q.parent) if (q === a) return true; return false; };
    m.group.traverse((o) => { if (!o.isMesh || !o.geometry || !o.geometry.attributes.position.count) return; if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); SPH.copy(o.geometry.boundingSphere).applyMatrix4(o.matrixWorld); this.g.worldToLocal(V.copy(SPH.center)); const e = { o, c: V.clone(), r: SPH.radius, k: -1, p0: o.position.clone(), q0: o.quaternion.clone(), on: 0, t0: 0, vis: o.visible }; if (of(o, hd)) e.k = 5; else wide = Math.max(wide, Math.abs(V.x)); L.push(e); });
    // what is under, what is up the middle, what is to either side of that
    const B = L.filter((e) => e.k < 0), low = s * 0.4; for (const e of B) e.k = e.c.y < low ? 0 : Math.abs(e.c.x) < Math.max(0.07, wide * 0.22) ? 1 : e.c.x < 0 ? 2 : 3;
    // the tools of its trade: what is furthest out of all, and comes last
    const out = B.filter((e) => e.k > 0).sort((a, b) => (Math.hypot(b.c.x, b.c.z) - b.r * 0.3) - (Math.hypot(a.c.x, a.c.z) - a.r * 0.3)); for (const e of out.slice(0, Math.min(6, Math.floor(out.length * 0.22)))) e.k = 4;
    // (from the ground up; and never a batch with nothing in it, as long as there is something to take from the one before)
    for (let k = 0; k < 5; k++) if (!L.some((e) => e.k === k)) { const from = L.filter((e) => e.k < 5 && L.filter((q) => q.k === e.k).length > 1); if (from.length) from[Math.floor(this.r() * from.length)].k = k; }
    this.n = [0, 1, 2, 3, 4, 5].map((k) => L.filter((e) => e.k === k).sort((a, b) => a.c.y - b.c.y || a.r - b.r)); this.H = s; for (const e of L) e.o.visible = false; if (this.W) this.plan(this.W);
  }
  // k: a batch;  its pieces one after another over the time there is for it, the last of them home before the next batch
  plan(W_) {
    this.W = W_; if (!this.L) return; this.n.forEach((B, k) => { const [a, b] = W_[k], T = Math.min(FLY, (b - a) * 0.8), gap = B.length > 1 ? (b - a - T) / (B.length - 1) : 0; B.forEach((e, i) => {
      const sd = k === 2 ? -1 : k === 3 || k === 4 ? 1 : i % 2 ? 1 : -1; e.t0 = a + gap * i; e.T = T; e.i = i;
      // (from the board on the wall, on its own side; what goes up the middle, and the head, from the chain over it)
      e.from = k === 1 || k === 5 ? new THREE.Vector3((this.r() - 0.5) * 0.5, Math.max(3.6, this.H + 1.6), 0.9) : new THREE.Vector3(sd * (1.5 + this.r() * 0.8), 3.4 + this.r() * 0.8, 2.3);
      const d = V.set(e.c.x, k === 0 ? 0.1 : e.c.y - this.H * 0.45, e.c.z * 0.6 - 0.12); if (k === 1 || k === 5) d.set(0, 1, 0.1); if (k === 4) d.set(e.c.x, 0.2, -0.6); d.normalize(); e.off = d.clone().multiplyScalar(0.3 + e.r * 0.5); e.spin = [(this.r() - 0.5) * 1.6, (this.r() - 0.5) * 2.4, (this.r() - 0.5) * 1.6];
    }); });
  }
  at(p, y) { this.base = [p[0], y, p[2]]; this.g.position.copy(this.S.world([p[0], y, p[2]])); this.g.visible = true; }
  setLight(a, b) { this.light = [a, b]; if (this.L) this.m.setLight(a, b); }
  step(dt, t) {
    this.hits.length = 0; for (let k = 0; k < 6; k++) this.now[k] = null; if (!this.L || !this.W || !this.base) return; if (this.lit) this._home();
    this.g.updateMatrixWorld(true); this.g.getWorldQuaternion(Q2); let dirty = false;
    for (const e of this.L) {
      const u = (t - e.t0) / e.T; if (u <= 0) { if (e.o.visible) e.o.visible = false; e.on = 0; continue; } e.o.visible = e.vis; if (u >= 1.001 && e.on) continue;
      // there in two thirds of it, a breath, and in
      const a = smooth(clamp(u / 0.66)), b = u < 0.78 ? 0 : clamp((u - 0.78) / 0.16), P = V.copy(e.from).sub(e.c).lerp(e.off, a).multiplyScalar(1); if (b > 0) P.copy(e.off).multiplyScalar(1 - b * b); const w = (1 - a) * (1 - a);
      const J = e.o.parent; J.getWorldQuaternion(Q); J.getWorldScale(S1); W.copy(P).applyQuaternion(Q2).applyQuaternion(Q.invert()); e.o.position.copy(e.p0).add(W.set(W.x / S1.x, W.y / S1.y, W.z / S1.z)); e.o.quaternion.copy(e.q0).multiply(Q.setFromEuler(E.set(e.spin[0] * w, e.spin[1] * w, e.spin[2] * w))); dirty = true;
      const c = V.copy(P).add(e.c); if (u < 1) this.now[e.k] = [c.x / U + this.base[0], c.y / U + this.base[1], c.z / U + this.base[2], e.r / U, u]; else { e.o.position.copy(e.p0); e.o.quaternion.copy(e.q0); }
      if (b >= 1 && !e.on) { e.on = 1; this.hits.push([e.k, [e.c.x / U + this.base[0], e.c.y / U + this.base[1], e.c.z / U + this.base[2]], e.r, e.i]); }
    }
    if (dirty) this.g.updateMatrixWorld(true);
  }
  _home() { for (const e of this.L) { e.o.position.copy(e.p0); e.o.quaternion.copy(e.q0); e.o.visible = e.vis; } }
  // st: {c 0..1 how much light, anim, expr, look, glitch, talk}
  live(dt, st) {
    if (!this.L) return; if (!this.lit) { this.lit = 1; this._home(); } const m = this.m, q = this.q; q.ad.c = st.c > 0.5 ? 1 : 0; q.ad.dk = 1 - st.c; q.ad.g = st.glitch || 0; q.anim = st.anim || 'idle'; q.expr = st.expr || ['neutral', 0]; q.look = st.look || null; q.speech = st.talk || 0; q.yaw = this.S.yaw; m.power = st.c; m.group.getWorldPosition(this.wp); m.update(dt, q, { worldPos: this.wp });
  }
  hide(v) { this.g.visible = !v; }
  free() { if (this.g.parent) this.g.parent.remove(this.g); try { if (this.m) this.m.dispose(); } catch (e) { /* half made */ } this.m = this.L = this.b = null; }
}
export const span = (a, b, t) => lerp(0, 1, clamp((t - a) / Math.max(1e-6, b - a)));
