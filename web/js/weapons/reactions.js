// How a body takes a blow (person.js and npcweapon.js call this in the middle of posing someone).
//
// Three things on top of one another, over whatever the person was doing:
//
//   the jolt     the push itself. The pelvis, the back, the head and the limbs hang on springs; a blow kicks them the way it
//                went and by where it landed - a board to the right shoulder turns that side back and flings the arm, a
//                fist in the belly folds the body over itself while the hips go back, a slap on the head snaps it round
//                and the neck brings it home. Blows add up: a burst of fire rattles somebody like a doll.
//   the move     what the person then does about it (moves.js: a library by what did the harm and where): doubled over with
//                both arms round the belly, hopping on one foot with the shin in both hands, locked rigid and shaking with
//                the current through them, arched away from a lash with a hand slapped to the welt. The hands go to the
//                very spot that was struck, on whichever limb it is, and stay on it as it moves.
//   what is left the aftermath the server sends (bd in the snapshot) as long as it lasts: a limp, an arm that hangs or is
//                carried across the body, a hand kept pressed to the wound, no breath, a swimming head, a tremor.
//
// The feet stay where they stood unless a move lifts them (the legs are solved to them again under the rocked pelvis:
// gait.js legTo); on the move the walk keeps the legs and the move keeps the rest. Going down is fall.js.
//
// Signs, everywhere here: bow + forward; tw + to their left (the right side coming forward); sd + leaning to their right;
// nod + chin down; look + to their left; cock + the head tipped to the right; hips hx right, hy up, hz back (skin px).
// A move is written as if the struck side were the right one and mirrored for the left: near is the struck side.
import * as THREE from 'three';
import { footOf, legTo } from '../gait.js';
import { solveArm } from './ik.js';
import { moveFor, classOf, KICK } from './moves.js';

const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const TAU = Math.PI * 2;

// ------------------------------------------------------------------------------------------------- channels
// what a move may drive (moves.js); those marked m are mirrored with the struck side
export const CH = ['bow', 'tw', 'sd', 'hx', 'hy', 'hz', 'ht', 'hw', 'hr', 'nod', 'look', 'cock', 'wl', 'nfx', 'nfy', 'nfz', 'ffx', 'ffy', 'ffz',
  'kn', 'kf', 'shrug', 'shake', 'gun', 'toes'];
const MIRROR = new Set(['tw', 'sd', 'hx', 'hw', 'hr', 'look', 'cock', 'nfx', 'ffx']);
const IX = Object.fromEntries(CH.map((c, i) => [c, i]));
const NC = CH.length;

// the springs: how fast each part swings back (Hz), how soon it settles (damping ratio), how far it may go
const SPR = {
  bow: [2.2, 0.34, 0.75], tw: [2.0, 0.34, 0.8], sd: [2.3, 0.36, 0.6], hx: [2.7, 0.5, 3], hy: [3.4, 0.55, 3], hz: [2.7, 0.5, 3.4],
  ht: [2.6, 0.45, 0.4], hw: [2.2, 0.4, 0.5], hr: [2.6, 0.45, 0.35], nod: [2.9, 0.3, 0.95], look: [2.7, 0.33, 1.1], cock: [2.8, 0.32, 0.75],
  aLx: [1.7, 0.3, 1.6], aLz: [1.8, 0.3, 1.3], eL: [2.2, 0.32, 1.3], aRx: [1.7, 0.3, 1.6], aRz: [1.8, 0.3, 1.3], eR: [2.2, 0.32, 1.3],
  fLx: [2.4, 0.45, 4], fLz: [2.4, 0.45, 5], fRx: [2.4, 0.45, 4], fRz: [2.4, 0.45, 5],
};
const SK = Object.keys(SPR), NS = SK.length, SI = Object.fromEntries(SK.map((k, i) => [k, i]));
const SW = SK.map((k) => SPR[k][0] * TAU), SZ = SK.map((k) => SPR[k][1]), SL = SK.map((k) => SPR[k][2]);
const H_STEP = 1 / 120;

// a value along flat keys [t, v, t, v, ...] - from 0 at 0 and back to 0 at T - as one flowing line (monotone cubic)
export function along(keys, t, T) {
  const n = keys.length / 2;
  // (key i, with one before the first and one after the last)
  const kt = (i) => i < 0 ? 0 : i >= n ? Math.max(T, keys[n * 2 - 2]) : keys[i * 2];
  const kv = (i) => i < 0 || i >= n ? 0 : keys[i * 2 + 1];
  if (t <= 0) return 0;
  if (t >= T) return keys[n * 2 - 2] >= T ? keys[n * 2 - 1] : 0;
  let i = -1;
  while (i < n - 1 && t >= keys[(i + 1) * 2]) i++;
  const t0 = kt(i), t1 = kt(i + 1), v0 = kv(i), v1 = kv(i + 1), d = t1 - t0;
  if (d < 1e-6) return v1;
  const u = (t - t0) / d, s = (v1 - v0) / d;
  // the slope at each end: none where the line turns, else the gentler of the two beside it
  const sl = (a, b) => a * b <= 0 ? 0 : (2 * a * b) / (a + b);
  const da = t0 - kt(i - 1), db = kt(i + 2) - t1;
  const sa = i >= 0 && da > 1e-6 ? (v0 - kv(i - 1)) / da : i < 0 ? 0 : s, sb = i + 1 < n && db > 1e-6 ? (kv(i + 2) - v1) / db : 0;
  const m0 = (i < 0 ? s * 0.6 : sl(sa, s)) * d, m1 = (i + 1 >= n ? 0 : sl(s, sb)) * d;
  const u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * v0 + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * v1 + (u3 - u2) * m1;
}

// ------------------------------------------------------------------------------------------------- places on a body
// A place a hand can go: on which joint, where in its frame (skin px), and which way is out of the body there. The hand's
// middle ends a palm's thickness off the skin.
const PALM = 1.35;
const S_ = { j: 'chest', p: new THREE.Vector3(), n: new THREE.Vector3() };
function boxPlace(j, cx, cy, cz, w, h, d, f, u, v, out) {
  out.j = j;
  const y = cy + h / 2 - v * h;
  if (f === 1) { out.p.set(cx - w / 2 + u * w, y, cz + d / 2); out.n.set(0, 0, 1); }
  else if (f === 2) { out.p.set(cx - w / 2, y, cz - d / 2 + u * d); out.n.set(-1, 0, 0); }
  else if (f === 3) { out.p.set(cx + w / 2, y, cz + d / 2 - u * d); out.n.set(1, 0, 0); }
  else { out.p.set(cx + w / 2 - u * w, y, cz - d / 2); out.n.set(0, 0, -1); }
  return out;
}
// the skin at a body part's face (0 front, 1 back, 2 left, 3 right) and place on it (u, v 0..1 - as partAt reads them)
export function skinAt(B, part, f, u, v, out = S_) {
  const s = part.startsWith('l_') ? 'L' : 'R';
  switch (part) {
    case 'head': return boxPlace('head', 0, 4, 0, 8.4, 8, 8.4, f, u, v, out);
    case 'neck': return boxPlace('chest', 0, B.chestH + 0.3, 0, 5, 1.6, B.chestD, f, u, v, out);
    case 'chest': return boxPlace('chest', 0, B.chestH / 2, 0, B.chestW, B.chestH, B.chestD, f, u, v, out);
    case 'back': return v < 0.6 ? boxPlace('chest', 0, B.chestH / 2, 0, B.chestW, B.chestH, B.chestD, 1, u, v / 0.6, out)
      : boxPlace('spine', 0, B.waistH / 2, 0, B.waistW, B.waistH, B.waistD, 1, u, (v - 0.6) / 0.4, out);
    case 'abdomen': return boxPlace('spine', 0, B.waistH / 2, 0, B.waistW, B.waistH + 1, B.waistD, f, u, v, out);
    case 'pelvis': case 'buttocks': return boxPlace('hips', 0, B.hipsH / 2, B.hipsZ, B.hipsW, B.hipsH, B.hipsD, part === 'buttocks' ? 1 : f, u, v, out);
    case 'l_upper_arm': case 'r_upper_arm': return boxPlace('shoulder' + s, 0, 1.5 - B.upperArm / 2, 0, B.armW, B.upperArm, B.armD, f, u, v, out);
    case 'l_forearm': case 'r_forearm': return boxPlace('elbow' + s, 0, -B.lowerArm * 0.33 + 0.2, 0, B.armW, B.lowerArm * 0.62, B.armD, f, u, v, out);
    case 'l_hand': case 'r_hand': return boxPlace('elbow' + s, 0, -B.lowerArm * 0.83, 0, B.armW, B.lowerArm * 0.34, B.armD, f, u, v, out);
    case 'l_thigh': case 'r_thigh': return boxPlace('hip' + s, 0, -B.thighLen / 2 + 0.35, 0, B.legW, B.thighLen, B.legD, f, u, v, out);
    case 'l_shin': case 'r_shin': return boxPlace('knee' + s, 0, -B.shinLen * 0.42, 0, B.shinW, B.shinLen * 0.8, B.shinD, f, u, v, out);
    case 'l_foot': case 'r_foot': return boxPlace('knee' + s, 0, -B.shinLen * 0.92, 0, B.shinW, B.shinLen * 0.16, B.shinD, f, u, v, out);
    default: return boxPlace('chest', 0, B.chestH / 2, 0, B.chestW, B.chestH, B.chestD, f, u, v, out);
  }
}

