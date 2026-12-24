// A face: 64 x 64 texels on the flat front of a square head, eight to a skin pixel - and quiet. Two eyes set low and wide: each an
// upright block of colour, dark at the top and light at the foot, in a paler block of blue-white; over each one bold black bar that is
// lash, lid and brow at once, longer than the eye, its outer end turned down. A light in the eye (a heart in whoever is that way
// inclined). No nose; no mouth, until there is something to do with one. The rest is plain soft skin in the shade of the hair.
// That is all it takes: the bar comes down and she blinks, tips in and he is angry, tips out and somebody is sad.
//
//   base    painted once: the skin; freckles, years, a shaven beard, face paint
//   eyes    the blocks, moved by gaze.js, the bar over them - drawn, and standing off the face on a bone of its own (_raise)
//   brows   short bars of their own on whoever has heavy ones, and on anybody's face when it is saying something
//   mouth, blush, tears, sweat, breath of the cold
//
// An expression is not a picture but a set of numbers (EXPR), so a face goes from one to the next through everything between, and
// two things can be on it at once: what somebody feels and what they are saying, a lid coming down, an eye a fist has shut.
//
// The genes (genome.py FACE) that are seen in it: eye_size, eye_gap, eye_tilt, eye_round, lash; brow, brow_arch; nose_len, nose_w; lips, mouth_w; cheek,
// forehead (how low the eyes sit). The head's own shape is measure.js's (face_w, jaw, chin, cheek), the ears hair.js's.
//
// Injuries as weapons/ and life/wounds.py have them: marks in the skin (paintFace works on 16 x 16: laid over at four times that), an
// eye swollen shut or gone (hurt.e), a broken jaw (hurt.j), blood from nose and mouth (hurt.f).
import * as THREE from 'three';
import { paintFace } from '../weapons/marks.js';
import { hexToRgb, clamp, lerp, mix } from '../util.js';
import { ramp, noise, patch, lum } from './paint.js';

const N = 64, NONE = {}, smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
export const ZERO = { open: 0.94, low: 0, tilt: 0, arc: 0, sq: 0, bY: 0, bT: 0, bA: 0, mw: 3.1, mc: 0.3, mo: 0, mt: 0, mg: 0, ms: 0, wob: 0, pu: 1, heart: 0, tears: 0, down: 0, wink: 0, roll: 0, sweat: 0, puff: 0, blush: 0 };
export const EXPR = {
  neutral: {}, content: { open: 0.9, low: 0.12, mc: 0.9, mw: 3.6, blush: 0.12 }, happy: { open: 0.86, low: 0.4, arc: 1, bY: 0.8, mc: 1.2, mo: 0.42, mt: 1, mg: 1, mw: 5, blush: 0.4 },
  smitten: { open: 0.96, low: 0.14, bY: 0.7, bT: 0.4, mc: 1.05, mw: 3.4, heart: 1, pu: 1.15, blush: 0.9 }, blushing: { open: 0.8, low: 0.12, bY: 0.2, bT: 0.6, mc: 0.4, mw: 2.2, down: 0.5, blush: 1 },
  proud: { open: 0.66, low: 0.1, bY: 0.4, bT: -0.5, mc: 0.9, ms: 0.8, mw: 4 }, curious: { open: 1.06, bY: 0.9, bA: 0.8, mw: 1.7, mo: 0.12, mc: 0.3 }, surprised: { open: 1.16, bY: 1.5, mo: 0.46, mw: 1.9, mc: 0.1, pu: 0.84 },
  scared: { open: 1.18, bY: 1.1, bT: 1.1, mo: 0.32, mw: 3.4, mc: -0.5, pu: 0.68, mt: 1, sweat: 0.6 }, worried: { open: 0.98, bY: 0.4, bT: 1, mc: -0.5, mw: 2.9, wob: 0.7 }, uneasy: { open: 0.88, bT: 0.8, mc: -0.2, ms: 0.4, mw: 3 },
  sad: { open: 0.74, tilt: -0.9, bY: 0.2, bT: 1.3, mc: -1, mw: 3 }, crying: { open: 0.48, tilt: -1.1, low: 0.3, bT: 1.5, mc: -1.1, mo: 0.28, mw: 3.6, tears: 1, wob: 0.6, blush: 0.5 },
  angry: { open: 0.78, tilt: 1.1, low: 0.12, bY: -0.9, bT: -1.6, mc: -0.7, mo: 0.16, mt: 1, mw: 4.2, pu: 0.9 }, disgusted: { open: 0.6, low: 0.36, tilt: 0.3, bY: -0.5, bT: -0.7, bA: 0.9, mc: -0.8, ms: -0.9, wob: 0.5, mw: 3.2 },
  ashamed: { open: 0.54, tilt: -0.5, bT: 1.1, mc: -0.5, mw: 2.4, down: 1, blush: 0.9 }, bored: { open: 0.5, bY: -0.15, mc: -0.1, mw: 3 }, pain: { open: 0.1, sq: 1, bY: -0.4, bT: 0.7, mo: 0.22, mt: 1, mw: 4.2, mc: -0.6, sweat: 0.5 },
  sleepy: { open: 0.36, bY: 0.2, mw: 2.1, mc: 0.1 }, playful: { open: 0.94, low: 0.1, wink: 1, bY: 0.8, bA: 0.6, mc: 1.15, mo: 0.24, mg: 1, mw: 4, ms: 0.3, blush: 0.4 }, dreamy: { open: 0.62, low: 0.08, bY: 0.7, bT: 0.5, mc: 0.95, mw: 3.2, pu: 1.12, blush: 0.4 },
  humming: { open: 0.55, bT: 0.6, mo: 0.36, mw: 1.7 }, agony: { open: 0.05, sq: 1, bY: -0.2, bT: 1.2, mo: 0.8, mt: 1, mg: 1, mw: 4.6, mc: -0.6, tears: 0.5 }, scream: { open: 1.2, bY: 1.3, bT: 1.3, mo: 1, mt: 1, mg: 1, mw: 4.6, pu: 0.58 },
  gritted: { open: 0.62, low: 0.28, tilt: 0.7, bY: -0.7, bT: -1.1, mo: 0.24, mt: 2, mw: 4.6, mc: -0.2, sweat: 0.5 }, wince: { open: 0.62, wink: 0.9, sq: 0.5, bY: -0.3, bT: 0.8, mo: 0.18, mt: 1, mw: 4, ms: 0.6, mc: -0.4 }, gasp: { open: 1.16, bY: 1.3, bT: 0.8, mo: 0.68, mw: 2.4, pu: 0.72 },
  seized: { open: 1.16, bY: 0.6, bT: 0.7, mo: 0.26, mt: 2, mw: 4.7, pu: 0.58, wob: 0.4 }, winded: { open: 0.62, low: 0.22, bT: 0.9, mo: 0.55, mw: 2.7, sweat: 0.6, blush: 0.4 }, dazed: { open: 0.5, bT: 0.4, mo: 0.18, mw: 2.6, mc: -0.1, pu: 1.25 }, rolled: { open: 0.62, roll: 1, bT: 0.6, mo: 0.22, mw: 2.6 },
  // what a people, or a talk, wants of a face besides
  wry: { open: 0.76, bA: 0.7, bY: 0.3, mc: 0.7, ms: 0.9, mw: 3.6 }, stern: { open: 0.8, tilt: 0.45, bY: -0.35, bT: -0.7, mc: -0.3, mw: 3.4 }, grim: { open: 0.66, tilt: 0.3, bY: -0.3, bT: -0.3, mc: -0.6, mw: 3.8 }, serene: { open: 0.46, low: 0.05, bY: 0.35, mc: 0.7, mw: 3 }, pleading: { open: 1.1, bY: 0.7, bT: 1.6, mc: -0.6, mw: 2.6, wob: 0.5, tears: 0.35, pu: 1.2 }, laugh: { open: 0.1, arc: 1, low: 0.5, bY: 1, mc: 1.2, mo: 0.85, mt: 1, mg: 1, mw: 5.2, blush: 0.5 }, suspicious: { open: 0.54, low: 0.28, bY: -0.3, bT: -0.6, bA: 0.9, mc: -0.3, ms: -0.5 }, hollow: { open: 0.7, bT: 0.5, mc: -0.35, mw: 2.8, pu: 1.3 }, awe: { open: 1.12, bY: 1.2, mo: 0.3, mw: 2.2, mc: 0.4, pu: 1.25 }, pout: { open: 0.86, bT: -0.4, bY: -0.2, mc: -0.7, mw: 2, puff: 1, blush: 0.4 }, tender: { open: 0.76, low: 0.14, bY: 0.4, bT: 0.5, mc: 0.95, mw: 3.2, blush: 0.4 },
};
const HEART = ['.XX.XX.', 'XXXXXXX', 'XXXXXXX', '.XXXXX.', '..XXX..', '...X...'], TEXT = Object.keys(ZERO);

