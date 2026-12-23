// where her calves, back, soles, hands really are, seated by poses.js seat(): numbers for the seat's front edge, back and foot rest
const CFG = /*CFG*/{};
class Ctx2D { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
const LENIENT = { get: (t, k) => (k in t ? t[k] : () => {}) };
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), LENIENT)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import('three');
const P = await import('./person.mjs'); (await import('./reg.mjs')).setReg({ clothes: CFG.clothes });
const PO = await import('./hollow/poses.mjs'); await import('./hollow/pose_demo.mjs');
const out = [];
for (const h of [1.5, 1.6, 1.67, 1.75, 1.86, 1.92]) for (const form of ['slim', 'classic']) {
  const m = new P.HumanModel({ sex: 'f', age: 28, h, w: 60, fat: form === 'slim' ? 0.2 : 0.6, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'pixie' }, face: form === 'slim' ? {} : { hips: 1.8, bust: 1.5, waist: 0 }, outfit: {}, seed: 909, form });
  const hold = { k: 'demo', m: 'endure', sg: 0, sa: 0, s: 0, f: 0, pu: 0 };
  for (let i = 0; i < 90; i++) { m.holdPlace(hold, 1 / 30); m.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, {}); }
  m.group.updateMatrixWorld(true);
  const v = new THREE.Vector3(), box = (o) => { const pa = o.geometry.attributes.position, L = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); L[0] = Math.min(L[0], v.x); L[1] = Math.min(L[1], v.y); L[2] = Math.min(L[2], v.z); L[3] = Math.max(L[3], v.x); L[4] = Math.max(L[4], v.y); L[5] = Math.max(L[5], v.z); } return L.map((x) => +x.toFixed(3)); };
  const foot = m.j.ankleL.getWorldPosition(new THREE.Vector3()), knee = m.j.kneeL.getWorldPosition(new THREE.Vector3());
  // the hand: the last 3.4 px of the forearm's box: its lowest point, and the grip
  const f = m.meshes.elbowL, pa = f.geometry.attributes.position, B = m.B; let low = 1e9, front = 1e9, lx = [1e9, -1e9];
  const grip = m.j.gripL.getWorldPosition(new THREE.Vector3());
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) for (const y of [-B.lowerArm, -B.lowerArm + 3]) { v.set(sx * B.armW * 0.49, y, sz * B.armD * 0.49); f.localToWorld(v); low = Math.min(low, v.y); front = Math.min(front, v.z); lx = [Math.min(lx[0], v.x), Math.max(lx[1], v.x)]; }
  // the calf's back at the knee, and 8 cm down it
  const cb = [0, 0.05, 0.1].map((d) => { v.set(0, -d / m.s, B.shinD / 2 + 0.25); m.j.kneeL.localToWorld(v); return [+v.y.toFixed(3), +v.z.toFixed(3)]; });
  out.push({ h, form, s: +m.s.toFixed(4), thigh: box(m.meshes.hipL), shin: box(m.meshes.kneeL), torsoZ: box(m.meshes.chest)[5], hipsZ: box(m.meshes.hips)[5], hipsY: box(m.meshes.hips)[1], sole: foot.toArray().map((x) => +x.toFixed(3)), knee: knee.toArray().map((x) => +x.toFixed(3)), calfBack: cb, grip: grip.toArray().map((x) => +x.toFixed(3)), handLow: +low.toFixed(3), under: +(grip.y - low).toFixed(3), armD: +B.armD.toFixed(2), pitch: +(m.cur.shLX + m.cur.elL).toFixed(2), handFront: +front.toFixed(3), handX: lx.map((x) => +x.toFixed(3)) });
}
console.log(JSON.stringify(out));