// ... and the other way round: how far along its part a place on a limb is (y in the joint's frame; the cubes that fill a bent
// elbow or knee reach past the end of it): [whether it is the hand or the foot, v]
export function limbAt(B, joint, y) {
  const A = B.lowerArm, L = B.shinLen;
  if (joint.startsWith('shoulder')) return [false, (1.5 - y) / B.upperArm];
  if (joint.startsWith('elbow')) return y < 0.1 - 0.65 * A ? [true, (-0.66 * A - y) / (0.34 * A)] : [false, (0.2 - 0.02 * A - y) / (0.62 * A)];
  if (joint.startsWith('knee')) return y < -0.83 * L ? [true, (-0.84 * L - y) / (0.16 * L)] : [false, (-0.02 * L - y) / (0.8 * L)];
  return [false, (0.35 - y) / B.thighLen];
}

// named places: (B, h: this hand's side -1/1, n: the struck side -1/1, out)
const put = (o, j, x, y, z, a = 0, b = 0, c = -1) => { o.j = j; o.p.set(x, y, z); o.n.set(a, b, c); return o; };
const PLACES = {
  belly: (B, h, n, o) => put(o, 'spine', h * 1.3, 0.6 - h * 0.5, -B.waistD / 2 - (h > 0 ? 0.9 : 0)),
  bellylow: (B, h, n, o) => put(o, 'hips', h * 1.2, B.hipsH - 0.4 - h * 0.4, -B.hipsD / 2 + B.hipsZ - (h > 0 ? 0.9 : 0)),
  groin: (B, h, n, o) => put(o, 'hips', h * 0.8, 0.8 + (h > 0 ? 0.6 : 0), -B.hipsD / 2 + B.hipsZ - (h > 0 ? 0.8 : 0)),
  ribs: (B, h, n, o) => h === n ? put(o, 'chest', n * (B.chestW / 2), 1.2, -0.6, n, 0, -0.4) : put(o, 'chest', n * (B.chestW / 2 - 0.4), 1.6, -B.chestD / 2, n * 0.4, 0, -1),
  heart: (B, h, n, o) => put(o, 'chest', h * 1.4, B.chestH * 0.55 - h * 0.4, -B.chestD / 2 - B.bust - (h > 0 ? 0.8 : 0)),
  collar: (B, h, n, o) => put(o, 'chest', n * B.chestW * 0.28, B.chestH - 1, -B.chestD / 2),
  // the head
  face: (B, h, n, o) => put(o, 'head', h * 1.9, 3.2, -4.2),
  eyes: (B, h, n, o) => put(o, 'head', h * 2, 4.6, -4.2),
  mouth: (B, h, n, o) => put(o, 'head', h * 0.7, 1.7, -4.2),
  nose: (B, h, n, o) => put(o, 'head', h * 0.6, 2.4, -4.4),
  jaw: (B, h, n, o) => put(o, 'head', h * 3.4, 1.4, -2.6, h * 0.8, 0, -0.7),
  brow: (B, h, n, o) => put(o, 'head', h * 1.8, 6.4, -4.2),
  temple: (B, h, n, o) => put(o, 'head', h * 4.2, 5, -1.4, h, 0, -0.1),
  ear: (B, h, n, o) => put(o, 'head', h * 4.2, 3.6, 0, h, 0, 0),
  crown: (B, h, n, o) => put(o, 'head', h * 2.2, 8, -0.5, h * 0.3, 1, 0),
  backhead: (B, h, n, o) => put(o, 'head', h * 2, 4.4, 4.2, 0, 0, 1),
  throat: (B, h, n, o) => put(o, 'chest', h * 1.1, B.chestH - 0.1, -B.chestD / 2 - 0.4),
  nape: (B, h, n, o) => put(o, 'chest', h * 1.5, B.chestH + 0.3, B.chestD / 2 + 0.2, 0, 0.2, 1),
  // the back and below
  lowback: (B, h, n, o) => put(o, 'hips', h * 2, B.hipsH, B.hipsD / 2 + B.hipsZ - 0.2, 0, 0, 1),
  seat: (B, h, n, o) => put(o, 'hips', h * 2.2, 1.9, B.hipsD / 2 + B.hipsZ, 0, 0, 1),
  overback: (B, h, n, o) => put(o, 'chest', h * 2.4, B.chestH - 0.4, B.chestD / 2 + 0.2, 0, 0.3, 1),
  hipbone: (B, h, n, o) => put(o, 'hips', h * B.hipsW / 2, 2.6, -0.6, h, 0, -0.3),
  thigh: (B, h, n, o) => put(o, 'hip' + (h < 0 ? 'L' : 'R'), 0, -B.thighLen * 0.55, -B.legD / 2),
  knee: (B, h, n, o) => put(o, 'hip' + (h < 0 ? 'L' : 'R'), 0, -B.thighLen + 0.6, -B.legD / 2 - 0.2),
  // the struck leg, held in both hands: the thigh, the knee drawn up, the shin
  nthigh: (B, h, n, o) => put(o, 'hip' + (n < 0 ? 'L' : 'R'), h * 0.9, -B.thighLen * (h === n ? 0.45 : 0.7), -B.legD / 2),
  nknee: (B, h, n, o) => put(o, 'knee' + (n < 0 ? 'L' : 'R'), h * 1.5, -0.6, -B.shinD / 2 + 0.2, h * 0.7, 0, -1),
  nshin: (B, h, n, o) => put(o, 'knee' + (n < 0 ? 'L' : 'R'), h * 0.8, -B.shinLen * (h === n ? 0.35 : 0.6), -B.shinD / 2),
  nfoot: (B, h, n, o) => put(o, 'knee' + (n < 0 ? 'L' : 'R'), h * 0.8, -B.shinLen + 1.2, -B.shinD / 2 + 0.3),
  // the struck arm, taken hold of by the other hand
  narm: (B, h, n, o) => put(o, 'shoulder' + (n < 0 ? 'L' : 'R'), -n * 0.2, -B.upperArm * 0.4, -B.armD / 2),
  nelbow: (B, h, n, o) => put(o, 'elbow' + (n < 0 ? 'L' : 'R'), 0, -0.4, -B.armD / 2),
  nwrist: (B, h, n, o) => put(o, 'elbow' + (n < 0 ? 'L' : 'R'), 0, -B.lowerArm + 2.6, -B.armD / 2),
  nhand: (B, h, n, o) => put(o, 'elbow' + (n < 0 ? 'L' : 'R'), 0, -B.lowerArm + 1, -B.armD / 2),
  armpit: (B, h, n, o) => put(o, 'chest', -h * (B.chestW / 2 - 0.6), B.chestH - 3.2, -B.chestD / 2 + 0.4),     // tucked under the other arm
  // carried across the body; held close; the fists drawn up under the chin
  sling: (B, h, n, o) => put(o, 'spine', -h * 0.6, 1.4, -B.waistD / 2 - 0.2),
  chestmid: (B, h, n, o) => put(o, 'chest', h * 1.2, B.chestH * 0.62, -B.chestD / 2 - B.bust),
  chin: (B, h, n, o) => put(o, 'chest', h * 1.3, B.chestH - 0.6, -B.chestD / 2 - 1.2),
  hug: (B, h, n, o) => put(o, 'chest', -h * (B.chestW / 2 - 0.2), 1.6 + h * 0.5, -B.chestD / 2 - (h > 0 ? 1 : 0)),
  // in the air: out for balance, up before the face, held off at arm's length
  out: (B, h, n, o) => put(o, 'chest', h * (B.chestW / 2 + 7.6), B.chestH - 1.2, -1.5, 0, 0, 0),
  outlow: (B, h, n, o) => put(o, 'chest', h * (B.chestW / 2 + 6), 0.6, -1, 0, 0, 0),
  back: (B, h, n, o) => put(o, 'chest', h * (B.chestW / 2 + 3), -1.6, 6, 0, 0, 0),
  guard: (B, h, n, o) => put(o, 'chest', h * 1.5, B.chestH + 1.8, -B.chestD / 2 - 4.6, 0, 0, 0),
  ward: (B, h, n, o) => put(o, 'chest', h * 2.4, B.chestH - 0.6, -B.chestD / 2 - 6.4, 0, 0, 0),
  look: (B, h, n, o) => put(o, 'chest', h * 1.8, B.chestH - 2.4, -B.chestD / 2 - 5, 0, 0, 0),                  // held up to be looked at
  floor: (B, h, n, o) => put(o, 'root', h * (B.chestW / 2 + 0.6), 1.5, -6.5, 0, 0, 0),
};
// where the elbow goes for each: up and out for the head, back for the back, down and out for the rest
const POLES = {
  face: [0.9, -0.5, 0], eyes: [0.9, -0.4, 0], mouth: [0.9, -0.7, 0], nose: [0.9, -0.7, 0], jaw: [1, -0.7, 0.2], brow: [1, -0.2, 0.1], temple: [1, -0.1, 0.1], ear: [1, 0, 0.3],
  crown: [1, 0.3, 0.2], backhead: [1, 0.5, -0.2], nape: [1, 0.4, -0.1], overback: [0.8, 1, -0.2], throat: [0.8, -0.8, 0.1], collar: [0.7, -0.8, 0.3],
  lowback: [1, 0.1, 0.9], seat: [1, 0.2, 1], back: [0.6, 0, 1], ribs: [1, -0.4, 0.9], hipbone: [1, 0, 0.8], armpit: [0.6, -1, 0.1], out: [0, -1, 0.4], outlow: [0.3, -0.6, 1],
  guard: [1, -0.8, 0], ward: [0.8, -1, 0.1], thigh: [1, 0, 0.6], knee: [1, 0, 0.5], nthigh: [1, 0, 0.5], nknee: [1, 0, 0.4], nshin: [1, 0.1, 0.3], nfoot: [1, 0.2, 0.2],
  floor: [0.7, 0, 1], hug: [0.8, -0.7, -0.2], chin: [0.7, -1, 0.1], look: [0.6, -1, 0.2], sling: [0.9, -0.6, 0.5],
};
const POLE = [0.9, -0.8, 0.35];

