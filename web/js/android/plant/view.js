// A reclamation plant as one sees it (the server's side: sentient/androids/plant/manager.py, flow.py).  The plant itself is the server's: what is where, what
// each machine is in the middle of.  Here all of it is put before the eye - and nothing that is seen moves for show: an arm comes down because the
// run it is in says so, at that moment, on that person.
//
//   {"t": "plant", "a": "full", lay, toks: [[show, at], ...], st, runs, cut, run}      all of it, on coming near
//   {"t": "plant", "a": "ev", ev: [[what, ...], ...]}      add show at | del id how | at id at | ch show | run station run | end station id | st station state | pw on | cut {} | jolt id k
//        and   cue station run (what is left of a run is different now)   sp {edge: how fast}   cue2 station what secs (asked of it from the desk, or by who works there: Station.cued)
//   {"t": "plant", "a": "mv", l: [[id, metres along], ...]}      five times a second; in between everything goes on at its belt's own speed
//
//   PlantView    .update(dt)  .where(aid)  .label(x, y, z)  .carry(pos)  .air  .dispose()
//   Station      one machine: its frame (rig.js), its choreography (st_*.js), and what those ask for (put, hang, fire, puff, sound, hot, ...)
import * as THREE from 'three';
import { Backstage } from '../../matrices.js';
import { Rig, Baked, Cue, G, M, Kit, KIND, PAT, fin, withPat, clamp, lerp, smooth, seeded, TAU, U, hash1 } from './rig.js';
import { Cargo, partsOf } from './cargo.js';
import { ik, joint, nape } from './act.js';
import { HOT, HEAT, litBy } from '../mat.js';
import * as FX from './fx.js';
import { play, Hum } from './sound.js';
import { Hall, DIRT } from './hall.js';
import line from './st_line.js';
import sort from './st_sort.js';
import small from './st_small.js';
import fire from './st_fire.js';
import unmake from './st_unmake.js';
import drops from './st_drop.js';
import top from './st2_top.js';
import rosette from './st2_rosette.js';
import heads from './st2_heads.js';
import hands from './st2_hands.js';
import flat from './st2_flat.js';
import deep from './st2_deep.js';
import room from './st2_room.js';

export const KINDS = { ...line, ...sort, ...small, ...fire, ...unmake, ...drops, ...top, ...rosette, ...heads, ...hands, ...flat, ...deep, ...room };
const BIT = 3;                  // milliseconds a frame for making what lies on the belts
const SEE = 74, NEAR = 30, NECK = 0.78, FAR = { big: 46, grand: 74 }, DOWN = new THREE.Vector3(0, -1, 0), FWD = new THREE.Vector3(0, 0, -1), UP = new THREE.Vector3(0, 1, 0);
const yawOf = (dx, dz) => Math.atan2(-dx, -dz), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), V1 = new THREE.Vector3(), E1 = new THREE.Euler(0, 0, 0, 'YXZ'), SPH = new THREE.Sphere(), FR = new THREE.Frustum(), PM = new THREE.Matrix4();

// ================================================================================================ one machine
export class Station {
  constructor(view, d) {
    this.view = view; this.id = d.id; this.k = d.k; this.p = d.p; this.f = d.f; this.def = KINDS[d.k]; this.data = {}; this.runs = []; this.t = (hash1(d.id) % 90) / 7; this.on = 1; this.ready = false; this.fxs = []; this.d = 99; this.near_ = false; this.lt = Math.random(); this.signs = [];
    this.yaw = -d.f * Math.PI / 2; this.bays = d.bays || null; this.io = d.io || {}; this.asked = {}; this.v1 = new THREE.Vector3(); this.v2 = new THREE.Vector3(); this.v3 = new THREE.Vector3(); this.pool = Array.from({ length: 12 }, () => new THREE.Vector3()); this.pi = 0; this.sx = new THREE.Vector3(1, 0, 0).applyAxisAngle(UP, this.yaw); this.ports = {}; this.skip = 0;
    this.R = new Rig({ wear: 0.52, seed: 3 + hash1(d.id) % 80 }); this.n = this.R.n; this.R.place(...d.p, this.yaw);
  }
  build() { while (!this.part()); }
  // ... a piece at a time.  true: it is there, all of it (and until then nobody sees any of it)
  part() { if (this.ready) return true; if (!this.gen) this.gen = this._building(); if (!this.gen.next().done) return false; this.gen = null; return true; }
  *_building() {
    const R = this.R; this.group = new THREE.Group(); R.later = [];
    try { this.def.make(this); yield; for (const f of R.later) { f(); yield; } } catch (e) { console.error('plant: making the ' + this.k, e); this.def = NOTHING; } R.later = null;
    this.group.add(R.root); const b = new THREE.Box3().setFromObject(R.root); if (b.isEmpty()) b.setFromCenterAndSize(new THREE.Vector3(...this.p), new THREE.Vector3(2, 2, 2)); this.vol = b.clone(); b.expandByScalar(1.5); this.sph = b.getBoundingSphere(new THREE.Sphere()); R.root.traverse((o) => { if (o.isMesh) o.frustumCulled = false; }); for (const A of R.arms) A.now(); yield;
    R.bake(this.group); yield; this.light(true); this.group.visible = false; this.view.group.add(this.group); this.ready = true;
  }

