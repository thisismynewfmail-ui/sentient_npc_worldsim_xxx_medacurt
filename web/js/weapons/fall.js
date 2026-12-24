// Going down, lying there, and getting up again (person.js update; the server says who is down, how, for how long and which
// way they went: the snapshot's dn, sim/struck.py lying).
//
//   falling      the body is eighteen points held together the way a skeleton is - a pelvis and a ribcage that keep their
//                shape, limbs of fixed length, a back, a neck, hips and knees that only go so far - falling onto whatever is
//                really there: the ground, a step, a wall, a table, off an edge. Muscles hang on it: how long each of them
//                holds is what makes a fall. A head shot cuts them all at once and the body drops where it stood; a slug in
//                the chest knocks it back off legs that still hold; a leg shot out goes first and the rest comes after it,
//                hands out for the ground; a current locks every one of them, and they go over like a plank, shaking.
//   on the ground the living do something about it, with the same muscles: curl up round a belly blow, clutch the place,
//                arch and jerk as the current leaves them, kick, roll over and over if they are burning. The dead lie.
//   getting up   from however they lie - off the back, up from the face, off a side - by a few postures passed through, hands
//                and feet planted, then into whatever they are doing next.
//
// The points move in the world (metres, from an anchor where they stood), so the ground under them is the real one while the
// person's own place is moved by the server; each frame they are read back into the skeleton. No blow, nothing down: nothing
// is worked out here at all.
import * as THREE from 'three';
import { solveArm } from './ik.js';
import { classOf } from './moves.js';
import { skinAt } from './reactions.js';

const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const TAU = Math.PI * 2;
// (full until a, gone by b)
const fade = (t, a, b) => t <= a ? 1 : t >= b ? 0 : 1 - smooth((t - a) / (b - a));

// ------------------------------------------------------------------------------------------------- the points of a body
const HL = 0, HR = 1, PT = 2, PF = 3, CB = 4, SL = 5, SR = 6, NK = 7, CF = 8, HD = 9, EL = 10, ER = 11, GL = 12, GR = 13, KL = 14, KR = 15, AL = 16, AR = 17, NP = 18;
// (hips, the top of the pelvis and a point before it, the foot of the ribcage, shoulders, the neck's root and a point before
// the breastbone, the head, elbows, fists, knees, ankles)
const MASS = [6, 6, 6, 3, 5, 5, 5, 3, 5, 5.5, 2.2, 2.2, 1.4, 1.4, 5, 5, 3.2, 3.2];
const FRONT = 4;                                    // how far the points before the pelvis and the breastbone stand off (px)
// what is rigid: the pelvis, the ribcage; the bones
const PELVIS = [[HL, HR], [HL, PT], [HR, PT], [HL, PF], [HR, PF], [PT, PF]];
const CHEST = [[CB, SL], [CB, SR], [CB, NK], [CB, CF], [SL, SR], [SL, NK], [SR, NK], [SL, CF], [SR, CF], [NK, CF]];
const BONES = [[PT, CB], [NK, HD], [SL, EL], [SR, ER], [EL, GL], [ER, GR], [HL, KL], [HR, KR], [KL, AL], [KR, AR]];
// the muscles: pairs whose distance they hold or draw to a length, by group
const G_LEGL = 0, G_LEGR = 1, G_BACK = 2, G_NECK = 3, G_HIPL = 4, G_HIPR = 5, G_ARML = 6, G_ARMR = 7, NG = 8;
const MUSC = [
  [HL, AL, G_LEGL], [HR, AR, G_LEGR],
  [CF, PF, G_BACK], [SL, HL, G_BACK], [SR, HR, G_BACK], [SL, HR, G_BACK], [SR, HL, G_BACK],
  [HD, CF, G_NECK], [HD, SL, G_NECK], [HD, SR, G_NECK],
  [KL, PF, G_HIPL], [KL, HR, G_HIPL], [KL, PT, G_HIPL], [KR, PF, G_HIPR], [KR, HL, G_HIPR], [KR, PT, G_HIPR],
  [SL, GL, G_ARML], [EL, CF, G_ARML], [GL, CF, G_ARML], [EL, CB, G_ARML], [SR, GR, G_ARMR], [ER, CF, G_ARMR], [GR, CF, G_ARMR], [ER, CB, G_ARMR],
];
const NM = MUSC.length;
// the points that carry a part of the body
const ON_SL = [SL], ON_SR = [SR], ON = { head: [HD, NK], neck: [HD, NK], chest: [CB, NK, SL, SR], back: [CB, NK, SL, SR], abdomen: [HL, HR, PT, CB], pelvis: [HL, HR, PT], buttocks: [HL, HR, PT],
  l_upper_arm: [SL, EL], r_upper_arm: [SR, ER], l_forearm: [EL, GL], r_forearm: [ER, GR], l_hand: [EL, GL], r_hand: [ER, GR],
  l_thigh: [HL, KL], r_thigh: [HR, KR], l_shin: [KL, AL], r_shin: [KR, AR], l_foot: [KL, AL], r_foot: [KR, AR] };
const placeOn = (part) => ON[part] || ON.chest;
const STEP_H = 1 / 120, ITER = 8;

// ------------------------------------------------------------------------------------------------- the skeleton read off, and posed
const _q = new THREE.Quaternion(), _q1 = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _q3 = new THREE.Quaternion(), _e = new THREE.Euler();
const _v = new THREE.Vector3(), _v1 = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3(), _v4 = new THREE.Vector3(), _v5 = new THREE.Vector3();
const _m = new THREE.Matrix4();
const X_ = new THREE.Vector3(1, 0, 0), Y_ = new THREE.Vector3(0, 1, 0);

// where the eighteen points are with the joints as they stand, in the root's own frame (skin px)
function readRig(j, B, root, S, out) {
  const at = (i, q, p, x, y, z) => { _v.set(x, y, z).applyQuaternion(q).add(p); out[i * 3] = _v.x; out[i * 3 + 1] = _v.y; out[i * 3 + 2] = _v.z; };
  const P0 = _v1.copy(j.hips.position), Q0 = _q.copy(j.hips.quaternion);
  if (root) { P0.applyQuaternion(root.quaternion); P0.x += root.position.x / S; P0.y += root.position.y / S; P0.z += root.position.z / S; Q0.premultiply(root.quaternion); }
  at(HL, Q0, P0, -B.legX, 0, 0); at(HR, Q0, P0, B.legX, 0, 0); at(PT, Q0, P0, 0, B.hipsH, 0); at(PF, Q0, P0, 0, B.hipsH / 2, -FRONT);
  const sole = soleOf(B);
  for (const [hip, knee, kp, ap, sx] of [[j.hipL, j.kneeL, KL, AL, -1], [j.hipR, j.kneeR, KR, AR, 1]]) {
    const h = _v2.set(sx * B.legX, 0, 0).applyQuaternion(Q0).add(P0), q = _q1.copy(Q0).multiply(hip.quaternion);
    at(kp, q, h, 0, -B.thighLen, 0);
    const k = _v3.set(0, -B.thighLen, 0).applyQuaternion(q).add(h);
    at(ap, q.multiply(knee.quaternion), k, 0, -(B.shinLen - sole), 0);
  }
  const P1 = _v2.set(0, B.hipsH, 0).applyQuaternion(Q0).add(P0), Q1 = Q0.multiply(j.spine.quaternion);
  const P2 = _v1.set(0, B.waistH, 0).applyQuaternion(Q1).add(P1), Q2 = Q1.multiply(j.chest.quaternion);
  at(CB, Q2, P2, 0, 0, 0); at(NK, Q2, P2, 0, B.chestH, 0); at(CF, Q2, P2, 0, B.chestH / 2, -FRONT);
  const sy = B.chestH - 1.5, sx = B.chestW / 2 + B.armW / 2;
  for (const [sh, el, sp, ep, gp, s] of [[j.shoulderL, j.elbowL, SL, EL, GL, -1], [j.shoulderR, j.elbowR, SR, ER, GR, 1]]) {
    at(sp, Q2, P2, s * sx, sy, 0);
    const h = _v2.set(s * sx, sy, 0).applyQuaternion(Q2).add(P2), q = _q1.copy(Q2).multiply(sh.quaternion), ua = Math.max(0.5, B.upperArm - 1.5);
    at(ep, q, h, 0, -ua, 0);
    const k = _v3.set(0, -ua, 0).applyQuaternion(q).add(h);
    at(gp, q.multiply(el.quaternion), k, 0, -B.lowerArm + (B.grip || 1.3), -0.3);
  }
  const N = _v2.set(0, B.chestH, 0).applyQuaternion(Q2).add(P2), qh = _q1.copy(Q2).multiply(j.neck.quaternion);
  N.add(_v3.set(0, B.neckH || 0, 0).applyQuaternion(qh));
  at(HD, qh.multiply(j.head.quaternion), N, 0, 4 * (B.headK || 1), 0);
  return out;
}
const soleOf = (B) => 1.6 * Math.min(1, B.shinLen / 6);

// a skeleton that is only its angles, for the lengths the muscles have in a posture: a: {bow, tw, sd, nod, look, hL [x, z], kL,
// aL [x, y, z, elbow], ...} (signs: reactions.js)
const J0 = () => ({ position: new THREE.Vector3(), quaternion: new THREE.Quaternion() });
const RIG = { hips: J0(), spine: J0(), chest: J0(), neck: J0(), head: J0(), shoulderL: J0(), shoulderR: J0(), elbowL: J0(), elbowR: J0(), hipL: J0(), hipR: J0(), kneeL: J0(), kneeR: J0() };
function posed(B, a, out) {
  const r = RIG, set = (o, x = 0, y = 0, z = 0, ord = 'XYZ') => o.quaternion.setFromEuler(_e.set(x, y, z, ord));
  r.hips.position.set(0, 0, 0); r.hips.quaternion.identity();
  const bow = a.bow || 0, tw = a.tw || 0, sd = a.sd || 0;
  set(r.spine, -bow * 0.5, tw * 0.4, -sd * 0.5); set(r.chest, -bow * 0.5, tw * 0.6, -sd * 0.5);
  set(r.neck, -(a.nod || 0) * 0.4, (a.look || 0) * 0.4, 0); set(r.head, -(a.nod || 0) * 0.6, (a.look || 0) * 0.6, 0);
  for (const s of ['L', 'R']) {
    const h = a['h' + s] || [0, 0], w = a['a' + s] || [0, 0, 0, 0.2], n = s === 'L' ? -1 : 1;
    set(r['hip' + s], h[0], 0, n * (h[1] || 0)); set(r['knee' + s], -(a['k' + s] || 0));
    set(r['shoulder' + s], w[0], n * w[1], n * w[2], 'ZXY'); set(r['elbow' + s], w[3]);
  }
  return readRig(r, B, null, 1, out);
}
// the postures the muscles are drawn toward (a leg's second number: out to its own side)
const POSTURES = {
  stand: { hL: [0, 0.03], hR: [0, 0.03], kL: 0.05, kR: 0.05, aL: [0, 0, 0.1, 0.2], aR: [0, 0, 0.1, 0.2] },
  // lying loosely, as a body comes to rest
  loose: { bow: 0.06, hL: [0.12, 0.14], hR: [0.3, 0.2], kL: 0.2, kR: 0.55, aL: [0.2, 0, 0.6, 0.5], aR: [0.35, 0, 0.8, 0.9] },
  // curled round the belly; the same, tight
  curl: { bow: 0.85, nod: 0.5, hL: [1.35, 0.02], hR: [1.5, 0.02], kL: 1.7, kR: 1.9, aL: [0.75, -0.75, -0.1, 1.7], aR: [0.75, -0.75, -0.1, 1.7] },
  ball: { bow: 1.15, nod: 0.75, hL: [1.85, 0.02], hR: [1.9, 0.02], kL: 2.2, kR: 2.25, aL: [1.1, -0.8, -0.1, 1.9], aR: [1.1, -0.8, -0.1, 1.9] },
  half: { bow: 0.4, nod: 0.3, hL: [0.6, 0.08], hR: [0.95, 0.08], kL: 1.0, kR: 1.4, aL: [0.55, -0.5, 0, 1.5], aR: [0.55, -0.5, 0, 1.5] },
  // one leg drawn up, the other out; and the other way about
  kickL: { bow: 0.2, nod: 0.1, hL: [1.15, 0.1], hR: [0.1, 0.1], kL: 1.7, kR: 0.25, aL: [0.5, -0.4, 0.1, 1.4], aR: [0.5, -0.4, 0.1, 1.4] },
  kickR: { bow: 0.2, nod: 0.1, hL: [0.1, 0.1], hR: [1.15, 0.1], kL: 0.25, kR: 1.7, aL: [0.5, -0.4, 0.1, 1.4], aR: [0.5, -0.4, 0.1, 1.4] },
  // arched hard, everything drawn out: a current, the last of it
  arch: { bow: -0.5, nod: -0.6, hL: [-0.2, 0.08], hR: [-0.2, 0.08], kL: 0.3, kR: 0.3, aL: [-0.2, 0, 0.3, 1.9], aR: [-0.2, 0, 0.3, 1.9] },
  // up on the elbows, looking at it
  prop: { bow: 0.5, nod: 0.35, hL: [0.5, 0.15], hR: [0.8, 0.15], kL: 0.9, kR: 1.3, aL: [-0.6, 0, 0.35, 1.5], aR: [-0.6, 0, 0.35, 1.5] },
  // the arms in, the legs together: rolling
  log: { bow: 0.15, nod: 0.35, hL: [0.15, 0], hR: [0.2, 0], kL: 0.4, kR: 0.4, aL: [0.9, -0.9, 0, 2.1], aR: [0.9, -0.9, 0, 2.1] },
};