const along = (v, A, B) => { let i = 0; while (i < A.length - 2 && v > A[i + 1]) i++; return B[i] + ((clamp(v, A[i], A[i + 1]) - A[i]) / Math.max(1e-6, A[i + 1] - A[i])) * (B[i + 1] - B[i]); };
export class FolkFace {
  constructor(app, C, m) {
    this.canvas = document.createElement('canvas'); this.canvas.width = this.canvas.height = N; this.g = this.canvas.getContext('2d'); this.img = this.g.createImageData(N, N);
    this.tex = new THREE.CanvasTexture(this.canvas); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.magFilter = this.tex.minFilter = THREE.NearestFilter; this.tex.generateMipmaps = false;
    const B = C.B, f = app.face || {}, G = (k) => clamp(f[k] || 0, -1.5, 1.5), kid = (this.kid = 1 - B.grow), fem = (this.fem = B.fem), soft = (this.soft = Math.max(fem, smooth(kid * 2.2))); this.app = app; this.B = B; this.m = m;
    this.skin = hexToRgb(app.skin || '#e6c4a0'); this.iris = hexToRgb(app.eye || '#5a3a22'); this.glow = app.glow ? hexToRgb(app.glow) : null; this.seed = Math.abs(app.seed | 0) % 9973 || 7;
    const hc = hexToRgb(app.hair || '#3a2a1a'), li = lum(this.iris); this.iris = li < 0.3 ? ramp(this.iris, 0.2) : this.iris; this.lash = mix(ramp(hc, -0.85), [26, 20, 28], 0.72); this.brow = mix(lum(hc) > 0.62 ? ramp(hc, -0.5) : ramp(hc, -0.36), this.skin, soft > 0.5 ? 0.14 : 0.04); this.warm = mix(this.skin, [240, 104, 104], 0.55);
    // the genes: how large the eyes, how far apart, how they slant, how low they sit; the bar's weight and reach, the brow, the mouth
    const es = G('eye_size'), er = G('eye_round'); this.W = Math.round(clamp(lerp(14, 16, soft) + es * 1.3 + er * 0.7, 11, 19)); this.H = clamp(lerp(9.4, 13.4, soft) + es * 1.5 - er * 0.6 + kid * 0.8, 7, 17); this.iw = Math.round(clamp(lerp(7, 8.4, soft) + es * 0.7 + er * 0.9 + kid * 1.6, 5, 12));
    this.gap = clamp(8.6 + G('eye_gap') * 1.3 - (this.W - 16) * 0.35, 6, 11.5); this.bot = clamp(55.2 - (1 - soft) * 2.6 + G('forehead') * 0.9 - kid * 0.4, 50, 57); this.T = this.bot - this.H; this.slant = clamp(G('eye_tilt') * 1.5, -2.2, 2.2);
    this.th = lerp(2.3, 4.6, soft) + G('lash') * 0.9 * (0.3 + 0.7 * soft) - kid * 1.0; this.reach = clamp(lerp(1.2, 5, soft) + G('lash') * 1.3 * soft - kid * 2, 0, 8); this.wing = clamp(fem * 1.05 + G('lash') * 0.45 * fem - 0.1 + kid * 0.2, 0, 1.6);
    this.bh = clamp(lerp(3.3, 2.0, soft) + G('brow') * 0.8, 1.3, 5); this.arch = lerp(0.4, 0.9, soft) + G('brow_arch') * 0.8; this.my = clamp(59.6 - (1 - soft) * 0.8 + G('chin') * 0.3, 57.6, 60.4); this.mk = 1 + G('mouth_w') * 0.18 + (1 - soft) * 0.25; this.full = clamp(G('lips') * 0.6 + fem * 0.1, 0, 1);
    this.browOn = clamp((1 - soft) * 1.2 + (G('brow') > 0.7 ? 1 : 0)); this.mouthOn = this.full > 0.5 || app.makeup || soft < 0.5 ? 1 : 0; this.glint = app.glint || 'square';
    this.paint = app.makeup && fem > 0.6 ? 1 : 0; const P4 = [[190, 48, 68], [214, 84, 116], [150, 42, 74], [206, 106, 100]]; this.lip = this.paint ? P4[this.seed % 4] : mix(ramp(this.skin, -0.3), [200, 84, 92], lerp(0.3, 0.52, soft)); this.shadow = this.paint ? [[170, 104, 158], [104, 122, 164], [168, 112, 76], [98, 142, 128]][(this.seed >> 2) % 4] : null;
    this.base = new Uint8ClampedArray(N * N * 4); this._base(C); this.worn = null; this.over = null; this.mn = 0;
    this.p = { ...ZERO }; this.st = { expr: ['neutral', 0], open: 1, talk: 0, blush: 0 }; this.hl = []; this.key = ''; this.t = this.seed % 7; this.tk = 0;
    this._raise(C); this.show(1, null);
  }

