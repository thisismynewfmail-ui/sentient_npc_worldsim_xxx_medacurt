// how far her legs (skin, and the layer stockings and boots are painted on) stand out before the front of each skirt (cm)
import { CFG, THREE, D, dev, game, M, demo, slot, out, LOOKS, sit, run } from './_device.mjs';
const inv = new THREE.Matrix4(), V = new THREE.Vector3(), res = {};
for (const g of CFG.garments) for (const h of CFG.heights) {
  LOOKS.x = { fat: h > 1.8 ? 0.6 : 0.2, form: 'classic', outfit: { [g[1]]: { k: 'clothes:' + g[0], col: '#5a3a48' } } };
  const m = sit(slot, h, 'x').model;
  if (!m.skirts.length) continue;
  for (const [mode, car, st] of CFG.modes) {
    dev.st = Object.assign({}, demo.st, { car });
    let far = { base: -9, over: -9 }, at = {};
    run(mode, 0, 1, 130, (i) => {
      if (i < 30 || i % 3) return;
      game.scene.updateMatrixWorld(true);
      for (const sk of m.skirts) {
        inv.copy(sk.mesh.matrixWorld).invert();
        for (const jn of ['hipL', 'hipR', 'kneeL', 'kneeR']) {
          const o = m.meshes[jn]; if (!o) continue;
          const bx = o.geometry.userData.boxes;
          bx.forEach((b, q) => {
            const layer = q % 2 ? 'over' : 'base';
            for (let y = -8; y <= 8; y++) {
              V.set(b.c[0], b.c[1] + b.s[1] / 2 * y / 8, b.c[2] - b.s[2] / 2).applyMatrix4(o.matrixWorld).applyMatrix4(inv);
              for (let r = 0; r + 1 < sk.rings.length; r++) { const A = sk.rings[r], B = sk.rings[r + 1];
                if (V.y <= A.y[0] && V.y >= B.y[0]) { const z = A.zf + (B.zf - A.zf) * (A.y[0] - V.y) / Math.max(1e-6, A.y[0] - B.y[0]), d = (z - V.z) * m.s * 100; if (d > far[layer]) { far[layer] = d; at[layer] = jn + '#' + q + (y / 8).toFixed(1) + ' r' + r; } } }
            }
          });
        }
      }
    });
    res[g[0] + ' ' + h + ' ' + mode + car] = [+far.base.toFixed(2), +far.over.toFixed(2), at.over];
  }
}
out.res = res; console.log(JSON.stringify(out));