// ------------------------------------------------------------------------------------------------- how they go down
// legs, hips, back, neck, arms: [holds until, gone by] (s); v: how fast it throws them (m/s, for the hardest); up: and off
// the ground; reach: how much the hands go out for the ground; feet: how long the soles grip; near: the struck leg's own time
const FALLS = {
  // every string cut
  drop: { legs: [0, 0.07], hips: [0.02, 0.16], back: [0.03, 0.22], neck: [0, 0.12], arms: [0, 0.1], v: 0.45, reach: 0 },
  // the knees go, the back after them
  fold: { legs: [0.02, 0.26], hips: [0.05, 0.4], back: [0.3, 0.9], neck: [0.2, 0.7], arms: [0.1, 0.4], v: 0.7, reach: 0.5, kneel: 0.35 },
  // knocked back off legs that still hold
  back: { legs: [0.14, 0.42], hips: [0.1, 0.45], back: [0.16, 0.6], neck: [0.12, 0.5], arms: [0.02, 0.2], v: 2.1, up: 0.35, reach: 0.35, feet: 0.12 },
  // turned round by it as they go
  spin: { legs: [0.08, 0.34], hips: [0.08, 0.4], back: [0.12, 0.55], neck: [0.1, 0.4], arms: [0.02, 0.2], v: 1.6, turn: 5.5, reach: 0.4, feet: 0.08 },
  // a leg shot or struck out from under them
  leg: { legs: [0.2, 0.62], hips: [0.16, 0.6], back: [0.35, 1.0], neck: [0.4, 1.1], arms: [0.05, 0.25], v: 0.5, near: [0, 0.05], sweep: 2.6, reach: 1 },
  // locked rigid, over like a plank
  plank: { legs: [0.75, 1.15], hips: [0.75, 1.2], back: [0.8, 1.25], neck: [0.75, 1.2], arms: [0.7, 1.2], v: 0.75, reach: 0, stiff: 1, shake: 1 },
  // down onto the knees, a moment there, and over
  knees: { legs: [0.02, 0.3], hips: [0.55, 1.0], back: [0.7, 1.25], neck: [0.6, 1.3], arms: [0.2, 0.6], v: 0.35, reach: 0.25, kneel: 0.8 },
  // stumbling forward onto the hands
  trip: { legs: [0.06, 0.36], hips: [0.1, 0.5], back: [0.3, 0.9], neck: [0.4, 1.1], arms: [0.04, 0.2], v: 1.5, reach: 1 },
};
// by what did it: [while they live, when it kills or puts them out] - each a choice, by where it landed
const pickFall = (cls, part, f, alive, r) => {
  const p = part || 'chest', head = p === 'head' || p === 'neck', leg = /thigh|shin|foot/.test(p), arm = /arm|hand/.test(p), gut = p === 'abdomen' || p === 'pelvis';
  if (cls === 'shock' || cls === 'neural') return alive ? 'plank' : r < 0.7 ? 'plank' : 'knees';
  if (!alive) {
    if (head) return r < 0.75 ? 'drop' : 'back';
    if (cls === 'high' || cls === 'pellet' || cls === 'burst') return arm ? 'spin' : r < 0.72 ? 'back' : 'spin';
    if (gut) return r < 0.6 ? 'knees' : 'fold';
    if (leg) return r < 0.5 ? 'leg' : 'fold';
    if (cls === 'blunt' || cls === 'chop') return r < 0.5 ? 'back' : 'spin';
    return r < 0.34 ? 'knees' : r < 0.6 ? 'fold' : r < 0.82 ? 'back' : 'spin';
  }
  if (leg) return 'leg';
  if (head) return r < 0.5 ? 'spin' : r < 0.8 ? 'fold' : 'back';
  if (cls === 'high' || cls === 'pellet' || cls === 'burst') return arm ? 'spin' : 'back';
  if (f === 1) return 'trip';
  if (gut) return r < 0.7 ? 'fold' : 'back';
  if (arm) return 'spin';
  return cls === 'fall' ? 'fold' : r < 0.55 ? 'back' : r < 0.8 ? 'spin' : 'trip';
};

// what someone does lying there, until they get up: [from (s after they lie), posture, how hard, how fast they take it up,
// the hands: 'wound', 'head', 'belly', null (as the posture has them), how much they turn onto a side for it]; one after
// another, over again
const GROUND = {
  clutch: [[0, 'half', 0.02, 5, 'wound', 0.5], [1.1, 'curl', 0.02, 3, 'wound', 1], [2.3, 'kickR', 0.018, 3, 'wound'], [3.1, 'half', 0.02, 3, 'wound', 0.5]],
  gut: [[0, 'curl', 0.03, 7, 'belly', 1], [1.0, 'ball', 0.035, 4, 'belly', 1], [2.0, 'curl', 0.025, 2.5, 'belly', 1], [3.2, 'ball', 0.03, 3, 'belly', 1]],
  leg: [[0, 'curl', 0.025, 5, 'wound', 0.4], [1.4, 'ball', 0.025, 3, 'wound', 0.8], [2.6, 'curl', 0.02, 3, 'wound', 0.4]],
  head: [[0, 'half', 0.016, 3, 'head', 0.6], [1.4, 'curl', 0.018, 2.5, 'head', 1], [3, 'half', 0.016, 2, 'head', 0.5]],
  shock: [[0, 'arch', 0.05, 9, null], [0.7, 'half', 0.016, 2.5, null], [1.8, 'curl', 0.02, 2, 'wound', 0.8], [3.2, 'half', 0.016, 2, 'wound', 0.5]],
  writhe: [[0, 'kickL', 0.025, 7, 'wound'], [0.7, 'arch', 0.02, 6, 'wound'], [1.3, 'kickR', 0.025, 7, 'wound'], [2.0, 'curl', 0.025, 6, 'wound', 1]],
  dazed: [[0, 'loose', 0.01, 2, null], [1.2, 'half', 0.014, 1.6, 'head'], [2.8, 'loose', 0.012, 1.5, 'head']],
  prop: [[0, 'half', 0.02, 5, null], [0.8, 'prop', 0.03, 4, null], [2.4, 'half', 0.02, 3, 'wound', 0.6]],
  roll: [[0, 'log', 0.03, 8, null]],
  // (somebody is kneeling by them and has their hands on it: they lie still for that)
  still: [[0, 'half', 0.008, 1.6, null]],
};
const pickGround = (cls, part, g, sev, r) => {
  const p = part || 'chest';
  if (cls === 'shock' || cls === 'neural') return 'shock';
  if (cls === 'burn' || cls === 'plasma' || cls === 'acid') return 'writhe';
  if (p === 'head' || p === 'neck') return cls === 'blunt' || cls === 'fist' || cls === 'fall' ? 'dazed' : 'head';
  if (/thigh|shin|foot/.test(p)) return 'leg';
  if (p === 'abdomen' || p === 'pelvis') return 'gut';
  if (g > 0.55 && sev < 0.8) return 'prop';
  if (cls === 'fist' || cls === 'fall') return r < 0.5 ? 'prop' : 'dazed';
  return sev > 0.7 && r < 0.4 ? 'writhe' : 'clutch';
};

// ------------------------------------------------------------------------------------------------- bodies remembered
// (a body whose model is made again - looted of its clothes, seen again after a while - lies as it lay)
const LAIN = new Map();
const remember = (id, o) => { if (!id) return; LAIN.delete(id); LAIN.set(id, o); if (LAIN.size > 80) LAIN.delete(LAIN.keys().next().value); };

// ------------------------------------------------------------------------------------------------- legs, with a knee that points where it does
function solveLeg(hip, knee, B, target, pole) {
  const L1 = B.thighLen, L2 = B.shinLen, d = _v.copy(target).sub(hip.position);
  const D0 = d.length() || 0.001, D = clamp(D0, Math.abs(L1 - L2) + 0.9, L1 + L2 - 0.02), dh = d.multiplyScalar(1 / D0);
  const cb = clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1), sb = Math.sqrt(1 - cb * cb);
  const p = _v1.copy(pole).addScaledVector(dh, -pole.dot(dh));
  if (p.lengthSq() < 1e-5) p.set(0, 0, -1).addScaledVector(dh, dh.z);
  p.normalize();
  const u = _v2.copy(dh).multiplyScalar(cb).addScaledVector(p, sb).normalize();                // hip -> knee
  const f = _v3.copy(dh).multiplyScalar(D).addScaledVector(u, -L1).normalize();                 // knee -> ankle
  const yl = _v4.copy(u).negate(), zl = _v5.copy(f).addScaledVector(u, -f.dot(u));               // the shin bends to the back
  if (zl.lengthSq() < 1e-5) zl.copy(p).negate();
  zl.normalize();
  const xl = _v.crossVectors(yl, zl).normalize();
  _m.makeBasis(xl, yl, zl);
  hip.quaternion.setFromRotationMatrix(_m);
  knee.rotation.set(-Math.acos(clamp(f.dot(u), -1, 1)), 0, 0);
}

// a turn from the axes of a body part: its right, and roughly its up
function basis(r, u, q) {
  const x = _v3.copy(r).normalize(), z = _v4.crossVectors(x, u);
  if (z.lengthSq() < 1e-9) z.set(0, 0, 1);
  z.normalize();
  const y = _v5.crossVectors(z, x);
  return q.setFromRotationMatrix(_m.makeBasis(x, y, z));
}

// ------------------------------------------------------------------------------------------------- a posture by its ends
// the pelvis, the ribcage against it, the head against that, where the hands and the soles are (in the root's frame, px) and
// which way the elbows and the knees point: what a body lying anyhow and the postures it gets up through have in common
class Ends {
  constructor() {
    this.P = new THREE.Vector3(); this.Q = new THREE.Quaternion(); this.C = new THREE.Quaternion(); this.D = new THREE.Quaternion();
    this.hL = new THREE.Vector3(); this.hR = new THREE.Vector3(); this.eL = new THREE.Vector3(); this.eR = new THREE.Vector3();
    this.fL = new THREE.Vector3(); this.fR = new THREE.Vector3(); this.kL = new THREE.Vector3(); this.kR = new THREE.Vector3();
  }
  copy(o) { for (const k in this) this[k].copy(o[k]); return this; }
}
const ENDV = ['P', 'hL', 'hR', 'eL', 'eR', 'fL', 'fR', 'kL', 'kR'], ENDQ = ['Q', 'C', 'D'];

