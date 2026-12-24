// What animals are covered with: one sheet of hides (fur, wool, feathers, scales, plate, works...), 64 pixels a tile, painted
// once and shared by every animal in the world (clay.js lays it on their blocks; looks.js says who wears what).
//
// A texel's alpha says how it takes the coat's colour: 255 - it is multiplied by it (a grain of light and dark); 180 - it keeps its
// own (a zebra's black, a rivet); 120 - its own, and it is lit from inside (a lamp, an ember).
import * as THREE from 'three';

export const TS = 64, COLS = 8, ROWS = 5;
const COAT = 255, OWN = 180, LIT = 120;
export const HIDES = ['fur', 'shag', 'wool', 'feather', 'flight', 'scale', 'scute', 'skin', 'wrinkle', 'horn', 'bone', 'zebra', 'giraffe', 'rosette', 'patch', 'shell', 'chitin', 'plate', 'hose', 'works',
  'husk', 'ember', 'lamp', 'cells', 'sore', 'membrane', 'sac', 'cable', 'dapple', 'bee', 'mane', 'seal', 'ribs', 'rust', 'carapace', 'fuzz'];
const AT = Object.fromEntries(HIDES.map((k, i) => [k, i]));
export const tileOf = (k) => { const i = AT[k]; if (i === undefined) throw new Error('no such hide: ' + k); return [i % COLS, Math.floor(i / COLS)]; };

// ---- noise that wraps at the tile's edge
const h2 = (x, y, s) => { let n = Math.imul((x & 63) + s * 131, 374761393) + Math.imul((y & 63) + s * 17, 668265263); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; };
function vn(x, y, c, s) {
  const gx = Math.floor(x / c), gy = Math.floor(y / c), n = 64 / c, fx = x / c - gx, fy = y / c - gy, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy), w = (a) => ((a % n) + n) % n;
  const a = h2(w(gx), w(gy), s), b = h2(w(gx + 1), w(gy), s), d = h2(w(gx), w(gy + 1), s), e = h2(w(gx + 1), w(gy + 1), s);
  return (a + (b - a) * sx) * (1 - sy) + (d + (e - d) * sx) * sy;
}
const q = (v, n = 6) => Math.round(v * n) / n;                    // (a few steps of light: it is pixel art)
const g = (v, a = COAT) => [v, v, v, a];
const hex = (c, k = 1, a = OWN) => [((c >> 16) & 255) / 255 * k, ((c >> 8) & 255) / 255 * k, (c & 255) / 255 * k, a];
// the nearest and second nearest of a jittered grid's points (cells c wide), and which
function cell(x, y, c, s, jit = 0.8) {
  const n = 64 / c, gx = Math.floor(x / c), gy = Math.floor(y / c); let d1 = 99, d2 = 99, id = 0;
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const cx = ((gx + i) % n + n) % n, cy = ((gy + j) % n + n) % n;
    const px = (gx + i + 0.5 + (h2(cx, cy, s) - 0.5) * jit) * c, py = (gy + j + 0.5 + (h2(cx, cy, s + 9) - 0.5) * jit) * c, d = Math.hypot(x - px, y - py);
    if (d < d1) { d2 = d1; d1 = d; id = cx * 31 + cy * 7; } else if (d < d2) d2 = d;
  }
  return [d1, d2, id];
}

