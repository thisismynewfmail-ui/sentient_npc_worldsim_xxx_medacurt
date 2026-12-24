// How the yard machines sound: heard before they are seen, and each of them known by it.  (index.js calls update every frame.)
//
//   ROUND[key]   every: how much ground (skin pixels) goes by between one footfall and the next;  fall(T, N, v, i): what a footfall is;
//                hum(T, N, v, G, m) -> seconds till the next of it: what goes on whether it walks or not
//
// T and N are the sound box's tone and noise (audio.js); v how near it is; G how it is going (model.js: _errand - v, k, work, fear ...).
const R = Math.random, KEEP = 3, FAR = 15;

const ROUND = {
  gibbet: { every: 13.3, fall(T, N, v, i) { N(300, 0.08, 0.34 * v, 1.2, 'lowpass'); N(1700, 0.02, 0.16 * v, 4); T(230 - (i % 3) * 20, 0.1, 0.04 * v, 'triangle', 0.8); }, hum(T, N, v) { if (R() < 0.7) N(1900 + R() * 1800, 0.02, 0.09 * v, 4); else T(470 + R() * 120, 0.3, 0.012 * v, 'sawtooth', 0.86); return 0.2 + R() * 0.5; } },
  glazier: { every: 2, fall(T, N, v) { N(480 + R() * 260, 0.035, 0.12 * v, 1.4); }, hum(T, N, v, G) { if (G.k < 0.3 && R() < 0.5) for (let i = 0; i < 4; i++) N(1500 + i * 120, 0.015, 0.07 * v, 5, 'bandpass', i * 0.06); return 1.2 + R() * 3; } },
  scour: { every: 3.5, fall(T, N, v) { N(1300 + R() * 300, 0.02, 0.1 * v, 3); N(240, 0.05, 0.1 * v, 1, 'lowpass'); }, hum(T, N, v, G) { T(78, 0.34, 0.07 * v, 'sine', 0.72); N(420 + R() * 300, 0.3, 0.07 * v, 1.2, 'bandpass', 0.16); return 0.95 - 0.45 * Math.max(G.work, G.k * 0.5); } },
  feeder: { every: 10.5, fall(T, N, v) { N(220, 0.12, 0.3 * v, 1, 'lowpass'); N(900, 0.22, 0.06 * v, 0.8, 'bandpass', 0.1); T(1180, 0.16, 0.012 * v, 'triangle', 1.24, 0.14); }, hum(T, N, v) { N(120, 0.09, 0.14 * v, 0.9, 'lowpass'); N(110, 0.08, 0.1 * v, 0.9, 'lowpass', 0.24); if (R() < 0.3) N(4200, 0.4, 0.03 * v, 0.8, 'highpass', 0.3); return 1.05; } },
  courier: { every: 13.5, fall(T, N, v) { T(150, 0.09, 0.07 * v, 'triangle', 1.9); N(1100, 0.025, 0.2 * v, 2.4); }, hum(T, N, v) { for (let i = 0; i < 3; i++) N(2100, 0.012, 0.1 * v, 6, 'bandpass', i * 0.05); return 2.2 + R() * 2.4; } },
  maw: { every: 5.3, fall(T, N, v) { N(140, 0.14, 0.42 * v, 1, 'lowpass'); N(2600, 0.14, 0.05 * v, 0.7, 'highpass', 0.05); }, hum(T, N, v, G) { T(44, 0.8, 0.07 * v, 'sawtooth', 1.05); N(300 + R() * 200, 0.3, 0.05 * v, 1, 'bandpass', R() * 0.3); return 0.75 - 0.2 * G.work; } },
  vigil: { hum(T, N, v, G) { const f = 104 + Math.min(40, Math.abs(G.v) * 0.7); T(f, 0.62, 0.028 * v, 'sawtooth', 1.01); T(f * 1.507, 0.6, 0.014 * v, 'sawtooth', 0.99); N(820, 0.6, 0.07 * v, 0.7); return 0.42; } },
  lung: { hum(T, N, v, G) { const q = 1.35 / (1 + G.fear); N(520, q, 0.13 * v, 0.7); N(340, q * 1.1, 0.12 * v, 0.7, 'bandpass', q * 1.15); if (R() < 0.35) T(82, 0.8, 0.02 * v, 'sawtooth', 1.3, 0.3); return q * 2.5; } },
  bearer: { every: 7.3, fall(T, N, v) { N(96, 0.2, 0.44 * v, 1, 'lowpass'); T(300, 0.22, 0.014 * v, 'sine', 0.6); }, hum(T, N, v) { N(1500 + R() * 500, 0.014, 0.08 * v, 6); return 1.6 + R() * 3.4; } },
  scaffold: { every: 12, fall(T, N, v) { N(1900, 0.03, 0.24 * v, 4); N(210, 0.12, 0.3 * v, 1, 'lowpass', 0.01); T(520, 0.2, 0.024 * v, 'triangle', 0.98, 0.02); }, hum(T, N, v) { T(190 + R() * 50, 0.34, 0.012 * v, 'sawtooth', 0.8); return 2.4 + R() * 3; } },
  gullet: { every: 6, fall(T, N, v) { N(760, 0.22, 0.09 * v, 0.8); N(2900, 0.02, 0.05 * v, 6, 'bandpass', 0.05); }, hum(T, N, v) { T(150, 0.34, 0.06 * v, 'sine', 0.5); N(520, 0.16, 0.06 * v, 1.6, 'bandpass', 0.2); return 1.9 + R() * 2; } },
  reaper: { every: 3.2, fall(T, N, v) { N(2300, 0.014, 0.12 * v, 5); N(300, 0.04, 0.08 * v, 1, 'lowpass'); }, hum(T, N, v, G) { T(58 + G.work * 16, 0.1, 0.06 * v, 'sawtooth', 0.9); if (G.work > 0.4 && R() < 0.5) N(3400, 0.06, 0.09 * v, 2.4); return 0.17 - 0.05 * G.work; } },
  knacker: { every: 15, fall(T, N, v) { N(120, 0.2, 0.5 * v, 1, 'lowpass'); for (let i = 0; i < 3; i++) N(3000 + R() * 1200, 0.02, 0.09 * v, 8, 'bandpass', 0.06 + i * 0.07); }, hum(T, N, v, G) { N(760 + R() * 200, 0.03, 0.12 * v, 3); if (R() < 0.4) N(620, 0.03, 0.1 * v, 3, 'bandpass', 0.13); return (G.k > 0.4 ? 0.7 : 2) + R() * 2; } },
  pall: { every: 3.4, fall(T, N, v) { N(430 + R() * 160, 0.16, 0.08 * v, 0.9); }, hum(T, N, v) { T(66 + R() * 16, 0.7, 0.024 * v, 'sawtooth', 1.24); return 2.2 + R() * 3.4; } },
  larder: { every: 4.4, fall(T, N, v) { N(1700 + R() * 400, 0.018, 0.09 * v, 3); }, hum(T, N, v) { T(50, 0.95, 0.06 * v, 'triangle', 1); T(100.6, 0.95, 0.016 * v, 'sine', 1); if (R() < 0.07) for (const t of [0.1, 0.34, 0.6]) N(260, 0.05, 0.3 * v, 1.4, 'lowpass', t); return 0.86; } },
  wheel: { every: 5, fall(T, N, v, i) { N(380, 0.05, 0.24 * v, 1.6); if (i % 4 === 0) T(88 + (i % 8) * 3, 0.5, 0.034 * v, 'sawtooth', 1.12); }, hum(T, N, v, G) { if (G.k < 0.3) T(104, 0.6, 0.014 * v, 'sawtooth', 0.84); return 2 + R() * 2.6; } },
  clinker: { every: 5, fall(T, N, v) { N(2600 + R() * 500, 0.1, 0.09 * v, 1.2); }, hum(T, N, v) { N(230, 0.6, 0.09 * v, 0.7, 'lowpass'); if (R() < 0.6) N(2200 + R() * 1600, 0.018, 0.1 * v, 5, 'bandpass', R() * 0.4); return 0.45; } },
  choir: { every: 8, fall(T, N, v) { N(150, 0.24, 0.2 * v, 1, 'lowpass'); }, hum(T, N, v, G) { if (G.work < 0.3 && R() < 0.4) { const f = [196, 220, 233, 262, 294][Math.floor(R() * 5)]; T(f, 1.5, 0.012 * v, 'triangle', 0.985); T(f * 1.004, 1.5, 0.006 * v, 'sawtooth', 0.985); } else T(760, 0.2, 0.01 * v, 'triangle', 1.2); return 1.6 + R() * 3; } },
  paviour: { every: 5, fall(T, N, v) { N(90, 0.34, 0.3 * v, 0.9, 'lowpass'); N(1000 + R() * 600, 0.05, 0.08 * v, 2); }, hum(T, N, v) { T(42, 0.12, 0.09 * v, 'sawtooth', 0.86); return 0.15; } },
  // (the twelve of the great works)
  overseer: { every: 9, fall(T, N, v) { N(900, 0.05, 0.06 * v, 2); }, hum(T, N, v, G) { if (R() < 0.6) N(2600 + R() * 1400, 0.012, 0.1 * v, 7); else T(660 + R() * 200, 0.4, 0.008 * v, 'triangle', 0.98); return G.work > 0.3 ? 0.24 : 0.5 + R() * 1.4; } },
  stoker: { every: 6, fall(T, N, v) { N(110, 0.16, 0.44 * v, 1, 'lowpass'); N(1300, 0.03, 0.1 * v, 3); }, hum(T, N, v, G) { N(180, 0.7, 0.16 * v, 0.7, 'lowpass'); if (R() < 0.5) N(2400 + R() * 1800, 0.016, 0.1 * v, 5, 'bandpass', R() * 0.5); return 0.5 - 0.15 * G.work; } },
  gibbon: { every: 22, fall(T, N, v, i) { N(1500, 0.03, 0.2 * v, 3); T(210 + (i % 2) * 40, 0.5, 0.03 * v, 'sawtooth', 0.8); }, hum(T, N, v) { T(90 + R() * 30, 0.6, 0.014 * v, 'sawtooth', 1.1); return 1.6 + R() * 2.6; } },
  shears: { every: 9.5, fall(T, N, v) { N(1900, 0.025, 0.16 * v, 4); }, hum(T, N, v, G) { N(3400, 0.05, 0.1 * v, 3, 'highpass'); N(2700, 0.05, 0.1 * v, 4, 'bandpass', 0.09); return G.work > 0.3 ? 0.5 : 1.8 + R() * 2.4; } },
  hod: { every: 6.5, fall(T, N, v) { N(150, 0.12, 0.3 * v, 1, 'lowpass'); N(1100 + R() * 900, 0.05, 0.07 * v, 2, 'bandpass', 0.04); }, hum(T, N, v) { for (let i = 0; i < 2 + R() * 3; i++) N(800 + R() * 1400, 0.03, 0.07 * v, 3, 'bandpass', i * 0.09 * R()); return 1.1 + R() * 1.8; } },
  looker: { every: 11, fall(T, N, v) { N(2100, 0.016, 0.08 * v, 5); }, hum(T, N, v, G) { T(300 + Math.min(60, Math.abs(G.v)), 0.5, 0.01 * v, 'sine', 1.0); if (R() < 0.45) { N(3000, 0.012, 0.12 * v, 7); N(2600, 0.012, 0.1 * v, 7, 'bandpass', 0.06); } return 0.45; } },
  scribe: { every: 5, fall(T, N, v) { N(3200, 0.12, 0.05 * v, 0.8, 'highpass'); }, hum(T, N, v, G) { const s = G.act === 'write' ? 1 : 0.6; N(1700 + R() * 900, 0.014, 0.16 * v * s, 4); if (R() < 0.05) { T(1568, 0.7, 0.03 * v, 'sine', 0.998); N(900, 0.2, 0.1 * v, 1.4, 'bandpass', 0.2); return 0.6; } return 0.075 + R() * 0.12; } },
  mastiff: { every: 4.5, fall(T, N, v) { N(700, 0.04, 0.2 * v, 1.6); }, hum(T, N, v, G) { for (let i = 0; i < 3; i++) N(2300 + i * 200, 0.016, 0.08 * v, 5, 'bandpass', i * 0.07); T(58 + G.anger * 30, 0.4, 0.05 * v, 'sawtooth', 1.1); return 0.46; } },
  maestro: { every: 8, fall(T, N, v) { N(500, 0.05, 0.14 * v, 2); }, hum(T, N, v, G) { N(1500, 0.02, 0.18 * v, 6); if (R() < 0.3) { const f = [147, 175, 196, 220, 262][Math.floor(R() * 5)]; T(f, 0.9, 0.016 * v, 'triangle', 0.99); } return G.act === 'cheer' ? 0.66 : 1.0; } },
  gleaner: { every: 1.6, fall(T, N, v) { N(2200 + R() * 900, 0.012, 0.12 * v, 5); }, hum(T, N, v, G) { if (G.k < 0.3) for (let i = 0; i < 4; i++) N(1900 + i * 130, 0.012, 0.06 * v, 5, 'bandpass', i * 0.07); return 0.9 + R() * 1.6; } },
  milliner: { every: 7, fall(T, N, v) { N(1600, 0.03, 0.08 * v, 3); }, hum(T, N, v) { T(1900 + R() * 900, 0.18, 0.01 * v, 'triangle', 0.98); N(4200, 0.1, 0.03 * v, 0.9, 'highpass'); return 0.8 + R() * 2; } },
  drayman: { every: 7, fall(T, N, v, i) { N(260, 0.07, 0.24 * v, 1.2, 'lowpass'); if (i % 3 === 0) T(96, 0.4, 0.04 * v, 'sawtooth', 1.14); }, hum(T, N, v) { T(120 + R() * 40, 0.5, 0.016 * v, 'sawtooth', 0.86); return 1.8 + R() * 2.6; } },
  courser: { every: 6.8, fall(T, N, v) { N(1600, 0.02, 0.2 * v, 4); N(260, 0.06, 0.14 * v, 1.2, 'lowpass'); }, hum(T, N, v, G) { T(62, 1.3, 0.05 * v, 'sine', 1.0 + G.anger * 0.2); T(93.3, 1.3, 0.024 * v, 'sine', 0.995); return 1.0; } },
};

