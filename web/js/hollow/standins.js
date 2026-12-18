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
import { holdPose, holdTurn, holdSpeed, holdPhase, poseOut, MODES, KICKS, KICK_S, TAU } from './poses.js';
import { CROWD_VERT, CROWD_FRAG, shaderMaterial, makeUniforms } from './bmat.js';

const num = (v, d = 0) => (typeof v === 'number' && Number.isFinite(v) ? v : d);
const clampN = (v, a, b) => (v < a ? a : v > b ? b : v);
const own = (t, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(t, k);
const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];             // the server's B.DIRS: (dx, dz) per facing
const keyOf = (p) => Math.floor(p[0]) + ',' + Math.floor(p[1]) + ',' + Math.floor(p[2]);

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
// person.js's targets before the pose (its update: a woman standing at rest, breathing), the head's keys at 0
function baseP(p, breath) {
  p.chestX = breath; p.spineX = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
  p.shLX = 0.03; p.shLZ = -0.08; p.shRX = 0.03; p.shRZ = 0.08; p.elL = 0.22; p.elR = 0.22; p.wrL = 0; p.wrR = 0; p.shLY = 0; p.shRY = 0;
  p.hipLX = 0; p.hipRX = 0; p.knL = 0; p.knR = 0; p.anL = 0; p.anR = 0; p.hipLZ = 0; p.hipRZ = 0;
  p.headZ = 0; p.pelvisY = 0; p.pelvisZ = 0; p.headX = 0; p.headY = 0; p.neckX = 0;
}

// the boxes (CLIENT 4.2): [joint, centre x, y, z (px), size x, y, z (px) - or a measure's name]
const CROWN_C = 0x0f110f;                                    // the crown's chitin
const _e = new THREE.Euler(), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _s = new THREE.Vector3(1, 1, 1), _m = new THREE.Matrix4();
const _m2 = new THREE.Matrix4(), _one = new THREE.Vector3(1, 1, 1);