  // ---- its frame
  _v() { this.pi = (this.pi + 1) % this.pool.length; return this.pool[this.pi]; }
  world(p) { return this._v().set(p[0], p[1], p[2]).applyMatrix4(this.R.in.matrixWorld); }
  dir(p) { return this._v().set(p[0], p[1], p[2]).applyAxisAngle(UP, this.yaw).normalize(); }
  local(q) { const v = Array.isArray(q) ? V1.set(q[0], q[1], q[2]) : V1.set(q.x, q.y, q.z); this.R.in.worldToLocal(v); return [v.x, v.y, v.z]; }
  // (what a machine calls its ways: where there are several of a kind each has its own - layout.py link)
  edge(id) { return this.view.ed.get(this.io[id] || id); }
  on_(id) { return this.view.on(this.io[id] || id); }
  E(id) { let e = this.ports['e' + id]; if (!e) { const x = this.edge(id); e = this.ports['e' + id] = x ? { p: this.local(x.pts[0]), q: this.local(x.pts[x.pts.length - 1]) } : { p: [0, 20, 0], q: [0, 20, 0] }; } return e; }
  // where what comes in by a port is let go of.  (Two belts may come to one mouth: it is the one this came by)
  port(name, alt) { const by = this._cur && this._cur.by, c = by && this.view.ed.get(by); if (c && c.b === this.id && c.port === name) return this.E(by).q; for (const e of this.view.ed.values()) if (e.b === this.id && (e.port === name || e.id === name || e.id === this.io[name])) return this.E(e.id).q; return alt === undefined ? null : [0, 40, 0]; }
  // from wherever it was when it came here to where it is to be, in so many seconds, over a hump of so much (metres); o.fall: as things fall
  fly(T, p, q, secs, hump = 0, o = {}) {
    const C = T.obj, v = this.view, key = T.at.join(); let u = T.fly; if (!u || u.key !== key) u = T.fly = { key, t: v.t, on: C.o.at > 0 && v.t - C.o.at < 0.4 && C.g.visible, p: C.g.position.clone(), q: C.g.quaternion.clone(), P: new THREE.Vector3(), Q: new THREE.Quaternion() };
    const k = u.on ? clamp((v.t - u.t) / secs) : 1; if (k >= 1) return this.carry(T, p, q, o); u.P.copy(u.p).lerp(p, k); u.P.y = u.p.y + (p.y - u.p.y) * (o.fall ? k * k : k) + Math.sin(k * Math.PI) * hump; u.Q.copy(u.q).slerp(q, smooth(k)); return this.carry(T, u.P, u.Q, o);
  }
  // how something lies at the very beginning of a way out: as steep as that is, and in a chute straight
  slope(id) { const e = this.edge(id); if (!e) return {}; const a = e.pts[0], b = e.pts[1], q = Math.asin(clamp((b[1] - a[1]) / (Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) || 1), -1, 1)); return e.k === 'chute' ? { pitch: q, turn: 0 } : { pitch: q }; }
  railYaw(id, end = 1) { let e = this.edge(id); if (!e) for (const x of this.view.ed.values()) if (x.b === this.id && x.port === id) { e = x; break; } if (!e) return 0; const P = e.pts, a = end ? P[P.length - 2] : P[0], b = end ? P[P.length - 1] : P[1]; return yawOf(b[0] - a[0], b[2] - a[2]) - this.yaw; }
  // how steep an edge is where it begins (or ends)
  pitch(id, end = 0) { const e = this.edge(id); if (!e) return 0; const P = e.pts, a = end ? P[P.length - 2] : P[0], b = end ? P[P.length - 1] : P[1], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) || 1; return Math.asin(clamp((b[1] - a[1]) / L, -1, 1)); }
  bay(i) { return this.bays && this.bays[i] ? this.local(this.bays[i]) : [0, 0, 0]; }
  other(k, state) { let best = null, bd = 1e9; for (const s of this.view.sta.values()) if (s.k === k) { const d = Math.hypot(s.p[0] - this.p[0], s.p[2] - this.p[2]) + Math.abs(s.p[1] - this.p[1]) * 0.05; if (d < bd) { bd = d; best = s; } } return !best ? null : state ? best : { x: best.p[0], y: best.p[1], z: best.p[2] }; }

  // ---- who is in it
  // (whoever has only just come into sight has no shape yet: a frame or two later)
  tok(run) { const T = run && run.c ? this.view.tok.get(run.c) : null; this._cur = T || null; return T && T.obj && T.at[1] === this.id ? T : null; }
  toks(f) { const out = []; for (const T of this.view.tok.values()) if (T.obj && f(T)) out.push(T); return out; }
  near(ids, r) { for (const id of ids) { const e = this.edge(id); if (!e || !e.on.length) continue; for (const T of e.on) { const g = T.obj && T.obj.g.position; if (g && Math.hypot(g.x - this.p[0], g.z - this.p[2]) < r) return true; } } return false; }
  twin(T) { const c = new Cargo(T.d); c.setLight(...T.obj.light); c.pose('sit', 0.05, { on: false }); this.group.add(c.g); if (c.cr) c.cr.visible = false; if (c.st) c.st.visible = false; return c; }
  // T is here: p, in the machine's own frame, is under its feet (or under its middle, lying down).  o: {mode, ry, rx, rz, k: how big, hide, fear, on, look, ctl(P, t): where its limbs are, if that is not up to it, ...}
  put(T, p, o = {}) {
    const C = T.obj, g = C.g, v = this.view; T.held = v.frame; T.hid = !!o.hide; g.visible = !o.hide; if (o.hide) return; C.now = v.t; if (o.k) g.scale.setScalar(o.k); else if (T.d.k !== 'ingot' && T.d.k !== 'metal') g.scale.setScalar(1);
    const w = this.world(p), yaw = this.yaw + (o.ry || 0), mode = o.mode || 'box', st = v.state(T, o, this); st.yaw = yaw; st.ctl = o.ctl || given(o); st.hold = o.hold; C.pose(mode, v.dt, st); T.ring = null; if (mode === 'lie' && (C.big || C.limb || C.torso)) return C.layOn(w, yaw, v.dt, o); E1.set(o.rx || 0, yaw, o.rz || 0); C.to(w, Q2.setFromEuler(E1), v.dt); if (o.body && C.m && C.m.j) C.m.j.hips.rotation.y = -o.body;
  }
  // by the ring in its neck, p: where that is.  Over that is a hook, unless something else has hold of it (o.hook: false)
  hang(T, p, o = {}) {
    const C = T.obj, g = C.g, v = this.view, w = this.world(p), yaw = this.yaw + (o.ry || 0); T.held = v.frame; T.hid = false; C.now = v.t; g.visible = true; g.scale.setScalar(1); const a = v.shove(T, w, yaw), st = v.state(T, o, this); st.yaw = yaw; st.ctl = o.ctl || given(o); C.pose(o.mode || 'hang', v.dt, st); C.hangAt(w, yaw, v.dt, a[0], a[1], o); (T.ring = T.ring || new THREE.Vector3()).copy(w); T.ryaw = yaw; if (o.hook !== false && v.lines) { V1.copy(w); V1.y += NECK; v.lines.trolley(V1, 0, yaw, 0, T.L || DIM); }
  }
  // exactly there, and turned exactly so (both of the world): whatever is in a claw goes with the claw.  o: {hold: how a limb is bent, mode, st: what else there is to say of whoever it is}
  carry(T, p, q, o = {}) { const C = T.obj, v = this.view; T.held = v.frame; T.hid = false; T.ring = null; C.now = v.t; C.g.visible = true; C.g.scale.setScalar(1); const st = v.state(T, o, this); st.yaw = o.yaw || 0; st.hold = o.hold; st.ctl = o.ctl || given(o); C.pose(o.mode || 'raw', v.dt, st); C.to(p, q, v.dt, 7, 12); }
  // off a belt and up, or down on to one, by the ring: k 0 lying at lie ({p, ry: which way it goes}), 1 hanging from p.  -> where the ring is
  sling(T, p, k, lie, o = {}) {
    const C = T.obj, body = C.big || C.torso; o = { ...o, ry: lie.ry + wrap((o.ry || 0) - lie.ry) }; if (!body) { const s = smooth(clamp(k * 1.5)), q = [0, 1, 2].map((i) => lerp(lie.p[i], p[i] - (i === 1 ? C.h * 0.8 / U : 0), s)); if (C.limb) { const e = C.lieAt(this.world(lie.p), this.yaw + lie.ry), g = C.limb.grip(0.4, V1).clone().applyQuaternion(e.q), w = this.world(lie.p).lerp(this.world(p), s); if (k < 0.02) this.carry(T, e.p, e.q, o); else { const at = Q2.copy(e.q).slerp(Q1.setFromEuler(E1.set(0, this.yaw + (o.ry || 0), 0)), s).clone(); g.copy(C.limb.grip(0.4, V1)).applyQuaternion(at); this.carry(T, w.clone().sub(g), at, o); } return this.local(w); } this.put(T, q, { ...o, ry: lerp(lie.ry, o.ry || 0, s), mode: C.m && C.d.k === 'unit' ? 'sit' : 'box' }); return [q[0], q[1] + C.h * 0.8 / U, q[2]]; }
    if (k >= 0.999) { this.hang(T, p, { hook: false, ...o }); return p; } const e = C.lieAt(this.world(lie.p), this.yaw + lie.ry), ep = e.p.clone(), eq = e.q.clone(), s = smooth(k), q = eq.clone().slerp(Q1.setFromEuler(E1.set(0, this.yaw + (o.ry || 0), 0)), s), N = C.m && C.big ? nape(C.m, new THREE.Vector3()) : new THREE.Vector3(0, C.neck, 0), r0 = N.clone().applyQuaternion(eq).add(ep), r = r0.lerp(this.world(p), smooth(clamp(k * 1.35))); this.carry(T, r.clone().sub(N.applyQuaternion(q)), q, { ...o, mode: k < 0.45 ? 'lie' : 'hang', yaw: this.yaw + (o.ry || 0) }); T.ring = null; return this.local(r);
  }
  // a joint of whoever it is, in the machine's own frame ('handL', 'kneeR', 'neck' ...)
  at(T, name, off) { const m = T.obj.m; if (!m || !m.j[name]) return null; return this.local(joint(m, name, this._v(), off)); }
  // the hand (or the foot) of whoever it is, to a point of the machine's frame: by the claw that has hold of it
  pull(T, which, p, k = 1, pole = null, twist = 0) { const m = T.obj.m; return m ? ik(m, which, this.world(p), k, pole, twist) : 0; }

  // ---- what flies, smokes, glows and is heard
  add(o) { this.group.add(o); this.fxs.push(o); return o; }
  addAt(o, p) { o.position.copy(this.world(p)); return this.add(o); }
  fire(p, n = 10, k = 1) { const a = this.view.game.arsenal; if (!a || this.d > NEAR) return; const w = this.world(p); a.sparks([w.x, w.y, w.z], [(Math.random() - 0.5) * k, 0.5 * k, (Math.random() - 0.5) * k], 0xffc070, Math.min(16, n)); }
  puff(p, n = 5) { const a = this.view.game.arsenal; if (!a || this.d > NEAR) return; const w = this.world(p); a.smoke([w.x, w.y, w.z], { n: Math.min(5, n), size: 0.7, color: 0x6a5a4a, rise: 0.9, life: 1.2 }); }
  sound(name, v = 1, dur) { if (v >= 0.65 && this.near_ && LOUD.has(name)) this.view.loud(this.p, Math.min(1, v), this); if (this.quiet) return; const k = v / (1 + this.d * 0.12); if (this.d < 46) play(this.view.game.audio, name, k * 0.9, dur); }
  hot(p, k) { if (k > 0.03) this.view.hot(this.world(p), k * this.on); }
  hotW(v, k) { if (k > 0.03) this.view.hot(v, k * this.on); }
  shakeCam(k) { this.view.shake = Math.max(this.view.shake, k * clamp(1.15 - this.d / 16)); }
  face(node, d) { let q = node.parent; Q1.identity(); const L = []; while (q && q !== this.R.in) { L.unshift(q); q = q.parent; } for (const o of L) Q1.multiply(o.quaternion); Q1.invert(); Q2.setFromUnitVectors(FWD, d); node.quaternion.copy(Q1).multiply(Q2); }
  point(o, d) { V1.copy(d).applyAxisAngle(UP, this.yaw).normalize(); o.quaternion.setFromUnitVectors(DOWN, V1); }
  // a strip of paper (or glass) with words on it: .set(text, how far it has run)
  sign(w, h, p, ry) { const c = document.createElement('canvas'); c.width = 512; c.height = 84; const x = c.getContext('2d'), t = new THREE.CanvasTexture(c), m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide })); m.position.copy(this.world([p[0] / U, p[1] / U, p[2] / U])); m.rotation.y = this.yaw + Math.PI + (ry || 0); this.group.add(m); let was = null; const s = { m, set: (text, run = 0) => { const k = text + '|' + Math.floor(run * 14); if (k === was) return; was = k; x.fillStyle = '#d8cfb0'; x.fillRect(0, 0, 512, 84); x.fillStyle = '#3a342a'; x.font = '26px monospace'; const L = text.length * 15.7, o = 512 - ((run * 150) % (L + 620)); x.fillText(text, o, 38); x.strokeStyle = '#8a2a1e'; x.beginPath(); for (let i = 0; i < 512; i += 4) x.lineTo(i, 64 + Math.sin((i + run * 150) * 0.11) * 8 * Math.sin((i + run * 150) * 0.013)); x.stroke(); t.needsUpdate = true; }, free: () => { t.dispose(); m.geometry.dispose(); m.material.dispose(); } }; this.signs.push(s); return s; }

  light(now) { const g = this.view.game, w = g.world; if (!w) return; const P = this.p, top = this.sph ? Math.min(14, this.sph.radius) : 3; let s = 0, b = 0, n = 0; for (const [i, j, k] of [[0, 1, 0], [2.6, 1.5, 0], [-2.6, 1.5, 0], [0, 1.5, 2.6], [0, 1.5, -2.6], [0, top * 0.7, 3.8], [0, top * 0.7, -3.8]]) { const L = w.lightAt(P[0] + i, P[1] + j, P[2] + k); if (L[0] + L[1] === 0) continue; s += L[0]; b += L[1]; n++; } n = Math.max(1, n); const h = this.view.hall; let q = 0; if (h) for (const [i, k] of [[0, 0], [1.4, 0], [-1.4, 0], [0, 1.4], [0, -1.4]]) q += h.at(P[0] + i, P[1] + (this.view.grand ? Math.min(7, Math.max(3, top)) : Math.max(3, top)), P[2] + k) / 5; this.L = this.view.lit(s / n, b / n, P[0], P[2], q); if (now) this.Lc = [...this.L]; }
  state(d) { Object.assign(this.data, d); for (const k of ['broken', 'shows', 'full', 'with', 'off_by', 'pace', 'hand', 'asks', 'pipes', 'in', 'load', 'away']) if (d && !(k in d)) delete this.data[k]; }
  // asked for something besides what it is doing (cue2): 1 while that lasts, and then less and less
  cued(what) { const u = this.asked[what]; return u ? clamp((u - this.view.t) / 0.8) : 0; }
  // the rest of a run is something else now
  recue(q) { const r = this.runs.find((x) => x.c === q.c); if (!r) return; r.b = q.b; r.dur = q.dur; r.cue = new Cue(r); r.i = 0; while (r.i < r.b.length && r.b[r.i][0] <= r.t) r.i++; if (Math.abs(q.t - r.t) > 1.2) r.t = q.t; }
  begin(r) { const old = this.runs.findIndex((x) => x.c === r.c && x.port === r.port); if (old >= 0) this.runs.splice(old, 1); r.i = 0; r.cue = new Cue(r); while (r.i < r.b.length && r.b[r.i][0] <= r.t - 0.4) r.i++; this.runs.push(r); }
  end(c) { const i = this.runs.findIndex((x) => x.c === c || !c && !x.c); if (i >= 0) this.runs.splice(i, 1); else if (c === null) this.runs = []; if (this.def.over) this.def.over(this); }

  // every frame.  seen: is any of it before the camera?
  step(dt, seen) {
    const go = this.view.run && this.data.on !== 0 && !this.data.broken ? 1 : 0; this.on += (go - this.on) * (1 - Math.exp(-dt * (go ? 1.6 : 2.6))); if (this.on < 0.002) this.on = 0; this.t += dt * this.on;
    const pace = this.data.pace ?? 1, halt = this.data.hand || this.data.asks;
    for (const r of this.runs) { let h = dt * go * pace; if (halt) { const nx = r.i < r.b.length ? r.b[r.i][0] : 1e9; if ((r.sv ?? r.t) < nx - 0.001) { h = Math.min(h, Math.max(0, nx - 0.03 - r.t)); if (r.off > 0) r.off = 0; } } if (r.off) { const q = clamp(r.off, -h * 0.5, Math.max(h * 0.8, r.off * dt * 3)); r.off -= q; h += q; if (Math.abs(r.off) < 0.004) r.off = 0; } r.t = Math.min(r.dur + 0.3, r.t + h); while (r.i < r.b.length && r.b[r.i][0] <= r.t) { const [, w, a] = r.b[r.i++]; if (seen || this.d < NEAR) { this.tok(r); try { this.def.beat(this, r, w, a); } catch (e) { this.view.fail(this.k + ' ' + w, e); } } } }
    if (!this.ready) return; this.group.visible = seen; if (!seen) return;
    const L = this.Lc, k = 1 - Math.exp(-dt * 3); L[0] += (this.L[0] - L[0]) * k; L[1] += (this.L[1] - L[1]) * k; this.R.setLight(L[0], L[1]); for (const s of this.signs) s.m.material.color.setScalar(clamp(0.2 + L[0] * 0.5 + L[1] * 0.18, 0.2, 1)); try { this.def.step(this, dt, this.runs[0] || null); } catch (e) { this.view.fail(this.k, e); } if (this.on > 0.02 || this.d < 14) for (const A of this.R.arms) A.step(dt * Math.max(0.02, this.on)); this.R.step(dt); this.R.sync();
  }
  dispose() { if (this.ready && this.def.gone) this.def.gone(this); if (this.ready && this.def.over && this.u) this.def.over(this); for (const f of this.fxs) if (f.free) f.free(); for (const s of this.signs) s.free(); this.R.dispose(); if (this.group && this.group.parent) this.group.parent.remove(this.group); if (this.two) { this.two.free(); this.two = null; } }
}
const NOTHING = { make() {}, step() {}, beat() {} }, DIM = [0.5, 0.6], LOUD = new Set(['snap', 'crunch', 'shred', 'thud', 'clamp', 'zap', 'anvil', 'saw', 'rip', 'steam', 'horn', 'clank', 'hydraulic', 'door', 'stab']);
// [left arm forward, out, elbow, right ...], [left thigh, knee, right ...], [head down, round], as a ctl
const given = (o) => (o.arms || o.legs || o.head ? (P) => { const a = o.arms, l = o.legs, h = o.head; if (a) { P.L[0] = a[0]; P.L[1] = 0; P.L[2] = a[1]; P.L[3] = a[2]; P.R[0] = a[3]; P.R[1] = 0; P.R[2] = a[4]; P.R[3] = a[5]; } if (l) { P.l[0] = l[0]; P.l[2] = -l[1]; P.r[0] = l[2]; P.r[2] = -l[3]; } if (h) { P.n[0] = h[0]; P.n[1] = h[1]; } P.up = 0; return 0.9; } : undefined);

