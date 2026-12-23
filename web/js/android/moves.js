// How androids move.  They stand, walk, sit, work, fight and fall by the same rules as people (person.js, gait.js,
// weapons/): this is what is different about a machine - and about each kind of machine.
//
//   stance   how it holds itself: a Basic square and still, its joints going from one stop to the next; a labor robot wide
//            and heavy; a fembot's weight on one hip; a nandroid's elbows in, hands before her, toes together - and what she
//            does with herself when nobody needs anything (attitudes: a hand offered, hands behind her, a finger to the chin)
//   work     what androids do that people don't: sweep, dust, read aloud, curtsey, stand on the charger, fit a limb, beg
//   gaits    on one leg; on two hands; on tracks
//   after    what a current, a flat cell, a failing joint does to all of it (over the finished pose, so nothing hides it)
//
// p: person.js's pose targets.  A positive lean, spineX or chestX bows forward here, as everywhere before person.js tips them.
import { clamp, lerp } from './kit.js';

const TAU = Math.PI * 2, smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const pulse = (t, a, b, c, d) => smooth((t - a) / Math.max(0.001, b - a)) * (1 - smooth((t - c) / Math.max(0.001, d - c)));

// arms as a pose sets them: [shoulder x, y, z, elbow] for the left, the right mirrored
const arms = (p, L, R, k = 1) => {
  if (L) { p.shLX = lerp(p.shLX, L[0], k); p.shLY = lerp(p.shLY || 0, -L[1], k); p.shLZ = lerp(p.shLZ, -L[2], k); p.elL = lerp(p.elL, L[3], k); }
  if (R) { p.shRX = lerp(p.shRX, R[0], k); p.shRY = lerp(p.shRY || 0, R[1], k); p.shRZ = lerp(p.shRZ, R[2], k); p.elR = lerp(p.elR, R[3], k); }
};

// what a nandroid does with herself; each a function of how far into it she is (0..1), with her hands' own turn
const ATTITUDES = {
  clasped: { p: (p) => { arms(p, [0.34, 0.86, -0.02, 0.86], [0.34, 0.86, -0.02, 0.86]); p.headZ = 0.05; }, h: [0.3, 0, 0.4], c: 0.9 },
  behind: { p: (p) => { arms(p, [-0.42, -0.95, 0.16, 0.95], [-0.42, -0.95, 0.16, 0.95]); p.chestX -= 0.05; p.headZ = -0.07; }, h: [0, 0, 0.3], c: 0.7 },
  offer: { p: (p, t) => { arms(p, null, [0.62, -0.35, 0.5, 1.15 + Math.sin(t * 5) * 0.05]); arms(p, [-0.1, 0.1, 0.32, 0.3], null); p.headZ = 0.12; p.pelvisZ += 0.05; }, hr: [0, -1.4, 0.3], c: 0.12 },
  chin: { p: (p) => { arms(p, [0.5, 1.2, 0.0, 1.62], [0.84, 0.62, 0.0, 2.36]); p.headZ = -0.1; p.headX = (p.headX || 0) - 0.03; }, h: [0, 0, 0.5], hr: [-0.5, 0.3, 0.3], c: 0.5 },
  cuffs: { p: (p, t) => { arms(p, [0.7, 0.9, 0.05, 1.3], [0.66 + Math.sin(t * 9) * 0.03, 0.95, 0.1, 1.42 + Math.sin(t * 9) * 0.05]); p.headX = 0.3; }, h: [0, 0, 0.6], c: 0.8 },
  apron: { p: (p, t) => { const k = Math.sin(t * 4.2); arms(p, [0.32 + k * 0.05, 0.3, 0.02, 0.7 - k * 0.2], [0.32 - k * 0.05, 0.3, 0.02, 0.7 + k * 0.2]); p.headX = 0.34; }, h: [0.4, 0, 0.2], c: 0.3 },
  tiptoe: { p: (p, t) => { const k = Math.max(0, Math.sin(t * 2.4)); arms(p, [-0.2, 0.1, 0.34, 0.24], [-0.2, 0.1, 0.34, 0.24]); p.headX = (p.headX || 0) - 0.12 * k; p.headY = Math.sin(t * 1.3) * 0.5; }, dy: (t) => 0.5 * Math.max(0, Math.sin(t * 2.4)), h: [0, 0, -0.5], c: 0.05 },
  crossed: { p: (p) => { arms(p, [0.42, 1.25, 0, 1.95], [0.42, 1.25, 0, 1.85]); p.pelvisZ += 0.07; p.headZ = 0.08; }, h: [0, 0, 0.3], c: 0.6 },
};
const WHO = { nandroid: ['clasped', 'behind', 'offer', 'chin', 'cuffs', 'apron', 'tiptoe'], fembot: ['crossed', 'behind', 'chin', 'clasped'] };

