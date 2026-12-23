// The Hollow's crowd (CLIENT 4.1-4.4): tile-borne looks, one-draw stand-in figures, and which figure draws each occupied
// slot of a device - exactly one of: her live model (near), a crowd figure posed from her live hold (far: her own look),
// or a stand-in posed from the tile's look when she is not in the snapshot at all (decision 5: most occupied devices of
// a large hive have nobody live in them).
//
//  * Looks: `tile.lk[slot]` is `a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED` (parseLook validates it with one regular
//    expression, clamps the ranges, and gives the default look for anything else - never a throw); lookOfApp derives the
//    same fields from a live person's appearance and the clothes registry. Looks come only from clothing and hair
//    colours, height and build.
//  * The garment rule (decisions, boundary 2; CLIENT 0.2 #1; errata 6.15): the torso, waist and hips boxes are always
//    drawn in garment colours - never skin, never a colour that reads as skin (a garment too close to her skin tone is
//    drawn darker), and nothing a device does (a fever, a drain) ever tints a garment: a figure's colours come from its
//    look alone.
//  * The figure: 16 boxes (17 with a crown) on the joints of person.js's skeleton for a slim adult woman of the look's
//    height and build, posed by the same holdPose as a live woman (poses.js) and eased as person.js eases her, so a crowd
//    figure and her live model agree to a couple of centimetres (the people suite measures it). Every figure of every
//    device is one InstancedMesh of a unit box: one draw call.
//  * Nothing is made per frame (CLIENT 0.2 #3): figures, their matrices and the crowd's buffers are made when a slot is
//    first drawn (and pooled after), never in steady state.
//
// The device manager (devices.js) or the hub calls `Standins.update(dt, cam)` after the people are posed; it reads the
// device records (key, kind, pos, f, yaw, occ, lk, g, st, pw, light, vis/see) and the live people (game.entities, whose
// `_crowd` flag entities.js sets from the hub's crowdRadius). Kinds give their seats, poses and stand-in moods through
// `kindDef(kind)` (KIND v2: seats, pose, standin, lod.crowd, hx extras, crown); the 14 v1 kinds have theirs here
// (CLIENT 6.34: seats from the server's body_at, their moods).
import * as THREE from 'three';
import { holdPose, holdGroupMath, holdSpeedTo, holdPhase, poseOut, poseDef, MODES, KICKS, KICK_S, TAU } from './poses.js';
import { CROWD_VERT, CROWD_FRAG, shaderMaterial, makeUniforms } from './bmat.js';
import { REG } from '../reg.js';

const num = (v, d = 0) => (typeof v === 'number' && Number.isFinite(v) ? v : d);
const clampN = (v, a, b) => (v < a ? a : v > b ? b : v);
const own = (t, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(t, k);
const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];             // the server's B.DIRS: (dx, dz) per facing
const keyOf = (p) => Math.floor(p[0]) + ',' + Math.floor(p[1]) + ',' + Math.floor(p[2]);
const NO_OCC = Object.freeze([]);                             // (a device whose tile has no slot list yet)

// ------------------------------------------------------------------------------------------------- looks
export const LOOK_RE = /^a(:[0-9a-f]{6}){2}:[0-3](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):\d{3}:-?[0-3]:\d{1,5}$/;
// the default look (CLIENT 4.1): a woman of 1.65 m in a long-sleeved top and an ankle-length skirt
export const DEFAULT_LOOK = Object.freeze({ skin: 0xc9a27e, hair: 0x3a2a1a, hl: 2, top: 0x6b6458, sl: 2, bot: 0x4a4038, bk: 2, shoe: 0x2a2420, h: 165, b: 0, seed: 0 });
const LRU_N = 512;
const LOOKS = new Map();                                     // string (or '~' + slot key) -> parsed look
function remember(key, look) {
  LOOKS.set(key, look);
  if (LOOKS.size > LRU_N) LOOKS.delete(LOOKS.keys().next().value);
  return look;
}
// a seed from a slot key (a default look still differs from figure to figure)
export function seedOfKey(key) {
  const s = String(key == null ? '' : key);
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return (h >>> 0) % 100000;
}
function makeLook(skin, hair, hl, top, sl, bot, bk, shoe, h, b, seed, str) {
  return Object.freeze({ skin, hair, hl, top, sl, bot, bk, shoe, h, b, seed, str });
}
// parseLook(str, key): the look a tile string says, or the default look (its seed from the slot key) for anything that is
// not one; cached (512 most recent), so a parse makes a look only for a string it has not seen
export function parseLook(str, key) {
  if (typeof str === 'string' && str.length <= 64) {
    const hit = LOOKS.get(str);
    if (hit) { LOOKS.delete(str); LOOKS.set(str, hit); return hit; }
    if (LOOK_RE.test(str)) {
      const f = str.split(':');
      const hx = (i) => parseInt(f[i], 16);
      return remember(str, makeLook(hx(1), hx(2), clampN(+f[3], 0, 3), hx(4), clampN(+f[5], 0, 2), hx(6), clampN(+f[7], 0, 2), hx(8),
        clampN(+f[9], 140, 200), clampN(+f[10], -3, 3), clampN(+f[11], 0, 99999), str));
    }
  }
  const k = '~' + String(key == null ? '' : key);
  const hit = LOOKS.get(k);
  if (hit) return hit;
  const D = DEFAULT_LOOK;
  return remember(k, makeLook(D.skin, D.hair, D.hl, D.top, D.sl, D.bot, D.bk, D.shoe, D.h, D.b, seedOfKey(key), null));
}
const hex6 = (n) => ('00000' + ((n >>> 0) & 0xffffff).toString(16)).slice(-6);
// the tile string of a look (the grammar the server writes: G-1)
export function lookString(L) {
  return ['a', hex6(L.skin), hex6(L.hair), L.hl | 0, hex6(L.top), L.sl | 0, hex6(L.bot), L.bk | 0, hex6(L.shoe),
    ('00' + clampN(Math.round(L.h), 140, 200)).slice(-3), clampN(Math.round(L.b), -3, 3), clampN(Math.round(L.seed), 0, 99999)].join(':');
}

// hair length from the hairstyle (CLIENT 4.1's table: long styles, hime and braids 3; bobs and shoulder styles 2; cropped
// 0; everything else 1); the server writes the same (G-1)
export function hairLength(style) {
  const s = typeof style === 'string' ? style : '';
  if (/^long_/.test(s) || s === 'hime' || /braid/.test(s)) return 3;
  if (/^bob/.test(s) || s === 'shoulder' || s === 'layered') return 2;
  if (s === 'crew' || s === 'pixie' || s === 'buzz' || s === 'bald' || s === 'receding') return 0;
  return 1;
}
const HEXCOL = /^#?([0-9a-f]{6})$/i;
const colOf = (inst) => (inst && typeof inst.col === 'string' && HEXCOL.test(inst.col) ? parseInt(inst.col.replace('#', ''), 16) : null);
const shapeOf = (inst, reg) => {
  const C = reg && reg.clothes, key = inst && typeof inst.k === 'string' ? inst.k.split(':')[1] : null;
  const t = C && key && own(C, key) ? C[key] : null;
  return (t && t.shape) || {};
};
// sleeves 0 none, 1 short, 2 long, from a top's template
function sleevesOf(sh) {
  if (sh.sleeveless) return 0;
  const v = sh.sleeve !== undefined ? sh.sleeve : sh.sleeves;
  if (v === 'none') return 0;
  if (v === 'short' || v === 'puff') return 1;
  return 2;
}
const DRESSY = { dress: 1, robe: 1, gown: 1 };
const LONG = { floor: 1, ankle: 1, shin: 1 };
const SHORT_DRESS = { knee: 1, thigh: 1 };
const SHORTS = { short: 1, hot: 1, mini: 1, knee: 1 };
// lookOfApp(app, reg): a live person's look - the same fields the server writes into tile.lk (G-1): the top (the first of
// jacket, outer top, inner top with a colour) and its sleeves; the bottom: a dress or robe (or a top to the shin or
// lower) by its colour, to the ankle unless it ends at the knee or above; else the outer bottom (a skirt by its length,
// shorts to the knee, trousers and overalls full length); else the inner bottom; the shoes; height, build, seed
export function lookOfApp(app, reg) {
  const a = app && typeof app === 'object' ? app : {};
  const o = a.outfit && typeof a.outfit === 'object' ? a.outfit : {};
  const D = DEFAULT_LOOK;
  const skin = typeof a.skin === 'string' && HEXCOL.test(a.skin) ? parseInt(a.skin.replace('#', ''), 16) : D.skin;
  const hair = typeof a.hair === 'string' && HEXCOL.test(a.hair) ? parseInt(a.hair.replace('#', ''), 16) : D.hair;
  const hl = hairLength(a.hairstyle && a.hairstyle.style);
  let top = D.top, sl = 2;
  for (const slot of ['jacket', 'outer_top', 'inner_top']) {
    const c = colOf(o[slot]);
    if (c !== null) { top = c; sl = sleevesOf(shapeOf(o[slot], reg)); break; }
  }
  let bot = D.bot, bk = 0;
  const ot = o.outer_top, os = shapeOf(ot, reg);
  if (colOf(ot) !== null && (own(DRESSY, os.kind) || own(LONG, os.length))) { bot = colOf(ot); bk = own(SHORT_DRESS, os.length) ? 1 : 2; }
  else {
    const ob = o.outer_bottom, bs = shapeOf(ob, reg);
    if (colOf(ob) !== null) {
      bot = colOf(ob);
      if (bs.kind === 'skirt') bk = own(LONG, bs.length) ? 2 : 1;
      else if (bs.kind === 'overalls') bk = 0;
      else bk = own(SHORTS, bs.length) ? 1 : 0;
    } else if (colOf(o.inner_bottom) !== null) bot = colOf(o.inner_bottom);
  }
  const fo = colOf(o.feet_outer);
  const shoe = fo !== null ? fo : D.shoe;
  const h = clampN(Math.round(num(+a.h, 1.65) * 100), 140, 200);
  const b = clampN(Math.round(clampN((num(+a.fat, 0.2) - 0.2) * 8 + num(+a.build, 0), -3, 3)), -3, 3);
  const seed = clampN(Math.abs(Math.floor(num(+a.seed, 0))) % 100000, 0, 99999);
  const L = { skin, hair, hl, top, sl, bot, bk, shoe, h, b, seed, str: null };
  L.str = lookString(L);
  return parseLook(L.str, null);
}

