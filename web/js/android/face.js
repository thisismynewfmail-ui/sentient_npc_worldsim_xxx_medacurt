// The faces of androids: a 64 x 64 texture on the front of the head, drawn afresh whenever what it shows has changed - and
// whatever is lit in it (eyes, a tube, a row of lamps) stays lit in the dark: the texture's alpha is how much a texel glows.
//
// People's faces are frames; these are mechanisms, so an expression here is a set of positions - the lids, the brows, the
// iris, the mouth's width, opening and curve - that the servos run to and through (EXPR, eased by update): a nandroid's face
// goes from curious to worried, it does not switch.  How much of a feeling gets as far as the face is the class's
// (catalog.py "show"): everything of a nandroid's, most of a fembot's, a Basic's not at all - it has a lamp that blinks.
//
// Drawn in texels, square on, no smoothing: dolls for a world made of blocks.  A worn face shows it: a crack from the
// hairline, a lid that has dropped, the paint gone from a cheek; at 1, one eye is dark in an open socket.
//
//   new AndroidFace(shop, design, cls)   .tex  .update({expr, open, gaze, talk, blush, closed, dead}, dt)  .dispose()
//   and set by the model: .power 0..1, .glitch 0..1, .off, .rest (how the lids lie when nobody is looking out)
import * as THREE from 'three';
import { rgbOf, clamp, lerp, mixHex, shadeHex, seeded } from './kit.js';

const N = 64;
// the paint pot: a square of texels and what can be put on it
class Paint {
  constructor() { this.d = new Uint8Array(N * N * 4); }
  fill(c, g = 0) { const d = this.d; for (let i = 0; i < d.length; i += 4) { d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = g; } }
  px(x, y, c, a = 1, g = null) {
    x |= 0; y |= 0; if (x < 0 || y < 0 || x >= N || y >= N) return;
    const i = (y * N + x) * 4, d = this.d;
    if (a >= 1) { d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; } else { d[i] += (c[0] - d[i]) * a; d[i + 1] += (c[1] - d[i + 1]) * a; d[i + 2] += (c[2] - d[i + 2]) * a; }
    if (g !== null) d[i + 3] = a >= 1 ? g * 255 : d[i + 3] + (g * 255 - d[i + 3]) * a;
  }
  each(x0, y0, x1, y1, fn) { x0 = Math.max(0, Math.floor(x0)); y0 = Math.max(0, Math.floor(y0)); x1 = Math.min(N - 1, Math.ceil(x1)); y1 = Math.min(N - 1, Math.ceil(y1)); for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) fn(x, y); }
  oval(cx, cy, rx, ry, c, a = 1, g = null, clip = null) { this.each(cx - rx - 1, cy - ry - 1, cx + rx + 1, cy + ry + 1, (x, y) => { const u = (x + 0.5 - cx) / rx, v = (y + 0.5 - cy) / ry; if (u * u + v * v <= 1 && (!clip || clip(x, y, u, v))) this.px(x, y, c, a, g); }); }
  hoop(cx, cy, rx, ry, w, c, a = 1, g = null, clip = null) { this.each(cx - rx - w, cy - ry - w, cx + rx + w, cy + ry + w, (x, y) => { const u = x + 0.5 - cx, v = y + 0.5 - cy, r = Math.hypot(u / rx, v / ry), k = Math.min(rx, ry); if (Math.abs(r - 1) * k <= w / 2 && (!clip || clip(x, y, u, v))) this.px(x, y, c, a, g); }); }
  rect(x, y, w, h, c, a = 1, g = null) { this.each(x, y, x + w - 1, y + h - 1, (X, Y) => this.px(X, Y, c, a, g)); }
  line(x0, y0, x1, y1, w, c, a = 1, g = null) {
    const dx = x1 - x0, dy = y1 - y0, L = dx * dx + dy * dy || 1e-6, r = w / 2;
    this.each(Math.min(x0, x1) - r - 1, Math.min(y0, y1) - r - 1, Math.max(x0, x1) + r + 1, Math.max(y0, y1) + r + 1, (x, y) => { const t = clamp(((x + 0.5 - x0) * dx + (y + 0.5 - y0) * dy) / L), u = x + 0.5 - x0 - t * dx, v = y + 0.5 - y0 - t * dy; if (u * u + v * v <= r * r + 0.06) this.px(x, y, c, a, g); });
  }
  // a stroke through three points, thick in the middle
  arc(a, b, c, w, col, al = 1, g = null, taper = 0.6) { let p = a; for (let i = 1; i <= 10; i++) { const t = i / 10, q = [lerp(lerp(a[0], b[0], t), lerp(b[0], c[0], t), t), lerp(lerp(a[1], b[1], t), lerp(b[1], c[1], t), t)]; this.line(p[0], p[1], q[0], q[1], w * (1 - taper * Math.abs(t - 0.55) * 1.5), col, al, g); p = q; } }
  bits(rows, x, y, s, c, a = 1, g = null) { rows.forEach((r, j) => { for (let i = 0; i < r.length; i++) if (r[i] !== '.' && r[i] !== ' ') this.rect(x + i * s, y + j * s, s, s, c, a, g); }); }
}
// a terminal's letters, 3 x 5
const L35 = { A: '25755', B: '65656', C: '74447', D: '65556', E: '74647', F: '74644', G: '74557', H: '55755', I: '72227', J: '11157', K: '55655', L: '44447', M: '57755', N: '65555', O: '75557', P: '75744', Q: '75573', R: '75655', S: '74717', T: '72222', U: '55557', V: '55552', W: '55775', X: '55255', Y: '55722', Z: '71247', 0: '75557', 1: '26227', 2: '71747', 3: '71717', 4: '55711', 5: '74717', 6: '74757', 7: '71122', 8: '75757', 9: '75717', '.': '00002', '-': '00700', '?': '71302', '!': '22202', '>': '42124', '_': '00007', ' ': '00000' };
function type(P, s, x, y, k, c, g = 1) { for (const ch of String(s).toUpperCase()) { const r = L35[ch] || '00000'; P.bits([...r].map((d) => { const v = +d; return (v & 4 ? '#' : '.') + (v & 2 ? '#' : '.') + (v & 1 ? '#' : '.'); }), x, y, k, c, 1, g); x += 4 * k; } }

// ------------------------------------------------------------------------------------------------- expressions
// lt, lb: the upper and lower lid, 0 open .. 1 shut; by: the brows up (+); bi: their inner ends up (+) or down (-); ew: the eye
// itself wider; ps: the iris's size; mw, mo, mc: the mouth's half width, how far open, its curve (+ a smile); th: teeth 0..1,
// to: tongue; sk: skewed to one side; tr: a tremble; te: tears; bl: blush; gy: where the eyes would rather look
const E0 = { lt: 0.06, lb: 0, by: 0, bi: 0, ew: 1, ps: 1, mw: 4.2, mo: 0, mc: 0.28, th: 0, to: 0, sk: 0, tr: 0, te: 0, bl: 0, gy: 0, as: 0 };
const X = (o) => ({ ...E0, ...o });
const EXPR = {
  neutral: X({}), content: X({ mc: 0.6, mw: 5, by: 0.5 }), happy: X({ mc: 0.85, mw: 7.4, mo: 5.6, th: 1, to: 1, by: 2, lb: 0.1 }), smitten: X({ mc: 0.7, mw: 5, lt: 0.2, by: 1.2, bi: 0.8, bl: 0.7, ps: 1.16 }),
  blushing: X({ mc: 0.45, mw: 3.4, lt: 0.16, bi: 1.2, bl: 1, gy: 0.5 }), proud: X({ mc: 0.6, mw: 5, lt: 0.34, by: 1.4, bi: -0.6, sk: 0.4 }), curious: X({ mo: 2.2, mw: 2, mc: 0, by: 2.2, ew: 1.06, as: 0.7 }),
  surprised: X({ mo: 4, mw: 2.6, mc: 0, by: 3.2, ew: 1.1, ps: 0.84 }), scared: X({ mo: 3.4, mw: 4.4, mc: -0.5, by: 2.2, bi: 2.6, ew: 1.1, ps: 0.68, tr: 0.5, th: 0.7 }), worried: X({ mo: 2.2, mw: 4.2, mc: -0.5, bi: 2.3, by: 0.6, ew: 1.03, ps: 0.88, sk: 0.4, to: 0.6 }),
  uneasy: X({ mc: -0.2, mw: 4.2, bi: 1.6, sk: 0.5, ps: 0.92 }), sad: X({ mc: -0.6, mw: 4.2, lt: 0.24, bi: 2.4, by: -0.2, gy: 0.4 }), crying: X({ mc: -0.85, mw: 4.6, mo: 1.8, lt: 0.34, lb: 0.14, bi: 2.8, te: 1, tr: 0.4 }),
  angry: X({ mc: -0.5, mw: 4.6, mo: 1.6, th: 1, lt: 0.24, lb: 0.12, by: -1.4, bi: -2.4, ps: 0.86 }), disgusted: X({ mc: -0.45, mw: 5, mo: 2, th: 1, lt: 0.46, lb: 0.2, bi: 1.4, sk: 0.7 }), ashamed: X({ mc: -0.3, mw: 3.2, lt: 0.44, bi: 2, bl: 0.8, gy: 0.9 }),
  bored: X({ mc: 0.0, mw: 3.8, lt: 0.46, by: -0.3 }), pain: X({ mc: -0.5, mw: 5, mo: 2, th: 1, lt: 0.72, lb: 0.26, bi: 2.6, tr: 0.4 }), sleepy: X({ mc: 0.2, mw: 3, lt: 0.6 }), playful: X({ mc: 0.8, mw: 5.6, mo: 3, th: 1, to: 0.6, by: 1.6, as: 1, lb: 0.1 }),
  dreamy: X({ mc: 0.6, mw: 4.4, lt: 0.42, by: 1, bi: 0.8, gy: -0.6 }), humming: X({ mo: 2.2, mw: 2.2, mc: 0, lt: 0.7 }), agony: X({ mc: -0.4, mw: 6, mo: 6, th: 1, to: 1, lt: 0.86, lb: 0.4, bi: 3, tr: 1 }), scream: X({ mc: -0.2, mw: 5.6, mo: 7.4, th: 1, to: 1, bi: 2.8, by: 2.4, ew: 1.14, ps: 0.5, tr: 0.7 }),
  gritted: X({ mw: 5.6, mo: 2.4, th: 1, mc: -0.2, lt: 0.4, lb: 0.2, by: -1, bi: -1.4 }), wince: X({ mw: 4.8, mo: 1.8, th: 1, mc: -0.4, lt: 0.5, lb: 0.2, bi: 2, as: -1 }), gasp: X({ mo: 5, mw: 3, mc: 0, by: 2.6, bi: 1.8, ew: 1.12, ps: 0.66 }),
  seized: X({ mw: 6, mo: 2.6, th: 1, mc: -0.1, ew: 1.16, ps: 0.4, by: 2, bi: 2, tr: 1 }), winded: X({ mo: 3.4, mw: 3, mc: -0.2, lt: 0.3, bi: 2 }), dazed: X({ mo: 1.4, mw: 3, mc: 0, lt: 0.46, bi: 1, ps: 1.1, as: 0.5 }), rolled: X({ mo: 2, mw: 3, lt: 0.4, gy: -2.2 }),
};
const KEYS = Object.keys(E0), QUANT = { lt: 0.04, lb: 0.05, by: 0.5, bi: 0.4, ew: 0.03, ps: 0.06, mw: 0.5, mo: 0.5, mc: 0.12, th: 0.5, to: 0.5, sk: 0.25, tr: 0.5, te: 0.5, bl: 0.2, gy: 0.2, as: 0.34 };
const SHOW = { basic: 0, fembot: 0.85, nandroid: 1, labor: 0.35, tracked: 0.2, errand: 0.8 };

