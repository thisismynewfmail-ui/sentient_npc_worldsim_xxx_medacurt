// A reclamation plant as one sees it (the server's side: sentient/androids/plant/manager.py, flow.py).  The plant itself is the server's: what is where, what
// each machine is in the middle of.  Here all of it is put before the eye - and nothing that is seen moves for show: an arm comes down because the
// run it is in says so, at that moment, on that person.
//
//   {"t": "plant", "a": "full", lay, toks: [[show, at], ...], st, runs, cut, run}      all of it, on coming near
//   {"t": "plant", "a": "ev", ev: [[what, ...], ...]}      add show at | del id how | at id at | ch show | run station run | end station id | st station state | pw on | cut {} | jolt id k
//   {"t": "plant", "a": "mv", l: [[id, metres along], ...]}      five times a second; in between everything goes on at its belt's own speed
//
//   PlantView    .update(dt)  .where(aid)  .label(x, y, z)  .carry(pos)  .air  .dispose()
//   Station      one machine: its frame (rig.js), its choreography (st_*.js), and what those ask for (put, hang, fire, puff, sound, hot, ...)
import * as THREE from 'three';
import { Rig, Baked, Cue, G, M, Kit, KIND, PAT, fin, withPat, clamp, lerp, smooth, seeded, TAU, U, hash1 } from './rig.js';
import { Cargo } from './cargo.js';
import { HOT } from '../mat.js';
import * as FX from './fx.js';
import { play, Hum } from './sound.js';
import line from './st_line.js';
import sort from './st_sort.js';
import small from './st_small.js';
import fire from './st_fire.js';

export const KINDS = { ...line, ...sort, ...small, ...fire };
const SEE = 74, NEAR = 30, NECK = 0.78, DOWN = new THREE.Vector3(0, -1, 0), FWD = new THREE.Vector3(0, 0, -1), UP = new THREE.Vector3(0, 1, 0);
const yawOf = (dx, dz) => Math.atan2(-dx, -dz), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), V1 = new THREE.Vector3(), E1 = new THREE.Euler(0, 0, 0, 'YXZ'), SPH = new THREE.Sphere(), FR = new THREE.Frustum(), PM = new THREE.Matrix4();

// ================================================================================================ one machine
export class Station {
  constructor(view, d) {
    this.view = view; this.id = d.id; this.k = d.k; this.p = d.p; this.f = d.f; this.def = KINDS[d.k]; this.data = {}; this.runs = []; this.t = (hash1(d.id) % 90) / 7; this.on = 1; this.ready = false; this.fxs = []; this.d = 99; this.near_ = false; this.lt = Math.random(); this.signs = [];
    this.yaw = -d.f * Math.PI / 2; this.bays = d.bays || null; this.v1 = new THREE.Vector3(); this.v2 = new THREE.Vector3(); this.v3 = new THREE.Vector3(); this.pool = Array.from({ length: 12 }, () => new THREE.Vector3()); this.pi = 0; this.sx = new THREE.Vector3(1, 0, 0).applyAxisAngle(UP, this.yaw); this.ports = {}; this.skip = 0;
    this.R = new Rig({ wear: 0.52, seed: 3 + hash1(d.id) % 80 }); this.n = this.R.n; this.R.place(...d.p, this.yaw);
  }
  build() { if (this.ready) return; this.ready = true; this.group = new THREE.Group(); this.view.group.add(this.group); try { this.def.make(this); } catch (e) { console.error('plant: making the ' + this.k, e); this.def = NOTHING; } this.group.add(this.R.root); const b = new THREE.Box3().setFromObject(this.R.root); if (b.isEmpty()) b.setFromCenterAndSize(new THREE.Vector3(...this.p), new THREE.Vector3(2, 2, 2)); b.expandByScalar(1.5); this.sph = b.getBoundingSphere(new THREE.Sphere()); this.R.root.traverse((o) => { if (o.isMesh) o.frustumCulled = false; }); for (const A of this.R.arms) A.now(); this.R.bake(this.group); this.light(true); }

  // ---- its frame
  _v() { this.pi = (this.pi + 1) % this.pool.length; return this.pool[this.pi]; }
  world(p) { return this._v().set(p[0], p[1], p[2]).applyMatrix4(this.R.in.matrixWorld); }
  dir(p) { return this._v().set(p[0], p[1], p[2]).applyAxisAngle(UP, this.yaw).normalize(); }
  local(q) { const v = Array.isArray(q) ? V1.set(q[0], q[1], q[2]) : V1.set(q.x, q.y, q.z); this.R.in.worldToLocal(v); return [v.x, v.y, v.z]; }
  E(id) { let e = this.ports['e' + id]; if (!e) { const x = this.view.ed.get(id); e = this.ports['e' + id] = x ? { p: this.local(x.pts[0]), q: this.local(x.pts[x.pts.length - 1]) } : { p: [0, 20, 0], q: [0, 20, 0] }; } return e; }
  // where what comes in by a port is let go of.  (Two belts may come to one mouth: it is the one this came by)
  port(name, alt) { const by = this._cur && this._cur.by, c = by && this.view.ed.get(by); if (c && c.b === this.id && c.port === name) return this.E(by).q; for (const e of this.view.ed.values()) if (e.b === this.id && (e.port === name || e.id === name)) return this.E(e.id).q; return alt === undefined ? null : [0, 40, 0]; }
  railYaw(id, end = 1) { let e = this.view.ed.get(id); if (!e) for (const x of this.view.ed.values()) if (x.b === this.id && x.port === id) { e = x; break; } if (!e) return 0; const P = e.pts, a = end ? P[P.length - 2] : P[0], b = end ? P[P.length - 1] : P[1]; return yawOf(b[0] - a[0], b[2] - a[2]) - this.yaw; }
  bay(i) { return this.bays && this.bays[i] ? this.local(this.bays[i]) : [0, 0, 0]; }
  other(k, state) { let best = null, bd = 1e9; for (const s of this.view.sta.values()) if (s.k === k) { const d = Math.hypot(s.p[0] - this.p[0], s.p[2] - this.p[2]); if (d < bd) { bd = d; best = s; } } return !best ? null : state ? best : { x: best.p[0], y: best.p[1], z: best.p[2] }; }

