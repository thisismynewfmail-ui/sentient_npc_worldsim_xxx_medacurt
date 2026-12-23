// Somebody's head in something, on somebody else (sentient/androids/rig_folk.py; rigs.js draws the things themselves).
//
//   HumanModel.worn(m, s, dt)   what a person has about them: a lantern or a censer hanging from the left hand and swinging as they go, a
//                               staff in it, a puppet on it; a porter's frame on the back, a reckoner on the belly, something sewn to the
//                               shoulder.  With both hands full, what was in the hand hangs at the hip
//   Aloft                       a kite that is up: thirty feet over whoever has hold of the string, leaning on the wind (theirs, and yours)
import * as THREE from 'three';
import { HumanModel } from '../person.js';
import { loose } from './model.js';
import { LOOK_PX, clamp, lerp } from './kit.js';

// where each goes: the joint; how far below the hand it hangs (its own pixels) or where it sits (the wearer's), how it is turned, how large
const ON = {
  lantern: { hand: 'hang', at: 22.6, k: 0.6 }, censer: { hand: 'hang', at: 28.4, k: 0.52 }, staff: { hand: 'staff', at: 24, k: 0.72 }, puppet: { hand: 'puppet', at: 1.2, k: 0.5 }, shield: { hand: 'shield', at: 15, k: 0.54, turn: [0, Math.PI / 2, 0] },
  frame: { j: 'chest', at: (B) => [0, -11.4, B.chestD / 2 + 1.0], k: 0.52 }, kite: { j: 'chest', at: (B) => [0, -6.4, B.chestD / 2 + 1.4], k: 0.44, turn: [0, Math.PI, 0.16] }, drip: { j: 'chest', at: (B) => [0, -7, B.chestD / 2 + 2.0], k: 0.52, turn: [0, Math.PI, 0] },
  whisper: { j: 'chest', at: (B) => [B.chestW / 2 + 0.3, B.chestH - 2.0, 0], k: 0.54 }, ledger: { j: 'spine', at: (B) => [0, -0.6, -B.chestD / 2 - 1.9], k: 0.42 }, horn: { j: 'hips', at: (B) => [B.hipsW / 2 + 3.0, 3.4, -0.6], k: 0.38, turn: [-1.15, 0.2, 0] },
  fork: { j: 'hips', at: (B) => [B.hipsW / 2 + 2.8, 0.6, 0.6], k: 0.4, turn: [-1.0, 0, 0] }, trap: { j: 'hips', at: (B) => [0, 4.6, B.hipsD / 2 + 0.8], k: 0.42, turn: [Math.PI / 2, 0, 0] },
};
const EASY = new Set([undefined, 'idle', 'walk', 'run', 'talk', 'wave', 'shrug', 'nod', 'look', 'stand', 'point', 'wait']);
const V = new THREE.Vector3(), W = new THREE.Vector3(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), E = new THREE.Euler();
let seen = () => null; export function setWornSeen(fn) { seen = fn; }
let wind = () => [1, 0, 0.3]; export function setWind(fn) { wind = fn; }

// the left arm for it (person.js: its pose targets, before they are applied).  True: that hand has it
HumanModel.armFor = (m, p, s) => {
  const D = s.rg && ON[s.rg[2]]; m._lf = false; if (!D || !D.hand || s.hw || s.hh || s.sit || s.sleep || s.dead || s.uncon || !EASY.has(s.anim) || (m.arm && !m.arm.L)) return;
  m._lf = true; if (D.hand === 'puppet') { p.shLX = 1.0; p.shLZ = -0.12; p.elL = 1.55; } else if (D.hand === 'shield') { p.shLX = Math.max(0.12, p.shLX * 0.3); p.elL = Math.max(p.elL, 0.5); } else { p.shLX = lerp(p.shLX, D.hand === 'staff' ? 0.66 : 0.52, 0.8); p.shLZ = -0.14; p.elL = D.hand === 'staff' ? 1.0 : 0.95; }
};

