// WP-10 repair probe: the seated envelope of captives (person.js HumanModel, posed seated upright - poses.js 'loom' -
// with the legs then bent knees-up) measured in the model's frame (origin = the seat surface under her, -z ahead).
// node envelope.mjs <staged dir>  -> JSON per woman: crown, the silhouette's half-width per height band, feet, knees.
const DIR = process.argv[2];
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} fillRect() {} drawImage() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Ctx2D(this)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const P = await import(DIR + '/person.mjs');
const THREE = await import(DIR + '/../three_link.mjs').catch(() => null) || null;
const run = (m, s, secs) => { for (let i = 0; i < Math.round(secs * 30); i++) { m.update(1 / 30, s, { worldPos: { x: 0, y: 0, z: 0, clone() { return { x: 0, y: 0, z: 0 }; } }, dist: 4 }); if (s.hold) m.holdPlace(s.hold, 1 / 30); } };
const A = +(process.argv[3] || 2.0), K = +(process.argv[4] || -2.05);
const out = [];
for (const h of [1.5, 1.67, 1.85]) for (const style of ['braid', 'updo', 'space_buns', 'bun_sticks', 'long_loose']) {
  const woman = { sex: 'f', age: 28, h, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style }, face: {}, outfit: {}, seed: 909, form: 'slim' };
  const m = new P.HumanModel(woman);
  run(m, { anim: 'idle', pose: 'hold', hold: { k: 'loom', m: 'work' } }, 2);
  for (const sd of ['L', 'R']) { m.j['hip' + sd].rotation.x = A; m.j['knee' + sd].rotation.x = K; m.j['ankle' + sd].rotation.x = -(A + K) + 0.0; }
  if (process.argv[5] === 'upright') { m.j.spine.rotation.x = 0; m.j.chest.rotation.x = 0; m.j.neck.rotation.x = 0; m.j.head.rotation.x = 0; for (const sd of ['L', 'R']) { m.j['shoulder' + sd].rotation.set(0.05, 0, sd === 'L' ? -0.06 : 0.06); m.j['elbow' + sd].rotation.x = 0.1; } }
  m.group.position.set(0, 0, 0); m.group.updateMatrixWorld(true);
  const pts = [];
  m.group.traverse((o) => {
    if (!o.isMesh || !o.visible) return;
    let vis = true; for (let p = o; p; p = p.parent) if (p.visible === false) vis = false;
    if (!vis) return;
    const pa = o.geometry.attributes.position;
    for (let i = 0; i < pa.count; i++) {
      const v = { x: pa.getX(i), y: pa.getY(i), z: pa.getZ(i) }, e = o.matrixWorld.elements;
      pts.push([e[0] * v.x + e[4] * v.y + e[8] * v.z + e[12], e[1] * v.x + e[5] * v.y + e[9] * v.z + e[13], e[2] * v.x + e[6] * v.y + e[10] * v.z + e[14], o.name || o.parent.name]);
    }
  });
  let crown = -9, low = 9, zmin = 9, zmax = -9, knee = -9;
  const band = {};
  for (const [x, y, z] of pts) {
    crown = Math.max(crown, y); low = Math.min(low, y); zmin = Math.min(zmin, z); zmax = Math.max(zmax, z);
    const b = Math.floor(y / 0.1) / 10; band[b] = Math.max(band[b] || 0, Math.abs(x));
  }
  // the lowest point ahead of the seat (the feet) and how far forward they reach
  let feetLow = 9, feetZ = 0;
  for (const [x, y, z] of pts) if (z < -0.25 && y < feetLow) { feetLow = y; feetZ = z; }
  for (const [x, y, z] of pts) if (z < -0.15 && y > 0.05 && y < 0.7) knee = Math.max(knee, y);
  // the head's corners: the widest |x| within 0.12 m of the crown
  let headW = 0; for (const [x, y] of pts) if (y > crown - 0.12) headW = Math.max(headW, Math.abs(x));
  out.push({ h, style, n: pts.length, crown: +crown.toFixed(3), low: +low.toFixed(3), zmin: +zmin.toFixed(3), zmax: +zmax.toFixed(3), feetLow: +feetLow.toFixed(3), feetZ: +feetZ.toFixed(3), knee: +knee.toFixed(3), headW: +headW.toFixed(3),
    band: Object.fromEntries(Object.entries(band).sort((a, b) => a[0] - b[0]).map(([k, v]) => [k, +v.toFixed(3)])) });
}
console.log(JSON.stringify(out));
