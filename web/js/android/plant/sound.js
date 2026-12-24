// What a plant sounds like: a hum one feels in the floor, and on top of it every machine's own noises, as they happen and as far off as they are.
//   play(audio, name, v, dur)   v: how loud here, 0..1.5
//   Hum                         the floor of it: one voice, louder the nearer the middle
const S = {
  clamp: (a, v) => { a._burst(1500, 0.05, 0.6 * v, 3); a._tone(120, 0.12, 0.3 * v, 'square', 0.6); a._burst(420, 0.12, 0.6 * v, 1.2, 'bandpass', 0.04); },
  thud: (a, v) => { a._tone(62, 0.3, 0.6 * v, 'sine', 0.5); a._burst(180, 0.16, 0.7 * v, 0.8, 'lowpass'); },
  stamp: (a, v) => { a._burst(900, 0.04, 0.7 * v, 2); a._tone(90, 0.16, 0.5 * v, 'square', 0.5); a._burst(300, 0.14, 0.6 * v, 1, 'lowpass', 0.02); },
  shutter: (a, v) => { for (let i = 0; i < 12; i++) a._burst(700 + i * 40, 0.05, 0.34 * v, 2, 'bandpass', i * 0.085); a._tone(74, 1.1, 0.14 * v, 'sawtooth', 1.2); },
  ratchet: (a, v) => { for (let i = 0; i < 7; i++) a._burst(2300, 0.018, 0.4 * v, 6, 'bandpass', i * 0.07); },
  hydraulic: (a, v) => { a._sweep ? a._sweep(900, 300, 0.8, 0.22 * v, 1.2) : a._burst(600, 0.7, 0.25 * v, 0.8); a._tone(58, 0.8, 0.2 * v, 'sawtooth', 1.4); },
  wrench: (a, v) => { a._tone(210, 0.4, 0.26 * v, 'sawtooth', 0.4); a._burst(2200, 0.3, 0.5 * v, 2); a._burst(600, 0.3, 0.6 * v, 0.8); },
  zap: (a, v) => { for (let i = 0; i < 9; i++) a._burst(2600 + Math.random() * 2600, 0.03, 0.6 * v, 4, 'bandpass', i * 0.05); a._tone(100, 0.5, 0.3 * v, 'square', 0.95); },
  winch: (a, v) => { a._tone(88, 1.7, 0.2 * v, 'sawtooth', 1.35); for (let i = 0; i < 14; i++) a._burst(1300, 0.02, 0.26 * v, 4, 'bandpass', i * 0.12); },
  clank: (a, v) => { a._burst(1100, 0.08, 0.7 * v, 3); a._tone(330, 0.5, 0.16 * v, 'triangle', 0.98); a._tone(497, 0.4, 0.1 * v, 'triangle', 0.98); a._burst(240, 0.12, 0.6 * v, 1, 'lowpass'); },
  strap: (a, v) => { a._burst(1700, 0.09, 0.4 * v, 0.8); a._burst(500, 0.05, 0.4 * v, 1.4, 'bandpass', 0.1); },
  rip: (a, v) => { a._burst(2100, 0.22, 0.5 * v, 0.6); a._burst(3600, 0.12, 0.3 * v, 0.8, 'highpass', 0.06); },
  rattle: (a, v) => { for (let i = 0; i < 16; i++) a._burst(900 + Math.random() * 1800, 0.03, 0.4 * v, 3, 'bandpass', i * 0.05); },
  servo: (a, v) => { a._tone(420, 0.34, 0.07 * v, 'sawtooth', 1.5); a._tone(280, 0.3, 0.06 * v, 'square', 0.7, 0.3); },
  door: (a, v) => { a._burst(300, 0.4, 0.5 * v, 0.7, 'lowpass'); a._tone(140, 0.5, 0.1 * v, 'sawtooth', 0.7); a._burst(900, 0.06, 0.6 * v, 2, 'bandpass', 0.42); },
  whoosh: (a, v) => { a._burst(420, 0.9, 0.6 * v, 0.5, 'lowpass'); a._burst(1400, 0.5, 0.2 * v, 0.5, 'bandpass', 0.06); },
  stab: (a, v) => { a._burst(3000, 0.05, 0.5 * v, 2, 'highpass'); a._tone(700, 0.12, 0.12 * v, 'sawtooth', 0.4); a._burst(260, 0.1, 0.5 * v, 1, 'lowpass', 0.03); },
  gurgle: (a, v) => { for (let i = 0; i < 12; i++) a._tone(170 + Math.random() * 240, 0.12, 0.12 * v, 'sine', 1.5, i * 0.16); },
  suck: (a, v) => { a._burst(700, 0.7, 0.36 * v, 1.6); for (let i = 0; i < 4; i++) a._tone(260 + i * 60, 0.1, 0.1 * v, 'sine', 0.6, i * 0.12); },
  snap: (a, v) => { a._burst(2700, 0.035, 0.8 * v, 3); a._burst(700, 0.09, 0.8 * v, 1.2, 'bandpass', 0.01); a._tone(180, 0.1, 0.3 * v, 'square', 0.5); },
  scan: (a, v) => { a._tone(520, 1.6, 0.05 * v, 'sine', 1.9); a._tone(523, 1.6, 0.05 * v, 'sine', 1.92); },
  buzzer: (a, v) => { a._tone(196, 0.42, 0.13 * v, 'square', 1); a._tone(208, 0.42, 0.1 * v, 'square', 1); },
  steam: (a, v) => { a._burst(3800, 1.3, 0.4 * v, 0.5, 'highpass'); a._burst(1800, 0.7, 0.2 * v, 0.5); },
  grind: (a, v, d = 3) => { for (let i = 0; i < d * 7; i++) a._burst(1200 + Math.random() * 1700, 0.12, 0.24 * v, 1.4, 'bandpass', i * 0.14); a._tone(96, d, 0.12 * v, 'sawtooth', 1.05); },
  clatter: (a, v) => { for (let i = 0; i < 7; i++) { a._burst(500 + Math.random() * 1500, 0.05, 0.5 * v, 2.4, 'bandpass', i * 0.07 + Math.random() * 0.05); } a._burst(200, 0.2, 0.5 * v, 0.8, 'lowpass'); },
  iris: (a, v) => { a._burst(1900, 0.06, 0.4 * v, 5); a._tone(880, 0.2, 0.05 * v, 'sine', 0.7); }, shutterclick: (a, v) => { a._burst(2600, 0.02, 0.7 * v, 6); a._burst(1500, 0.03, 0.6 * v, 4, 'bandpass', 0.06); },
  horn: (a, v) => { a._tone(146, 0.9, 0.18 * v, 'sawtooth', 1); a._tone(110, 0.9, 0.16 * v, 'square', 1); },
  saw: (a, v, d = 1) => { a._tone(620, d, 0.12 * v, 'sawtooth', 0.86); a._tone(934, d, 0.07 * v, 'square', 0.9); a._burst(3400, d, 0.3 * v, 1.2); },
  pop: (a, v) => { a._tone(240, 0.07, 0.4 * v, 'sine', 2.6); a._burst(1200, 0.03, 0.5 * v, 2, 'bandpass', 0.02); a._burst(500, 0.08, 0.3 * v, 1, 'lowpass', 0.04); },
  clonk: (a, v) => { a._burst(620, 0.05, 0.6 * v, 2.6); a._tone(210, 0.12, 0.2 * v, 'triangle', 0.8); a._burst(180, 0.09, 0.5 * v, 1, 'lowpass', 0.01); },
  clang: (a, v) => { a._burst(1500, 0.05, 0.7 * v, 3); a._tone(262, 1.2, 0.18 * v, 'triangle', 0.994); a._tone(417, 0.9, 0.12 * v, 'triangle', 0.993); a._tone(688, 0.5, 0.07 * v, 'triangle', 0.99); },
  bell: (a, v) => { a._tone(784, 1.6, 0.16 * v, 'sine', 0.998); a._tone(1571, 0.8, 0.07 * v, 'sine', 0.998); a._burst(3000, 0.02, 0.3 * v, 4); },
  snip: (a, v) => { a._burst(4200, 0.03, 0.6 * v, 4, 'highpass'); a._tone(1900, 0.09, 0.09 * v, 'triangle', 0.7, 0.02); a._burst(2400, 0.03, 0.5 * v, 5, 'bandpass', 0.06); },
  heart: (a, v) => { for (const t of [0, 0.3]) { a._tone(54, 0.16, 0.6 * v, 'sine', 0.7, t); a._burst(130, 0.1, 0.4 * v, 1, 'lowpass', t); } },
  breathe: (a, v) => { a._burst(330, 2.2, 0.42 * v, 0.6, 'lowpass'); a._burst(900, 1.5, 0.12 * v, 0.7, 'bandpass', 0.3); },
  bubble: (a, v) => { for (let i = 0; i < 6; i++) a._tone(300 + Math.random() * 500, 0.08, 0.1 * v, 'sine', 1.8, i * 0.13 + Math.random() * 0.06); },
  // d: which note (the scale nobody sings in)
  voice: (a, v, d = 0) => { const f = 174.6 * Math.pow(2, [0, 2, 3, 7, 8, 12, 14, 15][((d | 0) % 8 + 8) % 8] / 12); a._tone(f, 1.0, 0.13 * v, 'sawtooth', 0.992); a._tone(f * 2.01, 0.8, 0.05 * v, 'sine', 0.996, 0.05); a._burst(f * 4.4, 0.5, 0.1 * v, 6); },
  chord: (a, v, d = 0) => { const L = [[0, 3, 7, 12], [-2, 3, 8, 11], [0, 2, 7, 14], [-5, 0, 3, 7]][((d | 0) % 4 + 4) % 4]; for (const n of L) { const f = 174.6 * Math.pow(2, n / 12); a._tone(f, 1.7, 0.09 * v, 'sawtooth', 0.996); a._tone(f * 1.004, 1.7, 0.06 * v, 'triangle', 0.996); } a._burst(700, 1.4, 0.08 * v, 1); },
  engine: (a, v) => { for (let i = 0; i < 8; i++) { a._tone(70, 0.1, 0.4 * v, 'square', 0.6, i * 0.16); a._burst(500, 0.05, 0.3 * v, 2, 'bandpass', i * 0.16 + 0.07); } },
  tannoy: (a, v) => { a._tone(523, 0.5, 0.12 * v, 'sine', 0.999); a._tone(392, 0.8, 0.12 * v, 'sine', 0.999, 0.45); a._burst(1500, 1.6, 0.08 * v, 1.2, 'bandpass', 1.2); },
  bark: (a, v) => { a._tone(210, 0.13, 0.4 * v, 'sawtooth', 0.55); a._burst(800, 0.09, 0.6 * v, 1.6); a._burst(2100, 0.05, 0.4 * v, 3, 'bandpass', 0.03); },
  growl: (a, v) => { a._tone(64, 1.2, 0.3 * v, 'sawtooth', 1.1); a._burst(260, 1.1, 0.4 * v, 1.4, 'lowpass'); }, whet: (a, v) => { for (let i = 0; i < 3; i++) { a._burst(5200, 0.24, 0.3 * v, 2, 'highpass', i * 0.42); a._tone(2600, 0.3, 0.05 * v, 'triangle', 1.2, i * 0.42); } },
  tinkle: (a, v) => { [2300, 2900, 2600, 3400].forEach((f, i) => a._tone(f, 0.16, 0.07 * v, 'sine', 0.98, i * 0.07)); },
  teletype: (a, v) => { for (let i = 0; i < 22; i++) a._burst(1700 + (i % 3) * 300, 0.016, 0.34 * v, 5, 'bandpass', i * 0.075 + Math.random() * 0.02); },
  chime: (a, v) => { [659, 988, 1319].forEach((f, i) => a._tone(f, 1.8, 0.08 * v, 'sine', 0.995, i * 0.14)); },
  creak: (a, v) => { a._tone(92, 1.2, 0.2 * v, 'sawtooth', 1.24); a._tone(141, 1.0, 0.1 * v, 'sawtooth', 0.86, 0.1); },
  crunch: (a, v) => { for (let i = 0; i < 9; i++) a._burst(300 + Math.random() * 1100, 0.09, 0.8 * v, 1, 'bandpass', i * 0.045); a._tone(54, 0.5, 0.7 * v, 'sine', 0.6); a._burst(3000, 0.1, 0.4 * v, 2, 'highpass', 0.05); },
  shred: (a, v, d = 3) => { for (let i = 0; i < d * 9; i++) { a._burst(400 + Math.random() * 1500, 0.11, 0.55 * v, 1.2, 'bandpass', i * 0.11); if (i % 3 === 0) a._burst(2600 + Math.random() * 1500, 0.05, 0.4 * v, 3, 'bandpass', i * 0.11 + 0.03); } a._tone(48, d, 0.34 * v, 'sawtooth', 1.02); },
  hum: (a, v) => { a._tone(100, 1.1, 0.12 * v, 'square', 1); }, weld: (a, v) => { for (let i = 0; i < 9; i++) a._burst(4200, 0.05, 0.24 * v, 3, 'bandpass', i * 0.08); },
  sizzle: (a, v) => { a._burst(4600, 1.6, 0.5 * v, 0.6, 'highpass'); for (let i = 0; i < 8; i++) a._burst(1400 + Math.random() * 1500, 0.05, 0.3 * v, 3, 'bandpass', Math.random() * 1.3); },
  pour: (a, v, d = 7) => { a._burst(240, d, 0.7 * v, 0.5, 'lowpass'); a._burst(2600, d, 0.16 * v, 0.6, 'highpass'); for (let i = 0; i < d * 3; i++) a._burst(900 + Math.random() * 900, 0.08, 0.2 * v, 2, 'bandpass', Math.random() * d); },
  anvil: (a, v) => { a._burst(1900, 0.03, 0.9 * v, 4); a._tone(1180, 0.9, 0.18 * v, 'triangle', 0.997); a._tone(1765, 0.6, 0.1 * v, 'triangle', 0.996); a._tone(66, 0.22, 0.7 * v, 'sine', 0.5); },
  stopall: (a, v) => { a._tone(120, 2.6, 0.4 * v, 'sawtooth', 0.18); a._tone(80, 2.8, 0.4 * v, 'square', 0.2); a._burst(300, 0.4, 0.6 * v, 0.8, 'lowpass', 2.2); }, startall: (a, v) => { a._tone(34, 2.6, 0.4 * v, 'sawtooth', 3.4); a._tone(24, 2.8, 0.3 * v, 'square', 3.6); for (let i = 0; i < 5; i++) a._burst(700, 0.08, 0.5 * v, 2, 'bandpass', 0.4 + i * 0.34); },
};
export function play(a, name, v = 1, dur) { const f = S[name]; if (!f || !a || !a.ensure || v < 0.02) return; if (!a.ensure()) { if (!a.ctx) return; } try { f(a, Math.min(1.5, v), dur); } catch (e) { /* a sound less */ } }
export const NAMES = Object.keys(S);

