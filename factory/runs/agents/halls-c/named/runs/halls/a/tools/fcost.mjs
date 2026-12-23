// fcost.mjs: what a picture costs to draw, in processor time of all threads (llvmpipe runs the shaders on the CPU, so arithmetic counts): the median of n renders of each shot
//   WEB=<web folder> node --import ./gl/three_hook.mjs fcost.mjs --place world.bin --data data.json --shots shots.json [--n 5] [--size 960x540] [--out file.json]
import fs from 'node:fs';
import { openClient, aim } from './client.mjs';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const [w, h] = (A.size || '960x540').split('x').map(Number), data = JSON.parse(fs.readFileSync(A.data, 'utf8')), n = +(A.n || 5);
const C = await openClient({ web: process.env.WEB, place: A.place, data, w, h, log: () => {}, settings: A.settings ? JSON.parse(A.settings) : {} });
const res = {};
for (const s of JSON.parse(fs.readFileSync(A.shots, 'utf8'))) {
  const sh = Object.assign({}, s.look && !s.keepAim ? aim(s.pos, s.look) : s, { hour: s.hour, frames: s.frames });
  const r = C.shot(sh, null, +(A.frames || 40)), ms = [];
  for (let i = 0; i < n; i++) { const a = process.cpuUsage(); C.renderer.render(C.scene, C.cam); C.gl.grab(); const b = process.cpuUsage(a); ms.push((b.user + b.system) / 1000); }
  ms.sort((a, b) => a - b); res[s.name] = { cpu_ms: +ms[n >> 1].toFixed(0), min: +ms[0].toFixed(0), draws: r.draws, tris: r.tris, mean: r.mean };
  console.log(s.name, JSON.stringify(res[s.name]));
}
if (A.out) fs.writeFileSync(A.out, JSON.stringify(res, null, 1));
process.exit(0);
