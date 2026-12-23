// Finding 4 from another side: a registered pose that writes NaN (or junk) into each single field of its output that the broken-pose
// guard does not name - for 30 frames, then the plain frame hold for 90. The live model and her crowd figure: any number in her joints
// or her face not finite during it, or still after it?
const [, , R, three] = process.argv;
const img = (w, h) => ({ data: new Uint8ClampedArray(Math.max(1, w * h * 4)), width: w, height: h });
class Ctx2D { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return img(w, h); } createImageData(w, h) { return img(w, h); } putImageData() {} fillRect() {} drawImage() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Ctx2D(this)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import(three);
const P = await import(R + '/js/person.js');
const PO = await import(R + '/js/hollow/poses.js');
const S = await import(R + '/js/hollow/standins.js');
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
const base = (p, o) => { PO.stand(p); PO.arms(p, 0.08); o.follow = true; };
const CASES = {
  'p.wrL NaN': (p) => { p.wrL = NaN; }, 'p.wrR Infinity': (p) => { p.wrR = Infinity; }, 'o.lids NaN': (p, o) => { o.lids = NaN; }, 'o.talk NaN': (p, o) => { o.talk = NaN; },
  'o.gaze [NaN,NaN]': (p, o) => { PO.gaze(o, NaN, NaN); }, 'o.expr [scared,NaN]': (p, o) => { PO.face(o, 'scared', NaN); }, 'o.expr unknown name': (p, o) => { PO.face(o, 'zzz', 0.5); }, 'o.expr __proto__': (p, o) => { PO.face(o, '__proto__', 0.5); },
  'o.expr string': (p, o) => { o.expr = 'scared'; }, 'o.expr null entry': (p, o) => { o.expr = [null, 1]; }, 'o.gaze string': (p, o) => { o.gaze = 'x'; },
  'o.lie NaN': (p, o) => { o.lie = NaN; }, 'o.hipsY -999': (p, o) => { o.hipsY = -999; }, 'p.headX string': (p) => { p.headX = '0.4'; }, 'o.spin NaN': (p, o) => { o.spin = NaN; }, 'p.shLX 1e9': (p) => { p.shLX = 1e9; },
  'p new key NaN': (p) => { p.zzz = NaN; }, 'p.fingers NaN': (p) => { p.legYaw = NaN; } };
let i = 0; const names = {};
for (const c in CASES) { const n = 'zz_nan' + String.fromCharCode(97 + (i++)); names[c] = n; PO.registerPose(n, { pose(p, o) { base(p, o); CASES[c](p, o); } }); }
const badNum = (obj, path, out, depth) => { if (!obj || depth > 3) return; for (const k of Object.keys(obj)) { const v = obj[k]; if (typeof v === 'number') { if (!Number.isFinite(v)) out.push(path + k); } else if (v && typeof v === 'object' && !(v instanceof THREE.Object3D) && !v.isTexture && !v.isMaterial && !ArrayBuffer.isView(v) && !(v instanceof Canvas) && !v.isBufferGeometry) badNum(v, path + k + '.', out, depth + 1); } };
const modelBad = (m) => { const out = []; badNum(m.cur, 'cur.', out, 0); badNum(m.face, 'face.', out, 0); for (const k of ['headYaw', 'headPitch', 'lid', 't', 'phase', 'spinA', 'gazeX', 'gazeY']) if (typeof m[k] === 'number' && !Number.isFinite(m[k])) out.push(k);
  m.group.updateMatrixWorld(true); let jb = []; for (const k in m.j) if (m.j[k].matrixWorld.elements.some((v) => !Number.isFinite(v))) jb.push(k); if (jb.length) out.push('joints ' + jb.join(',')); return [...new Set(out)]; };
for (const c in CASES) {
  const m = new P.HumanModel(woman), hold = { k: names[c], m: 'endure', sg: 0.3, sa: 0, ey: NaN, at: [0, 0, 0], f: 0, s: 0 }, plain = { k: 'frame', m: 'endure', sg: 0.3, sa: 0, ey: 0.8, at: [0, 0, 0], f: 0, s: 0 };
  let err = null, dur = [], aft = [];
  try {
    for (let q = 0; q < 30; q++) { m.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, { worldPos: new THREE.Vector3(), dist: 4 }); m.holdPlace(hold, 1 / 30); }
    dur = modelBad(m);
    for (let q = 0; q < 90; q++) { m.update(1 / 30, { anim: 'idle', pose: 'hold', hold: plain }, { worldPos: new THREE.Vector3(), dist: 4 }); m.holdPlace(plain, 1 / 30); }
    aft = modelBad(m);
  } catch (e) { err = String(e && e.message).slice(0, 120); }
  // the crowd figure
  const F = new S.Figure(), C = new S.Crowd(new THREE.MeshBasicMaterial(), 2), b = C.alloc(); F.reset(S.parseLook(null, 'x'), 0); F.block = b; F.world.identity();
  let cerr = null, cd = 0, ca = 0; const cnt = () => { let n = 0; for (let q = 0; q < S.BOXES * 16; q++) if (!Number.isFinite(C.mesh.instanceMatrix.array[b * S.BOXES * 16 + q])) n++; return n; };
  try { for (let q = 0; q < 30; q++) F.pose(hold, 1 / 30); C.setBody(b, F); cd = cnt(); for (let q = 0; q < 90; q++) F.pose(plain, 1 / 30); C.setBody(b, F); ca = cnt(); } catch (e) { cerr = String(e && e.message).slice(0, 120); }
  console.log(c.padEnd(22) + ' live: ' + (err ? 'THROWS ' + err : 'during ' + (dur.join(' ') || 'ok') + ' | after ' + (aft.join(' ') || 'ok')) + '  || crowd: ' + (cerr ? 'THROWS ' + cerr : cd + ' / ' + ca + ' bad numbers'));
}