const _p = new THREE.Vector3(), _n = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _e = new THREE.Euler(), _a = new THREE.Vector3(),
  _b = new THREE.Vector3(), _pole = new THREE.Vector3();
const up = (o, v) => v.multiply(o.scale).applyQuaternion(o.quaternion).add(o.position);
const down = (o, v) => v.sub(o.position).applyQuaternion(_q.copy(o.quaternion).invert());
const turnUp = (o, v) => v.applyQuaternion(o.quaternion), turnDown = (o, v) => v.applyQuaternion(_q.copy(o.quaternion).invert());
// a point in a joint's frame, in the chest's (and a direction with it)
export function toChest(j, name, p, n) {
  const U = (o) => { up(o, p); if (n) turnUp(o, n); }, D = (o) => { down(o, p); if (n) turnDown(o, n); };
  switch (name) {
    case 'chest': return p;
    case 'head': U(j.head); U(j.neck); return p;
    case 'neck': U(j.neck); return p;
    case 'spine': D(j.chest); return p;
    case 'hips': D(j.spine); D(j.chest); return p;
    case 'root': D(j.hips); D(j.spine); D(j.chest); return p;
    case 'hipL': case 'hipR': U(j[name]); D(j.spine); D(j.chest); return p;
    case 'kneeL': case 'kneeR': U(j[name]); U(j[name === 'kneeL' ? 'hipL' : 'hipR']); D(j.spine); D(j.chest); return p;
    case 'shoulderL': case 'shoulderR': U(j[name]); return p;
    case 'elbowL': case 'elbowR': U(j[name]); U(j[name === 'elbowL' ? 'shoulderL' : 'shoulderR']); return p;
    default: return p;
  }
}

// ------------------------------------------------------------------------------------------------- one hand of a move
class Hand {
  constructor(side) {
    this.side = side; this.h = side === 'L' ? -1 : 1;
    this.w = 0; this.tg = null; this.act = null; this.t0 = 0; this.bt = 0.16; this.key = '';
    this.fq = new THREE.Quaternion(); this.fe = 0;                  // the pose it left
    this.q = new THREE.Quaternion(); this.e = 0;                    // the pose it is in
  }
}

// ------------------------------------------------------------------------------------------------- the reactions of one body
export class BodyReact {
  constructor(model) {
    this.m = model;
    this.x = new Float32Array(NS); this.v = new Float32Array(NS); this.busy = false;     // the springs
    this.progs = [];                     // the moves in play, the newest last: {P, t, w, q}
    this.o = new Float32Array(NC);       // what they add up to this frame
    this.tw = [];                        // after-twitches: {t, end, rate, amp}
    this.L = new Hand('L'); this.R = new Hand('R');
    this.k = 1; this.stoop = 0; this.need = -1; this._low = false; this.bowed = 0;                       // (stoop: how far they bend to reach)
    this.t = 0; this.shake = 0; this.tremor = 0;
    this.hits = [];                      // when the last few landed
    this.af = { limpL: 0, limpR: 0, armL: 0, armR: 0, hold: 0, wind: 0, daze: 0, chill: 0, hunch: 0 };          // the aftermath, eased
    this.wound = null;                   // {part, f, u, v}: where the hand is kept
    this.gun = 0;                        // how far a blow has knocked their aim off (npcweapon.js)
    this.gunX = 0; this.gunY = 0;
    this.off = false;                    // the other hand has left the gun
    this.seed = 1 + Math.floor((this.m.app && this.m.app.seed || 7) % 100000);
    this.n = 0;
  }

  _rnd() { this.seed = (this.seed * 16807) % 2147483647; return this.seed / 2147483647; }

  get live() {
    const a = this.af;
    return this.busy || this.progs.length > 0 || this.L.w > 0.001 || this.R.w > 0.001 || this.tremor > 0 || this.tw.length > 0
      || this.stoop > 0 || a.limpL + a.limpR + a.armL + a.armR + a.hold + a.wind + a.daze + a.chill + a.hunch > 0.004;
  }

  // (every move let go, the hands with it: held in a device, down on the ground)
  drop() { for (const p of this.progs) p.out = true; }

  kick(k, peak) { const i = SI[k]; this.v[i] += peak * SW[i] * 1.45; this.busy = true; }

  // a blow. q: {r, part, dir [x, z] (the way it went, in the world), sev, dt, ev, f, u, v (where on the part), g: how well
  // they bear it 0..1, a: what with, n: how many at once}. Returns where on the skin it landed, worked out where nobody
  // said: {part, f, u, v}
  hit(q) {
    const m = this.m, yaw = m._yaw || 0, d = q.dir || [0, 0];
    this.t = m.t;
    const s = clamp(q.sev ?? 0.3), part = q.part || 'chest', cls = classOf(q.dt, q.a, s);
    let pr = d[0] * Math.cos(yaw) - d[1] * Math.sin(yaw), pf = -d[0] * Math.sin(yaw) - d[1] * Math.cos(yaw);
    const len = Math.hypot(pr, pf);
    if (len > 0.01) { pr /= len; pf /= len; } else { pr = (this._rnd() - 0.5) * 0.6; pf = -0.4; }
    // which face it landed on: told, or the one toward where it came from
    let f = q.f;
    if (f === undefined || f === null) f = Math.abs(pf) >= Math.abs(pr) ? (pf < 0 ? 0 : 1) : (pr < 0 ? 3 : 2);
    if (part === 'back' || part === 'buttocks') f = 1;
    const u = Number.isFinite(q.u) ? q.u : 0.25 + this._rnd() * 0.5, v = Number.isFinite(q.v) ? q.v : 0.3 + this._rnd() * 0.4;
    // which side of them: the limb's, else where on the front or back it is
    let side = part.startsWith('l_') ? 'L' : part.startsWith('r_') ? 'R' : f === 2 ? 'L' : f === 3 ? 'R' : null;
    const off = f === 0 ? 1 - 2 * u : f === 1 ? 2 * u - 1 : f === 3 ? 1 : -1;       // (across the body, + their right)
    if (!side) side = Math.abs(off) > 0.12 ? (off > 0 ? 'R' : 'L') : (this._rnd() < 0.5 ? 'L' : 'R');
    const n = side === 'L' ? -1 : 1;
    this._jolt(part, f, n, off, pr, pf, (KICK[cls] || 0.6) * (0.4 + 0.8 * s) * (q.n > 1 ? 1.15 : 1));
    this.n++;
    this.hits.push(this.t); if (this.hits.length > 6) this.hits.shift();
    if (cls === 'shock' || cls === 'neural') this.tremor = Math.max(this.tremor, 3 + s * 7);
    const at = { part, f, u, v };
    if (q.dead) return at;
    const rapid = this.hits.length >= 3 && this.t - this.hits[this.hits.length - 3] < 0.75;
    const Q = { cls, dt: q.dt, part, f, u, v, side, n, s, g: clamp(q.g || 0), pr: pr * n, pf, rapid, armed: !!(m.arms && m.arms.w), both: !!(m.arms && m.arms.w && m.arms.hold !== 'hand' && m.arms.hold !== 'pistol'),
      kid: (m.B.grow ?? 1) < 0.8, fem: m.B.fem > 0.5, ev: q.ev || [], a: q.a, rnd: () => this._rnd(), k: this.n, pick: q.pick };
    // a light blow in the middle of the answer to a heavy one only rocks them
    const cur = this.progs[this.progs.length - 1];
    if (cur && cur.t < 0.4 * cur.P.T && cur.q.s > s * 1.35 && cur.q.cls !== cls) return at;
    const P = moveFor(Q);
    if (!P) return at;
    for (const p of this.progs) p.out = true;
    this.progs.push({ P, t: 0, w: 1, q: Q, amp: P.amp ?? 1 });
    if (this.progs.length > 3) this.progs.shift();
    if (P.twitch) this.tw.push({ t: P.twitch[0], end: P.twitch[1], rate: P.twitch[2], amp: P.twitch[3], n });
    if (this.tw.length > 2) this.tw.shift();
    return at;
  }