  // ---- who is in it
  // (whoever has only just come into sight has no shape yet: a frame or two later)
  tok(run) { const T = run && run.c ? this.view.tok.get(run.c) : null; this._cur = T || null; return T && T.obj ? T : null; }
  toks(f) { const out = []; for (const T of this.view.tok.values()) if (T.obj && f(T)) out.push(T); return out; }
  near(ids, r) { for (const id of ids) { const e = this.view.ed.get(id); if (!e || !e.on.length) continue; for (const T of e.on) { const g = T.obj && T.obj.g.position; if (g && Math.hypot(g.x - this.p[0], g.z - this.p[2]) < r) return true; } } return false; }
  twin(T) { const c = new Cargo(T.d); c.setLight(...T.obj.light); c.pose('sit', 0.05, { on: false }); this.group.add(c.g); if (c.cr) c.cr.visible = false; if (c.st) c.st.visible = false; return c; }
  put(T, p, o = {}) {
    const C = T.obj, g = C.g, v = this.view; T.held = v.frame; g.visible = !o.hide; if (o.hide) return; g.position.copy(this.world(p)); E1.set(o.rx || 0, this.yaw + (o.ry || 0), o.rz || 0); g.quaternion.setFromEuler(E1); if (o.k) g.scale.setScalar(o.k); else if (T.d.k !== 'ingot' && T.d.k !== 'metal') g.scale.setScalar(1);
    const st = v.state(T, o); st.arms = o.arms; st.legs = o.legs; st.head = o.head; st.yaw = this.yaw + (o.ry || 0); C.pose(o.mode === 'raw' ? 'raw' : o.mode || 'box', v.dt, st); if (o.body && C.m && C.m.j) C.m.j.hips.rotation.y = -o.body;
  }
  // by the ring in its neck, p: where that is
  hang(T, p, o = {}) {
    const C = T.obj, g = C.g, v = this.view, w = this.world(p); T.held = v.frame; g.visible = true; const S = C.swing(v.dt, 0, 0), k = o.swing ?? 1; E1.set((o.rx || 0) + S[0] * k, this.yaw + (o.ry || 0), S[1] * k); g.quaternion.setFromEuler(E1); V1.set(0, -C.neck, 0).applyQuaternion(g.quaternion); if (T.d.k === 'part') V1.set(0, 0, 0); g.position.copy(w).add(V1); g.scale.setScalar(1); const st = v.state(T, o); st.arms = o.arms; st.legs = o.legs; st.head = o.head; st.yaw = this.yaw + (o.ry || 0); C.pose(o.mode || 'hang', v.dt, st);
  }

  // ---- what flies, smokes, glows and is heard
  add(o) { this.group.add(o); this.fxs.push(o); return o; }
  addAt(o, p) { o.position.copy(this.world(p)); return this.add(o); }
  fire(p, n = 10, k = 1) { const a = this.view.game.arsenal; if (!a || this.d > NEAR) return; const w = this.world(p); a.sparks([w.x, w.y, w.z], [(Math.random() - 0.5) * k, 0.5 * k, (Math.random() - 0.5) * k], 0xffc070, Math.min(16, n)); }
  puff(p, n = 5) { const a = this.view.game.arsenal; if (!a || this.d > NEAR) return; const w = this.world(p); a.smoke([w.x, w.y, w.z], { n: Math.min(5, n), size: 0.7, color: 0x6a5a4a, rise: 0.9, life: 1.2 }); }
  sound(name, v = 1, dur) { if (this.quiet) return; const k = v / (1 + this.d * 0.12); if (this.d < 46) play(this.view.game.audio, name, k * 0.9, dur); }
  hot(p, k) { if (k > 0.03) this.view.hot(this.world(p), k * this.on); }
  hotW(v, k) { if (k > 0.03) this.view.hot(v, k * this.on); }
  shakeCam(k) { this.view.shake = Math.max(this.view.shake, k * clamp(1.15 - this.d / 16)); }
  face(node, d) { let q = node.parent; Q1.identity(); const L = []; while (q && q !== this.R.in) { L.unshift(q); q = q.parent; } for (const o of L) Q1.multiply(o.quaternion); Q1.invert(); Q2.setFromUnitVectors(FWD, d); node.quaternion.copy(Q1).multiply(Q2); }
  point(o, d) { V1.copy(d).applyAxisAngle(UP, this.yaw).normalize(); o.quaternion.setFromUnitVectors(DOWN, V1); }
  // a strip of paper (or glass) with words on it: .set(text, how far it has run)
  sign(w, h, p, ry) { const c = document.createElement('canvas'); c.width = 512; c.height = 84; const x = c.getContext('2d'), t = new THREE.CanvasTexture(c), m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide })); m.position.copy(this.world([p[0] / U, p[1] / U, p[2] / U])); m.rotation.y = this.yaw + Math.PI + (ry || 0); this.group.add(m); let was = null; const s = { m, set: (text, run = 0) => { const k = text + '|' + Math.floor(run * 14); if (k === was) return; was = k; x.fillStyle = '#d8cfb0'; x.fillRect(0, 0, 512, 84); x.fillStyle = '#3a342a'; x.font = '26px monospace'; const L = text.length * 15.7, o = 512 - ((run * 150) % (L + 620)); x.fillText(text, o, 38); x.strokeStyle = '#8a2a1e'; x.beginPath(); for (let i = 0; i < 512; i += 4) x.lineTo(i, 64 + Math.sin((i + run * 150) * 0.11) * 8 * Math.sin((i + run * 150) * 0.013)); x.stroke(); t.needsUpdate = true; }, free: () => { t.dispose(); m.geometry.dispose(); m.material.dispose(); } }; this.signs.push(s); return s; }

  light(now) { const g = this.view.game, w = g.world; if (!w) return; const P = this.p, top = this.sph ? Math.min(14, this.sph.radius) : 3; let s = 0, b = 0, n = 0; for (const [i, j, k] of [[0, 1, 0], [2.6, 1.5, 0], [-2.6, 1.5, 0], [0, 1.5, 2.6], [0, 1.5, -2.6], [0, top * 0.7, 3.8], [0, top * 0.7, -3.8]]) { const L = w.lightAt(P[0] + i, P[1] + j, P[2] + k); if (L[0] + L[1] === 0) continue; s += L[0]; b += L[1]; n++; } n = Math.max(1, n); this.L = this.view.lit(s / n, b / n); if (now) this.Lc = [...this.L]; }
  state(d) { Object.assign(this.data, d); for (const k of ['broken', 'shows', 'full', 'with', 'off_by']) if (d && !(k in d)) delete this.data[k]; }
  begin(r) { const old = this.runs.findIndex((x) => x.c === r.c && x.port === r.port); if (old >= 0) this.runs.splice(old, 1); r.i = 0; r.cue = new Cue(r); while (r.i < r.b.length && r.b[r.i][0] <= r.t - 0.4) r.i++; this.runs.push(r); }
  end(c) { const i = this.runs.findIndex((x) => x.c === c || !c && !x.c); if (i >= 0) this.runs.splice(i, 1); else if (c === null) this.runs = []; if (this.def.over) this.def.over(this); }

  // every frame.  seen: is any of it before the camera?
  step(dt, seen) {
    const go = this.view.run && this.data.on !== 0 && !this.data.broken ? 1 : 0; this.on += (go - this.on) * (1 - Math.exp(-dt * (go ? 1.6 : 2.6))); if (this.on < 0.002) this.on = 0; this.t += dt * this.on;
    for (const r of this.runs) { r.t = Math.min(r.dur + 0.3, r.t + dt * go); while (r.i < r.b.length && r.b[r.i][0] <= r.t) { const [, w, a] = r.b[r.i++]; if (seen || this.d < NEAR) { this.tok(r); try { this.def.beat(this, r, w, a); } catch (e) { this.view.fail(this.k + ' ' + w, e); } } } }
    if (!this.ready) return; this.group.visible = seen; if (!seen) return;
    const L = this.Lc, k = 1 - Math.exp(-dt * 3); L[0] += (this.L[0] - L[0]) * k; L[1] += (this.L[1] - L[1]) * k; this.R.setLight(L[0], L[1]); try { this.def.step(this, dt, this.runs[0] || null); } catch (e) { this.view.fail(this.k, e); } if (this.on > 0.02 || this.d < 14) for (const A of this.R.arms) A.step(dt * Math.max(0.02, this.on)); this.R.step(dt); this.R.sync();
  }
  dispose() { for (const f of this.fxs) if (f.free) f.free(); for (const s of this.signs) s.free(); this.R.dispose(); if (this.group && this.group.parent) this.group.parent.remove(this.group); if (this.two) { this.two.free(); this.two = null; } }
}
const NOTHING = { make() {}, step() {}, beat() {} }, DIM = [0.5, 0.6];