// ================================================================================================ what they are carried by
class Edge {
  constructor(view, d) {
    this.view = view; Object.assign(this, d); this.on = []; this.cum = [0]; for (let i = 1; i < d.pts.length; i++) this.cum.push(this.cum[i - 1] + Math.hypot(d.pts[i][0] - d.pts[i - 1][0], d.pts[i][1] - d.pts[i - 1][1], d.pts[i][2] - d.pts[i - 1][2])); this.len = this.cum[this.cum.length - 1]; this.ready = false; this.tread = 0; const b = new THREE.Box3(); for (const p of d.pts) b.expandByPoint(V1.set(...p)); b.expandByScalar(1.6); this.sph = b.getBoundingSphere(new THREE.Sphere()); this.stopAt = null; this.hooks = [];
  }
  // where, and which way, s metres along: {p, d}
  at(s, out = {}) { const C = this.cum, P = this.pts; let i = 1; while (i < C.length - 1 && s > C[i]) i++; const L = C[i] - C[i - 1] || 1e-6, t = clamp((s - C[i - 1]) / L), a = P[i - 1], b = P[i]; out.p = out.p || new THREE.Vector3(); out.d = out.d || new THREE.Vector3(); out.p.set(lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)); out.d.set((b[0] - a[0]) / L, (b[1] - a[1]) / L, (b[2] - a[2]) / L); const r = Math.min(0.34, L * 0.5), e = L * (1 - t), s0 = L * t, j = e < r && i < C.length - 1 ? i + 1 : s0 < r && i > 1 ? i - 1 : 0; if (j) { const u = P[j - 1], v = P[j], M = C[j] - C[j - 1] || 1e-6, q = 0.5 * (1 - (j > i ? e : s0) / r); out.d.multiplyScalar(1 - q); out.d.x += (v[0] - u[0]) / M * q; out.d.y += (v[1] - u[1]) / M * q; out.d.z += (v[2] - u[2]) / M * q; if (out.d.lengthSq() > 1e-4) out.d.normalize(); } return out; }
  floor(x, y, z, up) { const w = this.view.game.world; if (!w) return null; for (let i = 1; i < 26; i++) { const q = up ? y + i : y - i, id = w.get(Math.floor(x), Math.floor(q), Math.floor(z)); if (id > 0 && this.view.solid(id)) return up ? Math.floor(q) : Math.floor(q) + 1; } return null; }
  build() { while (!this.part()); }
  // (a stretch at a time, as the machines are)
  part() { if (this.ready) return true; if (!this.gen) this.gen = this._building(); if (!this.gen.next().done) return false; this.gen = null; return true; }
  *_building() {
    const o = this.pts[0], K = new Kit({ wear: 0.56, seed: hash1(this.id) % 90 }), B = new Kit({ wear: 0.4, seed: 7 }), X = 1 / U, loc = (p) => [(p[0] - o[0]) * X, (p[1] - o[1]) * X, (p[2] - o[2]) * X]; this.mx = new THREE.Matrix4().makeScale(U, U, U).setPosition(...o); this.parts = [];
    const P = this.pts.map(loc), W = 13.4, up = this.k === 'rail';
    if ((this.k === 'belt' || this.k === 'chute') && !this.hide) {
      let run = 0; for (let i = 0; i < P.length - 1; i++) {
        const a = P[i], b = P[i + 1], d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(...d), hl = Math.hypot(d[0], d[2]), ry = Math.atan2(d[0], d[2]), rx = -Math.atan2(d[1], hl), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]; K.push(...m, 0, 0, 0); K.pop(); const e = new THREE.Euler(rx, ry, 0, 'YXZ'), q = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromEuler(e)); K.push(...m, q.x, q.y, q.z); B.push(...m, q.x, q.y, q.z);
        if (this.k === 'belt') { for (const s of [-1, 1]) { K.box(s * (W / 2 + 0.9), -1.2, 0, 1.6, 4, L + 1.2, M.rust, { ch: 0.24 }); K.box(s * (W / 2 + 0.9), 1.0, 0, 1.2, 0.6, L, M.yellow, { ch: 0.1 }); } K.box(0, -2.6, 0, W, 0.8, L, M.iron2, { ch: 0 }); const n = Math.max(1, Math.round(L / 13)); for (let j = 0; j <= n; j++) { const z = (j / n - 0.5) * L; K.push(0, -1.3, z, 0, 0, Math.PI / 2); K.lathe([[W / 2, 1.1], [-W / 2, 1.1]], M.dull, { cap: true }); K.pop(); }
          B.quad([W / 2, 0, L / 2], [-W / 2, 0, L / 2], [-W / 2, 0, -L / 2], [W / 2, 0, -L / 2], M.belt, [-W / 2, -run - L, W / 2, -run - L, W / 2, -run, -W / 2, -run], [W, Math.round(L)]); }
        else { K.hexa([[-W / 2, -1, -L / 2], [W / 2, -1, -L / 2], [-W / 2, 0, -L / 2], [W / 2, 0, -L / 2], [-W / 2, -1, L / 2], [W / 2, -1, L / 2], [-W / 2, 0, L / 2], [W / 2, 0, L / 2]], M.dull, {}); for (const s of [-1, 1]) K.box(s * (W / 2 + 0.6), 2, 0, 1.2, 6, L + 1, M.rust, { ch: 0.2, r: [0, 0, s * -0.2] }); }
        K.pop(); B.pop(); run += L; yield;
      }
      if (this.k === 'belt') { // what it stands on (or, high over a floor, hangs from)
        const n = Math.max(1, Math.round(this.len / 2.6)); for (let j = 0; j <= n; j++) { const q = this.at(this.len * (j + 0.02) / (n + 0.04)); const f = this.floor(q.p.x, q.p.y - 0.3, q.p.z), p = loc([q.p.x, q.p.y, q.p.z]), rx = q.d.z, rz = -q.d.x; const up = this.view.grand && (f === null || q.p.y - f > 4) ? this.floor(q.p.x, q.p.y + 0.6, q.p.z, true) : null; if (up !== null && up - q.p.y < 6) { for (const s of [-1, 1]) K.rod([p[0] + rx * s * (W / 2 + 0.9), p[1] + 2, p[2] + rz * s * (W / 2 + 0.9)], [p[0] + rx * s * (W / 2 + 0.9), p[1] + (up - q.p.y) * X, p[2] + rz * s * (W / 2 + 0.9)], 0.6, M.rust2); K.box(p[0], p[1] - 3.4, p[2], W + 4, 1.4, 2, M.iron, { ch: 0.2, r: [0, Math.atan2(q.d.x, q.d.z), 0] }); continue; } if (f === null) continue; const h = q.p.y - f; if (h < 0.35 || h > 9) continue; for (const s of [-1, 1]) { const x = p[0] + rx * s * (W / 2 - 0.4), z = p[2] + rz * s * (W / 2 - 0.4); K.box(x, p[1] - 3 - (h * X - 3) / 2, z, 1.8, h * X - 3, 1.8, M.rust2, { ch: 0.2 }); K.box(x, p[1] - h * X + 0.6, z, 4, 1.2, 4, M.iron, { ch: 0.2 }); if (h > 1.6) K.rod([x, p[1] - 4, z], [p[0] - rx * s * (W / 2 - 0.4), p[1] - Math.min(h * X, 26), p[2] - rz * s * (W / 2 - 0.4)], 0.5, M.rust2); } if (j % 6 === 5) yield; } yield;
        for (const [i, s] of [[0, 1], [P.length - 1, -1]]) { const a = P[i], b = P[i + s], ry = Math.atan2(b[0] - a[0], b[2] - a[2]); K.push(...a, 0, ry, 0); K.push(0, -1.6, 0, 0, 0, Math.PI / 2); K.lathe([[W / 2 + 1.6, 1.9], [-W / 2 - 1.6, 1.9]], M.steel, { cap: true }); K.pop(); K.pop(); } }
    } else if (up) {
      for (let i = 0; i < P.length - 1; i++) { G.beam(K, P[i], P[i + 1], 4.4, i % 2 ? M.rust2 : M.rust); const d = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1], P[i + 1][2] - P[i][2]); if (i) K.box(...P[i], 5.4, 5.4, 5.4, M.iron, { ch: 0.8 }); void d; yield; }
      const n = Math.max(1, Math.round(this.len / 3.4)); for (let j = 0; j <= n; j++) { const q = this.at(this.len * j / n), c = this.floor(q.p.x, q.p.y + 0.4, q.p.z, true), p = loc([q.p.x, q.p.y, q.p.z]), h = c === null ? 0 : c - q.p.y; if (h > 0.3 && h < 16) { K.rod([p[0], p[1] + 2, p[2]], [p[0], p[1] + h * X, p[2]], 0.7, M.rust2); K.box(p[0], p[1] + 3, p[2], 6.4, 2, 6.4, M.iron, { ch: 0.4 }); } if (j % 6 === 5) yield; }
      // (straight up through the floors: a mast, with a ladder of teeth for what climbs it)
      for (let i = 0; i < P.length - 1; i++) { const a = P[i], b = P[i + 1], h = b[1] - a[1]; if (Math.hypot(b[0] - a[0], b[2] - a[2]) > Math.abs(h) * 0.3 || Math.abs(h) < 40) continue; const y0 = Math.min(a[1], b[1]), L = Math.abs(h); for (const s of [-1, 1]) K.box(a[0] + s * 5, y0 + L / 2, a[2] + 4, 1.6, L, 1.6, M.rust, { ch: 0.1 }); for (let y = 6; y < L; y += 12) { K.box(a[0], y0 + y, a[2] + 4, 9, 1, 1.4, M.iron2, { ch: 0 }); K.box(a[0], y0 + y + 6, a[2] + 2.6, 3, 1.6, 2, M.dull, { ch: 0.2 }); } yield; }
    } else if (this.k === 'pan' || this.k === 'lift' && this.view.grand && (this.view.sta.get(this.a) || {}).k !== 'hoist') {
      // two chains and what holds them; the pans themselves are drawn where they are (Lines)
      for (let i = 0; i < P.length - 1; i++) for (const s of [-1, 1]) { const d = [P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1], P[i + 1][2] - P[i][2]], h = Math.hypot(d[0], d[2]), ox = h > 1 ? d[2] / h * 7.4 * s : 7.4 * s, oz = h > 1 ? -d[0] / h * 7.4 * s : 0; G.beam(K, [P[i][0] + ox, P[i][1], P[i][2] + oz], [P[i + 1][0] + ox, P[i + 1][1], P[i + 1][2] + oz], 1.8, M.rust2); yield; } for (let i = 1; i < P.length - 1; i++) { const a = P[i - 1], b = P[i], c = P[i + 1], ry = Math.atan2((Math.abs(b[0] - a[0]) + Math.abs(b[2] - a[2]) > 1 ? b[0] - a[0] : c[0] - b[0]), (Math.abs(b[0] - a[0]) + Math.abs(b[2] - a[2]) > 1 ? b[2] - a[2] : c[2] - b[2])); for (const s of [-1, 1]) { K.push(...b, 0, ry, 0); K.push(s * 7.4, 0, 0, 0, Math.PI / 2, 0); G.gear(K, 4.4, 10, 1.4, M.dull); K.pop(); K.pop(); } yield; }
    } else if (this.k === 'tube') {
      for (let i = 0; i < P.length - 1; i++) { const L = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1], P[i + 1][2] - P[i][2]), n = Math.max(1, Math.round(L / 22)); for (let j = 0; j <= n; j++) { const t = j / n, a = P[i].map((v, k) => lerp(v, P[i + 1][k], clamp(t - 0.6 / L))), b = P[i].map((v, k) => lerp(v, P[i + 1][k], clamp(t + 0.6 / L))); K.push(...a, ...turnTo(P[i], P[i + 1])); G.hoop(K, 0, Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), 6.2, 5.3, M.brass, 8); K.pop(); if (j % 6 === 5) yield; } B.rod(P[i], P[i + 1], 5.4, M.glass, { cap: false }); yield; }
      const n = Math.max(1, Math.round(this.len / 5)); for (let j = 0; j <= n; j++) { const q = this.at(this.len * j / n), c = this.floor(q.p.x, q.p.y + 0.5, q.p.z, true), p = loc([q.p.x, q.p.y, q.p.z]); if (c !== null && c - q.p.y < 12) K.rod([p[0], p[1] + 5, p[2]], [p[0], p[1] + (c - q.p.y) * X, p[2]], 0.5, M.rust2); }
    }
    yield; const kg = K.build(), bg = B.build(); if (kg) this.parts.push({ geo: kg, e: this }); if (bg && this.k === 'tube') { this.gm = new THREE.MeshBasicMaterial({ color: 0x8fb0a8, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide }); this.gl = new THREE.Mesh(bg, this.gm); this.gl.renderOrder = 3; this.gl.applyMatrix4(this.mx); this.view.group.add(this.gl); } else if (bg) this.parts.push({ geo: bg, e: this, run: 1 }); this.ready = true; this.light();
  }
  light() { const w = this.view.game.world; if (!w) return; let s = 0, b = 0; const n = 5; for (let i = 0; i < n; i++) { const q = this.at(this.len * (i + 0.5) / n); const L = w.lightAt(q.p.x, q.p.y + (this.k === 'rail' ? -0.8 : 0.6), q.p.z); s += L[0]; b += L[1]; } const h = this.view.hall, m = this.at(this.len * 0.5).p; let g = 0; if (h) for (let i = 0; i < n; i++) { const q = this.at(this.len * (i + 0.5) / n).p; g += h.at(q.x, q.y + 0.2, q.z) / n; } this.L = this.view.lit(s / n, b / n, m.x, m.z, g); this.fresh = true; if (this.gm) this.gm.color.setHex(0x8fb0a8).multiplyScalar(clamp(0.16 + this.L[0], 0.2, 1)); }
  step(dt, seen) { if (this.k !== 'belt' && this.k !== 'pan') return; const go = (this.view.cutAt[this.id] === undefined ? this.view.speed : 0) * (this.view.sp[this.id] ?? 1); if (go) this.tread = (this.tread + this.v * dt * go / U) % 3200; if (seen) this.fresh = true; }
  dispose() { for (const p of this.parts || []) if (p.geo) p.geo.dispose(); if (this.gl) { this.gl.geometry.dispose(); this.gm.dispose(); if (this.gl.parent) this.gl.parent.remove(this.gl); } }
}
const turnTo = (a, b) => { const e = new THREE.Euler().setFromQuaternion(Q1.setFromUnitVectors(UP, V1.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize())); return [e.x, e.y, e.z]; };
// all of what carries, and what runs on it, in one draw: every belt and rail, forty trolleys, a dozen capsules
class Lines {
  // (made a set at a time - more() until it says so - and to be seen when it is all there)
  constructor(view) { this.view = view; this.sets = []; this.gen = this._making(); }
  more() { return this.gen.next().done; }
  *_making() {
    const view = this.view, TROL = this.TROL = view.grand ? 116 : 40, CAPS = this.CAPS = view.grand ? 34 : 12, PANS = this.PANS = view.grand ? 90 : 0; const K = new Kit({ wear: 0.5, seed: 11 }), C = new Kit({ wear: 0.3, seed: 12 }); K.box(0, 2.2, 0, 5.6, 3.4, 9, M.iron, { ch: 0.5 }); for (const s of [-1, 1]) for (const z of [-3, 3]) { K.push(s * 2.9, 1.4, z, 0, 0, Math.PI / 2); K.lathe([[0.6, 1.6], [-0.6, 1.6]], M.steel, { cap: true }); K.pop(); } K.rod([0, 1, 0], [0, -4, 0], 1, M.dull); for (let i = 0; i < 2; i++) K.ring(0, -5 - i * 2.2, 0, 0.9, 0.36, M.steel, { r: [Math.PI / 2, i * 1.57, 0], seg: 4 }); K.tube([[0, -8.4, 0], [0, -9.8, 1.4], [0, -11.8, 1.8], [0, -13.2, 0.6], [0, -13, -1.2]], 0.62, M.steel, { seg: 5 });
    for (const y of [-6.2, 6.2]) C.lathe([[y + 1, 4.7], [y - 1, 4.7]], M.brass, { cap: true }); for (const s of [-1, 1]) { C.rod([s * 4.2, -6, 0], [s * 4.2, 6, 0], 0.4, M.dull); C.rod([0, -6, s * 4.2], [0, 6, s * 4.2], 0.4, M.dull); }
    const kg = K.build(), cg = C.build(), P = this.P = []; const far = view.grand; if (!far) for (const e of view.ed.values()) P.push(...(e.parts || [])); this.t0 = P.length; for (let i = 0; i < TROL; i++) P.push({ geo: kg }); this.c0 = P.length; for (let i = 0; i < CAPS; i++) P.push({ geo: cg }); this.p0 = P.length; let pg = null; if (PANS) { const Q = new Kit({ wear: 0.6, seed: 13 }); Q.box(0, -0.6, 0, 11.6, 1, 11, M.old, { ch: 0.2 }); for (const s of [-1, 1]) { Q.box(0, 1, s * 5.4, 11.6, 3.2, 0.7, M.old, { ch: 0.1 }); Q.box(s * 5.8, 1, 0, 0.7, 3.2, 10.6, M.old, { ch: 0.1 }); Q.rod([s * 5.8, 2, 0], [s * 7.2, 2, 0], 0.8, M.dull); } Q.box(0, 0.05, 0, 10.4, 0.2, 9.8, M.iron2, { ch: 0 }); pg = Q.build(); for (let i = 0; i < PANS; i++) P.push({ geo: pg }); } yield; this.B = new Baked(P, { lit: true, at: view.mid.toArray() }); for (let i = this.t0; i < P.length; i++) this.B.none(i); yield;
    if (far) { const S = new Map(); for (const e of view.ed.values()) { if (!e.parts || !e.parts.length) continue; const c = e.sph.center, k = e.sph.radius > 22 ? 'long' + e.id : [Math.floor((c.y - view.y0 + 12) / 12), Math.floor((c.x - view.box.min.x) / 34), Math.floor((c.z - view.box.min.z) / 34)].join(); if (!S.has(k)) S.set(k, []); S.get(k).push(e); } for (const E of S.values()) { const Q = []; for (const e of E) for (const p of e.parts) Q.push({ geo: p.geo, e, run: p.run }); const b = new THREE.Box3(); for (const e of E) for (const p of e.pts) b.expandByPoint(V1.set(...p)); const sph = b.expandByScalar(1).getBoundingSphere(new THREE.Sphere()); this.sets.push({ E, Q: Q.map((q) => ({ e: q.e, run: q.run })), sph, B: new Baked(Q, { lit: true, at: sph.center.toArray() }) }); for (const e of E) { for (const p of e.parts) p.geo.dispose(); e.parts = []; } yield; } }
    this.B.add(view.group); for (const q of this.sets) q.B.add(view.group);
    for (const p of P) { if (p.e) p.geo.dispose(); p.geo = null; } kg.dispose(); for (const e of view.ed.values()) e.fresh = true; cg.dispose(); if (pg) pg.dispose(); this.np = this.wp = 0; this.m = new THREE.Matrix4(); this.s = new THREE.Vector3(U, U, U); this.q = new THREE.Quaternion(); this.nt = this.nc = this.wt = this.wc = 0;
  }
  begin() { this.nt = this.nc = this.np = 0; }
  pan(p, ry, L) { if (this.np >= this.PANS) return; this.q.setFromEuler(E1.set(0, ry, 0)); this.B.put(this.p0 + this.np++, this.m.compose(p, this.q, this.s), L[0], 0, L[1]); }
  trolley(p, rx, ry, rz, L) { if (this.nt >= this.TROL) return; this.q.setFromEuler(E1.set(rx, ry, rz)); this.B.put(this.t0 + this.nt++, this.m.compose(p, this.q, this.s), L[0], 0, L[1]); }
  capsule(p, d, L) { if (this.nc >= this.CAPS) return; this.q.setFromUnitVectors(UP, d); this.B.put(this.c0 + this.nc++, this.m.compose(p, this.q, this.s), L[0], 0, L[1]); }
  end() { for (let i = this.nt; i < this.wt; i++) this.B.none(this.t0 + i); for (let i = this.nc; i < this.wc; i++) this.B.none(this.c0 + i); for (let i = this.np; i < this.wp; i++) this.B.none(this.p0 + i); this.wt = this.nt; this.wc = this.nc; this.wp = this.np; for (let i = 0; i < this.t0; i++) { const e = this.P[i].e; if (e.fresh) this.B.put(i, e.mx, e.L[0], this.P[i].run ? e.tread : 0, e.L[1]); } for (let i = 0; i < this.t0; i++) this.P[i].e.fresh = false;
    for (const s of this.sets) { let on = false, any = false; for (const e of s.E) { if (e.seen) on = true; if (e.fresh) any = true; } for (const m of s.B.meshes) m.visible = on; if (!on) continue; const d = Math.max(0, s.sph.center.distanceTo(this.view.cam) - s.sph.radius); s.B.grade(d > 34 ? 3 : d > 20 ? 2 : d > 11 ? 1 : 0); if (any) { for (let i = 0; i < s.Q.length; i++) { const { e, run } = s.Q[i]; if (e.fresh) s.B.put(i, e.mx, e.L[0], run ? e.tread : 0, e.L[1]); } for (const e of s.E) e.fresh = false; } }
  }
  dispose() { if (this.B) this.B.dispose(); for (const s of this.sets) s.B.dispose(); }
}

