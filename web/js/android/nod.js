// A head by itself - on a shelf, on a belt, in a machine, under somebody's arm, in the grass: what it does with what it has, which is a neck, or less.
//
//   new Nod(class, model, dice).step(dt, on, fear, worn, out, st, at, yaw)      out: [bowed forward, turned left, leaning left], in radians
//       st      {cam, camd: who is watching, how far off;  next: what is ahead of it;  stare: what it cannot look away from}
//       at, yaw where it is, which way it faces
//   .face, .talk, .eyes   what is to be seen in its face, whether its mouth goes, what it looks at
import { own, BUILD, ACTS, fresh, clear } from './mimes.js';
import { clamp } from './kit.js';

const NODS = {
  basic: [['still', 3], ['pan', 2.6], ['tick', 1.6], ['jerk', 0.6]], fembot: [['turn', 2], ['no', 1.3], ['strain', 1.6], ['tilt', 1], ['still', 0.8]], nandroid: [['peer', 2.2], ['yes', 1.4], ['no', 0.9], ['rock', 1.4], ['strain', 0.5], ['still', 0.4]], labor: [['still', 2], ['strain', 1.6], ['turn', 0.8], ['rock', 0.6]], tracked: [['pan', 2], ['still', 2], ['tick', 1]], errand: [['strain', 1.6], ['tick', 1.2], ['still', 1.4], ['rock', 0.8]],
};
// (its class's own fidgets; what its model was made for, as far as a head can do that by itself: a Docent's goes on showing people round, an Isolde's sings; whoever is
// near, watched; what is ahead, watched more.  worn: 2 its eyes are bound: it listens   3 its mouth: it cannot even say so)
export class Nod {
  constructor(cls, key, r) { this.r = r; this.L = NODS[cls] || NODS.basic; const o = own(cls, key); this.q = o.q * (BUILD[cls] || BUILD.basic).quick * (0.85 + r() * 0.3); this.step_ = (BUILD[cls] || BUILD.basic).step; this.jobs = o.m.filter((k) => ACTS[k]); this.k = 'still'; this.t = 0; this.len = r() * 3; this.x = [0, 0, 0]; this.v = [0, 0, 0]; this.s = r() < 0.5 ? 1 : -1; this.j = 0; this.P = fresh(); this.a = { s: 1, r: [r(), r(), r(), r()], T: 0, k: 0 }; this.face = null; this.talk = 0; this.eyes = null; }
  pick(fear, worn, st) {
    const r = this.r, L = this.L, near = st && st.cam && st.camd < 7.5 && worn !== 2 ? 2.6 : 0, job = this.jobs.length ? 4.2 - fear * 1.2 : 0, dread = st && st.next && worn !== 2 ? 1.6 * fear : 0, bound = worn === 2 ? 5 : 0; let x = r() * (L.reduce((a, q) => a + q[1] * (q[0] === 'strain' ? 0.5 + fear + (worn > 1 ? 1 : 0) : 1), 0) + near + job + dread + bound); this.k = 'still'; this.t = 0; this.len = 1.4 + r() * 4; this.s = r() < 0.5 ? 1 : -1;
    for (const [k, w] of [['watch', near], ['own', job], ['dread', dread], ['listen', bound]]) { x -= w; if (x <= 0 && w) { this.k = k; this.len = 2.5 + r() * 5; if (k === 'own') { this.what = this.jobs[r() < 0.6 ? 0 : Math.floor(r() * this.jobs.length)]; this.a.s = this.s; this.a.r = [r(), r(), r(), r()]; } return; } }
    for (const [k, w] of L) { x -= w * (k === 'strain' ? 0.5 + fear + (worn > 1 ? 1 : 0) : 1); if (x <= 0) { this.k = k; return; } }
  }
  step(dt, on, fear, worn, out, st, at, yaw) {
    this.t += dt; if (this.t > this.len) this.pick(fear, worn, st); const t = this.t * this.q, s = this.s, sm = Math.sin, T = [0, 0, 0], K = this.k; this.face = null; this.talk = 0; this.eyes = null; const to = (p, k) => { const dx = p[0] - at.x, dy = p[1] - at.y - 0.25, dz = p[2] - at.z, a = Math.atan2(-dx, -dz) - yaw; T[1] = clamp(Math.atan2(Math.sin(a), Math.cos(a)), -1, 1) * k; T[0] = -clamp(Math.atan2(dy, Math.hypot(dx, dz) + 0.1), -0.5, 0.6) * k; this.eyes = p; };
    if (!on) { T[0] = 0.12; T[2] = s * 0.05; } else if (st && st.stare && worn !== 2) { to(st.stare, 0.62); T[1] += 0.05 * sm(this.t * 17); this.face = [fear >= 1 ? (this.t % 3 < 1.6 ? 'scream' : 'gasp') : 'worried', 1]; } else if (K === 'own') { const P = clear(this.P); this.a.T += dt; ACTS[this.what](P, t, this.a); T[0] = P.n[0] + P.c[0] * 0.6; T[1] = P.n[1] + P.c[1] * 0.6; T[2] = P.n[2] + P.c[2]; if (P.e && P.e[0] !== 'neutral') this.face = P.e; this.talk = P.talk || 0; if (P.look === 'cam' && st && st.cam && st.camd < 9) this.eyes = st.cam; } else if (K === 'watch' && st && st.cam) { to(st.cam, 0.62); T[2] = 0.09 * s * sm(t * 0.6); } else if (K === 'dread' && st && st.next) { to(st.next, 0.6); T[0] -= 0.05; T[2] = 0.03 * sm(t * 23); this.face = ['scared', 1]; } else if (K === 'listen') { T[1] = 0.5 * s * sm(t * 0.7); T[2] = 0.26 * s; T[0] = -0.06; }
    else if (K === 'pan') { const n = Math.floor(t / 0.8) % 6; T[1] = [0, 0.5, 1, 1, 0.5, 0][n] * 0.42 * s; } else if (K === 'tick') T[2] = (Math.floor(t * 2.4) % 2 ? 0.14 : -0.02) * s; else if (K === 'jerk') T[1] = 0.3 * s * (t % 1.4 < 0.1 ? 1 : 0); else if (K === 'turn') T[1] = 0.4 * s * sm(t * 0.9); else if (K === 'no') T[1] = 0.24 * sm(t * 7) * Math.exp(-t * 0.35); else if (K === 'yes') T[0] = 0.16 * Math.max(0, sm(t * 6)) * Math.exp(-t * 0.3); else if (K === 'tilt') { T[2] = 0.24 * s; T[1] = 0.1 * s; }
    else if (K === 'peer') { const n = Math.floor(t * 1.5 + s); T[1] = (sm(n * 12.9) * 0.4); T[0] = sm(n * 7.1) * 0.12; } else if (K === 'rock') { T[2] = 0.13 * sm(t * 2.6); T[0] = 0.05 * sm(t * 5.2); } else if (K === 'strain') { const b = Math.max(0, sm(t * 1.9)); T[1] = 0.34 * s * b + 0.03 * sm(t * 41) * b; T[0] = -0.1 * b; T[2] = 0.1 * s * b; if (b > 0.4) this.face = ['gritted', 0.9]; }
    if (this.step_ && on && K === 'own') for (let i = 0; i < 3; i++) T[i] = Math.round(T[i] / 0.09) * 0.09;
    const L = worn ? 0.55 : 1, w = this.step_ ? 260 : 120, c = this.step_ ? 18 : 15, h = Math.min(dt, 0.035); this.j *= Math.exp(-dt * 4); for (let i = 0; i < 3; i++) { this.v[i] += ((clamp(T[i], -0.62, 0.62) * L - this.x[i]) * w - this.v[i] * c + (this.r() - 0.5) * this.j * 90) * h; this.x[i] = clamp(this.x[i] + this.v[i] * h, -0.6, 0.6); out[i] = this.x[i]; }
  }
}
