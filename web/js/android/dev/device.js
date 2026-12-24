// A machine that is somebody (sentient/androids/machines.py): a frame of joints (plant/rig.js), what it does when nobody asks anything of it, and every one of its
// buttons as something that is seen done (sentient/androids/ops.py tells when: {fn, v: which of its ways, dur, at: when it comes to it, x: what comes of it}).
//
// Units: sixteenths of a block; x to its own right, y up from its floor, -z out of its front.  The head in it is anybody's (entities.js draws it): the machine
// may lift it, turn it, shake it, and say what is to be seen in its face - hd, hr, hx, afresh every frame.
//
//   DEV[kind] = { wear, make(D), step(D, dt), ops: {fn(D, o, dt)}, light: [r, g, b] }
//       make   the shape: D.R.node(...), and the parts of parts.js            step  what goes on by itself
//       ops    o.t seconds into it, o.dur, o.at, o.v, o.x, o.r() (its own dice), o.k(a, b) how far between two moments, o.bump(a, b, w), o.once(name, t)
//   D.say..: sound(name, v, dur)  fire(p, n)  puff(p, n)  hot(p, k)  buzz(k)  thing(inst, size)  face(expr, k)
import * as THREE from 'three';
import { Rig, Arm, G, M, HOTC, U, KIND, PAT, Kit, fin, withPat, keys, clamp, lerp, smooth, seeded, TAU, hash1 } from '../plant/rig.js';
import * as FX from '../plant/fx.js';
import { play } from '../plant/sound.js';
import { makeItemMesh } from '../../itemmesh.js';
import { loose } from '../model.js';
import { HOT, HEAT } from '../mat.js';

export { THREE, Rig, Arm, G, M, HOTC, U, KIND, PAT, Kit, fin, withPat, keys, clamp, lerp, smooth, seeded, TAU, FX };
export const DEV = {}, NECK = {};                   // (NECK: where each kind has one, as the server says: fixtures.js)
const UP = new THREE.Vector3(0, 1, 0), shapes = new Map(), KEEP = 70;
export const bumpf = (t, a, b, w = 0.4) => smooth((t - a + w) / w) * (1 - smooth((t - b) / w));

// what is being done just now
class Op {
  constructor(m) { for (const q of ['fn', 'arg', 'v', 'dur', 'at', 'by', 'bp', 'id', 'seed']) this[q] = m[q]; this.v = this.v || 0; this.t = 0; this.x = m.x || {}; this.r = seeded((m.seed || 1) + 17); this.did = new Set(); this.n = [this.r(), this.r(), this.r(), this.r(), this.r(), this.r()]; this._way(); }
  // no two times are alike: each has its own pace between its moments (it begins, comes to it and ends when it is said to), sticks somewhere or does not, and
  // whoever is in it holds their head in some way of their own
  _way() { const q = seeded((this.seed || 1) * 31 + this.v * 7 + 3), A = Math.max(0.5, this.at || 1), n = 1 + Math.floor(q() * 2); this.w = { n, a: (q() - 0.5) * 2 * Math.min(0.34, 0.11 * A / n), b: (q() - 0.5) * 0.2 * Math.min(2, (this.dur || 1) - A) }; this.stick = q() < 0.4 && A > 2 ? { t: A * (0.25 + q() * 0.45), l: 0.22 + q() * 0.3 } : null; this.h = Array.from({ length: 6 }, () => q()); this.t0 = 0; }
  pace(s) { const A = this.at || 1, w = this.w; let t = s; if (s < A) { t += w.a * Math.sin(s / A * Math.PI * w.n) ** 2 * (w.n > 1 ? Math.sign(Math.sin(s / A * Math.PI * w.n)) : 1); const k = this.stick; if (k && s > k.t && s < k.t + k.l * 3) { const u = (s - k.t) / k.l; t += u < 1 ? -(s - k.t) : -k.l * (1 - (u - 1) / 2); } } else if (this.dur > A) t += w.b * Math.sin((s - A) / (this.dur - A) * Math.PI) ** 2; return Math.max(this.t, t); }
  k(a, b) { return smooth((this.t - a) / Math.max(1e-3, b - a)); }
  bump(a, b, w = 0.4) { return bumpf(this.t, a, b, w); }
  once(name, t) { if (this.t < t || this.did.has(name)) return false; this.did.add(name); return true; }
  // so many times between two moments: which one just now, once each
  every(name, a, b, n) { if (this.t < a) return -1; const i = Math.floor((this.t - a) / (b - a) * n); if (i < 0 || i >= n || this.did.has(name + i)) return -1; this.did.add(name + i); return i; }
}

