// ONE device kind in a real hall of a hive, with women held in it (or empty), lit and drawn by the game's own client; no browser.
//   WEB=$PWD/web hrun halls-x light 300 node --import <T>/gl/three_hook.mjs <T>/device.mjs --place <dir>/world.bin --data <dir>/data.json --people people.json
//        --kind cradle --hall hub --out <dir> [--at x,y,z] [--f 0..3] [--occ n] [--st '{"k":1}'] [--pw 0.85] [--size 960x540] [--hour 13]
//        [--views "front;side;close;walk"] or [--views '[{"name":"a","dist":3,"az":0.6,"el":0.3,"up":1.1}]'] [--glow '#5dff8a'] [--fov 60]
import fs from 'node:fs';
import path from 'node:path';
import { openClient, aim, EYE } from '/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/a/tools/client.mjs';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const [w, h] = (A.size || '960x540').split('x').map(Number), web = process.env.WEB, data = JSON.parse(fs.readFileSync(A.data, 'utf8')), PP = JSON.parse(fs.readFileSync(A.people, 'utf8'));
data.registry = PP.registry && PP.registry.blocks ? PP.registry : data.registry;      // (this worktree's own blocks: a new kind's anchor among them)
data.states = [];
const C = await openClient({ web, place: A.place, data, w, h, people: PP, log: (...a) => console.log(...a) });
const DV = await import('file://' + web + '/js/hollow/devices.js'), SI = await import('file://' + web + '/js/hollow/standins.js');
const kind = A.kind, M = DV.kindMeta(kind);
if (!M) { console.log('no such kind in devices.js:', kind, '- kinds:', DV.DEVICE_KINDS.join(' ')); process.exit(2); }
const H = data.plan.halls.find((q) => q.id === (A.hall || 'hub')), D = data.plan.decks.find((d) => d.id === H.deck), b = H.box, W = C.world;
const at = A.at ? A.at.split(',').map(Number) : [Math.floor((b[0] + b[3]) / 2), Math.max(b[1], D ? D.y0 : b[1]) + (M.low < 0 ? Math.ceil(-M.low) : 0), Math.floor((b[2] + b[5]) / 2)];
const f = +(A.f || 0), id = data.registry.blocks.findIndex((q) => q && q.name === 'hdev_' + kind);
C.load(at[0], at[2], 7, -1);                                                              // (chunks in, nothing meshed yet)
if (id > 0) W.set(at[0], at[1], at[2], id, f, null); else console.log('no block hdev_' + kind + ' in the registry: the device is drawn without its anchor block');
const row = PP.kinds[kind] || {}, nS = Math.max(M.seats ? M.seats.length : 0, row.slots || 0), nO = A.occ !== undefined ? +A.occ : Math.min(nS, M.demo && M.demo.occ !== undefined ? M.demo.occ : nS);
const occ = [], lk = [];
for (let s = 0; s < nS; s++) { occ.push(s < nO ? 'w' + s : null); lk.push(s < nO ? PP.women[s % PP.women.length].look : null); }
const st = A.st ? JSON.parse(A.st) : JSON.parse(JSON.stringify((M.demo && M.demo.st) || {}));
const tile = { type: 'hdev', kind, dev: 'g1:' + kind + ':1', v: 1, f, occ, lk, pw: A.pw !== undefined ? +A.pw : 0.85, st, cfg: { glow: A.glow || '#5dff8a' } };
C.view({ pos: [at[0] + 3, at[1] + EYE, at[2] + 3], yaw: 0 });
C.game.hollow.onDeviceState({ t: 'hdev_state', pos: at, tile });
for (let i = 0; i < 6; i++) C.frame(0.05);
const mgr = C.game.hollow.devices, dev = mgr && mgr.devAt(at[0], at[1], at[2]), V = new C.THREE.Vector3(), list = [], apps = {};
if (!dev) console.log('the device manager has no device there (did the hub load? messages below)');
for (let s = 0; dev && s < nO; s++) {
  const yaw = mgr.seatOf(dev, s, V), sn = ((PP.snaps || {})[kind] || [])[s] || {}, k = SI.poseOfSlot(M.pose, s) || sn.k;
  if (!k) { console.log('slot', s, 'has no pose'); continue; }
  const mode = M.standin && M.standin.on ? M.standin.on : 'endure';
  list.push({ id: 'w' + s, type: 'npc', p: [V.x, V.y, V.z], yaw: yaw || 0, anim: 'idle', pose: 'hold', expr: ['worried', 0.45], name: PP.women[s % PP.women.length].name, sex: 'f', hp: 1, v: 0, held: null, look: null,
    hold: { sg: 0, sa: 0.15, ey: 1, ...sn, k, m: mode, at, s, f }, ...(row.crowned ? { crown: [0.85, 0.12] } : {}) });
  apps['w' + s] = PP.women[s % PP.women.length].app;
}
if (A.unit && PP.units[A.unit]) { const p = [at[0] + 2.5, at[1], at[2] - 1.5]; list.push({ id: 'u1', type: 'npc', p, yaw: Math.atan2(p[0] - at[0] - 0.5, p[2] - at[2] - 0.5), anim: 'idle', expr: ['neutral', 0.2], name: A.unit, hp: 1, v: 0 }); apps.u1 = PP.units[A.unit]; }
C.people(list, apps);
const [up, dist, el, az, az2] = M.view || [1, 4, 0.3, 0.6, -0.8], stock = { front: { dist, az, el, up }, side: { dist: dist * 0.85, az: az2, el: el + 0.1, up }, close: { dist: dist * 0.5, az: az + 0.25, el: el * 0.6, up }, walk: { dist: Math.max(5, dist * 1.6), az: az - 0.35, el: 0, up: EYE, eye: true }, back: { dist, az: az + 2.7, el: el + 0.12, up }, high: { dist: dist * 1.5, az: az + 0.9, el: 0.75, up }, her: { dist: 1.9, az: az + 0.45, el: 0.12, up: 1.25, her: true } };
const vs = A.views && A.views[0] === '[' ? JSON.parse(A.views) : (A.views || 'front;side;close;walk').split(';').map((n) => ({ name: n, ...stock[n] }));
const rep = {};
for (const v of vs) {
  const a = v.az + (f & 3) * Math.PI / 2, mid = v.her && list.length ? [list[0].p[0], list[0].p[1] + 1.05, list[0].p[2]] : [at[0] + 0.5, at[1] + (v.up === undefined ? up : v.up), at[2] + 0.5], c = Math.cos(v.el || 0);
  const pos = v.pos || [mid[0] + Math.sin(a) * c * v.dist, v.eye ? at[1] + EYE : mid[1] + Math.sin(v.el || 0) * v.dist, mid[2] - Math.cos(a) * c * v.dist];
  const r = C.shot({ ...aim(pos, v.eye ? [mid[0], at[1] + up, mid[2]] : mid), hour: +(A.hour || 13), fov: +(v.fov || A.fov || 60) }, path.join(A.out, kind + '_' + v.name + '.png'), +(A.frames || 40)); delete r.px; rep[v.name] = r;
  console.log(kind, v.name, JSON.stringify(r));
}
const seen = [...C.game.entities.map.values()].map((e) => [e.id, e.model ? (e._crowd ? 'crowd' : 'model') : 'no model']);
console.log('people', JSON.stringify(seen)); fs.writeFileSync(path.join(A.out, kind + '.json'), JSON.stringify(rep, null, 1));
if (C.errs.length) console.log('messages:', C.errs.length, C.errs.slice(0, 8).join('\n---\n').slice(0, 4000));
process.exit(0);