export class YardSound {
  constructor(game) { this.game = game; this.near = []; this.t = 0; this.st = new WeakMap(); }
  update(dt) {
    const g = this.game, au = g.audio; if (!au || !au.ctx || !g.entities || !g.player) return;
    this.t -= dt; if (this.t <= 0) {
      // (the nearest few: a street of them would be only noise)
      this.t = 0.35; const p = g.player.pos, L = []; for (const [, e] of g.entities.map) { const m = e.model, k = m && m.go && m.P && m.P.torso && m.P.torso.errand && m.looks && m.looks.body ? m.looks.body.key : null; if (!k || !ROUND[k] || !e.pos && !m.group) continue; const q = e.pos || [m.group.position.x, m.group.position.y, m.group.position.z], x = q.x ?? q[0], y = q.y ?? q[1], z = q.z ?? q[2], d = Math.hypot(x - p[0], y - p[1], z - p[2]); if (d < FAR) L.push([d, m, ROUND[k]]); }
      L.sort((a, b) => a[0] - b[0]); this.near = L.slice(0, KEEP);
    }
    if (!this.near.length) return; const T = (...a) => au._tone(...a), N = (...a) => au._burst(...a);
    for (const [d, m, S] of this.near) {
      const G = m.go; if (!G || m.power < 0.1) continue; let s = this.st.get(m); if (!s) this.st.set(m, s = { i: 0, n: 0.3 + R() });
      const v = Math.max(0, 1 - d / FAR) ** 1.6 * 0.8, i = S.every ? Math.floor(G.gone / S.every) : 0; if (i !== s.i) { s.i = i; if (G.k > 0.4) S.fall(T, N, v, i); } s.n -= dt; if (s.n <= 0) s.n = Math.max(0.12, S.hum(T, N, v, G, m));
    }
  }
}
export const SOUND_KEYS = Object.keys(ROUND);
