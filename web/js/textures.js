// Procedural block textures, painted deterministically from each texture's name at 32x32.
//
// Every texture becomes one layer of a WebGL2 texture array (no atlas bleeding, proper mipmaps).  The painters work
// like a pixel artist with a small studio of tools:
//  * smooth tileable fields - value noise, fbm, Worley cells, and for laid pieces (bricks, planks, tiles, setts) a
//    layout with each piece's distance to its joint - shape a height map and an albedo map;
//  * `relief` lights a height map from the upper left: the slope toward the light, a short cast shadow and cavity
//    occlusion, so every lump, brick edge, plank gap and grout line is lit the same way;
//  * values go through hand-picked colour ramps whose shadows sink toward a cool violet and whose lights warm toward
//    cream, posterised with a light ordered dither and cleaned of lone specks, so shading reads as clean clusters of
//    pixels rather than noise;
//  * `Shape` masks draw objects (glyphs, handles, jars, loaves, panes) that are then filled, rim-lit and given a drop
//    shadow, so small things sit on their surfaces instead of being pasted on.
// Everything wraps at the edges, so every texture tiles seamlessly.  Runs in the browser and in Node
// (tools/atlas_preview.mjs renders the whole atlas to PNG pages for checking; TILE=2 shows each texture tiled).
import { rng, hexToRgb, clamp, hsv } from './util.js';

export const S = 32;
const N = S * S;
const W = S - 1;               // coordinate mask: S is a power of two, so (x & W) wraps

// ----------------------------------------------------------------------------------------------- colour helpers
const C = (hex) => hexToRgb(hex);
const R = (...hexes) => hexes.map(C);
const mixc = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const mul = (c, f) => [c[0] * f, c[1] * f, c[2] * f];
const lum = (c) => c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114;
const WHITE = [255, 255, 255], BLACK = [0, 0, 0];
const COOL = [30, 32, 84], WARM = [255, 236, 186];
const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
function hueShift(c, deg, sat = 1, val = 1) {
  const r = c[0] / 255, g = c[1] / 255, b = c[2] / 255;
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0;
  if (d > 1e-6) h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  h = ((h * 60 + deg) % 360 + 360) % 360;
  const s = clamp((mx ? d / mx : 0) * sat), v = clamp(mx * val);
  return hsv(h / 360, s, v);
}
// n colours evenly along a list of anchor colours
function grad(stops, n) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const f = (i / (n - 1)) * (stops.length - 1), k = Math.min(stops.length - 2, Math.floor(f));
    out.push(mixc(stops[k], stops[k + 1], f - k));
  }
  return out;
}
// a painter's ramp from one base colour: the shadows sink toward a deep cool violet, the lights lift toward warm cream
// (contrast scales both ends; o.dk / o.lt set them outright)
function rampOf(base, steps = 6, contrast = 1, o = {}) {
  const c = typeof base === 'string' ? C(base) : base;
  const dk = o.dk ?? 0.52 * contrast, lt = o.lt ?? 0.34 * contrast;
  const dark = mixc(mul(c, 1 - dk), COOL, o.cool ?? 0.08 + 0.1 * contrast);
  const light = mixc(mixc(c, WHITE, lt), WARM, o.warm ?? 0.06 + 0.08 * contrast);
  return grad([dark, c, light], steps);
}

// ordered dither matrix (8x8 Bayer), values -0.5..0.5
const BAYER = (() => {
  const m = [[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
    [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]];
  return m.map((r) => r.map((v) => v / 64 - 0.5));
})();
const dith = (x, y) => BAYER[y & 7][x & 7];

// ----------------------------------------------------------------------------------------------- drawing surfaces
// Shared drawing primitives; a surface implements px (clipped to the texture) and pw (wrapping round its edges).
class Draw {
  rect(x0, y0, x1, y1, c, a = 255) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) this.px(x, y, c, a); return this; }
  rectw(x0, y0, x1, y1, c, a = 255) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) this.pw(x, y, c, a); return this; }
  hline(x0, x1, y, c, a = 255) { for (let x = x0; x <= x1; x++) this.px(x, y, c, a); return this; }
  vline(x, y0, y1, c, a = 255) { for (let y = y0; y <= y1; y++) this.px(x, y, c, a); return this; }
  line(x0, y0, x1, y1, c, a = 255, wrap = false) {
    const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1);
    for (let k = 0; k <= n; k++) {
      const x = Math.round(x0 + ((x1 - x0) * k) / n), y = Math.round(y0 + ((y1 - y0) * k) / n);
      if (wrap) this.pw(x, y, c, a); else this.px(x, y, c, a);
    }
    return this;
  }
  disc(cx, cy, r, c, a = 255) {
    for (let y = Math.floor(cy - r - 1); y <= Math.ceil(cy + r + 1); y++) for (let x = Math.floor(cx - r - 1); x <= Math.ceil(cx + r + 1); x++)
      if (Math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= r) this.px(x, y, c, a);
    return this;
  }
  discw(cx, cy, r, c, a = 255) {
    for (let y = Math.floor(cy - r - 1); y <= Math.ceil(cy + r + 1); y++) for (let x = Math.floor(cx - r - 1); x <= Math.ceil(cx + r + 1); x++)
      if (Math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= r) this.pw(x, y, c, a);
    return this;
  }
  ring(cx, cy, r, c, w = 0.7, a = 255) {
    for (let y = Math.floor(cy - r - 2); y <= Math.ceil(cy + r + 2); y++) for (let x = Math.floor(cx - r - 2); x <= Math.ceil(cx + r + 2); x++)
      if (Math.abs(Math.hypot(x + 0.5 - cx, y + 0.5 - cy) - r) < w) this.px(x, y, c, a);
    return this;
  }
  ellipse(cx, cy, rx, ry, c, a = 255) {
    for (let y = Math.floor(cy - ry - 1); y <= Math.ceil(cy + ry + 1); y++) for (let x = Math.floor(cx - rx - 1); x <= Math.ceil(cx + rx + 1); x++) {
      const dx = (x + 0.5 - cx) / rx, dy = (y + 0.5 - cy) / ry;
      if (dx * dx + dy * dy <= 1) this.px(x, y, c, a);
    }
    return this;
  }
  // a filled polygon (even-odd), points [[x, y], ...] in pixel units (pixel centres inside are set)
  poly(pts, c, a = 255) {
    let y0 = 1e9, y1 = -1e9;
    for (const p of pts) { y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
    for (let y = Math.floor(y0); y <= Math.ceil(y1); y++) {
      const yc = y + 0.5, xs = [];
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i], q = pts[(i + 1) % pts.length];
        if ((p[1] <= yc && q[1] > yc) || (q[1] <= yc && p[1] > yc)) xs.push(p[0] + ((yc - p[1]) / (q[1] - p[1])) * (q[0] - p[0]));
      }
      xs.sort((u, v) => u - v);
      for (let i = 0; i + 1 < xs.length; i += 2) for (let x = Math.ceil(xs[i] - 0.5); x <= Math.floor(xs[i + 1] - 0.5); x++) this.px(x, y, c, a);
    }
    return this;
  }
  // a thick line: a disc swept along the segment
  stroke(x0, y0, x1, y1, w, c, a = 255) {
    const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 2));
    for (let k = 0; k <= n; k++) this.disc(x0 + ((x1 - x0) * k) / n, y0 + ((y1 - y0) * k) / n, w / 2, c, a);
    return this;
  }
}

class Tex extends Draw {
  constructor(r) { super(); this.d = new Uint8ClampedArray(N * 4); this.r = r; }
  i(x, y) { return ((Math.floor(y) & W) * S + (Math.floor(x) & W)) * 4; }
  px(x, y, c, a = 255) {
    x = Math.floor(x); y = Math.floor(y);
    if (x < 0 || y < 0 || x >= S || y >= S) return;
    const i = (y * S + x) * 4;
    this.d[i] = c[0]; this.d[i + 1] = c[1]; this.d[i + 2] = c[2]; this.d[i + 3] = a;
  }
  pw(x, y, c, a = 255) { const i = this.i(x, y); this.d[i] = c[0]; this.d[i + 1] = c[1]; this.d[i + 2] = c[2]; this.d[i + 3] = a; }
  get(x, y) { const i = this.i(x, y); return [this.d[i], this.d[i + 1], this.d[i + 2]]; }
  a(x, y) { return this.d[this.i(x, y) + 3]; }
  setA(x, y, a) { this.d[this.i(x, y) + 3] = a; }
  over(x, y, c, t) { // blend colour c over the pixel by t (wrapping)
    const i = this.i(x, y);
    this.d[i] += (c[0] - this.d[i]) * t; this.d[i + 1] += (c[1] - this.d[i + 1]) * t; this.d[i + 2] += (c[2] - this.d[i + 2]) * t;
  }
  overc(x, y, c, t) { if (x >= 0 && y >= 0 && x < S && y < S) this.over(x, y, c, t); }
  mul(x, y, f) { const i = this.i(x, y); this.d[i] *= f; this.d[i + 1] *= f; this.d[i + 2] *= f; }
  mulc(x, y, f) { if (x >= 0 && y >= 0 && x < S && y < S) this.mul(x, y, f); }
  fill(c, a = 255) { for (let k = 0; k < N; k++) { const i = k * 4; this.d[i] = c[0]; this.d[i + 1] = c[1]; this.d[i + 2] = c[2]; this.d[i + 3] = a; } return this; }
  clearAll() { this.d.fill(0); return this; }
  border(c, a = 255, w = 1) { for (let k = 0; k < w; k++) { this.hline(0, W, k, c, a); this.hline(0, W, W - k, c, a); this.vline(k, 0, W, c, a); this.vline(W - k, 0, W, c, a); } return this; }
  // light from the upper left: brighten the top and left edge of a rectangle, darken the bottom and right
  bevel(x0, y0, x1, y1, hi = 1.16, lo = 0.74, w = 1) {
    for (let k = 0; k < w; k++) {
      for (let x = x0 + k; x <= x1 - k; x++) { this.mulc(x, y0 + k, hi); this.mulc(x, y1 - k, lo); }
      for (let y = y0 + k + 1; y <= y1 - k - 1; y++) { this.mulc(x0 + k, y, hi); this.mulc(x1 - k, y, lo); }
    }
    return this;
  }
  // a recessed rectangle (a panel set in): shadow along its top and left inner edge, light along its bottom and right
  inset(x0, y0, x1, y1, lo = 0.72, hi = 1.12) { return this.bevel(x0, y0, x1, y1, lo, hi); }
  // map a 0..1 field through a colour ramp, posterised with ordered dither (d = dither strength in ramp steps)
  map(field, ramp, d = 0.5, a = 255, mask = null) {
    const n = ramp.length;
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const k = y * S + x;
      if (mask && !mask[k]) continue;
      const i = Math.max(0, Math.min(n - 1, Math.round(clamp(field[k]) * (n - 1) + dith(x, y) * d)));
      this.px(x, y, ramp[i], a);
    }
    return this;
  }
  // like map, but clean: lone specks (a pixel unlike all eight neighbours) take their neighbours' value
  mapc(field, ramp, d = 0.45, a = 255, mask = null) {
    const idx = quant(field, ramp.length, d, mask);
    return this.put(despeckle(idx), ramp, a);
  }
  // write an index map through a ramp (or a function k -> ramp, for per-piece palettes); 255 = leave the pixel
  put(idx, ramp, a = 255) {
    const fn = typeof ramp === 'function';
    for (let k = 0; k < N; k++) {
      const v = idx[k];
      if (v === 255) continue;
      const rp = fn ? ramp(k) : ramp;
      const c = rp[Math.min(rp.length - 1, v)], i = k * 4;
      this.d[i] = c[0]; this.d[i + 1] = c[1]; this.d[i + 2] = c[2]; this.d[i + 3] = a;
    }
    return this;
  }
  // smooth (not posterised) mapping, for glossy surfaces
  smoothMap(field, ramp, a = 255) {
    const n = ramp.length;
    for (let k = 0; k < N; k++) {
      const v = clamp(field[k]) * (n - 1), i = Math.min(n - 2, Math.floor(v));
      this.px(k % S, (k / S) | 0, mixc(ramp[i], ramp[i + 1], v - i), a);
    }
    return this;
  }
  tint(c, t) { for (let k = 0; k < N; k++) { const i = k * 4; this.d[i] += (c[0] - this.d[i]) * t; this.d[i + 1] += (c[1] - this.d[i + 1]) * t; this.d[i + 2] += (c[2] - this.d[i + 2]) * t; } return this; }
  copy() { const t = new Tex(this.r); t.d.set(this.d); return t; }
  // -- shapes: fill, rim light (top/left brighter, bottom/right darker), drop shadow (down and right, onto what is under)
  fillShape(sh, c, a = 255) {
    const fn = typeof c === 'function';
    for (let k = 0; k < N; k++) if (sh.m[k]) { const x = k & W, y = k >> 5; this.px(x, y, fn ? c(x, y) : c, a); }
    return this;
  }
  rimShape(sh, hi = 1.22, lo = 0.72) {
    for (let k = 0; k < N; k++) {
      if (!sh.m[k]) continue;
      const x = k & W, y = k >> 5;
      if (!sh.has(x - 1, y) || !sh.has(x, y - 1)) this.mul(x, y, hi);
      else if (!sh.has(x + 1, y) || !sh.has(x, y + 1)) this.mul(x, y, lo);
    }
    return this;
  }
  shadowShape(sh, f = 0.62, dx = 1, dy = 1) {
    for (let k = 0; k < N; k++) {
      if (sh.m[k]) continue;
      const x = k & W, y = k >> 5;
      if (sh.has(x - dx, y - dy) || (dx > 1 && sh.has(x - dx + 1, y - dy + 1))) this.mul(x, y, f);
    }
    return this;
  }
  outlineShape(sh, c, a = 255, diag = false) {
    const out = [];
    for (let k = 0; k < N; k++) {
      if (sh.m[k]) continue;
      const x = k & W, y = k >> 5;
      if (sh.has(x - 1, y) || sh.has(x + 1, y) || sh.has(x, y - 1) || sh.has(x, y + 1) ||
        (diag && (sh.has(x - 1, y - 1) || sh.has(x + 1, y - 1) || sh.has(x - 1, y + 1) || sh.has(x + 1, y + 1)))) out.push(k);
    }
    for (const k of out) this.px(k & W, k >> 5, c, a);
    return this;
  }
}

// a coverage mask to draw an object into before painting it (c = 0 erases)
class Shape extends Draw {
  constructor() { super(); this.m = new Uint8Array(N); }
  px(x, y, c) { x = Math.floor(x); y = Math.floor(y); if (x < 0 || y < 0 || x >= S || y >= S) return; this.m[y * S + x] = c === 0 ? 0 : 1; }
  pw(x, y, c) { this.m[(Math.floor(y) & W) * S + (Math.floor(x) & W)] = c === 0 ? 0 : 1; }
  has(x, y) { return x >= 0 && y >= 0 && x < S && y < S && this.m[y * S + x] === 1; }
  count() { let n = 0; for (let k = 0; k < N; k++) n += this.m[k]; return n; }
}
const shape = () => new Shape();

// ----------------------------------------------------------------------------------------------- tileable fields
function vnoise(r, cells, sx = 1, sy = 1) {
  // value noise on a cells x cells grid that wraps at the texture edge (sx/sy stretch the cell grid)
  const cx = Math.max(1, Math.round(cells * sx)), cy = Math.max(1, Math.round(cells * sy));
  const g = new Float32Array(cx * cy);
  for (let i = 0; i < g.length; i++) g[i] = r();
  const out = new Float32Array(N);
  for (let y = 0; y < S; y++) {
    const fy = (y / S) * cy, iy = Math.floor(fy), ty = fy - iy, uy = ty * ty * (3 - 2 * ty);
    for (let x = 0; x < S; x++) {
      const fx = (x / S) * cx, ix = Math.floor(fx), tx = fx - ix, ux = tx * tx * (3 - 2 * tx);
      const a = g[(iy % cy) * cx + (ix % cx)], b = g[(iy % cy) * cx + ((ix + 1) % cx)];
      const c = g[((iy + 1) % cy) * cx + (ix % cx)], d = g[((iy + 1) % cy) * cx + ((ix + 1) % cx)];
      out[y * S + x] = a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy;
    }
  }
  return out;
}
function fbm(r, base = 4, oct = 4, gain = 0.5, sx = 1, sy = 1) {
  const out = new Float32Array(N);
  let amp = 1, tot = 0, cells = base;
  for (let o = 0; o < oct; o++) {
    const f = vnoise(r, cells, sx, sy);
    for (let k = 0; k < N; k++) out[k] += f[k] * amp;
    tot += amp; amp *= gain; cells *= 2;
    if (cells > S) cells = S;
  }
  return norm(out);
}
function norm(f, lo = 0, hi = 1) {
  let mn = 1e9, mx = -1e9;
  for (const v of f) { if (v < mn) mn = v; if (v > mx) mx = v; }
  const d = mx - mn || 1;
  return f.map((v) => lo + ((v - mn) / d) * (hi - lo));
}
function combine(a, b, wa = 0.5, wb = 0.5) { return a.map((v, k) => v * wa + b[k] * wb); }
// Worley (cellular) field with wrapping: per pixel nearest distance f1, second f2, nearest cell id.  ax/ay stretch the
// distance (cells elongated across the other axis); nx/ny set the point grid (defaults to n x n)
function worley(r, n, jitter = 0.85, ax = 1, ay = 1, ny = n) {
  const pts = [];
  for (let j = 0; j < ny; j++) for (let i = 0; i < n; i++) pts.push([((i + 0.5 + (r() - 0.5) * jitter) * S) / n, ((j + 0.5 + (r() - 0.5) * jitter) * S) / ny, r()]);
  return worleyPts(pts, ax, ay);
}
function worleyPts(pts, ax = 1, ay = 1) {
  const f1 = new Float32Array(N), f2 = new Float32Array(N), id = new Int32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    let a = 1e9, b = 1e9, ai = 0;
    for (let k = 0; k < pts.length; k++) {
      let dx = Math.abs(x + 0.5 - pts[k][0]), dy = Math.abs(y + 0.5 - pts[k][1]);
      if (dx > S / 2) dx = S - dx;
      if (dy > S / 2) dy = S - dy;
      const d = Math.sqrt(dx * dx * ax * ax + dy * dy * ay * ay);
      if (d < a) { b = a; a = d; ai = k; } else if (d < b) b = d;
    }
    f1[y * S + x] = a; f2[y * S + x] = b; id[y * S + x] = ai;
  }
  return { f1, f2, id, pts };
}
const at = (f, x, y) => f[(Math.floor(y) & W) * S + (Math.floor(x) & W)];
// wrapped box blur
function blur(f, r = 1) {
  const tmp = new Float32Array(N), out = new Float32Array(N), w = 2 * r + 1;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { let s = 0; for (let k = -r; k <= r; k++) s += f[y * S + ((x + k) & W)]; tmp[y * S + x] = s / w; }
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { let s = 0; for (let k = -r; k <= r; k++) s += tmp[((y + k) & W) * S + x]; out[y * S + x] = s / w; }
  return out;
}
// Light a height map from the upper left.  Returns a signed shade per pixel: the slope toward the light (light),
// minus a short cast shadow toward the lower right (shadow, len pixels, falling `slope` per pixel) and cavity
// occlusion (cavity: how far the pixel sits below its blurred surroundings)
function relief(h, o = {}) {
  const kl = o.light ?? 1, ks = o.shadow ?? 0.5, kc = o.cavity ?? 0.8, len = o.len ?? 3, slope = o.slope ?? 0.22;
  const bl = kc ? blur(h, o.r ?? 2) : null;
  const out = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, hc = h[k];
    const gx = h[y * S + ((x + 1) & W)] - h[y * S + ((x - 1) & W)];
    const gy = h[((y + 1) & W) * S + x] - h[((y - 1) & W) * S + x];
    let v = (gx + gy) * 0.5 * kl;
    if (ks) {
      let sh = 0;
      for (let s = 1; s <= len; s++) { const d = h[((y - s) & W) * S + ((x - s) & W)] - hc - s * slope; if (d > sh) sh = d; }
      v -= Math.min(1, sh * 2.5) * ks;
    }
    if (kc) v -= Math.max(0, bl[k] - hc) * kc;
    out[k] = v;
  }
  return out;
}
// distance (pixels) from each piece pixel to the nearest pixel of another piece or joint; joints (id < 0) are 0
const OFFS = (() => {
  const a = [];
  for (let dy = -5; dy <= 5; dy++) for (let dx = -5; dx <= 5; dx++) if (dx || dy) a.push([dx, dy, Math.hypot(dx, dy)]);
  return a.sort((p, q) => p[2] - q[2]);
})();
function edgeDist(id, max = 5) {
  const d = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, me = id[k];
    if (me < 0) continue;
    let best = max;
    for (const o of OFFS) { if (o[2] >= best) break; if (id[((y + o[1]) & W) * S + ((x + o[0]) & W)] !== me) { best = o[2]; break; } }
    d[k] = best;
  }
  return d;
}
// value field -> ramp indices with ordered dither (255 where the mask is off)
function quant(v, n, d = 0.45, mask = null) {
  const idx = new Uint8Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x;
    if (mask && !mask[k]) { idx[k] = 255; continue; }
    idx[k] = Math.max(0, Math.min(n - 1, Math.round(clamp(v[k]) * (n - 1) + dith(x, y) * d)));
  }
  return idx;
}
// a pixel unlike all eight of its neighbours takes their most common value: clean clusters, no lone specks
// (a dither checkerboard keeps its diagonal neighbours, so it is left alone)
function despeckle(idx) {
  const out = idx.slice();
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, c = idx[k];
    if (c === 255) continue;
    let alone = true;
    const cnt = {};
    for (let dy = -1; dy <= 1 && alone; dy++) for (let dx = -1; dx <= 1; dx++) {
      if (!dx && !dy) continue;
      const v = idx[((y + dy) & W) * S + ((x + dx) & W)];
      if (v === c) { alone = false; break; }
      cnt[v] = (cnt[v] || 0) + 1;
    }
    if (!alone) continue;
    let best = c, bn = 0;
    for (const v in cnt) if (cnt[v] > bn && +v !== 255) { bn = cnt[v]; best = +v; }
    out[k] = best;
  }
  return out;
}

// ----------------------------------------------------------------------------------------------- laid pieces
// Courses of bricks or blocks.  rows: [{h, w: [widths summing to 32], off}], joints mh (bed) and mv (head) pixels
// thick.  Returns the piece id per pixel (-1 = joint) and each piece's rectangle.
function courses(rows, mh = 1, mv = 1) {
  const id = new Int32Array(N).fill(-1), pieces = [];
  let y = 0;
  rows.forEach((row, ri) => {
    let x = row.off || 0;
    for (const w of row.w) {
      const p = pieces.length;
      pieces.push({ x0: x, y0: y, w, h: row.h, row: ri });
      for (let yy = 0; yy < row.h - mh; yy++) for (let xx = 0; xx < w - mv; xx++) id[((y + yy) & W) * S + ((x + xx) & W)] = p;
      x += w;
    }
    y += row.h;
  });
  return { id, pieces, n: pieces.length };
}
// running bond: courses of height bh, bricks bw wide, each course shifted by `shift` of a brick
function bond(bh, bw, mh = 1, mv = 1, shift = 0.5, jitter = 0, r = null) {
  const rows = [];
  for (let y = 0, k = 0; y < S; y += bh, k++) {
    const w = [];
    if (jitter && r) { // hand-laid: widths vary, still summing to 32
      let left = S;
      while (left > 0) { let ww = Math.round(bw * (1 + (r() - 0.5) * jitter)); if (left - ww < bw * 0.6) ww = left; w.push(Math.min(ww, left)); left -= Math.min(ww, left); }
    } else for (let x = 0; x < S; x += bw) w.push(bw);
    rows.push({ h: bh, w, off: Math.round((k * shift * bw) % S) + (jitter && r ? r.int(0, 3) : 0) });
  }
  return courses(rows, mh, mv);
}
// irregular stones from Worley cells with a joint between them
function cellsLayout(r, n, gap = 1.2, jitter = 0.9, ax = 1, ay = 1, ny = n) {
  const w = worley(r, n, jitter, ax, ay, ny);
  const id = new Int32Array(N);
  for (let k = 0; k < N; k++) id[k] = w.f2[k] - w.f1[k] < gap ? -1 : w.id[k];
  const pieces = w.pts.map((p) => ({ x0: p[0], y0: p[1], w: 0, h: 0, cx: p[0], cy: p[1], tone: p[2] }));
  return { id, pieces, n: pieces.length, w };
}
// chip a few piece corners away into the joint (worn arrises)
function chipEdges(L, r, p = 0.4, size = 1) {
  const d = edgeDist(L.id, 3);
  for (let k = 0; k < N; k++) {
    if (L.id[k] < 0 || d[k] > 1.01) continue;
    if (r() < p * 0.08) {
      const x = k & W, y = k >> 5;
      L.id[k] = -1;
      if (size > 1 && r() < 0.6) L.id[((y + (r() < 0.5 ? 1 : 0)) & W) * S + ((x + (r() < 0.5 ? 1 : -1)) & W)] = -1;
    }
  }
}
// per-piece colour variants: each entry {p: weight, h: hue degrees, s: saturation x, v: value x}
function pieceRamps(r, n, ramp, variants) {
  const out = [];
  const tot = variants ? variants.reduce((a, v) => a + v.p, 0) : 0;
  const cache = new Map();
  for (let p = 0; p < n; p++) {
    if (!variants) { out.push(ramp); continue; }
    let u = r() * tot, vi = 0;
    while (vi < variants.length - 1 && u > variants[vi].p) { u -= variants[vi].p; vi++; }
    const v = variants[vi];
    if (!cache.has(vi)) cache.set(vi, v.ramp || ramp.map((c) => hueShift(c, v.h || 0, v.s ?? 1, v.v ?? 1)));
    out.push(cache.get(vi));
  }
  return out;
}
// Masonry and anything laid in pieces: each piece its own tone and palette variant, a rounded or chamfered arris
// (bevel pixels wide), a surface of its own, lit from the upper left; the joints recessed and shadowed.
//  o.ramp: piece colours, o.mortar: joint colours, o.variants: palette variants, o.tone: tone spread,
//  o.bevel, o.bump (surface relief), o.grain (fine albedo), o.mottle (broad albedo), o.chips, o.pits, o.light, o.d
function masonry(t, L, o) {
  const r = t.r, n = L.n;
  if (o.chips) chipEdges(L, r, o.chips, o.chipSize ?? 1);
  const tone = new Float32Array(n);
  for (let p = 0; p < n; p++) tone[p] = (r() - 0.5) * (o.tone ?? 0.3) + (o.toneOf ? o.toneOf(p, L.pieces[p]) : 0);
  const ramps = pieceRamps(r, n, o.ramp, o.variants);
  const d = edgeDist(L.id, 5);
  const surf = fbm(r, o.surfCells ?? 4, 3, 0.55), fine = vnoise(r, 16), broad = fbm(r, 2, 2);
  const bev = o.bevel ?? 2, jh = o.jointH ?? 0.0;
  const h = new Float32Array(N);
  for (let k = 0; k < N; k++) {
    if (L.id[k] < 0) { h[k] = jh + (fine[k] - 0.5) * 0.1; continue; }
    const prof = o.flat ? (d[k] > 1.01 ? 1 : 0.6) : smooth(Math.min(1, d[k] / bev));
    h[k] = 0.35 + 0.65 * prof + (surf[k] - 0.5) * (o.bump ?? 0.25);
  }
  const lit = relief(h, { light: o.light ?? 1.1, shadow: o.shadow ?? 0.55, cavity: o.cavity ?? 0.5, len: o.len ?? 2, slope: o.slope ?? 0.3 });
  const v = new Float32Array(N), mv = new Float32Array(N);
  const pmask = new Uint8Array(N), jmask = new Uint8Array(N);
  for (let k = 0; k < N; k++) {
    const p = L.id[k];
    if (p < 0) { jmask[k] = 1; mv[k] = 0.62 + (fine[k] - 0.5) * 0.3 + lit[k] * (o.jointLight ?? 0.9); continue; }
    pmask[k] = 1;
    v[k] = 0.52 + tone[p] + (surf[k] - 0.5) * (o.grain ?? 0.22) + (broad[k] - 0.5) * (o.mottle ?? 0.12) + (fine[k] - 0.5) * (o.fine ?? 0.08) + lit[k] * (o.shade ?? 0.75);
  }
  const pid = quant(v, o.ramp.length, o.d ?? 0.4, pmask), jid = quant(mv, o.mortar.length, 0.35, jmask);
  const clean = despeckle(pid);
  for (let k = 0; k < N; k++) if (pmask[k]) pid[k] = clean[k];
  t.put(pid, (k) => ramps[L.id[k]]);
  t.put(jid, o.mortar);
  // pits and air holes: a dark pixel with a lit lower-right lip
  for (let i = 0; i < (o.pits ?? 0); i++) {
    const k = r.int(0, N - 1);
    if (L.id[k] < 0 || d[k] < 2) continue;
    const x = k & W, y = k >> 5, rp = ramps[L.id[k]];
    t.pw(x, y, rp[Math.max(0, Math.round(rp.length * 0.25) - 1)]);
    t.over(x + 1, y + 1, rp[rp.length - 1], 0.45);
  }
  return { d, ramps, tone, h };
}
// tool marks on dressed stone: short parallel strokes within each piece (dark groove, lit lip below it)
function chisel(t, L, d, density = 0.5, ang = 1) {
  const r = t.r;
  for (let p = 0; p < L.n; p++) {
    if (r() > density) continue;
    const pc = L.pieces[p];
    const cx = pc.x0 + 2 + r() * Math.max(1, pc.w - 6), cy = pc.y0 + 2 + r() * Math.max(1, pc.h - 6);
    const n = r.int(2, 4);
    for (let s = 0; s < n; s++) {
      const x0 = cx + s * 2, y0 = cy;
      for (let k = 0; k < 3; k++) {
        const x = Math.floor(x0 + k * ang), y = Math.floor(y0 + k);
        const kk = (y & W) * S + (x & W);
        if (L.id[kk] !== p || d[kk] < 2) continue;
        t.mul(x, y, 0.86); t.mul(x + 1, y, 1.07);
      }
    }
  }
}
// fine fissure: a dark crooked line with a lit lip on its lower side (wrapping)
function crack(t, dark, lip, len, x = t.r.int(0, W), y = t.r.int(0, W)) {
  let dx = t.r() < 0.5 ? 1 : -1;
  for (let s = 0; s < len; s++) {
    t.pw(x, y, dark); t.over(x, y + 1, lip, 0.35);
    if (t.r() < 0.6) y++; else x += dx;
    if (t.r() < 0.2) dx = -dx;
  }
}
// a dab: a small blob of colour, lit on its upper left (pebbles, crumbs, flowers seen from above)
function dab(t, cx, cy, rad, ramp, o = {}) {
  const n = ramp.length;
  for (let y = Math.floor(cy - rad - 1); y <= Math.ceil(cy + rad + 1); y++) for (let x = Math.floor(cx - rad - 1); x <= Math.ceil(cx + rad + 1); x++) {
    const dx = (x + 0.5 - cx) / rad, dy = ((y + 0.5 - cy) / rad) * (o.sq ?? 1), dd = dx * dx + dy * dy;
    if (dd > 1) continue;
    const v = clamp(0.55 + (-dx - dy) * 0.32 + (1 - dd) * 0.18 + (o.tone ?? 0));
    const c = ramp[Math.max(0, Math.min(n - 1, Math.round(v * (n - 1) + dith(x, y) * 0.3)))];
    if (o.clip) t.px(x, y, c); else t.pw(x, y, c);
  }
  if (o.shadow !== false) for (let y = Math.floor(cy - rad); y <= Math.ceil(cy + rad + 1); y++) for (let x = Math.floor(cx - rad); x <= Math.ceil(cx + rad + 1); x++) {
    const dx = (x + 0.5 - cx) / rad, dy = (y + 0.5 - cy) / rad;
    const in0 = dx * dx + dy * dy * (o.sq ?? 1) ** 2 <= 1;
    const dx1 = (x - 0.5 - cx) / rad, dy1 = (y - 0.5 - cy) / rad;
    if (!in0 && dx1 * dx1 + dy1 * dy1 * (o.sq ?? 1) ** 2 <= 1) { if (o.clip) t.mulc(x, y, 0.7); else t.mul(x, y, 0.7); }
  }
}

// ----------------------------------------------------------------------------------------------- reusable material painters
const P = {};
// rock: soft lumps (Worley domes blended into fbm, no hard cell borders), broad patches of tone, mineral flecks in
// little clusters and a fine crack or two, all lit from the upper left
function rock(t, ramp, o = {}) {
  const r = t.r, cells = o.cells ?? 6, w = worley(r, cells, 0.95, o.ax ?? 1, o.ay ?? 1);
  const mid = fbm(r, 4, 3, 0.55, o.sx ?? 1, o.sy ?? 1), big = fbm(r, 2, 2, 0.5, o.sx ?? 1, o.sy ?? 1), fine = vnoise(r, 16);
  const cs = S / cells, h = new Float32Array(N), v = new Float32Array(N), dome = o.lump ?? o.dome ?? 0.4;
  for (let k = 0; k < N; k++) h[k] = (1 - smooth(w.f1[k] / (cs * 0.9))) * dome + mid[k] * 0.45 + fine[k] * 0.1 + w.pts[w.id[k]][2] * 0.1;
  const lit = relief(h, { light: o.light ?? 2.0, shadow: o.shadow ?? 0.35, cavity: o.cavity ?? 1.0, len: 2 });
  for (let k = 0; k < N; k++) v[k] = (o.bias ?? 0.45) + (big[k] - 0.5) * (o.alb ?? o.big ?? 0.4) + (w.pts[w.id[k]][2] - 0.5) * (o.patch ?? 0.14) + lit[k] * (o.shade ?? 0.85);
  t.mapc(v, ramp, o.dither ?? 0.4);
  const n = ramp.length;
  for (let i = 0; i < (o.flecks ?? 5); i++) { // mineral flecks: mostly dark, a few bright, in little clusters
    const x = r.int(0, W), y = r.int(0, W), s = r(), c = s < 0.75 ? ramp[1] : ramp[n - 1];
    t.pw(x, y, c); if (s > 0.35) t.pw(x + 1, y, c); if (s > 0.6 && s < 0.75) t.pw(x, y + 1, c);
    if (s < 0.75) t.over(x + 1, y + 1, ramp[n - 2], 0.4);
  }
  for (let k = 0; k < (o.cracks ?? 1); k++) crack(t, ramp[0], ramp[Math.min(n - 1, 5)], 4 + r.int(0, 4));
  return t;
}
// sediment strata: horizontal bands that wander a little, with soft beds and a few darker partings
function strata(t, ramp, o = {}) {
  const r = t.r;
  const wob = fbm(r, 2, 2, 0.5, 1, 1), mid = fbm(r, 4, 3, 0.5, 2, 0.6), fine = vnoise(r, 16, 1, 0.5);
  const bands = o.bands ?? 4, ph = r() * 6.28;
  const h = new Float32Array(N), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, yy = y + (wob[k] - 0.5) * (o.wave ?? 3);
    const band = Math.sin((yy / S) * Math.PI * 2 * bands + ph) * 0.5 + 0.5;
    h[k] = band * 0.4 + mid[k] * 0.5 + fine[k] * 0.1;
    v[k] = 0.25 + band * (o.contrast ?? 0.3) + (mid[k] - 0.5) * 0.35 + (fine[k] - 0.5) * 0.08;
  }
  const lit = relief(h, { light: 1.2, shadow: 0.2, cavity: 0.8 });
  for (let k = 0; k < N; k++) v[k] += lit[k] * 0.6;
  t.mapc(v, ramp, o.dither ?? 0.4);
  return t;
}
// soil: clods (Worley) lit on their upper-left lips, mottled, with pebbles and root threads
function soil(t, ramp, o = {}) {
  const r = t.r;
  const w = worley(r, o.clods ?? 7, 0.95);
  const mott = fbm(r, 3, 3), fine = vnoise(r, 16);
  const h = new Float32Array(N), alb = new Float32Array(N);
  for (let k = 0; k < N; k++) {
    h[k] = Math.sqrt(clamp((w.f2[k] - w.f1[k]) / 2.6)) * 0.7 + fine[k] * 0.2;
    alb[k] = w.pts[w.id[k]][2] * 0.35 + mott[k] * 0.55;
  }
  const lit = relief(h, { light: 1.4, shadow: 0.35, cavity: 1.2, len: 2 });
  const v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.18 + alb[k] * 0.5 + lit[k] * 0.7 + (o.bias ?? 0);
  t.mapc(v, ramp, 0.45);
  const pc = R(...(o.pebbleCols || ['#6e665c', '#857c70', '#9a9184', '#ada496']));
  for (let k = 0; k < (o.pebbles ?? 5); k++) dab(t, r() * S, r() * S, 0.9 + r() * 0.9, pc, { sq: 1.25 });
  if (o.roots) for (let k = 0; k < o.roots; k++) {
    let x = r.int(0, W), y = r.int(0, W);
    const c = mixc(ramp[Math.min(ramp.length - 1, 4)], C('#c8b088'), 0.35);
    for (let s = 0; s < 6; s++) { t.pw(x, y, c); x += r.int(-1, 1); y += r() < 0.7 ? 1 : 0; }
  }
  return t;
}
// fine grains (sand): a soft stipple over wind ripples lit from the upper left
function grains(t, ramp, o = {}) {
  const r = t.r;
  const warp = fbm(r, 2, 2), patch = fbm(r, 3, 2);
  const h = new Float32Array(N), v = new Float32Array(N);
  const rip = o.ripple ?? 1;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x;
    const ph = ((y + warp[k] * 7 + x * 0.12) / S) * Math.PI * 2 * (o.waves ?? 4);
    h[k] = (Math.sin(ph) * 0.5 + 0.5) ** 1.6 * rip;
  }
  const lit = relief(h, { light: 1.5, shadow: 0.25, cavity: 0.4 });
  for (let k = 0; k < N; k++) v[k] = 0.45 + (patch[k] - 0.5) * 0.3 + lit[k] * 0.55 + (r() - 0.5) * (o.stipple ?? 0.32);
  t.map(v, ramp, 0.3);
  const pc = o.pebbleCols ? R(...o.pebbleCols) : [ramp[0], ramp[1], ramp[2], ramp[3]];
  for (let k = 0; k < (o.pebbles ?? 3); k++) dab(t, r() * S, r() * S, 0.7 + r() * 0.5, pc, { sq: 1.3 });
  return t;
}
// points spread evenly (one per cell of a jittered grid), shuffled
function scatter(r, n, jitter = 0.9) {
  const g = Math.max(1, Math.ceil(Math.sqrt(n))), pts = [];
  for (let j = 0; j < g; j++) for (let i = 0; i < g; i++) pts.push([((i + 0.5 + (r() - 0.5) * jitter) * S) / g, ((j + 0.5 + (r() - 0.5) * jitter) * S) / g, r()]);
  for (let i = pts.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const tmp = pts[i]; pts[i] = pts[j]; pts[j] = tmp; }
  return pts.slice(0, n);
}
// moss or lichen over a surface: where cover > th, cushions of moss lit on their upper left, a soft shadow under them
function mossOver(t, cover, ramp, th = 0.6) {
  const r = t.r, fine = vnoise(r, 16), m = new Uint8Array(N), h = new Float32Array(N);
  for (let k = 0; k < N; k++) if (cover[k] > th) { m[k] = 1; h[k] = 0.4 + (cover[k] - th) * 2 + fine[k] * 0.4; }
  const lit = relief(h, { light: 1.6, shadow: 0, cavity: 0.6 });
  const v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.35 + (cover[k] - th) * 1.2 + (fine[k] - 0.5) * 0.35 + lit[k] * 0.8;
  for (let k = 0; k < N; k++) if (!m[k] && m[(((k >> 5) - 1) & W) * S + (((k & W) - 1) & W)]) t.mul(k & W, k >> 5, 0.72);
  t.mapc(v, ramp, 0.4, 255, m);
  return m;
}
const MOSS = R('#24401a', '#2e5120', '#3a6326', '#47752d', '#568836', '#679b40', '#7aac4c');

// ================================================================================================ natural
const STONE = R('#3d3f48', '#4a4c55', '#585a62', '#676970', '#77787d', '#88898c', '#9a9a9b', '#adaca8');
P.stone = (t) => rock(t, STONE);
P.deepslate = (t) => { // dark slate split into flaky layers along its foliation, each layer's edge catching the light
  const ramp = R('#1b1c24', '#24252e', '#2e2f39', '#393a45', '#454652', '#525360', '#61626f', '#71727f');
  const r = t.r, wob = fbm(r, 2, 2), mid = fbm(r, 4, 3, 0.5, 2, 0.5), fine = vnoise(r, 16, 2, 0.5), ph = r() * 6.28;
  const h = new Float32Array(N), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, yy = y + (wob[k] - 0.5) * 5;
    const layer = ((((yy / S) * 6 + ph) % 1) + 1) % 1;
    h[k] = layer * 0.5 + mid[k] * 0.35 + fine[k] * 0.15;
    v[k] = 0.3 + layer * 0.3 + (mid[k] - 0.5) * 0.3;
  }
  const lit = relief(h, { light: 1.6, shadow: 0.4, cavity: 0.8 });
  for (let k = 0; k < N; k++) v[k] += lit[k] * 0.7;
  t.mapc(v, ramp, 0.4);
  return t;
};
P.bedrock = (t) => rock(t, R('#0e0e12', '#18181d', '#222227', '#2d2d33', '#3a3a41', '#4b4b53', '#606068'), { cells: 5, lump: 0.8, shade: 1.2, cracks: 3, alb: 0.5, light: 2.6 });
const COBBLE = R('#45474e', '#54565d', '#64666c', '#75767b', '#87878b', '#9a9a9b', '#adaba6');
const COBBLE_GAP = R('#1b1b1f', '#242428', '#2d2d32', '#37373c');
P.cobblestone = (t) => {
  const L = cellsLayout(t.r, 5, 1.35, 0.9);
  masonry(t, L, { ramp: COBBLE, mortar: COBBLE_GAP, variants: [{ p: 3 }, { p: 1, h: 18, s: 1.5, v: 0.97 }, { p: 1, h: -14, s: 1.3, v: 1.04 }],
    tone: 0.42, bevel: 3.6, bump: 0.35, grain: 0.3, shade: 0.95, pits: 6, jointLight: 0.5 });
  return t;
};
P.mossy_cobblestone = (t) => {
  const L = cellsLayout(t.r, 5, 1.35, 0.9);
  const info = masonry(t, L, { ramp: R('#454a48', '#535955', '#636963', '#747a72', '#868b82', '#989c92'), mortar: R('#1a201b', '#222a22', '#2b342a'),
    tone: 0.4, bevel: 3.6, bump: 0.35, grain: 0.3, shade: 0.95 });
  const f = fbm(t.r, 3, 3), cover = new Float32Array(N);
  for (let k = 0; k < N; k++) cover[k] = f[k] * 0.75 + (1 - Math.min(1, info.d[k] / 3)) * 0.35 + (L.id[k] < 0 ? 0.12 : 0);
  mossOver(t, cover, MOSS, 0.66);
  return t;
};
// granite: interlocking crystals - pink feldspar, glassy grey quartz, black mica - over gentle lumps
function graniteGrains(t, polished) {
  const r = t.r;
  const w = worley(r, 12, 0.95), lumps = fbm(r, 3, 3), fine = vnoise(r, 16);
  const pink = R('#6a3f37', '#7f4d43', '#94604f', '#a8705d', '#ba806b', '#ca927c', '#d8a690');
  const quartz = R('#7c7472', '#938a87', '#aaa19d', '#c0b8b2', '#d6cfc8');
  const mica = R('#2a2228', '#362d34', '#433940', '#52474e');
  const lit = polished ? null : relief(lumps, { light: 1.8, shadow: 0.2, cavity: 0.8 });
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, p = w.pts[w.id[k]], kind = p[2] < 0.66 ? pink : p[2] < 0.93 ? quartz : mica;
    const v = 0.42 + (((p[2] * 7) % 1) - 0.5) * 0.3 + (fine[k] - 0.5) * 0.1 + (lumps[k] - 0.5) * 0.35 + (lit ? lit[k] * 0.6 : 0) - clamp(w.f1[k] / 2.6) * 0.12;
    t.px(x, y, kind[Math.max(0, Math.min(kind.length - 1, Math.round(clamp(v) * (kind.length - 1) + dith(x, y) * 0.3)))]);
  }
  return t;
}
P.granite = (t) => graniteGrains(t, false);
P.polished_granite = (t) => {
  graniteGrains(t, true);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { // a soft sheen across the polish
    const g = Math.sin(((x + y) / S) * Math.PI * 2) * 0.5 + 0.5;
    t.over(x, y, [255, 236, 226], g * 0.1);
  }
  t.bevel(0, 0, W, W, 1.18, 0.74); t.bevel(1, 1, W - 1, W - 1, 1.06, 0.9);
  return t;
};
const MARBLE = R('#9d9ca6', '#b4b3b9', '#c8c7ca', '#d8d6d5', '#e4e2de', '#eeece7', '#f6f4ef', '#fcfbf7');
function marbleField(r, warpAmt = 0.3) {
  const g = fbm(r, 2, 4, 0.55, 1.4, 0.8), warp = fbm(r, 3, 3), cloud = fbm(r, 3, 3), g2 = fbm(r, 3, 3, 0.5);
  const v = new Float32Array(N);
  for (let k = 0; k < N; k++) {
    const q = g[k] + (warp[k] - 0.5) * warpAmt;
    const vein = 1 - smooth(Math.abs(q - 0.5) / 0.055), hair = 1 - smooth(Math.abs(g2[k] - 0.42) / 0.022);
    v[k] = 0.82 + (cloud[k] - 0.5) * 0.26 - vein * 0.72 - hair * 0.28 + (1 - smooth(Math.abs(q - 0.5) / 0.16)) * -0.14;
  }
  return v;
}
P.marble = (t) => t.mapc(marbleField(t.r), MARBLE, 0.35);
P.marble_tiles = (t) => {
  const v = marbleField(t.r), u = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { // book-matched slabs: every other tile shows the field turned
    const flip = ((x >> 4) + (y >> 4)) % 2;
    u[y * S + x] = flip ? v[x * S + y] : v[y * S + x];
  }
  t.mapc(u, MARBLE, 0.35);
  const grout = C('#8e8b92');
  for (const g of [0, 16]) { t.hline(0, W, g, grout); t.vline(g, 0, W, grout); }
  for (let ty = 0; ty < 2; ty++) for (let tx = 0; tx < 2; tx++) t.bevel(tx * 16 + 1, ty * 16 + 1, tx * 16 + 15, ty * 16 + 15, 1.07, 0.9);
  for (let k = 0; k < 4; k++) t.over(3 + k, 5 - k, WHITE, 0.4);
  return t;
};
const LIME = R('#857a5f', '#998e70', '#ada282', '#beb493', '#cdc4a3', '#dad2b3', '#e6dfc3');
P.limestone = (t) => {
  rock(t, LIME, { cells: 5, lump: 0.3, shade: 0.7, sy: 0.5, flecks: 4, cracks: 0, alb: 0.35, bias: 0.5 });
  for (let k = 0; k < 14; k++) { const x = t.r.int(0, W), y = t.r.int(0, W); t.pw(x, y, LIME[1]); t.over(x + 1, y + 1, LIME[6], 0.5); } // pores
  for (let k = 0; k < 2; k++) { const y = t.r.int(0, W); for (let x = 0; x < S; x++) if (t.r() < 0.7) t.over(x, y + (x % 9 < 4 ? 0 : 1), LIME[1], 0.3); }
  return t;
};
const BASALT = R('#1e1e23', '#27272d', '#303037', '#3a3a42', '#45454d', '#51515a', '#5f5f68');
P.basalt_side = (t) => {
  const r = t.r, id = new Int32Array(N).fill(-1), pieces = [];
  let x0 = r.int(0, 3);
  const widths = [7, 9, 8, 8];
  for (const wd of widths) {
    const breaks = [r.int(0, W), r.int(0, W)].sort((a, b) => a - b);
    for (let x = x0; x < x0 + wd - 1; x++) for (let y = 0; y < S; y++) {
      const seg = y < breaks[0] || y >= breaks[1] ? 0 : 1;
      const onBreak = y === breaks[0] || y === breaks[1];
      if (!onBreak) id[(y & W) * S + (x & W)] = pieces.length + seg;
    }
    pieces.push({ x0, y0: 0, w: wd, h: S }, { x0, y0: 0, w: wd, h: S });
    x0 += wd;
  }
  masonry(t, { id, pieces, n: pieces.length }, { ramp: BASALT, mortar: R('#0e0e11', '#151519', '#1c1c21'), tone: 0.25, bevel: 3, bump: 0.3, grain: 0.3, shade: 1.0 });
  return t;
};
P.basalt_top = (t) => {
  const L = cellsLayout(t.r, 3, 1.3, 0.45);
  masonry(t, L, { ramp: BASALT, mortar: R('#0e0e11', '#151519', '#1c1c21'), tone: 0.3, bevel: 2, bump: 0.3, grain: 0.35, shade: 0.9, pits: 10 });
  return t;
};
const SANDSTONE = R('#9c8253', '#ad935f', '#bea46c', '#ccb27a', '#d8bf87', '#e2ca95', '#ebd5a4', '#f2dfb3');
P.sandstone_side = (t) => {
  strata(t, SANDSTONE, { bands: 5, wave: 2.5, contrast: 0.35 });
  for (const y of [9, 23]) for (let x = 0; x < S; x++) { t.over(x, y, SANDSTONE[1], 0.55); t.over(x, y + 1, SANDSTONE[7], 0.25); }
  return t;
};
P.sandstone_top = (t) => grains(t, SANDSTONE.slice(2), { ripple: 0.45, pebbles: 2, stipple: 0.26 });
P.sandstone_bricks = (t) => {
  const L = courses([{ h: 16, w: [20, 12], off: 2 }, { h: 16, w: [12, 20], off: 10 }], 2, 2);
  const info = masonry(t, L, { ramp: SANDSTONE, mortar: R('#7e6a46', '#8e7a52', '#9c885e'), tone: 0.22, bevel: 2.5, bump: 0.2, grain: 0.25, chips: 0.5, pits: 10 });
  chisel(t, L, info.d, 0.9);
  return t;
};
P.obsidian = (t) => {
  const r = t.r, w = worley(r, 4, 0.9), sheen = fbm(r, 2, 3);
  const ramp = R('#07050c', '#0e0a16', '#161020', '#20172d', '#2c203c', '#3b2c50', '#55407a', '#8a72b8');
  const dirs = w.pts.map(() => [r() - 0.5, r() - 0.5]);
  const v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, p = w.pts[w.id[k]], dd = dirs[w.id[k]];
    let dx = x + 0.5 - p[0], dy = y + 0.5 - p[1];
    if (dx > S / 2) dx -= S; if (dx < -S / 2) dx += S; if (dy > S / 2) dy -= S; if (dy < -S / 2) dy += S;
    v[k] = 0.25 + (dx * dd[0] + dy * dd[1]) * 0.05 + sheen[k] * 0.25 + (w.f2[k] - w.f1[k] < 1 ? 0.35 : 0);
  }
  t.mapc(v, ramp, 0.35);
  for (let k = 0; k < 7; k++) { const x = r.int(0, W), y = r.int(0, W); t.pw(x, y, ramp[7]); t.over(x + 1, y, ramp[6], 0.5); }
  return t;
};
P.gravel = (t) => {
  const r = t.r;
  t.map(fbm(r, 8, 2), R('#26231f', '#2f2b27', '#38342f'), 0.6);
  const cols = [R('#5e5850', '#7a736a', '#958d82', '#aaa296', '#bdb5a8'), R('#4f4d4c', '#67645f', '#7f7b75', '#97928a', '#aca69c'),
    R('#6a5444', '#836a56', '#9a8068', '#ae947a'), R('#565a5e', '#6e7276', '#878a8d', '#9fa1a2')];
  for (const [x, y, s] of scatter(r, 64, 1)) dab(t, x, y, 1.3 + s * 1.5, cols[Math.floor(s * 97) % cols.length], { sq: 1.1 + s * 0.4 });
  return t;
};
P.sand = (t) => grains(t, R('#bba06c', '#c8ad78', '#d3b984', '#ddc390', '#e6cd9c', '#eed7a9'), { pebbles: 3, ripple: 0.35, stipple: 0.28, pebbleCols: ['#9a8a70', '#b0a088', '#c8b8a0', '#e8dcc8'] });
P.red_sand = (t) => grains(t, R('#86391a', '#984420', '#aa5027', '#ba5c2f', '#c76a39', '#d27946'), { pebbles: 3, ripple: 0.45, stipple: 0.28 });
const DIRT = R('#34221a', '#412b1f', '#4f3525', '#5d402d', '#6b4b35', '#7a573f', '#8a654a');
P.dirt = (t) => soil(t, DIRT, { pebbles: 6, roots: 1 });
P.coarse_dirt = (t) => {
  soil(t, R('#33231a', '#402c20', '#4d3727', '#5b422f', '#6a4e39', '#7a5b45'), { pebbles: 4 });
  const cols = R('#5e584e', '#787064', '#90887a', '#a69e90');
  for (const [x, y, s] of scatter(t.r, 18, 1)) dab(t, x, y, 0.9 + s * 0.9, cols, { sq: 1.2 });
  return t;
};
P.mud = (t) => { // wet earth: dark clods, puddled hollows holding a dull sheen, a glint on their far rims
  soil(t, R('#211913', '#291f18', '#32271e', '#3b2f25', '#45382d', '#504236'), { pebbles: 1, clods: 5 });
  const f = fbm(t.r, 3, 3);
  for (let k = 0; k < N; k++) {
    const x = k & W, y = k >> 5;
    if (f[k] < 0.62) continue;
    t.px(x, y, mixc(C('#2a2620'), C('#3e3a34'), clamp((f[k] - 0.62) * 4)));
    if (at(f, x + 1, y + 1) < 0.62) t.px(x, y, C('#5e5a52'));
    if (at(f, x - 1, y - 1) < 0.62) t.px(x, y, C('#1a1612'));
  }
  return t;
};
P.clay = (t) => {
  const ramp = R('#6c7282', '#787e8e', '#848a9a', '#9096a5', '#9ca2b0', '#a8aebb', '#b4bac6');
  rock(t, ramp, { cells: 4, lump: 0.5, shade: 0.7, cracks: 0, alb: 0.35, flecks: 0 });
  for (let k = 0; k < 3; k++) crack(t, ramp[1], ramp[6], 5);
  return t;
};
P.peat = (t) => {
  soil(t, R('#1d140e', '#251a12', '#2e2117', '#38291d', '#433224', '#4e3c2c'), { pebbles: 0, roots: 3 });
  for (let k = 0; k < 26; k++) { // fibres
    let x = t.r() * S, y = t.r() * S; const a = t.r() * Math.PI, c = mixc(C('#6a5236'), C('#8a7048'), t.r());
    for (let i = 0; i < 4; i++) { t.pw(x, y, c); x += Math.cos(a); y += Math.sin(a) * 0.5; }
  }
  return t;
};
P.ash = (t) => { // soft grey drifts, cinders and the odd ember still glowing
  grains(t, R('#3a383b', '#454346', '#504e51', '#5b595b', '#676566', '#737172', '#807e7e'), { ripple: 0.5, pebbles: 0, stipple: 0.3, waves: 3 });
  for (let i = 0; i < 10; i++) { const x = t.r.int(0, W), y = t.r.int(0, W), s = t.r(); t.pw(x, y, s < 0.3 ? C('#d8601c') : C('#2a2829')); if (s < 0.3) t.over(x + 1, y, C('#8a2a0c'), 0.6); else t.pw(x + 1, y + 1, C('#8a8686')); }
  return t;
};
P.cracked_earth = (t) => {
  const L = cellsLayout(t.r, 4, 1.1, 0.9);
  masonry(t, L, { ramp: R('#7d5e3b', '#8c6b44', '#9a784e', '#a88558', '#b59263', '#c19f70', '#ccac7e'), mortar: R('#2e1e10', '#3a2716', '#47321e'),
    tone: 0.25, bevel: 2, bump: 0.25, grain: 0.3, shade: 0.9, light: 1.4 });
  return t;
};
const SNOW = R('#a9bad0', '#bccbde', '#cdd9e9', '#dce6f2', '#e8eff8', '#f2f6fc', '#fafcff', '#ffffff');
P.snow_block = (t) => {
  const r = t.r, f = fbm(r, 2, 3), g = fbm(r, 5, 2);
  const h = combine(f, g, 0.8, 0.2);
  const lit = relief(h, { light: 3, shadow: 0.25, cavity: 0.5 });
  const v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.66 + (h[k] - 0.5) * 0.2 + lit[k] * 0.9;
  t.mapc(v, SNOW, 0.4);
  for (let k = 0; k < 6; k++) t.pw(r.int(0, W), r.int(0, W), WHITE);
  return t;
};
P.ice = (t) => { // translucent: clear blue depths, frosted veils, fracture planes catching the light, a few bubbles
  const r = t.r, f = fbm(r, 2, 3), veil = fbm(r, 4, 2);
  t.clearAll();
  const deep = C('#5f8fd2'), clear = C('#a8cdf4'), frost = C('#e4f2ff');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, g = clamp(f[k] * 0.8 + ((x + y) / (2 * S)) * 0.1);
    let c = mixc(deep, clear, g);
    c = mixc(c, frost, clamp((veil[k] - 0.55) * 1.6));
    t.px(x, y, c, Math.round(180 + clamp((veil[k] - 0.5) * 1.5) * 50));
  }
  for (let k = 0; k < 3; k++) { // fractures: straight bright planes with a darker side
    let x = r.int(0, W), y = r.int(0, W); const dx = r() < 0.5 ? 1 : -1, l = r.int(5, 9);
    for (let q = 0; q < l; q++) { t.pw(x, y, mixc(t.get(x, y), C('#f2f9ff'), 0.7), 228); t.pw(x - dx, y + 1, mixc(t.get(x - dx, y + 1), C('#6c98d2'), 0.5), 212); x += dx; if (r() < 0.45) y++; }
  }
  for (let k = 0; k < 6; k++) { const x = r.int(0, W), y = r.int(0, W); t.pw(x, y, WHITE, 240); t.pw(x + 1, y + 1, C('#7aa4dc'), 210); }
  return t;
};
P.packed_ice = (t) => {
  const ramp = R('#5578b2', '#6386c0', '#7194cc', '#80a3d8', '#90b2e2', '#a1c1ea', '#b4d0f2');
  const L = cellsLayout(t.r, 4, 0.9, 0.95);
  masonry(t, L, { ramp, mortar: R('#c4dcf6', '#d4e6fa', '#e4f0ff'), tone: 0.3, bevel: 3, bump: 0.2, grain: 0.35, shade: 0.6, jointLight: 0.1 });
  return t;
};
// grass seen from above: a sward of short blades in tufts, darker hollows between them
const GRASS = R('#244317', '#2c521b', '#356120', '#3f7126', '#4a812d', '#579135', '#65a03e', '#76af4a');
function sward(t, ramp, o = {}) {
  const r = t.r, n = ramp.length;
  const w = worley(r, 7, 0.95), patch = fbm(r, 3, 3);
  const v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.22 + patch[k] * 0.28 + clamp((w.f2[k] - w.f1[k]) / 4) * 0.18 + w.pts[w.id[k]][2] * 0.1;
  t.mapc(v, ramp, 0.45);
  const blades = scatter(r, o.blades ?? 150, 1).sort((a, b) => a[1] - b[1]);
  for (const [x, y, s] of blades) {
    const len = 2 + Math.floor(s * 2.6), lean = s < 0.33 ? -1 : s > 0.66 ? 1 : 0;
    const top = Math.min(n - 1, 4 + Math.floor(s * 4));
    t.over(x + 1, y + 1, ramp[0], 0.55);
    for (let i = 0; i < len; i++) t.pw(x + (i === len - 1 ? lean : 0), y - i, ramp[Math.max(2, top - (len - 1 - i))]);
  }
  if (o.flowers) for (let k = 0; k < o.flowers; k++) { const x = r.int(0, W), y = r.int(0, W), c = C(r.pick(o.flowerCols)); t.pw(x, y, c); t.pw(x, y - 1, mixc(c, WHITE, 0.4)); }
  return t;
}
P.grass_top = (t) => sward(t, GRASS);
// a dirt block's side under a fringe of grass that hangs over its top edge
function fringe(t, ramp, o = {}) {
  const r = t.r, n = ramp.length;
  const len = new Int32Array(S);
  const wob = vnoise(r, 8);
  for (let x = 0; x < S; x++) len[x] = (o.base ?? 4) + Math.round(wob[x] * 3) + (r() < 0.25 ? r.int(1, 3) : 0) + (r() < 0.08 ? r.int(2, 4) : 0);
  for (let x = 0; x < S; x++) {
    const L = len[x];
    for (let y = 0; y < L; y++) {
      const f = y / L;
      const top = y < 2;
      let i = top ? n - 2 - (y % 2) : Math.round((1 - f) * (n - 3)) + 1 + ((x * 7 + y * 3) % 3 === 0 ? 1 : 0);
      if (y === L - 1) i = 1;
      t.px(x, y, ramp[Math.max(0, Math.min(n - 1, i))]);
    }
    t.over(x, L, BLACK, 0.45); t.over(x, L + 1, BLACK, 0.18);
  }
  return t;
}
P.grass_side = (t) => { P.dirt(t); return fringe(t, GRASS); };
const DRYGRASS = R('#5d5326', '#6f652e', '#817637', '#938841', '#a4994b', '#b4a957', '#c3b864', '#d0c672');
P.dry_grass_top = (t) => sward(t, DRYGRASS);
P.dry_grass_side = (t) => { P.dirt(t); return fringe(t, DRYGRASS, { base: 3 }); };
P.podzol_top = (t) => {
  soil(t, R('#3a2612', '#463016', '#533a1b', '#604421', '#6e4f28', '#7c5b31'), { pebbles: 1 });
  const cols = R('#5a3c1a', '#7a5626', '#9a7234', '#b08a40', '#6a4a20');
  for (let k = 0; k < 34; k++) { // needles and leaf crumbs
    const x = t.r() * S, y = t.r() * S, a = t.r() * Math.PI, c = t.r.pick(cols);
    t.pw(x, y, c); t.pw(x + Math.cos(a), y + Math.sin(a), mul(c, 0.85)); t.pw(x + 2 * Math.cos(a), y + 2 * Math.sin(a), mul(c, 0.7));
  }
  return t;
};
P.podzol_side = (t) => { P.dirt(t); return fringe(t, R('#3e2810', '#4a3214', '#583c1a', '#684822', '#7a562a', '#8c6634', '#9a7440'), { base: 3 }); };
const MYC = R('#3e3442', '#4a3f50', '#574a5e', '#64576b', '#726479', '#827488', '#958898', '#aa9eac');
P.mycelium_top = (t) => {
  soil(t, MYC.slice(0, 6), { pebbles: 0, clods: 6 });
  for (let k = 0; k < 40; k++) { const x = t.r.int(0, W), y = t.r.int(0, W); t.pw(x, y, MYC[7]); if (t.r() < 0.5) t.pw(x + 1, y, MYC[6]); }
  for (let k = 0; k < 4; k++) { const x = t.r.int(0, W), y = t.r.int(0, W); t.pw(x, y, C('#d8ccdc')); t.pw(x, y - 1, C('#efe6f0')); }
  return t;
};
P.mycelium_side = (t) => { P.dirt(t); return fringe(t, MYC, { base: 3 }); };
P.path_top = (t) => {
  soil(t, R('#5f4a30', '#6d5637', '#7b623f', '#896e48', '#977b52', '#a5885d', '#b29669'), { pebbles: 7, pebbleCols: ['#7a7468', '#948c80', '#aaa294', '#c0b8a8'] });
  for (const y of [8, 21]) for (let x = 0; x < S; x++) { // wheel ruts worn into the earth
    const yy = y + Math.round(Math.sin(x * 0.4) * 0.6);
    t.over(x, yy, C('#4a3a26'), 0.4); t.over(x, yy + 1, C('#4a3a26'), 0.25); t.over(x, yy - 1, C('#c8b08a'), 0.15);
  }
  return t;
};
P.path_side = (t) => { P.dirt(t); for (let x = 0; x < S; x++) { const L = 2 + (x % 5 === 0 ? 1 : 0); for (let y = 0; y < L; y++) t.px(x, y, y === 0 ? C('#9a7d55') : C('#7d6240')); t.over(x, L, BLACK, 0.3); } return t; };
P.farmland_top = (t) => { // tilled furrows: lit ridges and damp dark troughs
  soil(t, R('#24180e', '#2e1f13', '#392718', '#44301e', '#503a25', '#5c442d', '#684e35'), { pebbles: 1, clods: 9 });
  for (let y = 0; y < S; y++) {
    const ph = (y % 8) / 8, f = ph < 0.15 ? 1.22 : ph < 0.5 ? 1.08 - (ph - 0.15) * 0.5 : 0.72 + (ph - 0.5) * 0.4;
    for (let x = 0; x < S; x++) t.mul(x, y, f);
  }
  for (let y = 7; y < S; y += 8) for (let x = 0; x < S; x++) { t.mul(x, y, 0.72); if ((x * 5 + y) % 7 === 0) t.over(x, y, C('#3a4a5a'), 0.2); }
  return t;
};
P.moss_block = (t) => {
  const r = t.r, w = worley(r, 6, 0.95), fine = vnoise(r, 16), f = fbm(r, 3, 2);
  const h = new Float32Array(N);
  for (let k = 0; k < N; k++) h[k] = Math.sqrt(clamp((w.f2[k] - w.f1[k]) / 3)) * 0.7 + fine[k] * 0.3;
  const lit = relief(h, { light: 1.8, shadow: 0.4, cavity: 1.2 });
  const v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.35 + f[k] * 0.25 + lit[k] * 0.8 + w.pts[w.id[k]][2] * 0.12;
  t.mapc(v, MOSS, 0.4);
  for (const [x, y] of scatter(r, 22)) { t.pw(x, y, MOSS[6]); t.pw(x + 1, y + 1, MOSS[2]); }
  return t;
};
P.crystal = (t) => { // shards rising from the bottom: a lit left facet, a dark right facet, a bright ridge
  t.clearAll();
  const r = t.r, ramp = R('#2c1f63', '#40308a', '#5844ad', '#735fca', '#927fe0', '#b4a5f0', '#d9cffb', '#f6f2ff');
  const shards = [];
  for (let k = 0; k < 7; k++) shards.push({ bx: 3 + r() * 26, w: 1.8 + r() * 2.6, h: 9 + r() * 21, lean: (r() - 0.5) * 0.5 });
  shards.sort((a, b) => b.h - a.h);
  for (const s of shards) {
    for (let i = 0; i < s.h; i++) {
      const y = W - i, f = i / s.h, half = s.w * (f < 0.75 ? 1 : (1 - f) / 0.25), cx = s.bx + s.lean * i;
      for (let dx = -Math.ceil(half); dx <= Math.ceil(half); dx++) {
        if (Math.abs(dx) > half + 0.3) continue;
        const side = dx < 0 ? 0.62 : dx > 0 ? 0.32 : 0.95;
        const v = clamp(side * 0.75 + f * 0.25 + (dx === 0 ? 0.1 : 0));
        t.px(cx + dx, y, ramp[Math.round(v * 7)], 245);
      }
    }
    t.px(s.bx + s.lean * (s.h - 1), W - s.h + 1, ramp[7], 255);
  }
  return t;
};
P.slag = (t) => {
  rock(t, R('#1b1614', '#241d1a', '#2e2521', '#392e29', '#453832', '#52433c', '#614f46'), { cells: 5, lump: 0.9, shade: 1, cracks: 0, alb: 0.5 });
  for (const [x, y, s] of scatter(t.r, 16)) { t.disc(x, y, 0.7 + s * 0.8, C('#120e0c')); t.pw(x + 1, y + 1, C('#6e5a4e')); } // gas bubbles
  for (let k = 0; k < 5; k++) { const x = t.r.int(0, W), y = t.r.int(0, W); t.pw(x, y, C('#9a4a1c')); t.over(x, y + 1, C('#c8641e'), 0.5); }
  return t;
};
const BONE = R('#a49c80', '#b6ae92', '#c7c0a4', '#d6cfb4', '#e2dcc3', '#ece7d1', '#f5f1e0');
P.bone_side = (t) => {
  const r = t.r, g = fbm(r, 2, 3, 0.5, 0.4, 2.5), fine = vnoise(r, 16, 0.5, 2);
  const v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const k = y * S + x; v[k] = 0.55 + (g[k] - 0.5) * 0.4 + (fine[k] - 0.5) * 0.2 + Math.sin(x * 0.9 + g[k] * 5) * 0.06; }
  t.mapc(v, BONE, 0.4);
  for (const x of [5, 15, 26]) for (let y = 0; y < S; y++) { t.over(x, y, BONE[1], 0.6); t.over(x + 1, y, BONE[6], 0.4); }
  return t;
};
P.bone_top = (t) => { // a cut bone: compact rim round spongy marrow full of pores
  const r = t.r, f = fbm(r, 4, 2), w = worley(r, 8, 0.9);
  t.mapc(f.map((v) => 0.5 + v * 0.3), BONE, 0.4);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16);
    if (d < 8) { const e = w.f1[k]; t.px(x, y, e < 1.2 ? C('#8e8466') : BONE[Math.min(6, 1 + Math.round(e))]); }
    else if (d < 9.2) t.px(x, y, BONE[2]);
    else if (d < 10) t.px(x, y, BONE[6]);
  }
  t.bevel(0, 0, W, W, 1.08, 0.86);
  return t;
};
P.lava = (t) => {
  const r = t.r, f = fbm(r, 3, 4, 0.55), w = worley(r, 4, 0.85);
  const hot = R('#7a1804', '#b02e06', '#e2560c', '#ff8a1e', '#ffbe3e', '#fff0a6');
  const crust = R('#1c0905', '#2c0f07', '#3e170a', '#52200e');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, e = w.f2[k] - w.f1[k];
    if (e > 2.4 && f[k] < 0.62) { // a cooling crust plate, glowing faintly at its rim
      const v = clamp(0.2 + w.pts[w.id[k]][2] * 0.5 + (e < 3.4 ? -0.2 : 0) + (f[k] - 0.4) * 0.6);
      t.px(x, y, crust[Math.round(v * 3)]);
      if (e < 3.2) t.over(x, y, hot[1], 0.5);
    } else {
      const v = clamp(0.35 + (1 - Math.min(1, e / 2.4)) * 0.45 + f[k] * 0.3);
      t.px(x, y, mixc(hot[Math.floor(v * 4.99)], hot[Math.min(5, Math.floor(v * 4.99) + 1)], (v * 4.99) % 1));
    }
  }
  return t;
};
P.water = (t) => { // deep water: rolling swells with lit crests and dark troughs, a few glints (scrolled by the shader)
  const r = t.r, warp = fbm(r, 2, 3, 0.55), f = fbm(r, 3, 3);
  t.clearAll();
  const ramp = R('#173e86', '#1d4a96', '#2558a6', '#2f66b4', '#3d76c2', '#5088cf', '#6a9edc', '#9cc4ee');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x;
    const wave = Math.sin(((y + warp[k] * 9 + Math.sin((x / S) * Math.PI * 4) * 1.5) / S) * Math.PI * 2 * 4);
    const v = clamp(0.38 + wave * 0.18 + (f[k] - 0.5) * 0.35);
    t.px(x, y, ramp[Math.max(0, Math.min(7, Math.round(v * 7 + dith(x, y) * 0.5)))], 178);
    if (wave > 0.93 && f[k] > 0.45) t.px(x, y, ramp[7], 200);
  }
  for (let k = 0; k < 5; k++) { const x = r.int(0, W), y = r.int(0, W); t.pw(x, y, C('#d8ecff'), 215); t.pw(x + 1, y, ramp[6], 200); }
  return t;
};
// an ore: the host stone with clusters of crystals or metal flecks (a dark seat, the mineral, a bright facet)
P.ore = (t, p) => {
  P.stone(t);
  const r = t.r, c = C(p || '#cccccc'), L = lum(c);
  const ramp = L < 60 ? R('#08080a', '#141418', '#24242a', '#3a3a42', '#6a6e7a') : rampOf(c, 5, 0.9);
  const glint = L < 60 ? C('#a8b0c0') : mixc(c, WHITE, 0.7);
  for (const [cx, cy] of scatter(r, 5, 0.8)) {
    const n = 3 + r.int(0, 3);
    for (let j = 0; j < n; j++) {
      const x = Math.round(cx + (r() - 0.5) * 7), y = Math.round(cy + (r() - 0.5) * 7), big = r() < 0.5;
      t.pw(x - 1, y, mul(STONE[0], 0.85)); t.pw(x, y - 1, mul(STONE[1], 0.9)); t.pw(x + 1, y + 1, mul(STONE[0], 0.8));
      t.pw(x, y, ramp[3]); t.pw(x + 1, y, ramp[2]); t.pw(x, y + 1, ramp[1]);
      if (big) { t.pw(x + 1, y + 1, ramp[1]); t.pw(x + 2, y + 1, ramp[0]); t.pw(x + 1, y + 2, ramp[0]); }
      t.pw(x, y, j === 0 ? glint : ramp[4]);
    }
  }
  return t;
};

// ================================================================================================ wood and plants
// [planks base, bark base] per wood
const WOOD = {
  oak: ['#a57c4a', '#5a4533'], birch: ['#d4c28c', '#e4e0d4'], pine: ['#80593a', '#3d2d20'], jungle: ['#aa7049', '#5a4428'],
  acacia: ['#bb623a', '#6b635b'], dark: ['#523823', '#2e2217'], dead: ['#8c7d6b', '#5c5249'], redwood: ['#a0503a', '#6c3424'],
  cherry: ['#c78070', '#4a2c2c'], palm: ['#bd9f6c', '#8a7656'], maple: ['#b67c4d', '#5a4436'],
};
const plankRamp = (p) => rampOf((WOOD[p] || WOOD.oak)[0], 7, 0.95);
// Floor boards: boards ph pixels wide run along x, each in two lengths with its own tone; grain lines wave along
// the board and swirl round knots; the gap under each board is in shadow, its upper arris catches the light; butt
// joints between lengths, nail heads beside them.  o.vertical turns the boards upright.
function planks(t, ramp, o = {}) {
  const r = t.r, ph = o.ph ?? 8, n = Math.max(1, Math.round(S / ph)), nr = ramp.length;
  const warp = fbm(r, 2, 3, 0.5, 0.5, 2), fine = vnoise(r, 16, 2, 0.5), streak = fbm(r, 4, 2, 0.5, 0.25, 4);
  const idx = new Uint8Array(N), extras = [];
  for (let p = 0; p < n; p++) {
    const y0 = p * ph, period = 2.6 + r() * 1.6, phase = r() * 6.28;
    const j1 = (p * 11 + r.int(0, 31)) & W, two = r() < 0.55, j2 = two ? (j1 + 13 + r.int(0, 6)) & W : j1;
    const toneA = (r() - 0.5) * (o.tone ?? 0.3), toneB = (r() - 0.5) * (o.tone ?? 0.3);
    const knots = [];
    if (r() < (o.knots ?? 0.45)) knots.push([r() * S, y0 + 2.5 + r() * Math.max(0.5, ph - 5), 0.9 + r() * 0.8]);
    for (let yy = 0; yy < ph; yy++) for (let x = 0; x < S; x++) {
      const y = y0 + yy, k = (y & W) * S + x;
      const inA = !two || ((x - j1) & W) < ((j2 - j1) & W);
      let u = yy + (warp[k] - 0.5) * 5 + Math.sin((x / S) * Math.PI * 2 + phase) * 0.8;
      for (const [kx, ky, ks] of knots) {
        let dx = x - kx; if (dx > S / 2) dx -= S; if (dx < -S / 2) dx += S;
        const dy = y - ky, dd = Math.hypot(dx * 0.42, dy);
        if (dd < 4.5) u += (dy >= 0 ? 1 : -1) * (4.5 - dd) * 0.55 * ks;
      }
      const s = Math.sin((u / period) * Math.PI * 2 + phase);
      let v = 0.56 + (inA ? toneA : toneB) - (s > 0.55 ? 0.2 : s > 0.1 ? 0.08 : 0) + (fine[k] - 0.5) * 0.1 + (streak[k] - 0.5) * 0.12;
      if (yy === 0) v += 0.16;
      if (yy === 1) v += 0.05;
      if (yy === ph - 2) v -= 0.08;
      if (yy === ph - 1) v = 0.02;
      if (x === j1 || x === j2) v = Math.min(v, 0.08);
      else if (x === ((j1 + 1) & W) || x === ((j2 + 1) & W)) v += 0.12;
      else if (x === ((j1 - 1) & W) || x === ((j2 - 1) & W)) v -= 0.08;
      idx[k] = Math.max(0, Math.min(nr - 1, Math.round(clamp(v) * (nr - 1) + dith(x, y) * 0.35)));
    }
    for (const [kx, ky, ks] of knots) extras.push(['knot', kx, ky, ks]);
    if (o.nails) for (const jx of two ? [j1, j2] : [j1]) { extras.push(['nail', (jx - 2) & W, y0 + 2]); extras.push(['nail', (jx + 3) & W, y0 + ph - 3]); }
  }
  const put = (x, y, c) => (o.vertical ? t.pw(y, x, c) : t.pw(x, y, c));
  for (let k = 0; k < N; k++) put(k & W, k >> 5, ramp[idx[k]]);
  for (const e of extras) {
    if (e[0] === 'knot') {
      const [, kx, ky, ks] = e;
      for (let dy = -2; dy <= 2; dy++) for (let dx = -3; dx <= 3; dx++) {
        const dd = Math.hypot(dx / (1.6 * ks + 0.4), dy / (1.0 * ks + 0.3));
        if (dd <= 1) put(Math.round(kx + dx), Math.round(ky + dy), ramp[dd < 0.45 ? 0 : dd < 0.8 ? 1 : 2]);
      }
      put(Math.round(kx) - 1, Math.round(ky) - 1, ramp[3]);
    } else { put(e[1], e[2], ramp[0]); put(e[1] - 1, e[2] - 1, ramp[nr - 1]); }
  }
  return t;
}
P.planks = (t, p) => planks(t, plankRamp(p), { nails: p === 'pine' || p === 'dark' || p === 'dead' || p === 'palm', knots: p === 'birch' ? 0.25 : p === 'dark' ? 0.6 : 0.45 });
// bark: vertical plates parted by deep furrows (Worley cells stretched up the trunk), lit from the left, lichen
function bark(t, ramp, o = {}) {
  const r = t.r, n = ramp.length;
  const w = worley(r, o.cols ?? 5, 0.9, 1, o.stretch ?? 0.3, o.rows ?? 3);
  const fine = vnoise(r, 16, 2, 0.5), mid = fbm(r, 4, 2, 0.5, 2, 0.5);
  const h = new Float32Array(N), v = new Float32Array(N);
  for (let k = 0; k < N; k++) {
    const e = clamp((w.f2[k] - w.f1[k]) / (o.furrow ?? 3.2));
    h[k] = Math.sqrt(e) * 0.8 + fine[k] * 0.15 + mid[k] * 0.1;
  }
  const lit = relief(h, { light: 1.6, shadow: 0.5, cavity: 1.2, len: 2 });
  for (let k = 0; k < N; k++) v[k] = 0.3 + h[k] * 0.35 + w.pts[w.id[k]][2] * 0.12 + lit[k] * 0.75 + (mid[k] - 0.5) * 0.15;
  t.mapc(v, ramp, 0.4);
  for (let k = 0; k < (o.checks ?? 4); k++) { // a horizontal check across a plate
    const x = r.int(0, W), y = r.int(0, W);
    for (let i = 0; i < 3; i++) { t.pw(x + i, y, ramp[0]); t.over(x + i, y + 1, ramp[n - 1], 0.3); }
  }
  if (o.lichen) {
    const lc = R(...o.lichen);
    for (const [x, y] of scatter(r, 4, 1)) for (let j = 0; j < 7; j++) t.pw(x + r.int(-2, 2), y + r.int(-2, 2), lc[r.int(0, lc.length - 1)]);
  }
  return t;
}
P.log_side = (t, p) => {
  const w = WOOD[p] || WOOD.oak, r = t.r;
  if (p === 'birch') { // chalk-white bark ringed with dark lenticels, black scars where branches fell, a curl of peel
    const ramp = R('#9a958a', '#b5b0a5', '#cdc9be', '#dedbd2', '#ebe8e0', '#f5f3ee');
    const f = fbm(r, 2, 3, 0.5, 2, 0.5), v = new Float32Array(N);
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) v[y * S + x] = 0.62 + (f[y * S + x] - 0.5) * 0.4 + Math.sin(y * 0.7 + f[y * S + x] * 4) * 0.05;
    t.mapc(v, ramp, 0.4);
    for (let k = 0; k < 16; k++) {
      const x = r.int(0, W), y = r.int(0, W), l = r.int(2, 6), c = k % 4 === 0 ? C('#1e1c1a') : C('#4a4640');
      for (let i = 0; i < l; i++) t.pw(x + i, y, c);
      if (l > 3) t.over(x + 1, y + 1, ramp[5], 0.6);
    }
    for (let k = 0; k < 2; k++) { // branch scars: a dark chevron
      const x = r.int(0, W), y = r.int(0, W);
      for (let i = -3; i <= 3; i++) { t.pw(x + i, y + Math.abs(i) * 0.5, C('#1a1816')); t.pw(x + i, y + 1 + Math.abs(i) * 0.5, C('#3a3632')); }
    }
    return t;
  }
  if (p === 'palm') { // overlapping leaf bases in diagonal rows
    const ramp = rampOf(w[1], 7, 0.9);
    const L = courses([{ h: 6, w: [8, 8, 8, 8], off: 0 }, { h: 6, w: [8, 8, 8, 8], off: 4 }, { h: 5, w: [8, 8, 8, 8], off: 0 }, { h: 5, w: [8, 8, 8, 8], off: 4 }, { h: 5, w: [8, 8, 8, 8], off: 0 }, { h: 5, w: [8, 8, 8, 8], off: 4 }], 1, 1);
    masonry(t, L, { ramp, mortar: rampOf(w[1], 3, 1.2).slice(0, 3), tone: 0.3, bevel: 2.5, bump: 0.3, grain: 0.35, shade: 1, chips: 0.8, chipSize: 2 });
    return t;
  }
  return bark(t, rampOf(w[1], 7, p === 'birch' ? 0.5 : 1), {
    stretch: p === 'redwood' ? 0.22 : p === 'acacia' ? 0.45 : 0.3, cols: p === 'redwood' ? 4 : p === 'dark' ? 6 : 5, furrow: p === 'cherry' ? 2.2 : 3.2,
    lichen: p === 'oak' || p === 'dark' || p === 'dead' ? ['#5f6e42', '#76875a', '#8d9d70'] : null, checks: p === 'cherry' ? 9 : 3,
  });
};
// a sawn log end: wobbly growth rings, darker heartwood, a pith, radial checks, saw marks, the bark rim
P.log_top = (t, p) => {
  const w = WOOD[p] || WOOD.oak, r = t.r;
  const wood = rampOf(w[0], 7, 0.85), barkR = rampOf(w[1], 5, 0.9);
  const wob = fbm(r, 3, 2), saw = fbm(r, 2, 2, 0.5, 4, 0.5);
  const cx = 16 + (r() - 0.5) * 1.5, cy = 16 + (r() - 0.5) * 1.5;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, d = Math.hypot(x + 0.5 - cx, y + 0.5 - cy);
    if (d > 13.4) { // bark: rough plates, darker toward the edge
      const v = clamp(0.5 - (d - 13.4) * 0.1 + (saw[(k * 7) & (N - 1)] - 0.5) * 0.6 + (wob[k] - 0.5) * 0.5 + (Math.sin(Math.atan2(y - cy, x - cx) * 9 + wob[k] * 3) > 0.6 ? -0.25 : 0));
      t.px(x, y, barkR[Math.round(v * 4)]); continue;
    }
    if (d > 12.6) { t.px(x, y, barkR[0]); continue; }
    const ringPos = d + (wob[k] - 0.5) * 2.4;
    const ring = Math.sin(ringPos * 1.45) * 0.5 + 0.5;
    const heart = d < 7.5 ? -0.12 : d > 11 ? 0.1 : 0;
    const v = 0.5 + (ring > 0.8 ? -0.22 : ring > 0.55 ? -0.06 : 0.04) + heart + (saw[k] - 0.5) * 0.18 + (1 - d / 13) * 0.05;
    t.px(x, y, wood[Math.max(0, Math.min(6, Math.round(clamp(v) * 6 + dith(x, y) * 0.3)))]);
  }
  t.disc(cx, cy, 1.1, wood[1]); t.px(cx, cy, wood[0]);
  for (let k = 0; k < 2; k++) { // radial checks
    const a = r() * Math.PI * 2, l0 = 2 + r() * 3, l1 = 8 + r() * 4;
    for (let s = l0; s < l1; s += 0.7) { t.px(cx + Math.cos(a) * s, cy + Math.sin(a) * s, wood[0]); t.px(cx + Math.cos(a) * s + 1, cy + Math.sin(a) * s + 1, wood[5]); }
  }
  return t;
};
const LEAF = {
  oak: '#3d7a2a', birch: '#5c8f34', pine: '#2c5c36', jungle: '#2c8a24', acacia: '#6b8c27', dark: '#24501b', blossom: '#efa8c6',
  autumn: '#c4642a', maple: '#a8352a', golden: '#c9922e', spruce: '#285444', willow: '#6a9a3c', redwood: '#336230', palm: '#3e8a2c',
};
// Foliage: a dark tangle in the back, then clusters of leaves lit on their upper left (each leaf its own small
// shape, each cluster shaded as a dome and casting a soft shadow down-right), and gaps punched through for the cutout.
//  o.shape: 'round' | 'needle' | 'long' | 'small' | 'big', o.holes, o.clusters, o.per
function foliage(t, ramp, o = {}) {
  t.clearAll();
  const r = t.r, n = ramp.length;
  const dens = fbm(r, 4, 3), holes = o.holes ?? 0.2;
  for (let k = 0; k < N; k++) if (dens[k] > holes) t.pw(k & W, k >> 5, ramp[dens[k] > 0.7 ? 1 : 0]);
  const shape = o.shape || 'round';
  const clusters = scatter(r, o.clusters ?? 16, 1);
  clusters.sort((a, b) => a[2] - b[2]);
  for (const [cx, cy, depth] of clusters) {
    const R0 = o.radius ?? 4.5, per = o.per ?? 9;
    const leaves = [];
    for (let i = 0; i < per; i++) { const a = r() * Math.PI * 2, d = Math.sqrt(r()) * R0; leaves.push([cx + Math.cos(a) * d, cy + Math.sin(a) * d * 0.85, r() * Math.PI]); }
    leaves.sort((p, q) => p[1] - q[1]);
    for (const [lx, ly, ang] of leaves) {
      const dx0 = (lx - cx) / R0, dy0 = (ly - cy) / R0;
      const tone = clamp(0.3 + depth * 0.35 + (-dx0 - dy0) * 0.22);
      drawLeaf(t, lx, ly, ang, shape, ramp, tone, o);
    }
  }
  // gaps where light shows through: the thinnest part of the foliage (a share of it set by o.gaps), plus a few single
  // pixels; the leaves round a gap's top and left edges darken (the canopy's depth seen through it)
  const sorted = Array.from(dens).sort((a, b) => a - b), cut = sorted[Math.floor(N * (o.gaps ?? 0.13))];
  const hole = new Uint8Array(N);
  for (let k = 0; k < N; k++) if (dens[k] < cut || r() < 0.025) hole[k] = 1;
  for (let k = 0; k < N; k++) {
    if (!hole[k]) continue;
    const x = k & W, y = k >> 5;
    if (!hole[((y - 1) & W) * S + x]) t.mul(x, y - 1, 0.72);
    if (!hole[y * S + ((x - 1) & W)]) t.mul(x - 1, y, 0.8);
  }
  for (let k = 0; k < N; k++) if (hole[k]) t.setA(k & W, k >> 5, 0);
  if (o.fruit) for (const [x, y] of scatter(r, o.fruitN ?? 6, 1)) {
    const c = C(o.fruit);
    t.pw(x, y, c); t.pw(x + 1, y, mul(c, 0.78)); t.pw(x, y + 1, mul(c, 0.7)); t.pw(x + 1, y + 1, mul(c, 0.58)); t.pw(x, y - 1, mixc(c, WHITE, 0.25)); t.pw(x, y, mixc(c, WHITE, 0.45));
  }
  if (o.blooms) for (const [x, y] of scatter(r, o.blooms, 1)) {
    const c = C(o.bloomCol || '#fff0f6');
    t.pw(x, y, c); t.pw(x + 1, y, mul(c, 0.92)); t.pw(x, y + 1, mul(c, 0.9)); t.pw(x - 1, y, mul(c, 0.96)); t.pw(x, y - 1, c); t.pw(x, y, C(o.bloomEye || '#f0c060'));
  }
  return t;
}
function drawLeaf(t, x, y, ang, shape, ramp, tone, o) {
  const n = ramp.length;
  const len = shape === 'needle' ? 3.2 : shape === 'long' ? 3.4 : shape === 'small' ? 1.5 : shape === 'big' ? 2.8 : 2.1;
  const wid = shape === 'needle' ? 0.55 : shape === 'long' ? 0.9 : shape === 'small' ? 1.1 : shape === 'big' ? 1.9 : 1.35;
  const ca = Math.cos(ang), sa = Math.sin(ang), ext = Math.ceil(len) + 1;
  // shadow first, down and right of the leaf
  for (let dy = -ext; dy <= ext; dy++) for (let dx = -ext; dx <= ext; dx++) {
    const u = dx * ca + dy * sa, v = -dx * sa + dy * ca;
    if ((u / len) ** 2 + (v / wid) ** 2 <= 1) t.over(x + dx + 1, y + dy + 1, ramp[0], 0.45);
  }
  for (let dy = -ext; dy <= ext; dy++) for (let dx = -ext; dx <= ext; dx++) {
    const u = dx * ca + dy * sa, v = -dx * sa + dy * ca, e = (u / len) ** 2 + (v / wid) ** 2;
    if (e > 1) continue;
    let val = tone + (1 - e) * 0.18 + (-dx - dy) * 0.05;
    if (Math.abs(v) < 0.35 && shape !== 'needle' && shape !== 'small') val += 0.06;   // the midrib catches the light
    t.pw(x + dx, y + dy, ramp[Math.max(1, Math.min(n - 1, Math.round(clamp(val) * (n - 1))))]);
  }
}
P.leaves = (t, p) => {
  const base = LEAF[p] || LEAF.oak;
  const ramp = rampOf(base, 7, 1.05);
  if (p === 'pine' || p === 'spruce' || p === 'redwood') return foliage(t, ramp, { shape: 'needle', clusters: 22, per: 12, radius: 4, holes: 0.16 });
  if (p === 'blossom') return foliage(t, ramp, { shape: 'small', clusters: 18, per: 10, holes: 0.18, blooms: 12, bloomCol: '#fff4f8', bloomEye: '#f6c8d8' });
  if (p === 'palm' || p === 'willow') return foliage(t, ramp, { shape: 'long', clusters: 18, per: 9, holes: 0.22 });
  if (p === 'jungle') return foliage(t, ramp, { shape: 'big', clusters: 13, per: 7, radius: 5, holes: 0.16 });
  if (p === 'birch' || p === 'acacia') return foliage(t, ramp, { shape: 'small', clusters: 18, per: 11, holes: 0.22 });
  if (p === 'maple' || p === 'autumn' || p === 'golden') {
    foliage(t, ramp, { shape: 'round', clusters: 16, per: 9, holes: 0.2 });
    const accent = p === 'maple' ? R('#e8661e', '#f08a34') : p === 'golden' ? R('#f2d24a', '#fae27a') : R('#b8401c', '#d8602a');
    for (const [x, y] of scatter(t.r, 14, 1)) if (t.a(x, y)) { t.pw(x, y, accent[1]); t.pw(x + 1, y, accent[0]); }
    return t;
  }
  return foliage(t, ramp, { shape: 'round', clusters: 16, per: 9, holes: 0.2 });
};
// cross plants: blades rooted on the bottom edge, curving as they rise, darker at the root, lit along one side
const GRASS_X = R('#203f15', '#294d1a', '#335d1f', '#3e6d25', '#4a7e2c', '#588f34', '#679f3e', '#79af4b');
function blades(t, ramp, o = {}) {
  t.clearAll();
  const r = t.r, n = ramp.length, cnt = o.n ?? 14;
  const list = [];
  for (let k = 0; k < cnt; k++) list.push({ x: 2 + ((k + r()) / cnt) * 28, h: (o.minH ?? 12) + r() * ((o.maxH ?? 30) - (o.minH ?? 12)), lean: (r() - 0.5) * (o.lean ?? 1), w: r() < (o.wide ?? 0.45) ? 2 : 1, z: r() });
  list.sort((a, b) => a.z - b.z);
  for (const b of list) {
    let x = b.x, lean = b.lean;
    for (let i = 0; i < b.h; i++) {
      const y = W - i, f = i / b.h;
      lean *= 1.03; x += lean * 0.28 * (0.3 + f);
      const v = clamp(0.18 + f * 0.62 + b.z * 0.18);
      const c = ramp[Math.max(0, Math.min(n - 1, Math.round(v * (n - 1))))];
      t.px(x, y, c);
      if (b.w > 1 && f < 0.7) t.px(x + (lean > 0 ? -1 : 1), y, ramp[Math.max(0, Math.round(v * (n - 1)) - 2)]);
    }
  }
  return t;
}
P.tall_grass = (t) => blades(t, GRASS_X, { n: 17, minH: 11, maxH: 31 });
P.grass_tip = (t) => {
  blades(t, GRASS_X, { n: 12, minH: 6, maxH: 22, lean: 1.2 });
  for (let k = 0; k < 4; k++) { const x = t.r.int(5, 26), y = t.r.int(10, 20); t.px(x, y, C('#c9c068')); t.px(x, y - 1, C('#e4dc86')); t.px(x + 1, y, C('#a8a050')); }
  return t;
};
P.fern = (t) => { // fronds arching up and out from the crown, pinnae paired along each, the back fronds darker
  t.clearAll();
  const r = t.r, ramp = R('#1d4417', '#26541d', '#2f6523', '#3a772b', '#478a34', '#56a03e', '#68b34c');
  const fronds = [-1.15, -0.65, -0.2, 0.22, 0.7, 1.12].map((a) => a + (r() - 0.5) * 0.2);
  fronds.sort((a, b) => Math.abs(b) - Math.abs(a));
  for (const ang of fronds) {
    const len = 20 + r() * 8 - Math.abs(ang) * 4, back = Math.abs(ang) > 0.9;
    for (let i = 0; i < len; i++) {
      const f = i / len, droop = f * f * (4 + Math.abs(ang) * 6);
      const x = 16 + Math.sin(ang) * i * 0.85 + Math.sign(ang) * droop * 0.5, y = W - Math.cos(ang) * i * 1.05 + droop;
      t.px(x, y, ramp[back ? 1 : 2]);
      if (i % 2 === 0 && i > 2) {
        const l = Math.max(1, Math.round((1 - f) * 4 + 0.4));
        for (let j = 1; j <= l; j++) {
          t.px(x - j * Math.cos(ang) * 0.9, y - j * 0.5 - j * Math.sin(ang) * 0.35, ramp[(back ? 2 : 4) + (j === 1 ? 1 : 0)]);
          t.px(x + j * Math.cos(ang) * 0.9, y - j * 0.5 + j * Math.sin(ang) * 0.35, ramp[back ? 1 : 3]);
        }
      }
    }
  }
  return t;
};
P.dead_bush = (t) => {
  t.clearAll();
  const r = t.r, c = C('#80603a'), d = C('#5a4126'), hl = C('#a2814e');
  const branch = (x, y, a, l, depth) => {
    for (let i = 0; i < l; i++) { t.px(x, y, i < l / 2 ? d : c); if (i % 3 === 1) t.px(x - 1, y, hl); x += Math.sin(a); y -= Math.cos(a); }
    if (depth > 0) { branch(x, y, a - 0.55 - r() * 0.2, l * 0.68, depth - 1); branch(x, y, a + 0.45 + r() * 0.2, l * 0.62, depth - 1); }
  };
  branch(15, 31, -0.15, 8, 3); branch(17, 31, 0.5, 6, 2);
  return t;
};
// a flower: its petals are near white so the mesher can paint them in the flower's own colour (its genome)
P.flower = (t) => {
  t.clearAll();
  const stem = R('#285a1e', '#346e26', '#42822e', '#52963a');
  t.line(16, 31, 15, 14, stem[1]); t.line(17, 31, 16, 16, stem[2]);
  for (const [ly, dir] of [[24, -1], [20, 1]]) { // two leaves curving up from the stem
    for (let i = 0; i < 6; i++) { const x = 16 + dir * (i + 0.5), y = ly + 1 - i * 0.4 - (i > 3 ? 0.6 : 0); t.px(x, y, stem[i < 3 ? 2 : 3]); t.px(x, y + 1, stem[1]); }
  }
  const cx = 15.5, cy = 9.5;
  for (let k = 0; k < 6; k++) { // petals: lit on the upper left, never below the paint threshold
    const a = (k / 6) * Math.PI * 2 + 0.3;
    const px0 = cx + Math.cos(a) * 3.7, py0 = cy + Math.sin(a) * 3.4;
    for (let y = Math.floor(py0 - 3); y <= py0 + 3; y++) for (let x = Math.floor(px0 - 3); x <= px0 + 3; x++) {
      const dx = (x + 0.5 - px0) / 2.5, dy = (y + 0.5 - py0) / 2.3;
      if (dx * dx + dy * dy > 1) continue;
      const v = 222 + Math.round((-dx - dy) * 14 + (1 - dx * dx - dy * dy) * 10);
      t.px(x, y, [v, v, v - 4]);
    }
  }
  for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2 + 0.3 + Math.PI / 6; t.px(cx + Math.cos(a) * 2.2, cy + Math.sin(a) * 2.1, [150, 132, 120]); } // creases between petals
  t.disc(cx, cy, 1.9, C('#c88a2a')); t.disc(cx - 0.4, cy - 0.4, 1.1, C('#f2c64a')); t.px(cx - 1, cy - 1, C('#fff0a0'));
  return t;
};
function capMushroom(t, cap, spots, o = {}) {
  t.clearAll();
  const stem = R('#b8ac98', '#d4cab6', '#e8e0d0', '#f6f0e4');
  for (let y = o.stemTop ?? 18; y < S; y++) for (let x = 13; x <= 18; x++) t.px(x, y, stem[x === 13 ? 3 : x >= 17 ? 0 : x === 16 ? 1 : 2]);
  const cy = o.cy ?? 15, rx = o.rx ?? 10, ry = o.ry ?? 6;
  for (let y = Math.floor(cy - ry); y <= cy + 2; y++) for (let x = Math.floor(16 - rx - 1); x <= 16 + rx; x++) {
    const dx = (x + 0.5 - 16) / rx, dy = (y + 0.5 - cy) / ry;
    if (dx * dx + dy * dy > 1 || y > cy + 1.5) continue;
    const v = clamp(0.55 + (-dx * 0.35 - dy * 0.45) + (1 - dx * dx - dy * dy) * 0.1);
    t.px(x, y, cap[Math.round(v * (cap.length - 1))]);
  }
  t.hline(Math.round(16 - rx + 1), Math.round(16 + rx - 1), Math.round(cy + 1.5), mul(cap[0], 0.7));       // the gills' shadow under the rim
  t.hline(Math.round(16 - rx + 3), Math.round(16 + rx - 3), Math.round(cy + 2.5), C('#8a7a68'));
  if (spots) for (const [sx, sy, sr] of spots) { t.disc(sx, sy, sr, C('#f4efe6')); t.px(sx - 0.5, sy - 0.5, WHITE); }
  return t;
}
P.mushroom_red = (t) => capMushroom(t, R('#6e0e10', '#8e1616', '#b01e1e', '#cc2c28', '#e0463a', '#ee6a54'), [[10, 13, 1.3], [16.5, 10.5, 1.5], [21.5, 14, 1.2], [13.5, 16, 0.9], [19, 15.5, 0.8]]);
P.mushroom_brown = (t) => capMushroom(t, R('#4a3020', '#5e3e2a', '#745036', '#8a6444', '#a07a56', '#b48e68'), null, { cy: 18, ry: 4.2, rx: 10.5, stemTop: 20 });
P.glow_mushroom = (t) => {
  t.clearAll();
  const cap = R('#0e6a80', '#16889c', '#24a8b8', '#3ccad6', '#74e6ee', '#c4fbff');
  for (const [x, h, rr] of [[9, 13, 3.6], [17, 20, 4.4], [24, 10, 3]]) {
    for (let y = S - h; y < S; y++) { t.px(x, y, C('#b8f2ec')); t.px(x + 1, y, C('#7ac8c4')); }
    const cy = S - h - 1;
    for (let y = Math.floor(cy - rr * 0.7); y <= cy + 1; y++) for (let xx = Math.floor(x - rr); xx <= x + rr + 1; xx++) {
      const dx = (xx + 0.5 - x - 0.5) / rr, dy = (y + 0.5 - cy) / (rr * 0.7);
      if (dx * dx + dy * dy > 1) continue;
      t.px(xx, y, cap[Math.round(clamp(0.55 - dx * 0.3 - dy * 0.4) * 5)]);
    }
    t.px(x - 1, cy - 1, cap[5]);
  }
  return t;
};
P.sugarcane = (t) => {
  t.clearAll();
  const st = R('#5e9a3e', '#76b452', '#92ca68', '#b0de86', '#4a7e30');
  for (const x of [5, 15, 24]) {
    const off = (x * 7) % 9;
    for (let y = 0; y < S; y++) { t.px(x, y, st[2]); t.px(x + 1, y, st[3]); t.px(x + 2, y, st[1]); t.px(x + 3, y, st[0]); }
    for (let y = off % 9; y < S; y += 9) { t.hline(x, x + 3, y, st[4]); t.px(x + 1, y + 1, st[3]); t.line(x + 4, y - 1, x + 7, y - 5, st[1]); t.px(x + 5, y - 3, st[2]); }
  }
  return t;
};
P.reeds = (t) => {
  blades(t, R('#41552a', '#4e6430', '#5c7438', '#6c8642', '#7e984e', '#92aa5e'), { n: 11, minH: 18, maxH: 31, lean: 0.4, wide: 0.2 });
  for (let k = 0; k < 4; k++) { const x = 4 + k * 7 + t.r.int(0, 3); t.vline(x, 2, 12, C('#6c4a2c')); t.vline(x + 1, 3, 11, C('#8a6440')); t.px(x, 1, C('#b0905e')); t.vline(x, 13, 18, C('#5c7438')); }
  return t;
};
P.cattail = (t) => {
  blades(t, R('#36522a', '#405f2e', '#4c6e36', '#5a7e3e', '#6a8e48'), { n: 9, minH: 16, maxH: 30, lean: 0.3, wide: 0.3 });
  for (const x of [8, 18, 25]) { t.rect(x, 4, x + 1, 12, C('#5a3a20')); t.vline(x, 5, 11, C('#7a5432')); t.px(x + 1, 12, C('#3a2414')); t.vline(x, 0, 3, C('#5a7e3e')); t.vline(x, 13, 20, C('#4c6e36')); }
  return t;
};
// a small tree in the shape of a cross plant: a trunk and two or three leafy crowns
function foliageBlob(t, cx, cy, rad, ramp, holes = 0.1) {
  const n = ramp.length;
  for (let y = Math.floor(cy - rad); y <= cy + rad; y++) for (let x = Math.floor(cx - rad); x <= cx + rad; x++) {
    const d = Math.hypot(x + 0.5 - cx, y + 0.5 - cy) / rad;
    if (d > 1 || (d > 0.6 && t.r() < holes)) continue;
    t.px(x, y, ramp[Math.max(0, Math.min(n - 1, Math.round((0.38 + ((cx - x + cy - y) / rad) * 0.28 + (1 - d) * 0.28) * (n - 1) + dith(x, y) * 0.5)))]);
  }
  for (let y = Math.floor(cy - rad); y <= cy + rad + 1; y++) for (let x = Math.floor(cx - rad); x <= cx + rad + 1; x++) { // a few leaf tips round the rim
    const d = Math.hypot(x + 0.5 - cx, y + 0.5 - cy) / rad;
    if (d > 0.85 && d < 1.15 && ((x * 5 + y * 3) % 4 === 0) && t.a(x, y) === 0) t.px(x, y, ramp[1]);
  }
}
P.sapling = (t) => {
  t.clearAll();
  const bark = C('#5a4026'), ramp = rampOf(LEAF.oak, 6, 1);
  t.line(16, 31, 16, 14, bark); t.line(17, 31, 17, 20, C('#3e2c1a')); t.line(16, 22, 11, 17, bark); t.line(17, 18, 21, 14, bark);
  foliageBlob(t, 11, 15, 4.2, ramp); foliageBlob(t, 21, 12, 4.4, ramp); foliageBlob(t, 16, 8, 6.5, ramp);
  return t;
};
P.berry_bush = (t) => { // a rounded bush rooted on the ground, berries in clusters
  t.clearAll();
  const ramp = rampOf('#2c5e28', 7, 1);
  for (const [x, y, rr] of [[9, 22, 7], [22, 21, 7.5], [15, 14, 8], [16, 24, 8]]) foliageBlob(t, x, y, rr, ramp, 0.15);
  for (let k = 0; k < 40; k++) { const x = t.r.int(2, 29), y = t.r.int(7, 30); if (t.a(x, y)) drawLeaf(t, x, y, t.r() * 3, 'round', ramp, 0.35 + t.r() * 0.4, {}); }
  for (let k = 0; k < N; k++) if (t.a(k & W, k >> 5) && ((k >> 5) < 5)) t.setA(k & W, k >> 5, 0);
  const berry = R('#6a0e20', '#9a1830', '#c4243e', '#e8506a');
  for (const [x, y] of scatter(t.r, 9, 0.8)) {
    if (y < 9 || !t.a(x, y)) continue;
    t.pw(x, y, berry[2]); t.pw(x + 1, y, berry[1]); t.pw(x, y + 1, berry[1]); t.pw(x + 1, y + 1, berry[0]); t.pw(x, y, berry[3]);
  }
  return t;
};
P.lily_pad = (t) => {
  t.clearAll();
  const ramp = R('#1e5a1a', '#256a20', '#2e7c28', '#3a8e32', '#4aa03e', '#5eb24c');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const dx = x + 0.5 - 16, dy = y + 0.5 - 16, d = Math.hypot(dx, dy);
    if (d > 13.5) continue;
    let a = Math.atan2(dy, dx);
    if (a > 0.95 && a < 1.35) continue;                                     // the notch
    const vein = Math.abs(Math.sin(a * 4.5)) < 0.12 && d > 2 ? -0.18 : 0;
    const v = clamp(0.45 + (-dx - dy) * 0.012 + vein + (d > 12.4 ? -0.25 : 0) + (1 - d / 13.5) * 0.15);
    t.px(x, y, ramp[Math.round(v * 5 + dith(x, y) * 0.4)]);
  }
  return t;
};
P.vine = (t) => {
  t.clearAll();
  const r = t.r, ramp = rampOf('#2f6a24', 6, 1);
  for (let k = 0; k < 5; k++) {
    let x = 3 + k * 6 + r.int(0, 2);
    for (let y = 0; y < S; y++) {
      t.pw(x, y, ramp[1]);
      if (y % 4 === (k % 4)) { drawLeaf(t, x + (k % 2 ? 2 : -2), y + 1, k % 2 ? 0.6 : 2.5, 'round', ramp, 0.45 + r() * 0.3, {}); }
      if (r() < 0.25) x += r.int(-1, 1);
    }
  }
  return t;
};
const CROP = {
  wheat: ['#d8b84e', '#7a9a38'], barley: ['#dcc46e', '#8aa048'], carrot: ['#e8781e', '#3e8a28'], potato: ['#c8a870', '#3e8a28'],
  flax: ['#5a7ad8', '#4e8a36'], cabbage: ['#8ac070', '#4e9a3a'], grape: ['#5a2478', '#3e7a28'], hops: ['#a8d060', '#2e7a28'],
  cotton: ['#f8f8f2', '#4e7a36'], tomato: ['#d8281c', '#3e8a28'], coffee: ['#b81c1c', '#285e24'], tobacco: ['#8aa040', '#5e9a36'],
};
// crops in rows: the stalks and leaves fill the lower part (young plants show only that), heads and fruit sit on top
P.crop = (t, p) => {
  const [fruit, leaf] = (CROP[p] || CROP.wheat).map(C);
  const lr = rampOf(leaf, 6, 0.9), fr = rampOf(fruit, 5, 0.8);
  const r = t.r;
  t.clearAll();
  const cols = [3, 9, 15, 21, 27];
  for (const x0 of cols) {
    const h = 20 + r.int(0, 9), top = S - h, x = x0 + r.int(-1, 1);
    for (let y = W; y > top; y--) {
      const sway = Math.round(Math.sin(y * 0.35 + x0) * 0.6);
      t.px(x + sway, y, lr[1 + ((y >> 2) % 2)]);
      if (y % 5 === (x0 % 5) && y < W - 1) { // leaves
        const d = y % 10 < 5 ? 1 : -1;
        for (let i = 1; i <= 3; i++) t.px(x + sway + d * i, y - Math.floor(i / 2), lr[i === 3 ? 2 : 3]);
        t.px(x + sway + d * 2, y + 1 - 1, lr[4]);
      }
    }
    if (p === 'wheat' || p === 'barley') { // a bearded ear of grain
      for (let y = top - 5; y < top + 3; y++) { t.px(x, y, fr[(y & 1) ? 2 : 3]); t.px(x + 1, y, fr[(y & 1) ? 1 : 2]); }
      t.px(x, top - 6, fr[4]); t.px(x - 1, top - 7, fr[3]); t.px(x + 2, top - 6, fr[3]);
      for (let y = top - 4; y < top + 2; y += 2) { t.px(x - 1, y, fr[1]); t.px(x + 2, y + 1, fr[1]); }
    } else if (p === 'carrot' || p === 'potato') { // feathery tops
      for (let i = 0; i < 4; i++) { t.px(x - 2 + i, top + 1 - (i % 2), lr[4]); t.px(x - 1 + i, top - (i % 2), lr[5]); }
      if (p === 'carrot') { t.px(x, W, fr[2]); t.px(x + 1, W, fr[1]); t.px(x, W - 1, fr[3]); }
    } else if (p === 'cabbage') {
      t.ellipse(x + 0.5, top + 3, 3.4, 2.4, lr[3]); t.ellipse(x, top + 2.4, 2, 1.4, lr[4]); t.px(x - 1, top + 2, lr[5]);
    } else if (p === 'cotton') {
      for (const [dx, dy] of [[0, 0], [-2, 3], [2, 4]]) { t.disc(x + 0.5 + dx, top + dy, 1.6, fr[3]); t.px(x + dx, top + dy - 1, WHITE); t.px(x + dx + 1, top + dy + 1, fr[1]); }
    } else if (p === 'grape') {
      for (const [dx, dy] of [[0, 2], [1, 3], [-1, 3], [0, 4], [1, 5], [0, 6]]) { t.px(x + dx, top + dy, fr[2]); t.px(x + dx, top + dy - 0, (dx + dy) % 2 ? fr[1] : fr[3]); }
      t.px(x, top + 1, lr[3]);
    } else if (p === 'flax') {
      for (const [dx, dy] of [[-1, 0], [1, 1], [0, -1]]) { t.px(x + dx, top + dy, fr[3]); t.px(x + dx, top + dy + 1, fr[1]); }
    } else { // fruit hanging off the stalk
      for (const [dx, dy] of [[1, 2], [-1, 6]]) { t.disc(x + 0.5 + dx, top + dy + 0.5, 1.4, fr[2]); t.px(x + dx, top + dy, fr[4]); t.px(x + dx + 1, top + dy + 1, fr[0]); }
    }
  }
  return t;
};
P.cactus_side = (t) => {
  const r = t.r, ramp = R('#173f13', '#1f5018', '#28611e', '#327325', '#3e852d', '#4c9837', '#5caa42');
  const v = new Float32Array(N), f = fbm(r, 2, 2, 0.5, 0.5, 3);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const rib = Math.cos(((x + 1.5) / 8) * Math.PI * 2); v[y * S + x] = 0.42 + rib * 0.26 + (f[y * S + x] - 0.5) * 0.18; }
  t.mapc(v, ramp, 0.4);
  for (let x = 0; x < S; x += 8) for (let y = (x * 3) % 6; y < S; y += 6) { // areoles with spines on each rib
    const xx = x + 2;
    t.pw(xx, y, C('#d8d0a0')); t.pw(xx - 1, y - 1, C('#f2ead0')); t.pw(xx + 1, y - 1, C('#f2ead0')); t.pw(xx, y + 1, ramp[1]);
  }
  return t;
};
P.cactus_top = (t) => {
  const ramp = R('#1f5018', '#28611e', '#327325', '#3e852d', '#4c9837', '#5caa42');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const dx = x + 0.5 - 16, dy = y + 0.5 - 16, a = Math.atan2(dy, dx), d = Math.hypot(dx, dy);
    const rib = Math.cos(a * 8);
    t.px(x, y, ramp[Math.max(0, Math.min(5, Math.round(2.5 + rib * 1.4 + (-dx - dy) * 0.04 - d * 0.03 + dith(x, y) * 0.4)))]);
  }
  for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2; t.px(16 + Math.cos(a) * 9, 16 + Math.sin(a) * 9, C('#e8e0b0')); t.px(16 + Math.cos(a) * 5, 16 + Math.sin(a) * 5, C('#d8d0a0')); }
  t.disc(16, 16, 2.2, C('#e86a8a')); t.disc(15.5, 15.5, 1, C('#ffd0dc'));
  return t;
};
function ribbed(t, ramp, ribs, o = {}) {
  const r = t.r, f = fbm(r, 3, 2, 0.5, 1, 1), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const ph = ((x + (o.wave ? Math.sin(y * 0.35) * o.wave : 0)) / S) * ribs;
    const rib = Math.abs(Math.sin(ph * Math.PI));
    v[y * S + x] = 0.15 + Math.pow(rib, 0.6) * 0.65 + (f[y * S + x] - 0.5) * 0.2 + (o.stripe ? (Math.sin(ph * Math.PI * 2) > 0.6 ? -0.18 : 0) : 0);
  }
  t.mapc(v, ramp, 0.4);
  return t;
}
const PUMPKIN = R('#7e3c0c', '#9c4a10', '#ba5c16', '#d4701e', '#e8862c', '#f49e40', '#fab65c');
P.pumpkin_side = (t) => ribbed(t, PUMPKIN, 4);
P.pumpkin_top = (t) => {
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const dx = x + 0.5 - 16, dy = y + 0.5 - 16, a = Math.atan2(dy, dx), d = Math.hypot(dx, dy);
    const rib = Math.abs(Math.cos(a * 4));
    t.px(x, y, PUMPKIN[Math.max(0, Math.min(6, Math.round(1.5 + Math.pow(rib, 0.5) * 3.5 + (-dx - dy) * 0.04 + d * 0.02 + dith(x, y) * 0.5)))]);
  }
  t.disc(16, 16, 3.5, C('#4a3a18'));
  t.rect(15, 13, 17, 18, C('#5e7a2a')); t.vline(15, 13, 18, C('#7e9a3a')); t.vline(17, 13, 18, C('#3e5a1a')); t.hline(15, 17, 13, C('#9ab84a'));
  return t;
};
const MELON = R('#1d4a14', '#275e19', '#31721f', '#3e8627', '#4c9a30', '#5eae3c', '#74c04c');
P.melon_side = (t) => ribbed(t, MELON, 4, { wave: 1.5, stripe: true });
P.melon_top = (t) => { P.melon_side(t); t.disc(16, 16, 2.6, C('#4c5a22')); t.disc(16, 16, 1.4, C('#6a4a20')); t.px(15, 15, C('#8a6a30')); return t; };
const HAY = R('#7a5a16', '#94701e', '#ad8828', '#c49e34', '#d8b242', '#e8c454', '#f2d46a');
P.hay_side = (t) => {
  const r = t.r, f = fbm(r, 2, 3, 0.5, 4, 0.5), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, strand = Math.sin(x * 1.25 + f[k] * 7 + Math.sin(y * 0.3) * 1.2);
    v[k] = 0.45 + strand * 0.25 + (f[k] - 0.5) * 0.3;
  }
  t.mapc(v, HAY, 0.4);
  for (const y of [6, 24]) { // the twine bands, pressing the straw in
    t.hline(0, W, y - 1, mul(HAY[2], 0.85)); t.hline(0, W, y, C('#5a3e14')); t.hline(0, W, y + 1, C('#7a5a1e')); t.hline(0, W, y + 2, mul(HAY[3], 0.82));
  }
  return t;
};
P.hay_top = (t) => {
  const r = t.r;
  t.mapc(fbm(r, 6, 2).map((v) => 0.25 + v * 0.4), HAY, 0.5);
  for (let k = 0; k < 70; k++) { // loose straws
    const x = r() * S, y = r() * S, a = r() * Math.PI, l = 3 + r() * 4, c = HAY[3 + r.int(0, 3)];
    for (let i = 0; i < l; i++) t.pw(x + Math.cos(a) * i, y + Math.sin(a) * i, c);
    t.over(x + Math.cos(a) * l + 1, y + Math.sin(a) * l + 1, HAY[0], 0.4);
  }
  return t;
};
P.leaf_litter = (t) => {
  soil(t, R('#33220f', '#3e2a14', '#4a3319', '#563c1e', '#634623'), { pebbles: 0 });
  const cols = [R('#7a2e12', '#a8481c', '#c8622a'), R('#9a5a18', '#c47a24', '#e09a36'), R('#8a7020', '#b8962e', '#d6b444'), R('#5a3a18', '#7a5226', '#946a34')];
  for (const [x, y, s] of scatter(t.r, 56, 1)) drawLeaf(t, x, y, s * 6.28, 'round', cols[Math.floor(s * 31) % 4].concat([cols[Math.floor(s * 31) % 4][2]]), 0.3 + (s * 7 % 1) * 0.5, {});
  return t;
};
P.moss_carpet = (t) => P.moss_block(t);
P.pebbles = (t) => {
  soil(t, R('#45392e', '#4f4236', '#5a4c3f', '#655648'), { pebbles: 0 });
  const cols = [R('#6e685e', '#8a847a', '#a6a096', '#c0bab0'), R('#5e5a56', '#78736e', '#928d86', '#aca69e'), R('#7a6650', '#947e66', '#ae967c', '#c4ae94')];
  for (const [x, y, s] of scatter(t.r, 28, 1)) dab(t, x, y, 1.4 + s * 1.2, cols[Math.floor(s * 17) % 3], { sq: 1.3 });
  return t;
};
P.glow_lichen = (t) => {
  t.clearAll();
  const r = t.r, c = R('#3a8a5a', '#5ab47a', '#86d8a0', '#c8ffd8');
  for (const [x, y, s] of scatter(r, 14, 1)) {
    for (let j = 0; j < 9; j++) { const xx = x + r.int(-2, 2), yy = y + r.int(-2, 2); t.pw(xx, yy, c[r.int(0, 2)]); }
    t.pw(x, y, c[3]);
  }
  return t;
};
// bamboo: the pole's box shows the middle of the texture (columns 12-19): one stalk there, two more behind it
P.bamboo = (t) => {
  const r = t.r, ramp = R('#2e5216', '#3b661c', '#4a7a22', '#5a8e2a', '#6ca234', '#82b642', '#9cca58');
  t.fill(ramp[0]);
  const stalk = (x0, x1, dark, nodes) => {
    for (let x = x0; x <= x1; x++) {
      const u = (x - x0 + 0.5) / (x1 - x0 + 1), shade = Math.sin(u * Math.PI) * 0.6 + (1 - u) * 0.35 - dark;
      for (let y = 0; y < S; y++) t.px(x, y, ramp[Math.max(0, Math.min(6, Math.round(1 + shade * 5 + dith(x, y) * 0.4)))]);
    }
    for (const ny of nodes) { t.hline(x0, x1, ny, ramp[1]); t.hline(x0, x1, ny + 1, ramp[5]); t.hline(x0 + 1, x1 - 1, ny - 1, ramp[2]); }
  };
  stalk(1, 9, 0.35, [11, 27]); stalk(21, 29, 0.35, [4, 20]); stalk(12, 19, 0, [7, 23]);
  t.line(19, 7, 25, 2, ramp[4]); t.line(20, 7, 26, 3, ramp[3]);
  return t;
};
P.bamboo_top = (t) => { t.fill(C('#4a7a22')); t.disc(16, 16, 3.8, C('#7ab040')); t.disc(16, 16, 2.8, C('#d6e0a8')); t.disc(16.5, 16.5, 1.6, C('#5a6a30')); return t; };

// ================================================================================================ construction
const NAMED = { red: '#a02722', blue: '#35399d', green: '#546d1b', white: '#e4e6e6', purple: '#792aac', straw: '#c8a85a', beige: '#d4c4a2',
  dark: '#2c2e32', gray: '#7a7c80', stained: '#8a8478', cream: '#ecdcb8', dirty: '#988e78', ochre: '#c89a4a', rose: '#d4a09c',
  sage: '#9ab08a', sky: '#a0c0d8', shingle: '#5a4a3a', slate: '#465060', terracotta: '#ae5638', tin: '#8a9098', kawara: '#3a4052',
  bedroll: '#6a7a4a', copper: '#5aa088' };
const colorParam = (p, fb) => (!p ? C(fb) : p[0] === '#' ? C(p) : C(NAMED[p] || fb));
// -- bricks
const BRICK = R('#55211a', '#682a20', '#7a3427', '#8c3f2f', '#9c4a38', '#ab5843', '#b9684f', '#c6795f');
const MORTAR = R('#6a645b', '#7c766c', '#8e877c', '#9f988c', '#afa99c');
function brickWall(t, o) {
  const L = bond(o.bh ?? 8, o.bw ?? 16, 1, 1, 0.5);
  return masonry(t, L, { ramp: o.ramp, mortar: o.mortar, variants: o.variants, tone: o.tone ?? 0.28, bevel: o.bevel ?? 1.7, bump: 0.16, grain: o.grain ?? 0.2,
    mottle: 0.1, fine: 0.1, chips: o.chips ?? 0.55, pits: o.pits ?? 12, shade: 0.8, light: 1.2, jointLight: 0.75, d: 0.38 });
}
// soot or grime running down from the top of a wall
function streaks(t, c, n, maxLen, k = 0.3, fromTop = true) {
  const r = t.r;
  for (let i = 0; i < n; i++) {
    const x = r.int(0, W), y0 = fromTop ? r.int(0, W) : r.int(0, W), len = r.int(3, maxLen);
    for (let y = 0; y < len; y++) t.over(x, y0 + y, c, k * (1 - y / len));
  }
}
P.bricks = (t) => { brickWall(t, { ramp: BRICK, mortar: MORTAR, variants: [{ p: 5 }, { p: 2, h: -6, s: 1.1, v: 0.84 }, { p: 2, h: 5, s: 1.05, v: 1.08 }, { p: 1, h: -14, s: 0.85, v: 0.68 }] }); return t; };
P.dirty_bricks = (t) => {
  brickWall(t, { ramp: R('#2e1c17', '#3a221c', '#472a22', '#55332a', '#633d32', '#71483c', '#7e5446'), mortar: R('#37342f', '#433f39', '#4f4b44', '#5b5650'),
    variants: [{ p: 3 }, { p: 1, v: 0.8 }, { p: 1, h: 8, v: 1.1 }], chips: 0.8 });
  streaks(t, C('#120e0b'), 12, 16, 0.35);
  return t;
};
P.bricks_white = (t) => { brickWall(t, { ramp: R('#9c968c', '#b1aba0', '#c4beb2', '#d4cfc3', '#e0dbd0', '#eae6dc', '#f3f0e8', '#faf8f2'), mortar: R('#8a8680', '#9c9892', '#aeaaa3', '#bebab2'), variants: [{ p: 4 }, { p: 1, h: 10, s: 1.4, v: 0.97 }, { p: 1, v: 0.94 }], tone: 0.2, pits: 8 }); return t; };
P.bricks_brown = (t) => { brickWall(t, { ramp: R('#3b2419', '#4a2e20', '#5a3828', '#6a4330', '#7a4f3a', '#8a5c45', '#9a6a52', '#a8795f'), mortar: R('#5e5850', '#6f695f', '#807a6f', '#918a7e'), variants: [{ p: 4 }, { p: 2, h: -8, v: 0.86 }, { p: 1, h: 6, v: 1.1 }] }); return t; };
// -- dressed stone
const SBRICK = R('#4c4e55', '#5a5c63', '#696b71', '#78797e', '#87888c', '#97979a', '#a8a7a6', '#b9b7b2');
const SMORTAR = R('#2c2c30', '#36363a', '#404044', '#4a4a4e');
function ashlar(t, ramp, mortar, o = {}) {
  const L = o.layout || courses([{ h: 16, w: [18, 14], off: o.off ?? 0 }, { h: 16, w: [12, 20], off: (o.off ?? 0) + 9 }], 1, 1);
  const info = masonry(t, L, { ramp, mortar, variants: o.variants ?? [{ p: 3 }, { p: 1, h: 12, s: 1.3, v: 1.03 }, { p: 1, h: -10, s: 1.2, v: 0.95 }], tone: o.tone ?? 0.24,
    bevel: o.bevel ?? 2.6, bump: 0.22, grain: 0.24, mottle: 0.14, chips: o.chips ?? 0.9, chipSize: 2, pits: o.pits ?? 10, shade: 0.85, light: 1.2, jointLight: 0.6 });
  chisel(t, L, info.d, o.chisel ?? 0.7);
  return { L, info };
}
P.stone_bricks = (t) => { ashlar(t, SBRICK, SMORTAR); return t; };
P.cracked_stone_bricks = (t) => {
  const { L } = ashlar(t, SBRICK, SMORTAR, { chips: 1.4 });
  for (let k = 0; k < 3; k++) { const p = L.pieces[k % L.n]; crack(t, C('#26262a'), SBRICK[7], 10 + t.r.int(0, 6), p.x0 + 3 + t.r.int(0, Math.max(1, p.w - 8)), p.y0 + 2); }
  return t;
};
P.mossy_stone_bricks = (t) => {
  const { L, info } = ashlar(t, R('#4a504e', '#585e5a', '#666c67', '#757a74', '#848881', '#94978f', '#a4a69e'), R('#262c28', '#2f3630', '#384038'));
  const f = fbm(t.r, 3, 3), cover = new Float32Array(N);
  for (let k = 0; k < N; k++) cover[k] = f[k] * 0.7 + (L.id[k] < 0 ? 0.25 : (1 - Math.min(1, info.d[k] / 3)) * 0.18) + ((k >> 5) % 16) / 16 * 0.12;
  mossOver(t, cover, MOSS, 0.64);
  for (let k = 0; k < 4; k++) { const x = t.r.int(0, W), y = t.r.int(0, W); if (cover[y * S + x] > 0.6) for (let i = 1; i < t.r.int(2, 5); i++) t.pw(x, y + i, MOSS[2 + (i % 2)]); }
  return t;
};
P.limestone_bricks = (t) => { ashlar(t, LIME, R('#6e6650', '#7e765e', '#8e866c', '#9c947a'), { tone: 0.18, chisel: 0.9, variants: [{ p: 3 }, { p: 1, h: 8, s: 1.2, v: 0.97 }, { p: 1, v: 1.04 }] }); return t; };
P.basalt_bricks = (t) => {
  const L = courses([{ h: 8, w: [16, 16], off: 0 }, { h: 8, w: [12, 20], off: 6 }, { h: 8, w: [16, 16], off: 10 }, { h: 8, w: [20, 12], off: 2 }], 1, 1);
  ashlar(t, BASALT, R('#0f0f12', '#16161a', '#1e1e23'), { layout: L, bevel: 2, tone: 0.2, chisel: 0.5, variants: [{ p: 3 }, { p: 1, h: 20, s: 1.6, v: 1.05 }] });
  return t;
};
P.cobble_road = (t) => { // granite setts in rows, worn smooth on top
  const L = bond(8, 8, 1, 1, 0.5, 0.45, t.r);
  masonry(t, L, { ramp: R('#46433f', '#55524c', '#65615a', '#75716a', '#86817a', '#97928a', '#a8a39a'), mortar: R('#211f1c', '#2a2724', '#33302c'),
    variants: [{ p: 3 }, { p: 1, h: 16, s: 1.5, v: 1.02 }, { p: 1, h: -12, s: 1.3, v: 0.94 }], tone: 0.36, bevel: 2.6, bump: 0.25, grain: 0.22, shade: 0.9, chips: 0.6, pits: 6, jointLight: 0.4 });
  return t;
};
// -- road and pavement
const ASPHALT = R('#1f1f22', '#262629', '#2d2d30', '#353538', '#3e3e41', '#48484b', '#545457');
P.asphalt = (t) => {
  const r = t.r, f = fbm(r, 3, 3), g = fbm(r, 8, 2), v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.38 + (f[k] - 0.5) * 0.28 + (g[k] - 0.5) * 0.22;
  t.mapc(v, ASPHALT, 0.55);
  for (let i = 0; i < 26; i++) { const x = r.int(0, W), y = r.int(0, W), q = r(); t.pw(x, y, q < 0.3 ? ASPHALT[6] : ASPHALT[5]); t.over(x + 1, y + 1, ASPHALT[0], 0.6); if (q > 0.85) t.pw(x + 1, y, C('#626264')); } // aggregate
  if (r() < 0.6) crack(t, ASPHALT[0], ASPHALT[4], 8);
  return t;
};
function roadPaint(t, c, test) {
  const r = t.r, f = fbm(r, 6, 2);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    if (!test(x, y)) continue;
    const k = y * S + x, wear = f[k];
    if (wear < 0.035) continue;                                 // worn through to the asphalt
    t.px(x, y, mixc(mul(c, 0.84 + wear * 0.16), t.get(x, y), wear < 0.16 ? 0.45 : wear < 0.24 ? 0.16 : 0.04));
  }
}
P.asphalt_line = (t, p) => { P.asphalt(t); roadPaint(t, C(p || '#e8e8e8'), (x) => x >= 13 && x <= 18); return t; };
P.zebra = (t) => { P.asphalt(t); roadPaint(t, C('#e6e6e0'), (x) => (x >> 3) % 2 === 0); return t; };
P.sidewalk = (t) => { // poured slabs with tooled joints, a broom finish, a few stains
  const L = courses([{ h: 16, w: [16, 16], off: 0 }, { h: 16, w: [16, 16], off: 0 }], 1, 1);
  masonry(t, L, { ramp: R('#77776f', '#85857d', '#93938b', '#a09f97', '#acaba3', '#b8b7af', '#c3c2ba'), mortar: R('#55554f', '#5f5f59', '#6a6a63'), tone: 0.16, bevel: 1.5, bump: 0.08, grain: 0.14, shade: 0.6, flat: true, pits: 10 });
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if ((y * 3 + (x >> 3)) % 4 === 0 && (x & 15) && (y & 15)) t.mul(x, y, 0.97);
  for (const [x, y, s] of scatter(t.r, 3, 1)) { t.disc(x, y, 0.8 + s, C('#7a7a72')); }
  return t;
};
// -- concrete and render
P.concrete = (t, p) => {
  const c = colorParam(p, '#8a8a8a'), r = t.r;
  const ramp = rampOf(c, 7, p === 'dark' ? 0.6 : 0.34);
  const f = fbm(r, 3, 3), g = vnoise(r, 16), pour = fbm(r, 2, 2, 0.5, 0.5, 2), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const k = y * S + x; v[k] = 0.52 + (f[k] - 0.5) * 0.3 + (g[k] - 0.5) * 0.16 + (pour[k] - 0.5) * 0.16; }
  t.mapc(v, ramp, 0.5);
  for (let x = 0; x < S; x++) { t.over(x, 15, ramp[1], 0.6); t.over(x, 16, ramp[6], 0.35); }                 // formwork seam
  for (const [hx, hy] of [[8, 7], [24, 7], [8, 23], [24, 23]]) {                                        // tie holes
    t.disc(hx, hy, 1.2, ramp[1]); t.px(hx - 1, hy - 1, ramp[0]); t.px(hx, hy, ramp[5]);
  }
  for (const [x, y] of scatter(r, 7)) { t.pw(x, y, ramp[1]); t.over(x + 1, y + 1, ramp[6], 0.5); }        // bug holes
  if (p === 'stained') { streaks(t, C('#3e3628'), 10, 20, 0.28); for (const [x, y] of scatter(r, 12)) t.over(x, y, C('#4a4232'), 0.4); }
  return t;
};
P.facade_panel = (t) => {
  P.concrete(t, '#c4c6c8');
  for (const g of [0, 16]) { t.hline(0, W, g, C('#7e8082')); t.vline(g, 0, W, C('#7e8082')); t.hline(0, W, g + 1, C('#e2e4e6')); t.vline(g + 1, 0, W, C('#e2e4e6')); }
  for (const g of [15, 31]) { t.hline(0, W, g, C('#9c9ea0')); t.vline(g, 0, W, C('#9c9ea0')); }
  return t;
};
// trowelled render: a skip-trowel finish - irregular soft-edged pads of plaster, each a little raised and catching
// the light along its upper-left edge, over a fine sand grain; staining low down, the odd hairline crack
function render(t, base, o = {}) {
  const r = t.r;
  const ramp = rampOf(base, 7, o.contrast ?? 0.3);
  const w = worley(r, o.cells ?? 5, 1, 1.4, 1), f = fbm(r, 3, 3), g = vnoise(r, 16), wob = fbm(r, 4, 2);
  const h = new Float32Array(N), v = new Float32Array(N);
  for (let k = 0; k < N; k++) {
    const pad = w.pts[w.id[k]][2] > 0.45 ? 1 : 0;
    const edge = smooth(clamp((w.f2[k] - w.f1[k] + (wob[k] - 0.5) * 3) / 2.5));
    h[k] = pad * edge * 0.6 + g[k] * 0.1;
    v[k] = 0.52 + (f[k] - 0.5) * 0.26 + (g[k] - 0.5) * 0.1 + pad * edge * 0.04;
  }
  const lit = relief(h, { light: 1.6, shadow: 0.25, cavity: 0.2, len: 1 });
  for (let k = 0; k < N; k++) v[k] += lit[k] * (o.trowel ?? 0.55);
  t.mapc(v, ramp, 0.45);
  if (o.dirty) { // grime: runs of dirt down the wall and soft blotches (nothing tied to the block's edges, so a wall does not band)
    streaks(t, C('#4e4436'), 14, 16, 0.24);
    for (let k = 0; k < N; k++) if (f[k] < 0.35) t.over(k & W, k >> 5, C('#5a4e3c'), (0.35 - f[k]) * 0.9);
  }
  if (r() < (o.cracks ?? 0.4)) { // a hairline crack, faint
    let x = r.int(0, W), y = r.int(0, W), dx = r() < 0.5 ? 1 : -1;
    for (let k = 0; k < 9; k++) { t.over(x, y, ramp[0], 0.45); t.over(x, y + 1, ramp[6], 0.2); if (r() < 0.6) y++; else x += dx; if (r() < 0.2) dx = -dx; }
  }
  return t;
}
P.plaster = (t, p) => render(t, colorParam(p, '#e8e0d0'), { dirty: p === 'dirty', cracks: p === 'dirty' ? 1 : 0.2, contrast: p === 'white' ? 0.27 : 0.3 });
P.terracotta = (t, p) => { // fired clay: a matte skin, faint banding from the kiln, a few pocks
  const c = colorParam(p, '#a05a3c'), r = t.r, ramp = rampOf(c, 7, 0.45);
  const f = fbm(r, 3, 3, 0.5, 2, 0.6), g = fbm(r, 6, 2), h = new Float32Array(N), v = new Float32Array(N);
  for (let k = 0; k < N; k++) h[k] = f[k] * 0.7 + g[k] * 0.3;
  const lit = relief(h, { light: 1.4, shadow: 0.15, cavity: 0.5 });
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const k = y * S + x; v[k] = 0.5 + (f[k] - 0.5) * 0.3 + Math.sin(y * 0.45 + f[k] * 2) * 0.05 + lit[k] * 0.6; }
  t.mapc(v, ramp, 0.45);
  for (let i = 0; i < 8; i++) { const x = r.int(0, W), y = r.int(0, W); t.pw(x, y, ramp[2]); t.over(x + 1, y + 1, ramp[6], 0.35); }
  return t;
};
// -- roofs: overlapping courses, each tile lit along its top-left, a lip of light along its lower edge and a deep
// shadow cast on the course below; clay pantiles curve (barrel), slates lie flat and thin, shakes show their grain
const ROOFCOL = { red: '#9e3e2c', slate: '#4a5466', shingle: '#6a5440', green: '#3f6e3c', blue: '#3a5590', terracotta: '#b0583a', kawara: '#3c4254', copper: '#55a085' };
P.roof = (t, p) => {
  const r = t.r, c = p && ROOFCOL[p] ? C(ROOFCOL[p]) : colorParam(p, '#8a3a2a');
  if (p === 'tin') { // corrugated sheet: rolled ridges, a lapped seam, rust blooming from the fixings
    const ramp = rampOf(c, 7, 0.9), g = fbm(r, 2, 3, 0.5, 0.5, 3), v = new Float32Array(N);
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) v[y * S + x] = 0.5 + Math.sin(((x + 1) / 4) * Math.PI * 2 + 0.6) * 0.3 + (g[y * S + x] - 0.5) * 0.2;
    t.mapc(v, ramp, 0.3);
    for (let x = 0; x < S; x++) { t.px(x, 15, ramp[1]); t.px(x, 16, ramp[6]); }
    const rust = R('#5a2c12', '#7a3c18', '#9a5222');
    for (let x = 2; x < S; x += 8) for (const y of [3, 19]) { t.px(x, y, C('#3a3a3e')); for (let i = 1; i < r.int(2, 6); i++) t.over(x, y + i, rust[i % 3], 0.5); }
    return t;
  }
  const slate = p === 'slate', shake = p === 'shingle', barrel = p === 'terracotta' || p === 'kawara', copper = p === 'copper';
  const ramp = rampOf(c, 8, slate ? 0.8 : 1.05);
  const th = slate ? 8 : 8, rows = S / th;
  const grain = fbm(r, 4, 2), fine = vnoise(r, 16, 2, 0.6), patina = copper ? fbm(r, 3, 3) : null;
  const cop = copper ? R('#4a2c1c', '#6c3e24', '#94582e', '#b8763c', '#d49a5a') : null;
  const idx = new Uint8Array(N), copperPix = new Uint8Array(N);
  for (let row = rows; row >= 0; row--) { // painted from the bottom course up, each course lapping over the one below
    const off = (row % 2) * (slate ? 6 : 4);
    const widths = shake ? [] : null;
    if (shake) { let left = S; while (left > 0) { const w = Math.min(left, r.int(4, 7)); widths.push(w); left -= w; } }
    let x0 = off;
    const tilesW = shake ? widths : new Array(slate ? 3 : 4).fill(slate ? 0 : 8);
    const sl = slate ? [11, 10, 11] : null;
    tilesW.forEach((tw0, ti) => {
      const tw = shake ? tw0 : slate ? sl[ti] : 8;
      const tone = (r() - 0.5) * (slate ? 0.24 : 0.22);
      for (let ly = 0; ly < th + 2; ly++) for (let lx = 0; lx < tw; lx++) {
        const fromBottom = th + 1 - ly, edge = Math.min(lx, tw - 1 - lx);
        if (!slate && !shake && fromBottom < 2 - Math.min(2, edge)) continue;      // rounded tails on clay tiles
        const y = row * th + ly - 2, x = x0 + lx, k = (y & W) * S + (x & W);
        // rows 0-1 lie under the course above; below its lip the tile sits in shadow, brightens down its face and
        // ends in its own lip of light (the last row, its underside, a little darker)
        let v = 0.42 + tone + ((ly - 2) / th) * 0.2 + (at(grain, x, y) - 0.5) * 0.16;
        if (ly === 2) v -= slate ? 0.24 : 0.34;
        else if (ly === 3) v -= slate ? 0.06 : 0.14;
        if (barrel) v += Math.sin(((lx + 0.5) / tw) * Math.PI) * 0.3 - 0.12;
        else if (!slate) v += Math.sin(((lx + 0.5) / tw) * Math.PI) * 0.1 - 0.04;
        if (shake) v += (Math.sin(lx * 2.1 + ti * 3 + at(fine, x, y) * 4) * 0.08);
        if (lx === 0) v += 0.12;                      // the left edge catches the light
        if (lx === tw - 1) v -= 0.22;                 // the right edge falls into shadow
        if (ly === th) v += 0.24;                     // the lip along the lower edge
        else if (ly === th + 1) v += 0.08;
        v += (at(fine, x, y) - 0.5) * 0.1;
        idx[k] = Math.max(1, Math.min(7, Math.round(clamp(v) * 7 + dith(x, y) * 0.4)));
        copperPix[k] = copper && ((ly === th + 1 && at(patina, x, y) < 0.6) || at(patina, x, y) < 0.1) ? 1 : 0;
      }
      x0 += tw;
    });
  }
  for (let k = 0; k < N; k++) {
    if (copperPix[k]) t.px(k & W, k >> 5, cop[Math.max(0, Math.min(4, idx[k] - 3))]);
    else t.px(k & W, k >> 5, ramp[idx[k]]);
  }
  if (copper) for (let k = 0; k < N; k++) if (!copperPix[k] && at(patina, k & W, k >> 5) > 0.66) t.over(k & W, k >> 5, C('#a8e8cc'), 0.4);
  if (slate) for (const [x, y] of scatter(r, 4)) t.over(x, y, C('#8a9a80'), 0.4);
  return t;
};
P.thatch = (t) => { // bundled straw laid in courses: strands combed downward, each course's ragged butt end over a shadow
  const r = t.r, ramp = R('#5a4216', '#71561e', '#8a6c28', '#a28232', '#b8963e', '#caa84c', '#dabb5e');
  const f = fbm(r, 2, 3, 0.5, 6, 0.4), g = vnoise(r, 16, 2, 0.5), v = new Float32Array(N);
  const butt = new Int32Array(S * 4);
  for (let i = 0; i < butt.length; i++) butt[i] = 6 + (r() < 0.4 ? 1 : 0) + (r() < 0.15 ? -1 : 0);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, row = y >> 3, ly = y & 7, end = butt[row * S + x];
    const strand = Math.abs(Math.sin(x * 1.7 + row * 2.3 + f[k] * 4 + ly * 0.15));
    v[k] = 0.3 + strand * 0.36 + (1 - ly / 8) * 0.18 + (f[k] - 0.5) * 0.2 + (g[k] - 0.5) * 0.12;
    if (ly > end) v[k] = 0.1 + strand * 0.15;
    else if (ly === end) v[k] += 0.12;
  }
  t.mapc(v, ramp, 0.35);
  return t;
};
// -- tiles and floors
// glazed tiles: each tile a soft gradient with a glaze highlight in its upper left, grout recessed between them
function glazed(t, L, ramp, grout, o = {}) {
  const r = t.r, n = ramp.length, d = edgeDist(L.id, 4), f = fbm(r, 3, 2);
  const tone = L.pieces.map(() => (r() - 0.5) * (o.tone ?? 0.16));
  const rampsOf = o.rampOf || (() => ramp);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, p = L.id[k];
    if (p < 0) { const lit = (L.id[((y - 1) & W) * S + x] >= 0 || L.id[y * S + ((x - 1) & W)] >= 0) ? 0 : 1; t.px(x, y, grout[Math.min(grout.length - 1, lit + 1)]); continue; }
    const pc = L.pieces[p], rp = rampsOf(p);
    const u = ((x - pc.x0) & W) / Math.max(1, pc.w - 1), w = ((y - pc.y0) & W) / Math.max(1, pc.h - 1);
    let v = 0.62 + tone[p] - (u + w) * 0.12 + (f[k] - 0.5) * 0.08;
    if (d[k] < 1.5) { const left = L.id[y * S + ((x - 1) & W)] !== p, up = L.id[((y - 1) & W) * S + x] !== p; v += left || up ? 0.16 : -0.2; }
    t.px(x, y, rp[Math.max(0, Math.min(rp.length - 1, Math.round(clamp(v) * (rp.length - 1) + dith(x, y) * 0.3)))]);
  }
  if (o.gloss !== false) for (const pc of L.pieces) { // the glaze catching a window: a short bright stroke near the upper-left corner
    if (pc.w < 5) continue;
    const gx = pc.x0 + 2, gy = pc.y0 + 2, rp = rampsOf(L.pieces.indexOf(pc));
    t.pw(gx, gy, mixc(rp[rp.length - 1], WHITE, 0.6)); t.pw(gx + 1, gy, mixc(rp[rp.length - 1], WHITE, 0.3));
    if (pc.w > 9) { t.pw(gx + 2, gy, rp[rp.length - 1]); t.pw(gx, gy + 1, mixc(rp[rp.length - 1], WHITE, 0.3)); }
  }
  return d;
}
const tileGrid = (size, gap = 1) => { const rows = []; for (let y = 0; y < S; y += size) { const w = []; for (let x = 0; x < S; x += size) w.push(size); rows.push({ h: size, w, off: 0 }); } return courses(rows, gap, gap); };
P.ceramic_tiles = (t) => { glazed(t, tileGrid(8), R('#b8c2c6', '#c8d0d3', '#d6dde0', '#e2e8ea', '#ecf1f2', '#f6f9f9', '#ffffff'), R('#8e989c', '#a2abae', '#b4bcbe')); return t; };
P.checker_tiles = (t) => {
  const L = tileGrid(16), dark = R('#141418', '#1c1c21', '#25252b', '#2f2f36', '#3b3b43', '#4a4a53'), light = R('#bdb8ae', '#cdc9bf', '#dbd7ce', '#e6e3db', '#f0ede6', '#f8f6f1');
  glazed(t, L, light, R('#5e5a54', '#6e6a63', '#7e7a72'), { rampOf: (p) => ((L.pieces[p].x0 >> 4) + (L.pieces[p].y0 >> 4)) % 2 ? dark : light, tone: 0.08 });
  return t;
};
// herringbone parquet: 4 x 8 blocks in a zigzag (cell (a, b) of the 4 px grid: (a - b) mod 4 says which half of which block)
P.parquet = (t) => {
  const r = t.r, ramp = rampOf('#9a6a3a', 7, 0.9), u = 4, tones = new Float32Array(64), fine = vnoise(r, 16, 2, 2);
  for (let i = 0; i < 64; i++) tones[i] = (r() - 0.5) * 0.3;
  const blk = (x, y) => {
    const a = Math.floor(x / u), b = Math.floor(y / u), s = (((a - b) % 4) + 4) % 4;
    if (s <= 1) return { id: (((a - s) & 7) * 8 + (b & 7)) * 2, hor: true, ax: x - (a - s) * u, ay: y - b * u };
    const b0 = s === 3 ? b : b - 1;
    return { id: ((a & 7) * 8 + (b0 & 7)) * 2 + 1, hor: false, ax: x - a * u, ay: y - b0 * u };
  };
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const q = blk(x, y), qr = blk(x + 1, y), qd = blk(x, y + 1), ql = blk(x - 1, y), qu = blk(x, y - 1);
    const along = q.hor ? q.ax : q.ay, across = q.hor ? q.ay : q.ax;
    let v = 0.52 + tones[(q.id >> 1) & 63] * (q.id & 1 ? -1 : 1) + Math.sin(along * 0.5 + across * 2.3 + q.id) * 0.06 + (fine[y * S + x] - 0.5) * 0.12;
    if (qr.id !== q.id || qd.id !== q.id) v = 0.06;
    else if (ql.id !== q.id || qu.id !== q.id) v += 0.14;
    t.px(x, y, ramp[Math.max(0, Math.min(6, Math.round(clamp(v) * 6 + dith(x, y) * 0.3)))]);
  }
  return t;
};
P.porcelain = (t) => {
  const f = fbm(t.r, 2, 2), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) v[y * S + x] = 0.7 + f[y * S + x] * 0.12 - ((x + y) / (2 * S)) * 0.16 + (Math.abs(x - y - 4) < 2 ? 0.08 : 0);
  t.smoothMap(v, R('#c4cacc', '#d8dddf', '#e8eced', '#f4f6f6', '#ffffff'));
  t.bevel(0, 0, W, W, 1.03, 0.84); t.bevel(1, 1, W - 1, W - 1, 1.02, 0.93);
  return t;
};
P.terrazzo = (t) => {
  const r = t.r;
  t.mapc(fbm(r, 4, 2).map((v) => 0.4 + v * 0.3), R('#b8b3aa', '#c4bfb6', '#cfcbc2', '#d9d5cc', '#e2ded6'), 0.4);
  const chips = [R('#7a5a4a', '#946e5c'), R('#4e5e6e', '#66788a'), R('#f2f0ea', '#ffffff'), R('#2e2e32', '#46464c'), R('#a8743e', '#c48c52'), R('#6e8a6a', '#88a684')];
  for (const [x, y, s] of scatter(r, 60, 1)) {
    const c = chips[Math.floor(s * 53) % chips.length], big = s > 0.7;
    t.pw(x, y, c[1]); t.pw(x + 1, y, c[0]); if (big) { t.pw(x, y + 1, c[0]); t.pw(x + 1, y + 1, c[0]); }
  }
  for (let k = 0; k < 5; k++) t.over(4 + k, 9 - k, WHITE, 0.25);
  return t;
};
P.adobe = (t) => { // sun-dried mud blocks under a thin rendered skin: soft rounded courses, straw flecks
  const L = courses([{ h: 11, w: [16, 16], off: 3 }, { h: 10, w: [16, 16], off: 11 }, { h: 11, w: [16, 16], off: 6 }], 1, 1);
  masonry(t, L, { ramp: R('#8a6646', '#9a7452', '#a9825e', '#b7906a', '#c49e78', '#d0ac86', '#dab894'), mortar: R('#80603f', '#8e6d4a', '#9c7a56'),
    tone: 0.18, bevel: 3.5, bump: 0.35, grain: 0.3, shade: 0.7, jointLight: 0.6, light: 0.9 });
  for (let k = 0; k < 16; k++) { const x = t.r.int(0, W), y = t.r.int(0, W), l = t.r.int(1, 3); for (let i = 0; i < l; i++) t.pw(x + i, y + (i === 2 ? 1 : 0), C('#e2c896')); }
  return t;
};
// half-timbering: limewashed infill set back between dark oak beams (pegged at the joints), beams casting their shadow
const BEAM = R('#2a1c12', '#352418', '#412c1d', '#4e3523', '#5b3f2b', '#694a33');
function beamH(t, x0, x1, y0, y1, ramp) {
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const v = 0.45 + Math.sin(x * 0.45 + y * 2.1) * 0.08 + (y === y0 ? 0.2 : y === y1 ? -0.25 : 0) + ((x * 13 + y * 7) % 11 === 0 ? -0.15 : 0);
    t.pw(x, y, ramp[Math.max(0, Math.min(ramp.length - 1, Math.round(clamp(v) * (ramp.length - 1))))]);
  }
}
function beamV(t, x0, x1, y0, y1, ramp) {
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const v = 0.45 + Math.sin(y * 0.45 + x * 2.1) * 0.08 + (x === x0 ? 0.2 : x === x1 ? -0.25 : 0) + ((y * 13 + x * 7) % 11 === 0 ? -0.15 : 0);
    t.pw(x, y, ramp[Math.max(0, Math.min(ramp.length - 1, Math.round(clamp(v) * (ramp.length - 1))))]);
  }
}
P.timber_frame = (t) => {
  render(t, C('#ece0c2'), { cracks: 0.25, contrast: 0.26 });
  for (let k = 2; k < 30; k++) { t.mul(k, 2, 0.78); t.mul(2, k, 0.8); t.mul(k, 3, 0.92); t.mul(3, k, 0.93); }  // shadow under the beams
  beamH(t, 0, W, 30, 33, BEAM); beamV(t, 30, 33, 0, W, BEAM);
  for (const [x, y] of [[31, 31]]) { t.disc(x + 0.5, y + 0.5, 1, BEAM[1]); t.px(x, y, BEAM[4]); }    // pegs where the beams meet
  return t;
};
P.timber_cross = (t) => {
  P.timber_frame(t);
  const sh = shape();
  for (let k = 1; k < 30; k++) { sh.rect(k, k - 1, k + 1, k + 1); sh.rect(29 - k, k - 1, 30 - k, k + 1); }
  t.shadowShape(sh, 0.75);
  t.fillShape(sh, (x, y) => BEAM[Math.max(0, Math.min(5, Math.round(2.5 + Math.sin((x + y) * 0.6) * 0.8 + ((x * 7 + y * 3) % 9 === 0 ? -1 : 0))))]);
  t.rimShape(sh, 1.25, 0.72);
  t.disc(15, 15, 1.2, BEAM[0]); t.px(14, 14, BEAM[5]);
  return t;
};
const COLUMN = R('#9a968a', '#aeaa9e', '#c0bcb0', '#d0ccc0', '#ddd9ce', '#e8e4da', '#f2eee6');
P.column_side = (t) => { // fluted: concave flutes between narrow fillets
  const r = t.r, f = fbm(r, 3, 2, 0.5, 0.5, 2), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = (x % 8) / 8, fillet = u < 0.15;
    const flute = fillet ? 0.85 : 0.35 + (u - 0.15) / 0.85 * 0.45;   // the flute's left wall in shade, its right wall lit
    v[y * S + x] = flute + (f[y * S + x] - 0.5) * 0.15;
  }
  t.mapc(v, COLUMN, 0.35);
  for (let x = 0; x < S; x += 8) t.vline(x + 1, 0, W, COLUMN[0]);
  return t;
};
P.column_top = (t) => {
  t.mapc(fbm(t.r, 3, 2).map((v) => 0.45 + v * 0.3), COLUMN, 0.4);
  t.ring(16, 16, 14, COLUMN[1], 0.8); t.ring(16, 16, 13, COLUMN[6], 0.6); t.ring(16, 16, 9, COLUMN[2], 0.6);
  for (let k = 0; k < 16; k++) { const a = (k / 16) * Math.PI * 2; t.px(16 + Math.cos(a) * 11.5, 16 + Math.sin(a) * 11.5, COLUMN[1]); }
  return t;
};
P.chimney_top = (t) => {
  P.bricks(t);
  for (let y = 7; y <= 24; y++) for (let x = 7; x <= 24; x++) { const d = Math.max(Math.abs(x - 15.5), Math.abs(y - 15.5)); t.px(x, y, mixc(C('#0c0a09'), C('#3a2a22'), clamp((d - 4) / 5))); }
  t.bevel(6, 6, 25, 25, 0.75, 1.2);
  for (let k = 0; k < 40; k++) { const a = t.r() * Math.PI * 2, d = 10 + t.r() * 5; t.over(16 + Math.cos(a) * d, 16 + Math.sin(a) * d, C('#141210'), 0.35); }
  return t;
};
P.smokestack = (t) => {
  brickWall(t, { ramp: R('#2e1d18', '#3a241e', '#472c25', '#55352c', '#633f34', '#71493c'), mortar: R('#2e2b28', '#3a3633', '#46423e'), chips: 0.8 });
  streaks(t, C('#0e0c0a'), 16, 20, 0.4);
  return t;
};
// -- metals
// brushed sheet metal: fine streaks along x, a soft fall-off from the top, a bevelled edge, rivets, seams, scratches
function metal(t, base, o = {}) {
  const r = t.r, c = typeof base === 'string' ? C(base) : base;
  const ramp = rampOf(c, 8, o.contrast ?? 0.75);
  const brush = fbm(r, 2, 4, 0.6, 6, 0.4), cloud = fbm(r, 2, 2), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x;
    v[k] = 0.5 + (brush[k] - 0.5) * (o.brush ?? 0.3) + (cloud[k] - 0.5) * 0.14 + (1 - y / S) * 0.1 + (o.sheen ? Math.max(0, 1 - Math.abs(x - y + 4) / 6) * 0.12 : 0);
  }
  t.mapc(v, ramp, 0.4);
  if (o.bevel !== 0) t.bevel(0, 0, W, W, 1.2, 0.7, o.bevel ?? 1);
  if (o.seams) for (const y of o.seams) { t.hline(0, W, y, ramp[0]); t.hline(0, W, y + 1, ramp[6]); }
  if (o.vseams) for (const x of o.vseams) { t.vline(x, 0, W, ramp[0]); t.vline(x + 1, 0, W, ramp[6]); }
  if (o.rivets) for (const [x, y] of o.rivets === true ? [[3, 3], [W - 3, 3], [3, W - 3], [W - 3, W - 3]] : o.rivets) rivet(t, x, y, ramp);
  for (let k = 0; k < (o.scratches ?? 2); k++) { const x = r.int(2, 26), y = r.int(2, 28), l = r.int(3, 7); for (let i = 0; i < l; i++) t.over(x + i, y - (i >> 1), ramp[7], 0.4); }
  return ramp;
}
function rivet(t, x, y, ramp) { t.px(x, y, ramp[ramp.length - 1]); t.px(x + 1, y, ramp[Math.round(ramp.length * 0.55)]); t.px(x, y + 1, ramp[Math.round(ramp.length * 0.4)]); t.px(x + 1, y + 1, ramp[0]); t.overc(x + 2, y + 1, BLACK, 0.25); }
P.metal_plate = (t) => { metal(t, '#747a82', { rivets: true, seams: [] }); return t; };
P.metal_grate = (t) => { // a grating of flat bars: holes right through it
  t.clearAll();
  const ramp = rampOf('#5e646c', 6, 0.9);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const gx = x % 8, gy = y % 8;
    if (gx >= 2 && gy >= 2) continue;
    let i = 3;
    if (gx === 0 || gy === 0) i = 4;
    if (gx === 1 && gy >= 2) i = 2;
    if (gy === 1 && gx >= 2) i = 1;
    if (gx < 2 && gy < 2) i = gx === 0 && gy === 0 ? 5 : 3;
    t.px(x, y, ramp[i]);
  }
  return t;
};
const RUST = R('#3e1a0a', '#572610', '#723416', '#8c441c', '#a65824', '#bc6e30', '#cc8440');
function rustOver(t, amount, drip = true) {
  const r = t.r, f = fbm(r, 4, 3), g = vnoise(r, 16), m = new Uint8Array(N), v = new Float32Array(N);
  for (let k = 0; k < N; k++) { const q = f[k] * 0.8 + g[k] * 0.2; if (q > 1 - amount) { m[k] = 1; v[k] = 0.25 + (q - (1 - amount)) * 1.6 + (g[k] - 0.5) * 0.3; } }
  t.mapc(v, RUST, 0.45, 255, m);
  if (drip) for (let k = 0; k < 10; k++) { const x = r.int(0, W), y = r.int(0, W); if (!m[y * S + x]) continue; for (let i = 1; i < r.int(3, 9); i++) t.over(x, y + i, RUST[2], 0.55 * (1 - i / 9)); }
}
P.rusted_iron = (t) => { metal(t, '#6e5446', { rivets: true, seams: [15] }); rustOver(t, 0.5); t.bevel(0, 0, W, W, 1.1, 0.7); return t; };
P.iron_block = (t) => {
  const ramp = metal(t, '#c2c6cb', { bevel: 2, sheen: true, contrast: 0.6 });
  for (const y of [10, 21]) { t.hline(3, W - 3, y, ramp[1]); t.hline(3, W - 3, y + 1, ramp[7]); }
  return t;
};
P.gold_block = (t) => {
  const ramp = metal(t, '#dcac2a', { bevel: 2, sheen: true, contrast: 0.85, brush: 0.2 });
  t.inset(4, 4, W - 4, W - 4, 0.82, 1.16);
  for (let k = 0; k < 9; k++) t.over(6 + k, 13 - k, C('#fff6c0'), 0.6);
  for (const [x, y] of [[8, 24], [22, 7], [25, 20]]) { t.px(x, y, WHITE); t.px(x - 1, y, ramp[7]); t.px(x + 1, y, ramp[7]); t.px(x, y - 1, ramp[7]); t.px(x, y + 1, ramp[7]); }
  return t;
};
P.copper_block = (t) => {
  metal(t, '#c06c44', { bevel: 2, sheen: true, contrast: 0.8 });
  const f = fbm(t.r, 3, 2);
  for (let k = 0; k < N; k++) if (f[k] < 0.3) t.over(k & W, k >> 5, C('#7a3e22'), 0.35);
  return t;
};
P.oxidized_copper = (t) => {
  const r = t.r, ramp = R('#1f5a48', '#2b705a', '#3a866c', '#4e9c80', '#66b294', '#82c6a8', '#a2dabe');
  const f = fbm(r, 4, 3), g = vnoise(r, 16), v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.5 + (f[k] - 0.5) * 0.45 + (g[k] - 0.5) * 0.2;
  t.mapc(v, ramp, 0.45);
  const cop = R('#6a3a22', '#8a4e2c', '#a8643a');
  for (let k = 0; k < N; k++) if (f[k] < 0.18) t.px(k & W, k >> 5, cop[Math.min(2, Math.floor((0.18 - f[k]) * 16))]);
  for (let k = 0; k < 8; k++) { const x = r.int(0, W), y = r.int(0, W); for (let i = 0; i < r.int(3, 8); i++) t.over(x, y + i, ramp[6], 0.4); }
  t.bevel(0, 0, W, W, 1.12, 0.78);
  return t;
};
P.brass_block = (t) => { metal(t, '#c09a44', { bevel: 2, rivets: true, sheen: true, seams: [15] }); return t; };
P.gear_block = (t) => {
  metal(t, '#3a3a40', { rivets: true });
  const g = rampOf('#c09a44', 7, 0.9);
  const gear = (cx, cy, rr, teeth) => {
    const sh = shape();
    sh.disc(cx, cy, rr);
    for (let k = 0; k < teeth; k++) { const a = (k / teeth) * Math.PI * 2; sh.disc(cx + Math.cos(a) * (rr + 1.2), cy + Math.sin(a) * (rr + 1.2), 1.5); }
    sh.disc(cx, cy, rr * 0.35, 0);
    t.shadowShape(sh, 0.5, 1, 1);
    t.fillShape(sh, (x, y) => g[Math.max(0, Math.min(6, Math.round(3.5 + (cx - x + cy - y) / rr * 2 + dith(x, y) * 0.5)))]);
    t.rimShape(sh, 1.2, 0.7);
    t.ring(cx, cy, rr * 0.62, g[2], 0.5);
  };
  gear(13, 14, 7.5, 10); gear(24, 24, 4, 7);
  return t;
};
P.pipe_side = (t) => { // a copper pipe seen along its length (the pipe's box shows columns 10-21), flanged at each end
  const ramp = rampOf('#a8683e', 8, 0.95), f = fbm(t.r, 2, 2, 0.5, 0.5, 3);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = (x - 9.5) / 12, inside = u >= 0 && u <= 1;
    const v = inside ? 0.25 + Math.sin(u * Math.PI) * 0.45 + (1 - u) * 0.22 + (at(f, x, y) - 0.5) * 0.1 : 0.15 + (at(f, x, y) - 0.5) * 0.1;
    t.px(x, y, ramp[Math.max(0, Math.min(7, Math.round(clamp(v) * 7 + dith(x, y) * 0.3)))]);
  }
  for (const y of [0, 1, 30, 31]) for (let x = 9; x <= 22; x++) t.px(x, y, ramp[y === 0 || y === 30 ? 6 : 2]);
  for (const y of [1, 30]) { rivet(t, 11, y - (y > 2 ? 1 : 0), ramp); rivet(t, 19, y - (y > 2 ? 1 : 0), ramp); }
  return t;
};
P.pipe_end = (t) => {
  const ramp = rampOf('#a8683e', 8, 0.95);
  metal(t, '#6e4a30', {});
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16);
    if (d <= 6.2 && d > 3.6) t.px(x, y, ramp[Math.max(0, Math.min(7, Math.round(4 + (16 - x + 16 - y) * 0.3)))]);
    else if (d <= 3.6) t.px(x, y, mixc(C('#0c0806'), C('#2a1a10'), clamp((d - 1) / 3)));
  }
  return t;
};
const STEEL = R('#2c333a', '#37404a', '#434d57', '#4f5a65', '#5c6873', '#6a7681', '#7a8691', '#8e9aa4');
P.steel_beam = (t) => { // an I-beam on its side: flanges top and bottom with their bolts, the web set back between them
  metal(t, '#566068', { bevel: 0, scratches: 1 });
  for (let y = 5; y <= 26; y++) for (let x = 0; x < S; x++) t.mul(x, y, 0.8);
  for (let x = 0; x < S; x++) { t.px(x, 0, STEEL[7]); t.px(x, 4, STEEL[1]); t.px(x, 5, STEEL[0]); t.px(x, 6, STEEL[2]); t.px(x, 27, STEEL[6]); t.px(x, 31, STEEL[0]); t.px(x, 26, STEEL[1]); }
  for (let x = 4; x < S; x += 8) { rivet(t, x, 2, STEEL); rivet(t, x, 29, STEEL); }
  rustOver(t, 0.12);
  return t;
};
P.steel_beam_end = (t) => {
  t.fill(C('#1e2328'));
  const sh = shape();
  sh.rect(3, 3, 28, 8); sh.rect(3, 23, 28, 28); sh.rect(13, 8, 18, 23);
  t.shadowShape(sh, 0.6);
  t.fillShape(sh, (x, y) => STEEL[Math.max(0, Math.min(7, Math.round(4.5 - (x + y - 30) * 0.06 + dith(x, y) * 0.5)))]);
  t.rimShape(sh, 1.2, 0.72);
  return t;
};
P.boiler_side = (t) => { const ramp = metal(t, '#5a4434', { seams: [6, 25] }); for (let x = 2; x < S; x += 5) { rivet(t, x, 3, rampOf('#c8a060', 6, 0.8)); rivet(t, x, 27, rampOf('#c8a060', 6, 0.8)); } t.hline(0, W, 15, ramp[2]); return t; };
P.boiler_front = (t) => {
  P.boiler_side(t);
  t.rect(7, 13, 24, 28, C('#140c0a')); t.bevel(7, 13, 24, 28, 0.7, 1.3);
  for (let y = 17; y <= 26; y++) for (let x = 10; x <= 21; x++) t.px(x, y, mixc(C('#ff9a30'), C('#a8280a'), clamp(Math.abs(x - 15.5) / 7 + (26 - y) / 14)));
  for (let x = 10; x <= 21; x += 3) t.vline(x, 17, 26, C('#2a1810'));
  t.disc(16, 7, 3.4, C('#2a2420')); t.disc(16, 7, 2.6, C('#e8e0cc')); t.line(16, 7, 17.5, 5.5, C('#a01a10')); t.px(15, 6, WHITE);
  return t;
};
P.boiler_top = (t) => { metal(t, '#4a3828', {}); t.disc(16, 16, 6, C('#1a1410')); t.ring(16, 16, 6.5, C('#8a6a4a'), 0.7); t.ring(16, 16, 7.5, C('#3a2a1c'), 0.6); return t; };
// -- glass: a frame with depth (a lit outer edge, its shadow along the top and left of the pane), the pane with a
// soft gradient and a broad reflection plus one crisp streak.  Cut-out glass keeps its pane under half alpha (a
// hole in the game) and only the streak and frame solid.
function pane(t, frame, glass, alpha, o = {}) {
  t.clearAll();
  const fw = o.fw ?? 2, fr = rampOf(frame, 6, 0.8), cut = o.cutout;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const g = (x + y) / (2 * S), band = Math.max(0, 1 - Math.abs(x - y + (o.band ?? 6)) / 7);
    const c = mixc(mixc(glass, mul(glass, 0.82), g), mixc(glass, WHITE, 0.6), band * 0.35);
    t.px(x, y, c, Math.min(cut ? 110 : 255, Math.round(alpha + band * (cut ? 20 : 40))));
  }
  const fill = (x0, y0, x1, y1) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) t.px(x, y, fr[3]); t.bevel(x0, y0, x1, y1, 1.25, 0.66); };
  fill(0, 0, W, fw - 1); fill(0, S - fw, W, W); fill(0, 0, fw - 1, W); fill(S - fw, 0, W, W);
  if (o.cross) { fill(15, 0, 16, W); fill(0, 15, W, 16); }
  if (o.mullion) fill(15, 0, 16, W);
  if (o.transom) fill(0, o.transom, W, o.transom + 1);
  // the frame's shadow along the inside top and left of each pane
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (t.a(x, y) < 255 && (t.a(x - 1, y) === 255 || t.a(x, y - 1) === 255)) { t.mul(x, y, 0.75); if (!cut) t.setA(x, y, Math.min(255, t.a(x, y) + 40)); }
  const hi = mixc(glass, WHITE, 0.82);
  const streak = o.streak ?? [[7, 13], [8, 12], [9, 11], [10, 10], [11, 9], [12, 8], [13, 7], [12, 13], [13, 12], [14, 11]];
  for (const [x, y] of streak) if (t.a(x, y) < 255) t.px(x, y, hi, cut ? 170 : Math.min(255, alpha + 110));
  return t;
}
P.glass = (t) => pane(t, C('#c8d6de'), C('#c2dcec'), 34, { fw: 1, cutout: true });
P.glass_tinted = (t) => pane(t, C('#1a1a20'), C('#2a2c3c'), 165, { fw: 1 });
P.glass_blue = (t) => pane(t, C('#3a5272'), C('#5a8ccc'), 135, { fw: 1, transom: 20 });
P.glass_teal = (t) => pane(t, C('#24525a'), C('#4a9aa4'), 140, { fw: 1, transom: 15 });
P.steel_window = (t) => pane(t, C('#25282d'), C('#b4d0e0'), 40, { fw: 2, mullion: true, cutout: true });
P.window_frame = (t) => pane(t, C('#6a4a2c'), C('#c8e0f0'), 40, { fw: 2, cross: true, cutout: true, streak: [[5, 11], [6, 10], [7, 9], [8, 8], [9, 7], [10, 6], [21, 27], [22, 26], [23, 25], [24, 24]] });
P.stained_glass = (t) => { // leaded glass: jewel-coloured pieces glowing toward their middles, dark came between them
  t.clearAll();
  const r = t.r, cols = R('#b02428', '#2846b0', '#d8b02a', '#2a9a4a', '#8a34b0', '#d86a28', '#2a8ab0');
  const L = cellsLayout(r, 4, 1.15, 0.85);
  const d = edgeDist(L.id, 5);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, p = L.id[k];
    if (p < 0) { t.px(x, y, (x + y) % 3 ? C('#18161c') : C('#2c2a32')); continue; }
    const c = cols[p % cols.length], glow = clamp(d[k] / 4);
    t.px(x, y, mixc(mul(c, 0.62), mixc(c, WHITE, 0.25), glow * 0.85 + ((x - y + 40) % 9 === 0 ? 0.15 : 0)), 200);
  }
  t.border(C('#18161c'));
  return t;
};
P.iron_bars = (t) => {
  t.clearAll();
  const ramp = rampOf('#56565c', 6, 0.9);
  for (let x = 2; x < S; x += 8) { t.vline(x - 1, 0, W, ramp[4]); t.vline(x, 0, W, ramp[3]); t.vline(x + 1, 0, W, ramp[1]); }
  for (const y of [3, S - 4]) { t.hline(0, W, y - 1, ramp[5]); t.hline(0, W, y, ramp[3]); t.hline(0, W, y + 1, ramp[1]); for (let x = 2; x < S; x += 8) rivet(t, x, y, ramp); }
  return t;
};
// -- lights
P.neon = (t, p) => { // a glass tube bent into a sign on a dark board, glowing on the board around it
  t.fill(C('#0e0e12'));
  const r = t.r, c = C(p || '#3cf0ff'), core = mixc(c, WHITE, 0.6);
  const board = fbm(r, 4, 2);
  for (let k = 0; k < N; k++) t.over(k & W, k >> 5, C('#1c1c24'), board[k] * 0.6);
  const sh = shape(), kind = r.int(0, 3);
  sh.rect(4, 4, 27, 5); sh.rect(4, 26, 27, 27); sh.rect(4, 4, 5, 27); sh.rect(26, 4, 27, 27);
  if (kind === 0) { sh.rect(10, 11, 21, 12); sh.rect(10, 19, 21, 20); }
  else if (kind === 1) { sh.ring(16, 16, 6, 1, 0.8); sh.rect(15, 10, 16, 21); }
  else if (kind === 2) { for (let i = 0; i < 10; i++) { sh.rect(10 + i, 10 + i, 11 + i, 11 + i); sh.rect(21 - i, 10 + i, 22 - i, 11 + i); } }
  else { sh.line(9, 21, 13, 11); sh.line(13, 11, 18, 21); sh.line(18, 21, 22, 11); sh.line(10, 21, 14, 11); sh.line(14, 11, 19, 21); sh.line(19, 21, 23, 11); }
  const g = blur(Float32Array.from(sh.m), 2);
  for (let k = 0; k < N; k++) t.over(k & W, k >> 5, c, clamp(g[k] * 1.4) * 0.5);
  t.fillShape(sh, c);
  for (let k = 0; k < N; k++) if (sh.m[k] && !sh.has((k & W) - 1, k >> 5) || sh.m[k] && !sh.has(k & W, (k >> 5) - 1)) t.px(k & W, k >> 5, core);
  return t;
};
P.lamp_block = (t) => { // a lantern of amber glass in a bronze frame, brightest at its heart
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const d = Math.hypot((x % 16) + 0.5 - 8, (y % 16) + 0.5 - 8) / 9;
    t.px(x, y, mixc(C('#fff6d4'), mixc(C('#ffd070'), C('#e09030'), clamp((d - 0.4) / 0.6)), clamp(d)));
  }
  const fr = rampOf('#6a5232', 6, 0.9);
  for (const g of [0, 15, 16, 31]) { t.hline(0, W, g, fr[g === 15 || g === 31 ? 1 : 4]); t.vline(g, 0, W, fr[g === 15 || g === 31 ? 1 : 4]); }
  for (const [x, y] of [[0, 0], [15, 15], [0, 15], [15, 0]]) rivet(t, x + 1, y + 1, fr);
  return t;
};
P.led_panel = (t) => {
  const f = fbm(t.r, 2, 2);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) t.px(x, y, mixc(C('#eef2f8'), WHITE, clamp(0.55 + f[y * S + x] * 0.3 - Math.max(Math.abs(x - 15.5), Math.abs(y - 15.5)) / 40)));
  t.border(C('#aab0b8'), 255, 1); t.bevel(1, 1, W - 1, W - 1, 0.9, 1.0); t.border(C('#c8ccd2'));
  t.hline(1, W - 1, 1, C('#8e949c')); t.vline(1, 1, W - 1, C('#8e949c'));
  return t;
};
P.lamp_top = (t) => { // a lantern head: amber panes between the frame bars along the top (seen on its sides), an iron plate below
  metal(t, '#2c2c30', { bevel: 0, scratches: 0 });
  for (let y = 1; y <= 10; y++) for (let x = 0; x < S; x++) {
    const u = (x % 6) / 5, d = Math.abs(y - 6) / 5;
    t.px(x, y, mixc(C('#fff4c8'), C('#f0a040'), clamp(Math.abs(u - 0.5) + d * 0.6)));
  }
  for (let x = 0; x < S; x += 6) t.vline(x, 1, 10, C('#1c1c20'));
  t.hline(0, W, 0, C('#3a3a40')); t.hline(0, W, 11, C('#1c1c20'));
  t.disc(16, 22, 3.5, C('#ffe8a0')); t.disc(16, 22, 2, C('#fffbe8'));
  return t;
};
P.lamp_post = (t) => { // the post (columns 12-19 show on its box): a dark iron tube lit from the left
  const ramp = R('#141418', '#1c1c21', '#25252b', '#2f2f36', '#3b3b43', '#4a4a53', '#5c5c66');
  t.fill(ramp[1]);
  for (let y = 0; y < S; y++) for (let x = 11; x <= 20; x++) { const u = (x - 10.5) / 10; t.px(x, y, ramp[Math.max(0, Math.min(6, Math.round(1 + Math.sin(u * Math.PI) * 3.5 + (1 - u) * 1.5 + dith(x, y) * 0.3)))]); }
  for (const y of [8, 24]) { t.hline(11, 20, y, ramp[0]); t.hline(11, 20, y - 1, ramp[5]); }
  return t;
};
P.signal_box = (t) => { metal(t, '#22252a', { rivets: true }); return t; };
P.signal_face = (t) => { // three lamps in their visors, inside the head's box (columns 10-21, rows 0-21)
  metal(t, '#1c1e22', { bevel: 0, scratches: 0 });
  t.rect(10, 0, 21, 21, C('#121316'));
  for (const [cy, col] of [[3.5, '#ff3a2a'], [10.5, '#ffb020'], [17.5, '#34e070']]) {
    t.hline(10, 21, Math.floor(cy - 3.5), C('#2e3036'));
    t.disc(16, cy, 3.2, C('#08080a')); t.disc(16, cy, 2.6, C(col)); t.disc(15.4, cy - 0.6, 1.1, mixc(C(col), WHITE, 0.65));
  }
  return t;
};
P.scrap_heap = (t) => {
  rock(t, R('#241d18', '#2e2620', '#3a3028', '#463a30', '#53453a', '#615144'), { cells: 6, lump: 0.9, shade: 1, cracks: 0 });
  const r = t.r, cols = [rampOf('#8a4a2a', 5, 0.9), rampOf('#9aa0a8', 5, 0.9), rampOf('#6a6e74', 5, 0.9), rampOf('#b0703a', 5, 0.9)];
  for (const [x, y, s] of scatter(r, 10, 1)) {
    const sh = shape(), rp = cols[Math.floor(s * 13) % 4];
    if (s < 0.4) sh.rect(x, y, x + 3 + r.int(1, 4), y + 1 + r.int(0, 2));
    else if (s < 0.7) sh.disc(x, y, 1.5 + s * 1.5);
    else sh.stroke(x, y, x + 5, y + r.int(-3, 3), 1.6);
    t.shadowShape(sh, 0.55); t.fillShape(sh, (px, py) => rp[Math.max(0, Math.min(4, 2 + ((px + py) % 3 === 0 ? 1 : 0)))]); t.rimShape(sh, 1.3, 0.65);
  }
  rustOver(t, 0.2, false);
  return t;
};
P.sail = (t) => { // canvas: a fine weave, a lapped seam every few hand-widths, soft folds
  const r = t.r, ramp = R('#b8ae96', '#c8bea6', '#d6ccb4', '#e2d9c2', '#ece4ce', '#f4eedb');
  const f = fbm(r, 2, 2, 0.5, 0.5, 2), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) v[y * S + x] = 0.6 + (f[y * S + x] - 0.5) * 0.35 + ((x + y) % 2 ? 0.04 : -0.04) + Math.sin(x * 0.3 + f[y * S + x] * 3) * 0.06;
  t.mapc(v, ramp, 0.35);
  for (const y of [7, 23]) { t.hline(0, W, y, ramp[1]); t.hline(0, W, y + 1, ramp[5]); for (let x = 1; x < S; x += 3) t.px(x, y - 1, ramp[2]); }
  return t;
};
// knitted wool: columns of V-shaped stitches (each leg lit on its left, a dark gap under each row), a little fuzz.
// Stitch rows are 5 and 6 pixels tall (5 5 6 5 5 6) so the fabric wraps seamlessly.
const STITCH = [[0.8, 0.4, 0.4, 0.62], [0.85, 0.75, 0.5, 0.58], [0.55, 0.9, 0.65, 0.4], [0.3, 0.75, 0.6, 0.25], [0.15, 0.25, 0.25, 0.12]];
const STITCH_ROW = (() => { const m = [], id = []; [5, 5, 6, 5, 5, 6].forEach((h, i) => { const rows = h === 5 ? [0, 1, 2, 3, 4] : [0, 1, 2, 2, 3, 4]; for (const q of rows) { m.push(q); id.push(i); } }); return { m, id }; })();
function knit(t, base, o = {}) {
  const r = t.r, c = typeof base === 'string' ? C(base) : base;
  const ramp = rampOf(c, 7, o.contrast ?? 0.62);
  const f = fbm(r, 3, 2), tone = new Float32Array(64), fz = vnoise(r, 16);
  for (let i = 0; i < 64; i++) tone[i] = (r() - 0.5) * 0.1;
  const v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, st = STITCH[STITCH_ROW.m[y]][x & 3];
    v[k] = 0.12 + st * 0.7 + tone[(STITCH_ROW.id[y] * 8 + (x >> 2)) & 63] + (f[k] - 0.5) * 0.16 + (fz[k] - 0.5) * 0.06;
  }
  t.map(v, ramp, 0.2);
  return ramp;
}
P.wool = (t, p) => { knit(t, colorParam(p, '#e8e8e8')); return t; };
P.lacquer_red = (t) => {
  const ramp = rampOf('#a82420', 7, 0.8), f = fbm(t.r, 2, 3, 0.5, 3, 0.5), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) v[y * S + x] = 0.42 + (f[y * S + x] - 0.5) * 0.25 + Math.max(0, 1 - Math.abs(x - y + 6) / 5) * 0.3 - (x + y) / (2 * S) * 0.12;
  t.smoothMap(v, ramp);
  t.bevel(0, 0, W, W, 1.12, 0.72); t.inset(3, 3, W - 3, W - 3, 0.85, 1.1);
  for (let x = 4; x < W - 3; x += 3) { t.px(x, 1, C('#d8b048')); }
  return t;
};
P.tatami = (t) => {
  const r = t.r, ramp = R('#7a7040', '#8c824c', '#9e9458', '#aea464', '#bcb270', '#c8c07c');
  const f = fbm(r, 3, 2), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) v[y * S + x] = 0.5 + ((y % 2) ? -0.12 : 0.1) + ((x * 3 + (y >> 1)) % 7 === 0 ? -0.1 : 0) + (f[y * S + x] - 0.5) * 0.2;
  t.mapc(v, ramp, 0.3);
  const heri = R('#1c2a1e', '#26382a', '#324636', '#c8b878');
  for (const y0 of [0, S - 3]) for (let y = y0; y < y0 + 3; y++) for (let x = 0; x < S; x++) t.px(x, y, heri[y === y0 ? 2 : y === y0 + 2 ? 0 : (x % 4 === 0 ? 3 : 1)]);
  return t;
};
P.paper_screen = (t) => { // shoji: washi paper glowing a little toward the middle of each pane, a lattice of thin bars (opaque all over)
  const f = fbm(t.r, 4, 2);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const d = Math.max(Math.abs((x % 8) - 3.5), Math.abs((y % 8) - 3.5)) / 4;
    t.px(x, y, mixc(C('#f6f0de'), C('#ddd2b6'), clamp(d * 0.5 + (f[y * S + x] - 0.5) * 0.4)));
  }
  const w = R('#2e2014', '#3e2c1c', '#5a4430');
  t.rect(0, 0, W, 1, w[1]); t.rect(0, S - 2, W, W, w[0]); t.rect(0, 0, 1, W, w[1]); t.rect(S - 2, 0, W, W, w[0]);
  for (const g of [8, 16, 24]) { t.hline(1, S - 2, g, w[1]); t.vline(g, 1, S - 2, w[1]); t.hline(1, S - 2, g + 1, mixc(C('#d8ccb0'), w[2], 0.3)); }
  t.hline(1, S - 2, 0, w[2]); t.vline(0, 1, S - 2, w[2]);
  return t;
};
// -- the lost civilisation: pale weathered stone with gold inlay and blue rune light
const ANC = R('#5c6264', '#6a7072', '#787e80', '#878c8d', '#969a9a', '#a5a9a8', '#b4b7b5', '#c4c6c3');
const ANCM = R('#3e4246', '#4a4e52', '#565a5e');
const GOLD = R('#5a3e12', '#7e5a1c', '#a27a28', '#c49a38', '#dcb84e', '#f0d474', '#fff0b0');
function ancientWall(t, o = {}) {
  const L = o.layout || bond(8, 16, 1, 1, 0.25);
  const info = masonry(t, L, { ramp: ANC, mortar: ANCM, variants: [{ p: 3 }, { p: 1, h: 30, s: 1.6, v: 0.97 }, { p: 1, h: -20, s: 1.3, v: 1.03 }], tone: 0.22, bevel: 2.2, bump: 0.3, grain: 0.28, chips: o.chips ?? 1.2, chipSize: 2, pits: 14, shade: 0.9 });
  for (const [x, y] of scatter(t.r, 4)) if (L.id[(y & W) * S + (x & W)] >= 0) { t.pw(x, y, GOLD[5]); t.pw(x + 1, y + 1, GOLD[1]); }
  return { L, info };
}
P.ancient_bricks = (t) => { ancientWall(t); return t; };
P.ancient_bricks_mossy = (t) => {
  const { L, info } = ancientWall(t);
  const f = fbm(t.r, 3, 3), cover = new Float32Array(N);
  for (let k = 0; k < N; k++) cover[k] = f[k] * 0.72 + (L.id[k] < 0 ? 0.22 : (1 - Math.min(1, info.d[k] / 3)) * 0.15) + (1 - (k >> 5) / S) * 0.1;
  mossOver(t, cover, MOSS, 0.62);
  return t;
};
P.ancient_bricks_cracked = (t) => { ancientWall(t, { chips: 2 }); for (let k = 0; k < 4; k++) crack(t, C('#33363a'), ANC[7], 10); return t; };
// a carved line: a groove whose upper-left wall is in shadow and lower-right wall lit; inlaid with gold if asked
function carve(t, sh, gold = false) {
  if (gold) { t.fillShape(sh, (x, y) => GOLD[Math.max(1, Math.min(6, Math.round(3.5 + (16 - x + 16 - y) * 0.05 + dith(x, y) * 0.6)))]); t.rimShape(sh, 1.25, 0.7); t.shadowShape(sh, 0.7); return; }
  for (let k = 0; k < N; k++) if (sh.m[k]) { const x = k & W, y = k >> 5; t.mul(x, y, !sh.has(x - 1, y) || !sh.has(x, y - 1) ? 0.5 : 0.68); }
  for (let k = 0; k < N; k++) if (!sh.m[k]) { const x = k & W, y = k >> 5; if (sh.has(x - 1, y) || sh.has(x, y - 1)) t.mul(x, y, 1.18); }
}
P.ancient_tiles = (t) => {
  const L = tileGrid(16);
  masonry(t, L, { ramp: R('#7e7c76', '#8e8c86', '#9e9c96', '#aeaca6', '#bebcb6', '#cccac4', '#d8d6d0'), mortar: R('#4a4842', '#56544e', '#625f59'), tone: 0.16, bevel: 1.6, bump: 0.15, grain: 0.2, shade: 0.7, pits: 8, chips: 0.6 });
  for (const [cx, cy] of [[7.5, 7.5], [23.5, 23.5]]) { const sh = shape(); sh.ring(cx, cy, 4.2, 1, 0.75); sh.disc(cx, cy, 1.2); carve(t, sh, true); }
  for (const [cx, cy] of [[23.5, 7.5], [7.5, 23.5]]) { const sh = shape(); sh.rect(cx - 4.5, cy - 0.5, cx + 3.5, cy); sh.rect(cx - 0.5, cy - 4.5, cx, cy + 3.5); carve(t, sh, true); }
  return t;
};
P.ancient_glyphs = (t) => {
  rock(t, R('#706c60', '#7e7a6e', '#8c887c', '#9a968a', '#a8a498', '#b6b2a6', '#c2beb2'), { cells: 3, lump: 0.35, shade: 0.55, cracks: 1, bias: 0.52 });
  const r = t.r;
  for (let gy = 0; gy < 3; gy++) for (let gx = 0; gx < 3; gx++) { // a 3x3 field of carved signs, a few inlaid with gold
    const x0 = 2 + gx * 10, y0 = 2 + gy * 10, kind = r.int(0, 5), sh = shape();
    if (kind === 0) { sh.ring(x0 + 3.5, y0 + 3.5, 3, 1, 0.7); sh.rect(x0 + 3, y0 + 3, x0 + 4, y0 + 4); }
    else if (kind === 1) { sh.line(x0, y0 + 7, x0 + 3, y0); sh.line(x0 + 4, y0, x0 + 7, y0 + 7); sh.hline(x0 + 2, x0 + 5, y0 + 4); }
    else if (kind === 2) { sh.vline(x0 + 3, y0, y0 + 7); sh.hline(x0, x0 + 7, y0 + 2); sh.rect(x0, y0 + 4, x0 + 1, y0 + 5); sh.rect(x0 + 6, y0 + 4, x0 + 7, y0 + 5); }
    else if (kind === 3) { sh.rect(x0 + 1, y0 + 1, x0 + 6, y0 + 6); sh.rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, 0); sh.rect(x0 + 3, y0 + 3, x0 + 4, y0 + 4); }
    else if (kind === 4) { for (let k = 0; k < 4; k++) sh.rect(x0 + k * 2, y0 + 7 - k * 2, x0 + k * 2, y0 + 7 - k * 2); sh.hline(x0, x0 + 7, y0); sh.line(x0, y0, x0 + 6, y0 + 6); }
    else { sh.disc(x0 + 3.5, y0 + 3, 2.2); sh.vline(x0 + 3, y0 + 5, y0 + 7); sh.vline(x0 + 4, y0 + 5, y0 + 7); }
    carve(t, sh, (gx + gy * 3 + kind) % 4 === 0);
  }
  return t;
};
P.ancient_pillar = (t) => {
  const r = t.r, f = fbm(r, 3, 2, 0.5, 0.5, 2), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const u = (x % 8) / 8; v[y * S + x] = (u < 0.15 ? 0.82 : 0.32 + ((u - 0.15) / 0.85) * 0.42) + (f[y * S + x] - 0.5) * 0.18; }
  t.mapc(v, ANC, 0.35);
  for (const y of [0, 1, S - 2, S - 1]) for (let x = 0; x < S; x++) t.px(x, y, GOLD[y === 0 || y === S - 2 ? 5 : 2]);
  t.hline(0, W, 2, ANC[1]); t.hline(0, W, S - 3, ANC[6]);
  return t;
};
P.ancient_pillar_top = (t) => {
  t.mapc(fbm(t.r, 3, 2).map((v) => 0.4 + v * 0.3), ANC, 0.4);
  t.ring(16, 16, 13, GOLD[4], 0.8); t.ring(16, 16, 12, GOLD[1], 0.5); t.ring(16, 16, 8, ANC[1], 0.6); t.ring(16, 16, 7.2, ANC[7], 0.5);
  return t;
};
P.ancient_trim = (t) => {
  ancientWall(t, { layout: courses([{ h: 16, w: [32], off: 0 }, { h: 16, w: [32], off: 16 }], 1, 1) });
  const sh = shape();
  sh.rect(0, 11, W, 20);
  t.fillShape(sh, (x, y) => GOLD[Math.max(1, Math.min(5, Math.round(3 + (y < 13 ? 1.5 : y > 18 ? -1.5 : 0) + dith(x, y) * 0.5)))]);
  t.hline(0, W, 11, GOLD[6]); t.hline(0, W, 20, GOLD[0]); t.hline(0, W, 21, mul(ANC[0], 0.8));
  for (let x = 1; x < S; x += 8) { const m = shape(); m.rect(x, 13, x + 5, 18); m.rect(x + 2, 15, x + 3, 16, 0); carve(t, m); }
  return t;
};
P.rune_lamp = (t) => {
  ancientWall(t, { layout: courses([{ h: 16, w: [32], off: 8 }, { h: 16, w: [32], off: 24 }], 1, 1), chips: 0.3 });
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16);
    if (d < 10.5) t.px(x, y, d > 9.2 ? C('#24343e') : mixc(C('#f0fcff'), mixc(C('#7ad8f4'), C('#2a8ac0'), clamp((d - 3) / 6)), clamp(d / 4)));
    else if (d < 13) t.over(x, y, C('#6ad0f0'), (13 - d) / 2.5 * 0.35);
  }
  for (let k = 0; k < 4; k++) { const a = (k / 4) * Math.PI * 2 + 0.785, sh = shape(); sh.stroke(16 + Math.cos(a) * 10.5, 16 + Math.sin(a) * 10.5, 16 + Math.cos(a) * 14, 16 + Math.sin(a) * 14, 1.6); carve(t, sh, true); }
  return t;
};
P.ancient_core = (t) => { // a captive light: a radiant orb in a gilded cage, swirling within
  const f = fbm(t.r, 2, 3);
  t.fill(C('#16242e'));
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const dx = x + 0.5 - 16, dy = y + 0.5 - 16, d = Math.hypot(dx, dy) / 13;
    if (d > 1) { t.over(x, y, C('#2a5a7a'), clamp(1.3 - d) * 0.8); continue; }
    const swirl = Math.sin(Math.atan2(dy, dx) * 3 + d * 9 + f[y * S + x] * 4) * 0.5 + 0.5;
    const v = clamp((1 - d) * 0.85 + swirl * 0.2 + (-dx - dy) * 0.012);
    t.px(x, y, mixc(mixc(C('#1e70b0'), C('#62d4f6'), clamp(v * 1.5)), C('#f6feff'), clamp((v - 0.55) * 2.2)));
  }
  const sh = shape();
  sh.ring(16, 16, 13.6, 1, 1.1);
  for (let k = 0; k < 4; k++) { const a = (k / 4) * Math.PI * 2 + 0.785; sh.stroke(16 + Math.cos(a) * 11, 16 + Math.sin(a) * 11, 16 + Math.cos(a) * 16, 16 + Math.sin(a) * 16, 2); }
  carve(t, sh, true);
  t.disc(12, 11, 2, WHITE);
  return t;
};
P.jade_block = (t) => {
  const r = t.r, ramp = R('#1a5a3e', '#226c4a', '#2c8058', '#3a9468', '#4ea87a', '#68bc90', '#8ad0a8', '#b2e2c6');
  const f = fbm(r, 3, 4, 0.55), cloud = fbm(r, 2, 2), v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.3 + f[k] * 0.45 + (cloud[k] - 0.5) * 0.2 + (1 - smooth(Math.abs(cloud[k] - 0.5) / 0.03)) * 0.2;
  t.smoothMap(v, ramp);
  t.bevel(0, 0, W, W, 1.15, 0.75);
  for (let k = 0; k < 6; k++) t.over(4 + k, 10 - k, WHITE, 0.3);
  return t;
};

// ================================================================================================ furniture & fixtures
const WOODR = (hex) => rampOf(hex, 7, 0.95);
const BRASS = R('#5a4018', '#7c5a24', '#a07a34', '#c09a48', '#d8b860', '#ecd27e', '#fff0b8');
const IRON = R('#18181c', '#222227', '#2c2c32', '#38383f', '#46464e', '#56565f', '#686872');
// a raised (fielded) panel set into a frame: shadow on its upper-left recess line, light on the lower-right one,
// then the raised field lit along its top-left
function fieldPanel(t, x0, y0, x1, y1) {
  t.inset(x0, y0, x1, y1, 0.7, 1.15);
  t.bevel(x0 + 1, y0 + 1, x1 - 1, y1 - 1, 1.12, 0.84);
  t.bevel(x0 + 2, y0 + 2, x1 - 2, y1 - 2, 1.05, 0.93);
}
// a brass knob or pull
function knob(t, x, y, w = 1) {
  if (w <= 1) { t.px(x, y, BRASS[5]); t.px(x + 1, y, BRASS[3]); t.px(x, y + 1, BRASS[2]); t.px(x + 1, y + 1, BRASS[1]); t.mulc(x + 2, y + 1, 0.7); t.mulc(x + 1, y + 2, 0.7); return; }
  t.hline(x, x + w, y, BRASS[5]); t.hline(x, x + w, y + 1, BRASS[2]); t.px(x, y + 1, BRASS[4]); t.hline(x + 1, x + w + 1, y + 2, mul(t.get(x + 1, y + 2), 0.7));
}
// a wooden frame of boards (stiles and rails) around the texture's edge
function woodFrame(t, ramp, w = 2) {
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const onRail = y < w || y >= S - w, onStile = x < w || x >= S - w;
    if (!onRail && !onStile) continue;
    const v = 0.45 + Math.sin((onStile && !onRail ? y : x) * 0.5 + (onStile ? x : y) * 2) * 0.06 + (y === 0 || x === 0 ? 0.18 : 0) + (y === W || x === W ? -0.25 : 0);
    t.px(x, y, ramp[Math.max(0, Math.min(ramp.length - 1, Math.round(clamp(v) * (ramp.length - 1))))]);
  }
  t.inset(w, w, W - w, W - w, 0.72, 1.1);
}
P.bed = (t, p) => { // the top: the head half (upper half of the texture) a sheet and a plump pillow, the foot half the blanket
  const c = p === 'straw' ? C('#c8a85a') : colorParam(p, '#a02722');
  if (p === 'bedroll') {
    const ramp = rampOf('#6a7a4a', 7, 0.7), f = fbm(t.r, 3, 2), v = new Float32Array(N);
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) v[y * S + x] = 0.5 + (f[y * S + x] - 0.5) * 0.3 + (y % 9 === 4 ? -0.3 : 0) + ((x + y) % 2 ? 0.03 : -0.03);
    t.mapc(v, ramp, 0.35);
    t.rect(0, 2, W, 9, C('#8a7656')); t.bevel(0, 2, W, 9, 1.15, 0.75); for (let x = 2; x < S; x += 4) t.px(x, 5, C('#6a5a40'));
    return t;
  }
  const blanket = knit(t, p === 'white' ? C('#d8dce0') : c, { contrast: 0.55 });
  const sheet = R('#b8b2a6', '#cec8bc', '#e0dbd0', '#ece8df', '#f6f3ec', '#fdfcf8');
  for (let y = 0; y < 16; y++) for (let x = 0; x < S; x++) t.px(x, y, sheet[Math.max(0, Math.min(5, Math.round(3.6 - Math.abs(x - 15.5) / 16 * 1.2 + dith(x, y) * 0.4)))]);
  const pil = shape(); pil.rect(3, 3, 28, 11); pil.px(3, 3, 0); pil.px(28, 3, 0); pil.px(3, 11, 0); pil.px(28, 11, 0);
  t.shadowShape(pil, 0.8);
  t.fillShape(pil, (x, y) => sheet[Math.max(1, Math.min(5, Math.round(4.6 - Math.abs(y - 6.5) / 4.5 * 1.6 - (x > 25 ? 0.6 : 0) + dith(x, y) * 0.4)))]);
  t.rimShape(pil, 1.03, 0.84);
  t.hline(5, 26, 7, sheet[3]);
  for (let x = 0; x < S; x++) { t.px(x, 13, sheet[5]); t.px(x, 14, sheet[4]); t.px(x, 15, mul(blanket[1], 0.9)); }   // the sheet folded over the blanket
  for (let y = 16; y < S; y++) for (let x = 0; x < S; x += 8) t.px(x, y, blanket[1]);                                 // quilting seams
  for (let x = 0; x < S; x++) t.px(x, 23, blanket[2]);
  return t;
};
const CHESTW = WOODR('#8e5e30');
P.chest_side = (t) => {
  planks(t, CHESTW, { ph: 8, knots: 0.3 });
  const band = (x0, x1, y0, y1) => { t.rect(x0, y0, x1, y1, IRON[3]); t.bevel(x0, y0, x1, y1, 1.3, 0.6); };
  band(0, 3, 0, W); band(28, W, 0, W); band(0, W, 0, 3); band(0, W, 28, W);
  for (const [x, y] of [[1, 6], [1, 24], [29, 6], [29, 24], [8, 1], [22, 1], [8, 29], [22, 29]]) rivet(t, x, y, IRON);
  t.hline(4, 27, 12, C('#2a1a0c')); t.hline(4, 27, 13, CHESTW[5]);
  return t;
};
P.chest_top = (t) => {
  planks(t, CHESTW, { ph: 8, vertical: true, knots: 0.3 });
  for (const x0 of [6, 22]) { t.rect(x0, 0, x0 + 3, W, IRON[3]); t.bevel(x0, 0, x0 + 3, W, 1.3, 0.6); rivet(t, x0 + 1, 6, IRON); rivet(t, x0 + 1, 24, IRON); }
  t.bevel(0, 0, W, W, 1.15, 0.7, 2);
  return t;
};
P.chest_front = (t) => {
  P.chest_side(t);
  const sh = shape(); sh.rect(12, 10, 19, 19); sh.px(12, 19, 0); sh.px(19, 19, 0);
  t.shadowShape(sh, 0.55); t.fillShape(sh, (x, y) => BRASS[Math.max(1, Math.min(6, Math.round(4 - (x - 12) * 0.2 - (y - 10) * 0.15 + dith(x, y) * 0.5)))]); t.rimShape(sh, 1.2, 0.7);
  t.rect(15, 13, 16, 14, C('#1a1008')); t.px(15, 15, C('#1a1008')); t.px(16, 15, C('#1a1008'));
  return t;
};
P.barrel_side = (t) => { // staves bulging toward the middle, iron hoops with their rivets
  const ramp = WOODR('#7e5230'), r = t.r, f = fbm(r, 2, 3, 0.5, 0.5, 3);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const st = x % 6, bulge = Math.sin((y / W) * Math.PI) * 0.12;
    const v = 0.42 + bulge + Math.sin(((st + 0.5) / 6) * Math.PI) * 0.18 + (f[y * S + x] - 0.5) * 0.2 + Math.sin(y * 0.8 + x) * 0.03 - (st === 0 ? 0.32 : 0) + (st === 1 ? 0.06 : 0);
    t.px(x, y, ramp[Math.max(0, Math.min(6, Math.round(clamp(v) * 6 + dith(x, y) * 0.35)))]);
  }
  for (const y0 of [4, 25]) { for (let x = 0; x < S; x++) { t.px(x, y0, IRON[5]); t.px(x, y0 + 1, IRON[3]); t.px(x, y0 + 2, IRON[1]); t.mul(x, y0 + 3, 0.7); } for (let x = 3; x < S; x += 12) rivet(t, x, y0, IRON); }
  return t;
};
P.barrel_top = (t) => {
  const ramp = WOODR('#8a5c34');
  planks(t, ramp, { ph: 6, vertical: true, knots: 0.2, tone: 0.2 });
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16);
    if (d > 14.5) t.px(x, y, IRON[(x + y) % 3 === 0 ? 4 : 3]);
    else if (d > 13.2) t.px(x, y, ramp[0]);
    else if (d > 12.4) t.mul(x, y, 0.8);
  }
  t.disc(21, 20, 1.8, ramp[1]); t.disc(20.6, 19.6, 1, ramp[4]);
  return t;
};
P.crate = (t) => {
  const ramp = WOODR('#a37c4a');
  planks(t, ramp, { ph: 8, knots: 0.35 });
  const sh = shape();
  sh.rect(0, 0, W, 2); sh.rect(0, S - 3, W, W); sh.rect(0, 0, 2, W); sh.rect(S - 3, 0, W, W);
  for (let k = 3; k < S - 3; k++) sh.rect(k - 1, S - 1 - k - 1, k + 1, S - 1 - k);
  const fr = WOODR('#7a5a32');
  t.shadowShape(sh, 0.62);
  t.fillShape(sh, (x, y) => fr[Math.max(0, Math.min(6, Math.round(3.4 + Math.sin((x + y) * 0.7) * 0.6 + dith(x, y) * 0.4)))]);
  t.rimShape(sh, 1.25, 0.7);
  for (const [x, y] of [[1, 1], [W - 2, 1], [1, W - 2], [W - 2, W - 2]]) { t.px(x, y, IRON[5]); t.px(x + 1, y + 1, IRON[1]); }
  return t;
};
const BOOKS = ['#7a1e1e', '#1e3a72', '#2a5a2a', '#8a6a20', '#5a2a6a', '#2e2e32', '#9a5420', '#1e5a5a', '#6a1e3a', '#4a3424', '#7a7468'];
function bookRow(t, r, x0, x1, yb, hmax) {
  let x = x0;
  while (x <= x1) {
    const w = r.int(2, 3), h = r.int(hmax - 4, hmax), c = C(r.pick(BOOKS)), rp = rampOf(c, 5, 0.8);
    if (x + w - 1 > x1) break;
    if (r() < 0.1 && x + 3 <= x1) { // a book leaning on its neighbour
      for (let k = 0; k < h - 1; k++) { t.px(x + Math.round(k * 0.3), yb - k, rp[2]); t.px(x + 1 + Math.round(k * 0.3), yb - k, rp[1]); }
      x += 3; continue;
    }
    for (let yy = yb - h + 1; yy <= yb; yy++) for (let xx = x; xx < x + w; xx++) t.px(xx, yy, rp[xx === x ? 3 : xx === x + w - 1 ? 1 : 2]);
    t.hline(x, x + w - 1, yb - h + 1, rp[4]);
    t.hline(x, x + w - 1, yb - h + 3, BRASS[4]); t.hline(x, x + w - 1, yb - 2, BRASS[2]);
    t.mulc(x + w, yb - h + 2, 0.75);
    x += w + (r() < 0.12 ? 1 : 0);
  }
}
P.bookshelf = (t) => {
  const r = t.r, wood = WOODR('#7e5632');
  t.fill(C('#22160c'));
  for (const yb of [13, 29]) { for (let y = yb - 11; y <= yb; y++) for (let x = 2; x <= 29; x++) t.px(x, y, mixc(C('#160e08'), C('#2e1e12'), (yb - y) / 12)); bookRow(t, r, 2, 29, yb, 11); }
  for (const [y0, y1] of [[0, 1], [14, 17], [30, 31]]) for (let y = y0; y <= y1; y++) for (let x = 0; x < S; x++) t.px(x, y, wood[y === y0 ? 5 : y === y1 ? 1 : 3]);
  for (const [x0, x1] of [[0, 1], [30, 31]]) for (let x = x0; x <= x1; x++) for (let y = 0; y < S; y++) t.px(x, y, wood[x === x0 ? 4 : 2]);
  for (let x = 2; x < 30; x++) { t.mul(x, 2, 0.7); t.mul(x, 18, 0.7); }
  return t;
};
P.books_pile = (t) => { // a stack of books (the potted box shows its lower half on the sides, the top from above)
  t.clearAll();
  const r = t.r;
  let y = 31;
  for (let k = 0; k < 6; k++) {
    const x0 = 8 + r.int(-1, 2), x1 = 23 + r.int(-2, 1), h = r.int(3, 4), c = C(BOOKS[(k * 3 + r.int(0, 9)) % BOOKS.length]), rp = rampOf(c, 5, 0.8);
    for (let yy = y - h + 1; yy <= y; yy++) for (let x = x0; x <= x1; x++) t.px(x, yy, yy === y - h + 1 ? rp[4] : x === x1 ? rp[1] : rp[2]);
    t.hline(x0 + 1, x1, y - 1, C('#ece4cc')); if (h > 3) t.hline(x0 + 1, x1, y - 2, C('#d8d0b8'));
    t.vline(x0, y - h + 1, y, rp[3]); t.vline(x0 + 2, y - h + 1, y, BRASS[4]);
    y -= h;
  }
  return t;
};
const COUNTERW = WOODR('#6e4a2c');
P.counter_front = (t) => {
  planks(t, COUNTERW, { ph: 8, vertical: true, knots: 0.2 });
  t.rect(0, 0, W, 4, COUNTERW[1]); t.hline(0, W, 0, COUNTERW[5]); t.hline(0, W, 4, COUNTERW[0]);
  fieldPanel(t, 4, 9, 27, 28); knob(t, 14, 12, 3);
  return t;
};
P.counter_side = (t) => { planks(t, COUNTERW, { ph: 8, vertical: true, knots: 0.2 }); t.rect(0, 0, W, 4, COUNTERW[1]); t.hline(0, W, 0, COUNTERW[5]); t.hline(0, W, 4, COUNTERW[0]); fieldPanel(t, 4, 9, 27, 28); return t; };
P.counter_top = (t) => { // a polished wooden top: long grain, a sheen, a rounded nosing all round
  const ramp = R('#3e2a16', '#4c341c', '#5a3e23', '#68492b', '#765434', '#84603e', '#946d48'), f = fbm(t.r, 2, 3, 0.5, 0.5, 3), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const k = y * S + x; v[k] = 0.42 + (f[k] - 0.5) * 0.3 + Math.sin(y * 1.1 + f[k] * 6) * 0.07 + Math.max(0, 1 - Math.abs(x - y + 6) / 5) * 0.18; }
  t.smoothMap(v, ramp);
  t.bevel(0, 0, W, W, 1.18, 0.72, 2);
  return t;
};
P.shop_counter_side = (t) => {
  planks(t, WOODR('#7e5230'), { ph: 8 });
  t.rect(0, 0, W, 4, C('#3a2a18')); t.hline(0, W, 0, C('#6a5030'));
  const sh = shape(); sh.rect(4, 8, 27, 27);
  t.shadowShape(sh, 0.6); t.fillShape(sh, (x, y) => BRASS[Math.max(1, Math.min(5, Math.round(3.5 - (x - 4) * 0.04 - (y - 8) * 0.04 + dith(x, y) * 0.5)))]); t.rimShape(sh, 1.2, 0.7);
  t.rect(6, 10, 25, 25, C('#7e5230')); fieldPanel(t, 6, 10, 25, 25);
  return t;
};
P.desk_side = (t) => { const ramp = WOODR('#5e3c22'); planks(t, ramp, { ph: 8 }); t.rect(0, 0, W, 3, ramp[2]); t.hline(0, W, 0, ramp[5]); fieldPanel(t, 4, 7, 27, 16); knob(t, 14, 11, 2); fieldPanel(t, 4, 19, 27, 28); return t; };
P.desk_top = (t) => { // a writing desk: leather inset, a sheet of paper, an inkwell and a quill
  const wood = R('#3a2414', '#48301c', '#563c24', '#64482c', '#725434'), f = fbm(t.r, 2, 2, 0.5, 0.5, 2), v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.45 + (f[k] - 0.5) * 0.3 + Math.sin((k >> 5) * 1.2 + f[k] * 5) * 0.06;
  t.smoothMap(v, wood);
  const leather = rampOf('#2e5a3a', 5, 0.6);
  for (let y = 3; y <= 28; y++) for (let x = 3; x <= 28; x++) t.px(x, y, leather[Math.max(0, Math.min(4, Math.round(2.4 + (at(f, x * 3, y * 3) - 0.5) * 1.5 + dith(x, y) * 0.4)))]);
  t.inset(3, 3, 28, 28, 0.75, 1.15);
  for (let x = 4; x < 28; x += 2) { t.px(x, 4, BRASS[3]); t.px(x, 27, BRASS[2]); }
  const paper = shape(); paper.poly([[6, 8], [19, 7], [20, 23], [7, 24]]);
  t.shadowShape(paper, 0.7); t.fillShape(paper, (x, y) => mixc(C('#f2ead6'), C('#ddd2b8'), (x + y - 14) / 30));
  for (let y = 11; y < 22; y += 2) t.line(8, y, 8 + t.r.int(6, 10), y - 0.3, C('#5a5048'));
  t.disc(24, 9, 2.4, C('#18181e')); t.px(23, 8, C('#6a6a80')); t.ring(24, 9, 2.4, C('#3a3a46'), 0.5);
  t.line(22, 25, 27, 13, C('#f0e6c8')); t.line(23, 25, 28, 13, C('#c8bc9c')); t.px(22, 26, C('#20202a'));
  return t;
};
P.dresser_front = (t) => {
  const ramp = WOODR('#7e5230');
  planks(t, ramp, { ph: 16, knots: 0.2 });
  for (const y of [2, 12, 22]) { t.rect(2, y, S - 3, y + 7, ramp[3]); fieldPanel(t, 2, y, S - 3, y + 7); knob(t, 9, y + 3); knob(t, 21, y + 3); }
  return t;
};
P.wardrobe_front = (t) => {
  const ramp = WOODR('#5e3c22');
  planks(t, ramp, { ph: 32, vertical: true, knots: 0.15 });
  woodFrame(t, ramp, 2);
  t.vline(15, 0, W, ramp[0]); t.vline(16, 0, W, ramp[1]);
  for (const x0 of [4, 19]) { fieldPanel(t, x0, 4, x0 + 8, 14); fieldPanel(t, x0, 17, x0 + 8, 27); }
  knob(t, 12, 15); knob(t, 18, 15);
  return t;
};
P.keg_front = (t) => {
  P.barrel_top(t);
  const sh = shape(); sh.rect(14, 17, 17, 27); sh.rect(12, 17, 19, 19);
  t.shadowShape(sh, 0.6); t.fillShape(sh, (x, y) => BRASS[Math.max(1, Math.min(5, Math.round(4 - (x - 12) * 0.25 + dith(x, y) * 0.4)))]); t.rimShape(sh, 1.2, 0.7);
  t.rect(15, 27, 16, 28, C('#3a2a14'));
  return t;
};
P.fireplace_front = (t) => { // a brick hearth: the firebox's soot-black throat, logs, flames and embers, a stone mantel
  P.bricks(t);
  const stone = R('#6e6a62', '#7e7a72', '#8e8a82', '#9e9a92', '#aeaaa2', '#bdb9b1');
  for (let y = 2; y <= 6; y++) for (let x = 0; x < S; x++) t.px(x, y, stone[y === 2 ? 5 : y === 6 ? 0 : 3 - ((x * 7 + y) % 4 === 0 ? 1 : 0)]);
  t.hline(0, W, 7, mul(t.get(0, 7), 0.6));
  for (let y = 11; y <= 31; y++) for (let x = 5; x <= 26; x++) { const d = Math.max(Math.abs(x - 15.5) / 10.5, (31 - y) / 20); t.px(x, y, mixc(C('#0a0806'), C('#2a1a12'), clamp(d * d))); }
  t.inset(5, 11, 26, 31, 0.7, 1.2);
  for (let x = 8; x < 24; x++) { const h = 4 + Math.abs(Math.sin(x * 1.3) + Math.sin(x * 0.7)) * 5; for (let y = 0; y < h; y++) t.px(x, 27 - y, mixc(C('#ff4a10'), C('#ffe080'), clamp(y / h * 0.7 + (1 - Math.abs(x - 16) / 8) * 0.3))); }
  const logs = WOODR('#5a3a20');
  for (let x = 7; x <= 24; x++) { t.px(x, 28, logs[3]); t.px(x, 29, logs[2]); t.px(x, 30, logs[1]); }
  t.disc(8, 29, 1.5, logs[5]); t.disc(23, 29, 1.5, logs[5]);
  for (const [x, y] of scatter(t.r, 10)) if (y > 26 && x > 6 && x < 25) t.px(x, y, C('#ffb040'));
  return t;
};
P.stove_front = (t) => { // a cast-iron range: the oven door's glowing window, control knobs, a brass rail
  metal(t, '#2a2a2e', { rivets: [[2, 2], [28, 2], [2, 28], [28, 28]] });
  for (let x = 4; x <= 27; x++) { t.px(x, 4, BRASS[5]); t.px(x, 5, BRASS[2]); }
  for (const x of [7, 13, 19, 25]) { t.disc(x, 9, 1.7, C('#d8d8dc')); t.px(x - 1, 8, WHITE); t.px(x, 10, C('#6a6a70')); }
  t.rect(5, 13, 26, 28, C('#1a1a1e')); t.bevel(5, 13, 26, 28, 1.2, 0.6);
  for (let y = 16; y <= 25; y++) for (let x = 8; x <= 23; x++) t.px(x, y, mixc(C('#ff8a30'), C('#6a1e08'), clamp(Math.abs(x - 15.5) / 9 + Math.abs(y - 21) / 8)));
  t.inset(8, 16, 23, 25, 0.6, 1.3); t.hline(8, 23, 16, C('#3a3a40'));
  return t;
};
P.stove_side = (t) => { metal(t, '#2a2a2e', { rivets: true, seams: [15] }); return t; };
P.stove_top = (t) => { // four burners with their cast grates
  metal(t, '#26262a', { bevel: 1 });
  for (const [x, y] of [[9, 9], [23, 23], [23, 9], [9, 23]]) {
    t.disc(x, y, 5.6, C('#141416')); t.ring(x, y, 5, C('#4a4a52'), 0.7); t.ring(x, y, 2.6, C('#3a3a42'), 0.6);
    for (let k = 0; k < 4; k++) { const a = (k / 4) * Math.PI * 2 + 0.785; t.line(x + Math.cos(a) * 2.6, y + Math.sin(a) * 2.6, x + Math.cos(a) * 5, y + Math.sin(a) * 5, C('#56565e')); }
    t.px(x - 3, y - 3, C('#7a7a84'));
  }
  return t;
};
P.sink_top = (t) => {
  P.porcelain(t);
  for (let y = 5; y <= 26; y++) for (let x = 5; x <= 26; x++) { const d = Math.max(Math.abs(x - 15.5), Math.abs(y - 15.5)) / 11; t.px(x, y, mixc(C('#c8d0d6'), C('#8e9aa4'), clamp(d * d + (x + y - 32) / 60))); }
  t.inset(5, 5, 26, 26, 0.72, 1.15);
  t.disc(16, 18, 1.8, C('#5a6068')); t.disc(16, 18, 1, C('#2a2e34'));
  const tap = shape(); tap.rect(15, 0, 16, 8); tap.rect(13, 1, 18, 2);
  t.shadowShape(tap, 0.7); t.fillShape(tap, (x, y) => (x === 15 ? C('#e8ecf0') : C('#a8b0b8'))); t.px(15, 8, C('#6a7078'));
  return t;
};
P.bathtub_top = (t) => {
  P.porcelain(t);
  const water = R('#5a8ab0', '#6c9cc0', '#80aed0', '#96c0dc', '#b0d4ea');
  for (let y = 4; y <= 27; y++) for (let x = 4; x <= 27; x++) t.px(x, y, water[Math.max(0, Math.min(4, Math.round(2 + Math.sin(x * 0.5 + y * 0.3) * 0.6 - (x + y - 31) / 30 + dith(x, y) * 0.5)))]);
  t.inset(4, 4, 27, 27, 0.7, 1.2);
  for (let k = 0; k < 5; k++) { const y = 8 + k * 4; t.hline(7 + k, 12 + k, y, water[4]); }
  return t;
};
P.washtub_top = (t) => {
  P.barrel_top(t);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16); if (d < 11.5) t.px(x, y, mixc(C('#6a90a8'), C('#a8c4d4'), clamp(0.4 + (16 - x + 16 - y) / 40 + Math.sin(d * 1.3) * 0.1))); }
  t.ring(16, 16, 11.5, C('#4a3220'), 0.6);
  for (const [x, y] of [[12, 12], [19, 15], [14, 19]]) { t.ring(x, y, 1.5, C('#f0f6fa'), 0.5); t.px(x - 1, y - 1, WHITE); }
  return t;
};
P.privy_top = (t) => { planks(t, WOODR('#8a6a40'), {}); t.ellipse(16, 16, 7, 6, C('#100e0c')); t.ring(16, 16, 7, C('#4a3420'), 0.8); t.ring(16, 16, 8, WOODR('#8a6a40')[5], 0.5); return t; };
P.clock_front = (t) => { // a long-case clock: the dial with its numerals and hands, the pendulum's window below
  const ramp = WOODR('#5a3a22');
  planks(t, ramp, { ph: 32, vertical: true, knots: 0.1 });
  woodFrame(t, ramp, 2);
  const dial = shape(); dial.disc(16, 12, 9);
  t.shadowShape(dial, 0.6); t.fillShape(dial, (x, y) => BRASS[Math.max(1, Math.min(6, Math.round(4 - (x - 16) * 0.12 - (y - 12) * 0.12 + dith(x, y) * 0.4)))]);
  t.disc(16, 12, 7.6, C('#f2ead4')); t.disc(16, 12, 7.6 - 0.5, C('#f8f2e2'));
  for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; t.px(16 + Math.cos(a) * 6.3 - 0.5, 12 + Math.sin(a) * 6.3 - 0.5, k % 3 === 0 ? C('#1a1a1a') : C('#5a5a5a')); }
  t.line(16, 12, 16, 7, C('#1a1a1a')); t.line(16, 12, 19, 14, C('#1a1a1a')); t.px(15.5, 11.5, BRASS[5]);
  t.rect(11, 23, 20, 29, C('#1c140c')); t.inset(11, 23, 20, 29, 0.6, 1.2);
  t.vline(15, 23, 27, BRASS[3]); t.disc(15.5, 27, 1.6, BRASS[5]);
  return t;
};
P.register_front = (t) => {
  metal(t, '#4a4a52', { rivets: true });
  t.rect(4, 3, 27, 11, C('#0c1e10')); t.inset(4, 3, 27, 11, 0.6, 1.3);
  t.hline(7, 22, 6, C('#7cff9a')); t.hline(7, 14, 8, C('#4ac070')); t.px(23, 6, C('#c0ffd0'));
  for (let y = 15; y < 28; y += 4) for (let x = 5; x < 27; x += 6) { const c = y === 27 && x > 20 ? C('#c84a3a') : C('#d4d4d8'); t.rect(x, y, x + 3, y + 2, c); t.hline(x, x + 3, y, mixc(c, WHITE, 0.4)); t.hline(x, x + 3, y + 2, mul(c, 0.6)); }
  return t;
};
P.register_side = (t) => { metal(t, '#4a4a52', { rivets: true }); for (let y = 8; y < 26; y += 3) { t.hline(8, 23, y, C('#2e2e34')); t.hline(8, 23, y + 1, C('#6a6a74')); } return t; };
P.register_top = (t) => { metal(t, '#5a5a62', {}); t.rect(6, 6, 25, 25, C('#3a3a42')); t.inset(6, 6, 25, 25); t.rect(10, 12, 21, 13, C('#1a1a1e')); return t; };
P.terminal_front = (t) => { // a terminal: green text on a deep screen behind glass, a keyboard below
  metal(t, '#363a40', { rivets: [[2, 2], [28, 2]] });
  t.rect(3, 3, 28, 20, C('#06140c')); t.inset(3, 3, 28, 20, 0.6, 1.3);
  for (let y = 5; y < 19; y += 3) { const l = t.r.int(6, 20); for (let x = 5; x < 5 + l; x++) if ((x * 7 + y) % 5) t.px(x, y, C('#5aff80')); }
  t.px(6, 17, C('#c0ffd0')); t.px(7, 17, C('#c0ffd0'));
  for (let k = 0; k < 6; k++) t.over(5 + k, 9 - k, C('#a0ffc0'), 0.18);
  t.rect(4, 23, 27, 28, C('#24282e')); for (let y = 24; y <= 27; y += 2) for (let x = 5; x < 27; x += 2) { t.px(x, y, C('#8a9098')); t.px(x, y + 1, C('#4a5058')); }
  return t;
};
P.terminal_side = (t) => { metal(t, '#363a40', { rivets: true }); for (let y = 6; y < 26; y += 3) { t.hline(8, 23, y, C('#1e2228')); t.hline(8, 23, y + 1, C('#4e545c')); } return t; };
P.vending_front = (t) => { // a vending machine: rows of goods behind its glass, the coin slot and the bin
  metal(t, '#a82020', { rivets: [[1, 1], [29, 1]] });
  t.rect(3, 3, 20, 27, C('#101018')); t.inset(3, 3, 20, 27, 0.6, 1.3);
  for (let y = 5; y < 26; y += 5) {
    t.hline(4, 19, y + 4, C('#5a5a64'));
    for (let x = 5; x < 19; x += 4) { const c = C(t.r.pick(['#f0c020', '#30a0e0', '#e04040', '#40c060', '#f4f4f4', '#e07a20'])); t.rect(x, y, x + 2, y + 3, c); t.vline(x, y, y + 3, mixc(c, WHITE, 0.45)); t.vline(x + 2, y, y + 3, mul(c, 0.7)); }
  }
  for (let k = 0; k < 10; k++) t.over(5 + k, 14 - k, WHITE, 0.15);
  t.rect(23, 5, 27, 13, C('#c8c8cc')); t.inset(23, 5, 27, 13, 1.2, 0.7); t.rect(24, 7, 26, 8, C('#2a2a2e')); t.rect(24, 10, 26, 11, C('#3cd060'));
  t.rect(23, 18, 27, 21, C('#101014')); t.rect(4, 29, 19, 30, C('#141418'));
  return t;
};
P.vending_side = (t) => { metal(t, '#a82020', { rivets: true }); t.rect(4, 4, 27, 27, C('#c02a2a')); t.inset(4, 4, 27, 27, 0.8, 1.15); for (let y = 10; y < 22; y++) t.hline(4, 27, y, y < 16 ? C('#f4f0e8') : C('#c02a2a')); t.hline(4, 27, 10, C('#ffffff')); return t; };
P.altar_side = (t) => { // carved stone under a red cloth with a gold fringe
  rock(t, R('#9c988c', '#aaa69a', '#b8b4a8', '#c6c2b6', '#d2cec2', '#ddd9ce'), { cells: 3, lump: 0.35, shade: 0.5, cracks: 0, bias: 0.52 });
  const cloth = rampOf('#7a1424', 6, 0.8);
  for (let y = 0; y <= 7; y++) for (let x = 0; x < S; x++) t.px(x, y, cloth[Math.max(0, Math.min(5, Math.round(3 + Math.sin(x * 0.8) * 0.8 - y * 0.15 + dith(x, y) * 0.4)))]);
  for (let x = 0; x < S; x++) { t.px(x, 8, BRASS[5]); t.px(x, 9, x % 2 ? BRASS[3] : BRASS[1]); if (x % 2 === 0) t.px(x, 10, BRASS[2]); }
  for (const x0 of [4, 20]) { const sh = shape(); sh.rect(x0, 14, x0 + 7, 27); sh.rect(x0 + 2, 16, x0 + 5, 25, 0); carve(t, sh); }
  return t;
};
P.altar_top = (t) => {
  knit(t, C('#7a1424'), { contrast: 0.6 });
  t.border(BRASS[4], 255, 1); t.border(BRASS[2], 255, 1); for (let x = 0; x < S; x++) { t.px(x, 1, BRASS[5]); t.px(1, x, BRASS[5]); }
  const sh = shape(); sh.rect(15, 5, 16, 26); sh.rect(9, 11, 22, 12);
  t.shadowShape(sh, 0.6); t.fillShape(sh, BRASS[4]); t.rimShape(sh, 1.2, 0.7);
  return t;
};
P.lectern_top = (t) => { // an open book on its stand
  planks(t, WOODR('#6a4428'), {});
  const pg = shape(); pg.rect(4, 6, 27, 25);
  t.shadowShape(pg, 0.6, 2, 2);
  t.fillShape(pg, (x, y) => mixc(C('#f4ecd6'), C('#d8ccae'), clamp(Math.abs(x - 15.5) < 2 ? 0.9 : (Math.abs(x - 15.5) - 2) / 14 * 0.3 + 0.1)));
  t.vline(15, 6, 25, C('#8a7a5a')); t.vline(16, 6, 25, C('#b8a888'));
  for (let y = 9; y < 24; y += 2) { t.hline(6, 6 + t.r.int(5, 7), y, C('#5a5048')); t.hline(18, 18 + t.r.int(5, 7), y, C('#5a5048')); }
  t.rect(13, 25, 14, 30, C('#a02020')); t.px(13, 30, C('#701010'));
  return t;
};
const STATUE = R('#8a867a', '#9a968a', '#aaa69a', '#bab6aa', '#c8c4b8', '#d6d2c6', '#e2ded2');
P.statue_front = (t) => { // a figure carved in relief: lit on its upper left, its shadow cast down and right
  rock(t, STATUE, { cells: 3, lump: 0.3, shade: 0.5, cracks: 0, bias: 0.5 });
  const fig = shape();
  fig.disc(16, 7, 4.2); fig.rect(14, 10, 17, 12); fig.poly([[10, 13], [22, 13], [21, 28], [11, 28]]); fig.rect(6, 13, 9, 22); fig.rect(23, 13, 26, 22); fig.rect(9, 13, 23, 15);
  t.shadowShape(fig, 0.62, 1, 1); t.shadowShape(fig, 0.82, 2, 2);
  t.fillShape(fig, (x, y) => STATUE[Math.max(2, Math.min(6, Math.round(4.6 - (x - 16) * 0.08 - (y - 15) * 0.03 + dith(x, y) * 0.5)))]);
  t.rimShape(fig, 1.12, 0.78);
  t.vline(16, 16, 27, STATUE[3]); t.rect(9, 29, 22, 31, STATUE[1]); t.hline(9, 22, 29, STATUE[5]);
  return t;
};
P.statue_side = (t) => {
  rock(t, STATUE, { cells: 3, lump: 0.3, shade: 0.5, cracks: 0, bias: 0.5 });
  const fig = shape(); fig.disc(16, 7, 3.8); fig.rect(12, 11, 19, 28);
  t.shadowShape(fig, 0.65); t.fillShape(fig, (x, y) => STATUE[Math.max(2, Math.min(6, Math.round(4.6 - (x - 16) * 0.12 + dith(x, y) * 0.5)))]); t.rimShape(fig, 1.12, 0.78);
  return t;
};
P.statue_top = (t) => rock(t, STATUE, { cells: 3, lump: 0.35, shade: 0.55, cracks: 0, bias: 0.5 });
P.gravestone = (t) => { // the slab (its face shows columns 4-27): a carved cross and lines, weathering and lichen
  rock(t, R('#55575c', '#626469', '#707276', '#7e8083', '#8c8e90', '#9b9c9d', '#aaabab'), { cells: 3, lump: 0.35, shade: 0.55, cracks: 1, bias: 0.5 });
  const sh = shape(); sh.rect(15, 6, 16, 18); sh.rect(11, 9, 20, 10);
  for (const y of [21, 24]) sh.hline(9, 22, y);
  carve(t, sh);
  for (const [x, y] of scatter(t.r, 5)) for (let j = 0; j < 4; j++) t.pw(x + t.r.int(-1, 1), y + t.r.int(-1, 1), j % 2 ? C('#7a8a50') : C('#9aa868'));
  t.border(C('#46484c'));
  return t;
};
P.fountain_top = (t) => { // a stone basin rim round rippling water, the spout in the middle
  rock(t, R('#8e8a82', '#9e9a92', '#aeaaa2', '#bcb8b0', '#cac6be'), { cells: 3, lump: 0.35, shade: 0.5, cracks: 0, bias: 0.52 });
  const water = R('#24508e', '#2e5e9e', '#3a6cae', '#4a7ebe', '#6294cc', '#86b0dc');
  for (let y = 4; y <= 27; y++) for (let x = 4; x <= 27; x++) { const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16); t.px(x, y, water[Math.max(0, Math.min(5, Math.round(2.2 + Math.sin(d * 1.4) * 0.9 + (16 - x + 16 - y) * 0.03 + dith(x, y) * 0.4)))]); }
  t.inset(4, 4, 27, 27, 0.65, 1.2);
  const sh = shape(); sh.disc(16, 16, 3);
  t.shadowShape(sh, 0.6); t.fillShape(sh, (x, y) => mixc(C('#d8d4cc'), C('#9a968e'), (x + y - 28) / 8)); t.rimShape(sh, 1.15, 0.8);
  t.px(15, 15, C('#bfe0ff'));
  return t;
};
P.well_top = (t) => {
  P.cobblestone(t);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16); if (d < 9.5) t.px(x, y, mixc(C('#081420'), C('#1c3a5a'), clamp(1 - d / 9.5 + Math.sin(d * 1.5) * 0.08))); }
  t.ring(16, 16, 9.8, C('#24201c'), 0.9); t.ring(16, 16, 10.6, C('#a8a49c'), 0.5);
  t.px(13, 13, C('#6a9ac8')); t.px(14, 13, C('#4a7aa8'));
  return t;
};
P.trough_top = (t) => {
  planks(t, WOODR('#8a6a40'), { vertical: true });
  const water = R('#2e5a8e', '#3a6a9e', '#4a7cae', '#6090c0');
  for (let y = 4; y <= 27; y++) for (let x = 4; x <= 27; x++) t.px(x, y, water[Math.max(0, Math.min(3, Math.round(1.6 + Math.sin(x * 0.6 + y * 0.2) * 0.6 + dith(x, y) * 0.5)))]);
  t.inset(4, 4, 27, 27, 0.65, 1.2);
  for (const [x, y] of scatter(t.r, 3)) if (x > 5 && x < 26 && y > 5 && y < 26) { t.px(x, y, C('#6a8a3a')); t.px(x + 1, y, C('#4a6a2a')); }
  return t;
};
P.throne_front = (t) => {
  knit(t, C('#8a1a2a'), { contrast: 0.6 });
  for (let y = 7; y < S - 2; y += 6) for (let x = 6 + ((y / 6) % 2) * 3; x < S - 3; x += 6) { t.px(x, y, BRASS[5]); t.mulc(x + 1, y + 1, 0.7); }  // buttons in the tufting
  const fr = shape(); fr.rect(0, 0, W, 2); fr.rect(0, 0, 2, W); fr.rect(S - 3, 0, W, W); fr.rect(0, S - 3, W, W);
  t.fillShape(fr, (x, y) => BRASS[Math.max(1, Math.min(6, Math.round(3.5 + (x === 0 || y === 0 ? 2 : 0) - (x === W || y === W ? 2 : 0) + Math.sin((x + y) * 0.9) * 0.6)))]);
  t.inset(3, 3, W - 3, W - 3, 0.7, 1.1);
  for (const x of [8, 16, 24]) { t.disc(x, 1.5, 1.3, BRASS[6]); }
  return t;
};
P.throne_side = (t) => { metal(t, '#c09030', { bevel: 2, sheen: true }); t.inset(4, 4, W - 4, W - 4, 0.8, 1.15); return t; };
P.painting = (t) => { // a landscape in oils in a gilt frame: sky, far hills, a near field, perhaps a lake or a tree
  const r = t.r;
  const sky = hsv(r.range(0.52, 0.62), 0.38, 0.9), dusk = hsv(r.range(0.02, 0.12), 0.45, 0.96), far = hsv(r.range(0.55, 0.68), 0.25, 0.62);
  const land = hsv(r.range(0.18, 0.3), 0.5, 0.58), near = hsv(r.range(0.2, 0.28), 0.55, 0.42);
  const hz = 15 + r.int(-2, 2), sunX = r.range(8, 24);
  for (let y = 3; y < S - 3; y++) for (let x = 3; x < S - 3; x++) {
    const h1 = hz - 3 + Math.round(Math.sin(x * 0.28 + 1) * 2.5), h2 = hz + 3 + Math.round(Math.sin(x * 0.45 + 2) * 1.5);
    let c = y < h1 ? mixc(sky, dusk, clamp((y - 3) / (h1 - 3)) * 0.8) : y < h2 ? mixc(far, land, (y - h1) / Math.max(1, h2 - h1) * 0.4) : mixc(land, near, (y - h2) / 10);
    c = mul(c, 0.94 + dith(x, y) * 0.12);
    t.px(x, y, c);
  }
  t.disc(sunX, hz - 6, 2.2, [252, 238, 180]);
  if (r() < 0.5) { const tx = r.int(6, 25); t.vline(tx, hz + 2, hz + 8, C('#3a2a1c')); t.disc(tx + 0.5, hz + 1, 2.8, mul(near, 0.75)); t.disc(tx, hz, 1.6, mul(land, 0.9)); }
  else for (let x = 3; x < S - 3; x++) for (let y = hz + 4; y < hz + 7; y++) if (Math.abs(x - 16) < 9 - (y - hz - 4) * 2) t.px(x, y, mixc(sky, WHITE, 0.2));
  const fr = shape(); fr.rect(0, 0, W, 2); fr.rect(0, 0, 2, W); fr.rect(S - 3, 0, W, W); fr.rect(0, S - 3, W, W);
  t.fillShape(fr, (x, y) => BRASS[Math.max(0, Math.min(6, Math.round(3.5 + (x === 0 || y === 0 ? 2 : x === 2 || y === 2 ? -1.5 : 0) - (x === W || y === W ? 2.5 : 0) + ((x + y) % 4 === 0 ? 0.8 : 0))))]);
  t.inset(3, 3, W - 3, W - 3, 0.75, 1.1);
  return t;
};
// emblems for banners: drawn into a shape centred on (cx, cy)
const EMBLEMS = {
  star: (sh, cx, cy) => { const pts = []; for (let k = 0; k < 16; k++) { const a = (k / 16) * Math.PI * 2 - Math.PI / 2, rr = k % 2 ? 2.4 : 6; pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } sh.poly(pts); },
  tree: (sh, cx, cy) => { sh.disc(cx, cy - 2, 4.6); sh.disc(cx - 3, cy + 1, 3); sh.disc(cx + 3, cy + 1, 3); sh.rect(cx - 0.5, cy + 2, cx + 0.5, cy + 6); sh.rect(cx - 3, cy + 6, cx + 3, cy + 6); },
  sun: (sh, cx, cy) => { sh.disc(cx, cy, 3.2); for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2; sh.stroke(cx + Math.cos(a) * 4.4, cy + Math.sin(a) * 4.4, cx + Math.cos(a) * 6.4, cy + Math.sin(a) * 6.4, 1.3); } },
  crown: (sh, cx, cy) => { sh.rect(cx - 5, cy + 1, cx + 5, cy + 4); for (const dx of [-5, 0, 5]) { sh.poly([[cx + dx - 1.6, cy + 1.5], [cx + dx + 1.6, cy + 1.5], [cx + dx, cy - 4]]); sh.disc(cx + dx, cy - 4.4, 1); } },
  tower: (sh, cx, cy) => { sh.rect(cx - 4, cy - 2, cx + 3, cy + 6); for (const dx of [-4, -1, 2]) sh.rect(cx + dx, cy - 5, cx + dx + 1, cy - 2); sh.rect(cx - 1, cy + 3, cx, cy + 6, 0); },
  wheel: (sh, cx, cy) => { sh.ring(cx, cy, 5, 1, 0.9); sh.disc(cx, cy, 1.4); for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2; sh.line(cx + Math.cos(a) * 1.5, cy + Math.sin(a) * 1.5, cx + Math.cos(a) * 4.5, cy + Math.sin(a) * 4.5); } },
};
// a banner: cloth hanging from a rod, a border, an emblem in a light tint, a swallowtail cut out of its foot
function bannerTex(t, c) {
  t.clearAll();
  const r = t.r, ramp = rampOf(c, 7, 0.75), light = mixc(c, C('#fff4d8'), 0.78), gold = lum(c) > 150 ? mixc(c, BLACK, 0.55) : BRASS[4];
  const f = fbm(r, 2, 2, 0.5, 2, 0.5);
  for (let y = 2; y < S; y++) for (let x = 3; x <= 28; x++) {
    const tail = y > 25 && Math.abs(x - 15.5) < (y - 25) * 1.6;            // the swallowtail notch
    if (tail) continue;
    const fold = Math.sin((x / S) * Math.PI * 4 + 0.6) * 0.14;
    t.px(x, y, ramp[Math.max(0, Math.min(6, Math.round(3.2 + fold * 6 + (f[y * S + x] - 0.5) * 1.2 - (x === 28 ? 1.5 : 0) + (x === 3 ? 1 : 0) + dith(x, y) * 0.35)))]);
  }
  for (let y = 4; y < S; y++) for (const x of [5, 26]) if (t.a(x, y)) t.px(x, y, gold);
  for (let x = 5; x <= 26; x++) t.px(x, 5, gold);
  const mx = Math.max(c[0], c[1], c[2]), mn = Math.min(c[0], c[1], c[2]), sh = shape();
  let hue = 0;
  if (mx - mn > 8) hue = (mx === c[0] ? ((c[1] - c[2]) / (mx - mn) + 6) % 6 : mx === c[1] ? (c[2] - c[0]) / (mx - mn) + 2 : (c[0] - c[1]) / (mx - mn) + 4) / 6;
  const kind = lum(c) < 55 || mx - mn < 20 ? 'tower' : hue < 0.06 || hue > 0.9 ? 'crown' : hue < 0.2 ? 'sun' : hue < 0.47 ? 'tree' : hue < 0.75 ? 'star' : 'wheel';
  EMBLEMS[kind](sh, 15.5, 15);
  t.shadowShape(sh, 0.7); t.fillShape(sh, light); t.rimShape(sh, 1.08, 0.82);
  for (let x = 1; x <= 30; x++) { t.px(x, 0, C('#6a4a26')); t.px(x, 1, C('#3e2a14')); }
  t.px(0, 0, BRASS[4]); t.px(0, 1, BRASS[2]); t.px(31, 0, BRASS[4]); t.px(31, 1, BRASS[2]);
  return t;
}
P.banner = (t, p) => bannerTex(t, p ? colorParam(p, '#3050a0') : hsv(t.r(), 0.62, 0.62));
P.potted_plant = (t) => { // a terracotta pot (the potted box shows its lower rows) with a leafy plant
  t.clearAll();
  const pot = rampOf('#a8583a', 6, 0.85);
  for (let y = 20; y < 32; y++) for (let x = Math.ceil(9 + (y - 20) / 4); x <= Math.floor(22 - (y - 20) / 4); x++) t.px(x, y, pot[Math.max(0, Math.min(5, Math.round(3.6 - (x - 10) / 12 * 2.6 + dith(x, y) * 0.4)))]);
  t.rect(8, 18, 23, 21, pot[4]); t.hline(8, 23, 18, pot[5]); t.hline(9, 22, 21, pot[1]);
  t.hline(10, 21, 18, C('#3a2a18'));
  const lr = rampOf('#3a8a2a', 6, 1);
  for (let k = 0; k < 18; k++) { const a = -Math.PI / 2 + (k / 17 - 0.5) * 2.8, d = 3 + (k % 3) * 2.5; drawLeaf(t, 16 + Math.cos(a) * d, 13 + Math.sin(a) * d * 0.9, a, 'round', lr, 0.3 + (k % 4) * 0.15, {}); }
  return t;
};
P.ladder = (t) => {
  t.clearAll();
  const w = WOODR('#8a6a3a');
  for (const x0 of [3, 26]) for (let y = 0; y < S; y++) { t.px(x0, y, w[5]); t.px(x0 + 1, y, w[4]); t.px(x0 + 2, y, w[2]); }
  for (let y = 3; y < S; y += 8) { for (let x = 3; x <= 28; x++) { t.px(x, y, w[5]); t.px(x, y + 1, w[3]); t.px(x, y + 2, w[1]); } t.px(4, y + 1, IRON[4]); t.px(27, y + 1, IRON[4]); }
  return t;
};
P.torch = (t) => { // the stick in columns 14-17 (a wall torch shows rows 6-26, a standing one its rows 12-31), the flame on top
  t.clearAll();
  const w = WOODR('#6a4a2a');
  for (let y = 12; y < S; y++) { t.px(15, y, w[4]); t.px(16, y, w[2]); }
  t.px(15, 12, C('#3a2a1a')); t.px(16, 12, C('#2a1e12')); t.px(15, 13, C('#5a3a20'));
  const fl = [[15, 5, '#fff2a8'], [16, 5, '#ffe080'], [14, 7, '#ffb030'], [15, 6, '#fff8d0'], [16, 6, '#fff2a8'], [17, 7, '#ff8a20'], [14, 8, '#ff9a28'], [15, 7, '#fff2a8'], [16, 7, '#ffd060'], [17, 8, '#ff7a18'],
    [14, 9, '#ff8a20'], [15, 8, '#ffe080'], [16, 8, '#ffc040'], [17, 9, '#e8601a'], [14, 10, '#e8601a'], [15, 9, '#ffc040'], [16, 9, '#ffb030'], [17, 10, '#c84a14'], [15, 10, '#ff9a28'], [16, 10, '#ff8a20'], [15, 11, '#e8601a'], [16, 11, '#c84a14'], [15, 4, '#ffe080']];
  for (const [x, y, c] of fl) t.px(x, y, C(c));
  return t;
};
P.lantern = (t) => { // a standing lantern: its body fills the box (columns 10-21, rows 16-31), its handle above
  t.clearAll();
  const m = IRON;
  for (let y = 2; y <= 15; y++) { t.px(15, y, m[4]); t.px(16, y, m[2]); }
  t.ring(15.5, 3, 2.2, m[4], 0.6);
  t.rect(11, 16, 20, 17, m[3]); t.hline(11, 20, 16, m[5]); t.rect(12, 14, 19, 15, m[2]);
  for (let y = 18; y <= 28; y++) for (let x = 10; x <= 21; x++) {
    if (x === 10 || x === 21) { t.px(x, y, m[x === 10 ? 4 : 1]); continue; }
    const d = Math.hypot((x - 15.5) / 5, (y - 23) / 5.5);
    t.px(x, y, mixc(C('#fff6d0'), mixc(C('#ffc860'), C('#d87a20'), clamp((d - 0.4) / 0.6)), clamp(d * 1.4)));
  }
  t.vline(15, 18, 28, m[2]); t.vline(16, 18, 28, m[1]); t.hline(10, 21, 23, m[2]);
  t.rect(10, 29, 21, 31, m[3]); t.hline(10, 21, 29, m[5]); t.hline(10, 21, 31, m[0]);
  return t;
};
// hanging lamps: the chain shows on its thin box (columns 15-16, rows 0-11), the lamp on the body box (columns 10-21, rows 12-27)
function chainLinks(t, y0, y1) { for (let y = y0; y <= y1; y++) { const ln = (y - y0) % 4; t.px(15, y, ln < 2 ? IRON[5] : IRON[3]); t.px(16, y, ln < 2 ? IRON[2] : IRON[4]); } }
P.hanging_lantern = (t) => {
  t.clearAll();
  chainLinks(t, 0, 9);
  const iron = IRON, rim = C('#3a3328');
  t.rect(9, 10, 22, 11, rim); t.rect(11, 9, 20, 9, iron[3]);
  t.rect(9, 12, 22, 27, iron[1]);
  for (let y = 13; y <= 26; y++) for (let x = 10; x <= 21; x++) {
    const d = Math.hypot((x - 15.5) / 6, (y - 19.5) / 7.5);
    t.px(x, y, mixc(C('#fff3c4'), mixc(C('#ffb43c'), C('#d86a18'), clamp((d - 0.35) / 0.65)), clamp(d * 1.6)));
  }
  t.vline(15, 13, 26, iron[2]); t.vline(16, 13, 26, iron[1]); t.hline(10, 21, 19, iron[2]);
  t.rect(9, 27, 22, 28, rim); t.rect(12, 28, 19, 29, iron[3]); t.hline(9, 22, 12, iron[4]);
  return t;
};
P.paper_lantern = (t) => { // a round red paper lantern on a cord (its body box shows columns 8-23, rows 6-25)
  t.clearAll();
  for (let y = 0; y <= 5; y++) { t.px(15, y, C('#2a1a12')); t.px(16, y, C('#4a2a1a')); }
  for (let y = 6; y <= 25; y++) {
    const half = 7.6 * Math.sin(((y - 5.5) / 20.5) * Math.PI) + 1.2;
    for (let x = Math.ceil(15.5 - half); x <= Math.floor(15.5 + half); x++) {
      const u = (x - 15.5) / half;
      t.px(x, y, mixc(mixc(C('#ffd8a0'), C('#e8402a'), clamp(Math.abs(u) * 1.1 + 0.15)), C('#8a1a10'), clamp(Math.abs(u) - 0.75) * 2));
    }
  }
  for (let y = 9; y < 25; y += 4) for (let x = 8; x <= 23; x++) if (t.a(x, y)) t.mul(x, y, 0.72);
  t.rect(11, 5, 20, 6, C('#1a1a1a')); t.rect(11, 25, 20, 26, C('#1a1a1a')); t.hline(11, 20, 5, C('#c8a040'));
  for (let y = 27; y <= 31; y++) for (const x of [14, 15, 16, 17]) if ((x + y) % 2) t.px(x, y, C('#e8b030'));
  return t;
};
P.candle = (t) => { // the wax shows on its box (columns 14-17, rows 20-31); the flame and wick sit where its top looks
  t.clearAll();
  const wax = R('#c8bc9e', '#ddd2b6', '#ece4cc', '#f6f0de');
  for (let y = 17; y < S; y++) for (let x = 13; x <= 18; x++) t.px(x, y, wax[x === 13 ? 3 : x === 18 ? 0 : x === 17 ? 1 : 2]);
  t.hline(13, 18, 17, wax[3]); t.px(13, 18, wax[2]); t.px(18, 19, wax[3]); t.px(18, 20, wax[2]);
  t.px(15, 16, C('#1a1410')); t.px(16, 16, C('#2a2018'));
  const fl = [[15, 8, '#fff4c0'], [15, 9, '#ffe890'], [16, 9, '#fff4c0'], [14, 10, '#ffb040'], [15, 10, '#fff8e0'], [16, 10, '#ffe890'], [17, 11, '#ff9030'], [14, 11, '#ffa038'], [15, 11, '#ffe890'], [16, 11, '#fff4c0'], [14, 12, '#ff9030'], [15, 12, '#ffc860'], [16, 12, '#ffb040'], [17, 12, '#e86a20'], [15, 13, '#ff9030'], [16, 13, '#e86a20'], [15, 14, '#5a7ad0'], [16, 14, '#3a5ab0'], [15, 15, '#2a3a80']];
  for (const [x, y, c] of fl) t.px(x, y, C(c));
  return t;
};
P.brazier = (t) => { // an iron bowl on legs (the box shows rows 8-31) heaped with flames
  t.clearAll();
  const m = IRON;
  for (let y = 15; y <= 22; y++) for (let x = 4 + Math.floor((y - 15) / 3); x <= 27 - Math.floor((y - 15) / 3); x++) t.px(x, y, m[Math.max(0, Math.min(6, Math.round(4 - (x - 4) / 24 * 3 - (y - 15) * 0.2)))]);
  t.hline(3, 28, 14, m[6]); t.hline(3, 28, 15, m[4]);
  for (const x of [8, 23]) for (let y = 23; y < S; y++) { t.px(x, y, m[4]); t.px(x + 1, y, m[2]); }
  t.hline(7, 25, 30, m[3]);
  for (let x = 5; x < 27; x++) { const h = 5 + Math.abs(Math.sin(x * 0.9) + Math.sin(x * 0.37 + 1)) * 4.5; for (let y = 0; y < h; y++) t.px(x, 13 - y, mixc(C('#ff4a10'), C('#ffe890'), clamp(y / h * 0.6 + (1 - Math.abs(x - 16) / 11) * 0.4))); }
  for (let x = 6; x < 26; x += 3) t.px(x, 13, C('#ffd060'));
  return t;
};
P.chain = (t) => { // links down the middle (the chain's box shows columns 15-16)
  t.clearAll();
  for (let y = 0; y < S; y++) {
    const ln = y % 8, side = ln < 4;
    if (side) { t.px(14, y, IRON[5]); t.px(17, y, IRON[2]); if (ln === 0 || ln === 3) { t.px(15, y, IRON[5]); t.px(16, y, IRON[3]); } }
    else { t.px(15, y, IRON[4]); t.px(16, y, IRON[2]); }
  }
  return t;
};
P.floodgate_side = (t) => {
  const ramp = metal(t, '#566068', { rivets: true, seams: [9] });
  for (let x = 0; x < S; x++) for (let y = 25; y <= 29; y++) t.px(x, y, (((x + y) >> 2) % 2) ? C('#e0c020') : C('#202020'));
  t.hline(0, W, 24, ramp[7]); t.hline(0, W, 30, ramp[0]);
  t.rect(12, 12, 19, 20, ramp[2]); t.inset(12, 12, 19, 20, 0.7, 1.2); t.disc(15.5, 16, 1.6, ramp[6]);
  return t;
};
P.floodgate_top = (t) => { metal(t, '#4a5058', { rivets: true, vseams: [15] }); return t; };
// doors: wood, dark, iron, glass, rusty; the upper half of a wooden door has a window (x 8-23, y 6-17: sight.js)
P.door = (t, p, part) => {
  const kind = p || 'wood';
  const base = { wood: '#946a3c', dark: '#4a301e', iron: '#b4b8bc', glass: '#946a3c', rusty: '#8a5030' }[kind] || '#946a3c';
  const up = part === 'upper';
  if (kind === 'iron') {
    const ramp = metal(t, base, { rivets: [[3, 3], [28, 3], [3, 28], [28, 28]], contrast: 0.6 });
    t.inset(6, up ? 6 : 4, 25, up ? 27 : 25, 0.8, 1.15);
    if (!up) { t.rect(23, 4, 25, 9, IRON[3]); t.px(23, 4, IRON[6]); }
    else for (let x = 8; x < 24; x += 3) { t.vline(x, 9, 24, ramp[2]); t.vline(x + 1, 9, 24, ramp[6]); }
    return t;
  }
  if (kind === 'rusty') { metal(t, '#6e5446', { rivets: [[3, 3], [28, 3], [3, 28], [28, 28]], seams: [up ? 20 : 11] }); rustOver(t, 0.55); t.bevel(0, 0, W, W, 1.1, 0.7, 2); return t; }
  const ramp = WOODR(base);
  planks(t, ramp, { ph: 8, vertical: true, knots: 0.25, tone: 0.2 });
  woodFrame(t, ramp, 3);
  if (up && kind !== 'glass') {
    t.rect(8, 21, 23, 27, ramp[3]); fieldPanel(t, 8, 21, 23, 27);
    // the window: a recess round it, panes (holes in the cut-out pass) between the glazing bars
    for (let y = 6; y <= 17; y++) for (let x = 8; x <= 23; x++) t.px(x, y, mixc(C('#9cc4dc'), C('#d8ecf8'), clamp((23 - x + 17 - y) / 24)), 70);
    t.vline(15, 6, 17, ramp[2]); t.vline(16, 6, 17, ramp[4]); t.hline(8, 23, 11, ramp[3]);
    t.hline(7, 24, 5, ramp[0]); t.vline(7, 5, 18, ramp[0]); t.hline(7, 24, 18, ramp[5]); t.vline(24, 5, 18, ramp[5]);
    for (const [x, y] of [[10, 9], [11, 8], [12, 7], [18, 15], [19, 14], [20, 13]]) t.px(x, y, C('#f4fbff'), 190);
  } else if (up && kind === 'glass') {
    for (let y = 4; y <= 27; y++) for (let x = 4; x <= 27; x++) t.px(x, y, mixc(C('#9cc4dc'), C('#d8ecf8'), clamp((27 - x + 27 - y) / 40)), 60);
    t.hline(3, 28, 3, ramp[0]); t.vline(3, 3, 28, ramp[0]); t.hline(3, 28, 28, ramp[5]); t.vline(28, 3, 28, ramp[5]);
    for (const [x, y] of [[8, 14], [9, 13], [10, 12], [11, 11], [12, 10], [13, 9], [11, 15], [12, 14], [13, 13]]) t.px(x, y, C('#f4fbff'), 180);
  } else {
    t.rect(6, 4, 25, 26, ramp[3]); fieldPanel(t, 6, 4, 25, 26);
    t.hline(6, 25, 15, ramp[1]); t.hline(6, 25, 16, ramp[5]);
    t.rect(23, 1, 26, 7, BRASS[2]); t.bevel(23, 1, 26, 7, 1.3, 0.7); t.px(24, 3, BRASS[6]); t.px(24, 5, C('#2a1a08'));
  }
  return t;
};
P.sofa = (t) => { // buttoned velvet: diamond tufting, each button pulling the cloth into soft folds
  const ramp = rampOf('#5e3a6e', 7, 0.7), f = fbm(t.r, 3, 2), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = ((x + (Math.floor(y / 8) % 2) * 4) % 8) - 4, w = (y % 8) - 4;
    const d = Math.abs(u) + Math.abs(w);
    v[y * S + x] = 0.35 + (d / 8) * 0.25 + (-u - w) * 0.03 + (f[y * S + x] - 0.5) * 0.12 + ((x + y) % 2 ? 0.02 : -0.02);
  }
  t.mapc(v, ramp, 0.3);
  for (let y = 0; y < S; y += 8) for (let x = 0; x < S; x += 8) { const bx = x + 4 - (Math.floor(y / 8) % 2) * 4, by = y + 4; t.pw(bx, by, ramp[0]); t.pw(bx - 1, by - 1, ramp[5]); }
  return t;
};
P.table_cloth = (t) => { // linen with a red woven border
  const ramp = knit(t, C('#ece4d4'), { contrast: 0.35 });
  const red = rampOf('#a02722', 5, 0.7);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const e = Math.min(x, y, W - x, W - y);
    if (e < 2) t.px(x, y, red[2 + ((x + y) % 2)]);
    else if (e === 3 || e === 5) t.px(x, y, red[(x + y) % 3 === 0 ? 1 : 3]);
  }
  return t;
};
P.dummy_side = (t) => { P.hay_side(t); const sh = shape(); sh.disc(16, 16, 10.5); t.shadowShape(sh, 0.6); for (const [rr, c] of [[10, '#b81c1c'], [8, '#f0e8d8'], [5.5, '#b81c1c'], [3, '#f0e8d8'], [1.2, '#b81c1c']]) t.disc(16, 16, rr, C(c)); t.rimShape(sh, 1.1, 0.8); return t; };
const HIVE = WOODR('#c49a52');
P.beehive_side = (t) => { planks(t, HIVE, { ph: 8, knots: 0.2 }); for (const y of [10, 21]) { t.hline(0, W, y, HIVE[0]); t.hline(0, W, y + 1, HIVE[6]); } return t; };
P.beehive_top = (t) => { planks(t, HIVE, { vertical: true, knots: 0.2 }); woodFrame(t, WOODR('#8a6a30'), 2); return t; };
P.beehive_front = (t) => {
  P.beehive_side(t);
  t.rect(10, 14, 21, 18, C('#1e1208')); t.inset(10, 14, 21, 18, 0.6, 1.3);
  t.hline(9, 22, 19, HIVE[6]); t.hline(9, 22, 20, HIVE[2]);
  for (const [x, y] of [[8, 9], [14, 11], [23, 12], [19, 7]]) { t.px(x, y, C('#f0c030')); t.px(x + 1, y, C('#2a1a08')); t.px(x, y - 1, C('#e8f0ff')); }
  return t;
};
const WSTONE = R('#33383f', '#3d434c', '#484e58', '#535a64', '#5f6670', '#6c737d');
P.waypoint_top = (t) => {
  rock(t, WSTONE, { cells: 3, lump: 0.4, shade: 0.6, cracks: 0, bias: 0.5 });
  const g = shape(); g.ring(16, 16, 11.5, 1, 0.9); g.ring(16, 16, 6.5, 1, 0.7);
  for (let k = 0; k < 4; k++) { const a = (k / 4) * Math.PI * 2; g.line(16 + Math.cos(a) * 7.5, 16 + Math.sin(a) * 7.5, 16 + Math.cos(a) * 10.5, 16 + Math.sin(a) * 10.5); }
  const gl = blur(Float32Array.from(g.m), 1);
  for (let k = 0; k < N; k++) t.over(k & W, k >> 5, C('#3f9cff'), clamp(gl[k] * 1.5) * 0.45);
  t.fillShape(g, (x, y) => mixc(C('#3f9cff'), C('#bfe6ff'), clamp(1 - Math.hypot(x - 16, y - 16) / 12)));
  t.disc(16, 16, 2, C('#e8f6ff'));
  t.border(C('#22262e'), 255, 1);
  return t;
};
P.waypoint_side = (t) => {
  rock(t, WSTONE, { cells: 3, lump: 0.4, shade: 0.6, cracks: 0, bias: 0.5 });
  const g = shape(); g.rect(15, 6, 16, 25); g.rect(10, 11, 21, 12); g.rect(11, 19, 20, 19); g.ring(15.5, 15.5, 7.5, 1, 0.5);
  const gl = blur(Float32Array.from(g.m), 1);
  for (let k = 0; k < N; k++) t.over(k & W, k >> 5, C('#3f9cff'), clamp(gl[k] * 1.5) * 0.4);
  t.fillShape(g, (x, y) => (y === 19 ? C('#a6dcff') : C('#58b0ff')));
  t.border(C('#22262e'), 255, 1);
  return t;
};
P.waypoint_bottom = (t) => { rock(t, WSTONE.slice(0, 5), { cells: 3, lump: 0.4, shade: 0.6, cracks: 0, bias: 0.45 }); t.border(C('#22262e'), 255, 1); return t; };
// -- the NPC Display Stand (sim/display.py): a dark alien alloy plate - a ring groove, eight angular glyph ticks (no
// letters) with thin circuit lines toward the lens seat, emitter slits along its edge, and the bright emitter pattern of
// its studs and lens (drawn glowing by the mesher; web/js/display.js lays the stand's energy colour over it)
const overLine = (t, x0, y0, x1, y1, c, k) => {
  const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1);
  for (let i = 0; i <= n; i++) t.over(Math.round(x0 + ((x1 - x0) * i) / n), Math.round(y0 + ((y1 - y0) * i) / n), c, k);
};
P.display_top = (t) => {
  metal(t, '#222a33', { bevel: 1, contrast: 0.6, scratches: 0 });
  t.ring(16, 16, 13, C('#11161c'), 1); t.ring(16, 16, 12, C('#34404c'), 0.5);
  const tick = C('#2fb9d6'), wire = C('#1d6f84');
  for (let i = 0; i < 8; i++) {
    const a = (i * Math.PI) / 4 + Math.PI / 8;
    const cx = 16 + Math.cos(a) * 11, cy = 16 + Math.sin(a) * 11;
    overLine(t, cx - Math.sin(a) * 1.5, cy + Math.cos(a) * 1.5, cx + Math.cos(a) * 1.2, cy + Math.sin(a) * 1.2, tick, 160 / 255);
    overLine(t, cx + Math.cos(a) * 1.2, cy + Math.sin(a) * 1.2, cx + Math.sin(a) * 1.5, cy - Math.cos(a) * 1.5, tick, 160 / 255);
    overLine(t, 16 + Math.cos(a) * 9, 16 + Math.sin(a) * 9, 16 + Math.cos(a) * 6, 16 + Math.sin(a) * 6, wire, 0.8);
  }
  t.disc(16, 16, 5, C('#0e1318'));
  t.ring(16, 16, 4, C('#58e2ff'), 0.6);
  for (const [x, y] of [[2, 2], [26, 2], [2, 26], [26, 26]]) { t.rect(x, y, x + 3, y + 3, C('#11161c')); t.px(x, y, C('#3a4652')); }
  t.border(C('#151a21'), 255, 1);
  return t;
};
P.display_side = (t) => {
  metal(t, '#1c232b', { bevel: 0, contrast: 0.6, scratches: 0 });
  t.hline(0, W, 26, C('#0d1115')); t.hline(0, W, 25, C('#323c46'));
  const slit = C('#46d4f2');
  for (const [x0, x1] of [[5, 10], [14, 18], [22, 27]]) for (let y = 28; y <= 29; y++) for (let x = x0; x <= x1; x++) t.over(x, y, slit, 200 / 255);
  return t;
};
P.display_emit = (t) => {
  t.fill(C('#c8f6ff'));
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) t.px(x, y, mixc(WHITE, C('#a8ecff'), clamp(Math.max(Math.abs(x - 15.5), Math.abs(y - 15.5)) / 16)));
  t.border(C('#7fe8ff'), 255, 2);
  return t;
};
// -- the Breeder (sim/breeder.py): a dark alloy plate - the canister's footprint at its centre (a ring groove, eight
// angular glyph ticks, circuit lines to the base light), the frame's tether marks toward its right edge, and the bright
// emitter pattern of the base light and the front slit (drawn glowing by the mesher; web/js/breeder.js lays the
// machine's accent colour over it)
P.breeder_top = (t) => {
  metal(t, '#242027', { bevel: 1, contrast: 0.6, scratches: 0 });
  t.ring(16, 16, 12, C('#141016'), 1); t.ring(16, 16, 11, C('#3c3341'), 0.5);
  const tick = C('#ff7fae'), wire = C('#8a3a5e');
  for (let i = 0; i < 8; i++) {
    const a = (i * Math.PI) / 4 + Math.PI / 8;
    const cx = 16 + Math.cos(a) * 10, cy = 16 + Math.sin(a) * 10;
    overLine(t, cx - Math.sin(a) * 1.5, cy + Math.cos(a) * 1.5, cx + Math.cos(a) * 1.2, cy + Math.sin(a) * 1.2, tick, 150 / 255);
    overLine(t, cx + Math.cos(a) * 1.2, cy + Math.sin(a) * 1.2, cx + Math.sin(a) * 1.5, cy - Math.cos(a) * 1.5, tick, 150 / 255);
    overLine(t, 16 + Math.cos(a) * 8, 16 + Math.sin(a) * 8, 16 + Math.cos(a) * 5, 16 + Math.sin(a) * 5, wire, 0.8);
  }
  t.disc(16, 16, 4, C('#100c12'));
  t.ring(16, 16, 3, C('#ff5d8f'), 0.6);
  for (let y = 14; y <= 17; y++) overLine(t, 27, y, 24, 16, wire, 0.7);   // the tether toward the frame cell
  for (const [x, y] of [[2, 2], [26, 2], [2, 26], [26, 26]]) { t.rect(x, y, x + 3, y + 3, C('#171219')); t.px(x, y, C('#453a4c')); }
  t.border(C('#171219'), 255, 1);
  return t;
};
P.breeder_side = (t) => {
  metal(t, '#1e1a22', { bevel: 0, contrast: 0.6, scratches: 0 });
  t.hline(0, W, 26, C('#0f0b12')); t.hline(0, W, 25, C('#382f40'));
  const slit = C('#ff77a8');
  for (const [x0, x1] of [[5, 10], [14, 18], [22, 27]]) for (let y = 28; y <= 29; y++) for (let x = x0; x <= x1; x++) t.over(x, y, slit, 200 / 255);
  return t;
};
P.breeder_emit = (t) => {
  t.fill(C('#ffd7e8'));
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) t.px(x, y, mixc(WHITE, C('#ff9cc4'), clamp(Math.max(Math.abs(x - 15.5), Math.abs(y - 15.5)) / 16)));
  t.border(C('#ff86b6'), 255, 2);
  return t;
};
// -- café, construction, camp
P.coffee_cup = (t) => { // a cup on its saucer: the coffee where the cup's top looks (rows 12-19), the cup's side below
  t.clearAll();
  const cup = R('#b8b2a6', '#d4cec2', '#e8e4da', '#f6f3ec', '#ffffff');
  for (let y = 12; y <= 19; y++) for (let x = 12; x <= 19; x++) {
    const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16);
    t.px(x, y, d > 3.4 ? cup[3] : mixc(C('#c8925a'), C('#4a2814'), clamp(d / 3.4)));
  }
  t.px(14, 14, C('#e8c08a'));
  for (let y = 20; y <= 29; y++) for (let x = 12; x <= 19; x++) t.px(x, y, cup[Math.max(0, Math.min(4, Math.round(3.2 - (x - 12) / 8 * 2.4 + dith(x, y) * 0.3)))]);
  t.hline(12, 19, 20, cup[4]);
  for (let y = 23; y <= 27; y++) { t.px(20, y, cup[2]); t.px(21, y, y === 23 || y === 27 ? cup[2] : cup[1]); }
  t.px(21, 24, [0, 0, 0], 0); t.px(21, 25, [0, 0, 0], 0); t.px(21, 26, [0, 0, 0], 0); t.px(22, 24, cup[1]); t.px(22, 25, cup[1]); t.px(22, 26, cup[1]);
  for (let x = 9; x <= 22; x++) { t.px(x, 30, cup[x < 12 ? 3 : 2]); t.px(x, 31, cup[0]); }
  for (const [x, y] of [[14, 9], [15, 7], [17, 8], [16, 5]]) t.px(x, y, [255, 255, 255], 150);
  return t;
};
P.menu_board = (t) => { // a chalkboard in a wooden frame, smudged, with a few chalked lines
  const r = t.r, f = fbm(r, 4, 2), v = new Float32Array(N);
  for (let k = 0; k < N; k++) v[k] = 0.4 + (f[k] - 0.5) * 0.5;
  t.mapc(v, R('#161c18', '#1b221d', '#212822', '#283028', '#30382f'), 0.4);
  woodFrame(t, WOODR('#6a4a2c'), 2);
  const ch = C('#e8e4d8');
  for (let y = 8; y < 27; y += 4) { const l = r.int(8, 15); for (let x = 5; x < 5 + l; x++) if ((x * 5 + y) % 7) t.over(x, y, ch, 0.75); t.over(24, y, C('#e8c070'), 0.85); t.over(25, y, C('#e8c070'), 0.85); }
  for (let x = 6; x < 18; x++) t.over(x, 5, C('#e8c070'), 0.8);
  return t;
};
P.bar_stool = (t) => { // chrome legs and a foot ring (its box shows columns 6-25, rows 12-31)
  t.fill(C('#3e3a36'));
  const chrome = R('#4a4e56', '#6a707a', '#9098a2', '#c0c8d0', '#eef2f6');
  t.fill(chrome[0]);
  for (const x0 of [7, 23]) for (let y = 0; y < S; y++) { t.px(x0, y, chrome[3]); t.px(x0 + 1, y, chrome[1]); }
  for (let y = 0; y < S; y++) for (let x = 9; x <= 22; x++) t.px(x, y, mixc(C('#2a2826'), C('#3e3a36'), (x - 9) / 13));
  for (let x = 6; x <= 25; x++) { t.px(x, 24, chrome[4]); t.px(x, 25, chrome[2]); t.px(x, 26, chrome[0]); }
  for (let x = 6; x <= 25; x++) { t.px(x, 12, C('#7a3e2c')); t.px(x, 13, C('#5a2e22')); }
  return t;
};
P.bar_stool_top = (t) => {
  t.fill(C('#3e3a36'));
  const leather = rampOf('#7a3e2c', 6, 0.8);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16);
    if (d > 10.5) continue;
    t.px(x, y, leather[Math.max(0, Math.min(5, Math.round(3 + (16 - x + 16 - y) * 0.08 - (d > 9.5 ? 1.5 : 0) + (d < 7 ? 0.5 : 0) + dith(x, y) * 0.4)))]);
  }
  t.ring(16, 16, 7.5, leather[1], 0.4);
  return t;
};
P.cafe_table_top = (t) => { // a dark wooden table top with a cup and saucer
  P.counter_top(t);
  t.disc(17, 17, 5, C('#c8c2b6')); t.disc(16.5, 16.5, 4.4, C('#ece6da')); t.disc(16.5, 16.5, 2.8, C('#d8d2c6'));
  t.disc(16.5, 16.5, 2, C('#4a2a14')); t.px(15, 15, C('#c69a6a')); t.rect(20, 15, 21, 16, C('#e8e2d6'));
  return t;
};
P.scaffold = (t) => { // poles at the corners, ledgers and a diagonal brace, lashed with rope (holes between)
  t.clearAll();
  const w = WOODR('#b08a50');
  const pole = (x) => { for (let y = 0; y < S; y++) { t.px(x, y, w[5]); t.px(x + 1, y, w[3]); t.px(x + 2, y, w[1]); } };
  pole(0); pole(29);
  for (const y of [0, 15, 29]) for (let x = 0; x < S; x++) { t.px(x, y, w[6]); t.px(x, y + 1, w[4]); t.px(x, y + 2, w[2]); }
  for (let k = 3; k < 29; k++) { t.px(k, 30 - k, w[4]); t.px(k + 1, 30 - k, w[2]); }
  for (const [x, y] of [[1, 1], [1, 16], [30, 16], [30, 1]]) { t.px(x, y, C('#d8c090')); t.px(x, y + 1, C('#a08a60')); }
  return t;
};
P.scaffold_top = (t) => { planks(t, WOODR('#b08a50'), { ph: 8, knots: 0.3 }); for (let y = 7; y < S; y += 8) for (let x = 0; x < S; x++) if ((x * 7 + y) % 9 < 2) t.setA(x, y, 0); return t; };
P.campfire_log = (t) => { // charred bark, glowing where the fire bites into it
  bark(t, rampOf('#3a2a1c', 6, 0.9), { stretch: 0.35, cols: 6, checks: 6 });
  for (let k = 0; k < N; k++) if (t.r() < 0.05) t.over(k & W, k >> 5, C('#0e0a08'), 0.6);
  for (const [x, y] of scatter(t.r, 8)) { t.pw(x, y, C('#ff7a20')); t.pw(x + 1, y, C('#c84010')); }
  return t;
};
P.campfire_fire = (t) => {
  t.clearAll();
  const r = t.r;
  for (let k = 0; k < 7; k++) {
    const cx = 5 + k * 3.6 + r() * 2, h = 13 + r() * 17, w = 2.5 + r() * 2;
    for (let y = 0; y < h; y++) {
      const half = w * (1 - y / h) * (1 + Math.sin(y * 0.6 + k) * 0.25);
      for (let x = -half; x <= half; x++) t.px(cx + x, W - y, mixc(C('#ff3a08'), C('#fff0a0'), clamp((y / h) * 0.55 + (1 - Math.abs(x) / Math.max(0.5, half)) * 0.55)), 255);
    }
  }
  for (const [x, y] of scatter(r, 6)) if (y < 14) t.px(x, y, C('#ffd060'));
  return t;
};
P.cairn = (t) => {
  t.clearAll();
  const st = R('#5e5a52', '#6e6a62', '#7e7a72', '#8e8a82', '#9e9a92', '#aeaaa2');
  for (const [x, y, rx, ry] of [[16, 28, 9, 3.6], [15, 22, 7.5, 3], [17, 16.5, 6, 2.8], [16, 11.5, 4.5, 2.4], [16, 7.5, 3, 2]]) {
    const sh = shape(); sh.ellipse(x, y, rx, ry);
    t.shadowShape(sh, 0.6);
    t.fillShape(sh, (px, py) => st[Math.max(0, Math.min(5, Math.round(3 + (x - px) / rx * 1.4 + (y - py) / ry * 1.2 + dith(px, py) * 0.5)))]);
    t.rimShape(sh, 1.1, 0.75);
  }
  return t;
};
P.planter_side = (t) => { P.concrete(t, '#7a7a76'); t.rect(0, 0, W, 3, C('#5e5e5a')); t.hline(0, W, 0, C('#9a9a96')); t.hline(0, W, 4, C('#4e4e4a')); for (const [x, y] of [[4, 2], [12, 1], [25, 2]]) { t.px(x, y + 2, C('#3a6a2a')); t.px(x, y + 3, C('#2a5a1e')); t.px(x + 1, y + 4, C('#3a6a2a')); } return t; };
P.planter_top = (t) => {
  P.concrete(t, '#7a7a76');
  const soilT = new Tex(t.r); soil(soilT, R('#24180e', '#2e1f13', '#392718', '#44301e', '#503a25'), { pebbles: 0 });
  for (let y = 3; y <= 28; y++) for (let x = 3; x <= 28; x++) t.px(x, y, soilT.get(x, y));
  t.inset(3, 3, 28, 28, 0.6, 1.2);
  const lr = rampOf('#3a8a2a', 6, 1);
  for (const [x, y, s] of scatter(t.r, 9, 0.8)) { if (x < 6 || x > 25 || y < 6 || y > 25) continue; for (let k = 0; k < 5; k++) drawLeaf(t, x + Math.cos(k * 1.26 + s) * 2, y + Math.sin(k * 1.26 + s) * 2, k * 1.26 + s, 'round', lr, 0.35 + s * 0.4, {}); }
  return t;
};

// ================================================================================================ profession stations
// Each station is a workbench in its own colour: a worktop with its overhang, legs, and on the front a framed plaque
// carrying the trade's sign, a glyph in a 16x16 box (x, y = its top-left corner; k = the ink, h = its highlight) that is
// drawn once into a mask (for its drop shadow and rim light) and once in colour.
const GLYPH = {
  anvil: (t, x, y, k, h) => { t.rect(x + 1, y + 4, x + 14, y + 6, k); t.rect(x + 4, y + 7, x + 11, y + 9, k); t.rect(x + 6, y + 10, x + 9, y + 12, k); t.rect(x + 3, y + 13, x + 12, y + 14, k); t.rect(x, y + 4, x + 2, y + 5, k); t.hline(x + 1, x + 14, y + 4, h); },
  cleaver: (t, x, y, k, h) => { t.rect(x + 2, y + 2, x + 13, y + 8, k); t.hline(x + 2, x + 13, y + 2, h); t.rect(x + 11, y + 9, x + 13, y + 14, k); t.px(x + 4, y + 4, [30, 30, 30]); },
  bread: (t, x, y, k, h) => { t.ellipse(x + 8, y + 9, 7, 4.5, k); for (let i = 0; i < 3; i++) t.line(x + 4 + i * 3, y + 7, x + 6 + i * 3, y + 11, mul(k, 0.7)); t.hline(x + 4, x + 11, y + 5, h); },
  saw: (t, x, y, k, h) => { t.rect(x + 1, y + 5, x + 12, y + 9, k); for (let i = 0; i < 6; i++) t.px(x + 2 + i * 2, y + 10, k); t.rect(x + 12, y + 3, x + 15, y + 11, mul(k, 0.75)); t.hline(x + 1, x + 12, y + 5, h); },
  threads: (t, x, y, k, h) => { for (const cx of [4, 11]) { t.rect(x + cx - 2, y + 3, x + cx + 2, y + 13, k); t.hline(x + cx - 3, x + cx + 3, y + 3, h); t.hline(x + cx - 3, x + cx + 3, y + 13, h); } t.line(x + 4, y + 8, x + 11, y + 6, h); },
  needle: (t, x, y, k, h) => { t.line(x + 13, y + 2, x + 3, y + 13, k); t.line(x + 14, y + 2, x + 4, y + 13, h); t.ring(x + 13, y + 3, 1.5, k, 0.6); t.line(x + 12, y + 4, x + 6, y + 6, mul(h, 0.9)); },
  hide: (t, x, y, k, h) => { t.ellipse(x + 8, y + 8, 6, 5.5, k); for (const [a, b] of [[2, 2], [13, 2], [2, 13], [13, 13]]) t.rect(x + a - 1, y + b - 1, x + a, y + b, k); t.ellipse(x + 7, y + 7, 3, 2, h); },
  pot: (t, x, y, k, h) => { t.ellipse(x + 8, y + 10, 6, 4.5, k); t.rect(x + 5, y + 3, x + 10, y + 6, k); t.hline(x + 4, x + 11, y + 3, h); t.vline(x + 5, y + 8, y + 12, h); },
  flame: (t, x, y, k, h) => { for (let yy = 0; yy < 13; yy++) { const half = 5 * Math.sin(yy / 13 * Math.PI) + (yy > 6 ? 1 : 0); t.hline(x + 8 - half, x + 8 + half, y + 14 - yy, k); } t.ellipse(x + 8, y + 11, 2, 3, h); },
  bottle: (t, x, y, k, h) => { t.rect(x + 4, y + 7, x + 11, y + 14, k); t.rect(x + 6, y + 2, x + 9, y + 6, k); t.vline(x + 5, y + 8, y + 13, h); t.hline(x + 6, x + 9, y + 2, h); },
  mug: (t, x, y, k, h) => { t.rect(x + 3, y + 4, x + 11, y + 14, k); t.ring(x + 12.5, y + 9, 2.5, k, 0.7); t.hline(x + 3, x + 11, y + 4, h); t.rect(x + 4, y + 2, x + 10, y + 3, [240, 240, 230]); },
  flask: (t, x, y, k, h) => { t.rect(x + 6, y + 1, x + 9, y + 6, k); for (let yy = 7; yy < 15; yy++) { const half = 2 + (yy - 7) * 0.8; t.hline(x + 8 - half, x + 8 + half, y + yy, k); } t.hline(x + 4, x + 11, y + 11, h); },
  beaker: (t, x, y, k, h) => GLYPH.flask(t, x, y, k, h),
  gem: (t, x, y, k, h) => { for (let yy = 0; yy < 4; yy++) t.hline(x + 5 - yy, x + 10 + yy, y + 3 + yy, k); for (let yy = 0; yy < 7; yy++) t.hline(x + 2 + yy, x + 13 - yy, y + 7 + yy, k); t.hline(x + 4, x + 11, y + 4, h); t.line(x + 8, y + 7, x + 8, y + 13, h); },
  page: (t, x, y, k, h) => { t.rect(x + 3, y + 1, x + 12, y + 14, k); for (let yy = 4; yy < 13; yy += 2) t.hline(x + 5, x + 10, y + yy, mul(k, 0.6)); t.px(x + 12, y + 1, h); },
  press: (t, x, y, k, h) => { t.rect(x + 1, y + 1, x + 14, y + 3, k); t.rect(x + 7, y + 4, x + 8, y + 8, k); t.rect(x + 3, y + 9, x + 12, y + 11, k); t.rect(x + 1, y + 13, x + 14, y + 14, k); t.hline(x + 1, x + 14, y + 1, h); },
  quill: (t, x, y, k, h) => { for (let i = 0; i < 10; i++) { t.hline(x + 13 - i - 2, x + 13 - i + 1, y + 1 + i, k); } t.line(x + 4, y + 10, x + 2, y + 14, k); t.line(x + 13, y + 1, x + 5, y + 9, h); },
  cheese: (t, x, y, k, h) => { for (let yy = 0; yy < 10; yy++) t.hline(x + 1, x + 1 + yy * 1.4, y + 4 + yy, k); t.disc(x + 4, y + 10, 1.2, mul(k, 0.6)); t.disc(x + 8, y + 12, 1, mul(k, 0.6)); t.line(x + 1, y + 4, x + 14, y + 13, h); },
  bubbles: (t, x, y, k, h) => { for (const [cx, cy, r] of [[5, 10, 3.5], [11, 6, 2.6], [11, 12, 2], [5, 3, 1.6]]) { t.ring(x + cx, y + cy, r, k, 0.7); t.px(x + cx - 1, y + cy - 1, h); } },
  bee: (t, x, y, k, h) => { t.ellipse(x + 8, y + 9, 5, 3.5, k); for (const xx of [6, 9]) t.vline(x + xx, y + 6, y + 12, [30, 26, 20]); t.ellipse(x + 6, y + 4, 2.5, 2, h); t.ellipse(x + 10, y + 4, 2.5, 2, h); },
  drops: (t, x, y, k, h) => { for (const [cx, cy] of [[5, 6], [11, 9]]) { for (let yy = 0; yy < 6; yy++) { const half = Math.sin(yy / 6 * Math.PI) * 2.6 + yy * 0.2; t.hline(x + cx - half, x + cx + half, y + cy + yy, k); } t.px(x + cx - 1, y + cy + 2, h); } },
  wheat: (t, x, y, k, h) => { t.vline(x + 8, y + 3, y + 14, k); for (let yy = 2; yy < 10; yy += 2) { t.rect(x + 5, y + yy, x + 7, y + yy + 1, k); t.rect(x + 9, y + yy + 1, x + 11, y + yy + 2, k); } t.px(x + 8, y + 1, h); },
  brick: (t, x, y, k, h) => { for (let r = 0; r < 3; r++) for (let c = -1; c < 3; c++) { const bx = x + c * 6 + (r % 2) * 3 + 1, by = y + 2 + r * 4; t.rect(Math.max(x + 1, bx), by, Math.min(x + 14, bx + 4), by + 2, k); t.hline(Math.max(x + 1, bx), Math.min(x + 14, bx + 4), by, h); } },
  gun: (t, x, y, k, h) => { t.rect(x + 1, y + 4, x + 14, y + 6, k); t.rect(x + 9, y + 7, x + 12, y + 13, k); t.rect(x + 6, y + 7, x + 8, y + 9, mul(k, 0.8)); t.hline(x + 1, x + 14, y + 4, h); },
  gear: (t, x, y, k, h) => { t.disc(x + 8, y + 8, 5, k); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; t.rect(Math.round(x + 8 + Math.cos(a) * 6) - 1, Math.round(y + 8 + Math.sin(a) * 6) - 1, Math.round(x + 8 + Math.cos(a) * 6), Math.round(y + 8 + Math.sin(a) * 6), k); } t.disc(x + 8, y + 8, 2, mul(k, 0.4)); t.px(x + 6, y + 5, h); },
  cog: (t, x, y, k, h) => GLYPH.gear(t, x, y, k, h),
  fish: (t, x, y, k, h) => { t.ellipse(x + 7, y + 8, 5.5, 3.5, k); for (let i = 0; i < 4; i++) t.vline(x + 12 + i, y + 8 - i, y + 8 + i, k); t.px(x + 4, y + 7, [20, 20, 20]); t.hline(x + 3, x + 9, y + 5, h); },
  apple: (t, x, y, k, h) => { t.disc(x + 8, y + 9, 5.2, k); t.vline(x + 8, y + 2, y + 4, [90, 60, 30]); t.ellipse(x + 11, y + 3, 2, 1, [80, 150, 60]); t.disc(x + 6, y + 7, 1.4, h); },
  pan: (t, x, y, k, h) => { t.ellipse(x + 6, y + 9, 5.5, 4, k); t.rect(x + 11, y + 8, x + 15, y + 9, k); t.ellipse(x + 5, y + 8, 3, 2, h); },
  coin: (t, x, y, k, h) => { t.disc(x + 8, y + 8, 6, k); t.ring(x + 8, y + 8, 4.5, mul(k, 0.7), 0.6); t.vline(x + 8, y + 4, y + 12, mul(k, 0.6)); t.disc(x + 6, y + 6, 1.2, h); },
  chart: (t, x, y, k, h) => { t.vline(x + 1, y + 1, y + 14, k); t.hline(x + 1, x + 14, y + 14, k); t.line(x + 2, y + 12, x + 6, y + 7, h); t.line(x + 6, y + 7, x + 9, y + 9, h); t.line(x + 9, y + 9, x + 14, y + 2, h); },
  cross: (t, x, y, k, h) => { t.rect(x + 6, y + 1, x + 9, y + 14, k); t.rect(x + 1, y + 6, x + 14, y + 9, k); t.hline(x + 6, x + 9, y + 1, h); t.vline(x + 1, y + 6, y + 9, h); },
  sun: (t, x, y, k, h) => { t.disc(x + 8, y + 8, 3.6, k); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; t.line(x + 8 + Math.cos(a) * 5, y + 8 + Math.sin(a) * 5, x + 8 + Math.cos(a) * 7, y + 8 + Math.sin(a) * 7, k); } t.disc(x + 7, y + 7, 1.2, h); },
  book: (t, x, y, k, h) => { t.rect(x + 2, y + 2, x + 13, y + 13, k); t.vline(x + 7, y + 2, y + 13, mul(k, 0.6)); t.vline(x + 8, y + 2, y + 13, h); for (let yy = 5; yy < 12; yy += 2) { t.hline(x + 3, x + 6, y + yy, mul(k, 0.75)); t.hline(x + 9, x + 12, y + yy, mul(k, 0.75)); } },
  sack: (t, x, y, k, h) => { t.ellipse(x + 8, y + 10, 6, 4.8, k); t.rect(x + 6, y + 3, x + 9, y + 5, k); t.hline(x + 5, x + 10, y + 5, mul(k, 0.6)); t.disc(x + 6, y + 9, 1.3, h); },
  shirt: (t, x, y, k, h) => { t.rect(x + 4, y + 4, x + 11, y + 14, k); t.rect(x + 1, y + 4, x + 3, y + 8, k); t.rect(x + 12, y + 4, x + 14, y + 8, k); t.line(x + 6, y + 4, x + 8, y + 7, h); t.line(x + 10, y + 4, x + 8, y + 7, h); },
  scissors: (t, x, y, k, h) => { t.ring(x + 4, y + 11, 2.4, k, 0.7); t.ring(x + 11, y + 11, 2.4, k, 0.7); t.line(x + 5, y + 9, x + 11, y + 1, k); t.line(x + 10, y + 9, x + 4, y + 1, k); t.px(x + 8, y + 5, h); },
  horseshoe: (t, x, y, k, h) => { for (let a = 0; a <= 16; a++) { const an = Math.PI + a / 16 * Math.PI; t.rect(Math.round(x + 8 + Math.cos(an) * 5) - 1, Math.round(y + 8 - Math.sin(an) * -5), Math.round(x + 8 + Math.cos(an) * 5), Math.round(y + 8 - Math.sin(an) * -5) + 1, k); } t.rect(x + 2, y + 9, x + 4, y + 13, k); t.rect(x + 12, y + 9, x + 14, y + 13, k); },
  shield: (t, x, y, k, h) => { for (let yy = 0; yy < 13; yy++) { const half = yy < 7 ? 6 : 6 - (yy - 6) * 0.9; t.hline(x + 8 - half, x + 8 + half, y + 2 + yy, k); } t.vline(x + 8, y + 3, y + 13, h); t.hline(x + 3, x + 13, y + 6, h); },
  arrow: (t, x, y, k, h) => { t.line(x + 2, y + 13, x + 13, y + 2, k); t.line(x + 3, y + 13, x + 14, y + 2, k); t.rect(x + 10, y + 1, x + 14, y + 2, h); t.rect(x + 13, y + 1, x + 14, y + 5, h); t.line(x + 1, y + 11, x + 4, y + 14, mul(k, 0.7)); },
  sprout: (t, x, y, k, h) => { t.vline(x + 8, y + 6, y + 14, k); t.ellipse(x + 5, y + 6, 3, 2, k); t.ellipse(x + 11, y + 4, 3, 2, h); t.hline(x + 3, x + 13, y + 14, mul(k, 0.6)); },
  axe: (t, x, y, k, h) => { t.line(x + 3, y + 14, x + 11, y + 4, [140, 100, 60]); t.rect(x + 8, y + 1, x + 14, y + 6, k); t.vline(x + 14, y + 1, y + 6, h); },
  pick: (t, x, y, k, h) => { t.line(x + 4, y + 14, x + 10, y + 5, [140, 100, 60]); for (let a = 0; a < 12; a++) t.px(x + 2 + a, y + 4 + Math.round(Math.abs(a - 6) * 0.5), k); t.px(x + 2, y + 6, h); },
  sword: (t, x, y, k, h) => { t.line(x + 4, y + 11, x + 13, y + 2, k); t.line(x + 5, y + 11, x + 14, y + 2, h); t.line(x + 2, y + 9, x + 7, y + 14, mul(k, 0.8)); t.line(x + 2, y + 14, x + 4, y + 12, [140, 100, 60]); },
  crown: (t, x, y, k, h) => { t.rect(x + 2, y + 8, x + 13, y + 12, k); for (const xx of [2, 7, 13]) { t.vline(x + xx, y + 3, y + 8, k); t.disc(x + xx, y + 3, 1.3, h); } t.line(x + 2, y + 8, x + 5, y + 5, k); t.line(x + 13, y + 8, x + 10, y + 5, k); },
  note: (t, x, y, k, h) => { t.disc(x + 5, y + 12, 2.6, k); t.disc(x + 12, y + 10, 2.6, k); t.vline(x + 7, y + 2, y + 12, k); t.vline(x + 14, y + 1, y + 10, k); t.rect(x + 7, y + 1, x + 14, y + 3, h); },
  abc: (t, x, y, k, h) => { t.line(x + 1, y + 13, x + 4, y + 3, k); t.line(x + 4, y + 3, x + 7, y + 13, k); t.hline(x + 2, x + 6, y + 9, k); t.vline(x + 9, y + 3, y + 13, k); t.ring(x + 11, y + 6, 2.2, k, 0.6); t.ring(x + 11, y + 11, 2.2, k, 0.6); },
  flower: (t, x, y, k, h) => { for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; t.disc(x + 8 + Math.cos(a) * 3.5, y + 7 + Math.sin(a) * 3.5, 2.4, k); } t.disc(x + 8, y + 7, 1.8, h); t.vline(x + 8, y + 11, y + 15, [80, 150, 60]); },
  hammer: (t, x, y, k, h) => { t.line(x + 3, y + 14, x + 10, y + 6, [140, 100, 60]); t.rect(x + 6, y + 2, x + 14, y + 6, k); t.hline(x + 6, x + 14, y + 2, h); },
  bow: (t, x, y, k, h) => { for (let a = -7; a <= 7; a++) t.px(x + 4 + Math.round(Math.cos(a / 7 * 1.2) * 6), y + 8 + a, k); t.vline(x + 4, y + 1, y + 15, h); },
  wool: (t, x, y, k, h) => { t.disc(x + 8, y + 8, 6, k); for (let i = 0; i < 4; i++) t.line(x + 3, y + 5 + i * 2, x + 13, y + 3 + i * 2 + 2, mul(k, 0.7)); t.disc(x + 6, y + 6, 1.3, h); },
  scroll: (t, x, y, k, h) => { t.rect(x + 3, y + 3, x + 12, y + 12, k); t.rect(x + 2, y + 2, x + 13, y + 3, h); t.rect(x + 2, y + 12, x + 13, y + 13, h); for (let yy = 5; yy < 11; yy += 2) t.hline(x + 5, x + 10, y + yy, mul(k, 0.6)); },
  cup: (t, x, y, k, h) => { t.rect(x + 3, y + 6, x + 11, y + 13, k); t.ring(x + 12.5, y + 9, 2.2, k, 0.6); t.hline(x + 1, x + 13, y + 14, k); t.hline(x + 4, x + 10, y + 6, mul(k, 0.55)); for (const xx of [5, 8]) { t.px(x + xx, y + 3, h); t.px(x + xx + 1, y + 1, h); } },
  compass: (t, x, y, k, h) => { t.ring(x + 8, y + 8, 6, k, 0.8); for (let i = 0; i < 5; i++) { t.px(x + 8, y + 2 + i, [210, 50, 40]); t.px(x + 8, y + 10 + i, k); } t.line(x + 4, y + 8, x + 12, y + 8, mul(k, 0.7)); t.disc(x + 8, y + 8, 1, h); },
  bowl: (t, x, y, k, h) => { for (let yy = 0; yy < 6; yy++) { const half = 7 - yy * 0.6; t.hline(x + 8 - half, x + 8 + half, y + 8 + yy, k); } t.ellipse(x + 8, y + 8, 6, 1.6, [240, 210, 140]); t.line(x + 9, y + 1, x + 6, y + 7, h); t.line(x + 12, y + 1, x + 9, y + 7, h); },
  joystick: (t, x, y, k, h) => { t.rect(x + 2, y + 10, x + 13, y + 14, k); t.vline(x + 8, y + 4, y + 10, mul(k, 0.8)); t.disc(x + 8, y + 3, 2.4, [220, 50, 60]); t.disc(x + 4, y + 12, 1, h); t.disc(x + 11, y + 12, 1, h); },
  relic: (t, x, y, k, h) => { for (let yy = 0; yy < 12; yy++) { const half = 6 - Math.abs(yy - 6) * 0.9; t.hline(x + 8 - half, x + 8 + half, y + 2 + yy, k); } t.disc(x + 8, y + 8, 2, [150, 220, 250]); t.px(x + 7, y + 7, [240, 252, 255]); t.ring(x + 8, y + 8, 3.5, h, 0.5); },
};
const METAL_ST = /anvil|gun|tinker|terminal|exchange|teller|register|medical|glass|kiln|press|espresso|arcade|konbini|ceo/;
function stationBody(t, col, metalic, vertical) {
  if (metalic) return metal(t, mul(col, 0.85), { rivets: true, contrast: 0.7 });
  const ramp = rampOf(mul(col, 0.95), 7, 0.85);
  planks(t, ramp, { vertical, knots: 0.3, ph: 8, tone: 0.22 });
  return ramp;
}
function stationFace(t, key, face) {
  const st = STATIONS[key] || { color: '#8a6a40', motif: 'cog' };
  const col = C(st.color), metalic = METAL_ST.test(key), r = t.r;
  const trim = rampOf(mul(col, 0.58), 7, 0.85);
  if (face === 'top') {
    stationBody(t, col, metalic, true);
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { // the worktop's edge banding all round
      const e = Math.min(x, y, W - x, W - y);
      if (e < 2) t.px(x, y, trim[e === 0 ? (x === 0 || y === 0 ? 6 : 1) : 3]);
    }
    t.inset(2, 2, W - 2, W - 2, 0.8, 1.08);
    if (/cooking|bakery|kiln|furnace|soap|brewing|dye|noodle/.test(key)) { // a hob or a vat
      t.disc(16, 16, 9.5, C('#141010')); t.ring(16, 16, 9.5, trim[1], 0.9); t.ring(16, 16, 8.6, C('#5a5a60'), 0.5);
      const liquid = /dye/.test(key) ? '#7a3ca0' : /brewing/.test(key) ? '#a8701e' : /soap/.test(key) ? '#d8e4e8' : /noodle/.test(key) ? '#c89a5a' : null;
      if (liquid) { const lr = rampOf(liquid, 5, 0.7); for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16); if (d < 7.6) t.px(x, y, lr[Math.max(0, Math.min(4, Math.round(2.4 + Math.sin(d * 1.2) * 0.8 + (16 - x + 16 - y) * 0.05)))]); } t.px(13, 13, WHITE); }
      else { for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16); if (d < 7) t.px(x, y, mixc(C('#ffb040'), C('#5a1a08'), clamp(d / 7 + ((x * 7 + y * 3) % 5) * 0.06))); } }
    } else if (key === 'cartographer_table') {
      const sh = shape(); sh.rect(4, 4, 27, 27);
      t.shadowShape(sh, 0.6); t.fillShape(sh, (x, y) => mixc(C('#efe2be'), C('#d4c49a'), clamp(((x * 3 + y * 5) % 7) / 14 + (x + y) / 80)));
      t.line(6, 22, 12, 10, C('#4a7a3a')); t.line(12, 10, 20, 14, C('#3a6aa8')); t.line(20, 14, 25, 6, C('#a84a2a')); t.ring(22, 22, 3, C('#7a5a30'), 0.6); t.px(22, 19, C('#c02020'));
    } else if (key === 'espresso_machine') {
      metal(t, '#3a3a40', { rivets: true });
      for (const x of [10, 21]) { t.disc(x, 16, 3.6, C('#141418')); t.ring(x, 16, 3.6, C('#c0c0c8'), 0.6); t.px(x - 2, 14, WHITE); }
    } else if (/anvil/.test(key)) {
      const sh = shape(); sh.poly([[5, 11], [21, 11], [27, 15], [21, 20], [5, 20]]);
      t.shadowShape(sh, 0.55, 2, 2); t.fillShape(sh, (x, y) => IRON[Math.max(2, Math.min(6, Math.round(4.6 - (y - 11) * 0.25)))]); t.rimShape(sh, 1.3, 0.7);
    } else if (/table|desk|bench|counter|stall|curator|press|scribe|library|realtor|noble|ceo|school/.test(key)) { // papers and a tool
      const p = shape(); p.poly([[5, 6], [16, 5], [17, 16], [6, 17]]);
      t.shadowShape(p, 0.65); t.fillShape(p, (x, y) => mixc(C('#f2ead6'), C('#d8ccb2'), (x + y - 11) / 22));
      for (let y = 8; y < 15; y += 2) t.line(7, y, 13, y - 0.4, C('#6a6058'));
      // the trade's own thing lying on the worktop: its sign as an object, in a light tint, casting its shadow
      const g = GLYPH[st.motif] || GLYPH.cog, m = shape(), ink = mixc(col, C('#f2e8d4'), 0.55), hi = mixc(ink, WHITE, 0.5);
      g(m, 14, 14, ink, hi);
      t.shadowShape(m, 0.55, 1, 1); t.shadowShape(m, 0.8, 2, 2);
      g(t, 14, 14, ink, hi);
      t.rimShape(m, 1.1, 0.78);
    } else { // tools laid on a cloth
      const cloth = rampOf(mixc(col, C('#e8e0d0'), 0.6), 5, 0.6);
      for (let y = 7; y <= 24; y++) for (let x = 7; x <= 24; x++) t.px(x, y, cloth[2 + ((x + y) % 2)]);
      t.inset(7, 7, 24, 24, 0.8, 1.1);
      const ink = col.map((v) => Math.min(255, v * 0.5)), m = shape(), g = GLYPH[st.motif] || GLYPH.cog;
      g(m, 8, 8, ink, ink); t.shadowShape(m, 0.75); g(t, 8, 8, mul(col, 0.55), mul(col, 0.8));
    }
    return t;
  }
  const bodyRamp = stationBody(t, col, metalic, false);
  for (let x = 0; x < S; x++) { t.px(x, 0, trim[6]); t.px(x, 1, trim[4]); t.px(x, 2, trim[3]); t.px(x, 3, trim[1]); t.mul(x, 4, 0.72); t.mul(x, 5, 0.88); } // the worktop's overhang
  for (const [x0, x1] of [[0, 2], [29, 31]]) for (let y = 4; y < S; y++) for (let x = x0; x <= x1; x++) t.px(x, y, trim[x === x0 ? 4 : x === x1 ? 1 : 2]);   // legs
  for (let y = 4; y < S; y++) { t.mul(3, y, 0.8); t.mul(28, y, 0.85); }
  if (face === 'front') {
    const plaqueFrame = shape(); plaqueFrame.rect(6, 7, 25, 26);
    t.shadowShape(plaqueFrame, 0.6);
    t.fillShape(plaqueFrame, (x, y) => (metalic ? IRON : BRASS)[Math.max(1, Math.min(6, Math.round(3.6 - (x - 6) * 0.06 - (y - 7) * 0.06 + dith(x, y) * 0.5)))]);
    t.rimShape(plaqueFrame, 1.25, 0.65);
    const plaque = rampOf(mul(col, 0.42), 5, 0.6);
    for (let y = 8; y <= 25; y++) for (let x = 7; x <= 24; x++) t.px(x, y, plaque[Math.max(0, Math.min(4, Math.round(2.2 + (x + y - 32) * -0.04 + dith(x, y) * 0.4)))]);
    t.inset(7, 8, 24, 25, 0.6, 1.25);
    const ink = col.map((v) => Math.min(255, v * 1.3 + 78)), hi = mixc(ink, WHITE, 0.55);
    const g = GLYPH[st.motif] || GLYPH.cog, m = shape();
    g(m, 8, 9, ink, hi);
    t.shadowShape(m, 0.5);
    g(t, 8, 9, ink, hi);
    t.rimShape(m, 1.12, 0.8);
    if (key === 'espresso_machine') { t.rect(3, 28, 28, 30, C('#c0c0c8')); t.hline(3, 28, 28, WHITE); for (let x = 5; x < 27; x += 2) t.px(x, 29, C('#6a6a72')); }
    if (key === 'arcade_cabinet') { t.rect(4, 4, 27, 6, C('#ff3ad0')); t.hline(4, 27, 5, C('#ffb0f0')); }
    if (key === 'konbini_counter') { t.rect(3, 27, 28, 29, C('#e84a3a')); t.rect(3, 4, 28, 5, C('#3ac08a')); }
  } else {
    const dr = shape(); dr.rect(5, 8, 26, 14);
    t.fillShape(dr, (x, y) => bodyRamp[Math.max(0, Math.min(bodyRamp.length - 1, Math.round(bodyRamp.length * 0.5 + (y === 8 ? 1.5 : 0))))]);
    fieldPanel(t, 5, 8, 26, 14); knob(t, 14, 10, 3);
    fieldPanel(t, 5, 17, 26, 28);
  }
  return t;
}
P.st_front = (t, p) => stationFace(t, p, 'front');
P.st_side = (t, p) => stationFace(t, p, 'side');
P.st_top = (t, p) => stationFace(t, p, 'top');

// ================================================================================================ generation 3
// -- modern and future building skins
P.white_composite = (t) => { // clean white composite cladding: a soft sheen, panel reveals where the sheets meet
  const r = t.r, f = fbm(r, 2, 2), v = new Float32Array(N);
  const ramp = R('#a3a9b0', '#bac0c6', '#cdd2d7', '#dcdfe3', '#e7e9ec', '#eff1f3', '#f6f7f8', '#fdfdfe');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) v[y * S + x] = 0.7 + (f[y * S + x] - 0.5) * 0.08 - (y / S) * 0.1 + Math.max(0, 1 - Math.abs(x + y - 30) / 9) * 0.07;
  t.mapc(v, ramp, 0.35);
  for (let k = 0; k < S; k++) { t.px(k, 0, ramp[1]); t.px(0, k, ramp[1]); t.px(k, 1, ramp[7]); t.px(1, k, ramp[7]); t.px(k, W, ramp[3]); t.px(W, k, ramp[3]); t.px(k, 15, ramp[3]); t.px(k, 16, ramp[1]); t.px(k, 17, ramp[7]); }
  t.px(0, 0, ramp[0]); t.px(0, 16, ramp[0]);
  return t;
};
P.hex_glass = (t) => { // hexagonal panes of tinted glass in white-silver frames
  t.clearAll();
  const w = worleyPts([[8, 8, 0.2], [24, 8, 0.6], [0, 24, 0.4], [16, 24, 0.8]]);
  const glass = C('#6eb4cd'), frame = R('#8a96a0', '#aab6be', '#c8d2d8', '#e2e8ec', '#f6f9fa');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, p = w.pts[w.id[k]];
    let dx = x + 0.5 - p[0], dy = y + 0.5 - p[1];
    if (dx > S / 2) dx -= S; if (dx < -S / 2) dx += S; if (dy > S / 2) dy -= S; if (dy < -S / 2) dy += S;
    const e = w.f2[k] - w.f1[k];
    if (e < 1.5) { t.px(x, y, frame[Math.max(0, Math.min(4, Math.round(2.4 + (-dx - dy) * 0.12)))]); continue; }
    const g = clamp(0.5 + (dx + dy) * 0.03), band = Math.max(0, 1 - Math.abs(dx - dy + 3) / 3);
    const c = mixc(mixc(mixc(glass, WHITE, 0.25), mul(glass, 0.75), g), WHITE, band * 0.3 + p[2] * 0.08);
    t.px(x, y, c, Math.round(120 + g * 30 + band * 50));
    if (e < 2.5) t.px(x, y, mul(c, 0.82), 175);
  }
  return t;
};
P.lattice_window = (t) => { // a lacquered wooden lattice: a frame, a square grid crossed by diamonds, open between the bars
  t.clearAll();
  const ramp = rampOf('#a03428', 7, 0.8), sh = shape();
  sh.rect(0, 0, W, 1); sh.rect(0, S - 2, W, W); sh.rect(0, 0, 1, W); sh.rect(S - 2, 0, W, W);
  for (const g of [8, 16, 24]) { sh.rect(g - 1, 0, g - 1, W); sh.rect(0, g - 1, W, g - 1); }
  for (let k = 0; k <= 16; k++) for (const [ox, oy] of [[0, 0], [16, 0], [0, 16], [16, 16]]) {
    sh.px(ox + 8 + k / 2, oy + k / 2); sh.px(ox + 8 - k / 2, oy + k / 2); sh.px(ox + k / 2, oy + 8 + k / 2); sh.px(ox + 16 - k / 2, oy + 8 + k / 2);
  }
  for (const [cx, cy] of [[8, 8], [24, 8], [8, 24], [24, 24]]) { sh.rect(cx - 2, cy - 2, cx, cy); }
  t.fillShape(sh, (x, y) => ramp[Math.max(1, Math.min(6, Math.round(3.6 + Math.sin((x + y) * 0.7) * 0.4 + dith(x, y) * 0.4)))]);
  t.rimShape(sh, 1.25, 0.7);
  for (const [cx, cy] of [[8, 8], [24, 8], [8, 24], [24, 24]]) { t.px(cx - 2, cy - 2, BRASS[5]); t.px(cx - 1, cy - 1, BRASS[3]); t.px(cx, cy, BRASS[1]); }
  return t;
};
P.wood_panel = (t) => { // panelled wainscot: stiles and rails round two tall raised panels
  const ramp = WOODR('#6e482c');
  planks(t, ramp, { ph: 16, vertical: true, knots: 0.15, tone: 0.12 });
  beamH(t, 0, W, 0, 2, ramp); beamH(t, 0, W, 29, 31, ramp);
  beamV(t, 0, 2, 3, 28, ramp); beamV(t, 15, 17, 3, 28, ramp); beamV(t, 30, 31, 3, 28, ramp);
  fieldPanel(t, 3, 3, 14, 28); fieldPanel(t, 18, 3, 29, 28);
  for (let x = 0; x < S; x++) { t.mul(x, 3, 0.75); }
  return t;
};
P.mosaic_tiles = (t) => { // tesserae laid in concentric diamonds: cream, ochre, terracotta, a teal ring, a dark heart
  const r = t.r, cols = [R('#c8b48e', '#dccaa2', '#ece0c0'), R('#a8742e', '#c8963e', '#ddb058'), R('#86381e', '#a8502e', '#c46a40'), R('#24605e', '#327c7a', '#4a9a96'), R('#26262c', '#36363e', '#4a4a54')];
  const rings = [4, 2, 3, 0, 1, 0, 2, 0];
  const grout = R('#6a6052', '#7a7062', '#8a8070');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const i = x >> 2, j = y >> 2, lx = x & 3, ly = y & 3;
    if (lx === 3 || ly === 3) { t.px(x, y, grout[lx === 3 && ly === 3 ? 0 : 1]); continue; }
    const d = Math.min(7, Math.round(Math.abs(i - 3.5) + Math.abs(j - 3.5) - 1));
    const rp = cols[rings[Math.max(0, d)]], tone = ((i * 7 + j * 13) % 5) / 5;
    let v = 1 + (tone - 0.4) * 0.8 + (lx === 0 || ly === 0 ? 0.6 : 0) - (lx === 2 && ly === 2 ? 0.6 : 0);
    t.px(x, y, rp[Math.max(0, Math.min(2, Math.round(v)))]);
  }
  for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) if ((i * 5 + j * 3) % 7 === 0) t.px(i * 4, j * 4, WHITE);
  return t;
};
P.green_tiles = (t) => { // handmade glazed tiles: each its own green, glossy, a little uneven
  const L = tileGrid(8);
  const greens = [R('#3e6e58', '#4c806a', '#5c947c', '#70a88e', '#88baa2', '#a4ccb8', '#c8e2d4'), R('#36624e', '#43745e', '#528670', '#649a82', '#7aae96', '#96c2ac', '#bcdccc'),
    R('#4a7a64', '#5a8e76', '#6ca288', '#82b49c', '#9ac6b0', '#b4d6c4', '#d4ece0')];
  const pick = L.pieces.map((p, i) => greens[(i * 7 + 3) % 3]);
  glazed(t, L, greens[0], R('#8a8e86', '#9ea29a', '#b0b4ac'), { rampOf: (p) => pick[p], tone: 0.22 });
  return t;
};
P.metal_cladding = (t) => { // standing-seam sheet: flat pans between raised seams, brushed along their length
  const r = t.r, ramp = rampOf('#949aa0', 8, 0.7), brush = fbm(r, 4, 3, 0.6, 0.4, 6), cloud = fbm(r, 2, 2), v = new Float32Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, u = x % 8;
    let val = 0.55 + (brush[k] - 0.5) * 0.25 + (cloud[k] - 0.5) * 0.18 + Math.sin(((u + 0.5) / 8) * Math.PI) * 0.06;
    if (u === 0) val = 0.92; else if (u === 1) val = 0.62; else if (u === 7) val -= 0.18;
    v[k] = val;
  }
  t.mapc(v, ramp, 0.35);
  for (let x = 0; x < S; x += 8) { t.px(x, 0, ramp[2]); t.px(x, 16, ramp[2]); }
  return t;
};
P.steel_frame = (t) => { // a bay of structural steel: beams round the edge, a diagonal brace, gusset plates and bolts; open between
  t.clearAll();
  const sh = shape();
  sh.rect(0, 0, W, 3); sh.rect(0, S - 4, W, W); sh.rect(0, 0, 3, W); sh.rect(S - 4, 0, W, W);
  for (let k = 0; k < S; k++) sh.rect(k - 1, k - 1, k + 1, k + 1);
  sh.poly([[3, 3], [11, 3], [3, 11]]); sh.poly([[W - 3, W - 3], [W - 11, W - 3], [W - 3, W - 11]]);
  t.fillShape(sh, (x, y) => STEEL[Math.max(1, Math.min(7, Math.round(4.5 + Math.sin(x * 0.4 + y * 0.3) * 0.4 + dith(x, y) * 0.5)))]);
  t.rimShape(sh, 1.25, 0.65);
  for (let k = 0; k < S; k++) { t.px(k, 1, STEEL[2]); t.px(1, k, STEEL[2]); t.px(k, S - 2, STEEL[1]); t.px(S - 2, k, STEEL[1]); }
  for (const [x, y] of [[5, 5], [8, 5], [5, 8], [W - 6, W - 6], [W - 9, W - 6], [W - 6, W - 9], [12, 1], [20, 1], [12, W - 2], [20, W - 2]]) rivet(t, x, y, STEEL);
  rustOver(t, 0.08, false);
  for (let k = 0; k < N; k++) if (!sh.m[k]) t.d[k * 4 + 3] = 0;
  return t;
};
// herringbone of blocks u wide and 2u long (cell (a, b) of the u grid: (a - b) mod 4 says which half of which block)
function herringbone(t, ramp, joint, u, o = {}) {
  const r = t.r, n = (S / u) | 0, tones = new Float32Array(n * n * 2), fine = vnoise(r, 16);
  for (let i = 0; i < tones.length; i++) tones[i] = (r() - 0.5) * (o.tone ?? 0.3);
  const ramps = o.variants ? pieceRamps(r, n * n * 2, ramp, o.variants) : null;
  const blk = (x, y) => {
    const a = Math.floor(x / u), b = Math.floor(y / u), s = (((a - b) % 4) + 4) % 4;
    if (s <= 1) return { id: ((((a - s) % n) + n) % n) * n * 2 + (((b % n) + n) % n) * 2, hor: true, ax: x - (a - s) * u, ay: y - b * u };
    const b0 = s === 3 ? b : b - 1;
    return { id: (((a % n) + n) % n) * n * 2 + (((b0 % n) + n) % n) * 2 + 1, hor: false, ax: x - a * u, ay: y - b0 * u };
  };
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const q = blk(x, y), qr = blk(x + 1, y), qd = blk(x, y + 1), ql = blk(x - 1, y), qu = blk(x, y - 1);
    if (qr.id !== q.id || qd.id !== q.id) { t.px(x, y, joint[(ql.id !== q.id || qu.id !== q.id) ? 0 : 1]); continue; }
    const along = q.hor ? q.ax : q.ay, across = q.hor ? q.ay : q.ax;
    let v = 0.52 + tones[q.id] + (o.grain ? Math.sin(along * 0.5 + across * 2.3 + q.id) * 0.06 : 0) + (fine[y * S + x] - 0.5) * 0.14;
    if (ql.id !== q.id || qu.id !== q.id) v += 0.16;
    const rp = ramps ? ramps[q.id] : ramp;
    t.px(x, y, rp[Math.max(0, Math.min(rp.length - 1, Math.round(clamp(v) * (rp.length - 1) + dith(x, y) * 0.35)))]);
  }
}
P.brick_pavers = (t) => {
  herringbone(t, R('#6a3426', '#7c3e2e', '#8e4a38', '#9e5642', '#ac624e', '#ba705a', '#c67e68'), R('#7a7264', '#968e7e'), 4,
    { tone: 0.3, variants: [{ p: 4 }, { p: 2, h: -8, v: 0.85 }, { p: 1, h: 10, v: 1.08, s: 0.9 }] });
  return t;
};
P.solar_panel = (t) => { // photovoltaic cells: deep blue, fine busbars, white backsheet in the gaps, sky reflected across the glass
  const r = t.r;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const cx = x & 7, cy = y & 7, gap = cx === 7 || cy === 7;
    if (gap) { t.px(x, y, C('#c4ccd8')); continue; }
    const g = clamp(0.4 + ((x + y) / (2 * S)) * -0.3 + Math.max(0, 1 - Math.abs(x - y + 4) / 6) * 0.45);
    let c = mixc(C('#15244c'), C('#36508e'), g);
    if (cx === 2 || cx === 5) c = mixc(c, C('#8a9ab8'), 0.45);
    if ((cx === 0 || cx === 6) && (cy === 0 || cy === 6)) c = mul(c, 0.8);
    t.px(x, y, c);
  }
  for (let k = 0; k < S; k++) { t.px(k, 0, C('#d8dde4')); t.px(0, k, C('#d8dde4')); t.px(k, W, C('#7a828e')); t.px(W, k, C('#7a828e')); }
  return t;
};
P.solar_side = (t) => { const ramp = metal(t, '#b4bac2', { bevel: 0, contrast: 0.5, scratches: 0 }); for (let x = 0; x < S; x++) { t.px(x, 3, ramp[1]); t.px(x, 4, ramp[7]); t.px(x, 0, C('#2a3a64')); t.px(x, 1, C('#1e2c52')); } return t; };
P.glass_railing = (t) => { // clear glass held in a base channel, a steel handrail along the top, clamps at the posts
  t.clearAll();
  const steel = R('#5e646c', '#7a8088', '#9aa0a8', '#bcc2c8', '#dde2e6', '#f4f6f8');
  for (let y = 0; y <= 3; y++) for (let x = 0; x < S; x++) t.px(x, y, steel[[5, 4, 2, 0][y]]);
  for (let y = 27; y <= 31; y++) for (let x = 0; x < S; x++) t.px(x, y, steel[[4, 2, 2, 1, 0][y - 27]]);
  for (let y = 4; y <= 26; y++) for (let x = 0; x < S; x++) t.px(x, y, mixc(C('#b8d8e0'), WHITE, clamp((x + y) / 60)), 40);
  for (const [x, y] of [[6, 16], [7, 15], [8, 14], [9, 13], [10, 12], [11, 11], [12, 10], [9, 16], [10, 15], [11, 14], [22, 24], [23, 23], [24, 22], [25, 21]]) t.px(x, y, C('#f2fafc'), 200);
  for (const cy of [7, 22]) for (const cx of [1, 29]) { t.rect(cx, cy, cx + 1, cy + 2, steel[3]); t.px(cx, cy, steel[5]); t.px(cx + 1, cy + 2, steel[0]); }
  return t;
};
// -- ornate rugs: a woven ground with its abrash, a lobed medallion in the middle, quarter medallions at the corners
// (whole where four rugs meet), a vine lattice between them and rosettes on the edges, every motif outlined
const RUGS = {
  persian: { field: '#8a2222', med: '#1f2c58', inner: '#e6d6ae', heart: '#b8862e', vine: '#e6d6ae', rose: '#c89a3a' },
  azure: { field: '#27467e', med: '#e4d8bc', inner: '#9c2e2e', heart: '#d0a040', vine: '#d8cba8', rose: '#e4d8bc' },
  jade: { field: '#2c6650', med: '#e4d4ac', inner: '#a84838', heart: '#d6a848', vine: '#d8c89e', rose: '#e4d4ac' },
};
P.rug = (t, p) => {
  const pal = RUGS[p] || RUGS.persian, r = t.r;
  const field = rampOf(pal.field, 5, 0.6), ab = fbm(r, 1, 2, 0.5, 0.5, 3);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) t.px(x, y, field[Math.max(0, Math.min(4, Math.round(2 + (ab[y * S + x] - 0.5) * 1.6 + ((x + y) % 2 ? 0.3 : -0.3))))]);
  const lobed = (cx, cy, r0, amp, lobes, ph = 0) => { const sh = shape(); for (let y = -16; y < 16; y++) for (let x = -16; x < 16; x++) { const a = Math.atan2(y + 0.5, x + 0.5), d = Math.hypot(x + 0.5, y + 0.5); if (d < r0 + amp * Math.cos(a * lobes + ph)) sh.pw(cx + x, cy + y); } return sh; };
  const paint = (sh, c, outline = true) => { if (outline) { const o = new Shape(); for (let k = 0; k < N; k++) if (sh.m[k]) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) o.pw((k & W) + dx, (k >> 5) + dy); for (let k = 0; k < N; k++) if (o.m[k] && !sh.m[k]) t.px(k & W, k >> 5, mul(field[0], 0.75)); } for (let k = 0; k < N; k++) if (sh.m[k]) t.px(k & W, k >> 5, c(k & W, k >> 5)); };
  const shade = (hex) => { const rp = rampOf(hex, 4, 0.5); return (x, y) => rp[1 + ((x + y) % 2)]; };
  // the vine lattice: a dotted diamond through the edge midpoints
  for (let k = 0; k < 64; k++) { const s = k / 64, pts = [[16 * s, 16 - 16 * s], [16 + 16 * s, 16 * s], [32 - 16 * s, 16 + 16 * s], [16 - 16 * s, 32 - 16 * s]]; for (const [x, y] of pts) if (k % 3) t.pw(x, y, C(pal.vine)); }
  for (const [cx, cy, big] of [[16, 16, 1], [0, 0, 0.75]]) {
    paint(lobed(cx, cy, 7.5 * big, 1.6 * big, 8), shade(pal.med));
    paint(lobed(cx, cy, 4.6 * big, 1.1 * big, 8, Math.PI / 8), shade(pal.inner));
    paint(lobed(cx, cy, 2.2 * big, 0.6, 4), shade(pal.heart), false);
  }
  for (const [cx, cy] of [[16, 0], [0, 16]]) { const sh = shape(); for (let k = 0; k < 4; k++) { const a = (k / 4) * Math.PI * 2 + 0.785; sh.discw(cx + Math.cos(a) * 1.8, cy + Math.sin(a) * 1.8, 1.3); } paint(sh, shade(pal.rose)); t.pw(cx, cy, C(pal.heart)); }
  return t;
};
// -- shops and homes
P.chandelier = (t) => { // brass and crystal: a stem from the chain, curving arms with candles, crystal drops (glows all over)
  t.clearAll();
  chainLinks(t, 0, 9);
  const b = BRASS, crys = R('#9ad8e8', '#c8f0fa', '#ffffff');
  t.rect(13, 10, 18, 11, b[4]); t.hline(13, 18, 10, b[6]); t.hline(12, 19, 12, b[2]);
  for (let y = 12; y <= 27; y++) { t.px(15, y, b[5]); t.px(16, y, b[2]); }
  t.disc(15.5, 18, 1.9, b[4]); t.px(15, 17, b[6]);
  for (const s of [-1, 1]) { // the arms sweep out and up to the candle cups at the box's edges
    for (let k = 0; k <= 7; k++) { const x = 15.5 + s * (k + 0.5), y = 22 - Math.sin((k / 7) * Math.PI * 0.9) * 4 - k * 0.15; t.px(x, y, b[k < 4 ? 4 : 3]); t.px(x, y + 1, b[1]); }
    const cx = s < 0 ? 9 : 21;
    t.rect(cx, 16, cx + 2, 17, b[4]); t.hline(cx, cx + 2, 16, b[6]);
    t.rect(cx + 1, 13, cx + 1, 15, C('#f2ead8')); t.px(cx + 1, 13, C('#fffaf0'));
    t.px(cx + 1, 11, C('#ffe890')); t.px(cx + 1, 12, C('#ffb040')); t.px(cx + 1, 10, C('#fff8d8'));
    for (const dx of [2, 4]) { const x = 15.5 + s * dx; t.px(x, 24, crys[1]); t.px(x, 25, crys[2]); t.px(x, 26, crys[0]); }
  }
  for (const x of [12, 19]) { t.px(x, 23, crys[2]); t.px(x, 24, crys[0]); }
  t.px(15, 28, crys[2]); t.px(16, 28, crys[1]); t.px(15, 29, crys[1]); t.px(16, 29, crys[0]);
  return t;
};
P.display_case_top = (t) => { // looking down through the glass: jewellery on velvet, a brass-edged frame
  const frame = WOODR('#4a2e1a'), velvet = rampOf('#5a1424', 5, 0.6);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) t.px(x, y, velvet[Math.max(0, Math.min(4, Math.round(2 + ((x + y) % 2 ? 0.25 : -0.25) + dith(x, y) * 0.3)))]);
  for (let k = 0; k < 18; k++) { const a = Math.PI * 0.15 + (k / 17) * Math.PI * 0.7, x = 12 + Math.cos(a) * 7, y = 9 + Math.sin(a) * 6; t.px(x, y, k % 2 ? BRASS[5] : BRASS[3]); } // a necklace
  t.disc(12, 15.5, 1.3, C('#2a8a4a')); t.px(11, 15, C('#a0f0c0'));
  for (const [x, y, c] of [[22, 8, '#c82838'], [25, 12, '#2848c8'], [21, 21, '#e8e8f0']]) { t.ring(x, y, 1.6, BRASS[4], 0.5); t.px(x, y - 1, C(c)); t.px(x - 1, y - 2, WHITE); }
  t.disc(10, 23, 2.6, BRASS[3]); t.disc(10, 23, 1.8, C('#f2ead4')); t.px(10, 22, C('#2a2a2a')); t.px(11, 23, C('#2a2a2a')); t.line(12, 21, 16, 18, BRASS[4]);
  for (let k = 0; k < 14; k++) { t.over(4 + k, 18 - k, WHITE, 0.3); t.over(6 + k, 18 - k, WHITE, 0.15); }
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (Math.min(x, y, W - x, W - y) < 3) t.px(x, y, frame[Math.min(x, y) === 0 ? 6 : Math.min(W - x, W - y) === 0 ? 0 : 3]);
  t.inset(3, 3, W - 3, W - 3, 0.7, 1.15);
  for (let k = 3; k < S - 3; k++) { t.px(k, 2, BRASS[4]); t.px(2, k, BRASS[4]); }
  return t;
};
P.display_case_side = (t) => { // a panelled wooden base, a brass rail, and glass above showing what is inside
  const frame = WOODR('#4a2e1a');
  planks(t, frame, { ph: 8, vertical: true, knots: 0.1 });
  fieldPanel(t, 3, 21, 28, 29);
  const back = rampOf('#5a1424', 5, 0.5);
  for (let y = 3; y <= 17; y++) for (let x = 3; x <= 28; x++) t.px(x, y, back[Math.max(0, Math.min(4, Math.round(1.8 + (y - 3) / 14 + ((x + y) % 2 ? 0.2 : -0.2))))]);
  const vase = shape(); vase.ellipse(10, 13, 3, 3.5); vase.rect(9, 7, 10, 10); vase.rect(8, 7, 11, 7);
  t.shadowShape(vase, 0.7); t.fillShape(vase, (x, y) => mixc(C('#3a6ab0'), C('#a8c8ec'), clamp((12 - x + 13 - y) / 8))); t.rimShape(vase, 1.1, 0.8);
  const box = shape(); box.rect(17, 12, 24, 17);
  t.shadowShape(box, 0.7); t.fillShape(box, BRASS[3]); t.rimShape(box, 1.2, 0.7); t.hline(17, 24, 14, BRASS[1]);
  for (let k = 0; k < 12; k++) { t.over(5 + k, 16 - k, WHITE, 0.25); t.over(8 + k, 16 - k, WHITE, 0.12); }
  for (let x = 0; x < S; x++) { t.px(x, 18, BRASS[5]); t.px(x, 19, BRASS[2]); t.px(x, 20, frame[1]); }
  t.hline(0, W, 2, frame[1]); t.vline(2, 3, 17, frame[1]); t.vline(29, 3, 17, frame[5]);
  return t;
};
const GOODS = [['jar', '#c84a2a'], ['jar', '#e8b030'], ['jar', '#6a9a3a'], ['box', '#a8743e'], ['box', '#3a6aa8'], ['bottle', '#2a6a3a'], ['bottle', '#7a2a2a'], ['sack', '#c8b48a'], ['tin', '#c82838'], ['tin', '#d8d0c0']];
function good(t, kind, hex, x0, yb) { // one item standing on a shelf whose surface is row yb; returns its width
  const c = C(hex), rp = rampOf(c, 5, 0.8), sh = shape();
  let w = 4;
  if (kind === 'jar') { w = 5; sh.rect(x0, yb - 6, x0 + 4, yb); sh.rect(x0 + 1, yb - 7, x0 + 3, yb - 7); }
  else if (kind === 'box') { w = 6; sh.rect(x0, yb - 5, x0 + 5, yb); }
  else if (kind === 'bottle') { w = 3; sh.rect(x0, yb - 5, x0 + 2, yb); sh.rect(x0 + 1, yb - 8, x0 + 1, yb - 6); }
  else if (kind === 'sack') { w = 6; sh.ellipse(x0 + 3, yb - 2.5, 3, 3); sh.rect(x0 + 2, yb - 7, x0 + 3, yb - 5); }
  else { w = 4; sh.rect(x0, yb - 4, x0 + 3, yb); }
  t.shadowShape(sh, 0.6);
  if (kind === 'jar') t.fillShape(sh, (x, y) => (y <= yb - 6 ? C('#c8c0b0') : mixc(rp[2], rp[4], x === x0 + 1 ? 0.6 : 0)));
  else t.fillShape(sh, (x, y) => rp[Math.max(0, Math.min(4, Math.round(2.6 - (x - x0) / w * 1.6)))]);
  t.rimShape(sh, 1.2, 0.72);
  if (kind === 'box' || kind === 'tin') t.hline(x0 + 1, x0 + w - 2, yb - 2, mixc(c, WHITE, 0.6));
  return w;
}
P.goods_shelf = (t) => { // shop shelving: dark wood, three shelves of jars, boxes, bottles, tins and sacks
  const r = t.r, wood = WOODR('#5a3a22');
  t.fill(C('#24170e'));
  for (let y = 0; y < S; y++) for (let x = 2; x <= 29; x++) t.px(x, y, mixc(C('#1a100a'), C('#3a2818'), ((y % 10) / 10) * 0.6 + 0.2));
  for (const yb of [9, 19, 29]) {
    let x = 3;
    while (x < 28) { const g = GOODS[r.int(0, GOODS.length - 1)]; const w = good(t, g[0], g[1], x, yb); x += w + (r() < 0.3 ? 1 : 0); if (x > 23) break; }
    for (let x2 = 0; x2 < S; x2++) { t.px(x2, yb + 1, wood[5]); t.px(x2, yb + 2, wood[2]); }
  }
  for (const [x0, x1] of [[0, 1], [30, 31]]) for (let x = x0; x <= x1; x++) for (let y = 0; y < S; y++) t.px(x, y, wood[x === x0 ? 4 : 1]);
  return t;
};
function crateRim(t) {
  const fr = WOODR('#a37c4a');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const e = Math.min(x, y, W - x, W - y);
    if (e < 3) t.px(x, y, fr[e === 0 ? (x === 0 || y === 0 ? 6 : 1) : e === 1 ? 4 : 3]);
  }
  t.inset(3, 3, W - 3, W - 3, 0.62, 1.15);
}
P.bread_crate_top = (t) => { // loaves on straw in a crate: golden crusts, slashed tops, a dusting of flour
  const r = t.r, straw = R('#8a6a24', '#a8862e', '#c4a23e', '#dcbc56');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) t.px(x, y, straw[(x * 3 + y * 5 + ((x * y) % 3)) % 4]);
  const crust = R('#6a3a14', '#8a4e1c', '#a86626', '#c48034', '#d89c48', '#ecbc6c');
  const loaf = (cx, cy, rx, ry, ang) => {
    const sh = shape(), ca = Math.cos(ang), sa = Math.sin(ang);
    for (let y = -8; y <= 8; y++) for (let x = -8; x <= 8; x++) { const u = x * ca + y * sa, v = -x * sa + y * ca; if ((u / rx) ** 2 + (v / ry) ** 2 <= 1) sh.px(cx + x, cy + y); }
    t.shadowShape(sh, 0.55, 1, 1);
    t.fillShape(sh, (x, y) => { const u = (x - cx) * ca + (y - cy) * sa, v = -(x - cx) * sa + (y - cy) * ca; const d = (u / rx) ** 2 + (v / ry) ** 2; return crust[Math.max(0, Math.min(5, Math.round(3.4 + (1 - d) * 1.4 - (x - cx + y - cy) * 0.12)))]; });
    for (let k = -1; k <= 1; k++) for (let q = -1; q <= 1; q++) { const u = k * rx * 0.5 + q * 0.9, v = q * ry * 0.5; t.px(cx + u * ca - v * sa, cy + u * sa + v * ca, crust[5]); t.px(cx + (u + 0.9) * ca - (v + 0.9) * sa, cy + (u + 0.9) * sa + (v + 0.9) * ca, crust[2]); }
    t.rimShape(sh, 1.1, 0.78);
  };
  loaf(11, 9, 7.5, 3.2, 0.35); loaf(22, 13, 7, 3.2, -0.7); loaf(12, 21, 8, 3.2, -0.15); loaf(24, 24, 4, 3.6, 0);
  for (const [x, y] of scatter(r, 9)) if (x > 3 && x < 28 && y > 3 && y < 28) t.over(x, y, C('#f4ecdc'), 0.55);
  crateRim(t);
  return t;
};
P.produce_crate_top = (t) => { // apples heaped in one half of a crate, heads of greens in the other
  const r = t.r;
  t.fill(C('#2e2014'));
  const leaf = rampOf('#4c8a2e', 6, 1);
  for (const [cx, cy] of [[22, 9], [24, 22], [16, 16]]) for (let k = 0; k < 9; k++) { const a = (k / 9) * Math.PI * 2; drawLeaf(t, cx + Math.cos(a) * 3, cy + Math.sin(a) * 3, a, 'big', leaf, 0.35 + (k % 3) * 0.15, {}); }
  const apples = [[7, 7], [12, 6], [9, 12], [6, 17], [12, 18], [8, 23], [13, 25], [17, 8], [16, 24]];
  for (const [x, y] of apples) {
    const red = r() < 0.75, rp = red ? R('#5a0e10', '#8a1a18', '#b02a20', '#cc4030', '#e8704c') : R('#3a5a10', '#5a7e1a', '#7a9e2a', '#9ab83e', '#c4d870');
    const sh = shape(); sh.disc(x, y, 2.6);
    t.shadowShape(sh, 0.5, 1, 1);
    t.fillShape(sh, (px, py) => rp[Math.max(0, Math.min(4, Math.round(2.6 + (x - px) * 0.35 + (y - py) * 0.35)))]);
    t.px(x - 1, y - 1, mixc(rp[4], WHITE, 0.5)); t.px(x, y - 2, C('#4a3018'));
  }
  crateRim(t);
  return t;
};
P.fridge_side = (t) => { // white enamel, softly curved at its edges
  const f = fbm(t.r, 2, 2), v = new Float32Array(N), ramp = R('#9ea4aa', '#b6bcc2', '#cacfd4', '#dadee2', '#e6e9ec', '#f0f2f4', '#f8f9fa');
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) v[y * S + x] = 0.72 + (f[y * S + x] - 0.5) * 0.06 - (x / S) * 0.14 + Math.max(0, 1 - Math.abs(x - 6) / 4) * 0.1;
  t.mapc(v, ramp, 0.3);
  t.bevel(0, 0, W, W, 1.04, 0.82);
  return t;
};
P.fridge_front = (t) => { // two doors (freezer above), chrome handles down their right edges, a little badge
  P.fridge_side(t);
  for (let x = 0; x < S; x++) { t.px(x, 10, C('#5a6066')); t.px(x, 11, C('#8a9096')); t.px(x, 12, C('#f6f8fa')); }
  for (const [y0, y1] of [[2, 8], [14, 27]]) { for (let y = y0; y <= y1; y++) { t.px(27, y, C('#f4f6f8')); t.px(28, y, C('#a8b0b8')); t.px(29, y, C('#6a7078')); } t.px(27, y0, WHITE); }
  t.rect(5, 15, 9, 16, C('#b8c0c8')); t.hline(5, 9, 15, C('#e8ecf0'));
  for (let k = 0; k < 10; k++) t.over(3 + k, 26 - k * 2, WHITE, 0.25);
  return t;
};
P.screen_back = (t) => { // a matte dark casing: vent slots, the mount plate's screws
  metal(t, '#2a2d33', { bevel: 1, contrast: 0.5, scratches: 0, brush: 0.12 });
  for (let y = 5; y <= 9; y += 2) for (let x = 6; x <= 25; x++) { t.px(x, y, C('#14161a')); t.px(x, y + 1, C('#3a3e46')); }
  t.rect(10, 14, 21, 25, C('#24272c')); t.inset(10, 14, 21, 25, 0.8, 1.15);
  for (const [x, y] of [[12, 16], [19, 16], [12, 23], [19, 23]]) { t.px(x, y, C('#5a5e66')); t.px(x + 1, y + 1, C('#121418')); }
  return t;
};
P.big_screen = (t) => { // a glowing screen in a thin bezel: a dusk skyline, a headline bar
  const r = t.r;
  for (let y = 2; y <= 29; y++) for (let x = 2; x <= 29; x++) {
    const g = (y - 2) / 27;
    t.px(x, y, g < 0.55 ? mixc(C('#1e3a8a'), C('#c85a8a'), g / 0.55) : mixc(C('#f09a5a'), C('#ffd88a'), (g - 0.55) / 0.45));
  }
  t.disc(22, 17, 3, C('#fff0c0'));
  let x = 2;
  while (x <= 29) { const w = r.int(2, 4), h = r.int(5, 13); for (let y = 23 - h; y <= 23; y++) for (let xx = x; xx < x + w && xx <= 29; xx++) t.px(xx, y, mixc(C('#1a1a3a'), C('#2a2a50'), (xx - x) / w)); for (let y = 24 - h; y < 23; y += 2) if (r() < 0.6) t.px(x + 1, y, C('#ffe8a0')); x += w + (r() < 0.3 ? 1 : 0); }
  for (let y = 24; y <= 29; y++) for (let xx = 2; xx <= 29; xx++) t.px(xx, y, y === 24 ? C('#ff4a4a') : C('#1a2a5a'));
  for (let xx = 4; xx < 24; xx++) if ((xx * 7) % 5) t.px(xx, 26, C('#e8f0ff'));
  for (let xx = 4; xx < 16; xx++) if ((xx * 3) % 4) t.px(xx, 28, C('#8aa0d0'));
  t.rect(25, 26, 28, 28, C('#ffd040'));
  for (let k = 0; k < S; k++) { for (const e of [0, 1, 30, 31]) { t.px(k, e, C('#141518')); t.px(e, k, C('#141518')); } }
  t.hline(1, 30, 0, C('#3a3c42')); t.vline(0, 1, 30, C('#2e3036'));
  return t;
};
P.server_rack = (t) => { // racked units: vent strips, drive bays, status lights; the rails with their holes at the sides
  const r = t.r;
  t.fill(C('#16181c'));
  for (let u = 0; u < 8; u++) {
    const y0 = u * 4;
    for (let y = y0; y < y0 + 4; y++) for (let x = 3; x <= 28; x++) t.px(x, y, y === y0 ? C('#3a3e46') : y === y0 + 3 ? C('#0c0d10') : C('#24272d'));
    const kind = (u * 5 + r.int(0, 3)) % 3;
    if (kind === 0) for (let x = 5; x < 22; x += 2) t.px(x, y0 + 1, C('#0a0b0d'));
    else if (kind === 1) for (let x = 5; x < 22; x += 4) { t.rect(x, y0 + 1, x + 2, y0 + 2, C('#30343c')); t.px(x + 2, y0 + 1, r() < 0.5 ? C('#5aff7a') : C('#2a8a3e')); }
    else { t.rect(5, y0 + 1, 21, y0 + 2, C('#1a1c20')); t.hline(6, 6 + r.int(4, 12), y0 + 1, C('#4a8ad8')); }
    for (let i = 0; i < 3; i++) t.px(23 + i * 2, y0 + 1 + (i % 2), C(r.pick(['#5aff7a', '#ffb030', '#4aa8ff', '#5aff7a', '#ff4a4a'])));
  }
  for (const [x0, x1] of [[0, 2], [29, 31]]) for (let y = 0; y < S; y++) for (let x = x0; x <= x1; x++) t.px(x, y, (y % 4 === 1 && x === x0 + 1) ? C('#0a0a0c') : C(x === x0 ? '#5a5e66' : '#3a3e46'));
  return t;
};
P.lab_top = (t) => { // a pale resin worktop with a raised lip: a flask, a rack of tubes, notes
  const f = fbm(t.r, 3, 2), v = new Float32Array(N), ramp = R('#9aa2a8', '#b0b8be', '#c4cbd0', '#d4dade', '#e2e7ea', '#eef1f3');
  for (let k = 0; k < N; k++) v[k] = 0.6 + (f[k] - 0.5) * 0.12;
  t.mapc(v, ramp, 0.35);
  t.bevel(0, 0, W, W, 1.08, 0.8); t.bevel(1, 1, W - 1, W - 1, 0.92, 1.05);
  const flask = shape(); flask.disc(9, 10, 4.2);
  t.shadowShape(flask, 0.7, 2, 2); t.fillShape(flask, (x, y) => mixc(C('#3ac0a0'), C('#c8fff0'), clamp((9 - x + 10 - y) / 8 + 0.3))); t.ring(9, 10, 4.2, C('#e8f4f8'), 0.5); t.disc(9, 10, 1.4, C('#f0faff'));
  t.rect(16, 6, 27, 9, C('#d8dde2')); t.bevel(16, 6, 27, 9, 1.1, 0.75);
  for (const [i, c] of [[0, '#e04a4a'], [1, '#4a8ae0'], [2, '#e0c040'], [3, '#5ac060']]) t.disc(18 + i * 3, 7.5, 1, C(c));
  const pad = shape(); pad.rect(17, 17, 27, 27);
  t.shadowShape(pad, 0.75); t.fillShape(pad, C('#f6f4ec')); for (let y = 19; y < 26; y += 2) t.hline(18, 25, y, C('#8a96b4'));
  return t;
};
P.lab_side = (t) => { // white cabinet doors with recessed pulls, a dark kickplate, the worktop's edge
  P.fridge_side(t);
  for (let x = 0; x < S; x++) { t.px(x, 0, C('#eef1f3')); t.px(x, 1, C('#b0b8be')); t.px(x, 2, C('#7a8288')); t.px(x, 28, C('#4a4e54')); t.px(x, 29, C('#2a2e34')); t.px(x, 30, C('#2a2e34')); t.px(x, 31, C('#1a1d22')); }
  t.vline(15, 3, 27, C('#9aa2a8')); t.vline(16, 3, 27, C('#f6f8fa'));
  for (const x of [11, 19]) { t.rect(x, 6, x + 1, 13, C('#8a9298')); t.vline(x, 6, 13, C('#5a6268')); }
  return t;
};
const CEDAR = R('#3a3028', '#4c3e32', '#5e4e3e', '#70604c', '#82715a', '#948468', '#a69678');
P.tank_side = (t) => { // a rooftop water tank: weathered cedar staves bound by iron hoops, damp streaks
  const r = t.r, f = fbm(r, 2, 3, 0.5, 0.5, 3);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const st = x % 5, v = 0.45 + Math.sin(((st + 0.5) / 5) * Math.PI) * 0.15 + (f[y * S + x] - 0.5) * 0.25 + Math.sin(y * 0.9 + x * 3) * 0.04 - (st === 0 ? 0.3 : 0);
    t.px(x, y, CEDAR[Math.max(0, Math.min(6, Math.round(clamp(v) * 6 + dith(x, y) * 0.35)))]);
  }
  streaks(t, C('#2a2620'), 8, 14, 0.3);
  for (const y0 of [5, 16, 27]) { for (let x = 0; x < S; x++) { t.px(x, y0, IRON[4]); t.px(x, y0 + 1, IRON[2]); t.mul(x, y0 + 2, 0.75); } t.rect(13, y0 - 1, 15, y0 + 2, IRON[3]); t.px(13, y0 - 1, IRON[6]); for (let i = 1; i < 4; i++) t.over(14, y0 + 2 + i, RUST[3], 0.4); }
  return t;
};
P.tank_top = (t) => { // the conical lid seen from above: boards running to a capped peak, the staves' rim at the corners
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const dx = x + 0.5 - 16, dy = y + 0.5 - 16, d = Math.hypot(dx, dy), a = Math.atan2(dy, dx);
    if (d > 14.5) { t.px(x, y, CEDAR[((x >> 2) + (y >> 2)) % 2 ? 1 : 2]); continue; }
    const fa = ((a + Math.PI) / (Math.PI * 2)) * 24, board = Math.floor(fa);
    const v = 0.48 + ((-dx - dy) / Math.max(1, d)) * 0.26 + (board % 3) * 0.05 + (fa % 1 < 0.14 ? -0.28 : 0) - (d > 13.5 ? 0.2 : 0);
    t.px(x, y, CEDAR[Math.max(0, Math.min(6, Math.round(clamp(v) * 6 + dith(x, y) * 0.3)))]);
  }
  t.ring(16, 16, 14.6, IRON[3], 0.6);
  const hatch = shape(); hatch.rect(19, 9, 24, 13);
  t.shadowShape(hatch, 0.6); t.fillShape(hatch, CEDAR[5]); t.rimShape(hatch, 1.2, 0.7); t.px(21, 11, IRON[5]);
  t.disc(16, 16, 2.6, IRON[3]); t.disc(15.5, 15.5, 1.3, IRON[5]);
  return t;
};
P.rail_top = (t) => { // the monorail beam's top: a steel guide rail down the middle, worn running tracks either side
  const f = fbm(t.r, 3, 2), v = new Float32Array(N), ramp = R('#6e7076', '#7e8086', '#8e9096', '#9ea0a5', '#aeb0b4', '#bcbec2');
  for (let k = 0; k < N; k++) v[k] = 0.55 + (f[k] - 0.5) * 0.25;
  t.mapc(v, ramp, 0.4);
  for (let y = 0; y < S; y++) {
    for (const x0 of [5, 21]) for (let x = x0; x < x0 + 6; x++) t.px(x, y, mixc(C('#3a3c40'), C('#55585e'), ((x - x0 + y) % 3) / 3));
    for (let x = 13; x <= 18; x++) t.px(x, y, STEEL[[1, 6, 7, 6, 4, 1][x - 13]]);
  }
  for (let x = 0; x < S; x++) { t.px(x, 0, ramp[0]); t.px(x, 1, ramp[5]); }
  return t;
};
P.rail_side = (t) => { // the beam's side: smooth precast concrete, a coloured line, the overhang of the running surface
  const f = fbm(t.r, 3, 2), v = new Float32Array(N), ramp = R('#8a8c90', '#9a9ca0', '#aaacb0', '#b8babe', '#c6c8cc', '#d2d4d8');
  for (let k = 0; k < N; k++) v[k] = 0.55 + (f[k] - 0.5) * 0.2;
  t.mapc(v, ramp, 0.4);
  for (let x = 0; x < S; x++) { t.px(x, 0, ramp[5]); t.px(x, 1, ramp[4]); t.px(x, 2, ramp[1]); t.mul(x, 3, 0.7); t.px(x, 8, C('#2a7ac8')); t.px(x, 9, C('#1a5a9a')); t.px(x, 22, ramp[1]); t.px(x, 23, ramp[5]); }
  for (const x of [6, 22]) { t.rect(x, 13, x + 3, 17, ramp[2]); t.bevel(x, 13, x + 3, 17, 1.2, 0.7); t.px(x + 1, 15, STEEL[6]); }
  return t;
};
P.clock_face = (t) => { // a civic clock: a gilt ring, a cream dial with its hour marks, ornate hands, set in dressed stone
  P.limestone_bricks(t);
  const dial = shape(); dial.disc(16, 16, 14);
  t.shadowShape(dial, 0.6, 1, 1);
  t.fillShape(dial, (x, y) => GOLD[Math.max(1, Math.min(6, Math.round(4 - (x - 16) * 0.12 - (y - 16) * 0.12 + dith(x, y) * 0.5)))]);
  t.disc(16, 16, 12.4, C('#3a3020'));
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 16); if (d < 11.8) t.px(x, y, mixc(C('#fbf6e6'), C('#e2d8bc'), clamp(d / 12 * 0.6 + (x + y - 32) / 60))); }
  for (let k = 0; k < 12; k++) {
    const a = (k / 12) * Math.PI * 2 - Math.PI / 2, major = k % 3 === 0;
    for (let s = major ? 8 : 9; s <= 10.6; s += 0.5) t.px(16 + Math.cos(a) * s - 0.5, 16 + Math.sin(a) * s - 0.5, C('#1e1a16'));
    if (major) t.px(16 + Math.cos(a) * 7.2 - 0.5, 16 + Math.sin(a) * 7.2 - 0.5, C('#8a6a2a'));
  }
  const hand = (a, len, w) => { for (let s = -1.5; s <= len; s += 0.4) { const x = 16 + Math.cos(a) * s - 0.5, y = 16 + Math.sin(a) * s - 0.5; t.px(x, y, C('#141210')); if (w && s > len * 0.45 && s < len * 0.7) { t.px(x + Math.sin(a), y - Math.cos(a), C('#141210')); t.px(x - Math.sin(a), y + Math.cos(a), C('#141210')); } } };
  hand(-Math.PI / 2 - Math.PI / 6 * 2, 6, true); hand(-Math.PI / 2 + Math.PI / 6 * 2, 9.5, false);
  t.disc(16, 16, 1.4, GOLD[4]); t.px(15, 15, GOLD[6]);
  return t;
};
P.bell = (t) => { // a bronze bell under its wooden yoke: shoulder, waist, flared lip, the clapper below (cut out round it)
  t.clearAll();
  chainLinks(t, 0, 8);
  const wood = WOODR('#4a2e1a');
  t.rect(11, 9, 20, 11, wood[3]); t.hline(11, 20, 9, wood[5]); t.hline(11, 20, 11, wood[1]); t.px(12, 10, IRON[5]); t.px(19, 10, IRON[5]);
  const bronze = R('#3e2410', '#5c3818', '#7c5022', '#9c6a2e', '#ba863c', '#d6a452', '#ecc674', '#fff0b0');
  for (let y = 12; y <= 27; y++) {
    const f = (y - 12) / 15, half = 2.6 + f * f * 4.2 + (y >= 25 ? (y - 24) * 0.6 : 0) + Math.sin(f * Math.PI) * 0.6;
    for (let x = Math.ceil(15.5 - half - 0.5); x <= Math.floor(15.5 + half + 0.5); x++) {
      const u = (x - 15.5) / half;
      if (Math.abs(u) > 1.05) continue;
      let v = 0.5 - u * 0.32 + (Math.abs(u + 0.38) < 0.16 ? 0.35 : 0) - f * 0.06;
      if (y === 15 || y === 24) v += 0.18;
      if (y === 16 || y === 25) v -= 0.12;
      if (y === 27) v -= 0.25;
      t.px(x, y, bronze[Math.max(0, Math.min(7, Math.round(clamp(v) * 7 + dith(x, y) * 0.3)))]);
    }
  }
  t.rect(15, 28, 16, 29, IRON[3]); t.px(15, 28, IRON[5]); t.disc(15.5, 30, 1.2, IRON[2]);
  return t;
};
P.flower_box_top = (t) => { // a box of blooms: leaves, then flowers of several colours, each lit on its upper left
  const r = t.r;
  soil(t, R('#24180e', '#2e1f13', '#392718', '#44301e', '#503a25'), { pebbles: 0 });
  const lr = rampOf('#3a7a2a', 6, 1);
  for (const [x, y, s] of scatter(r, 26, 1)) drawLeaf(t, x, y, s * 6.28, 'round', lr, 0.3 + s * 0.4, {});
  const blooms = [R('#8a1020', '#c02a38', '#e85a68', '#ff9aa4'), R('#a0602a', '#e0a02a', '#f8cc4a', '#fff0a0'), R('#6a3a9a', '#9a5ac8', '#c08ae8', '#e4c8ff'), R('#b8b0b0', '#dcd6d6', '#f4f0f0', '#ffffff'), R('#a02a6a', '#d04a98', '#f07ac0', '#ffb8e0')];
  for (const [x, y, s] of scatter(r, 14, 1)) {
    const rp = blooms[Math.floor(s * 23) % blooms.length];
    for (const [dx, dy, i] of [[0, -1, 3], [-1, 0, 2], [1, 0, 1], [0, 1, 1], [0, 0, 2]]) t.pw(x + dx, y + dy, rp[i]);
    t.pw(x, y, C('#f0c040')); t.over(x + 1, y + 2, BLACK, 0.4);
  }
  return t;
};
P.flower_box_side = (t) => { // a dark wooden planter with ivy and blossoms trailing over its top edge
  const wood = WOODR('#4a3020');
  planks(t, wood, { ph: 8, knots: 0.2 });
  for (const x0 of [0, 29]) { t.rect(x0, 0, x0 + 2, W, IRON[3]); t.bevel(x0, 0, x0 + 2, W, 1.3, 0.6); rivet(t, x0 + 1, 6, IRON); rivet(t, x0 + 1, 24, IRON); }
  const lr = rampOf('#3a7a2a', 6, 1);
  for (let x = 1; x < S; x += 2) { const len = 2 + ((x * 7) % 5) + (x % 6 === 1 ? 4 : 0); for (let y = 0; y < len; y++) t.px(x, y, lr[1 + ((y + x) % 2)]); drawLeaf(t, x, len, 1.6, 'round', lr, 0.4 + ((x * 3) % 4) * 0.12, {}); }
  for (const [x, c] of [[6, '#e85a68'], [17, '#f8cc4a'], [25, '#c08ae8']]) { t.px(x, 1, C(c)); t.px(x + 1, 1, mul(C(c), 0.8)); t.px(x, 2, mul(C(c), 0.75)); t.px(x, 1, mixc(C(c), WHITE, 0.4)); }
  return t;
};
// a shop awning: canvas in stripes of its colour and white, darkening as it slopes away, a hemmed scalloped edge
P.awning = (t, p) => {
  const c = colorParam(p, '#b02c28'), r = t.r;
  const col = rampOf(c, 6, 0.6), white = R('#a8a49c', '#c4c0b8', '#d8d4cc', '#e8e4dc', '#f4f1ea', '#fbf9f4');
  const f = fbm(r, 2, 2, 0.5, 0.5, 2);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const stripe = (x >> 2) % 2 === 0, rp = stripe ? col : white;
    const v = 0.72 - (y / S) * 0.32 + (f[y * S + x] - 0.5) * 0.12 + ((x + y) % 2 ? 0.03 : -0.03) - ((x & 3) === 3 ? 0.08 : 0);
    t.px(x, y, rp[Math.max(0, Math.min(5, Math.round(clamp(v) * 5 + dith(x, y) * 0.3)))]);
  }
  for (let x = 0; x < S; x++) { // the hem and its scallops, each scallop shading toward its point
    const stripe = (x >> 2) % 2 === 0, rp = stripe ? col : white;
    t.px(x, 25, rp[5]); t.px(x, 26, rp[3]); t.px(x, 27, rp[2]);
    const depth = 2 + Math.round(Math.sin(((x % 8) + 0.5) / 8 * Math.PI) * 2);
    for (let y = 28; y < 28 + depth && y < S; y++) t.px(x, y, rp[Math.max(0, 3 - (y - 28))]);
    for (let y = 28 + depth; y < S; y++) t.px(x, y, mul(col[0], 0.55));
  }
  return t;
};

// ================================================================================================ the Hollow
// An alien hive (docs/hollow.md; sentient/world/blocks.py HOLLOW_*): black glossy chitin, pale ribbed bone, dark
// red-purple flesh, amber resin - and lumen green, the one colour in a hive that glows. Chitin is shaded smoothly (gloss:
// glossy, not posterised) with a hard highlight along each plate; a glowing line is a soft halo round a bright core
// (hiveGlow), never a lone speck. The device anchors (hdev_*) wear their kind's sigil; the living parts of a device are
// meshes (web/js/hollow/devices.js), not textures.
const HGREEN = C('#5dff8a'), HDARK = C('#030605');
const CHITIN = R('#050706', '#0a0d0c', '#111614', '#191f1d', '#222a27', '#2f3934', '#414d47', '#5b6b61', '#899b90');       // (black with a breath of green: the hall's own light colours it)
const HBONE = R('#383027', '#534839', '#706250', '#8b7d69', '#a59782', '#bcae98', '#d2c6b0', '#e2d9c5');
const FLESH = R('#18070f', '#250b18', '#341021', '#45152b', '#561b35', '#6a2340', '#802d4c', '#9c3d5c');
const AMBER = R('#4e2004', '#6e3208', '#8e4810', '#b0621a', '#cc7e26', '#e29c38', '#f2bc58', '#fdd98e');
const LAVENDER = C('#b69cff');
// a 0..1 value through a ramp without banding (glossy surfaces)
const gloss = (ramp, v) => { const n = ramp.length - 1, f = clamp(v) * n, i = Math.min(n - 1, Math.floor(f)); return mixc(ramp[i], ramp[i + 1], f - i); };
// wrapped neighbours of a mask (a texture that tiles must not light its own edges)
const hasW = (m, x, y) => m[(y & W) * S + (x & W)] === 1;
// light a mask's shape from the upper left, wrapping round the edges: a lit rim above and left, a dark one below and right
function rimW(t, m, hi = 1.3, lo = 0.62) {
  for (let k = 0; k < N; k++) {
    if (m[k] !== 1) continue;
    const x = k & W, y = k >> 5;
    if (!hasW(m, x - 1, y) || !hasW(m, x, y - 1)) t.mul(x, y, hi);
    else if (!hasW(m, x + 1, y) || !hasW(m, x, y + 1)) t.mul(x, y, lo);
  }
}
// a glowing line: a soft green halo round the shape, its body lumen green, its heart (inside on every side) pale.
// o: c (colour), core, halo (strength), r (halo radius), hot (the whole line pale - for thin lines that must read bright)
function hiveGlow(t, sh, o = {}) {
  const c = o.c || HGREEN, core = o.core || mixc(c, WHITE, 0.62), k = o.halo ?? 0.6;
  const g = blur(Float32Array.from(sh.m), o.r ?? 2);
  for (let i = 0; i < N; i++) if (!sh.m[i] && g[i] > 0.01) t.over(i & W, i >> 5, c, clamp(g[i] * 1.8) * k);
  for (let i = 0; i < N; i++) {
    if (!sh.m[i]) continue;
    const x = i & W, y = i >> 5;
    const inner = hasW(sh.m, x - 1, y) && hasW(sh.m, x + 1, y) && hasW(sh.m, x, y - 1) && hasW(sh.m, x, y + 1);
    t.pw(x, y, inner ? core : o.hot ? mixc(c, core, 0.55) : c, o.a ?? 255);
  }
}
// a hex lattice that tiles the texture: n x n cells (n even), every other row shifted by half a cell, as Worley cells
function hexCells(n, r) {
  const pts = [];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) pts.push([((i + 0.5 + (j % 2) * 0.5) * S) / n, ((j + 0.5) * S) / n, r ? r() : 0.5]);
  return worleyPts(pts);
}
// branching lines that wander and wrap round the edges (veins, threads, roots): a Shape. o: n trunks, len, w (width),
// wiggle (turning), fork (chance a step), depth (forks of forks), x/y/a (where the first trunk starts, its heading)
function branches(r, o = {}) {
  const sh = shape();
  const walk = (x, y, a, len, w, depth) => {
    for (let s = 0; s < len; s++) {
      if (w > 1.2) sh.discw(x, y, w / 2, 1); else sh.pw(x, y, 1);
      x += Math.cos(a); y += Math.sin(a); a += (r() - 0.5) * (o.wiggle ?? 0.6);
      if (depth < (o.depth ?? 2) && r() < (o.fork ?? 0.08)) walk(x, y, a + (r() < 0.5 ? -1 : 1) * (0.55 + r() * 0.5), Math.round(len * 0.5), Math.max(1, w - 1), depth + 1);
    }
  };
  for (let i = 0; i < (o.n ?? 3); i++) walk(i === 0 && o.x !== undefined ? o.x : r() * S, i === 0 && o.y !== undefined ? o.y : r() * S, i === 0 && o.a !== undefined ? o.a : r() * Math.PI * 2, o.len ?? 26, o.w ?? 1, 0);
  return sh;
}
// the seams between chitin plates: near black, glowing a faint green where the field (0..1) runs high
const seamCol = (s) => mixc(HDARK, mul(HGREEN, 0.42), clamp((s - 0.56) * 2.4));

// Grown matter (WP-33): the hive's walls are relief first - ducts, cables, scutes, vertebrae and tendons fused side by side
// in one height field (pixels), lit once by hiveShade - so chitin, bone and flesh share their light, their depth and the
// lines they run along, and one patch flows into the next. Every tile runs in its own direction (up a wall), wraps, and
// may be drawn mirrored left to right: its edge columns match themselves.
//
// one upright strand: its middle x, width w and height h (pixels); sway (pixels) with k turns a tile; rings (a tile) as
// deep as `cut` (0..1), bowed by `bow` pixels toward its edges; flat (0..1) a flatter crown. F: { h, id, u, v } drawn into
function strand(F, e, i) {
  for (let y = 0; y < S; y++) {
    const cx = e.x + (e.sway || 0) * Math.sin((y / S) * Math.PI * 2 * (e.k || 1) + (e.ph || 0)), w = (e.w / 2) * (1 + (e.swell || 0) * Math.sin((y / S) * Math.PI * 2 * (e.kw || 1) + (e.pw || 0)));
    for (let x = Math.floor(cx - w - 1); x <= Math.ceil(cx + w + 1); x++) {
      const u = (x + 0.5 - cx) / w;
      if (u <= -1 || u >= 1) continue;
      let q = Math.sqrt(1 - u * u);
      if (e.flat) q = Math.min(1, q * (1 + e.flat));
      const yy = ((y + 0.5 + (e.bow || 0) * u * u + (e.y || 0)) * (e.rings || 1)) / S, v = yy - Math.floor(yy);
      let hh = e.h * q;
      if (e.rings) hh *= 1 - (e.cut ?? 0.35) * (e.saw ? Math.max(0, 1 - v * e.saw) + smooth((v - 0.86) / 0.14) * 0.6 : 0.5 + 0.5 * Math.cos(v * Math.PI * 2));
      const j = y * S + (x & W);
      if (hh > F.h[j]) { F.h[j] = hh; F.id[j] = i; F.u[j] = u; F.v[j] = v; }
    }
  }
}
const relf = () => ({ h: new Float32Array(N), id: new Int16Array(N).fill(-1), u: new Float32Array(N), v: new Float32Array(N) });
// light a height field as smooth, polished matter: the light from the upper left, a tight highlight where a form turns to
// it, a broad one round it, the hollows sinking to black. alb: (k, x, y) -> colour. o: k (steepness), amb, dif, gl
// (highlight), p (its tightness), sc (its colour), ao, floor (the light left in the deepest hollow)
function hiveShade(t, h, alb, o = {}) { shadeField(h, S, S, alb, o, (k, r, g, b) => { const i = k * 4; t.d[i] = r; t.d[i + 1] = g; t.d[i + 2] = b; t.d[i + 3] = 255; }); return t; }
// a box blur of a w x h field (both powers of two), wrapping round its edges
function blurBig(f, w, h, r) {
  const tmp = new Float32Array(w * h), out = new Float32Array(w * h), n = 2 * r + 1, X = w - 1, Y = h - 1;
  for (let y = 0; y < h; y++) {
    const o = y * w; let q = 0;
    for (let k = -r; k <= r; k++) q += f[o + (k & X)];
    for (let x = 0; x < w; x++) { tmp[o + x] = q / n; q += f[o + ((x + r + 1) & X)] - f[o + ((x - r) & X)]; }
  }
  for (let x = 0; x < w; x++) {
    let q = 0;
    for (let k = -r; k <= r; k++) q += tmp[(k & Y) * w + x];
    for (let y = 0; y < h; y++) { out[y * w + x] = q / n; q += tmp[((y + r + 1) & Y) * w + x] - tmp[((y - r) & Y) * w + x]; }
  }
  return out;
}
function shadeField(h, w, hgt, alb, o, put) {
  const k0 = o.k ?? 0.8, amb = o.amb ?? 0.34, dif = o.dif ?? 0.86, gl = o.gl ?? 0.5, p = o.p ?? 20, sc = o.sc || [196, 222, 214], aoK = o.ao ?? 1, fl = o.floor ?? 0.06;
  const b1 = blurBig(h, w, hgt, 1), b2 = blurBig(h, w, hgt, 3), X = w - 1, Y = hgt - 1;
  for (let y = 0; y < hgt; y++) for (let x = 0; x < w; x++) {
    const j = y * w + x;
    let nx = (h[y * w + ((x - 1) & X)] - h[y * w + ((x + 1) & X)]) * 0.5 * k0, ny = (h[((y - 1) & Y) * w + x] - h[((y + 1) & Y) * w + x]) * 0.5 * k0;
    const l = 1 / Math.sqrt(nx * nx + ny * ny + 1);
    nx *= l; ny *= l;
    const d = Math.max(0, nx * -0.42 + ny * -0.58 + l * 0.698), hs = Math.max(0, nx * -0.228 + ny * -0.315 + l * 0.921);
    const ao = Math.max(fl, 1 - (Math.max(0, b1[j] - h[j]) * 0.55 + Math.max(0, b2[j] - h[j]) * 0.34) * aoK);
    const c = alb(j, x, y), sp = (hs ** p * gl + hs ** 5 * gl * 0.12) * ao, e = (amb + dif * d) * ao;
    put(j, c[0] * e + sc[0] * sp, c[1] * e + sc[1] * sp, c[2] * e + sc[2] * sp);
  }
}

// hive deck: black metal in hexagonal plates, each bevelled (lit along its upper left), a fine brushed grain; o: v (tone),
// n (cells across), pins (a few pinholes of green light)
function hiveDeck(t, o = {}) {
  const r = t.r, w = hexCells(o.n ?? 4, r), fine = vnoise(r, 16, 2, 0.5), f = fbm(r, 3, 3);
  const h = new Float32Array(N);
  for (let k = 0; k < N; k++) h[k] = smooth(Math.min(1, (w.f2[k] - w.f1[k]) / 1.7));
  const lit = relief(h, { light: 1.4, shadow: 0.3, cavity: 0.3, len: 2 });
  for (let k = 0; k < N; k++) {
    const x = k & W, y = k >> 5;
    if (w.f2[k] - w.f1[k] < 1.05) { t.px(x, y, HDARK); continue; }
    t.px(x, y, gloss(o.ramp || CHITIN, (o.v ?? 0.34) + (w.pts[w.id[k]][2] - 0.5) * 0.1 + lit[k] * 0.36 + (f[k] - 0.5) * 0.08 + (fine[k] - 0.5) * 0.06));
  }
  for (let i = 0; i < (o.pins ?? 0); i++) {
    const p = w.pts[r.int(0, w.pts.length - 1)], x = Math.floor(p[0]), y = Math.floor(p[1]);
    t.pw(x, y, mixc(HGREEN, WHITE, 0.3)); t.over(x + 1, y, HGREEN, 0.35); t.over(x - 1, y, HGREEN, 0.35); t.over(x, y + 1, HGREEN, 0.35); t.over(x, y - 1, HGREEN, 0.35);
  }
  return w;
}

// -- the materials
// the hive wall's own anatomy, the same in chitin and in flesh so the one runs on into the other: a ringed duct, a column of
// long scutes lapping each other, a smaller hose and cables, fused side by side. soft (0..1) rounds and swells it
function hiveWall(f, soft = 0) {
  const F = relf(), sw = (e, i) => strand(F, Object.assign({ sway: 1.1, ph: 1.1 }, e), i), hard = 1 - soft;
  for (let j = 0; j < N; j++) F.h[j] = 0.3 + (f[j] - 0.5) * 0.8;
  sw({ x: 4.6, w: 8.6 + soft, h: 3.9, rings: 9, cut: 0.26 * hard, bow: 1.8, swell: 0.1 * soft }, 0);
  sw({ x: 10.6, w: 3.6 + soft, h: 2.0 + soft * 0.4, sway: 1.5, ph: 0.6 }, 1);
  const lens = [12, 8, 12];
  for (let y = 0; y < S; y++) {
    const cx = 18.2 + 1.1 * Math.sin((y / S) * Math.PI * 2 + 1.1);
    for (let x = Math.floor(cx - 7); x <= Math.ceil(cx + 7); x++) {
      const u = (x + 0.5 - cx) / 6.2;
      if (Math.abs(u) >= 1) continue;
      let v = (((y + 0.5 - 3.2 * (1 - u * u)) % S) + S) % S, n = 0;
      while (v >= lens[n]) { v -= lens[n]; n++; }
      const s = v / lens[n], cut = 1 - 0.55 * soft;
      const hh = (2.3 + 1.7 * soft * 0.6 + 1.7 * cut * smooth(s * 1.25) - 1.5 * cut * smooth((s - 0.9) / 0.1)) * Math.min(1, Math.sqrt(1 - u * u) * 1.2) + (Math.abs(u) < 0.16 ? 0.5 * s * hard : 0), j = y * S + (x & W);
      if (hh > F.h[j]) { F.h[j] = hh; F.id[j] = 2; F.v[j] = s; }
    }
  }
  sw({ x: 27.0, w: 5.0 + soft, h: 2.7, rings: 13, cut: 0.22 * hard, bow: 1.0, sway: 1.3, ph: 2.2 }, 3);
  sw({ x: 30.7, w: 2.8 + soft * 0.6, h: 1.7, sway: 1.3, ph: 2.2 }, 4);
  return F;
}
P.hollow_carapace = (t, cut) => {
  if (cut !== undefined && cut !== null) return bigCut(t, 'hollow_carapace', +cut, chitinBays);
  // black chitin grown like machinery, running up the wall under one lacquered skin
  const r = t.r, f = fbm(r, 3, 3), fine = vnoise(r, 16), F = hiveWall(f);
  hiveShade(t, F.h, (j) => gloss(CHITIN, 0.34 + (f[j] - 0.5) * 0.24 + (fine[j] - 0.5) * 0.06 + (F.id[j] === 2 ? (F.v[j] - 0.5) * 0.1 : F.id[j] < 0 ? -0.1 : 0.02)), { gl: 0.36, k: 0.7, amb: 0.3, dif: 0.74 });
  return t;
};
// Great paintings: what one tile cannot hold - a duct as thick as a thigh, plates half a metre long, cables slung from one to
// the next - is painted several blocks large, wrapping all round, and cut into the layers `name:k`, row by row. The mesher
// picks a block's layer by where it stands (mesher_worker.js), turning a great cell left to right and sliding it up or
// down from one bay to the next, so a long wall never repeats evenly. [blocks wide, blocks high, how many paintings];
// flesh is the wall's own two paintings again, alive - layer for layer, so a sheet of it runs on into the chitin
export const HIVE_BIG = Object.freeze({ hollow_carapace: [2, 4, 2], hollow_flesh: [2, 4, 2], hollow_deck: [4, 4, 1], hollow_bone: [1, 4, 1] });
export const hiveBigNames = () => Object.entries(HIVE_BIG).flatMap(([n, [w, h, k]]) => Array.from({ length: w * h * k }, (_, i) => n + ':' + i));
class Big {
  constructor(w, h, r) {
    this.w = w * S; this.hh = h * S; this.r = r; this.X = this.w - 1; this.Y = this.hh - 1;
    const n = this.w * this.hh;
    this.h = new Float32Array(n); this.id = new Uint8Array(n); this.v = new Float32Array(n);
  }
  put(x, y, h, id, v = 0) { const j = (y & this.Y) * this.w + (x & this.X); if (h > this.h[j]) { this.h[j] = h; this.id[j] = id; this.v[j] = v; } }
  // value noise of cx x cy cells over the painting, oct octaves of it: 0..1
  noise(cx, cy, oct = 1) {
    const w = this.w, H = this.hh, out = new Float32Array(w * H);
    let amp = 1, tot = 0;
    for (let q = 0; q < oct; q++) {
      const g = new Float32Array(cx * cy);
      for (let i = 0; i < g.length; i++) g[i] = this.r();
      for (let y = 0; y < H; y++) {
        const fy = (y / H) * cy, iy = Math.floor(fy), ty = fy - iy, uy = ty * ty * (3 - 2 * ty), r0 = (iy % cy) * cx, r1 = ((iy + 1) % cy) * cx;
        for (let x = 0; x < w; x++) {
          const fx = (x / w) * cx, ix = Math.floor(fx), tx = fx - ix, ux = tx * tx * (3 - 2 * tx), i0 = ix % cx, i1 = (ix + 1) % cx;
          const a = g[r0 + i0], b = g[r0 + i1], c = g[r1 + i0], d = g[r1 + i1];
          out[y * w + x] += amp * (a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy);
        }
      }
      tot += amp; amp *= 0.5; cx = Math.min(w, cx * 2); cy = Math.min(H, cy * 2);
    }
    for (let j = 0; j < out.length; j++) out[j] /= tot;
    return out;
  }
  // an upright strand: x, w (width), h (height), sway (pixels; k turns), rings (over the painting; cut 0..1 deep, bowed by
  // bow pixels), swell (kw turns), flat, y0..y1 (a stretch of it, its ends rounded), z (raised), id
  tube(e) {
    const w2 = Math.PI * 2 / this.hh, y0 = e.y0 ?? 0, y1 = e.y1 ?? this.hh, part = e.y0 !== undefined;
    for (let y = y0; y < y1; y++) {
      const cx = e.x + (e.sway || 0) * Math.sin(y * w2 * (e.k || 1) + (e.ph || 0)), hw = (e.w / 2) * (1 + (e.swell || 0) * Math.sin(y * w2 * (e.kw || 1) + (e.pw || 0)));
      const end = part ? Math.min(1, Math.min(y + 0.5 - y0, y1 - y - 0.5) / (e.er || 3)) : 1, ek = part ? Math.sqrt(1 - (1 - end) ** 2) : 1;
      const lift = (e.z || 0) + (e.wz ? e.wz * Math.cos(y * w2 * (e.k || 1) + (e.ph || 0)) : 0);
      for (let x = Math.floor(cx - hw); x <= Math.ceil(cx + hw); x++) {
        const u = (x + 0.5 - cx) / hw;
        if (u <= -1 || u >= 1) continue;
        let q = Math.sqrt(1 - u * u), v = 0;
        if (e.flat) q = Math.min(1, q * (1 + e.flat));
        let h = e.h * q;
        if (e.rings) { const yy = ((y + 0.5 + (e.bow || 0) * u * u) * e.rings) / this.hh; v = yy - Math.floor(yy); h *= 1 - (e.cut ?? 0.3) * (0.5 + 0.5 * Math.cos(v * Math.PI * 2)); }
        this.put(x, y, h * ek + lift, e.id, v);
      }
    }
  }
  // a column of long scutes lapping each other: lens (pixels, adding up to the painting's height), the lower edge bowed
  scutes(e) {
    const w2 = Math.PI * 2 / this.hh, n = e.lens.length;
    for (let y = 0; y < this.hh; y++) {
      const cx = e.x + (e.sway || 0) * Math.sin(y * w2 + (e.ph || 0)), hw = e.w / 2;
      for (let x = Math.floor(cx - hw); x <= Math.ceil(cx + hw); x++) {
        const u = (x + 0.5 - cx) / hw;
        if (u <= -1 || u >= 1) continue;
        let v = (((y + 0.5 - e.bow * (1 - u * u)) % this.hh) + this.hh) % this.hh, i = 0;
        while (i < n - 1 && v >= e.lens[i]) { v -= e.lens[i]; i++; }
        const L = e.lens[i], s = v / L, tip = (L - v) / 2.6;
        const h = e.h * (0.52 + 0.48 * smooth(s * 1.2)) * Math.min(1, Math.sqrt(1 - u * u) * 1.25) * (tip < 1 ? 0.55 + 0.45 * smooth(tip) : 1)
          + (Math.abs(u) < 0.1 ? 0.7 * smooth(s * 2) : 0) - 0.22 * (0.5 + 0.5 * Math.cos(((v - 3 * u * u) / 3.7) * Math.PI * 2)) * smooth(s * 3);
        this.put(x, y, h, e.id, s);
      }
    }
  }
  // a cable slung from (x0, y0) to (x1, y1), sagging: r thick, lying at height z
  sling(x0, y0, x1, y1, sag, r, z, id) {
    const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 2 + sag * 3);
    for (let i = 0; i <= n; i++) {
      const t = i / n, x = x0 + (x1 - x0) * t, y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t), zz = z * smooth(Math.min(t, 1 - t) * 6 + 0.25);
      for (let b = Math.floor(y - r); b <= Math.ceil(y + r); b++) for (let a = Math.floor(x - r); a <= Math.ceil(x + r); a++) {
        const d2 = (a + 0.5 - x) ** 2 + (b + 0.5 - y) ** 2;
        if (d2 < r * r) this.put(a, b, zz + Math.sqrt(r * r - d2), id, t * n / 6 % 1);
      }
    }
  }
  // a plate: a rounded box with a bevel, curved across like a shield (cv), ribbed across its height (ribs: how many)
  plate(x0, y0, x1, y1, e) {
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, hx = (x1 - x0) / 2, hy = (y1 - y0) / 2, R = e.r ?? 5, B = e.b ?? 2.4;
    for (let y = Math.floor(y0); y < y1; y++) for (let x = Math.floor(x0); x < x1; x++) {
      const ax = Math.abs(x + 0.5 - cx), ay = Math.abs(y + 0.5 - cy), qx = ax - hx + R, qy = ay - hy + R;
      const d = -(Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - R);        // inside: how far from its edge
      if (d <= 0) continue;
      const u = ax / hx, s = (y + 0.5 - y0) / (y1 - y0);
      let h = (e.z || 0) + e.h * (1 - (e.cv ?? 0.4) * u * u) * smooth(Math.min(1, d / B) * 0.8 + 0.2);
      let v = 0;
      if (e.ribs && d > B) { const q = (s + 0.05 * (1 - u * u) * (e.bow ?? 1)) * e.ribs; v = q - Math.floor(q); h += (e.rh ?? 1) * (Math.sqrt(Math.max(0, 1 - (v * 2 - 1) ** 2)) - 0.55) * smooth((d - B) / 2.5); }
      if (e.keel && u < 0.09) h += e.keel;
      this.put(x, y, h, e.id, v);
    }
  }
  // a flat-headed bolt
  stud(x, y, r, z, id = 6) {
    for (let b = Math.floor(y - r); b <= Math.ceil(y + r); b++) for (let a = Math.floor(x - r); a <= Math.ceil(x + r); a++) {
      const d = Math.hypot(a + 0.5 - x, b + 0.5 - y);
      if (d < r) this.put(a, b, z + 1.3 * Math.min(1, (r - d) / 0.9), id, 0);
    }
  }
}
const _big = new Map();
// a great painting's cut k: its layers painted once, handed out one by one
function bigCut(t, name, k, make) {
  let P0 = _big.get(name);
  if (!P0) _big.set(name, P0 = make());
  const [w, h, n] = HIVE_BIG[name.split('/')[0]], q = ((k % (w * h * n)) + w * h * n) % (w * h * n), pic = P0[Math.floor(q / (w * h))], c = q % w, r = Math.floor((q % (w * h)) / w), Wp = w * S;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const i = ((r * S + y) * Wp + c * S + x) * 3, j = (y * S + x) * 4;
    t.d[j] = pic[i]; t.d[j + 1] = pic[i + 1]; t.d[j + 2] = pic[i + 2]; t.d[j + 3] = 255;
  }
  return t;
}
// one great relief lit: rgb bytes
function bigLit(B, alb, o) {
  const out = new Uint8ClampedArray(B.w * B.hh * 3);
  shadeField(B.h, B.w, B.hh, alb, o, (k, r, g, b) => { out[k * 3] = r; out[k * 3 + 1] = g; out[k * 3 + 2] = b; });
  return out;
}
// what every bay of the wall shares along its edges, so any two stand side by side whichever way they are turned or slid: a
// groove with one straight cable in it
const bayEdge = (B) => B.tube({ x: 0, w: 3.6, h: 1.7, id: 2 });
// the wall's two bays. The first, the service bay: a great ringed duct gripped by collars, a twisted pair, a column of
// scutes, a hose, a stack of fins, cables slung across them
function wallBay0(r) {
  const B = new Big(2, 4, r), f = B.noise(4, 8, 3);
  for (let j = 0; j < f.length; j++) B.h[j] = 0.2 + (f[j] - 0.5) * 0.9;
  bayEdge(B);
  B.tube({ x: 12, w: 17, h: 6, rings: 21, cut: 0.24, bow: 2.6, sway: 1.1, ph: 0.4, id: 1 });
  B.tube({ x: 24.2, w: 4, h: 2.4, sway: 1.7, k: 3, wz: 0.8, id: 2 });
  B.tube({ x: 24.2, w: 3.6, h: 2.4, sway: 1.7, k: 3, ph: Math.PI, wz: 0.8, id: 2 });
  B.scutes({ x: 38.5, w: 20, h: 5.2, bow: 4.6, lens: [25, 16, 31, 19, 22, 15], sway: 0.9, ph: 2, id: 3 });
  B.tube({ x: 52, w: 5.4, h: 3.2, rings: 34, cut: 0.2, bow: 1, sway: 0.8, ph: 2.6, id: 4 });
  for (let i = 0; i < 9; i++) B.plate(55.6, 18 + i * 5, 62.4, 21.2 + i * 5, { h: 2.6, r: 1.2, b: 1, cv: 0.2, id: 5 });
  B.tube({ x: 59, w: 5, h: 2, y0: 70, y1: 112, er: 4, rings: 9, cut: 0.35, id: 4 });
  for (const y of [34, 101]) {                                                       // the collars, bolted
    B.tube({ x: 12, w: 20.5, h: 7.4, y0: y, y1: y + 8, er: 2, flat: 0.35, id: 6 });
    B.stud(5.6, y + 4, 1.7, 5.6); B.stud(18.4, y + 4, 1.7, 5.6);
  }
  B.plate(47.5, 60, 62, 67, { h: 4.4, r: 2, b: 1.6, cv: 0.3, id: 6 }); B.stud(51, 63.5, 1.4, 4.2); B.stud(58.5, 63.5, 1.4, 4.2);
  B.sling(20, 39, 51, 27, 17, 1.7, 5.4, 2); B.sling(21, 40, 52, 61, 13, 1.3, 5.2, 2); B.sling(21, 106, 58, 113, 10, 1.6, 5, 2);
  return { B, f };
}
// the second, the plated bay: two smooth tendons with shields between them, ribbed across like a breastplate, each lapped
// over the next, a pair of cables slung in the gaps
function wallBay1(r) {
  const B = new Big(2, 4, r), f = B.noise(4, 8, 3), fib = B.noise(32, 6);
  for (let j = 0; j < f.length; j++) B.h[j] = 0.2 + (f[j] - 0.5) * 0.8;
  bayEdge(B);
  B.tube({ x: 8.5, w: 11, h: 4.6, swell: 0.12, kw: 2, sway: 0.7, id: 7 });
  B.tube({ x: 55.5, w: 11, h: 4.6, swell: 0.12, kw: 3, pw: 1.4, sway: 0.7, ph: 2, id: 7 });
  for (let j = 0; j < f.length; j++) if (B.id[j] === 7) B.h[j] += (fib[j] - 0.5) * 1.1;
  B.tube({ x: 17, w: 4, h: 2.2, rings: 40, cut: 0.3, id: 4 }); B.tube({ x: 47, w: 4, h: 2.2, id: 2 });
  for (let y = 0; y < 128; y += 4) B.plate(20, y, 44, y + 3, { h: 1.5, r: 1, b: 1, cv: 0.3, id: 2 });       // the ribs behind them, seen in the gaps
  B.plate(16.5, 3, 47.5, 49, { h: 5.4, z: 0.4, r: 7, b: 3, cv: 0.45, ribs: 8, rh: 1.1, keel: 0.7, id: 3 });
  B.plate(18.5, 61, 45.5, 88, { h: 4.8, z: 0.4, r: 6, b: 2.6, cv: 0.45, ribs: 5, rh: 1.1, id: 3 });
  B.plate(17.5, 97, 46.5, 125, { h: 5.2, z: 0.4, r: 7, b: 3, cv: 0.45, ribs: 5, rh: 1.1, keel: 0.7, id: 3 });
  for (const [x, y] of [[21, 7.5], [43, 7.5], [21.5, 44], [42.5, 44], [22.5, 65], [41.5, 65], [22, 101.5], [42, 101.5]]) B.stud(x, y, 1.6, 4.2);
  B.sling(9, 50, 55, 48, 8, 1.9, 4.4, 2); B.sling(9, 53, 55, 53, 6, 1.3, 4, 2); B.sling(9, 92, 55, 86, 9, 1.7, 4.2, 2);
  for (const [x, y] of [[8.5, 50], [55.5, 49], [8.5, 91], [55.5, 86]]) B.tube({ x, w: 12.4, h: 5.6, y0: y - 3, y1: y + 4, er: 1.6, flat: 0.3, id: 6 });
  return { B, f };
}
let _bays = null;
const wallBays = () => _bays || (_bays = [wallBay0(rng('hive:bay0')), wallBay1(rng('hive:bay1'))]);
const RUBBER = R('#050403', '#0d0b09', '#171310', '#231c17', '#33291f', '#4a3b2c', '#6a563f', '#8f7859');
// chitin: black-green where it is plate, browner where it is hose and cable, worn paler along what stands proudest
function chitinBays() {
  return wallBays().map(({ B, f }) => {
    const fine = B.noise(64, 128), big = B.noise(2, 4, 2);
    return bigLit(B, (j) => {
      const id = B.id[j], v = 0.33 + (f[j] - 0.5) * 0.26 + (big[j] - 0.5) * 0.14 + (fine[j] - 0.5) * 0.06 + clamp((B.h[j] - 4.6) / 5) * 0.12;
      if (id === 2 || id === 4) return gloss(RUBBER, v + 0.06);
      if (id === 6) return mixc(gloss(CHITIN, v + 0.06), gloss(RUBBER, v + 0.1), 0.45);
      if (id === 0) return mul(gloss(RUBBER, v - 0.06), 0.9);
      return gloss(CHITIN, v + (id === 3 ? (B.v[j] - 0.5) * 0.07 : 0));
    }, { gl: 0.34, k: 0.62, amb: 0.3, dif: 0.74 });
  });
}
// the same bays alive: hoses arteries, plates bellies of dark muscle with their fibres lengthwise, a skin taut over it all
function fleshBays() {
  const RD = C('#4c161c'), DK = C('#15070a'), PL = C('#7a4a4c'), VN = C('#291022');
  return wallBays().map(({ B, f }) => {
    const F = new Big(2, 4, B.r), fib = F.noise(32, 5), fine = F.noise(64, 128), b1 = blurBig(B.h, B.w, B.hh, 1), b2 = blurBig(B.h, B.w, B.hh, 3);
    for (let j = 0; j < F.h.length; j++) F.h[j] = b1[j] * 0.3 + b2[j] * 0.75 + (fib[j] - 0.5) * 0.9;
    return bigLit(F, (j) => {
      let c = mixc(DK, RD, smooth(clamp(F.h[j] / 5) * 1.35));
      c = mixc(c, PL, clamp((fib[j] - 0.62) * 1.6) * 0.45);
      if (B.id[j] === 2) c = mixc(c, VN, 0.6);
      return mul(c, 0.94 + (f[j] - 0.5) * 0.55 + (fine[j] - 0.5) * 0.1);
    }, { gl: 0.2, p: 22, sc: [255, 206, 200], k: 0.66, amb: 0.3, dif: 0.74 });
  });
}
// the floor and the vaults: the segmented back of something vast, four blocks across - down its middle broad bands lapping
// each other like a lobster's tail, from each band a pair of ribs swept out and back over the flanks to a bolted keel, a
// hose in the furrow on either side; satin black, low, so nothing on it trips the eye
function deckBig() {
  const r = rng('hive:deck'), B = new Big(4, 4, r), w = B.w, H = B.hh, f = B.noise(8, 8, 3), big = B.noise(3, 3, 2), fine = B.noise(128, 128), wob = B.noise(6, 6, 2), wx = B.noise(4, 4, 2);
  const lens = [23, 14, 27, 17, 12, 21, 14], tone = lens.map(() => r()), n = lens.length, seg = new Uint8Array(w * H), mid = 45, half = 38;
  // one long back of lapping plates, no two of a length, and beside it a hollow where hoses and a chain of small joints run
  for (let y = 0; y < H; y++) for (let x = 0; x < w; x++) {
    const j = y * w + x, sx = x + 0.5 - mid - (wx[j] - 0.5) * 5, u = Math.abs(sx);
    B.h[j] = 0.1 + (f[j] - 0.5) * 0.7;
    if (u >= half) continue;
    // each plate's edge bows back over the next, a little askew, and dips where the keel runs
    const t = u / half, back = 9 * (1 - t * t) - sx * 0.05 - 1.6 * Math.exp(-((u / 3.2) ** 2)) + (wob[j] - 0.5) * 3.4;
    let v = (((y + 0.5 - back) % H) + H) % H, i = 0;
    while (i < n - 1 && v >= lens[i]) { v -= lens[i]; i++; }
    const L = lens[i], s = v / L, edge = (L - v) / 1.8, dome = Math.sqrt(1 - t ** 4);
    seg[j] = i;
    let h = 0.9 + 1.9 * dome + 1.35 * s;
    if (edge < 1) h -= 1.5 * (1 - edge);
    if (L > 16) h -= 0.34 * Math.exp(-(((v - L * 0.42) / 0.9) ** 2)) + 0.34 * Math.exp(-(((v - L * 0.42 - 3.4) / 0.9) ** 2));       // two growth lines on the long ones
    h += 0.75 * Math.exp(-((u / 1.9) ** 2)) * smooth(s * 2) - 0.4 * Math.exp(-(((u - half * 0.62) / 1.2) ** 2)) * smooth(s * 3) * smooth(edge);        // the keel, and a seam down each side
    B.put(x, y, h * smooth(0.2 + (half - u) / 2.6), 3, s);
  }
  B.tube({ x: 90, w: 8.5, h: 2.5, rings: 34, cut: 0.26, bow: 1.6, sway: 1.2, k: 1, id: 4 });                              // the ribbed hose
  B.tube({ x: 99.5, w: 5, h: 1.9, sway: 1.2, k: 1, ph: 0.3, id: 2 });
  B.tube({ x: 105.5, w: 4, h: 1.7, sway: 1.4, k: 2, ph: 1.2, id: 2 });
  for (let k = 0; k < 11; k++) {                                                                                        // the chain of joints: small plates, each a little turned
    const y0 = (k * H) / 11, l = H / 11, e = 0.85 + r() * 0.3;
    for (let y = Math.floor(y0); y < y0 + l; y++) for (let x = 109; x < 127; x++) {
      const a = (y + 0.5 - y0 - l / 2) / (l / 2 - 0.4), c = (x + 0.5 - 118) / (8.2 * e), q = Math.max(Math.abs(c) ** 2.6 + Math.abs(a) ** 2.6, 0);
      if (q < 1) B.put(x, y, 0.4 + 2.2 * Math.min(1, (1 - q) * 2.2) - 0.55 * Math.exp(-((c / 0.16) ** 2)) + 0.4 * a, 5, a);
    }
  }
  for (const [x0, y0, x1, y1] of [[84, 14, 126, 22], [82, 71, 112, 78], [97, 101, 127, 95]]) B.sling(x0, y0, x1, y1, 3, 1.5, 2.2, 2);        // ties across the hollow
  return [bigLit(B, (j) => {
    const id = B.id[j], v = 0.24 + (f[j] - 0.5) * 0.2 + (big[j] - 0.5) * 0.16 + (tone[seg[j]] - 0.5) * 0.08 + (fine[j] - 0.5) * 0.04;
    if (id === 2 || id === 4) return gloss(RUBBER, v + 0.05);
    if (id === 0) return mul(gloss(RUBBER, v), 0.6);
    return mixc(gloss(CHITIN, v), gloss(RUBBER, v), id === 5 ? 0.45 : 0.2);
  }, { gl: 0.55, p: 34, k: 0.85, amb: 0.34, dif: 0.62, ao: 0.85, floor: 0.06 })];       // (polished: dark, and bright only where an edge catches the light)
}
// a spine four blocks tall: eight vertebrae, no two alike - one cracked with a rib snapped short, two grown together under a
// callus - their ribs sinking into the wall on both sides
function boneBig() {
  const r = rng('hive:bone'), B = new Big(1, 4, r), w = B.w, H = B.hh, f = B.noise(2, 8, 3), fib = B.noise(16, 16), fine = B.noise(32, 128), ta = B.noise(4, 32, 2);
  const L = [17, 15, 18, 14, 16, 19, 14, 15], n = L.length, crack = 2, fused = 5;
  let top = 0;
  const vs = L.map((l, i) => { const c = top + l / 2; top += l; return { c, l, k: 0.92 + r() * 0.2, ln: 0.86 + r() * 0.3, rn: 0.86 + r() * 0.3, i }; });
  for (let y = 0; y < H; y++) for (let x = 0; x < w; x++) {
    const j = y * w + x, side = x + 0.5 < 16 ? 0 : 1, u = Math.abs(x + 0.5 - 16);
    let h = 0.4 + (f[j] - 0.5) * 0.9 + (fib[j] - 0.5) * 0.6, m = 0;
    const put = (q, i) => { if (q > h) { h = q; m = i; } };
    for (const q of vs) {
      let V = y + 0.5 - q.c;
      if (V > H / 2) V -= H; if (V < -H / 2) V += H;
      if (V < -q.l || V > q.l * 1.6) continue;
      const hl = q.l / 2, len = side ? q.rn : q.ln, sink = 1 - smooth((u - 11.5 * len) / 3.6);
      const back = (V - hl + 0.4 - 0.042 * u * u) / 2.3;                                       // an older pair of ribs behind, half a joint lower
      if (back > -1 && back < 1) put(1.5 * Math.sqrt(1 - back * back) * sink, 1);
      const snapped = q.i === crack && side === 0;
      const ry = -hl + 1.6 + 0.03 * Math.max(0, u - 4) ** 2.25, rw = (3.5 - u * 0.03) * (q.l / 16), qq = (V - ry) / rw;
      if (u > 4 && qq > -1 && qq < 1 && !(snapped && u > 7.6 + ta[j] * 3)) put(((3.3 - u * 0.035) * Math.min(1, 1.25 * Math.sqrt(1 - qq * qq)) - 0.3 * Math.exp(-(((qq - 0.1) / 0.22) ** 2))) * sink + (snapped && u > 6 ? 0.5 : 0), 2);
      const e = Math.abs(V), half = (6.2 + 2.3 * smooth((e - hl * 0.3) / (hl * 0.33))) * q.k, uu = u / half;
      if (e < hl - 1.4 && uu < 1) put((3.2 + 1.1 * smooth((e - hl * 0.33) / 2)) * Math.min(1, 1.12 * Math.sqrt(1 - uu * uu)) * (1 - 0.35 * smooth((e - hl + 2.4) / 1)), 3);
      if (V >= hl - 1.4 && V < hl + 1.4 && u < 6.6) put((q.i === fused ? 3.7 : 2.2) * Math.sqrt(1 - (u / 6.6) ** 2), q.i === fused ? 3 : 4);          // the disc, or the callus
      if (q.i === fused && Math.abs(V - hl) < 5 && Math.hypot((u - 6.5) / 3.4, (V - hl) / 5) < 1) put(3.4 * Math.sqrt(1 - Math.hypot((u - 6.5) / 3.4, (V - hl) / 5) ** 2) + 0.6, 3);
      if (e < hl - 2 && u < 1.3) put(4.6 - u * 0.5 - 0.35 * smooth((3 - e) / 3), 3);                          // a low keel down it
    }
    B.h[j] = h; B.id[j] = m;
  }
  // the crack: one line that wanders down through the broken vertebra
  { const q = vs[crack]; let x = 12 + r() * 2; for (let y = Math.ceil(q.c - q.l / 2 + 1); y < q.c + q.l / 2 - 1; y++) { const x0 = Math.floor(x); x += (r() - 0.32) * 2.6; const x1 = Math.floor(clamp(x, 9, 22)); for (let a = Math.min(x0, x1); a <= Math.max(x0, x1); a++) { const j = y * w + a; if (B.id[j] === 3) { B.h[j] *= 0.55; B.id[j] = 5; } } } }
  const IV = C('#d8cfba'), TB = C('#877b66'), DP = C('#2e2720'), DS = C('#272321'), tone = vs.map(() => r());
  const lit = bigLit(B, (j) => {
    const id = B.id[j];
    if (id === 5) return mul(DP, 0.8);
    if (id === 0) return mul(DS, 0.8 + f[j] * 0.5);
    let k = 0, acc = 0; const y = Math.floor(j / w);
    while (k < n - 1 && y >= acc + L[k]) { acc += L[k]; k++; }
    const v = clamp(B.h[j] / 4.6 + (fib[j] - 0.5) * 0.3 + (f[j] - 0.5) * 0.5 - (id === 4 ? 0.3 : 0) - (id === 1 ? 0.08 : 0) + (tone[k] - 0.5) * 0.36);
    return mul(mixc(mixc(DP, TB, clamp(v * 2)), IV, smooth((v - 0.3) / 0.6)), 0.94 + (fine[j] - 0.5) * 0.14);
  }, { gl: 0.12, p: 16, sc: [255, 246, 224], k: 0.6, amb: 0.27, dif: 0.68, floor: 0.07 });
  for (let i = 0; i < 34; i++) { const x = Math.floor(r() * w), y = Math.floor(r() * H), j = y * w + x; if (B.id[j] >= 1 && B.id[j] < 5) { const q = 0.5 + r() * 0.2; lit[j * 3] *= q; lit[j * 3 + 1] *= q; lit[j * 3 + 2] *= q; } }     // pores
  return [lit];
}
P.hollow_carapace_top = (t) => { // the same chitin from above and below: broad ribs side by side, each lapped by the next, a cord sunk between
  const r = t.r, f = fbm(r, 3, 3), fine = vnoise(r, 16), wob = vnoise(r, 2), h = new Float32Array(N), id = new Uint8Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, v = (((y + 0.5 + (wob[k] - 0.5) * 3 + 0.9 * Math.sin((x / S) * Math.PI * 2)) % S) + S) % S;
    const n = v < 13 ? 0 : 1, l = n ? 19 : 13, q = (n ? v - 13 : v) / l, u = q * 2 - 1;
    id[k] = n;
    h[k] = 0.3 + 2.6 * Math.sqrt(Math.max(0, 1 - Math.abs(u) ** 2.6)) + 0.7 * q - 0.35 * Math.exp(-(((q - 0.62) / 0.05) ** 2)) + (f[k] - 0.5) * 0.7;
    if (Math.abs(u) > 0.94) { h[k] = 0.9 - 0.4 * Math.cos((x / 4) * Math.PI * 2); id[k] = 2; }
  }
  return hiveShade(t, h, (k) => (id[k] === 2 ? gloss(RUBBER, 0.42) : mixc(gloss(CHITIN, 0.32 + (f[k] - 0.5) * 0.24 + (fine[k] - 0.5) * 0.06), gloss(RUBBER, 0.34), 0.25)), { gl: 0.28, k: 0.7, amb: 0.32, dif: 0.66 });
};
P.hollow_bone = (t, cut) => {
  if (cut !== undefined && cut !== null) return bigCut(t, 'hollow_bone', +cut, boneBig);
  // bone as a spine grows it: broad low vertebrae one on the other up the middle, waisted between their end
  // plates; from each joint a pair of ribs sweeping out and down to knit with the next spine's, a second, older layer of
  // them sunk in the sinew behind; ivory where it is worn, tobacco where it sinks
  const r = t.r, f = fbm(r, 2, 3), fib = vnoise(r, 16, 1, 0.25), fine = vnoise(r, 16), h = new Float32Array(N), id = new Uint8Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const j = y * S + x, u = Math.abs(x + 0.5 - 16);
    let H = 0.4 + (f[j] - 0.5) * 0.8 + (fib[j] - 0.5) * 0.5, m = 0;
    const put = (q, i) => { if (q > H) { H = q; m = i; } };
    for (let n = -1; n <= 2; n++) {
      const V = y + 0.5 - n * 16 - 8;                                      // from this vertebra's middle, down
      const back = (V - 7.6 - 0.042 * u ** 2) / 2.4;                        // the older ribs behind, half a joint lower
      if (back > -1 && back < 1) put(1.35 * Math.sqrt(1 - back * back), 1);
      const ry = -6.4 + 0.03 * Math.max(0, u - 4) ** 2.25, rw = 3.5 - u * 0.03, q = (V - ry) / rw;     // the ribs, thick and flat-backed
      if (u > 4 && q > -1 && q < 1) put((3.0 - u * 0.035) * Math.min(1, 1.25 * Math.sqrt(1 - q * q)) - 0.3 * Math.exp(-(((q - 0.1) / 0.22) ** 2)), 2);
      const e = Math.abs(V), half = 6.2 + 2.3 * smooth((e - 2.4) / 2.6), q2 = u / half;                 // the body: twice as broad as it is tall
      if (e < 6.6 && q2 < 1) put((3.2 + 1.1 * smooth((e - 2.6) / 2)) * Math.min(1, 1.12 * Math.sqrt(1 - q2 * q2)) * (1 - 0.35 * smooth((e - 5.6) / 1)), 3);
      if (e >= 6.6 && e < 9.4 && u < 6.6) put(2.2 * Math.sqrt(1 - (u / 6.6) ** 2), 4);                     // the disc between two
      if (e < 6 && u < 1.3) put(4.6 - u * 0.5 - 0.35 * smooth((3 - e) / 3), 3);                             // a low keel down it
    }
    h[j] = H; id[j] = m;
  }
  const IV = C('#d8cfba'), TB = C('#877b66'), DP = C('#2e2720'), DS = C('#272321');
  hiveShade(t, h, (j) => {
    if (id[j] === 0) return mul(DS, 0.8 + f[j] * 0.5);
    const w = clamp(h[j] / 4.6 + (fib[j] - 0.5) * 0.3 + (f[j] - 0.5) * 0.5 - (id[j] === 4 ? 0.3 : 0) - (id[j] === 1 ? 0.08 : 0));
    return mul(mixc(mixc(DP, TB, clamp(w * 2)), IV, smooth((w - 0.3) / 0.6)), 0.94 + (fine[j] - 0.5) * 0.14);
  }, { gl: 0.12, p: 16, sc: [255, 246, 224], k: 0.6, amb: 0.27, dif: 0.68, floor: 0.07 });
  for (const [x, y, z] of scatter(r, 9)) { const X = Math.floor(x), Y = Math.floor(y); if (id[Y * S + X] < 1) continue; t.mul(X, Y, 0.5 + z * 0.2); }      // pores
  return t;
};
P.hollow_bone_top = (t) => { // the bone from above and below: ribs lying side by side in their sinew, bowed, worn and pitted
  const r = t.r, f = fbm(r, 3, 3), fib = vnoise(r, 3, 1, 5), pore = worley(r, 6, 0.95), wob = vnoise(r, 2), h = new Float32Array(N), nr = new Float32Array(N), tone = [r(), r(), r(), r()], ed = [0, 9, 17, 24, 32];
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, v = (((y + 0.5 + (wob[k] - 0.5) * 2 + 2.2 * Math.cos((x / S) * Math.PI * 2)) % S) + S) % S, i = v < 9 ? 0 : v < 17 ? 1 : v < 24 ? 2 : 3, q = (v - ed[i]) / (ed[i + 1] - ed[i]), u = Math.min(1, Math.abs(q * 2 - 1) * 1.16);
    h[k] = 0.3 + 3 * Math.sqrt(Math.max(0, 1 - u * u)) + (fib[k] - 0.5) * 0.35;
    nr[k] = (tone[i] - 0.5) * 0.2;
  }
  const IV = C('#c4b492'), TB = C('#7c6747'), DP = C('#33271b');
  return hiveShade(t, h, (k) => { const v = clamp(h[k] / 4.4 + nr[k] + (f[k] - 0.5) * 0.34 - (pore.f1[k] < 0.8 ? 0.22 : 0)); return mixc(mixc(DP, TB, clamp(v * 2)), IV, smooth((v - 0.45) / 0.55)); },
    { gl: 0.1, p: 16, sc: [255, 246, 224], k: 0.6, amb: 0.3, dif: 0.6, floor: 0.1 });
};
const fleshLobes = (t) => { // a living wall: dark red-purple tissue in soft swollen lobes, veined, glistening where the lobes catch the light
  const r = t.r, w = worley(r, 5, 0.9), f = fbm(r, 3, 4), fine = vnoise(r, 16);
  const h = new Float32Array(N), v = new Float32Array(N);
  for (let k = 0; k < N; k++) h[k] = (1 - smooth(w.f1[k] / 5.5)) * 0.7 + f[k] * 0.4;
  const lit = relief(h, { light: 1.8, shadow: 0.35, cavity: 0.9, len: 2 });
  for (let k = 0; k < N; k++) v[k] = 0.44 + (f[k] - 0.5) * 0.3 + lit[k] * 0.7 + (fine[k] - 0.5) * 0.06 - (w.f2[k] - w.f1[k] < 1.4 ? 0.2 : 0);
  t.mapc(v, FLESH, 0.35);
  const vein = branches(r, { n: 3, len: 24, wiggle: 0.55, fork: 0.1 });
  for (let k = 0; k < N; k++) {
    if (!vein.m[k]) continue;
    const x = k & W, y = k >> 5;
    t.px(x, y, mixc(C('#1a0c2a'), C('#3a1c4c'), fine[k]));
    if (!vein.m[((y + 1) & W) * S + x]) t.over(x, y + 1, FLESH[7], 0.35);
  }
  for (let k = 0; k < N; k++) if (lit[k] > 0.3 && h[k] > 0.5 && fine[k] > 0.5 && !vein.m[k]) t.over(k & W, k >> 5, C('#ffd2de'), 0.7);   // wet glints
  return t;
};
P.hollow_flesh = (t, cut) => {
  if (cut !== undefined && cut !== null) return bigCut(t, 'hollow_flesh', +cut, fleshBays);
  // the same wall where it is still alive: its ducts arteries, its scutes bundles of dark red muscle, fibred along
  // their length, a vein or two over them, taut and half wet
  const r = t.r, f = fbm(r, 3, 3), fib = vnoise(r, 16, 2, 0.25), fine = vnoise(r, 16), F = hiveWall(f, 1);
  const vein = branches(r, { n: 2, len: 26, wiggle: 0.35, fork: 0.12, a: Math.PI / 2 });
  for (let j = 0; j < N; j++) { F.h[j] += (fib[j] - 0.5) * 1.0; if (vein.m[j]) F.h[j] += 0.6; }
  const RD = C('#641a24'), DK = C('#1c080d'), PL = C('#94595e'), VN = C('#30122a');
  hiveShade(t, F.h, (j) => {
    let c = mixc(DK, RD, smooth(clamp(F.h[j] / 4.2) * 1.4));
    c = mixc(c, PL, clamp((fib[j] - 0.66) * 1.5) * 0.45);
    if (vein.m[j]) c = mixc(c, VN, 0.65);
    return mul(c, 0.92 + (f[j] - 0.5) * 0.5 + (fine[j] - 0.5) * 0.1);
  }, { gl: 0.22, p: 24, sc: [255, 206, 200], k: 0.7, amb: 0.28, dif: 0.76 });
  return t;
};
P.hollow_resin = (t) => { // amber resin, half clear: a slow swirl of honey and rust, bubbles caught in it, dark threads of root
  const r = t.r, f = fbm(r, 2, 4), sw = fbm(r, 3, 3);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, v = clamp(0.42 + (f[k] - 0.5) * 0.55 + Math.sin(((x + y) / S) * Math.PI * 2 + sw[k] * 4) * 0.12);
    t.px(x, y, gloss(AMBER, v), Math.round(140 + v * 80));
  }
  const th = branches(r, { n: 2, len: 20, wiggle: 0.7, fork: 0.1 });
  for (let k = 0; k < N; k++) if (th.m[k]) t.px(k & W, k >> 5, mixc(C('#3a1206'), C('#6a2410'), f[k]), 228);
  for (const [bx, by, s] of scatter(r, 9)) {
    const rad = 0.9 + s * 1.7;
    for (let y = Math.floor(by - rad - 1); y <= Math.ceil(by + rad + 1); y++) for (let x = Math.floor(bx - rad - 1); x <= Math.ceil(bx + rad + 1); x++) {
      const d = Math.hypot(x + 0.5 - bx, y + 0.5 - by);
      if (d > rad + 0.4) continue;
      if (d < rad - 0.7) { t.over(x, y, C('#ffe9b8'), 0.18); t.setA(x, y, Math.round(t.a(x, y) * 0.62)); }
      else { const lit = (bx - x) + (by - y) > 0; t.over(x, y, lit ? C('#fff0c8') : C('#7a3a0c'), lit ? 0.75 : 0.5); t.setA(x, y, lit ? 235 : 210); }
    }
    t.pw(Math.floor(bx - rad * 0.4), Math.floor(by - rad * 0.4), C('#ffffff'), 240);
  }
  return t;
};
P.hollow_deck = (t, cut) => {
  if (cut !== undefined && cut !== null) return bigCut(t, 'hollow_deck', +cut, deckBig);
  // the deck where it is a step, a slab or a thing's plinth: everything runs along it - a broad polished lip, two cables
  // lying in the hollow under it, two laminae lapping over the next lip. No joint crosses them: it is drawn out, not laid
  const r = t.r, f = fbm(r, 2, 3), fine = vnoise(r, 16), h = new Float32Array(N), z = new Uint8Array(N), ph = [r() * 6.28, r() * 6.28, r() * 6.28, r() * 6.28], turn = Math.PI * 2 / S;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, sw = (n, a) => a * Math.sin((x + 0.5) * turn + ph[n]), at = y + 0.5;          // (each layer sways by itself, so no crest stands over another)
    const e0 = sw(0, 0.45), e1 = 12.5 + sw(1, 0.5), e2 = 21 + sw(2, 0.45), v = at < e0 ? at + S : at;
    if (v < e1) { const u = (v - e0) / (e1 - e0); z[k] = 0; h[k] = 0.6 + 2.0 * Math.sin(Math.PI * Math.pow(clamp(u), 0.8)) ** 0.75; }
    else if (v < e2) {
      const q = (v - e1) / (e2 - e1) * 2, n = q < 1 ? 0 : 1, u = (q - n) * 2 - 1;
      z[k] = 1; h[k] = 0.1 + 1.6 * Math.sqrt(Math.max(0, 1 - u * u)) * (1 - 0.1 * Math.cos((x + 0.5 + n * 3) * turn * 4));
    } else { const q = (v - e2) / (S + e0 - e2) * 2 + sw(3, 0.05), n = q < 1 ? 0 : 1, u = clamp(q - n); z[k] = 2; h[k] = 0.6 + 1.3 * Math.sin(u * 1.75) - 1.0 * (1 - clamp((1 - u) * 5.5 / 1.3)); }
    h[k] += (f[k] - 0.5) * 0.5;
  }
  return hiveShade(t, h, (k) => {
    const v = (z[k] === 1 ? 0.18 : 0.215) + (f[k] - 0.5) * 0.17 + (fine[k] - 0.5) * 0.03;
    return z[k] === 1 ? mixc(gloss(CHITIN, v), gloss(RUBBER, v + 0.05), 0.55) : mixc(gloss(CHITIN, v), gloss(RUBBER, v), 0.2);
  }, { gl: 0.4, p: 26, k: 0.72, amb: 0.44, dif: 0.46, ao: 0.7, floor: 0.08 });
};
P.hollow_grate = (t) => { // a catwalk grate: chitin-black bars in hexagons, open between them
  t.clearAll();
  const w = hexCells(4, t.r), fine = vnoise(t.r, 16), m = new Uint8Array(N);
  for (let k = 0; k < N; k++) if (w.f2[k] - w.f1[k] < 1.9) { m[k] = 1; t.px(k & W, k >> 5, gloss(CHITIN, 0.46 + (fine[k] - 0.5) * 0.12)); }
  rimW(t, m, 1.6, 0.55);
  return t;
};
P.hollow_glass = (t) => { // dark green glass in a thin chitin frame, smoky, a faint web of paler veins in it
  pane(t, C('#0c1410'), C('#1e5236'), 150, { fw: 1, band: 4 });
  const vein = branches(t.r, { n: 2, len: 22, wiggle: 0.5, fork: 0.12 });
  for (let k = 0; k < N; k++) {
    const x = k & W, y = k >> 5;
    if (!vein.m[k] || t.a(x, y) >= 255) continue;
    t.over(x, y, C('#7fe0a4'), 0.32); t.setA(x, y, Math.min(255, t.a(x, y) + 30));
  }
  return t;
};
P.hollow_lamp = (t) => { // a lumen lamp: a tube of light sunk in a socket of ribbed chitin, behind a cage of five hoops
  const r = t.r, f = fbm(r, 3, 3), h = new Float32Array(N), glow = new Float32Array(N), cage = new Uint8Array(N);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, dx = x + 0.5 - 16, dy = Math.max(0, Math.abs(y + 0.5 - 16) - 7), d = Math.hypot(dx, dy);          // from the tube's axis
    const collar = clamp(1 - Math.abs(d - 7.6) / 2.6), rib = 0.5 + 0.5 * Math.cos(((dy > 0 ? Math.atan2(dy, Math.abs(dx)) * 7.6 : y + 0.5) / 3) * Math.PI * 2);
    h[k] = 0.6 + (f[k] - 0.5) * 0.8 + 3.4 * Math.sqrt(1 - (1 - collar) ** 2) * (0.82 + 0.18 * rib) + 1.3 * Math.exp(-(((d - 13) / 1.2) ** 2));
    if (d < 5) { h[k] = 0.5; glow[k] = d < 3 ? 1 - 0.18 * (d / 3) ** 2 : 0.82 * (1 - (d - 3) / 2) + 0.12; }
    else glow[k] = 0.3 * Math.exp(-(d - 5) / 2.4);
    if (d < 5.6 && (y === 5 || y === 10 || y === 15 || y === 16 || y === 21 || y === 26)) { cage[k] = 1; h[k] = 3.2 * Math.sqrt(1 - (d / 6) ** 2) + 0.8; }
  }
  hiveShade(t, h, (k) => gloss(CHITIN, 0.3 + (f[k] - 0.5) * 0.2), { gl: 0.3, k: 0.6, amb: 0.3, dif: 0.7 });
  for (let k = 0; k < N; k++) {
    if (glow[k] <= 0) continue;
    const x = k & W, y = k >> 5, g = glow[k] * (cage[k] ? 0.22 : 1);
    if (glow[k] > 0.35 && !cage[k]) t.px(x, y, mixc(mixc(C('#0f4a26'), HGREEN, smooth(clamp(g * 1.35))), C('#f2fff5'), smooth(clamp((g - 0.72) / 0.26))));
    else t.over(x, y, HGREEN, g);
  }
  return t;
};
P.hollow_vein = (t) => { // a lumen vein on the wall: a short spine whose marrow is light, between two flat collars, a cable from vein to vein
  t.clearAll();
  const r = t.r, f = fbm(r, 4, 2);
  const chit = (x, y, v) => t.px(x, y, gloss(CHITIN, clamp(v + (f[(y & W) * S + (x & W)] - 0.5) * 0.2)));
  for (let y = 0; y < S; y++) { const x = 15 + Math.round(Math.sin((y / S) * Math.PI * 2) * 0.8); chit(x, y, 0.42); chit(x + 1, y, 0.14); }             // the cable (it meets the next vein's)
  for (let y = 4; y < 28; y++) for (let x = 11; x < 21; x++) {
    const d = Math.abs(x + 0.5 - 16), j = (y - 4) % 6, c = Math.abs(j - 2) / 2;                     // four joints of six rows, waisted in the middle
    if (d > (j === 5 ? 4 : 2.2 + 1.8 * c * c)) continue;
    const l = j === 5 ? (d > 2 ? 0.1 : 0.22) : clamp(1.12 - 0.16 * c - d * 0.24);
    t.px(x, y, l > 0.85 ? mixc(HGREEN, C('#f4fff6'), clamp((l - 0.8) * 4)) : mixc(C('#0c2a17'), HGREEN, l));
  }
  for (let q = 1; q <= 4; q++) for (const e of [-1, 1]) for (let i = 0; i < 6; i++) {                // the ribs at each joint, swept down and drawn to a point
    const y = 3 + q * 6 + Math.round((i / 5) ** 1.7 * 3) - 1, x = e < 0 ? 12 - i : 19 + i;
    chit(x, y, 0.7 - i * 0.05); if (i < 4) chit(x, y + 1, 0.12);
  }
  for (const y0 of [1, 28]) for (let y = y0; y < y0 + 3; y++) for (let x = 11; x < 21; x++) chit(x, y, (y === y0 ? 0.66 : y === y0 + 2 ? 0.08 : 0.34) - Math.abs(x - 15.5) * 0.02);   // the collars
  return t;
};
P.hollow_conduit = (t) => { // a lumen conduit (the pipe's box shows columns 10-21): ribbed black chitin round a channel of green light
  const f = fbm(t.r, 2, 2, 0.5, 0.5, 3);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    if (x < 10 || x > 21) { t.px(x, y, gloss(CHITIN, 0.1 + (at(f, x, y) - 0.5) * 0.06)); continue; }
    const u = (x - 9.5) / 12, rib = y & 3;
    if (x >= 14 && x <= 17 && rib !== 0) { t.px(x, y, x === 15 || x === 16 ? mixc(HGREEN, WHITE, rib === 2 ? 0.55 : 0.35) : mixc(C('#13502c'), HGREEN, 0.45)); continue; }
    const v = 0.1 + Math.sin(u * Math.PI) * 0.3 + (1 - u) * 0.16 + (rib === 0 ? 0.22 : rib === 1 ? -0.06 : 0) + (at(f, x, y) - 0.5) * 0.06;
    t.px(x, y, gloss(CHITIN, v));
  }
  return t;
};
P.hollow_bars = (t) => { // a rail or a cage, open enough to look through: two slender rods a block, jointed like a spine, one cord along the top
  t.clearAll();
  const DP = C('#17140f'), TB = C('#4e4334'), IV = C('#97896d');
  for (const cx of [8, 24]) for (let y = 0; y < S; y++) {
    const j = (y + (cx === 8 ? 0 : 8)) & 15, k = j === 7 || j === 8 ? 1 : 0;
    for (let x = cx - 1 - k; x <= cx + k; x++) t.pw(x, y, x === cx - 1 - k ? (k ? IV : TB) : k && x < cx ? TB : DP);
  }
  for (let x = 0; x < S; x++) { const tw = ((x >> 1) + 0) % 3; t.pw(x, 1, tw === 0 ? TB : C('#6b5d48')); t.pw(x, 2, tw === 2 ? DP : C('#2c251c')); }
  return t;
};
// the Seal-Door: black ribs fused edge to edge in a chitin frame, red-black membrane between them (its halves are
// hollow_door_lo / hollow_door_up - never door_*_lower, which P.door would draw as a wooden door); the ribs bow in at the
// top like a gate of teeth, and the lower half carries the green sigil lock only the hive's own open
function sealDoor(t, up) {
  const r = t.r, f = fbm(r, 2, 3), fine = vnoise(r, 16);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) t.px(x, y, gloss(FLESH, 0.18 + (f[y * S + x] - 0.5) * 0.2));
  const m = new Uint8Array(N);
  for (const c0 of [5.5, 11, 16, 21, 26.5]) for (let y = 0; y < S; y++) {
    const c = up ? 16 + (c0 - 16) * (0.62 + 0.38 * smooth(y / 26)) : c0, half = up ? 2 - 0.5 * (1 - smooth(y / 26)) : 2.1;
    for (let x = Math.floor(c - half); x <= Math.ceil(c + half); x++) {
      const u = (x + 0.5 - (c - half)) / (half * 2);
      if (u < 0 || u > 1) continue;
      t.px(x, y, gloss(CHITIN, 0.12 + Math.sin(u * Math.PI) * 0.3 + Math.max(0, 0.35 - u) * 0.6 + (fine[y * S + (x & W)] - 0.5) * 0.06 - ((y + (c0 | 0)) % 6 === 0 ? 0.05 : 0)));
      m[y * S + (x & W)] = 1;
    }
  }
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { // the frame
    if (x > 1 && x < 30 && (up ? y > 1 : true)) continue;
    t.px(x, y, gloss(CHITIN, x < 2 ? 0.42 - x * 0.12 : y < 2 ? 0.46 - y * 0.12 : 0.2));
    m[y * S + x] = 1;
  }
  if (!up) {
    for (let y = 3; y <= 12; y++) for (let x = 2; x <= 29; x++) t.px(x, y, gloss(CHITIN, 0.2 + (y === 3 ? 0.3 : y === 12 ? -0.08 : 0) + (fine[y * S + x] - 0.5) * 0.05));
    const sig = shape();
    sig.ring(16, 7.5, 3.4, 1, 0.65); sig.ellipse(16, 7.5, 0.9, 2.4, 1); sig.rect(8, 7, 11, 8); sig.rect(21, 7, 24, 8);
    hiveGlow(t, sig, { halo: 0.7 });
  } else for (let x = 2; x <= 29; x++) { t.px(x, 29, gloss(CHITIN, 0.45)); t.px(x, 30, mixc(C('#0d2a18'), HGREEN, 0.4)); t.px(x, 31, gloss(CHITIN, 0.1)); }
  return t;
}
P.hollow_door_lo = (t) => sealDoor(t, false);
P.hollow_door_up = (t) => sealDoor(t, true);
P.hollow_spines = (t) => { // a clump of black thorns: curved spines rising from the ground, glossy along one edge, a few tipped with green
  t.clearAll();
  const r = t.r, sh = shape(), tips = [];
  for (const [x0, hgt, lean] of [[5, 20, -0.35], [10, 13, -0.6], [13, 29, 0.12], [18, 24, -0.2], [23, 17, 0.45], [27, 23, 0.25]]) {
    for (let s = 0; s <= hgt; s++) {
      const k = s / hgt, cx = x0 + lean * hgt * k * k, w = 3.6 * (1 - k) + 0.6;
      for (let x = Math.floor(cx - w / 2); x <= Math.ceil(cx + w / 2); x++) if (Math.abs(x + 0.5 - cx) <= w / 2) sh.px(x, 31 - s, 1);
    }
    tips.push([Math.round(x0 + lean * hgt) , 31 - hgt]);
  }
  t.fillShape(sh, (x, y) => gloss(CHITIN, 0.12 + ((31 - y) / 31) * 0.1 + (r() - 0.5) * 0.04));
  rimW(t, sh.m, 2.4, 0.7);
  for (const [x, y] of tips) if (r() < 0.7) { t.px(x, y, mixc(HGREEN, WHITE, 0.2)); t.px(x, y + 1, mixc(C('#0f3a1f'), HGREEN, 0.6)); }
  return t;
};
P.hollow_pad = (t) => { // a harrow pad: hive deck marked with a landing ring of green light, four chevrons pointing in
  hiveDeck(t, { v: 0.28 });
  const sh = shape();
  sh.ring(16, 16, 8.5, 1, 0.8);
  sh.disc(16, 16, 1.6, 1);
  for (const [dx, dy] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) {
    const ex = 16 + dx * 13.5, ey = 16 + dy * 13.5, px = -dy, py = dx;
    sh.stroke(ex - px * 3.2 - dx * 2.2, ey - py * 3.2 - dy * 2.2, ex + dx * 0.6, ey + dy * 0.6, 1.4, 1);
    sh.stroke(ex + px * 3.2 - dx * 2.2, ey + py * 3.2 - dy * 2.2, ex + dx * 0.6, ey + dy * 0.6, 1.4, 1);
  }
  hiveGlow(t, sh, { halo: 0.55, hot: true });
  return t;
};

// -- machines: the conveyor (devices.js moves its treads), the gullet, the ossuary
P.hollow_belt_top = (t) => { // the belt: dark ribbed links of chitin, a faint green seam between them (reads the same either way it runs)
  const fine = vnoise(t.r, 16);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const lx = x & 7, ly = y & 7;
    if (lx === 7 || ly === 7) { t.px(x, y, ly === 7 && lx !== 7 ? mixc(HDARK, HGREEN, 0.16) : HDARK); continue; }
    const e = Math.min(lx, 6 - lx, ly, 6 - ly);
    const v = 0.2 + smooth(e / 2) * 0.14 + (ly === 2 || ly === 4 ? 0.13 : ly === 3 || ly === 5 ? -0.05 : 0) + (lx === 0 || ly === 0 ? 0.16 : 0) - (lx === 6 || ly === 6 ? 0.06 : 0) + (fine[y * S + x] - 0.5) * 0.05;
    t.px(x, y, gloss(CHITIN, v));
  }
  return t;
};
// the belt's edge along the top of a side (its treads notched) and the housing's foot rail
function beltEdge(t) {
  for (let x = 0; x < S; x++) for (let y = 0; y <= 4; y++) t.px(x, y, gloss(CHITIN, y === 0 ? 0.5 : y === 4 ? 0.06 : (x & 3) === 0 ? 0.08 : 0.24));
  for (let x = 0; x < S; x++) { t.px(x, 29, gloss(CHITIN, 0.42)); t.px(x, 30, gloss(CHITIN, 0.2)); t.px(x, 31, HDARK); }
}
P.hollow_belt_side = (t) => { // its side: the belt's edge along the top, the chitin housing with two rollers turning on green axles
  hiveDeck(t, { v: 0.2 });
  beltEdge(t);
  for (const cx of [8, 24]) {
    for (let y = 7; y < 30; y++) for (let x = cx - 7; x <= cx + 7; x++) {
      const d = Math.hypot(x + 0.5 - cx, y + 0.5 - 18);
      if (d > 6.4) continue;
      if (d < 1.6) t.pw(x, y, mixc(HGREEN, WHITE, 0.4 - d * 0.2));
      else if (d < 2.6) t.pw(x, y, mixc(C('#0f3a1f'), HGREEN, 0.5));
      else t.pw(x, y, gloss(CHITIN, 0.18 + ((cx - x) + (18 - y)) / 12 * 0.22 + (d > 5.4 ? 0.12 : 0) - ((Math.atan2(y - 18, x - cx) * 3 / Math.PI + 6) % 1 < 0.15 ? 0.06 : 0)));
    }
  }
  return t;
};
P.hollow_belt_front = (t) => { // the end it carries to: the belt rolling over its drum, the drum's cap with a green heart
  hiveDeck(t, { v: 0.2 });
  beltEdge(t);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 18);
    if (d > 10.5) continue;
    if (d < 2.4) t.px(x, y, mixc(C('#f2fff6'), HGREEN, d / 2.4));
    else if (d < 3.4) t.px(x, y, C('#145a30'));
    else t.px(x, y, gloss(CHITIN, 0.16 + ((16 - x) + (18 - y)) / 20 * 0.26 + (d > 9.4 ? 0.16 : 0)));
  }
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + 0.3; rivet(t, Math.round(16 + Math.cos(a) * 6.4), Math.round(18 + Math.sin(a) * 6.4), CHITIN); }
  return t;
};
P.hollow_gullet_top = (t) => { // the belts' intake from above: a bone rim let into the deck, the plates its blades lie on, a dry shaft of chitin rings stepping down into the dark, a green glint at the bottom (near by, devices.js closes it with an iris of blades)
  hiveDeck(t, { v: 0.22 });
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const dx = x + 0.5 - 16, dy = y + 0.5 - 16, d = Math.hypot(dx, dy);
    if (d > 14.8) continue;                                                      // (the drawn rim, 0.42-0.48 m out, covers the painted one)
    const plate = ((Math.atan2(dy, dx) / (Math.PI * 2) * 9) % 1 + 1) % 1, far = (dx + dy) / (d * 1.415);   // (far: the shaft's wall away from the light, which it falls on)
    if (d > 14) { t.px(x, y, HBONE[Math.max(0, Math.min(4, Math.round(1.8 - 1.6 * far + dith(x, y) * 0.5)))]); continue; }
    if (d > 8.2) { t.px(x, y, plate > 0.9 ? HDARK : gloss(CHITIN, 0.13 + (d > 12 ? 0.1 : 0) + (plate < 0.12 ? 0.08 : 0))); continue; }
    const k = d / 8.2, step = (k * 3.4) % 1;
    t.px(x, y, d < 1.9 ? mixc(C('#1f6a3c'), HDARK, clamp(d / 1.9) ** 1.5) : gloss(CHITIN, clamp(k * k * (0.17 + 0.16 * far) + (step > 0.68 ? 0.2 * k * (0.6 + 0.4 * far) : 0))));
  }
  return t;
};
P.hollow_gullet = (t) => { // its sides: chitin plates braced by two ribs of bone, a seam of green light low down
  P.hollow_carapace(t);
  for (const x0 of [2, 26]) for (let y = 0; y < S; y++) for (let x = x0; x <= x0 + 3; x++) t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(2 + Math.sin(((x - x0 + 0.5) / 4) * Math.PI) * 3.5 - ((y & 3) === 3 ? 1.2 : 0) + dith(x, y) * 0.4)))]);
  const sh = shape(); sh.rect(6, 24, 25, 25);
  hiveGlow(t, sh, { halo: 0.55 });
  return t;
};
// the ossuary (a chest: its box shows columns 2-29, rows 4-31): a bone frame round panels of black chitin
P.hollow_vault = (t) => { // the sides: bone pillars at the corners and bands along the lip and foot, ribs of bone on the chitin between
  P.hollow_carapace(t);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const pillar = x <= 5 || x >= 26, band = (y >= 4 && y <= 6) || y >= 28, rib = (x === 11 || x === 12 || x === 19 || x === 20) && y > 6 && y < 28;
    if (!pillar && !band && !rib) continue;
    const u = pillar ? (x <= 5 ? (x - 2) / 4 : (x - 26) / 4) : band ? (y >= 28 ? (y - 28) / 4 : (y - 4) / 3) : (x === 11 || x === 19 ? 0.2 : 0.8);
    t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(2 + Math.sin(clamp(u) * Math.PI) * 4 - ((pillar ? y : x) % 5 === 0 ? 1 : 0) + dith(x, y) * 0.4)))]);
  }
  return t;
};
P.hollow_vault_top = (t) => { // the lid: black chitin with a spine of bone knuckles along it, a rim of bone
  P.hollow_carapace_top(t);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const rim = x <= 3 || x >= 28 || y <= 3 || y >= 28;
    const spine = Math.abs(y + 0.5 - 16) < 2.6 - ((x & 3) === 3 ? 0.8 : 0);
    if (rim) t.px(x, y, HBONE[Math.max(0, Math.min(6, Math.round(3 + (x <= 3 || y <= 3 ? 1.5 : -1) + dith(x, y) * 0.4)))]);
    else if (spine) t.px(x, y, HBONE[Math.max(1, Math.min(7, Math.round(5 - (y + 0.5 - 16) * 0.9 + dith(x, y) * 0.4)))]);
  }
  return t;
};
P.hollow_vault_front = (t) => { // its front: the same, a plate of bone in the middle holding the green sigil lock
  P.hollow_vault(t);
  for (let y = 9; y <= 20; y++) for (let x = 10; x <= 21; x++) t.px(x, y, HBONE[Math.max(1, Math.min(6, Math.round(4 - (x - 10) * 0.12 - (y - 9) * 0.12 + dith(x, y) * 0.5)))]);
  t.bevel(10, 9, 21, 20, 1.15, 0.7);
  const sig = shape(); sig.ring(15.5, 14.5, 3.6, 1, 0.65); sig.ellipse(15.5, 14.5, 0.9, 2.4, 1);
  for (let k = 0; k < N; k++) if (sig.m[k]) { const x = k & W, y = k >> 5; t.mul(x, y, 0.4); }
  hiveGlow(t, sig, { halo: 0.45 });
  return t;
};

// -- the device anchors: P.hdev_top(t, kind) / P.hdev_side(t, kind). Most are carpets under the device's own mesh: the top
// is a socket plate - a ring of bone round black chitin - wearing the kind's sigil in lumen green, the sides (two rows of
// them seen) a chitin edge with its seam. The loom's stool, the memory chair, the dynamo's axle and the skin vat (cubes)
// are drawn as what they are; the cradle and the vine hang on cords in columns 15-16 (the chain's box), the rest of their
// side texture a picture of the device for its item icon (never seen in the world). The factory's anchors that are no
// carpets (HDEV_BODY) are a column, a stool or a chair of bone with the kind's sigil let into it.
const HDEV_SIGIL = {
  berth(sh) { // a coffin pod, banded
    sh.disc(16, 10, 5.2, 1); sh.disc(16, 22, 5.2, 1); sh.rect(11, 10, 20, 22, 1);
    sh.disc(16, 10, 3.7, 0); sh.disc(16, 22, 3.7, 0); sh.rect(13, 10, 18, 22, 0);
    for (const y of [12, 16, 20]) sh.rect(13, y, 18, y, 1);
  },
  frame(sh) { // a ribcage opened outward, the gland's bulb above it
    sh.rect(15, 10, 16, 27, 1);
    for (let i = 0; i < 3; i++) {
      const y0 = 13 + i * 4.4, w = 7.5 - i * 0.6;
      for (let s = 0; s <= 14; s++) { const k = s / 14, dx = 1 + k * w, dy = -Math.sin(k * Math.PI * 0.85) * 2.6 + k * 3.4; sh.disc(15.5 - dx, y0 + dy, 0.65, 1); sh.disc(15.5 + dx, y0 + dy, 0.65, 1); }
    }
    sh.ring(15.5, 6.2, 3.1, 1, 0.65); sh.disc(15.5, 6.6, 1.2, 1);
  },
  cocoon(sh) { // the back-shell, open: a tower at each side ending in a horn, the spine and its crown of spurs free in the notch between them, a
    // claw from each tower, a band across the hips and one at the shins, roots gripping the ring
    sh.poly([[8.6, 21], [7.4, 17], [6.4, 14], [6.4, 12.6], [8, 12], [9.4, 15], [10.8, 19], [21.2, 19], [22.6, 15], [24, 12], [25.6, 12.6], [25.6, 14], [24.6, 17], [23.4, 21]], 1);
    sh.rect(15, 4, 16, 17, 1); for (const y of [10, 13]) sh.rect(14, y, 17, y, 1);
    for (const m of [0, 1]) for (const [x0, y0, x1, y1] of [[14, 7, 11, 4], [14, 9, 10, 7], [8, 12, 7, 9], [7, 12, 6, 9], [6, 9, 5, 7], [9, 14, 11, 14],
      [9, 23, 6, 26], [12, 23, 10, 28]]) sh.line(m ? 31 - x0 : x0, y0, m ? 31 - x1 : x1, y1, 1);
    sh.rect(5, 17, 26, 17, 1); sh.rect(7, 22, 24, 22, 1);
  },
  loom(sh) { // a weave: threads crossing
    for (const v of [11, 16, 21]) { sh.rect(v - 0.5, 9, v, 23, 1); sh.rect(9, v - 0.5, 23, v, 1); }
  },
  memory(sh) { // an eye under a halo of needles
    sh.poly([[8.5, 17], [12, 13.6], [16, 12.6], [20, 13.6], [23.5, 17], [20, 20.4], [16, 21.4], [12, 20.4]], 1);
    sh.poly([[10.5, 17], [13, 15], [16, 14.3], [19, 15], [21.5, 17], [19, 19], [16, 19.7], [13, 19]], 0);
    sh.disc(16, 17, 2.1, 1);
    for (let i = 0; i < 7; i++) { const a = Math.PI * (1.12 + i * 0.127); sh.stroke(16 + Math.cos(a) * 8.5, 17 + Math.sin(a) * 8.5, 16 + Math.cos(a) * 12, 17 + Math.sin(a) * 12, 1, 1); }
  },
  organ(sh) { // bone pipes rising, the chord's rings above
    [[9, 10], [12.5, 14], [16, 18], [19.5, 14], [23, 10]].forEach(([x, hh]) => sh.rect(x - 1, 25 - hh, x, 25, 1));
    sh.rect(7, 26, 25, 26, 1);
    for (const R0 of [14, 17.5]) for (let i = 0; i <= 18; i++) { const a = -Math.PI / 2 + (i / 18 - 0.5) * 1.3; sh.px(16 + Math.cos(a) * R0, 25 + Math.sin(a) * R0, 1); }
  },
  dynamo(sh) { // a wheel: rim, hub, six spokes
    sh.ring(16, 16, 10, 1, 0.85); sh.disc(16, 16, 2.4, 1);
    for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; sh.stroke(16 + Math.cos(a) * 3, 16 + Math.sin(a) * 3, 16 + Math.cos(a) * 9.5, 16 + Math.sin(a) * 9.5, 1, 1); }
  },
  maw(sh) { // a jaw: an arch of ribs with its teeth turned in
    for (let i = 0; i <= 28; i++) { const a = Math.PI + (i / 28) * Math.PI; sh.disc(16 + Math.cos(a) * 10, 21 + Math.sin(a) * 12, 0.8, 1); }
    sh.rect(5, 21, 27, 22, 1);
    for (let i = 1; i < 8; i++) { const a = Math.PI + (i / 8) * Math.PI; sh.stroke(16 + Math.cos(a) * 9.4, 21 + Math.sin(a) * 11.4, 16 + Math.cos(a) * 6.8, 21 + Math.sin(a) * 8.6, 1.1, 1); }
  },
  echo(sh) { // a bell, its echo spreading on either side
    sh.poly([[16, 7], [19, 9.5], [20, 17], [23, 23], [9, 23], [12, 17], [13, 9.5]], 1);
    sh.poly([[16, 9.2], [17.6, 10.6], [18.4, 17.4], [20.4, 21.6], [11.6, 21.6], [13.6, 17.4], [14.4, 10.6]], 0);
    sh.disc(16, 25, 1.4, 1);
    for (const s of [-1, 1]) for (const R0 of [11, 14]) for (let i = -3; i <= 3; i++) { const a = (s > 0 ? 0 : Math.PI) + i * 0.16; sh.px(16 + Math.cos(a) * R0, 16 + Math.sin(a) * R0, 1); }
  },
  rest(sh) { // a closed eye: sleep
    for (let i = 0; i <= 16; i++) { const a = (i / 16) * Math.PI; sh.disc(16 + Math.cos(a) * 8, 13 + Math.sin(a) * 5, 0.75, 1); }
    for (const x of [10, 13, 16, 19, 22]) sh.stroke(x, 18.5, x - 0.8 * Math.sign(x - 16), 21, 0.9, 1);
  },
  nexus(sh) { // the Cantor's ring of glyphs: two rings, the glyph ticks between, the slit eye at its heart
    sh.ring(16, 16, 11.5, 1, 0.7); sh.ring(16, 16, 6.5, 1, 0.6);
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, l = i % 3 === 0 ? 3.6 : 2; sh.stroke(16 + Math.cos(a) * (10.8 - l), 16 + Math.sin(a) * (10.8 - l), 16 + Math.cos(a) * 10.6, 16 + Math.sin(a) * 10.6, 1, 1); }
    sh.ellipse(16, 16, 1.4, 3.6, 1);
  },
  // the factory's 33 (docs/hollow-kinds/), in the registry's order
  carousel(sh) { // six plates round a hub, the pawl that lets the wheel swing a notch at a time over them
    sh.ring(16, 17, 5, 1, 0.6); sh.disc(16, 17, 2.1, 1); sh.disc(16, 17, 0.8, 0);
    for (let i = 0; i < 6; i++) {
      const a = i * Math.PI / 3, c = Math.cos(a), s = Math.sin(a), q = (r, w) => [16 + c * r - s * w, 17 + s * r + c * w];
      sh.poly([q(7.4, -2.6), q(10.6, -3.6), q(10.6, 3.6), q(7.4, 2.6)], 1); sh.disc(16 + c * 9, 17 + s * 9, 0.75, 0);
    }
    sh.poly([[14, 2], [18, 2], [16.6, 6.4], [15.4, 6.4]], 1);
  },
  tally(sh) { // a tall drum on its spindle, rows of vials round it
    sh.stroke(16, 1.6, 16, 4.6, 1.2, 1); sh.stroke(16, 27.4, 16, 30.4, 1.2, 1);
    sh.ellipse(16, 7, 8, 2.7, 1); sh.ellipse(16, 7, 6.6, 1.5, 0); sh.rect(8, 7, 8, 25, 1); sh.rect(23, 7, 23, 25, 1);
    for (let i = 0; i <= 20; i++) { const a = (i / 20) * Math.PI; sh.disc(16 + Math.cos(a) * 7.5, 25 + Math.sin(a) * 2.6, 0.6, 1); }
    for (let r = 0; r < 4; r++) for (let i = 0; i < (r % 2 ? 4 : 5); i++) sh.rect(10 + i * 3 + (r % 2 ? 1 : 0), 11 + r * 4 + (i === 0 || i === 4 - (r % 2) ? 0 : 1), 10 + i * 3 + (r % 2 ? 1 : 0), 12 + r * 4 + (i === 0 || i === 4 - (r % 2) ? 0 : 1), 1);
  },
  shelfward(sh) { // two shelves of five tall niches, each behind its bars
    for (const y0 of [3, 17]) {
      for (let i = 0; i <= 5; i++) sh.rect(3 + i * 5, y0 + 1, 3 + i * 5, y0 + 11, 1);
      for (let i = 0; i < 5; i++) { sh.rect(4 + i * 5, y0, 7 + i * 5, y0, 1); for (const y of [4, 7]) sh.rect(4 + i * 5, y0 + y, 7 + i * 5, y0 + y, 1); }
      sh.rect(3, y0 + 11, 28, y0 + 11, 1);
    }
  },
  censer(sh) { // an urn with gills on its chain, three curls of vapour sinking from it
    for (const y of [1.9, 5.1]) sh.ring(16, y, 1.5, 1, 0.55);
    sh.poly([[13, 7.4], [19, 7.4], [22, 10.4], [10, 10.4]], 1); sh.poly([[9, 11.4], [23, 11.4], [22, 15.4], [18.4, 18.6], [13.6, 18.6], [10, 15.4]], 1); sh.rect(14, 18, 17, 20, 1);
    for (const x of [11, 13, 15, 17, 19, 21]) sh.rect(x === 21 ? 20 : x, 13, x === 21 ? 20 : x, x < 12 || x > 19 ? 14 : 16, 0);
    for (const [x, d] of [[8.4, -1], [16, 1], [23.6, 1]]) for (let i = 0; i <= 24; i++) { const k = i / 24; sh.disc(x + d * Math.sin(k * Math.PI * 2) * 1.9, (x === 16 ? 22 : 20) + k * 8, 0.75, 1); }
  },
  carillon(sh) { // a ring with bells hung round it, each shorter than the last
    sh.stroke(16, 1, 16, 4, 1.3, 1); sh.ellipse(16, 7, 13, 3.4, 1); sh.ellipse(16, 7, 11, 1.8, 0);
    [[4, 8, 29], [9, 10, 26], [14, 11, 22], [19, 11, 18], [24, 10, 14]].forEach(([x, y0, y1]) => { sh.rect(x, y0, x + 2, y1, 1); sh.rect(x + 1, y1 - 2, x + 1, y1, 0); });
  },
  lavage(sh) { // arch behind arch of ribs, the lit floor running away under them
    for (const [w, top, foot, b] of [[11, 4, 25, 1.7], [7, 9.4, 21.6, 1.3], [4, 13, 19, 1]]) for (let i = 0; i <= 40; i++) {
      const k = i / 40, a = Math.PI * (1 + k); sh.disc(16 + Math.cos(a) * w, top + w * 0.9 + Math.sin(a) * w * 0.9, b / 2, 1);
      sh.disc(16 - w, top + w * 0.9 + (foot - top - w * 0.9) * k, b / 2, 1); sh.disc(16 + w, top + w * 0.9 + (foot - top - w * 0.9) * k, b / 2, 1);
    }
    sh.rect(12, 21, 19, 21, 1); sh.rect(10, 24, 21, 24, 1); sh.rect(6, 27, 25, 27, 1); sh.rect(8, 28, 23, 28, 1);
  },
  drover(sh) { // the thing itself: a hub with six bent legs
    sh.ellipse(16, 14, 3.8, 3.2, 1); sh.ellipse(16, 14, 1.8, 0.8, 0); sh.ring(16, 14, 5, 1, 0.5);
    for (const s of [-1, 1]) for (const [kx, ky, fx, fy] of [[8, 5.5, 12, 11.5], [10.4, 11.4, 12.4, 21], [6.8, 19, 7.4, 28]]) { sh.stroke(16 + s * 4, 14 + (ky - 14) * 0.35, 16 + s * kx, ky, 1.7, 1); sh.stroke(16 + s * kx, ky, 16 + s * fx, fy, 1.1, 1); sh.disc(16 + s * kx, ky, 1.2, 1); }
  },
  consoler(sh) { // two side by side on one bench, the second of them hollow; a hand laid over a hand
    for (const [x, hollow] of [[9.4, 0], [22.6, 1]]) {
      sh.ellipse(x, 7.6, 3.6, 4.4, 1); sh.poly([[x - 6, 26], [x - 5.4, 17], [x - 2.6, 13.4], [x + 2.6, 13.4], [x + 5.4, 17], [x + 6, 26]], 1);
      if (hollow) { sh.ellipse(x, 7.6, 2.3, 3.1, 0); sh.poly([[x - 4.7, 25], [x - 4.1, 17.6], [x - 1.9, 14.8], [x + 1.9, 14.8], [x + 4.1, 17.6], [x + 4.7, 25]], 0); }
    }
    for (const [w, v] of [[3.4, 0], [1.6, 1]]) for (let i = 0; i <= 30; i++) { const a = Math.PI * (i / 30); sh.disc(16 + Math.cos(a) * 5.6, 18.4 + Math.sin(a) * 4, w / 2, v); }
    sh.rect(3, 27, 28, 28, 1);
  },
  mimic(sh) { // an oval glass, a fine veil of lines standing in it
    sh.ellipse(16, 16, 9, 12.6, 1); sh.ellipse(16, 16, 7.6, 11.2, 0);
    for (const [x, a, b] of [[11, 11, 21], [13, 8, 15], [13, 18, 25], [16, 7, 25], [19, 7, 13], [19, 16, 24], [21, 11, 21]]) sh.rect(x, a, x, b, 1);
    for (const y of [2.6, 29.4]) sh.disc(16, y, 1.5, 1);
  },
  lexicon(sh) { // a horn's bell opening over a small tray, and a stolen key on the tray
    for (let y = 1; y <= 15; y++) { const k = (y - 1) / 14, w = 1 + k * 1.2 + 7.6 * k ** 3.4; sh.rect(Math.round(16 - w), y, Math.round(15 + w), y, 1); }
    sh.ellipse(16, 16.4, 10.8, 2.3, 1); sh.ellipse(16, 16.7, 8.8, 1.2, 0);
    sh.ring(11, 23, 2, 1, 0.65); sh.rect(13, 22, 21, 23, 1); sh.rect(18, 24, 18, 25, 1); sh.rect(21, 24, 21, 25, 1);
    for (let i = 0; i <= 40; i++) { const k = i / 20 - 1; sh.disc(16 + k * 10, 29 - k * k * 3, 0.8, 1); }
  },
  ignition(sh) { // a spire twisted like rope between two globes, a bolt standing on it
    for (const p of [0, Math.PI]) for (let i = 0; i <= 70; i++) { const k = i / 70; sh.disc(16 + Math.sin(k * 8.2 + p) * (5 - k * 4.4), 28 - k * 14, 1.2 - k * 0.3, 1); }
    sh.rect(10, 28, 21, 29, 1); sh.poly([[20.4, 0.8], [11.4, 7.4], [15.6, 7.8], [13.6, 13.4], [21.4, 6.2], [17, 5.8]], 1);
    for (const x of [5.6, 26.4]) { sh.ring(x, 16.6, 2.5, 1, 0.65); sh.disc(x, 16.6, 0.8, 1); sh.stroke(x, 19.6, x, 28.4, 1.6, 1); }
  },
  lung(sh) { // two sacs of membrane in a cage of ribs
    sh.stroke(16, 2, 16, 9, 2, 1); sh.stroke(16, 8.6, 12.6, 11.4, 1.6, 1); sh.stroke(16, 8.6, 19.4, 11.4, 1.6, 1);
    for (const s of [-1, 1]) {
      sh.poly([[16 + s * 1.7, 13.4], [16 + s * 3.6, 10], [16 + s * 6.2, 11.4], [16 + s * 8.4, 17.4], [16 + s * 8.6, 25], [16 + s * 5.4, 25.8], [16 + s * 1.7, 22]], 1);
      sh.stroke(16 + s * 3.8, 12.6, 16 + s * 6.4, 23, 0.8, 0); sh.stroke(16 + s * 4.7, 16.4, 16 + s * 2.9, 20, 0.8, 0);
      for (const y of [6, 11, 16, 21, 26]) { const w = 12.6 - Math.abs(y - 17) ** 2 * 0.045; sh.stroke(16 + s * (w - 2.6), y - 1.6, 16 + s * w, y, 1.3, 1); sh.stroke(16 + s * w, y, 16 + s * (w + 0.2), y + 2, 1.3, 1); }
    }
  },
  orrery(sh) { // three rings turning through each other, a woman's place at the middle
    for (let r = 0; r < 3; r++) { const b = r * Math.PI / 3 + 0.26, cb = Math.cos(b), sb = Math.sin(b); for (let i = 0; i < 110; i++) { const a = (i / 110) * Math.PI * 2, u = Math.cos(a) * 12, v = Math.sin(a) * 4.8; sh.disc(16 + u * cb - v * sb, 16 + u * sb + v * cb, 0.6, 1); } const u = 12 * cb, v = 12 * sb; sh.disc(16 + u * (r % 2 ? -1 : 1), 16 + v * (r % 2 ? -1 : 1), 1.7, 1); }
    sh.disc(16, 16, 2.3, 1);
  },
  spinneret(sh) { // two spindles in their frame, the silk twisted between them
    for (const x of [6.5, 25.5]) { sh.stroke(x, 3, x, 29, 1.2, 1); sh.poly([[x, 6.4], [x + 3.4, 12], [x + 3.4, 20], [x, 25.6], [x - 3.4, 20], [x - 3.4, 12]], 1); for (const y of [11.4, 14.6, 17.8, 21]) sh.stroke(x - 3, y + 1, x + 3, y - 1, 0.7, 0); }
    sh.rect(5, 3, 26, 3, 1); sh.rect(5, 29, 26, 29, 1);
    for (const p of [0, Math.PI]) for (let i = 0; i <= 60; i++) { const k = i / 60; sh.disc(10 + k * 12, 16 + Math.sin(k * Math.PI * 2 + p) * 3.6, 0.75, 1); }
  },
  thorn(sh) { // a twisted trunk, its claw of a branch curled over, two thorns on its back
    for (let i = 0; i <= 50; i++) { const k = i / 50; sh.disc(13.4 + Math.sin(k * 5.2) * 1.9 + k * 1.6, 29 - k * 21, 2.5 - k * 0.9, 1); }
    for (let i = 0; i <= 40; i++) { const a = -Math.PI * 0.92 + (i / 40) * Math.PI * 1.18; sh.disc(20 + Math.cos(a) * 6, 9.6 + Math.sin(a) * 6, 1.6 - (i / 40) * 1.1, 1); }
    sh.poly([[12.4, 21.6], [4.4, 16.4], [12, 18.4]], 1); sh.poly([[13.4, 13.4], [6, 7.4], [14, 10.4]], 1); sh.poly([[16, 24], [23.4, 21], [16.4, 21]], 1);
    for (const y of [25.4, 20.6, 15.8]) sh.stroke(12, y + 0.8, 16.4, y - 0.8, 0.7, 0); sh.disc(23.4, 18.6, 1, 1); sh.disc(23.4, 22.6, 0.6, 1);
  },
  bellows(sh) { // a sleeve of ribbed segments, swelling and closing
    [[5.4, 5.4], [9.2, 7.8], [13, 9.8], [16.8, 10.8], [20.6, 9.8], [24.4, 7.8]].forEach(([y, w]) => { sh.ellipse(16, y + 1.2, w, 2.5, 1); sh.ellipse(16, y + 0.6, w - 1.3, 1.5, 0); });
    sh.rect(13, 1, 18, 3, 1); sh.rect(12, 28, 19, 29, 1); sh.stroke(16, 5, 16, 26, 0.9, 1);
  },
  bloom(sh) { // five flasks under an arch of root
    for (let i = 0; i <= 50; i++) { const a = Math.PI * (1 + i / 50); sh.disc(16 + Math.cos(a) * 12, 13.4 + Math.sin(a) * 9.4, 1.1 + Math.sin((i / 50) * Math.PI) * 0.4, 1); }
    [[5.6, 14, 19], [10.6, 7.6, 21.6], [16, 5, 23.4], [21.4, 7.6, 21.6], [26.4, 14, 19]].forEach(([x, y0, y], i) => { sh.stroke(x, y0, x, y - 3, 0.7, 1); sh.disc(x, y, 2.4, 1); sh.rect(Math.round(x - 1), Math.round(y - 4), Math.round(x), Math.round(y - 3), 1); sh.disc(x + 0.2, y + 0.3, i % 2 ? 0.7 : 1.1, 0); });
  },
  orchard(sh) { // a tree of tubes, six fruits hanging from it
    sh.poly([[14.6, 30], [15, 13], [17, 13], [17.4, 30]], 1); sh.stroke(16, 27.6, 10.6, 30, 1.2, 1); sh.stroke(16, 27.6, 21.4, 30, 1.2, 1);
    for (const s of [-1, 1]) [[11.4, 9.4, 15.6], [7.6, 6, 20.4], [3.4, 3.4, 12.6]].forEach(([w, top, y]) => {
      for (let i = 0; i <= 24; i++) { const k = i / 24; sh.disc(16 + s * w * Math.sin(k * Math.PI / 2), 14 - (14 - top) * Math.sin(k * Math.PI * 0.86) * 1.05, 0.65, 1); }
      const yb = 14 - (14 - top) * Math.sin(Math.PI * 0.86) * 1.05; sh.stroke(16 + s * w, yb, 16 + s * w, y - 1.6, 0.7, 1); sh.disc(16 + s * w, y, 2, 1); sh.px(15.4 + s * w, y - 1, 0);
    });
  },
  arbour(sh) { // an arch of ribs, five jointed fingers hanging from it over a sloped board
    for (let i = 0; i <= 60; i++) { const a = Math.PI * (1 + i / 60); sh.disc(16 + Math.cos(a) * 12.4, 13 + Math.sin(a) * 10.6, 1.35, 1); }
    for (const x of [3.6, 28.4]) sh.stroke(x, 13, x, 28, 2.2, 1);
    [[8, 6, 12, 17], [12, 4, 10, 18], [16, 3, 13, 21], [20, 4, 10, 18], [24, 6, 12, 17]].forEach(([x, y0, ym, y1]) => { sh.rect(x, y0, x, y1, 1); sh.rect(x - 1, ym, x + 1, ym + 1, 1); sh.px(x + (x < 16 ? 1 : x > 16 ? -1 : 0), y1 + 1, 1); });
    sh.stroke(7.4, 27.4, 24.6, 24.4, 1.9, 1);
  },
  inmost(sh) { // the hive's heart: a lumpen muscle with its vessels, bound in chitin
    sh.ellipse(14.6, 18.4, 7.6, 7.4, 1); sh.ellipse(19.4, 15.8, 6.2, 5.8, 1); sh.poly([[8, 21], [22.6, 19.4], [17.4, 26.4], [12.6, 29.4], [9.6, 26.4]], 1);
    for (let i = 0; i <= 24; i++) { const a = Math.PI * (1.05 + (i / 24) * 0.95); sh.disc(19.6 + Math.cos(a) * 4.2, 6.6 + Math.sin(a) * 3.6, 1.35, 1); }
    sh.stroke(15.4, 6.6, 15, 12, 2.8, 1); sh.stroke(23.8, 7, 24.6, 10, 1.6, 1); sh.stroke(10.6, 5, 11.4, 12, 2.2, 1); sh.stroke(7, 9.4, 9.6, 13.6, 1.6, 1);
    for (const [x0, y0, x1, y1, x2, y2] of [[7, 17.6, 14.6, 20.4, 25, 14.4], [8.6, 23.6, 14, 25, 21.4, 21.2]]) { sh.stroke(x0, y0, x1, y1, 1.1, 0); sh.stroke(x1, y1, x2, y2, 1.1, 0); }
    sh.stroke(16.8, 12.4, 18.6, 17.4, 0.8, 0); sh.stroke(12.4, 13.4, 11.4, 17.4, 0.8, 0);
  },
  lattice(sh) { // a globe of glyphs held in six fingers
    sh.ring(16, 16, 4.6, 1, 0.6); sh.ellipse(16, 16, 1.6, 4.6, 1); sh.ellipse(16, 16, 0.7, 3.6, 0); sh.rect(12, 16, 19, 16, 1);
    for (let i = 0; i < 6; i++) { const a0 = i * Math.PI / 3 + 0.3; for (let j = 0; j <= 26; j++) { const k = j / 26, a = a0 + k * 0.75, r = 12.8 - k * 5.4; sh.disc(16 + Math.cos(a) * r, 16 + Math.sin(a) * r, 1.45 - k * 0.95, 1); } }
  },
  murmur(sh) { // a ribbed cowl from the side, the horn before its open face, its vein going down into the wall
    for (const [r, w] of [[10.4, 1.5], [5.4, 0.9]]) for (let i = 0; i <= 60; i++) { const a = Math.PI * (0.5 + (i / 60) * 1.08); sh.disc(12.6 + Math.cos(a) * r, 14 + Math.sin(a) * r, w, 1); }
    for (let i = 0; i < 4; i++) { const a = Math.PI * (0.62 + i * 0.27); sh.stroke(12.6 + Math.cos(a) * 5.4, 14 + Math.sin(a) * 5.4, 12.6 + Math.cos(a) * 10.4, 14 + Math.sin(a) * 10.4, 1, 1); }
    for (let x = 17; x <= 25; x++) { const w = 1 + 5.2 * ((25 - x) / 8) ** 2; sh.rect(x, Math.round(14 - w), x, Math.round(13 + w), 1); }
    sh.ellipse(16.8, 14, 1.8, 6.8, 1); sh.ellipse(16.4, 14, 0.8, 5, 0); sh.stroke(25, 14, 27, 16.4, 1.8, 1); sh.stroke(27, 16.4, 27, 28.6, 1.8, 1);
  },
  galvanic(sh) { // a stack of discs, the current they give, eight cells in a row
    for (let i = 0; i < 4; i++) { sh.ellipse(16, 4.4 + i * 3.3, 6.4, 1.5, 1); if (i < 3) sh.rect(15, 5 + Math.round(i * 3.3), 16, 7 + Math.round(i * 3.3), 1); }
    sh.stroke(16, 14.4, 16, 18, 1.2, 1); sh.rect(4, 18, 27, 18, 1);
    for (let i = 0; i < 8; i++) { const x = 3 + i * 3 + (i > 3 ? 1 : 0); sh.rect(x + 1, 19, x + 1, 20, 1); sh.rect(x, 21, x + 1, 27, 1); sh.px(x, 23, 0); }
  },
  stepmill(sh) { // a drum with paddles for steps, the rail over it
    sh.rect(5, 3, 26, 4, 1); sh.rect(5, 5, 6, 8, 1); sh.rect(25, 5, 26, 8, 1);
    sh.ring(16, 19, 7.2, 1, 0.85); sh.disc(16, 19, 1.9, 1);
    for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 + 0.16, b = a + 0.2; sh.stroke(16 + Math.cos(a) * 7.4, 19 + Math.sin(a) * 7.4, 16 + Math.cos(b) * 10.8, 19 + Math.sin(b) * 10.8, 1.6, 1); if (i % 2) sh.stroke(16 + Math.cos(a) * 2, 19 + Math.sin(a) * 2, 16 + Math.cos(a) * 6.6, 19 + Math.sin(a) * 6.6, 0.7, 1); }
  },
  galley(sh) { // a ribbed hull seen from the end, an oar through it
    for (const [w, d, b] of [[12, 14, 1.2], [8.4, 11, 0.55], [4.8, 8, 0.55]]) for (let i = 0; i <= 50; i++) { const k = i / 25 - 1; sh.disc(16 + k * w, 12 + d * (1 - k * k), b, 1); }
    sh.rect(15, 12, 16, 29, 1); sh.stroke(4, 11.6, 28, 11.6, 1.2, 1);
    sh.stroke(6.4, 2.4, 22.6, 22.4, 3, 0); sh.stroke(5, 1.6, 23.4, 23.6, 1.4, 1); sh.poly([[21.6, 21], [24, 19.6], [29.4, 27.4], [27, 30], [23.4, 27.4]], 1); sh.disc(5, 2, 1.5, 1);
  },
  yoke(sh) { // a long beam rocking on a skull, a yoke at each end of it
    sh.stroke(3.6, 6.6, 28.4, 12.4, 2.6, 1);
    for (const [x, y] of [[5, 7], [27, 12]]) for (let i = 0; i <= 16; i++) { const a = Math.PI * (i / 16); sh.disc(x + Math.cos(a) * 2.7, y + 2.6 + Math.sin(a) * 3.4, 0.7, 1); }
    sh.ellipse(16, 18, 6, 5.6, 1); sh.poly([[11.6, 20], [20.4, 20], [18.6, 28.6], [13.4, 28.6]], 1);
    sh.ellipse(13.4, 18.4, 1.6, 1.9, 0); sh.ellipse(18.6, 18.4, 1.6, 1.9, 0); sh.poly([[16, 20.6], [17.2, 23], [14.8, 23]], 0); sh.rect(14, 25, 14, 28, 0); sh.rect(17, 25, 17, 28, 0);
  },
  palate(sh) { // the gut's coil, a small cup held out from it
    for (let i = 0; i <= 150; i++) { const k = i / 150, a = 0.5 + k * Math.PI * 4.3, r = 1.4 + k * 9.2; sh.disc(14 + Math.cos(a) * r, 13.4 + Math.sin(a) * r, 0.85 + k * 0.5, 1); }
    sh.poly([[20.4, 23.4], [29, 23.4], [27.6, 27], [25.6, 28.4], [23.8, 28.4], [21.8, 27]], 1); sh.rect(22, 24, 26, 24, 0); sh.stroke(24.7, 28, 24.7, 30, 1.2, 1);
  },
  somnarium(sh) { // four beds side by side, the waves of one dream over them
    for (let i = 0; i < 4; i++) { const x = 4 + i * 6.4; sh.rect(Math.round(x), 16, Math.round(x) + 4, 28, 1); sh.rect(Math.round(x) + 1, 17, Math.round(x) + 3, 18, 0); sh.rect(Math.round(x) + 2, 21, Math.round(x) + 2, 26, 0); }
    for (const [r, w] of [[5, 0.65], [8.6, 0.6], [12.2, 0.55]]) for (let i = 0; i <= 50; i++) { const a = Math.PI * (1.1 + (i / 50) * 0.8); sh.disc(16 + Math.cos(a) * r, 14.6 + Math.sin(a) * r, w, 1); }
  },
  mindseye(sh) { // a slab of resin, the plan her mind is drawing on it left half done
    sh.poly([[8, 3], [25, 2], [26, 28], [7, 29]], 1); sh.poly([[9.4, 4.4], [23.7, 3.6], [24.6, 26.6], [8.4, 27.6]], 0);
    sh.ring(16, 12, 4.4, 1, 0.6); sh.disc(16, 12, 1.3, 1); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + 0.5; sh.stroke(16 + Math.cos(a) * 5, 12 + Math.sin(a) * 5, 16 + Math.cos(a) * 6.4, 12 + Math.sin(a) * 6.4, 1, 1); }
    sh.stroke(16, 17, 16, 21, 0.8, 1); sh.stroke(16, 21, 11.4, 21, 0.8, 1); sh.stroke(11.4, 21, 11.4, 24.6, 0.8, 1); sh.stroke(16, 21, 19.4, 21, 0.8, 1); for (const [x, y] of [[21, 22], [22, 24]]) sh.px(x, y, 1);
  },
  mirrorhands(sh) { // two sleeves of glass side by side, the fingers' threads running up in them
    for (const x of [9, 23]) {
      sh.rect(x - 5, 7, x - 5, 26, 1); sh.rect(x + 4, 7, x + 4, 26, 1); for (let i = 0; i <= 20; i++) { const a = Math.PI * (1 + i / 20); sh.disc(x + Math.cos(a) * 4.6, 7 + Math.sin(a) * 3.8, 0.6, 1); sh.disc(x + Math.cos(a) * 4.6, 26 - Math.sin(a) * 2.6, 0.6, 1); }
      [[-3, 13], [-1, 8], [1, 7], [3, 10]].forEach(([d, y]) => { sh.rect(x + d - (d > 0 ? 1 : 0), y, x + d - (d > 0 ? 1 : 0), 24, 1); });
      sh.rect(x - 3, 20, x + 2, 21, 1);
    }
    sh.rect(14, 16, 17, 16, 1);
  },
  throatway(sh) { // a ringed throat running in from the side to its iris
    for (const [x, r, w] of [[5.4, 8.4, 0.6], [8.6, 9.2, 0.7], [12, 9.8, 0.8]]) for (let i = 0; i <= 44; i++) { const a = Math.PI * (0.56 + (i / 44) * 0.88); sh.disc(x + 5 + Math.cos(a) * r * 0.62, 16 + Math.sin(a) * r, w, 1); }
    sh.ring(19, 16, 9.4, 1, 0.9); sh.disc(19, 16, 2.4, 1); sh.disc(19, 16, 1.2, 0);
    for (let i = 0; i < 7; i++) { const a0 = i * Math.PI * 2 / 7; for (let j = 0; j <= 14; j++) { const k = j / 14, a = a0 + k * 0.85, r = 8.8 - k * 5.8; sh.disc(19 + Math.cos(a) * r, 16 + Math.sin(a) * r, 0.6, 1); } }
  },
  vigil(sh) { // a woman standing in a tall glass, the lens over it, her light falling on either side
    sh.ellipse(16, 5.6, 7.4, 3.2, 1); sh.ellipse(16, 5.6, 4.6, 1.5, 0); sh.disc(16, 5.6, 1, 1);
    sh.rect(9, 9, 9, 27, 1); sh.rect(22, 9, 22, 27, 1); for (let i = 0; i <= 20; i++) { const a = Math.PI * (i / 20); sh.disc(16 + Math.cos(a) * 6.4, 27 + Math.sin(a) * 2.2, 0.7, 1); }
    sh.ellipse(16, 13.4, 1.9, 2.3, 1); sh.poly([[12.8, 19.6], [14, 16.6], [18, 16.6], [19.2, 19.6], [18, 26], [14, 26]], 1);
    for (const s of [-1, 1]) for (const [y0, y1] of [[9, 7], [14, 14], [19, 21]]) sh.stroke(16 + s * 9.4, y0, 16 + s * 13.4, y1, 0.9, 1);
  },
  ganglion(sh) { // a knot of nerve, its branches running out and forking
    sh.disc(16, 16, 4.9, 1); sh.disc(12.8, 14, 2.4, 1); sh.disc(19.4, 18.6, 2.4, 1);
    for (let i = 0; i <= 40; i++) { const k = i / 40, a = k * Math.PI * 3.4; sh.disc(16 + Math.cos(a) * (0.6 + k * 3.4), 16 + Math.sin(a) * (0.6 + k * 3.4), 0.5, 0); }
    for (let i = 0; i < 7; i++) {
      const a = i * Math.PI * 2 / 7 + 0.35, w = (i % 2 ? 1 : -1) * 0.22, at = (r, d) => [16 + Math.cos(a + d) * r, 16 + Math.sin(a + d) * r];
      const p0 = at(4.6, 0), p1 = at(8.4, w), p2 = at(11, w * 0.4), q1 = at(13.4, w * 0.4 + 0.2), q2 = at(13.4, w * 0.4 - 0.2);
      sh.stroke(...p0, ...p1, 1.4, 1); sh.stroke(...p1, ...p2, 1, 1); sh.stroke(...p2, ...q1, 0.8, 1); sh.stroke(...p2, ...q2, 0.8, 1);
    }
  },
  socket(sh) { // a further place or console of a device: a plug's ring, its four claws, the contact in it
    sh.ring(16, 16, 7, 1, 0.8); sh.disc(16, 16, 2.4, 1); sh.disc(16, 16, 1, 0);
    for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + Math.PI / 4; sh.stroke(16 + Math.cos(a) * 7.4, 16 + Math.sin(a) * 7.4, 16 + Math.cos(a) * 11, 16 + Math.sin(a) * 11, 1.8, 1); }
  },
};
// the socket plate under a device: hive deck, a ring of bone, black chitin inside
function hdevPlate(t, kind) {
  hiveDeck(t, { v: 0.24 });
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const dx = x + 0.5 - 16, dy = y + 0.5 - 16, d = Math.hypot(dx, dy);
    if (d > 14.6) continue;
    if (d > 13.2) t.px(x, y, HBONE[Math.max(1, Math.min(7, Math.round(4 + (-dx - dy) / 7 + dith(x, y) * 0.5)))]);
    else t.px(x, y, gloss(CHITIN, 0.1 + (d / 13.2) * 0.08 + Math.max(0, (-dx - dy) / 28) * 0.06));
  }
  const sh = shape();
  (HDEV_SIGIL[kind] || HDEV_SIGIL.rest)(sh);
  // (a sigil that would run over the bone passes under it; the first devices' feelers and rings of sound do reach over)
  if (!HDEV_OVER.has(kind)) for (let i = 0; i < N; i++) if (Math.hypot((i & W) + 0.5 - 16, (i >> 5) + 0.5 - 16) > 13.2) sh.m[i] = 0;
  hiveGlow(t, sh, { halo: kind === 'nexus' ? 0.85 : hdevHalo(sh), hot: kind === 'nexus' });
}
const HDEV_OVER = new Set(['berth', 'frame', 'cocoon', 'organ', 'maw', 'echo', 'rest', 'nexus']);
// (a sigil of many fine lines glows less round each of them, or the whole plate would be one green disc)
const hdevHalo = (sh) => 0.6 * clamp(1.9 - sh.count() / 220, 0.45, 1);
// the factory's anchors that are no carpets: what they are (their shape in blocks.py) and what shows behind their sigil
const HDEV_BODY = {
  carousel: ['cube', 'chitin'], tally: ['cube', 'glass'], censer: ['cube', 'smoke'], carillon: ['cube', 'chitin'], drover: ['cube', 'chitin'],
  inmost: ['cube', 'flesh'], stepmill: ['cube', 'chitin'], yoke: ['cube', 'chitin'],
  consoler: ['stool', 'resin'], mimic: ['stool', 'smoke'], ignition: ['stool', 'resin'], murmur: ['stool', 'flesh'], galvanic: ['stool', 'chitin'],
  galley: ['stool', 'chitin'], mirrorhands: ['stool', 'glass'], ganglion: ['stool', 'nerve'], socket: ['stool', 'chitin'],
  lexicon: ['chair', 'chitin'], lung: ['chair', 'flesh'], thorn: ['chair', 'flesh'], orchard: ['chair', 'resin'], lattice: ['chair', 'nerve'],
  palate: ['chair', 'flesh'], mindseye: ['chair', 'resin'],
};
const HDEV_STUFF = {
  chitin: [HDARK, CHITIN[4]], flesh: [FLESH[0], FLESH[4]], resin: [C('#160a03'), C('#6a3a10')], glass: [C('#03100d'), C('#1c5246')],
  smoke: [C('#0a0712'), C('#33264c')], nerve: [C('#050918'), C('#24386e')],
};
// the stuff behind a sigil, wherever inside(x, y) says: dark, lit a little from the upper left, a vein here and there
function hdevStuff(t, kind, inside) {
  const [lo, hi] = HDEV_STUFF[HDEV_BODY[kind][1]], f = fbm(t.r, 3, 3);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    if (!inside(x, y)) continue;
    const n = f[y * S + x], v = 0.34 + (31 - x - y) / 150 + (n - 0.5) * 0.5 + (Math.abs(n - 0.5) < 0.025 ? 0.3 : 0);
    t.px(x, y, mixc(lo, hi, clamp(v)));
  }
}
// a kind's sigil drawn small: w pixels wide, its corner at (x0, y0). Each pixel is lit by how much of the mask it covers,
// so that a thin line goes faint and never breaks.
function hdevSmall(t, kind, x0, y0, w, halo = 0.5) {
  const sh = shape(), cov = new Float32Array(N), k = S / w;
  (HDEV_SIGIL[kind] || HDEV_SIGIL.rest)(sh);
  for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
    let n = 0;
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) n += sh.m[Math.floor((y + (j + 0.5) / 4) * k) * S + Math.floor((x + (i + 0.5) / 4) * k)];
    cov[(y0 + y) * S + x0 + x] = n / 16;
  }
  const g = blur(cov, 1), core = mixc(HGREEN, WHITE, 0.55);
  for (let i = 0; i < N; i++) {
    const x = i & W, y = i >> 5, c = cov[i];
    if (g[i] > 0.02) t.over(x, y, HGREEN, clamp(g[i]) * halo);
    if (c > 0.05) t.over(x, y, mixc(HGREEN, core, clamp(c * 2 - 1.1)), clamp(c * 1.55));
  }
}
// a cord hanging in columns 15-16 (the chain's box): fleshy and segmented for the cradle, a glistening vine for the vine
function hangCord(t, kind) {
  for (let y = 0; y < S; y++) {
    const seg = (y % 5) === 4;
    if (kind === 'vine') { t.px(15, y, mixc(C('#5c8a4a'), C('#a8d890'), seg ? 0 : 0.35)); t.px(16, y, seg ? C('#1e3a1a') : C('#2e5a28')); }
    else { t.px(15, y, seg ? C('#5e4a5a') : C('#a08a96')); t.px(16, y, seg ? C('#3a2a3a') : C('#6e5866')); }
  }
}
P.hdev_top = (t, kind) => {
  if (kind === 'cradle' || kind === 'vine') { t.clearAll(); for (const [x, y] of [[15, 15], [16, 15], [15, 16], [16, 16]]) t.px(x, y, kind === 'vine' ? C('#3e6a34') : C('#8a7482')); return t; }
  if (kind === 'loom') { // the stool's seat (its box shows columns and rows 6-25): fused bone, the weave of the loom glowing in it
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const d = Math.max(Math.abs(x + 0.5 - 16), Math.abs(y + 0.5 - 16)); t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(4.6 - d * 0.12 + ((x - y) % 7 === 0 ? -1 : 0) + dith(x, y) * 0.6)))]); }
    t.bevel(6, 6, 25, 25, 1.12, 0.78, 2);
    const sh = shape(); HDEV_SIGIL.loom(sh); hiveGlow(t, sh, { halo: 0.4 });
    return t;
  }
  if (kind === 'memory') { // the chair's seat: pale bone ridged like a cupped palm, the eye of the loom in it
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 18); t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(5 - d * 0.08 + Math.sin(d * 1.3) * 0.9 + dith(x, y) * 0.5)))]); }
    const sh = shape(); HDEV_SIGIL.memory(sh); hiveGlow(t, sh, { halo: 0.4 });
    return t;
  }
  if (kind === 'skinvat') { // the vat seen from above: a rim of chitin, a murky fluid in it, a slow swirl, a bubble or two
    const f = fbm(t.r, 3, 3);
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const rim = Math.min(x, y, W - x, W - y);
      if (rim < 4) { t.px(x, y, gloss(CHITIN, rim === 0 ? 0.42 : rim === 3 ? 0.08 : 0.24)); continue; }
      const v = f[y * S + x];
      t.px(x, y, mixc(mixc(C('#2a3a1a'), C('#6a6a2a'), v), C('#9ac870'), Math.max(0, Math.sin((x - y) * 0.35 + v * 5) - 0.85) * 2));
    }
    for (const [x, y] of [[11, 12], [20, 18], [15, 22]]) { t.ring(x, y, 1.4, C('#c8e0a0'), 0.5); t.px(x - 1, y - 1, WHITE); }
    return t;
  }
  if (kind === 'dynamo') { hiveDeck(t, { v: 0.2 }); const sh = shape(); HDEV_SIGIL.dynamo(sh); hiveGlow(t, sh, { halo: 0.6 }); return t; }
  const body = HDEV_BODY[kind] ? HDEV_BODY[kind][0] : 'carpet';
  if (body === 'stool') { // (the box shows columns and rows 6-25: a seat of fused bone, a round of the machine's own stuff in it)
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const d = Math.max(Math.abs(x + 0.5 - 16), Math.abs(y + 0.5 - 16)), q = Math.hypot(x + 0.5 - 16, y + 0.5 - 16); t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(5 - d * 0.1 + (q > 8.6 && q < 9.8 ? (x + y < 32 ? -2.4 : 1.4) : 0) + dith(x, y) * 0.6)))]); }
    t.bevel(6, 6, 25, 25, 1.12, 0.78, 1);
    hdevStuff(t, kind, (x, y) => Math.hypot(x + 0.5 - 16, y + 0.5 - 16) < 8.7);
    hdevSmall(t, kind, 8, 8, 16);
    return t;
  }
  if (body === 'chair') { // (the seat: bone ridged like a cupped palm, a deep oval of the machine's stuff in the hollow of it)
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const d = Math.hypot(x + 0.5 - 16, y + 0.5 - 17); t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(5.2 - d * 0.08 + Math.sin(d * 1.3) * 0.9 + dith(x, y) * 0.5)))]); }
    hdevStuff(t, kind, (x, y) => ((x + 0.5 - 16) / 11) ** 2 + ((y + 0.5 - 17) / 10.6) ** 2 < 1);
    hdevSmall(t, kind, 7, 8, 18);
    return t;
  }
  hdevPlate(t, kind);
  return t;
};
P.hdev_side = (t, kind) => {
  if (kind === 'cradle' || kind === 'vine') {
    t.clearAll();
    if (kind === 'cradle') { // (the icon: a chrysalis of grey-green membrane, lit lavender inside, hanging on its cord)
      for (let y = 12; y < 31; y++) for (let x = 7; x < 25; x++) {
        if (x === 15 || x === 16) continue;
        const dx = (x + 0.5 - 16) / 7.5, dy = (y + 0.5 - 21.5) / 9.2, d = dx * dx + dy * dy;
        if (d > 1) continue;
        t.px(x, y, mixc(mixc(C('#c9b8ff'), C('#7e8c78'), clamp(d * 1.4)), C('#3e4a40'), clamp((d - 0.75) * 4)));
      }
      for (let y = 14; y < 29; y += 4) for (let x = 8; x < 24; x++) if (x !== 15 && x !== 16 && t.a(x, y) > 0) t.mul(x, y, 0.82);
    } else { // (the icon: pale pods weeping on either side of the vine)
      for (const [cx, cy] of [[11, 9], [20.5, 15], [11, 21], [20.5, 26]]) {
        for (let y = Math.floor(cy - 3); y <= cy + 3; y++) for (let x = Math.floor(cx - 3); x <= cx + 3; x++) {
          const d = ((x + 0.5 - cx) / 2.6) ** 2 + ((y + 0.5 - cy) / 3) ** 2;
          if (d <= 1 && x !== 15 && x !== 16) t.px(x, y, mixc(C('#f2f4d8'), C('#9aa878'), clamp(d + (x + y - cx - cy) * 0.08)));
        }
        t.px(Math.round(cx), Math.round(cy + 3.4), C('#c8e0b0')); t.px(Math.round(cx), Math.round(cy + 5), C('#a8c890'));
        for (let x = Math.min(cx, 16); x <= Math.max(cx, 15); x++) if (x !== 15 && x !== 16) t.px(x, Math.round(cy - 3.2), C('#3e6a34'));
      }
    }
    hangCord(t, kind);
    return t;
  }
  if (kind === 'loom') { // the stool's sides (its box: columns 6-25, rows 12-31): a bone seat rim, two bone legs, tendrils between
    hiveDeck(t, { v: 0.14 });
    for (let y = 12; y < S; y++) for (let x = 6; x <= 25; x++) {
      const leg = x <= 9 || x >= 22, seat = y <= 15;
      if (seat || leg) t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round((seat ? 5.2 - (y - 12) * 0.6 : 3.6 + Math.sin(((x <= 9 ? x - 6 : x - 22) + 0.5) / 4 * Math.PI) * 2.4) + dith(x, y) * 0.5)))]);
      else t.px(x, y, (x + Math.floor(y / 3)) % 4 === 0 ? mixc(C('#1e3a26'), HGREEN, 0.35) : gloss(FLESH, 0.12));
    }
    return t;
  }
  if (kind === 'memory') { // the chair: its back (rows 0-15) the fingers of a cupped hand of bone round a glowing eye, its seat ridged below
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      if (y < 16) { const u = ((x - 2) % 7 + 7) % 7 / 7; t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(2 + Math.sin(u * Math.PI) * 4.6 + dith(x, y) * 0.5)))]); }
      else t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(4.4 - ((y - 16) % 4 === 3 ? 1.6 : 0) - (y - 16) * 0.08 + dith(x, y) * 0.5)))]);
    }
    const sh = shape(); sh.poly([[10, 8], [13, 5.4], [16, 4.8], [19, 5.4], [22, 8], [19, 10.6], [16, 11.2], [13, 10.6]], 1); sh.poly([[12, 8], [14, 6.6], [16, 6.2], [18, 6.6], [20, 8], [18, 9.4], [16, 9.8], [14, 9.4]], 0); sh.disc(16, 8, 1.4, 1);
    hiveGlow(t, sh, { halo: 0.45 });
    return t;
  }
  if (kind === 'dynamo') { // the axle's drum: a coil wound round it glowing green, uprights of chitin at its ends
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      if (x < 4 || x > 27) { t.px(x, y, gloss(CHITIN, 0.14 + (x < 4 ? (3 - x) * 0.09 : 0) + ((y & 7) === 0 ? 0.12 : 0))); continue; }
      const w = (y % 3), u = Math.sin(((x - 4) / 24) * Math.PI);
      t.px(x, y, w === 2 ? C('#0a1a10') : mixc(C('#1c5a32'), mixc(HGREEN, WHITE, 0.25), clamp(u * (w === 0 ? 0.9 : 0.6))));
    }
    return t;
  }
  if (kind === 'skinvat') { // the vat: a chitin frame braced with bone, a window of murky fluid with bubbles rising
    hiveDeck(t, { v: 0.2 });
    for (let y = 5; y < 27; y++) for (let x = 5; x < 27; x++) {
      const v = (y - 5) / 22;
      t.px(x, y, y < 8 ? gloss(CHITIN, 0.08) : mixc(mixc(C('#7c8a3c'), C('#3a4a1e'), v), C('#c8d890'), y === 8 ? 0.5 : 0));
    }
    for (const [x, y, rr] of [[10, 22, 1.2], [12, 17, 0.9], [21, 20, 1.4], [19, 12, 0.8]]) { t.ring(x, y, rr, C('#d8e8b0'), 0.5); t.px(Math.floor(x - rr * 0.5), Math.floor(y - rr * 0.5), WHITE); }
    t.inset(4, 4, 27, 27, 0.6, 1.25);
    for (const x0 of [0, 28]) for (let y = 0; y < S; y++) for (let x = x0; x < x0 + 4; x++) t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(2.4 + Math.sin(((x - x0) + 0.5) / 4 * Math.PI) * 3.6 - ((y & 3) === 3 ? 1 : 0) + dith(x, y) * 0.4)))]);
    return t;
  }
  const body = HDEV_BODY[kind] ? HDEV_BODY[kind][0] : 'carpet';
  if (body === 'cube') { // a column of vertebrae: their edges down either side, the machine's own stuff between them, its sigil in it
    hdevStuff(t, kind, () => true);
    for (let y = 0; y < S; y++) {
      const b = (y + 1) % 8, w = b === 0 || b === 7 ? 2 : b === 1 || b === 6 ? 3 : 4; // (each vertebra swells and narrows)
      for (let k = 0; k < w; k++) for (const x of [k, W - k]) t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round((x < 16 ? 5.4 : 4) - k * 0.5 - (b === 0 ? 3.4 : b === 7 ? 1.6 : 0) + (b === 2 ? 1 : 0) + dith(x, y) * 0.4)))]);
      t.mulc(w, y, 0.55); t.mulc(W - w, y, 0.55);
    }
    for (let x = 4; x < 28; x++) { t.px(x, 0, gloss(CHITIN, 0.5)); t.px(x, 1, gloss(CHITIN, 0.18)); t.px(x, 30, gloss(CHITIN, 0.3)); t.px(x, 31, HDARK); }
    const sh = shape(); (HDEV_SIGIL[kind] || HDEV_SIGIL.rest)(sh);
    hiveGlow(t, sh, { halo: hdevHalo(sh) });
    return t;
  }
  if (body === 'stool') { // (its box: columns 6-25, rows 12-31) the rim of the seat, two legs of bone, the sigil lit between them
    hiveDeck(t, { v: 0.14 });
    hdevStuff(t, kind, (x, y) => x > 7 && x < 24 && y > 13);
    for (let y = 12; y < S; y++) for (let x = 6; x <= 25; x++) {
      const seat = y <= 13, knee = y === 21 || y === 22, leg = x <= 7 || x >= 24 || (knee && (x === 8 || x === 23)) || (y >= 30 && (x <= 9 || x >= 22));
      if (seat || leg) t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round((seat ? 6 - (y - 12) * 1.6 : (x === 7 || x === 25 ? 3.4 : 5) + (y === 21 ? 1 : y === 23 ? -1.4 : 0)) + dith(x, y) * 0.4)))]);
      else if (y === 14) t.mul(x, y, 0.5);
    }
    hdevSmall(t, kind, 8, 14, 16);
    return t;
  }
  if (body === 'chair') { // its back (rows 0-15): fingers of bone, the sigil lit in the palm they make; its seat ridged below
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      if (y < 16) { const u = ((x - 2) % 7 + 7) % 7 / 7; t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(2 + Math.sin(u * Math.PI) * 4.6 + dith(x, y) * 0.5)))]); }
      else t.px(x, y, HBONE[Math.max(0, Math.min(7, Math.round(4.4 - ((y - 16) % 4 === 3 ? 1.6 : 0) - (y - 16) * 0.08 + dith(x, y) * 0.5)))]);
    }
    const palm = (x, y) => Math.abs((x + 0.5 - 16) / 9) ** 4 + Math.abs((y + 0.5 - 8) / 8) ** 4 < 1;
    hdevStuff(t, kind, palm);
    for (let y = 0; y < 16; y++) for (let x = 6; x < 26; x++) if (!palm(x, y) && (palm(x + 1, y) || palm(x - 1, y) || (y < 15 && palm(x, y + 1)) || (y > 0 && palm(x, y - 1)))) t.mul(x, y, x + y < 24 ? 0.6 : 1.12);
    hdevSmall(t, kind, 8, 0, 16);
    return t;
  }
  // a carpet device's edge (rows 30-31 seen): chitin, its seam of green low down
  P.hollow_carapace(t);
  for (let x = 0; x < S; x++) { t.px(x, 28, gloss(CHITIN, 0.5)); t.px(x, 29, gloss(CHITIN, 0.16)); t.px(x, 30, mixc(C('#0f3a1f'), HGREEN, kind === 'nexus' ? 0.8 : 0.5)); t.px(x, 31, HDARK); }
  return t;
};

// ------------------------------------------------------------------------------------------------ the devices' bio layers
// The Hollow devices' own texture array (CLIENT 2.1, 2.6; web/js/hollow/bmat.js makes it one DataArrayTexture that every
// device material samples, so no texture changes between device draws): the walls' painters again - a machine and the
// wall it grows from share one surface - and the surfaces only a device has: membrane veins, sinew, cartilage rings,
// scales, coral, the glyph script, the stand-ins' faces and a smooth noise. 32 x 32 RGBA layers, in this order (bmat.js
// names the layer each material reads by its index here, and the tests check the order):
export const BIO_LAYERS = Object.freeze(['bio_chitin', 'bio_bone', 'bio_flesh', 'bio_resin', 'bio_memb', 'bio_sinew', 'bio_cart',
  'bio_scale', 'bio_coral', 'bio_glyph0', 'bio_glyph1', 'bio_glyph2', 'bio_glyph3', 'bio_face0', 'bio_face1', 'bio_face2', 'bio_face3',
  'bio_vein', 'bio_conduit', 'bio_noise', 'bio_env']);
// The glyph script's layers (CONTROLS 2.13, integration P-6: the strokes are web/js/hollow/panel_math.js's GLYPHS, handed in
// by bmat.js - this file imports nothing of the Hollow). A composite glyph overlays a top, a middle and a bottom zone glyph
// on a 5 x 5 grid (y down), and each zone keeps to its own rows, so each of the 18 zone glyphs is painted alone into a
// strip 32 px wide and 16 px tall - grid x 0..4 at U px a unit from MX, the zone's first row z at MY - as a distance
// field (255 on the stroke's line, falling to 0 SPREAD px away), four zone glyphs a strip (one a colour channel), two
// strips a layer: zone glyph k (top 0-5, middle 6-11, bottom 12-17) is layer L0 + (k >> 3), strip (k >> 2) & 1, channel
// k & 3. The glyph shader samples the three of a token and keeps the strongest, so any of the 216 composites draws from 18
// fields, crisp at any size; the numerals and the minus (a ring, dots, a bar) it draws from the same table's numbers.
// The last glyph layer (bio_glyph3) is a carving: four composites cut into a pale ground, a detail layer for bone slabs.
export const GLYPH_TEX = Object.freeze({ U: 5.5, MX: 5, MY: 5.25, SPREAD: 4.5, STRIP: 16, Z0: Object.freeze([0, 1.5, 3]), L0: 9 });
const BIO_DARK = C('#0a0405');
// a layer a lit material multiplies into its own colour (the shader takes base * tex * 2.2): its mean brightness made
// 0.45, keeping `chroma` of its own hue (the material's colour is the material's; the layer brings its relief and grain)
// The alpha of a detail layer is its height (0 deepest .. 255 highest): the painter's own (t.h, 0..1) where it left one,
// else the painting's brightness smoothed (the wall painters light their reliefs, so what is bright stands up) - the lit
// shader takes its relief and its crevices from it
function bioDetail(t, chroma = 0.35, contrast = 1) {
  const d = t.d, L = new Float32Array(N);
  let mean = 0;
  for (let k = 0; k < N; k++) { const i = k * 4; L[k] = d[i] * 0.299 + d[i + 1] * 0.587 + d[i + 2] * 0.114; mean += L[k]; }
  mean /= N;
  let hgt = t.h;
  if (!hgt) {
    const bl = blur(L, 1);
    let lo = 1e9, hi = -1e9;
    for (let k = 0; k < N; k++) { lo = Math.min(lo, bl[k]); hi = Math.max(hi, bl[k]); }
    hgt = new Float32Array(N);
    for (let k = 0; k < N; k++) hgt[k] = (bl[k] - lo) / Math.max(1, hi - lo);
  }
  const lc = new Float32Array(N);                                       // (contrast < 1: the painting's relief kept, its banding softened)
  for (let k = 0; k < N; k++) lc[k] = mean + (L[k] - mean) * contrast;
  let g = (0.45 * 255) / Math.max(10, mean);
  for (let it = 0; it < 6; it++) {                                      // (what clips at white is made up by the rest)
    let m2 = 0;
    for (let k = 0; k < N; k++) m2 += Math.min(255, lc[k] * g);
    g *= (0.45 * 255) / Math.max(1, m2 / N);
  }
  for (let k = 0; k < N; k++) {
    const i = k * 4, l = L[k];
    for (let c = 0; c < 3; c++) d[i + c] = (lc[k] + (d[i + c] - l) * chroma) * g;
    d[i + 3] = Math.round(clamp(hgt[k]) * 255);
  }
  return t;
}
// a membrane's skin: a pale ground, veins wandering and forking over it (rgb: the vein's colour, a: how much vein)
function bioMemb(t) {
  const r = t.r, f = fbm(r, 3, 3), big = branches(r, { n: 3, len: 30, w: 2, wiggle: 0.5, fork: 0.12, depth: 3 });
  const fine = branches(r, { n: 7, len: 12, wiggle: 0.95, fork: 0.22, depth: 2 });
  const halo = blur(Float32Array.from(big.m), 1);
  for (let k = 0; k < N; k++) {
    const x = k & W, y = k >> 5;
    if (big.m[k]) t.px(x, y, mixc(FLESH[4], FLESH[7], f[k]), 255);
    else if (fine.m[k]) t.px(x, y, mixc(FLESH[5], C('#b0505e'), f[k]), 150);
    else t.px(x, y, mixc(C('#d6c4b8'), C('#a88c86'), f[k]), Math.round(clamp(halo[k] * 1.6) * 90));
  }
  return t;
}
// sinew: strands twisted round each other on a slant, each raised, a bright line of light along its top
function bioSinew(t) {
  const r = t.r, f = fbm(r, 4, 3), fine = vnoise(r, 16, 2, 0.5);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, s = (((x + y * 0.5 + (f[k] - 0.5) * 1.2) / 4) % 1 + 1) % 1, prof = Math.sin(s * Math.PI);
    const hi = Math.exp(-(((s - 0.3) / 0.1) ** 2));
    t.px(x, y, gloss(CHITIN, 0.18 + prof * 0.36 + hi * 0.3 + (fine[k] - 0.5) * 0.1));
  }
  return t;
}
// cartilage: pearly blue-white and smooth, its fibres faint and running along the part, a soft mottle going pink where
// it thins - no rings of its own (the forms make them: ribTube, conduit, the spine's discs); its height a gentle swell
function bioCart(t) {
  const r = t.r, f = fbm(r, 3, 3), fib = vnoise(r, 16, 2, 0.25), fine = vnoise(r, 16);
  const h = new Float32Array(N);
  for (let k = 0; k < N; k++) {
    h[k] = clamp(0.55 + (f[k] - 0.5) * 0.55 + (fib[k] - 0.5) * 0.2 + (fine[k] - 0.5) * 0.06);
    const c = mixc(mixc(C('#8794a0'), C('#dde3e4'), smooth(h[k])), C('#c8a2aa'), clamp((0.48 - f[k]) * 1.4) * 0.4);
    t.px(k & W, k >> 5, c);
  }
  t.h = h;
  return t;
}
// scales: rounded chitin scales overlapping in rows, every other row shifted half a scale, each lit along its lower rim
function bioScale(t) {
  const r = t.r, f = fbm(r, 3, 2);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const row = Math.floor(y / 8), off = row & 1 ? 4 : 0, cx = Math.floor((x + off) / 8) * 8 + 4 - off, v = (y % 8) / 8;
    let dx = x + 0.5 - cx; if (dx > S / 2) dx -= S; if (dx < -S / 2) dx += S;
    const e = (dx / 4.2) ** 2 + ((v - 0.15) / 0.95) ** 2;
    const k = y * S + x, rim = smooth(clamp((e - 0.55) / 0.45));
    t.px(x, y, gloss(CHITIN, e > 1 ? 0.08 : 0.16 + v * 0.3 + rim * 0.32 + (f[k] - 0.5) * 0.1));
  }
  return t;
}
// coral: pale branches on nothing (a: the branch), growing up from the bottom edge
function bioCoral(t) {
  t.clearAll();
  const r = t.r, sh = branches(r, { n: 3, len: 24, w: 2, wiggle: 0.45, fork: 0.2, depth: 3, x: 8, y: 31, a: -Math.PI / 2 });
  const tips = branches(r, { n: 4, len: 9, wiggle: 0.8, fork: 0.3, depth: 2 });
  for (let k = 0; k < N; k++) {
    if (!sh.m[k] && !tips.m[k]) continue;
    const y = k >> 5;
    t.px(k & W, y, mixc(C('#fff4ea'), C('#e8b8b0'), y / S), sh.m[k] ? 255 : 170);
  }
  return t;
}
// ---- the lit layers the devices wear (WP-10b): colour and height only, no light painted in - the shader lights them
// (a relief from the height, crevices dark, ridges polished, the hall mirrored in what is glossy). t.h: the height 0..1
//
// bone as it grows: fine lamellae along the part (v runs along every part), a little wavy; pores in loose clusters;
// hairline cracks running with the grain; tobacco staining in every pit and crack and in soft clouds - no bands
function bioBone(t) {
  const r = t.r, cloud = fbm(r, 2, 3), fib = vnoise(r, 8, 2, 0.25), fib2 = vnoise(r, 16, 2, 0.25), grain = vnoise(r, 16), por = fbm(r, 4, 2);
  const h = new Float32Array(N), st = new Float32Array(N);
  for (let k = 0; k < N; k++) {
    h[k] = 0.62 + (fib[k] - 0.5) * 0.26 + (fib2[k] - 0.5) * 0.14 + (grain[k] - 0.5) * 0.05 + Math.sin(((k & W) / S) * Math.PI * 6 + cloud[k] * 1.5) * 0.07;   // (shallow flutes along it)
    st[k] = clamp((cloud[k] - 0.42) * 1.4) * 0.55;
  }
  for (let i = 0; i < 30; i++) {                                         // pores: fine pits, thicker where `por` runs high
    const x = r.int(0, W), y = r.int(0, W);
    if (por[y * S + x] < 0.5 && r() < 0.8) continue;
    const big = r() < 0.15;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      const m = Math.abs(dx) + Math.abs(dy), w = m === 0 ? 1 : big ? (m === 1 ? 0.35 : 0.1) : 0;
      if (!w) continue;
      const k = ((y + dy) & W) * S + ((x + dx) & W);
      h[k] -= 0.3 * w; st[k] = Math.max(st[k], 0.6 * w);
    }
  }
  for (let c = 0; c < 3; c++) {                                          // hairline cracks along the grain (faint: they tile)
    let x = r() * S, y = r() * S, a = Math.PI / 2 + (r() - 0.5) * 0.6 + (r() < 0.5 ? Math.PI : 0);
    const len = 4 + r.int(0, 8);
    for (let s2 = 0; s2 < len; s2++) {
      const k = (Math.floor(y) & W) * S + (Math.floor(x) & W);
      h[k] -= 0.14; st[k] = Math.max(st[k], 0.38);
      x += Math.cos(a) * 0.9; y += Math.sin(a) * 0.9; a += (r() - 0.5) * 0.55;
    }
  }
  const IVORY = C('#f3ead4'), BONE = C('#d2c29d'), TOBACCO = C('#8c6838'), DEEP = C('#4c3420');
  for (let k = 0; k < N; k++) {
    const hk = clamp(h[k]);
    let c = mixc(BONE, IVORY, smooth(clamp((hk - 0.45) / 0.35)));
    c = mixc(c, TOBACCO, clamp(st[k]) * 0.75);
    if (st[k] > 0.75) c = mixc(c, DEEP, (st[k] - 0.75) * 1.2);
    t.px(k & W, k >> 5, c);
    h[k] = hk;
  }
  t.h = h;
  return t;
}
// chitin as the devices wear it: black lacquer in fine soft ribs round the part (v runs along it: a ring every 4 px),
// every fourth a deeper segment seam, the ribs wandering a little, swelling and thinning (the shader lights it wet and
// gives a seam's depth the device's glow here and there)
function bioChitin(t) {
  const r = t.r, f = fbm(r, 3, 3), fine = vnoise(r, 16), wob = vnoise(r, 4, 1, 1);
  const h = new Float32Array(N);
  for (let k = 0; k < N; k++) {
    const x = k & W, y = k >> 5, yy = y + (wob[k] - 0.5) * 2.2 + Math.sin((x / S) * Math.PI * 2) * 0.6;
    const ph = (((yy / 4) % 1) + 1) % 1, seg = Math.floor(yy / 4) & 3;
    const rib = Math.sin(ph * Math.PI);
    const deep = seg === 0 && ph < 0.22;
    h[k] = deep ? 0.05 : 0.38 + rib * 0.36 + (f[k] - 0.5) * 0.1 + (fine[k] - 0.5) * 0.03;
    t.px(x, y, deep ? CHITIN[0] : gloss(CHITIN, 0.17 + rib * 0.08 + (f[k] - 0.5) * 0.1 + (fine[k] - 0.5) * 0.04));
  }
  t.h = h;
  return t;
}
// flesh as the devices wear it: living tissue in long swollen bundles along the part (v), fibres running with them, veins
// over them and soft creases between - never a pavement of round lobes (WP-10b repair: on a large wall those read as
// cobbles) - without the glints the wall paints in (the shader lights it wet), with the bundles' own height
function bioFlesh(t) {
  const r = t.r, w = worley(r, 4, 1.0, 1, 0.42, 2), w2 = worley(r, 7, 1.0, 1, 0.55, 4), f = fbm(r, 3, 4), fine = vnoise(r, 16), fib = vnoise(r, 16, 1, 0.25);
  const h = new Float32Array(N), v = new Float32Array(N);
  for (let k = 0; k < N; k++) h[k] = Math.max(1 - smooth(w.f1[k] / 8), 0.7 * (1 - smooth(w2.f1[k] / 4.5))) * 0.6 + f[k] * 0.3 + (fib[k] - 0.5) * 0.3;   // bundles of two sizes, fibred
  const lit = relief(h, { light: 1.8, shadow: 0.35, cavity: 0.9, len: 2 });
  for (let k = 0; k < N; k++) v[k] = 0.44 + (f[k] - 0.5) * 0.3 + lit[k] * 0.45 + (fine[k] - 0.5) * 0.04 + (fib[k] - 0.5) * 0.08 - (w.f2[k] - w.f1[k] < 1.1 ? 0.12 : 0);
  t.mapc(v, FLESH, 0.35);
  const vein = branches(r, { n: 3, len: 24, wiggle: 0.55, fork: 0.1 });
  for (let k = 0; k < N; k++) {
    if (!vein.m[k]) continue;
    const x = k & W, y = k >> 5;
    t.px(x, y, mixc(C('#1a0c2a'), C('#3a1c4c'), fine[k]));
    h[k] += 0.12;
  }
  let lo = 1e9, hi = -1e9;
  for (let k = 0; k < N; k++) { if (w.f2[k] - w.f1[k] < 1.1) h[k] -= 0.1; lo = Math.min(lo, h[k]); hi = Math.max(hi, h[k]); }
  for (let k = 0; k < N; k++) h[k] = (h[k] - lo) / Math.max(1e-6, hi - lo);
  t.h = h;
  return t;
}
// the hall round a device, as its glossy surfaces mirror it: a picture of every bearing (x, all the way round) and height
// (y: straight down at 0 .. straight up at 31, linear in the height of the direction). A black floor with the faint green
// ring of a glyph band; the red flesh walls glowing low, lobed, a hotter glow here and there; pale ribs of bone arching
// up into the dark between them; lumen lamps hanging green-white among the ribs. Painted at half strength (the shader
// doubles it), so a lamp's reflection may be brighter than white; blurred a pixel, it tiles round (x wraps)
function bioEnv(t) {
  const r = t.r, f = fbm(r, 4, 3), lobe = worley(r, 6, 0.9), fine = vnoise(r, 16);
  const R3 = new Float32Array(N), G3 = new Float32Array(N), B3 = new Float32Array(N);
  const lamps = [];
  for (let i = 0; i < 5; i++) lamps.push([((i + 0.5 + (r() - 0.5) * 0.5) * S) / 5, 21 + r() * 6, i === 2 ? 1 : 0]);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = y * S + x, ey = ((y + 0.5) / S) * 2 - 1;
    let c;
    if (ey < -0.1) {                                                     // the floor
      const ring = Math.exp(-(((ey + 0.32) / 0.09) ** 2)) * (0.5 + 0.5 * fine[k]);
      c = mixc([4, 7, 6], [10, 16, 13], f[k] * 0.7);
      c = mixc(c, mul(HGREEN, 0.32), ring * 0.55);
    } else if (ey < 0.36) {                                              // the flesh walls, low and red
      const lb = 1 - smooth(lobe.f1[k] / 6), glow = Math.exp(-(((ey - 0.06) / 0.2) ** 2));
      c = mixc([26, 4, 7], [70, 12, 16], clamp(lb * 0.7 + f[k] * 0.4) * (0.55 + 0.45 * glow));
      if (lobe.f2[k] - lobe.f1[k] < 1.2) c = mul(c, 0.55);
    } else {                                                             // ribs of bone over the dark
      const rib = Math.max(0, Math.cos(((x + 0.5) / S) * Math.PI * 2 * 8 + Math.sin(ey * 3) * 0.6));
      const up = clamp((ey - 0.36) / 0.6);
      c = mixc([3, 5, 5], [44, 46, 38], smooth(clamp((rib - 0.35) / 0.5)) * (1 - up * 0.55));
    }
    R3[k] = c[0]; G3[k] = c[1]; B3[k] = c[2];
  }
  for (const [lx, ly, cold] of lamps) for (let y = 0; y < S; y++) for (let dx = -4; dx <= 4; dx++) {   // the lamps
    const x = Math.floor(lx) + dx, k = y * S + (x & W), d2 = (x + 0.5 - lx) ** 2 + ((y + 0.5 - ly) * 1.3) ** 2;
    const g = Math.exp(-d2 / 2.2) * 1.0 + Math.exp(-d2 / 9) * 0.25, col = cold ? [200, 225, 255] : [120, 255, 160];
    R3[k] += col[0] * g; G3[k] += col[1] * g; B3[k] += col[2] * g;
  }
  const br = blur(R3, 1), bg = blur(G3, 1), bb = blur(B3, 1);
  for (let k = 0; k < N; k++) t.px(k & W, k >> 5, [Math.min(255, br[k]), Math.min(255, bg[k]), Math.min(255, bb[k])], 255);
  return t;
}
// the distance (grid units) from a point to one of CONTROLS 2.13's strokes: a polyline, {ring: [x, y, r]} or {dot: [x, y, r]}
function strokeDist(s, gx, gy) {
  if (Array.isArray(s)) {
    if (s.length === 1) return Math.hypot(gx - s[0][0], gy - s[0][1]);
    let d = 1e9;
    for (let i = 0; i + 1 < s.length; i++) {
      const ax = s[i][0], ay = s[i][1], bx = s[i + 1][0] - ax, by = s[i + 1][1] - ay, l2 = bx * bx + by * by;
      const u = l2 > 0 ? clamp(((gx - ax) * bx + (gy - ay) * by) / l2) : 0;
      d = Math.min(d, Math.hypot(gx - ax - bx * u, gy - ay - by * u));
    }
    return d;
  }
  if (s && Array.isArray(s.ring)) return Math.abs(Math.hypot(gx - s.ring[0], gy - s.ring[1]) - s.ring[2]);
  if (s && Array.isArray(s.dot)) return Math.max(0, Math.hypot(gx - s.dot[0], gy - s.dot[1]) - s.dot[2]);
  return 1e9;
}
// one zone glyph's distance field into its strip and channel of the glyph layers (data: the whole array)
function glyphStrip(data, slot, strokes, z0) {
  const { U, MX, MY, SPREAD, STRIP, L0 } = GLYPH_TEX, base = (L0 + (slot >> 3)) * N * 4, strip = (slot >> 2) & 1, ch = slot & 3;
  for (let y = 0; y < STRIP; y++) for (let x = 0; x < S; x++) {
    const gx = (x + 0.5 - MX) / U, gy = z0 + (y + 0.5 - MY) / U;
    let d = 1e9;
    for (const s of strokes) d = Math.min(d, strokeDist(s, gx, gy));
    data[base + ((strip * STRIP + y) * S + x) * 4 + ch] = Math.round(clamp(1 - (d * U) / SPREAD) * 255);
  }
}
// the carving: four composite glyphs (a seeded choice) cut 2 px deep into a pale ground, one in each 16 px quarter
function glyphCarving(t, g) {
  t.fill([128, 128, 128]);
  if (!g) return t;
  const r = t.r, U = 2.7, M = (16 - 4 * U) / 2;
  for (let q = 0; q < 4; q++) {
    const strokes = [...g.top[r.int(0, 5)], ...g.mid[r.int(0, 5)], ...g.bot[r.int(0, 5)]], ox = (q & 1) * 16, oy = (q >> 1) * 16;
    for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) {
      let d = 1e9;
      for (const s of strokes) d = Math.min(d, strokeDist(s, (x + 0.5 - M) / U, (y + 0.5 - M) / U));
      const cut = clamp(1 - (d * U - 0.55) / 0.8);
      const lip = clamp(1 - Math.abs(d * U - 1.6) / 0.7) * (1 - cut);
      t.px(ox + x, oy + y, mul([128, 128, 128], 1 - cut * 0.62 + lip * 0.16), Math.round(cut * 255));
    }
  }
  return t;
}
// a stand-in's face at four times a face cell (8 x 8 -> 32 x 32): dark marks only on nothing (a: how dark), multiplied over
// the skin by the crowd shader - 0 at rest, 1 uneasy, 2 eyes closed, 3 afraid
function bioFace(t, k) {
  t.clearAll();
  const ink = [24, 14, 12], mark = (x0, y0, x1, y1, w, a) => t.stroke(x0, y0, x1, y1, w, ink, a);
  const eyes = (r, a) => { for (const cx of [10.5, 21.5]) t.ellipse(cx, 15.5, r * 1.15, r, ink, a); };
  if (k === 0) { eyes(1.6, 235); mark(8, 11, 13, 11, 1.4, 150); mark(19, 11, 24, 11, 1.4, 150); mark(13, 24, 19, 24, 1.3, 170); }
  else if (k === 1) {
    eyes(1.6, 235); mark(8, 12, 13, 10.5, 1.4, 160); mark(19, 10.5, 24, 12, 1.4, 160);
    mark(12.5, 24.5, 16, 23.6, 1.2, 170); mark(16, 23.6, 19.5, 24.5, 1.2, 170);
  } else if (k === 2) {
    for (const cx of [10.5, 21.5]) { mark(cx - 2.6, 15.2, cx, 16.4, 1.1, 210); mark(cx, 16.4, cx + 2.6, 15.2, 1.1, 210); }
    mark(8, 12, 13, 12, 1.3, 120); mark(19, 12, 24, 12, 1.3, 120); mark(14, 24, 18, 24, 1.1, 140);
  } else {
    eyes(2.2, 245); mark(7.5, 10.5, 13, 8.6, 1.4, 170); mark(19, 8.6, 24.5, 10.5, 1.4, 170); t.ellipse(16, 24.5, 1.8, 2.0, ink, 210);
  }
  t.ellipse(16, 20, 1.2, 0.9, ink, 60);                     // the shadow under the nose
  return t;
}
// a smooth noise to modulate anything by: large (r), middle (g) and fine (b) value noise, and cells (a), every one tiling
function bioNoise(t) {
  const r = t.r, a = fbm(r, 2, 3), b = vnoise(r, 8), c = vnoise(r, 16), w = worley(r, 4, 0.9);
  for (let k = 0; k < N; k++) t.px(k & W, k >> 5, [a[k] * 255, b[k] * 255, c[k] * 255], Math.round(clamp(w.f1[k] / 6) * 255));
  return t;
}
// Every layer, painted (deterministic, Node-runnable, a few milliseconds): {names, index: Map name -> layer, data: count
// 32 x 32 RGBA layers one after another, count, size: 32, glyph: GLYPH_TEX}. o.glyphs: the glyph script's stroke table
// (panel_math.js GLYPHS); without it the glyph layers are left empty and the carving is a plain ground.
export function bioLayers(o = {}) {
  const names = BIO_LAYERS.slice(), index = new Map(names.map((n, i) => [n, i])), count = names.length;
  const data = new Uint8Array(N * 4 * count), g = o.glyphs && o.glyphs.top && o.glyphs.mid && o.glyphs.bot ? o.glyphs : null;
  const tex = (name) => new Tex(rng('bio:' + name));
  const put = (name, t) => data.set(t.d, index.get(name) * N * 4);
  put('bio_chitin', bioDetail(bioChitin(tex('bio_chitin')), 0.45, 0.8));
  put('bio_bone', bioDetail(bioBone(tex('bio_bone')), 0.6, 0.85));
  put('bio_flesh', bioDetail(bioFlesh(tex('bio_flesh')), 0.3, 0.6));
  put('bio_resin', bioDetail(P.hollow_resin(tex('bio_resin')), 0.4, 0.8));
  put('bio_memb', bioMemb(tex('bio_memb')));
  put('bio_sinew', bioDetail(bioSinew(tex('bio_sinew')), 0.35, 0.8));
  put('bio_cart', bioDetail(bioCart(tex('bio_cart')), 0.6, 0.7));
  put('bio_scale', bioDetail(bioScale(tex('bio_scale')), 0.35, 0.9));
  put('bio_coral', bioCoral(tex('bio_coral')));
  if (g) {
    const Z = GLYPH_TEX.Z0;
    for (let i = 0; i < 6; i++) { glyphStrip(data, i, g.top[i] || [], Z[0]); glyphStrip(data, 6 + i, g.mid[i] || [], Z[1]); glyphStrip(data, 12 + i, g.bot[i] || [], Z[2]); }
  }
  put('bio_glyph3', glyphCarving(tex('bio_glyph3'), g));
  for (let k = 0; k < 4; k++) put('bio_face' + k, bioFace(tex('bio_face' + k), k));
  const vein = P.hollow_vein(tex('bio_vein')), ground = tex('bio_vein_ground');
  fleshLobes(ground);
  for (let k = 0; k < N; k++) { const i = k * 4, a = vein.d[i + 3] / 255; for (let c = 0; c < 3; c++) vein.d[i + c] = ground.d[i + c] * (1 - a) + vein.d[i + c] * a; }
  put('bio_vein', bioDetail(vein, 0.6, 0.7));
  put('bio_conduit', bioDetail(P.hollow_conduit(tex('bio_conduit')), 0.5, 0.8));
  put('bio_noise', bioNoise(tex('bio_noise')));
  put('bio_env', bioEnv(tex('bio_env')));
  return { names, index, data, count, size: S, glyph: GLYPH_TEX };
}

// ================================================================================================ build all layers
let STATIONS = {};
export function setStations(list) { STATIONS = {}; for (const s of list) STATIONS[s.key] = s; }

function fallback(t, name, color) {
  const base = color || hexToRgb('#' + ((rng(name)() * 0xffffff) | 0).toString(16).padStart(6, '0'));
  return rock(t, rampOf(base, 6, 0.6), { cracks: 0 });
}

export function buildBlockTextures(blocks, stations) {
  setStations(stations || []);
  const names = [];
  const index = new Map();
  const colorOf = new Map();
  const add = (n, col) => { if (!index.has(n)) { index.set(n, names.length); names.push(n); colorOf.set(n, col); } };
  add('missing', [255, 0, 255]);
  for (const b of blocks) for (const k in b.tex) add(b.tex[k], b.color);
  // extra textures used by entities/particles
  add('cracks_1'); add('cracks_2'); add('cracks_3'); add('cracks_4'); add('snow_cover');
  // the hive's great paintings, cut into layers (HIVE_BIG; the mesher picks among them)
  for (const n of hiveBigNames()) { const b = n.slice(0, n.indexOf(':')); if (index.has(b)) add(n, colorOf.get(b)); }
  const count = names.length;
  const data = new Uint8Array(N * 4 * count);
  const avg = [];
  for (let i = 0; i < count; i++) {
    const name = names[i];
    const tex = paint(name, colorOf.get(name));
    data.set(tex.d, i * N * 4);
    let r = 0, g = 0, bb = 0, n = 0;
    for (let k = 0; k < N; k++) { if (tex.d[k * 4 + 3] > 40) { r += tex.d[k * 4]; g += tex.d[k * 4 + 1]; bb += tex.d[k * 4 + 2]; n++; } }
    avg.push(n ? [r / n, g / n, bb / n] : [128, 128, 128]);
  }
  // where the hive's great paintings lie among the layers: name -> [first layer, blocks wide, blocks high, paintings]
  const big = {};
  for (const n in HIVE_BIG) if (index.has(n + ':0')) big[n] = [index.get(n + ':0'), ...HIVE_BIG[n]];
  return { names, index, data, count, avg, size: S, big };
}

export function paint(name, color) {
  const t = new Tex(rng('tex:' + name));
  if (name.startsWith('cracks_')) { // block damage overlays: crooked dark fissures, more and longer with each stage
    const lvl = +name.slice(7);
    t.clearAll();
    for (let k = 0; k < lvl * 4; k++) {
      let x = t.r.int(0, W), y = t.r.int(0, W);
      for (let s = 0; s < 8 + lvl * 2; s++) { t.px(x, y, [16, 16, 16], 210); t.px(x + 1, y, [60, 60, 60], 90); x += t.r.int(-1, 1); y += t.r.int(-1, 1); }
    }
    return t;
  }
  if (name === 'snow_cover') return P.snow_block(t);
  if (name === 'missing') { for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) t.px(x, y, ((x >> 3) + (y >> 3)) % 2 ? [255, 0, 255] : [0, 0, 0]); return t; }
  if (name === 'air') return t.clearAll();
  let base = name, param = null;
  const ci = name.indexOf(':');
  if (ci > 0) { base = name.slice(0, ci); param = name.slice(ci + 1); }
  const dm = /^door_([a-z]+)_(lower|upper)$/.exec(name);
  if (dm) return P.door(t, dm[1], dm[2]);
  const fn = P[base];
  if (fn) {
    try { return fn(t, param) || t; } catch (e) { console.warn('texture', name, e); }
  }
  return fallback(t, name, color ? hexToRgb(Array.isArray(color) ? '#' + color.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('') : color) : null);
}

export function hasPainter(name) {
  const base = name.indexOf(':') > 0 ? name.slice(0, name.indexOf(':')) : name;
  return !!P[base] || /^door_([a-z]+)_(lower|upper)$/.test(name) || name.startsWith('cracks_') || ['snow_cover', 'missing', 'air'].includes(name);
}

// Canvas for an individual texture (used for item icons of blocks and particles)
export function textureCanvas(tex, layer) {
  const c = document.createElement('canvas');
  c.width = c.height = tex.size || S;
  const ctx = c.getContext('2d');
  const img = ctx.createImageData(c.width, c.height);
  const n = c.width * c.height * 4;
  img.data.set(tex.data.subarray(layer * n, (layer + 1) * n));
  ctx.putImageData(img, 0, 0);
  return c;
}
