// P1: a chore with no service row (every v1 kind today, and any job a kind's table lacks without service._) is sent to
// the device's middle (index.js serviceTarget -> dev.mid = KIND.at). For a holding device the middle is on the occupant.
// Measure where a Keeper's / Wright's right hand (or tool tip) lands relative to the occupant's torso joints.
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
const DV = await import('./js/hollow/devices.js');
const HUB = await import('./js/hollow/index.js');
const { setReg } = await import('./js/reg.js');
setReg({ clothes: IN.clothes, items: {} });
const V = () => new THREE.Vector3();
const man = { sex: 'm', age: 36, h: 1.82, w: 80, fat: 0.18, build: 0.3, skin: '#c99a76', eye: '#4a3020', hair: '#2a2018', hairstyle: { style: 'crew' },
  face: { shoulders: 0.3 }, outfit: {}, seed: 4711, form: 'classic' };
const alienApp = (caste) => Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a',
  alien: { form: 'true', caste, rank: 2, hue: '#5dff8a', seed: 1234, variant: null } });
const woman = (h) => ({ sex: 'f', age: 30, h, w: 60, fat: 0.22, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bob' }, face: {}, outfit: {}, seed: 515, form: 'slim' });
const out = { rows: [] };
// the hub's serviceTarget over a fake device manager
const hub = Object.create(HUB.Hollow.prototype);
const devs = new Map();
Object.assign(hub, { game: {}, _errs: new Set(), devices: { devs, devAt: (x, y, z) => devs.get(x + ',' + y + ',' + z) || null }, _sv: new THREE.Vector3() });
function segDist(p, a, b) { const ab = b.clone().sub(a), t = Math.max(0, Math.min(1, p.clone().sub(a).dot(ab) / ab.lengthSq())); return p.distanceTo(a.clone().add(ab.multiplyScalar(t))); }
for (const kind of ['frame', 'cocoon', 'echo', 'memory', 'rest', 'nexus', 'organ', 'loom', 'berth']) {
  const K = DV.kindDef(kind);
  if (!K) continue;
  devs.clear();
  const dev = { key: '0,0,0', kind, pos: [0, 0, 0], f: 0, id: 'd1', mid: new THREE.Vector3(0.5 + K.at[0], K.at[1], 0.5 + K.at[2]) };
  devs.set(dev.key, dev);
  const seat = K.seats && K.seats[0] ? K.seats[0] : [0, 0, 0, 0];
  for (const h of [1.5, 1.67, 1.85]) {
    // the occupant: posed by her device (hold k = the kind's pose), feet at the seat, facing -z (f 0)
    const w = new P.HumanModel(woman(h));
    const hold = { k: K.pose || kind, m: 'endure', sg: 0, sa: 0, ey: 1, at: dev.pos, s: 0 };
    for (let i = 0; i < 60; i++) { w.update(1 / 30, { anim: 'idle', pose: 'hold', hold, yaw: 0 }, { worldPos: V() }); w.holdPlace(hold, 1 / 30); }
    const root = new THREE.Group(); root.position.set(0.5 + seat[0], seat[1], 0.5 + seat[2]); root.add(w.group); root.updateMatrixWorld(true);
    const J = {}; for (const k of ['hips', 'chest', 'neck', 'head']) if (w.j[k]) J[k] = w.j[k].getWorldPosition(V());
    for (const [caste, job] of [['keeper', 'put'], ['keeper', 'take'], ['wright', 'inspect'], ['wright', 'crack'], ['wright', 'restart']]) {
      // the unit 0.9 m in front of the device's middle, facing it (yaw PI faces +z)
      const k = new P.HumanModel(alienApp(caste));
      const e = { pos: [0.5, 0, 0.5 + K.at[2] - 0.9], obj: { rotation: { y: Math.PI } } };
      const T = hub.serviceTarget({ k: kind, j: job, at: dev.pos }, e, {});
      const s = { anim: 'work', tend: { k: kind, j: job, at: dev.pos }, tendT: T, yaw: Math.PI, speed: 0 };
      const kr = new THREE.Group(); kr.position.set(e.pos[0], e.pos[1], e.pos[2]); kr.rotation.y = Math.PI; kr.add(k.group);
      let best = 9, bestPart = '', tipBest = 9;
      for (let i = 0; i < 120; i++) {
        k.update(1 / 30, s, { worldPos: new THREE.Vector3(...e.pos) });
        if (i < 60) continue;
        kr.updateMatrixWorld(true);
        const TIP = { wand: 0.33, hook: 0.3, scraper: 0.25 };
        const tl = k.toolKey && k.chore && !['pour', 'lift', 'carry'].includes(k.chore.style) ? (TIP[k.toolKey] || 0) : 0;
        const hand = k.j.gripR.localToWorld(V().set(0, -tl / k.s, 0));
        // distance from the hand (or tool tip) to her torso's axis (hips -> chest -> neck)
        const dT = Math.min(segDist(hand, J.hips, J.chest), segDist(hand, J.chest, J.neck || J.chest));
        if (dT < best) { best = dT; bestPart = hand.y < J.hips.y + 0.12 ? 'pelvis' : hand.y < J.chest.y ? 'abdomen' : hand.y < (J.neck || J.chest).y ? 'chest' : 'above'; tipBest = hand.y; }
      }
      out.rows.push({ kind, h, caste, job, style: k.chore && k.chore.style, tool: k.toolKey, T: T ? [+T.fwd.toFixed(2), +T.up.toFixed(2), +T.side.toFixed(2)] : null,
        handToTorsoAxis: +best.toFixed(3), at: bestPart, handY: +tipBest.toFixed(2), hipsY: +J.hips.y.toFixed(2), chestY: +J.chest.y.toFixed(2) });
      k.dispose();
    }
    w.dispose();
  }
}
console.log(JSON.stringify(out));
