// Somebody who cannot get at whoever they are after - a fence in between, a pane of glass, the other one up on a wall
// (ai/outofreach.py) - as it is to be seen and heard: the blows on what is in the way and what comes off it ('bash'), a stone
// off the ground ('scoop'), and the throw ('thrown'): it leaves the hand, comes down where they are, and bounces, bursts or
// goes to pieces there. That it hurts whoever it hits is the server's to say, as of any blow (index.js onHit).
import * as THREE from 'three';
import { blockBoxes } from '../physics.js';

const G = 9.8, { random, max, min, hypot } = Math;

// what comes off a thing that is struck: [colour, colour], how many chips; how much dust; does steel strike sparks off it
const OFF = {
  wood: [['#b98a54', '#7d5630'], 5, 1, 0], stone: [['#a39d92', '#6f6a62'], 4, 3, 1], metal: [['#9aa0a6', '#5f656b'], 0, 0, 1], glass: [['#dff2f7', '#a9d2de'], 0, 0, 0],
  dirt: [['#7a5433', '#4e3420'], 8, 2, 0], grass: [['#7a5433', '#5d8a35'], 7, 1, 0], sand: [['#dcc88f', '#b59c62'], 8, 3, 0], gravel: [['#9a948b', '#6c675f'], 7, 3, 1],
  snow: [['#f4f9ff', '#cfe0ee'], 9, 3, 0], leaves: [['#5b8a39', '#3f6426'], 7, 0, 0], plant: [['#5b8a39', '#3f6426'], 5, 0, 0], cloth: [['#cdbfa6', '#a3937a'], 0, 2, 0],
};

// What is thrown, as a few cubes [w, h, d, x, y, z, colour] in centimetres; what it does where it lands: 'bounce' and what it
// sounds like, or what it goes to pieces as [colour, how many, how big] ..
const THINGS = {
  stone: { of: [[7, 6, 7, 0, 0, 0, '#8d877d'], [5, 4, 5, 1.6, 1.8, -1, '#a8a298'], [4, 4, 6, -2, -1.4, 1.2, '#6f6a62']], ring: 'stone' },
  brick: { of: [[16, 6, 8, 0, 0, 0, '#a4523a'], [6, 6.2, 8.2, 4, 0, 0, '#8c4330'], [4, 6.3, 3, -5, 0, 2.6, '#bb6a50']], ring: 'stone' },
  clod: { of: [[7, 6, 7, 0, 0, 0, '#6b4a2e'], [5, 4, 5, -2, 2, 1, '#83603e'], [3, 2, 3, 1.5, 3.2, -1, '#5f8a38']], bits: [['#6b4a2e', 9, 0.03], ['#83603e', 6, 0.04]], dust: 0x8a6a48, ring: 'dirt' },
  ice: { of: [[7, 6, 6, 0, 0, 0, '#bfe2f2'], [4, 4, 5, 2, 1.6, -1, '#e6f6fd']], bits: [['#d5effa', 7, 0.03], ['#ffffff', 5, 0.02]], ring: 'glass' },
  bottle: { of: [[6, 11, 6, 0, -2, 0, '#4f8a5c'], [2.6, 6, 2.6, 0, 6, 0, '#5f9c6c'], [3.2, 1.4, 3.2, 0, 9, 0, '#7fb98b'], [1.2, 7, 6.2, -1.6, -2, 0, '#8fcf9d']], bits: [['#6fb07d', 9, 0.028], ['#c8f0d2', 6, 0.02]], ring: 'glass', smash: 1 },
  egg: { of: [[4, 5, 4, 0, 0, 0, '#f1e3c8'], [3, 6, 3, 0, 0, 0, '#fbf2e0']], bits: [['#f6c431', 5, 0.03], ['#fbf6ea', 6, 0.022]], wet: 1 },
  fruit: { of: [[7, 6.4, 7, 0, 0, 0, '#c23b2a'], [5, 7, 5, 0, 0, 0, '#d6503a'], [1, 2.4, 1, 0, 4, 0, '#5a3c1e'], [2.6, 0.8, 1.6, 1.4, 4, 0, '#5f8a38']], bits: [['#f0d9a0', 5, 0.026], ['#c23b2a', 4, 0.024]], wet: 1 },
};

