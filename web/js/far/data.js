// The horizon's data (server: sentient/world/farview.py, sim/farland.py) made into geometry: no three.js here, so it runs in
// Node too (tests/test_farland.py).
//
//   Palette      of what colour a block looks from far away: the mean of its texture, its top and its sides
//   parseTile    a tile of land as the server packs it
//   landMesh     its ground: corners with the slope and the colours there, and the water that lies on it
//   gridMesh     the same from the coarse grid of the whole world
//   boxes        trees and buildings: what one instance of a box needs
import { BIOMES, BIOME_LOOK } from '../biomes.js';

const GRASS_REF = [0.383, 0.483, 0.328], LEAF_REF = [0.313, 0.428, 0.268], PLAINS = BIOME_LOOK.plains;
const lum = (c) => c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11;
const recol = (c, m) => { const l = lum(c); return [(l + (c[0] - l) * 0.5) * m[0], (l + (c[1] - l) * 0.5) * m[1], (l + (c[2] - l) * 0.5) * m[2]]; };      // (as world.js lays a biome's colour over a texture)
const u8 = (v) => Math.max(0, Math.min(255, Math.round(v)));

export class Palette {
  // blocks: the registry's; tex: the painted textures {size, data, index: Map name -> layer}
  constructor(blocks, tex) {
    const n = this.n = blocks.length, S = tex.size, sz = S * S * 4, mean = new Map();
    const avg = (name, own) => {
      if (!name || !tex.index.has(name)) return own;
      let m = mean.get(name);
      if (!m) {
        const d = tex.data, o = tex.index.get(name) * sz; let r = 0, g = 0, b = 0, w = 0;
        for (let i = o; i < o + sz; i += 4) { const a = d[i + 3]; if (a < 16) continue; r += d[i] * a; g += d[i + 1] * a; b += d[i + 2] * a; w += a; }
        mean.set(name, (m = w ? [r / w, g / w, b / w] : own));
      }
      return m;
    };
    this.top = new Float32Array(n * 3); this.side = new Float32Array(n * 3); this.tint = new Uint8Array(n); this.light = new Uint8Array(n); this.id = {};
    for (const b of blocks) {
      const t = b.tex && typeof b.tex === 'object' ? b.tex : { all: b.tex }, own = b.color || [128, 128, 128], all = t.all || t.side || t.top;
      const kit = b.shape === 'kit', T = kit ? own : avg(t.top || all, own), D = kit ? own : avg(t.side || t.all || t.top, own);
      for (let k = 0; k < 3; k++) { this.top[b.id * 3 + k] = T[k]; this.side[b.id * 3 + k] = D[k]; }
      this.tint[b.id] = b.tint === 'grass' ? 1 : b.tint === 'foliage' ? 2 : b.tint === 'water' ? 3 : 0;
      this.light[b.id] = b.light || 0; this.id[b.name] = b.id;
    }
    this.looks = []; for (let i = 0; i < 256; i++) { const L = BIOME_LOOK[BIOMES[i]] || PLAINS; this.looks.push({ g: L.g.map((v, k) => v / GRASS_REF[k]), f: L.f.map((v, k) => v / LEAF_REF[k]), w: L.w, sg: L.sg, sl: L.sl, snow: L.snow, perm: L.perm, high: L.high }); }
  }
  // the top of block `id` in biome `bio`, in summer
  topOf(id, bio) { const c = [this.top[id * 3], this.top[id * 3 + 1], this.top[id * 3 + 2]], k = this.tint[id]; return k === 1 ? recol(c, this.looks[bio].g) : k === 2 ? recol(c, this.looks[bio].f) : k === 3 ? c.map((v, i) => v * this.looks[bio].w[i]) : c; }
  sideOf(id, bio) { const c = [this.side[id * 3], this.side[id * 3 + 1], this.side[id * 3 + 2]], k = this.tint[id]; return k === 2 ? recol(c, this.looks[bio].f) : k === 3 ? c.map((v, i) => v * this.looks[bio].w[i]) : c; }
}

