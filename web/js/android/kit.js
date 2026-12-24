// The android workshop's modelling kit: turned shells, bevelled plates, balls, locks of hair, hoses and stamped lettering, put
// together as vertices with their finish on them (colour, gloss, what it is made of, which pattern is on it, how worn it is).
//
// It is a block world's modelling: nothing is smooth.  A "lathe" turns a square with its corners cut (flats to the front, the
// sides and the back, a bevel between: block()), and the curve of a hip, a calf, a cheek is made of planes that each take the
// light whole, as the best block models do it - so an android is as shapely as it was drawn and still stands in the same
// world as people made of boxes.  (o.smooth: the few things that really are round and small.)
//
// And it is painted as a block model is painted: every plane carries its own size and which texel of it is where, so mat.js can
// lay a few tones on it, texel by texel - light down the middle, shade at its edges, whatever shade() says is under something
// (K.shade = (x, y, z, nx, ny, nz) -> -1 .. 1, in the joint's frame).
//
// Everything is in skin pixels (0.0531 m: LOOK_PX) in the frame of the joint it hangs on: +x the unit's right, +y up, -z the
// way it faces.  A lathe's angle 0 is its front, growing toward its right.  Nothing here reads the world or makes a scene
// object: a Kit is filled, then build() gives one geometry for mat.js's one material.
//
//   fin(hex, {k, gloss, glow, pat})   a finish: k one of KIND; pat [PAT.x, a, b, c]
//   K.lathe(rings, f, o)   rings [y, rx, rz, offset x, offset z, squareness]: limbs, eggs, bells, barrels
//   K.box / K.hexa         a plate with its edges broken (a chamfer catches the light)
//   K.chain   a row of boxes along a path: a lock of hair, a ponytail, a finger;  K.ball / K.tube / K.ring / K.disc / K.text / K.bits
//   K.push(x, y, z, rx, ry, rz, sx, sy, sz) ... K.pop()
import * as THREE from 'three';

export const LOOK_PX = 0.0531;          // metres to a pixel of an android: every part is its own true size, whoever wears it
export const TAU = Math.PI * 2;
export const TX = 0.5;                   // a texel, in pixels: the size of the texels on people's skins
let grain = TX;                          // (the kit's that is being filled: a head is painted twice as fine)
const whole = (w) => Math.max(grain, Math.round(w / grain) * grain);
// what a surface is made of: how it wears and how it takes the light (mat.js)
export const KIND = { poly: 0, paint: 1, porc: 2, chrome: 3, rubber: 4, cloth: 5, hair: 6, glass: 7, wood: 8 };
export const PAT = { none: 0, seam: 1, rib: 2, vent: 3, perf: 4, hazard: 5, brush: 6, strand: 7, plate: 8, belt: 9, rivet: 10, weave: 11, stripe: 12,
  dots: 13, plaid: 14, floral: 15, knit: 16, denim: 17, leather: 18, grain: 19, face: 20, quilt: 21, fur: 22, scales: 23, bands: 24, mesh: 25, lace: 26, round: 27, camo: 28, checker: 29, chevron: 30, tartan: 31 };
// how much brushwork each of them takes (mat.js): cloth and hair are all paint, glass is none
const PAINT = [0.72, 0.7, 0.62, 0.3, 0.6, 1, 1, 0, 0.6];

const LIN = new Float32Array(256);
for (let i = 0; i < 256; i++) { const c = i / 255; LIN[i] = c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
export const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };

export function rgbOf(hex) {
  if (Array.isArray(hex)) return hex;
  const s = String(hex || '#808080'), v = parseInt(s[0] === '#' ? s.slice(1, 7) : s.slice(0, 6), 16);
  return Number.isFinite(v) ? [(v >> 16) & 255, (v >> 8) & 255, v & 255] : [128, 128, 128];
}
export const hexOf = (c) => '#' + c.map((v) => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, '0')).join('');
export const linear = (hex) => { const c = rgbOf(hex); return [LIN[Math.round(clamp(c[0], 0, 255))], LIN[Math.round(clamp(c[1], 0, 255))], LIN[Math.round(clamp(c[2], 0, 255))]]; };
export const packed = (hex) => { const c = rgbOf(hex).map((v) => Math.round(clamp(v, 0, 255))); return c[0] * 65536 + c[1] * 256 + c[2]; };
export const mixHex = (a, b, t) => { const p = rgbOf(a), q = rgbOf(b); return hexOf([lerp(p[0], q[0], t), lerp(p[1], q[1], t), lerp(p[2], q[2], t)]); };
export const shadeHex = (a, k) => (k <= 1 ? hexOf(rgbOf(a).map((v) => v * k)) : mixHex(a, '#ffffff', k - 1));

// hue, saturation and lightness moved a little (the paint genes)
export function tintHex(hex, dh = 0, ds = 0, dl = 0) {
  const [r, g, b] = rgbOf(hex).map((v) => v / 255), mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0, l = (mx + mn) / 2, s = d === 0 ? 0 : d / (1 - Math.abs(2 * l - 1));
  if (d > 0) h = mx === r ? ((g - b) / d + 6) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  h = (h / 6 + dh + 10) % 1; s = clamp(s + ds * s); l = clamp(l + dl);
  const c = (1 - Math.abs(2 * l - 1)) * s, x = c * (1 - Math.abs(((h * 6) % 2) - 1)), m = l - c / 2, i = Math.floor(h * 6) % 6;
  const q = [[c, x, 0], [x, c, 0], [0, c, x], [0, x, c], [x, 0, c], [c, 0, x]][i];
  return hexOf([(q[0] + m) * 255, (q[1] + m) * 255, (q[2] + m) * 255]);
}

