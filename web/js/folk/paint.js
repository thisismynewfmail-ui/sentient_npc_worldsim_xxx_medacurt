// How the people are painted: pixel art, two texels to a skin pixel, few tones and clean ones.
//
//   ramp     a colour lighter or darker the way a painter does it: shadows turn cool and a little richer, light turns warm
//   cloth    the painter of one garment: its weave, its pattern, where it folds, and what the years have done to it.
//            Quality (1 new .. 5 filthy, items/clothing.py) shows as a story, not as speckle: a fade first, then dirt that
//            climbs from the hem and gathers where a body leans, a stain, a mend in another cloth, frayed edges, a rip
//            through which whatever is worn under it (or the skin) shows
//   band, faceIter   walk a part's texels (the sides as one strip; a face of it), as skin.js's do
import { hash3, hexToRgb, clamp, lerp, mix, rng } from '../util.js';
import { U, boxFaces } from '../skin.js';

export const noise = (x, y, s) => hash3(x | 0, y | 0, s | 0, 91);
export const DIRT = [86, 66, 44], WHITE = [246, 244, 238], BLACK = [26, 24, 27];
export const TRIM = { gold: [216, 176, 74], teal: [52, 150, 150], silver: [196, 202, 212], neon: [70, 232, 240], copper: [186, 108, 62], jade: [70, 158, 118], red: [176, 46, 48], bone: [222, 212, 188], black: [34, 32, 36], white: [240, 238, 230], blue: [58, 92, 160] };
export const trimCol = (t) => (t ? (typeof t === 'string' && t[0] === '#' ? hexToRgb(t) : TRIM[t] || TRIM.gold) : null);

// (what a colour's shade leans to: warm ones to rose, greens to teal, the rest to a cool violet)
const ROSE = [118, 30, 62], TEAL = [14, 52, 66], COOL = [40, 34, 78], WARM = [255, 243, 206];
export function ramp(c, k) {
  if (k === 0) return c;
  if (k < 0) { const a = Math.min(1, -k), m = 1 - a * 0.7, T = c[0] > c[2] * 1.12 && c[0] > c[1] ? ROSE : c[1] >= c[0] && c[1] > c[2] ? TEAL : COOL; return [c[0] * m + T[0] * a * 0.2, c[1] * m + T[1] * a * 0.2, c[2] * m + T[2] * a * 0.22]; }
  const a = Math.min(1, k) * 0.56; return [c[0] + (WARM[0] - c[0]) * a, c[1] + (WARM[1] - c[1]) * a, c[2] + (WARM[2] - c[2]) * a];
}
// soft patches: clumps of a few texels of one tone, five tones -1 .. 1, the middle one oftenest. It is what keeps a surface alive
export function patch(x, y, s, w = 2, h = 2) {
  const n = noise(Math.floor(x / w), Math.floor(y / h), s) * 0.6 + noise(Math.floor((x + 1) / (w + 1)), Math.floor((y + 2) / (h + 1)), s + 3) * 0.4;
  return n < 0.22 ? -1 : n < 0.38 ? -0.5 : n < 0.63 ? 0 : n < 0.79 ? 0.5 : 1;
}
export const lum = (c) => (c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11) / 255;
export function desat(c, k) { const g = c[0] * 0.33 + c[1] * 0.45 + c[2] * 0.22; return [lerp(c[0], g, k), lerp(c[1], g, k), lerp(c[2], g, k)]; }
// a colour that shows on another: lighter on dark, darker on light
export const against = (c, k = 0.34) => ramp(c, lum(c) > 0.42 ? -k : k * 1.1);
export { hexToRgb, clamp, lerp, mix, rng };

// ------------------------------------------------------------------------------------------------- texels
export class Pix {
  constructor(w, h) { this.w = w; this.h = h; this.d = new Uint8ClampedArray(w * h * 4); }
  set(x, y, c, a = 255) {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h || !c) return;
    const i = (y * this.w + x) * 4;
    this.d[i] = c[0]; this.d[i + 1] = c[1]; this.d[i + 2] = c[2]; this.d[i + 3] = a;
  }
  get(x, y) { const i = (y * this.w + x) * 4; return [this.d[i], this.d[i + 1], this.d[i + 2], this.d[i + 3]]; }
  tint(x, y, c, t) {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h || t <= 0) return;
    const i = (y * this.w + x) * 4;
    if (!this.d[i + 3]) return;
    this.d[i] += (c[0] - this.d[i]) * t; this.d[i + 1] += (c[1] - this.d[i + 1]) * t; this.d[i + 2] += (c[2] - this.d[i + 2]) * t;
  }
  // light or shadow laid over what is there
  lit(x, y, k) { if (x < 0 || y < 0 || x >= this.w || y >= this.h) return; const i = (y * this.w + x) * 4; if (!this.d[i + 3]) return; const c = ramp([this.d[i], this.d[i + 1], this.d[i + 2]], k); this.d[i] = c[0]; this.d[i + 1] = c[1]; this.d[i + 2] = c[2]; }
  clear(x, y) { if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.d[(y * this.w + x) * 4 + 3] = 0; }
}

