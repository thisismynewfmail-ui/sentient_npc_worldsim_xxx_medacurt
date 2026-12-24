// H9b: who allocates in the warm frame: the sampling heap profiler (objects the young collector takes included) over 3,000
// frames after 10,000 warm ones, with the crowd on its hook and without; bytes a frame by function.
import { setup } from './env.mjs';
const [, , R, three, data, which = 'v1 large r0'] = process.argv;
const { makeGame, DATA, CLK } = await setup(R, three, data);
const insp = await import('node:inspector');
const ses = new insp.Session(); ses.connect();
const post = (m, p) => new Promise((ok, no) => ses.post(m, p, (e, r) => (e ? no(e) : ok(r))));
const hive = DATA.hives.find((h) => h.name + ' r' + h.rot === which);
const held = hive.devices.filter((d) => d.slots > 0);
let cx = 0, cy = 0, cz = 0; for (const d of held) { cx += d.a[0]; cy += d.a[1]; cz += d.a[2]; } cx /= held.length; cy /= held.length; cz /= held.length;
for (const crowdOn of [true, false]) {
  const G = makeGame(hive, () => 'standin', { noG: true });
  const D = G.D, hub = G.hub, cam = G.cam;
  const L = [3, 10]; G.game.world.lightAt = () => L;
  if (!crowdOn) { D.standins = null; hub.parts = hub.parts.filter((p) => p !== G.C); }
  let t = 0;
  const step = (move) => { t++; CLK.t += 1 / 60; if (move) { const a = t * 0.0009; cam.position.set(cx + 24 * Math.cos(a), cy + 2, cz + 24 * Math.sin(a)); cam.lookAt(cx, cy, cz); } cam.updateMatrixWorld(); hub.update(1 / 60, cam); };
  cam.position.set(cx + 24, cy + 2, cz); cam.lookAt(cx, cy, cz);
  for (const mv of [false, true]) {
    for (let i = 0; i < 8000; i++) step(mv);
    await post('HeapProfiler.startSampling', { samplingInterval: 256, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true });
    const N = 3000; for (let i = 0; i < N; i++) step(mv);
    const { profile } = await post('HeapProfiler.stopSampling');
    const by = {}; let tot = 0;
    const walk = (n) => { let b = 0; for (const s of n.selfSize !== undefined ? [n.selfSize] : []) b += s; if (b) { const c = n.callFrame, k = (c.functionName || '(anon)') + ' ' + c.url.split('/').pop() + ':' + (c.lineNumber + 1); by[k] = (by[k] || 0) + b; tot += b; } for (const c of n.children) walk(c); };
    walk(profile.head);
    console.log((crowdOn ? 'manager + crowd' : 'manager alone  ') + (mv ? ' flying  ' : ' standing') + ': ' + Math.round(tot / N) + ' B/frame sampled');
    for (const [k, b] of Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 9)) console.log('     ' + (b / N).toFixed(1).padStart(7) + '  ' + k);
  }
}
