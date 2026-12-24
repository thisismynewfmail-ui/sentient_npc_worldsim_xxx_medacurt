"""The androids in the browser (web/js/android/), run in Node.js on the browser's own code with a stand-in for the page:

  * every part of every one of the hundred models - pristine, worn and wrecked, and with odd genes - builds, every vertex of it
    a number, and is of a size with what the server thinks it is (androids/person.py SIZE);
  * whole units of every kind, and mixed ones, through everything the server can have them do: every joint a number, their feet
    on the floor; a doll's walk keeps a foot where she put it down, sets it near the middle line, throws the heel up behind; her
    hair goes back as she sets off and hangs again when she has stopped;
  * a head as a thing: on the ground (on it, not over it, however it lies), kicked, in a machine, picked by the crosshair;
  * a limb let go of falls, lies down flat and stays; a head and an armful are held between two hands;
  * in every dress and skirt there is, standing, walking, running, stepping back and aside, her legs stay under the cloth;
  * every machine builds, with somebody in it and without; a bin shows no more and no less than is in it.

    python3 tests/test_androids_client.py            (Node.js 20 or later; about 25 s)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return bool(ok)


HEAD_JS = r"""
import { register } from 'node:module';
import { pathToFileURL } from 'node:url';
const R = pathToFileURL(process.argv[2] + '/').href;
register('data:text/javascript,' + encodeURIComponent(`
  export async function resolve(s, c, n) { if (s === 'three') return { url: '${R}lib/three.module.min.js', shortCircuit: true }; return n(s, c); }
  export async function load(u, c, n) { return n(u, u.startsWith('${R}') ? { ...c, format: 'module' } : c); }`), pathToFileURL('./'));