  // ------------------------------------------------------------------------------------------------- painted once
  _base(C) {
    const { B, app } = C, D = this.base, s = this.skin, n = this.seed, old = B.old, traits = app.traits || [], fem = this.fem, f = app.face || {}, has = (t) => traits.includes(t), rose = mix(ramp(s, -0.24), [204, 118, 126], 0.34);
    const put = (x, y, c) => { if (x < 0 || y < 0 || x >= N || y >= N) return; const i = (y * N + x) * 4; D[i] = c[0]; D[i + 1] = c[1]; D[i + 2] = c[2]; D[i + 3] = 255; };
    const lay = (x, y, c, a) => { x = Math.floor(x); y = Math.floor(y); if (x < 0 || y < 0 || x >= N || y >= N || a <= 0) return; const i = (y * N + x) * 4; for (let k = 0; k < 3; k++) D[i + k] += (c[k] - D[i + k]) * a; };
    const lit = (x, y, k) => { x = Math.floor(x); y = Math.floor(y); if (x < 0 || y < 0 || x >= N || y >= N) return; const i = (y * N + x) * 4, c = ramp([D[i], D[i + 1], D[i + 2]], k); D[i] = c[0]; D[i + 1] = c[1]; D[i + 2] = c[2]; };
    const oval = (cx, cy, rx, ry, fn) => { for (let y = Math.floor(cy - ry); y <= cy + ry; y++) for (let x = Math.floor(cx - rx); x <= cx + rx; x++) { const r = Math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry); if (r < 1) fn(x, y, r); } };
    // plain: a few flat tones in soft patches, greyer in the hair's shade, a little rosy low down
    const step = (v, q = 0.02) => Math.round(v / q) * q;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const m = Math.abs(x - 31.5), k = 0.04 - clamp((36 - y) / 30) * 0.12 - (m > 27 ? 0.03 : 0) + patch(x, y, n, 4, 4) * 0.016; put(x, y, mix(ramp(s, step(k)), rose, step(clamp((38 - y) / 38) * 0.22 + (patch(x + 9, y, n + 4, 5, 4) > 0.6 ? 0.05 : 0), 0.04))); }
    const cy = this.bot + 1.6, cx = this.gap + this.W * 0.72, ck = 1 + clamp(f.cheek || 0, -1, 1.5) * 0.16; for (const q of [-1, 1]) for (let y = 0; y < 3; y++) for (let x = -4; x < 4; x++) if (!(y !== 1 && (x === -4 || x === 3))) lay(32 + q * cx + x * ck, cy + y, this.warm, 0.12 + this.soft * 0.1 + this.kid * 0.1);
    // a nose only on whoever's genes insist on one: a step of shade
    const nl = Math.round(clamp(this.bot - 1.4 + (f.nose_len || 0) * 1.1, 50, 57)), ns = clamp((f.nose_w || 0) * 0.5 + (f.nose_len || 0) * 0.4 + (1 - this.soft) * 0.62 - 0.35, 0, 1), nw = Math.round(1.5 + ns * 1.8); if (ns > 0.1) { for (let x = -nw; x < nw; x++) { lit(32 + x, nl, -0.13 * ns - 0.05); lit(32 + x, nl - 1, x < 0 ? 0.09 * ns : -0.04 * ns); } for (let y = nl - 5; y < nl - 1; y++) lit(32 + nw - 1, y, -0.07 * ns); }
    if (has('cleft_chin')) { lit(31, 62, -0.16); lit(32, 62, -0.12); } if ((f.cheek || 0) > 0.8 && this.kid < 0.3) for (const q of [-1, 1]) for (let i = 0; i < 6; i++) lit(32 + q * (20 + i), 60 - (i >> 1), -0.05);
    // years: about the eyes, from nose to mouth, across the brow
    if (old > 0.05) {
      const k = 0.07 + old * 0.13; for (const q of [-1, 1]) { for (let i = 0; i < 5; i++) lit(32 + q * (6 + i * 0.6), nl + 1 + i, -k); for (let e = 0; e < 2; e++) for (let i = 0; i < 3; i++) lit(32 + q * (this.gap + this.W + 2 + i), this.T + 6 + e * 4, -k); for (let i = 1; i < this.W - 2; i++) lit(32 + q * (this.gap + i), this.bot + 1.6, -k * 0.9); }
      if (old > 0.3) for (const y of [22, 26, 30]) for (let x = 20; x < 44; x++) if (noise(x >> 1, y, n) > 0.2) lit(x, y + Math.sin(x * 0.3) * 0.6, -k * 0.6); if (old > 0.5) for (let i = 0; i < 9; i++) { const x = 8 + noise(i, 1, n) * 48, y = 14 + noise(i, 2, n) * 40; oval(x, y, 1.6, 1.3, (a, b) => lay(a, b, [160, 112, 82], 0.26)); }
    }
    // freckles: small, over the nose and under the eyes, no two alike
    if (has('freckles')) for (let i = 0; i < 15; i++) { const q = i % 2 ? 1 : -1, x = 32 + q * (2.5 + noise(i, 3, n) * (this.gap + this.W * 0.74)), y = this.bot - 1 + noise(i, 4, n) * 5 - (Math.abs(x - 32) < 6 ? 1.6 : 0); lay(x, y, [176, 100, 62], 0.34 + noise(i, 5, n) * 0.18); if (noise(i, 6, n) > 0.55) lay(x + 1, y, [176, 100, 62], 0.22); }
    if (n % 9 === 4) { const x = n % 2 ? 46 : 17; lay(x, 55, [74, 44, 40], 0.9); lay(x + 1, 55, [74, 44, 40], 0.5); }                                    // (a mole of their own)
    // a shaven beard's shadow (a beard itself stands off the face: hair.js)
    const fh = (app.hairstyle || {}).facial, hc = hexToRgb(app.hair || '#3a2a1a');
    if (fh && fh !== 'none' && app.age >= 16) for (let y = 46; y < N; y++) for (let x = 3; x < 61; x++) {
      const m = Math.abs(x - 31.5), lip = Math.abs(y - this.my) < 2.4 && m < 7, jaw = y > 60 || m > 22 || (y > 56 && m > 16), mous = y >= nl + 1 && y < this.my - 1.4 && m < 9, chin = m < 8 && y > this.my + 2.4; let a = 0;
      if (fh === 'stubble') a = (jaw || mous || chin) && !lip ? 0.12 + noise(x, y, n) * 0.16 : 0; else if (fh === 'moustache') a = mous ? 0.8 : 0; else if (fh === 'goatee') a = (mous && m > 2) || chin ? 0.82 : 0; else if (fh === 'mutton_chops') a = m > 21 ? 0.9 : 0; else a = (jaw || mous || chin) && !lip ? 0.88 : 0; if (a > 0) lay(x, y, ramp(hc, (noise(x >> 1, y >> 1, n + 2) - 0.6) * 0.24), a);
    }
    if (C.facePaint) C.facePaint({ lay, lit, put, oval, T: this.T, H: this.H, W: this.W, gap: this.gap, bot: this.bot, my: this.my, nl, n, N });
  }

  // the bar over each eye stands off the face, on a bone: its length, the end that turns down, a lash standing up from it
  _raise(C) {
    this.lb = {}; this.bb = {}; const sw = (c) => C.swatch(c, { gloss: 0.06, rough: 0 }), L = sw(this.lash), Bw = sw(this.brow);
    for (const sd of ['L', 'R']) {
      const o = sd === 'R' ? 1 : -1, nm = 'lash' + sd, bn = 'brow' + sd, cx = o * (this.gap + this.W / 2) / 8; C.bone(nm, 'head', cx, 8 - (this.T - this.th / 2) / 8, -4); C.bone(bn, 'head', cx, 8 - (this.T - this.th - 5) / 8, -4); this.lb[sd] = C.bones.get(nm).o; this.bb[sd] = C.bones.get(bn).o;
      const B = (b, x, y, w, h, d, c) => C.S.box(b, [(o * x) / 8, y / 8, -d / 2], [w / 8, h / 8, d], c), l = this.W + 1 + this.reach;
      B(nm, this.reach / 2 - 0.5, 0, l, this.th, 0.2, L); if (this.reach > 2) B(nm, this.W / 2 + this.reach - 2, -this.th / 2 - 1.5, 4, 3.4, 0.17, L); if (this.wing > 0.3) B(nm, -this.W * 0.14, this.th / 2 + 0.7, 3.4, 1.6, 0.15, L); if (this.wing > 1.15) B(nm, this.W * 0.34, this.th / 2 + 0.6, 2.4, 1.4, 0.14, L);
      B(bn, 0.4, 0, this.W * (this.soft > 0.5 ? 0.66 : 1.04), this.bh, 0.16, Bw);
    }
  }

  // ------------------------------------------------------------------------------------------------- what is asked of it
  // a place on the front of the head as the wounds have it (life/anatomy.py INSIDE: the eyes at one height and one width in every head) and as it is
  // on this one, whose genes put them where they are: whoever is shot in the eye that is seen is shot in the eye, and the mark is there
  _places() { return [[0, this.gap / 32, (this.gap + this.W) / 32, 1], [0, 0.14, 0.74, 1], [0, this.T / 64, this.bot / 64, 1], [0, 0.5, 0.73, 1]]; }
  toPlace(u, v) { const [ax, bx, ay, by] = this._places(), x = 2 * u - 1; return [0.5 + (Math.sign(x) * along(Math.abs(x), ax, bx)) / 2, along(v, ay, by)]; }
  fromPlace(u, v) { const [ax, bx, ay, by] = this._places(), x = 2 * u - 1; return [0.5 + (Math.sign(x) * along(Math.abs(x), bx, ax)) / 2, along(v, by, ay)]; }
  setMarks(list, under) {
    void under; const mine = (list || []).filter((q) => q[0] === 0 && !q[3]).map((q) => { const [u, v] = this.fromPlace(q[4], q[5]); return [...q.slice(0, 4), u, v, ...q.slice(6)]; }); if (!mine.length && !this.worn) return;
    this.mn++; if (!mine.length) { this.worn = this.over = null; return; }
    // (weapons/marks.js paints a face of 16 x 16: ours at a quarter, painted there, and what changed laid over ours)
    const S = new Uint8ClampedArray(1024), D = this.base; for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) for (let k = 0; k < 4; k++) S[(y * 16 + x) * 4 + k] = D[((y * 4 + 2) * N + x * 4 + 2) * 4 + k];
    const was = new Uint8ClampedArray(S), h = (v) => Math.round(v / 4); this.over = paintFace(S, was, mine, this.seed, { T: h(this.T), H: h(this.H + 2), W: h(this.W), xL: h(32 - this.gap - this.W), xR: h(32 + this.gap), mouth: Math.min(14, h(this.my)) });
    const Wn = (this.worn = new Uint8ClampedArray(D)), at = (x, y, k) => { x = clamp(x, 0, 15); y = clamp(y, 0, 15); const a = (y * 16 + x) * 4; return S[a + k] - was[a + k]; };
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = (x + 0.5) / 4 - 0.5, v = (y + 0.5) / 4 - 0.5, x0 = Math.floor(u), y0 = Math.floor(v), a = smooth(u - x0), b = smooth(v - y0), i = (y * N + x) * 4, j = 0.88 + noise(x >> 1, y >> 1, 5) * 0.2; for (let k = 0; k < 3; k++) Wn[i + k] = clamp(D[i + k] + lerp(lerp(at(x0, y0, k), at(x0 + 1, y0, k), a), lerp(at(x0, y0 + 1, k), at(x0 + 1, y0 + 1, k), a), b) * j, 0, 255); }
  }
  update(st) { this.st = st; }

  // ------------------------------------------------------------------------------------------------- each frame it is seen
  show(dt, g) {
    const st = this.st, s = (this.m && this.m._s) || NONE, [en, e0] = st.expr || ['neutral', 0], k = clamp((e0 ?? 0) * 1.35), E = EXPR[en] || EXPR.neutral, p = this.p; this.t += dt;
    const q = 1 - Math.exp(-dt * (k > 0.85 && (en === 'scream' || en === 'gasp' || en === 'agony' || en === 'surprised') ? 30 : 12));
    for (const n of TEXT) { const z = ZERO[n], v = E[n] === undefined ? z : z + (E[n] - z) * (k < 0.2 ? 0 : k); p[n] = lerp(p[n], v, q); }
    // talking: the mouth on its own business, whatever the rest of the face feels
    const hu = st.hurt || NONE, talk = st.talk || 0; this.tk = lerp(this.tk, talk, 1 - Math.exp(-dt * 26));
    let open = p.open * (st.open === undefined ? 1 : st.open); const shut = st.closed || open < 0.16; if (st.closed) open = 0;
    const mo = Math.max(p.mo * (1 - 0.35 * this.tk), this.tk * (0.3 + 0.22 * Math.abs(Math.sin(this.t * 5.3)))), mw = p.mw * (1 - 0.26 * this.tk * Math.abs(Math.sin(this.t * 7.1 + 1)));
    const L = g ? g.L : [0, 0], R = g ? g.R : [0, 0], pu = p.pu * (g ? g.pupil : 1), r = (v, u = 4) => Math.round(v * u) / u, bl = r(clamp(Math.max(st.blush || 0, p.blush)), 6), cry = p.tears > 0.2, tick = cry || p.sweat > 0.3 ? Math.floor(this.t * 8) % 24 : 0, cold = s.cold > 0.5 ? 1 : 0;
    const a = { open: r(open, 12), low: r(p.low, 8), tilt: r(p.tilt, 4), arc: p.arc > 0.55 ? 1 : 0, sq: p.sq > 0.5 ? 1 : 0, bY: r(p.bY, 5), bT: r(p.bT, 5), bA: r(p.bA), mw: r(mw * this.mk, 3), mc: r(p.mc, 5), mo: r(mo, 10), mt: Math.round(p.mt), mg: p.mg > 0.5 ? 1 : 0, ms: r(p.ms), wob: p.wob > 0.4 ? 1 : 0, pu: r(pu, 6), heart: p.heart > 0.5 ? 1 : 0, wink: p.wink > 0.5 ? 1 : 0, roll: p.roll > 0.5 ? 1 : 0, down: r(p.down, 3),
      lx: r(L[0] * 4.6, 1.5), ly: r(L[1] * 3.2, 1.5), rx: r(R[0] * 4.6, 1.5), ry: r(R[1] * 3.2, 1.5), bl, tick, tears: cry ? 1 : 0, sweat: p.sweat > 0.3 || s.sweat ? 1 : 0, shut: shut ? 1 : 0, dead: st.dead ? 1 : 0, e: hu.e || '', j: hu.j ? 1 : 0, f: hu.f || '', cold };
    let key = this.mn + '|'; for (const n in a) key += a[n] + ',';
    if (key === this.key) return false; this.key = key; this._draw(a); return true;
  }

  _set(x, y, c, a = 1) {
    x = Math.floor(x); y = Math.floor(y); if (x < 0 || y < 0 || x >= N || y >= N) return; const i = (y * N + x) * 4, d = this.img.data;
    if (a >= 1) { d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = 255; return; } d[i] += (c[0] - d[i]) * a; d[i + 1] += (c[1] - d[i + 1]) * a; d[i + 2] += (c[2] - d[i + 2]) * a;
  }
  _oval(cx, cy, rx, ry, c, a = 1) { for (let y = Math.floor(cy - ry); y <= cy + ry; y++) for (let x = Math.floor(cx - rx); x <= cx + rx; x++) { const u = (x + 0.5 - cx) / rx, v = (y + 0.5 - cy) / ry; if (u * u + v * v <= 1) this._set(x, y, c, typeof a === 'function' ? a(u * u + v * v, x, y) : a); } }

  _draw(a) {
    this.img.data.set(this.worn || this.base); this.hl = [];
    const S = (x, y, c, k) => this._set(x, y, c, k), { W, H, T, gap } = this;
    // blood in the cheeks: a feeling, the cold, drink
    const bl = Math.max(a.bl * 0.72, a.cold * 0.36, this.paint * 0.16); if (bl > 0.02) for (const q of [-1, 1]) for (let y = 0; y < 4; y++) for (let x = -6; x < 6; x++) { const e = (y === 0 || y === 3 ? 1 : 0) + (x === -6 || x === 5 ? 1 : 0); if (e < 2) S(32 + q * (gap + W * 0.72) + x, this.bot + 1 + y, [240, 104, 112], bl * (e ? 0.34 : 0.56)); }
    if (a.bl > 0.75) for (const q of [-1, 1]) for (let i = -1; i < 2; i++) for (let k = 0; k < 3; k++) S(32 + q * (gap + W * 0.72) + i * 4 - k + 1, this.bot + 1.6 + k, [222, 70, 92], 0.42);
    if (a.cold) for (let x = -2; x < 2; x++) for (let y = 0; y < 2; y++) S(32 + x, this.bot - 1 + y, [232, 96, 98], 0.4);
    for (const sd of [-1, 1]) this._eye(sd, a);
    for (const sd of [-1, 1]) this._brow(sd, a);
    this._mouth(a);
    if (a.tears) for (const sd of [-1, 1]) for (const [u, ph] of [[0.24, 0], [0.86, 9]]) { const x = 32 + sd * (gap + W * u), n = (a.tick + ph + (sd > 0 ? 5 : 0)) % 24, y0 = this.bot + 1; for (let y = y0; y < 63; y++) { S(x, y, [188, 220, 250], 0.42); S(x + 1, y, [206, 232, 254], 0.3); } this._oval(x + 1, y0 + n * 0.5, 1.6, 2.1, [226, 242, 255], 0.92); if (u > 0.5) this._oval(32 + sd * (gap + W * 0.5), this.bot - 0.6, W * 0.4, 1.3, [224, 240, 255], 0.7); }
    if (a.sweat && !a.dead) for (const [x, y0, ph] of [[8, 26, 0], [54, 30, 9]]) { const y = y0 + ((a.tick + ph) % 24) * 0.5; this._oval(x, y, 1.6, 2.3, [208, 232, 250], 0.88); S(x - 1, y - 1, [255, 255, 255], 0.9); }
    if (a.f) this._blood(a.f);
    if (this.over) for (const [x, y, c, k] of this.over) for (let v = 0; v < 4; v++) for (let u = 0; u < 4; u++) { const e = noise(x * 4 + u, y * 4 + v, 9); if (e < 0.08) continue; S(x * 4 + u, y * 4 + v, e < 0.3 ? ramp(c, -0.16) : c, k); }
    this.g.putImageData(this.img, 0, 0); this.tex.needsUpdate = true;
  }

  // sd -1: at the image's left (their right eye). i counts out from the nose
  _eye(sd, a) {
    const { W, H, T, gap, th, bot } = this, S = (x, y, c, k) => this._set(x, y, c, k), bone = this.lb[sd < 0 ? 'R' : 'L'], X = (i) => (sd < 0 ? Math.round(32 - gap) - 1 - i : Math.round(32 + gap) + i), me = sd < 0 ? 'r' : 'l', L = this.lash, R = Math.round, reach = R(this.reach);
    const raise = (y, tilt, sy = 1) => { bone.visible = true; bone.position.y = 8 - y / 8; bone.rotation.z = sd * tilt; bone.scale.set(1, sy, 1); };
    if (a.e.toLowerCase().includes(me)) { this._swollen(sd, a); raise(T + H * 0.56, 0, 0.5); return; }
    const wink = a.wink && sd > 0, arc = (a.arc && a.open > 0.05 && a.open < 0.98) || (wink && !a.sq), open = wink ? 0 : a.open, shut = open < 0.2 || arc, lidc = ramp(this.skin, -0.06), sh = this.shadow ? mix(lidc, this.shadow, 0.34) : lidc;
    if (shut) {
      // closed, the bar is all there is of it: down where the eye was; an arch of steps for a smile; two strokes that meet for pain
      const y0 = arc ? T + H * 0.66 : a.sq ? T + H * 0.44 : T + H * 0.66, t = Math.max(2, th * 0.74), n = W + reach;
      for (let i = -1; i < n; i++) {
        const u = (i + 0.5) / W, st = arc ? -R((1 - Math.min(1, Math.abs(u - 0.5) * 2)) * H * 0.4) : a.sq ? R((u - 0.0) * -4 + 1) : i >= W ? 0 : i < 1 ? -0.4 : 0; if (arc && i >= W + 1) continue;
        for (let k = 0; k < t; k++) S(X(i), y0 + st + k - t / 2, L, k + 1 > t ? 0.6 : 1); if (a.sq && i >= 0 && i < W) for (let k = 0; k < t * 0.8; k++) S(X(i), y0 + 5 + R(u * 4) + k - t / 2, L); if (!arc && !a.sq && i >= n - 3 && reach > 1) for (let k = 0; k < 2.4; k++) S(X(i), y0 + t / 2 + k, L); if (!arc && !a.sq && this.shadow && i >= 0 && i < W) for (let y = T; y < y0 - t / 2; y++) S(X(i), y, sh);
      }
      if (this.wing > 0.3 && !arc && !a.sq) for (const [i, l] of [[W * 0.36, 2], [W * 0.72, 2]]) for (let k = 0; k < l; k++) { S(X(R(i)), y0 + t / 2 + k, L); S(X(R(i) + 1), y0 + t / 2 + k, L, 0.7); }
      if (arc || a.sq) bone.visible = false; else raise(y0, 0, t / th); return;
    }
    const tilt = -a.tilt * 2.3 - this.slant * 0.7, wide = open > 1.02 ? (open - 1) * 10 : 0, drop = (1 - Math.min(1, open)) * H * 0.88 - wide + a.down * 0.8, low = R(a.low * H * 0.34), top = (i) => R(T + drop + tilt * ((i + 0.5) / W - 0.5)), foot = R(bot + wide * 0.3) - low;
    const lk = sd < 0, gx = (lk ? a.rx : a.lx) * sd, gy = (lk ? a.ry : a.ly) * 0.8 + a.down * 2.4 + (a.roll ? -H * 0.7 : 0), iw = R(this.iw * (0.86 + 0.14 * clamp(a.pu, 0.4, 1.6))), i0 = clamp(R((W - iw) * 0.56 + gx), 0, W - iw), I = this.glow || this.iris, pale = lum(I) > 0.55, SC = mix([200, 224, 240], this.skin, 0.06), SD = [146, 174, 204];
    // the blocks: pale, and in it the coloured one
    for (let i = 0; i < W; i++) {
      const x = X(i), y0 = top(i), y1 = foot - (i === W - 1 || i === 0 ? 1 : 0), inI = i >= i0 && i < i0 + iw;
      for (let y = R(T - 1); y < y0; y++) S(x, y, sh);
      for (let y = y0; y < y1; y++) {
        const d = y - y0, v = clamp((y - gy - T) / H); let c;
        if (!inI || v > 0.985 || (a.roll && y > T + H * 0.3)) c = mix(SC, SD, d < 1 ? 0.8 : d < 3 ? 0.45 : i === W - 1 ? 0.3 : 0);
        else if (this.glow) c = ramp(I, 0.1 + v * 0.4);
        else {
          // dark under the bar, clearing downwards, lightest at the foot: in flat steps, and in patches
          const e = i === i0 || i === i0 + iw - 1; c = ramp(I, (v < 0.16 ? -0.62 : v < 0.32 ? -0.44 : v < 0.5 ? -0.24 : v < 0.68 ? -0.04 : v < 0.86 ? 0.16 : 0.34) + patch(i, y, this.seed, 2, 2) * 0.05 - (e ? (pale ? 0.24 : 0.12) : 0)); const pw = R(iw * 0.36 * a.pu), pi = i0 + R((iw - pw) / 2); if (i >= pi && i < pi + pw && v > 0.24 && v < 0.24 + 0.34 * a.pu) c = mix(ramp(I, -0.9), [20, 14, 22], 0.35);
        }
        S(x, y, c);
      }
      S(x, y1, ramp(this.skin, -0.2), 0.5);
    }
    // the bar: over the eye and past it, its outer end turned down, a lash standing up from it
    const bar = (i, y, h, k = 1) => { for (let q = 0; q < h; q++) S(X(i), y - 1 - q, L, q + 1 > h ? 0.62 * k : k); };
    for (let i = -1; i < W + reach; i++) bar(i, top(clamp(i, 0, W - 1)) - R(this.slant * 0.35 * Math.max(0, i - W + 1) * 0.5), th * (i < 0 ? 0.7 : 1));
    if (reach > 2) for (let i = W + reach - 4; i < W + reach; i++) for (let k = 0; k < 3.2 - (i === W + reach - 4 ? 1 : 0); k++) S(X(i), top(W - 1) + k - R(this.slant * 0.35 * (i - W + 1) * 0.5), L);
    if (this.wing > 0.3) for (let i = R(W * 0.3); i < R(W * 0.3) + 4; i++) bar(i, top(i) - th, i === R(W * 0.3) + 1 || i === R(W * 0.3) + 2 ? 1.8 : 1); if (this.wing > 1.15) for (let i = R(W * 0.8); i < R(W * 0.8) + 3; i++) bar(i, top(W - 1) - th, 1.4);
    // the light in it, high on the image's left in both
    if (!this.glow && !a.dead && !a.roll) {
      const xa = Math.min(X(i0), X(i0 + iw - 1)), ya = Math.max(top(i0) + 1, R(T + H * 0.1 + gy)), D = (x, y, c, k) => { const i = sd < 0 ? X(0) - x : x - X(0); if (i >= 0 && i < W && y >= top(i) && y < foot) S(x, y, c, k); }, G = a.heart ? 'heart' : this.glint;
      if (G === 'heart') for (let v = 0; v < 6; v++) for (let u = 0; u < 7; u++) { if (HEART[v][u] === 'X') D(xa - (iw < 8 ? 1 : 0) + u, ya + v, [240, 252, 255]); }
      else if (G === 'star') for (const [u, v] of [[2, 0], [2, 1], [0, 2], [1, 2], [2, 2], [3, 2], [4, 2], [2, 3], [2, 4], [1, 1], [3, 1], [1, 3], [3, 3]]) D(xa + u, ya + v, [244, 252, 255]); else for (let v = 0; v < 4; v++) for (let u = 0; u < 4; u++) { if (H > 11 || (u < 3 && v < 3)) D(xa + 1 + u, ya + v, [240, 252, 255]); }
      if (G !== 'heart' && H > 10) for (let v = 0; v < 2; v++) for (let u = 0; u < 2; u++) D(xa + iw - 3 + u, R(foot - 4 + low) + v, ramp(I, 0.9), 0.8); this.hl.push([(xa + 2) / 4, (ya + 2) / 4]);
    }
    raise(top(W / 2) - th / 2, -tilt / W);
  }

  _brow(sd, a) {
    const { W, T, gap, th } = this, S = (x, y, c, k) => this._set(x, y, c, k), say = clamp((Math.abs(a.bT) + Math.abs(a.bY) * 0.5 + a.bA * 0.5) * 1.2 - 0.62), on = Math.max(this.browOn, say), b = this.bb[sd < 0 ? 'R' : 'L']; b.visible = on > 0.45; if (on < 0.12) return;
    const n = Math.round(W * (this.soft > 0.5 ? 0.66 : 1.04)), x0 = gap + W / 2 + 0.4 - n / 2, asym = a.bA * (sd < 0 ? 0.9 : -0.5), y0 = T - th - lerp(2.6, 4.6, this.soft) - (a.bY + asym) * 2.8 + clamp((1 - a.open) * 2, 0, 2.4), slope = a.bT * 4.6;
    for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, y = Math.round(y0 - (0.5 - u) * slope - (u > 0.3 && u < 0.76 ? this.arch : 0)); for (let k = 0; k < this.bh; k++) S(sd < 0 ? 31 - x0 - i : 32 + x0 + i, y - k, this.brow, (k + 1 > this.bh ? 0.6 : 1) * clamp(on * 1.4)); }
    b.position.y = 8 - (y0 - this.bh / 2 + 0.5 - this.arch * 0.4) / 8; b.rotation.z = (sd * slope) / n;
  }

  // an eye a blow has shut: swollen over, dark, a slit; one that is gone: sunk, and what has run from it dried on the cheek
  _swollen(sd, a) {
    const { W, H, T, gap } = this, S = (x, y, c, k) => this._set(x, y, c, k), gone = a.e.includes(sd < 0 ? 'R' : 'L'), D = this.worn || this.base, at = (x, y) => { const i = (clamp(Math.floor(y), 0, 63) * N + clamp(Math.floor(x), 0, 63)) * 4; return [D[i], D[i + 1], D[i + 2]]; }, cx = 32 + sd * (gap + W / 2), cy = T + H * 0.52;
    for (let y = Math.floor(cy - H); y < cy + H; y++) for (let x = Math.floor(cx - W); x < cx + W; x++) { const u = (x + 0.5 - cx) / (W / 2 + 3), v = (y + 0.5 - cy) / (H / 2 + 3.2), r = u * u + v * v; if (r > 1) continue; const c = at(x, y), lo = v > 0.12; S(x, y, mix(c, gone ? [60, 14, 24] : lo ? [118, 40, 80] : [204, 98, 112], (gone ? 0.86 : lo ? 0.72 : 0.58) * (r < 0.6 ? 1 : 0.62))); if (!gone && v < -0.22 && v > -0.6 && Math.abs(u) < 0.5) S(x, y, mix(c, [255, 206, 200], 0.55)); }
    const ys = cy + 1.4, n = Math.round(W * 0.86); for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, c = 1 - (2 * u - 1) * (2 * u - 1), x = cx - n / 2 + i; for (let k = 0; k < (gone ? 1 + c * 3 : 1.6); k++) S(x, ys + c * 1.2 - k, gone ? [16, 4, 8] : this.lash); if (gone) S(x, ys + c * 1.2 + 1, [104, 8, 16]); }
    if (gone) for (const [x, l] of [[-4, 9], [0, 14], [3, 7]]) for (let y = 0; y < l; y++) { S(cx + x + Math.sin(y * 0.5) * 0.6, ys + 2 + y, y > l - 4 ? [92, 6, 12] : [142, 10, 18], 0.9); S(cx + x + 1, ys + 2 + y, [120, 8, 14], 0.6); } else for (let i = 0; i < 7; i++) S(cx - 3 + i, cy + H * 0.5 + 2, [92, 30, 76], 0.5);
  }

  _blood(w) {
    const y = this.my, o = this.seed % 2 ? -1 : 1, red = [150, 12, 18], dark = [106, 5, 11], run = (x, a, b, wd) => { for (let q = a; q < b; q++) for (let k = 0; k < wd; k++) this._set(x + k + Math.sin(q * 0.7) * 0.5, q, q > b - 3 || k === wd - 1 ? dark : red, 0.94); };
    if (w.includes('n')) { this._oval(32 + o * 1.5, this.bot + 2, 1.8, 1.2, dark); run(30 + o * 2, this.bot + 2, Math.min(64, y + 7), 4); run(31 - o * 3, this.bot + 2, y + 3, 3); for (let x = 27; x < 37; x++) this._set(x, y - 1, red, 0.55); }
    if (w.includes('m')) { for (let x = 25; x < 39; x++) { this._set(x, y, red, 0.8); this._set(x, y + 1, dark, 0.7); } run(31 + o * 4, y, 64, 4); run(30 - o * 5, y, Math.min(64, y + 5), 3); }
  }

  // none at rest; then as small as will do: a stroke of two texels whose ends step up or down, or an open block
  _mouth(a) {
    const y0 = Math.round(this.my), S = (x, y, c, k) => this._set(x, y, c, k), lip = this.lip, line = this.paint ? ramp(lip, -0.3) : mix(ramp(this.skin, -0.5), [150, 50, 58], 0.4), w = Math.max(2, Math.round(a.mw * 1.15)), sk = a.j ? (this.seed % 2 ? 4 : -4) : Math.round(a.ms), mo = a.j ? Math.max(0.55, a.mo) : a.mo, X = 32 + sk;
    // (a jaw that is broken: hanging open, out to one side, and that side of it swollen dark)
    if (a.j) { const cx = 32 + Math.sign(sk) * 17; for (let y = Math.floor(y0 - 5); y < 64; y++) for (let x = cx - 9; x < cx + 9; x++) { const r = Math.hypot((x + 0.5 - cx) / 9, (y + 0.5 - y0 - 1) / 6); if (r < 1) S(x, y, r < 0.55 ? [122, 44, 84] : [184, 84, 100], r < 0.55 ? 0.6 : 0.42); } }
    const say = Math.max(this.mouthOn, clamp(Math.abs(a.mc - ZERO.mc) * 2.2 - 0.9), a.ms ? 1 : 0, a.wob, a.puff ? 1 : 0);
    if (mo < 0.1) {
      if (say < 0.15) return; const up = a.mc > 0.75 ? -2 : a.mc > 0.5 ? -1 : a.mc < -0.75 ? 2 : a.mc < -0.12 ? 1 : 0, lips = this.paint || this.full > 0.5;
      for (let x = -w; x < w; x++) { const e = Math.abs(x + 0.5) > w - 1.6, q = a.wob ? (x & 2 ? 1 : 0) : 0, y = y0 + (e ? up : 0) + q; S(X + x, y, line, say); S(X + x, y + 1, e || !lips ? line : lip, (e ? 0.75 : lips ? 1 : 0.45) * say); if (lips && !e) { S(X + x, y + 1, lip); if (Math.abs(x + 0.5) < w - 2.4) S(X + x, y + 2, lip, 0.85); } } if (lips) S(X - 1, y0 + 1, ramp(lip, 0.6), 0.8); return;
    }
    const h = Math.max(2, Math.round(1.6 + mo * 7)), dark = [86, 28, 40], deep = [54, 16, 28], teeth = [248, 246, 242], tongue = [226, 106, 118], t = y0 - Math.round(h * (a.mc > 0.5 ? 0.24 : 0.46)), smile = a.mc > 0.5, frown = a.mc < -0.4;
    for (let x = -w; x < w; x++) { const e = Math.abs(x + 0.5), k = e > w - 1.2 ? 2 : e > w - 2.4 ? 1 : 0, T0 = t + (smile ? 0 : k), B0 = Math.min(63, t + h - (frown || a.mt > 1 ? Math.min(1, k) : k) + (a.j ? Math.round((x / w) * (this.seed % 2 ? 1.6 : -1.6)) : 0)); for (let y = T0; y < B0; y++) { const d = y - T0; let c = h > 4 && d > 1 && d < h - 2 ? deep : dark; if (a.mt === 1 && d < (h > 5 ? 2 : 1) && k < 2) c = teeth; if (a.mt > 1) c = h > 3 && d === (B0 - T0) >> 1 ? ramp(teeth, -0.42) : x % 3 === 0 ? ramp(teeth, -0.14) : teeth; if (a.mg && h > 4 && y >= B0 - 2 && k === 0) c = tongue; S(X + x, y, c); } if (this.paint || this.full > 0.5) { S(X + x, T0 - 1, lip); S(X + x, B0, lip); } else S(X + x, B0, ramp(this.skin, -0.2), 0.5); }
  }

  dispose() { this.tex.dispose(); }
}
