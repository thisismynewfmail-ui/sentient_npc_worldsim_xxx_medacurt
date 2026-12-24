// How people hold each kind of weapon (third person): where it is on them and which way it points as they stand about with
// it, walk, run, keep it ready and bring it to bear, and what the rest of the body does about it - the feet, the turn of
// the shoulders, the cheek against the stock.  npcweapon.js blends from one hold into the next and puts the arms on it.
//
//   kinds   long (anything with a stock against the shoulder: a rifle, a shotgun, a stocked submachine gun), pistol,
//           pistol2 (a submachine gun without a stock), heavy (a minigun, a projector: carried at the hip by its handles),
//           knife, sword, great (a sword long enough for both hands), chop (a machete), club (a club, a mace, a baton),
//           axe, spear (both two-handed when it matters), whip, prod
//   carry   how somebody has it when nothing is going on: a matter of who they are (ai/handling.py sends it) - a rifle at
//           the low ready, across the breast, over the shoulder, in the crook of the arm, trailed in one hand, its butt on
//           the ground; a sword down at the side, on the shoulder, its point on the ground under both hands
//
// Everything is in the frame of the chest, in skin pixels (its origin at the bottom of the breast, +x their right, +y up,
// -z ahead of them; the shoulders at about +-6, 4.5, 0; an arm reaches a little over 9), and measured from whoever it is: how
// broad they are and how deep, how far the bust stands out, how long their arms are (C, below).
import * as THREE from 'three';

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));

// what the rest of the body does (each a number, blended like the rest): the shoulders turned (+ to their left), bowed
// forward, leaning (+ to their right), the pelvis turned (+ to their left); each foot's place (x, z) and how much lower they
// stand, how far the hold has the feet at all; the chin down, the head turned (+ to their left), tipped (+ to their
// right), the shoulders drawn up, the eyes on the weapon
// ... and for a blow: how far they go in with it (the pelvis, ahead), a foot off the floor
export const TW = 0, BOW = 1, SD = 2, PW = 3, LX = 4, LZ = 5, RX = 6, RZ = 7, DROP = 8, FEET = 9, NOD = 10, LOOK = 11, COCK = 12, SHR = 13, EYES = 14, IN = 15, LY = 16, RY = 17, NB = 18;
export const BODY = { tw: TW, bow: BOW, sd: SD, pw: PW, lx: LX, lz: LZ, rx: RX, rz: RZ, drop: DROP, feet: FEET, nod: NOD, look: LOOK, cock: COCK, shr: SHR, eyes: EYES, go: IN, ly: LY, ry: RY };

export function newHold() {
  return { F: new THREE.Vector3(), D: new THREE.Vector3(0, 0, -1), U: new THREE.Vector3(0, 1, 0), roll: 0, spin: 0, air: 0, at: 0, ay: 0, w: 1, lv: 1, rel: new THREE.Quaternion(),
    L: null, Lp: new THREE.Vector3(), pR: new THREE.Vector3(), pL: new THREE.Vector3(), b: new Float64Array(NB), track: 0 };
}
// (F the right fist, D which way the weapon points, U its top side, roll about its length, spin about its breadth, air how far
// it is off the hand; at, ay where along it that hand has it; w 0 when it only goes with the arm - rel, how it lies in the fist
// then, unless lv is 1: it is kept level while the arm swings (a spear, a rifle by its balance); L the left hand: 'fore' its own place on the gun, a number along the weapon, 'at' the point Lp, or null, free; pR, pL
// which way the elbows go)
export function clearHold(o) {
  o.F.set(5, -2, -4); o.D.set(0, 0, -1); o.U.set(0, 1, 0); o.roll = 0; o.spin = 0; o.air = 0; o.at = 0; o.ay = 0; o.w = 1; o.lv = 1; o.L = null; o.Lp.set(-5, -3, -3);
  o.pR.set(1, -0.7, 0.5); o.pL.set(-0.8, -1, 0.2); o.b.fill(0); o.track = 0;
  return o;
}
export function copyHold(a, b) {
  a.F.copy(b.F); a.D.copy(b.D); a.U.copy(b.U); a.roll = b.roll; a.spin = b.spin; a.air = b.air; a.at = b.at; a.ay = b.ay; a.w = b.w; a.lv = b.lv; a.rel.copy(b.rel); a.L = b.L; a.Lp.copy(b.Lp);
  a.pR.copy(b.pR); a.pL.copy(b.pL); a.b.set(b.b); a.track = b.track;
  return a;
}
// from hold a to hold b, u of the way (the left hand goes over to its next place early on: npcweapon.js eases it there)
export function mixHold(a, b, u, o) {
  const n = 1 - u;
  o.F.lerpVectors(a.F, b.F, u); if (a.L === 'at' && b.L !== 'at') o.Lp.copy(a.Lp); else if (b.L === 'at' && a.L !== 'at') o.Lp.copy(b.Lp); else o.Lp.lerpVectors(a.Lp, b.Lp, u); o.pR.lerpVectors(a.pR, b.pR, u); o.pL.lerpVectors(a.pL, b.pL, u);
  turn(a.D, b.D, u, o.D); turn(a.U, b.U, u, o.U);
  o.roll = a.roll * n + b.roll * u; o.spin = a.spin * n + b.spin * u; o.air = a.air * n + b.air * u; o.at = a.at * n + b.at * u; o.ay = a.ay * n + b.ay * u;
  o.w = a.w * n + b.w * u; o.lv = a.lv * n + b.lv * u; o.rel.slerpQuaternions(a.rel, b.rel, u); o.L = typeof a.L === 'number' && typeof b.L === 'number' ? a.L * n + b.L * u : u < (b.L === null ? 0.08 : 0.3) ? a.L : b.L; o.track = a.track * n + b.track * u;
  for (let i = 0; i < NB; i++) o.b[i] = a.b[i] * n + b.b[i] * u;
  return o;
}
const _q0 = new THREE.Quaternion(), _q1 = new THREE.Quaternion(), _w0 = new THREE.Vector3();
// one direction turned toward another
export function turn(a, b, u, o) {
  if (u <= 0) return o.copy(a);
  if (u >= 1) return o.copy(b);
  _q0.identity(); _q1.setFromUnitVectors(_w0.copy(a).normalize(), o.copy(b).normalize()); _q0.slerp(_q1, u);
  return o.copy(_w0).applyQuaternion(_q0);
}