export class Device {
  // o: {game, seed, pos: [x, y, z] of its floor's middle, yaw, neck: [right, up, out] in blocks, occ, cls, on, raw: for a picture of it - every joint its own mesh}
  constructor(kind, o = {}) {
    const d = this.def = DEV[kind]; this.kind = kind; this.game = o.game || null; this.occ = !!o.occ; this.cls = o.cls || ''; this.seed = o.seed || 1; const sc = this.sc = 1 + this.seed % 3, raw = !!o.raw, key = [kind, sc, d.shaped ? (this.occ ? 1 : 0) + this.cls : ''].join('|'), like = raw ? null : shapes.get(key); this.key = key;
    this.r = seeded(sc * 131 + hash1(kind)); this.z = seeded(this.seed * 77 + 5); this.R = new Rig({ wear: d.wear ?? 0.42, seed: sc * 7 + hash1(kind) % 60, like: like || null }); this.n = this.R.n; this.group = new THREE.Group(); this.pos = o.pos || [0, 0, 0]; this.yaw = o.yaw || 0; this.R.place(...this.pos, this.yaw); this.group.add(this.R.root);
    const a = o.neck || NECK[kind] || [0, 0.5, 0]; this.at = [a[0] * 16, a[1] * 16, -a[2] * 16]; this.top = { n: 7.8, f: 7.0, b: 6.6, l: 6.0, t: 5.0 }[this.cls] || 7.0; this.t = this.z() * 60; this.on = 1; this.op = null; this.d = 9; this.fxs = []; this.things = new Set(); this.spins = {}; this.want = {}; this.val = {}; this.hd = new THREE.Vector3(); this.hr = [0, 0, 0]; this.hx = null; this.shk = 0; this.lv = 0; this.p = {}; this.fx = {}; this.hid = false; this.flin = [0, 0, 0]; this.sway = [0, 0]; this.twitch = 0; this.pool = Array.from({ length: 10 }, () => new THREE.Vector3()); this.pi = 0; this.skip = 0;
    try { d.make(this); } catch (e) { console.error('a machine, ' + kind, e); }
    for (const A of this.R.arms) A.now(); this.R.low = this.pos[1] - 0.42; if (raw) { this.R.step(0.02); return; } this.R.bake(this.group, true); if (!like) shapes.set(key, { ...this.R.made, refs: 0 }); const s = shapes.get(key); s.refs++; shapes.delete(key); shapes.set(key, s); if (shapes.size > KEEP) for (const [k, v] of shapes) { if (shapes.size <= KEEP) break; if (v.refs <= 0) { shapes.delete(k); for (const g of v.geos) g.dispose(); } }
    this.R.sync();
  }

  // ---- places
  _v() { this.pi = (this.pi + 1) % this.pool.length; return this.pool[this.pi]; }
  world(p) { return this._v().set(p[0], p[1], p[2]).applyMatrix4(this.R.in.matrixWorld); }
  dir(p) { return this._v().set(p[0], p[1], p[2]).applyAxisAngle(UP, this.yaw).normalize(); }
  local(q) { const v = this._v(); if (Array.isArray(q)) v.set(...q); else v.copy(q); return this.R.in.worldToLocal(v); }
  neck(dx = 0, dy = 0, dz = 0) { return [this.at[0] + dx, this.at[1] + dy, this.at[2] + dz]; }

  // ---- what a part of it is told: gone to by itself, at its own pace.  want('jaw', 1, 6): toward 1, so fast
  go(name, v, rate = 6) { this.want[name] = [v, rate]; if (this.val[name] === undefined) this.val[name] = v; return this.val[name]; }
  get(name, d = 0) { return this.val[name] ?? d; }

