// Procedural sound: everything is synthesised (noise bursts, filtered tones), no audio files.
import { strHash, clamp } from './util.mjs';

// The factory's two landmarks (CLIENT 8.4: the Heart, the Lung) and its effects through the decks: a landmark heard at
// base x (1 - d / R) and halved for every deck boundary between it and the camera; an effect on a deck the camera cannot
// see is heard 9 dB quieter a boundary (CLIENT 8.1)
export function landmarkGain(base, d, R, decks = 0) {
  if (!Number.isFinite(base) || !Number.isFinite(d) || !(R > 0)) return 0;
  const n = Number.isFinite(decks) ? Math.max(0, Math.min(3, Math.round(decks))) : 0;
  return Math.max(0, base) * clamp(1 - d / R) * Math.pow(0.5, n);
}
const fin4 = (a, b, c, d) => Number.isFinite(a) && Number.isFinite(b) && Number.isFinite(c) && Number.isFinite(d);
const loudOk = (g) => g > 0 && g < Infinity;                       // (a gain a sound card takes: positive and finite)
export function deckGain(decks) {
  const n = Number.isFinite(decks) ? Math.max(0, Math.min(3, Math.round(decks))) : 0;
  return Math.pow(10, (-9 * n) / 20);
}

const MAT = {
  stone: [1800, 0.08, 0.5], wood: [700, 0.09, 0.6], dirt: [400, 0.1, 0.5], grass: [900, 0.1, 0.35], sand: [2600, 0.12, 0.3], gravel: [1500, 0.12, 0.5],
  metal: [2600, 0.12, 0.7], glass: [3400, 0.15, 0.5], cloth: [600, 0.08, 0.25], leaves: [2200, 0.1, 0.3], snow: [1200, 0.12, 0.25], plant: [1800, 0.07, 0.25],
  water: [500, 0.2, 0.4],
};

export class Audio {
  constructor(game) {
    this.game = game;
    this.ctx = null;
    this.master = null;
    this.vol = { master: 0.8, music: 0.5, effects: 0.8, voices: 0.8 };
    this.ambience = null;
    const unlock = () => { this.ensure(); window.removeEventListener('pointerdown', unlock); window.removeEventListener('keydown', unlock); };
    window.addEventListener('pointerdown', unlock);
    window.addEventListener('keydown', unlock);
  }

  setVolumes(v) { Object.assign(this.vol, v || {}); if (this.master) this.master.gain.value = this.vol.master; }