export class Moves {
  constructor(m, cls) {
    this.m = m; this.cls = cls; this.flat = cls === 'basic' || cls === 'tracked';
    this.servo = { basic: 9, labor: 6.5, fembot: 11, nandroid: 13, tracked: 7 }[cls] || 10;
    this.gait = null; this.t = 0; this.act = null; this.at = 0; this.hop = 0; this.hand = { L: [0, 0, 0], R: [0, 0, 0], cL: 0.3, cR: 0.3 }; this.tw = 0; this.twitch = [0, 0, 0, 0, 0, 0];
    this.rest = 3 + (m.app && m.app.seed || 1) % 7; this.att = null; this.step = {}; this.prop = null; this.o = { lean: 0, dy: 0, lie: 0, spin: 0 };
  }

  // the gait the body has: null walks as people do
  shape(l, whole) { this.gait = whole && (l === 'hop' || l === 'crawl' || l === 'track') ? l : null; }

  // ---- an activity (person.js, after its own list of them).  Returns what it adds to the lean and the height
  work(p, anim, s, dt, moving, w) {
    this.t += dt;
    const o = this.o, t = this.t, H = this.hand, m = this.m, B = m.B, nan = this.cls === 'nandroid';
    o.lean = o.dy = o.lie = o.spin = 0; H.L[0] = H.L[1] = H.L[2] = H.R[0] = H.R[1] = H.R[2] = 0; H.cL = H.cR = 0.32; this.prop = null;
    if (this.act !== anim) { this.act = anim; this.at = 0; } else this.at += dt;
    const a = this.at, S1 = (f, k) => Math.sin(t * f) * k;
    switch (anim) {
      case 'sweep': {
        // both hands on the broom, long strokes from the waist
        const k = Math.sin(t * 3.1); arms(p, [0.72 + k * 0.1, 0.62, 0.02, 0.72], [0.98 - k * 0.12, 0.2, 0.05, 1.12]); p.chestY = k * 0.3; p.pelvisY = -k * 0.1; p.headX = 0.32; o.lean = 0.2; H.cL = H.cR = 1.2; this.prop = 'broom'; break;
      }
      case 'dust': {
        // up on her toes to the top shelf; a little flourish at the end of each stroke
        const k = Math.sin(t * 7.4) * (Math.sin(t * 1.1) > -0.3 ? 1 : 0.15); arms(p, [-0.25, 0.1, 0.24, 0.5], [1.95 + k * 0.16, 0.1 + k * 0.25, 0.12, 0.62 - k * 0.2]); p.headX = -0.2; p.headY = 0.12; H.R[2] = k * 0.5; H.cR = 1.1; o.dy = nan ? 0.25 + Math.max(0, Math.sin(t * 1.1)) * 0.3 : 0; this.prop = 'duster'; break;
      }
      case 'read': {
        const turn = pulse(t % 6.5, 5.2, 5.5, 5.8, 6.2); arms(p, [0.82, 0.32, 0.0, 1.42], [0.8 + turn * 0.12, 0.5 + turn * 0.5, 0.05, 1.42 - turn * 0.1]); p.headX = 0.36; p.headY = Math.sin(t * 1.25) * 0.09; H.L[1] = -1.1; H.R[1] = 1.1; H.cL = 0.7; H.cR = 0.5; o.lean = 0.05; this.prop = 'book'; break;
      }
      case 'curtsey': {
        // the skirt out to either side between finger and thumb, one foot behind, down and up again
        const k = pulse(a, 0.05, 0.75, 1.5, 2.4); arms(p, [0.1, -0.1, 0.62, 0.32], [0.1, -0.1, 0.62, 0.32], k); p.hipLX = 0.62 * k; p.knL = -1.05 * k; p.hipRX = -0.22 * k; p.knR = -1.0 * k; p.anL = 0.42 * k; p.anR = 0.72 * k; p.hipRZ = -0.16 * k; p.headX = 0.42 * k; p.headZ = 0.08 * k; p.chestX += 0.1 * k; H.L[0] = H.R[0] = -0.5 * k; H.cL = H.cR = lerp(0.3, 1.1, k); this.skirt = k; break;
      }
      case 'charge': p.headX = 0.32 + S1(0.9, 0.02); arms(p, [0.02, 0, 0.08, 0.1], [0.02, 0, 0.08, 0.1]); H.cL = H.cR = 0.5; break;
      case 'fit': {
        // one hand to the other shoulder: the socket found, the quarter turn, the click
        const k = (a % 2.6) / 2.6, tw = pulse(k, 0.3, 0.45, 0.55, 0.7); arms(p, [0.1, 0.1, 0.12 + tw * 0.2, 0.2 + tw * 0.4], [1.12, 1.22, 0.12, 1.7 + tw * 0.2]); p.headY = 0.75; p.headX = 0.3; p.chestY = -0.12 - tw * 0.08; H.cR = 0.6 + tw * 0.8; H.R[1] = tw * 0.8; if (k > 0.68 && k < 0.75) p.shLZ -= 0.22; break;
      }
      case 'beg': {
        // hands together before the face; the voice is doing the same
        const q = S1(11, 0.03); arms(p, [1.12 + q, 0.98, 0.04, 1.78], [1.12 - q, 0.98, 0.04, 1.78]); p.headX = -0.16; p.headZ = 0.1; p.chestX += 0.14; H.cL = H.cR = 0.9; if (!this.gait) { p.hipLX = 1.32; p.hipRX = 1.32; p.knL = -2.62; p.knR = -2.62; p.anL = p.anR = 1.15; } o.lean = 0.12; break;
      }
      case 'carry': arms(p, [0.92, 0.34, 0.06, 0.92 + w * 0.02], [0.92, 0.34, 0.06, 0.92 - w * 0.02]); p.chestX -= 0.1; H.cL = H.cR = 0.7; H.L[1] = -1.2; H.R[1] = 1.2; break;
      case 'wave': H.cR = 0.05; H.R[2] = S1(9, 0.3); break;
      case 'cry': case 'cower': case 'pray': H.cL = H.cR = 0.5; break;
      case 'rage': case 'fight_stance': case 'mine': case 'hammer': case 'chop': case 'build': case 'saw': H.cL = H.cR = 1.5; break;
      case 'idle': case 'talk': case 'stand_guard': if (!moving && !s.pose && !s.sit && !s.wp && !s.hw && !this.flat && WHO[this.cls]) this.attitude(p, s, dt, o); break;
      default: break;
    }
    if (s.pose && s.pose !== null) { const q = { hands_clasped: 0.9, arms_crossed: 0.6, arms_behind_back: 0.8, thinking: 0.7, hug_self: 0.4 }[s.pose]; if (q) H.cL = H.cR = q; }
    if (s.held || s.hw) H.cR = Math.max(H.cR, s.hw ? 1.6 : 1.1);
    if (this.gait === 'hop') this.onOneLeg(p, s, dt, moving, o);
    void B;
    return o;
  }