// ------------------------------------------------------------------------------------------------- the figure's body
// person.js's measures (_measure) for a slim adult woman with no shaping genes, her body fat 0.2 + 0.05 * the look's
// build (-3..3): the same skeleton as a live woman's (her joints), in skin pixels. One table of seven builds.
const BODIES = [];
export function standinB(b) {
  const i = clampN(Math.round(num(b, 0)), -3, 3) + 3;
  if (BODIES[i]) return BODIES[i];
  const D = 0.05 * (i - 3);
  const chestW = 7.55 + 1.6 * D, chestD = 3.8 + 2 * D, armW = 3 + 1.1 * D, armD = 4 + 1.1 * D, legW = 3.9 + 1.2 * D;
  const waistW = Math.max(6.85 + 3 * D, chestW * 0.62), waistD = 3.5 + 3.2 * D;
  const gap = 0.38 * (1 - clampN(D * 3, 0, 0.8));
  const thighW = legW + 0.15 + 0.2 * D, shinW = legW - 0.35;
  const hipsW = Math.max(7.9 + 2.8 * D, 2 * thighW + gap + 0.1), hipsD = 4.25 + 2.6 * D, hipsZ = (hipsD - chestD) * 0.4;
  const B = { chestW, chestD, chestH: 6, waistW, waistD, waistH: 2, hipsW, hipsD, hipsH: 4, hipsZ, armW, armD, upperArm: 6, lowerArm: 6,
    legW: thighW, legD: thighW, shinW, shinD: shinW, thighLen: 6, shinLen: 6, gap, head: 8, fem: 1, grow: 1, masc: 0 };
  B.legX = thighW / 2 + gap / 2;
  B.legLen = B.thighLen + B.shinLen;
  B.torsoH = B.chestH + B.waistH + B.hipsH;
  B.total = B.legLen + B.torsoH + B.head;
  return (BODIES[i] = Object.freeze(B));
}

// the joints a figure poses, in person.js's order of application (16 matrices; the wrists are read off the elbows)
export const JOINTS = ['root', 'hips', 'spine', 'chest', 'neck', 'head', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'hipL', 'hipR',
  'kneeL', 'kneeR', 'ankleL', 'ankleR'];
const JI = {};
JOINTS.forEach((n, i) => { JI[n] = i; });
// every joint value person.js eases (its `cur`), in one Float32Array per figure
const CK = ['chestX', 'spineX', 'spineZ', 'chestY', 'chestZ', 'shLX', 'shLY', 'shLZ', 'shRX', 'shRY', 'shRZ', 'elL', 'elR', 'wrL', 'wrR',
  'hipLX', 'hipRX', 'hipLZ', 'hipRZ', 'knL', 'knR', 'anL', 'anR', 'pelvisY', 'pelvisZ', 'headX', 'headY', 'headZ', 'neckX'];
const NC = CK.length;
// person.js's targets before the pose (its update: a woman standing at rest, breathing - its breath from her own clock),
// the head's keys at 0
function baseP(p, M) {
  p.chestX = Math.sin(M.t * 1.7) * 0.015; p.spineX = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
  p.shLX = 0.03; p.shLZ = -0.08; p.shRX = 0.03; p.shRZ = 0.08; p.elL = 0.22; p.elR = 0.22; p.wrL = 0; p.wrR = 0; p.shLY = 0; p.shRY = 0;
  p.hipLX = 0; p.hipRX = 0; p.knL = 0; p.knR = 0; p.anL = 0; p.anR = 0; p.hipLZ = 0; p.hipRZ = 0;
  p.headZ = 0; p.pelvisY = 0; p.pelvisZ = 0; p.headX = 0; p.headY = 0; p.neckX = 0;
}
// the pose's targets into the figure's array, in CK's order (named reads straight into a Float32Array: nothing is boxed;
// a value that is not a number becomes 0)
function readP(p, t) {
  t[0] = p.chestX; t[1] = p.spineX; t[2] = p.spineZ; t[3] = p.chestY; t[4] = p.chestZ;
  t[5] = p.shLX; t[6] = p.shLY; t[7] = p.shLZ; t[8] = p.shRX; t[9] = p.shRY; t[10] = p.shRZ;
  t[11] = p.elL; t[12] = p.elR; t[13] = p.wrL; t[14] = p.wrR; t[15] = p.hipLX; t[16] = p.hipRX;
  t[17] = p.hipLZ; t[18] = p.hipRZ; t[19] = p.knL; t[20] = p.knR; t[21] = p.anL; t[22] = p.anR;
  t[23] = p.pelvisY; t[24] = p.pelvisZ; t[25] = p.headX; t[26] = p.headY; t[27] = p.headZ; t[28] = p.neckX;
  for (let i = 0; i < NC; i++) { const v = t[i]; if (!(v === v) || v === Infinity || v === -Infinity) t[i] = 0; }
}
// the joints' links (person.js's hierarchy): [joint, parent, ZXY order?]
const LINKS = [[1, 0, 0], [2, 1, 0], [3, 2, 0], [4, 3, 0], [5, 4, 0], [6, 3, 1], [7, 3, 1], [8, 6, 0], [9, 7, 0], [10, 1, 0], [11, 1, 0],
  [12, 10, 0], [13, 11, 0], [14, 12, 0], [15, 13, 0]];
// out = parent x T(x, y, z) R(rx, ry, rz) S(sc) - three.js's Euler orders XYZ (zxy 0) and ZXY (zxy 1), written out; the
// seven values are L[o..o+6] (a Float64Array), so nothing is made or boxed per joint
function link(out, P, L, o, zxy) {
  const x = L[o], y = L[o + 1], z = L[o + 2], sc = L[o + 6];
  const s = Math.cos(L[o + 3]), a = Math.sin(L[o + 3]), co = Math.cos(L[o + 4]), l = Math.sin(L[o + 4]), c = Math.cos(L[o + 5]), h = Math.sin(L[o + 5]);
  let r0, r1, r2, r4, r5, r6, r8, r9, r10;
  if (zxy) {
    const t = co * c, n = co * h, i = l * c, r = l * h;
    r0 = t - r * a; r4 = -s * h; r8 = i + n * a; r1 = n + i * a; r5 = s * c; r9 = r - t * a; r2 = -s * l; r6 = a; r10 = s * co;
  } else {
    const t = s * c, n = s * h, i = a * c, r = a * h;
    r0 = co * c; r4 = -co * h; r8 = l; r1 = n + i * l; r5 = t - r * l; r9 = -a * co; r2 = r - t * l; r6 = i + n * l; r10 = s * co;
  }
  r0 *= sc; r1 *= sc; r2 *= sc; r4 *= sc; r5 *= sc; r6 *= sc; r8 *= sc; r9 *= sc; r10 *= sc;
  const p0 = P[0], p1 = P[1], p2 = P[2], p4 = P[4], p5 = P[5], p6 = P[6], p8 = P[8], p9 = P[9], p10 = P[10], p12 = P[12], p13 = P[13], p14 = P[14];
  out[0] = p0 * r0 + p4 * r1 + p8 * r2; out[1] = p1 * r0 + p5 * r1 + p9 * r2; out[2] = p2 * r0 + p6 * r1 + p10 * r2; out[3] = 0;
  out[4] = p0 * r4 + p4 * r5 + p8 * r6; out[5] = p1 * r4 + p5 * r5 + p9 * r6; out[6] = p2 * r4 + p6 * r5 + p10 * r6; out[7] = 0;
  out[8] = p0 * r8 + p4 * r9 + p8 * r10; out[9] = p1 * r8 + p5 * r9 + p9 * r10; out[10] = p2 * r8 + p6 * r9 + p10 * r10; out[11] = 0;
  out[12] = p0 * x + p4 * y + p8 * z + p12; out[13] = p1 * x + p5 * y + p9 * z + p13; out[14] = p2 * x + p6 * y + p10 * z + p14; out[15] = 1;
}
// the boxes' joints, centres and sizes for a body B and a look (px; CLIENT 4.2's table, the back hair's length by HL):
// into a figure's table [joint, cx, cy, cz, sx, sy, sz] x 17 when its look changes
export function boxTable(B, L, t) {
  const hl = [0, 4, 9, 15][L.hl | 0] || 0;
  const put = (i, j, x, y, z, w, h, d) => { const o = i * 7; t[o] = j; t[o + 1] = x; t[o + 2] = y; t[o + 3] = z; t[o + 4] = w; t[o + 5] = h; t[o + 6] = d; };
  put(0, 5, 0, 4, 0, 8, 8, 8);
  put(1, 5, 0, 6.6, 0.3, 8.6, 3.2, 8.6);
  put(2, 5, 0, 8 - hl / 2, 4.4, 8.2, hl, 1.6);
  put(3, 3, 0, 3, 0, B.chestW, 6, B.chestD);
  put(4, 2, 0, 1, 0, B.waistW, 2, B.waistD);
  put(5, 1, 0, 2, B.hipsZ, B.hipsW, 4, B.hipsD);
  put(6, 6, 0, -1.5, 0, B.armW, 6, B.armD); put(7, 7, 0, -1.5, 0, B.armW, 6, B.armD);
  put(8, 8, 0, -3, 0, B.armW - 0.2, 6, B.armD - 0.2); put(9, 9, 0, -3, 0, B.armW - 0.2, 6, B.armD - 0.2);
  put(10, 10, 0, -3, 0, B.legW, 6, B.legW); put(11, 11, 0, -3, 0, B.legW, 6, B.legW);
  put(12, 12, 0, -3, 0, B.shinW, 6, B.shinW); put(13, 13, 0, -3, 0, B.shinW, 6, B.shinW);
  put(14, 14, 0, -0.6, -0.8, B.shinW, 1.2, B.shinW + 1.8); put(15, 15, 0, -0.6, -0.8, B.shinW, 1.2, B.shinW + 1.8);
  put(16, 5, 0, 8.4, 0, 8.8, 0.8, 8.8);
  return t;
}

