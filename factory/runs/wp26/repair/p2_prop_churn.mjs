// P2: steady-state construction by the props: a lift's thing is shown from the grasp to the set-down every cycle (3 s),
// and person.js builds it anew each time (setHeld -> makeItemMesh: a Group, a material, 3 meshes, 3 geometries; setTool ->
// a Group, 2 meshes, 2 materials). Count the grip's adds and the materials made over 20 s of steady work (600 frames).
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
const man = { sex: 'm', age: 36, h: 1.82, w: 80, fat: 0.18, build: 0.3, skin: '#c99a76', eye: '#4a3020', hair: '#2a2018', hairstyle: { style: 'crew' },
  face: { shoulders: 0.3 }, outfit: {}, seed: 4711, form: 'classic' };
const alienApp = (caste) => Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a',
  alien: { form: 'true', caste, rank: 2, hue: '#5dff8a', seed: 1234, variant: null } });
// count every Material and BufferGeometry constructed (three's own classes: patch their prototypes' constructors is not
// possible, so count through the 'dispose' wiring: each made object is seen when it first enters the grip's subtree)
const out = {};
for (const [name, job, T] of [['collect with a row item (orrery flask)', 'collect', { style: 'lift', fwd: 0.5, up: 0.9, side: 0, prop: 'haem_flask' }],
  ['goods (a crate lifted, the logistics haul)', 'goods', { style: null, fwd: 0.5, up: 0.9, side: 0, prop: null }],
  ['inspect (a wand held: no churn expected)', 'inspect', { style: null, fwd: 0.6, up: 1.1, side: 0, prop: null }]]) {
  const m = new P.HumanModel(alienApp('drone'));
  const s = { anim: 'work', tend: { k: 'x', j: job, at: [0, 0, 0] }, tendT: T, yaw: 0, speed: 0 };
  for (let i = 0; i < 120; i++) m.update(1 / 30, s, { worldPos: new THREE.Vector3() });      // warm
  let adds = 0, mats = new Set(), geos = new Set(), groups = 0;
  const add0 = m.j.gripR.add.bind(m.j.gripR);
  m.j.gripR.add = (...o) => { adds++; for (const x of o) { if (x.isGroup) groups++; x.traverse((y) => { if (y.material) mats.add(y.material.uuid); if (y.geometry) geos.add(y.geometry.uuid); }); } return add0(...o); };
  for (let i = 0; i < 600; i++) m.update(1 / 30, s, { worldPos: new THREE.Vector3() });
  out[name] = { style: m.chore && m.chore.style, prop: m.chore && m.chore.prop, gripAdds20s: adds, groupsMade: groups, materialsMade: mats.size, geometriesSeen: geos.size, gearMatsNow: m.gearMats.length };
  m.dispose();
}
console.log(JSON.stringify(out));