  // what she does with herself when there is nothing to do: one thing for a while, then arms at her sides, then another
  attitude(p, s, dt, o) {
    const list = WHO[this.cls], em = s.em ? s.em[0] : null, H = this.hand;
    this.rest -= dt;
    if (this.rest <= 0) { if (this.att) { this.att = null; this.rest = 3 + Math.random() * 6; } else { let k = list[Math.floor(Math.random() * list.length)]; if (em === 'fear' || em === 'anxiety') k = 'clasped'; else if (em === 'joy' && Math.random() < 0.5) k = 'tiptoe'; else if (em === 'boredom') k = 'behind'; this.att = k; this.rest = 5 + Math.random() * 8; } }
    const A = this.att && ATTITUDES[this.att]; if (!A || s.em && s.em[1] > 0.55 && ['sadness', 'grief', 'fear', 'shame', 'anger'].includes(em)) return;
    A.p(p, this.t); if (A.dy) o.dy += A.dy(this.t); const h = A.h || [0, 0, 0], r = A.hr || h; H.L[0] = h[0]; H.L[1] = -h[1]; H.L[2] = -h[2]; H.R[0] = r[0]; H.R[1] = r[1]; H.R[2] = r[2]; H.cL = A.hr ? 0.3 : A.c; H.cR = A.c;
  }