export class AndroidFace {
  constructor(S, d, cls) {
    this.S = S; this.d = d; this.cls = cls; this.q = S.q;
    this.P = new Paint();
    this.tex = new THREE.DataTexture(this.P.d, N, N, THREE.RGBAFormat, THREE.UnsignedByteType);
    this.tex.colorSpace = THREE.SRGBColorSpace;
    this.tex.magFilter = THREE.NearestFilter; this.tex.minFilter = THREE.LinearMipmapLinearFilter; this.tex.generateMipmaps = true;
    this.cur = { ...E0 }; this.hl = []; this.power = 1; this.glitch = 0; this.off = false;
    this.t = (S.seed % 1000) / 37; this.last = 0; this.key = ''; this.gx = 0; this.gy = 0; this.talk = 0; this.word = null; this.wordT = 0;
    this.r = seeded(S.seed + 5); this.stat = 0;
    const P = S.P, rgb = (h) => rgbOf(h);
    this.c = { shell: rgb(d.faceOf || S.shellHex), eye: rgb(P.e || P.g || '#ffffff'), iris: rgb(P.i || shadeHex(P.e || '#8090ff', 0.5)), lip: rgb(P.lip || '#6a3a34'), ink: rgb('#1d1a20'), lid: rgb(P.lid || mixHex(S.shellHex, '#9a8a78', 0.34)), blush: rgb(P.blush || '#e8868a'),
      g: rgb(P.g || '#ffffff'), hair: rgb(P.h || '#40302a'), dark: rgb('#0c0d11'), white: [250, 250, 252], brow: rgb(mixHex(P.h || '#40302a', '#1d1a20', 0.72)) };
    this.kind = cls === 'nandroid' ? 'doll' : cls === 'fembot' ? 'fem_' + d.face : (cls === 'errand' ? 'o_eyes' : cls === 'tracked' ? 't_lens' : (cls === 'labor' ? 'l_' : 'b_') + d.head);
    this.draw();
  }
  dispose() { this.tex.dispose(); }

  // st: person.js's, once a frame (dt: the time since)
  update(st, dt = 0.033) {
    dt = clamp(dt, 0.001, 0.25);
    this.t += dt;
    const show = SHOW[this.cls] ?? 1, [en, ei0] = st.expr || ['neutral', 0], ei = clamp((ei0 || 0) * 1.5) * show;
    const a = EXPR.neutral, b = EXPR[en] || EXPR.neutral, c = this.cur, k = 1 - Math.exp(-dt * (this.cls === 'nandroid' ? 13 : 9));
    const base = this.d.lid || 0;
    for (const x of KEYS) { let v = lerp(a[x], b[x], ei); if (x === 'lt') v = Math.max(v, base * (en === 'scared' || en === 'surprised' || en === 'scream' ? 0.2 : 1)); if (x === 'bl') v = Math.max(v, (st.blush || 0) * show); c[x] += (v - c[x]) * k; }
    let open = st.open ?? 1;
    if (st.closed || this.off || st.dead) open = 0;
    this.shut = 1 - open;
    const jump = this.glitch > 0.25 && this.r() < this.glitch * dt * 7;
    const gx = clamp(st.gaze ? st.gaze[0] : 0, -1, 1) + (jump ? this.r() - 0.5 : 0), gy = clamp((st.gaze ? st.gaze[1] : 0) + c.gy * 0.6, -1.4, 1.2);
    // (the eyes go in small quick steps, as eyes do)
    if (Math.abs(gx - this.gx) > 0.1 || Math.abs(gy - this.gy) > 0.1 || jump) { this.gx += (gx - this.gx) * Math.min(1, dt * 26); this.gy += (gy - this.gy) * Math.min(1, dt * 26); }
    this.talk += ((st.talk || 0) - this.talk) * Math.min(1, dt * 24);
    this.speaking = (st.talk || 0) > 0.02; this.en = en; this.ei = ei0 || 0;
    this.stat = this.glitch > 0.12 && this.r() < this.glitch * 0.5 ? this.r() : 0;
    const k2 = KEYS.map((x) => Math.round(c[x] / QUANT[x])).join() + '|' + Math.round(this.shut * 12) + '|' + Math.round(this.gx * 9) + ',' + Math.round(this.gy * 9) + '|' + Math.round(this.talk * 5) + '|' + (this.stat * 99 | 0) + '|' + (this.off ? 1 : 0) + '|' + Math.round(this.power * 6)
      + '|' + (this.live ? Math.floor(this.t * this.live) : 0) + '|' + (c.tr > 0.3 ? Math.floor(this.t * 14) : 0) + '|' + (this.speaking ? 1 : 0);
    if (k2 === this.key) return;
    this.key = k2;
    this.draw();
  }

  draw() {
    const P = this.P, f = KINDS[this.kind] || (this.kind.startsWith('l_') ? KINDS.l_visorbox : this.kind.startsWith('b_') ? KINDS.b_glass : KINDS.fem_mask);
    this.hl = [];
    f.call(this, P, this.c, this.cur);
    this.wear(P);
    if (this.stat) for (let i = 0; i < 5; i++) { const y = Math.floor(this.r() * N), h = 1 + Math.floor(this.r() * 3), dx = Math.floor((this.r() - 0.5) * 14); this.shift(y, h, dx); }
    this.tex.needsUpdate = true;
  }
  shift(y, h, dx) { const d = this.P.d, row = new Uint8Array(N * 4); for (let j = y; j < Math.min(N, y + h); j++) { row.set(d.subarray(j * N * 4, (j + 1) * N * 4)); for (let x = 4; x < N - 4; x++) { const s = clamp(x - dx, 4, N - 5); for (let k = 0; k < 4; k++) d[(j * N + x) * 4 + k] = row[s * 4 + k]; } } }

  // what the years have done to it (on faces that are a face: a screen has its own way of failing)
  wear(P) {
    if (this.q > 3 || !(this.kind === 'doll' || this.kind.startsWith('fem_')) || this.d.face === 'chrome') return;
    const r = seeded(this.S.seed + 71), ink = [38, 30, 28], n = 5 - this.q;
    for (let i = 0; i < n; i++) {
      // cracks: in from the hairline or the jaw, forking
      let x = r() < 0.5 ? 6 + r() * 12 : 46 + r() * 12, y = r() < 0.6 ? 2 : 60, a = (y < 30 ? 1.2 : -1.2) + (r() - 0.5);
      if (x > 32 && y < 30) a = Math.PI - a;
      for (let s = 0; s < 4 + (3 - this.q) * 2; s++) { const l = 3 + r() * 5, X2 = x + Math.cos(a) * l, Y2 = y + Math.sin(a) * l; P.line(x, y, X2, Y2, this.q <= 1 ? 1.5 : 1, ink, 0.85, 0); if (r() < 0.3) P.line(X2, Y2, X2 + (r() - 0.5) * 8, Y2 + r() * 5, 1, ink, 0.7, 0); x = X2; y = Y2; a += (r() - 0.5) * 1.3; }
    }
  }
  lampOn() { return this.off ? 0 : this.power; }
}

