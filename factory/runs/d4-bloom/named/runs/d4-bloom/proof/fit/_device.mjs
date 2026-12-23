// _device.mjs - shared by check_fit.mjs and sketch.mjs (copied beside the checkout's modules by _mods.py): a stand-in page, a small
// world with one real device of the kind in it (devices.js), and real women (person.js) in its seats, stepped as the game does:
// the kind's hx composed into her hold, her pose, then the device.
export const CFG = /*CFG*/{};
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} }
const LENIENT = { get: (t, k) => (k in t ? t[k] : () => {}) };
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), LENIENT)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
export const THREE = await import('three');
export const P = await import('./person.mjs');
(await import('./reg.mjs')).setReg({ clothes: CFG.clothes });
const { DeviceVisuals, kindDef, kindMeta } = await import('./hollow/devices.mjs');
await import('./hollow/poses_all.mjs');
export const PO = await import('./hollow/poses.mjs');
export const KEY = CFG.key, K = kindDef(KEY), M = kindMeta(KEY), out = { errors: PO.POSE_ERRORS.slice() };
if (!K) { console.log(JSON.stringify({ err: 'no kind ' + KEY + ' in devices.js: is it in its aggregator (kinds_*.js)?' })); process.exit(0); }

// ---- a small world with the device in it
export const H = 128, Y = 40, X0 = 8;
const idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y, chunks = new Map();
const chunkOf = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} }); return chunks.get(k); };
const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
const reg = { blocks: ['air', 'hollow_deck', 'hdev_' + KEY].map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: 'carpet' })) };
const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz), get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1),
  getMeta: () => 0, getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
export const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} },
  audio: null, on() { return () => {}; } };
for (let dx = -7; dx <= 7; dx++) for (let dz = -7; dz <= 7; dz++) chunkOf(X0 + dx, X0 + dz).ids[idx(X0 + dx, Y - 1, X0 + dz)] = 1;
export const slot = CFG.slot | 0, demo = M.demo || {}, poseOf = (s) => (Array.isArray(M.pose) ? M.pose[s] : M.pose || KEY);
const occ = M.seats.map((_, s) => (CFG.all ? s < (CFG.occ || 99) : s === slot) ? 'w' + s : null);
const tile = { type: 'hdev', kind: KEY, dev: 'h1:' + KEY + ':1', v: 1, f: 0, occ, pw: 0.9, st: demo.st || {}, cfg: {}, g: demo.g };
{ const c = chunkOf(X0, X0), i = idx(X0, Y, X0); c.ids[i] = 2; c.tiles[String(i)] = tile; }
export const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
for (const c of chunks.values()) D.onChunk(c);
export const dev = D.devAt(X0, Y, X0);
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();

// ---- the women: four builds and outfits, any height
export const woman = (h, x) => Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909, form: 'slim' }, x);
export const LOOKS = { slim: {}, 'broad and long-haired': { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, hairstyle: { style: 'long_straight' } },
  'long skirt': { outfit: { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }, hairstyle: { style: 'twin_tails' } },
  dress: { outfit: { outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } }, hairstyle: { style: 'high_ponytail' } } };
const DT = 1 / 20, W0 = new THREE.Vector3(), W1 = new THREE.Vector3();
// (the server's own place for her height: dev_bloom.Bloom.body_at)
function seatFor(e) { const y = D.seatOf(dev, e.s, W0); D._toLocal(dev, W0, W1); W1.z = CFG.k0 + CFG.k1 * e.h; D._toWorld(dev, W0.copy(W1)); return y; }
// a woman in seat s (the one before her there is let go); {id, model, obj, last, s}
export function sit(s, h, look) {
  const id = 'w' + s, old = game.entities.map.get(id), e = old || { id, model: null, obj: new THREE.Group(), pos: [0, 0, 0], em: ['fear', 0.8], last: { name: 'Mara', hold: null }, s };
  if (!old) { game.scene.add(e.obj); game.entities.map.set(id, e); } else if (e.model) { e.obj.clear(); if (e.model.dispose) e.model.dispose(); }
  e.model = new P.HumanModel(woman(h, LOOKS[look])); e.obj.add(e.model.group); e.h = h; e.look = look;
  return e;
}
// n steps of 1/20 s for everybody in her mode; `each(i)` after each; a jolt at step `jolt`
export function run(mode, sg, sa, n, each, jolt = -1) {
  for (let i = 0; i < n; i++) {
    for (const e of game.entities.map.values()) {
      const y = seatFor(e), raw = { k: poseOf(e.s), m: mode, sg, sa, at: [X0, Y, X0], s: e.s, f: 0 };
      e.obj.position.copy(W0); e.obj.rotation.y = Number.isFinite(y) ? y : 0; e.last.hold = raw;
      const hold = Object.assign({}, dev.hx ? dev.hx[e.s] : null, raw, i === jolt ? { kick: 'jolt', ka: 0.1 } : { kick: null, ka: -1 });
      e.model.holdPlace(hold, DT); e.model.update(DT, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: e.em, hold }, { worldPos: e.obj.position, dist: 4 });
    }
    D.update(DT, cam);
    if (each) each(i);
  }
}
export const nameOf = (o) => { const u = o.material.userData || {}; return (u.variantOf || Object.keys(D.S.m).find((k) => D.S.m[k] === o.material) || o.material.type); };
export const shown = (o) => { for (let q = o; q; q = q.parent) if (q.visible === false) return false; return true; };