  // the push into the springs, by where it landed (the blow's way: pr to their right, pf forward)
  _jolt(part, f, n, off, pr, pf, k) {
    const K = (c, v) => this.kick(c, v * k);
    const S = n < 0 ? 'L' : 'R';
    switch (part) {
      case 'head':
        K('nod', pf * 0.62); K('cock', pr * 0.5); K('look', -pr * 0.5 + off * pf * 0.5);
        K('bow', pf * 0.2); K('sd', pr * 0.18); K('tw', off * pf * 0.18 - pr * 0.15); K('hz', -pf * 0.9); K('hx', pr * 0.9); break;
      case 'neck': K('nod', pf * 0.4); K('cock', pr * 0.45); K('bow', pf * 0.24); K('sd', pr * 0.2); K('hz', -pf * 0.8); break;
      case 'back': K('bow', -0.26); K('nod', -0.4); K('hz', -Math.max(0.3, pf) * 1.7); K('tw', off * pf * 0.35); K('sd', pr * 0.2); break;
      case 'abdomen':
        if (f === 1) { K('bow', -0.36); K('hz', -Math.max(0.3, pf) * 2.2); K('nod', -0.3); }
        else { K('bow', 0.42 * Math.max(0.25, -pf)); K('hz', -pf * 2.3); K('ht', 0.16 * -pf); K('nod', 0.3 * -pf); K('hy', -0.7); }
        K('hx', pr * 1.9); K('sd', -pr * 0.32); K('tw', off * pf * 0.25); break;
      case 'pelvis': case 'buttocks':
        if (f === 1 || part === 'buttocks') { K('hz', -Math.max(0.4, pf) * 2.8); K('bow', -0.34); K('nod', -0.25); }
        else { K('hz', -pf * 2.6); K('bow', 0.4 * Math.max(0.3, -pf)); K('hy', -0.8); K('nod', 0.2); }
        K('hx', pr * 2.1); K('sd', -pr * 0.34); K('hw', off * pf * 0.3); break;
      case 'l_upper_arm': case 'r_upper_arm':
        K('tw', n * pf * 0.62 - pr * 0.2); K('sd', pr * 0.26); K('bow', pf * 0.1); K('hz', -pf * 0.7); K('hx', pr * 0.7);
        K('a' + S + 'x', pf * 0.75); K('a' + S + 'z', pr * 0.6 - n * 0.1); K('e' + S, 0.3); K('look', n * 0.2); break;
      case 'l_forearm': case 'r_forearm': case 'l_hand': case 'r_hand':
        K('a' + S + 'x', pf * 1.0 - 0.1); K('a' + S + 'z', pr * 0.85 + n * 0.12); K('e' + S, -pf * 0.4 + 0.2); K('tw', n * pf * 0.3); K('sd', pr * 0.1); K('nod', 0.12); break;
      case 'l_thigh': case 'r_thigh':
        K('f' + S + 'z', -pf * 2.6); K('f' + S + 'x', pr * 1.8); K('hy', -1.4); K('hr', n * 0.16); K('bow', 0.24); K('hz', -pf * 0.8); K('hx', pr * 0.9); K('nod', 0.2); break;
      case 'l_shin': case 'r_shin': case 'l_foot': case 'r_foot':
        K('f' + S + 'z', -pf * 4); K('f' + S + 'x', pr * 3); K('hy', -0.9); K('bow', 0.2); K('hr', n * 0.12); K('nod', 0.18); break;
      default:           // the chest
        K('bow', pf * 0.34); K('hz', -pf * 1.5); K('hx', pr * 1.3); K('sd', pr * 0.3); K('tw', off * pf * 0.55 - pr * 0.18);
        K('nod', -pf * 0.4); K('aLx', -pf * 0.4); K('aRx', -pf * 0.4); K('eL', 0.25); K('eR', 0.25); break;
    }
  }

  // a blow seen coming, in so many seconds: an arm up in front of the face, or folded up under both of them; side: the one it
  // comes from (1 their right)
  ward(how, secs, side = 1) {
    this.t = this.m.t;
    const e = secs + 0.34, T = e + 0.42, low = how === 'cower', at = Math.max(0.02, secs * 0.22), n = side < 0 ? -1 : 1;
    const P = low ? { T, c: { bow: [at + 0.16, 0.5, e, 0.62], nod: [at + 0.14, 0.45, e, 0.5], hy: [at + 0.2, -2.6, e, -3.4], tw: [at + 0.16, -0.35, e, -0.45], look: [at + 0.16, 0.4, e, 0.5], sd: [at + 0.16, -0.12, e, -0.16], wl: [0.05, 1, e, 1], hz: [e, 1.0], shrug: [at + 0.1, 0.8, e, 0.9] },
      n: [[at, 'crown', null, 0.15], [e, null]], f: [[at + 0.03, 'brow', null, 0.16], [e, null]], face: [[0, 'scared'], [secs, 'wince']] }
      : { T, c: { bow: [at + 0.14, -0.06, secs, 0.04, e, 0.02], nod: [at + 0.14, 0.24, e, 0.26], hy: [at + 0.16, -0.9, e, -1.2], tw: [at + 0.14, 0.22, e, 0.26], hz: [at + 0.16, 0.8, e, 1.2], cock: [at + 0.16, -0.1, e, -0.12], shrug: [at + 0.1, 0.5, e, 0.5], wl: [0.05, 0, e, 0.2] },
        n: [[at, 'guard', null, 0.14], [e, null]], f: [[at + 0.04, 'ward', null, 0.16], [e, null]], face: [[0, 'scared', 0.8], [secs, 'wince', 0.8]] };
    for (const p of this.progs) p.out = true;
    const armed = !!(this.m.arms && this.m.arms.w);
    if (armed) { if (n > 0) P.n = []; else P.f = []; }                            // (what holds a weapon goes on holding it)
    this.progs.push({ P, t: 0, w: 1, q: { n, s: 0.3, g: 0.5, part: 'chest', f: 0, u: 0.5, v: 0.5, cls: 'blunt', armed, ev: [] }, amp: 1 });
    if (this.progs.length > 3) this.progs.shift();
    this.n++;
  }

  // sick to their stomach: bent over it at each of these moments (seconds from now), a hand to the mouth, then to the belly,
  // the other on a knee; and the mouth wiped after. What holds a weapon goes on holding it
  retch(at) {
    this.t = this.m.t;
    const n = this._rnd() < 0.5 ? -1 : 1, e = at[at.length - 1] + 0.45, T = e + 1.7, armed = !!(this.m.arms && this.m.arms.w);
    const c = { bow: [], nod: [], hy: [], shrug: [], hz: [], wl: [0.05, 1, e + 0.9, 0.8, T - 0.1, 0] };
    at.forEach((t, i) => {
      const k = 1 - i * 0.18, a = Math.max(0.05, t - 0.24), put = (q, x, v) => c[q].push(x, v);
      put('bow', a, 0.2 + 0.2 * Math.min(1, i)); put('nod', a, i ? 0.1 : -0.05); put('shrug', a, 0.5 * k); put('hy', a, -0.6 - Math.min(1, i));
      put('bow', t + 0.04, 0.74 * k); put('nod', t, 0.42 * k); put('shrug', t + 0.02, 0.95 * k); put('hy', t + 0.05, -2.8 * k); put('hz', t + 0.05, 1.5 * k);
      put('bow', t + 0.3, 0.52 * k); put('nod', t + 0.28, 0.2); put('shrug', t + 0.3, 0.3); put('hy', t + 0.32, -2 * k);
    });
    c.bow.push(e + 0.7, 0.16); c.nod.push(e + 0.7, 0.14); c.hy.push(e + 0.7, -0.6); c.hz.push(e + 0.6, 0.4);
    const P = { T, c, face: [[0, 'pain'], [at[0] - 0.1, 'winded'], [e, 'pain']],
      n: [[0.03, 'mouth', null, 0.13], [Math.max(0.2, at[0] - 0.2), 'belly', 'press', 0.18], [e + 0.3, 'mouth', null, 0.3], [e + 1.05, null]], f: [[Math.max(0.05, at[0] - 0.15), 'knee', null, 0.22], [e + 0.45, null]] };
    for (const p of this.progs) p.out = true;
    if (armed) { if (n > 0) P.n = []; else P.f = []; }
    this.progs.push({ P, t: 0, w: 1, q: { n, s: 0.4, g: 0.3, part: 'abdomen', f: 0, u: 0.5, v: 0.5, cls: 'blunt', armed, ev: [] }, amp: 1 });
    if (this.progs.length > 3) this.progs.shift();
    this.n++;
  }

