// WP-10 repair probe: the transit car against the seated captives (the same method the biomech test uses).
// node carfit.mjs <staged dir>
const DIR = process.argv[2];
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} fillRect() {} drawImage() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Ctx2D(this)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const P = await import(DIR + '/person.mjs');
const B = await import(DIR + '/hollow/biomech.mjs');
const t0 = Date.now();
const c = B.capsule({}), d = c.dims;
const counts = Object.fromEntries(['shell', 'hatch', 'pad', 'frame'].map((k) => [k, c[k].attributes.position.count]));
const far = B.capsule({ q: 0.45 });
const countsFar = Object.fromEntries(['shell', 'hatch', 'pad', 'frame'].map((k) => [k, far[k].attributes.position.count]));
// the hull's inner radius along z: each ring of the shell (its vertices at one z) - the least distance from the axis
const sp = c.shell.attributes.position, ax = d.axis, rings = new Map();
for (let i = 0; i < sp.count; i++) { const z = +sp.getZ(i).toFixed(5), r = Math.hypot(sp.getX(i) - ax[0], sp.getY(i) - ax[1]); const e = rings.get(z); if (!e) rings.set(z, [r, r, 1, sp.getX(i), sp.getY(i)]); else { e[0] = Math.min(e[0], r); e[1] = Math.max(e[1], r); e[2]++; e[3] += sp.getX(i); e[4] += sp.getY(i); } }
const RZ = [...rings.entries()].sort((a, b) => a[0] - b[0]);
const ringR = (z) => { for (let i = 0; i + 1 < RZ.length; i++) if (z >= RZ[i][0] && z <= RZ[i + 1][0]) return Math.min(RZ[i][1][0], RZ[i + 1][1][0]); return 0; };
let centred = 0; for (const [z, e] of RZ) if (e[0] > 0.2) centred = Math.max(centred, Math.hypot(e[3] / e[2] - ax[0], e[4] / e[2] - ax[1]) * (e[2] > 20 ? 0 : 0), e[1] - e[0]);
const run = (m, s, secs) => { for (let i = 0; i < Math.round(secs * 30); i++) { m.update(1 / 30, s, { worldPos: { x: 0, y: 0, z: 0, clone() { return { x: 0, y: 0, z: 0 }; } }, dist: 4 }); if (s.hold) m.holdPlace(s.hold, 1 / 30); } };
const res = [];
for (const h of [1.5, 1.67, 1.85]) for (const style of ['updo', 'space_buns', 'braid']) {
  const m = new P.HumanModel({ sex: 'f', age: 28, h, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style }, face: {}, outfit: {}, seed: 909, form: 'slim' });
  run(m, { anim: 'idle', pose: 'hold', hold: { k: 'loom', m: 'work' } }, 1);
  const j = m.j;
  j.spine.rotation.set(0, 0, 0); j.chest.rotation.set(0, 0, 0); j.neck.rotation.set(0, 0, 0); j.head.rotation.set(0, 0, 0);
  for (const sd of ['L', 'R']) { j['shoulder' + sd].rotation.set(0.05, 0, sd === 'L' ? -0.06 : 0.06); j['elbow' + sd].rotation.x = 0.1; j['hip' + sd].rotation.x = 2.0; j['knee' + sd].rotation.x = -2.05; j['ankle' + sd].rotation.x = 0.05; }
  m.group.position.set(d.seat[0], d.seat[1], d.seat[2]); m.group.rotation.y = d.seat[3]; m.group.updateMatrixWorld(true);
  let worst = 9, worstAt = null, low = 9, crown = -9, zr = [9, -9];
  m.group.traverse((o) => {
    if (!o.isMesh) return;
    for (let p = o; p; p = p.parent) if (p.visible === false) return;
    const pa = o.geometry.attributes.position, e = o.matrixWorld.elements;
    for (let i = 0; i < pa.count; i++) {
      const x0 = pa.getX(i), y0 = pa.getY(i), z0 = pa.getZ(i);
      const x = e[0] * x0 + e[4] * y0 + e[8] * z0 + e[12], y = e[1] * x0 + e[5] * y0 + e[9] * z0 + e[13], z = e[2] * x0 + e[6] * y0 + e[10] * z0 + e[14];
      const cl = ringR(z) - Math.hypot(x - ax[0], y - ax[1]);
      if (cl < worst) { worst = cl; worstAt = [+x.toFixed(3), +y.toFixed(3), +z.toFixed(3), o.name || (o.parent && o.parent.name)]; }
      low = Math.min(low, y); crown = Math.max(crown, y); zr[0] = Math.min(zr[0], z); zr[1] = Math.max(zr[1], z);
    }
  });
  res.push({ h, style, worst: +worst.toFixed(3), worstAt, low: +low.toFixed(3), crown: +crown.toFixed(3), z: zr.map((v) => +v.toFixed(3)) });
}
console.log(JSON.stringify({ ms: Date.now() - t0, dims: d, counts, countsFar, rings: RZ.length, ringSpread: +centred.toFixed(4), fit: res }, null, 1));