// ---------------------------------------------------------------------------------------------- the kind of hold
export const LONG = new Set(['rifle', 'sniper', 'shotgun', 'blunderbuss', 'railgun', 'plasma']);
export const HEAVY = new Set(['minigun', 'projector']);
export const PISTOL = new Set(['pistol', 'revolver', 'raygun', 'smg']);

// a weapon's measures in skin px (its asset: wmodel.js; K: texels to px)
export function measures(w, K) {
  const b = w.asset.bbox, A = w.anchors, p = (n) => (A[n] ? A[n].position : null);
  const st = p('stock'), fo = p('fore'), mz = p('muzzle') || p('tip'), tip = p('tip');
  return { f: b.max.x * K, b: b.min.x * K, up: b.max.y * K, dn: b.min.y * K, sx: st ? st.x * K : -4, sy: st ? st.y * K : 0,
    fx: fo ? fo.x * K : 0, fy: fo ? fo.y * K : 0, fz: fo ? fo.z * K : 0, mx: mz ? mz.x * K : b.max.x * K, my: mz ? mz.y * K : 0,
    tx: tip && !w.lash ? tip.x * K : b.max.x * K, ty: tip && !w.lash ? tip.y * K : 0 };
}
export function kindOf(a, M) {
  if (LONG.has(a)) return 'long';
  if (HEAVY.has(a)) return 'heavy';
  if (a === 'smg') return M.sx < -4.2 ? 'long' : 'pistol2';
  if (PISTOL.has(a)) return 'pistol';
  if (a === 'sword') return M.f > 13.6 ? 'great' : 'sword';
  if (a === 'machete') return 'chop';
  if (a === 'club' || a === 'mace' || a === 'baton') return 'club';
  if (a === 'shockstick') return 'prod';
  return ['knife', 'axe', 'spear', 'whip'].includes(a) ? a : 'club';
}
// in the fist (the weapon goes with the hand), rather than placed on the body with the hands put to it
export const INFIST = new Set(['knife', 'sword', 'great', 'chop', 'club', 'axe', 'spear', 'whip', 'prod']);

