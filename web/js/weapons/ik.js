// Two-bone arms: a shoulder turned and an elbow bent so the fist lands exactly on a point - the grip of a gun
// (npcweapon.js), or the place that hurts (reactions.js).
import * as THREE from 'three';

const _v = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3(), _m = new THREE.Matrix4();
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));

// Which way an elbow points off the reach, from one moment to the next: toward the pole, but it does not jump from one side of
// the arm to the other as the reach swings past it - it comes round, by no more than `most` (rad) at a time, and slower where
// the pole lies along the reach and says next to nothing.  e: the way it pointed last time (nothing yet: zero), and now; side:
// 1 the right arm, -1 the left (half way round, it goes by the outside, not through their ribs)
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3(), _o = new THREE.Vector3();
export function swivel(S, target, pole, e, most, side = 1) {
  const a = _a.copy(target).sub(S);
  if (a.lengthSq() < 1e-6) return e.lengthSq() < 0.5 ? e.copy(pole).normalize() : e;
  a.normalize();
  const p = _b.copy(pole), l = p.length() || 1; p.addScaledVector(a, -p.dot(a));
  const q = p.length() / l;
  if (q < 1e-3) p.set(0, -1, 0).addScaledVector(a, a.y);
  if (p.lengthSq() < 1e-8) p.set(side, 0, 0).addScaledVector(a, -side * a.x);
  p.normalize();
  if (e.lengthSq() < 0.5) return e.copy(p);
  e.addScaledVector(a, -e.dot(a));
  if (e.lengthSq() < 1e-4) return e.copy(p);
  e.normalize();
  const ang = Math.acos(clamp(e.dot(p), -1, 1));
  if (ang < 1e-3) return e.copy(p);
  let way = _c.crossVectors(e, p).dot(a) < 0 ? -1 : 1;
  if (ang > 2.3) { _o.copy(e).applyAxisAngle(a, way * ang / 2); if (_o.x * side - _o.y * 0.4 + _o.z * 0.3 < 0) way = -way; }
  return e.applyAxisAngle(a, way * Math.min(ang, most * clamp(q * 2.5, 0.12, 1))).normalize();
}

// A fist on its way from one place to another goes round its own shoulder, not through it: an arm folded that small and opened
// out again would throw its elbow from one side of them to the other.  S: the shoulder; a, b: from and to; u: how far along;
// side: 1 the right arm, -1 the left; into o
const ROOM = 4.4;
export function around(S, a, b, u, side, o) {
  const x = a.x - S.x, y = a.y - S.y, z = a.z - S.z, dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, l2 = dx * dx + dy * dy + dz * dz;
  const r = Math.min(ROOM, Math.hypot(x, y, z), b.distanceTo(S)), t = l2 < 1 ? 0 : -(x * dx + y * dy + z * dz) / l2;
  o.lerpVectors(a, b, u);
  if (t <= 0 || t >= 1) return o;
  _o.set(x + dx * t, y + dy * t, z + dz * t); const n = _o.length(), k = r - n; if (k <= 0) return o;
  // (out to the side and before them, the more so the less there is to go by)
  _o.x += 0.8 * side * k; _o.y -= 0.08 * k; _o.z -= 0.6 * k;
  return o.addScaledVector(_o.normalize(), k * Math.min(1.7, 1 / Math.max(0.05, 4 * t * (1 - t))) * 4 * u * (1 - u));
}

// Turn a shoulder and bend its elbow so the grip point of the arm lands on `target` (in the shoulder's parent frame).
// pole: which way the elbow points.  Sets shoulder.quaternion and elbow.rotation.x.  Returns how far short it fell.
export function solveArm(shoulder, elbow, B, target, pole) {
  const S = shoulder.position;
  const L1 = Math.max(0.5, B.upperArm - 1.5);
  const fy = B.lowerArm - (B.grip || 1.3), fz = 0.3;          // (B.grip: how far up from the fingers' end the fist closes)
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
