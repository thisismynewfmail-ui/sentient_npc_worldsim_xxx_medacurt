const DATA = {"heights": [1.5, 1.58, 1.67, 1.8, 1.92], "steps": [["endure", 0, 1, 160, 0], ["endure", 0, 0, 160, 0], ["resist", 1, 0, 160, 0], ["calm", 0, 1, 160, 40], ["despair", 0, 1, 160, 0], ["endure", 0, 1, 90, 0], ["resist", 1, 0, 90, 40], ["endure", 0, 1, 90, 0], ["resist", 1, 0, 90, 40], ["endure", 0, 1, 90, 0], ["resist", 1, 0, 90, 40], ["endure", 0, 1, 90, 0], ["resist", 1, 0, 90, 40], ["resist", 1, 1, 90, 40], ["resist", 1, 0, 90, 40], ["endure", 0, 1, 90, 40], ["struggle", 1, 0, 90, 40], ["listen", 0, 1, 12, 12], ["struggle", 1, 0, 60, 40], ["calm", 0, 1, 90, 40, "scream"], ["endure", 0, 0, 60, 40, "scream"], ["endure", 0, 1, 90, 40, "scream"], ["talk", 0, 0, 60, 40, "scream"], ["endure", 0, 1, 90, 40, "scream"], ["resist", 0, 0, 60, 40, "scream"], ["calm", 0, 1, 90, 40, "jolt"], ["endure", 0, 0, 60, 40, "jolt"], ["endure", 0, 1, 90, 40, "jolt"], ["talk", 0, 0, 60, 40, "jolt"], ["endure", 0, 1, 90, 40, "jolt"], ["resist", 0, 0, 60, 40, "jolt"]], "three": "file:///tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp31r/all33/web/lib/three.module.min.js"};

class G2 { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return this.createImageData(w, h); }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
class Canvas { constructor() { this.width = this.height = 1; } getContext() { return this.g || (this.g = new Proxy(new G2(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const T3 = (await import('./js/hollow/biomech.js')).V3([0, 0, 0]).constructor, P = await import('./js/person.js');
(await import('./js/reg.js')).setReg({ clothes: {} });
const { DeviceVisuals, kindMeta } = await import('./js/hollow/devices.js');
await import('./js/hollow/poses_all.js');
const THREE = await import(DATA.three), H = 192, Y = 40, X = 8, idx = ((X << 4) | X) * H, M = kindMeta('consoler');
const chunk = { cx: 0, cz: 0, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} };
for (let i = 0; i < 256; i++) chunk.ids[i * H + Y - 1] = 1;
const tile = { type: 'hdev', kind: 'consoler', dev: 'h1:consoler:1', v: 1, f: 0, occ: ['w0'], pw: 0.9, st: M.demo.st, cfg: {} };
chunk.ids[idx + Y] = 2; chunk.tiles[String(idx + Y)] = tile;
const inCh = (x, z) => (x >> 4) === 0 && (z >> 4) === 0, i3 = (x, y, z) => (((x & 15) << 4) | (z & 15)) * H + y, map = new Map();
const world = { chunks: new Map([['0,0', chunk]]), listeners: [], chunk: (a, b) => (a || b ? undefined : chunk), get: (x, y, z) => (inCh(x, z) ? chunk.ids[i3(x, y, z)] : -1), getMeta: () => 0,
  getTile: (x, y, z) => (inCh(x, z) ? chunk.tiles[String(i3(x, y, z))] || null : null), lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg: { blocks: ['air', 'hollow_deck', 'hdev_consoler'].map((name, id) => ({ id, name, solid: id === 1, shape: 'carpet' })) }, entities: { map },
  admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
D.onChunk(chunk);
const dev = D.devAt(X, Y, X), W0 = new T3(), V = new T3(), Q = new T3(), I = new THREE.Matrix4(), out = [];
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();
let n = 0;
for (const h of DATA.heights) for (const x of [{ form: 'slim', fat: 0.2 }, { form: 'classic', fat: 0.6, face: { hips: 1.8, bust: 1.5 } }]) {
  const old = map.get('w0'); if (old) { old.obj.clear(); game.scene.remove(old.obj); old.model.dispose(); }
  const e = { id: 'w0', model: new P.HumanModel(Object.assign({ sex: 'f', age: 28, h, w: 60, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909 }, x)), obj: new THREE.Group(), pos: [0, 0, 0], em: ['fear', 0.8], last: { name: 'Mara', hold: null } };
  e.obj.add(e.model.group); game.scene.add(e.obj); map.set('w0', e);
  for (const [mode, sg, hand, frames, dense, kick] of DATA.steps) {
    dev.st = Object.assign({}, M.demo.st, { hand });
    for (let i = 0; i < frames; i++) {
      const y = D.seatOf(dev, 0, W0), raw = { k: 'consoler', m: mode, sg, sa: 0, at: [X, Y, X], s: 0, f: 0 };
      e.obj.position.copy(W0); e.obj.rotation.y = y || 0; e.last.hold = raw;
      const hold = Object.assign({}, dev.hx ? dev.hx[0] : null, raw, { kick: kick && i < 24 ? kick : null, ka: kick && i < 24 ? i * 0.05 : -1 });
      e.model.holdPlace(hold, 0.05); e.model.update(0.05, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: e.em, hold }, { worldPos: e.obj.position, dist: 4 });
      D.update(0.05, cam);
      if (i >= dense && i % 8) continue;
      game.scene.updateMatrixWorld(true);
      const p = D.S.g.conBones.attributes.position, a = D.S.g.conBones.attributes.aK, pts = [];
      for (let k = 0; k < p.count; k++) { const b = Math.floor(a.getX(k) + 0.5); if (b >= 1 && b <= 20) { V.fromBufferAttribute(p, k).applyMatrix4(dev.vis.bones[b]); pts.push([b, D._toWorld(dev, new T3().copy(V))]); } }
      for (const [name, j] of Object.entries(e.model.j)) for (const o of j.children) {                  // (each limb's own box, its sleeve on it)
        if (!o.isMesh || name === 'head' || name === 'neck' || e.model.skirts.some((k) => k.mesh === o)) continue;
        if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
        const b = o.geometry.boundingBox; I.copy(o.matrixWorld).invert();
        for (const [w, q] of pts) { Q.copy(q).applyMatrix4(I); const d = Math.min(Q.x - b.min.x, b.max.x - Q.x, Q.y - b.min.y, b.max.y - Q.y, Q.z - b.min.z, b.max.z - Q.z) * e.model.s; n++; if (d > (kick ? 0 : -0.01)) out.push([+d.toFixed(4), w, name, h, x.form, mode, hand, i]); }
      }
    }
  }
}
out.sort((a, b) => b[0] - a[0]);
console.log(JSON.stringify({ n, worst: out.slice(0, 3), errors: [...D._errs.keys()], h: dev.vis.s.h }));
