// node --import gl/three_hook.mjs shoot.mjs --place dir/world.bin --data dir/data.json --out dir --halls a,b,c [--hour 13] [--size 1280x720]
import fs from 'node:fs';
import path from 'node:path';
import { openClient, hallCams, aim, EYE } from './client.mjs';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const [w, h] = (A.size || '1280x720').split('x').map(Number);
const data = JSON.parse(fs.readFileSync(A.data, 'utf8'));
// (--alias coil_hall=yard,hub=assay_hall: halls under other names, to see the moods of halls that do not exist yet)
if (typeof A.alias === 'string') for (const q of A.alias.split(',')) { const [from, to] = q.split('='); for (const h of data.plan.halls) if (h.id === from) h.id = to; }
const web = process.env.WEB;
const t0 = Date.now();
const C = await openClient({ web, place: A.place, data, w, h, log: (...a) => console.log(...a), settings: A.settings ? JSON.parse(A.settings) : {} });
console.log('open', ((Date.now() - t0) / 1000).toFixed(1) + 's');
const cams = data.plan ? hallCams(data.plan) : {};
// (--racks lines.json [--least 0.46]: stand-in racks on overhead rails, see racks.mjs)
let racks = null;
const rackLines = A.racks ? JSON.parse(fs.readFileSync(A.racks, 'utf8')) : null;
async function hang() {
  if (racks || !rackLines || !(C.game.hollow && C.game.hollow.devices)) return;
  const R = await import('./racks.mjs'), bio = await import('file://' + web + '/js/hollow/biomech.js'), bm = await import('file://' + web + '/js/hollow/bmat.js');
  racks = R.addRacks(C, { bio, bm }, rackLines, { least: +(A.least || 0) }); console.log('racks', racks.n);
}
const list = A.halls ? A.halls.split(',') : A.shots ? JSON.parse(fs.readFileSync(A.shots, 'utf8')) : Object.keys(cams);
const res = {};
for (const it of list) {
  const s = typeof it === 'string' ? cams[it] : it, name = typeof it === 'string' ? it : it.name;
  if (!s) { console.log('no camera', name); continue; }
  const PH = globalThis.__ph || (globalThis.__ph = await import('file://' + web + '/js/physics.js'));
  C.view(s);
  await hang();
  // (--pw 0.15 / a shot's pw: the decks' power; --dead / a shot's dead: the hive given up)
  const pw = s.pw !== undefined ? s.pw : A.pw !== undefined ? +A.pw : data.plan || data.hives ? 1 : undefined, dead = s.dead !== undefined ? s.dead : !!A.dead;
  if (C.game.hollow && pw !== undefined) for (const h of C.game.hives) { h.alive = !dead; C.game.hollow.onMsg({ t: 'hollow', kind: 'levels', hive: h.id, pw: Array.isArray(pw) ? pw : [pw, pw, pw] }); }
  // (--ways [stock 0..20]: the racks of the plan's `ways` running (hollow/ways.js, when the web folder has it), every load at that stock; --halt: they stand)
  if (A.ways && C.game.hollow && data.plan && data.plan.ways) {
    const { LOADS } = await import('file://' + web + '/js/hollow/vessels.js'), W = {}, q = {}, v = A.halt ? 0 : 0.9, stock = typeof A.ways === 'string' ? +A.ways : 15;
    for (const w of data.plan.ways) W[w.id] = [3.3, v * (w.k || 1), v * (w.k || 1), 1, A.halt ? 'halt' : 'run'];
    for (const l of LOADS) q[l] = stock;
    C.game.hollow.onMsg({ t: 'hollow', kind: 'ways', hive: data.plan.hive, w: W, q, ride: [] });
  }
  // (--movers [belt,rope,hoist,screw,hopper]: stand-ins for the other ways of transport in the hall that is looked at, movers.mjs)
  if (A.movers && data.plan && C.game.hollow && C.game.hollow.devices) {
    const { addMovers } = await import('./movers.mjs'), bio = await import('file://' + web + '/js/hollow/biomech.js'), bm = await import('file://' + web + '/js/hollow/bmat.js');
    if (globalThis.__mv) C.scene.remove(globalThis.__mv);
    C.T = (await import('file://' + web + '/js/shapes.js')).T;
    const hl = data.plan.halls.find((h) => h.id === (s.hall_of || (s.hall && s.hall.id) || name)), dk = hl && data.plan.decks.find((d) => d.id === hl.deck);
    globalThis.__mv = hl ? addMovers(C, { bio, bm }, hl, dk ? dk.y0 : hl.box[1], { only: typeof A.movers === 'string' ? A.movers : null }) : null;
  }
  const spot = s.exact ? s.pos : clearSpot(C.world, PH, s.pos, s.look, s.hall !== undefined);
  const sh = Object.assign({}, spot && s.look ? aim(spot, s.look) : s, { hour: A.hour !== undefined ? +A.hour : s.hour, name });
  if (s.keepAim) { sh.yaw = s.yaw; sh.pitch = s.pitch; }
  const r = C.shot(sh, path.join(A.out, name + '.png'), +(A.frames || 60)); delete r.px; res[name] = r;
  console.log(name, JSON.stringify(r));
  if (A.probe && !globalThis.__probed) { globalThis.__probed = 1; for (const q of A.probe.split(';')) { const [x, y, z] = q.split(',').map(Number); console.log('light at', q, JSON.stringify(C.world.lightAt(x, y, z)), 'mood', JSON.stringify([...(C.game.hollow.mood && C.game.hollow.mood.at(x + 0.5, y + 0.5, z + 0.5) || [])].map((v) => +v.toFixed(2)))); } }
}
fs.writeFileSync(path.join(A.out, 'stats.json'), JSON.stringify(res, null, 1));
if (C.errs.length) console.log('messages:', C.errs.length, C.errs.slice(0, 6).join('\n---\n').slice(0, 3000));
console.log('all', ((Date.now() - t0) / 1000).toFixed(1) + 's');
process.exit(0);
function clearSpot(w, PH, p, t, ground) {
  const solid = (x, y, z) => PH.blockBoxes(w, Math.floor(x), y, Math.floor(z)).length > 0, free = (x, y, z) => !PH.collides(w, x, y - 1.0, z, 0.2, 1.2);
  const dx = t[0] - p[0], dz = t[2] - p[2], L = Math.hypot(dx, dz), ux = L > 1e-6 ? dx / L : 0, uz = L > 1e-6 ? dz / L : 0, steps = [];
  for (let d = 0; d <= L * 0.8 + 1e-9; d += 0.5) steps.push(d);
  for (let d = -0.5; d >= -3; d -= 0.5) steps.push(d);
  for (const d of steps) {
    const x = p[0] + ux * d, z = p[2] + uz * d; let y = p[1];
    if (ground) { const f0 = Math.floor(p[1] - EYE); for (const k of [0, -1, -2, -3, -4, 1, 2]) { const by = f0 + k - 1; if (solid(x, by, z) && !solid(x, by + 1, z) && !solid(x, by + 2, z)) { y = by + 1 + EYE; break; } } }
    if (free(x, y, z)) return [x, y, z];
  }
  return null;
}