  // a fit of coughing (at: when, seconds from now; k: how bad): a fist at the mouth, the shoulders jerked and the head going
  // down with each, the other hand on the chest if it is bad.  Something wet in it: they take the hand away and look
  cough(at, k = 0.5, wet = false) {
    this.t = this.m.t;
    const n = this._rnd() < 0.5 ? -1 : 1, e = at[at.length - 1] + 0.3, T = e + (wet ? 1.9 : 0.8), armed = !!(this.m.arms && this.m.arms.w);
    const c = { bow: [], nod: [], shrug: [], hy: [] }, put = (q, x, v) => c[q].push(x, v);
    at.forEach((t, i) => {
      const a = Math.max(0.04, t - 0.12), q = (0.55 + 0.45 * k) * (1 - i * 0.07);
      put('bow', a, 0.08 + 0.14 * k * Math.min(1, i)); put('nod', a, i ? 0.08 : -0.14); put('shrug', a, 0.55 * q); put('hy', a, -0.3);
      put('bow', t + 0.045, 0.48 * q); put('nod', t + 0.03, 0.46 * q); put('shrug', t + 0.03, 1.05 * q); put('hy', t + 0.05, -1.3 * q);
    });
    put('bow', e + 0.4, wet ? 0.12 : 0.05); put('nod', e + 0.4, wet ? 0.3 : 0.05); put('hy', e + 0.5, 0); put('shrug', e + 0.4, 0.1);
    if (wet) { put('nod', e + 1.2, 0.3); c.wl = [e, 0.8, e + 1.2, 0.8, T - 0.1, 0]; }
    const P = { T, c, face: [[0, 'winded', 0.9], [e, wet ? 'worried' : 'pain', 0.7]], n: [[0.02, 'mouth', null, 0.11], ...(wet ? [[e + 0.2, 'look', null, 0.24]] : []), [T - 0.55, null]],
      f: k > 0.45 ? [[0.12, 'chestmid', 'press', 0.2], [e + 0.35, null]] : [], see: wet ? [[e + 0.25, 'hand'], [T - 0.6, null]] : [] };
    for (const p of this.progs) p.out = true;
    if (armed) { if (n > 0) { P.n = []; P.see = []; } else P.f = []; }
    this.progs.push({ P, t: 0, w: 1, q: { n, s: 0.35, g: 0.3, part: 'chest', f: 0, u: 0.5, v: 0.4, cls: 'blunt', armed, ev: [] }, amp: 1 });
    if (this.progs.length > 3) this.progs.shift();
    this.n++;
  }

  // ---------------------------------------------------------------------------------------------- per frame
  // the springs, the moves, the aftermath: one step (before any of the hooks below). free: on their own feet or seated -
  // held in a device, or lying, a body only jerks as it is struck
  step(dt, s, free) {
    this.t = this.m.t;
    this.k = free ? 1 : 0.4;
    if (!free && this.progs.length) this.drop();
    // springs
    if (this.busy) {
      let e = 0;
      for (let left = Math.min(dt, 0.25); left > 1e-5; left -= H_STEP) {
        const h = Math.min(H_STEP, left);
        for (let i = 0; i < NS; i++) {
          this.v[i] += (-this.x[i] * SW[i] * SW[i] - this.v[i] * 2 * SZ[i] * SW[i]) * h;
          this.x[i] += this.v[i] * h;
          const l = SL[i];
          if (this.x[i] > l) { this.x[i] = l; if (this.v[i] > 0) this.v[i] *= 0.3; } else if (this.x[i] < -l) { this.x[i] = -l; if (this.v[i] < 0) this.v[i] *= 0.3; }
        }
      }
      for (let i = 0; i < NS; i++) e += Math.abs(this.x[i]) / SL[i] + Math.abs(this.v[i]) / (SL[i] * SW[i]);
      if (e < 0.02) { this.busy = false; this.x.fill(0); this.v.fill(0); }
    }
    // after-twitches: a jerk now and then, somewhere
    for (let i = this.tw.length - 1; i >= 0; i--) {
      const w = this.tw[i];
      w.t -= dt; w.end -= dt;
      if (w.end <= 0) { this.tw.splice(i, 1); continue; }
      if (w.t <= 0) {
        w.t = (0.5 + this._rnd()) / w.rate;
        const a = w.amp * (0.5 + this._rnd() * 0.7), r = this._rnd(), sg = this._rnd() < 0.5 ? -1 : 1, S = this._rnd() < 0.65 ? (w.n < 0 ? 'L' : 'R') : (w.n < 0 ? 'R' : 'L');
        if (r < 0.4) { this.kick('a' + S + 'x', a * 0.7 * sg); this.kick('e' + S, a * 0.6); } else if (r < 0.65) { this.kick('look', a * 0.5 * sg); this.kick('cock', a * 0.35 * sg); this.kick('nod', -a * 0.25); }
        else if (r < 0.85) { this.kick('tw', a * 0.35 * sg); this.kick('bow', a * 0.2); } else { this.kick('hy', -a); this.kick('f' + S + 'z', -a * 1.6); }
      }
    }
    this.tremor = Math.max(0, this.tremor - dt);
    // the moves
    const o = this.o;
    o.fill(0);
    for (let i = this.progs.length - 1; i >= 0; i--) {
      const p = this.progs[i];
      p.t += dt;
      if (p.out) p.w -= dt * 9;
      if (p.w <= 0 || p.t >= p.P.T) { this.progs.splice(i, 1); continue; }
      this._sum(p);
    }
    this.gun = clamp(o[IX.gun]);
    // a hand that can't get down to where it is wanted (a knee, a shin, the floor): the back bends and the knees give until
    // it can - and straighten again as it is let go
    const need = Math.min(this.need || 0, 5);
    if (need > 0.12) this.stoop = Math.min(0.75, this.stoop + need * 0.085 * (1 - Math.exp(-dt * 13)));
    else this.stoop *= Math.exp(-dt * (this.need === undefined || this.need < 0 ? 5 : 0));
    if (this.stoop < 0.003) this.stoop = 0;
    this.need = -1;
    this.shake = o[IX.shake];
    // the aftermath, as the server tells it
    this._after(dt, s, free);
    // what each hand is to do: the newest move's word, else the aftermath's
    const top = this.progs.length ? this.progs[this.progs.length - 1] : null;
    const want = free ? { L: this._handOf(top, -1), R: this._handOf(top, 1) } : { L: null, R: null };
    if (free && !want.L) want.L = this._keep(-1, s, top);
    if (free && !want.R) want.R = this._keep(1, s, top);
    this._aim(this.L, want.L, dt); this._aim(this.R, want.R, dt);
  }

  _sum(p) {
    const P = p.P, o = this.o, t = p.t, T = P.T, n = p.q.n;
    const w = p.w * p.amp;
    for (const c in P.c) {
      const i = IX[c];
      if (i === undefined) continue;
      const v = along(P.c[c], t, T) * (c === 'wl' || c === 'gun' || c === 'kn' || c === 'kf' ? p.w : w);
      o[i] += MIRROR.has(c) ? v * n : v;
    }
    if (P.osc) {
      for (const [c, a, b, hz, amp, ph] of P.osc) {
        if (t < a || t > b) continue;
        const env = smooth((t - a) / 0.15) * smooth((b - t) / 0.3);
        if (c === 'hop') {                            // hopping: the whole of them off the floor and down again
          const h = Math.max(0, Math.sin(TAU * hz * (t - a))) * amp * env * w;
          o[IX.hy] += h; o[IX.nfy] += h; o[IX.ffy] += h;
          continue;
        }
        if (c === 'jig') {                            // from one foot to the other, quickly
          const v = Math.sin(TAU * 2.7 * hz * (t - a)), h = amp * env * w;
          o[IX.nfy] += Math.max(0, v) * h; o[IX.ffy] += Math.max(0, -v) * h;
          o[IX.hx] -= v * h * 0.4 * n; o[IX.hy] += (Math.abs(v) - 0.5) * h * 0.3; o[IX.hr] -= v * h * 0.03 * n;
          continue;
        }
        const v = Math.sin(TAU * hz * (t - a) + (ph || 0)) * amp * env * w;
        o[IX[c]] += MIRROR.has(c) ? v * n : v;
      }
    }
  }

  // the newest move's word for a hand (side -1 left, 1 right): [name or angles, motion, blend time] or null
  _handOf(p, side) {
    if (!p || p.out) return null;
    const near = p.q.n === side, tr = near ? p.P.n : p.P.f;
    if (!tr || !tr.length) return null;
    let cur = null;
    for (const k of tr) if (p.t >= k[0]) cur = k; else break;
    if (!cur || !cur[1]) return null;
    return { to: cur[1], act: cur[2] || null, bt: cur[3] || 0.17, q: p.q, key: this.n + ':' + cur[0] };
  }

