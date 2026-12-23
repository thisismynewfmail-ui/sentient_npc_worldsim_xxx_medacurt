// The long skirt's hem against the floor under a seated woman (person.js Skirt): the transit car's low seat (0.11 m,
// upright, knees up), the echo's bench (0.2 m, origin on the floor), a chair (0.46 m), standing.
class Ctx2D { getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} fillRect() {} drawImage() {} }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => ({ width: 1, height: 1, getContext() { return this._g || (this._g = new Ctx2D()); } }) };
const fs = await import('node:fs');
const THREE = await import(process.argv[2]);
const P = await import('./js/person.js');
const PO = await import('./js/hollow/poses.js');
const { setReg } = await import('./js/reg.js');
setReg({ clothes: JSON.parse(fs.readFileSync('clothes.json', 'utf8')), items: {} });
// a scratch pose: seated upright on the car's seat (origin on the seat), knees up (WP-10's measured angles), any hip angle
let HIP = 2.0, KNEE = -2.05;
PO.registerPose('zz_car', { pose(p, o, C) { PO.seat(p, C.B, o, C.px); p.hipLX = p.hipRX = HIP; p.knL = p.knR = KNEE; PO.arms(p, 0.1, 0.3); o.look = false; } });
const outfit = (bottom, top) => ({ outer_bottom: bottom ? { k: 'cloth:' + bottom, col: '#5a3a6a', col2: '#2a2a3a', pat: 'solid', n: 1, q: 2, slot: 'outer_bottom', seed: 77 } : undefined,
  outer_top: { k: 'cloth:' + (top || 'frilly_blouse'), col: '#d8d0c0', col2: '#2a2a3a', pat: 'solid', n: 1, q: 2, slot: 'outer_top', seed: 78 },
  feet_outer: { k: 'cloth:ankle_boots', col: '#2a2420', n: 1, q: 2, slot: 'feet_outer', seed: 79 } });
const woman = (h, bottom, top) => ({ sex: 'f', age: 30, h, w: 60, fat: 0.22, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bob' }, face: {}, outfit: outfit(bottom, top), seed: 515, form: 'slim' });
const lowest = (m) => {
  m.group.updateMatrixWorld(true);
  let lo = Infinity; const v = new THREE.Vector3();
  for (const sk of m.skirts) { const a = sk.geo.attributes.position; for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(sk.mesh.matrixWorld); lo = Math.min(lo, v.y); } }
  return m.skirts.length ? lo : null;
};
const run = (app, s, hold, secs = 2) => { const m = new P.HumanModel(app); for (let i = 0; i < secs * 30; i++) { m.update(1 / 30, s, {}); if (hold) m.holdPlace(hold, 1 / 30); } return m; };
const out = {};
for (const [bottom, top] of [['long_skirt', null], ['elder_skirt', null], [null, 'gown'], [null, 'robe'], ['pleated_skirt', null], ['mini_skirt', null]]) {
  const key = bottom || top;
  out[key] = {};
  for (const h of [1.5, 1.67, 1.85]) {
    const app = woman(h, bottom, top);
    HIP = 2.0; KNEE = -2.05;
    const car = run(app, { anim: 'idle', pose: 'hold', hold: { k: 'zz_car', m: 'endure' } }, { k: 'zz_car', m: 'endure' });
    const echo = run(app, { anim: 'idle', pose: 'hold', hold: { k: 'echo', m: 'silence' } }, { k: 'echo', m: 'silence' });
    const stand = run(app, { anim: 'idle' }, null);
    const chair = run(app, { anim: 'idle', sit: true }, null);
    // (the car: the floor 0.11 m under the origin; the echo: the floor is the origin; a chair: the floor 0.46 m down; standing: the origin)
    out[key][h] = { skirts: car.skirts.length, car: lowest(car) === null ? null : +(lowest(car) + 0.11).toFixed(3), echo: lowest(echo) === null ? null : +lowest(echo).toFixed(3),
      chair: lowest(chair) === null ? null : +(lowest(chair) + 0.46).toFixed(3), stand: lowest(stand) === null ? null : +lowest(stand).toFixed(3) };
  }
}
// any seated pose on the car's seat: the hips from 1.4 to 2.3, the knees from -1.2 to -2.4
const sweep = [];
for (const hip of [1.4, 1.6, 1.8, 2.0, 2.2, 2.3]) for (const kn of [-1.2, -1.6, -2.0, -2.4]) {
  HIP = hip; KNEE = kn;
  const m = run(woman(1.67, 'long_skirt'), { anim: 'idle', pose: 'hold', hold: { k: 'zz_car', m: 'endure' } }, { k: 'zz_car', m: 'endure' });
  const v = new THREE.Vector3(), ank = Math.min(m.j.ankleL.getWorldPosition(v).y, m.j.ankleR.getWorldPosition(v).y);
  sweep.push([hip, kn, +(lowest(m) + 0.11).toFixed(3), +(ank + 0.11).toFixed(3), +(lowest(m) - ank).toFixed(3)]);
}
out.sweep = sweep;
console.log(JSON.stringify(out));
