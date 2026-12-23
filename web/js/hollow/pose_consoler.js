// pose_consoler.js - her pose beside the Consoler (WP-D5.2): upright on the bench, knees together, her left hand open on
// the front of her left thigh, where the long hand is held over it, her right hand in her lap in its loose cuff. She sits rigid,
// or lets her shoulder go toward it, or turns away - and, when it has let go of her hand, takes it back to her own side.
//   the kind's side: seats: [[-0.1, 0.9, -0.12, 0]], pose: 'consoler'; hx() fills {hd}: is its hand over hers still (0, 1)
import { c01, seat, flinch, kickEnv, registerPose } from './poses.js';

export const SEAT_H = 0.9;                        // (a saddle over the plinth; her feet are on its step, 0.26 under her)
// Where her hands rest, in HER SEAT'S FRAME, in metres (x to her right, y up from the seat, z to her back: she faces -z).
const SIZE = 1 / 0.0522;                             // (a middling woman's 1.67 m: the lap is higher and longer on a tall one)
export const REST = Object.freeze({ lx: -0.2, ly: 0.272, lz: -0.3, rx: 0.25, ry: 0.316, rz: -0.362, tx: -0.06, ty: 0.31, tz: -0.22 });

// ---- a hand on a point: closed form for person.js's arm (shoulder turned Z, X, Y; the elbow bends about X), the torso set
// first. HAND[0..2]: the point for the grip, seat frame, metres; HAND[3]: how far the elbow stands out (rad); HAND[4]: the miss.
const HAND = new Float64Array(5);
function reach(p, o, C, side) {
  const B = C.B, S = C.S;
  // the chest's frame: the spine leans by sx at the hips' top, the chest by cx more (> 0 is BACK), then turns by chestY
  const sx = o.lean * 0.6 + (p.spineX || 0), a = sx + o.lean * 0.4 + (p.chestX || 0), cy = p.chestY || 0;
  const dx = HAND[0] / S, dy = HAND[1] / S - o.hipsY - B.hipsH - B.waistH * Math.cos(sx), dz = HAND[2] / S - B.waistH * Math.sin(sx);
  const y1 = dy * Math.cos(a) + dz * Math.sin(a), z1 = dz * Math.cos(a) - dy * Math.sin(a);
  const tx = dx * Math.cos(cy) - z1 * Math.sin(cy) - side * (B.chestW + B.armW) / 2, ty = y1 - B.chestH + 1.5, tz = dx * Math.sin(cy) + z1 * Math.cos(cy);
  // the elbow for the distance; w: the grip from the shoulder with the arm not yet turned
  const A = B.upperArm - 1.5, L = B.lowerArm - 1.3, b = Math.sqrt(L * L + 0.09);
  const d2 = tx * tx + ty * ty + tz * tz, q = (d2 - A * A - b * b) / (2 * A * b);
  let e = Math.acos(q > 1 ? 1 : q < -1 ? -1 : q) - Math.atan2(0.3, L);
  if (e < 0.02) e = 0.02;
  if (e > 2.4) e = 2.4;
  const wy = -A - L * Math.cos(e) + 0.3 * Math.sin(e), wz = -L * Math.sin(e) - 0.3 * Math.cos(e);
  // the elbow out by z; what is left sideways is the forearm turned in or out about the upper arm (y); then x lifts it
  let z = side * HAND[3], y = 0, x2 = 0, y2 = 0;
  for (let i = 0; i < 6; i++) {
    x2 = tx * Math.cos(z) + ty * Math.sin(z); y2 = ty * Math.cos(z) - tx * Math.sin(z);
    const r = x2 / wz;
    if (r > -0.94 && r < 0.94) { y = Math.asin(r); break; }
    y = r > 0 ? 1.22 : -1.22;
    z += (x2 > 0 ? 1 : -1) * 0.1;                                     // too far to that side for the forearm alone
  }
  const zMax = side > 0 ? 0.62 : 0.12, zMin = side > 0 ? -0.12 : -0.62;       // (G9: the arms never wide, with room for the breath)
  z = z > zMax ? zMax : z < zMin ? zMin : z;
  const wx = wz * Math.sin(y), wc = wz * Math.cos(y);
  let x = Math.atan2(tz, y2) - Math.atan2(wc, wy);
  if (x < -Math.PI) x += 2 * Math.PI; else if (x > Math.PI) x -= 2 * Math.PI;
  x = x < -0.55 ? -0.55 : x > 2.5 ? 2.5 : x;
  // where the grip really comes, back in the chest's frame: the miss
  const gy = wy * Math.cos(x) - wc * Math.sin(x), gz = wy * Math.sin(x) + wc * Math.cos(x);
  const ex = wx * Math.cos(z) - gy * Math.sin(z) - tx, ey = wx * Math.sin(z) + gy * Math.cos(z) - ty, ez = gz - tz;
  HAND[4] = Math.sqrt(ex * ex + ey * ey + ez * ez) * S;
  if (side < 0) { p.shLX = x; p.shLY = y; p.shLZ = z; p.elL = e; } else { p.shRX = x; p.shRY = y; p.shRZ = z; p.elR = e; }
}