  // start a hand toward a new place (from wherever it is), or let it go
  _aim(H, want, dt) {
    const j = this.m.j, sh = j['shoulder' + H.side], el = j['elbow' + H.side];
    if (want) {
      if (want.key !== H.key || !H.tg) {
        if (H.w < 0.03) { H.fq.copy(sh.quaternion); H.fe = el.rotation.x; } else { H.fq.copy(H.q); H.fe = H.e; }
        H.q.copy(H.fq); H.e = H.fe;
        H.key = want.key; H.t0 = this.t; H.bt = want.bt;
      }
      H.tg = want.to; H.act = want.act; H.src = want.q;
      H.w = Math.min(1, H.w + dt * 14);
    } else if (H.tg || H.w > 0) {
      H.w -= dt * 4.5;
      if (H.w <= 0) { H.w = 0; H.tg = null; H.key = ''; }
      H.free = true;
    }
    if (want) H.free = false;
  }

  // ---- the body: the pelvis, the back, the legs under them (after the pose and the walk are on the joints, before the
  // skirts). c: the person's smoothed pose (its leg angles are what the skirts follow); gw: how far the walk has the legs
  body(s, c, gw, legs) {
    const j = this.m.j, B = this.m.B, o = this.o, x = this.x, S = (k) => x[SI[k]];
    const A = this.af, t = this.t;
    // where the feet are now
    const FL = this._FL || (this._FL = [0, 0, 0]), FR = this._FR || (this._FR = [0, 0, 0]);
    if (legs) {
      footOf(B, j.hips.position, j.hips.quaternion, -1, j.hipL.rotation.x, j.hipL.rotation.z, j.kneeL.rotation.x, FL);
      footOf(B, j.hips.position, j.hips.quaternion, 1, j.hipR.rotation.x, j.hipR.rotation.z, j.kneeR.rotation.x, FR);
    }
    const st = 1 - gw;                              // (on the move the walk has the legs)
    // trembling: fast and fine (the current, the cold, fright), never quite the same twice
    const sk = this.shake, tr = Math.min(1, this.tremor / 4) * 0.5 + A.chill * 0.5;
    const qv = (sk * (Math.sin(t * 83) + Math.sin(t * 61 + 1)) + tr * 0.35 * (Math.sin(t * 71) + Math.sin(t * 47 + 2))) * 0.5;
    const qw = (sk * (Math.sin(t * 77 + 2) + Math.sin(t * 53)) + tr * 0.35 * Math.sin(t * 59 + 1)) * 0.5;
    const K = this.k, b0 = o[IX.bow] + S('bow') * K + A.hunch;
    const bow = Math.min(b0 + this.stoop, Math.max(b0, 1.1)) + qv * 0.05, tw = o[IX.tw] + S('tw') * K + qw * 0.05, sd = o[IX.sd] + S('sd') * K + qw * 0.04 + this._sway(1);
    if (legs) {
      const kn = clamp(o[IX.kn]) * st, kf = clamp(o[IX.kf]) * st, k = Math.max(kn, kf);
      const ks = Math.max(0, B.legLen - (B.thighLen + B.shinD * 0.5));                   // down on a knee: that much lower
      const p = j.hips.position;
      p.x += (o[IX.hx] + S('hx') * st + this._sway(0)) * (gw > 0.5 ? 0.5 : 1);
      const toe = Math.max(0, o[IX.toes]) * 0.55 * st;                                   // (up on their toes: all of them that much higher)
      // (on a knee the floor is the floor: they sink no further)
      p.y += o[IX.hy] * st * (o[IX.hy] < 0 ? 1 - k : 1) + S('hy') * (gw > 0.5 ? 0.5 : 1) - ks * k - (A.dip || 0) * st - this.stoop * 3.4 * st * (1 - k) + toe;
      p.z += (o[IX.hz] + S('hz') * st) * (gw > 0.5 ? 0.4 : 1);
      if (p.y < B.shinD * 0.5 + 0.5) p.y = B.shinD * 0.5 + 0.5;
      j.hips.rotation.x -= o[IX.ht] + S('ht');
      j.hips.rotation.y += o[IX.hw] + S('hw');
      j.hips.rotation.z -= o[IX.hr] + S('hr') + (A.limpR - A.limpL) * 0.05 * st;
      const n = this.progs.length ? this.progs[this.progs.length - 1].q.n : 1;
      const O = this._O || (this._O = [0, 0, 0]);
      for (let sd2 = -1; sd2 < 2; sd2 += 2) {
        const F = sd2 < 0 ? FL : FR, nm = sd2 < 0 ? 'L' : 'R', near = sd2 === n;
        let fx = F[0] + (near ? o[IX.nfx] : o[IX.ffx]) * st + S('f' + nm + 'x') * st, fy = F[1] + Math.max(0, near ? o[IX.nfy] : o[IX.ffy]) * st,
          fz = F[2] + (near ? o[IX.nfz] : o[IX.ffz]) * st + S('f' + nm + 'z') * st;
        const jk = Math.abs(S('f' + nm + 'z')) + Math.abs(S('f' + nm + 'x'));
        if (jk > 0.6) fy += Math.min(1.6, (jk - 0.6) * 0.5) * st;                        // (a leg knocked away leaves the ground)
        const kk = near ? kn : kf;
        if (kk > 0) {                                                                    // on that knee: the shin along the floor behind it
          fx = lerp(fx, p.x + sd2 * B.legX * 1.05, kk); fy = lerp(fy, B.shinD * 0.42, kk); fz = lerp(fz, p.z + B.shinLen - 0.4, kk);
        } else if (k > 0.05) fz = lerp(fz, p.z - B.thighLen * 0.95, k);                    // ... the other foot planted ahead
        fy += toe;
        legTo(B, p, j.hips.quaternion, sd2, fx, fy, fz, O);
        // (a shin that leans stands on the edge of its foot: raised so the edge is on the floor, not under it)
        const edge = B.shinD * 0.5 * Math.abs(Math.sin(j.hips.rotation.x + O[0] + O[2])) * (1 - kk);
        if (fy < edge) { fy = lerp(fy, edge, st); legTo(B, p, j.hips.quaternion, sd2, fx, fy, fz, O); }
        const hip = j['hip' + nm], knee = j['knee' + nm], an = j['ankle' + nm];
        hip.rotation.set(O[0], 0, O[1]); knee.rotation.x = O[2];
        // the sole flat on the floor; in the air the foot hangs; on the knee the toes under
        const flat = -(j.hips.rotation.x + O[0] + O[2]), air = clamp((fy - F[1] - toe - 0.3) / 1.5) * (1 - kk);
        an.rotation.x = kk > 0.5 ? 1.1 : clamp(lerp(flat, -0.35, air) - toe * 0.22, -0.75, 0.8);
        c['hip' + nm + 'X'] = O[0]; c['hip' + nm + 'Z'] = O[1]; c['kn' + nm] = O[2]; c['an' + nm] = an.rotation.x;
      }
    }
    // (someone seated or held: the back and the head take all of it)
    this.bowed = bow + (legs ? o[IX.ht] : 0);
    j.spine.rotation.x -= bow * 0.52; j.chest.rotation.x -= bow * 0.48;
    j.spine.rotation.y += tw * 0.4; j.chest.rotation.y += tw * 0.6;
    j.spine.rotation.z -= sd * 0.5; j.chest.rotation.z -= sd * 0.5;
    // the shoulders drawn up
    const sh = this.shr = o[IX.shrug] + sk * 0.3, y = B.chestH - 1.5 + clamp(sh, -0.5, 1.4) * 0.6;
    j.shoulderL.position.y = y; j.shoulderR.position.y = y;
  }

  // (nothing left of it: everything it moves that nothing else does, back in its place)
  rest() {
    const j = this.m.j, B = this.m.B;
    if (this.stoop) this.stoop = 0;
    if (!j || j.shoulderL.position.y === B.chestH - 1.5) return;
    j.shoulderL.position.y = B.chestH - 1.5; j.shoulderR.position.y = B.chestH - 1.5;
  }