const CROWN_C = 0x0f110f;                                    // the crown's chitin
const _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _s = new THREE.Vector3(1, 1, 1), _one = new THREE.Vector3(1, 1, 1);

// a figure: a fake model for holdPose (its measures, clock, phase, carriage) and the eased joints, as person.js keeps them
export class Figure {
  constructor() {
    this.M = { B: standinB(0), s: 1.65 / 32, t: 0, dt: 0, holdPh: 0, phase: 0, dims: { H: 1.65, s: 1.65 / 32, legLen: 12 * 1.65 / 32 }, app: null,
      _ho: poseOut(), holdTurn: null, _hg: null, poseBroken: null };
    this.p = {};
    this.cur = new Float32Array(NC);
    this.tgt = new Float32Array(NC);
    this.spd = new Float64Array(1);                          // her walking pace this step (holdSpeedTo)
    this.turn = new Float64Array(8);                        // the figure's turn: rx, rz, offsets, its place (holdTurn's)
    this.lp = new Float64Array(18 * 7);                       // each joint's offset, rotation and scale this frame
    this.boxes = new Float64Array(BOXES * 7);                 // the boxes on the joints (boxTable)
    this.fresh = true;
    this.lie = 0; this.hipsY = 0; this.lean = 0; this.headPitch = 0; this.headYaw = 0; this.spinA = 0;
    this.J = JOINTS.map(() => new THREE.Matrix4());
    this.world = new THREE.Matrix4();                         // her place: the seat's (or the live body's) position and yaw
    this.hold = { k: '', m: '', sg: 0, sa: 0, ey: NaN, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
    this.look = null; this.lkStr = null; this.crowned = false; this.crownWas = false; this.block = -1; this.key = ''; this.acc = 0; this.n = 0;
    this.kick = null; this.kickT = -1; this.t0 = 0; this.modeUntil = -1; this.modeOn = null; this.modeNight = null; this.modeT = null;
    this.sky = 0.5; this.blk = 0.5; this.dist = 0.5; this.stepDt = 0.5; this.lookSet = false; this.force = false;
    this.seatDev = null; this.seatF = -1; this.seatG = null; this.seatLook = null;
    // a stand-in of a carried kind: the device she rides and its slot frame (placed by it at each pose step), else null
    this.carry = null; this.carryS = 0; this.carryF = null;
    // the face she wears (faceOf her hold's kind, mode and lids: worked out again only when one of them changes)
    this.face = 0; this.faceK = null; this.faceM = null; this.faceEy = NaN; this.faceV = 0;
  }
  // a new woman in this figure (a pooled figure reused): her look, her own phase; the next pose snaps into place
  reset(look, t0) {
    this.setLook(look);
    this.fresh = true; this.lie = 0; this.lean = 0; this.headPitch = 0; this.headYaw = 0; this.spinA = 0;
    const M = this.M;
    M.phase = 0; M.t = num(t0, 0); M.holdTurn = null; M.app = null; this.turn.fill(0);
    this.kick = null; this.kickT = -1; this.acc = 0; this.n = 0; this.modeUntil = -1; this.modeT = null; this.lookSet = false;
    this.seatDev = null; this.seatF = -1; this.seatG = null; this.seatLook = null;
    this.carry = null; this.carryS = 0; this.carryF = null;
    this.faceK = null; this.faceM = null; this.faceEy = NaN; this.faceV = 0;
  }
  // the face for her hold now (faceOf, worked out again only when the hold's kind, mode or lids change)
  faceNow() {
    const H = this.hold, ey = H.ey;
    if (H.k === this.faceK && H.m === this.faceM && (ey === this.faceEy || (ey !== ey && this.faceEy !== this.faceEy))) return this.faceV;
    this.faceK = H.k; this.faceM = H.m; this.faceEy = ey;
    this.faceV = faceOf(H.k, H.m, ey);
    return this.faceV;
  }
  // her look (her measures, her phase, her boxes)
  setLook(look) {
    this.look = look;
    const M = this.M;
    M.B = standinB(look.b); M.s = look.h / 3200; M.dims.H = look.h / 100; M.dims.s = M.s; M.dims.legLen = M.B.legLen * M.s;
    M.holdPh = holdPhase(look.seed);
    boxTable(M.B, look, this.boxes);
    this.lookSet = false;
  }
  // one step of her pose: person.js's update for a held woman (CLIENT 4.3) - the pose's targets, the feet kept on the floor
  // where the pose says, the targets eased (12/s; lying 4/s; the head 6/s), the figure's turn (holdTurn), then the joints
  pose(hold, dt) { this.stepDt = dt > 0 ? dt : 0; this.poseStep(hold); }
  // (the step's length kept on the figure, so the crowd's frame passes no number to it: nothing boxed)
  poseStep(hold) {
    const M = this.M, B = M.B, p = this.p;
    M.dt = this.stepDt;
    // the figure's turn: holdGroupMath eased as holdTurn eases it (4/s), kept in its own array (written in place)
    const G = holdGroupMath(M, hold, M._hg || (M._hg = { rx: 0, rz: 0, pivot: 0, ox: 0, oy: 0, oz: 0 }));
    const T = this.turn, e = this.fresh ? 1 : 1 - Math.exp(-Math.min(0.5, M.dt) * 4);
    T[0] += (G.rx - T[0]) * e; T[1] += (G.rz - T[1]) * e; T[2] += (G.ox - T[2]) * e; T[3] += (G.oy - T[3]) * e; T[4] += (G.oz - T[4]) * e;
    const pv = G.pivot;
    T[5] = pv * Math.sin(T[1]) + T[2]; T[6] = pv - pv * Math.cos(T[1]) * Math.cos(T[0]) + T[3]; T[7] = -pv * Math.cos(T[1]) * Math.sin(T[0]) + T[4];
    M.t += M.dt;
    if (holdSpeedTo(hold, M, this.spd)) M.phase += M.dt * this.spd[0] / Math.max(0.2, M.dims.legLen * 1.15) * Math.PI;
    baseP(p, M);
    const o = holdPose(M, p, null, hold, 0, M._ho);
    let hipsY = o.hipsY;
    const lieDown = o.lie ? 1 : 0;
    if (!lieDown && o.follow) {
      const lowL = Math.min(-B.thighLen * Math.cos(p.hipLX), -B.thighLen * Math.cos(p.hipLX) - B.shinLen * Math.cos(p.hipLX + p.knL));
      const lowR = Math.min(-B.thighLen * Math.cos(p.hipRX), -B.thighLen * Math.cos(p.hipRX) - B.shinLen * Math.cos(p.hipRX + p.knR));
      hipsY = -Math.min(lowL, lowR) + (hipsY - B.legLen);
    }
    const fresh = this.fresh, k = fresh ? 1 : 1 - Math.exp(-M.dt * 12), c = this.cur, tg = this.tgt;
    readP(p, tg);
    for (let i = 0; i < NC; i++) c[i] = fresh ? tg[i] : c[i] + (tg[i] - c[i]) * k;
    this.lie = fresh ? lieDown : this.lie + (lieDown - this.lie) * (1 - Math.exp(-M.dt * 4));
    this.hipsY = fresh ? hipsY : this.hipsY + (hipsY - this.hipsY) * k;
    this.lean = fresh ? o.lean : this.lean + (o.lean - this.lean) * k;
    this.spinA = o.spin ? (this.spinA + o.spin * M.dt) % TAU : this.spinA * (1 - k);
    // the head: its pitch and yaw as person.js turns it with no look target (lying: resting, unless the pose turns it)
    let tp = c[25], ty = c[26];
    if (this.lie > 0.3) { tp = 0; if (!o.headLying) ty = 0; }
    const hk = fresh ? 1 : 1 - Math.exp(-M.dt * 6);
    this.headYaw += (clampN(ty, -1.22, 1.22) - this.headYaw) * hk;
    this.headPitch += (clampN(tp, -0.5, 0.6) - this.headPitch) * hk;
    this.fresh = false;
    this.fk(T);
  }
  // the joints' world matrices from the eased values (person.js's hierarchy and order of rotations)
  fk(T) {
    const B = this.M.B, S = this.M.s, c = this.cur, J = this.J, lie = this.lie, L = this.lp;
    // her place, the figure's turn (holdTurn), the root (lying: turned over, lifted to rest on her back; scaled to her height)
    // - each joint's seven values (offset, rotation, scale) written straight into the table: no call, nothing boxed
    L[112] = T[5]; L[113] = T[6]; L[114] = T[7]; L[115] = T[0]; L[116] = 0; L[117] = T[1]; L[118] = 1;
    L[119] = 0; L[120] = lie * (B.hipsD / 2 + B.hipsZ + 0.1) * S; L[121] = 0; L[122] = -lie * Math.PI / 2; L[123] = this.spinA + lie * Math.PI; L[124] = 0; L[125] = S;
    const R0 = J[0].elements;
    link(R0, this.world.elements, L, 112, 0);
    link(R0, R0, L, 119, 0);
    const hipsY = this.hipsY + (this.M.dims.H * 0.09 / S - this.hipsY) * lie;
    const lean = this.lean, hp = this.headPitch, hy = this.headYaw, sx = B.chestW / 2 + B.armW / 2;
    // hips (pelvisY, pelvisZ); spine; chest; neck; head
    L[7] = 0; L[8] = hipsY; L[9] = 0; L[10] = 0; L[11] = c[23]; L[12] = c[24]; L[13] = 1;
    L[14] = 0; L[15] = B.hipsH; L[16] = 0; L[17] = lean * 0.6 + c[1]; L[18] = -c[23] * 0.5; L[19] = c[2]; L[20] = 1;
    L[21] = 0; L[22] = B.waistH; L[23] = 0; L[24] = lean * 0.4 + c[0]; L[25] = c[3]; L[26] = c[4]; L[27] = 1;
    L[28] = 0; L[29] = B.chestH; L[30] = 0; L[31] = -hp * 0.35 + c[28]; L[32] = hy * 0.4; L[33] = 0; L[34] = 1;
    L[35] = 0; L[36] = 0; L[37] = 0; L[38] = -hp * 0.65; L[39] = hy * 0.6; L[40] = c[27] + Math.sin(this.M.t * 0.7) * 0.015; L[41] = 1;
    // shoulders (ZXY); elbows
    L[42] = -sx; L[43] = B.chestH - 1.5; L[44] = 0; L[45] = c[5]; L[46] = c[6]; L[47] = c[7]; L[48] = 1;
    L[49] = sx; L[50] = B.chestH - 1.5; L[51] = 0; L[52] = c[8]; L[53] = c[9]; L[54] = c[10]; L[55] = 1;
    L[56] = 0; L[57] = -(B.upperArm - 1.5); L[58] = 0; L[59] = c[11]; L[60] = 0; L[61] = 0; L[62] = 1;
    L[63] = 0; L[64] = -(B.upperArm - 1.5); L[65] = 0; L[66] = c[12]; L[67] = 0; L[68] = 0; L[69] = 1;
    // hips L/R; knees; ankles
    L[70] = -B.legX; L[71] = 0; L[72] = 0; L[73] = c[15]; L[74] = 0; L[75] = c[17]; L[76] = 1;
    L[77] = B.legX; L[78] = 0; L[79] = 0; L[80] = c[16]; L[81] = 0; L[82] = c[18]; L[83] = 1;
    L[84] = 0; L[85] = -B.thighLen; L[86] = 0; L[87] = c[19]; L[88] = 0; L[89] = 0; L[90] = 1;
    L[91] = 0; L[92] = -B.thighLen; L[93] = 0; L[94] = c[20]; L[95] = 0; L[96] = 0; L[97] = 1;
    L[98] = 0; L[99] = -B.shinLen; L[100] = 0; L[101] = c[21]; L[102] = 0; L[103] = 0; L[104] = 1;
    L[105] = 0; L[106] = -B.shinLen; L[107] = 0; L[108] = c[22]; L[109] = 0; L[110] = 0; L[111] = 1;
    for (let q = 0; q < LINKS.length; q++) {
      const ln = LINKS[q], i = ln[0];
      link(J[i].elements, J[ln[1]].elements, L, i * 7, ln[2]);
    }
  }
  // the body accessor (CLIENT 6 B(s)): a point given in a joint's skin pixels, in the world (wristL/R: off the elbow);
  // point(joint, [x, y, z], out) as CLIENT 6 writes it, or point(joint, x, y, z, out)
  point(joint, x, y, z, out) {
    if (x !== null && typeof x === 'object') { out = y; z = +x[2] || 0; y = +x[1] || 0; x = +x[0] || 0; }
    let i = JI[joint];
    if (joint === 'wristL' || joint === 'wristR') { i = joint === 'wristL' ? 8 : 9; y -= this.M.B.lowerArm; }
    if (i === undefined) i = 1;
    return out.set(x, y, z).applyMatrix4(this.J[i]);
  }
  quat(joint, out) {
    const i = JI[joint] !== undefined ? JI[joint] : 1;
    this.J[i].decompose(_v, out, _s);
    return out;
  }
}

// ------------------------------------------------------------------------------------------------- the crowd (one draw)
export const CROWD_FIG = 256, BOXES = 17;
// the crowd's material: the devices' shared uniforms (their world light, fog, cutaway and lamps, written each frame by
// the device manager) when given, else its own
export function crowdMaterial(U) {
  return shaderMaterial(U || makeUniforms(), CROWD_FRAG, {}, { vert: CROWD_VERT, side: THREE.FrontSide });
}
// how far a garment colour must stay from her skin tone (sum of the channels' differences, 0..765)
export const GARMENT_MIN = 96;
const cdist = (a, b) => Math.abs(((a >> 16) & 255) - ((b >> 16) & 255)) + Math.abs(((a >> 8) & 255) - ((b >> 8) & 255)) + Math.abs((a & 255) - (b & 255));
const CLOTH = [0x2a2a30, 0xd8d4c8, 0x3a4a6a];                // slate, linen, indigo: the last resort, the farthest from her skin
// a garment colour as drawn: itself, unless it would read as her skin - then darker (on a light skin) or lighter (on a
// dark one), step by step, until it reads as cloth
function farFromSkin(col, skin) {
  if (cdist(col, skin) >= GARMENT_MIN) return col;
  const light = ((skin >> 16) & 255) * 0.3 + ((skin >> 8) & 255) * 0.59 + (skin & 255) * 0.11 > 90;
  let r = (col >> 16) & 255, g = (col >> 8) & 255, b = col & 255;
  for (let i = 0; i < 8; i++) {
    if (light) { r = Math.round(r * 0.72); g = Math.round(g * 0.72); b = Math.round(Math.min(255, b * 0.8 + 6)); }
    else { r = Math.round(r + (232 - r) * 0.3); g = Math.round(g + (228 - g) * 0.3); b = Math.round(b + (220 - b) * 0.3); }
    const c = (r << 16) | (g << 8) | b;
    if (cdist(c, skin) >= GARMENT_MIN) return c;
  }
  let best = CLOTH[0];
  for (const c of CLOTH) if (cdist(c, skin) > cdist(best, skin)) best = c;
  return best;
}
// the colours of a look's 17 boxes: [above the split, below it, split 0..1, face layer or -1] (CLIENT 4.2's table). A
// garment is drawn in one colour wherever it is: the colour it is drawn in (held apart from her skin tone: farFromSkin)
// is worked out once and used for every box the table draws in TOP or BOT - the torso and waist (always), the sleeves
// (by SL, the part above the split included), the hips and thighs (always), the shins (BK 0 or 2) - so a garment of her
// own skin tone never reads as bare limbs under a band of cloth. Only what the table leaves bare is SKIN. `face`: the
// head's face layer (faceOf; 0 when not given).
export function boxColours(L, crowned, out, face) {
  const o = out || new Array(BOXES * 4);
  const top = farFromSkin(L.top, L.skin), bot = farFromSkin(L.bot, L.skin), skin = L.skin;
  const put = (i, c0, c1, split, fc) => { o[i * 4] = c0; o[i * 4 + 1] = c1; o[i * 4 + 2] = split; o[i * 4 + 3] = fc; };
  put(0, skin, skin, 0, face >= 0 && face <= 3 ? face | 0 : 0);
  put(1, L.hair, L.hair, 0, -1);
  put(2, L.hair, L.hair, 0, -1);
  put(3, top, top, 0, -1);
  put(4, top, top, 0, -1);
  put(5, bot, bot, 0, -1);
  const sl = L.sl | 0, bk = L.bk | 0;
  const upper = sl === 0 ? skin : top, lower = sl === 2 ? top : skin, split = sl === 1 ? 0.55 : 0;   // (SL 1: TOP above 0.55, SKIN below)
  put(6, upper, lower, split, -1); put(7, upper, lower, split, -1);
  const fore = sl === 2 ? top : skin;
  put(8, fore, fore, 0, -1); put(9, fore, fore, 0, -1);
  put(10, bot, bot, 0, -1); put(11, bot, bot, 0, -1);
  const shin = bk === 1 ? skin : bot;
  put(12, shin, shin, 0, -1); put(13, shin, shin, 0, -1);
  put(14, L.shoe, L.shoe, 0, -1); put(15, L.shoe, L.shoe, 0, -1);
  put(16, CROWN_C, CROWN_C, 0, -1);
  return o;
}

// The face a figure wears (CLIENT 4.2: the head's front face samples bio_face<k>; textures.js bioFace: 0 at rest, 1 uneasy,
// 2 eyes closed, 3 afraid - wide eyes and the mouth open). It follows her state - her mode and her lids (the hold's `ey`
// when it has one, else the mode's) - never her seed: eyes closed when the lids are low (dozing, enduring, sedated), the
// afraid face only in the modes of fear, uneasy in the hard ones, at rest otherwise. A pose whose face is never held open
// (the Echo: decisions - no open mouth, her mouth moves only when she speaks, and a crowd face cannot move; or a
// registered pose's `shut`) never wears the afraid face: uneasy instead.
export const FACE_REST = 0, FACE_UNEASY = 1, FACE_SHUT = 2, FACE_AFRAID = 3;
export const FACE_LIDS = 0.42;                               // lids below this: the eyes drawn closed
const FACE_OF_MODE = Object.freeze({ panic: 3, terror: 3, claustro: 3, break: 3,
  struggle: 1, plead: 1, call: 1, defiant: 1, sag: 1, despair: 1, relive: 1, resist: 1 });
const SHUT_FACE = Object.freeze({ echo: 1 });
export function faceShut(k) {
  if (own(SHUT_FACE, k)) return true;
  const def = typeof k === 'string' ? poseDef(k) : null;
  return !!(def && def.shut);
}
export function faceOf(k, m, ey) {
  const md = own(MODES, m) ? MODES[m] : null;
  const lids = typeof ey === 'number' && ey - ey === 0 ? ey : md ? md.lids : 1;
  if (lids < FACE_LIDS) return FACE_SHUT;
  const f = md && own(FACE_OF_MODE, m) ? FACE_OF_MODE[m] : FACE_REST;
  return f === FACE_AFRAID && faceShut(k) ? FACE_UNEASY : f;
}
export class Crowd {
  constructor(material, cap = CROWD_FIG) {
    this.cap = cap;
    const n = cap * BOXES;
    this.geo = new THREE.BoxGeometry(1, 1, 1);
    this.c0 = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3);
    this.c1 = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3);
    this.ip = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4);
    for (const a of [this.c0, this.c1, this.ip]) a.setUsage(THREE.DynamicDrawUsage);
    this.geo.setAttribute('iC0', this.c0); this.geo.setAttribute('iC1', this.c1); this.geo.setAttribute('iP', this.ip);
    this.mesh = new THREE.InstancedMesh(this.geo, material || crowdMaterial(null), n);
    this.mesh.name = 'hollow-crowd';
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.instanceMatrix.array.fill(0);                  // every box zero-scaled until a figure takes its block
    this.mesh.count = 0;
    this.mesh.frustumCulled = false;
    this.freeList = [];
    this.high = 0;                                            // blocks ever used (the draw's count / 17)
    this.lo = [Infinity, Infinity, Infinity]; this.hi = [-1, -1, -1];   // dirty blocks: matrices, colours, light
    this._cols = new Array(BOXES * 4);
  }
  get used() { return this.high - this.freeList.length; }
  alloc() {
    if (this.freeList.length) return this.freeList.pop();
    if (this.high >= this.cap) return -1;
    return this.high++;
  }
  release(b) {
    if (!(b >= 0) || b >= this.high) return;
    this.mesh.instanceMatrix.array.fill(0, b * BOXES * 16, (b + 1) * BOXES * 16);
    this._dirty(0, b);
    this.freeList.push(b);
  }
  _dirty(w, b) { if (b < this.lo[w]) this.lo[w] = b; if (b > this.hi[w]) this.hi[w] = b; }
  // a look's colours into a block (once per look), the face she wears with it
  setLook(b, L, crowned, face) {
    const cols = boxColours(L, crowned, this._cols, face), c0 = this.c0.array, c1 = this.c1.array, ip = this.ip.array;
    for (let i = 0; i < BOXES; i++) {
      const k = b * BOXES + i, a = cols[i * 4], z = cols[i * 4 + 1];
      c0[k * 3] = ((a >> 16) & 255) / 255; c0[k * 3 + 1] = ((a >> 8) & 255) / 255; c0[k * 3 + 2] = (a & 255) / 255;
      c1[k * 3] = ((z >> 16) & 255) / 255; c1[k * 3 + 1] = ((z >> 8) & 255) / 255; c1[k * 3 + 2] = (z & 255) / 255;
      ip[k * 4] = cols[i * 4 + 2]; ip[k * 4 + 1] = cols[i * 4 + 3];
    }
    this._dirty(1, b);
  }
  // the face she wears now (her mode changed): the head's face layer alone (the light's upload carries it)
  setFace(b, face) {
    const k = b * BOXES * 4 + 1, f = face >= 0 && face <= 3 ? face | 0 : 0;
    if (this.ip.array[k] === f) return;
    this.ip.array[k] = f;
    this._dirty(2, b);
  }
  // the face layer a block's head wears (the tests read it)
  faceOf(b) { return b >= 0 ? this.ip.array[b * BOXES * 4 + 1] : -1; }
  // the light she stands in (the sky's and the hive's, 0..1) into her block, when it changed
  setLight(b, F) {
    const ip = this.ip.array, sky = F.sky, blk = F.blk;
    let ch = false;
    for (let i = 0; i < BOXES; i++) {
      const k = (b * BOXES + i) * 4;
      if (ip[k + 2] !== sky || ip[k + 3] !== blk) { ip[k + 2] = sky; ip[k + 3] = blk; ch = true; }
    }
    if (ch) this._dirty(2, b);
  }
  // the figure's boxes into its block: each a unit box set on its joint (J x T(centre) x S(size), written out)
  setBody(b, F) {
    const arr = this.mesh.instanceMatrix.array, t = F.boxes, J = F.J;
    for (let i = 0; i < BOXES; i++) {
      const o = (b * BOXES + i) * 16, q = i * 7;
      if ((i === 16 && !F.crowned) || !(t[q + 5] > 0)) { for (let n = 0; n < 16; n++) arr[o + n] = 0; continue; }
      const e = J[t[q]].elements, cx = t[q + 1], cy = t[q + 2], cz = t[q + 3], w = t[q + 4], h = t[q + 5], d = t[q + 6];
      arr[o] = e[0] * w; arr[o + 1] = e[1] * w; arr[o + 2] = e[2] * w; arr[o + 3] = 0;
      arr[o + 4] = e[4] * h; arr[o + 5] = e[5] * h; arr[o + 6] = e[6] * h; arr[o + 7] = 0;
      arr[o + 8] = e[8] * d; arr[o + 9] = e[9] * d; arr[o + 10] = e[10] * d; arr[o + 11] = 0;
      arr[o + 12] = e[0] * cx + e[4] * cy + e[8] * cz + e[12]; arr[o + 13] = e[1] * cx + e[5] * cy + e[9] * cz + e[13];
      arr[o + 14] = e[2] * cx + e[6] * cy + e[10] * cz + e[14]; arr[o + 15] = 1;
    }
    this._dirty(0, b);
  }
  // the dirty blocks' ranges uploaded (one update range per attribute), the draw's count
  flush() {
    for (let w = 0; w < 3; w++) {
      if (this.hi[w] < 0) continue;
      const from = this.lo[w] * BOXES, count = (this.hi[w] - this.lo[w] + 1) * BOXES;
      if (w === 0) this._range(this.mesh.instanceMatrix, from, count);
      else if (w === 2) this._range(this.ip, from, count);
      else { this._range(this.c0, from, count); this._range(this.c1, from, count); this._range(this.ip, from, count); }
      this.lo[w] = Infinity; this.hi[w] = -1;
    }
    this.mesh.count = this.high * BOXES;
  }
  // one update range a buffer (its own object, reused: three's addUpdateRange makes one a call); a range not yet uploaded
  // is widened to cover this one too
  _range(a, from, count) {
    const r = a.userData && a.userData.rng ? a.userData.rng : (a.userData || (a.userData = {})).rng = { start: 0, count: 0 };
    const s0 = from * a.itemSize, n = count * a.itemSize, list = a.updateRanges;
    if (list.length && list[list.length - 1] === r) { const end = Math.max(r.start + r.count, s0 + n); r.start = Math.min(r.start, s0); r.count = end - r.start; }
    else { r.start = s0; r.count = n; list.push(r); }
    a.needsUpdate = true;
  }
  dispose() {
    this.geo.dispose();
    if (this.mesh.parent) this.mesh.parent.remove(this.mesh);
  }
}

