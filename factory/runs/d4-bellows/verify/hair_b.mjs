import { CFG, THREE, D, dev, game, M, slot, out, LOOKS, sit, run } from './_device.mjs';
{ const o = D.seatOf.bind(D); let H = 1.7; D.seatOf = (d, s, w) => { const y = o(d, s, w); const e = game.entities.map.get('w' + s); w.z += -0.7425 * ((e ? e.h : 1.7) - 1.7) * 1; return y; }; }

// lowest point of her hair/head boxes and torso over the bed area, and the pad's own underside there
const V3 = new THREE.Vector3();
LOOKS.tails = { hairstyle: { style: 'twin_tails' } }; LOOKS.long = { hairstyle: { style: 'long_straight' } };
for (const h of [1.5, 1.67, 1.92]) for (const look of ['slim', 'tails', 'long', 'long skirt', 'dress']) for (const md of [['endure', 0], ['struggle', 1]]) {
  const e = sit(0, h, look); let lo = {}, sl = 9;
  run(md[0], md[1], 0, 90, (i) => { if (i < 40 || i % 5) return; const m = e.model; m.group.updateWorldMatrix(true, true);
    m.group.traverse((o) => { if (!o.isMesh || !o.geometry.attributes.position) return; for (let q = o; q; q = q.parent) if (!q.visible) return;
      let nm = o; while (nm && !m.j[nm.name]) nm = nm.parent; const k = nm ? nm.name : '?', p = o.geometry.attributes.position;
      for (let a = 0; a < p.count; a++) { V3.set(p.getX(a), p.getY(a), p.getZ(a)); o.localToWorld(V3); D._toLocal(dev, V3, V3); if (V3.z > 0.44 || V3.z < -1.46 || Math.abs(V3.x) > 0.4) continue; if (!lo[k] || V3.y < lo[k][0]) lo[k] = [+V3.y.toFixed(3), +V3.z.toFixed(2)]; } }); });
  console.error(h, look, md[0], Object.entries(lo).sort((a, b) => a[1][0] - b[1][0]).slice(0, 5).map(([k, v]) => k + ' y ' + v[0] + ' z ' + v[1]).join(' | '));
}
const b = dev.vis.statics.filter((s) => s.mat === 'metal' || s.mat === 'chitin'); console.error('statics', dev.vis.statics.map((s) => s.part + '.' + s.mat).join(' '));
for (const s of b) { const p = s.mesh.geometry.attributes.position; let t = -9, u = 9; for (let i = 0; i < p.count; i++) if (Math.abs(p.getX(i)) < 0.3 && p.getZ(i) > -0.2 && p.getZ(i) < 0.3 && p.getY(i) > 0.45 && p.getY(i) < 0.7) { t = Math.max(t, p.getY(i)); u = Math.min(u, p.getY(i)); } console.error('pad y', u.toFixed(3), '..', t.toFixed(3)); }
console.log('{}');
