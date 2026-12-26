// Where every joint of every body is, worked out once a frame instead of twice or three times - and not at all for those nobody
// can see.
//
// three.js walks the whole scene before it draws and works out every object's matrices anew. A person is some seventy joints: a
// market square is seven thousand of them, and whoever had just been posed had had it done already, to know where their eyes and
// their hair go. A Being - what entities.js hangs a body on - looks after its own:
//
//   done   its joints are settled for the place it stands in now, by the body itself when it was posed (folk/model.js) or here: nothing is
//          left to do until it is posed again
//   idle   out of the camera's sight, with room to spare, and not posed this frame (entities.js): left as it is until it is posed again
//
// and what is worked out is worked out here (settle), number for number as three.js would, without its calls for every joint.
import * as THREE from 'three';

const PLAIN = THREE.Object3D.prototype.updateMatrixWorld;

// Everything under o: what o.updateMatrixWorld(true) does to its children (o's own matrixWorld is right already)
export function settle(o) {
  const L = o.children, p = o.matrixWorld.elements, a11 = p[0], a21 = p[1], a31 = p[2], a12 = p[4], a22 = p[5], a32 = p[6], a13 = p[8], a23 = p[9], a33 = p[10], a14 = p[12], a24 = p[13], a34 = p[14];
  for (let i = 0; i < L.length; i++) {
    const c = L[i];
    if (c.updateMatrixWorld !== PLAIN && !c.isSkinnedMesh) { c.updateMatrixWorld(true); continue; }        // (a camera, a helper: they have more to do)
    const m = c.matrix.elements;
    if (c.matrixAutoUpdate) {
      const q = c.quaternion, t = c.position, s = c.scale, x = q._x, y = q._y, z = q._z, w = q._w, x2 = x + x, y2 = y + y, z2 = z + z, sx = s.x, sy = s.y, sz = s.z;
      const xx = x * x2, xy = x * y2, xz = x * z2, yy = y * y2, yz = y * z2, zz = z * z2, wx = w * x2, wy = w * y2, wz = w * z2;
      m[0] = (1 - (yy + zz)) * sx; m[1] = (xy + wz) * sx; m[2] = (xz - wy) * sx; m[3] = 0;
      m[4] = (xy - wz) * sy; m[5] = (1 - (xx + zz)) * sy; m[6] = (yz + wx) * sy; m[7] = 0;
      m[8] = (xz + wy) * sz; m[9] = (yz - wx) * sz; m[10] = (1 - (xx + yy)) * sz; m[11] = 0;
      m[12] = t.x; m[13] = t.y; m[14] = t.z; m[15] = 1;
    }
    if (c.matrixWorldAutoUpdate === true) {
      const e = c.matrixWorld.elements;
      if (p[3] !== 0 || p[7] !== 0 || p[11] !== 0 || p[15] !== 1 || m[3] !== 0 || m[7] !== 0 || m[11] !== 0 || m[15] !== 1) c.matrixWorld.multiplyMatrices(o.matrixWorld, c.matrix);
      else {
        const b11 = m[0], b21 = m[1], b31 = m[2], b12 = m[4], b22 = m[5], b32 = m[6], b13 = m[8], b23 = m[9], b33 = m[10], b14 = m[12], b24 = m[13], b34 = m[14];
        e[0] = a11 * b11 + a12 * b21 + a13 * b31; e[4] = a11 * b12 + a12 * b22 + a13 * b32; e[8] = a11 * b13 + a12 * b23 + a13 * b33; e[12] = a11 * b14 + a12 * b24 + a13 * b34 + a14;
        e[1] = a21 * b11 + a22 * b21 + a23 * b31; e[5] = a21 * b12 + a22 * b22 + a23 * b32; e[9] = a21 * b13 + a22 * b23 + a23 * b33; e[13] = a21 * b14 + a22 * b24 + a23 * b34 + a24;
        e[2] = a31 * b11 + a32 * b21 + a33 * b31; e[6] = a31 * b12 + a32 * b22 + a33 * b32; e[10] = a31 * b13 + a32 * b23 + a33 * b33; e[14] = a31 * b14 + a32 * b24 + a33 * b34 + a34;
        e[3] = 0; e[7] = 0; e[11] = 0; e[15] = 1;
      }
    }
    c.matrixWorldNeedsUpdate = false;
    if (c.children.length) settle(c);
    if (c.isSkinnedMesh) c.bindMatrixInverse.copy(c.bindMode === 'detached' ? c.bindMatrix : c.matrixWorld).invert();
  }
}