// ================================================================================================ the plant
export class PlantView {
  constructor(game, m) {
    this.game = game; this.key = m.key; this.name = m.name; this.group = new Backstage(); this.group.name = 'plant'; if (game.scene) game.scene.add(this.group); this.tok = new Map(); this.sta = new Map(); this.ed = new Map(); this.run = m.run ? 1 : 0; this.speed = this.run; this.frame = 0; this.dt = 0.016; this.shake = 0; this.t = 0; this.heat = []; this.air = { k: 0 }; this.warned = new Set(); this.cutAt = m.cut || {}; this.sp = m.sp || {}; this.byAid = new Map(); this.stops = []; this.lt = 0; this.hum = game.audio ? new Hum(game.audio) : null;
    const L = this.lay = m.lay; this.grand = L.name === 'grand'; const [deep, tall] = this.grand ? [14, 44] : [7, 22]; for (const s of L.st) this.sta.set(s.id, new Station(this, s)); for (const e of L.ed) this.ed.set(e.id, new Edge(this, e)); this.box = new THREE.Box3(new THREE.Vector3(Math.min(L.box[0], L.box[3]), L.box[1] - deep, Math.min(L.box[2], L.box[5])), new THREE.Vector3(Math.max(L.box[0], L.box[3]), L.box[1] + tall, Math.max(L.box[2], L.box[5]))); this.y0 = L.box[1]; this.mid = this.box.getCenter(new THREE.Vector3());
    for (const [k, d] of Object.entries(m.st || {})) { const s = this.sta.get(k); if (s) s.state(d); } for (const [d, at] of m.toks || []) this._add(d, at); for (const [k, r] of m.runs || []) { const s = this.sta.get(k); if (s) s.begin({ ...r }); } this._front(); this._extras(L);
    this.queue = null; this.hm = null;
  }
  _front() { // (which way the public side is: the works begin behind the wall the weighbridge stands before)
    const s = this.sta.get('scale') || this.sta.get('scaleA'); this.inside = (x, z) => { if (!s) return 1; const d = s.dir([0, 0, 1]), a = (x - s.p[0]) * d.x + (z - s.p[2]) * d.z; return a > 2.0 ? 1 : 0; };
  }
  // what is in the hall and belongs to no machine: light in the haze, what drifts in it, the posts with the buttons
  _extras(L) {
    const b = this.box, G_ = this.grand, lo = [b.min.x + 2, this.y0 - (G_ ? 11 : 4), b.min.z + 2], hi = [b.max.x - 2, this.y0 + (G_ ? 34 : 15), b.max.z - 2]; this.emb = FX.embers(lo, hi, G_ ? 620 : 210); this.group.add(this.emb); this.hall = new Hall(this);
    this.post = new Rig({ wear: 0.4, seed: 5 }); this.btn = []; const O = this.mid; for (const [x, y, z, f] of L.stops || []) {
      const q = this.post.node(null, '', [(x - O.x) / U, (y - O.y) / U, (z - O.z) / U], (K) => { K.box(0, 1, 0, 8, 2, 8, M.iron, { ch: 0.4 }); K.lathe([[14, 1.8], [2, 2.2]], M.yellow, { sides: 8 }); K.box(0, 15.6, 0, 6.6, 5.4, 4.8, M.yellow, { ch: 0.6 }); K.disc(0, 15.8, -2.6, 2.2, M.black, { th: 0.5 }); K.box(0, 10, -2.4, 3.6, 2.4, 0.4, M.haz, { ch: 0 }); }, { r: [0, -f * Math.PI / 2, 0] });
      this.btn.push(this.post.lamp('red', q, [0, 15.8, -3.2], (K) => { K.lathe([[0.4, 1.9], [-1.2, 1.7]], M.glow('#ff2a14'), { cap: true }); }, { r: [Math.PI / 2, 0, 0] }));
    }
    this.group.add(this.post.root); this.post.place(O.x, O.y, O.z, 0); if (this.btn.length) this.post.bake(this.group); this.post.setLight(0.7, 1);
  }