  ensure() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return true; }
    try {
      this.ctx = new (window.AudioContext || window.webkitAudioContext)();
      this.master = this.ctx.createGain();
      this.master.gain.value = this.vol.master;
      this.master.connect(this.ctx.destination);
      const len = this.ctx.sampleRate * 2;
      this.noise = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
      const d = this.noise.getChannelData(0);
      for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
      this._ambience();
      return true;
    } catch (e) { return false; }
  }

  // (every primitive is silent - never a thrown error - for a value no sound card takes: a junk effect stays quiet)
  _burst(freq, dur, gain, q = 1, type = 'bandpass', delay = 0) {
    if (!this.ctx || !loudOk(gain) || !fin4(freq, dur, q, delay) || !(dur > 0)) return;
    const t = this.ctx.currentTime + delay;
    const src = this.ctx.createBufferSource();
    src.buffer = this.noise;
    src.playbackRate.value = 0.8 + Math.random() * 0.4;
    const f = this.ctx.createBiquadFilter();
    f.type = type; f.frequency.value = freq; f.Q.value = q;
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(gain * this.vol.effects, t + 0.005);
    g.gain.exponentialRampToValueAtTime(0.0005, t + dur);
    src.connect(f); f.connect(g); g.connect(this.master);
    src.start(t, Math.random()); src.stop(t + dur + 0.05);
  }

  _tone(freq, dur, gain, type = 'sine', slide = 0, delay = 0) {
    if (!this.ctx || !loudOk(gain) || !fin4(freq, dur, slide, delay) || !(dur > 0) || !(freq > 0)) return;
    const t = this.ctx.currentTime + delay;
    const o = this.ctx.createOscillator();
    o.type = type; o.frequency.setValueAtTime(freq, t);
    if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(20, freq * slide), t + dur);
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(gain * this.vol.effects, t + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0005, t + dur);
    o.connect(g); g.connect(this.master);
    o.start(t); o.stop(t + dur + 0.05);
  }

  step(mat, loud = 1) { const m = MAT[mat] || MAT.stone; this._burst(m[0] * (0.8 + Math.random() * 0.4), m[1], m[2] * 0.35 * loud, 1.2); }
  hit(mat, loud = 1) { const m = MAT[mat] || MAT.stone; this._burst(m[0], 0.06, m[2] * 0.4 * loud, 2); }
  breakBlock(mat, loud = 1) { const m = MAT[mat] || MAT.stone; this._burst(m[0] * 0.7, 0.25, m[2] * 0.7 * loud, 0.8); this._burst(m[0] * 1.4, 0.15, m[2] * 0.3 * loud, 1, 'bandpass', 0.04); }
  // a kettle, a vent, a fire that has been fed: a soft rush of air
  breath(loud = 1) { this._burst(2600, 0.5, 0.12 * loud, 0.6, 'highpass'); this._burst(900, 0.35, 0.08 * loud, 0.8, 'bandpass', 0.05); }
  place(mat) { const m = MAT[mat] || MAT.stone; this._burst(m[0] * 0.6, 0.09, m[2] * 0.6, 1.5); }
  // the collar chain: a sharp clink as it snaps taut, a light rattle as it swings
  chain(loud = 0.5, taut = false) {
    if (taut) { this._burst(3400, 0.05, 0.32 * loud, 7); this._burst(2300, 0.07, 0.22 * loud, 5, 'bandpass', 0.03); this._tone(1650, 0.08, 0.05 * loud, 'triangle', 0.98, 0.01); }
    else { this._burst(4200 + Math.random() * 1600, 0.03, 0.12 * loud, 8); this._burst(2800 + Math.random() * 900, 0.025, 0.08 * loud, 8, 'bandpass', 0.02 + Math.random() * 0.03); }
  }
  swing(ranged) { if (ranged) return; this._burst(900, 0.12, 0.15, 0.6, 'highpass'); }
  impact(hit) { if (hit) { this._burst(300, 0.15, 0.6, 1); this._tone(90, 0.12, 0.3, 'sine', 0.5); } }
  gunshot(dist = 0) { const f = clamp(1 - dist / 120, 0.08, 1); this._burst(1200, 0.35, 0.9 * f, 0.5, 'lowpass'); this._tone(70, 0.3, 0.6 * f, 'sine', 0.4); this._burst(3000, 0.5, 0.15 * f, 0.4, 'bandpass', 0.05); }
  reload() { this._burst(2500, 0.05, 0.3, 3); this._burst(1800, 0.06, 0.3, 3, 'bandpass', 0.25); this._burst(2200, 0.05, 0.3, 3, 'bandpass', 0.55); }
  hurt() { this._tone(220, 0.18, 0.25, 'sawtooth', 0.6); this._burst(500, 0.1, 0.25, 1); }
  pickup() { this._tone(660, 0.06, 0.18, 'triangle'); this._tone(990, 0.08, 0.15, 'triangle', 1, 0.05); }
  craft() { this._burst(1600, 0.06, 0.3, 2); this._burst(1100, 0.08, 0.3, 2, 'bandpass', 0.1); this._tone(520, 0.12, 0.12, 'triangle', 1, 0.18); }
  open() { this._burst(500, 0.18, 0.35, 1.5); this._tone(160, 0.2, 0.08, 'sawtooth', 1.3); }
  click() { this._tone(1400, 0.03, 0.12, 'square'); }
  thunder(dist = 50) {
    if (!this.ensure()) return;
    const f = clamp(1 - dist / 400, 0.15, 1);
    const delay = dist / 343;
    this._burst(90, 2.5, 0.9 * f, 0.4, 'lowpass', delay);
    this._burst(200, 1.2, 0.5 * f, 0.5, 'lowpass', delay + 0.1);
  }
  music(inst, skill = 0.3) {
    // a short phrase on a pentatonic scale; better players play more notes in tune
    const scale = [261.6, 293.7, 329.6, 392, 440, 523.3, 587.3];
    const type = inst === 'flute' ? 'sine' : inst === 'drum' ? 'triangle' : 'triangle';
    const n = 4 + Math.floor(skill * 6);
    for (let i = 0; i < n; i++) {
      const f = inst === 'drum' ? 110 : scale[Math.floor(Math.random() * scale.length)] * (Math.random() < 0.2 ? 0.5 : 1) * (1 + (Math.random() - 0.5) * (1 - skill) * 0.06);
      this._tone(f, 0.35, 0.12, type, inst === 'drum' ? 0.5 : 1, i * 0.22);
    }
  }
  voice(id, text, dist = 3) {
    // babble: syllables pitched per person
    if (!this.ctx || this.vol.voices <= 0) return;
    const h = strHash(String(id));
    const base = 110 + (h % 140);
    const n = Math.min(14, Math.ceil((text || '').length / 5));
    const f = clamp(1 - dist / 20, 0.05, 1) * this.vol.voices;
    for (let i = 0; i < n; i++) {
      const t = this.ctx.currentTime + i * 0.09;
      const o = this.ctx.createOscillator();
      o.type = 'sawtooth';
      o.frequency.setValueAtTime(base * (0.9 + Math.random() * 0.35), t);
      const flt = this.ctx.createBiquadFilter();
      flt.type = 'bandpass'; flt.frequency.value = 600 + Math.random() * 1400; flt.Q.value = 4;
      const g = this.ctx.createGain();
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.05 * f, t + 0.02); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.08);
      o.connect(flt); flt.connect(g); g.connect(this.master);
      o.start(t); o.stop(t + 0.1);
    }
  }

  // ------------------------------------------------------------------ the Hollow (hollow/ufo.js, tether.js, fx.js)
  // Two more primitives in the same style: noise through a filter whose centre glides (a sweep), and a voice - an
  // oscillator through a formant, with a slow attack and an optional vibrato (cents) on its pitch.
  _sweep(f0, f1, dur, gain, q = 2, type = 'bandpass', delay = 0) {
    if (!this.ctx || !loudOk(gain) || !fin4(f0, f1, dur, delay) || !Number.isFinite(q) || !(dur > 0)) return;
    const t = this.ctx.currentTime + delay;
    const src = this.ctx.createBufferSource();
    src.buffer = this.noise;
    const f = this.ctx.createBiquadFilter();
    f.type = type; f.Q.value = q;
    f.frequency.setValueAtTime(Math.max(20, f0), t);
    f.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur);
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(gain * this.vol.effects, t + Math.min(0.12, dur * 0.3));
    g.gain.exponentialRampToValueAtTime(0.0005, t + dur);
    src.connect(f); f.connect(g); g.connect(this.master);
    src.start(t, Math.random()); src.stop(t + dur + 0.05);
  }

  _voice(freq, dur, gain, { type = 'sawtooth', formant = 900, q = 6, attack = 0.05, slide = 0, delay = 0, vib = 0, vibHz = 5 } = {}) {
    if (!this.ctx || !loudOk(gain) || !fin4(freq, dur, formant, q) || !fin4(attack, slide, delay, vib) || !Number.isFinite(vibHz) || !(dur > 0) || !(freq > 0)) return;
    const c = this.ctx, t = c.currentTime + delay, end = t + dur;
    const o = c.createOscillator();
    o.type = type; o.frequency.setValueAtTime(freq, t);
    if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(20, freq * slide), end);
    if (vib) {
      const lfo = c.createOscillator(), lg = c.createGain();
      lfo.frequency.value = vibHz; lg.gain.value = vib;
      lfo.connect(lg); lg.connect(o.detune);
      lfo.start(t); lfo.stop(end + 0.05);
    }
    const f = c.createBiquadFilter();
    f.type = 'bandpass'; f.frequency.value = formant; f.Q.value = q;
    const g = c.createGain(), peak = gain * this.vol.effects, a = Math.min(attack, dur * 0.5);
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(peak, t + a);
    g.gain.setValueAtTime(peak, t + Math.max(a, dur * 0.55));
    g.gain.exponentialRampToValueAtTime(0.0005, end);
    o.connect(f); f.connect(g); g.connect(this.master);
    o.start(t); o.stop(end + 0.05);
  }

  // a harrow-ship's hum: a low drone through a resonant low-pass whose cut-off wobbles slowly (the warble); its
  // loudness is set every frame by the caller (set(gain)) and stop() fades it out and frees it. null without sound.
  hollowHum(pitch = 1) {
    if (!this.ctx || !this.master) return null;
    const c = this.ctx;
    const o1 = c.createOscillator(), o2 = c.createOscillator(), lfo = c.createOscillator(), lg = c.createGain();
    const wob = c.createOscillator(), wg = c.createGain(), lp = c.createBiquadFilter(), g = c.createGain();
    o1.type = 'sine'; o1.frequency.value = 52 * pitch;
    o2.type = 'sawtooth'; o2.frequency.value = 104.7 * pitch;
    lp.type = 'lowpass'; lp.frequency.value = 380; lp.Q.value = 6;
    lfo.frequency.value = 0.4; lg.gain.value = 140;
    wob.frequency.value = 0.13; wg.gain.value = 18;
    g.gain.value = 0;
    lfo.connect(lg); lg.connect(lp.frequency);
    wob.connect(wg); wg.connect(o2.detune);
    o1.connect(lp); o2.connect(lp); lp.connect(g); g.connect(this.master);
    for (const o of [o1, o2, lfo, wob]) o.start();
    let gone = false;
    return {
      set: (gain) => {
        if (gone || !Number.isFinite(gain)) return;
        g.gain.setTargetAtTime(clamp(gain, 0, 1) * this.vol.effects, c.currentTime, 0.15);
      },
      stop: () => {
        if (gone) return;
        gone = true;
        try { g.gain.setTargetAtTime(0, c.currentTime, 0.12); } catch (e) { /* closed */ }
        setTimeout(() => {
          for (const o of [o1, o2, lfo, wob]) { try { o.stop(); } catch (e) { /* stopped */ } }
          for (const n of [o1, o2, lfo, lg, wob, wg, lp, g]) { try { n.disconnect(); } catch (e) { /* gone */ } }
        }, 700);
      },
    };
  }

  // the tractor beam opening (a rising sweep) or closing (falling)
  hollowSweep(loud = 1, up = true) {
    if (!this.ctx) return;
    this._sweep(up ? 180 : 2400, up ? 2600 : 170, 1.4, 0.26 * loud, 4);
    this._tone(up ? 110 : 330, 1.3, 0.11 * loud, 'sine', up ? 3 : 1 / 3);
    this._tone(up ? 220 : 660, 1.1, 0.04 * loud, 'triangle', up ? 2.5 : 0.4, 0.1);
  }
  // the tow tether's cord of chitin vertebrae: a dry clack as it snaps taut, a soft click as it swings (Chain's chain())
  hollowClink(loud = 0.5, taut = false) {
    if (taut) { this._burst(1400, 0.05, 0.3 * loud, 5); this._burst(650, 0.08, 0.2 * loud, 3, 'bandpass', 0.02); this._tone(240, 0.09, 0.06 * loud, 'triangle', 0.8, 0.01); }
    else { this._burst(1800 + Math.random() * 900, 0.025, 0.1 * loud, 6); this._burst(1000 + Math.random() * 500, 0.03, 0.06 * loud, 5, 'bandpass', 0.02 + Math.random() * 0.03); }
  }
  // items pulled away from someone: a shimmering zip and a faint tinkle
  hollowStrip(loud = 1) {
    this._sweep(700, 5200, 0.7, 0.16 * loud, 6);
    this._tone(1320, 0.5, 0.04 * loud, 'triangle', 1.5, 0.05);
    for (let i = 0; i < 4; i++) this._tone(2400 + Math.random() * 1600, 0.12, 0.025 * loud, 'sine', 1, 0.12 + i * 0.09);
  }
  // a Mask's grown face tearing away: wet crackle, a sliding squelch, a breath of air
  hollowShed(loud = 1) {
    for (let i = 0; i < 8; i++) this._burst(450 + Math.random() * 900, 0.05 + Math.random() * 0.06, 0.2 * loud, 3, 'bandpass', i * 0.05 + Math.random() * 0.02);
    this._sweep(1500, 280, 0.8, 0.14 * loud, 2, 'bandpass', 0.05);
    this._tone(140, 0.6, 0.1 * loud, 'sawtooth', 0.45, 0.1);
    this._burst(2600, 0.35, 0.08 * loud, 1, 'highpass', 0.3);
  }
  // a new face grown: barely a sound
  hollowMask(loud = 1) {
    this._tone(880, 0.6, 0.04 * loud, 'sine', 0.75);
    this._sweep(2000, 900, 0.5, 0.03 * loud, 5, 'bandpass', 0.05);
  }
  // a gem dropping from a gland: a crystalline chime (pitch by the stone)
  hollowGem(loud = 1, pitch = 1) {
    this._burst(6000, 0.03, 0.1 * loud, 4, 'highpass');
    this._tone(1760 * pitch, 0.9, 0.08 * loud, 'triangle');
    this._tone(2637 * pitch, 0.7, 0.05 * loud, 'sine', 1, 0.06);
    this._tone(3520 * pitch, 0.5, 0.035 * loud, 'sine', 1, 0.13);
  }
  // the neural lash: a crack and a buzzing arc
  hollowStun(loud = 1) {
    this._burst(3800, 0.07, 0.5 * loud, 1.5, 'highpass');
    this._burst(900, 0.12, 0.3 * loud, 1);
    this._tone(120, 0.25, 0.1 * loud, 'sawtooth', 0.6);
    this._burst(5200, 0.18, 0.1 * loud, 8, 'bandpass', 0.02);
  }
  // the hive mark burned into a hand: a hiss and a sizzle
  hollowMark(loud = 1) {
    this._burst(5500, 0.9, 0.14 * loud, 0.7, 'highpass');
    this._burst(3200, 0.5, 0.07 * loud, 3, 'bandpass', 0.05);
    for (let i = 0; i < 5; i++) this._burst(4000 + Math.random() * 3000, 0.03, 0.05 * loud, 5, 'bandpass', 0.1 + i * 0.13 + Math.random() * 0.05);
    this._tone(70, 0.4, 0.05 * loud, 'sine', 0.8);
  }
  // the Choir Organ's chord swelling (n voices), or breaking: a voice a semitone off and a falling grind
  hollowChord(loud = 1, n = 3, broken = false) {
    const k = Math.max(1, Math.min(6, Math.round(n) || 1)), base = 110, R = [1, 1.2, 1.5, 1.78, 2, 2.4], F = [700, 1100, 2400];
    for (let i = 0; i < k; i++) {
      this._voice(base * R[i], 3.4, 0.05 * loud / Math.sqrt(k), { type: i % 2 ? 'triangle' : 'sawtooth', formant: F[i % 3], q: 8, attack: 0.8, vib: 6, vibHz: 4.5 + i * 0.3, delay: i * 0.07 });
    }
    if (broken) {
      this._voice(base * 1.06, 2.2, 0.07 * loud, { formant: 900, q: 5, attack: 0.15, slide: 0.82, vib: 30, vibHz: 7, delay: 0.4 });
      this._voice(base * 1.41, 2.0, 0.05 * loud, { formant: 1600, q: 6, attack: 0.2, slide: 0.7, vib: 25, vibHz: 6.3, delay: 0.5 });
      this._sweep(420, 110, 1.4, 0.09 * loud, 3, 'bandpass', 0.45);
    }
  }
  // an alien's alarm: layered rasping voices gliding apart, and a hiss through them (delay: the sound's travel)
  hollowScreech(loud = 1, delay = 0) {
    this._voice(900, 0.9, 0.12 * loud, { formant: 1800, q: 4, attack: 0.03, slide: 2.4, vib: 60, vibHz: 18, delay });
    this._voice(1350, 0.8, 0.09 * loud, { formant: 2600, q: 5, attack: 0.02, slide: 0.55, vib: 40, vibHz: 23, delay: delay + 0.05 });
    this._voice(450, 1.1, 0.08 * loud, { formant: 900, q: 3, attack: 0.05, slide: 1.6, vib: 25, vibHz: 11, delay });
    this._sweep(1200, 4800, 0.7, 0.1 * loud, 2, 'bandpass', delay);
  }
  // a geode cracked off: a stony crack and shards tinkling down
  hollowCrack(loud = 1) {
    this._burst(240, 0.35, 0.5 * loud, 0.6, 'lowpass');
    this._burst(2400, 0.06, 0.35 * loud, 2);
    for (let i = 0; i < 5; i++) this._tone(2000 + Math.random() * 3000, 0.15 + Math.random() * 0.2, 0.025 * loud, 'triangle', 1, 0.05 + i * 0.05);
  }
  // a crown punishing: a low thrum with a faint electric edge
  hollowPulse(loud = 1) {
    this._tone(55, 0.7, 0.18 * loud, 'sine', 0.8);
    this._tone(110, 0.5, 0.07 * loud, 'triangle', 0.85, 0.02);
    this._burst(160, 0.3, 0.1 * loud, 2, 'lowpass');
    this._burst(3000, 0.15, 0.035 * loud, 6, 'bandpass', 0.05);
  }
  // a harrow-ship touching down: a deep thud and a hydraulic sigh
  hollowLand(loud = 1) {
    this._burst(90, 0.8, 0.5 * loud, 0.5, 'lowpass');
    this._tone(48, 0.9, 0.22 * loud, 'sine', 0.6);
    this._sweep(3000, 600, 1.2, 0.08 * loud, 1.2, 'bandpass', 0.15);
  }

  // ------------------------------------------------------------------ the factory (CLIENT 8.3, hollow/fx.js)
  // The machines' voices, procedural on the primitives above: they hum, breathe, creak, ring, hiss - never a human voice
  // (the women's voices are the server's lines). Each is silent without a sound card; loud 0..1 is the caller's (its
  // distance, the decks between: fx.js), the effects volume is applied by the primitives.
  // a breath let out slowly: filtered noise rising over `attack` s, then fading (a censer's exhale)
  _breathOut(freq, dur, gain, q, attack, delay = 0) {
    if (!this.ctx || !loudOk(gain) || !fin4(freq, dur, q, attack) || !Number.isFinite(delay) || !(dur > 0)) return;
    const c = this.ctx, t = c.currentTime + delay, a = Math.min(attack, dur * 0.6);
    const src = c.createBufferSource();
    src.buffer = this.noise;
    const f = c.createBiquadFilter();
    f.type = 'bandpass'; f.frequency.value = freq; f.Q.value = q;
    const g = c.createGain();
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(gain * this.vol.effects, t + a);
    g.gain.exponentialRampToValueAtTime(0.0005, t + dur);
    src.connect(f); f.connect(g); g.connect(this.master);
    src.start(t, Math.random()); src.stop(t + dur + 0.05);
  }
  // the Heart's beat: a lub and, 0.18 s on, a softer dub (strength: a shock's beat is stronger)
  hollowBeat(loud = 1, strength = 1) {
    const g = 0.12 * loud * (Number.isFinite(strength) ? Math.max(0, Math.min(2, strength)) : 1);
    if (!(g > 0)) return;
    this._tone(55, 0.11, g);
    this._burst(120, 0.08, g * 0.5, 2, 'lowpass');
    this._tone(46, 0.14, g * 0.8, 'sine', 0, 0.18);
  }
  // the Lung's breath (a landmark, CLIENT 8.4): one persistent graph - noise through a band at 520 Hz, its gain the flow
  // of air through the breath (loudest mid-inhale and mid-exhale, silent at the turns), the band rising 10 % on the
  // inhale. set(loud, phase 0..1: inhale to 0.45, exhale after) every frame; stop() fades it and lets every node go.
  // null without a sound card. (gain and nodes: devices.js's _stopSound frees it the same way.)
  hollowBreath(loud = 0) {
    if (!this.ctx || !this.master) return null;
    const c = this.ctx;
    const src = c.createBufferSource(), bp = c.createBiquadFilter(), g = c.createGain();
    src.buffer = this.noise; src.loop = true;
    bp.type = 'bandpass'; bp.frequency.value = 520; bp.Q.value = 0.7;
    g.gain.value = 0;
    src.connect(bp); bp.connect(g); g.connect(this.master);
    src.start();
    let gone = false;
    const nodes = [src, bp, g];
    const h = {
      gain: g, nodes,
      set: (ld, phase) => {
        if (gone || !Number.isFinite(ld) || !Number.isFinite(phase)) return;
        const ph = ((phase % 1) + 1) % 1, inhale = ph < 0.45;
        const flow = inhale ? Math.sin(Math.PI * ph / 0.45) : 0.8 * Math.sin(Math.PI * (ph - 0.45) / 0.55);
        const t = c.currentTime;
        g.gain.setTargetAtTime(clamp(ld, 0, 1) * 0.09 * Math.max(0, flow) * this.vol.effects, t, 0.08);
        bp.frequency.setTargetAtTime(520 * (inhale ? 1 + 0.1 * ph / 0.45 : 1.1 - 0.1 * (ph - 0.45) / 0.55), t, 0.1);
      },
      stop: () => {
        if (gone) return;
        gone = true;
        try { g.gain.setTargetAtTime(0, c.currentTime, 0.12); } catch (e) { /* closed */ }
        setTimeout(() => {
          try { src.stop(); } catch (e) { /* stopped */ }
          for (const n of nodes) { try { n.disconnect(); } catch (e) { /* gone */ } }
        }, 700);
      },
    };
    if (loud > 0) h.set(loud, 0.2);
    return h;
  }
  // a tubular bell of the Carillon: four partials of an alien scale (f = 196 x 2^(0.9 i / 12)), a soft strike
  hollowPeal(loud = 1, i = 0, delay = 0) {
    const n = Number.isFinite(i) ? Math.max(-24, Math.min(24, i)) : 0, f = 196 * Math.pow(2, (n / 12) * 0.9), dl = Math.max(0, delay || 0);
    const R = [1, 2.76, 5.40, 8.93], Gn = [1, 0.5, 0.25, 0.12], Dc = [3.0, 2.0, 1.2, 0.8];
    for (let k = 0; k < 4; k++) this._tone(f * R[k], Dc[k], 0.05 * loud * Gn[k], 'sine', 0, dl);
    this._burst(2600, 0.05, 0.035 * loud, 1.5, 'bandpass', dl);
  }
  // a ratchet's tooth: a dry click and a knock under it
  hollowRatchet(loud = 1) {
    this._burst(1400, 0.03, 0.08 * loud, 5);
    this._burst(300, 0.06, 0.06 * loud, 2, 'lowpass', 0.01);
  }
  // the Spark Gallery's discharge: a tearing sweep down, a thud, a fizz after
  hollowArc(loud = 1) {
    this._sweep(4200, 600, 0.35, 0.2 * loud, 1.5);
    this._burst(180, 0.6, 0.18 * loud, 0.7, 'lowpass');
    this._burst(6000, 0.9, 0.03 * loud, 0.5, 'highpass', 0.2);
  }
  // a capsule through the throat: a rush rising as it leaves, falling as it slows at the far end (dur s on)
  hollowWhoosh(loud = 1, dur = 8) {
    const d = Number.isFinite(dur) ? Math.max(1, Math.min(30, dur)) : 8;
    this._sweep(300, 1200, Math.min(1.2, d / 4), 0.08 * loud, 1.2);
    this._sweep(1200, 200, 0.8, 0.05 * loud, 1.2, 'bandpass', Math.max(0, d - 0.8));
  }
  // a station's iris opening or closing: nine dry clicks 0.15 s apart (delay: when, from now)
  hollowIris(loud = 1, delay = 0) {
    const dl = Math.max(0, delay || 0);
    for (let k = 0; k < 9; k++) this._burst(2200, 0.025, 0.03 * loud, 6, 'bandpass', dl + k * 0.15);
  }
  // a gulp of the gut (the Palate), a gullet swallowing
  hollowGulp(loud = 1) {
    this._sweep(180, 60, 0.25, 0.1 * loud, 3, 'lowpass');
    this._burst(400, 0.12, 0.04 * loud, 2);
  }
  // the Galley's drum: one boom a stroke
  hollowDrum(loud = 1) {
    this._tone(72, 0.35, 0.14 * loud, 'sine', 0.55);
    this._burst(140, 0.25, 0.06 * loud, 1, 'lowpass');
  }
  // a line vented: a dry hiss (no splash in it: nothing is wet)
  hollowHiss(loud = 1, dur = 1.5) {
    this._burst(5200, Number.isFinite(dur) ? Math.max(0.1, Math.min(6, dur)) : 1.5, 0.04 * loud, 0.6, 'highpass');
  }
  // a glassy chime (p its pitch): a sighting relayed (1.4), a missing woman (0.7)
  hollowChime(loud = 1, p = 1) {
    const q = Number.isFinite(p) && p > 0 ? Math.min(4, p) : 1;
    this._tone(1320 * q, 1.2, 0.03 * loud, 'sine');
    this._tone(1980 * q, 0.9, 0.015 * loud, 'triangle');
  }
  // three electric crackles within a tenth of a second (their pitch at random: a sound, never a light)
  hollowCrackle(loud = 1) {
    for (let k = 0; k < 3; k++) this._burst(3000 + Math.random() * 2000, 0.02, 0.03 * loud, 4, 'bandpass', Math.random() * 0.1);
  }
  // an electrical shriek, rising (a relay's scream, an overload's governor giving): no vowel in it - not a human voice
  hollowShriek(loud = 1) {
    this._voice(220, 1.8, 0.06 * loud, { type: 'sawtooth', formant: 2400, q: 3, slide: 2.2 });
    this.hollowCrackle(loud);
  }
  // a flask or a vial taken: a glassy ring and a tick
  hollowGlass(loud = 1) {
    this._tone(2400, 0.5, 0.03 * loud);
    this._burst(3500, 0.08, 0.02 * loud, 3);
  }
  // a machine jammed: a grinding stop
  hollowGrind(loud = 1) {
    this._burst(800, 0.9, 0.07 * loud, 0.8);
    this._sweep(500, 120, 0.9, 0.04 * loud, 2);
  }
  // the Censer's long exhale, coming up slowly
  hollowExhale(loud = 1) {
    this._breathOut(700, 2.2, 0.05 * loud, 0.6, 0.4);
  }
  // the startle bell (the Carousel): the Carillon's first two partials, high and short
  hollowBell(loud = 1, p = 1) {
    const q = Number.isFinite(p) && p > 0 ? Math.min(4, p) : 1;
    this._tone(880 * q, 1.2, 0.05 * loud, 'sine');
    this._tone(880 * q * 2.76, 0.9, 0.025 * loud, 'sine');
    this._burst(3000, 0.04, 0.03 * loud, 1.5);
  }
  // the Heart stopping: a low tone falling away
  hollowSink(loud = 1) {
    this._tone(60, 2.5, 0.12 * loud, 'sine', 0.5);
  }
  // the Lung's sacs faltering: a broken breath, twice (the sacs', not a woman's)
  hollowGasp(loud = 1) {
    this._burst(450, 0.25, 0.06 * loud, 1.2);
    this._burst(450, 0.25, 0.06 * loud, 1.2, 'bandpass', 0.3);
  }
  // a husk cracking as a device grows out of it (and the resin's creak, longer than the cocoon's): a long strained
  // creak, a low groan under it, two dry cracks
  hollowCreak(loud = 1) {
    this._burst(260 + Math.random() * 120, 1.2, 0.05 * loud, 9, 'bandpass');
    this._tone(70 + Math.random() * 25, 1.1, 0.02 * loud, 'triangle', 0.85);
    this._burst(1900, 0.05, 0.05 * loud, 2, 'bandpass', 0.45);
    this._burst(1300, 0.06, 0.04 * loud, 2, 'bandpass', 0.8);
  }
  // a noisy hold at a device (a crown prised, a governor pushed past its stop: CONTROLS 2.8, 3.6): a whine of strained
  // mechanism rising over dur s, a ratchet's teeth giving under it
  hollowWhine(loud = 1, dur = 2) {
    const d = Number.isFinite(dur) ? Math.max(0.4, Math.min(6, dur)) : 2;
    this._sweep(240, 1800, d, 0.05 * loud, 4);
    this._voice(110, d, 0.025 * loud, { type: 'sawtooth', formant: 1500, q: 5, attack: d * 0.5, slide: 3 });
    for (let k = 0; k < 4; k++) this._burst(1400, 0.03, 0.04 * loud, 5, 'bandpass', (k + 1) * d / 5);
  }

  _ambience() {
    // continuous wind and rain beds, mixed by the weather every frame
    const mk = (freq, type) => {
      const src = this.ctx.createBufferSource();
      src.buffer = this.noise; src.loop = true;
      const f = this.ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq;
      const g = this.ctx.createGain(); g.gain.value = 0;
      src.connect(f); f.connect(g); g.connect(this.master);
      src.start();
      return { f, g };
    };
    this.wind = mk(400, 'lowpass');
    this.rainBed = mk(5000, 'highpass');
    this.ambience = true;
  }

  updateAmbience(env, indoors) {
    if (!this.ctx || !this.ambience || !env) return;
    const c = env.cur;
    const shelter = indoors ? 0.35 : 1;
    this.wind.g.gain.value = clamp((0.02 + c.wind * 0.08 + c.storm * 0.12) * shelter) * this.vol.effects;
    this.wind.f.frequency.value = 250 + c.wind * 500 + Math.sin(performance.now() / 1700) * 80;
    this.rainBed.g.gain.value = clamp(c.rain * 0.12 * shelter + c.snow * 0.01) * this.vol.effects;
  }
}