// a part's sides as one strip, right | front | left | back, rows r0..r1 (skin pixels from its top)
export function band(part, layer, r0, r1, fn) {
  const [u, v] = part[layer], { w, d, h } = part, y0 = Math.round((v + d + clamp(r0, 0, h)) * U), y1 = Math.round((v + d + clamp(r1, 0, h)) * U), dw = d * U, ww = w * U, sw = 2 * (dw + ww), c = { part };
  for (let y = y0; y < y1; y++) for (let s = 0; s < sw; s++) {
    if (s < dw) { c.face = 'right'; c.fx = s; c.fw = dw; } else if (s < dw + ww) { c.face = 'front'; c.fx = s - dw; c.fw = ww; } else if (s < 2 * dw + ww) { c.face = 'left'; c.fx = s - dw - ww; c.fw = dw; } else { c.face = 'back'; c.fx = s - 2 * dw - ww; c.fw = ww; }
    c.x = u * U + s; c.y = y; c.sx = s; c.sy = c.fy = y - (v + d) * U; fn(c);
  }
}
export function faceIter(part, layer, name, fn, rows) {
  const f = boxFaces(part[layer], part.w, part.h, part.d)[name], fw = f[2] * U, fh = f[3] * U, a = rows ? Math.round(rows[0] * U) : 0, b = rows ? Math.round(rows[1] * U) : fh, c = { part, face: name, fw, fh };
  for (let y = a; y < b; y++) for (let x = 0; x < fw; x++) { c.x = f[0] * U + x; c.y = f[1] * U + y; c.fx = c.sx = x; c.fy = c.sy = y; fn(c); }
}