// ================================================================================================= how each kind is drawn (this: the face)
const KINDS = {
  // ---- a nandroid: the porcelain doll.  Painted for the mask it goes on (nandroid.js: 8 texels to a pixel, the eyes where EYE is), so
  // what is drawn here lies in the sockets and along the lips that are modelled there
  doll(P, c, e) {
    const d = this.d, q = this.q, tr = e.tr > 0.3 ? Math.sin(this.t * 60) * 0.5 : 0, on = this.lampOn(), eg = this.S.g.eye * 0.03, EX = 14.88, CY = 31.6, RX = 11.5 * (1 + eg), RY = 12.8 * (1 + eg), ink = c.ink, sh = c.shell, lidc = c.lid;
    P.fill(sh);
    // the glaze: warm where the light goes into it - cheeks, nose, chin, the lids - and a cool shade where the fringe hangs over
    const warm = mix(sh, [255, 190, 172], 0.34), cool = mix(sh, [150, 146, 178], 0.5);
    P.each(0, 0, 63, 63, (x, y) => { const u = x + 0.5 - 32, v = y + 0.5, a = Math.abs(u); let w = 0.55 * Math.exp(-(((a - 19) / 10) ** 2) - ((v - 47) / 8) ** 2) + 0.4 * Math.exp(-((u / 4) ** 2) - ((v - 44) / 3.6) ** 2) + 0.24 * Math.exp(-((u / 8) ** 2) - ((v - 60) / 4) ** 2); if (w > 0.03) P.px(x, y, warm, Math.min(1, w)); const s = clamp((17 - v) / 11) * 0.5 + clamp((a - 27) / 6) * 0.34; if (s > 0.02) P.px(x, y, cool, s); });
    // blush: a disc of paint low on each cheek, its edge broken, a lighter touch where it catches the light
    const ba = q <= 1 ? 0.2 : q === 2 ? 0.46 : 0.7, bl = mix(c.blush, [255, 92, 108], e.bl * 0.45);
    for (const s of [-1, 1]) { const k = (q === 2 && s > 0 ? 0.4 : 1) * ba, cx = 32 + s * 20.6, cy = 48.8, rx = 7.4 + e.bl, ry = 6.2 + e.bl * 0.8; P.each(cx - rx - 2, cy - ry - 2, cx + rx + 2, cy + ry + 2, (x, y) => { const r = Math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry); if (r > 1.14) return; const edge = r > 0.98 ? 0.3 : r > 0.84 ? 0.72 : 1; P.px(x, y, r < 0.5 ? mix(bl, [255, 214, 206], 0.14) : bl, k * edge * ((x + y) % 2 && r > 0.84 ? 0.8 : 1)); }); P.line(cx - 3 * s - 1, cy - 3.4, cx - 3 * s + 1.6, cy - 4.2, 1, [255, 240, 234], 0.5 * k); }
    if (d.freckles) for (const s of [-1, 1]) for (const [x, y] of [[7, 45], [10, 46.6], [13, 44.8], [16, 45.6], [5, 46.8], [9, 48.8], [12, 48.4]]) P.px(32 + s * x, y, mix(sh, [150, 84, 50], 0.74), 0.8);
    const wreck = q <= 1 ? (this.S.seed % 2 ? 1 : -1) : 0;                   // (one eye gone: which)
    for (const s of [-1, 1]) {
      const cx = 32 + s * EX, wink = e.as > 0.5 && s > 0 ? 0.6 : e.as < -0.5 && s < 0 ? 0.75 : 0, droop = q === 2 && s === (this.S.seed % 2 ? 1 : -1) ? 0.3 : 0, pe = (u, v) => Math.pow(Math.pow(Math.abs(u), 2.5) + Math.pow(Math.abs(v), 2.5), 0.4);
      const lt = clamp(Math.max(e.lt + wink * 0.9 + droop, this.shut), 0, 1), lb = clamp(e.lb + wink * 0.3, 0, 0.5);
      // the seam from the hairline, through the brow, to the rim of the eye: a cut, and the light on its far edge
      P.line(cx, 0, cx + s * 0.4, CY - RY - 2, 1, ink, 0.9, 0); P.line(cx + s * 1.1, 0, cx + s * 1.5, CY - RY - 2.4, 1, [255, 255, 250], 0.4, 0);
      // round the socket: a shade in the crease above it, a thinner one below
      P.each(cx - RX - 5, CY - RY - 5, cx + RX + 5, CY + RY + 4, (x, y) => { const u = (x + 0.5 - cx) / RX, v = (y + 0.5 - CY) / RY, E = pe(u, v); if (E < 1 || E > 1.2) return; const k = v < 0 ? 0.22 * Math.min(1, -v * 1.6) : 0.16; if (k > 0.03) P.px(x, y, mix(lidc, [122, 104, 128], 0.3), k); });
      if (s === wreck) {
        // the socket, and what is in it
        P.each(cx - RX - 1, CY - RY - 1, cx + RX + 1, CY + RY + 1, (x, y) => { const E = pe((x + 0.5 - cx) / RX, (y + 0.5 - CY) / RY); if (E <= 1.02) P.px(x, y, E > 0.9 ? ink : E > 0.62 ? [30, 28, 32] : [17, 16, 20], 1, 0); });
        P.hoop(cx, CY, RX * 0.58, RX * 0.58, 1.6, [92, 94, 102], 1, 0); for (let i = 0; i < 6; i++) { const a = i * 1.047 + 0.3; P.line(cx + Math.cos(a) * RX * 0.34, CY + Math.sin(a) * RX * 0.34, cx + Math.cos(a) * RX * 0.84, CY + Math.sin(a) * RX * 0.84, 1, [120, 122, 130], 1, 0); }
        P.line(cx - 3, CY + 5, cx - 5, CY + 13, 1.2, [176, 58, 44], 1, 0); P.line(cx + 2, CY + 5, cx + 3, CY + 12, 1.2, [60, 96, 170], 1, 0);
        if (on > 0.2) { const p = 0.5 + 0.5 * Math.sin(this.t * 2); P.oval(cx + this.gx * 1.5, CY, 2.2, 2.2, mix([90, 20, 14], [255, 90, 60], p), 1, 0.9 * on); P.px(cx + this.gx * 1.5 - 1, CY - 1, [255, 220, 200], p, 0.9 * on); }
        this.browOf(P, c, e, cx, s, 0.5); continue;
      }
      // where the lids are: the upper one's edge is a bow, that turns over as it closes
      const shutUp = lt > 0.84, bowT = (u) => (shutUp ? 2.4 * (1 - u * u) : -2.2 * (1 - u * u) + 1.3) + (e.bi < -1 ? -s * u * 2.6 : e.bi > 1.4 ? s * u * 1.2 : 0), yT = CY - RY + lt * 1.96 * RY, yB = CY + RY - lb * 2 * RY, ly = (u) => yT + bowT(u);
      const dim = Math.max(0, on), eye = mix([86, 90, 112], c.eye, dim), iris = mix([46, 48, 62], c.iris, dim), deep = mix(iris, [8, 8, 26], 0.62), ix = cx + this.gx * RX * 0.4 + tr, iy = CY + this.gy * RY * 0.34 + 0.4, ir = 4.3 * e.ps, jr = 6.4 * e.ps;
      P.each(cx - RX - 1, CY - RY - 1, cx + RX + 1, CY + RY + 1, (x, y) => {
        const u = (x + 0.5 - cx) / RX, v = (y + 0.5 - CY) / RY, E = pe(u, v); if (E > 1) return; const Y = y + 0.5, L = lt < 0.03 ? -99 : ly(u);
        if (Y < L) {
          // the lid itself: porcelain over the glass, rounder in the middle, its crease, a warmer edge
          const t = clamp((Y - (CY - RY)) / Math.max(4, L - (CY - RY))), k = 0.5 - 0.42 * Math.sin(t * 2.7) + Math.abs(u) * 0.22; P.px(x, y, mix(sh, lidc, clamp(k + 0.28)), 1, 0); if (E > 0.93) P.px(x, y, mix(lidc, ink, 0.4), 0.7, 0); else if (L - Y < 2) P.px(x, y, mix(lidc, [150, 110, 108], 0.4), 0.55, 0); return;
        }
        if (lb > 0.02 && Y > yB - 1.6 * (1 - u * u)) { P.px(x, y, mix(sh, lidc, 0.3 + 0.4 * Math.abs(u)), 1, 0); if (Y - (yB - 1.6 * (1 - u * u)) < 1.1) P.px(x, y, mix(lidc, ink, 0.5), 0.8, 0); return; }
        // the glass: lit from behind - paler toward the foot of it, a ring let into it, dark round the edge and under the lid
        let col = mix(eye, [255, 255, 255], 0.30 * dim * clamp((v + 0.1) * 0.9) * (1 - E * 0.5)), gl = 0.92; const under = Y - Math.max(L, CY - RY * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2.5)), 0.4));
        if (Math.abs(E - 0.74) < 0.04) col = mix(col, [255, 255, 255], 0.16); if (E > 0.9) col = mix(col, iris, 0.5); if (under < 4.4) col = mix(col, iris, (1 - under / 4.4) * 0.62);
        // the iris: a ring, spokes, a glow in the lower part of it; the pupil, and a point of light a long way in
        const a = (x + 0.5 - ix) / ir, b = (y + 0.5 - iy) / jr, z = a * a + b * b;
        if (z < 1) { gl = 0.62; col = z > 0.66 ? mix(iris, deep, 0.5) : mix(iris, eye, clamp(0.1 + b * 0.62)); if (z > 0.3 && z < 0.66 && (Math.round(Math.atan2(b, a) * 5.1 + 20) % 2)) col = mix(col, eye, 0.2); if (z < 0.2) { col = deep; gl = 0.3; } if (z < 0.022) { col = mix(deep, c.eye, 0.8 * dim); gl = 0.9; } }
        else if (z < 1.34) col = mix(col, iris, 0.3);
        P.px(x, y, col, 1, dim * gl);
      });
      // the light in them: a big one up and to the side, a small one down across from it (hearts, when there is somebody)
      if (on > 0.25 && lt < 0.62) {
        const hx = Math.round(ix - 4.4), hy = Math.round(iy - 5.4), W2 = [255, 255, 255], ok = (X, Y) => { const u = (X + 0.5 - cx) / RX; return Y + 0.5 > ly(u) + 1.6 && pe(u, (Y + 0.5 - CY) / RY) < 0.94; };
        const rows = this.en === 'smitten' || this.en === 'blushing' ? ['##.##', '#####', '.###.', '..#..'] : ['.##.', '####', '####', '.##.']; rows.forEach((r, j) => { for (let i = 0; i < r.length; i++) if (r[i] === '#' && ok(hx + i, hy + j)) P.px(hx + i, hy + j, W2, 0.96, on); });
        for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) if (ok(Math.round(ix + 2.6) + i, Math.round(iy + 4) + j)) P.px(Math.round(ix + 2.6) + i, Math.round(iy + 4) + j, W2, i + j === 2 ? 0.45 : 0.72, 0.9 * on);
        this.hl.push([Math.round(cx / 4), Math.round(CY / 4)]);
      }
      // the line of the upper lid: heavy in the middle and heavier at its outer end, where it flicks up; the lower one a thread
      const up = (u) => (lt < 0.03 ? CY - RY * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2.5)), 0.4) : ly(u));
      for (let x = Math.floor(cx - RX - 1); x <= Math.ceil(cx + RX); x++) { const u = (x + 0.5 - cx) / RX; if (Math.abs(u) > 1.02) continue; const o = u * s, h = Math.pow(Math.max(0, 1 - Math.pow(Math.min(1, Math.abs(u)), 2.5)), 0.4) * RY, y = up(clamp(u, -0.995, 0.995)); if (y - CY > h + 0.8) continue; const w = 1.5 + 0.8 * clamp(o + 0.2) - 0.5 * clamp(-o - 0.4); P.rect(x, Math.round(y - w * 0.62), 1, Math.max(1, Math.round(w)), ink, 1, 0); if (!shutUp) P.px(x, Math.round(CY + h - 0.7), ink, 0.4 + 0.4 * clamp(o), 0); }
      if (lt < 0.55) { const X = cx + s * RX * 0.9, y = Math.max(up(s * 0.9), CY - RY * 0.55); P.line(X, y, X + s * 2.6, y - 2.2, 1.7, ink, 1, 0); P.line(X + s * 2.4, y - 2.2, X + s * 4.2, y - 4.4, 1, ink, 1, 0); for (const [v, o2] of [[-0.62, 1], [0.1, 1], [0.5, 1]]) if (Math.abs(v) < 0.6) P.line(cx + s * RX * 0.97, CY + v * RY, cx + s * RX * 1.0, CY + v * RY + 2, 1, ink, 0.5 * o2, 0); }
      if (shutUp) for (const f of [0.35, 0.72]) P.line(cx + s * RX * f, ly(s * f) + 1, cx + s * RX * f + s * 1.4, ly(s * f) + 3, 1, ink, 0.9, 0);          // (closed: the lashes lie on the cheek)
      this.browOf(P, c, e, cx, s, 1);
      if (e.te > 0.4) { const y = CY + RY + ((this.t * 9 + s * 3) % 10); P.line(cx + s * 3, CY + RY - 2, cx + s * 3.6, y, 1.8, [176, 208, 250], 0.55, 0.16); P.oval(cx + s * 3.6, y, 1.6, 2.4, [186, 216, 252], 0.95, 0.3); P.px(cx + s * 3.6 - 1, y - 1, [255, 255, 255], 0.9, 0.5); P.rect(cx - 5, CY + RY - 2, 10, 1, [196, 222, 252], 0.7, 0.3); }
    }
    // under the nose, and the mouth: a line of paint in the crease of the lips (or painted lips, if she was given them); open, it is a mouth
    P.rect(30, 46, 4, 1, mix(sh, [120, 84, 84], 0.6), 0.5); const L = c.lip, red = L[0] - Math.max(L[1], L[2]) > 74, talk = this.speaking ? this.talk : 0, mo = this.off ? 0 : Math.max(e.mo * (this.speaking ? 0.5 : 1), talk * 5), mc = this.off ? 0 : e.mc, mw = Math.max(2.2, lerp(e.mw * 1.05, 4.4 + talk, this.speaking ? 0.5 : 0)), sk = e.sk * 1.3, my = 53.2, j = e.tr > 0.3 ? Math.sin(this.t * 44) * 0.5 : 0;
    const lipY = (u) => my - mc * 2.6 * (u * u - 0.35) + sk * u + j + (e.mc < -0.1 && e.tr > 0.3 ? Math.sin(u * 6 + this.t * 3) * 0.6 : 0);
    if (mo < 0.9) {
      if (red) for (let x = -4; x <= 4; x++) { const u = x / 4.4, a = Math.abs(x), y = Math.round(lipY(u * 0.8)); P.px(32 + x, y - 1, L, a === 0 ? 0.45 : a < 4 ? 0.95 : 0.4, 0); P.px(32 + x, y + 1, mix(L, [255, 196, 192], 0.18), a < 4 ? 0.95 : 0.3, 0); if (a < 3) P.px(32 + x, y + 2, L, 0.7, 0); if (x === 1 || x === 2) P.px(32 + x, y + 1, [255, 232, 228], 0.55, 0); }
      let q0 = null; for (let i = 0; i <= 16; i++) { const u = i / 8 - 1, p = [32 + u * mw, lipY(u)]; if (q0) P.line(q0[0], q0[1], p[0], p[1], Math.abs(u) > 0.8 ? 0.9 : 1.25, mix(L, ink, red ? 0.55 : 0.25), 1, 0); q0 = p; }
      if (mc > 0.3) for (const s of [-1, 1]) P.px(32 + s * (mw + 0.9) - 0.5, lipY(1) - 0.9, mix(sh, L, 0.5), 0.6, 0);
      if (!red) P.rect(30, Math.round(lipY(0)) + 2, 4, 1, mix(sh, [150, 104, 100], 0.4), 0.45);
    } else {
      // (the corners held, the jaw let down: teeth above, a tongue below, dark behind)
      const top = (u) => lipY(u) - (mc > 0.2 ? 0 : mo * 0.38 * (1 - u * u)), h = (u) => mo * 1.08 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), mc > 0.4 ? 2.6 : 2.1)), 0.62);
      for (let x = Math.floor(32 - mw - 1); x <= Math.ceil(32 + mw); x++) { const u = (x + 0.5 - 32) / mw; if (Math.abs(u) > 1) continue; const a = Math.round(top(u)), b = Math.round(top(u) + h(u)); for (let y = a; y <= b; y++) { const v = (y - a) / Math.max(1, b - a + 1); let q2 = [46, 16, 24]; if (e.th > 0.4 && v < (mo > 4 ? 0.28 : 0.42) && Math.abs(u) < 0.88) q2 = [248, 244, 238]; else if (e.th > 0.4 && mc < 0 && v > 0.7 && mo < 5) q2 = x % 2 ? [236, 230, 220] : [214, 206, 196]; else if ((e.to > 0.4 || talk) && v > 0.6 && Math.abs(u) < 0.62) q2 = v > 0.8 ? [222, 116, 122] : [198, 86, 96]; P.px(x, y, q2, 1, 0); } const lp = red ? L : mix(L, ink, 0.3); P.px(x, a - 1, lp, 1, 0); P.px(x, b + 1, lp, red ? 1 : 0.8, 0); if (red) P.px(x, b + 2, mix(L, [255, 190, 186], 0.2), 0.7, 0); }
      for (const s of [-1, 1]) P.px(32 + s * mw - 0.5, lipY(s), ink, 0.8, 0);
    }
  },

  // ---- fembots: a person's face, cut in cells (fembot.js FACES, 8 texels to a pixel, the eyes where FEYE is)
  fem_mask(P, c, e) { fem(P, this, c, e, { lit: 1, seams: 1 }); },
  fem_manneq(P, c, e) { fem(P, this, c, e, { painted: 1 }); },
  fem_lens(P, c, e) { fem(P, this, c, e, { lens: 1, seams: 1 }); },
  fem_opal(P, c, e) { fem(P, this, c, e, { opal: 1, lit: 1 }); },
  fem_chrome(P, c, e) { fem(P, this, c, e, { blank: 1 }); },
  fem_visor(P, c, e) {
    fem(P, this, c, e, { noeyes: 1, seams: 1 }); const on = this.lampOn() * (1 - this.shut * 0.9), y0 = 22, h = 14;
    P.rect(0, y0 - 2, 64, 2, mix(c.shell, [10, 10, 20], 0.7)); P.rect(0, y0, 64, h, [13, 12, 22], 1, 0); P.each(0, y0, 63, y0 + h - 1, (x, y) => { const k = clamp(1 - Math.abs(x - 10 - (y - y0) * 0.9) / 5) * 0.2 + clamp(1 - Math.abs(x - 22 - (y - y0) * 0.9) / 2) * 0.12; if (k > 0) P.px(x, y, [150, 170, 220], k); });
    // (what looks out of it: two bars, that lean and narrow as eyes would)
    const cy = y0 + 6.5 + this.gy * 2, hh = Math.max(1, Math.round(5 * (1 - e.lt * 0.75) * e.ew)); for (const s of [-1, 1]) for (let i = 0; i < 13; i++) { const x = 32 + s * (7 + i) + this.gx * 4, d = Math.round(-s * 0 + (e.bi > 0.5 ? (6 - i) * 0.24 * -Math.min(2, e.bi) : e.bi < -0.5 ? (6 - i) * 0.3 : 0)), k = on * (i === 0 || i === 12 ? 0.6 : 1); P.rect(Math.round(x), Math.round(cy - hh / 2 + d), 1, hh, mix([24, 14, 34], c.eye, k), 1, k); P.px(Math.round(x), Math.round(cy - hh / 2 + d), [255, 255, 255], 0.35 * k, k); }
  },
  fem_dots(P, c, e) {
    // two square lights in a black plane
    P.fill(c.shell); const on = this.lampOn() * (1 - this.shut), g = mix(c.shell, [255, 255, 255], 0.05); P.each(0, 0, 63, 63, (x, y) => { if (Math.abs(x - y * 0.6 - 6) < 5) P.px(x, y, g, 0.8); });
    for (const s of [-1, 1]) { const x = Math.round(32 + s * 13.3 + this.gx * 5) - 3, h = Math.max(1, Math.round(6 * (1 - e.lt * 0.8) * e.ew)), y = Math.round(29 + this.gy * 3 - e.by * 0.6 - h / 2), t = e.bi > 1 ? 1 : e.bi < -1 ? -1 : 0; if (on > 0.03) { P.rect(x - 1, y - 1, 8, h + 2, c.eye, 0.14 * on, 0.14 * on); P.rect(x, y, 6, h, c.eye, on, on); if (t && h > 2) P.rect(s * t > 0 ? x : x + 4, y, 2, 1, c.shell, 1, 0); } else P.rect(x, y + 2, 6, 1, [58, 58, 66], 1, 0); }
    if (this.speaking && on > 0.2) for (let i = 0; i < 9; i++) { const h = 1 + Math.round(Math.abs(Math.sin(this.t * 17 + i * 1.7)) * 4 * this.talk); P.rect(23 + i * 2, Math.round(50 - h / 2), 1, h, c.eye, 0.85, 0.8 * on); } this.live = this.speaking ? 14 : 0;
  },

  // ---- Basics: what they have instead of a face
  b_crt(P, c, e) { screen(P, this, c, 'crt'); void e; }, b_wedge(P, c, e) { screen(P, this, c, 'term'); void e; }, b_oval(P, c) { screen(P, this, c, 'tv'); }, b_panel(P, c) { screen(P, this, c, 'app'); }, b_vector(P, c) { screen(P, this, c, 'vector'); },
  b_lcd(P, c) {
    // one line of liquid crystal: it says what it is doing, and nothing else
    const on = this.lampOn(); P.fill([38, 42, 36]); P.rect(3, 14, 58, 36, mix([92, 102, 78], c.g, 0.35 * on), 1, 0.35 * on); const s = this.say(), w = s.length * 8 - 2, x = w > 54 ? 5 - ((this.t * 9) % (w + 8)) : 32 - w / 2;
    if (on > 0.05 && !(this.shut > 0.5 && !this.off)) for (const o of [0, w + 16]) { type(P, s, Math.round(x + o), 27, 2, [28, 34, 26], 0.12); if (w <= 54) break; }
    P.rect(0, 0, 64, 14, [38, 42, 36], 1, 0); P.rect(0, 50, 64, 14, [38, 42, 36], 1, 0); P.rect(0, 0, 3, 64, [38, 42, 36], 1, 0); P.rect(61, 0, 3, 64, [38, 42, 36], 1, 0); this.live = w > 54 ? 9 : 1;
  },
  b_lamps(P, c) { P.fill(rgbOf(this.S.P.s2)); const on = this.lampOn() * (1 - this.shut * 0.9); for (const s of [-1, 1]) lamp(P, 32 + s * 15, 22, 11.5, c.g, on * (0.8 + 0.2 * Math.sin(this.t * 3 + s)), this.gx * 2.4, this.gy * 2); grille(P, 32, 49, 22, 9, c.g, this.speaking ? this.talk * on : 0); this.live = this.speaking ? 14 : 2; },
  b_bellhop(P, c) { one(P, this, c, 17); }, b_cone(P, c) { one(P, this, c, 19); }, t_lens(P, c) { tracks(P, this, c); }, o_eyes(P, c, e) { small(P, this, c, e); },
  b_tin(P, c) {
    P.fill(rgbOf(this.S.shellHex)); const on = this.lampOn() * (1 - this.shut);
    for (const s of [-1, 1]) { P.oval(32 + s * 13, 24, 7.4, 7.4, [26, 24, 24]); P.oval(32 + s * 13 + this.gx * 2, 24 + this.gy * 2, 3.6, 3.6, mix([50, 40, 34], c.g, on), 1, on); P.hoop(32 + s * 13, 24, 7.8, 7.8, 1.4, rgbOf(this.S.P.a)); }
    const jaw = this.speaking ? Math.round(this.talk * 6) : 0; P.rect(16, 44, 32, 12, [34, 32, 32]); for (let i = 0; i < 6; i++) P.rect(17 + i * 5, 44, 4, 5, [170, 172, 170]); for (let i = 0; i < 6; i++) P.rect(17 + i * 5, 50 + jaw, 4, 5, [150, 152, 150]); if (jaw) P.rect(17, 49, 30, jaw, mix([20, 16, 14], c.g, 0.5 * on), 1, 0.5 * on);
  },
  b_blank(P, c) { P.fill(c.shell); const on = this.lampOn() * (1 - this.shut); P.oval(32, 34, 18, 20, shade(c.shell, 0.985), 1); if (this.speaking) P.rect(27, 47, 10, 1, shade(c.shell, 0.9), 0.5 + 0.5 * this.talk); for (const s of [-1, 1]) P.oval(32 + s * 11 + this.gx, 29, 5, 3.4, shade(c.shell, 0.955), 0.7 * on); },
  b_dummy(P, c) { P.fill(c.shell); P.line(32, 0, 32, 63, 1, shade(c.shell, 0.66), 0.8); for (let i = 0; i < 9; i++) P.line(30, 4 + i * 7, 34, 5 + i * 7, 1, shade(c.shell, 0.5), 0.8); const on = this.lampOn() * (1 - this.shut); for (const s of [-1, 1]) { P.line(32 + s * 9 + this.gx, 29, 32 + s * 17 + this.gx, 29.5, 1, rgbOf('#f4f4f0'), 0.35 + 0.4 * on); } P.line(28, 46, 36, 46, 1, rgbOf('#f4f4f0'), 0.3 + (this.speaking ? 0.5 * this.talk : 0)); },
  b_glass(P, c) { glass(P); const on = this.lampOn() * (1 - this.shut); for (const s of [-1, 1]) { P.oval(32 + s * 10 + this.gx * 4, 30 + this.gy * 3, 4.6, 4.6, c.g, 0.2 * on, 0.2 * on); P.oval(32 + s * 10 + this.gx * 4, 30 + this.gy * 3, 2, 2.4, c.g, on, on); } if (this.speaking) P.rect(24, 46, 16, 1, c.g, this.talk, this.talk * on); },
  b_ring(P, c) {
    const on = this.lampOn() * (this.speaking ? 0.7 + 0.3 * this.talk : 0.5 + 0.12 * Math.sin(this.t * 1.6)) * (1 - this.shut * 0.8); glass(P); P.hoop(32, 31, 17, 17, 3.4, c.g, 1, on, null); if (on < 0.98) P.hoop(32, 31, 17, 17, 3.4, [20, 28, 36], 1 - on, null);
    const a = this.gx * 1.1 - Math.PI / 2 + this.gy * 0.2; P.hoop(32, 31, 17, 17, 3.4, [255, 255, 255], 0.8 * on, on, (x, y, u, v) => Math.cos(Math.atan2(v, u) - a) > 0.94); this.live = 6;
  },
  b_bar(P, c) { P.fill(c.shell); const on = this.lampOn() * (1 - this.shut); P.rect(6, 27, 52, 5, [10, 10, 12]); P.each(7, 28, 56, 30, (x, y) => { const k = (0.3 + 0.7 * Math.exp(-(((x - 32 - this.gx * 17) / 9) ** 2))) * on; P.px(x, y, mix([24, 26, 30], c.g, k), 1, k); }); if (this.speaking) P.rect(32 - 9 * this.talk, 46, 18 * this.talk, 1, c.g, 0.7, 0.6 * on); },
  b_dots(P, c) { P.fill(rgbOf(this.S.P.s2)); const on = this.lampOn(); for (const s of [-1, 1]) { const x = 32 + s * 12 + this.gx * 3, y = 30 + this.gy * 2.4; if (this.shut > 0.5) P.rect(x - 5, y, 10, 2, [30, 28, 30]); else { P.oval(x, y, 5.6, 6.6, [24, 22, 26]); P.rect(x - 3, y - 4, 2, 2, [255, 255, 255], on, on * 0.7); } } P.line(27, 45, 37, 45, 1.6, [40, 34, 36]); if (this.speaking) P.oval(32, 45, 4, 1 + 3 * this.talk, [40, 34, 36]); },
  b_loupe(P, c) { P.fill(c.shell); const on = this.lampOn() * (1 - this.shut * 0.9); lamp(P, 19, 28, 8, c.g, on, this.gx * 2, this.gy * 2); lamp(P, 44, 28, 14, c.g, on, this.gx * 3.4, this.gy * 3); P.hoop(44, 28, 14, 14, 2, rgbOf('#b98a3e')); grille(P, 32, 53, 12, 4, c.g, this.speaking ? this.talk * on : 0); },
  b_bust(P, c, e) { P.fill(c.shell); const dk = shade(c.shell, 0.6), on = this.lampOn(); for (const s of [-1, 1]) { const cx = 32 + s * 13, sh = this.shut > 0.5; P.oval(cx, 31, 7, sh ? 1 : 4, shade(c.shell, 1.12)); if (!sh) { P.oval(cx + this.gx * 3, 31 + this.gy, 2.2, 2.6, [48, 36, 26]); P.px(cx + this.gx * 3 - 1, 30, c.g, on, on * 0.8); } P.arc([cx - 7, 29], [cx, 24.6], [cx + 7, 29], 1.4, dk); P.arc([cx - 8, 22 - (s < 0 ? 0 : e.by * 0.2)], [cx, 18], [cx + 8, 22], 1.8, dk); } P.arc([24, 50], [32, 51 + (this.speaking ? this.talk * 2 : 0)], [40, 50], 1.6, mix(dk, [120, 60, 50], 0.4)); if (this.speaking) P.oval(32, 51, 5, 0.6 + 2.4 * this.talk, [44, 26, 22]); },
  b_slot(P, c) { P.fill(c.shell); const on = this.lampOn() * (1 - this.shut * 0.9); P.rect(8, 22, 48, 12, [16, 18, 16]); for (const s of [-1, 1]) lamp(P, 32 + s * 12 + this.gx * 4, 28, 4.4, c.g, on, 0, 0); for (let i = 0; i < 6; i++) P.rect(10 + i * 9, 21, 2, 14, shade(c.shell, 0.8)); grille(P, 32, 48, 14, 6, c.g, this.speaking ? this.talk * on : 0); },
  b_cage(P, c) { P.fill([44, 46, 50]); const on = this.lampOn() * (1 - this.shut); for (const s of [-1, 1]) { P.rect(32 + s * 14 - 6, 10, 12, 26, [22, 22, 26]); const k = on * (0.72 + 0.28 * Math.sin(this.t * 21 + s) * (0.3 + this.glitch)); P.rect(32 + s * 14 - 1 + this.gx * 2, 14, 2, 18, mix([60, 30, 16], c.g, k), 1, k); P.oval(32 + s * 14, 23, 5, 11, c.g, 0.26 * k, 0.3 * k); } grille(P, 32, 50, 16, 6, c.g, this.speaking ? this.talk * on : 0); this.live = 9; },

  // ---- labor robots: glass, slits and lamps
  l_visorbox(P, c) { glass(P, 1); const on = this.lampOn() * (1 - this.shut * 0.8), x = 32 + this.gx * 17; for (let i = 0; i < 5; i++) { const k = (1 - i * 0.18) * on; P.rect(x - 4 + i * 0 - (i % 2 ? i : -i) * 1.6, 33 + this.gy * 5, 2, 2, c.g, k, k); } P.oval(x, 34 + this.gy * 5, 5.5, 3, c.g, 0.24 * on, 0.3 * on); if (this.speaking) for (let i = 0; i < 9; i++) { const h = Math.abs(Math.sin(this.t * 15 + i * 2.1)) * 6 * this.talk; P.rect(23 + i * 2, 50 - h / 2, 1, h, c.g, 0.7, 0.6 * on); } this.live = this.speaking ? 14 : 0; },
  l_dome(P, c) { glass(P, 1); const on = this.lampOn() * (1 - this.shut); for (const s of [-1, 1]) { P.oval(32 + s * 9 + this.gx * 8, 32 + this.gy * 5, 5, 5, c.g, 0.18 * on, 0.2 * on); P.oval(32 + s * 9 + this.gx * 8, 32 + this.gy * 5, 2, 2.4, c.g, on, on); } if (this.speaking) P.hoop(32, 48, 5, 5, 1, c.g, this.talk, this.talk * on); },
  l_grille(P, c) { P.fill([30, 28, 26]); const on = this.lampOn() * (1 - this.shut * 0.8), f = 0.75 + 0.25 * Math.sin(this.t * 5) * Math.sin(this.t * 3.1); for (let i = 0; i < 7; i++) { const w = 26 - Math.abs(i - 3) * 2; P.rect(32 - w, 8 + i * 7, w * 2, 3, mix([48, 28, 20], c.g, on * f * (0.55 + 0.45 * Math.exp(-((i - 2.4 - this.gy * 2) ** 2) * 0.5))), 1, on * f * 0.8); } if (this.speaking) P.rect(14, 43, 36, 6, c.g, this.talk, this.talk * on); this.live = 7; },
  l_porthole(P, c) { P.fill(shade(rgbOf(this.S.shellHex), 0.5)); lamp(P, 32, 32, 27, [52, 60, 66], 0.0, 0, 0); P.oval(32, 32, 26, 26, [16, 20, 24]); const on = this.lampOn() * (1 - this.shut * 0.9); lamp(P, 32 + this.gx * 8, 32 + this.gy * 6, 10, c.g, on, 0, 0); P.line(16, 20, 26, 12, 2, [210, 224, 232], 0.4, 0.1); if (this.speaking) P.hoop(32 + this.gx * 8, 32 + this.gy * 6, 13 + this.talk * 3, 13 + this.talk * 3, 1.2, c.g, 0.7, 0.5 * on); },
  l_cab(P, c) { glass(P); P.rect(30, 0, 4, 64, shade(rgbOf(this.S.shellHex), 0.8)); const on = this.lampOn() * (1 - this.shut * 0.9); for (const s of [-1, 1]) lamp(P, 32 + s * 15 + this.gx * 3, 32 + this.gy * 3, 7, c.g, on, 0, 0); if (this.speaking) P.rect(6, 56, 52 * this.talk, 2, c.g, 0.8, 0.7 * on); },
  l_slab(P, c) { P.fill(shade(rgbOf(this.S.shellHex), 0.9)); const on = this.lampOn() * (1 - this.shut); for (const s of [-1, 1]) { P.rect(32 + s * 15 - 5, 26, 10, 8, [20, 20, 20]); P.rect(32 + s * 15 - 3 + this.gx * 2, 28 + this.gy, 6, 4, c.g, on, on); } if (this.speaking) P.rect(22, 48, 20, 1 + 3 * this.talk, [20, 20, 20]); },
  l_periscope(P, c) { glass(P); lamp(P, 32 + this.gx * 5, 32 + this.gy * 5, 18, c.g, this.lampOn() * (1 - this.shut * 0.9), 0, 0); if (this.speaking) P.hoop(32, 32, 26, 26, 2, c.g, this.talk, this.talk); },
  l_riot(P, c) { P.fill([34, 40, 46]); const on = this.lampOn() * (1 - this.shut); P.each(0, 0, 63, 63, (x, y) => { if ((x + y) % 23 < 5) P.px(x, y, [70, 82, 92], 0.6); }); for (const s of [-1, 1]) lamp(P, 32 + s * 12 + this.gx * 3, 32 + this.gy * 3, 5, c.g, on, 0, 0); if (this.speaking) P.rect(18, 52, 28 * this.talk, 2, c.g, 0.7, 0.6 * on); },
  l_tri(P, c) { P.fill([26, 28, 22]); const on = this.lampOn() * (1 - this.shut * 0.9); lamp(P, 20 + this.gx * 3, 38 + this.gy * 2, 13, c.g, on, 0, 0); lamp(P, 45 - this.gx * 2, 24, 9, mix(c.g, [120, 220, 255], 0.6), on * 0.9, 0, 0); lamp(P, 46 + this.gx * 3, 47, 7, mix(c.g, [255, 230, 140], 0.7), on * (0.6 + 0.4 * Math.sin(this.t * 2.3)), 0, 0); this.live = 3; },
  l_sunk(P, c) { P.fill([20, 20, 20]); const on = this.lampOn() * (1 - this.shut * 0.85), y = 30 + this.gy * 4; P.each(4, y - 4, 59, y + 4, (x, yy) => { const k = (0.36 + 0.64 * Math.exp(-(((x - 32 - this.gx * 20) / 7) ** 2))) * on * (Math.abs(yy - y) < 2.4 ? 1 : 0.24); P.px(x, yy, mix([30, 18, 16], c.g, k), 1, k); }); if (this.speaking) for (let i = 0; i < 6; i++) P.rect(12 + i * 7, 48, 5, 2 + 5 * this.talk, mix([30, 18, 16], c.g, 0.5), 1, 0.4 * on); },
  l_hardhat(P, c) { P.fill(rgbOf(this.S.shellHex)); P.rect(4, 14, 56, 22, [24, 24, 28]); const on = this.lampOn() * (1 - this.shut * 0.9); for (const s of [-1, 1]) lamp(P, 32 + s * 14 + this.gx * 2.4, 25 + this.gy * 2, 8, c.g, on, 0, 0); P.oval(32, 50, 14, 10, [30, 30, 34]); P.oval(32, 50, 10, 7, this.speaking ? mix([60, 60, 66], c.g, this.talk) : [60, 60, 66], 1, this.speaking ? this.talk * 0.7 * on : 0); P.oval(32, 50, 4, 3, [20, 20, 22]); },
  l_miner(P, c) { P.fill(shade(rgbOf(this.S.P.s2), 0.8)); const on = this.lampOn() * (1 - this.shut * 0.9); lamp(P, 32, 13, 11, c.g, Math.max(0.2, on), 0, 0); for (const s of [-1, 1]) lamp(P, 32 + s * 14 + this.gx * 3, 37, 6, mix(c.g, [255, 190, 90], 0.5), on, 0, 0); grille(P, 32, 53, 18, 6, c.g, this.speaking ? this.talk * on : 0); },
  l_slit(P, c) { P.fill(shade(rgbOf(this.S.shellHex), 0.8)); const on = this.lampOn() * (1 - this.shut * 0.9); P.rect(8, 20, 48, 13, [14, 16, 18]); P.each(10, 22, 53, 30, (x, y) => { const k = (0.2 + 0.8 * Math.exp(-(((x - 32 - this.gx * 14) / 8) ** 2))) * on; P.px(x, y, mix([16, 24, 26], c.g, k), 1, k); }); for (let i = 0; i < 3; i++) P.rect(18, 44 + i * 5, 28, 2, this.speaking ? mix([16, 16, 18], c.g, this.talk * 0.7) : [22, 22, 24], 1, this.speaking ? this.talk * 0.5 : 0); },
  l_firehelm(P, c) { glass(P, 1); const on = this.lampOn() * (1 - this.shut); P.rect(0, 0, 64, 4, rgbOf(this.S.P.a)); for (const s of [-1, 1]) lamp(P, 32 + s * 13 + this.gx * 4, 32 + this.gy * 3, 6.4, c.g, on, 0, 0); if (this.speaking) P.rect(16, 50, 32, 1 + 4 * this.talk, c.g, 0.8, 0.7 * on); },
  l_barred(P, c) { P.fill([18, 18, 20]); const on = this.lampOn() * (1 - this.shut * 0.9); lamp(P, 32 + this.gx * 9, 30 + this.gy * 5, 11, c.g, on, 0, 0); for (let i = 0; i < 5; i++) P.rect(4 + i * 13, 0, 4, 64, shade(rgbOf(this.S.P.s2), 0.85)); P.rect(0, 14, 64, 4, shade(rgbOf(this.S.P.s2), 0.85)); P.rect(0, 46, 64, 4, shade(rgbOf(this.S.P.s2), 0.85)); if (this.speaking) P.rect(12, 56, 40 * this.talk, 3, c.g, 0.8, 0.7 * on); },
  l_knight(P, c) { P.fill(rgbOf(this.S.shellHex)); const on = this.lampOn() * (1 - this.shut * 0.85); P.rect(8, 24, 48, 8, [18, 22, 28]); P.rect(28, 24, 8, 34, [18, 22, 28]); P.each(10, 26, 53, 29, (x, y) => { const k = (0.42 + 0.58 * Math.exp(-(((x - 32 - this.gx * 14) / 8) ** 2))) * on; P.px(x, y, mix([20, 30, 38], c.g, k), 1, k); }); P.rect(31, 32, 2, 24, mix([20, 30, 38], c.g, (this.speaking ? this.talk : 0.24) * on), 1, (this.speaking ? this.talk : 0.24) * on); },
};
AndroidFace.prototype.browOf = function (P, c, e, cx, s, k) {
  // the brow: a thin arch, its inner end up for worry, down for temper
  const st = { soft: [0, 0, 3.4], high: [-1.2, 0, 4], arch: [-0.4, 0, 5], worry: [0, 1.4, 2.6], cool: [0.6, -0.8, 2.6], stern: [0.8, -0.8, 1.6], flat: [0.4, 0, 1.4] }[this.d.brow] || [0, 0, 3];
  const y = 11.6 + st[0] * 0.8 - e.by * 0.9, inn = (e.bi + st[1]) * 1.15, w = 9.2, up = e.as * (s > 0 ? 1.6 : 0), A = [cx - s * w, y - inn - up + 1.4], B = [cx - s, y - st[2] - up], C = [cx + s * w, y + 2.4 + inn * 0.3 - up];
  // (one stroke, drawn a column at a time so its edge is clean: thickest a third of the way out)
  const at = (t) => { const q = [lerp(lerp(A[0], B[0], t), lerp(B[0], C[0], t), t), lerp(lerp(A[1], B[1], t), lerp(B[1], C[1], t), t)]; return q; };
  for (let x = Math.ceil(Math.min(A[0], C[0])); x <= Math.floor(Math.max(A[0], C[0])); x++) { let lo = 0, hi = 1; const dir = C[0] > A[0] ? 1 : -1; for (let i = 0; i < 10; i++) { const m = (lo + hi) / 2; if ((at(m)[0] - x - 0.5) * dir < 0) lo = m; else hi = m; } const t = (lo + hi) / 2, p = at(t), th = 0.9 + 1.5 * Math.sin(Math.PI * Math.min(1, t * 1.15 + 0.1)) * (1 - t * 0.35); P.rect(x, Math.round(p[1] - th / 2), 1, Math.max(1, Math.round(th)), c.brow, k, 0); }
};
AndroidFace.prototype.say = function () {
  // a Basic's face is a line of text: what it is doing
  if (this.off) return ''; if (this.power < 0.12) return 'LOW CELL'; if (this.glitch > 0.4) return 'E' + String(10 + (this.t * 9 | 0) % 89) + '?';
  if (this.speaking) return this.talk > 0.4 ? '. . .' : '. .'; const e = this.en, k = this.ei || 0;
  if (k > 0.3) { if (['scared', 'agony', 'pain', 'scream', 'gritted', 'seized'].includes(e)) return 'FAULT'; if (['sad', 'crying'].includes(e)) return 'WAIT'; if (['curious', 'surprised'].includes(e)) return 'QUERY'; if (['happy', 'content', 'proud'].includes(e)) return 'OK'; }
  return 'READY';
};

