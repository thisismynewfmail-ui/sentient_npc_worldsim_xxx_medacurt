// Is a piece of the world in the picture?
//
// three.js asks that with a ball round each piece. A chunk's reached from the bottom of the world to its top - a hundred metres in every
// direction, about as far as one sees - so there was hardly a chunk that was not "in the picture", in front or behind: two thirds of all
// that was drawn, every frame, nobody could see. The mesher (mesher_worker.js reach) says how far each part of a chunk really reaches,
// what turns and swings in it included; a mesh that has such a box is asked for by the box.
import * as THREE from 'three';

const ball = THREE.Frustum.prototype.intersectsObject;
THREE.Frustum.prototype.intersectsObject = function (o) { return o.box === undefined ? ball.call(this, o) : this.intersectsBox(o.box); };

// how far a mesh reaches: r = [x0, y0, z0, x1, y1, z1] in blocks from the corner of its chunk, at (x, z); its geometry's own bounds go with it (u: units to a block)
export function setReach(mesh, r, x, z, u) {
  mesh.box = new THREE.Box3(new THREE.Vector3(x + r[0], r[1], z + r[2]), new THREE.Vector3(x + r[3], r[4], z + r[5]));
  const b = mesh.geometry.boundingBox = new THREE.Box3(new THREE.Vector3(r[0] * u, r[1] * u, r[2] * u), new THREE.Vector3(r[3] * u, r[4] * u, r[5] * u));
  mesh.geometry.boundingSphere = b.getBoundingSphere(new THREE.Sphere());
}