// ------------------------------------------------------------------------------------------------- getting up: the postures passed through
// Told in a frame whose ground is y = 0 and which faces -z, at where they will stand; s: the side that does the work (the
// good hand, the foot put forward). p: the pelvis; r: [tipped back +, turned to the left +, tipped to the left +]; c: the back
// [bowed, turned, leaning to the right]; h: the head [chin down, turned to the left]; hands: [x, y, z] or a word; feet: [x, y, z]
// of the sole and, 4th, 1 when the knee points down (on it)
const UPS = {
  back: (B, s) => {
    const L = B.legLen, hd = B.hipsD / 2, k = L / 12;
    return [
      [0.26, { p: [0, hd + 0.4, 5.6 * k], r: [1.08, 0, 0], c: [0.8, s * 0.3, 0], h: [0.55, 0], near: [s * 6.4, 1.3, 9.4 * k], far: [-s * 2.6, 6, -1.5], nf: [s * 2.4, 0, -3.6 * k], ff: [-s * 2.4, 0, -2.4 * k] }],
      [0.48, { p: [0, hd + 0.2, 4.9 * k], r: [0.34, 0, 0], c: [0.62, s * 0.12, 0], h: [0.2, 0], near: [s * 5.6, 1.2, 8.6 * k], far: 'knee', nf: [s * 2.5, 0, -2.6 * k], ff: [-s * 2.4, 0, -1.5 * k] }],
      [0.72, { p: [0, 4.9 * k, 1.9 * k], r: [-0.5, 0, 0], c: [0.55, 0, 0], h: [0, 0], near: [s * 3.8, 1.2, -5.6 * k], far: 'knee', nf: [s * 2.6, 0, -2.4 * k], ff: [-s * 2.4, 0, -0.8 * k] }],
      [0.88, { p: [0, L * 0.82, 0.7], r: [-0.34, 0, 0], c: [0.42, 0, 0], h: [0.1, 0], near: 'thigh', far: 'thigh', nf: [s * 2.4, 0, -1.6 * k], ff: [-s * 2.3, 0, 0.4] }],
    ];
  },
  front: (B, s) => {
    const L = B.legLen, T = B.thighLen, Sh = B.shinLen, hd = B.hipsD / 2, k = L / 12, up = T + B.shinD / 2;
    return [
      [0.24, { p: [0, hd + 0.9, 6.2 * k], r: [-1.36, 0, 0], c: [-0.42, 0, 0], h: [-0.35, s * 0.2], near: [s * 5.6, 1.2, -4.2 * k], far: [-s * 5.6, 1.2, -3.4 * k], nf: [s * 2.3, 1.6, 6.2 * k + L * 0.95, 1], ff: [-s * 2.3, 1.6, 6.2 * k + L * 0.95, 1] }],
      [0.48, { p: [0, up, 5.2 * k], r: [-1.3, 0, 0], c: [0.12, 0, 0], h: [-0.1, 0], near: [s * 4.6, 1.2, -4.9 * k], far: [-s * 4.6, 1.2, -4.9 * k], nf: [s * 2.3, 1.5, 5.2 * k + Sh, 1], ff: [-s * 2.3, 1.5, 5.2 * k + Sh, 1] }],
      [0.72, { p: [0, up + 0.3, 2.6 * k], r: [-0.3, 0, 0], c: [0.55, -s * 0.1, 0], h: [0.1, 0], near: 'knee', far: [-s * 4.4, 1.6, -3.6 * k], nf: [s * 2.5, 0, -2.8 * k], ff: [-s * 2.3, 1.5, 2.6 * k + Sh, 1] }],
      [0.88, { p: [0, L * 0.84, 1.2], r: [-0.3, 0, 0], c: [0.4, 0, 0], h: [0.1, 0], near: 'thigh', far: [-s * 6, L * 0.95, -2.4], nf: [s * 2.4, 0, -2.4 * k], ff: [-s * 2.3, 0.6, 2.6 * k] }],
    ];
  },
  // lying on the side opposite s: up on that elbow, sat on the hip, round onto a knee
  side: (B, s) => {
    const L = B.legLen, T = B.thighLen, Sh = B.shinLen, k = L / 12, up = T + B.shinD / 2;
    return [
      [0.26, { p: [s * 0.6, 2.9, 4.4 * k], r: [-0.12, 0, s * 1.0], c: [0.3, -s * 0.25, s * 0.55], h: [0.1, 0], near: [-s * 2.2, 1.3, -3.6 * k], far: [-s * 7.4, 1.3, 1.6 * k], nf: [s * 7, 1.6, 4.2 * k, 0.5], ff: [s * 6, 1.4, 7.4 * k, 0.5] }],
      [0.5, { p: [s * 0.8, 2.8, 3.8 * k], r: [-0.2, 0, s * 0.34], c: [0.35, -s * 0.2, s * 0.3], h: [0.1, 0], near: [s * 1.8, 1.3, -4.2 * k], far: [-s * 5.8, 1.2, 1.2 * k], nf: [s * 5.6, 1.5, 6.6 * k, 0.6], ff: [s * 4.6, 1.5, 9 * k, 0.6] }],
      [0.74, { p: [0, up + 0.3, 2.6 * k], r: [-0.3, 0, 0], c: [0.55, -s * 0.1, 0], h: [0.1, 0], near: 'knee', far: [-s * 4.4, 1.6, -3.6 * k], nf: [s * 2.5, 0, -2.8 * k], ff: [-s * 2.3, 1.5, 2.6 * k + Sh, 1] }],
      [0.88, { p: [0, L * 0.84, 1.2], r: [-0.3, 0, 0], c: [0.4, 0, 0], h: [0.1, 0], near: 'thigh', far: [-s * 6, L * 0.95, -2.4], nf: [s * 2.4, 0, -2.4 * k], ff: [-s * 2.3, 0.6, 2.6 * k] }],
    ];
  },
};

// ------------------------------------------------------------------------------------------------- one body going down and up
export class Fall {
  constructor(model) {
    this.m = model;
    this.on = false;                    // the pose is this module's
    this.w = 0;                         // ... and how much of it (giving it back as they stand)
    this.kind = 0;                      // 1 knocked down, 2 out cold, 3 dead
    this.last = null;                   // the last blow
    this.E = new Ends(); this.E0 = new Ends();
    this.seed = 1;
  }

  _rnd() { this.seed = (this.seed * 16807) % 2147483647; return this.seed / 2147483647; }

  // a blow landed (reactions.js hit's own q, with its class): what takes them down, if they go; a body already down jerks
  hit(q) {
    this.last = { t: this.m.t, part: q.part, f: q.f, u: q.u, v: q.v, dir: q.dir || [0, 0], sev: q.sev ?? 0.4, cls: classOf(q.dt, q.a, q.sev ?? 0.4), g: q.g ?? 0.4 };
    if (this.X && this.on && !this.up) this._struck(this.last);
  }

  // ---------------------------------------------------------------------------------------------- built once per body
  _make() {
    const m = this.m, B = m.B, S = m.s;
    this.B = B; this.S = S;
    this.X = new Float64Array(NP * 3); this.P = new Float64Array(NP * 3); this.r3 = new Float64Array(NP * 3);
    this.con = new Float32Array(NP); this.cn = new Float32Array(NP * 3); this.dry = new Uint8Array(NP);
    this.iw = MASS.map((x) => 1 / x);
    const d2 = B.armD / 2;
    this.R = [B.hipsD / 2, B.hipsD / 2, B.waistD / 2, 0, B.chestD / 2, Math.max(d2, B.chestD / 2 - 0.2), Math.max(d2, B.chestD / 2 - 0.2), 1.4, 0, 3.9 * (B.headK || 1), d2, d2, d2, d2,
      Math.max(B.legD, B.shinD) / 2, Math.max(B.legD, B.shinD) / 2, B.shinD / 2, B.shinD / 2].map((r) => r * S);
    // the lengths: measured on the skeleton standing at rest
    const p = new Float64Array(NP * 3), a = posed(B, POSTURES.stand, p);
    const len = (i, k) => Math.hypot(a[i * 3] - a[k * 3], a[i * 3 + 1] - a[k * 3 + 1], a[i * 3 + 2] - a[k * 3 + 2]) * S;
    this.rigid = [...PELVIS, ...CHEST, ...BONES].map(([i, k]) => [i, k, len(i, k)]);
    this.bones = BONES.map(([i, k]) => [i, k]).concat([[HL, PT], [HR, PT], [CB, SL], [CB, SR], [CB, NK], [PT, NK]]);
    // how far things go: [a, b, no closer than, no farther than] - the back bent double and arched, sideways; the neck; the
    // thighs up to the belly, back, apart and across; the elbows; knees and feet beside one another; and nothing through the body
    const T = B.thighLen, bh = B.hipsH / 2 + B.waistH + B.chestH / 2;
    const px = (v) => v * S, up2 = Math.hypot(this._d(a, SL, HL), 0);
    this.lims = [
      [CF, PF, px(bh * 0.3), px(bh * 1.27)], [SL, HL, px(up2 * 0.74), 9], [SR, HR, px(up2 * 0.74), 9],
      [HD, CB, px(this._d(a, HD, CB) * 0.86), 9], [HD, CF, px(this._d(a, HD, CF) * 0.72), 9],
      [KL, PF, px(2.6 * T / 6), px(this._d(a, KL, PF) * 1.08)], [KR, PF, px(2.6 * T / 6), px(this._d(a, KR, PF) * 1.08)],
      [KL, HR, px(B.legX * 2 + (this._d(a, KL, HR) - B.legX * 2) * 0.35), px(this._d(a, KL, HR) * 1.32)], [KR, HL, px(B.legX * 2 + (this._d(a, KR, HL) - B.legX * 2) * 0.35), px(this._d(a, KR, HL) * 1.32)],
      [SL, GL, px((B.upperArm + B.lowerArm) * 0.3), 9], [SR, GR, px((B.upperArm + B.lowerArm) * 0.3), 9],
      [HL, AL, px(B.legLen * 0.36), 9], [HR, AR, px(B.legLen * 0.36), 9],
      [KL, KR, px(B.legX * 1.3), 9], [AL, AR, px(B.shinW * 0.7), 9],
      [EL, CF, 0, px(this._d(a, EL, CF) * 1.3)], [ER, CF, 0, px(this._d(a, ER, CF) * 1.3)],
      // (the arms and the thighs lie on the trunk, not in it)
      [EL, CB, px(B.chestW / 2 + d2 * 0.6), 9], [ER, CB, px(B.chestW / 2 + d2 * 0.6), 9], [EL, PT, px(B.waistW / 2 + d2 * 0.6), 9], [ER, PT, px(B.waistW / 2 + d2 * 0.6), 9],
      [GL, CB, px(B.chestD / 2 + d2), 9], [GR, CB, px(B.chestD / 2 + d2), 9], [GL, PT, px(B.waistD / 2 + d2), 9], [GR, PT, px(B.waistD / 2 + d2), 9], [GL, NK, px(2.6), 9], [GR, NK, px(2.6), 9],
      [GL, HD, px(4.6 * (B.headK || 1)), 9], [GR, HD, px(4.6 * (B.headK || 1)), 9], [EL, HD, px(4.4 * (B.headK || 1)), 9], [ER, HD, px(4.4 * (B.headK || 1)), 9],
      [KL, HD, px(5.4), 9], [KR, HD, px(5.4), 9], [GL, KL, px(2.6), 9], [GR, KR, px(2.6), 9], [GL, KR, px(2.6), 9], [GR, KL, px(2.6), 9],
    ];
    // the muscles' lengths in each posture (worked out as one is first wanted)
    this.plen = {}; this.len = new Float64Array(NM); this.kg = new Float32Array(NG); this.dg = new Float32Array(NG);
    this.hands = [null, null];
  }

  _d(a, i, k) { return Math.hypot(a[i * 3] - a[k * 3], a[i * 3 + 1] - a[k * 3 + 1], a[i * 3 + 2] - a[k * 3 + 2]); }

  _lens(name) {
    let l = this.plen[name];
    if (!l) {
      // (made to fit this body first: a posture its limits won't let it into is one it would fight itself over)
      const X = this.X, P = this.P, p = this.X = posed(this.B, POSTURES[name], new Float64Array(NP * 3));
      for (let i = 0; i < NP * 3; i++) p[i] *= this.S;
      this.P = Float64Array.from(p);
      for (let it = 0; it < 80; it++) this._hold();
      l = this.plen[name] = MUSC.map(([i, k]) => this._d(p, i, k));
      this.X = X; this.P = P;
    }
    return l;
  }

  hush(secs = 0.6) { this.hushed = this.t + secs; }

  // Where they have come to lie: x and z in the world of their hips, neck, head, elbows, hands, knees and feet (left before
  // right) - or null: they are still going down, or on their way up.  (The server only knows which way they went, and whoever
  // goes to them wants to kneel where they are: index.js _lying, ai/aftermath.py)
  lies() {
    if (!this.on || this.up || !(this.lain > 0.3)) return null;
    const o = []; for (const i of [PT, NK, HD, EL, ER, GL, GR, KL, KR, AL, AR]) o.push(+(this.A[0] + this.X[i * 3]).toFixed(2), +(this.A[2] + this.X[i * 3 + 2]).toFixed(2));
    return o;
  }

