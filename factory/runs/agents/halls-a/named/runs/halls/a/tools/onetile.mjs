// onetile.mjs <out.png> <block> <web> [<web> ...]: one 1 m tile, 3 x 3 of it at 6 x and 12 x 8 of it at 1.5 x, for each web folder side by side
import path from 'node:path'; import { pathToFileURL } from 'node:url';
import { polyfill } from './client.mjs'; import { writePng } from './gl/png.mjs';
polyfill(8, 8);
const [, , out, name, ...webs] = process.argv, W = 3 * 32 * 6, H = W + 12 * 32, img = new Uint8Array((W + 12) * webs.length * H * 4).fill(40);
for (let q = 0; q < webs.length; q++) {
  const { paint } = await import(pathToFileURL(path.join(webs[q], 'js/textures.js')).href), D = paint(name).d;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const u = y < W ? (x / 6 | 0) % 32 : (x / 1.5 | 0) % 32, v = y < W ? (y / 6 | 0) % 32 : ((y - W) / 1.5 | 0) % 32, o = (y * (W + 12) * webs.length + q * (W + 12) + x) * 4, k = (v * 32 + u) * 4; for (let c = 0; c < 3; c++) img[o + c] = Math.min(255, D[k + c] * 1.5); img[o + 3] = 255; }
}
for (let i = 3; i < img.length; i += 4) img[i] = 255;
writePng(out, (W + 12) * webs.length, H, img); process.exit(0);
