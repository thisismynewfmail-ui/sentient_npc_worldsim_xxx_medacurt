// item_sheet.mjs <worktree> <items.json> <out.ppm>: the drawn item sprites at 12x, without a browser
import fs from 'node:fs';
const [w, items, out] = process.argv.slice(2);
globalThis.document = { createElement: () => { const c = { getContext: () => ({ createImageData: (a, b) => ({ data: new Uint8ClampedArray(a * b * 4) }), putImageData: (i) => { c.img = i.data; } }), toDataURL: () => '' }; return c; } };
const { drawSprite } = await import(w + '/web/js/sprites.js');
const L = JSON.parse(fs.readFileSync(items)).filter(([k, s]) => s && s.t !== 'block' && !k.startsWith('b:'));
const Z = 12, COLS = 7;
const n0 = drawSprite(L[0][1]); const S = n0.width; const cell = S * Z + 12, H = Math.ceil(L.length / COLS) * cell, Wd = COLS * cell;
const px = Buffer.alloc(Wd * H * 3, 60);
L.forEach(([k, s], j) => { const c = drawSprite(s); const gx = (j % COLS) * cell + 6, gy = Math.floor(j / COLS) * cell + 6;
  for (let y = 0; y < S * Z; y++) for (let x = 0; x < S * Z; x++) { const i = ((y / Z | 0) * S + (x / Z | 0)) * 4, a = c.img[i + 3] / 255, d = ((gy + y) * Wd + gx + x) * 3; for (let q = 0; q < 3; q++) px[d + q] = c.img[i + q] * a + px[d + q] * (1 - a); } });
fs.writeFileSync(out, Buffer.concat([Buffer.from(`P6 ${Wd} ${H} 255\n`), px])); console.log(L.map(([k]) => k).join(' '));