// ------------------------------------------------------------------------------------------------- the stand-ins' moods
// a deterministic 0..1 from an integer (no Math.random: CLIENT 0.2 #4)
export function hash01(n) {
  let h = Math.imul((n | 0) ^ 0x9e3779b9, 0x85ebca6b);
  h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}
const DEFAULT_MOOD = Object.freeze({ on: 'endure', off: 'watch', night: 'doze', mix: Object.freeze([['despair', 0.15], ['listen', 0.1]]) });
// standinMode (CLIENT 4.3.5): her mode when nobody is there to choose it - from the device's table, whether it runs, the
// hour and her seed; a new choice every 40-90 s, staggered (a row never changes in step). Returns the mode name.
export function standinMode(T, on, night, seed, t) {
  const M = T && typeof T === 'object' ? T : DEFAULT_MOOD;
  const sd = Math.abs(Math.floor(num(seed, 0))) % 100000;
  const epoch = Math.floor((num(t, 0) + (sd % 61)) / (40 + (sd % 50)));
  const r = hash01(sd * 31 + epoch);
  let m = night && M.night && r < 0.6 ? M.night : (on ? M.on : M.off) || 'endure';
  let acc = 0;
  const mix = Array.isArray(M.mix) ? M.mix : DEFAULT_MOOD.mix;
  for (let i = 0; i < mix.length; i++) { const e = mix[i]; if (!Array.isArray(e)) continue; acc += num(e[1], 0); if (r < acc) { m = e[0]; break; } }
  return own(MODES, m) ? m : 'endure';
}
// how long a mode choice lasts for a seed (the epoch length above), for the tests
export function moodPeriod(seed) { return 40 + ((Math.abs(Math.floor(num(seed, 0))) % 100000) % 50); }

