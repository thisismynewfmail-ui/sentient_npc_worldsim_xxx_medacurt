import { CFG, THREE, D, dev, game, M, slot, out, LOOKS, sit, run } from './_device.mjs';
{ const o = D.seatOf.bind(D); let H = 1.7; D.seatOf = (d, s, w) => { const y = o(d, s, w); const e = game.entities.map.get('w' + s); w.z += -0.7425 * ((e ? e.h : 1.7) - 1.7) * 1; return y; }; }

sit(0, 1.67, 'slim'); run('endure', 0, 0, 5);
const v = dev.vis, bone = v.statics ? v.statics : null, st = dev.vis.statics.find((s) => s.mat === 'bone').mesh.geometry, p = st.attributes.position, ix = st.index;
const pts = []; const g = (i) => new THREE.Vector3(p.getX(i), p.getY(i), p.getZ(i));
for (let t = 0; t < (ix ? ix.count : p.count); t += 3) { const a = g(ix ? ix.getX(t) : t), b = g(ix ? ix.getX(t + 1) : t + 1), c = g(ix ? ix.getX(t + 2) : t + 2); for (let i = 0; i <= 5; i++) for (let j = 0; i + j <= 5; j++) pts.push(a.clone().multiplyScalar(1 - (i + j) / 5).addScaledVector(b, i / 5).addScaledVector(c, j / 5)); }
const side = pts.filter((q) => q.y > 0.62);
const M4 = new THREE.Matrix4(), q = new THREE.Vector3(), inv = new THREE.Matrix4();
for (const h of [1.5, 1.67, 1.92]) for (const look of ['slim', 'broad and long-haired', 'dress']) for (const md of [['endure', 0], ['struggle', 1], ['panic', 1]]) {
  const e = sit(0, h, look); const rings = {}, body = {};
  run(md[0], md[1], 0, 200, (i) => { if (i < 60 || i % 7) return; const m = e.model; m.group.updateWorldMatrix(true, true);
    for (let n = 0; n < 52; n++) { v.rings.getMatrixAt(n, M4); if (Math.abs(M4.determinant()) < 1e-9) continue; const r = Math.hypot(...M4.elements.slice(0, 3)); inv.copy(M4).invert(); for (const s of side) { q.copy(s).applyMatrix4(inv); const rr = Math.hypot(q.x, q.z); if (Math.abs(q.y) < 0.5 && rr < 0.98) { const d = (1 - rr) * r * 1000, k = ['armL', 'armR', 'legL', 'legR'][Math.floor(n / 13)]; rings[k] = Math.max(rings[k] || 0, Math.round(d)); } } }
    m.group.traverse((o) => { if (!o.isMesh || !o.geometry.userData.boxes) return; for (let w = o; w; w = w.parent) if (!w.visible) return; let nm = o; while (nm && !m.j[nm.name]) nm = nm.parent; inv.copy(o.matrixWorld).invert();
      for (const bx of o.geometry.userData.boxes) { if (bx.rot || Math.min(...bx.s) < 0.35) continue; for (const s of side) { q.copy(s); D._toWorld(dev, q); q.applyMatrix4(inv); const d = Math.min(bx.s[0] / 2 - Math.abs(q.x - bx.c[0]), bx.s[1] / 2 - Math.abs(q.y - bx.c[1]), bx.s[2] / 2 - Math.abs(q.z - bx.c[2])); if (d > 0) { const k = nm ? nm.name : '?'; body[k] = Math.max(body[k] || 0, Math.round(d * m.s * 1000)); } } } });
  });
  console.error(h, look, md[0], 'rib inside sleeve mm', JSON.stringify(rings), 'bone inside her mm', JSON.stringify(body));
}
console.log('{}');
