import fs from 'node:fs';
import { JS } from './head.mjs';
const THREE = await import('three'), MV = await import(JS + 'ways_movers.js'), DK = await import(JS + 'decks.js');
const P = JSON.parse(fs.readFileSync('/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_medium.json'));
const mats = {}, matOf = new Proxy({}, { get: (t, k) => (typeof k === 'string' ? mats[k] || (mats[k] = new THREE.MeshBasicMaterial()) : undefined) });
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(90, 1.5, 0.05, 400), plan = DK.cleanPlan(P), hive = String(P.hive);
const hub = { game: { scene, camera: cam, player: { pos: [0, 0, 0] }, entities: { map: new Map() } }, devices: { devs: new Map(), U: {}, S: { m: matOf } }, decks: { cur: plan, deck: 3, list: [plan], plans: new Map([[hive, plan]]), seenIn: () => true }, conduits: null, fx: null };
for (const [id, dev] of [['d3.mill', 'stepmill'], ['d3.coil.rope', 'dynamo']]) {
  const M = MV.makeMovers(hub, {}); M.onMsg(P);
  const w = P.ways.find((x) => x.id === id), st = w.st.find((s) => s.dev && s.dev.includes(dev)), W = M.hives.get(hive).by.get(id), Q = new Float64Array(8);
  const word = { kind: 'ways', hive, q: { salt: 20, geodes: 20, resin: 20, lumen: 20, crowns: 20, plates: 20, gel: 20, silk: 20 }, w: {}, ride: [] }; for (const x of P.ways) word.w[x.id] = [0, 0.8, 0.8, 1, 'run'];
  M.onMsg(word); M.buildNow();
  Q[0] = st.s; MV.pathAtQ(W.path, Q); const at = [Q[1], Q[2], Q[3]];
  cam.position.set(at[0] + 4, at[1] - 1, at[2] + 4); cam.lookAt(...at); cam.updateMatrixWorld();
  let tipped = 0, falling = 0, low = 1e9, frames = 1800;
  for (let i = 0; i < frames; i++) { M.update(1 / 60, cam); const F = M.F; let n = 0; const c = M.cases; for (let j = 0; j < c.mesh.count; j++) { const x = c.a[j * 16 + 12], y = c.a[j * 16 + 13], z = c.a[j * 16 + 14]; if (Math.hypot(x - at[0], z - at[2]) < 1.2 && y < at[1] - 1.3) { n++; low = Math.min(low, y); } } if (n) falling++; }
  console.log(id, dev, st.do, JSON.stringify(st.res), 'line y', at[1], 'lumps in the air under the station in', falling, 'of', frames, 'frames, lowest', low.toFixed(2), 'station p', JSON.stringify(st.p), 'the plan mix', JSON.stringify(w.mix));
  M.dispose();
}