  // ---------------------------------------------------------------------------------------------- the beginning
  // dn: [how, for how long already, for how long still, which way (the world's heading, radians; null: anyhow)]
  _begin(dn, s, ctx) {
    const m = this.m;
    if (!this.X || this.B !== m.B) this._make();
    const wp = ctx.worldPos, S = this.S;
    this.A = [wp ? wp.x : 0, wp ? wp.y : 0, wp ? wp.z : 0];
    this.yaw = s.yaw || 0;
    this.on = true; this.w = 1; this.up = null; this.t = 0; this.acc = 0; this.asleep = false; this.still = 0; this.lain = -1; this.thud = 0; this.hushed = -1;
    this.kind = dn[0]; this.id = s.id; this.box = null; this.gp = null; this.wound = null; this.hx = 0; this.lost = 0;
    const L = this.last, recent = L && m.t - L.t < 0.9 ? L : null;
    const way = Number.isFinite(dn[3]) ? dn[3] : null;
    this.seed = 1 + Math.floor(Math.abs((way ?? 0) * 7919 + ((m.app && m.app.seed) || 7) * 131 + (recent ? m.t * 977 : 0))) % 2147483000;
    for (let i = 0; i < 4; i++) this._rnd();
    // (as they lay, if this is a body made again)
    const old = LAIN.get(s.id);
    if (!recent && old && old.kind >= 2 && this.kind === old.kind && Math.hypot(old.A[0] - this.A[0], old.A[1] - this.A[1], old.A[2] - this.A[2]) < 2.5) {
      this.A = old.A.slice(); this.X.set(old.X); this.P.set(old.X); this.hx = old.hx; this.kg.fill(0); this.style = FALLS.drop; this.t = 9; this.lain = 3;
      this._run(0.25, s, ctx, true);
      this.asleep = true;
      return;
    }
    // from however they stand, moving as they moved
    const fresh = dn[1] < 1.2 && this.m._drawn;
    if (fresh) readRig(m.j, m.B, m.root, S, this.r3); else { posed(m.B, POSTURES.stand, this.r3); for (let i = 0; i < NP; i++) this.r3[i * 3 + 1] += m.B.legLen; }
    const c = Math.cos(this.yaw), n = Math.sin(this.yaw);
    for (let i = 0; i < NP; i++) {
      const x = this.r3[i * 3] * S, y = this.r3[i * 3 + 1] * S, z = this.r3[i * 3 + 2] * S;
      this.X[i * 3] = x * c + z * n; this.X[i * 3 + 1] = y + 0.004; this.X[i * 3 + 2] = -x * n + z * c;
    }
    for (let i = 0; i < NM; i++) this.len[i] = this._d(this.X, MUSC[i][0], MUSC[i][1]);
    this.dg.fill(0);
    // which way: the blow's; else what the server says; else anyhow
    let dx = 0, dz = 0;
    if (recent && Math.hypot(recent.dir[0], recent.dir[1]) > 0.1) { dx = recent.dir[0]; dz = recent.dir[1]; } else {
      const a = way !== null ? way : this._rnd() * TAU;
      dx = -Math.sin(a); dz = -Math.cos(a);
    }
    const dl = Math.hypot(dx, dz) || 1; dx /= dl; dz /= dl;
    const fw = -dx * n - dz * c, rt = dx * c - dz * n;                                   // (in their own frame: ahead, to the right)
    const q = recent || { part: 'chest', f: fw > 0.3 ? 1 : 0, cls: 'blunt', sev: 0.5, g: 0.4, u: 0.5, v: 0.5, dir: [dx, dz] };
    this.q = q;
    const alive = this.kind === 1, r = this._rnd();
    const name = s.fi && alive ? 'trip' : !recent ? (this.kind === 2 ? (r < 0.6 ? 'fold' : 'drop') : r < 0.4 ? 'fold' : r < 0.7 ? 'back' : 'knees') : pickFall(q.cls, q.part, q.f, alive, r);
    this.style = FALLS[name]; this.styleName = name;
    this.side = q.part && q.part.startsWith('l_') ? -1 : q.part && q.part.startsWith('r_') ? 1 : (q.f === 1 ? (q.u < 0.5 ? -1 : 1) : (q.u < 0.5 ? 1 : -1));
    this.dir = [dx, dz]; this.fw = fw; this.rt = rt;
    this._throw(q, dx, dz, s, recent);
    this.prog = alive ? pickGround(q.cls, q.part, q.g, q.sev, this._rnd()) : null;
    this.wound = q.part ? { part: q.part, f: q.f ?? 0, u: q.u ?? 0.5, v: q.v ?? 0.5 } : null;
    this.hx = (this._rnd() - 0.5) * 1.1;
    this.sideways = this._rnd() < 0.75 ? this.side : -this.side;                          // (the side they curl up on: the hurt one kept up, mostly)
    this.shakeT = (q.cls === 'shock' || q.cls === 'neural') ? 1.1 + q.sev * 1.2 : 0;
    this.roll = 0;
    // someone found lying there: all of it at once
    if (!fresh) { this._run(alive ? Math.min(2.2, 1 + dn[1]) : 3.4, s, ctx, true); if (!alive) this.asleep = true; }
  }

  // the push of it, into the points: their own speed, and the blow's, most where it landed
  _throw(q, dx, dz, s, recent) {
    const st = this.style, S = this.S, X = this.X, P = this.P, h = STEP_H;
    const at = { head: HD, neck: NK, chest: CF, back: CB, abdomen: PT, pelvis: HL, buttocks: HR, l_upper_arm: SL, r_upper_arm: SR, l_forearm: EL, r_forearm: ER, l_hand: GL, r_hand: GR,
      l_thigh: KL, r_thigh: KR, l_shin: AL, r_shin: AR, l_foot: AL, r_foot: AR }[q.part] ?? CF;
    const V = st.v * (0.45 + 0.75 * q.sev) * (recent ? 1 : 0.6) * clamp(1.75 / (this.m.dims.H || 1.75), 0.8, 1.5);
    const sg = 5.5 * S, w0 = s.speed > 0.3 && s.mv ? s.mv : null, n = Math.sin(this.yaw), c = Math.cos(this.yaw);
    const mx = w0 ? w0[1] * c - w0[0] * n : 0, mz = w0 ? -w0[1] * n - w0[0] * c : 0;
    for (let i = 0; i < NP; i++) {
      const d = this._d(X, i, at), k = Math.exp(-d * d / (2 * sg * sg)), hgt = clamp(X[i * 3 + 1] / (this.m.dims.H * 0.9));
      let v = V * (0.3 * hgt + 0.85 * k), vy = (st.up || 0) * V * 0.4 * (0.4 + k);
      let vx = dx * v + mx, vz = dz * v + mz;
      if (st.turn) {                                                                  // turned by it: about the upright, the struck side back
        const cx = X[PT * 3], cz = X[PT * 3 + 2], w = -this.side * Math.sign(-this.fw || 1) * st.turn * hgt * (0.5 + 0.5 * q.sev);
        vx += (X[i * 3 + 2] - cz) * w; vz -= (X[i * 3] - cx) * w;
      }
      if (st.sweep && (i === (this.side < 0 ? AL : AR) || i === (this.side < 0 ? KL : KR))) { const f = i >= AL ? 1 : 0.6; vx += dx * st.sweep * f; vz += dz * st.sweep * f; vy += 0.7 * f; }
      P[i * 3] = X[i * 3] - vx * h; P[i * 3 + 1] = X[i * 3 + 1] - vy * h; P[i * 3 + 2] = X[i * 3 + 2] - vz * h;
    }
  }

  // struck again lying there: it jerks
  _struck(q) {
    const at = { head: HD, neck: NK, chest: CF, back: CB, abdomen: PT, pelvis: HL, buttocks: HR, l_upper_arm: SL, r_upper_arm: SR, l_forearm: EL, r_forearm: ER, l_hand: GL, r_hand: GR,
      l_thigh: KL, r_thigh: KR, l_shin: AL, r_shin: AR, l_foot: AL, r_foot: AR }[q.part] ?? CF;
    const V = (0.7 + 1.6 * q.sev) * (FALLS.back.v / 2.1), sg = 4.5 * this.S, X = this.X, P = this.P;
    for (let i = 0; i < NP; i++) {
      const d = this._d(X, i, at), k = Math.exp(-d * d / (2 * sg * sg));
      P[i * 3] -= q.dir[0] * V * k * STEP_H; P[i * 3 + 2] -= q.dir[1] * V * k * STEP_H; P[i * 3 + 1] -= V * 0.5 * k * STEP_H;
    }
    this.asleep = false; this.still = 0;
    if (this.kind === 1) { this.wound = { part: q.part, f: q.f ?? 0, u: q.u ?? 0.5, v: q.v ?? 0.5 }; this.prog = pickGround(q.cls, q.part, q.g, q.sev, this._rnd()); this.lain = 0; }
    if (q.cls === 'shock' || q.cls === 'neural') this.shakeT = 0.8 + q.sev;
  }

  // ---------------------------------------------------------------------------------------------- what the muscles do now
  _muscles(dt) {
    const st = this.style, t = this.t, kg = this.kg, alive = this.kind === 1;
    const near = this.side < 0 ? G_LEGL : G_LEGR, far = near === G_LEGL ? G_LEGR : G_LEGL;
    const F = (p, k) => k * fade(t, p[0], p[1]);
    const lk = st.stiff ? 0.6 : 0.42;
    kg[near] = F(st.near || st.legs, lk); kg[far] = F(st.legs, lk);
    kg[G_HIPL] = kg[G_HIPR] = F(st.hips, st.stiff ? 0.5 : 0.22); kg[G_BACK] = F(st.back, st.stiff ? 0.6 : 0.3);
    if (st.near) kg[near === G_LEGL ? G_HIPL : G_HIPR] *= fade(t, 0, 0.12);
    kg[G_NECK] = F(st.neck, st.stiff ? 0.5 : 0.18); kg[G_ARML] = kg[G_ARMR] = F(st.arms, st.stiff ? 0.45 : 0.06);
    this.hands[0] = this.hands[1] = null;
    // lying: how long since the trunk came to the ground
    const down = this.con[PT] + this.con[HL] + this.con[HR] > 0 || (this.con[SL] + this.con[SR] + this.con[CB] > 0 && t > 0.3);
    if (this.lain < 0) { if ((down && t > 0.25) || t > 2.4) this.lain = 0; } else this.lain += dt;
    // (once they lie there what held them up lets go: what they do then is drawn, not held)
    const dg = this.dg;
    dg.fill(0); this.side_ = 0;
    if (this.lain >= 0) { const k = clamp(1 - this.lain / 0.15); for (let g = 0; g < NG; g++) kg[g] *= st.stiff && this.lain < 0.5 ? 1 : k; }
    if (!alive) return;
    const k0 = this.lain < 0 ? 0 : clamp(this.lain / 0.35);
    if (k0 > 0 && this.prog) {
      const P = GROUND[this.fire ? 'roll' : this.t < this.hushed ? 'still' : this.prog] || GROUND.clutch, T = P[P.length - 1][0] + 1.0;
      const u = this.lain % T;
      let e = P[0];
      for (const x of P) if (u >= x[0]) e = x;
      const L = this._lens(e[1]), kk = e[2] * k0, a = 1 - Math.exp(-dt * e[3]);
      // (the breath and the pain of it go through them: never quite the same)
      const wob = 1 + 0.035 * Math.sin(this.t * 5.1) + 0.02 * Math.sin(this.t * 8.7 + 1);
      for (let i = 0; i < NM; i++) this.len[i] += (L[i] * wob - this.len[i]) * a;
      for (let g = 0; g < NG; g++) dg[g] = kk;
      if (e[5]) this.side_ = e[5] * k0 * (this.sideways || 1);
      this._reachFor(e[4], k0);
    } else if (this.lain < 0 && st.reach) {
      // the ground coming up: the hands go out for it, on the side they fall to
      const k = st.reach * smooth((t - 0.1) / 0.2) * 0.1;
      if (k > 0.003) for (let h = 0; h < 2; h++) {
        const i = h ? SR : SL, X = this.X, vx = X[i * 3] - this.P[i * 3], vz = X[i * 3 + 2] - this.P[i * 3 + 2], vl = Math.hypot(vx, vz) || 1;
        const o = this.gp || (this.gp = [new THREE.Vector3(), new THREE.Vector3()]), g = o[h];
        g.set(vx / vl * 5 * this.S, this._floorUnder(i) + this.R[GL] - X[i * 3 + 1], vz / vl * 5 * this.S);
        this.hands[h] = [g, k, h ? ON_SR : ON_SL];
      }
    }
  }

  // the ground (or whatever is there) under a point, as far as the boxes about them say
  _floorUnder(i) {
    const X = this.X, x = X[i * 3], y = X[i * 3 + 1], z = X[i * 3 + 2];
    let top = -9;
    if (this.box) for (const b of this.box) if (x > b[0] && x < b[3] && z > b[2] && z < b[5] && b[4] <= y + 0.05 && b[4] > top) top = b[4];
    return top > -9 ? top : y - 1;
  }

  // the hands to where it hurts
  _reachFor(what, k0) {
    if (!what) return;
    const W = this.wound, o = this.gp || (this.gp = [new THREE.Vector3(), new THREE.Vector3()]), m = this.m, S = this.S;
    if (what === 'wound' && !W) what = 'belly';
    const place = what === 'head' ? { part: 'head', f: 0, u: 0.5, v: 0.4 } : what === 'belly' ? { part: 'abdomen', f: 0, u: 0.5, v: 0.4 } : W;
    const onL = place.part.startsWith('l_') && /arm|hand/.test(place.part), onR = place.part.startsWith('r_') && /arm|hand/.test(place.part);
    for (let h = 0; h < 2; h++) {
      if ((h === 0 && onL) || (h === 1 && onR)) continue;                                  // (an arm can't hold itself)
      const p = m.skinPoint(place, o[h], _v3);
      if (!p) continue;
      p.addScaledVector(_v3, 1.35 * S);
      if (what === 'head' || !(onL || onR)) {
        const jn = what === 'head' ? 'head' : 'chest';
        _v2.set((h ? 1 : -1) * (what === 'head' ? 2.4 : 0.9) * S, (h ? 0.7 : -0.5) * S, 0).applyQuaternion(m.j[jn].getWorldQuaternion(_q3));
        p.add(_v2);
      }
      const on = placeOn(place.part), X = this.X;
      p.x -= this.A[0]; p.y -= this.A[1]; p.z -= this.A[2];
      for (const i of on) { p.x -= X[i * 3] / on.length; p.y -= X[i * 3 + 1] / on.length; p.z -= X[i * 3 + 2] / on.length; }
      this.hands[h] = [p, 0.07 * k0, on];
    }
  }

