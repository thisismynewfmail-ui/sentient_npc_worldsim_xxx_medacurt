import { CFG, THREE, D, dev, game, demo, sit, run, out } from './_device.mjs';
const N = [null, null, null, null, null, null], hs = [1.5, 1.67, 1.92, 1.5, 1.67, 1.92], V = new THREE.Vector3(), I = new THREE.Matrix4();
for (let s = 0; s < 6; s++) sit(s, hs[s], s < 3 ? 'slim' : 'broad and long-haired');
const depth = (m, p) => { const o = m.meshes.head; let best = -9; for (const b of o.geometry.userData.boxes) { I.copy(o.matrixWorld).invert(); const q = p.clone().applyMatrix4(I);
  if (b.rot) continue; const d = Math.min(b.s[0] / 2 - Math.abs(q.x - b.c[0]), b.s[1] / 2 - Math.abs(q.y - b.c[1]), b.s[2] / 2 - Math.abs(q.z - b.c[2])); best = Math.max(best, d * m.s); } return best; };
const res = [];
for (const sup of [0, 63]) for (const [mode, sg, sa] of [['walk', 0, .15], ['talk', 0, .1], ['watch', 0, 0], ['resist', .15, .1], ['sag', 0, .6], ['despair', 0, 1], ['panic', 1, 0], ['struggle', 1, 0]]) {
  dev.st = { a: 0, w: 0.2, sup, sat: 0, jam: 0, slip: 0, rest: N };
  const c = [-9, -9, -9, -9, -9, -9], b = [-9, -9, -9, -9, -9, -9]; let n = 0; const k = [0, 0, 0, 0, 0, 0], kb = [0, 0, 0, 0, 0, 0];
  run(mode, sg, sa, 400, (i) => { if (i < 80) return; n++; game.scene.updateMatrixWorld(true);
    for (let s = 0; s < 6; s++) { const m = game.entities.map.get('w' + s).model, H = dev.vis.B[s * 3 + 2];
      // the cord: from the tip to the cuff (its sag is small)
      const T = new THREE.Vector3(H.elements[12], H.elements[13], H.elements[14]); D._toWorld(dev, T); const E = new THREE.Vector3(0, -4.6, 0); m.j.elbowR.localToWorld(E);
      let d = -9; for (let t = 0.3; t <= 1; t += 0.01) d = Math.max(d, depth(m, V.copy(T).lerp(E, t))); c[s] = Math.max(c[s], d); if (d > 0) k[s]++;
      d = -9; for (let z = -0.36; z <= 0.36; z += 0.03) { V.set(0, -3.62, z).applyMatrix4(H); D._toWorld(dev, V); d = Math.max(d, depth(m, V)); } for (const z of [-1, 1]) for (let y = -3.55; y < -1.6; y += .04) { V.set(0.03, y, z * (y > -2.5 ? 0.33 + 0.03 : 0.38)).applyMatrix4(H); D._toWorld(dev, V); d = Math.max(d, depth(m, V)); }
      b[s] = Math.max(b[s], d); if (d > 0) kb[s]++; } });
  const f = (x) => x.map((v) => +(v * 100).toFixed(1));
  res.push([sup ? 'bar' : 'walk', mode, 'cord in head cm', f(c), 'share', k.map((x) => +(x / n).toFixed(2)), ...(sup ? ['bar/wishbone in head cm', f(b), 'share', kb.map((x) => +(x / n).toFixed(2))] : [])]);
}
out.r = res; console.log(JSON.stringify(out));