let BOX = null;
const MATS = new Map();
function lump(kind) {
  const g = new THREE.Group(); g.userData.flung = kind;
  BOX = BOX || new THREE.BoxGeometry(1, 1, 1);
  BOX.userData.shared = true;
  for (const [w, h, d, x, y, z, c] of (THINGS[kind] || THINGS.stone).of) {
    let m = MATS.get(c); if (!m) { m = new THREE.MeshLambertMaterial({ color: c, transparent: kind === 'bottle' || kind === 'ice', opacity: kind === 'bottle' ? 0.86 : 1 }); m.userData.shared = true; MATS.set(c, m); }
    const b = new THREE.Mesh(BOX, m); b.scale.set(w / 100, h / 100, d / 100); b.position.set(x / 100, y / 100, z / 100); g.add(b);
  }
  return g;
}

export class Barred {
  // ars: the arsenal (index.js): whose fx, sounds and debris these are.  sound: weaponSound
  constructor(ars, sound) { this.ars = ars; this.sound = sound; this.held = new Map(); }

  _model(id) { const e = this.ars._entity(id), M = e && e.model; return M && M.j && M.j.shoulderR ? M : null; }

  // ---- a blow on what is in the way.  m: {by, p: where, s: in how many seconds, mat, w, a: with what, dt, nm: or which
  // blow of the fists or feet, or of a gun's stock; l: the right hand is full}
  bash(m) {
    if (!m.p) return;
    const A = this.ars, M = this._model(m.by), e = A._entity(m.by), s = max(0.05, m.s || 0.4), at = new THREE.Vector3(...m.p), up = e && e.pos ? m.p[1] - e.pos[1] : 1.1;
    const nm = m.nm === 'pound' && m.l ? 'poundL' : m.nm || null, fist = !m.a || /^(pound|kick|shove)/.test(m.nm || '');
    if (M && M.weaponSwing) M.weaponSwing(m.a || null, m.dt, { wind: s, part: up > 1.35 ? 'head' : up < 0.75 ? 'l_shin' : 'chest', where: () => at, name: nm, sure: true, parry: true, wall: true });
    A._later(s, () => this._struck(m, at, fist, e));
  }

  _struck(m, at, fist, e) {
    const A = this.ars, au = A.game.audio, d = A._distTo(m.p), [cols, n, dust, hard] = OFF[m.mat] || OFF.wood;
    if (d > 70) return;
    // (it comes off toward whoever struck it)
    const q = e && e.pos ? [e.pos[0] - at.x, 0, e.pos[2] - at.z] : [0, 0, 1], l = hypot(q[0], q[2]) || 1, back = [q[0] / l, 0.25, q[2] / l], p = [at.x + back[0] * 0.04, at.y, at.z + back[2] * 0.04];
    const steel = !fist && m.a && !/club|whip/.test(m.a), near = max(0, 1 - d / 48);
    if (near > 0 && au && au.hit) au.hit(m.mat || 'wood', 0.35 + near * (fist ? 0.9 : 1.4));
    this.sound(au, m.mat === 'glass' ? 'pane' : m.mat === 'wood' ? 'boards' : 'thud', d, { k: fist ? 0.6 : 1 });
    if (steel && (hard || m.mat === 'glass')) this.sound(au, 'clang', d + 12);
    const k = fist ? 0.5 : 1;
    if (d < 30 && n) for (const c of cols) A.debris(p, { n: Math.ceil(n * k / 2), color: c, size: 0.026 + random() * 0.014, dir: back, push: 1.3, speed: 0.9, life: 1.1 });
    if (d < 30 && dust) A.smoke(p, { n: Math.ceil(dust * k), size: 0.08, life: 0.4, grow: 1.8, color: new THREE.Color(cols[0]).lerp(new THREE.Color('#e8e2d6'), 0.5), rise: 0.12 });
    if (steel && hard) A.sparks(p, back, 0xffd070, 9);
    if (m.dt === 'shock') {
      // a live prod against it: it spits, and runs over the face of the thing
      this.sound(au, 'shock', d);
      const sx = -back[2], sz = back[0];
      for (let i = 0; i < 3; i++) { const w = (random() - 0.5) * 0.7, h = (random() - 0.5) * 0.7; A.arc(p, [p[0] + sx * w, p[1] + h, p[2] + sz * w], { color: '#bfe8ff', dur: 0.22 + random() * 0.15, n: 1, jag: 0.16, glow: 0.14, bead: 0.045 }); }
      A.sparks(p, back, 0xbfe8ff, 8);
    }
  }