export class Hum {
  constructor(audio) { this.a = audio; this.n = null; this.g = 0; }
  _make() { const a = this.a; if (!a || !a.ctx || !(a.sfx || a.master)) return null; const c = a.ctx, out = c.createGain(), lp = c.createBiquadFilter(); out.gain.value = 0; lp.type = 'lowpass'; lp.frequency.value = 170; lp.connect(out); out.connect(a.sfx || a.master); const O = [[36.7, 'sawtooth', 0.5], [55.3, 'sawtooth', 0.32], [73.6, 'square', 0.12]].map(([f, t, g]) => { const o = c.createOscillator(), k = c.createGain(); o.type = t; o.frequency.value = f; k.gain.value = g; o.connect(k); k.connect(lp); o.start(); return o; }); const L = c.createOscillator(), lg = c.createGain(); L.frequency.value = 0.31; lg.gain.value = 40; L.connect(lg); lg.connect(lp.frequency); L.start(); return { out, O: [...O, L] }; }
  set(k) { this.g = k; if (k > 0.002 && !this.n) this.n = this._make(); if (this.n) { const c = this.a.ctx; try { this.n.out.gain.setTargetAtTime(k * 0.34, c.currentTime, 0.35); } catch (e) { this.n.out.gain.value = k * 0.34; } if (k <= 0.002 && this.n.out.gain.value < 0.002) this.stop(); } }
  stop() { if (!this.n) return; for (const o of this.n.O) { try { o.stop(); } catch (e) { /* stopped */ } } try { this.n.out.disconnect(); } catch (e) { /* gone */ } this.n = null; }
}