  // ---------------------------------------------------------------------------------------------- a step of it
  _run(dt, s, ctx, quick) {
    this.acc += Math.min(dt, quick ? 9 : 0.1);
    const h = STEP_H;
    this._gather(ctx, true);
    let n = 0;
    while (this.acc >= h) {
      this.acc -= h; this.t += h; n++;
      if (quick ? n % 6 === 1 : n === 1) { this._muscles(quick ? h * 6 : Math.min(dt, 0.1)); if (quick && n > 1) this.hands[0] = this.hands[1] = null; }
      if (n % 12 === 0) this._gather(ctx, false);
      this._step(h, quick ? 6 : ITER);
    }
    // anything gone wrong (nothing here should): back to the plain way of lying
    let bad = false;
    for (let i = 0; i < NP * 3; i++) if (!Number.isFinite(this.X[i])) bad = true;
    if (bad) { this.on = false; this.dead = true; }
  }

  // the boxes of the world about them, kept until they move out of what was looked at
  _gather(ctx, force) {
    const X = this.X;
    let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9;
    for (let i = 0; i < NP; i++) { const x = X[i * 3], y = X[i * 3 + 1], z = X[i * 3 + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z; }
    const b = this.bb;
    if (!force && this.box && b && x0 > b[0] + 0.3 && x1 < b[3] - 0.3 && y0 > b[1] + 0.3 && z0 > b[2] + 0.3 && z1 < b[5] - 0.3) return;
    if (force && this.box && b && x0 > b[0] + 0.3 && x1 < b[3] - 0.3 && y0 > b[1] + 0.3 && z0 > b[2] + 0.3 && z1 < b[5] - 0.3 && this.t - this.boxT < 0.5) return;
    this.boxT = this.t;
    const g = 0.75, A = this.A, B = this.bb = [x0 - g, y0 - g, z0 - g, x1 + g, y1 + 0.3, z1 + g];
    if (ctx.boxes) {
      const l = ctx.boxes(B[0] + A[0], B[1] + A[1], B[2] + A[2], B[3] + A[0], B[4] + A[1], B[5] + A[2]);
      this.box = l.map((k) => [k[0] - A[0], k[1] - A[1], k[2] - A[2], k[3] - A[0], k[4] - A[1], k[5] - A[2]]);
    } else this.box = [[-99, -2, -99, 99, 0, 99]];
    if (ctx.wet) for (let i = 0; i < NP; i++) this.dry[i] = ctx.wet(X[i * 3] + A[0], X[i * 3 + 1] + A[1], X[i * 3 + 2] + A[2]) ? 0 : 1; else this.dry.fill(1);
  }

  _step(h, iters) {
    const X = this.X, P = this.P, W = this.iw, st = this.style, t = this.t;
    // the bones' own drag: a body is not a rag - what moves about a joint soon stops
    const lies = this.lain >= 0, beta = 1 - Math.exp(-h * (lies ? 12 : 5));
    for (const [i, k] of this.bones) {
      const a = i * 3, b = k * 3, s = W[i] + W[k];
      for (let c = 0; c < 3; c++) {
        const dv = ((X[b + c] - P[b + c]) - (X[a + c] - P[a + c])) * beta;
        P[a + c] -= dv * W[i] / s; P[b + c] += dv * W[k] / s;
      }
    }
    // moving on, falling
    const air = Math.exp(-h * (lies ? 1.6 : 0.5)), wat = Math.exp(-h * 3.2), g = -11.5 * h * h, cap = (lies && this.lain > 0.3 && !this.fire ? 3.2 : 9) * h;
    const shake = this.shakeT > 0 ? Math.min(1, this.shakeT) * 0.0011 * (st.stiff && t < 1 ? 1.2 : 1) : 0;
    if (this.shakeT > 0) this.shakeT -= h;
    for (let i = 0; i < NP; i++) {
      const a = i * 3, dry = this.dry[i], d = dry ? air : wat;
      for (let c = 0; c < 3; c++) {
        let v = (X[a + c] - P[a + c]) * d;
        if (v > cap) v = cap; else if (v < -cap) v = -cap;                                // (nothing here moves faster than 9 m/s; lying there, 3)
        P[a + c] = X[a + c];
        X[a + c] += v + (c === 1 ? (dry ? g : g * 0.12) : 0);
      }
      if (shake) { X[a] += (this._rnd() - 0.5) * 2 * shake; X[a + 1] += (this._rnd() - 0.5) * 2 * shake; X[a + 2] += (this._rnd() - 0.5) * 2 * shake; }
    }
    // rolling over and over (burning): turned about the body's own length
    if (this.fire && this.lain > 0) this._spin(6.2 * h * clamp(this.lain * 2.5) * clamp(Math.sin(this.lain * 2.1) * 2.5, -1, 1), 0.15);
    // kept upright on the knees for a moment before they go over
    if (st.kneel && this.lain < 0 && t < st.kneel && (this.con[KL] || this.con[KR])) {
      const k = 0.02, mx = (X[KL * 3] + X[KR * 3]) / 2, mz = (X[KL * 3 + 2] + X[KR * 3 + 2]) / 2;
      for (const i of [NK, CB, HD]) { X[i * 3] += (mx - X[i * 3]) * k; X[i * 3 + 2] += (mz - X[i * 3 + 2]) * k; }
    }
    // what they are drawn to do, softly: the posture, the hands to the hurt, over onto a side
    for (let k = 0; k < NM; k++) {
      const m = MUSC[k], s = this.dg[m[2]];
      if (s > 0.0005) this._dist(m[0], m[1], this.len[k], s);
    }
    for (let hnd = 0; hnd < 2; hnd++) if (this.hands[hnd]) this._pull(hnd ? GR : GL, this.hands[hnd]);
    if (this.side_) this._turnOver(h);
    this.con.fill(0);
    for (let it = 0; it < iters; it++) {
      for (let k = 0; k < NM; k++) {
        const m = MUSC[k], s = this.kg[m[2]];
        if (s > 0.002) this._dist(m[0], m[1], this.len[k], s);
      }
      this._hold();
      if (it === 0) this._face();
      this._collide(it === iters - 1);
    }
    this._ground(h);
  }

  // what a skeleton is, once over
  _hold() {
    for (const [i, k, lo, hi] of this.lims) this._lim(i, k, lo, hi);
    this._twist();
    this._knee(HL, KL, AL); this._knee(HR, KR, AR);
    for (const [i, k, r] of this.rigid) this._dist(i, k, r, 1);
  }

  // the whole of them turned about the length of their body (w: radians), and carried along as something round rolls (r: how
  // round, m). Moved, not thrown: it leaves no speed in them
  _spin(w, r = 0) {
    const X = this.X, P = this.P, ax = _v.set(X[NK * 3] - X[PT * 3], X[NK * 3 + 1] - X[PT * 3 + 1], X[NK * 3 + 2] - X[PT * 3 + 2]).normalize();
    let cx = 0, cy = 0, cz = 0, cm = 0;
    for (let i = 0; i < NP; i++) { const m = MASS[i]; cx += X[i * 3] * m; cy += X[i * 3 + 1] * m; cz += X[i * 3 + 2] * m; cm += m; }
    cx /= cm; cy /= cm; cz /= cm;
    for (let i = 0; i < NP; i++) {
      const a = i * 3, dx = X[a] - cx, dy = X[a + 1] - cy, dz = X[a + 2] - cz;
      const mx = (ax.y * dz - ax.z * dy) * w - ax.z * w * r, my = (ax.z * dx - ax.x * dz) * w, mz = (ax.x * dy - ax.y * dx) * w + ax.x * w * r;
      X[a] += mx; X[a + 1] += my; X[a + 2] += mz; P[a] += mx; P[a + 1] += my; P[a + 2] += mz;
    }
  }

  // over onto a side, to curl up on it (side_: which, and how much they want to)
  _turnOver(h) {
    const X = this.X, l = Math.hypot(X[SR * 3] - X[SL * 3], X[SR * 3 + 1] - X[SL * 3 + 1], X[SR * 3 + 2] - X[SL * 3 + 2]) || 1;
    const up = (X[SR * 3 + 1] - X[SL * 3 + 1]) / l, want = Math.sign(this.side_) * 0.85, d = clamp((want - up) * 1.6, -1, 1);
    // (turned about the spine toward the neck: the right shoulder rises lying on the back with a turn one way, on the face the other)
    const z = this._chestUp();
    this._spin(d * (z >= 0 ? 1 : -1) * Math.abs(this.side_) * 2.2 * h);
  }

  // how far the breast faces up (1 on the back, -1 on the face)
  _chestUp() {
    const X = this.X, rx = X[SR * 3] - X[SL * 3], rz = X[SR * 3 + 2] - X[SL * 3 + 2], ry = X[SR * 3 + 1] - X[SL * 3 + 1], ux = X[NK * 3] - X[CB * 3], uz = X[NK * 3 + 2] - X[CB * 3 + 2], uy = X[NK * 3 + 1] - X[CB * 3 + 1];
    const zx = ry * uz - rz * uy, zy = rz * ux - rx * uz, zz = rx * uy - ry * ux;
    return -zy / (Math.hypot(zx, zy, zz) || 1);
  }

  // a hand drawn to a place on the body (g: [how far off the middle of the points that carry it, how hard, those points]): they
  // are drawn to it as much - a body pulls on itself, and goes nowhere by it
  _pull(i, g) {
    const X = this.X, W = this.iw, pts = g[2], n = pts.length, a = i * 3;
    let cx = 0, cy = 0, cz = 0, w = 0;
    for (const p of pts) { cx += X[p * 3]; cy += X[p * 3 + 1]; cz += X[p * 3 + 2]; w += W[p]; }
    let dx = cx / n + g[0].x - X[a], dy = cy / n + g[0].y - X[a + 1], dz = cz / n + g[0].z - X[a + 2];
    const f = g[1] / (W[i] + w / (n * n)) * Math.min(1, 5 * this.S / (Math.hypot(dx, dy, dz) || 1));
    dx *= f; dy *= f; dz *= f;
    X[a] += dx * W[i]; X[a + 1] += dy * W[i]; X[a + 2] += dz * W[i];
    for (const p of pts) { const b = p * 3, k = W[p] / n; X[b] -= dx * k; X[b + 1] -= dy * k; X[b + 2] -= dz * k; }
  }

  _dist(i, k, rest, s) {
    const X = this.X, a = i * 3, b = k * 3, dx = X[b] - X[a], dy = X[b + 1] - X[a + 1], dz = X[b + 2] - X[a + 2];
    const d = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (d < 1e-7) return;
    const wi = this.iw[i], wk = this.iw[k], f = (d - rest) / d * s / (wi + wk);
    X[a] += dx * f * wi; X[a + 1] += dy * f * wi; X[a + 2] += dz * f * wi;
    X[b] -= dx * f * wk; X[b + 1] -= dy * f * wk; X[b + 2] -= dz * f * wk;
  }

  _lim(i, k, lo, hi) {
    const X = this.X, a = i * 3, b = k * 3, dx = X[b] - X[a], dy = X[b + 1] - X[a + 1], dz = X[b + 2] - X[a + 2];
    const d2 = dx * dx + dy * dy + dz * dz;
    if (d2 < lo * lo) this._dist(i, k, lo, 0.7); else if (d2 > hi * hi) this._dist(i, k, hi, 0.7);
  }

  // the shoulders turn against the hips only so far
  _twist() {
    const X = this.X, ux = X[NK * 3] - X[PT * 3], uy = X[NK * 3 + 1] - X[PT * 3 + 1], uz = X[NK * 3 + 2] - X[PT * 3 + 2], ul = Math.hypot(ux, uy, uz) || 1;
    const nx = ux / ul, ny = uy / ul, nz = uz / ul;
    let ax = X[SR * 3] - X[SL * 3], ay = X[SR * 3 + 1] - X[SL * 3 + 1], az = X[SR * 3 + 2] - X[SL * 3 + 2], d = ax * nx + ay * ny + az * nz;
    ax -= nx * d; ay -= ny * d; az -= nz * d;
    let bx = X[HR * 3] - X[HL * 3], by = X[HR * 3 + 1] - X[HL * 3 + 1], bz = X[HR * 3 + 2] - X[HL * 3 + 2];
    d = bx * nx + by * ny + bz * nz; bx -= nx * d; by -= ny * d; bz -= nz * d;
    const cx = by * az - bz * ay, cy = bz * ax - bx * az, cz = bx * ay - by * ax;
    const an = Math.atan2(cx * nx + cy * ny + cz * nz, ax * bx + ay * by + az * bz), lim = 0.75;
    if (Math.abs(an) <= lim) return;
    // (two couples, as strong as one another: the shoulders one way, the hips the other)
    const e = (an - Math.sign(an) * lim) * 0.3, la = Math.hypot(ax, ay, az) || 1, lb = Math.hypot(bx, by, bz) || 1;
    const wa = this.iw[SL], wb = this.iw[HL], ia = wa * 2 / (la * la), ib = wb * 2 / (lb * lb), T = e / (ia + ib);
    const fa = -T * ia / 2, fb = T * ib / 2;
    const tax = ny * az - nz * ay, tay = nz * ax - nx * az, taz = nx * ay - ny * ax, tbx = ny * bz - nz * by, tby = nz * bx - nx * bz, tbz = nx * by - ny * bx;
    const add = (i, x, y, z, k) => { X[i * 3] += x * k; X[i * 3 + 1] += y * k; X[i * 3 + 2] += z * k; };
    add(SR, tax, tay, taz, fa); add(SL, tax, tay, taz, -fa); add(HR, tbx, tby, tbz, fb); add(HL, tbx, tby, tbz, -fb);
  }

  // a knee bends one way: the shin goes back, and only a little to the side
  _knee(h, k, a) {
    const X = this.X, H = h * 3, K = k * 3, N = a * 3;
    let ux = X[K] - X[H], uy = X[K + 1] - X[H + 1], uz = X[K + 2] - X[H + 2]; const ul = Math.hypot(ux, uy, uz) || 1; ux /= ul; uy /= ul; uz /= ul;
    let rx = X[HR * 3] - X[HL * 3], ry = X[HR * 3 + 1] - X[HL * 3 + 1], rz = X[HR * 3 + 2] - X[HL * 3 + 2]; const rl = Math.hypot(rx, ry, rz) || 1; rx /= rl; ry /= rl; rz /= rl;
    let bx = uy * rz - uz * ry, by = uz * rx - ux * rz, bz = ux * ry - uy * rx; const bl = Math.hypot(bx, by, bz);
    if (bl < 0.25) return;
    const sure = Math.min(1, (bl - 0.25) / 0.35), most = 0.22 * this.S;                    // (a thigh along the hips has no back to speak of)
    bx /= bl; by /= bl; bz /= bl;
    const vx = X[N] - X[K], vy = X[N + 1] - X[K + 1], vz = X[N + 2] - X[K + 2], L = Math.hypot(vx, vy, vz) || 1;
    // (a force on the foot, one on the hip, and both against the knee between them: nothing of it left over)
    const wh = this.iw[h], wk = this.iw[k], wn = this.iw[a], q = L / ul, D = wn + wk * (1 + q) * (1 + q) + wh * q * q;
    const bend = (x, y, z, f) => {
      f /= D;
      X[N] += x * f * wn; X[N + 1] += y * f * wn; X[N + 2] += z * f * wn;
      X[K] -= x * f * wk * (1 + q); X[K + 1] -= y * f * wk * (1 + q); X[K + 2] -= z * f * wk * (1 + q);
      X[H] += x * f * wh * q; X[H + 1] += y * f * wh * q; X[H + 2] += z * f * wh * q;
    };
    const need = 0.04 * L - (vx * bx + vy * by + vz * bz);
    if (need > 0) bend(bx, by, bz, Math.min(most, need * 0.5) * sure);
    const cx = by * uz - bz * uy, cy = bz * ux - bx * uz, cz = bx * uy - by * ux, vs = vx * cx + vy * cy + vz * cz, over = Math.abs(vs) - 0.55 * L;
    if (over > 0) bend(cx, cy, cz, -Math.sign(vs) * Math.min(most, over * 0.4) * sure);
  }

  // the front of the pelvis and of the ribcage stays the front (a shape pressed flat could turn inside out)
  _face() {
    const X = this.X, S = this.S;
    for (const [l, r, b, t, f, up] of [[HL, HR, -1, PT, PF, 0], [SL, SR, CB, NK, CF, 1]]) {
      const ox = b < 0 ? (X[l * 3] + X[r * 3]) / 2 : X[b * 3], oy = b < 0 ? (X[l * 3 + 1] + X[r * 3 + 1]) / 2 : X[b * 3 + 1], oz = b < 0 ? (X[l * 3 + 2] + X[r * 3 + 2]) / 2 : X[b * 3 + 2];
      const rx = X[r * 3] - X[l * 3], ry = X[r * 3 + 1] - X[l * 3 + 1], rz = X[r * 3 + 2] - X[l * 3 + 2], ux = X[t * 3] - ox, uy = X[t * 3 + 1] - oy, uz = X[t * 3 + 2] - oz;
      let zx = ry * uz - rz * uy, zy = rz * ux - rx * uz, zz = rx * uy - ry * ux; const zl = Math.hypot(zx, zy, zz);
      if (zl < 1e-7) continue;
      zx /= zl; zy /= zl; zz /= zl;
      const mx = ox + ux * 0.5, my = oy + uy * 0.5, mz = oz + uz * 0.5, F = f * 3;
      if ((X[F] - mx) * zx + (X[F + 1] - my) * zy + (X[F + 2] - mz) * zz < -FRONT * S * 0.3) continue;
      const P = this.P, vx = X[F] - P[F], vy = X[F + 1] - P[F + 1], vz = X[F + 2] - P[F + 2];
      X[F] = mx - zx * FRONT * S; X[F + 1] = my - zy * FRONT * S; X[F + 2] = mz - zz * FRONT * S;
      P[F] = X[F] - vx * 0.5; P[F + 1] = X[F + 1] - vy * 0.5; P[F + 2] = X[F + 2] - vz * 0.5;
      void up;
    }
  }

  // out of the ground, the walls, the furniture
  _collide(last) {
    const X = this.X, P = this.P, box = this.box, R = this.R;
    for (let i = 0; i < NP; i++) {
      const r = R[i];
      if (r <= 0) continue;
      const a = i * 3;
      for (let pass = 0; pass < 2; pass++) for (const b of box) {
        const x = X[a], y = X[a + 1], z = X[a + 2];
        if (x + r <= b[0] || x - r >= b[3] || y + r <= b[1] || y - r >= b[4] || z + r <= b[2] || z - r >= b[5]) continue;
        const over = x > b[0] && x < b[3] && z > b[2] && z < b[5];
        if ((pass === 0) !== over) continue;                                               // (what is right under them first: no snagging on a seam)
        let nx = 0, ny = 0, nz = 0, d = 0;
        const cx = clamp(x, b[0], b[3]), cy = clamp(y, b[1], b[4]), cz = clamp(z, b[2], b[5]);
        const ox = x - cx, oy = y - cy, oz = z - cz, o2 = ox * ox + oy * oy + oz * oz;
        if (o2 > 1e-12) {
          if (o2 >= r * r) continue;
          const o = Math.sqrt(o2); nx = ox / o; ny = oy / o; nz = oz / o; d = r - o;
        } else {
          // the middle of it inside: out the way it came in, else the nearest way out
          const px = P[a], py = P[a + 1], pz = P[a + 2];
          const e = [b[3] - x, x - b[0], b[4] - y, y - b[1], b[5] - z, z - b[2]];
          let k = py >= b[4] - 0.02 ? 2 : px >= b[3] ? 0 : px <= b[0] ? 1 : pz >= b[5] ? 4 : pz <= b[2] ? 5 : -1;
          if (k < 0) { k = 2; let m = e[2] * 0.6; for (const q of [0, 1, 4, 5]) if (e[q] < m) { m = e[q]; k = q; } }
          d = e[k] + r; nx = k === 0 ? 1 : k === 1 ? -1 : 0; ny = k === 2 ? 1 : k === 3 ? -1 : 0; nz = k === 4 ? 1 : k === 5 ? -1 : 0;
          if (d > 0.12) d = 0.12;                                                         // (a little at a time: never shot out of a wall)
        }
        X[a] += nx * d; X[a + 1] += ny * d; X[a + 2] += nz * d;
        const c = this.con[i] + d;
        if (last || d > 0.0005) { this.con[i] = c; const w = d / c, C = this.cn; C[a] = lerp(C[a], nx, w); C[a + 1] = lerp(C[a + 1], ny, w); C[a + 2] = lerp(C[a + 2], nz, w); }
      }
    }
  }

  // where they touch: no bounce, and the ground holds on; a hard landing is heard
  _ground(h) {
    const X = this.X, P = this.P, C = this.cn, st = this.style;
    let hard = 0;
    for (let i = 0; i < NP; i++) {
      const c = this.con[i];
      if (c <= 0) continue;
      const a = i * 3, nl = Math.hypot(C[a], C[a + 1], C[a + 2]) || 1, nx = C[a] / nl, ny = C[a + 1] / nl, nz = C[a + 2] / nl;
      let vx = X[a] - P[a], vy = X[a + 1] - P[a + 1], vz = X[a + 2] - P[a + 2];
      const vn = vx * nx + vy * ny + vz * nz, into = (c - vn) / h;
      if (into > 1.1 && i < EL) hard = Math.max(hard, into * (i === HD ? 0.8 : 1));
      vx -= nx * vn; vy -= ny * vn; vz -= nz * vn;                                        // (what is left is along the surface)
      const vt = Math.hypot(vx, vy, vz);
      // the soles grip for as long as they stand on them; the rest of a body drags
      const foot = (i === AL || i === AR) && this.lain < 0;
      const mu = foot ? (this.t < (st.feet ?? 0.3) ? 2.2 : 0.9) : i === GL || i === GR ? 0.8 : 0.62;
      const keep = vt > 1e-9 ? Math.max(0, 1 - (mu * c + 0.00004) / vt) : 0;
      P[a] = X[a] - vx * keep; P[a + 1] = X[a + 1] - vy * keep; P[a + 2] = X[a + 2] - vz * keep;
    }
    if (hard > this.thud) this.thud = hard;
  }

  // ---------------------------------------------------------------------------------------------- each frame
  // The body is down (or on its way): moves it on, reads it back. Returns true while the pose is this module's. s: the
  // snapshot; ctx: worldPos, boxes(x0..z1) -> the solid boxes about, wet(x, y, z), thud(how hard, where)
  update(dt, s, ctx) {
    const dn = s.dn;
    if (!this.on) {
      if (!dn || this.dead) { if (!dn) this.dead = false; return false; }
      this._begin(dn, s, ctx);
      if (!this.on) return false;
    }
    if (dn) {
      if (dn[0] !== this.kind) {
        // (dead of it lying there; or coming round)
        if (dn[0] >= 2 && this.kind === 1) { this.prog = null; this.asleep = false; this.still = 0; if (this.up) { this.up = null; this._regrasp(s, ctx); } }
        if (dn[0] === 1 && this.kind === 2) { this.prog = 'dazed'; this.lain = Math.max(0, this.lain); this.asleep = false; this.still = 0; this.last = null; this.wound = { part: 'head', f: 0, u: 0.5, v: 0.4 }; }
        this.kind = dn[0];
      }
      this.left = dn[2];
      if (this.up && this.kind === 1 && dn[2] > this.upT + 0.7) { this.up = null; this._regrasp(s, ctx); }     // knocked down again getting up
    } else this.left = 0;
    this.fire = !!s.fi && this.kind === 1;
    const wp = ctx.worldPos;
    if (wp) {
      // (put somewhere else altogether: the body with them)
      const X = this.X, jx = wp.x - this.A[0], jy = wp.y - this.A[1], jz = wp.z - this.A[2], far = Math.hypot(jx - X[PT * 3], jy - X[PT * 3 + 1], jz - X[PT * 3 + 2]);
      if (far > 3.2) { this.lost += dt; if (this.lost > 0.6 || far > 8) { this.A[0] = wp.x - X[PT * 3]; this.A[1] = wp.y - X[PT * 3 + 1] + 0.3; this.A[2] = wp.z - X[PT * 3 + 2]; this.box = null; this.asleep = false; this.lost = 0; this.still = 0; } } else this.lost = 0;
    }
    if (this.up) return this._rising(dt, s, ctx);
    // time to get up?
    if (this.kind === 1 && this.lain > 0.1 && !this.fire) {
      if (this.upT === undefined || !this.upFor) { this.upFor = this._howLong(); this.upT = this.upFor; }
      if (!dn || (this.left >= 0 && this.left <= this.upT)) { this._readBack(s, ctx); this._rise(s, ctx, !dn); return this._rising(dt, s, ctx); }
    } else this.upFor = 0;
    if (!dn && this.kind !== 1) { this._readBack(s, ctx); this.upT = 1.1; this.kind = 1; this._rise(s, ctx, true); return this._rising(dt, s, ctx); }
    if (!dn && this.lain <= 0.1) { this.lain = 0.2; }
    if (!this.asleep) {
      this._run(dt, s, ctx, false);
      if (!this.on) return false;
      if (this.thud > 1.1) { if (ctx.thud) ctx.thud(clamp((this.thud - 0.8) / 4), _v.set(this.X[CB * 3] + this.A[0], this.X[CB * 3 + 1] + this.A[1], this.X[CB * 3 + 2] + this.A[2])); this.thud = -2.5; }
      if (this.thud < 0) this.thud = Math.min(0, this.thud + dt * 6);
      // at rest
      let e = 0;
      for (let i = 0; i < NP * 3; i++) { const v = this.X[i] - this.P[i]; e += v * v; }
      this.still = e < 6e-7 ? this.still + dt : 0;
      if (this.kind !== 1 && this.lain > 0.8 && (this.still > 0.35 || this.lain > 6)) { this.asleep = true; this.chk = 1; remember(this.id, { A: this.A.slice(), X: Float64Array.from(this.X), hx: this.hx, kind: this.kind }); }
    } else {
      // (the ground dug out from under them: they fall again)
      this.chk = (this.chk ?? 1) - dt;
      if (this.chk <= 0) { this.chk = 0.8; if (!this._borne(ctx)) { this.asleep = false; this.still = 0; this.box = null; this.lain = 0.5; } }
    }
    this._readBack(s, ctx);
    return true;
  }

  _borne(ctx) {
    if (!ctx.boxes) return true;
    this.box = null; this._gather(ctx, true);
    for (const i of [HL, HR, CB, SL, SR, PT]) {
      const X = this.X, a = i * 3, r = this.R[i] + 0.06;
      for (const b of this.box) if (X[a] + r > b[0] && X[a] - r < b[3] && X[a + 1] + r > b[1] && X[a + 1] - r < b[4] + 0.02 && X[a + 2] + r > b[2] && X[a + 2] - r < b[5]) return true;
    }
    return false;
  }

  // ---- the points, as the ends of a posture (in the root's frame, px)
  _readBack(s, ctx) {
    const wp = ctx.worldPos, S = this.S, X = this.X, A = this.A, r3 = this.r3, yaw = s.yaw || 0, c = Math.cos(yaw), n = Math.sin(yaw);
    const ox = A[0] - (wp ? wp.x : 0), oy = A[1] - (wp ? wp.y : 0), oz = A[2] - (wp ? wp.z : 0);
    // (between the last step made and the next: smooth at any frame rate)
    const k = this.asleep ? 0 : this.acc / STEP_H, P = this.P;
    for (let i = 0; i < NP; i++) {
      const a = i * 3, x = X[a] + (X[a] - P[a]) * k + ox, y = X[a + 1] + (X[a + 1] - P[a + 1]) * k + oy, z = X[a + 2] + (X[a + 2] - P[a + 2]) * k + oz;
      r3[a] = (x * c - z * n) / S; r3[a + 1] = y / S; r3[a + 2] = (x * n + z * c) / S;
    }
    const V = (i, o) => o.set(r3[i * 3], r3[i * 3 + 1], r3[i * 3 + 2]), E = this.E, B = this.B;
    const hl = V(HL, _v), hr = V(HR, _v1);
    E.P.copy(hl).add(hr).multiplyScalar(0.5);
    _v2.copy(hr).sub(hl); V(PT, _v).sub(E.P);
    basis(_v2, _v, E.Q);
    const Qc = _q1; V(SR, _v1).sub(V(SL, _v)); _v2.copy(_v1); V(NK, _v).sub(V(CB, _v1)); basis(_v2, _v, Qc);
    E.C.copy(E.Q).invert().multiply(Qc);
    // the head: along the neck's line, facing as the chest does, turned the way it came to lie
    const u = V(HD, _v).sub(V(NK, _v1)).normalize(), y = _v2.set(0, 1, 0).applyQuaternion(Qc);
    _q2.setFromUnitVectors(y, u).multiply(Qc);
    // (on the face: turned onto a cheek)
    const down = _v3.set(0, 0, -1).applyQuaternion(_q2).y, want = this.lain > 0 || this.kind > 1 ? clamp((-down - 0.25) / 0.5) * (this.hx < 0 ? -1.25 : 1.25) + (1 - clamp((-down - 0.25) / 0.5)) * this.hx * 0.7 : 0;
    this.hy = this.hy === undefined || this.t < 0.03 ? 0 : lerp(this.hy, want, this.asleep || this.t > 8 ? 1 : 0.07);
    _q2.multiply(_q3.setFromAxisAngle(Y_, this.hy));
    E.D.copy(Qc).invert().multiply(_q2);
    V(GL, E.hL); V(GR, E.hR);
    const pole = (o, a, m, b, fb) => { V(a, _v); V(b, _v1); V(m, o).sub(_v).addScaledVector(_v1.sub(_v), -clamp(o.dot(_v1) / Math.max(1e-6, _v1.lengthSq()))); if (o.lengthSq() < 0.09) o.addScaledVector(fb, 0.3); o.normalize(); };
    const fwd = _v4.set(0, 0, -1).applyQuaternion(E.Q), bk = _v5.set(0, -0.4, 1).applyQuaternion(Qc);
    pole(E.kL, HL, KL, AL, fwd); pole(E.kR, HR, KR, AR, fwd); pole(E.eL, SL, EL, GL, bk); pole(E.eR, SR, ER, GR, bk);
    const so = B.shinLen / (B.shinLen - soleOf(B));
    V(KL, _v); V(AL, E.fL).sub(_v).multiplyScalar(so).add(_v); V(KR, _v); V(AR, E.fR).sub(_v).multiplyScalar(so).add(_v);
  }

  // ---------------------------------------------------------------------------------------------- getting up
  _howLong() {
    const m = this.m, bd = m._bd || {}, l = bd.l || [0, 0], old = clamp(((m.app && m.app.age) || 30) - 55, 0, 35) / 35;
    return clamp(1.35 * (1 + Math.max(l[0], l[1]) * 0.35 + old * 0.4 + (bd.z || 0) * 0.25) * ((m.B.grow ?? 1) < 0.8 ? 0.82 : 1), 1, 2.2);
  }

  // from how they lie: off the back, up from the front, off a side; and which side does the work (a hurt arm or leg doesn't)
  _rise(s, ctx, late) {
    const E = this.E, B = this.B, z = _v.set(0, 0, -1).applyQuaternion(_q1.copy(E.Q).multiply(E.C)), up = _v1.set(0, 1, 0).applyQuaternion(_q1), bd = s.bd || {};
    const way = z.y > 0.5 ? 'back' : z.y < -0.45 ? 'front' : 'side';
    const x = _v2.set(1, 0, 0).applyQuaternion(E.Q);
    const a = bd.a || [0, 0], l = bd.l || [0, 0];
    let sd = way === 'side' ? (x.y > 0 ? 1 : -1) : Math.abs(a[0] - a[1]) > 0.15 ? (a[0] > a[1] ? 1 : -1) : Math.abs(l[0] - l[1]) > 0.15 ? (l[0] > l[1] ? 1 : -1) : this.hx < 0 ? -1 : 1;
    // the way they will face doing it: toward their feet off the back, past their head up from the front, before their belly off a side
    const hx = way === 'back' ? -up.x : way === 'front' ? up.x : z.x, hz = way === 'back' ? -up.z : way === 'front' ? up.z : z.z;
    const face = Math.hypot(hx, hz) > 0.05 ? Math.atan2(-hx, -hz) : 0;
    const keys = UPS[way](B, sd);
    // where: the first posture's pelvis over theirs, the last over the place they stand
    const k0 = keys[0][1].p, c = Math.cos(face), n = Math.sin(face);
    const gx = E.P.x - (k0[0] * c + k0[2] * n), gz = E.P.z - (-k0[0] * n + k0[2] * c);
    const list = [[0, new Ends().copy(E)]];
    const wound = this.wound && /abdomen|pelvis|chest|arm|hand|head/.test(this.wound.part) && !(this.wound.part.startsWith('l_') && sd < 0) && !(this.wound.part.startsWith('r_') && sd > 0) ? this.wound : null;
    let gy = 0;
    if (this.box) { const f = this._floorUnder(PT); if (f > -9) gy = (f + this.A[1] - (ctx.worldPos ? ctx.worldPos.y : 0)) / this.S; }
    for (const [at, K] of keys) {
      const u = smooth((at - 0.2) / 0.68), fy = face + dTurn(face, 0) * smooth((at - 0.45) / 0.45);
      list.push([at, this._key(K, sd, lerp(gx, 0, u), lerp(clamp(gy, -9, 9), 0, u), lerp(gz, 0, u), fy, at > 0.4 && at < 0.9 ? wound : null)]);
    }
    this.up = { list, u: 0, way, side: sd }; this.upFor = 0;
    this.upT = late ? 1.0 : clamp(this.left > 0.4 ? this.left + 0.12 : this.upT, 0.9, 2.4);
  }

  // one posture on the way up, as its ends
  _key(K, s, gx, gy, gz, face, wound) {
    const E = new Ends(), B = this.B, qf = _q3.setFromAxisAngle(Y_, face);
    const g = (o, x, y, z) => o.set(x, y, z).applyQuaternion(qf).add(_v5.set(gx, gy, gz));
    g(E.P, K.p[0], K.p[1], K.p[2]);
    E.Q.setFromEuler(_e.set(K.r[0], K.r[1], K.r[2], 'YXZ')).premultiply(qf);
    E.C.setFromEuler(_e.set(-K.c[0], K.c[1], -K.c[2], 'YXZ'));
    E.D.setFromEuler(_e.set(-K.h[0], K.h[1], 0, 'YXZ'));
    const nr = s > 0 ? 'R' : 'L', fr = s > 0 ? 'L' : 'R';
    for (const [sd, ft] of [[nr, K.nf], [fr, K.ff]]) {
      g(E['f' + sd], ft[0], ft[1], ft[2]);
      const dn = ft[3] || 0;                                                               // (on that knee: it points down and ahead)
      E['k' + sd].set(0, dn * -0.9 + (1 - dn) * 0.25, -1).applyQuaternion(qf).normalize();
    }
    // the hands: on the ground, or on a knee, a thigh, the wound
    const Qc = _q1.copy(E.Q).multiply(E.C);
    for (const [sd, w, sg] of [[nr, K.near, s], [fr, K.far, -s]]) {
      const H = E['h' + sd], P = E['e' + sd], leg = sd;
      P.set(sg * 0.7, -0.2, 0.8).applyQuaternion(Qc).normalize();
      if (wound && !Array.isArray(w)) {
        // (a hand that isn't needed stays on it)
        const S_ = skinAt(B, wound.part, wound.f, wound.u, wound.v);
        const o = S_.j === 'head' ? null : S_.j === 'spine' || S_.j === 'hips' ? [E.Q, _v.copy(S_.p).addScaledVector(S_.n, 1.35).add(_v1.set(0, S_.j === 'spine' ? B.hipsH : 0, 0)), E.P]
          : S_.j === 'chest' ? [Qc, _v.copy(S_.p).addScaledVector(S_.n, 1.35), _v1.set(0, B.hipsH + B.waistH, 0).applyQuaternion(E.Q).add(E.P)] : null;
        if (o) { H.copy(o[1]).applyQuaternion(o[0]).add(o[2]); continue; }
      }
      if (Array.isArray(w)) { g(H, w[0], w[1], w[2]); if (w[1] < 2) P.set(sg * 0.6, 0.35, 0.75).applyQuaternion(qf).normalize(); continue; }
      const hip = _v2.set((leg === 'L' ? -1 : 1) * B.legX, 0, 0).applyQuaternion(E.Q).add(E.P), kn = this._kneeAt(hip, E['f' + leg], E['k' + leg], _v3);
      if (w === 'knee') H.copy(kn).add(_v4.set(0, 1.6, 0.9).applyQuaternion(qf));
      else H.copy(hip).lerp(kn, 0.72).add(_v4.set(0, 1.7, -0.9).applyQuaternion(qf));
    }
    return E;
  }

  _kneeAt(h, f, pole, out) {
    const L1 = this.B.thighLen, L2 = this.B.shinLen, dx = f.x - h.x, dy = f.y - h.y, dz = f.z - h.z, D0 = Math.hypot(dx, dy, dz) || 0.001, D = clamp(D0, Math.abs(L1 - L2) + 0.9, L1 + L2 - 0.02);
    const ux = dx / D0, uy = dy / D0, uz = dz / D0, cb = clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1), sb = Math.sqrt(1 - cb * cb), d = pole.x * ux + pole.y * uy + pole.z * uz;
    let px = pole.x - ux * d, py = pole.y - uy * d, pz = pole.z - uz * d; const pl = Math.hypot(px, py, pz) || 1; px /= pl; py /= pl; pz /= pl;
    return out.set(h.x + (ux * cb + px * sb) * L1, h.y + (uy * cb + py * sb) * L1, h.z + (uz * cb + pz * sb) * L1);
  }