// ---------------------------------------------------------------------------------------------- the holds themselves
// C: {M (measures), cW, cH, cD, bu (how far the bust stands out), R (an arm's reach), aim (a point, in the chest's frame) or
//     null, t (their clock), move 0 | 1 walking | 2 running, step (-1..1: the walk's swing), hipH (the chest's origin over the
//     floor), v (0..1: a number of their own), bad (0..1: how badly they know it)}
const V = (v, x, y, z) => v.set(x, y, z);
const feet = (o, lx, lz, rx, rz, drop) => { const b = o.b; b[LX] = lx; b[LZ] = lz; b[RX] = rx; b[RZ] = rz; b[DROP] = drop; b[FEET] = 1; };
const _a = new THREE.Vector3();
// it only goes with the arm: how it lies in the fist
const relTo = (o, x, y, z) => { o.w = 0; o.lv = 0; o.rel.setFromRotationMatrix(relM(x, y, z)); };
// ... a blade, a stick: down and ahead of them as the arm hangs; run with, the elbow bent, it still goes before them, not up
const swung = (o, C, x, y, z) => (C.move === 2 ? relTo(o, x, -0.93, -0.36) : relTo(o, x, y, z));
const _rm = new THREE.Matrix4(), _rx = new THREE.Vector3(), _ry = new THREE.Vector3(), _rz = new THREE.Vector3();
// +X along (x, y, z) in the forearm's own frame (the arm hanging: -y down it, -z ahead), its top side uppermost
function relM(x, y, z) {
  _rx.set(x, y, z).normalize(); _ry.set(0, 1, 0).addScaledVector(_rx, -_rx.y);
  if (_ry.lengthSq() < 0.02) _ry.set(0, 0, 1).addScaledVector(_rx, -_rx.z);
  _ry.normalize(); _rz.crossVectors(_rx, _ry);
  return _rm.makeBasis(_rx, _ry, _rz);
}

// the way from a place on them to what they aim at (or straight ahead)
function toward(o, C, x, y, z) {
  if (C.aim) o.D.copy(C.aim).sub(_a.set(x, y, z)).normalize(); else o.D.set(0, 0, -1);
  o.track = 1;
}

