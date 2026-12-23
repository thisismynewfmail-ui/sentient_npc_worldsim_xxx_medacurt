import { THREE, D, dev, LOOKS, sit, run, out } from './_device.mjs';
LOOKS.slimskirt = { outfit: LOOKS['long skirt'].outfit };
const o = D.seatOf.bind(D); let H = 1.67; D.seatOf = (d, s, w) => { const y = o(d, s, w); w.z += -0.7425 * (H - 1.7); return y; };
const m4 = new THREE.Matrix4(), inv = new THREE.Matrix4(), q = new THREE.Vector3();
for (const h of [1.5, 1.67, 1.92]) for (const look of ['long skirt', 'dress']) { H = h; const e = sit(0, h, look); run('endure', 0, 0, 80); const v = dev.vis, m = e.model; m.group.updateWorldMatrix(true, true); v.grp.updateWorldMatrix(true, true);
  // cloth of the lying skirt, in the model's frame; how many of the legs' 14 hoops have their axis point inside the skirt's tube, and hose rings on the other side of the cloth
  const sk = m.skirts[0]; sk.mesh.updateWorldMatrix(true, false); let hem = new THREE.Box3(); const P = sk.geo.attributes.position; for (let i = 0; i < P.count; i++) { q.fromBufferAttribute(P, i).applyMatrix4(sk.mesh.matrixWorld); D._toLocal(dev, q, q); hem.expandByPoint(q); }
  let under = 0; for (let n = 14; n < 28; n++) { v.rings.getMatrixAt(n, m4); q.setFromMatrixPosition(m4); if (hem.containsPoint(q)) under++; }
  let hose = 0; for (let n = 28 + 11 + 6; n < v.rings.count; n++) { v.rings.getMatrixAt(n, m4); q.setFromMatrixPosition(m4); if (hem.containsPoint(q)) hose++; }
  console.error(h, look, 'skirt box', hem.min.toArray().map((x) => x.toFixed(2)).join(','), '..', hem.max.toArray().map((x) => x.toFixed(2)).join(','), '| leg hoops under it', under, 'of 14; leg-hose pleats inside it', hose, 'of 6'); }
console.log('{}');
