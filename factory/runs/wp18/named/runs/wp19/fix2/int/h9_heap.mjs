// H9: the heap a frame of the whole Hollow frame (hub.update: the real manager v2 with the real crowd on its hook) over a real hive
// whose every place is held by a stand-in; the camera stands, then flies slowly through the halls. Windows of 50 frames, the
// reading's own cost off; the same with the crowd unhooked (the manager alone): the difference is the crowd's.
import { setup } from './env.mjs';
const [, , R, three, data, which = 'v1 large r0', N0 = '16000'] = process.argv;
const { makeGame, DATA, S, CLK } = await setup(R, three, data);
const v8 = await import('node:v8');
const space = () => { for (const s of v8.getHeapSpaceStatistics()) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
const med = (a) => { const s = a.slice().sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : -1; };
const mean = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : -1);
const own = []; for (let k = 0; k < 60; k++) { const a = space(), b = space(); if (b >= a) own.push((b - a) / 50); }
const o = med(own), N = +N0;
const hive = DATA.hives.find((h) => h.name + ' r' + h.rot === which);
const held = hive.devices.filter((d) => d.slots > 0);
let cx = 0, cy = 0, cz = 0; for (const d of held) { cx += d.a[0]; cy += d.a[1]; cz += d.a[2]; } cx /= held.length; cy /= held.length; cz /= held.length;
for (const crowdOn of [true, false]) {
  const G = makeGame(hive, () => 'standin', { noG: true });
  const D = G.D, hub = G.hub, cam = G.cam;
  if (!crowdOn) { D.standins = null; hub.parts = hub.parts.filter((p) => p !== G.C); }
  let t = 0;
  const step = (move) => { t++; CLK.t += 1 / 60; if (move) { const a = t * 0.0009; cam.position.set(cx + 24 * Math.cos(a), cy + 2, cz + 24 * Math.sin(a)); cam.lookAt(cx, cy, cz); } cam.updateMatrixWorld(); hub.update(1 / 60, cam); };
  cam.position.set(cx + 24, cy + 2, cz); cam.lookAt(cx, cy, cz);
  const rows = [];
  for (const [name, mv, frames] of [['standing', false, N], ['flying', true, N]]) {
    const F = Math.floor(frames / 2000);
    for (let q = 0; q < F; q++) { const d = []; for (let k = 0; k < 40; k++) { const a = space(); for (let i = 0; i < 50; i++) step(mv); const b = space(); if (b >= a) d.push((b - a) / 50 - o); }
      rows.push(name + ' ' + (q + 1) * 2 + 'k: median ' + Math.round(med(d)) + ' mean ' + Math.round(mean(d)) + ' max ' + Math.round(Math.max(...d))); }
  }
  console.log((crowdOn ? 'manager + crowd' : 'manager alone  ') + ' | ' + which + ': ' + held.length + ' holding devices, figures ' + (crowdOn ? G.C.figs.size : 0) + ', errors ' + G.C.errors + '\n   ' + rows.join('\n   '));
}
