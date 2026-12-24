import fs from 'node:fs';
import { JS } from './head.mjs';
const THREE = await import('three'), MV = await import(JS + 'ways_movers.js'), DK = await import(JS + 'decks.js');
const P = JSON.parse(fs.readFileSync('/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_medium.json'));
const mats = {}, matOf = new Proxy({}, { get: (t, k) => (typeof k === 'string' ? mats[k] || (mats[k] = new THREE.MeshBasicMaterial()) : undefined) });
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(90, 1.5, 0.05, 400), plan = DK.cleanPlan(P), hive = String(P.hive);
const hub = { game: { scene, camera: cam, player: { pos: [0, 0, 0] }, entities: { map: new Map() } }, devices: { devs: new Map(), U: {}, S: { m: matOf } }, decks: { cur: plan, deck: 3, list: [plan], plans: new Map([[hive, plan]]), seenIn: () => true }, conduits: null, fx: null };

for (const keep of [true, false]) for (const id of ['d3.mill', 'd3.coil.rope', 'd2.lower', 'd3.deep']) {
  const PP = JSON.parse(JSON.stringify(P)); PP.ways = PP.ways.filter((x) => x.id === id); if (!keep) PP.ways[0].st = [];
  const M = MV.makeMovers(hub, {}); M.onMsg(PP); const W = M.hives.get(hive).by.get(id), Q = new Float64Array(8);
  const word = { kind: 'ways', hive, q: { salt: 20, geodes: 20, resin: 20, lumen: 20, ichor: 20, crowns: 20, tools: 20 }, w: { [id]: [0, 0.8, 0.8, 1, 'run'] }, ride: [] };
  M.onMsg(word); M.buildNow(); let full = 0, seen = 0;
  for (let k = 0; k < W.slots; k++) { if (W.gap[k] || W.name[k] === 'empty') continue; Q[0] = (k * W.pitch) % W.len; MV.pathAtQ(W.path, Q); if (W.inRock(Q[0])) continue;
    M.dt = 0; cam.position.set(Q[1] + 2, Q[2] + 1, Q[3] + 2); cam.lookAt(Q[1], Q[2] - 0.6, Q[3]); cam.updateMatrixWorld(); W.fresh.fill(1); M.update(0, cam);
    let n = 0; const c = M.cases; for (let j = 0; j < c.mesh.count; j++) if (Math.hypot(c.a[j * 16 + 12] - Q[1], c.a[j * 16 + 13] - (Q[2] - 0.75), c.a[j * 16 + 14] - Q[3]) < 0.55) n++; seen++; if (n) full++; }
  console.log(keep ? 'the real plan    ' : 'without stations ', id, 'full stock: buckets that should carry something', seen, ', of them drawn with goods', full); M.dispose();
}