const mix = (a, b, t) => { t = clamp(t); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; };
const shade = (c, k) => [Math.min(255, c[0] * k), Math.min(255, c[1] * k), Math.min(255, c[2] * k)];
function glass(P, streak = 0) { P.fill([13, 15, 19]); P.each(0, 0, 63, 63, (x, y) => { const k = clamp(1 - y / 30) * 0.22 + (streak && Math.abs(x - 14 - y * 0.35) < 4 ? 0.14 : 0) + (streak && Math.abs(x - 24 - y * 0.35) < 1.5 ? 0.1 : 0); if (k > 0) P.px(x, y, [150, 176, 200], k); }); }
function lamp(P, x, y, r, c, on, dx, dy) { P.oval(x, y, r, r, [24, 24, 28]); P.oval(x, y, r * 0.84, r * 0.84, mix(shade(c, 0.24), c, on * 0.8), 1, on * 0.85); P.oval(x + dx, y + dy, r * 0.42, r * 0.42, mix(shade(c, 0.4), [255, 255, 255], on * 0.75), 1, on); P.oval(x - r * 0.32, y - r * 0.36, r * 0.16, r * 0.16, [255, 255, 255], 0.75, 0.3); }
function grille(P, x, y, w, h, c, k) { for (let i = 0; i < Math.floor(h * 2 / 3); i++) P.rect(x - w, y - h + i * 3, w * 2, 1.4, k > 0.05 ? mix([18, 18, 20], c, k * 0.8) : [18, 18, 20], 1, k * 0.7); }
function one(P, F, c, r) { P.fill(shade(rgbOf(F.S.P.s2 || '#888888'), 0.9)); const on = F.lampOn(); P.oval(32, 32, r + 5, r + 5, [30, 28, 30]); lamp(P, 32 + F.gx * 3, 32 + F.gy * 3, r, c.g, on * (1 - F.shut * 0.9), F.gx * 2, F.gy * 2); if (F.shut > 0.1) { P.rect(0, 0, 64, 32 - (r + 5) + (r + 5) * 2 * F.shut * 0.5, shade(rgbOf(F.S.P.s2 || '#888888'), 0.7), 1, 0); P.rect(0, 64 - (32 - (r + 5) + (r + 5) * 2 * F.shut * 0.5), 64, 40, shade(rgbOf(F.S.P.s2 || '#888888'), 0.7), 1, 0); } if (F.speaking) P.hoop(32, 32, r + 7 + F.talk * 3, r + 7 + F.talk * 3, 1.4, c.g, 0.8, 0.7 * on); F.live = 0; }
function tracks(P, F, c) {
  // a chassis's own head: a camera or four
  P.fill([28, 30, 32]); const on = F.lampOn() * (1 - F.shut * 0.9), n = F.d.lens || 1, at = { 1: [[32, 32, 20]], 2: [[17, 32, 13], [47, 32, 13]], 3: [[20, 40, 14], [46, 24, 11], [47, 49, 7]], 4: [[13, 26, 9], [51, 26, 9], [25, 42, 7], [39, 42, 7]] }[n];
  for (const [x, y, r] of at) lamp(P, x + F.gx * 2, y + F.gy * 2, r, c.g, on, F.gx * r * 0.2, F.gy * r * 0.2); if (F.speaking) P.rect(20, 59, 24 * F.talk, 2, c.g, 0.8, 0.7 * on);
}