// o.updateMatrixWorld(true), worked out here: o itself (by its parent's place as that is) and everything under it
export function renew(o) {
  if (o.matrixAutoUpdate) o.updateMatrix();
  if (o.matrixWorldAutoUpdate === true) { if (o.parent === null) o.matrixWorld.copy(o.matrix); else o.matrixWorld.multiplyMatrices(o.parent.matrixWorld, o.matrix); }
  o.matrixWorldNeedsUpdate = false; settle(o);
}

// a body has settled itself where it stands: everything under its Being is right for the matrix the Being has now
export function settled(group) {
  const b = group.parent;
  if (b && b.isBeing && b.children.length === 1) { b.done = true; b.at.copy(b.matrixWorld); }
}
// ... and somebody has moved its joints since (one who dresses a wound bends down to it when both of them have been posed: weapons/aid.js)
export function unsettled(group) { const b = group && group.parent; if (b && b.isBeing) b.done = false; }

const same = (a, b) => { for (let i = 0; i < 16; i++) if (a[i] !== b[i]) return false; return true; };

export class Being extends THREE.Group {
  constructor() { super(); this.isBeing = true; this.done = false; this.idle = false; this.at = new THREE.Matrix4(); }
  updateMatrixWorld(force) {
    if (this.matrixAutoUpdate) this.updateMatrix();
    if (this.matrixWorldAutoUpdate === true) { if (this.parent === null) this.matrixWorld.copy(this.matrix); else this.matrixWorld.multiplyMatrices(this.parent.matrixWorld, this.matrix); }
    this.matrixWorldNeedsUpdate = false;
    if (force !== true) {
      if (this.done && same(this.at.elements, this.matrixWorld.elements)) return;
      if (this.idle) return;
    }
    settle(this);
    this.done = true; this.at.copy(this.matrixWorld);              // (until it is posed again or stands somewhere else: entities.js says so)
  }
}

// ... and what all the Beings hang on.  (three.js tells every object under one that looks after its own matrix that everything has changed,
// every frame; here they hear it only when it has.)
export class Crowd extends THREE.Group {
  constructor() { super(); this.was = new THREE.Matrix4(); }
  updateMatrixWorld() {
    if (this.matrixAutoUpdate) this.updateMatrix();
    if (this.parent === null) this.matrixWorld.copy(this.matrix); else this.matrixWorld.multiplyMatrices(this.parent.matrixWorld, this.matrix);
    this.matrixWorldNeedsUpdate = false;
    const moved = !same(this.was.elements, this.matrixWorld.elements), L = this.children; if (moved) this.was.copy(this.matrixWorld);
    for (let i = 0; i < L.length; i++) L[i].updateMatrixWorld(moved);
  }
}

// ... and a group of machines, most of them out of sight at any moment (android/fixtures.js, android/plant/view.js): a hidden one is left as it is,
// with everything in it, and worked out anew from the ground up when it is seen again.  (Thousands of cogs, rods and claws in a town's works
// and shops - each of them had its place worked out sixty times a second behind a wall.)  Whoever wants to know where something in a hidden one is
// asks for it (updateWorldMatrix).
export class Backstage extends THREE.Group {
  updateMatrixWorld(force) {
    if (this.matrixAutoUpdate) this.updateMatrix();
    if (this.matrixWorldNeedsUpdate || force) { if (this.parent === null) this.matrixWorld.copy(this.matrix); else this.matrixWorld.multiplyMatrices(this.parent.matrixWorld, this.matrix); this.matrixWorldNeedsUpdate = false; }
    const at = this.was || (this.was = new THREE.Matrix4()), moved = force === true || !same(at.elements, this.matrixWorld.elements), L = this.children; if (moved) at.copy(this.matrixWorld);
    for (let i = 0; i < L.length; i++) {
      const c = L[i]; if (!c.visible) { c.matrixWorldNeedsUpdate = true; continue; }
      if (c.updateMatrixWorld === PLAIN && (moved || c.matrixAutoUpdate || c.matrixWorldNeedsUpdate)) renew(c); else c.updateMatrixWorld(moved);         // (its own matrix made anew: three.js would do the same to all that is under it)
    }
  }
}