  // ---- small things
  // (in the works the lamps give it, and what is in the air by itself is little: hall.js)
  lit(s, b, x, z, q = 0) { const env = this.game.env, day = env ? env.daylight : 1, inn = x !== undefined && this.hall && this.hall.has(x, z), sky = Math.pow(s / 15, 1.6) * (0.12 + day * 0.98) * (inn ? DIRT : 1), blk0 = Math.pow(b / 15, 1.5), blk = inn ? this.hall.left(blk0) + 0.7 * q + 0.06 : blk0, torch = blk > 0.05 ? clamp(blk / (blk + sky * 1.3 + 0.05)) : 0; return [clamp(Math.max(sky * 1.1, blk * 1.0), inn ? 0.13 : 0.2, 1.15), Math.max(torch, inn ? 0.6 : 0.35)]; }
  solid(id) { const t = this.sol || (this.sol = new Map()); let v = t.get(id); if (v === undefined) { const b = this.game.reg.blocks[id]; v = !!(b && b.solid && !String(b.name).startsWith('plant_')); t.set(id, v); } return v; }
  // is there a way through the floors, from the eye to any of it?  (asked of each a few times a second; once it has been seen it goes on being for a moment)
  open(q, c) {
    if (!this.grand || !this.hall.thru || this.far > 0.5) return true; const n = this.frame + (q.ask ?? (q.ask = Math.floor(Math.random() * 7))); if (q.was_ !== undefined && n % 7) return q.was_; if (!q.eyes) { const L = q.eyes = []; if (q.pts) { const O = {}, m = Math.max(2, Math.min(18, Math.ceil(q.len / 3))); for (let i = 0; i <= m; i++) { q.at(q.len * i / m, O); L.push(O.p.x, O.p.y, O.p.z); } } else if (q.vol) { const a = q.vol.min, b = q.vol.max, X = (k) => a.x + (b.x - a.x) * k, Y = (k) => Math.max(q.p[1] + 0.5, a.y + (b.y - a.y) * k), Z = (k) => a.z + (b.z - a.z) * k; for (const y of [0.1, 0.92]) for (const x of [0.1, 0.9]) for (const z of [0.1, 0.9]) L.push(X(x), Y(y), Z(z)); L.push(X(0.5), Y(0.5), Z(0.5)); } else { const p = q.sph.center, r = Math.min(9, q.sph.radius * 0.66), y0 = Math.max(p.y - r, q.p[1] + 0.6); for (const [a, b, d] of [[0, 0, 0], [0, 1, 0], [1, 0.4, 0], [-1, 0.4, 0], [0, 0.4, 1], [0, 0.4, -1], [0.7, -1, 0.7], [-0.7, -1, -0.7]]) L.push(p.x + a * r, Math.max(y0, p.y + b * r), p.z + d * r); } }
    const v = this.hall.sees(q.eyes, c); if (v) q.till = this.t + 0.5; return (q.was_ = v || this.t < (q.till || 0));
  }
  unlit() { HOT.uMist.value = HOT.uAbove.value = HOT.uHotV.value = 0; if (this.lit_) { this.lit_.uFireN.value = 0; if (this.lit_.uFireV) this.lit_.uFireV.value = 0; if (this.lit_.uMist) this.lit_.uMist.value = 0; this.lit_ = null; } }
  hot(v, k) { this.heat.push([v.x, v.y, v.z, k]); }
  fail(w, e) { const k = w + (e && e.message); if (this.warned.has(k)) return; this.warned.add(k); console.error('plant: ' + w, e); }
  // how somebody is: what the server's snapshots say, if they are in this browser's world; who is watching them, what is ahead of them, who is behind
  state(T, o = {}, s = null) {
    const st = T.s || (T.s = {}), e = T.d.aid && this.game.entities && this.game.entities.map.get(T.d.aid), L = e && e.last, c = this.cam, g = T.obj.g.position; st.on = o.on ?? (L ? !L.uncon : T.d.on !== 0 && !!T.d.on); st.expr = o.expr || (L && L.expr ? L.expr : st.on ? [T.d.nerve > 0.6 ? 'worried' : 'scared', 0.5 + 0.4 * (o.fear ?? 0.5)] : ['neutral', 0]); if (!o.expr && (o.fear ?? 0) >= 1 && st.on) st.expr = [(this.frame >> 6) % 3 ? 'scream' : 'scared', 1]; st.talk = o.talk || !!(e && this.game.entities.speech && this.game.entities.speech.has(T.d.aid)); st.fear = o.fear ?? 0.5; st.glitch = L && L.ad ? L.ad.g : 0; st.weak = o.weak ?? 1; st.anim = o.anim;
    st.look = o.look ? [o.look.x ?? o.look[0], o.look.y ?? o.look[1], o.look.z ?? o.look[2]] : null; st.stare = o.stare || null; st.still = !this.run; if (c) { const q = st.cam_ || (st.cam_ = [0, 0, 0]); q[0] = c.x; q[1] = c.y - 0.12; q[2] = c.z; st.cam = q; st.camd = Math.hypot(c.x - g.x, c.y - g.y, c.z - g.z); } else { st.cam = null; st.camd = 99; }
    if (s) { st.near = o.near ?? 1; st.next = o.next || (st.nx = [s.p[0], s.p[1] + 1.8, s.p[2]]); st.prev = o.prev || null; } else { st.near = o.near || 0; st.next = o.next || null; st.prev = o.prev || null; } st.far = T.dist > 28; return st;
  }
  // how whatever carries it speeds up, from where the ring was: [ahead, to its right]
  shove(T, w, yaw) { const dt = Math.max(this.dt, 1e-3), R = T.rv || (T.rv = { p: w.clone(), v: new THREE.Vector3(), a: [0, 0], f: -9 }), out = R.a; if (this.frame - R.f > 6 || R.p.distanceTo(w) > 0.6) { R.p.copy(w); R.v.set(0, 0, 0); R.f = this.frame; out[0] = out[1] = 0; return out; } R.f = this.frame; const vx = (w.x - R.p.x) / dt, vz = (w.z - R.p.z) / dt, k = Math.min(1, dt * 18), nx = R.v.x + (vx - R.v.x) * k, nz = R.v.z + (vz - R.v.z) * k, ax = clamp((nx - R.v.x) / dt, -9, 9), az = clamp((nz - R.v.z) / dt, -9, 9), s = Math.sin(yaw), c = Math.cos(yaw); R.v.set(nx, 0, nz); R.p.copy(w); out[0] = -ax * s - az * c; out[1] = ax * c - az * s; return out; }
  // something is heard, by everybody it is near enough to
  loud(p, k, by) { if (this.t - (this.ld || -9) < 0.12) return; this.ld = this.t; const P = [p[0], p[1] + 1.4, p[2]]; for (const T of this.tok.values()) { if (!T.obj || !T.obj.g.visible) continue; const g = T.obj.g.position, d = Math.hypot(g.x - P[0], g.y - P[1], g.z - P[2]); if (d > 11 || by && T.at[0] === 's' && T.at[1] === by.id && d < 2.4) continue; T.obj.startle(P, k * (1 - d / 12)); } }

