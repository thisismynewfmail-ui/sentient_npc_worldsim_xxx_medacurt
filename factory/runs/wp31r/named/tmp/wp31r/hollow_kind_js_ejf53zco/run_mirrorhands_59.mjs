const DATA = {"three": "file:///tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp31r/all33/web/lib/three.module.min.js", "seed": 7};

let rnd = DATA.seed >>> 0;                                  // (her fidgets and blinks: the same for the same seed)
Math.random = () => { rnd = (rnd + 0x6d2b79f5) >>> 0; let t = Math.imul(rnd ^ (rnd >>> 15), 1 | rnd); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
class Canvas { constructor() { this.width = this.height = 1; } getContext() { return this.g || (this.g = new Proxy(new Ctx2D(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import(DATA.three), P = await import('./js/person.js');
(await import('./js/reg.js')).setReg({ clothes: {} });
const { DeviceVisuals } = await import('./js/hollow/devices.js');
await import('./js/hollow/poses_all.js');
const H = 128, Y = 40, X = 8, ids = new Uint16Array(256 * H), at = (((X & 15) << 4) | (X & 15)) * H + Y;
for (let i = 0; i < 256; i++) ids[i * H + Y - 1] = 1;
ids[at] = 2;
const ST = { sk: 0, rec: 0.6, scr: 0, rest: 0, sp: 1 }, tile = { type: 'hdev', kind: 'mirrorhands', dev: 'h1:mirrorhands:1', v: 1, f: 0, occ: ['w'], pw: 0.9, st: ST, cfg: {} };
const chunk = { cx: 0, cz: 0, ids, meta: new Uint8Array(256 * H), tiles: { [at]: tile } }, inn = (x, z) => x >= 0 && z >= 0 && x < 16 && z < 16;
const world = { chunks: new Map([['0,0', chunk]]), listeners: [], chunk: (x, z) => (x || z ? undefined : chunk), get: (x, y, z) => (inn(x, z) ? ids[((x << 4) | z) * H + y] : -1), getMeta: () => 0,
  getTile: (x, y, z) => (inn(x, z) && chunk.tiles[((x << 4) | z) * H + y]) || null, lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg: { blocks: ['air', 'hollow_deck', 'hdev_mirrorhands'].map((name, id) => ({ id, name, solid: id === 1, shape: 'carpet' })) }, entities: { map: new Map() },
  admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on: () => () => {} };
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500), W = new THREE.Vector3(), Q = new THREE.Vector3(), I = new THREE.Matrix4(), M = new THREE.Matrix4();
D.onChunk(chunk);
const dev = D.devAt(X, Y, X), e = { id: 'w', model: null, obj: new THREE.Group(), pos: [0, 0, 0], em: ['fear', 0.8], last: { name: 'Mara', hold: null } };
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();
game.scene.add(e.obj); game.entities.map.set('w', e);
const sit = (h, broad) => { e.obj.clear(); if (e.model && e.model.dispose) e.model.dispose();
  e.model = new P.HumanModel(Object.assign({ sex: 'f', age: 28, h, w: 60, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, outfit: {}, seed: 909 }, broad ? { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5 } } : { fat: 0.2, form: 'slim', face: {} }));
  e.obj.add(e.model.group); };
const step = (mode, sg, sa, fd, n, each) => { for (let i = 0; i < n; i++) {
  const y = D.seatOf(dev, 0, W), raw = { k: 'mirrorhands', m: mode, sg, sa, at: [X, Y, X], s: 0, f: 0, fd }, hold = Object.assign({}, dev.hx ? dev.hx[0] : null, raw, { kick: null, ka: -1 });
  e.obj.position.copy(W); e.obj.rotation.y = Number.isFinite(y) ? y : 0; e.last.hold = raw;
  e.model.holdPlace(hold, 0.05); e.model.update(0.05, { anim: 'idle', pose: 'hold', em: e.em, hold }, { worldPos: e.obj.position, dist: 4 });
  D.update(0.05, cam); if (each) each(i); } };
const cloud = (g, h) => { const p = g.attributes.position, had = new Set(), L = []; for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map((v) => Math.round(v / h)).join(); if (!had.has(k)) { had.add(k); L.push([p.getX(i), p.getY(i), p.getZ(i)]); } } return L; };
const out = { deep: 0, near: 9, tie: 0, off: {}, rows: 0 };
let bone = null, glass = null;
for (const h of [1.5, 1.67, 1.8, 1.92]) for (const broad of [false, true]) { sit(h, broad);
  for (let sk = 0; sk < 6; sk++) for (const [mode, sg, sa, fd] of [['work', 0, 0.15, 1], ['defiant', 0.1, 0.1, 0.2], ['struggle', 1, 0, 1], ['despair', 0, 1, 0.6], ['slump', 0, 0.6, 1]]) {
    dev.st = Object.assign({}, ST, { sk });
    step(mode, sg, sa, fd, 46, (n) => { if (n < 22 || n % 6) return;
      const v = dev.vis, m = e.model, B = m.B, s = m.s, w = [h, broad ? 'broad' : 'slim', mode, 'trade ' + sk, fd], x = [-9, 9];
      if (!bone) { bone = cloud(v.cuff.geometry, 0.02); glass = cloud(v.glass[0].geometry, 0.02); }
      game.scene.updateMatrixWorld(true);
      const boxes = [['chest', 'chest', B.chestH / 2, B.chestW, B.chestH, B.chestD], ['head', 'head', 4, 8, 8, 8], ['thigh', 'hipL', -B.thighLen / 2, B.legW, B.thighLen, B.legD], ['thigh', 'hipR', -B.thighLen / 2, B.legW, B.thighLen, B.legD]]
        .map((b) => [b, new THREE.Matrix4().copy(m.j[b[1]].matrixWorld).invert()]);
      for (let i = 0; i < 2; i++) { M.copy(v.glass[i].matrix); out.rows++;
        for (const L of [bone, glass]) for (const p of L) { Q.set(...p).applyMatrix4(M);
          if (p[2] < -0.05) { if (i === 0) x[0] = Math.max(x[0], Q.x); else x[1] = Math.min(x[1], Q.x); }
          D._toWorld(dev, Q);
          for (const [b, inv] of boxes) { W.copy(Q).applyMatrix4(inv); const d = Math.min(b[3] / 2 - Math.abs(W.x), b[4] / 2 - Math.abs(W.y - b[2]), b[5] / 2 - Math.abs(W.z)) * s; if (d > out.deep) { out.deep = d; out.where = [b[0], ...w]; } } } }
      if (x[1] - x[0] < out.near) { out.near = x[1] - x[0]; out.nearAt = w; }
      // the tendons' lower ends (the first ring of cords 2..5) against the nearest bone of their sleeve
      const g = v.cord.geometry.attributes.position, per = g.count / 9;
      for (let c = 2; c < 6; c++) { let ring = 0; const ctr = new THREE.Vector3(); for (let k = 0; k < 4; k++) { ctr.x += g.getX(c * per + k) / 4; ctr.y += g.getY(c * per + k) / 4; ctr.z += g.getZ(c * per + k) / 4; ring++; }
        v.cord.mesh.updateWorldMatrix(true, false); ctr.applyMatrix4(v.cord.mesh.matrixWorld); D._toLocal(dev, ctr, ctr); M.copy(v.glass[(c - 2) >> 1].matrix); let best = 9;
        for (const p of bone) best = Math.min(best, Q.set(...p).applyMatrix4(M).distanceTo(ctr)); if (best > out.tie) { out.tie = best; out.tieAt = w; } } }); } }
// without power, switched off, faulted: whoever sits there, and with nothing said of her (no wk)
sit(1.67, false);
for (const [name, st, pw] of [['running', {}, 0.9], ['no power', {}, 0], ['off', { on: false }, 0.9], ['fault', { fault: 1 }, 0.9], ['running again', {}, 0.9]]) {
  dev.st = Object.assign({}, ST, st); dev.pw = pw; step('work', 0, 0.15, 1, 200, () => { dev.pw = pw; }); const v = dev.vis, a = v.s.turn; step('work', 0, 0.15, 1, 20, () => { dev.pw = pw; });
  out.off[name] = [v.busy, dev.hx && dev.hx[0] ? dev.hx[0].sk : null, Math.abs(v.s.turn - a) > 1e-3]; }
// she sits on the cushion, not over it
{ const v = dev.vis; let top = -9, low = 9; game.scene.updateMatrixWorld(true);
  v.grp.traverse((o) => { if (!o.isMesh || o.isInstancedMesh) return; const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) { Q.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); D._toLocal(dev, Q, Q); if (Math.abs(Q.x) < 0.12 && Math.abs(Q.z + 0.04) < 0.12 && Q.y > 0.5 && Q.y < 0.8) top = Math.max(top, Q.y); } });
  for (const h of [1.5, 1.92]) { sit(h, false); step('work', 0, 0.15, 1, 10); game.scene.updateMatrixWorld(true); const m = e.model, B = m.B; for (const j of ['hipL', 'hipR']) for (const z of [-1, 1]) { Q.set(0, -1, z * B.legD / 2).applyMatrix4(m.j[j].matrixWorld); D._toLocal(dev, Q, Q); low = Math.min(low, Q.y); out.high = Math.max(out.high || 0, z > 0 ? Math.min(Q.y, 9) : 0); } }
  out.top = top; out.low = low; }
out.errors = [...D._errs.keys()];
console.log(JSON.stringify(out));