HumanModel.worn = (m, s, dt) => {
  const w = s.rg, key = w ? w[1] + '|' + w[2] : null; let h = m._rg;
  if (h && h.key !== key) { h.it.dispose(); if (h.at.parent) h.at.parent.remove(h.at); if (h.up) h.up.dispose(); m._rg = h = null; }
  if (!w || m._rgBad === key) return; const D = ON[w[2]]; if (!D) return;
  if (!h) {
    let it = null; try { it = loose(w[1], null, { on: 1, rig: w[2] }); } catch (e) { console.error('about them:', e); } if (!it || !it.model || !it.model.rg) { m._rgBad = key; return; }
    const at = new THREE.Object3D(); at.add(it.group); it.group.scale.setScalar(D.k); h = m._rg = { key, it, at, sw: [0, 0], v: [0, 0], p: null }; if (D.turn && !D.hand) it.group.rotation.set(...D.turn);
  }
  const { it, at } = h, rs = w[3] || {}, hand = D.hand && m._lf, par = D.hand ? (hand ? m.j.gripL : m.j.hips) : m.j[D.j]; if (at.parent !== par) par.add(at); at.scale.setScalar(1 / m.s);
  if (!D.hand) at.position.set(...D.at(m.B));
  else {
    // (upright, whatever the arm is doing; and what hangs swings, a little late, by how its bearer goes)
    at.position.set(hand ? 0 : -m.B.hipsW / 2 - 2.6, hand ? 0 : 3.4, hand ? -0.4 : 0); it.group.position.y = -D.at * D.k * LOOK_PX * (hand ? 1 : 0.86);
    par.updateWorldMatrix(true, false); par.getWorldQuaternion(Q).invert(); V.setFromMatrixPosition(par.matrixWorld); const yaw = (s.yaw || 0) + (D.turn ? D.turn[1] : 0);
    if (h.p && dt > 0) for (const i of [0, 1]) { const a = i ? 'z' : 'x', v = clamp((V[a] - h.p[a]) / dt, -6, 6); h.v[i] += ((v - (h.lv ? h.lv[i] : v)) * (i ? 1 : -1) * 0.5 - h.sw[i] * 26 * dt - h.v[i] * 1.8 * dt); h.sw[i] = clamp(h.sw[i] + h.v[i] * dt, -0.5, 0.5); (h.lv || (h.lv = [0, 0]))[i] = v; }
    (h.p || (h.p = new THREE.Vector3())).copy(V); Q2.setFromEuler(E.set(D.hand === 'hang' ? h.sw[1] : 0, yaw, D.hand === 'hang' ? h.sw[0] : 0, 'YXZ')); at.quaternion.copy(Q).multiply(Q2);
  }
  const q = seen(w[0]) || {}, up = w[2] === 'kite' && rs.up; it.group.visible = !up;
  const st = { expr: q.expr || ['neutral', 0], speech: q.speech ? 1 : 0, uncon: !!(q.uncon || q.ad && q.ad.dk), yaw: 0, ad: { ...(q.ad || { c: 1 }), f: 'head', m: undefined, car: 1, rs } };
  it.model.setLight(m.lightF ?? 1, m.torchF || 0); it.update(dt, st, {});
  if (up && m.group.parent) { if (!h.up) h.up = new Aloft(w[1], m.group.parent); m.j.gripR.updateWorldMatrix(true, false); h.up.step(dt, W.setFromMatrixPosition(m.j.gripR.matrixWorld), m.lightF ?? 1, st); } else if (h.up) { h.up.dispose(); h.up = null; }
};

// a kite on its string.  parent: what it is drawn in (the scene, or whoever has hold of it: their own figure's holder)
export class Aloft {
  constructor(look, parent) {
    this.it = loose(look, null, { on: 1, rig: 'kite' }); this.parent = parent; this.g = new THREE.Group(); this.g.add(this.it.group); this.it.group.scale.setScalar(1.3); parent.add(this.g); this.t = 0; this.h = 0;
    this.n = 14; const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.n * 3), 3)); this.line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0xcbb58a })); this.line.frustumCulled = false; parent.add(this.line);
  }
  step(dt, from, light, st) {
    this.t += dt; this.h = lerp(this.h, 1, 1 - Math.exp(-dt * 0.55)); const [wx, wz, f] = wind(), t = this.t, up = (6.5 + 2.6 * clamp(f, 0.2, 1.4)) * this.h, out = 4.2 * this.h;
    // (it climbs down the wind, and hangs there, never still)
    const at = V.set(from.x + wx * out + Math.sin(t * 0.63) * 0.9 * this.h - wz * Math.sin(t * 0.41) * 1.1 * this.h, from.y + up + Math.sin(t * 0.87) * 0.5 * this.h, from.z + wz * out + Math.cos(t * 0.52) * 0.8 * this.h + wx * Math.sin(t * 0.41) * 1.1 * this.h);
    const A = this.line.geometry.attributes.position; for (let i = 0; i < this.n; i++) { const u = i / (this.n - 1); W.set(lerp(from.x, at.x, u), lerp(from.y, at.y, u) - Math.sin(u * Math.PI) * 0.9 * this.h, lerp(from.z, at.z, u)); this.parent.worldToLocal(W); A.setXYZ(i, W.x, W.y, W.z); } A.needsUpdate = true; this.line.material.color.setHex(0xcbb58a).multiplyScalar(Math.max(0.15, light));
    this.parent.getWorldQuaternion(Q).invert(); this.g.position.copy(this.parent.worldToLocal(at)); Q2.setFromEuler(E.set(0.62 + Math.sin(t * 1.3) * 0.1, Math.atan2(wx, wz), Math.sin(t * 1.1) * 0.22, 'YXZ')); this.g.quaternion.copy(Q).multiply(Q2);
    this.it.model.setLight(light, 0); this.it.update(dt, { ...st, ad: { ...(st.ad || {}), rs: { up: 1 } } }, {});
  }
  dispose() { this.it.dispose(); this.parent.remove(this.g); this.parent.remove(this.line); this.line.geometry.dispose(); this.line.material.dispose(); }
}