// The 14 v1 kinds' stand-ins (CLIENT 6.34): the pose of every slot, the moods, crowned or not, the crowd radius, and the
// seat - the server's v1 body_at (dev_basic.py), computed here from the anchor and the facing when the tile carries no
// seat frames (tile.g.sc: the framework's, which win). seat(a, f, slot, H, out) -> out [x, y, z, yaw] in the world.
const yawOf = (f) => Math.atan2(-DIRS[f & 3][0], -DIRS[f & 3][1]);
function seatDefault(a, f, slot, H, out) { out[0] = a[0] + 0.5; out[1] = a[1] + 0.0625; out[2] = a[2] + 0.5; out[3] = yawOf(f); return out; }
const mood = (on, off, mix, night = null) => Object.freeze({ on, off, night, mix: Object.freeze(mix.map((m) => Object.freeze(m))) });
export const V1_STANDINS = Object.freeze({
  berth: { pose: 'berth', crowd: 20, mood: mood('dream', 'dream', []),
    seat(a, f, slot, H, out) { const [dx, dz] = DIRS[f & 3], k = 0.5 - 0.22 * H; out[0] = a[0] + 0.5 + dx * k; out[1] = a[1] + 0.12; out[2] = a[2] + 0.5 + dz * k; out[3] = Math.atan2(dx, dz); return out; } },
  frame: { pose: 'frame', mood: mood('endure', 'watch', [['despair', 0.15], ['listen', 0.1]], 'doze'), seat: seatDefault },
  cocoon: { pose: 'cocoon', mood: mood('endure', 'endure', [['claustro', 0.2]]), seat: seatDefault },
  loom: { pose: 'loom', crowned: true, mood: mood('work', 'work', []),
    seat(a, f, slot, H, out) { out[0] = a[0] + 0.5; out[1] = a[1] + 0.625; out[2] = a[2] + 0.5; out[3] = yawOf(f); return out; } },
  memory: { pose: 'memory', mood: mood('engaged', 'engaged', [['relive', 0.3]]),
    seat(a, f, slot, H, out) { out[0] = a[0] + 0.5; out[1] = a[1] + 0.5; out[2] = a[2] + 0.5; out[3] = yawOf(f); return out; } },
  cradle: { pose: 'cradle', mood: mood('drift', 'drift', []),
    seat(a, f, slot, H, out) { out[0] = a[0] + 0.5; out[1] = a[1] - 3.6; out[2] = a[2] + 0.5; out[3] = yawOf(f); return out; } },
  organ: { pose: 'organ', mood: mood('hum', 'hum', []), seat: seatDefault },
  dynamo: { pose: 'wheel', crowned: true, mood: mood('walk', 'walk', []),
    // on the blueprint's walker cells, where the server seats them (hive_gen gives every dynamo three, [ax - 1, ax, ax + 1]
    // across the way the walkers face, and Devices.make puts the walkers on them: body_at's `walk` branch) - slot s at
    // (s - 1) m along DIRS[(f + 3) & 3], on the floor 3 m under the axle
    seat(a, f, slot, H, out) {
      const d = DIRS[(f + 3) & 3], off = (((slot % 3) + 3) % 3) - 1;
      out[0] = a[0] + 0.5 + d[0] * off; out[1] = a[1] - 3.0; out[2] = a[2] + 0.5 + d[1] * off; out[3] = yawOf(f); return out;
    } },
  maw: { pose: 'maw', mood: mood('watch', 'watch', [['terror', 0.3]]), seat: seatDefault },
  echo: { pose: 'echo', mood: mood('silence', 'silence', [['speak', 0.4]]), seat: seatDefault },
});
export const CROWD_R = 28;                                    // a live occupant's crowd radius when the kind names none (3.4)

