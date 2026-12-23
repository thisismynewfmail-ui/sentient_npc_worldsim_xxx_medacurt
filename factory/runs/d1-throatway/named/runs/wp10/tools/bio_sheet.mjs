// the bio layers as a sheet: each layer 8x, rgb over a checker (alpha shown) and, for the glyph layers, every channel
import { writePNG } from './png.mjs';
const root = process.argv[2], out = process.argv[3];
const TX = await import(root + '/web/js/textures.js');
const PM = await import(root + '/web/js/hollow/panel_math.js');
const t0 = performance.now();
const B = TX.bioLayers({ glyphs: PM.GLYPHS });
console.log('painted', B.count, 'layers in', (performance.now() - t0).toFixed(1), 'ms');
const Z = 8, S = 32, cols = 5, pad = 6;
const tiles = [];
for (let i = 0; i < B.count; i++) tiles.push({ i, ch: -1 });
for (const L of [9, 10, 11]) for (let c = 0; c < 4; c++) tiles.push({ i: L, ch: c });
const rows = Math.ceil(tiles.length / cols);
const W = cols * (S * Z + pad) + pad, H = rows * (S * Z + pad) + pad;
const img = new Uint8Array(W * H * 4).fill(40);
for (let k = 3; k < img.length; k += 4) img[k] = 255;
tiles.forEach((tl, n) => {
  const ox = pad + (n % cols) * (S * Z + pad), oy = pad + Math.floor(n / cols) * (S * Z + pad);
  for (let y = 0; y < S * Z; y++) for (let x = 0; x < S * Z; x++) {
    const sx = Math.floor(x / Z), sy = Math.floor(y / Z), si = (tl.i * S * S + sy * S + sx) * 4;
    const chk = ((x >> 4) + (y >> 4)) & 1 ? 90 : 60;
    let r, g, b;
    if (tl.ch >= 0) { const v = B.data[si + tl.ch]; r = g = b = v; }
    else { const a = B.data[si + 3] / 255; r = B.data[si] * a + chk * (1 - a); g = B.data[si + 1] * a + chk * (1 - a); b = B.data[si + 2] * a + chk * (1 - a); }
    const di = ((oy + y) * W + ox + x) * 4; img[di] = r; img[di + 1] = g; img[di + 2] = b; img[di + 3] = 255;
  }
});
writePNG(out, W, H, img);
console.log('wrote', out, W, H, B.names.join(','));