export function seeded(seed) {
  let a = (seed | 0) ^ 0x9e3779b9;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export function strSeed(s) { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return h >>> 0; }

// paint: 0..1 how much brushwork (by what it is, unless told); sh: a tone lighter (+) or darker (-) all over
export function fin(hex, o = {}) {
  return { c: linear(hex), hex, k: o.k ?? KIND.poly, gloss: o.gloss ?? 0.35, glow: o.glow ?? 0, pat: o.pat || null, paint: o.paint, sh: o.sh || 0 };
}
export const toned = (f, d) => ({ ...f, sh: (f.sh || 0) + d });
export const withPat = (f, pat) => ({ ...f, pat });
export const recol = (f, hex) => ({ ...f, c: linear(hex), hex });

// ------------------------------------------------------------------------------------------------- the stamp set
// 3 x 5 capitals and figures, a row to a string of bits
const GLYPHS = {
  A: '757755', B: '', C: '74447', D: '65556', E: '74647', F: '74644', G: '74557', H: '55755', I: '72227', J: '11157', K: '55655', L: '44447', M: '57755', N: '65555',
  O: '75557', P: '75744', Q: '75573', R: '75655', S: '74717', T: '72222', U: '55557', V: '55552', W: '55775', X: '55255', Y: '55722', Z: '71247',
  0: '75557', 1: '26227', 2: '71747', 3: '71717', 4: '55711', 5: '74717', 6: '74757', 7: '71122', 8: '75757', 9: '75717', '-': '00700', '.': '00002', '/': '11244',
  '#': '57575', '&': '25253', '!': '22202', ':': '02020', '+': '02720', '=': '07070', '*': '52725', '?': '71302', ' ': '00000', "'": '22000',
};
GLYPHS.A = '25755'; GLYPHS.B = '65656';
const FONT = {};
for (const k in GLYPHS) FONT[k] = [...GLYPHS[k]].map((d) => { const v = parseInt(d, 16); return [(v >> 2) & 1, (v >> 1) & 1, v & 1]; });

// ------------------------------------------------------------------------------------------------- the kit
const IDENT = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
const F6 = [                              // the faces of a hexahedron: corners (bit 0 +x, bit 1 +y, bit 2 +z), as seen from outside, from the top left round
  ['front', [3, 2, 0, 1]], ['back', [6, 7, 5, 4]], ['right', [7, 3, 1, 5]], ['left', [2, 6, 4, 0]], ['top', [7, 6, 2, 3]], ['bottom', [1, 0, 4, 5]]];
const E12 = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];

export class Kit {
  constructor(o = {}) {
    this.P = []; this.N = []; this.C = []; this.U = []; this.F = []; this.T = []; this.B = []; this.I = [];
    this.fine = o.fine ? 64 : 0;
    this.shade = null; this.qid = null; this.qn = 0;                       // (qid: the same brushwork on what is put in from here on)
    this.wear = o.wear || 0;               // 0 spotless .. 1 a wreck: written on everything put in from here on
    this.seed = Math.floor(o.seed || 0) % 97;
    this.rnd = seeded(o.seed || 1);
    this.M = IDENT; this.stack = [];
  }
  get n() { return this.P.length / 3; }

