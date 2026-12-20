// the far rule's estimate against the pose's real reach: for points near the edge of reach, the shortfall the far check
// computes (chores.js TI[8], exposed by a scratch copy) and the hand's real distance with the rule off (row true, FAR_OUT huge)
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
const C = await import('./js/hollow/chores.js');
const P = await import('./js/person.js');
const { setReg } = await import('./js/reg.js');
setReg({ clothes: IN.clothes, items: {} });
const V = () => new THREE.Vector3();
const man = { sex: 'm', age: 36, h: 1.82, w: 80, fat: 0.18, build: 0.3, skin: '#c99a76', eye: '#4a3020', hair: '#2a2018', hairstyle: { style: 'crew' }, face: { shoulders: 0.3 }, outfit: {}, seed: 4711, form: 'classic' };
const alienApp = (caste) => Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a', alien: { form: 'true', caste, rank: 2, hue: '#5dff8a', seed: 1234, variant: null } });
const TIP = { wand: 0.33, hook: 0.3, scraper: 0.25 };
const rows = [];
for (const [caste, style, f, u, sd] of [['drone', 'tend', 0.3, 2.0, 0], ['drone', 'tap', 0.3, 2.0, 0], ['drone', 'probe', 1.0, 2.0, 0], ['cantor', 'guide', 1.0, 2.0, 0], ['cantor', 'tap', 1.0, 2.0, 0],
  ['wright', 'tap', 1.2, 1.0, 0], ['wright', 'tap', 1.0, 0.2, 0], ['keeper', 'thread', 0.9, 1.6, 0], ['wright', 'tap', 0.6, 1.0, 0]]) {
  const m = new P.HumanModel(alienApp(caste));
  const s = { anim: 'work', tend: { k: 'x', j: null, at: [0, 0, 0] }, tendT: { style, fwd: f, up: u, side: sd, prop: null, row: true }, yaw: 0, speed: 0 };
  let worst = 0, best = 9; const hr = V(), tgt = new THREE.Vector3(sd, u, -f);
  for (let i = 0; i < 120; i++) {
    m.update(1 / 30, s, { worldPos: V() });
    if (i > 45) { m.group.updateMatrixWorld(true); const tl = m.toolKey ? (TIP[m.toolKey] || 0) : 0; const d = m.j.gripR.localToWorld(hr.set(0, -tl / m.s, 0)).distanceTo(tgt); worst = Math.max(worst, d); best = Math.min(best, d); }
  }
  rows.push({ caste, style, f, u, sd, chore: m.chore.style, shortfall: +C._dbg.short.toFixed(3), t0: +C._dbg.t0.toFixed(2), tilt: +C._dbg.tilt.toFixed(2), worst: +worst.toFixed(3), best: +best.toFixed(3), H: +m.dims.H.toFixed(2) });
  m.dispose();
}
console.log(JSON.stringify({ rows }));