const PAINT = {
  // short hair, lying back along the flank
  fur(x, y) { const s = h2(Math.floor((x + (y & 1) * 2) / 3), y, 1), c = vn(x, y, 8, 2); return g(q(0.8 + 0.16 * s + 0.12 * (c - 0.5) - (h2(x, y, 3) > 0.93 ? 0.14 : 0), 9)); },
  // long hair, hanging in locks
  shag(x, y) { const l = Math.floor((x + Math.sin(y * 0.3 + Math.floor(x / 4)) * 0.7) / 2), k = h2(l, 0, 4), t = (y + k * 40) % 16 / 16; return g(q(0.62 + 0.24 * k + 0.2 * t * t - (h2(l, y, 5) > 0.88 ? 0.12 : 0), 9)); },
  wool(x, y) { const [d1, d2] = cell(x, y, 5.333, 6, 0.7), k = d2 - d1, a = Math.atan2(y % 8 - 4, x % 8 - 4); return g(q(k < 1.1 ? 0.84 : 0.95 + 0.05 * Math.cos(a - 2 + d1 * 0.7) - d1 * 0.008, 16)); },
  // small body feathers, in rows like slates
  feather(x, y) {
    const r = Math.floor(y / 6), fx = (x + (r & 1) * 4) % 8, fy = y % 6, e = Math.abs(fx - 3.5) / 4, low = fy > 5 - (e > 0.6 ? 2 : e > 0.35 ? 1 : 0);
    return g(q(low ? 0.68 : 0.84 + 0.1 * (1 - fy / 6) + (fx === 3 || fx === 4 ? 0.06 : 0) + 0.08 * (h2(Math.floor((x + (r & 1) * 4) / 8), r, 7) - 0.5), 9));
  },
  // the long ones of a wing or a tail: side by side along v, their edges dark
  flight(x, y) { const f = x % 6, k = h2(Math.floor(x / 6), 0, 8); return g(q(f === 0 ? 0.55 : f === 3 ? 1.0 : 0.8 + 0.1 * k - (y % 16 > 12 && (x >> 1 & 1) ? 0.06 : 0), 9)); },
  scale(x, y) { const r = Math.floor(y / 4), fx = (x + (r & 1) * 2) % 4, fy = y % 4; return g(q(fy === 3 || (fy === 2 && (fx === 0)) ? 0.66 : 0.84 + (fy === 0 && fx === 1 ? 0.16 : 0) + 0.1 * (vn(x, y, 16, 9) - 0.5), 9)); },
  // a crocodile's back
  scute(x, y) { const fx = x % 8, fy = y % 8, e = Math.min(fx, 7 - fx, fy, 7 - fy); return g(q(e === 0 ? 0.52 : fy < 3 && e >= 1 ? 1.0 : 0.78 + 0.12 * (h2(x >> 3, y >> 3, 10) - 0.5) - (e >= 2 && fy > 4 ? 0.08 : 0), 9)); },
  skin(x, y) { return g(q(0.9 + 0.12 * (vn(x, y, 16, 11) - 0.5) + 0.06 * (vn(x, y, 4, 12) - 0.5) - (h2(x, y, 13) > 0.985 ? 0.1 : 0), 12)); },
  wrinkle(x, y) { const a = Math.sin(y * 0.98 + Math.sin(x * 0.196) * 1.6 + vn(x, y, 8, 14) * 3), v = Math.abs(vn(x, y, 8, 78) - 0.5) < 0.05; return g(q(0.88 + (a > 0.86 ? -0.13 : a < -0.7 ? 0.07 : 0) - (v ? 0.1 : 0) + 0.1 * (vn(x, y, 16, 15) - 0.5) - (h2(x, y, 16) > 0.95 ? 0.07 : 0), 9)); },
  horn(x, y) { return g(q(y % 5 === 0 ? 0.68 : 0.88 + 0.1 * h2(x >> 1, y, 17) - (x % 9 === 0 ? 0.08 : 0), 9)); },
  bone(x, y) { const c = vn(x, y, 16, 18), k = Math.abs(vn(x, y, 8, 19) - 0.5) < 0.035 ? 0.26 : 0; return g(q(0.9 + 0.12 * (c - 0.5) - k - (h2(x, y, 20) > 0.96 ? 0.12 : 0), 9)); },
  zebra(x, y) { const w = Math.sin((x + Math.sin(y * 0.196 + 1) * 3 + Math.sin(y * 0.49) * 1.2) * 0.785 + (vn(x, y, 32, 21) - 0.5) * 3); return w > 0.1 ? hex(0x1c1a1c, 0.9 + 0.3 * h2(x, y, 22)) : g(q(0.92 + 0.08 * h2(x >> 1, y, 23), 9)); },
  giraffe(x, y) { const [d1, d2] = cell(x, y, 10.67, 24, 0.62); return d2 - d1 < 1.5 ? hex(0xead7ae, 0.92 + 0.1 * h2(x >> 1, y, 25)) : g(q(0.7 + 0.1 * h2(x >> 1, y, 26) - (d1 < 2 ? 0.12 : 0), 9)); },
  // dark rings, and a darker ground inside them
  rosette(x, y) { const [d1, , id] = cell(x, y, 12.8, 27, 0.55), a = h2(id, 3, 28), gap = Math.abs(((Math.atan2(y - 32, x - 32) * 2 + a * 9) % 3)) < 0.45; const s = h2(Math.floor((x + (y & 1) * 2) / 3), y, 29); if (d1 > 2.6 && d1 < 4.4 && !gap) return hex(0x2a1a12, 0.8 + 0.4 * s); return g(q((d1 <= 2.6 ? 0.72 : 0.9) + 0.1 * s, 9)); },
  patch(x, y) { const v = vn(x, y, 16, 30) + 0.35 * (vn(x, y, 8, 31) - 0.5), s = h2(Math.floor((x + (y & 1) * 2) / 3), y, 32); return v > 0.52 ? hex(0xf0ece4, 0.9 + 0.1 * s) : g(q(0.82 + 0.16 * s, 9)); },
  shell(x, y) { const [d1, d2] = cell(x, y, 16, 33, 0.35), k = d2 - d1; return g(q(k < 1.6 ? 0.5 : 0.8 + (Math.floor(d1) % 3 === 0 ? 0.12 : 0) - 0.02 * d1 + 0.08 * h2(x, y, 34), 9)); },
  // plates of a hard skin, one over the next, with a light along each
  chitin(x, y) { const fy = (y + Math.round(Math.abs((x % 32) - 16) * 0.16)) % 11; return g(q(fy === 10 ? 0.42 : fy === 1 ? 1.0 : fy === 2 ? 0.92 : 0.74 - fy * 0.012 + 0.08 * (h2(x, y, 35) - 0.5), 9)); },
  // sheet metal, riveted on in a hurry
  plate(x, y) {
    const c = 21.33, px = Math.floor(x / c), py = Math.floor((y + px * 7) / 16) % 4, fx = x - px * c, fy = (y + px * 7) % 16, k = h2(px, py, 36), e = fx < 1 || fy < 1;
    if (e) return hex(0x17130f);
    if ((fx < 3.4 && fx >= 2 || fx > 18.5 && fx <= 20) && (fy === 3 || fy === 13)) return hex(0xb8aa92);
    const r = vn(x, y, 8, 37) + 0.4 * (h2(x, y, 38) - 0.5) + (fy > 11 ? 0.12 : 0);
    return r > 0.66 ? hex(r > 0.8 ? 0x9a5226 : 0x6e3a20) : g(q(0.62 + 0.26 * k + (fy === 1 ? 0.14 : 0) - (h2(x, y, 39) > 0.94 ? 0.12 : 0), 9));
  },
  hose(x, y) { const f = y % 4; return g(q(f === 0 ? 0.45 : f === 1 ? 1.0 : f === 2 ? 0.82 : 0.66, 9)); },
  // what is under the plates: rods, wheels, pipes, and a lamp here and there
  works(x, y) {
    const c = 16, cx = Math.floor(x / c), cy = Math.floor(y / c), fx = x % c, fy = y % c, k = h2(cx, cy, 40), d = Math.hypot(fx - 7.5, fy - 7.5);
    if (k < 0.3) { if (d < 6.8) { const a = Math.atan2(fy - 7.5, fx - 7.5); if (d > 5.4 && Math.sin(a * 8) > 0.1) return hex(0x0c0a0a); return d < 1.8 ? hex(0x100c0a) : hex(d > 4.6 ? 0x8a6a36 : 0x6c5028, 0.9 + 0.25 * (fy < 7 ? 1 : 0)); } return hex(0x141012); }
    if (k < 0.62) { const p = fx % 5; return p === 0 ? hex(0x0c0a0b) : hex(p === 2 ? 0x8a8a90 : 0x54545c, fy === 4 || fy === 11 ? 0.5 : 1); }
    if (k < 0.72) { return d < 2.6 ? [1, 0.62, 0.24, LIT] : d < 4 ? hex(0x6a4a2a) : hex(0x1c181a, 0.8 + 0.4 * h2(x, y, 41)); }
    const p = fy % 6; return p === 0 ? hex(0x0c0a0b) : hex(p === 2 ? 0x9a4a30 : 0x54261e, fx === 3 || fx === 12 ? 0.6 : 1);
  },
  // hide dried on over ribs, sewn up where it tore; the dark shows between
  husk(x, y) {
    const w = x + Math.sin(y * 0.2) * 1.3, r = ((w % 9) + 9) % 9, n = vn(x, y, 8, 42), hole = n > 0.7 && r > 2 && r < 8;
    if (hole) return n > 0.86 && h2(x, y, 43) > 0.86 ? [1, 0.5, 0.16, LIT] : hex(0x120c0c);
    if (Math.abs(((y + Math.floor(w / 9) * 13) % 32) - 9) < 1 && r > 3) return hex((x & 1) ? 0x2a1c18 : 0xb8a88c);
    return g(q(r < 2 ? 1.0 : r < 3 ? 0.84 : 0.62 + 0.1 * h2(x >> 1, y, 44) - 0.1 * (n > 0.6 ? 1 : 0), 9));
  },
  // a crust, split, with the fire showing
  ember(x, y) { const [d1, d2] = cell(x, y, 10.67, 45), k = d2 - d1; if (k < 0.75) return [1, 0.42 + 0.35 * vn(x, y, 16, 46), 0.08, LIT]; return g(q((k < 1.9 ? 0.6 : 0.86) + 0.1 * (h2(x, y, 47) - 0.5) - (d1 < 1.4 ? -0.1 : 0), 9)); },
  lamp(x, y) { const v = 0.88 + 0.12 * vn(x, y, 8, 48); return [v, v, v, LIT]; },
  // small pictures of 8 pixels: eyes, noses, teeth (CELLS)
  cells() { return hex(0xff00ff); },
  // skin that has been too near something
  sore(x, y) { const [d1] = cell(x, y, 16, 49), v = vn(x, y, 8, 50); if (d1 < 2.4) return hex(d1 < 1.2 ? 0xb8a03a : 0x8a2a22, 0.9 + 0.2 * h2(x, y, 51)); if (d1 < 3.6) return hex(0x6a2822); return g(q(0.8 + 0.22 * (v - 0.5) - (Math.abs(vn(x, y, 16, 52) - 0.5) < 0.03 ? 0.2 : 0) - (h2(x, y, 53) > 0.95 ? 0.12 : 0), 9)); },
  // a moth's wing: veins, dust, and an eye on it that is a lamp
  membrane(x, y) { const d = Math.hypot(x - 42, y - 28), a = Math.atan2(y - 32, x + 6); if (d < 4) return [1, 0.72, 0.34, LIT]; if (d < 6) return hex(0x1a120e); if (d < 8.5) return hex(0xb08a50); if (Math.abs(Math.sin(a * 13)) < 0.1) return g(0.5); return g(q(0.74 + 0.2 * vn(x, y, 8, 54) + 0.1 * (h2(x, y, 55) - 0.5) - (x > 58 ? 0.2 : 0), 9)); },
  // a bag of something, lit through
  sac(x, y) { const v = vn(x, y, 16, 56), k = Math.abs(vn(x, y, 8, 57) - 0.5) < 0.045; return k ? [0.42, 0.1, 0.08, LIT] : [0.75 + 0.25 * v, 0.62 + 0.3 * v, 0.55 + 0.3 * v, LIT]; },
  cable(x, y) { const f = ((x + y) % 5 + 5) % 5; return g(q(f === 0 ? 0.4 : f === 2 ? 1.0 : 0.74, 9)); },
  dapple(x, y) { const [d1, , id] = cell(x, y, 8, 58, 0.7), s = h2(Math.floor((x + (y & 1) * 2) / 3), y, 59); return d1 < 1.5 && h2(id, 1, 60) > 0.35 ? hex(0xf2e8d4) : g(q(0.82 + 0.16 * s, 9)); },
  bee(x, y) { const s = h2(x, y, 61); return y % 16 < 7 ? hex(0x1c1612, 0.9 + 0.5 * s) : g(q(0.84 + 0.16 * s, 9)); },
  mane(x, y) { const k = h2(x, 0, 62), f = h2(x, y >> 2, 63); return g(q(0.6 + 0.32 * k + 0.08 * f, 9)); },
  seal(x, y) { const [d1, , id] = cell(x, y, 8, 64, 0.8); return d1 < 1.2 + h2(id, 2, 65) * 1.4 ? g(0.55 + 0.1 * h2(x, y, 66)) : g(q(0.9 + 0.08 * (vn(x, y, 16, 67) - 0.5), 12)); },
  // bones, bare, with the dark behind them
  ribs(x, y) { const r = (((x + Math.sin(y * 0.1) * 2.5) % 8) + 8) % 8; return r < 3 ? g(q(r < 1 ? 0.72 : 1.0 - (h2(x, y, 68) > 0.9 ? 0.2 : 0), 9)) : h2(x >> 1, y >> 1, 69) > 0.93 ? hex(0x5a1c16) : hex(0x110b0b, 0.8 + 0.6 * h2(x, y, 70)); },
  rust(x, y) { const v = vn(x, y, 8, 71) + 0.5 * (h2(x, y, 72) - 0.5); return v > 0.62 ? hex(0x8a4a24, 0.8 + 0.3 * h2(x, y, 73)) : v < 0.28 ? hex(0x2a211c) : g(q(0.78 + 0.16 * h2(x >> 1, y, 74), 9)); },
  carapace(x, y) { const v = vn(x, y, 16, 75), d = h2(x, y, 76); return g(q(0.82 + 0.2 * (v - 0.5) + (d > 0.94 ? 0.16 : d < 0.05 ? -0.2 : 0) - (y % 64 > 58 ? 0.2 : 0), 9)); },
  fuzz(x, y) { return g(q(0.7 + 0.3 * h2(x, y, 77), 7)); },
};