// a kind's stand-in facts, from its KIND v2 entry (def) and else the v1 table: {pose(slot), mood, crowned, crowd}
export function standinSpec(kind, def) {
  const v1 = own(V1_STANDINS, kind) ? V1_STANDINS[kind] : null;
  const d = def && typeof def === 'object' ? def : null;
  const lod = d && d.lod && typeof d.lod === 'object' ? d.lod : null;
  return {
    pose: d && d.pose !== undefined ? d.pose : v1 ? v1.pose : null,
    mood: d && d.standin && typeof d.standin === 'object' ? d.standin : v1 ? v1.mood : DEFAULT_MOOD,
    crowned: d ? !!(d.crown || (d.standin && d.standin.crowned)) || !!(v1 && v1.crowned) : !!(v1 && v1.crowned),
    crowd: lod && Number.isFinite(lod.crowd) ? lod.crowd : v1 && v1.crowd ? v1.crowd : CROWD_R,
    seats: d && Array.isArray(d.seats) ? d.seats : null,
    seat: v1 ? v1.seat : seatDefault,
    hx: d && typeof d.hx === 'function' ? d.hx : null,
    // a carried kind (CLIENT 4.5: the carousel's wheel, the drover's boom, the lavage's floor, the inmost's beat, the docked
    // capsule): where each slot is this frame, slotFrame(D, dev, slot, out {p: Vector3, yaw}) - its stand-ins ride it
    slotFrame: d && d.carried && typeof d.slotFrame === 'function' ? d.slotFrame : null,
  };
}
// the hold kind a slot's occupant is posed with: a kind's `pose` is a name, or one name per slot (the arbour)
export function poseOfSlot(pose, slot) {
  if (typeof pose === 'string') return pose;
  if (Array.isArray(pose) && pose.length) return String(pose[Math.min(pose.length - 1, Math.max(0, slot | 0))]);
  return '';
}

// ------------------------------------------------------------------------------------------------- the manager
// Standins: every occupied slot drawn by exactly one figure (CLIENT 4.4). For each occupied slot of a device the hub
// knows: her live model when she is in the snapshot, built, placed and within her kind's crowd radius (entities.js
// decides that with hysteresis and sets e._crowd); otherwise a crowd figure - posed from her live hold and her own look
// when she is live, else from the tile's look (or the default look) and a mood chosen in the browser.
const SOURCE_LIVE = 'live', SOURCE_CROWD = 'crowd', SOURCE_STANDIN = 'standin';
export class Standins {
  constructor(game, hub, opts = {}) {
    this.game = game;
    this.hub = hub;
    this._ownU = opts.material || opts.uniforms ? null : makeUniforms();      // (no device manager's uniforms: its own, kept up)
    this.crowd = new Crowd(opts.material || crowdMaterial(opts.uniforms || this._ownU), opts.cap || CROWD_FIG);
    if (game && game.scene && opts.addToScene !== false) game.scene.add(this.crowd.mesh);
    this.figs = new Map();                   // 'dev key:slot' -> its figure
    this.pool = [];                          // figures no slot uses (reused: nothing is made in steady state)
    this.frame = 0;
    this.time = 0;
    this._occ = new Map();                   // anchor key -> [live entity by slot] (reused arrays)
    this._keys = new Map();                  // anchor key -> its 16 slot keys (made once a device, forgotten with it)
    this._keyDev = new Map();                // slot key -> its anchor key
    this._specs = new Map();                 // kind -> {def, spec} (made again only when the kind's definition changes)
    this._seat = [0, 0, 0, 0];
    this._v = new THREE.Vector3();
    this._cf = { p: new THREE.Vector3(), yaw: 0 };       // a carried slot's frame (slotFrame's out)
    this._cfP = this._cf.p;
    this.drawn = new Map();                  // slot key -> 'live' | 'crowd' | 'standin' (as drawn this frame; the tests read it)
    this._at = new Map();                    // slot key -> the frame it was drawn in
    this.errors = 0;
    this.disposed = false;
    this._dt = 0; this._dtDev = -1; this._cam = null; this._stale = 0; this._devsNow = null;
    this.managed = false;                    // (driven by the manager's hook: device, hide, flush)
    this._hid = new Set();                   // anchor keys of the devices the manager hides now (managed: drawn by nobody)
    this._mFrame = -1;
    this._bind();
  }

  // the live occupants of every anchor, by slot (the people whose snapshot holds them there)
  _indexOcc() {
    this._occ.forEach(this._clearOcc);
    const E = this.game && this.game.entities;
    if (E && E.map && E.map.forEach) E.map.forEach(this._addOcc);
  }
  _addOne(e) {
    const h = e && e.last && e.last.hold;
    if (!h || typeof h !== 'object' || !Array.isArray(h.at) || h.at.length < 3 || e.last.dead) return;
    if (e._hkAt !== h.at) { e._hkAt = h.at; e._hk = keyOf(h.at); }              // (her anchor's key, made once a snapshot)
    let a = this._occ.get(e._hk);
    if (!a) { a = []; this._occ.set(e._hk, a); }
    const s = Math.max(0, Math.min(15, num(h.s, 0) | 0));
    while (a.length <= s) a.push(null);
    a[s] = e;
  }
  _slotKey(devKey, s) {
    let a = this._keys.get(devKey);
    if (!a) { a = []; for (let i = 0; i < 16; i++) { const k = devKey + ':' + i; a.push(k); this._keyDev.set(k, devKey); } this._keys.set(devKey, a); }
    return a[s];
  }
  _spec(kind) {
    const hub = this.hub, def = hub && hub.kindDef ? hub.kindDef(kind) : null;
    let c = this._specs.get(kind);
    if (!c || c.def !== def) { c = { def, spec: standinSpec(kind, def) }; this._specs.set(kind, c); }
    return c.spec;
  }

  // a figure for a slot (from the pool, or made the first time the crowd grows to it); its look (and the tile string it
  // came from, so an unchanged string is not looked up again)
  _fig(key, look, str) {
    let F = this.figs.get(key);
    if (F) { if (F.look !== look) F.setLook(look); F.lkStr = str; return F; }
    const b = this.crowd.alloc();
    if (b < 0) return null;
    F = this.pool.pop() || new Figure();
    F.reset(look, this.time);
    F.key = key; F.block = b; F.lkStr = str; F.t0 = 0; F.hadHx = true;
    this.figs.set(key, F);
    return F;
  }
  _drop(key) {
    const F = this.figs.get(key);
    if (!F) return;
    this.figs.delete(key);
    this.crowd.release(F.block);
    F.block = -1;
    this.pool.push(F);
  }

  // the kicks the hub routes to a device's stand-ins (one slot, or every slot when slot is null)
  kickAt(devKey, slot, name) {
    if (!KICKS.includes(name)) return 0;
    const a = this._keys.get(devKey);
    if (!a) return 0;
    let n = 0;
    for (let s = 0; s < 16; s++) {
      if (slot !== null && slot !== undefined && s !== (slot | 0)) continue;
      const F = this.figs.get(a[s]);
      if (F) { F.kick = name; F.kickT = this.time; n++; }
    }
    return n;
  }

