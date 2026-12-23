// The hive's tiles as a wall is built of them, fast: node --import gl/three_hook.mjs tiles.mjs <registry.json|data.json> out.png [--raw]
// left: at 1 m (texels), middle: at 6 m, right: at 25 m; top: carapace with bone strips and flesh patches, below: bone wall, deck floor.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { writePng } from './gl/png.mjs';
const { buildBlockTextures, paint, S } = await import(pathToFileURL(path.join(process.env.WEB, 'js/textures.js')).href);
let reg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); if (reg.registry) reg = reg.registry;
const blocks = reg.blocks.filter((b) => /^hollow_/.test(b.name));
const t0 = Date.now(), c0 = process.cpuUsage(), tex = buildBlockTextures(blocks, []); console.log('painted', tex.count, 'in', Date.now() - t0, 'ms wall,', Math.round(process.cpuUsage(c0).user / 1000), 'ms cpu');
const extra = [], L = (n) => { if (tex.index.has(n)) return tex.index.get(n); let i = extra.findIndex((e) => e.n === n); if (i < 0) { i = extra.length; extra.push({ n, d: paint(n).d }); } return 5000 + i; };
const GAIN = +(process.env.GAIN || 1.9);
// mips of a layer by box filter in display space (as the GPU does)
const mips = new Map();
function mip(l, k) { const key = l * 8 + k; if (mips.has(key)) return mips.get(key); let m; if (k === 0) { m = Float32Array.from(l >= 5000 ? extra[l - 5000].d : tex.data.subarray(l * S * S * 4, (l + 1) * S * S * 4)); } else { const p = mip(l, k - 1), n = S >> (k - 1), h = n >> 1; m = new Float32Array(h * h * 4); for (let y = 0; y < h; y++) for (let x = 0; x < h; x++) for (let c = 0; c < 4; c++) m[(y * h + x) * 4 + c] = (p[((y * 2) * n + x * 2) * 4 + c] + p[((y * 2) * n + x * 2 + 1) * 4 + c] + p[((y * 2 + 1) * n + x * 2) * 4 + c] + p[((y * 2 + 1) * n + x * 2 + 1) * 4 + c]) / 4; } mips.set(key, m); return m; }
const W = 1500, H = 1180, img = new Uint8Array(W * H * 4).fill(255); for (let i = 0; i < W * H; i++) { img[i * 4] = img[i * 4 + 1] = img[i * 4 + 2] = 20; }
const nz = (x, y) => { const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453; return s - Math.floor(s); };
const smoothN = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi; return (nz(xi, yi) * (1 - fx) + nz(xi + 1, yi) * fx) * (1 - fy) + (nz(xi, yi + 1) * (1 - fx) + nz(xi + 1, yi + 1) * fx) * fy; };
const wall = (cx, cy) => (((cx % 5) + 5) % 5 === 0 ? 'hollow_bone' : smoothN(cx * 0.45 + 3, cy * 0.5) > 0.7 ? 'hollow_flesh' : 'hollow_carapace');
const kinds = { wall, bone: () => 'hollow_bone', deck: () => 'hollow_deck', flesh: () => 'hollow_flesh', cara: () => 'hollow_carapace', ctop: () => 'hollow_carapace_top', btop: () => 'hollow_bone_top' };
function panel(px, py, w, h, ppm, kind, ox = 0, oy = 0) {
  const lod = Math.max(0, Math.log2(S / ppm)), k = Math.min(5, Math.floor(lod)), f = Math.min(1, lod - k), n0 = S >> k, n1 = S >> Math.min(5, k + 1);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = x / ppm + ox, v = y / ppm + oy, nm = (kinds[kind] ? kinds[kind](Math.floor(u), Math.floor(v)) : 'hollow_' + kind), G = process.env.FLAT ? null : cut(nm, Math.floor(u), Math.floor(v)), l = G ? G.l : L(nm), a = mip(l, k), b = mip(l, Math.min(5, k + 1));
    const uu = G && G.mu ? 0.99999 - (u - Math.floor(u)) : u - Math.floor(u), vv = G && G.mv ? 0.99999 - (v - Math.floor(v)) : v - Math.floor(v), ia = (Math.floor(vv * n0) * n0 + Math.floor(uu * n0)) * 4, ib = (Math.floor(vv * n1) * n1 + Math.floor(uu * n1)) * 4, o = ((py + y) * W + px + x) * 4;
    for (let c = 0; c < 3; c++) img[o + c] = Math.max(0, Math.min(255, (a[ia + c] * (1 - f) + b[ib + c] * f) * GAIN));
  }
}
const hash = (x, y, z) => { let h = (x * 374761393 + y * 668265263 + z * 2147483647) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const KIND = { hollow_carapace: 1, hollow_flesh: 2, hollow_deck: 3, hollow_bone: 4 };
function cut(name, X, y) {
  const g = tex.big && tex.big[name]; if (!g) return null;
  const [first, w, h, n] = g, kind = KIND[name], down = y, bay = Math.floor(X / w), lots = Math.floor(hash(bay, 0, kind === 3 ? 3 : 1) * 4096);
  let col = ((X % w) + w) % w, row, pic = 0, mu = false, mv = false;
  if (lots & 1) { mu = true; col = w - 1 - col; }
  { row = (((down + ((lots >> 1) & 7)) % h) + h) % h; if (n > 1 && ((lots >> 4) & 15) < 6) pic = 1; }
  return { l: first + (pic * h + row) * w + col, mu, mv };
}
const ks = (process.argv[4] && !process.argv[4].startsWith('--') ? process.argv[4] : 'wall,bone,deck').split(',');
const rh = Math.floor((H - 10 * (ks.length + 1)) / ks.length);
ks.forEach((k, i) => { const y = 10 + i * (rh + 10); panel(10, y, 500, rh, 200, k, k === 'wall' ? -0.75 : 0.1, 0); panel(520, y, 560, rh, 56, k); panel(1090, y, 400, rh, 14, k); });
writePng(process.argv[3], W, H, img);