  _rising(dt, s, ctx) {
    const U = this.up;
    U.u += dt / this.upT * (s.dn ? 1 : 1.25);
    const u = Math.min(1, U.u), L = U.list, n = L.length;
    // along the postures: one flowing line through them (Catmull-Rom by their own times), the turns likewise
    let i = 0;
    while (i < n - 2 && u > L[i + 1][0]) i++;
    const a = L[Math.max(0, i - 1)], b = L[i], c = L[i + 1], d = L[Math.min(n - 1, i + 2)], w = clamp((u - b[0]) / Math.max(1e-3, c[0] - b[0]));
    const E = this.E, w2 = w * w, w3 = w2 * w, h0 = 2 * w3 - 3 * w2 + 1, h1 = w3 - 2 * w2 + w, h2 = -2 * w3 + 3 * w2, h3 = w3 - w2;
    const dt1 = c[0] - b[0], m0 = i === 0 ? 0 : dt1 / Math.max(1e-3, c[0] - a[0]), m1 = i + 2 > n - 1 ? 0.5 : dt1 / Math.max(1e-3, d[0] - b[0]);
    for (const k of ENDV) {
      const A = a[1][k], P0 = b[1][k], P1 = c[1][k], D = d[1][k], o = E[k];
      for (const x of ['x', 'y', 'z']) o[x] = h0 * P0[x] + h1 * (P1[x] - A[x]) * m0 + h2 * P1[x] + h3 * (i + 2 > n - 1 ? (P1[x] - P0[x]) : (D[x] - P0[x])) * m1;
    }
    for (const k of ENDQ) E[k].slerpQuaternions(b[1][k], c[1][k], i === 0 ? smooth(w) : lerp(w, smooth(w), 0.5));
    for (const k of ['eL', 'eR', 'kL', 'kR']) E[k].normalize();
    // a hand or a foot put somewhere else is lifted to get there
    for (const k of ['fL', 'fR', 'hL', 'hR']) {
      const P0 = b[1][k], P1 = c[1][k], far = Math.hypot(P1.x - P0.x, P1.z - P0.z);
      if (far > 1 && P0.y < 2.4 && P1.y < 2.4) E[k].y = Math.max(E[k].y, Math.min(P0.y, P1.y)) + Math.min(2.6, far * 0.32) * Math.sin(Math.PI * w);
    }
    if (E.P.y < this.B.hipsD / 2 - 0.4) E.P.y = this.B.hipsD / 2 - 0.4;
    // the last of it: into whatever they are doing now
    this.w = 1 - smooth((u - 0.8) / 0.2);
    if (U.u >= 1) { this._over(); return false; }
    return true;
  }

