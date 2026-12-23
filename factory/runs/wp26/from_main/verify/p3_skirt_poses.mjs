// P3: the skirt's floor clamp (person.js Skirt.update a.floor/a.roll) over every built-in hold pose x every mode, a long
// skirt and a gown, three heights: the skirt's lowest point, the lower ankle and knee (world), and the hem's front/back
// reach - run on the base and on the branch and compared outside.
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
const PO = await import('./js/hollow/poses.js');
const { setReg } = await import('./js/reg.js');
setReg({ clothes: IN.clothes, items: {} });
const V = () => new THREE.Vector3();
const outfit = (bottom, top) => ({ outer_bottom: bottom ? { k: 'cloth:' + bottom, col: '#5a3a6a', col2: '#2a2a3a', pat: 'solid', n: 1, q: 2, slot: 'outer_bottom', seed: 77 } : undefined,
  outer_top: { k: 'cloth:' + (top || 'frilly_blouse'), col: '#d8d0c0', col2: '#2a2a3a', pat: 'solid', n: 1, q: 2, slot: 'outer_top', seed: 78 },
  feet_outer: { k: 'cloth:ankle_boots', col: '#2a2420', n: 1, q: 2, slot: 'feet_outer', seed: 79 } });
const woman = (h, bottom, top) => ({ sex: 'f', age: 30, h, w: 60, fat: 0.22, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bob' }, face: {}, outfit: outfit(bottom, top), seed: 515, form: 'slim' });
const rows = [];
const kinds = PO.HOLD_KINDS.slice();
const modes = Object.keys(PO.MODES);
for (const [bottom, top] of [['long_skirt', null], [null, 'gown']]) {
  for (const h of [1.5, 1.67, 1.85]) {
    for (const k of kinds) {
      for (const md of modes) {
        const m = new P.HumanModel(woman(h, bottom, top));
        const hold = { k, m: md, sg: 0, sa: 0, ey: 1 };
        for (let i = 0; i < 45; i++) { m.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, { worldPos: V() }); m.holdPlace(hold, 1 / 30); }
        m.group.updateMatrixWorld(true);
        let lo = Infinity, hiLow = -Infinity, zf = Infinity, zb = -Infinity, sum = 0, n = 0;
        const v = V();
        for (const sk of m.skirts) { const a = sk.geo.attributes.position; for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(sk.mesh.matrixWorld); lo = Math.min(lo, v.y); zf = Math.min(zf, v.z); zb = Math.max(zb, v.z); sum += v.y; n++; } }
        const ank = Math.min(m.j.ankleL.getWorldPosition(v).y, m.j.ankleR.getWorldPosition(v).y);
        const kn = Math.min(m.j.kneeL.getWorldPosition(v).y, m.j.kneeR.getWorldPosition(v).y);
        const hip = m.j.hips.getWorldPosition(v).y;
        rows.push({ c: bottom || top, h, k, md, sk: m.skirts.length, lo: +lo.toFixed(4), mean: n ? +(sum / n).toFixed(4) : null, zf: +zf.toFixed(3), zb: +zb.toFixed(3), ank: +ank.toFixed(4), kn: +kn.toFixed(4), hip: +hip.toFixed(4), lie: +(m.cur.lie || 0).toFixed(2) });
        m.dispose();
      }
    }
  }
}
console.log(JSON.stringify({ rows }));