const MAGIC = (dv) => String.fromCharCode(dv.getUint8(0), dv.getUint8(1), dv.getUint8(2), dv.getUint8(3));
export function parseTile(buf) {
  const dv = new DataView(buf);
  if (MAGIC(dv) !== 'FAR1') throw new Error('not a tile');
  const lv = dv.getUint8(4), step = dv.getUint8(5), n = dv.getUint8(6), x0 = dv.getInt32(8, true), z0 = dv.getInt32(12, true), m = dv.getUint32(16, true), k = n * n;
  let o = 20; const B = (l) => { const a = new Uint8Array(buf, o, l); o += l; return a; }, W = (l) => { const a = new Uint16Array(l); for (let i = 0; i < l; i++) a[i] = dv.getUint16(o + i * 2, true); o += l * 2; return a; };
  const hs = B(k), bs = B(k), ws = B(k), top = W(k), side = W(k);
  return { lv, step, n, x0, z0, hs, bs, ws, top, side, boxes: { dv, o, n: m } };
}
export function parseTown(buf) {
  const dv = new DataView(buf);
  if (MAGIC(dv) !== 'FAR2') throw new Error('not a town');
  return { buildings: dv.getUint16(4, true), x0: dv.getInt32(6, true), z0: dv.getInt32(10, true), boxes: { dv, o: 18, n: dv.getUint32(14, true) } };
}

// ---- the ground: a grid of corners.  q: { n, step, at(i, j) -> k, hs, bs, top(k), side(k) }.  A skirt hangs down all round, so
// two tiles of different fineness leave no gap between them
function ground(n, step, H, bio, topId, sideId, pal, grad) {
  const N = n * n, skirt = 4 * (n - 1), V = N + skirt, pos = new Float32Array(V * 3), gr = new Float32Array(V * 2), ct = new Uint8Array(V * 4), cs = new Uint8Array(V * 4), mi = new Uint8Array(V * 4);
  let lo = 255, hi = 0;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const k = i * n + j, h = H(i, j), b = bio(i, j), L = pal.looks[b], T = topId(i, j), D = sideId(i, j), g = grad(i, j);
    pos[k * 3] = i * step; pos[k * 3 + 1] = h + 1; pos[k * 3 + 2] = j * step; gr[k * 2] = g[0]; gr[k * 2 + 1] = g[1];      // (the top of the block at that height)
    const a = pal.topOf(T, b), kind = pal.tint[T]; let s = pal.sideOf(D, b);
    if (kind === 1) { const e = pal.sideOf(T, b); s = [(s[0] + e[0]) / 2, (s[1] + e[1]) / 2, (s[2] + e[2]) / 2]; }         // (the fringe of the grass over the earth)
    ct[k * 4] = u8(a[0]); ct[k * 4 + 1] = u8(a[1]); ct[k * 4 + 2] = u8(a[2]); ct[k * 4 + 3] = kind === 1 ? u8(L.sg * 255) : 0;
    cs[k * 4] = u8(s[0]); cs[k * 4 + 1] = u8(s[1]); cs[k * 4 + 2] = u8(s[2]); cs[k * 4 + 3] = u8(L.snow * 128);
    mi[k * 4] = u8(L.perm * 255); mi[k * 4 + 1] = u8(L.high * 255); mi[k * 4 + 2] = pal.light[T] > 9 ? 255 : 0; mi[k * 4 + 3] = kind === 1 ? 255 : 0;
    if (h < lo) lo = h; if (h > hi) hi = h;
  }
  const idx = new Uint16Array((n - 1) * (n - 1) * 6 + skirt * 6); let q = 0, v = N;
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < n - 1; j++) {
    const a = i * n + j, b = a + 1, c = a + n, d = c + 1;
    // (the diagonal along which the land bends less)
    if (Math.abs(pos[a * 3 + 1] - pos[d * 3 + 1]) <= Math.abs(pos[b * 3 + 1] - pos[c * 3 + 1])) { idx[q++] = a; idx[q++] = b; idx[q++] = d; idx[q++] = a; idx[q++] = d; idx[q++] = c; } else { idx[q++] = a; idx[q++] = b; idx[q++] = c; idx[q++] = b; idx[q++] = d; idx[q++] = c; }
  }
  const ring = []; for (let i = 0; i < n - 1; i++) ring.push(i); for (let i = 0; i < n - 1; i++) ring.push(i * n + n - 1); for (let i = n - 1; i > 0; i--) ring.push((n - 1) * n + i); for (let i = n - 1; i > 0; i--) ring.push(i * n);
  for (let r = 0; r < ring.length; r++) {
    const k = ring[r], w = v + r; for (let c = 0; c < 3; c++) pos[w * 3 + c] = pos[k * 3 + c]; pos[w * 3 + 1] -= step * 1.5 + 4;
    gr[w * 2] = gr[k * 2]; gr[w * 2 + 1] = gr[k * 2 + 1]; for (let c = 0; c < 4; c++) { ct[w * 4 + c] = ct[k * 4 + c]; cs[w * 4 + c] = cs[k * 4 + c]; mi[w * 4 + c] = mi[k * 4 + c]; }
    const e = ring[(r + 1) % ring.length], f = v + (r + 1) % ring.length; idx[q++] = k; idx[q++] = w; idx[q++] = e; idx[q++] = e; idx[q++] = w; idx[q++] = f;
  }
  return { pos, grad: gr, top: ct, side: cs, misc: mi, idx, lo: lo - step * 1.5 - 4, hi: hi + 1 };
}

