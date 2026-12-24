// Items as small meshes: block items as little cubes, ammunition and its makings as their own models (weapons/ammo.js),
// everything else as a stack of sprite planes.
import * as THREE from 'three';
import { itemCanvas, weaponArt, kitArt } from './sprites.js';
import { kitPicture, kitMesh, hasPicture } from './kit/picture.js';
import { REG } from './reg.js';
import { ammoSpec, ammoMesh } from './weapons/ammo.js';
import { weaponIcon, weaponIconCanvas } from './weapons/wicon.js';

weaponArt({ weaponIcon, weaponIconCanvas, ammoSpec });
kitArt({ has: hasPicture, picture: kitPicture });

const itemTexCache = new Map();
// a machine somebody is put into: itself, small (android/pieces.js, handed in from there)
let PIECES = null;
export function setPieces(fn) { PIECES = fn; }
export function makeItemMesh(inst, size = 0.4) {
  if (ammoSpec(inst.k)) { try { return ammoMesh(inst.k, size * 0.62); } catch (e) { console.warn('ammunition model', inst.k, e); } }
  // a furnishing: the piece itself, small
  const bl = REG && REG.items[inst.k] && REG.items[inst.k].block;
  const at = bl && REG.blocks[bl];
  if (at && PIECES && (at.furniture === 'amount' || at.station)) { try { const m = PIECES(at.name, size); if (m) return m; } catch (e) { console.warn('the model of', inst.k, e.message); } }
  if (bl && hasPicture(bl)) { try { const m = kitMesh(bl, inst.v | 0, size); if (m) return m; } catch (e) { console.warn('the model of', inst.k, e.message); } }
  const key = inst.k + ':' + (inst.col || '') + ':' + (inst.hue ?? '');
  let tex = itemTexCache.get(key);
  if (!tex) {
    const cv = itemCanvas(inst);
    tex = new THREE.CanvasTexture(cv);
    tex.magFilter = THREE.NearestFilter;
    tex.minFilter = THREE.NearestFilter;
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.isShared = true;
    if (cv instanceof Image && !cv.complete) cv.onload = () => { tex.needsUpdate = true; };
    itemTexCache.set(key, tex);
  }
  const d = REG && REG.items[inst.k];
  const grp = new THREE.Group();
  if (d && d.block && REG.blocks[d.block] && REG.blocks[d.block].shape === 'plate') {
    // a dropped NPC Display Stand: a thin plate
    grp.add(new THREE.Mesh(new THREE.BoxGeometry(size * 0.6, size * 0.12, size * 0.6), new THREE.MeshLambertMaterial({ map: tex })));
    return grp;
  }
  if (d && d.block && d.sprite && d.sprite.t === 'block' && REG.blocks[d.block] && REG.blocks[d.block].furniture !== 'amount' && ['cube', 'station', 'slab', 'stairs', 'chest'].includes(REG.blocks[d.block].shape)) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(size * 0.6, size * 0.6, size * 0.6), new THREE.MeshLambertMaterial({ map: tex }));
    grp.add(m);
    return grp;
  }
  const mat = new THREE.MeshLambertMaterial({ map: tex, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide });
  for (let i = 0; i < 3; i++) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), mat);
    m.position.z = (i - 1) * size * 0.022;
    grp.add(m);
  }
  return grp;
}