  onOneLeg(p, s, dt, moving, o) {
    const left = this.m.legs.L, X = left ? 'L' : 'R', Y = left ? 'R' : 'L', g = left ? -1 : 1;
    p['hip' + Y + 'X'] = 1.5; p['kn' + Y] = -2.4; p['hip' + Y + 'Z'] = 0;
    if (moving) {
      this.hop = (this.hop + dt * (s.speed || 0) / 0.5) % 1000; const f = this.hop % 1, up = Math.sin(Math.PI * clamp((f - 0.28) / 0.72)), load = 1 - smooth(f / 0.28) * 1 + smooth((f - 0.86) / 0.14);
      o.dy = up * 1.9; p['hip' + X + 'X'] = lerp(0.42, -0.25, smooth(f / 0.3)) + up * 0.35; p['kn' + X] = -0.25 - 0.62 * clamp(load) - up * 0.4; p['an' + X] = 0.2; o.lean = 0.16 - up * 0.1;
      arms(p, [0.1 + up * 0.3, 0, 0.62 + up * 0.35, 0.5], [0.1 + up * 0.3, 0, 0.62 + up * 0.35, 0.5]);
    } else { const k = Math.sin(this.t * 1.7) * 0.06 + Math.sin(this.t * 4.3) * 0.02; p['kn' + X] = -0.1; p.pelvisZ = g * 0.1 + k; p.spineZ = -g * 0.07 - k * 1.4; arms(p, [0.05, 0, 0.3 + k * 2, 0.24], [0.05, 0, 0.3 - k * 2, 0.24], 0.7); }
  }

  // ---- how it holds itself, laid over whatever it is doing.  Returns more lean
  stance(p, s, moving, busy) {
    const c = this.cls, t = this.t;
    if (busy || s.dead || s.uncon) return 0;
    if (this.m.wide > 2.5) {
      // (a full skirt: the arms hang outside it, not through it)
      const a = this.m.arm.R || this.m.arm.L, L = a ? a.U + a.L : 8, x = this.m.j.shoulderR.position.x, k = Math.asin(clamp((this.m.wide + 0.55 - x) / L, 0, 0.7));
      if (p.shLX < 0.9 && p.elL < 0.9) p.shLZ = Math.min(p.shLZ, -k); if (p.shRX < 0.9 && p.elR < 0.9) p.shRZ = Math.max(p.shRZ, k);
    }
    if (c === 'nandroid') {
      if (moving && !this.gait) { p.shLZ -= 0.12; p.shRZ += 0.12; p.elL = Math.max(p.elL, 0.42); p.elR = Math.max(p.elR, 0.42); this.hand.L[0] = this.hand.R[0] = -0.5; this.hand.cL = this.hand.cR = 0.12; p.chestX -= 0.03; }
      else if (!s.sit && !this.att && !s.pose) { p.shLZ -= 0.05; p.shRZ += 0.05; this.hand.L[2] = 0.35; this.hand.R[2] = -0.35; this.hand.cL = this.hand.cR = 0.14; }
      if (!moving && !s.sit && !this.gait) { p.hipLZ = (p.hipLZ || 0) + 0.035; p.hipRZ = (p.hipRZ || 0) - 0.035; p.headZ = (p.headZ || 0) + Math.sin(t * 0.43 + 1) * 0.05; }
      return 0;
    }
    if (c === 'fembot') { if (!moving && !s.sit && !this.gait) { const k = Math.sin(t * 0.21 + (this.rest | 0)) > 0 ? 1 : -1; p.pelvisZ += 0.06 * k; p.spineZ -= 0.05 * k; if (k > 0) p.knL -= 0.14; else p.knR += -0.14; } return 0; }
    if (c === 'labor') {
      p.shLZ -= 0.16; p.shRZ += 0.16; p.elL = Math.max(p.elL, 0.36); p.elR = Math.max(p.elR, 0.36); p.hipLZ = (p.hipLZ || 0) - 0.05; p.hipRZ = (p.hipRZ || 0) + 0.05; p.shLY += 0.12; p.shRY -= 0.12;
      if (moving) { p.chestY *= 1.8; p.chestZ = Math.sin(this.m.phase || 0) * 0.05; } else { p.knL -= 0.06; p.knR -= 0.06; }
      return moving ? 0.1 : 0.05;
    }
    if (c === 'basic') { p.shLZ = Math.min(p.shLZ, -0.05); p.shRZ = Math.max(p.shRZ, 0.05); p.elL = Math.max(p.elL, 0.2); p.elR = Math.max(p.elR, 0.2); p.pelvisY *= 0.2; p.pelvisZ *= 0.2; return 0; }
    if (c === 'tracked') { p.shLX = Math.max(p.shLX, 0.35); p.shRX = Math.max(p.shRX, 0.35); p.elL = Math.max(p.elL, 0.9); p.elR = Math.max(p.elR, 0.9); p.shLZ -= 0.16; p.shRZ += 0.16; return 0; }
    return 0;
  }