// a little one's: two round eyes (or one) behind a pane, with lids to them, and a line that thinks it is a mouth
function small(P, F, c, e) {
  P.fill([17, 18, 22]); P.each(0, 0, 63, 63, (x, y) => { const k = clamp(1 - y / 34) * 0.16; if (k > 0) P.px(x, y, [140, 160, 180], k); });
  const on = F.lampOn(), n = F.d.lens === 1 ? 1 : 2, r0 = n === 1 ? 19 : 12.5, Y = n === 1 ? 29 : 27, L = clamp(Math.max(e.lt * 0.8, F.shut)), lb = clamp(e.lb * 0.7), wide = 1 + (e.ew - 1) * 0.5, g = c.g, dim = shade(g, 0.2);
  for (let i = 0; i < n; i++) {
    const x = n === 1 ? 32 : i ? 47.5 : 16.5, r = r0 * clamp(wide, 0.8, 1.2), gx = F.gx * r * 0.34, gy = F.gy * r * 0.3; P.oval(x, Y, r + 2, r + 2, [40, 38, 40]); P.oval(x, Y, r, r, mix(dim, g, on * 0.92), 1, on * 0.8);
    P.oval(x + gx, Y + gy, r * 0.5 * clamp(0.75 + e.ps * 0.3, 0.6, 1.25), r * 0.5 * clamp(0.75 + e.ps * 0.3, 0.6, 1.25), [22, 18, 22], 1, 0); P.oval(x + gx - r * 0.2, Y + gy - r * 0.22, r * 0.17, r * 0.17, [255, 255, 255], 0.9, on * 0.6); P.oval(x + r * 0.34, Y + r * 0.42, r * 0.1, r * 0.1, [255, 255, 255], 0.5, on * 0.3);
    // (the lids: tin, coming down as far as it is tired, or cross, or shut; a brow's slant to their edge)
    const lid = shade(rgbOf(F.S.P.a || '#8a8070'), 0.62), sl = (n === 1 ? 0 : i ? 1 : -1) * (e.bi || 0) * 0.55, top = Y - r - 2 + (r * 2 + 4) * L; if (L > 0.04 || Math.abs(sl) > 0.4) P.each(x - r - 2, Y - r - 3, x + r + 2, Y + r + 3, (X, y) => { const u = X + 0.5 - x, v = y + 0.5 - Y; if (u * u + v * v <= (r + 2) * (r + 2) && y < top + sl * u * 0.16 + Math.abs(sl) * 0.8) P.px(X, y, y > top + sl * u * 0.16 + Math.abs(sl) * 0.8 - 1.6 ? shade(lid, 0.5) : lid, 1, 0); });
    if (lb > 0.05) { const bot = Y + r + 2 - (r * 2 + 4) * lb * 0.6; P.each(x - r - 2, bot, x + r + 2, Y + r + 3, (X, y) => { const u = X + 0.5 - x, v = y + 0.5 - Y; if (u * u + v * v <= (r + 2) * (r + 2)) P.px(X, y, y < bot + 1.6 ? shade(lid, 0.5) : lid, 1, 0); }); }
    if (e.te > 0.3 && on > 0.1) P.rect(x - 1.5, Y + r + 1 + ((F.t * 9 + i * 5) % 12), 3, 3, [150, 200, 230], 0.9, 0.3);
  }
  const my = n === 1 ? 57 : 52, mw = 7 + (e.mw - 4) * 0.5, op = F.speaking ? 1 + F.talk * 5 : clamp(e.mo * 0.5, 0, 4), cv = e.mc * 3.4; for (let x = -Math.ceil(mw); x <= mw; x++) { const u = x / mw, y = my - cv * u * u + cv * 0.5; P.rect(32 + x, Math.round(y - op * 0.5 * (1 - u * u)), 1, Math.max(1.6, op * (1 - u * u)), mix(dim, g, 0.3 + on * 0.5), 1, on * 0.6); }
}

