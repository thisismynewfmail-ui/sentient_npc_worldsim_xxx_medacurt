// shimmer.mjs: does a surface crawl when the eye moves? The camera steps 5 cm (sideways, forward) and every three pictures in a row are
// compared: |b - (a + c) / 2| in luma - small for a form that simply slides past, large for one that sparkles.
//   ... shimmer.mjs --place P --data D --out dir --pos x,y,z --look x,y,z [--step 0.05] [--n 7] [--size 960x540] [--name wall]
import fs from 'node:fs';
import path from 'node:path';
import { openClient, aim } from './client.mjs';
import { writePng } from './gl/png.mjs';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const [w, h] = (A.size || '960x540').split('x').map(Number), n = +(A.n || 7), step = +(A.step || 0.05);
const C = await openClient({ web: process.env.WEB, place: A.place, data: JSON.parse(fs.readFileSync(A.data, 'utf8')), w, h });
const v3 = (s) => s.split(',').map(Number), P = v3(A.pos), L = v3(A.look), d = [L[0] - P[0], 0, L[2] - P[2]], l = Math.hypot(d[0], d[2]), F = [d[0] / l, d[2] / l], S = [-F[1], F[0]], name = A.name || 'shimmer', rep = {};
const a0 = aim(P, L);
for (const [dir, V] of [['side', S], ['forward', F]]) {
  const Y = [];
  for (let i = 0; i < n; i++) {
    const pos = [P[0] + V[0] * step * i, P[1], P[2] + V[1] * step * i];
    const r = C.shot({ pos, yaw: a0.yaw, pitch: a0.pitch, hour: 13 }, i === 0 || i === n - 1 ? path.join(A.out, name + '_' + dir + i + '.png') : null, i === 0 ? 60 : 0), y = new Float32Array(w * h);
    for (let k = 0; k < w * h; k++) y[k] = (r.px[k * 4] * 0.299 + r.px[k * 4 + 1] * 0.587 + r.px[k * 4 + 2] * 0.114) / 255;
    Y.push(y);
  }
  let sum = 0, big = 0, m = 0, lum = 0; const hist = new Float64Array(256), heat = new Uint8Array(w * h * 4).fill(255);
  for (let i = 1; i < n - 1; i++) for (let k = 0; k < w * h; k++) { const q = Math.abs(Y[i][k] - (Y[i - 1][k] + Y[i + 1][k]) / 2); sum += q; lum += Y[i][k]; m++; if (q > 0.1) big++; hist[Math.min(255, Math.floor(q * 255))]++; if (i === 2) { const g = Math.min(255, q * 1500); heat[k * 4] = heat[k * 4 + 1] = heat[k * 4 + 2] = g; } }
  let c = 0, p99 = 0; for (let i = 0; i < 256; i++) { c += hist[i]; if (c >= m * 0.99) { p99 = i / 255; break; } }
  rep[dir] = { mean: +(sum / m).toFixed(5), relative: +(sum / lum).toFixed(4), p99: +p99.toFixed(3), over01: +(100 * big / m).toFixed(3) + ' %', luma: +(lum / m).toFixed(4) };
  writePng(path.join(A.out, name + '_' + dir + '_heat.png'), w, h, heat);
}
console.log(name, JSON.stringify(rep)); fs.writeFileSync(path.join(A.out, name + '.json'), JSON.stringify(rep, null, 1));
if (C.errs.length) console.log('messages', C.errs.slice(0, 3).join('\n').slice(0, 1500));
process.exit(0);