  // ---- what is heard, thrown off, lit and shaken
  sound(name, v = 1, dur) { if (this.op && v > 0.45) { const q = this.r; this.flin[0] += (q() - 0.35) * 0.12 * v; this.flin[1] += (q() - 0.5) * 0.22 * v; this.flin[2] += (q() - 0.5) * 0.16 * v; } if (this.d < 26 && this.game) play(this.game.audio, name, v * 0.8 / (1 + this.d * 0.2), dur); }
  fire(p, n = 8, k = 1) { const a = this.game && this.game.arsenal; if (!a || this.d > 26) return; const w = this.world(p); a.sparks([w.x, w.y, w.z], [(Math.random() - 0.5) * k, 0.5 * k, (Math.random() - 0.5) * k], 0xffc070, Math.min(14, n)); }
  puff(p, n = 3, o = {}) { const a = this.game && this.game.arsenal; if (!a || this.d > 26) return; const w = this.world(p); a.smoke([w.x, w.y, w.z], { n: Math.min(5, n), size: o.size || 0.34, color: o.color || 0x8a7a68, rise: o.rise || 0.6, life: o.life || 1.0 }); }
  hot(p, k) { if (k > 0.03 && this.d < 18) { const w = this.world(p); HEAT.push([w.x, w.y, w.z, k * this.on]); } }
  buzz(k) { this.shk = Math.max(this.shk, k); }
  add(o) { this.group.add(o); this.fxs.push(o); return o; }
  addAt(o, p) { o.position.copy(this.world(p)); return this.add(o); }
  // what is in the face of whoever is in it, just now
  face(expr, k = 1, more = null) { this.hx = Object.assign({ expr: [expr, k] }, more || {}); }
  // something one can hold, for as long as this goes on: {m, at([x, y, z], ry, rx, rz, k), hide()}
  thing(inst, size = 0.24) {
    let m = null; try { m = makeItemMesh(typeof inst === 'string' ? { k: inst, n: 1 } : inst, size); } catch (e) { m = null; } if (!m) return NOBODY; const g = new THREE.Group(); g.add(m); g.visible = false; this.group.add(g); const D = this, T = { m: g, at(p, ry = 0, rx = 0, rz = 0, k = 1) { g.visible = true; g.position.copy(D.world(p)); g.rotation.set(rx, D.yaw + ry, rz, 'YXZ'); g.scale.setScalar(k); return T; }, hide() { g.visible = false; }, free() { D.things.delete(T); if (g.parent) g.parent.remove(g); if (m.userData.free) m.userData.free(); } }; this.things.add(T); return T;
  }

