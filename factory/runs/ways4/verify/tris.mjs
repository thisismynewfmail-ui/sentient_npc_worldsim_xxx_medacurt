import fs from 'node:fs';
import { JS } from './head.mjs';
const THREE = await import('three'), MV = await import(JS + 'ways_movers.js'), DK = await import(JS + 'decks.js');
const P = JSON.parse(fs.readFileSync('/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_' + (process.argv[2] || 'medium') + '.json'));
const mats = {}, matOf = new Proxy({}, { get: (t, k) => (typeof k === 'string' ? mats[k] || (mats[k] = new THREE.MeshBasicMaterial()) : undefined) });
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(90, 1.5, 0.05, 400), plan = DK.cleanPlan(P), hive = String(P.hive);
const hub = { game: { scene, camera: cam, player: { pos: [0, 0, 0] }, entities: { map: new Map() } }, devices: { devs: new Map(), U: {}, S: { m: matOf } }, decks: { cur: plan, deck: 3, list: [plan], plans: new Map([[hive, plan]]), seenIn: () => true }, conduits: null, fx: null };

hub.decks.seenIn = (p, i) => i === hub.decks.deck;
const M = MV.makeMovers(hub, {}); M.onMsg(P); const word = { kind: 'ways', hive, q: { salt: 16, geodes: 16, resin: 16, lumen: 16, ichor: 16, crowns: 16, tools: 16, serum: 16, gel: 16, plates: 16, gems: 16, clotsilk: 16, designs: 16 }, w: {}, ride: [] }; for (const x of P.ways) word.w[x.id] = [0, 0.8, 0.8, 1, 'run'];
M.onMsg(word); M.buildNow(); const H = M.hives.get(hive), Q = new Float64Array(8);
for (let d = 0; d < 4; d++) { const D = H.decks[d]; if (!D) continue; const fixed = D.meshes.map((m) => [m.name, m.geometry.index.count / 3]); hub.decks.deck = d; let worst = [0, 0], tr = [], full = {};
  for (const W of H.ways) if (W.deck === d && W.t) for (let s = 0; s < W.len; s += 6) { Q[0] = s; MV.pathAtQ(W.path, Q); for (const a of [0, 1.57, 3.14, 4.71]) { cam.position.set(Q[1], Q[2] - 1.5, Q[3]); cam.lookAt(Q[1] + Math.cos(a), Q[2] - 1.3, Q[3] + Math.sin(a)); cam.updateMatrixWorld(); M.update(1 / 60, cam);
    let t = 0, n = 0; M.group.traverse((o) => { if (!o.isMesh || !o.visible || (o.parent !== M.group && !o.parent.visible)) return; const f = o.geometry.index.count / 3; n++; t += o.isInstancedMesh ? f * o.count : f; }); if (t > worst[0]) worst = [Math.round(t), n, W.id]; for (const p of M.pools) if (p.mesh.count >= p.cap) full[p.mesh.name] = (full[p.mesh.name] || 0) + 1; } }
  console.log(process.argv[2], 'deck', d, 'fixed', JSON.stringify(fixed), 'worst view (triangles, draws, at)', JSON.stringify(worst), 'pools full', JSON.stringify(full), '(no arms in it)'); }