  // ---- what the server says
  _add(d, at) { let T = this.tok.get(d.id); if (!T) { T = { d, at, s0: 0, x: 0, sv: 0, vv: 1, age: 0, born: this.t, obj: null, dist: 99, by: null, yaw: null }; this.tok.set(d.id, T); } else T.d = d; if (d.aid) this.byAid.set(d.aid, T); this._at(T, at);
    // (what a machine has just taken off somebody is there at once, or for a moment it would be nowhere)
    const s = at && at[0] === 's' && at[2] === 'held' && this.sta.get(at[1]); if (s && s.ready && s.near_ && !T.obj) try { T.obj = new Cargo(d); T.obj.g.visible = false; this.group.add(T.obj.g); T.lt = 0; const by = s.runs[0] && this.tok.get(s.runs[0].c); if (by && by.L) { T.L = [...by.L]; T.obj.setLight(...T.L); } } catch (e) { this.fail('cargo ' + d.k, e); T.obj = null; } }
  _at(T, at) { const was = T.at; for (const e of this.ed.values()) { const i = e.on.indexOf(T); if (i >= 0) { e.on.splice(i, 1); T.by = e.id; } } T.at = at; T.since = this.t; if (at && at[0] === 'e') { const e = this.ed.get(at[1]); if (e) { e.on.push(T); T.sv = at[2]; if (!was || was[0] !== 'e' || was[1] !== at[1] || Math.abs(T.x - at[2]) > 2) T.x = at[2]; T.vv = 1; } } else if (at && at[0] === 's') T.obj && T.obj.fx && (T.obj.fx.uScan.value.set(0, 0, 0, 0)); if (at && at[0] !== 's' && T.obj) T.obj.clearFx(); T.hid = false; }
  onEv(list) {
    for (const ev of list) {
      const [k, a, b] = ev; try {
        if (k === 'add') this._add(a, b); else if (k === 'del') { const T = this.tok.get(a); if (T) { this._drop(T, b); } } else if (k === 'at') { const T = this.tok.get(a); if (T) this._at(T, b); } else if (k === 'ch') { const T = this.tok.get(a.id); if (T) { T.d = a; if (a.aid) this.byAid.set(a.aid, T); if (T.obj && T.obj.set(a)) { T.obj.setLight(...(T.L || [1, 0])); T.obj.o.at = -9; } } else this._add(a, ['x']); }
        else if (k === 'run') { const s = this.sta.get(a); if (s) s.begin({ ...b }); } else if (k === 'end') { const s = this.sta.get(a); if (s) s.end(b); } else if (k === 'st') { const s = this.sta.get(a); if (s) s.state(b); } else if (k === 'pw') { this.run = a ? 1 : 0; play(this.game.audio, a ? 'startall' : 'stopall', clamp(1.1 - this.far / 60)); if (!a) this.shake = 0.5; } else if (k === 'cut') this.cutAt = a || {}; else if (k === 'sp') this.sp = a || {}; else if (k === 'cue') { const s = this.sta.get(a); if (s) s.recue(b); } else if (k === 'cue2') { const s = this.sta.get(a); if (s) { s.asked[b] = this.t + (ev[3] || 4); if (s.def.asked) s.def.asked(s, b); } } else if (k === 'jolt') { const T = this.tok.get(a); if (T && T.obj) T.obj.jolt(b || 1); } if (k === 'pw') for (const T of this.tok.values()) if (T.obj && T.obj.act) { T.obj.act.a.len = Math.min(T.obj.act.a.len, T.obj.act.a.t + 0.3 + Math.random() * 1.4); T.obj.jolt(a ? 0.35 : 0.15); }
      } catch (e) { this.fail('event ' + k, e); }
    }
  }
  // (r: how far each run is, as the works has it: ours is brought to that, a little at a time)
  onMv(l, runs) { for (const [k, c, t] of runs || []) { const s = this.sta.get(k), r = s && s.runs.find((q) => q.c === c); if (r) { r.sv = t; const d = t + 0.06 - r.t; r.off = Math.abs(d) > 1.5 ? 0 : d; if (Math.abs(d) > 1.5) r.t = t; } } for (const [id, s] of l) { const T = this.tok.get(id); if (!T || T.at[0] !== 'e') continue; T.vv = s > T.sv + 0.004 ? 1 : 0; T.sv = s; T.svt = 0; } }
  _drop(T, how) { this.tok.delete(T.d.id); if (T.d.aid && this.byAid.get(T.d.aid) === T) this.byAid.delete(T.d.aid); for (const e of this.ed.values()) { const i = e.on.indexOf(T); if (i >= 0) e.on.splice(i, 1); } if (T.raw) { T.raw.free(); T.raw = null; } if (T.obj) { T.obj.free(); T.obj = null; } void how; }

  // where somebody is: [x, y, z (their feet), how tall, how wide], or null
  where(aid) { const T = this.byAid.get(aid); if (!T || !T.obj) return null; const g = T.obj.g.position; return [g.x, g.y, g.z, T.obj.h, T.obj.big ? 0.42 : T.d.k === 'cube' ? (T.d.sz || 0.5) * 0.62 : 0.3, T.obj.g.visible]; }
  // what is on a belt, a rail, a lift
  on(id) { const e = this.ed.get(id); return e ? e.on.filter((T) => T.obj) : []; }
  // what stands in a cell, for the crosshair
  label(x, y, z) { let best = null, bd = 1e9; for (const s of this.sta.values()) { if (!s.sph) continue; const d = Math.hypot(s.p[0] - x, s.p[2] - z) - (s.sph.radius > 6 ? 1.2 : 0); if (y > s.p[1] - 1.5 && y < s.p[1] + s.sph.radius * 2 && d < bd && d < Math.max(2, s.sph.radius)) { bd = d; best = s; } } return best; }
  // what lies on a belt where one points (a hand goes to the nearest of it: manager.py under_hand)
  lies(p, r = 0.95) { let b = null; for (const T of this.tok.values()) { if (T.at[0] !== 'e' || !T.obj || !T.obj.g.visible || T.ring) continue; const g = T.obj.g.position, d = Math.hypot(g.x - p[0], (g.y - p[1]) * 0.6, g.z - p[2]); if (d < r) { r = d; b = T; } } return b && { name: b.d.nm || '', who: !!b.d.aid, k: b.d.k }; }
  // a belt takes whoever stands on it with it
  carry(pos) { if (!this.run) return null; for (const e of this.ed.values()) { if (e.k !== 'belt' || e.v === 0 || this.cutAt[e.id] !== undefined) continue; const S = e.sph; if (Math.hypot(S.center.x - pos[0], S.center.y - pos[1], S.center.z - pos[2]) > S.radius) continue; for (let i = 0; i < e.pts.length - 1; i++) { const a = e.pts[i], b = e.pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L2 = dx * dx + dz * dz; if (L2 < 0.01) continue; const t = ((pos[0] - a[0]) * dx + (pos[2] - a[2]) * dz) / L2; if (t < 0 || t > 1) continue; const px = a[0] + dx * t, pz = a[2] + dz * t; if (Math.hypot(px - pos[0], pz - pos[2]) < 0.56 && Math.abs(a[1] + dy * t - pos[1]) < 0.4) { const L = Math.sqrt(L2); const w = e.v * (this.sp[e.id] ?? 1); return [dx / L * w, dz / L * w]; } } } return null; }