// a mouth: how wide, how far open, how curved; teeth above, a tongue below; the line of the lip round it
function mouth(P, F, cx, cy, c, e, k, o = {}) {
  let mo = e.mo, mw = e.mw, mc = e.mc; const t = F.talk;
  if (F.speaking) { mo = Math.max(mo * 0.6, 0.4 + t * 4.6); mw = lerp(mw, 3.6 + t * 0.8, 0.5); }
  if (F.off) { mo = 0; mc = 0; mw = 3; }
  mw *= k; mo *= k; const sk = e.sk * 1.6, lip = o.lip || c.lip, wave = e.mc < -0.1 && e.tr > 0.3 ? 1 : 0, j = e.tr > 0.3 ? Math.sin(F.t * 44) * 0.6 : 0;
  const top = (u) => cy - mc * 3.4 * u * u * k + mc * 1.6 * k + sk * u + wave * Math.sin(u * 7 + F.t * 3) * 0.7 + j * 0.4;
  for (let x = Math.floor(cx - mw - 1); x <= Math.ceil(cx + mw + 1); x++) {
    const u = (x + 0.5 - cx) / mw; if (Math.abs(u) > 1.02) continue;
    const y0 = top(u), h = mo * Math.sqrt(Math.max(0, 1 - u * u * 0.96)) * (mc > 0.4 ? 1 : 0.92);
    if (h < 0.8) { P.rect(x, Math.round(y0 - 0.5), 1, o.fat ? 2 : 1, lip, Math.abs(u) > 0.86 ? 0.65 : 1, 0); continue; }
    const a = Math.round(y0 - h * (mc > 0.4 ? 0.12 : 0.42)), b = Math.round(a + h);
    for (let y = a; y <= b; y++) { const v = (y - a) / Math.max(1, b - a); let q = [58, 20, 28]; if (e.th > 0.4 && !F.speaking && (v < 0.36 || (mc < 0 && v > 0.62))) q = x % 3 === 0 && mc < 0 ? [206, 200, 190] : [246, 242, 234]; else if (e.th > 0.4 && F.speaking && v < 0.22) q = [246, 242, 234]; else if ((e.to > 0.4 || F.speaking) && v > 0.62 && Math.abs(u) < 0.66) q = [206, 96, 104]; P.px(x, y, q, 1, 0); }
    P.px(x, a - 1, lip, 1, 0); P.px(x, b + 1, lip, o.fat ? 1 : 0.75, 0); if (o.fat) P.px(x, b + 2, mix(lip, [255, 255, 255], 0.18), 0.7, 0);
  }
  if (mc > 0.5 && mo < 0.8) for (const s of [-1, 1]) P.px(cx + s * mw, top(s) - 0.8, lip, 0.6, 0);
}

