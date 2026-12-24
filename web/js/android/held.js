// Heads and limbs in somebody's hands, on the ground, and in yours.
//
//   lying(look, body, id)    a part nobody has hold of: it turns over in the air, knocks on the ground, and lies there on its side as
//                            weapons do (weapons/lying.js: the same fall)
//   HumanModel.hands         what an android or a person carries before them: a head between two palms, looking where they go; a body
//                            across the arms; a limb by its middle; an armful of books, plates, linen (person.js calls it)
//   inHand(item, seen)       what you carry yourself: a head turned to you, that blinks, looks at you and moves its mouth when it speaks
import * as THREE from 'three';
import { HumanModel } from '../person.js';
import { Lying } from '../weapons/lying.js';
import { makeItemMesh } from '../itemmesh.js';
import { androidMaterial } from './mat.js';
import { loose } from './model.js';
import { KIND, PAT, Kit, fin, seeded, strSeed, LOOK_PX, clamp } from './kit.js';

// what a thing in a pack looks like: a part's own look - or, empty yet, what a head goes into that one carries (rigs.js)
export const lookOf = (it) => (it && (it.look || (it.k && it.k.startsWith('rig_') ? 'rig:' + it.k.slice(4) : null))) || null;
const slotOf = (look) => String(look || '').split('+')[0].split('.')[2];
let seen = () => null;                                   // (id) -> the newest snapshot of somebody, or null: index.js sets it
export function setSeen(fn) { seen = fn || (() => null); }

// ------------------------------------------------------------------------------------------------- on the ground
const LIMB = new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 0, -1), new THREE.Vector3(-1, 0, 0), new THREE.Vector3(0, 1, 0)), BODY = new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 0, -1));
export class Fallen {
  constructor(look, body, seed, arsenal) {
    // (its length along x, the way it bends along y: so it lies flat on the side it would lie on)
    const it = this.it = loose(look, body || null, { bend: 0.45 }), inner = new THREE.Group(); inner.applyMatrix4(slotOf(look) === 't' ? BODY : LIMB); inner.add(it.group);
    this.group = new THREE.Group(); const hold = new THREE.Group(); hold.add(inner); this.group.add(hold); hold.updateMatrixWorld(true);
    const b = new THREE.Box3().setFromObject(hold, true), c = b.getCenter(new THREE.Vector3()), z = b.getSize(new THREE.Vector3()); hold.position.copy(c).multiplyScalar(-1);
    this.L = z.x; this.H = z.y; this.T = z.z * 0.86; this.spec = { a: 'part', r: 0, id: null }; this.arsenal = arsenal; this.seed = seed; this.down = -1; this.air = false; this.met = false; this.rest = null; this.fell = 0;
    this.ax = new THREE.Vector3(0, 0, 1); this.rate = 0; this.wait = 1e9; this.flat = new THREE.Quaternion(); this.q = new THREE.Quaternion(); this.off = [0, 0];
  }
  setLight(f, t = 0) { const u = this.it.mat.userData; u.uLight.value = f; u.uTorch.value = t; }
  update() {}
  dispose() { this.it.dispose(); }
}
for (const k of ['from', '_spin', '_low', '_rest', '_beside', 'lie']) Fallen.prototype[k] = Lying.prototype[k];
export function lying(look, body, id, arsenal) { let h = 7; for (const c of String(id || '')) h = (h * 31 + c.charCodeAt(0)) % 997; return new Fallen(look, body, h / 9.7, arsenal); }