// ================================================================================================ what they are carried by
class Edge {
  constructor(view, d) {
    this.view = view; Object.assign(this, d); this.on = []; this.cum = [0]; for (let i = 1; i < d.pts.length; i++) this.cum.push(this.cum[i - 1] + Math.hypot(d.pts[i][0] - d.pts[i - 1][0], d.pts[i][1] - d.pts[i - 1][1], d.pts[i][2] - d.pts[i - 1][2])); this.len = this.cum[this.cum.length - 1]; this.ready = false; this.tread = 0; const b = new THREE.Box3(); for (const p of d.pts) b.expandByPoint(V1.set(...p)); b.expandByScalar(1.6); this.sph = b.getBoundingSphere(new THREE.Sphere()); this.stopAt = null; this.hooks = [];
  }
  // where, and which way, s metres along: {p, d}
  at(s, out = {}) { const C = this.cum, P = this.pts; let i = 1; while (i < C.length - 1 && s > C[i]) i++; const L = C[i] - C[i - 1] || 1e-6, t = clamp((s - C[i - 1]) / L), a = P[i - 1], b = P[i]; out.p = out.p || new THREE.Vector3(); out.d = out.d || new THREE.Vector3(); out.p.set(lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)); out.d.set((b[0] - a[0]) / L, (b[1] - a[1]) / L, (b[2] - a[2]) / L); return out; }
  floor(x, y, z, up) { const w = this.view.game.world; if (!w) return null; for (let i = 1; i < 26; i++) { const q = up ? y + i : y - i, id = w.get(Math.floor(x), Math.floor(q), Math.floor(z)); if (id > 0 && this.view.solid(id)) return up ? Math.floor(q) : Math.floor(q) + 1; } return null; }
  build() {
    if (this.ready) return; this.ready = true; const o = this.pts[0], K = new Kit({ wear: 0.56, seed: hash1(this.id) % 90 }), B = new Kit({ wear: 0.4, seed: 7 }), X = 1 / U, loc = (p) => [(p[0] - o[0]) * X, (p[1] - o[1]) * X, (p[2] - o[2]) * X]; this.mx = new THREE.Matrix4().makeScale(U, U, U).setPosition(...o); this.parts = [];
    const P = this.pts.map(loc), W = 13.4, up = this.k === 'rail';
    if ((this.k === 'belt' || this.k === 'chute') && !this.hide) {
      let run = 0; for (let i = 0; i < P.length - 1; i++) {
        const a = P[i], b = P[i + 1], d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(...d), hl = Math.hypot(d[0], d[2]), ry = Math.atan2(d[0], d[2]), rx = -Math.atan2(d[1], hl), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]; K.push(...m, 0, 0, 0); K.pop(); const e = new THREE.Euler(rx, ry, 0, 'YXZ'), q = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromEuler(e)); K.push(...m, q.x, q.y, q.z); B.push(...m, q.x, q.y, q.z);
        if (this.k === 'belt') { for (const s of [-1, 1]) { K.box(s * (W / 2 + 0.9), -1.2, 0, 1.6, 4, L + 1.2, M.rust, { ch: 0.24 }); K.box(s * (W / 2 + 0.9), 1.0, 0, 1.2, 0.6, L, M.yellow, { ch: 0.1 }); } K.box(0, -2.6, 0, W, 0.8, L, M.iron2, { ch: 0 }); const n = Math.max(1, Math.round(L / 13)); for (let j = 0; j <= n; j++) { const z = (j / n - 0.5) * L; K.push(0, -1.3, z, 0, 0, Math.PI / 2); K.lathe([[W / 2, 1.1], [-W / 2, 1.1]], M.dull, { cap: true }); K.pop(); }
          B.quad([W / 2, 0, L / 2], [-W / 2, 0, L / 2], [-W / 2, 0, -L / 2], [W / 2, 0, -L / 2], M.belt, [-W / 2, -run - L, W / 2, -run - L, W / 2, -run, -W / 2, -run], [W, Math.round(L)]); }
        else { K.hexa([[-W / 2, -1, -L / 2], [W / 2, -1, -L / 2], [-W / 2, 0, -L / 2], [W / 2, 0, -L / 2], [-W / 2, -1, L / 2], [W / 2, -1, L / 2], [-W / 2, 0, L / 2], [W / 2, 0, L / 2]], M.dull, {}); for (const s of [-1, 1]) K.box(s * (W / 2 + 0.6), 2, 0, 1.2, 6, L + 1, M.rust, { ch: 0.2, r: [0, 0, s * -0.2] }); }
        K.pop(); B.pop(); run += L;
      }
      if (this.k === 'belt') { // what it stands on
        const n = Math.max(1, Math.round(this.len / 2.6)); for (let j = 0; j <= n; j++) { const q = this.at(this.len * (j + 0.02) / (n + 0.04)); const f = this.floor(q.p.x, q.p.y - 0.3, q.p.z); if (f === null) continue; const h = q.p.y - f; if (h < 0.35 || h > 9) continue; const p = loc([q.p.x, q.p.y, q.p.z]), rx = q.d.z, rz = -q.d.x; for (const s of [-1, 1]) { const x = p[0] + rx * s * (W / 2 - 0.4), z = p[2] + rz * s * (W / 2 - 0.4); K.box(x, p[1] - 3 - (h * X - 3) / 2, z, 1.8, h * X - 3, 1.8, M.rust2, { ch: 0.2 }); K.box(x, p[1] - h * X + 0.6, z, 4, 1.2, 4, M.iron, { ch: 0.2 }); if (h > 1.6) K.rod([x, p[1] - 4, z], [p[0] - rx * s * (W / 2 - 0.4), p[1] - Math.min(h * X, 26), p[2] - rz * s * (W / 2 - 0.4)], 0.5, M.rust2); } }
        for (const [i, s] of [[0, 1], [P.length - 1, -1]]) { const a = P[i], b = P[i + s], ry = Math.atan2(b[0] - a[0], b[2] - a[2]); K.push(...a, 0, ry, 0); K.push(0, -1.6, 0, 0, 0, Math.PI / 2); K.lathe([[W / 2 + 1.6, 1.9], [-W / 2 - 1.6, 1.9]], M.steel, { cap: true }); K.pop(); K.pop(); } }
    } else if (up) {
      for (let i = 0; i < P.length - 1; i++) { G.beam(K, P[i], P[i + 1], 4.4, i % 2 ? M.rust2 : M.rust); const d = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1], P[i + 1][2] - P[i][2]); if (i) K.box(...P[i], 5.4, 5.4, 5.4, M.iron, { ch: 0.8 }); void d; }
      const n = Math.max(1, Math.round(this.len / 3.4)); for (let j = 0; j <= n; j++) { const q = this.at(this.len * j / n), c = this.floor(q.p.x, q.p.y + 0.4, q.p.z, true), p = loc([q.p.x, q.p.y, q.p.z]), h = c === null ? 0 : c - q.p.y; if (h > 0.3 && h < 16) { K.rod([p[0], p[1] + 2, p[2]], [p[0], p[1] + h * X, p[2]], 0.7, M.rust2); K.box(p[0], p[1] + 3, p[2], 6.4, 2, 6.4, M.iron, { ch: 0.4 }); } }
    } else if (this.k === 'tube') {
      for (let i = 0; i < P.length - 1; i++) { const L = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1], P[i + 1][2] - P[i][2]), n = Math.max(1, Math.round(L / 22)); for (let j = 0; j <= n; j++) { const t = j / n, a = P[i].map((v, k) => lerp(v, P[i + 1][k], clamp(t - 0.6 / L))), b = P[i].map((v, k) => lerp(v, P[i + 1][k], clamp(t + 0.6 / L))); K.push(...a, ...turnTo(P[i], P[i + 1])); G.hoop(K, 0, Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), 6.2, 5.3, M.brass, 8); K.pop(); } B.rod(P[i], P[i + 1], 5.4, M.glass, { cap: false }); }
      const n = Math.max(1, Math.round(this.len / 5)); for (let j = 0; j <= n; j++) { const q = this.at(this.len * j / n), c = this.floor(q.p.x, q.p.y + 0.5, q.p.z, true), p = loc([q.p.x, q.p.y, q.p.z]); if (c !== null && c - q.p.y < 12) K.rod([p[0], p[1] + 5, p[2]], [p[0], p[1] + (c - q.p.y) * X, p[2]], 0.5, M.rust2); }
    }
    const kg = K.build(), bg = B.build(); if (kg) this.parts.push({ geo: kg, e: this }); if (bg && this.k === 'tube') { this.gm = new THREE.MeshBasicMaterial({ color: 0x8fb0a8, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide }); this.gl = new THREE.Mesh(bg, this.gm); this.gl.renderOrder = 3; this.gl.applyMatrix4(this.mx); this.view.group.add(this.gl); } else if (bg) this.parts.push({ geo: bg, e: this, run: 1 }); this.light();
  }
  light() { const w = this.view.game.world; if (!w) return; let s = 0, b = 0; const n = 5; for (let i = 0; i < n; i++) { const q = this.at(this.len * (i + 0.5) / n); const L = w.lightAt(q.p.x, q.p.y + (this.k === 'rail' ? -0.8 : 0.6), q.p.z); s += L[0]; b += L[1]; } this.L = this.view.lit(s / n, b / n); this.fresh = true; }
  step(dt, seen) { if (this.k !== 'belt') return; const go = this.view.cutAt[this.id] === undefined ? this.view.speed : 0; if (go) this.tread = (this.tread + this.v * dt * go / U) % 3200; if (seen) this.fresh = true; }
  dispose() { for (const p of this.parts || []) if (p.geo) p.geo.dispose(); if (this.gl) { this.gl.geometry.dispose(); this.gm.dispose(); if (this.gl.parent) this.gl.parent.remove(this.gl); } }
}
const turnTo = (a, b) => { const e = new THREE.Euler().setFromQuaternion(Q1.setFromUnitVectors(UP, V1.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize())); return [e.x, e.y, e.z]; };
// all of what carries, and what runs on it, in one draw: every belt and rail, forty trolleys, a dozen capsules
const TROL = 40, CAPS = 12;
class Lines {
  constructor(view) {
    this.view = view; const K = new Kit({ wear: 0.5, seed: 11 }), C = new Kit({ wear: 0.3, seed: 12 }); K.box(0, 2.2, 0, 5.6, 3.4, 9, M.iron, { ch: 0.5 }); for (const s of [-1, 1]) for (const z of [-3, 3]) { K.push(s * 2.9, 1.4, z, 0, 0, Math.PI / 2); K.lathe([[0.6, 1.6], [-0.6, 1.6]], M.steel, { cap: true }); K.pop(); } K.rod([0, 1, 0], [0, -4, 0], 1, M.dull); for (let i = 0; i < 2; i++) K.ring(0, -5 - i * 2.2, 0, 0.9, 0.36, M.steel, { r: [Math.PI / 2, i * 1.57, 0], seg: 4 }); K.tube([[0, -8.4, 0], [0, -9.8, 1.4], [0, -11.8, 1.8], [0, -13.2, 0.6], [0, -13, -1.2]], 0.62, M.steel, { seg: 5 });
    for (const y of [-6.2, 6.2]) C.lathe([[y + 1, 4.7], [y - 1, 4.7]], M.brass, { cap: true }); for (const s of [-1, 1]) { C.rod([s * 4.2, -6, 0], [s * 4.2, 6, 0], 0.4, M.dull); C.rod([0, -6, s * 4.2], [0, 6, s * 4.2], 0.4, M.dull); }
    const kg = K.build(), cg = C.build(), P = this.P = []; for (const e of view.ed.values()) P.push(...(e.parts || [])); this.t0 = P.length; for (let i = 0; i < TROL; i++) P.push({ geo: kg }); this.c0 = P.length; for (let i = 0; i < CAPS; i++) P.push({ geo: cg }); this.B = new Baked(P, { lit: true, at: view.mid.toArray() }).add(view.group); for (let i = this.t0; i < P.length; i++) this.B.none(i);
    for (const p of P) { if (p.e) p.geo.dispose(); p.geo = null; } kg.dispose(); cg.dispose(); this.m = new THREE.Matrix4(); this.s = new THREE.Vector3(U, U, U); this.q = new THREE.Quaternion(); this.nt = this.nc = this.wt = this.wc = 0;
  }
  begin() { this.nt = this.nc = 0; }
  trolley(p, rx, ry, rz, L) { if (this.nt >= TROL) return; this.q.setFromEuler(E1.set(rx, ry, rz)); this.B.put(this.t0 + this.nt++, this.m.compose(p, this.q, this.s), L[0], 0, L[1]); }
  capsule(p, d, L) { if (this.nc >= CAPS) return; this.q.setFromUnitVectors(UP, d); this.B.put(this.c0 + this.nc++, this.m.compose(p, this.q, this.s), L[0], 0, L[1]); }
  end() { for (let i = this.nt; i < this.wt; i++) this.B.none(this.t0 + i); for (let i = this.nc; i < this.wc; i++) this.B.none(this.c0 + i); this.wt = this.nt; this.wc = this.nc; for (let i = 0; i < this.t0; i++) { const e = this.P[i].e; if (e.fresh) this.B.put(i, e.mx, e.L[0], this.P[i].run ? e.tread : 0, e.L[1]); } for (let i = 0; i < this.t0; i++) this.P[i].e.fresh = false; }
  dispose() { this.B.dispose(); }
}