const HOLDS = {
  long: {
    // against the shoulder, muzzle down and across: ready at an instant
    low(o, C) {
      V(o.D, -0.35, -0.55, -0.75).normalize(); shouldered(o, C); o.L = 'fore';
      o.pR.set(1, -0.45, 0.55); o.b[TW] = -0.12;
    },
    // across the breast, the muzzle up past the left shoulder
    port(o, C) {
      V(o.D, -0.72, 0.64, -0.22).normalize(); V(o.F, 3.7, -0.9, -C.cD / 2 - 2.3 - C.bu); o.L = 'fore'; o.pR.set(1, -0.8, 0.3); o.pL.set(-1, -0.8, 0);
      if (C.move === 2) { o.F.x += C.step * 0.5; o.F.y += Math.abs(C.step) * 0.5; o.D.x += C.step * 0.05; }
    },
    // over the right shoulder, the hand under the grip, the other arm free
    shoulder(o, C) {
      V(o.D, 0.13, 0.7, 0.7).normalize(); V(o.F, C.cW / 2 + 1.5, 2.0, -C.cD / 2 - 2.6); o.pR.set(0.9, -1, 0.1);
      if (C.move) o.F.y += Math.abs(C.step) * 0.25;
    },
    // lying in the crook of the left arm, broken off from the world: a hunter's way with it
    cradle(o, C) {
      V(o.D, -0.93, 0.26, -0.12).normalize(); V(o.F, 3.4, -0.7, -C.cD / 2 - 2.4 - C.bu); o.L = 'fore'; o.roll = 0.25; o.pR.set(1, -0.8, 0.4); o.pL.set(-1, -0.7, 0.4); o.b[SD] = -0.02;
    },
    // in one hand at its balance, down at the side
    trail(o, C) {
      relTo(o, -0.02, -0.12, -1); V(o.D, -0.05, -0.07, -1).normalize(); o.lv = 1; o.at = Math.min(3.4, C.M.f * 0.28); o.ay = 0.9;
    },
    // its butt on the ground, one hand on the barrel
    ground(o, C) {
      const M = C.M, tall = M.f - M.b, h = Math.min(tall - 1.5, C.hipH - 1.2);
      if (tall < 13.5 || C.move) { HOLDS.long.low(o, C); return; }
      V(o.D, -0.02, 1, 0.09).normalize(); o.at = h + M.b; o.ay = M.my * 0.9; V(o.F, C.cW / 2 + 2.6, h - C.hipH, -2.6); o.U.set(0, 0, 1); o.pR.set(1, -0.4, 0.5);
      o.b[SD] = 0.03;
    },
    aim(o, C) {
      const x = C.cW / 2 - 0.2, y = C.cH - 1.55, z = -C.cD / 2 + 0.2;
      toward(o, C, x, y, z); shouldered(o, C); o.L = 'fore'; o.pR.set(1, -0.45, 0.55);
      const b = o.b, w = side(C, 0.55); b[TW] = -w; b[PW] = -0.4 * w; b[BOW] = 0.1; b[NOD] = 0.1; b[COCK] = 0.15; feet(o, -2.5, -3.2, 3.1, 2.7, 0.8);
    },
    // from the hip: in a hurry, or a farmer with a shotgun
    hip(o, C) {
      const x = C.cW / 2 + 0.6, y = -0.9, z = -1.4;
      toward(o, C, x, y, z); V(o.F, x, y, z); o.L = 'fore'; o.pR.set(0.7, -0.2, 1);
      const b = o.b, w = side(C, 0.42); b[TW] = -w; b[PW] = -0.2 - 0.4 * (w - 0.42); b[BOW] = 0.05; feet(o, -3, -2.6, 3.2, 2.4, 1.2);
    },
    // it is a stick, to them: held by the barrel in both hands, the stock up over the shoulder
    club(o, C) {
      const M = C.M; o.at = clamp(M.b + 10.4, 2.4, Math.max(2.4, M.f - 3.3)); o.L = Math.min(M.f - 0.5, o.at + 2.7);
      V(o.F, 2.9, 2.6 + Math.sin(C.t * 2) * 0.15, -C.cD / 2 - 3.0 - C.bu * 0.5); V(o.D, -0.62, -0.74, -0.24).normalize(); o.U.set(0, 0.4, -1); o.pR.set(1, -0.7, 0.2); o.pL.set(-1, -0.7, 0.1);
      const b = o.b; b[TW] = -0.32; b[PW] = -0.18; b[BOW] = 0.12; feet(o, -2.8, -2.6, 3, 2.4, 1.2);
    },
    // held by someone who has never been shown: out in front, the stock in the armpit, the head as far back from it as it goes
    awk(o, C) {
      const x = C.cW / 2 - 0.6, y = 0.9, z = -C.cD / 2 - 2.0, k = C.bad;
      toward(o, C, x, y, z); o.D.x += Math.sin(C.t * 1.3) * 0.13 * k; o.D.y += (Math.sin(C.t * 0.9) * 0.09 + 0.05) * k; o.D.normalize();
      V(o.F, x, y, z); o.L = 'fore'; o.roll = Math.sin(C.t * 2.1) * 0.1 * k + 0.15; o.pR.set(1, 0.1, 0.4); o.pL.set(-1, -0.2, 0.2);
      const b = o.b; b[TW] = -0.12; b[BOW] = -0.12; b[NOD] = -0.12; b[COCK] = -0.2; b[LOOK] = 0.12; b[SHR] = 0.7; feet(o, -2.2, -0.4, 2.2, 0.8, 0.2);
    },
  },
  pistol: {
    // low in both hands before them
    low(o, C) { V(o.D, -0.04, -0.72, -0.69).normalize(); V(o.F, 1.3, -1.2, -C.cD / 2 - 3.2 - C.bu * 0.6); o.L = 'fore'; },
    // against the breast, pointed at the ground
    sul(o, C) { V(o.D, -0.62, -0.76, -0.2).normalize(); V(o.F, 2.2, 0.9, -C.cD / 2 - 1.8 - C.bu); o.L = 'fore'; o.pR.set(1, -0.6, 0.2); o.pL.set(-1, -0.6, 0.2); },
    // in the one hand, down along the thigh
    side(o) { relTo(o, -0.04, -0.93, -0.36); },
    // beside the head, the muzzle up
    high(o, C) { V(o.D, 0.03, 0.98, -0.16).normalize(); V(o.F, C.cW / 2 + 2.3, C.cH + 0.6, -C.cD / 2 - 1.4); o.pR.set(1, -1, 0.2); },
    // held out in both hands
    aim(o, C) {
      const x = 0.7, y = C.cH - 1.5, z = -C.cD / 2 - 5;
      toward(o, C, x, y, z); V(o.F, x, y, z); o.L = 'fore'; o.pR.set(1, -1, 0.3);
      const b = o.b; b[BOW] = 0.07; b[NOD] = 0.06; b[COCK] = 0.05; feet(o, -2.9, -1.7, 2.9, 1.3, 0.7);
    },
    // side on, the one arm straight out, the other hand on the hip: a duellist, or somebody very sure of themselves
    duel(o, C) {
      const x = 5.6, y = C.cH - 1.2, z = 0;
      toward(o, C, x, y, z); o.F.set(x, y, z).addScaledVector(o.D, C.R * 0.965); o.pR.set(0.4, -1, 0.2);
      o.L = 'at'; V(o.Lp, -C.cW / 2 - 0.6, -3.4, 0.6); o.pL.set(-1, 0.2, 0.7);
      const b = o.b; b[TW] = 0.62; b[PW] = 0.5; b[LOOK] = 0; b[NOD] = 0.02; feet(o, -0.6, 2.4, 0.9, -2.8, 0.3);
    },
    // tipped over on its side, high: seen in a hundred films
    cant(o, C) {
      const x = 2.6, y = C.cH - 0.2, z = -C.cD / 2 - 5.4;
      toward(o, C, x, y, z); V(o.F, x, y, z); o.roll = -1.25; o.pR.set(1, 0.35, 0.2);
      const b = o.b; b[TW] = 0.2; b[COCK] = 0.16; b[NOD] = -0.08; b[BOW] = 0.05; feet(o, -3, 0.8, 2.6, -1.2, 0.4);
    },
    // it is a stone with a handle, to them
    club(o, C) {
      V(o.F, C.cW / 2 + 3.6, 7.0, -1.5); V(o.D, 0.0, 0.92, -0.35).normalize(); o.pR.set(1, -0.9, 0); o.L = 'at'; V(o.Lp, -2.8, 2.2, -C.cD / 2 - 4.2); o.pL.set(-1, -0.8, 0.1);
      const b = o.b; b[TW] = -0.35; b[PW] = -0.18; b[BOW] = 0.1; feet(o, -2.7, -2.4, 2.8, 2.2, 1);
    },
    // stiff-armed, the face turned from it
    awk(o, C) {
      const x = 0.9, y = C.cH - 1.4, z = -C.R * 0.9, k = C.bad;
      toward(o, C, x, y, z); V(o.F, x, y, z); o.D.x += Math.sin(C.t * 1.5) * 0.12 * k; o.D.y += Math.sin(C.t * 1.1 + 1) * 0.1 * k; o.D.normalize(); o.L = 'fore';
      o.F.x += Math.sin(C.t * 7.3) * 0.12 * k; o.F.y += Math.sin(C.t * 8.9) * 0.12 * k;
      const b = o.b; b[BOW] = -0.1; b[LOOK] = 0.3 * k; b[COCK] = -0.24; b[NOD] = 0.05; b[SHR] = 0.8; feet(o, -2, 0.6, 2, 1.0, 0.1);
    },
  },
  heavy: {
    // hung from its handles before them, leaning back against the weight of it
    hang(o, C) {
      V(o.D, -0.06, -0.12, -1).normalize(); heavyAt(o, C); o.b[BOW] = -0.09; o.b[SD] = 0.03; if (C.move) { o.F.y += Math.abs(C.step) * 0.35; o.F.x += C.step * 0.3; } else feet(o, -2.8, -0.6, 3, 1.2, 0.4);
    },
    aim(o, C) {
      heavyAt(o, C); toward(o, C, o.F.x, o.F.y + (C.M.my || 0) * 0.5, o.F.z); o.b[BOW] = -0.05; o.b[TW] = -0.2; o.b[PW] = -0.12; feet(o, -3.4, -2.2, 3.6, 2.2, 1.3);
    },
    // it is all they can do to hold it off the ground
    awk(o, C) {
      heavyAt(o, C); o.F.y -= 0.7; toward(o, C, o.F.x, o.F.y, o.F.z); o.D.y -= 0.16 + Math.sin(C.t * 1.7) * 0.08; o.D.x += Math.sin(C.t * 1.1) * 0.12; o.D.normalize();
      o.b[BOW] = -0.22; o.b[SD] = 0.1; o.b[NOD] = -0.1; o.b[SHR] = 0.6; feet(o, -3.6, -1, 3.6, 1.6, 1.6);
    },
  },
  knife: {
    side(o, C) { swung(o, C, -0.05, -0.5, -0.86); },
    // point back along the forearm: hidden from in front
    reverse(o) { relTo(o, -0.05, 0.25, 0.97); },
    low(o, C) { V(o.D, -0.15, 0.1, -0.98).normalize(); V(o.F, C.cW / 2 + 1.4, -2.6, -C.cD / 2 - 2.4); o.pR.set(1, -0.5, 0.8); },
    guard(o, C) {
      V(o.F, 4.6 + Math.sin(C.t * 2.3) * 0.35, -0.7 + Math.sin(C.t * 3.1) * 0.3, -C.cD / 2 - 3.4); point(o, C, 0.12); o.pR.set(1, -0.6, 0.5);
      o.L = 'at'; V(o.Lp, -2.4, 2.4 + Math.sin(C.t * 2.7) * 0.3, -C.cD / 2 - 3.4); o.pL.set(-1, -0.8, 0.1);
      const b = o.b; b[TW] = 0.22; b[BOW] = 0.2; b[PW] = 0.15; feet(o, -2.6, 1.9, 2.4, -2.2, 1.5);
    },
  },
  sword: {
    side(o, C) { swung(o, C, -0.06, -0.5, -0.86); },
    shoulder(o, C) { V(o.D, 0.16, 0.5, 0.85).normalize(); V(o.F, C.cW / 2 + 1.7, 2.2, -C.cD / 2 - 2.2); o.U.set(0, 1, -0.6); o.pR.set(1, -1, 0.1); },
    // its point on the ground before them, both hands on the pommel
    cane(o, C) {
      const h = C.M.f; if (h < C.hipH - C.R * 0.62 || C.move) { HOLDS.sword.side(o, C); return; }
      const y = Math.min(h - C.hipH + 0.4, -0.5); V(o.D, 0, -1, -0.03).normalize(); V(o.F, 1.5, y, -C.cD / 2 - 3.2 - C.bu * 0.4); o.U.set(1, 0, 0); o.L = -1.6; o.pR.set(1, -0.4, 0.3); o.pL.set(-1, -0.4, 0.3);
    },
    guard(o, C) {
      V(o.F, 4.4, -0.2 + Math.sin(C.t * 2) * 0.15, -C.cD / 2 - 3.6); V(o.D, -0.3, 0.62, -0.72).normalize(); o.pR.set(1, -0.8, 0.4);
      o.L = 'at'; V(o.Lp, -4.2, 1.2, -C.cD / 2 - 2.2); o.pL.set(-1, -0.6, 0.4);
      const b = o.b; b[TW] = 0.28; b[PW] = 0.2; b[BOW] = 0.08; feet(o, -2.5, 2.3, 2.3, -2.4, 0.9);
    },
  },
  great: {
    side(o, C) { HOLDS.sword.side(o, C); }, shoulder(o, C) { HOLDS.sword.shoulder(o, C); }, cane(o, C) { HOLDS.sword.cane(o, C); },
    guard(o, C) {
      V(o.F, 1.7, -0.6 + Math.sin(C.t * 2) * 0.15, -C.cD / 2 - 3.8 - C.bu * 0.4); V(o.D, 0.04, 0.72, -0.69).normalize(); o.L = Math.max(-2.7, C.M.b + 0.8); o.pR.set(1, -0.8, 0.4);
      const b = o.b; b[TW] = -0.1; b[BOW] = 0.08; feet(o, -2.7, -2.3, 2.8, 2.4, 1);
    },
  },
  chop: {
    side(o, C) { swung(o, C, -0.05, -0.45, -0.89); }, shoulder(o, C) { HOLDS.sword.shoulder(o, C); },
    guard(o, C) {
      V(o.F, C.cW / 2 + 2.2, 3.4 + Math.sin(C.t * 2) * 0.15, -C.cD / 2 - 1.6); V(o.D, -0.12, 0.88, 0.2).normalize(); o.pR.set(1, -1, 0.3);
      o.L = 'at'; V(o.Lp, -2.8, 1.6, -C.cD / 2 - 3.8); o.pL.set(-1, -0.7, 0.2);
      const b = o.b; b[TW] = -0.25; b[BOW] = 0.12; b[PW] = -0.12; feet(o, -2.8, -2.4, 2.8, 2.2, 1.1);
    },
  },
  club: {
    side(o, C) { swung(o, C, -0.04, -0.55, -0.83); }, shoulder(o, C) { HOLDS.sword.shoulder(o, C); },
    // its head in the other palm, before them
    palm(o, C) { V(o.D, -0.97, 0.12, -0.2).normalize(); V(o.F, 3.7, -1.4, -C.cD / 2 - 2.6 - C.bu * 0.5); o.L = Math.min(C.M.f - 1.8, 8); o.pR.set(1, -0.6, 0.4); o.pL.set(-1, -0.6, 0.4); },
    // drawn back over the shoulder, the other hand held out: come on then
    guard(o, C) {
      V(o.F, C.cW / 2 + 3.9, 6.9 + Math.sin(C.t * 2) * 0.15, -0.6); V(o.D, 0.02, 0.66, 0.75).normalize(); o.pR.set(1, -0.9, 0);
      o.L = 'at'; V(o.Lp, -2.6, 2.4, -C.cD / 2 - 4.6); o.pL.set(-1, -0.8, 0.1);
      const b = o.b; b[TW] = -0.4; b[PW] = -0.2; b[BOW] = 0.1; feet(o, -2.7, -2.7, 2.9, 2.3, 1.2);
    },
  },
  axe: {
    side(o, C) { swung(o, C, -0.04, -0.6, -0.8); o.at = 2.2; },
    shoulder(o, C) { V(o.D, 0.12, 0.6, 0.79).normalize(); V(o.F, C.cW / 2 + 1.7, 2.0, -C.cD / 2 - 2.2); o.pR.set(1, -1, 0.1); },
    // across the thighs in both hands
    across(o, C) { V(o.D, -0.86, 0.5, -0.05).normalize(); V(o.F, 3.6, -3.2, -C.cD / 2 - 2.4); o.L = Math.min(5.6, C.M.f - 2.4); o.pR.set(1, -0.5, 0.4); o.pL.set(-1, -0.6, 0.3); if (C.move) o.F.y += Math.abs(C.step) * 0.3; },
    guard(o, C) {
      V(o.F, 3.1, 1.5 + Math.sin(C.t * 2) * 0.15, -C.cD / 2 - 2.8 - C.bu * 0.4); V(o.D, 0.62, 0.78, 0.05).normalize(); o.L = Math.max(-2.7, C.M.b + 0.7); o.U.set(0.2, 0.2, 1); o.pR.set(1, -0.6, 0.2);
      const b = o.b; b[TW] = -0.3; b[PW] = -0.18; b[BOW] = 0.12; feet(o, -2.9, -2.6, 3, 2.4, 1.2);
    },
  },
  spear: {
    // upright beside them, its butt on the ground
    stand(o, C) {
      const M = C.M, h = clamp(C.hipH + 0.6, -M.b, M.f - 5), off = C.move ? 1.4 : 0;
      V(o.D, 0.02, 1, 0.03).normalize(); o.at = Math.min(h + M.b, M.f * 0.42); V(o.F, C.cW / 2 + 3, o.at - M.b - C.hipH + off, -2.2); o.U.set(0, 0, 1); o.pR.set(1, -0.5, 0.6);
    },
    shoulder(o, C) { V(o.D, 0.06, 0.42, 0.9).normalize(); o.at = 1; V(o.F, C.cW / 2 + 1.9, 2.8, -C.cD / 2 - 2.6); o.pR.set(1, -1, 0.1); },
    trail(o) { relTo(o, 0, 0.02, -1); V(o.D, -0.04, 0.05, -1).normalize(); o.lv = 1; o.at = 1.5; },
    guard(o, C) {
      // levelled, the back hand at the hip, the other well forward along it
      const M = C.M; o.at = Math.max(-4.2, M.b + 3); V(o.F, C.cW / 2 + 1.2, -0.9 + Math.sin(C.t * 2) * 0.15, 0.6); point(o, C, 0.02); o.L = 4.6; o.pR.set(1, -0.1, 0.7); o.pL.set(-0.9, -1, 0);
      const b = o.b; b[TW] = -0.62; b[PW] = -0.35; b[BOW] = 0.12; feet(o, -2.4, -3.3, 2.9, 2.9, 1.5);
    },
  },
  whip: {
    side(o, C) { swung(o, C, -0.05, -0.7, -0.7); },
    guard(o, C) {
      V(o.F, C.cW / 2 + 4.9, 5.8 + Math.sin(C.t * 1.8) * 0.3, 0.6); V(o.D, 0.18, 0.8, 0.56).normalize(); o.pR.set(1, -0.9, 0);
      o.L = 'at'; V(o.Lp, -4.6, 1.2, -C.cD / 2 - 3.4); o.pL.set(-1, -0.6, 0.3);
      const b = o.b; b[TW] = -0.3; b[PW] = -0.15; b[BOW] = 0.02; feet(o, -2.6, -2.3, 2.8, 2.2, 0.6);
    },
  },
  prod: {
    side(o, C) { swung(o, C, -0.05, -0.62, -0.78); },
    shoulder(o, C) { V(o.D, 0.12, 0.62, 0.78).normalize(); V(o.F, C.cW / 2 + 1.7, 1.6, -C.cD / 2 - 2.4); o.pR.set(1, -1, 0.1); },
    // both hands on it across them
    port(o, C) { V(o.D, -0.7, 0.68, -0.2).normalize(); V(o.F, 3.7, -1.6, -C.cD / 2 - 2.6 - C.bu * 0.6); o.L = 4.4; o.pR.set(1, -0.7, 0.3); o.pL.set(-1, -0.7, 0.2); },
    // levelled, side on to them, the other hand up out of its way
    guard(o, C) {
      V(o.F, C.cW / 2 + 1.4, 0.4 + Math.sin(C.t * 2.2) * 0.2, -C.cD / 2 - 2.6); point(o, C, 0.05); o.pR.set(1, -0.6, 0.6);
      o.L = 'at'; V(o.Lp, -3.6, 2.6, -C.cD / 2 - 2.8); o.pL.set(-1, -0.8, 0.2);
      const b = o.b; b[TW] = 0.3; b[PW] = 0.2; b[BOW] = 0.14; feet(o, -2.5, 2.4, 2.3, -2.6, 1.3);
    },
  },
};
HOLDS.pistol2 = {
  low(o, C) { V(o.D, -0.42, -0.62, -0.66).normalize(); V(o.F, C.cW / 2 - 0.4, -1.4, -C.cD / 2 - 2.4 - C.bu * 0.4); o.L = 'fore'; },
  port(o, C) { V(o.D, -0.62, 0.76, -0.2).normalize(); V(o.F, 3.3, -0.6, -C.cD / 2 - 2.6 - C.bu); o.L = 'fore'; if (C.move === 2) { o.F.x += C.step * 0.5; o.F.y += Math.abs(C.step) * 0.4; } },
  side(o, C) { swung(o, C, -0.04, -0.6, -0.8); },
  shoulder(o, C) { V(o.D, 0.1, 0.94, 0.3).normalize(); V(o.F, C.cW / 2 + 1.9, 2.6, -C.cD / 2 - 1.8); o.pR.set(1, -1, 0.1); },
  aim(o, C) {
    const x = 2.0, y = C.cH - 2.0, z = -C.cD / 2 - 3.6;
    toward(o, C, x, y, z); V(o.F, x, y, z); o.L = 'fore'; o.pR.set(1, -0.7, 0.4);
    const b = o.b; b[TW] = -0.24; b[PW] = -0.1; b[BOW] = 0.13; b[NOD] = 0.08; b[COCK] = 0.08; feet(o, -2.8, -2.5, 3, 2, 1);
  },
  hip(o, C) { HOLDS.long.hip(o, C); }, awk(o, C) { HOLDS.long.awk(o, C); }, club(o, C) { HOLDS.long.club(o, C); },
};
HOLDS.heavy.club = HOLDS.heavy.hang;

