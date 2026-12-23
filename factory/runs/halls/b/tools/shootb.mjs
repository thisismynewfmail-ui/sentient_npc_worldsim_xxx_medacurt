// Pictures of the halls (art explorer B) without a browser: A's Node client over Mesa, C's world dump, my shots in the hive's LOCAL coordinates.
//   WEB=$PWD/web node --import tools/gl/three_hook.mjs tools/shootb.mjs --world <dir> --shots a,b|file.json --out <dir> [--size 960x540] [--halls on|off] [--set k=v,..]
//     [--mood r,g,b,min] [--sheet name.jpg] [--quality high|low] [--only sanguine,...]
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { openClient, stats } from './client.mjs';
import { writePng } from './gl/png.mjs';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const here = path.dirname(new URL(import.meta.url).pathname), web = process.env.WEB;
const [w, h] = (A.size || '960x540').split('x').map(Number);
const D = JSON.parse(fs.readFileSync(path.join(A.world, 'data.json'), 'utf8'));
const b = fs.readFileSync(path.join(A.world, 'world.bin')), chunks = new Map();
for (let o = 4; o + 12 <= b.length;) { const cx = b.readInt32LE(o), cz = b.readInt32LE(o + 4), n = b.readUInt32LE(o + 8); o += 12; chunks.set(cx + ',' + cz, b.subarray(o, o + n)); o += n; }
const H = D.hive, data = { registry: { blocks: D.blocks, stations: D.stations || [] }, plan: D.plan, hives: [{ id: H.id, name: 'T', x: H.x, z: H.z, y: H.y, r: 60, visited: true, alive: true, near: null, size: H.size, doctrine: H.doctrine }], states: [], levels: null };
const t0 = Date.now(), T = () => ((Date.now() - t0) / 1000).toFixed(1) + 's';
const C = await openClient({ web, place: chunks, data, w, h, log: () => {}, settings: A.quality === 'low' ? { graphics: { npc_detail: 'low' } } : {} });
console.log('open', T(), 'errs', C.errs.slice(0, 5).join(' | ').slice(0, 1200));
const hub = C.game.hollow, halls = hub && hub.halls;
if (halls) { halls.on = A.halls !== 'off'; if (A.set) for (const kv of A.set.split(',')) { const [k, v] = kv.split('='); halls.tune[k] = Number(v); } if (A.only) halls.only = new Set(A.only.split(',')); }
const all = JSON.parse(fs.readFileSync(path.join(here, 'shots.json'), 'utf8'));
const list = !A.shots ? Object.keys(all) : A.shots.endsWith('.json') ? Object.keys(Object.assign(all, JSON.parse(fs.readFileSync(A.shots, 'utf8')))) : A.shots.split(',').flatMap((n) => (n.endsWith('*') ? Object.keys(all).filter((k) => k.startsWith(n.slice(0, -1))) : [n]));
const o = D.L2W.o, X = D.L2W.x, Z = D.L2W.z, L = (p) => [o[0] + 0.5 + (X[0] - o[0]) * (p[0] - 0.5) + (Z[0] - o[0]) * (p[2] - 0.5), o[1] + p[1], o[2] + 0.5 + (X[2] - o[2]) * (p[0] - 0.5) + (Z[2] - o[2]) * (p[2] - 0.5)];
const res = {}, shots = [];
fs.mkdirSync(A.out, { recursive: true });
for (const name of list) {
  const s = all[name]; if (!s) { console.log('no shot', name); continue; }
  const p = L(s.p), t = L(s.t), dx = t[0] - p[0], dy = t[1] - p[1], dz = t[2] - p[2];
  const cam = { pos: p, yaw: Math.atan2(-dx, -dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)), fov: s.fov || 75, hour: 13, load: 5, mesh: 4 };
  C.view(cam);
  if (halls && halls.on) { for (let i = 0; i < 3; i++) C.frame(0.05); const b0 = Date.now(); halls.buildNow && halls.buildNow(); res[name + ':build'] = Date.now() - b0; }
  const mm = A.mood ? A.mood.split(',').map(Number) : null;
  if (mm && hub.devices && hub.devices.U) C.onFrame = () => { };
  const r = C.shot(cam, path.join(A.out, name + '.png'), +(A.frames || s.frames || 30));
  shots.push([name, r.px]); delete r.px;
  if (halls && halls.stats) r.halls = halls.stats();
  res[name] = r;
  console.log(name, T(), JSON.stringify(r));
}
fs.writeFileSync(path.join(A.out, 'stats.json'), JSON.stringify(res, null, 1));
if (C.errs.length) console.log('messages:', C.errs.length, C.errs.slice(0, 8).join('\n---\n').slice(0, 5000));
if (halls && halls.errors) console.log('halls errors', JSON.stringify(halls.errors).slice(0, 2000));
// a sheet: every shot at half size, two or three a row
if (A.sheet && shots.length) {
  const k = +(A.scale || 1), cols = shots.length < 2 ? 1 : shots.length < 5 ? 2 : 3, sw = Math.round(w * k), sh = Math.round(h * k), rows = Math.ceil(shots.length / cols), S = new Uint8Array(cols * sw * rows * sh * 4).fill(255);
  shots.forEach(([, px], n) => { const ox = (n % cols) * sw, oy = Math.floor(n / cols) * sh; for (let y = 0; y < sh; y++) for (let x = 0; x < sw; x++) { const a = (Math.floor(y / k) * w + Math.floor(x / k)) * 4, d = ((oy + y) * cols * sw + ox + x) * 4; S[d] = px[a]; S[d + 1] = px[a + 1]; S[d + 2] = px[a + 2]; } });
  writePng(path.join(A.out, A.sheet), cols * sw, rows * sh, S);
}
console.log('all', T());
process.exit(0);