// ================================================================================================ the plant
export class PlantView {
  constructor(game, m) {
    this.game = game; this.key = m.key; this.name = m.name; this.group = new THREE.Group(); this.group.name = 'plant'; if (game.scene) game.scene.add(this.group); this.tok = new Map(); this.sta = new Map(); this.ed = new Map(); this.run = m.run ? 1 : 0; this.speed = this.run; this.frame = 0; this.dt = 0.016; this.shake = 0; this.t = 0; this.heat = []; this.air = { k: 0 }; this.warned = new Set(); this.cutAt = m.cut || {}; this.byAid = new Map(); this.stops = []; this.lt = 0; this.hum = game.audio ? new Hum(game.audio) : null;
    const L = this.lay = m.lay; for (const s of L.st) this.sta.set(s.id, new Station(this, s)); for (const e of L.ed) this.ed.set(e.id, new Edge(this, e)); this.box = new THREE.Box3(new THREE.Vector3(Math.min(L.box[0], L.box[3]), L.box[1] - 7, Math.min(L.box[2], L.box[5])), new THREE.Vector3(Math.max(L.box[0], L.box[3]), L.box[1] + 22, Math.max(L.box[2], L.box[5]))); this.y0 = L.box[1]; this.mid = this.box.getCenter(new THREE.Vector3());
    for (const [k, d] of Object.entries(m.st || {})) { const s = this.sta.get(k); if (s) s.state(d); } for (const [d, at] of m.toks || []) this._add(d, at); for (const [k, r] of m.runs || []) { const s = this.sta.get(k); if (s) s.begin({ ...r }); } this._front(); this._extras(L);
    this.queue = null; this.hm = null;
  }
  _front() { // (which way the public side is: the works begin behind the wall the weighbridge stands before)
    const s = this.sta.get('scale'); this.inside = (x, z) => { if (!s) return 1; const d = s.dir([0, 0, 1]), a = (x - s.p[0]) * d.x + (z - s.p[2]) * d.z; return a > 2.0 ? 1 : 0; };
  }
  // what is in the hall and belongs to no machine: light in the haze, what drifts in it, the posts with the buttons
  _extras(L) {
    const b = this.box, lo = [b.min.x + 2, this.y0 - 4, b.min.z + 2], hi = [b.max.x - 2, this.y0 + 15, b.max.z - 2]; this.emb = FX.embers(lo, hi, 210); this.group.add(this.emb); this.cones = []; const spots = []; for (const s of this.sta.values()) if (['unmaker', 'arbiter', 'rigger', 'assessor', 'jaw', 'shredder', 'compactor', 'stacker', 'forge', 'turnout'].includes(s.k)) spots.push(s); for (const s of spots.slice(0, 9)) { const h = 13 + (hash1(s.id) % 4), c = FX.cone(h, 0.35, 3.0 + (hash1(s.id) % 5) * 0.2, 0xff9a40, 0.085); c.position.set(s.p[0] + (hash1(s.id) % 7 - 3) * 0.4, s.p[1] + h + 0.2, s.p[2] + (hash1(s.id) % 5 - 2) * 0.5); this.group.add(c); this.cones.push(c); }
    this.post = new Rig({ wear: 0.4, seed: 5 }); this.btn = []; const O = this.mid; for (const [x, y, z, f] of L.stops || []) {
      const q = this.post.node(null, '', [(x - O.x) / U, (y - O.y) / U, (z - O.z) / U], (K) => { K.box(0, 1, 0, 8, 2, 8, M.iron, { ch: 0.4 }); K.lathe([[14, 1.8], [2, 2.2]], M.yellow, { sides: 8 }); K.box(0, 15.6, 0, 6.6, 5.4, 4.8, M.yellow, { ch: 0.6 }); K.disc(0, 15.8, -2.6, 2.2, M.black, { th: 0.5 }); K.box(0, 10, -2.4, 3.6, 2.4, 0.4, M.haz, { ch: 0 }); }, { r: [0, -f * Math.PI / 2, 0] });
      this.btn.push(this.post.lamp('red', q, [0, 15.8, -3.2], (K) => { K.lathe([[0.4, 1.9], [-1.2, 1.7]], M.glow('#ff2a14'), { cap: true }); }, { r: [Math.PI / 2, 0, 0] }));
    }
    this.group.add(this.post.root); this.post.place(O.x, O.y, O.z, 0); if (this.btn.length) this.post.bake(this.group); this.post.setLight(0.7, 1);
  }