  // ---- the head (after the look-at is on the neck)
  head() {
    const j = this.m.j, o = this.o, S = (k) => this.x[SI[k]], A = this.af, t = this.t;
    const wl = clamp(o[IX.wl]);
    if (wl > 0) { j.neck.rotation.x *= 1 - wl; j.neck.rotation.y *= 1 - wl; j.head.rotation.x *= 1 - wl; j.head.rotation.y *= 1 - wl; }
    const K = this.k;
    let nod = o[IX.nod] + S('nod') * K, look = o[IX.look] + S('look') * K, cock = o[IX.cock] + S('cock') * K;
    // their eyes on the place: at the wound, or at whoever did it
    const top = this.progs[this.progs.length - 1];
    if (top && !top.out && top.P.see) {
      let e = null, e0 = null;
      for (const k of top.P.see) if (top.t >= k[0]) { e0 = e; e = k; } else break;
      const u = e ? smooth((top.t - e[0]) / 0.22) * top.w : 0, a = this._seeAt(e, top.q), b = this._seeAt(e0, top.q);
      nod += lerp(b[0], a[0], u); look += lerp(b[1], a[1], u);
    }
    const sk = this.shake * 0.5 + Math.min(1, this.tremor / 4) * 0.12 + A.chill * 0.2;
    if (sk > 0) { nod += Math.sin(t * 79) * 0.05 * sk; look += Math.sin(t * 67 + 1) * 0.05 * sk; cock += Math.sin(t * 73 + 2) * 0.05 * sk; }
    if (A.daze > 0.02) { nod += (0.16 + Math.sin(t * 1.7) * 0.1) * A.daze; cock += Math.sin(t * 1.25 + 0.7) * 0.2 * A.daze; look += Math.sin(t * 0.9) * 0.25 * A.daze; }
    // (bent double, the head stays up off the chest: the face is not turned in under them)
    const over = this.bowed;
    if (over > 0.45) nod = Math.min(nod - Math.min(0.4, (over - 0.45) * 0.5), Math.max(-0.55, 1.05 - over));
    nod = clamp(nod, -1.1, 1.05); look = clamp(look, -1.35, 1.35); cock = clamp(cock, -0.8, 0.8);
    j.neck.rotation.x -= nod * 0.4; j.head.rotation.x -= nod * 0.6;
    j.neck.rotation.y += look * 0.4; j.head.rotation.y += look * 0.6;
    j.neck.rotation.z -= cock * 0.35; j.head.rotation.z -= cock * 0.65;
    j.head.rotation.x = clamp(j.head.rotation.x, -0.95, 0.85); j.head.rotation.y = clamp(j.head.rotation.y, -1.2, 1.2);
  }

  // where the head turns to look at something, from the chest: [nod, look]
  _seeAt(e, q) {
    const r = e === null ? (this._s0 || (this._s0 = [0, 0])) : (this._s1 || (this._s1 = [0, 0]));
    r[0] = 0; r[1] = 0;
    if (!e || !e[1]) return r;
    if (e[1] === 'wound') {
      const j = this.m.j;
      skinAt(this.m.B, q.part, q.f, q.u, q.v, S_);
      const p = toChest(j, S_.j, _p.copy(S_.p)).sub(j.neck.position);
      if (S_.j === 'head') return r;
      p.y -= 3;
      r[0] = clamp(Math.atan2(-p.y, Math.hypot(p.x, p.z)), -0.3, 0.66); r[1] = clamp(Math.atan2(-p.x, -p.z), -1.25, 1.25);
      if (p.z > 1) r[1] = Math.sign(-p.x || 1) * 1.2;                                     // (behind them: over the shoulder)
    } else if (e[1] === 'hand') { r[0] = 0.35; r[1] = -q.n * 0.2; }                       // (at what is on their own hand)
    return r;
  }

  // the face the newest move wears: [expression, how much, lids or undefined, gaze or undefined] or null
  face() {
    const p = this.progs[this.progs.length - 1];
    if (p && !p.out && p.P.face) {
      let e = null;
      for (const k of p.P.face) if (p.t >= k[0]) e = k; else break;
      if (e && e[1]) return [e[1], (e[2] ?? 1), e[3], e[4]];
    }
    return this._faceAfter || null;
  }

  // ---- the hands (last of all: over the arms the pose, the weapon and its hold have given them)
  hands(held) {
    const j = this.m.j, S = (k) => this.x[SI[k]];
    // (a hand taking hold of the other arm goes after it)
    const L = this.L, R = this.R, first = typeof L.tg === 'string' && this._onOther(L) ? R : L;
    this._hand(first, held); this._hand(first === L ? R : L, held);
    // flung, and shaking
    const sk = this.shake, tr = Math.min(1, this.tremor / 4), t = this.t;
    for (const H of [L, R]) {
      if (held && H === R && this.m.arms.hold !== 'hand') continue;                       // (the hand on a gun moves with the gun)
      const sh = j['shoulder' + H.side], el = j['elbow' + H.side], h = H.h;
      const q1 = Math.sin(t * 76 + h) * 0.09 * sk + Math.sin(t * 49 + h * 2) * 0.022 * tr, q2 = Math.sin(t * 58 + h * 3) * 0.08 * sk + Math.sin(t * 63 + h) * 0.02 * tr;
      const K = this.k, ax = S('a' + H.side + 'x') * K + q1, az = S('a' + H.side + 'z') * K + q2 + h * (this.shr || 0) * 0.12, e = S('e' + H.side) * K + q1 * 1.2;
      if (Math.abs(ax) + Math.abs(az) > 0.002) sh.quaternion.premultiply(_q2.setFromEuler(_e.set(ax, 0, az, 'ZXY')));
      if (Math.abs(e) > 0.002) el.rotation.x = clamp(el.rotation.x + e, 0, 2.6);
    }
  }

  _onOther(H) {
    if (typeof H.tg !== 'string') return false;
    if (H.tg === 'wound') { const p = H.src && H.src.part || ''; return p.endsWith('arm') || p.endsWith('hand'); }
    return H.tg === 'narm' || H.tg === 'nelbow' || H.tg === 'nwrist' || H.tg === 'nhand';
  }

  _hand(H, held) {
    if (H.w <= 0.001 || !H.tg) return;
    if (held && H === this.R) return;                                                     // (it has the weapon)
    const m = this.m, j = m.j, B = m.B, sh = j['shoulder' + H.side], el = j['elbow' + H.side];
    const bq = (this._bq || (this._bq = new THREE.Quaternion())).copy(sh.quaternion), be = el.rotation.x;
    const q = H.src || { n: 1, part: 'chest', f: 0, u: 0.5, v: 0.5 }, t = this.t - H.t0;
    if (!H.free) {
      let short = 0; this._low = false;
      if (typeof H.tg === 'string') {
        const at = this._place(H, q, _p, _n), po = POLES[H.tg === 'wound' ? this._woundPole(q, H) : H.tg] || POLE;
        // what the hand does there
        const mo = H.act, tt = this.t;
        if (mo) {
          _a.set(-_n.z, 0, _n.x); if (_a.lengthSq() < 0.01) _a.set(1, 0, 0); _a.normalize();                       // along the skin, across
          _b.crossVectors(_n, _a); if (_b.lengthSq() < 0.01) _b.set(0, 1, 0);                                       // ... and up it
          if (mo === 'rub') at.addScaledVector(_a, Math.cos(tt * 9) * 0.8).addScaledVector(_b, Math.sin(tt * 9) * 0.9);
          else if (mo === 'press') at.addScaledVector(_n, -0.3 + Math.sin(tt * 3) * 0.08);
          else if (mo === 'beat') { const k = Math.abs(Math.sin(tt * 15 + H.h)); at.addScaledVector(_n, k * 2.6).addScaledVector(_b, Math.sin(tt * 7 + H.h) * 1.1); }
          else if (mo === 'pat') { const k = Math.abs(Math.sin(tt * 9 + H.h)); at.addScaledVector(_n, k * 1.6).addScaledVector(_b, Math.sin(tt * 2.6 + H.h) * 2.4).addScaledVector(_a, Math.sin(tt * 1.9) * 1.6); }
          else if (mo === 'wipe') at.addScaledVector(_b, Math.sin(tt * 10 + H.h) * 1.9);
          else if (mo === 'claw') at.addScaledVector(_a, Math.sin(tt * 13 + H.h) * 0.9).addScaledVector(_n, Math.max(0, Math.sin(tt * 6.5)) * 0.6);
          else if (mo === 'shake') { at.x += Math.sin(tt * 34) * 1.1; at.y += Math.sin(tt * 27 + 1) * 1.3; at.z += Math.sin(tt * 30 + 2) * 0.7; }
          else if (mo === 'flex') at.y += Math.sin(tt * 4) * 0.35;
          else if (mo === 'wave') { at.x += Math.sin(tt * 5 + H.h) * 0.9; at.y += Math.sin(tt * 6.3 + H.h * 2) * 1.2; }
        }
        short = solveArm(sh, el, B, at, _pole.set(po[0] * H.h, po[1], po[2]));
      } else {
        // an arm pose, by its angles (written for a right arm)
        const a = H.tg;
        sh.quaternion.setFromEuler(_e.set(a[0], a[1] * H.h, a[2] * H.h, 'ZXY'));
        el.rotation.x = a[3];
      }
      // (however quick to it they are, a hand takes its time to cross to the other side of them)
      if (H.k0 !== H.t0) { H.k0 = H.t0; const d = this._fist(H.fq, H.fe, el, _a).distanceTo(this._fist(sh.quaternion, el.rotation.x, el, _b)); H.bt = Math.max(H.bt, d * 0.0085); }
      const u = smooth(t / H.bt);
      if (this._low) this.need = Math.max(this.need, short * u * smooth(H.w));
      H.q.slerpQuaternions(H.fq, sh.quaternion, u); H.e = lerp(H.fe, el.rotation.x, u);
    }
    sh.quaternion.slerpQuaternions(bq, H.q, smooth(H.w));
    el.rotation.set(lerp(be, H.e, smooth(H.w)), 0, 0);
  }