  // somebody else's head, for as long as this goes on (o.stay: for as long as the machine stands).  .at([x, y, z], ry, rx, rz, size)  .face(expr, k, look)  .on(0..1)  .cut(how far up there is anything of it yet, 0..1, hex | null)
  other(look, o = {}) {
    // (o.body: with what is under it;  o.sit: sat down.  A part, too: then there is no face to it)
    const whole = !!o.body; let h = null; try { h = loose(look, o.body || null, whole ? { on: o.on ?? 1, state: { ad: { f: 'whole', l: 'walk', c: 1 }, anim: 'idle', sit: !!o.sit, speed: 0, mv: [0, 0] } } : { on: o.on ?? 1, bend: o.bend }); } catch (e) { h = null; } if (!h) return NOBODY; h.group.visible = false; this.group.add(h.group); const D = this, u = h.mat.userData, size = h.size[1] * 16; let ex = ['neutral', 0], lk = null, pw = o.on ?? 1, say = 0;
    const T = { m: h.group, h, size, q: null, at(p, ry = 0, rx = 0, rz = 0, k = 1) { T.q = p; h.group.visible = true; h.group.position.copy(D.world(p)); h.group.rotation.set(rx, D.yaw + ry, rz, 'YXZ'); h.group.scale.setScalar(k); return T; }, face(e, k = 1, look = null, talk = 0) { ex = [e, k]; lk = look; say = talk; return T; }, on(k) { pw = k; return T; }, flash(k) { u.uFlash.value = k; return T; },
      // (what is there of it so far; what is newest is still hot)   way: [x, y, z] the direction it grows in
      cut(k, hex = '#ffb050', way = [0, 1, 0]) { if (k === null || k >= 1) { u.uCut.value.set(0, 0, 0, 0); return T; } const d = D.dir(way), g = h.group.position, a = Math.abs(way[1]) > 0.5 ? size / 16 : h.size[0] * 1.25, lo = Math.abs(way[1]) > 0.5 ? (way[1] > 0 ? 0 : -a) : -a * 0.5; const c = new THREE.Color(hex); u.uCut.value.set(d.x, d.y, d.z, d.dot(g) + lo + a * k + 0.002); u.uEdge.value.set(c.r, c.g, c.b, 0.035); return T; },
      heat(y, band, k) { u.uHeat.value.set(y, band, k, 0); return T; }, crush(a, b, k, out = 1.5) { u.uBoxA.value.set(Math.min(a.x, b.x), Math.min(a.y, b.y), Math.min(a.z, b.z)); u.uBoxB.value.set(Math.max(a.x, b.x), Math.max(a.y, b.y), Math.max(a.z, b.z)); u.uCrush.value.set(k, out, 0.05, 0); return T; }, scan(y) { const p = D.world([0, y, 0]).y; u.uScan.value.set(0, 1, 0, p); return T; }, hide() { h.group.visible = false; }, step(dt) { if (!h.group.visible) return; if (!h.model) { u.uLight.value = D.R.light; u.uTorch.value = D.R.torch; return; } h.model.setLight(D.R.light, D.R.torch); h.model.power += (pw - h.model.power) * Math.min(1, dt * 3); h.update(dt, { ad: whole ? { f: 'whole', l: 'walk', c: pw > 0.05 ? 1 : 0, dk: pw > 0.05 ? 0 : 1 } : { f: 'head', m: 'cortex_terminal', c: pw > 0.05 ? 1 : 0, dk: pw > 0.05 ? 0 : 1 }, sit: !!o.sit && pw > 0.05, uncon: pw <= 0.05, expr: ex, look: lk && [lk.x ?? lk[0], lk.y ?? lk[1], lk.z ?? lk[2]], speech: say, yaw: h.group.rotation.y }, { worldPos: h.group.position }); }, free() { D.things.delete(T); if (h.group.parent) h.group.parent.remove(h.group); h.dispose(); } };
    this.things.add(T); T.stay = !!o.stay; return T;
  }
  // where the head that is in it is just now, in the world, and what is to be seen in its face (whoever draws it asks)
  // (the same, as how far that is from where the server has it: for whoever is drawn there already)
  pose(out) { const h = this.hd, s = Math.sin(this.yaw), c = Math.cos(this.yaw); out.d[0] = (h.x * c + h.z * s) / 16; out.d[1] = h.y / 16; out.d[2] = (h.z * c - h.x * s) / 16; out.r = this.hr; out.x = this.hx; out.op = !!this.op; out.show = !this.hid; out.dev = this; return out; }
  headAt() { const a = this.at, h = this.hd, v = this.world([a[0] + h.x, a[1] + h.y, a[2] + h.z]); return { p: [v.x, v.y, v.z], r: [this.hr[0], this.hr[1] + this.yaw, this.hr[2]], show: !this.hid, x: this.hx }; }
  // what is done to its shell: D.fx.flash: light run through it;  D.fx.heat: [from which height (units), how far, how much];  D.fx.cut: [height]
  dress(m) { const u = m && m.mat && m.mat.userData, f = this.fx, w = this.fxw; if (!u || !(f.flash || f.heat || f.cut || w)) return; this.fxw = !!(f.flash || f.heat || f.cut); u.uFlash.value = f.flash || 0; if (f.heat) u.uHeat.value.set(this.world([0, f.heat[0], 0]).y, f.heat[1] / 16, f.heat[2], 0); else u.uHeat.value.set(0, 0, 0, 0); if (f.cut) { u.uCut.value.set(0, 1, 0, this.world([0, f.cut[0], 0]).y); u.uEdge.value.set(1, 0.5, 0.15, 0.02); } else u.uCut.value.set(0, 0, 0, 0); }

  // ---- told to do something
  run(m) { if (this.op) this._over(); this.op = new Op(m); this.twitch = 0; if (this.def.begin) this.def.begin(this, this.op); }
  stop() { this._over(); }
  _over() { const o = this.op; if (!o) return; this.op = null; for (const T of [...this.things]) if (!T.stay) T.free(); if (o.done) { try { o.done(); } catch (e) { /* nothing to put away */ } } if (this.def.over) this.def.over(this, o); }
  // (what the older messages still ask for: it does what it does, a little)
  work() { if (!this.op) this.twitch = 1; }