  // ---- something to throw: off the ground, or out of a pocket.  m: {by, k: what, s: when the hand has it, l: it is the left}
  scoop(m) {
    const A = this.ars;
    A._later(m.s || 0.3, () => {
      const M = this._model(m.by), j = M && M.j[m.l ? 'gripL' : 'gripR']; if (!j) return;
      this._let(m.by);
      const o = lump(m.k), K = M.s || 0.053; o.scale.setScalar(1 / K); o.position.set(0, -1.1, -0.4);      // (in the palm: the skeleton is measured in the skin's pixels)
      j.add(o); this.held.set(m.by, { o, k: m.k, l: m.l, t: performance.now() });
      const e = A._entity(m.by); if (e && e.pos) this.sound(A.game.audio, m.k === 'bottle' ? 'clink' : 'lift', A._distTo(e.pos));
    });
    // (it comes to nothing: it is let fall)
    A._later((m.s || 0.3) + 3.2, () => { const h = this.held.get(m.by); if (h && performance.now() - h.t > 2900) { const at = new THREE.Vector3(); h.o.getWorldPosition(at); this._let(m.by); this._fall(h.k, at, new THREE.Vector3()); } });
  }

  _let(id) { const h = this.held.get(id); if (!h) return null; if (h.o.parent) h.o.parent.remove(h.o); this.held.delete(id); return h; }

  // ---- and thrown.  m: {by, tid, k, s: the arm goes back so long, fl: and it is so long in the air, hit, part, to, l}
  thrown(m) {
    const A = this.ars, g = A.game, M = this._model(m.by), s = m.s || 0.42, fl = max(0.12, m.fl || 0.5), to = new THREE.Vector3(...(m.to || [0, 0, 0]));
    const on = m.hit ? A._whereOn(m.tid, { part: m.part }) : null, sh = new THREE.Vector3(), aim = new THREE.Vector3();
    // (the hand goes out along the way it is to fly: as much up as it has to drop on the way)
    const where = () => {
      if (!M) return null;
      M.j[m.l ? 'shoulderL' : 'shoulderR'].getWorldPosition(sh); aim.copy((on && on()) || to).sub(sh); aim.y += G * fl * fl / 2;
      aim.normalize().multiplyScalar(0.6).add(sh); aim.y += 0.13;
      return aim;
    };
    if (M && M.weaponSwing) M.weaponSwing(null, 'blunt', { wind: s, part: 'chest', where, name: m.l ? 'throwL' : 'throw', sure: true });
    A._later(s, () => {
      const h = this._let(m.by), e = A._entity(m.by), from = new THREE.Vector3(), M2 = this._model(m.by);
      if (M2) { M2.group.updateWorldMatrix(true, true); M2.j[m.l ? 'gripL' : 'gripR'].getWorldPosition(from); } else if (e && e.pos) from.set(e.pos[0], e.pos[1] + 1.5, e.pos[2]); else return;
      this.sound(g.audio, 'swing', A._distTo([from.x, from.y, from.z]));
      this._flies((h && h.k) || m.k, from, (v) => v.copy((on && on()) || to), fl, !!m.hit);
    });
  }

  // in the air: down where it was meant to come down, and then whatever it does there
  _flies(kind, from, goal, fl, hit) {
    const o = lump(kind), Z = new THREE.Vector3(), spin = [(random() - 0.5) * 22, (random() - 0.5) * 14, (random() - 0.5) * 22];
    o.position.copy(from);
    let t = 0, gone = false;
    this.ars._add({ obj: o, t: 0, dur: fl + 0.05, dispose: () => {}, update: (f, dt) => {
      if (gone) return;
      t = min(fl, t + dt); const u = t / fl; goal(Z);
      o.position.lerpVectors(from, Z, u); o.position.y += G / 2 * t * (fl - t);
      o.rotation.set(t * spin[0], t * spin[1], t * spin[2]);
      const v = new THREE.Vector3().subVectors(Z, from).divideScalar(fl); v.y += G / 2 * (fl - 2 * t);
      // (one that goes wide may meet a wall before that; one that gets there has a clear way: ai/outofreach.py has seen to it)
      const wall = !hit && u > 0.5 && this._solid(o.position);
      if (u < 1 && !wall) return;
      gone = true; o.visible = false;
      if (wall) o.position.addScaledVector(v, -dt);
      this._lands(kind, o.position.clone(), v, hit && !wall);
    } });
  }