  // ---- small things
  lit(s, b) { const env = this.game.env, day = env ? env.daylight : 1, sky = Math.pow(s / 15, 1.6) * (0.12 + day * 0.98), blk = Math.pow(b / 15, 1.5), torch = blk > 0.05 ? clamp(blk / (blk + sky * 1.3 + 0.05)) : 0; return [clamp(Math.max(sky * 1.1, blk * 1.0, 0.2), 0.2, 1.15), Math.max(torch, 0.35)]; }
  solid(id) { const t = this.sol || (this.sol = new Map()); let v = t.get(id); if (v === undefined) { const b = this.game.reg.blocks[id]; v = !!(b && b.solid && !String(b.name).startsWith('plant_')); t.set(id, v); } return v; }
  unlit() { if (this.lit_) { this.lit_.uFireN.value = 0; this.lit_ = null; } }
  hot(v, k) { this.heat.push([v.x, v.y, v.z, k]); }
  fail(w, e) { const k = w + (e && e.message); if (this.warned.has(k)) return; this.warned.add(k); console.error('plant: ' + w, e); }
  // how somebody is: what the server's snapshots say, if they are in this browser's world
  state(T, o = {}) {
    const s = T.s || (T.s = {}), e = T.d.aid && this.game.entities && this.game.entities.map.get(T.d.aid), L = e && e.last; s.on = o.on ?? (L ? !L.uncon : T.d.on !== 0 && !!T.d.on); s.expr = L && L.expr ? L.expr : s.on ? [T.d.nerve > 0.6 ? 'worried' : 'scared', 0.5 + 0.4 * (o.fear ?? 0.5)] : ['neutral', 0]; if ((o.fear ?? 0) >= 1 && s.on) s.expr = [(this.frame >> 6) % 3 ? 'scream' : 'scared', 1]; s.talk = o.talk || !!(e && this.game.entities.speech && this.game.entities.speech.has(T.d.aid)); s.fear = o.fear ?? 0.5; s.look = null; s.glitch = L && L.ad ? L.ad.g : 0;
    if (o.look) s.look = [o.look.x, o.look.y, o.look.z]; else if (s.on) { const c = this.cam, g = T.obj.g.position; if (L && Array.isArray(L.look) && typeof L.look[0] === 'number') s.look = L.look; else if (c && Math.hypot(c.x - g.x, c.y - g.y, c.z - g.z) < 9 && (hash1(T.d.id) + (this.t >> 2)) % 5 < 3) s.look = [c.x, c.y - 0.2, c.z]; } s.far = T.dist > 26; return s;
  }