  // e: {light, torch, on: 0..1, level, wind, d, unseen, real: how long it really has been (what it is told to do keeps the server's time, however few frames there are)}
  step(dt, e) {
    this.d = e.d ?? 5; const far = (this.d > 22 || e.unseen) && !this.op; if (far) { this.skip += dt; if (this.skip < (this.d > 36 || e.unseen ? 0.5 : 0.16)) return; dt = Math.min(this.skip, 0.2); this.skip = 0; } if (this.R.baked) this.R.baked.grade(this.d < 13 ? 0 : this.d < 22 ? 1 : this.d < 36 ? 2 : 3);
    this.on += ((e.on ?? 1) - this.on) * (1 - Math.exp(-dt * 4)); this.lv = e.level || 0; this.wind = e.wind; this.t += dt; this.hd.set(0, 0, 0); this.hr[0] = this.hr[1] = this.hr[2] = 0; this.hx = null; this.hid = false; this.fx.flash = 0; this.fx.heat = this.fx.cut = null; this.R.setLight(e.light ?? 1, e.torch || 0); this.twitch *= Math.exp(-dt * 2.4); this.shk *= Math.exp(-dt * 7);
    const o = this.op; try { this.def.step(this, dt, o); if (o) { o.t0 += e.real ?? dt; o.t = o.pace(o.t0); const k = o.stick; if (k && o.t0 > k.t && !o.did.has('stick')) { o.did.add('stick'); this.sound('ratchet', 0.4); this.buzz(0.8); } const f = this.def.ops[o.fn] || this.def.ops['*'] || COMMON[o.fn] || COMMON['*']; f.call(this.def.ops, this, o, dt); const h = o.h, u = Math.min(1, o.t0 * 2, (o.dur - o.t0) * 2) * 0.075, F = this.flin, T = o.t0; this.hr[0] += u * h[0] * Math.sin(T * (0.7 + h[1] * 1.7) + h[2] * 6) + F[0]; this.hr[1] += u * 1.6 * h[3] * Math.sin(T * (0.5 + h[4] * 1.3) + h[5] * 6) + F[1]; this.hr[2] += u * 1.3 * (h[1] - 0.3) * Math.sin(T * (0.6 + h[0] * 1.5) + h[3] * 6) + F[2]; for (let q = 0; q < 3; q++) F[q] *= Math.exp(-dt * 6); if (o.t0 >= o.dur) this._over(); } } catch (err) { if (!this.sick) { this.sick = 1; console.error('a machine, ' + this.kind + (o ? ' at ' + o.fn : ''), err); } if (o) this._over(); }
    for (const k in this.want) { const [v, r] = this.want[k]; this.val[k] += (v - this.val[k]) * (1 - Math.exp(-dt * r)); } for (const k in this.spins) { const s = this.spins[k]; s.v += (s.w - s.v) * (1 - Math.exp(-dt * (s.r || 4))); if (this.n[k]) this.n[k].rotation[s.ax || 'x'] += s.v * dt; }
    if (this.shk > 0.004) { this.R.in.position.set((Math.random() - 0.5) * this.shk * 0.05, (Math.random() - 0.5) * this.shk * 0.03, (Math.random() - 0.5) * this.shk * 0.05); this.hd.x += (Math.random() - 0.5) * this.shk * 0.8; this.hd.y += (Math.random() - 0.5) * this.shk * 0.5; } else if (this.R.in.position.x) this.R.in.position.set(0, 0, 0);
    // the whole frame answers what is done in it: it leans into that, and is thrown back a little when it comes to it
    { const B = this.sway, q = this.op, h = q && q.h, T = q ? q.t0 : 0, u = q ? clamp(Math.min(T, q.dur - T) * 1.6) : 0, j = q ? T - q.at : -1, c = j > 0 ? Math.exp(-j * 4) * Math.sin(j * 17) * 0.02 : 0, k = 1 - Math.exp(-dt * 14); B[0] += ((q ? u * 0.011 * Math.sin(T * (1 + h[1]) + h[2] * 6) + c : 0) - B[0]) * k; B[1] += ((q ? u * 0.009 * Math.sin(T * (0.8 + h[3]) + h[4] * 6) + c * (h[0] - 0.5) : 0) - B[1]) * k; if (!q && Math.abs(B[0]) + Math.abs(B[1]) < 2e-4) B[0] = B[1] = 0; this.R.in.rotation.set(B[0], 0, B[1]); }
    for (const A of this.R.arms) A.step(dt); this.R.step(dt); this.R.sync(); for (const T of this.things) if (T.step) T.step(dt); if (this.d < 24) for (const f of this.fxs) if (f.material && f.material.uniforms && f.material.uniforms.uPx) f.material.uniforms.uPx.value = PX.v;
  }
  spin(name, w, ax = 'x', r = 4) { const s = this.spins[name] || (this.spins[name] = { v: 0, w: 0, ax, r }); s.w = w; s.ax = ax; s.r = r; }
  dispose() { this._over(); for (const T of [...this.things]) T.free(); for (const f of this.fxs) if (f.free) f.free(); this.R.dispose(); const s = shapes.get(this.key); if (s) s.refs--; if (this.group.parent) this.group.parent.remove(this.group); }
}
const NOBODY = { m: null, size: 7, at() { return this; }, face() { return this; }, on() { return this; }, flash() { return this; }, cut() { return this; }, heat() { return this; }, crush() { return this; }, scan() { return this; }, hide() {}, free() {} };
export const PX = { v: 700 };
export const COMMON = {};
export const forget = () => { for (const s of shapes.values()) for (const g of s.geos) g.dispose(); shapes.clear(); };
export { HOT, HEAT };