  // ---- over the finished pose: stops, stutters, what is failing (j: the joints; ad: the snapshot's own of an android)
  after(j, dt, s, ad) {
    const c = this.cls, gl = clamp(ad.g || 0), ch = ad.c ?? 1, on = !(s.uncon || s.dead), t = this.t;
    if (this.flat && on) {
      // a servo has stops: it goes to one, and then to the next
      const q = (o, k, n) => { const v = o.rotation[k], id = n + k, step = 0.11, st = this.step[id] ?? (this.step[id] = v), want = Math.round(v / step) * step; const nx = st + clamp(want - st, -dt * 5.2, dt * 5.2); this.step[id] = nx; o.rotation[k] = nx; };
      for (const n of ['neck', 'head', 'chest', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR']) { const o = j[n]; if (!o) continue; q(o, 'x', n); if (n !== 'elbowL' && n !== 'elbowR') q(o, 'y', n); }
    }
    // a head gone heavy, an arm slow to follow: the cell is nearly flat
    if (on && ch < 0.16) { const k = 1 - ch / 0.16; j.head.rotation.x -= 0.34 * k + Math.sin(t * 0.8) * 0.05 * k; j.chest.rotation.x -= 0.12 * k; }
    // the current in the lattice: joints that jump, a head that ticks to one side; a nandroid's whole body rings with it
    if (gl > 0.08 && on || gl > 0.5) {
      const hard = { nandroid: 1.7, fembot: 1.05, basic: 0.8, labor: 0.4, tracked: 0.5 }[c] || 1;
      this.tw -= dt; if (this.tw <= 0) { this.tw = 0.05 + Math.random() * (gl > 0.45 ? 0.09 : 0.9 / Math.max(0.2, gl * 3)); for (let i = 0; i < 6; i++) this.twitch[i] = (Math.random() - 0.5) * 2 * gl * hard; }
      else for (let i = 0; i < 6; i++) this.twitch[i] *= Math.exp(-dt * (gl > 0.45 ? 4 : 11));
      const T = this.twitch, big = gl > 0.45 ? 1 : 0.6, buzz = gl > 0.35 ? Math.sin(t * 71) * 0.07 * gl * hard : 0;
      j.head.rotation.z += T[0] * 0.5 * big + buzz; j.head.rotation.y += T[1] * 0.7 * big; j.chest.rotation.y += T[2] * 0.16 * big + buzz * 0.4;
      j.shoulderL.rotation.x += T[3] * 0.7 * big + buzz; j.shoulderR.rotation.x += T[4] * 0.7 * big - buzz; j.shoulderL.rotation.z -= Math.abs(T[5]) * 0.6 * big * (gl > 0.45 ? 1 : 0.3); j.shoulderR.rotation.z += Math.abs(T[2]) * 0.6 * big * (gl > 0.45 ? 1 : 0.3); j.elbowL.rotation.x += Math.abs(T[4]) * 0.6 * big; j.elbowR.rotation.x += Math.abs(T[3]) * 0.6 * big;
    }
  }
}
export { ATTITUDES, TAU };