// the water above the sea's level (the sea itself is one great plane: index.js): a quad for every cell with any of it
function waters(n, step, H, W, bio, sea, pal) {
  const pos = [], col = [], idx = [];
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < n - 1; j++) {
    let w = 0, k = 0, dry = 0; for (const [a, b] of [[i, j], [i + 1, j], [i, j + 1], [i + 1, j + 1]]) { const v = W(a, b); if (v > w) { w = v; k = bio(a, b); } if (!v) dry = Math.max(dry, H(a, b)); }
    if (!w || w === sea) continue;
    if (dry && dry < w - 3) continue;                       // (a cell on the lip of a fall: the water does not stand out over the drop)
    const c = pal.topOf(pal.id.water, k), v = pos.length / 3;
    for (const [a, b] of [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]]) { pos.push(a * step, w + 0.86, b * step); col.push(u8(c[0]), u8(c[1]), u8(c[2]), 255); }
    idx.push(v, v + 1, v + 2, v, v + 2, v + 3);
  }
  return idx.length ? { pos: new Float32Array(pos), col: new Uint8Array(col), idx: new Uint16Array(idx) } : null;
}

export function landMesh(t, pal, sea) {
  const n = t.n, at = (i, j) => i * n + j, c = (v) => Math.max(0, Math.min(n - 1, v));
  const H = (i, j) => t.hs[at(i, j)];
  const grad = (i, j) => { const a = c(i - 1), b = c(i + 1), d = c(j - 1), e = c(j + 1); return [(H(b, j) - H(a, j)) / ((b - a) * t.step), (H(i, e) - H(i, d)) / ((e - d) * t.step)]; };
  const g = ground(n, t.step, H, (i, j) => t.bs[at(i, j)], (i, j) => t.top[at(i, j)], (i, j) => t.side[at(i, j)], pal, grad);
  g.water = waters(n, t.step, H, (i, j) => t.ws[at(i, j)], (i, j) => t.bs[at(i, j)], sea, pal);
  return g;
}

// grid: { G, cell, h, b (bytes), ground: per biome [surface, side], river } - tile (tx, tz) of `cells` cells a side.  A cell's value is
// that of its middle, so the tiles lie half a cell further on
export const WOOD = { forest: ['leaves_oak', 0.8, 6], birch_forest: ['leaves_birch', 0.75, 6], dark_forest: ['leaves_dark', 0.95, 7], taiga: ['leaves_spruce', 0.75, 8], snowy_taiga: ['leaves_spruce', 0.6, 8], giant_taiga: ['leaves_spruce', 0.85, 13],
  autumn_forest: ['leaves_maple', 0.8, 6], cherry_grove: ['leaves_blossom', 0.55, 5], jungle: ['leaves_jungle', 0.98, 11], bamboo_forest: ['leaves_jungle', 0.8, 10], swamp: ['leaves_willow', 0.4, 5], savanna: ['leaves_acacia', 0.1, 3] };
