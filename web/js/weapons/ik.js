// Two-bone arms: a shoulder turned and an elbow bent so the fist lands exactly on a point - the grip of a gun
// (npcweapon.js), or the place that hurts (reactions.js).
import * as THREE from 'three';

const _v = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3(), _m = new THREE.Matrix4();
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));

// Turn a shoulder and bend its elbow so the grip point of the arm lands on `target` (in the shoulder's parent frame).
// pole: which way the elbow points.  Sets shoulder.quaternion and elbow.rotation.x.  Returns how far short it fell.
export function solveArm(shoulder, elbow, B, target, pole) {
  const S = shoulder.position;
  const L1 = Math.max(0.5, B.upperArm - 1.5);
  const fy = B.lowerArm - 1.3, fz = 0.3;
  const L2 = Math.hypot(fy, fz);
  const alpha = Math.atan2(fz, fy);                    // the fist sits a little in front of the forearm's line
  const d = _v.copy(target).sub(S);
  let D = d.length();
  const short = Math.max(0, D - (L1 + L2 - 0.05));
  D = clamp(D, Math.abs(L1 - L2) + 0.05, L1 + L2 - 0.05);
  const dh = d.normalize();
  // the elbow's interior angle, and the angle at the shoulder between the reach and the upper arm
  const cosE = clamp((L1 * L1 + L2 * L2 - D * D) / (2 * L1 * L2), -1, 1);
  const interior = Math.acos(cosE);
  const cosB = clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1);
  const beta = Math.acos(cosB);
  // the bend plane: from the reach toward the pole
  const p = _v2.copy(pole).addScaledVector(dh, -_v2.copy(pole).dot(dh));
  if (p.lengthSq() < 1e-6) p.set(0, -1, 0).addScaledVector(dh, -dh.y);
  p.normalize();
  const u = _v3.copy(dh).multiplyScalar(Math.cos(beta)).addScaledVector(p, Math.sin(beta)).normalize();   // shoulder -> elbow
  // where the forearm goes from the elbow, to find the plane's normal
  const E = S.clone().addScaledVector(u, L1);
  const f = target.clone().sub(E).normalize();
  // the upper arm's frame: -Y along the arm, -Z toward where the forearm bends, X the hinge
  const yl = u.clone().negate();
  let zl = f.clone().addScaledVector(u, -f.dot(u));
  if (zl.lengthSq() < 1e-6) zl = p.clone();
  zl.normalize().negate();
  const xl = new THREE.Vector3().crossVectors(yl, zl).normalize();
  zl.crossVectors(xl, yl).normalize();
  _m.makeBasis(xl, yl, zl);
  shoulder.quaternion.setFromRotationMatrix(_m);
  elbow.rotation.set(Math.max(0, Math.PI - interior - alpha), 0, 0);
  return short;
}
