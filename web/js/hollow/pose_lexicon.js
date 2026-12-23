// pose_lexicon.js - her pose in the Lexicon Well: seated upright in the crook of the listening hook, her forearms laid on two
// small bone plates at the foot of the tray, her wrists in soft open cuffs. The tray is before her, the horn's ear at her
// left cheek (never before her face): she turns to it when she speaks and away from it when she will not.
//   the kind's side: seats [[0, SEAT_Y, SEAT_Z, 0]], pose 'lexicon'; hx() fills {ear}: 1 while the horn asks, 0 at rest.
import { c01, seat, flinch, kickEnv, gaze, registerPose } from './poses.js';

// Her seat in the DEVICE's frame (the server's body_at says the same two numbers): over the anchor's chair block (its seat
// 0.5 high, its front at z -0.44) and far enough forward that her shins hang clear of it.
export const SEAT_Y = 0.56, SEAT_Z = -0.28;
// The plates under her hands in HER SEAT'S frame, metres: kind_lexicon.js draws them from these numbers.
export const PLATE = Object.freeze({ x: 0.335, y: 0.495, z: -0.39 });

// a hand on a point: closed form for person.js's arm, after the torso is set. HAND[0..2] the point for the grip (seat frame,
// m), HAND[3] how far the elbow stands out (rad); side -1 her left, 1 her right; HAND[4] how far the grip stays off (m).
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

registerPose('lexicon', {
  seat: 'stool', seatH: SEAT_Y, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, m = h.m, ear = h.ear === undefined ? 1 : c01(h.ear), sa = C.sa, sg = C.sg;
    const shut = m === 'silence' || m === 'silent', raw = m === 'hoarse', lie = m === 'lie';
    seat(p, C.B, o, C.px);
    // upright over the tray; her voice going, she folds a little over it; lying, she sits very straight
    p.spineX -= lie ? 0 : 0.03 + 0.1 * sa + (raw ? 0.07 : 0);
    p.chestX -= lie ? -0.03 : 0.04 + 0.05 * sa;
    p.chestY = 0.08 * sg * Math.sin(C.t * 2.4 + C.ph);
    // her eyes on the thing; toward the ear at her left cheek as she answers it, the other way when she will not
    p.headX = (p.headX || 0) + (shut ? 0.2 : lie ? -0.04 : raw ? 0.2 : 0.12) + 0.08 * sa;
    p.headY = (p.headY || 0) + (shut ? -0.42 : C.md.talk || m === 'answer' ? 0.24 * ear : lie ? 0.16 * ear : 0.05 * ear);
    if (shut) gaze(o, 0.35, -0.3); else if (lie) gaze(o, -0.3, 0.05); else gaze(o, 0, -0.4);
    if (m === 'answer' || lie) { const w = 0.35 + 0.35 * Math.sin(C.t * 2.3 + C.ph) + 0.2 * Math.sin(C.t * 5.7); if (!(o.talk > w)) o.talk = w > 0 ? w : 0; }     // (a word, a stop, a word)
    // both hands on their plates; pulling, one and then the other lifts off and comes back; talking, a finger's lift
    const wL = Math.sin(C.t * 1.9 + C.ph), wR = Math.sin(C.t * 1.7 + C.ph + 2.2);
    HAND[3] = 0.1;
    let off = wL > 0 ? sg * wL : 0;
    HAND[0] = -PLATE.x; HAND[1] = PLATE.y + 0.035 * off; HAND[2] = PLATE.z + 0.02 * off;
    reach(p, o, C, -1);
    off = wR > 0 ? sg * wR : 0;
    HAND[0] = PLATE.x; HAND[1] = PLATE.y + 0.035 * off; HAND[2] = PLATE.z + 0.02 * off;
    reach(p, o, C, 1);
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.7,
  gallery: [
    { seat: 'stool', hold: { m: 'answer', ear: 1 }, s: { talk: 1 }, label: 'naming a thing to the horn' },
    { seat: 'stool', hold: { m: 'lie', ear: 1 }, label: 'lying to it' },
    { seat: 'stool', hold: { m: 'silence', ear: 1 }, label: 'saying nothing' },
    { seat: 'stool', hold: { m: 'hoarse', sa: 0.7, ear: 0 }, label: 'her voice gone' },
    { seat: 'stool', hold: { m: 'struggle', sg: 1, ear: 1 }, s: { expr: ['scared', 0.6] }, label: 'pulling at the cuffs' },
  ],
  checks(T) {
    const r = T.pose({ k: 'lexicon', m: 'answer', ear: 1 }), miss = HAND[4];
    T.pose({ k: 'lexicon', m: 'hoarse', sa: 1 });
    return [[Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'lexicon: she sits upright (' + r.gx.toFixed(3) + ')'],
      [miss < 0.006, 'lexicon: her hand lies on its plate (off by ' + (miss * 1000).toFixed(1) + ' mm)'],
      [HAND[4] < 0.006, 'lexicon: and still does when her voice is gone and she folds (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']];
  },
});