// a figure: a fake model for holdPose (its measures, clock, phase, carriage) and the eased joints, as person.js keeps them
export class Figure {
  constructor() {
    this.M = { B: standinB(0), s: 1.65 / 32, t: 0, holdPh: 0, phase: 0, dims: { H: 1.65, s: 1.65 / 32, legLen: 12 * 1.65 / 32 }, app: null,
      _px: null, _ho: poseOut(), holdTurn: null, _hg: null };
    this.p = {};
    this.cur = new Float32Array(NC);
    this.fresh = true;
    this.lie = 0; this.hipsY = 0; this.lean = 0; this.headPitch = 0; this.headYaw = 0; this.spinA = 0;
    this.J = JOINTS.map(() => new THREE.Matrix4());
    this.world = new THREE.Matrix4();                         // her place: the seat's (or the live body's) position and yaw
    this.hold = { k: '', m: '', sg: 0, sa: 0, ey: NaN, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
    this.look = null; this.crowned = false; this.block = -1; this.key = ''; this.seen = 0; this.acc = 0; this.n = 0;
    this.kick = null; this.kickT = -1; this.t0 = 0; this.mode = ''; this.modeEpoch = -1;
  }
  // a new woman in this figure (a pooled figure reused): her look, her own phase; the next pose snaps into place
  reset(look, t0) {
    this.look = look; this.fresh = true; this.lie = 0; this.lean = 0; this.headPitch = 0; this.headYaw = 0; this.spinA = 0;
    const M = this.M;
    M.B = standinB(look.b); M.s = look.h / 100 / 32; M.dims.H = look.h / 100; M.dims.s = M.s; M.dims.legLen = M.B.legLen * M.s;
    M.holdPh = holdPhase(look.seed); M.phase = 0; M.t = num(t0, 0); M.holdTurn = null; M.app = null;
    this.kick = null; this.kickT = -1; this.acc = 0; this.n = 0; this.mode = ''; this.modeEpoch = -1;
  }
  // one step of her pose: person.js's update for a held woman (CLIENT 4.3) - the pose's targets, the feet kept on the floor
  // where the pose says, the targets eased (12/s; lying 4/s; the head 6/s), the figure's turn (holdTurn), then the joints
  pose(hold, dt) {
    const M = this.M, B = M.B, S = M.s, p = this.p;
    const T = holdTurn(M, hold, dt);
    M.t += dt;
    const sp = holdSpeed(hold, M);
    if (sp !== null) M.phase += dt * sp / Math.max(0.2, M.dims.legLen * 1.15) * Math.PI;
    baseP(p, Math.sin(M.t * 1.7) * 0.015);
    const o = holdPose(M, p, null, hold, dt, M._ho);
    let hipsY = o.hipsY;
    const lieDown = o.lie ? 1 : 0;
    if (!lieDown && o.follow) {
      const lowL = Math.min(-B.thighLen * Math.cos(p.hipLX), -B.thighLen * Math.cos(p.hipLX) - B.shinLen * Math.cos(p.hipLX + p.knL));
      const lowR = Math.min(-B.thighLen * Math.cos(p.hipRX), -B.thighLen * Math.cos(p.hipRX) - B.shinLen * Math.cos(p.hipRX + p.knR));
      hipsY = -Math.min(lowL, lowR) + (hipsY - B.legLen);
    }
    const k = this.fresh ? 1 : 1 - Math.exp(-dt * 12), c = this.cur;
    for (let i = 0; i < NC; i++) { const v = p[CK[i]]; c[i] = this.fresh ? num(v) : c[i] + (num(v) - c[i]) * k; }
    this.lie = this.fresh ? lieDown : this.lie + (lieDown - this.lie) * (1 - Math.exp(-dt * 4));
    this.hipsY = this.fresh ? hipsY : this.hipsY + (hipsY - this.hipsY) * k;
    this.lean = this.fresh ? o.lean : this.lean + (o.lean - this.lean) * k;
    this.spinA = o.spin ? (this.spinA + o.spin * dt) % TAU : this.spinA * (1 - k);
    // the head: its pitch and yaw as person.js turns it with no look target (lying: resting, unless the pose turns it)
    let tp = c[25], ty = c[26];
    if (this.lie > 0.3) { tp = 0; if (!o.headLying) ty = 0; }
    const hk = this.fresh ? 1 : 1 - Math.exp(-dt * 6);
    this.headYaw += (clampN(ty, -1.22, 1.22) - this.headYaw) * hk;
    this.headPitch += (clampN(tp, -0.5, 0.6) - this.headPitch) * hk;
    this.fresh = false;
    this.fk(T);
  }
  // the joints' world matrices from the eased values (person.js's hierarchy and order of rotations)
  fk(T) {
    const B = this.M.B, S = this.M.s, c = this.cur, J = this.J, lie = this.lie;
    // her place, the figure's turn, the root (lying: turned over, lifted to rest on her back)
    _m.makeRotationFromEuler(_e.set(T.rx, 0, T.rz)); _m.setPosition(T.x, T.y, T.z);
    J[0].multiplyMatrices(this.world, _m);
    _q.setFromEuler(_e.set(-lie * Math.PI / 2, this.spinA + lie * Math.PI, 0));
    _m.compose(_v.set(0, lie * (B.hipsD / 2 + B.hipsZ + 0.1) * S, 0), _q, _s.set(S, S, S));
    J[0].multiply(_m);
    const hipsY = this.hipsY + (this.M.dims.H * 0.09 / S - this.hipsY) * lie;
    const lean = this.lean, hp = this.headPitch, hy = this.headYaw;
    const L = this._link;
    L(J, 1, 0, 0, hipsY, 0, 0, c[23], c[24], 'XYZ');                                     // hips (pelvisY, pelvisZ)
    L(J, 2, 1, 0, B.hipsH, 0, lean * 0.6 + c[1], -c[23] * 0.5, c[2], 'XYZ');             // spine
    L(J, 3, 2, 0, B.waistH, 0, lean * 0.4 + c[0], c[3], c[4], 'XYZ');                    // chest
    L(J, 4, 3, 0, B.chestH, 0, -hp * 0.35 + c[28], hy * 0.4, 0, 'XYZ');                  // neck
    L(J, 5, 4, 0, 0, 0, -hp * 0.65, hy * 0.6, c[27] + Math.sin(this.M.t * 0.7) * 0.015, 'XYZ');   // head
    const sx = B.chestW / 2 + B.armW / 2;
    L(J, 6, 3, -sx, B.chestH - 1.5, 0, c[5], c[6], c[7], 'ZXY');                          // shoulders
    L(J, 7, 3, sx, B.chestH - 1.5, 0, c[8], c[9], c[10], 'ZXY');
    L(J, 8, 6, 0, -(B.upperArm - 1.5), 0, c[11], 0, 0, 'XYZ');                           // elbows
    L(J, 9, 7, 0, -(B.upperArm - 1.5), 0, c[12], 0, 0, 'XYZ');
    L(J, 10, 1, -B.legX, 0, 0, c[15], 0, c[17], 'XYZ');                                  // hips L/R
    L(J, 11, 1, B.legX, 0, 0, c[16], 0, c[18], 'XYZ');
    L(J, 12, 10, 0, -B.thighLen, 0, c[19], 0, 0, 'XYZ');                                 // knees
    L(J, 13, 11, 0, -B.thighLen, 0, c[20], 0, 0, 'XYZ');
    L(J, 14, 12, 0, -B.shinLen, 0, c[21], 0, 0, 'XYZ');                                  // ankles
    L(J, 15, 13, 0, -B.shinLen, 0, c[22], 0, 0, 'XYZ');
  }
  // a joint's matrix: its parent's, then its offset and rotation (person.js's Object3D order: position, then rotation)
  _link(J, i, parent, x, y, z, rx, ry, rz, order) {
    _q.setFromEuler(_e.set(rx, ry, rz, order));
    _m.compose(_v.set(x, y, z), _q, _one);
    J[i].multiplyMatrices(J[parent], _m);
  }
  // the body accessor (CLIENT 6 B(s)): a point given in a joint's skin pixels, in the world (wristL/R: off the elbow)
  point(joint, x, y, z, out) {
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
const GARMENT_MIN = 60;
function farFromSkin(col, skin) {
  const d = (a, b, sh) => Math.abs(((a >> sh) & 255) - ((b >> sh) & 255));
  if (d(col, skin, 16) + d(col, skin, 8) + d(col, skin, 0) >= GARMENT_MIN) return col;
  // too near: the garment drawn darker (and a little cooler) until it reads as cloth
  let r = (col >> 16) & 255, g = (col >> 8) & 255, b = col & 255;
  for (let i = 0; i < 6; i++) {
    r = Math.round(r * 0.72); g = Math.round(g * 0.72); b = Math.round(Math.min(255, b * 0.8 + 6));
    const c = (r << 16) | (g << 8) | b;
    if (d(c, skin, 16) + d(c, skin, 8) + d(c, skin, 0) >= GARMENT_MIN) return c;
  }
  return 0x2a2a30;
}
// the colours of a look's 17 boxes: [above the split, below it, split 0..1, face layer or -1] (CLIENT 4.2's table); the
// torso, waist and hips (3, 4, 5) always garment colours, held apart from her skin tone
export function boxColours(L, crowned, out) {
  const o = out || new Array(BOXES * 4);
  const top = farFromSkin(L.top, L.skin), bot = farFromSkin(L.bot, L.skin);
  const put = (i, c0, c1, split, face) => { o[i * 4] = c0; o[i * 4 + 1] = c1; o[i * 4 + 2] = split; o[i * 4 + 3] = face; };
  put(0, L.skin, L.skin, 0, L.seed % 4);
  put(1, L.hair, L.hair, 0, -1);
  put(2, L.hair, L.hair, 0, -1);
  put(3, top, top, 0, -1);
  put(4, top, top, 0, -1);
  put(5, bot, bot, 0, -1);
  for (const i of [6, 7]) put(i, L.sl === 0 ? L.skin : L.top, L.sl === 2 ? L.top : L.skin, L.sl === 1 ? 0.55 : 0, -1);
  for (const i of [8, 9]) put(i, L.sl === 2 ? L.top : L.skin, L.sl === 2 ? L.top : L.skin, 0, -1);
  for (const i of [10, 11]) put(i, L.bot, L.bot, 0, -1);
  for (const i of [12, 13]) put(i, L.bk === 1 ? L.skin : L.bot, L.bk === 1 ? L.skin : L.bot, 0, -1);
  for (const i of [14, 15]) put(i, L.shoe, L.shoe, 0, -1);
  put(16, CROWN_C, CROWN_C, 0, -1);
  return o;
}
// the boxes' joints, centres and sizes for a body B and a look (px); the back hair's length by the look's HL
function boxGeom(i, B, L, out) {
  const hl = [0, 4, 9, 15][L.hl | 0] || 0;
  switch (i) {
    case 0: return out.set(5, 0, 4, 0, 8, 8, 8);
    case 1: return out.set(5, 0, 6.6, 0.3, 8.6, 3.2, 8.6);
    case 2: return out.set(5, 0, 8 - hl / 2, 4.4, 8.2, hl, 1.6);
    case 3: return out.set(3, 0, 3, 0, B.chestW, 6, B.chestD);
    case 4: return out.set(2, 0, 1, 0, B.waistW, 2, B.waistD);
    case 5: return out.set(1, 0, 2, B.hipsZ, B.hipsW, 4, B.hipsD);
    case 6: case 7: return out.set(i, 0, -1.5, 0, B.armW, 6, B.armD);
    case 8: case 9: return out.set(i, 0, -3, 0, B.armW - 0.2, 6, B.armD - 0.2);
    case 10: case 11: return out.set(i, 0, -3, 0, B.legW, 6, B.legW);
    case 12: case 13: return out.set(i, 0, -3, 0, B.shinW, 6, B.shinW);
    case 14: case 15: return out.set(i, 0, -0.6, -0.8, B.shinW, 1.2, B.shinW + 1.8);
    default: return out.set(5, 0, 8.4, 0, 8.8, 0.8, 8.8);
  }
}
class Geo7 { constructor() { this.j = 0; this.x = 0; this.y = 0; this.z = 0; this.w = 0; this.h = 0; this.d = 0; }
  set(j, x, y, z, w, h, d) { this.j = j; this.x = x; this.y = y; this.z = z; this.w = w; this.h = h; this.d = d; return this; } }
const _g7 = new Geo7();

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
  // a look's colours into a block (once per look)
  setLook(b, L, crowned) {
    const cols = boxColours(L, crowned, this._cols), c0 = this.c0.array, c1 = this.c1.array, ip = this.ip.array;
    for (let i = 0; i < BOXES; i++) {
      const k = b * BOXES + i, a = cols[i * 4], z = cols[i * 4 + 1];
      c0[k * 3] = ((a >> 16) & 255) / 255; c0[k * 3 + 1] = ((a >> 8) & 255) / 255; c0[k * 3 + 2] = (a & 255) / 255;
      c1[k * 3] = ((z >> 16) & 255) / 255; c1[k * 3 + 1] = ((z >> 8) & 255) / 255; c1[k * 3 + 2] = (z & 255) / 255;
      ip[k * 4] = cols[i * 4 + 2]; ip[k * 4 + 1] = cols[i * 4 + 3];
    }
    this._dirty(1, b);
  }
  setLight(b, sky, blk) {
    const ip = this.ip.array;
    let ch = false;
    for (let i = 0; i < BOXES; i++) {
      const k = (b * BOXES + i) * 4;
      if (ip[k + 2] !== sky || ip[k + 3] !== blk) { ip[k + 2] = sky; ip[k + 3] = blk; ch = true; }
    }
    if (ch) this._dirty(2, b);
  }
  // the figure's boxes into its block: each box a unit box set on its joint (CLIENT 4.2's centres and sizes)
  setBody(b, F) {
    const arr = this.mesh.instanceMatrix.array, B = F.M.B, L = F.look;
    for (let i = 0; i < BOXES; i++) {
      const o = (b * BOXES + i) * 16;
      const g = boxGeom(i, B, L, _g7);
      if ((i === 16 && !F.crowned) || g.h <= 0) { for (let q = 0; q < 16; q++) arr[o + q] = 0; continue; }
      _m2.makeScale(g.w, g.h, g.d); _m2.setPosition(g.x, g.y, g.z);
      _m.multiplyMatrices(F.J[g.j], _m2);
      const e = _m.elements;
      for (let q = 0; q < 16; q++) arr[o + q] = e[q];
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
  _range(a, from, count) { a.addUpdateRange(from * a.itemSize, count * a.itemSize); a.needsUpdate = true; }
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
    seat(a, f, slot, H, out) {
      const [ax, az] = DIRS[(f + 1) & 3], off = [-0.9, 0, 0.9][((slot % 3) + 3) % 3];
      out[0] = a[0] + 0.5 + ax * off; out[1] = a[1] - 3.0; out[2] = a[2] + 0.5 + az * off; out[3] = yawOf(f); return out;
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
    this.crowd = new Crowd(opts.material || crowdMaterial(opts.uniforms || null), opts.cap || CROWD_FIG);
    if (game && game.scene && opts.addToScene !== false) game.scene.add(this.crowd.mesh);
    this.figs = new Map();                   // 'dev key:slot' -> its figure
    this.pool = [];                          // figures no slot uses (reused: nothing is made in steady state)
    this.frame = 0;
    this.time = 0;
    this._occ = new Map();                   // anchor key -> [live entity by slot] (reused arrays)
    this._keys = new Map();                  // anchor key -> its 16 slot keys (made once a device)
    this._specs = new Map();                 // kind -> {def, spec} (made again only when the kind's definition changes)
    this._seat = [0, 0, 0, 0];
    this._v = new THREE.Vector3();
    this.drawn = new Map();                  // slot key -> 'live' | 'crowd' | 'standin' (as drawn this frame; the tests read it)
    this._at = new Map();                    // slot key -> the frame it was drawn in
    this.errors = 0;
    this.disposed = false;
  }

  // the live occupants of every anchor, by slot (the people whose snapshot holds them there)
  _indexOcc() {
    const occ = this._occ;
    for (const a of occ.values()) a.length = 0;
    const E = this.game && this.game.entities;
    if (!E || !E.map) return;
    for (const e of E.map.values()) {
      const h = e && e.last && e.last.hold;
      if (!h || typeof h !== 'object' || !Array.isArray(h.at) || h.at.length < 3 || e.last.dead) continue;
      if (e._hkAt !== h.at) { e._hkAt = h.at; e._hk = keyOf(h.at); }            // (her anchor's key, made once a snapshot)
      let a = occ.get(e._hk);
      if (!a) { a = []; occ.set(e._hk, a); }
      const s = Math.max(0, Math.min(15, num(h.s, 0) | 0));
      while (a.length <= s) a.push(null);
      a[s] = e;
    }
  }
  _slotKey(devKey, s) {
    let a = this._keys.get(devKey);
    if (!a) { a = []; for (let i = 0; i < 16; i++) a.push(devKey + ':' + i); this._keys.set(devKey, a); }
    return a[s];
  }
  _spec(kind) {
    const hub = this.hub, def = hub && hub.kindDef ? hub.kindDef(kind) : null;
    let c = this._specs.get(kind);
    if (!c || c.def !== def) { c = { def, spec: standinSpec(kind, def) }; this._specs.set(kind, c); }
    return c.spec;
  }

  // a figure for a slot (from the pool, or made the first time the crowd grows to it)
  _fig(key, look) {
    let F = this.figs.get(key);
    if (F && F.look !== look) {
      F.look = look; F.lookSet = false; F.M.B = standinB(look.b); F.M.s = look.h / 3200; F.M.dims.H = look.h / 100;
      F.M.dims.s = F.M.s; F.M.dims.legLen = F.M.B.legLen * F.M.s; F.M.holdPh = holdPhase(look.seed);
    }
    if (F) return F;
    const b = this.crowd.alloc();
    if (b < 0) return null;
    F = this.pool.pop() || new Figure();
    F.reset(look, this.time);
    F.key = key; F.block = b; F.lookSet = false; F.t0 = 0;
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
    let n = 0;
    for (let s = 0; s < 16; s++) {
      if (slot !== null && slot !== undefined && s !== (slot | 0)) continue;
      const F = this.figs.get(this._slotKey(devKey, s));
      if (F) { F.kick = name; F.kickT = this.time; n++; }
    }
    return n;
  }

  // one frame: every device the hub knows (records: devices.js's map) and its occupied slots
  update(dt, camera) {
    if (this.disposed) return;
    this.time += dt;
    this.frame++;
    this._indexOcc();
    const hub = this.hub, D = hub && hub.devices, cam = camera && camera.position;
    const devs = D && D.devs;
    if (devs && devs.values) {
      for (const dev of devs.values()) {
        try { this._device(dev, dt, cam); } catch (err) { this.errors++; if (this.errors < 5) console.warn('hollow stand-ins:', err); }
      }
    }
    // slots not drawn this frame are forgotten; figures not drawing their slot go back to the pool (an empty slot, a
    // device gone or hidden, a woman whose live model now draws her)
    for (const [key, at] of this._at) if (at !== this.frame) { this._at.delete(key); this.drawn.delete(key); }
    for (const [key, F] of this.figs) if (this._at.get(key) !== this.frame || this.drawn.get(key) === SOURCE_LIVE) this._drop(key);
    this.crowd.flush();
  }
  _mark(key, source) { this.drawn.set(key, source); this._at.set(key, this.frame); }

  // a device's occupied slots
  _device(dev, dt, cam) {
    const occ = Array.isArray(dev.occ) ? dev.occ : null;
    if (!occ || !occ.length || !dev.pos || typeof dev.key !== 'string') return;
    const hub = this.hub;
    const spec = this._spec(dev.kind);
    const shown = dev.see !== false && (dev.vis ? (dev.vis.grp ? dev.vis.grp.visible !== false : true) : false);
    const lk = Array.isArray(dev.lk) ? dev.lk : hub && hub.tileLooks ? hub.tileLooks(dev.key) : null;
    const g = dev.g && typeof dev.g === 'object' && dev.g.sc ? dev.g : hub && hub.tileGeom ? hub.tileGeom(dev.key) : null;
    const live = this._occ.get(dev.key) || null;
    const mid = dev.mid || this._v.set(dev.pos[0] + 0.5, dev.pos[1] + 1, dev.pos[2] + 0.5);
    const dist = cam ? cam.distanceTo(mid) : 0;
    const on = !(dev.st && (dev.st.on === false || dev.st.on === 0)) && num(dev.pw, 1) > 0.05;
    const env = this.game && this.game.env, night = !!(env && Number.isFinite(env.daylight) && env.daylight < 0.25);
    for (let s = 0; s < occ.length && s < 16; s++) {
      if (occ[s] === null || occ[s] === undefined || occ[s] === false) continue;
      const key = this._slotKey(dev.key, s);
      const e = live && s < live.length ? live[s] : null;
      if (e) {
        // live: her model draws her unless it is hidden for the crowd or not yet built and placed (the hand-over: the crowd
        // keeps her until her model has been drawn once)
        if (!e._crowd && e.model && e._shown) { this._mark(key, SOURCE_LIVE); continue; }
        if (e.obj && e.obj.visible === false) continue;                  // (cut away, or on a hidden deck: nobody draws her)
        const look = this._lookOfEntity(e);
        const F = this._fig(key, look);
        if (!F) continue;
        this._mark(key, SOURCE_CROWD);
        this._liveHold(F, e);
        this._place(F, e.obj ? e.obj.position : null, e.obj ? e.obj.rotation.y : 0, dev, null);
        F.crowned = !!(e.last && e.last.crown) || spec.crowned;
        this._poseFig(F, dt, cam && e.obj ? cam.distanceTo(e.obj.position) : dist);
        continue;
      }
      if (!shown) continue;                                                // (the device not drawn: its stand-ins neither)
      const look = parseLook(lk ? lk[s] : null, key);
      const F = this._fig(key, look);
      if (!F) continue;
      this._mark(key, SOURCE_STANDIN);
      this._standinHold(F, dev, s, spec, on, night);
      this._place(F, null, 0, dev, this._seatOf(dev, s, spec, g, look));
      F.crowned = spec.crowned;
      this._poseFig(F, dt, dist);
    }
  }

  // her look from her appearance (cached on the entity until her appearance changes)
  _lookOfEntity(e) {
    const E = this.game.entities, app = E && E.apps ? E.apps.get(e.id) : null;
    if (e._look && e._lookApp === app) return e._look;
    e._lookApp = app;
    e._look = app ? lookOfApp(app, this.game.reg || (this.hub && this.hub.reg) || null) : parseLook(null, 'ent:' + e.id);
    return e._look;
  }
  // a live occupant's hold for her crowd figure: the composed one entities.js keeps (snapshot, extras, kick); a new figure
  // takes up her model's clock and stride where they are (the hand-over keeps her rhythms)
  _liveHold(F, e) {
    copyHold(F.hold, e._hold || (e.last && e.last.hold) || null);
    if (F.n === 0 && e.model) { if (Number.isFinite(e.model.t)) F.M.t = e.model.t; if (Number.isFinite(e.model.phase)) F.M.phase = e.model.phase; }
  }
  // a stand-in's hold: the slot's pose, her mood, the device's extras for the slot, a kick from the device
  _standinHold(F, dev, s, spec, on, night) {
    const H = F.hold, hx = dev.hx && dev.hx[s] && typeof dev.hx[s] === 'object' ? dev.hx[s] : null;
    for (const key in H) if (!BASE_HOLD.has(key) && H[key] !== undefined && !(hx && Object.prototype.hasOwnProperty.call(hx, key))) H[key] = undefined;
    if (hx) for (const key in hx) if (!BASE_HOLD.has(key) && Object.prototype.hasOwnProperty.call(hx, key)) H[key] = hx[key];
    H.k = poseOfSlot(spec.pose, s); H.sg = 0; H.at = dev.pos; H.f = num(dev.f, 0); H.s = s; H.sp = NaN;
    H.m = standinMode(spec.mood, on, night, F.look.seed, this.time);
    H.sa = spec.mood && typeof spec.mood.sa === 'function' ? c01n(spec.mood.sa(dev, s)) : 0;
    H.ey = own(MODES, H.m) && Number.isFinite(MODES[H.m].lids) ? MODES[H.m].lids : 1;
    if (F.kick && this.time - F.kickT < KICK_S) { H.kick = F.kick; H.ka = this.time - F.kickT; } else { H.kick = null; H.ka = -1; F.kick = null; }
  }
  // the seat frame of a slot, in the world [x, y, z, yaw]: tile.g.sc (the server's), else the kind's seats, else v1 body_at
  _seatOf(dev, s, spec, g, look) {
    const out = this._seat, a = dev.pos, f = num(dev.f, 0) & 3;
    const sc = g && Array.isArray(g.sc) ? g.sc[s] : null;
    if (Array.isArray(sc) && sc.length >= 4 && Number.isFinite(sc[0]) && Number.isFinite(sc[1]) && Number.isFinite(sc[2]) && Number.isFinite(sc[3])) {
      out[0] = a[0] + 0.5 + sc[0]; out[1] = a[1] + sc[1]; out[2] = a[2] + 0.5 + sc[2]; out[3] = sc[3]; return out;
    }
    const ks = spec.seats ? spec.seats[s] : null;
    if (Array.isArray(ks) && ks.length >= 4 && Number.isFinite(ks[0]) && Number.isFinite(ks[1]) && Number.isFinite(ks[2]) && Number.isFinite(ks[3])) {
      const yaw = -f * Math.PI / 2, c = Math.cos(yaw), sn = Math.sin(yaw);
      out[0] = a[0] + 0.5 + ks[0] * c + ks[2] * sn; out[1] = a[1] + ks[1]; out[2] = a[2] + 0.5 - ks[0] * sn + ks[2] * c; out[3] = yaw + ks[3];
      return out;
    }
    return spec.seat(a, f, s, look.h / 100, out);
  }
  // her place in the world: a live body's (position and yaw as entities.js drew it) or a seat's; the light she stands in
  _place(F, pos, yaw, dev, seat) {
    if (seat) { _q.setFromAxisAngle(_Y, seat[3]); F.world.compose(_v.set(seat[0], seat[1], seat[2]), _q, _one); }
    else if (pos) { _q.setFromAxisAngle(_Y, num(yaw, 0)); F.world.compose(_v.set(pos.x, pos.y, pos.z), _q, _one); }
    const L = dev && Array.isArray(dev.light) ? dev.light : null;
    F.sky = L ? num(L[0], 0.5) : 0.5; F.blk = L ? num(L[1], 0.5) : 0.5;
  }
  // her pose at her cadence (every frame within 16 m, every 2nd within 36 m, every 4th beyond), into the crowd
  _poseFig(F, dt, dist) {
    F.acc += dt;
    const every = dist <= 16 ? 1 : dist <= 36 ? 2 : 4;
    if (!F.lookSet || F.crownWas !== F.crowned) { this.crowd.setLook(F.block, F.look, F.crowned); F.lookSet = true; F.crownWas = F.crowned; F.n = F.n || 0; F.force = true; }
    if (!F.force && F.n > 0 && (this.frame + (F.block & 3)) % every) return;
    F.force = false;
    const step = Math.min(0.3, F.acc);
    F.acc = 0;
    F.pose(F.hold, F.n === 0 ? Math.max(step, 1 / 60) : step);
    F.n++;
    this.crowd.setBody(F.block, F);
    this.crowd.setLight(F.block, F.sky, F.blk);
  }

  // the body accessor of a slot (CLIENT 6 B(s)): the figure drawing it, or null (a live model is the entity's own)
  figureAt(devKey, slot) { return this.figs.get(this._slotKey(devKey, slot | 0)) || null; }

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