  // the solid part of a block that place is in: how high it goes, or nothing
  _solid(p) {
    const w = this.ars.game.world, x = Math.floor(p.x), y = Math.floor(p.y), z = Math.floor(p.z);
    if (!w || !(w.get(x, y, z) > 0)) return null;
    for (const b of blockBoxes(w, x, y, z)) if (p.x - x > b[0] && p.x - x < b[3] && p.y - y > b[1] && p.y - y < b[4] && p.z - z > b[2] && p.z - z < b[5]) return { top: y + min(1, b[4]) };
    return null;
  }

  // on: it met somebody
  _lands(kind, p, v, on) {
    const A = this.ars, au = A.game.audio, T = THINGS[kind] || THINGS.stone, at = [p.x, p.y, p.z], d = A._distTo(at), l = v.length() || 1, back = [-v.x / l, 0.35, -v.z / l];
    if (T.bits && (on || l > 3.5)) {
      for (const [c, n, z] of T.bits) A.debris(at, { n, color: c, size: z, dir: back, push: T.wet ? 0.5 : 1.1, speed: T.wet ? 0.8 : 1.5, life: T.wet ? 1.6 : 1.3 });
      if (T.dust) A.smoke(at, { n: 3, size: 0.1, life: 0.4, grow: 2, color: T.dust, rise: 0.1 });
      this.sound(au, T.smash ? 'smash' : T.wet ? 'splat' : kind === 'ice' ? 'crack' : 'thump', d);
      return;
    }
    if (!on) this._knock(T, d, l);
    // (off them, and down)
    this._fall(kind, p, on ? new THREE.Vector3(-v.x * 0.14 + (random() - 0.5), 0.7, -v.z * 0.14 + (random() - 0.5)) : v);
  }

  _knock(T, d, l) { const au = this.ars.game.audio, k = min(1, l / 9); if (au && au.hit && d < 48) au.hit(T.ring || 'stone', (1 - d / 48) * (0.4 + k)); if (T.ring === 'stone') this.sound(au, 'thump', d + 20); }

  // let go of: it falls, bounces, rolls a little and lies there until nobody looks for it any more
  _fall(kind, p, v) {
    const o = lump(kind), T = THINGS[kind] || THINGS.stone, r = 0.035, w = [random() * 9, random() * 9, random() * 9]; let rest = 0;
    o.position.copy(p); v = v.clone();
    this.ars._add({ obj: o, t: 0, dur: 4.2, dispose: () => {}, update: (f, dt) => {
      dt = min(dt, 0.05);
      if (rest) { if (f > 0.85) o.scale.setScalar(max(0.01, (1 - f) / 0.15)); return; }
      v.y -= G * dt;
      const q = o.position, x = q.x, y = q.y, z = q.z;
      q.x += v.x * dt; q.z += v.z * dt;
      if (this._solid(q)) { q.x = x; q.z = z; if (hypot(v.x, v.z) > 1.5) this._knock(T, this.ars._distTo([x, y, z]), hypot(v.x, v.z)); v.x *= -0.3; v.z *= -0.3; }
      q.y += v.y * dt - r;
      const on = this._solid(q);
      if (on) {
        const hard = -v.y; q.y = v.y < 0 ? on.top + r : y;
        if (hard > 1.2) this._knock(T, this.ars._distTo([x, y, z]), hard);
        if (hard > 1.2) { v.y = hard * 0.32; v.x *= 0.6; v.z *= 0.6; } else { v.y = 0; v.x *= max(0, 1 - 7 * dt); v.z *= max(0, 1 - 7 * dt); if (hypot(v.x, v.z) < 0.15) rest = 1; }
      } else q.y += r;
      const sp = min(1, hypot(v.x, v.y, v.z) / 3); o.rotation.x += w[0] * dt * sp; o.rotation.y += w[1] * dt * sp; o.rotation.z += w[2] * dt * sp;
    } });
  }
}