  // ---- what the server says
  _add(d, at) { let T = this.tok.get(d.id); if (!T) { T = { d, at, s0: 0, x: 0, sv: 0, vv: 1, age: 0, born: this.t, obj: null, dist: 99, by: null, yaw: null }; this.tok.set(d.id, T); } else T.d = d; if (d.aid) this.byAid.set(d.aid, T); this._at(T, at); }
  _at(T, at) { const was = T.at; for (const e of this.ed.values()) { const i = e.on.indexOf(T); if (i >= 0) { e.on.splice(i, 1); T.by = e.id; } } T.at = at; T.since = this.t; if (at && at[0] === 'e') { const e = this.ed.get(at[1]); if (e) { e.on.push(T); T.sv = at[2]; if (!was || was[0] !== 'e' || was[1] !== at[1] || Math.abs(T.x - at[2]) > 2) T.x = at[2]; T.vv = 1; } } else if (at && at[0] === 's') T.obj && T.obj.fx && (T.obj.fx.uScan.value.set(0, 0, 0, 0)); if (at && at[0] !== 's' && T.obj) T.obj.clearFx(); }
  onEv(list) {
    for (const ev of list) {
      const [k, a, b] = ev; try {
        if (k === 'add') this._add(a, b); else if (k === 'del') { const T = this.tok.get(a); if (T) { this._drop(T, b); } } else if (k === 'at') { const T = this.tok.get(a); if (T) this._at(T, b); } else if (k === 'ch') { const T = this.tok.get(a.id); if (T) { T.d = a; if (a.aid) this.byAid.set(a.aid, T); if (T.obj && T.obj.set(a)) { T.obj.setLight(...(T.L || [1, 0])); } } else this._add(a, ['x']); }
        else if (k === 'run') { const s = this.sta.get(a); if (s) s.begin({ ...b }); } else if (k === 'end') { const s = this.sta.get(a); if (s) s.end(b); } else if (k === 'st') { const s = this.sta.get(a); if (s) s.state(b); } else if (k === 'pw') { this.run = a ? 1 : 0; play(this.game.audio, a ? 'startall' : 'stopall', clamp(1.1 - this.far / 60)); if (!a) this.shake = 0.5; } else if (k === 'cut') this.cutAt = a || {}; else if (k === 'jolt') { const T = this.tok.get(a); if (T && T.obj) T.obj.jolt(b || 1); }
      } catch (e) { this.fail('event ' + k, e); }
    }
  }
  onMv(l) { for (const [id, s] of l) { const T = this.tok.get(id); if (!T || T.at[0] !== 'e') continue; T.vv = s > T.sv + 0.004 ? 1 : 0; T.sv = s; T.svt = 0; } }
  _drop(T, how) { this.tok.delete(T.d.id); if (T.d.aid && this.byAid.get(T.d.aid) === T) this.byAid.delete(T.d.aid); for (const e of this.ed.values()) { const i = e.on.indexOf(T); if (i >= 0) e.on.splice(i, 1); } if (T.obj) { T.obj.free(); T.obj = null; } void how; }

  // where somebody is: [x, y, z (their feet), how tall, how wide], or null
  where(aid) { const T = this.byAid.get(aid); if (!T || !T.obj) return null; const g = T.obj.g.position; return [g.x, g.y, g.z, T.obj.h, T.obj.big ? 0.42 : T.d.k === 'cube' ? (T.d.sz || 0.5) * 0.62 : 0.3, T.obj.g.visible]; }
  // what is on a belt, a rail, a lift
  on(id) { const e = this.ed.get(id); return e ? e.on.filter((T) => T.obj) : []; }
  // what stands in a cell, for the crosshair
  label(x, y, z) { let best = null, bd = 1e9; for (const s of this.sta.values()) { if (!s.sph) continue; const d = Math.hypot(s.p[0] - x, s.p[2] - z) - (s.sph.radius > 6 ? 1.2 : 0); if (y > s.p[1] - 1.5 && y < s.p[1] + s.sph.radius * 2 && d < bd && d < Math.max(2, s.sph.radius)) { bd = d; best = s; } } return best; }
  // a belt takes whoever stands on it with it
  carry(pos) { if (!this.run) return null; for (const e of this.ed.values()) { if (e.k !== 'belt' || e.v === 0 || this.cutAt[e.id] !== undefined) continue; const S = e.sph; if (Math.hypot(S.center.x - pos[0], S.center.y - pos[1], S.center.z - pos[2]) > S.radius) continue; for (let i = 0; i < e.pts.length - 1; i++) { const a = e.pts[i], b = e.pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L2 = dx * dx + dz * dz; if (L2 < 0.01) continue; const t = ((pos[0] - a[0]) * dx + (pos[2] - a[2]) * dz) / L2; if (t < 0 || t > 1) continue; const px = a[0] + dx * t, pz = a[2] + dz * t; if (Math.hypot(px - pos[0], pz - pos[2]) < 0.56 && Math.abs(a[1] + dy * t - pos[1]) < 0.4) { const L = Math.sqrt(L2); return [dx / L * e.v, dz / L * e.v]; } } } return null; }

