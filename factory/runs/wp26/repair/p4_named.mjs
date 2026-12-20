// P4: the reach claim over a grid of service points (not only the suite's fixed points): fwd 0.3..1.0, up 0.15..2.2,
// side -0.45..0.45, for three castes and the reaching styles; the hand (or tool tip) distance after settling.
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
const V = () => new THREE.Vector3();
const man = { sex: 'm', age: 36, h: 1.82, w: 80, fat: 0.18, build: 0.3, skin: '#c99a76', eye: '#4a3020', hair: '#2a2018', hairstyle: { style: 'crew' },
  face: { shoulders: 0.3 }, outfit: {}, seed: 4711, form: 'classic' };
const alienApp = (caste) => Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a',
  alien: { form: 'true', caste, rank: 2, hue: '#5dff8a', seed: 1234, variant: null } });
const TIP = { wand: 0.33, hook: 0.3, scraper: 0.25 };
const rows = [];
const styles = ['tend', 'valve', 'thread', 'tap', 'probe', 'guide', 'brace', 'pour', 'read', 'low', 'reach_up'];
for (const caste of ['drone', 'wright', 'cantor']) {
  const m = new P.HumanModel(alienApp(caste));
  for (const style of styles) {
    for (const f of [0.3, 0.5, 0.75, 1.0]) for (const u of [0.15, 0.5, 0.9, 1.3, 1.7, 2.0]) for (const sd of [-0.4, 0, 0.4]) {
      const T = { style, fwd: f, up: u, side: sd, prop: null, row: true };
      const s = { anim: 'work', tend: { k: 'x', j: null, at: [0, 0, 0] }, tendT: T, yaw: 0, speed: 0 };
      let best = 9, worst = 0;
      const tgt = new THREE.Vector3(sd, u, -f);
      for (let i = 0; i < 75; i++) {
        m.update(1 / 30, s, { worldPos: V() });
        if (i < 45) continue;
        m.group.updateMatrixWorld(true);
        const tl = m.toolKey && !['pour', 'lift', 'carry'].includes(style) ? (TIP[m.toolKey] || 0) : 0;
        const d = m.j.gripR.localToWorld(V().set(0, -tl / m.s, 0)).distanceTo(tgt);
        best = Math.min(best, d); worst = Math.max(worst, d);
      }
      rows.push([caste, style, f, u, sd, +worst.toFixed(3), +best.toFixed(3), +m.dims.H.toFixed(2)]);
    }
  }
  m.dispose();
}
console.log(JSON.stringify({ rows }));
