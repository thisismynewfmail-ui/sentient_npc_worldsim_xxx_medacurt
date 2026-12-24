// Where somebody's eyes are. They are on what they look at - each eye turned to it from where that eye is, whatever the head
// is doing: a glance gets there before the head has begun to turn, and stays there while the head is jerked or bowed. What
// the server says they look at (snapshot look) is what this aims at; with nothing said, they look about them as anybody
// does: ahead, at the ground they are about to walk on, at their own hands when those are busy.
//
// Eyes never glide: they jump, rest, and jump again - small jumps even on one thing (somebody talking to you looks from one of
// your eyes to the other, and off, and back); a long jump often hides behind a blink. Shy or ashamed, they come and go.
//
// step() -> {L: [x, y], R: [x, y]: each eye, -1..1 of how far it can turn (image: x right, y down), pupil: how wide, tense}
import * as THREE from 'three';
import { clamp, lerp, angleDiff } from '../util.js';

export const YAW = 0.66, PITCH = 0.46;                            // (radians: as far as an eye turns)
const _t = new THREE.Vector3(), _h = new THREE.Vector3(), _q = new THREE.Vector3(), _im = new THREE.Matrix4();
const AVERT = { ashamed: 0.75, blushing: 0.5, smitten: 0.25, sad: 0.4, crying: 0.5, uneasy: 0.35 };
const BUSY = new Set(['sew', 'weave', 'type', 'write', 'examine', 'knead', 'press', 'farm', 'garden', 'kneel', 'wash', 'saw', 'hammer', 'chop', 'build', 'work', 'pickup', 'eat', 'drink', 'play_music', 'reload', 'cook', 'read', 'count']);

export class Gaze {
  constructor(m) { this.m = m; this.x = [0, 0]; this.y = [0, 0]; this.t = 0; this.next = 0.4; this.off = [0, 0]; this.idle = [0, 0]; this.away = 0; this.pup = 1; this.out = { L: [0, 0], R: [0, 0], pupil: 1, on: null }; this.point = new THREE.Vector3(); }

  // what they look at, in the world - or null
  target(s, ctx) {
    const m = this.m;
    if (Array.isArray(s.look) && s.look[0] !== 'yaw' && s.look.length > 2) return _t.set(s.look[0], s.look[1], s.look[2]);
    if (BUSY.has(s.anim) && m.j.handR) { m.j.handR.getWorldPosition(_t); m.j.handL.getWorldPosition(_h); return _t.lerp(_h, 0.4); }
    return null;
  }

  step(dt, s, ctx) {
    const m = this.m, head = m.j.head, R = Math.random, o = this.out; this.t += dt;
    const held = s.hold || s.disp, [ex, ei] = s.expr || ['neutral', 0];
    // a device that turns the eyes has them (hollow/poses.js: person.js eyeYaw)
    let yaw = [0, 0], pit = [0, 0], T = held && m._ho && m._ho.gaze ? null : this.target(s, ctx);
    this.next -= dt;
    if (this.next <= 0) {
      const shy = (AVERT[ex] || 0) * clamp(ei * 1.3);
      if (T) { this.off = [(R() - 0.5) * 0.09, (R() - 0.5) * 0.05]; this.away = R() < 0.08 + shy * 0.75 ? 1 : 0; if (this.away) this.idle = [(R() < 0.5 ? -1 : 1) * (0.22 + R() * 0.3), shy ? -0.3 : (R() - 0.6) * 0.3]; this.next = this.away ? 0.35 + R() * (shy ? 1.6 : 0.6) : 0.5 + R() * 1.7; } else { const wide = ex === 'scared' || ex === 'uneasy' || ex === 'worried' ? 1.7 : ex === 'bored' ? 1.2 : 1; this.idle = R() < 0.42 ? [0, 0] : [(R() - 0.5) * 0.74 * wide, (R() - 0.62) * 0.42 * wide]; this.off = [0, 0]; this.next = (0.45 + R() * 2.4) / wide; }
    }
    if (T && !this.away) {
      this.point.copy(T); o.on = this.point;
      _im.copy(head.matrixWorld).invert();                          // (settled a moment ago: model.js)
      for (let i = 0; i < 2; i++) { _q.copy(T).applyMatrix4(_im); const x = _q.x - (i ? 1 : -1) * 2.07, y = _q.y - 1.95, z = _q.z + 4; yaw[i] = Math.atan2(-x, Math.max(0.3, -z)) + this.off[0]; pit[i] = Math.atan2(y, Math.hypot(x, z)) + this.off[1]; }
    } else {
      o.on = null; let yy = this.idle[0], pp = this.idle[1];
      if (held && m._ho && m._ho.gaze) { yy = m.eyeYaw / 0.22 * YAW * 0.8; pp = -m.eyePitch / 0.22 * PITCH * 0.8; }
      else if ((s.speed || 0) > 0.4) pp -= 0.1; else if (s.look && s.look[0] === 'yaw') yy += clamp(angleDiff((s.yaw || 0) + m.headYaw, s.look[1]), -0.5, 0.5);
      yaw = [yy, yy]; pit = [pp, pp];
    }
    const k = 1 - Math.exp(-dt * 36), j0 = this.x[0];
    for (let i = 0; i < 2; i++) { this.x[i] = lerp(this.x[i], clamp(yaw[i], -YAW, YAW), k); this.y[i] = lerp(this.y[i], clamp(pit[i], -PITCH, PITCH), k); }
    if (Math.abs(this.x[0] - j0) > 0.22 && R() < 0.35 && m.blinkT > 0.3) m.blinkT = 0.01;
    // (index 0 is the person's own left eye, at the image's right)
    o.L[0] = this.x[0] / YAW; o.L[1] = -this.y[0] / PITCH; o.R[0] = this.x[1] / YAW; o.R[1] = -this.y[1] / PITCH;
    const em = s.em ? s.em[0] : null, want = clamp((m.lightF > 0.7 ? 0.86 : m.lightF < 0.25 ? 1.32 : 1.05) + (em === 'fear' ? 0.22 * s.em[1] : em === 'attraction' || em === 'affection' ? 0.24 * s.em[1] : em === 'anger' ? -0.12 : 0) + (ex === 'seized' || ex === 'scream' ? -0.35 : 0), 0.5, 1.5);
    this.pup = lerp(this.pup, want, 1 - Math.exp(-dt * 2.5)); o.pupil = this.pup;
    return o;
  }
}