// her states, 0..1 each: turned away, leaning, bowed (weeping), listening - from the mode the server says (hold.m)
const TURN = new Set(['resist', 'struggle', 'defiant', 'break']);
const LEAN = new Set(['calm', 'doze', 'drift', 'haze', 'dream']);
const BOW = new Set(['despair', 'sag', 'slump', 'limp', 'faint']);

registerPose('consoler', {
  seat: 'chair', seatH: SEAT_H, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, m = h && h.m;
    const turn = TURN.has(m) ? 1 : 0, lean = LEAN.has(m) ? 1 : 0, bow = BOW.has(m) ? 1 : 0, lis = m === 'listen' ? 1 : 0, talk = m === 'talk' ? 1 : 0;
    seat(p, C.B, o, C.px);
    const hd = c01(h && h.hd);                                 // (its hand over hers: she cannot turn far from it until it lets go)
    // 1. the torso (chestZ > 0 leans to her left: toward it; chestY < 0 turns to her right: from it; x < 0 is forward)
    p.spineX -= 0.05 * bow; p.chestX -= 0.12 * bow + 0.03 * lean;
    p.chestZ = 0.12 * lean + 0.05 * lis;
    p.chestY = -0.35 * turn * (1 - 0.7 * hd) + 0.1 * talk + 0.05 * C.sg * Math.sin(C.t * 1.3 + C.ph);
    // 2. the head
    p.headX = (p.headX || 0) + 0.24 * bow + 0.08 * lean;
    p.headZ = (p.headZ || 0) + 0.25 * lean + 0.12 * lis;
    p.headY = (p.headY || 0) - 0.5 * turn + 0.12 * lis + 0.45 * talk;
    // 3. the hands, solved from the torso as it stands: her left on her thigh under its hand - or back at her own side
    HAND[3] = 0.12;
    if (turn && hd < 0.5) { HAND[0] = REST.tx; HAND[1] = REST.ty + 0.012 * Math.sin(C.t * 1.7 + C.ph) * C.sg; HAND[2] = REST.tz; }
    else { HAND[0] = REST.lx; HAND[1] = REST.ly * C.S * SIZE; HAND[2] = REST.lz * C.S * SIZE; }
    reach(p, o, C, -1);
    HAND[3] = 0.2;
    HAND[0] = REST.rx + 0.04 * turn; HAND[1] = REST.ry * C.S * SIZE; HAND[2] = REST.rz * C.S * SIZE - 0.045 * turn;
    reach(p, o, C, 1);
    // 4. what happens round her
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    o.look = false;                                          // (she does not follow whoever passes: it is beside her)
  },
  head: 0.6,
  gallery: [
    { seat: 'chair', hold: { m: 'endure', hd: 1 }, label: 'rigid, its hand over hers' },
    { seat: 'chair', hold: { m: 'resist', sg: 0.25, hd: 0 }, s: { expr: ['angry', 0.4] }, label: 'turned away' },
    { seat: 'chair', hold: { m: 'calm', sa: 0.45, hd: 1 }, label: 'leaning, and hating it' },
    { seat: 'chair', hold: { m: 'despair', sa: 0.5, hd: 1 }, s: { expr: ['sad', 0.8] }, label: 'weeping beside it' },
    { seat: 'chair', hold: { m: 'listen', hd: 1 }, label: 'listening' },
    { seat: 'chair', hold: { m: 'talk', hd: 1 }, label: 'asking it something' },
  ],
  checks(T) {
    const r = T.pose({ k: 'consoler', m: 'endure', hd: 1 });
    const out = [[Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'consoler: she sits upright, not leaned back, not lying (' + r.gx.toFixed(3) + ')']];
    out.push([HAND[4] < 0.03, 'consoler: her right hand lies in her lap (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    return out;
  },
});
