// A machine as a thing one carries: itself, small - in the hand, in somebody else's, on the ground (itemmesh.js) - and standing for its picture in the pack (icons.js).
// Nothing of it moves and it is one shape, made once for as many as there are of it.
//   posed(name)          as it stands with nobody in it: {group, pitch, free()}
//   piece(name, size)    a mesh of it, so large at its largest: .userData.light(how bright, how much of that is lamps), .userData.free()
import * as THREE from 'three';
import { androidMaterial } from './mat.js';
import { stand, KINDS } from './machines.js';
import { Device, DEV } from './dev/index.js';
import { setPieces } from '../itemmesh.js';

// what a bin and a stand have in them when one looks at a picture of one
const SHOWN = { limb_bin: ['n.3.la.3.777777700000', 'b.4.ra.3.777777700000', 'f.7.la.2.777777700000', 'l.2.ra.3.777777700000'], limb_heap: ['b.9.ll.2.777777700000', 'n.6.ra.2.777777700000', 'f.2.rl.1.777777700000'], body_stand: ['n.2.t.4.777777700000+n.2.la.4.777777700000'] };
export const known = (name) => !!DEV[name] || KINDS.includes(name);
export function posed(name) {
  if (DEV[name]) {
    const D = new Device(name, { seed: 3, raw: true }); for (let i = 0; i < 6; i++) D.step(0.1, { light: 1, torch: 0, on: 1, level: 0.5, d: 3 }); for (const f of D.fxs) if (!f.isMesh || !f.material.isMeshBasicMaterial) D.group.remove(f);
    // (what has been put away under the floor is not there)
    D.group.updateMatrixWorld(true); const low = []; D.R.in.traverse((q) => { if (q.isMesh && q.matrixWorld.elements[13] < -0.2) low.push(q); }); for (const q of low) q.removeFromParent(); return { group: D.group, pitch: 0.3, free: () => D.dispose() };
  }
  if (!KINDS.includes(name)) return null; const m = stand(name, { seed: 3, items: SHOWN[name] || [], wear: 0.05 }); if (!m) return null; m.step(0.01, { light: 1 }); return { group: m.group, pitch: 0.42, free: () => m.dispose() };
}

const COLS = [['position', 3], ['normal', 3], ['uv', 2], ['aCol', 3], ['aFx', 4], ['aPat', 4], ['aPt', 4]], KEEP = 12, FINE = 0.1, made = new Map();
function shape(name) {
  if (!known(name)) return null; let s = made.get(name); if (s) { made.delete(name); made.set(name, s); return s; } const p = posed(name); if (!p) return null; p.group.updateMatrixWorld(true);
  const out = COLS.map(() => []), idx = [], box = new THREE.Box3(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), N = new THREE.Matrix3(), M = new THREE.Matrix4(), big16 = new THREE.Matrix4().makeScale(16, 16, 16); let n = 0;
  p.group.traverse((o) => {
    if (!o.isMesh || !o.geometry.attributes.aCol || !o.geometry.index) return; for (let q = o; q && q !== p.group; q = q.parent) if (!q.visible) return; const A = COLS.map(([k]) => o.geometry.attributes[k]), I = o.geometry.index.array; if (A.some((q) => !q)) return;
    M.multiplyMatrices(big16, o.matrixWorld); N.getNormalMatrix(o.matrixWorld); const at = new Map(), put = (i) => {
      let k = at.get(i); if (k !== undefined) return k; k = n++; at.set(i, k); a.fromBufferAttribute(A[0], i).applyMatrix4(M); box.expandByPoint(a); out[0].push(a.x, a.y, a.z); a.fromBufferAttribute(A[1], i).applyMatrix3(N).normalize(); out[1].push(a.x, a.y, a.z);
      for (let q = 2; q < COLS.length; q++) for (let j = 0; j < COLS[q][1]; j++) out[q].push(A[q].array[i * COLS[q][1] + j]); return k;
    };
    // (sixteenths of a block, as everything of theirs; what is too small to be seen in a hand is left out)
    for (let i = 0; i < I.length; i += 3) { a.fromBufferAttribute(A[0], I[i]).applyMatrix4(M); b.fromBufferAttribute(A[0], I[i + 1]).applyMatrix4(M).sub(a); c.fromBufferAttribute(A[0], I[i + 2]).applyMatrix4(M).sub(a); if (b.cross(c).length() * 0.5 < FINE) continue; idx.push(put(I[i]), put(I[i + 1]), put(I[i + 2])); }
  });
  p.free(); if (!n) return null; const geo = new THREE.BufferGeometry(); COLS.forEach(([k, w], q) => geo.setAttribute(k, new THREE.BufferAttribute(new Float32Array(out[q]), w))); geo.setIndex(new THREE.BufferAttribute(n > 65535 ? new Uint32Array(idx) : new Uint16Array(idx), 1)); geo.computeBoundingSphere();
  const w = box.getSize(new THREE.Vector3()); s = { geo, mid: box.getCenter(new THREE.Vector3()), big: Math.max(w.x, w.y, w.z, 4), refs: 0 }; made.set(name, s); for (const [k, q] of made) { if (made.size <= KEEP) break; if (q.refs <= 0 && q !== s) { q.geo.dispose(); made.delete(k); } } return s;
}
export function piece(name, size = 0.4) {
  const s = shape(name); if (!s) return null; const mat = androidMaterial(), m = new THREE.Mesh(s.geo, mat), g = new THREE.Group(), k = size / s.big; m.scale.setScalar(k); m.position.copy(s.mid).multiplyScalar(-k); g.add(m); s.refs++; let gone = false;
  g.userData.light = (l, t = 0) => { mat.userData.uLight.value = l; mat.userData.uTorch.value = t; }; g.userData.free = () => { if (gone) return; gone = true; s.refs--; mat.dispose(); }; return g;
}
setPieces(piece);