// the stock against the shoulder, the grip as far ahead of it as the gun has it
function shouldered(o, C) {
  o.F.set(C.cW / 2 - 0.2, C.cH - 1.55, -C.cD / 2 + 0.2).addScaledVector(o.D, -C.M.sx); o.F.y -= C.M.sy * 0.6;
}
// how far they turn their side to what they aim at: as far as it takes for the left hand to get to the gun across them (rad)
function side(C, usual) { return C.k < 1 ? clamp(Math.acos(clamp((0.76 * C.R) / (C.sx + C.cW / 2 - 0.2), 0.4, 1)), usual, 1.05) : usual; }
// a minigun by its two top handles; a projector on the right hip, its side handle in the other hand
function heavyAt(o, C) {
  const n = Math.min(1, (1 - (C.k ?? 1)) * 3), x = (a) => a + (1.3 - a) * n;                  // (short arms: before the middle of them, and higher)
  if (C.M.dn < -3) V(o.F, x(C.cW / 2 - 1.2), -2.7 + n * 2.7, -C.cD / 2 - 3.2 - C.bu * 0.3); else V(o.F, x(C.cW / 2 + 0.6), -3.4 + n * 1.3, -C.cD / 2 - 2.6 - C.bu * 0.3 * n);
  o.L = 'fore'; o.pR.set(1, -0.2, 0.8); o.pL.set(-1, -0.3, 0.5);
}
// a point kept on them
function point(o, C, up) {
  if (C.aim) { o.D.copy(C.aim).sub(o.F).normalize(); o.D.y += up; o.D.normalize(); o.track = 1; } else V(o.D, -0.2, 0.15, -0.96).normalize();
}