// ------------------------------------------------------------------------------------------------- an armful
const BOOK = ['#7a2f34', '#2f4f6e', '#3f6a4a', '#8a6a2a', '#5a3f6e', '#a85a34', '#2a2f3a', '#6e7a80'];
export function armful(k, n) {
  const K = new Kit({ seed: 5, wear: 0.05 }), r = seeded(strSeed(k) + n * 7), P = (h, o) => fin(h, { k: KIND.paint, gloss: 0.3, ...o }), C = (h, o) => fin(h, { k: KIND.cloth, gloss: 0.1, ...o }), g = new THREE.Group(), mat = androidMaterial(), extra = [];
  let y = 0; const m = clamp(n, 1, 8);
  if (/book|tome|lore|paper|letter|scroll|map|newspaper/.test(k)) for (let i = 0; i < m; i++) { const w = 4.2 + r() * 1.2, d = 3.2 + r() * 0.8, h = 0.55 + r() * 0.55, a = (r() - 0.5) * 0.4, c = C(BOOK[Math.floor(r() * BOOK.length)], { pat: [PAT.leather, 0, 0, 0] }); K.push(0, y + h / 2, 0, 0, a, 0); K.box(0, 0, 0, w, h, d, c, { ch: 0.05 }); K.box(-0.12, 0, 0.1, w, h * 0.72, d, C('#efe6d0', { pat: [PAT.rib, 0.25, 0.25, 0] }), { ch: 0 }); K.box(w / 2 - 0.3, 0, 0, 0.62, h * 1.02, d * 1.01, c, { ch: 0.05 }); K.pop(); y += h; }
  else if (/plate|bowl|dish/.test(k)) for (let i = 0; i < m; i++) { K.push((r() - 0.5) * 0.3, y, (r() - 0.5) * 0.3); K.lathe([[0.5, 2.2], [0.12, 1.4], [0, 1.0]], fin('#ece8de', { k: KIND.porc, gloss: 0.7 }), { cap: true }); K.pop(); y += 0.34; }
  else if (/cloth|linen|towel|sheet|blanket|wool|shirt|dress/.test(k)) for (let i = 0; i < Math.min(m, 5); i++) { K.box(0, y + 0.45, 0, 5 - r() * 0.4, 0.9, 3.6, C(['#ece6d8', '#c8d2dc', '#dcc4c4', '#d8d0b0'][i % 4], { pat: [PAT.weave, 0, 0, 0] }), { ch: 0.24, r: [0, (r() - 0.5) * 0.12, 0] }); y += 0.92; }
  else {
    // (whatever it is: on a tray, a few of it standing on it)
    K.box(0, 0.2, 0, 7, 0.3, 4.6, fin('#8a5f38', { k: KIND.wood, gloss: 0.3, pat: [PAT.grain, 0, 0, 0] }), { ch: 0.08 }); for (const s of [-1, 1]) { K.box(s * 3.4, 0.5, 0, 0.25, 0.6, 4.6, fin('#7a5230', { k: KIND.wood })); K.box(0, 0.5, s * 2.2, 7, 0.6, 0.25, fin('#7a5230', { k: KIND.wood })); }
    for (let i = 0; i < Math.min(m, 4); i++) { const q = makeItemMesh({ k, n: 1 }, 0.2); q.scale.setScalar(1 / LOOK_PX); q.position.set((i % 2 ? 1 : -1) * (m > 1 ? 1.5 : 0), 2.2, m > 2 ? (i < 2 ? -0.9 : 0.9) : 0); q.rotation.y = 0.5 + i; g.add(q); extra.push(q); } y = 1;
  }
  const geo = K.build(); g.add(new THREE.Mesh(geo, mat)); g.scale.setScalar(LOOK_PX);
  return { group: g, mat, h: y * LOOK_PX, update() {}, dispose() { geo.dispose(); mat.dispose(); for (const q of extra) { if (q.userData.free) q.userData.free(); else q.traverse((o) => { if (o.geometry) o.geometry.dispose(); }); } } };
}

// ------------------------------------------------------------------------------------------------- in somebody's hands
// what they have there: a key, how it is held ('two' before them, 'side' by the middle), and what makes it
function burden(s) {
  if (s.dead || s.uncon || s.hw || s.disp || s.hold || s.sleep) return null;
  if (Array.isArray(s.hh) && s.hh[1]) { const l = slotOf(s.hh[1]); return { key: s.hh[1] + '|' + (s.hh[2] || ''), how: l === 'h' || l === 't' ? 'two' : 'side', head: l === 'h' ? s.hh[0] : null, make: () => loose(s.hh[1], s.hh[2] || null, { on: 1, bend: 0.4 }), slot: l }; }
  const a = s.ad && s.ad.ar; if (Array.isArray(a)) return { key: a[0] + '*' + a[1], how: 'two', slot: 'pile', make: () => armful(a[0], a[1]) };
  return null;
}
// the arms for it (person.js: its pose targets, before they are applied)
HumanModel.armsFor = (p, s) => {
  const b = burden(s); if (!b) return;
  if (b.how === 'side') { p.shRX = 0.1; p.shRZ = 0.2; p.elR = 0.34; return; }
  p.shLX = 0.72; p.shRX = 0.72; p.shLY = -0.34; p.shRY = 0.34; p.shLZ = -0.02; p.shRZ = 0.02; p.elL = 1.12; p.elR = 1.12; p.chestX = (p.chestX || 0) - 0.05;
};
const A = new THREE.Vector3(), B = new THREE.Vector3(), F = new THREE.Vector3();
HumanModel.hands = (m, s, dt) => {
  const h = m._hl; if (!h && !s.hh && !(s.ad && s.ad.ar)) return false;
  const b = burden(s);
  if (h && (!b || b.key !== h.key)) { if (h.it) { h.it.dispose(); if (h.at.parent) h.at.parent.remove(h.at); } m._hl = null; }
  if (!b) return false;
  if (!m._hl) { let it = null; try { it = b.make(); } catch (e) { console.error('in their hands:', e); } const at = new THREE.Object3D(); m._hl = { key: b.key, it, at }; if (it) { at.add(it.group); m.j.chest.add(at); at.scale.setScalar(1 / m.s); if (b.slot === 'h') it.group.rotation.x = 0.12; else if (b.slot === 't') { it.group.rotation.set(0, 0, Math.PI / 2 - 0.12); it.group.position.set(0.24, 0.1, 0); } else if (b.how === 'side') it.group.rotation.x = -Math.PI / 2 + 0.16; } }
  const { it, at } = m._hl; if (!it) return true;
  // (wherever the hands have got to: between them, or in the right one)
  const L = m.j.gripL, R = m.j.gripR, wo = !m.arm || m.arm.R, w1 = !m.arm || m.arm.L, two = b.how === 'two' && wo && w1; R.updateWorldMatrix(true, false); A.setFromMatrixPosition(R.matrixWorld); if (two || !wo) { L.updateWorldMatrix(true, false); B.setFromMatrixPosition(L.matrixWorld); if (two) A.add(B).multiplyScalar(0.5); else A.copy(B); }
  m.j.chest.worldToLocal(A); if (b.how === 'two') { const D = m.B.chestD * 0.5 + (b.slot === 'h' ? 4.2 : 3); A.z = Math.min(A.z, -D); A.y -= b.slot === 'h' ? 1.2 : 0.4; } else { F.set(0, it.mid || 0, 0).applyEuler(it.group.rotation).multiplyScalar(1 / m.s); A.sub(F); } at.position.copy(A);
  const u = it.mat.userData; u.uLight.value = m.lightF ?? 1; u.uTorch.value = m.torchF || 0;
  if (b.head && it.model) { const q = seen(b.head) || {}; it.model.setLight(m.lightF ?? 1, m.torchF || 0); it.update(dt, { expr: q.expr || ['neutral', 0], speech: q.speech ? 1 : 0, uncon: !!(q.uncon || q.ad && q.ad.dk), yaw: 0, ad: { ...(q.ad || {}), f: 'head', m: 'android_rack' } }); }
  return true;
};