  // ---- every frame
  update(dt) {
    const g = this.game, cam = g.admin && g.admin.camOn ? g.admin.camera : g.camera; if (!cam) return; const c = this.cam = cam.position, t0 = performance.now(); this.t += dt; this.dt = dt; this.frame++; FX.TIME.value = this.t; this.far = this.box.distanceToPoint(c); this.heat.length = 0;
    if (this.far > SEE) { this.group.visible = false; if (this.hum) this.hum.set(0); this.air.k = 0; this.unlit(); return; } this.group.visible = true; this.speed += (this.run - this.speed) * (1 - Math.exp(-dt * (this.run ? 1.4 : 2.2))); if (this.speed < 0.003) this.speed = 0;
    cam.updateMatrixWorld(); PM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); FR.setFromProjectionMatrix(PM); const px = (g.renderer ? g.renderer.domElement.height : 720) * 0.5 * cam.projectionMatrix.elements[5]; const inHall = this.box.containsPoint(c), work = inHall && this.inside(c.x, c.z);
    // (built as it comes near, a few milliseconds a frame, the nearest first)
    if (!this.queue || this.queue.length) { if (!this.queue || this.frame % 30 === 0) { this.queue = [...this.sta.values(), ...this.ed.values()].filter((q) => !q.ready); for (const q of this.queue) { const p = q.sph ? q.sph.center : V1.set(...q.p); q._d = p.distanceTo(c); } this.queue.sort((a, b) => a._d - b._d); } while (this.queue.length && performance.now() - t0 < (inHall ? 14 : 7)) { const q = this.queue.shift(); if (!q.ready) { try { q.build(); } catch (e) { this.fail('building ' + q.id, e); q.ready = true; } } } }
    // light, a few of them at a time
    this.lt += dt; if (this.lt > 0.25) { this.lt = 0; this.li = ((this.li || 0) + 1) % 8; let i = 0; for (const s of this.sta.values()) if (s.ready && i++ % 8 === this.li) s.light(); i = 0; for (const e of this.ed.values()) if (e.ready && i++ % 8 === this.li) e.light(); }
    // the machines
    for (const s of this.sta.values()) { if (!s.ready) { s.step(dt, false); continue; } s.d = Math.max(0, s.sph.center.distanceTo(c) - s.sph.radius * 0.6); s.near_ = s.d < NEAR; const seen = FR.intersectsSphere(s.sph) && (this.far < 1 || s.d < 46); if (seen && s.d > 34) { s.skip += dt; if (s.skip < 0.05) { s.keep = true; for (const r of s.runs) { const T = s.tok(r); if (T) T.held = this.frame; } for (const T of this.tok.values()) if (T.at[0] !== 'e' && T.at[1] === s.id && T.held === this.frame - 1) T.held = this.frame; continue; } const d2 = s.skip; s.skip = 0; this.dt = d2; s.step(d2, true); this.dt = dt; } else s.step(dt, seen); s.seen = seen; if (s.fxs.length && this.frame % 12 === 0) for (const f of s.fxs) if (f.material && f.material.uniforms && f.material.uniforms.uPx) f.material.uniforms.uPx.value = px; }
    this.emb.material.uniforms.uPx.value = px; for (const e of this.ed.values()) { e.seen = e.ready && FR.intersectsSphere(e.sph); e.step(dt, e.seen); }
    this._cargo(dt, c); if (this.btn.length) { for (const b of this.btn) b.scale.y = this.run ? 1 : 0.5; this.post.lit('red', this.run ? 0.75 : 0.4 + 0.6 * Math.abs(Math.sin(this.t * 5))); this.post.step(dt); this.post.sync(); }
    // the heat of it, on everybody
    this.heat.sort((a, b) => b[3] / (1 + 0.02 * ((b[0] - c.x) ** 2 + (b[1] - c.y) ** 2 + (b[2] - c.z) ** 2)) - a[3] / (1 + 0.02 * ((a[0] - c.x) ** 2 + (a[1] - c.y) ** 2 + (a[2] - c.z) ** 2))); const H = HOT.uHot.value, kh = 1 - Math.exp(-dt * 8); for (let i = 0; i < 3; i++) { const h = this.heat[i], q = H[i]; if (h) { if (q.w < 0.05) q.set(h[0], h[1], h[2], q.w); q.x += (h[0] - q.x) * kh; q.y += (h[1] - q.y) * kh; q.z += (h[2] - q.z) * kh; q.w += (h[3] - q.w) * kh; } else q.w *= 1 - kh; }
    const sh = g.world && g.world.materials && g.world.materials.shared; if (sh && sh.uFire && this.far < 24) { let n = 0; for (let i = 0; i < 3; i++) if (H[i].w > 0.03) sh.uFire.value[n++].copy(H[i]); sh.uFireN.value = n; sh.uFireLo.value.copy(this.box.min).addScalar(0.6); sh.uFireHi.value.copy(this.box.max).addScalar(-0.6); this.lit_ = sh; } else this.unlit();
    // its air: brown, and thick, and lit from below
    const ak = work ? 1 : 0; this.air.k += (ak - this.air.k) * (1 - Math.exp(-dt * 1.4)); if (this.air.k < 0.004) this.air.k = 0; const glow = Math.min(1, (H[0].w + H[1].w) * 0.12); this.air.col = this.air.col || new THREE.Color(); this.air.col.setRGB(0.24 + glow * 0.16, 0.135 + glow * 0.06, 0.062 + glow * 0.012); this.air.haze = 0.026; this.air.near = 7; this.air.far = 62; this.emb.material.uniforms.uK.value = 0.25 + this.air.k * 0.75; for (const k of this.cones) k.visible = this.far < 6;
    if (this.hum) this.hum.set(this.speed * clamp(1 - this.far / 24) * (work ? 1 : 0.4)); if (this.shake > 0.004) { const P = g.player; if (P && inHall) { P.camKick = (P.camKick || 0) + (Math.random() - 0.5) * 0.022 * this.shake; P.camKickYaw = (P.camKickYaw || 0) + (Math.random() - 0.5) * 0.018 * this.shake; } this.shake *= Math.exp(-dt * 5.5); } else this.shake = 0;
  }
  // everything on the belts, hooks and shelves, and whatever no machine has hold of
  _cargo(dt, c) {
    let made = 0; const O = this._o || (this._o = {}); if (!this.lines && this.queue && !this.queue.length) this.lines = new Lines(this); const N = this.lines; if (N) N.begin();
    for (const T of this.tok.values()) {
      const at = T.at || ['x'], e = at[0] === 'e' ? this.ed.get(at[1]) : null; T.age += dt; let vis = true;
      if (e) { const go = this.speed * (this.cutAt[e.id] !== undefined && T.x > this.cutAt[e.id] ? 0 : 1); T.svt = (T.svt || 0) + dt; const est = Math.min(e.len, T.sv + (T.vv ? e.v * Math.min(T.svt, 0.4) * go : 0)); T.x += (T.vv ? e.v * dt * go : 0); T.x += (est - T.x) * Math.min(1, dt * 4); T.x = clamp(T.x, 0, e.len); e.at(T.x, O); T.pos = T.pos || new THREE.Vector3(); T.pos.copy(O.p); } else if (at[0] === 's' || at[0] === 'b') { const s = this.sta.get(at[1]); T.pos = T.pos || new THREE.Vector3(); if (s) T.pos.set(s.p[0], s.p[1] + 1.5, s.p[2]); vis = T.held >= this.frame - 1; } else vis = at[0] === 's' || T.held === this.frame;
      T.dist = T.pos ? T.pos.distanceTo(c) : 99; const want = T.dist < 52 && at[0] !== 'h' && at[0] !== 'x';
      if (!T.obj) { if (!want || !e && !(this.sta.get(at[1]) || {}).ready || made > 0 && performance.now() % 1 > 0.5 || made > 1) continue; try { T.obj = new Cargo(T.d); } catch (err) { this.fail('cargo ' + T.d.k, err); T.obj = null; T.at = ['x']; continue; } made++; this.group.add(T.obj.g); T.L = null; T.lt = 0; } else if (!want && T.dist > 60) { T.obj.free(); T.obj = null; continue; }
      const C = T.obj, g = C.g; if (at[0] === 'h' || at[0] === 'x') { g.visible = false; continue; }
      if ((T.lt = (T.lt || 0) - dt) <= 0) { T.lt = 0.5 + Math.random() * 0.3; const w = this.game.world; if (w) { const p = g.visible && T.L ? g.position : T.pos; const L = w.lightAt(p.x, p.y + C.h * 0.6, p.z); let s = L[0], b = L[1]; if (s + b < 3) { const L2 = w.lightAt(p.x, p.y + 1.6, p.z); s = Math.max(s, L2[0]); b = Math.max(b, L2[1], 5); } T.L = this.lit(s, b); C.setLight(...T.L); } }
      if (!e) { if (!vis) g.visible = false; continue; }
      SPH.center.copy(O.p); SPH.radius = 2.2; if (!FR.intersectsSphere(SPH)) { g.visible = false; continue; } g.visible = true; g.scale.setScalar(1);
      const yaw = Math.abs(O.d.x) + Math.abs(O.d.z) > 0.05 ? yawOf(O.d.x, O.d.z) : T.yaw ?? 0; T.yaw = T.yaw === null ? yaw : T.yaw + wrap(yaw - T.yaw) * Math.min(1, dt * 3.4); const st = this.state(T, { fear: 0.45 + (T.d.nerve < 0.5 ? 0.25 : 0) }); st.yaw = T.yaw; st.arms = undefined;
      if (e.k === 'rail') {
        const v = T.vv * this.speed * e.v, ac = (v - (T.v0 ?? v)) / Math.max(dt, 0.008); T.v0 = (T.v0 ?? v) + (v - (T.v0 ?? v)) * Math.min(1, dt * 9); const S = C.swing(dt, ac * 0.5, wrap(yaw - T.yaw) * 1.4); E1.set(S[0], T.yaw, S[1]); g.quaternion.setFromEuler(E1); V1.set(0, -NECK - (T.d.k === 'part' ? 0 : C.neck), 0).applyQuaternion(g.quaternion); g.position.copy(O.p).add(V1); C.pose('hang', dt, st); if (N) N.trolley(O.p, S[0] * 0.5, T.yaw, S[1] * 0.5, T.L || DIM);
      } else if (e.k === 'tube') { E1.set(0, T.yaw, 0); g.quaternion.setFromEuler(E1); g.position.copy(O.p); g.position.y -= C.h * 0.5; g.scale.setScalar(C.m ? 0.9 : 0.62); C.pose('sit', dt, st); if (N) N.capsule(O.p, O.d, T.L || DIM); } else if (e.id === 'k2' || e.k === 'lift' && e.a !== 'hoist') g.visible = false;
      else { const pit = Math.asin(clamp(O.d.y, -1, 1)); E1.set(e.k === 'chute' && !C.m ? T.x * 2 : pit, T.yaw + (C.big && e.id !== 'in' ? 0 : 0), e.k === 'chute' && C.m ? Math.sin(T.x * 2.2) * 0.5 : 0); g.quaternion.setFromEuler(E1); g.position.copy(O.p); g.position.y += T.d.k === 'cube' || T.d.k === 'flat' ? 0.01 : 0.03; if (T.d.k === 'shred' || T.d.k === 'metal') g.scale.setScalar(0.8); C.pose(e.id === 'in' ? 'stand' : C.m && !C.big ? 'sit' : C.big ? 'lie' : T.d.k === 'cube' ? 'box' : 'lie', dt, st); if (C.big && C.m && e.id !== 'in') { E1.set(-Math.PI / 2, T.yaw, 0); g.quaternion.setFromEuler(E1); g.position.y += 0.18; } }
    }
    if (N) N.end();
  }
  dispose() { this.unlit(); for (const T of this.tok.values()) if (T.obj) T.obj.free(); this.tok.clear(); for (const s of this.sta.values()) s.dispose(); for (const e of this.ed.values()) e.dispose(); this.emb.free(); for (const c of this.cones) c.free(); this.post.dispose(); if (this.lines) this.lines.dispose(); if (this.hum) this.hum.stop(); for (const q of HOT.uHot.value) q.w = 0; if (this.group.parent) this.group.parent.remove(this.group); }
}
void TAU; void KIND; void PAT; void fin; void withPat; void seeded; void smooth;
