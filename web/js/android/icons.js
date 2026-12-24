// The picture of a part, as it is: this arm, this worn, in these colours (and a head with whoever is in it looking out).  Used
// wherever a thing has an icon - a slot, the hotbar, a drag, a shop's shelf - through sprites.js setLookIcons.
import * as THREE from 'three';
import { loose } from './model.js';
import { androidMaterial } from './mat.js';
import { still } from '../portrait.js';
import { setLookIcons, setBlockPictures } from '../sprites.js';
import { stand, KINDS } from './machines.js';
import { Device, DEV } from './dev/index.js';

const done = new Map();
const HOLD = { torso: [2.72, 0.12, 0], head: [2.62, 0.1, 0], l_arm: [2.5, 0.05, 0.62], r_arm: [3.7, 0.05, -0.62], l_leg: [2.4, 0.05, 0.5], r_leg: [3.8, 0.05, -0.5] };      // how each is held up to be looked at
const SLOT = { h: 'head', t: 'torso', la: 'l_arm', ra: 'r_arm', ll: 'l_leg', rl: 'r_leg' };

// a picture's figure is gone as soon as it is taken - and with the last thing painted in a shader goes the shader, to be made anew
// for the next: one speck of it is kept, so there is always one
let speck = null;
export function warm() {
  if (speck) return; const g = new THREE.Group(), m = new THREE.Mesh(new THREE.BufferGeometry(), androidMaterial()); speck = m;
  const at = (n, k) => m.geometry.setAttribute(n, new THREE.BufferAttribute(new Float32Array(3 * k), k));
  at('position', 3); at('normal', 3); at('uv', 2); at('aCol', 3); at('aFx', 4); at('aPat', 4); at('aPt', 4); m.frustumCulled = false;
  g.add(m); still(g, { w: 8, h: 8, span: 1 });
}

// Pictures by the dozen (a shop's shelf): a canvas at once, and what is on it when its turn comes - a few to a frame, so nothing stops.
const jobs = []; let going = false;
function pump() {
  const t = performance.now();
  while (jobs.length && performance.now() - t < 14) { const j = jobs.shift(); if (!j.c.isConnected && ++j.miss < 40) { jobs.push(j); break; } if (!j.c.isConnected) continue; try { const s = j.make(); if (s) j.c.getContext('2d').drawImage(s, 0, 0, j.c.width, j.c.height); } catch (e) { console.error('picture:', e); } j.c.classList.remove('wait'); }
  if (jobs.length) requestAnimationFrame(pump); else going = false;
}
export function later(w, h, make, cls = '') { const c = document.createElement('canvas'); c.width = w; c.height = h; c.className = (cls ? cls + ' ' : '') + 'wait'; jobs.push({ c, make, miss: 0 }); if (!going) { going = true; requestAnimationFrame(pump); } return c; }
export const partLater = (look, body, px = 96, on = true, cls = '') => later(px, px, () => partCanvas(look, body, px, on), cls);

// ... and what one carries, with somebody in it or not yet (rigs.js)
export function rigCanvas(rig, look, on = true, px = 96) {
  const key = 'rig|' + rig + '|' + (look || '') + (on ? '' : '|off'); let c = done.get(key); if (c) return c;
  warm(); const it = look ? loose(look, null, { on, rig, state: { ad: { f: 'head', car: 1, c: on ? 1 : 0 }, uncon: !on } }) : loose('rig:' + rig); if (!it) return null;
  it.group.updateMatrixWorld(true); c = still(it.group, { w: px, h: px, fit: 0.95, yaw: rig === 'frame' ? 0.62 : Math.PI - 0.5, pitch: 0.2 }); it.dispose(); done.set(key, c); return c;
}

export function partCanvas(look, body, px = 96, on = true, cube = null, seed = 0) {
  const key = look + '|' + (body || '') + '|' + px + (on ? '' : '|off') + (cube ? '|c' + seed + (cube.of || []).join('~') : ''); let c = done.get(key); if (c) return c;
  warm(); const it = loose(look, body, { on, cube, seed }); if (!it) return null;
  const [yaw, pitch, roll] = HOLD[SLOT[look.split('.')[2]]] || HOLD.torso;
  it.group.updateMatrixWorld(true);
  c = still(it.group, { w: px, h: px, fit: 0.93, yaw, pitch, roll });
  it.dispose();
  if (done.size > 260) done.delete(done.keys().next().value);
  done.set(key, c); return c;
}

setLookIcons((inst) => (inst.look && !inst.rig ? partCanvas(inst.look, inst.body || null, 96, !inst.dark, inst.cube || null, inst.cube ? strSeed(inst.aid || 'x') % 9973 : 0) : rigCanvas(inst.rig || inst.k.slice(4), inst.look || null, !inst.dark)));

// the machines, the bins, the pods as things in a pack (blocks that are drawn by fixtures.js have no cube to show)
const SHOWN = { limb_bin: ['n.3.la.3.777777700000', 'b.4.ra.3.777777700000', 'f.7.la.2.777777700000', 'l.2.ra.3.777777700000'], limb_heap: ['b.9.ll.2.777777700000', 'n.6.ra.2.777777700000', 'f.2.rl.1.777777700000'], body_stand: ['n.2.t.4.777777700000+n.2.la.4.777777700000'] };
setBlockPictures((name) => {
  if (DEV[name]) { warm(); const D = new Device(name, { seed: 3, raw: true }); for (let i = 0; i < 6; i++) { D.step(0.1, { light: 1, torch: 0, on: 1, level: 0.5, d: 3 }); } for (const f of D.fxs) if (!f.isMesh || !f.material.isMeshBasicMaterial) D.group.remove(f); D.group.updateMatrixWorld(true); const low = []; D.R.in.traverse((q) => { if (q.isMesh && q.matrixWorld.elements[13] < -0.2) low.push(q); }); for (const q of low) q.removeFromParent(); const c = still(D.group, { w: 96, h: 96, fit: 0.95, yaw: Math.PI - 0.62, pitch: 0.3 }); D.dispose(); return c; }
  if (!KINDS.includes(name)) return null; warm(); const m = stand(name, { seed: 3, items: SHOWN[name] || [], wear: 0.05 }); if (!m) return null; m.step(0.01, { light: 1 });
  const c = still(m.group, { w: 96, h: 96, fit: 0.95, yaw: Math.PI - 0.62, pitch: 0.42 }); m.dispose(); return c;
});
