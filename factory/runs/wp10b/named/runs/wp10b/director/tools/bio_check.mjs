// WP-10b A scratch: the bio layers' means (rgb luminance, alpha) and a PNG of the layers 8x (never in the repository)
import { pathToFileURL } from 'node:url';
import fs from 'node:fs';
const stage = process.argv[2], out = process.argv[3];
const TX = await import(pathToFileURL(stage + '/js/textures.js').href);
const PM = await import(pathToFileURL(stage + '/js/hollow/panel_math.js').href);
const L = TX.bioLayers({ glyphs: PM.GLYPHS });
const N = 1024;
console.log('layers', L.count, L.names.join(','));
for (const n of L.names) { const i = L.index.get(n), d = L.data.subarray(i * N * 4, (i + 1) * N * 4); let s = 0, a = 0; for (let k = 0; k < N; k++) { s += d[k * 4] * 0.299 + d[k * 4 + 1] * 0.587 + d[k * 4 + 2] * 0.114; a += d[k * 4 + 3]; } console.log(n.padEnd(12), 'lum', (s / N / 255).toFixed(3), 'alpha', (a / N / 255).toFixed(3)); }
if (out) {
  const { writePNG } = await import(pathToFileURL(process.argv[4]).href);
  const sc = 8, cols = 7, rows = Math.ceil(L.count / cols) * 2, Wd = cols * (32 * sc + 4), Hd = rows * (32 * sc + 4);
  const img = new Uint8Array(Wd * Hd * 4).fill(40);
  L.names.forEach((n, li) => {
    const d = L.data.subarray(li * N * 4, (li + 1) * N * 4), cx = (li % cols) * (32 * sc + 4), cy = Math.floor(li / cols) * 2 * (32 * sc + 4);
    for (let y = 0; y < 32 * sc; y++) for (let x = 0; x < 32 * sc; x++) {
      const k = (Math.floor(y / sc) * 32 + Math.floor(x / sc)) * 4;
      let o = ((cy + y) * Wd + cx + x) * 4;
      img[o] = d[k]; img[o + 1] = d[k + 1]; img[o + 2] = d[k + 2]; img[o + 3] = 255;
      o = ((cy + 32 * sc + 4 + y) * Wd + cx + x) * 4;
      img[o] = img[o + 1] = img[o + 2] = d[k + 3]; img[o + 3] = 255;
    }
  });
  writePNG(out, Wd, Hd, img);
  console.log('wrote', out);
}