// a fembot's face: a person's, in texels - tones laid on in blocks of two, eyes the size eyes are, nothing drawn round
const FX = 13.28, FY = 29.2;
function fem(P, F, c, e, o) {
  const on = F.lampOn(), S = F.S, d = F.d, q = F.q, sh = c.shell, t = F.t, L = c.lip, ink = c.ink, dk = mix(sh, [58, 34, 44], 0.42), hi = mix(sh, [255, 250, 236], 0.4), warm = mix(sh, [226, 110, 96], 0.34), br = c.brow, H = (x, y) => { let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + S.seed) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  P.fill(sh);
  // ---- the skin: light from above on the brow, the nose and the cheekbones; shade at the temples, under the cheekbone, below the lip, along the jaw - in four tones, two texels at a time
  for (let y = 0; y < 64; y += 2) for (let x = 0; x < 64; x += 2) {
    const u = x + 1 - 32, a = Math.abs(u), v = y + 1; let k = 0;
    k += 0.55 * Math.exp(-((a / 13) ** 2) - ((v - 15) / 7) ** 2) + 0.7 * Math.exp(-(((a - 18) / 6) ** 2) - ((v - 39) / 3) ** 2) + 0.35 * Math.exp(-((a / 5) ** 2) - ((v - 59) / 3) ** 2);
    k -= clamp((a - 25) / 7) * 0.8 + 0.7 * Math.exp(-(((a - 19) / 5) ** 2) - ((v - 47) / 4) ** 2) + 0.5 * Math.exp(-((a / 7) ** 2) - ((v - 57) / 1.6) ** 2) + clamp((v - 60) / 4) * 0.5 + clamp((11 - v) / 8) * 0.5 + 0.5 * Math.exp(-(((a - 6) / 2.4) ** 2) - ((v - 34) / 6) ** 2);
    k += (H(x >> 1, y >> 1) - 0.5) * 0.34; const n = Math.round(k * 3) / 3; if (n) P.rect(x, y, 2, 2, n > 0 ? hi : dk, Math.min(0.62, Math.abs(n) * 0.44));
  }
  if (o.opal) P.each(0, 0, 63, 63, (x, y) => P.px(x, y, mix(sh, rgbOf(S.P.g), 0.5), 0.18 + 0.1 * Math.sin(t * 0.7 + y * 0.12), 0.18 * on));
  const bl = 0.26 + e.bl * 0.6; for (const s of [-1, 1]) for (let y = 40; y < 46; y += 2) for (let x = 0; x < 10; x += 2) if ((x > 0 && x < 8) || y === 42) P.rect(32 + s * (15 + x) - (s < 0 ? 2 : 0), y, 2, 2, warm, bl * (0.7 + 0.3 * H(x, y)));
  if (o.seams && q > 0) { const g = mix(sh, [20, 18, 26], 0.62), g2 = mix(sh, [255, 255, 255], 0.35); for (const s of [-1, 1]) { P.rect(32 + s * 27 - 0.5, 14, 1, 20, g, 0.85); P.line(32 + s * 26.5, 34, 32 + s * 21, 52, 1, g, 0.85); P.line(32 + s * 21, 52, 32 + s * 13, 60, 1, g, 0.85); P.rect(32 + s * 27 - 0.5 + s, 14, 1, 20, g2, 0.4); } P.rect(31, 6, 1, 8, g, 0.7); }
  // ---- the nose
  P.rect(29, 41, 1, 3, dk, 0.5); P.rect(34, 41, 1, 3, dk, 0.62); P.rect(30, 44, 1, 1, mix(sh, ink, 0.7), 0.85); P.rect(33, 44, 1, 1, mix(sh, ink, 0.7), 0.85); P.rect(31, 40, 2, 2, hi, 0.7); P.rect(31, 28, 1, 11, hi, 0.4);
  // ---- the eyes
  const wreck = q <= 1 ? (S.seed % 2 ? 1 : -1) : 0, RX = 8.4 * Math.sqrt(e.ew), RY = 5.0 * e.ew;
  if (!o.noeyes) for (const s of [-1, 1]) {
    const cx = 32 + s * FX, cy = FY + 0.3, wink = e.as > 0.5 && s > 0 ? 0.6 : e.as < -0.5 && s < 0 ? 0.8 : 0, droop = q === 2 && s === (S.seed % 2 ? 1 : -1) ? 0.4 : 0, lt = clamp(Math.max(e.lt + wink + droop, F.shut)), lb = clamp(e.lb + wink * 0.3, 0, 0.5);
    // the brow: hairs in a line, thicker toward the nose; up at its inner end for worry, down for temper
    const by = 17.4 - e.by * 1.1, inn = e.bi * 1.1, up = e.as * (s > 0 ? 1.8 : 0); for (let i = 0; i < 16; i++) { const f = i / 15, y = by - inn * (1 - f) - Math.sin(Math.min(1, f * 1.25) * Math.PI * 0.62) * 3 + f * f * 4.4 - up, h = f < 0.7 ? 2 : 1; P.rect(Math.round(cx - s * 8.4 + s * i * 1.16), Math.round(y), 1, h, br, f > 0.9 ? 0.6 : 0.92); if (f < 0.12) P.rect(Math.round(cx - s * 8.4 + s * i * 1.16), Math.round(y) - 1, 1, 1, br, 0.4); }
    if (s === wreck || o.lens) {
      const w = s === wreck, k = w ? on * (0.5 + 0.5 * Math.sin(t * 2.2)) : on * (1 - lt), col = w ? [255, 84, 54] : c.eye, X = Math.round(cx), Y = Math.round(cy); P.rect(X - 8, Y - 7, 16, 14, [15, 15, 20], 1, 0); P.rect(X - 6, Y - 5, 12, 10, w ? [34, 34, 40] : mix([18, 20, 28], c.eye, 0.12 * k), 1, 0.1 * k);
      const gx = Math.round(F.gx * 2.4), gy = Math.round(F.gy * 1.8), r = Math.max(2, Math.round(4 * e.ps)); P.hoop(X + gx, Y + gy, r, r, 1.7, col, k, k); P.hoop(X, Y, 5.6, 5.6, 0.9, col, 0.3 * k, 0.3 * k); P.rect(X + gx - 1, Y + gy - 1, 2, 2, [255, 255, 255], k, k); P.rect(X - 5, Y - 4, 2, 1, [210, 224, 244], 0.7, 0.2); if (!w && lt > 0.1) P.rect(X - 8, Y - 7, 16, Math.round(14 * lt), mix(sh, dk, 0.4), 1, 0); if (w) { P.line(X - 2, Y + 6, X - 4, Y + 14, 1.2, [176, 58, 44]); P.line(X + 2, Y + 6, X + 1, Y + 12, 1.2, [60, 96, 170]); } continue;
    }
    // the shape: fuller toward the outer side, a little lifted there
    const top = (u) => cy - RY * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2.4)), 0.7) - u * s * 0.9 - (e.bi > 1.4 ? -u * s * 1 : 0) + (e.bi < -1 ? -u * s * 1.6 : 0), bot = (u) => cy + RY * 0.8 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2.2)), 0.8) - u * s * 0.9;
    if (o.painted || o.opal) for (let y = Math.round(cy - RY - 5); y < cy; y++) for (let x = Math.round(cx - RX); x < cx + RX + 2 * (s > 0); x++) { const u = (x + 0.5 - cx) / RX, yy = y + 0.5; if (Math.abs(u) < 1.05 && yy < top(clamp(u, -0.99, 0.99)) && yy > top(clamp(u, -0.99, 0.99)) - 3.4 - u * s * 1.2) P.px(x, y, o.opal ? rgbOf(S.P.a) : mix(L, rgbOf(S.P.s2), 0.45), 0.42 * ((x + y) % 2 && yy < top(clamp(u, -0.99, 0.99)) - 2 ? 0.4 : 1)); }
    const ix = cx + F.gx * RX * 0.42, iy = cy + F.gy * 1.6, ir = 4.1 * e.ps, scl = o.painted ? [240, 236, 230] : o.blank ? c.eye : [20, 20, 27], iris = o.painted ? c.eye : mix([34, 32, 42], c.eye, Math.max(0.12, on));
    P.each(cx - RX - 1, cy - RY - 2, cx + RX + 1, cy + RY + 2, (x, y) => {
      const u = (x + 0.5 - cx) / RX, Y = y + 0.5; if (Math.abs(u) >= 1) return; const a = top(u), b = bot(u); if (Y < a || Y > b) return; const lid = lerp(a, b, lt * (lt > 0.9 ? 1 : 0.94)), low = lerp(b, a, lb);
      if (Y < lid) { P.px(x, y, mix(sh, o.painted ? mix(L, rgbOf(S.P.s2), 0.5) : dk, clamp(0.5 - (Y - a) * 0.05)), 1, 0); return; } if (Y > low) { P.px(x, y, mix(sh, dk, 0.2), 1, 0); return; }
      if (o.blank) { P.px(x, y, c.eye, 1, 0.9 * on); return; }
      const r = Math.max(Math.abs(x + 0.5 - ix), Math.abs(Y - iy) * 0.86) * 0.55 + Math.hypot(x + 0.5 - ix, Y - iy) * 0.45, sd = Y - lid < 1.6 ? 0.34 : 0;
      if (o.painted) P.px(x, y, r < 1.5 ? [14, 13, 18] : r < ir - 1 ? mix(iris, [255, 255, 255], clamp((Y - iy) * 0.12)) : r < ir ? mix(iris, [10, 10, 20], 0.55) : mix(scl, [96, 80, 96], sd + Math.abs(u) * 0.14), 1, r < ir ? 0.16 * on : 0);
      else { const k = r < 1.4 ? 1 : r < ir ? (r > ir - 1.4 ? 0.95 : 0.36) : 0.05; P.px(x, y, r < 1.4 ? mix(c.eye, [255, 255, 255], 0.66 * on) : mix(scl, iris, k), 1, k * on); }
    });
    if (lt < 0.6 && !o.blank) { P.rect(Math.round(ix) - 3, Math.round(iy) - 3, 2, 2, [255, 255, 255], o.painted ? 0.95 : 0.6 * on, o.painted ? 0.25 : 0.7 * on); P.px(Math.round(ix) + 1, Math.round(iy) + 1, [255, 255, 255], 0.5, 0.2); F.hl.push([Math.round(cx / 4), Math.round(cy / 4)]); }
    // the lash line, heavier outward, its flick; the lower rim, and the wet corner by the nose
    for (let x = Math.round(cx - RX); x < Math.round(cx + RX); x++) { const u = clamp((x + 0.5 - cx) / RX, -0.98, 0.98), y = lerp(top(u), bot(u), lt * (lt > 0.9 ? 1 : 0.94)), out = u * s; P.rect(x, Math.round(y - 1.2), 1, o.blank ? 1 : out > 0.1 ? 2 : 1, o.blank ? dk : ink, 1, 0); if (lt < 0.9 && Math.abs(u) < 0.92) P.px(x, Math.round(bot(u) - 0.3), mix(sh, ink, 0.6), 0.55 + 0.3 * clamp(out), 0); }
    if (!o.blank) { const X = Math.round(cx + s * RX), Y = Math.round(lerp(top(0.98 * s), bot(0.98 * s), lt)); P.px(X - (s < 0 ? 1 : 0), Y - 1, ink, 1, 0); P.px(X + s - (s < 0 ? 1 : 0), Y - 2, ink, o.painted ? 1 : 0.7, 0); if (o.painted) P.px(X + s * 2 - (s < 0 ? 1 : 0), Y - 3, ink, 0.8, 0); P.px(Math.round(cx - s * RX) - (s > 0 ? 0 : 1), Math.round(cy + 0.6), mix(warm, [150, 60, 60], 0.3), 0.8, 0); }
    if (e.te > 0.4) { const y = cy + RY + ((t * 9 + s * 3) % 9); P.rect(Math.round(cx + s), Math.round(cy + RY - 1), 1, Math.max(1, Math.round(y - cy - RY)), [186, 214, 250], 0.6, 0.12); P.rect(Math.round(cx + s) - 1, Math.round(y), 2, 3, [190, 220, 252], 0.9, 0.25); }
  }
  // ---- the mouth: two lips and the line between; open, teeth and the dark
  const talk = F.speaking ? F.talk : 0, mo = F.off ? 0 : Math.max(e.mo * (F.speaking ? 0.45 : 0.8), talk * 4), mc = F.off ? 0 : e.mc, w = Math.round(clamp(5.4 + e.mw * 0.12 + mc * 1.1 - (mo > 2 && mc < 0.3 ? 1.6 : 0), 3.6, 8)), my = 51.6, lip = o.blank ? mix(sh, dk, 0.8) : L, up = mix(lip, [40, 14, 24], 0.24), lo = mix(lip, [255, 214, 206], 0.12), yl = (u) => my - mc * 1.9 * (u * u - 0.3) + e.sk * u, open = Math.round(mo);
  for (let x = -w; x < w; x++) {
    const u = (x + 0.5) / w, a = Math.abs(u), y = Math.round(yl(u)), g = open ? Math.round(open * Math.sqrt(Math.max(0, 1 - a * a))) : 0; const bowed = a < 0.16 ? 0 : a < 0.62 ? 1 : 0;
    P.px(32 + x, y - 1, up, a > 0.86 ? 0.5 : 1, 0); if (bowed) P.px(32 + x, y - 2, up, 0.92, 0);
    if (g > 0) for (let i = 0; i < g; i++) P.px(32 + x, y + i, i === 0 && e.th < 2 && a < 0.8 && g > 1 ? [240, 236, 228] : i > g * 0.6 && g > 3 ? [176, 74, 84] : [44, 16, 24], 1, 0); else P.px(32 + x, y, mix(lip, [24, 8, 16], 0.72), 1, 0);
    const b = y + Math.max(1, g); P.px(32 + x, b, lo, a > 0.8 ? 0.55 : 1, 0); if (a < 0.7) P.px(32 + x, b + 1, lo, 1, 0); if (a < 0.4) P.px(32 + x, b + 2, mix(lo, dk, 0.3), 0.8, 0); if (x === 1 || x === 2) P.px(32 + x, b, [255, 240, 234], o.painted ? 0.6 : 0.3, 0);
  }
  if (d.spot) P.rect(32 + 11, 49, 1, 1, [44, 26, 26], 1); if (d.leather) for (let i = 0; i < 5; i++) { P.rect(32 - 20 + i * 2, 47 + i, 1, 2, mix(sh, [240, 214, 170], 0.5), 0.8); }
  if (o.opal) for (let i = 0; i < 4; i++) P.rect(8 + i * 14, 8 + (i % 2) * 40, 4, 2, rgbOf(S.P.a), 0.25, 0.2 * on);
}