// ---- eyes, noses and teeth: 8 x 8 pixels each, drawn as text ('.' the coat; CK: the colours)
const CK = { k: 0x100c0c, w: 0xf6f2ea, y: 0xf0b838, o: 0xd87820, r: 0xc03028, b: 0x5a3a20, d: 0x2a1c14, g: 0x8a9a3a, p: 0xe08a94, P: 0xb05a66, n: 0x3a2c2a, c: 0xd8ccae, C: 0x9a8a68, s: 0x3a4048, S: 0x7a848c, v: 0x4a78a8 };
const LK = { R: [1, 0.2, 0.1], A: [1, 0.68, 0.2], L: [1, 0.9, 0.62], G: [0.75, 1, 0.45] };
export const CELL = {
  dark: 'kkkkkkkk kkkkkkkk kwwkkkkk kwwkkkkk kkkkkkkk kkkkkkkk kkkkkkbk kkkkkkkk',
  brown: 'kkkkkkkk kbbbbbbk bbkkkbbb bwwkkkbb bwwkkkbb bbkkkbbb kbbbbbbk kkkkkkkk',
  amber: 'kkkkkkkk kooyyook oyykkyyo oywwkyyo oykkkyyo oyykkyyo kooyyook kkkkkkkk',
  slot: 'dddddddd dyyyyyyd yyyyyyyy ykkkkkky ykwwkkky yyyyyyyy dyyyyyyd dddddddd',
  slit: 'kkkkkkkk kgyykyyk gyykkyyg gywkkyyg gyykkyyg gyykkyyg kgyykyyk kkkkkkkk',
  owl: 'koooooko oyyyyyyo oyykkkyo oykwwkky oykwkkky oyykkkyo oyyyyyyo koooooko',
  fish: 'SSSSSSSS SwwwwwwS wwkkkkww wwkwwkww wwkwkkww wwkkkkww SwwwwwwS SSSSSSSS',
  lamp: 'RRRRRRRR RAAAAAAR RALLLLAR RALLLLAR RALLLLAR RALLLLAR RAAAAAAR RRRRRRRR',
  red: 'kkkkkkkk kRRRRRRk RRAAAARR RALLLLAR RALLLLAR RRAAAARR kRRRRRRk kkkkkkkk',
  lens: 'ssssssss sSSSSSSs sSkkkkSs sSkRRkSs sSkRAkSs sSkkkkSs sSSSSSSs ssssssss',
  nose: 'kkkkkkkk kkwkkkkk kkkkkkkk knkkkknk knnkknnk kkkkkkkk .kkkkkk. ..kkkk..',
  pink: 'pppppppp pppppppp pppppppp pPppppPp pPPppPPp pppPPppp .pppppp. ..pppp..',
  disc: '.pppppp. pppppppp pPPppPPp pPkppkPp pPkppkPp pPPppPPp pppppppp .PPPPPP.',
  teeth: 'dddddddd wdwdwdwd wdwdwdwd cdcdcdcd dddddddd dcdcdcdc dwdwdwdw dddddddd',
  maw: 'krrrrrrk rwkwwkwr rwkwwkwr rkkkkkkr rkkkkkkr rwkwwkwr rwkwwkwr krrrrrrk',
  grille: 'ssssssss skkkkkks sSSSSSSs skAkkAks sSSSSSSs skkkkkks sSSSSSSs ssssssss',
};
const CN = Object.keys(CELL);
export const cellOf = (k) => { const i = CN.indexOf(k); if (i < 0) throw new Error('no such cell: ' + k); return [i % 8, Math.floor(i / 8)]; };