// ------------------------------------------------------------------------------------------------- weaves and patterns
// Each says how light a texel is against the cloth's own colour (and may name another colour): (x, y, seed) -> k or [k, colour]
const WEAVE = {
  plain: () => 0,
  linen: (x, y, s) => ((x + y) % 2 ? -0.025 : 0.025) + (noise(x, y >> 2, s) < 0.12 ? -0.05 : 0),
  wool: (x, y, s) => (noise(x, y, s) - 0.5) * 0.12,
  knit: (x, y) => (y % 2 ? -0.09 : 0.03) + (x % 3 === 0 ? -0.05 : 0),
  denim: (x, y, s) => ((x + y) % 4 === 0 ? 0.13 : 0) + (noise(x, y, s) - 0.5) * 0.08,
  leather: (x, y, s) => (noise(x >> 1, y >> 1, s) - 0.5) * 0.2 + (noise(x, y, s + 1) < 0.05 ? 0.16 : 0),
  silk: (x, y, s) => (noise(x >> 1, 3, s) - 0.45) * 0.3,
  velvet: (x, y, s) => (noise(x >> 1, y >> 2, s) - 0.5) * 0.24 - 0.05,
  fur: (x, y, s) => (noise(x, y >> 1, s) - 0.4) * 0.4,
  mail: (x, y) => ((x + (y >> 1)) % 2 ? 0.2 : -0.28),
  scale: (x, y) => { const r = y % 4, q = (x + (Math.floor(y / 4) % 2) * 2) % 4; return r === 3 || (r === 2 && (q === 0 || q === 3)) ? -0.34 : r === 0 && (q === 1 || q === 2) ? 0.24 : 0; },
  plate: (x, y) => (y % 7 < 2 ? 0.32 : y % 7 === 6 ? -0.3 : 0),
  straw: (x, y) => (((x >> 1) + (y >> 1)) % 2 ? -0.15 : 0.08),
  canvas: (x, y, s) => ((x + y) % 2 ? -0.05 : 0.02) + (noise(x >> 1, y >> 1, s) - 0.5) * 0.1,
  quilt: (x, y) => ((x + y) % 6 === 0 || (x - y + 600) % 6 === 0 ? -0.28 : (x + y) % 6 === 3 ? 0.08 : 0),
  puffer: (x, y) => (y % 6 === 0 ? -0.34 : y % 6 === 2 || y % 6 === 3 ? 0.16 : 0),
  rib: (x) => (x % 2 ? -0.16 : 0.05),
};
// (c2: the garment's second colour)
const PATTERN = {
  solid: null, print: null, knit: null, woven: (x, y, s, b, c) => (y % 6 === 0 ? mix(b, c, 0.42) : b), quilt: null, scale: null,
  stripes: (x, y, s, b, c) => (y % 6 < 2 ? c : b), pinstripe: (x, y, s, b) => (x % 4 === 1 ? ramp(b, lum(b) < 0.4 ? 0.34 : -0.3) : b),
  plaid: (x, y, s, b, c) => { const p = x % 8 < 2, q = y % 8 < 2; return p && q ? c : p || q ? mix(b, c, 0.45) : b; },
  check: (x, y, s, b, c) => (((x >> 1) + (y >> 1)) % 2 ? mix(b, c, 0.55) : b),
  dots: (x, y, s, b, c) => (x % 5 === 2 && y % 5 === (Math.floor(x / 5) % 2 ? 2 : 4) ? c : b),
  floral: (x, y, s, b, c) => { const gx = Math.floor(x / 7), gy = Math.floor(y / 7), dx = (x % 7) - 2 - Math.floor(noise(gx, gy, s) * 3), dy = (y % 7) - 2 - Math.floor(noise(gy, gx, s) * 3), d = Math.abs(dx) + Math.abs(dy); return d === 1 ? c : d === 0 ? ramp(b, 0.8) : b; },
  sashiko: (x, y, s, b) => ((y % 4 === 0 && x % 4 < 2) || (x % 4 === 2 && y % 4 === 2) ? mix(b, [236, 232, 220], 0.72) : b),
  // the peoples' own
  chevron: (x, y, s, b, c) => ((y + Math.abs((x % 8) - 4)) % 6 < 2 ? c : b),
  diamond: (x, y, s, b, c) => { const d = Math.abs((x % 8) - 4) + Math.abs((y % 8) - 4); return d === 3 ? c : d === 0 ? c : b; },
  key: (x, y, s, b, c) => { const q = x % 6, r = y % 8; return r === 1 || r === 6 ? c : r > 1 && r < 6 && (q === 0 || (q === 3 && r > 2) || (r === 3 && q > 2)) ? c : b; },
  waves: (x, y, s, b, c) => ((y + Math.round(Math.sin(x * 0.8) * 1.4)) % 6 === 0 ? c : b),
  leaves: (x, y, s, b, c) => { const q = x % 6, r = (y + (Math.floor(x / 6) % 2) * 3) % 6; return (q === 2 && r > 0 && r < 5) || ((q === 1 || q === 3) && (r === 2 || r === 3)) ? c : b; },
  circuit: (x, y, s, b, c) => { const gx = Math.floor(x / 5), gy = Math.floor(y / 5), h = noise(gx, gy, s); return (h < 0.5 ? y % 5 === 2 && x % 5 < 4 : x % 5 === 2 && y % 5 < 4) ? mix(b, c, 0.7) : x % 5 === 2 && y % 5 === 2 ? c : b; },
  patchwork: (x, y, s, b, c) => { const h = noise(Math.floor(x / 6), Math.floor(y / 6), s); return x % 6 === 0 || y % 6 === 0 ? ramp(b, -0.4) : h < 0.33 ? mix(b, c, 0.6) : h < 0.55 ? ramp(b, -0.18) : h < 0.7 ? ramp(b, 0.14) : b; },
};

