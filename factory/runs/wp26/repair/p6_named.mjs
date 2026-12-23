// P6: chorePose's cost a call (warm), and person.update's cost with and without a chore, per frame per unit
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
const C = await import('./js/hollow/chores.js');
const { setReg } = await import('./js/reg.js');
setReg({ clothes: IN.clothes, items: {} });
const man = { sex: 'm', age: 36, h: 1.82, w: 80, fat: 0.18, build: 0.3, skin: '#c99a76', eye: '#4a3020', hair: '#2a2018', hairstyle: { style: 'crew' },
  face: { shoulders: 0.3 }, outfit: {}, seed: 4711, form: 'classic' };
const alienApp = (caste) => Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a',
  alien: { form: 'true', caste, rank: 2, hue: '#5dff8a', seed: 1234, variant: null } });
const out = {};
const m = new P.HumanModel(alienApp('wright'));
const stand = { B: m.B, s: m.s, dims: m.dims, alien: m.alien, app: m.app, t: 3.3 };
const p = {}, o = {};
for (const style of ['tend', 'crank', 'lift', 'reach_up']) {
  const T = { style, fwd: 0.55, up: 1.0, side: 0.1, prop: null, row: true }, s = { anim: 'work', tend: { k: 'x', j: 'turn', at: [0, 0, 0] }, speed: 0 };
  for (let i = 0; i < 3000; i++) { stand.t += 1 / 60; C.chorePose(stand, p, s, T, 1 / 60, o); }
  const t0 = process.hrtime.bigint();
  const N = 20000;
  for (let i = 0; i < N; i++) { stand.t += 1 / 60; C.chorePose(stand, p, s, T, 1 / 60, o); }
  out['chorePose_us_' + style] = Number(process.hrtime.bigint() - t0) / 1000 / N;
}
// person.update per frame: generic work vs a chore
for (const [name, s] of [['update_generic_work', { anim: 'work', yaw: 0, speed: 0 }], ['update_chore_crank', { anim: 'work', tend: { k: 'x', j: 'turn', at: [0, 0, 0] }, tendT: { style: 'crank', fwd: 0.55, up: 1.0, side: 0.1, prop: null, row: true }, yaw: 0, speed: 0 }]]) {
  const mm = new P.HumanModel(alienApp('wright'));
  const ctx = { worldPos: new THREE.Vector3() };
  for (let i = 0; i < 600; i++) mm.update(1 / 60, s, ctx);
  const t0 = process.hrtime.bigint(); const N = 4000;
  for (let i = 0; i < N; i++) mm.update(1 / 60, s, ctx);
  out[name + '_us'] = Number(process.hrtime.bigint() - t0) / 1000 / N;
  mm.dispose();
}
console.log(JSON.stringify(out));