export function gridMesh(q, tx, tz, cells, pal) {
  const G = q.G, n = cells + 1, c = (v) => Math.max(0, Math.min(G - 1, v)), K = (i, j) => c(tz * cells + j) * G + c(tx * cells + i);
  const wood = q.wood || (q.wood = BIOMES.map((b) => { const w = WOOD[b]; return w && pal.id[w[0]] ? [pal.id[w[0]], w[1], w[2]] : null; }));
  // (a wood seen from so far is its crowns: the land stands higher by them, and is of their colour)
  const H = (i, j) => { const k = K(i, j), w = wood[q.b[k]]; return Math.min(250, q.h[k] + (w ? w[1] * w[2] : 0)); };
  const grad = (i, j) => { const S = 2 * q.cell; return [(q.h[K(i + 1, j)] - q.h[K(i - 1, j)]) / S, (q.h[K(i, j + 1)] - q.h[K(i, j - 1)]) / S]; };
  const water = pal.id.water, river = q.river;
  const top = (i, j) => { const b = q.b[K(i, j)]; return b === river ? water : (q.ground[b] || q.ground[4])[0]; };
  const side = (i, j) => { const b = q.b[K(i, j)]; return b === river ? water : (q.ground[b] || q.ground[4])[1]; };
  const g = ground(n, q.cell, H, (i, j) => q.b[K(i, j)], top, side, pal, grad);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const b = q.b[K(i, j)], w = wood[b]; if (!w) continue; const k = i * n + j, a = pal.topOf(w[0], b);
    for (let e = 0; e < 3; e++) { g.top[k * 4 + e] = u8(g.top[k * 4 + e] * (1 - w[1]) + a[e] * 0.86 * w[1]); g.side[k * 4 + e] = u8(g.side[k * 4 + e] * (1 - w[1]) + a[e] * 0.7 * w[1]); }
    g.top[k * 4 + 3] = u8(pal.looks[b].sl * 200); g.misc[k * 4 + 3] = 128;
  }
  return g;
}

// ---- boxes: per instance its corner and its size in blocks, the colour of its top and of its sides; how much of a side is
// glass and whether it shines by itself beside them
export function boxes(q, pal, bioAt) {
  const { dv, n } = q, pos = new Float32Array(n * 3), dim = new Float32Array(n * 3), top = new Uint8Array(n * 4), side = new Uint8Array(n * 4); let o = q.o, r = 0, lo = 255, hi = 0;
  for (let i = 0; i < n; i++, o += 12) {
    const x = dv.getInt16(o, true) / 2, y = dv.getUint16(o + 2, true) / 2, z = dv.getInt16(o + 4, true) / 2, w = dv.getUint8(o + 6) / 2, h = dv.getUint8(o + 7) / 2, d = dv.getUint8(o + 8) / 2, fl = dv.getUint8(o + 9), id = dv.getUint16(o + 10, true);
    pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z; dim[i * 3] = w; dim[i * 3 + 1] = h; dim[i * 3 + 2] = d;
    const b = bioAt(x + w / 2, z + d / 2), a = pal.topOf(id, b), s = pal.sideOf(id, b), leaf = pal.tint[id] === 2;
    top[i * 4] = u8(a[0]); top[i * 4 + 1] = u8(a[1]); top[i * 4 + 2] = u8(a[2]); top[i * 4 + 3] = leaf ? 128 + u8(pal.looks[b].sl * 127) : (fl & 15) * 8;      // 128 and more: leaves, how far they follow the seasons
    side[i * 4] = u8(s[0]); side[i * 4 + 1] = u8(s[1]); side[i * 4 + 2] = u8(s[2]); side[i * 4 + 3] = (fl & 16 ? 128 : 0) + Math.min(127, u8(pal.looks[b].snow * 64));
    r = Math.max(r, Math.abs(x), Math.abs(z), Math.abs(x + w), Math.abs(z + d)); lo = Math.min(lo, y); hi = Math.max(hi, y + h);
  }
  // the big ones first: from far away the smallest are not drawn (index.js), so many of them, by how large each looks
  const size = new Float32Array(n), ord = new Uint32Array(n); for (let i = 0; i < n; i++) { const w = Math.max(dim[i * 3], dim[i * 3 + 2]), h = dim[i * 3 + 1]; ord[i] = i; size[i] = Math.sqrt(Math.max(w * h, dim[i * 3] * dim[i * 3 + 2])) * (side[i * 4 + 3] > 127 ? 5 : 1); }
  ord.sort((a, b) => size[b] - size[a]);
  const re = (a, k, T) => { const o = new T(a.length); for (let i = 0; i < n; i++) for (let c = 0; c < k; c++) o[i * k + c] = a[ord[i] * k + c]; return o; };
  return { n, pos: re(pos, 3, Float32Array), dim: re(dim, 3, Float32Array), top: re(top, 4, Uint8Array), side: re(side, 4, Uint8Array), size: size.sort().reverse(), r, lo, hi };
}
// how many of them (the largest first) are at least `least` large
export function countOf(size, least) { let a = 0, b = size.length; while (a < b) { const m = (a + b) >> 1; if (size[m] >= least) a = m + 1; else b = m; } return a; }