  // Two ways to be driven, by the same rules:
  //  * standalone (today's device manager): the hub's frame calls update(dt, camera), which looks at every device record
  //    the manager keeps (D.devs);
  //  * managed (the manager v2's hook, devices.standins = this): the manager calls device(D, dev, f) for each shown device
  //    after its frame (every frame near, every third far: f.dt is the time since its last), hide(D, dev) whenever a device
  //    is hidden, freed or removed, and flush(D) at the end of its frame; update() then only keeps the world's light.
  // A device looked at forgets at once the slots it did not draw (emptied, cut away, her model drawing her); a device the
  // manager skips (its cadence; broken or growing, frozen) keeps its figures as they were.
  update(dt, camera) {
    if (this.disposed) return;
    if (this._ownU) this._shareWorld();
    if (this.managed) return;
    this._begin(dt, camera);
    const D = this.hub && this.hub.devices, devs = D && D.devs;
    if (devs && devs.forEach) devs.forEach(this._eachDev);
    this._sweep(D, 0);
  }
  device(D, dev, f) {
    if (this.disposed || !dev) return;
    if (this._hid.size && this._hid.has(dev.key)) this._hid.delete(dev.key);
    this._frameOf(D, f);
    this._dtDev = f && f.dt > 0 ? Math.min(0.3, f.dt) : this._dt;
    try { this._device(dev); } catch (err) { this.errors++; if (this.errors < 5) console.warn('hollow stand-ins:', err); }
    this._dtDev = -1;
  }
  hide(D, dev) {
    if (this.disposed || !dev || typeof dev.key !== 'string') return;
    if (!this._hid.has(dev.key)) {
      this._hid.add(dev.key);
      // a live woman the crowd was drawing at a device the manager now hides goes back to her model this very frame (from
      // the next, entities.js keeps her model: hub.crowdDraws says the crowd cannot draw her here) - never a frame without her
      const live = this._occ.get(dev.key);
      if (live) {
        for (let s = 0; s < live.length; s++) {
          const e = live[s];
          if (e && e._crowd && e.model) { e._crowd = false; e._shown = true; if (e.model.group) e.model.group.visible = true; }
        }
      }
    }
    this._clearDev(dev.key, true);
    this._forgetDev(dev.key);                         // (hidden every frame: after the first, one lookup)
  }
  // whether the crowd draws the occupants of the device at this anchor key (managed: not while the manager hides it)
  drawsAt(key) { return !this.disposed && !(this.managed && this._hid.has(key)); }
  flush(D) {
    if (this.disposed) return;
    this._frameOf(D, null);
    this._sweep(D, 120);                              // (a device gone from the manager's map without a hide: two seconds)
  }
  // the manager's frame begins at its first call (its frame number; its time when it has none)
  _frameOf(D, f) {
    const tok = D && typeof D.frameN === 'number' ? D.frameN : f && typeof f.t === 'number' ? f.t : this._mFrame;
    if (tok === this._mFrame) return;
    this._mFrame = tok;
    this._begin(f ? (f.dt0 > 0 ? f.dt0 : f.dt > 0 ? f.dt : 0) : 0, f ? f.cam : null);
  }
  // a frame begins: its time, the camera, who is held where
  _begin(dt, camera) {
    this._dt = Math.min(0.3, dt > 0 ? dt : 0);
    this.time += this._dt;
    this.frame++;
    this._cam = camera && camera.position ? camera.position : null;
    this._indexOcc();
  }
  // the slots of a device it did not draw this frame (all of them: hidden) are drawn by nobody; their figures go back
  _clearDev(devKey, all) {
    const a = this._keys.get(devKey);
    if (!a) return;
    for (let s = 0; s < 16; s++) {
      const key = a[s], at = this._at.get(key);
      if (at === undefined || (!all && at === this.frame)) continue;
      this._at.delete(key);
      this.drawn.delete(key);
      if (this.figs.has(key)) this._drop(key);
    }
  }
  _forgetDev(devKey) {
    const a = this._keys.get(devKey);
    if (!a) return;
    for (let s = 0; s < 16; s++) if (this._at.has(a[s])) return;       // (still drawn somewhere: kept)
    for (let s = 0; s < 16; s++) this._keyDev.delete(a[s]);
    this._keys.delete(devKey);
  }
  // the frame's end: a slot not drawn for longer than `stale` frames whose device is gone (standalone: every device is
  // looked at each frame, so a slot not drawn this frame belongs to a device no longer there) is let go; the uploads
  _sweep(D, stale) {
    this._stale = stale;
    this._devsNow = D && D.devs && D.devs.has ? D.devs : null;
    this._at.forEach(this._sweepAt);
    for (let i = 0; i < this._gone.length; i++) {
      const key = this._gone[i];
      this._at.delete(key);
      this.drawn.delete(key);
      if (this.figs.has(key)) this._drop(key);
      const dk = this._keyDev.get(key);
      if (dk !== undefined && !(this._devsNow && this._devsNow.has(dk))) this._forgetDev(dk);
    }
    this._gone.length = 0;
    this._devsNow = null;
    this.crowd.flush();
  }
  _mark(key, source) { this.drawn.set(key, source); this._at.set(key, this.frame); }
  // (made once: the callbacks the frame's sweeps run, so nothing is made per frame)
  _bind() {
    this._gone = [];
    this._eachDev = (dev) => { try { this._device(dev); } catch (err) { this.errors++; if (this.errors < 5) console.warn('hollow stand-ins:', err); } };
    this._sweepAt = (at, key) => {
      if (this.frame - at <= this._stale) return;
      if (this._stale > 0 && this._devsNow && this._devsNow.has(this._keyDev.get(key))) return;     // (frozen or skipped: kept)
      this._gone.push(key);
    };
    this._clearOcc = (a) => { a.length = 0; };
    this._addOcc = (e) => this._addOne(e);
  }
  // the crowd's own uniforms (when no device manager shares its own): the world's light, fog and cutaway, as devices.js
  // copies them for its materials
  _shareWorld() {
    const U = this._ownU, w = this.game && this.game.world, sh = w && w.materials && w.materials.shared;
    if (!sh) return;
    for (const k of ['uDaylight', 'uMinLight', 'uFogNear', 'uFogFar', 'uHaze', 'uCut']) if (sh[k] && U[k]) U[k].value = sh[k].value;
    for (const k of ['uAmbColor', 'uSunColor', 'uFogColor']) if (sh[k] && U[k]) U[k].value.copy(sh[k].value);
    if (sh.uSunDir && U.uSunDir) U.uSunDir.value.copy(sh.uSunDir.value);
  }

  // a device's occupied slots: those its tile says are occupied, and any a live woman is held in (the tile's state can
  // lag her snapshot: the crowd still draws her when her model is hidden for it - entities.js hides it only for a device
  // the hub knows, hub.crowdDraws)
  _device(dev) {
    if (typeof dev.key !== 'string') return;
    const occ = Array.isArray(dev.occ) ? dev.occ : NO_OCC;
    const live = this._occ.get(dev.key);
    if ((occ.length || (live && live.length)) && dev.pos) this._slots(dev, occ);
    this._clearDev(dev.key, false);
  }
  _slots(dev, occ) {
    const hub = this.hub, cam = this._cam;
    const spec = this._spec(dev.kind);
    const shown = dev.see !== false && (dev.vis ? (dev.vis.grp ? dev.vis.grp.visible !== false : true) : false);
    const lk = Array.isArray(dev.lk) && dev.lk.length ? dev.lk : hub && hub.tileLooks ? hub.tileLooks(dev.key) : null;
    const g = dev.g && typeof dev.g === 'object' && dev.g.sc ? dev.g : hub && hub.tileGeom ? hub.tileGeom(dev.key) : null;
    const live = this._occ.get(dev.key) || null;     // (the crowd's own index, current every frame: a manager's slots are only filled on its frames)
    const mid = dev.mid || this._v.set(dev.pos[0] + 0.5, dev.pos[1] + 1, dev.pos[2] + 0.5);
    const dx = cam ? cam.x - mid.x : 0, dy = cam ? cam.y - mid.y : 0, dz = cam ? cam.z - mid.z : 0;
    const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
    const on = !(dev.st && (dev.st.on === false || dev.st.on === 0)) && !(dev.pw <= 0.05);
    const env = this.game && this.game.env, night = !!(env && env.daylight < 0.25);
    const n = Math.min(16, Math.max(occ.length, live ? live.length : 0));
    for (let s = 0; s < n; s++) {
      const e = live && s < live.length ? live[s] : null;
      if (!e && (s >= occ.length || occ[s] === null || occ[s] === undefined || occ[s] === false)) continue;
      const key = this._slotKey(dev.key, s);
      if (e) {
        // live: her model draws her unless it is hidden for the crowd or not yet built and placed (the hand-over: the crowd
        // keeps her until her model has been drawn once)
        if (!e._crowd && e.model && e._shown) { this._mark(key, SOURCE_LIVE); if (this.figs.has(key)) this._drop(key); continue; }
        if (e.obj && e.obj.visible === false) continue;                  // (cut away, or on a hidden deck: nobody draws her)
        const F = this._fig(key, this._lookOfEntity(e), null);
        if (!F) continue;
        this._mark(key, SOURCE_CROWD);
        this._liveHold(F, e);
        if (e.obj) this._placeAt(F, e.obj.position, e.obj.rotation);
        this._light(F, dev);
        F.crowned = !!(e.last && e.last.crown);                             // (a live woman wears a crown only while she has one)
        if (cam && e.obj) { const q = e.obj.position, ex = cam.x - q.x, ey = cam.y - q.y, ez = cam.z - q.z; F.dist = Math.sqrt(ex * ex + ey * ey + ez * ez); }
        else F.dist = dist;
        F.carry = null;                                                      // (placed with her live body: entities.js carries her)
        this._poseFig(F);
        F.seatDev = null;                                                    // (a stand-in again later: her seat set anew)
        continue;
      }
      if (!shown || (hub && hub.awaited && hub.awaited(dev))) continue;      // (the device not drawn: its stand-ins neither; nor one still in a capsule on her way to it)
      const str = lk ? lk[s] : null;
      let F = this.figs.get(key);
      const look = F && F.lkStr === str && F.look ? F.look : parseLook(str, key);
      F = this._fig(key, look, str);
      if (!F) continue;
      this._mark(key, SOURCE_STANDIN);
      this._standinHold(F, dev, s, spec, on, night);
      if (F.seatDev !== dev || F.seatF !== dev.f || F.seatG !== g || F.seatLook !== look) this._seatOf(F, dev, s, spec, g, look);
      F.carry = spec.slotFrame ? dev : null; F.carryS = s; F.carryF = spec.slotFrame;
      this._light(F, dev);
      F.crowned = spec.crowned;
      F.dist = dist;
      this._poseFig(F);
    }
  }

