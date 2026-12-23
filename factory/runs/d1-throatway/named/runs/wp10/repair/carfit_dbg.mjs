// WP-10 repair probe: clothed women from the registry (hats too) scaled to 1.85 m, seated in the car as the test seats them
import fs from 'node:fs';
const DIR = process.argv[2], PP = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
class Ctx2D { getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} fillRect() {} drawImage() {} }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => ({ width: 1, height: 1, getContext() { return this._g || (this._g = new Ctx2D()); } }) };
const P = await import(DIR + '/person.mjs'), B = await import(DIR + '/hollow/biomech.mjs'), REG = await import(DIR + '/reg.mjs');
REG.setReg({ clothes: PP.clothes, items: {} });
const c = B.capsule({}), d = c.dims, ay = d.axis[1], sp = c.shell.attributes.position, rings = new Map();
for (let i = 0; i < sp.count; i++) { const z = +sp.getZ(i).toFixed(5), r = Math.hypot(sp.getX(i), sp.getY(i) - ay), e = rings.get(z); if (!e || r < e) rings.set(z, r); }
const RZ = [...rings.entries()].sort((a, b) => a[0] - b[0]);
const ringR = (z) => { for (let i = 0; i + 1 < RZ.length; i++) if (z >= RZ[i][0] && z <= RZ[i + 1][0]) return Math.min(RZ[i][1], RZ[i + 1][1]); return 0; };
const res = [];
for (const [k, app] of PP.women.entries()) for (const hat of [true, false]) {
  const a = Object.assign({}, app, { h: 1.85 }); if (!hat) a.outfit = Object.fromEntries(Object.entries(app.outfit || {}).filter(([kk]) => kk !== 'hat'));
  if (hat && !(app.outfit || {}).hat) continue;
  const m = new P.HumanModel(a), s = { anim: 'idle', pose: 'hold', hold: { k: 'loom', m: 'work' } }, wp = { x: 0, y: 0, z: 0, clone() { return { x: 0, y: 0, z: 0 }; } };
  for (let i = 0; i < 30; i++) { m.update(1 / 30, s, { worldPos: wp, dist: 4 }); m.holdPlace(s.hold, 1 / 30); }
  const j = m.j; for (const kk of ['spine', 'chest', 'neck', 'head']) j[kk].rotation.set(0, 0, 0);
  for (const sd of ['L', 'R']) { j['shoulder' + sd].rotation.set(0.05, 0, sd === 'L' ? -0.06 : 0.06); j['elbow' + sd].rotation.x = 0.1; j['hip' + sd].rotation.x = 2.0; j['knee' + sd].rotation.x = -2.05; j['ankle' + sd].rotation.x = 0.05; }
  m.group.position.set(d.seat[0], d.seat[1], d.seat[2]); m.group.updateMatrixWorld(true);
  let worst = 9, at = null, crown = -9;
  m.group.traverse((o) => { if (!o.isMesh) return; for (let q = o; q; q = q.parent) if (q.visible === false) return; const pa = o.geometry.attributes.position, e = o.matrixWorld.elements;
    for (let i = 0; i < pa.count; i++) { const x0 = pa.getX(i), y0 = pa.getY(i), z0 = pa.getZ(i); const x = e[0] * x0 + e[4] * y0 + e[8] * z0 + e[12], y = e[1] * x0 + e[5] * y0 + e[9] * z0 + e[13], z = e[2] * x0 + e[6] * y0 + e[10] * z0 + e[14];
      const cl = ringR(z) - Math.hypot(x, y - ay); if (cl < worst) { worst = cl; at = (o.name || '') + '/' + ((o.parent && o.parent.name) || ''); } crown = Math.max(crown, y); } });
  if (k === 5 && !hat) { m.group.traverse((o) => { if (o.isMesh && o.parent && o.parent.name === "hips") { const bb = { min: [9, 9, 9], max: [-9, -9, -9] }; const pa = o.geometry.attributes.position, e = o.matrixWorld.elements; for (let i = 0; i < pa.count; i++) { const x0 = pa.getX(i), y0 = pa.getY(i), z0 = pa.getZ(i); const v = [e[0] * x0 + e[4] * y0 + e[8] * z0 + e[12], e[1] * x0 + e[5] * y0 + e[9] * z0 + e[13], e[2] * x0 + e[6] * y0 + e[10] * z0 + e[14]]; for (let q = 0; q < 3; q++) { bb.min[q] = Math.min(bb.min[q], v[q]); bb.max[q] = Math.max(bb.max[q], v[q]); } } console.log("HIPMESH", o.name, o.userData && JSON.stringify(Object.keys(o.userData)), pa.count, JSON.stringify(bb.min.map((v) => +v.toFixed(3))), JSON.stringify(bb.max.map((v) => +v.toFixed(3)))); } }); }
  res.push([k, hat ? 'hat' : '-', (app.hairstyle || {}).style, Object.keys(app.outfit || {}).join(','), +worst.toFixed(3), at, +crown.toFixed(3)]);
}
res.sort((a, b) => a[4] - b[4]);
for (const r of res.slice(0, 12)) console.log(JSON.stringify(r));