// which hold it is: kind, what they are doing with it ('rest' | 'aim' | 'awk'), the carry that is theirs, how fast they go
export function holdName(kind, doing, carry, move) {
  const T = HOLDS[kind] || HOLDS.club, melee = INFIST.has(kind);
  if (doing === 'aim') return melee ? 'guard' : carry && carry.aim && T[carry.aim] ? carry.aim : 'aim';
  if (doing === 'awk') return melee ? 'guard' : 'awk';
  const c = carry && carry.rest && T[carry.rest] ? carry.rest : REST[kind];
  if (move === 2) return kind === 'long' || kind === 'pistol2' ? 'port' : kind === 'heavy' ? 'hang' : kind === 'axe' ? 'across' : kind === 'spear' ? 'trail' : 'side';
  if (move === 1) return WALK[c] && T[WALK[c]] ? WALK[c] : c;
  return c;
}
const REST = { long: 'low', pistol: 'low', pistol2: 'low', heavy: 'hang', knife: 'side', sword: 'side', great: 'shoulder', chop: 'side', club: 'side', axe: 'across', spear: 'stand', whip: 'side', prod: 'side' };
// (what cannot be walked with)
const WALK = { ground: 'trail', cane: 'side', palm: 'side', sul: 'side' };
export const CARRIES = Object.fromEntries(Object.entries(HOLDS).map(([k, T]) => [k, Object.keys(T).filter((n) => !['aim', 'guard', 'awk', 'hip', 'duel', 'cant', 'club'].includes(n))]));

// write that hold into o
export function hold(o, kind, name, C) {
  const T = HOLDS[kind] || HOLDS.club, f = T[name] || T[REST[kind]] || T.side;
  clearHold(o); f(o, C);
  return o;
}