let sheet = null;
export function hideSheet() {
  if (sheet) return sheet;
  const W = TS * COLS, H = TS * ROWS, d = new Uint8Array(W * H * 4), b = (v) => Math.max(0, Math.min(255, Math.round(v * 255)));
  HIDES.forEach((name, i) => {
    const ox = (i % COLS) * TS, oy = Math.floor(i / COLS) * TS, f = PAINT[name];
    for (let y = 0; y < TS; y++) for (let x = 0; x < TS; x++) { const c = f(x, y), o = ((oy + y) * W + ox + x) * 4; d[o] = b(c[0]); d[o + 1] = b(c[1]); d[o + 2] = b(c[2]); d[o + 3] = c[3]; }
  });
  const [cx, cy] = tileOf('cells');
  CN.forEach((name, i) => CELL[name].split(' ').forEach((row, y) => [...row].forEach((ch, x) => {
    const o = ((cy * TS + Math.floor(i / 8) * 8 + y) * W + cx * TS + (i % 8) * 8 + x) * 4, c = ch === '.' ? [1, 1, 1, COAT] : LK[ch] ? [...LK[ch], LIT] : hex(CK[ch]);
    d[o] = b(c[0]); d[o + 1] = b(c[1]); d[o + 2] = b(c[2]); d[o + 3] = c[3];
  })));
  sheet = new THREE.DataTexture(d, W, H, THREE.RGBAFormat);
  sheet.magFilter = sheet.minFilter = THREE.NearestFilter; sheet.generateMipmaps = false; sheet.colorSpace = THREE.SRGBColorSpace; sheet.flipY = false; sheet.isShared = true; sheet.needsUpdate = true;
  return sheet;
}