  // where a fist is with the arm so (the chest's frame)
  _fist(q, e, el, out) {
    const l = this.m.B.lowerArm - (this.m.B.grip || 1.3), c = Math.cos(e), s = Math.sin(e);
    out.set(0, el.position.y - l * c + 0.3 * s, el.position.z - l * s - 0.3 * c).applyQuaternion(q); return out;
  }

  _woundPole(q, H) {
    const p = q.part;
    if (p === 'head') return q.f === 1 ? 'backhead' : q.f === 0 ? 'face' : 'temple';
    if (p === 'neck') return q.f === 1 ? 'nape' : 'throat';
    if (p === 'back') return q.v < 0.5 ? 'overback' : 'lowback';
    if (p === 'buttocks' || ((p === 'pelvis' || p === 'abdomen') && q.f === 1)) return 'seat';
    if (p.endsWith('thigh') || p.endsWith('shin') || p.endsWith('foot')) return 'nthigh';
    if (p.endsWith('arm') || p.endsWith('hand')) return 'collar';
    if ((q.f === 2 || q.f === 3) && H.h === q.n) return 'ribs';
    return 'belly';
  }

  // where a hand is wanted, in the chest's frame
  _place(H, q, at, nr) {
    const B = this.m.B, j = this.m.j;
    let name = H.tg;
    if (name === 'wound') {
      const p = q.part;
      let f = q.f, u = q.u, v = q.v;
      // (somewhere that hand can get to: over the shoulder or round the waist for the back)
      if (p === 'back') { if (v < 0.45) name = 'overback'; else name = 'lowback'; }
      else {
        if ((p === 'chest' || p === 'abdomen') && (f === 2 || f === 3) && H.h !== q.n) { u = f === 3 ? 0.85 : 0.15; }
        if ((p.endsWith('arm') || p.endsWith('hand')) && H.h !== q.n) {
          // taken hold of from the front or the inside, never through the arm
          if (f === 1) { f = 0; u = 0.5; } else if ((f === 3 && q.n > 0) || (f === 2 && q.n < 0)) { f = 0; u = 0.5; }
        }
        skinAt(B, p, f, u, v, S_);
      }
    }
    if (name !== 'wound') (PLACES[name] || PLACES.belly)(B, H.h, q.n, S_);
    const ln = S_.n.length();
    nr.copy(S_.n); if (ln > 0.01) nr.multiplyScalar(1 / ln);
    at.copy(S_.p);
    if (ln > 0.01) at.addScaledVector(nr, S_.j.startsWith('elbow') || S_.j.startsWith('shoulder') ? PALM + 0.35 : PALM);
    // (somewhere below the waist: they bend to it - _aim, step)
    this._low = name === 'floor' || S_.j.startsWith('knee') || (S_.j.startsWith('hip') && S_.j !== 'hips' && name !== 'knee' && name !== 'thigh');
    // a hand on a thigh or a knee: as far down it as the arm goes
    if (S_.j === 'hipL' || S_.j === 'hipR') {
      if (H.tg === 'wound' && this._both(H, q)) at.x += H.h * 0.8;
      const sh = j['shoulder' + H.side].position, r = B.upperArm - 1.5 + B.lowerArm - 1.4, y0 = at.y, x = at.x, z = at.z;
      for (let k = 0; k <= 5; k++) {
        at.set(x, lerp(y0, -0.8, k / 5), z); toChest(j, S_.j, at, null);
        if (at.distanceTo(sh) <= r) break;
      }
      turnDown(j.chest, turnDown(j.spine, turnUp(j[S_.j], nr)));
      return at;
    }
    // two hands on one wound: side by side
    if (H.tg === 'wound' && this._both(H, q)) at.addScaledVector(nr, H.h === q.n ? 0 : 0.9).add(_a.set(H.h * 0.7, -H.h * q.n * 0.4, 0));
    toChest(j, S_.j, at, nr);
    return at;
  }
  _both(H, q) { const o = H === this.L ? this.R : this.L; return o.tg === 'wound' && o.w > 0.3 && !o.free && o.src === q; }

  // ---------------------------------------------------------------------------------------------- what is left of it
  // s.bd (npcs.py _snap_arms): {l: [left, right] how lame each leg, a: [left, right] how hurt each arm, w: [part, face, u, v,
  // kind] the wound a hand is kept on, b: 0..1 no breath, z: 0..1 dazed, t: 0..1 trembling, n: 0..1 chilled to the bone}
  _after(dt, s, free) {
    const A = this.af, D = free ? s.bd : null, k = 1 - Math.exp(-dt * 3.5);
    if (!D && A.on !== true) return;
    A.on = true;
    const to = (n, v) => { A[n] += (v - A[n]) * k; if (v === 0 && A[n] < 0.004) A[n] = 0; };
    const l = D && D.l || [0, 0], a = D && D.a || [0, 0];
    to('limpL', clamp(l[0])); to('limpR', clamp(l[1])); to('armL', clamp(a[0])); to('armR', clamp(a[1]));
    to('wind', D ? clamp(D.b || 0) : 0); to('daze', D ? clamp(D.z || 0) : 0); to('chill', D ? clamp(D.n || 0) : 0);
    if (D && D.t) this.tremor = Math.max(this.tremor, D.t * 4);
    const w = D && D.w;
    if (w) { const W = this.wound || (this.wound = {}); W.part = w[0]; W.f = w[1] | 0; W.u = w[2] ?? 0.5; W.v = w[3] ?? 0.5; W.k = w[4]; W.n = w[0].startsWith('l_') ? -1 : w[0].startsWith('r_') ? 1 : W.f === 2 ? -1 : W.f === 3 ? 1 : (W.f === 1 ? W.u < 0.5 : W.u > 0.5) ? -1 : 1; }
    to('hold', w ? 1 : 0);
    if (!w && A.hold === 0) this.wound = null;
    const torso = w && (w[0] === 'abdomen' || w[0] === 'chest' || w[0] === 'pelvis' || w[0] === 'back');
    to('hunch', (torso ? 0.22 : 0) + A.wind * 0.3 + A.chill * 0.14);
    A.dip = A.wind * 0.7 + Math.max(A.limpL, A.limpR) * 0.35;
    this._faceAfter = A.wind > 0.3 ? ['winded', 0.8] : A.daze > 0.35 ? ['dazed', 0.9] : null;
    if (!D && A.limpL + A.limpR + A.armL + A.armR + A.hold + A.wind + A.daze + A.chill + A.hunch === 0) A.on = false;
  }

  // their weight: over the good leg, or drifting
  _sway(k) {
    const A = this.af, t = this.t;
    if (k === 0) return (A.limpL - A.limpR) * 1.1 + Math.sin(t * 1.1) * 1.3 * A.daze;
    return (A.limpL - A.limpR) * 0.05 + Math.sin(t * 1.1 + 0.6) * 0.1 * A.daze;
  }

  // the hands between blows: one on the wound, a bad arm carried in the good one, both on the knees for breath
  _keep(side, s, top) {
    const A = this.af;
    if (!A.on || (top && !top.out && top.t < top.P.T * 0.85)) return null;
    const an = s.anim || 'idle', easy = an === 'idle' || an === 'walk' || an === 'run' || an === 'talk' || an === 'stand_guard' || an === 'look_around' || an === 'dizzy';
    if (!easy || s.sit || s.pose === 'tend_wound') return null;
    const slow = (s.speed || 0) < 0.4, me = side < 0 ? A.armL : A.armR, other = side < 0 ? A.armR : A.armL;
    const W = this.wound || (this._w0 || (this._w0 = { part: 'chest', f: 0, u: 0.5, v: 0.5, n: 1 }));
    if (A.wind > 0.45 && slow && me < 0.4) return { to: 'knee', act: null, bt: 0.4, q: W, key: 'wind' };
    // a badly hurt arm: carried across the body, the other hand under it
    if (me > 0.5 && (s.speed || 0) < 3) return { to: 'sling', act: null, bt: 0.45, q: { ...W, n: side }, key: 'sling' };
    if (other > 0.5 && me < 0.3) return { to: 'nwrist', act: null, bt: 0.45, q: { ...W, n: -side }, key: 'carry' };
    if (this.wound && me < 0.5) {
      const p = W.part, limb = p.endsWith('arm') || p.endsWith('hand'), leg = p.endsWith('thigh') || p.endsWith('shin') || p.endsWith('foot');
      if (leg && !(p.endsWith('thigh') && slow)) return null;
      // the hand across from a hurt arm; the near one for the ribs, the head, a leg; the right for the rest
      const mine = limb ? W.n !== side : p === 'head' || leg || W.f === 2 || W.f === 3 ? W.n === side : W.f === 1 ? W.n === side : side === (Math.abs(W.u - 0.5) > 0.2 ? -W.n : 1);
      if (mine) return { to: 'wound', act: 'press', bt: 0.4, q: W, key: 'keep:' + p + W.f };
    }
    return null;
  }
}