  // her look from her appearance (cached on the entity until her appearance changes)
  _lookOfEntity(e) {
    const E = this.game.entities, app = E && E.apps ? E.apps.get(e.id) : null;
    if (e._look && e._lookApp === app) return e._look;
    e._lookApp = app;
    e._look = app ? lookOfApp(app, REG || this.game.reg || null) : parseLook(null, 'ent:' + e.id);
    return e._look;
  }
  // a live occupant's hold for her crowd figure: the composed one entities.js keeps (snapshot, extras, kick); a new figure
  // takes up her model's clock and stride where they are (the hand-over keeps her rhythms)
  _liveHold(F, e) {
    copyHold(F.hold, e._hold || (e.last && e.last.hold) || null);
    if (F.n === 0 && e.model) { if (Number.isFinite(e.model.t)) F.M.t = e.model.t; if (Number.isFinite(e.model.phase)) F.M.phase = e.model.phase; }
  }
  // a stand-in's hold: the slot's pose, her mood (chosen again only when its time is up or the device's state changed),
  // the device's extras for the slot, a kick from the device
  _standinHold(F, dev, s, spec, on, night) {
    const H = F.hold, hx = dev.hx && dev.hx[s] && typeof dev.hx[s] === 'object' ? dev.hx[s] : null;
    if (hx || F.hadHx) {
      for (const key in H) if (!BASE_HOLD.has(key) && H[key] !== undefined && !(hx && Object.prototype.hasOwnProperty.call(hx, key))) H[key] = undefined;
      if (hx) for (const key in hx) if (!BASE_HOLD.has(key) && Object.prototype.hasOwnProperty.call(hx, key)) H[key] = hx[key];
      F.hadHx = !!hx;
    }
    H.k = poseOfSlot(spec.pose, s); H.sg = 0; H.at = dev.pos; H.f = dev.f | 0; H.s = s;
    H.sp = hx && typeof hx.sp === 'number' ? hx.sp : NaN;                  // (the pace of the wheel, the floor under her: a live woman's extras give it her too)
    if (this.time >= F.modeUntil || F.modeOn !== on || F.modeNight !== night || F.modeT !== spec.mood) {
      H.m = standinMode(spec.mood, on, night, F.look.seed, this.time);
      const sd = F.look.seed, per = moodPeriod(sd);
      F.modeUntil = (Math.floor((this.time + (sd % 61)) / per) + 1) * per - (sd % 61);
      F.modeOn = on; F.modeNight = night; F.modeT = spec.mood;
      H.sa = spec.mood && typeof spec.mood.sa === 'function' ? c01n(spec.mood.sa(dev, s)) : 0;
      H.ey = own(MODES, H.m) && Number.isFinite(MODES[H.m].lids) ? MODES[H.m].lids : 1;
    }
    if (F.kick !== null && this.time - F.kickT < KICK_S) { H.kick = F.kick; H.ka = this.time - F.kickT; }
    else if (H.kick !== null) { H.kick = null; H.ka = -1; F.kick = null; }
  }
  // the seat frame of a slot, in the world: tile.g.sc (the server's), else the kind's seats, else v1 body_at - set once,
  // and again only when the device's facing, its seat frames or her look change
  _seatOf(F, dev, s, spec, g, look) {
    const out = this._seat, a = dev.pos, f = (dev.f | 0) & 3;
    const sc = g && Array.isArray(g.sc) ? g.sc[s] : null, ks = spec.seats ? spec.seats[s] : null;
    if (Array.isArray(sc) && sc.length >= 4 && Number.isFinite(sc[0]) && Number.isFinite(sc[1]) && Number.isFinite(sc[2]) && Number.isFinite(sc[3])) {
      out[0] = a[0] + 0.5 + sc[0]; out[1] = a[1] + sc[1]; out[2] = a[2] + 0.5 + sc[2]; out[3] = sc[3];
    } else if (Array.isArray(ks) && ks.length >= 4 && Number.isFinite(ks[0]) && Number.isFinite(ks[1]) && Number.isFinite(ks[2]) && Number.isFinite(ks[3])) {
      const yaw = -f * Math.PI / 2, c = Math.cos(yaw), sn = Math.sin(yaw);
      out[0] = a[0] + 0.5 + ks[0] * c + ks[2] * sn; out[1] = a[1] + ks[1]; out[2] = a[2] + 0.5 - ks[0] * sn + ks[2] * c; out[3] = yaw + ks[3];
    } else spec.seat(a, f, s, look.h / 100, out);
    _q.setFromAxisAngle(_Y, out[3]);
    F.world.compose(_v.set(out[0], out[1], out[2]), _q, _one);
    F.seatDev = dev; F.seatF = dev.f; F.seatG = g; F.seatLook = look;
  }
  // a stand-in of a carried kind rides her device (CLIENT 4.5, 6.1, 10.2): her place and yaw from the kind's slot frame at
  // each of her pose steps, as hub.carriedFrame places a live occupant; a slot frame that throws or gives no finite place
  // leaves her where she was (her seat, or its last good frame)
  _carried(F) {
    const f = this._cf;
    f.p = this._cfP; f.yaw = NaN;                                  // (a kind that swapped the out's vector gets ours back)
    try { F.carryF(this.hub ? this.hub.devices : null, F.carry, F.carryS, f); } catch (err) {
      this.errors++; if (this.errors < 5) console.warn('hollow stand-ins: slotFrame', err);
      return false;
    }
    const p = f.p;
    if (!p || !Number.isFinite(p.x) || !Number.isFinite(p.y) || !Number.isFinite(p.z) || !Number.isFinite(f.yaw)) return false;
    _q.setFromAxisAngle(_Y, f.yaw);
    F.world.compose(p, _q, _one);
    return true;
  }
  // a live body's place (position and yaw as entities.js drew it)
  _placeAt(F, pos, rot) {
    _q.setFromAxisAngle(_Y, rot.y);
    F.world.compose(pos, _q, _one);
  }
  // the light she stands in: the device's (devices.js samples it every half second)
  _light(F, dev) {
    const L = dev && Array.isArray(dev.light) ? dev.light : null;
    F.sky = L && L[0] >= 0 && L[0] <= 1 ? L[0] : 0.5; F.blk = L && L[1] >= 0 && L[1] <= 1 ? L[1] : 0.5;
  }
  // her pose at her cadence (every frame within 16 m, every 2nd within 36 m, every 4th beyond), into the crowd
  _poseFig(F) {
    const spaced = this._dtDev > this._dt * 1.5;                          // (the manager's far cadence: posed on each of its calls)
    F.acc += this._dtDev >= 0 ? this._dtDev : this._dt;
    const every = spaced || F.dist <= 16 ? 1 : F.dist <= 36 ? 2 : 4;
    const face = F.faceNow();
    if (!F.lookSet || F.crownWas !== F.crowned) { this.crowd.setLook(F.block, F.look, F.crowned, face); F.lookSet = true; F.crownWas = F.crowned; F.face = face; F.force = true; }
    else if (F.face !== face) { this.crowd.setFace(F.block, face); F.face = face; }
    if (!F.force && F.n > 0 && (this.frame + (F.block & 3)) % every) return;
    F.force = false;
    F.stepDt = F.n === 0 ? (F.acc > 1 / 60 ? Math.min(0.3, F.acc) : 1 / 60) : Math.min(0.3, F.acc);
    if (F.carry !== null) this._carried(F);
    F.poseStep(F.hold);
    F.acc = 0;
    F.n++;
    this.crowd.setBody(F.block, F);
    this.crowd.setLight(F.block, F);
  }

  // the body accessor of a slot (CLIENT 6 B(s)): the figure drawing it, or null (a live model is the entity's own)
  figureAt(devKey, slot) { const a = this._keys.get(devKey); return a ? this.figs.get(a[Math.max(0, Math.min(15, slot | 0))]) || null : null; }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    this.crowd.dispose();
    this.figs.clear();
    this.pool.length = 0;
  }
}
const _Y = new THREE.Vector3(0, 1, 0);

// the hold fields every figure keeps (the rest are a device's extras, copied each frame)
const BASE_HOLD = new Set(['k', 'm', 'sg', 'sa', 'ey', 'at', 'f', 's', 'sp', 'kick', 'ka']);
const c01n = (v) => (Number.isFinite(v) ? Math.max(0, Math.min(1, v)) : 0);
// copy a hold (the snapshot's, or one composed with extras) into a figure's own; keys the source no longer has are cleared
// (set undefined: nothing is deleted or made per frame)
export function copyHold(H, src) {
  const ok = src && typeof src === 'object';
  for (const key in H) if (H[key] !== undefined && !(ok && Object.prototype.hasOwnProperty.call(src, key))) H[key] = undefined;
  if (!ok) { H.k = ''; H.m = ''; H.sg = 0; H.sa = 0; H.ey = NaN; H.at = null; H.f = 0; H.s = 0; H.sp = NaN; H.kick = null; H.ka = -1; return H; }
  for (const key in src) if (Object.prototype.hasOwnProperty.call(src, key)) H[key] = src[key];
  if (H.kick === undefined) { H.kick = null; H.ka = -1; }
  return H;
}