// a page: canvases that keep their pixels, a clock
class Ctx { constructor(c) { this.canvas = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } createImageData(w, h) { return this.getImageData(0, 0, w, h); } putImageData() {} measureText() { return { width: 8 }; } createLinearGradient() { return { addColorStop() {} }; } createRadialGradient() { return { addColorStop() {} }; } }
for (const k of ['fillRect', 'clearRect', 'drawImage', 'beginPath', 'arc', 'fill', 'stroke', 'moveTo', 'lineTo', 'closePath', 'save', 'restore', 'translate', 'scale', 'rotate', 'fillText', 'strokeRect', 'rect', 'clip', 'setTransform', 'ellipse', 'quadraticCurveTo', 'bezierCurveTo']) Ctx.prototype[k] = () => {};
class El { constructor() { this.style = {}; this.width = 1; this.height = 1; this.classList = { add() {}, remove() {}, toggle() {} }; this.dataset = {}; } getContext() { return this._g || (this._g = new Ctx(this)); } appendChild(c) { return c; } append() {} addEventListener() {} setAttribute() {} toDataURL() { return ''; } remove() {} }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new El(), createElementNS: () => new El(), createTextNode: () => new El(), body: new El(), documentElement: new El(), getElementById: () => null, querySelector: () => null, addEventListener() {} };
globalThis.window = globalThis; globalThis.addEventListener = () => {}; globalThis.requestAnimationFrame = () => 0; globalThis.Image = El; globalThis.localStorage = { getItem: () => null, setItem() {} };
const THREE = await import('three'), D = await import(R + 'js/android/designs.js');
const out = {}, bad = [], fin = (v) => Number.isFinite(v), G0 = '777777700000', note = (s) => { if (bad.length < 12) bad.push(s); };
const done = () => { out.bad = bad; console.log('@@' + JSON.stringify(out)); process.exit(0); };
"""

PARTS_JS = HEAD_JS + r"""
const L = await import(R + 'js/android/limbs.js'), T = await import(R + 'js/android/torso.js'), H = await import(R + 'js/android/heads.js');
let n = 0; const size = {}, px = 0.0531, share = +process.argv[3], of = +process.argv[4];
for (const c of D.CLASSES) for (const [i, key] of D.KEYS[c].entries()) {
  if (i % of !== share) continue;
  for (const [q, g] of [[5, G0], [3, '0f3a5c1b28d4'], [1, 'f0c5a3e47b1d'], [0, '3b9e07d2c6a1']]) for (const s of D.SLOTS) {
    if ((c === 'tracked' || c === 'errand') && s.endsWith('leg')) continue;
    const p = D.parseLook(D.lookOf(c, i, s, q, g) + (q === 3 ? '.a2f6d8e-l0301f4' : '')); let o;
    try { o = s === 'head' ? H.buildHead(p) : s === 'torso' ? T.buildTorso(p) : s.endsWith('arm') ? L.buildArm(p, s[0] === 'l' ? -1 : 1) : L.buildLeg(p, s[0] === 'l' ? -1 : 1); } catch (e) { note(`${key} ${s} q${q}: ${e.message}`); continue; }
    const geos = o.S.build(); n++; let v = 0;
    for (const k in geos) for (const a of ['position', 'normal', 'uv', 'aCol', 'aFx', 'aPat', 'aPt']) { const A = geos[k].attributes[a].array; v += A.length; for (let j = 0; j < A.length; j++) if (!fin(A[j])) { note(`${key} ${s} q${q}: ${k} ${a} is not a number`); break; } }
    if (!v && q > 0) note(`${key} ${s} q${q}: nothing there`);
    if (q === 5) { const z = size[c] || (size[c] = { head: [], body: [], leg: [] }); if (s === 'head') z.head.push(o.h * px); if (s === 'torso') { const t = (o.chestH + o.waistH + o.hipsH + o.neckH) * px; if (c === 'errand') (out.tall = out.tall || {})[key] = +t.toFixed(3); z.body.push(c === 'errand' ? 0.6 : t); } if (s === 'l_leg') z.leg.push((o.A + o.B) * px); }
  }
}
out.n = n; out.size = size; done();
"""

FIGURES_JS = HEAD_JS + r"""
const P = await import(R + 'js/person.js'), M = await import(R + 'js/android/model.js'), LV = await import(R + 'js/android/held.js'), V3 = THREE.Vector3;
const app = (c, m, x = {}) => ({ android: 1, sex: 'f', age: 30, seed: 7 + m, head: D.lookOf(c, m, 'head', 5), body: D.bodyOf(c, m, 5), outfit: {}, dirt: 0.2, ...x });
const ok = (m) => { for (const k in m.j) { const r = m.j[k].rotation, p = m.j[k].position; if (![r.x, r.y, r.z, p.x, p.y, p.z].every(fin)) return k; } return null; };
const feet = (m) => { m.group.updateMatrixWorld(true); return ['ankleL', 'ankleR'].map((k) => new V3().setFromMatrixPosition(m.j[k].matrixWorld)); };
const run = (m, s, secs, each) => { for (let i = 0; i < secs * 30; i++) { m.update(1 / 30, { ad: { f: 'whole', c: 1, l: 'walk' }, yaw: 0, ...s }, { worldPos: new V3(), dist: 4 }); if (each) each(i / 30); } return m; };
const ANIMS = process.argv[3].split(',');
// ---- everything there is to do, every kind (and two made of others)
const kinds = [['nandroid', 0], ['fembot', 3], ['basic', 4], ['labor', 2], ['tracked', 0]].map(([c, m]) => [c, app(c, m)]);
for (const [i, k] of D.KEYS.errand.entries()) kinds.push(['the ' + k, app('errand', i)]);
kinds.push(['a maid with a labourer\'s arm', app('nandroid', 2, { body: D.lookOf('nandroid', 2, 'torso', 4) + '+' + D.lookOf('nandroid', 2, 'l_arm', 4) + '+' + D.lookOf('labor', 2, 'r_arm', 3) + '+' + D.lookOf('basic', 1, 'l_leg', 2) + '+' + D.lookOf('nandroid', 2, 'r_leg', 4) })]);
let tried = 0; const low = {};
for (const [name, a] of kinds) {
  const m = new P.HumanModel(a); if (!(m instanceof M.AndroidModel)) note(name + ' is not an android');
  for (const an of ANIMS) { run(m, { anim: an, expr: ['content', 0.5] }, 0.5); const k = ok(m); tried++; if (k) { note(`${name}, ${an}: ${k} is not a number`); break; } }
  for (const x of [{ speed: 1.3, mv: [1.3, 0], anim: 'walk' }, { speed: 3.6, mv: [3.6, 0], anim: 'run' }, { speed: 0.8, mv: [-0.8, 0], anim: 'walk' }, { speed: 0.9, mv: [0, 0.9], anim: 'walk' }, { crouch: true, speed: 0.6, mv: [0.6, 0], anim: 'walk' }, { sit: true }, { uncon: true, anim: 'unconscious' }, { dead: true }, { flinch: 1 }, { ad: { f: 'whole', c: 0.02, g: 0.9, l: 'walk' } }, { ad: { f: 'whole', c: 1, l: 'hop' }, speed: 0.7, mv: [0.7, 0], anim: 'walk' }, { ad: { f: 'whole', c: 1, l: 'crawl' }, speed: 0.4, mv: [0.4, 0], anim: 'walk' }]) { run(m, x, 0.7); const k = ok(m); tried++; if (k) note(`${name}, ${JSON.stringify(x)}: ${k} is not a number`); }
  run(m, { anim: 'idle' }, 1.5); if (name !== 'tracked' && !name.startsWith('the ')) low[name] = feet(m).map((v) => +v.y.toFixed(3)); m.dispose();
}
out.tried = tried; out.low = low;
// ---- her walk
{
  const v = 1.35, m = run(new P.HumanModel(app('nandroid', 4)), { anim: 'walk', speed: v, mv: [v, 0] }, 2), w = { slide: 0, side: 0, kick: 0, n: 0 }; let was = null, z = 0;
  run(m, { anim: 'walk', speed: v, mv: [v, 0] }, 2, () => { z -= v / 30; const f = feet(m), G = m.gait; [['L', 0], ['R', 1]].forEach(([s, i]) => { const down = G[s][2] < 0.7 && G[s][2] > 0.08; w.kick = Math.max(w.kick, -m.j['knee' + s].rotation.x); if (down) { w.side = Math.max(w.side, Math.abs(f[i].x)); if (was && was[i]) w.slide = Math.max(w.slide, Math.hypot(f[i].x - was[i][0], f[i].z + z - was[i][1])); w.n++; } if (!was) was = [null, null]; was[i] = down ? [f[i].x, f[i].z + z] : null; }); });
  out.walk = w; m.dispose();
}
// ---- the yard machines: a foot (a hand, a spike) that is down stays where it is while the body goes over it; and all of them hold together, whatever they are at
{
  out.small = {}; for (const [i, k] of D.KEYS.errand.entries()) {
    const v = 1.1, m = run(new P.HumanModel(app('errand', i)), { anim: 'walk', speed: v, mv: [v, 0], ad: { f: 'whole', c: 1, l: 'track' } }, 1.5), limbs = Object.keys(m.rig).filter((n) => /c$/.test(n) && m.rig[n].isObject3D && m.rig[n.slice(0, -1) + 'a'] && m.rig[n.slice(0, -1) + 'b']).map((n) => (m.rig[n.slice(0, -1) + 'd'] ? n.slice(0, -1) + 'd' : n)), L = {}, was = {}; let z = 0;
    for (const pass of [0, 1]) run(m, { anim: 'walk', speed: v, mv: [v, 0], ad: { f: 'whole', c: 1, l: 'track' } }, 2, () => { z -= v / 30; m.group.updateMatrixWorld(true); for (const n of limbs) { const w = L[n] || (L[n] = { slide: 0, n: 0, lo: 9, hi: -9 }), p = new V3().setFromMatrixPosition(m.rig[n].matrixWorld); w.lo = Math.min(w.lo, p.y); w.hi = Math.max(w.hi, p.y); const at = [p.x, p.y, p.z + z], b = was[n]; if (pass && b && b[1] < w.lo + 0.008 && at[1] < w.lo + 0.008) { w.slide = Math.max(w.slide, Math.hypot(at[0] - b[0], at[2] - b[2])); w.n++; } was[n] = at; } });
    // (the ones it stands on; the rest are arms)
    const F = Object.values(L).filter((w) => w.lo < 0.16), w = { legs: F.length, slide: Math.max(0, ...F.map((q) => q.slide)), n: Math.min(99, ...F.map((q) => q.n)), lo: Math.min(9, ...F.map((q) => q.lo)), lift: Math.min(9, ...F.map((q) => q.hi - q.lo)) };
    const sound = (when) => { for (const n in m.rig) { const o = m.rig[n]; if (typeof o === 'number' && !fin(o)) note(`${k}, ${when}: ${n} is not a number`); if (!o || !o.isObject3D) continue; const r = o.rotation, q = o.position; if (![r.x, r.y, r.z, q.x, q.y, q.z].every(fin)) note(`${k}, ${when}: its ${n} is not a number`); } }; sound('walking');
    for (const x of [{ anim: 'work', ad: { f: 'whole', c: 1, l: 'track', sp: { cl: 1, um: 1, ld: 1, dn: 1, rg: 1, n: 5 } } }, { anim: 'snatch' }, { anim: 'harvest' }, { anim: 'fit' }, { anim: 'bite' }, { anim: 'talk', talk: 1, expr: ['scared', 0.9] }, { flinch: 1, expr: ['angry', 1] }, { anim: 'idle', uncon: true }, { anim: 'idle' }]) { run(m, { ad: { f: 'whole', c: 1, l: 'track' }, ...x }, 0.7); sound(x.anim || 'hit'); }
    out.small[k] = w; m.dispose();
  }
}
// ---- her hair
{
  const i = D.KEYS.nandroid.indexOf('tabitha'), m = run(new P.HumanModel(app('nandroid', i)), { anim: 'idle' }, 1.5), h = m.hairs.find((q) => q.back && !q.on) || m.hairs.find((q) => !q.on); const at = h ? h.piv.rotation.x : 0; let back = 0;
  run(m, { anim: 'walk', speed: 1.4, mv: [1.4, 0] }, 1, () => { back = Math.min(back, h.piv.rotation.x); }); run(m, { anim: 'idle' }, 3); let near = 9; run(m, { anim: 'idle' }, 2, () => { near = Math.min(near, Math.abs(h.piv.rotation.x - at)); }); out.hair = { still: at, setting_off: back, stopped: at + near, n: m.hairs.length }; m.dispose();
}
// ---- a head by itself: how it lies, how it is kicked, how it is picked
{
  const m = new P.HumanModel(app('nandroid', 1, { body: null })), b = new THREE.Box3(), at = new V3(), hs = []; m.group.position.set(0, 0, 0);
  for (const r of [[0, 0], [1.57, 0], [0, 1.57], [-1.2, 0.6], [3.1, 0]]) { for (let i = 0; i < 60; i++) m.update(1 / 30, { anim: 'head', yaw: 0.4, ad: { f: 'head', c: 1, r } }, { worldPos: at }); m.group.updateMatrixWorld(true); b.setFromObject(m.meshes.head, true); hs.push(+b.min.y.toFixed(3)); if (ok(m)) note('a head, lying: not a number'); }
  for (let i = 0; i < 60; i++) { at.x += 0.1; m.group.position.copy(at); m.update(1 / 30, { anim: 'head', yaw: 0.4, ad: { f: 'head', c: 1, r: [0, 0], v: [3, 0, 0] } }, { worldPos: at }); } const q = m.root.quaternion; if (![q.x, q.y, q.z, q.w].every(fin)) note('a head, kicked: not a number');
  m.group.updateMatrixWorld(true); const o = new V3(at.x, 1.5, 3), aim = new V3(at.x, 0.2, 0).sub(o).normalize(), miss = new V3(at.x + 1.2, 0.2, 0).sub(o).normalize(); out.head = { lies: hs, hit: m.rayThing(o, aim, 6), miss: m.rayThing(o, miss, 6) };
  for (let i = 0; i < 30; i++) m.update(1 / 30, { anim: 'head', yaw: 0, look: [2, 1, -3], speech: 1, ad: { f: 'head', c: 1, m: 'head_lamp' } }, { worldPos: at }); if (ok(m)) note('a head, in a lamp: not a number'); m.dispose();
}
// ---- a limb let go of
{
  const f = LV.lying(D.lookOf('labor', 3, 'r_arm', 3), null, 'e77', null), floor = () => 0; let y = 1.4, vy = 0; const e = { last: { v: [1, 0, 0.5] }, dist: 3 }, p = [0, y, 0]; let air = 0;
  for (let i = 0; i < 90; i++) { vy -= 9.8 / 30; y = Math.max(0, y + vy / 30); p[1] = y; p[0] += y > 0 ? 1 / 30 : 0; e.last = y > 0 ? { v: [1, vy, 0.5] } : {}; f.lie(e, p, 1 / 30, floor); if (y > 0) air++; }
  const up = new V3(0, 0, 1).applyQuaternion(f.group.quaternion); out.fallen = { L: f.L, H: f.H, T: f.T, flat: Math.abs(up.y), over: f.group.position.y, air }; f.dispose();
}
// ---- in the hands
{
  const m = new P.HumanModel(app('nandroid', 4)), s = { anim: 'idle', hh: ['x', D.lookOf('basic', 4, 'head', 5), null] }; run(m, s, 1); const h = m._hl, mid = () => { m.group.updateMatrixWorld(true); const a = new V3().setFromMatrixPosition(m.j.gripL.matrixWorld), b = new V3().setFromMatrixPosition(m.j.gripR.matrixWorld), c = new V3().setFromMatrixPosition(h2().at.matrixWorld); return { apart: a.distanceTo(b), off: a.add(b).multiplyScalar(0.5).distanceTo(c) }; }, h2 = () => m._hl;
  out.hands = { head: !!(h && h.it && h.it.model), ...mid() }; run(m, { anim: 'walk', speed: 1.2, mv: [1.2, 0], held: 'book', ad: { f: 'whole', c: 1, l: 'walk', ar: ['book', 6] } }, 0.5); out.hands.books = m._hl && m._hl.key; run(m, { anim: 'idle' }, 0.2); out.hands.after = !!m._hl; m.dispose();
}
done();
"""

DRESS_JS = HEAD_JS + r"""
// (every point of her legs, as she moves: is there cloth between it and the middle of her?  Then it has come through the skirt)
const P = await import(R + 'js/person.js'), M = await import(R + 'js/android/model.js'), RG = await import(R + 'js/reg.js'), fs = await import('node:fs'), V3 = THREE.Vector3; void M;
RG.setReg({ clothes: JSON.parse(fs.readFileSync(process.argv[3])) }); const part = +process.argv[4], of = +process.argv[5]; out.worn = {}; let no = 0;
const NAN = ['maid', 'black', 'librarian', 'nurse', 'cafe', 'clerk', 'school', 'day'], ALL = Object.entries(RG.REG.clothes).filter(([, t]) => t.shape && ['dress', 'skirt'].includes(t.shape.kind)).map(([k]) => k);
const CASES = []; for (const k of ALL) { const u = NAN.includes((RG.REG.clothes[k].shape || {}).nan); for (const [c, i] of u ? [['nandroid', 0], ['nandroid', 4], ['nandroid', 11], ['fembot', 3]] : [['nandroid', 2], ['fembot', 7]]) CASES.push([k, c, i]); }
const STATES = { walk: { anim: 'walk', speed: 1.35, mv: [1.35, 0] }, run: { anim: 'run', speed: 3.6, mv: [3.6, 0] }, back: { anim: 'walk', speed: 0.8, mv: [-0.8, 0] }, side: { anim: 'walk', speed: 0.9, mv: [0, 0.9] }, curtsey: { anim: 'curtsey' }, kneel: { anim: 'kneel' }, stand: { anim: 'idle' } };
const at = (A, i, o) => o.fromArray(A, i * 3), a = new V3(), b = new V3(), c = new V3(), q = new V3(), I = new THREE.Matrix4(), X = new THREE.Matrix4();
// where a level line from (ox, oy, oz) along (dx, dz) meets the cloth nearest; Infinity: nowhere
const meets = (T, ox, oy, oz, dx, dz) => { let best = Infinity; for (let i = 0; i < T.length; i += 9) { const y0 = T[i + 1], y1 = T[i + 4], y2 = T[i + 7]; if (oy < Math.min(y0, y1, y2) || oy > Math.max(y0, y1, y2)) continue; const e1x = T[i + 3] - T[i], e1y = y1 - y0, e1z = T[i + 5] - T[i + 2], e2x = T[i + 6] - T[i], e2y = y2 - y0, e2z = T[i + 8] - T[i + 2], px = -dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y, det = e1x * px + e1y * py + e1z * pz; if (Math.abs(det) < 1e-9) continue; const tx = ox - T[i], ty = oy - y0, tz = oz - T[i + 2], u = (tx * px + ty * py + tz * pz) / det; if (u < -1e-6 || u > 1 + 1e-6) continue; const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, v = (dx * qx + dz * qz) / det; if (v < -1e-6 || u + v > 1 + 1e-6) continue; const t = (e2x * qx + e2y * qy + e2z * qz) / det; if (t > 1e-4 && t < best) best = t; } return best; };
if (part === 0) {
  const count = (m) => { let n = 0; m.group.traverse((o) => { if (o.isMesh && o.geometry.attributes.position) n += o.geometry.attributes.position.count; }); return n; }; out.none = {};
  for (const [c, i] of [['nandroid', 2], ['fembot', 5]]) { const mk = (o) => { const m = new P.HumanModel({ android: 1, sex: 'f', age: 30, seed: 7, head: D.lookOf(c, i, 'head', 5), body: D.bodyOf(c, i, 5), outfit: o, dirt: 0 }), n = count(m); m.dispose(); return n; }, bare = mk({}); for (const k in RG.REG.clothes) if (mk({ [RG.REG.clothes[k].slot]: { k: 'cloth:' + k, col: '#884444', col2: '#ddccaa', q: 1 } }) <= bare) (out.none[c] = out.none[c] || []).push(k); }
}
for (const [k, cl, mi] of CASES) {
  if (no++ % of !== part) continue; const m = new P.HumanModel({ android: 1, sex: 'f', age: 30, seed: 7 + mi, head: D.lookOf(cl, mi, 'head', 5), body: D.bodyOf(cl, mi, 5), outfit: { outer_top: { k: 'clothing:' + k, col: '#334455', q: 5 }, ...((RG.REG.clothes[k].shape || {}).kind === 'skirt' ? { outer_top: null, outer_bottom: { k: 'clothing:' + k, col: '#334455', q: 5 } } : {}) }, dirt: 0 }), w = {};
  if (!(m.skirts || []).length) { m.dispose(); continue; }
  // her legs, as they are drawn
  const L = []; for (const n of ['hipL', 'hipR']) m.j[n].traverse((o) => { if (o.isMesh && o.geometry.attributes.position && !m.skirts.some((s) => s.mesh === o)) L.push(o); });
  for (const st in STATES) {
    let worst = 0, n = 0, all = 0; for (let f = 0; f < 80; f++) {
      m.update(1 / 30, { ad: { f: 'whole', c: 1, l: 'walk' }, yaw: st === 'walk' && f > 50 ? (f - 50) * 0.06 : 0, expr: ['content', 0.4], ...STATES[st] }, { worldPos: new V3(), dist: 4 }); if (f < 26 || f % 5) continue;
      m.group.updateMatrixWorld(true); I.copy(m.j.hips.matrixWorld).invert(); const sk = m.skirts[0], g = sk.grids[0], T = [], W = g.nu + 1; let hem = -Infinity; for (let j = 0; j < g.nv; j++) for (let i = 0; i < g.nu; i++) { const A = g.pt[j * W + i], B = g.pt[j * W + i + 1], C = g.pt[(j + 1) * W + i], E = g.pt[(j + 1) * W + i + 1]; T.push(...A, ...B, ...C, ...B, ...E, ...C); } for (let i = 0; i <= g.nu; i++) hem = Math.max(hem, g.pt[g.nv * W + i][1]);
      for (const o of L) { X.multiplyMatrices(I, o.matrixWorld); const Q = o.geometry.attributes.position, step = Math.max(1, Math.floor(Q.count / 160)); for (let i = 0; i < Q.count; i += step) { q.fromBufferAttribute(Q, i).applyMatrix4(X); if (q.y < hem + 0.1 || q.y > -1.2) continue; all++; const r = Math.hypot(q.x, q.z); if (r < 0.4) continue; const d = meets(T, q.x, q.y, q.z, -q.x / r, -q.z / r); if (d < r && meets(T, q.x, q.y, q.z, q.x / r, q.z / r) === Infinity) { if (d > 0.06) { n++; worst = Math.max(worst, d); } } } }
    }
    w[st] = [n, all, +worst.toFixed(2)];
  }
  out.worn[`${k} ${cl} ${mi}`] = w; m.dispose();
}
done();
"""

MACHINES_JS = HEAD_JS + r"""
const MA = await import(R + 'js/android/machines.js'), part = (c, m, s, q = 3) => D.lookOf(c, m, s, q), tri = (g) => (g ? g.index.count / 3 : 0);
out.kinds = {};
for (const k of MA.KINDS) for (const seed of [1, 6, 11]) for (const occ of [false, true]) {
  const arms = Array.from({ length: 12 }, (_, i) => part(D.CLASSES[i % 4], i, i % 2 ? 'l_arm' : 'r_arm', 1 + i % 5)), items = !occ ? [] : k === 'limb_bin' || k === 'limb_heap' ? arms : k === 'body_stand' ? [part('fembot', 3, 'torso') + '+' + part('fembot', 3, 'l_leg')] : [];
  let b; try { b = MA.build(k, { seed, occ, items, model: 'ROSEMARY' }); } catch (e) { note(`${k}: ${e.stack.split('\n').slice(0, 2).join(' ')}`); continue; }
  let t = 0; for (const g of [...Object.values(b.geos), ...b.moves.map((m) => m.geo)]) { if (!g) continue; t += tri(g); for (const a of ['position', 'normal', 'aCol']) if (!g.attributes[a].array.every(fin)) { note(`${k}: ${a} is not a number`); break; } }
  const q = out.kinds[k] || (out.kinds[k] = { empty: 0, full: 0, parts: 0, box: null }); q[occ ? 'full' : 'empty'] = Math.max(q[occ ? 'full' : 'empty'], t); q.parts = Math.max(q.parts, tri(b.geos.parts)); const bb = b.geos.base.boundingBox; q.box = [bb.min.x, bb.min.y, bb.min.z, bb.max.x, bb.max.y, bb.max.z].map((v) => +v.toFixed(1));
  const s = MA.stand(k, { built: b, seed }); for (let i = 0; i < 20; i++) { s.step(0.1, { light: 0.8, torch: 0.2, on: 1 }); if (i === 3) s.work(); } s.dispose(); MA.free(b);
}
done();
"""


def node(js, *args):
    d = tempfile.mkdtemp(prefix="sentient-andr-js-")
    p = os.path.join(d, "run.mjs")
    with open(p, "w", encoding="utf-8") as f:
        f.write(js)
    return d, subprocess.Popen(["node", p, os.path.join(ROOT, "web"), *map(str, args)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def result(run, what):
    d, pr = run
    try:
        so, se = pr.communicate(timeout=170)
    except subprocess.TimeoutExpired:
        pr.kill()
        so, se = pr.communicate()
        check(False, "%s: took too long" % what)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    line = next((x for x in so.splitlines() if x.startswith("@@")), None)
    if line is None:
        check(False, "%s ran:\n%s" % (what, (so + se)[-1800:]))
        return None
    r = json.loads(line[2:])
    check(not r["bad"], "%s: nothing amiss" % what + (": %s" % r["bad"][:4] if r["bad"] else ""))
    return r


def main():
    t0 = time.time()
    if not shutil.which("node"):
        print("Node.js is not here: skipped")
        return
    from sentient.androids.person import SIZE
    anims = ("idle,walk,run,sweep,dust,read,curtsey,charge,fit,beg,carry,wipe,stamp,water,stoke,make_bed,reach,reach_up,offer,point,fret,jump,work,write,type,serve,nod,look_around,look_down,lecture,"
             "knead,farm,build,wash,pickup,kneel,dance,wave,cower,cry,rage,fight_stance,sleep,eat,drink,no_such_thing")
    # (each its own process: side by side)
    ps = [node(PARTS_JS, i, 3) for i in range(3)]
    fg = node(FIGURES_JS, anims)
    rs = [result(p, "parts, share %d" % (i + 1)) for i, p in enumerate(ps)]
    f = result(fg, "figures")
    mc = result(node(MACHINES_JS), "machines")
    from sentient.items import clothing as CL
    cf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump(CL.client_templates(), cf)
    cf.close()
    ds = [result(p, "dresses, share %d" % (i + 1)) for i, p in enumerate([node(DRESS_JS, cf.name, i, 3) for i in range(3)])]
    os.unlink(cf.name)
    # (and there is nothing in the shops that a nandroid or a fembot can put on and nobody can see)
    no = {k: v for r in ds if r for k, v in (r.get("none") or {}).items()}
    check(all(ds) and not no, "each of %d garments is to be seen on a nandroid and on a fembot%s" % (len(CL.CLOTHES), ": not %s" % no if no else ""))
    if all(ds):
        W = {k: v for r in ds for k, v in r["worn"].items()}
        for st in ("stand", "walk", "run", "back", "side"):
            thr, al = sum(w[st][0] for w in W.values()), sum(w[st][1] for w in W.values())
            deep, who = max((w[st][2], k) for k, w in W.items())
            check(len(W) > 50 and al > 50000 and thr < al * 0.004 and deep < 0.7, "%s, no leg comes through a skirt: %d of %d points, %.2f at the most (%s), in %d outfits" % (st, thr, al, deep, who, len(W)))
    if all(rs):
        n = sum(r["n"] for r in rs)
        check(n == (4 * 6 + 2 * 4) * 20 * 4, "%d parts of a hundred and twenty models, pristine, worn, wrecked and broken" % n)
        from sentient.androids.catalog import CHASSIS
        tall = {k: v for r in rs for k, v in (r.get("tall") or {}).items()}
        odd = {k: (v, CHASSIS[k][0]) for k, v in tall.items() if abs(v - CHASSIS[k][0]) > 0.06}
        check(len(tall) == 20 and not odd, "the twenty yard machines are as tall as the server thinks" + (": not %s" % odd if odd else ""))
        for c, want in SIZE.items():
            for k, w in zip(("head", "body", "leg"), want):
                v = [x for r in rs for x in r["size"].get(c, {}).get(k, ())]
                m = sum(v) / len(v) if v else 0.0
                check(abs(m - w) < 0.03, "%s: a %s is %.2f m, and the server thinks %.2f" % (c, k, m, w))
    if f:
        check(f["tried"] > 300, "%d things done by six kinds of unit" % f["tried"])
        w = {k: v for k, v in f["small"].items() if v["legs"]}
        bad = {k: v for k, v in w.items() if (v["slide"] > 0.018 or v["n"] < 2 or v["lo"] < -0.02 or v["lift"] < 0.03)}
        check(len(f["small"]) == 20 and len(w) >= 7 and not bad, "%d of the yard machines go on legs, and what is down stays where it is put" % len(w) + (": not %s" % bad if bad else ": %s" % {k: v["legs"] for k, v in w.items()}))
        check(all(-0.02 <= y < 0.2 for v in f["low"].values() for y in v), "standing, their ankles are over the floor: %s" % f["low"])
        w = f["walk"]
        check(w["slide"] < 0.035 and w["n"] > 20, "a foot she has put down stays there (moves %.1f cm at most)" % (w["slide"] * 100))
        check(w["side"] < 0.075, "her feet come down near one line (%.1f cm from it)" % (w["side"] * 100))
        check(1.0 < w["kick"] < 2.2, "and a heel is thrown up behind (the knee to %d degrees)" % (w["kick"] * 57.3))
        h = f["hair"]
        check(h["setting_off"] < h["still"] - 0.25 and abs(h["stopped"] - h["still"]) < 0.08, "her hair goes back as she sets off (%.2f), and hangs again (%.2f)" % (h["setting_off"], h["stopped"]))
        d = f["head"]
        check(all(-0.09 < y < 0.05 for y in d["lies"]), "a head lies on the ground whichever way up: %s" % d["lies"])
        check(d["hit"] is not None and d["miss"] is None, "and is picked where it is, and not beside it")
        k = f["fallen"]
        check(k["air"] > 5 and k["flat"] > 0.97 and k["over"] < k["T"], "a limb let go of lies flat on its side (%.2f m long, %.2f up)" % (k["L"], k["over"]))
        q = f["hands"]
        check(q["head"] and q["off"] < 0.3 and 0.1 < q["apart"] < 0.8, "a head is held between two hands, %.2f m apart" % q["apart"])
        check(str(q["books"]).startswith("book*6") and not q["after"], "an armful is an armful until it is put down")
    if mc:
        K = mc["kinds"]
        check(len(K) >= 76 and all(v["full"] > 60 for v in K.values()), "%d machines, bins and stations: %s" % (len(K), {k: v["full"] for k, v in K.items() if v["full"] <= 60}))
        check(all(K[k]["parts"] > 500 for k in ("limb_bin", "limb_heap", "body_stand")), "what is in a bin is seen in it")
        big = [k for k, v in K.items() if v["box"][0] < -14 or v["box"][3] > 14 or v["box"][2] < -12.6 or v["box"][5] > 10.6 or v["box"][1] < (-4.5 if k == "head_trophy" else -0.8)]
        check(not big, "none of them stands far out of its block" + (": %s" % {k: K[k]["box"] for k in big} if big else ""))
        check(max(v["full"] for v in K.values()) < 45000, "the heaviest is %d triangles" % max(v["full"] for v in K.values()))
    print("%s (%.0f s)" % ("ALL PASSED" if not FAILS else "%d FAILED: %s" % (len(FAILS), "; ".join(x[:120] for x in FAILS)), time.time() - t0))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