  // back to the points (knocked down again on the way up)
  _regrasp(s, ctx) {
    const m = this.m, S = this.S, wp = ctx.worldPos;
    readRig(m.j, m.B, m.root, S, this.r3);
    this.A = [wp ? wp.x : 0, wp ? wp.y : 0, wp ? wp.z : 0];
    const c = Math.cos(s.yaw || 0), n = Math.sin(s.yaw || 0);
    for (let i = 0; i < NP; i++) { const x = this.r3[i * 3] * S, y = this.r3[i * 3 + 1] * S, z = this.r3[i * 3 + 2] * S; this.X[i * 3] = x * c + z * n; this.X[i * 3 + 1] = y + 0.004; this.X[i * 3 + 2] = -x * n + z * c; }
    this.P.set(this.X); this.w = 1; this.box = null; this.t = 0.3; this.lain = -1; this.style = FALLS.fold; this.yaw = s.yaw || 0; this.upFor = 0;
    const q = this.last;
    if (q && m.t - q.t < 0.6) { this.q = q; this._throw(q, q.dir[0], q.dir[1], s, q); }
  }

  _over() { this.on = false; this.up = null; this.w = 0; this.kind = 0; this.wound = null; this.upFor = 0; this.hy = undefined; }

  // at once (put in a device, asleep in a bed): nothing of it left
  stop() { if (this.on) this._over(); }