// a tube with a face in it, as far as the tube goes
function screen(P, F, c, kind) {
  const on = F.lampOn(), g = c.g, bg = kind === 'app' ? mix([14, 20, 34], rgbOf(F.S.P.s2), 0.9 * on) : [7, 10, 9], dim = on * (F.shut > 0.5 && !F.off ? 0.35 : 1), glow = (k) => k * dim, t = F.t, fault = F.glitch > 0.4;
  P.fill(bg, kind === 'app' ? 110 * on : 12 * on);
  F.live = kind === 'term' ? 3 : kind === 'tv' ? 8 : F.speaking ? 12 : 2;
  if (on < 0.03) { P.each(8, 6, 30, 12, (x, y) => { if (x + y < 34) P.px(x, y, [70, 80, 84], 0.3); }); return; }
  const gx = Math.round(F.gx * 5), gy = Math.round(F.gy * 4), col = mix(bg, g, dim), blink = F.shut > 0.5;
  if (kind === 'vector') {
    // drawn in single bright lines, a little out of true each time round
    const j = () => (F.r() - 0.5) * (0.4 + F.glitch * 5), ln = (a, b, d, e) => P.line(a + j(), b + j(), d + j(), e + j(), 1.2, col, 1, glow(1));
    for (const s of [-1, 1]) { const x = 32 + s * 13 + gx, y = 24 + gy; if (blink) ln(x - 6, y, x + 6, y); else { ln(x, y - 7, x + 6, y); ln(x + 6, y, x, y + 7); ln(x, y + 7, x - 6, y); ln(x - 6, y, x, y - 7); } }
    if (F.speaking) { let px = 16, py = 46; for (let i = 1; i <= 8; i++) { const x = 16 + i * 4, y = 46 + Math.sin(i * 2.3 + t * 20) * 6 * F.talk; ln(px, py, x, y); px = x; py = y; } } else ln(18, 46, 46, 46); F.live = 8;
  } else if (kind === 'term') {
    const rows = fault ? ['ERR', 'E' + (10 + (t * 7 | 0) % 89), '?'] : [F.say(), '', '']; type(P, '>' + rows[0].slice(0, 6), 3 + gx, 12 + gy, 2, col, glow(1)); if ((t * 2 | 0) % 2 || F.speaking) P.rect(4 + gx, 27 + gy, 6, 9, col, 1, glow(1));
    if (F.speaking) for (let i = 0; i < 12; i++) P.rect(5 + i * 4.6, 46 - 8 * F.talk * Math.abs(Math.sin(i * 1.9 + t * 13)), 3, 1 + 14 * F.talk * Math.abs(Math.sin(i * 1.9 + t * 13)), col, 1, glow(1)); else type(P, F.S.d.text || '', 4, 48, 2, mix(bg, g, dim * 0.4), glow(0.4));
  } else if (kind === 'app') {
    for (const s of [-1, 1]) { const x = 32 + s * 12 + gx, y = 26 + gy; if (blink) P.rect(x - 5, y, 10, 2, [255, 255, 255], dim, glow(1)); else P.oval(x, y, 4.4, 6.4, [255, 255, 255], dim, glow(1)); }
    if (F.speaking) P.oval(32 + gx * 0.5, 45, 7, 1.5 + 5 * F.talk, [255, 255, 255], dim, glow(1)); else P.arc([22 + gx * 0.5, 42], [32 + gx * 0.5, 50], [42 + gx * 0.5, 42], 2.6, [255, 255, 255], dim, glow(1), 0);
  } else {
    // two blocks and a line, or a test card's idea of somebody
    const h = blink ? 2 : kind === 'tv' ? 13 : 12;
    for (const s of [-1, 1]) { const x = 32 + s * 14 + gx, y = 24 + gy; if (fault) { P.line(x - 5, y - 5, x + 5, y + 5, 2, col, 1, glow(1)); P.line(x + 5, y - 5, x - 5, y + 5, 2, col, 1, glow(1)); } else if (kind === 'tv') { P.oval(x, y, 6.4, Math.max(1.2, h / 2), col, 1, glow(1)); if (!blink) P.oval(x + gx * 0.4, y, 2.4, 3, bg, 1, 0.1); } else P.rect(x - 5, y - h / 2, 10, h, col, 1, glow(1)); }
    const m = F.speaking ? 1 + Math.round(F.talk * 4) : 0; if (kind === 'tv') { P.rect(20, 46 - m, 24, 2 + m * 2, col, 1, glow(1)); } else { for (let i = 0; i < 6; i++) P.rect(17 + i * 5, 46 - (F.speaking ? m * Math.abs(Math.sin(i * 1.7 + t * 11)) * 1.6 : 0), 4, 3 + (F.speaking ? m * Math.abs(Math.sin(i * 1.7 + t * 11)) * 3 : 0), col, 1, glow(1)); }
    if (kind === 'crt') type(P, F.say().slice(0, 7), 4, 57, 1, mix(bg, g, dim * 0.6), glow(0.5));
  }
  // the raster, the roll, the snow
  const roll = (t * 14) % 90; P.each(0, 0, 63, 63, (x, y) => { const i = (y * N + x) * 4, d = P.d; let k = kind === 'app' || kind === 'vector' ? 1 : y % 2 ? 0.74 : 1; if (kind === 'tv' && Math.abs(y - roll) < 3) k *= 1.25; if (kind === 'tv' && F.r() < 0.02 + F.glitch * 0.3) { const n = 60 + F.r() * 160; d[i] = d[i + 1] = d[i + 2] = n; d[i + 3] = 160 * on; return; } d[i] = Math.min(255, d[i] * k); d[i + 1] = Math.min(255, d[i + 1] * k); d[i + 2] = Math.min(255, d[i + 2] * k); });
  if (F.q <= 2) { const r = seeded(F.S.seed + 9); for (let n = 0; n < 4 - F.q; n++) { let x = r() * 64, y = r() * 64; for (let s = 0; s < 5; s++) { const X2 = x + (r() - 0.5) * 24, Y2 = y + (r() - 0.5) * 24; P.line(x, y, X2, Y2, 1, [150, 160, 160], 0.6, 0.1); x = X2; y = Y2; } } }
}