  // ---- every frame
  update(dt) {
    const g = this.game, cam = g.admin && g.admin.camOn ? g.admin.camera : g.camera; if (!cam) return; const c = this.cam = cam.position, t0 = performance.now(); this.t += dt; this.dt = dt; this.frame++; FX.TIME.value = this.t; this.far = this.box.distanceToPoint(c); this.heat.length = 0;
    if (this.far > SEE) { this.group.visible = false; if (this.hum) this.hum.set(0); this.air.k = 0; this.unlit(); this.hall.update(dt, false); return; } this.group.visible = true; this.speed += (this.run - this.speed) * (1 - Math.exp(-dt * (this.run ? 1.4 : 2.2))); if (this.speed < 0.003) this.speed = 0;
    cam.updateMatrixWorld(); PM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); FR.setFromProjectionMatrix(PM); const px = (g.renderer ? g.renderer.domElement.height : 720) * 0.5 * cam.projectionMatrix.elements[5]; const inHall = this.box.containsPoint(c), work = inHall && this.inside(c.x, c.z);
    // (built as it comes near, a few milliseconds a frame, the nearest first)
    if (!this.queue || this.queue.length) { if (!this.queue || this.frame % 30 === 0) { this.queue = [...this.sta.values(), ...this.ed.values()].filter((q) => !q.ready); for (const q of this.queue) { const p = q.sph ? q.sph.center : V1.set(...q.p); q._d = q.gen ? -1 : p.distanceTo(c); } this.queue.sort((a, b) => a._d - b._d); }
      // (from the street there is time enough until one is at the door: a little at a time, and by turns with what lies on the belts.  As much as fits into a picture beside
      // the rest of it; and where pictures are slow to come, as large a part of the time as where they are not: it is all there as soon)
      const two = this.busy && !inHall && this.queue.length > 0, theirs = two && this.frame % 3 === 0; this.wait = two && !theirs; const real = Math.min(250, t0 - (this.then || t0)), rest = 15 - ((g.entities && g.entities.took) || 15) + (this.bms || 0);
      const room = inHall ? clamp(real * 0.5, 14, 40) : Math.max(clamp(real * 0.3, this.far > 6 ? 5 : 7, 24), Math.min(12, rest));
      while (!theirs && this.queue.length && performance.now() - t0 < room) { const q = this.queue[0]; let there = true; try { there = q.ready || q.part(); } catch (e) { this.fail('building ' + q.id, e); q.ready = true; } if (there) this.queue.shift(); } this.bms = (this.bms || 0) + (performance.now() - t0 - (this.bms || 0)) * 0.1; } else this.wait = false; this.then = t0;
    // light, a few of them at a time
    this.lt += dt; if (this.lt > 0.25) { this.lt = 0; this.li = ((this.li || 0) + 1) % 8; let i = 0; for (const s of this.sta.values()) if (s.ready && i++ % 8 === this.li) s.light(); i = 0; for (const e of this.ed.values()) if (e.ready && i++ % 8 === this.li) e.light(); }
    if (!this.lines && this.queue && !this.queue.length) { const N = this.liner || (this.liner = new Lines(this)), t1 = performance.now(); let there; while (!(there = N.more()) && performance.now() - t1 < 5); if (there) { this.lines = N; this.liner = null; } } if (this.lines) this.lines.begin();
    // the machines (behind.js: one with a wall before it is no more to be seen than one behind one's back)
    const walls = g.behind && !(g.settings && g.settings.graphics && g.settings.graphics.sun_shadows) ? g.behind : null;
    for (const s of this.sta.values()) { if (!s.ready) { s.step(dt, false); continue; } s.d = Math.max(0, s.sph.center.distanceTo(c) - s.sph.radius * 0.6); s.near_ = s.d < NEAR; const seen = FR.intersectsSphere(s.sph) && (this.far < 1 && s.d < (this.grand ? FAR.grand : 999) || s.d < FAR.big) && this.open(s, c) && !(walls && walls.ball(s, s.sph.center, s.sph.radius, s.d)); if (this.grand && seen && s.R && s.R.baked) s.R.baked.grade(s.d > 38 ? 3 : s.d > 22 ? 2 : s.d > 13 ? 1 : 0); if (seen && s.d > 34) { s.skip += dt; if (s.skip < 0.05) { s.keep = true; for (const r of s.runs) { const T = s.tok(r); if (T) T.held = this.frame; } for (const T of this.tok.values()) if (T.at[0] !== 'e' && T.at[1] === s.id && T.held === this.frame - 1) { T.held = this.frame; if (T.ring && this.lines && T.obj && T.obj.g.visible) { V1.copy(T.ring); V1.y += NECK; this.lines.trolley(V1, 0, T.ryaw, 0, T.L || DIM); } } continue; } const d2 = s.skip; s.skip = 0; this.dt = d2; s.step(d2, true); this.dt = dt; } else s.step(dt, seen); s.seen = seen; if (s.fxs.length && this.frame % 12 === 0) for (const f of s.fxs) if (f.material && f.material.uniforms && f.material.uniforms.uPx) f.material.uniforms.uPx.value = px; }
    this.emb.material.uniforms.uPx.value = px; for (const e of this.ed.values()) { e.seen = e.ready && FR.intersectsSphere(e.sph) && this.open(e, c); if (e.gl) e.gl.visible = e.seen; e.step(dt, e.seen); }
    this._cargo(dt, c); if (this.btn.length) { for (const b of this.btn) b.scale.y = this.run ? 1 : 0.5; this.post.lit('red', this.run ? 0.75 : 0.4 + 0.6 * Math.abs(Math.sin(this.t * 5))); this.post.step(dt); this.post.sync(); }
    this.hall.update(dt, this.far < 24);
    // the heat of it, on everybody
    for (const h of HEAT) this.heat.push(h); const H = litBy(this.heat, c, dt, this.grand ? 6 : 3); HOT.uHotV.value = this.grand && this.far < 1 ? 1.2 : 0;
    const sh = g.world && g.world.materials && g.world.materials.shared; if (sh && sh.uFire && this.far < 24) { let n = 0; for (let i = 0; i < H.length; i++) if (H[i].w > 0.03 && n < sh.uFire.value.length) sh.uFire.value[n++].copy(H[i]); sh.uFireN.value = n; if (sh.uFireV) sh.uFireV.value = this.grand ? 1.2 : 0; sh.uFireLo.value.copy(this.box.min).addScalar(0.6); sh.uFireHi.value.copy(this.box.max).addScalar(-0.6); this.lit_ = sh; } else this.unlit();
    // its air: brown, and thick, and lit from below
    const ak = work ? 1 : 0; this.air.k += (ak - this.air.k) * (1 - Math.exp(-dt * 1.4)); if (this.air.k < 0.004) this.air.k = 0; let h1 = 0, h2 = 0; for (const q of H) { if (q.w > h1) { h2 = h1; h1 = q.w; } else if (q.w > h2) h2 = q.w; } const glow = Math.min(1, (h1 + h2) * 0.12); this.air.col = this.air.col || new THREE.Color(); this.air.col.setRGB(0.15 + glow * 0.27, 0.08 + glow * 0.115, 0.036 + glow * 0.024); const lens = this.lens ?? 1; this.air.haze = 0.026 * lens; this.air.near = 7 / lens; this.air.far = 62 / Math.max(0.4, lens); this.emb.material.uniforms.uK.value = 0.25 + this.air.k * 0.75; HOT.uMist.value = this.air.k * 0.034 * lens; HOT.uAbove.value = this.air.k; if (sh && sh.uMist) sh.uMist.value = HOT.uMist.value;
    if (this.hum) this.hum.set(this.speed * clamp(1 - this.far / 24) * (work ? 1 : 0.4)); if (this.shake > 0.004) { const P = g.player; if (P && inHall) { P.camKick = (P.camKick || 0) + (Math.random() - 0.5) * 0.022 * this.shake; P.camKickYaw = (P.camKickYaw || 0) + (Math.random() - 0.5) * 0.018 * this.shake; } this.shake *= Math.exp(-dt * 5.5); } else this.shake = 0;
  }
  // everything on the belts, hooks and shelves, and whatever no machine has hold of
  _cargo(dt, c) {
    let made = 0, spent = this.wait ? BIT + 1 : 0; const O = this._o || (this._o = {}), N = this.lines;
    for (const T of this.tok.values()) {
      const at = T.at || ['x'], e = at[0] === 'e' ? this.ed.get(at[1]) : null; T.age += dt;
      if (e) { const go = this.speed * (this.sp[e.id] ?? 1) * (this.cutAt[e.id] !== undefined && T.x > this.cutAt[e.id] ? 0 : 1); T.svt = (T.svt || 0) + dt; const est = Math.min(e.len, T.sv + (T.vv ? e.v * Math.min(T.svt, 0.4) * go : 0)); T.x += (T.vv ? e.v * dt * go : 0); T.x += (est - T.x) * Math.min(1, dt * 4); T.x = clamp(T.x, 0, e.len); e.at(T.x, O); T.pos = T.pos || new THREE.Vector3(); T.pos.copy(O.p); } else if (at[0] === 's' || at[0] === 'b') { const s = this.sta.get(at[1]); T.pos = T.pos || new THREE.Vector3(); if (s) T.pos.set(s.p[0], s.p[1] + 1.5, s.p[2]); }
      T.dist = T.pos ? T.pos.distanceTo(c) : 99; const want = T.dist < 52 && at[0] !== 'h' && at[0] !== 'x';
      if (T.raw && (T.obj || !want || T.raw.d !== T.d)) { T.raw.free(); T.raw = null; }
      if (!T.obj) {
        if (!want || !e && !(this.sta.get(at[1]) || {}).ready || made > 1 || (T.raw ? spent > BIT : made > 0 && performance.now() % 1 > 0.5 || spent > BIT)) continue;
        // (one that has been lying there as one comes nearer is made a piece at a time, so many milliseconds a frame; what has just come out of a machine in front of somebody is there at once)
        const t1 = performance.now(); let there = false;
        try {
          // (and what it is made of before that, part by part: a whole body at once was the longest there was to wait for)
          if (!T.raw && (T.age > 1 || T.dist > 20)) { if (!T.pre || T.pre.d !== T.d) T.pre = { d: T.d, g: partsOf(T.d) }; let all; while (!(all = T.pre.g.next().done) && spent + performance.now() - t1 < BIT); if (!all || spent + performance.now() - t1 >= BIT) { spent += performance.now() - t1; continue; } }
          const R = T.raw || (T.raw = new Cargo(T.d, T.age > 1 || T.dist > 20)); T.pre = null; while (!(there = R.more()) && spent + performance.now() - t1 < BIT); if (there) { T.obj = R; T.raw = null; } } catch (err) { this.fail('cargo ' + T.d.k, err); T.raw = T.obj = null; T.at = ['x']; continue; }
        spent += performance.now() - t1; if (!there) continue; made++; T.obj.g.visible = false; this.group.add(T.obj.g); T.L = null; T.lt = 0; } else if (!want && T.dist > 60) { T.obj.free(); T.obj = null; continue; }
      const C = T.obj, g = C.g; if (at[0] === 'h' || at[0] === 'x') { g.visible = false; continue; } C.now = this.t;
      if ((T.lt = (T.lt || 0) - dt) <= 0) { T.lt = 0.5 + Math.random() * 0.3; const w = this.game.world; if (w) { const p = g.visible && T.L ? g.position : T.pos; const L = w.lightAt(p.x, p.y + C.h * 0.6, p.z); let s = L[0], b = L[1]; if (s + b < 3) { const L2 = w.lightAt(p.x, p.y + 1.6, p.z); s = Math.max(s, L2[0]); b = Math.max(b, L2[1], 5); } const h = this.hall; T.want = this.lit(s, b, p.x, p.z, h ? h.at(p.x, p.y + (T.ring ? 1.2 : 0.4), p.z) : 0); T.lt *= 0.4; if (!T.L) { T.L = [...T.want]; C.setLight(...T.L); } } } if (T.want && T.L && (Math.abs(T.want[0] - T.L[0]) > 0.004 || Math.abs(T.want[1] - T.L[1]) > 0.004)) { const e = 1 - Math.exp(-dt * 5); T.L[0] += (T.want[0] - T.L[0]) * e; T.L[1] += (T.want[1] - T.L[1]) * e; C.setLight(...T.L); }
      // (in a machine nobody can see from here: then neither can they see who is in it)
      if (!e && this.grand) { const q = this.sta.get(at[1]); if (q && q.ready && q.seen === false) { if (g.visible) { T.cull = true; g.visible = false; } continue; } if (T.cull) { T.cull = false; g.visible = true; } }
      // (in a machine, and no machine has said this frame where it is: it is where it was, and goes on hanging there)
      if (!e) { if (T.held >= this.frame - 1) continue; if (at[0] !== 's' || T.hid || C.o.at < 0 || !g.visible) { g.visible = false; continue; } C.pose(C.mode || 'box', dt, Object.assign(this.state(T, { fear: 0.6 }), { yaw: T.ryaw || 0 })); if (T.ring) { C.hangAt(T.ring, T.ryaw, dt, 0, 0); if (N) { V1.copy(T.ring); V1.y += NECK; N.trolley(V1, 0, T.ryaw, 0, T.L || DIM); } } continue; }
      T.hid = false; SPH.center.copy(O.p); SPH.radius = 2.2; const seen = FR.intersectsSphere(SPH) && (!this.grand || e.seen !== false && (e.len < 12 || !this.hall.thru || this.hall.clear(c.x, c.y, c.z, O.p.x, O.p.y - 0.4, O.p.z) || this.hall.clear(c.x, c.y, c.z, O.p.x, O.p.y - 2, O.p.z))); if (!seen) { g.visible = false; continue; } g.visible = true; g.scale.setScalar(1);
      const flat = Math.abs(O.d.x) + Math.abs(O.d.z) > 0.05, yaw = flat ? yawOf(O.d.x, O.d.z) : T.yaw ?? 0, y0 = T.yaw; T.yaw = T.yaw === null || T.by !== e.id && T.x < 0.3 && this.t - T.since < 0.1 ? yaw : T.yaw + wrap(yaw - T.yaw) * Math.min(1, dt * 3.4);
      // what is ahead of them, and how close; and who is behind
      let next = null, prev = null, dn = 1e9, dp = 1e9; if (C.act || C.nod) { for (const q of e.on) { if (q === T || !q.obj) continue; const d = q.x - T.x; if (d > 0 && d < dn) { dn = d; next = q; } else if (d < 0 && -d < dp) { dp = -d; prev = q; } } } const left = e.len - T.x, s1 = e.b && this.sta.get(e.b), near = s1 ? clamp(1.15 - left / 5.5) : 0; let nx = null; if (next) { const q = next.obj.g.position; nx = [q.x, q.y + next.obj.h * 0.7, q.z]; } else if (s1 && left < 9) { const r = s1.runs[0], q = r && this.tok.get(r.c); nx = q && q.obj && q.obj.g.visible ? [q.obj.g.position.x, q.obj.g.position.y + q.obj.h * 0.6, q.obj.g.position.z] : [s1.p[0], s1.p[1] + 1.8, s1.p[2]]; }
      const pv = prev && prev.obj.g.position, st = this.state(T, { fear: 0.4 + near * 0.55 + (T.d.nerve < 0.5 ? 0.15 : 0), near, next: nx, prev: pv ? [pv.x, pv.y + prev.obj.h * 0.8, pv.z] : null }); st.yaw = T.yaw; st.ctl = undefined; st.hold = undefined;
      if (C.act) this._where(T, st, O, dt, Math.min(dn, dp), y0 === null ? 0 : wrap(T.yaw - y0));
      if (e.k === 'rail') {
        // (the hook swings a little with whoever is on it: the ring is where the end of it is)
        const v = T.vv * this.speed * (this.sp[e.id] ?? 1) * e.v, ac = clamp((v - (T.v0 ?? v)) / Math.max(dt, 0.008), -8, 8), S = C.sw; T.v0 = (T.v0 ?? v) + (v - (T.v0 ?? v)) * Math.min(1, dt * 9); const turn = y0 === null ? 0 : wrap(T.yaw - y0) / Math.max(dt, 0.008); E1.set(S[0] * 0.32, T.yaw, S[1] * 0.32); V1.set(0, -NECK, 0).applyQuaternion(Q1.setFromEuler(E1)).add(O.p); C.pose('hang', dt, st); C.hangAt(V1, T.yaw, dt, ac * 0.8, -turn * v * 1.3); (T.ring = T.ring || new THREE.Vector3()).copy(V1); T.ryaw = T.yaw; if (N) N.trolley(O.p, S[0] * 0.32, T.yaw, S[1] * 0.32, T.L || DIM); continue;
      }
      T.ring = null; if (e.k === 'tube') { E1.set(0, T.yaw, 0); g.scale.setScalar(C.m ? 0.9 : 0.62); C.pose(C.limb ? 'raw' : 'sit', dt, st); V1.copy(O.p); V1.y -= C.limb ? 0 : C.h * 0.5; C.to(V1, Q2.setFromEuler(E1), dt, e.v); if (N) N.capsule(O.p, O.d, T.L || DIM); continue; } if (e.id === 'k2' || !this.grand && e.k === 'lift' && e.a !== 'hoist') { g.visible = false; continue; } if (e.k === 'pan' && N) N.pan(O.p, T.yaw, T.L || DIM);
      const pit = Math.asin(clamp(O.d.y, -1, 1)), slide = e.k === 'chute', box = T.d.k === 'cube' || T.d.k === 'flat'; V1.copy(O.p); V1.y += box ? 0.01 : 0.03; if (T.d.k === 'shred' || T.d.k === 'metal') g.scale.setScalar(0.8);
      if (e.id === 'in') { C.pose('stand', dt, st); E1.set(0, T.yaw, 0); C.to(V1, Q2.setFromEuler(E1), dt); continue; }
      if (C.big || C.limb || C.torso || C.bigp || C.face_ || C.shell) { C.pose(slide && C.big ? 'fall' : 'lie', dt, st); C.layOn(V1, T.yaw, dt, slide && C.limb ? { pitch: pit, turn: T.x * 1.9, v: e.v } : { pitch: pit, v: e.v }); continue; }
      C.pose(C.m ? 'sit' : box ? 'box' : 'lie', dt, st); E1.set(slide && !C.m ? T.x * 2 : pit, T.yaw, slide && C.m ? Math.sin(T.x * 2.2) * 0.5 : 0); C.to(V1, Q2.setFromEuler(E1), dt, e.v, slide ? e.v * 2 : 0);
    }
    if (!this.wait) this.busy = spent > 0.5; if (N) { if (this.grand) this._pans(N, c); N.end(); }
  }
  // where it is that they hang there: rising, or let down; round a bend; over a fire; over nothing; within reach of somebody; with a voice in the air (act.js: choose)
  _where(T, st, O, dt, gap, dy) {
    const W = T.w || (T.w = { t: Math.random() * 0.6, r: 0, hot: 0, over: 0 }); W.r += (Math.abs(dy) / Math.max(dt, 0.008) - W.r) * Math.min(1, dt * 2); st.rise = O.d.y; st.turn = clamp(W.r / 0.2 - 0.15); st.close = gap < 2.2 ? 1 : 0; st.voice = clamp(((this.voice || 0) - this.t) / 3);
    if ((W.t -= dt) <= 0) { W.t = 0.7 + Math.random() * 0.5; const p = O.p; let h = 0; for (const q of HOT.uHot.value) if (q.w > 0.02) h += q.w / (1 + 0.16 * ((q.x - p.x) ** 2 + 0.4 * (q.y - p.y) ** 2 + (q.z - p.z) ** 2)); W.hot = clamp(h * 0.8 - 0.08); W.over = this.hall.thru && this.hall.clear(p.x, p.y - 2, p.z, p.x, p.y - 9, p.z) ? 1 : 0; } st.hot = W.hot; st.over = W.over;
  }
  // the ceiling has something to say: whoever hangs in here hears it, one a moment after another
  tannoy() { this.voice = this.t + 5; for (const T of this.tok.values()) { const A = T.obj && T.obj.act; if (A && A.mode === 'hang' && A.hear && Math.random() < 0.88) A.hear(0.15 + Math.random() * 0.8); } }
  // (and the pans with nothing in them, on their way round)
  _pans(N, c) { const O = this._o2 || (this._o2 = {}); for (const e of this.ed.values()) { if (e.k !== 'pan' || !e.seen || e.sph.center.distanceTo(c) - e.sph.radius > 40) continue; const n = Math.floor(e.len / 2.1), off = (e.tread * U / 2.1 % 1) * 2.1; for (let i = 0; i < n; i++) { const s = i * 2.1 + off; if (s > e.len || e.on.some((T) => Math.abs(T.x - s) < 1.0)) continue; e.at(s, O); N.pan(O.p, Math.abs(O.d.x) + Math.abs(O.d.z) > 0.3 ? yawOf(O.d.x, O.d.z) : 0, e.L || DIM); } } }
  dispose() { this.unlit(); for (const T of this.tok.values()) { if (T.raw) T.raw.free(); if (T.obj) T.obj.free(); } this.tok.clear(); for (const s of this.sta.values()) s.dispose(); for (const e of this.ed.values()) e.dispose(); this.emb.free(); this.hall.dispose(); this.post.dispose(); if (this.lines) this.lines.dispose(); if (this.liner) this.liner.dispose(); if (this.hum) this.hum.stop(); for (const q of HOT.uHot.value) q.w = 0; if (this.group.parent) this.group.parent.remove(this.group); }
}
void TAU; void KIND; void PAT; void fin; void withPat; void seeded; void smooth;