// The painter of one garment. inst: the thing worn {k, col, col2, q, pat, seed}; o: weave, pat, loose (0..1 how it folds), hem (its
// last row in texels: frayed, worn), top (its first row), span [x, y] (how large the surface is, for its holes), noHoles, dark (added to the light).
// Returns f(c) -> a colour, or null where there is a hole. c: {sx, sy: on the surface, fx, fw, face}.
export function cloth(inst, o = {}) {
  const q = clamp(inst.q || 1, 1, 5), k = (q - 1) / 4, s = (inst.seed || 1) % 99991;
  const old = (c) => desat(ramp(c, k * 0.1), k * 0.34), base = old(hexToRgb(inst.col || '#777777')), c2 = old(hexToRgb(inst.col2 || '#3a3a40'));
  const pat = PATTERN[o.pat ?? inst.pat] || null, wv = WEAVE[o.weave || 'plain'] || WEAVE.plain, [SX, SY] = o.span || [40, 24], hem = o.hem, folds = 0.1 + (o.loose || 0) * 0.13;
  const holes = [], stains = [], mends = [], R = rng(s + 31), big = SX * SY > 700 ? 2 : 1;
  if (q >= 4 && !o.noHoles) for (let i = 0; i < (q - 3) * 2 * big; i++) holes.push([R() * SX, (o.top || 0) + R() * SY, 0.9 + R() * (q - 3)]);
  if (q >= 3) for (let i = 0; i < (q - 2) * big; i++) stains.push([R() * SX, (o.top || 0) + SY * (0.25 + R() * 0.75), 1.6 + R() * 2.4]);
  if (q >= 3 && !o.noHoles) for (let i = 0; i < Math.min(2, q - 2) * big; i++) if (R() < 0.7) mends.push([Math.round(R() * SX), Math.round((o.top || 0) + R() * SY), 3 + Math.round(R() * 2), 3 + Math.round(R() * 1), R() < 0.5 ? 1 : -1]);
  const f = (c) => {
    const { sx, sy, fx, fw, face } = c;
    for (const h of holes) { const dx = (sx - h[0]) / h[2], dy = (sy - h[1]) / (h[2] * 0.8); if (dx * dx + dy * dy < 0.8 + noise(sx, sy, s) * 0.5) return null; }
    if (hem !== undefined && q >= 4 && sy >= hem - 2 && noise(sx, 5, s + 7) < (q - 3) * 0.3 * (sy >= hem - 1 ? 1 : 0.45)) return null;
    let col = pat ? pat(sx, sy, s, base, c2) : base;
    // the light: from above, off at the sides of each face, over the folds
    let l = wv(sx, sy, s) + (o.dark || 0) + patch(sx, sy, s + 19, 2, 3) * (o.lively ?? 0.055);
    if (face !== 'top' && face !== 'bottom') {
      l += 0.07 - 0.17 * clamp(((o.y0 ?? 0) + sy) / 24);
      if (fw) { const m = Math.abs((fx + 0.5) / fw - 0.5) * 2; l += (m < 0.3 ? 0.055 : m > 0.84 ? -0.11 : m > 0.6 ? -0.035 : 0) * (o.form ?? 1); }
      const n = noise(sx, 1, s + 3); if (n < folds) l -= noise(sx, sy >> 2, s + 4) < 0.72 ? 0.1 : 0; else if (n > 1 - folds * 0.6) l += noise(sx, sy >> 2, s + 5) < 0.6 ? 0.07 : 0;
      if (hem !== undefined && sy >= hem - 1) l -= 0.12;
    } else l += face === 'top' ? 0.07 : -0.3;
    if (l) col = ramp(col, l);
    if (k > 0) {
      for (const m of mends) if (sx >= m[0] && sx < m[0] + m[2] && sy >= m[1] && sy < m[1] + m[3]) { const e = sx === m[0] || sx === m[0] + m[2] - 1 || sy === m[1] || sy === m[1] + m[3] - 1; col = e ? ((sx + sy) % 2 ? ramp(col, -0.4) : ramp(col, 0.3)) : ramp(mix(col, c2, 0.4), 0.1 * m[4]); }
      // dirt: up from the hem, in clumps
      const low = clamp(((o.y0 ?? 0) + sy) / 24), cl = noise(sx >> 1, sy >> 1, s + 11) * 0.65 + noise(sx, sy, s + 12) * 0.35, d = k * (0.12 + 0.75 * low * low) - cl * 0.62;
      if (d > -0.18) col = mix(col, DIRT, clamp((d + 0.18) * 1.5) * 0.6);
      for (const t of stains) { const r = Math.hypot((sx - t[0]) / t[2], (sy - t[1]) / (t[2] * 0.85)); if (r < 1) col = mix(col, r > 0.72 ? [66, 48, 34] : [92, 74, 52], r > 0.72 ? 0.36 : 0.22); }
    }
    return col;
  };
  f.base = base; f.c2 = c2; f.q = q; f.k = k; f.seed = s;
  return f;
}

// a hard thing (a buckle, a button, a jewel, horn, brass): light on its top and one edge, dark below
export function solid(col, o = {}) {
  const c = Array.isArray(col) ? col : hexToRgb(col), gl = o.gloss ?? 0.25;
  return (f, x, y, fw, fh) => ramp(c, (f === 'top' ? gl : f === 'bottom' ? -0.42 : 0.02) + (x === 0 && f !== 'bottom' ? gl * 0.7 : x === fw - 1 ? -0.16 : 0) + (y === fh - 1 && f !== 'top' ? -0.18 : 0) + (o.rough ? (noise(x, y, o.seed || 7) - 0.5) * o.rough : 0));
}
