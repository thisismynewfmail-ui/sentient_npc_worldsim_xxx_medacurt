import { CFG, THREE, D, dev, game, M, K, slot, out, LOOKS, sit, run } from './_device.mjs';
{ const o = D.seatOf.bind(D); D.seatOf = (d, s, w) => { const y = o(d, s, w); const e = game.entities.map.get('w' + s); w.z += -0.7425 * ((e ? e.h : 1.7) - 1.7); return y; }; }
Object.assign(LOOKS, { bun: { hairstyle: { style: 'bun' } }, tails: { hairstyle: { style: 'twin_tails' } }, 'broad skirt': { fat: 0.9, form: 'classic', face: { hips: 2, bust: 2, waist: 1 }, outfit: LOOKS['long skirt'].outfit, hairstyle: { style: 'long_wavy' } }, 'broad dress': { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, outfit: LOOKS.dress.outfit, hairstyle: { style: 'long_straight' } } });
sit(0, 1.67, 'slim'); run('endure', 0, 0, 5);
const v = dev.vis, q = new THREE.Vector3(), inv = new THREE.Matrix4(), m4 = new THREE.Matrix4();
const sample = (geo, n) => { const p = geo.attributes.position, ix = geo.index, o = [], g = (i) => new THREE.Vector3(p.getX(i), p.getY(i), p.getZ(i)), N = ix ? ix.count : p.count, I = (i) => ix ? ix.getX(i) : i;
  for (let t = 0; t < N; t += 3) { const a = g(I(t)), b = g(I(t + 1)), c = g(I(t + 2)); for (let i = 0; i <= n; i++) for (let j = 0; i + j <= n; j++) o.push(a.clone().multiplyScalar(1 - (i + j) / n).addScaledVector(b, i / n).addScaledVector(c, j / n)); } return o; };
const set = { bone: v.statics.flatMap((s) => (console.error('static', s.part, s.mat), sample(s.mesh.geometry, 4))), dark: sample(v.hide.geometry, 4), glass: sample(v.glass.geometry, 2) };
const ringPts = sample(D.S.g.belRing, 2), NL = 4 * 7, NB = 11;
const worst = {}, lowHead = {}; let gap = 0;
const hit = (k, d, tag, s) => { if (!(worst[k] && worst[k][0] >= d)) worst[k] = [Math.round(d), tag, s.toArray().map((x) => +x.toFixed(2)).join(',')]; };
const errs = [];
for (const h of [1.5, 1.6, 1.75, 1.92, 1.98]) for (const look of Object.keys(LOOKS)) for (const [mode, sg, sa, jolt] of [['endure', 0, 0, 62], ['struggle', 1, 0, -1], ['drift', 0, 1, -1], ['watch', 0, 0, -1], ['plead', 0.5, 0, 62], ['despair', 0, 1, -1]]) {
  let e; try { e = sit(0, h, look); } catch (x) { errs.push(look + x.message); continue; }
  run(mode, sg, sa, 75, (i) => { if (i < 50 || i % 12) return; const m = e.model, tag = [h, look, mode].join(' '); m.group.updateWorldMatrix(true, true); v.grp.updateWorldMatrix(true, true);
    const moving = []; for (let n = NL + NB; n < v.rings.count; n++) { v.rings.getMatrixAt(n, m4); for (const p of ringPts) moving.push(p.clone().applyMatrix4(m4)); }
    m.group.traverse((o) => { if (!o.isMesh || !o.geometry.userData.boxes) return; for (let w = o; w; w = w.parent) if (!w.visible) return;
      let nm = o; while (nm && !m.j[nm.name]) nm = nm.parent; const joint = nm ? nm.name : '?'; inv.copy(o.matrixWorld).invert().multiply(v.grp.matrixWorld);
      for (const bx of o.geometry.userData.boxes) { if (bx.rot || Math.min(...bx.s) < 0.35) continue;
        for (const [k, P] of [...Object.entries(set), ['hose', moving]]) for (const s of P) { q.copy(s).applyMatrix4(inv); const d = Math.min(bx.s[0] / 2 - Math.abs(q.x - bx.c[0]), bx.s[1] / 2 - Math.abs(q.y - bx.c[1]), bx.s[2] / 2 - Math.abs(q.z - bx.c[2])) * m.s * 1000; if (d > 3) hit(k + '>' + joint, d, tag, s); } } });
  }, jolt);
}
console.error('WORST', JSON.stringify(worst, null, 1)); console.error('errs', errs);
// where her mouth is and the drip's end; joints
for (const h of [1.5, 1.67, 1.92]) { const e = sit(0, h, 'slim'); run('endure', 0, 0, 60); const m = e.model; m.group.updateWorldMatrix(true, true); const f = (j, p = [0, 0, 0]) => D._toLocal(dev, m.j[j].localToWorld(new THREE.Vector3(...p)), new THREE.Vector3()).toArray().map((x) => +x.toFixed(2)).join(','); console.error(h, 'head joint', f('head'), 'face(mouth) ', f('head', [0, 2, 4]), f('head', [0, 2, -4]), 'crown', f('head', [0, 8, 0])); }
console.error('device errs', [...D._errs.keys()], out.errors);
console.log('{}');
