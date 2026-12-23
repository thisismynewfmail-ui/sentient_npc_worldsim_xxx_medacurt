// P5: a far target (the device's middle of a big kind, or a unit not yet at its place): how far does the unit bow?
class Ctx2D { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} fillRect() {} drawImage() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Ctx2D(this)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
globalThis.window = { innerWidth: 1280, innerHeight: 720, addEventListener() {}, removeEventListener() {} };
globalThis.Image = class { constructor() { this.complete = true; this.width = 16; this.height = 16; } };
const fs = await import('node:fs');
const IN = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const THREE = await import('three');
const P = await import('./js/person.js');
const { setReg } = await import('./js/reg.js');
setReg({ clothes: IN.clothes, items: {} });
const V = () => new THREE.Vector3();
const man = { sex: 'm', age: 36, h: 1.82, w: 80, fat: 0.18, build: 0.3, skin: '#c99a76', eye: '#4a3020', hair: '#2a2018', hairstyle: { style: 'crew' },
  face: { shoulders: 0.3 }, outfit: {}, seed: 4711, form: 'classic' };
const alienApp = (caste) => Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a',
  alien: { form: 'true', caste, rank: 2, hue: '#5dff8a', seed: 1234, variant: null } });
const rows = [];
for (const caste of ['wright', 'keeper']) for (const f of [0.6, 1.2, 1.8, 2.5, 3.5]) for (const u of [1.0, 3.0, -1.0]) {
  const m = new P.HumanModel(alienApp(caste));
  const s = { anim: 'work', tend: { k: 'x', j: 'restart', at: [0, 0, 0] }, tendT: { style: 'tend', fwd: f, up: u, side: 0, prop: null }, yaw: 0, speed: 0 };
  for (let i = 0; i < 60; i++) m.update(1 / 30, s, { worldPos: V() });
  m.group.updateMatrixWorld(true);
  const head = m.j.head.getWorldPosition(V()), hips = m.j.hips.getWorldPosition(V());
  // the torso's angle from upright (radians, + forward toward -z)
  const ang = Math.atan2(hips.z - head.z, head.y - hips.y);
  rows.push({ caste, fwd: f, up: u, lean: +m.chore.lean.toFixed(3), torsoFromUpright: +ang.toFixed(3), reach: +(m.chore.reach || 0).toFixed(2) });
  m.dispose();
}
console.log(JSON.stringify({ rows }));
