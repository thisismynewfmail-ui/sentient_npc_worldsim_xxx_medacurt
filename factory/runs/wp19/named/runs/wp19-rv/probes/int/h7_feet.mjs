// H7: the crowd figure's shoes against the surface under her feet, in the real devices of a real hive: for every kind she stands
// or sits in with her feet down, the height of her place over the first surface below her ankles (the device's own meshes, or the
// deck under the device's cell), and the lowest and highest corner of her crowd shoes against that surface.
import { setup } from './env.mjs';
const [, , R, three, data] = process.argv;
const { makeGame, DATA, THREE, S } = await setup(R, three, data);
const rows = {};
for (const hive of DATA.hives.filter((h) => /v1 large r0|v2 harvest medium r1/.test(h.name + ' r' + h.rot))) {
  const kinds = [...new Set(hive.devices.filter((d) => d.slots > 0).map((d) => d.kind))];
  for (const kind of kinds) for (const hi of [0, 1, 2]) {
    const G = makeGame(hive, (d, s) => (d.kind === kind ? 'live' : null), { noG: true, hi });
    const d = hive.devices.find((x) => x.kind === kind), ws = G.women.filter((w) => w.d === d), c = d.live[0][hi];
    G.cam.position.set(c[0] + 8, c[1] + 1.6, c[2] + 6); G.cam.lookAt(c[0], c[1] + 1, c[2]);
    for (let i = 0; i < 90; i++) G.frame();
    G.cam.position.set(c[0] + 35, c[1] + 1.6, c[2] + 26); G.cam.lookAt(c[0], c[1] + 1, c[2]);
    for (let i = 0; i < 90; i++) G.frame();
    for (const w of ws) {
      const s = G.src(w); if (!s.crowd) { rows[kind + '@' + hi] = 'not crowd'; continue; }
      const a = G.C.crowd.mesh.instanceMatrix.array, M = new THREE.Matrix4(), p = new THREE.Vector3();
      let lo = 1e9, hi2 = -1e9; const cen = new THREE.Vector3();
      for (const i of [14, 15]) { M.fromArray(a, (s.F.block * S.BOXES + i) * 16); p.set(0, 0, 0).applyMatrix4(M); cen.add(p.clone().multiplyScalar(0.5)); for (const x of [-0.5, 0.5]) for (const y of [-0.5, 0.5]) for (const z of [-0.5, 0.5]) { p.set(x, y, z).applyMatrix4(M); lo = Math.min(lo, p.y); hi2 = Math.max(hi2, p.y); } }
      const place = w.d.live[w.s][hi];
      const k = kind + '@' + [1.5, 1.7, 1.92][hi];
      const r = rows[k] || (rows[k] = { n: 0, placeOverCell: [1e9, -1e9], shoeLowOverPlace: [1e9, -1e9], shoeTopOverPlace: [1e9, -1e9] });
      const put = (q, v) => { q[0] = Math.min(q[0], +(v * 100).toFixed(1)); q[1] = Math.max(q[1], +(v * 100).toFixed(1)); };
      r.n++; put(r.placeOverCell, place[1] - Math.floor(place[1] + 1e-6)); put(r.shoeLowOverPlace, lo - place[1]); put(r.shoeTopOverPlace, hi2 - place[1]);
    }
  }
}
for (const k in rows) console.log(k + ': ' + JSON.stringify(rows[k]));
