// how high the padded bar hangs over the walk, slot by slot, and where her forearms are
import { CFG, THREE, D, dev, game, demo, sit, run, out, cam } from './_device.mjs';
const N = [null, null, null, null, null, null];
dev.st = { a: 0, w: 0.17, sup: 63, sat: 0, jam: 0, slip: 0, rest: N };
const hs = [1.5, 1.67, 1.92, 1.5, 1.67, 1.92];
for (let s = 0; s < 6; s++) sit(s, hs[s], 'slim');
const V = new THREE.Vector3(), W = new THREE.Vector3(), r = hs.map((h) => ({ h, bar: [9, -9], arm: [9, -9], gap: [9, -9] }));
run('walk', 0, 0.15, 1200, (i) => {
  if (i < 200) return; game.scene.updateMatrixWorld(true);
  for (let s = 0; s < 6; s++) {
    const H = dev.vis.B[s * 3 + 2], m = game.entities.map.get('w' + s).model, R = r[s];
    V.set(0, -3.62, 0).applyMatrix4(H); const by = V.y;                                     // the bar's middle over the floor
    m.j.elbowR.localToWorld(W.set(0, -2.5, 0)); const ay = W.y - dev.oy;                        // the middle of her forearm
    for (const [k, v] of [['bar', by], ['arm', ay], ['gap', by - ay]]) { R[k][0] = Math.min(R[k][0], v); R[k][1] = Math.max(R[k][1], v); }
  }
});
for (const R of r) for (const k of ['bar', 'arm', 'gap']) R[k] = R[k].map((x) => +x.toFixed(3));
out.r = r; console.log(JSON.stringify(out));