  // ---- where things go
  push(x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) {
    const e = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz)).elements;
    const a = this.M, b = [e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14]], m = new Array(12);
    for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) m[r * 4 + c] = a[r * 4] * b[c] + a[r * 4 + 1] * b[4 + c] + a[r * 4 + 2] * b[8 + c] + (c === 3 ? a[r * 4 + 3] : 0);
    this.stack.push(this.M); this.M = m;
    return this;
  }
  pop() { this.M = this.stack.pop() || IDENT; return this; }
  in(t, fn) { this.push(...t); fn(this); return this.pop(); }

  vert(x, y, z, nx, ny, nz, f, u = 0, v = 0, W = 0, H = 0) {
    const m = this.M;
    if (m !== IDENT) {
      const X = m[0] * x + m[1] * y + m[2] * z + m[3], Y = m[4] * x + m[5] * y + m[6] * z + m[7], Z = m[8] * x + m[9] * y + m[10] * z + m[11];
      // (the normal: by the matrix itself, right for turns and even scales, near enough for the mild stretches used here)
      const A = m[0] * nx + m[1] * ny + m[2] * nz, B = m[4] * nx + m[5] * ny + m[6] * nz, C = m[8] * nx + m[9] * ny + m[10] * nz, l = Math.hypot(A, B, C) || 1;
      x = X; y = Y; z = Z; nx = A / l; ny = B / l; nz = C / l;
    }
    this.P.push(x, y, z); this.N.push(nx, ny, nz); this.C.push(f.c[0], f.c[1], f.c[2]); this.U.push(u, v);
    this.F.push(f.glow, f.gloss, f.k, this.seed * 2 + clamp(f.wear ?? this.wear, 0, 0.999));
    const p = f.pat; if (p) this.T.push(p[0], p[1] || 0, p[2] || 0, p[3] || 0); else this.T.push(0, 0, 0, 0);
    this.B.push((f.sh || 0) + (this.shade ? this.shade(x, y, z, nx, ny, nz) : 0), W, H, ((this.qid ?? this.qn % 61) + this.fine) * 2 + clamp(f.paint ?? (f.glow > 0.4 ? 0 : PAINT[f.k]), 0, 0.999));
    return this.P.length / 3 - 1;
  }
  tri(a, b, c) { this.I.push(a, b, c); }

  // four corners as seen from outside, from the top left round (clockwise): flat.  sz: [width, height] of the plane it is (part of), uv
  // counted from the plane's middle
  quad(a, b, c, d, f, uv, sz) {
    let nx = (d[1] - a[1]) * (b[2] - a[2]) - (d[2] - a[2]) * (b[1] - a[1]), ny = (d[2] - a[2]) * (b[0] - a[0]) - (d[0] - a[0]) * (b[2] - a[2]), nz = (d[0] - a[0]) * (b[1] - a[1]) - (d[1] - a[1]) * (b[0] - a[0]);
    let l = Math.hypot(nx, ny, nz);
    if (l < 1e-9) { nx = (c[1] - a[1]) * (b[2] - a[2]) - (c[2] - a[2]) * (b[1] - a[1]); ny = (c[2] - a[2]) * (b[0] - a[0]) - (c[0] - a[0]) * (b[2] - a[2]); nz = (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0]); l = Math.hypot(nx, ny, nz) || 1; }
    nx /= l; ny /= l; nz /= l;
    const q = uv || [0, 0, 1, 0, 1, 1, 0, 1], W = sz ? sz[0] : 0, H = sz ? sz[1] : 0; this.qn++;
    const i = this.vert(a[0], a[1], a[2], nx, ny, nz, f, q[0], q[1], W, H); this.vert(b[0], b[1], b[2], nx, ny, nz, f, q[2], q[3], W, H);
    this.vert(c[0], c[1], c[2], nx, ny, nz, f, q[4], q[5], W, H); this.vert(d[0], d[1], d[2], nx, ny, nz, f, q[6], q[7], W, H);
    this.I.push(i + 3, i + 2, i + 1, i + 3, i + 1, i);
    return this;
  }
  tri3(a, b, c, f) { return this.quad(a, b, c, c, f); }

  // ---- a hexahedron from its eight corners, its edges broken by ch.  o: {ch, f: {front: finish, ...}, skip: [names]}
  hexa(Q, f, o = {}) {
    grain = this.fine ? TX / 2 : TX;
    const ch = o.ch || 0, at = {}, fs = o.f || {}, skip = o.skip || [], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], len = (a) => Math.hypot(a[0], a[1], a[2]) || 1;
    for (const [name, c] of F6) {
      const p = c.map((k, i) => {
        if (!ch) return Q[k];
        const A = sub(Q[c[(i + 1) % 4]], Q[k]), B = sub(Q[c[(i + 3) % 4]], Q[k]), la = len(A), lb = len(B), ka = Math.min(ch, la * 0.45) / la, kb = Math.min(ch, lb * 0.45) / lb;
        return [Q[k][0] + A[0] * ka + B[0] * kb, Q[k][1] + A[1] * ka + B[1] * kb, Q[k][2] + A[2] * ka + B[2] * kb];
      });
      at[name] = {}; c.forEach((k, i) => { at[name][k] = p[i]; });
      if (skip.includes(name)) continue;
      const w = whole((len(sub(p[1], p[0])) + len(sub(p[2], p[3]))) / 2), h = whole((len(sub(p[3], p[0])) + len(sub(p[2], p[1]))) / 2), fc = fs[name] || f;
      // (each face's own coordinates: pixels from its middle, down positive; patterns that sit on a border take its size)
      const g = fc.pat && (fc.pat[0] === PAT.rivet || fc.pat[0] === PAT.vent || fc.pat[0] === PAT.perf) && !fc.pat[3] ? { ...fc, pat: [fc.pat[0], fc.pat[1] || w, fc.pat[2] || h, Math.round(w * 16) * 4096 + Math.round(h * 16)] } : fc;
      this.quad(p[0], p[1], p[2], p[3], g, fc.pat && fc.pat[0] === PAT.face ? null : [-w / 2, -h / 2, w / 2, -h / 2, w / 2, h / 2, -w / 2, h / 2], fc.pat && fc.pat[0] === PAT.face ? null : [w, h]);
    }
    if (!ch) return this;
    const plain = f.pat ? { ...f, pat: null } : f;
    const faceOf = (k) => F6.filter(([, c]) => c.includes(k)).map(([n]) => n);
    for (const [a, b] of E12) {
      const [u, v] = faceOf(a).filter((n) => faceOf(b).includes(n));
      if (skip.includes(u) && skip.includes(v)) continue;
      const q = [at[u][a], at[u][b], at[v][b], at[v][a]];
      this._out(q, Q, plain);
    }
    for (let k = 0; k < 8; k++) { const n = faceOf(k); if (n.every((x) => skip.includes(x))) continue; this._out([at[n[0]][k], at[n[1]][k], at[n[2]][k], at[n[2]][k]], Q, plain); }
    return this;
  }
  // (a sliver between faces, turned to look away from the middle)
  _out(q, Q, f) {
    const m = [0, 0, 0]; for (const p of Q) for (let i = 0; i < 3; i++) m[i] += p[i] / 8;
    const [a, b, c, d] = q, ux = d[0] - a[0] || c[0] - a[0], uy = d[1] - a[1] || c[1] - a[1], uz = d[2] - a[2] || c[2] - a[2], vx = b[0] - a[0], vy = b[1] - a[1], vz = b[2] - a[2];
    const X = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const nx = X[1] * vz - X[2] * vy, ny = X[2] * vx - X[0] * vz, nz = X[0] * vy - X[1] * vx;
    const out = nx * (a[0] - m[0]) + ny * (a[1] - m[1]) + nz * (a[2] - m[2]);
    void ux; void uy; void uz;
    if (out >= 0) this.quad(a, b, c, d, f); else if (c === d) this.quad(b, a, c, c, f); else this.quad(b, a, d, c, f);
  }

  // a plate or a block: its middle, its size; o: {ch, r: [rx, ry, rz], t: [x, z] how wide its top is against its bottom, tz: its top moved
  // in z (tx: in x), f, skip}
  box(x, y, z, w, h, d, f, o = {}) {
    const t = o.t || [1, 1], b = o.b || [1, 1], Q = [];
    for (let k = 0; k < 8; k++) {
      const up = k & 2, s = up ? t : b;
      Q.push([(k & 1 ? w : -w) / 2 * s[0] + (up ? o.tx || 0 : 0), (up ? h : -h) / 2, (k & 4 ? d : -d) / 2 * s[1] + (up ? o.tz || 0 : 0)]);
    }
    const r = o.r;
    this.push(x, y, z, r ? r[0] : 0, r ? r[1] : 0, r ? r[2] : 0);
    this.hexa(Q, f, { ch: o.ch ?? 0.22, f: o.f, skip: o.skip });
    return this.pop();
  }

  // ---- turned on a lathe.  rings: [y, rx, rz = rx, x0 = 0, z0 = 0, squareness]; o: {seg, sq, a0, a1, disp(angle, t, y) -> times the radius
  // (or [times, dy]), cap: finish or true (both ends), top, bot, hole(u, v) -> true: nothing there, inv: seen from inside too,
  // flat: faceted}
  lathe(rings, f, o = {}) {
    if (!o.smooth) return this.block(rings, f, o);
    const n = rings.length, seg = o.seg || 14, a0 = o.a0 ?? -Math.PI, a1 = o.a1 ?? Math.PI, full = a1 - a0 > TAU - 1e-4;
    const pts = new Float32Array((seg + 1) * n * 3), at = (i, j) => (j * (seg + 1) + i) * 3;
    let circ = 0; for (const r of rings) circ = Math.max(circ, r[1]); circ *= TAU;
    let vl = [0];
    for (let j = 0; j < n; j++) {
      const [y, rx, rz = rx, ox = 0, oz = 0, sq = o.sq || 0] = rings[j], t = n > 1 ? j / (n - 1) : 0;
      if (j) vl.push(vl[j - 1] + Math.hypot(y - rings[j - 1][0], rx - rings[j - 1][1]));
      for (let i = 0; i <= seg; i++) {
        const a = lerp(a0, a1, i / seg);
        let s = Math.sin(a), c = Math.cos(a);
        if (sq > 0) { const e = 1 - sq * 0.8; s = Math.sign(s) * Math.pow(Math.abs(s), e); c = Math.sign(c) * Math.pow(Math.abs(c), e); }
        let k = 1, dy = 0;
        if (o.disp) { const d = o.disp(a, t, y); if (Array.isArray(d)) { k = d[0]; dy = d[1]; } else k = d; }
        const q = at(i, j); pts[q] = s * rx * k + ox; pts[q + 1] = y + dy; pts[q + 2] = -c * rz * k + oz;
      }
    }
    const down = rings[n - 1][0] < rings[0][0] ? 1 : -1, base = this.n;
    const get = (i, j, out) => { if (full) i = (i + seg) % seg; else i = clamp(i, 0, seg); j = clamp(j, 0, n - 1); const q = at(i, j); out[0] = pts[q]; out[1] = pts[q + 1]; out[2] = pts[q + 2]; return out; };
    const A = [0, 0, 0], B = [0, 0, 0], C = [0, 0, 0], D = [0, 0, 0], fn = typeof f === 'function' ? f : null;
    if (o.flat) return this._facets(pts, at, seg, n, f, o, down);
    for (let j = 0; j < n; j++) for (let i = 0; i <= seg; i++) {
      get(i - 1, j, A); get(i + 1, j, B); get(i, j - 1, C); get(i, j + 1, D);
      const ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = D[0] - C[0], vy = D[1] - C[1], vz = D[2] - C[2];
      let nx = (vy * uz - vz * uy) * -down, ny = (vz * ux - vx * uz) * -down, nz = (vx * uy - vy * ux) * -down, l = Math.hypot(nx, ny, nz);
      if (l < 1e-6) { const up = (j === 0) === (down > 0); nx = 0; ny = up ? 1 : -1; nz = 0; l = 1; }
      const q = at(i, j), sg = o.inside ? -1 : 1;
      this.vert(pts[q], pts[q + 1], pts[q + 2], nx / l * sg, ny / l * sg, nz / l * sg, fn ? fn(i / seg, j / (n - 1), lerp(a0, a1, i / seg)) : f, (i / seg) * circ * (a1 - a0) / TAU, vl[j]);
    }
    const hole = o.hole;
    for (let j = 0; j < n - 1; j++) for (let i = 0; i < seg; i++) {
      const a = base + j * (seg + 1) + i, b = a + 1, c = a + seg + 1, d = c + 1;
      const u = (i + 0.5) / seg, v = (j + 0.5) / (n - 1);
      if (hole) {
        // (a broken shell: the edge of what is left goes across the cells, so it is ragged as a break is)
        if (!hole(u - 0.17 / seg, v + 0.17 / (n - 1), i, j)) { if (down > 0) this.I.push(a, b, c); else this.I.push(a, c, b); }
        if (!hole(u + 0.17 / seg, v - 0.17 / (n - 1), i, j)) { if (down > 0) this.I.push(b, d, c); else this.I.push(b, c, d); }
        continue;
      }
      if (down > 0) this.I.push(a, b, c, b, d, c); else this.I.push(a, c, b, b, c, d);
    }
    const capAt = (j, up) => {
      const g = o.cap === true || (up ? o.top : o.bot) === true ? (fn ? fn(0, up ? 0 : 1, 0) : f) : (up ? o.top : o.bot) || o.cap;
      if (!g) return;
      const fl = g.pat ? { ...g, pat: null } : g;
      let cx = 0, cy = 0, cz = 0; for (let i = 0; i < seg; i++) { const q = at(i, j); cx += pts[q] / seg; cy += pts[q + 1] / seg; cz += pts[q + 2] / seg; }
      const m = this.vert(cx, cy, cz, 0, up ? 1 : -1, 0, fl), s0 = this.n;
      for (let i = 0; i <= seg; i++) { const q = at(i, j); this.vert(pts[q], pts[q + 1], pts[q + 2], 0, up ? 1 : -1, 0, fl); }
      for (let i = 0; i < seg; i++) if (up) this.I.push(m, s0 + i + 1, s0 + i); else this.I.push(m, s0 + i, s0 + i + 1);
    };
    if (o.cap || o.top || o.bot) { const topJ = down > 0 ? 0 : n - 1; capAt(topJ, true); capAt(n - 1 - topJ, false); }
    return this;
  }
  _facets(pts, at, seg, n, f, o, down) {
    const g = (i, j) => { const q = at(i, j); return [pts[q], pts[q + 1], pts[q + 2]]; };
    for (let j = 0; j < n - 1; j++) for (let i = 0; i < seg; i++) {
      if (o.hole && o.hole((i + 0.5) / seg, (j + 0.5) / (n - 1), i, j)) continue;
      // (from outside, angles growing to the unit's right run right to left)
      const a = g(i + 1, j), b = g(i, j), c = g(i, j + 1), d = g(i + 1, j + 1);
      const w = Math.hypot(a[0] - b[0], a[2] - b[2]), h = Math.hypot(a[1] - d[1], a[0] - d[0], a[2] - d[2]), uv = [-w / 2, -h / 2, w / 2, -h / 2, w / 2, h / 2, -w / 2, h / 2];
      if (down > 0) this.quad(a, b, c, d, f, uv); else this.quad(d, c, b, a, f, uv);
    }
    for (const [k, up] of [[0, down > 0], [n - 1, down < 0]]) {
      const cf = (up ? o.top : o.bot) || o.cap; if (!cf) continue;
      const fl = cf === true ? f : cf, m = [0, 0, 0]; for (let i = 0; i < seg; i++) { const p = g(i, k); m[0] += p[0] / seg; m[1] += p[1] / seg; m[2] += p[2] / seg; }
      for (let i = 0; i < seg; i++) { const p = g(i, k), q = g(i + 1, k); if (up) this.tri3(m, p, q, fl); else this.tri3(m, q, p, fl); }
    }
    return this;
  }

  // the same, in planes.  o.c: how much of the corner is cut (0 a square .. 0.586 a regular octagon; o.rc: a ring's sixth number is its
  // own); o.sides: more than eight for something wide; between a0 and a1 the planes are those of the whole, so a bib lies flat on
  // the bodice it is over
  block(rings, f, o = {}) {
    grain = this.fine ? TX / 2 : TX;
    const a0 = o.a0 ?? -Math.PI, a1 = o.a1 ?? Math.PI, full = a1 - a0 > TAU - 1e-4, n = rings.length, down = rings[n - 1][0] < rings[0][0], sq = o.sq || 0;
    const c = o.c ?? lerp(0.55, 0.22, clamp(sq * 1.3)), sides = o.sides || (o.seg && o.seg <= 6 ? o.seg : 8), eight = sides === 8;
    const corner = (x) => { const p = Math.atan2(1 - x, 1), q = Math.atan2(1, 1 - x); return [-(Math.PI - p), -(Math.PI - q), -q, -p, p, q, Math.PI - q, Math.PI - p]; };
    // the angles its corners are at
    let A = [];
    if (eight) A = corner(c); else for (let i = 0; i < sides; i++) A.push(-Math.PI + (i + 0.5) * TAU / sides);
    if (full) A.push(A[0] + TAU);
    else { const B = []; for (const x of A) for (const k of [-TAU, 0, TAU]) if (x + k > a0 + 0.04 && x + k < a1 - 0.04) B.push(x + k); A = [a0, ...B.sort((x, y) => x - y), a1]; }
    // (a broken shell breaks across its planes: they are cut finer)
    if (o.hole) { const B = []; for (let i = 0; i < A.length - 1; i++) for (let k = 0; k < 2; k++) B.push(lerp(A[i], A[i + 1], k / 2)); B.push(A[A.length - 1]); A = B; }
    const m = A.length, base = [];
    for (let j = 0; j < n; j++) {
      const [y, rx, rz = rx, ox = 0, oz = 0] = rings[j], t = n > 1 ? j / (n - 1) : 0, row = [], cj = o.rc && rings[j][5] !== undefined ? rings[j][5] : c, own = o.rc && full && !o.hole && eight ? corner(cj) : null;
      for (let i = 0; i < m; i++) {
        const a = own ? own[i % 8] + (i === 8 ? TAU : 0) : A[i], s = Math.sin(a), k0 = Math.cos(a); let e = 1;
        if (eight) e = Math.min(1 / Math.max(1e-6, Math.abs(s)), 1 / Math.max(1e-6, Math.abs(k0)), (2 - cj) / (Math.abs(s) + Math.abs(k0))); else { const w = TAU / sides, b = (((a + Math.PI) % w) + w) % w; e = 0.985 / Math.cos(Math.min(b, w - b)); }
        let k = 1, dy = 0; if (o.disp) { const d = o.disp(((a + Math.PI) % TAU + TAU) % TAU - Math.PI, t, y); if (Array.isArray(d)) { k = d[0]; dy = d[1]; } else k = d; }
        row.push([s * e * rx * k + ox, y + dy, -k0 * e * rz * k + oz]);
      }
      base.push(row);
    }
    // each plane's own width and the length of the whole, in whole texels: the brushwork ends where the plane does
    const fn = typeof f === 'function' ? f : null, hole = o.hole, W = [], V = [0], cut = o.hole ? 2 : 1; let H = 0;
    for (let i = 0; i < m - 1; i++) { let w = 0; for (let j = 0; j < n; j++) w += Math.hypot(base[j][i + 1][0] - base[j][i][0], base[j][i + 1][1] - base[j][i][1], base[j][i + 1][2] - base[j][i][2]) / n; W.push(w); }
    for (let j = 0; j < n - 1; j++) { H += Math.hypot(rings[j + 1][0] - rings[j][0], rings[j + 1][1] - rings[j][1]); V.push(H); }
    const Hw = whole(H), vk = Hw / Math.max(1e-6, H), v0 = (j) => (down ? V[j] : H - V[j]) * vk - Hw / 2, id = this.qid, q0 = this.qn;
    for (let i = 0; i < m - 1; i++) {
      if (W[i] < 0.03) continue;
      const w = whole(W[i] * cut), l = cut === 1 ? -w / 2 : i % 2 ? -w / 2 : 0, r = cut === 1 ? w / 2 : i % 2 ? 0 : w / 2;                         // (seen from outside, the unit's right is on the left)
      if (id === null) this.qid = (q0 + Math.floor(i / cut) * 7) % 61;
      for (let j = 0; j < n - 1; j++) {
        const P = base[j][i + 1], Q = base[j][i], R = base[j + 1][i], T = base[j + 1][i + 1], u = (A[i] + A[i + 1]) / 2, uu = (u + Math.PI) / TAU, vv = (j + 0.5) / (n - 1), g = fn ? fn(uu, vv, u) : f;
        const a = v0(j), b = v0(j + 1), uv = down ? [l, a, r, a, r, b, l, b] : [l, b, r, b, r, a, l, a], sz = [w, Hw];
        if (hole) {
          const x = 0.17 / (m - 1), z = 0.17 / (n - 1), one = !hole(uu + x, vv - z, i, j), two = !hole(uu - x, vv + z, i, j);
          if (one && two) { if (down) this.quad(P, Q, R, T, g, uv, sz); else this.quad(T, R, Q, P, g, uv, sz); }
          else if (one) { if (down) this.tri3(P, Q, T, g); else this.tri3(T, Q, P, g); } else if (two) { if (down) this.tri3(Q, R, T, g); else this.tri3(T, R, Q, g); }
          continue;
        }
        if (o.inv) { const vu = [uv[2], uv[3], uv[0], uv[1], uv[6], uv[7], uv[4], uv[5]]; if (down) this.quad(Q, P, T, R, g, vu, sz); else this.quad(R, T, P, Q, g, vu, sz); }      // (seen from within: the inside of a pot)
        else if (down) this.quad(P, Q, R, T, g, uv, sz); else this.quad(T, R, Q, P, g, uv, sz);
      }
    }
    this.qid = id;
    for (const [j, up] of [[0, down], [n - 1, !down]]) {
      const cf = o.cap === true || (up ? o.top : o.bot) === true ? (fn ? fn(0, up ? 0 : 1, 0) : f) : (up ? o.top : o.bot) || o.cap; if (!cf) continue;
      const fl = cf.pat ? { ...cf, pat: null } : cf, row = base[j], M = [0, 0, 0], q = full ? m - 1 : m; for (let i = 0; i < q; i++) for (let k = 0; k < 3; k++) M[k] += row[i][k] / q;
      const id2 = this.qid; if (id2 === null) this.qid = this.qn % 61;
      for (let i = 0; i < m - 1; i++) { const a = row[i], b = row[i + 1], uv = (p) => [up ? -p[0] : p[0], p[2]], x = up ? [M, a, b] : [M, b, a]; this.quad(x[0], x[1], x[2], x[2], fl, [...uv(x[0]), ...uv(x[1]), ...uv(x[2]), ...uv(x[2])]); }
      this.qid = id2;
    }
    return this;
  }

  // boxes in a row along a path, each square on to its own piece of it: a lock, a ponytail, a strap.  size: [across, thick] or
  // (t, i) -> [across, thick] at the middle of each; o: {n boxes, up: which way is out from what it lies on, lap: how far they run into each
  // other, f: (t, i) -> finish, ch}.  The brushwork runs down the whole of it
  chain(pts, size, f, o = {}) {
    grain = this.fine ? TX / 2 : TX;
    const V = pts.map((p) => new THREE.Vector3(...p)), L = [0]; for (let i = 1; i < V.length; i++) L.push(L[i - 1] + V[i].distanceTo(V[i - 1]));
    const all = L[L.length - 1] || 1e-3, n = o.n || Math.max(1, V.length - 1), at = (d) => { let i = 1; while (i < L.length - 1 && d > L[i]) i++; const u = clamp((d - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1])); return V[i - 1].clone().lerp(V[i], u); };
    const up = new THREE.Vector3(...(o.up || [0, 0, -1])), H = whole(all), id = this.qid; if (id === null) this.qid = this.qn % 61;
    for (let i = 0; i < n; i++) {
      const a = at(all * i / n), b = at(all * (i + 1) / n), d = b.clone().sub(a), l = d.length() || 1e-3, t = (i + 0.5) / n, sz = typeof size === 'function' ? size(t, i) : size, g = o.f ? o.f(t, i) : f, lap = Math.min(l * 0.4, (o.lap ?? 0.3) * sz[1]); d.divideScalar(l);
      let N = up.clone().addScaledVector(d, -up.dot(d)); if (N.lengthSq() < 1e-5) N = new THREE.Vector3(1, 0, 0).addScaledVector(d, -d.x); N.normalize();
      const R = d.clone().cross(N), A = a.clone().addScaledVector(d, i ? -lap : 0), B = b.clone().addScaledVector(d, i < n - 1 ? lap : 0), hw = sz[0] / 2, ht = sz[1] / 2, w = whole(sz[0]), e = whole(sz[1]);
      const P = (q, x, y) => [q.x + R.x * x * hw + N.x * y * ht, q.y + R.y * x * hw + N.y * y * ht, q.z + R.z * x * hw + N.z * y * ht], v = (i * all / n) * H / all - H / 2, u = ((i + 1) * all / n) * H / all - H / 2;
      // (out, in, and its two edges; N is out, R = down x out)
      const face = (p, q, r, s, wd) => this.quad(p, q, r, s, g, [-wd / 2, v, wd / 2, v, wd / 2, u, -wd / 2, u], [wd, H]);
      face(P(A, 1, 1), P(A, -1, 1), P(B, -1, 1), P(B, 1, 1), w); face(P(A, -1, -1), P(A, 1, -1), P(B, 1, -1), P(B, -1, -1), w);
      face(P(A, 1, -1), P(A, 1, 1), P(B, 1, 1), P(B, 1, -1), e); face(P(A, -1, 1), P(A, -1, -1), P(B, -1, -1), P(B, -1, 1), e);
      const lid = { ...g, sh: (g.sh || 0) + 0.12 }, low = { ...g, sh: (g.sh || 0) - 0.3 }, cu = [-w / 2, -e / 2, w / 2, -e / 2, w / 2, e / 2, -w / 2, e / 2];
      this.quad(P(A, 1, -1), P(A, -1, -1), P(A, -1, 1), P(A, 1, 1), lid, cu); this.quad(P(B, 1, 1), P(B, -1, 1), P(B, -1, -1), P(B, 1, -1), low, cu);
    }
    this.qid = id;
    return this;
  }

  // an egg or a ball: r a radius or [x, y, z]; o: lathe's, and p0, p1 (from the top, 0..pi), n rings, e: how much narrower below than above (an egg)
  ball(x, y, z, r, f, o = {}) {
    const R = Array.isArray(r) ? r : [r, r, r], n = o.smooth ? o.n || 7 : Math.min(o.n || 5, Math.max(...R) > 0.9 ? 6 : 4), p0 = o.p0 ?? 0, p1 = o.p1 ?? Math.PI, rings = [], e = o.e || 0;
    for (let i = 0; i <= n; i++) {
      const p = lerp(p0, p1, i / n), s = Math.sin(p), c = Math.cos(p), k = 1 - e * smooth((1 - c) / 2);
      rings.push([c * R[1], Math.max(s, 0.0001) * R[0] * k, Math.max(s, 0.0001) * R[2] * k, 0, 0, o.sq || 0]);
    }
    this.push(x, y, z, ...(o.r || [0, 0, 0]));
    this.lathe(rings, f, { seg: o.seg || 10, c: 0.586, ...o, r: undefined });
    return this.pop();
  }

  // a cylinder between two points: r, r2; o: lathe's
  rod(a, b, r, f, o = {}) {
    const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d) || 0.001, q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(d[0] / l, d[1] / l, d[2] / l));
    const e = new THREE.Euler().setFromQuaternion(q);
    this.push(a[0], a[1], a[2], e.x, e.y, e.z);
    const r2 = o.r2 ?? r;
    this.lathe([[l, r2], [0, r]], f, { cap: true, c: 0.586, ...o, seg: Math.max(r, r2) < 0.24 ? 4 : o.seg && o.seg <= 6 ? 6 : 8 });
    return this.pop();
  }

  // a hose, a cable, a lock of hair: along points; r: a radius or t -> radius; o: {seg, closed, flat: [across, thick], twist, end: caps}
  tube(pts, r, f, o = {}) {
    const n = pts.length, seg = o.planes || Math.min(o.seg || 6, 4), rf = typeof r === 'function' ? r : () => r, flat = o.flat || [1, 1];
    const V = (p) => new THREE.Vector3(p[0], p[1], p[2]), P = pts.map(V), T = P.map((p, i) => {
      const a = o.closed ? P[(i - 1 + n) % n] : P[Math.max(0, i - 1)], b = o.closed ? P[(i + 1) % n] : P[Math.min(n - 1, i + 1)];
      const t = b.clone().sub(a); return t.lengthSq() < 1e-9 ? new THREE.Vector3(0, -1, 0) : t.normalize();
    });
    let N = o.up ? V(o.up) : (Math.abs(T[0].z) < 0.9 ? new THREE.Vector3(0, 0, -1) : new THREE.Vector3(0, 1, 0));
    const base = this.n, m = o.closed ? n + 1 : n;
    let len = 0; const fn = typeof f === 'function' ? f : null, rows = o.planes ? [] : null;
    for (let j = 0; j < m; j++) {
      const i = j % n, t = j / (m - 1);
      N = N.clone().addScaledVector(T[i], -N.dot(T[i])); if (N.lengthSq() < 1e-6) N.set(1, 0, 0).addScaledVector(T[i], -T[i].x); N.normalize();
      const B = T[i].clone().cross(N), rr = Math.max(rf(t), 0.001), tw = (o.twist || 0) * t;
      if (j) len += P[i].distanceTo(P[(j - 1) % n]);
      if (rows) {
        // (in planes: corners at the flats' edges, each plane with a light of its own)
        const row = []; for (let k = 0; k < seg; k++) { const a = ((k + 0.5) / seg) * TAU + tw, c = Math.cos(a) * 1.2, s = Math.sin(a) * 1.2; row.push([P[i].x + (N.x * c * flat[1] + B.x * s * flat[0]) * rr, P[i].y + (N.y * c * flat[1] + B.y * s * flat[0]) * rr, P[i].z + (N.z * c * flat[1] + B.z * s * flat[0]) * rr]); }
        rows.push([row, len, t, rr]); continue;
      }
      for (let k = 0; k <= seg; k++) {
        const a = (k / seg) * TAU + tw, c = Math.cos(a), s = Math.sin(a), nx = N.x * c / flat[1] + B.x * s / flat[0], ny = N.y * c / flat[1] + B.y * s / flat[0], nz = N.z * c / flat[1] + B.z * s / flat[0], l = Math.hypot(nx, ny, nz) || 1;
        this.vert(P[i].x + (N.x * c * flat[1] + B.x * s * flat[0]) * rr, P[i].y + (N.y * c * flat[1] + B.y * s * flat[0]) * rr, P[i].z + (N.z * c * flat[1] + B.z * s * flat[0]) * rr, nx / l, ny / l, nz / l,
          fn ? fn(t) : f, (k / seg) * TAU * rr, len);
      }
    }
    if (rows) {
      for (let j = 0; j < m - 1; j++) for (let k = 0; k < seg; k++) { const [A, l0, t0, r0] = rows[j], [D, l1] = rows[j + 1], q = (k + 1) % seg, w = r0 * TAU / seg, g = fn ? fn(t0) : f; this.quad(A[q], A[k], D[k], D[q], g, [w * (k + 1), l0, w * k, l0, w * k, l1, w * (k + 1), l1]); }
      if (!o.closed && o.end !== false) { const a = rows[0][0], b = rows[m - 1][0], g0 = fn ? fn(0) : f, g1 = fn ? fn(1) : f; for (let k = 1; k < seg - 1; k++) { this.tri3(a[0], a[k], a[k + 1], g0); this.tri3(b[0], b[k + 1], b[k], g1); } }
      return this;
    }
    for (let j = 0; j < m - 1; j++) for (let k = 0; k < seg; k++) { const a = base + j * (seg + 1) + k, b = a + 1, c = a + seg + 1, d = c + 1; this.I.push(a, b, c, b, d, c); }
    if (!o.closed && o.end !== false) for (const [j, s] of [[0, -1], [n - 1, 1]]) {
      const c = this.vert(P[j].x, P[j].y, P[j].z, T[j].x * s, T[j].y * s, T[j].z * s, fn ? fn(j ? 1 : 0) : f), s0 = base + j * (seg + 1);
      for (let k = 0; k < seg; k++) if (s > 0) this.I.push(c, s0 + k, s0 + k + 1); else this.I.push(c, s0 + k + 1, s0 + k);
    }
    return this;
  }

  ring(x, y, z, R, r, f, o = {}) {
    // (its corners are where the thing it goes round has its own)
    const n = Math.max(R, o.Rz || 0) > 2.6 ? 16 : 8, cr = 0.99 / Math.cos(Math.PI / n), pts = []; for (let i = 0; i < n; i++) { const a = ((i + 0.5) / n) * TAU; pts.push([Math.sin(a) * R * cr, 0, -Math.cos(a) * (o.Rz ?? R) * cr]); }
    this.push(x, y, z, ...(o.r || [0, 0, 0]));
    this.tube(pts, r, f, { seg: o.seg || 6, closed: true, flat: o.flat, up: [0, 1, 0] });
    return this.pop();
  }

  // a flat round, facing -z (turned by r): a button, an ear, a dial
  disc(x, y, z, r, f, o = {}) {
    const R = Array.isArray(r) ? r : [r, r], n = o.n || 14, t = o.th ?? 0.18;
    this.push(x, y, z, ...(o.r || [0, 0, 0]));
    this.push(0, 0, 0, Math.PI / 2, 0, 0);
    this.lathe([[-t / 2, R[0] * (o.b ?? 1), R[1] * (o.b ?? 1)], [t / 2, R[0], R[1]]].reverse(), f, { seg: n, top: o.under, bot: o.cap || f });
    return this.pop().pop();
  }

  // ---- stamped: rows of characters, each a key of `inks` (a finish) or '.'; facing -z about (x, y, z); px: a dot's size
  bits(rows, x, y, z, px, inks, o = {}) {
    const h = rows.length, w = Math.max(...rows.map((r) => r.length));
    this.push(x, y, z, ...(o.r || [0, 0, 0]));
    for (let j = 0; j < h; j++) for (let i = 0; i < w;) {
      const k = rows[j][i]; let e = i + 1;
      if (!inks[k]) { i++; continue; }
      while (e < w && rows[j][e] === k) e++;
      // (seen from in front, the unit's right is on the left)
      const x0 = (w / 2 - i) * px, x1 = (w / 2 - e) * px, y0 = (h / 2 - j) * px, y1 = y0 - px;
      this.quad([x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0], inks[k]);
      i = e;
    }
    return this.pop();
  }
  text(str, x, y, z, px, f, o = {}) {
    const rows = ['', '', '', '', ''];
    for (const ch of String(str).toUpperCase()) { const g = FONT[ch] || FONT[' ']; for (let r = 0; r < 5; r++) rows[r] += g[r].map((b) => (b ? '#' : '.')).join('') + '.'; }
    return this.bits(rows.map((r) => r.slice(0, -1)), x, y, z, px, { '#': f }, o);
  }

  // a wire bundle hanging out of a break: from a point, falling, in the colours of a loom
  wires(x, y, z, n = 3, len = 2.4, o = {}) {
    const cols = ['#b83a2e', '#2f5fae', '#d9b43a', '#3a8a4a', '#d8d4c8', '#1c1c20'];
    for (let i = 0; i < n; i++) {
      const r = this.rnd, a = r() * TAU, l = len * (0.5 + r() * 0.7), dx = Math.sin(a) * (o.spread ?? 0.9), dz = Math.cos(a) * (o.spread ?? 0.9), up = o.dir || [0, -1, 0];
      const p = [[x, y, z]]; for (let k = 1; k <= 5; k++) { const t = k / 5; p.push([x + dx * t * (1.2 - t * 0.5) + up[0] * l * t * t, y + up[1] * l * t * t + 0.35 * Math.sin(t * 3.1), z + dz * t * (1.2 - t * 0.5) + up[2] * l * t * t]); }
      this.tube(p, 0.11, fin(cols[Math.floor(r() * cols.length)], { k: KIND.rubber, gloss: 0.3 }), { seg: 4 });
      const e = p[5]; this.ball(e[0], e[1], e[2], 0.13, fin('#c98a4a', { k: KIND.chrome, gloss: 0.6 }), { seg: 4, n: 3 });
    }
    return this;
  }

  // everything put in, as one geometry (null: nothing was)
  build() {
    if (!this.I.length) return null;
    const g = new THREE.BufferGeometry(), F = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n);
    g.setAttribute('position', F(this.P, 3)); g.setAttribute('normal', F(this.N, 3)); g.setAttribute('uv', F(this.U, 2));
    g.setAttribute('aCol', F(this.C, 3)); g.setAttribute('aFx', F(this.F, 4)); g.setAttribute('aPat', F(this.T, 4)); g.setAttribute('aPt', F(this.B, 4));
    g.setIndex(this.P.length / 3 > 65535 ? new THREE.BufferAttribute(new Uint32Array(this.I), 1) : new THREE.BufferAttribute(new Uint16Array(this.I), 1));
    g.computeBoundingSphere(); g.computeBoundingBox();
    return g;
  }
}