// ------------------------------------------------------------------------------------------------- in yours
// {group, step(dt, light), dispose}: put on the hand of the first-person arm (player.js); a head by its neck on the palm, looking at you
export function inHand(it, talking) {
  const look = lookOf(it), l = slotOf(look), head = l === 'h', o = loose(look, it.body || null, { on: 1, bend: 0.35, rig: it.rig || null, cube: it.cube || null, seed: it.cube ? strSeed(it.aid || 'x') % 9973 : 0 }); if (!o) return null;
  const g = new THREE.Group(), k = head ? 0.47 : l === 't' ? 0.42 : 0.62, sz = Math.max(0.3, o.size[1]); g.add(o.group); g.scale.setScalar(k);
  const rg = o.rig || o.model && o.model.rg && o.model.rg.d;
  if (rg) { const h = rg.hold; g.scale.setScalar(h.k); g.position.set(...h.at); g.rotation.set(...h.turn); }
  else if (it.cube) { g.scale.setScalar(Math.min(0.5, 0.26 / o.size[0])); g.position.set(-0.06, 0.0, -0.06); g.rotation.set(-0.08, Math.PI - 0.42, 0.02); }      // (a cube, on the palm of it, its one side to you)
  else if (head) { g.position.set(-0.005, -0.012, 0.085); g.rotation.set(-0.1, Math.PI - 0.32, 0.03); }
  else if (l === 't') { o.group.position.y = -o.mid; g.position.set(-0.08, 0.1 + sz * 0.2, -0.16); g.rotation.set(0.1, Math.PI - 0.7, 0.16); }
  else { o.group.position.y = -o.mid * 1.5; g.rotation.set(Math.PI - 0.5, 0.3, 0.12); g.position.set(0, 0.07, -0.05); }
  let t = 0; const at = new THREE.Vector3();
  return { group: g, step(dt, light) {
    t += dt; const u = o.mat.userData; u.uLight.value = light; if (!o.model) { if (o.rig) o.update(dt, { worn: 1 }); return; } o.model.setLight(light, 0);
    const q = (it.aid && seen(it.aid)) || {}; g.updateWorldMatrix(true, false); at.setFromMatrixPosition(g.matrixWorld);
    if (rg && rg.key === 'kite') { const up = !!((q.ad && q.ad.rs || it.rs || {}).up); o.model.j.chest.visible = !up; }      // (it is up there: only the reel is in the hand - worn.js Aloft)
    // (the frame of this little scene: the eye is its origin, so that is where they look - or away, when they'd rather)
    const e = q.expr || ['neutral', 0], shy = e[0] === 'scared' || e[0] === 'sad' ? Math.sin(t * 0.7) > 0.3 : Math.sin(t * 0.31) > 0.93, yaw = Math.atan2(g.matrixWorld.elements[8], g.matrixWorld.elements[10]);
    o.update(dt, { expr: e, speech: q.speech || talking && talking(it.aid) ? 1 : 0, uncon: !!(it.dark || q.uncon || q.ad && q.ad.dk), yaw, look: shy ? [at.x - 1, at.y - 0.6, at.z + 0.4] : [0, 0.02, 0.2], ad: { ...(q.ad || { c: 1 }), f: it.body ? 'bust' : 'head', m: rg ? undefined : 'android_rack', car: 1, rs: q.ad && q.ad.rs || it.rs || {} } }, { worldPos: at });
  }, dispose() { o.dispose(); if (g.parent) g.parent.remove(g); } };
}