  // ---------------------------------------------------------------------------------------------- onto the joints
  // the trunk and the legs (before the skirts); c: the person's smoothed pose - its leg angles are what the skirts follow
  body(c) {
    const j = this.m.j, B = this.B, E = this.E, w = this.w, r = this.m.root;
    const mix = (o, q) => { if (w > 0.999) o.quaternion.copy(q); else o.quaternion.slerp(q, w); };
    if (w > 0.999) { r.rotation.set(0, 0, 0); r.position.y = 0; j.hips.position.copy(E.P); } else { r.rotation.y *= 1 - w; j.hips.position.lerp(E.P, w); }
    mix(j.hips, E.Q);
    const half = _q.identity().slerp(E.C, 0.5);
    const sp = _q1.copy(half);
    mix(j.spine, sp); mix(j.chest, sp);
    // the legs, solved from the pelvis as this module has it
    const inv = _q2.copy(E.Q).invert(), t = _w, p = _w1;
    for (const [n, f, k] of [['L', E.fL, E.kL], ['R', E.fR, E.kR]]) {
      const hip = j['hip' + n], knee = j['knee' + n], q0 = _qa.copy(hip.quaternion), k0 = knee.rotation.x;
      t.copy(f).sub(E.P).applyQuaternion(inv); p.copy(k).applyQuaternion(inv);
      solveLeg(hip, knee, B, t, p);
      if (w < 0.999) { hip.quaternion.copy(q0.slerp(_qb.copy(hip.quaternion), w)); knee.rotation.x = lerp(k0, knee.rotation.x, w); }
      // the foot: flat where it stands, else hanging as it will
      const shin = _v.set(0, -1, 0).applyQuaternion(knee.quaternion).applyQuaternion(hip.quaternion).applyQuaternion(j.hips.quaternion);
      const flat = f.y < 1 && shin.y < -0.35 ? clamp(-Math.atan2(-_v1.set(0, 0, 1).applyQuaternion(knee.quaternion).applyQuaternion(hip.quaternion).applyQuaternion(j.hips.quaternion).y, -shin.y) * -1, -0.7, 0.7) : -0.3;
      j['ankle' + n].rotation.x = lerp(j['ankle' + n].rotation.x, flat, w);
      _e.setFromQuaternion(hip.quaternion, 'XYZ');
      c['hip' + n + 'X'] = clamp(_e.x, -1.6, 2.2); c['hip' + n + 'Z'] = clamp(_e.z, -0.8, 0.8); c['kn' + n] = knee.rotation.x; c['an' + n] = j['ankle' + n].rotation.x;
    }
    if (w < 0.999) this._stand(j, B);
    // how flat they lie (for the skirts), 0 upright .. 1
    this.flat = clamp(1.15 - Math.abs(_v.set(0, 1, 0).applyQuaternion(j.hips.quaternion).y) * 1.25) * w;
  }

  // (half this, half the way they stand: the feet on the ground all the same)
  _stand(j, B) {
    let low = 1e9;
    for (const n of ['L', 'R']) {
      const y = _v.set(0, -B.shinLen, 0).applyQuaternion(j['knee' + n].quaternion).add(_v1.set(0, -B.thighLen, 0)).applyQuaternion(j['hip' + n].quaternion).add(j['hip' + n].position).applyQuaternion(j.hips.quaternion).y;
      if (y < low) low = y;
    }
    const want = -low, k = 1 - this.w;
    if (j.hips.position.y < want) j.hips.position.y = want; else j.hips.position.y = lerp(j.hips.position.y, want, k * 0.6);
  }

  // the head (after the look-at is on the neck)
  head() {
    const j = this.m.j, w = this.w, half = _q.identity().slerp(this.E.D, 0.45);
    if (w > 0.999) { j.neck.quaternion.copy(half); j.head.quaternion.copy(half.invert().multiply(this.E.D)); return; }
    j.neck.quaternion.slerp(half, w); j.head.quaternion.slerp(_q1.copy(half).invert().multiply(this.E.D), w);
  }

  // the arms (last)
  arms() {
    const j = this.m.j, B = this.B, E = this.E, w = this.w;
    // the chest as this module has it
    const Q1 = _qa.copy(E.Q), half = _qb.identity().slerp(E.C, 0.5), P = _w2.set(0, B.hipsH, 0).applyQuaternion(E.Q).add(E.P);
    Q1.multiply(half); P.add(_w.set(0, B.waistH, 0).applyQuaternion(Q1)); Q1.multiply(half);
    const inv = Q1.invert();
    for (const [n, h, e] of [['L', E.hL, E.eL], ['R', E.hR, E.eR]]) {
      const sh = j['shoulder' + n], el = j['elbow' + n], q0 = _qc.copy(sh.quaternion), e0 = el.rotation.x;
      const y = B.chestH - 1.5; sh.position.y = y;
      const t = _w.copy(h).sub(P).applyQuaternion(inv).clone(), p = _w1.copy(e).applyQuaternion(inv).clone();
      solveArm(sh, el, B, t, p);
      if (w < 0.999) { sh.quaternion.copy(q0.slerp(_qb.copy(sh.quaternion), w)); el.rotation.x = lerp(e0, el.rotation.x, w); }
    }
  }

  // which way hair and a cape hang from the head or the shoulders as they lie: the turn of their hinge
  hang(onHead, side) {
    const E = this.E, q = _q.copy(E.Q).multiply(E.C);
    if (onHead) q.multiply(E.D);
    const g = _v.set(0, -1, 0).applyQuaternion(q.invert());
    return clamp(Math.atan2(-g.z, -g.y), -1.25, side ? 0.6 : 0.06) * this.w;
  }

  // the face they make on the ground: [expression, how much, lids] (the dead and the senseless have none)
  face() {
    if (this.kind !== 1 || !this.on) return null;
    const c = this.q && this.q.cls, g = this.q ? this.q.g : 0.4, t = this.t;
    if (this.up) return this.up.u > 0.75 ? null : [this.prog === 'dazed' ? 'dazed' : 'gritted', 0.8];
    if (c === 'shock' || c === 'neural') return t < 1.3 ? ['seized', 1] : t < 2.4 ? ['agony', 0.9] : ['dazed', 0.9];
    if (this.fire) return ['scream', 1];
    if (this.prog === 'gut') return ['winded', 1];
    if (this.prog === 'dazed') return ['dazed', 1];
    if (this.prog === 'writhe') return ['scream', 1];
    return g > 0.55 ? ['gritted', 1] : t < 0.7 ? ['scream', 1] : ['agony', 1];
  }

  // a ray against the body as it lies (metres): how far along it, or null; the joints are where they were last drawn
  ray(o, d, max) { return this.on ? rayJoints(this.m, o, d, max) : null; }
}

// a ray against somebody's own limbs (metres), however they are bent: how far along it, or null
export function rayJoints(m, o, d, max) {
  const j = m.j, S = m.s, B = m.B;
  if (!j) return null;
  let best = null;
  const P = (n, x, y, z, out) => out.set(x, y, z).applyMatrix4(j[n].matrixWorld);
  const cap = (a, b, r) => { const t = rayCap(o, d, a, b, r); if (t !== null && t <= max && (best === null || t < best)) best = t; };
  cap(P('hips', 0, 0.5, 0, _v), P('chest', 0, B.chestH - 1, 0, _v1), 3.6 * S);
  P('head', 0, 4, 0, _v); cap(_v, _v1.copy(_v).addScalar(0.001), 4.4 * S);
  for (const n of ['L', 'R']) {
    cap(P('hip' + n, 0, 0, 0, _v), P('knee' + n, 0, 0, 0, _v1), 2.2 * S); cap(P('knee' + n, 0, 0, 0, _v), P('ankle' + n, 0, 0, 0, _v1), 2 * S);
    cap(P('shoulder' + n, 0, 0, 0, _v), P('elbow' + n, 0, 0, 0, _v1), 1.9 * S); cap(P('elbow' + n, 0, 0, 0, _v), P('elbow' + n, 0, -B.lowerArm, 0, _v1), 1.8 * S);
  }
  return best;
}

const _w = new THREE.Vector3(), _w1 = new THREE.Vector3(), _w2 = new THREE.Vector3(), _qa = new THREE.Quaternion(), _qb = new THREE.Quaternion(), _qc = new THREE.Quaternion();

const dTurn = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };

// a ray and a rounded rod from a to b: the distance along the ray, or null
function rayCap(o, d, a, b, r) {
  const bx = b.x - a.x, by = b.y - a.y, bz = b.z - a.z, ox = o.x - a.x, oy = o.y - a.y, oz = o.z - a.z;
  const bb = bx * bx + by * by + bz * bz, bd = bx * d.x + by * d.y + bz * d.z, bo = bx * ox + by * oy + bz * oz, od = ox * d.x + oy * d.y + oz * d.z, oo = ox * ox + oy * oy + oz * oz;
  const A = bb - bd * bd, Bq = bb * od - bo * bd, C = bb * oo - bo * bo - r * r * bb;
  if (A > 1e-9) {
    const h = Bq * Bq - A * C;
    if (h >= 0) { const t = (-Bq - Math.sqrt(h)) / A, y = bo + t * bd; if (t > 0 && y > 0 && y < bb) return t; }
  }
  for (const e of [a, b]) {
    const ex = o.x - e.x, ey = o.y - e.y, ez = o.z - e.z, B2 = ex * d.x + ey * d.y + ez * d.z, c = ex * ex + ey * ey + ez * ez - r * r, h = B2 * B2 - c;
    if (h >= 0) { const t = -B2 - Math.sqrt(h); if (t > 0) return t; }
  }
  return null;
}
void X_;
